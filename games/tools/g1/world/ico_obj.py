# 아이콘용 물건 모형. 아이콘 공간: x 오른쪽, y 위, z 보는 쪽(앞). 단위는 자유, obj() 의 배율로 맞춘다
import numpy as np, mesh, mats, pix, kit, veh, veh2, veh3
from mesh import box, cyl, ball, join, Mesh, tube, extrude, lathe, beam, quad, tri, surf
mat = mats.mat
mat('gunm', '#16181d #2a2e35 #454b54 #69717a #9aa3a8', None); mat('gunl', '#24272d #434951 #6a737b #98a1a6 #ccd3d2', None); mat('blade', '#3b454f #6c7a85 #a3b0b7 #d3dcdd #fbfdf8', None); mat('stockw', '#371c12 #5a2f1b #86492a #ad6a3d #d29358', None); mat('stockd', '#2d1a13 #4a2c1d #6f452b #936340 #b98a5c', None)
mat('olive', '#1f2417 #353d24 #525c35 #75804a #a0a86c', None); mat('khaki', '#3d331f #62553a #8f7f58 #b9a87a #ddcfa2', None); mat('leath', '#2a1610 #4b291a #744328 #a06640 #cb9462', None); mat('gold', '#4a2a10 #7f4f18 #bd7f24 #e6b13e #fbe38c', None); mat('paperw', '#7a6a4c #a8966e #d3c295 #ebdfb8 #fbf5dc', None); mat('redc', '#4a1414 #7a201c #ad3428 #d65a3e #f08c66', None); mat('bluec', '#16243c #243f66 #38619a #5f8dc4 #9cc1e4', None); mat('whit', '#6d6a68 #a19c94 #cfc9bd #ebe6da #ffffff', None); mat('greenc', '#17301f #26502f #3f7844 #66a35c #a0cf84', None); mat('skinc', '#6b3520 #a05a38 #cf8a5c #ecb587 #ffdcb4', None); mat('fur', '#2c1f16 #4d3826 #75593c #9c7d57 #c5a67b', None); mat('stonec', '#2d2c30 #4a494c #6e6c6b #979389 #c2bdae', None); mat('dirtc', '#2a1b14 #472f21 #6b4a33 #916a48 #b89066', None); mat('grassc', '#22331f #38522c #55753c #7c9b4f #abc070', None); mat('snowc', '#7489a5 #9db2c8 #c4d4e1 #e3ecf2 #ffffff', None); mat('watc', '#16304a #25506e #3b7592 #63a0b4 #a8d2d8', None); mat('glas', '#1d3444 #33596c #5588 #88b8c4 #d8f0ee'.replace('#5588 ', '#558899 '), None)
def face(m): return m.warp(lambda V: np.stack([V[:, 0], -pix.SY * V[:, 1] + pix.CY * V[:, 2], pix.CY * V[:, 1] + pix.SY * V[:, 2]], 1))
def turn(m, yaw=0, pitch=0, roll=0):                          # 도. yaw + = 오른쪽 면이 보이게, pitch + = 윗면이 보이게, roll + = 시계 반대 방향
    a, b, c = np.radians([yaw, pitch, roll]); Ry = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]]); Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); R = Rz @ Rx @ Ry; return m.warp(lambda V: V @ R.T)
def draw(m, s=1.0, at=(0, 0), yaw=0, pitch=0, roll=0, size=48, center=True, fit=0, **k):
    m = turn(m, yaw, pitch, roll); lo, hi = m.bounds(); s = min(s, fit / (hi[0] - lo[0]), fit / (hi[1] - lo[1])) if fit else s; m = m.scale(s); lo, hi = m.bounds()   # at: 가운데에서 오른쪽·위로. fit: 이 크기를 넘지 않게 줄임
    if center: m = m.move(-(lo[0] + hi[0]) / 2 + at[0], -(lo[1] + hi[1]) / 2 + at[1], 0)
    else: m = m.move(at[0], at[1], 0)
    h = size / 2; return pix.render(face(m), clip=(-int(h), -int(h), size - int(h), size - int(h)), ground=False, **k)['img']
