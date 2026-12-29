"""Own character kit of game 3 (numpy, no Blender): scaled skeleton, lofts and sweeps, weights, painted atlas, toon preview, export.
Space: metres, +Y up, the person faces +Z, +X = the person's left. Clips of tools/human fit because the rest orientations never change."""
import sys, os, json, base64, ctypes, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); GAMES = os.path.abspath(HERE + '/../../..'); sys.path.insert(0, GAMES + '/tools/human')
import people, skin, mh, clips, grips, anim, bake
from rig import *
from PIL import Image, ImageFilter
from scipy.spatial import cKDTree
F = np.float32; _so = HERE + '/libgbuf.so'
if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(HERE + '/gbuf.c'): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', _so, HERE + '/gbuf.c', '-lm'])
_L = ctypes.CDLL(_so); _fp = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); _ip = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_int)); _up = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)); _cf = ctypes.c_float
def ss(a, b, x): d = np.asarray(b, float) - a; t = np.clip((np.asarray(x, float) - a) / np.where(np.abs(d) > 1e-9, d, 1e-9), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return np.asarray(a) + (np.asarray(b) - np.asarray(a)) * t
def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)])
def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def catmull(P, n, closed=False, t=None):
    """smooth curve through the points P (k,d) with n samples (chord length parameter)"""
    P = np.asarray(P, float); d = np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1); u = np.r_[0, np.cumsum(np.maximum(d, 1e-6))]; u /= u[-1]; from scipy.interpolate import PchipInterpolator, CubicSpline
    x = np.linspace(0, 1, n) if t is None else np.asarray(t, float); return CubicSpline(u, P, bc_type='natural')(x) if len(P) > 2 else P[0] + (P[1] - P[0]) * x[:, None]
def pch(xs, ys, x):
    from scipy.interpolate import PchipInterpolator; return PchipInterpolator(xs, ys, axis=0)(np.clip(x, xs[0], xs[-1]))

