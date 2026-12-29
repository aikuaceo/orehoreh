# vship.py — 배 부속: 선체(늑골 단면을 이어 붙임), 난간, 환기통, 닻, 계선주, 구명부환, 구명정, 사다리, 문, 창, 함포, 마스트
from vkit import *
from vparts import *

def hull_sections(secs, v=None):
    """secs=[(z, [(x,y)… 용골→갑판 가장자리])…] 뒤→앞. 좌우를 이어 닫힌 고리로"""
    S = []
    for z, h in secs:
        zf = (lambda y: z) if not callable(z) else z
        S.append([(x, y, zf(y)) for x, y in h] + [(-x, y, zf(y)) for x, y in h[::-1] if x > 1e-6])
    return S
def rails(v, path, h=1.0, sp=1.8, mat='navy', node='hull', key='rl', rows=(1.0, .55), r=.016, chain=False):
    """난간: 기둥과 줄. path=[(x,y,z)…]"""
    P = [np.array(p, float) for p in path]; seg = [np.linalg.norm(b - a) for a, b in zip(P[:-1], P[1:])]; n = max(2, int(sum(seg) / sp) + 1)
    for i in range(n):
        d = sum(seg) * i / (n - 1); k = 0
        while k < len(seg) - 1 and d > seg[k] + 1e-6: d -= seg[k]; k += 1
        q = P[k] + (P[k + 1] - P[k]) * (d / seg[k]); v.add(tube([tuple(q), tuple(q + (0, h, 0))], r, 4, caps=False), mat, node, detail=1, share=key + 'post', uvk=.6)
    for f in rows: v.add(tube([tuple(p + (0, h * f, 0)) for p in P], r * .62, 4, caps=False), mat, node, detail=1 if f == rows[0] else 2, uvk=.4)
def mushroom(r=.18, h=.35, mat='navy'): return [(lathe([(r * .55, 0), (r * .55, h * .62), (r * .60, h * .64), (r, h * .60), (r * 1.02, h * .70), (r * .85, h * .90), (r * .4, h), (0, h * 1.01)], 14, sharp=50), mat, 1, dict(uvk=.8))]
def cowl(r=.16, h=.75, mat='navy'):
    """나팔 모양 환기통. 입은 +z"""
    p = [(0, 0, 0), (0, h * .6, 0), (0, h * .82, .02), (0, h * .97, r * .7), (0, h * 1.0, r * 1.4)]; return [(tube(p, r * .62, 10, caps=False, rfun=lambda t: 1 + 1.0 * max(0, t - .55) ** 1.2), mat, 1, dict(uvk=.7)), (cyl(r * .92, .02, 10, 'z', at=(0, h * 1.0, r * 1.25)), 'dark', 1, dict(uvk=.4))]