X = lambda poly, z0, z1, m, **k: extrude(poly, z0, z1, 'z', m, **k)
def rod(x0, x1, y, r, m, z=0, n=10, r2=None): return cyl(r, x1 - x0, (x0, y, z), 'x', n, r2=r2, mat=m)
def bolt(x, y, z=2.4): return tube([(x, y, z), (x + 1, y - 2, z + 3.4), (x + 1, y - 4.4, z + 4)], [1, 1, 1.7], 6, 'gunl')
# ───── 총 ───── 개머리 x=0, 총구 x≈100
def garand(bayo=0, scope=0, sling=1):
    o = [X([(0, 1), (-1, -11), (2, -14.5), (20, -9), (29, -11), (33, -10.4), (36, -6.6), (46, -6), (71, -3.4), (74, -2), (74, 2), (46, 3.4), (34, 3.4), (25, 2.2)], -3, 3, 'stockw', ln=2), box(1.4, 14, 6.4, (-1, -6, -3.2), 'gunm', ln=2), X([(33, 2.6), (47, 2.6), (47, 6.6), (43, 7.6), (35, 6.8)], -2.7, 2.7, 'gunm', ln=2), X([(48, 3), (72, 1.6), (72, 5), (48, 6.4)], -2.6, 2.6, 'stockw', ln=2)]
    o += [rod(72, 102, 3.2, 1.9, 'gunl'), rod(76, 97, -.7, 1.9, 'gunm'), box(3, 6, 1.6, (95, 6, -.8), 'gunl', ln=2), box(3.4, 5, 4, (36, 8, -2), 'gunm', ln=2), tube([(33, -7), (36, -11.6), (42, -11.4), (44, -6.6)] and [(33, -8, 0), (35, -12, 0), (41, -12, 0), (43.4, -6, 0)], 1, 6, 'gunl'), rod(41, 50, 4.8, 1.2, 'gunl', 3), box(4, 3.4, 5, (75, 0, -2.5), 'gunm', ln=2)]
    if sling: o.append(tube([(12, -11.6, 0), (30, -17, 1), (52, -13, 1), (70, -4.4, 0)], 1.35, 6, 'khaki', ln=2))
    if bayo: o.append(join([X([(98, -2.4), (125, -1), (129, 1.2), (98, 2.2)], -.9, .9, 'blade', ln=2), box(3, 7, 3, (98, -.6, -1.5), 'gunm', ln=2), box(9, 4, 3, (91, -2.4, -1.5), 'stockd', ln=2)]).move(0, -1.4, 0))
    if scope: o += [rod(28, 58, 12.4, 2.5, 'gunm'), rod(54, 63, 12.4, 2.6, 'gunm', r2=3.6), rod(24, 31, 12.4, 3.3, 'gunm', r2=2.6), cyl(3.3, .5, (63, 12.4, 0), 'x', 10, mat='glas'), box(4, 6, 3, (36, 9, -1.5), 'gunl', ln=2), box(4, 6, 3, (51, 9, -1.5), 'gunl', ln=2), box(3, 4, 3, (43, 16, -1.5), 'gunl', ln=2)]
    return join(o)
def mosin(bayo=1):
    o = [X([(0, 1), (-1, -11), (2, -14), (22, -8), (30, -8.6), (36, -5), (86, -2), (86, 2), (40, 3), (27, 2)], -2.9, 2.9, 'stockd', ln=2), box(1.4, 13, 6, (-1, -6, -3), 'gunm', ln=2), rod(38, 104, 3.6, 1.8, 'gunl'), X([(32, 2), (47, 2), (47, 6), (33, 6)], -2.4, 2.4, 'gunm', ln=2), bolt(36, 4), X([(38, -5), (46, -4.6), (44, -11), (39, -10)], -1.9, 1.9, 'gunm', ln=2), box(3, 5, 2, (100, 5, -1), 'gunl', ln=2)] + [box(2.4, 6.4, 6.4, (x, 0, -3.2), 'gunm', ln=2) for x in (58, 80)]
    if bayo: o.append(rod(100, 134, 0, 1.4, 'blade', r2=.5))
    return join(o)
def ppsh():
    o = [X([(0, 1), (-1, -11), (3, -13), (22, -7), (30, -9), (35, -5), (47, -4), (47, 2), (28, 2.4)], -3, 3, 'stockw', ln=2), rod(30, 86, 4.4, 3.5, 'gunm', n=12), rod(84, 92, 4.4, 1.8, 'gunl'), X([(82, 1), (90, 3), (88, 8), (82, 8)], -3, 3, 'gunm', ln=2), cyl(11.5, 7, (51, -10, -3.5), 'z', 18, mat='gunm', cap='gunl', ln=2), cyl(4, 1, (51, -10, 3.5), 'z', 12, mat='gunm', ln=2), box(3, 5, 1.6, (82, 8, -.8), 'gunl', ln=2), box(4, 4, 3, (56, 8, -1.5), 'gunl', ln=2)] + [box(4, 2, 1, (x, 4.6, 3), 'hole') for x in (62, 69, 76)]
    return join(o)
