"""피란민 그림판(g2env_f_people): 1950~51년 겨울 피란길의 사람들. 걷는 여섯 장 x 세 방향, 서 있는 모습, 썰매, 소달구지.
  /opt/art/bin/python -I people_card.py look out.png [종류,종류]     블렌더 없이 모양만 빨리 보기(1분)
  /opt/art/bin/python -I people_card.py soft [미리보기.png]  그림판 만들기(색·법선·그늘, 블렌더 없이 2분)
  test/heavy /opt/art/bin/python -I people_card.py bake [미리보기.png]  같은 것을 블렌더로 굽기
몸과 걸음은 tools/human 의 것(people, clips)을 그대로 쓰고, 옷과 짐은 여기서 몸 위에 부풀리고 둘러서 만든다.
좌표: 미터, +Y 위, 사람은 +Z 를 본다. 방향 f=이쪽으로(25도 비껴) s=옆(오른쪽으로) b=저쪽으로. 왼쪽으로 갈 때는 게임에서 뒤집는다."""
import sys, os, json, math, time
import numpy as np
G = '/work/games/'; sys.path.insert(0, G + 'tools/human')
import people, clips, skin
from rig import *
from raster import normals
def A(*a): return np.array(a, float)
WHITE, OFF, GRAY, DGRAY, INDIGO, NAVY = A(.62, .605, .555), A(.47, .44, .375), A(.235, .24, .245), A(.105, .108, .112), A(.070, .098, .165), A(.040, .050, .078)
BROWN, KHAKI, BLACK, MAROON, QR, QG, QY, SKIN, HAIR, STRAW, WOOD, OX = A(.155, .108, .072), A(.205, .185, .120), A(.026, .026, .029), A(.175, .046, .044), A(.33, .080, .078), A(.085, .165, .115), A(.38, .29, .12), A(.44, .285, .205), A(.018, .016, .015), A(.38, .295, .165), A(.17, .12, .075), A(.33, .165, .062)
rng = np.random.default_rng(3)
# ------------------------------------------------------------------ 모양
class Fig:
    def __init__(s): s.P = []
    def add(s, v, t, c, n=None): v = np.asarray(v, float); s.P.append((v, np.asarray(t, int), np.clip(np.broadcast_to(np.asarray(c, float), (len(v), 3)), 0, 1).copy(), normals(v, t) if n is None else n)); return s
    def done(s, yaw=0., off=(0, 0, 0), tilt=5.):
        V, T, C, N = [], [], [], []; b = 0; q = qmul(qx(tilt), qy(yaw))
        for v, t, c, n in s.P: V.append(qrot(q, v) + off); N.append(qrot(q, n)); C.append(c); T.append(t + b); b += len(v)
        return tuple(map(np.concatenate, (V, T, C, N)))
def grid(n, m, wrap=True):
    i = np.arange(n - 1)[:, None] * m + np.arange(m)[None]; j = np.arange(n - 1)[:, None] * m + (np.arange(m)[None] + 1) % m
    if not wrap: i, j = i[:, :-1], j[:, :-1]
    q = np.stack([i, i + m, j + m, j], -1).reshape(-1, 4); return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def rings(R, cap=True):
    """R (n,m,3) 고리들을 이어 붙인 껍질"""
    n, m = R.shape[:2]; v = R.reshape(-1, 3); t = grid(n, m)
    if cap: v = np.concatenate([v, R[0].mean(0)[None], R[-1].mean(0)[None]]); a = np.arange(m); b = (a + 1) % m; t = np.concatenate([t, np.stack([np.full(m, n * m), a, b], 1), np.stack([np.full(m, n * m + 1), (n - 1) * m + b, (n - 1) * m + a], 1)])
    return v, t
def orient(v, t):
    c = v.mean(0); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); return t if ((v[t].mean(1) - c) * n).sum() > 0 else t[:, ::-1]
def ball(c, r, q=None, n=12, m=18, lump=0., flat=None, knot=0., seed=0):
    th = np.linspace(.02, np.pi - .02, n)[:, None]; ph = np.arange(m)[None] / m * 2 * np.pi; d = np.stack([np.sin(th) * np.cos(ph), np.cos(th) * np.ones_like(ph), np.sin(th) * np.sin(ph)], -1); k = 1 + lump * (np.sin(ph * 3 + seed) * np.sin(th * 2 + seed * 2) + .6 * np.sin(ph * 5 + seed * 3 + th * 3))
    if knot: k = k + knot * np.exp(-(th / .55) ** 2) * np.sin(ph * 7 + seed) + .10 * np.exp(-(th / .30) ** 2)
    e = np.sign(d) * np.abs(d) ** .82; v = e * k[..., None] * np.asarray(r, float)
    if flat is not None: v[..., 1] = np.maximum(v[..., 1], -flat)
    v = v if q is None else qrot(q, v); v, t = rings(v + np.asarray(c, float)); return v, orient(v, t)
def box(c, s, q=None):
    e = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * np.asarray(s, float); F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; V, T = [], []
    for f in F: b = len(V); V += [e[i] for i in f]; T += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    V = np.array(V); V = V if q is None else qrot(q, V); return V + np.asarray(c, float), np.array(T)
def tube(P, r, m=8):
    P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), (len(P),)); d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); u = np.cross(d[0], (.31, .95, .1)); u /= np.linalg.norm(u); R = []
    for p, x, q in zip(P, d, r): u = u - x * (u @ x); u /= np.linalg.norm(u); w = np.cross(x, u); a = np.arange(m) / m * 2 * np.pi; R.append(p + (u[None] * np.cos(a)[:, None] + w[None] * np.sin(a)[:, None]) * q)
    v, t = rings(np.array(R)); return v, orient(v, t)
def torus(c, R, r, q=None, n=20, m=8, col=None):
    a = np.arange(n)[:, None] / n * 2 * np.pi; b = np.arange(m)[None] / m * 2 * np.pi; v = np.stack([(R[0] + r * np.cos(b)) * np.cos(a), r * 1.15 * np.sin(b) * np.ones_like(a), (R[1] + r * np.cos(b)) * np.sin(a)], -1); v = v if q is None else qrot(q, v); v = np.concatenate([v, v[:1]]); n2 = n + 1; t = grid(n2, m); p = v.reshape(-1, 3) + np.asarray(c, float); return p, t
