# GMC CCKW-353 2.5톤 6x6 트럭(천막 운전실, 앞 윈치). 길이 6.85, 폭 2.24, 높이 2.76, 축거 4.17, 바퀴 지름 0.93 (m)
from vkit import *
from vparts import *
from vtruck import *

FZ, R1, R2, R = 2.32, -1.29, -2.41, .465
def build():
    v = Vehicle('gmc_truck', kind='truck', name='GMC CCKW 트럭', mass=4900, burnt=1, loose=[['hood'], ['wheel_l1'], ['wheel_r2'], ['wheel_l3'], ['tailgate'], ['spare'], ['crates']], gone=['canvas', 'cabtop'], dent=.07); v.tex = 1024
    OD = (75, 76, 50); v.paint = dict(base=dict(paint=(OD, .66, 0), jerry=((71, 73, 48), .64, 0), canvas=((112, 107, 78), .95, 0), seat=((92, 88, 62), .95, 0), woodp=((78, 78, 54), .8, 0), cast=((70, 70, 47), .7, 0)), fadecol=(126, 122, 92), dusty=1.35, dust=1.12, mud=1.05, muddy=.95, streak=.2, wear=.9, rust=.45, oil=[((0, .6, 1.9), .7, .4)])
    for n, p, a in (('hull', (0, .95, 0), 'root'), ('hood', (0, 1.6, 1.56), 'hull'), ('spare', (.72, .78, -.36), 'hull'), ('cabtop', (0, 2.1, 1.0), 'hull'), ('canvas', (0, 2.1, -1.6), 'hull'), ('cargo', (0, 1.2, -1.6), 'hull'), ('crates', (0, 1.2, -.3), 'hull')): v.node(n, p, a)
    # ── 틀·차축·범퍼·윈치 ──
    rail(v, .40, [(-3.40, .82, .92), (-.9, .78, .94), (1.0, .72, .88), (2.6, .72, .86), (3.02, .70, .84)], .065)
    for z in (-3.38, -1.85, -.6, .3, 1.4, 2.72): v.add(box(.80, .09, .06, (0, .84, z)), 'paint', 'hull', detail=1, share='cross', uvk=.4)
    v.add(boxb(-1.06, 1.06, .66, .90, 3.30, 3.345, .010), 'paint', 'hull', tint=.5, wear=1.4); v.sym(boxb(.37, .43, .70, .84, 2.9, 3.31), 'paint', 'hull', share='bx', uvk=.5)
    v.sym(orient(plate([(1.06, .66, 3.345), (1.06, .90, 3.345), (1.075, .90, 3.25), (1.075, .66, 3.25)], .012)), 'paint', 'hull', share='bend', detail=1)
    v.add(cyl(.075, .44, 12, 'x', at=(0, .80, 3.12)), 'cable', 'hull', twist=2, uvk=.8); v.sym(lathe([(0, 0), (.145, 0), (.145, .02), (.06, .03), (0, .03)], 14, 'x', at=(.23, .80, 3.12)), 'paint', 'hull', share='wd', uvk=.7); v.add(boxb(.27, .42, .70, .93, 3.02, 3.22, .025), 'cast', 'hull'); v.add(cyl(.03, .56, 7, 'x', at=(-.45, .80, 3.12)), 'metal', 'hull', detail=1); v.add(tube([(-.75, .80, 3.12), (-.78, .82, 2.9), (-.60, .74, 2.6)], .02, 5), 'metal', 'hull', detail=1)
    for s in (1, -1): put(v, 'hk', hook(1.3), (s * .56, .93, 3.31)); leaf(v, .46, FZ, .60, .74, 1.05) if s > 0 else None
    live_axle(v, FZ, R + .02, .74, .055, .17, shaft=(.10, .66, 1.1), x=0)
    for z in (R1, R2): live_axle(v, z, R + .02, .84, .06, .19, shaft=(.05, .72, z + 1.0 if z > -2 else R1 - .1))
    S = []
    for t in np.linspace(-1, 1, 7): h = .075 * (1 - abs(t)) + .014; yy = lerp(.66, .54, t * t); S.append([(.50, yy - h, (R1 + R2) / 2 + t * .66), (.57, yy - h, (R1 + R2) / 2 + t * .66), (.57, yy + .008, (R1 + R2) / 2 + t * .66), (.50, yy + .008, (R1 + R2) / 2 + t * .66)])
    v.sym(orient(loft(S)), 'metal', 'hull', share='bogleaf', uvk=.6); v.sym(boxb(.44, .60, .56, .80, -1.95, -1.75, .03), 'cast', 'hull', share='trun', detail=1, uvk=.6)
    v.add(boxb(-.18, .18, .52, .90, .62, 1.35, .04, 1), 'metal', 'hull', uvk=.5); v.add(boxb(-.22, .20, .56, .95, 1.45, 2.65, .05, 1), 'metal', 'hull', uvk=.4); v.add(boxb(-.05, .32, .50, .74, -.25, .22, .04), 'metal', 'hull', detail=1, uvk=.5)
    v.add(lathe([(0, -.36), (.08, -.35), (.09, -.31), (.09, .31), (.08, .35), (0, .36)], 10, 'z', at=(-.60, .60, .75)), 'exhaust', 'hull', uvk=.6, detail=1); v.add(tube([(-.60, .60, .39), (-.62, .60, .05), (-1.02, .58, -.14)], .028, 6), 'exhaust', 'hull', detail=1, uvk=.6)
    # ── 보닛: 앞이 둥근 악어입 ──
    def sec(z, w, y0, y1, y2): h = [(0, y2), (w * .45, y2 - .006), (w * .74, y2 - .035), (w * .92, y1 + .02), (w, y1 - .07), (w + .004, y0)]; return [(x, y, z) for x, y in h] + [(-x, y, z) for x, y in h[:0:-1]]
    HD = [sec(2.70, .44, 1.17, 1.44, 1.525), sec(2.40, .468, 1.15, 1.475, 1.565), sec(2.0, .505, 1.13, 1.505, 1.60), sec(1.555, .565, 1.12, 1.54, 1.64)]; hd = orient(loft(HD)); v.add(hd, 'paint', 'hood', tint=.58, smooth=50, uvk=1.1)
    v.seams.append(([(0, 1.527, 2.70), (0, 1.602, 2.0), (0, 1.642, 1.56)], .012, .012, 'gap'))
    for s in (1, -1): v.add(orient(plate([(s * .575, 1.14, 1.56), (s * .455, 1.17, 2.68), (s * .46, .92, 2.68), (s * .575, .92, 1.56)], .012)), 'paint', 'hull', share='hside%d' % s, tint=.45, louver=.075, along='z', uvk=1.1); put(v, 'latch', [(box(.03, .11, .035, (0, 0, 0), .006), 'metal', 1), (cyl(.009, .06, 5, 'z'), 'metal', 2)], (s * .492, 1.20, 2.42)); put(v, 'latch', [(box(.03, .11, .035, (0, 0, 0), .006), 'metal', 1), (cyl(.009, .06, 5, 'z'), 'metal', 2)], (s * .57, 1.18, 1.72))
    # 방열기 앞: 세로 살 창살과 보호대
    v.add(orient(prism(rounded_rect(.96, .60, .07, 3, (0, 1.215)), 2.66, 2.735, 'z', bev=.014, holes=[rounded_rect(.80, .49, .04, 2, (0, 1.205))])), 'paint', 'hull', tint=.45); v.add(boxb(-.41, .41, .95, 1.46, 2.655, 2.675), 'grille', 'hull', meshgrid=.028, axes=(0, 1), uvk=.6)
    for i in range(14): x = (i - 6.5) * .061; v.add(boxb(x - .008, x + .008, .955, 1.46, 2.705, 2.735), 'paint', 'hull', share='gbar', detail=1, uvk=.8)
    for y in (1.05, 1.36): v.add(boxb(-.47, .47, y - .010, y + .010, 2.735, 2.752), 'paint', 'hull', share='gh', detail=1, uvk=.6)
    # 흙받이: 둥근 철판
    P = [(2.86, .98), (2.84, 1.07), (2.74, 1.135), (2.55, 1.165), (2.20, 1.165), (1.95, 1.12), (1.76, 1.02), (1.60, .87), (1.48, .73), (1.40, .70)]
    prof = [(.50, .0), (.80, .012), (1.00, -.004), (1.07, -.045), (1.09, -.10)]; SS = [[(x, y + dy * (1 if i > 1 else .6), z) for x, dy in prof] for i, (z, y) in enumerate(P)]; fm = orient(thicken(loft(SS, cap0=False, cap1=False, closed=False), .012)); v.add(fm, 'paint', 'hull', share='fndr', smooth=55, tint=.52, uvk=1.1, nocull=1); v.add(fm.mx(), 'paint', 'hull', share='fndr', smooth=55, nocull=1); v.sym(orient(plate([(.50, .96, 2.86), (.50, 1.16, 2.62), (.50, 1.16, 2.1), (.50, .78, 1.52), (.50, .72, 1.9), (.50, .72, 2.7)], .01)), 'paint', 'hull', share='fskirt', uvk=.6)
    for s in (1, -1):
        c = (s * .74, 1.33, 2.62); put(v, 'lamp', headlight(.108, .13, n=14), c); v.add(cyl(.03, .10, 8, at=(c[0], 1.20, 2.58)), 'paint', 'hull', detail=1, share='lst')
        for dy in (-.12, 0, .12): v.add(tube([(s * .50, c[1] + dy, 2.755), (s * .62, c[1] + dy, 2.80), (s * .86, c[1] + dy, 2.79), (s * .93, c[1] + dy, 2.70)], .009, 4, caps=False), 'paint', 'hull', detail=1, share='bg%d' % s)
        v.add(tube([(s * .50, 1.15, 2.76), (s * .55, 1.16, 2.78), (s * .60, 1.30, 2.80), (s * .60, 1.47, 2.80), (s * .72, 1.52, 2.81), (s * .86, 1.47, 2.79), (s * .92, 1.32, 2.72), (s * .93, 1.13, 2.70)], .013, 5), 'paint', 'hull', share='bgo%d' % s); v.add(tube([(s * .73, 1.16, 2.78), (s * .73, 1.52, 2.81)], .009, 4, caps=False), 'paint', 'hull', detail=1, share='bgv')
        put(v, 'blk', [(lathe([(0, -.05), (.036, -.045), (.04, 0), (.04, .012), (0, .02)], 8, 'z'), 'paint', 1), (lathe([(.03, .014), (0, .026)], 8, 'z'), 'lamp', 2)], (s * .97, 1.19, 2.62))
    # 발판과 문턱
    v.sym(boxb(.60, 1.07, .675, .705, .45, 1.42, .008), 'paint', 'hull', share='step', meshgrid=.05, axes=(0, 2), uvk=.7, tint=.5); v.sym(orient(plate([(.60, .70, 1.42), (.60, .70, .42), (.70, 1.0, .42), (.70, 1.0, 1.42)], .012)), 'paint', 'hull', share='apron', uvk=.6)
    # ── 운전실(천막 지붕) ──
    W = .74; z0, zc = .42, 1.56
    v.add(orient(loft([[(-.565, 1.10, zc), (-.565, 1.54, zc), (-.42, 1.62, zc), (0, 1.645, zc), (.42, 1.62, zc), (.565, 1.54, zc), (.565, 1.10, zc), (.565, .90, zc), (-.565, .90, zc)], [(-W, 1.10, 1.36), (-W, 1.60, 1.36), (-.56, 1.655, 1.36), (0, 1.67, 1.36), (.56, 1.655, 1.36), (W, 1.60, 1.36), (W, 1.10, 1.36), (W, .90, 1.36), (-W, .90, 1.36)]])), 'paint', 'hull', tint=.5, smooth=40)
    v.add(boxb(-W, W, .90, .935, z0, 1.40), 'paint', 'hull', uvk=.45, meshgrid=.06, axes=(0, 2))
    door = [(1.37, .90), (1.37, 1.60), (1.31, 1.60), (1.27, 1.42), (1.20, 1.15), (1.10, 1.02), (.98, .985), (.86, 1.0), (.76, 1.09), (.68, 1.26), (.63, 1.45), (.58, 1.58), (.52, 1.62), (z0, 1.62), (z0, .90)]; ps = orient(prism(door, W - .018, W, 'x')); v.add(ps, 'paint', 'hull', share='cabside', tint=.55, nocull=1); v.add(ps.mx(), 'paint', 'hull', share='cabside', nocull=1); v.sym(tube([(W - .004, y, z) for z, y in door[2:13]], .014, 5, caps=False), 'paint', 'hull', share='cabrim', detail=1, uvk=.7)
    v.add(boxb(-W, W, .90, 1.62, z0 - .012, z0 + .012, .006), 'paint', 'hull', tint=.45, ribs=0); v.add(boxb(-W + .02, W - .02, 1.40, 1.60, 1.33, 1.36, .01), 'black', 'hull', uvk=.5)
    for x in (.28, .42, .56): v.add(cyl(.05 if x == .42 else .032, .012, 10, 'z', at=(x, 1.51, 1.327)), 'dial', 'hull', detail=1, uvk=1.2)
    # 앞창과 천막 지붕, 뒤 가림막
    v.add(orient(prism([(-.71, 1.655), (.71, 1.655), (.71, 2.05), (.66, 2.10), (-.66, 2.10), (-.71, 2.05)], -.015, .015, 'z', holes=[[(-.665, 1.70), (-.02, 1.70), (-.02, 2.055), (-.665, 2.055)], [(.02, 1.70), (.665, 1.70), (.665, 2.055), (.02, 2.055)]])).fn(lambda x, y, z: (x, y, z + 1.40 - (y - 1.655) * .12)), 'paint', 'hull', tint=.45, nocull=1)
    for s in (1, -1): a, b = sorted((s * .02, s * .665)); v.add(pane([(a, 1.70, 1.395), (b, 1.70, 1.395), (b, 2.055, 1.352), (a, 2.055, 1.352)]), 'clear', 'hull', share='wind%d' % s, uvk=.05, smooth=1); v.add(tube([(s * .36, 2.07, 1.375), (s * .26, 1.80, 1.405)], .006, 4), 'black', 'hull', detail=2, share='wip%d' % s); v.add(tube([(s * .72, 1.62, 1.42), (s * .90, 1.72, 1.50), (s * .95, 1.80, 1.50)], .008, 4), 'metal', 'hull', detail=2, share='mir%d' % s); v.add(cyl(.07, .015, 10, 'z', at=(s * .95, 1.86, 1.50), bev=.004), 'black', 'hull', detail=1, share='mirg')
    def roof(u, w): x = lerp(-.745, .745, u); z = lerp(1.40, .40, w); return (x, 2.115 + .045 * (1 - (x / .745) ** 2) + .012 * math.sin(w * math.pi * 3) * (1 - abs(2 * u - 1)) + .02 * math.sin(w * math.pi), z)
    v.add(thicken(grid(roof, 8, 5), .010), 'canvas', 'cabtop', tint=.6, wrinkle=.5, nocull=1, uvk=.9); v.sym(orient(thicken(grid(lambda u, w: (.745 + .006 * math.sin(w * 9), lerp(2.125, 2.03, u) - .015 * math.sin(w * 12), lerp(1.40, .40, w)), 1, 5), .008)), 'canvas', 'cabtop', share='rfl', nocull=1); v.add(orient(prism([(-.745, 1.60), (.745, 1.60), (.745, 2.12), (0, 2.16), (-.745, 2.12)], .395, .405, 'z', holes=[[(-.30, 1.76), (.30, 1.76), (.30, 1.98), (-.30, 1.98)]])), 'canvas', 'cabtop', wrinkle=.6, nocull=1); v.sym(orient(plate([(.745, 1.60, .40), (.745, 2.12, .40), (.745, 2.10, .72), (.745, 1.75, .62), (.745, 1.60, .56)], .008)), 'canvas', 'cabtop', share='rfq', nocull=1); v.sym(tube([(.73, 1.60, .47), (.73, 2.09, .47), (.70, 2.10, 1.36)], .012, 5), 'metal', 'cabtop', share='rfb', detail=1)
    seat_bench(v, .10, .66, 1.36, .76, .46, .50); seat_bench(v, -.66, -.02, 1.36, .76, .46, .50); v.add(boxb(-.68, .68, .935, 1.23, .54, .98), 'paint', 'hull', uvk=.3); steering(v, (.38, 1.62, 1.10), .215, 55, col=.72); v.add(tube([(.04, .93, 1.12), (.06, 1.32, 1.04)], .010, 5), 'black', 'hull', detail=1); v.add(tube([(-.06, .93, 1.10), (-.06, 1.22, 1.06)], .010, 5), 'black', 'hull', detail=1)
    # ── 짐칸: 철판 옆벽 + 나무 살 의자 등받이 ──
    X, Y, b0, b1 = 1.04, 1.18, -3.44, .20; bc = (b0 + b1) / 2
    v.add(boxb(-X, X, Y - .05, Y, b0, b1, .008), 'woodp', 'hull', planks=11, plank0=0, grain='z', axisp='x', uvk=.7, tint=.4)
    for i in range(7): z = lerp(b0 + .1, b1 - .1, i / 6); v.add(boxb(-X + .01, X - .01, Y - .13, Y - .05, z - .03, z + .03), 'paint', 'hull', share='bbm', uvk=.45)
    v.sym(boxb(.37, .44, .93, Y - .13, b0 + .04, b1 - .04, .006), 'woodp', 'hull', share='sill', uvk=.4, grain='z')
    v.node('side_l', (X, Y, bc), 'hull'); v.node('side_r', (-X, Y, bc), 'hull'); v.node('tailgate', (0, Y, b0), 'hull')
    for s, d in ((1, 'side_l'), (-1, 'side_r')):
        m = orient(prism([(X - .008, Y - .07), (X + .045, Y - .07), (X + .045, Y - .03), (X + .012, Y - .02), (X + .012, Y + .36), (X + .045, Y + .37), (X + .045, Y + .42), (X - .008, Y + .42)], b0, b1, 'z')); v.add(m if s > 0 else m.mx(), 'paint', d, share='bside', tint=.5, uvk=.95)
        for i in range(8): z = lerp(b0 + .05, b1 - .05, i / 7); q = boxb(X + .008, X + .046, Y - .06, Y + .40, z - .028, z + .028, .006); v.add(q if s > 0 else q.mx(), 'paint', d, share='bpost', detail=0 if i in (0, 7) else 1, uvk=.9)
        for y0, y1 in ((.48, .60), (.68, .80), (.88, 1.00)): q = boxb(X - .035, X - .012, Y + y0, Y + y1, b0 + .06, b1 - .04, .005); v.add(q if s > 0 else q.mx(), 'woodp', d, share='slat', grain='z', uvk=.7)
        for z in (b0 + .10, bc - .6, bc + .6, b1 - .10): q = boxb(X - .012, X + .012, Y + .40, Y + 1.02, z - .03, z + .03, .004); v.add(q if s > 0 else q.mx(), 'paint', d, share='slp', detail=1, uvk=.6)
        for z in np.linspace(b0 + .15, b1 - .15, 9): q = tube([(X + .046, Y + .30, z - .03), (X + .066, Y + .28, z), (X + .046, Y + .30, z + .03)], .006, 4); v.add(q if s > 0 else q.mx(), 'metal', d, share='rhk', detail=2)
    bench(v, X, Y, b0 + .10, b1 - .60)
    v.add(boxb(-X - .008, X + .008, Y - .06, Y + .42, b1, b1 + .02, .004), 'paint', 'hull', tint=.45); [v.add(boxb(-X + .02, X - .02, Y + a, Y + a + .11, b1 - .01, b1 + .012, .004), 'woodp', 'hull', share='fslat', grain='x', uvk=.7) for a in (.48, .68, .88)]
    v.add(boxb(-X - .02, X + .02, Y - .06, Y + .42, b0 - .022, b0, .004), 'paint', 'tailgate', tint=.5); 
    for x in (-.95, -.48, 0, .48, .95): v.add(boxb(x - .03, x + .03, Y - .04, Y + .40, b0 - .05, b0 - .02, .006), 'paint', 'tailgate', share='tpost', detail=1, uvk=.8)
    v.add(boxb(-X, X, Y - .10, Y - .03, b0 - .055, b0 - .02, .006), 'paint', 'tailgate', uvk=.7); v.sym(tube([(X + .03, Y + .44, b0 + .02), (X + .02, Y + .20, b0 - .10), (X - .06, Y + .34, b0 - .05)], .007, 4), 'metal', 'tailgate', detail=2, share='chn'); v.sym(boxb(.72, 1.06, .74, .80, b0 - .09, b0 - .04, .01), 'paint', 'hull', share='rbump', detail=1); v.sym(boxb(.70, .76, .78, 1.05, b0 - .05, b0 + .0), 'paint', 'hull', share='rbb', detail=1)
    # 덮개 천막: 활 다섯 개 사이가 살짝 처지고 옆이 접힌다
    prof = [(1.075, 1.56), (1.075, 1.80), (1.07, 2.10), (1.045, 2.34), (.95, 2.55), (.74, 2.68), (.42, 2.745), (0, 2.765)]; prof = prof + [(-x, y) for x, y in prof[-2::-1]]; NB = 5; SC = []
    for i in range(4 * (NB - 1) + 1):
        w = i / (4 * (NB - 1)); z = lerp(b0 - .03, b1 + .03, w); f = math.sin(math.pi * ((i % 4) / 4)) ** 1; SC.append([(x * (1 - .018 * f) + (0 if abs(x) < 1 else .010 * math.sin(z * 9 + y * 4)), y - (.040 * f if y > 2.3 else 0) - (.05 * (1 - abs(math.sin(z * 2.6))) if y < 1.6 else 0), z) for x, y in prof])
    top = thicken(loft(SC, cap0=False, cap1=False, closed=False), .012); v.add(orient(top), 'canvas', 'canvas', tint=.62, wrinkle=.55, smooth=55, uvk=.85, nocull=1); v.add(orient(prism([(x * .985, y - .01) for x, y in prof], b1 + .012, b1 + .024, 'z')), 'canvas', 'canvas', tint=.5, wrinkle=.7, uvk=.6, nocull=1)
    v.sym(orient(thicken(grid(lambda u, w: (1.055 - .15 * max(0, w - .55) ** 1.5 * 2.2 - .30 * (u + .10 * math.sin(w * 8)) * (1 - .45 * w), lerp(1.62, 2.52 - .10 * u, w), b0 - .035 + .035 * math.sin(u * 9 + w * 3)), 4, 5), .010)), 'canvas', 'canvas', share='curt', wrinkle=.8, uvk=.8, nocull=1)
    for i in range(NB): z = lerp(b0 + .02, b1 - .02, i / (NB - 1)); v.add(tube([(x * .975, y - .022, z) for x, y in prof[1:-1]], .015, 5, caps=False), 'woodp', 'canvas', share='bow', detail=1, uvk=.6)
    for s in (1, -1): v.add(tube(sum([[(s * 1.088, 1.62, z - .16), (s * 1.10, 1.47, z)] for z in np.linspace(b0 + .3, b1 - .15, 9)], []), .005, 4, caps=False), 'rope', 'canvas', detail=2, share='lace%d' % s)
    # 아래: 연료통, 공구함, 예비 바퀴, 흙받이판
    v.add(boxb(-1.03, -.50, .62, 1.0, -.72, .02, .05, 1), 'paint', 'hull', tint=.5); [v.add(boxb(-1.04, -.49, .61, 1.01, z - .02, z + .02, .02), 'metal', 'hull', share='tkst', detail=1, uvk=.5) for z in (-.55, -.15)]; v.add(cyl(.05, .05, 10, 'x', at=(-1.05, .93, -.35), bev=.008), 'metal', 'hull', detail=1)
    for s in (1, -1): v.add(boxb(*sorted((s * .62, s * 1.05)), .54, 1.08, b0 + .16, b0 + .175), 'rubber', 'hull', share='flap', detail=1, uvk=.4); put(v, 'tl', taillight(.04), (s * .62, .98, b0 - .05), ry=180); v.add(boxb(*sorted((s * .55, s * 1.02)), 1.0, 1.10, R1 + .52, R1 + .535), 'rubber', 'hull', share='flapf', detail=2, uvk=.3)
    # ── 바퀴 ──
    wh = wheel(R, .185, .262, 26, 'ndt', 6, dish=.035, off=.012, holes=6, hubr=.085, hubl=.10, uvk=1.6); wr = wheel(R, .185, .262, 24, 'ndt', 6, dish=-.055, off=.03, holes=6, hubr=.075, hubl=.10, uvk=1.0)
    put(v, 'spw', [(m, a, b, dict({k: x for k, x in c.items() if k != 'nm'}, uvk=.6)) for m, a, b, c in wh if b < 2], (.86, .80, -.36), 'spare')
    for s, d in ((1, 'l'), (-1, 'r')):
        add_wheel(v, f'wheel_{d}1', (s * .80, R, FZ), wh, 'wf', mirror=s < 0, radius=R, steer=1)
        for j, z in ((2, R1), (3, R2)):
            n = f'wheel_{d}{j}'; add_wheel(v, n, (s * .955, R, z), wr, 'wr', mirror=s < 0, radius=R, spin=17 * j)
            for i, p in enumerate(wr[:1] + wr[2:3]): q = p[0].rot('x', 40); q = q.mx() if s > 0 else q; v.add(q.at((s * .725, R, z)), p[1], n, share=f'wi{i}', uvk=.40, ref=p[0], detail=0, **{k: x for k, x in p[3].items() if k != 'uvk'})
    # ── 짐 ──
    CR = crate(.80, .30, .38)
    for x, y, z, r, nd in ((-.44, 0, -.20, 2, 'crates'), (-.46, .315, -.21, -4, 'crates'), (.44, 0, -.21, -3, 'crates'), (0.02, 0, -.66, 88, 'cargo')): put(v, 'crate', CR, (x, Y + y, z), nd, ry=r)
    put(v, 'jer', jerrycan(), (.42, Y + .305, -.20), 'crates', ry=90); put(v, 'jer', jerrycan(), (.64, Y + .305, -.18), 'crates', ry=84); put(v, 'jer', jerrycan(), (.85, .705, .62), ry=0); v.add(boxb(.74, .98, .705, .73, .50, .74), 'metal', 'hull', detail=2)
    # ── 표시 ──
    W_ = (212, 210, 198); v.decals.append(dict(star=1, circle=1, at=(0, 1.60, 2.10), n=(0, 1, 0), up=(0, 0, 1), h=.50, color=W_, wear=.3, node='hood'))
    for s in (1, -1): v.decals.append(dict(star=1, at=(s * W, 1.16, 1.27), n=(s, 0, 0), h=.16, color=W_, wear=.3, node='hull')); v.decals.append(dict(text='41 2607', at=(s * .53, 1.36, 2.02), n=(s, .15, 0), h=.075, color=W_, wear=.2, node='hood', depth=.1))
    v.decals.append(dict(text='B-24', at=(-.84, .78, 3.345), n=(0, 0, 1), h=.10, color=W_, wear=.25, node='hull')); v.decals.append(dict(text='7T', at=(.86, .78, 3.345), n=(0, 0, 1), h=.10, color=W_, wear=.25, node='hull')); v.decals.append(dict(star=1, at=(0, Y + .19, b0 - .04), n=(0, 0, -1), h=.26, color=W_, wear=.35, node='tailgate')); v.decals.append(dict(text='B-24', at=(.72, Y + .18, b0 - .03), n=(0, 0, -1), h=.10, color=W_, wear=.3, node='tailgate'))
    # ── 게임용 ──
    v.zone('engine', (-.58, .75, 1.6), (.58, 1.64, 2.76), 1); v.zone('crew', (-.75, .92, .42), (.75, 2.14, 1.42), 0); v.zone('cargo', (-1.08, 1.15, b0), (1.08, 2.76, b1), 0); v.zone('track', (-1.1, 0, 1.83), (1.1, .93, 2.80), 0); v.zone('track', (-1.08, 0, -2.9), (1.08, .95, -.82), 0); v.zone('fuel', (-1.05, .6, -.74), (-.5, 1.02, .04), 1); v.zone('side', (-1.08, .7, b0), (1.08, 1.2, 1.4), 1)
    v.seat('driver', (.38, .94, .74), 0, 'drive'); v.seat('passenger', (-.36, .92, .74), 0, 'sit_truck')
    for i in range(4):
        for s in (1, -1): v.seat('bench%d' % (i * 2 + (s < 0)), (s * .81, Y - .03, -.95 - i * .62), -90 * s, 'sit_truck')
    v.socket('exhaust_l', (-1.04, .58, -.14), 'hull', (-1, 0, -.2)); v.socket('smoke', (0, 1.6, 2.1), 'hull', (0, 1, 0)); v.socket('lamp_l', (.74, 1.33, 2.72), 'hull'); v.socket('lamp_r', (-.74, 1.33, 2.72), 'hull'); return v
