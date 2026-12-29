"""Clothes of the portraits: cut and draped with tools/human/cloth.py on the person's own body, creased, tailoring drawn with bake.Canvas, collars laid by hand; rendered on the fine mesh."""
from gear import *
import bake, hashlib, inspect
from PIL import Image
CA = GAMES + '/art/soldiers3d/cache/'; HMAX = .010; os.makedirs(CA, exist_ok=True)      # height picture: 0..1 = -HMAX/2 .. +HMAX/2 metres
_src = inspect.getsource(cloth.jacket); assert '/ .75) ** 2' in _src; exec(_src.replace('def jacket(', 'def jacket_v(').replace('/ .75) ** 2', '/ .40) ** 2'), cloth.__dict__)      # the neck opening is a V, not a round hole
def _field(c, y=1.290, pk=(.098, .135, .155, .060), buttons=(), width=.045, bellows=True):
    c.seams(collar=0); c.placket(buttons=buttons, width=width); [c.pocket((pk[0] * k, y), pk[1], pk[2], flap=pk[3], bellows=bellows) for k in (1, -1)]
def _j(loose, vneck, **k): return lambda w, o: cloth.jacket_v(w, over=o, **{**dict(loose=loose, length=.05, collar='none', cuff='band', belt=True, waist=.55, blouse=1.35, flare=.10, vneck=vneck), **k})
CUT = {      # name: (sewing pattern, tailoring, drape, colour sRGB 0..1, colour options, crease height)
 'm43': (_j(.019, .098), _field, dict(bend=4., slack=(.06, .15)), (.350, .345, .238), dict(wear=.75, mud=.25, vary=.09), 1.),
 'hbt': (_j(.017, .092, waist=.5, blouse=1.4), lambda c: _field(c, 1.290, (.090, .125, .150, .052), (1.29, 1.205, 1.12), .034, False), dict(bend=3., slack=(.06, .16)), (.360, .392, .300), dict(wear=.8, mud=.2, vary=.10), .85),
 'field': (_j(.016, .090, waist=.4, blouse=1.6), lambda c: _field(c, 1.290, (.088, .125, .145, .052), (1.30, 1.21, 1.12), .036, False), dict(bend=3., slack=(.06, .16)), (.400, .390, .272), dict(wear=.75, mud=.2, vary=.09), .9),
 'shirt': (_j(.0080, .020, length=.0, waist=.4, blouse=1.3), lambda c: _field(c, 1.31, (.085, .115, .135, .045), (1.40, 1.33, 1.25), .032, False), dict(bend=3., slack=(.03, .08)), (.390, .335, .215), dict(wear=.4, mud=.2, vary=.08), .3),
 'tee': (lambda w, o: cloth.jacket(w, over=o, loose=.0045, length=.0, collar='none', cuff='roll', sleeve=1., belt=False, vneck=.018), lambda c: c.seams(collar=0), dict(bend=2., slack=(.02, .04)), (.505, .485, .405), dict(wear=.2, mud=.35, vary=.08), .15),
}
def creases(v, n, W, P, amp=1., seed=3):
    """height field of worn cotton in metres: rays out of the arm pit, hanging folds on the chest, spirals round the sleeve, fine crumple"""
    h = np.zeros(len(v)); arm = np.clip(sum(W[:, i] for i, b in enumerate(NAMES) if 'arm' in b or 'hand' in b), 0, 1); rg = lambda x, p=2.2: (1 - np.abs(x)) ** p
    for sd, sg in (('l', 1), ('r', -1)):
        S, E, H = P[IDX['upperarm_' + sd]], P[IDX['lowerarm_' + sd]], P[IDX['hand_' + sd]]; side = v[:, 0] * sg > 0; front = v[:, 2] > S[2]; A = np.array([S[0] - sg * .010, S[1] - .085]); dx, dy = (v[:, 0] - A[0]) * sg, v[:, 1] - A[1]; r = np.hypot(dx, dy); ph = np.arctan2(dy, dx); k = np.stack([ph * 3.4 + front * 7.3 + 3 * sg, r * 9, 0 * r + seed], 1); ph2 = vnoise(np.stack([ph * 1.2, r * 14, 0 * r + 5 + front], 1), 1, seed) * .35; k[:, 0] += ph2 * 2; w = np.exp(-((r - .075) / .062) ** 2) * side * (1 - arm); h += w * (.0060 * rg(vnoise(k, 1, seed)) + .0028 * rg(vnoise(k * [2.1, 1.6, 1], 1, seed + 4)))
        ax = unit(E - S); s = (v - S) @ ax; q = v - S - s[:, None] * ax; e1 = unit(np.cross(ax, [0, 0, 1.])); e2 = np.cross(ax, e1); an = np.arctan2(q @ e2, q @ e1); m = arm * side; k = np.stack([s * 26 + .55 * np.sin(an + 1) + .8 * vnoise(np.stack([np.cos(an), np.sin(an), s * 6], 1), 1.3, seed + 2), np.cos(an) * 1.1 + 4 * sg, np.sin(an) * 1.1], 1); h += m * (.0050 * rg(vnoise(k, 1, seed + 1)) + .0024 * rg(vnoise(k * [2.2, 1.4, 1.4], 1, seed + 6))) * (.55 + .8 * np.exp(-((s - np.linalg.norm(E - S)) / .07) ** 2) + .5 * np.exp(-(s / .06) ** 2))
    t = 1 - arm; k = np.stack([v[:, 0] * 24 + 1.3 * vnoise(v * [6, 9, 6], 1, seed + 7), v[:, 1] * 4.5, np.sign(v[:, 2]) * 3 + v[:, 2] * 4], 1); h += t * (.0034 * rg(vnoise(k, 1, seed + 8)) * ss(1.42 - v[:, 1], 0, .06) + .0016 * rg(vnoise(k * [2, 2.2, 1.5], 1, seed + 9)))
    c = np.stack([v[:, 0], v[:, 1] * .9, v[:, 2]], 1); w = vnoise(c, 14, seed + 10)[:, None] * .010; h += .0017 * rg(vnoise(c + w, 34, seed + 11), 1.8) + .0009 * rg(vnoise(c + w, 76, seed + 12), 1.6) + .0004 * vnoise(c, 170, seed + 13); return (h - np.median(h)) * amp
