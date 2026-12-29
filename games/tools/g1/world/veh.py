# 탈것 모형. 모두 동쪽(+X)을 보고, 원점 = 땅 위 가운데(포탑이 있으면 포탑 회전축). 값 하나 = 화면 1픽셀
import numpy as np, mesh, mats
from mesh import Mesh, join, quad, tri, box, beam, cyl, lathe, ball, tube, extrude, surf, noise3
from mats import mat
def t_link(u, v, P, N): q = np.floor(u) % 5; return np.where(q < 1, -1.2, np.where(q == 1, .8, np.where(np.abs(np.floor(v) % 9 - 4) < 1, .35, 0)))
def t_panel(u, v, P, N): n = noise3(P, .055, 5); s = mats.h2(np.floor(P[:, 0] / 2 + P[:, 2]), np.floor(P[:, 1] / 2), 41); return np.where(n > .52, -.55, np.where(n < -.66, .5, 0)) + np.where(s > .975, -.6, 0)
def t_grille(u, v, P, N): return np.where(np.floor(u) % 3 == 0, -1.5, 0)
def t_grille_v(u, v, P, N): return np.where(np.floor(v) % 3 == 0, -1.5, 0)
def t_plankx(u, v, P, N): return np.where(np.floor(v) % 6 == 0, -1.1, (mats.h1(np.floor(v / 6), 5) - .5) * .8)
def t_fold(u, v, P, N): return np.where(np.floor(u) % 9 == 0, -.8, np.where(np.floor(u) % 9 == 1, .5, 0))
mat('nk', '#232b20 #364229 #4f5d35 #6e7b43 #9aa464', t_panel); mat('nk_p', '#232b20 #364229 #4f5d35 #6e7b43 #9aa464', None); mat('nk_g', '#232b20 #364229 #4f5d35 #6e7b43 #9aa464', t_grille)
mat('us', '#2c2d1f #45462c #636340 #84825a #aca67c', t_panel); mat('us_p', '#2c2d1f #45462c #636340 #84825a #aca67c', None); mat('us_g', '#2c2d1f #45462c #636340 #84825a #aca67c', t_grille)
mat('track', '#151216 #282325 #413836 #645850 #93836f', t_link); mat('trackin', '#121014 #1c191d #282428 #383337 #4d4647', None); mat('rubber', '#111013 #1b1a1e #2a292e #403f45 #5e5d62', None)
mat('hole', '#0b0a0c #100f11 #161417 #1e1b1f #2a262a', None, edge=0); mat('grille', '#17181a #26282a #3a3d3d #535753 #73776f', t_grille); mat('glassv', '#1a2830 #2c4350 #4a6b79 #7c9ea6 #c2d8d6', None)
mat('bed', '#38281c #553c28 #775639 #977149 #b8945f', t_plankx); mat('bed_us', '#2f2e20 #48462d #656240 #868258 #aba67b', t_plankx); mat('tarp', '#3a3a26 #565537 #75734c #959267 #b9b58a', t_fold); mat('tarp_nk', '#40382a #5f543c #807353 #a29370 #c4b692', t_fold)
mat('ant', '#17181c #24262b #36393e #4e5356 #757b7b', None, nosh=1); mat('muff', '#271a17 #3e2c27 #594238 #775c4d #96796a', mats.t_rust); mat('star', '#9c9c8c #c3c2ae #dedcc8 #f0eedd #fbfaf0', None, edge=0); mat('uni_us', '#33351f #4b4d2e #686a42 #868659 #a7a67b', None); mat('uni_nk', '#584629 #7b643c #9f8452 #bda26d #d8c08e', None)
mat('ox', '#4a2a17 #6f4122 #975c31 #b97b48 #d6a16d', None); mat('loco', '#131418 #202227 #33363d #4e525a #747982', None); mat('loco_p', '#131418 #202227 #33363d #4e525a #747982', t_panel); mat('coal', '#0c0b0d #17161a #26252b #3c3b43 #5c5b64', mats.t_rock)
mat('car_r', '#3c1f19 #5a3024 #7d4733 #9d6248 #bd8465', t_plankx); mat('car_g', '#25302c #394840 #546558 #738473 #99a690', t_panel); mat('navy', '#262d35 #3a444f #566371 #7a8894 #a7b2b8', t_panel); mat('navy_p', '#262d35 #3a444f #566371 #7a8894 #a7b2b8', None)
mat('silver', '#43494f #67707a #929ca3 #bcc4c6 #e4e8e4', t_panel); mat('silver_p', '#43494f #67707a #929ca3 #bcc4c6 #e4e8e4', None); mat('sea_b', '#151f36 #22304f #34476e #4f668f #7c93b5', t_panel); mat('sea_bp', '#151f36 #22304f #34476e #4f668f #7c93b5', None)
mat('antifoul', '#3f1a17 #612823 #85392f #a55543 #c47c62', None); mat('deck_g', '#31363a #485057 #667078 #87929a #adb7bb', t_panel)
mat('u_nk', '#2b2a2c #413f41 #5c595a #7a7776 #9d9a96', None)

