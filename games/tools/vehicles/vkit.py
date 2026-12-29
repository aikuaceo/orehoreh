# vkit.py — 탈것 모델링 도구 모음.
# 좌표계는 glTF 와 같다: x = 차의 왼쪽(+), y = 위(+), z = 앞(+), 단위 m, 원점은 땅바닥 한가운데.
# 모든 모양은 M(꼭짓점, 면) 으로 만들고, Vehicle.add() 로 부품(node)과 재질(mat)을 붙여 모은다.
import math, json, struct, os, io
import numpy as np
DRY = os.environ.get('DRY') == '1'      # 블렌더 없이 코드만 시험할 때
if not DRY:
    import bpy, bmesh
    from mathutils import Vector, geometry

TAU = math.tau
def rad(d): return d * math.pi / 180.0
def lerp(a, b, t): return a + (b - a) * t

# ───────────────────────── 메시 ─────────────────────────
class M:
    """꼭짓점 배열 v(n,3), 면 목록 f, 면마다의 전개 좌표 uv(없으면 자동), 면 표시 tag(1=모서리 깎은 면)"""
    __slots__ = ('v', 'f', 'uv', 'tag', 'grp')
    def __init__(s, v, f, uv=None, tag=None, grp=None):
        s.v = np.asarray(v, float).reshape(-1, 3); s.f = [tuple(int(i) for i in q) for q in f]
        s.uv = list(uv) if uv is not None else [None] * len(s.f)
        s.tag = list(tag) if tag is not None else [0] * len(s.f)
        s.grp = list(grp) if grp is not None else [0] * len(s.f)   # 전개 조각 번호(uv 가 있을 때만 뜻이 있다)
    def copy(s): return M(s.v.copy(), s.f, s.uv, s.tag, s.grp)
    def move(s, x=0, y=0, z=0): r = s.copy(); r.v = r.v + np.array([x, y, z], float); return r
    def at(s, p): return s.move(*p)
    def scale(s, x=1, y=None, z=None, c=(0, 0, 0)):
        if y is None: y = z = x
        r = s.copy(); c = np.array(c, float); r.v = (r.v - c) * np.array([x, y, z], float) + c
        if x * y * z < 0: r = r.flip()
        return r
    def rot(s, axis, deg, c=(0, 0, 0)):
        a = rad(deg); C, S = math.cos(a), math.sin(a)
        R = {'x': [[1, 0, 0], [0, C, -S], [0, S, C]], 'y': [[C, 0, S], [0, 1, 0], [-S, 0, C]], 'z': [[C, -S, 0], [S, C, 0], [0, 0, 1]]}[axis]
        r = s.copy(); c = np.array(c, float); r.v = (r.v - c) @ np.array(R).T + c; return r
    def mat3(s, R, t=(0, 0, 0)): r = s.copy(); r.v = r.v @ np.array(R, float).T + np.array(t, float); return r.flip() if np.linalg.det(np.array(R, float)) < 0 else r
    def flip(s): return M(s.v, [q[::-1] for q in s.f], [None if u is None else u[::-1] for u in s.uv], s.tag, s.grp)
    def mx(s): return s.scale(-1, 1, 1)                       # 좌우 대칭
    def __add__(s, o):
        n = len(s.v); g = (max(s.grp) + 1) if s.grp else 0
        return M(np.vstack([s.v, o.v]), s.f + [tuple(i + n for i in q) for q in o.f], s.uv + o.uv, s.tag + o.tag, s.grp + [k + g for k in o.grp])
    def fn(s, f): r = s.copy(); r.v = np.array([f(*p) for p in r.v], float); return r
    def nouv(s): r = s.copy(); r.uv = [None] * len(r.f); return r
    @property
    def lo(s): return s.v.min(0)
    @property
    def hi(s): return s.v.max(0)

def join(ms):
    ms = [m for m in ms if m is not None and len(m.f)]
    if not ms: return M(np.zeros((0, 3)), [])
    vs, fs, uv, tag, grp, n, g = [], [], [], [], [], 0, 0
    for m in ms:
        vs.append(m.v); fs += [tuple(i + n for i in q) for q in m.f]; uv += m.uv; tag += m.tag; grp += [k + g for k in m.grp]
        n += len(m.v); g += (max(m.grp) + 1) if m.grp else 0
    return M(np.vstack(vs), fs, uv, tag, grp)

# ───────────────────────── 기본 모양 ─────────────────────────
def poly(v, f): return M(v, f)

def box(sx, sy, sz, at=(0, 0, 0), bev=0, seg=1, ang=30):
    """가운데가 at 인 직육면체"""
    x, y, z = sx / 2, sy / 2, sz / 2
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
    m = M(v, f); m = bevel(m, bev, seg, ang) if bev else m
    return m.at(at)

def boxb(x0, x1, y0, y1, z0, z1, bev=0, seg=1): return box(x1 - x0, y1 - y0, z1 - z0, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), bev, seg)

def _ccw(p):
    a = 0; n = len(p)
    for i in range(n): x0, y0 = p[i]; x1, y1 = p[(i + 1) % n]; a += x0 * y1 - x1 * y0
    return a > 0

def tri2d(loops):
    """구멍 뚫린 다각형을 삼각형으로 나눈다. loops[0]=바깥 테두리"""
    ls = [[Vector((p[0], p[1], 0)) for p in l] for l in loops]
    return [tuple(t) for t in geometry.tessellate_polygon(ls)]

