"""Fold-over collars with points for the clothes of the game (the pattern makers only make a band). Laid on the plain young man's jacket, carried over to the other builds by the jacket's own points.
    c = Collar(o, who, kind) ; c.drop[l] = points of the old band ; c.lay(l) -> pos{who}, nor{who}, uv 0..1, W, tri ; c.shade(p, n) = shadow the collar throws on jacket texels"""
import numpy as np
from scipy.spatial import cKDTree
from raster import normals
from rig import *
KIND = {      # opening angle, stand (back, side, front), width of the fall (back, side, point), way of the point: 0 straight down 90 sideways, lift of the point
 'open': dict(gap=21, stand=(.028, .034, .006), fall=(.047, .052, .082), way=52, lift=.007), 'wide': dict(gap=23, stand=(.028, .035, .004), fall=(.054, .060, .094), way=56, lift=.008),
 'shut': dict(gap=5, stand=(.025, .030, .017), fall=(.036, .040, .058), way=24, lift=.004), 'pad': dict(gap=6, stand=(.027, .032, .017), fall=(.044, .049, .066), way=30, lift=.006, thick=1.9),
}
def ss(x, a=0., b=1.): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def islands(m):
    T = m['tri']; par = np.arange(len(m['v']))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a, b, c in T: par[f(a)] = f(b); par[f(b)] = f(c)
    return np.array([f(i) for i in range(len(par))])
