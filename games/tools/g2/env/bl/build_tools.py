"""건물 공용 도구: 네 면의 벽틀, 창, 처마, 지붕, 잔해 더미"""
from geo import *
def F(side, W, D, x=0, z=0):  # 벽틀 (u 오른쪽, v 위, w 안쪽)
    return {'f': lambda u, v, w: (x + u, v, z + D / 2 - w), 'b': lambda u, v, w: (x - u, v, z - D / 2 + w), 'r': lambda u, v, w: (x + W / 2 - w, v, z - u), 'l': lambda u, v, w: (x - W / 2 + w, v, z + u)}[side]
def rect(x, y, w, h): return [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h), (x - w / 2, y + h)]
def arch(x, y, w, h, n=4): R = w / 2; return [(x - R, y), (x + R, y)] + [(x + R * math.cos(a), y + h - R + R * math.sin(a)) for a in [math.pi * k / n for k in range(n + 1)]]
def fq(g, f, x0, y0, x1, y1, w, flip=False): g.quad(f(x0, y0, w), f(x1, y0, w), f(x1, y1, w), f(x0, y1, w), flip)
def fbox(g, f, x0, y0, x1, y1, w0, w1, faces='ftbs'):  # w0=바깥, w1=안
    if 'f' in faces: g.quad(f(x0, y0, w0), f(x1, y0, w0), f(x1, y1, w0), f(x0, y1, w0), y1 - y0 > x1 - x0)
    if 't' in faces: g.quad(f(x0, y1, w0), f(x1, y1, w0), f(x1, y1, w1), f(x0, y1, w1))
    if 'b' in faces: g.quad(f(x0, y0, w1), f(x1, y0, w1), f(x1, y0, w0), f(x0, y0, w0))
    if 's' in faces: g.quad(f(x1, y0, w0), f(x1, y0, w1), f(x1, y1, w1), f(x1, y1, w0), True); g.quad(f(x0, y0, w1), f(x0, y0, w0), f(x0, y1, w0), f(x0, y1, w1), True)
