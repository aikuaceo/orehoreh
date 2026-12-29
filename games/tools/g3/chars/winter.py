"""Winter clothes for any companion, without touching his builder: the jacket becomes a lined parka (longer, thicker, toggles, big pockets), with a fur collar, a hood on the back, fur cuffs, gloves, ear warmers under the helmet and a little snow on everything that faces the sky.

    ./run.sh winter.py seoyun [--fast] [--dry]        the five Koreans and the ten from abroad  ->  g3/assets/chars/ally/<name>_w.json + .webp   (picture: art/g3hero/out/<name>_w.jpg)
    from winter import dress                            b = dress(builder, 'tefera_w'); b.finish(out='allies/tefera_w')

Colour code: our side wears smooth green, grey or blue parkas with CREAM fur. Quilted brown coats with dark fur belong to the other side (boss.py), so friend and foe stay apart in the snow."""
import ally as A
from ally import *
FUR, GLOVE, SNOW = '#e2d3b2', '#6d5239', '#f1f5fc'

class WPaint(APaint):
    snow, glove, snowy = .9, GLOVE, ('top', 'helmet', 'cap', 'beret', 'slouch', 'hood', 'knit', 'radio', 'panel', 'sack', 'crate', 'fcollar', 'mat')
    def funcs(s):
        def wrap(f):
            def g(c, **kw):
                r = f(c, **kw)
                if c.part.name not in s.snowy: return r
                rgb, al = r if isinstance(r, tuple) else (r, None); m = ss(.60, .90, c.n[:, 1] + (noise(c.p, 24.) - .5) * .85 + (noise(c.p + 3., 60.) - .5) * .35) * s.snow; m = m * ss(.10, .14, np.abs(c.p[:, 0])) if c.part.name == 'top' else m; rgb = over(rgb, hexc(SNOW), m); return rgb if al is None else (rgb, al)
            return g
        return {k: wrap(f) for k, f in super().funcs().items()}
    def p_glove(s, c): b, d, l = tones(s.glove); return cloth_col(c, b, d, l, (1., 1.), 1., .07)

def parka_fx(b, col, toggles=(.30, .47, .64), pockets=True):
    """painted front of the parka: covered zip with wooden toggles, two big pockets, stitched hem"""
    B, D, L = tones(col)
    def f(c, rgb):
        x, y = c.p[:, 0], c.p[:, 1]; aa = c.px * 1.3; fr = (c.n[:, 2] > .05) * 1.; h = c.t * c.part.size[1]
        rgb = over(rgb, D, ss(.030, .0, np.abs(x - .044)) * fr * .30); rgb = over(rgb, INK, lk(x - .038, .0034, aa) * fr * .9); rgb = over(rgb, L, lk(x - .030, .0026, aa) * fr * .7); rgb = over(rgb, INK, lk(x + .040, .0020, aa) * fr * .45)
        for ty in toggles: cy = b.Y(ty); d = bx(x, y, .004, cy, .030, .0062, .005); rgb = over(rgb, INK, fk(d - .0032, aa) * fr); rgb = over(rgb, hexc('#d9b27c'), fk(d, aa) * fr); rgb = over(rgb, hexc('#8a5f38'), lk(x - .004, .006, aa) * fk(d, aa) * fr)
        if pockets:
            for g in (1, -1): cx, cy = g * .100, b.Y(-.10); d = bx(x, y, cx, cy, .048, .050, .010); rgb = over(rgb, INK, lk(d, .0030, aa) * fr * .85); fl = bx(x, y, cx, cy + .034, .052, .020, .006); rgb = over(rgb, B * 1.03, fk(fl, aa) * fr); rgb = over(rgb, INK, lk(fl, .0030, aa) * fr * .85); rgb = over(rgb, L, lk(y - cy - .050, .0028, aa) * fk(fl, aa) * fr * .8); rgb = over(rgb, hexc('#d9b27c'), fk(ci(x, y, cx, cy + .024, .0060), aa) * fr)
        rgb = over(rgb, D, ss(.050, .0, h) * .35); rgb = over(rgb, INK, lk(h - .022, .0022, aa) * .55); return over(rgb, INK * .8, fk(h - .005, aa) * .85)
    return f

def quilted(fx, w=.050, on=lambda c, rgb: 1.):
    """thin stitched lozenges over another painter: the padded cotton of Dalgu"""
    def f(c, rgb):
        rgb = fx(c, rgb) if fx else rgb; u = np.arctan2(c.p[:, 0], c.p[:, 2] + .02) * .17 if c.part.name == 'top' else c.s * c.part.size[0]; v = c.p[:, 1] if c.part.name == 'top' else c.t * c.part.size[1]; aa = c.px * 1.4; k = on(c, rgb)
        for g in (1, -1): d = (((u * 1.15 + g * v) / w) % 1 - .5) * w; rgb = over(rgb, rgb * .74, lk(d, .0028, aa) * .62 * k); rgb = over(rgb, rgb * .90, ss(.016, .0, np.abs(d)) * .45 * k); rgb = over(rgb, np.minimum(1, rgb * 1.06 + .02), ss(w * .30, w * .5, np.abs(d)) * .5 * k)
        return rgb
    return f

