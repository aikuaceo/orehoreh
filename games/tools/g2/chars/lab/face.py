"""Skin, eyes, lashes, brows, stubble, short hair for body.Dude. Everything is painted in the space of the plain young man (d.p0: eye centre .030 1.5944 .1214, mouth line y 1.5325, nose tip 0 1.561 .155), so one description fits every face and follows every expression."""
from body import *
def G_(p, c, r, sym=True):
    c, r = np.asarray(c, float), np.asarray(r, float); g = np.exp(-(((p - c) / r) ** 2).sum(-1)); return g + np.exp(-(((p - c * [-1, 1, 1]) / r) ** 2).sum(-1)) if sym and c[0] else g
seam = lambda d, w: np.exp(-(d / w) ** 2)
# tone = sRGB of the lit skin; stub = beard 0..1; old = lines 0..1; red, dirt; brow = (thickness, density, lift of the arch, slope); lips = sRGB
LOOK = {
 'noeul': dict(tone=(176, 128, 96), stub=.85, old=.42, red=.75, dirt=.85, lips=(150, 96, 82), brow=dict(w=1.22, n=980, arch=.8, y=0., gap=0.), lash=.9, seed=11, freck=.45, iris=1.25, scalp=1.),
 'dodam': dict(tone=(184, 136, 103), stub=.55, old=.32, red=.70, dirt=.70, lips=(162, 102, 88), brow=dict(w=1.42, n=1250, arch=.55, y=.0003, gap=.0), lash=1., seed=23, freck=.25, iris=1.15, scalp=1.),
 'saebyeok': dict(tone=(202, 154, 122), stub=.05, old=.04, red=1.0, dirt=.55, lips=(176, 110, 98), brow=dict(w=1.02, n=860, arch=1.0, y=.0008, gap=.001), lash=1.2, seed=37, freck=.45, iris=1.45, scalp=1.),
 'areum': dict(tone=(208, 162, 132), stub=0., old=.03, red=.80, dirt=.16, lips=(176, 112, 100), brow=dict(w=.92, n=900, arch=1.15, y=.0006, gap=.0005), lash=1.9, seed=41, freck=.15, iris=1.45, scalp=1.),
}
def beard(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; b = ss((1.548 + np.clip((x - .040) / .030, 0, 1) * .030 - y) / .022) * ss((y - 1.470) / .020) * ss((z - .030) / .035); b *= 1 - .60 * np.exp(-((x - .028) / .010) ** 2) * (y > 1.535); b = np.maximum(b, np.exp(-((y - 1.5435) / .0050) ** 2) * ss(.030 - x, 0, .008) * (z > .10) * .95); b *= 1 - .75 * np.exp(-((x / .018) ** 2 + ((y - 1.5205) / .0035) ** 2)) * 0; return np.maximum(b, np.exp(-((x - .070) / .010) ** 2) * (y > 1.52) * (y < 1.60) * (z > .02) * (z < .075) * .8)
def paint(p, L, masks, mood='calm'):
    """p canonical points (n,3) -> dict(col linear rgb, disp metres, rough, beard, lip, ...)"""
    H = LOOK[L] if isinstance(L, str) else L; s = H['seed']; ax, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; front = ss(z, .02, .07); T = lin1(np.array(H['tone']) / 255); C = lambda *c: np.asarray(c, float); n1, n2, n3 = fbm(p, 32, 4, s), fbm(p, 120, 3, s + 5), fbm(p, 420, 2, s + 9)
    lip, ear, lid, inm = masks['lips'], masks['ears'], masks['eyelids'], masks['inside-mouth']; mix = lambda c, d, k: c + (d - c) * np.clip(k, 0, 1)[:, None]
    c = T[None] * (1 + .10 * n1 + .07 * n2 + .05 * n3)[:, None]
    # warm and cool zones of a face: red middle, yellow brow, grey-blue beard
    red = .80 * G_(p, (.044, 1.566, .115), (.021, .017, .03)) + 1.0 * G_(p, (0, 1.558, .157), (.013, .011, .02)) + .75 * G_(p, (.0125, 1.555, .145), (.007, .008, .02)) + .45 * G_(p, (0, 1.512, .145), (.020, .011, .03)) + .85 * ear + .25 * G_(p, (0, 1.600, .143), (.012, .012, .02)); red = np.clip(red * (.92 + .22 * n2 + .30 * n1), 0, 1.4) * H['red']; c = mix(c, c * C(1.10, .70, .60), red * .62); c = mix(c, c * C(1.03, 1.0, .90), ss(y, 1.612, 1.640) * front * .8)
    b = beard(p); c = mix(c, c * C(.52, .56, .61), b * (.80 + .25 * n2) * .85 * H['stub'] ** .7); lids = lid * front
    dark = .60 * G_(p, (.0285, 1.5815, .125), (.015, .0060, .03)) + .75 * G_(p, (.0165, 1.594, .128), (.0060, .0085, .02)) + .30 * G_(p, (.050, 1.592, .115), (.008, .010, .03)); c = mix(c, c * C(.62, .50, .47), np.clip(dark * (.55 + .35 * H['old']), 0, .8)); c = mix(c, c * C(.76, .62, .56), lids * .55); c = mix(c, c * C(.95, .60, .54), G_(p, (.030, 1.5870, .131), (.014, .0022, .02)) * .55)
    bf, _, _ = brow_field(p, H); c = mix(c, c * C(.30, .25, .24), bf ** 1.6 * H.get('bbase', .40 if L != 'areum' else .26)); lc = lin1(np.array(H['lips']) / 255); cr = np.abs(np.sin(p[:, 0] * 1500 + 5 * n2 + 2 * n1)) ** 6; lp = ss(lip, .15, .75); c = mix(c, lc[None] * (1 + .16 * n2 + .14 * n3 - .18 * cr)[:, None] * np.where(y > 1.5325, .82, 1.06)[:, None], lp * .92); c = mix(c, C(.16, .035, .028) * (1 + .3 * n2)[:, None], ss(inm, .3, .8))
    # spots
    d, r = worley(p, 95, s + 3); fr = ss(.30 + .16 * r - d, 0, .10) * (r > .55) * ss(z, .07, .10) * ss(y, 1.535, 1.55); c = mix(c, c * C(.62, .48, .42), fr * .55 * H['freck']); d, r = worley(p, 34, s + 4); mole = ss(.034 + .022 * r - d, 0, .014) * (r > .90) * front; c = mix(c, c * C(.20, .14, .12), mole * .85); d, r = worley(p, 48, s + 6); pim = ss(.11 - d, 0, .07) * (r > .72) * front * (H['old'] < .3); c = mix(c, c * C(1.05, .52, .46), pim * .6)
    # lines (disp: metres)
    o = H['old']; frown = {'urgent': 1., 'calm': .35, 'relief': .05}[mood]; lift = (1. if L == 'saebyeok' else .4) if mood == 'urgent' else .15; smile = 1. if mood == 'relief' else 0.; dis = np.zeros(len(p)); shade = np.zeros(len(p))
    t = np.clip((1.566 - y) / .044, 0, 1); lx = .0195 + .0165 * t ** 1.15; band = ss(1.568 - y, 0, .008) * ss(y, 1.522, 1.536) * (z > .085); q = seam(ax - lx, .0019) * band; amp = .10 + .75 * o + .45 * smile; dis += (-.0010 * q + .0007 * seam(ax - lx - .0055, .0045) * band) * amp; shade += .32 * q * amp
    q = seam(ax - .0062 - .16 * np.clip(y - 1.606, 0, .02), .0012) * ss(y, 1.5985, 1.605) * ss(1.625 - y, 0, .010) * (z > .09); amp = frown * (.12 + 1.0 * o); dis -= .0010 * q * amp; dis += .0006 * seam(ax - .0100, .0028) * ss(y, 1.600, 1.606) * ss(1.620 - y, 0, .010) * amp; shade += .34 * q * amp
    for i, yy in enumerate((1.6300, 1.6385, 1.6470)): q = seam(y - yy - .0020 * np.sin(p[:, 0] * 75 + i * 2.1 + s) + .10 * ax ** 1.5 * 0 + .6 * np.maximum(ax - .02, 0) ** 1.5, .0010) * ss(.050 - ax, 0, .014) * (z > .06); amp = (.75 * o + .8 * lift) * (1 - .25 * i); dis += (-.0006 * q) * amp; shade += .22 * q * amp
    for i in range(4): q = seam((y - 1.5925) - (i - 1.5) * .0042 * (1 + (ax - .050) / .012), .0007) * ss(ax, .0500, .0535) * ss(.0665 - ax, 0, .006) * (z > .05); amp = .8 * o + .7 * smile * (.4 + o); dis -= .00045 * q * amp; shade += .22 * q * amp
    q = seam(np.hypot((ax - .0295) / 1.75, y - 1.5930) - .0112, .0011) * (y < 1.5885) * (z > .08); amp = .25 + .8 * o + .3 * smile; dis -= .00050 * q * amp; shade += .20 * q * amp; q = seam((y - 1.5905 + .0045 * np.clip((ax - .018) / .02, 0, 1)) - 0, .0010) * ss(ax, .016, .019) * ss(.034 - ax, 0, .012) * (z > .09); dis -= .0004 * q * (.3 + .6 * o); shade += .14 * q * (.3 + .6 * o)
    for yy in (1.4620, 1.4400): q = seam(y - yy - .25 * ax ** 1.35, .0013) * ss(z, .02, .05); dis -= .0007 * q * (.4 + .6 * o); shade += .22 * q * (.4 + .6 * o)
    if not H.get('fem', L == 'areum'): dis += .0030 * G_(p, (0, 1.4530, .100), (.010, .013, .03))
    dis -= .00016 * cr * lp; dis += (.00008 * n3 * front + .00010 * n2) * (.5 + o); c = c * (1 - np.clip(shade, 0, .6))[:, None] ** C(.8, 1.05, 1.15)
    # dust and soot: wiped smears, darker toward the jaw and the hair line; sweat has washed thin tracks through it
    dn = fbm(p * [1, .8, 1], 26, 5, s + 31, .62); d2 = fbm(p * [1, 3.2, 1], 60, 4, s + 33, .6); st = fbm(np.stack([p[:, 0] * .55 + p[:, 1] * .85, p[:, 1] * .55 - p[:, 0] * .85, p[:, 2]], 1) * [.55, 2.6, 1], 30, 4, s + 35, .55); m = ss(dn * .60 + st * .40 + d2 * .12 + .30 * G_(p, (.052, 1.560, .09), (.022, .022, .05)) + .22 * G_(p, (.030, 1.640, .12), (.030, .016, .05)) + .30 * G_(p, (.040, 1.505, .10), (.03, .015, .05)) + .25 * ss(1.47 - y, 0, .03), .20, .95) * H['dirt']; m *= 1 - .85 * lids; m *= 1 - .8 * lp; tr = seam(np.sin(p[:, 0] * 260 + 2.4 * vnoise(p, 45, s + 7)) , .16) * front * (y > 1.50); m *= 1 - .55 * tr * (mood == 'urgent'); c = mix(c, lin1(C(96, 74, 56) / 255) * (1 + .3 * n2)[:, None], m * .62)
    if H.get('scalp'): hm = ss(hair_mask(p) + .0035 * n2, -.003, .012) * (1 - ss(ear, .15, .5)) * H['scalp']; c = mix(c, C(*H.get('hair', (.020, .0155, .013))) * (1 + .4 * n3)[:, None], hm * .90); m = m * (1 - .8 * hm)
    oil = np.clip(G_(p, (0, 1.578, .150), (.010, .030, .03)) + .85 * G_(p, (0, 1.636, .135), (.034, .017, .04)) + .55 * G_(p, (.043, 1.572, .118), (.016, .012, .03)) + .5 * G_(p, (0, 1.511, .147), (.012, .008, .02)), 0, 1); rough = .52 - .14 * oil + .05 * n2 - .12 * lp + .26 * m; return dict(col=np.clip(c, .002, .95), disp=dis, rough=np.clip(rough, .24, .92), beard=b, lip=lp, oil=oil, dirt=m)
def flesh(d, fields=None, sweat=0.):
    """the painted head and neck; keeps d.fv2 = displaced surface"""
    F = fields or paint(d.p0, d.who, {k: d.mask(k) for k in ('lips', 'ears', 'eyelids', 'inside-mouth')}, d.mood); d.F = F; d.fv2 = d.fv + d.fn * (F['disp'] * d.k)[:, None]; m = M('skin', spec=.46); col = m.attr('col', 'Color'); mott = m.noise(900, 3, .6); mo2 = m.noise(260, 4, .6); col = m.mix(m.ramp(mo2, .30, .72), m.mix(1., col, (.88, .85, .84), 'MULTIPLY'), m.mix(1., col, (1.08, 1.05, 1.03), 'MULTIPLY')); d.skinmat = m
    pores = m.math('SUBTRACT', 1., m.ramp(m.vor(1050), .05, .42)); fine = m.math('ADD', m.math('MULTIPLY', pores, -.55), m.math('ADD', m.math('MULTIPLY', m.noise(620, 4, .65), .9), m.math('MULTIPLY', m.noise(190, 4, .65), 1.4))); lipm = m.attr('lip'); bmp = m.bump(fine, .00055, .85); rgh = m.math('ADD', m.attr('rough'), m.math('MULTIPLY', m.math('SUBTRACT', mott, .5), .16)); m.set(Base_Color=col, Roughness=rgh, Normal=bmp, Subsurface_Weight=.32, Subsurface_Scale=.0042); m.p.inputs['Subsurface Radius'].default_value = (1, .34, .19); m.p.subsurface_method = 'RANDOM_WALK_SKIN'
    keep = d.f; o = mesh('skin', d.fv2, keep, m, attrs=dict(col=F['col'], rough=F['rough'], lip=F['lip'])); return o
# ---------------------------------------------------------------- roots of hair on the fine mesh
def scatter(d, dens, n, seed=1):
    """n roots on the skin with density dens (per fine vertex) -> dict(P, N, p0, J) ; J turns canonical directions into the shape of this face"""
    r = np.random.default_rng(seed); f = d.f; v = d.fv2; w = dens[f].mean(1); a = np.linalg.norm(np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]), axis=1); pr = np.maximum(w, 0) * a; i = r.choice(len(f), n, p=pr / pr.sum()); u, t = r.random((2, n, 1)); g = f[i]; B4 = lambda X: (X[g[:, 0]] * (1 - u) + X[g[:, 1]] * u) * (1 - t) + (X[g[:, 3]] * (1 - u) + X[g[:, 2]] * u) * t; N = unit(B4(d.fn)); e1, e2 = d.p0[g[:, 1]] - d.p0[g[:, 0]], d.p0[g[:, 3]] - d.p0[g[:, 0]]; E1, E2 = v[g[:, 1]] - v[g[:, 0]], v[g[:, 3]] - v[g[:, 0]]
    def J(q): a11, a12, a22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); b1, b2 = (e1 * q).sum(1), (e2 * q).sum(1); D = np.maximum(a11 * a22 - a12 ** 2, 1e-18); s, t_ = (b1 * a22 - b2 * a12) / D, (b2 * a11 - b1 * a12) / D; return unit(E1 * s[:, None] + E2 * t_[:, None])
    return dict(P=B4(v), N=N, p0=B4(d.p0), J=J, r=r, n=n)
