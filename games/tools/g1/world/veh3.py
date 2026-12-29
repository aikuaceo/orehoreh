# 탈것 모형 셋째 묶음: 기관차·화차, 배, 비행기
from veh import *
from veh2 import *
import kit
# ───────── 철길: 궤간 21(선로 y = ±10.5) ─────────
def rwheels(xs, r, m='metal_d', y=11, w=2.6, rod=None):
    o = []
    for s in (-1, 1):
        for x in xs: o.append(wheel(x, r, r, s * y, s, m, w=w, rub='metal', hub=.26, rim=.82, spokes=6))
        if rod: o.append(beam((min(xs), s * (y + 4), r * .8), (max(xs), s * (y + 4), r * .8), 1.4, 2.2, 'steel'))
    return join(o)
def loco():
    m = 'loco'; o = [rwheels((-25, -8.5, 8, 24.5), 8.4, rod=1), rwheels((44,), 5.4), rwheels((-43,), 5.4), box(118, 17, 6, (-2, 0, 9), 'loco_p'), box(108, 33, 2.4, (-4, 0, 19.4), 'loco_p', ln=2)]
    o += [cyl(12.2, 78, (-22, 0, 32), 'x', 20, mat=m, cap='loco_p', ln=2), cyl(13, 3, (54, 0, 32), 'x', 20, mat='loco_p', cap='loco_p', ln=2), cyl(9.4, 1.4, (57, 0, 32), 'x', 18, mat='loco_p', ln=2), cyl(2.6, 2, (58, 0, 32), 'x', 8, mat='brass')] + [cyl(12.7, 1.4, (x, 0, 32), 'x', 20, mat='loco_p') for x in (-8, 10, 28)]
    o += [lathe([(5, 0), (4.6, 7), (6.2, 10), (6.2, 11.4), (4, 11.6)], 14, (44, 0, 43), 'loco_p', ln=2), lathe([(6.6, 0), (6.6, 4), (3.6, 7.6)], 14, (18, 0, 42.6), m, ln=2), lathe([(6.6, 0), (6.6, 4), (3.6, 7.6)], 14, (-2, 0, 42.6), m, ln=2), cyl(1.4, 5, (-14, 3, 43), n=7, mat='brass'), cyl(1.4, 4, (-14, -3, 43), n=7, mat='brass')]
    o += [cyl(4.4, 5, (58, 0, 45.4), 'x', 12, mat='loco_p', cap='glassv', ln=2), box(6, 31, 5, (60, 0, 11.6), 'red', ln=2), cyl(1.8, 3, (62.4, 8, 12.8), 'x', 8, mat='metal'), cyl(1.8, 3, (62.4, -8, 12.8), 'x', 8, mat='metal'), extrude([(-15, 11), (15, 11), (5, 2), (-5, 2)], 62.6, 65, 'x', 'metal_d', ln=2)]
    for s in (-1, 1): o += [box(17, 7, 9, (43, s * 13.6, 8.4), 'loco_p', ln=2), box(24, 1.6, 21, (45, s * 17.4, 21), 'loco_p', ln=2), tube([(54, s * 11, 41), (20, s * 13, 41), (-20, s * 13, 41)], .9, 5, 'steel')]
    o += [box(27, 34, 25, (-38, 0, 21.4), m, ln=2), box(33, 38, 2.6, (-39, 0, 46), 'loco_p', ln=2), box(13, 38.6, 1.6, (-39, 0, 48.4), 'loco_p', ln=2)] + [quad((-46, s * 17.3, 33), (-31, s * 17.3, 33), (-31, s * 17.3, 43), (-46, s * 17.3, 43), 'glassv', None, None, 1) for s in (-1, 1)] + [quad((-24.3, s * 7, 40), (-24.3, s * 14, 40), (-24.3, s * 14, 45), (-24.3, s * 7, 45), 'glassv', None, None, 1) for s in (-1, 1)] + [box(4, 26, 5, (-64, 0, 10), 'metal_d')]
    return join(o)
