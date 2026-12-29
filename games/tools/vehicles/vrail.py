# vrail.py — 철도 부속: 바퀴, 대차, 연결기, 크랭크와 봉, 사다리, 난간
from vkit import *
from vparts import *

G2 = .7535        # 바퀴 가운데 x (표준궤 1435)
def rail_wheel(R, spokes=0, w=.135, hub=.12, crank=0, cw=1.0, n=26, uvk=1.0):
    """바깥이 +x. crank=크랭크 반지름(핀은 +y 쪽)"""
    h = w / 2; o = [(lathe([(R - .06, -h), (R + .026, -h), (R + .028, -h + .016), (R + .006, -h + .036), (R, -h + .05), (R - .004, h - .008), (R - .014, h), (R - .06, h)], n, 'x', sharp=40), 'metal', 0, dict(uvk=.8 * uvk, wear=.9))]
    if spokes:
        o.append((lathe([(R - .06, h - .012), (R - .115, h - .02), (R - .115, -h + .02), (R - .06, -h + .012)], n, 'x', sharp=50), 'loco', 0, dict(uvk=.6)))
        for i in range(spokes):
            a = TAU * (i + .5) / spokes; c, s = math.cos(a), math.sin(a); S = []
            for r, wa, xa in ((hub, .040, .046), (R - .10, .026, .030)): S.append([(xa, r * c - wa * s, r * s + wa * c), (xa, r * c + wa * s, r * s - wa * c), (-xa, r * c + wa * s, r * s - wa * c), (-xa, r * c - wa * s, r * s + wa * c)])
            o.append((orient(loft(S, cap0=False, cap1=False)), 'loco', 0, dict(uvk=.7, nm='sp')))
        o.append((lathe([(0, h + .035), (hub * .7, h + .035), (hub * .9, h + .02), (hub + .02, h - .02), (hub + .02, -h + .02), (hub * .9, -h)], 16, 'x', sharp=50), 'loco', 0, dict(uvk=.8)))
    else: o.append((lathe([(0, h + .02), (hub * .8, h + .02), (hub, h - .005), (hub + .03, h - .045), (R * .70, h - .055), (R - .075, h - .02), (R - .06, h - .01)], n, 'x', sharp=50), 'loco', 0, dict(uvk=.8))); o.append((lathe([(0, -h + .01), (R * .7, -h + .045), (R - .06, -h + .01)], n, 'x'), 'loco', 0, dict(uvk=.4)))
    if crank:
        b = [(z, y) for z, y in ([(math.cos(a) * .135, math.sin(a) * .135) for a in np.linspace(math.pi, TAU, 7)] + [(math.cos(a) * .105, crank + math.sin(a) * .105) for a in np.linspace(0, math.pi, 7)])]; o.append((orient(prism(b, .0, h + .05, 'x', bev=.012)), 'loco', 0, dict(uvk=.7)))
        r1, r0 = R - .10, R * .52; a0 = rad(58); A = [(math.sin(a) * r1, -math.cos(a) * r1) for a in np.linspace(-a0, a0, 11)]; A += [(math.sin(a) * r1 * .62, -r0 * .92 - .02 * math.cos(a * 2)) for a in np.linspace(a0 * .95, -a0 * .95, 5)]; o.append((orient(prism(A, -h + .02, h + .012, 'x', bev=.01)), 'loco', 0, dict(uvk=.7)))
    return o
def axle(v, name, z, R, parts, key, al=0, ar=0, parent='root', x=G2, half=.70):
    v.node(name, (0, R, z), parent, kind='wheel', radius=R)
    for s, a in ((1, al), (-1, ar)):
        for i, p in enumerate(parts):
            ex = dict(p[3]) if len(p) > 3 else {}; uk = ex.pop('uvk', 1.0); nm = ex.pop('nm', None); q = p[0].rot('x', a) if a else p[0]; q = q if s > 0 else q.mx(); v.add(q.at((s * x, R, z)), p[1], name, detail=p[2] if len(p) > 2 else 0, share=f'{key}_{nm or i}', uvk=uk, ref=p[0], **ex)
    v.add(cyl(.075, half * 2, 10, 'x', at=(0, R, z), caps=(0, 0)), 'loco', name, share='axl', uvk=.35, detail=1)
def rod(pins, h, x, w=.045, boss=.085, taper=None):
    """핀들(z,y)을 잇는 봉. 기울어진 막대도 된다"""
    o = []
    for (z0, y0), (z1, y1) in zip(pins[:-1], pins[1:]):
        d = np.array((z1 - z0, y1 - y0)); L = np.linalg.norm(d); d /= L; n = np.array((-d[1], d[0])); h0, h1 = (h, h) if taper is None else taper; P = [np.array((z0, y0)) + d * boss * .7 - n * h0 / 2, np.array((z1, y1)) - d * boss * .7 - n * h1 / 2, np.array((z1, y1)) - d * boss * .7 + n * h1 / 2, np.array((z0, y0)) + d * boss * .7 + n * h0 / 2]; o.append((orient(prism([tuple(p) for p in P], x - w / 2, x + w / 2, 'x', bev=.006)), 'rod', 0, dict(uvk=.7, nm='bar')))
    for z, y in pins: o.append((lathe([(0, -w * .8), (boss, -w * .8), (boss, w * .8), (boss * .55, w * .8), (boss * .5, w * 1.15), (0, w * 1.2)], 12, 'x', at=(x, y, z), sharp=50), 'rod', 0, dict(uvk=.8, nm='boss')))
    return o