def bitts(s=1.0, mat='navy'): return [(boxb(-.22 * s, .22 * s, 0, .04 * s, -.10 * s, .10 * s, .01), mat, 1, dict(uvk=.6))] + [(lathe([(.06 * s, .04 * s), (.055 * s, .22 * s), (.072 * s, .24 * s), (.072 * s, .27 * s), (0, .28 * s)], 10, at=(x * s, 0, 0), sharp=50), mat, 1, dict(uvk=.7, nm='b')) for x in (-.13, .13)]
def cleat(s=1.0, mat='navy'): return [(tube([(0, .05 * s, -.16 * s), (0, .07 * s, -.05 * s), (0, .07 * s, .05 * s), (0, .05 * s, .16 * s)], .022 * s, 6), mat, 1), (boxb(-.03 * s, .03 * s, 0, .06 * s, -.05 * s, .05 * s, .008), mat, 1)]
def lifering(R=.36): return [(torus(R, .055, 18, 6, 'z'), 'white', 1, dict(uvk=.8))]
def anchor(s=1.0): return [(tube([(0, 0, 0), (0, -1.1 * s, 0)], .06 * s, 6), 'metal', 1), (boxb(-.38 * s, .38 * s, -1.25 * s, -1.05 * s, -.09 * s, .09 * s, .03), 'metal', 1)] + [(orient(loft([[(x * s - .09 * s, -1.15 * s, .04 * s), (x * s + .09 * s, -1.15 * s, .04 * s), (x * s + .09 * s, -1.15 * s, .16 * s), (x * s - .09 * s, -1.15 * s, .16 * s)], [(x * s * 1.05 - .02, -.45 * s, .22 * s), (x * s * 1.05 + .02, -.45 * s, .22 * s), (x * s * 1.05 + .02, -.45 * s, .26 * s), (x * s * 1.05 - .02, -.45 * s, .26 * s)]])), 'metal', 1, dict(nm='fl')) for x in (-.28, .28)]
def wt_door(w=.68, h=1.6, mat='navy'): return [(prism(rounded_rect(w, h, .10, 2, (0, h / 2 + .15)), 0, .04, 'z', bev=.012, ang=50), mat, 1, dict(uvk=.9, nm='d%.1f' % w)), (tube([(-w * .25, h * .62, .05), (0, h * .55, .07), (w * .25, h * .62, .05)], .012, 4), mat, 2)]
def porthole(r=.15, mat='navy'): return [(lathe([(r * 1.35, 0), (r * 1.35, .02), (r * 1.05, .035), (r, .02), (r, .008)], 12, 'z', sharp=50), 'brass' if mat is None else mat, 1, dict(uvk=.8)), (cyl(r, .012, 12, 'z', at=(0, 0, .008)), 'glass', 1)]
def inflatable(L=2.4, W=1.5, r=.22, mat='canvas'):
    """타원 뗏목(카알리 뗏목)"""
    n = 18; P = [(W / 2 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .7, 0, L / 2 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .7) for a in np.arange(n) * TAU / n]; return [(tube(P, r, 7, closed=True), mat, 1, dict(uvk=.7)), (boxb(-W / 2 + r, W / 2 - r, -.05, -.01, -L / 2 + r, L / 2 - r), 'woodp', 1, dict(planks=8, axisp='z', grain='x', uvk=.5))]
def lifeboat(L=5.5, W=1.7, H=.75, cover=True, mat='white'):
    S = []; n = 7
    for i in range(9):
        t = i / 8 * 2 - 1; w = W / 2 * (1 - abs(t) ** 2.6) ** .7 + .015; y1 = H * (1 + .16 * t * t); y0 = .32 * abs(t) ** 4 * H; S.append([(w * math.sin(a), y0 + (y1 - y0) * (1 - math.cos(a)), t * L / 2) for a in np.linspace(-math.pi / 2, math.pi / 2, 9)])
    o = [(orient(loft(S)), mat, 0, dict(uvk=.7, smooth=60))]
    if cover: o.append((orient(loft([[(p[0] * 1.02, p[1] + (.12 * (1 - abs(2 * j / 4 - 1)) * W if 0 < j < 4 else 0), p[2]) for j, p in enumerate([s[0], (s[0][0] * .5, s[0][1], s[0][2]), (0, s[0][1], s[0][2]), (s[-1][0] * .5, s[-1][1], s[-1][2]), s[-1]])] for s in S], cap0=False, cap1=False, closed=False)), 'canvas', 0, dict(uvk=.6, smooth=60, nm='cov')))
    return o
def davit(h=2.0, r=.05, reach=.9, mat='navy'): return [(tube([(0, 0, 0), (0, h * .75, 0), (reach * .3, h * .95, 0), (reach, h, 0)], r, 6), mat, 1, dict(uvk=.5)), (tube([(reach, h, 0), (reach, h * .45, 0)], .012, 3), 'rope', 2)]
def prop(R=.4, blades=3, mat='brass'):
    o = [(lathe([(0, -.16), (R * .16, -.14), (R * .20, .06), (R * .12, .16), (0, .18)], 10, 'z'), mat, 1)]
    for i in range(blades): b = orient(thicken(grid(lambda u, w: (R * (.12 + .88 * w) * 1.0, R * .30 * math.sin(math.pi * min(1, w * .8 + .2)) * (u - .5) * 2 * .8, R * .24 * (u - .5) * (1.2 - w)), 3, 4), R * .02)); o.append((b.rot('z', i * 360 / blades), mat, 1, dict(nm='bl')))
    return o

