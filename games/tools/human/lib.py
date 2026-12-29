"""Exports without Blender: clip libraries, plain test bodies, crowd textures.
    /opt/art/bin/python -I <games>/tools/human/lib.py clips  man  out.json  idle_guard,walk_patrol,run      (or a group name: g2 g3 crowd all)
    /opt/art/bin/python -I <games>/tools/human/lib.py bodies                                                 (art/human/bodies/*.json for the viewer)
    names may be renamed on the way out:  lib.py clips man out.json idle=sw_idle,run=sw_run
In Python:  lib.write_clips(path, 'man', ['run', ...])      crowd textures: see crowd.py
"""
import sys, os, json
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import people, anim, clips
from rig import *
from glb import GLB
import mh; GAMES = mh.GAMES; OUT = GAMES + '/art/human'
SKELS = ('man', 'woman', 'elder_man', 'elder_woman', 'child')
KEYB = [IDX[b] for b in ('head', 'hand_l', 'hand_r', 'weapon_r', 'foot_l', 'foot_r', 'ball_l', 'ball_r', 'lowerarm_l', 'lowerarm_r')]
def frames(a, fps):
    """key indices (60 fps frames) for a clip"""
    n = max(1, int(round(a.dur * fps))); return np.unique(np.round(np.linspace(0, len(a.t) - 1, n + 1)).astype(int))
def rebuild(a, k):
    """what the player will show between the keys k -> (lq, pel, wpn) at 60 fps"""
    i = np.arange(len(a.t)); j = np.clip(np.searchsorted(k, i, 'right') - 1, 0, len(k) - 2); u = (i - k[j]) / (k[j + 1] - k[j]); lq = slerp(a.lq[k[j]].reshape(-1, 4), a.lq[k[j + 1]].reshape(-1, 4), np.repeat(u, NB)).reshape(len(i), NB, 4); mix = lambda x: None if x is None else x[k[j]] * (1 - u)[:, None] + x[k[j + 1]] * u[:, None]; return lq, mix(a.pel), mix(a.wpn)
def _pts(P, Q):
    """points that must be right: hands, feet, elbows, head, and a point 45 cm along the weapon"""
    w = IDX['weapon_r']; return np.concatenate([P[:, KEYB], P[:, w:w + 1] + qrot(Q[:, w], np.array([0, 0, .45]))[:, None]], 1)
def pick_keys(a, tol=.004, fps=6, rounds=40):
    """key frames where the motion needs them: sparse in slow parts, dense in a blow. Allowed error = tol + 6 % of the way a hand or foot makes in 1/60 s. -> key indices (60 fps frames), largest error (m)"""
    X = _pts(a.P, a.Q); st = np.linalg.norm(np.diff(X, axis=0), axis=-1).max(1); st = np.maximum(np.r_[st, st[-1:]], np.r_[st[:1], st]); lim = tol + .06 * st; k = frames(a, fps); k = k if len(k) > 1 else np.array([0, len(a.t) - 1])
    for _ in range(rounds):
        lq, pel, wpn = rebuild(a, k); e = np.linalg.norm(_pts(*a.R.fk(lq, pel, wpn=wpn)) - X, axis=-1).max(1); x = e / lim; add = [k[j] + int(x[k[j]:k[j + 1] + 1].argmax()) for j in range(len(k) - 1) if k[j + 1] - k[j] > 1 and x[k[j]:k[j + 1] + 1].max() > 1]
        if not add: break
        k = np.unique(np.r_[k, add])
    return k, float(e.max())
def tracks(a, k, fingers=True):
    t = a.t[k]; o = []
    for b in range(NB):
        if b == 0 and np.abs(a.lq[:, 0] - [0, 0, 0, 1]).max() < 1e-6: continue
        if not fingers and any(NAMES[b].startswith(f) for f in FING): continue
        q = a.lq[k, b]; still = np.degrees(2 * np.arccos(np.clip(np.abs((q * q[0]).sum(-1)), 0, 1))).max() < .06
        o.append((b, 'rotation', t[:1] if still else t, q[:1] if still else q))
    o.append((1, 'translation', t, a.pel[k]))
    if a.wpn is not None: o.append((IDX['weapon_r'], 'translation', t, a.wpn[k]))
    return o