def build(who, name, over=(), size=2048):
    """-> dict(v, q, uv, W, c, h, neck, s) in the rest pose; everything is cached in art/soldiers3d/cache"""
    cut, tailor, dr, base, opt, cr = CUT[name]; key = who + '_calm'; code = inspect.getsource(sys.modules[__name__]); code = code[code.index('def _field('):code.index('def cloth_mat(')]; tag = hashlib.md5((code + _src + repr([o.get('tag') for o in over]) + repr(body_tag(who))).encode()).hexdigest()[:10]; f = f'{CA}{who}_{name}_{tag}'
    if not os.path.exists(f + '.npz'):
        [os.remove(CA + x) for x in os.listdir(CA) if x.startswith(f'{who}_{name}_')]; ov = [_light(o) for o in over]; J = cloth.sew(cut(key, ov)); Jl, Jh = cloth.drape(J, over=ov, **dr); c = bake.Canvas(Jl, size); tailor(c); m = bake.maps(Jl, Jh, size, canvas=c); a = bake.colour(m, base, ao=.40, weave=.02, **opt); Image.fromarray(a).save(f + '_c.png'); H = np.clip(c.h / HMAX + .5, 0, 1); Image.fromarray((H * 65535).astype(np.uint16)).save(f + '_h.png')
        q, U = Jh.q, Jh.uv; keep = (Jh.v[q][:, :, 1].min(1) > 1.06) & (np.abs(Jh.v[q][:, :, 0]).max(1) < .47); q, U = q[keep], U[keep]; ids, inv = np.unique(q, return_inverse=True); q = inv.reshape(-1, 4); v, W = Jh.v[ids], Jh.W[ids]; S, q2 = cc(q, len(v)); v, W, U = S @ v, S @ W, ccuv(U); n = qnormals(v, q2); v = v + n * creases(v, n, W, people.get(key).rig.P, cr)[:, None]
        np.savez(f + '.npz', v=v, q=q2, uv=U, W=W, s=J.uvscale, neck=Jl.v[Jl.loops['neck']], neckW=Jl.W[Jl.loops['neck']], lv=Jl.v, lq=Jl.q, lW=Jl.W, llab=np.array(Jl.lab, dtype='<U12'))
    z = np.load(f + '.npz'); g = {k: z[k] for k in z.files}; g.update(c=f + '_c.png', h=f + '_h.png', tag=tag, s=float(z['s'])); g['n'] = qnormals(g['v'], g['q']); return g
