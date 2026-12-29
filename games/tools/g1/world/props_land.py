"""이름난 건물: 서울 중앙청, 평양 대동문. 부서지지 않는 배경 건물이다."""
import numpy as np
from mesh import *; import mats, mesh, pix; from pix import SY, CY; from kit import *; from reg import add; from props_build import win2, arch
from props_war import flagpic, TG
mats.mat('granite', '#5b5963 #838089 #aba79f #cbc5b6 #e8e2cf', lambda u, v, P, N: mats.t_block(u, v, P, N, 20, 11) * .62); mats.mat('granite_p', '#5b5963 #838089 #aba79f #cbc5b6 #e8e2cf', None)
mats.mat('copper', '#243f42 #38605c #528578 #7aa792 #a9cbae', lambda u, v, P, N: np.where(np.floor(np.degrees(np.arctan2(P[:, 1], P[:, 0]))) % 24 < 3, -.8, 0)); mats.mat('copper_p', '#243f42 #38605c #528578 #7aa792 #a9cbae', None); mats.mat('roof_g', '#4a4950 #67666a #838079 #9b978b #b4afa0', lambda u, v, P, N: np.where((np.floor(P[:, 0]) % 26 == 0) | (np.floor(P[:, 1]) % 22 == 0), -.7, 0))
def capitol():
    w, d, H = 258, dy(84), 76; F = d / 2; ms = [box(w + 14, d + 14, 5, (0, 0, 0), 'granite_p'), box(w + 6, d + 6, 6, (0, 0, 5), 'granite'), box(w, d, H, (0, 0, 9), 'granite', top='roof_g')]
    for z, t in ((30, 1.6), (57, 1.6)): ms.append(box(w + 2, d + 2, t, (0, 0, z), 'granite_p'))
    ms += [box(w + 7, d + 7, 4, (0, 0, H + 7), 'granite_p'), box(w + 2, 4, 7, (0, F - 1, H + 11), 'granite_p'), box(4, d, 7, (-w / 2 + 1, 0, H + 11), 'granite_p'), box(4, d, 7, (w / 2 - 1, 0, H + 11), 'granite_p'), box(w + 2, 4, 7, (0, -F + 1, H + 11), 'granite_p'), box(w - 12, d - 10, 5, (0, 0, H + 6), 'granite_p', top='roof_g')]
    for x in [s * k for s in (1, -1) for k in (48, 61, 74, 87)]: ms += [arch(x, F, 12, 7, 15, 'glass_d', 'granite_p'), win2(x, F, 35, 6.4, 15, 'granite_p', 'glass_d'), win2(x, F, 62, 6.4, 13, 'granite_p', 'glass_d')]
    for s in (1, -1):                                       # 양 끝의 앞으로 나온 채와 작은 둥근 지붕
        X = s * (w / 2 - 17); ms += [box(38, d + 12, H + 12, (X, 0, 7), 'granite', top='roof_g'), box(42, d + 16, 4, (X, 0, H + 17), 'granite_p'), box(34, 34, 7, (X, F - 12, H + 20), 'granite_p'), cyl(11, 8, (X, F - 12, H + 27), n=18, mat='granite_p'), lathe([(12.4, 0), (12, 3), (10, 8), (6.4, 12), (2.2, 14.4), (1.8, 17), (0, 20)], 18, (X, F - 12, H + 35), 'copper_p')]
        for x in (-9, 9): ms += [arch(X + x, F + 6, 12, 8, 17, 'glass_d', 'granite_p'), win2(X + x, F + 6, 36, 7, 15, 'granite_p', 'glass_d'), win2(X + x, F + 6, 63, 7, 13, 'granite_p', 'glass_d')]
        ms += [box(3, 3, H, (X + x, F + 6.6, 9), 'granite_p') for x in (-17, 0, 17)]
    ms += [box(84, d + 14, H + 14, (0, 0, 7), 'granite', top='roof_g'), box(88, d + 18, 4, (0, 0, H + 19), 'granite_p')]     # 가운데 채: 돌계단과 여덟 기둥, 평평한 앞 지붕
    ms += [box(96 - 6 * k, 34 - 5 * k, 3.2, (0, F + 16 - 2.4 * k, 3 * k), 'granite_p') for k in range(4)] + [box(78, 3, 48, (0, F + 7.5, 12), 'black')] + [arch(x, F + 9, 12, 11, 26, 'glass_d', 'granite_p') for x in (-24, 0, 24)] + [win2(x, F + 9, 46, 10, 11, 'granite_p', 'glass_d') for x in (-24, 0, 24)]
    ms += [cyl(3.5, 49, (x, F + 20, 12), n=12, r2=3, mat='granite_p') for x in (-36, -28, -12, -4.5, 4.5, 12, 28, 36)] + [box(84, 18, 6, (0, F + 14, 60), 'granite_p'), box(88, 21, 3.4, (0, F + 14, 66), 'granite_p'), box(80, 3, 6, (0, F + 22, 69), 'granite_p')] + [win2(x, F + 7, 73, 9, 12, 'granite_p', 'glass_d') for x in (-26, 0, 26)]
    z = H + 22; ms += [box(62, 62, 9, (0, 2, z), 'granite_p', top='roof_g'), cyl(27, 5, (0, 2, z + 9), n=28, mat='granite_p'), cyl(22, 21, (0, 2, z + 14), n=28, mat='granite')]      # 가운데 둥근 지붕
    ms += [cyl(1.7, 20, (25 * np.cos(a), 2 + 25 * np.sin(a), z + 14), n=8, mat='granite_p') for a in np.linspace(0, 2 * np.pi, 17)[:-1]] + [box(5, 1.6, 12, (22.6 * np.cos(a), 2 + 22.6 * np.sin(a), z + 18), 'black').rot(0) for a in np.linspace(.2, np.pi - .2, 6)] + [cyl(28, 4, (0, 2, z + 34), n=28, mat='granite_p')]
    dm = lathe([(26, 0), (25.6, 5), (24, 13), (20.4, 22), (15, 30), (8.6, 36), (5.6, 38)], 30, (0, 2, z + 38), 'copper'); ms += [dm, cyl(5.6, 9, (0, 2, z + 75), n=14, mat='granite_p'), cyl(7, 1.6, (0, 2, z + 84), n=14, mat='copper_p'), lathe([(6, 0), (4.6, 4), (1.6, 7), (1, 12), (0, 15)], 12, (0, 2, z + 85), 'copper_p')]
    return join(ms), dict(burn=.10)
