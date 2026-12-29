"""g2kit 기본 도구: 그물(면) 만들기, 그림 자리(atlas), 법선, 뼈 무게, 거리별 모형(LOD), 그늘(AO). numpy 만 쓴다(블렌더 없음).
공간: 미터, +Y 위, 사람은 +Z 를 봄, +X = 사람의 왼쪽 (tools/human 과 같다).
M = 삼각형 묶음. uv 는 '그림 자리' 안의 0..1 (왼쪽 위가 0,0). 자리 이름은 atlas.py 의 목록에 있다."""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); GAMES = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
for p in (GAMES + '/tools/human', HERE):
    if p not in sys.path: sys.path.insert(0, p)
import mh, people, skin
from rig import *
RIG = people.get_rig('man')
D = [0]      # 지금 만드는 단계 0 가까이 · 1 중간 · 2 멀리. 만들기 함수가 둘레 칸 수를 이 값으로 줄인다
def lv(*a): return a[min(D[0], len(a) - 1)]
def only(k, *m): return join(*m) if D[0] <= k else None      # k 단계까지만 그리는 작은 것
A = lambda *x: np.asarray(x if len(x) > 1 else x[0], float)
PI = np.pi
def rx(d): return q2m(qx(d))
def ry(d): return q2m(qy(d))
def rz(d): return q2m(qz(d))

class M:
    """v (n,3) · t (m,3) · uv (m,3,2) · r (m) 자리 이름 · cr (m) 꺾임 각도(도, 이보다 크게 꺾이면 모서리로 본다) · c (n,3) 색 곱 · W (n,58) 무게 또는 None"""
    def __init__(s, v, t, uv, r, cr=42., c=None, W=None):
        s.v = np.asarray(v, float).reshape(-1, 3); s.t = np.asarray(t, int).reshape(-1, 3); s.uv = np.asarray(uv, float).reshape(-1, 3, 2); s.r = np.full(len(s.t), r, dtype='<U24') if isinstance(r, str) else np.asarray(r, dtype='<U24'); s.cr = np.broadcast_to(np.asarray(cr, float), (len(s.t),)).copy(); s.c = np.ones((len(s.v), 3)) if c is None else np.broadcast_to(np.asarray(c, float), (len(s.v), 3)).copy(); s.W = W
    def copy(s): return M(s.v.copy(), s.t.copy(), s.uv.copy(), s.r.copy(), s.cr.copy(), s.c.copy(), None if s.W is None else s.W.copy())
    def move(s, *p): s.v = s.v + A(*p); return s
    def rot(s, R, o=(0, 0, 0)): o = A(o); s.v = (s.v - o) @ np.asarray(R).T + o; return s
    def scale(s, *k, o=(0, 0, 0)):
        k = np.broadcast_to(A(*k) if len(k) > 1 else k[0], 3).astype(float); o = A(o); s.v = (s.v - o) * k + o
        if np.prod(k) < 0: s.t = s.t[:, ::-1]; s.uv = s.uv[:, ::-1]
        return s
    def tint(s, *c): s.c = s.c * A(*c); return s
    def mirror(s): m = s.copy(); m.v = m.v * [-1, 1, 1]; m.t = m.t[:, ::-1]; m.uv = m.uv[:, ::-1]; return m if m.W is None else m.weight(m.W[:, mirror_bones()])
    def weight(s, W): s.W = np.broadcast_to(W, (len(s.v), NB)).copy(); return s
    def bone(s, **k): w = np.zeros(NB); [w.__setitem__(IDX[b], x) for b, x in k.items()]; return s.weight(w / w.sum())
    def drop(s, keep): keep = np.asarray(keep); s.t, s.uv, s.r, s.cr = s.t[keep], s.uv[keep], s.r[keep], s.cr[keep]; return s
    def flip(s): s.t = s.t[:, ::-1]; s.uv = s.uv[:, ::-1]; return s
    def fn(s): n = np.cross(s.v[s.t[:, 1]] - s.v[s.t[:, 0]], s.v[s.t[:, 2]] - s.v[s.t[:, 0]]); return n
    def __add__(s, o): return join(s, o)