def strand(Rt, D, L, lift, curl=0., k=6, jit=.0):
    """hairs lying along D: lift = tan of the angle at the root, curl = how much of it is taken back at the tip"""
    n = Rt['n']; t = np.linspace(0, 1, k)[None, :, None]; L = np.broadcast_to(np.asarray(L, float), (n,))[:, None, None]; lift = np.broadcast_to(np.asarray(lift, float), (n,))[:, None, None]; curl = np.broadcast_to(np.asarray(curl, float), (n,))[:, None, None]; side = np.cross(Rt['N'], D)[:, None]; bend = Rt['r'].normal(0, 1, (n, 1, 1)) * jit; return Rt['P'][:, None] - Rt['N'][:, None] * .0003 + L * (D[:, None] * t + Rt['N'][:, None] * (lift * t - curl * lift * t ** 2) + side * bend * t ** 2)
def brow_field(p, H, k=1.):
    """0..1 density and position 0..1 along the brow"""
    b = H['brow']; ax = np.abs(p[:, 0]); u = (ax - .0118 - b['gap']) / .0485; c = np.clip(u, 0, 1); y0 = 1.6142 + b['y'] + b['arch'] * .0044 * np.sin(np.clip(c * 1.32, 0, 1.6) * 1.5) - .0050 * ss(c, .52, 1.05); w = .0043 * b['w'] ** .8 * np.interp(c, [0, .14, .36, .62, .82, 1], [.72, .98, 1.02, .76, .46, .20]); n_ = np.clip(.60 + .95 * fbm(p * [1, 2.2, 1], 260, 3, H['seed'] + 9), 0, 1)      # n_: 털이 성긴 곳과 뭉친 곳, 살이 비친다
    return np.exp(-(np.abs((p[:, 1] - y0) / w)) ** 1.9) * ss(u, -.06, .16) * (.25 + .75 * ss(1.04 - u, 0, .42)) * ss(1.04 - u, 0, .06) * (.48 + .52 * n_) * (p[:, 2] > .06), c, (p[:, 1] - y0) / w