# ───────── 큰 배 ─────────
class Hull:
    """선도로 만든 선체. st=길이 비율(0 고물 … 1 이물), lv=[(고물 z, 이물 z, [반폭…], y(s))…] 아래→위. 맨 위 단이 갑판(또는 뱃전) 끝"""
    def __init__(s, st, lv): s.st = st; s.lv = lv; s.P = [[(b[i], y(t) if callable(y) else y, lerp(z0, z1, t)) for i, t in enumerate(st)] for z0, z1, b, y in lv]
    def fine(s, n):
        """길이 방향으로 촘촘하게(부드러운 곡선)"""
        from scipy.interpolate import PchipInterpolator as PC
        t = np.array(s.st); q = np.unique(np.concatenate([np.linspace(0, 1, n), [1 - .5 / n, .985]])); o = []
        for z0, z1, b, y in s.lv: f = PC(t, np.array(b, float)); o.append((z0, z1, [float(f(k)) for k in q], y))
        return Hull(list(map(float, q)), o)
    def x(s, z, y=None):
        """그 자리(z, y)의 반폭"""
        X = [float(np.interp(z, [p[2] for p in r], [p[0] for p in r])) for r in s.P]; Y = [float(np.interp(z, [p[2] for p in r], [p[1] for p in r])) for r in s.P]
        return X[-1] if y is None else float(np.interp(y, Y, X))
    def y(s, z, k=-1): r = s.P[k]; return float(np.interp(z, [p[2] for p in r], [p[1] for p in r]))
    def side(s, sg, k0=0, k1=None):
        R = s.P[k0:k1]; n = len(s.st); m = M([(sg * x, y, z) for r in R for x, y, z in r], [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in range(len(R) - 1) for i in range(n - 1)]); return m if sg < 0 else m.flip()
    def transom(s, k0=0, k1=None): R = s.P[k0:k1]; L = [r[0] for r in R]; m = M([(x, y, z) for x, y, z in L] + [(-x, y, z) for x, y, z in L[::-1]], [tuple(range(2 * len(L)))]); return m if face_normals(m)[0][0][2] < 0 else m.flip()
    def deck(s, k=-1, inset=.02, dy=-.01, z0=-1e9, z1=1e9, yf=None, camber=.0):
        """갑판 면(단 k 의 가장자리를 따라)"""
        r = [(max(x - inset, .004), y, z) for x, y, z in s.P[k]]; Z = [p[2] for p in r]; zz = sorted({max(z0, Z[0]), min(z1, Z[-1])} | {z for z in Z if z0 < z < z1}); f = lambda z, c: float(np.interp(z, Z, [p[c] for p in r])); v = []
        for z in zz: x = f(z, 0); y = (yf(z) if yf else f(z, 1)) + dy; v += [(-x, y, z), (0, y + camber * x, z), (x, y, z)]
        return M(v, [(i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j) for i in range(len(zz) - 1) for j in (0, 1)])
    def wall(s, sg, z0, z1, h0, h1, dx0=0.0, dx1=0.0, n=14, th=.0, k=-1):
        """갑판 가장자리를 따라 세운 벽(이물 선루 옆판, 뱃전). h0..h1 = 갑판 끝에서의 높이(수나 z 함수)"""
        f = lambda h, z: h(z) if callable(h) else h; Z = np.linspace(z0, z1, n); m = M([(sg * (s.x(z) + dx0), s.y(z, k) + f(h0, z), z) for z in Z] + [(sg * (s.x(z) + dx1), s.y(z, k) + f(h1, z), z) for z in Z], [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)])
        m = m if np.dot(face_normals(m)[0].mean(0), (sg, 0, .3)) > 0 else m.flip(); return thicken(m, th) if th else m
    def line(s, z0, z1, n=10, k=-1, dx=0, dy=0, sg=1): return [(sg * (float(np.interp(z, [p[2] for p in s.P[k]], [p[0] for p in s.P[k]])) + dx), s.y(z, k) + dy, z) for z in np.linspace(z0, z1, n)]