# ------------------------------------------------------------------ 몸
class Body:
    def __init__(s, name):
        m = people.mesh(name, 'near'); u, first, inv = np.unique(m['src'], return_index=True, return_inverse=True); inv = inv.reshape(-1); s.name = name; s.R = people.get_rig(people.PEOPLE[name]['skel']); s.v = m['v'][first]; s.W = m['W'][first]; t = inv[m['tri']]; s.tri = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        e = np.concatenate([s.tri[:, [0, 1]], s.tri[:, [1, 2]], s.tri[:, [2, 0]]]); s.e = np.concatenate([e, e[:, ::-1]]); s.deg = np.maximum(np.bincount(s.e[:, 0], minlength=len(s.v)), 1); f = lambda *n: s.W[:, [i for i, b in enumerate(NAMES) if b.startswith(n)]].sum(1)
        s.g = dict(torso=f('pelvis', 'spine', 'clavicle'), uarm=f('upperarm'), farm=f('lowerarm'), hand=f('hand', *FING), thigh=f('thigh'), calf=f('calf'), foot=f('foot', 'ball'), neck=f('neck'), head=f('head')); s.k = np.array(list(s.g)); s.part = s.k[np.stack(list(s.g.values()), 1).argmax(1)]; s.H = s.R.height / 1.68; s.hs = people.head_scale(name); h = s.v - s.R.P[IDX['head']]; s.hx, s.hy, s.hz = np.abs(h[:, 0]) / s.hs, (h[:, 1] - s.R.eye[1]) / s.hs, (h[:, 2] - s.R.eye[2]) / s.hs
    def pose(s, clip, ph): a = clips.build(clip, s.R); i = int(round(ph * a.dur * a.fps)) % (len(a.t) - 1); s.p, s.q = a.P[i], a.Q[i]; s.x = skin.lbs(s.v, s.W, s.R.skin_mats(a.P[i:i+1], a.Q[i:i+1])[0]); s.n = normals(s.x, s.tri); s.meta = a.meta; return s
    def smooth(s, x, sel, it, k=.55):
        for _ in range(it): m = np.stack([np.bincount(s.e[:, 0], x[s.e[:, 1], i], minlength=len(x)) for i in range(3)], 1) / s.deg[:, None]; x = np.where(sel[:, None], x * (1 - k) + m * k, x)
        return x
    def shell(s, f, parts, d, col, it=5, wr=.006, extra=None, seed=1.):
        """옷: parts 의 살갗을 d 만큼 부풀려 문지른 것. d = 부위별 두께"""
        sel = np.isin(s.part, parts)
        if extra is not None: sel = extra & (sel if len(parts) else True)
        D = np.array([d.get(p, 0) if isinstance(d, dict) else d for p in s.part]) * s.H; r = s.v / s.H; w = wr * (np.sin(r[:, 1] * 62 + r[:, 2] * 40 * np.sign(r[:, 0]) + seed) + .7 * np.sin(r[:, 1] * 97 + r[:, 0] * 70 + seed * 2)); x = s.smooth(s.x + s.n * (D + .008)[:, None], sel, it); x = x + s.n * w[:, None] * sel[:, None]; t = s.tri[sel[s.tri].all(1)]; c = np.broadcast_to(np.asarray(col, float), (len(x), 3)) if np.ndim(col) == 1 else col; f.add(x, t, c); s.out = x; s.sel = sel; return x, sel
    def bare(s, f):
        c = np.tile(SKIN, (len(s.x), 1)); hd = s.g['head'] > .5; line = np.where(s.hz > -.035, .058 - .35 * np.maximum(s.hx - .035, 0), np.where(s.hz > -.085, .030, -.045)); c[hd & (s.hy > line)] = HAIR; face = hd & (s.hz > -.045); c[face & (np.abs(s.hy) < .011) & (np.abs(s.hx - .032) < .014)] *= .35; c[face & (np.abs(s.hy - .022) < .006) & (np.abs(s.hx - .034) < .017)] *= .45; c[face & (np.abs(s.hy + .072) < .007) & (s.hx < .022)] *= .62; c[s.part == 'foot'] = BROWN * .8; t = s.tri[np.isin(s.part, ('head', 'neck', 'hand', 'foot'))[s.tri].any(1)]; f.add(s.x, t, c); return s
    def at(s, bone, off, keep=1.):
        """뼈에 붙은 자리(뼈의 쉬는 틀 = 세상 축)"""
        q = s.q[IDX[bone]]; q = qnorm(qmul(q, qinv(s.R.Q[IDX[bone]]))); q = q if keep == 1 else qnorm(np.append(q[:3] * keep, q[3] if abs(q[3]) > 1e-6 else 1e-6)); return s.p[IDX[bone]] + qrot(q, np.asarray(off, float) * s.H), q
def loft(f, pts, y0, y1, col, off=.03, flare=.05, n=13, m=44, folds=(9, .012), seed=0., hem=None, shrink=.010, top=None, stripe=None):
    """몸(다리)을 감싸고 내려오는 치마·두루마기 자락. pts 를 높이마다 볼록하게 두른다."""
    ys = np.linspace(y0, y1, n); th = np.arange(m) / m * 2 * np.pi; E = np.stack([np.sin(th), np.cos(th)], 1); E2 = np.stack([np.cos(th), -np.sin(th)], 1); b = np.abs(pts[:, 1] - y0) < .06; c = (pts[b][:, [0, 2]].max(0) + pts[b][:, [0, 2]].min(0)) / 2; H = []; last = None
    for j, y in enumerate(ys):
        q = pts[np.abs(pts[:, 1] - y) < .06][:, [0, 2]]; h = ((q - c) @ E.T).max(0) + off if len(q) > 3 else last - shrink; h = h if last is None else np.maximum(h, last - shrink); last = h; H.append(h + flare * (j / (n - 1)) ** 1.4)
    H = np.array(H)
    for _ in range(3): H = (np.roll(H, 1, 1) + 2 * H + np.roll(H, -1, 1)) / 4
    H[1:-1] = (H[:-2] + 2 * H[1:-1] + H[2:]) / 4; dH = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (4 * np.pi / m); t = np.linspace(0, 1, n)[:, None]; w = folds[1] * t ** .8 * (np.sin(folds[0] * th[None] + seed + 1.4 * t) + .6 * np.sin((folds[0] + 4) * th[None] + seed * 2.3)); xz = c + (H + w)[..., None] * E[None] + dH[..., None] * .9 * E2[None]; R = np.concatenate([xz[..., :1], np.broadcast_to(ys[:, None, None], (n, m, 1)) + .012 * np.sin(folds[0] * th + seed)[None, :, None] * t[..., None], xz[..., 1:]], -1)
    v, tr = rings(R, cap=False); C = np.tile(np.asarray(col, float), (n * m, 1)); k = np.repeat(t[:, 0], m)
    if stripe is not None: C = np.where((np.sin(np.tile(th, n) * folds[0] + seed)[:, None] > .55), C * stripe, C)
    if hem is not None: C = C * (1 - (np.clip(k - .72, 0, 1) / .28)[:, None] * hem) + A(.10, .085, .065) * (np.clip(k - .72, 0, 1) / .28)[:, None] * hem
    f.add(v, orient(v, tr), C); return v