class Collar:
    def __init__(s, o, OF, who, kind):
        s.o, s.OF, s.who, s.k = o, OF, who, dict(dict(thick=1.), **KIND[kind]); s.drop = {}
        for l in ('near', 'mid', 'far'): m = o.mesh(l, 'jacket'); L = islands(m); y = m['v'][:, 1]; s.drop[l] = np.isin(L, [i for i in np.unique(L) if y[L == i].min() > 1.34 and np.abs(m['v'][L == i][:, 0]).max() < .17])
        m = s.m = o.mesh('near', 'jacket'); d = s.drop['near']; s.b = np.where(~d)[0]; v = m['v']; band = v[d]; t, _ = cKDTree(band).query(v[s.b]); q = v[s.b][(t < .0075) & (v[s.b][:, 1] > 1.36)]; s.cz = .016; th = np.abs(np.arctan2(q[:, 0], q[:, 2] - s.cz)); r = np.hypot(q[:, 0], q[:, 2] - s.cz)
        g = np.linspace(0, np.pi, 37); fit = lambda a: np.array([np.sum(a * np.exp(-((th - x) / .16) ** 2)) / np.sum(np.exp(-((th - x) / .16) ** 2)) for x in g]); s.g, s.rb, s.yb = g, fit(r), fit(q[:, 1])
        k = s.b; s.tv = cKDTree(v[k]); T = m['tri'][~d[m['tri']].any(1)]; a, b, c = v[T].transpose(1, 0, 2); n = m['n'][T]; W = np.random.default_rng(1).dirichlet((1, 1, 1), (len(T), 14)); P = np.einsum('tkj,jtd->tkd', W, np.stack([a, b, c])).reshape(-1, 3); N = unit(np.einsum('tkj,tjd->tkd', W, n).reshape(-1, 3)); keep = P[:, 1] > 1.22; s.P, s.N = P[keep], N[keep]; s.t = cKDTree(s.P)
        s.grid = {l: s.shape(nu) for l, nu in (('near', 23), ('mid', 15))}
    def on(s, p):
        """nearest place on the jacket: point, normal"""
        d, i = s.t.query(p, k=6); w = 1 / (d + 1e-4); w /= w.sum(); n = unit((s.N[i] * w[:, None]).sum(0)); c = (s.P[i] * w[:, None]).sum(0); return p - n * ((p - c) @ n), n
    def walk(s, p, d, L, step=.004):
        p, n = s.on(p); o = [p]
        for _ in range(int(round(L / step))): d = unit(d - n * (d @ n)); p, n = s.on(p + d * step); o.append(p)
        return np.array(o), n
    def shape(s, nu):
        k = s.k; gap = np.radians(k['gap']); half = nu // 2; u = np.linspace(0, 1, half + 1); th = gap + (np.pi - gap) * u ** .92; R = []
        for i, t in enumerate(th):
            rb, yb = np.interp(t, s.g, s.rb), np.interp(t, s.g, s.yb); f = ss(np.degrees(t), 25, 85); bk = ss(np.degrees(t), 100, 165); mix = lambda x: (x[2] * (1 - f) + x[1] * f) * (1 - bk) + x[0] * bk; hs, L = mix(k['stand']), mix(k['fall']); e = np.array([np.sin(t), 0, np.cos(t)]); B = np.array([0, yb, s.cz]) + e * rb; w = np.radians(k['way']); front = np.array([np.sin(w), -np.cos(w), .1]); side = unit(e * [1, 0, .75] + [0, -.25, 0]); down = np.array([0, -1, -.4]); dr = unit(front * (1 - ss(np.degrees(t), 25, 75)) + side * ss(np.degrees(t), 25, 75) * (1 - bk) + (down + e * .35) * bk)
            path, n = s.walk(B, dr, L); kk = k['thick']; up = np.array([0, 1., 0]); lean = .10 + .18 * f; T = B + (up + e * lean * (1 - bk)) * hs - e * .002; A = lambda q: path[int(round(q * (len(path) - 1)))]; nm = lambda q: s.on(A(q))[1]; E = A(1.) + nm(1.) * .0045 * kk; lift = k['lift'] * (1 - ss(np.degrees(t), gap * 57 + 4, gap * 57 + 45)); E = E + nm(1.) * lift
            top = T + up * .0035 * kk + e * .004 * kk; out = T + e * .0105 * kk - up * (.0035 + .10 * hs); M1 = A(.38) + nm(.38) * (.0045 + .22 * hs) * kk; M2 = A(.72) + nm(.72) * .0062 * kk; low = A(1.) + nm(1.) * .0008; R.append([B - e * .003 - up * .004, T, top, out, M1, M2, E, low + (E - M2) * .02])
        R = np.array(R); F = R * [-1, 1, 1]; G = np.concatenate([R, F[::-1][1:]]) if nu % 2 else np.concatenate([R, F[::-1]]); return G      # left front end -> back -> right front end
    def lay(s, l):
        G = s.grid[l]; G = G if l == 'near' else G[:, [0, 1, 2, 4, 6, 7]]; nu, nv = G.shape[:2]; P = G.reshape(-1, 3); q = np.arange(nu * nv).reshape(nu, nv); a, b, c, d = q[:-1, :-1].ravel(), q[1:, :-1].ravel(), q[1:, 1:].ravel(), q[:-1, 1:].ravel(); T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); n = normals(P, T); mid = P[q[nu // 2, 2]]
        if n[q[nu // 2, 2]][1] < 0: T = T[:, ::-1]; n = -n
        L = lambda x: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=1))]); us = L(s.grid['near'][:, 6])[np.round(np.linspace(0, len(s.grid['near']) - 1, nu)).astype(int)]; H = s.grid['near']; vs = np.mean([L(x) for x in H[3:-3]], 0); vs = vs if l == 'near' else vs[[0, 1, 2, 4, 6, 7]]; uv = np.stack([np.repeat(us / us[-1], nv), np.tile(vs / vs[-1], nu)], 1); 
        if l == 'near': s.size = (us[-1], vs[-1]); s.vs = vs / vs[-1]
        v = s.m['v']; k = s.b; e, i = s.tv.query(P, k=5); w = 1 / (e + .004) ** 2; w /= w.sum(1, keepdims=True); W = np.einsum('ik,ikb->ib', w, s.m['W'][k][i]); ne, sp = IDX['neck_01'], IDX['spine_03']; r = np.tile(np.array([.30, .42, .42, .36, .16, .05, 0, 0]) if l == 'near' else np.array([.30, .42, .42, .16, 0, 0]), nu); W = W * (1 - r[:, None]); W[:, ne] += r; W /= W.sum(1, keepdims=True); pos, nor = {}, {}
        for x in s.who: d = s.OF[x].mesh('near', 'jacket')['v'][k] - v[k]; Q = P + np.einsum('ik,ikd->id', w, d[i]); pos[x] = Q; m = normals(Q, T); nor[x] = m
        return pos, nor, uv, W, T
    def shade(s, p, n):
        """0..1 light left on jacket texels: dark below the fall, a soft shadow beyond its edge"""
        G = s.grid['near']; from scipy.interpolate import RegularGridInterpolator as RG; nu, nv = G.shape[:2]; f = RG((np.linspace(0, 1, nu), np.linspace(0, 1, 4)), G[:, 3:7]); U, V = np.meshgrid(np.linspace(0, 1, 160), np.linspace(0, 1, 26), indexing='ij'); Q = f(np.stack([U.ravel(), V.ravel()], 1)); e = Q.reshape(160, 26, 3)[:, -1]; near = (p[:, 1] > 1.26) & (np.abs(p[:, 0]) < .24); o = np.ones(len(p)); q = p[near]; d, _ = cKDTree(Q).query(q); de, _ = cKDTree(e).query(q + np.array([0, .006, 0])); o[near] = np.minimum(1 - .55 * np.exp(-(np.maximum(d - .006, 0) / .010) ** 2), 1 - .40 * np.exp(-(de / .013) ** 2)); return o