def prism(pts, w0, w1, axis='x', bev=0, seg=1, holes=None, caps=True, ang=30):
    """옆모습 다각형 pts 를 axis 방향으로 w0→w1 만큼 늘린 기둥.
    axis='x': pts=(z,y) · axis='y': pts=(x,z) · axis='z': pts=(x,y)"""
    pts = [tuple(p) for p in pts]
    if not _ccw(pts): pts = pts[::-1]
    hs = [list(h) if not _ccw(h) else list(h)[::-1] for h in (holes or [])]
    put = {'x': lambda a, b, w: (w, b, a), 'y': lambda a, b, w: (a, w, b), 'z': lambda a, b, w: (a, b, w)}[axis]
    v, f, n = [], [], 0
    allp = [pts] + hs; flat = [p for l in allp for p in l]; N = len(flat)
    v = [put(a, b, w0) for a, b in flat] + [put(a, b, w1) for a, b in flat]
    s = 0
    for l in allp:
        k = len(l)
        for i in range(k): a, b = s + i, s + (i + 1) % k; f.append((a, b, b + N, a + N))
        s += k
    if caps:
        if hs:
            for t in tri2d(allp): f.append((t[2], t[1], t[0])); f.append(tuple(i + N for i in t))
        else: f.append(tuple(range(N))[::-1]); f.append(tuple(i + N for i in range(N)))
    m = orient(M(v, f)) if caps else M(v, f)
    return bevel(m, bev, seg, ang) if bev else m

def plate(corners, th, bev=0, side=-1):
    """공간에 놓인 평면 다각형(반시계) 판. side=-1 이면 법선 반대쪽으로 두께를 준다"""
    c = np.array(corners, float); n = np.zeros(3)
    for i in range(len(c)): n += np.cross(c[i], c[(i + 1) % len(c)])
    n /= np.linalg.norm(n); b = c + n * th * side; k = len(c)
    v = np.vstack([c, b]); f = [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]
    m = orient(M(v, f)); return bevel(m, bev) if bev else m

def sheet(corners, th=.012, bev=0): return plate(corners, th, bev)

def _arc_uv(r0, r1): return abs(r1 - r0)

def lathe(prof, n=16, axis='y', at=(0, 0, 0), a0=0, a1=360, cap0=False, cap1=False, sharp=40, close=False, phase=0.0, uvs=1.0):
    """옆선 prof=[(r, h), …] 을 축 둘레로 돌린 모양. 전개는 옆면=띠, 넓은 면=원판으로 나눠 만든다.
    prof 는 아래에서 위로(바깥쪽이 오른쪽) 가면 바깥을 향한다. close=True 면 옆선이 닫힌 고리(도넛)"""
    P = [tuple(map(float, p)) for p in prof]; full = abs(a1 - a0) >= 359.99; na = n if full else n + 1
    ang = [rad(a0 + (a1 - a0) * (i + phase) / n) for i in range(na)]
    v, idx = [], []
    for r, h in P:
        if abs(r) < 1e-6: idx.append([len(v)] * (na)); v.append((0, h, 0))
        else: idx.append(list(range(len(v), len(v) + na))); v += [(r * math.sin(a), h, r * math.cos(a)) for a in ang]
    f, uv, grp, g = [], [], [], 0
    segs = [(i, i + 1) for i in range(len(P) - 1)] + ([(len(P) - 1, 0)] if close else [])
    segs = [(i, j) for i, j in segs if math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1]) > 1e-7]
    def kind(i, j): dr, dh = P[j][0] - P[i][0], P[j][1] - P[i][1]; return 'd' if abs(dr) > abs(dh) * 1.35 else 's'
    def direc(i, j): return math.atan2(P[j][1] - P[i][1], P[j][0] - P[i][0])
    # 옆선 조각을 묶는다: 크게 꺾이거나 성격(띠/원판)이 바뀌면 새 전개 조각
    groups, prev = [], None
    for (i, j) in segs:
        k = kind(i, j); d = direc(i, j)
        if prev is None or prev[0] != k or abs((d - prev[1] + math.pi) % TAU - math.pi) > rad(sharp): groups.append([k, []])
        groups[-1][1].append((i, j)); prev = (k, d)
    for k, gs in groups:
        g += 1; L = 0; rs = [P[i][0] for q in gs for i in q]; rmax, rmin = max(rs), min(rs)
        if k == 'd' and rmin > rmax * .5: k = 's'                       # 폭이 좁은 고리(타이어 옆면 등)는 띠로 펼쳐 자리를 아낀다
        base = (rmax + rmin) / 2 if k == 's' else 1; inward = P[gs[0][1]][0] < P[gs[0][0]][0]; R0 = P[gs[0][0]][0]
        aa = ang + [ang[0] + rad(a1 - a0)] if full else ang
        for (i, j) in gs:
            ln = math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1])
            if k == 's':
                q0, q1 = L, L + ln; pu = lambda t, w: (base * aa[t] * uvs, (q0 if w == 0 else q1) * uvs)
            else:                                 # 원판: 안쪽 반지름부터 옆선 길이만큼 벌린다
                ra, rb = (R0 - L, R0 - L - ln) if inward else (R0 + L, R0 + L + ln)
                if inward and gs[-1][1] and P[gs[-1][1]][0] < 1e-6: tot = sum(math.hypot(P[y][0] - P[x][0], P[y][1] - P[x][1]) for x, y in gs); ra, rb = tot - L, tot - L - ln
                pu = lambda t, w, ra=ra, rb=rb: ((ra if w == 0 else rb) * math.sin(aa[t]) * uvs, (ra if w == 0 else rb) * math.cos(aa[t]) * uvs)
            for t in range(n):
                t1 = (t + 1) % na if full else t + 1
                q = [idx[i][t], idx[i][t1], idx[j][t1], idx[j][t]]; c = [pu(t, 0), pu(t + 1, 0), pu(t + 1, 1), pu(t, 1)]
                if q[0] == q[1]: q.pop(1); c.pop(1)
                elif q[2] == q[3]: q.pop(3); c.pop(3)
                f.append(tuple(q)); uv.append(c); grp.append(g)
            L += ln
    for flag, row, sgn in ((cap0, idx[0], -1), (cap1, idx[-1], 1)):
        if flag and len(set(row)) > 2:
            g += 1; q = tuple(row) if sgn > 0 else tuple(row)[::-1]; f.append(q); uv.append([(v[i][0] * uvs, v[i][2] * uvs) for i in q]); grp.append(g)
    m = M(v, f, uv, None, grp)
    if axis == 'x': m = m.mat3([[0, 1, 0], [1, 0, 0], [0, 0, -1]])       # 높이축 y → x
    elif axis == 'z': m = m.mat3([[1, 0, 0], [0, 0, -1], [0, 1, 0]])     # 높이축 y → z
    return m.at(at)

