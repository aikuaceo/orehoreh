"""LODs and textures for garments (numpy + a little C, no Blender).
    import cloth, bake
    J = cloth.sew(cloth.jacket('man_kr', ...)); Jl, Jh = cloth.drape(J)
    L = bake.lods(Jl, (1900, 900, 380))                       # [near, mid, far] as dict(v, tri, n, uv, W): goes straight into body.mesh_object or GLB.prim
    c = bake.Canvas(Jl, 1024); c.seams(); c.placket(); c.pocket((.085, 1.285), .13, .15, flap=.055); c.quilt(.045)      # details drawn into the texture, metres on the body
    m = bake.maps(Jl, Jh, 1024, near=L[0], canvas=c, around=[Tl])   # {'normal': (S,S,3) uint8, 'ao': (S,S) uint8, 'dirt': .., 'cover': ..}
    bake.save(m, 'art/x/jacket', base=(.42, .44, .31))        # jacket_n.png, jacket_ao.png and jacket_c.png (ready colour: cloth, dirt, worn edges)
Normal maps are OpenGL style (+Y up, what glTF wants). GLTFLoader handles that; if you put the texture on a material yourself use normalScale.y = -1 (no tangents in the file)."""
import os, sys, ctypes, subprocess, numpy as np
from PIL import Image
import mh, people, skin, cloth
from rig import *
from raster import normals, tri_of
HERE = os.path.dirname(os.path.abspath(__file__)); _so = HERE + '/libbake.so'
if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(HERE + '/bake.c'): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', _so, HERE + '/bake.c', '-lm'])
_L = ctypes.CDLL(_so); F = np.float32; _f = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); _i = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_int)); _c = ctypes.c_float
def _tris(G):
    """quads -> triangles as corner numbers (quad*4 + corner)"""
    q = G.q; o = np.arange(len(q))[:, None] * 4; a = o + [0, 1, 2]; b = o + [0, 2, 3]; ok = lambda t: (lambda x: (x[:, 0] != x[:, 1]) & (x[:, 1] != x[:, 2]) & (x[:, 0] != x[:, 2]))(q.ravel()[t]); return np.concatenate([a[ok(a)], b[ok(b)]])
def fill(S, uv, at, grow=1.0, pad=8):
    """uv (t,3,2), at (t,3,k) -> image (S,S,k) and coverage (2 inside, 1 rim, .5 padding, 0 empty)"""
    k = at.shape[2]; u = np.ascontiguousarray(uv, F); a = np.ascontiguousarray(at, F); o = np.zeros((S, S, k), F); c = np.zeros((S, S), F); _L.uvfill(S, len(u), _f(u), _f(a), k, _f(o), _f(c), _c(grow)); _L.dilate(S, k, _f(o), _f(c), pad); return o, c
# ------------------------------------------------------------------ LODs
POSES = [{'lowerarm_*': (80, 0, 0), 'calf_*': (100, 0, 0), 'thigh_*': (-85, 0, 0), 'spine_02': (20, 0, 0)}, {'upperarm_*': (0, 40, -55), 'thigh_*': (25, 0, 0), 'spine_02': (-15, 20, 0), 'foot_*': (-25, 0, 0)}]
def importance(G):
    """collar, cuffs and the lower edges keep more triangles than the flat cloth"""
    r = np.ones(len(G.v))
    for l, k in (('collar', 5.), ('cuff', 2.), ('hem', 2.), ('sole', 1.5)):
        for x in np.unique(G.lab):
            if x.startswith(l): r[np.unique(G.q[G.lab == x])] = k
    return r
def _groups(G):
    """smoothing group of every quad: cloth 0, collar outside 1 and inside 4, turned-in edges 2, sole 3"""
    g = np.select([G.lab == 'collar', G.lab == 'hem', G.lab == 'sole'], [1, 2, 3], 0); k = np.where(g == 1)[0]
    if len(k) and 'neck' in G.loops: q = G.q[k]; n = np.cross(G.v[q[:, 2]] - G.v[q[:, 0]], G.v[q[:, 3]] - G.v[q[:, 1]]); r = G.v[q].mean(1) - G.v[G.loops['neck']].mean(0); g[k[(n * r * [1, 0, 1]).sum(1) < 0]] = 4
    return g
def corner_normals(G):
    """normal of every quad corner (len(q)*4, 3): smooth on the cloth, but not across the edge to a collar, a hem or a sole (there the surface turns round)"""
    q = G.q; f = np.cross(G.v[q[:, 2]] - G.v[q[:, 0]], G.v[q[:, 3]] - G.v[q[:, 1]]); k = q.ravel().astype(np.int64) * 8 + np.repeat(_groups(G), 4); u, i = np.unique(k, return_inverse=True); n = np.zeros((len(u), 3)); np.add.at(n, i, np.repeat(f, 4, 0)); return unit(n)[i]
