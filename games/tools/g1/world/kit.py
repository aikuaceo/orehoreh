# 자주 쓰는 부품: 초가지붕, 기와지붕, 벽, 문, 나무
import numpy as np, mesh, mats
from mesh import *
from pix import SY, CY
def dy(px): return px / SY                                 # 화면 세로 px → 모형 깊이
RND = np.random.default_rng

def thatch_roof(a, b, H, z, mat='thatch', ridge=.62, p=1.75, droop=2.0, thick=9, n=64, wob=1.2, seed=0, cap=True, capm='straw'):
    """둥근 초가지붕. a,b = 처마 반너비·반깊이, z = 처마 밑 높이"""
    r = a - b * ridge; t = np.linspace(0, 2 * np.pi, n + 1); e = 2.7; cx, sy = np.cos(t), np.sin(t)
    ex = a * np.sign(cx) * np.abs(cx) ** (2 / e); ey = b * np.sign(sy) * np.abs(sy) ** (2 / e); rx = np.clip(ex, -r, r) * .98; arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ex), np.diff(ey)))])
    ds = np.array([0, .12, .25, .38, .5, .62, .74, .85, .94, 1.0]); V = []; UV = []; k = len(ds); L = np.hypot(b, H)
    w = mesh.noise3(np.stack([ex, ey, np.zeros(n + 1)], 1), .045, seed) * wob
    for d in ds:
        V.append(np.stack([rx + (ex - rx) * d, ey * d, z + thick + H * (1 - d ** p) - droop * d ** 6 + w * d], 1)); UV.append(np.stack([arc, np.full(n + 1, d * L)], 1))
    V.append(np.stack([rx + (ex - rx) * .965, ey * .965, np.full(n + 1, z - 0.0) + w], 1)); UV.append(np.stack([arc, np.full(n + 1, L + thick)], 1))         # 처마 단면
    F = []; m = n + 1
    for j in range(k):
        for i in range(n): q = j * m + i; F += [[q, q + 1, q + m + 1], [q, q + m + 1, q + m]]
    roof = Mesh(np.vstack(V), F, mat, None, True, np.vstack(UV))
    under = Mesh(np.vstack([V[-1], [[0, 0, z + 2]]]), [[i, i + 1, m] for i in range(n)], 'thatch_c', None, False)
    out = [roof, under]
    if cap:                                                # 용마름: 마루를 덮은 엮은 짚
        x = np.linspace(-r - 5, r + 5, 9); path = [(q, 0, z + thick + H - 1.2 + (abs(q) / (r + 5)) ** 4 * -3.0) for q in x]; c = tube(path, [4.2] * 9, n=8, mat='yong', smooth=True); c.V[:, 1] *= 1.55; out.append(c)
    return join(out)
mats.mat('yong', '#6b4a1f #977031 #bf9950 #dcb970 #f1dc98', lambda u, v, P, N: np.where((np.floor(P[:, 0] + np.abs(P[:, 1]) * .8) % 5) == 0, -1.05, 0), out=.2)

