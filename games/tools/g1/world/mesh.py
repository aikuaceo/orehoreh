# 모형 만들기 도구: 상자·원기둥·관·돌려깎기·늘이기·덩어리. 단위 1 = 화면 1픽셀(가로), X 오른쪽, Y 아래(보는 쪽), Z 위
import numpy as np
_G = [0]
def newgrp():
    _G[0] += 1; return _G[0]
MATS = {}            # 이름 -> 번호 (mats.py 가 채운다)
def mid(name):
    if isinstance(name, (int, np.integer)): return int(name)
    if name not in MATS: raise KeyError('재질 없음: ' + str(name))
    return MATS[name]

class Mesh:
    def __init__(s, V=None, F=None, mat=None, grp=None, sm=None, UV=None, ln=None):
        s.V = np.zeros((0, 3)) if V is None else np.asarray(V, float).reshape(-1, 3)
        s.F = np.zeros((0, 3), int) if F is None else np.asarray(F, int).reshape(-1, 3)
        m = len(s.F)
        s.mat = np.full(m, mid(mat) if mat is not None else 0) if (mat is None or np.isscalar(mat) or isinstance(mat, str)) else np.asarray(mat, int)
        s.grp = np.full(m, newgrp() if grp is None else grp) if (grp is None or np.isscalar(grp)) else np.asarray(grp, int)
        s.sm = np.full(m, bool(sm)) if (sm is None or np.isscalar(sm)) else np.asarray(sm, bool)
        s.ln = np.full(m, 1 if ln is None else ln) if (ln is None or np.isscalar(ln)) else np.asarray(ln, int)   # 0 안쪽 선 없음, 1 깊이 차이 있을 때, 2 늘
        s.UV = np.zeros((len(s.V), 2)) if UV is None else np.asarray(UV, float).reshape(-1, 2)
        s.P0 = s.V.copy(); s.N0 = np.zeros_like(s.V)          # N0: 정해 둔 법선(0 이면 계산)
    def copy(s):
        r = Mesh(); r.V, r.F, r.mat, r.grp, r.sm, r.ln, r.UV, r.P0, r.N0 = [a.copy() for a in (s.V, s.F, s.mat, s.grp, s.sm, s.ln, s.UV, s.P0, s.N0 if len(s.N0) == len(s.V) else np.zeros_like(s.V))]; return r
    def __add__(s, o):
        if o is None: return s
        r = Mesh(); n = len(s.V)
        r.V = np.vstack([s.V, o.V]); r.F = np.vstack([s.F, o.F + n]); r.UV = np.vstack([s.UV, o.UV]); r.P0 = np.vstack([s.P0, o.P0]); r.N0 = np.vstack([s.N0 if len(s.N0) == len(s.V) else np.zeros_like(s.V), o.N0 if len(o.N0) == len(o.V) else np.zeros_like(o.V)])
        r.mat, r.grp, r.sm, r.ln = [np.concatenate([a, b]) for a, b in ((s.mat, o.mat), (s.grp, o.grp), (s.sm, o.sm), (s.ln, o.ln))]
        return r
    __radd__ = lambda s, o: s if (o == 0 or o is None) else o + s
    def move(s, x=0, y=0, z=0): r = s.copy(); r.V = r.V + np.array([x, y, z], float); r.P0 = r.P0 + np.array([x, y, z], float); return r
    def scale(s, x=1, y=None, z=None):
        y = x if y is None else y; z = x if z is None else z
        r = s.copy(); r.V = r.V * np.array([x, y, z], float); r.P0 = r.V.copy(); return r
    def rot(s, a, axis='z', at=(0, 0, 0)):                      # 도(度). z: 화면에서 시계 방향
        r = s.copy(); a = np.radians(a); c, d = np.cos(a), np.sin(a); p = r.V - np.array(at, float)
        i, j = {'z': (0, 1), 'x': (1, 2), 'y': (0, 2)}[axis]
        q = p.copy(); q[:, i] = p[:, i] * c - p[:, j] * d; q[:, j] = p[:, i] * d + p[:, j] * c
        r.V = q + np.array(at, float); r.P0 = r.V.copy(); n = r.N0; nn = n.copy(); nn[:, i] = n[:, i] * c - n[:, j] * d; nn[:, j] = n[:, i] * d + n[:, j] * c; r.N0 = nn; return r
    def warp(s, fn): r = s.copy(); r.V = np.asarray(fn(r.V.copy()), float); r.P0 = r.V.copy(); return r
    def setm(s, name): r = s.copy(); r.mat[:] = mid(name); return r
    def one(s, ln=None):                                        # 한 덩어리로 묶기(안쪽 선 없음)
        r = s.copy(); r.grp[:] = newgrp()
        if ln is not None: r.ln[:] = ln
        return r
    def line(s, ln): r = s.copy(); r.ln[:] = ln; return r
    def bounds(s): return s.V.min(0), s.V.max(0)

