# 집·건물·담·마을 물건
import numpy as np, mats
from mesh import *
from kit import *
from reg import prop, add
mats.mat('slate', '#25282f #393f47 #525a62 #6f7980 #929b9c', lambda u, v, P, N: np.where(np.floor(v) % 6 == 0, -.9, np.where((np.floor(u) + (np.floor(v / 6) % 2) * 4) % 8 == 0, -.6, (mats.h2(np.floor((u + (np.floor(v / 6) % 2) * 4) / 8), np.floor(v / 6), 3) - .5) * .8)))
mats.mat('siding', '#3d332b #5c4d40 #7d6a58 #9d8871 #bfab90', lambda u, v, P, N: np.where(np.floor(P[:, 2]) % 7 == 0, -1.0, np.where(np.floor(P[:, 2]) % 7 == 1, .35, (mats.h2(np.floor(P[:, 2] / 7), np.floor(u / 23), 4) - .5) * .6)))
mats.mat('siding_b', '#33424a #4b5f69 #687f88 #8b9fa4 #b1c0bf', lambda u, v, P, N: np.where(np.floor(P[:, 2]) % 7 == 0, -1.0, np.where(np.floor(P[:, 2]) % 7 == 1, .35, 0)))
mats.mat('shacka', '#3a2c22 #594434 #7c6049 #9f8062 #c2a482', t_plank_v if 't_plank_v' in globals() else mats.t_plank_v)
mats.mat('gourd', '#7b8a4a #9fae62 #c2cc82 #dfe3a8 #f5f4d2', None); mats.mat('pepper', '#5f1411 #8b2018 #b93522 #d8573a #ee8a62', None, orphan=0); mats.mat('mat_', '#6e5630 #927443 #b5945c #d0b27c #e6cfa2', lambda u, v, P, N: np.where((np.floor(u) + np.floor(v)) % 4 == 0, -.6, 0))
WK = dict(door=(18, 'door'), door2=(34, 'door2'), wall=(14, 'wall'))

def body(w, d, h, parts, base=5, wall='mudwall', post='wood_p', bm='stone', out=6, postw=4):
    return [box(w + out * 2, d + out * 2, base, (0, 0, 0), bm, top='stone_p'), box(w, d - 1.5, h, (0, 0, base), wall), wall_front(-w / 2, w / 2, d / 2, base, base + h, parts, post, wall, postw), box(w + 1, 3, 4, (0, d / 2 + .5, base + h - 14), post)]
def maru(x, y, w, z=11, dep=12): return join([box(w, dep, 2.6, (x, y + dep / 2, z), 'woodl_h')] + [box(3, 3, z, (x + s * (w / 2 - 3), y + dep - 3, 0), 'wood_p') for s in (-1, 0, 1)])
def shoes(x, y, z): return join([box(4.6, 2.2, 1.4, (x + i * 3.2 * 2, y, z), 'cloth_w') for i in (-.5, .5)])
def step_stone(x, y): return box(20, 9, 4.5, (x, y, 0), 'stone_p')
def woodpile(x, y, w=30, h=20, seed=1):
    R = RND(seed); ms = []; r = 3.1
    for j in range(int(h / (r * 1.75))):
        for i in range(int(w / (r * 2)) - (j % 2)): ms.append(cyl(r * R.uniform(.85, 1.05), 13, (x - w / 2 + r + i * 2 * r + (j % 2) * r, y - 6.5, r + j * r * 1.72), 'y', 7, mat='bark', cap='cut'))
    return join(ms)
def strings(x, y, z, kind='pepper', n=1, L=14):
    ms = []
    for i in range(n):
        for j in range(int(L / 2.4)): ms.append(ball(1.9, 1.5, 1.5, (x + i * 6 + (j % 2) * .9 - .4, y + 2.4, z - j * 2.4), 6, kind))
    return join(ms)
def chimney(x, y, h=34, r=5, mat='clay'): return join([box(r * 2.6, r * 2.6, 8, (x, y, 0), 'stone')] + [cyl(r * (1 - .06 * i), h / 3, (x, y, 8 + i * h / 3), n=10, mat=mat) for i in range(3)] + [cyl(r * 1.15, 2.6, (x, y, 8 + h), n=10, mat=mat, cap='black')])

