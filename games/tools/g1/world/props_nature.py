# 나무·바위·덤불·눈더미
import numpy as np
from mesh import *
from kit import *
from reg import prop, add
S = 1 / SY
# ── 소나무: 붉은 줄기가 굽고, 납작한 솔잎 구름이 층층이 ──
PINES = {   # cl: (x,y,z, 반너비, 반높이, 반깊이)
    'a': dict(path=[(0, 0, 0), (3, 0, 16), (9, -1, 34), (7, -2, 52), (-1, -3, 72), (-4, -3, 90), (-1, -3, 106)], r=[5.8, 4.8, 4.2, 3.7, 3.1, 2.5, 1.6], cl=[(-26, 2, 58, 18, 6.5, 11), (28, 1, 66, 18, 6.5, 11), (-19, -4, 86, 21, 7, 12), (17, -5, 98, 19, 7, 11), (-2, -5, 118, 20, 8, 12)], br=[(3, (-22, 2, 55)), (3, (24, 1, 63)), (4, (-16, -4, 83)), (5, (14, -4, 95))]),
    'b': dict(path=[(0, 0, 0), (-4, 0, 14), (-13, 0, 30), (-17, 0, 47), (-8, -2, 64), (5, -3, 78), (12, -3, 90)], r=[6.2, 5.2, 4.6, 4, 3.3, 2.7, 1.8], cl=[(-40, 3, 52, 16, 6, 10), (24, 2, 58, 21, 6.5, 11), (-26, -3, 80, 19, 7, 11), (14, -5, 103, 24, 8, 13)], br=[(3, (-36, 3, 49)), (4, (20, 2, 55)), (4, (-24, -2, 77))]),
    'c': dict(path=[(0, 0, 0), (1, 0, 14), (3, 0, 28), (0, -1, 44), (1, -1, 60), (0, -1, 76)], r=[4.6, 3.8, 3.3, 2.8, 2.2, 1.3], cl=[(-14, 2, 34, 13, 5.5, 9), (15, 1, 43, 14, 5.5, 9), (-9, -2, 58, 13, 5.5, 9), (8, -2, 70, 12, 5.5, 8), (0, -2, 86, 11, 7, 8)], br=[(2, (-12, 2, 32)), (3, (12, 1, 41)), (3, (-7, -2, 56))]),
}
def pine(k, snow=False, seed=1):
    P = PINES[k]; tr = tube(P['path'], P['r'], 8, 'bark_r'); base = [tr]
    for a in (20, 140, 250): x, y = np.cos(np.radians(a)), np.sin(np.radians(a)); r = P['r'][0]; base.append(tube([(x * r * .5, y * r * .5, 3.5), (x * (r + 3.6), y * (r + 3.6), 0.2)], [r * .52, 1.2], 6, 'bark_r'))
    for i, q in P['br']: a = P['path'][i]; base.append(tube([a, tuple((np.array(a) + q) / 2 + (0, 0, 3)), q], [2.4, 1.9, 1.2], 6, 'bark_r'))
    lv = []
    for j, c in enumerate(P['cl']):                            # 덩어리마다 작은 봉우리 셋을 얹어 구름처럼
        x, y, z, rx, rz, ry = c; bl = [c, (x - rx * .45, y - 1, z + rz * .55, rx * .52, rz * .8, ry * .7), (x + rx * .4, y - 1, z + rz * .4, rx * .5, rz * .75, ry * .7)]; core = blobcore(bl, 'pine', .86); core.grp[:] = 5000 + j; lv.append(core)
        q = leaves(bl, int(rx * 10), 5.6, 'pine', seed + j * 7, jit=.2, shell=(.8, 1.0), needle=1.25); q.grp[:] = 5000 + j; lv.append(q)
        if snow: t = upper(leaves([(a, b, cc + d * .5, e * .96, d * .92, f) for a, b, cc, e, d, f in bl], int(rx * 6), 5.2, 'snow_s', seed + 90 + j, jit=.16), .5); t.grp[:] = 5000 + j; lv.append(t)
    return join(base + lv)