def body_tag(who): return people.PEOPLE[who + '_calm']
class _L:      # a finished garment below another one
    def __init__(s, g): s.v, s.q, s.W, s.lab = g['lv'], g['lq'], g['lW'], g['llab']; s.loops = {}
    def normals(s): return qnormals(s.v, s.q)
def _light(g): return _L(g)
_bn = {}
def body_skin(who):
    """rest pose skin of the person: tree, points, normals"""
    if who not in _bn: v = people.get(who + '_calm').v[:13380]; f = mh.faces('body'); f = f[f.max(1) < 13380]; _bn[who] = (cKDTree(v), v, qnormals(v, f))
    return _bn[who]
def cloth_mat(name, g, weave=380., fuzz=.20, dirt=.35, tint=(1, 1, 1), rough=.93):
    m = M(name, rough=rough, spec=.16); u = m.n('UVMap'); u.uv_map = 'UVMap'; uv = u.outputs[0]; s = 1 / g['s']; col = m.img(g['c'], v=uv); col = m.mix(1., col, tint, 'MULTIPLY'); mv = m.scale(uv, s)      # mv = metres on the cloth
    tw = m.wave(weave, .35, v=mv, axis='DIAGONAL'); sl = m.noise(260, 4, .7, v=m.scale(mv, (1., .12, 1.))); s2 = m.noise(260, 4, .7, v=m.scale(mv, (.12, 1., 1.))); thr = m.math('ADD', m.math('MULTIPLY', sl, .5), m.math('MULTIPLY', s2, .5)); col = m.mix(m.ramp(thr, .36, .64), m.mix(1., col, (.88, .88, .88), 'MULTIPLY'), m.mix(1., col, (1.10, 1.10, 1.09), 'MULTIPLY')); big = m.noise(8, 6, .66); col = m.mix(m.ramp(big, .32, .70), m.mix(1., col, (.88, .88, .90), 'MULTIPLY'), m.mix(1., col, (1.12, 1.10, 1.05), 'MULTIPLY')); cv = m.attr('cre'); col = m.mix(m.ramp(cv, .50, 1.), col, m.mix(1., col, (1.26, 1.25, 1.19), 'MULTIPLY')); col = m.mix(m.ramp(cv, .50, .0), col, m.mix(1., col, (.74, .72, .69), 'MULTIPLY')); col = dirt_mix(m, col, dirt * .6, 5.); hh = m.img(g['h'], raw=True, v=uv); n1 = m.bump(hh, HMAX, 1.); n2 = m.bump(m.math('ADD', tw, m.math('MULTIPLY', thr, 1.2)), .0005, .8, n1); m.set(Base_Color=col, Normal=n2, Sheen_Weight=fuzz, Sheen_Roughness=.55); return m
def wear(d, g, name='cloth', solid=.0018, **k):
    v = skin.lbs(g['v'], g['W'], d.M); q = g['q']; e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]); A = sp.csr_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v), len(v))); A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; arm = np.clip(sum(g['W'][:, i] for i, b in enumerate(NAMES) if 'arm' in b or 'hand' in b), 0, 1)[:, None]; w = v
    for _ in range(9): w = A @ w
    v = v + (w - v) * .62 * arm; n = qnormals(v, q); h = ((v - A @ (A @ v)) * n).sum(1) * (1 - .35 * arm[:, 0])      # calmer sleeves: the low light behind makes smoke of small creases
    for _ in range(2): h = h * .5 + (A @ h) * .5
    mesh(name, v, q, cloth_mat(name, g, **k), uv=g['uv'], attrs=dict(cre=np.clip(.5 + h / .0011, 0, 1)), solid=solid, off=-1.); g['pv'] = v; return v