def mirror_bones(): return np.array([IDX[n[:-2] + ('_r' if n.endswith('_l') else '_l')] if n[-2:] in ('_l', '_r') and n[:-2] + ('_r' if n.endswith('_l') else '_l') in IDX else IDX[n] for n in NAMES])
def join(*p):
    p = [x for x in p if x is not None and len(x.t)]
    if not p: return None
    o = np.cumsum([0] + [len(x.v) for x in p]); hasW = any(x.W is not None for x in p)
    return M(np.concatenate([x.v for x in p]), np.concatenate([x.t + k for x, k in zip(p, o)]), np.concatenate([x.uv for x in p]), np.concatenate([x.r for x in p]), np.concatenate([x.cr for x in p]), np.concatenate([x.c for x in p]), np.concatenate([x.W if x.W is not None else np.zeros((len(x.v), NB)) for x in p]) if hasW else None)

# ------------------------------------------------------------------ 만들기
STRIP = .75      # 띠 자리: 그림 폭의 3/4 이 한 바퀴, 나머지 1/4 은 처음과 같은 그림(이음매를 넘는 면을 위해)
def wrap(uv):
    """띠 그림: 면마다 u 를 0..1 바퀴 안으로 옮긴다. 한 면의 길이는 한 바퀴의 1/3 아래여야 한다"""
    uv = uv.copy(); u = uv[..., 0]; u = u - np.floor(u.min(1, keepdims=True) + 1e-9); uv[..., 0] = np.clip(u * STRIP, 0, 1); return uv
