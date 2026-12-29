# 미카3형 증기 기관차(2-8-2)와 탄수차. 앞 연결기에서 뒤 연결기까지 21.9, 폭 3.1, 높이 4.48, 동륜 지름 1.37 (m). y=0 은 레일 윗면
# box_car: 30톤 나무 유개차, flat_car: 30톤 무개 평판차
from vkit import *
from vparts import *
from vtruck import pane
from vrail import *

LC = (62, 62, 61)
PAINT = dict(base=dict(loco=(LC, .56, .15), paint=(LC, .56, .15), cast=((44, 44, 45), .62, .1), rod=((112, 108, 102), .42, .8), metal=((74, 66, 60), .52, .7), spring=((58, 52, 48), .6, .4), beam=((112, 40, 32), .66, 0), roof=((42, 42, 43), .72, 0), car=((104, 60, 44), .80, 0), carm=((92, 54, 41), .74, 0), woodp=((104, 60, 44), .84, 0), deck=((126, 108, 82), .88, 0)), fadecol=(118, 112, 106), wear=.8, rust=.9, dusty=1.9, dust=.9, mud=.35, muddy=.8, streak=.35, dustcol=(150, 136, 116))
def build(id):
    if id == 'box_car': return box_car()
    if id == 'flat_car': return flat_car()
    return loco()