def steps(w, h, run, n=7, mat='navy', hand=True):
    """가파른 쇠 계단. 아래 (0,0,0) → 위 (0,h,-run)"""
    o = [(orient(prism([(0, 0), (.14, 0), (-run + .14, h), (-run, h)], x - .012, x + .012, 'x')), mat, 1, dict(uvk=.5, nm='s')) for x in (-w / 2, w / 2)] + [(boxb(-w / 2, w / 2, h * (i + 1) / (n + 1) - .012, h * (i + 1) / (n + 1) + .012, -run * (i + 1) / (n + 1) - .05, -run * (i + 1) / (n + 1) + .15), mat, 1, dict(uvk=.5, nm='t')) for i in range(n)]
    if hand: o += [(tube([(x, .05, .1), (x, .95, .05), (x, h + .9, -run + .02)], .014, 4), mat, 2, dict(uvk=.5, nm='h')) for x in (-w / 2, w / 2)]
    return o
def rungs(h, w=.38, mat='navy', sp=.32):
    """벽에 붙은 수직 사다리"""
    return [(tube([(x, 0, 0), (x, h, 0)], .014, 4), mat, 1, dict(uvk=.5, nm='r')) for x in (-w / 2, w / 2)] + [(tube([(-w / 2, y, 0), (w / 2, y, 0)], .010, 4), mat, 2, dict(uvk=.5, nm='g')) for y in np.arange(sp * .6, h, sp)]
def windlass(s=1.0, mat='navy'):
    """닻 감는 기계"""
    o = [(boxb(-.75 * s, .75 * s, 0, .10 * s, -.42 * s, .42 * s, .02), mat, 0, dict(uvk=.6)), (cyl(.075 * s, 1.9 * s, 10, 'x', at=(0, .46 * s, .06 * s)), 'metal', 0, dict(uvk=.6)), (boxb(-.22 * s, .22 * s, .08 * s, .62 * s, -.38 * s, .02 * s, .05), mat, 0, dict(uvk=.8)), (cyl(.17 * s, .34 * s, 12, 'z', at=(0, .40 * s, -.52 * s), bev=.02), mat, 1, dict(uvk=.7))]
    for x in (-.46, .46): o += [(lathe([(.10 * s, -.10 * s), (.24 * s, -.10 * s), (.24 * s, -.07 * s), (.15 * s, -.03 * s), (.15 * s, .03 * s), (.24 * s, .07 * s), (.24 * s, .10 * s), (.10 * s, .10 * s)], 14, 'x', at=(x * s, .46 * s, .06 * s), sharp=50), 'metal', 0, dict(uvk=.8, nm='g')), (boxb((x - .20) * s, (x - .15) * s, .08 * s, .58 * s, -.12 * s, .24 * s, .01), mat, 1, dict(uvk=.6, nm='b'))]
    for x in (-.86, .86): o.append((lathe([(.05 * s, -.14 * s), (.16 * s, -.13 * s), (.10 * s, -.05 * s), (.10 * s, .05 * s), (.16 * s, .13 * s), (.05 * s, .14 * s)], 12, 'x', at=(x * s, .46 * s, .06 * s), sharp=60), 'metal', 1, dict(uvk=.7, nm='w')))
    return o
def chain(pts, r=.035, mat='metal', step=None):
    """굵은 닻사슬(마디를 번갈아 눕힌 고리)"""
    P = np.array(pts, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); T = np.concatenate([[0], np.cumsum(seg)]); st = step or r * 5.2; o = []; n = int(T[-1] / st)
    for i in range(n):
        d = (i + .5) * T[-1] / n; k = min(len(seg) - 1, int(np.searchsorted(T, d, 'right')) - 1); q = P[k] + (P[k + 1] - P[k]) * ((d - T[k]) / seg[k]); D = (P[k + 1] - P[k]) / seg[k]; X = np.cross((0, 1., 0), D); X /= np.linalg.norm(X) + 1e-9; U = np.cross(D, X)
        if i % 2: X, U = U, -X
        L = st * .62; W = r * 1.35; m = tube([(-W, 0, -L * .6), (-W, 0, L * .6), (0, 0, L), (W, 0, L * .6), (W, 0, -L * .6), (0, 0, -L)], r * .55, 4, closed=True); o.append((m.mat3(np.stack([X, U, D], 1), tuple(q)), mat, 1, dict(uvk=.6, nm='c')))
    return o