def grid(P, UV, r, closed=False, flip=False, strip=False, cr=42.):
    """P (a,b,3) 점의 격자, UV (a,b[+1],2) -> 면. closed = b 방향으로 닫힘(UV 는 b+1 열)"""
    P = np.asarray(P, float); a, b = P.shape[:2]; UV = np.asarray(UV, float); n = b if closed else b - 1; i, j = np.meshgrid(np.arange(a - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (j + 1) % b; id_ = lambda x, y: x * b + y; q = np.stack([id_(i, j), id_(i + 1, j), id_(i + 1, k), id_(i, k)], 1); w = np.stack([UV[i, j], UV[i + 1, j], UV[i + 1, j + 1], UV[i, j + 1]], 1)
    # 짧은 쪽 대각선으로 자른다
    v = P.reshape(-1, 3); d1 = np.linalg.norm(v[q[:, 0]] - v[q[:, 2]], axis=1); d2 = np.linalg.norm(v[q[:, 1]] - v[q[:, 3]], axis=1); s = d1 <= d2 + 1e-9; T = np.where(s[:, None], q[:, [0, 1, 2]], q[:, [0, 1, 3]]); T2 = np.where(s[:, None], q[:, [0, 2, 3]], q[:, [1, 2, 3]]); U = np.where(s[:, None, None], w[:, [0, 1, 2]], w[:, [0, 1, 3]]); U2 = np.where(s[:, None, None], w[:, [0, 2, 3]], w[:, [1, 2, 3]])
    t = np.concatenate([T, T2]); u = np.concatenate([U, U2])
    if strip: u = wrap(u)
    if flip: t, u = t[:, ::-1], u[:, ::-1]
    m = M(v, t, u, r, cr); ar = np.linalg.norm(m.fn(), axis=1); return m.drop(ar > 1e-12)
def fan(ring, c, r, uv=None, uvc=(.5, .5), flip=False, cr=42.):
    """고리를 한 점으로 막는다"""
    ring = np.asarray(ring, float); n = len(ring); v = np.r_[ring, [c]]; a = np.arange(n) / n * 2 * PI; uv = np.stack([.5 + .5 * np.cos(a), .5 + .5 * np.sin(a)], 1) if uv is None else np.asarray(uv, float); k = (np.arange(n) + 1) % n; t = np.stack([np.arange(n), k, np.full(n, n)], 1); u = np.stack([uv, uv[k], np.tile(uvc, (n, 1))], 1)
    if flip: t, u = t[:, ::-1], u[:, ::-1]
    return M(v, t, u, r, cr)
def frames(P, up=(0, 1, 0)):
    """길을 따라가는 틀: 접선 T, 옆 X, 위 Y (up 에 가깝게)"""
    P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); u = np.broadcast_to(A(up), P.shape); X = np.cross(u, T); bad = np.linalg.norm(X, axis=1) < 1e-6
    if bad.any(): X[bad] = np.cross(A(0, 0, 1.) if abs(A(up)[2]) < .9 else A(1., 0, 0), T[bad])
    X = unit(X); return T, X, np.cross(T, X)
def tube(P, rad, r='steel', n=8, up=(0, 1, 0), caps=(1, 1), ulen=.4, v0=0., v1=1., cr=60., sq=None, capr=None):
    """길 P 를 따라 도는 관. rad = 숫자, 튜플 (옆, 위), 목록 [점마다] 또는 [(옆, 위) 점마다]. ulen = 그림 한 바퀴의 길이(m)"""
    P = np.asarray(P, float); n = n if D[0] == 0 else max(3 if n < 6 else 4, int(round(n * lv(1, .7, .5)))); T, X, Y = frames(P, up); R = np.asarray([rad] if isinstance(rad, tuple) else rad, float); R = np.broadcast_to(R.reshape(-1, 1) if R.ndim < 2 else R, (len(P), 2)); a = (np.arange(n) + .5) / n * 2 * PI; ca, sa = np.cos(a), np.sin(a)
    if sq: ca, sa = np.sign(ca) * np.abs(ca) ** sq, np.sign(sa) * np.abs(sa) ** sq      # sq < 1 이면 네모에 가깝게
    Q = P[:, None] + X[:, None] * (ca[None, :, None] * R[:, None, :1]) + Y[:, None] * (sa[None, :, None] * R[:, None, 1:]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] / ulen; UV = np.stack(np.broadcast_arrays(l[:, None], (v0 + (v1 - v0) * np.arange(n + 1) / n)[None]), -1); m = [grid(Q, UV, r, True, False, True, cr)]
    for e, k in ((0, True), (-1, False)):
        if caps[0 if e == 0 else 1]: m.append(fan(Q[e], P[e], capr or r, np.stack([.06 + .05 * ca, .5 + .3 * sa], 1), (.06, .5), not k, 30.))
    m = join(*m); return _out(m, P)
def _out(m, P):
    """면이 바깥을 보게 한다(길 P 의 가장 가까운 점에서 멀어지는 쪽)"""
    f = m.v[m.t].mean(1); n = m.fn(); P = np.asarray(P, float); S = np.concatenate([P[:-1] * (1 - k) + P[1:] * k for k in (0, .25, .5, .75)] + [P[-1:]]) if len(P) > 1 else P; d = f[:, None] - S[None]; i = (d ** 2).sum(-1).argmin(1); o = d[np.arange(len(f)), i]
    if ((n * o).sum(1)).sum() < 0: m.flip()
    return m
def loft(rings, r='wood', ulen=.5, caps=(1, 1), cr=40., v0=0., v1=1., axis=2, capr=None, closed=True):
    """rings (k, n, 3): 같은 수의 점으로 된 단면을 잇는다. u = axis 방향 길이 / ulen, v = 둘레"""
    Q = np.asarray(rings, float); k, n = Q.shape[:2]; C = Q.mean(1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] / ulen if axis is None else (Q[..., axis] / ulen); per = np.linalg.norm(np.diff(np.concatenate([Q, Q[:, :1]], 1), axis=1), axis=-1).mean(0); s = np.r_[0, np.cumsum(per)]; s = v0 + (v1 - v0) * s / s[-1]; L = np.broadcast_to(l[:, None], (k, n)) if axis is None else l; L = np.concatenate([L, L[:, :1]], 1); UV = np.stack([L, np.broadcast_to(s, (k, n + 1))], -1); m = [grid(Q, UV, r, closed, False, True, cr)]
    for e, f in ((0, True), (-1, False)):
        if caps[0 if e == 0 else 1]: c = Q[e].mean(0); d = Q[e] - c; w = np.abs(d).max(0); w = np.where(w < 1e-6, 1, w); i = np.argsort(-w)[:2]; m.append(fan(Q[e], c, capr or r, np.stack([.10 + .08 * d[:, i[0]] / w[i[0]], .5 + .42 * d[:, i[1]] / w[i[1]]], 1), (.10, .5), not f, 25.))
    m = join(*m); return _out(m, C)
def rrect(w, h, rnd=.3, n=3, cx=0., cy=0.):
    """둥근 네모 단면 (4*n 점). w,h = 반너비, 반높이. rnd = 둥근 정도(작은 쪽에 견주어)"""
    if n < 2: a = (np.arange(4) + .5) * PI / 2; k = 1.41421 * (1 - .22 * rnd); return np.stack([np.cos(a) * w * k, np.sin(a) * h * k], 1) + [cx, cy]
    q = min(w, h) * rnd; o = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        a = np.radians(np.linspace(0, 90, n) + 90 * k); o.append(np.stack([sx * (w - q) + q * np.cos(a), sy * (h - q) + q * np.sin(a)], 1))
    return np.concatenate(o) + [cx, cy]
def zloft(st, r='wood', rnd=.5, n=3, ulen=.5, caps=(1, 1), cr=40., **k):
    """총몸처럼 Z 를 따라가는 단면. st = [(z, 위 y, 아래 y, 반너비[, 둥글기])]"""
    R = []; n = lv(n, 2, 1); st = thin(st, lv(0, .0012, .0045))
    for s in st: z, y1, y0, w = s[:4]; q = rrect(w, (y1 - y0) / 2, s[4] if len(s) > 4 else rnd, n, 0, (y1 + y0) / 2); R.append(np.c_[q, np.full(len(q), z)])
    return loft(np.array(R), r, ulen, caps, cr, **k)
def thin(st, tol):
    """멀리: 곧은 구간의 단면을 뺀다"""
    if tol <= 0 or len(st) < 3: return st
    a = np.array([s[:4] for s in st], float); keep = [0, len(a) - 1]
    while True:
        keep.sort(); worst = (tol, None)
        for i, j in zip(keep[:-1], keep[1:]):
            for k in range(i + 1, j):
                t = (a[k, 0] - a[i, 0]) / (a[j, 0] - a[i, 0]); e = np.abs(a[k, 1:] - a[i, 1:] * (1 - t) - a[j, 1:] * t).max()
                if e > worst[0]: worst = (e, k)
        if worst[1] is None: break
        keep.append(worst[1])
    return [st[k] for k in keep]
def box(w, h, d, r='steel_p', bev=.0, c=(0, 0, 0), faces='xXyYzZ', uvs=None, cr=30., taper=(1., 1.)):
    """상자 (w=X, h=Y, d=Z 전체 크기). 면마다 자리 전체를 쓴다. uvs = {면: (u0,v0,u1,v1)}. bev = 모서리 깎기(앞면 Z 쪽 네 변). taper = 위쪽 면의 (X,Z) 비율"""
    x, y, z = w / 2, h / 2, d / 2; tx, tz = taper; V = lambda sx, sy, sz: (sx * x * (tx if sy > 0 else 1), sy * y, sz * z * (tz if sy > 0 else 1)); F = {'Z': [(-1, 1, 1), (-1, -1, 1), (1, -1, 1), (1, 1, 1)], 'z': [(1, 1, -1), (1, -1, -1), (-1, -1, -1), (-1, 1, -1)], 'X': [(1, 1, 1), (1, -1, 1), (1, -1, -1), (1, 1, -1)], 'x': [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)], 'Y': [(-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)], 'y': [(-1, -1, 1), (-1, -1, -1), (1, -1, -1), (1, -1, 1)]}; vs, ts, us = [], [], []
    for f in faces:
        q = np.array([V(*p) for p in F[f]]); u0, v0, u1, v1 = (uvs or {}).get(f, (uvs or {}).get('*', (0, 0, 1, 1))); w_ = np.array([(u0, v0), (u0, v1), (u1, v1), (u1, v0)]); o = len(vs) * 4; vs.append(q); ts += [[o, o + 1, o + 2], [o, o + 2, o + 3]]; us += [w_[[0, 1, 2]], w_[[0, 2, 3]]]
    return M(np.concatenate(vs), ts, us, r, cr).move(c)