# ---------------------------------------------------------------- collars
def neckline(g):
    """periodic curves of the neck opening: angle (0 = front, + = the person's left) -> place, weights"""
    P, W = g['neck'], g['neckW']; c = P.mean(0) * [0, 1, 1]; a = np.arctan2(P[:, 0], P[:, 2] - c[2]); o = np.argsort(a); a, P, W = a[o], P[o], W[o]; aa = np.r_[a - 2 * np.pi, a, a + 2 * np.pi]; from scipy.interpolate import PchipInterpolator as PI_; f, h = PI_(aa, np.tile(P, (3, 1))), PI_(aa, np.tile(W, (3, 1))); return f, h, c
def collar(d, g, c, stand=.030, fall=.050, point=.074, gap=.40, spread=.030, roll=.0060, lean=.35, seed=1, solid=.0024, dirt=.35, open_=.0, stitch=.0060, amp=1., tint=None, nu=141, over=None):
    """a turned-down collar with two points: band, roll line, fall lying on the jacket g. gap = half opening at the front in radians, open_ = how far the front ends stand off the neck"""
    f, fw, cen = neckline(g); a = np.linspace(gap, 2 * np.pi - gap, nu); B_ = f(np.where(a > np.pi, a - 2 * np.pi, a)); W = np.clip(fw(np.where(a > np.pi, a - 2 * np.pi, a)), 0, None); W /= W.sum(1, keepdims=True); W *= .22; W[:, IDX['spine_03']] += .78; R = d.R.P; U = unit(R[IDX['head']] - R[IDX['neck_01']]); O = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = unit(O - np.outer(O @ U, U)); sg = np.where(a < np.pi, 1., -1.); T = np.stack([np.cos(a), 0 * a, -np.sin(a)], 1) * sg[:, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B_, axis=0), axis=1))]; e = np.minimum(l, l[-1] - l); fr = np.exp(-(e / .050) ** 2); r = np.random.default_rng(seed); asy = 1 + .10 * sg * r.uniform(-1, 1)
    F = (fall + (point - fall) * np.exp(-(e / .036) ** 2)) * asy; H = stand * (1 - .30 * np.exp(-(e / .03) ** 2)); rows = []; ns, nr, nf = 5, 7, 18; off = open_ * np.exp(-(e / .045) ** 2)
    for h in np.linspace(-.006, 1, ns, endpoint=False): rows.append(B_ + U * (H * max(h, -.2))[:, None] + O * (-.0015 + off * max(h, 0))[:, None])
    rho = roll * (1 + .5 * fr); C0 = B_ + U * H[:, None] + O * (rho - .0015 + off)[:, None]; th = np.radians(18 + 26 * (1 - np.exp(-(e / .05) ** 2)) * 0 + 10 * fr)
    for b in np.linspace(0, np.pi * .93, nr): rows.append(C0 + rho[:, None] * (-O * math.cos(b) + U * math.sin(b)))
    D = unit(-U * np.cos(th)[:, None] + O * np.sin(th)[:, None]); st = rows[-1]; kd = cKDTree(g['v'])
    for s in np.linspace(0, 1, nf + 1)[1:]: rows.append(st + D * (F * s)[:, None] + T * (spread * asy * fr * s ** 1.1)[:, None])
    X = np.array(rows); k0 = ns + nr; S = np.linspace(0, 1, nf + 1)[1:]
    def clear(X, soft):
        for j in range(k0 - 2, len(X)):
            s = max((j - k0 + 1) / nf, 0); dd, i = kd.query(X[j], k=24); w = 1 / (dd + .004); w /= w.sum(1, keepdims=True); hgt = ((X[j][:, None] - g['v'][i]) * g['n'][i]).sum(2); hh = (hgt * w).sum(1); N = unit((g['n'][i] * w[..., None]).sum(1)); want = .0030 + .0085 * (1 - s) ** 1.5; lay = ss(s, .10, .85) * soft; tgt = np.maximum(hh * (1 - lay) + want * lay, want); X[j] += N * (tgt - hh)[:, None]
        return X
    for it in range(4):
        X = clear(X, .8)
        for _ in range(5): Y = X.copy(); Y[k0:-1, 1:-1] = (X[k0 - 1:-2, 1:-1] + X[k0 + 1:, 1:-1] + X[k0:-1, :-2] + X[k0:-1, 2:]) / 4; Y[-1, 1:-1] = X[-1, 1:-1] * .5 + (X[-1, :-2] + X[-1, 2:]) * .25; X = X * .45 + Y * .55
    ks, sv, sn = body_skin(d.who)
    for j in range(ns + nr): dd, i = ks.query(X[j]); h = ((X[j] - sv[i]) * sn[i]).sum(1); X[j] += sn[i] * np.maximum(.0035 - h, 0)[:, None]
    if over is not None:
        ko = cKDTree(over[0])
        for _ in range(3):
            for j in range(m_ := len(X)): dd, i = ko.query(X[j], k=8); w = 1 / (dd + .002); w /= w.sum(1, keepdims=True); h = (((X[j][:, None] - over[0][i]) * over[1][i]).sum(2) * w).sum(1); N = unit((over[1][i] * w[..., None]).sum(1)); X[j] += N * (np.maximum(.0045 - h, 0) * (dd[:, 0] < .022))[:, None]
            Y = X.copy(); Y[1:-1, 1:-1] = (X[:-2, 1:-1] + X[2:, 1:-1] + X[1:-1, :-2] + X[1:-1, 2:]) / 4; X = X * .5 + Y * .5
    # creases: across the roll line at the sides of the neck, soft waves in the fall, one lifted point
    m, n = X.shape[:2]; Fc = np.array([(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]); V = X.reshape(-1, 3); N = qnormals(V, Fc); s = np.repeat(np.arange(m), n) / (m - 1); u = np.tile(l, m); k = np.stack([u * 55 + 1.2 * vnoise(np.stack([u * 14, s * 3, 0 * s], 1), 1, seed), s * 2.2, 0 * s + seed], 1); h = (.0013 * (1 - np.abs(vnoise(k, 1, seed))) ** 2 * ss(s, .15, .4) + .0010 * vnoise(np.stack([u * 40, s * 5, 0 * s + 9], 1), 1, seed + 3) + .0004 * vnoise(np.stack([u * 120, s * 14, 0 * s + 5], 1), 1, seed + 4)) * (1 - .7 * ss(s, .8, 1.)); up = np.exp(-((u - (.012 if seed % 2 else l[-1] - .012)) / .030) ** 2) * ss(s, .70, 1.) * .0050; V = V + N * ((h * amp + up) * np.sign((N * np.tile(O, (m, 1))).sum(1)))[:, None]; X = V.reshape(m, n, 3); _, i = kd.query(V); Wv = g['W'][i] * .5; Wv[:, IDX['spine_03']] += .5; Wn = np.tile(W, (m, 1)); w = ss(s, .25, .6)[:, None]; Wv = Wv * w + Wn * (1 - w); nr_ = qnormals(V, Fc); nr_ *= np.sign((nr_ * np.tile(O, (m, 1))).sum(1))[:, None]; g['collar_rest'] = (V, nr_); P = skin.lbs(V, Wv, d.M); mt = tint or cloth_shader('collar', c, dirt, 1.); mesh('collar', P, Fc, mt, solid=solid, off=0., subsurf=1); Y = P.reshape(m, n, 3); g['collar'] = (P, Fc)
    # stitching near the edge
    sm = M('cst', rough=.9, color=tuple(np.array(c) * .45)); NN = qnormals(P, Fc).reshape(m, n, 3); NN *= np.sign((NN * skin.lbs(np.tile(O, (m, 1)), Wv, np.concatenate([d.M[:, :, :3], np.zeros((len(d.M), 3, 1))], 2)).reshape(m, n, 3)).sum(-1, keepdims=True)); G2 = Y + NN * (solid / 2 + .0002); sl = np.zeros(m); jf = lambda jj: k0 - 1 + (1 - stitch / F[jj]) * nf; L = []
    def at(si, ji): i0 = min(int(si), m - 2); t = si - i0; return G2[i0, ji] * (1 - t) + G2[i0 + 1, ji] * t
    e0 = int(np.searchsorted(l, stitch)); e1 = n - 1 - e0; path = [at(x, e0) for x in np.linspace(k0 - 1, jf(e0), 26)] + [at(jf(j), j) for j in range(e0, e1 + 1)] + [at(x, e1) for x in np.linspace(jf(e1), k0 - 1, 26)]; Q = spline(np.array(path), 420); tubes('collarst', [Q[i:i + 2] for i in range(0, len(Q) - 2, 2)], .00036, sm, 1); return Y
def lapels(d, g, c, w=.030, gap=.40, seed=2, dirt=.35, solid=.0022, rho=.0036):
    """the two front edges below the collar: they roll over the edge of the opening and lie flat on the chest"""
    f, fw, cen = neckline(g); kd = cKDTree(g['v']); mt = cloth_shader('lapel', c, dirt); nl = 60; nr, nf = 8, 14
    for sg in (1, -1):
        a = np.linspace(gap * 1.18, .0, nl) * sg; B_ = f(a); t = np.linspace(0, 1, nl); wd = w * (.16 + .84 * (1 - t) ** .75) * (1 + .05 * np.sin(t * 9 + sg)); Tn = unit(np.gradient(B_, axis=0)); dd, i = kd.query(B_ + np.array([sg * .012, -.004, 0]), k=60); N = unit(g['n'][i].mean(1) + [0, 0, .35]); Ou = np.cross(Tn, N); Ou *= np.sign(Ou[:, :1] * sg + 1e-9); Ou = unit(Ou)
        for _ in range(12): Ou[1:-1] = unit(Ou[1:-1] * .5 + (Ou[:-2] + Ou[2:]) * .25)
        rows = [B_ + rho * (-Ou * math.cos(q) + N * math.sin(q)) for q in np.linspace(-np.pi / 2, np.pi / 2, nr)]; rows += [B_ + N * rho + Ou * (wd * s)[:, None] for s in np.linspace(0, 1, nf + 1)[1:]]; X = np.array(rows)
        for it in range(3):
            for j in range(nr, nr + nf): s = (j - nr + 1) / nf; dd, i = kd.query(X[j], k=30); ww = 1 / (dd + .004); ww /= ww.sum(1, keepdims=True); hh = (((X[j][:, None] - g['v'][i]) * g['n'][i]).sum(2) * ww).sum(1); NN = unit((g['n'][i] * ww[..., None]).sum(1)); X[j] += NN * (.0026 + rho * 1.6 * np.exp(-s * 3.5) - hh)[:, None]
            for _ in range(6): Y = X.copy(); Y[nr - 1:-1, 1:-1] = (X[nr - 2:-2, 1:-1] + X[nr:, 1:-1] + X[nr - 1:-1, :-2] + X[nr - 1:-1, 2:]) / 4; Y[-1, 1:-1] = X[-1, 1:-1] * .5 + (X[-1, :-2] + X[-1, 2:]) * .25; X = X * .5 + Y * .5
        m, n = X.shape[:2]; Fc = np.array([(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]); V = X.reshape(-1, 3); _, i = kd.query(V, k=20); W = g['W'][i].mean(1); P = skin.lbs(V, W, d.M); mesh('lapel', P, Fc, mt, solid=solid, off=0., subsurf=1); Y = P.reshape(m, n, 3); NP = qnormals(P, Fc).reshape(m, n, 3); NP *= np.sign((NP * d.chestn(N)[None]).sum(-1, keepdims=True)); j = nr + int(nf * .74); Q = spline(Y[j, 1:-1] + NP[j, 1:-1] * (solid / 2 + .0002), 130); tubes('lapst', [Q[i:i + 2] for i in range(0, 128, 2)], .00036, M('lst', rough=.9, color=tuple(np.array(c) * .45)), 1)
def crew(d, g, c, h=.017, th=.0022):
    """knitted neck band of an undershirt"""
    f, fw, cen = neckline(g); a = np.linspace(-np.pi, np.pi, 160, endpoint=False); B_ = f(a); W = np.clip(fw(a), 0, None); W /= W.sum(1, keepdims=True); R = d.R.P; U = unit(R[IDX['head']] - R[IDX['neck_01']]); O = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); ks, sv, sn = body_skin(d.who); X = []
    for s in np.linspace(-.35, 1, 8):
        P = B_ + U * (h * s * .8) - O * (h * s * .55)
        for _ in range(3): dd, i = ks.query(P); hh = ((P - sv[i]) * sn[i]).sum(1); P = P + sn[i] * (np.maximum(.0022 - hh, 0) + np.minimum(.0050 - hh, 0) * .7)[:, None]
        P = np.stack([np.convolve(np.r_[P[-4:, k], P[:, k], P[:4, k]], np.ones(9) / 9, 'valid') for k in range(3)], 1); X.append(P)
    X = np.array(X); m, n = X.shape[:2]; Fc = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[4], axis=0), axis=1))]; uv = np.stack([np.tile(l, m), np.repeat(np.linspace(0, h, m), n)], 1); mt = M('rib', rough=.95, spec=.15); u = mt.n('UVMap'); u.uv_map = 'UVMap'; rb = mt.wave(260, .1, v=u.outputs[0], axis='X'); col = np.array(c); mt.set(Base_Color=mt.mix(rb, tuple(col * .55), tuple(col * 1.1)), Normal=mt.bump(rb, .0009, .9), Sheen_Weight=.25); mesh('crew', skin.lbs(X.reshape(-1, 3), np.tile(W, (m, 1)), d.M), Fc, mt, uv=uv, solid=th, subsurf=1)