def tender():
    o = [rwheels((-24, -11, 11, 24), 5.4), box(74, 17, 5, (0, 0, 8), 'loco_p'), box(76, 34, 18, (0, 0, 13), 'loco', ln=2), box(78, 36, 2, (0, 0, 30.4), 'loco_p', ln=2), box(4, 22, 5, (-39, 0, 9), 'metal_d')]; R = np.random.default_rng(3); o += [rockmesh_(R, x, y, 31.6) for x in range(-27, 34, 9) for y in (-9, 0, 9)]; return join(o + [cyl(6, 3, (-31, 0, 32), n=12, mat='loco_p', ln=2)])
def rockmesh_(R, x, y, z): return mesh.rockmesh(6.4, 6.4, 5.5, (x + R.uniform(-2, 2), y + R.uniform(-2, 2), z), 'coal', int(R.integers(999)), 7, 10)
def boxcar(m='car_r', people=0):
    L = 116; o = [rwheels((-44, -31, 31, 44), 5.4), box(L, 17, 5, (0, 0, 8), 'metal_d'), box(L, 36, 27, (0, 0, 12.6), m, ln=2), box(5, 22, 5, (L / 2 + 3, 0, 9), 'metal_d'), box(5, 22, 5, (-L / 2 - 3, 0, 9), 'metal_d')]
    a = np.linspace(0, np.pi, 8); o += [extrude([(20 * np.cos(q), 39 + 7 * np.sin(q)) for q in a], -L / 2 - 1.5, L / 2 + 1.5, 'x', 'roofc', 'metal_d', smooth=True, ln=2)] + [cyl(3.4, 2.6, (x, 0, 45.6), n=10, r2=2.6, mat='metal', ln=2) for x in ((-38, 0, 38) if not people else ())]
    for s in (-1, 1): o += [box(25, 1.8, 24, (0, s * 18.8, 14), m, ln=2), beam((-34, s * 18.6, 38), (34, s * 18.6, 38), 1.6, 1.6, 'metal_d')] + [box(1.8, 1.4, 27, (x, s * 18.6, 12.6), 'metal_d') for x in (-56, -36, -17, 17, 36, 56)] + [quad((x - 5, s * 18.4, 31), (x + 5, s * 18.4, 31), (x + 5, s * 18.4, 36), (x - 5, s * 18.4, 36), 'hole', None, None, 1) for x in (-46, 46)]
    if people:                                                    # 지붕 위의 피란민과 짐
        R = np.random.default_rng(7)
        for i in range(11):
            x = -50 + i * 10 + R.uniform(-2, 2); y = R.uniform(-8, 8)
            if i % 3 == 2: o.append(ball(6, 5.4, 5, (x, y, 48), 10, ['bag', 'cloth_w', 'cloth_b'][i % 2], ln=2))
            else: o.append(crew(x, y, 43.6, ['cloth_w', 'canvas_t', 'cloth_b', 'cloth_w'][i % 4], hat=['black', 'cloth_w', 'black'][i % 3]))
    return join(o)
def flatcar(load='gun'):
    L = 116; o = [rwheels((-44, -31, 31, 44), 5.4), box(L, 17, 5, (0, 0, 8), 'metal_d'), box(L, 36, 3, (0, 0, 12.6), 'bed', ln=2), box(5, 22, 5, (L / 2 + 3, 0, 9), 'metal_d'), box(5, 22, 5, (-L / 2 - 3, 0, 9), 'metal_d')]
    o += [box(1.6, 1.6, 9, (x, s * 17.4, 13), 'metal_d') for s in (-1, 1) for x in (-54, -27, 0, 27, 54)]
    if load == 'cargo': o += [box(26, 26, 17, (-38, 0, 15.6), 'woodl', ln=2), box(22, 13, 12, (-9, -8, 15.6), 'ammo', ln=2), box(22, 13, 12, (-9, 8, 15.6), 'ammo', ln=2), extrude([(16 * np.cos(q), 15.6 + 17 * np.sin(q)) for q in np.linspace(0, np.pi, 8)], 10, 52, 'x', 'tarp', 'tarp', ln=2)]
    return join(o)