# ------------------------------------------------------------------ skeleton with other proportions + extra bones
class Sk:
    def __init__(s, base='man', S=1., legs=1., trunk=1., neck=1., shoulder=1., arms=1., hands=1., head=1., feet=None, hips=1., body=None):
        R = people.get_rig(base); s.A = R; feet = feet or legs; f = np.ones(NB)
        for i, n in enumerate(NAMES):
            b = n[:-2] if n[-2:] in ('_l', '_r') else n
            f[i] = {'spine_01': trunk, 'spine_02': trunk, 'spine_03': trunk, 'neck_01': trunk, 'head': neck, 'clavicle': trunk, 'upperarm': shoulder, 'upperarm_twist_01': shoulder, 'lowerarm': arms, 'lowerarm_twist_01': arms, 'hand': arms, 'weapon_r': hands, 'weapon': hands, 'thigh': legs, 'calf': legs, 'foot': legs, 'ball': feet}.get(b, hands if b.split('_')[0] in FING else 1.)
        lp = R.lp * f[:, None] * S; an = R.P[IDX['foot_l']][1]; lp[1] = R.lp[1] * [1, 0, 1] * S + np.array([0, (legs * (R.P[1][1] - an) + feet * an) * S, 0]); lp[IDX['thigh_l']][0] *= hips; lp[IDX['thigh_r']][0] *= hips
        P = np.zeros((NB, 3)); Q = np.zeros((NB, 4))
        for i in range(NB):
            p = PARENT[i]
            if p < 0: P[i], Q[i] = lp[i], R.lq[i]
            else: P[i] = P[p] + qrot(Q[p], lp[i]); Q[i] = qmul(Q[p], R.lq[i])
        s.rig = Rig(P, Q, R.sole * feet * S, 'x', R.height * S); s.f = f; s.S = S; s.k = dict(legs=legs * S, feet=feet * S, hands=hands * S, head=head * S, trunk=trunk * S, arms=arms * S, neck=neck * S); s.names = list(NAMES); s.parent = [int(p) for p in PARENT]; s.P = [p.copy() for p in P]; s.Q = [q.copy() for q in Q]; s.extra = {}; s.body = body or {'man': 'man_kr', 'woman': 'woman_kr', 'child': 'child_kr', 'elder_man': 'elder_man_kr', 'elder_woman': 'elder_woman_kr'}[base]; s.warp()
    def i(s, n): return s.names.index(n)
    def p(s, n): return np.array(s.P[s.i(n)])
    def add(s, name, parent, head, d, x=(1, 0, 0)):
        """extra bone: Y axis along d. Returns its index"""
        s.names.append(name); s.parent.append(s.i(parent)); s.P.append(np.asarray(head, float)); s.Q.append(frame(np.asarray(d, float), np.asarray(x, float))); return len(s.names) - 1
    def chain(s, name, parent, pts, x=(1, 0, 0), **spring):
        """extra chain through the points pts (k+1): k bones name1..k, with spring settings for the game"""
        pts = np.asarray(pts, float); ids = []
        for k in range(len(pts) - 1): ids.append(s.add(f'{name}{k+1}', parent if k == 0 else f'{name}{k}', pts[k], pts[k+1] - pts[k], x))
        s.extra[name] = dict(bones=ids, tip=[round(float(x), 4) for x in qrot(qinv(s.Q[-1]), pts[-1] - pts[-2])], **spring); return ids
    @property
    def nb(s): return len(s.names)
    def warp(s):
        """the realistic body moved to these proportions: a mannequin to fit clothes to, and the source of hands and weights"""
        A, B = s.A, s.rig; p = people.get(s.body); M = np.zeros((NB, 3, 4)); k = s.k
        for i, n in enumerate(NAMES):
            b, _, sd = n.rpartition('_'); st = np.array([k['trunk']] * 3)
            if b in people.CHILDLEN: a, c = (f'{b.replace("_twist_01", "")}_{sd}', f'{people.CHILDLEN[b]}_{sd}'); L = B.len(a, c) / A.len(a, c); th = k['arms'] if 'arm' in b else k['legs'] if b in ('thigh', 'calf') else k['feet'] if b == 'foot' else k['trunk']; st = np.array([th, L, th])
            elif n == 'head': st[:] = k['head']
            elif n == 'neck_01': st[:] = [k['trunk'], k['neck'], k['trunk']]
            elif b == 'hand' or b[:-3] in FING: st[:] = k['hands']
            elif b == 'ball': st[:] = k['feet']
            R = q2m(B.Q[i]) @ np.diag(st) @ q2m(A.Q[i]).T; M[i, :, :3] = R; M[i, :, 3] = B.P[i] - R @ A.P[i]
        s.bv = skin.lbs(p.v, p.W, M); s.bW = p.W; r = mh.rng('body'); s.br = np.arange(19158)[r] if isinstance(r, slice) else np.asarray(r); s.tree = cKDTree(s.bv[s.br])
    def wt(s, v, k=8, drop=(), keep=None, sharp=2.):
        """weights from the nearest skin points"""
        v = np.asarray(v, float); W = s.bW[s.br].copy()
        for d in drop: W[:, [i for i, n in enumerate(NAMES) if n.startswith(d)]] = 0
        if keep is not None: W[:, [i for i, n in enumerate(NAMES) if not any(n.startswith(q) for q in keep)]] = 0
        ok = W.sum(1) > .3; t = cKDTree(s.bv[s.br][ok]) if (drop or keep) else s.tree; W = W[ok] if (drop or keep) else W; d, i = t.query(v, k=k); w = 1 / np.maximum(d, .002) ** sharp; w /= w.sum(1, keepdims=True); return pad((W[i] * w[..., None]).sum(1), s.nb)
    def one(s, v, name): W = np.zeros((len(v), s.nb)); W[:, s.i(name)] = 1; return W
    def along(s, v, names, pts, blend=.06):
        """weights along a line of joints: bone k rules between pts[k] and pts[k+1], soft change over blend metres"""
        v = np.asarray(v, float); pts = np.asarray(pts, float); n = len(names); L = np.linalg.norm(np.diff(pts, axis=0), axis=1); cum = np.r_[0, np.cumsum(L)]; best = np.full(len(v), 1e9); t = np.zeros(len(v))
        for k in range(len(pts) - 1): e = pts[k+1] - pts[k]; u = ((v - pts[k]) @ e) / (e @ e); lo = 0. if k else -9.; hi = 1. if k < len(pts) - 2 else 9.; u = np.clip(u, lo, hi); d = np.linalg.norm(v - pts[k] - u[:, None] * e, axis=1); m = d < best - 1e-6; best[m] = d[m]; t[m] = cum[k] + u[m] * L[k]
        W = np.zeros((len(v), s.nb)); w = np.ones((len(v), n))
        for k in range(1, n): a = ss(cum[k] - blend, cum[k] + blend, t); w[:, k] *= a; w[:, :k] *= (1 - a)[:, None]
        w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
        for k, q in enumerate(names): W[:, s.i(q)] += w[:, k]
        return W
def pad(W, n): return W if W.shape[1] == n else np.concatenate([W, np.zeros((len(W), n - W.shape[1]))], 1)

# ------------------------------------------------------------------ surfaces
def vnormals(v, tri, tol=1e-5):
    """smooth normals, points at the same place share them"""
    k = np.round(v / tol).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); a, b, c = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]; fn = np.cross(b - a, c - a); n = np.zeros((inv.max() + 1, 3))
    l = lambda x: np.maximum(np.linalg.norm(x, axis=1), 1e-12); an = lambda p, q: np.arccos(np.clip((p * q).sum(1) / (l(p) * l(q)), -1, 1)); fu = fn / l(fn)[:, None]
    for i, w in ((0, an(b - a, c - a)), (1, an(c - b, a - b)), (2, an(a - c, b - c))): np.add.at(n, inv[tri[:, i]], fu * w[:, None])
    n = n[inv]; return n / l(n)[:, None]