for k in 'abc':
    h = {'a': 64, 'b': 60, 'c': 50}[k]
    add('pine_' + k, lambda k=k: pine(k), foot=6, h=h, hp=95, broken='pine_stump'); add('pine_snow_' + k, lambda k=k: pine(k, True), foot=6, h=h, hp=95, broken='pine_stump_snow')
# ── 활엽수: 둥근 잎 덩어리 ──
BR = {
    'a': dict(path=[(0, 0, 0), (1, 0, 14), (0, 0, 30), (1, -1, 46), (0, -2, 62)], r=[6.6, 5.2, 4.6, 3.8, 2.4], cl=[(-18, 3, 56, 17, 14), (18, 2, 58, 17, 14), (0, 8, 52, 17, 13), (-12, -5, 74, 17, 14), (13, -5, 76, 16, 14), (0, -6, 90, 15, 12)], br=[(2, 0, (-17, 2, 54)), (2, 0, (17, 1, 56)), (3, 0, (0, 7, 52)), (3, 0, (-10, -4, 74)), (3, 0, (11, -4, 75)), (4, 0, (0, -5, 84))]),
    'b': dict(path=[(0, 0, 0), (-1, 0, 16), (1, 0, 34), (2, -1, 52), (1, -2, 72), (0, -2, 86)], r=[5.8, 4.6, 4, 3.4, 2.6, 1.6], cl=[(-12, 3, 50, 14, 13), (13, 2, 56, 14, 13), (-9, 0, 72, 15, 14), (10, -3, 78, 14, 14), (0, -4, 95, 13, 13), (0, -5, 109, 9, 9)], br=[(2, 0, (-12, 2, 50)), (2, 0, (12, 1, 55)), (3, 0, (-9, 0, 70)), (3, 0, (9, -3, 77)), (5, 0, (0, -4, 100))]),
}
LM = dict(spring=('leaf_y', 'leaf', .35), summer=('leaf', None, 0), autumn=('leaf_o', 'leaf_g', .4))
def winter_tree(k, seed):
    R = RND(seed); P = BR[k]; ms = [tube(P['path'][:4], P['r'][:4], 8, 'bark_d')]
    for a in (30, 150, 260): x, y = np.cos(np.radians(a)), np.sin(np.radians(a)); r = P['r'][0]; ms.append(tube([(x * r * .5, y * r * .5, 4), (x * (r + 4), y * (r + 4), 0.2)], [r * .5, 1.2], 6, 'bark_d'))
    t = np.array(P['path'][3], float); w = .95 if k == 'a' else .55
    for i, (dx, z, L) in enumerate([(-w, .34, 24), (w, .36, 24), (-w * .55, .2, 20), (w * .6, .24, 21), (.05, 0, 25)]): s = np.array(P['path'][2], float) * z * 2 + t * (1 - z * 2); branch(s, (dx, R.uniform(-.25, .35), 1), L, 2.5 if i < 4 else 2.9, R, 'bark_d', 2, .22, .55, ms, .6)
    return join(ms)
def broad(k, season, seed=3, tone=None):
    if season == 'winter': return winter_tree(k, 4 if k == 'a' else 8)
    P = BR[k]; bark = 'bark'; ms = [tube(P['path'], P['r'], 8, bark)]
    for a in (30, 150, 260): x, y = np.cos(np.radians(a)), np.sin(np.radians(a)); r = P['r'][0]; ms.append(tube([(x * r * .5, y * r * .5, 4), (x * (r + 4), y * (r + 4), 0.2)], [r * .5, 1.2], 6, bark))
    R = RND(seed)
    for i, dz, q in P['br']:
        a = np.array(P['path'][i], float); q = np.array(q, float); m = (a + q) / 2 + (0, 0, 2); ms.append(tube([a, m, q], [2.5, 1.9, 1.2 if season != 'winter' else 1.0], 6, bark))
    m1, m2, p = LM[season]; m1 = tone or m1; ms.append(blobcore(P['cl'], m1, .84))
    for j, c in enumerate(P['cl']): ms.append(leaves([c], int(c[3] * 9.5), 4.9, m1, seed + j * 5, jit=.24, mats2=(m2, p) if m2 else None, shell=(.88, 1.1)))
    return join(ms)