def cyl(r, h, n=16, axis='y', at=(0, 0, 0), bev=0, r1=None, bseg=1, a0=0, a1=360, phase=0.0, caps=(1, 1)):
    """가운데가 at 인 원기둥(위아래 반지름을 달리하면 원뿔대). bev 는 모서리 둥글림"""
    r1 = r if r1 is None else r1; h2 = h / 2; P = []
    def corner(rr, y, s): return [(rr - bev + bev * math.sin(t), y - s * bev * (1 - math.cos(t))) for t in [math.pi / 2 * i / bseg for i in range(bseg + 1)]]
    if caps[0]: P.append((0, -h2))
    if bev and caps[0]: P += corner(r, -h2, -1)
    else: P.append((r, -h2))
    if bev and caps[1]: P += corner(r1, h2, 1)[::-1]
    else: P.append((r1, h2))
    if caps[1]: P.append((0, h2))
    return lathe(P, n, axis, at, a0, a1, phase=phase)

def tube(path, r, n=6, closed=False, caps=True, up=None, rfun=None, flat=1.0):
    """길 path 를 따라가는 관(난간, 손잡이, 밧줄, 배관)"""
    P = np.array(path, float); k = len(P); T = np.zeros_like(P)
    for i in range(k):
        a = P[(i - 1) % k] if (closed or i > 0) else P[i]; b = P[(i + 1) % k] if (closed or i < k - 1) else P[i]
        d0 = P[i] - a; d1 = b - P[i]; d0 = d0 / (np.linalg.norm(d0) + 1e-12); d1 = d1 / (np.linalg.norm(d1) + 1e-12); t = d0 + d1; T[i] = t / (np.linalg.norm(t) + 1e-12)
    u = np.array(up if up is not None else (0, 1, 0), float)
    if abs(np.dot(u, T[0])) > .95: u = np.array((1, 0, 0), float) if abs(T[0][0]) < .9 else np.array((0, 0, 1), float)
    N = np.cross(T[0], u); N /= np.linalg.norm(N); v, S, L = [], [], 0; rs = []
    for i in range(k):
        if i > 0:
            N = N - T[i] * np.dot(N, T[i]); N /= np.linalg.norm(N) + 1e-12; L += np.linalg.norm(P[i] - P[i - 1])
        B = np.cross(T[i], N); ri = rfun(i / (k - 1)) * r if rfun else r; rs.append(ri)
        # 꺾이는 곳에서 굵기가 줄지 않도록 이음각만큼 넓힌다
        w = 1.0
        if (closed or 0 < i < k - 1):
            a = P[(i - 1) % k]; d0 = P[i] - a; d0 /= np.linalg.norm(d0) + 1e-12; c = max(.6, np.dot(d0, T[i])); w = 1 / c
        for j in range(n): a = TAU * j / n; v.append(P[i] + (N * math.cos(a) * ri * w + B * math.sin(a) * ri * flat))
        S.append(L)
    if closed: S.append(L + np.linalg.norm(P[0] - P[-1]))
    f, uv = [], []
    for i in range(k if closed else k - 1):
        i1 = (i + 1) % k
        for j in range(n):
            j1 = (j + 1) % n; f.append((i * n + j, i1 * n + j, i1 * n + j1, i * n + j1)); c = TAU * r / n
            uv.append([(j * c, S[i]), (j * c, S[i + 1]), ((j + 1) * c, S[i + 1]), ((j + 1) * c, S[i])])
    grp = [0] * len(f)
    if caps and not closed:
        q = tuple(range(n)); f.append(q); uv.append([(math.cos(TAU * j / n) * r, math.sin(TAU * j / n) * r) for j in q]); grp.append(1)
        q = tuple((k - 1) * n + j for j in range(n))[::-1]; f.append(q); uv.append([(math.cos(TAU * (j % n) / n) * r, math.sin(TAU * (j % n) / n) * r) for j in q]); grp.append(2)
    return orient(M(v, f, uv, None, grp))

def smooth_path(pts, n=6, closed=False):
    """점들을 지나는 부드러운 곡선(Catmull-Rom)"""
    P = [np.array(p, float) for p in pts]; k = len(P); out = []
    rng = range(k if closed else k - 1)
    for i in rng:
        g = (lambda j: P[j % k]) if closed else (lambda j: P[max(0, min(k - 1, j))])
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        for s in range(n): t = s / n; out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed: out.append(P[-1])
    return [tuple(p) for p in out]

def loft(secs, cap0=True, cap1=True, closed=True, uv=False, ulen=None):
    """같은 점 수의 단면들을 이어 붙인다. secs[i] = [(x,y,z), …]"""
    k = len(secs[0]); v = [p for s in secs for p in s]; f, uvs, grp = [], [], []
    A = np.array(secs, float)
    if uv:
        seglen = np.linalg.norm(np.diff(np.concatenate([A, A[:, :1]], 1) if closed else A, axis=1), axis=2).mean(0); U = np.concatenate([[0], np.cumsum(seglen)])
        vl = np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1); VV = np.concatenate([[0], np.cumsum(vl)])
    for i in range(len(secs) - 1):
        for j in range(k if closed else k - 1):
            j1 = (j + 1) % k; f.append((i * k + j, i * k + j1, (i + 1) * k + j1, (i + 1) * k + j))
            uvs.append([(U[j], VV[i]), (U[j + 1], VV[i]), (U[j + 1], VV[i + 1]), (U[j], VV[i + 1])] if uv else None); grp.append(0)
    if cap0: f.append(tuple(range(k))[::-1]); uvs.append(None); grp.append(1)
    if cap1: f.append(tuple((len(secs) - 1) * k + j for j in range(k))); uvs.append(None); grp.append(2)
    m = M(v, f, uvs, None, grp)
    return orient(m) if cap0 and cap1 else m

def grid(fn, nu, nv, closed_u=False):
    """fn(u,v)->(x,y,z), u,v∈[0,1] 인 곡면"""
    v = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; f = []; w = nu + 1
    for j in range(nv):
        for i in range(nu): f.append((j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i))
    return M(v, f)