def coach():
    L = 132; o = [rwheels((-50, -37, 37, 50), 5.4), box(L, 17, 5, (0, 0, 8), 'metal_d'), box(L, 36, 26, (0, 0, 12.6), 'car_g', ln=2), extrude([(19.6 * np.cos(q), 38 + 8 * np.sin(q)) for q in np.linspace(0, np.pi, 9)], -L / 2 - 1, L / 2 + 1, 'x', 'metal', 'metal_d', smooth=True, ln=2), box(L - 8, 9, 3.4, (0, 0, 45.4), 'metal_d', ln=2)]
    for s in (-1, 1): o += [quad((x - 4, s * 18.4, 25), (x + 4, s * 18.4, 25), (x + 4, s * 18.4, 34), (x - 4, s * 18.4, 34), 'glassv', None, None, 1) for x in range(-48, 49, 12)] + [box(L, 1, 1.6, (0, s * 18.4, 22), 'yellow')]
    return join(o)
# ───────── 배 ─────────
def hullship(L, W, H, m, deck, bow=.30, stern=.12, wl=0, red=None, flare=.86, sheer=5, inner=None):
    """배 몸통. u: 뒤→앞. 물에 잠긴 아래는 그리지 않는다"""
    def hw(u): b = np.clip((1 - u) / bow, 0, 1); s = np.clip(u / stern, 0, 1); return W / 2 * np.where(u > 1 - bow, np.sin(b * np.pi / 2) ** .82, 1) * np.where(u < stern, .72 + .28 * np.sin(s * np.pi / 2), 1)
    top = lambda u: H + sheer * np.clip((u - .55) / .45, 0, 1) ** 2 + sheer * .3 * np.clip((.3 - u) / .3, 0, 1) ** 2; o = []
    for s in (-1, 1):
        f = lambda u, v, s=s: ((u - .5) * L + (L * .035) * v * np.clip((u - .7) / .3, 0, 1), s * hw(u) * (flare + (1 - flare) * v), v * top(u)); o.append(surf(f, 44, 5, m, uv=lambda u, v: (u * L, v * H), ln=2))
        if red: o.append(surf(lambda u, v, s=s: ((u - .5) * L, s * (hw(u) * flare + .35), v * red), 44, 1, 'antifoul', ln=0))
    o.append(surf(lambda u, v: ((u - .5) * L + L * .035 * np.clip((u - .7) / .3, 0, 1) - .6, (v * 2 - 1) * (hw(u) - 1.4), top(u) - (0 if inner is None else inner)), 44, 6, deck, uv=lambda u, v: (u * L, v * W), smooth=False)); g = mesh.newgrp()
    o.append(quad((-L / 2, -hw(0.) * flare, 0), (-L / 2, hw(0.) * flare, 0), (-L / 2, hw(0.), top(0.)), (-L / 2, -hw(0.), top(0.)), m, None, g, 2))
    for s in (-1, 1): o.append(tube([((u - .5) * L + L * .035 * max(0, min(1, (u - .7) / .3)), s * (float(hw(np.array(u))) - .4), float(top(np.array(u))) + .5) for u in np.linspace(0, .995, 30)], 1.1, 5, m + 'p' if (m + 'p') in mesh.MATS else m + '_p' if (m + '_p') in mesh.MATS else m, ln=0))
    return join(o)