def bbox(w, h, d, bev, r='steel_p', c=(0, 0, 0), uv=(0, 0, 1, 1), side=None, back=False, top=1., cr=35.):
    """앞(Z)이 둥글게 깎인 주머니 모양: 앞면은 자리의 uv 전체, 옆면은 side(없으면 앞면 가장자리를 늘여 씀)"""
    a = np.array([(-1, 1), (-1, -1), (1, -1), (1, 1)], float); B = np.c_[a * [w / 2, h / 2], np.zeros(4)]; S = np.c_[a * [w / 2, h / 2], np.full(4, d - bev)]; F = np.c_[a * [w / 2 - bev, h / 2 - bev], np.full(4, d)]; F[[0, 3], 1] *= top; u0, v0, u1, v1 = uv; bu, bv = bev / w, bev / h; Uo = np.array([(u0, v0), (u0, v1), (u1, v1), (u1, v0)]); Ui = np.array([(u0 + bu * (u1 - u0), v0 + bv * (v1 - v0)), (u0 + bu * (u1 - u0), v1 - bv * (v1 - v0)), (u1 - bu * (u1 - u0), v1 - bv * (v1 - v0)), (u1 - bu * (u1 - u0), v0 + bv * (v1 - v0))]); v = np.r_[B, S, F]; t, u = [], []
    t += [[8, 9, 10], [8, 10, 11]]; u += [Ui[[0, 1, 2]], Ui[[0, 2, 3]]]; dv = min((d - bev), .03) / max(w, h) * .8
    for i in range(4):
        j = (i + 1) % 4; t += [[4 + i, 4 + j, 8 + j], [4 + i, 8 + j, 8 + i]]; u += [np.array([Uo[i], Uo[j], Ui[j]]), np.array([Uo[i], Ui[j], Ui[i]])]
        if side: s0, t0, s1, t1 = side; q = np.array([(s0, t1), (s1, t1), (s1, t0), (s0, t0)])
        else: q = np.array([Uo[i] * .9 + .05, Uo[j] * .9 + .05, Uo[j], Uo[i]])
        t += [[i, j, 4 + j], [i, 4 + j, 4 + i]]; u += [q[[0, 1, 2]], q[[0, 2, 3]]]
    if back: t += [[0, 2, 1], [0, 3, 2]]; u += [Ui[[0, 2, 1]], Ui[[0, 3, 2]]]
    m = M(v, t, u, r, cr); f = m.v[m.t].mean(1) - [0, 0, d * .4]; bad = (m.fn() * f).sum(1) < 0; m.t[bad] = m.t[bad][:, ::-1]; m.uv[bad] = m.uv[bad][:, ::-1]; return m.move(c)