def tile_roof(a, b, H, z, r=None, hs=.52, lift=7, eave=4, mat='tile', gable='plaster', ridge=True, curve=1.4):
    """팔작지붕: 앞뒤 곡면 + 옆 낮은 지붕 + 합각벽 + 추녀 들림"""
    r = a - b * .62 if r is None else r; up = lambda x, y: lift * (np.abs(x) / a) ** 5 * (np.abs(y) / b) ** 3 + 2.0 * (np.abs(x) / a) ** 4
    zf = lambda y: H * (1 - np.abs(y) / b) ** curve; zs = lambda x: hs * H * np.clip((a - np.abs(x)) / (a - r), 0, 1) ** 1.15; ms = []
    for s in (1, -1):                                      # 앞뒤
        def f(u, v, s=s):
            y = v * b; zz = zf(y); xe = np.where(zz >= hs * H, r + 3, a - (a - r) * np.clip(zz / (hs * H), 0, 1) ** (1 / 1.15)); x = (u * 2 - 1) * xe; return x, s * y, z + zz + up(x, y)
        ms.append(surf(f, 36, 14, mat, uv=lambda u, v: ((u * 2 - 1) * np.where(zf(v * b) >= hs * H, r + 3, a - (a - r) * np.clip(zf(v * b) / (hs * H), 0, 1) ** (1 / 1.15)) + 300, v * np.hypot(b, H) + 100)))
    ylim = lambda zz: b * (1 - np.clip(zz / H, 0, 1) ** (1 / curve))
    for s in (1, -1):                                      # 옆
        def g(u, v, s=s): x = r + (a - r) * v; zz = zs(x); y = (u * 2 - 1) * ylim(zz); return s * x, y, z + zz + up(x, y)
        ms.append(surf(g, 20, 8, mat, uv=lambda u, v: ((u * 2 - 1) * ylim(zs(r + (a - r) * v)) + 300, v * (a - r) * 1.2 + 100)))
        yy = ylim(hs * H); ms.append(tri((s * r, -yy, z + hs * H), (s * r, yy, z + hs * H), (s * r, 0, z + H), gable))
        for q in (1, -1):                                  # 추녀마루
            pts = [(s * (r + (a - r) * t), q * ylim(zs(r + (a - r) * t)), z + zs(r + (a - r) * t) + up(np.array(r + (a - r) * t), np.array(ylim(zs(r + (a - r) * t)))) + 1.2) for t in np.linspace(0, .97, 6)]
            ms.append(tube(pts, 1.9, 6, 'ridge_t')); pts = [(s * (r + 1.5), q * ylim(h) * 1.0, z + h + 1.2) for h in np.linspace(hs * H, H, 5)]; ms.append(tube(pts, 1.7, 6, 'ridge_t'))
    if ridge:
        x = np.linspace(-r - 4, r + 4, 11); hh = 5.5
        ms += [beam((p, 0, z + H + 1.8 + 3.2 * (abs(p) / r) ** 4), (q, 0, z + H + 1.8 + 3.2 * (abs(q) / r) ** 4), 5, hh, 'ridge_t', grp=77001) for p, q in zip(x[:-1], x[1:])]
    for s in (1, -1):                                      # 처마 두께
        x = np.linspace(-a, a, 17); ms.append(tube([(p, s * b, z + up(np.array(p), np.array(b)) - 1.2) for p in x], 1.8, 6, 'eave_t')); y = np.linspace(-b, b, 9); ms.append(tube([(s * a, p, z + up(np.array(a), np.array(p)) - 1.2) for p in y], 1.8, 6, 'eave_t'))
    ms.append(quad((-a, -b, z - 2), (a, -b, z - 2), (a, b, z - 2), (-a, b, z - 2), 'wood_p')); return join(ms)
mats.mat('ridge_t', '#2a2c34 #454953 #6a7079 #9a9f9f #c9cac0', None); mats.mat('eave_t', '#25262d #3d4048 #5f656c #8b9193 #b5b8b2', lambda u, v, P, N: np.where(np.floor(P[:, 0] + P[:, 1]) % 6 < 2, -.9, .2))

def wall_front(x0, x1, y, z0, z1, parts, post='wood_p', wall='mudwall', postw=4):
    """남쪽 벽: parts = [(너비, 종류)…] 종류 'wall','door','door2','win','plank','open','winj'"""
    ms = []; tot = sum(p[0] for p in parts); x = x0; k = (x1 - x0) / tot; h = z1 - z0
    for w, kind in parts:
        w *= k; c = x + w / 2; ms.append(quad((x, y, z0), (x + w, y, z0), (x + w, y, z1), (x, y, z1), {'open': 'black', 'plank': 'wood'}.get(kind, wall), grp=88000 + int(abs(y)) % 900, ln=0))
        if kind in ('door', 'door2'):
            n = 2 if kind == 'door2' else 1; dw = min(w * .8, 15 * n + 2); dh = h * .72; ms.append(box(dw + 3, 1.6, dh + 2, (c, y + .8, z0 + 1), post))
            for i in range(n): ms.append(box(dw / n - 1.2, 1.2, dh - 1, (c + (i - (n - 1) / 2) * dw / n, y + 1.8, z0 + 2), 'paper'))
        elif kind == 'win': ms.append(box(w * .5 + 2, 1.6, h * .34 + 2, (c, y + .8, z0 + h * .42), post)); ms.append(box(w * .5, 1.2, h * .34, (c, y + 1.8, z0 + h * .42 + 1), 'paper'))
        elif kind == 'winj': ms.append(box(w * .78 + 2, 1.6, h * .5 + 2, (c, y + .8, z0 + h * .3), post)); ms.append(box(w * .78, 1.2, h * .5, (c, y + 1.8, z0 + h * .3 + 1), 'glass'))
        ms.append(box(postw, 3, h, (x, y + .6, z0), post)); x += w
    ms.append(box(postw, 3, h, (x1, y + .6, z0), post)); return join(ms)

