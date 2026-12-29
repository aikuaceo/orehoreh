# 군함과 화물선 갑판의 소품, 동굴 진지 입구. 갑판 바닥은 ground/paint.js 의 다리 kind:'deck'
import numpy as np, mats, mesh, veh as VM, veh3; from veh4 import gun_base, gun_top
from mesh import *
from kit import *
from reg import add
R_ = np.random.default_rng
mats.mat('shipw', '#6d6a63 #938f85 #bdb9ac #d9d6c9 #eeece0', lambda u, v, P, N: np.where(mesh.noise3(P, .06, 9) > .5, -.7, 0) + np.where((mats.h2(np.floor(u / 2), np.zeros(len(u)), 4) > .9) & (v % 26 > 12), -.8, 0))
mats.mat('buff', '#6b4b22 #916a32 #b98f4b #d6b06c #ecd096', None); mats.mat('lens', '#8a7a3e #c9b560 #f3e59a #fff6c8 #fffdf0', None, flat=1)
mats.mat('hullk', '#16171b #222429 #33363c #4a4e54 #696e72', None)
def rail(x0, x1, y0, y1, z, h=9, m='steel', step=14, open_=()):
    """네모 둘레 난간: 기둥과 줄 두 가닥"""
    o = []; C = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4):
        if i in open_: continue
        (ax, ay), (bx, by) = C[i], C[(i + 1) % 4]; n = max(1, round(np.hypot(bx - ax, by - ay) / step))
        o += [cyl(.7, h, (ax + (bx - ax) * k / n, ay + (by - ay) * k / n, z), n=4, mat=m, ln=0) for k in range(n + 1)] + [beam((ax, ay, z + h * q), (bx, by, z + h * q), .9, .9, m, ln=0) for q in (.5, 1)]
    return join(o)
def port(x, y, z, r=2.8): return join([cyl(r + 1, .8, (x, y, z), 'y', 12, mat='brass', ln=1), cyl(r, .8, (x, y + .8, z), 'y', 12, mat='glass_d', cap='glass_d', ln=0)])
def ring(x, y, z, r=4.2): t = np.linspace(0, 2 * np.pi, 13); return join([tube([(x + np.cos(q) * r, y, z + np.sin(q) * r) for q in t[i:i + 2]], 1.5, 5, 'cloth_r' if i % 3 == 0 else 'white', ln=0) for i in range(12)])
def ladder(x, y, z0, z1, w=7): return join([beam((x + s * w / 2, y, z0), (x + s * w / 2, y, z1), 1, 1, 'steel', ln=0) for s in (-1, 1)] + [beam((x - w / 2, y, z), (x + w / 2, y, z), .9, .9, 'steel', ln=0) for z in np.arange(z0 + 3, z1, 4.5)])
def door(x, y, z, w=9, h=19, m='navy_p'): return join([box(w + 2.4, 1.2, h + 2.4, (x, y, z), 'metal_d', ln=1), box(w, 1.2, h, (x, y + 1.2, z + 1), m, ln=1), cyl(1.1, 1, (x + w * .3, y + 2.4, z + h * .5), 'y', 6, mat='brass', ln=0)])
def windows(x0, x1, y, z, h, n, m='glassv'): w = (x1 - x0) / n; return join([box(w - 2, .8, h, (x0 + w * (i + .5), y, z), m, ln=1) for i in range(n)])
def lamp(x, y, z, a=0, r=4): return join([cyl(1, 5, (x, y, z), n=6, mat='metal'), cyl(r, 6, (x - 3, y, z + 7), 'x', 12, mat='navy_p', cap='lens').rot(a, 'z', (x, y, 0))])

# ── 3인치 함포: 받침 + 포신(+x 쪽) ──
def gun(a, crew=0): return gun_base() + gun_top().rot(a)
for sfx, a in (('', -45), ('_e', 0), ('_s', 90), ('_w', 180), ('_n', -90)): add('ship_gun' + sfx, lambda a=a: gun(a), foot=22, h=34, hp=900, broken='ship_gun_broken')
add('ship_gun_broken', lambda: (gun_base() + gun_top(-22).rot(-30).rot(9, 'x').move(2, 3, -3), dict(burn=.95)), foot=22, h=26, hp=0)

