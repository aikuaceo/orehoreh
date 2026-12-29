# 세워 둔 기관차·화차·부서진 차량(소품). 탈것 모형을 그대로 쓴다
import numpy as np, veh as VM, veh2, veh3, veh_bake
from mesh import box, cyl, ball, join, Mesh
from reg import add
from veh import *
from veh3 import *
def W(id, a, dy=0): 
    return veh_bake.wreck(id, VM.LAND[id]).rot(a)
def cars(id, fn, hw, h, hp, **k):
    for sf, sn in (('', 0), ('_snow', .75)): add(id + sf, lambda sn=sn: (fn(), dict(snow=sn)), foot=(hw * 2, 40), h=h, hp=hp, broken=(k.get('broken') or '') + (sf if k.get('broken') else '') or None)
cars('loco', loco, 66, 50, 2600, broken='loco_broken'); cars('railcar', boxcar, 60, 46, 1200, broken='railcar_broken'); cars('railcar_b', coach, 68, 46, 1200, broken='railcar_broken'); cars('railcar_c', lambda: flatcar('cargo'), 60, 34, 900, broken='railcar_broken'); cars('railcar_refugee', lambda: boxcar('car_r', 1), 60, 60, 1200, broken='railcar_broken'); cars('tender', tender, 40, 40, 1400, broken='railcar_broken')
def carburnt():
    L = 116; R = np.random.default_rng(5); o = [rwheels((-44, -31, 31, 44), 5.4), box(L, 17, 5, (0, 0, 8), 'metal_d'), box(L, 36, 3, (0, 0, 12.6), 'char_v', ln=2)]
    for s in (-1, 1): o += [box(3, 2, R.uniform(9, 27), (x, s * 17.6, 14), 'char_v', ln=2) for x in range(-56, 58, 14)] + [box(R.uniform(12, 30), 1.6, R.uniform(7, 15), (R.uniform(-40, 40), s * 17.6, 14), 'rust_v', ln=2) for _ in range(3)]
    o += [box(R.uniform(10, 22), 4, 2, (0, 0, 0), 'char_v').rot(R.uniform(-60, 60)).move(R.uniform(-46, 46), R.uniform(-12, 12), 16) for _ in range(9)]; return join(o)
for sf, sn in (('', 0), ('_snow', .7)):
    add('loco_broken' + sf, lambda sn=sn: (loco().rot(5, 'x').move(0, 3, -1), dict(burn=.8, snow=sn)), foot=(132, 40), h=44, hp=0); add('railcar_broken' + sf, lambda sn=sn: (carburnt(), dict(snow=sn)), foot=(120, 40), h=22, hp=0)
    for k, (id, a) in enumerate((('t34', 28), ('t34', 205), ('nk_truck', -18), ('su76', 160), ('jeep', 40), ('m4a3e8', 12))): add('wreck_' + 'abcdef'[k] + sf, lambda id=id, a=a, sn=sn: (W(id, a), dict(burn=1.0, snow=sn)), foot=(88 if id != 'jeep' else 52, 44 if id != 'jeep' else 30), h=26, hp=700)