def thicken(m, th):
    """열린 면에 두께를 준다(천, 얇은 철판)"""
    n = vnormals(m); k = len(m.v); v = np.vstack([m.v, m.v - n * th]); f = list(m.f) + [tuple(i + k for i in q[::-1]) for q in m.f]
    cnt = {}
    for q in m.f:
        for i in range(len(q)): a, b = q[i], q[(i + 1) % len(q)]; cnt[(a, b)] = 1
    for (a, b) in list(cnt):
        if (b, a) not in cnt: f.append((b, a, a + k, b + k))
    return M(v, f)

def vnormals(m):
    n = np.zeros_like(m.v)
    for q in m.f:
        c = m.v[list(q)]; nn = np.zeros(3)
        for i in range(len(q)): nn += np.cross(c[i], c[(i + 1) % len(q)])
        for i in q: n[i] += nn
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)

def dome(r, h, n=16, k=4, axis='y', at=(0, 0, 0), base=0.0, cap=True):
    """납작한 반구"""
    P = [(r, -base)] if base else []
    P += [(r * math.cos(t), h * math.sin(t)) for t in [math.pi / 2 * i / k for i in range(k)]] + [(0, h)]
    if cap: P = [(0, P[0][1])] + P
    return lathe(P, n, axis, at)

def ring(r, R, h, n=16, axis='y', at=(0, 0, 0), bev=0):
    """속이 빈 원통(관, 테)"""
    b = bev
    P = [(r, -h / 2), (R - b, -h / 2), (R, -h / 2 + b), (R, h / 2 - b), (R - b, h / 2), (r, h / 2)] if b else [(r, -h / 2), (R, -h / 2), (R, h / 2), (r, h / 2)]
    return lathe(P, n, axis, at, close=True)

def torus(R, r, n=24, k=8, axis='y', at=(0, 0, 0)):
    P = [(R + r * math.cos(-math.pi / 2 + TAU * i / k), r * math.sin(-math.pi / 2 + TAU * i / k)) for i in range(k)]
    return lathe(P, n, axis, at, close=True, sharp=200)

# ───────────────────────── 다듬기 ─────────────────────────
def _tobm(m):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in m.v]; tag = bm.faces.layers.int.new('tag')
    for q, t in zip(m.f, m.tag):
        if len(set(q)) < 3: continue
        try: fc = bm.faces.new([vs[i] for i in q]); fc[tag] = t
        except ValueError: pass
    return bm
def _frombm(bm):
    bm.verts.index_update(); tag = bm.faces.layers.int.get('tag'); v = np.array([tuple(x.co) for x in bm.verts]).reshape(-1, 3)
    f = [tuple(l.vert.index for l in fc.loops) for fc in bm.faces]; t = [fc[tag] for fc in bm.faces] if tag else None; bm.free(); return M(v, f, None, t)

def orient(m):
    """닫힌 모양의 면을 모두 바깥으로 돌린다"""
    v = m.v; vol = 0
    for q in m.f:
        a = v[q[0]]
        for i in range(1, len(q) - 1): vol += np.dot(a, np.cross(v[q[i]], v[q[i + 1]]))
    return m if vol >= 0 else m.flip()

def weld(m, d=1e-5):
    bm = _tobm(m); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=d); return _frombm(bm)

def bevel(m, w, seg=1, ang=30, convex_only=False, sel=None, fix=True):
    """날카로운 모서리를 깎는다. 깎인 면은 tag=1 (칠이 벗겨지는 자리)"""
    if not w: return m
    bm = _tobm(m); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    if fix: bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    es = []
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        a = e.calc_face_angle_signed(0)
        if abs(a) < rad(ang) or (convex_only and a < 0): continue
        if sel is not None and not sel(np.array(e.verts[0].co), np.array(e.verts[1].co)): continue
        es.append(e)
    if es:
        r = bmesh.ops.bevel(bm, geom=es, offset=w, offset_type='OFFSET', segments=seg, profile=.5, affect='EDGES', clamp_overlap=True, material=-1, loop_slide=True, harden_normals=False)
        tag = bm.faces.layers.int.get('tag')
        for fc in r['faces']: fc[tag] = 1
        bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:])
    return _frombm(bm)

def triangulate(m):
    bm = _tobm(m); bmesh.ops.triangulate(bm, faces=bm.faces[:]); return _frombm(bm)

def boolean(a, b, op='DIFFERENCE'):
    """블렌더 불리언(구멍 뚫기). 결과는 전개 정보가 없다"""
    obs = []
    for i, m in enumerate((a, b)):
        me = bpy.data.meshes.new('t%d' % i); me.from_pydata([tuple(p) for p in m.v], [], m.f); me.update(); o = bpy.data.objects.new('t%d' % i, me); bpy.context.scene.collection.objects.link(o); obs.append(o)
    md = obs[0].modifiers.new('b', 'BOOLEAN'); md.operation = op; md.object = obs[1]; md.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ev = obs[0].evaluated_get(dg); me = ev.to_mesh()
    v = np.array([tuple(x.co) for x in me.vertices]); f = [tuple(p.vertices) for p in me.polygons]; ev.to_mesh_clear()
    for o in obs: d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    return M(v, f)

def subdiv(m, n=1):
    bm = _tobm(m)
    for _ in range(n): bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    return _frombm(bm)

def rounded_rect(w, h, r, k=3, c=(0, 0)):
    """둥근 네모 테두리 점들(반시계)"""
    o = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(k + 1): a = rad(a0 + 90 * i / k); o.append((c[0] + cx + r * math.cos(a), c[1] + cy + r * math.sin(a)))
    return o
def circle2(r, n, c=(0, 0), a0=0): return [(c[0] + r * math.cos(rad(a0) + TAU * i / n), c[1] + r * math.sin(rad(a0) + TAU * i / n)) for i in range(n)]

class Surf:
    """모양 위의 점과 법선을 광선으로 찾는다(부속 붙일 자리)"""
    def __init__(s, m):
        from mathutils.bvhtree import BVHTree
        s.t = BVHTree.FromPolygons([tuple(p) for p in m.v], m.f)
    def hit(s, o, d, off=0.0):
        l, n, i, r = s.t.ray_cast(Vector(o), Vector(d).normalized())
        if l is None: raise ValueError('표면을 못 찾음 %s %s' % (o, d))
        n = np.array(n); n = n if np.dot(n, d) < 0 else -n; return np.array(l) + n * off, n