def brows(d, rad=.000062):
    H = LOOK[d.who]; f, u, _ = brow_field(d.p0, H); R = scatter(d, f * (1 - .45 * np.exp(-(u / .10) ** 2)), 2 * H['brow']['n'], H['seed'] + 1); _, u, v = brow_field(R['p0'], H); r = R['r']; sg = np.sign(R['p0'][:, 0]); a = np.interp(u, [0, .10, .30, .60, 1], [78, 58, 30, 8, -16]) - np.clip(v, -1.2, 1.2) * np.interp(u, [0, .2, 1], [4, 20, 16]) + r.normal(0, 9, R['n']); a = np.radians(a); D = R['J'](np.stack([sg * np.cos(a), np.sin(a), 0 * a], 1)); L = np.interp(u, [0, .15, .6, 1], [.0062, .0082, .0080, .0056]) * r.uniform(.72, 1.15, R['n']) * d.k; Q = strand(R, D, L, r.uniform(.14, .34, R['n']), .75, jit=.10); return strands('brow', _hug(d, Q, .00022), rad * r.uniform(.75, 1.2, R['n']), hair_mat('brow', H.get('mel', .97), H.get('hred', .2), .32), .25)
def _hug(d, Q, h):
    """no point of a hair goes under the skin"""
    if not hasattr(d, 'kd'): d.kd = cKDTree(d.fv2)
    P = Q.reshape(-1, 3); _, i = d.kd.query(P); s = ((P - d.fv2[i]) * d.fn[i]).sum(1); P = P + d.fn[i] * np.maximum(h - s, 0)[:, None]; P = P.reshape(Q.shape); P[:, 0] = Q[:, 0]; return P
