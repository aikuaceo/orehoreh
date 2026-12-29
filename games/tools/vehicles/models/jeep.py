# 윌리스 MB 지프. 길이 3.36, 폭 1.58, 축거 2.03, 높이 1.77(앞창), 바퀴 지름 0.74 (m)
from vkit import *
from vparts import *
from vtruck import *

FZ, RZ, R, TX = 1.02, -1.01, .365, .622; BW = .70
def build():
    v = Vehicle('jeep', kind='car', name='지프 (윌리스 MB)', mass=1100, burnt=1, loose=[['hood'], ['wheel_l1'], ['wheel_r2'], ['spare'], ['windshield'], ['seats']], gone=['cargo'], dent=.05, recoil=.5)
    OD = (76, 77, 51); v.paint = dict(base=dict(paint=(OD, .66, 0), jerry=((72, 74, 49), .64, 0), canvas=((116, 110, 80), .95, 0), seat=((104, 98, 70), .95, 0)), fadecol=(126, 122, 92), dusty=.95, dust=1.2, muddy=.70, mud=1.1, streak=.16, wear=.95, rust=.35)
    for n, p, a in (('hull', (0, .6, 0), 'root'), ('hood', (0, 1.03, .52), 'hull'), ('spare', (-.30, .80, -1.63), 'hull'), ('windshield', (0, 1.04, .44), 'hull'), ('seats', (0, .7, -.2), 'hull'), ('cargo', (0, .8, -1.0), 'hull')): v.node(n, p, a)
    # ── 틀·차축 ──
    rail(v, .33, [(-1.45, .44, .52), (-1.0, .47, .55), (-.6, .42, .50), (.6, .42, .50), (1.55, .46, .54)], .05)
    for z in (-1.42, -.1, .6, 1.50): v.add(box(.66, .06, .05, (0, .48, z)), 'paint', 'hull', detail=1, share='cross', uvk=.4)
    for z in (FZ, RZ):
        live_axle(v, z, R, .55, .036, .125, shaft=(-.10, .44, .15 if z > 0 else -.15), x=0); leaf(v, .40, z, .415, .47, .92, .045, share='leaf%d' % (z > 0))
    v.add(boxb(-.20, .12, .30, .50, -.10, .42, .03), 'metal', 'hull', uvk=.5); v.add(boxb(-.15, .15, .34, .66, .50, 1.20, .03), 'metal', 'hull', uvk=.4); v.add(lathe([(0, -.22), (.055, -.21), (.06, .21), (0, .22)], 10, 'x', at=(.30, .40, -.30)), 'exhaust', 'hull', detail=1, uvk=.6); v.add(tube([(.5, .40, -.3), (.62, .39, -.42), (.74, .39, -.45)], .02, 6), 'exhaust', 'hull', detail=1)
    # ── 욕조형 몸통 ──
    arch = [(RZ + .43 * math.cos(a), R + .02 + .43 * math.sin(a)) for a in np.linspace(rad(148), rad(32), 9)]
    side = [(.52, .50), (.52, 1.00), (.44, 1.035), (.33, 1.03), (.25, .97), (.185, .80), (.13, .72), (.04, .695), (-.24, .695), (-.34, .72), (-.41, .80), (-.49, .95), (-.55, 1.005), (-.62, 1.02), (-1.49, 1.02), (-1.505, 1.0), (-1.505, .62)] + arch + [(-.56, .50)]
    ps = orient(prism(side, BW - .016, BW, 'x', bev=0)); v.add(ps, 'paint', 'hull', tint=.5, nocull=1); v.add(ps.mx(), 'paint', 'hull', tint=.5, nocull=1)
    rim = [(.44, 1.035), (.33, 1.03), (.25, .97), (.185, .80), (.13, .72), (.04, .695), (-.24, .695), (-.34, .72), (-.41, .80), (-.49, .95), (-.55, 1.005), (-.62, 1.02), (-1.49, 1.02)]; v.sym(tube([(BW, y, z) for z, y in rim], .012, 5, caps=False), 'paint', 'hull', share='rim', detail=1, uvk=.7)
    v.add(boxb(-BW + .005, BW - .005, .60, 1.02, -1.508, -1.492, .004), 'paint', 'hull', tint=.45, ribs=('x' and 0, .46, .05, .006), rib0=.23, nocull=1); v.add(tube([(-BW, 1.02, -1.50), (BW, 1.02, -1.50)], .012, 5, caps=False), 'paint', 'hull', detail=1)
    v.add(boxb(-BW + .01, BW - .01, .50, .515, -.62, .50), 'paint', 'hull', uvk=.55, tint=.35); v.add(boxb(-BW + .01, BW - .01, .60, .615, -1.50, -.62), 'paint', 'hull', uvk=.5, tint=.35); v.add(boxb(-BW + .01, BW - .01, .50, .61, -.63, -.615), 'paint', 'hull', uvk=.4)
    for s in (1, -1): v.add(boxb(*sorted((s * .42, s * (BW - .016))), .60, .86, -1.44, -.60, .02), 'paint', 'hull', share='well', uvk=.6)       # 뒷바퀴 집
    v.add(orient(prism([(-BW, .50), (BW, .50), (BW, 1.0), (.62, 1.045), (-.62, 1.045), (-BW, 1.0)], .505, .52, 'z')), 'paint', 'hull', tint=.45, uvk=.8)                                  # 앞 칸막이
    v.add(orient(loft([[(-BW, 1.0, .52), (-.6, 1.045, .52), (.6, 1.045, .52), (BW, 1.0, .52), (BW, .97, .52), (-BW, .97, .52)], [(-BW, 1.02, .36), (-.6, 1.05, .36), (.6, 1.05, .36), (BW, 1.02, .36), (BW, .98, .36), (-BW, .98, .36)]])), 'paint', 'hull', tint=.45)
    v.add(boxb(-BW + .02, BW - .02, .84, 1.02, .345, .365, .006), 'paint', 'hull', tint=.55); 
    for x, r, dy in ((.02, .05, 0), (.14, .03, .045), (.14, .03, -.045), (-.10, .03, .045), (-.10, .03, -.045)): v.add(cyl(r, .012, 12, 'z', at=(x, .93 + dy, .342), bev=.003), 'dial', 'hull', detail=1, uvk=1.2)
    v.add(tube([(-.30, .97, .345), (-.30, .985, .30), (-.52, .985, .30), (-.52, .97, .345)], .010, 5), 'black', 'hull', detail=1); steering(v, (.34, 1.12, .12), .205, 50, col=.62); 
    for x, h in ((.02, .34), (-.10, .26), (-.16, .26)): v.add(tube([(x, .51, .16), (x + .01, .51 + h * .6, .14), (x + .03, .51 + h, .04)], .009, 5), 'black', 'hull', detail=1); v.add(dome(.018, .016, 8, 3).at((x + .03, .51 + h, .04)), 'black', 'hull', detail=2)
    # ── 보닛·앞 얼굴 ──
    zf, zb = 1.44, .515; hw = lambda z: lerp(.395, .445, (zf - z) / (zf - zb)); hy = lambda z: lerp(.985, 1.035, (zf - z) / (zf - zb))
    S = [[(-hw(z) - .012, hy(z) - .15, z), (-hw(z) - .006, hy(z) - .035, z), (-hw(z) + .035, hy(z) - .004, z), (0, hy(z) + .008, z), (hw(z) - .035, hy(z) - .004, z), (hw(z) + .006, hy(z) - .035, z), (hw(z) + .012, hy(z) - .15, z)] for z in (zf, 1.0, zb)]; m = loft(S, cap0=False, cap1=False, closed=False); v.add(orient(thicken(m, .010)), 'paint', 'hood', tint=.58, smooth=50, uvk=1.15, nocull=1)
    v.sym(orient(plate([(.405, .985 - .14, zf), (.455, 1.035 - .14, zb), (.455, .55, zb), (.405, .55, zf)], .01, side=1)), 'paint', 'hull', share='engs', tint=.35, uvk=.6); v.add(box(.05, .02, .03, (0, 1.0, 1.44)), 'metal', 'hood', detail=2)
    out = [(-.40, .545), (.40, .545), (.505, .62), (.505, .90), (.46, .975), (.40, .995), (-.40, .995), (-.46, .975), (-.505, .90), (-.505, .62)]; slots = [[(x - .021, .60), (x + .021, .60), (x + .021, .935), (x - .021, .935)] for x in [(i - 4) * .0625 for i in range(9)]]
    v.add(orient(prism(out, 1.435, 1.462, 'z', holes=slots + [circle2(.098, 14, (s * .388, .80)) for s in (-1, 1)] + [circle2(.034, 8, (s * .388, .645)) for s in (-1, 1)])), 'paint', 'hull', tint=.5, uvk=1.35, nocull=1, wear=1.2); v.add(boxb(-.40, .40, .57, .96, 1.36, 1.40), 'grille', 'hull', meshgrid=.022, axes=(0, 1), uvk=.6)
    for s in (1, -1): put(v, 'lamp', headlight(.090, .07, n=14), (s * .388, .80, 1.425)); put(v, 'mark', [(lathe([(.03, 0), (.02, .012), (0, .014)], 8, 'z'), 'lamp', 1)], (s * .388, .645, 1.445))
    for s in (1, -1): put(v, 'latch', [(box(.03, .09, .03, (0, 0, 0), .005), 'metal', 1), (cyl(.008, .05, 5, 'z'), 'metal', 2)], (s * .425, .91, 1.30)); put(v, 'latch', [(box(.03, .09, .03, (0, 0, 0), .005), 'metal', 1), (cyl(.008, .05, 5, 'z'), 'metal', 2)], (s * .455, .95, .62))
    P = [(1.50, .70), (1.485, .755), (1.40, .785), (.74, .835), (.63, .80), (.545, .60)]; fender(v, P, .40, .785, lip=.045, t=.010); v.sym(orient(plate([(.785, .70, 1.50), (.785, .655, 1.50), (.40, .72, 1.50), (.40, .755, 1.49)], .01)), 'paint', 'hull', share='ff', detail=1)
    for s in (1, -1): put(v, 'blk', [(lathe([(0, -.05), (.03, -.045), (.036, .0), (.036, .012), (0, .02)], 8, 'z'), 'paint', 1), (lathe([(.026, .014), (0, .024)], 8, 'z'), 'lamp', 2)], (s * .62, .85, 1.34)) if s > 0 else None
    v.add(boxb(-.68, .68, .475, .585, 1.555, 1.60, .008), 'paint', 'hull', tint=.5, wear=1.3); v.sym(boxb(.30, .36, .46, .56, 1.45, 1.56), 'paint', 'hull', share='bb', detail=1); 
    for s in (1, -1): put(v, 'tow', hook(.9), (s * .33, .605, 1.57)); v.add(boxb(*sorted((s * .42, s * .66)), .50, .60, -1.56, -1.51, .008), 'paint', 'hull', share='rbump', detail=1)
    put(v, 'pint', [(box(.10, .10, .04, (0, 0, 0), .01), 'metal', 1), (tube([(0, .0, -.02), (0, .02, -.08), (0, -.03, -.10), (0, -.05, -.05)], .013, 5), 'metal', 1)], (0, .52, -1.52))
    # ── 앞창(세워짐) ──
    a = rad(9); W0 = lambda x, y, z=0.0: (x, 1.045 + y * math.cos(a) + z * math.sin(a), .435 - y * math.sin(a) + z * math.cos(a)); fr = orient(prism([(-.665, .0), (.665, .0), (.665, .50), (.62, .555), (-.62, .555), (-.665, .50)], -.014, .014, 'z', holes=[[(-.625, .13), (-.018, .13), (-.018, .515), (-.60, .515), (-.625, .49)], [(.018, .13), (.625, .13), (.625, .49), (.60, .515), (.018, .515)]])); v.add(fr.fn(lambda x, y, z: W0(x, y, z)), 'paint', 'windshield', tint=.45, nocull=1)
    for s in (1, -1): x0, x1 = sorted((s * .018, s * .625)); v.add(pane([W0(x0, .13), W0(x1, .13), W0(x1, .515), W0(x0, .515)]), 'clear', 'windshield', share='pane%d' % s, uvk=.05, smooth=1); v.add(tube([W0(s * .33, .53, .03), W0(s * .20, .22, .028)], .005, 4), 'black', 'windshield', detail=2, share='wip%d' % s); v.add(box(.05, .09, .03, (s * .60, 1.055, .47), .006), 'metal', 'windshield', detail=1, share='wh')
    # ── 의자 ──
    for s in (1, -1):
        x = s * .34; v.add(boxb(x - .21, x + .21, .66, .755, -.42, .02, .03, 1), 'seat', 'seats', share='cush', wrinkle=.7); v.add(boxb(-.20, .20, -.02, .36, -.035, .035, .025, 1).rot('x', -14).at((x, .82, -.43)), 'seat', 'seats', share='backs', wrinkle=.7); v.add(tube([(x - .20, .62, -.38), (x - .21, .85, -.46), (x - .20, 1.17, -.545), (x - .14, 1.21, -.56), (x + .14, 1.21, -.56), (x + .20, 1.17, -.545), (x + .21, .85, -.46), (x + .20, .62, -.38)], .013, 5, caps=False), 'paint', 'seats', share='sfr', detail=1); v.add(boxb(x - .19, x + .19, .515, .66, -.38, -.02), 'paint', 'hull', share='sbox', uvk=.5)
    v.add(boxb(-.40, .40, .76, .85, -1.36, -.94, .03, 1), 'seat', 'seats', wrinkle=.7); v.add(boxb(-.40, .40, .86, 1.17, -1.47, -1.41, .025, 1), 'seat', 'seats', wrinkle=.7)
    # ── 뒤: 예비 바퀴, 기름통, 접은 지붕, 등 ──
    wh = wheel(R, .165, .212, 24, 'ndt', 5, dish=.03, off=.0, hubr=.05, hubl=.05, uvk=1.7); q = [(m.rot('y', 180), a, b, c) for m, a, b, c in wh]; put(v, 'spw', [(m.rot('y', 90), a, b, dict({k: x for k, x in c.items() if k != 'nm'}, uvk=.8)) for m, a, b, c in wh if b < 2], (-.30, .80, -1.62), 'spare', ry=180)
    put(v, 'jer', jerrycan(), (.40, .62, -1.60)); v.add(tube([(.22, .72, -1.51), (.22, .72, -1.70), (.58, .72, -1.70), (.58, .72, -1.51)], .010, 5, caps=False), 'metal', 'hull', detail=1); v.add(boxb(.22, .58, .60, .62, -1.70, -1.51), 'metal', 'hull', detail=1)
    for s in (1, -1): put(v, 'tl', taillight(.036), (s * .60, .92, -1.52), ry=180); put(v, 'refl', [(lathe([(.038, 0), (.034, .010), (0, .011)], 10, 'z'), 'lampred', 1)], (s * .60, .80, -1.508), ry=180); v.add(tube([(s * .55, 1.02, -1.42), (s * .55, 1.09, -1.42), (s * .55, 1.09, -1.10), (s * .55, 1.02, -1.10)], .010, 5, caps=False), 'paint', 'hull', detail=1, share='gh')
    put(v, 'top', tarp_roll(1.24, .075, 8, 7, 4, 3), (0, 1.09, -1.52), 'cargo', ry=90, share=False); put(v, 'pack', sack(.44, .24, .30, 4, 'canvas'), (.20, .86, -1.13), 'cargo', ry=25); put(v, 'ammo', crate(.36, .19, .17, 'paint', False, False), (-.30, .86, -1.15), 'cargo', ry=80)
    # 옆: 삽과 도끼
    put(v, 'shv', shovel(.98), (.715, .625, -.35), rz=-90); put(v, 'axe', axe(.80), (.715, .875, .42), rz=-90, share=False)
    for z in (-.15, .22): v.add(boxb(BW, BW + .035, .60, .66, z - .015, z + .015), 'leather', 'hull', detail=2, share='str')
    v.add(cyl(.045, .02, 10, 'x', at=(BW + .005, .90, -.62)), 'paint', 'hull', detail=1); antenna_(v)
    for s in (1, -1): v.add(tube([(s * BW, .90, -1.40), (s * (BW + .035), .90, -1.40), (s * (BW + .035), .90, -1.20), (s * BW, .90, -1.20)], .010, 5, caps=False), 'paint', 'hull', detail=1, share='hdl%d' % s)
    # ── 바퀴 ──
    for s, d in ((1, 'l'), (-1, 'r')): add_wheel(v, f'wheel_{d}1', (s * TX, R, FZ), wh, 'w', mirror=s < 0, radius=R, steer=1); add_wheel(v, f'wheel_{d}2', (s * TX, R, RZ), wh, 'w', mirror=s < 0, radius=R, spin=36)
    # ── 표시 ──
    v.decals.append(dict(star=1, circle=1, at=(0, 1.02, .98), n=(0, 1, 0), up=(0, 0, 1), h=.44, color=(212, 210, 198), wear=.3, node='hood')); W = (212, 210, 198)
    for s in (1, -1): v.decals.append(dict(star=1, at=(s * BW, .87, -.98), n=(s, 0, 0), h=.19, color=W, wear=.3, node='hull'))
    v.decals.append(dict(text='C-7', at=(.46, .53, 1.60), n=(0, 0, 1), h=.075, color=W, wear=.25, node='hull')); v.decals.append(dict(text='12', at=(-.50, .53, 1.60), n=(0, 0, 1), h=.075, color=W, wear=.25, node='hull'))
    for s in (1, -1): v.decals.append(dict(text='20 317 214', at=(s * .455, .955, 1.02), n=(s, .1, 0), h=.052, color=(150, 156, 160), wear=.2, node='hood', depth=.08))
    v.zone('engine', (-.46, .50, .55), (.46, 1.04, 1.47), 1); v.zone('crew', (-.70, .55, -1.45), (.70, 1.65, .45), 0); v.zone('track', (-.79, 0, .62), (.79, .76, 1.42), 0); v.zone('track', (-.79, 0, -1.40), (.79, .76, -.62), 0); v.zone('fuel', (.05, .5, -.42), (.60, .70, .0), 0)
    v.seat('driver', (.34, .32, -.20), 0, 'drive'); v.seat('passenger', (-.34, .31, -.20), 0, 'sit_truck'); v.seat('rear_l', (.20, .40, -1.12), 0, 'sit_truck'); v.seat('rear_r', (-.20, .40, -1.12), 0, 'sit_truck')
    v.socket('exhaust_l', (.76, .39, -.45), 'hull', (1, 0, -.2)); v.socket('smoke', (0, 1.0, 1.0), 'hull', (0, 1, 0)); v.socket('lamp_l', (.388, .80, 1.46), 'hull'); v.socket('lamp_r', (-.388, .80, 1.46), 'hull'); return v
def antenna_(v):
    v.add(lathe([(.03, 0), (.03, .03), (.016, .05), (.012, .12)], 8, at=(-.62, 1.02, -1.46)), 'rubber', 'hull', detail=1); v.add(cyl(.006, 1.7, 4, at=(0, .95, 0), r1=.003).rot('x', -4).at((-.62, 1.02, -1.46)), 'black', 'hull', detail=1, nobox=1, noocc=1, uvk=.4)