# ───────────────────────── 노이즈(결정적) ─────────────────────────
def hash01(*a):
    h = 2166136261
    for x in a:
        h ^= int(x) & 0xffffffff; h = (h * 16777619) & 0xffffffff; h ^= h >> 13
    h = (h * 1274126177) & 0xffffffff; h ^= h >> 16; return h / 4294967296.0
def vnoise(x, y=0.0, z=0.0, seed=0):
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z); fx, fy, fz = x - xi, y - yi, z - zi
    fx, fy, fz = [t * t * (3 - 2 * t) for t in (fx, fy, fz)]; r = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): r += hash01(xi + i, yi + j, zi + k, seed) * (fx if i else 1 - fx) * (fy if j else 1 - fy) * (fz if k else 1 - fz)
    return r * 2 - 1

# ───────────────────────── 전개(UV) ─────────────────────────
def face_normals(m):
    N, A = np.zeros((len(m.f), 3)), np.zeros(len(m.f))
    for i, q in enumerate(m.f):
        c = m.v[list(q)]; n = np.zeros(3); o = c[0]
        for j in range(1, len(q) - 1): n += np.cross(c[j] - o, c[j + 1] - o)
        l = np.linalg.norm(n); A[i] = l / 2; N[i] = n / l if l > 1e-14 else (0, 1, 0)
    return N, A

def auto_uv(m, ang=62):
    """면들을 방향이 비슷한 이웃끼리 묶어 평면으로 펼친다"""
    if all(u is not None for u in m.uv): return m
    N, A = face_normals(m); nb = {}
    key = {}; pid = []                                      # 같은 자리 꼭짓점은 하나로 본다
    for p in np.round(m.v, 5): pid.append(key.setdefault(tuple(p), len(key)))
    for i, q in enumerate(m.f):
        if m.uv[i] is not None: continue
        for j in range(len(q)): a, b = pid[q[j]], pid[q[(j + 1) % len(q)]]; nb.setdefault((min(a, b), max(a, b)), []).append(i)
    adj = {}
    for fs in nb.values():
        for a in fs:
            for b in fs:
                if a != b: adj.setdefault(a, set()).add(b)
    todo = {i for i in range(len(m.f)) if m.uv[i] is None}; g = max([m.grp[i] for i in range(len(m.f)) if m.uv[i] is not None], default=-1) + 1
    uv, grp = list(m.uv), list(m.grp); order = sorted(todo, key=lambda i: -A[i]); ct = math.cos(rad(ang))
    for s in order:
        if s not in todo: continue
        chart, stack = [], [s]; todo.discard(s); n0 = N[s]
        while stack:
            a = stack.pop(); chart.append(a)
            for b in adj.get(a, ()):
                if b in todo and np.dot(N[b], n0) > ct: todo.discard(b); stack.append(b)
        n = sum(N[i] * A[i] for i in chart); l = np.linalg.norm(n); n = n / l if l > 1e-9 else n0
        q = m.f[s]; c = m.v[list(q)]; e = [c[(i + 1) % len(q)] - c[i] for i in range(len(q))]; t = max(e, key=lambda d: np.dot(d, d)); t = t - n * np.dot(t, n); t /= np.linalg.norm(t) + 1e-12; b = np.cross(n, t)
        for i in chart: P = m.v[list(m.f[i])]; uv[i] = [(float(np.dot(p, t)), float(np.dot(p, b))) for p in P]; grp[i] = g
        g += 1
    return M(m.v, m.f, uv, m.tag, grp)

class Skyline:
    def __init__(s, w): s.w = w; s.sk = [(0, 0, w)]; s.h = 0
    def put(s, w, h):
        best = None; sk = s.sk; n = len(sk)
        for i in range(n):
            x = sk[i][0]
            if x + w > s.w: break
            y = 0; j = i; rem = w
            while rem > 0: y = max(y, sk[j][1]); rem -= sk[j][2] - (x - sk[j][0] if j == i else 0); j += 1
            if best is None or y + h < best[0] or (y + h == best[0] and x < best[1]): best = (y + h, x, y)
        if best is None: return None
        _, x, y = best; ns = []
        for (a, b, c) in sk:
            if a + c <= x or a >= x + w: ns.append((a, b, c)); continue
            if a < x: ns.append((a, b, x - a))
            if a + c > x + w: ns.append((x + w, b, a + c - x - w))
        ns.append((x, y + h, w)); ns.sort(); mg = [ns[0]]
        for t in ns[1:]:
            if t[1] == mg[-1][1]: mg[-1] = (mg[-1][0], mg[-1][1], mg[-1][2] + t[2])
            else: mg.append(t)
        s.sk = mg; s.h = max(s.h, y + h); return x, y

def pack(sizes, pad=3, size=1024, target=1.0):
    """직사각형들을 정사각형 한 장에 담는 가장 큰 배율을 찾는다. sizes=[(w,h)] (미터×가중치). 결과: 배율, [(x,y,회전)]"""
    lo, hi = 1.0, 4000.0; best = None
    order = sorted(range(len(sizes)), key=lambda i: (-max(sizes[i]), -min(sizes[i])))
    area = sum(w * h for w, h in sizes); hi = math.sqrt(size * size / max(area, 1e-9)) * 1.02; lo = hi * .35
    def attempt(k):
        S = Skyline(size); out = [None] * len(sizes)
        R = []
        for i in order:
            w, h = sizes[i]; a, b = math.ceil(w * k) + pad * 2, math.ceil(h * k) + pad * 2; rot = b > a      # 긴 쪽을 가로로 눕힌다
            if rot: a, b = b, a
            R.append((b, a, i, rot))
        R.sort(key=lambda t: (-t[0], -t[1]))
        for b, a, i, rot in R:
            if a > size: return None
            p = S.put(a, b)
            if p is None or p[1] + b > size: return None
            out[i] = (p[0] + pad, p[1] + pad, rot)
        return out
    for _ in range(11):
        k = (lo + hi) / 2; r = attempt(k)
        if r: best = (k, r); lo = k
        else: hi = k
    if best is None:
        k = lo
        while best is None and k > 1: k *= .8; r = attempt(k); best = (k, r) if r else None
    return best