# ------------------------------------------------------------------ 머리에 쓰는 것
def scarf(b, f, col, wrap=True):
    s = (b.g['head'] > .5) & ((b.hy > .050) | (b.hz < -.062) | ((b.hx > .058) & (b.hy > -.13)) | ((b.hy < -.105) & (b.hz < .01))); b.shell(f, [], .020, col, 3, .003, extra=s); p, q = b.at('neck_01', (0, .062, .020)); f.add(*torus(p, (.074 * b.hs, .082 * b.hs), .031 * b.hs, q), np.asarray(col) * .92) if wrap else None
def furcap(b, f, col, fur): s = (b.g['head'] > .5) & ((b.hy > .046) | ((b.hx > .055) & (b.hy > -.085)) | ((b.hz < -.07) & (b.hy > -.10))); c = np.tile(np.asarray(col, float), (len(b.x), 1)); c[((b.hy < .070) & (b.hz > -.02)) | ((b.hx > .052) & (b.hy < .022))] = fur; b.shell(f, [], .030, c, 2, .005, extra=s)
def hat(b, f, kind):
    k = b.hs; p, q = b.at('head', tuple((b.R.eye + A(0, .070 * k, -.078 * k)) / b.H))
    if kind == 'gat':
        a = np.arange(28) / 28 * 2 * np.pi; ring = lambda r, y: np.stack([r * np.cos(a), np.full(28, y), r * np.sin(a)], 1); L = [ring(.225, -.004), ring(.215, .004), ring(.098, .010), ring(.090, .070), ring(.080, .150), ring(.074, .156)]; v, t = rings(np.array(L) * k); v = p + qrot(q, v); f.add(v, orient(v, t), BLACK); v2, t2 = rings(np.array([ring(.225, -.006), ring(.098, .000)]) * k, False); f.add(p + qrot(q, v2), t2, BLACK); f.add(*tube([p + qrot(q, A(s * .085, .0, .05) * k) for s in (-1, 1)] + [p + qrot(q, A(0, -.20, .055) * k)], .004), BLACK)
    if kind == 'cap': a = np.arange(24) / 24 * 2 * np.pi; ring = lambda r, y, z=0: np.stack([r * np.cos(a), np.full(24, y), r * 1.12 * np.sin(a) + z], 1); v, t = rings(np.array([ring(.093, -.018), ring(.097, .022), ring(.112, .050), ring(.108, .066), ring(.05, .072)]) * k); v = p + qrot(q, v); f.add(v, orient(v, t), BLACK); v, t = ball((0, 0, 0), (.075, .010, .048), n=6, m=14); f.add(p + qrot(q, (v + A(0, -.012, .115)) * k), t, BLACK)
    if kind == 'band': v, t = torus((0, 0, 0), (.090, .102), .014, None); f.add(p + qrot(q, (v + A(0, -.010, .005)) * k), t, WHITE); f.add(*ball(p + qrot(q, A(.02, -.01, -.125) * k), (.022, .030, .02), n=6, m=8), WHITE)
# ------------------------------------------------------------------ 짐
def bundle(f, c, r, col, q=None, seed=0, knot=True):
    f.add(*ball(c, r, q, 14, 22, .045, r[1] * .72, .10 if knot else 0, seed), np.asarray(col))
    if knot:
        q0 = qy(0) if q is None else q
        for s in (-1, 1): f.add(*ball(np.asarray(c) + qrot(q0, A(s * r[0] * .20, r[1] * 1.12, 0)), (r[0] * .24, r[1] * .17, r[0] * .10), qmul(q0, qz(s * 28)), 7, 10), np.asarray(col) * 1.06)
def quiltroll(f, c, L, r, col, q=None, seed=0):
    """말아 묶은 이불: 가로로 누운 원통, 끈 두 줄"""
    n = 9; x = np.linspace(-L / 2, L / 2, n); a = np.arange(18) / 18 * 2 * np.pi; k = 1 - .16 * np.exp(-((np.abs(x) - L * .26) / (.05 * L)) ** 2); R = np.stack([np.stack([np.full(18, X), r * K * (1 + .05 * np.sin(5 * a + seed + X * 9)) * np.cos(a), r * K * (1 + .05 * np.sin(5 * a + seed + X * 9)) * np.sin(a)], 1) for X, K in zip(x, k)]); v, t = rings(R); v = v if q is None else qrot(q, v); v = v + np.asarray(c, float); C = np.tile(np.asarray(col, float), (len(v), 1)); f.add(v, orient(v, t), C)
    for s in (-1, 1): p, t = torus((0, 0, 0), (r * .90, r * .90), .010, qz(90)); p = p + A(s * L * .26, 0, 0); p = p if q is None else qrot(q, p); f.add(p + np.asarray(c, float), t, STRAW)
def jige(b, f, load=0):
    """지게와 짐: 등에 붙어 몸과 함께 숙인다"""
    T = lambda x, y, z: b.at('spine_03', (x, y, z), .80)[0]; q = b.at('spine_03', (0, 0, 0), .80)[1]
    for s in (-1, 1):
        f.add(*tube([T(s * .15, .46, -.17), T(s * .165, .0, -.185), T(s * .20, -.62, -.21)], [.017, .020, .022]), WOOD); f.add(*tube([T(s * .165, -.24, -.18), T(s * .155, -.215, -.40), T(s * .14, -.12, -.66)], [.019, .017, .013]), WOOD); f.add(*tube([T(s * .10, .20, -.16), T(s * .13, .215, -.02), T(s * .115, .10, .115), T(s * .10, -.12, .06), T(s * .13, -.26, -.14)], .016), STRAW * .8)
    for y in (.32, .02, -.32): f.add(*tube([T(-.17, y, -.18), T(.17, y, -.18)], .012), WOOD)
    if load == 0: f.add(*ball(T(0, .02, -.40), (.31, .20, .20), q, lump=.035, flat=.17), STRAW * .85); quiltroll(f, T(0, .33, -.38), .66, .155, QR, q, 1); quiltroll(f, T(.02, .585, -.37), .58, .115, OFF, q, 2); f.add(*ball(T(-.10, .775, -.36), (.145, .10, .145), q, lump=0, flat=.05), BLACK * 1.6)
    if load == 1: f.add(*box(T(0, .08, -.42), (.62, .40, .32), q), WOOD * .8); f.add(*box(T(0, .30, -.42), (.64, .02, .34), q), WOOD * .55); quiltroll(f, T(0, .42, -.40), .70, .14, INDIGO * 1.3, q, 3); f.add(*ball(T(.12, .60, -.40), (.17, .13, .15), q, lump=.04, flat=.08, knot=.08), WHITE)