def window(g, f, x, y, w, h, kind, arched=False, sill='stone', fc=(.9, .88, .82), nx=1, ny=2, dep=.17):
    r = g.r; so = g.sol
    if sill: g.set(sill, (.9, .9, .87), False); fbox(g, f, x - w / 2 - .08, y - .13, x + w / 2 + .08, y, -.09, .05, 'ftbs')
    if kind == 'burnt':
        if r.random() < .5: g.set('wood', (.16, .15, .14), False); fbox(g, f, x - w / 2, y, x - w / 2 + .07, y + h * r.uniform(.4, .95), dep, dep + .05, 'fs'); r.random() < .5 and g.beam(f(x - w / 2, y + h * r.uniform(.3, .7), dep), f(x + w / 2, y + h * r.uniform(.1, .6), dep + .05), .05, .05)
        g.sol = so; return
    top = y + h; g.set('wood', g.vary(fc, .06), False); k = 1 if kind == 'ok' else .55; b = .065
    for a0, b0, a1, b1 in [(x - w / 2, y, x - w / 2 + b, top), (x + w / 2 - b, y, x + w / 2, top), (x - w / 2, y, x + w / 2, y + b), (x - w / 2, top - b, x + w / 2, top)]: fbox(g, f, a0, b0, a1, b1, dep - .02, dep + .04, 'f')
    for i in range(nx): q = x - w / 2 + w * (i + 1) / (nx + 1); r.random() < k + .2 and fbox(g, f, q - .025, y, q + .025, top, dep - .015, dep + .03, 'f')
    for i in range(ny): q = y + h * (i + 1) / (ny + 1); r.random() < k + .1 and fbox(g, f, x - w / 2, q - .02, x + w / 2, q + .02, dep - .012, dep + .03, 'f')
    for i in range(nx + 1):
        for j in range(ny + 1):
            x0, x1, y0, y1 = x - w / 2 + w * i / (nx + 1), x - w / 2 + w * (i + 1) / (nx + 1), y + h * j / (ny + 1), y + h * (j + 1) / (ny + 1)
            if kind == 'ok' and r.random() < .93: g.set('glass', (1, 1, 1)); fq(g, f, x0, y0, x1, y1, dep + .015)
            elif r.random() < .45: # 깨진 유리 조각
                g.set('glass', (1.6, 1.6, 1.6)); c = r.choice([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); dx = (x1 - x0) * r.uniform(.4, .95) * (1 if c[0] == x0 else -1); dy = (y1 - y0) * r.uniform(.4, .95) * (1 if c[1] == y0 else -1); T = [f(c[0], c[1], dep + .015), f(c[0] + dx, c[1], dep + .015), f(c[0], c[1] + dy, dep + .015)]; T = T if dx * dy > 0 else [T[0], T[2], T[1]]; n = (Vector(T[1]) - Vector(T[0])).cross(Vector(T[2]) - Vector(T[0])).normalized(); g.tri(*[g.v(q, n, *q[:2]) for q in T])
    g.sol = so
def hits(p, polys, m=.25): return any(inside(p, h) or segd(p, h) < m for h in polys)
def facade(g, f, W, y0, floors, fh, bays, ww, wh, wall, col, th=.34, arched=(), top=None, H=None, holes=(), kinds=('ok', 'broken', 'burnt'), kp=(.3, .4, .3), ground=None, sill='stone', inner='plaster', innerc=(.5, .48, .45), up=.95, nx=1, ny=2, soot=None, grid=1.5, wins=None):
    """벽 한 면. ground=[(x,w,h)…] 이면 1층 뚫린 곳. top(x) = 무너진 윗선. 돌려주는 값 = 창 목록"""
    r = g.r; H = H or y0 + floors * fh; T = top or (lambda x: H); hs = [list(h) for h in holes]; out = []; W2 = W / 2
    if ground is not None:
        for x, w, h in ground:
            if not hits((x, h * .5), hs, .1): hs.append(rect(x, .02, w, h))
    for i in range(1 if ground is not None else 0, floors):
        for j in range(bays):
            x = -W2 + W * (j + .5) / bays; y = y0 + i * fh + up
            if min(T(x - ww / 2), T(x), T(x + ww / 2)) < y + wh + .35: continue
            if any(hits((x + a * ww / 2, y + b * wh), holes, .3) for a in (-1, 0, 1) for b in (0, .5, 1)): continue
            hs.append(arch(x, y, ww, wh) if i in arched else rect(x, y, ww, wh)); out.append((x, y, ww, wh, r.choices(kinds, kp)[0], i in arched))
    ol = [(-W2, 0), (W2, 0)] + (brokentop(r, -W2, W2, T) if top else [(W2, H), (-W2, H)]); g.set(wall, col, True); b0 = len(g.p); g.slab(ol, hs, f, th, wall, inner, wall, col, innerc, tuple(c * .92 for c in col), grid=grid)
    if soot:
        for k in range(b0, len(g.p)):
            p = Vector(g.p[k]); t = 0
            for (x, y, w, h, kd, a) in out:
                if kd != 'burnt': continue
                q = Vector(f(x, y + h, 0)); d = math.hypot(p.x - q.x, p.z - q.z) / (w * .62); dy = p.y - q.y
                if dy > -h * .5: t = max(t, math.exp(-d * d) * (1 - smooth(.3, 2.8, dy)) * smooth(-h * .5, .1, dy))
            g.c[k] = tuple(c * lerp(1, .24, t * soot) for c in g.c[k])
    for w in out: window(g, f, *w[:5], w[5], sill, nx=nx, ny=ny)
    return out
def gable(g, L, W, y, H, over=.55, mat='tile', col=(.86, .86, .88), hole=None, endmat='plank', endc=(.75, .72, .68), axis='x', rib=.30, wallW=None, tv=1.):
    """맞배지붕. 용마루가 x 방향(길이 L), 처마 끝 폭 W. hole=(u0,u1,v0,v1) 앞면 구멍"""
    a, b = L / 2 + over * .6, W / 2; r = g.r; sl = math.hypot(b, H)
    P = lambda sz, u, v: Vector(((u * 2 - 1) * a, y + H * v + .03 * nz(u * 7, v * 3, sz * 9.), sz * b * (1 - v)))
    for sz in (1, -1):
        g.set(mat, col, True); NU, NV = max(6, int(L / 1.1)), 4
        def cell(i, j): u0, u1, v0, v1 = i / NU, (i + 1) / NU, j / NV, (j + 1) / NV; return (u0 + u1) / 2, (v0 + v1) / 2, [P(sz, u0, v0), P(sz, u1, v0), P(sz, u1, v1), P(sz, u0, v1)]
        for i in range(NU):
            for j in range(NV):
                uc, vc, Q = cell(i, j)
                if hole and sz == 1 and hole[0] < uc < hole[1] and hole[2] < vc < hole[3]: continue
                n = Vector((0, b, sz * H)).normalized(); ids = [g.v(q, n, q.x, (q.y - y) / H * sl) for q in Q]; T = ((ids[0], ids[1], ids[2]), (ids[0], ids[2], ids[3])); [g.tri(*(t if sz > 0 else t[::-1])) for t in T]
        if hole and sz == 1:
            g.set('wood', (.42, .38, .35), False)
            for k in range(5): u = lerp(hole[0] - .02, hole[1] + .02, k / 4); e = 1 if r.random() < .6 else r.uniform(.3, .7); g.beam(P(1, u, 0) - Vector((0, .12, 0)), P(1, u, e) - Vector((0, .12, 0)), .08, .10)
            g.beam(P(1, hole[0] - .03, .45) - Vector((0, .06, 0)), P(1, hole[1] + .03, .45) - Vector((0, .06, 0)), .10, .08)
        g.set(mat, tuple(c * .85 for c in col)); A, B = P(sz, 0, 0), P(sz, 1, 0); d = Vector((0, -.12, 0)); g.quad(*((A + d, B + d, B, A) if sz > 0 else (B + d, A + d, A, B))); g.set('wood', (.36, .33, .30)); iz = sz * (wallW or W - 2 * over) / 2; yi = y + H * (1 - abs(iz) / b) - .12; g.quad(*(((-a, yi, iz), (a, yi, iz), B + d, A + d) if sz > 0 else ((a, yi, iz), (-a, yi, iz), A + d, B + d)))
        if rib:
            g.set(mat, tuple(c * 1.08 for c in col), False); n = int(2 * a / rib)
            for k in range(1, n):
                u = k / n
                if hole and sz == 1 and hole[0] - .01 < u < hole[1] + .01: continue
                q0, q1 = P(sz, u, 0), P(sz, u, 1); w = .055; I = [[g.v(q + Vector((dx, dy, 0)), nn, dx, (q.y - y) / H * sl) for dx, dy, nn in ((-w, 0, (-.8, .6, 0)), (0, .055, (0, 1, .3 * sz)), (w, 0, (.8, .6, 0)))] for q in (q0, q1)]
                for e in (0, 1): T = ((I[0][e], I[0][e + 1], I[1][e + 1]), (I[0][e], I[1][e + 1], I[1][e])); [g.tri(*(t if sz > 0 else t[::-1])) for t in T]
    g.set(mat, tuple(c * .92 for c in col), True); g.box(0, y + H - .05, 0, 2 * a + .1, .26, .24, 'x', .006); [g.box(sx * (a + .02), y + H - .02, 0, .10, .34, .30, 'y', .006) for sx in (-1, 1)]
    for sx in (-1, 1): # 박공
        x = sx * (L / 2); g.set(endmat, endc, True); hw = (wallW or W - 2 * over) / 2; yt = y + H * (1 - hw / b); A, B, C = (x, yt - .02, hw), (x, yt - .02, -hw), (x, y + H - .06, 0); n = (sx, 0, 0); ids = [g.v(p, n, p[2] + 9, p[1]) for p in (A, B, C)]; g.tri(*(ids if sx > 0 else ids[::-1])); low = (x, y - .1, hw), (x, y - .1, -hw); yt > y and g.quad(*((low[0], low[1], B, A) if sx > 0 else (low[1], low[0], A, B)))
        g.set('wood', (.40, .37, .34)); [g.beam((sx * a, y - .02, sz * b), (sx * a, y + H + .02, 0), .05, .20) for sz in (1, -1)]
def heap(g, cx, cz, rx, rz, h, n=50, mats=(('brick', (1, .95, .9), .5), ('concrete', (.85, .84, .8), .3)), beams=6, seed=0, base=('soil', (.80, .76, .72)), yaw=0, size=1., wall=None):
    """잔해 더미: 울퉁불퉁한 바닥 + 벽돌·콘크리트 조각 + 부러진 들보. wall(x,z)->높이 를 주면 그쪽으로 쌓인다"""
    r = g.r; g.push(cx, 0, cz, yaw)
    def Y(x, z): d = math.hypot(x / rx, z / rz); e = max(0, 1 - d ** 2.2); return -.12 + h * e * (.55 + .65 * (.5 + .5 * fbm(x * .7 + seed, z * .7, 1.3, 1., 3))) + .10 * nz(x * 2.1, z * 2.1, seed + 4)
    g.set(*base, True); m = max(8, int(rx * 3.2)), max(6, int(rz * 3.2)); g.sheet(lambda u, v: ((u * 2 - 1) * rx * 1.05, Y((u * 2 - 1) * rx * 1.05, (v * 2 - 1) * rz * 1.05), (v * 2 - 1) * rz * 1.05), min(20, m[0]), min(16, m[1]), lambda u, v, p: (p.x, p.z), flip=True)
    for k in range(n):
        a = r.uniform(0, 6.283); q = math.sqrt(r.random()) * 1.12; x, z = math.cos(a) * rx * q, math.sin(a) * rz * q; mt = r.choices(mats, [m2[2] for m2 in mats])[0]; g.set(mt[0], g.vary(mt[1], .2), True); y = Y(x, z)
        if mt[0].startswith('brick') and r.random() < .55: s = size * r.choice([1, 1, 1.6]); g.push(x, y + .02, z, r.uniform(0, 3.1), r.uniform(-.5, .5), r.uniform(-.5, .5)); g.box(0, -.02, 0, .21 * s, .07 * s, .10 * s, 'x', .005); g.pop()
        else: s = size * r.uniform(.09, .32) * (1.5 if r.random() < .12 else 1); g.chunk(x, y + s * .25, z, (s, s * .6, s * .85), .5, 8)
    for k in range(beams): a = r.uniform(0, 6.283); q = r.uniform(0, .8); x, z = math.cos(a) * rx * q, math.sin(a) * rz * q; b = r.uniform(0, 6.283); l = r.uniform(.9, 2.4) * size; up = r.uniform(-.1, .55) * l; g.set('wood', g.vary((.34, .31, .29), .25), False); y = Y(x, z); g.beam((x, y - .1, z), (x + math.cos(b) * l, y + up + .1, z + math.sin(b) * l), r.uniform(.08, .15), r.uniform(.05, .14), r.uniform(-.5, .5))
    g.pop(); return g
def soot(g, x, y, z, R, k=.75, yk=1., only=None):
    for i, p in enumerate(g.p):
        if only and g.l[i] not in only: continue
        d = math.sqrt((p[0] - x) ** 2 + ((p[1] - y) * yk) ** 2 + (p[2] - z) ** 2) / R; t = (1 - smooth(.35, 1.1, d + .3 * nz(p[0] * 1.2, p[1] * 1.2, p[2] * 1.2))) * k; g.c[i] = tuple(c * (1 - t) for c in g.c[i])
def column(g, x, z, y0, y1, r, seg=10):  # 돌기둥: 주초·배흘림·주두
    g.lathe(x, y0, z, [(r * 1.35, 0), (r * 1.35, .25), (r * 1.12, .4), (r, .6), (r * 1.0, (y1 - y0) * .4), (r * .86, y1 - y0 - .7), (r * 1.1, y1 - y0 - .55), (r * 1.3, y1 - y0 - .25), (r * 1.3, y1 - y0)], seg)
