# LCVP(히긴스 보트) 상륙정. 길이 11.05, 폭 3.35 (m). y=0 은 물 높이. 앞이 내려가는 문(ramp)
from vkit import *
from vparts import *
from vtank import m1919
from vship import *

def build():
    v = Vehicle('landing_craft', kind='ship', name='상륙정 (LCVP)', mass=8200, poses=dict(open=dict(ramp=[80, 0, 0])), burnt=1, loose=[['ramp'], ['cargo'], ['mg_l']], dent=.04, opt=dict(tex=1280))
    NV = (98, 107, 111); v.paint = dict(base=dict(navy=(NV, .62, 0), paint=(NV, .62, 0), cast=(NV, .62, 0), deck=((90, 97, 99), .8, 0), woodp=((104, 96, 80), .88, 0), wood=((150, 118, 80), .85, 0)), fadecol=(150, 154, 150), dusty=.01, dust=.55, topdust=.8, dustcol=(140, 136, 122), mud=0, streak=.30, wear=1.1, rust=1.1, wl=dict(y=0, band=.32, slime=(56, 60, 48), below=(66, 62, 56), salt=1.0), plates=dict(mats=['navy'], L=1.85, H=.92, lw=.010, dent=.010, tone=.09, rivet=(.010, .10)))
    ZR0, YR0, ZR1, YR1 = 4.86, -.02, 5.36, 1.92; HINGE = (0, YR0, ZR0)
    for n, p, a in (('hull', (0, .5, 0), 'root'), ('ramp', HINGE, 'hull'), ('mg_l', (.80, 1.42, -3.28), 'hull'), ('mg_r', (-.80, 1.42, -3.28), 'hull'), ('mg_front', (-1.12, 2.00, 3.42), 'hull'), ('cargo', (0, .1, 1.0), 'hull'), ('prop', (0, -.55, -5.02), 'hull')): v.node(n, p, a, **(dict(kind='spin', axis='z', k=1) if n == 'prop' else {}))
    # ── 겉 선체 ──
    T = [(-5.48, -.50, 1.36, -.12, 1.50, .98), (-4.2, -.74, 1.47, -.22, 1.63, .98), (-2.6, -.80, 1.47, -.28, 1.67, .99), (-.6, -.78, 1.45, -.28, 1.675, 1.05), (1.4, -.68, 1.42, -.22, 1.67, 1.18), (3.0, -.46, 1.36, -.10, 1.63, 1.36), (4.1, -.22, 1.27, .06, 1.53, 1.55), (4.86, -.05, 1.17, .20, 1.40, 1.72)]
    H = lambda t: [(0, t[1]), (t[2] * .55, lerp(t[1], t[3], .52)), (t[2], t[3]), (lerp(t[2], t[4], .32), lerp(t[3], t[5], .34)), (lerp(t[2], t[4], .75), lerp(t[3], t[5], .70)), (t[4], t[5])]
    I = lambda z, k: float(np.interp(z, [t[0] for t in T], [t[k] for t in T]))
    S = [[(x, y, t[0]) for x, y in H(t)] + [(-x, y, t[0]) for x, y in H(t)[:0:-1]] for t in T]; sh = loft(S, cap0=True, cap1=False, closed=False, uv=True); v.add(orient(thicken(loft([s[6:] + s[:6] for s in S], cap0=False, cap1=False, closed=False), -.012)), 'navy', 'hull', smooth=30, tint=.5, nocull=1); v.add(orient(M([p for p in S[0]], [tuple(range(len(S[0])))])), 'navy', 'hull', tint=.45, uvk=1.0)
    v.sym(tube([(I(z, 4) + .03, I(z, 5) - .06, z) for z in np.linspace(-5.45, 4.8, 13)], .038, 6), 'woodp', 'hull', share='rub', uvk=.8, color=(84, 80, 70)); v.sym(tube([(lerp(I(z, 2), I(z, 4), .52) + .025, lerp(I(z, 3), I(z, 5), .50), z) for z in np.linspace(-5.45, 4.8, 13)], .030, 6), 'woodp', 'hull', share='rub2', uvk=.7, color=(84, 80, 70))
    # ── 안쪽: 바닥, 옆벽, 갈비 ──
    ZA, ZB = -2.05, 4.86; FL = -.08; wi = lambda z: float(np.interp(z, (ZA, 2.6, ZB), (1.27, 1.27, 1.07))); top = lambda z: float(np.interp(z, (ZA, 0, 2.5, ZB), (1.34, 1.40, 1.62, 1.92)))
    zs = np.linspace(ZA, ZB, 7); v.add(orient(M([(-wi(z), FL, z) for z in zs] + [(wi(z), FL, z) for z in zs], [(i, i + 7, i + 8, i + 1) for i in range(6)])), 'woodp', 'hull', planks=13, axisp='x', grain='z', uvk=.8, tint=.4, nocull=1)
    for i in range(12): z = lerp(ZA + .3, ZB - .25, i / 11); v.add(boxb(-wi(z) + .05, wi(z) - .05, FL, FL + .022, z - .025, z + .025), 'woodp', 'hull', share='flr' if z < 2.6 else None, detail=1, grain='x', uvk=.5)
    sd = orient(thicken(M([(wi(z), FL - .05, z) for z in zs] + [(wi(z), top(z), z) for z in zs], [(i, i + 1, i + 8, i + 7) for i in range(6)]), .014)); v.add(sd, 'navy', 'hull', share='inn', tint=.42, uvk=.85, nocull=1); v.add(sd.mx(), 'navy', 'hull', share='inn', nocull=1)
    for i in range(9):
        z = lerp(ZA + .15, ZB - .15, i / 8); m = boxb(wi(z) - .055, wi(z) - .005, FL, top(z) - .02, z - .022, z + .022); v.add(m, 'navy', 'hull', detail=0 if i % 2 == 0 else 1, uvk=.6, share='rb%d' % i); v.add(m.mx(), 'navy', 'hull', detail=0 if i % 2 == 0 else 1, uvk=.6, share='rb%d' % i)
    for y in (.45, .95): v.sym(orient(loft([[(wi(z) - .07, y - .05, z), (wi(z) - .045, y - .05, z), (wi(z) - .045, y + .05, z), (wi(z) - .07, y + .05, z)] for z in zs])), 'woodp', 'hull', share='str%d' % (y > .5), detail=1, grain='z', uvk=.7)
    v.sym(tube([(wi(z) + .005, top(z) + .008, z) for z in zs], .026, 6), 'navy', 'hull', share='coam', uvk=.7)
    # 옆 갑판과 뒤 갑판
    dz = np.linspace(-5.48, 4.86, 12); inn = lambda z: wi(max(z, ZA)) + .006 if z > ZA - .01 else 0
    zz = [z for z in np.linspace(ZA, ZB, 8)]; v.sym(orient(M([(I(z, 4) - .005, I(z, 5), z) for z in zz] + [(wi(z) + .006, I(z, 5) + .012, z) for z in zz], [(i, i + 1, i + 9, i + 8) for i in range(7)])), 'deck', 'hull', share='sdeck', uvk=.9, tint=.5, nocull=1)
    zz = [-5.48, -4.8, -4.2, -3.72, -3.28, -2.84, -2.45, ZA]
    ring = [(.80 + .40 * math.cos(a), -3.28 + .40 * math.sin(a)) for a in np.arange(16) * TAU / 16]
    dk = orient(prism([(-I(z, 4) + .004, z) for z in zz] + [(I(z, 4) - .004, z) for z in zz[::-1]], .955, .985, 'y', holes=[ring[::-1], [(-x, z) for x, z in ring]])); v.add(dk, 'deck', 'hull', uvk=.9, tint=.55, nocull=1)
    v.add(orient(prism([(-1.28, FL - .3), (1.28, FL - .3), (1.28, 1.34), (-1.28, 1.34)], ZA - .03, ZA, 'z', holes=[[(.42, .15), (1.10, .15), (1.10, 1.34 - .02), (.42, 1.34 - .02)]])), 'navy', 'hull', tint=.45, uvk=.85, nocull=1)     # 병력 칸 뒷벽(조타수 드나드는 틈)
    # 총좌 두 개
    for s, d in ((1, 'mg_l'), (-1, 'mg_r')):
        X = s * .80; v.add(lathe([(.40, .40), (.40, 1.02), (.43, 1.05), (.46, 1.05), (.46, .985)], 20, at=(X, 0, -3.28), sharp=60), 'navy', 'hull', share='tub', uvk=.7, nocull=1); v.add(cyl(.40, .02, 16, at=(X, .40, -3.28)), 'deck', 'hull', share='tubf', uvk=.4)
        v.add(torus(.445, .022, 20, 5, 'y').at((X, 1.075, -3.28)), 'metal', d, share='trk', uvk=.8); v.add(tube([(X, 1.09, -2.86), (X, 1.25, -2.92), (X, 1.42, -3.00)], .022, 6), 'metal', d, share='mgp%d' % s, detail=1); put(v, 'm19', [(m, a, b, *c) for m, a, b, *c in m1919(1.0)], (X, 1.46, -2.92), d); v.add(boxb(X + .035, X + .17, 1.36, 1.50, -3.12, -2.98, .008), 'paint', d, share='abx', detail=1, color=(74, 74, 50))
    # 조타석(왼쪽 뒤): 조타대, 타륜, 계기, 바람막이
    v.add(boxb(.46, 1.24, FL - .1, .12, -2.62, ZA), 'deck', 'hull', uvk=.5, detail=1); v.add(boxb(.50, 1.16, .55, 1.18, -2.18, -2.06, .02), 'navy', 'hull', uvk=.8); v.add(torus(.21, .014, 18, 5, 'z').at((.84, 1.16, -2.27)), 'woodp', 'hull', detail=0, color=(120, 86, 52)); [v.add(tube([(.84, 1.16, -2.27), (.84 + .21 * math.cos(a), 1.16 + .21 * math.sin(a), -2.27)], .010, 4, caps=False), 'metal', 'hull', detail=1, share='whs') for a in (.5, 2.6, 4.7)]; v.add(cyl(.03, .10, 8, 'z', at=(.84, 1.16, -2.23)), 'metal', 'hull', detail=1)
    for x in (.58, 1.08): v.add(cyl(.05, .02, 10, 'z', at=(x, 1.07, -2.185), bev=.004), 'dial', 'hull', detail=1, share='gau', uvk=1.2)
    v.add(tube([(1.12, 1.18, -2.14), (1.13, 1.40, -2.12)], .012, 5), 'metal', 'hull', detail=1); v.add(lathe([(.06, 0), (.06, .10), (.04, .15), (0, .16)], 10, at=(.62, 1.18, -2.12)), 'brass', 'hull', detail=1)
    # 문(ramp): 안쪽 발판 갈비, 쇠줄, 도르래
    rd = np.array((0, YR1 - YR0, ZR1 - ZR0)); RL = np.linalg.norm(rd); rd /= RL; rn = np.array((0, -rd[2], rd[1])); rn = rn if rn[2] > 0 else -rn; Q = lambda x, t, h=0.0: tuple(np.array((x, YR0, ZR0)) + rd * t + rn * h); BR = np.stack([np.array((1., 0, 0)), rd, rn], 1)
    v.add(orient(prism([(-1.10, 0), (1.10, 0), (1.10, RL), (-1.10, RL)], 0, .055, 'z', bev=.012)).mat3(BR, Q(0, 0)), 'navy', 'ramp', tint=.5, uvk=1.05)
    for i in range(8): v.add(boxb(-.95, .95, -.022, .022, -.035, 0, .004).mat3(BR, Q(0, .16 + i * .235)), 'navy', 'ramp', share='tread', detail=1, uvk=.7)
    for x in (-1.06, 1.06, 0): v.add(boxb(x - .03, x + .03, 0, RL, .055, .10, .008).mat3(BR, Q(0, 0)), 'navy', 'ramp', share='rst', uvk=.6)
    for t in (.55, 1.25): v.add(boxb(-1.08, 1.08, t - .03, t + .03, .055, .09, .006).mat3(BR, Q(0, 0)), 'navy', 'ramp', share='rst2', detail=1, uvk=.6)
    v.add(boxb(-1.02, 1.02, -.03, .03, -.02, .03).mat3(BR, Q(0, RL - .02)), 'navy', 'ramp', detail=2); v.add(cyl(.035, 2.2, 8, 'x', at=HINGE), 'metal', 'hull', uvk=.5)
    for s in (1, -1): v.add(tube([Q(s * 1.0, RL - .10, -.02), (s * 1.02, 1.84, 4.62), (s * 1.20, 1.66, 3.4), (s * 1.24, 1.40, -1.6)], .011, 4), 'cable', 'hull', share='cbl%d' % s, detail=1); v.add(cyl(.07, .05, 10, 'x', at=(s * 1.03, 1.84, 4.64), bev=.008), 'metal', 'hull', share='pul', detail=1); v.add(boxb(*sorted((s * 1.07, s * 1.36)), -.02, 1.70, 4.80, 4.88, .012), 'navy', 'hull', share='jamb', uvk=.7)
    v.add(cyl(.13, .22, 12, 'x', at=(1.12, 1.10, -1.72), bev=.02), 'metal', 'hull', detail=1); v.add(tube([(1.02, 1.10, -1.72), (.96, 1.10, -1.72), (.96, 1.32, -1.80)], .014, 5), 'metal', 'hull', detail=1)
    # ── 뒤 갑판 물건 ──
    v.add(boxb(-.52, .52, .985, 1.06, -5.0, -3.95, .02), 'navy', 'hull', tint=.6); v.stamps.append(([(x, 1.06, z) for x in (-.47, .47) for z in np.linspace(-4.92, -4.03, 7)], .014, .008)); [put(v, 'hc', handle(.18, .05, mat='navy'), (x, 1.06, -4.47)) for x in (-.3, .3)]
    for x, z in ((1.12, -4.55), (-1.12, -4.55)): put(v, 'mush', mushroom(.15, .24), (x, .985, z))
    for s in (1, -1): put(v, 'blt', bitts(.8), (s * 1.12, .985, -5.18)); put(v, 'cl', cleat(.8), (s * 1.44, 1.03, -1.0)); put(v, 'cl', cleat(.8), (s * 1.45, 1.30, 2.4)); put(v, 'crope', cable([(s * 1.55, I(z, 5) - .10, z) if k % 2 == 0 else (s * (I(z, 4) + .07), I(z, 5) - .42, z) for k, z in enumerate((-4.6, -4.35, -4.1))], .024, 5, 3, False, 'rope'), share=False, detail=1); put(v, 'fend', [(tube(smooth_path([(0, .1, 0), (0, -.05, 0), (0, -.35, 0), (0, -.42, 0)], 2), .075, 7), 'rope', 1, dict(twist=1))], (s * (I(.8, 4) + .09), I(.8, 5) - .12, .8)); put(v, 'fend', [(tube(smooth_path([(0, .1, 0), (0, -.05, 0), (0, -.35, 0), (0, -.42, 0)], 2), .075, 7), 'rope', 1, dict(twist=1))], (s * (I(-3.2, 4) + .09), I(-3.2, 5) - .12, -3.2))
    put(v, 'coil', [(torus(.17 - i * .035, .022, 14, 5, 'y').at((0, .02 + i * .03, 0)), 'rope', 1, dict(twist=1, nm='t%d' % i)) for i in range(3)], (-.95, .985, -4.05)); put(v, 'ring', lifering(.30), (-1.265, 1.05, -.9), ry=90); v.add(tube([(0, .98, -5.40), (0, 2.1, -5.48)], .018, 5), 'navy', 'hull', detail=1)
    for s in (1, -1): v.add(cyl(.07, .05, 10, 'z', at=(s * .7, .35, -5.50), bev=.01), 'dark', 'hull', detail=1, share='exh')
    # 물 밑: 방향타와 추진기, 뼈대
    v.add(orient(prism([(-5.40, -.95), (-5.05, -.95), (-5.10, -.30), (-5.36, -.28)], -.02, .02, 'x')), 'navy', 'hull', uvk=.4, detail=1); v.add(prism([(-4.4, -.72), (-4.95, -.62), (-4.95, -.50), (-4.0, -.70)], -.05, .05, 'x'), 'navy', 'hull', uvk=.3, detail=1); put(v, 'prp', prop(.28, 3), (0, -.56, -5.02), 'prop')
    # ── 앞 오른쪽 뱃전에 얹은 기관총(참매가 쏘는 자리)과 디딤 상자 ──
    v.add(boxb(-1.42, -1.06, top(3.42) - .02, top(3.42) + .035, 3.26, 3.58, .012), 'navy', 'hull', uvk=.8); v.add(lathe([(.075, 0), (.075, .02), (.032, .05), (.028, .16), (0, .165)], 12, at=(-1.12, top(3.42) + .03, 3.42), sharp=50), 'metal', 'hull', uvk=.8); v.add(tube([(-1.17, 1.93, 3.42), (-1.17, 2.02, 3.42), (-1.12, 1.90, 3.42), (-1.07, 2.02, 3.42), (-1.07, 1.93, 3.42)], .012, 5), 'metal', 'mg_front', detail=1); put(v, 'm19', [(m, a, b, *c) for m, a, b, *c in m1919(1.0)], (-1.12, 2.03, 3.52), 'mg_front'); v.add(boxb(-1.29, -1.155, 1.93, 2.07, 3.30, 3.46, .008), 'paint', 'mg_front', share='abx', detail=1, color=(74, 74, 50)); v.add(tube([(-1.155, 2.05, 3.38), (-1.13, 2.07, 3.36)], .020, 5), 'brass', 'mg_front', detail=1)
    put(v, 'crt', crate(.80, .30, .38), (-.74, FL + .02, 2.72), 'hull', ry=2); put(v, 'crt', crate(.80, .30, .38), (-.74, FL + .33, 2.72), 'hull', ry=-3); put(v, 'amb', [(boxb(-.09, .09, 0, .17, -.14, .14, .01), 'paint', 0, dict(color=(74, 74, 50), uvk=.9))], (-.42, FL + .02, 3.25), 'hull', ry=20)
    # ── 짐: 성벽 사다리(인천 만조 방벽을 넘을 때), 상자 ──
    for k, x in enumerate((-.62, .55)):
        for sx in (-.21, .21): v.add(tube([(x + sx, FL + .10, -1.75), (x + sx, .55, 1.0), (x + sx, 1.15 + k * .08, 3.6)], .028, 6), 'wood', 'cargo', share='lds', grain='z')
        for i in range(12): t = (i + .5) / 12; z = lerp(-1.7, 3.55, t); y = float(np.interp(z, (-1.75, 1.0, 3.6), (FL + .10, .55, 1.15 + k * .08))); v.add(tube([(x - .21, y, z), (x + .21, y, z)], .019, 5, caps=False), 'wood', 'cargo', share='ldr', detail=0 if i % 3 == 0 else 1, uvk=.7)
    put(v, 'crt', crate(.80, .30, .38), (-.72, FL + .02, -1.45), 'cargo', ry=88); put(v, 'jer', jerrycan(), (.92, FL + .02, -1.55), 'cargo', ry=10)
    W = (214, 214, 206)
    for s in (1, -1): v.decals.append(dict(text='22', at=(s * 1.52, 1.12, 3.85), n=(s, 0, .12), h=.34, color=W, wear=.3, node='hull', mats=['navy'])); v.decals.append(dict(text='PA 91-22', at=(s * 1.60, .66, -4.1), n=(s, 0, 0), h=.24, color=W, wear=.35, node='hull', mats=['navy']))
    v.decals.append(dict(text='PA 91-22', at=(0, .66, -5.49), n=(0, 0, -1), h=.24, color=W, wear=.35, node='hull')); v.decals.append(dict(text='22', at=Q(0, 1.55, .06), n=tuple(rn), up=tuple(rd), h=.40, color=W, wear=.3, node='ramp', mats=['navy']))
    v.zone('side', (1.05, -.3, -5.4), (1.70, 1.5, 4.8), 6); v.zone('side', (-1.70, -.3, -5.4), (-1.05, 1.5, 4.8), 6); v.zone('front', (-1.1, -.1, 4.8), (1.1, 1.95, 5.45), 6); v.zone('engine', (-1.3, -.5, -5.3), (1.3, 1.06, -3.7), 3); v.zone('crew', (-1.25, 0, -2.0), (1.25, 1.95, 4.7), 0)
    v.seat('coxswain', (.84, .12, -2.52), 0, 'idle_civ'); v.seat('gunner_l', (.80, .41, -3.40), 0, 'stand_aim'); v.seat('gunner_r', (-.80, .41, -3.40), 0, 'stand_aim'); k = 0
    for r in range(7):
        for c in range(3):
            x, z = (c - 1) * .72 + (.10 if r % 2 else -.06), 4.0 - r * .82
            if x < -.2 and 2.1 < z < 3.9: continue        # 앞 오른쪽은 기관총 사수 자리
            v.seat('troop%d' % k, (x, FL + .02, z), 0, 'crouch_idle' if r < 2 else 'idle_guard'); k += 1
    v.seat('gunner', (-.74, FL + .64, 2.74), 0, 'stand_aim'); v.socket('gunner', (-.98, 2.24, 2.86), 'hull'); v.socket('mg_front', (-1.12, 2.04, 4.20), 'mg_front')
    # 뱃머리 옆판의 앞 모서리를 문과 같은 기울기로 앞으로 민다(닫힌 문과 틈이 없게)
    kr = (ZR1 - ZR0) / (YR1 - YR0); sf = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, t)))
    for p in v.pieces:
        if p.node == 'hull' and p.m.v[:, 2].max() > 3.8: p.m = p.m.fn(lambda x, y, z: (x, y, z + max(0, y - YR0) * kr * sf((z - 3.75) / 1.08)))
    v.socket('muzzle', (.80, 1.47, -2.25), 'mg_l'); v.socket('smoke', (0, 1.0, -4.5), 'hull', (0, 1, 0)); v.socket('wake', (0, 0, -5.5), 'hull', (0, 0, -1)); v.socket('bow', (0, .1, 5.0), 'hull'); return v