def choga(k, snow=0):
    if k == 'a':                                           # 일자 세 칸: 부엌, 방, 방 + 툇마루
        w, d, h = 108, dy(58), 50; ms = body(w, d, h, [(26, 'open'), (12, 'wall'), (34, 'door2'), (10, 'wall'), (28, 'door'), (10, 'wall')]); ms += [maru(14, d / 2 + 1, 74), step_stone(12, d / 2 + 19), shoes(10, d / 2 + 18, 4.5)]
        ms += [box(9, 1.6, 34, (-50, d / 2 + 2.4, 6), 'wood'), box(9, 1.6, 34, (-29, d / 2 + 2.4, 6), 'wood'), strings(-14, d / 2 + 1, 42, 'pepper', 1, 16), chimney(62, -18), woodpile(-68, 16, 20, 20)]
        ms.append(thatch_roof(68, d / 2 + 11, 30, h + 6, 'thatch', .6)); 
        if not snow: ms += [ball(5, 5, 4.6, (28, 20, h + 32), 9, 'gourd'), ball(4, 4, 3.7, (37, 24, h + 27), 9, 'gourd')]
    elif k == 'b':                                         # ㄱ자
        w, d, h = 110, dy(34), 50; ms = body(w, d, h, [(34, 'wall'), (30, 'door2'), (10, 'wall'), (24, 'door'), (12, 'wall')], out=5); ms = [m.move(0, -dy(13)) for m in ms]
        d2 = dy(32); g = body(38, d2, h - 4, [(8, 'wall'), (24, 'open'), (6, 'wall')], out=5); ms += [m.move(-36, dy(14)) for m in g]; ms += [maru(18, -dy(13) + d / 2 + 1, 62), step_stone(20, 12), box(8, 1.6, 32, (-47, dy(14) + d2 / 2 + 2.4, 5), 'wood')]
        ms.append(thatch_roof(68, d / 2 + 11, 24, h + 6, 'thatch_b', .6, seed=3).move(0, -dy(13))); ms.append(thatch_roof(d2 / 2 + 24, 30, 23, h + 3, 'thatch_b', .6, seed=5).rot(90).move(-36, dy(8))); ms += [chimney(60, -30, 30)]
        for x, y, s in ((30, 24, 1), (44, 26, .8), (37, 33, .7), (52, 20, .9)): ms.append(jar(x, y, s))
    else:                                                  # 두 칸 오두막 + 헛간
        w, d, h = 80, dy(54), 46; ms = [m.move(-12, 0) for m in body(w, d, h, [(24, 'plank'), (10, 'wall'), (30, 'door2'), (16, 'wall')], out=5)]
        ms += [box(4, 4, 38, (x, y, 0), 'bark') for x, y in ((56, d / 2 - 2), (56, -d / 2 + 4), (34, d / 2 - 2))]; ms.append(quad((28, -d / 2, 46), (62, -d / 2, 40), (62, d / 2 + 5, 36), (28, d / 2 + 5, 42), 'thatch_c')); ms.append(quad((28, d / 2 + 5, 38), (62, d / 2 + 5, 32), (62, d / 2 + 5, 36), (28, d / 2 + 5, 42), 'thatch_c')); ms.append(woodpile(45, 12, 22, 22, 4)); ms.append(box(28, d - 6, .6, (44, 0, 0), 'soil_d'))
        ms += [strings(-46, d / 2 + 1, 38, 'mat_', 2, 13), step_stone(-2, d / 2 + 8), tube([(28, d / 2 + 8, 0), (27, d / 2 + 3, 34)], 1.3, 5, 'wood_p'), box(9, 2, 6, (27, d / 2 + 3, 30), 'metal')]
        ms.append(thatch_roof(52, d / 2 + 10, 27, h + 6, 'thatch', .55, seed=8, capm='straw').move(-12, 0))
        if not snow: ms.append(thinmat(-16, d / 2 - 3, h + 30))
    return join(ms), (dict(snow=.9) if snow else {})
def thinmat(x, y, z): R = RND(3); return join([ball(1.7, 1.7, 1.2, (x + R.uniform(-13, 13), y - R.uniform(4, 16), z + R.uniform(-1, 1) + 0), 5, 'pepper') for i in range(0)])
def jar(x, y, s=1, mat='jar', lid=True, z=0):
    ms = [lathe([(5.2 * s, 0), (8.6 * s, 6 * s), (9.4 * s, 12 * s), (8 * s, 18 * s), (5.8 * s, 21 * s), (6.4 * s, 22.4 * s)], 14, (x, y, z), mat)]
    if lid: ms.append(lathe([(7.2 * s, 22.2 * s), (6.6 * s, 24.4 * s), (2 * s, 26 * s), (1.6 * s, 27.6 * s), (.01, 28 * s)], 12, (x, y, z), mat))
    return join(ms)
for k in 'abc':
    ft = (110, 60) if k != 'c' else (104, 56); add('choga_' + k, lambda k=k: choga(k), foot=ft, h=64, hp=900, broken='choga_ruin_b' if k == 'b' else 'choga_ruin'); add(f'choga_{k}_snow', lambda k=k: choga(k, 1), foot=ft, h=64, hp=900, broken='choga_ruin_snow')

def ruin(w, d, base, wall, seed, hN, roofm, beamm='char', tilem=None, extra=None, th=7, floor='soil_d', front=None, bm='stone', nb=9, fire=.5):
    """무너진 집: 뒤쪽 벽은 높게, 앞쪽은 낮게 남고 안에 잔해"""
    R = RND(seed); ms = [box(w + 12, d + 12, base, (0, 0, 0), bm, top=floor)]; n = 11; H = lambda hi, lo: list(np.clip(hi + (lo - hi) * np.abs(np.linspace(-1, 1, n)) ** 1.5 * .5 + R.normal(size=n) * hi * .2, 4, hi * 1.15))
    hl = np.linspace(1, .35, n) if R.random() < .5 else np.linspace(.35, 1, n); hs = list(np.clip(hN * hl + R.normal(size=n) * hN * .12, 6, hN)); ms.append(jag(-w / 2, w / 2, -d / 2 + th / 2, base, hs, wall, th))
    ms.append(jag(-d / 2, d / 2, -w / 2 + th / 2, base, list(np.linspace(hs[0], 7, 7) + R.normal(size=7) * 2.5), wall, th, axis='x')); ms.append(jag(-d / 2, d / 2, w / 2 - th / 2, base, list(np.linspace(hs[-1], 6, 7) + R.normal(size=7) * 2.5), wall, th, axis='x'))
    f = front or [9, 14, 11, 5, 3, 3, 4, 8, 6, 3, 2]; ms.append(jag(-w / 2, w / 2, d / 2 - th / 2, base, f, wall, th))
    ms.append(heap(R, w * .27, d * .26, 13, (-w * .12, -d * .06, base - 1), roofm, 16, seed)); ms.append(heap(R, w * .2, d * .22, 9, (w * .22, d * .08, base - 1), roofm, 14, seed + 1))
    ms.append(sticks(R, nb, (-w * .34, w * .34, -d * .3, d * .28), beamm, (26, 52), 2.4, (base + 5, base + 16)))
    ms.append(chunks(R, 26, (-w * .5, w * .5, -d * .3, d * .56), [wall if wall in ('mudwall', 'brick_p') else 'rubble', 'rubble', tilem or 'char'], (2.6, 5.4), base - 1)); ms.append(chunks(R, 16, (-w * .55, w * .55, d * .5, d * .72), ['rubble', tilem or 'char', 'mudwall' if wall == 'mudwall' else 'rubble'], (2, 4)))
    for x, y, z, q in extra or []: ms.append(box(4.5, 4.5, z, (x, y, base), beamm, taper=.8).rot(q, 'y', (x, y, base)))
    if fire:
        for i in range(8): x, y = R.uniform(-w * .3, w * .3), R.uniform(-d * .2, d * .3); ms.append(box(3, 2.4, 1.6, (x, y, base + 6 + R.uniform(0, 5)), 'ember'))
    return join(ms)
