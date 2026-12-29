# vtank.py — 전차들이 함께 쓰는 부속: 기관총, 톱니바퀴, 고무 궤도판, 수평 스프링 현가, 모래주머니 줄
from vkit import *
from vparts import *

def m2hb(s=1.0, box_=True):
    """M2 .50 중기관총. 원점=받침 핀, 총구 +z"""
    o = [(boxb(-.038, .038, -.03, .085, -.42, .20, .008), 'gunmetal', 0, dict(color=(52, 52, 50), uvk=.8)), (cyl(.030, .30, 8, 'z', at=(0, .035, .35), bev=.004), 'metal', 0, dict(color=(50, 50, 48))), (cyl(.0165, .95, 7, 'z', at=(0, .035, .92)), 'metal', 0, dict(color=(46, 46, 45), uvk=.8)), (cyl(.022, .05, 7, 'z', at=(0, .035, 1.38)), 'metal', 1, dict(color=(46, 46, 45)))]
    o += [(box(.05, .012, .22, (0, .092, -.10)), 'gunmetal', 1, dict(color=(48, 48, 46))), (boxb(-.10, -.085, .0, .07, -.50, -.42), 'metal', 1), (boxb(.085, .10, .0, .07, -.50, -.42), 'metal', 1), (boxb(-.10, .10, -.02, .0, -.46, -.42), 'metal', 1), (box(.012, .035, .012, (0, .125, .18)), 'metal', 2)]
    if box_: o += [(boxb(.05, .21, -.07, .12, -.10, .20, .008), 'paint', 0, dict(uvk=.8)), (tube([(.12, .12, .05), (.09, .15, .05), (.04, .10, .05)], .022, 5, flat=2.4), 'brass', 1)]
    o += [(boxb(-.055, .055, -.09, -.03, -.06, .10, .006), 'metal', 1), (cyl(.022, .22, 6, at=(0, -.19, .02)), 'metal', 1)]
    return [(m.scale(s) if s != 1 else m, a, b, (c[0] if c else {})) for m, a, b, *c in o]
def m1919(s=1.0):
    return [(boxb(-.03, .03, -.03, .055, -.33, .0, .006), 'gunmetal', 0, dict(color=(52, 52, 50))), (cyl(.027, .56, 8, 'z', at=(0, .01, .28)), 'metal', 0, dict(color=(50, 50, 48))), (cyl(.012, .08, 6, 'z', at=(0, .01, .60)), 'metal', 1), (boxb(-.012, .012, -.10, -.03, -.31, -.27), 'metal', 1)]

def gear(R, r0, n, x0, x1, duty=.38, sharp=.55):
    """톱니바퀴 고리. 톱니 끝 R, 골 r0, 축 x"""
    P = []
    for i in range(n):
        a = TAU * i / n; w = TAU / n
        for da, r in ((-w * duty, r0), (-w * duty * sharp, R), (w * duty * sharp, R), (w * duty, r0)): P.append((r * math.sin(a + da), r * math.cos(a + da)))
    return prism(P, x0, x1, 'x')
def us_sprocket(R, dx=.21, n=13, uvk=1.2):
    o = []
    for s in (1, -1): o.append((gear(R + .035, R - .02, n, s * dx - .014, s * dx + .014), 'metal', 0, dict(uvk=.9, wear=.8, nm='ring')))
    o.append((lathe([(R - .05, dx - .015), (R - .06, dx + .012), (R * .72, dx + .015), (R * .60, dx - .035), (R * .34, dx - .02), (R * .30, dx + .035), (0, dx + .045)], 18, 'x', sharp=60), 'wheel', 0, dict(uvk=1.5, holes=8, hr=.80, hs=.075, R=R))); o.append((lathe([(R * .72, -dx), (R * .72, dx - .02)], 14, 'x'), 'wheel', 1, dict(uvk=.4))); o.append((lathe([(0, -dx - .01), (R - .05, -dx - .01)], 14, 'x'), 'wheel', 1, dict(uvk=.3))); return o