def fur_collar(b, col=FUR, k=.88, C=19, gap=34, lift=0.):
    """fur edge of the hood: stands round the nape, opens in front and lies on the shoulders"""
    sk = b.sk; a = np.radians(np.linspace(gap, 360 - gap, C)); dg = np.degrees(a); d0 = np.minimum(dg, 360 - dg); nz = sk.p('neck_01')[2]; yn = b.N; zz = np.where(np.arange(C) % 2, 1, -1); ff = ss(110, 25, d0); R_ = []
    for j, (rr, dy, zg) in enumerate(((.082, .030, 0), (.108, .062, .004), (.146, .058, .008), (.172, .016, .008), (.158, -.034, .005))):
        q = (rr + zz * zg * (1 if j % 2 else -1)) * k + lift; yy = yn + dy * k - ff * (.026 + .050 * ss(0, 1, j / 3)); p = np.stack([np.sin(a) * q * 1.10, yy + zz * zg * .6, nz + .004 + np.cos(a) * q * (1.02 - .04 * ff)], 1); u = ss(2.2, 3.8, j) * ss(150, 50, d0)
        for m in range(C):
            if u[m] > 0: pt = b.top.at(np.arctan2(p[m, 0], p[m, 2] - nz), min(p[m, 1], b.N - .01), .014 + (.022 if j == 3 else 0.)); p[m] = mix(p[m], [mix(p[m, 0], pt[0], .6), p[m, 1], pt[2]], u[m])
        R_.append(p)
    return b.a.add(P_('fcollar', np.array(R_), lambda v: sk.wt(v, 10, keep=('spine', 'neck', 'clavicle')), 'fur', False, 1.1, auto=np.array([0, yn - .02, nz]), col=col, tuft=(.032, .046), dk=.74, li=.5))

def fur_cuffs(b, col=FUR, k=1.):
    k = b.sk.k['arms'] * k; R_ = [(u, x * k, y * k, z * k, 0.) for u, x, y, z in ((1.62, .044, .050, .046), (1.64, .056, .062, .058), (1.74, .062, .069, .064), (1.84, .057, .064, .059), (1.86, .036, .042, .038))]; C = 10; G_, path, *_ = sleeve(b.sk, 'fcuff', R_, C); zz = np.where(np.arange(C) % 2, 1, -1)[None, :, None] * np.array([0, .05, .07, .06, 0, 0, 0])[:len(G_), None, None]; G_ = G_ + (G_ - path[:, None]) * zz; S, E, H_ = arm_path(b.sk); W = lambda v: b.sk.along(v, ['lowerarm_l', 'lowerarm_twist_01_l'], [E, mix(E, H_, .45), H_], .045); p = b.a.add(P_('fcuff_l', G_, W, 'fur', True, 1., auto=path, col=col, tuft=(.030, .040), dk=.74, li=.5)); b.a.add(p.mirror('fcuff_r', b.sk))

def ear_warmers(b, col=FUR):
    for g in (1, -1): b.a.add(skull_lock(b.H, b.sk, f'earw{g}', [(88 * g, .66, .036), (89 * g, .53, .056), (86 * g, .38, .054), (80 * g, .26, .036)], [.036, .056, .054, .016], [.014, .022, .020, .008], 'head', 7, 'fur', .8, 7, 2.6, col=col, tuft=(.026, .036), dk=.74, li=.5))

def ear_muffs(b, col=FUR):
    """round fur pads over the ears"""
    H = b.H; ax = lambda g: unit(H.world(np.array([g * 1., .45, -.07])) - H.world(np.array([0., .45, -.07])))
    for g in (1, -1): b.lathe(f'muff{g}', [(-.016, 0), (-.012, .036), (.006, .050), (.022, .046), (.034, .026), (.036, 0)], 'head', col, H.world(np.array([g * .375, .445, -.055])), ax(g), 9, paint='fur', dens=.9, tuft=(.026, .030), dk=.74, li=.5)

