# 진지·군용 물건
import numpy as np, mats, pix
from mesh import *
from kit import *
from reg import prop, add
from props_build import jar
mats.mat('wirem', '#2b2d31 #43474b #676c6f #9a9f9d #d5d8d0', None, keep=1, orphan=0, edge=0, noout=1)
mats.mat('sandy', '#6b5838 #8d774e #b39a69 #d0b987 #e8d6ab', None, orphan=0); mats.mat('gamani', '#6a4e27 #8d6c39 #b18d50 #cfae6f #e8cf9a', lambda u, v, P, N: np.where((np.floor(P[:, 0] * .9) % 3 == 0) ^ (np.floor(P[:, 2]) % 3 == 0), -.6, 0))
mats.mat('net', '#2c3a28 #435438 #5f7048 #82905c #a9b27c', mats.t_net); mats.mat('sign_y', '#8a6418 #b98a24 #dfb23b #f3cf63 #fdea9e', None); mats.mat('shell_', '#5a3b14 #875d1f #b98832 #dcb14f #f6dc8a', None); mats.mat('steel_r', '#3d2a26 #5a413a #785a50 #987a6b #bba091', mats.t_rust)

def bag(x, y, z, a=0, l=15, w=10.5, h=7.2, mat='bag', R=None):
    """배부른 마대"""
    j = (R.uniform(-1, 1, 5) if R is not None else np.zeros(5)); n = 12; m = ball(1, 1, 1, n=n, mat=mat); V = m.V; e = .62
    V = np.sign(V) * np.abs(V) ** e; V = V / np.maximum(np.abs(V).max(0), 1e-6); V = V * np.array([(l + j[0]) / 2, w / 2, (h + j[1] * .5) / 2]); V[:, 2] += h / 2 - (np.abs(V[:, 0]) / l * 2) ** 2 * .5; m.V = V; m.P0 = V.copy(); m.UV = np.stack([V[:, 0] * 1.0, V[:, 2] + V[:, 1] * .7], 1); return m.rot(a + j[2] * 5).move(x + j[3] * .5, y + j[4] * .5, z).line(2)
def bagwall(L, layers=3, R=None, w=10.5, mat='bag', bl=14, rows=1):
    """길이 L 의 마대 줄(x 방향)"""
    ms = []; n = max(1, round(L / bl)); s = L / n
    for k in range(layers):
        off = (k % 2) * s / 2; cnt = n if k % 2 == 0 else n
        for i in range(cnt + (0 if k % 2 == 0 else 0)): ms.append(bag(-L / 2 + s / 2 + i * s + off - (s / 2 if k % 2 else 0) + (s * .25 if k % 2 else -s * .0), R.uniform(-.7, .7), k * 6.1, 0, s + 1.4, w - k * .5, 7.2, mat, R))
    return join(ms)
def sandbag(k, broken=0, snow=0, step=28, layers=3):
    p, q, L, a = along(k, step, 1.5); R = RND(17 + DIRS[k])
    if broken: return join([heap(R, L * .42, 9, 4, (0, 0, 0), 'sandy', 14, 5)] + [bag(R.uniform(-L * .45, L * .45), R.uniform(-9, 10), R.uniform(0, 2.5), R.uniform(0, 180), 14, 9.6, 5.2, 'bag', R) for i in range(6)]).rot(a), dict(burn=.2, snow=.6 if snow else 0)
    # 층마다 반 칸씩 어긋나게, 양 끝은 이웃과 이어지도록 걸친다
    n = 2; s = L / n; ms = []
    for j in range(layers):
        xs = [-s / 2, s / 2] if j % 2 == 0 else [-s, 0, s]
        for x in xs: l = s + 1.2 if not (j % 2 and abs(x) > 1) else s * .62; ms.append(bag(x if l > s * .8 else np.sign(x) * (L / 2 - l / 2 + 1), R.uniform(-.6, .6), j * 6.0, 0, l, 11.2 - j * .5, 7.2, 'bag', R))
    return join(ms).rot(a), dict(snow=.8 if snow else 0)
for k in DIRS:
    ft = {'h': (30, 12), 'v': (12, 30)}.get(k, 12)
    add(f'sandbag_{k}', lambda k=k: sandbag(k), foot=ft, h=15, hp=330, broken=f'sandbag_broken_{k}'); add(f'sandbag_{k}_snow', lambda k=k: sandbag(k, 0, 1), foot=ft, h=15, hp=330, broken=f'sandbag_broken_{k}'); add(f'sandbag_broken_{k}', lambda k=k: sandbag(k, 1), foot=ft, h=5, hp=0)
def nest(open_, layers=3, r=27):
    R = RND(3); ms = []; a0 = dict(s=90, n=270, e=0, w=180)[open_]
    for j in range(layers):
        n = 11
        for i in range(n):
            a = np.radians(a0 + 52 + (i + (j % 2) * .5) * (256 / n)); 
            if j % 2 and i == n - 1: continue
            ms.append(bag(np.cos(a) * r, np.sin(a) * r * 1.06, j * 6, np.degrees(a) + 90, 15.4, 11 - j * .4, 7.2, 'bag', R))
    return join(ms)
for o in 'nsew': add('sandbag_nest_' + o, lambda o=o: nest(o), foot=(62, 50), h=15, hp=600, broken='sandbag_nest_broken')
add('sandbag_nest_broken', lambda: (join([heap(RND(2), 22, 18, 4, (0, 0, 0), 'sandy', 16, 4)] + [bag(np.cos(a) * r, np.sin(a) * r, z, a * 57, 14, 10, 5.4, 'bag', RND(i)) for i, (a, r, z) in enumerate([(0.3, 24, 0), (.9, 22, 0), (1.7, 26, 0), (2.4, 20, 0), (3.2, 25, 0), (3.9, 23, 2), (4.6, 26, 0), (5.5, 21, 0), (1.2, 12, 3), (4.2, 10, 3)])]), dict(burn=.2)), foot=(56, 44), h=6, hp=0)
def stack(R=None): R = RND(9); return join([bag(x, y, 0, a, 15, 10.5, 7, 'bag', R) for x, y, a in ((-9, -6, 0), (7, -6, 4), (-10, 6, 3), (6, 7, -3))] + [bag(x, y, 6.2, a, 15, 10.5, 7, 'bag', R) for x, y, a in ((-3, -5, 90), (6, 0, 88), (-9, 2, 95))] + [bag(0, 0, 12.2, 10, 15, 10.5, 7, 'bag', R)])
add('sandbag_stack', stack, foot=(32, 26), h=16, hp=260, broken='sandbag_broken_h')

