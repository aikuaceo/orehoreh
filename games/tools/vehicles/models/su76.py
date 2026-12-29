# SU-76M 자주포. 길이 5.00, 폭 2.74, 높이 2.10, 바닥 틈 0.30, 작은 바퀴 여섯 개, 뒤가 열린 전투실 (m)
from vkit import *
from vparts import *
from vtank import *

TX, TW = 1.205, .155; XH = .98; Yb, Yf, Yd = .30, .94, 1.40; WR = .275
def t70_link(p=.111, W=TW):
    a = [(-p / 2 + .004, -.010), (-p / 2 + .02, -.030), (0, -.038), (p / 2 - .02, -.030), (p / 2 - .004, -.010), (p / 2 - .012, .014), (-p / 2 + .012, .014)]; o = [(prism(a, -W, W, 'x'), 'track', 0, dict(uvk=1.4, pat='waffle'))]
    for s in (1, -1): o.append((loft([[(s * .045 - .012, .01, -.03), (s * .045 + .012, .01, -.03), (s * .045 + .012, .01, .03), (s * .045 - .012, .01, .03)][::-1], [(s * .045 - .007, .062, -.014), (s * .045 + .007, .062, -.014), (s * .045 + .007, .062, .014), (s * .045 - .007, .062, .014)][::-1]], cap0=False), 'track', 1, dict(uvk=.8, pat='none', nm='tooth')))
    return o