def lods(G, targets=(1900, 900, 380), rw=None, ws=3., wb=8., shape=5., drop=()):
    """decimated copies that keep the seams of the UV map and enough loops at the joints. drop = panel names that are left out (for example 'hem' for the far one: [(), (), ('hem',)])"""
    R = people.get(G.who).rig; T = _tris(G); U = np.round(G.uv.reshape(-1, 2), 6); vi = G.q.ravel(); k = np.stack([vi, np.round(U[:, 0] * 1e6), np.round(U[:, 1] * 1e6)], 1).astype(np.int64); u, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); pg = vi[first]; uv = U[first]; n = corner_normals(G)[first]; gw = np.repeat(_groups(G), 4)[first]; shapes = [G.v] + [skin.lbs(G.v, G.W, people.pose_mats(R, p)) for p in POSES]; out = []; lab = np.r_[G.lab][T[:, 0] // 4]
    lk = np.zeros(len(G.v)); hq = G.q[G.lab == 'hem']      # openings keep all their points in the near level (cuffs, collar, boot tops)
    z = np.zeros(len(G.v), bool)
    for n_, l_ in G.loops.items():
        if len(l_) and np.isscalar(l_[0]):
            if n_.startswith(('cuff_', 'top_', 'neck')): lk[l_] = 1
            if n_ != 'neck': z[l_] = True
    for _ in range(3): f_ = z[hq].any(1); z[hq[f_]] = True
    turned = np.zeros(len(G.q), bool); turned[np.where(G.lab == 'hem')[0]] = z[hq].any(1)      # turned-in edges: every level gets its own clean rim and lining (dress.inner)
    for j, t in enumerate(targets):
        d = drop[j] if j < len(drop) else (); tr = inv[T[~(np.isin(lab, d) | turned[T[:, 0] // 4])]]; r = importance(G) if rw is None else np.asarray(rw, float); x, e = people._simplify(tr, pg, len(G.v), shapes, r, lk if j == 0 else np.zeros(len(G.v)), t, wb=wb, ws=ws, shape=shape); w, i2 = np.unique(x, return_inverse=True); m = dict(v=G.v[pg[w]], tri=i2.reshape(-1, 3).astype(np.int32), uv=uv[w], W=G.W[pg[w]], n=n[w], src=pg[w])
        if j: _, si = np.unique(pg.astype(np.int64) * 8 + gw, return_inverse=True); f = np.zeros((si.max() + 1, 3)); xn = np.cross(G.v[pg[x[:, 1]]] - G.v[pg[x[:, 0]]], G.v[pg[x[:, 2]]] - G.v[pg[x[:, 0]]]); [np.add.at(f, si[x[:, c_]], xn) for c_ in range(3)]; k_ = min(.35 * j, .7); m['n'] = unit(m['n'] * (1 - k_) + unit(f)[si[w]] * k_)
        out.append(m)
    return out
def ribbon_points(G): return np.unique(G.q[np.char.startswith(np.asarray(G.lab).astype(str), 'ribbon')])
def flat_bands(G, L, at, size=1024, px=14):
    """ribbons of the three levels L: front, back and edges get their own corners and flat normals, and all of them the even colour of the patch round the uv `at` (finish_files makes it)"""
    rb = ribbon_points(G)
    for m in L if len(rb) else ():
        k = np.isin(m['src'], rb)[m['tri']].all(1); q = m['tri'][k]
        if not len(q): continue
        g = np.cross(m['v'][q[:, 1]] - m['v'][q[:, 0]], m['v'][q[:, 2]] - m['v'][q[:, 0]]); u = unit(g); c = np.where(u[:, 2] > .4, 0, np.where(u[:, 2] < -.4, 1, np.where(u[:, 0] + u[:, 1] > 0, 2, 3))); key = q * 4 + c[:, None]; w, inv = np.unique(key, return_inverse=True); inv = inv.reshape(-1, 3); o = w // 4; n = np.zeros((len(w), 3)); [np.add.at(n, inv[:, i], g) for i in range(3)]
        p = m['v'][o]; uv = np.stack([(p[:, 0] - p[:, 0].mean()) / .10, (p[:, 1] - p[:, 1].mean()) / .30], 1); uv = np.asarray(at) + np.clip(uv, -1, 1) * px * .4 / size; T = np.concatenate([m['tri'][~k], len(m['v']) + inv]); N = dict(v=np.concatenate([m['v'], p]), n=np.concatenate([m['n'], unit(n)]), uv=np.concatenate([m['uv'], uv]), W=np.concatenate([m['W'], m['W'][o]]), src=np.concatenate([m['src'], m['src'][o]])); w2, i2 = np.unique(T, return_inverse=True)
        for x, a in N.items(): m[x] = a[w2]
        m['tri'] = i2.reshape(-1, 3).astype(np.int32)
# ------------------------------------------------------------------ maps
def dirs(n=96, down=.35):
    i = np.arange(n) + .5; y = 1 - 2 * i / n; a = np.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - y * y); return np.stack([np.cos(a) * r, y, np.sin(a) * r, np.where(y > 0, 1., down) * (.75 + .25 * y)], 1).astype(F)
def occlusion(v, n, meshes, nd=96, res=700, bias=.006, maxd=.6):
    """share of the sky seen by the points v (normals n) between the meshes [(v, tri)]"""
    tv, tt, o = [], [], 0
    for a, t in meshes: tv.append(a); tt.append(t + o); o += len(a)
    tv = np.ascontiguousarray(np.concatenate(tv), F); tt = np.ascontiguousarray(np.concatenate(tt), np.int32); v = np.ascontiguousarray(v + n * .002, F); n = np.ascontiguousarray(n, F); d = np.ascontiguousarray(dirs(nd), F); out = np.zeros(len(v), F); _L.ao(len(v), _f(v), _f(n), len(tt), _i(tt), _f(tv), nd, _f(d), res, _c(bias), _c(maxd), _f(out)); return out
def maps(G, H, size=1024, near=None, canvas=None, around=(), strength=1., ao=1.):
    """G light garment, H fine garment with the folds (same UV map), near = the LOD the normal map is made for, around = other garments (they throw occlusion). Tangent-space normal map, occlusion and a dirt mask"""
    T = _tris(H); vi = H.q.ravel()[T]; uv = H.uv.reshape(-1, 2)[T]; nh = H.normals(); A = cloth.lap(H.q, len(H.v)); cav = ((A @ H.v - H.v) * nh).sum(1)
    for _ in range(2): cav = .5 * cav + .5 * (A @ cav)
    b = people.get(G.who); bt = tri_of(mh.faces('body')); occ = occlusion(H.v, nh, [(H.v, tri_of(H.q)), (b.v, bt)] + [(o.v, tri_of(o.q)) for o in around])
    for _ in range(2): occ = np.maximum(occ, .94 * (A @ occ))      # single points that touch another layer would give dark dots
    rb = np.unique(H.q[np.char.startswith(np.asarray(H.lab).astype(str), 'ribbon')])      # flat bands lie so close to the cloth that their occlusion flickers: an even light shade
    if len(rb): occ[rb] = .62; cav[rb] = 0
    at = np.concatenate([corner_normals(H)[T], np.c_[occ, cav * 1000][vi]], 2); X, c = fill(size, uv, at)
    m = near or dict(v=G.v, tri=tri_of(G.q), uv=None)
    if near is None: TG = _tris(G); tv, tu, tn = G.v[G.q.ravel()[TG]], G.uv.reshape(-1, 2)[TG], corner_normals(G)[TG]
    else: tv, tu, tn = near['v'][near['tri']], near['uv'][near['tri']], near['n'][near['tri']]
    e1, e2 = tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0]; d1, d2 = tu[:, 1] - tu[:, 0], tu[:, 2] - tu[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); Tg = unit((e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det[:, None]); hand = np.sign(det); Y, c2 = fill(size, tu, np.concatenate([tn, np.repeat(Tg[:, None], 3, 1), np.repeat(hand[:, None, None], 3, 1)], 2)); N = unit(Y[..., :3]); t = Y[..., 3:6]; t = unit(t - N * (t * N).sum(-1, keepdims=True)); B = np.cross(N, t) * np.sign(Y[..., 6:7]); h = unit(X[..., :3]); ok = (c > 0) & (c2 > 0); n = np.stack([(h * t).sum(-1), (h * B).sum(-1), np.maximum((h * N).sum(-1), .15)], -1); n[~ok] = (0, 0, 1); n = unit(n * [strength, strength, 1.]); o = np.clip(X[..., 3], 0, 1); cv = np.clip(X[..., 4], -3, 3)
    a = np.clip(1 - ao * (1 - np.clip((o - .12) / .62, 0, 1) ** .8) * .75, 0, 1); a = a * np.clip(1 - .16 * np.clip(cv, 0, 3), .4, 1); dirt = np.clip(.45 + .22 * -cv, 0, 1) * np.clip(1.2 - a, 0, 1)
    if canvas is not None:
        g = canvas.normal(); n = unit(np.stack([n[..., 0] + g[..., 0], n[..., 1] + g[..., 1], n[..., 2] * g[..., 2]], -1)); a = a * canvas.shade
    edge = np.clip(-cv * .30, 0, 1); a[c == 0] = 1; return dict(normal=np.round((n * .5 + .5) * 255).astype(np.uint8), ao=np.round(a * 255).astype(np.uint8), edge=np.round(edge * 255).astype(np.uint8), cover=c > 0, canvas=canvas)
def dark_spot(m, px=20):
    """finds a free place in the texture for a dark patch (openings) -> uv of the dark half (depth of an opening) and of the shaded half (inside of the cloth); save() paints them"""
    from scipy.ndimage import minimum_filter
    S = len(m['ao']); f = minimum_filter((~m['cover']).astype(np.uint8), px + 8, mode='constant', cval=0); ys, xs = np.where(f > 0); d = np.abs(xs - S / 2) + np.abs(ys - S / 2); i = int(np.argmin(d)); m['dark'] = (int(ys[i]) - px // 2, int(xs[i]) - px // 2, px); y = 1 - ys[i] / S; return np.array([(xs[i] + px * .28) / S, y]), np.array([(xs[i] - px * .28) / S, y])
def save(m, path, size=None, webp=True, base=None, **kw):
    """writes <path>_n (normal), _ao and, with base = cloth colour, _c (albedo). kw -> colour()"""
    o = {}; I = dict(n=m['normal'], ao=m['ao'])
    if base is not None: I['c'] = colour(m, base, **kw)
    if 'dark' in m:
        y, x, p = m['dark']; I['ao'] = I['ao'].copy(); I['ao'][y:y + p, x:x + p] = 200; I['ao'][y:y + p, x + p // 2:x + p] = 90
        if 'c' in I: lu = float(np.mean(base)); I['c'][y:y + p, x:x + p] = np.asarray(base, float) * .62 * 255; I['c'][y:y + p, x + p // 2:x + p] = np.asarray(base, float) * (.20 + .22 * lu) * 255
    for k, a in I.items(): im = Image.fromarray(a); im = im if size is None else im.resize((size, size), Image.LANCZOS); f = path + '_' + k + ('.webp' if webp else '.png'); im.save(f, **(dict(quality=92 if k == 'n' else 86, method=5) if webp else {})); o[k] = f
    return o
def _resample(P, closed=False, step=.0022):
    if closed: P = np.r_[P, P[:1]]
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(3, int(l[-1] / step)); t = np.linspace(0, l[-1], n); return np.stack([np.interp(t, l, P[:, k]) for k in range(3)], 1)
def seam_curves(G, it=30):
    """the visible seams of a garment, smoothed (the quads run in steps): [(panel a, panel b, points, tangents, normals)]"""
    e, o, N = {}, {}, G.normals(); out = []
    for i, f in enumerate(G.q.tolist()):
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]
            if a != b: e.setdefault((min(a, b), max(a, b)), []).append(i)
    for (a, b), x in e.items():
        if len(x) == 2 and G.lab[x[0]] != G.lab[x[1]]: o.setdefault(tuple(sorted((str(G.lab[x[0]]), str(G.lab[x[1]])))), []).append((a, b))
    for (la, lb), E in o.items():
        nb = {}
        for a, b in E: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
        left = set(E); K = lambda a, b: (min(a, b), max(a, b))
        while left:
            s = next((x for x in nb if len(nb[x]) != 2 and any(K(x, y) in left for y in nb[x])), None); closed = s is None; s = next(iter(left))[0] if closed else s; c = [s]
            while True:
                y = next((y for y in nb[c[-1]] if K(c[-1], y) in left), None)
                if y is None: break
                left.discard(K(c[-1], y)); c.append(y)
                if len(nb[y]) != 2: break
            closed = c[0] == c[-1]; c = c[:-1] if closed else c; P, n = G.v[c].copy(), N[c].copy()
            if len(c) < 2: continue
            for _ in range(it if len(c) > 3 else 0):
                if closed: P += .5 * ((np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 2 - P)
                else: P[1:-1] += .5 * ((P[:-2] + P[2:]) / 2 - P[1:-1])
            q = _resample(P, closed); from scipy.spatial import cKDTree; t = unit(np.gradient(q, axis=0)); n = unit(n[cKDTree(P).query(q)[1]]); n = unit(n - t * (n * t).sum(1, keepdims=True)); out.append((la, lb, q, t, n))
    return out
# ------------------------------------------------------------------ colour
def noise(S, cells, seed=0, octaves=3):
    """soft noise -1..1"""
    o = np.zeros((S, S)); r = np.random.default_rng(seed); a = 1.; k = 0.
    for _ in range(octaves): n = max(2, int(cells)); g = r.uniform(-1, 1, (n + 3, n + 3)).astype(F); o += a * np.asarray(Image.fromarray(g).resize((S, S), Image.BICUBIC)); k += a; a *= .5; cells *= 2.3
    return np.clip(o / k * 1.7, -1, 1)
def colour(m, base, seed=1, ao=.65, wear=.5, mud=.5, mudcol=(.40, .33, .25), vary=.05, weave=.028, sun=.06, trim=None, zone=None):
    """ready albedo (sRGB uint8) for a garment: cloth colour (sRGB 0..1), ao = how much of the occlusion is painted in, wear = pale edges, mud = dirt at knees, elbows, hem and boots, trim = {panel: colour}, zone = colour of the area canvas.zone (a mask set by the drawing function)"""
    c = m['canvas']; S = len(m['ao']); g = c.c > 0; b = np.tile(np.asarray(base, float), (S, S, 1)); P = c.P; y = P[..., 1] / c.G.k; n1, n2 = noise(S, 9, seed), noise(S, 60, seed + 1); r = np.random.default_rng(seed)
    for k, v in (trim or {}).items(): b[c.on(k)] = v
    if zone is not None: b[c.zone] = zone
    for mk, col in c.paints: k_ = np.clip(mk, 0, 1)[..., None]; b = b * (1 - k_) + np.asarray(col, float) * k_
    b = b * (1 + vary * n1 + vary * .6 * n2)[..., None]; w = r.normal(0, 1, (S, S)); w = (w + np.roll(w, 1, 0) + np.roll(w, 1, 1)) / 1.7; b *= (1 + weave * w)[..., None]
    e = m['edge'] / 255. * wear; b = b * (1 - .35 * e[..., None]) + (b * .55 + .45 * np.array([.80, .78, .70])) * .35 * e[..., None]; b *= (1 + sun * np.clip((y - .9) / .6, -1, 1))[..., None]
    if mud:
        k = c.G.kind; d = np.clip((.40 - y) / .30, 0, 1) ** 1.3 if k == 'trousers' else np.clip((.10 - y) / .085, 0, 1) * .9 + .18
        if k == 'trousers': d = np.maximum(d, .75 * np.exp(-((y - .50) / .085) ** 2) * (P[..., 2] > .02))
        if k == 'jacket': pr = c.G.par; q = c.G.q[np.clip(c.f, 0, len(c.G.q) - 1)][..., 0]; l, s_ = pr[q, 0], pr[q, 1]; d = np.where((l == 1) | (l == 2), .8 * np.exp(-((s_ - 1.) / .17) ** 2) + .8 * np.clip((s_ - 1.72) / .25, 0, 1), .5 * np.clip((.84 - y) / .10, 0, 1))
        d = np.clip(d * (.85 + .35 * n1 + .25 * n2), 0, 1) * mud; b = b * (1 - d[..., None] * .7) + np.array(mudcol) * d[..., None] * .7
    a = m['ao'] / 255.; b *= (1 - ao * (1 - a))[..., None]; b[~g] = np.asarray(base, float); return np.round(np.clip(b, 0, 1) * 255).astype(np.uint8)
# ------------------------------------------------------------------ finishing: crisp folds, the gathers of a belt
def _blur(a, w, s):
    from scipy.ndimage import gaussian_filter as g
    return g(a * w[..., None], (s, s, 0)) / np.maximum(g(w, s), 1e-3)[..., None]
def gathers(P, cover, y0=1.012, k=1., half=.026, n=26, amp=1., seed=3):
    """height map (metres) of the small folds that a belt pulls into a jacket: they start at its two edges and run out below and above. P = position of every texel, y0 = height of the belt (person of 1.68 m), k = scale of the person"""
    r = np.random.default_rng(seed); ok = cover & (np.hypot(P[..., 0], P[..., 2]) < .25 * k) & (np.abs(P[..., 1] / k - y0) < .19); x, y, z = (P[ok] / k).T; U = 2 * np.pi * .150; s = np.arctan2(x, z) * .150; h = np.zeros(len(y))
    for side, m, l0, l1, a0, a1 in ((-1, n, .05, .14, .0022, .0044), (1, int(n * .8), .03, .08, .0016, .0032)):
        e = (y - y0) * side - half
        for i in range(m):
            c = (i + r.uniform(-.35, .35)) / m * U - U / 2; L, sl, A = r.uniform(l0, l1), r.uniform(-.28, .28), r.uniform(a0, a1) * amp; p = np.maximum(e, 0); d = (s - c - sl * p + U / 2) % U - U / 2; h += A * np.exp(-(d / (.0045 + .075 * p)) ** 2) * (1 - np.clip(e / L, 0, 1)) ** 1.4 * (e > -half)
    o = np.zeros(cover.shape); o[ok] = h; return o
def finish(n, c, cover, k=1.5, km=.3, kc=.09, P=None, belt=None, even=0., flat=1., calm=None):
    """n normal map (-1..1), c colour (0..255), cover = texels that belong to the cloth -> (n, c). The simulated cloth is soft like knitwear: this gives its folds clear ridges and valleys, the ridges a little paler and the valleys darker, so that they can be read from afar.
    k = strength of the creases (2-8 mm), km = of the broad folds (1-3 cm; too much looks like silk or camouflage), kc = paler ridges and darker valleys
    belt = dict(y0, k, amp): draws the gathers of a belt (needs P, the position of every texel); even = 0..1 takes patches of dirt, fading and painted shadow out of the colour (they look like camouflage from afar); flat < 1 = lower relief (quilting)
    calm = where that happens (0..1 per texel), and where the ridges and valleys are hardly coloured; None = everywhere, if even is given"""
    from scipy.ndimage import binary_erosion
    w = cover.astype(np.float32)
    q_ = (np.zeros_like(w) if calm is None and not even else np.ones_like(w) if calm is None else np.asarray(calm, np.float32))[..., None]
    if even:
        from scipy.ndimage import distance_transform_edt
        l = _blur(c, w, 9. * len(c) / 1024); y = l.mean(-1); m = cover & (y >= np.median(y[cover])); c = np.where(cover[..., None], c * np.power(c[m].mean(0) / np.maximum(l, 8.), even * q_), c); e, (iy, ix) = distance_transform_edt(~cover, return_indices=True); c = np.where((e < 8)[..., None], c[iy, ix], c)      # the brighter half is the colour of the cloth; the rim round the pieces goes on in the same colour
    p = n[..., :2] / np.maximum(n[..., 2:3], .25) * flat; a, b, d = _blur(p, w, 1.5), _blur(p, w, 6.), _blur(p, w, 20.); q = p + k * (a - b) + km * (b - d); fine = a - .8 * b - .2 * d
    if belt is not None:
        h = gathers(P, cover, **belt); g = binary_erosion(cover, iterations=2)[..., None]; dx, dy = (np.maximum(np.linalg.norm(np.gradient(P, axis=i), axis=-1), 3e-4) for i in (1, 0)); q = q + np.clip(np.stack([-np.gradient(h, axis=1) / dx, np.gradient(h, axis=0) / dy], -1), -1.2, 1.2) * g
        e = np.abs(P[..., 1] / belt['k'] - belt['y0']) - .026; c = c * (1 - (.20 * np.exp(-(e / .009) ** 2) * (e > 0) + .20 * (e <= 0)) * (np.hypot(P[..., 0], P[..., 2]) < .25 * belt['k']) * w)[..., None]      # the shadow at the belt
    r = np.linalg.norm(q, axis=-1, keepdims=True); q = q * np.where(r > 1.2, 1.2 + (r - 1.2) * .3, r) / np.maximum(r, 1e-6) * w[..., None]; s = _blur(fine, w, 1.5); u = np.gradient(s[..., 0], axis=1) - np.gradient(s[..., 1], axis=0); u = np.tanh(u / (2.2 * max(u[cover].std(), 1e-6))) * w
    return unit(np.concatenate([q, np.ones_like(q[..., :1])], -1)), np.clip(c * (1 + kc * (1 - .7 * q_) * 1.3 * u[..., None]), 0, 255)
def finish_files(path, tri, uv, v, plain=None, avoid=(), px=14, hole=None, arms=None, **kw):
    """finish() for the stored pictures <path>_n.webp and <path>_c.webp of a garment with the mesh (tri, uv, v). plain = colour (0..1) of an even patch for ribbons, painted into a free place away from the uv points `avoid` -> its uv; hole = colour of the dark spot avoid[0], the inside of sleeves and hems (dark cloth, not black: otherwise a fold that shows it looks like a hole); arms = the colour is calmed only this far from the middle of the body (metres), on the sleeves"""
    f = {x: f'{path}_{x}.webp' for x in 'nc'}; n = np.asarray(Image.open(f['n']).convert('RGB')).astype(np.float32) / 127.5 - 1; c = np.asarray(Image.open(f['c']).convert('RGB')).astype(np.float32); S = len(n); P, cv = fill(S, uv[tri], v[tri], pad=4)
    if len(c) != S: raise SystemExit(f'{path}: colour and normal map differ in size')
    n, c = finish(n, c, cv >= 1, P=P, calm=None if arms is None else _ss((np.abs(P[..., 0]) - arms) / .05), **kw); at = None
    if hole is not None: x, y = int(avoid[0][0] * S), int((1 - avoid[0][1]) * S)
    if hole is not None and not (cv[max(0, y - 9):y + 9, max(0, x - 4):x + 5] == 2).any(): c[y - 9:y + 9, x - 4:x + 5] = np.asarray(hole, float) * 255; o = np.asarray(Image.open(path + '_ao.webp').convert('L')).copy(); s = len(o) / S; o[int((y - 9) * s):int((y + 9) * s), int((x - 4) * s):int((x + 5) * s)] = 160; Image.fromarray(o).save(path + '_ao.webp', quality=88, method=5)
    if plain is not None:
        from scipy.ndimage import minimum_filter
        z = minimum_filter((cv == 0).astype(np.uint8), px + 8, mode='constant', cval=0)
        for a in avoid: x, y = a[0] * S, (1 - a[1]) * S; z[max(0, int(y) - 34):int(y) + 34, max(0, int(x) - 34):int(x) + 34] = 0
        ys, xs = np.where(z > 0); i = int(np.argmin(np.abs(xs - S / 2) + np.abs(ys - S / 2))); y, x = int(ys[i]) - px // 2, int(xs[i]) - px // 2; at = ((x + px / 2) / S, 1 - (y + px / 2) / S); g = np.random.default_rng(1).normal(0, .012, (px, px, 1)); c[y:y + px, x:x + px] = np.clip(np.asarray(plain, float) * (1 + g), 0, 1) * 255; n[y:y + px, x:x + px] = 0, 0, 1
        o = np.asarray(Image.open(path + '_ao.webp').convert('L')).copy(); s = len(o) / S; o[int(y * s):int((y + px) * s), int(x * s):int((x + px) * s)] = 235; Image.fromarray(o).save(path + '_ao.webp', quality=88, method=5)
    Image.fromarray(np.round((n * .5 + .5) * 255).astype(np.uint8)).save(f['n'], quality=92, method=5); Image.fromarray(np.round(c).astype(np.uint8)).save(f['c'], quality=88, method=5); return at
# ------------------------------------------------------------------ tailoring details drawn into the texture (metres on the cloth)
def _ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
class Canvas:
    """height map (metres) and shading in the UV space of a garment. Points are given on the body: (x, y) or (x, y, z); x + = the person's left; the front is used unless back=True"""
    def __init__(s, G, size=1024):
        s.G, s.S = G, size; s.h = np.zeros((size, size), F); s.shade = np.ones((size, size), F); s.mask = np.zeros((size, size), F); s.paints = []; s.k = G.uvscale * size      # texels per metre
        P, c = fill(size, G.uv.reshape(-1, 2)[_tris(G)], np.concatenate([G.v[G.q.ravel()[_tris(G)]], np.repeat(np.arange(len(G.q))[_tris(G)[:, 0] // 4][:, None, None], 3, 1)], 2), pad=3); s.P = P[..., :3]; s.f = np.round(P[..., 3]).astype(int); s.c = c; s.names, li = np.unique(G.lab, return_inverse=True); s.names = [str(x) for x in s.names]; s.li = np.where(c > 0, li.ravel()[np.clip(s.f, 0, len(G.lab) - 1)], -1).astype(np.int16); g = np.arange(size) + .5; s.X, s.Y = np.meshgrid(g, size - g)      # texel coordinates, Y up
    def on(s, *prefix, exact=False):
        """mask of the panels whose name starts with one of the prefixes"""
        t = np.array([(n in prefix) if exact else n.startswith(tuple(prefix)) for n in s.names] + [False]); return t[s.li]
    def at(s, p, panel=None, back=False):
        """texel (x, y up) of a point of the body"""
        m = s.c >= 2
        m &= s.on(panel, exact=True) if panel else s.on('back' if back else 'front'); ys, xs = np.where(m); d = np.linalg.norm(s.P[ys, xs, :len(p)] - np.asarray(p, float), axis=-1); i = int(np.argmin(d)); return np.array([s.X[ys[i], xs[i]], s.Y[ys[i], xs[i]]])
    def _same(s, c, only=None):
        """mask of the island that contains texel c"""
        i = (int(np.clip(s.S - c[1], 0, s.S - 1)), int(np.clip(c[0], 0, s.S - 1))); return s.li == s.li[i]
    def paint(s, mask, col):
        """another cloth colour (sRGB 0..1) where mask = 1 (soft edges allowed)"""
        s.paints.append((np.asarray(mask, F) * (s.c > 0), col))
    def add(s, h, m=None): s.h += (h if m is None else h * m).astype(F)
    def _box(s, c, w, h, r=.008, turn=0.):
        """signed distance (metres, inside negative) to a rounded rectangle round texel c"""
        a = np.radians(turn); x, y = (s.X - c[0]) / s.k, (s.Y - c[1]) / s.k; x, y = x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a); qx_, qy_ = np.abs(x) - w / 2 + r, np.abs(y) - h / 2 + r; return np.hypot(np.maximum(qx_, 0), np.maximum(qy_, 0)) + np.minimum(np.maximum(qx_, qy_), 0) - r, x, y
    def _stitch(s, d, off=.0035, pitch=.0045, x=None):
        """seam line at the distance off inside an edge"""
        g = np.exp(-((d + off) / .0011) ** 2); s.h -= (.0007 * g).astype(F); s.shade *= (1 - .10 * g).astype(F)
    def patch(s, c, w, h, up=.0022, r=.006, turn=0., stitch=True, soft=.0022):
        d, x, y = s._box(c, w, h, r, turn); m = s._same(c); s.add(up * _ss(-d / soft + .5), m); s.shade *= np.where(m, 1 - .34 * np.exp(-(np.maximum(d, 0) / .0032) ** 2) * (d > -.0006), 1).astype(F)
        if stitch: s._stitch(np.where(m, d, 9.))
        s.mask = np.maximum(s.mask, ((d < 0) & m).astype(F)); return d, x, y
    def button(s, c, r=.0075, up=.0022, col=None):
        if col is not None: s.paint(_ss((r - np.hypot(s.X - c[0], s.Y - c[1]) / s.k) / .0012 + .5), col)
        d = np.hypot(s.X - c[0], s.Y - c[1]) / s.k; s.add(up * _ss((r - d) / .0016) - up * .45 * np.exp(-(d / (r * .55)) ** 2)); s.shade *= (1 - .38 * np.exp(-(np.maximum(d - r, 0) / .002) ** 2) * (d > r * .92)).astype(F); s.mask = np.where(d < r, 2., s.mask).astype(F)
    def pocket(s, p, w=.13, h=.15, flap=.055, turn=0., point=.0, bellows=False, button=True, pleat=False, back=False, panel=None):
        """patch pocket: p = middle of the opening (top edge); w, h in metres; flap = height of the flap (0 = none), point = extra length of the flap in the middle"""
        c = s.at(p, panel, back); a = np.radians(turn); dn = np.array([np.sin(a), -np.cos(a)]); s.patch(c + dn * h / 2 * s.k, w, h, .0032 if bellows else .0020, turn=turn)
        if pleat: d, x, y = s._box(c + dn * h / 2 * s.k, w, h, .006, turn); m = s._same(c) & (d < -.004); g = np.exp(-((np.abs(x) - .012) / .0016) ** 2); s.h -= (.0012 * g * m).astype(F); s.shade *= (1 - .18 * g * m).astype(F)
        if flap:
            m = s._same(c); cc = c + dn * (flap / 2 - .004) * s.k; d, x, y = s._box(cc, w + .006, flap, .004, turn)
            if point: d = np.maximum(d - 9 * (y < 0), (-(y + flap / 2) - point * (1 - np.abs(x) / (w / 2)))) if 0 else np.where(y < 0, np.maximum(np.abs(x) - w / 2 - .003, -(y + flap / 2 - point * 0) - point * (1 - np.minimum(np.abs(x) / (w / 2), 1))), d)
            s.add(.0024 * _ss(-d / .002 + .5), m); s.shade *= np.where(m, 1 - .42 * np.exp(-(np.maximum(d, 0) / .0042) ** 2) * (d > -.0006), 1).astype(F); s._stitch(np.where(m, d, 9.))
            if button: s.button(cc + dn * (flap / 2 - .014) * s.k)
        return c
    def placket(s, side='l', width=.034, buttons=(1.36, 1.28, 1.20, 1.12, 1.045, .97), top=None, hidden=False, col=None):
        """button strip down the front: the edge of the left panel lies over the right one"""
        G = s.G; m = s.on(f'front_{side}', exact=True); k = G.k
        d = np.abs(s.P[..., 0]); near = m & (d < width * 1.6)
        if not near.any(): return
        x0 = {}      # distance from the panel edge, row by row
        ys, xs = np.where(m & (s.c >= 2)); r = np.full(s.S, np.nan); f = np.nanmin if side == 'l' else np.nanmax; e = {}
        for y in np.unique(ys): q = xs[ys == y]; w = s.P[y, q, 0]; i = np.argmin(np.abs(w)); r[y] = q[i] if abs(w[i]) < .02 else np.nan
        ok = np.isfinite(r); r = np.interp(np.arange(s.S), np.where(ok)[0], r[ok]); t = np.abs(np.arange(s.S)[None, :] - r[:, None]) / s.k; w = _ss((width - t) / .002); s.add(.0020 * w, m); s._stitch(np.where(m, t - width, 9.), .004); s.shade *= np.where(m, 1 - .30 * np.exp(-(np.maximum(t - width, 0) / .003) ** 2) * (t > width * .97), 1).astype(F); o = None
        if not hidden:
            for y in buttons:
                c = s.at(((.016 if side == 'l' else -.016) * k, y * k), f'front_{side}')
                if abs(s.P[int(np.clip(s.S - c[1], 0, s.S - 1)), int(np.clip(c[0], 0, s.S - 1)), 1] - y * k) < .02: s.button(c)
    def seams(s, off=.0055, double=.0055, depth=.0011, skip=(('front_l', 'front_r'),), hem=.017, collar=.006):
        """sewing seams as smooth curves on the cloth: a groove, darker line and one or two rows of stitches beside it; one row above every hem, one round the edge of the collar"""
        from scipy.spatial import cKDTree
        g = s.c > 0; X = s.P[g].astype(float); L = s.li[g]; ix = {n: i for i, n in enumerate(s.names)}; h = np.zeros(len(X)); sh = np.ones(len(X)); st = lambda d: np.exp(-(d / .0011) ** 2)
        for a, b, P, T, N in seam_curves(s.G):
            if (a, b) in skip or (b, a) in skip: continue
            hm = 'hem' in (a, b); d, i = cKDTree(P).query(X, distance_upper_bound=.034); ok = np.isfinite(d) & ((L == ix[a]) | (L == ix[b])); i = np.where(ok, i, 0); dl = X - P[i]; ok &= np.abs((dl * N[i]).sum(1)) < .0065; dl -= N[i] * (dl * N[i]).sum(1, keepdims=True); along = np.abs((dl * T[i]).sum(1)); dl -= T[i] * (dl * T[i]).sum(1, keepdims=True); u = (dl * np.cross(N[i], T[i])).sum(1); ok &= along < .004
            if hm: r = st(np.abs(u) - hem) * ok * (L != ix.get('hem', -9)); h -= .0008 * r; sh *= 1 - .14 * r; e = np.exp(-(u / .003) ** 2) * ok; sh *= 1 - .10 * e; continue
            c = 'collar' in (a, b); sg = 1 if a < b else -1; g_ = np.exp(-(u / .0017) ** 2) * ok; h -= depth * g_; sh *= 1 - .34 * g_; h += .0007 * _ss((u * sg + .001) / .002) * _ss((off + double + .003 - u * sg) / .003) * ok
            if c: continue
            for o in (off, off + double) if double else (off,): r = st(u * sg - o) * ok; h -= .0007 * r; sh *= 1 - .12 * r
        co = s.G.loops.get('collar')
        if collar and co:
            from scipy.ndimage import distance_transform_edt; d = (distance_transform_edt(s.on('collar') & g)[g] - .5) / s.k; r = np.exp(-((d - collar) / .0011) ** 2) * (L == ix['collar']); h -= .0007 * r; sh *= 1 - .14 * r      # one row of stitches parallel to the edge
        H = np.zeros_like(s.h); H[g] = h; s.h += H; S = np.ones_like(s.shade); S[g] = sh; s.shade *= S
    def quilt(s, dist=.045, puff=.006, panels=None, across=0., lab_skip=('hem', 'collar', 'sole')):
        """padded cloth: stitched lines along the limb, dist metres apart, puffed up between them"""
        for li, l in enumerate(s.names):
            if l in lab_skip or (panels and not str(l).startswith(tuple(panels))): continue
            m = s.li == li; ys, xs = np.where(m & (s.c >= 2)); mid = np.array([np.median(xs[ys == y]) if (ys == y).any() else np.nan for y in range(s.S)]); ok = np.isfinite(mid); c = np.nanmean(mid); u = (s.X - c) / s.k; w = np.abs(((u / dist) + .5) % 1 - .5) * 2; r = np.random.default_rng(len(l)); wob = .0; z = np.sqrt(np.clip(1 - (1 - w) ** 2.6, 0, 1)); yv = s.Y / s.k; pk = .72 + .28 * np.sin(yv / .021 + 3 * np.sin(yv / .049) + np.floor(u / dist + .5) * 2.4); s.add(puff * z * (.80 + .20 * pk), m); s.shade *= np.where(m, 1 - .30 * np.exp(-(w * dist / .0040) ** 2), 1).astype(F)
    def under(s, y0, soft=.035, k=.45):
        """shadow below the edge (height y0) of the garment worn above"""
        y = s.P[..., 1] / s.G.k; x = np.clip((y - y0 + soft) / soft, 0, 1); s.shade *= np.where(s.c > 0, 1 - k * x * x, 1).astype(F)
    def weave(s, amount=.00012, seed=1): s.h += (np.random.default_rng(seed).normal(0, 1, s.h.shape) * amount).astype(F)
    def normal(s):
        from scipy.ndimage import gaussian_filter
        h = gaussian_filter(s.h, .7); gy, gx = np.gradient(h * s.k); gx[s.c == 0] = 0; gy[s.c == 0] = 0; n = np.stack([-gx, gy, np.ones_like(gx)], -1); return unit(np.clip(n, -3, 3))
