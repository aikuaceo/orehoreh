"""MakeHuman / MPFB2 (CC0) source data -> numpy.
Space everywhere in tools/human: metres, +Y up, the person faces +Z, +X is the person's LEFT (same as glTF / three.js).

    import mh
    v = mh.shape(gender=1, age=.5, race=(1,0,0), muscle=.55, weight=.4, height=.4, proportions=.7, detail={'nose/nose-scale-vert-decr':.3})
        -> (19158,3) float array in metres, not yet moved to the ground
    mh.faces('body') / mh.face_uv('body') / mh.group('helper-tights')
"""
import os, json, gzip, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
GAMES = HERE
while not os.path.exists(GAMES + '/spec/common.md') and len(GAMES) > 3: GAMES = os.path.dirname(GAMES)
DEV = '_dev' if '/art/' in HERE[len(GAMES):] else ''      # a private copy under art/human/dev works with its own cache and output
SRC = os.path.join(os.path.dirname(GAMES), 'anny/anny/data/mpfb2')
CACHE = os.path.join(GAMES, 'art/human/cache' + DEV); PUB = os.path.join(GAMES, 'art/human/pub' + DEV)
os.makedirs(CACHE, exist_ok=True)

_base = None
def base():
    """dict: v (N,3) metres, uv (M,2), groups {name: (F,4) vertex index}, groups_uv {name: (F,4) uv index}"""
    global _base
    if _base is not None: return _base
    f = CACHE + '/base.npz'
    if not os.path.exists(f):
        V, T, G, GT, g = [], [], {}, {}, None
        for line in open(SRC + '/3dobjs/base.obj'):
            p = line.split()
            if not p: continue
            if p[0] == 'v': V.append([float(x) for x in p[1:4]])
            elif p[0] == 'vt': T.append([float(x) for x in p[1:3]])
            elif p[0] == 'g': g = p[1]; G.setdefault(g, []); GT.setdefault(g, [])
            elif p[0] == 'f':
                a = [q.split('/') for q in p[1:]]
                vi = [int(q[0]) - 1 for q in a]; ti = [int(q[1]) - 1 if len(q) > 1 and q[1] else -1 for q in a]
                if len(vi) == 3: vi.append(vi[2]); ti.append(ti[2])
                G[g].append(vi); GT[g].append(ti)
        d = {'v': np.array(V, np.float64) * .1, 'uv': np.array(T, np.float64)}
        for k in G: d['f|' + k] = np.array(G[k], np.int32).reshape(-1, 4); d['t|' + k] = np.array(GT[k], np.int32).reshape(-1, 4)
        np.savez_compressed(f, **d)
    z = np.load(f)
    _base = {'v': z['v'], 'uv': z['uv'], 'groups': {k[2:]: z[k] for k in z.files if k.startswith('f|')},
             'groups_uv': {k[2:]: z[k] for k in z.files if k.startswith('t|')}}
    return _base

_tg = {}
def target(name):
    """'macrodetails/asian-male-young' -> (index array, delta (n,3) metres)"""
    if name in _tg: return _tg[name]
    p = f'{SRC}/targets/{name}.target.gz'
    I, D = [], []
    with gzip.open(p, 'rt') as fh:
        for line in fh:
            if line[0] in '#\n': continue
            a = line.split()
            if len(a) >= 4: I.append(int(a[0])); D.append((float(a[1]), float(a[2]), float(a[3])))
    r = (np.array(I, np.int32), np.array(D, np.float64).reshape(-1, 3) * .1); _tg[name] = r; return r

def _mix(x, parts):
    """value 0..1 -> {name: weight} for the MakeHuman 'parts' tables"""
    for lo, hi, a, b in parts:
        if lo <= x <= hi:
            t = (x - lo) / (hi - lo); return {k: w for k, w in ((a, 1 - t), (b, t)) if k and w > 1e-6}
    return {}
AGE = [(0, .1875, 'baby', 'child'), (.1875, .5, 'child', 'young'), (.5, 1, 'young', 'old')]
MUS = [(0, .5, 'minmuscle', 'averagemuscle'), (.5, 1, 'averagemuscle', 'maxmuscle')]
WGT = [(0, .5, 'minweight', 'averageweight'), (.5, 1, 'averageweight', 'maxweight')]
PRO = [(0, .5, 'uncommonproportions', ''), (.5, 1, '', 'idealproportions')]
HGT = [(0, .5, 'minheight', ''), (.5, 1, '', 'maxheight')]