# ───────────────────────── 탈것 ─────────────────────────
def fit_loc(a, b):
    """부속 좌표 a → 차 좌표 b 로 옮긴 회전 R 과 이동 t (b = a·Rᵀ + t). 무늬를 부속 좌표로 그릴 때 쓴다"""
    ca, cb = a.mean(0), b.mean(0); U, S, Vt = np.linalg.svd((a - ca).T @ (b - cb)); R = Vt.T @ U.T; return R, cb - R @ ca

class Piece:
    __slots__ = ('m', 'mat', 'node', 'detail', 'uvk', 'share', 'smooth', 'tint', 'ao', 'owner', 'opt', 'variant')

class Vehicle:
    """부품을 모아 전개·굽기·내보내기까지 이어 준다"""
    def __init__(s, id, **info):
        s.id = id; s.info = info; s.nodes = {}; s.pieces = []; s.keys = {}; s.extras = {'zones': [], 'seats': [], 'sockets': {}}; s.paint = {}; s.decals = []; s.seams = []; s.stamps = []; s.size = 1024
        s.node('root', (0, 0, 0), None)
    def node(s, name, pivot=(0, 0, 0), parent='root', **kw): s.nodes[name] = dict(name=name, pivot=tuple(map(float, pivot)), parent=parent, **kw); return name
    def add(s, m, mat='paint', node='hull', detail=0, uvk=1.0, share=None, smooth=48, tint=None, variant='', **opt):
        """share=이름: 같은 이름으로 넣은 모양은 텍스처 자리를 함께 쓴다(바퀴, 볼트 등). variant: 'wreck' 전용 부품 등"""
        if node not in s.nodes: s.node(node)
        p = Piece(); p.m = m; p.mat = mat; p.node = node; p.detail = detail; p.uvk = uvk; p.share = share; p.smooth = smooth; p.opt = opt; p.owner = None; p.variant = variant
        p.tint = tint if tint is not None else hash01(len(s.pieces), 77); s.pieces.append(p); ref = opt.pop('ref', None)
        if ref is not None and (share is None or share not in s.keys): opt['loc'] = fit_loc(ref.v, m.v)
        if share is not None:
            if share in s.keys:
                o = s.keys[share]
                assert len(o.m.f) == len(m.f), 'share 모양이 다름 ' + str(share); p.owner = o; p.tint = o.tint
            else: s.keys[share] = p
        return p
    def sym(s, m, *a, share=None, **k):
        """좌우 대칭으로 두 개 넣는다. share 를 주면 텍스처도 함께 쓴다"""
        x = s.add(m, *a, share=share, **k); y = s.add(m.mx(), *a, share=share, **k); return x, y
    def each(s, m, ats, *a, share=None, **k): return [s.add(m.at(p), *a, share=share, **k) for p in ats]
    def zone(s, name, lo, hi, armor, node=None): s.extras['zones'].append(dict(name=name, min=[min(a, b) for a, b in zip(lo, hi)], max=[max(a, b) for a, b in zip(lo, hi)], armor=armor, **({'node': node} if node else {})))
    def seat(s, name, pos, yaw=0, clip='sit_truck', node=None): s.extras['seats'].append(dict(name=name, pos=list(pos), yaw=yaw, clip=clip, **({'node': node} if node else {})))
    def socket(s, name, pos, node='hull', dir=(0, 0, 1)): s.extras['sockets'][name] = dict(pos=list(pos), node=node, dir=list(dir))

    def cull(s, rays=26, dist=2.5, keep=()):
        """같은 부품(node) 안에서 완전히 가려진 면을 지운다. 여러 번 쓰인 모양은 모든 자리에서 가려질 때만"""
        from mathutils.bvhtree import BVHTree
        D = []; ga = math.pi * (3 - math.sqrt(5))
        for i in range(rays * 2): y = 1 - (i + .5) / rays; r = math.sqrt(max(0, 1 - y * y)); D.append((r * math.cos(ga * i), y, r * math.sin(ga * i)))
        D = np.array(D); by = {}; hidden = {}
        for p in s.pieces: by.setdefault(p.node, []).append(p)
        for nd, ps in by.items():
            V, F, n = [], [], 0; loose = s.nodes[nd].get('kind') == 'track'
            if loose: continue
            for p in ps:
                if p.variant or p.opt.get('noocc') or p.mat in ('glass', 'clear'): continue
                V.append(p.m.v); F += [tuple(i + n for i in q) for q in p.m.f]; n += len(p.m.v)
            if not F: continue
            T = BVHTree.FromPolygons([tuple(x) for x in np.concatenate(V)], F, all_triangles=False, epsilon=0.0)
            for p in ps:
                if p.opt.get('nocull') or p.variant: hidden[id(p)] = [False] * len(p.m.f); continue
                N, A = face_normals(p.m); h = []
                for i, q in enumerate(p.m.f):
                    c = p.m.v[list(q)]; o = c.mean(0); S = [o] + [o + (x - o) * .86 for x in c] + [(o + (c[j] + c[(j + 1) % len(q)]) / 2 * 1.0) / 2 for j in range(len(q))]
                    if A[i] > .25: S += [o + (x - o) * .45 for x in c]
                    vis = False; Q = D[D @ N[i] > .06]
                    for x in S:
                        x = Vector(x + N[i] * .0015)
                        for d in Q:
                            if T.ray_cast(x, d, dist)[0] is None: vis = True; break
                        if vis: break
                    h.append(not vis)
                hidden[id(p)] = h
        gone = 0
        grp = {}
        for p in s.pieces: grp.setdefault(id(p.owner or p), []).append(p)
        for ps in grp.values():
            if any(id(p) not in hidden for p in ps): continue
            H = np.array([hidden[id(p)] for p in ps]).all(0)
            if not H.any(): continue
            gone += int(H.sum()) * len(ps)
            for p in ps:
                k = [i for i in range(len(H)) if not H[i]]; m = p.m; p.m = M(m.v, [m.f[i] for i in k], [m.uv[i] for i in k], [m.tag[i] for i in k], [m.grp[i] for i in k])
        s.pieces = [p for p in s.pieces if len(p.m.f)]; return gone

    # 전개와 배치
    def unwrap(s, size=1024, pad=3, under=.4):
        s.size = size; boxes, refs = [], []
        for p in s.pieces:
            if p.owner is not None or p.opt.get('nouv'): continue
            p.m = auto_uv(p.m, p.opt.get('uvang', 62)); g = {}
            for i, k in enumerate(p.m.grp): g.setdefault(k, []).append(i)
            NA = face_normals(p.m)
            for k, fs in g.items():
                P = np.array([c for i in fs for c in p.m.uv[i]]); bestr = None      # 가장 작은 상자가 되도록 돌린다
                if len(P) > 4 and p.opt.get('rotuv', True):
                    for a in range(0, 90, 6):
                        c, z = math.cos(rad(a)), math.sin(rad(a)); Q = P @ np.array([[c, -z], [z, c]]); w, h = Q.max(0) - Q.min(0)
                        if bestr is None or w * h < bestr[0] * .985: bestr = (w * h, a)
                    a = bestr[1]
                else: a = 0
                uk = p.uvk
                if under and p.opt.get('under', True):
                    nn = sum(NA[0][i] * NA[1][i] for i in fs); ar = sum(NA[1][i] for i in fs); nn = nn / (np.linalg.norm(nn) + 1e-9)
                    if nn[1] < -.8 and ar > .04: uk *= under
                c, z = math.cos(rad(a)), math.sin(rad(a)); Rm = np.array([[c, -z], [z, c]]); Q = P @ Rm; lo = Q.min(0); wh = (Q.max(0) - lo) * uk
                boxes.append((max(wh[0], 1e-4), max(wh[1], 1e-4))); refs.append((p, fs, Rm, lo, uk))
        # 텍스처 한 변보다 긴 조각(배의 옆면, 갑판)은 여러 토막으로 나눠 담는다
        side = math.sqrt(sum(w * h for w, h in boxes) / .80); nb, nr = [], []
        for (w, h), (p, fs, Rm, lo, uk) in zip(boxes, refs):
            if max(w, h) <= side * .92 or len(fs) < 4: nb.append((w, h)); nr.append((p, fs, Rm, lo, uk)); continue
            ax = 0 if w >= h else 1; n = math.ceil(max(w, h) / (side * .62)); C = [(np.mean([q[ax] for q in (np.array(p.m.uv[i]) @ Rm)]) - lo[ax]) * uk / max(w, h) * n for i in fs]
            for j in range(n):
                fj = [i for i, c in zip(fs, C) if min(n - 1, max(0, int(c))) == j]
                if not fj: continue
                Q = np.array([c for i in fj for c in p.m.uv[i]]) @ Rm; l2 = Q.min(0); wh = (Q.max(0) - l2) * uk; nb.append((max(wh[0], 1e-4), max(wh[1], 1e-4))); nr.append((p, fj, Rm, l2, uk))
        boxes, refs = nb, nr
        k, places = pack(boxes, pad, size); s.density = k
        for (p, fs, Rm, lo, uk), (w, h), (x, y, r) in zip(refs, boxes, places):
            for i in fs:
                Q = ((np.array(p.m.uv[i]) @ Rm) - lo) * uk * k
                if r: Q = np.stack([Q[:, 1], h * k * 0 + (w * k - Q[:, 0])], 1)      # 90° 돌림(뒤집지 않음)
                p.m.uv[i] = [((x + a) / size, (y + b) / size) for a, b in Q]
        for p in s.pieces:
            if p.owner is None: continue
            o = p.owner.m; same = all(len(a) == len(b) for a, b in zip(o.f, p.m.f)); mir = p.opt.get('mirrored')
            uv = list(o.uv)
            if s._flipped(o, p.m): uv = [u[::-1] for u in uv]
            p.m = M(p.m.v, p.m.f, uv, o.tag, o.grp)
        s.fill = sum(w * h for w, h in boxes) * k * k / size / size; return k
    @staticmethod
    def _flipped(a, b): return a.f[0] != b.f[0] and tuple(a.f[0][::-1]) == tuple(b.f[0])

    # 면을 삼각형과 법선으로 바꾼다
    def buffers(s, nodes=None, mats=None, variant=None, detail=None, local=True):
        """조건에 맞는 부품을 모아 (pos, nrm, uv, idx, 삼각형별 재질/부품) 배열로"""
        out = dict(pos=[], nrm=[], uv=[], mat=[], piece=[], tri=[], tag=[], detail=[]); n = 0
        for pi, p in enumerate(s.pieces):
            if nodes is not None and p.node not in nodes: continue
            if mats is not None and p.mat not in mats: continue
            if variant is not None and p.variant not in variant: continue
            if detail is not None and p.detail > detail: continue
            a = _corner(p.m, p.smooth); k = len(a['pos'])
            piv = np.array(s.world_pivot(p.node)) if local else 0
            out['pos'].append(a['pos'] - piv); out['nrm'].append(a['nrm']); out['uv'].append(a['uv']); out['tri'].append(a['tri'] + n)
            out['mat'].append(np.full(len(a['tri']), 0)); out['piece'].append(np.full(len(a['tri']), pi)); out['tag'].append(a['tag']); out['detail'].append(np.full(len(a['tri']), p.detail)); n += k
        if not n: return None
        r = {k: np.concatenate(v) for k, v in out.items()}; r['matname'] = [s.pieces[i].mat for i in r['piece']]; return r
    def world_pivot(s, name): return s.nodes[name]['pivot']      # pivot 은 차 전체 좌표로 적는다
    def tris(s): return sum(sum(len(q) - 2 for q in p.m.f) for p in s.pieces)