add('choga_ruin', lambda: (ruin(106, dy(56), 5, 'mudwall', 4, 40, 'thatch_burnt', extra=[(-51, -30, 46, 3), (0, -33, 40, -5), (30, 32, 30, 8)]), dict(burn=.36)), foot=(108, 58), h=26, hp=0)
add('choga_ruin_b', lambda: (ruin(106, dy(56), 5, 'mudwall', 11, 38, 'thatch_burnt', extra=[(50, -30, 44, -3), (-20, -33, 38, 6), (-44, 30, 26, -8)]), dict(burn=.42)), foot=(108, 58), h=26, hp=0)
add('choga_ruin_snow', lambda: (ruin(106, dy(56), 5, 'mudwall', 4, 40, 'thatch_burnt', extra=[(-51, -30, 46, 3), (0, -33, 40, -5)], fire=0), dict(burn=.3, snow=.75)), foot=(108, 58), h=26, hp=0)

def giwa(k, snow=0):
    if k == 'a':                                           # 대청이 트인 기와집
        w, d, h = 116, dy(62), 54; ms = body(w, d, h, [(8, 'wall'), (26, 'door2'), (6, 'wall'), (40, 'open'), (6, 'wall'), (26, 'door2'), (8, 'wall')], 8, 'plaster', bm='block'); ms += [box(40, 12, 2.6, (0, d / 2 - 2, 17), 'woodl_h'), maru(-38, d / 2 + 1, 34, 15, 10), maru(38, d / 2 + 1, 34, 15, 10), step_stone(0, d / 2 + 14), step_stone(0, d / 2 + 6).move(0, 0, 4), box(34, 2, 26, (0, d / 2 - 1, 19), 'black')]
        ms += [box(3.4, 1.6, 28, (x, d / 2 + .6, 18), 'wood_p') for x in (-12, 12)]; ms.append(box(38, 1.6, 2.2, (0, d / 2 + .9, 40), 'wood_p')); ms.append(tile_roof(72, d / 2 + 13, 36, h + 8))
    else:                                                  # 흙벽 기와집: 널문
        w, d, h = 108, dy(58), 50; ms = body(w, d, h, [(26, 'plank'), (12, 'wall'), (28, 'door'), (10, 'wall'), (28, 'door'), (12, 'wall')], 6, 'plaster_y'); ms += [maru(18, d / 2 + 1, 66), step_stone(14, d / 2 + 18), chimney(-62, -20, 40, 5, 'brick_p'), jar(-60, 26, .8), jar(-47, 33, .62)]
        ms.append(tile_roof(66, d / 2 + 12, 32, h + 6, mat='tile'))
    return join(ms), (dict(snow=.8) if snow else {})
for k in 'ab': add('giwa_' + k, lambda k=k: giwa(k), foot=(118, 64) if k == 'a' else (110, 60), h=72, hp=1300, broken='giwa_ruin'); add(f'giwa_{k}_snow', lambda k=k: giwa(k, 1), foot=(118, 64), h=72, hp=1300, broken='giwa_ruin_snow')
def giwa_ruin(snow=0): return ruin(112, dy(60), 7, 'plaster', 6, 44, 'tile_p', tilem='tile_p', extra=[(-54, -34, 50, 2), (-16, -35, 44, -4), (22, -35, 36, 5), (18, 34, 30, -7)], bm='block', nb=11, fire=0 if snow else .4), dict(burn=.25, snow=.7 if snow else 0)
add('giwa_ruin', lambda: giwa_ruin(), foot=(114, 62), h=28, hp=0); add('giwa_ruin_snow', lambda: giwa_ruin(1), foot=(114, 62), h=28, hp=0)