def coil(L, r=6.8, n=4, seed=1, z=7, y=0, ang=0):
    """둥근 철조망: 고리가 보는 쪽으로 비스듬히 누워 겹친 동그라미로 보인다. ang = 담이 놓인 방향(도)"""
    t = np.linspace(0, 1, n * 14 + 1); R = RND(seed); a = np.radians(ang); P = []
    for q in t: f = q * n * 6.283; w = np.sin(f) * r * .95; c = np.cos(f) * r * .82; P.append((-L / 2 + L * q + c * np.cos(a) , y - c * np.sin(a) * (1 if ang else 0), z + w))
    ms = [tube(P, .55, 4, 'wirem', smooth=True, caps=False)]
    for i in range(2, len(P) - 1, 4): x, y_, z_ = P[i]; ms += [box(1.5, 1.5, 1.5, (x, y_, z_ - .7), 'wireb')]
    return join(ms)
mats.mat('wireb', '#3b3e43 #5a5f63 #8b908f #c4c8c2 #f0f1ea', None, keep=1, orphan=0, edge=0, noout=1)
def wire(k, broken=0, snow=0):
    p, q, L, a = along(k, 30, 1); R = RND(4)
    if broken: ms = [coil(L * .3, 5.8, 1, 5, 6, 0, a).move(-L * .32, 0, 0), coil(L * .22, 5, 1, 7, 5, 0, a).move(L * .36, 3, 0), beam((-L * .4, -5, 0), (-L * .3, 7, 13), 2.2, 2.2, 'wood_p'), beam((4, 6, 1), (15, 10, 2), 2.2, 2.2, 'wood_p'), tube([(-4, 2, 1), (4, -3, 2), (10, 3, 1)], .5, 4, 'wirem')]
    else: ms = [coil(L - 6, 7.6, 3, 2, 8.4, 2, a), beam((-L * .5 + 2, -5, 0), (-L * .5 + 4, 5, 17), 2.4, 2.4, 'wood_p'), beam((-L * .5 + 4, 5, 0), (-L * .5 + 2, -5, 17), 2.4, 2.4, 'wood_p'), tube([(-L / 2 + 3, 0, 12), (0, 0, 10.4), (L / 2 + 3, 0, 12)], .5, 4, 'wirem'), tube([(-L / 2 + 3, 2, 5), (L / 2 + 3, 2, 5)], .5, 4, 'wirem')]
    return join(ms).rot(a), dict(thr=99, snow=.6 if snow else 0, ao=.6)
for k in DIRS:
    ft = {'h': (32, 14), 'v': (14, 32)}.get(k, 13); add(f'wire_{k}', lambda k=k: wire(k), foot=ft, h=11, hp=110, broken=f'wire_broken_{k}'); add(f'wire_{k}_snow', lambda k=k: wire(k, 0, 1), foot=ft, h=11, hp=110, broken=f'wire_broken_{k}'); add(f'wire_broken_{k}', lambda k=k: wire(k, 1), foot=ft, h=4, hp=0)
def barricade(k, broken=0, snow=0):                        # 거리 바리케이드: 가마니와 각목
    p, q, L, a = along(k, 46, 2); R = RND(21)
    if broken: ms = [heap(R, L * .3, 9, 5, (-4, 0, 0), 'sandy', 14, 3)] + [bag(R.uniform(-L * .4, L * .4), R.uniform(-10, 11), 0, R.uniform(0, 180), 18, 12, 6, 'gamani', R) for _ in range(5)] + [sticks(R, 8, (-L * .4, L * .4, -8, 10), 'wood_p', (18, 34), 1.8, (3, 8))]
    else:
        ms = []; n = 3; s = L / n
        for j in range(3):
            for i in range(n + (j % 2)): x = -L / 2 + s / 2 + i * s - (j % 2) * s / 2; l = s + 1 if not (j % 2 and i in (0, n)) else s * .6; ms.append(bag(np.clip(x, -L / 2 + l / 2 - .5, L / 2 - l / 2 + .5), R.uniform(-1, 1), j * 7.6, 0, l, 14 - j, 9, 'gamani', R))
        ms += [beam((-L * .42, 11, 0), (-L * .2, -4, 34), 3.4, 3.4, 'wood_p'), beam((-L * .12, 11, 0), (-L * .34, -4, 34), 3.4, 3.4, 'wood_p'), beam((L * .14, 11, 0), (L * .36, -4, 34), 3.4, 3.4, 'wood_p'), beam((L * .42, 11, 0), (L * .2, -4, 34), 3.4, 3.4, 'wood_p'), beam((-L * .48, 1.5, 26), (L * .48, 1.5, 27.5), 4.6, 4.6, 'bark'), coil(L * .84, 5.4, 5, 3, 33, -1, a)]
    return join(ms).rot(a), dict(snow=.8 if snow else 0)
for k in DIRS:
    ft = {'h': (48, 18), 'v': (18, 48)}.get(k, 20); add(f'barricade_{k}', lambda k=k: barricade(k), foot=ft, h=22, hp=420, broken=f'barricade_broken_{k}'); add(f'barricade_{k}_snow', lambda k=k: barricade(k, 0, 1), foot=ft, h=22, hp=420, broken=f'barricade_broken_{k}'); add(f'barricade_broken_{k}', lambda k=k: barricade(k, 1), foot=ft, h=8, hp=0)

