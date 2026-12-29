"""군용 소품: 모래주머니 벽, 기관총 자리, 가마니 벽, 탄약 상자, 드럼통, 목책, 철조망 말뚝, 벙커, 고슴도치, 천막, 신호기… → kit/mil.json"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from geo import *
BAG = (1.0, .98, .90)
def bagrow(g, pts, rows, hb=.172, nu=8, nv=5, l=.60, close=False, lean=0., drop=.0):
    """꺾은선 pts([[x,z]…])를 따라 rows 줄을 쌓는다"""
    P = [Vector((a, b)) for a, b in pts]; seg = [(P[i], P[i + 1]) for i in range(len(P) - 1)]; L = [(b - a).length for a, b in seg]; T = sum(L); n = max(1, round(T / (l * .97)))
    def at(t):
        t = max(0, min(T - 1e-6, t))
        for (a, b), d in zip(seg, L):
            if t <= d: q = a + (b - a) * (t / d); f = (b - a) / d; return q.x, q.y, math.atan2(-f.y, f.x)
            t -= d
    r = g.r
    for j in range(rows):
        k = n - (j % 2 if not close else 0)
        for i in range(k):
            if drop and j >= rows - 1 and r.random() < drop: continue
            t = (i + .5 + (j % 2) * .5) * T / n; x, z, a = at(t); g.col = g.vary(BAG if j else (.86, .82, .74), .13); off = r.uniform(-.018, .018) - lean * j; g.bag(x + math.sin(a) * off, j * hb + r.uniform(-.004, .008) - .012, z + math.cos(a) * off, a + r.uniform(-.09, .09), l * r.uniform(.98, 1.07), .37 * r.uniform(.96, 1.08), .232 * r.uniform(.95, 1.08), nu, nv, r.uniform(-.05, .05), r.uniform(-.035, .035))
def bags(name, pts, rows, cover=None, **k):
    g = G(name, len(name) * 7 + rows); g.set('burlap', BAG); bagrow(g, pts, rows, **k); g.cover = cover or []; g.opt = {'dist': 1.2, 'tess': 3}; return g
def crate(g, x, y, z, w, h, d, yaw=0, lid=True, col=(.62, .66, .46), open_=0):
    g.push(x, y, z, yaw); t = .02; g.set('plank', g.vary(col, .08), True)
    for sx in (-1, 1): g.box(sx * (w / 2 - t / 2), 0, 0, t, h, d - .002, 'z'); g.set(None or 'plank', solid=False); g.box(sx * (w / 2 + .012), h * .55, 0, .024, .05, d * .7, 'z'); g.sol = True
    for sz in (-1, 1): g.box(0, 0, sz * (d / 2 - t / 2), w, h, t, 'x')
    g.box(0, 0, 0, w, t, d)
    if lid: g.box(0, h, 0, w + .01, .022, d + .01, 'x'); g.sol = False; [g.box(sx * w * .33, h + .022, 0, .05, .014, d, 'z') for sx in (-1, 1)]; g.sol = True
    elif open_: g.push(0, h, -d / 2, 0, -1.95); g.box(0, 0, d / 2, w, .022, d, 'x'); g.pop()
    g.pop()
def drum(g, x, y, z, yaw=0, lie=False, col=(.8, .85, .7), lay='steel', dent=0):
    g.push(x, y + (.29 if lie else 0), z, yaw, 0, 1.5708 if lie else 0); g.set(lay, g.vary(col, .1), True)
    if lie: g.push(0, -.44, 0)
    R = .285; pr = [(R + .012, 0), (R + .012, .025), (R, .03), (R, .27), (R + .014, .285), (R, .30), (R, .58), (R + .014, .595), (R, .61), (R, .85), (R + .012, .855), (R + .012, .88)]; g.lathe(0, 0, 0, pr, 14); g.lathe(0, 0, 0, [(R + .012, .88), (R - .006, .88), (R - .008, .868), (.001, .868)], 14); g.lathe(0, 0, 0, [(.001, .012), (R + .012, 0)], 14); g.sol = False; g.cyl(.17, .868, 0, .03, .03, .015, 6); g.sol = True
    if lie: g.pop()
    g.pop()
def main():
    M = []
    # 모래주머니
    M.append(bags('bags_a', [(-1.25, 0), (1.25, 0)], 4, [(-.6, -.62, math.pi, 'sandbag', .78), (.6, -.62, math.pi, 'sandbag', .78)], lean=.01))
    M.append(bags('bags_b', [(-1.3, -.9), (-1.2, 0), (1.2, .05)], 5, [(0, -.62, math.pi, 'sandbag', .95)], lean=.012))
    M.append(bags('bags_low', [(-1.1, .06), (0, 0), (1.1, .06)], 2, [(0, -.6, math.pi, 'sandbag', .4)]))
    a = [(1.45 * math.sin(t), 1.45 * math.cos(t)) for t in [-1.9 + 3.8 * k / 9 for k in range(10)]]; M.append(bags('bags_ring', a, 4, [(0, .75, math.pi, 'sandbag', .78)], lean=.012)); M[-1].mg = [(0, .75, math.pi)]
    a = [(1.75 * math.sin(t), 1.75 * math.cos(t)) for t in [-1.35 + 2.7 * k / 9 for k in range(10)]]; M.append(bags('bags_arc', a, 5, [(-.7, .8, math.pi, 'sandbag', .95), (.7, .8, math.pi, 'sandbag', .95)], lean=.012, drop=.3))
    g = G('bags_loose', 5); g.set('burlap', BAG); [(setattr(g, 'col', g.vary(BAG, .14)), g.bag(x, y, z, yw, nu=8, nv=5, pitch=p)) for x, y, z, yw, p in [(-.5, 0, 0, .3, 0), (.25, 0, .2, 1.2, 0), (.05, .17, .02, .5, .1), (.9, 0, -.25, -.4, 0), (-.9, 0, .55, 1.9, 0), (.6, .02, .75, .1, .2)]]; g.opt = {'dist': 1.2, 'tess': 3}; M.append(g)
    # 가마니 벽(서울 시가 방벽): 볏짚 가마니를 두 겹으로
    def straw(name, w, rows, seed):
        g = G(name, seed); r = g.r; S = (1.05, 1.0, .88)
        for j in range(rows):
            for dz in (-.27, .27):
                n = round(w / .82); 
                for i in range(n - (j % 2)): 
                    if j == rows - 1 and r.random() < .35: continue
                    g.set('straw', g.vary(S if j else (.8, .74, .6), .14)); g.bag((i + .5 + (j % 2) * .5) * w / n - w / 2 + r.uniform(-.03, .03), j * .25 - .02, dz * (1 - .04 * j) + r.uniform(-.03, .03), r.uniform(-.06, .06), .88, .54, .33, 9, 6, r.uniform(-.04, .04), r.uniform(-.03, .03))
        g.cover = [(x, -.95, math.pi, 'sandbag', min(1.35, rows * .27)) for x in ([-w * .28, w * .28] if w > 2.4 else [0])]; g.opt = {'dist': 1.5, 'tess': 3}; return g
    M += [straw('gama_a', 4.1, 5, 3), straw('gama_b', 2.5, 4, 8), straw('gama_low', 3.3, 3, 9)]
    # 상자·드럼통
    g = G('crates_a', 2); crate(g, 0, 0, 0, .95, .32, .42, .1); crate(g, .05, .345, .02, .95, .32, .42, -.08); crate(g, -.95, 0, .3, .62, .34, .36, .9); crate(g, .75, 0, .75, .95, .32, .42, 1.35, False, open_=1); g.opt = {'dist': 1.}; g.cover = [(0, -.75, math.pi, 'wall', .68)]; M.append(g)
    g = G('crate', 3); crate(g, 0, 0, 0, .95, .32, .42); g.opt = {'dist': .8}; M.append(g)
    g = G('crate_big', 4); crate(g, 0, 0, 0, 1.2, .8, .8, 0, True, (.72, .66, .52)); g.opt = {'dist': 1.}; M.append(g)
    g = G('drum', 5); drum(g, 0, 0, 0); g.opt = {'dist': .9}; M.append(g)
    g = G('drum_rust', 6); drum(g, 0, 0, 0, 1, False, (1.1, 1., .95), 'rust'); g.opt = {'dist': .9}; M.append(g)
    g = G('drums_a', 7); drum(g, 0, 0, 0, .3); drum(g, .64, 0, .1, 1.1, False, (1.1, 1, .95), 'rust'); drum(g, .3, 0, .6, 2.); drum(g, -.8, 0, .75, .5, True, (.75, .8, .66)); g.opt = {'dist': 1.}; g.cover = [(.3, -.7, math.pi, 'wall', .88)]; M.append(g)
    # 목책(ㅅ자 받침에 가로대) + 철조망
    def coil(g, p0, p1, R=.36, turns=9, w=.012, seg=9):
        A, B = Vector(p0), Vector(p1); f = (B - A).normalized(); r = f.cross(Vector((0, 1, 0))).normalized(); u = r.cross(f); n = turns * seg; P = []
        for k in range(n + 1): t = k / n; a = t * turns * 6.28318; q = A.lerp(B, t) + (r * math.cos(a) + u * math.sin(a)) * R * (1 + .10 * nz(t * 9, g.seed)); P.append(q)
        g.set('rust', (1.05, .95, .9), False); g.tube([tuple(p) for p in P], w, 3, False)
        for k in range(2, n, 5): q = P[k]; d = Vector((g.r.uniform(-1, 1), g.r.uniform(-1, 1), g.r.uniform(-1, 1))).normalized() * .045; g.beam(q - d, q + d, w * 1.3)
    g = G('xfence', 11); g.set('wood', (.72, .66, .6), True); g.tube([(-1.5, .62, 0), (0, .60, .01), (1.5, .62, 0)], .05, 6)
    for x in (-1.25, 0, 1.25):
        for sg in (-1, 1): g.set('wood', g.vary((.72, .66, .58), .15)); g.tube([(x + sg * .04, 0, -sg * .62), (x, .62, 0), (x - sg * .04, 1.22, sg * .58)], lambda t: .045 - .008 * t, 6)
    for sg in (-1, 1): g.set('rust', (1.1, 1, .95), False); [g.tube([(-1.5, y + .02 * math.sin(3), sg * z), (-.6, y - .05, sg * z), (.6, y - .06, sg * z), (1.5, y, sg * z)], .006, 3, False) for y, z in ((.25, .38), (.95, .33), (1.15, .5))]
    coil(g, (-1.5, .62, .1), (1.5, .62, -.1), .42, 8, .007); g.opt = {'dist': 1.2}; M.append(g)
    g = G('wire_a', 12)
    for x in (-3, 0, 3): g.set('rust', (1.1, 1, 1), True); g.beam((x, 0, 0), (x + .05, 1.25, .04), .035)
    coil(g, (-3.1, .42, 0), (3.1, .44, 0), .42, 17, .007); coil(g, (-3.0, .42, .85), (3.1, .40, .8), .40, 15, .007); g.set('rust', (1, .95, .9), False); [g.tube([(-3, y, .02), (-1.5, y - .07, 0), (0, y, .02), (1.5, y - .06, 0), (3, y, .02)], .006, 3, False) for y in (.85, 1.15)]; g.opt = {'dist': 1.}; M.append(g)
    # 대전차 고슴도치
    g = G('hedgehog', 13); g.set('rust', (.9, .92, .95), True); L = .95
    def ibeam(a, b, w=.13, t=.018, roll=0):
        A, B = Vector(a), Vector(b); g.beam(A, B, t, w - t * 2, roll); f = (B - A).normalized(); u = Matrix.Rotation(roll, 3, f) @ (f.cross(Vector((0, 1, 0))).normalized().cross(f)); [g.beam(A + u * sg * (w / 2 - t / 2), B + u * sg * (w / 2 - t / 2), w, t, roll) for sg in (-1, 1)]
    for d in (Vector((1, 1, .1)), Vector((-1, 1, .35)), Vector((.05, .9, -1.2))): d.normalize(); ibeam(Vector((0, .66, 0)) - d * L, Vector((0, .66, 0)) + d * L)
    g.set('steel', (.6, .6, .6)); g.box(0, .52, 0, .3, .28, .02); g.opt = {'dist': 1.2, 'gy': .0}; M.append(g)
    # 통나무 벙커(총안 하나, 흙지붕)
    g = G('bunker_log', 14); W, D, H = 3.6, 3.0, 1.55; r = g.r
    for j in range(7):
        y = .11 + j * .215
        for z in (D / 2, -D / 2):
            if z > 0 and j in (4, 5): [g.set('bark', g.vary((.85, .82, .78), .15), True).tube([(x0, y, z), (x1, y, z)], .11, 7, wob=.2) for x0, x1 in ((-W / 2 - .15, -.72), (.72, W / 2 + .15))]
            elif z < 0 and abs(y) < 9: [g.set('bark', g.vary((.85, .82, .78), .15), True).tube([(x0, y, z), (x1, y, z)], .11, 7, wob=.2) for x0, x1 in ((-W / 2 - .15, -.5), (.5, W / 2 + .15))]
            else: g.set('bark', g.vary((.85, .82, .78), .15), True); g.tube([(-W / 2 - .15, y, z), (W / 2 + .15, y + r.uniform(-.02, .02), z)], .11, 7, wob=.2)
        for x in (-W / 2, W / 2): g.set('bark', g.vary((.85, .82, .78), .15), True); g.tube([(x, y + .1, -D / 2 - .1), (x, y + .1, D / 2 + .15)], .105, 7, wob=.2)
    for i in range(16): g.set('bark', g.vary((.8, .78, .74), .15), True); x = -W / 2 - .35 + i * (W + .7) / 15; g.tube([(x, 1.68, -D / 2 - .45), (x, 1.68, D / 2 + .5 + r.uniform(-.1, .1))], .115, 6, wob=.2)
    def cap(u, v): x, z = (u * 2 - 1), (v * 2 - 1); e = max(0, 1 - (abs(x) ** 3 + abs(z) ** 3)) ** .6; return (x * (W / 2 + .62), 1.72 + e * .62 + .10 * fbm(x * 2, z * 2, 3.1), z * (D / 2 + .55) - .05)
    g.set('soil', (1, 1, 1), True); g.sheet(cap, 14, 12, lambda u, v, p: (p.x, -p.z), flip=True); g.set('burlap', BAG); 
    for i in range(6): g.col = g.vary(BAG, .14); g.bag(-1.55 + i * .62, 1.76, D / 2 + .32, r.uniform(-.1, .1), nu=8, nv=5)
    for x, n in ((-1.35, 4), (1.35, 4)): [(setattr(g, 'col', g.vary(BAG, .14)), g.bag(x + r.uniform(-.05, .05), j * .185, D / 2 + .38, r.uniform(-.1, .1), nu=7, nv=4)) for j in range(n)]
    g.set('soil', (.12, .11, .10), False); g.quad((-W / 2, .02, -D / 2 + .15), (-W / 2, .02, D / 2 - .15), (W / 2, .02, D / 2 - .15), (W / 2, .02, -D / 2 + .15)); g.opt = {'dist': 2.2, 'rays': 32}; g.cover = [(0, D / 2 - .5, math.pi, 'window', 1.0)]; g.mg = [(0, D / 2 - .6, math.pi)]; M.append(g)
    # 야전 천막(피라미드형)
    g = G('tent', 15); S, H1, H2 = 2.4, 1.6, 3.3; C = (1.15, 1.12, .95); g.set('canvas', C, True); 
    for k in range(4):
        g.push(0, 0, 0, k * math.pi / 2)
        def side(u, v, o=k): x = (u * 2 - 1) * S; y = v * H1; b = .05 * math.sin(u * 19 + o) * (1 - v) + .05 * nz(u * 4, v * 3, o) - .10 * (1 - (2 * u - 1) ** 2) * math.sin(v * 3.1); return (x, y, S + b * .6 + .16 * (1 - v))
        def roof(u, v, o=k): w = 1 - v; x = (u * 2 - 1) * S * lerp(1.03, .06, v); return (x, lerp(H1 + .02, H2, v) - .16 * math.sin(v * 3.14) * (1 - .5 * (2 * u - 1) ** 2) - .05 * abs(math.sin(u * 9.4)) * w, lerp(S + .1, .1, v))
        g.sheet(side, 10, 4); g.sheet(roof, 10, 7); g.pop()
    g.set('wood', (.6, .55, .5), False); g.tube([(0, 0, 0), (0, H2 + .2, 0)], .05, 6)
    for a in range(8): t = a / 8 * 6.283 + .39; d = Vector((math.cos(t), 0, math.sin(t))); m = max(abs(d.x), abs(d.z)); e = d / m * S; g.set('straw', (.8, .75, .6), False); g.tube([(e.x, H1, e.z), (e.x + d.x * 1.1, .05, e.z + d.z * 1.1)], .012, 3, False); g.set('wood', (.6, .55, .5)); g.beam((e.x + d.x * 1.08, -.1, e.z + d.z * 1.08), (e.x + d.x * 1.18, .22, e.z + d.z * 1.18), .05)
    g.opt = {'dist': 2.4, 'rays': 28}; M.append(g)
    # 전봇대
    def pole(name, h, seed, broken=0):
        g = G(name, seed); g.set('wood', (.62, .56, .50), True); top = h * (1 - broken); g.tube([(0, -.4, 0), (.02, h * .5, .02), (.05, top, .03)], lambda t: .135 - .04 * t * top / h, 8, wob=.12); 
        if not broken:
            for y in (h - .35, h - .95): g.set('wood', (.6, .55, .5)); g.box(.04, y, .13, 1.7, .10, .09, 'x', .004); g.set('plaster', (1.6, 1.6, 1.55), False); [g.lathe(x, y + .10, .13, [(.012, 0), (.03, .03), (.045, .05), (.03, .08), (.04, .10), (.001, .14)], 6) for x in (-.72, -.42, .42, .72)]
            g.set('rust', (1, 1, 1), False); [g.beam((sg * .55, h - .9, .15), (0, h - 1.45, .12), .03, .008) for sg in (-1, 1)]; [g.beam((-.13, 1.8 + k * .42, .0), (.13, 1.8 + k * .42 + .02, .0), .018) for k in range(0, 9)]
            g.pts = {f'w{i}': (x, y + .21, .13) for i, (x, y) in enumerate([(x, y) for y in (h - .35, h - .95) for x in (-.72, -.42, .42, .72)])}
        else:
            for k in range(7): a = k * .9; g.set('wood', (1.1, 1., .85), False); g.beam((.05 + .05 * math.cos(a), top - .1, .03 + .05 * math.sin(a)), (.05 + .08 * math.cos(a), top + g.r.uniform(.15, .55), .03 + .08 * math.sin(a)), .035, .02, taper=.2)
        g.opt = {'dist': 1.4}; return g
    M += [pole('pole', 7.6, 16), pole('pole_broken', 7.6, 17, .62)]
    # 나무 표지판, 삽·군용 물통 더미, 들것 같은 작은 것
    g = G('sign', 18); g.set('wood', (.7, .64, .56), True); g.box(0, 0, 0, .09, 1.7, .09, 'y'); g.set('plank', (.95, .92, .84)); g.box(.12, 1.25, .06, .95, .26, .03, 'x', .01); g.push(0, .95, .06, 0, 0, .05); g.box(-.10, 0, 0, .8, .22, .03, 'x', .01); g.pop(); g.opt = {'dist': .8}; M.append(g)
    g = G('gear_a', 19); r = g.r; crate(g, -.4, 0, 0, .46, .19, .16, .2, True, (.55, .6, .42)); crate(g, -.38, .20, .02, .46, .19, .16, -.1, True, (.55, .6, .42)); crate(g, .2, 0, .25, .46, .19, .16, 1.2, False, (.55, .6, .42), 1); g.set('steel', (.7, .75, .6), True); g.box(.55, 0, -.15, .17, .46, .34, 'y', .004); g.set('canvas', (1.1, 1.05, .9)); g.bag(-.95, 0, .1, .5, .5, .34, .3, 7, 5); g.bag(.05, 0, -.45, 1.4, .46, .3, .24, 7, 5); g.set('wood', (.8, .72, .6)); g.tube([(-1.1, .03, -.5), (-.2, .05, -.75)], .016, 5); g.set('steel', (.6, .6, .6)); g.box(-.05, .02, -.79, .24, .02, .2, None, .01); g.opt = {'dist': .8}; M.append(g)
    save('mil', M, 40)
main()