def onback(b, f, r, col, y=-.06, z=-.20, seed=0): c, q = b.at('spine_03', (0, y, z - r[2] * .55 / b.H), .7); bundle(f, c, r, col, qmul(q, qx(-18)), seed); cl = np.asarray(col) * .92; f.add(*tube([b.at('spine_03', p)[0] for p in ((-.12, .10, -.12), (-.115, .175, .0), (-.02, .06, .150), (.09, -.10, .15), (.16, -.20, .02), (.10, -.22, -.14))], .021), cl)
def onhead(b, f, r, col, seed=0): k = b.hs; p, q = b.at('head', tuple((b.R.eye + A(0, .135 * k + r[1] * .55, -.075 * k)) / b.H), .6); v, t = torus(p - A(0, r[1] * .72 + .004, 0), (.075, .075), .026); f.add(v, t, STRAW); bundle(f, p, r, col, q, seed)
def inhand(b, f, side, kind, col, r=.15): p = b.p[IDX[f'hand_{side}']] + A(.0, -.10, .0); (f.add(*box(p + A(0, -.20, 0), (.15, .33, .50)), col), f.add(*box(p + A(0, -.20, 0), (.155, .02, .505)), np.asarray(col) * .5), f.add(*tube([p + A(0, -.03, -.08), p + A(0, .015, 0), p + A(0, -.03, .08)], .010), BLACK)) if kind == 'case' else (bundle(f, p + A(0, -.02 - r, 0), (r, r * .9, r * .95), col, None, 2))
def baby(b, f, quilt, hatc):
    c, q = b.at('spine_03', (0, -.10, -.155), .85); f.add(*ball(c, A(.165, .225, .135) * b.H, q, lump=.02), quilt); p, _ = b.at('spine_03', (.025, .135, -.185), .85); f.add(*ball(p, A(.082, .092, .086) * b.H, q, 9, 14), SKIN); f.add(*ball(p + A(0, .022, -.012), A(.090, .086, .092) * b.H, q, 9, 14), hatc); f.add(*tube([b.at('spine_03', x)[0] for x in ((-.17, -.16, -.10), (-.165, -.15, .05), (0, -.135, .150), (.165, -.15, .05), (.17, -.16, -.10))], .030), np.asarray(quilt) * .9)
# ------------------------------------------------------------------ 사람들
def legs(b, f, col, d=.052):
    """솜바지: 무릎과 종아리는 넉넉하고 발목은 대님으로 묶는다"""
    y = b.v[:, 1] / b.H; D = np.where(b.part == 'thigh', d * .9, np.where(b.part == 'calf', d * np.clip((y - .10) / .10, .18, 1.12), .022)); sel = np.isin(b.part, ('thigh', 'calf', 'torso')) & (y < 1.0) & (y > .072); w = .008 * (np.sin(y * 74 + b.v[:, 2] * 38) + .7 * np.sin(y * 113 + b.v[:, 0] * 60)) * np.clip((y - .11) / .1, 0, 1); x = b.smooth(b.x + b.n * (D * b.H + .006)[:, None], sel, 4); x = x + b.n * w[:, None] * sel[:, None]; f.add(x, b.tri[sel[b.tri].all(1)], col); ti = sel & (y < .118); xt = x + b.n * .004; f.add(xt, b.tri[ti[b.tri].all(1)], WHITE * .8)
def coat(b, f, col, hem=.80, d=.034, off=.012, flare=.05, folds=(7, .008), dirt=.25, sleeve=None, stripe=None):
    """웃옷: 몸통과 소매는 부풀린 껍질, 허리 아래는 두른 자락"""
    c = np.tile(np.asarray(col, float), (len(b.x), 1))
    if sleeve is not None: c[(b.part == 'farm') | (b.part == 'uarm')] = sleeve
    x, s = b.shell(f, ['torso', 'uarm', 'farm'], dict(torso=d, uarm=d * .85, farm=d * 1.0), c, 5, .006, extra=(b.v[:, 1] / b.H > .93) | (b.part != 'torso')); t = (b.part == 'torso') | (b.part == 'thigh') | (b.part == 'calf'); p = np.where(s[:, None], x, b.x + b.n * .03 * b.H)[t]; y0 = b.p[IDX['spine_01'], 1] + .02 * b.H; loft(f, p, y0, hem * b.H, col, off, flare, 10 if hem > .6 else 14, folds=folds, hem=dirt, stripe=stripe); q, _ = b.at('neck_01', (0, .012, .006)); f.add(*torus(q, (.076 * b.H, .080 * b.H), .024 * b.H), np.asarray(col) * .9)
def chima(b, f, top, skirt, hem=.085, flare=.10, stripe=None):
    """저고리와 치마: 치마는 가슴 아래에서 발목까지"""
    c = np.tile(np.asarray(top, float), (len(b.x), 1)); x, s = b.shell(f, ['torso', 'uarm', 'farm'], dict(torso=.026, uarm=.030, farm=.042), c, 5, .006, extra=(b.v[:, 1] / b.H > 1.10) | (b.part != 'torso')); t = np.isin(b.part, ('torso', 'thigh', 'calf')); y0 = b.p[IDX['spine_02'], 1] + .035 * b.H; loft(f, b.x[t] + b.n[t] * .02, y0, hem * b.H, skirt, .018, flare, 16, 48, (11, .014), hem=.45, stripe=stripe); q, _ = b.at('neck_01', (0, .012, .006)); f.add(*torus(q, (.070 * b.H, .076 * b.H), .018 * b.H), WHITE); r, _ = b.at('spine_03', (.03, .02, .135)); f.add(*tube([r, r + A(.01, -.16, .012), r + A(.005, -.30, .0)], .010), WHITE)