def win2(x, y, z, w=16, h=20, fr='wood_p', gl='glass', sill=True): return join([box(w + 4, 1.8, h + 4, (x, y + .9, z - 2), fr), box(w, 1.4, h, (x, y + 2.0, z), gl)] + ([box(w + 7, 4, 2, (x, y + 2, z - 3.5), fr)] if sill else []))
def shop(k, snow=0):
    st = []
    if k == 'a':                                           # 2층 나무 상점(기와)
        w, d = 104, dy(58); h1, h2 = 46, 40; ms = [box(w + 8, d + 8, 4, (0, 0, 0), 'block'), box(w, d - 1.5, h1, (0, 0, 4), 'siding')]; ms.append(wall_front(-w / 2, w / 2, d / 2, 4, 4 + h1, [(30, 'winj'), (24, 'door2'), (30, 'winj'), (20, 'plank')], 'wood_p', 'siding'))
        ms += [quad((-w / 2 - 6, d / 2 - 1, 54), (w / 2 + 6, d / 2 - 1, 54), (w / 2 + 6, d / 2 + 15, 44), (-w / 2 - 6, d / 2 + 15, 44), 'tile'), box(w + 12, 2, 2.6, (0, d / 2 + 15, 42), 'eave_t'), box(w - 4, d - 6, h2, (0, 0, 50), 'siding')]
        for x in (-34, 0, 34): ms.append(win2(x, d / 2 - 3, 64, 22, 18))
        ms += [box(46, 2.6, 13, (-16, d / 2 + 9, 52), 'wood_p'), box(43, 2, 10.4, (-16, d / 2 + 10.4, 53.2), 'plaster_y')]; st.append(stamp((-16, d / 2 + 11.4, 58.4), '쌀·잡곡', '#3a2418', 9)); ms.append(tile_roof(w / 2 + 9, d / 2 + 9, 27, 50 + h2 - 1, r=w / 2 - 14, lift=3)); ms += [box(15, 12, 14, (47, d / 2 + 15, 0), 'mat_'), ball(6.5, 5, 3, (47, d / 2 + 15, 14), 10, 'paper', half=True)]
    else:                                                  # 회벽 2층 + 함석지붕
        w, d = 100, dy(56); h1, h2 = 48, 38; ms = [box(w + 8, d + 8, 4, (0, 0, 0), 'block'), box(w, d - 1.5, h1 + h2, (0, 0, 4), 'plaster_y')]; ms.append(wall_front(-w / 2, w / 2, d / 2, 4, 4 + h1, [(24, 'door2'), (34, 'winj'), (10, 'wall'), (30, 'winj')], 'wood_p', 'plaster_y'))
        ms += [box(w + 2, 3, 4, (0, d / 2 + 1, 51), 'wood_p'), box(5, 3, h2, (-w / 2 + 2, d / 2 + .5, 54), 'wood_p'), box(5, 3, h2, (w / 2 - 2, d / 2 + .5, 54), 'wood_p')]
        for x in (-30, 0, 30): ms.append(win2(x, d / 2, 63, 17, 19))
        for i in range(6): ms.append(quad((-34 + i * 13, d / 2 + 2, 50), (-21 + i * 13, d / 2 + 2, 50), (-21 + i * 13, d / 2 + 19, 41), (-34 + i * 13, d / 2 + 19, 41), 'cloth_w' if i % 2 else 'cloth_b', grp=4100))
        ms += [box(12, 3, 34, (-w / 2 - 6, d / 2 + 4, 44), 'wood_p'), box(9.6, 2.4, 31, (-w / 2 - 6, d / 2 + 5.4, 45.6), 'plaster')]; st.append(stamp((-w / 2 - 6, d / 2 + 6.6, 61.4), '이발', '#7a2420', 9, True)); ms.append(gable_roof(w / 2 + 6, d / 2 + 8, 24, 4 + h1 + h2, 'tin_rust', end='siding', inset=6)); ms.append(cyl(2.6, 22, (30, -14, 100), n=8, mat='metal', cap='black'))
    return join(ms), dict(stamps=st, snow=.8 if snow else 0)
for k in 'ab': add('shop_' + k, lambda k=k: shop(k), foot=(106, 60), h=92, hp=1500, broken='shop_ruin'); add(f'shop_{k}_snow', lambda k=k: shop(k, 1), foot=(106, 60), h=92, hp=1500, broken='shop_ruin')
def shop_ruin():
    w, d = 104, dy(58); m = ruin(w, d, 4, 'siding', 21, 74, 'tile_p', tilem='tile_p', extra=[(-50, -34, 84, 2), (-24, -35, 72, -3), (6, -35, 58, 4), (49, 30, 30, -6)], bm='block', nb=14, front=[26, 22, 12, 5, 3, 3, 4, 14, 20, 12, 6])
    return m + win2(-34, -d / 2 + 7, 30, 18, 18, 'char', 'black') + win2(-6, -d / 2 + 7, 28, 18, 16, 'char', 'black'), dict(burn=.4)
add('shop_ruin', shop_ruin, foot=(106, 60), h=36, hp=0)

def arch(x, y, z, w, h, gl='glass', fr='block'):
    t = np.linspace(0, np.pi, 9); P = [(x - w / 2, z), (x + w / 2, z)] + [(x + np.cos(a) * w / 2, z + h - w / 2 + np.sin(a) * w / 2) for a in t]; Q = [(x - w / 2 - 2.4, z - 2), (x + w / 2 + 2.4, z - 2)] + [(x + np.cos(a) * (w / 2 + 2.4), z + h - w / 2 + np.sin(a) * (w / 2 + 2.4)) for a in t]; return extrude(Q, y, y + 1.6, 'y', fr + ('' if fr != 'block' else ''), fr) + extrude(P, y + 1.2, y + 2.4, 'y', gl)
def office(snow=0):                                        # 붉은 벽돌 관공서
    w, d = 136, dy(72); h = 88; ms = [box(w + 8, d + 8, 7, (0, 0, 0), 'block'), box(w, d, h, (0, 0, 7), 'brick'), box(w + 3, d + 3, 4, (0, 0, 48), 'concrete_p'), box(w + 5, d + 5, 5, (0, 0, h + 5), 'concrete_p')]
    for x in (-54, -34, 34, 54): ms += [win2(x, d / 2, 18, 13, 22, 'concrete_p', 'glass'), arch(x, d / 2, 58, 13, 26, 'glass', 'concrete_p')]
    ms += [arch(x, d / 2, 58, 11, 26, 'glass', 'concrete_p') for x in (-10, 10)]
    ms += [box(44, 22, 4, (0, d / 2 + 11, 0), 'concrete_p'), box(38, 18, 7, (0, d / 2 + 9, 0), 'concrete_p'), box(22, 2, 32, (0, d / 2 + 1, 7), 'wood'), box(1.4, 2.6, 32, (0, d / 2 + 1.4, 7), 'black')] + [cyl(3.4, 34, (x, d / 2 + 15, 7), n=10, r2=3, mat='concrete_p') for x in (-15, 15)] + [box(42, 22, 5, (0, d / 2 + 10, 41), 'concrete_p'), box(36, 18, 2.4, (0, d / 2 + 9, 46), 'concrete')]
    ms.append(hip_roof(w / 2 + 6, d / 2 + 6, 30, h + 10, 'slate')); ms += [extrude([(-22, h + 6), (22, h + 6), (0, h + 28)], d / 2 - 8, d / 2 + 7.5, 'y', 'brick_p', 'brick'), quad((-25, d / 2 + 9, h + 5), (0, d / 2 + 9, h + 31), (0, 0, h + 31), (-25, 0, h + 5), 'slate'), quad((25, d / 2 + 9, h + 5), (0, d / 2 + 9, h + 31), (0, 0, h + 31), (25, 0, h + 5), 'slate'), cyl(6, 1.8, (0, d / 2 + 7.4, h + 14), 'y', 14, mat='concrete_p'), cyl(4.4, 1.2, (0, d / 2 + 9, h + 14), 'y', 14, mat='paper')]
    ms += [box(12, 12, 20, (x, -14, h + 18), 'brick', top='black') for x in (-38, 38)]; return join(ms), dict(snow=.75 if snow else 0)