def lathe(prof, n=16, r='steel', axis='y', ulen=None, cr=40., arc=1., uvp=None):
    """돌림 모양. prof [(반지름, 높이)]"""
    p = np.asarray(prof, float); n = max(6, int(round(n * lv(1, .7, .5)))); a = np.arange(n + (0 if arc >= 1 else 1)) / n * 2 * PI * arc; Q = np.stack([p[:, None, 0] * np.cos(a), np.broadcast_to(p[:, None, 1], (len(p), len(a))), -p[:, None, 0] * np.sin(a)], -1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; U = np.arange(n + 1) / n; UV = np.stack(np.broadcast_arrays(U[None] * (ulen or 1), (l / max(l[-1], 1e-9))[:, None]), -1) if uvp is None else uvp(p, n)
    if axis == 'z': Q = Q[..., [0, 2, 1]] * [1, -1, 1]
    if axis == 'x': Q = Q[..., [1, 0, 2]] * [1, -1, 1]
    m = grid(Q, UV if arc >= 1 else UV[:, :len(a)], r, arc >= 1, False, bool(ulen), cr); c = np.zeros((2, 3)); k = {'y': 1, 'z': 2, 'x': 0}[axis]; c[0, k], c[1, k] = p[:, 1].min() + 1e-6, p[:, 1].max(); return _out(m, c)
def ring(R, w, r='steel', n=16, m=6, c=(0, 0, 0), axis='z', ulen=.2, sy=1.):
    a = np.arange(n + 1) / n * 2 * PI; P = np.stack([R * np.cos(a), R * np.sin(a) * sy, 0 * a], 1); P = P if axis == 'z' else P[:, [2, 1, 0]] if axis == 'x' else P[:, [0, 2, 1]]; T = np.stack([-np.sin(a), np.cos(a) * sy, 0 * a], 1); T = unit(T if axis == 'z' else T[:, [2, 1, 0]] if axis == 'x' else T[:, [0, 2, 1]]); ax = unit(np.cross(P[0], P[n // 4])); b = np.arange(m) / m * 2 * PI; X = unit(P); Q = P[:-1, None] + w * (np.cos(b)[None, :, None] * X[:-1, None] + np.sin(b)[None, :, None] * ax); l = np.arange(n) * 2 * PI * R / n / ulen; UV = np.stack(np.broadcast_arrays(np.r_[l, [2 * PI * R / ulen]][:, None], (np.arange(m + 1) / m)[None]), -1); Q = np.concatenate([Q, Q[:1]]); g = grid(Q, UV, r, True, False, True, 70.); f = g.v[g.t].mean(1); o = f - P[((f[:, None] - P[None]) ** 2).sum(-1).argmin(1)]
    if (g.fn() * o).sum() < 0: g.flip()
    return g.move(c)
def plate(poly, th, r='steel_p', axis='x', c=(0, 0, 0), uv=None, cr=25., bev=0.):
    """납작한 판: poly [(z, y)] 를 axis 방향으로 두께 th 만큼. 볼록하지 않아도 된다(귀 자르기)"""
    p = np.asarray(poly, float); ar = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p if ar > 0 else p[::-1]; T = earcut(p); n = len(p); lo, sz = p.min(0), np.maximum(np.ptp(p, 0), 1e-6); U = (p - lo) / sz; U[:, 1] = 1 - U[:, 1]
    if uv: U = U * [uv[2] - uv[0], uv[3] - uv[1]] + [uv[0], uv[1]]
    k = {'x': lambda q, d: np.c_[np.full(len(q), d), q[:, 1], q[:, 0]], 'y': lambda q, d: np.c_[q[:, 1], np.full(len(q), d), q[:, 0]], 'z': lambda q, d: np.c_[q[:, 0], q[:, 1], np.full(len(q), d)]}[axis]; V = np.r_[k(p, th / 2), k(p, -th / 2)]; t = [list(x) for x in T] + [[a + n, c_ + n, b + n] for a, b, c_ in T]; u = [U[list(x)] for x in T] + [U[[a, c_, b]] for a, b, c_ in T]; per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1))]; per = per / per[-1]
    for i in range(n): j = (i + 1) % n; q = np.array([(U[i, 0], .02), (U[j, 0], .02), (U[j, 0], .08), (U[i, 0], .08)]); t += [[i, i + n, j + n], [i, j + n, j]]; u += [q[[0, 3, 2]], q[[0, 2, 1]]]
    m = M(V, t, u, r, cr); f = m.v[m.t].mean(1); s = 2 * n - 4 if False else len(T) * 2; ax = {'x': 0, 'y': 1, 'z': 2}[axis]; N = m.fn(); bad = np.zeros(len(m.t), bool); bad[:len(T)] = N[:len(T), ax] < 0; bad[len(T):s] = N[len(T):s, ax] > 0
    # 옆면: 다각형의 바깥
    for q in range(s, len(m.t)):
        i = (q - s) // 2; e = p[(i + 1) % n] - p[i]; o = np.array([e[1], -e[0]]); o3 = k(o[None], 0.)[0]; bad[q] = N[q] @ o3 < 0
    m.t[bad] = m.t[bad][:, ::-1]; m.uv[bad] = m.uv[bad][:, ::-1]; return m.move(c)
def earcut(p):
    """단순 다각형(반시계) -> 삼각형 번호"""
    idx = list(range(len(p))); o = []; cr_ = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]); g = 0
    while len(idx) > 3 and g < 5000:
        g += 1; best = None
        for i in range(len(idx)):
            a, b, c = idx[i-1], idx[i], idx[(i+1) % len(idx)]; s = cr_(p[a], p[b], p[c])
            if s <= 1e-14: continue
            if any(cr_(p[a], p[b], p[q]) >= -1e-14 and cr_(p[b], p[c], p[q]) >= -1e-14 and cr_(p[c], p[a], p[q]) >= -1e-14 for q in idx if q not in (a, b, c)): continue
            l = np.linalg.norm(p[a] - p[c])
            if best is None or l < best[0]: best = (l, i, (a, b, c))
        if best is None: idx.pop(0); continue
        o.append(best[2]); idx.pop(best[1])
    if len(idx) == 3: o.append(tuple(idx))
    return o