def join(ms):
    ms = [m for m in ms if m is not None and len(m.F)]
    r = Mesh()
    if not ms: return r
    off = np.cumsum([0] + [len(m.V) for m in ms[:-1]])
    r.V = np.vstack([m.V for m in ms]); r.UV = np.vstack([m.UV for m in ms]); r.P0 = np.vstack([m.P0 for m in ms]); r.N0 = np.vstack([m.N0 if len(m.N0) == len(m.V) else np.zeros_like(m.V) for m in ms])
    r.F = np.vstack([m.F + o for m, o in zip(ms, off)])
    r.mat, r.grp, r.sm, r.ln = [np.concatenate([getattr(m, k) for m in ms]) for k in ('mat', 'grp', 'sm', 'ln')]
    return r

def quad(p0, p1, p2, p3, mat, uv=None, grp=None, ln=None):
    P = np.array([p0, p1, p2, p3], float)
    if uv is None:
        a = np.linalg.norm(P[1] - P[0]); b = np.linalg.norm(P[3] - P[0]); uv = [[0, 0], [a, 0], [a, b], [0, b]]
    return Mesh(P, [[0, 1, 2], [0, 2, 3]], mat, grp, False, uv, ln)
def tri(p0, p1, p2, mat, grp=None, ln=None):
    P = np.array([p0, p1, p2], float); return Mesh(P, [[0, 1, 2]], mat, grp, False, P[:, [0, 2]], ln)

def box(sx, sy, sz, at=(0, 0, 0), mat='wood', top=None, front=None, side=None, grp=None, taper=1.0, ln=None):
    """at = 바닥 가운데. taper: 윗면 크기 비율(숫자 또는 (x,y))"""
    x, y, z = at; tx, ty = (taper, taper) if np.isscalar(taper) else taper; a, b = sx / 2, sy / 2; g = newgrp() if grp is None else grp
    lo = [(-a, -b), (a, -b), (a, b), (-a, b)]; hi = [(p * tx, q * ty) for p, q in lo]
    L = [np.array([x + p, y + q, z]) for p, q in lo]; H = [np.array([x + p, y + q, z + sz]) for p, q in hi]; ms = []
    ms.append(quad(H[0], H[1], H[2], H[3], top or mat, [[0, 0], [sx, 0], [sx, sy], [0, sy]], g, ln))
    ms.append(quad(L[3], L[2], H[2], H[3], front or mat, [[0, 0], [sx, 0], [sx, sz], [0, sz]], g, ln))        # 앞(남)
    ms.append(quad(L[1], L[0], H[0], H[1], front or mat, [[0, 0], [sx, 0], [sx, sz], [0, sz]], g, ln))        # 뒤
    ms.append(quad(L[2], L[1], H[1], H[2], side or mat, [[0, 0], [sy, 0], [sy, sz], [0, sz]], g, ln))         # 오른쪽
    ms.append(quad(L[0], L[3], H[3], H[0], side or mat, [[0, 0], [sy, 0], [sy, sz], [0, sz]], g, ln))         # 왼쪽
    ms.append(quad(L[0], L[1], L[2], L[3], mat, None, g, ln))
    return join(ms)

def beam(p, q, w, h=None, mat='wood', grp=None, ln=None):
    """p 에서 q 까지 네모 막대(굵기 w x h)"""
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d /= max(L, 1e-6); h = w if h is None else h
    up = np.array([0, 0, 1.]) if abs(d[2]) < .95 else np.array([0, 1., 0]); s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d)
    c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; A = [p + s * a + u * b for a, b in c]; B = [q + s * a + u * b for a, b in c]; g = newgrp() if grp is None else grp; ms = []
    for i in range(4):
        j = (i + 1) % 4; ww = np.linalg.norm(A[i] - A[j]); ms.append(quad(A[i], A[j], B[j], B[i], mat, [[0, 0], [0, ww], [L, ww], [L, 0]], g, ln))
    ms.append(quad(*A, mat, None, g, ln)); ms.append(quad(*B, mat, None, g, ln)); return join(ms)