# ── 군함 조타실 ──
def house():
    o = [box(108, 58, 25, (0, 0, 0), 'navy', ln=2), box(111, 61, 1.6, (0, 0, 25), 'deck_g', ln=2), box(78, 44, 21, (3, -3, 26.6), 'navy', ln=2), box(81, 48, 1.6, (3, -2, 47.6), 'deck_g', ln=2)]
    o += [door(-36, 29, 0), door(33, 29, 0)] + [port(x, 29, 14) for x in (-17, -4, 9)] + [ring(50, 29.6, 14)] + [windows(-34, 40, 19, 34.5, 8.5, 7), box(76, 1.6, 1.4, (3, 19.6, 44.4), 'navy_p', ln=0)]
    o += [rail(-54, 54, -29, 29, 26.6, 9, open_=(0,))] + [quad((-34, 21, 49), (40, 21, 49), (41, 22.4, 58), (-35, 22.4, 58), 'canvas_t', None, None, 2), quad((-35, 21, 49), (-35, -24, 49), (-36, -25, 58), (-36, 22, 58), 'canvas_t', None, None, 2), quad((41, 21, 49), (41, -24, 49), (42, -25, 58), (42, 22, 58), 'canvas_t', None, None, 2)]
    o += [cyl(3.2, 11, (2, 8, 49), n=10, mat='navy_p', ln=2), ball(4, 4, 3.2, (2, 8, 61), 10, 'brass'), box(12, 9, 8, (20, 2, 49), 'navy_p', ln=2), box(9, 6, 9, (-18, 4, 49), 'woodl', ln=2), lamp(34, 12, 49, -60), lamp(-28, 12, 49, -120), ladder(46, 29.8, 0, 26)]
    return join(o)
def house_b():                                              # 화물선 선실: 바랜 흰 칠, 녹물, 황토색 굴뚝
    o = [box(112, 60, 27, (0, 0, 0), 'shipw', ln=2), box(115, 63, 1.8, (0, 0, 27), 'deck', ln=2), box(70, 40, 20, (-8, -5, 28.8), 'shipw', ln=2), box(74, 44, 1.6, (-8, -4, 48.8), 'deck', ln=2)]
    o += [door(-40, 30, 0, m='wood_p'), door(12, 30, 0, m='wood_p')] + [port(x, 30, 15) for x in (-25, -12, 30, 43)] + [windows(-40, 24, 15, 36, 8, 5), rail(-56, 56, -30, 30, 28.8, 9, 'white', open_=(0,))]
    o += [lathe([(11, 0), (10.4, 26), (10.8, 27)], 18, (40, -6, 28.8), 'buff', ln=2), cyl(11, 7, (40, -6, 55.8), n=18, mat='hullk', cap='hole', ln=2), cyl(3, 12, (24, 4, 28.8), n=10, mat='shipw'), ball(4.6, 4.6, 4, (24, 6, 42), 10, 'shipw'), cyl(1.1, 34, (-30, -10, 50), n=6, mat='wood_p'), beam((-30, -18, 72), (-30, -2, 72), 1, 1, 'wood_p'), box(10, 7, 6, (-14, -2, 50.4), 'tarp', ln=2)]
    return join(o)
add('ship_house', lambda: house(), foot=(108, 60), h=62, hp=2400, broken='ship_house_broken'); add('ship_house_b', lambda: house_b(), foot=(112, 62), h=62, hp=2000, broken='ship_house_b_broken')
add('ship_house_broken', lambda: (house().rot(2, 'x'), dict(burn=.85)), foot=(108, 60), h=58, hp=0); add('ship_house_b_broken', lambda: (house_b().rot(2, 'x'), dict(burn=.9)), foot=(112, 62), h=58, hp=0)

