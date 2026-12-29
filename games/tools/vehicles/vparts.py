# vparts.py — 여러 탈것이 함께 쓰는 부속(바퀴, 볼트, 손잡이, 공구, 드럼통, 기름통, 상자, 방수포, 전조등 …)
# 각 함수는 [(메시, 재질, 상세단계), …] 를 돌려준다. put(v, 이름, 부속, at=…, ry=…) 로 붙이면 같은 이름끼리 텍스처를 함께 쓴다.
import math, numpy as np
from vkit import *

def xf(m, at=(0, 0, 0), ry=0, rx=0, rz=0, s=1, mx=False):
    if s != 1: m = m.scale(s) if not isinstance(s, (tuple, list)) else m.scale(*s)
    if mx: m = m.mx()
    if rz: m = m.rot('z', rz)
    if rx: m = m.rot('x', rx)
    if ry: m = m.rot('y', ry)
    return m.at(at)

def put(v, name, parts, at=(0, 0, 0), node='hull', ry=0, rx=0, rz=0, s=1, mx=False, detail=None, share=True, uvk=1.0, variant='', basis=None, **opt):
    r = []
    for i, p in enumerate(parts):
        m, mat = p[0], p[1]; d = p[2] if len(p) > 2 else 0; extra = p[3] if len(p) > 3 else {}
        q = xf(m, at, ry, rx, rz, s, mx)
        if basis is not None: q = xf(m, (0, 0, 0), ry, rx, rz, s, mx).mat3(basis, at)
        kw = dict(opt); kw.update(extra); uk = kw.pop('uvk', 1.0) * uvk; vn = kw.pop('nm', '')
        r.append(v.add(q, mat, node, detail=max(d, detail or 0), share=(name + str(i)) if share else None, uvk=uk, variant=variant, ref=m, **kw))
    return r

def frame(n, up=(0, 1, 0)):
    """법선 n 이 새 y축이 되는 회전 행렬(경사면에 부속 붙이기)"""
    n = np.array(n, float); n /= np.linalg.norm(n); u = np.array(up, float)
    if abs(np.dot(u, n)) > .97: u = np.array((0, 0, 1.0))
    x = np.cross(u, n); x /= np.linalg.norm(x); z = np.cross(x, n); return np.stack([x, n, z], 1)

# ───────── 작은 것 ─────────
def bolt(r=.016, h=.012): return [(lathe([(r, 0), (r * .92, h), (0, h * 1.05)], 6, sharp=30), 'paint', 2, dict(uvk=.8, wear=.6))]
def rivet(r=.012): return [(dome(r, r * .6, 6, 2, cap=False), 'paint', 2, dict(uvk=.7, wear=.6))]
def handle(w=.2, h=.05, r=.009, n=5, mat='paint'): return [(tube([(-w / 2, 0, 0), (-w / 2, h * .8, 0), (-w / 2 + h * .35, h, 0), (w / 2 - h * .35, h, 0), (w / 2, h * .8, 0), (w / 2, 0, 0)], r, n, caps=False), mat, 1, dict(wear=.5))]
def eye(R=.035, r=.012): return [(torus(R, r, 10, 5, 'x').at((0, R, 0)), 'paint', 1)]
def hook(s=1.0):
    p = [(0, 0, -.01), (0, 0, .06), (0, -.022, .1), (0, -.06, .108), (0, -.09, .08), (0, -.088, .045)]; return [(tube([(x * s, y * s, z * s) for x, y, z in p], .02 * s, 5, rfun=lambda t: 1.15 - .5 * t), 'paint', 1)]
def shackle(s=1.0):
    p = [(-.05, 0, 0), (-.05, -.05, .03), (-.035, -.1, .06), (0, -.12, .07), (.035, -.1, .06), (.05, -.05, .03), (.05, 0, 0)]
    return [(tube([(x * s, y * s, z * s) for x, y, z in p], .016 * s, 6, up=(0, 0, 1)), 'metal', 1), (cyl(.016 * s, .15 * s, 6, 'x'), 'metal', 1)]
def headlight(r=.09, d=.11, mat='paint', guard=False, n=14):
    o = [(lathe([(0, -d), (r * .45, -d * .92), (r * .82, -d * .5), (r, -d * .08), (r * 1.06, -d * .04), (r * 1.06, .012), (r * .94, .014)], n, 'z'), mat, 0), (lathe([(r * .94, .01), (r * .6, .026), (0, .034)], n, 'z', sharp=80), 'lamp', 0)]
    if guard: o.append((tube([(-r * 1.25, -r * 1.1, 0), (-r * 1.25, r * .7, .03), (0, r * 1.35, .05), (r * 1.25, r * .7, .03), (r * 1.25, -r * 1.1, 0)], .008, 5), mat, 1))
    return o