def searchlight(r=.24, mat='navy'): return [(lathe([(0, -.26), (r * .8, -.22), (r, -.08), (r, .12), (r * 1.05, .13), (r * 1.05, .16), (r * .92, .165)], 14, 'z', sharp=50), mat, 0, dict(uvk=.7)), (lathe([(r * .92, .15), (0, .18)], 14, 'z'), 'lamp', 0, dict(uvk=.8)), (tube([(-r * 1.15, 0, 0), (-r * 1.15, -r * 1.1, 0), (0, -r * 1.35, 0), (r * 1.15, -r * 1.1, 0), (r * 1.15, 0, 0)], .022, 5), mat, 1), (cyl(.05, .5, 8, at=(0, -r * 1.35 - .25, 0)), mat, 1)]
def hatch(w, l, h=.35, mat='navy', cover='canvas', wedges=True):
    """화물창 덮개: 테두리와 방수포"""
    o = [(boxb(-w / 2, w / 2, 0, h, -l / 2, l / 2, .03), mat, 0, dict(uvk=.7)), (grid(lambda u, t: ((u - .5) * (w + .06), h + .05 + .03 * math.sin(u * 9) * math.sin(t * 7) + .10 * (1 - abs(2 * u - 1) ** 3) * (1 - abs(2 * t - 1) ** 4), (.5 - t) * (l + .06)), 6, 8), cover, 0, dict(uvk=.7, wrinkle=.8, smooth=60))]
    if wedges: o += [(boxb(x - .02, x + .02, h * .35, h * .75, l / 2, l / 2 + .05), 'metal', 2, dict(uvk=.4, nm='w')) for x in np.linspace(-w / 2 + .2, w / 2 - .2, max(2, int(w / .7)))]
    return o
def winch(s=1.0, mat='navy'): return [(boxb(-.6 * s, .6 * s, 0, .08 * s, -.5 * s, .5 * s, .01), mat, 0, dict(uvk=.5)), (lathe([(.10 * s, -.42 * s), (.30 * s, -.42 * s), (.30 * s, -.38 * s), (.17 * s, -.36 * s), (.17 * s, .36 * s), (.30 * s, .38 * s), (.30 * s, .42 * s), (.10 * s, .42 * s)], 14, 'x', at=(0, .42 * s, 0), sharp=50), 'metal', 0, dict(uvk=.7)), (boxb(-.56 * s, -.44 * s, .06 * s, .75 * s, -.34 * s, .34 * s, .03), mat, 0, dict(uvk=.6)), (boxb(.44 * s, .56 * s, .06 * s, .75 * s, -.34 * s, .34 * s, .03), mat, 0, dict(uvk=.6)), (cyl(.13 * s, .5 * s, 10, 'z', at=(-.70 * s, .30 * s, 0), bev=.02), mat, 1, dict(uvk=.6))]
def mast_boom(v, at, h, booms, node='hull', r=.26, mat='mast', key='mb', table=.55):
    """짐 싣는 돛대: 기둥 + 붐(하역 막대) + 줄. booms = [(x쪽, 끝점 (x,y,z))…]"""
    x, y, z = at; v.add(lathe([(r, 0), (r, h * .5), (r * .8, h * .72), (r * .55, h), (0, h + .05)], 12, at=at, sharp=60), mat, node, uvk=.6, share=key + 'm'); v.add(boxb(x - 1.3, x + 1.3, y + h * table - .12, y + h * table + .12, z - .16, z + .16, .03), mat, node, uvk=.5, share=key + 't')
    for sx, e in booms:
        a = np.array((x + sx * 1.0, y + 1.3, z + (.45 if e[2] > z else -.45))); b = np.array(e, float); v.add(tube([tuple(a), tuple(lerp(a, b, .5)), tuple(b)], .13, 8, rfun=lambda t: .75 + .5 * (1 - abs(2 * t - 1))), mat, node, uvk=.5, share='%sb%d%d' % (key, sx, e[2] > z)); v.add(tube([tuple(b), (x + sx * .9, y + h * table + .1, z)], .018, 3), 'cable', node, detail=1, uvk=.3); v.add(tube([tuple(b), (b[0], b[1] - 1.6, b[2])], .016, 3), 'cable', node, detail=1, uvk=.3); v.add(boxb(b[0] - .08, b[0] + .08, b[1] - 1.9, b[1] - 1.6, b[2] - .06, b[2] + .06, .02), 'metal', node, detail=1, share=key + 'k', uvk=.5)