def bar():
    o = [X([(0, 1), (-1, -12), (3, -14), (22, -7), (29, -12), (33, -11), (34, -4), (30, 2)], -3, 3, 'stockw', ln=2), X([(29, -5), (57, -5), (57, 5), (52, 6.6), (29, 5)], -3.2, 3.2, 'gunm', ln=2), X([(57, -5), (76, -4), (76, 2.6), (57, 3)], -3.6, 3.6, 'stockw', ln=2), X([(43, -5), (53, -5), (55, -21), (45, -22)], -2, 2, 'gunm', ln=2), rod(57, 112, 4.4, 1.8, 'gunl'), rod(76, 98, -.6, 2, 'gunm'), rod(108, 115, 4.4, 2.5, 'gunm'), box(3, 6, 1.6, (104, 6, -.8), 'gunl', ln=2), box(4, 5, 3, (32, 7, -1.5), 'gunm', ln=2)]
    for z in (-1, 1): o.append(tube([(101, 2, 0), (96, -12, z * 7), (92, -25, z * 13)], [1.6, 1.3, 1.6], 6, 'gunl', ln=2))
    return join(o)
def m1919():
    o = [box(42, 12, 8, (18, 0, -4), 'gunm', ln=2), rod(39, 84, 0, 4, 'gunm', n=12), rod(84, 92, 0, 2, 'gunl'), box(5, 8, 3, (-5, -5, -1.5), 'gunl', ln=2), box(16, 1.6, 8.6, (22, 6, -4.3), 'gunl', ln=2), box(3, 6, 2, (4, 8, -1), 'gunl', ln=2), box(3, 5, 2, (37, 8, -1), 'gunl', ln=2)] + [cyl(1.4, 1, (x, .5, 3.4), 'z', 8, mat='hole', cap='hole') for x in (46, 54, 62, 70, 78)]
    o += [tube([(24, -6, 0), (24, -14, 0)], 3, 8, 'olive'), tube([(24, -13, 0), (54, -34, 5)], [2.4, 1.8], 7, 'olive', ln=2), tube([(24, -13, 0), (-6, -34, 15)], [2.4, 1.8], 7, 'olive', ln=2), tube([(24, -13, 0), (-2, -30, -16)], [2.4, 1.8], 7, 'olive', ln=2)]
    o += [box(17, 13, 9, (22, -13, 11), 'olive', ln=2), box(18, 2, 10, (22, -6, 11), 'olive', ln=2)] + [cyl(1.1, 7, (16 + i * 2.7, -4 + 2.4 * np.sin(i * .6), 6 + i * .3), 'z', 6, mat='gold') for i in range(6)]
    return join(o)
def dp28():
    o = [X([(0, 1), (-1, -11), (3, -13), (20, -7), (26, -12), (31, -10), (31, 2)], -3, 3, 'stockd', ln=2), X([(28, -4), (58, -4), (58, 4), (28, 4)], -3, 3, 'gunm', ln=2), rod(58, 96, 2, 3, 'gunm', n=12), rod(94, 104, 2, 1.7, 'gunl', r2=3), cyl(15, 3.6, (45, 5, 0), 'y', 20, mat='gunm', cap='gunl', ln=2), cyl(5, 1.6, (45, 8.6, 0), 'y', 12, mat='gunm', ln=2), box(3, 6, 1.6, (92, 6, -.8), 'gunl', ln=2)]
    for z in (-1, 1): o.append(tube([(88, 0, 0), (84, -12, z * 7), (80, -24, z * 13)], [1.6, 1.3, 1.6], 6, 'gunl', ln=2))
    return join(o)
def mortar(m='olive'):
    a = np.radians(62); d = np.array([np.cos(a), np.sin(a), 0]); L = 62; p = d * L
    o = [tube([(0, 3, 0), tuple(p + [0, 3, 0])], 5.4, 14, m, ln=2), tube([tuple(p * .96 + [0, 3, 0]), tuple(p * 1.03 + [0, 3, 0])], 6.2, 14, 'gunl', ln=2), tube([tuple(p * 1.0 + [0, 3, 0]), tuple(p * 1.035 + [0, 3, 0])], 4, 12, 'hole', ln=0), ball(6, 6, 6, (0, 3, 0), 12, 'gunm', ln=2), box(34, 4, 30, (0, -4, -15), 'gunm', ln=2), box(28, 2, 24, (0, 0, -12), 'gunl', ln=2)]
    q = p * .62 + [0, 3, 0]; o += [tube([tuple(q), (44, -3, 13)], [2, 1.7], 7, 'gunl', ln=2), tube([tuple(q), (44, -3, -13)], [2, 1.7], 7, 'gunl', ln=2), beam((36, 13, 8.6), (36, 13, -8.6), 2, 2, 'gunl'), tube([tuple(p * .54 + [-6.6, 6, 0]), tuple(p * .7 + [6.6, 0, 0])], 1.9, 7, 'gunm', ln=2), box(5, 7, 5, tuple(p * .7 + [-9, 4, 3]), 'gunm', ln=2)]
    return join(o)
