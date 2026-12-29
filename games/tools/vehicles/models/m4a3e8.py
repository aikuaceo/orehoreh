# M4A3E8 (76) HVSS '이지 에이트'. 차체 6.27, 포 앞까지 7.54, 폭 3.00, 높이 2.97, 궤도 폭 0.584 (m). 한국 전선처럼 앞판에 모래주머니
from vkit import *
from vparts import *
from vtank import *

TX, TW = 1.206, .292; XI = .885; XS = 1.31; Yb, Yf, Yr = .43, 1.06, 1.83
def build():
    v = Vehicle('m4a3e8', kind='tank', name='M4A3E8 셔먼', mass=33600, burnt=1, opt=dict(e0=.004), pitch=[-.17, .43], loose=[['turret', 'gun', 'barrel', 'hatch_cmd', 'hatch_ldr', 'mg'], ['wheel_l1'], ['wheel_r5'], ['hatch_drv'], ['hatch_bow']], gone=['sandbags']); v.tex = 2048
    OD = (74, 74, 50); v.paint = dict(base=dict(paint=(OD, .66, 0), cast=((72, 72, 49), .72, 0), wheel=((72, 72, 50), .70, 0), gunmetal=((68, 68, 47), .6, 0), jerry=((70, 72, 48), .64, 0), grille=((58, 58, 42), .7, 0)), fadecol=(126, 122, 92), dusty=1.2, dust=1.1, mud=1.0, streak=.2, rust=.4, soot=[((0, 2.22, 4.35), .5, .8), ((0, 1.0, -3.0), .7, .7)], oil=[((0, 1.78, -1.9), .9, .4)])
    RC = (0, 1.84, .20); GP = (0, 2.22, 1.10)
    for n, p, a in (('hull', (0, 1.0, 0), 'root'), ('turret', RC, 'hull'), ('gun', GP, 'turret'), ('barrel', (0, 2.22, 1.6), 'gun'), ('hatch_cmd', (-.42, 2.90, -.45), 'turret'), ('hatch_ldr', (.62, 2.74, -.05), 'turret'), ('mg', (-.05, 3.02, -.62), 'turret'), ('hatch_drv', (.86, 1.84, 1.25), 'hull'), ('hatch_bow', (-.86, 1.84, 1.25), 'hull'), ('sandbags', (0, 1.4, 2.2), 'hull')): v.node(n, p, a)
    # ── 아래 차체와 둥근 앞머리(변속기 덮개) ──
    nose = [(2.42, 1.15), (2.62, 1.12), (2.80, 1.02), (2.92, .88), (2.95, .74), (2.88, .60), (2.74, .50), (2.45, Yb)]
    v.add(prism([(2.30, Yb), (2.30, Yf), (-2.72, Yf), (-2.72, .62), (-2.45, Yb)], -XI, XI, 'x', bev=.015), 'paint', 'hull', tint=.45)
    S = []
    for x, k in ((-.93, .93), (-.90, .985), (-.5, 1.0), (0, 1.0), (.5, 1.0), (.90, .985), (.93, .93)): S.append([(x, lerp(.78, y, k), lerp(2.35, z, k)) for z, y in nose + [(2.25, .46), (2.25, 1.14)]])
    nm = orient(loft(S)); v.add(nm, 'cast', 'hull', smooth=62, tint=.4)
    v.stamps.append(([(x, 1.157, 2.45) for x in np.linspace(-.8, .8, 13)], .018, .010))
    for x in (-.30, .30): v.add(boxb(x - .022, x + .022, .47, 1.12, 2.55, 2.90, .01).fn(lambda a, b, c: (a, b, min(c, 2.42 + .55 * math.sqrt(max(0, 1 - ((b - .74) / .46) ** 2)) + .02))), 'cast', 'hull', share='rib', detail=1)
    for x in (-.62, .62): put(v, 'tow', shackle(1.15), (x, .74, 2.94)); v.add(box(.05, .14, .10, (x, .74, 2.93), .012), 'cast', 'hull', share='towb', detail=1)
    # ── 위 차체 ──
    zg0, zg1 = 2.42, 1.69; V = [(-XS, Yf, 2.50), (XS, Yf, 2.50), (XS, Yf, -2.95), (-XS, Yf, -2.95), (-XS, Yr, zg1), (XS, Yr, zg1), (XS, Yr, -1.35), (XS, 1.70, -2.86), (-XS, 1.70, -2.86), (-XS, Yr, -1.35)]
    up = bevel(orient(M(V, [(0, 1, 5, 4), (1, 2, 7, 6, 5), (0, 4, 9, 8, 3), (2, 3, 8, 7), (4, 5, 6, 9), (6, 7, 8, 9), (0, 3, 2, 1)])), .014, 1, 14); v.add(up, 'paint', 'hull', tint=.5)
    gd = np.array((0, Yf - Yr, 2.50 - zg1)); GL = np.linalg.norm(gd); gd /= GL; gn = np.cross(gd, (1., 0, 0)); gn = gn if gn[1] > 0 else -gn; B = np.stack([np.array((1., 0, 0)), gn, np.cross((1., 0, 0), gn)], 1); G = lambda x, t, h=0.0: tuple(np.array((x, Yr, zg1)) + gd * t + gn * h)
    for s in (1, -1): v.seams.append(([(s * XS, Yf, 2.50), (s * XS, Yr, zg1)], .012, .007, 'weld')); v.seams.append(([(s * XS, Yf, -2.95), (s * XS, 1.70, -2.86)], .012, .007, 'weld'))
    # 흙받이: 앞뒤로 긴 판
    pr = [(2.98, .98), (2.86, 1.115), (2.45, 1.135)]; v.sym(prism(pr + [(z, y - .014) for z, y in pr[::-1]], XI + .04, 1.50, 'x'), 'paint', 'hull', share='fF'); v.sym(boxb(XS - .01, 1.50, Yf - .012, Yf + .004, -2.95, 2.46), 'paint', 'hull', share='fS', uvk=.8); v.sym(boxb(XI, 1.50, Yf - .012, Yf + .004, -3.12, -2.93), 'paint', 'hull', share='fR')
    for z in np.arange(-2.6, 2.4, .62): v.sym(box(.18, .012, .03, (1.405, Yf + .009, z)), 'metal', 'hull', share='fb', detail=2)
    # 앞판 부속: 기관총, 전조등과 보호틀, 해치 두 개, 관측경
    mg = (-.62, .52); v.add(lathe([(.20, 0), (.19, .05), (.15, .10), (.08, .125), (0, .13)], 16, sharp=50).mat3(B, G(*mg)), 'cast', 'hull', tint=.42); put(v, 'bowmg', [(m, a, b, *c) for m, a, b, *c in m1919()[1:3]], tuple(np.array(G(*mg, .10)) + (0, 0, -.02)))
    for s in (1, -1):
        put(v, 'lampF', headlight(.075, .10), G(s * 1.02, .52, .13)); c = np.array(G(s * 1.02, .52, .0)); v.add(tube([tuple(c + B @ np.array((dx, hh, dz))) for dx, hh, dz in ((-.13, 0, -.06), (-.13, .22, -.06), (0, .28, -.06), (.13, .22, -.06), (.13, 0, -.06))], .011, 5, caps=False), 'paint', 'hull', detail=1, share='lg'); v.add(tube([tuple(c + B @ np.array((dx, hh, dz))) for dx, hh, dz in ((-.13, 0, .10), (-.13, .20, .10), (0, .27, .10), (.13, .20, .10), (.13, 0, .10))], .011, 5, caps=False), 'paint', 'hull', detail=1, share='lg2')
        nd = 'hatch_drv' if s > 0 else 'hatch_bow'; h = prism(rounded_rect(.56, .56, .08, 3), 0, .038, 'y', bev=.012, ang=50); v.add(h.rot('z', 0).at((s * .60, Yr + .006, 1.38)), 'paint', nd, share='hx', tint=.6); put(v, 'periH', [(cyl(.06, .035, 10, bev=.006), 'paint', 1), (box(.12, .075, .10, (0, .05, 0), .014), 'paint', 1), (box(.09, .035, .006, (0, .058, .052)), 'glass', 1)], (s * .60, Yr + .042, 1.38), nd); v.add(cyl(.022, .30, 6, 'z', at=(s * .885, Yr + .03, 1.38)), 'paint', nd, share='hxh', detail=1)
        put(v, 'lift', lift_eye(.055), (s * 1.20, Yr - .02, 1.60)); put(v, 'lift', lift_eye(.055), (s * 1.20, 1.70, -2.72))
    v.add(cyl(.17, .05, 14, at=(0, Yr + .02, 1.32), bev=.018), 'cast', 'hull', tint=.35); v.add(lathe([(1.06, 0), (1.06, .025), (1.02, .035)], 28, at=(0, Yr, RC[2])), 'cast', 'hull', tint=.4)
    # ── 기관실 덮개 ──
    dk = lambda z: Yr if z > -1.35 else Yr + (z + 1.35) * (Yr - 1.70) / (2.86 - 1.35)
    def deck(x0, x1, z0, z1, h, mat='paint', bev=.01, **k): return v.add(boxb(x0, x1, -.004, h, z0, z1, bev).fn(lambda x, y, z: (x, y + dk(z), z)), mat, 'hull', **k)
    for s in (1, -1): deck(*sorted((s * .03, s * .80)), -2.62, -1.42, .035, 'grille', tint=.5, louver=.062, along='z', uvk=1.1)
    deck(-1.20, 1.20, -1.33, -1.02, .02, tint=.55); v.stamps.append(([(s * x, Yr + .02, z) for s in (1, -1) for x in (.2, .5, .8, 1.12) for z in (-1.30, -1.06)], .014, .008))
    for s in (1, -1):
        v.add(cyl(.10, .035, 12, at=(s * 1.02, dk(-1.75) + .015, -1.75), bev=.008), 'paint', 'hull', share='cap', detail=1); v.add(cyl(.10, .035, 12, at=(s * 1.02, dk(-2.35) + .015, -2.35), bev=.008), 'paint', 'hull', share='cap', detail=1)
    put(v, 'tarp', tarp_roll(1.9, .15, 10, 8, 7, 3), (0, dk(-2.55) + .17, -2.58), ry=90, share=False); put(v, 'jerry', jerrycan(), (.98, dk(-2.0) + .0, -2.05), ry=12); put(v, 'jerry', jerrycan(), (.98, dk(-2.0) + .0, -2.26), ry=-4); put(v, 'ammo', crate(.52, .30, .30, 'paint', False, False), (-.92, dk(-2.1), -2.10), ry=84); put(v, 'crt', crate(.80, .30, .36), (-.30, dk(-1.75) + .035, -1.78), ry=4)
    # 옆: 연장과 밧줄, 예비 바퀴
    put(v, 'shov', shovel(1.05), (1.345, 1.42, -1.2), rz=-90); put(v, 'axe', axe(.85), (1.345, 1.60, .55), rz=-90); put(v, 'crow', crowbar(1.4), (-1.325, 1.62, -.9), rz=90)
    c = cable([(1.345, 1.26, 1.75), (1.35, 1.33, .9), (1.35, 1.28, .1), (1.35, 1.32, -.9), (1.345, 1.24, -2.2)], .015, 5, 3); put(v, 'cab', c, share=False)
    for s in (1, -1):
        for z in (1.9, .95, 0, -.95, -1.9): v.add(box(.03, .05, .07, (s * (XS + .012), 1.13, z)), 'paint', 'hull', detail=2, share='clp')
    # ── 뒤 ──
    v.add(boxb(-.80, .80, .72, 1.06, -2.98, -2.70, .03), 'grille', 'hull', louver=.05, along='y', uvk=.8); v.add(orient(plate([(-.85, 1.10, -2.94), (.85, 1.10, -2.94), (.85, .98, -3.18), (-.85, .98, -3.18)], .014)), 'paint', 'hull', detail=1); put(v, 'tl', taillight(.045), (1.12, 1.50, -2.93), ry=180); put(v, 'tl', taillight(.045), (-1.12, 1.50, -2.93), ry=180)
    for x in (-.55, .55): put(v, 'tow', shackle(1.15), (x, .74, -2.74), ry=180)
    v.add(boxb(-.14, .14, .60, .74, -2.86, -2.70, .02), 'cast', 'hull', detail=1)
    for x in (-.62, 0, .62): v.add(tube([(x, 1.34, -2.90), (x, 1.32, -3.13), (x, 1.62, -3.14)], .014, 5), 'paint', 'hull', share='rack', detail=1)
    v.add(tube([(-.75, 1.34, -3.13), (.75, 1.34, -3.13)], .014, 5), 'paint', 'hull', detail=1); v.add(tube([(-.75, 1.60, -3.14), (.75, 1.60, -3.14)], .014, 5), 'paint', 'hull', detail=1); put(v, 'bed', bedroll(.95, .115, 4), (.30, 1.46, -3.02), ry=90); put(v, 'sack', sack(.55, .26, .28, 6), (-.42, 1.33, -3.02))
    turret(v, RC, GP)
    # ── 모래주머니(앞판, 쇠틀) ──
    sl = math.degrees(math.atan2(2.50 - zg1, Yr - Yf)); R0 = []
    for t, n, w in ((.92, 5, 1.32), (.66, 4, 1.12), (.40, 3, .52)): R0.append((G(-w, t, .0), G(w, t, .0), n, 0, 0))
    bags(v, [((-1.30, 1.12, 2.60), (1.30, 1.12, 2.60), 5, -6, 0), ((-1.30, 1.285, 2.47), (1.05, 1.285, 2.47), 4, -10, 0), ((-.50, 1.455, 2.28), (1.12, 1.455, 2.28), 3, -14, 0), ((-.34, 1.625, 2.08), (.90, 1.625, 2.08), 2, -18, 0)]); v.add(tube([(-1.3, 1.10, 2.80), (1.3, 1.10, 2.80)], .022, 6), 'metal', 'sandbags', detail=1)
    for x in (-1.25, -.4, .4, 1.25): v.add(tube([(x, 1.0, 2.74), (x, 1.12, 2.80), (x, 1.36, 2.66)], .016, 5), 'metal', 'sandbags', share='bagf', detail=1)
    # ── 바퀴와 궤도 ──
    R = .262; WY = .36; h = .395; BZ = (1.32, -.15, -1.62); WZ = [z + s * h for z in BZ for s in (1, -1)]; hvss(v, BZ, TX, XI, WY, R, h)
    sp = (2.40, .84, .315); idl = (-2.70, .62, .275); t = .045; P = track_path([(z, WY, R + t) for z in WZ] + [(sp[0], sp[1], sp[2] + .01), (idl[0], idl[1], idl[2] + t)]); RZ = [1.35, -.15, -1.65]; P = sag_top(P, .98, [idl[0]] + RZ[::-1] + [sp[0] - .05], .012); N = round(lut(P, 512)[0] / .152)
    dw = dual_wheel(R, .145, .34, 18, dish=.028, holes=6, hs=.075, hr=.60, hub=.06, rub=.04); iw = dual_wheel(idl[2], .13, .34, 18, dish=.05, holes=6, hs=.12, hr=.62, hub=.065, rub=.03); sw = us_sprocket(sp[2], .235, 13)
    for i, z in enumerate(WZ):
        for s, d in ((1, 'l'), (-1, 'r')): add_wheel(v, f'wheel_{d}{i + 1}', (s * TX, WY, z), dw, 'dw', mirror=s < 0, spin=i * 31, radius=R)
    for s, d in ((1, 'l'), (-1, 'r')):
        add_wheel(v, f'idler_{d}', (s * TX, idl[1], idl[0]), iw, 'iw', mirror=s < 0, radius=idl[2]); add_wheel(v, f'sprocket_{d}', (s * TX, sp[1], sp[0]), sw, 'sw', mirror=s < 0, radius=sp[2])
        for z in RZ: put(v, 'rr', roller(.075, .42, 10), (s * TX, .87, z), mx=s < 0); v.add(boxb(*sorted((s * XI, s * (TX - .2))), .84, .90, z - .03, z + .03), 'cast', 'hull', detail=2, share='rrb')
        v.add(boxb(*sorted((s * XI, s * (TX - .17))), .74, .94, sp[0] - .13, sp[0] + .13, .03), 'cast', 'hull', share='fd', uvk=.5); v.add(boxb(*sorted((s * XI, s * (TX - .1))), .56, .68, idl[0] - .06, idl[0] + .30, .02), 'cast', 'hull', share='idb', uvk=.5); add_track(v, f'track_{d}', us_link(.152, TW), P, N, s * TX, 'link', phase=0 if s > 0 else .5)
    # ── 표시 ──
    star = lambda at, n, h, node, **k: v.decals.append(dict(star=1, at=at, n=n, h=h, color=(214, 212, 200), wear=.35, node=node, **k))
    for s in (1, -1): star((s * XS, 1.46, -.35), (s, 0, 0), .42, 'hull', mats=['paint'])
    for s in (1, -1): v.decals.append(dict(text='12', at=(s * .97, 2.32, -.62), n=(s, .1, 0), h=.26, color=(214, 212, 200), wear=.3, node='turret', mats=['cast'], depth=.35))
    v.decals.append(dict(text='12', at=(-.9, 1.42, -2.9), n=(0, 0, -1), h=.20, color=(214, 212, 200), wear=.35, node='hull')); v.decals.append(dict(text='C', at=(.86, 1.42, -2.9), n=(0, 0, -1), h=.18, color=(214, 212, 200), wear=.35, node='hull'))
    # ── 게임용 ──
    v.zone('front', (-1.32, .43, 1.7), (1.32, 1.83, 2.98), 100); v.zone('side', (.88, .95, -2.9), (1.33, 1.83, 1.9), 40); v.zone('side', (-1.33, .95, -2.9), (-.88, 1.83, 1.9), 40); v.zone('rear', (-1.2, .5, -3.0), (1.2, 1.7, -2.7), 38); v.zone('engine', (-.9, .7, -2.8), (.9, 1.86, -1.35), 20); v.zone('turret', (-1.0, 1.86, -1.55), (1.0, 2.74, 1.45), 76, 'turret'); v.zone('crew', (-.85, 2.72, -.65), (.85, 3.0, .3), 20, 'turret'); v.zone('track', (.9, 0, -3.0), (1.5, 1.08, 2.8), 15); v.zone('track', (-1.5, 0, -3.0), (-.9, 1.08, 2.8), 15)
    v.socket('muzzle', (0, 2.22, 4.40), 'barrel'); v.socket('coax', (.22, 2.22, 1.5), 'gun'); v.socket('mg50', (-.05, 3.055, .8), 'mg'); v.socket('exhaust_l', (.4, .9, -3.05), 'hull', (0, .2, -1)); v.socket('exhaust_r', (-.4, .9, -3.05), 'hull', (0, .2, -1)); v.socket('smoke', (0, 1.8, -2.0), 'hull', (0, 1, 0)); v.socket('hatch', (-.42, 2.95, -.12), 'turret', (0, 1, 0))
    v.seat('commander', (-.42, 1.75, -.12), 0, 'stand_aim', 'turret'); v.seat('loader', (.42, 1.70, -.05), 0, 'stand_aim', 'turret'); return v