def stubble(d, n=16000, amount=1., rad=.000055):
    H = LOOK[d.who]; k = H['stub'] * amount
    if k <= .02: return
    b = d.F['beard'] * (.62 + .55 * fbm(d.p0, 70, 3, 5)); R = scatter(d, np.clip(b, 0, 1) ** 1.2, int(n * (.35 + .65 * k)), H['seed'] + 2); r = R['r']; p = R['p0']; lipz = (p[:, 1] > 1.535) & (np.abs(p[:, 0]) < .035); D = R['J'](np.stack([np.sign(p[:, 0]) * np.where(lipz, .35, .12) + r.normal(0, .25, R['n']), -np.ones(R['n']), 0 * p[:, 0]], 1)); L = (.0008 + .0021 * k) * r.uniform(.5, 1.3, R['n']) * d.k; return strands('stubble', strand(R, D, L, r.uniform(.5, 1.2, R['n']), .4, 4), rad * r.uniform(.7, 1.25, R['n']), hair_mat('stubble', H.get('mel', .97) * .96, H.get('hred', .25), .35), .6)
def down(d, n=14000, rad=.000011):
    """fine pale face hair: catches the light at the outline of the cheek"""
    p = d.p0; dens = ss(p[:, 2], .0, .05) * (p[:, 1] > 1.47) * (1 - d.F['lip']) * (d.fn[:, 2] > -.5); R = scatter(d, dens, n, 77); r = R['r']; q = R['p0']; D = R['J'](np.stack([np.sign(q[:, 0]) * .7, -np.ones(R['n']) * .7, 0 * q[:, 0]], 1) + r.normal(0, .3, (R['n'], 3))); return strands('down', strand(R, D, r.uniform(.0012, .0028, R['n']) * d.k, r.uniform(.5, 1.3, R['n']), .5, 4), rad, hair_mat('down', .10, .5, .4), .2)
# ---------------------------------------------------------------- lids: the lash strips of the base mesh give the lid edge and the way of the lashes
def strip(g):
    """vertex grid (columns inner -> outer corner, rows root -> tip) of a lash helper"""
    q = mh.faces(g); v = people.get('man_kr').v; c = mh.cube(v, f'joint-{g[7]}-eye'); e = {}; deg = {}
    for f in q.tolist():
        for k in range(4): a, b = f[k], f[(k + 1) % 4]; e.setdefault((min(a, b), max(a, b)), []).append(1); deg[a] = deg.get(a, 0) + 1
    nb = {}
    for (a, b), x in e.items():
        if len(x) == 1: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    cor = [a for a in nb if deg[a] == 1]; ch = []
    for a in cor:
        for b in nb[a]:
            w = [a, b]
            while w[-1] not in cor: w.append([x for x in nb[w[-1]] if x != w[-2]][0])
            ch.append(w)
    long = [w for w in ch if len(w) > 8]; w = min(long, key=lambda w: np.linalg.norm(v[w] - c, axis=1).mean()); w = w if abs(v[w[0], 0]) < abs(v[w[-1], 0]) else w[::-1]; rows = [w]; used = set(w); F = [set(f) for f in q.tolist()]
    while True:
        nxt = []
        for i in range(len(w) - 1):
            for f in F:
                if w[i] in f and w[i + 1] in f and len(f & used) == 2 and not nxt: nxt = [None]
        new = []
        for i, a in enumerate(w):
            c_ = [x for (p, r) in e for x in ((r,) if p == a else (p,) if r == a else ()) if x not in used]; new.append(c_[0] if c_ else None)
        if any(x is None for x in new): break
        rows.append(new); used |= set(new); w = new
    return np.array(rows).T