def hood(b, col, top=.955, length=.235, w=1., deep=1.):
    """the hood hangs down the back like a soft pouch; its open edge disappears under the fur collar"""
    ph = np.linspace(-1, 1, 9); R = []; yt = float(b.Y(top))
    for t, sp, d in ((0., 44, .020), (.12, 52, .046), (.34, 56, .070), (.60, 52, .076), (.82, 40, .058), (.95, 24, .030), (1., 10, .004)):
        th = np.pi + np.radians(sp * w) * ph; k = np.cos(ph * np.pi / 2) ** .7; q = np.stack([b.top.at(a_, yt - length * t + .018 * (abs(p_) ** 2) * (t > .5), .003 + d * deep * k_ * b.sk.k['trunk']) for a_, p_, k_ in zip(th, ph, k)]); R.append(q)
    def f(c, rgb): B, D, L = tones(col); w_ = c.part.size[0]; rgb = over(rgb, D, ss(.50, .0, np.abs(c.s - .5) * w_ / .02) * .55); rgb = over(rgb, D, ss(.75, 1., np.abs(c.s - .5) * 2) * .5); return over(rgb, D, ss(.16, .0, np.minimum(c.t, 1 - c.t)) * .45)
    p = P_('hood', np.array(R), lambda v: b.sk.wt(v, 8, keep=('spine', 'clavicle')), 'cloth', False, 1., auto=np.array([0, yt - length * .5, float(b.top.at(np.pi, yt - length * .5, -.05)[2])]), col=col, fx=f, folds=[((.20, .30), (.36, .46), (.48, .44)), ((.80, .30), (.64, .46), (.52, .44)), ((.28, .62), (.40, .74), (.50, .72))], fw=(.002, .012, .003)); return b.a.add(p)

def knit_cap(b, col='#f3ecdb', k=1., y=.705, tilt=.14):
    """hand knitted wool cap with a ribbed edge and one blue stripe"""
    def f(c, rgb): q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); e = q[:, 1] - tilt * q[:, 2]; aa = c.px / b.H.H * 1.3; B, D, L = tones(col, .62, .3); rib = np.cos(a * 30) * .5 + .5; low = fk(e - (y + .100), aa * 2); rgb = over(rgb, D, (1 - rib) * (.50 * low + .16 * (1 - low)) * ss(1.14, 1.0, q[:, 1])); st = np.sin(e * 330) * .5 + .5; rgb = over(rgb, D, st * .14 * (1 - low)); rgb = over(rgb, INK, lk(e - (y + .102), .0060, aa) * .55); return over(rgb, hexc('#6a8fc6'), lk(e - (y + .185), .034, aa) * .92)
    return b.hat('knit', [(y + .012, .385 * k, .425 * k, .445 * k), (y - .010, .418 * k, .462 * k, .482 * k), (y + .050, .428 * k, .470 * k, .492 * k), (y + .102, .420 * k, .460 * k, .484 * k), (y + .210, .412 * k, .446 * k, .474 * k), (y + .310, .356 * k, .382 * k, .412 * k, 2.05), (y + .395, .240 * k, .256 * k, .284 * k, 2.), (y + .440, .095 * k, .10 * k, .115 * k, 2.), (y + .446, 0, 0, 0)], 'cloth', 18, tilt, f, 1.1, -.010, col=col, br=.04)

def dress(build, name=None, fur=FUR, glove=GLOVE, col=None, fx=None, thick=.017, hem=-.40, collar=True, back=True, ears=True, snow=.9, drop=(), more=None, sleeve_fx=None, leg_fx=None, collars=False):
    """run a builder with winter cloth. back = hood on the back (leave out under a pack), drop = names of parts to leave out, more(b) = extras; fx(b, col, builder's own painter) -> painter of the coat"""
    K = ('coat', 'sleeves', 'forearms', 'hands', 'trousers', 'shaft', 'shirtcollar', 'standcollar'); O = {k: getattr(Body, k) for k in K}; ab = A.armband; tone = {}
    def coat(s, name_, rows, c0, C=18, dens=1., fx=None, folds=True, **m):
        if name_ != 'top': return O['coat'](s, name_, rows, c0, C, dens, fx, folds, **m)
        cc = col or c0; tone['c'] = cc; t = np.array([r[0] for r in rows]); R = np.array([r[1:] for r in rows]); at = lambda x: np.array([np.interp(x, t, R[:, j]) for j in range(3)]); T_ = [(hem, .030), (hem * .70, .022), (hem * .38, .010), (-.03, .002), (.08, -.004), (.17, -.007), (.29, .003), (.45, .006), (.61, .002)]; new = [(x, *(at(x) + thick + e)) for x, e in T_]
        return O['coat'](s, name_, new, cc, C, dens * .96, (win_fx or (lambda b, c, f: parka_fx(b, c)))(s, cc, fx), folds, **{**m, 'neck': m.get('neck', .064) + .008})
    win_fx = fx
    def sleeves(s, c0, r=1., end=1.88, C=11, **m): m = {k: v for k, v in m.items() if k not in ('roll', 'cuff', 'drop')}; k = max(r, .98) * 1.18; p = O['sleeves'](s, col or c0, k, 1.80, C=10, puff=.004, **{**m, **(dict(fx=sleeve_fx(s, c0)) if sleeve_fx else {})}); fur_cuffs(s, fur, k * .94); return p
    def hands(s, level='mid', dens=1.1):
        O['hands'](s, level, dens * .8)
        for p in s.a.parts:
            if p.name in ('hand_l', 'hand_r'): p.name = p.name.replace('hand', 'glove'); p.paint = 'glove'; p.rect_of = p.rect_of and 'glove_l'
    def trousers(s, c0, r=1., end=1.60, bag=0., **m):
        if 1.55 < end < 1.67: end, m['gather'] = 1.49, .64
        return O['trousers'](s, c0, r * 1.10, end, bag=bag + .008, **{**m, **(dict(fx=leg_fx) if leg_fx else {})})
    def shaft(s, c0, a=1.46, b_=1.98, r=1., **m): return O['shaft'](s, c0, *((1.465, b_, r * .92) if 1.40 < a < 1.44 else (a, b_, r)), **m)      # the leggings slip under the bulge of the trousers
    N = dict(shaft=shaft, coat=coat, sleeves=sleeves, hands=hands, trousers=trousers, forearms=lambda s, *a, **k: None); N.update({} if collars else dict(shirtcollar=lambda s, *a, **k: None, standcollar=lambda s, *a, **k: None))
    try:
        for k, f in N.items(): setattr(Body, k, f)
        A.armband = lambda b, text='의', side='l', **k: ab(b, text, side, **{**k, 'r': k.get('r', 1.02) * 1.17}); b = build()
    finally:
        for k, f in O.items(): setattr(Body, k, f)
        A.armband = ab
    b.a.parts = [p for p in b.a.parts if p.name not in drop]
    if collar: fur_collar(b, fur)
    if back: hood(b, tone['c'])
    if ears: ear_warmers(b, fur)
    if more: more(b)
    b.name = name or b.name + '_w'; b.Paint = type('WP', (WPaint,), dict(snow=snow, glove=glove)); return b

