"""Crowd soldiers for game 3: the modelling kit (numpy only, no Blender).
Everything is built in the rest pose of the shared 'man' skeleton (tools/human), but with shorter legs, a bigger head, hands and feet (stylised, about 5 heads tall).
A Piece = lofted rings with a texture patch, bone weights and flags. Space: metres, +Y up, the man faces +Z, +X = his left."""
import sys, os, numpy as np
GAMES = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); sys.path.insert(0, GAMES + '/tools/human')
import people, rig, clips, crowd as hc
from rig import IDX, NAMES, NB, PARENT, qmul, qinv, qrot, q2m, unit
LEG, HEAD, HAND, FOOT = .87, 1.38, 1.32, 1.27      # proportions against the real body
R0 = people.get_rig('man'); ANK = float(R0.P[IDX['foot_l'], 1])
BONES = hc.KEEP; BI = {b: i for i, b in enumerate(BONES)}
def style_rig(R=R0, leg=LEG):
    """same rest rotations, shorter legs"""
    lp = R.lp.copy()
    for s in 'lr':
        for b in (f'calf_{s}', f'foot_{s}'): lp[IDX[b]] *= leg
    lp[IDX['pelvis'], 1] = ANK + (lp[IDX['pelvis'], 1] - ANK) * leg
    P = np.zeros((NB, 3))
    for i in range(NB): P[i] = lp[i] if PARENT[i] < 0 else P[PARENT[i]] + qrot(R.Q[PARENT[i]], lp[i])
    S = rig.Rig(P, R.Q, R.sole, 'crowd', R.height); return S
S = style_rig(); J = {n: S.P[IDX[n]].copy() for n in NAMES}; DY = J['pelvis'][1] - R0.P[IDX['pelvis']][1]      # how far the body above the hips has come down
M_ = np.array([-1, 1, 1.])

class Piece:
    """v n uv tri, W (n,24), patch name, region (0 nothing, 1 cloth, 2 second cloth, 3 skin), hull (gets an outline), opt = variant name"""
    def __init__(s, v, n, uv, tri, W, patch, region=0, hull=True, grid=None): s.v, s.n, s.uv, s.tri, s.W, s.patch, s.region, s.hull, s.grid, s.opt = np.asarray(v, float), np.asarray(n, float), np.asarray(uv, float), np.asarray(tri, int), W, patch, region, hull, grid, None
    def copy(s): return Piece(s.v.copy(), s.n.copy(), s.uv.copy(), s.tri.copy(), s.W.copy(), s.patch, s.region, s.hull, s.grid)
    def mirror(s):
        q = s.copy(); q.v = q.v * M_; q.n = q.n * M_; q.tri = q.tri[:, ::-1].copy(); m = [BI[b[:-1] + {'l': 'r', 'r': 'l'}[b[-1]]] if b[-2:] in ('_l', '_r') and b != 'weapon_r' else BI[b] for b in BONES]; q.W = s.W[:, m]; q.grid = None; return q
    def map(s, f): s.v = f(s.v); s.n = normals(s.v, s.tri, s.v if 0 else None) if 0 else s.n; return s
def wts(*d):
    """list of dicts bone->weight  ->  (n,24)"""
    W = np.zeros((len(d), len(BONES)))
    for i, x in enumerate(d):
        for b, w in x.items(): W[i, BI[b]] += w
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
def weld(v, tol=1e-4):
    k = np.round(v / tol).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); return inv.ravel()
def normals(v, tri, ids=None):
    """angle weighted; ids = vertices that share one normal"""
    a, b, c = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]; fn = np.cross(b - a, c - a); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); N = np.zeros_like(v); ids = np.arange(len(v)) if ids is None else ids
    for i, (p, q, r) in enumerate(((a, b, c), (b, c, a), (c, a, b))):
        x, y = unit(q - p), unit(r - p); w = np.arccos(np.clip((x * y).sum(1), -1, 1)); np.add.at(N, ids[tri[:, i]], fn * w[:, None])
    N = N[ids]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)

