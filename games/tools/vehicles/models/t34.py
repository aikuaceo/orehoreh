# T-34/85 (1950년 북한군 전차). 치수: 차체 6.10, 포 앞까지 8.10, 폭 3.00, 높이 2.72, 바닥 틈 0.40, 바퀴 지름 0.83, 궤도 폭 0.50 (m)
from vkit import *
from vparts import *

Yb, Ys, Yr = .40, 1.03, 1.60             # 바닥, 흙받이 높이, 지붕
NZ, NY = 2.56, .97                       # 코끝
RZ, RY = -2.86, 1.06                     # 뒤끝
T60 = math.tan(rad(60)); FT = NZ - (Yr - NY) * T60  # 앞 장갑판이 지붕과 만나는 곳 (수직에서 60도)
BT, BY = -2.37, 1.51                     # 뒤 지붕 끝
XB, XT = 1.36, .87                       # 옆 장갑 아래/위 반폭 (수직에서 약 40도)
XL = .93                                 # 아래 차체 반폭
def side_x(y): return lerp(XB, XT, (y - Ys) / (Yr - Ys))
SN = np.array((Yr - Ys, XB - XT, 0)); SN = SN / np.linalg.norm(SN)      # 옆판 법선

def build():
    v = Vehicle('t34', kind='tank', name='T-34/85', mass=32000, burnt=1, pitch=[-.09, .38], loose=[['turret', 'gun', 'barrel', 'hatch_cmd', 'hatch_ldr'], ['wheel_l1'], ['wheel_r4'], ['wheel_r5'], ['hatch_drv']]); v.tex = 2048
    v.paint = dict(dusty=1.25, dust=1.05, mud=1.0, streak=.20, wear=1.0, rust=.45, soot=[((0, 2.03, 5.05), .55, .8), ((.62, 1.12, -2.95), .42, .85), ((-.62, 1.12, -2.95), .42, .85)], oil=[((0, 1.6, -1.6), .8, .5), ((.4, 1.5, -2.5), .4, .4)])
    v.node('hull', (0, 1.0, 0)); RC = (0, 1.64, .34)                 # 포탑 고리 중심
    v.node('turret', RC, 'hull'); v.node('gun', (0, 2.03, 1.28), 'turret'); v.node('barrel', (0, 2.03, 1.9), 'gun')
    # ── 아래 차체 ──
    v.add(prism([(1.80, Yb), (NZ - .06, NY - .05), (NZ - .06, Ys), (RZ + .05, Ys), (RZ + .05, RY - .05), (-2.20, Yb)], -XL, XL, 'x', bev=.018), 'paint', 'hull', tint=.45)
    # ── 위 차체 ── 앞판·옆판·뒤판·지붕
    gz = NZ - (Ys - NY) * T60; bx = side_x(BY); V = []
    V = [(-XB, Ys, gz), (XB, Ys, gz), (XB, Ys, RZ + .02), (-XB, Ys, RZ + .02), (-XT, Yr, FT), (XT, Yr, FT), (XT, Yr, -.72), (bx, BY, BT), (-bx, BY, BT), (-XT, Yr, -.72)]
    F = [(0, 1, 5, 4), (1, 2, 7, 6, 5), (0, 4, 9, 8, 3), (2, 3, 8, 7), (4, 5, 6, 9), (6, 7, 8, 9), (0, 3, 2, 1)]
    up = bevel(orient(M(V, F)), .013, 1, 18); v.add(up, 'paint', 'hull', tint=.5); SF = Surf(up)
    v.add(lathe([(0, -1.0), (.05, -1.0), (.058, -.98), (.058, .98), (.05, 1.0), (0, 1.0)], 10, 'x', at=(0, NY - .005, NZ - .055)), 'paint', 'hull', tint=.35)   # 코 이음쇠
    weld = lambda *p, w=.011, h=.006: v.seams.append((p, w, h, 'weld'))
    for s in (1, -1): weld((s * XB, Ys + .01, gz), (s * XT, Yr, FT)); weld((s * XB, Ys + .01, RZ + .02), (s * bx, BY, BT)); weld((s * XT, Yr + .002, FT), (s * XT, Yr + .002, -.72))
    # ── 흙받이 ──
    prof = [(-3.03, .80), (-2.98, .95), (-2.60, 1.05), (2.30, 1.05), (2.88, .965), (3.0, .70)]
    fd = prism(prof + [(z, y - .016) for z, y in prof][::-1], .945, 1.50, 'x'); v.sym(fd, 'paint', 'hull', tint=.6, share='fender', uvk=.95)
    v.sym(plate([(1.50, 1.05, 2.06), (1.50, .97, 2.30), (1.50, .70, 2.98), (1.50, .965, 2.88), (1.50, 1.05, 2.30)], .012), 'paint', 'hull', share='skirt')
    v.sym(prism([(-2.60, 1.05), (2.30, 1.05), (2.30, 1.012), (-2.60, 1.012)], 1.488, 1.503, 'x'), 'paint', 'hull', share='lip', uvk=.8)
    for z in (-2.2, -1.4, -.55, .35, 1.2, 2.0): v.sym(prism([(1.24, 1.045), (1.49, 1.045), (1.31, 1.10)], z - .008, z + .008, 'z'), 'paint', 'hull', share='brk', detail=2)
    # ── 앞 장갑판 부속 ── B: x'=차 왼쪽, y'=판 바깥, z'=판 아래쪽
    n = np.array((0, math.sin(rad(60)), math.cos(rad(60)))); B = np.stack([np.array((1., 0, 0)), n, np.cross((1., 0, 0), n)], 1); dn = np.array((0, -math.cos(rad(60)), math.sin(rad(60))))
    G = lambda x, t, h=0.0: tuple(np.array((x, Yr, FT)) + dn * t + n * h)       # 지붕 모서리에서 t 만큼 내려온 점, h 만큼 뜬 점
    hx = .36; v.node('hatch_drv', G(hx, .10, .045), 'hull')
    v.add(prism(rounded_rect(.70, .64, .05, 2), 0, .022, 'y', bev=.006, ang=50).mat3(B, G(hx, .42)), 'paint', 'hull', tint=.62)
    v.add(prism(rounded_rect(.54, .49, .06, 2), .0225, .0235, 'y').mat3(B, G(hx, .43)), 'dark', 'hull', uvk=.2)
    v.add(prism(rounded_rect(.58, .53, .07, 3), .024, .066, 'y', bev=.015, ang=50).mat3(B, G(hx, .43)), 'paint', 'hatch_drv', tint=.42)
    v.add(cyl(.036, .62, 8, 'x', bev=.006).at(G(hx, .10, .045)), 'paint', 'hatch_drv')
    for dx in (-.13, .13): v.add(box(.17, .055, .12, (0, .09, 0), .012).mat3(B, G(hx + dx, .30)), 'paint', 'hatch_drv', share='peri_d', detail=1); v.add(box(.12, .024, .008, (0, .095, .061)).mat3(B, G(hx + dx, .30)), 'glass', 'hatch_drv', share='periG', detail=1)
    v.add(tube([G(hx - .09, .60, .06), G(hx - .09, .60, .10), G(hx + .09, .60, .10), G(hx + .09, .60, .06)], .009, 5, caps=False), 'paint', 'hatch_drv', detail=1)
    mx, mt = -.43, .47                       # 기관총 볼 마운트(차의 오른쪽)
    v.add(lathe([(.255, 0), (.25, .025), (.232, .035), (.215, .10), (.17, .155), (.10, .18), (0, .184)], 18, sharp=50).mat3(B, G(mx, mt)), 'cast', 'hull', tint=.4)
    v.add(lathe([(.10, -.04), (.10, .0), (.088, .055), (.05, .08), (.032, .085), (.028, .19), (.021, .195), (.019, .34), (0, .34)], 12, 'z', sharp=55).rot('x', 4).at(tuple(np.array(G(mx, mt + .05, .105)))), 'metal', 'hull')
    for x in (-.86, .86): put(v, 'hookF', hook(1.35), G(x, 1.12, .012), rx=30)
    for x in (-.62, .62): v.add(box(.05, .15, .17, (x, NY + .02, NZ - .03), .012), 'paint', 'hull', share='towlug', detail=1)
    link = t34_link()
    for x in (-.40, .13): put(v, 'spareF', [(p[0], p[1], 0) for p in link[1]], G(x, .985, .024), basis=np.stack([B[:, 0], -B[:, 1], -B[:, 2]], 1))
    for x in (-.66, .39): v.add(box(.02, .035, .24, (0, .035, 0), .005).mat3(B, G(x, .985)), 'metal', 'hull', share='spclip', detail=1)
    put(v, 'lampF', headlight(.088, .13, guard=False), (1.03, 1.49, 1.90), rx=-4); v.add(box(.03, .22, .05, (1.03, 1.36, 1.84), .006), 'paint', 'hull', detail=1); v.add(cyl(.045, .10, 10, 'z', at=(1.10, 1.24, 2.06), bev=.012), 'paint', 'hull', detail=1)
    v.add(prism([(-1.12, 0), (1.12, 0), (1.10, .055), (-1.10, .055)], 0, .012, 'z').mat3(B, G(0, .80, 0)), 'paint', 'hull', detail=1)      # 물결막이
    v.stamps.append(([G(hx + dx, t, .022) for dx in (-.32, .32) for t in (.17, .30, .43, .56, .68)], .012, .006)); v.stamps.append(([G(x, 1.20, 0) for x in np.linspace(-1.05, 1.05, 11)], .014, .006))
    # ── 지붕과 기관실 ──
    v.add(lathe([(.86, 0), (.86, .035), (.82, .055), (.7, .055)], 28, at=(RC[0], Yr - .005, RC[2])), 'paint', 'hull', tint=.38)
    sl = math.atan2(Yr - BY, -.72 - BT); dk = lambda z: Yr + (z + .72) * math.tan(sl) if z < -.72 else Yr
    def deck(x0, x1, z0, z1, h, bev=.012, mat='paint', **k): return v.add(boxb(x0, x1, -.004, h, z0, z1, bev).fn(lambda x, y, z: (x, y + dk(z), z)), mat, 'hull', **k)
    deck(-.42, .42, -1.56, -.76, .05, .02, tint=.35); deck(-.27, .27, -1.48, -.98, .105, .03, tint=.62); v.add(tube([(-.09, dk(-1.2) + .10, -1.40), (-.09, dk(-1.2) + .14, -1.40), (.09, dk(-1.2) + .14, -1.40), (.09, dk(-1.2) + .10, -1.40)], .009, 5, caps=False), 'paint', 'hull', detail=1)
    for s in (1, -1): deck(*sorted((s * .47, s * .845)), -1.60, -.80, .028, .01, 'grille', tint=.5)
    deck(-.80, .80, -2.34, -1.64, .022, .008, tint=.4); deck(-.72, .72, -2.28, -1.70, .05, .015, 'grille', tint=.45)
    v.stamps.append(([(s * x, dk(z) + .05, z) for s in (1, -1) for x, z in ((.38, -.80), (.38, -1.05), (.38, -1.30), (.38, -1.52), (.15, -.80), (.15, -1.53))], .013, .006)); v.stamps.append(([(s * x, dk(z) + .022, z) for s in (1, -1) for x, z in ((.76, -1.68), (.76, -1.85), (.76, -2.02), (.76, -2.2), (.76, -2.31), (.5, -2.315), (.25, -2.315), (.5, -1.665), (.25, -1.665))], .013, .006))
    c = [(side_x(1.575), 1.575, -.95), (side_x(1.575), 1.575, -1.72), (side_x(1.24), 1.24, -1.72), (side_x(1.24), 1.24, -.95)]; v.sym(plate(c, .03, bev=.008, side=1), 'grille', 'hull', share='intake', tint=.5)     # 옆 흡기 덮개
    # ── 보병 손잡이, 연료통, 짐 ──
    for z0, z1 in ((.62, 1.42), (-.70, .30)):
        y = 1.42; a = np.array((side_x(y), y, 0)); p = [tuple(a + SN * h + np.array((0, 0, z))) for h, z in ((-.01, z0), (.075, z0), (.075, (z0 + z1) / 2), (.075, z1), (-.01, z1))]; v.sym(tube(p, .012, 5, caps=False), 'paint', 'hull', share='rail%d' % (z0 > 0), detail=1, wear=.5)
    def ftank(L=.80, r=.208):
        P = [(0, -L / 2 - .03), (r * .6, -L / 2 - .024), (r - .022, -L / 2 - .008), (r, -L / 2 + .016), (r, L / 2 - .016), (r - .022, L / 2 + .008), (r * .6, L / 2 + .024), (0, L / 2 + .03)]; o = [(lathe(P, 18, 'z', sharp=60), 'paint', 0, dict(uvk=1.1))]
        for z in (-.25, .25): o += [(strap(r, .04, .01, 16, 'z', (0, 0, z)), 'metal', 1), (box(.09, .16, .045, (-r - .005, -.10, z)), 'paint', 1)]
        o += [(cyl(.038, .035, 8, at=(0, r + .008, .12), bev=.006), 'paint', 1), (tube([(.02, r - .01, -.12), (.02, r + .035, -.12), (.02, r + .035, .0), (.02, r - .01, .0)], .008, 4, caps=False), 'paint', 1)]; return o
    for (sx, z) in ((1, -1.98), (-1, -1.98), (-1, -1.08)): put(v, 'ftank', ftank(), (sx * (side_x(1.36) + .185), 1.385, z), mx=sx < 0)
    put(v, 'tbox', toolbox(.78, .20, .20, latches=2), (1.385, 1.052, -.30), ry=90); put(v, 'tbox2', toolbox(.46, .17, .19, latches=1), (-1.39, 1.052, .05), ry=-90)
    put(v, 'shovel', shovel(1.05), (-1.40, 1.075, 1.30)); put(v, 'crow', crowbar(1.25), (1.44, 1.052, .95))
    for s in (1, -1):
        sx = lambda y, h=.016: (s * (side_x(y) + SN[0] * h), y + SN[1] * h)
        c = cable([(s * .98, 1.12, 2.38), (s * 1.27, 1.155, 2.02), (*sx(1.30), 1.35), (*sx(1.26), .55), (*sx(1.23), -.25), (*sx(1.16), -.95), (*sx(1.12), -1.45)], .0145, 5, 3); put(v, 'cable%d' % s, c, share=False)
    # ── 뒤판 ──
    rd = np.array((0, Ys - BY, RZ + .02 - BT)); RL = np.linalg.norm(rd); rd /= RL; rn = np.cross(rd, (1., 0, 0)); rn = rn if rn[2] < 0 else -rn; RB = np.stack([np.array((-1., 0, 0)), rn, np.cross((-1., 0, 0), rn)], 1); Rr = lambda x, t, h=0.0: tuple(np.array((x, BY, BT)) + rd * t + rn * h)
    v.add(lathe([(.335, 0), (.335, .022), (.31, .036), (.09, .052), (0, .052)], 22, sharp=60).mat3(RB, Rr(0, .335)), 'paint', 'hull', tint=.35)
    v.stamps.append(([tuple(np.array(Rr(0, .335, .036)) + (RB[:, 0] * math.sin(a) + RB[:, 2] * math.cos(a)) * .285) for a in np.arange(14) * TAU / 14], .016, .010)); v.stamps.append(([Rr(x, .06, 0) for x in np.linspace(-.85, .85, 9)] + [Rr(x, RL - .05, 0) for x in np.linspace(-1.1, 1.1, 11)], .015, .008))
    for s in (1, -1):                       # 배기관과 장갑 덮개, 견인 고리, 연막통
        v.add(lathe([(.165, 0), (.16, .05), (.12, .13), (.108, .14), (.09, .14), (.085, .02)], 14, sharp=60).mat3(RB, Rr(s * .60, .32)), 'cast', 'hull', share='exA', tint=.45)
        v.add(tube([Rr(s * .60, .32, .02), Rr(s * .60, .335, .14), tuple(np.array(Rr(s * .60, .37, .215)) + (0, -.03, 0))], .068, 10, caps=False), 'exhaust', 'hull', share='exB' if s > 0 else 'exB2'); v.add(cyl(.060, .01, 8).mat3(RB, Rr(s * .60, .355, .185)), 'dark', 'hull', uvk=.3)
        put(v, 'hookR', hook(1.35), (s * .74, .93, RZ + .07), ry=180); v.add(box(.05, .14, .14, (s * .56, .95, RZ + .06), .012), 'paint', 'hull', share='towlug2', detail=1); v.add(cyl(.03, .22, 8, 'x', bev=.005).at(Rr(s * .40, .02, .02)), 'paint', 'hull', share='hingeR', detail=1)
        put(v, 'smoke', [(cyl(.085, .46, 12, 'x', bev=.012), 'paint', 0), (strap(.086, .03, .008, 10, 'x', (-.12, 0, 0)), 'metal', 1), (strap(.086, .03, .008, 10, 'x', (.12, 0, 0)), 'metal', 1)], Rr(s * .98, .20, .11), mx=s < 0)
    put(v, 'tarp', tarp_roll(1.35, .13, 10, 8, 4, 3), (0.02, dk(-1.98) + .15, -1.98), ry=90, share=False)
    turret(v, RC); gun(v)
    # ── 바퀴와 궤도 ──
    WZ = [1.90, .98, -.12, -1.04, -1.96]; WR = .415; WY = .455; TX = 1.225; idl = (2.49, .705, .25); spr = (-2.63, .705, .30)
    P = track_path([(z, WY, WR + .012) for z in WZ] + [(idl[0], idl[1], idl[2] + .012), (spr[0], spr[1], spr[2])]); P = sag_top(P, .80, [spr[0] + .05] + WZ[::-1] + [idl[0] - .05], .018); N = 2 * round(lut(P, 512)[0] / .172 / 2)
    rw = road_wheel(WR); iw = idler(idl[2]); sw = sprocket(spr[2])
    for i, z in enumerate(WZ):
        for s, sd in ((1, 'l'), (-1, 'r')): add_wheel(v, f'wheel_{sd}{i + 1}', (s * TX, WY, z), rw, 'rw', mirror=s < 0, spin=i * 23, radius=WR); v.add(box(.10, .12, .42, (s * (XL + .05), .53, z + .14)), 'paint', 'hull', share='arm', detail=1)
    for s, sd in ((1, 'l'), (-1, 'r')):
        add_wheel(v, f'idler_{sd}', (s * TX, idl[1], idl[0]), iw, 'idl', mirror=s < 0, radius=idl[2]); add_wheel(v, f'sprocket_{sd}', (s * TX, spr[1], spr[0]), sw, 'spr', mirror=s < 0, radius=spr[2]); add_track(v, f'track_{sd}', t34_link(), P, N, s * TX, 'link', phase=0 if s > 0 else .4)
    # ── 게임용 정보 ──
    v.zone('front', (-1.36, .40, 1.45), (1.36, 1.62, 2.65), 90); v.zone('side', (.86, .95, -2.4), (1.4, 1.62, 1.5), 55); v.zone('side', (-1.4, .95, -2.4), (-.86, 1.62, 1.5), 55)
    v.zone('rear', (-1.2, .40, -2.95), (1.2, 1.55, -2.3), 45); v.zone('engine', (-.85, .60, -2.3), (.85, 1.68, -.75), 18); v.zone('turret', (-.95, 1.66, -1.05), (.95, 2.45, 1.75), 90, 'turret'); v.zone('crew', (-.45, 2.42, -.35), (.85, 2.76, .55), 18, 'turret')
    v.zone('track', (.95, 0, -3.0), (1.5, 1.0, 2.95), 15); v.zone('track', (-1.5, 0, -3.0), (-.95, 1.0, 2.95), 15); v.zone('fuel', (1.0, 1.15, -2.4), (1.5, 1.62, -1.55), 5); v.zone('fuel', (-1.5, 1.15, -2.4), (-1.0, 1.62, -.65), 5)
    v.socket('muzzle', (0, 2.03, 5.07), 'barrel'); v.socket('coax', (-.25, 2.05, 1.75), 'gun'); v.socket('exhaust_l', Rr(.60, .4, .25), 'hull', (0, .3, -1)); v.socket('exhaust_r', Rr(-.60, .4, .25), 'hull', (0, .3, -1)); v.socket('smoke', (0, 1.75, -1.4), 'hull', (0, 1, 0)); v.socket('hatch', (.37, 2.72, .18), 'turret', (0, 1, 0))
    v.seat('commander', (.37, 1.72, .18), 0, 'stand_aim', 'turret'); return v