def leaves(blobs, n, size, mat, seed=0, jit=.22, mats2=None, shell=(.82, 1.04), needle=0):
    """잎 뭉치: 타원체 겉면에 작은 잎 조각을 흩고, 음영은 큰 덩어리의 법선을 따른다. 덩어리 = (x,y,z,rx,rz[,ry])  needle>0: 바깥으로 뻗는 가는 잎"""
    R = RND(seed); V = []; F = []; NN = []; mt = []; tot = sum((b[3] * b[4]) for b in blobs); k = 0
    for b in blobs:
        cx, cy, cz, rx, rz = b[:5]; ry = b[5] if len(b) > 5 else rx; rr3 = np.array([rx, ry, rz])
        m = max(4, int(n * rx * rz / tot)); d = R.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = np.where(d[:, 2] < -.35, -d[:, 2], d[:, 2])
        c = np.array([cx, cy, cz]) + d * rr3 * R.uniform(*shell, (m, 1)); nn = d / rr3; nn /= np.linalg.norm(nn, axis=1, keepdims=True); nn = nn + R.normal(size=(m, 3)) * jit; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        for i in range(m):
            if needle:                                     # 솔잎: 덩어리 바깥 + 위쪽으로 뾰족
                o = d[i] * np.array([1.25, .8, .55]) + R.normal(size=3) * .3 + (0, 0, .28); o /= np.linalg.norm(o); w = np.cross(o, [0, .643, .766]); w /= max(np.linalg.norm(w), 1e-6); s = size * R.uniform(.75, 1.3); P = np.array([c[i] - w * needle, c[i] + w * needle, c[i] + o * s]); V.append(P); NN.append(np.tile(nn[i], (3, 1))); F.append([k, k + 1, k + 2]); mt.append(mid(mat if mats2 is None or R.random() > mats2[1] else mats2[0])); k += 3; continue
            u = np.cross(nn[i], [0, 0, 1.]); u = u / max(np.linalg.norm(u), 1e-6); w = np.cross(nn[i], u); a = R.random() * 6.28; s = size * R.uniform(.7, 1.25); q = R.integers(4, 6); an = a + np.arange(q) / q * 6.283; rr = s * R.uniform(.7, 1.1, q)
            P = c[i] + (np.cos(an) * rr)[:, None] * u + (np.sin(an) * rr * .8)[:, None] * w; V.append(P); NN.append(np.tile(nn[i], (q, 1))); F += [[k, k + j, k + j + 1] for j in range(1, q - 1)]; mt += [mid(mat if mats2 is None or R.random() > mats2[1] else mats2[0])] * (q - 2); k += q
    m = Mesh(np.vstack(V), F, mat, None, True, None, 1); m.mat = np.array(mt); m.N0 = np.vstack(NN); m.grp[:] = newgrp(); return m
def blobcore(blobs, mat, k=.86):
    return join([ball(b[3] * k, (b[5] if len(b) > 5 else b[3]) * k, b[4] * k, (b[0], b[1], b[2]), 14, mat, grp=99001) for b in blobs])
def upper(m, k=.45, below=None):
    """법선이 위를 보는 조각만 남긴다(눈 얹기)"""
    f = (m.N0[:, 2] > k)[m.F].all(1); m = m.copy(); m.F = m.F[f]; m.mat, m.grp, m.sm, m.ln = m.mat[f], m.grp[f], m.sm[f], m.ln[f]; return m
