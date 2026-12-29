"""clip sets for the actors: ./run.sh clipx.py hero|ally|ally_woman  -> g3/assets/chars/clips_<set>.json
Local rotations (rest orientations are the same on every body), pelvis and weapon as offsets for the 1.68 m man; the game scales them per actor.
lh = how firmly the left hand holds the weapon (0..1 per frame): the game closes the gap with a two-bone solve."""
from kit import *
import sets
FAST = ('combo', 'spin', 'upper', 'slam', 'dash', 'cast_push', 'throw', 'hit')
def additive(name, a, P, Q, R): return a.lq, a.pel
NURSE = dict(idle='idle_civ', ready='idle_civ', walk='walk_civ', run='run_civ', sprint='run_civ', dash='run_civ', combo1='sw_cast_push', combo2='heal', combo3='sw_cast_push', heal='heal', throw='g3_throw', talk='idle_talk', kneel='rm_kneel', medic='medic', hit='c_hit', down='sw_down', getup='c_getup', victory='cheer', bow='bow', wave='wave', sit='sit_ground', cower='cower', jump='sw_jump', fall='sw_fall', land='sw_land', shout='shout')
OWN = {'nurse': ('woman', NURSE)}      # sets that only this game uses
def export(which, path, tune=None):
    skel, cl = OWN.get(which) or sets.FILES['g3_' + which]; R = people.get_rig(skel); blob = bytearray(); M = {}
    def put(x):
        while len(blob) % 4: blob.append(0)
        o = len(blob); blob.extend(np.ascontiguousarray(x).tobytes()); return o
    for n, c in cl.items():
        a = clips.build(c, R); lq, pel, wpn = a.lq.copy(), a.pel.copy(), None if a.wpn is None else a.wpn.copy(); meta = dict(a.meta)
        if tune and n in tune: lq, pel, wpn, meta = tune[n](a, R, lq, pel, wpn, meta)
        fps = 60 if n.startswith(FAST) else 30; T = len(a.t); st = 60 // fps; k = np.arange(0, T, st); k = np.r_[k, T - 1] if k[-1] != T - 1 else k; tk = np.asarray(a.t)[k]; q = qnorm(lq[k]); q = np.where(q[..., 3:] < 0, -q, q); dur = float(a.dur)
        ang = np.degrees(2 * np.arccos(np.clip(np.abs((q * q[:1]).sum(-1)), 0, 1))).max(0); mv = np.where(ang > .15)[0]; mv = mv[mv > 0]; fixed = np.array([b for b in range(1, NB) if b not in set(mv.tolist())]); I = lambda x: np.clip(np.round(x * 32767), -32767, 32767).astype(np.int16)
        P, Q = R.fk(lq[k], pel[k], wpn=None if wpn is None else wpn[k]); lh = None; g = meta.get('grip')
        if g in grips.GRIP and grips.GRIP[g].get('l'):
            hp, hq = grips.hand_on_weapon(R, g, 'l'); w = IDX['weapon_r']; rel = qrot(qinv(Q[:, w]), P[:, IDX['hand_l']] - P[:, w]); d = np.linalg.norm(rel - hp, axis=1); lh = 1 - ss(.012, .035, d); lh = lh if lh.max() > .1 else None
        m = dict(dur=round(dur, 4), n=len(k), fps=fps, loop=bool(a.loop), last=round(float(tk[-1]), 4), mv=mv.tolist(), fx=fixed.tolist(), q=put(I(q[:, mv, :3])), c=put(I(q[0, fixed, :3])), p=put(np.round(pel[k] * 8192).astype(np.int16)))
        if wpn is not None:
            if np.ptp(wpn[k], 0).max() > 1e-4: m['w'] = put(np.round(wpn[k] * 8192).astype(np.int16))
            else: m['w0'] = np.round(wpn[0], 5).tolist()
        if lh is not None: m['lh'] = 1 if lh.min() > .98 else put(np.round(lh * 255).astype(np.uint8)); m['lg'] = [np.round(hp, 5).tolist(), np.round(hq, 5).tolist()]
        for q_ in ('hit', 'hits', 'slash', 'events', 'speed', 'steps', 'sky', 'release', 'prop', 'cuts'):
            if q_ in meta: m[q_] = meta[q_]
        M[n] = m
    j = dict(meta=dict(v=1, set=which, names=NAMES, pel=np.round(R.P[1], 5).tolist(), ankle=round(float(R.P[IDX['foot_l']][1]), 5), wpn0=np.round(R.lp[IDX['weapon_r']], 5).tolist(), clips=M), b64=base64.b64encode(bytes(blob)).decode()); f = lambda o: o.tolist() if hasattr(o, 'tolist') else float(o); json.dump(j, open(path + '.tmp', 'w'), separators=(',', ':'), default=f); os.replace(path + '.tmp', path); return M, os.path.getsize(path)
if __name__ == '__main__':
    for w in sys.argv[1:] or ['hero']:
        M, s = export(w, f'{GAMES}/g3/assets/chars/clips_{w}.json'); print(w, len(M), 'clips', s // 1024, 'KB')
        for n, m in M.items(): print('  ', n, m['dur'], m['n'], m['fps'], len(m['mv']), {k: m[k] for k in ('hit', 'speed', 'steps', 'events', 'lh', 'slash') if k in m and not (k == 'lh' and m[k] != 1)})
