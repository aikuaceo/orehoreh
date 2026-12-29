# M-72 모터사이클과 옆차(기관총 받침). 길이 2.42, 폭 1.60, 높이 1.05, 축거 1.43, 바퀴 지름 0.67 (m). 옆차는 오른쪽(-x)
from vkit import *
from vparts import *

R = .335; FZ, RZ = .715, -.715; SX, SZ, DX = -.79, -.42, .43; TILT = rad(27)
def spoke_wheel(R=.335, w=.095, n=30, hub=.085, ns=20):
    """철사살 바퀴: 타이어, 얇은 림, 엇갈린 살, 브레이크 통"""
    rim = R - .088; o = [(tyre(R, w, rim, n, 'ndt'), 'rubber', 0, dict(uvk=1.6, tread='ndt', R=R, w=w)), (lathe([(rim + .006, .034), (rim - .006, .034), (rim - .016, .020), (rim - .020, 0), (rim - .016, -.020), (rim - .006, -.034), (rim + .006, -.034)], n, 'x', sharp=60), 'paint', 0, dict(uvk=1.0))]
    for i in range(ns):
        a = TAU * i / ns; b = a + (.55 if i % 2 else -.55); s = 1 if (i // 2) % 2 else -1; o.append((tube([(s * .040, hub * .8 * math.cos(b), hub * .8 * math.sin(b)), (0, (rim - .014) * math.cos(a), (rim - .014) * math.sin(a))], .0032, 3, caps=False), 'metal', 1 if i % 2 else 0, dict(nm='sp', uvk=.5)))
    o.append((lathe([(0, .062), (.022, .062), (.026, .052), (hub, .046), (hub + .006, .036), (hub + .006, -.036), (hub, -.046), (.026, -.052), (.022, -.062), (0, -.062)][::-1], 14, 'x', sharp=45), 'paint', 0, dict(uvk=1.2))); return o
def arc_fender(v, c, R0, a0, a1, w, node, key, n=11, deep=.05, tail=0, mat='paint'):
    """둥근 흙받이(단면 ㄷ). 각도는 +z 에서 위로 잰다(도)"""
    y, z = c; S = []
    for i in range(n):
        a = rad(lerp(a0, a1, i / (n - 1))); t = i / (n - 1); ww = w * (1 - .12 * abs(2 * t - 1) ** 3); u = (math.sin(a), math.cos(a)); pr = [(-ww / 2, -deep), (-ww / 2 * .98, -.010), (-ww * .30, .012), (0, .017), (ww * .30, .012), (ww / 2 * .98, -.010), (ww / 2, -deep)]; S.append([(c0, y + u[0] * (R0 + d), z + u[1] * (R0 + d)) for c0, d in pr])
    v.add(orient(thicken(loft([[(x + 0, a, b) for x, a, b in s] for s in S], cap0=False, cap1=False, closed=False), .006)), mat, node, share=key, smooth=60, nocull=1, tint=.5)
def dp27(s=1.0):
    """DP 경기관총: 납작한 둥근 탄창. 원점 받침 핀, 총구 +z"""
    o = [(boxb(-.028, .028, -.035, .035, -.30, .16, .006), 'gunmetal', 0, dict(color=(50, 50, 50))), (cyl(.022, .42, 8, 'z', at=(0, .006, .36)), 'metal', 0, dict(color=(48, 48, 48))), (cyl(.011, .22, 6, 'z', at=(0, .006, .66)), 'metal', 1), (lathe([(.012, .74), (.026, .80), (.026, .81), (0, .81)], 8, 'z', at=(0, .006, 0)), 'metal', 1), (lathe([(0, .036), (.150, .036), (.155, .044), (.150, .062), (.09, .078), (.03, .080), (0, .080)], 20, at=(0, 0, .02), sharp=50), 'metal', 0, dict(color=(52, 52, 50), uvk=1.0)), (orient(loft([[(-.018, -.03, -.30), (.018, -.03, -.30), (.018, .02, -.30), (-.018, .02, -.30)], [(-.020, -.12, -.62), (.020, -.12, -.62), (.020, .0, -.62), (-.020, .0, -.62)], [(-.020, -.13, -.66), (.020, -.13, -.66), (.020, -.02, -.66), (-.020, -.02, -.66)]])), 'wood', 0, dict(color=(112, 70, 42))), (boxb(-.014, .014, -.12, -.03, -.27, -.23, .004), 'wood', 1, dict(color=(112, 70, 42))), (tube([(0, -.03, .10), (0, -.05, .30)], .010, 5), 'metal', 2), (box(.006, .02, .006, (0, .045, .56)), 'metal', 2)]
    return [(m.scale(s, s, s), *r) for m, *r in o]
def build():
    v = Vehicle('m72_sidecar', kind='car', name='M-72 옆차 모터사이클', mass=380, burnt=1, loose=[['wheel_f'], ['wheel_s'], ['fork'], ['mg'], ['spare']], dent=.03); v.tex = 1024
    v.paint = dict(base=dict(paint=((68, 74, 48), .52, 0), seat=((44, 40, 36), .7, 0), eng=((128, 126, 120), .46, .75), chrome=((150, 146, 138), .34, .85)), dusty=.60, dust=1.15, muddy=.55, mud=1.1, streak=.10, wear=.85, rust=.45, oil=[((0, .35, .05), .35, .5)])
    HD = (0, .86, .40)               # 조향 머리
    v.node('hull', (0, .5, 0)); v.node('fork', HD, 'hull', kind='steer', axis=[0, math.cos(TILT), -math.sin(TILT)]); v.node('mg', (SX + .02, .98, .28), 'hull'); v.node('spare', (SX, .74, -1.08), 'hull')
    # ── 뼈대: 관 ──
    T = lambda pts, r=.016, n=6, node='hull', k=3, **kw: v.add(tube(smooth_path(pts, k) if len(pts) > 2 else pts, r, n), kw.pop('mat', 'paint'), node, **kw)
    T([HD, (0, .80, .20), (0, .70, -.18), (0, .60, -.36)], .021)
    for s in (1, -1):
        T([(s * .015, .84, .38), (s * .07, .55, .36), (s * .125, .22, .24), (s * .13, .185, .08), (s * .13, .185, -.35), (s * .125, .24, -.52), (s * .115, .33, -.715)], .016, share='fr%d' % s); T([(s * .02, .72, -.16), (s * .09, .64, -.40), (s * .115, .52, -.70)], .014, share='fr2%d' % s); T([(s * .02, .60, -.36), (s * .10, .40, -.42), (s * .125, .22, -.46)], .013, share='fr3%d' % s, detail=1)
        v.add(cyl(.028, .26, 9, at=(s * .118, .40, -.715), bev=.006), 'chrome', 'hull', share='plg', uvk=.8); v.add(cyl(.034, .08, 9, at=(s * .118, .50, -.715), bev=.008), 'paint', 'hull', share='plg2', detail=1); v.add(boxb(*sorted((s * .10, s * .135)), .30, .37, -.76, -.67, .01), 'paint', 'hull', share='axb', detail=1)
    # ── 수평 대향 기관과 변속기 ──
    v.add(loft([[(x * k, .37 + y * k, z) for x, y in rounded_rect(.27, .34, .09, 3)] for z, k in ((-.13, .92), (-.10, 1.0), (.17, 1.0), (.235, .86), (.26, .62))]), 'eng', 'hull', smooth=50, uvk=.9); v.add(cyl(.115, .02, 14, 'z', at=(0, .40, .265), bev=.006), 'eng', 'hull', detail=1); v.add(boxb(-.115, .115, .24, .52, -.38, -.12, .035, 1), 'eng', 'hull', uvk=.8); v.add(boxb(-.15, .15, .165, .215, -.06, .20, .02), 'eng', 'hull', detail=1, uvk=.7)
    fins = []; 
    for i in range(9): x = .145 + i * .019; fins += [(.058, x), (.088, x + .001), (.088, x + .006), (.058, x + .007)]
    cl = lathe([(0, .13)] + fins + [(.06, .32), (0, .32)], 14, 'x', sharp=40); hd = loft([[(x, y * k, z * k) for y, z in rounded_rect(.17, .15, .035, 2)] for x, k in ((.315, .98), (.35, 1.0), (.385, .92), (.40, .72))])
    for s in (1, -1):
        F = lambda m: m if s > 0 else m.mx(); v.add(F(cl).at((0, .36, .06)), 'eng', 'hull', share='cyl', uvk=1.1); v.add(F(orient(hd)).at((0, .36, .06)), 'eng', 'hull', share='head', uvk=1.2, smooth=50)
        T([(s * .27, .30, .11), (s * .27, .22, .17), (s * .24, .155, .12), (s * .22, .15, -.12), (s * .235, .17, -.40)], .021, 7, mat='chrome', share='exh%d' % s); v.add(lathe([(.02, 0), (.036, .06), (.042, .10), (.042, .52), (.030, .60), (0, .60)], 10, 'z').rot('y', 180).rot('x', 5).at((s * .235, .17, -.38)), 'chrome', 'hull', share='muf', uvk=.7)
        v.add(boxb(*sorted((s * .16, s * .20)), .33, .41, -.07, .0, .008), 'metal', 'hull', share='carb', detail=1, uvk=.8); T([(s * .16, .37, -.04), (s * .12, .46, -.14), (0, .54, -.20)], .024, 6, mat='metal', share='intk%d' % s, detail=1); v.add(boxb(*sorted((s * .15, s * .31)), .20, .222, -.16, .04, .008), 'rubber', 'hull', share='fb', uvk=.8, detail=1); v.add(tube([(s * .28, .222, .02), (s * .29, .26, .06), (s * .22, .25, .07)], .008, 5), 'chrome', 'hull', share='ped%d' % s, detail=2)
    v.add(cyl(.075, .12, 12, at=(0, .585, -.24), bev=.015), 'black', 'hull', detail=1); T([(.10, .33, -.38), (.11, .335, -.55), (.10, .335, -.66)], .026, 7, mat='eng', detail=1); v.add(cyl(.075, .10, 12, 'x', at=(.075, .335, -.70), bev=.02), 'eng', 'hull', detail=1)
    # ── 기름통, 안장, 뒷자리 ──
    tk = [(.37, .040, .045, .825), (.33, .085, .080, .822), (.24, .122, .100, .812), (.10, .128, .098, .795), (-.04, .105, .085, .772), (-.14, .060, .060, .75), (-.17, .025, .030, .742)]; v.add(loft([[(x, y + yc, z) for x, y in [(w * (abs(math.cos(a)) ** .75) * (1 if math.cos(a) > 0 else -1), h * (abs(math.sin(a)) ** .8) * (1 if math.sin(a) > 0 else -1) * (1 if math.sin(a) > 0 else .85)) for a in np.arange(14) * TAU / 14]] for z, w, h, yc in tk]), 'paint', 'hull', smooth=60, tint=.62, uvk=1.6); v.add(cyl(.03, .02, 10, at=(0, .905, .16), bev=.005), 'chrome', 'hull', detail=1); v.sym(boxb(.108, .128, .76, .83, .0, .20, .01), 'rubber', 'hull', share='knee', detail=1)
    sd = lambda z0, y0, s, key: (v.add(loft([[(x * s, y0 + yy * s, z0 + z * s) for x, yy in ((-w, -.02), (-w * .8, .018), (0, .030 + .012 * abs(t - .5)), (w * .8, .018), (w, -.02), (0, -.035))] for t, z, w in ((0, .17, .035), (.15, .14, .062), (.45, .03, .10), (.75, -.09, .145), (.92, -.14, .14), (1, -.165, .10))]), 'seat', 'hull', smooth=70, share=key, uvk=1.2), [v.add(tube(smooth_path([(sx * .08 * s + .010 * math.cos(k * 1.9), y0 - .025 - k * .011, z0 - .10 * s + .010 * math.sin(k * 1.9)) for k in range(7)], 2), .0045, 4), 'metal', 'hull', detail=2, share=key + 'sp') for sx in (1, -1)])
    sd(-.27, .755, 1.0, 'sdl'); sd(-.70, .80, .88, 'sdl2'); v.add(tube([(-.09, .77, -.56), (.09, .77, -.56)], .009, 5), 'chrome', 'hull', detail=1); T([(-.06, .74, -.60), (0, .78, -.52), (.06, .74, -.60)], .009, 5, mat='chrome', detail=1)
    # ── 흙받이 ──
    arc_fender(v, (.335, RZ), .372, -8, 188, .155, 'hull', 'ffR', 17); v.sym(tube([(.080, .70, -.80), (.09, .56, -1.0), (.118, .33, -.72)], .008, 5), 'paint', 'hull', share='fst', detail=1); put(v, 'tl', taillight(.030), (0, .56, -1.075), ry=180); v.add(box(.20, .13, .006, (0, .42, -1.10)), 'paint', 'hull', detail=1, tint=.4)
    # ── 앞 포크, 손잡이, 전조등 (조향) ──
    ax = np.array((0, math.cos(TILT), -math.sin(TILT))); P = lambda t, x=0, f=.055: (x, HD[1] + ax[1] * t + f * math.sin(TILT), HD[2] + ax[2] * t + f * math.cos(TILT))
    for s in (1, -1):
        a = P(.10, s * .088); b = (s * .088, .335, FZ - .02); v.add(tube([a, tuple(lerp(np.array(a), np.array(b), .52))], .031, 9), 'paint', 'fork', share='fk1', uvk=.9); v.add(tube([tuple(lerp(np.array(a), np.array(b), .50)), tuple(lerp(np.array(a), np.array(b), .80))], .021, 8, caps=False), 'chrome', 'fork', share='fk2', uvk=.9); v.add(tube([tuple(lerp(np.array(a), np.array(b), .78)), b, (s * .088, .32, FZ)], .029, 8), 'paint', 'fork', share='fk3', uvk=.9)
        hb = [P(.13, s * .05), P(.17, s * .16), P(.14, s * .27, -.02), P(.09, s * .37, -.12)]; v.add(tube(smooth_path(hb, 3), .0125, 6), 'chrome', 'fork', share='hb%d' % s); g0, g1 = np.array(P(.115, s * .315, -.065)), np.array(P(.078, s * .395, -.145)); v.add(tube([tuple(g0), tuple(g1)], .019, 7), 'rubber', 'fork', share='grip%d' % s); v.add(tube([tuple(g0 + (0, -.005, .02)), tuple(g0 + (s * .02, -.01, .055)), tuple(g1 + (0, -.01, .05))], .006, 4), 'chrome', 'fork', share='lev%d' % s, detail=1)
        v.add(tube([(s * .035, .70, FZ + .04), (s * .085, .52, FZ + .02), (s * .092, .35, FZ + .01)], .007, 4), 'paint', 'fork', share='ffs%d' % s, detail=1)
    for t in (.10, -.12): v.add(boxb(-.125, .125, -.014, .014, -.035, .085, .012).rot('x', -math.degrees(TILT)).at(tuple(np.array(HD) + ax * t)), 'paint', 'fork', share='yoke', detail=1)
    v.add(cyl(.030, .24, 9, bev=.004).rot('x', -math.degrees(TILT)).at(HD), 'paint', 'hull'); put(v, 'lamp', headlight(.088, .15, n=16), (0, .90, .625), 'fork'); v.sym(boxb(.03, .085, .86, .93, .52, .58, .006), 'paint', 'fork', share='lbk', detail=1); arc_fender(v, (.335, FZ), .370, 8, 168, .135, 'fork', 'ffF', 15)
    # ── 옆차 ──
    N = (SX, 0)
    body = [(.93, .030, .53, .575), (.905, .085, .495, .625), (.85, .135, .465, .665), (.74, .185, .438, .703), (.60, .22, .42, .735), (.35, .275, .385, .79), (.10, .295, .365, .82), (-.20, .30, .36, .84), (-.55, .295, .37, .85), (-.80, .27, .40, .86), (-.90, .24, .44, .855)]       # z, 반너비, 아래, 위
    def sec(z, w, y0, y1, k=1.0, dy=0): h = y1 - y0; return [(SX + x * k, y + dy, z) for x, y in ((-w * .62, y0), (-w * .93, y0 + h * .16), (-w, y0 + h * .45), (-w * .97, y1 - .02), (-w * .92, y1), (w * .92, y1), (w * .97, y1 - .02), (w, y0 + h * .45), (w * .93, y0 + h * .16), (w * .62, y0))]
    S = [sec(*b) for b in body]; m = loft(S[:6]); v.add(m, 'paint', 'hull', smooth=52, tint=.5, uvk=1.0)             # 앞코(막힘)
    sh = loft([[p for p in (s[5:] + s[:5])] for s in S[5:]], cap0=False, cap1=True, closed=False); v.add(orient(thicken(sh, .008)), 'paint', 'hull', smooth=52, tint=.55, uvk=1.05, nocull=1)        # 위가 열린 통
    rim = [(S[i][5][0], S[i][5][1] + .004, S[i][5][2]) for i in range(5, 11)] + [(S[i][4][0], S[i][4][1] + .004, S[i][4][2]) for i in range(10, 4, -1)]; v.add(tube(rim, .014, 6, closed=True), 'leather', 'hull', detail=1, uvk=.7)
    v.add(boxb(SX - .22, SX + .22, .40, .42, -.80, .5), 'paint', 'hull', uvk=.5, detail=1); v.add(boxb(SX - .23, SX + .23, .50, .60, -.68, -.22, .04, 1), 'seat', 'hull', uvk=.9); v.add(boxb(-.23, .23, 0, .36, -.05, .04, .035, 1).rot('x', -14).at((SX, .57, -.70)), 'seat', 'hull', uvk=.9); v.add(tube([(SX - .24, .80, .30), (SX - .20, .90, .30), (SX + .20, .90, .30), (SX + .24, .80, .30)], .012, 5), 'chrome', 'hull', detail=1)
    put(v, 'tarpS', tarp_roll(.46, .07, 12, 6, 3, 2), (SX, .93, -.80), ry=90, share=False); put(v, 'box', crate(.36, .16, .17, 'paint', False, False), (SX, .755, .50), ry=90)
    # 틀, 바퀴, 흙받이
    for z in (.42, -.62): T([(SX - .16, .33, z), (SX + .30, .33, z), (-.30, .28, z * .75), (-.13, .22, z * .62)], .018, share=None); 
    v.add(tube([(SX + .26, .33, .62), (SX + .30, .33, .42), (SX + .30, .33, -.62), (SX + .22, .33, -.86)], .018, 6), 'paint', 'hull'); v.add(tube([(SX - .24, .33, .55), (SX - .25, .33, -.86)], .016, 6), 'paint', 'hull'); T([(-.12, .58, -.34), (-.45, .50, -.42), (SX + .28, .36, -.55)], .015, detail=1, share=None); T([(-.06, .66, .33), (-.45, .50, .38), (SX + .30, .36, .40)], .015, detail=1, share=None)
    SW = SX - .43; wh = spoke_wheel(R); add_wheel(v, 'wheel_s', (SW, R, SZ), wh, 'w', mirror=True, radius=R); v.add(tube([(SX - .10, .34, SZ), (SW + .03, R, SZ)], .024, 6), 'metal', 'hull', detail=1); q = len(v.pieces); arc_fender(v, (.335, SZ), .372, 6, 176, .15, 'hull', 'ffS', 15); v.pieces[q].m = v.pieces[q].m.at((SW, 0, 0)); v.add(tube([(SW + .06, .66, SZ + .15), (SX - .26, .60, SZ + .15)], .009, 5), 'paint', 'hull', detail=1); v.add(tube([(SW + .06, .66, SZ - .18), (SX - .27, .60, SZ - .18)], .009, 5), 'paint', 'hull', detail=1); put(v, 'mk', [(lathe([(0, -.05), (.026, -.04), (.03, 0), (.025, .01)], 8, 'z'), 'paint', 1), (lathe([(.024, .008), (0, .018)], 8, 'z'), 'lamp', 1)], (SW, .725, SZ + .10))
    add_wheel(v, 'wheel_f', (0, R, FZ), wh, 'w', parent='fork', radius=R, sus=0); add_wheel(v, 'wheel_b', (0, R, RZ), wh, 'w', radius=R); put(v, 'spw', [(m.rot('y', 90), a, b, dict({k: x for k, x in c.items() if k != 'nm'}, uvk=c.get('uvk', 1) * .55)) for m, a, b, c in wh], (SX, .70, -1.01), 'spare', rx=-8); T([(SX, .60, -.88), (SX, .70, -.94)], .02, node='hull', detail=1, share=None)
    # ── 기관총과 받침 ──
    v.add(tube([(SX + .02, .78, .30), (SX + .02, .94, .28)], .018, 7), 'metal', 'hull'); v.add(boxb(SX - .02, SX + .06, .925, .975, .25, .31, .008), 'metal', 'mg', detail=1); put(v, 'dp', dp27(.86), (SX + .02, 1.01, .28), 'mg')
    for i in range(2): v.add(lathe([(0, 0), (.150, 0), (.155, .008), (.150, .026), (.09, .042), (0, .044)], 16, at=(SX - .05 + i * .02, .43 + i * .05, .12), sharp=50), 'metal', 'hull', share='mag', detail=1, color=(52, 52, 50))
    v.decals.append(dict(text='603-27', at=(0, .42, -1.104), n=(0, 0, -1), h=.055, color=(222, 220, 208), wear=.25, node='hull', depth=.05)); v.decals.append(dict(text='27', at=(SX - .29, .62, .12), n=(-1, 0, 0), h=.14, color=(222, 220, 208), wear=.3, node='hull', depth=.12)); v.decals.append(dict(text='27', at=(SX, .62, .75), n=(0, .3, 1), h=.09, color=(222, 220, 208), wear=.3, node='hull', depth=.15))
    # 가운데를 옆차 쪽으로 옮겨 원점이 전체의 가운데가 되게
    shift(v, DX)
    v.zone('engine', (DX - .37, .15, -.40), (DX + .40, .92, .40), 0); v.zone('crew', (SX + DX - .32, .4, -1.0), (DX + .28, 1.75, .45), 0); v.zone('track', (DX - .15, 0, .35), (DX + .15, .70, 1.08), 0); v.zone('track', (DX - .15, 0, -1.08), (DX + .15, .70, -.35), 0)
    v.seat('driver', (DX, .33, -.28), 0, 'drive'); v.seat('gunner', (SX + DX, .17, -.45), 0, 'sit_truck'); v.seat('pillion', (DX, .37, -.70), 0, 'sit_truck')
    v.socket('muzzle', (SX + DX + .02, 1.016, .84), 'mg'); v.socket('smoke', (DX, .5, .1), 'hull', (0, 1, 0)); v.socket('lamp', (DX, .90, .65), 'fork'); return v
def shift(v, dx):
    d = np.array((dx, 0, 0.)); seen = set()
    for p in v.pieces: p.m = p.m.at((dx, 0, 0))
    for n, nd in v.nodes.items():
        if n != 'root': nd['pivot'] = tuple(np.array(nd['pivot'], float) + d)
    for k in v.decals: k['at'] = tuple(np.array(k['at'], float) + d)
    for p in v.pieces:
        if p.opt.get('loc') is not None: Rm, t = p.opt['loc']; p.opt['loc'] = (Rm, np.array(t, float) + d)
