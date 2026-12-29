"""Garment builders and brush painting (shared by the hero, the companions and the boss)."""
from head import *
from kit import _L, _fp, _ip, _up, _cf
def P_(name, G, W, paint, closed=True, dens=1., auto=None, flip=False, rect_of=None, **m):
    """part from a grid of points (rows, columns, 3); keeps the grid so that brush strokes can be placed in surface coordinates"""
    v, tri, st, size = grid(G, closed, flip, auto); g = np.concatenate([G, G[:, :1]], 1) if closed else G; return Part(name, v, tri, st, size, W(v) if callable(W) else W, paint, dens, rect_of, None, grid=g, **m)
class Tube:
    """body surface from a table of rings: y -> (half width, front, back, centre z). at(theta, y, off) gives points on it"""
    def __init__(s, T, p=2.25): s.y = np.array([r[0] for r in T], float); s.T = np.array([r[1:5] for r in T], float); s.pw = np.array([r[5] if len(r) > 5 else p for r in T], float)
    def at(s, th, y, off=0., y2=None):
        th, y = np.broadcast_arrays(np.asarray(th, float), np.asarray(y, float)); a, f, b, z = np.moveaxis(pch(s.y, s.T, y), -1, 0); p = pch(s.y, s.pw, y); sn, cs = np.sin(th), np.cos(th); e = 2 / p; x = np.sign(sn) * np.abs(sn) ** e * (a + off); zz = z + np.sign(cs) * np.abs(cs) ** e * (np.where(cs > 0, f, b) + off); return np.stack([x, y if y2 is None else np.broadcast_to(y2, y.shape), zz], -1)
def shell(name, sk, G, W, paint_out, paint_in, thick=.010, dens=1., dens_in=.35, edge=1.):
    """open cloth panel with an outside and a lining. G (rows from the top down or up, columns, 3)"""
    G = np.asarray(G, float); v, tri, st, size = grid(G, False); n = vnormals(v, tri); R, C, _ = G.shape; r, c = np.meshgrid(np.linspace(0, 1, R), np.linspace(0, 1, C), indexing='ij'); e = np.minimum(np.minimum(c, 1 - c) * (C - 1), np.minimum(1, (1 - r) * (R - 1) if edge else 1)); e = np.clip(e, 0, 1).reshape(-1, 1); vi = v - n * thick * (e if edge else 1); on = n * 1.; A = Part(name, v, tri, st, size, W(v), paint_out, dens, None, n, on=on, grid=G); B = Part(name + '_in', vi, tri[:, ::-1], st, size, W(v), paint_in, dens_in, None, -n, on=-on, grid=G); return [A, B]
def gridpt(g, s, t):
    """point of a grid at surface coordinates"""
    R, C, _ = g.shape; ds = np.linalg.norm(np.diff(g, axis=1), axis=2).mean(0); u = np.r_[0, np.cumsum(ds)]; u /= u[-1]; dt = np.linalg.norm(np.diff(g, axis=0), axis=2).mean(1); w = np.r_[0, np.cumsum(dt)]; w /= w[-1]; s, t = np.asarray(s, float), np.asarray(t, float); s = s % 1. if np.abs(g[:, 0] - g[:, -1]).max() < 1e-6 and len(s) and (s.min() < 0 or s.max() > 1) else s; c = np.interp(s, u, np.arange(C)); r = np.interp(t, w, np.arange(R)); c0 = np.minimum(c.astype(int), C - 2); r0 = np.minimum(r.astype(int), R - 2); fc, fr = (c - c0)[:, None], (r - r0)[:, None]; return (g[r0, c0] * (1 - fc) + g[r0, c0 + 1] * fc) * (1 - fr) + (g[r0 + 1, c0] * (1 - fc) + g[r0 + 1, c0 + 1] * fc) * fr