def branch(p, d, L, r, R, mat, depth=3, up=.25, spread=.62, out=None, flat=.7):
    """가지가 갈라지는 겨울나무"""
    out = [] if out is None else out; p = np.array(p, float); d = np.array(d, float); d /= np.linalg.norm(d); m = p + d * L * .5 + R.normal(size=3) * L * .06; d2 = d + np.array([0, 0, up * .4]) + R.normal(size=3) * .1; d2 /= np.linalg.norm(d2); q = m + d2 * L * .5
    out.append(tube([p, m, q], [r, r * .84, r * .66], 6 if r > 1.6 else 5, mat))
    if depth > 0:
        n = 2 if R.random() < .55 or depth == 1 else 3
        for i in range(n):
            a = R.uniform(0, 6.28) if n > 2 else (i * np.pi + R.uniform(-.5, .5)); sd = np.cross(d2, [0, 0, 1.]) if abs(d2[2]) < .97 else np.array([1., 0, 0]); sd /= np.linalg.norm(sd); ud = np.cross(sd, d2); e = d2 + (sd * np.cos(a) + ud * np.sin(a) * flat) * spread * R.uniform(.7, 1.25) + np.array([0, 0, up * .6]); s = q if i < 2 else m
            branch(s, e, L * R.uniform(.62, .84), r * .64, R, mat, depth - 1, up, spread, out, flat)
    return out

# ── 작은 글씨: 갈무리 BDF(OFL)에서 글자 무늬를 읽어 그림 위에 찍는다 ──
import os
_BDF = {}
def bdf(size):
    if size in _BDF: return _BDF[size]
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..', 'fonts/package/dist', f'Galmuri{size}.bdf'); g = {}; code = None
    for l in open(p, encoding='utf8', errors='ignore'):
        if l.startswith('ENCODING'): code = int(l.split()[1])
        elif l.startswith('BBX'): bb = [int(q) for q in l.split()[1:]]
        elif l.startswith('DWIDTH'): dw = int(l.split()[1])
        elif l.startswith('BITMAP'): rows = []; on = True; continue
        elif l.startswith('ENDCHAR'): g[code] = (bb, dw, rows); on = False
        elif 'on' in dir() and on: rows.append(l.strip())
    _BDF[size] = g; return g