def office_ruin(snow=0):
    w, d = 136, dy(72); m = ruin(w, d, 7, 'brick', 31, 86, 'rubble', tilem='brick_p', extra=[(-60, -40, 40, 3), (30, 30, 30, -8)], bm='block', nb=10, th=9, front=[50, 58, 40, 22, 9, 6, 8, 20, 36, 28, 14], fire=.3)
    for x, z in ((-54, 24), (-34, 26), (-12, 24)): m = m + win2(x, -d / 2 + 9, z, 13, 20, 'concrete_p', 'black')
    m = m + win2(-54, d / 2, 16, 13, 22, 'concrete_p', 'black'); return m, dict(burn=.3, snow=.7 if snow else 0)
add('office_a', lambda: office(), foot=(140, 76), h=104, hp=2600, broken='office_ruin'); add('office_a_snow', lambda: office(1), foot=(140, 76), h=104, hp=2600, broken='office_ruin_snow'); add('office_ruin', lambda: office_ruin(), foot=(140, 76), h=44, hp=0); add('office_ruin_snow', lambda: office_ruin(1), foot=(140, 76), h=44, hp=0)

def church(snow=0):
    w, d = 78, dy(82); h = 58; ms = [box(w + 8, d + 8, 5, (0, 0, 0), 'block'), box(w, d, h, (0, 0, 5), 'stone')]
    ms.append(extrude([(-w / 2, h + 5), (w / 2, h + 5), (0, h + 49)], d / 2 - 5, d / 2, 'y', 'stone')); 
    for s in (1, -1): ms.append(quad((s * (w / 2 + 6), d / 2 + 5, h + 1), (s * (w / 2 + 6), -d / 2 - 5, h + 1), (0, -d / 2 - 5, h + 51), (0, d / 2 + 5, h + 51), 'slate', [[0, 70], [d + 10, 70], [d + 10, 0], [0, 0]])); ms.append(beam((s * (w / 2 + 6), d / 2 + 5, h), (0, d / 2 + 5, h + 50), 3, 4, 'wood_p'))
    ty = d / 2 + 6; T = 30; ms += [box(T, T, 104, (0, ty, 5), 'stone'), box(T + 4, T + 4, 4, (0, ty, 70), 'block'), box(T + 5, T + 5, 5, (0, ty, 109), 'block'), box(T + 5, T + 5, 26, (0, ty, 114), 'slate', taper=.04), box(2.6, 2.6, 17, (0, ty, 138), 'wood_p'), box(10, 2.6, 2.6, (0, ty, 147), 'wood_p')]
    ms += [arch(0, ty + T / 2, 5, 17, 34, 'wood', 'block'), cyl(6, 1.6, (0, ty + T / 2, 56), 'y', 14, mat='block'), cyl(4.4, 2.4, (0, ty + T / 2, 56), 'y', 14, mat='glass_d'), arch(0, ty + T / 2, 80, 12, 22, 'black', 'block'), box(8, 4, 8, (0, ty + T / 2 - 1, 85), 'brass')] + [arch(x, d / 2, 22, 9, 26, 'glass_d', 'block') for x in (-28, 28)]
    return join(ms), dict(snow=.8 if snow else 0)
def church_ruin():
    w, d = 80, dy(82); m = ruin(w, d, 5, 'stone', 44, 64, 'rubble', tilem='rubble', extra=[(-30, 10, 34, 6)], bm='block', nb=9, th=9, front=[40, 44, 26, 10, 6, 6, 8, 18, 34, 38, 20], fire=.2); T = 30; ty = d / 2 + 4
    m = m + extrude([(-T / 2, 5), (T / 2, 5), (T / 2, 62), (8, 74), (2, 58), (-6, 80), (-T / 2, 90)], ty + T / 2 - 6, ty + T / 2, 'y', 'stone') + extrude([(ty - T / 2, 5), (ty + T / 2, 5), (ty + T / 2, 88), (ty, 74), (ty - T / 2, 50)], -T / 2, -T / 2 + 6, 'x', 'stone') + extrude([(ty - T / 2, 5), (ty + T / 2, 5), (ty + T / 2, 60), (ty, 40), (ty - T / 2, 30)], T / 2 - 6, T / 2, 'x', 'stone') + arch(0, ty + T / 2, 5, 17, 34, 'black', 'block'); return m, dict(burn=.28)
add('church', lambda: church(), foot=(92, 88), h=120, hp=2200, broken='church_ruin'); add('church_snow', lambda: church(1), foot=(92, 88), h=120, hp=2200, broken='church_ruin'); add('church_ruin', church_ruin, foot=(92, 88), h=50, hp=0)

def school(snow=0):
    w, d = 224, dy(68); h = 50; ms = [box(w + 8, d + 8, 6, (0, 0, 0), 'block'), box(w, d, h, (0, 0, 6), 'siding')]
    for i in range(12):
        x = -w / 2 + 14 + i * (w - 28) / 11
        if abs(x) > 22: ms.append(win2(x, d / 2, 22, 13, 22, 'wood_p', 'glass'))
    ms.append(gable_roof(w / 2 + 7, d / 2 + 10, 32, h + 6, 'tile', end='siding', inset=7)); ms.append(tube([(-w / 2 - 7, 0, h + 39), (w / 2 + 7, 0, h + 39)], 2.4, 6, 'ridge_t'))
    ms += [box(38, 20, 46, (0, d / 2 + 6, 6), 'siding'), extrude([(-19, 52), (19, 52), (0, 70)], d / 2 - 2, d / 2 + 16, 'y', 'siding'), quad((-24, d / 2 + 20, 49), (0, d / 2 + 20, 73), (0, 0, 73), (-24, 0, 49), 'tile', [[0, 34], [0, 0], [40, 0], [40, 34]]), quad((24, d / 2 + 20, 49), (0, d / 2 + 20, 73), (0, 0, 73), (24, 0, 49), 'tile', [[0, 34], [0, 0], [40, 0], [40, 34]]), box(20, 2, 34, (0, d / 2 + 17, 6), 'wood'), box(1.4, 2.6, 34, (0, d / 2 + 17.4, 6), 'black'), box(30, 12, 4, (0, d / 2 + 22, 0), 'block')]
    ms += [cyl(5, 1.6, (0, d / 2 + 16, 58), 'y', 12, mat='brass')]; return join(ms), dict(snow=.8 if snow else 0)