# ── 벙커·개인호 ──
def bunker(broken=0, snow=0):
    R = RND(6); w, d = 74, dy(52); ms = []
    if broken:
        ms = [heap(R, w * .5, d * .46, 12, (0, 0, 0), 'soil', 18, 6), sticks(R, 9, (-26, 26, -18, 20), 'bark', (24, 46), 3, (8, 16)), chunks(R, 18, (-36, 36, -24, 34), ['rubble', 'soil', 'char'], (3, 5))] + [bag(R.uniform(-34, 34), R.uniform(-8, 32), R.uniform(0, 6), R.uniform(0, 180), 15, 10.5, 6, 'bag', R) for _ in range(9)]; return join(ms), dict(burn=.36)
    ms.append(box(w - 6, d - 4, 27, (0, -1, 0), 'soil_d')); f = d / 2; ms += [box(50, 2.4, 11, (0, f - 2.6, 13), 'black'), box(54, 5, 3, (0, f - 1, 24.4), 'wood_p'), box(3.4, 3, 11.4, (0, f - 1.4, 13), 'wood_p')]
    for j, z in enumerate((0, 6.2)):
        for i in range(5 + j): x = (i - (4 + j) / 2) * 14.6; ms.append(bag(x, f + 3.4 - j, z, 0, 15.6, 11, 7.4, 'bag', R))
    for z in (12.4, 18.6): ms += [bag(s * 31, f + 1.6, z, 0, 14, 11, 7.4, 'bag', R) for s in (1, -1)]
    for z in (0, 6.2, 12.4, 18.6): ms += [bag(s * (w / 2 - 1), -d / 2 + 8 + i * 15, z, 90, 15.6, 11, 7.4, 'bag', R) for s in (1, -1) for i in range(4)]
    for i in range(8): y = -d / 2 + 1 + i * (d - 1) / 8; ms.append(cyl(3.9, w + 12, (-w / 2 - 6, y + 2, 30), 'x', 9, mat='bark', cap='cut'))
    ms.append(heap(R, w * .5, d * .43, 11, (0, -6, 32), 'soil', 20, 2, 2.4)); ms += [bag(x, d / 2 - 7, 33.5, R.uniform(-8, 8), 15, 10.5, 7, 'bag', R) for x in (-30, -15, 0, 15, 30)]; ms.append(leaves([(-18, -14, 41, 7, 3.4), (12, -20, 41, 8, 3.6), (24, -4, 38, 6, 3)], 60, 3.4, 'leaf', 4) if not snow else None); return join(ms), dict(snow=.85 if snow else 0)
add('bunker', lambda: bunker(), foot=(76, 54), h=30, hp=1500, broken='bunker_broken'); add('bunker_snow', lambda: bunker(0, 1), foot=(76, 54), h=30, hp=1500, broken='bunker_broken'); add('bunker_broken', lambda: bunker(1), foot=(72, 50), h=14, hp=0)
def foxhole(r=15, snow=0):
    n = 30; t = np.linspace(0, 6.283, n + 1); R = RND(3); w = 1 + .1 * np.sin(t * 3 + 1) + .06 * np.sin(t * 5); V = []; ds = [(.66, -9), (.7, -2), (.78, 1.5), (.98, 4.8), (1.18, 3.4), (1.42, 0)]
    for q, z in ds: V.append(np.stack([np.cos(t) * r * q * w, np.sin(t) * r * q * w * 1.05, np.full(n + 1, float(z)) + (R.uniform(-.7, .7, n + 1) if 0 < z < 5 else 0)], 1))
    F = []; m = n + 1
    for j in range(len(ds) - 1):
        for i in range(n): q = j * m + i; F += [[q, q + 1, q + m + 1], [q, q + m + 1, q + m]]
    a = Mesh(np.vstack(V), F, 'soil', None, True); a.mat[:n * 2] = mid('soil_d'); fl = Mesh(np.vstack([V[0], [[0, 0, -9]]]), [[i, i + 1, m] for i in range(n)], 'black'); return join([a, fl]), dict(snow=.55 if snow else 0, outline=False, ground=False)
add('foxhole', lambda: foxhole(), foot=15, h=4, flat=True); add('foxhole_snow', lambda: foxhole(15, 1), foot=15, h=4, flat=True); add('mortar_pit', lambda: (lambda q: (q[0] + nest('s', 2, 24), dict(outline=True)))(foxhole(17)), foot=(58, 48), h=9, hp=400, broken='sandbag_nest_broken')

# ── 천막 ──
def tent(broken=0, snow=0, med=0):
    if broken: R = RND(4); return join([surf(lambda u, v: ((u - .5) * 62, (v - .5) * 52, 3 + 4 * np.abs(np.sin(u * 9 + v * 4)) + 3 * np.sin(v * 11 + u * 3)), 20, 18, 'canvas_p'), beam((-24, -8, 3), (6, 10, 9), 2.4, 2.4, 'wood_p'), beam((4, -14, 4), (26, 12, 8), 2.4, 2.4, 'wood_p')]), dict(burn=.55)
    if med: return tent_med(snow)
    w, d, h, H = 52, dy(44), 16, 26; ms = []                # 앞에 드나드는 곳이 보이는 천막
    for s in (1, -1):
        f = lambda u, v, s=s: (s * (w / 2 + 5) * (1 - v) + s * .6 * v, -d / 2 + u * d, h + H * v - 2.6 * np.sin(np.pi * v) * (1 - .5 * np.abs(np.sin(u * np.pi * 3)))); ms.append(surf(f, 18, 8, 'canvas', uv=lambda u, v: (u * d + 11, v * 34)))
        ms.append(quad((s * (w / 2 + 3), -d / 2, 1), (s * (w / 2 + 3), d / 2, 1), (s * (w / 2 + 2), d / 2, h), (s * (w / 2 + 2), -d / 2, h), 'canvas_p'))
    y = d / 2; ms += [Mesh([(-w / 2 - 3, y, 0), (-8, y, 0), (-3, y, h + H - 8), (0, y, h + H), (-w / 2 - 3, y, h)], [[0, 1, 2], [0, 2, 4], [4, 2, 3]], 'canvas_p'), Mesh([(w / 2 + 3, y, 0), (8, y, 0), (3, y, h + H - 8), (0, y, h + H), (w / 2 + 3, y, h)], [[0, 1, 2], [0, 2, 4], [4, 2, 3]], 'canvas_p'), tri((-9, y - .8, 0), (9, y - .8, 0), (0, y - .8, h + H - 4), 'black'), quad((-8, y + .5, 0), (-14, y + 3, 0), (-12, y + 2, 13), (-4.5, y + .8, 22), 'canvas_p'), quad((8, y + .5, 0), (14, y + 3, 0), (12, y + 2, 13), (4.5, y + .8, 22), 'canvas_p')]
    ms += [cyl(1.5, 6, (0, y, h + H - 1), n=6, mat='wood_p')] + [tube([(s * (w / 2 + 4), t, h - 1), (s * (w / 2 + 15), t, 0)], .55, 4, 'rope') for s in (1, -1) for t in (-d / 2 + 4, d / 2 - 2)] + [box(2, 2, 5, (s * (w / 2 + 15), t, 0), 'wood_p') for s in (1, -1) for t in (-d / 2 + 4, d / 2 - 2)] + [box(12, 9, 9, (-33, y + 2, 0), 'ammo')]
    return join(ms), dict(snow=.8 if snow else 0)