# ── 돛대, 굴뚝, 탐조등, 구명정, 화물창 … ──
def flagm(x, y, z, w=22, h=15):                              # 바람에 날리는 태극기(깃대 소품의 것을 작게 다시 만든다)
    o = [surf(lambda u, v: (x - u * w, y + np.sin(u * 5) * 1.2, z + (v - .5) * h - u * 2 + np.sin(u * 5 + 1) * .8), 10, 6, 'white', ln=2)]
    for q, m, s in ((0, 'red', 1), (1, 'blue', -1)): o.append(surf(lambda u, v, s=s: (x - w * .5 + np.cos(u * np.pi) * 3.9 * v, y + 1.6 + 0 * u, z - 1 + s * np.sin(u * np.pi) * 3.9 * v), 10, 3, m, ln=0))
    o += [box(3, .8, .9, (x - w * .5 + a * 7.4, y + 1.8, z - 1 + b * 4.6 + k * 1.6), 'black', ln=0).rot(a * b * 32, 'y', (x - w * .5 + a * 7.4, y, z - 1 + b * 4.6)) for a in (-1, 1) for b in (-1, 1) for k in (-1, 0, 1)]
    return join(o)
def mast(f=1):
    o = [cyl(2.6, 104, (0, 0, 0), n=10, r2=1.4, mat='navy_p', ln=2)] + [beam((s * 15, 11, 0), (0, 0, 66), 2, 2, 'navy_p', ln=2) for s in (-1, 1)] + [box(18, 13, 2, (0, 0, 66), 'navy_p', ln=2), rail(-9, 9, -6.5, 6.5, 68, 7), beam((-24, 0, 84), (24, 0, 84), 1.6, 1.6, 'navy_p', ln=2), beam((-15, 0, 94), (15, 0, 94), 1.2, 1.2, 'navy_p', ln=2), ball(2.2, 2.2, 2.2, (0, 0, 105), 8, 'brass'), cyl(4, 5, (0, 3, 74), 'y', 10, mat='metal', cap='lens')]
    o += [tube([(s * 23, 0, 84), (s * 15, 6, 40), (s * 11, 8, 2)], .5, 4, 'rope', ln=0) for s in (-1, 1)]; return join(o + ([flagm(-1, 1, 96)] if f else []))
def derrick():                                              # 화물선 짐 돛대와 붐 두 개
    o = [cyl(3.2, 92, (0, 0, 0), n=10, r2=2, mat='buff', ln=2), box(12, 12, 5, (0, 0, 0), 'hullk', ln=2), beam((0, 0, 10), (52, 10, 62), 2.4, 2.4, 'buff', ln=2), beam((0, 0, 10), (-50, 12, 58), 2.4, 2.4, 'buff', ln=2), beam((-14, 0, 84), (14, 0, 84), 2, 2, 'buff', ln=2)]
    o += [tube([(s * 1, 0, 90), (s * 51, 11, 61)], .5, 4, 'rope', ln=0) for s in (-1, 1)] + [tube([(52, 10, 61), (52, 10, 22)], .5, 4, 'rope', ln=0), box(3, 3, 5, (52, 10, 18), 'metal', ln=2), cyl(5, 12, (13, 12, 4), 'x', 10, mat='metal_d', ln=2), box(15, 9, 4, (18, 12, 0), 'hullk', ln=2)]; return join(o)
def funnel(m='navy_p', cap='hullk', band=None):
    o = [lathe([(16, 0), (15, 34), (15.4, 36)], 24, (0, 0, 0), m, ln=2).scale(1.18, .86, 1), lathe([(15.6, 36), (15.2, 45), (13, 45), (12, 40)], 24, (0, 0, 0), cap, ln=2).scale(1.18, .86, 1), cyl(12, .6, (0, 0, 41), n=20, mat='hole', cap='hole', ln=0).scale(1.18, .86, 1), cyl(1.6, 46, (17, 9, 0), n=8, mat='brass'), lathe([(3.6, 0), (3.6, 14)], 10, (-20, 10, 0), m, ln=2), ball(5.4, 5.4, 4.6, (-20, 12, 16), 10, m), cyl(3.6, .8, (-20, 17, 16), 'y', 10, mat='red', cap='red', ln=0)]
    if band: o.append(lathe([(15.7, 24), (15.5, 31)], 24, (0, 0, 0), band, ln=0).scale(1.185, .866, 1))
    return join(o)