def taillight(r=.035): return [(cyl(r, .05, 8, 'z', bev=.006), 'paint', 1), (lathe([(r * .75, .025), (0, .034)], 8, 'z'), 'lampred', 1)]

def strap(R, w=.035, t=.008, n=16, axis='z', at=(0, 0, 0)):
    """통을 감는 납작한 띠"""
    return lathe([(R - .002, -w / 2), (R + t, -w * .3), (R + t, w * .3), (R - .002, w / 2)], n, axis, at, sharp=80)
def path_len(p): p = np.array(p); return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
def cable(pts, r=.014, n=5, k=5, loops=True, mat='cable'):
    """견인 밧줄: 처지는 곡선과 양 끝 고리"""
    p = smooth_path(pts, k); o = [(tube(p, r, n), mat, 0, dict(wear=.0, twist=1))]
    if loops:
        for a, b in ((p[0], p[1]), (p[-1], p[-2])):
            d = np.array(a) - np.array(b); d /= np.linalg.norm(d); up = np.array((0, 1, 0.0)); s = np.cross(d, up); s /= np.linalg.norm(s) + 1e-9; L = [np.array(a) + d * (t * .11) + s * w * .032 for t, w in ((0, .3), (.45, 1), (.9, .7), (1.05, 0), (.9, -.7), (.45, -1), (0, -.3))]
            o.append((tube([tuple(x) for x in L], r * .95, n), mat, 1, dict(wear=.3)))
            o.append((cyl(r * 1.9, .09, 6, 'z').mat3(np.stack([s, np.cross(d, s), d], 1), tuple(np.array(a) - d * .03)), 'metal', 1))
    return o

# ───────── 공구 ─────────
def shovel(L=1.05):
    bl = loft([[(-.075, .004, 0), (.075, .004, 0), (.075, -.004, 0), (-.075, -.004, 0)], [(-.105, .016, .05), (.105, .016, .05), (.105, .008, .05), (-.105, .008, .05)], [(-.1, .006, .2), (.1, .006, .2), (.1, -.002, .2), (-.1, -.002, .2)], [(-.03, .0, .29), (.03, .0, .29), (.03, -.008, .29), (-.03, -.008, .29)]])
    return [(bl, 'metal', 1), (tube([(0, .02, .1), (0, .025, -.05), (0, .02, -L + .3)], .016, 6), 'wood', 1), (box(.11, .025, .03, (0, .02, -L + .3), .006), 'wood', 1)]
def axe(L=.85):
    hd = prism([(-.02, -.035), (.03, -.045), (.1, -.075), (.1, .075), (.03, .045), (-.02, .035), (-.06, .03), (-.06, -.03)], -.018, .018, 'y', bev=.004)
    return [(hd.at((0, .02, 0)), 'metal', 1), (tube([(0, .02, .05), (0, .022, -L * .5), (.015, .02, -L)], .016, 6, flat=1.25), 'wood', 1)]
def crowbar(L=1.3, r=.015): return [(tube([(0, r, L / 2), (0, r, -L / 2 + .08), (0, r + .03, -L / 2)], r, 6), 'metal', 1)]
def saw(L=1.1): return [(prism([(-.0, -L / 2), (.09, -L / 2 + .02), (.13, 0), (.09, L / 2 - .02), (0, L / 2)], 0, .008, 'y'), 'metal', 1), (cyl(.016, .13, 6, 'x', at=(-.03, .01, L / 2 - .03)), 'wood', 1), (cyl(.016, .13, 6, 'x', at=(-.03, .01, -L / 2 + .03)), 'wood', 1)]
def pick(L=.9):
    h = tube([(-.32, -.02, 0), (-.16, .025, 0), (0, .04, 0), (.16, .025, 0), (.32, -.02, 0)], .02, 6, rfun=lambda t: .45 + 1.1 * (1 - abs(2 * t - 1))); return [(h, 'metal', 1), (tube([(0, .03, .04), (0, .03, -L)], .018, 6), 'wood', 1)]