def tent_med(snow=0):                                      # 치료소: 흰 네모 안에 '의'
    w, d, h, H = 76, dy(48), 20, 24; ms = []
    for s in (1, -1):
        f = lambda u, v, s=s: ((u - .5) * (w + 4), s * ((d / 2 + 4) * (1 - v)), h + H * v - 2.2 * np.sin(np.pi * v) * (.6 + .4 * np.cos(u * np.pi * 6))); ms.append(surf(f, 24, 8, 'canvas', uv=lambda u, v: (u * w + 11, v * 34)))
    ms += [quad((-w / 2, d / 2, 0), (w / 2, d / 2, 0), (w / 2, d / 2, h), (-w / 2, d / 2, h), 'canvas'), box(17, 1.4, h - 1, (22, d / 2 + .5, 0), 'black'), quad((13, d / 2 + 1.6, 1), (17, d / 2 + 3, 1), (16, d / 2 + 2, h), (13, d / 2 + 1.4, h), 'canvas_p'), quad((31, d / 2 + 1.6, 1), (27, d / 2 + 3, 1), (28, d / 2 + 2, h), (31, d / 2 + 1.4, h), 'canvas_p')]
    n = np.array([0, H, d / 2 + 4]); n = n / np.linalg.norm(n); c = np.array([-14, (d / 2 + 4) * .5, h + H * .5 - 1.6]) + n * 1.6; u = np.array([1., 0, 0]); v = np.array([0, d / 2 + 4, -H]); v = v / np.linalg.norm(v); q = [c + u * a * 14 + v * b * 14 for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; ms.append(quad(*q, 'white').line(2)); ms += [cyl(1.4, 6, (s * (w / 2), 0, h + H - 1), n=6, mat='wood_p') for s in (1, -1)] + [tube([(s * w / 2, d / 2 + 3, h - 1), (s * (w / 2 + 9), d / 2 + 13, 0)], .55, 4, 'rope') for s in (1, -1)]
    ms += [box(26, 9, 3, (-24, d / 2 + 10, 5), 'canvas_t'), box(2, 9, 5, (-34, d / 2 + 10, 0), 'wood_p'), box(2, 9, 5, (-14, d / 2 + 10, 0), 'wood_p'), box(11, 8, 8, (42, d / 2 + 2, 0), 'cloth_w')]
    return join(ms), dict(snow=.6 if snow else 0, stamps=[((float(c[0]), float(c[1]), float(c[2]) + .5), text('의', 14, False, 1), {'#': '#2c4a34'})])
add('tent', lambda: tent(), foot=(62, 46), h=38, hp=130, broken='tent_broken'); add('tent_snow', lambda: tent(0, 1), foot=(62, 46), h=38, hp=130, broken='tent_broken'); add('tent_broken', lambda: tent(1), foot=(56, 40), h=6, hp=0); add('tent_med', lambda: tent(0, 0, 1), foot=(78, 50), h=40, hp=260, broken='tent_broken'); add('tent_med_snow', lambda: tent(0, 1, 1), foot=(78, 50), h=40, hp=260, broken='tent_broken')

# ── 드럼통·탄약·나무 상자 ──
def drum(x=0, y=0, mat='drab', z=0, r=8.6, h=27): return join([cyl(r, h, (x, y, z), n=18, mat=mat, cap=mat)] + [cyl(r + .9, 1.9, (x, y, z + q * h), n=18, mat=mat, caps=False) for q in (.02, .34, .64, .92)] + [cyl(1.5, 1, (x + 3.6, y + 2.4, z + h), n=8, mat='metal')])
add('drum', lambda: drum(mat='drum_r'), foot=8, h=20, hp=26, broken='drum_broken'); add('drum_g', lambda: drum(mat='drab'), foot=8, h=20, hp=26, broken='drum_broken'); add('drum_b', lambda: drum(mat='drum_b'), foot=8, h=20, hp=26, broken='drum_broken'); add('drum_snow', lambda: (drum(mat='drum_r'), dict(snow=.8)), foot=8, h=20, hp=26, broken='drum_broken')
def drum_lying(mat='drum_r'): return join([cyl(8.6, 27, (0, 0, 0), n=18, mat=mat, cap=mat)] + [cyl(9.5, 1.9, (0, 0, q * 27), n=18, mat=mat, caps=False) for q in (.02, .34, .64, .92)]).rot(90, 'y').rot(24).move(8, 0, 8.6)
add('drum_lying', drum_lying, foot=11, h=12, hp=26, broken='drum_broken')
def drum_broken(): R = RND(2); m = cyl(8.6, 15, n=18, mat='rust', caps=False); m = m.warp(lambda V: np.stack([V[:, 0] * (1 + (V[:, 2] > 5) * .25 * np.sin(np.arctan2(V[:, 1], V[:, 0]) * 3)), V[:, 1] * (1 + (V[:, 2] > 5) * .2 * np.cos(np.arctan2(V[:, 1], V[:, 0]) * 4)), V[:, 2] * (1 + .35 * np.sin(np.arctan2(V[:, 1], V[:, 0]) * 2.5 + 1))], 1)); return join([m, cyl(8.2, .5, n=16, mat='black'), quad((12, 2, .4), (22, 5, 2), (20, 12, 5), (10, 9, 1), 'rust'), quad((-20, 4, .4), (-12, 2, 3), (-11, 9, 1), (-18, 11, .4), 'rust')]), dict(burn=.5)
add('drum_broken', drum_broken, foot=9, h=8, hp=0)
def fuel(): return join([drum(-10, -5, 'drab'), drum(9, -7, 'drum_r'), drum(0, 9, 'drab'), box(9, 5, 13, (19, 8, 0), 'drab'), box(3, 3, 2, (17, 8, 13), 'drab')])
add('fuel', fuel, foot=16, h=20, hp=40, broken='fuel_broken'); add('fuel_snow', lambda: (fuel(), dict(snow=.75)), foot=16, h=20, hp=40, broken='fuel_broken'); add('fuel_broken', lambda: (join([drum_broken()[0].move(-8, -3), drum_lying('rust').move(8, 6)]), dict(burn=.55)), foot=16, h=8, hp=0)
def crate(w=22, d=20, h=19, at=(0, 0, 0), mat='woodl', fr='wood_p', a=0):
    x, y, z = at; e = 2.6; ms = [box(w - 1.6, d - 1.6, h - 1, (0, 0, .5), mat, top=mat)]
    for s in (1, -1): ms += [box(e, 1.2, h, (s * (w / 2 - e / 2), d / 2, 0), fr), box(e, d, 1.2, (s * (w / 2 - e / 2), 0, h - .6), fr)]
    ms += [box(w, 1.2, e, (0, d / 2 + .1, 0), fr), box(w, 1.2, e, (0, d / 2 + .1, h - e), fr), box(w, e, 1.2, (0, d / 2 - e / 2, h - .5), fr), box(w, e, 1.2, (0, -d / 2 + e / 2, h - .5), fr), beam((-w / 2 + 2, d / 2 + .5, 2), (w / 2 - 2, d / 2 + .5, h - 2), 1.0, 2.4, fr)]
    return join(ms).rot(a).move(x, y, z)
add('crate', lambda: crate(23, 24, 21), foot=11, h=15, hp=60, broken='crate_broken'); add('crate_snow', lambda: (crate(23, 24, 21), dict(snow=.8)), foot=11, h=15, hp=60, broken='crate_broken'); add('crate_b', lambda: join([crate(23, 24, 21, (-10, -3, 0), a=4), crate(19, 19, 17, (13, 4, 0), a=-9), crate(18, 18, 15, (-8, -4, 21), a=-8)]), foot=(46, 26), h=24, hp=120, broken='crate_broken'); add('crate_broken', lambda: join([sticks(RND(3), 9, (-12, 12, -8, 10), 'woodl_p', (10, 20), 1.9, (1, 5)), box(17, 15, 4, (0, 0, 0), 'woodl')]), foot=11, h=5, hp=0)
def shell_(x, y, z, r=2.1, h=15, tip='metal'): return join([cyl(r, h * .62, (x, y, z), n=8, mat='shell_'), cyl(r * .96, h * .16, (x, y, z + h * .62), n=8, mat='drab', caps=False), lathe([(r * .92, 0), (r * .7, h * .12), (.01, h * .26)], 8, (x, y, z + h * .78), tip)])
def ammobox(x, y, z, w=20, d=11, h=9, a=0, mat='ammo', open_=0):
    ms = [box(w, d, h, (0, 0, 0), mat), box(w + .8, d + .8, 1.8, (0, 0, h - .6), mat), box(3.4, 1.2, 3.4, (-w * .28, d / 2 + .3, h - 3), 'metal'), box(3.4, 1.2, 3.4, (w * .28, d / 2 + .3, h - 3), 'metal'), box(w * .34, .8, 3, (0, d / 2 + .3, 2), 'sign_y')] if not open_ else [box(w, d, h - 2, (0, 0, 0), mat), box(w - 2.4, d - 2.4, 1, (0, 0, h - 2.6), 'black')] + [cyl(1.5, d - 4, (-w / 2 + 3.2 + i * 3.4, -d / 2 + 2, h - 1.4), 'y', 7, mat='shell_') for i in range(int((w - 3) / 3.4))] + [quad((-w / 2, -d / 2, h - 2), (w / 2, -d / 2, h - 2), (w / 2, -d / 2 - 4, h + 7), (-w / 2, -d / 2 - 4, h + 7), mat)]
    return join(ms).rot(a).move(x, y, z)
add('ammo', lambda: join([ammobox(-6, -5, 0, 24, 14, 11), ammobox(-5, -5, 11, 22, 13, 10, 5), ammobox(10, 8, 0, 20, 13, 10, -8, open_=1)]), foot=13, h=14, hp=40, broken='ammo_broken'); add('ammo_snow', lambda: (join([ammobox(-6, -5, 0, 24, 14, 11), ammobox(-5, -5, 11, 22, 13, 10, 5), ammobox(10, 8, 0, 20, 13, 10, -8)]), dict(snow=.75)), foot=13, h=14, hp=40, broken='ammo_broken')
add('ammo_broken', lambda: (join([sticks(RND(5), 8, (-13, 13, -8, 10), 'char', (10, 20), 1.8, (1, 5)), chunks(RND(4), 9, (-14, 14, -9, 11), ['ammo', 'char', 'metal'], (2, 4))]), dict(burn=.5)), foot=12, h=5, hp=0)
def dump():
    ms = [ammobox(-17, -10, 0, 26, 15, 12), ammobox(10, -11, 0, 26, 15, 12), ammobox(-16, -10, 12, 25, 14, 11, 3), ammobox(11, -11, 12, 25, 14, 11, -4), ammobox(-3, -10, 23, 26, 14, 11, 2), ammobox(-22, 9, 0, 22, 13, 10, 8, open_=1)] + [shell_(4 + i * 5.4, 9 + (i % 2) * 3.6, 0, 2.5, 21, 'drab_s') for i in range(6)]; return join(ms)
add('dump', dump, foot=(52, 34), h=22, hp=70, broken='dump_broken'); add('dump_snow', lambda: (dump(), dict(snow=.75)), foot=(52, 34), h=22, hp=70, broken='dump_broken'); add('dump_broken', lambda: (join([heap(RND(1), 22, 15, 5, (0, 0, 0), 'soil_d', 14, 3), sticks(RND(6), 14, (-22, 22, -13, 15), 'char', (12, 26), 2, (2, 8)), chunks(RND(4), 16, (-25, 25, -15, 18), ['ammo', 'char', 'metal', 'shell_'], (2, 4.4))]), dict(burn=.5)), foot=20, h=7, hp=0)

# ── 전차 장애물·지뢰 표지·안테나 ──
def hedgehog(snow=0):
    ms = []; q = np.radians(17); M = np.array([[np.cos(q), -np.sin(q), 0], [np.sin(q), np.cos(q), 0], [0, 0, 1]])
    for i, d in enumerate(((.816, 0, .577), (-.408, .707, .577), (-.408, -.707, .577))):
        v = M @ np.array(d); v = v / np.linalg.norm(v); c = np.array([0, 0, 15.]); L = 23; s = np.cross(v, [0, 0, 1.]); s /= np.linalg.norm(s); u = np.cross(s, v)
        for q_, w, h in ((2.8, 6.6, 1.6), (-2.8, 6.6, 1.6), (0, 1.6, 5.6)): ms.append(beam(c - v * L + u * q_, c + v * L + u * q_, w, h, 'steel_r', grp=6100 + i))
    m = join(ms); m.V[:, 2] -= m.V[:, 2].min(); return m, dict(snow=.6 if snow else 0)
add('hedgehog', lambda: hedgehog(), foot=12, h=18, hp=300, broken='hedgehog_broken'); add('hedgehog_snow', lambda: hedgehog(1), foot=12, h=18, hp=300, broken='hedgehog_broken'); add('hedgehog_broken', lambda: join([beam((-16, 2, 2), (10, -8, 2), 5, 3, 'steel_r'), beam((-4, 9, 2), (16, 4, 3), 5, 3, 'steel_r')]), foot=12, h=5, hp=0)
def minesign(): return join([beam((0, 0, 0), (0, 0, 34), 2.6, 2.6, 'wood_p'), box(31, 1.8, 21, (0, 2, 17), 'wood_p'), box(28.4, 1.2, 18.4, (0, 3.2, 18.4), 'sign_y')]), dict(stamps=[stamp((0, 4, 27.4), '지뢰', '#7c1d18', 11)])
add('minesign', minesign, foot=4, h=18, hp=20, broken='debris_wood_a')
def signpost(t='→'): return join([beam((0, 0, 0), (0, 0, 36), 2.8, 2.8, 'wood_p'), extrude([(-15, 24), (12, 24), (18, 30), (12, 36), (-15, 36)], 1.5, 3.4, 'y', 'woodl_p')])
add('sign_wood', signpost, foot=4, h=22, hp=20, broken='debris_wood_a')
def helmet_rifle(): return join([beam((0, 0, 0), (0, 0, 33), 1.9, 1.9, 'metal'), beam((0, .4, 13), (0, 1.8, 33), 3, 4, 'wood_p'), ball(8.4, 8.6, 5.6, (0, 0, 33), 16, 'drab', half=True), cyl(9.6, 1.4, (0, 0, 32.2), n=18, r2=8.8, mat='drab'), heap(RND(1), 10, 8, 3, (0, 0, 0), 'soil', 12, 2)] + [ball(1.7, 1.7, 1.5, (x, y, 2.4), 6, m) for x, y, m in ((-5, 7, 'white'), (1, 8, 'yellow'), (5, 7, 'white'))])
add('memorial', helmet_rifle, foot=6, h=18)
def campfire(): return join([rockmesh(3.6, 3.4, 3.4, (np.cos(a) * 11, np.sin(a) * 11, 0), 'rock', i, 7, 10) for i, a in enumerate(np.linspace(0, 5.7, 9))] + [cyl(9.6, .6, n=14, mat='char')] + [beam((np.cos(a) * 9, np.sin(a) * 9, 1), (0, 0, 9), 2.6, 2.6, 'char') for a in (.3, 1.6, 2.9, 4.2, 5.4)] + [box(3, 2.4, 1.6, (x, y, 1.4), 'ember') for x, y in ((-3, 2), (3, 3), (0, -3), (2, 0))])
add('campfire', campfire, foot=11, h=6)
def radio(): return join([box(20, 12, 14, (0, 0, 0), 'drab'), box(17, 1.4, 11, (0, 6.4, 1.6), 'metal_d'), cyl(2.2, 1.2, (-4, 7, 9), 'y', 9, mat='steel'), cyl(2.2, 1.2, (3, 7, 9), 'y', 9, mat='steel'), box(8, .8, 2.2, (0, 7.2, 3), 'sign_y'), tube([(8, -4, 14), (9, -4, 40), (12, -4, 66)], [.8, .6, .5], 4, 'metal'), box(8, 5, 4, (-5, 1, 14), 'black')])
add('radio', radio, foot=10, h=20, hp=60, broken='crate_broken')

# ── 부두 ──
def crane(snow=0):
    ms = [box(58, dy(46), 5, (0, 0, 0), 'concrete')]; C = [(-20, -20), (20, -20), (20, 20), (-20, 20)]; T = [(-9, -9), (9, -9), (9, 9), (-9, 9)]; H = 104; m = 'hull_g'
    for (a, b), (c, d) in zip(C, T): ms.append(beam((a, b, 5), (c, d, H), 3.6, 3.6, m))
    for k in range(4):
        z0, z1 = 5 + k * (H - 5) / 4, 5 + (k + 1) * (H - 5) / 4; f = lambda i, z: tuple(np.array(C[i]) + (np.array(T[i]) - C[i]) * (z - 5) / (H - 5)) + (z,)
        for i in range(4): j = (i + 1) % 4; ms.append(beam(f(i, z1), f(j, z1), 2.2, 2.2, m)); ms.append(beam(f(i, z0), f(j, z1), 1.7, 1.7, m)); ms.append(beam(f(j, z0), f(i, z1), 1.7, 1.7, m))
    ms += [box(30, 26, 5, (0, 0, H), 'steel_r'), box(20, 19, 20, (-6, 0, H + 5), 'hull_n'), box(13, 1.5, 9, (-6, 9.6, H + 11), 'glass'), box(22, 21, 2.4, (-6, 0, H + 25), 'hull_n'), box(15, 17, 13, (-24, 0, H + 3), 'metal')]
    b0, b1 = np.array([8, 0, H + 8.]), np.array([104, 6, H + 58.])
    for s, u in ((-4, 4), (4, 4), (-4, -4), (4, -4)): ms.append(beam(b0 + (0, s, u), b1 + (0, s * .3, u * .3), 2.4, 2.4, 'steel_r'))
    for i in range(8): p, q = b0 + (b1 - b0) * i / 8, b0 + (b1 - b0) * (i + 1) / 8; w = 1 - .7 * i / 8; ms.append(beam(p + (0, 4 * w, 4 * w), q + (0, 4 * w, -4 * w), 1.4, 1.4, 'steel_r')); ms.append(beam(p + (0, 4 * w, -4 * w), q + (0, 4 * w, 4 * w), 1.4, 1.4, 'steel_r'))
    ms += [tube([(-10, 0, H + 27), (40, 2, H + 52), tuple(b1)], .7, 4, 'metal_d'), tube([tuple(b1), tuple(b1 - (0, 0, 62))], .7, 4, 'metal_d'), box(6, 5, 8, tuple(b1 - (0, 0, 70)), 'sign_y'), tube([tuple(b1 - (0, 0, 70)), tuple(b1 - (3, 0, 75)), tuple(b1 - (0, 0, 79)), tuple(b1 - (-3, 0, 75))], 1.1, 5, 'metal')]
    return join(ms), dict(snow=.55 if snow else 0)
add('crane', lambda: crane(), foot=(56, 46), h=130); add('crane_snow', lambda: crane(1), foot=(56, 46), h=130)
def boat(L=58, W=22, H=11, mat='woodl_h', inn='wood', broken=0):
    def hull(inset, z0):
        def f(u, v):
            x = (u - .5) * L; q = np.clip(1 - (np.abs(u - .5) * 2) ** 2.6, 0, 1) ** .7; a = (v - .5) * np.pi; w = (W / 2 - inset) * q * np.sin(a) * (.8 + .2 * np.abs(np.sin(a))); sh = 4.5 * (np.abs(u - .5) * 2) ** 3; return x * (1 - inset * .03), w, z0 + (H - z0) * (1 - np.cos(a) ** .8) + sh
        return f
    ms = [surf(hull(0, 0), 26, 12, mat), surf(hull(1.8, 2.4), 26, 12, inn)]; rim = lambda s: tube([(x, s * (W / 2 - .6) * (1 - (abs(x) / (L / 2)) ** 2.6) ** .7, H + 4.5 * (abs(x) / (L / 2)) ** 3 + .3) for x in np.linspace(-L / 2 + .3, L / 2 - .3, 17)], 1.2, 5, 'wood_p')
    ms += [rim(1), rim(-1)] + [box(4, W * .82, 1.6, (x, 0, H - 2.5), 'woodl_p') for x in (-13, 2, 15)]; return join(ms)
add('boat', lambda: boat() + beam((-10, 14, 15), (26, -9, 13), 1.6, 1.6, 'wood_p') + box(9, 4, 1.4, (28, -10, 12), 'wood_p'), foot=(56, 22), h=12, hp=90, broken='boat_broken'); add('boat_b', lambda: boat(66, 25, 12, 'wood_h', 'woodg') + beam((-4, 0, 6), (-4, 0, 52), 2.6, 2.6, 'wood_p') + tube([(-4, -1, 50), (6, 0, 26), (16, 1, 8)], 2.8, 6, 'canvas_t'), foot=(64, 24), h=20, hp=110, broken='boat_broken'); add('boat_snow', lambda: (boat(), dict(snow=.75)), foot=(56, 22), h=12, hp=90, broken='boat_broken')
add('boat_broken', lambda: join([boat(34, 21, 9).rot(12).move(-12, 0, 0), sticks(RND(9), 8, (6, 26, -8, 9), 'wood_p', (12, 24), 1.8, (1, 4))]), foot=(50, 20), h=6, hp=0)
def cargo(): return join([crate(26, 28, 22, (-16, -6, 0), a=2), crate(24, 26, 20, (12, -6, 0), a=-4), crate(24, 24, 20, (-3, -8, 21), a=6), bag(-14, 17, 0, 6, 20, 13, 8, 'gamani'), bag(4, 18, 0, -8, 20, 13, 8, 'gamani'), bag(-5, 17, 8, 2, 20, 13, 8, 'gamani'), drum(27, 12, 'drum_b')])
add('cargo', cargo, foot=(64, 44), h=28, hp=200, broken='crate_broken'); add('bollard', lambda: join([cyl(5, 8, n=12, r2=4, mat='metal_d'), cyl(6.6, 3.4, (0, 0, 8), n=12, mat='metal_d')]), foot=6, h=8)
# 철교 옆 트러스 한 칸(가로 56px)
def truss(snow=0):
    L, H, m = 56, 46, 'hull_g'; ms = [box(L, 4, 5, (0, 0, 0), m), box(L, 4, 4.4, (0, 0, H), m), box(4, 4, H, (-L / 2 + 2, 0, 0), m), box(3.4, 3.4, H, (0, 0, 0), m), beam((-L / 2 + 2, 0, 3), (0, 0, H), 3, 3, m), beam((0, 0, H), (L / 2 - 2, 0, 3), 3, 3, m)]
    ms += [cyl(1.1, 1, (x, 2, z), 'y', 6, mat='steel') for x in (-L / 2 + 2, 0) for z in (3, H + 2)]; return join(ms), dict(snow=.6 if snow else 0)
add('truss_h', lambda: truss(), foot=(56, 5), h=34); add('truss_h_snow', lambda: truss(1), foot=(56, 5), h=34)

# ── 깃발: 태극기(바람에 4장면) ──
def taegukgi(w=33, h=22):
    """작은 태극기 그림(색 번호 배열): 0 흰 바탕, 1 빨강, 2 파랑, 3 검정"""
    s = 12; W, H = w * s, h * s; y, x = np.mgrid[0:H, 0:W]; x = (x + .5) / s - w / 2; y = (y + .5) / s - h / 2; I = np.zeros((H, W), int); th = np.arctan2(h, w); r = h * .27; u = x * np.cos(th) + y * np.sin(th); v = -x * np.sin(th) + y * np.cos(th)
    inn = x * x + y * y < r * r; red = v < 0; red = np.where((u + r / 2) ** 2 + v * v < r * r / 4, True, red); red = np.where((u - r / 2) ** 2 + v * v < r * r / 4, False, red); I[inn & red] = 1; I[inn & ~red] = 2
    for sx, sy, bars in ((-1, -1, (1, 1, 1)), (1, 1, (0, 0, 0)), (1, -1, (0, 1, 0)), (-1, 1, (1, 0, 1))):       # 건 ☰, 곤 ☷, 감 ☵, 리 ☲
        d = np.array([sx * w, sy * h]) / np.hypot(w, h); c = d * r * 2.02; a = (x - c[0]) * d[0] + (y - c[1]) * d[1]; b = -(x - c[0]) * d[1] + (y - c[1]) * d[0]
        for i, full in enumerate(bars): q = (np.abs(a - (i - 1) * 2.0) < .74) & (np.abs(b) < r * .62) & ((np.abs(b) > .42) | bool(full)); I[q] = 3
    n = np.stack([(I == k).reshape(h, s, w, s).mean((1, 3)) for k in range(4)], -1); n[..., 3] *= 1.7; n[..., 1:3] *= 1.15; return n.argmax(-1)
FC = {0: ['#8f96a3', '#c0c6cd', '#e6e8e6', '#fbfbf6'], 1: ['#7d1a1e', '#a92a2a', '#cc3b34', '#e2584a'], 2: ['#172a5c', '#24407f', '#33589f', '#4c74b8'], 3: ['#121216', '#1c1c22', '#26262c', '#34343b']}
def flagpic(cells, i, n=4, amp=1.5, wl=30, polh=78, colors=None, base=(0, 0)):
    """깃대 + 물결치는 깃발을 직접 그린다"""
    h, w = cells.shape; W, H = w + 12, polh + 8; C = np.zeros((H, W, 4), np.uint8); px = 3; O = np.array(mats.OUT); hh = mats.hx
    for y in range(2, H - 1): C[y, px - 1:px + 2, 3] = 255; C[y, px - 1, :3] = hh('#a98a70'); C[y, px, :3] = hh('#6d5240'); C[y, px + 1, :3] = hh('#503a2c')
    C[0:3, px - 1:px + 2, 3] = 255; C[0:3, px - 1:px + 2, :3] = hh('#dcb14f'); C[2, px - 1:px + 2, :3] = hh('#875d1f'); top = 5; FC_ = colors or FC
    for x in range(w):
        k = x / w; ph = 2 * np.pi * (x / wl - i / n); d = amp * min(1, k * 2.4) * np.sin(ph) + k * k * 2.6; sl = np.cos(ph) * min(1, k * 2.4); t = 2 if sl < -.35 else 3 if sl < .3 else 2 if sl < .7 else 1
        for y in range(h): yy = int(round(top + y + d)); c = FC_[cells[y, x]]; C[yy, px + 2 + x] = hh(c[max(0, t - (1 if y == h - 1 else 0))]) + [255]
    A = C[..., 3] > 0; o = np.zeros_like(A)
    for dy_, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): o |= np.roll(np.roll(np.pad(A, 1), dy_, 0), dx, 1)[1:-1, 1:-1]
    B = np.zeros((H + 2, W + 2, 4), np.uint8); B[1:-1, 1:-1] = C; A = B[..., 3] > 0; o = np.zeros_like(A)
    for dy_, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): o |= np.roll(np.roll(A, dy_, 0), dx, 1)
    o &= ~A; B[o, :3] = O; B[o, 3] = 255; mesh_ = join([cyl(2, polh / CY * .98, n=6, mat='wood_p')]); V = mesh_.V; sh = pix.ground_shadow(V, mesh_.F); r = dict(img=B, ax=px + 1, ay=H - 1, **sh); return pix.trim(r)
TG = taegukgi(39, 26); PLAIN = np.zeros((22, 33), int)
add('flag', lambda i: flagpic(TG, i), foot=3, h=80, hp=80, broken='pole_broken', frames=4, fps=6); add('flag_white', lambda i: flagpic(PLAIN, i), foot=3, h=80, hp=80, broken='pole_broken', frames=4, fps=6)
add('flag_red', lambda i: flagpic(PLAIN + 1, i), foot=3, h=80, hp=80, broken='pole_broken', frames=4, fps=6)