def shell(m='olive', r=8, L=34, band='gold', fins=1):          # 박격포탄: 아래(꼬리) → 위(코)
    o = [lathe([(2.6, 0), (3, L * .22), (r * .72, L * .36), (r, L * .56), (r * .92, L * .74), (r * .46, L * .92), (r * .28, L)], 16, (0, 0, 0), m, ln=2), lathe([(r * .95, L * .60), (r * .97, L * .65)], 16, (0, 0, 0), band, ln=0), lathe([(r * .48, L * .91), (r * .42, L * .98), (r * .14, L * 1.08)], 12, (0, 0, 0), 'gunl', ln=2)]
    if fins: o += [join([box(1.4, 6, L * .25, (0, 5.4, 0), 'gunm', ln=2)]).rot(k * 60 + 15) for k in range(6)]
    return join(o).warp(lambda V: np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1))
def artyshell(r=7, L=44, m='olive'): return join([lathe([(r, 0), (r, L * .5), (r * .96, L * .62), (r * .7, L * .82), (r * .3, L * .97), (0.01, L)], 18, (0, 0, 0), m, ln=2), lathe([(r * 1.05, L * .1), (r * 1.05, L * .17)], 18, (0, 0, 0), 'gold', ln=0), lathe([(r * 1.02, L * .5), (r * 1.02, L * .54)], 18, (0, 0, 0), 'gold', ln=0), lathe([(r * .36, L * .95), (r * .2, L * 1.05)], 10, (0, 0, 0), 'gunl', ln=2)]).warp(lambda V: np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1))
def round_(L=46, r=5.4, tip='redc'): return join([lathe([(r, 0), (r, 2), (r * .86, 2.6), (r * .86, 3.4), (r, 4), (r, L * .62), (r * .64, L * .72), (r * .64, L * .78)], 16, (0, 0, 0), 'gold', ln=2), lathe([(r * .6, L * .77), (r * .58, L * .86), (r * .3, L * .97), (.01, L)], 14, (0, 0, 0), tip, ln=2)]).warp(lambda V: np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1))
def bazooka(m='olive', rocket=0):
    o = [rod(0, 100, 0, 6.2, m, n=16), rod(-4, 5, 0, 8.6, m, n=16, r2=6.2), rod(94, 104, 0, 6.4, m, n=16, r2=8), cyl(6.6, .6, (103.6, 0, 0), 'x', 16, mat='hole', cap='hole'), rod(47, 52, 0, 7, 'gunm', n=16), X([(24, -4), (38, -4), (38, -20), (33, -22), (24, -14)], -2.6, 2.6, 'stockw', ln=2), X([(56, -5), (62, -5), (60, -19), (54, -19)], -2.4, 2.4, 'stockw', ln=2), tube([(54, -8, 0), (49, -14, 0), (45, -8, 0)], 1, 6, 'gunl'), box(12, 6, 5, (58, 8.6, -2.5), 'gunm', ln=2), tube([(14, -6, 0), (30, -17, 2), (70, -14, 2), (86, -6, 0)], 1.3, 6, 'khaki', ln=2)]
    return join(o)