# ------------------------------------------------------------------ noise and brush
_rng = np.random.default_rng(5); _H = _rng.random((64, 64, 64)).astype(np.float32)
def noise(p, f):
    """soft value noise 0..1"""
    q = np.asarray(p) * f + 100.3; i = np.floor(q).astype(int); w = q - i; w = w * w * (3 - 2 * w); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + _H[(i[:, 0] + a) & 63, (i[:, 1] + b) & 63, (i[:, 2] + c) & 63] * np.abs(1 - a - w[:, 0]) * np.abs(1 - b - w[:, 1]) * np.abs(1 - c - w[:, 2])
    return o
def brushy(c, along=None, f=26., k=.5):
    """streaky tone along a direction field (default: the t direction of the part) -1..1"""
    a = np.c_[c.s * c.part.size[0], c.t * c.part.size[1] * .13, 0 * c.s]; return ((noise(a, f) - .5) * 1.2 + (noise(a, f * 2.7) - .5) * .7 + (noise(c.p, 7.) - .5) * .8) * k * 2
def stroke(c, pts, w, soft=(.0, 1.), st=True, n=28, side=1):
    """brush stroke on the surface. pts = [(s,t)..] (or 3D points when st=False), w = widths in metres along it. Crisp on one side, fading on the other. -> strength 0..1"""
    P = gridpt(c.part.meta['grid'], *catmull(np.c_[pts, np.zeros(len(pts))], n)[:, :2].T) if st else catmull(pts, n); P = np.ascontiguousarray(P, F); W = np.max(w); m = np.where(((c.p > P.min(0) - W) & (c.p < P.max(0) + W)).all(1))[0]; o = np.zeros(len(c.p))
    if not len(m): return o
    l = np.linalg.norm(np.diff(P, axis=0), axis=1); cum = np.ascontiguousarray(np.r_[0, np.cumsum(l)] / max(l.sum(), 1e-9), F); p = np.ascontiguousarray(c.p[m], F); nr = np.ascontiguousarray(c.n[m], F); d, t, sd = (np.zeros(len(m), F) for _ in range(3)); _L.polyd(len(m), _fp(p), _fp(nr), len(P), _fp(P), _fp(cum), _cf(float(W)), _fp(d), _fp(t), _fp(sd)); ok = t >= 0; ww = pch(np.linspace(0, 1, len(w)), w, np.clip(t, 0, 1)); x = np.where(sd * side > 0, d, -d * 3.2) / np.maximum(ww, 1e-5); a = c.px * 1.2 / np.maximum(ww, 1e-5); k = np.where(x < 0, np.clip(1 + x / np.maximum(a * 2, .10), 0, 1), np.clip(1 - (x - soft[0]) / max(soft[1] - soft[0], 1e-6), 0, 1)); k = k * ok * np.clip(ww / (c.px * 1.5), 0, 1); o[m] = k; return o
def line(c, pts, w, st=True, n=40, smooth=True):
    """clean line of even width (seams, hems, cords)"""
    P = gridpt(c.part.meta['grid'], *(catmull(np.c_[pts, np.zeros(len(pts))], n)[:, :2].T if smooth and len(pts) > 2 else np.asarray(pts, float).T)) if st else np.asarray(pts, float); P = np.ascontiguousarray(P, F); W = np.max(w) * 2 + c.px * 2; m = np.where(((c.p > P.min(0) - W) & (c.p < P.max(0) + W)).all(1))[0]; o = np.zeros(len(c.p))
    if not len(m): return o
    l = np.linalg.norm(np.diff(P, axis=0), axis=1); cum = np.ascontiguousarray(np.r_[0, np.cumsum(l)] / max(l.sum(), 1e-9), F); p = np.ascontiguousarray(c.p[m], F); nr = np.ascontiguousarray(c.n[m], F); d, t, sd = (np.zeros(len(m), F) for _ in range(3)); _L.polyd(len(m), _fp(p), _fp(nr), len(P), _fp(P), _fp(cum), _cf(float(W)), _fp(d), _fp(t), _fp(sd)); ww = w if np.isscalar(w) else pch(np.linspace(0, 1, len(w)), w, np.clip(t, 0, 1)); o[m] = np.where(t >= 0, np.clip((ww / 2 - d) / (c.px * 1.3) + .5, 0, 1), 0); return o