def toolbox(w, h, d, bev=.012, lid=.35, latches=2, mat='paint'):
    """철제 공구함: 뚜껑 테, 걸쇠, 경첩"""
    y = h * (1 - lid); o = [(boxb(-w / 2, w / 2, 0, y, -d / 2, d / 2, bev), mat, 0), (boxb(-w / 2 - .008, w / 2 + .008, y - .004, h, -d / 2 - .008, d / 2 + .008, bev), mat, 0)]
    for i in range(latches): t = (i + .5) / latches; o.append((box(w * .006 + .03, .07, .014, (-w / 2 + w * t, y - .012, d / 2 + .013), .004), 'metal', 1))
    return o

# ───────── 통 · 상자 · 짐 ─────────
def jerrycan(c='jerry', n=1):
    """20 L 기름통 (너비 .345, 두께 .165, 높이 .47)"""
    b = prism(rounded_rect(.345, .43, .055, 2), -.0825, .0825, 'z', bev=.014, ang=50); o = [(b.at((0, .215, 0)), c, 0, dict(jerry=1))]
    for x in (-.075, 0, .075) if n else (): o.append((box(.02, .03, .13, (x, .452, 0), .006), c, 2))
    if n: o.append((box(.18, .016, .03, (0, .47, 0), .005), c, 1))
    o.append((cyl(.03, .05, 8, 'y', at=(.115, .445, 0), bev=.006).rot('z', -28, (.115, .44, 0)), c, 1)); return o
def drum(r=.29, h=.88, n=20, mat='drum', caps=True):
    """200 L 드럼통: 굴림테 두 줄, 위아래 테두리, 마개"""
    P = [(0, .02), (r - .022, .02), (r - .02, 0), (r, 0), (r, h * .30), (r + .013, h * .325), (r + .013, h * .345), (r, h * .37), (r, h * .63), (r + .013, h * .655), (r + .013, h * .675), (r, h * .70), (r, h), (r - .02, h), (r - .022, h - .02), (0, h - .02)]
    o = [(lathe(P, n, sharp=60), mat, 0, dict(drum=1))]
    if caps: o += [(cyl(.032, .022, 8, at=(r * .62, h - .01, 0)), mat, 2), (cyl(.02, .02, 6, at=(-r * .62, h - .01, 0)), mat, 2)]
    return o
def crate(w=.9, h=.35, d=.4, mat='wood', slats=True, rope=True, bev=.008):
    """나무 탄약 상자: 띠나무와 밧줄 손잡이"""
    o = [(boxb(-w / 2, w / 2, 0, h, -d / 2, d / 2, bev), mat, 0)]
    if slats:
        for x in (-w * .36, w * .36): o.append((boxb(x - .035, x + .035, -.004, h + .016, -d / 2 - .016, d / 2 + .016, .005), mat, 0))
    if rope:
        for s in (-1, 1): o.append((tube([(s * w / 2, h * .62, -.07), (s * (w / 2 + .03), h * .5, -.05), (s * (w / 2 + .035), h * .46, 0), (s * (w / 2 + .03), h * .5, .05), (s * w / 2, h * .62, .07)], .01, 5, caps=False), 'rope', 2))
    return o
def tarp_roll(L=1.4, r=.13, n=12, k=9, seed=1, straps=2, mat='canvas'):
    """둘둘 만 방수포와 끈"""
    S = []
    for i in range(k + 1):
        t = i / k; z = (t - .5) * L; e = min(1, .55 + 3.2 * min(t, 1 - t)); s = []
        for j in range(n): a = TAU * j / n; q = r * e * (1 + .09 * vnoise(math.cos(a) * 1.4 + 5, math.sin(a) * 1.4, z * 3.1, seed) + .05 * vnoise(a * 2, z * 7, 0, seed + 3)); s.append((q * math.sin(a), max(-r * .8, q * math.cos(a)), z))
        S.append(s)
    m = loft(S, uv=True); o = [(m, mat, 0)]
    for i in range(straps): z = L * ((i + .5) / straps - .5) * .8; o.append((strap(r * .985, .035, .012, 12, 'z', (0, 0, z)), 'leather', 1))
    return o