def frust(x0, x1, y, z0, X0, X1, Y, z1, m, top=None, front=None, ln=None, yc=0, side=None):
    """아래 네모(x0..x1, ±y, z0) → 위 네모(X0..X1, ±Y, z1). front = +X 면 재질"""
    g = mesh.newgrp(); a, b, c, d = [(x0, yc - y, z0), (x1, yc - y, z0), (x1, yc + y, z0), (x0, yc + y, z0)]; A, B, C, D = [(X0, yc - Y, z1), (X1, yc - Y, z1), (X1, yc + Y, z1), (X0, yc + Y, z1)]; L = x1 - x0
    return join([quad(A, B, C, D, top or m, [[X0, 0], [X1, 0], [X1, 2 * Y], [X0, 2 * Y]], g, ln), quad(d, c, C, D, side or m, [[x0, 0], [x1, 0], [X1, z1 - z0], [X0, z1 - z0]], g, ln), quad(b, a, A, B, side or m, [[x1, 0], [x0, 0], [X0, z1 - z0], [X1, z1 - z0]], g, ln), quad(c, b, B, C, front or m, None, g, ln), quad(a, d, D, A, m, None, g, ln), quad(a, b, c, d, m, None, g, ln)])
def hull2d(P):
    P = sorted(set(map(tuple, np.round(P, 3)))); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); lo, up = [], []
    for p in P:
        while len(lo) > 1 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) > 1 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
def circ(x, z, r, n=14): return [(x + r * np.cos(a), z + r * np.sin(a)) for a in np.arange(n) / n * 2 * np.pi]
def wheel(x, z, r, y, s, m='nk_p', w=3.0, rub='rubber', hub=.30, rim=.72, spokes=0):
    """옆에서 보이는 바퀴. s = +1 이면 바깥이 +y"""
    y0 = y if s > 0 else y - w; o = [cyl(r, w, (x, y0, z), 'y', 16, mat=rub, cap=rub), cyl(r * rim, w + 1.0, (x, y0 - (0 if s > 0 else 1.0), z), 'y', 14, mat=m, cap=m), cyl(r * hub, w + 2.2, (x, y0 - (0 if s > 0 else 2.2), z), 'y', 10, mat=m, cap=m)]
    if spokes: o += [cyl(r * .12, w + 1.5, (x + r * .5 * np.cos(a), y0 - (0 if s > 0 else 1.5), z + r * .5 * np.sin(a)), 'y', 6, mat='hole', cap='hole') for a in np.arange(spokes) / spokes * 6.283 + .3]
    return join(o)
