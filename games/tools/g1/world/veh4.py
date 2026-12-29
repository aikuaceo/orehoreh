# 군함의 3인치 포(받침 = hull, 포신 = turret): 배 위에서 돌며 쏘는 탈것 gun3in. 소품 ship_gun* 도 이 모형을 쓴다
import numpy as np, mats, mesh, veh as VM, veh3
from mesh import *
def gun_base(): return join([cyl(25, 3, (0, 0, 0), n=28, mat='navy_p', cap='deck_g', ln=2), cyl(12, 3, (0, 0, 3), n=20, mat='navy_p', ln=2), lathe([(10.5, 0), (8, 6), (7.4, 11)], 16, (0, 0, 6), 'navy_p', ln=2)] + [box(6, 4, 5, (np.cos(a) * 19, np.sin(a) * 19, 3), 'brass', ln=2) for a in (2.3, 3.5, 4.4)])
def gun_top(el=9):
    o = [box(9, 3.4, 13, (0, s * 6.6, 15), 'navy_p', taper=(.55, 1), ln=2) for s in (-1, 1)]; g = [box(22, 7.6, 7.6, (-9, 0, 22), 'navy_p', ln=2), box(5, 9.4, 9.4, (-20, 0, 21), 'steel', ln=2), cyl(4.1, 16, (2, 0, 26), 'x', 12, mat='navy_p', ln=2), cyl(3.0, 26, (16, 0, 26), 'x', 12, r2=2.5, mat='steel', ln=2), cyl(3.4, 4, (42, 0, 26), 'x', 12, mat='steel', cap='hole', ln=2), cyl(1.8, 24, (-8, 0, 31.6), 'x', 8, mat='metal', ln=2)]
    o += [join(g).rot(-el, 'y', (0, 0, 26)), box(4, 7, 2, (-5, 12, 17), 'metal_d', ln=2), box(4, 7, 2, (-5, -12, 17), 'metal_d', ln=2), box(5, 2, 6, (3, 10.6, 25), 'metal', ln=2), cyl(2.6, 1, (-2, 10.5, 21), 'y', 10, mat='brass')]
    return join(o)
VM.veh('gun3in', gun_base, lambda gun=9: (gun_top(gun), (45, 0, 33)), size=(50, 50, 32), ring=(12, 6, 24), cell=144, ground=True, wreck=lambda: gun_base() + gun_top(-22).rot(-30).rot(9, 'x').move(2, 3, -3))