def school_ruin(): 
    w, d = 224, dy(68); m = ruin(w, d, 6, 'siding', 52, 50, 'tile_p', tilem='tile_p', extra=[(-108, -38, 52, 2), (-70, -39, 46, -3), (-30, -39, 40, 4), (20, -39, 30, -5), (60, 32, 30, 8)], bm='block', nb=20, front=[24, 28, 18, 9, 4, 3, 5, 12, 22, 16, 8])
    for x in (-92, -70, -48, -26): m = m + win2(x, -d / 2 + 7, 24, 13, 16, 'char', 'black')
    return m, dict(burn=.42)
add('school', lambda: school(), foot=(226, 74), h=80, hp=2600, broken='school_ruin'); add('school_snow', lambda: school(1), foot=(226, 74), h=80, hp=2600, broken='school_ruin'); add('school_ruin', school_ruin, foot=(226, 74), h=36, hp=0)

def hut(k='a', snow=0):                                    # 판잣집
    R = RND(3 if k == 'a' else 5); w, d, h = 60, dy(42), 42; ms = [box(w, d, h, (0, 0, 0), 'shacka')]
    for i in range(7): ms.append(box(R.uniform(9, 17), 1.2, R.uniform(10, 24), (R.uniform(-22, 22), d / 2 + .8, R.uniform(4, 20)), ['wood', 'woodg', 'tin_rust', 'woodl', 'mat_'][R.integers(5)]))
    ms += [box(16, 1.6, 31, (-12, d / 2 + 1.6, 1), 'wood'), box(1.6, 2.4, 1.6, (-7, d / 2 + 2.4, 16), 'metal'), win2(14, d / 2 + .6, 17, 11, 11, 'wood_p', 'paper', False)]
    for i in range(4): ms.append(quad((-w / 2 - 6 + i * 18, -d / 2 - 5, h + 9 + (i % 2)), (-w / 2 + 13 + i * 18, -d / 2 - 5, h + 9 + (i % 2)), (-w / 2 + 13 + i * 18, d / 2 + 9, h - 1 + (i % 2)), (-w / 2 - 6 + i * 18, d / 2 + 9, h - 1 + (i % 2)), ['tin', 'tin_rust', 'mat_', 'tin'][i] if k == 'a' else ['tin_rust', 'canvas_t', 'tin', 'tin_rust'][i]))
    ms.append(box(w + 10, 1.6, 2.4, (0, d / 2 + 8.6, h - 3.4), 'wood_p')); ms += [rockmesh(4, 4, 3.4, (x, y, h + 3 + (d / 2 - y) * .16), 'rock', i, 7, 10) for i, (x, y) in enumerate([(-22, 12), (2, 18), (20, 2), (-6, -14)])]; ms += [cyl(2.3, 22, (22, -10, h + 2), n=8, mat='rust', cap='black'), box(12, 10, 10, (-38, d / 2 - 2, 0), 'woodl')]; return join(ms), dict(snow=.75 if snow else 0)
add('hut', lambda: hut(), foot=(62, 46), h=46, hp=500, broken='hut_ruin'); add('hut_b', lambda: hut('b'), foot=(62, 46), h=46, hp=500, broken='hut_ruin'); add('hut_snow', lambda: hut('a', 1), foot=(62, 46), h=46, hp=500, broken='hut_ruin')
def hut_ruin(): R = RND(8); w, d = 60, dy(42); return join([box(w, d, 1.2, (0, 0, 0), 'soil_d'), jag(-w / 2, w / 2, -d / 2 + 2, 0, [30, 34, 22, 12, 16, 8, 5], 'shacka', 3), jag(-d / 2, d / 2, -w / 2 + 2, 0, [28, 16, 8, 4], 'shacka', 3, axis='x'), sticks(R, 12, (-24, 24, -14, 18), 'char', (18, 36), 1.8, (3, 9)), quad((-14, -8, 8), (18, -12, 14), (22, 14, 4), (-10, 16, 2), 'tin_rust'), chunks(R, 14, (-32, 32, -10, 32), ['wood_p', 'char', 'rubble'], (2, 4))]), dict(burn=.35)
add('hut_ruin', hut_ruin, foot=(62, 46), h=16, hp=0)