for k in 'ab':
    for s in ('spring', 'summer', 'autumn', 'winter'): add(f'broad_{s}_{k}', lambda k=k, s=s: (broad(k, s), {} if s != 'winter' else dict(thr=2.4)), foot=6.5, h=62, hp=105, broken='stump_a' if s != 'winter' else 'stump_b')
    add(f'broad_winter_snow_{k}', lambda k=k: (broad(k, 'winter'), dict(snow=.55, thr=2.4)), foot=6.5, h=62, hp=105, broken='stump_snow')
def deadtree(k):                                               # 포탄에 꺾여 탄 나무
    R = RND(5 if k == 'a' else 9); P = [(0, 0, 0), (1, 0, 14), (3, 0, 30), (2, -1, 46), (5, -1, 58)] if k == 'a' else [(0, 0, 0), (-2, 0, 13), (-1, 0, 28), (-5, 0, 40), (-10, 0, 47)]
    ms = [tube(P, [6, 4.8, 4.2, 3.6, 2.2] if k == 'a' else [5.6, 4.6, 4, 3.2, 1.6], 7, 'bark_d')]
    for a in (30, 150, 260): x, y = np.cos(np.radians(a)), np.sin(np.radians(a)); ms.append(tube([(x * 3, y * 3, 4), (x * 10, y * 10, 0.2)], [2.9, 1.1], 6, 'bark_d'))
    for i, q in ([(2, (-15, 2, 44)), (3, (17, 0, 58)), (3, (-9, -2, 64))] if k == 'a' else [(2, (12, 1, 40)), (3, (6, -1, 56))]): a = np.array(P[i], float); q = np.array(q, float); ms.append(tube([a, (a + q) / 2 + (0, 0, 2), q], [2.6, 1.9, .8], 6, 'bark_d')); d = R.normal(size=3) * 4 + (0, 0, 7); m = (a + q) / 2; ms.append(tube([m, m + d], [1.3, .6], 5, 'bark_d'))
    t = np.array(P[-1], float)
    for i in range(4): d = np.array([R.uniform(-2.4, 2.4), R.uniform(-1.5, 1.5), R.uniform(4, 10)]); ms.append(tube([t + (0, 0, -2), t + d], [1.4, .3], 4, 'cut' if i % 2 else 'bark_d'))
    return join(ms), dict(burn=.42)