def _corner(m, smooth):
    """면 넓이로 무게를 준 부드러운 법선. 각이 smooth 보다 크면 나눈다"""
    N, A = face_normals(m); nf = len(m.f); key = {}; pid = np.empty(len(m.v), int)
    for i, p in enumerate(np.round(m.v, 5)): pid[i] = key.setdefault(tuple(p), len(key))
    vf = {}
    for i, q in enumerate(m.f):
        for j, a in enumerate(q): vf.setdefault(pid[a], []).append((i, j))
    ed = {}
    for i, q in enumerate(m.f):
        for j in range(len(q)): a, b = pid[q[j]], pid[q[(j + 1) % len(q)]]; ed.setdefault((min(a, b), max(a, b)), []).append(i)
    ct = math.cos(rad(smooth)); soft = set()
    for e, fs in ed.items():
        for x in range(len(fs)):
            for y in range(x + 1, len(fs)):
                if np.dot(N[fs[x]], N[fs[y]]) > ct: soft.add((fs[x], fs[y])); soft.add((fs[y], fs[x]))
    cn = [[None] * len(q) for q in m.f]
    for v, fl in vf.items():
        par = {i: i for i, _ in fl}
        def find(a):
            while par[a] != a: a = par[a]
            return a
        ids = list(par)
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                if (ids[x], ids[y]) in soft: par[find(ids[x])] = find(ids[y])
        acc = {}
        for i, j in fl: r = find(i); acc[r] = acc.get(r, 0) + N[i] * A[i]
        for i, j in fl: n = acc[find(i)]; l = np.linalg.norm(n); cn[i][j] = n / l if l > 1e-12 else N[i]
    pos, nrm, uv, tri, tag, d = [], [], [], [], [], {}
    for i, q in enumerate(m.f):
        u = m.uv[i] if m.uv[i] is not None else [(0, 0)] * len(q); ids = []
        for j, a in enumerate(q):
            k = (pid[a], tuple(np.round(cn[i][j], 2)), round(u[j][0], 5), round(u[j][1], 5)); t = d.get(k)
            if t is None: t = d[k] = len(pos); pos.append(m.v[a]); nrm.append(cn[i][j]); uv.append(u[j])
            ids.append(t)
        if len(q) == 3: T = [(0, 1, 2)]
        elif len(q) == 4:
            c = m.v[list(q)]; T = [(0, 1, 2), (0, 2, 3)] if np.dot(c[2] - c[0], c[2] - c[0]) <= np.dot(c[3] - c[1], c[3] - c[1]) * 1.0001 else [(0, 1, 3), (1, 2, 3)]
        else:
            n = N[i]; t = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); t /= np.linalg.norm(t); b = np.cross(n, t); P = [(np.dot(m.v[a], t), np.dot(m.v[a], b)) for a in q]
            T = [x if _ccw([P[x[0]], P[x[1]], P[x[2]]]) else x[::-1] for x in tri2d([P])]
        for x in T:
            if ids[x[0]] != ids[x[1]] and ids[x[1]] != ids[x[2]] and ids[x[0]] != ids[x[2]]: tri.append([ids[y] for y in x]); tag.append(m.tag[i])
    return dict(pos=np.array(pos).reshape(-1, 3), nrm=np.array(nrm).reshape(-1, 3), uv=np.array(uv).reshape(-1, 2), tri=np.array(tri, int).reshape(-1, 3), tag=np.array(tag, int))