def bedroll(L=.75, r=.1, seed=3): return tarp_roll(L, r, 11, 6, seed, 2)
def sack(w=.55, h=.2, d=.35, seed=1, mat='burlap'):
    """속을 채운 자루/모래주머니"""
    S = []; n = 10; k = 6
    for i in range(k + 1):
        t = i / k; x = (t - .5) * w; e = math.sin(math.pi * min(1, max(0, .06 + t * .88))) ** .38; s = []
        for j in range(n): a = TAU * j / n; c, q = math.cos(a), math.sin(a); yy = (abs(q) ** .7) * (1 if q > 0 else -1) * h / 2 * e; zz = (abs(c) ** .8) * (1 if c > 0 else -1) * d / 2 * (.72 + .28 * e); s.append((x, yy + h * .5 + .012 * vnoise(x * 9, a * 2, 0, seed), zz + .015 * vnoise(x * 7, a * 2, 4, seed)))
        S.append(s)
    return [(loft(S, uv=True), mat, 0)]
def cloth_top(fn, nu, nv, th=.008, mat='canvas'): return [(thicken(grid(fn, nu, nv), th), mat, 0)]

# ───────── 바퀴 ─────────
def tyre(R, w, rim, n=28, tread='ndt', bulge=1.0, inner=True):
    """바퀴 고무. 축은 x. 어깨 돌기를 번갈아 낮춰 접지 무늬가 옆모습에서도 보이게 한다"""
    h = R - rim; W = w / 2; b = bulge
    P = [(rim, -W * .74), (rim + h * .18, -W * .93 * b), (rim + h * .48, -W * 1.0 * b), (rim + h * .78, -W * .95), (R - h * .045, -W * .8), (R, -W * .5)]
    P = P + [(R + .0015, 0)] + [(r, -x) for r, x in P[::-1]]
    if not inner: P = P[2:]
    m = lathe(P, n, 'x', sharp=200, uvs=1); k = len(P)
    if tread in ('ndt', 'lug'):
        dr, dx = {'ndt': (.018, .0), 'lug': (.026, .01)}[tread]; dr *= R / .4
        for i, (r, x) in enumerate(P):
            if r > R - h * .1 and abs(x) > W * .3:
                for t in range(n):
                    if (t + (1 if x > 0 and tread == 'lug' else 0)) % 2: j = i * n + t; v = m.v[j]; q = math.hypot(v[1], v[2]); f = (r - dr) / q; m.v[j, 1] *= f; m.v[j, 2] *= f; m.v[j, 0] *= (1 - dx * 4)
    return m

