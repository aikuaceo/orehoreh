"""Pack of the hero 「무인」: /opt/art/bin/python -I <games>/tools/human/clips_muin_pub.py [out.json]   -> g3/assets/chars/clips_muin.json (same form as clips_hero.json, tools/g3/chars/clipx.py)
Local rotations (rest orientations are the same on every body), pelvis offsets for the 1.68 m man."""
import sys, os, json, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, people, sets
from rig import *
import clips_muin as CM, grips
grips.FP['fist'] = grips.FP['fist'].copy(); grips.FP['fist'][0] = grips._f((26, 38, 36, -34, -20), *[(0, 0, 0)] * 4)[0]      # on this body the thumb folds over the fingers with the opposite turn (it stuck out)
OUT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../g3/assets/chars/clips_muin.json')
FAST = ('combo', 'spin', 'upper', 'slam', 'dash', 'leap', 'flurry', 'stomp', 'roar', 'wings', 'glide', 'throw', 'hit', 'cast_push', 'land', 'four', 'coil', 'jump', 'push', 'getup', 'down', 'cast_ring')
ORDER = 'idle ready guard walk run sprint dash combo1 combo2 combo3 combo4 combo5 upper spin slam jump fall land flurry leap stomp roar wings coil glide throw push cast_push cast_ring cast_sky four heal carry hit down getup victory talk sit kneel bow salute'.split()
KEEP = ('hit', 'hits', 'events', 'speed', 'steps', 'foot', 'kicks')
def pack(names=ORDER, path=OUT):
    R = people.get_rig('man'); blob = bytearray(); M = {}
    def put(x):
        while len(blob) % 4: blob.append(0)
        o = len(blob); blob.extend(np.ascontiguousarray(x).tobytes()); return o
    I = lambda x: np.clip(np.round(x * 32767), -32767, 32767).astype(np.int16)
    for n in names:
        a = CM.get(n); lq, pel = a.lq.copy(), a.pel; fps = 60 if n.startswith(FAST) else 30; T = len(a.t); st = 60 // fps; k = np.arange(0, T, st); k = np.r_[k, T - 1] if k[-1] != T - 1 else k; tk = np.asarray(a.t)[k]
        lq[:, IDX['weapon_r']] = R.lq[IDX['weapon_r']]; q = qnorm(lq[k]); q = np.where(q[..., 3:] < 0, -q, q); assert np.isfinite(q).all() and np.isfinite(pel).all(), n
        ang = np.degrees(2 * np.arccos(np.clip(np.abs((q * q[:1]).sum(-1)), 0, 1))).max(0); mv = np.where(ang > .15)[0]; mv = mv[mv > 0]; fixed = np.array([b for b in range(1, NB) if b not in set(mv.tolist())])
        m = dict(dur=round(float(a.dur), 4), n=len(k), fps=fps, loop=bool(a.loop), last=round(float(tk[-1]), 4), mv=mv.tolist(), fx=fixed.tolist(), q=put(I(q[:, mv, :3])), c=put(I(q[0, fixed, :3])), p=put(np.round(pel[k] * 8192).astype(np.int16)))
        for x in KEEP:
            if x in a.meta: m[x] = a.meta[x]
        if n not in CM.MU: m['old'] = 1
        M[n] = m
    j = dict(meta=dict(v=1, set='muin', names=NAMES, pel=np.round(R.P[1], 5).tolist(), ankle=round(float(R.P[IDX['foot_l']][1]), 5), wpn0=np.round(R.lp[IDX['weapon_r']], 5).tolist(), clips=M), b64=base64.b64encode(bytes(blob)).decode()); f = lambda o: o.tolist() if hasattr(o, 'tolist') else float(o)
    json.dump(j, open(path + '.tmp', 'w'), separators=(',', ':'), default=f); os.replace(path + '.tmp', path); return M, os.path.getsize(path)
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if not x.startswith('-')]; M, s = pack(path=A[0] if A else OUT); print(len(M), 'clips', s // 1024, 'KB; still the old hero:', ' '.join(n for n, m in M.items() if 'old' in m) or '-')
    if '-v' in sys.argv:
        for n, m in M.items(): print('  ', n, m['dur'], m['n'], m['fps'], len(m['mv']), {k: m[k] for k in KEEP if k in m})