def tracks(y, w, wheels, rw, front, rear, m='nk_p', thick=2.4, ret=None, hub=.30, rim=.72, spokes=0):
    """양쪽 무한궤도. wheels: 바퀴 x 목록, front/rear: (x,z,r) 앞뒤 큰 바퀴"""
    o = []; pts = circ(*front[:2], front[2] + thick) + circ(*rear[:2], rear[2] + thick) + sum([circ(x, rw + thick, rw + thick) for x in (min(wheels), max(wheels))], []); pf = hull2d(pts)
    for s in (-1, 1):
        a = s * y - w / 2; o.append(extrude(pf, a, a + w, 'y', 'track', 'trackin', smooth=False)); yo = s * (y + w / 2 - 1.4)
        for x in wheels: o.append(wheel(x, rw + thick, rw, yo, s, m, hub=hub, rim=rim, spokes=spokes))
        for q in (front, rear): o.append(wheel(q[0], q[1], q[2] - .6, yo, s, m, w=2.4, rub='trackin', rim=.86, hub=.34, spokes=6))
        for x, z, r in ret or []: o.append(cyl(r, 2.4, (x, yo - (0 if s > 0 else 2.4), z), 'y', 8, mat=m, cap=m))
    return join(o)
def star(c, r, u, v, m='star', off=.35):
    """납작한 다섯 모 별. u, v = 면 안의 두 방향"""
    c, u, v = np.array(c, float), np.array(u, float), np.array(v, float); u /= np.linalg.norm(u); v /= np.linalg.norm(v); n = np.cross(u, v); c = c + n * off * (1 if n[2] >= -.01 else -1); g = mesh.newgrp(); P = []
    for i in range(10): a = -np.pi / 2 + i * np.pi / 5; q = r if i % 2 == 0 else r * .42; P.append(c + u * np.cos(a) * q + v * np.sin(a) * q)
    P.append(c); return Mesh(P, [[i, (i + 1) % 10, 10] for i in range(10)], m, g, False, None, 0)
def drumx(x0, L, y, z, r, m): return join([cyl(r, L, (x0, y, z), 'x', 12, mat=m, cap=m), cyl(r + .5, 1.2, (x0 + L * .28, y, z), 'x', 12, mat=m, cap=m), cyl(r + .5, 1.2, (x0 + L * .66, y, z), 'x', 12, mat=m, cap=m)])
CREW = [True]                                                # 부서진 모습에서는 사람을 그리지 않는다
def crew(x, y, z, uni='uni_us', helm='us_p', face=1, arms=0, gun=0, hat=None):
    if not CREW[0]: return Mesh()
    o = [lathe([(4.6, 0), (5.4, 4), (4.8, 8.4), (2.6, 10.4)], 12, (x, y, z), uni), ball(4.6, 4.6, 4.6, (x + .6, y, z + 13.4), 12, 'skin'), ball(5.9, 5.9, 4.8, (x - .2, y, z + 14.8), 12, helm, half=True), cyl(6.3, 1.0, (x - .2, y, z + 14.4), n=14, mat=helm)]
    if hat: o = o[:2] + [ball(5.0, 5.0, 4.6, (x - .6, y, z + 14.6), 12, hat, half=True)] + ([cyl(5.2, 1.6, (x - .2, y, z + 14.2), n=14, mat='cloth_w')] if hat == 'black' else [])
    if arms: o += [tube([(x, y - 4.6, z + 8), (x + 5, y - 5, z + 5.6), (x + 9, y - 3, z + 6.6)], 1.7, 6, uni), tube([(x, y + 4.6, z + 8), (x + 5, y + 5, z + 5.6), (x + 9, y + 3, z + 6.6)], 1.7, 6, uni)]
    return join(o)
def barrel(x0, L, z, r0, r1, m, brake=None, y=0):
    """포신: brake = (굵기, 길이, 구멍 수)"""
    o = [cyl(r0, L * .36, (x0, y, z), 'x', 12, r2=r0 * .93, mat=m, cap=m), cyl(r1 * 1.05, L * .66, (x0 + L * .34, y, z), 'x', 12, r2=r1, mat=m, cap=m)]; e = x0 + L
    if brake:
        rb, lb, k = brake; o.append(cyl(rb, 1.8, (e, y, z), 'x', 12, mat=m, cap=m)); o.append(cyl(r1, lb, (e, y, z), 'x', 10, mat='trackin'))
        for i in range(k): o.append(cyl(rb, 1.9, (e + (i + 1) * lb / k - .6, y, z), 'x', 12, mat=m, cap=m))
        e += lb + 1.2
    else: o.append(cyl(r1 + .7, 2.2, (e - 1.6, y, z), 'x', 12, mat=m, cap=m)); e += .6
    o.append(cyl(r1 * .62, .7, (e, y, z), 'x', 10, mat='hole', cap='hole')); return join(o), e + .7