def skyline(R, W, H):
    """bottom-left skyline packing. R [(w, h)] -> [(x, y)] or None"""
    o = sorted(range(len(R)), key=lambda i: (-R[i][1], -R[i][0])); seg = [(0, 0, W)]; out = [None] * len(R)
    for i in o:
        w, h = R[i]; best = None
        for a in range(len(seg)):
            x = seg[a][0]
            if x + w > W + 1e-9: break
            y = 0; b = a; left = w
            while left > 1e-9: y = max(y, seg[b][1]); left -= seg[b][2] - (0 if b > a else 0); b += 1
            if y + h > H + 1e-9: continue
            if best is None or (y + h, x) < best[:2]: best = (y + h, x, y)
        if best is None: return None
        t, x, y = best; out[i] = (x, y); n = []
        for sx, sy, sw in seg:
            if sx + sw <= x + 1e-9 or sx >= x + w - 1e-9: n.append((sx, sy, sw)); continue
            if sx < x - 1e-9: n.append((sx, sy, x - sx))
            if sx + sw > x + w + 1e-9: n.append((x + w, sy, sx + sw - x - w))
        n.append((x, t, w)); n.sort(); seg = [n[0]]
        for q in n[1:]:
            if abs(q[1] - seg[-1][1]) < 1e-9: seg[-1] = (seg[-1][0], seg[-1][1], seg[-1][2] + q[2])
            else: seg.append(q)
    return out
class Part:
    """v (n,3), tri, st (n,2) surface coordinates 0..1, size (metres in s and t), W (n, bones), paint = name of the paint function"""
    def __init__(s, name, v, tri, st, size, W=None, paint=None, dens=1., rect_of=None, n=None, **meta):
        s.name, s.v, s.tri, s.st, s.size, s.W, s.paint, s.dens, s.rect_of, s.n, s.meta = name, np.asarray(v, float), np.asarray(tri, np.int32), np.asarray(st, float), size, W, paint or name, dens, rect_of, n, meta
    def keep(s, mask):
        """keeps only some triangles, drops unused points and crops the texture share"""
        u, inv = np.unique(s.tri[mask], return_inverse=True); s.tri = inv.reshape(-1, 3).astype(np.int32); st = s.st[u]; lo, hi = st.min(0), st.max(0); d = np.maximum(hi - lo, 1e-9); s.st = (st - lo) / d; s.size = (s.size[0] * d[0], s.size[1] * d[1]); s.v = s.v[u]; s.W = None if s.W is None else s.W[u]; s.n = None if s.n is None else s.n[u]
        if s.meta.get('on') is not None: s.meta['on'] = s.meta['on'][u]
        for k, b in (s.meta.get('blocks') or {}).items(): s.meta['blocks'][k] = [(b[0] - lo[0]) / d[0], (b[1] - lo[0]) / d[0], (b[2] - lo[1]) / d[1], (b[3] - lo[1]) / d[1]]
        return s
    def islands(s, gap=.004):
        """separate texture islands are packed tightly again"""
        q = np.round(s.st * 1e5).astype(int); _, g = np.unique(q, axis=0, return_inverse=True); g = g.ravel(); r = np.arange(g.max() + 1)
        def f(a):
            while r[a] != a: r[a] = r[r[a]]; a = r[a]
            return a
        for a, b, c in g[s.tri]: x = f(a); r[f(b)] = x; r[f(c)] = x
        root = np.array([f(a) for a in g]); ids = np.unique(root); m = s.st * np.array(s.size); L = [(np.where(root == i)[0]) for i in ids]; B = [(m[i].max(0) - m[i].min(0) + gap) for i in L]; best = None
        for W in np.linspace(max(b[0] for b in B), sum(b[0] for b in B), 24):
            P = skyline([(b[0], b[1]) for b in B], W, 1e9)
            if P is None: continue
            w, h = max(p[0] + b[0] for p, b in zip(P, B)), max(p[1] + b[1] for p, b in zip(P, B))
            if best is None or w * h < best[0]: best = (w * h, w, h, P)
        _, w, h, P = best; o = np.zeros_like(m)
        for i, p in zip(L, P): o[i] = m[i] - m[i].min(0) + p + gap / 2
        s.st = o / [w, h]; s.size = (w, h); return s
    def mirror(s, name, sk, share=True):
        """right side from the left one; weights change sides"""
        W = np.zeros_like(s.W)
        for i, q in enumerate(sk.names[:s.W.shape[1]]):
            if not s.W[:, i].any(): continue
            m = q[:-2] + ('_r' if q.endswith('_l') else '_l') if q[-2:] in ('_l', '_r') else swap(q); W[:, sk.i(m) if m in sk.names else i] += s.W[:, i]
        return Part(name, s.v * [-1, 1, 1], s.tri[:, ::-1], s.st, s.size, W, s.paint, s.dens, s.name if share else None, None if s.n is None else s.n * [-1, 1, 1], **s.meta)