def text(s, size=11, vert=False, bold=0, gap=1):
    """글자 → ['..#..', …] 무늬"""
    g = bdf(size); cs = []
    for ch in s:
        (w, h, ox, oy), dw, rows = g[ord(ch)]; M = np.zeros((size + 2, max(dw, w)), int); base = size - 1
        for j, r in enumerate(rows):
            b = bin(int(r, 16))[2:].zfill(len(r) * 4)
            for i in range(w):
                y = base - oy - h + 1 + j
                if b[i] == '1' and 0 <= y < M.shape[0]: M[y, min(ox + i, M.shape[1] - 1)] = 1
        ys, xs = np.nonzero(M); M = M[ys.min():ys.max() + 1, xs.min():xs.max() + 1] if len(ys) else M; cs.append(M)
    if vert: W = max(c.shape[1] for c in cs); cs = [np.pad(c, ((0, gap), ((W - c.shape[1]) // 2, W - c.shape[1] - (W - c.shape[1]) // 2))) for c in cs]; A = np.vstack(cs)[:-gap]
    else: H = max(c.shape[0] for c in cs); cs = [np.pad(c, (((H - c.shape[0]) // 2, H - c.shape[0] - (H - c.shape[0]) // 2), (0, gap))) for c in cs]; A = np.hstack(cs)[:, :-gap]
    if bold: B = np.pad(A, ((0, 0), (0, 1))); B[:, 1:] |= A; A = B
    return [''.join('#' if v else '.' for v in r) for r in A]
def stamp(at, s, col, size=11, vert=False): return (at, text(s, size, vert), {'#': col})

# ── 폐허·잔해 ──
def jag(x0, x1, y, z0, hs, mat, th=6, top=None, axis='y'):
    """윗선이 들쭉날쭉한 벽. axis 'y': x 방향으로 길고 두께가 y, axis 'x': y 방향으로 길고 두께가 x"""
    n = len(hs); xs = np.linspace(x0, x1, n); P = [(x0, z0)] + [(x1, z0)] + [(x, z0 + h) for x, h in zip(xs[::-1], hs[::-1])]; return extrude(P, y - th / 2, y + th / 2, axis, mat, None)
def chunks(R, n, box_, mats_, s=(2.5, 5), z=0, flat=.8):
    x0, x1, y0, y1 = box_; ms = []
    for i in range(n):
        q = R.uniform(*s); x, y = R.uniform(x0, x1), R.uniform(y0, y1); m = mats_[R.integers(len(mats_))]
        ms.append(box(q * R.uniform(.9, 1.7), q * R.uniform(.8, 1.3), q * flat, (0, 0, 0), m).rot(R.uniform(-22, 22), 'x').rot(R.uniform(-22, 22), 'y').rot(R.uniform(0, 180)).move(x, y, z + .2))
    return join(ms)
def heap(R, rx, ry, h, at, mat, n=16, seed=1, wob=2.2):
    m = ball(rx, ry, h, (0, 0, 0), n, mat, half=True); m = m.warp(lambda V: V + mesh.noise3(V, .13, seed)[:, None] * [wob, wob, wob] * (V[:, 2:3] > .5)); return m.move(*at)
def sticks(R, n, box_, mat, L=(18, 34), r=2.2, z=(1, 9)):
    x0, x1, y0, y1 = box_; ms = []
    for i in range(n): a = R.uniform(0, 6.28); l = R.uniform(*L) / 2; x, y = R.uniform(x0, x1), R.uniform(y0, y1); dz = R.uniform(-6, 6); c = R.uniform(*z); ms.append(beam((x - np.cos(a) * l, y - np.sin(a) * l, max(1, c - dz)), (x + np.cos(a) * l, y + np.sin(a) * l, max(1, c + dz)), r * 1.5, r * 1.5, mat))
    return join(ms)
def gable_roof(a, b, H, z, mat, over=3, end='plaster', th=2.5, ax='x', inset=8):
    """맞배지붕. ax 'x': 마루가 가로, 'y': 마루가 세로(앞에 박공이 보인다)"""
    ms = []
    for s in (1, -1): ms.append(quad((-a, s * b, z), (a, s * b, z), (a, 0, z + H), (-a, 0, z + H), mat, [[0, np.hypot(b, H)], [2 * a, np.hypot(b, H)], [2 * a, 0], [0, 0]]).line(1)); ms.append(quad((-a, s * b, z - th), (a, s * b, z - th), (a, s * b, z), (-a, s * b, z), 'wood_p'))
    for s in (1, -1): x = s * (a - inset); ms.append(tri((x, -b + 2, z), (x, b - 2, z), (x, 0, z + H - 2), end)); ms.append(beam((s * a, b, z - 1), (s * a, 0, z + H - 1), 3, 4, 'wood_p')); ms.append(beam((s * a, -b, z - 1), (s * a, 0, z + H - 1), 3, 4, 'wood_p'))
    m = join(ms); return m.rot(90) if ax == 'y' else m
def hip_roof(a, b, H, z, mat, r=None, ridge='ridge_t'):
    r = a - b * .8 if r is None else r; ms = []; L = np.hypot(b, H)
    for s in (1, -1): ms.append(quad((-a, s * b, z), (a, s * b, z), (r, 0, z + H), (-r, 0, z + H), mat, [[-a, L], [a, L], [r, 0], [-r, 0]])); m = tri((s * a, -b, z), (s * a, b, z), (s * r, 0, z + H), mat); m.UV = np.array([[-b, np.hypot(a - r, H)], [b, np.hypot(a - r, H)], [0, 0]]) + 200.; ms.append(m)
    for s in (1, -1):
        for q in (1, -1): ms.append(tube([(s * a, q * b, z + .5), (s * r, 0, z + H + .5)], 1.6, 6, ridge))
    ms.append(tube([(-r - 1, 0, z + H + .8), (r + 1, 0, z + H + .8)], 2.0, 6, ridge)); ms.append(quad((-a, -b, z - .1), (a, -b, z - .1), (a, b, z - .1), (-a, b, z - .1), 'wood_p')); return join(ms)
DIRS = {'h': 0, 'd1': 1, 'v': 2, 'd2': 3}                   # 가로, ↘, 세로, ↙
def dirv(k, step):
    """화면에서 step px 만큼 나아가는 모형 벡터"""
    a = np.radians([0, 45, 90, 135][DIRS[k]]); return np.array([np.cos(a) * step, np.sin(a) * step / SY, 0.])
def along(k, step, extra=0):
    v = dirv(k, step); L = np.linalg.norm(v); u = v / L; return -u * (L + extra) / 2, u * (L + extra) / 2, L + extra, np.degrees(np.arctan2(u[1], u[0]))