def cannonball(P, k=1): return join([ball(1.4, at=p, n=8, mat='metal') for p in P])

# ───────────────── T-34-85 ─────────────────
def t34_hull():
    m = 'nk'; o = [tracks(21.5, 12.5, [-30, -14.5, 1, 16.5, 30.5], 7.6, (39.5, 11.5, 5.6), (-43, 11, 6.6), 'nk_p', spokes=5)]
    o += [box(86, 31, 13, (-2, 0, 5), m), frust(-50, 45, 19, 17, -44, 15, 15.5, 30, m, ln=2), frust(45.1, 47, 15, 13.5, 45.1, 46, 15, 17, m)]                                        # 차대, 비스듬한 윗몸
    for s in (-1, 1): o += [box(92, 13.5, 1.7, (-3, s * 21.8, 18.2), 'nk_p', ln=2), extrude([(41, 18.2), (43, 18.2), (50, 13), (48.6, 12.4)], s * 21.8 - 6.7, s * 21.8 + 6.7, 'y', 'nk_p'), extrude([(-47, 18.2), (-49, 19.9), (-54, 14), (-52.6, 13.4)], s * 21.8 - 6.7, s * 21.8 + 6.7, 'y', 'nk_p')]
    sl = lambda x, dz=0: (x, 0, 17 + (45 - x) / 30 * 13 + dz)                                                 # 앞 경사면 위의 점
    hatch = box(12, 11, 2, (0, 0, 0), 'nk_p', ln=2).rot(-23.4, 'y').move(27, -6.4, sl(27)[2] - .4); hatch.V[:, 2] += 0; o += [box(11, 11, 2.2, (0, 0, -.6), 'nk_p', ln=2).rot(23.4, 'y').move(28, -6, 24.6), ball(3.7, 3.7, 3.7, (29.5, 7, 23.8), 12, 'nk_p'), cyl(1.1, 7, (31, 7, 24.6), 'x', 7, mat='metal_d')]
    o += [cyl(2.6, 2.6, (35, -12.6, 22.6), 'x', 10, mat='nk_p', cap='glassv'), box(22, 24, 1.4, (-24, 0, 29.6), 'nk_p', top='nk_g', ln=2), box(6, 22, 1.2, (-38.5, 0, 30), 'nk_p', ln=2)]
    o += [cyl(2.7, 5, (-53.5, s * 7, 23), 'x', 9, mat='rust', cap='hole') for s in (-1, 1)] + [drumx(-33, 17, s * 21.6, 24.6, 5.0, 'nk_p') for s in (-1, 1)] + [box(15, 6, 6.4, (6, 22.4, 19.8), 'nk_p', ln=2), box(13, 6, 5, (4, -22.4, 19.8), 'nk_p', ln=2)]
    o += [tube([(-10, 17.6, 28), (4, 16.8, 29.4), (18, 17, 27.4), (30, 17.6, 22.6), (38, 17.4, 19.6)], 1.0, 5, 'metal'), cyl(3.6, 25, (-44.5, -12.5, 33.6), 'y', 10, mat='tarp_nk'), box(1.6, 5, 4, (46, -11, 14.6), 'metal_d'), box(1.6, 5, 4, (46, 11, 14.6), 'metal_d')]
    return join(o)