add('deadtree_a', lambda: deadtree('a'), foot=5, h=56, hp=60, broken='stump_b'); add('deadtree_b', lambda: deadtree('b'), foot=5, h=44, hp=60, broken='stump_b')
def snowy(fn, k=.6): return lambda: (lambda r: (r[0], dict(r[1], snow=k)) if isinstance(r, tuple) else (r, dict(snow=k)))(fn())
add('deadtree_snow_a', snowy(lambda: deadtree('a'), .5), foot=5, h=56, hp=60, broken='stump_snow'); add('deadtree_snow_b', snowy(lambda: deadtree('b'), .5), foot=5, h=44, hp=60, broken='stump_snow')
# ── 느티나무(당산나무): 큰 그늘, 새끼줄에 한지 조각 ──
def zelkova(season='summer', snow=0):
    R = RND(12); bark = 'bark_d'; ms = [tube([(0, 0, 0), (1, 0, 16), (0, 0, 32), (-1, 0, 48)], [17, 12.5, 11.5, 11], 12, bark)]
    for a in (10, 70, 130, 200, 260, 320): x, y = np.cos(np.radians(a)), np.sin(np.radians(a)); ms.append(tube([(x * 9, y * 9, 9), (x * 17, y * 17, 3.4), (x * 26, y * 26, 0)], [5.8, 4.2, 1.6], 7, bark))
    cl = [(-44, 8, 80, 25, 19), (44, 7, 82, 25, 19), (-18, 18, 76, 25, 18), (20, 18, 78, 25, 18), (-30, -8, 102, 26, 20), (30, -8, 104, 26, 20), (0, 6, 98, 27, 20), (-10, -14, 124, 25, 19), (16, -14, 124, 24, 18), (0, -8, 138, 18, 13)]
    if season == 'winter':
        for i, (dx, dy_, L) in enumerate([(-1.25, .15, 34), (1.25, .1, 34), (-.7, .6, 28), (.75, .6, 28), (-.55, -.3, 36), (.6, -.3, 36), (0, .2, 34)]): branch((np.clip(dx * 6, -7, 7), 0, 42), (dx, dy_, .95), L, 5.6, R, bark, 3, .16, .6, ms, .65)
    else:
        for x, y, z, rx, rz in cl: q = np.array([x * .86, y * .8, z - rz * .3]); a = np.array([np.clip(x * .14, -6, 6), 0, 44.]); ms.append(tube([a, (a + q) / 2 + (0, 0, 5), q], [6.4, 4.4, 2.2], 7, bark))
        m1, m2, p = dict(summer=('leaf', None, 0), autumn=('leaf_g', 'leaf_o', .45))[season]; ms.append(blobcore(cl, m1, .86))
        for j, c in enumerate(cl): ms.append(leaves([c], int(c[3] * 14), 5.4, m1, 30 + j * 3, jit=.22, mats2=(m2, p) if m2 else None, shell=(.9, 1.08)))
    ms.append(tube([(np.cos(t) * 13.4 + .3, np.sin(t) * 13.4, 27 + 1.2 * np.sin(t * 3)) for t in np.linspace(0, 2 * np.pi, 19)], 1.9, 6, 'rope'))
    for t in np.linspace(.25, np.pi - .25, 5): x, y = np.cos(t) * 14.6, np.sin(t) * 14.6; ms.append(box(4.6, 1.2, 9, (x, y + 1.2, 16), ['cloth_w', 'cloth_r', 'cloth_w', 'cloth_b', 'cloth_w'][int(t * 5 / 3.2) % 5]))
    return join(ms), dict(snow=snow, thr=3.2 if season != 'winter' else 2.4)
add('zelkova', lambda: zelkova(), foot=13, h=96, hp=420, broken='zelkova_stump'); add('zelkova_autumn', lambda: zelkova('autumn'), foot=13, h=96, hp=420, broken='zelkova_stump'); add('zelkova_winter', lambda: zelkova('winter'), foot=13, h=96, hp=420, broken='zelkova_stump'); add('zelkova_snow', lambda: zelkova('winter', .5), foot=13, h=96, hp=420, broken='zelkova_stump')
# ── 그루터기·통나무 ──
def stump(r=8, h=10, bark='bark', jag=0, seed=2):
    R = RND(seed); ms = [cyl(r * 1.14, h, n=12, r2=r, mat=bark, cap='cut')]
    ms[0].warp(lambda V: V)
    for a in (20, 95, 170, 250, 320): x, y = np.cos(np.radians(a)), np.sin(np.radians(a)); ms.append(tube([(x * r * .7, y * r * .7, 4), (x * (r + 5), y * (r + 5), 0.1)], [r * .4, 1.2], 6, bark))
    if jag:
        for i in range(7): a = R.uniform(0, 6.28); q = R.uniform(.2, .8) * r; x, y = np.cos(a) * q, np.sin(a) * q; ms.append(tube([(x, y, h - 1), (x * 1.1 + R.uniform(-1, 1), y * 1.1, h + R.uniform(4, 12))], [2.2, .4], 5, 'cut' if i % 3 else bark))
    else: ms.append(cyl(r * .55, .25, (0, 0, h), n=10, mat='woodl_p')); ms.append(cyl(r * .3, .3, (0, 0, h + .2), n=8, mat='cut'))
    return join(ms)