def wheel(R=.4, w=.18, rim=.21, n=26, tread='ndt', bolts=5, dish=.045, off=0.0, mat='paint', holes=0, hubr=.055, hubl=.05, uvk=1.6, rn=None):
    """자동차 바퀴 한 짝(바깥쪽이 +x). off = 접시(디스크) 위치"""
    rn = rn or max(14, n * 2 // 3); W = w / 2
    o = [(tyre(R, w, rim, n, tread), 'rubber', 0, dict(uvk=uvk, tread=tread, R=R, w=w))]
    # 바깥 테 → 접시 → 허브
    P = [(rim + .012, W * .80), (rim - .004, W * .80), (rim - .018, W * .60), (rim - .024, W * .30 + off), (rim * .80, W * .22 + off), (rim * .62, W * .22 + off + dish), (hubr * 1.35, W * .22 + off + dish), (hubr, W * .22 + off + dish + .008), (hubr * .92, W * .22 + off + dish + hubl), (0, W * .22 + off + dish + hubl + .006)]
    o.append((lathe([(r, x) for r, x in P[::-1]], rn, 'x', sharp=62).flip() if False else lathe(P, rn, 'x', sharp=62), mat, 0, dict(uvk=uvk, rim=1, R=rim, holes=holes)))
    Pi = [(0, -W * .1 + off), (rim * .7, -W * .1 + off), (rim - .03, -W * .55), (rim + .01, -W * .78)]
    o.append((lathe(Pi, rn, 'x', sharp=60), mat, 0, dict(uvk=.7)))
    for i in range(bolts): a = TAU * i / bolts; q = rim * .46; o.append((lathe([(.012, 0), (.011, .014), (0, .015)], 6, 'x', at=(W * .22 + off + dish, q * math.cos(a), q * math.sin(a))), mat, 2, dict(nm='lug', uvk=1.0, wear=.7)))
    return o

def add_wheel(v, name, at, parts, key, mirror=False, parent='root', uvk=1.0, spin=0, **kw):
    """바퀴를 회전축이 가운데인 부품(node)으로 붙인다"""
    v.node(name, at, parent, kind='wheel', **kw)
    for i, p in enumerate(parts):
        m, mat = p[0], p[1]; d = p[2] if len(p) > 2 else 0; ex = dict(p[3]) if len(p) > 3 else {}; uk = ex.pop('uvk', 1.0) * uvk; nm = ex.pop('nm', None)
        q = m.rot('x', spin) if spin else m
        if mirror: q = q.mx()
        v.add(q.at(at), mat, name, detail=d, share=f'{key}_{nm}' if nm else f'{key}_{i}', uvk=uk, ref=m, **ex)

# ───────── 무한궤도 ─────────
def track_path(wheels, sag=0.0, res=.02):
    """바퀴들(중심 z,y, 반지름)을 바깥으로 감싸는 닫힌 길. wheels 는 옆에서 본 바퀴 목록이며 볼록 껍질로 감는다. sag=윗줄 처짐(m)"""
    import itertools
    pts = []
    for z, y, r in wheels: pts += [(z + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, TAU, 96, endpoint=False)]
    P = sorted(set((round(a, 6), round(b, 6)) for a, b in pts))
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in P:
        while len(lo) > 1 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in P[::-1]:
        while len(hi) > 1 and cr(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    H = lo[:-1] + hi[:-1]; return resample(H, res)
def resample(H, res=.02, closed=True):
    H = [np.array(p, float) for p in H]; o = []
    for i in range(len(H) if closed else len(H) - 1):
        a, b = H[i], H[(i + 1) % len(H)]; L = np.linalg.norm(b - a); k = max(1, int(L / res)); o += [a + (b - a) * j / k for j in range(k)]
    return np.array(o)
def lut(P, n=256):
    """닫힌 길을 같은 간격 n 칸으로: [z, y, 각도]"""
    Q = np.vstack([P, P[:1]]); d = np.linalg.norm(np.diff(Q, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(d)]); L = s[-1]; t = np.linspace(0, L, n, endpoint=False); z = np.interp(t, s, Q[:, 0]); y = np.interp(t, s, Q[:, 1])
    k = 2; dz = np.roll(z, -k) - np.roll(z, k); dy = np.roll(y, -k) - np.roll(y, k); return L, z, y, np.unwrap(np.arctan2(dy, dz))
def sag_top(P, y0, anchors, sag):
    """윗줄을 받침점(anchors: z 목록) 사이에서 늘어뜨린다"""
    A = sorted(anchors); o = P.copy()
    for i, (z, y) in enumerate(P):
        if y < y0: continue
        for a, b in zip(A[:-1], A[1:]):
            if a <= z <= b: t = (z - a) / (b - a); o[i, 1] = y - sag * 4 * t * (1 - t) * min(1, ((b - a) / 1.0) ** 2); break
    return o
def add_track(v, name, link_parts, P, count, x, key, parent='root', phase=0.0):
    """링크를 길 따라 늘어놓는다. 게임 쪽에서는 같은 자료(extras.tracks)로 움직인다.
    link_parts: 원점에서 길 방향이 +z, 바깥쪽이 -y 인 링크 부속들. 여러 종류면 번갈아 놓는다"""
    L, z, y, a = lut(P, 512); v.node(name, (x, 0, 0), parent, kind='track'); n = len(z)
    kinds = link_parts if isinstance(link_parts[0], list) else [link_parts]
    if not hasattr(v, 'links'): v.links = {}
    v.links[key] = [[(p[0], f'{key}_{kd}_{t}', p[2] if len(p) > 2 else 0) for t, p in enumerate(k)] for kd, k in enumerate(kinds)]
    for i in range(count):
        s = ((i + phase) / count * n) % n; j = int(s); f = s - j; j1 = (j + 1) % n
        a1 = a[j1] + (TAU * round((a[j] - a[j1]) / TAU)); zz, yy, aa = lerp(z[j], z[j1], f), lerp(y[j], y[j1], f), lerp(a[j], a1, f)
        c, q = math.cos(aa), math.sin(aa)         # 길 방향 (dz,dy) = (c,q); 링크의 z축→길 방향, y축→안쪽
        R = np.array([[1, 0, 0], [0, c, q], [0, -q, c]]); kd = i % len(kinds)
        for t, p in enumerate(kinds[kd]):
            v.add(p[0].mat3(R, (x, yy, zz)), p[1], name, detail=p[2] if len(p) > 2 else 0, share=f'{key}_{kd}_{t}', ref=p[0], **(p[3] if len(p) > 3 else {}))
    v.extras.setdefault('tracks', {})[name] = dict(x=x, length=L, count=count, kinds=len(kinds), key=key, path=[[round(float(q), 4) for q in t] for t in zip(z[::4], y[::4], a[::4])])
    return L