# ───────────────────────── GLB 쓰기 ─────────────────────────
class GLB:
    def __init__(s): s.j = dict(asset=dict(version='2.0', generator='vkit'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); s.b = bytearray()
    def view(s, data, target=None):
        while len(s.b) % 4: s.b.append(0)
        v = dict(buffer=0, byteOffset=len(s.b), byteLength=len(data)); s.b += data
        if target: v['target'] = target
        s.j['bufferViews'].append(v); return len(s.j['bufferViews']) - 1
    def acc(s, a, typ, target=None, mm=False):
        ct = {np.dtype('float32'): 5126, np.dtype('uint16'): 5123, np.dtype('uint32'): 5125, np.dtype('uint8'): 5121}[a.dtype]; o = dict(bufferView=s.view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if mm: o['min'] = a.min(0).tolist(); o['max'] = a.max(0).tolist()
        s.j['accessors'].append(o); return len(s.j['accessors']) - 1
    def image(s, data, mime='image/jpeg', name=''): s.j['images'].append(dict(bufferView=s.view(data), mimeType=mime, name=name)); s.j['textures'].append(dict(source=len(s.j['images']) - 1, sampler=0)); return len(s.j['textures']) - 1
    def material(s, **k): s.j['materials'].append(k); return len(s.j['materials']) - 1
    def prim(s, b, mat, extras=None):
        A = dict(POSITION=s.acc(b['pos'].astype('float32'), 'VEC3', 34962, True), NORMAL=s.acc(b['nrm'].astype('float32'), 'VEC3', 34962), TEXCOORD_0=s.acc(b['uv'].astype('float32'), 'VEC2', 34962))
        n = len(b['pos']); i = s.acc(b['tri'].astype('uint16' if n < 65535 else 'uint32').reshape(-1), 'SCALAR', 34963); r = dict(attributes=A, indices=i, material=mat)
        if extras: r['extras'] = extras
        return r
    def mesh(s, name, prims): s.j['meshes'].append(dict(name=name, primitives=prims)); return len(s.j['meshes']) - 1
    def node(s, **k): s.j['nodes'].append(k); return len(s.j['nodes']) - 1
    def save(s, path):
        s.j['buffers'] = [dict(byteLength=len(s.b))]
        for k in ('textures', 'images', 'samplers', 'materials'):
            if not s.j[k]: del s.j[k]
        js = json.dumps(s.j, ensure_ascii=False, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); b = bytes(s.b) + b'\0' * (-len(s.b) % 4)
        open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(b)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(b), 0x004E4942) + b)

def submesh(b, sel):
    """삼각형 일부만 뽑아 새 버퍼로"""
    t = b['tri'][sel]; u, inv = np.unique(t.reshape(-1), return_inverse=True)
    return dict(pos=b['pos'][u], nrm=b['nrm'][u], uv=b['uv'][u], tri=inv.reshape(-1, 3))

if DRY: import vdry; vdry.install()
if os.environ.get('LITE') == '1': import vlite; vlite.install()      # 블렌더 없이 진짜 모양까지