KINDS = {}
def kind(name, body, clip, idle='idle_civ', stride=1.3, dirs='fsb', frames=6): return lambda fn: KINDS.__setitem__(name, dict(body=body, clip=clip, idle=idle, stride=stride, fn=fn, dirs=dirs, frames=frames)) or fn
@kind('jige', 'man_kr', 'walk_jige', 'idle_jige', 1.0)
def k_jige(b, f): b.bare(f); legs(b, f, WHITE * .82); coat(b, f, GRAY * 1.05, .80, flare=.02); hat(b, f, 'band'); jige(b, f, 0)
@kind('jige2', 'man_kr', 'walk_jige', 'idle_jige', 1.0)
def k_jige2(b, f): b.bare(f); legs(b, f, DGRAY); coat(b, f, OFF * .95, .74, flare=.025); furcap(b, f, BROWN, BROWN * 1.7); jige(b, f, 1)
@kind('coat', 'man_kr', 'walk_civ')
def k_coat(b, f): b.bare(f); legs(b, f, OFF); coat(b, f, NAVY * 1.25, .44, flare=.07, folds=(6, .010), dirt=.3); furcap(b, f, DGRAY, BROWN * 1.5); onback(b, f, (.27, .25, .19), WHITE, seed=1); inhand(b, f, 'r', 'case', BROWN * 1.1)
@kind('head', 'woman_kr', 'walk_civ')
def k_head(b, f): b.bare(f); chima(b, f, WHITE, INDIGO * 1.15); scarf(b, f, WHITE * .95); onhead(b, f, (.265, .185, .24), QG * 1.2, 2); inhand(b, f, 'l', 'bag', OFF, .12)
@kind('baby', 'woman_kr', 'walk_civ')
def k_baby(b, f): b.bare(f); chima(b, f, OFF, DGRAY * 1.2); scarf(b, f, GRAY * 1.4); baby(b, f, QR, QY); inhand(b, f, 'r', 'bag', WHITE * .9, .15)
@kind('gat', 'elder_man_kr', 'walk_elder', stride=.754)
def k_gat(b, f): b.bare(f); legs(b, f, WHITE * .9, .044); coat(b, f, WHITE, .26, flare=.09, folds=(7, .013), dirt=.4); s = (b.g['head'] > .5) & (b.hz > -.02) & (b.hy < -.085) & (b.hx < .045); b.shell(f, [], .020, WHITE * .9, 1, .003, extra=s); hat(b, f, 'gat')
@kind('halmi', 'elder_woman_kr', 'walk_elder', stride=.70)
def k_halmi(b, f): b.bare(f); chima(b, f, BROWN * 1.5, OFF, .07); scarf(b, f, WHITE); onback(b, f, (.19, .17, .13), QY, seed=4)
@kind('child', 'child_kr', 'walk_civ', stride=1.0)
def k_child(b, f): b.bare(f); legs(b, f, NAVY * 1.4, .050); coat(b, f, MAROON * 1.15, .66, .042); furcap(b, f, OFF, WHITE); onback(b, f, (.13, .12, .09), OFF, seed=5)
@kind('girl', 'child_kr', 'walk_civ', stride=1.0)
def k_girl(b, f): b.bare(f); chima(b, f, QY * 1.1, QR, .12, .09); scarf(b, f, WHITE)
@kind('boy', 'man_kr', 'walk_civ')
def k_boy(b, f): b.bare(f); legs(b, f, BLACK * 1.6, .024); coat(b, f, BLACK * 1.8, .58, .026, flare=.04, dirt=.2); hat(b, f, 'cap'); onback(b, f, (.17, .19, .12), KHAKI, seed=6)
@kind('pull', 'man_kr', 'walk_jige', 'idle_jige', 1.0)
def k_pull(b, f): b.bare(f); legs(b, f, GRAY); coat(b, f, KHAKI, .78, flare=.02); furcap(b, f, KHAKI * .8, BROWN * 1.5); f.add(*tube([b.at('spine_03', p)[0] for p in ((-.12, -.24, -.16), (-.16, .02, -.13), (-.12, .20, -.02), (-.02, .06, .150), (.12, -.14, .10), (.14, -.24, -.12))] + [A(0, .55, -.75), A(0, .32, -1.2)], .012), STRAW)
@kind('wpack', 'woman_kr', 'walk_civ')
def k_wpack(b, f): b.bare(f); legs(b, f, NAVY * 1.3, .056); coat(b, f, GRAY * 1.25, .72, .038, flare=.025); scarf(b, f, QY * .9); onback(b, f, (.30, .27, .21), INDIGO * 1.6, seed=7)
# ------------------------------------------------------------------ 썰매, 소달구지
def sled(f):
    """얼음길 썰매: 이불을 두른 할머니와 보따리"""
    for s in (-1, 1): f.add(*tube([A(s * .30, .16, .92), A(s * .30, .045, .74), A(s * .30, .03, .4), A(s * .30, .03, -.75)], .028), WOOD)
    for i in range(7): f.add(*box((0, .17, -.68 + i * .21), (.74, .030, .185)), WOOD * (1.1 + .2 * (i % 2)))
    b = Body('elder_woman_kr'); b.pose('sit_cross', 0.); y = b.x[:, 1].min(); b.x = b.x + A(0, .185 - y, .20); b.p = b.p + A(0, .185 - y, .20); b.bare(f); b.shell(f, ['torso', 'uarm', 'farm'], .04, GRAY, 4); scarf(b, f, WHITE); p = b.x[(b.part != 'head') & (b.part != 'neck')]; top = b.p[IDX['spine_03'], 1] + .02; loft(f, p, top, .19, QR, .03, .02, 11, 44, (7, .030), seed=1.); bundle(f, (.02, .185 + .20, -.36), (.30, .24, .24), WHITE, None, 3); bundle(f, (-.05, .185 + .55, -.42), (.20, .15, .18), INDIGO * 1.7, None, 5); f.add(*ball((.24, .30, .02), (.11, .12, .11), lump=0, flat=.09), BLACK * 1.7)