def cyl(r, h, at=(0, 0, 0), axis='z', n=14, r2=None, mat='wood', cap=None, grp=None, smooth=True, ln=None, caps=True):
    """axis 방향으로 h 만큼. at = 시작 면 가운데"""
    r2 = r if r2 is None else r2; g = newgrp() if grp is None else grp; t = np.arange(n) / n * 2 * np.pi; c, s = np.cos(t), np.sin(t)
    ring = lambda rr, hh: np.stack([c * rr, s * rr, np.full(n, float(hh))], 1); A, B = ring(r, 0), ring(r2, h)
    V = np.vstack([A, B]); F = []; UV = np.vstack([np.stack([t * max(r, r2), np.zeros(n)], 1), np.stack([t * max(r, r2), np.full(n, h)], 1)])
    for i in range(n): j = (i + 1) % n; F += [[i, j, n + j], [i, n + j, n + i]]
    m = Mesh(V, F, mat, g, smooth, UV, ln)
    if caps:
        for rr, hh in ((r, 0), (r2, h)):
            if rr <= 0: continue
            P = np.vstack([ring(rr, hh), [[0, 0, hh]]]); m = m + Mesh(P, [[i, (i + 1) % n, n] for i in range(n)], cap or mat, g, False, P[:, :2], ln)
    if axis == 'x': m.V = m.V[:, [2, 1, 0]]
    elif axis == 'y': m.V = m.V[:, [0, 2, 1]]
    m.V = m.V + np.array(at, float); m.P0 = m.V.copy(); return m

def lathe(prof, n=16, at=(0, 0, 0), mat='clay', grp=None, ln=None, smooth=True):
    """prof = [(r,z)…] 아래에서 위로"""
    g = newgrp() if grp is None else grp; t = np.arange(n) / n * 2 * np.pi; k = len(prof); V = []; UV = []; F = []; acc = 0
    for i, (r, z) in enumerate(prof):
        if i: acc += np.hypot(r - prof[i - 1][0], z - prof[i - 1][1])
        V.append(np.stack([np.cos(t) * r, np.sin(t) * r, np.full(n, float(z))], 1)); UV.append(np.stack([t * max(p[0] for p in prof), np.full(n, acc)], 1))
    for i in range(k - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F += [[a, b, b + n], [a, b + n, a + n]]
    m = Mesh(np.vstack(V), F, mat, g, smooth, np.vstack(UV), ln)
    for i in (0, k - 1):
        if prof[i][0] > 0: m = m + Mesh(np.vstack([V[i], [[0, 0, prof[i][1]]]]), [[j, (j + 1) % n, n] for j in range(n)], mat, g, False, None, ln)
    m.V = m.V + np.array(at, float); m.P0 = m.V.copy(); return m

def ball(rx, ry=None, rz=None, at=(0, 0, 0), n=14, mat='rock', grp=None, ln=None, smooth=True, half=False):
    ry = rx if ry is None else ry; rz = rx if rz is None else rz; k = max(5, n // 2 + 1); a = np.linspace(0 if half else -np.pi / 2, np.pi / 2, k)
    m = lathe([(max(1e-3, np.cos(q)), np.sin(q)) for q in a], n, (0, 0, 0), mat, grp, ln, smooth); m.V = m.V * np.array([rx, ry, rz], float) + np.array(at, float); m.UV = m.V[:, :2] * 1.0; m.P0 = m.V.copy(); return m

def tube(path, r, n=7, mat='wood', grp=None, ln=None, smooth=True, caps=True):
    """꺾은선 path 를 따라가는 관. r = 숫자 또는 점마다 굵기"""
    P = np.array(path, float); k = len(P); r = np.full(k, float(r)) if np.isscalar(r) else np.array(r, float); g = newgrp() if grp is None else grp
    T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-6); up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); U = np.cross(T[0], up); U /= np.linalg.norm(U)
    V = []; UV = []; F = []; t = np.arange(n) / n * 2 * np.pi; acc = 0
    for i in range(k):
        U = U - T[i] * np.dot(U, T[i]); U /= max(np.linalg.norm(U), 1e-6); W = np.cross(T[i], U)
        if i: acc += np.linalg.norm(P[i] - P[i - 1])
        V.append(P[i] + r[i] * (np.cos(t)[:, None] * U + np.sin(t)[:, None] * W)); UV.append(np.stack([np.full(n, acc), t * r.max()], 1))
    for i in range(k - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F += [[a, b, b + n], [a, b + n, a + n]]
    m = Mesh(np.vstack(V), F, mat, g, smooth, np.vstack(UV), ln)
    if caps:
        for i in (0, k - 1):
            if r[i] > .05: m = m + Mesh(np.vstack([V[i], P[i:i + 1]]), [[j, (j + 1) % n, n] for j in range(n)], mat, g, False, None, ln)
    m.P0 = m.V.copy(); return m

def ears(poly):
    """단순 다각형을 삼각형으로"""
    P = [np.array(p, float) for p in poly]; idx = list(range(len(P))); area = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    if area < 0: idx.reverse()
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); out = []; guard = 0
    while len(idx) > 3 and guard < 5000:
        guard += 1
        for i in range(len(idx)):
            a, b, c = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            if cr(P[a], P[b], P[c]) <= 1e-9: continue
            if any(q not in (a, b, c) and cr(P[a], P[b], P[q]) >= 0 and cr(P[b], P[c], P[q]) >= 0 and cr(P[c], P[a], P[q]) >= 0 for q in idx): continue
            out.append([a, b, c]); idx.pop(i); break
        else: break
    if len(idx) == 3: out.append(idx)
    elif len(idx) > 3: out += [[idx[0], idx[i], idx[i + 1]] for i in range(1, len(idx) - 1)]
    return out