HALF = [(0, .98), (.36, .98), (.53, .93), (.68, .80), (.80, .58), (.885, .30), (.925, 0), (.925, -.32), (.885, -.66), (.80, -.98), (.62, -1.24), (.36, -1.37), (0, -1.41)]   # 포탑의 가장 넓은 띠 윤곽(반쪽)
def turret(v, RC):
    cx, cy, cz = RC; pl = HALF + [(-x, z) for x, z in HALF[-2:0:-1]]
    def sec(y, k, fz=0.0, rz=0.0, front=1.0): return [(cx + x * k, y, cz + (z * front * lerp(1, k, .55) + fz if z > 0 else z * k + rz)) for x, z in pl]
    S = [sec(1.668, .86, -.05, .11, .94), sec(1.735, .94, -.01, .05, .985), sec(1.84, .99, 0, .012, 1.0), sec(1.95, 1.0, 0, 0, 1.0), sec(2.10, .962, -.01, .02, .985), sec(2.31, .893, -.035, .055, .95), sec(2.378, .862, -.05, .07, .93), sec(2.408, .82, -.08, .10, .90)]
    body = loft(S); v.add(body, 'cast', 'turret', smooth=60, tint=.5, uvang=58); SF = Surf(body)
    v.seams.append(([(cx + x * 1.001, 1.95, cz + z * 1.001) for x, z in pl + pl[:1]], .016, .010, 'weld'))          # 위아래 주물 이음선
    v.add(prism([(cx + x * .72, cz + z * .80 - .02) for x, z in pl], 2.405, 2.425, 'y', bev=.006), 'paint', 'turret', tint=.6)
    v.stamps.append(([(cx + x * .67, 2.425, cz + z * .755 - .02) for x, z in pl], .013, .006))
    ccx, ccz = cx + .37, cz - .16; v.node('hatch_cmd', (ccx, 2.69, ccz - .02), 'turret'); v.node('hatch_ldr', (cx - .40, 2.445, cz - .40), 'turret')
    v.add(lathe([(.385, 0), (.385, .02), (.372, .05), (.365, .205), (.35, .235), (.29, .25), (.265, .25)], 22, at=(ccx, 2.418, ccz), sharp=55), 'paint', 'turret', tint=.42); v.add(cyl(.27, .01, 16, at=(ccx, 2.655, ccz)), 'dark', 'turret', uvk=.2)
    v.add(lathe([(.265, 0), (.265, .018), (.24, .032), (0, .036)], 20, at=(ccx, 2.665, ccz)), 'paint', 'hatch_cmd', tint=.58); v.seams.append(([(ccx - .25, 2.70, ccz), (ccx + .25, 2.70, ccz)], .009, .010, 'gap'))
    for i in range(5): a = rad(-15 + i * 72); put(v, 'slit', [(box(.17, .035, .03, (0, 0, 0), .006), 'paint', 1), (box(.13, .014, .034), 'glass', 1)], (ccx + .372 * math.sin(a), 2.56, ccz + .372 * math.cos(a)), node='turret', ry=math.degrees(a))
    put(v, 'handleC', handle(.16, .05), (ccx, 2.70, ccz + .15), node='hatch_cmd'); v.add(cyl(.03, .32, 8, 'x', at=(ccx, 2.69, ccz - .245), bev=.006), 'paint', 'hatch_cmd', detail=1)
    put(v, 'periC', [(cyl(.055, .06, 10, bev=.01), 'paint', 1), (box(.075, .06, .07, (0, .05, 0), .012), 'paint', 1), (box(.055, .035, .006, (0, .052, .037)), 'glass', 1)], (ccx - .02, 2.70, ccz + .02), node='hatch_cmd')
    v.add(lathe([(.31, 0), (.31, .022), (.27, .024)], 20, at=(cx - .40, 2.42, cz - .10)), 'paint', 'turret', tint=.5); v.add(cyl(.27, .008, 14, at=(cx - .40, 2.436, cz - .10)), 'dark', 'turret', uvk=.2)
    v.add(lathe([(.285, .022), (.285, .034), (.255, .046), (0, .05)], 20, at=(cx - .40, 2.42, cz - .10)), 'paint', 'hatch_ldr', tint=.36); put(v, 'handleC', handle(.16, .05), (cx - .40, 2.466, cz - .02), node='hatch_ldr'); v.add(cyl(.028, .30, 8, 'x', at=(cx - .40, 2.445, cz - .40), bev=.005), 'paint', 'hatch_ldr', detail=1)
    for z in (-.80, -.52): put(v, 'vent', [(lathe([(.175, 0), (.175, .03), (.165, .055), (.12, .085), (0, .098)], 14, sharp=70), 'cast', 0)], (cx - .02, 2.415, cz + z), node='turret')
    for x, z in ((-.40, .44), (.40, .50)): put(v, 'peri', [(cyl(.075, .05, 10, bev=.01), 'paint', 1), (box(.11, .085, .10, (0, .06, 0), .016), 'paint', 1), (box(.085, .045, .008, (0, .066, .052)), 'glass', 1)], (cx + x, 2.435, cz + z), node='turret')
    for s in (1, -1):                       # 옆 손잡이, 권총구멍 마개, 인양 고리
        for z0, z1 in ((.50, .02), (-.98, -.62)):
            q = [SF.hit((s * 2, 2.20, cz + z), (-s, 0, 0)) for z in (z0, (z0 + z1) / 2, z1)]; p = [tuple(q[0][0] - q[0][1] * .01)] + [tuple(a + b * .065) for a, b in q] + [tuple(q[2][0] - q[2][1] * .01)]; v.add(tube(p, .012, 5, caps=False), 'paint', 'turret', detail=1, wear=.5)
        a, b = SF.hit((s * 2, 1.99, cz + .12), (-s, 0, 0)); v.add(lathe([(.055, 0), (.05, .025), (.03, .035), (0, .036)], 10).mat3(frame(b), a), 'paint', 'turret', share='plug%d' % s, detail=1)
        for z in (.56, -.95): a, b = SF.hit((s * 2, 2.33, cz + z), (-s, 0, 0)); v.add(tube([(0, -.02, -.05), (0, .055, -.045), (0, .08, 0), (0, .055, .045), (0, -.02, .05)], .016, 5, caps=False).mat3(frame(b), a), 'paint', 'turret', share='lift%d%d' % (s, z > 0), detail=1)
        a, b = SF.hit((s * 3, 2.12, cz - .36), (-s, 0, 0)); v.decals.append(dict(text='214', at=a, n=b, h=.30, color=(226, 224, 214), node='turret', wear=.30, mats=['cast']))
    a, b = SF.hit((0, 2.17, -4), (0, 0, 1)); v.decals.append(dict(text='214', at=a, n=b, h=.26, color=(226, 224, 214), node='turret', wear=.35, mats=['cast']))
    # 포방패와 그 테두리
    gx, gy, gz = 0, 2.03, 1.28; R = .40; k = 9; pts = [(gz - .12 + R * math.cos(a), gy + R * math.sin(a)) for a in [rad(-52 + 104 * i / k) for i in range(k + 1)]] + [(gz - .16, gy + .33), (gz - .16, gy - .33)]
    v.add(prism(pts, -.33, .33, 'x', bev=.022, ang=50), 'cast', 'gun', tint=.4, smooth=40)
    for s in (1, -1): v.add(prism([(gz - .22, gy - .345), (gz + .035, gy - .30), (gz + .055, gy - .05), (gz + .02, gy + .28), (gz - .22, gy + .335)], s * .338, s * .392, 'x', bev=.018), 'cast', 'turret', share='cheek')
    v.add(boxb(-.38, .38, gy + .30, gy + .385, gz - .24, gz + .005, .02), 'cast', 'turret')