class Hood(Collar):
    """hood of the winter parka lying on the back: a pile lined rim round the neck, a sagging bag behind"""
    KEY = {      # (distance from the neck axis, height) of nine lines from the lining to the underside, for front, side and back
     20: ((.066, 1.397), (.071, 1.424), (.080, 1.431), (.090, 1.425), (.096, 1.413), (.099, 1.401), (.098, 1.390), (.095, 1.384), (.088, 1.383)),
     88: ((.077, 1.452), (.082, 1.492), (.094, 1.503), (.109, 1.494), (.119, 1.477), (.124, 1.462), (.124, 1.450), (.120, 1.443), (.112, 1.441)),
     128: ((.080, 1.452), (.083, 1.490), (.096, 1.502), (.120, 1.492), (.142, 1.464), (.156, 1.430), (.158, 1.400), (.150, 1.384), (.136, 1.386)),
     180: ((.068, 1.440), (.074, 1.478), (.088, 1.492), (.118, 1.482), (.146, 1.448), (.163, 1.400), (.166, 1.352), (.156, 1.322), (.139, 1.324))}
    def __init__(s, o, OF, who):
        super().__init__(o, OF, who, 'open'); s.grid = {l: s.bag(nu) for l, nu in (('near', 29), ('mid', 17))}
    def bag(s, nu):
        ks = sorted(s.KEY); T = np.array([s.KEY[k] for k in ks]); th = np.concatenate([np.linspace(14, 180, nu // 2 + 1), 360 - np.linspace(14, 180, nu // 2 + 1)[::-1][1:]]); G = []; r = np.random.default_rng(3); ph = r.uniform(0, 6.28, 9)
        for t in th:
            a = min(t, 360 - t); i = np.clip(np.searchsorted(ks, a) - 1, 0, len(ks) - 2); f = ss(a, ks[i], ks[i + 1]); q = T[i] * (1 - f) + T[i + 1] * f; e = np.radians(t); d = np.array([np.sin(e), 0, np.cos(e)]); L = []
            for j, (rr, y) in enumerate(q):
                bk = ss(a, 95, 150); sag = (.0055 * np.sin(3.1 * e + ph[j] * .35 + 1) + .0040 * np.sin(5.3 * e + ph[3] + j * .9)) * (j in (3, 4, 5, 6)) * bk; seam = -.0050 * np.exp(-((a - 180) / 6.) ** 2) * (3 <= j <= 7) - .0030 * np.exp(-((a - 132) / 6.) ** 2) * (3 <= j <= 6); p = np.array([0, y - (.010 * bk * (.5 + .5 * np.sin(2.2 * e + 2.)) if j in (6, 7) else 0), s.cz]) + d * (rr + sag + seam)
                if j >= 4:
                    m = s.t.query(p)[1]; c, n = s.P[m], s.N[m]; h = (p - c) @ n; lim = (.012, .010, .007, .004, .0008)[j - 4]; p = p + n * max(lim - h, 0)
                L.append(p)
            G.append(L)
        return np.array(G)
    def lay(s, l):
        G = s.grid[l]; rows = list(range(9)) if l == 'near' else [0, 1, 2, 3, 5, 7, 8]; H = s.grid['near']; L = lambda x: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=1))]); nu = G.shape[0]; ua = L(H[:, 4]); us = ua[np.round(np.linspace(0, len(ua) - 1, nu)).astype(int)] / ua[-1]; va = np.mean([L(x) for x in H], 0); vs = va / va[-1]
        if l == 'near': s.size = (ua[-1], va[-1]); s.vs = vs
        G = G[:, rows]; nv = len(rows); P = G.reshape(-1, 3); q = np.arange(nu * nv).reshape(nu, nv); a, b, c, d = q[:-1, :-1].ravel(), q[1:, :-1].ravel(), q[1:, 1:].ravel(), q[:-1, 1:].ravel(); T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); n = normals(P, T)
        if n[q[nu // 2, 2]][1] < 0: T = T[:, ::-1]; n = -n
        uv = np.stack([np.repeat(us, nv), np.tile(vs[rows], nu)], 1); v = s.m['v']; k = s.b; e, i = s.tv.query(P, k=5); w = 1 / (e + .004) ** 2; w /= w.sum(1, keepdims=True); W = np.einsum('ik,ikb->ib', w, s.m['W'][k][i]); ne, sp = IDX['neck_01'], IDX['spine_03']; th = np.degrees(np.abs(np.arctan2(P[:, 0], P[:, 2] - s.cz))); bk = ss(th, 95, 150); W *= (1 - .85 * bk)[:, None]; W[:, sp] += .85 * bk; r = np.tile(np.array([.40, .46, .42, .22, .08, 0, 0, 0, 0])[rows], nu) * (1 - .45 * bk); W /= W.sum(1, keepdims=True); W *= (1 - r)[:, None]; W[:, ne] += r; pos, nor = {}, {}
        for x in s.who: d = s.OF[x].mesh('near', 'jacket')['v'][k] - v[k]; Q = P + np.einsum('ik,ikd->id', w, d[i]); pos[x] = Q; nor[x] = normals(Q, T)
        return pos, nor, uv, W, T
    def shade(s, p, n):
        G = s.grid['near']; from scipy.interpolate import RegularGridInterpolator as RG; nu, nv = G.shape[:2]; f = RG((np.linspace(0, 1, nu), np.linspace(0, 1, 5)), G[:, 4:9]); U, V = np.meshgrid(np.linspace(0, 1, 180), np.linspace(0, 1, 26), indexing='ij'); Q = f(np.stack([U.ravel(), V.ravel()], 1)); e = Q.reshape(180, 26, 3)[:, -4:].reshape(-1, 3); near = (p[:, 1] > 1.20) & (np.abs(p[:, 0]) < .26); o = np.ones(len(p)); q = p[near]; d, _ = cKDTree(Q).query(q); de, _ = cKDTree(e).query(q + np.array([0, .010, 0])); o[near] = np.minimum(1 - .55 * np.exp(-(np.maximum(d - .010, 0) / .016) ** 2), 1 - .45 * np.exp(-(de / .022) ** 2)); return o