def lst():
    L, W = 214, 50; o = [hullship(L, W, 24, 'navy', 'deck_g', bow=.13, stern=.1, red=4, flare=.92, sheer=3)]
    o += [box(36, 38, 12, (-78, 0, 24), 'navy', ln=2), box(26, 30, 9, (-80, 0, 36), 'navy', ln=2), box(15, 20, 8, (-77, 0, 45), 'navy', ln=2), quad((-69.3, -8, 47), (-69.3, 8, 47), (-69.3, 8, 51), (-69.3, -8, 51), 'glassv', None, None, 1), cyl(5.4, 12, (-91, 0, 45), n=12, mat='navy_p', ln=2), cyl(1.2, 30, (-75, 0, 53), n=6, mat='metal'), beam((-75, -9, 72), (-75, 9, 72), 1.2, 1.2, 'metal')]
    o += [cyl(6.4, 3, (x, y, 25), n=14, mat='navy_p', ln=2) for x, y in ((92, 0), (-50, 17), (-50, -17), (72, 15), (72, -15))] + [join([cyl(1.1, 12, (x, y, 30), 'x', 6, mat='metal_d').rot(18, 'y', (x, y, 30)), box(5, 6, 5, (x - 1, y, 27), 'metal_d')]) for x, y in ((92, 0), (-50, 17), (-50, -17), (72, 15), (72, -15))]
    o += [box(62, 26, 1.4, (14, 0, 24.4), 'deck_g', ln=2), box(15, 11, 8, (28, -6, 25), 'woodl', ln=2), box(12, 12, 7, (12, 5, 25), 'ammo', ln=2), box(17, 9, 9, (-10, -4, 25), 'tarp', ln=2)] + [box(1, 1, 5, (x, s * 23.4, 24.6), 'metal') for s in (-1, 1) for x in range(-50, 86, 14)] + [tube([(-52, s * 23.4, 29.6), (86, s * 23.4, 29.8)], .6, 4, 'metal') for s in (-1, 1)]
    for s in (-1, 1): o += [boatlet(-60, s * 27, 27), extrude([(0, 0), (22, 0), (25, 27), (2, 27)], -.9, .9, 'y', 'navy', ln=2).rot(s * 58).move(101, s * 17, 0)]                        # 벌린 뱃머리 문
    o += [box(5, 25, 16, (100, 0, 2), 'hole'), quad((102, -11, 6), (102, 11, 6), (138, 10, .6), (138, -10, .6), 'deck_g', None, None, 2)] + [beam((104, y, 6), (137, y, 1), 1, 1.4, 'navy_p') for y in (-10.6, 10.6)]
    return join(o).move(-14, 0, 0)
def boatlet(x, y, z): return join([surf(lambda u, v: ((u - .5) * 26 + x, 5 * np.sin(np.clip(u, .001, .999) * np.pi) ** .5 * np.cos(v * np.pi) + y, z - 5.4 * np.sin(v * np.pi)), 14, 8, 'cloth_w'), surf(lambda u, v: ((u - .5) * 25 + x, 4.4 * np.sin(np.clip(u, .001, .999) * np.pi) ** .5 * (v * 2 - 1) + y, z + 1.2 * np.sin(v * np.pi)), 14, 4, 'tarp', ln=2)])
def freighter(people=1):
    L, W = 262, 56; o = [hullship(L, W, 30, 'u_nk', 'deck', bow=.2, stern=.16, red=6, flare=.94, sheer=9)]
    o += [box(46, 42, 13, (-12, 0, 30), 'cloth_w', ln=2), box(38, 36, 9, (-12, 0, 43), 'cloth_w', ln=2), box(24, 30, 9, (-8, 0, 52), 'cloth_w', ln=2), box(28, 38, 1.8, (-9, 0, 61), 'cloth_w', ln=2), quad((4.3, -13, 55), (4.3, 13, 55), (4.3, 13, 59.4), (4.3, -13, 59.4), 'glassv', None, None, 1), cyl(7.4, 20, (-24, 0, 52), n=16, mat='u_nk', ln=2), cyl(7.8, 5, (-24, 0, 63), n=16, mat='blue')]
    o += [quad((x, s * 21.2, z), (x + 5, s * 21.2, z), (x + 5, s * 21.2, z + 4), (x, s * 21.2, z + 4), 'glassv', None, None, 1) for s in (-1, 1) for x, z in ((-30, 36), (-20, 36), (-10, 36), (0, 36))]
    for x in (74, 38, -66): o += [cyl(2.2, 44, (x, 0, 31), n=8, r2=1.4, mat='wood_p'), cyl(3.4, 1.4, (x, 0, 62), n=10, mat='wood_p')] + [beam((x, s * 3, 40), (x + (26 if x > 0 else -26), s * 12, 58), 1.6, 1.6, 'wood_p') for s in (-1, 1)]
    for x in (92, 56, -48, -86): o += [box(24, 26, 4, (x, 0, 31 + (3 if x > 80 else 0)), 'tarp', ln=2)]
    if people:                                                    # 흥남: 갑판을 메운 피란민
        R = np.random.default_rng(9); C = ['cloth_w', 'canvas_t', 'cloth_b', 'wood_p', 'cloth_w', 'uni_nk']; H = ['black', 'cloth_w', 'black', 'cloth_b']
        for i in range(120):
            x = R.uniform(-112, 108); y = R.uniform(-20, 20)
            if -40 < x < 16 or (x > 84 and abs(y) > 13): continue
            z = 35 if any(abs(x - q) < 12 and abs(y) < 13 for q in (92, 56, -48, -86)) else 31; z += 6 * max(0, (x - 40) / 80) ** 2; o.append(dollsm(x, y, z, C[i % 6], H[i % 4]) if i % 5 else ball(4, 3.6, 3.4, (x, y, z + 2), 8, ['bag', 'cloth_w'][i % 2], ln=2))
    o += [boatlet(-26, s * 25, 49) for s in (-1, 1)]; return join(o)
