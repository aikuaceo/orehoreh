# 탈것 모형 둘째 묶음: 경전차·중전차·자주포·대공포차·트럭·지프·야포·달구지
from veh import *
import props_build
W2 = lambda x, z, r, y, s, m='us_p', w=4.2: wheel(x, z, r, y, s, m, w=w, hub=.26, rim=.60)
# ── M24 ──
def m24_hull():
    m = 'us'; o = [tracks(18.6, 11, [-26, -13.5, -1, 11.5, 24], 6.2, (33.5, 12, 5.4), (-34.5, 11.4, 5.0), 'us_p')]
    o += [box(72, 28, 11, (-1, 0, 5), m), frust(-40, 40, 23.4, 16, -35, 17, 17, 26.4, m, ln=2), frust(20, 41, 14, 8, 38, 40.6, 14, 16, m)]
    for s in (-1, 1): o += [box(80, 11.6, 1.6, (0, s * 18.8, 16.4), 'us_p', ln=2), box(14, 6, 6, (-26, s * 19.4, 18), 'us_p', ln=2), cyl(2.1, 2, (33, s * 13, 21.4), 'x', 9, mat='us_p', cap='glassv'), lathe([(4.4, 0), (4.4, 1.2), (3.2, 1.8)], 12, (15, s * 9, 26), 'us_p', ln=2)]
    o += [ball(3, 3, 3, (28.6, 7, 21.6), 10, 'us_p'), cyl(1, 6, (30, 7, 22), 'x', 6, mat='metal_d'), box(16, 26, 1.2, (-25, 0, 26.2), 'us_p', top='us_g', ln=2), star((31, -3.4, 20.4), 4.6, (0, 1, 0), (-.9, 0, .42)), cyl(3.2, 26, (-37.6, -13, 27), 'y', 9, mat='tarp')]; return join(o)
def m24_turret(gun=0):
    m = 'us'; P = [(17, 8), (9, 14.6), (-8, 15.4), (-20, 11), (-23, 5), (-23, -5), (-20, -11), (-8, -15.4), (9, -14.6), (17, -8)]
    o = [cyl(13.6, 2.4, (0, 0, 25.8), n=18, mat='trackin'), extrude(P, 27.4, 33, 'z', m, shrink=1.02, ln=2), extrude([(x * 1.02, y * 1.02) for x, y in P], 33, 40, 'z', m, shrink=.80, ln=2), cyl(5.4, 4, (-6, -6, 39.4), n=14, r2=5, mat='us_p', ln=2), cyl(4.2, 1.2, (-6, -6, 43.2), n=12, mat='us_p', ln=2), cyl(4.4, 1.4, (-5, 6, 39.8), n=12, mat='us_p', ln=2), us_mg(-15, 1, 39.8, -6), box(6, 17, 9, (16.4, 0, 28.8), 'us_p', taper=(.8, .9), ln=2)]
    b, e = barrel(19, 28, 33.4, 2.9, 2.3, 'us_p'); o.append(b if not gun else b.rot(gun, 'y', (16, 0, 33))); o += [star((2, 15.6, 33.6), 4.6, (1, 0, 0), (0, 0, 1)), star((2, -15.6, 33.6), 4.6, (1, 0, 0), (0, 0, 1)), cyl(.5, 16, (-16, 8, 38), n=5, mat='ant')]; return join(o), (e, 0, 33.4)