ZP, ZD, ZT = 8.75, (6.45, 4.90, 3.35, 1.80), -.62; RP, RD, RT, RW = .43, .685, .535, .43; BY = 2.82; CR = .355
def loco():
    v = Vehicle('mika_loco', kind='rail', name='미카3형 증기 기관차', mass=150000, burnt=1, loose=[['bell'], ['hood_lamp']], dent=.05, opt=dict(tex=1536, orm=768, e0=.004, e1=.026, e2=.09, r2=.05)); v.tex = 2048
    P = dict(PAINT); P['bump'] = 2.0; P['soot'] = [((0, 4.45, 8.75), .9, .8), ((0, 3.9, 9.3), .8, .5)]; P['oil'] = [((1.1, .8, 4.2), 2.4, .5), ((-1.1, .8, 4.2), 2.4, .5)]; v.paint = P
    v.node('hull', (0, 1.5, 0)); v.node('bell', (0, 3.9, 5.7), 'hull'); v.node('hood_lamp', (0, 4.0, 9.55), 'hull')
    # ── 틀 ──
    v.sym(prism([(-1.75, .78), (-1.75, 1.30), (1.0, 1.32), (9.95, 1.32), (9.95, .92), (7.6, .60), (1.4, .60), (.6, .78)], .50, .58, 'x', bev=.01), 'loco', 'hull', uvk=.45); [v.add(boxb(-.52, .52, .72, 1.20, z - .06, z + .06), 'loco', 'hull', share='fx', uvk=.3, detail=1) for z in (-1.5, 1.0, 2.6, 4.1, 5.7, 7.4, 9.8)]
    # ── 보일러: 연실 → 통 → 화실 ──
    v.add(lathe([(.90, 9.60), (.945, 9.57), (.945, 7.62), (.925, 7.60), (.925, 7.58), (.955, 5.4), (.985, 3.2), (1.0, 2.30), (1.0, -.40)][::-1], 30, 'z', at=(0, BY, 0), sharp=40), 'loco', 'hull', uvk=.95, tint=.5)
    for z in (7.60, 6.75, 5.9, 5.05, 4.2, 3.35, 2.45, 1.2, .1): r = float(np.interp(z, (2.3, 3.2, 5.4, 7.6), (1.0, .985, .955, .925))) + .002; v.add(strap(r, .07, .012, 30, 'z', (0, BY, z)), 'loco', 'hull', detail=1, share='band', uvk=.5, wear=1.3)
    v.sym(orient(prism([(-.40, 1.42), (2.35, 1.42), (2.35, BY + .1), (-.40, BY + .1)], .86, .995, 'x', bev=.03)), 'loco', 'hull', share='firebox', uvk=.8, tint=.45); v.add(boxb(-.88, .88, 1.10, 1.50, -.35, 2.3, .05), 'metal', 'hull', uvk=.4); v.stamps.append(([(s * .997, y, z) for s in (1, -1) for y in np.arange(1.55, 2.75, .20) for z in np.arange(-.25, 2.3, .23)], .016, .008))
    for z in (.2, 1.0, 1.8): v.sym(cyl(.045, .05, 8, 'x', at=(1.01, 2.62, z), bev=.01), 'metal', 'hull', share='wash', detail=1)
    v.stamps.append(([(.947 * math.sin(a), BY + .947 * math.cos(a), z) for z in (9.50, 7.70) for a in np.arange(40) * TAU / 40], .016, .009)); v.stamps.append(([(.86 * math.sin(a), BY + .86 * math.cos(a), 9.605) for a in np.arange(30) * TAU / 30], .018, .010))
    # 연실 문
    v.add(lathe([(.90, 9.60), (.80, 9.615), (.735, 9.62), (.735, 9.655), (.715, 9.68), (.50, 9.755), (.25, 9.79), (0, 9.80)], 30, 'z', at=(0, BY, 0), sharp=40), 'loco', 'hull', tint=.55, uvk=1.0)
    for y in (.30, -.30): v.add(boxb(-.80, .20, BY + y - .035, BY + y + .035, 9.66, 9.72).fn(lambda x, yy, z: (x, yy, z + .055 * (1 - (x / .75) ** 2) - (.02 if x < -.7 else 0))), 'loco', 'hull', share='sbh', detail=1, uvk=.8)
    for a in np.arange(12) * TAU / 12 + .26: v.add(box(.05, .12, .05, (0, .745, 9.655), .008).rot('z', 0).fn(lambda x, y, z: (x * math.cos(a) + y * math.sin(a), BY + y * math.cos(a) - x * math.sin(a), z)), 'metal', 'hull', share='dog', detail=1, uvk=.8)
    v.add(cyl(.20, .02, 16, 'z', at=(0, BY, 9.81), bev=.005), 'plate', 'hull', uvk=1.2) if 0 else v.add(prism(rounded_rect(.62, .20, .03, 2, (0, BY)), 9.80, 9.82, 'z', bev=.006), 'loco', 'hull', uvk=1.4, tint=.4)
    v.add(tube([(-.62, BY + .52, 9.66), (-.45, BY + .66, 9.74), (.45, BY + .66, 9.74), (.62, BY + .52, 9.66)], .014, 5), 'loco', 'hull', detail=1)
    # 굴뚝, 모래통, 증기돔, 안전밸브, 기적, 발전기
    def on_boiler(prof, z, mat='loco', n=22, sx=1, sz=1, **k): return v.add(lathe(prof, n, sharp=48).scale(sx, 1, sz).at((0, 0, z)), mat, 'hull', **k)
    fl = lambda r0, y, z, n=22: orient(loft([[(r * math.cos(a), max(yb(r * math.cos(a)), 0) + dy, z + r * math.sin(a)) for a in np.arange(n) * TAU / n] for r, dy in ((r0 * 1.42, -.01), (r0 * 1.22, .035), (r0 * 1.05, .10), (r0, y))], cap0=False, cap1=False)); yb = lambda x: BY + math.sqrt(max(.01, .94 ** 2 - x * x))
    v.add(fl(.27, .25, ZP), 'loco', 'hull', smooth=60, uvk=.9); on_boiler([(.275, BY + 1.12), (.262, BY + 1.34), (.272, BY + 1.50), (.315, BY + 1.56), (.32, BY + 1.62), (.30, BY + 1.645), (.245, BY + 1.64), (.235, BY + 1.30), (0, BY + 1.25)], ZP, tint=.4)
    v.add(fl(.40, .22, 6.55), 'loco', 'hull', smooth=60, uvk=.8); on_boiler([(.40, BY + 1.08), (.40, BY + 1.18), (.365, BY + 1.30), (.27, BY + 1.38), (.12, BY + 1.415), (0, BY + 1.42)], 6.55, tint=.5, sz=1.15); put(v, 'hc', handle(.18, .05, mat='loco'), (0, BY + 1.42, 6.55))
    v.add(fl(.42, .22, 4.55), 'loco', 'hull', smooth=60, uvk=.8); on_boiler([(.42, BY + 1.08), (.42, BY + 1.15), (.385, BY + 1.27), (.28, BY + 1.345), (.12, BY + 1.375), (0, BY + 1.38)], 4.55, tint=.45, sz=1.1)
    for x in (-.12, .12): v.add(lathe([(.06, 0), (.06, .10), (.045, .13), (.045, .24), (.06, .25), (.03, .30), (0, .30)], 10, at=(x, BY + .95, 2.75), sharp=50), 'metal', 'hull', share='sv', detail=1)
    v.add(lathe([(.035, 0), (.035, .12), (.05, .13), (.05, .30), (0, .33)], 10, at=(.34, BY + .92, 2.05), sharp=50), 'brass', 'hull', detail=1); v.add(cyl(.16, .34, 12, 'z', at=(-.32, BY + 1.02, 1.55), bev=.03), 'loco', 'hull', detail=1); v.add(cyl(.12, .30, 10, 'z', at=(-.32, BY + 1.02, 1.24), bev=.02), 'loco', 'hull', detail=1)
    # 종(앞쪽 돔 사이)과 전조등
    v.add(tube([(-.20, BY + .93, 5.62), (-.20, BY + 1.30, 5.62), (0, BY + 1.38, 5.62), (.20, BY + 1.30, 5.62), (.20, BY + .93, 5.62)], .022, 6), 'loco', 'bell', detail=0); v.add(lathe([(0, .20), (.06, .19), (.10, .10), (.12, .0), (.16, -.05), (.14, -.06), (0, -.02)][::-1], 14, at=(0, BY + 1.13, 5.62)), 'brass', 'bell')
    put(v, 'hl', [(lathe([(0, -.30), (.16, -.28), (.235, -.12), (.25, .0), (.265, .02), (.265, .075), (.245, .08)], 20, 'z', sharp=50), 'loco', 0), (lathe([(.245, .07), (.12, .10), (0, .11)], 20, 'z', sharp=80), 'lamp', 0)], (0, BY + 1.18, 9.42), 'hood_lamp'); v.add(boxb(-.17, .17, BY + .84, BY + .97, 9.15, 9.50, .02), 'loco', 'hood_lamp', detail=1); v.add(boxb(-.30, .30, BY + .92, BY + .945, 9.0, 9.62, .006), 'loco', 'hull', detail=1)
    # ── 앞 끝: 발판, 완충보, 배장기, 계단 ──
    v.add(boxb(-1.38, 1.38, 1.36, 1.40, 9.15, 10.30, .008), 'loco', 'hull', uvk=.7, meshgrid=.07, tint=.4); v.add(boxb(-1.38, 1.38, .92, 1.40, 10.28, 10.38, .016), 'beam', 'hull', uvk=.9, tint=.4, wear=1.2); v.stamps.append(([(s * x, y, 10.38) for s in (1, -1) for x in (.35, .75, 1.10, 1.30) for y in (1.0, 1.32)], .022, .012)); coupler(v, 10.93, 1, .89)
    for i in range(13): x = lerp(-1.22, 1.22, i / 12); v.add(orient(prism([(10.30, .92), (10.36, .92), (10.86 - .22 * abs(x), .20), (10.78 - .22 * abs(x), .18)], x - .022, x + .022, 'x')), 'loco', 'hull', share='pil', detail=0 if i % 2 == 0 else 1, uvk=.6)
    v.add(orient(loft([[(-1.27, .15, 10.55), (-1.27, .23, 10.57), (-1.27, .23, 10.63), (-1.27, .15, 10.63)], [(0, .15, 10.80), (0, .23, 10.80), (0, .23, 10.88), (0, .15, 10.88)], [(1.27, .15, 10.55), (1.27, .23, 10.57), (1.27, .23, 10.63), (1.27, .15, 10.63)]])), 'loco', 'hull', uvk=.6)
    for s in (1, -1):
        for y in (.42, .72, 1.04): v.add(boxb(*sorted((s * 1.16, s * 1.42)), y - .015, y + .015, 9.86, 10.08), 'loco', 'hull', share='fst', detail=1, uvk=.7)
        v.add(boxb(*sorted((s * 1.40, s * 1.42)), .40, 1.38, 9.84, 9.88), 'loco', 'hull', share='fst2', detail=1); v.add(boxb(*sorted((s * 1.40, s * 1.42)), .40, 1.38, 10.06, 10.10), 'loco', 'hull', share='fst2', detail=1)
        v.add(tube([(s * 1.30, 1.40, 10.25), (s * 1.30, 2.15, 10.25), (s * 1.30, 2.22, 10.12), (s * 1.30, 2.05, 9.3), (s * 1.42, 2.04, 9.0)], .016, 5), 'loco', 'hull', detail=1, share='frl'); put(v, 'mk', [(lathe([(0, -.08), (.07, -.07), (.075, .02), (.06, .03)], 10, 'z'), 'loco', 1), (lathe([(.06, .025), (0, .045)], 10, 'z'), 'lampred', 1)], (s * 1.18, 1.52, 10.28))
        # 연실 받침 → 발판 계단
        v.add(orient(plate([(s * .95, 2.04, 8.05), (s * 1.48, 2.04, 8.05), (s * 1.40, 1.40, 9.18), (s * .95, 1.40, 9.18)], .03)), 'loco', 'hull', share='ramp%d' % s, uvk=.7, meshgrid=.07, axes=(0, 2)); [v.add(boxb(*sorted((s * .97, s * 1.44)), y, y + .02, z - .12, z + .10), 'loco', 'hull', share='rst', detail=1, uvk=.6) for y, z in ((1.60, 8.88), (1.82, 8.50))]
    v.add(boxb(-.62, .62, 1.30, 2.05, 8.25, 9.25, .06), 'loco', 'hull', uvk=.5)            # 연실 받침
    # ── 옆 발판(러닝보드)과 난간, 공기통 ──
    v.sym(boxb(.93, 1.50, 2.02, 2.055, -.35, 8.08, .008), 'loco', 'hull', share='run', uvk=.7, meshgrid=.07, tint=.55); v.sym(boxb(1.47, 1.50, 1.93, 2.055, -.35, 8.08), 'loco', 'hull', share='runl', uvk=.6)
    for z in (.4, 2.2, 4.0, 5.8, 7.5): v.sym(orient(prism([(.92, 2.02), (1.42, 2.02), (.92, 1.72)], z - .015, z + .015, 'z')), 'loco', 'hull', share='rbk', detail=1, uvk=.6)
    for s in (1, -1): zs = (.0, 1.7, 3.4, 5.1, 6.9, 8.9); rail_line(v, [(s * 1.10, 3.27, -.3), (s * 1.06, 3.27, 7.2), (s * 1.05, 3.27, 9.2), (s * .90, 3.35, 9.62), (s * .45, 3.72, 9.70), (0, 3.80, 9.70)], [((s * 1.07, 3.27, z), (s * .86, 3.22, z)) for z in zs], .016, key='hr%d' % s)
    for z in (4.95, 2.5): v.sym(lathe([(0, -1.05), (.15, -1.03), (.205, -.95), (.205, .95), (.15, 1.03), (0, 1.05)], 14, 'z', at=(1.22, 1.78, z)), 'loco', 'hull', share='air', uvk=.7, tint=.5); [v.sym(strap(.206, .05, .012, 14, 'z', (1.22, 1.78, z + d)), 'loco', 'hull', share='airs', detail=2) for d in (-.6, .6)]
    # 공기 압축기(왼쪽), 급수 펌프(오른쪽)와 배관
    for s, z in ((1, 7.0), (-1, 7.05)):
        for y, r, h in ((2.86, .17, .44), (2.30, .19, .46)): v.add(lathe([(0, -h / 2), (r * .9, -h / 2), (r, -h / 2 + .03), (r, h / 2 - .03), (r * .9, h / 2), (0, h / 2 + .02)], 14, at=(s * 1.22, y, z), sharp=50), 'loco', 'hull', share='pmp%d' % (y > 2.5), uvk=.8, ribs=(1, .055, .03, .010))
        v.add(cyl(.07, .20, 10, at=(s * 1.22, 2.58, z)), 'metal', 'hull', detail=1, share='pmpr'); v.add(boxb(*sorted((s * .90, s * 1.10)), 2.2, 2.95, z - .10, z + .10), 'loco', 'hull', detail=1, share='pmpb', uvk=.4)
        v.add(tube(smooth_path([(s * 1.22, 3.08, z), (s * 1.15, 3.25, z - .25), (s * 1.02, 3.05, z - .8), (s * .99, 3.02, 3.0), (s * 1.02, 3.0, -.3)], 3), .024, 5), 'metal', 'hull', detail=1, share='pipeA%d' % s); v.add(tube([(s * 1.04, 2.50, -.35), (s * 1.02, 2.52, 5.6), (s * .97, 2.62, 6.1), (s * .92, 2.80, 6.25)], .038, 6), 'metal', 'hull', detail=1, share='pipeB%d' % s); v.add(lathe([(.07, 0), (.075, .08), (.045, .12), (0, .13)], 9, 'x', at=(s * .92, 2.80, 6.25)) if s > 0 else lathe([(.07, 0), (.075, .08), (.045, .12), (0, .13)], 9, 'x').mx().at((s * .92, 2.80, 6.25)), 'brass', 'hull', detail=1)
        for zz, dz in ((6.2, .55), (6.55, -.55), (6.9, -.3)): v.add(tube(smooth_path([(s * .36, BY + 1.02, zz), (s * .80, BY + .62, zz), (s * 1.0, BY + .05, zz + dz * .3), (s * 1.02, 2.0, zz + dz * .7), (s * .80, .95, zz + dz * 1.4)], 3), .015, 4), 'metal', 'hull', detail=2, share='snd%d' % s)
        # 증기관(연실 → 실린더)
        v.add(tube(smooth_path([(s * .82, 3.10, 8.70), (s * 1.10, 2.75, 8.70), (s * 1.20, 2.10, 8.72), (s * 1.14, 1.60, 8.74)], 4), .125, 10), 'loco', 'hull', share='stm%d' % s, uvk=.6)
        # 실린더와 밸브실
        Xc = s * 1.13; F = lambda m: m if s > 0 else m.mx()
        v.add(lathe([(0, -.60), (.16, -.60), (.18, -.56), (.33, -.56), (.36, -.52), (.36, -.47), (.335, -.46), (.335, .46), (.36, .47), (.36, .52), (.33, .56), (.20, .57), (.14, .60), (0, .61)], 20, 'z', at=(Xc, RD + .05, ZP - .05), sharp=45), 'loco', 'hull', share='cyl', tint=.45, uvk=.9); v.stamps.append(([(Xc + .30 * math.cos(a), RD + .05 + .30 * math.sin(a), ZP - .05 + .565) for a in np.arange(12) * TAU / 12], .020, .012))
        v.add(lathe([(0, -.74), (.12, -.74), (.20, -.68), (.225, -.62), (.225, .62), (.20, .68), (.12, .72), (0, .72)], 16, 'z', at=(Xc - s * .04, 1.38, ZP - .05), sharp=45), 'loco', 'hull', share='val', uvk=.8); v.add(boxb(*sorted((s * .58, s * 1.20)), .60, 1.42, ZP - .50, ZP + .40, .05), 'loco', 'hull', share='cylb', uvk=.45); v.add(boxb(*sorted((s * 1.02, s * 1.30)), .92, 1.30, ZP - .42, ZP + .34, .05), 'loco', 'hull', share='cylc', detail=1, uvk=.5)
        for zz in (ZP - .45, ZP + .35): v.add(tube([(Xc, .40, zz), (Xc + s * .02, .28, zz), (Xc + s * .02, .25, zz + .25)], .018, 5), 'metal', 'hull', detail=2, share='cock%d' % s)
        # 미끄럼대(크로스헤드 가이드)
        for y in (.60, .885): v.add(boxb(*sorted((s * 1.07, s * 1.19)), y - .022, y + .022, 6.62, 8.14, .006), 'rod', 'hull', share='guide', uvk=.6)
        v.add(boxb(*sorted((s * .55, s * 1.22)), .56, 1.30, 6.56, 6.63, .01), 'loco', 'hull', share='gyoke', uvk=.5)
        # 왈샤트 밸브 장치(고정 부분)
        v.add(orient(prism([(5.18, 1.02), (5.28, 1.0), (5.33, 1.38), (5.28, 1.74), (5.18, 1.72), (5.235, 1.38)], *sorted((s * 1.17, s * 1.22)), 'x', bev=.005)), 'rod', 'hull', share='exl', detail=1); v.add(orient(prism([(4.9, 1.95), (5.9, 1.95), (5.45, 1.55), (5.35, 1.25), (5.15, 1.25), (5.10, 1.55)], *sorted((s * 1.09, s * 1.14)), 'x')), 'loco', 'hull', share='exb', detail=1, uvk=.6)
        for m, a, b, c in rod([(5.30, 1.48), (7.55, 1.42)], .05, 1.20, .035, .05): v.add(F(m), a, 'hull', detail=1, share='rr' + c['nm'], uvk=.7)
        for m, a, b, c in rod([(7.62, 1.50), (7.55, 1.0), (7.42, .62)], .045, 1.24, .03, .045): v.add(F(m), a, 'hull', detail=1, share='cl' + c['nm'], uvk=.7)
        v.add(cyl(.022, .55, 6, 'z', at=(Xc - s * .04, 1.40, 7.78)), 'rod', 'hull', detail=1, share='vst')
    gear_motion(v)
    # ── 바퀴 ──
    AL, AR = -65, 25; dw = rail_wheel(RD, 14, .135, .12, crank=CR, n=30); axle(v, 'axle_p', ZP, RP, rail_wheel(RP, 0, n=20), 'pw'); [axle(v, 'axle_d%d' % (i + 1), z, RD, dw, 'dw', AL, AR) for i, z in enumerate(ZD)]; axle(v, 'axle_t', ZT, RT, rail_wheel(RT, 12, hub=.10, n=24), 'tw')
    v.sym(orient(prism([(-1.30, .70), (-.62 - .2, .62), (-.62 + .2, .62), (.25, .92), (.25, 1.04), (-.62 + .2, .92), (-.62 - .2, .92), (-1.30, .98)], .90, .98, 'x', bev=.01)), 'loco', 'hull', share='trk', uvk=.6); v.sym(boxb(.88, 1.04, RT - .13, RT + .14, ZT - .13, ZT + .13, .02), 'loco', 'hull', share='trkb', detail=1)
    for z0, z1 in zip((7.10,) + ZD, ZD + (1.0,)): z = (z0 + z1) / 2; v.sym(boxb(.70, .80, .42, 1.0, z - .035, z + .035, .015), 'metal', 'hull', share='brkh', detail=2, uvk=.5)
    cab(v); tender(v)
    # ── 글자 ──
    W = (206, 200, 178); v.decals.append(dict(text='미카3 129', at=(0, BY, 9.82), n=(0, 0, 1), h=.13, color=W, wear=.12, node='hull', depth=.05))
    for s in (1, -1): v.decals.append(dict(text='미카3 129', at=(s * 1.52, 2.30, -1.33), n=(s, 0, 0), h=.21, color=W, wear=.18, node='hull', depth=.06)); v.decals.append(dict(text='129', at=(s * 1.46, 2.15, -7.4), n=(s, 0, 0), h=.34, color=W, wear=.35, node='hull', depth=.06))
    v.decals.append(dict(text='129', at=(-.7, 1.16, 10.385), n=(0, 0, 1), h=.17, color=W, wear=.3, node='hull', depth=.06, mats=['beam']))
    # ── 게임용 ──
    v.zone('front', (-1.4, .2, 9.0), (1.4, 3.8, 10.9), 12); v.zone('engine', (-1.05, 1.4, -.4), (1.05, 3.85, 9.0), 14); v.zone('track', (-1.35, 0, -1.2), (1.35, 1.35, 9.4), 20); v.zone('crew', (-1.5, 1.7, -2.5), (1.5, 4.0, -.35), 4); v.zone('cargo', (-1.45, 1.2, -10.4), (1.45, 3.6, -2.85), 8); v.zone('track', (-1.1, 0, -10.0), (1.1, 1.1, -3.2), 15)
    v.seat('driver', (1.02, 1.95, -1.15), 0, 'drive'); v.seat('fireman', (-.35, 1.78, -1.75), 0, 'idle_guard'); v.seat('guard', (-.9, 1.95, -1.15), 0, 'sit_truck'); v.seat('tender_l', (.75, 3.06, -9.4), 180, 'sit_truck'); v.seat('tender_r', (-.75, 3.06, -8.2), 180, 'sit_truck')
    v.socket('chimney', (0, BY + 1.68, ZP), 'hull', (0, 1, 0)); v.socket('smoke', (0, BY + 1.68, ZP), 'hull', (0, 1, 0)); v.socket('whistle', (.34, BY + 1.26, 2.05), 'hull', (0, 1, 0)); v.socket('steam_l', (1.25, .28, 8.3), 'hull', (1, 0, .2)); v.socket('steam_r', (-1.25, .28, 8.3), 'hull', (-1, 0, .2)); v.socket('lamp', (0, BY + 1.18, 9.55), 'hood_lamp'); v.socket('cab', (0, 1.78, -1.5), 'hull'); v.socket('couple_front', (0, .89, 10.95), 'hull'); v.socket('couple_rear', (0, .89, -10.95), 'hull', (0, 0, -1)); return v