# ── 담·울타리: 가로 _h, ↘ _d1, 세로 _v, ↙ _d2 ──
def wallpiece(kind, k, broken=0, snow=0):
    p, q, L, a = along(k, 32, 2); R = RND(5 + DIRS[k]); ms = []
    if kind == 'stone':
        if not broken: ms = [box(L, 13, 25, (0, 0, 0), 'stone', taper=(1, .86)), extrude([(-9, 25), (9, 25), (0, 32)], -L / 2, L / 2, 'x', 'tile_p')] + [beam((x, -9, 25.4), (x, 0, 32.4), 2.2, 1.6, 'ridge_t') for x in np.arange(-L / 2 + 3, L / 2, 6)] + [beam((x, 9, 25.4), (x, 0, 32.4), 2.2, 1.6, 'ridge_t') for x in np.arange(-L / 2 + 3, L / 2, 6)] + [tube([(-L / 2, 0, 32.6), (L / 2, 0, 32.6)], 2, 6, 'ridge_t')]
        else: ms = [jag(-L / 2, L / 2, 0, 0, [15, 12, 7, 4, 6, 9, 13], 'stone', 12)] + [rockmesh(4.4, 4, 4, (R.uniform(-L / 2, L / 2), R.choice([-1, 1]) * R.uniform(6, 13), 0), 'rock', i, 7, 10) for i in range(8)] + [chunks(R, 6, (-L / 2, L / 2, -13, 13), ['tile_p', 'rubble'], (2, 4))]
    elif kind == 'brick':
        if not broken: ms = [box(L, 9, 32, (0, 0, 0), 'brick'), box(L, 12, 3.4, (0, 0, 32), 'concrete_p'), box(8, 12, 36, (-L / 2 + 4, 0, 0), 'brick')]
        else: ms = [jag(-L / 2, L / 2, 0, 0, [24, 20, 9, 5, 4, 8, 15], 'brick', 9), chunks(R, 18, (-L / 2, L / 2, -14, 14), ['brick_p', 'brick_p', 'rubble'], (2.4, 4.6))]
    elif kind == 'fence':                                  # 싸리 울타리
        for x in np.arange(-L / 2 + 1, L / 2, 2.15):
            if broken and abs(x) < L * .32: continue
            h = R.uniform(22, 28) * (1 if not broken else .7); w_ = 3.2 if k == 'v' else 1.2; ms.append(tube([(x, R.uniform(-w_, w_), 0), (x + R.uniform(-1.4, 1.4), R.uniform(-w_, w_) * 1.2, h)], [1.25, .75], 5, ['bark', 'wood_p', 'reedt'][R.integers(3)] if 'reedt' in MATS else 'bark'))
        if not broken: ms += [beam((-L / 2, 1.6, z), (L / 2, 1.6, z), 1.5, 2, 'rope') for z in (8, 18)]
        else: ms += [sticks(R, 9, (-L * .4, L * .4, -6, 10), 'bark', (10, 18), .9, (1, 3))]
    return join(ms).rot(a), dict(snow=.85 if snow else 0, thr=3.2 if kind != 'fence' else 2.0)
for kind, H, hp, f in (('stone', 22, 260, 12), ('brick', 26, 300, 10), ('fence', 20, 46, 8)):
    nm = {'stone': 'wall_stone', 'brick': 'wall_brick', 'fence': 'fence'}[kind]
    for k in DIRS:
        ft = {'h': (34, f), 'v': (f, 34)}.get(k, dict(r=14)); ft = 14 if isinstance(ft, dict) else ft
        add(f'{nm}_{k}', lambda kind=kind, k=k: wallpiece(kind, k), foot=ft, h=H, hp=hp, broken=f'{nm}_broken_{k}'); add(f'{nm}_{k}_snow', lambda kind=kind, k=k: wallpiece(kind, k, 0, 1), foot=ft, h=H, hp=hp, broken=f'{nm}_broken_{k}'); add(f'{nm}_broken_{k}', lambda kind=kind, k=k: wallpiece(kind, k, 1), foot=ft, h=6, hp=0)

# ── 장독대·우물·볏가리·전봇대·무덤 ──
def jars(snow=0): return join([box(42, dy(24), 5, (0, 0, 0), 'stone', top='stone_p')] + [jar(x, y, s, m, True, 5) for x, y, s, m in ((-12, -7, .95, 'jar'), (5, -8, 1.05, 'jar'), (16, -5, .7, 'clay'), (-15, 7, .62, 'clay'), (-3, 8, .7, 'jar'), (10, 8, .58, 'jar'))]), dict(snow=.8 if snow else 0)
add('jars', lambda: jars(), foot=14, h=16, hp=46, broken='jars_broken'); add('jars_snow', lambda: jars(1), foot=14, h=16, hp=46, broken='jars_broken')
def shards(): R = RND(4); return join([box(42, dy(24), 5, (0, 0, 0), 'stone', top='stone_p'), jar(-12, -7, .8, 'jar', False, 5)] + [quad(*[(x + a, y + b, 5.4 + c) for a, b, c in ((-3, -2, 0), (2, -3, 1.5), (4, 2, 2.6), (-2, 3, .4))], 'jar' if i % 3 else 'clay').rot(R.uniform(0, 360), 'z', (x, y, 0)) for i, (x, y) in enumerate(zip(R.uniform(-17, 18, 22), R.uniform(-13, 14, 22)))])
add('jars_broken', shards, foot=14, h=6, hp=0)
def well(snow=0): return join([lathe([(17, 0), (17.5, 3), (15.5, 4), (15.5, 17), (16.5, 19), (11, 19), (11, 8), (.01, 8)], 18, (0, 0, 0), 'stone'), cyl(11, .4, (0, 0, 9), n=16, mat='water'), box(3.4, 3.4, 40, (-19, 0, 0), 'wood_p'), box(3.4, 3.4, 40, (19, 0, 0), 'wood_p'), beam((-22, 0, 39), (22, 0, 39), 3.4, 3.4, 'wood_p'), tube([(2, 0, 38), (2, 1, 24)], .8, 5, 'rope'), cyl(4.6, 8, (2, 1, 16), n=10, r2=5.4, mat='woodl', cap='black'), cyl(5.6, 9, (25, 12, 0), n=10, r2=6.6, mat='wood', cap='water')]), dict(snow=.7 if snow else 0)
add('well', lambda: well(), foot=14, h=16, hp=400, broken='well_broken'); add('well_snow', lambda: well(1), foot=14, h=16, hp=400, broken='well_broken'); add('well_broken', lambda: join([lathe([(17, 0), (17.5, 3), (15.5, 4), (15.5, 7), (11, 8), (11, 2), (.01, 2)], 18, (0, 0, 0), 'stone'), sticks(RND(2), 4, (-12, 12, 6, 16), 'wood_p', (16, 26), 1.6, (4, 8))] + [rockmesh(4.4, 4, 4, (np.cos(a) * 19, np.sin(a) * 18, 0), 'rock', i, 7, 10) for i, a in enumerate(np.linspace(0, 6, 9))]), foot=14, h=8, hp=0)
def straw(r=15, h=42, snow=0): return join([lathe([(r * .82, 0), (r * 1.04, 5), (r, h * .4), (r * .78, h * .62), (r * .34, h * .88), (.01, h)], 18, (0, 0, 0), 'straw'), tube([(np.cos(t) * r * 1.02, np.sin(t) * r * 1.02, h * .42) for t in np.linspace(0, 6.283, 17)], 1.1, 5, 'rope'), lathe([(r * .3, h * .86), (r * .16, h * .98), (r * .26, h * 1.12), (.01, h * 1.14)], 10, (0, 0, 0), 'straw')]), dict(snow=.75 if snow else 0)
add('straw', lambda: straw(), foot=13, h=22, hp=45, broken='straw_broken'); add('straw_snow', lambda: straw(15, 42, 1), foot=13, h=22, hp=45, broken='straw_broken'); add('straw_b', lambda: straw(19, 54), foot=17, h=28, hp=60, broken='straw_broken'); add('straw_broken', lambda: join([heap(RND(1), 17, 14, 6, (0, 0, 0), 'straw', 14, 3)]), foot=12, h=5, hp=0)
def sheaves(): return join([join([lathe([(4.2, 0), (2.4, 9), (5, 18), (.01, 19)], 9, (0, 0, 0), 'straw'), tube([(np.cos(t) * 2.8, np.sin(t) * 2.8, 9) for t in np.linspace(0, 6.283, 9)], .8, 4, 'rope')]).rot(q, 'y').move(x, y, 0) for x, y, q in ((-9, 0, 12), (0, -5, 0), (9, 0, -12), (0, 6, 4), (-16, 7, 8), (15, 7, -8))])
add('sheaves', sheaves, foot=13, h=12, hp=25, broken='straw_broken')
def pole(k='a', broken=0):
    if broken: return join([tube([(0, 0, 0), (0, 0, 16)], [4, 3.7], 8, 'bark'), tube([(3, 3, 3), (52, 30, 3)], [3.6, 2.8], 8, 'bark'), beam((40, 14, 4), (52, 38, 4), 3, 3, 'wood_p')] + [tube([(0, 0, 14), (R, S_, 21)], [1.6, .3], 4, 'cut') for R, S_ in ((2, 1), (-2, 0), (0, 2))])
    ms = [cyl(4.2, 140, n=9, r2=3, mat='bark')]
    for z, w in ((128, 44), (116, 34)):
        ms.append(beam((-w / 2, 2.4, z), (w / 2, 2.4, z), 3, 3.4, 'wood_p')); ms += [cyl(1.7, 5, (x, 2.4, z + 1.6), n=7, mat='white') for x in ((-w / 2 + 3), -w / 5, w / 5, (w / 2 - 3))]
    ms += [beam((-10, 2.4, 116), (0, 1, 104), 1.6, 1.6, 'metal'), beam((10, 2.4, 116), (0, 1, 104), 1.6, 1.6, 'metal')]; return join(ms)
