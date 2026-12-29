"""천 계산(bag_sim.py)으로 얻은 모래주머니 두 장을 고쳐 쓰는 도구.
P = Pile(g, base); P.bag(x, z, yaw, l, w, h, tint, step): step 0 가장 촘촘 … 4 성김. 아래 주머니들의 윗면을 따라 스스로 내려앉는다(이음새 위에서 휘고 처진다)."""
import math, numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter, map_coordinates
_r = np.random.default_rng(7); _P = _r.permutation(256); _P = np.concatenate([_P, _P, _P]); _G = _r.normal(size=(256, 3)); _G /= np.linalg.norm(_G, axis=1, keepdims=True)
def vn(x, y, z):  # 한꺼번에 계산하는 기울기 잡음(-1..1)
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float)); X, Y, Z = np.floor(x), np.floor(y), np.floor(z); a, b, c = x - X, y - Y, z - Z; X, Y, Z = X.astype(int) & 255, Y.astype(int) & 255, Z.astype(int) & 255; f = lambda t: t * t * t * (t * (t * 6 - 15) + 10); u, v, w = f(a), f(b), f(c); r = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): g = _G[_P[_P[_P[X + i] + Y + j] + Z + k] & 255]; r = r + (u if i else 1 - u) * (v if j else 1 - v) * (w if k else 1 - w) * (g[..., 0] * (a - i) + g[..., 1] * (b - j) + g[..., 2] * (c - k))
    return r * 1.6
def vf(x, y, z, o=4): return sum(vn(x * 2 ** i, y * 2 ** i, z * 2 ** i) * .5 ** i for i in range(o))
D = '/work/games/art/g2env/sim/single.npz'
def load():
    z = np.load(D); P = z['p'].astype(float); n = len(z['uv']); top, bot, uv, ij = z['bot'], z['top'], z['uv'].astype(float), z['ij'].astype(float); out = []
    for b in range(2):
        q = P[b * n:(b + 1) * n].copy()
        if b: q = np.column_stack([q[:, 2], q[:, 1], -q[:, 0]])
        q -= [(q[:, 0].max() + q[:, 0].min()) / 2, 0, (q[:, 2].max() + q[:, 2].min()) / 2]; X, Z = q[:, 0] / .3, q[:, 2] / .2; A = lambda x, z_: np.column_stack([x ** i * z_ ** j for i in range(5) for j in range(3)])
        ib = bot[3:-3, 3:-3].ravel(); c = np.linalg.lstsq(A(X[ib], Z[ib]), q[ib, 1], rcond=None)[0]; e = np.clip(X, -.86, .86), np.clip(Z, -.80, .80); q[:, 1] -= A(*e) @ c * (1 if b else .6); q[:, 1] -= np.percentile(q[ib, 1], 20); hh = np.percentile(q[:, 1], 98); q[:, 1] = np.clip(q[:, 1], -.22 * hh, 1.2 * hh)
        L = q[:, 0].max() - q[:, 0].min(), max(1e-3, np.percentile(q[:, 1], 98)), q[:, 2].max() - q[:, 2].min(); out.append((q / np.array(L), L))
    return out, top, bot, uv, ij