def gun(v):
    gy, gz = 2.03, 1.28
    v.add(lathe([(.215, .10), (.208, .30), (.18, .40), (.157, .43), (.150, .60), (.13, .615), (.09, .615)], 18, 'z', at=(0, gy, gz), sharp=50), 'cast', 'gun', tint=.5)
    v.add(lathe([(.10, .60), (.0985, 1.30), (.092, 1.32), (.082, 2.6), (.0725, 3.66), (.079, 3.675), (.081, 3.785), (.074, 3.80), (.044, 3.80)], 16, 'z', at=(0, gy, gz), sharp=70), 'gunmetal', 'barrel', tint=.5); v.add(lathe([(.044, 3.80), (.042, 3.55), (0, 3.55)], 10, 'z', at=(0, gy, gz)), 'dark', 'barrel', uvk=.3)
    v.add(cyl(.026, .06, 8, 'z', at=(-.245, gy + .02, gz + .27), bev=.005), 'dark', 'gun', detail=1); v.add(cyl(.03, .05, 8, 'z', at=(.235, gy + .05, gz + .27), bev=.008), 'dark', 'gun', detail=1)
    v.stamps.append(([(x, gy + y, gz + .24) for x in (-.29, .29) for y in (-.18, 0, .18)], .016, .008))