def buttons(d, tree, ys, x=.0, c=(.050, .036, .022), r=.0078):
    for y in ys:
        h = tree.ray(d.chest(np.array([x, y, .40])), d.chestn([0, 0, -1.]), .5)
        if h[0] is not None: N = unit(d.chestn([0, .05, 1.])); lathe(lambda q: q, h[0] + N * .0012, N, [(0, .0012), (r * .62, .0012), (r * .74, .0026), (r * .95, .0024), (r, .0004), (r * .97, -.002)], M('horn', rough=.38, color=c, spec=.5), 24, 'btn')
def epaulette(d, tree, c, w=.038, x0=.080, x1=.152):
    """shoulder strap with a button near the collar, lying on the shoulder seam"""
    for sg in (1, -1):
        n = d.R.P[IDX['neck_01']]; x = np.linspace(x0, x1, 40); P, N = [], []
        for xi in x:
            h = tree.ray(d.chest(np.array([sg * xi, n[1] + .20, n[2] + .008])), d.chestn([0, -1., 0]), .5)
            if h[0] is not None: nn = h[1] if h[1] @ d.chestn([0, 1., 0]) > 0 else -h[1]; P.append(h[0]); N.append(nn)
        P, N = np.array(P), np.array(N)
        for _ in range(40): P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25; N[1:-1] = N[1:-1] * .5 + (N[:-2] + N[2:]) * .25
        N = unit(N); Q = P + N * .0042; k = len(Q); wd = np.full(k, w); wd[:5] = w * np.array([.05, .45, .72, .90, .98]); v, f, uv = ribbon(Q, N, wd, .05); mesh('ep', v, f, cloth_shader('ep', c, .3), uv=uv, solid=.0024, subsurf=1); b = Q[5] + N[5] * .0030; lathe(lambda x: x, b, N[5], [(0, .0015), (.0055, .0022), (.0075, .0018), (.0080, .0), (.0078, -.002)], M('horn', rough=.4, color=(.045, .032, .020), spec=.5), 20, 'btn'); X = np.cross(unit(np.gradient(Q, axis=0)), N); st = M('st', rough=.9, color=tuple(np.array(c) * .5)); L = [Q[3:] + X[3:] * s * (wd[3:, None] / 2 - .003) + N[3:] * .0026 for s in (1, -1)]; tubes('epst', [q[i:i + 2] for q in L for i in range(0, len(q) - 2, 2)], .00035, st, 1)
