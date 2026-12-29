# ZIS-5V 3톤 트럭(전시형: 각진 흙받이, 나무 운전실). 길이 6.06, 폭 2.24, 높이 2.16, 축거 3.81, 바퀴 지름 0.93 (m)
# fuel_truck: 같은 차의 짐칸에 200 L 드럼통을 실은 것
from vkit import *
from vparts import *
from vtruck import *

FZ, RZ = 2.24, -1.57; R = .465
def build(id):
    fuel = id == 'fuel_truck'
    v = Vehicle(id, kind='truck', name='연료 수송 트럭' if fuel else 'ZIS-5V 트럭', mass=5200 if fuel else 4100, burnt=1, loose=[['door_l'], ['door_r'], ['wheel_l1'], ['wheel_r2'], ['hood'], ['tailgate']] + ([['drum_a'], ['drum_b'], ['drum_c']] if fuel else [['cargo_a']]), gone=['side_l'] if fuel else [], dent=.08)
    v.paint = dict(dusty=1.35, dust=1.1, mud=1.05, streak=.22, wear=.9, rust=.55, muddy=.95, oil=[((0, .6, 1.6), .7, .4)])
    v.node('hull', (0, .95, 0)); v.node('door_l', (.76, 1.5, 1.20), 'hull'); v.node('door_r', (-.76, 1.5, 1.20), 'hull'); v.node('hood', (0, 1.6, 1.32), 'hull')
    # ── 틀과 바퀴 축 ──
    rail(v, .40, [(-2.95, .74, .84), (-.9, .72, .86), (1.0, .70, .85), (2.6, .70, .82), (2.86, .66, .76)], .065)
    for z in (-2.93, -1.0, .1, 1.35, 2.55): v.add(box(.80, .09, .06, (0, .78, z)), 'paint', 'hull', detail=1, share='cross', uvk=.4)
    for s in (1, -1): v.add(tube([(s * .40, .74, 2.80), (s * .40, .735, 2.92), (s * .40, .68, 2.985), (s * .40, .60, 2.97)], .04, 6), 'metal', 'hull', share='horn', uvk=.7, detail=1)
    v.add(cyl(.028, 1.12, 8, 'x', at=(0, .66, 2.985), bev=.006), 'metal', 'hull', uvk=.7); v.sym(boxb(.44, .56, .60, .72, 2.955, 3.015, .01), 'metal', 'hull', share='hornE', uvk=.6, detail=1)
    leaf(v, .47, FZ, .56, .70, 1.05); leaf(v, .53, RZ, .60, .74, 1.35, share='leafR'); beam_axle(v, FZ, .47, .74); live_axle(v, RZ, R + .02, .80, .06, .19, shaft=(0, .66, .62))
    v.add(boxb(-.17, .17, .52, .86, .55, 1.25, .04, 2), 'metal', 'hull', uvk=.5); v.add(boxb(-.20, .20, .52, .92, 1.25, 2.35, .05, 1), 'metal', 'hull', uvk=.4)       # 변속기, 기관 아래
    v.add(lathe([(0, -.45), (.075, -.44), (.085, -.40), (.085, .40), (.075, .44), (0, .45)], 10, 'z', at=(-.56, .58, -.15)), 'exhaust', 'hull', uvk=.6, detail=1); v.add(tube([(-.30, .74, 1.6), (-.50, .62, 1.1), (-.56, .58, .3)], .028, 6, caps=False), 'exhaust', 'hull', detail=1, uvk=.6); v.add(tube([(-.56, .58, -.6), (-.58, .58, -1.0), (-.98, .56, -1.12)], .026, 6), 'exhaust', 'hull', detail=1, uvk=.6)
    # ── 보닛과 방열기 ──
    def sec(z, w, y0, y1, y2): h = [(0, y2), (w * .50, y2 - .012), (w * .80, y2 - .055), (w * .95, y1 + .015), (w, y1 - .05), (w, y0)]; return [(x, y, z) for x, y in h] + [(-x, y, z) for x, y in h[:0:-1]]
    HD = [sec(2.49, .335, .90, 1.44, 1.535), sec(1.95, .405, .90, 1.475, 1.585), sec(1.30, .50, .92, 1.52, 1.655)]
    top = loft(HD, cap0=False, cap1=False, closed=True); v.add(orient(loft(HD)), 'paint', 'hood', tint=.55, smooth=50)
    v.seams.append(([(0, 1.537, 2.49), (0, 1.587, 1.95), (0, 1.657, 1.3)], .009, .010, 'gap')); v.sym(cyl(.012, 1.16, 6, 'z', at=(0, 0, 0)).fn(lambda x, y, z: (x + lerp(.492, .333, (z + .58) / 1.16), y + lerp(1.475, 1.40, (z + .58) / 1.16), z + 1.89)), 'metal', 'hood', share='hoodhinge', detail=2, uvk=.5)
    for s in (1, -1):                      # 옆 통풍 홈
        for i in range(12): z = 1.52 + i * .062; w = lerp(.50, .335, (z - 1.3) / 1.19) + .004; v.stamps  # 자리표시
    v.sym(orient(plate([(.502 - .0, 1.36, 1.46), (.502, 1.06, 1.46), (.393, 1.06, 2.24), (.393, 1.34, 2.24)], .012, side=1)), 'paint', 'hood', share='louvre', louver=.058, along='z', uvk=1.3, tint=.5)
    arch = [(-.355, .72), (.355, .72), (.365, .95), (.36, 1.40), (.335, 1.49), (.26, 1.55), (.13, 1.578), (0, 1.585)]; arch = arch + [(-x, y) for x, y in arch[-2:1:-1]]
    hole = [(-.27, .93), (.27, .93), (.27, 1.36), (.24, 1.42), (.12, 1.455), (0, 1.462), (-.12, 1.455), (-.24, 1.42), (-.27, 1.36)]
    v.add(orient(prism(arch, 2.48, 2.605, 'z', bev=.018, seg=1, holes=[hole])), 'paint', 'hull', tint=.42, smooth=50); v.add(boxb(-.28, .28, .92, 1.47, 2.50, 2.535), 'grille', 'hull', louver=.033, along='y', uvk=1.6, wear=.2)
    v.add(cyl(.036, .055, 10, at=(0, 1.61, 2.55), bev=.008), 'metal', 'hull', detail=1); v.add(cyl(.022, .10, 8, 'z', at=(0, .80, 2.63), bev=.004), 'metal', 'hull', detail=1, uvk=.8)
    v.add(cyl(.016, 1.06, 6, 'x', at=(0, 1.10, 2.62)), 'metal', 'hull', detail=1, uvk=.7)
    for s in (1, -1): put(v, 'lamp', headlight(.118, .15, n=14), (s * .455, 1.12, 2.66)); v.add(boxb(s * .455 - .015, s * .455 + .015, .98, 1.05, 2.60, 2.63), 'paint', 'hull', detail=1, share='lampb%d' % (s > 0)); v.add(tube([(s * .455, 1.0, 2.61), (s * .39, .86, 2.55), (s * .38, .80, 2.5)], .014, 5), 'metal', 'hull', detail=1, share='lampt' if s > 0 else 'lampt2')
    # ── 각진 흙받이와 발판 ──
    P = [(2.92, .86), (2.74, 1.075), (1.90, 1.095), (1.40, .625)]; fender(v, P, .44, 1.09, lip=.06); v.sym(orient(plate([(.45, .80, 2.66), (.45, 1.08, 2.70), (.45, 1.09, 1.92), (.45, .66, 1.45), (.45, .72, 2.3)], .012)), 'paint', 'hull', share='fskirt', uvk=.7)
    v.sym(boxb(.74, 1.07, .585, .625, .10, 1.42, .006), 'woodp', 'hull', share='step', planks=3, plank0=.74, axisp='x', grain='z', uvk=.9); v.sym(orient(plate([(.735, .62, 1.40), (.735, .62, .10), (.735, .94, .10), (.735, .94, 1.40)], .014)), 'paint', 'hull', share='apron', uvk=.7)
    for z in (.28, 1.15): v.sym(boxb(.42, 1.02, .545, .585, z - .025, z + .025), 'metal', 'hull', share='stepb', detail=1, uvk=.4)
    # ── 운전실(나무 뼈대에 널빤지) ──
    z0, z1, W = .12, 1.30, .765
    v.add(boxb(-W + .02, W - .02, .90, .94, z0, z1 + .02), 'woodp', 'hull', uvk=.4, planks=6, axisp='x', grain='z')
    v.add(orient(prism([(-W, .92), (W, .92), (W, 2.08), (-W, 2.08)], z1 - .03, z1 + .012, 'z', bev=.006, holes=[[(.045, 1.66), (.69, 1.66), (.69, 2.02), (.045, 2.02)], [(-.69, 1.66), (-.045, 1.66), (-.045, 2.02), (-.69, 2.02)]])), 'paint', 'hull', tint=.5, nocull=1)
    for s in (1, -1): a, b = sorted((s * .045, s * .69)); v.add(pane([(a, 1.66, z1 - .01), (b, 1.66, z1 - .01), (b, 2.02, z1 - .01), (a, 2.02, z1 - .01)]), 'clear', 'hull', share='wind', uvk=.05, smooth=1); v.add(tube([(s * .36, 1.67, z1 + .02), (s * .30, 1.94, z1 + .025)], .006, 4), 'black', 'hull', detail=2, share='wiper' if s > 0 else 'wiper2')
    v.add(orient(prism([(-W, .92), (W, .92), (W, 2.08), (-W, 2.08)], z0 - .02, z0 + .02, 'z', bev=.006, holes=[[(-.36, 1.62), (.36, 1.62), (.36, 1.92), (-.36, 1.92)]])), 'woodp', 'hull', planks=11, axisp='x', plank0=-W, grain='y', tint=.42, nocull=1)
    for x in (-.18, 0, .18): v.add(cyl(.008, .32, 5, at=(x, 1.77, z0)), 'metal', 'hull', detail=1, share='bar', uvk=.6)
    for s in (1, -1): v.add(boxb(*sorted((s * (W - .045), s * W)), .92, 2.08, z0, z0 + .10, .006), 'woodp', 'hull', share='postB', grain='y', uvk=.8); v.add(boxb(*sorted((s * (W - .045), s * W)), .92, 2.08, z1 - .09, z1, .006), 'woodp', 'hull', share='postA', grain='y', uvk=.8); v.add(boxb(*sorted((s * (W - .045), s * W)), 2.02, 2.08, z0, z1, .006), 'woodp', 'hull', share='postT', grain='z', uvk=.7)
    rf = [[(x, 2.085 + .035 * (1 - (x / .80) ** 2) * e + dy, z) for x, dy in ((-.80, -.03), (-.80, .012), (-.5, .018), (0, .02), (.5, .018), (.80, .012), (.80, -.03))] for z, e in ((.05, .3), (.12, 1), (.7, 1.15), (1.28, 1), (1.36, .6))]; v.add(orient(loft(rf)), 'canvas', 'hull', tint=.25, color=(62, 62, 46), uvk=.85, smooth=50)
    v.add(orient(plate([(-.78, 2.10, 1.33), (.78, 2.10, 1.33), (.78, 2.055, 1.56), (-.78, 2.055, 1.56)], .014)), 'paint', 'hull', uvk=.8)          # 햇빛 가리개
    for s in (1, -1): v.add(orient(plate([(s * .775, 2.10, 1.33), (s * .775, 2.055, 1.56), (s * .775, 1.98, 1.32)], .01)), 'paint', 'hull', share='visor' if s > 0 else 'visor2', detail=1)
    dp = orient(prism([(.235, .95), (1.205, .95), (1.205, 2.02), (.235, 2.02)], W - .012, W + .022, 'x', bev=.007, holes=[[(.34, 1.56), (1.10, 1.56), (1.10, 1.95), (.34, 1.95)]]))
    v.add(dp, 'woodp', 'door_l', planks=8, axisp='z', plank0=.235, grain='y', tint=.58, uvk=1.1, nocull=1); v.add(dp.mx(), 'woodp', 'door_r', planks=8, axisp='z', plank0=.235, grain='y', tint=.58, uvk=1.1, nocull=1)
    for s, d in ((1, 'door_l'), (-1, 'door_r')):
        v.add(box(.02, .025, .14, (s * (W + .04), 1.42, .36), .006), 'metal', d, share='dh', detail=1)
        for y in (1.05, 1.42, 1.96): v.add(cyl(.014, .10, 6, at=(s * (W + .028), y, 1.205)), 'metal', d, share='dhinge', detail=2)
        v.add(boxb(*sorted((s * (W + .02), s * (W + .032))), 1.505, 1.535, .235, 1.205, .003), 'woodp', d, share='dtrim', detail=1, grain='z')
    seat_bench(v, -.70, .70, 1.37, .52, .48, .52); v.add(boxb(-.70, .70, .94, 1.24, .30, .74), 'paint', 'hull', uvk=.3); steering(v, (.37, 1.60, .98), .215, 58, col=.75); v.add(boxb(-.72, .72, 1.44, 1.62, 1.14, 1.27, .02), 'black', 'hull', uvk=.5)
    v.add(tube([(.05, .95, .95), (.07, 1.3, .90)], .010, 5), 'black', 'hull', detail=1, uvk=.6); v.add(tube([(.82, 1.62, 1.28), (.98, 1.68, 1.34)], .007, 4), 'metal', 'hull', detail=2); v.add(cyl(.075, .015, 10, 'z', at=(1.0, 1.70, 1.34), bev=.004), 'black', 'hull', detail=1)
    # ── 짐칸 ──
    X, Y = 1.06, 1.20; cargo_bed(v, X, Y, -3.03, -.02, .60, 4, 5, rx=.42, ry=.84)
    for s in (1, -1): v.add(boxb(*sorted((s * .62, s * 1.0)), .72, 1.02, -1.02 + .1, -.32, .012), 'paint', 'hull', share='ubox', uvk=.6, tint=.4)
    wh = wheel(R, .185, .262, 26, 'ndt', 6, dish=.035, off=.012, holes=6, hubr=.075, hubl=.05, uvk=1.7)
    wr = wheel(R, .185, .262, 26, 'ndt', 6, dish=-.055, off=.03, holes=6, hubr=.085, hubl=.13, uvk=1.0)
    put(v, 'spare', [(m.rot('z', 90), a, max(b, 1), {k: x for k, x in c.items() if k in ('tread', 'R', 'w', 'rim', 'holes', 'uvk')} | dict(uvk=.4)) for m, a, b, c in wh[:3]], (0, .80, -2.55))
    for s, d in ((1, 'l'), (-1, 'r')):
        add_wheel(v, f'wheel_{d}1', (s * .775, R, FZ), wh, 'wf', mirror=s < 0, radius=R, steer=1); n = f'wheel_{d}2'; add_wheel(v, n, (s * .945, R, RZ), wr, 'wr', mirror=s < 0, radius=R, spin=17)
        for i, p in enumerate(wh[:1] + wh[2:3]): q = p[0].rot('x', 40); q = q.mx() if s > 0 else q; v.add(q.at((s * .715, R, RZ)), p[1], n, share=f'wi{i}', uvk=.45, ref=p[0], detail=0, **{k: x for k, x in p[3].items() if k != 'uvk'})
        v.add(box(.16, .02, .30, (s * .47, .40, FZ)), 'metal', 'hull', detail=2, share='ubolt')
    # ── 짐 ──
    zc = (-3.03 - .02) / 2
    if fuel:
        dr = drum(.292, .88, 16); k = 0
        for i in range(5):
            for j in range(3):
                x, z = (j - 1) * .635, -.36 - i * .60; nd = {4: 'drum_a', 9: 'drum_b', 11: 'drum_c'}.get(k, 'cargo'); k += 1
                if nd not in v.nodes: v.node(nd, (x, Y + .44, z) if nd != 'cargo' else (0, Y, zc), 'hull')
                put(v, 'drum%d' % (k % 3), dr, (x + .012 * math.sin(k * 5), Y, z + .014 * math.cos(k * 3)), nd, ry=k * 47, uvk=.9)
        for i, (x, z) in enumerate(((-.31, -.66), (.33, -.70))): put(v, 'drum%d' % i, dr, (x - .44, Y + .88 + .29, z), 'cargo', rz=-90, uvk=.9)
        for z in (-.62, -1.9): v.add(tube(smooth_path([(-1.10, Y + .58, z), (-1.0, Y + .90, z + .02), (-.4, Y + (1.50 if z > -1 else .93), z), (.4, Y + (1.50 if z > -1 else .93), z), (1.0, Y + .90, z), (1.10, Y + .58, z)], 3), .012, 5, caps=False), 'rope', 'cargo', detail=1, twist=1)
        v.zone('fuel', (-1.05, Y, -3.0), (1.05, Y + 1.0, -.05), 1)
    else:
        v.node('cargo', (0, Y, zc), 'hull'); bench(v, X, Y, -2.95, -.95); v.node('cargo_a', (-.4, Y, -.42), 'hull')
        for x, y, z, r, nd in ((-.50, 0, -.32, 2, 'cargo_a'), (-.52, .36, -.33, -4, 'cargo_a'), (.48, 0, -.33, -3, 'cargo'), (.46, .36, -.35, 5, 'cargo'), (.10, 0, -.74, 90, 'cargo')): put(v, 'crate', crate(.88, .34, .40), (x, Y + y, z), nd, ry=r)
        put(v, 'tarp', tarp_roll(1.7, .15, 10, 8, 2, 3), (0, Y + .72 + .13, -.32), 'cargo', ry=90, share=False); put(v, 'sackA', sack(.62, .22, .38, 3), (-.1, Y, -1.15), 'cargo', ry=20); put(v, 'jerry', jerrycan(), (-.72, Y, -.78), 'cargo', ry=80)
        v.zone('cargo', (-1.1, 1.15, -3.05), (1.1, 1.85, -.02), 1)
    put(v, 'shov', [(m.rot('z', 90), a, b) for m, a, b in shovel(1.05)], (1.125, 1.62, -1.1), 'side_l'); put(v, 'lampT', taillight(.04), (.62, 1.06, -3.06), 'hull', ry=180); v.add(boxb(-.22, .22, .98, 1.10, -3.075, -3.06), 'paint', 'hull', detail=1)
    for s in (1, -1): v.add(boxb(*sorted((s * .62, s * 1.04)), .52, 1.03, -2.33, -2.315), 'rubber', 'hull', share='flap', detail=1, uvk=.4)
    # ── 글자 ──
    for s in (1, -1): v.decals.append(dict(text='3-107' if fuel else '3-214', at=(s * W, 1.30, .74), n=(s, 0, 0), h=.13, color=(222, 220, 208), wear=.35, node='door_l' if s > 0 else 'door_r'))
    v.decals.append(dict(text='3-107' if fuel else '3-214', at=(0, 1.52, -3.06), n=(0, 0, -1), h=.17, color=(222, 220, 208), wear=.4, node='tailgate'))
    # ── 게임용 정보 ──
    v.zone('engine', (-.5, .75, 1.35), (.5, 1.62, 2.65), 1); v.zone('crew', (-.78, .95, .10), (.78, 2.12, 1.34), 1); v.zone('track', (-1.1, 0, 1.75), (1.1, .93, 2.72), 1); v.zone('track', (-1.1, 0, -2.05), (1.1, .93, -1.1), 1); v.zone('side', (-1.12, .55, -3.05), (1.12, 1.2, 1.3), 1)
    v.seat('driver', (.37, .95, .50), 0, 'drive'); v.seat('passenger', (-.38, .92, .48), 0, 'sit_truck')
    if not fuel:
        for i in range(3):
            for s in (1, -1): v.seat('bench%d' % (i * 2 + (s < 0)), (s * .82, Y - .02, -1.25 - i * .62), -90 * s, 'sit_truck')
    v.socket('exhaust_l', (-1.0, .56, -1.12), 'hull', (-1, 0, -.2)); v.socket('smoke', (0, 1.6, 1.9), 'hull', (0, 1, 0)); v.socket('lamp_l', (.455, 1.12, 2.70), 'hull'); v.socket('lamp_r', (-.455, 1.12, 2.70), 'hull'); return v
