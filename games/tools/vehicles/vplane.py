# vplane.py — 비행기 부속: 날개꼴, 날개와 꼬리, 동체 단면, 프로펠러, 별 모양 엔진, 바퀴다리, 조종사, 표지
# 좌표: x 왼쪽 +, y 위, z 앞 +. 원점 = 몸통 가운데
from vkit import *
from vparts import *

def foil(t=.12, n=7, cam=.018, xc=.4):
    """단위 시위 날개꼴 (s 앞→뒤 0..1, h). 뒷전에서 시작해 윗면 → 앞전 → 아랫면"""
    s = [(1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]; yt = lambda x: 5 * t * (.2969 * math.sqrt(max(x, 0)) - .126 * x - .3516 * x ** 2 + .2843 * x ** 3 - .1036 * x ** 4)
    yc = lambda x: cam / xc ** 2 * (2 * xc * x - x * x) if x < xc else cam / (1 - xc) ** 2 * (1 - 2 * xc + 2 * xc * x - x * x)
    return [(x, yc(x) + yt(x)) for x in s[::-1]] + [(x, yc(x) - yt(x)) for x in s[1:-1]]
def _st(st, b):
    """구간 사이를 이어 (b, y, 앞전 z, 시위, 두께, 비틀림) 을 얻는다"""
    if b <= st[0][0]: return st[0]
    for a, c in zip(st, st[1:]):
        if b <= c[0]: k = (b - a[0]) / (c[0] - a[0] + 1e-9); return tuple(lerp(p, q, k) for p, q in zip(a, c))
    return st[-1]
def _pt(q, s, h, side, vert):
    b, y, zle, c, t, tw = q; a = rad(tw); dz, dy = -s * c + .25 * c, h * c; z = zle - .25 * c + dz * math.cos(a) - dy * math.sin(a); d = dy * math.cos(a) + dz * math.sin(a); return (y + d, b, z) if vert else (side * b, y + d, z)
def wing(st, side=1, n=7, cam=.018, vert=False):
    """st = [(폭 방향 자리, 높이(수직꼬리면 x), 앞전 z, 시위, 두께비, 비틀림°)]"""
    return orient(loft([[_pt(q, s, h, side, vert) for s, h in foil(q[4], n, cam)] for q in st]))
def tip(q, db, dz=0.0, dy=0.0, k=((.35, .985), (.70, .90), (.90, .74), (1.0, .50))):
    """둥근 날개 끝: 끝 단면 뒤에 점점 작아지는 단면을 붙인다"""
    b, y, z, c, t, tw = q; return [(b + db * a, y + dy * a, z - c * (1 - e) * (.42 + dz), c * e, t * (1 - .35 * a), tw) for a, e in k]
def wpt(st, b, s, up=1, side=1, cam=.018, vert=False, off=.001):
    q = _st(st, b); f = foil(q[4], 24, cam); u = f[:25][::-1] if up > 0 else [f[24]] + f[25:] + [f[0]]; h = np.interp(s, [p[0] for p in u], [p[1] for p in u]) + up * off; return _pt(q, s, h, side, vert)
def wline(v, st, pts, side=1, cam=.018, vert=False, w=.012, d=.006, both=True):
    """날개 면을 따라가는 이음선. pts = [(폭 자리, 시위 비율), …]"""
    for up in ((1, -1) if both else (1,)):
        P = []
        for (b0, s0), (b1, s1) in zip(pts, pts[1:]): n = max(2, int(max(abs(b1 - b0) / .35, abs(s1 - s0) / .08))); P += [wpt(st, lerp(b0, b1, i / n), lerp(s0, s1, i / n), up, side, cam, vert) for i in range(n + (1 if (b1, s1) == pts[-1] else 0))]
        v.seams.append((P, w, d, 'line'))

def sec(z, yt, yb, w, ym=None, pt=2.2, pb=2.3, n=20):
    """동체 단면: 위·아래 높이와 반폭이 다른 둥근 네모"""
    ym = (yt + yb) / 2 if ym is None else ym; o = []
    for i in range(n): a = TAU * i / n + math.pi / n; c, s = math.cos(a), math.sin(a); p = pt if s >= 0 else pb; o.append((w * math.copysign(abs(c) ** (2 / p), c), ym + (yt - ym if s >= 0 else ym - yb) * math.copysign(abs(s) ** (2 / p), s), z))
    return o
def body(rows, n=20, **k): return orient(loft([sec(*r[:4], *r[4:], n=n) if len(r) > 4 else sec(*r, n=n, **k) for r in rows]))

def prop(v, name, at, D, blades=4, W=.26, hub=None, node='hull', tw=(62, 22), square=False, tipc='yellow', mat='black', k=1.0, key='pb', cuff=False, spin_n=18, hubmat='alu'):
    """프로펠러: 날(비틀림)과 끝의 노란 띠. hub=(정면 덮개 윤곽 [(r,z)…]) 또는 None"""
    x, y, z = at; v.node(name, at, node, kind='spin', axis='z', k=k, disc=D / 2); v.node(name + '_b', at, name); R = D / 2; S = []
    ts = (.07, .16, .30, .50, .72, .90) if not square else (.07, .16, .30, .55, .80, .90)
    def ring_(t):
        w = W * (np.interp(t, (0, .10, .22, .45, .70, .88, 1.0), (.34, .42, .82, 1.0, .96, .78, .50) if not square else (.34, .42, .80, .96, 1.0, .98, .95))); th = np.interp(t, (0, .1, .25, .6, 1), (.40, .36, .16, .075, .05)) * W * (1.25 if cuff and t < .35 else 1); a = rad(np.interp(t, (0, .25, 1), (tw[0], tw[0] * .8, tw[1]))); L = [(-.5, 0), (-.25, .5), (.12, .5), (.5, .08), (.5, -.08), (.12, -.38), (-.25, -.38)]; return [(p * w * math.cos(a) - q * th * math.sin(a), t * R, p * w * math.sin(a) + q * th * math.cos(a)) for p, q in L]
    b1 = orient(loft([ring_(t) for t in ts])); b2 = orient(loft([ring_(t) for t in ((.90, .955, 1.0) if square else (.90, .955, .985, 1.0))]))
    if not square: b2 = b2.fn(lambda px, py, pz: (px * (1 - max(0, (py / R - .90) / .10) ** 3 * .45), py, pz * (1 - max(0, (py / R - .90) / .10) ** 3 * .45)))
    for i in range(blades): q = lambda m: m.rot('z', 360 / blades * i + 12).at(at); v.add(q(b1), mat, name + '_b', share=key, uvk=.7, ref=b1, smooth=60); v.add(q(b2), tipc, name + '_b', share=key + 't', uvk=.7, ref=b2, smooth=60)
    if hub: v.add(lathe(hub[::-1] if hub[0][1] > hub[-1][1] else hub, spin_n, 'z', at=at, sharp=60), hubmat, name, uvk=.9)
    else:
        v.add(lathe([(0, .30), (.05, .295), (.065, .26), (.065, .13), (.10, .10), (.115, .04), (.115, -.10), (.0, -.12)][::-1], 12, 'z', at=at, sharp=50), 'metal', name, uvk=.7, share=key + 'h')
        for i in range(blades): v.add(cyl(.05 * D / 3.5, D * .055, 8, 'y').at((0, D * .045, 0)).rot('z', 360 / blades * i + 12).at(at), 'metal', name, share=key + 'c', detail=1)
def radial(v, at, R, n=9, node='hull', rows=1, key='rad'):
    """카울 안의 별 모양 엔진: 어두운 바탕판, 실린더, 앞 덮개"""
    x, y, z = at; v.add(cyl(R, .02, 20, 'z', at=(x, y, z - .30)), 'dark', node, share=key + 'b', uvk=.3)
    cy_ = lathe([(.062, 0), (.078, .01), (.078, .10), (.070, .11), (.070, .16), (.0, .17)], 8, sharp=40).scale(R / .52)
    for i in range(n): a = 360 / n * i; v.add(cy_.at((0, R * .42, 0)).rot('z', a).at((x, y, z - .14)), 'metal', node, share=key + 'c', detail=0, uvk=.8, louver=.018, along='y') if 0 else v.add(cy_.at((0, R * .42, 0)).rot('z', a).at((x, y, z - .14)), 'metal', node, share=key + 'c', uvk=.8, color=(70, 68, 64)); v.add(tube([(.03, R * .40, .06), (.035, R * .85, .06)], .012, 4).rot('z', a).at((x, y, z - .14)), 'black', node, share=key + 'p', detail=1, uvk=.6)
    v.add(lathe([(R * .46, -.22), (R * .44, -.02), (R * .34, .08), (R * .20, .13), (0, .14)], 16, 'z', at=at, sharp=50), 'metal', node, share=key + 'g', uvk=.7, color=(92, 94, 96))
def cowl(R, z0, z1, lip=.07, n=26, r1=None, rin=None):
    """엔진 덮개: 앞 가장자리가 둥글고 속이 빈 통 (z0 앞, z1 뒤)"""
    r1 = r1 or R; rin = rin or R * .80; L = z0 - z1; return lathe([(R * .93, -L * .92), (rin + .01, -.22), (rin, -.10), (rin + lip * .35, -.02), (rin + lip * .9, 0), (R - lip * .45, -.035), (R - lip * .1, -.13), (R, -L * .35), (lerp(R, r1, .5), -L * .7), (r1, -L)][::-1], n, 'z', at=(0, 0, z0), sharp=70)

def leg(v, name, top, wheel_at, r=.34, w=.20, door=None, key='gw', node='gear', holes=8, twin=0, fork=None, x_out=1):
    """접히는 바퀴다리: 완충 기둥, 버팀대, 바퀴, 문짝"""
    T, C = np.array(top, float), np.array(wheel_at, float); s = 1 if C[0] >= 0 else -1; ax = C + (-s * (w * .5 + .06) * x_out, 0, 0) if not fork else C; mid = lerp(T, np.array((ax[0], C[1] + r * .9, C[2])), .62)
    v.add(tube([tuple(T), tuple(mid)], r * .19, 9), 'metal', node, share=key + 'l%d' % (s if not fork else 0), uvk=.8, color=(150, 152, 152)); low = (ax[0], C[1] + (r * 1.12 if fork else 0), C[2]); v.add(tube([tuple(mid), low], r * .125, 8), 'metal', node, share=key + 'm%d' % (s if not fork else 0), uvk=.8, color=(196, 198, 200)); m2 = lerp(T, C, .45); v.add(tube([tuple(lerp(T, mid, .72) + (0, 0, .06)), tuple(m2 + (0, 0, .24 * r / .34)), tuple(np.array(low) * (1, 0, 1) + (0, C[1] + r * .5 if not fork else low[1], .06))], .014, 4), 'metal', node, detail=1, share=key + 's%d' % (s if not fork else 0))
    for dx in ((0,) if not twin else (-twin / 2, twin / 2)): put(v, key, [(tyre(r, w, r * .58, 22, 'plain'), 'rubber', 0, dict(tread='road', R=r, w=w)), (lathe([(0, -w * .16), (r * .16, -w * .2), (r * .2, -w * .12), (r * .52, -w * .05), (r * .6, -w * .34), (r * .6, w * .34), (r * .52, w * .05), (r * .2, w * .12), (r * .16, w * .2), (0, w * .16)], 18, 'x', sharp=40), 'alu', 0, dict(holes=holes, R=r * .6, hr=.62, hs=.14))], tuple(C + (dx, 0, 0)), node)
    if fork: v.add(tube([low, (C[0] + fork, C[1] + r * .85, C[2]), (C[0] + fork, C[1], C[2])], r * .10, 6), 'metal', node, detail=1); v.add(tube([low, (C[0] - fork, C[1] + r * .85, C[2]), (C[0] - fork, C[1], C[2])], r * .10, 6), 'metal', node, detail=1)
    else: v.add(tube([tuple(ax), tuple(C)], r * .11, 7), 'metal', node, detail=1, share=key + 'a%d' % s)
    if door: v.add(door[0], door[1], node, share=door[2] if len(door) > 2 else None, uvk=.7)

def pilot(v, at, node='hull', s=1.0, key='pl', col=(74, 70, 52)):
    """앉은 조종사 윗몸(가죽 모자와 보안경)"""
    put(v, key, [(lathe([(0, -.34), (.17, -.33), (.185, -.10), (.175, .06), (.11, .15), (.06, .18), (.055, .22), (0, .23)], 10, sharp=60).scale(1, 1, .72), 'canvas', 0, dict(color=col, uvk=.6)), (lathe([(0, -.13), (.055, -.12), (.082, -.06), (.095, .02), (.088, .08), (.05, .118), (0, .128)], 10, sharp=80).scale(1, 1, 1.12).at((0, .33, .01)), 'leather', 0, dict(uvk=.7)), (boxb(-.075, .075, .33, .375, .085, .118, .012), 'glass', 1), (boxb(-.045, .045, .235, .31, .07, .105, .02), 'leather', 1, dict(color=(152, 116, 90))), (tube([(-.17, .05, .02), (-.22, -.18, .14), (-.10, -.24, .38)], .05, 6), 'canvas', 1, dict(color=col, uvk=.5)), (tube([(.17, .05, .02), (.22, -.18, .14), (.10, -.24, .38)], .05, 6), 'canvas', 1, dict(color=col, uvk=.5))], at, node, s=s)

def rocket(L=1.78, r=.064):
    """5인치 로켓탄"""
    return [(lathe([(0, L / 2), (r * .35, L / 2 - .05), (r * .8, L / 2 - .20), (r, L / 2 - .34), (r, L / 2 - .46), (r * .66, L / 2 - .50), (r * .66, -L / 2 + .02), (r * .5, -L / 2), (0, -L / 2)][::-1], 8, 'z', sharp=60), 'paint', 0, dict(color=(118, 116, 84), uvk=.6))] + [(orient(prism([(-L / 2 + .28, r * .6), (-L / 2 + .18, r * 2.3), (-L / 2 + .02, r * 2.3), (-L / 2 + .02, r * .6)], -.003, .003, 'x')).rot('z', 45 + 90 * i), 'paint', 1, dict(color=(118, 116, 84), uvk=.6)) for i in range(4)]
def bomb(L=1.5, r=.18, col=(84, 86, 58)):
    return [(lathe([(0, L * .5), (r * .3, L * .49), (r * .75, L * .40), (r, L * .24), (r, -L * .10), (r * .7, -L * .30), (r * .3, -L * .42), (0, -L * .43)][::-1], 12, 'z', sharp=70), 'paint', 0, dict(color=col, uvk=.7))] + [(orient(prism([(-L * .24, r * .7), (-L * .36, r * 1.05), (-L * .5, r * 1.05), (-L * .5, r * .25), (-L * .40, r * .2)], -.004, .004, 'x')).rot('z', 45 + 90 * i), 'paint', 1, dict(color=col, uvk=.7)) for i in range(4)]
def tank(L=2.7, r=.33, mat='alu', col=None):
    return [(lathe([(0, L * .5), (r * .32, L * .485), (r * .68, L * .41), (r * .93, L * .27), (r, L * .10), (r * .97, -L * .06), (r * .78, -L * .24), (r * .45, -L * .39), (r * .15, -L * .48), (0, -L * .5)][::-1], 14, 'z', sharp=80), mat, 0, dict(uvk=.6, **({'color': col} if col else {}))), (torus(r * 1.0, .010, 18, 4, 'z').at((0, 0, L * .08)), mat, 1, dict(uvk=.4, **({'color': col} if col else {})))]