# ── M46 ──
def m46_hull():
    m = 'us'; o = [tracks(23.6, 13.6, [-33, -20.4, -8, 4.6, 17.2, 30], 6.4, (41.5, 11.6, 5.8), (-45, 13, 5.6), 'us_p', ret=[(x, 18.4, 2) for x in (-26, -2, 22)])]
    o += [box(88, 34, 14, (-3, 0, 5), m), frust(-52, 45, 20.4, 18, -48, 20, 16.4, 31.6, m, ln=2), frust(20, 47, 15, 7, 44, 46.4, 16, 18, m)]
    for s in (-1, 1): o += [box(96, 14.4, 1.7, (-2, s * 23.8, 19.4), 'us_p', ln=2), box(20, 9, 7, (4, s * 24.4, 21), 'us_p', ln=2), box(14, 9, 6, (24, s * 24.4, 21), 'us_p', ln=2), cyl(4.4, 24, (-40, s * 24.2, 25.6), 'x', 12, mat='muff', cap='hole'), cyl(2.3, 2, (41, s * 15, 25.6), 'x', 9, mat='us_p', cap='glassv'), lathe([(5, 0), (5, 1.4), (3.8, 2)], 12, (16, s * 9, 31), 'us_p', ln=2)]
    o += [box(26, 30, 1.4, (-31, 0, 31.4), 'us_p', top='us_g', ln=2), star((34, -3, 24.4), 5.6, (0, 1, 0), (-.87, 0, .48)), cyl(3.7, 32, (-49, -16, 33.4), 'y', 10, mat='tarp')]; return join(o)
def m46_turret(gun=0):
    m = 'us'; t = np.arange(22) / 22 * 2 * np.pi; el = [((23 if np.cos(a) > 0 else 30) * np.cos(a) - 2, 19.4 * np.sin(a) * (1 if np.cos(a) > -.2 else .94)) for a in t]
    o = [cyl(17, 2.6, (0, 0, 31), n=20, mat='trackin'), extrude(el, 33, 41, 'z', m, smooth=True, shrink=1.03, ln=2), extrude([(x * 1.03, y * 1.03) for x, y in el], 41, 50, 'z', m, smooth=True, shrink=.80, ln=2), box(9, 26, 9, (-34, 0, 36), 'tarp', taper=(.9, .92), ln=2)]
    o += [cyl(6.6, 4.8, (-9, -7.6, 49.2), n=16, r2=6, mat='us_p', ln=2), cyl(5, 1.4, (-9, -7.6, 53.8), n=14, mat='us_p', ln=2), cyl(5.2, 1.5, (-5, 7.8, 49.8), n=14, mat='us_p', ln=2), us_mg(-19, 1, 49.8, 5), box(8.6, 27, 13, (21, 0, 34.8), 'us_p', taper=(.8, .88), ln=2)]
    b, e = barrel(25, 38, 41.4, 3.9, 3.1, 'us_p', (5.2, 7.4, 1)); o.append(b if not gun else b.rot(gun, 'y', (21, 0, 41))); o += [star((-2, 19.9, 41.8), 5.6, (1, 0, 0), (0, 0, 1)), star((-2, -19.9, 41.8), 5.6, (1, 0, 0), (0, 0, 1)), star((9, .4, 50), 5, (0, 1, 0), (-1, 0, 0)), cyl(.55, 20, (-26, 9, 46), n=5, mat='ant')]; return join(o), (e, 0, 41.4)