def chain(d, tree, seed=1, drop=.085, w=.040):
    """bead chain of the identity tags, going into the shirt"""
    n = d.R.P[IDX['neck_01']]; pts = np.array([[w * 1.25, n[1] + .028, n[2] - .010], [w * 1.22, n[1] + .012, n[2] + .035], [w * .80, n[1] - .022, n[2] + .075], [w * .28, n[1] - .058, n[2] + .098], [.002, n[1] - drop, n[2] + .110]]); pts = np.concatenate([pts, (pts[:-1] * [-1, 1, 1])[::-1]]); P = d.chest(spline(pts, 200)); sk = cKDTree(d.fv2 if hasattr(d, 'fv2') else d.fv)
    for _ in range(3): dd, i = sk.query(P); h = ((P - d.fv[i]) * d.fn[i]).sum(1); P = P + d.fn[i] * (.0014 - h)[:, None] * (dd < .03)[:, None]; P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.arange(0, L[-1], .0033); Q = np.stack([np.interp(s, L, P[:, k]) for k in range(3)], 1); th, ph = np.meshgrid(np.linspace(0, np.pi, 6), np.linspace(0, 2 * np.pi, 8, endpoint=False), indexing='ij'); E = np.stack([np.sin(th) * np.cos(ph), np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3) * .00125; f = np.array([(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(5) for j in range(8)]); V = (Q[:, None] + E[None]).reshape(-1, 3); mesh('beads', V, (f[None] + np.arange(len(Q))[:, None, None] * len(E)).reshape(-1, 4), metal('chain', (.55, .54, .50), .30))
def armband(d, g, side='l', s0=.46, w=.082, text='의', font=GAMES + '/shared/fonts/GowunBatang-400.woff2'):
    """white cotton band with the letter for 'medic' (no emblem)"""
    from PIL import ImageDraw, ImageFont; f = CA + 'armband.png'
    if not os.path.exists(f):
        im = Image.new('RGB', (2048, 512), (206, 200, 186)); dr = ImageDraw.Draw(im); ttf = _ttf(font)
        for x in (512, 1536): F = ImageFont.truetype(ttf, 330); bb = dr.textbbox((0, 0), text, font=F, stroke_width=9); dr.text((x - (bb[0] + bb[2]) / 2, 256 - (bb[1] + bb[3]) / 2), text, font=F, fill=(34, 38, 52), stroke_width=9, stroke_fill=(34, 38, 52))
        im.save(f)
    P = d.P; a, b = P[IDX[f'upperarm_{side}']], P[IDX[f'lowerarm_{side}']]; ax = unit(b - a); L = np.linalg.norm(b - a); fw = d.chestn([0, 0, 1.]); e1 = unit(fw - ax * (fw @ ax)); e2 = np.cross(ax, e1) * (1 if side == 'l' else -1); t = Tree((g['pv'], g['q'])); na, nh = 120, 13; X = []
    for h in np.linspace(0, 1, nh):
        c = a + ax * (L * s0 + w * h); R = []
        for q in np.linspace(0, 2 * np.pi, na, endpoint=False): dr = e1 * math.cos(q) + e2 * math.sin(q); r = t.ray(c + dr * .20, -dr, .2); R.append(np.linalg.norm(r[0] - c) if r[0] is not None else .06)
        R = np.array(R); R = np.maximum(R, np.convolve(np.r_[R[-6:], R, R[:6]], np.ones(13) / 13, 'valid')) + .0022 + .0016 * abs(h * 2 - 1) ** 6; q = np.linspace(0, 2 * np.pi, na, endpoint=False); X.append(c + (np.outer(np.cos(q), e1) + np.outer(np.sin(q), e2)) * R[:, None])
    X = np.array(X); X += .0010 * vnoise(X.reshape(-1, 3), 60, 4).reshape(nh, na, 1) * unit(X - X.mean(1, keepdims=True)); F_ = np.array([(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nh - 1) for j in range(na)]); cu = np.stack([np.stack([(F_[:, k] % na) / na, 1 - (F_[:, k] // na) / (nh - 1)], 1) for k in range(4)], 1); wr = cu[..., 0].max(1, keepdims=True) - cu[..., 0]; cu[..., 0] += (wr > .5); cu[..., 0] = cu[..., 0] * 1. + .10; m = M('band', rough=.93, spec=.15); c = m.img(f); c = dirt_mix(m, m.mix(m.ramp(m.noise(20, 5), .3, .7), m.mix(1., c, (.78, .77, .74), 'MULTIPLY'), c), .35, 9); m.set(Base_Color=c, Normal=m.bump(m.math('ADD', m.noise(420, 3), m.math('MULTIPLY', m.noise(60, 4), 2.)), .0010, .7), Sheen_Weight=.2); mesh('armband', X.reshape(-1, 3), F_, m, uv=cu, solid=.0016, subsurf=1)
def _ttf(p):
    if p.endswith(('.ttf', '.otf')): return p
    o = CA + os.path.basename(p).split('.')[0] + '.ttf'
    if not os.path.exists(o): from fontTools.ttLib import TTFont; t = TTFont(p); t.flavor = None; t.save(o)
    return o
def tree_of(*g): return Tree(*[(x['pv'], x['q']) for x in g], *[x['collar'] for x in g if 'collar' in x])
