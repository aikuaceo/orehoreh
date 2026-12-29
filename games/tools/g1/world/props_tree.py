# 미루나무: 1950년 신작로 양옆에 늘어선 키 크고 좁은 나무(여름·가을)
import numpy as np
from mesh import *
from kit import *
import reg
def poplar(k, season='summer'):
    R = np.random.default_rng(21 if k == 'a' else 34); top = 196 if k == 'a' else 172; ln = 5 if k == 'a' else -4; bark = 'bark'
    ms = [tube([(0, 0, 0), (ln * .1, 0, top * .2), (ln * .4, 0, top * .5), (ln * .8, 0, top * .86)], [5.6, 4.4, 3.4, 1.6], 8, bark)]
    for a in (40, 160, 270): x, y = np.cos(np.radians(a)), np.sin(np.radians(a)); ms.append(tube([(x * 3, y * 3, 5), (x * 9.5, y * 9.5, .2)], [2.8, 1.1], 6, bark))
    n = 10; cl = []
    for i in range(n):
        u = i / (n - 1); r = np.interp(u, [0, .16, .4, .66, .86, 1], [8.5, 13, 16, 14.5, 10.5, 6]) * (1 if k == 'a' else 1.04); z = 40 + (top - 46) * u
        cl.append((ln * (.2 + .6 * u) + R.uniform(-3, 3) * (1 - u * .6), R.uniform(-2, 2), z, r, 13.5))
    for x, y, z, r, _ in cl[:-2]:
        s = 1 if R.random() > .5 else -1; ms.append(tube([(ln * .4, 0, z - 16), (s * r * .5, 1, z - 3), (s * r * .72, 2, z + 8)], [2, 1.4, .8], 5, bark))
    m1, m2, p = dict(summer=('leaf', 'leaf_y', .16), autumn=('leaf_g', 'leaf_o', .3))[season]; ms.append(blobcore(cl, m1, .84))
    for j, c in enumerate(cl): ms.append(leaves([c], int(c[3] * 10.5), 4.6, m1, 60 + j * 7, jit=.24, mats2=(m2, p), shell=(.88, 1.12)))
    return join(ms)
for k in 'ab':
    reg.add(f'poplar_{k}', lambda k=k: poplar(k), foot=6, h=120, hp=90, broken='stump_a')
    reg.add(f'poplar_autumn_{k}', lambda k=k: poplar(k, 'autumn'), foot=6, h=120, hp=90, broken='stump_a')