def searchlight(a=-52):
    d = join([cyl(11.5, 13, (-7, 0, 26), 'x', 22, mat='navy_p', ln=2), cyl(12.4, 2.2, (5.4, 0, 26), 'x', 22, mat='metal', cap='lens', ln=2), ball(4, 10.6, 10.6, (-7, 0, 26), 14, 'navy_p')] + [cyl(.8, 23, (7.7, y, 14.5), n=4, mat='metal', ln=0) for y in (-4.6, 4.6)]).rot(-10, 'y', (0, 0, 26)); d += join([box(4, 2.6, 21, (0, s * 13.6, 9), 'metal', ln=2) for s in (-1, 1)] + [box(6, 30, 3, (0, 0, 8), 'metal', ln=2), box(5, 3, 7, (-6, 16, 24), 'brass', ln=2)])
    return join([cyl(10, 3, (0, 0, 0), n=16, mat='metal_d', ln=2), cyl(4, 8, (0, 0, 2), n=10, mat='metal', ln=2)]) + d.rot(a)
def lifeboat(cover=1):
    L, W, H = 62, 21, 13; hw = lambda u: W / 2 * np.sin(np.clip(u, .002, .998) * np.pi) ** .55; o = [surf(lambda u, v: ((u - .5) * L, hw(u) * np.cos(v * np.pi), 5 + H + 2.5 * np.abs(u * 2 - 1) ** 2.4 - H * np.sin(v * np.pi) ** .8), 26, 12, 'white', ln=2)]
    top = lambda u: 5 + H + 2.5 * np.abs(u * 2 - 1) ** 2.4
    o.append(surf(lambda u, v: ((u - .5) * (L - 2), hw(u) * .96 * (v * 2 - 1), top(u) + (3.4 * np.sin(v * np.pi) if cover else -2 - 5 * np.sin(v * np.pi))), 26, 8, 'canvas_t' if cover else 'wood', ln=2)); o += [tube([((u - .5) * L, s * hw(u), top(u)) for u in np.linspace(.01, .99, 17)], .9, 5, 'cloth_b' if cover else 'wood_p', ln=0) for s in (-1, 1)]
    o += [box(4, 19, 7, (x, 0, 0), 'metal', ln=2) for x in (-18, 18)] + ([tube([(x, -10.6, 17), (x, 0, 22), (x, 10.6, 17)], .7, 4, 'rope', ln=0) for x in (-14, 0, 14)] if cover else [box(3, 17, 1.4, (x, 0, 15), 'woodl', ln=2) for x in (-13, 0, 13)]); return join(o)
def davits(): return join([tube([(x, -13, 0), (x, -14, 20), (x, -10, 30), (x, 0, 33)], 1.6, 7, 'navy_p', ln=2) for x in (-24, 24)] + [tube([(x, 0, 33), (x, 0, 20)], .5, 4, 'rope', ln=0) for x in (-24, 24)])
def hatch(brk=0):
    W, H = 84, 52; r = R_(4); o = [box(W, H, 9, (0, 0, 0), 'hullk', ln=2)]
    if not brk: o += [surf(lambda u, v: ((u - .5) * (W + 1), (v - .5) * (H + 1), 9.2 + 2.6 * np.sin(u * np.pi) ** .4 * np.sin(v * np.pi) ** .4 + .5 * np.sin(u * 19) * np.sin(v * np.pi)), 24, 14, 'canvas_t', ln=2)] + [beam((x, -H / 2 - .6, 9.6), (x, H / 2 + .6, 9.6), 2, 1.2, 'wood_p', ln=1).warp(lambda V: V + np.stack([0 * V[:, 0], 0 * V[:, 0], 2.6 * np.cos(np.clip(V[:, 1] / (H / 2), -1, 1) * np.pi / 2) ** .5], 1)) for x in (-27, 0, 27)] + [box(3, 2, 3.4, (x, H / 2 + 1, 3), 'woodl', ln=2) for x in range(-36, 40, 12)]
    else: o += [box(W - 8, H - 8, .6, (0, 0, 9), 'hole', ln=0)] + [box(r.uniform(26, 50), 7, 2, (0, 0, 0), 'char_v', ln=2).rot(r.uniform(-9, 9), 'y').rot(r.uniform(-24, 24)).move(r.uniform(-20, 20), r.uniform(-18, 18), 9 + r.uniform(0, 3)) for _ in range(8)] + [ball(3, 3, 2, (r.uniform(-24, 24), r.uniform(-14, 14), 10), 7, 'ember') for _ in range(7)]
    return join(o)