# ── SU-76 ── 뒤가 트인 전투실
def su76_hull(gun=0):
    m = 'nk'; o = [tracks(17.4, 10, [-27, -16, -5, 6, 17, 27], 4.9, (34, 10.6, 5.0), (-35, 9.6, 4.6), 'nk_p', ret=[(x, 15, 1.7) for x in (-16, 8)])]
    o += [box(72, 26, 11, (-1, 0, 4), m), frust(-38, 40, 22.4, 14.6, -38, 14, 21.6, 22, m, ln=2)]
    w = lambda p: quad(*p, 'nk', None, None, 2); i_ = lambda p: quad(*p, 'nk_p', None, None, 1); x0, x1, X1, y0, Y0, z0, z1 = -38, 9, 2, 21.6, 16.6, 22, 39      # 비스듬한 철판 상자(위가 트임)
    o += [w([(x1, -y0, z0), (x1, y0, z0), (X1, Y0, z1), (X1, -Y0, z1)]), w([(x0, y0, z0), (x1, y0, z0), (X1, Y0, z1), (x0 + 4, Y0, z1 - 5)]), w([(x0, -y0, z0), (x1, -y0, z0), (X1, -Y0, z1), (x0 + 4, -Y0, z1 - 5)]), w([(x0, -y0, z0), (x0, y0, z0), (x0 + 3, Y0 + 2, 31), (x0 + 3, -Y0 - 2, 31)])]
    o += [box(41, 31, 1, (-15, 0, 21.4), 'hole'), tube([(X1, -Y0, z1), (X1, Y0, z1)], 1.1, 5, 'nk_p'), tube([(X1, Y0, z1), (x0 + 4, Y0, z1 - 5)], 1.1, 5, 'nk_p'), tube([(X1, -Y0, z1), (x0 + 4, -Y0, z1 - 5)], 1.1, 5, 'nk_p'), tube([(x0 + 3, -Y0 - 2, 31), (x0 + 3, Y0 + 2, 31)], 1.1, 5, 'nk_p'), box(16, 9, 8, (-4, 0, 25), 'metal_d'), box(18, 6, 6, (-20, 11, 22), 'ammo'), box(14, 5, 5, (-24, -12, 22), 'woodl_p')]
    o += [crew(-13, -8, 20, 'uni_nk', 'u_nk'), crew(-24, 6, 19, 'uni_nk', 'u_nk'), box(10, 15, 11, (9.6, 0, 23), 'nk_p', taper=(.7, .8), ln=2), cyl(4.6, 5, (13, 0, 29), 'x', 12, r2=4, mat='nk_p')]; b, e = barrel(16, 32, 29, 2.7, 2.1, 'nk_p', (4.2, 5.6, 1)); o.append(b if not gun else b.rot(gun, 'y', (12, 0, 29)))
    o += [box(11, 10, 1.6, (22, -8, 20.6), 'nk_p', ln=2).rot(17, 'y', (22, 0, 20.6)), cyl(2.1, 2, (34, 13, 19), 'x', 9, mat='nk_p', cap='glassv'), cyl(3.0, 20, (-41, -10, 20), 'y', 9, mat='tarp_nk')]; return join(o), (e, 0, 29)
# ── M16 대공포차 ──
def m16_hull():
    m = 'us'; o = [tracks(16, 9.6, [-24, -14.4, -4.8, 4.8], 4.2, (9, 9.4, 5.0), (-31, 9, 4.6), 'us_p')]
    o += [W2(29, 7.6, 7.6, s * 18.6, s, w=5) for s in (-1, 1)] + [box(78, 24, 8, (-1, 0, 8), m), box(19, 21, 13, (31, 0, 14), m, taper=(.94, .84), ln=2), box(1.4, 18, 9, (41, 0, 15.4), 'us_g', ln=2), cyl(2.6, 21, (44, -10.5, 10), 'y', 9, mat='metal_d')]
    for s in (-1, 1): o += [extrude([(19, 14), (22, 17.4), (36, 17.4), (40, 12), (38, 11), (34, 15), (23.6, 15), (20, 12)], s * 11, s * 20.4, 'y', 'us_p', ln=2), cyl(2.2, 2, (39, s * 13.4, 20), 'x', 9, mat='us_p', cap='glassv'), box(42, 2.2, 13, (-16, s * 20, 15), m, ln=2), box(10, 5, 6, (16, s * 20, 14), 'us_p', ln=2)]
    o += [box(48, 38, 1.6, (-14, 0, 15), 'bed_us'), box(2.2, 38, 13, (-38, 0, 15), m, ln=2), box(14, 38, 12, (13, 0, 15), 'hole'), box(2.2, 37, 13, (20.6, 0, 18), m, ln=2), quad((20, -17, 30.6), (20, 17, 30.6), (16, 16, 37), (16, -16, 37), 'glassv', None, None, 2), box(9, 8, 8, (12, -8.6, 16), 'canvas_p'), crew(11, -8.6, 18), box(9, 8, 8, (12, 8.6, 16), 'canvas_p'), star((-14, 21.2, 22), 5, (1, 0, 0), (0, 0, 1)), star((-14, -21.2, 22), 5, (1, 0, 0), (0, 0, 1)), star((31, 0, 27.2), 5, (0, 1, 0), (-1, 0, 0)), cyl(3, 34, (-41.5, -17, 25), 'y', 9, mat='tarp')]; return join(o)