def gear_motion(v):
    """움직이는 봉들: 동륜을 잇는 봉, 주연봉과 크로스헤드, 편심봉. vehicles.js 가 바퀴 각도에 맞춰 움직인다"""
    AL, AR = -65, 25; yc = RD + .05
    for s, d, A in ((1, 'l', AL), (-1, 'r', AR)):
        a = rad(A); cy, cz = CR * math.cos(a), CR * math.sin(a); X = s * .955; F = lambda m: m if s > 0 else m.mx(); z3 = ZD[2]
        n = v.node('rod_' + d, (X, RD + cy, z3 + cz), 'root', kind='rod', role='side', crank=[cy, cz], radius=RD)
        for m, mt, dt, c in rod([(z + cz, RD + cy) for z in ZD], .105, .955, .045, .092): v.add(F(m), mt, 'rod_' + d, detail=dt, share='sr' + c['nm'], uvk=c['uvk'])
        L = 3.92; zc = z3 + cz + math.sqrt(L * L - (yc - RD - cy) ** 2); X2 = s * 1.075
        v.node('main_' + d, (X2, RD + cy, z3 + cz), 'root', kind='rod', role='main', crank=[cy, cz], radius=RD, len=L, rise=yc - RD); v.node('cross_' + d, (X2, yc, zc), 'root', kind='rod', role='cross', crank=[cy, cz], radius=RD, len=L, rise=yc - RD)
        for m, mt, dt, c in rod([(z3 + cz, RD + cy), (zc, yc)], .13, 1.075, .05, .10, taper=(.15, .10)): v.add(F(m), mt, 'main_' + d, detail=dt, share='mr' + c['nm'], uvk=c['uvk'])
        v.add(F(boxb(1.055, 1.205, yc - .145, yc + .145, zc - .16, zc + .16, .012)), 'rod', 'cross_' + d, share='xh', uvk=.8); v.add(cyl(.045, 1.0, 9, 'z', at=(s * 1.13, yc, zc + .62)), 'rod', 'cross_' + d, share='prod', uvk=.7)
        # 편심 크랭크와 편심봉
        r2 = .17; a2 = a + rad(-95); ey, ez = r2 * math.cos(a2), r2 * math.sin(a2); L2 = 1.93; y2 = 1.06; ze = z3 + ez + math.sqrt(L2 * L2 - (y2 - RD - ey) ** 2)
        v.node('ecc_' + d, (s * 1.20, RD + ey, z3 + ez), 'root', kind='rod', role='main', crank=[ey, ez], radius=RD, len=L2, rise=y2 - RD)
        for m, mt, dt, c in rod([(z3 + ez, RD + ey), (ze, y2)], .055, 1.195, .03, .05): v.add(F(m), mt, 'ecc_' + d, detail=1, share='er' + c['nm'], uvk=c['uvk'])
        for m, mt, dt, c in rod([(z3 + cz, RD + cy), (z3 + ez, RD + ey)], .10, 1.145, .035, .075): v.add(F(m), mt, 'axle_d3' if 0 else 'ecr_' + d, detail=1, share='ec' + c['nm'], uvk=c['uvk']) if ('ecr_' + d) in v.nodes else (v.node('ecr_' + d, (0, RD, z3), 'root', kind='wheel', radius=RD), v.add(F(m), mt, 'ecr_' + d, detail=1, share='ec' + c['nm'], uvk=c['uvk']))