def meta(a, fps):
    m = {k: v for k, v in a.meta.items() if not k.startswith('_')}; m.update(loop=bool(a.loop), dur=round(a.dur, 4), fps=fps); return m
def names_of(x):
    """'a,b' | group | list | {game name: clip} -> [(game name, clip)]"""
    if isinstance(x, dict): return list(x.items())
    if isinstance(x, (list, tuple)): return [(n, n) for n in x]
    o = []
    for p in x.split(','):
        a, _, c = p.partition('='); o += [(a, c or a)] if (c or a) in clips.C else [(n, n) for n, (f, g) in clips.C.items() if p == 'all' or p in g]
    return list(dict.fromkeys(o))
def write_clips(path, skel, names, tol=.004, fingers=True, verbose=True, **opt):
    """animation-only GLB (skeleton nodes + clips). names: 'run,walk_patrol' | a group 'g2' | ['run'] | {'idle': 'sw_idle'} (name in the game: my clip).
    Load with GLTFLoader and play on any character that has the same skeleton (bones are found by name)."""
    R = people.get_rig(skel); g = GLB(); g.skeleton(R); rep = {}
    for o, n in names_of(names):
        a = clips.build(n, R, **opt); k, e = pick_keys(a, tol); f = round((len(k) - 1) / a.dur, 1); g.anim(o, tracks(a, k, fingers), dict(meta(a, f), clip=n)); rep[o] = dict(dur=round(a.dur, 2), fps=f, err_mm=round(e * 1000, 1))
    s = g.save(path)
    if verbose: print(f'{path}: {len(rep)} clips, {sum(r["dur"] for r in rep.values()):.1f} s, {s/1024:.0f} KB')
    return rep

def plain_colors(name, m):
    import check; return check.colors(name, m)
def write_body(path, name, level='near', clip_names=None):
    """test body in plain 'tights' colours (vertex colours) for the viewer; with eyes"""
    p = people.get(name); m = people.mesh(name, level); R = p.rig; g = GLB(); sc = g.node(name, scale=[round(p.scale, 5)] * 3, extras={'skel': p.skel, 'height': p.height}); g.skeleton(R, sc); sk = g.skin(R); mt = g.material('plain', (1, 1, 1, 1), .85); ps = [g.prim(m['v'], m['tri'], m['n'], None, m['W'], plain_colors(name, m), mt)]
    if level != 'far': e = people.eyes(name); ce = eye_colors(e); ps.append(g.prim(e['v'], e['tri'], e['n'], None, e['W'], ce, g.material('eye', (1, 1, 1, 1), .25)))
    g.mesh(ps, name + '_mesh', sk, sc); return g.save(path)
def eye_colors(e):
    v = e['v']; c = np.tile([.72, .70, .66], (len(v), 1))
    for s in (1, -1):
        i = np.where(v[:, 0] * s > 0)[0]; z = v[i, 2]; o = v[i].mean(0); d = np.hypot(v[i, 0] - o[0], v[i, 1] - o[1]); f = v[i, 2] > o[2]; c[i[f & (d < .0062)]] = (.02, .012, .008)
    return c
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'clips':
        r = write_clips(a[2], a[1], a[3])
        for k, v in r.items(): print('  ', k, v)
    elif a[0] == 'bodies':
        os.makedirs(OUT + '/bodies', exist_ok=True)
        for n in (a[1].split(',') if len(a) > 1 else people.PEOPLE): print(n, write_body(f'{OUT}/bodies/{n}.json', n) // 1024, 'KB')