add('pole', lambda: pole(), foot=3.5, h=96, hp=60, broken='pole_broken'); add('pole_broken', lambda: pole(broken=1), foot=5, h=10, hp=0); add('pole_snow', lambda: (pole(), dict(snow=.5)), foot=3.5, h=96, hp=60, broken='pole_broken')
def grave(snow=0): return join([ball(17, 15, 13, (0, -2, 0), 18, 'grass' if not snow else 'snow', half=True), box(9, 5, 3, (0, 17, 0), 'stone_p'), box(7, 3.4, 12, (12, 16, 0), 'stone_p')])
add('grave', lambda: grave(), foot=12, h=12); add('grave_snow', lambda: grave(1), foot=12, h=12)
def oxcart(broken=0):
    ms = []
    for s in (1, -1): y = s * 13; ms += [cyl(12.5, 3, (0, y - 1.5, 12.5), 'y', 16, mat='wood_p', cap='wood_p'), cyl(9.6, 3.6, (0, y - 1.8, 12.5), 'y', 16, mat='black'), cyl(3, 5, (0, y - 2.5, 12.5), 'y', 8, mat='wood_p')] + [beam((np.cos(a) * 11, y + s * 1.2, 12.5 + np.sin(a) * 11), (-np.cos(a) * 11, y + s * 1.2, 12.5 - np.sin(a) * 11), 1.8, 1.8, 'wood_p') for a in np.linspace(0, np.pi, 5)[:-1]]
    ms += [box(50, 20, 3, (2, 0, 17), 'woodl_h')] + [beam((-23, s * 10, 23), (27, s * 10, 23), 1.8, 1.8, 'wood_p') for s in (1, -1)] + [box(2, 2, 7, (x, s * 10, 18), 'wood_p') for x in (-20, -4, 12, 25) for s in (1, -1)] + [beam((26, s * 8, 18), (62, s * 5, 13), 2.4, 2.4, 'wood_p') for s in (1, -1)]
    return join(ms)
def bundles(): return join([ball(9, 8, 7, (-10, 0, 25), 12, 'mat_'), ball(8, 7, 6.5, (6, -3, 25), 12, 'cloth_w'), ball(7, 6, 5.5, (17, 3, 24), 12, 'cloth_b'), box(12, 9, 8, (-2, 4, 20), 'woodl')])
add('ox_cart', lambda: oxcart() + bundles(), foot=(56, 26), h=24, hp=90, broken='debris_wood_b'); add('ox_cart_empty', oxcart, foot=(56, 26), h=20, hp=90, broken='debris_wood_b')
add('debris_wood_a', lambda: sticks(RND(6), 8, (-14, 14, -6, 8), 'wood_p', (9, 20), 1.7, (1, 4)), foot=12, h=4, hp=0); add('debris_wood_b', lambda: join([sticks(RND(7), 13, (-22, 22, -10, 12), 'wood_p', (12, 28), 1.8, (1, 6)), cyl(12, 3, (-14, 8, 2), 'z', 16, mat='wood_p', cap='wood_p')]), foot=18, h=6, hp=0)