def swap(q):
    """'skL_f2' <-> 'skR_f2' (extra bones carry L or R before the underscore)"""
    import re; m = re.match(r'^([a-z]+)([LR])(_.*|\d*)$', q); return q if not m else m[1] + ('R' if m[2] == 'L' else 'L') + m[3]
def grid(P, closed=True, flip=False, auto=None):
    """rows R (up), columns C (counter-clockwise seen from above): outward faces. -> v, tri, st, size"""
    P = np.asarray(P, float)
    if closed: P = np.concatenate([P, P[:, :1]], 1)
    R, C, _ = P.shape; ix = np.arange(R * C).reshape(R, C); a, b, c, d = ix[:-1, :-1].ravel(), ix[:-1, 1:].ravel(), ix[1:, 1:].ravel(), ix[1:, :-1].ravel(); tri = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); v = P.reshape(-1, 3)
    ds = np.linalg.norm(np.diff(P, axis=1), axis=2); dt = np.linalg.norm(np.diff(P, axis=0), axis=2); s = np.concatenate([np.zeros((R, 1)), np.cumsum(ds, 1)], 1); w = s[:, -1].max(); sm = np.concatenate([[0], np.cumsum(ds.mean(0))]); s = np.tile(sm / max(sm[-1], 1e-9), (R, 1)); t = np.r_[0, np.cumsum(dt.mean(1))]; h = t[-1]; t = np.tile((t / max(h, 1e-9))[:, None], (1, C))
    area = lambda q: np.linalg.norm(np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]]), axis=1); tri = tri[area(tri) > 1e-10]
    if auto is not None:
        n = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]); c = v[tri].mean(1); o = np.asarray(auto, float); o = o if o.ndim == 1 else np.repeat(o, C, 0)[tri].mean(1); flip = ((c - o) * n).sum() < 0
    if flip: tri = tri[:, ::-1]
    return v, tri, np.stack([s, t], -1).reshape(-1, 2), (float(w), float(h))
def loft(path, X, Z, a, b, C=16, p=2., phase=0., closed=True, cap=(False, False), prof=None):
    """rings along a path. X, Z = axes of the ring plane (R,3), a = half width along X, b = half width along Z (or (front, back)), p = superellipse power. Angle 0 = +Z, goes to +X"""
    path = np.asarray(path, float); R = len(path); X = np.broadcast_to(X, (R, 3)); Z = np.broadcast_to(Z, (R, 3)); th = np.linspace(0, 2 * np.pi, C, endpoint=False) + phase; a = np.broadcast_to(a, (R,)); b = np.asarray(b, float); bf, bb = (b[..., 0], b[..., 1]) if b.ndim and b.shape[-1] == 2 and b.ndim == 2 else (b, b); bf = np.broadcast_to(bf, (R,)); bb = np.broadcast_to(bb, (R,)); p = np.broadcast_to(p, (R,))
    s, c = np.sin(th), np.cos(th); e = (2 / p)[:, None]; x = np.sign(s) * np.abs(s) ** e * a[:, None]; z = np.sign(c) * np.abs(c) ** e * np.where(c > 0, bf[:, None], bb[:, None])
    if prof is not None: k = prof(np.arange(R)[:, None], th[None]); x = x * k; z = z * k
    P = path[:, None] + x[..., None] * X[:, None] + z[..., None] * Z[:, None]
    if cap[0]: P = np.concatenate([np.repeat(path[None, :1], C, 1), P])
    if cap[1]: P = np.concatenate([P, np.repeat(path[None, -1:], C, 1)])
    return P
def tangents(path): path = np.asarray(path, float); t = np.gradient(path, axis=0); return unit(t)
def sweep(path, w, h, up, C=6, p=2., roll=0., cap=(True, True), closed=True, prof=None):
    """tube along a path with half widths w (sideways) and h (along up). up = reference direction(s) -> P (R,C,3), and the frames (T, X, U)"""
    path = np.asarray(path, float); T = tangents(path); U = np.broadcast_to(np.asarray(up, float), path.shape); U = unit(U - (U * T).sum(1, keepdims=True) * T); X = np.cross(U, T); r = np.radians(np.broadcast_to(roll, (len(path),)))[:, None]; U, X = U * np.cos(r) + X * np.sin(r), X * np.cos(r) - U * np.sin(r); return loft(path, X, U, w, h, C, p, 0., closed, cap, prof), (T, X, U)