def dollsm(x, y, z, c, h): return join([lathe([(3.3, 0), (3.7, 4), (2.2, 8)], 8, (x, y, z), c, ln=2), ball(3.1, 3.1, 3.2, (x, y, z + 10), 8, 'skin'), ball(3.4, 3.4, 2.8, (x - .3, y - .3, z + 11), 8, h, half=True)])
def lcvp(men=1, ramp=1):
    L, W = 78, 28; o = [box(L - 14, W, 11, (-3, 0, 1), 'navy', ln=2), extrude([(-W / 2, 25), (W / 2, 25), (W / 2 - 3, 39), (-W / 2 + 3, 39)], 0, 11, 'z', 'navy', ln=2).warp(lambda V: V[:, [1, 0, 2]]) if False else frust(28, 36, W / 2, 1, 28, 40, W / 2 - 1, 12, 'navy', ln=2)]
    o = [frust(-36, 34, W / 2 - 2, 0, -37, 37, W / 2, 13, 'navy', top='hole', ln=2)]; o += [box(52, W - 5, 1, (8, 0, 9.4), 'deck_g')] + [box(74, 2.4, 6, (0, s * (W / 2 - 1), 11), 'navy_p', ln=2) for s in (-1, 1)] + [box(17, W, 8, (-28, 0, 10), 'navy', ln=2), box(9, 10, 8, (-25, 6, 17), 'navy_p', ln=2)] + ([box(2.4, W - 1, 17, (36.5, 0, 4), 'navy', ln=2).rot(-9, 'y', (36.5, 0, 4))] if ramp else [])
    if men: o += [crew(x, y, 9, 'uni_us', 'us_p') for x in (-9, 3, 15, 26) for y in (-7, 7)] + [crew(-27, 6, 17, 'uni_us', 'us_p')]
    return join(o)
def rubber(men=1):
    L, W = 52, 23; path = [(-L / 2 + 6, -W / 2 + 4, 4.4), (8, -W / 2 + 4, 4.4), (17, -W / 2 + 6, 5), (L / 2 - 3, 0, 6.4), (17, W / 2 - 6, 5), (8, W / 2 - 4, 4.4), (-L / 2 + 6, W / 2 - 4, 4.4), (-L / 2 + 2, 0, 4.4), (-L / 2 + 6, -W / 2 + 4, 4.4)]; o = [tube(path, 4.0, 8, 'rubber', ln=2), box(36, 14, 1, (-2, 0, 2.4), 'trackin')] + [box(4, 14, 3, (x, 0, 3), 'rubber', ln=2) for x in (-9, 6)]
    if men: o += [crew(x, s * 8, 6, 'uni_us', 'us_p') for x in (-13, 0, 12) for s in (-1, 1)] + [beam((x + 3, s * 10, 14), (x + 9, s * 20, 1), 1.3, 1.3, 'wood_p') for x in (-13, 0, 12) for s in (-1, 1)] + [box(5, 2, 4, (x + 9.4, s * 20.4, 0), 'wood_p') for x in (-13, 0, 12) for s in (-1, 1)]
    return join(o)
def ferry(men=1):
    import props_war; b = props_war.boat(74, 27, 11); o = [b if isinstance(b, Mesh) else b[0]]
    if men: o += [crew(-24, 0, 8, 'cloth_w', hat='cloth_w', arms=1), beam((-20, 5, 24), (-42, 18, 1), 1.5, 1.5, 'wood_p')] + [crew(x, y, 6, c, hat=h) for x, y, c, h in ((-8, 5, 'cloth_w', 'black'), (2, -5, 'cloth_b', 'cloth_w'), (13, 5, 'canvas_t', 'black'), (20, -3, 'cloth_w', 'black'))] + [ball(5, 5, 4.4, (6, 5, 10), 9, 'bag', ln=2)]
    return join(o)