def ox(f, ph, z0=1.35):
    P = A((-.86, 1.05, .05, .08), (-.80, 1.04, .21, .27), (-.58, 1.01, .29, .37), (-.22, .95, .325, .42), (.18, .95, .32, .42), (.48, 1.02, .275, .40), (.70, 1.10, .19, .30), (.93, 1.19, .125, .20), (1.10, 1.24, .105, .155), (1.20, 1.235, .110, .140), (1.36, 1.13, .082, .105), (1.52, 1.00, .066, .070), (1.56, .97, .03, .03)); a = np.arange(20) / 20 * 2 * np.pi; nod = .02 * np.sin(4 * np.pi * ph)
    R = np.stack([np.stack([rx * np.cos(a), y + ry * np.sin(a) + (nod if z > .85 else 0), np.full(20, z + z0)], 1) for z, y, rx, ry in P]); v, t = rings(R); c = np.tile(OX, (len(v), 1)); c[v[:, 1] < .80] *= 1.25; c[v[:, 2] > z0 + 1.45] = A(.36, .25, .18); f.add(v, orient(v, t), c)
    for (x, z, hind), o in zip(((.17, .50, 0), (-.17, .50, 0), (.18, -.62, 1), (-.18, -.62, 1)), (0, .5, .75, .25)):
        u = (ph + o) % 1; sw = math.cos(2 * math.pi * u) * .20; up = max(0, math.sin(2 * math.pi * u)) * -1 if False else max(0, -math.sin(2 * math.pi * u)) * .11; K = A(x, .47 + up * .5, z + z0 + sw * .55 + (.05 if not hind else -.05)); F0 = A(x, .05 + up, z + z0 + sw); f.add(*tube([A(x * .9, .86, z + z0), A(x, .66, z + z0 + sw * .25), K, (K + F0) / 2 + A(0, 0, -.02 if hind else .01), F0, F0 - A(0, .05, -.03)], [.135, .095, .062, .048, .055, .062], 10), OX * .9)
    for s in (-1, 1): f.add(*tube([A(s * .07, 1.36 + nod, z0 + 1.15), A(s * .17, 1.42 + nod, z0 + 1.17), A(s * .20, 1.52 + nod, z0 + 1.22)], [.026, .020, .006]), A(.34, .30, .22)); f.add(*ball((s * .165, 1.27 + nod, z0 + 1.10), (.075, .035, .022), qz(s * -20), 6, 10), OX * .8)
    f.add(*tube([A(0, 1.16, z0 - .85), A(.02, .95, z0 - .93), A(.0, .62, z0 - .92)], [.028, .018, .030]), OX * .6); q = A((-.55, .33, .40), (-.2, .36, .455), (.2, .355, .455), (.52, .31, .435)); a2 = np.linspace(-.12 * np.pi, 1.12 * np.pi, 18); R = np.stack([np.stack([rx * np.cos(a2), (1.0 if abs(z) < .3 else 1.03) + ry * np.sin(a2), np.full(18, z + z0)], 1) for z, rx, ry in q]); v = R.reshape(-1, 3); f.add(v, grid(4, 18, False), STRAW * .8); f.add(*tube([A(-.26, 1.30, z0 + .70), A(-.10, 1.46, z0 + .72), A(.10, 1.46, z0 + .72), A(.26, 1.30, z0 + .70)], .036), WOOD)
def cart(f, ph, z0=1.35):
    zc = z0 - 3.05; r = .60
    for s in (-1, 1):
        f.add(*tube([A(s * .27, 1.08, z0 + .66), A(s * .36, .92, z0 - .6), A(s * .42, .80, z0 - 1.9), A(s * .44, .78, zc - 1.15)], .034), WOOD); a = np.linspace(0, 2 * np.pi, 25); v, t = rings(np.stack([np.stack([np.full(4, s * .66) + A(-.03, .03, .03, -.03), r * np.cos(q) * A(1, 1, .88, .88) + r, r * np.sin(q) * A(1, 1, .88, .88) + zc], 1) for q in a]), False); f.add(v, t, WOOD * .7); f.add(*tube([A(s * .56, r, zc), A(s * .74, r, zc)], .075), WOOD * .7)
        for i in range(10): q = i / 10 * 2 * np.pi + ph * 1.05; f.add(*tube([A(s * .66, r, zc), A(s * .66, r + r * .9 * np.cos(q), zc + r * .9 * np.sin(q))], .020, 5), WOOD * .8)
    f.add(*box((0, .83, zc), (1.06, .05, 2.25)), WOOD); [f.add(*box((s * .52, .99, zc), (.035, .26, 2.2)), WOOD * .9) for s in (-1, 1)]; f.add(*box((-.18, 1.13, zc - .55), (.62, .56, .80)), A(.19, .075, .045)); f.add(*box((-.18, 1.13, zc - .147), (.56, .50, .012)), A(.26, .11, .06)); quiltroll(f, (.05, 1.02, zc + .72), .92, .17, QG * 1.3, None, 1); quiltroll(f, (.05, 1.02, zc + .35), .94, .18, QR, None, 2); quiltroll(f, (0, 1.56, zc - .55), .90, .15, WHITE, None, 3); bundle(f, (.30, 1.06, zc - .12), (.24, .20, .24), INDIGO * 1.7, None, 4); f.add(*ball((.32, 1.08, zc - .62), (.17, .22, .17), lump=0, flat=.2), A(.09, .055, .035)); f.add(*ball((.30, .98, zc - .98), (.22, .16, .16), lump=.04), STRAW)
    b = Body('child_kr'); b.pose('sit_cross', 0.); d = A(.02, 1.18 - b.x[:, 1].min(), zc + .52); b.x = b.x + d; b.p = b.p + d; b.bare(f); b.shell(f, ['torso', 'uarm', 'farm', 'thigh', 'calf'], .04, MAROON, 4); scarf(b, f, WHITE)
# ------------------------------------------------------------------ 그림판
YAW = dict(f=25., s=90., b=155.)
_bodies = {}
def body(n):
    if n not in _bodies: _bodies[n] = Body(n)
    return _bodies[n]
def sprites(only=None):
    """(이름, 그림 만들기) 목록. 이름: 종류_방향장면 (jige_f0 … jige_f5, jige_fi = 서 있음)"""
    L = []
    for n, K in KINDS.items():
        if only and n not in only: continue
        for d in K['dirs']:
            for i in list(range(K['frames'])) + ['i']:
                def mk(K=K, d=d, i=i): f = Fig(); b = body(K['body']); b.pose(K['idle'] if i == 'i' else K['clip'], (.12 if i == 'i' else i / K['frames'])); K['fn'](b, f); return f.done(YAW[d])
                L.append((f'{n}_{d}{i}', mk))
    if not only or 'sled' in only:
        for d in 'fsb': L.append((f'sled_{d}0', lambda d=d: (lambda f: (sled(f), f.done(YAW[d]))[1])(Fig())))
    if not only or 'ox' in only:
        for d in 'fsb':
            for i in range(4): L.append((f'ox_{d}{i}', lambda d=d, i=i: (lambda f: (ox(f, i / 4), cart(f, i / 4), f.done(YAW[d]))[2])(Fig())))
    return L