def coupler(v, z, s=1, y=.89, node='hull', key='cpl'):
    """주먹식 자동 연결기. s=1 앞, -1 뒤"""
    K = [(-.09, -.02), (.02, -.02), (.10, .05), (.155, .14), (.13, .19), (.06, .16), (.02, .10), (-.03, .10), (-.06, .22), (-.13, .22), (-.15, .10), (-.12, .02)]; m = orient(prism(K, y - .14, y + .14, 'y', bev=.018)); m = m.at((0, 0, 0)) if s > 0 else m.rot('y', 180); v.add(m.at((0, 0, z)), 'metal', node, share=key, uvk=.8); v.add(boxb(-.075, .075, y - .075, y + .075, *sorted((z, z - s * .50)), .012), 'metal', node, share=key + 'sh', uvk=.6); v.add(boxb(-.20, .20, y - .16, y + .16, *sorted((z - s * .40, z - s * .48)), .02), 'loco', node, share=key + 'pl', uvk=.6)
    v.add(tube([(-.62, y + .10, z - s * .30), (-.55, y + .24, z - s * .28), (.0, y + .25, z - s * .22), (.62, y + .22, z - s * .28), (.72, y + .02, z - s * .28)], .013, 5), 'metal', node, detail=1, share=key + 'lv'); v.add(tube(smooth_path([(-.30, y - .05, z - s * .42), (-.32, y - .25, z - s * .22), (-.30, y - .45, z - s * .05)], 3), .028, 6), 'rubber', node, detail=1, share=key + 'hs')
def ladder(v, x0, x1, y0, y1, z, n, node='hull', r=.012, key='lad', axis='x', mat='loco', off=(0, 0, 0)):
    """세로 사다리. axis='x' 는 가로대가 x 방향, 'z' 는 z 방향(x0,x1 이 z 값, z 가 x 값)"""
    f = (lambda a, y: (a, y, z)) if axis == 'x' else (lambda a, y: (z, y, a))
    for a in (x0, x1): v.add(tube([f(a, y0), f(a, y1)], r, 5), mat, node, detail=1, share=key + 's', uvk=.7)
    for i in range(n): y = lerp(y0, y1, (i + .5) / n); v.add(tube([f(x0, y), f(x1, y)], r * .85, 4, caps=False), mat, node, detail=1, share=key + 'r', uvk=.7)
def rail_line(v, pts, posts=(), r=.014, node='hull', mat='loco', key=None, drop=.10, d=(0, 0, 0)):
    """난간. posts: 받침 자리(점 번호 대신 좌표 목록 [(위점, 아래점)…])"""
    v.add(tube([tuple(p) for p in pts], r, 5), mat, node, detail=1, share=key, uvk=.7)
    for a, b in posts: v.add(tube([tuple(a), tuple(b)], r * .8, 4, caps=False), mat, node, detail=1, share=(key + 'p') if key else None, uvk=.7)
def bogie(v, z, wb, R, key, name, wheel_parts, x=.98, y1=.98, half=.70, mat='loco'):
    """막대틀 대차 한 대(축 두 개). z=가운데"""
    for k, s in ((1, 1), (2, -1)): axle(v, f'{name}{k}', z + s * wb / 2, R, wheel_parts, key + 'w', half=half)
    H = wb / 2; T = [(-H - .16, R + .10), (-H + .16, R + .10), (-.34, y1 - .08), (.34, y1 - .08), (H - .16, R + .10), (H + .16, R + .10)]; B = [(-H - .16, R - .10), (-H + .16, R - .10), (-.34, R - .24), (.34, R - .24), (H - .16, R - .10), (H + .16, R - .10)]
    for P, t in ((T, .038), (B, .034)): v.sym(orient(prism([(z + a, b) for a, b in P] + [(z + a, b + t) for a, b in P[::-1]], x - .045, x + .045, 'x')), mat, 'hull', share=key + 'bar%d' % (t > .035), uvk=.7)
    for s in (1, -1):
        v.sym(boxb(x - .07, x + .085, R - .115, R + .10, z + s * H - .115, z + s * H + .115, .02), mat, 'hull', share=key + 'jb', uvk=.9); v.sym(boxb(x + .085, x + .10, R - .07, R + .05, z + s * H - .07, z + s * H + .07, .006), mat, 'hull', share=key + 'jl', detail=1, uvk=.8)
        v.sym(cyl(.10, y1 - R + .10, 9, at=(x, (y1 + R) / 2 - .16, z + s * .17), caps=(0, 0)), 'spring', 'hull', share=key + 'sp', uvk=.7, detail=1); v.sym(boxb(x - .035, x + .035, R - .20, y1 - .08, z + s * .30 - .03, z + s * .30 + .03), mat, 'hull', share=key + 'col', detail=1, uvk=.6)
    v.add(boxb(-x - .06, x + .06, y1 - .10, y1 + .08, z - .20, z + .20, .02), mat, 'hull', share=key + 'bol', uvk=.45); v.add(cyl(.18, .14, 12, at=(0, y1 + .10, z)), mat, 'hull', detail=2, share=key + 'piv', uvk=.4)
    for s in (1, -1): v.sym(boxb(x - .20, x - .12, R - .05, R + .12, z + s * (H - R - .10), z + s * (H - R - .02), .01), 'metal', 'hull', share=key + 'brk', detail=2, uvk=.5)