def road_wheel(R):
    """두 겹 바퀴: 고무 테 + 부챗살 주물 원판"""
    n = 20; f = .115; o = [(lathe([(R, .042), (R, .176), (R - .012, .190), (R - .075, .190)], n, 'x', sharp=60), 'rubber', 0, dict(uvk=1.9))]
    o.append((lathe([(R - .075, -.190), (R - .008, -.186), (R, -.04)], n, 'x', sharp=60), 'rubber', 0, dict(uvk=.8)))
    o.append((lathe([(R - .072, f + .062), (R - .098, f + .062), (R - .120, f + .018), (R * .52, f - .03), (.128, f + .02), (.112, f + .065), (.05, f + .092), (0, f + .094)], n, 'x', sharp=70), 'wheel', 0, dict(uvk=2.8, spokes=12, span=(.38, .72))))
    o.append((lathe([(0, -f - .05), (R * .6, -f + .0), (R - .075, -f - .06)], 14, 'x', sharp=62), 'wheel', 0, dict(uvk=.8))); o.append((lathe([(R - .10, -.042), (R - .08, .042)], 14, 'x'), 'wheel', 1, dict(uvk=.4))); return o
def idler(R):
    o = [(lathe([(R - .05, x0 - .055), (R, x0 - .05), (R, x0 + .05), (R - .05, x0 + .055)], 18, 'x', sharp=60), 'metal', 0, dict(uvk=1.0)) for x0 in (.12, -.12)]
    o.append((lathe([(R - .05, .175), (R - .06, .13), (.10, .10), (.085, .15), (.05, .165), (0, .167)], 16, 'x', sharp=60), 'wheel', 0, dict(uvk=1.5, holes=6, hr=.62, hs=.16, R=R))); o.append((lathe([(0, -.13), (R - .05, -.13), (R - .05, -.175)], 14, 'x', sharp=60), 'wheel', 0, dict(uvk=.5))); o.append((cyl(.10, .24, 8, 'x', caps=(0, 0)), 'wheel', 1, dict(uvk=.4))); return o