# ------------------------------------------------------------------ assembly: atlas, paint, preview, export
def noline(p): return bool(p.meta.get('noline', p.meta.get('lining', p.paint in ('lining', 'cuffin'))))
class Asm:
    def __init__(s, sk, name, size=1024): s.sk, s.name, s.size, s.parts = sk, name, size, []; s.flags = {}
    def add(s, *ps):
        for p in ps: s.parts.append(p)
        return ps[-1]
    def pack(s, margin=3, patches=None):
        """packing into the unit square with the best common scale. patches: [(name, block of the face part, kwargs)] = copies of a face area with another expression"""
        own = [p for p in s.parts if not p.rect_of]; S = s.size; fk = next((k for k, p in enumerate(own) if p.meta.get('blocks')), None); PT = patches or []
        def tryit(px):
            it = [(max(6, int(np.ceil(p.size[0] * p.dens * px))), max(6, int(np.ceil(p.size[1] * p.dens * px)))) for p in own]; bl = []
            for nm, blk, kw in PT: s0, s1, t0, t1 = own[fk].meta['blocks'][blk]; w, h = it[fk]; x0, x1, y0, y1 = int(np.floor(s0 * w)), int(np.ceil(s1 * w)), int(np.floor((1 - t1) * h)), int(np.ceil((1 - t0) * h)); bl.append((x0, y0, x1 - x0, y1 - y0))
            A = it + [(b[2], b[3]) for b in bl]; P = skyline([(w + 2 * margin, h + 2 * margin) for w, h in A], S, S); return None if P is None else ([(x + margin, y + margin, w, h) for (x, y), (w, h) in zip(P, A)], bl)
        lo, hi = 20., 8000.
        for _ in range(24):
            m = (lo * hi) ** .5
            if tryit(m): lo = m
            else: hi = m
        r, bl = tryit(lo); s.px = lo; R = {}; s.pt = []; s.face = None
        for k, p in enumerate(own): R[p.name] = p.rect = np.array(r[k], float) / S
        if PT:
            fx, fy = r[fk][:2]; s.fpart = own[fk]; at = {}
            for (nm, blk, kw), b, d in zip(PT, bl, r[len(own):]): src = (fx + b[0], fy + b[1], b[2], b[3]); s.pt.append((src, (d[0], d[1]), kw)); at.setdefault(blk, {})[nm] = [round((d[0] - src[0]) / S, 7), round(-(d[1] - src[1]) / S, 7)]; at.setdefault('_' + blk, [round(src[0] / S, 6), round(1 - (src[1] + src[3]) / S, 6), round((src[0] + src[2]) / S, 6), round(1 - src[1] / S, 6)])
            s.face = dict(eye=at.get('_eye', [0, 0, 0, 0]), mouth=at.get('_mouth', [0, 0, 0, 0]), at=at.get('eye', {}), mat=at.get('mouth', {}))
        for p in s.parts:
            if p.rect_of: p.rect = R[p.rect_of]
            x, y, w, h = p.rect; p.uv = np.stack([x + p.st[:, 0] * w, 1 - (y + (1 - p.st[:, 1]) * h)], 1)
        return s
    def join(s):
        o = 0; T = []; s.first = []; s.parts.sort(key=noline); s.nl = sum(len(p.tri) for p in s.parts if not noline(p))      # linings last: they get no outline
        for p in s.parts:
            if p.n is None: p.n = vnormals(p.v, p.tri)
            s.first.append(o); T.append(p.tri + o); o += len(p.v)
        s.v = np.concatenate([p.v for p in s.parts]); s.n = unit(np.concatenate([p.n for p in s.parts])); s.uv = np.concatenate([p.uv for p in s.parts]); s.st = np.concatenate([p.st for p in s.parts]); s.tri = np.concatenate(T).astype(np.int32); W = np.concatenate([pad(p.W, s.sk.nb) for p in s.parts]); o = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, o, 0, 1); W[W < .01] = 0; s.W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); s.pid = np.concatenate([np.full(len(p.v), k) for k, p in enumerate(s.parts)]); s.tp = s.pid[s.tri[:, 0]]
        # outline normals: like core/toon.js smoothNormals (same place = same normal), but never across parts
        s.on = np.concatenate([p.meta.get('on') if p.meta.get('on') is not None else vnormals(p.v, p.tri, 1e-4) for p in s.parts]); return s
    def ao(s, nd=80, maxd=.45): s.occ = bake.occlusion(s.v, s.n, [(s.v, s.tri)], nd=nd, res=600, maxd=maxd); return s.occ
    def paint(s, funcs, ss_=2, ctx=None):
        """funcs {paint name: f(c) -> rgb (n,3) sRGB or (rgb, alpha)}; c has p n s t ao part sk"""
        S = s.size * ss_; own = [k for k, p in enumerate(s.parts) if not p.rect_of]; im = np.zeros((S * S, 4), F); cov = np.zeros(S * S, np.uint8); s.ctx = ctx or {}
        for k in own:
            p = s.parts[k]; f0 = s.first[k]; q = np.ascontiguousarray(p.uv[p.tri].reshape(-1, 6), F); x, y, w, h = p.rect * S; pad_ = 4 * ss_; X0, Y0, X1, Y1 = int(max(0, x - pad_)), int(max(0, y - pad_)), int(min(S, x + w + pad_ + 1)), int(min(S, y + h + pad_ + 1)); idm = np.full(S * S, -1, np.int32) if k == own[0] else idm; bc = np.zeros((S * S, 2), F) if k == own[0] else bc; _L.uvid(S, len(p.tri), _fp(q), _cf(1.6), _ip(idm), _fp(bc)); win = idm.reshape(S, S)[Y0:Y1, X0:X1]; yy, xx = np.nonzero(win >= 0); i = (yy + Y0) * S + xx + X0; own_tri = idm[i].copy(); win[:] = -1      # only this part's window: the atlas is not searched again for every part
            if not len(i): continue
            b = np.c_[bc[i], 1 - bc[i].sum(1)][..., None]; tr = p.tri[own_tri]; g = lambda a: (a[tr] * b).sum(1); c = Ctx(); c.p, c.n, c.part, c.sk = g(p.v), unit(g(p.n)), p, s.sk; st = g(p.st); c.s, c.t = st[:, 0], st[:, 1]; c.ao = (s.occ[f0:f0 + len(p.v)][tr][..., None] * b).sum(1)[:, 0] if hasattr(s, 'occ') else np.ones(len(i)); c.x = s.ctx; c.px = 1. / (s.px * p.dens * ss_); r = funcs[p.paint](c); rgb, al = r if isinstance(r, tuple) else (r, 1.)
            im[i, :3] = np.clip(rgb, 0, 1); im[i, 3] = al; cov[i] = 1
            for (sx, sy, sw, sh), (dx, dy), kw in (s.pt if getattr(s, 'pt', None) and p is s.fpart else ()):
                xi, yi = i % S, i // S; m = (xi >= sx * ss_) & (xi < (sx + sw) * ss_) & (yi >= sy * ss_) & (yi < (sy + sh) * ss_); c2 = Ctx(); c2.__dict__.update(c.__dict__)
                for q in ('p', 'n', 's', 't', 'ao'): setattr(c2, q, getattr(c, q)[m])
                j = (yi[m] + (dy - sy) * ss_) * S + xi[m] + (dx - sx) * ss_; im[j, :3] = np.clip(funcs[p.paint](c2, **kw), 0, 1); im[j, 3] = 1; cov[j] = 1
        _L.spread(S, 4, _fp(im), _up(cov), 10 * ss_); a = im.reshape(S, S, 4).reshape(s.size, ss_, s.size, ss_, 4).mean((1, 3)); c2 = cov.reshape(S, S)[::ss_, ::ss_]; m = a[..., :3][c2 > 0].mean(0) if (c2 > 0).any() else 0; a[c2 == 0, :3] = m; s.tex = np.clip(a, 0, 1); return s.tex
    def export(s, path, tex=None, q=86, extra=None):
        """compact pack: {meta, b64}. positions int16 in a box, normals int8, uv uint16, 4 weights uint8, index uint16"""
        lo, hi = s.v.min(0), s.v.max(0); sc = (hi - lo) / 65535; blob = bytearray(); acc = {}
        def put(n, a):
            while len(blob) % 4: blob.append(0)
            acc[n] = [len(blob), int(a.size)]; blob.extend(np.ascontiguousarray(a).tobytes())
        put('p', np.round((s.v - lo) / sc).astype(np.uint16)); put('n', np.round(s.n * 127).astype(np.int8)); put('o', np.round(s.on * 127).astype(np.int8)); put('u', np.clip(np.round(s.uv * 65535), 0, 65535).astype(np.uint16)); o = np.argsort(-s.W, 1)[:, :4]; w = np.take_along_axis(s.W, o, 1); w8 = np.floor(w * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); put('j', o.astype(np.uint8)); put('w', w8.astype(np.uint8)); put('i', s.tri.astype(np.uint16) if len(s.v) < 65536 else s.tri.astype(np.uint32))
        sk = s.sk; R = Rig2(sk); meta = dict(v=1, name=s.name, k={k: round(float(v), 5) for k, v in sk.k.items()}, ankle0=round(float(sk.A.P[IDX['foot_l']][1]), 5), nv=len(s.v), nt=len(s.tri), nl=s.nl, lo=[round(float(x), 6) for x in lo], sc=[float('%.8g' % x) for x in sc], acc=acc, height=round(float(sk.rig.height), 4), bones=[[sk.names[i], sk.parent[i], [round(float(x), 5) for x in R.lp[i]], [round(float(x), 6) for x in R.lq[i]]] for i in range(sk.nb)], chains=sk.extra, groups=[[p.name, int(sum(len(q.tri) for q in s.parts[:k])) * 3, len(p.tri) * 3] for k, p in enumerate(s.parts)], **(dict(face=s.face) if getattr(s, 'face', None) else {}), **(extra or {}))
        json.dump({'meta': meta, 'b64': base64.b64encode(bytes(blob)).decode()}, open(path + '.tmp', 'w'), separators=(',', ':')); os.replace(path + '.tmp', path); return os.path.getsize(path)
    def save_tex(s, path, q=86, tex=None):
        a = s.tex if tex is None else tex; im = Image.fromarray(np.round(a * 255).astype(np.uint8), 'RGBA'); im = im if (a[..., 3] < .996).any() else im.convert('RGB'); im.save(path + '.tmp', 'WEBP', quality=q, method=6, exact=True); os.replace(path + '.tmp', path); return os.path.getsize(path)
