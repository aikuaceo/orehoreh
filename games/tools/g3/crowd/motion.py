"""motion.py: bakes every clip of the crowd into one table (motion.json, fmt 2: bones x frames, two rotation rows and the place, differences, gzip).
  CROWD_OUT=folder  motion.py bake      write motion.json     motion.py add   only the clips that are not in it yet (seconds)     motion.py slip [k_…]      how fast planted feet slide over the ground, clip by clip
A set (foe, gun, solo, medic, civ, porter) maps a name of the game to a clip. "walk@lead" = the walk of somebody who leads a child; the game takes "name@gait" when it exists, else "name"."""
import sys, os, io, json, gzip, base64, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../human'))
import numpy as np
import clips, moves, sets, legfit
from rig import IDX
from kit import R0, S, LEG, ANK, BONES, GAMES
import clips_crowd, gaits
OUT = os.environ.get('CROWD_OUT') or GAMES + '/g3/assets/chars/crowd'
RATE = dict(idle=8, aim=5, lie=4, crouch=5, cower=6, sit=5, talk=8, blow=10, wave=12, cheer=16)      # frames a second; everything else 24
# the walks of the soldiers and the carriers: the foot comes down with the speed of the ground and lifts at once
_g = moves.gait
def gait2(s, v, D, z0, **k):
    if k.get('tz', -.35) == -.35 and s.name in ('walk_patrol', 'walk_jige', 'walk_civ', 'k_walk2', 'k_walk3'): sw = k.get('swing'); k.update(tz=-.95, clear=.050, swing=[(sw[0][0] - .02, sw[0][1] * .94, sw[0][2] + .030, sw[0][3] - 9), (sw[1][0], sw[1][1], sw[1][2] + .012, sw[1][3]), (sw[2][0] + .01, sw[2][1] * .985, sw[2][2] + .018, sw[2][3])])
    return _g(s, v, D, z0, **k)
clips.gait = gait2
V = dict(walk=['walk_patrol', 'k_walk2', 'k_walk3'], run=['run', 'run', 'k_run2', 'k_run3'], idle=['k_ready', 'k_ready2'], charge=['c_charge', 'c_charge', 'k_charge2'], hit=['c_hit', 'k_hit2'], air=['c_air', 'k_air2', 'k_air3'], lie=['c_lie', 'k_lie2', 'k_lie3'], getup=['c_getup', 'c_getup', 'k_getup3'])      # poses a man chooses by his number
FALLS = {k: V[k] for k in ('hit', 'air', 'lie', 'getup')}
foe = dict(sets.G3_CROWD, idle='k_ready', crouch='crouch_idle', cower='duck'); solo = dict(foe, idle='k_lead', charge='k_charge2', run='k_charge2', aim='k_lead', shoot='k_lead'); medic = dict(foe, idle='idle_civ', walk='k_walk', run='run_civ', charge='run_civ', aim='idle_civ', shoot='idle_civ', stab='run_civ', swing='run_civ', crouch='crouch_idle')
GAITS = {f'{n}@{g}': f'k_{n}_{g}' for g in ('lead', 'led', 'head', 'headl', 'cane', 'load') for n in ('idle', 'walk', 'run')}; GAITS['crouch@cane'] = GAITS['cower@cane'] = 'k_crouch_cane'
SETS = dict(foe=foe, gun=foe, solo=solo, medic=medic, civ=dict(sets.G3_CROWD_CIV, walk='k_walk', run='k_run', cower='cower', hit='c_hit', air='c_air', lie='c_lie', getup='c_getup', **GAITS), porter=dict(sets.G3_CROWD_PORTER, **{f'{n}@staff': f'k_{n}_staff' for n in ('idle', 'walk', 'run', 'crouch')}))
VARY = dict(foe=V, gun={**{k: v for k, v in V.items() if k != 'charge'}, 'run': ['run', 'run', 'k_run3']}, solo=FALLS, medic=FALLS, civ=dict(air=['c_air', 'k_air3'], lie=['c_lie', 'k_lie2'], getup=['c_getup', 'c_getup']))
ONCE = {'hit', 'throw', 'stab', 'swing', 'shoot', 'getup', 'cower'}
SOLE = legfit.SOLE
def frames(a, u):
    """places and rotations of the crowd rig at the frames u (between two frames of the clip the poses are blended); no sole below the ground"""
    u = np.clip(np.asarray(u, float), 0, len(a.lq) - 1); i = np.minimum(u.astype(int), max(0, len(a.lq) - 2)); j = np.minimum(i + 1, len(a.lq) - 1); w = (u - i)[:, None]; mix = lambda x: np.array(x, float)[i] * (1 - w) + np.array(x, float)[j] * w
    q0, q1 = np.array(a.lq, float)[i], np.array(a.lq, float)[j]; q1 = np.where((q0 * q1).sum(-1, keepdims=True) < 0, -q1, q1); lq = q0 * (1 - w[..., None]) + q1 * w[..., None]; lq /= np.linalg.norm(lq, axis=-1, keepdims=True)
    pel = mix(a.pel); pel[:, 1] = ANK + (pel[:, 1] - ANK) * LEG; pel[:, [0, 2]] *= LEG; P, Q = S.fk(lq, pel, None, None if a.wpn is None else mix(a.wpn)); return legfit.lift(P, Q, S)
