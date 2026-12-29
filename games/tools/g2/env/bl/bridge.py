"""다리: 소양강 콘크리트 다리(칸·교각·교대·부서진 칸), 왜관 철교(트러스 칸·돌 교각·끊어져 떨어진 칸), 전술교(장진 고개), 나무다리, 철길 → kit/bridge.json
칸 모형은 Z 방향으로 놓이고 가운데가 원점, 노면이 y=0."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from geo import *
CO = (.92, .90, .86)
def warp(g, fn):
    m = [Vector(p) for p in g.p]
    for k, p in enumerate(m):
        q = fn(p); e = .05; dx, dy, dz = fn(p + Vector((e, 0, 0))) - q, fn(p + Vector((0, e, 0))) - q, fn(p + Vector((0, 0, e))) - q; J = Matrix((dx, dy, dz)).transposed()
        try: n = J.inverted().transposed() @ Vector(g.n[k]); n.normalize(); g.n[k] = tuple(n)
        except ValueError: pass
        g.p[k] = tuple(q)
    return g
def grime(g, y0, y1, c=(.62, .66, .58), layers=('concrete', 'granite', 'stone')):
    for k, p in enumerate(g.p):
        if g.l[k] in layers: t = 1 - smooth(y0, y1, p[1] + .35 * nz(p[0] * 1.3, p[1] * .4, p[2] * 1.3)); g.c[k] = tuple(g.c[k][i] * lerp(1, c[i], t) for i in range(3))
L = 13.4; W = 6.3
def soy(name, seed, dmg=0):
    g = G(name, seed); r = g.r; hole = []; miss = {1: (-1, .15, .75), 2: (1, .45, 1.0)}.get(dmg)
    if dmg: cx = -1.4 if dmg == 1 else 1.2; cz = .8 if dmg == 1 else -2.6; hole = [jag(r, cx, cz, 1.05 if dmg == 1 else 1.35, .85 if dmg == 1 else 1.15, 13, .30)]
    g.set('concrete', CO, True); g.slab([(-W / 2, -L / 2), (W / 2, -L / 2), (W / 2, L / 2), (-W / 2, L / 2)], hole, lambda u, v, w: (u, -w, -v), .27, 'concrete', 'concrete', 'concrete', (.86, .83, .78), (.8, .8, .78), (.75, .74, .7), grid=1.2)
    for x in (-2.35, -.78, .78, 2.35):  # 거더
        pr = [(-L / 2, -.25), (-L / 2, -1.25)] + [(-L / 2 + L * t, -.25 - .62 - .38 * (2 * t - 1) ** 4 * 1.0) for t in (.08, .2, .35, .5, .65, .8, .92)] + [(L / 2, -1.25), (L / 2, -.25)]; g.set('concrete', tuple(c * .92 for c in CO)); g.slab(pr[::-1], [], lambda u, v, w, x=x: (x + .19 - w, v, u), .38, 'concrete', grid=0, edgeskip=lambda a, b: a.y > -.26 and b.y > -.26)
    for z in (-L / 2 + .3, -L / 6, L / 6, L / 2 - .3): g.box(0, -.95, z, 4.7, .7, .24, 'x', faces='nsb')
    for sx in (-1, 1):
        g.set('concrete', tuple(c * 1.02 for c in CO)); g.box(sx * (W / 2 - .2), 0, 0, .40, .20, L, 'z', faces='tnsew'); n = 7; gap = (lambda z: miss and miss[0] == sx and miss[1] < (z + L / 2) / L < miss[2])
        for k in range(n):
            z = -L / 2 + (k + .5) * L / n; big = k in (0, n - 1)
            if gap(z): h = r.uniform(.12, .5); g.box(sx * (W / 2 - .18), .18, z, .24, h, .24, 'y', .03); g.set('rust', (1, 1, 1), False); [g.tube([(sx * (W / 2 - .18) + dx, .18 + h - .05, z + dz), (sx * (W / 2 - .18) + dx * 1.6 + r.uniform(-.1, .1), .3 + h + r.uniform(.1, .4), z + dz + r.uniform(-.25, .25))], .012, 3, False) for dx in (-.07, .07) for dz in (-.07, .07)]; g.set('concrete', tuple(c * 1.02 for c in CO), True); continue
            g.box(sx * (W / 2 - .18), .18, z, .26, .86, .26, 'y', faces='tnsew')
        z = -L / 2
        for k in range(n):  # 난간대(칸마다 나눠서 부서진 곳은 뺀다)
            z0, z1 = -L / 2 + k * L / n, -L / 2 + (k + 1) * L / n
            if gap((z0 + z1) / 2): continue
            g.box(sx * (W / 2 - .18), 1.0, (z0 + z1) / 2, .22, .16, z1 - z0, 'z', faces='tbew'); g.box(sx * (W / 2 - .18), .46, (z0 + z1) / 2, .13, .15, z1 - z0, 'z', faces='tbew'); g.box(sx * (W / 2 - .18), .74, (z0 + z1) / 2, .11, .10, z1 - z0, 'z', faces='tbew')
    if dmg:
        g.set('rust', (1, 1, 1), False); cx, cz = (-1.4, -.8) if dmg == 1 else (1.2, 2.6)
        for k in range(9): a = k * .698; R0 = 1.05; g.tube([(cx + math.cos(a) * R0 * 1.15, -.10, cz + math.sin(a) * R0), (cx + math.cos(a) * R0 * .75, -.14, cz + math.sin(a) * R0 * .7), (cx + math.cos(a) * R0 * .5 + r.uniform(-.1, .1), -.35 - r.random() * .4, cz + math.sin(a) * R0 * .5)], .011, 3, False)
        g.set('concrete', tuple(c * .85 for c in CO), True); [g.chunk(cx + r.gauss(0, 1.2), .06, cz + r.gauss(0, 1.4), (r.uniform(.05, .22), r.uniform(.05, .14), r.uniform(.05, .2)), .5, 8) for k in range(20)]
        for k, p in enumerate(g.p):  # 그을음
            d = math.hypot(p[0] - cx, p[2] - cz); t = (1 - smooth(1.0, 2.6, d + .5 * nz(p[0] * 2, p[2] * 2, 3))) * (1 if p[1] > -.3 else .4); g.c[k] = tuple(c * lerp(1, .42, t) for c in g.c[k])
        g.pts['smoke'] = (cx, 0, cz)
    g.opt = {'dist': 2.4, 'ground': False, 'rays': 36, 'tess': 1.4}; return g
def soypier():
    g = G('soy_pier', 5); H = 8.2; g.set('concrete', tuple(c * .96 for c in CO), True); g.box(0, -1.95, 0, W - .5, .70, 1.55, 'x'); g.box(0, -1.27, 0, W - 1.1, .06, 1.2, 'x')
    def side(u, v): y = -1.95 - v * (H - 1.95); k = 1 + .055 * v * 3; hw, ht = (W / 2 - 1.05), .52 * k; a = u * 6.28318; c, s2 = math.cos(a), math.sin(a); x = (hw if c > 0 else -hw) * (1 if abs(c) > .02 else 0) + c * ht; return (x * k, y, -s2 * ht)
    g.sheet(side, 16, 6, lambda u, v, p: (u * 13, -p.y), flip=False); [g.box(0, -y, 0, W - .85 + .05 * y, .035, 1.16 + .05 * y, 'x', faces='tbnsew') for y in (3.2, 4.4)]; grime(g, -4.9, -3.3); g.opt = {'dist': 2.4, 'ground': False, 'rays': 36}; return g
def soyabut():
    g = G('soy_abut', 6); g.set('concrete', CO, True); g.box(0, -7, 1.2, W + .3, 6.75, 2.4, 'x'); g.box(0, -.25, 1.2, W, .25, 2.4, 'z'); [g.push(sx * (W / 2 + .1), 0, 2.2, sx * -.5) and (g.slab([(0, -7), (6, -7), (6, -3.2), (0, -.05)], [], lambda u, v, w: (w - .2, v, u), .4, 'concrete', grid=1.4), g.pop()) for sx in (-1, 1)]
    for sx in (-1, 1): g.box(sx * (W / 2 - .18), 0, 1.1, .42, 1.35, .42, 'y'); g.box(sx * (W / 2 - .18), 1.35, 1.1, .50, .10, .50); g.box(sx * (W / 2 - .18), 0, 2., .24, .95, 1.6, 'z')
    grime(g, -4.9, -3.3); g.opt = {'dist': 2.4, 'ground': False, 'rays': 32}; return g
def truss(name, seed, cut=None):
    """왜관 철교 한 칸: 길이 62.4 m, 아홉 칸, 굽은 윗변. cut=(z0,z1)이면 그 밖을 버린다"""
    g = G(name, seed); r = g.r; N = 9; P = 62.4 / N; hw = 2.75; ST = (1.02, .92, .84); hs = [0, 6.6, 8.3, 9.2, 9.6, 9.6, 9.2, 8.3, 6.6, 0]; zs = [-31.2 + i * P for i in range(N + 1)]; keep = lambda a, b=None: not cut or (cut[0] <= a <= cut[1] and (b is None or cut[0] <= b <= cut[1]))
    def built(a, b, w, h, lace=True):  # 조립재: 두 판 + 엇대는 살
        A, B = Vector(a), Vector(b); f = (B - A).normalized(); sd = Vector((1, 0, 0)); up = f.cross(sd).normalized(); g.set('rust', g.vary(ST, .08), True); [g.beam(A + up * s * (h / 2), B + up * s * (h / 2), w, .055) if abs(f.y) < .98 else g.beam(A + Vector((0, 0, s * h / 2)), B + Vector((0, 0, s * h / 2)), w, .055) for s in (-1, 1)]
        if lace:
            n = max(2, int((B - A).length / (h * 1.5))); up2 = up if abs(f.y) < .98 else Vector((0, 0, 1)); g.sol = False
            for k in range(n): a0, a1 = A.lerp(B, k / n), A.lerp(B, (k + 1) / n); s = 1 if k % 2 else -1; [g.rib(a0 + up2 * s * h / 2 + sd * e * w * .42, a1 - up2 * s * h / 2 + sd * e * w * .42, .075, tuple(sd * e)) for e in (-1, 1)]
            g.sol = True
    for sx in (-1, 1):
        x = sx * hw; T = [Vector((x, hs[i], zs[i])) for i in range(N + 1)]; Bt = [Vector((x, 0, zs[i])) for i in range(N + 1)]
        for i in range(N):
            if not keep(zs[i], zs[i + 1]): continue
            g.set('rust', g.vary(ST, .1), True); g.beam(Bt[i], Bt[i + 1], .10, .34); built(T[i], T[i + 1], .40, .42)
            if 0 < i < N - 1: a, b = (T[i], Bt[i + 1]) if i < N / 2 else (Bt[i], T[i + 1]); g.set('rust', g.vary(ST, .1)); [g.beam(a + Vector((o, 0, 0)), b + Vector((o, 0, 0)), .035, .16) for o in (-.12, .12)]
            if i == N // 2: g.beam(T[i], Bt[i + 1], .04, .12); 
        for i in range(1, N):
            if keep(zs[i]): built(Bt[i], T[i], .30, .30)
        g.set('rust', g.vary(ST, .1)); [(g.box(x + sx * .18, -.35, z, .03, .75, .9, 'z'), hh and g.box(x + sx * .22, hh - .42, z, .03, .75, .8, 'z')) for z, hh in zip(zs, hs) if keep(z)]
    for i in range(N + 1):
        if not keep(zs[i]): continue
        g.set('rust', g.vary(ST, .1), True); g.box(0, -.75, zs[i], hw * 2, .62, .26, 'x', faces='tbns')
        if hs[i]: built((-hw, hs[i], zs[i]), (hw, hs[i], zs[i]), .22, .34) if False else (g.beam((-hw, hs[i] - .02, zs[i]), (hw, hs[i] - .02, zs[i]), .20, .24), hs[i] > 6 and (g.beam((-hw, hs[i] - 1.35, zs[i]), (hw, hs[i] - 1.35, zs[i]), .10, .14), [g.beam((-hw + k * hw / 2, hs[i] - 1.35 * (k % 2), zs[i]), (-hw + (k + 1) * hw / 2, hs[i] - 1.35 * ((k + 1) % 2), zs[i]), .06, .08) for k in range(4)]))
        if i < N and hs[i] and hs[i + 1] and keep(zs[i + 1]): g.set('rust', ST, False); g.beam((-hw, hs[i], zs[i]), (hw, hs[i + 1], zs[i + 1]), .07, .07); g.beam((hw, hs[i], zs[i]), (-hw, hs[i + 1], zs[i + 1]), .07, .07)
    a, b = (cut or (-31.2, 31.2)); g.set('rust', ST, True); [g.box(x, -.62, (a + b) / 2, .16, .45, b - a, 'z', faces='bew') for x in (-1.6, -.72, .72, 1.6)]
    n = int((b - a) / .62)
    for k in range(n): z = a + (k + .5) * (b - a) / n; r.random() < .97 and (g.set('plankdk', g.vary((.9, .82, .74), .2), True), g.box(r.uniform(-.06, .06), -.16, z, 3.6, .17, .24, 'x', faces='tnsew'))
    g.set('rust', (.9, .78, .7), True); [(g.box(x, .02, (a + b) / 2, .07, .13, b - a, 'z', faces='tew'), g.box(x, .01, (a + b) / 2, .13, .02, b - a, 'z', faces='t')) for x in (-.72, .72)]; g.set('plank', (.85, .78, .7)); [g.box(x, .02, (a + b) / 2, .24, .05, b - a, 'z', faces='tew') for x in (-.28, 0, .28)]
    g.opt = {'dist': 1.6, 'ground': False, 'rays': 24, 'tess': 3.5}; return g
def rail(name='rail'):
    g = G(name, 9); r = g.r; Lr = 12.
    for k in range(19): g.set('plankdk', g.vary((.85, .78, .70), .22), True); g.box(r.uniform(-.05, .05), -.10, -Lr / 2 + (k + .5) * Lr / 19, 2.35, .17, .23, 'x', .012, 'tnsew')
    for x in (-.755, .755): g.set('rust', (.95, .85, .78)); g.box(x, .06, 0, .13, .025, Lr, 'z', faces='tew'); g.box(x, .08, 0, .03, .09, Lr, 'z', faces='ew'); g.set('steel', (1.3, 1.3, 1.35)); g.box(x, .165, 0, .068, .035, Lr, 'z', faces='tew')
    g.opt = {'dist': .7, 'tess': 9}; return g
def main():
    M = [soy('soy_span', 1), soy('soy_span_hit', 2, 1), soy('soy_span_hit2', 3, 2), soypier(), soyabut(), truss('truss', 11)]
    # 끊어진 칸: 한쪽 끝은 교각에, 다른 끝은 물속으로
    a = truss('truss_fall', 12, (-31.2, 24.4)); warp(a, lambda p: (lambda t: Vector((p.x * math.cos(.42 * t) - (p.y + .5) * math.sin(.42 * t) + 1.8 * t * t, p.y * math.cos(.42 * t) + p.x * math.sin(.42 * t) - 15.5 * t ** 1.25 + .5 * nz(p.z * .2, p.x * .3, 3) * t, p.z - 1.2 * t)))(max(0, (p.z + 31.2) / 62.4))); M.append(a)
    b = truss('truss_stub', 13, (17.2, 31.2)); warp(b, lambda p: (lambda t: Vector((p.x + .9 * t * t * nz(p.y * .3, 1), p.y - 2.6 * t ** 1.6 - .5 * t * abs(nz(p.x, p.y * .4, 5)), p.z)))(max(0, (31.2 - p.z) / 14))); M.append(b)
    g = G('truss_pier', 14); g.set('granite', (.86, .85, .82), True)
    def ps(u, v): y = -1.15 - v * 15; k = 1 + .5 * v * .32; hw, ht = 2.6, 1.05 * k; a = u * 6.28318; c, s2 = math.cos(a), math.sin(a); return ((hw if c > .01 else -hw if c < -.01 else 0) + c * ht * 1.15, y, -s2 * ht)
    g.sheet(ps, 16, 10, lambda u, v, p: (u * 16, -p.y)); g.set('concrete', (.95, .93, .88)); g.box(0, -1.45, 0, 8.4, .50, 2.6, 'x', .02); g.set('granite', (.95, .94, .9)); g.box(0, -1.0, 0, 7.8, .22, 2.3, 'x'); g.set('rust', (.8, .75, .7)); [g.box(x, -.78, z, .7, .42, .6) for x in (-2.75, 2.75) for z in (-.62, .62)]; grime(g, -10.8, -8.6, (.55, .62, .55)); g.opt = {'dist': 3, 'ground': False}; M.append(g)
    # 전술교(강철 트레드웨이 두 줄 + 가운데 합판): 길이 12.8 m, 낮은 쪽이 y=0 노면
    g = G('treadway', 15); r = g.r; Lt = 12.8
    for sx in (-1, 1):
        for k in range(4): z = -Lt / 2 + (k + .5) * Lt / 4; g.set('steel', g.vary((.85, .9, .72), .08), True); g.box(sx * 1.12, -.22, z, 1.04, .20, Lt / 4 - .03, 'z'); [g.box(sx * 1.12 + e * .50, -.22, z, .06, .42, Lt / 4 - .03, 'z', faces='tnsew') for e in (-1, 1)]; g.sol = False; [g.box(sx * 1.12, -.02, z - 1.4 + q * .4, .9, .025, .05, 'x', faces='tns') for q in range(8)]; g.sol = True
    for k in range(5): z = -Lt / 2 + (k + .5) * Lt / 5; g.set('plank', g.vary((1.05, .98, .85), .12), True); g.box(0, -.10, z, 1.18, .05, Lt / 5 - .02, 'z', .006)
    g.opt = {'dist': 1.2, 'ground': False}; M.append(g)
    # 나무다리 한 칸(8 m)
    g = G('wood_span', 16); r = g.r; Lw = 8.
    for k in range(32): g.set('plank', g.vary((.85, .78, .68), .18), True); r.random() < .96 and g.box(r.uniform(-.08, .08), -.06, -Lw / 2 + (k + .5) * .25, 4.1, .07, .235, 'x', .01)
    for x in (-1.6, -.5, .5, 1.6): g.set('bark', g.vary((.85, .8, .75), .1)); g.tube([(x, -.20, -Lw / 2 - .2), (x, -.20, Lw / 2 + .2)], .15, 7, wob=.15)
    for x in (-1.7, -.6, .6, 1.7): g.tube([(x * 1.0, -.5, 0), (x * 1.35, -6., .1 * x)], .14, 7, wob=.2)
    g.set('wood', (.7, .64, .56)); g.tube([(-2.2, -.42, 0), (2.2, -.42, 0)], .15, 7); g.beam((-2.1, -3.6, .15), (1.9, -.9, .15), .07, .2); g.beam((2.1, -3.6, -.15), (-1.9, -.9, -.15), .07, .2)
    for sx in (-1, 1): [g.beam((sx * 2.0, -.1, z), (sx * 2.04, 1.0, z), .09) for z in (-3.6, -1.2, 1.2, 3.6)]; g.beam((sx * 2.04, .96, -Lw / 2), (sx * 2.04, .96, Lw / 2), .07, .10)
    g.opt = {'dist': 1.6, 'ground': False}; M += [g, rail()]
    # 휜 철길(폭격)
    b = rail('rail_bent'); warp(b, lambda p: Vector((p.x + .25 * math.sin(p.z * .5), p.y + 1.6 * max(0, (p.z - 1) / 5) ** 2 * (1 + .25 * p.x) + .05 * nz(p.x * 2, p.z, 2), p.z - .3 * max(0, (p.z - 1) / 5) ** 2))); M.append(b)
    save('bridge', M)
main()