def rocketp(): return join([rod(0, 26, 0, 3.4, 'olive', n=12), rod(26, 40, 0, 6, 'olive', n=14), rod(40, 54, 0, 6, 'gold', n=14, r2=1), rod(23, 27, 0, 3.4, 'olive', n=12, r2=6)] + [box(9, 1, 8, (3, 0, 2), 'gunm', ln=2).rot(0), X([(-2, 0), (8, 0), (4, 8), (-3, 8)], -.6, .6, 'gunm', ln=2), X([(-2, 0), (8, 0), (4, -8), (-3, -8)], -.6, .6, 'gunm', ln=2)])
# ───── 도구 ─────
def shovel(): return join([rod(0, 62, 0, 2.1, 'stockw', n=9), X([(-9, -7), (-4, -7), (-4, 7), (-9, 7)], -1.8, 1.8, 'stockw', ln=2), rod(-5, 2, 0, 2.6, 'gunm'), rod(56, 68, 0, 2.8, 'gunm', r2=3.2), X([(64, -10), (80, -10.4), (90, -6), (96, 0), (90, 6), (80, 10.4), (64, 10)], -1.4, 1.4, 'gunl', ln=2), X([(66, -2), (88, -1), (88, 1), (66, 2)], 1.4, 2.8, 'gunm', ln=0)])
def pick(): return join([rod(0, 70, 0, 2.2, 'stockw', n=9), tube([(58, -34, 0), (68, -18, 0), (72, 0, 0), (68, 18, 0), (58, 34, 0)], [1, 3.4, 4.4, 3.4, 1], 8, 'gunl', ln=2), box(8, 9, 8, (71, 0, -4), 'gunm', ln=2)])
def cutters(): return join([tube([(0, -8, 0), (30, -3, 0), (52, 1, 0)], 2.2, 7, 'stockw', ln=2), tube([(0, 8, 0), (30, 3, 0), (52, -1, 0)], 2.2, 7, 'stockw', ln=2), X([(50, 0), (66, 7), (72, 3), (56, -3)], -1.6, 1.6, 'gunl', ln=2), X([(50, 0), (66, -7), (72, -3), (56, 3)], -1.6, 1.6, 'gunl', ln=2), cyl(3, 4, (54, 0, -2), 'z', 10, mat='gunm', ln=2)])
def binoc(m='olive'):
    o = []
    for s in (-1, 1): o += [join([lathe([(8.6, 0), (9, 5), (8.4, 14), (6.4, 20), (6.4, 30), (7, 31), (7, 34)], 18, (0, 0, 0), m, ln=2), lathe([(9.4, -1), (9.4, 3)], 18, (0, 0, 0), 'gunm', ln=2), cyl(7.6, .5, (0, 0, -1.4), n=18, mat='glas', cap='glas', ln=0), lathe([(6, 34), (5.4, 39)], 16, (0, 0, 0), 'gunm', ln=2)]).move(s * 11.5, 0, 0)]
    o += [box(12, 7, 5, (0, 0, 14), 'gunm', ln=2), box(12, 6, 4, (0, 0, 24), 'gunm', ln=2), cyl(2.6, 12, (0, 0, 22), n=10, mat='gunl')]; return join(o).warp(lambda V: np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1))
def bag(m='khaki', w=44, h=34, d=15): return join([box(w, h, d, (0, 0, 0), m, ln=2, taper=(.95, .95)), X([(-w / 2 + .5, h / 2 + .6), (w / 2 - .5, h / 2 + .6), (w / 2 - 1.5, -2), (w / 2 - 7, -6), (-w / 2 + 7, -6), (-w / 2 + 1.5, -2)], d - .6, d + 1.4, m, ln=2), tube([(-w / 2 + 2, h / 2 - 3, 5), (-w * .36, h / 2 + 13, 4), (0, h / 2 + 18, 3), (w * .36, h / 2 + 13, 4), (w / 2 - 2, h / 2 - 3, 5)], 1.9, 7, m, ln=2), box(4, 9, 1.6, (-w * .27, -8, d + 1), 'leath', ln=2), box(4, 9, 1.6, (w * .27, -8, d + 1), 'leath', ln=2)])
def helmet(m='olive', net=0, strap=1, r=20): 
    o = [ball(r, r * .84, r * .92, (0, 0, 0), 22, m, ln=2, half=False).warp(lambda V: np.stack([V[:, 0], np.where(V[:, 1] < 0, V[:, 1] * .16, V[:, 1]), V[:, 2]], 1)), tube([(r * 1.05 * np.cos(a), -1.6 - 1.2 * np.sin(a), r * .98 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 26)], 1.7, 6, m, ln=0)]
    if strap: o.append(tube([(-r * .92, -2, 5), (-r * .7, -11, 9), (0, -15, 11), (r * .7, -11, 9), (r * .92, -2, 5)], 1.2, 6, 'leath', ln=2))
    return join(o)
def boots():
    def b(x, z): return join([X([(-7, 0), (-7.6, 30), (6.4, 30), (6.6, 14), (15, 9), (18, 4), (17.4, 0)], -5.4, 5.4, 'leath', ln=2), X([(-8, 0), (18.4, 0), (18, -3.6), (6, -3.6), (5, -2), (-1, -2), (-1.4, -3.6), (-8, -3.6)], -6, 6, 'gunm', ln=2), box(15, 3, 11.6, (-.6, 29, -5.8), 'leath', ln=2)] + [box(6, 1.3, .8, (5, 12 + i * 4.2, 5), 'khaki', ln=0) for i in range(4)]).move(x, 0, z)
    return b(-9, -9) + b(7, 7).move(0, -6, 0)