def m16_turret(gun=0):
    o = [cyl(11, 4, (0, 0, 17), n=16, mat='us_p', ln=2), box(12, 12, 9, (-3, 0, 21), 'us_p', ln=2), crew(-3, 0, 25, face=1), box(2, 16, 12, (6.6, 0, 26), 'us', ln=2).rot(-8, 'y', (6, 0, 28))]
    for s in (-1, 1): 
        o += [box(8, 3, 13, (0, s * 10, 22), 'us_p', ln=2), cyl(4.6, 5, (-1, s * 13 - 2.5, 27), 'y', 12, mat='ammo', ln=2), cyl(4.6, 5, (-1, s * 13 - 2.5, 37), 'y', 12, mat='ammo', ln=2)]
        for z in (28, 37): o += [box(13, 3.6, 4.2, (3, s * 11.4, z - 2), 'metal_d', ln=2), cyl(1.9, 13, (9, s * 11.4, z), 'x', 8, mat='metal'), cyl(1.2, 12, (21, s * 11.4, z), 'x', 7, mat='metal_d'), cyl(1.8, 1.4, (32.4, s * 11.4, z), 'x', 7, mat='metal')]
    return join(o), (34, 0, 33)
# ── 지프 ──
def jeep(men=1):
    m = 'us_p'; o = [W2(x, 6.2, 6.2, s * 13.6, s, w=4.6) for s in (-1, 1) for x in (17, -16)]
    o += [box(48, 17, 5, (0, 0, 6.4), 'metal_d'), box(18, 20, 9.4, (16.4, 0, 10), m, taper=(.98, .92), ln=2), box(1.4, 17, 8, (25.6, 0, 10.4), 'us_g', ln=2), box(2.4, 25, 4, (28, 0, 7.4), 'metal_d'), box(23, 25, 2, (-9, 0, 9.6), m), box(1.8, 25, 8, (-21, 0, 10), m, ln=2)]
    for s in (-1, 1): o += [box(13, 5.4, 1.6, (17, s * 12, 14.4), m, ln=2), cyl(2.2, 1.6, (25.4, s * 6, 14.8), 'x', 9, mat='us_p', cap='glassv'), extrude([(-21, 10), (7, 10), (7, 19.6), (3, 19.6), (-1, 13.8), (-9, 13.8), (-12, 18.4), (-21, 18.4)], s * 12.4 - 1, s * 12.4 + 1, 'y', m, ln=2), box(12, 5.6, 1.4, (-17, s * 14.6, 14.8), m, ln=2), box(6.4, 8, 5, (-4, s * 6, 11.6), 'canvas_p'), box(2.6, 8, 9, (-8, s * 6, 13), 'canvas_p')]
    o += [box(1.4, 24, 9, (7.4, 0, 18.4), m, ln=2).rot(12, 'y', (7.4, 0, 18.4)), quad((7.9, -10.4, 20), (7.9, 10.4, 20), (6.3, 10.4, 26.4), (6.3, -10.4, 26.4), 'glassv', None, None, 1), cyl(5.8, 3.6, (-26.4, 3, 14.6), 'x', 14, mat='rubber', cap='rubber', ln=2), cyl(3.2, 4.2, (-26.6, 3, 14.6), 'x', 12, mat=m, cap=m), box(4, 7, 9, (-24.6, -8, 9.6), 'ammo', ln=2), star((16.6, 0, 19.6), 5.2, (0, 1, 0), (-1, 0, 0)), cyl(.5, 24, (-19, 10.6, 18), n=5, mat='ant'), tube([(6, -6, 19), (2.4, -6, 19.4)], .8, 4, 'metal_d'), Mesh()]
    if men: o += [crew(-4, -6, 14.6, arms=1), crew(-4, 6, 14.4), cyl(2.7, 2, (1.6, -6, 19.4), 'x', 9, mat='metal_d')]
    return join(o)