def build():
    v = Vehicle('su76', kind='tank', name='SU-76M 자주포', mass=10500, burnt=1, traverse=.26, pitch=[-.05, .40], loose=[['gun', 'barrel'], ['wheel_l1'], ['wheel_r3'], ['wheel_r6'], ['hatch_drv'], ['door_rear'], ['boxes']], dent=.03); v.tex = 1536
    v.paint = dict(base=dict(exhaust=((88, 66, 52), .85, .1)), dusty=1.15, dust=1.1, mud=1.05, streak=.22, wear=1.0, rust=.5, soot=[((0, 1.70, 2.62), .5, .85), ((1.1, 1.05, -.2), .35, .8)], oil=[((.3, 1.2, 1.2), .5, .3)])
    GP = (0, 1.70, .62)
    for n, p, a in (('hull', (0, .8, 0), 'root'), ('gun', GP, 'hull'), ('barrel', (0, 1.70, 1.1), 'gun'), ('hatch_drv', (0, 1.32, 1.02), 'hull'), ('door_rear', (0, 1.36, -2.30), 'hull'), ('boxes', (1.17, 1.0, -1.5), 'hull')): v.node(n, p, a)
    # ── 차체: 길게 누운 앞판 ──
    ng, tg = (2.36, .84), (.70, Yd); prof = [(2.06, Yb), (2.40, .58), ng, tg, (.35, Yd), (.35, 1.02), (-2.30, 1.02), (-2.38, .95), (-2.38, .62), (-2.08, Yb)]
    v.add(prism(prof, -XH, XH, 'x', bev=.014), 'paint', 'hull', tint=.5)
    gd = np.array((0, ng[1] - tg[1], ng[0] - tg[0])); GL = np.linalg.norm(gd); gd /= GL; gn = np.cross(gd, (1., 0, 0)); gn = gn if gn[1] > 0 else -gn; B = np.stack([np.array((1., 0, 0)), gn, np.cross((1., 0, 0), gn)], 1); G = lambda x, t, h=0.0: tuple(np.array((x, tg[1], tg[0])) + gd * t + gn * h)
    for s in (1, -1): v.seams.append(([(s * XH, ng[1], ng[0]), (s * XH, tg[1], tg[0])], .010, .006, 'weld'))
    v.add(prism(rounded_rect(.74, .56, .06, 3), 0, .020, 'y', bev=.006, ang=50).mat3(B, G(0, .62)), 'paint', 'hull', tint=.62); v.add(prism(rounded_rect(.62, .46, .06, 3), .020, .060, 'y', bev=.014, ang=50).mat3(B, G(0, .62)), 'paint', 'hatch_drv', tint=.42); put(v, 'peri', [(cyl(.055, .05, 10, bev=.008), 'paint', 1), (box(.10, .07, .09, (0, .05, 0), .012), 'paint', 1), (box(.075, .034, .006, (0, .056, .047)), 'glass', 1)], G(0, .50, .06), 'hatch_drv', rx=math.degrees(math.atan2(tg[1] - ng[1], ng[0] - tg[0])) * 1.0)
    for x in (-.24, .24): v.add(cyl(.024, .12, 8, 'x').at(G(x, .37, .035)), 'paint', 'hatch_drv', detail=1, share='hng')
    v.add(boxb(-.24, .24, 0, .035, -.26, .26, .01).mat3(B, G(-.66, .80)), 'grille', 'hull', louver=.045, along='z', uvk=1.2, tint=.4); v.add(orient(plate([G(-.92, .50, .02), G(-.40, .50, .02), G(-.40, .62, .28), G(-.92, .62, .28)], .012)), 'paint', 'hull', detail=1)       # 흡기 창살과 들린 덮개
    v.add(prism(rounded_rect(.42, .40, .04, 2), 0, .022, 'y', bev=.007, ang=50).mat3(B, G(.68, .85)), 'paint', 'hull', tint=.6); v.stamps.append(([G(.68 + dx, .85 + dz, .022) for dx in (-.17, 0, .17) for dz in (-.16, .16)], .012, .007)); v.stamps.append(([G(x, .05, 0) for x in np.linspace(-.9, .9, 9)] + [G(x, GL - .06, 0) for x in np.linspace(-.9, .9, 11)], .013, .007))
    v.add(prism([(-.30, 0), (.30, 0), (.28, .05), (-.28, .05)], 0, .012, 'z').mat3(B, G(0, 1.05)), 'paint', 'hull', detail=1)
    c = cable([G(.55, 1.60, .03), G(.80, 1.40, .03), G(.45, 1.22, .03), G(-.10, 1.30, .03), G(-.55, 1.52, .03)], .013, 5, 3); put(v, 'cab', c, share=False)
    for s in (1, -1): put(v, 'hook', hook(1.25), (s * .62, .62, 2.40)); v.add(box(.05, .13, .06, (s * .40, .64, 2.40), .012), 'paint', 'hull', share='lug', detail=1)
    put(v, 'lamp', headlight(.085, .12), (.74, 1.17, 1.92)); v.add(box(.03, .14, .04, (.74, 1.05, 1.86)), 'paint', 'hull', detail=1); put(v, 'spare', [(p[0], p[1], 0, p[3]) for p in t70_link()], tuple(np.array((-.30, .60, 2.44))), rx=-68); put(v, 'spare', [(p[0], p[1], 0, p[3]) for p in t70_link()], (.05, .60, 2.44), rx=-68)
    # 포신 받침(이동 고정틀)
    v.add(tube([G(-.20, .30, .01), (-.07, 1.60, 1.38), (.07, 1.60, 1.38), G(.20, .30, .01)], .020, 6, caps=False), 'paint', 'hull', detail=1)
    # ── 흙받이 ──
    pr = [(2.52, .62), (2.36, .90), (2.06, .965), (-2.20, .965), (-2.44, .90)]; v.sym(prism(pr + [(z, y - .014) for z, y in pr[::-1]], XH - .01, 1.37, 'x'), 'paint', 'hull', share='fend'); v.sym(orient(prism(pr + [(z, y - .05) for z, y in pr[::-1]], 1.358, 1.37, 'x')), 'paint', 'hull', share='fl', uvk=.8)
    for z in (-1.9, -1.0, -.1, .8, 1.7): v.sym(prism([(XH, .965), (1.34, .965), (XH, 1.06)], z - .007, z + .007, 'z'), 'paint', 'hull', share='brk', detail=2)
    # ── 전투실: 비스듬한 앞·뺨·옆판(위가 열림) ──
    b0, b1 = 1.36, 2.09; PB = [(.60, .66), (1.30, .10), (1.30, -2.22)]; PT = [(.52, .50), (1.04, .06), (1.04, -1.62)]        # (x,z) 아래 / 위
    th = .018; q = lambda i, top, s, y=None: (s * (PT if top else PB)[i][0], (b1 if top else b0), (PT if top else PB)[i][1])
    for s in (1, -1):
        v.add(orient(plate([q(0, 0, s), q(1, 0, s), q(1, 1, s), q(0, 1, s)], th)), 'paint', 'hull', share='cheek', tint=.45, nocull=1); a = [q(1, 0, s), q(2, 0, s), (s * 1.185, 1.78, -2.02), q(2, 1, s), q(1, 1, s)]; v.add(orient(plate(a, th)), 'paint', 'hull', share=None, tint=.52, nocull=1)
        v.seams.append(([q(1, 0, s), q(1, 1, s)], .010, .007, 'weld')); v.seams.append(([q(0, 0, s), q(0, 1, s)], .010, .007, 'weld')); v.add(orient(prism([(s * .95, .965), (s * 1.30, 1.355), (s * 1.30, 1.37), (s * .95, 1.40)], -2.2, .12, 'z')), 'paint', 'hull', share='under' if s > 0 else 'under2', uvk=.4)
        v.add(tube([q(1, 1, s), q(2, 1, s)], .013, 5), 'paint', 'hull', share='toprim', detail=1); put(v, 'ringS', eye(.035, .010), (s * 1.0, 2.07, -.35), detail=1)
        v.add(cyl(.055, .028, 10, 'x', bev=.006).rot('z', -s * 20).at((s * 1.13, 1.86, -.85)), 'paint', 'hull', share='plug', detail=1)
    v.add(orient(prism([(-.60, b0), (.60, b0), (.52, b1), (-.52, b1)], 0, th, 'z', holes=[[(-.30, 1.46), (.30, 1.46), (.30, 1.98), (-.30, 1.98)]])).fn(lambda x, y, z: (x, y, z + lerp(.66, .50, (y - b0) / (b1 - b0)))), 'paint', 'hull', tint=.48, nocull=1)
    for s in (1, -1): put(v, 'sight', [(box(.16, .09, .05, (0, 0, 0), .010), 'paint', 1), (box(.11, .02, .055), 'dark', 1)], (s * .83, 1.98, .285), ry=s * 40)
    v.add(orient(prism([(-.96, .98), (.96, .98), (.96, 1.34), (1.28, 1.34), (1.17, 1.72), (-1.17, 1.72), (-1.28, 1.34), (-.96, 1.34)], 0, th, 'z', holes=[[(-.42, 1.06), (.42, 1.06), (.42, 1.68), (-.42, 1.68)]])).fn(lambda x, y, z: (x, y, z - 2.24 + max(0, y - b0) * .45)), 'paint', 'hull', tint=.55, nocull=1); v.sym(orient(plate([(.96, .98, -2.23), (1.30, .97, -2.23), (1.28, 1.36, -2.23), (.96, 1.36, -2.23)], .012)), 'paint', 'hull', share='rcor', detail=1, uvk=.6)
    v.add(orient(prism([(-.41, 1.07), (.41, 1.07), (.41, b0), (.41, 1.67), (-.41, 1.67), (-.41, b0)], 0, .016, 'z')).fn(lambda x, y, z: (x, y, z - 2.26 + max(0, y - b0) * .45)), 'paint', 'door_rear', tint=.4); [v.add(cyl(.018, .10, 6, at=(-.43, y, -2.265)), 'metal', 'door_rear', detail=1, share='rdh') for y in (1.13, 1.32)]; put(v, 'hr', handle(.16, .05), (0, 1.55, -2.18), 'door_rear', rx=-90)
    # 전투실 안: 바닥, 탄약, 무전기, 의자
    v.add(boxb(-.96, .96, 1.02, 1.04, -2.24, .34), 'metal', 'hull', uvk=.45, color=(70, 72, 54), meshgrid=.09); v.sym(boxb(.96, .975, 1.02, b0 + .02, -2.24, .5), 'paint', 'hull', share='inw', uvk=.4, nocull=1)
    for i in range(3):
        for j in range(4): v.add(lathe([(.040, 0), (.042, .30), (.036, .33), (.026, .42), (0, .47)], 8, 'z', at=(-.90 + .0, 1.12 + j * .095, -1.9 + i * .52)), 'brass', 'hull', share='shell', detail=1, uvk=.8)
    put(v, 'crt', crate(.62, .28, .36, 'wood'), (.62, 1.04, -1.62), ry=86); put(v, 'radio', [(boxb(-.18, .18, 0, .28, -.12, .12, .01), 'black', 1)], (.72, 1.40, -.35), ry=-90); v.add(boxb(.38, .70, 1.28, 1.34, -.62, -.32, .02), 'leather', 'hull', detail=1); v.add(cyl(.02, .26, 6, at=(.54, 1.16, -.47)), 'metal', 'hull', detail=1)
    antenna(v, (1.06, 1.98, -.30), 1.9, 'hull', 5)
    # ── 뒤 흙받이 위 상자들과 연장 ──
    for s in (1, -1):
        for i, z in enumerate((-1.92, -1.40, -.88)):
            if s < 0 and i == 2: continue
            m = loft([[(s * XH, .968, z - .24), (s * 1.345, .968, z - .24), (s * 1.345, .968, z + .24), (s * XH, .968, z + .24)], [(s * XH, 1.32, z - .24), (s * 1.345, 1.20, z - .24), (s * 1.345, 1.20, z + .24), (s * XH, 1.32, z + .24)]]); v.add(bevel(orient(m), .010, 1, 30), 'paint', 'boxes' if s > 0 and i == 1 else 'hull', share='sbox%d' % (s > 0), uvk=.9); v.add(box(.014, .07, .04, (s * 1.352, 1.16, z)), 'metal', 'boxes' if s > 0 and i == 1 else 'hull', detail=2, share='sbl')
    v.add(lathe([(0, -.42), (.065, -.41), (.075, -.36), (.075, .36), (.065, .41), (0, .42)], 10, 'z', at=(1.18, 1.07, .22)), 'exhaust', 'hull', uvk=.8); v.add(tube([(1.18, 1.07, -.2), (1.18, 1.08, -.40), (1.24, 1.10, -.52)], .026, 6), 'exhaust', 'hull', detail=1)
    put(v, 'shov', shovel(1.0), (-1.18, .985, 1.55)); put(v, 'crow', crowbar(1.2), (-1.28, .975, 1.0)); put(v, 'axe', axe(.8), (1.16, .985, 1.70)); put(v, 'roll', tarp_roll(1.25, .115, 9, 7, 5, 2), (-1.17, 1.09, .25), share=False); put(v, 'jer', jerrycan(), (-1.18, .97, -.62), ry=90)
    gun(v, GP)
    # ── 바퀴와 궤도 ──
    WZ = [1.30, .70, .11, -.48, -1.07, -1.66]; WY = .335; sp = (1.98, .63, .265); idl = (-2.16, .60, .235); t = .018
    P = track_path([(z, WY, WR + t) for z in WZ] + [(sp[0], sp[1], sp[2] + .005), (idl[0], idl[1], idl[2] + t)]); RZ = [1.02, -.18, -1.36]; P = sag_top(P, .845, [idl[0] + .05] + RZ[::-1] + [sp[0] - .02], .030); N = round(lut(P, 512)[0] / .111)
    rw = [(lathe([(WR - .036, -.055), (WR, -.050), (WR, .050), (WR - .036, .055)], 18, 'x', sharp=55), 'rubber', 0, dict(uvk=1.0)), (lathe([(WR - .036, .054), (WR - .058, .054), (WR - .075, .022), (WR * .45, -.012), (.085, -.010), (.075, .045), (.05, .075), (0, .080)], 18, 'x', sharp=62), 'wheel', 0, dict(uvk=1.8, holes=6, hr=.60, hs=.055, R=WR)), (lathe([(0, -.05), (WR - .036, -.054)], 14, 'x'), 'wheel', 0, dict(uvk=.4))]
    iw = [(lathe([(idl[2] - .03, -.05), (idl[2], -.045), (idl[2], .045), (idl[2] - .03, .05)], 18, 'x', sharp=55), 'metal', 0, dict(uvk=1.0)), (lathe([(idl[2] - .03, .049), (idl[2] - .055, .045), (idl[2] * .5, .0), (.07, .0), (.06, .05), (0, .055)], 18, 'x', sharp=62), 'wheel', 0, dict(uvk=1.6, spokes=8, span=(.36, .82))), (lathe([(0, -.045), (idl[2] - .03, -.049)], 12, 'x'), 'wheel', 0, dict(uvk=.4))]
    R = sp[2]; sw = [(gear(R + .03, R - .015, 15, .040, .062), 'metal', 0, dict(uvk=.9, wear=.8)), (gear(R + .03, R - .015, 15, -.062, -.040), 'metal', 0, dict(uvk=.6)), (lathe([(R - .02, -.035), (R - .02, .035)], 16, 'x'), 'wheel', 1, dict(uvk=.4)), (lathe([(R - .05, .062), (R - .06, .085), (R * .55, .07), (R * .42, .10), (0, .115)], 16, 'x', sharp=60), 'wheel', 0, dict(uvk=1.5, holes=8, hr=.72, hs=.05, R=R))]
    for i, z in enumerate(WZ):
        for s, d in ((1, 'l'), (-1, 'r')): add_wheel(v, f'wheel_{d}{i + 1}', (s * TX, WY, z), rw, 'rw', mirror=s < 0, spin=i * 37, radius=WR); v.add(orient(prism([(z - .03, WY - .04), (z + .05, WY - .03), (z + .34, .50), (z + .30, .58), (z + .22, .56), (z - .04, WY + .05)], *sorted((s * (XH - .01), s * (TX - .07))), 'x')), 'metal', 'hull', share='arm', detail=1, uvk=.5)
    for s, d in ((1, 'l'), (-1, 'r')):
        add_wheel(v, f'idler_{d}', (s * TX, idl[1], idl[0]), iw, 'iw', mirror=s < 0, radius=idl[2]); add_wheel(v, f'sprocket_{d}', (s * TX, sp[1], sp[0]), sw, 'sw', mirror=s < 0, radius=sp[2]); add_track(v, f'track_{d}', t70_link(), P, N, s * TX, 'link', phase=0 if s > 0 else .5)
        for z in RZ: put(v, 'rr', roller(.085, .17, 12), (s * TX, .742, z), mx=s < 0)
        v.add(cyl(.12, .16, 12, 'x', at=(s * (XH + .05), sp[1], sp[0]), bev=.02), 'cast', 'hull', share='fd', uvk=.5)
    for s in (1, -1): v.decals.append(dict(text='231', at=(s * 1.2, 1.70, -1.0), n=(s, .35, 0), h=.30, color=(224, 222, 212), wear=.3, node='hull', mats=['paint'], depth=.3, nmin=.6))
    v.decals.append(dict(text='231', at=(-.82, 1.52, -2.2), n=(0, 0, -1), h=.17, color=(224, 222, 212), wear=.35, node='hull', depth=.2))
    v.zone('front', (-1.0, .30, .9), (1.0, 1.40, 2.45), 30); v.zone('side', (.95, .90, -2.3), (1.32, 2.05, .6), 14); v.zone('side', (-1.32, .90, -2.3), (-.95, 2.05, .6), 14); v.zone('rear', (-1.2, .35, -2.4), (1.2, 1.75, -2.1), 10); v.zone('crew', (-1.0, 1.05, -2.0), (1.0, 2.25, .45), 0); v.zone('engine', (-.95, .4, .2), (-.1, 1.38, 1.7), 20); v.zone('turret', (-.6, 1.36, .45), (.6, 2.1, 1.35), 25); v.zone('track', (.98, 0, -2.4), (1.37, .95, 2.3), 10); v.zone('track', (-1.37, 0, -2.4), (-.98, .95, 2.3), 10); v.zone('fuel', (.1, .4, .2), (.95, 1.36, 1.5), 20)
    v.socket('muzzle', (0, 1.70, 2.66), 'barrel'); v.socket('exhaust_l', (1.25, 1.10, -.55), 'hull', (1, .2, -.4)); v.socket('smoke', (0, 1.4, .6), 'hull', (0, 1, 0))
    v.seat('gunner', (.45, 1.04, -.50), 0, 'crouch_aim'); v.seat('commander', (-.45, 1.04, -.75), 0, 'stand_aim'); v.seat('loader', (-.25, 1.04, -1.55), 0, 'idle_guard'); return v