def macro_weights(gender=1., age=.5, race=(1, 0, 0), muscle=.5, weight=.5, height=.5, proportions=.5, cup=.5, firm=.5):
    out = {}
    G = {k: w for k, w in (('female', 1 - gender), ('male', gender)) if w > 1e-6}
    A, M, W, P, H = _mix(age, AGE), _mix(muscle, MUS), _mix(weight, WGT), _mix(proportions, PRO), _mix(height, HGT)
    C = _mix(cup, [(0, .5, 'mincup', 'averagecup'), (.5, 1, 'averagecup', 'maxcup')]); F = _mix(firm, [(0, .5, 'minfirmness', 'averagefirmness'), (.5, 1, 'averagefirmness', 'maxfirmness')])
    s = sum(race); R = {k: r / s for k, r in zip(('asian', 'caucasian', 'african'), race) if r > 0}
    for g, wg in G.items():
        for a, wa in A.items():
            for r, wr in R.items(): out[f'macrodetails/{r}-{g}-{a}'] = wg * wa * wr
            for m, wm in M.items():
                for w, ww in W.items():
                    k = wg * wa * wm * ww; out[f'macrodetails/universal-{g}-{a}-{m}-{w}'] = k
                    for p, wp in P.items(): out[f'macrodetails/proportions/{g}-{a}-{m}-{w}-{p}'] = k * wp
                    for h, wh in H.items(): out[f'macrodetails/height/{g}-{a}-{m}-{w}-{h}'] = k * wh
                    if g == 'female':
                        for c, wc in C.items():
                            for f, wf in F.items():
                                if c == 'averagecup' and f == 'averagefirmness': continue
                                out[f'breast/{g}-{a}-{m}-{w}-{c}-{f}'] = k * wc * wf
    return out

def shape(detail=None, **macro):
    v = base()['v'].copy()
    W = macro_weights(**macro)
    for k, w in (detail or {}).items():
        if k.startswith('*'):                     # '*eyes/eye-scale-decr' -> left and right
            a, b = k[1:].split('/'); W[f'{a}/l-{b}'] = W.get(f'{a}/l-{b}', 0) + w; W[f'{a}/r-{b}'] = W.get(f'{a}/r-{b}', 0) + w
        else: W[k] = W.get(k, 0) + w
    miss = []
    for k, w in W.items():
        if abs(w) < 1e-6: continue
        if not os.path.exists(f'{SRC}/targets/{k}.target.gz'): miss.append(k); continue
        i, d = target(k); np.add.at(v, i, d * w)
    if miss: print('mh: no target', miss)
    return v

_vg = None
def rng(name):
    """vertex index array of a named group from basemesh_vertex_groups.json"""
    global _vg
    if _vg is None: _vg = json.load(open(SRC + '/mesh_metadata/basemesh_vertex_groups.json'))
    return np.concatenate([np.arange(a, b + 1) for a, b in _vg[name]])
def cube(v, name): return v[rng(name)].mean(0)
def faces(g): return base()['groups'][g]
def face_uv(g): return base()['groups_uv'][g]

_w = None
def weights():
    """dict bone -> (index, weight) for the game_engine rig (all vertices, helpers included)"""
    global _w
    if _w is None:
        f = CACHE + '/weights_ge.npz'
        if not os.path.exists(f):
            j = json.load(open(SRC + '/rigs/standard/weights.game_engine.json'))['weights']; d = {}
            for b, l in j.items():
                a = np.array(l, np.float64).reshape(-1, 2); d['i|' + b] = a[:, 0].astype(np.int32); d['w|' + b] = a[:, 1]
            np.savez_compressed(f, **d)
        z = np.load(f); _w = {k[2:]: (z[k], z['w|' + k[2:]]) for k in z.files if k.startswith('i|')}
    return _w
def weight_matrix(bones, n=19158):
    W = np.zeros((n, len(bones)))
    for k, (i, w) in weights().items():
        if k in bones: W[i, bones.index(k)] = w
    return W

if __name__ == '__main__':
    b = base(); print(b['v'].shape, b['uv'].shape, {k: len(x) for k, x in b['groups'].items() if 'joint' not in k})
    v = shape(gender=1, age=.5, race=(1, 0, 0)); y = v[rng('body')][:, 1]; print('height', y.max() - y.min())