def cab(v):
    z0, z1, X, yb, ye = -2.45, -.38, 1.50, 1.62, 3.42
    w = [[(-2.02, 2.52), (-1.36, 2.52), (-1.36, 3.18), (-2.02, 3.18)], [(-1.26, 2.52), (-.60, 2.52), (-.60, 3.18), (-1.26, 3.18)]]
    sd = orient(prism([(z1, yb), (z1, ye), (z0 + .25, ye), (z0 + .25, 2.52), (z0, 2.38), (z0, yb)], X - .02, X, 'x', holes=w)); v.add(sd, 'loco', 'hull', tint=.5, nocull=1); v.add(sd.mx(), 'loco', 'hull', tint=.5, nocull=1)
    for zz in w: a = [(z, y) for z, y in zz]; v.sym(tube([(X + .006, y, z) for z, y in a], .014, 4, closed=True), 'loco', 'hull', share='cwf', detail=1, uvk=.7)
    v.sym(pane([(X - .012, 2.52, -1.26), (X - .012, 2.52, -.60), (X - .012, 3.18, -.60), (X - .012, 3.18, -1.26)]), 'clear', 'hull', share='cwp', uvk=.05, smooth=1); v.sym(boxb(X - .02, X + .16, 2.47, 2.52, -2.05, -.58, .01), 'woodp', 'hull', share='arm', detail=1, uvk=.7, color=(92, 70, 48)); v.stamps.append(([(s * X, y, z) for s in (1, -1) for y in (1.70, 3.34) for z in np.arange(-2.2, -.4, .16)] + [(s * X, y, z) for s in (1, -1) for z in (-.44, -2.38) for y in np.arange(1.7, 2.4, .14)], .014, .007))
    # 지붕(둥근 활)과 처마
    arc = lambda e, dy: [(x, ye + .56 * (1 - (abs(x) / 1.62) ** 2.2) + dy, 0) for x in np.linspace(-1.60, 1.60, 13)]
    R0 = arc(0, .0); rf = orient(loft([[(x, y, z) for x, y, _ in R0] + [(x, y - .025, z) for x, y, _ in R0[::-1]] for z in (-3.05, -2.4, -1.4, -.18)])); v.add(rf, 'roof', 'hull', tint=.5, smooth=50, uvk=.9, nocull=1); v.sym(boxb(1.585, 1.615, ye - .05, ye + .01, -3.05, -.18), 'roof', 'hull', share='eave', detail=1)
    v.add(boxb(-.42, .42, ye + .56, ye + .66, -1.85, -1.05, .03), 'roof', 'hull', uvk=.7, detail=1); [v.add(tube([(x, ye + .56 * (1 - (abs(x) / 1.62) ** 2.2) + .008, z) for x in np.linspace(-1.58, 1.58, 9)], .012, 4), 'roof', 'hull', detail=2, share='rfb') for z in (-2.5, -1.0, -.3)]
    # 앞벽(보일러 둘레)과 앞 창
    out = [(-X, yb), (X, yb), (X, ye)] + [(x, ye + .54 * (1 - (abs(x) / 1.62) ** 2.2)) for x in np.linspace(1.35, -1.35, 9)] + [(-X, ye)]; hole = [(1.0 * math.cos(a), BY + 1.0 * math.sin(a)) for a in np.linspace(0, math.pi, 13)] + [(-1.0, yb + .03), (1.0, yb + .03)]
    v.add(orient(prism(out, z1 - .012, z1 + .012, 'z', holes=[hole] + [[(s * 1.10, 2.86), (s * 1.40, 2.80), (s * 1.40, 3.30), (s * 1.10, 3.42)][::s] for s in (1, -1)])), 'loco', 'hull', uvk=.8, tint=.45, nocull=1)
    # 바닥, 보일러 뒷면, 좌석, 손잡이, 계기
    v.add(boxb(-X + .02, X - .02, 1.70, 1.76, z0, z1 + .02), 'woodp', 'hull', color=(92, 74, 54), uvk=.5, planks=12, axisp='x', grain='z', dusty=1); v.add(boxb(-X, X, 1.30, 1.70, z0 - .02, z0 + .10, .01), 'loco', 'hull', uvk=.5)
    v.add(lathe([(0, -.42), (.90, -.42), (.985, -.36)], 22, 'z', at=(0, BY, 0)), 'loco', 'hull', uvk=.7, ref=None) if 0 else v.add(orient(prism([(-.98, 1.76)] + [(.985 * math.cos(a), BY + .985 * math.sin(a)) for a in np.linspace(math.pi, 0, 13)] + [(.98, 1.76)], -.47, -.37, 'z', bev=.03)), 'loco', 'hull', uvk=.8, tint=.4); v.stamps.append(([(x, y, -.47) for x in np.arange(-.75, .8, .25) for y in np.arange(2.0, 3.6, .25)], .016, .008))
    v.add(orient(prism([(.21 * math.cos(a) * 1.25, 2.12 + .21 * math.sin(a)) for a in np.arange(14) * TAU / 14], -.53, -.47, 'z', bev=.015)), 'metal', 'hull', detail=1); v.add(boxb(-.42, .42, 1.76, 1.80, -.75, -.47), 'metal', 'hull', detail=1)
    for x, y, r in ((0, 3.38, .11), (-.30, 3.30, .08), (.30, 3.30, .08), (.52, 3.10, .06)): v.add(cyl(r, .05, 12, 'z', at=(x, y, -.52), bev=.008), 'dial', 'hull', detail=1, uvk=1.4); v.add(torus(r, .010, 12, 4, 'z').at((x, y, -.546)), 'brass', 'hull', detail=2, uvk=.8)
    for x in (-.55, .55): v.add(cyl(.018, .42, 6, at=(x, 2.75, -.54)), 'brass', 'hull', detail=1); v.add(cyl(.03, .05, 6, 'z', at=(x, 2.55, -.52)), 'brass', 'hull', detail=2); v.add(cyl(.03, .05, 6, 'z', at=(x, 2.95, -.52)), 'brass', 'hull', detail=2)
    v.add(tube([(.10, 3.05, -.50), (.10, 3.02, -.60), (.72, 2.92, -.75)], .018, 6), 'rod', 'hull', detail=1); v.add(tube(smooth_path([(-.75, 3.35, -.5), (-.3, 3.52, -.55), (.3, 3.52, -.55), (.75, 3.35, -.5)], 3), .02, 5), 'brass', 'hull', detail=1); v.add(tube([(1.12, 1.78, -.72), (1.12, 2.55, -.80)], .016, 5), 'metal', 'hull', detail=1); v.add(cyl(.17, .02, 12, 'z', at=(1.12, 2.62, -.70)).rot('x', 0), 'metal', 'hull', detail=1)
    for s in (1, -1): v.add(boxb(*sorted((s * .82, s * 1.26)), 2.28, 2.38, -1.42, -.98, .03, 1), 'leather', 'hull', share='cst'); v.add(boxb(*sorted((s * .86, s * 1.22)), 1.76, 2.28, -1.36, -1.04, .01), 'loco', 'hull', share='csb', detail=1, uvk=.5)
    # 계단과 손잡이
    for s in (1, -1):
        for y in (.52, .92, 1.32): v.add(boxb(*sorted((s * 1.12, s * 1.46)), y - .015, y + .015, -2.40, -2.06), 'loco', 'hull', share='cs', detail=1, uvk=.7)
        for z in (-2.42, -2.04): v.add(boxb(*sorted((s * 1.44, s * 1.46)), .50, 1.66, z - .02, z + .02), 'loco', 'hull', share='cs2', detail=1)
        v.add(tube([(s * 1.50, 1.75, z0 + .02), (s * 1.545, 1.80, z0 + .02), (s * 1.545, 2.36, z0 + .02), (s * 1.50, 2.42, z0 + .02)], .014, 5), 'metal', 'hull', detail=1, share='cgr%d' % s)