HALF = [(0, 1.16), (.34, 1.16), (.60, 1.08), (.80, .86), (.93, .52), (.985, .12), (.98, -.32), (.94, -.78), (.86, -1.22), (.72, -1.58), (.45, -1.76), (0, -1.82)]
def turret(v, RC, GP):
    cx, cy, cz = RC; pl = HALF + [(-x, z) for x, z in HALF[-2:0:-1]]
    def sec(y, k, rear, front=1.0, dz=0.0): return [(cx + x * k, y, cz + ((z * front) if z > 0 else -(rear * (1 - math.exp(-abs(z) / rear * 1.15)) / (1 - math.exp(-1.82 / rear * 1.15)))) + dz) for x, z in pl]
    S = [sec(1.865, .90, .92, .86), sec(1.93, .955, .98, .93), sec(2.03, .985, 1.22, .98), sec(2.12, 1.0, 1.66, 1.0), sec(2.28, .995, 1.80, 1.0), sec(2.46, .955, 1.78, .965), sec(2.60, .895, 1.70, .90), sec(2.69, .82, 1.60, .82), sec(2.735, .72, 1.47, .72)]
    body = loft(S); v.add(body, 'cast', 'turret', smooth=62, tint=.5, uvang=58); SF = Surf(body); top = lambda x, z: SF.hit((x, 4, z), (0, -1, 0))[0][1]
    # 지휘관 관측탑(오른쪽)과 장전수 해치(왼쪽)
    x, z = -.42, -.12; y = 2.70; v.add(lathe([(.42, 0), (.42, .06), (.40, .10), (.385, .17), (.34, .20), (.30, .205), (.27, .205)], 24, at=(x, y, z), sharp=50), 'cast', 'turret', tint=.42)
    for i in range(6): a = rad(30 + i * 60); put(v, 'vis', [(box(.17, .07, .05, (0, 0, 0), .014), 'cast', 1), (box(.125, .035, .008, (0, 0, .026)), 'glass', 1)], (x + .385 * math.sin(a), y + .12, z + .385 * math.cos(a)), 'turret', ry=math.degrees(a))
    v.add(lathe([(.285, 0), (.285, .02), (.24, .05), (.10, .062), (0, .064)], 20, at=(x, y + .20, z)), 'cast', 'hatch_cmd', tint=.55); put(v, 'hc', handle(.15, .045), (x, y + .26, z + .1), 'hatch_cmd'); v.add(cyl(.025, .26, 6, 'x', at=(x, y + .215, z - .30)), 'cast', 'hatch_cmd', detail=1)
    x, z = .42, -.05; v.add(prism([(x + .30 * math.cos(a), z + .36 * math.sin(a)) for a in np.arange(18) * TAU / 18], 2.70, 2.745, 'y', bev=.01), 'cast', 'turret', tint=.4); v.add(prism([(x + .25 * math.cos(a), z + .31 * math.sin(a)) for a in np.arange(18) * TAU / 18], 2.745, 2.775, 'y', bev=.012), 'paint', 'hatch_ldr', tint=.6); put(v, 'hc', handle(.15, .045), (x, 2.772, z), 'hatch_ldr')
    for px, pz in ((.40, .62), (-.62, .55)): put(v, 'periT', [(cyl(.08, .04, 10, bev=.008), 'cast', 1), (box(.13, .09, .11, (0, .055, 0), .016), 'cast', 1), (box(.095, .04, .006, (0, .062, .057)), 'glass', 1)], (px, top(px, pz) - .01, pz), 'turret')
    v.add(lathe([(.16, 0), (.155, .04), (.12, .075), (0, .085)], 14, at=(.05, top(.05, -.72) - .015, -.72), sharp=60), 'cast', 'turret', tint=.4)     # 환기구
    # 기관총과 받침, 안테나, 고리, 손잡이, 예비 궤도판
    put(v, 'm2', m2hb(), (-.05, 3.02, -.62), 'mg'); v.add(lathe([(.05, 0), (.035, .06), (.03, .24)], 8, at=(-.05, 2.68, -.60)), 'metal', 'turret', detail=1)
    antenna(v, (.62, top(.62, -1.05) - .01, -1.05), 2.1); antenna(v, (-.55, top(-.55, -1.25) - .01, -1.25), 1.7)
    for s in (1, -1):
        for zz in (.62, -1.05): a, b = SF.hit((s * 3, 2.52, zz), (-s, 0, 0)); v.add(lift_eye(.05)[0][0].mat3(frame(b), a), 'paint', 'turret', share='le%d%d' % (s, zz > 0), detail=1)
        q = [SF.hit((s * 3, 2.30, zz), (-s, 0, 0)) for zz in (-.05, -.25, -.45)] if s > 0 else [SF.hit((s * 3, 2.42, zz), (-s, 0, 0)) for zz in (.35, .15, -.05)]; p = [tuple(q[0][0] - q[0][1] * .01)] + [tuple(a + b * .05) for a, b in q] + [tuple(q[2][0] - q[2][1] * .01)]; v.add(tube(p, .011, 5, caps=False), 'paint', 'turret', detail=1)
    lk = us_link(.152, TW)[:1]; RT = [SF.hit((sx, 2.30, -4), (0, 0, 1)) for sx in (-.36, 0, .36)]
    for i, (a, b) in enumerate(RT): v.add(boxb(-.075, .075, -.03, .02, -.24, .24).mat3(frame(b) @ np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.]]), tuple(np.array(a) + b * .03)), 'track', 'turret', share='spl%d' % i, uvk=.8, pat='none')
    put(v, 'mbox', crate(.30, .19, .16, 'paint', False, False), (.30, 2.13, -1.70), 'turret', detail=1); put(v, 'bedT', bedroll(.8, .11, 8), (-.05, 2.46 + .28, -1.42), 'turret', ry=90)
    # 포방패와 포신
    gx, gy, gz = GP; sh = prism(rounded_rect(1.04, .60, .12, 3, (0, gy)), gz + .16, gz + .27, 'z', bev=.03, seg=1, ang=50); v.add(sh, 'cast', 'gun', tint=.42, smooth=45); v.add(boxb(-.48, .48, gy - .27, gy + .27, gz - .10, gz + .17, .02), 'cast', 'gun', uvk=.5)
    v.add(lathe([(.225, .26), (.215, .40), (.18, .50), (.135, .56), (.125, .66), (.10, .67)], 18, 'z', at=(gx, gy, gz), sharp=50), 'cast', 'gun', tint=.5); v.stamps.append(([(sx * .44, gy + sy, gz + .27) for sx in (-1, 1) for sy in (-.2, 0, .2)], .018, .010))
    v.add(lathe([(.102, .60), (.095, 1.25), (.082, 2.3), (.066, 2.92), (.064, 2.95), (.092, 2.97), (.095, 3.04), (.092, 3.28), (.080, 3.30), (.040, 3.30)], 16, 'z', at=(gx, gy, gz), sharp=60), 'gunmetal', 'barrel', tint=.5); v.add(lathe([(.040, 3.30), (.038, 3.0), (0, 3.0)], 10, 'z', at=(gx, gy, gz)), 'dark', 'barrel', uvk=.3)
    for s in (1, -1):
        for zz in (3.075, 3.20): v.add(boxb(*sorted((s * .055, s * .097)), gy - .045, gy + .045, gz + zz - .035, gz + zz + .035), 'dark', 'barrel', share='mb', detail=1, uvk=.6)
    v.add(cyl(.022, .10, 8, 'z', at=(.27, gy + .02, gz + .30)), 'dark', 'gun', detail=1); v.add(cyl(.035, .05, 10, 'z', at=(-.30, gy + .06, gz + .285), bev=.008), 'dark', 'gun', detail=1)