def t34_turret(gun=0):
    m = 'nk'; P = [(21.5, 8.5), (12, 15.6), (-9, 16.8), (-23, 12.6), (-25.5, 6), (-25.5, -6), (-23, -12.6), (-9, -16.8), (12, -15.6), (21.5, -8.5)]
    o = [cyl(15.4, 2.6, (0, 0, 29.4), n=20, mat='trackin'), extrude(P, 31, 38, 'z', m, smooth=False, shrink=1.03, ln=2), extrude([(x * 1.03, y * 1.03) for x, y in P], 38, 46.2, 'z', m, smooth=False, shrink=.80, ln=2)]
    o += [cyl(6.0, 4.4, (-7, -6.2, 45.4), n=16, r2=5.6, mat='nk_p', ln=2), cyl(4.6, 1.2, (-7.4, -6.2, 49.6), n=14, mat='nk_p', ln=2), cyl(4.9, 1.5, (-4, 6.8, 45.9), n=14, mat='nk_p', ln=2), lathe([(3.0, 0), (3.1, 1.4), (1.6, 2.8)], 10, (-18.4, -3.6, 45.6), 'nk_p'), lathe([(3.0, 0), (3.1, 1.4), (1.6, 2.8)], 10, (-18.4, 3.8, 45.6), 'nk_p')]
    o += [cyl(6.9, 6, (19, 0, 38.4), 'x', 14, r2=6.0, mat='nk_p', ln=2), cyl(4.9, 7, (24.5, 0, 38.4), 'x', 12, r2=4.0, mat='nk_p')]; b, e = barrel(29, 38, 38.4, 3.2, 2.7, 'nk_p'); o.append(b if not gun else b.rot(gun, 'y', (22, 0, 38)))
    for s in (-1, 1): o += [tube([(8, s * 17.6, 36.6), (4, s * 18.6, 36.8), (-8, s * 18.9, 36.8), (-12, s * 17.9, 36.6)], .9, 5, 'nk_p')]
    o += [cyl(.55, 17, (-14, -10.4, 45), n=5, mat='ant')]
    return join(o), (e, 0, 38.4)

# ───────────────── M4A3E8 ─────────────────
def us_mg(x, y, z, a=0): return join([cyl(1.5, 5, (x, y, z), n=8, mat='metal_d'), box(12, 3.2, 3.6, (x, y, z + 4.4), 'metal_d'), cyl(1.0, 17, (x + 5.5, y, z + 6.4), 'x', 7, mat='metal_d'), cyl(1.6, 8, (x + 6, y, z + 6.4), 'x', 8, mat='metal'), box(5, 3.4, 4, (x + .6, y + 3.2, z + 4), 'ammo')]).rot(a, 'z', (x, y, 0))
def m4_hull():
    m = 'us'; o = [tracks(21.5, 13, [-31, -21, -5.5, 4.5, 20, 30], 4.9, (38.5, 12.2, 6.0), (-42, 10, 5.2), 'us_p', ret=[(x, 17, 2) for x in (-26, 0, 25)])]
    o += [box(80, 31, 14, (-3, 0, 5), m), extrude([(-47, 18), (40, 18), (46, 14.6), (47, 17), (22, 33.5), (-41, 33.5), (-49, 26)], -26.6, 26.6, 'y', m, ln=2), cyl(7.6, 31, (39.5, -15.5, 11.6), 'y', 14, mat='us', ln=2)]
    for s in (-1, 1): o += [box(6.5, 12.6, 1.6, (44.5, s * 21.4, 18.6), 'us_p', ln=2), lathe([(5.2, 0), (5.2, 1.4), (4, 2)], 14, (17, s * 13, 33.4), 'us_p', ln=2), box(5.4, 3, 3, (24.6, s * 13, 31.8), 'us_p')]
    o += [ball(3.6, 3.6, 3.6, (34, 11.4, 25.6), 12, 'us_p'), cyl(1.1, 7, (36, 11.4, 26), 'x', 7, mat='metal_d'), box(20, 32, 1.4, (-29, 0, 33), 'us_p', top='us_g', ln=2), box(9, 42, 7, (-48.5, 0, 24), 'us_p', ln=2), cyl(3.6, 38, (-49, -19, 33.2), 'y', 10, mat='tarp'), box(10, 8, 6.4, (-46, 20, 33), 'woodl_p', ln=2)]
    o += [star((34.6, -3, 25.2), 5.6, (0, 1, 0), (-.83, 0, .55)), star((-3, 26.7, 26), 5.4, (1, 0, 0), (0, 0, 1)), star((-3, -26.7, 26), 5.4, (1, 0, 0), (0, 0, 1)), tube([(38, 15, 21), (28, 20, 28.6), (6, 25.6, 33.6), (-18, 25.6, 33.8)], 1.0, 5, 'metal')]
    o += [cyl(2.3, 2, (36.6, s * 19.4, 25), 'x', 9, mat='us_p', cap='glassv') for s in (-1, 1)]
    return join(o)