def mats(a, u): return S.skin_mats(*frames(a, u))[:, [IDX[b] for b in BONES]]
def old():
    """what is baked already in OUT/motion.json: (rows as int16, clip -> entry). 'add' keeps it and bakes only clips that are not there yet"""
    m = json.load(open(OUT + '/motion.json')); b = np.frombuffer(gzip.decompress(base64.b64decode(m['z']['b64'])), np.uint8); n = m['frames']; y = np.empty(n * 24 * 9 * 2, np.uint8); y[0::2] = b[:len(b) // 2]; y[1::2] = b[len(b) // 2:]
    r = np.cumsum(np.frombuffer(y.tobytes(), np.int16).reshape(24 * 9, n).T.astype(np.int64), 0).astype(np.int16); e = {}
    for s, d in SETS.items():
        for g, c in list(d.items()) + [(f'{g}{i + 2}', c) for g, L in VARY.get(s, {}).items() for i, c in enumerate(L[1:])]:
            if g in m['sets'].get(s, {}): e.setdefault(c, m['sets'][s][g])
    return r.reshape(n, 24, 9), e
def bake(add=False):
    rows, out, seen, vary, n0 = [], {}, {}, {}, 0
    if add: r0, seen = old(); n0 = len(r0)
    def put(g, c):
        nonlocal n0
        if c not in seen:
            a = clips.build(c, R0); b = g.split('@')[0]; fps = RATE.get(b, 24) if '@' not in g or b != 'idle' else 5; loop = bool(a.loop) and b not in ONCE; n = max(2, int(round(a.dur * fps))); cnt = n if loop else n + 1; rows.append(mats(a, np.arange(cnt) / n * (len(a.lq) - 1))); sp = round((a.meta.get('speed') or 0) * LEG, 3); seen[c] = dict(start=n0, count=cnt, fps=round(n / a.dur, 4), dur=round(float(a.dur), 4), loop=loop, speed=sp, **({'mid': round(sp * (1.72 if 'staff' in c else 1.48), 3)} if b == 'walk' and c.startswith('k_walk') else {})); n0 += cnt; print(f'  {c:14s} {cnt:3d} rows', flush=True)      # mid: faster than this the game takes the run
        return seen[c]
    for s, d in SETS.items():
        out[s] = {g: put(g, c) for g, c in d.items()}
        for g, L in VARY.get(s, {}).items():
            q = [g]
            for i, c in enumerate(L[1:]): nm = f'{g}{i + 2}'; out[s][nm] = put(g, c); q.append(nm)
            vary.setdefault(s, {})[g] = q
    M = np.concatenate(rows) if rows else np.zeros((0, 24, 3, 4)); q = np.empty((len(M), 24, 12), np.int16); q[..., [0, 1, 2, 4, 5, 6, 8, 9, 10]] = np.round(np.clip(M[..., :3].reshape(len(M), 24, 9), -1, 1) * 32767); q[..., [3, 7, 11]] = np.round(np.clip(M[..., 3], -4, 4) * 8000)
    r = q[..., [0, 1, 2, 3, 4, 5, 6, 7, 11]].reshape(len(M), -1); r = np.concatenate([r0.reshape(n0 - len(M), -1), r]) if add else r; d = r.copy(); d[1:] = r[1:] - r[:-1]; y = np.frombuffer(d.T.copy().tobytes(), np.uint8).reshape(-1, 2); z = y[:, 0].tobytes() + y[:, 1].tobytes(); w = q.reshape(-1, 12) / 32767.; len(M) and print('  third row off by at most %.5f' % np.abs(np.cross(w[:, 0:3], w[:, 4:7]) - w[:, 8:11]).max())
    b = io.BytesIO(); f = gzip.GzipFile(fileobj=b, mode='wb', compresslevel=9, mtime=0); f.write(z); f.close(); pair = dict(side=[round(float(gaits.SIDE[0]), 4), round(float(gaits.SIDE[2]), 4)], size=gaits.KID)
    p = OUT + '/motion.json'; os.makedirs(OUT, exist_ok=True); open(p + '.new', 'w').write(json.dumps(dict(fmt=2, bones=24, frames=len(r), rot=1 / 32767, pos=1 / 8000, names=BONES, sets=out, vary=vary, pair=pair, z=dict(b64=base64.b64encode(b.getvalue()).decode())), separators=(',', ':'))); os.replace(p + '.new', p); print('motion', len(r), 'rows', os.path.getsize(p) // 1024, 'KB ->', p)
def slip():
    """planted sole points (lower than 1.2 cm in two frames that follow each other): how fast do they move over the ground, as a share of the walking speed"""
    o = {}
    only = [x for x in sys.argv if x.startswith('k_')]
    for s, d in SETS.items():
        for g, c in list(d.items()) + [(g, c) for g, L in VARY.get(s, {}).items() for c in L]:
            if c in o or only and c not in only: continue
            a = clips.build(c, R0); v = (a.meta.get('speed') or 0) * LEG
            if not v or not a.loop: continue
            n = max(8, int(round(a.dur * 24))) * 3; dt = a.dur / n; P, Q = frames(a, np.arange(n) / n * (len(a.lq) - 1)); sl = ct = 0.; lo = 9.; con = np.zeros(n, bool)
            from rig import qmul, qinv, qrot
            for k in 'lr':
                f, b = IDX[f'foot_{k}'], IDX[f'ball_{k}']
                for j, z in ((f, SOLE[0]), (f, SOLE[1]), (b, SOLE[1]), (b, SOLE[2])):
                    p0 = np.array([S.P[f][0], 0, z]); w = P[:, j] + qrot(qmul(Q[:, j], np.broadcast_to(qinv(S.Q[j]), Q[:, j].shape)), np.broadcast_to(p0 - S.P[j], (n, 3))); e = np.roll(w, -1, 0) - w; e[:, 2] += v * dt; on = (w[:, 1] < .012) & (np.roll(w[:, 1], -1) < .012); sl += np.hypot(e[on, 0], e[on, 2]).sum(); ct += on.sum() * dt; lo = min(lo, w[:, 1].min()); con |= on
            o[c] = 1; print(f'  {c:14s} speed {v:5.2f} m/s   sliding {100 * sl / max(ct, 1e-6) / v:5.1f} %   lowest {lo * 100:5.1f} cm   air {100 * (1 - con.mean()):3.0f} %')
if __name__ == '__main__':
    t = time.time()
    if 'slip' in sys.argv: slip()
    if 'bake' in sys.argv or 'add' in sys.argv: bake('add' in sys.argv)
    print('%.1f s' % (time.time() - t))