_sg = {}
def lid(d, side, up):
    """(columns, rows, 3) points of the lash strip in the posed head"""
    g = f'helper-{side}-eyelashes-{2 if up else 1}'
    if g not in _sg: _sg[g] = strip(g)
    return d.head(d.v[_sg[g]])
def lashes(d, rad=.000050):
    H = LOOK[d.who]; r = np.random.default_rng(H['seed'] + 9); o = []; fem = H.get('fem', d.who == 'areum')
    for sd in 'lr':
        for up in (1, 0):
            A_ = lid(d, sd, up); c, k = A_.shape[:2]; n = int((130 if up else 60) * H['lash'] ** .5); u = np.sort(r.uniform(.03, .985, n)); clump = np.round(u * 34) / 34; ut = u + (clump - u) * .6; s = np.linspace(0, 1, 6); Lk = ((1.0 if fem else .78) if up else .62) * np.interp(u, [0, .15, .6, .9, 1], [.45, .75, 1., 1.1, .85]) * r.uniform(.70, 1.1, n); ci = np.arange(c)
            def at(uu, t):      # point of the strip at column u and row t
                x = np.clip(uu, 0, 1) * (c - 1); y = np.clip(t, 0, 1) * (k - 1); i = np.minimum(x.astype(int), c - 2); j = np.minimum(np.asarray(y).astype(int), k - 2); a, b = (x - i)[:, None], (y - j)[:, None]; return (A_[i, j] * (1 - a) + A_[i + 1, j] * a) * (1 - b) + (A_[i, j + 1] * (1 - a) + A_[i + 1, j + 1] * a) * b
            P = np.stack([at(u + (ut - u) * t, Lk * t) for t in s], 1)
            if up and not fem: P[:, :, 1] -= (.0011 * (s ** 1.2) * d.k)[None]
            P[:, 1:] += r.normal(0, .00012, (n, 1, 3)) * s[None, 1:, None] * 2; o.append(P)
    return strands('lash', np.concatenate(o), rad * (1.15 if fem else 1.), hair_mat('lash', 1., .1, .35), .3)
def eyes(d, look=(0, 0), wet=True):
    """eyeballs with a wet surface, look = gaze (yaw, pitch) in degrees relative to the head; tear line and the pink inner corner"""
    H = LOOK[d.who]; nu, nw = 90, 96
    for sd, e in (('l', d.eL), ('r', d.eR)):
        q = mh.rng(f'helper-{sd}-eye'); c = (d.v[q].min(0) + d.v[q].max(0)) / 2; rad = (d.v[q].max(0) - d.v[q].min(0))[0] / 2; u, w = np.meshgrid(np.linspace(0, np.pi * .62, nu), np.linspace(0, 2 * np.pi, nw, endpoint=False), indexing='ij'); an = np.degrees(u); R0 = np.degrees(np.arcsin(.0064 * d.k / rad)); bul = 1 + .050 * np.clip(1 - (an / (R0 * 1.12)) ** 2, 0, 1) ** 1.0 * .75; g = q2m(ypr(look[0] + (1.2 if sd == 'l' else -1.2) * -1, look[1], 0)); L = np.stack([np.sin(u) * np.cos(w), np.sin(u) * np.sin(w), np.cos(u)], -1); V = c + (L * (bul * rad)[..., None]).reshape(-1, 3) @ g.T; q_ = an / R0; yy = np.sin(w) * np.minimum(q_, 1); pn = np.stack([np.cos(w) * 5, np.sin(w) * 5, q_ * 1.3 + 3], -1).reshape(-1, 3)
        fib = vnoise(pn, 3.2, 5).reshape(u.shape) * .5 + vnoise(pn, 7.5, 6).reshape(u.shape) * .5; base = np.array([.045, .0185, .0085]) * H['iris']; ir = base * (1 + .75 * fib + .9 * ss(1 - q_, .35, .75) + 1.0 * np.clip(-yy, 0, 1) - .35 * np.clip(yy, 0, 1))[..., None]; ir = ir * (1 - .80 * ss(q_, .78, 1.0))[..., None]; pu = ss(q_, .32, .37)[..., None]; ir = ir * pu + .0008 * (1 - pu); vein = np.abs(vnoise(L.reshape(-1, 3), 9, 21) + .5 * vnoise(L.reshape(-1, 3), 21, 22)).reshape(u.shape); xs = np.abs(L[..., 0]); sc = np.array([.74, .685, .640]) * (1 - .20 * ss(an, 34, 62))[..., None]; k = (ss(an, 34, 66) * (.30 + .55 * ss(.10 - vein, 0, .09)))[..., None] * .75; sc = sc * (1 - k) + np.array([.52, .20, .165]) * k; lim = ss(q_, .95, 1.09)[..., None]; col = ir * (1 - lim) + sc * lim
        m = M('eye', rough=.30, spec=.5); m.set(Base_Color=m.attr('col', 'Color'), Coat_Weight=1., Coat_Roughness=.015, Coat_IOR=1.40, Subsurface_Weight=.0); f = np.array([(i * nw + j, i * nw + (j + 1) % nw, (i + 1) * nw + (j + 1) % nw, (i + 1) * nw + j) for i in range(nu - 1) for j in range(nw)]); mesh('eye', d.head(V), f, m, attrs=dict(col=col.reshape(-1, 3)))
        k_ = d.catch if hasattr(d, 'catch') else (-.42, .46)
        if k_: cl = c + unit(np.array([math.sin(math.radians(look[0])) * .55 + k_[0] * .36, math.sin(math.radians(look[1])) * .5 + k_[1] * .36, 1.])) * rad * 1.052; n_ = unit(cl - c); e1 = unit(np.cross([0, 1., 0], n_)); e2 = np.cross(n_, e1); a_ = np.linspace(0, 2 * np.pi, 20, endpoint=False); E_ = cl + (np.outer(np.cos(a_) * .00100, e1) + np.outer(np.sin(a_) * .00125, e2)) * d.k; me_ = M('catch', color=(1, 1, 1)); me_.set(Emission_Color=(1., .97, .92), Emission_Strength=2.6); mesh('catch', d.head(np.concatenate([E_, cl[None] + n_ * .0001])), [(i, (i + 1) % 20, 20) for i in range(20)], me_)
        if not wet: continue
        # tear line: a thin wet rim where the lower lid meets the ball; inner corner
        A_ = lid(d, sd, 0)[:, 0]; ce = d.head(c); P = spline(A_, 40); dr = unit(P - ce); T = ce + dr * rad * 1.012; mw = M('tear', rough=.03, color=(.30, .16, .12), spec=.6); mw.set(Alpha=.45, Coat_Weight=1., Coat_Roughness=.01); tubes('tear', [T[2:-2]], .00042, mw, 3)
        a = lid(d, sd, 1)[0, 0]; b = A_[0]; ic = (a + b) / 2; x_ = d.headn([1 if sd == 'l' else -1, 0, 0]); ic = ce + unit(ic - ce) * rad * 1.0 - x_ * .0004; th, ph = np.meshgrid(np.linspace(0, np.pi, 13), np.linspace(0, 2 * np.pi, 20, endpoint=False), indexing='ij'); E = np.stack([np.sin(th) * np.cos(ph) * .0026, np.cos(th) * .0020, np.sin(th) * np.sin(ph) * .0018], -1).reshape(-1, 3); mc = M('carun', rough=.22, color=(.42, .15, .115), spec=.6); mc.set(Subsurface_Weight=.4, Subsurface_Scale=.003, Coat_Weight=.6, Coat_Roughness=.05); mesh('carun', ic + d.headn(E), np.array([(i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j) for i in range(12) for j in range(20)]), mc)