# ------------------------------------------------------------------ the five Koreans
def vest_fx(b, c, own):
    """Dalgu: the vest gets a fur edge, the cotton below it is padded"""
    def on(cc, rgb): return ss(.62, .74, rgb.mean(1))
    q = quilted(own, .072, on)
    def f(cc, rgb):
        rgb = q(cc, rgb); x, y = cc.p[:, 0], cc.p[:, 1]; th = np.degrees(np.abs(np.arctan2(x, cc.p[:, 2]))); edge = pch([-.2, .1, .5, .85, 1.1], [30, 26, 24, 34, 70], np.clip(b.T(y), -.2, 1.1)); d = (edge - th) * .0026 + (noise(cc.p, 90.) - .5) * .012; aa = cc.px * 1.5; B, D, L = tones(FUR, .5, .3); w = fk(np.abs(d + .004) - .020, aa); rgb = over(rgb, INK, fk(np.abs(d + .004) - .0235, aa) * .9); return over(rgb, mix(mix(D, B, .75), L, ss(.30, .70, noise(cc.p * [1, .45, 1] + 5., 120.))[:, None]), w)
    return f
def w_dalgu():
    def more(b): scarf(b, '#6d9ccd', .092, .056, side=-22, lift=.012); ear_muffs(b)
    return dress(A.dalgu, 'dalgu_w', fx=vest_fx, collar=False, back=False, ears=False, thick=.014, hem=-.30, more=more, sleeve_fx=lambda b, c: quilted(None, .072), leg_fx=quilted(None, .080), glove='#8a6a48')
def w_seoyun(): return dress(A.seoyun, 'seoyun_w', drop=('ncap',), ears=False, more=lambda b: knit_cap(b))
def w_haneul(): return dress(A.haneul, 'haneul_w', ears=False, more=ear_muffs)
def w_museon(): return dress(A.museon, 'museon_w', back=False)
def w_bau(): return dress(A.bau, 'bau_w')
def guests():
    """the ten companions from abroad (builders: tools/g3/chars_more/allies.py) in the same parka; beret and bush hat stay, they are how the player knows the man"""
    sys.path.append(GAMES + '/tools/g3/chars_more'); from allies import A as G_; o = dict(marcel=dict(back=False, ears=False), thomas=dict(ears=False), jack=dict(ears=False)); return {k: (lambda f=f, k=k: dress(f, k + '_w', **o.get(k, {}))) for k, f in G_.items()}
WIN = dict(dalgu=w_dalgu, seoyun=w_seoyun, haneul=w_haneul, museon=w_museon, bau=w_bau)
if __name__ == '__main__':
    L_ = [x for x in sys.argv[1:] if not x.startswith('-')]; WIN.update(guests() if set(L_) - set(WIN) else {})
    for n in L_: WIN[n]().finish(fast='--fast' in sys.argv, out=None if '--dry' in sys.argv else f'ally/{n}_w')