add('stump_a', lambda: stump(), foot=8, h=9, hp=120); add('stump_b', lambda: (stump(7, 12, 'bark_d', 1), dict(burn=.4)), foot=8, h=12, hp=120); add('stump_snow', lambda: (stump(7.5, 11, 'bark_d', 1, 4), dict(snow=.75)), foot=8, h=11, hp=120)
add('pine_stump', lambda: stump(6.4, 13, 'bark_r', 1, 6), foot=7, h=12, hp=100); add('pine_stump_snow', lambda: (stump(6.4, 13, 'bark_r', 1, 6), dict(snow=.75)), foot=7, h=12, hp=100); add('zelkova_stump', lambda: (stump(16, 18, 'bark_d', 1, 8), dict(burn=.3)), foot=15, h=18, hp=400)
def log(n=1):
    ms = [cyl(6.2, 44, (-22, 0, 6), 'x', 12, 5.6, 'bark', 'cut')]; ms.append(cyl(3.2, .6, (22, 0, 6), 'x', 10, mat='woodl_p')); ms.append(tube([(-4, 0, 9), (-7, 3, 17)], [2.2, 1.4], 6, 'bark'))
    return join(ms).rot(16)
add('log_a', lambda: log(), foot=(44, 10), h=10, hp=140, broken='debris_wood_a'); add('log_a_snow', lambda: (log(), dict(snow=.7)), foot=(44, 10), h=10, hp=140, broken='debris_wood_a')
# ── 바위 ──
def rocks(L, mat='rock'): return join([rockmesh(rx, ry, rz, (x, y, 0), mat, s, 11, 18, smooth=False) for x, y, rx, ry, rz, s in L])
ROCK = dict(rock_a=[(0, 0, 13, 13, 21, 3), (13, 7, 6, 6, 8, 8)], rock_b=[(-4, 0, 11, 11, 15, 12), (8, 3, 9, 10, 19, 5), (-13, 8, 5, 5, 6, 9)], rock_big_a=[(-6, -3, 22, 21, 38, 21), (16, 5, 14, 14, 22, 14), (-22, 11, 8, 8, 10, 6)], rock_big_b=[(6, -4, 21, 19, 34, 33), (-15, 3, 15, 15, 27, 18), (22, 12, 8, 8, 9, 2), (-2, 15, 9, 8, 10, 25)])
for id, L in ROCK.items(): add(id, lambda L=L: rocks(L), foot=20 if 'big' in id else 11, h=28 if 'big' in id else 16)
add('rock_snow', lambda: (rocks(ROCK['rock_a']), dict(snow=1)), foot=11, h=16); add('rock_snow_b', lambda: (rocks(ROCK['rock_b']), dict(snow=1)), foot=11, h=16); add('rock_big_snow', lambda: (rocks(ROCK['rock_big_a']), dict(snow=1)), foot=20, h=28); add('rock_big_snow_b', lambda: (rocks(ROCK['rock_big_b']), dict(snow=1)), foot=20, h=28)
# ── 덤불·갈대·억새·눈더미 ──
def bush(mat='leaf', m2=None, seed=2, snow=False, dry=False):
    cl = [(-8, 0, 7, 9.5, 8.5), (8, 1, 7, 9.5, 8), (0, -3, 11, 10, 9.5), (1, 6, 5, 9, 7)]; ms = [blobcore(cl, mat, .8)]
    for j, c in enumerate(cl): ms.append(leaves([c], 78, 4.2, mat, seed + j, jit=.26, mats2=m2, shell=(.85, 1.12)))
    if snow:
        for j, c in enumerate(cl[:3]):
            s = leaves([(c[0], c[1], c[2] + 3, c[3] * .92, c[4] * .85)], 40, 4.6, 'snow_s', 50 + j, jit=.2); f = (s.N0[:, 2] > .4)[s.F].all(1); s.F = s.F[f]; s.mat, s.grp, s.sm, s.ln = s.mat[f], s.grp[f], s.sm[f], s.ln[f]; ms.append(s)
    return join(ms)