def coat(m='olive', fur=1):
    o = [X([(-13, 17), (13, 17), (17, 10), (15, -20), (-15, -20), (-17, 10)], -4, 4, m, ln=2), X([(-14, 16), (-22, 10), (-27, -11), (-19, -14), (-14, 2)], -3.6, 3.4, m, ln=2), X([(14, 16), (22, 10), (27, -11), (19, -14), (14, 2)], -3.6, 3.4, m, ln=2), box(1.4, 34, 1.4, (0, -2, 3.6), 'gunm', ln=0), box(9, 8, 1.8, (-7.6, -11, 3.6), m, ln=2), box(9, 8, 1.8, (7.6, -11, 3.6), m, ln=2), box(31, 3.4, 1.6, (0, -3.6, 3.6), 'leath', ln=2)]
    if fur: o += [tube([(-10, 17, 2), (-7, 11, 5), (0, 7, 6), (7, 11, 5), (10, 17, 2)], 3.6, 8, 'fur', ln=2), tube([(-27, -12, 0), (-19, -15, 0)], 4, 8, 'fur', ln=2), tube([(27, -12, 0), (19, -15, 0)], 4, 8, 'fur', ln=2)]
    return join(o + [cyl(1.3, 1, (3.2, y, 4), 'z', 8, mat='gold') for y in (4, -8, -16)])
def radio(m='olive'):
    o = [box(30, 40, 16, (0, 0, 0), m, ln=2), box(32, 6, 18, (0, 17, -1), m, ln=2), box(24, 11, 1.4, (0, 5, 16), 'gunm', ln=2), cyl(6, 1.6, (-6, -9, 16), 'z', 16, mat='gunm', cap='gunl', ln=2), cyl(2.6, 2.6, (5, -6, 16), 'z', 10, mat='gunl', ln=2), cyl(2.6, 2.6, (11, -6, 16), 'z', 10, mat='gunl', ln=2), box(9, 3.4, 1, (8, -14, 16), 'redc', ln=2), tube([(11, 20, 5), (12, 46, 5)], 1, 6, 'gunl'), quad((-9, 2, 17.5), (0, 2, 17.5), (0, 8, 17.5), (-9, 8, 17.5), 'glas', None, None, 1)]
    o += [join([tube([(0, -10, 0), (0, 10, 0)], 2.8, 9, 'gunm', ln=2), cyl(4.6, 5, (0, 10, -1), 'z', 12, mat='gunm', ln=2), cyl(4.6, 5, (0, -10, -1), 'z', 12, mat='gunm', ln=2)]).move(-21, 0, 10), tube([(-21, -12, 9), (-19, -24, 9), (-10, -24, 9), (-6, -18, 9)], 1, 6, 'gunm')]
    return join(o)
