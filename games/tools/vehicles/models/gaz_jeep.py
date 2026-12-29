# GAZ-67B 지휘차. 길이 3.35, 폭 1.69, 높이 1.70(앞창), 축거 2.10, 바퀴 지름 0.77 (m). 각진 흙받이, 가는 세로 살 창살
from vkit import *
from vparts import *
from vtruck import *

FZ, RZ, R, TX = 1.10, -1.00, .385, .722; BW = .66
def build():
    v = Vehicle('gaz_jeep', kind='car', name='GAZ-67B 지휘차', mass=1320, burnt=1, loose=[['hood'], ['wheel_l1'], ['wheel_r2'], ['spare'], ['windshield'], ['seats']], gone=['cargo', 'top'], dent=.05)
    v.paint = dict(base=dict(canvas=((128, 116, 82), .95, 0), seat=((60, 52, 40), .8, 0)), dusty=.95, dust=1.15, muddy=.72, mud=1.1, streak=.18, wear=.9, rust=.4)
    for n, p, a in (('hull', (0, .6, 0), 'root'), ('hood', (0, 1.10, .60), 'hull'), ('spare', (0, .85, -1.62), 'hull'), ('windshield', (0, 1.13, .42), 'hull'), ('seats', (0, .75, -.2), 'hull'), ('cargo', (0, .8, -1.0), 'hull'), ('top', (0, 1.1, -1.45), 'hull')): v.node(n, p, a)
    # ── 틀·차축 ──
    rail(v, .33, [(-1.50, .50, .58), (-1.0, .54, .62), (-.6, .48, .57), (.6, .48, .57), (1.56, .52, .60)], .05)
    for z in (-1.46, -.1, .62, 1.50): v.add(box(.66, .06, .05, (0, .54, z)), 'paint', 'hull', detail=1, share='cross', uvk=.4)
    for z in (FZ, RZ):
        live_axle(v, z, R, .64, .038, .135, shaft=(0, .50, .15 if z > 0 else -.15), x=0)
        for dz in (-.10, .10): leaf(v, .47, z + dz * 3.2, .43, .52, .62, .045, share='leaf%d%d' % (z > 0, dz > 0))
    v.add(boxb(-.16, .16, .36, .56, -.10, .42, .03), 'metal', 'hull', uvk=.5); v.add(boxb(-.15, .15, .40, .72, .55, 1.30, .03), 'metal', 'hull', uvk=.4); v.add(lathe([(0, -.24), (.055, -.23), (.06, .23), (0, .24)], 10, 'z', at=(-.42, .46, -.30)), 'exhaust', 'hull', detail=1, uvk=.6); v.add(tube([(-.42, .46, -.54), (-.46, .46, -.9), (-.44, .48, -1.55)], .02, 6), 'exhaust', 'hull', detail=1)
    # ── 몸통: 평평한 옆판, 낮게 깎인 출입구 ──
    side = [(.60, .56), (.60, 1.06), (.44, 1.13), (.40, 1.13), (.34, 1.08), (.29, .92), (.24, .80), (.17, .74), (-.36, .74), (-.44, .80), (-.49, .93), (-.54, 1.05), (-.62, 1.10), (-1.52, 1.10), (-1.54, 1.07), (-1.54, .70), (-1.44, .70), (-1.33, .86), (-.67, .86), (-.55, .56)]
    ps = orient(prism(side, BW - .016, BW, 'x')); v.add(ps, 'paint', 'hull', share='side', tint=.5, nocull=1); v.add(ps.mx(), 'paint', 'hull', share='side', nocull=1); v.sym(tube([(BW - .004, y, z) for z, y in side[2:14]], .012, 5, caps=False), 'paint', 'hull', share='rim', detail=1, uvk=.7)
    v.add(boxb(-BW, BW, .70, 1.10, -1.55, -1.534, .004), 'paint', 'hull', tint=.45, nocull=1); v.add(tube([(-BW, 1.10, -1.54), (BW, 1.10, -1.54)], .012, 5, caps=False), 'paint', 'hull', detail=1); v.add(prism(rounded_rect(1.0, .24, .03, 2, (0, .90)), -1.566, -1.55, 'z', bev=.005), 'paint', 'hull', tint=.55)
    v.add(boxb(-BW + .01, BW - .01, .555, .57, -.62, .58), 'paint', 'hull', uvk=.55, tint=.35); v.add(boxb(-BW + .01, BW - .01, .68, .695, -1.53, -.62), 'paint', 'hull', uvk=.5, tint=.35); v.add(boxb(-BW + .01, BW - .01, .56, .69, -.63, -.615), 'paint', 'hull', uvk=.4)
    for s in (1, -1): v.add(boxb(*sorted((s * .44, s * (BW - .016))), .69, .90, -1.40, -.62, .02), 'paint', 'hull', share='well', uvk=.6)
    # 뒷 흙받이: 납작하고 각진 날개
    for s in (1, -1): P = [(-.56, .78), (-.68, .905), (-1.34, .905), (-1.50, .70)]; m = orient(prism(P + [(z, y - .012) for z, y in P[::-1]], BW - .01, .845, 'x')); L = orient(prism(P + [(z, y - .05) for z, y in P[::-1]], .833, .845, 'x')); v.add(m if s > 0 else m.mx(), 'paint', 'hull', share='rf'); v.add(L if s > 0 else L.mx(), 'paint', 'hull', share='rfl', uvk=.8)
    # 앞 칸막이와 계기판
    v.add(orient(prism([(-BW, .56), (BW, .56), (BW, 1.06), (.48, 1.115), (-.48, 1.115), (-BW, 1.06)], .585, .60, 'z')), 'paint', 'hull', tint=.45, uvk=.8); v.add(orient(loft([[(-BW, 1.05, .60), (-.50, 1.105, .60), (0, 1.118, .60), (.50, 1.105, .60), (BW, 1.05, .60), (BW, 1.02, .60), (-BW, 1.02, .60)], [(-BW, 1.12, .40), (-.5, 1.135, .40), (0, 1.14, .40), (.5, 1.135, .40), (BW, 1.12, .40), (BW, 1.08, .40), (-BW, 1.08, .40)]])), 'paint', 'hull', tint=.45)
    v.add(boxb(-BW + .02, BW - .02, .90, 1.10, .385, .405, .006), 'paint', 'hull', tint=.55); [v.add(cyl(r, .012, 12, 'z', at=(x, 1.0, .382), bev=.003), 'dial', 'hull', detail=1, uvk=1.2) for x, r in ((.10, .048), (.22, .036), (-.02, .036))]; steering(v, (.33, 1.20, .16), .205, 52, col=.62)
    for x, h in ((.02, .32), (-.08, .24)): v.add(tube([(x, .57, .18), (x + .01, .57 + h * .6, .16), (x + .03, .57 + h, .06)], .009, 5), 'black', 'hull', detail=1)
    # ── 보닛과 창살 ──
    def sec(z, w, y0, y1, y2): h = [(0, y2), (w * .45, y2 - .008), (w * .78, y2 - .045), (w * .95, y1 + .01), (w, y1 - .05), (w, y0)]; return [(x, y, z) for x, y in h] + [(-x, y, z) for x, y in h[:0:-1]]
    HD = [sec(1.50, .275, .88, 1.055, 1.115), sec(1.15, .335, .86, 1.06, 1.132), sec(.60, .435, .84, 1.055, 1.138)]; v.add(orient(loft(HD)), 'paint', 'hood', tint=.56, smooth=50, uvk=1.15); v.seams.append(([(0, 1.117, 1.50), (0, 1.14, .60)], .009, .010, 'gap'))
    for s in (1, -1): v.add(orient(plate([(s * .436, .87, .60), (s * .278, .89, 1.50), (s * .278, .62, 1.50), (s * .436, .60, .60)], .012)), 'paint', 'hull', share='hs%d' % s, tint=.4, louver=.06, along='z', uvk=1.2); put(v, 'latch', [(box(.03, .08, .03, (0, 0, 0), .005), 'metal', 1)], (s * .315, .90, 1.30)); put(v, 'latch', [(box(.03, .08, .03, (0, 0, 0), .005), 'metal', 1)], (s * .42, .89, .72))
    out = [(-.255, .60), (.255, .60), (.29, .66), (.29, 1.00), (.25, 1.085), (.15, 1.13), (0, 1.14), (-.15, 1.13), (-.25, 1.085), (-.29, 1.00), (-.29, .66)]; slots = [[(x - .013, .68), (x + .013, .68), (x + .013, h), (x - .013, h)] for x, h in [((i - 3.5) * .058, 1.06 - abs(i - 3.5) * .012) for i in range(8)]]
    v.add(orient(prism(out, 1.49, 1.545, 'z', holes=slots, bev=0)), 'paint', 'hull', tint=.5, uvk=1.35, nocull=1); v.add(boxb(-.25, .25, .66, 1.08, 1.45, 1.47), 'grille', 'hull', meshgrid=.022, axes=(0, 1), uvk=.6); v.add(cyl(.028, .04, 10, at=(0, 1.15, 1.51), bev=.006), 'metal', 'hull', detail=1)
    # 앞 흙받이: 넓고 꺾인 판, 전조등은 보닛 옆
    P = [(1.62, .90), (1.48, .985), (.98, .995), (.58, .64)]; fender(v, P, .30, .845, lip=.05, t=.012, skirt=[(1.52, .76), (1.48, .98), (.98, .99), (.62, .68), (.75, .62), (1.45, .62)]); 
    v.sym(orient(plate([(.845, .90, 1.62), (.845, .82, 1.62), (.36, .72, 1.62), (.30, .72, 1.60), (.30, .90, 1.62)], .01)), 'paint', 'hull', share='fF', detail=1)
    for s in (1, -1): put(v, 'lamp', headlight(.092, .11, n=14), (s * .40, 1.10, 1.42)); v.add(cyl(.018, .10, 6, at=(s * .40, 1.02, 1.40)), 'paint', 'hull', detail=1, share='lst'); put(v, 'tl', taillight(.035), (s * .60, .78, -1.58), ry=180)
    v.add(boxb(-.70, .70, .515, .605, 1.665, 1.70, .008), 'paint', 'hull', tint=.5, wear=1.3); v.sym(boxb(.30, .36, .50, .60, 1.5, 1.67), 'paint', 'hull', share='bb', detail=1)
    for s in (1, -1): put(v, 'tow', hook(.9), (s * .33, .62, 1.67)); v.add(boxb(*sorted((s * .36, s * .64)), .52, .60, -1.62, -1.58, .008), 'paint', 'hull', share='rbump', detail=1); v.add(boxb(*sorted((s * .33, s * .38)), .53, .59, -1.6, -1.5), 'paint', 'hull', share='rb2', detail=2)
    # ── 앞창 ──
    a = rad(7); W0 = lambda x, y, z=0.0: (x, 1.135 + y * math.cos(a) + z * math.sin(a), .43 - y * math.sin(a) + z * math.cos(a)); fr = orient(prism([(-.60, 0), (.60, 0), (.60, .50), (.565, .54), (-.565, .54), (-.60, .50)], -.013, .013, 'z', holes=[[(-.565, .04), (-.015, .04), (-.015, .505), (-.565, .505)], [(.015, .04), (.565, .04), (.565, .505), (.015, .505)]])); v.add(fr.fn(lambda x, y, z: W0(x, y, z)), 'paint', 'windshield', tint=.45, nocull=1)
    for s in (1, -1): x0, x1 = sorted((s * .015, s * .565)); v.add(pane([W0(x0, .04), W0(x1, .04), W0(x1, .505), W0(x0, .505)]), 'clear', 'windshield', share='pane%d' % s, uvk=.05, smooth=1); v.add(tube([W0(s * .30, .52, .03), W0(s * .18, .14, .028)], .005, 4), 'black', 'windshield', detail=2, share='wip%d' % s); v.add(tube([W0(s * .60, .30), (s * .655, 1.10, .28)], .008, 4), 'metal', 'windshield', detail=2, share='wsb%d' % s)
    # ── 의자 ──
    for s in (1, -1): x = s * .33; v.add(boxb(x - .22, x + .22, .73, .84, -.44, .02, .035, 1), 'seat', 'seats', share='cush', wrinkle=.8); v.add(boxb(-.22, .22, -.02, .42, -.045, .045, .03, 1).rot('x', -12).at((x, .88, -.46)), 'seat', 'seats', share='backs', wrinkle=.8); v.add(boxb(x - .20, x + .20, .57, .73, -.40, -.02), 'paint', 'hull', share='sbox', uvk=.5)
    v.add(boxb(-.42, .42, .80, .92, -1.36, -.94, .035, 1), 'seat', 'seats', wrinkle=.8); v.add(boxb(-.60, .60, .90, 1.24, -1.50, -1.42, .03, 1), 'seat', 'seats', wrinkle=.8)
    # ── 뒤: 예비 바퀴, 접은 천막, 짐 ──
    wh = wheel(R, .175, .212, 24, 'ndt', 5, dish=.03, off=.0, hubr=.055, hubl=.06, uvk=1.7); put(v, 'spw', [(m.rot('y', 90), a, b, dict({k: x for k, x in c.items() if k != 'nm'}, uvk=.8)) for m, a, b, c in wh if b < 2], (0, .86, -1.66), 'spare', ry=180)
    put(v, 'topr', tarp_roll(1.30, .085, 8, 8, 4, 4), (0, 1.19, -1.52), 'top', ry=90, share=False); v.sym(tube([(.655, 1.12, -1.10), (.67, 1.20, -1.30), (.655, 1.21, -1.52)], .010, 5), 'metal', 'top', share='bow', detail=1); put(v, 'jer', jerrycan(), (.41, .905, -1.20), 'cargo', ry=0, s=.92) ; put(v, 'pack', sack(.46, .22, .30, 4, 'canvas'), (-.28, .92, -1.13), 'cargo', ry=25)
    put(v, 'shv', shovel(.98), (BW + .015, .655, -.10), rz=-90); [v.add(boxb(BW, BW + .035, .625, .685, z - .015, z + .015), 'leather', 'hull', detail=2, share='str') for z in (-.35, .2)]; put(v, 'crow', crowbar(1.0), (-BW - .012, .655, -.05), rz=90)
    v.sym(orient(thicken(grid(lambda u, w: (BW + .012 + .02 * math.sin(u * 7 + w * 5), lerp(1.06, .72, u) - .03 * math.sin(w * math.pi) * (1 - u), lerp(.33, -.40, w)), 3, 5), .008)), 'canvas', 'hull', share='doorc', wrinkle=.9, uvk=1.0, nocull=1)
    for s in (1, -1): v.add(tube([(s * BW, .99, -1.38), (s * (BW + .035), .99, -1.38), (s * (BW + .035), .99, -1.16), (s * BW, .99, -1.16)], .010, 5, caps=False), 'paint', 'hull', detail=1, share='hdl%d' % s)
    # ── 바퀴 ──
    for s, d in ((1, 'l'), (-1, 'r')): add_wheel(v, f'wheel_{d}1', (s * TX, R, FZ), wh, 'w', mirror=s < 0, radius=R, steer=1); add_wheel(v, f'wheel_{d}2', (s * TX, R, RZ), wh, 'w', mirror=s < 0, radius=R, spin=36)
    W = (222, 220, 208)
    for s in (1, -1): v.decals.append(dict(text='1-38', at=(s * .40, .985, 1.03), n=(s, .2, 0), h=.10, color=W, wear=.3, node='hood', depth=.12))
    v.decals.append(dict(text='1-38', at=(-.44, .90, -1.566), n=(0, 0, -1), h=.12, color=W, wear=.3, node='hull')); v.decals.append(dict(text='1-38', at=(.48, .56, 1.70), n=(0, 0, 1), h=.065, color=W, wear=.25, node='hull'))
    v.zone('engine', (-.44, .55, .62), (.44, 1.14, 1.55), 1); v.zone('crew', (-.66, .6, -1.5), (.66, 1.75, .45), 0); v.zone('track', (-.85, 0, .68), (.85, .80, 1.55), 0); v.zone('track', (-.85, 0, -1.42), (.85, .80, -.58), 0); v.zone('fuel', (-.6, .56, .3), (.6, .76, .6), 0)
    v.seat('driver', (.33, .40, -.21), 0, 'drive'); v.seat('passenger', (-.33, .39, -.21), 0, 'sit_truck'); v.seat('rear_l', (.24, .47, -1.12), 0, 'sit_truck'); v.seat('rear_r', (-.24, .47, -1.12), 0, 'sit_truck')
    v.socket('exhaust_l', (-.44, .48, -1.6), 'hull', (0, 0, -1)); v.socket('smoke', (0, 1.1, 1.1), 'hull', (0, 1, 0)); v.socket('lamp_l', (.40, 1.10, 1.48), 'hull'); v.socket('lamp_r', (-.40, 1.10, 1.48), 'hull'); return v