# ───────── 비행기 ─────────
def wingpair(x0, x1, X0, X1, y0, Y, z, Z, th, m, tip=None):
    """앞뒤 x0..x1(뿌리) → X0..X1(끝), 반폭 y0..Y"""
    o = []
    for s in (-1, 1):
        g = mesh.newgrp(); A = [(x0, s * y0, z), (x1, s * y0, z), (X1, s * Y, Z), (X0, s * Y, Z)]; t = [th, th, th * .5, th * .5]; T = [(p[0], p[1], p[2] + q) for p, q in zip(A, t)]; o += [quad(*T, m, None, g, 2), quad(*A, m, None, g, 2)] + [quad(A[i], A[(i + 1) % 4], T[(i + 1) % 4], T[i], m, None, g, 2) for i in range(4)]
        if tip: o.append(tip(s))
    return join(o)
def fuse(prof, m, n=16, sq=1.0): 
    """prof: (x, 반폭, 반높이, z)"""
    V = []; t = np.arange(n) / n * 2 * np.pi
    for x, w, h, z in prof: V.append(np.stack([np.full(n, float(x)), np.sign(np.cos(t)) * np.abs(np.cos(t)) ** sq * w, z + np.sin(t) * h], 1))
    F = [];
    for i in range(len(prof) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F += [[a, b, b + n], [a, b + n, a + n]]
    V = np.vstack(V); return Mesh(V, F, m, None, True, V[:, :2], 2)
def roundel(x, y, z, r=5.4): return join([cyl(r, .5, (x, y, z), n=16, mat='navy_mk', cap='navy_mk', ln=0), star((x, y, z + .5), r * .94, (0, 1, 0), (-1, 0, 0)), box(r * .7, r * 3.4, .4, (x, y, z), 'star', ln=0)])
mat('navy_mk', '#141d33 #1f2d4c #2d4068 #46608e #6f8ab4', None)
def prop(x, z, r): return join([cyl(r, .5, (x, 0, z), 'x', 20, mat='propd', cap='propd', ln=0)])
mat('roofc', '#2b2f33 #43494d #5d6467 #7a8180 #9ca29d', lambda u, v, P, N: np.where(np.floor(P[:, 0]) % 14 == 0, -.9, np.where(np.floor(P[:, 0]) % 14 == 1, .5, 0)) + t_panel(u, v, P, N) * .8); mat('propd', '#8c908c #a3a7a2 #b9bcb6 #cfd1cb #e4e5df', None, noout=1)
def taeguk(x, y, z, r=5.8):
    t = np.arange(18) / 18 * 6.2832; g = mesh.newgrp(); f = lambda a: [(x - np.cos(q) * r, y + np.sin(q) * r, z + .5) for q in a]; up = np.linspace(-np.pi / 2, np.pi / 2, 10); lo = np.linspace(np.pi / 2, np.pi * 1.5, 10); w = [(x + np.sin(k * np.pi) * r * -.42 * (1 if k < 1 else 1), y - r + k * r, z + .5) for k in np.linspace(2, 0, 9)]; A = f(up); B = f(lo)
    return join([box(r * .8, r * 3.3, .3, (x, y, z), 'star', ln=0), Mesh(A + [(x, y, z + .5)], [[i, i + 1, 10] for i in range(9)], 'red', g, False, None, 0), Mesh(B + [(x, y, z + .5)], [[i, i + 1, 10] for i in range(9)], 'blue', g, False, None, 0), cyl(r * .5, .4, (x - .4, y - r * .48, z + .4), n=10, mat='red', cap='red', ln=0), cyl(r * .5, .4, (x + .4, y + r * .48, z + .4), n=10, mat='blue', cap='blue', ln=0)])
def f51(rok=0):
    m = 'silver'; o = [fuse([(47, 2, 2, 11), (43, 5.4, 5.4, 11), (30, 6.8, 7.2, 11), (8, 7, 8.2, 11.4), (-12, 5.8, 7, 12), (-34, 3, 4, 13), (-46, 1.2, 2.4, 14)], m), wingpair(-9, 19, -4, 9, 5, 54, 6, 11, 3, m), wingpair(-46, -34, -44, -36.5, 1, 19, 14, 14.6, 1.8, m)]
    o += [extrude([(-47, 14), (-33, 15), (-39, 27), (-46, 27)], -1, 1, 'y', 'yellow', ln=2), ball(12, 4.8, 5.6, (0, 0, 18), 12, 'glassv', ln=2), ball(4, 3.6, 3.4, (2, 0, 19), 8, 'us_p'), cyl(5.5, 3, (40, 0, 11), 'x', 14, mat='yellow', ln=2), cyl(3.6, 5, (43, 0, 11), 'x', 10, r2=.8, mat='red', ln=2), box(24, 6, 5, (-9, 0, 1.6), m, ln=2), quad((42, -4.2, 16.6), (42, 4.2, 16.6), (10, 5, 19.6), (10, -5, 19.6), 'us_p', None, None, 0)]
    for s in (-1, 1): o += [(taeguk if rok else roundel)(4, s * 33, 11.0), cyl(3, 16, (2, s * 20, 4), 'x', 9, r2=1.6, mat='us_p', ln=2)] + [cyl(1.1, 13, (3, s * y, 5.6), 'x', 6, mat='ammo') for y in (27, 31)] + [cyl(.9, 5, (17 - .1 * y, s * y, 9), 'x', 6, mat='metal_d') for y in (13, 16)]
    return join(o)
def f4u():
    m = 'sea_b'; o = [fuse([(46, 7, 7, 12), (40, 8.4, 8.6, 12), (24, 8.4, 9, 12), (0, 7.2, 8.4, 12.6), (-22, 4.6, 5.6, 13.6), (-46, 1.4, 2.6, 15)], m), cyl(6.8, 1, (45.6, 0, 12), 'x', 16, mat='hole', cap='hole')]
    for s in (-1, 1):                                             # 갈매기 날개
        g = mesh.newgrp(); y0, y1, y2 = 7, 21, 56; z0, z1, z2 = 10, 4, 13; st = [((-12, 17), y0, z0, 3.4), ((-11, 16), y1, z1, 3.2), ((-6, 8), y2, z2, 1.5)]
        for (a, b) in zip(st[:-1], st[1:]):
            A = [(a[0][0], s * a[1], a[2]), (a[0][1], s * a[1], a[2]), (b[0][1], s * b[1], b[2]), (b[0][0], s * b[1], b[2])]; T = [(p[0], p[1], p[2] + q) for p, q in zip(A, (a[3], a[3], b[3], b[3]))]; o += [quad(*T, m, None, g, 2), quad(*A, m, None, g, 2)] + [quad(A[i], A[(i + 1) % 4], T[(i + 1) % 4], T[i], m, None, g, 2) for i in (0, 1, 2, 3)]
        o += [roundel(1, s * 38, 11.4), cyl(3, 16, (0, s * 17, .6), 'x', 9, r2=1.6, mat='us_p', ln=2)] + [cyl(1.1, 13, (0, s * y, 4.6), 'x', 6, mat='ammo') for y in (27, 32)]
    o += [wingpair(-45, -33, -43, -36, 1, 21, 15, 15.4, 1.8, m), extrude([(-47, 15), (-32, 17), (-38, 30), (-46, 30)], -1, 1, 'y', m, ln=2), ball(9, 4.6, 5.4, (-6, 0, 20), 12, 'glassv', ln=2), ball(4, 3.6, 3.4, (-5, 0, 21), 8, 'us_p'), cyl(2.6, 6, (46, 0, 12), 'x', 9, r2=.8, mat='metal', ln=2)]; return join(o)
def c47():
    m = 'silver'; o = [fuse([(66, 2.4, 2.4, 13), (61, 7, 7, 13.4), (48, 9.6, 10.4, 14), (0, 10, 10.8, 14), (-32, 8, 9, 15), (-66, 2, 3.4, 18)], m, 18), wingpair(-12, 19, -12, 2, 8, 88, 8, 14, 3.6, m), wingpair(-66, -50, -65, -55, 1.6, 30, 18, 18.6, 2, m), extrude([(-70, 18), (-49, 22), (-58, 41), (-68, 41)], -1.2, 1.2, 'y', m, ln=2)]
    for s in (-1, 1): o += [cyl(7, 26, (3, s * 27, 11), 'x', 14, r2=6.4, mat=m, ln=2), cyl(6.4, 1, (28.6, s * 27, 11), 'x', 14, mat='hole', cap='hole'), cyl(2.2, 5, (29, s * 27, 11), 'x', 8, r2=.7, mat='metal', ln=2), roundel(-1, s * 62, 14.6, 6.4)] + [quad((x, s * 10.1, 15), (x + 5, s * 10.1, 15), (x + 5, s * 9.4, 19), (x, s * 9.4, 19), 'glassv', None, None, 0) for x in range(-20, 38, 10)] + [box(3.6, 26, .6, (-6 + 5 * i, s * 78, 14.6), ['star', 'hole'][i % 2], ln=0) for i in range(0)]
    o += [quad((60, -5.4, 18), (60, 5.4, 18), (51, 6.4, 23.4), (51, -6.4, 23.4), 'glassv', None, None, 1)]; return join(o)
EXP = dict(ground=False, wdirs=0)
veh('mika_loco', loco, None, size=(132, 38, 50), cell=192, dirs=8, wdirs=8); veh('rail_tender', tender, None, size=(82, 36, 40), cell=160, dirs=8, wdirs=0); veh('rail_box', boxcar, None, size=(122, 38, 46), cell=176, dirs=8, wdirs=8); veh('rail_refugee', lambda: boxcar('car_r', 1), None, size=(122, 38, 62), cell=192, dirs=8, wdirs=0); veh('rail_flat', lambda: flatcar('cargo'), None, size=(122, 38, 34), cell=176, dirs=8, wdirs=0); veh('rail_coach', coach, None, size=(138, 38, 48), cell=192, dirs=8, wdirs=8)
SEA = dict(ground=False, wdirs=0)
veh('lst', lst, None, size=(230, 52, 60), cell=304, dirs=8, **SEA); veh('freighter', freighter, None, size=(262, 56, 66), cell=336, dirs=8, **SEA); veh('landing_craft', lcvp, None, size=(76, 28, 24), cell=112, dirs=32, **SEA); veh('rubber_boat', rubber, None, size=(52, 23, 16), cell=88, dirs=16, **SEA); veh('ferry', ferry, None, size=(74, 27, 26), cell=112, dirs=16, **SEA)
# 사람이 내린 뒤의 빈 배: 노는 배 안에 눕혀 두고, 상륙정은 앞문을 내리고, 나룻배에는 사공만 남는다
def rubber_e(): return join([rubber(0)] + [beam((-15, y, 6.4), (15, y + 1.6, 7), 1.3, 1.3, 'wood_p') for y in (-4, 3)] + [box(5, 2.4, 1.4, (x, y, 6.6), 'wood_p') for x, y in ((16.6, -2.2), (16.6, 4.8))])
def lcvp_e(): m = lcvp(0, 0); return join([m, box(20, 23, 2, (46, 0, .4), 'navy', top='deck_g', ln=2).rot(4, 'y', (37, 0, 1))])
def ferry_e(): import props_war; b = props_war.boat(74, 27, 11); return join([b if isinstance(b, Mesh) else b[0], crew(-24, 0, 8, 'cloth_w', hat='cloth_w', arms=1), beam((-20, 5, 24), (-42, 18, 1), 1.5, 1.5, 'wood_p')])
veh('rubber_boat_empty', rubber_e, None, size=(52, 23, 10), cell=88, dirs=16, **(SEA | {'wdirs': 4})); veh('landing_craft_empty', lcvp_e, None, size=(86, 28, 20), cell=128, dirs=32, **(SEA | {'wdirs': 4})); veh('ferry_empty', ferry_e, None, size=(74, 27, 26), cell=112, dirs=16, **(SEA | {'wdirs': 4}))
veh('f51', f51, None, size=(94, 108, 28), cell=144, **EXP); veh('f51_rok', lambda: f51(1), None, size=(94, 108, 28), cell=144, **EXP); veh('f4u', f4u, None, size=(94, 112, 30), cell=144, **EXP); veh('c47', c47, None, size=(136, 176, 42), cell=216, dirs=16, **EXP)