def tender(v):
    za, zb, X = -2.95, -10.35, 1.44
    v.add(boxb(-1.36, 1.36, 1.04, 1.24, zb - .05, za + .12, .015), 'loco', 'hull', uvk=.45); v.add(boxb(-1.38, 1.38, .92, 1.28, zb - .14, zb - .04, .014), 'beam', 'hull', uvk=.8, tint=.4); coupler(v, -10.93, -1, .89)
    v.add(boxb(-.85, .85, 1.70, 1.74, -3.02, -2.44, .006), 'metal', 'hull', meshgrid=.07, uvk=.6)            # 기관차와 탄수차 사이 발판
    # 물통: 앞은 석탄 칸, 뒤는 평평한 윗면
    v.add(boxb(-X, X, 1.24, 3.05, zb, -6.35, .035), 'loco', 'hull', uvk=1.0, tint=.52); v.sym(boxb(X - .05, X, 1.24, 3.05, -6.36, za, .012), 'loco', 'hull', share='tks', uvk=1.0, tint=.5); v.add(boxb(-X + .04, X - .04, 1.24, 1.62, -6.36, za + .02), 'loco', 'hull', uvk=.45)
    v.sym(orient(plate([(X - .01, 3.04, za), (X - .01, 3.04, -6.42), (X - .16, 3.62, -6.42), (X - .16, 3.62, za - .35)], .025)), 'loco', 'hull', share='flr', uvk=.8, nocull=1); v.sym(tube([(X - .16, 3.62, -6.42), (X - .16, 3.62, za - .35), (X - .01, 3.04, za)], .022, 5, caps=False), 'loco', 'hull', share='flrt', detail=1)
    v.add(orient(plate([(-X + .02, 3.04, -6.40), (X - .02, 3.04, -6.40), (X - .16, 3.62, -6.40), (-X + .16, 3.62, -6.40)], .025)), 'loco', 'hull', uvk=.8, nocull=1); v.add(boxb(-X + .04, X - .04, 1.24, 2.62, za - .06, za, .01), 'woodp', 'hull', planks=7, axisp='y', grain='x', color=(84, 66, 48), uvk=.6)
    # 석탄 더미
    def coal(u, w): x = lerp(-X + .06, X - .06, u); z = lerp(za - .10, -6.38, w); e = (1 - (2 * u - 1) ** 6) * min(1, w * 3.2) ; return (x, 2.35 + 1.05 * e * (.62 + .38 * math.sin(math.pi * min(1, w * .95 + .1))) + .10 * vnoise(x * 3.3, z * 3.3, 0, 4) + .05 * vnoise(x * 8, z * 8, 2, 7), z)
    v.add(grid(coal, 13, 16), 'coal', 'hull', uvk=.9, smooth=24, nocull=1)
    for i in range(16): x, z = (hash01(i, 1) - .5) * 2.3, lerp(za - .7, -6.1, hash01(i, 2)); u = (x + X - .06) / (2 * X - .12); w = (z - za + .1) / (-6.38 - za + .1); r = .07 + .06 * hash01(i, 3); v.add(dome(r, r * 1.1, 5, 2).rot('y', i * 40).at((x, coal(u, w)[1] - .02, z)), 'coal', 'hull', detail=1, share='clp', smooth=1, uvk=.8)
    # 리벳 줄, 물 뚜껑, 난간, 사다리, 등
    for s in (1, -1): v.stamps.append(([(s * X, y, z) for y in (1.34, 2.95) for z in np.arange(zb + .1, za, .13)] + [(s * X, y, z) for z in (-4.7, -6.4, -8.4, -10.25) for y in np.arange(1.4, 2.95, .13)], .013, .007)); v.seams.append(([(s * X, 2.12, zb), (s * X, 2.12, za)], .010, .004, 'gap'))
    v.stamps.append(([(x, y, zb) for y in (1.34, 2.12, 2.95) for x in np.arange(-1.35, 1.4, .13)], .013, .007)); v.add(lathe([(.36, 0), (.36, .16), (.33, .20), (0, .23)], 18, at=(0, 3.04, -8.9), sharp=50), 'loco', 'hull', tint=.4); v.add(boxb(-.42, .42, 3.05, 3.08, -9.4, -8.4), 'loco', 'hull', detail=1, uvk=.5); put(v, 'hc', handle(.18, .05, mat='loco'), (0, 3.26, -8.9))
    v.sym(tube([(X - .06, 3.05, -6.5), (X - .06, 3.28, -6.55), (X - .06, 3.28, -10.2), (X - .06, 3.05, -10.28)], .016, 5), 'loco', 'hull', share='trl', detail=1); [v.sym(tube([(X - .06, 3.05, z), (X - .06, 3.28, z)], .013, 4, caps=False), 'loco', 'hull', share='trlp', detail=1) for z in (-7.8, -9.1)]
    ladder(v, .82, 1.18, 1.10, 3.35, zb - .07, 8, key='tl'); put(v, 'hlt', [(lathe([(0, -.22), (.12, -.20), (.17, -.08), (.18, .0), (.19, .05), (.175, .055)], 16, 'z', sharp=50), 'loco', 0), (lathe([(.175, .05), (0, .08)], 16, 'z', sharp=80), 'lamp', 0)], (0, 3.24, zb + .02), ry=180); [put(v, 'mk', [(lathe([(0, -.08), (.07, -.07), (.075, .02), (.06, .03)], 10, 'z'), 'loco', 1), (lathe([(.06, .025), (0, .045)], 10, 'z'), 'lampred', 1)], (s * 1.15, 2.60, zb - .08), ry=180) for s in (1, -1)]
    put(v, 'tbx', toolbox(1.0, .42, .36, mat='loco'), (0, 3.05, -6.75)); put(v, 'tarp', tarp_roll(1.8, .14, 9, 8, 3, 3), (0, 3.19, -7.6), ry=90, share=False); put(v, 'shv', shovel(1.1), (-.75, 3.10, -7.2), ry=12)
    v.sym(lathe([(0, -.9), (.13, -.88), (.16, -.8), (.16, .8), (.13, .88), (0, .9)], 12, 'z', at=(1.10, .92, -6.5)), 'loco', 'hull', share='tair', uvk=.6, detail=1)
    wp = rail_wheel(RW, 0, n=20); bogie(v, -4.55, 1.70, RW, 'tb', 'axle_a', wp, y1=.94); bogie(v, -8.70, 1.70, RW, 'tb', 'axle_b', wp, y1=.94)