def grenade(): return join([ball(12, 14, 12, (0, 0, 0), 20, 'olive', ln=2).warp(lambda V: V * (1 + .05 * (np.sign(np.sin(V[:, 1:2] * .75)) * .5 + np.sign(np.sin(np.arctan2(V[:, 2:3], V[:, 0:1]) * 8)) * .5))), cyl(4.2, 7, (0, 12, 0), 'y', 12, mat='gunm', ln=2), box(9, 4, 8, (0, 20, -4), 'gunl', ln=2), tube([(2, 22, 0), (12, 21, 0), (16, 12, 0), (15.6, -2, 0)], [1.8, 2, 2, 1.7], 6, 'gunl', ln=2), tube([(-8 + 6.4 * np.cos(a), 22 + 6.4 * np.sin(a), 0) for a in np.linspace(0, 2 * np.pi, 14)], 1.1, 6, 'gold', ln=2)])
def stickg(): return join([rod(0, 40, 0, 2.6, 'stockw', n=9), rod(38, 58, 0, 6.4, 'gunm', n=14), rod(-3, 2, 0, 3.2, 'gunl')])
def mine(m='olive'): return join([cyl(24, 9, (0, 0, 0), 'y', 24, mat=m, ln=2), cyl(20, 3, (0, 9, 0), 'y', 24, mat=m, ln=2), cyl(9, 3, (0, 12, 0), 'y', 18, mat='gunl', ln=2), cyl(3, 3, (0, 15, 0), 'y', 10, mat='redc', ln=2), tube([(24, 6, 0), (31, 8, 0), (31, 2, 0), (24, 3, 0)], 1.3, 6, 'gunl')])
def crate(w=40, h=24, d=26, m='woodl', stripe='olive'): return join([box(w, h, d, (0, 0, 0), m, ln=2), box(w + 1.4, 4, d + 1.4, (0, h * .34, -.7), stripe, ln=2), box(w + 1.4, 4, d + 1.4, (0, -h * .34, -.7), stripe, ln=2), tube([(w / 2, 3, d * .34), (w / 2 + 4, 2, d * .5), (w / 2, 3, d * .66)], 1.1, 6, 'rope')])
def ammobox(m='olive'): return join([box(34, 22, 17, (0, 0, 0), m, ln=2), box(36, 5, 19, (0, 11, -1), m, ln=2), tube([(-9, 14, 8), (-8, 19, 8), (8, 19, 8), (9, 14, 8)], 1.4, 6, 'gunm', ln=2), box(6, 9, 2, (0, 7, 17), 'gunm', ln=2)])
def book(m='redc'): return join([box(30, 38, 7, (0, 0, 0), 'paperw', ln=2), box(32, 40, 1.6, (0, 0, 6.6), m, ln=2), box(32, 40, 1.6, (0, 0, -1.4), m, ln=2), tube([(-16, -20, 3), (-16, 20, 3)], 4.4, 8, m, ln=2), box(18, 9, .8, (2, 8, 8), 'paperw', ln=2)])
def riceball(): return join([ball(18, 17, 9, (0, 0, 0), 20, 'whit', ln=2).warp(lambda V: np.stack([V[:, 0] * np.clip(1.16 - (V[:, 1] + 17) / 46, .42, 1.2), V[:, 1], V[:, 2]], 1)), X([(-8, -17), (8, -17), (8, -3), (-8, -3)], 5, 10.4, 'gunm', ln=2)])
def flag(m='redc', w=30, h=20): return join([rod(0, 58, 0, 1.6, 'stockw').rot(0).warp(lambda V: np.stack([V[:, 1], V[:, 0], V[:, 2]], 1)), ball(2.6, 2.6, 2.6, (0, 59, 0), 8, 'gold'), surf(lambda u, v: (1.6 + u * w, 56 - v * h - 2.4 * np.sin(u * 5.2), 3.2 * np.sin(u * 5.2)), 14, 5, m, ln=2)])
def medtin(): return join([box(40, 26, 12, (0, 0, 0), 'olive', ln=2), box(30, 18, 1, (0, 0, 12), 'whit', ln=2)])
def bandage(): return join([cyl(13, 14, (0, 0, -7), 'z', 22, mat='whit', cap='whit', ln=2), cyl(9, .7, (0, 0, 7), 'z', 18, mat='paperw', cap='paperw', ln=2), cyl(4, .7, (0, 0, 7.6), 'z', 14, mat='whit', cap='whit', ln=2), X([(0, -13), (28, -13), (30, -10.4), (0, -10.4)], -7, 7, 'whit', ln=2)])
def whistle(): return join([cyl(11, 13, (0, 0, -6.5), 'z', 22, mat='gold', cap='gold', ln=2), X([(-2, 11), (24, 11), (24, 3), (9, 2)], -5.4, 5.4, 'gold', ln=2), box(5, 1.8, 9, (9, 11, -4.5), 'hole', ln=0), cyl(5, .6, (0, 0, 6.4), 'z', 14, mat='gunm', cap='gunm', ln=0), tube([(-10, 5, 0), (-17, 11, 0), (-19, 3, 0), (-24, -9, 2), (-14, -19, 3), (4, -20, 3)], 1.2, 6, 'redc', ln=2)])
def bugle(): return join([rod(0, 40, 0, 1.9, 'gold', n=10), lathe([(1.9, 0), (2.6, 10), (5, 17), (11, 22), (11.6, 23)], 18, (0, 0, 0), 'gold', ln=2).warp(lambda V: np.stack([40 + V[:, 2], V[:, 0], V[:, 1]], 1)), rod(-6, 0, 0, 2.8, 'gold', r2=1.6), tube([(8, 0, 0), (4, -6, 0), (8, -12, 0), (30, -12, 0), (36, -6, 0), (30, 0, 0)], 1.8, 8, 'gold', ln=2), tube([(12, -13, 0), (13, -22, 2), (22, -19, 3), (26, -13, 0)], 1.2, 6, 'redc', ln=2)])
def mapcase(): return join([X([(-19, -14), (19, -14), (19, 14), (-19, 14)], 0, 2, 'leath', ln=2), X([(-16, -11), (16, -11), (16, 11), (-16, 11)], 2, 2.8, 'paperw', ln=2), tube([(-16, -4, 3), (-7, 2, 3), (2, -3, 3), (15, 5, 3)], .9, 5, 'bluec', ln=0), tube([(-10, 9, 3.2), (0, 5, 3.2), (12, -5, 3.2)], .9, 5, 'redc', ln=0), tube([(-19, 12, 1), (-24, 22, 0), (0, 27, 0), (24, 22, 0), (19, 12, 1)], 1.4, 6, 'leath', ln=2)])
def compass(): return join([cyl(19, 6, (0, 0, 0), 'z', 28, mat='gunm', ln=2), cyl(16, .8, (0, 0, 6), 'z', 28, mat='paperw', cap='paperw', ln=2), X([(-3.4, 0), (0, 13), (3.4, 0)], 7, 8, 'redc', ln=2), X([(-3.4, 0), (0, -13), (3.4, 0)], 7, 8, 'bluec', ln=2), cyl(2, 2.4, (0, 0, 7), 'z', 10, mat='gold', ln=2), tube([(-5, 18, 3), (-6, 25, 3), (6, 25, 3), (5, 18, 3)], 1.5, 7, 'gold', ln=2)])
def sandbagp(x, y, z=0, w=22, a=0): return ball(w / 2, 6.4, 8.4, (0, 0, 0), 16, 'khaki', ln=2).warp(lambda V: np.stack([np.sign(V[:, 0]) * (w / 2) * (np.abs(V[:, 0]) / (w / 2)) ** .72, V[:, 1], V[:, 2]], 1)).rot(a).move(x, y, z)
def bags(): return join([sandbagp(-22, -10), sandbagp(0, -10, 2), sandbagp(22, -10), sandbagp(-11, 1, -1), sandbagp(11, 1, 1)])
def chute(m='whit'):
    o = []
    for k in range(8):
        a0, a1 = k / 8 * 2 * np.pi, (k + 1) / 8 * 2 * np.pi; o.append(surf(lambda u, v: (22 * np.cos(a0 + (a1 - a0) * u) * np.sin(v * np.pi * .5) * (1 + .05 * np.sin(u * np.pi)), 17 * np.cos(v * np.pi * .5) - 2.4 * np.sin(u * np.pi) * v ** 3, 22 * np.sin(a0 + (a1 - a0) * u) * np.sin(v * np.pi * .5)), 5, 7, m if k % 2 else 'paperw' if m == 'whit' else m, ln=2))
    o += [beam((22 * np.cos(a), 0, 22 * np.sin(a)), (0, -32, 0), .7, .7, 'rope') for a in np.arange(8) / 8 * 2 * np.pi + .39]; return join(o)