def gun(v, GP):
    x, y, z = GP
    v.add(loft([rect(.29, .235, z - .10, y + .01), rect(.29, .235, z + .40, y + .005), rect(.235, .20, z + .70, y - .01)]).fn(lambda a, b, c: (a, b, c)), 'paint', 'gun', tint=.4); v.add(boxb(-.17, .17, y - .235, y - .05, z + .55, z + .86, .02), 'paint', 'gun', tint=.55); v.stamps.append(([(s * .29, y + dy, z + dz) for s in (1, -1) for dy in (-.17, .18) for dz in (.05, .22, .38)], .013, .008))
    v.add(lathe([(.10, .55), (.095, .84), (.075, .90), (.062, .92)], 14, 'z', at=(x, y, z), sharp=55), 'cast', 'gun', uvk=.9)
    v.add(lathe([(.060, .50), (.056, 1.2), (.050, 1.68), (.048, 1.70), (.086, 1.715), (.090, 1.74), (.090, 1.98), (.082, 2.035), (.045, 2.04)], 14, 'z', at=(x, y, z), sharp=60), 'gunmetal', 'barrel'); v.add(lathe([(.045, 2.04), (.042, 1.80), (0, 1.80)], 10, 'z', at=(x, y, z)), 'dark', 'barrel', uvk=.3)
    for s in (1, -1):
        for dz in (1.80, 1.90): v.add(boxb(*sorted((s * .05, s * .093)), y - .05, y + .05, z + dz - .024, z + dz + .024), 'dark', 'barrel', share='mb', detail=1, uvk=.6)
    # 안쪽: 포미와 주퇴기
    v.add(boxb(-.11, .11, y - .13, y + .10, z - .52, z - .20, .02), 'metal', 'gun', uvk=.7); v.add(cyl(.075, .30, 10, 'z', at=(0, y, z - .10)), 'metal', 'gun', detail=1); v.add(cyl(.045, .9, 8, 'z', at=(0, y - .16, z - .05)), 'metal', 'gun', detail=1); v.add(tube([(.11, y - .05, z - .4), (.26, y - .02, z - .42), (.30, y + .05, z - .42)], .012, 5), 'metal', 'gun', detail=1)
    for s in (1, -1): v.add(boxb(*sorted((s * .15, s * .17)), y - .20, y + .18, z - 1.0, z - .25), 'paint', 'gun', detail=1, share='guard', nocull=1)
    v.add(cyl(.03, .20, 8, 'z', at=(.24, y + .16, z - .25)), 'black', 'gun', detail=1)
def rect(w, h, z, y): return [(-w, y - h, z), (w, y - h, z), (w, y + h, z), (-w, y + h, z)]