# ───────── 화차 ─────────
def underframe(v, L, X, y0, y1, mat='carm'):
    v.sym(prism([(-L / 2, y1), (L / 2, y1), (L / 2, y0 + .06), (L / 2 - 1.6, y0 - .02), (-L / 2 + 1.6, y0 - .02), (-L / 2, y0 + .06)], X - .09, X - .02, 'x', bev=.008), mat, 'hull', uvk=.7); v.sym(boxb(.18, .30, y0 - .08, y1 - .02, -L / 2 + .1, L / 2 - .1), mat, 'hull', share='csill', uvk=.35)
    for z in np.linspace(-L / 2 + 2.2, L / 2 - 2.2, 5): v.add(boxb(-X + .05, X - .05, y0 + .02, y1 - .02, z - .05, z + .05), mat, 'hull', share='xb', uvk=.35, detail=1)
    for s in (1, -1): v.add(boxb(-X, X, y0 - .02, y1 + .02, *sorted((s * (L / 2 - .02), s * (L / 2 + .08))), .012), mat, 'hull', share='endb', uvk=.8); coupler(v, s * (L / 2 + .60), s, .89, key='cp')
    v.sym(tube([(.62, y0 + .02, -L / 2 + 2.0), (.62, y0 - .28, -1.0), (.62, y0 - .28, 1.0), (.62, y0 + .02, L / 2 - 2.0)], .018, 5), 'metal', 'hull', share='truss', detail=1); v.add(lathe([(0, -.45), (.14, -.43), (.16, -.38), (.16, .38), (.14, .43), (0, .45)], 12, 'z', at=(.70, y0 - .10, -1.2)), mat, 'hull', detail=1, uvk=.6); v.add(boxb(-.90, -.50, y0 - .30, y0 + .02, .3, 1.0, .02), mat, 'hull', detail=1, uvk=.6)