class Ctx: pass
class Rig2:
    def __init__(s, sk):
        n = sk.nb; s.lp = np.zeros((n, 3)); s.lq = np.zeros((n, 4))
        for i in range(n):
            p = sk.parent[i]
            if p < 0: s.lp[i], s.lq[i] = sk.P[i], sk.Q[i]
            else: s.lp[i] = qrot(qinv(sk.Q[p]), sk.P[i] - sk.P[p]); s.lq[i] = qmul(qinv(sk.Q[p]), sk.Q[i])

# ------------------------------------------------------------------ pose + toon preview (same formulas as core/toon.js)
def pose_mats(sk, lq=None, pel=None, wpn=None):
    """matrices (nb,3,4) for one pose; extra bones stay fixed to their parents"""
    R = Rig2(sk); n = sk.nb; P = np.zeros((n, 3)); Q = np.zeros((n, 4)); M = np.zeros((n, 3, 4))
    for i in range(n):
        p = sk.parent[i]; l = R.lp[i]; q = R.lq[i]
        if i < NB and lq is not None: q = lq[i]
        if i == 1 and pel is not None: l = pel
        if i == IDX['weapon_r'] and wpn is not None: l = wpn
        if p < 0: P[i], Q[i] = l, q
        else: P[i] = P[p] + qrot(Q[p], l); Q[i] = qmul(Q[p], q)
        d = qmul(Q[i], qinv(sk.Q[i])); m = q2m(d); M[i, :, :3] = m; M[i, :, 3] = P[i] - m @ sk.P[i]
    return M, P, Q