# ── 트럭 ──
def truck(m, bed, load, star_=0, L=88, men=1, round_=0):
    g = m.split('_')[0]; P = g + '_p'; o = [W2(28, 7.8, 7.8, s * 17.6, s, P, 5) for s in (-1, 1)] + [W2(x, 7.8, 7.8, s * 18.4, s, P, 8) for s in (-1, 1) for x in ((-32, -15.5) if g == 'us' else (-24,))]
    o += [box(L - 4, 15, 5, (-2, 0, 8), 'metal_d'), box(2.4, 30, 4.4, (L / 2 + .4, 0, 8), 'metal_d')]
    hood = box(18, 19, 13.4, (32.4, 0, 13), g, taper=(.96, .82), ln=2) if not round_ else join([box(18, 18, 9, (32.4, 0, 13), g, ln=2), cyl(8.6, 18, (23.4, 0, 20), 'x', 14, mat=g, ln=2)]); o += [hood, box(1.6, 16, 11.4, (42, 0, 13.6), g + '_g', ln=2)]
    for s in (-1, 1): o += [extrude([(17, 13.6), (21, 17.6), (34, 17.6), (40, 12.6), (38, 11.4), (33, 15.4), (22, 15.4), (18.4, 12)], s * 9.4, s * 19, 'y', P, ln=2), cyl(2.6, 2.2, (40.6, s * 12.4, 20), 'x', 10, mat=P, cap='glassv')]
    o += [box(17, 32, 13, (14.4, 0, 13), g, ln=2), box(15, 30, 11.6, (13.6, 0, 26), g, taper=(.86, .9), ln=2), box(15.6, 31, 1.8, (13, 0, 37.2), P if g == 'nk' else 'tarp', ln=2), quad((21.6, -12.6, 27.4), (21.6, 12.6, 27.4), (20.3, 11.8, 35.6), (20.3, -11.8, 35.6), 'glassv', None, None, 1), beam((21.4, 0, 27), (20.2, 0, 36), 1.2, 1.2, P)]
    for s in (-1, 1): o += [quad((8, s * 15.4, 28), (18.6, s * 15.4, 28), (17.8, s * 14.4, 35), (8.6, s * 14.4, 35), 'glassv', None, None, 1), box(10, 4, 1.4, (15, s * 17.4, 14.4), P)]
    x0, x1, h = -L / 2 + 1, 3.6, 10; o += [box(x1 - x0, 35, 2.4, ((x0 + x1) / 2, 0, 14.4), bed, ln=2)] + [box(x1 - x0, 2, h, ((x0 + x1) / 2, s * 17.2, 16), bed, top=bed, ln=2) for s in (-1, 1)] + [box(2, 35, h, (x, 0, 16), bed, ln=2) for x in (x0 + 1, x1 - 1)]
    o += [box(1.6, 1.4, h + 2, (x, s * 18.6, 15), P) for s in (-1, 1) for x in np.linspace(x0 + 5, x1 - 5, 4)]
    if star_: o += [star((14, 16.4, 20), 4.6, (1, 0, 0), (0, 0, 1)), star((14, -16.4, 20), 4.6, (1, 0, 0), (0, 0, 1)), star((32.6, 0, 26.6), 5, (0, 1, 0), (-1, 0, 0))]
    if load == 'tilt':
        a = np.linspace(0, np.pi, 9); prof = [(17.4, 24)] + [(17.4 * np.cos(q) ** .7 if np.cos(q) > 0 else -17.4 * (-np.cos(q)) ** .7, 29 + 15 * np.sin(q) ** .8) for q in a] + [(-17.4, 24)]; o += [extrude(prof, x0 + 1.4, x1 - 1.4, 'x', 'tarp', 'hole', ln=2), extrude(prof[1:-1], x1 - 1.6, x1 - 1.2, 'x', 'tarp', 'tarp', ln=1)]; o += [extrude([(p[0] * 1.015, p[1] + .5) for p in prof], x - .8, x + .8, 'x', P, P, ln=1) for x in (x0 + 2.4, x1 - 3)]
    if load == 'sacks':
        R = np.random.default_rng(4)
        for k, z in ((0, 17), (1, 23)):
            for i in range(4 - k):
                for j in range(3 - k): x, y = x0 + 8 + i * 9.6 + k * 5, -10 + j * 10 + k * 5; o.append(ball(5.8, 5.4, 3.8, (x + R.uniform(-1, 1), y + R.uniform(-1, 1), z + 2.6), 10, 'cloth_w' if R.random() < .2 else 'bag', ln=2))
        o += [box(11, 13, 10, (x1 - 8, -7, 17), 'woodl', ln=2), box(11, 11, 8, (x1 - 8, 9, 17), 'ammo', ln=2)]
    if load == 'crates': o += [box(13, 14, 12, (x0 + 9, -8, 17), 'woodl', ln=2), box(13, 13, 10, (x0 + 9, 8, 17), 'ammo', ln=2), box(13, 28, 13, (x0 + 24, 0, 17), 'woodl', ln=2), box(12, 13, 9, (x0 + 23, -6, 30), 'ammo', ln=2), drumx(x1 - 12, 0, 0, 0, 0, 'drum_g') if False else cyl(5, 14, (x1 - 7.6, -9, 17), n=12, mat='nk_p', ln=2), cyl(5, 14, (x1 - 7.6, 3, 17), n=12, mat='drum_r', ln=2)]
    return join(o)
