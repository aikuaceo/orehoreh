"""농촌: 초가(ㅡ자·ㄱ자·불탄 집·부서진 집), 기와집, 헛간, 흙담·돌담·싸리울, 장독대, 볏가리, 우물, 달구지, 나룻배 → kit/farm.json"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from geo import *
WD = (.62, .55, .48); CL = (1.0, .97, .92); TH = (.95, .93, .90); PA = (1.0, .97, .90)
def thatch(g, cx, cz, L, W, ey, H, seed=0, tint=TH, hole=None, th=.30, rope=True, yaw=0):
    """둥근 우진각 초가지붕. L×W 처마 바깥 치수, ey 처마 높이, H 지붕 높이. hole=(각도칸 범위, 반지름 범위)"""
    g.push(cx, 0, cz, yaw); a, b = L / 2, W / 2; rl = max(.1, a - b * .92); NS, NR = 40, 7; w8 = lambda x, z: nz(x * .7 + seed, z * .7, seed) 
    per = []
    for i in range(NS + 1):
        t = i / NS * 6.28318; c, sn = math.cos(t), math.sin(t); k = (abs(c) ** 3.2 + abs(sn) ** 3.2) ** (-1 / 3.2); per.append((a * c * k, -b * sn * k))
    def P(i, r):
        x1, z1 = per[i]; x0 = max(-rl, min(rl, x1 * .62)); x = lerp(x0, x1, r); z = z1 * r; y = ey + H * (1 - r ** 1.65) + .07 * w8(x, z) + .03 * nz(x * 2.6, z * 2.6, seed + 4); return Vector((x, y - (.05 * abs(nz(i * .9, seed)) if r > .97 else 0), z))
    isH = (lambda i, j: hole and hole[0] <= i % NS < hole[1] and hole[2] <= j < hole[3]) ; rr = [0, .16, .34, .52, .70, .86, 1.0]; g.set('thatch', tint, True); base = {}
    N = lambda i, r: (P((i + 1) % NS, r) - P((i - 1) % NS, r)).cross(P(i % NS, min(1, r + .04)) - P(i % NS, max(0, r - .04)))
    def V(i, j):
        if (i, j) not in base:
            q = P(i % NS if i < NS else 0, rr[j]) if i < NS else P(0, rr[j]); n = N(i, max(.06, rr[j])); n = n if n.y > 0 else -n; col = g.col; f = 1 + .22 * nz(i * .5, j * .8, seed); g.col = tuple(c * f * (.82 if j == NR - 1 else 1) for c in tint); base[i, j] = g.v(q, n.normalized(), rr[j] * (W / 2 + H * .4), i / NS * (L + W) * 1.55); g.col = col
        return base[i, j]
    for i in range(NS):
        for j in range(NR - 1):
            if isH(i, j): continue
            A, B, C, D = V(i, j), V(i, j + 1), V(i + 1, j + 1), V(i + 1, j); g.tri(A, B, C); g.tri(A, C, D)
    # 처마 두께와 아랫면
    for i in range(NS):
        if isH(i, NR - 2): continue
        p, q = P(i, 1), P((i + 1) % NS, 1); d = Vector((0, -th * (1 + .25 * nz(i * .7, seed + 9)), 0)); d2 = Vector((0, -th * (1 + .25 * nz((i + 1) * .7, seed + 9)), 0)); ip, iq = p * .955, q * .955; ip.y, iq.y = p.y, q.y; g.set('thatch', tuple(c * .62 for c in tint)); g.quad(ip + d, iq + d2, q, p, True, ns=[Vector((p.x, .1, p.z)).normalized()] * 2 + [Vector((p.x, 1.2 * b, p.z)).normalized()] * 2); g.set('thatch', tuple(c * .4 for c in tint)); m = lambda v, k: Vector((v.x * k, ey - th + .16, v.z * k)); g.quad(m(ip, .70), m(iq, .70), iq + d2, ip + d, True)
    if hole:  # 드러난 서까래
        g.set('wood', (.34, .31, .29))
        for i in range(hole[0] - 1, hole[1] + 1): p, q = P(i % NS, .05), P(i % NS, .98 if g.r.random() < .6 else g.r.uniform(.4, .8)); g.tube([p - Vector((0, .16, 0)), q - Vector((0, .14, 0))], .055, 5, wob=.2)
    # 용마름과 새끼줄
    g.set('straw', (.95, .92, .82), False); y0 = ey + H + .05
    def ridge(u, v): x = (u * 2 - 1) * (rl * .95); a2 = (v - .5) * 2.6; return (x, y0 - .16 + .20 * math.cos(a2) + .03 * math.sin(x * 9) * math.cos(a2) + .06 * w8(x, 0), .30 * math.sin(a2) * (1 + .1 * math.sin(x * 11)))
    if not hole or hole[2] > 1: g.sheet(ridge, 16, 5, lambda u, v, p: (p.z + p.x * .6, p.x * .8), flip=True)
    if rope:
        g.set('straw', (.52, .48, .40), False); st = lambda p, q, w=.030: g.rib(p, q, w, (((p[0] + q[0]) / 2) * .5, 1.6, ((p[2] + q[2]) / 2) * .9))
        for i in range(0, NS, 3):
            if hole and hole[0] - 2 <= i <= hole[1] + 1: continue
            Q = [P(i, r) + Vector((0, .025, 0)) for r in (.12, .45, .75, 1.0)]; [st(Q[k], Q[k + 1]) for k in range(3)]; st(Q[3], Q[3] - Vector((0, th * .9, 0)))
        for r in (.42, .72, .95):
            for i in range(0, NS):
                if hole and hole[0] - 1 <= i <= hole[1]: continue
                st(P(i, r) + Vector((0, .022, 0)), P((i + 1) % NS, r) + Vector((0, .022, 0)), .024)
    g.pop()
def door(g, x, y, z, w, h, bars=5, hb=4, open_=0, paper=PA, torn=False):
    """띠살문: 종이 바탕 + 살"""
    g.push(x, y, z, open_); fr = .055; g.set('wood', WD, False); [g.bar(sx * (w / 2 - fr / 2), 0, .03, fr, h) for sx in (-1, 1)]; [g.bar(0, yy, .032, w, fr) for yy in (0, h - fr)]; g.set('paper', paper, True)
    if torn: r = g.r; g.slab([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], [jag(r, r.uniform(-.1, .1), h * .55, w * .22, h * .16, 8)], lambda u, v, q: (u, v, 0), 0, 'paper', cf=paper, grid=0)
    else: g.quad((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0))
    g.set('wood', WD, False); [g.bar(-w / 2 + w * (k + 1) / (bars + 1), 0, .012, .017, h) for k in range(bars)]; ys = [h * .12, h * .16, h * .46, h * .50, h * .54, h * .84, h * .88]; [g.bar(0, yy, .015, w, .015) for yy in ys[:hb + 3]]; g.pop()
def wallpanel(g, x0, x1, y0, h, z, yaw=0, openings=(), th=.14, broken=None, lay='clay', col=CL, stub=None):
    """기둥 사이 흙벽. openings=[(x, y, w, h)], broken=[구멍 목록], stub=무너진 윗변 함수"""
    holes = [[(a - w / 2, b), (a + w / 2, b), (a + w / 2, b + hh), (a - w / 2, b + hh)] for a, b, w, hh in openings] + list(broken or [])
    out = [(x0, 0), (x1, 0)] + (brokentop(g.r, x0, x1, stub) if stub else [(x1, h), (x0, h)]); g.push(0, y0, 0, yaw); g.set(lay, col, True); g.slab(out, holes, lambda u, v, w: (u, v, z - w), th, lay, lay, 'soil' if broken or stub else lay, col, tuple(c * .8 for c in col), tuple(c * .9 for c in col), grid=1.3, uo=x0 * .3 + z); g.pop()
def house(name, seed, kan=3, kw=2.35, D=3.5, burnt=False, hole=None, holes=False, wing=False, tiled=False, H=1.75):
    g = G(name, seed); r = g.r; L = kan * kw; by = .32; wh = 2.12; dk = .22 if burnt else 1; W = tuple(c * dk for c in WD); C = tuple(c * (.5 if burnt else 1) for c in CL)
    # 기단: 막돌과 다진 흙
    for k in range(int(L / .42) + 4):
        x = -L / 2 - .55 + k * .42; [(g.set('fieldstone', g.vary((.95, .92, .88), .2), True), g.box(x + r.uniform(-.04, .04), -.12, z, .42, by + .12 + r.uniform(-.05, .02), .34, None, .03, 'tsew')) for z in (D / 2 + .62,)]
    for k in range(int((D + 1.2) / .42) + 1): [(g.set('fieldstone', g.vary((.95, .92, .88), .2)), g.box(x, -.12, -D / 2 - .35 + k * .42, .34, by + .12 + r.uniform(-.05, .02), .42, None, .03, 'tsew')) for x in (-L / 2 - .52, L / 2 + .52)]
    g.set('soil', (1.05, 1.0, .95) if not burnt else (.4, .38, .36), True); g.quad((-L / 2 - .5, by - .02, D / 2 + .6), (L / 2 + .5, by - .02, D / 2 + .6), (L / 2 + .5, by - .02, -D / 2 - .4), (-L / 2 - .5, by - .02, -D / 2 - .4))
    # 기둥·도리·서까래
    zf, zb = D / 2, -D / 2; xs = [-L / 2 + i * kw for i in range(kan + 1)]
    for i, x in enumerate(xs):
        for z in (zf, zb):
            hh = wh if not burnt else wh * r.choice([1, .95, .5, .8, 1]); g.set('stone', (.9, .9, .88)); g.box(x, by - .05, z, .34, .12, .34, None, .02); g.set('wood', g.vary(W, .15)); g.box(x, by + .06, z, .165, hh - .06, .165, 'y', .006)
    if not burnt:
        for z in (zf, zb): g.set('wood', W); g.box(0, by + wh, z, L + .5, .17, .15, 'x', .004); g.box(0, by + wh - .30, z + (.02 if z > 0 else -.02), L, .10, .12, 'x', .003)
    # 벽과 문
    if burnt:
        for i in range(kan):
            for z in (zf, zb): h0 = r.uniform(.5, 1.7); s0 = r.uniform(-.5, .5); wallpanel(g, xs[i] + .08, xs[i + 1] - .08, by, wh, z + .06, 0, [], stub=lambda x, h0=h0, s0=s0, m=(xs[i] + xs[i + 1]) / 2: max(.15, h0 + (x - m) * s0), col=C)
        for sx, x in ((-1, xs[0]), (1, xs[-1])): h0 = r.uniform(1.0, 1.9); wallpanel(g, zb + .08, zf - .08, by, wh, 0 + sx * -x * 0 + .06 - abs(x) * 0, 0, [], stub=lambda q, h0=h0: h0 + q * .3, col=C) if False else None
        for x in (xs[0], xs[-1], xs[1]):
            h0 = r.uniform(.8, 2.); g.push(x, 0, 0, 1.5708); wallpanel(g, zb + .08, zf - .08, by, wh, .07, 0, [], stub=lambda q, h0=h0: h0 + q * .25, col=C); g.pop()
        g.set('wood', (.16, .15, .15))
        for k in range(16): x = r.uniform(-L / 2, L / 2); a = r.uniform(-.5, .5); z = r.uniform(-1, 1.6); ln = r.uniform(1.6, 3.2); y0 = by + r.uniform(.05, .3); up = r.choice([.1, .2, 1.1, 1.6]); g.tube([(x, y0, z), (x + ln * math.sin(a), y0 + up, z - ln * math.cos(a) * r.choice([1, .7, -.6]))], .06, 6, wob=.3)
        for k in range(3): x = xs[k]; g.box(x + .5, by + .3 + r.uniform(0, .3), r.uniform(-.6, .8), 2.6, .15, .14, 'x', .01)
        def ash(u, v): x, z = (u * 2 - 1) * (L / 2 + .3), (v * 2 - 1) * (D / 2 + .5); e = max(0, 1 - max(abs(u * 2 - 1), abs(v * 2 - 1)) ** 4); return (x, by - .06 + e * (.24 + .30 * abs(fbm(x * .9, z * .9, seed))), z)
        g.set('thatch', (.16, .15, .15), True); g.sheet(ash, 16, 10, lambda u, v, p: (p.x, p.z), flip=True); g.set('thatch', (.55, .5, .42)); 
        for k in range(26): x, z = r.uniform(-L / 2 - 1, L / 2 + 1), r.uniform(-D / 2 - .8, D / 2 + 1.4); g.chunk(x, .06, z, (r.uniform(.06, .22), .05, r.uniform(.06, .2)), .3, 8)
        g.pts['fire'] = (0, 1.0, 0); g.cover = [(-L * .3, zb - .55, math.pi, 'wall', 1.1), (L * .3, zf - .6, math.pi, 'wall', 1.0)]; g.opt = {'dist': 1.8, 'rays': 32}; return g
    kit = 0 if not wing else kan - 1
    for i in range(kan):
        a, b = xs[i] + .08, xs[i + 1] - .08; m = (a + b) / 2; br = [jag(r, m + r.uniform(-.3, .3), r.uniform(1.0, 1.4), r.uniform(.35, .55), r.uniform(.3, .5))] if holes and r.random() < .55 else []
        if i == kit: wallpanel(g, a, b, by, wh, zf + .05, 0, [(m, 0.02, 1.0, 1.75)], broken=[]); g.set('plankdk', (.8, .75, .7)); [g.box(m - .5 + .125 + .25 * q, by + .04, zf - .02, .24, 1.7, .03, 'y', .003) for q in range(4)]; g.set('wood', W); [g.box(m, by + yy, zf + .015, .96, .06, .03, 'x') for yy in (.35, 1.4)]
        else: wallpanel(g, a, b, by, wh, zf + .05, 0, [(m, .34, 1.06, 1.42)], broken=[]); g.set('wood', W); [g.box(m + sx * .56, by + .30, zf + .06, .08, 1.52, .06, 'y') for sx in (-1, 1)]; g.box(m, by + 1.76, zf + .06, 1.2, .08, .06, 'x'); g.box(m, by + .27, zf + .06, 1.2, .08, .07, 'x'); [door(g, m + sx * .265, by + .35, zf - .01, .52, 1.40, 4, torn=holes and r.random() < .6) for sx in (-1, 1)]
        wallpanel(g, a, b, by, wh, zb + .07, 0, [(m, 1.05, .5, .42)] if i % 2 else [], broken=br); 
        if i % 2: door(g, m, by + 1.05, zb - .02, .5, .42, 3, 1)
        g.set('soil', (.10, .09, .08), False); g.quad((a, by + .01, zb + .1), (a, by + .01, zf - .1), (b, by + .01, zf - .1), (b, by + .01, zb + .1))
    for sx, x in ((-1, xs[0]), (1, xs[-1])): g.push(x, 0, 0, 1.5708 * sx); wallpanel(g, -D / 2 + .08, D / 2 - .08, by, wh, .07, 0, [(0, 1.2, .55, .4)] if sx > 0 else [], broken=[jag(r, r.uniform(-.6, .6), 1.2, .6, .5)] if holes and sx < 0 else []); g.set('wood', W); g.box(0, by + 1.02, .08, D - .1, .09, .05, 'x', .003); g.pop()
    # 툇마루
    g.set('plank', (.92, .85, .76), True); x0 = xs[0 if kit else 1] + .1; x1 = xs[-1 if not kit else kit] - .02; n = 4; [g.box((x0 + x1) / 2, by + .30, zf + .16 + q * .135, x1 - x0, .045, .13, 'x', .003) for q in range(n)]; g.set('wood', W); [g.box(x, by - .02, zf + .58, .10, .33, .10, 'y') for x in (x0 + .1, (x0 + x1) / 2, x1 - .1)]; g.set('stone', (.95, .95, .92)); g.box((x0 + x1) / 2 + .6, by - .06, zf + .95, .8, .20, .34, None, .03)
    # 지붕 아래 서까래 끝
    g.set('wood', W, False)
    for k in range(int(L / .62) + 3): x = -L / 2 - .4 + k * .62; ze = (D / 2 + .975) * max(0, 1 - (abs(x) / (L / 2 + .975)) ** 3.2) ** (1 / 3.2) * .90; ze > D / 2 + .1 and [g.tube([(x, by + wh + .30, sz * (D / 2 - .2)), (x, by + wh + .30 - .36 * (ze - D / 2 + .2), sz * ze)], .05, 4, True) for sz in (-1, 1)]
    if tiled: giwa(g, L + 2.1, D + 2.1, by + wh + .06, 1.55, seed, hole)
    else: thatch(g, 0, 0, L + 1.95, D + 1.95, by + wh + .20, H, seed, hole=hole)
    g.cover = [(-L / 2 - .55, D * .1, math.pi, 'wall', 1.9), (L / 2 + .55, D * .1, math.pi, 'wall', 1.9), (-L * .28, -D / 2 - .7, math.pi, 'wall', 1.9), (L * .28, -D / 2 - .7, math.pi, 'wall', 1.9)]; g.pts.update({'smoke': (0, by + wh + H, 0)}); g.opt = {'dist': 2.4, 'rays': 36, 'tess': 1.3}; return g
def giwa(g, L, W, ey, H, seed, hole=None, hip=True):
    """기와 팔작/우진각 지붕: 처마가 들리고 물매가 오목하다"""
    a, b = L / 2, W / 2; rl = a - b * .62; C = (.88, .85, .82); r = g.r; ups = lambda x, z: .30 * (max(0, abs(x) / a) ** 4) * (max(0, abs(z) / b) ** 2)
    def side(sz, u, v): x1 = (u * 2 - 1) * a; x0 = (u * 2 - 1) * rl; x = lerp(x1, x0, v); z = sz * b * (1 - v); y = ey + H * (.72 * v + .28 * v * v) + ups(x1, sz * b) * (1 - v) ** 2; return Vector((x, y, z))
    def end(sx, u, v): z1 = (u * 2 - 1) * b; z = lerp(z1, 0, v); x = sx * lerp(a, rl, v); y = ey + H * (.72 * v + .28 * v * v) + ups(a, z1) * (1 - v) ** 2; return Vector((x, y, z))
    g.set('tile', C, True); nh = lambda u, v: hole and hole[0] < u < hole[1] and hole[2] < v < hole[3]
    for sz in (1, -1):
        fl = sz < 0
        if hole and sz == 1:
            NU, NV = 22, 7; q = lambda i, j: side(sz, i / NU, j / NV)
            for i in range(NU):
                for j in range(NV):
                    if nh((i + .5) / NU, (j + .5) / NV): continue
                    A, B, D, E = q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1); g.quad(A, B, D, E, uo=0) if False else None; n = (B - A).cross(E - A).normalized(); ids = [g.v(p, n, p.x, p.z * 1.15) for p in (A, B, D, E)]; g.tri(ids[0], ids[1], ids[2]); g.tri(ids[0], ids[2], ids[3])
            g.set('wood', (.5, .45, .4)); 
            for k in range(8): u = lerp(hole[0] - .03, hole[1] + .03, k / 7); p, q2 = side(1, u, .02), side(1, u, .98 if r.random() < .7 else r.uniform(.3, .6)); g.tube([p - Vector((0, .13, 0)), q2 - Vector((0, .13, 0))], .055, 5)
            g.set('tile', C)
        else: g.sheet(lambda u, v: side(sz, u, v), 14, 6, lambda u, v, p: (p.x, p.z * 1.15), flip=fl)
    for sx in (1, -1): g.sheet(lambda u, v: end(sx, u, v), 8, 6, lambda u, v, p: (p.z, p.x * 1.15), flip=sx > 0)
    # 처마 아랫면·두께
    for sz in (1, -1):
        for i in range(12): A, B = side(sz, i / 12, 0), side(sz, (i + 1) / 12, 0); d = Vector((0, -.13, 0)); g.set('tile', tuple(c * .8 for c in C)); g.quad(*( (A + d, B + d, B, A) if sz > 0 else (B + d, A + d, A, B))); g.set('wood', (.42, .38, .34)); iA, iB = Vector((A.x * .8, ey - .02, A.z * .72)), Vector((B.x * .8, ey - .02, B.z * .72)); g.quad(*((iA, iB, B + d, A + d) if sz > 0 else (iB, iA, A + d, B + d)))
    for sx in (1, -1):
        for i in range(6): A, B = end(sx, i / 6, 0), end(sx, (i + 1) / 6, 0); d = Vector((0, -.13, 0)); g.set('tile', tuple(c * .8 for c in C)); g.quad(*((B + d, A + d, A, B) if sx > 0 else (A + d, B + d, B, A))); g.set('wood', (.42, .38, .34)); iA, iB = Vector((A.x * .8, ey - .02, A.z * .72)), Vector((B.x * .8, ey - .02, B.z * .72)); g.quad(*((iB, iA, A + d, B + d) if sx > 0 else (iA, iB, B + d, A + d)))
    # 수키와 골(가까이서 도드라지는 줄), 용마루·내림마루
    g.set('tile', tuple(c * 1.06 for c in C), False)
    for sz in (1, -1):
        n = int(L / .34)
        for k in range(1, n):
            u = k / n
            if hole and sz == 1 and hole[0] - .02 < u < hole[1] + .02: continue
            Q = [side(sz, u, v) for v in (0, .45, 1)]; w = .075; b0 = [[g.v(q + Vector((dx, dy, 0)), nn, q.z * 1.15, dx) for dx, dy, nn in ((-w, .0, (-.8, .6, 0)), (0, .07, (0, 1, 0)), (w, .0, (.8, .6, 0)))] for q in Q]
            for a0, a1 in ((0, 1), (1, 2)):
                for e in (0, 1): A, B, D, E = b0[a0][e], b0[a0][e + 1], b0[a1][e + 1], b0[a1][e]; T = ((A, B, D), (A, D, E)); [g.tri(*(t if sz > 0 else t[::-1])) for t in T]
            q = Q[0]; e = [g.v(q + Vector((dx, dy, sz * .01)), (0, 0, sz), dx, dy) for dx, dy in ((-w, -.05), (w, -.05), (0, .07))]; g.tri(*(e if sz > 0 else e[::-1]))
    g.set('tile', tuple(c * .92 for c in C), True); y1 = ey + H; g.box(0, y1 - .10, 0, rl * 2 + .3, .34, .26, 'x', .01); g.set('plaster', (1.5, 1.5, 1.45)); g.box(0, y1 + .02, 0, rl * 2 + .32, .07, .275, 'x', .004); g.set('tile', tuple(c * .9 for c in C)); [g.box(sx * (rl + .16), y1 - .05, 0, .10, .46, .34, 'y', .01) for sx in (-1, 1)]
    for sx in (1, -1):
        for sz in (1, -1): Q = [side(sz, (1 if sx > 0 else 0), v) + Vector((0, .07, 0)) for v in (0, .3, .65, 1)]; [g.beam(Q[k], Q[k + 1], .20, .20) for k in range(3)]
def shed(name, seed):
    g = G(name, seed); r = g.r; L, D = 3.4, 2.4; g.set('wood', WD, True); [g.tube([(x, -.1, z), (x, 1.9, z)], .075, 6) for x in (-L / 2, 0, L / 2) for z in (-D / 2, D / 2)]; wallpanel(g, -L / 2, L / 2, 0, 1.9, -D / 2 + .05); [(g.push(sx * L / 2, 0, 0, 1.5708), wallpanel(g, -D / 2, D / 2, 0, 1.9, .05), g.pop()) for sx in (-1, 1)]; wallpanel(g, -L / 2, -.1, 0, 1.9, D / 2 + .05); g.set('soil', (.1, .09, .08), False); g.quad((-L / 2, .03, -D / 2), (-L / 2, .03, D / 2), (L / 2, .03, D / 2), (L / 2, .03, -D / 2)); thatch(g, 0, 0, L + 1.2, D + 1.2, 2.05, 1.05, seed); g.cover = [(-L / 2 - .5, 0, math.pi, 'wall', 1.8), (.3, -D / 2 - .6, math.pi, 'wall', 1.8)]; g.opt = {'dist': 2.2, 'rays': 32}; return g
def main():
    M = [house('choga_a', 21), house('choga_b', 22, 4, 2.2, 3.4, H=1.65), house('choga_hit', 23, 3, hole=(6, 13, 1, 6), holes=True), house('choga_burnt', 24, 3, burnt=True), house('giwa_a', 25, 4, 2.45, 4.1, tiled=True), house('giwa_hit', 26, 4, 2.45, 4.1, tiled=True, hole=(.50, .78, .12, .85), holes=True), shed('shed_a', 27)]
    # ㄱ자집 = 초가 두 채를 붙인 모양
    a = M[1]; g = G('choga_L', 28); g.add(M[0], 0, 0, 0); g.add(M[6], -5.6, 0, 3.4, 1.5708); g.cover = [c for c in g.cover]; g.opt = {'dist': 2.4, 'rays': 32, 'tess': 1.1}; M.append(g)
    # 담
    def mudwall(name, seed, L=4., brk=None, cap=True):
        g = G(name, seed); r = g.r; hh = 1.45
        for j in range(3):
            x = -L / 2
            while x < L / 2 - .05: w = min(r.uniform(.24, .44), L / 2 - x); g.set('fieldstone', g.vary((.95, .92, .86), .22), True); g.box(x + w / 2, j * .19 - .06, 0, w, .2, .42, None, .018); x += w
        top = [(L / 2, hh), (-L / 2, hh)] if not brk else brokentop(r, -L / 2, L / 2, brk, .4, .12); g.set('clay', CL); g.slab([(-L / 2, .5), (L / 2, .5)] + top, [], lambda u, v, w: (u, v, .18 - w), .36, 'clay', 'clay', 'soil', CL, CL, (.9, .85, .8), grid=.8, uo=seed)
        if cap:
            def cp(u, v): x = (u - .5) * (L + .06); t = (v - .5) * 2; return (x, hh + .24 - .22 * abs(t) ** 1.5 + .03 * nz(x * 2, t, seed), t * .42)
            if not brk: g.set('thatch', TH); g.sheet(cp, 12, 6, lambda u, v, p: (p.z, p.x), flip=True); g.set('thatch', tuple(c * .5 for c in TH)); g.sheet(lambda u, v: (cp(u, v)[0], hh - .0 - .06 * abs(v - .5) * 2, cp(u, v)[2] * .96), 6, 2, lambda u, v, p: (p.z, p.x))
        g.cover = [(-L * .25, -.75, math.pi, 'wall', 1.35 if not brk else .9), (L * .25, -.75, math.pi, 'wall', 1.35 if not brk else .8)]; g.opt = {'dist': 1.8, 'rays': 32, 'tess': 1.}; return g
    M += [mudwall('wall_mud', 31), mudwall('wall_mud_hit', 32, brk=lambda x: .75 + .45 * math.sin(x * 1.4 + .6), cap=False)]
    def stonewall(name, seed, L=4., h=1.15, brk=False):
        g = G(name, seed); r = g.r; y = 0; row = 0
        while y < h:
            x = -L / 2 + r.uniform(-.1, .1); rh = r.uniform(.17, .27)
            while x < L / 2: w = r.uniform(.24, .5); hh = (h if not brk else h * (.45 + .4 * math.sin(x * 1.2 + 1))); (y < hh) and (g.set('rock', g.vary((1.05, 1.08, 1.1), .25), True), g.chunk(x + w / 2, y + rh / 2, r.uniform(-.04, .04), (w * .62, rh * .66, .30 * r.uniform(.9, 1.1) * (1 - .16 * y)), .3, 12)); x += w
            y += rh * .93; row += 1
        g.cover = [(-L * .25, -.75, math.pi, 'rock', h * .95), (L * .25, -.75, math.pi, 'rock', h * .95)]; g.opt = {'dist': 1.4, 'rays': 28, 'tess': 9}; return g
    M += [stonewall('wall_stone', 33), stonewall('wall_stone_hit', 34, brk=True)]
    g = G('fence_brush', 35); r = g.r
    for sd in (0, 1):
        def br(u, v, sd=sd): x = (u - .5) * 4; return (x, v * (1.35 + .16 * nz(x * 5, sd * 9, 3) + .10 * nz(x * 14, sd, 5)), (.05 if sd == 0 else -.05) + .05 * nz(x * 2.2, v * 1.5, 7))
        g.set('thatch', (.78, .66, .54) if sd == 0 else (.6, .52, .44), True); g.sheet(br, 36, 2, lambda u, v, p: (p.y, p.x), flip=sd == 1)
    for k in range(46): x = -2 + k * 4 / 45; g.set('wood', g.vary((.62, .5, .42), .3), False); h = 1.3 + r.uniform(-.1, .32); g.beam((x, .2, r.uniform(-.06, .06)), (x + r.uniform(-.12, .12), h, r.uniform(-.08, .08)), .016, .012, taper=.4)
    for y in (.45, 1.05): g.set('wood', (.55, .48, .42)); g.tube([(-2, y, .09), (0, y + .03, .08), (2, y, .09)], .022, 5)
    [g.tube([(x, -.1, -.05), (x, 1.5, -.04)], .045, 6) for x in (-1.9, 0, 1.9)]; g.cover = [(0, -.6, math.pi, 'wall', 1.1)]; g.opt = {'dist': 1.2}; M.append(g)
    # 장독대
    g = G('jars', 36); r = g.r; [(g.set('fieldstone', g.vary((.95, .92, .88), .2), True), g.box(x, -.1, z, .5, .32, .5, None, .03)) for x in (-1, -.5, 0, .5, 1) for z in (-.4, .1)]
    def jar(x, z, s, y=.22): B = g.vary((.44, .24, .15), .25); g.set('concrete', B, True); g.lathe(x, y, z, [(.001, 0), (.17 * s, 0), (.25 * s, .16 * s), (.30 * s, .36 * s), (.28 * s, .56 * s), (.20 * s, .70 * s), (.215 * s, .74 * s)], 12); g.set('concrete', tuple(c * .85 for c in B)); g.lathe(x, y, z, [(.235 * s, .735 * s), (.235 * s, .77 * s), (.13 * s, .82 * s), (.05 * s, .83 * s), (.05 * s, .87 * s), (.001, .88 * s)], 12)
    [jar(*q) for q in ((-1, -.4, 1.15), (-.42, -.42, 1.3), (.2, -.4, 1.1), (.8, -.42, 1.35), (-.85, .15, .8), (-.35, .18, .65), (.1, .16, .9), (.62, .2, .7), (1.05, .15, .55))]; g.opt = {'dist': 1.}; M.append(g)
    # 볏가리, 낟가리
    g = G('haystack', 37); g.set('straw', (1.15, 1.08, .9), True); g.lathe(0, 0, 0, [(1.25, -.05), (1.38, .3), (1.42, .9), (1.45, 1.35), (1.62, 1.45), (1.25, 1.95), (.7, 2.45), (.22, 2.85), (.10, 3.05), (.001, 3.1)], 20); g.rough(.16, .9); g.rough(.05, 3.); [setattr(g, 't', [(v, u) for u, v in g.t]) for _ in (0,)]; g.set('wood', WD); g.tube([(0, 2.6, 0), (.04, 3.6, .02)], .04, 5); g.cover = [(0, -1.95, math.pi, 'wall', 1.8)]; g.opt = {'dist': 1.8}; M.append(g)
    g = G('sheaves', 38); r = g.r
    for k in range(9): x, z = (k % 5 - 2) * .42, (k // 5) * .4 - .2; g.push(x, 0, z, r.uniform(0, 6), r.uniform(-.14, .14), r.uniform(-.14, .14)); g.set('straw', g.vary((1.15, 1.08, .88), .15), True); g.lathe(0, 0, 0, [(.24, 0), (.16, .30), (.085, .52), (.15, .80), (.20, 1.0), (.001, 1.02)], 9); g.pop()
    g.t = [(v, u) for u, v in g.t]; g.opt = {'dist': .9}; M.append(g)
    # 우물
    g = G('well', 39); r = g.r
    for j in range(3):
        for k in range(10): a = (k + .5 * (j % 2)) / 10 * 6.283; g.push(0, 0, 0, a); g.set('stone', g.vary((.95, .95, .9), .18), True); g.box(0, j * .26 - .05, .72, .47, .27, .26, None, .02); g.pop()
    g.set('soil', (.05, .05, .05)); g.lathe(0, .3, 0, [(.001, 0), (.62, 0)], 10); g.set('wood', WD); [g.tube([(x, -.1, 0), (x * .96, 2.0, 0)], .06, 6) for x in (-.95, .95)]; g.tube([(-1.1, 1.95, 0), (1.1, 1.95, 0)], .05, 6); g.set('straw', (.6, .55, .45), False); g.tube([(.1, 1.95, 0), (.12, .95, .05)], .012, 4); g.set('wood', (.8, .72, .6)); g.lathe(.12, .72, .05, [(.12, 0), (.15, .26)], 9); g.opt = {'dist': 1.4}; g.cover = [(0, -1.35, math.pi, 'rock', .75)]; M.append(g)
    # 달구지
    def wheel(g, x, y, z, R=.62, yaw=0, roll=0): 
        g.push(x, y, z, yaw, 0, roll); n = 12
        for k in range(n): a, b = k / n * 6.2832, (k + 1) / n * 6.2832; g.set('wood', g.vary((.72, .64, .54), .1), True); g.beam((0, math.cos(a) * R, math.sin(a) * R), (0, math.cos(b) * R, math.sin(b) * R), .075, .085)
        [g.beam((0, 0, 0), (0, math.cos(a) * R, math.sin(a) * R), .05, .035) for a in [k / 10 * 6.2832 for k in range(10)]]; g.tube([(-.13, 0, 0), (.13, 0, 0)], .085, 8); g.pop()
    def cart(g, tilt=0, load=False):
        g.push(0, 0, 0, 0, tilt); [wheel(g, sx * .72, .62, 0) for sx in (-1, 1)]; g.set('wood', (.7, .62, .52), True); g.tube([(-.8, .62, 0), (.8, .62, 0)], .045, 6); [g.beam((sx * .46, .72, -1.3), (sx * .36, .70, 2.6), .09, .10) for sx in (-1, 1)]; g.set('plank', (.9, .82, .72)); [g.box(0, .78, -1.2 + k * .2, 1.1, .035, .185, 'x', .004) for k in range(12)]; g.set('wood', (.7, .62, .52)); [g.box(sx * .55, .80, x, .05, .42, .05, 'y') for sx in (-1, 1) for x in (-1.2, -.4, .4, 1.0)]; [g.box(sx * .56, 1.12, -.1, .05, .06, 2.3, 'z') for sx in (-1, 1)]; g.beam((-.55, .72, 2.55), (.55, .72, 2.55), .06)
        if load: [(g.set('burlap', g.vary((.9, .85, .75), .15)), g.bag(x, .82 + y, z, yw, .7, .45, .26, 8, 5)) for x, y, z, yw in ((-.2, 0, -.8, .2), (.25, 0, -.3, 1.4), (-.2, 0, .3, .1), (.05, .22, -.5, .8))]; g.set('straw', (1, .95, .8)); g.bag(.1, .85, .75, 1.5, .95, .55, .42, 9, 6)
        g.pop()
    g = G('cart', 40); cart(g, .0, True); g.opt = {'dist': 1.4}; g.cover = [(0, -1.8, math.pi, 'wall', 1.1)]; M.append(g)
    g = G('cart_over', 41); g.push(0, .74, 0, 0, 0, 1.45); cart(g); g.pop(); [(g.set('burlap', g.vary((.9, .85, .75), .15)), g.bag(x, 0, z, yw)) for x, z, yw in ((1.3, .4, .3), (1.0, -.7, 1.2), (1.8, -.2, 2.2))]; g.opt = {'dist': 1.4, 'gy': 0}; g.cover = [(0, -1.9, math.pi, 'wall', 1.2)]; M.append(g)
    # 나룻배
    g = G('boat', 42); L, B, H = 6.4, 1.7, .62
    def hull(u, v): x = (u - .5) * L; t = (v - .5) * 2; bw = B / 2 * (1 - .35 * abs(u * 2 - 1) ** 2.4); ry = .30 * abs(u * 2 - 1) ** 2.2; a = max(-1, min(1, t * 1.25)); return (x, ry + (H * max(0, abs(t) - .62) / .38 if abs(t) > .62 else 0) * 1.0, bw * a * (.86 if abs(t) < .63 else .86 + .14 * (abs(t) - .62) / .38))
    g.set('plank', (.62, .56, .50), True); g.sheet(hull, 16, 10, lambda u, v, p: (p.x, v * 2.6), both=True); g.set('wood', (.7, .62, .54)); 
    for sg in (0, 1): g.tube([hull(k / 12, sg) for k in range(13)], .045, 5)
    [g.box((u - .5) * L, .30 + .30 * abs(u * 2 - 1) ** 2.2, 0, .26, .045, B * .82, 'z', .004) for u in (.2, .5, .78)]; [g.box((sg) * L * .5, .30 + .05, 0, .10, H - .06, B * .62, 'z', .01) for sg in (-1, 1)]; g.set('wood', (.8, .72, .62), False); g.tube([(-1.8, .62, .3), (3.9, 1.0, .55)], .03, 5); g.opt = {'dist': 1.3, 'gy': -.15}; g.cover = [(0, -1.3, math.pi, 'wall', .6)]; M.append(g)
    save('farm', M)
main()