add('bush_a', lambda: bush(), foot=11, h=12, hp=25, broken='bush_broken'); add('bush_autumn', lambda: bush('leaf_g', ('leaf_o', .4), 4), foot=11, h=12, hp=25, broken='bush_broken'); add('bush_snow', lambda: bush('leaf_burnt', None, 6, True), foot=11, h=12, hp=25, broken='bush_broken'); add('bush_spring', lambda: bush('leaf_y', ('leaf', .3), 7), foot=11, h=12, hp=25, broken='bush_broken')
def azalea(): m = bush('leaf_y', ('leaf', .4), 9); f = leaves([(-8, 0, 8, 10, 8.8), (8, 1, 8, 10, 8.4), (0, -3, 12, 10.5, 9.8), (1, 6, 6, 9.5, 7.5)], 78, 2.5, 'azalea', 3, jit=.2, shell=(1.0, 1.2)); return m + f
import mats; mats.mat('azalea', '#8c3a5e #b0507a #d06f98 #e694b4 #f7c3d4', None, orphan=0, out=.3, edge=0)
add('bush_azalea', azalea, foot=11, h=12, hp=25, broken='bush_broken')
def twigs(seed, n, mat, w=12, h=8, r=.8):
    R = RND(seed); return join([tube([(x, y, 0.3), (x + R.uniform(-5, 5), y + R.uniform(-3, 3), R.uniform(.4, 1) * h)], [r, r * .5], 4, mat) for x, y in zip(R.uniform(-w, w, n), R.uniform(-w * .6, w * .6, n))])
add('bush_broken', lambda: twigs(3, 14, 'bark'), foot=9, h=5)
def snowpile(): return join([ball(16, 13, 12, (-4, 0, 0), 16, 'snow', half=True), ball(12, 10, 9, (12, 4, 0), 14, 'snow', half=True), ball(8, 7, 5, (-18, 6, 0), 12, 'snow', half=True)]).one().warp(lambda V: V + mesh.noise3(V, .11, 3)[:, None] * [1.5, 1.5, 1.2])
add('snowpile', snowpile, foot=15, h=12, hp=60, broken='snowpile_broken'); add('snowpile_b', lambda: join([ball(24, 11, 12, (0, 0, 0), 18, 'snow', half=True), ball(11, 8, 7, (20, 5, 0), 12, 'snow', half=True)]).one().warp(lambda V: V + mesh.noise3(V, .1, 8)[:, None] * [1.5, 1.5, 1.4]), foot=(48, 18), h=12, hp=60, broken='snowpile_broken')
add('snowpile_broken', lambda: join([ball(6, 5, 3.5, (x, y, 0), 10, 'snow', half=True) for x, y in ((-12, 2), (-2, -5), (7, 5), (14, -1))]), foot=12, h=4)
def reed(n, seed, mat, tip, h=26, w=9):
    R = RND(seed); ms = []
    for i in range(n):
        x, y = R.uniform(-w, w), R.uniform(-w * .5, w * .5); d = R.uniform(-5, 7); H = h * R.uniform(.7, 1.1); ms.append(tube([(x, y, 0), (x + d * .3, y, H * .55), (x + d, y, H)], [.95, .8, .55], 4, mat))
        if tip and i % 2 == 0: ms.append(tube([(x + d, y, H - 1), (x + d * 1.5 + 2, y, H + 6)], [1.5, .7], 5, tip))
    return join(ms)
mats.mat('reedg', '#38502f #4f6b3c #6b8a4c #8ca75f #b0c47e', None, orphan=0, edge=0, out=.5); mats.mat('reedt', '#6b5130 #8f7245 #b7995f #d3b981 #ecdcae', None, orphan=0, edge=0, out=.4); mats.mat('plume', '#8f8369 #b3a78a #d0c6aa #e6dfc8 #f8f4e6', None, orphan=0, edge=0, out=.35)
add('reed_a', lambda: reed(13, 1, 'reedg', 'reedt'), h=18, flat=True); add('reed_b', lambda: reed(9, 4, 'reedg', 'reedt', 22, 6), h=16, flat=True); add('reed_au_a', lambda: reed(13, 2, 'reedt', 'plume'), h=18, flat=True); add('reed_au_b', lambda: reed(9, 7, 'reedt', 'plume', 22, 6), h=16, flat=True); add('pampas', lambda: reed(11, 11, 'reedt', 'plume', 24, 5), h=16, flat=True)