def m4_turret(gun=0):
    m = 'us'; t = np.arange(20) / 20 * 2 * np.pi; el = [(21 * np.cos(a) - 1, 18.6 * np.sin(a)) for a in t]
    o = [cyl(16, 2.4, (0, 0, 32.6), n=20, mat='trackin'), extrude(el, 34.4, 42, 'z', m, smooth=True, shrink=1.02, ln=2), extrude([(x * 1.02, y * 1.02) for x, y in el], 42, 50, 'z', m, smooth=True, shrink=.83, ln=2), box(16, 25, 11.4, (-24.5, 0, 36.4), m, taper=(.9, .86), ln=2), box(10, 24, 8, (-36.5, 0, 38), 'tarp', taper=(.9, .92), ln=2)]
    o += [cyl(6.4, 4.6, (-8, 7.4, 49.4), n=16, r2=6, mat='us_p', ln=2), cyl(4.9, 1.3, (-8.2, 7.4, 53.8), n=14, mat='us_p', ln=2), cyl(5.2, 1.4, (-4, -8, 49.8), n=14, mat='us_p', ln=2), us_mg(-14, -4, 50, 8), box(8.4, 25, 12, (19.6, 0, 35.8), 'us_p', taper=(.82, .9), ln=2)]
    b, e = barrel(23.6, 36, 41.8, 3.4, 2.7, 'us_p', (4.6, 6.4, 1)); o.append(b if not gun else b.rot(gun, 'y', (20, 0, 41)))
    o += [star((2, 18.9, 42.4), 5.2, (1, 0, 0), (0, 0, 1)), star((2, -18.9, 42.4), 5.2, (1, 0, 0), (0, 0, 1)), star((8.6, .4, 50.2), 5.2, (0, 1, 0), (-1, 0, 0)), cyl(.55, 19, (-20, 9.6, 47), n=5, mat='ant')]
    return join(o), (e, 0, 41.8)

def ox(x=0):
    m = 'ox'; o = [ball(15, 7.2, 7.8, (0, 0, 17.4), 14, m, ln=1), ball(8.4, 7.2, 8.2, (10.5, 0, 18.4), 12, m, ln=0), ball(8.6, 7.4, 8, (-10, 0, 18), 12, m, ln=0), tube([(13, 0, 21), (19, 0, 23), (24, 0, 22)], [6.4, 5.4, 4.6], 10, m, ln=1), ball(6.4, 4.6, 4.8, (27, 0, 21.4), 12, m), ball(3.7, 3.6, 3.3, (32, 0, 18.8), 10, 'cut'), ball(4, 3, 2, (13, 0, 26), 8, m, ln=0)]
    o += [join([cyl(2.6, 11, (a, b, 1.6), n=8, r2=3.2, mat=m), cyl(2.7, 2, (a, b, 0), n=8, mat='jar')]) for a, b in ((11, 4), (12.6, -4), (-11.4, 4.2), (-9.6, -4.2))]
    for s in (-1, 1): o += [tube([(26, s * 3, 25), (26.4, s * 7, 27), (28, s * 8.4, 31)], [1.7, 1.4, .8], 6, 'cut'), ball(2.6, 1.6, 1.5, (23.4, s * 6, 23.4), 7, m), ball(.9, .9, .9, (30, s * 3.6, 22), 6, 'hole')]
    o += [tube([(-17, 0, 22), (-20, 0, 17), (-20.4, .6, 10)], [1.2, 1, 1.7], 6, m), tube([(9, -9, 20), (11, -5, 26), (11.4, 0, 27.6), (11, 5, 26), (9, 9, 20)], 1.7, 6, 'wood_p')]; return join(o).move(x, 0, 0)
LAND = {}
def veh(id, hull, turret=None, **k): LAND[id] = dict(hull=hull, turret=turret, **k)
veh('t34', t34_hull, t34_turret, size=(94, 56, 46), ring=(16, 31, 15)); veh('m4a3e8', m4_hull, m4_turret, size=(96, 56, 50), ring=(19, 34, 16))