def ribbon(P, N, w, th=.0025, r='web', ulen=.35, side=None, edge=True, v0=0., v1=1., cr=50.):
    """납작한 끈: P 길(가운데), N 바깥 방향, w 너비(수 또는 점마다). 바깥 면 + 두 옆면"""
    P, N = np.asarray(P, float), unit(N); T = unit(np.gradient(P, axis=0)); S = unit(np.cross(N, T)); w = np.broadcast_to(np.asarray(w, float), (len(P),))[:, None] / 2; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] / ulen; top = P + N * th; b = min(.12, .5); rows = [P - S * w * 1.0, top - S * w * (1 - b), top + S * w * (1 - b), P + S * w * 1.0] if edge else [top - S * w, top + S * w]; vv = [v0, v0 + (v1 - v0) * .09, v1 - (v1 - v0) * .09, v1] if edge else [v0, v1]; Q = np.stack(rows, 1); UV = np.stack(np.broadcast_arrays(l[:, None], np.array(vv)[None]), -1); m = grid(Q, UV, r, False, False, True, cr); f = m.v[m.t].mean(1); i = ((f[:, None] - P[None]) ** 2).sum(-1).argmin(1)
    if (m.fn() * N[i]).sum() < 0: m.flip()
    return m

# ------------------------------------------------------------------ 마무리: 꼭짓점 정리, 법선, LOD
def corners(m):
    """삼각형 귀마다 법선 (꺾임 각도를 지킨다)"""
    q = np.round(m.v * 20000).astype(np.int64); _, pid = np.unique(q, axis=0, return_inverse=True); pid = pid.ravel(); fn = m.fn(); fl = np.linalg.norm(fn, axis=1); u = fn / np.maximum(fl, 1e-15)[:, None]; nt = len(m.t); cp = pid[m.t].ravel(); o = np.argsort(cp, kind='stable'); st = np.searchsorted(cp[o], np.arange(pid.max() + 2)); cnt = np.diff(st)
    # (귀, 이웃 면) 짝
    C = np.arange(nt * 3); k = cnt[cp]; a = np.repeat(C, k); off = np.arange(k.sum()) - np.repeat(np.cumsum(k) - k, k); b = o[st[cp[a]] + off]; fa, fb = a // 3, b // 3; ok = (u[fa] * u[fb]).sum(1) > np.cos(np.radians(np.minimum(m.cr[fa], m.cr[fb])))
    # 귀의 각도로 무게를 준다
    e = m.v[m.t]; ang = np.stack([np.arccos(np.clip((unit(e[:, (i + 1) % 3] - e[:, i]) * unit(e[:, (i + 2) % 3] - e[:, i])).sum(1), -1, 1)) for i in range(3)], 1).ravel(); w = ang[b] * ok; N = np.stack([np.bincount(a, w * u[fb, i], minlength=nt * 3) for i in range(3)], 1); N = np.where(np.linalg.norm(N, axis=1, keepdims=True) < 1e-9, u[C // 3], N); return unit(N).reshape(nt, 3, 3), pid
def lod(m, target, shapes=None, rw=None, shape=5., ws=2., wb=8., maxerr=1e9):
    """면 줄이기(그림 이음매와 가장자리를 지킨다). target = 삼각형 수"""
    if len(m.t) <= target: return m.copy()
    q = np.round(m.v * 20000).astype(np.int64); _, first, pid = np.unique(q, axis=0, return_index=True, return_inverse=True); pid = pid.ravel(); P = m.v[first]; _, rid = np.unique(m.r, return_inverse=True); key = np.stack([pid[m.t].ravel(), np.repeat(rid.ravel(), 3), *np.round(m.uv.reshape(-1, 2) * 8192).astype(np.int64).T, *np.round(m.c[m.t].reshape(-1, 3) * 40).astype(np.int64).T], 1); _, wf, w = np.unique(key, axis=0, return_index=True, return_inverse=True); w = w.ravel(); pg = pid[m.t.ravel()[wf]]; tr = w.reshape(-1, 3); ok = (pg[tr[:, 0]] != pg[tr[:, 1]]) & (pg[tr[:, 1]] != pg[tr[:, 2]]) & (pg[tr[:, 0]] != pg[tr[:, 2]]); tr = tr[ok]; cr0 = m.cr[ok]; r0 = np.repeat(m.r, 3)[wf]; uv0 = m.uv.reshape(-1, 2)[wf]; sh = [P] + [s[first] for s in (shapes or [])]; ww = np.ones(len(P)) if rw is None else np.asarray(rw, float)[first]
    x, e = people._simplify(tr, pg, len(P), sh, ww, np.zeros(len(P)), int(target), wb=wb, ws=ws, shape=shape, maxerr=maxerr); n = len(x); crv = np.zeros(len(wf)); np.maximum.at(crv, tr.ravel(), np.repeat(cr0, 3)); return M(P[pg], x, uv0[x], r0[x[:, 0]], crv[x].max(1), m.c[m.t.ravel()[wf]], None if m.W is None else m.W[m.t.ravel()[wf]])
def finish(m, N=None):
    """꼭짓점을 (자리·그림·법선·색)이 같은 것끼리 묶는다 -> dict(v, n, uv(자리 안), r(꼭짓점의 자리), c, W, tri)"""
    n, pid = corners(m) if N is None else (N, None); C = m.t.ravel(); _, rid = np.unique(m.r, return_inverse=True); q = np.round(m.v[C] * 20000).astype(np.int64); k = np.c_[q, np.round(n.reshape(-1, 3) * 40), np.round(m.uv.reshape(-1, 2) * 16384), np.repeat(rid.ravel(), 3)[:, None], np.round(m.c[C] * 64)].astype(np.int64); _, f, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); o = np.argsort(f); rk = np.empty_like(o); rk[o] = np.arange(len(o)); f = f[o]; tri = rk[inv.ravel()].reshape(-1, 3); return dict(v=m.v[C][f], n=n.reshape(-1, 3)[f], uv=m.uv.reshape(-1, 2)[f], r=np.repeat(m.r, 3)[f], c=m.c[C][f], W=None if m.W is None else m.W[C][f], tri=tri)

# ------------------------------------------------------------------ 옷 입은 몸통에 맞추기
class Fit:
    """옷 겉면(외투 등)에 맞추는 자. at(p, d) = 점 p 에서 방향 d 로 나가 마지막으로 만나는 겉면"""
    def __init__(s, meshes):
        s.v, s.t, s.W, o = [], [], [], 0
        for m in meshes: s.v.append(m['v']); s.t.append(m['tri'] + o); s.W.append(m['W']); o += len(m['v'])
        s.v, s.t, s.W = np.concatenate(s.v), np.concatenate(s.t), np.concatenate(s.W); s.a, s.b, s.c = (s.v[s.t[:, i]] for i in range(3)); s.n = unit(np.cross(s.b - s.a, s.c - s.a))
    def hit(s, p, d, far=True, mask=None):
        """광선들 (k,3),(k,3) -> 거리, 면 번호, 무게중심 좌표. far = 가장 먼 만남"""
        p, d = np.atleast_2d(p).astype(float), unit(np.atleast_2d(d)); T, I, B = np.full(len(p), np.nan), -np.ones(len(p), int), np.zeros((len(p), 3)); e1, e2 = s.b - s.a, s.c - s.a
        for i in range(len(p)):
            h = np.cross(d[i], e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-12; f = 1 / np.where(ok, a, 1); q0 = p[i] - s.a; u = f * (q0 * h).sum(1); q = np.cross(q0, e1); v = f * (q @ d[i]); t = f * (e2 * q).sum(1); ok &= (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-5)
            if mask is not None: ok &= mask
            if ok.any(): j = np.where(ok)[0]; k = j[np.argmax(t[j])] if far else j[np.argmin(t[j])]; T[i], I[i], B[i] = t[k], k, (1 - u[k] - v[k], u[k], v[k])
        return T, I, B
    def weights(s, I, B): return (s.W[s.t[I]] * B[..., None]).sum(1)
    def near(s, p):
        """가장 가까운 겉면의 점, 법선, 무게"""
        from scipy.spatial import cKDTree
        if not hasattr(s, 'kd'):
            k = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1/3, 1/3, 1/3), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)]); s.pp = np.concatenate([s.a * x + s.b * y + s.c * z for x, y, z in k]); s.pf = np.tile(np.arange(len(s.t)), len(k)); s.pb = np.repeat(k, len(s.t), 0); s.kd = cKDTree(s.pp)
        _, i = s.kd.query(np.atleast_2d(p)); return s.pp[i], s.n[s.pf[i]], s.weights(s.pf[i], s.pb[i])
def smooth1(x, it=2, closed=False):
    x = np.asarray(x, float).copy()
    for _ in range(it):
        if closed: x = .5 * x + .25 * (np.roll(x, 1, 0) + np.roll(x, -1, 0))
        else: y = x.copy(); y[1:-1] = .5 * x[1:-1] + .25 * (x[:-2] + x[2:]); x = y
    return x
def resample(P, n):
    P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, l[-1], n); return np.stack([np.interp(t, l, P[:, k]) for k in range(P.shape[1])], 1)
def spline(P, n):
    """점들을 지나는 부드러운 길"""
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(l, P)(np.linspace(0, l[-1], n))