def us_link(p, W, t=.04, tooth=.095, pat='chevron', conn=True, tw=.045):
    """미국식 고무 궤도판: 판 + 양 끝 연결 고리 + 가운데 이빨. 원점 핀 자리, +y 바퀴 쪽"""
    a = W - .055; o = [(boxb(-a, a, -t, t * .55, -p / 2 + .010, p / 2 - .010), 'track', 0, dict(uvk=1.0, pat=pat, color=(58, 54, 50)))]
    if conn:
        for s in (1, -1): o.append((boxb(*sorted((s * a, s * W)), -t * .55, t * .62, p / 2 - .052, p / 2 + .052), 'track', 1, dict(uvk=.8, pat='none', nm='conn')))
    o.append((loft([[(-tw, t * .5, -.04), (tw, t * .5, -.04), (tw, t * .5, .04), (-tw, t * .5, .04)][::-1], [(-tw * .45, t * .5 + tooth, -.02), (tw * .45, t * .5 + tooth, -.02), (tw * .45, t * .5 + tooth, .02), (-tw * .45, t * .5 + tooth, .02)][::-1]], cap0=False), 'track', 0, dict(uvk=.8, pat='none'))); return o
def dual_wheel(R, w, gap, n=20, rim=None, dish=.03, holes=0, hs=.09, hr=.62, hub=.075, spokes=0, rub=.045, uvk=1.6, mat='wheel'):
    """두 줄 보기륜: 고무 테 두 개와 접시형 원판. w=한 줄 너비, gap=두 줄 가운데 사이 거리"""
    o = []; x = gap / 2; r = R - rub; H = w / 2
    o.append((lathe([(r, x - H), (R, x - H + .006), (R, x + H - .012), (R - .012, x + H), (r, x + H)], n, 'x', sharp=55), 'rubber', 0, dict(uvk=1.0))); o.append((lathe([(r, -x - H), (R - .006, -x - H), (R, -x - H + .01), (R, -x + H - .006), (r, -x + H)], n, 'x', sharp=55), 'rubber', 0, dict(uvk=.5)))
    P = [(r, x + H - .004), (r - .022, x + H - .004), (r - .035, x + H * .35), (R * .62, x + H * .35 - dish), (hub * 1.7, x + H * .35 - dish), (hub * 1.25, x + H * .5), (hub, x + H * .5 + .03), (0, x + H * .5 + .034)]; o.append((lathe(P, n, 'x', sharp=60), mat, 0, dict(uvk=uvk, holes=holes, hs=hs, hr=hr, R=R, **({'spokes': spokes, 'span': (.36, .80)} if spokes else {}))))
    o.append((lathe([(r, -x + H * .4), (0, -x + H * .4)], n, 'x'), mat, 0, dict(uvk=.4))); o.append((cyl(r * .6, gap - w, 10, 'x', caps=(0, 0)), mat, 1, dict(uvk=.3))); return o
def roller(R, L, n=12, mat='rubber'):
    return [(lathe([(0, -L / 2), (R * .8, -L / 2), (R, -L / 2 + .01), (R, L / 2 - .01), (R * .8, L / 2), (R * .35, L / 2 + .008), (0, L / 2 + .012)], n, 'x', sharp=55), mat, 1, dict(uvk=.8))]