class Ring:
    """one cross section. c centre, ax / ay unit axes (ax = the man's left or the outer side, ay = front), rx, rf (front), rb (back), p = squareness, w = weights, v = place on the texture (None = by length), sharp = hard edge here, f(t) = extra radius factor"""
    def __init__(s, c, rx, rf, rb=None, ax=(1, 0, 0), ay=(0, 0, 1), p=2.2, w=None, v=None, sharp=False, f=None, d=None): s.c, s.rx, s.rf, s.rb, s.ax, s.ay, s.p, s.w, s.v, s.sharp, s.f, s.d = np.asarray(c, float), rx, rf, rf if rb is None else rb, unit(ax), unit(ay), p, w, v, sharp, f, d
    def pts(s, t):
        a = -np.pi / 2 + t * 2 * np.pi; c, q = np.cos(a), np.sin(a); k = (np.abs(c) ** s.p + np.abs(q) ** s.p) ** (-1 / s.p); k = k * (s.f(t) if s.f else 1); r = np.where(q > 0, s.rf, s.rb); o = s.c + np.outer(c * k * s.rx, s.ax) + np.outer(q * k * r, s.ay)
        return o if s.d is None else o + s.d(t)
def ring_w(r, ts): return wts(*[r.w(t) for t in ts]) if callable(r.w) else np.repeat(wts(r.w), len(ts), 0)
def warp_u(t, k):
    """more texture for the front: k = 1 nothing, > 1 the front half gets more"""
    x = (np.asarray(t, float) - .5) * 2; return .5 + .5 * np.sign(x) * np.abs(x) ** (1 / k)