def hair_mask(p, low=0.):
    """region of the hair on a head with a short cut, 0..1"""
    ax, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; an = np.arctan2(ax, z - .035); hl = np.interp(an, [0, .35, .62, .80, .95, 1.10, 1.35, 1.6, 1.9, 2.3, 3.15], [1.663, 1.662, 1.655, 1.640, 1.622, 1.598, 1.566, 1.584, 1.566, 1.541, 1.528]); return y - hl
def crop(d, n=26000, top=.022, side=.007, below=None, seed=3, rad=.000050, mess=.35, part=0., mel=.97, flat=.40, lift=1., clump=.72, fringe=0., lock=30, band=None):
    """short-cut black hair. top, side = length; below = canonical height over which nothing is drawn (under a hat); flat = share of hairs lying close to the head, fringe = extra length falling onto the forehead"""
    p = d.p0; h = hair_mask(p) + .003 * fbm(p, 60, 3, 8); ear = d.mask('ears'); dens = ss(h, -.001, .010) * (1 - ss(ear, .2, .5) * (np.hypot(np.abs(p[:, 0]) - .078, p[:, 1] - 1.585) < .040)); dens *= d.W_head if hasattr(d, 'W_head') else 1.
    if below is not None: dens = dens * (p[:, 1] < below)
    R = scatter(d, dens, n, seed); r = R['r']; q = R['p0']; hq = hair_mask(q); up = ss(q[:, 1], 1.632, 1.668); low = r.random(n) < flat; L = (side + (top - side) * up) * np.clip(.35 + hq / .030, .35, 1) * r.uniform(.7, 1.12, n) * d.k * np.where(low, .8, 1.); fz = ss(q[:, 2], .045, .085) * ss(.055 - np.abs(q[:, 0]), 0, .02); L = L * (1 + fringe * fz * (.3 + 1.2 * np.clip(.5 + fbm(q * [1, .2, .2], 60, 2, seed + 21), 0, 1))); c0 = np.array([.006, 1.700, .020]); fl = q - c0; fl[:, 1] = -np.abs(fl[:, 1]) - .015; fw = np.stack([np.sign(part or 1) * (.45 + .5 * abs(part)) * np.ones(n), -.15 * np.ones(n), np.ones(n)], 1); T = unit(fl) * (1 - .75 * up)[:, None] + unit(fw) * (.75 * up * ss(q[:, 2], -.02, .05))[:, None]; w = np.stack([fbm(q, 38, 2, seed + i) for i in range(3)], 1); T = T + w * mess * (.4 + up)[:, None]; D = unit(T - R['N'] * (T * R['N']).sum(1, keepdims=True)); cl = cKDTree(q[r.choice(n, max(n // lock, 1), replace=False)]); _, ci = cl.query(q); cu = r.uniform(.6, 1.5, ci.max() + 1)[ci]; Q = strand(R, D, L, np.where(low, .10, np.interp(up, [0, 1], [.50, .95]) * cu * lift * (1 if band is None else 1 - .85 * np.exp(-((q[:, 2] - band) / .016) ** 2))) * r.uniform(.85, 1.15, n), np.where(low, .3, .55), 7, .10); Q = _hug(d, Q, .0006); t = np.linspace(0, 1, 7)[None, :, None]; Q = Q - np.array([0, 1., 0]) * (t ** 2.2) * (L * .22 * up)[:, None, None]; Q[~low] = _clump(Q, np.where(low, ci.max() + 1, ci), clump)[~low]; return Q, rad * r.uniform(.8, 1.25, n)
def _clump(Q, ci, k):
    """tips of neighbouring hairs lean together"""
    o = np.argsort(ci); u, st = np.unique(ci[o], return_index=True); m = np.add.reduceat(Q[o], st, 0) / np.diff(np.r_[st, len(ci)])[:, None, None]; mm = np.zeros((ci.max() + 1, *Q.shape[1:])); mm[u] = m; t = (np.linspace(0, 1, Q.shape[1]) ** 1.5 * k)[None, :, None]; root = Q[:, :1]; tgt = mm[ci]; return Q * (1 - t) + tgt * t
def bob(d, n=30000, y_end=1.512, seed=9, rad=.000060, under=1.655, wave=.0022, tuck=.55):
    """a woman's short hair of the time: parted, falling from under a cap to the jaw, tucked behind the ear, tips turned in"""
    k = d.k; p = d.p0; ear = d.mask('ears'); h = hair_mask(p) + .002 * fbm(p, 60, 3, 8); dens = ss(h, -.001, .008) * (1 - ss(ear, .2, .5)) * (p[:, 1] < under) * (p[:, 1] > 1.555); R = scatter(d, dens, n, seed); r = R['r']; q = R['p0']; rest = d.rest; rn = qnormals(rest, d.f); kd = cKDTree(rest); inv = np.linalg.inv(np.vstack([d.M[d.hi], [0, 0, 0, 1]]))[:3]; P = R['P'] @ inv[:, :3].T + inv[:, 3]; lay = r.beta(1.2, 1.6, n); K = 15; ye = d.eye[1] + (y_end - 1.5944) * k + .010 * k * r.normal(0, 1, n) * .7 + .012 * k * ss(q[:, 2], .0, .07); cid = np.clip(((np.arctan2(q[:, 0], q[:, 2] - .02) + np.pi) * 26 + 3 * vnoise(q, 40, 4)).astype(int), 0, 400); ph = r.uniform(0, 6.3, 401)[cid]; am = r.uniform(.5, 1.4, 401)[cid]; pts = [P.copy()]; L = np.maximum(P[:, 1] - ye, .02) * 1.12; front = ss(q[:, 2], .030, .075); X = P.copy(); V = np.tile([0., -.4, 0.], (n, 1)); V[:, 2] -= .55 * front + .25; V = V + R['r'].normal(0, .05, (n, 3))
    for j in range(1, K):
        t = j / (K - 1); st = L / (K - 1); D = V * (1 - ss(t, .05, .45)) + np.stack([0 * t + np.zeros(n), -np.ones(n), -tuck * front * (1 - ss(t, .3, .7)) * .9], 1) * (.25 + t); D[:, 2] += .10 * ss(t, .6, 1.) * front; side = np.sign(X[:, 0]); D[:, 0] -= side * .55 * ss(t, .74, 1.); D = unit(D); X = X + D * st[:, None]; dd, i = kd.query(X); sgn = ((X - rest[i]) * rn[i]).sum(1); cy = d.eye[1] + d.capy * k; want = (.0012 + .0022 * lay + (.0030 + .0115 * lay) * ss(cy + .004 - X[:, 1], 0, .030)) * k; X = X + rn[i] * np.maximum(want - sgn, 0)[:, None] * (dd < .05)[:, None]; w = wave * k * am * np.sin(ph + t * 9.5) * ss(t, .2, .8); pts.append(X + np.stack([side * w * .6, 0 * w, w], 1))
    Q = np.stack(pts, 1); Q = _clump(Q, cid, .42); Q = d.head(Q.reshape(-1, 3)).reshape(Q.shape); return Q, rad * r.uniform(.8, 1.25, n)
def loose(d, roots, n=26, seed=4, L=.075, rad=.000045, side=1):
    """a few single hairs that escaped: roots = canonical points"""
    r = np.random.default_rng(seed); o = []; kd = cKDTree(d.p0)
    for i, a in enumerate(roots):
        _, j = kd.query(np.asarray(a, float)); P0 = d.fv2[j]; N = d.fn[j]; ln = L * r.uniform(.6, 1.2); b = unit(np.array([side * r.uniform(-.2, .5), -1., r.uniform(-.1, .45)])); t = np.linspace(0, 1, 12)[None, :, None]; m = n // len(roots) + 1; of = r.normal(0, .0011, (m, 1, 3)); cv = N * r.uniform(.010, .020); w = unit(np.cross(b, N)) * r.uniform(-.012, .012); o.append(P0 + of + ln * r.uniform(.7, 1.1, (m, 1, 1)) * t * b + cv * np.sin(t * np.pi * .8) + w * t ** 2 + r.normal(0, .004, (m, 1, 3)) * t ** 1.5)
    Q = _hug(d, np.concatenate(o), .0006); return strands('loose', Q, rad, hair_mat('loose', .97, .2, .25), .5)
def mouth(d):
    """teeth, tongue and the dark of an open mouth. One calm row of upper teeth: a curved band with shallow notches, hung just behind the inner edge of the upper lip. No lower teeth: at the size of a stamp they read as a grimace"""
    p = d.p0; inv = lambda x: (x - d.M[d.hi][:, 3]) @ d.M[d.hi][:, :3]; q = (np.abs(p[:, 0]) < .0018) & (p[:, 2] > .1430) & (p[:, 2] < .1505); H, L = inv(d.fv2[q & (p[:, 1] > 1.5196) & (p[:, 1] < 1.5235)]), inv(d.fv2[q & (p[:, 1] < 1.5192) & (p[:, 1] > 1.5160)])      # d.p0 is the shared base head: the two lips meet at y 1.5194 on every face
    u, l = H[np.argmin(H[:, 1])].copy(), L[np.argmax(L[:, 1])].copy(); gap = u[1] - l[1]; k = d.k; print('mouth', d.who, d.mood, 'gap mm', round(gap * 1000, 1), 'lip', u.round(4), l.round(4), flush=True)
    if gap < .0012: return
    edge = max(l[1] + .0016 * k, u[1] - .0074 * k) if d.mood == 'relief' else u[1] - min(.0056 * k, gap * .44); z0 = u[2] - .0020 * k; hgt = .0125 * k; th = np.linspace(-1.40, 1.40, 281); A_, Z = .0252 * k, .034 * k; px, pz = A_ * np.sin(th), Z * (np.cos(th) - 1); c = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(pz)))]; a = np.abs(c - c[len(c) // 2]); W = np.cumsum([0, .0086, .0067, .0076, .0069, .0069, .0100, .0100, .0100]) * k; i = np.clip(np.searchsorted(W, a, 'right') - 1, 0, 7); t = np.clip((a - W[i]) / (W[i + 1] - W[i]) * 2 - 1, -1, 1); e_ = 1 - np.abs(t); m_ = np.where((i == 0) & (t < 0), 1., 1.)
    out = (.00085 * (1 - np.abs(t) ** 3.2) - .00050 * np.exp(-(e_ / .09) ** 2)) * k; low = (.00085 * np.abs(t) ** 4 + np.array([0, .0006, .0001, .0007, .0010, .0014, .0018, .002])[i]) * k; nx, nz = np.sin(th) / A_, np.cos(th) / Z; nl = np.hypot(nx, nz); nx, nz = nx / nl, nz / nl; V = []
    for r, dep in ((-.02, -.0042), (.0, -.0016), (.035, -.0004), (.12, .0001), (.28, .0003), (.48, .0002), (.70, -.0003), (.90, -.0010), (1.05, -.0022)): o = out * (np.clip(r / .12, 0, 1) if r < .12 else 1) + dep * k; V.append(np.stack([px + nx * o, edge + low * (1 - np.clip(r, 0, 1)) + r * hgt, z0 + pz + nz * o], 1))
    n = len(th); F = np.array([(q * n + j, q * n + j + 1, (q + 1) * n + j + 1, (q + 1) * n + j) for q in range(len(V) - 1) for j in range(n - 1)]); mt = M('teeth', rough=.22, spec=.45); mt.set(Base_Color=mt.mix(mt.ramp(mt.noise(130, 3), .3, .7), lin(168, 150, 118), lin(190, 174, 142)), Subsurface_Weight=.25, Subsurface_Scale=.0015, Coat_Weight=.35, Coat_Roughness=.10); g = M('gum', rough=.3, color=lin(128, 60, 54), spec=.5); dark = M('throat', rough=.9, color=(.030, .008, .006)); mesh('teeth', d.head(np.concatenate(V)), F, mt)
    w_, h_ = np.meshgrid(np.linspace(0, 2 * np.pi, 20, endpoint=False), np.linspace(0, np.pi, 12), indexing='xy'); e = np.stack([np.sin(h_) * np.cos(w_), np.cos(h_), np.sin(h_) * np.sin(w_)], -1).reshape(-1, 3); f = np.array([(i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j) for i in range(11) for j in range(20)]); mesh('tongue', d.head(np.array([0, l[1] - .0040 * k, l[2] - .028 * k]) + e * [.0190 * k, .0070 * k, .021 * k]), f, g)
    mesh('throat', d.head(np.array([0, (u[1] + l[1]) / 2, l[2] - .046 * k]) + e * [.030 * k, (.026 + gap) * k, .010 * k]), f, dark)
def sweat(d, n=70, seed=5):
    """drops of sweat on the forehead, the temples and beside the nose"""
    p = d.p0; ax = np.abs(p[:, 0]); dens = (ss(p[:, 1], 1.622, 1.632) * ss(1.655 - p[:, 1], 0, .008) * ss(p[:, 2], .06, .09) + 1.2 * np.exp(-((ax - .062) / .010) ** 2 - ((p[:, 1] - 1.605) / .020) ** 2) + .8 * np.exp(-((ax - .020) / .006) ** 2 - ((p[:, 1] - 1.570) / .012) ** 2 - ((p[:, 2] - .135) / .02) ** 2) + .4 * np.exp(-((ax - .010) / .008) ** 2 - ((p[:, 1] - 1.546) / .004) ** 2)) * (d.fn[:, 2] > -.2); R = scatter(d, dens, n, seed); r = R['r']; m = M('drop', rough=.05, color=lin(178, 128, 96), spec=.8); m.set(Coat_Weight=1., Coat_Roughness=.02, Subsurface_Weight=.4, Subsurface_Scale=.003); th, ph = np.meshgrid(np.linspace(0, np.pi, 8), np.linspace(0, 2 * np.pi, 10, endpoint=False), indexing='ij'); E = np.stack([np.sin(th) * np.cos(ph), np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3); f = np.array([(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(7) for j in range(10)]); S = r.uniform(.0004, .0011, n) ** 1.; V = []
    for P, N, s in zip(R['P'], R['N'], S): dn = np.array([0, -1., 0]); dn = unit(dn - N * (dn @ N)); x = np.cross(N, dn); V.append(P + (E[:, :1] * x * .9 + E[:, 1:2] * dn * (1.25 + .5 * (E[:, 1:2] < 0)) + E[:, 2:] * N * .55) * s * d.k)
    mesh('drops', np.concatenate(V), (f[None] + np.arange(n)[:, None, None] * len(E)).reshape(-1, 4), m)