us_truck = lambda: truck('us_p', 'bed_us', 'tilt', 1, 92); nk_truck = lambda: truck('nk_p', 'bed', 'sacks', 0, 88, round_=1)
# ── 야포 ──
def gwheel(x, y, r, s, m, w=4.4, spoke=1): return join([wheel(x, r, r, y, s, m, w=w, hub=.24, rim=.66, spokes=6 if spoke else 0)])
def gun57(gun=0):
    m = 'us_p'; o = [gwheel(0, s * 14.6, 8.8, s, m) for s in (-1, 1)] + [beam((0, -13, 9), (0, 13, 9), 3.6, 3.6, m)]; o += [beam((-2, s * 5, 8.6), (-37, s * 16, 2.4), 3.6, 3.8, m, ln=2) for s in (-1, 1)] + [box(3, 8, 6, (-37.6, s * 16, 0), 'metal_d') for s in (-1, 1)]
    o += [frust(5, 6.6, 15.6, 8, 1.6, 3.2, 13, 22, m, ln=2), box(1.8, 11, 6, (6.8, 0, 6), m, ln=2), box(15, 5.4, 5, (-3, 0, 12), 'metal_d', ln=2), box(5, 6.4, 6.4, (-13, 0, 11.4), 'metal', ln=2)]; b, e = barrel(3, 32, 15, 2.5, 1.9, m); o.append(b.rot(gun, 'y', (0, 0, 14))); o += [cyl(1.4, 14, (3, 0, 11.6), 'x', 8, mat=m), box(9, 5, 5, (-16, 21, 0), 'ammo', ln=2)]; return join(o), (e, 0, 15)
def gun76(gun=0):
    m = 'nk_p'; o = [gwheel(0, s * 16.4, 10, s, m) for s in (-1, 1)] + [beam((0, -15, 10), (0, 15, 10), 4, 4, m)]; o += [beam((-2, s * 5, 9.4), (-44, s * 18, 2.6), 4, 4.2, m, ln=2) for s in (-1, 1)] + [box(3.4, 9, 7, (-44.6, s * 18, 0), 'metal_d') for s in (-1, 1)]
    o += [frust(5.6, 7.4, 18, 8.6, 1, 2.8, 15, 25, m, ln=2), box(1.8, 14, 7, (7.4, 0, 5.6), m, ln=2), box(19, 6, 5.4, (-3, 0, 14.4), 'metal_d', ln=2), box(6, 7, 7.4, (-15, 0, 13.4), 'metal', ln=2)]; b, e = barrel(3, 35, 18, 2.8, 2.2, m, (4.2, 5.6, 1)); o.append(b.rot(gun, 'y', (0, 0, 16))); o += [cyl(1.8, 17, (4, 0, 14), 'x', 8, mat=m), box(13, 7, 6, (-24, 26, 0), 'woodl', ln=2), box(11, 6, 5, (-10, 27, 0), 'nk_p', ln=2)]; return join(o), (e, 0, 18)