BAGS, TOP, BOT, UV, IJ = load()
EYES = [(0, 0, 0), (.4, .05, .1), (-.4, .05, .1), (0, .25, .2), (0, -.2, .3), (.2, .1, -.25), (-.2, .1, -.25)]
class Pile:
    def __init__(s, g, base=-1.3, x=(-2.6, 2.6), z=(-3.2, -.4), res=.02): s.g = g; s.x0, s.z0, s.res = x[0], z[0], res; s.H = np.full((int((x[1] - x[0]) / res) + 1, int((z[1] - z[0]) / res) + 1), base, float); s.k = 0
    def at(s, F, x, z): return map_coordinates(F, [(x - s.x0) / s.res, (z - s.z0) / s.res], order=1, mode='nearest')
    def top(s, x, z): return float(s.at(maximum_filter(s.H, 3), np.array([x]), np.array([z]))[0])
    def raise_to(s, fn):  # 땅·판자 같은 다른 물건의 높이를 알려 준다
        a = s.x0 + np.arange(s.H.shape[0]) * s.res; b = s.z0 + np.arange(s.H.shape[1]) * s.res
        for i, x in enumerate(a):
            for j, z in enumerate(b): h = fn(x, z); s.H[i, j] = max(s.H[i, j], h) if h is not None else s.H[i, j]
    def bag(s, x, z, yaw=0, l=.52, w=.31, h=.135, tint=(1, 1, 1), step=2, kind=None, stiff=.34, full=.62, cull=True, dy=0, mud=.6):
        g = s.g; r = g.r; s.k += 1; sd = r.random() * 90; q, L = BAGS[kind if kind is not None else (1 if r.random() < .62 else 0)]; q = q.copy(); mx = r.choice((1, -1)); mz = r.choice((1, -1)); flip = mx * mz < 0; q *= [l * mx, h, w * mz]
        U, V = q[:, 0] / (l / 2), q[:, 2] / (w / 2); eu, ev = np.abs(U), np.abs(V); up = np.zeros(len(q)); up[TOP[1:-1, 1:-1].ravel()] = 1
        # 꽉 찬 속: 천 계산 꼴과 도톰한 베개 꼴을 섞는다
        hh = np.clip((1 - np.minimum(1, eu) ** 6) * (1 - np.minimum(1, ev) ** 3.8), 0, 1) ** .46; ana = h * (.47 + np.where(up > 0, .53, -.45) * hh); q[:, 1] = q[:, 1] * (1 - full) + ana * full
        # 잔주름: 끝에서 뻗는 주름, 비스듬한 눌림, 울퉁불퉁한 속
        A, B = q[:, 0], q[:, 2]; N1 = vn(A * 5 + sd, B * 7, sd); N2 = vn(A * 13 - sd, B * 17, sd + 4); N3 = vn((A * .8 + B * .6) * 9 + sd, (B * .8 - A * .6) * 3.2, sd + 8)
        en = np.clip((eu - .38) / .5, 0, 1) ** 1.3 * np.clip((1.02 - eu) / .14, 0, 1); sg = np.clip((ev - .45) / .4, 0, 1) * np.clip((1.03 - ev) / .12, 0, 1)
        d = en * .0062 * np.sin(V * 15 + sd + N1 * 5) + sg * .0040 * np.sin(U * 24 + sd * 2 + N1 * 6) + .012 * N1 + .0045 * N2 - .010 * np.clip(.16 - np.abs(N3), 0, 1) / .16 * (1 - .6 * np.maximum(eu, ev) ** 3); q[:, 1] += d * np.where(up > 0, 1., .35) * np.clip(1.15 - np.maximum(eu, ev) ** 6, 0, 1)
        c, sn = math.cos(yaw), math.sin(yaw); X = x + q[:, 0] * c + q[:, 2] * sn; Z = z - q[:, 0] * sn + q[:, 2] * c
        S0 = maximum_filter(s.H, 3); S1 = gaussian_filter(S0, 2.2); a = s.at(S1, X, Z); core = (eu < .82) & (ev < .8); M = np.column_stack([X, Z, np.ones_like(X)]); cf = np.linalg.lstsq(M[core], a[core], rcond=None)[0]; gs = math.hypot(cf[0], cf[1]); cg = min(1, .20 / max(gs, 1e-6)); cx, cz = X[core].mean(), Z[core].mean(); pc = cf[0] * cx + cf[1] * cz + cf[2]; pl = pc + (cf[0] * (X - cx) + cf[1] * (Z - cz)) * cg; Y = q[:, 1] + pl + np.clip(a - pl, -.05, .05) * stiff
        lo = np.zeros(len(q), bool); lo[BOT[3:-3, 3:-3].ravel()] = True; gap = s.at(s.H, X[lo], Z[lo]) - Y[lo]; Y += np.percentile(gap, 74) - .010 + dy
        P = np.column_stack([X, Y, Z]); si, sj = {1: (2, 1), 2: (4, 2), 3: (4, 4), 4: (8, 5)}.get(step, (1, 1)); ii = list(range(0, 32, si)) + [32]; jj = list(range(0, 20, sj)) + [20]; F = []
        for G_, bt in ((TOP, 1), (BOT, 0)):
            T_ = G_[np.ix_(ii, jj)]; A_, B_, C_, D_ = T_[:-1, :-1], T_[1:, :-1], T_[1:, 1:], T_[:-1, 1:]; tr = [(A_, D_, C_), (A_, C_, B_)] if not bt else [(A_, B_, C_), (A_, C_, D_)]
            for t in tr: F.append(np.stack([v.ravel() for v in (t if not flip else t[::-1])], 1))
        F = np.concatenate(F); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); VN = np.zeros_like(P); [np.add.at(VN, F[:, k], fn) for k in range(3)]; VN /= np.linalg.norm(VN, axis=1, keepdims=True) + 1e-12
        if cull: m = P[F].mean(1); u = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12); keep = np.zeros(len(F), bool); [keep.__ior__(np.einsum('ij,ij->i', u, np.array(e) - m) > -.03) for e in EYES]; F = F[keep]
        # 흙때: 아래·이음새·움푹한 곳이 짙고 등은 먼지빛
        md = vf(X * 3.1 + sd, Z * 3.1, sd); fine = vn(X * 23, Z * 23, sd); t = np.clip(.5 + md * 1.5 + fine * .35 + .35 * np.maximum(eu, ev) ** 5 - .25 * VN[:, 1] - d * 26, 0, 1) * mud; col = np.array(tint)[None] * (1 - t[:, None] * (1 - np.array([.40, .345, .29]))[None]) * (1 + .10 * fine[:, None])
        uo, vo = r.random() * 3, r.random() * 3; ids = {}; g.set('burlap', None, True); keepc = g.col
        for f in F:
            tr = []
            for k in f:
                if k not in ids: g.col = tuple(col[k]); ids[k] = g.v(tuple(P[k]), tuple(VN[k]), UV[k % len(UV), 0] / .66 * l * 1.12 + uo, UV[k % len(UV), 1] / .40 * w * 1.12 + vo)
                tr.append(ids[k])
            g.tri(*tr)
        g.col = keepc; tp = TOP[1:-1, 1:-1].ravel(); a, b = np.round((X[tp] - s.x0) / s.res).astype(int), np.round((Z[tp] - s.z0) / s.res).astype(int)
        for da in (0, 1):
            for db in (0, 1): ia, ib_ = np.clip(a + da, 0, s.H.shape[0] - 1), np.clip(b + db, 0, s.H.shape[1] - 1); np.maximum.at(s.H, (ia, ib_), Y[tp])
        return s