def cowl(x, y, h=16, r=4.4, a=70, m='shipw'): return join([cyl(r * .8, h, (x, y, 0), n=12, mat=m, ln=2), join([ball(r * 1.35, r * 1.35, r * 1.35, (0, 0, 0), 12, m), cyl(r * 1.25, 2.4, (r * .5, 0, 0), 'x', 14, mat=m, cap='red', ln=2)]).rot(-14, 'y').rot(a).move(x, y, h + r * .6)])
def dcrack(): return join([box(38, 13, 3, (0, 0, 0), 'metal', ln=2)] + [cyl(5.6, 9, (x, -4.5, 8.4), 'y', 14, mat='drab_s', cap='metal_d', ln=2) for x in (-13, 0, 13)] + [beam((s * 19, y, 0), (s * 19, y, 17), 1.4, 1.4, 'metal', ln=2) for s in (-1, 1) for y in (-5, 6)] + [beam((-19, 6, 15), (19, 6, 15), 1.2, 1.2, 'metal', ln=2)])
def ship_mg(a=-70): return join([lathe([(8, 0), (4, 3), (3, 15)], 12, (0, 0, 0), 'navy_p', ln=2)]) + join([box(15, 5, 6, (0, 0, 17), 'metal_d', ln=2), cyl(1.7, 17, (7, 0, 20), 'x', 8, mat='metal', ln=2), cyl(1, 6, (24, 0, 20), 'x', 6, mat='metal_d', ln=2), box(7, 4, 7, (1, -5, 15), 'ammo', ln=2), quad((6, -12, 13), (6, 12, 13), (3, 10, 29), (3, -10, 29), 'navy_p', None, None, 2), box(4, 10, 1.4, (-9, 0, 20), 'metal', ln=2)]).rot(a)
S = lambda id, fn, foot, h, hp=None, **k: add(id, (lambda: (fn(), k['o'])) if 'o' in k else fn, foot=foot, h=h, hp=hp, broken=k.get('broken'))
S('ship_mast', mast, 6, 104, 900); S('ship_mast_b', derrick, 8, 92, 900); S('ship_funnel', lambda: funnel(), 17, 46, 1200); S('ship_funnel_b', lambda: funnel('buff', 'hullk', 'cloth_r'), 17, 46, 1200)
S('searchlight', lambda: searchlight(26), 12, 38, 160, broken='searchlight_broken'); S('searchlight_w', lambda: searchlight(154), 12, 38, 160, broken='searchlight_broken'); S('searchlight_n', lambda: searchlight(-58), 12, 38, 160, broken='searchlight_broken'); S('searchlight_broken', lambda: searchlight(-60).rot(24, 'x').move(0, 2, 0), 12, 26, 0, o=dict(burn=.9))
S('lifeboat', lambda: lifeboat() + davits(), (62, 22), 30, 200, broken='lifeboat_broken'); S('lifeboat_open', lambda: lifeboat(0), (62, 22), 20, 200, broken='lifeboat_broken'); S('lifeboat_broken', lambda: lifeboat(0).rot(-13, 'x').rot(8), (62, 22), 18, 0, o=dict(burn=.85))
S('hatch', hatch, (86, 54), 12, 700, broken='hatch_broken'); S('hatch_broken', lambda: hatch(1), (86, 54), 12, 0, o=dict(burn=.5))
S('vent', lambda: cowl(-7, -2, 19, 4.8, 60, 'navy_p') + cowl(8, 4, 13, 4.2, 100, 'navy_p'), (26, 14), 26, 220); S('vent_b', lambda: cowl(-7, -2, 19, 4.8, 60) + cowl(8, 4, 13, 4.2, 100), (26, 14), 26, 220)
S('capstan', lambda: join([cyl(9, 3, (0, 0, 0), n=18, mat='metal_d', ln=2), lathe([(6.4, 0), (4.6, 5), (4.6, 9), (6.8, 13), (6.2, 15)], 16, (0, 0, 3), 'steel', ln=2), tube([(np.cos(t) * 5.4, np.sin(t) * 5.4, 8 + t * .2) for t in np.linspace(0, 12.5, 30)], .9, 5, 'rope', ln=0)]), 9, 18, 500)
S('rope_coil', lambda: join([tube([(np.cos(t) * r, np.sin(t) * r, 1.2 + k * 2) for t in np.linspace(0, 2 * np.pi, 20)], 1.5, 6, 'rope', ln=0) for k, r in ((0, 10), (0, 7), (1, 9), (1, 6), (2, 8))]), 10, 7, 60)
S('depth_rack', dcrack, (40, 16), 18, 120); S('ship_mg', ship_mg, 10, 30, 300, broken='ship_mg_broken'); S('ship_mg_broken', lambda: ship_mg(-20).rot(18, 'x'), 10, 24, 0, o=dict(burn=.95))