def hvss(v, zs, x, xi, y, R, half, node='hull', key='bog'):
    """수평 볼류트 스프링 현가 한 벌(양쪽). zs=받침 가운데, x=궤도 가운데, xi=차체 옆면, y=바퀴 축 높이, half=축 사이 절반"""
    for z in zs:
        P = [(z - .17, .56), (z + .17, .56), (z + .20, .66), (z + .13, .98), (z - .13, .98), (z - .20, .66)]; v.sym(prism(P, xi - .02, xi + .13, 'x', bev=.018), 'cast', node, share=key + 'A', uvk=.7)
        for s in (1, -1):
            A = [(z + s * .07, .50), (z + s * .20, .47), (z + s * (half + .07), y - .05), (z + s * (half + .08), y + .05), (z + s * (half - .02), y + .10), (z + s * .30, .62), (z + s * .27, .84), (z + s * .15, .85), (z + s * .10, .66)]
            v.sym(orient(prism(A, x - .055, x + .055, 'x', bev=.012)), 'cast', node, share=key + 'arm%d' % (s > 0), uvk=.9)
        for dx in (-.085, .085): v.sym(cyl(.078, .30, 10, 'z', at=(x + dx, .77, z), bev=.012), 'cast', node, share=key + 'sp', uvk=.7, detail=0 if dx > 0 else 1)
        v.sym(lathe([(0, -.24), (.03, -.24), (.03, .02), (.042, .02), (.042, .20), (.03, .24), (0, .24)], 8, 'z', at=(x + .10, .91, z), sharp=50), 'metal', node, share=key + 'shock', uvk=.8, detail=1)
        v.sym(cyl(.05, x - xi + .1, 8, 'x', at=((x + xi) / 2, .60, z)), 'metal', node, share=key + 'pin', uvk=.4, detail=1)
def bags(v, rows, node='sandbags', key='bag', w=.60, h=.215, d=.36, mat='burlap'):
    """모래주머니 줄: rows=[(시작점, 끝점, 개수, 기울기도(rx))…] — 세 가지 모양을 돌려 쓴다"""
    k = 0; SH = [[(low_sack(w, h, d, s), mat, 0)] for s in (1, 5, 9)]
    for a, b, n, rx, ry in rows:
        for i in range(n):
            t = (i + .5) / n; p = tuple(lerp(np.array(a, float), np.array(b, float), t) + np.array((0, .012 * math.sin(k * 7.3), .012 * math.cos(k * 5.1)))); put(v, key + str(k % 3), SH[k % 3], p, node, rx=rx + 4 * math.sin(k * 3.3), ry=ry + 6 * math.sin(k * 2.1), rz=4 * math.sin(k * 4.7), uvk=.9); k += 1
def low_sack(w, h, d, seed):
    """꽉 찬 모래주머니: 베개 모양, 양 끝은 납작하게 접혀 있다"""
    S = []; n = 10
    for t, kh, kd in ((0, .16, .80), (.035, .34, .90), (.13, .80, .98), (.30, .98, 1.0), (.5, 1.0, .97), (.70, .98, 1.0), (.87, .80, .98), (.965, .34, .90), (1, .16, .80)):
        x = (t - .5) * w; s = []
        for j in range(n): a = TAU * (j + .5) / n; c, q = math.cos(a), math.sin(a); yy = (abs(q) ** .72) * (1 if q > 0 else -1) * h / 2 * kh; zz = (abs(c) ** .62) * (1 if c > 0 else -1) * d / 2 * kd; s.append((x + .006 * vnoise(yy * 20, zz * 9, 1, seed), yy + h * .47 + .010 * vnoise(x * 8, a * 1.7, 0, seed) - .012 * math.cos(t * TAU), zz + .012 * vnoise(x * 7, a * 2, 4, seed)))
        S.append(s)
    return loft(S, uv=True)
def antenna(v, at, h=2.2, node='turret', lean=4, key='ant'):
    v.add(lathe([(.035, 0), (.035, .03), (.022, .05), (.018, .13), (.010, .15)], 8, at=at), 'rubber', node, detail=1, share=key + 'b'); v.add(cyl(.0075, h, 4, at=(0, h / 2 + .12, 0), r1=.0035).rot('x', -lean).at(at), 'black', node, detail=1, nobox=1, noocc=1, uvk=.4, share=key + 'w')
def lift_eye(s=.05): return [(tube([(0, -.01, -s), (0, s, -s * .9), (0, s * 1.5, 0), (0, s, s * .9), (0, -.01, s)], .014, 5, caps=False), 'paint', 1)]