def box_car():
    v = Vehicle('box_car', kind='rail', name='유개 화차', mass=17000, burnt=1, loose=[['door_l'], ['door_r'], ['cargo']], dent=.06); v.tex = 1536; P = dict(PAINT); P['fadecol'] = (150, 120, 100); P['dusty'] = 1.5; v.paint = P; v.node('hull', (0, 2, 0))
    L, X, y0, y1, yt = 10.6, 1.36, .98, 1.16, 3.42; v.node('door_l', (X, 2.2, 0), 'hull'); v.node('door_r', (-X, 2.2, 0), 'hull'); v.node('cargo', (0, 1.2, 2.5), 'hull'); underframe(v, L, X, y0, y1)
    [v.add(boxb(-X + .03, X - .03, y1, y1 + .05, -L / 2 + i * L / 3, -L / 2 + (i + 1) * L / 3), 'deck', 'hull', share='flr', planks=18, axisp='z', grain='x', uvk=.7, tint=.4) for i in range(3)]
    dw = .92
    for sg in (1, -1):         # 옆벽: 문 양쪽 널벽 (안팎 두 면이 보이게)
        q = orient(prism([(sg * dw, y1), (sg * L / 2, y1), (sg * L / 2, yt), (sg * dw, yt)], X - .05, X, 'x')); [v.add(q_, 'woodp', 'hull', planks=30, axisp='z', grain='y', uvk=1.0, tint=.52, nocull=1) for q_ in (q, q.mx())]
        z1, z2 = sg * dw, sg * (L / 2)
        for z in (z1 + sg * .05, lerp(z1, z2, .5), z2 - sg * .05): v.sym(boxb(X, X + .045, y1 - .02, yt, z - .045, z + .045, .006), 'carm', 'hull', share='post', uvk=.8)
        for a, b in ((z1, lerp(z1, z2, .5)), (lerp(z1, z2, .5), z2)): v.sym(orient(plate([(X + .002, y1 + .05, a if sg > 0 else b), (X + .002, y1 + .15, a if sg > 0 else b), (X + .002, yt - .02, b if sg > 0 else a), (X + .002, yt - .12, b if sg > 0 else a)], .03, side=1)), 'carm', 'hull', share='diag%d' % sg, detail=1, uvk=.8)
        e = orient(prism([(-X, y1), (X, y1), (X, yt)] + [(x, yt + .34 * (1 - (abs(x) / X) ** 2)) for x in np.linspace(1.0, -1.0, 7)] + [(-X, yt)], *sorted((sg * (L / 2 - .05), sg * L / 2)), 'z')); v.add(e, 'woodp', 'hull', share='end', planks=16, axisp='x', grain='y', uvk=1.0, nocull=1); [v.add(boxb(x - .045, x + .045, y1 - .02, yt + .22 * (abs(x) < 1), *sorted((sg * L / 2, sg * (L / 2 + .05))), .006), 'carm', 'hull', share='epost', uvk=.8) for x in (-1.31, -.45, .45, 1.31)]
        ladder(v, .62, 1.05, 1.0, yt + .15, sg * (L / 2 + .13), 7, key='elad', mat='carm'); [v.sym(tube([(X + .05, y, sg * (L / 2 - .42)), (X + .10, y, sg * (L / 2 - .40)), (X + .10, y, sg * (L / 2 - .08)), (X + .05, y, sg * (L / 2 - .06))], .011, 4), 'carm', 'hull', share='sgrab', detail=1) for y in (1.05, 1.5, 1.95, 2.4, 2.85)]
    v.sym(boxb(X - .06, X + .03, yt - .02, yt + .07, -L / 2, L / 2, .006), 'carm', 'hull', share='plate', uvk=.6)
    rf = [(x, yt + .05 + .36 * (1 - (abs(x) / 1.46) ** 2), 0) for x in np.linspace(-1.46, 1.46, 11)]; v.add(orient(loft([[(x, y, z) for x, y, _ in rf] + [(x, y - .03, z) for x, y, _ in rf[::-1]] for z in (-L / 2 - .10, -L / 6, L / 6, L / 2 + .10)])), 'roof', 'hull', color=(84, 80, 76), uvk=.8, smooth=50, tint=.5, nocull=1); [v.add(tube([(x, y + .012, z) for x, y, _ in rf], .014, 4), 'roof', 'hull', color=(84, 80, 76), detail=2, share='rib') for z in np.arange(-L / 2 + .6, L / 2, 1.18)]
    for x in (-.17, 0, .17): v.add(boxb(x - .075, x + .075, yt + .47, yt + .50, -L / 2 - .15, L / 2 + .15), 'deck', 'hull', share='walk', grain='z', uvk=.4, detail=1)
    v.add(cyl(.02, .9, 6, at=(-.75, yt + .15, L / 2 + .16)), 'metal', 'hull', detail=1); v.add(torus(.22, .016, 14, 4, 'y').at((-.75, yt + .62, L / 2 + .16)), 'metal', 'hull', detail=1); [v.add(tube([(-.75, yt + .60, L / 2 + .16), (-.75 + .22 * math.cos(a), yt + .62, L / 2 + .16 + .22 * math.sin(a))], .010, 4, caps=False), 'metal', 'hull', detail=2, share='bsp') for a in (.3, 2.4, 4.5)]
    # 미닫이문: 왼쪽은 반쯤 열림
    for s, d, off in ((1, 'door_l', -1.18), (-1, 'door_r', 0)):
        m = orient(prism([(-dw - .06, y1 + .02), (dw + .06, y1 + .02), (dw + .06, yt - .06), (-dw - .06, yt - .06)], X + .055, X + .095, 'x')).at((0, 0, off)); v.add(m if s > 0 else m.mx(), 'woodp', d, share='dr', planks=11, axisp='z', grain='y', uvk=1.0, tint=.6)
        for y in (y1 + .12, yt - .18): q = boxb(X + .095, X + .115, y - .05, y + .05, -dw - .06 + off, dw + .06 + off, .004); v.add(q if s > 0 else q.mx(), 'carm', d, share='drb', detail=1, uvk=.7)
        q = orient(plate([(X + .095, y1 + .20, -dw + off), (X + .095, y1 + .30, -dw + off), (X + .095, yt - .24, dw + off), (X + .095, yt - .34, dw + off)], .02, side=1)); v.add(q if s > 0 else q.mx(), 'carm', d, share='drd', detail=1, uvk=.7); q = tube([(X + .12, 2.0, dw - .12 + off), (X + .16, 2.02, dw - .12 + off), (X + .16, 2.32, dw - .12 + off), (X + .12, 2.34, dw - .12 + off)], .012, 5); v.add(q if s > 0 else q.mx(), 'metal', d, share='drh', detail=1)
        for zz in (-.6, .6): q = boxb(X + .06, X + .12, yt - .08, yt + .06, zz - .05 + off, zz + .05 + off, .006); v.add(q if s > 0 else q.mx(), 'metal', d, share='drr', detail=1)
    v.sym(boxb(X + .04, X + .10, yt + .02, yt + .06, -2.3, 2.3), 'carm', 'hull', share='drail', uvk=.6); v.sym(boxb(X + .0, X + .12, y1 - .03, y1 + .01, -2.3, 1.1), 'carm', 'hull', share='drail2', uvk=.6)
    for x, z, y, r in ((-.6, 2.4, 0, 3), (.35, 2.5, 0, -5), (-.55, 3.4, 0, 88), (-.58, 2.42, .34, -8), (.5, 3.5, 0, 4)): put(v, 'crt', crate(.88, .34, .5), (x, y1 + .05 + y, z), 'cargo', ry=r)
    for x, z, y, r in ((.5, -2.6, 0, 10), (.45, -3.1, 0, -14), (.5, -2.85, .2, 60), (-.4, -3.6, 0, 80)): put(v, 'sck', sack(.72, .24, .42, 3), (x, y1 + .05 + y, z), 'cargo', ry=r)
    wp = rail_wheel(RW, 0, n=20); bogie(v, 3.55, 1.65, RW, 'bg', 'axle_a', wp, y1=.90, mat='carm'); bogie(v, -3.55, 1.65, RW, 'bg', 'axle_b', wp, y1=.90, mat='carm')
    W = (214, 206, 190)
    for s in (1, -1): v.decals.append(dict(text='유개 30158', at=(s * X, 2.55, -3.25 if s > 0 else 3.25), n=(s, 0, 0), h=.24, color=W, wear=.45, node='hull', depth=.03, mats=['woodp'])); v.decals.append(dict(text='하중 30톤', at=(s * X, 2.16, -3.25 if s > 0 else 3.25), n=(s, 0, 0), h=.13, color=W, wear=.45, node='hull', depth=.03, mats=['woodp']))
    v.zone('cargo', (-X, y1, -L / 2), (X, yt + .3, L / 2), 1); v.zone('track', (-1.1, 0, 2.2), (1.1, 1.0, 4.9), 10); v.zone('track', (-1.1, 0, -4.9), (1.1, 1.0, -2.2), 10)
    for i, (x, z, a) in enumerate(((.95, .55, 90), (.95, -.1, 90), (-.9, .8, -90), (-.9, -.6, -90), (.6, 1.4, 180), (-.6, -1.5, 0))): v.seat('rider%d' % i, (x, y1 + .02, z), a, 'sit_ground')
    for i, (x, z, a) in enumerate(((.30, 3.4, 70), (-.32, 2.2, -80), (.34, .6, 95), (-.30, -.9, -100), (.28, -2.3, 60), (-.34, -3.6, -75))): v.seat('roof%d' % i, (x, yt + .42, z), a, 'sit_ground')
    v.socket('couple_front', (0, .89, L / 2 + .62), 'hull'); v.socket('couple_rear', (0, .89, -L / 2 - .62), 'hull', (0, 0, -1)); return v