def cloth_col(c, base, dark, light, grad=(.92, 1.04), ao=.75, br=.05, folds=(), lights=(), warm=0.):
    """painted cloth: gradient along t, occlusion tinted, brush grain, dark folds and light ridges"""
    b, d, l = (hexc(x) if isinstance(x, str) else np.asarray(x) for x in (base, dark, light)); rgb = np.tile(b, (len(c.s), 1)); g = mix(grad[0], grad[1], c.t)[:, None]; rgb = rgb * g; k = brushy(c); rgb = rgb * (1 + k * br)[:, None]; rgb = over(rgb, l, np.clip(k - .35, 0, 1) * .35); a = np.clip((1 - c.ao) * 1.25, 0, 1); rgb = over(rgb, d, a * ao)
    if len(folds): f = np.max(folds, 0); rgb = over(rgb, d, f * .85)
    if len(lights): f = np.max(lights, 0); rgb = over(rgb, l, f * .75)
    return rgb
# ------------------------------------------------------------------ limbs
def arm_path(sk, side='l', ext=0.):
    S, E, H = sk.p(f'upperarm_{side}'), sk.p(f'lowerarm_{side}'), sk.p(f'hand_{side}'); return S, E, H
def sleeve(sk, name, rings, C=14, paint='sleeve', dens=1., W=None, end_in=.05):
    """rings: list of (position 0 shoulder .. 1 elbow .. 2 wrist (.. beyond), upper radius, lower radius, half thickness, drop power). The lower side hangs"""
    S, E, H = arm_path(sk); u = np.array([r[0] for r in rings], float); d1, d2 = unit(E - S), unit(H - E); K_ = np.array([S + [-.105, .004, 0], S + [-.045, .004, 0], S + [.012, -.012, 0], mix(S, E, .5), E, mix(E, H, .5), H, H + d2 * .08]); ku = np.array([-.36, -.17, .03, .5, 1, 1.5, 2, 2 + .08 / np.linalg.norm(H - E)]); from scipy.interpolate import PchipInterpolator, CubicSpline; cs = CubicSpline(ku, K_); path = cs(u); T = unit(cs(u, 1)); dn = np.array([0, -1., 0]); D = unit(dn - (T @ dn)[:, None] * T); N = np.cross(T, D); th = np.linspace(0, 2 * np.pi, C, endpoint=False); G_ = []
    for k, r in enumerate(rings): _, ru, rl, hw, pw = r; cs_, sn = np.cos(th), np.sin(th); x = np.where(cs_ > 0, cs_ * rl, cs_ * ru); y = np.sign(sn) * np.abs(sn) ** .85 * hw * np.where(cs_ > 0, 1 - pw * cs_ ** 2, 1); G_.append(path[k] + x[:, None] * D[k] + y[:, None] * N[k])
    G_ = np.array(G_); G_ = np.concatenate([np.repeat(path[:1, None], C, 1), G_]); path, T, D, N = (np.r_[q[:1], q] for q in (path, T, D, N)); return G_, path, T, D, N
def leg_axis(sk): return sk.p('thigh_l'), sk.p('calf_l'), sk.p('foot_l')
def limb_rings(A, B, C_, table, C=14, front=(0, 0, 1), p=2.1):
    """rings along hip -> knee -> ankle: table (position 0..1..2, half side, front, back[, shift z])"""
    u = np.array([r[0] for r in table], float); from scipy.interpolate import CubicSpline; K_ = np.array([A, mix(A, B, .5), B, mix(B, C_, .5), C_]); cs = CubicSpline([0, .5, 1, 1.5, 2], K_); path = cs(u); T = unit(cs(u, 1)); Z = np.asarray(front, float); Z = unit(Z - (T @ Z)[:, None] * T); X = np.cross(-T, Z); path = path + Z * np.array([r[4] if len(r) > 4 else 0. for r in table])[:, None]; return loft(path, X, Z, np.array([r[1] for r in table]), np.array([[r[2], r[3]] for r in table]), C, p), path, X, Z