def sprocket(R):
    """롤러 여섯 개가 궤도 이빨을 미는 구동 바퀴"""
    P = [(R - .05, .075), (R + .005, .08), (R + .005, .165), (R - .02, .18), (R * .80, .17), (R * .42, .13), (.095, .15), (.08, .20), (0, .21)]; m = lathe(P, 18, 'x', sharp=60); m2 = lathe([P[0], P[2], P[3], (0, .15)], 14, 'x', sharp=60).mx()
    o = [(m, 'wheel', 0, dict(uvk=1.7, holes=6, hr=.60, hs=.13, R=R)), (m2, 'wheel', 0, dict(uvk=.6))]
    for i in range(6): a = TAU * i / 6; o.append((cyl(.038, .20, 6, 'x', at=(0, (R - .06) * math.cos(a), (R - .06) * math.sin(a)), caps=(0, 0)), 'metal', 0, dict(nm='roller', uvk=.8)))
    o.append((cyl(R - .11, .16, 10, 'x', caps=(0, 0)), 'wheel', 1, dict(uvk=.4))); return o
def t34_link():
    """500 mm 궤도판. 이빨 있는 판과 없는 판을 번갈아 쓴다. 원점=핀 사이 가운데, +y=바퀴 쪽"""
    p, W, h = .172, .25, .019; prof = [(-p / 2 + .004, -h * .3), (-p / 2 + .024, -h * 1.05), (0, -h * 1.5), (p / 2 - .024, -h * 1.05), (p / 2 - .004, -h * .3), (p / 2 - .012, h * .72), (-p / 2 + .012, h * .72)]
    body = prism(prof, -W, W, 'x'); tooth = loft([[(-.028, h * .5, -.05), (.028, h * .5, -.05), (.028, h * .5, .05), (-.028, h * .5, .05)][::-1], [(-.019, .10, -.024), (.019, .10, -.024), (.019, .10, .024), (-.019, .10, .024)][::-1]], cap0=False)
    A = [(body, 'track', 0, dict(uvk=1.35)), (tooth, 'track', 0, dict(uvk=1.0))]; return [A, [(body, 'track', 0, dict(uvk=1.35))]]