add('capitol', capitol, foot=(270, 98), h=150, hp=99999)
# 중앙청 둥근 지붕 꼭대기에 휘날리는 태극기: 건물과 같은 자리(y 를 .1 칸 아래)에 놓으면 지붕 위에 선다
def flag_top(cells, z, pole=30, colors=None):
    def f(i):
        r = flagpic(cells, i, polh=pole, colors=colors); im = r['img']; up = int(round(z * CY)); h, w = im.shape[:2]; B = np.zeros((h + up, w, 4), np.uint8); B[:h] = im; B[-1, r['ax'], :] = (28, 21, 18, 1); return dict(img=B, ax=r['ax'], ay=r['ay'] + up)
    return f
add('flag_capitol', flag_top(TG, 76 + 22 + 98), foot=3, h=10, hp=99999, frames=4, fps=6)
mats.mat('gstone', '#4f4b4e #757069 #9c958a #bfb7a6 #ddd5c0', lambda u, v, P, N: mats.t_block(u, v, P, N, 24, 12) * 1.05)
def gate():
    w, d, H = 154, dy(60), 50; F = d / 2; tp = .93; ms = [box(w + 8, d + 8, 4, (0, 0, 0), 'block'), box(w, d, H, (0, 0, 4), 'gstone', taper=tp)]
    ms += [arch(0, F - 1.0, 4, 42, 42, 'black', 'granite_p'), arch(0, F + .4, 4, 33, 36, 'black', 'granite_p')]
    T = w * tp / 2; D_ = d * tp / 2; z = H + 4; ms += [box(2 * T + 4, 2 * D_ + 4, 3, (0, 0, z), 'granite_p')]
    for x in np.arange(-T + 7, T - 2, 14.2): ms += [box(12.2, 4.4, 9, (x, D_ - 1.2, z + 3), 'gstone'), box(13.4, 5.4, 2.4, (x, D_ - 1.2, z + 12), 'tile_p')]
    for y in np.arange(-D_ + 7, D_ - 4, 13): ms += [box(4.4, 11.4, 9, (s * (T - 1.4), y, z + 3), 'gstone') for s in (1, -1)] + [box(5.4, 12.6, 2.4, (s * (T - 1.4), y, z + 12), 'tile_p') for s in (1, -1)]
    a, b = 48, 17; z += 3; ms += [box(2 * a + 8, 2 * b + 8, 4, (0, -4, z), 'granite_p'), box(2 * a - 4, 2 * b - 10, 40, (0, -7, z + 4), 'black')]                                 # 아래층: 붉은 기둥과 난간
    ms += [cyl(2.7, 42, (x, s * b - 4, z + 4), n=9, mat='dan_red') for s in (1, -1) for x in np.linspace(-a, a, 6)] + [box(2 * a, 2, 2.4, (0, b - 4, z + 14), 'dan_grn'), box(2 * a, 2, 2, (0, b - 4, z + 7), 'dan_red')] + [box(2, 1.6, 9, (x, b - 4, z + 5), 'dan_grn') for x in np.linspace(-a + 5, a - 5, 19)] + [box(2 * a + 5, 2 * b + 4, 7, (0, -4, z + 41), 'dan')]
    ms.append(tile_roof(a + 13, b + 12, 13, z + 49, r=a - 4, hs=.9, lift=6, ridge=False).move(0, -4, 0))
    a2, b2 = 38, 11; z2 = z + 59; ms += [box(2 * a2 - 2, 2 * b2 - 4, 34, (0, -6, z2), 'black')] + [cyl(2.4, 34, (x, s * b2 - 6, z2), n=9, mat='dan_red') for s in (1, -1) for x in np.linspace(-a2, a2, 6)] + [box(2 * a2, 2, 2.2, (0, b2 - 6, z2 + 11), 'dan_grn'), box(2 * a2 + 5, 2 * b2 + 5, 7, (0, -6, z2 + 31), 'dan')]
    ms += [tile_roof(a2 + 15, b2 + 13, 24, z2 + 39, r=a2 - 2, lift=8).move(0, -6, 0), box(42, 2, 17, (0, b2 - 1.4, z2 + 14), 'dan_red'), box(38, 2.6, 13.4, (0, b2 - 1, z2 + 15.8), 'black'), stamp((0, b2 + .8, z2 + 22.6), '대동문', '#e9d9a4', 9)]
    return join([m for m in ms if not isinstance(m, tuple)]), dict(stamps=[m for m in ms if isinstance(m, tuple)])
mats.mat('dan_red', '#4a1c1e #6f2a26 #943b2d #b55438 #cf7a50', None); mats.mat('dan_grn', '#1c3a38 #2a5650 #3c7668 #5a987f #86bb98', None)
mats.mat('dan', '#1c3a38 #2a5650 #3c7668 #5a987f #86bb98', lambda u, v, P, N: np.where(np.floor(P[:, 0] + P[:, 1]) % 8 < 2, 1.3, np.where(np.floor(P[:, 0] + P[:, 1]) % 8 == 4, -1.2, 0)))
add('gate_a', gate, foot=(158, 74), h=110, hp=99999)