def loft(rings, seg, patch, cap=(0, 0), region=0, hull=True, front=1., ts=None, tint_cap=None, close=True):
    """rings from bottom to top (or root to tip). cap 1 = closed with a fan; the seam is at the back (t = 0). front > 1: more texture for the front"""
    ts = np.linspace(0, 1, seg + 1) if ts is None else np.asarray(ts, float); seg = len(ts) - 1; V = np.array([r.pts(ts) for r in rings]); C = V[:, :-1].mean(1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=2).mean(1))]; L = L / max(L[-1], 1e-9); vv = np.array([L[i] if r.v is None else r.v for i, r in enumerate(rings)])
    rows, src = [], []
    for i, r in enumerate(rings): rows.append(i); src.append((i, 0)); (rows.append(i), src.append((i, 1))) if r.sharp and 0 < i < len(rings) - 1 else 0
    n = seg + 1; v = np.concatenate([V[i] for i in rows]); u = warp_u(ts, front) if front != 1 else ts; uv = np.concatenate([np.c_[u, np.full(n, vv[i])] for i in rows]); rw = [ring_w(r, ts) for r in rings]; W = np.concatenate([rw[i] for i in rows]); tri = []
    first = {}; last = {}
    for k, i in enumerate(rows): first.setdefault(i, k); last[i] = k
    # orientation: outward normals whatever the direction of the path
    flip = sum(np.dot(np.cross(rings[i].ax, rings[i].ay) + np.cross(rings[i + 1].ax, rings[i + 1].ay), C[i + 1] - C[i]) for i in range(len(rings) - 1)) > 0      # every piece of the path counts with its own frame: loops and paths that turn back are right too
    for i in range(len(rings) - 1):
        a, b = last[i] * n, first[i + 1] * n
        for j in range(seg):
            p, q, r, s = a + j, a + j + 1, b + j, b + j + 1
            for t in ((p, q, s), (p, s, r)): tri.append(t if flip else t[::-1])
    ids = weld(v); g = np.repeat([src[k][1] + 2 * src[k][0] for k in range(len(rows))], n); ids = np.unique(ids * 1000 + np.where([rings[src[k // n][0]].sharp for k in range(len(v))], g + 1, 0), return_inverse=True)[1]
    cv, cu, cw, ct = [], [], [], []; base = len(v)
    for e, i in ((0, 0), (1, len(rings) - 1)):
        if cap[e]:
            r = rings[i]; o = first[i] * n if e == 0 else last[i] * n; m = base + sum(len(x) for x in cv); own = cap[e] == 2      # 2 = hard edge
            ring = V[i]; cc = ring[:-1].mean(0)
            if own: cv.append(ring); cu.append(np.c_[u, np.full(n, vv[i])]); cw.append(rw[i]); o = m; m = o + n
            cv.append(cc[None]); cu.append([[.5, vv[i]]]); cw.append(rw[i][:-1].mean(0, keepdims=True)); up = (e == 1) == flip
            for j in range(seg): t = (o + j, o + j + 1, m); ct.append(t if up else t[::-1])
    if cv:
        k = np.concatenate(cv); v = np.r_[v, k]; uv = np.r_[uv, np.concatenate(cu)]; W = np.r_[W, np.concatenate(cw)]; tri += ct; ids = np.r_[ids, ids.max() + 1 + weld(k)] if len(k) else ids
    tri = np.array(tri); a = v[tri]; ar = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); tri = tri[ar > 1e-10]
    return Piece(v, normals(v, tri, ids), uv, tri, W, patch, region, hull, dict(V=V, v=vv, ts=ts, u=u))
def tube(path, r, seg, patch, w, cap=(1, 1), ref=(0, 1, 0), **k):
    """round (or r = (a, b) flat) tube along points; w one dict or one per point"""
    path = np.asarray(path, float); d = np.gradient(path, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); rr = r if isinstance(r, list) else [r] * len(path); ww = w if isinstance(w, (list, tuple)) else [w] * len(path); R = []
    for p, t, q, x in zip(path, d, rr, ww):
        a, b = q if isinstance(q, tuple) else (q, q); ax = np.cross(t, ref); ax = unit(ax) if np.linalg.norm(ax) > 1e-6 else unit(np.cross(t, (0, 0, 1))); ay = unit(np.cross(ax, t)); R.append(Ring(p, a, b, ax=ax, ay=ay, p=2., w=x))
    return loft(R, seg, patch, cap, **k)
def box(a, b, patch, w, uv=(0, 0, 1, 1), M=None, region=0, hull=True, taper=(1, 1, 1, 1), skip=''):
    """box from a to b with hard edges; every face shows the texture rectangle uv (u0, v0, u1, v1). skip: faces left out, letters of x X y Y z Z (small = low side). taper = (x, z) size of the top against the bottom, (x, y) size of the far end"""
    a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); c, h = (a + b) / 2, (b - a) / 2; V, N, U, T = [], [], [], []; F = {'X': (0, 1), 'x': (0, -1), 'Y': (1, 1), 'y': (1, -1), 'Z': (2, 1), 'z': (2, -1)}
    for k, (ax, s) in F.items():
        if k in skip: continue
        n = np.zeros(3); n[ax] = s; up = np.array([0, 1., 0]) if ax != 1 else np.array([0, 0, 1.]); rt = np.cross(up, n); o = len(V) * 4; q = []
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = n + rt * x + up * y; m = np.ones(3)
            if p[1] > 0: m[0] *= taper[0]; m[2] *= taper[1]
            if p[2] > 0: m[0] *= taper[2]; m[1] *= taper[3]
            q.append(c + p * h * m)
        V.append(q); q = np.array(q); nn = np.cross(q[1] - q[0], q[3] - q[0]); N.append([unit(nn)] * 4); U.append([(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]); T += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
    v = np.array(V).reshape(-1, 3); n = np.array(N).reshape(-1, 3)
    if M is not None: R, t = M; v = v @ np.asarray(R).T + t; n = n @ np.asarray(R).T
    return Piece(v, n, np.array(U).reshape(-1, 2), np.array(T), np.repeat(wts(w) if isinstance(w, dict) else w, len(v), 0), patch, region, hull)
def rot(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z); return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
def lerp(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t
def mix_w(a, b, t):
    d = {k: v * (1 - t) for k, v in a.items()}
    for k, v in b.items(): d[k] = d.get(k, 0) + v * t
    return d
def grid_sample(g, h, w):
    """positions and normals of a loft at every texel of its patch -> P, N (h, w, 3); row 0 = v 1 (top of the picture)"""
    U = (np.arange(w) + .5) / w; Vv = 1 - (np.arange(h) + .5) / h; V = g['V']; v = g['v']; k = np.arange(len(v)); o = np.argsort(v, kind='stable'); fi = np.interp(Vv, v[o], k[o].astype(float)); fj = np.interp(U, g['u'], np.arange(len(g['ts'])))
    i0 = np.clip(np.floor(fi).astype(int), 0, len(v) - 2); a = (fi - i0)[:, None, None]; j0 = np.clip(np.floor(fj).astype(int), 0, len(g['ts']) - 2); b = (fj - j0)[None, :, None]
    q = lambda A: (A[i0][:, j0] * (1 - b) + A[i0][:, j0 + 1] * b) * (1 - a) + (A[i0 + 1][:, j0] * (1 - b) + A[i0 + 1][:, j0 + 1] * b) * a
    P = q(V); C = V[:, :-1].mean(1); c = (C[i0] * (1 - a[:, 0]) + C[i0 + 1] * a[:, 0])[:, None]; dv = np.gradient(P, axis=0); du = np.gradient(P, axis=1); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); s = np.sign(((P - c) * N).sum(2, keepdims=True)); s[s == 0] = 1; return P, N * s