def star5(r=20, m='gold', d=5): 
    p = [(np.sin(k * np.pi / 5) * (r if k % 2 == 0 else r * .44), np.cos(k * np.pi / 5) * (r if k % 2 == 0 else r * .44)) for k in range(10)]; o = [tri((p[k][0], p[k][1], 0), (p[(k + 1) % 10][0], p[(k + 1) % 10][1], 0), (0, 0, d), m, None, 2) for k in range(10)]; return join(o)
def gear(): 
    P = []; 
    for k in range(32): a = k / 32 * 2 * np.pi; r = 20 if (k // 2) % 2 == 0 else 15; P.append((np.cos(a) * r, np.sin(a) * r))
    return join([X(P, 0, 6, 'gunl', ln=2), cyl(7, 1, (0, 0, 6), 'z', 16, mat='gunm', cap='gunm', ln=2), cyl(4, 1, (0, 0, 6.6), 'z', 14, mat='hole', cap='hole', ln=0)])
def chev(n=3, m='gold'): return join([X([(-18, -4), (0, 8), (18, -4), (18, -11), (0, 1), (-18, -11)], 0, 3, m, ln=2).move(0, 12 - i * 11, 0) for i in range(n)])
def arrow(m='greenc'): return X([(-7, -20), (7, -20), (7, 2), (17, 2), (0, 22), (-17, 2), (-7, 2)], 0, 6, m, ln=2)
def boatp(): 
    o = [surf(lambda u, v: ((u - .5) * 56, -8 * np.sin(v * np.pi) * np.sin(np.clip(u, .02, .98) * np.pi) ** .5 + 5 * (2 * abs(u - .5)) ** 3, 9 * np.cos(v * np.pi) * np.sin(np.clip(u, .02, .98) * np.pi) ** .5), 18, 8, 'stockw', ln=2)]; return join(o)