def pack(B, W, ppm, pad=3):
    """선반 쌓기: 좌우 대칭 칸(가운데 = 발 자리)"""
    S = [(n, int(math.ceil(2 * max(-lo[0], hi[0]) * ppm)) + pad, int(math.ceil((hi[1] - min(0, lo[1])) * ppm)) + pad, lo, hi) for n, lo, hi in B]; S.sort(key=lambda s: (-s[2], -s[1])); x = y = h = 0; out = {}
    for n, w, hh, lo, hi in S:
        if x + w > W: x = 0; y += h; h = 0
        out[n] = (x, y, w, hh, lo, hi); x += w; h = max(h, hh)
    return out, y + h
def look(path, only):
    from raster import View
    L = [(n, m()) for n, m in sprites(only) if n[-1] in '0i3']; W = 150; ims = []
    from PIL import Image, ImageDraw
    for n, (v, t, c, nn) in L:
        w = View(W if not n.startswith('ox') else 420, 250, eye=(0, 1.05, 12), at=(0, 1.05, 0), ortho=1.25, key=(-.5, .7, .6)); w._tris(v, t, nn, c); im = w.image(); ImageDraw.Draw(im).text((4, 4), n, fill=(255, 255, 0)); ims.append(im)
    X = 1500; rows, x, y = [], 0, 0; o = Image.new('RGB', (X, 250 * (1 + sum(i.size[0] for i in ims) // (X - 420) + 1)))
    for im in ims:
        if x + im.size[0] > X: x = 0; y += 252
        o.paste(im, (x, y)); x += im.size[0] + 2
    o.crop((0, 0, X, y + 252)).save(path); print(path, len(L), sum(len(d[1]) for _, d in L) // len(L), '삼각형 평균')
def bake(prev=None, W=2048, H=1536, only=None):
    import importlib.util, bpy
    from PIL import Image
    sp = importlib.util.spec_from_file_location('envtrees', G + 'tools/g2/env/bl/trees.py'); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T); t0 = time.time(); D = {n: m() for n, m in sprites(only)}; B = [(n, d[0].min(0), d[0].max(0)) for n, d in D.items()]; lo, hi = 30., 200.
    for _ in range(24): p = (lo + hi) / 2; (lo, hi) = (p, hi) if pack(B, W, p)[1] <= H else (lo, p)
    ppm = lo; Q, used = pack(B, W, ppm); print(f'{len(D)} 장, {ppm:.1f} px/m, 높이 {used}, {time.time() - t0:.0f}s', flush=True); bpy.ops.wm.read_factory_settings(use_empty=True); s, cam, M = T.setup(); V, F, C, N, b = [], [], [], [], 0
    for i, (n, (v, t, c, nn)) in enumerate(D.items()): x, y, w, h, *_ = Q[n]; V.append(v + A((x + w / 2) / ppm, (H - (y + h) + 2) / ppm, (i * 7 % 11) * 9.)); F.append(t + b); C.append(c); N.append(nn); b += len(v)
    V, F, C, N = map(np.concatenate, (V, F, C, N)); me = bpy.data.meshes.new('p'); me.vertices.add(len(V)); me.vertices.foreach_set('co', np.column_stack([V[:, 0], -V[:, 2], V[:, 1]]).astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * 3); me.update(calc_edges=True)
    N = np.where(N[:, 2:] < 0, N * A(1, 1, -1), N); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    for nm, a in (('col', C), ('nrm', N * .5 + .5)): at = me.attributes.new(nm, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.column_stack([a, np.ones(len(a))]).astype(np.float32).ravel())
    o = bpy.data.objects.new('p', me); s.collection.objects.link(o); cam.location = (W / ppm / 2, -200, H / ppm / 2); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.ortho_scale = W / ppm; cam.data.clip_end = 600; s.render.resolution_x, s.render.resolution_y = W, H; I = {}; TMP = G + 'art/g2env_f/tmp/'
    for n in M['ao'].node_tree.nodes:
        if n.type == 'AMBIENT_OCCLUSION': n.inputs['Distance'].default_value = .5
    for k in ('col', 'nrm', 'ao'): o.data.materials.clear(); o.data.materials.append(M[k]); s.cycles.samples = 20 if k != 'ao' else 48; s.render.filepath = TMP + f'people_{k}.exr'; bpy.ops.render.render(write_still=True); I[k] = T.readexr(s.render.filepath); print(k, f'{time.time() - t0:.0f}s', flush=True)
    a = np.clip(I['col'][..., 3], 0, 1); d = np.maximum(a, 1e-3)[..., None]; ao = np.clip(I['ao'][..., :1] / d, 0, 1); c = T.bleed(I['col'][..., :3] / d * (.26 + .86 * ao ** 1.35), a); n = T.bleed(I['nrm'][..., :3] / d, a); OUT = G + 'g2/assets/env/veg/'
    im = Image.fromarray((np.dstack([T.srgb(c), a]) * 255 + .5).astype(np.uint8), 'RGBA'); im.save(OUT + 'g2env_f_people_a.webp', quality=80, alpha_quality=80, method=6, exact=True); Image.fromarray((np.clip(n, 0, 1) * 255 + .5).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + 'g2env_f_people_n.jpg', quality=80)
    idx = {n: {'uv': [x / W, y / H, w / W, h / H], 'w': round(w / ppm, 3), 'h': round(h / ppm, 3)} for n, (x, y, w, h, *_) in Q.items()}; f = OUT + 'g2env_f.json'; J = json.load(open(f)); J['g2env_f_people'] = idx; J['people'] = {n: dict(stride=K['stride'], n=K['frames']) for n, K in KINDS.items()}; J['people']['ox'] = dict(stride=1.6, n=4); J['people']['sled'] = dict(stride=1, n=1); json.dump(J, open(f, 'w'), separators=(',', ':')); print('people', os.path.getsize(OUT + 'g2env_f_people_a.webp') // 1024, 'KB', os.path.getsize(OUT + 'g2env_f_people_n.jpg') // 1024, 'KB')
    if prev: q = Image.new('RGBA', (W, H), (150, 158, 166, 255)); q.alpha_composite(im); q.convert('RGB').save(prev)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def bleed(rgb, a, n=24):
    w = (a > .02).astype(np.float32)[..., None]; c = rgb * w
    for _ in range(n):
        s = c.copy(); k = w.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): s += np.roll(c, (dy, dx), (0, 1)); k += np.roll(w, (dy, dx), (0, 1))
        f = np.where(k > 0, s / np.maximum(k, 1e-6), 0); m = w > 0; c = np.where(m, c, f); w = np.where(m, w, (k > 0).astype(np.float32))
    return np.where(w > 0, c, (rgb * a[..., None]).sum((0, 1)) / max(a.sum(), 1e-6))
def soft(prev=None, W=2048, H=1536, only=None, ss=3):
    """블렌더 없이 굽기: 같은 도형을 직접 그려(색·법선) 깊이로 그늘을 셈한다. 결과 형식은 bake 와 같다."""
    from raster import View
    from PIL import Image
    t0 = time.time(); D = {n: m() for n, m in sprites(only)}; B = [(n, d[0].min(0), d[0].max(0)) for n, d in D.items()]; lo, hi = 30., 200.
    for _ in range(24): p = (lo + hi) / 2; (lo, hi) = (p, hi) if pack(B, W, p)[1] <= H else (lo, p)
    ppm = lo; Q, used = pack(B, W, ppm); print(f'{len(D)} 장, {ppm:.1f} px/m, 높이 {used}, {time.time() - t0:.0f}s', flush=True); C, N, AL = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    dirs = [(math.cos(i / 12 * 2 * math.pi), math.sin(i / 12 * 2 * math.pi)) for i in range(12)]; rad = (.016, .04, .085, .17, .30)
    for n, (v, t, c, nn) in D.items():
        x, y, w, h, *_ = Q[n]; o = dict(eye=(0, (h / 2 - 2) / ppm, 40), at=(0, (h / 2 - 2) / ppm, 0), ortho=h / 2 / ppm, ss=ss, bg=(0, 0, 0), keycol=(0, 0, 0), sky=(1, 1, 1), gnd=(1, 1, 1), rim=0.); nn = np.where(nn[:, 2:] < 0, nn * A(1, 1, -1), nn)
        V = View(w, h, **o); V._tris(v, t, nn, c); U = View(w, h, **o); U._tris(v, t, nn, nn * .5 + .5); m = (V.z < 1e8); z = np.where(m, V.z, 60.).astype(np.float32); P = int(rad[-1] * ppm * ss) + 2; zp = np.pad(z, P, constant_values=60.); occ = np.zeros_like(z)
        for dx, dy in dirs:
            b = np.zeros_like(z)
            for r in rad: q = r * ppm * ss; ix, iy = int(round(dx * q)), int(round(dy * q)); dz = z - zp[P + iy:P + iy + z.shape[0], P + ix:P + ix + z.shape[1]]; b = np.maximum(b, np.clip((dz - .004) / r, 0, 4) / (1 + np.clip((dz - .004) / r, 0, 4)) / (1 + (np.clip(dz, 0, 9) / .5) ** 2))
            occ += b
        ao = np.clip(1 - occ / len(dirs) * 1.15, 0, 1); hh = np.linspace((h - 2) / ppm, -2 / ppm, z.shape[0])[:, None]; ao = ao * (.62 + .38 * np.clip(hh / .45, 0, 1)) # 발치는 눈밭 쪽이라 살짝 어둡다
        k = m.astype(np.float32); f = (.26 + .86 * ao ** 1.35) * k; ds = lambda a: a.reshape(h, ss, w, ss, -1).mean((1, 3)); aa = ds(k)[..., 0]; d = np.maximum(aa, 1e-3)[..., None]; C[y:y + h, x:x + w] = ds(V.rgb * f[..., None]) / d * (aa > 0)[..., None]; N[y:y + h, x:x + w] = ds(U.rgb * k[..., None]) / d; AL[y:y + h, x:x + w] = aa
    print(f'그림 {time.time() - t0:.0f}s', flush=True); write(C, N, AL, Q, ppm, W, H, prev)
def write(C, N, a, Q, ppm, W, H, prev):
    from PIL import Image
    # 낡은 천: 색을 조금 죽이고 큰 얼룩·잔 결을 넣는다
    rg = np.random.default_rng(8); up = lambda k, am: 1 + am * (np.asarray(Image.fromarray((rg.random((H // k + 2, W // k + 2)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255 - .5) * 2; l = (C * (.2126, .7152, .0722)).sum(-1, keepdims=True); C = ((l + (C - l) * .74) * (up(22, .20) * up(7, .15) * up(2, .10))[..., None] * .94).astype(np.float32)
    c, n = bleed(C, a), bleed(N, a); OUT = G + 'g2/assets/env/veg/'; im = Image.fromarray((np.dstack([srgb(c), a]) * 255 + .5).astype(np.uint8), 'RGBA'); im.save(OUT + 'g2env_f_people_a.webp', quality=80, alpha_quality=80, method=6, exact=True); Image.fromarray((np.clip(n, 0, 1) * 255 + .5).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + 'g2env_f_people_n.jpg', quality=80)
    idx = {n: {'uv': [x / W, y / H, w / W, h / H], 'w': round(w / ppm, 3), 'h': round(h / ppm, 3)} for n, (x, y, w, h, *_) in Q.items()}; f = OUT + 'g2env_f.json'; J = json.load(open(f)); J['g2env_f_people'] = idx; J['people'] = {n: dict(stride=K['stride'], n=K['frames']) for n, K in KINDS.items()}; J['people']['ox'] = dict(stride=1.6, n=4); J['people']['sled'] = dict(stride=1, n=1); json.dump(J, open(f, 'w'), separators=(',', ':')); print('people', os.path.getsize(OUT + 'g2env_f_people_a.webp') // 1024, 'KB', os.path.getsize(OUT + 'g2env_f_people_n.jpg') // 1024, 'KB')
    if prev: q = Image.new('RGBA', (W, H), (150, 158, 166, 255)); q.alpha_composite(im); q.convert('RGB').save(prev)
if __name__ == '__main__':
    if sys.argv[1] == 'look': look(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 else None)
    elif sys.argv[1] == 'soft': soft(sys.argv[2] if len(sys.argv) > 2 else None)
    else: bake(sys.argv[2] if len(sys.argv) > 2 else None)