def gun105(gun=15):
    m = 'us_p'; o = [gwheel(0, s * 18.4, 11.4, s, m, 6, 0) for s in (-1, 1)] + [beam((0, -17, 11), (0, 17, 11), 4.6, 4.6, m)]; o += [beam((-3, s * 6, 10.4), (-48, s * 21, 3), 5, 5, m, ln=2) for s in (-1, 1)] + [box(4, 11, 8, (-49, s * 21, 0), 'metal_d') for s in (-1, 1)]
    o += [quad((6.4, s * 5, 12), (6.4, s * 20, 13), (2, s * 18.4, 30), (2, s * 5, 31), m, None, None, 2) for s in (-1, 1)] + [quad((5.6, s * 5, 12), (5.6, s * 20, 13), (1.2, s * 18.4, 30), (1.2, s * 5, 31), m, None, None, 2) for s in (-1, 1)]
    g = join([box(26, 7, 5.6, (-4, 0, 16), 'us_p', ln=2), box(8, 9, 9.4, (-19, 0, 16.4), 'metal', ln=2), cyl(4.2, 13, (-14, 0, 22), 'x', 12, mat='us_p', ln=2), cyl(3.4, 27, (-3, 0, 21.6), 'x', 12, r2=3.0, mat='us_p', ln=2), cyl(3.9, 2.4, (22.8, 0, 21.6), 'x', 12, mat='us_p', ln=2), cyl(2.2, .8, (25, 0, 21.6), 'x', 10, mat='hole', cap='hole'), cyl(2.0, 26, (-8, 0, 27), 'x', 9, mat='us_p', ln=2), cyl(1.8, 22, (-6, 0, 16.4), 'x', 9, mat='us_p')]); o.append(g.rot(gun, 'y', (0, 0, 16)))
    o += [box(14, 9, 7, (-22, 33, 0), 'woodl', ln=2)] + [cyl(2, 9, (-8 - i * 5, 32, 0), n=9, r2=1.2, mat='brass') for i in range(3)]; a = np.radians(gun); return join(o), (25.6 * np.cos(a) - 5.6 * np.sin(a), 0, 16 + 5.6 * np.cos(a) + 25.6 * np.sin(a))
veh('m24', m24_hull, m24_turret, size=(82, 48, 42), ring=(14, 27, 13)); veh('m46', m46_hull, m46_turret, size=(104, 62, 50), ring=(20, 33, 16), cell=160); veh('su76', su76_hull, None, size=(80, 46, 38)); veh('m16', m16_hull, m16_turret, size=(86, 42, 40), ring=(11, 18, 18))
veh('jeep', jeep, None, size=(56, 32, 28), cell=112); veh('us_truck', us_truck, None, size=(94, 40, 44)); veh('nk_truck', nk_truck, None, size=(90, 40, 40)); veh('gun57', gun57, None, size=(72, 36, 22), cell=112); veh('gun76_nk', gun76, None, size=(88, 42, 26)); veh('gun105', gun105, None, size=(80, 48, 32))

def cart(): c = props_build.oxcart(); c = c if isinstance(c, Mesh) else c[0]; return (c + props_build.bundles() + crew(21, 0, 15, 'cloth_w', hat='black', arms=1)).move(-22, 0, 0) + ox(26)
veh('ox_cart', cart, None, size=(96, 32, 32), wreck=lambda: props_build.oxcart(), cell=136)