# ── 산비탈의 동굴 진지 입구(1951년 가을 고지전) ──
def cave(brk=0, seed=3):
    r = R_(seed); o = []; f = lambda u, v: ((u - .5) * 92, -26 + 34 * v, 41 * np.sin(np.clip(u, 0, 1) * np.pi) ** .62 * np.cos(np.clip(v, 0, 1) * np.pi / 2) ** .55 * (1 + .07 * np.sin(u * 17) + .05 * np.sin(v * 13 + u * 9)))
    o.append(surf(f, 40, 20, 'soil', ln=1)); o += [mesh.rockmesh(r.uniform(5, 10), r.uniform(4, 7), r.uniform(4, 8), (x + r.uniform(-3, 3), 6 + r.uniform(-3, 4), z), 'rock_w', int(r.integers(999)), 7, 10) for x, z in ((-39, 0), (-30, 3), (31, 2), (40, 0), (-26, 15), (27, 16), (-15, 31), (17, 30), (2, 35))]
    if not brk:
        o += [quad((-14, 9.4, 0), (14, 9.4, 0), (12, 7.4, 23), (-12, 7.4, 23), 'hole', None, None, 0), box(5, 6, 25, (-15.6, 9, 0), 'wood_p', taper=(.9, .9), ln=2), box(5, 6, 25, (15.6, 9, 0), 'wood_p', taper=(.9, .9), ln=2)] + [cyl(3.1, 42, (-21, 9.5 - k * 5.4, 27.4 + k * 1.6), 'x', 9, mat='bark', cap='cut', ln=2) for k in range(3)] + [quad((-9.5, 8.6, 1), (-2, 8.6, 1), (-3, 7.7, 11), (-8.6, 7.7, 11), 'black', None, None, 0)]
        o += [box(13, 7, 6, (x, y, z), 'bag', taper=(.86, .8), ln=2) for x, y, z in ((-27, 15, 0), (-22, 17, 5.4), (28, 15, 0), (23, 17, 5.4), (-31, 13, 9), (32, 13, 9))]
    else: o += [mesh.rockmesh(r.uniform(5, 9), r.uniform(4, 7), r.uniform(4, 7), (r.uniform(-20, 20), 10 + r.uniform(-2, 6), r.uniform(0, 14)), 'soil_d' if i % 2 else 'rock_w', int(r.integers(999)), 7, 10) for i in range(13)] + [cyl(3, 34, (0, 0, 0), 'x', 9, mat='bark', cap='cut', ln=2).rot(a).rot(b, 'y').move(x, 13, z) for a, b, x, z in ((18, -24, -18, 4), (-26, 12, -9, 14), (8, 32, 4, 20))]
    return join(o)
for sf, sn in (('', 0), ('_snow', .7)): add('cave' + sf, lambda sn=sn: (cave(), dict(snow=sn)), foot=(84, 30), h=40, hp=1600, broken='cave_broken' + sf); add('cave_broken' + sf, lambda sn=sn: (cave(1), dict(snow=sn)), foot=(84, 30), h=34, hp=0)