def extrude(poly, a, b, axis='z', mat='wood', cap=None, grp=None, ln=None, smooth=False, shrink=1.0):
    """poly 를 axis 방향 a→b 로 밀어낸다. axis 'z': (x,y), 'y': (x,z), 'x': (y,z). shrink: b 쪽 크기 비율"""
    g = newgrp() if grp is None else grp; P = np.array(poly, float); n = len(P); c = P.mean(0); Q = c + (P - c) * shrink
    put = lambda p, h: np.stack({'z': [p[:, 0], p[:, 1], np.full(n, float(h))], 'y': [p[:, 0], np.full(n, float(h)), p[:, 1]], 'x': [np.full(n, float(h)), p[:, 0], p[:, 1]]}[axis], 1)
    A, B = put(P, a), put(Q, b); ms = []; T = ears(poly); acc = 0
    ms.append(Mesh(A, T, cap or mat, g, False, P, ln)); ms.append(Mesh(B, T, cap or mat, g, False, P, ln))
    if smooth:
        F = []; UV = []
        for i in range(n): j = (i + 1) % n; F += [[i, j, n + j], [i, n + j, n + i]]
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))[:-1]]); ms.append(Mesh(np.vstack([A, B]), F, mat, g, True, np.vstack([np.stack([L, np.zeros(n)], 1), np.stack([L, np.full(n, abs(b - a))], 1)]), ln))
    else:
        for i in range(n):
            j = (i + 1) % n; w = np.linalg.norm(P[j] - P[i]); h = abs(b - a); ms.append(quad(A[i], A[j], B[j], B[i], mat, [[acc, 0], [acc + w, 0], [acc + w, h], [acc, h]], g, ln)); acc += w
    return join(ms)

def surf(fn, nu, nv, mat, grp=None, ln=None, uv=None, smooth=True):
    """fn(u,v) -> (x,y,z), u,v ∈ [0,1] 격자 면"""
    g = newgrp() if grp is None else grp; u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); P = np.stack(fn(u.ravel(), v.ravel()), 1); F = []; k = nu + 1
    for j in range(nv):
        for i in range(nu): a = j * k + i; F += [[a, a + 1, a + k + 1], [a, a + k + 1, a + k]]
    UV = np.stack(uv(u.ravel(), v.ravel()), 1) if uv else np.stack([u.ravel() * 100, v.ravel() * 100], 1)
    return Mesh(P, F, mat, g, smooth, UV, ln)

# ── 값 잡음(3차원) ──
def _h(i, j, k, s):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0
def noise3(P, freq=.1, seed=0):
    p = np.asarray(P, float) * freq; i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _h(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, seed) * np.abs(1 - a - f[:, 0]) * np.abs(1 - b - f[:, 1]) * np.abs(1 - c - f[:, 2])
    return r * 2 - 1

def rockmesh(rx, ry, rz, at=(0, 0, 0), mat='rock', seed=0, cuts=9, n=16, grp=None, ln=None, smooth=False):
    """평면으로 잘라 낸 바위(각진 면)"""
    R = np.random.default_rng(seed); m = ball(1, 1, 1, n=n, mat=mat, grp=grp, ln=ln, smooth=smooth); V = m.V
    for _ in range(cuts):
        d = R.normal(size=3); d[2] = abs(d[2]) * .8 + .1; d /= np.linalg.norm(d); k = R.uniform(.62, .86); q = V @ d; V = V - np.maximum(q - k, 0)[:, None] * d
    V = V * np.array([rx, ry, rz]); V[:, 2] = np.maximum(V[:, 2], -rz * .15); V[:, 2] -= V[:, 2].min(); m.V = V + np.array(at, float); m.P0 = m.V.copy(); m.UV = m.V[:, :2].copy(); return m