def flagmesh(v, at, w, h, node='flag', fly=-1, key='flag'):
    """바람에 날리는 깃발. at=깃대 쪽 위 모서리, fly=-1 이면 뒤(-z)로 날린다"""
    f = lambda sg: lambda a, b: (at[0] + sg * .004 + .10 * w / 1.5 * math.sin(a * 5.2 - .4) * a ** .6, at[1] - b * h - .06 * a * a * h, at[2] + fly * a * w * .97); m = grid(f(1), 10, 5); m2 = grid(f(-1), 10, 5).flip()
    if np.dot(face_normals(m)[0].mean(0), (1, 0, 0)) < 0: m, m2 = grid(f(1), 10, 5).flip(), grid(f(-1), 10, 5)
    v.add(m, 'flag', node, smooth=70, nocull=1, uvk=2.0, noocc=1); v.add(m2, 'flag', node, smooth=70, nocull=1, uvk=2.0, noocc=1)

def gun3in(v, at, tn='turret', gn='gun', bn='barrel', mat='navy'):
    """3인치 50구경장 함포(Mk 20 받침). at = 갑판 위 받침 가운데. 포이 높이 1.42 m, 포구는 축 앞 3.45 m"""
    X, Y, Z = at; ty = Y + 1.42; A = lambda m: m.at((X, Y, Z)); T = lambda m: m.at((X, ty, Z))
    v.add(A(lathe([(.78, 0), (.78, .05), (.74, .07), (.60, .08), (.52, .14), (.44, .62), (.46, .66), (.46, .72)], 24, sharp=45)), mat, 'hull', uvk=1.1); v.stamps.append(([(X + .70 * math.cos(a), Y + .065, Z + .70 * math.sin(a)) for a in np.arange(16) * TAU / 16], .026, .018))
    v.add(A(lathe([(0, .72), (.50, .72), (.52, .75), (.52, .82), (.46, .85), (0, .85)], 24, sharp=45)), mat, tn, uvk=1.0)
    for s in (1, -1): v.add(A(orient(prism([(-.34, .84), (.30, .84), (.22, 1.20), (.13, 1.54), (-.13, 1.54), (-.20, 1.25)], *sorted((s * .235, s * .30)), 'x', bev=.014))), mat, tn, uvk=1.0, tint=.5); v.add(T(cyl(.10, .05, 14, 'x', at=(s * .315, 0, 0), bev=.012)), mat, tn, detail=1, share='g3t')
    v.add(A(boxb(-.24, .24, .84, 1.02, -.30, .26, .02)), mat, tn, uvk=.7)
    # 조준수·선회수 자리, 손바퀴, 조준경
    for s in (1, -1):
        v.add(A(tube([(s * .28, .92, -.10), (s * .55, .80, -.30), (s * .64, .62, -.52)], .035, 7)), mat, tn, detail=0, uvk=.6); v.add(A(lathe([(0, 0), (.17, .01), (.19, .05), (.15, .06), (0, .045)], 12, at=(s * .64, .62, -.55), sharp=60)), 'metal', tn, share='g3s', uvk=.9); v.add(A(tube([(s * .64, .60, -.56), (s * .64, .34, -.44), (s * .56, .12, -.16), (s * .42, .10, -.02)], .025, 6)), mat, tn, detail=1, uvk=.5); v.add(A(boxb(*sorted((s * .44, s * .74)), .09, .115, -.10, .18, .01)), mat, tn, detail=1, share='g3f', uvk=.7, meshgrid=.05)
        v.add(A(torus(.15, .014, 16, 5, 'x').at((s * .50, 1.12, -.12))), 'metal', tn, share='g3w', uvk=.9); [v.add(A(tube([(s * .50, 1.12, -.12), (s * .50, 1.12 + .15 * math.cos(a), -.12 + .15 * math.sin(a))], .010, 4)), 'metal', tn, detail=1, share='g3p', uvk=.6) for a in (0, 2.094, 4.189)]; v.add(A(tube([(s * .30, 1.12, -.12), (s * .58, 1.12, -.12)], .020, 6)), 'metal', tn, detail=1, share='g3a%d' % s); v.add(A(boxb(*sorted((s * .30, s * .44)), 1.00, 1.24, -.22, .02, .02)), mat, tn, detail=1, share='g3b', uvk=.8)
        v.add(T(tube([(s * .30, .30, .10), (s * .42, .34, .06), (s * .44, .34, -.02)], .018, 6)), mat, gn, detail=1); v.add(T(cyl(.030, .46, 10, 'z', at=(s * .44, .36, .06), bev=.006)), 'black', gn, detail=0, share='g3o', uvk=.8); v.add(T(cyl(.040, .07, 10, 'z', at=(s * .44, .36, -.19), bev=.01)), 'black', gn, detail=1, share='g3e', uvk=.8)
    # 미끄럼틀, 주퇴 원통, 포신, 포미
    v.add(T(orient(loft([[(x * w, y * h, z) for x, y in ((-1, -1), (1, -1), (1, .75), (.55, 1), (-.55, 1), (-1, .75))] for z, w, h in ((-.62, .17, .17), (-.55, .19, .19), (.50, .19, .19), (.92, .165, .165), (.98, .15, .15))]))), mat, gn, tint=.5, uvk=1.0); v.add(T(cyl(.085, 1.15, 14, 'z', at=(0, .275, .22), bev=.015)), mat, gn, uvk=.9); v.add(T(cyl(.05, .16, 10, 'z', at=(0, .275, .86), bev=.01)), 'metal', gn, detail=1); v.add(T(boxb(-.11, .11, .15, .30, .55, .70, .02)), mat, gn, detail=1)
    v.stamps.append(([(X + s * .19, ty + y, Z + z) for s in (1, -1) for y in (-.12, .10) for z in np.linspace(-.45, .80, 7)], .015, .010))
    v.add(T(lathe([(.150, .90), (.142, 1.02), (.128, 1.45), (.112, 1.50), (.088, 2.6), (.074, 3.28), (.084, 3.33), (.092, 3.40), (.092, 3.45), (.040, 3.455)], 18, 'z', sharp=50)), 'gunmetal', bn, uvk=.9, tint=.5); v.add(T(lathe([(.040, 3.455), (.038, 2.9), (0, 2.9)], 12, 'z')), 'dark', bn, uvk=.3)
    v.add(T(boxb(-.15, .15, -.17, .16, -1.02, -.60, .025)), 'metal', bn, uvk=1.0, color=(104, 104, 100)); v.add(T(cyl(.055, .012, 14, 'z', at=(0, 0, -1.024))), 'dark', bn, detail=1); v.add(T(tube([(.15, -.02, -.80), (.24, .02, -.82), (.28, .16, -.84)], .016, 5)), 'metal', bn, detail=1); v.add(T(boxb(-.07, .07, -.32, -.15, -.98, -.66, .012)), 'metal', bn, detail=1); v.add(T(orient(prism([(-1.5, -.24), (-1.02, -.20), (-1.02, -.17), (-1.5, -.20)], -.10, .10, 'x'))), 'metal', gn, detail=1, uvk=.6)