SUN, SHADE = lin(hexc('#fff0d2')) * 1.12, lin(hexc('#6f62a0')); MIDC = lin(hexc('#6f62a0')) * .44 + SUN * .56; RIMC = lin(hexc('#ffe9c4'))
def preview(items, w=700, h=900, eye=(0, 1.2, 4), at=(0, .9, 0), fov=30, sun=(-.45, .78, .42), bg=('#8fa3ad', '#6d7a64'), aa=2, line=1.4, res_h=390, steps=(.4, .6, .035), rim=(.55, .56), ground=0., shadow=True, path=None, flat=False):
    """items [(v, n, on, tri, uv, tex)] -> toon picture"""
    W, H = w * aa, h * aa; eye = np.asarray(eye, float); f = unit(np.asarray(at, float) - eye); r = unit(np.cross(f, (0, 1, 0))); u = np.cross(r, f); fl = (H / 2) / np.tan(np.radians(fov) / 2); rgb = np.zeros((H, W, 3)); g = np.linspace(0, 1, H)[:, None, None]; rgb[:] = lin(hexc(bg[0])) * (1 - g) + lin(hexc(bg[1])) * g; sunv = unit(np.asarray(sun, float))
    def proj(v): p = v - eye; z = p @ f; return np.stack([W / 2 + (p @ r) / np.maximum(z, 1e-3) * fl, H / 2 - (p @ u) / np.maximum(z, 1e-3) * fl, z], 1).astype(F)
    zb = np.full(W * H, 1e9, F); idm = np.full(W * H, -1, np.int32); bc = np.zeros((W * H, 2), F); base = 0; D = []
    if ground is not None:      # ground disc with a simple flat shadow
        a = np.linspace(0, 2 * np.pi, 49); G_ = np.c_[np.cos(a) * 6, np.full(49, ground - .002), np.sin(a) * 6]; G_ = np.r_[[[0, ground - .002, 0]], G_]; t = np.array([[0, i + 1, i + 2] for i in range(48)], np.int32); gz = np.full(W * H, 1e9, F); gi = np.full(W * H, -1, np.int32); gb = np.zeros((W * H, 2), F); _L.gbuf(W, H, len(t), _ip(t), _fp(proj(G_)), 0, 0, _cf(0), _fp(gz), _ip(gi), _fp(gb)); m = gi >= 0; col = np.zeros((W * H, 3)); col[m] = lin(hexc('#8b8a66')); sh = np.zeros(W * H, bool)
        if shadow:
            for v, n, on, tri, uv, tex, *_n in items: q = v - np.outer((v[:, 1] - ground) / sunv[1], sunv); q[:, 1] = ground; z2 = np.full(W * H, 1e9, F); i2 = np.full(W * H, -1, np.int32); b2 = np.zeros((W * H, 2), F); tr = np.ascontiguousarray(tri, np.int32); _L.gbuf(W, H, len(tr), _ip(tr), _fp(proj(q)), 0, 0, _cf(0), _fp(z2), _ip(i2), _fp(b2)); sh |= i2 >= 0
            col[sh & m] *= np.array([.42, .40, .52])
        im = rgb.reshape(-1, 3); im[m] = col[m]; zb[m] = gz[m] + .01
    for v, n, on, tri, uv, tex, *nl in items:
        tr = np.ascontiguousarray(tri, np.int32); nl = nl[0] if nl else len(tr); s = proj(v); dist = s[:, 2]; k = np.clip(14 / np.maximum(dist, .1), .45, 1.12); d = np.stack([on @ r, -(on @ u)], 1); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-5); so = s.copy(); so[:, :2] += (d * (line * k * H / res_h)[:, None]).astype(F)
        if line > 0: _L.gbuf(W, H, nl, _ip(tr), _fp(np.ascontiguousarray(so)), 2, base + 1000000, _cf(.0012), _fp(zb), _ip(idm), _fp(bc))
        _L.gbuf(W, H, len(tr), _ip(tr), _fp(np.ascontiguousarray(s)), 1, base, _cf(0), _fp(zb), _ip(idm), _fp(bc)); D.append((base, v, n, tr, uv, tex)); base += len(tr)
    im = rgb.reshape(-1, 3); im[idm >= 1000000] = lin(hexc('#1d1622'))
    for b0, v, n, tr, uv, tex in D:
        i = np.where((idm >= b0) & (idm < b0 + len(tr)))[0]
        if not len(i): continue
        T = tr[idm[i] - b0]; b = np.c_[bc[i], 1 - bc[i].sum(1)][..., None]; N = unit((n[T] * b).sum(1)); P = (v[T] * b).sum(1); q = (uv[T] * b).sum(1); S = tex.shape[0]; x = np.clip(q[:, 0] * S - .5, 0, S - 1.001); y = np.clip((1 - q[:, 1]) * S - .5, 0, S - 1.001); xi, yi = x.astype(int), y.astype(int); fx, fy = (x - xi)[:, None], (y - yi)[:, None]; tl = lambda a, c: tex[a, c, :3]; a = lin((tl(yi, xi) * (1 - fx) + tl(yi, xi + 1) * fx) * (1 - fy) + (tl(yi + 1, xi) * (1 - fx) + tl(yi + 1, xi + 1) * fx) * fy)
        if flat: im[i] = a; continue
        hh = (N @ sunv) * .5 + .5; m = ss(steps[0] - steps[2], steps[0] + steps[2], hh)[:, None]; hi = ss(steps[1] - steps[2], steps[1] + steps[2], hh)[:, None]; tone = (SHADE * (1 - m) + MIDC * m) * (1 - hi) + SUN * hi; g = (a @ [.3, .59, .11])[:, None]; sat = 1 + .22 * (m * (1 - hi) + .35 * (1 - m)); c = np.maximum(0, g + (a - g) * sat) * tone; V = unit(eye - P); fr = 1 - np.clip((N * V).sum(1), 0, 1); rr = ss(rim[1], rim[1] + .16, fr) * (.35 + .65 * ss(-.35, .45, N @ sunv)) * rim[0]; im[i] = c + RIMC * rr[:, None] * (a * .75 + .16)
    im = np.clip(im, 0, 1).reshape(h, aa, w, aa, 3).mean((1, 3)); out = Image.fromarray(np.round(srgb(im) * 255).astype(np.uint8))
    if path: out.save(path, quality=92)
    return out
def posed(a, M=None):
    """assembly in a pose -> preview item"""
    nl = getattr(a, 'nl', len(a.tri))
    if M is None: return (a.v, a.n, a.on, a.tri, a.uv, a.tex, nl)
    B = np.einsum('vb,bij->vij', a.W, M); R = B[..., :3]; return (np.einsum('vij,vj->vi', R, a.v) + B[..., 3], unit(np.einsum('vij,vj->vi', R, a.n)), unit(np.einsum('vij,vj->vi', R, a.on)), a.tri, a.uv, a.tex, nl)
def tile(ims, cols, path=None, q=90):
    w = max(i.width for i in ims); h = max(i.height for i in ims); r = -(-len(ims) // cols); S = Image.new('RGB', (cols * (w + 3), r * (h + 3)), (20, 20, 24))
    for k, i in enumerate(ims): S.paste(i, ((k % cols) * (w + 3), (k // cols) * (h + 3)))
    if path: S.save(path, quality=q)
    return S