def flat_car():
    v = Vehicle('flat_car', kind='rail', name='평판 화차', mass=14000, burnt=1, loose=[['cargo']], dent=.05); v.tex = 1024; P = dict(PAINT); P['fadecol'] = (150, 120, 100); P['dusty'] = 1.3; v.paint = P; v.node('hull', (0, 1, 0)); v.node('cargo', (0, 1.25, 0), 'hull')
    L, X, y0, y1 = 11.0, 1.36, .94, 1.14; underframe(v, L, X, y0, y1); [v.add(boxb(-X, X, y1, y1 + .06, -L / 2 + i * L / 3, -L / 2 + (i + 1) * L / 3), 'deck', 'hull', share='dk', planks=19, axisp='z', grain='x', uvk=.95, tint=.5) for i in range(3)]
    for z in np.linspace(-L / 2 + .5, L / 2 - .5, 9): v.sym(boxb(X - .02, X + .07, y0 + .0, y1 - .01, z - .06, z + .06, .008), 'carm', 'hull', share='stk', detail=1, uvk=.8)
    for z in (-3.75, -1.25, 1.25, 3.75): v.sym(boxb(X - .0, X + .055, y0 + .02, y1 + .78, z - .04, z + .04, .008), 'deck', 'cargo', share='stake', grain='y', uvk=.8)
    for sg in (1, -1): [v.sym(tube([(X + .0, y, sg * (L / 2 - .42)), (X + .06, y, sg * (L / 2 - .40)), (X + .06, y, sg * (L / 2 - .08)), (X + .0, y, sg * (L / 2 - .06))], .011, 4), 'carm', 'hull', share='sgrab', detail=1) for y in (.72, .40)]; v.sym(boxb(X + .01, X + .03, .38, 1.0, sg * (L / 2 - .25) - .16, sg * (L / 2 - .25) - .14), 'carm', 'hull', share='stp', detail=2)
    v.add(cyl(.02, .9, 6, at=(-.95, y1 + .30, L / 2 + .12)), 'metal', 'hull', detail=1); v.add(torus(.20, .016, 14, 4, 'y').at((-.95, y1 + .76, L / 2 + .12)), 'metal', 'hull', detail=1)
    put(v, 'chn', cable([(.4, y1 + .075, 4.6), (.1, y1 + .075, 4.3), (.5, y1 + .075, 4.0), (0, y1 + .075, 3.8)], .02, 5, 3, False), node='cargo', share=False); [v.add(boxb(-.95, .95, y1 + .06, y1 + .21, z - .09, z + .09, .012), 'deck', 'cargo', share='sleeper', grain='x', uvk=.7) for z in (4.95, 4.7)]
    wp = rail_wheel(RW, 0, n=20); bogie(v, 3.75, 1.65, RW, 'bg', 'axle_a', wp, y1=.86, mat='carm'); bogie(v, -3.75, 1.65, RW, 'bg', 'axle_b', wp, y1=.86, mat='carm')
    for s in (1, -1): v.decals.append(dict(text='평판 50217', at=(s * (X - .02), 1.04, -2.5 if s > 0 else 2.5), n=(s, 0, 0), h=.11, color=(214, 206, 190), wear=.4, node='hull', depth=.05))
    v.zone('cargo', (-X, y1, -L / 2), (X, y1 + .8, L / 2), 1); v.zone('track', (-1.1, 0, 2.4), (1.1, .95, 5.0), 10); v.zone('track', (-1.1, 0, -5.0), (1.1, .95, -2.4), 10)
    for i, (x, z, a) in enumerate(((1.02, 2.4, 90), (1.02, -1.8, 90), (-1.02, 1.6, -90), (-1.02, -2.6, -90), (.95, .3, 100), (-.95, -.4, -80), (.55, 4.4, 10), (-.55, -4.6, 175))): v.seat('rider%d' % i, (x, y1 + .06, z), a, 'sit_ground')
    v.socket('couple_front', (0, .89, L / 2 + .62), 'hull'); v.socket('couple_rear', (0, .89, -L / 2 - .62), 'hull', (0, 0, -1)); v.socket('deck', (0, y1 + .06, 0), 'hull', (0, 1, 0)); return v
