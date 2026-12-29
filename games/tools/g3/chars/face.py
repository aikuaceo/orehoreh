"""Painted faces. All measures in head units (chin 0, crown 1), x to the person's left. Every eye is drawn once and mirrored."""
from head import *
from kit import _L, _fp, _ip, _up, _cf
_HR = np.random.default_rng(5).random((64, 64))
def hair_noise(x, y):
    """soft value noise 0..1 in two directions (hair strokes of a moustache)"""
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a, b: _HR[(i + a) & 63, (j + b) & 63]; return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v
SKIN = hexc('#f3c9a4'); SKIN_SH = hexc('#d1906f'); LINE = hexc('#3a1f1d')
class Face:
    D = dict(skin='#f2caa6', shade='#cf8f70', blush=.10, brow='#17131a', brow_w=.0275, brow_in=(.056, .508), brow_mid=(.158, .543), brow_out=(.246, .522), eye_c=(.143, .4560), eye_w=.0685, up=(.4505, .4815, .4685), lo=(.4335,), iris='#3a2418', iris2='#8c5d3a', iris_r=(.0345, .0385), lash=.0140, wing=.011, lid=.0120, mouth_w=.056, mouth_y=.193, mouth='#8c4a43', lip=.10, nose_y=.272, stubble=0., wrinkle=0., scar=None, open_=1., grin=0., beard=None, mouth_k=1., stache=0.)
    def __init__(s, **k): s.o = {**s.D, **k}
    def eye(s, rgb, X, Y, aa, close=0., angry=0., smile=0., wide=0.):
        """X already mirrored: + = outer side"""
        o = s.o; cx, cy = o['eye_c']; w = o['eye_w']; yi, yp, yo = o['up']; yl = o['lo'][0]; op = o['open_'] * (1 + wide * .16) * (1 - close); base = cy - .012 + smile * .008; up = lambda y: base + (y - base) * op; yi2, yp2, yo2 = up(yi) - .000, up(yp) - .006 * angry * (1 - close), up(yo); lo = base + (yl - base) * (1 - .55 * smile) * (1 - close * .75); xi, xo = cx - w, cx + w
        if smile and close: yp2 = base + .012; yi2 = base - .006; yo2 = base - .008; lo = base
        U = np.array([(xi - .004, yi2 - .010 * (1 - close)), (xi + .012, mix(yi2, yp2, .52)), (cx - .012, yp2), (cx + .030, yp2 - .0035 * (1 - close)), (xo - .008, mix(yo2, yp2, .12)), (xo + .004, yo2 - .014 * (1 - close))]); L = np.array([(xi - .004, yi2 - .010 * (1 - close)), (xi + .022, lo + .002), (cx + .012, lo - .003), (xo - .018, lo + .004), (xo + .004, yo2 - .014 * (1 - close))])
        if close < .8:
            sh = np.r_[catmull(U, 24), catmull(L, 24)[::-1]]; inside_ = area2(X, Y, sh, aa, smooth=False); du, _, _ = poly2(X, Y, U); white = mix(hexc('#f7f1ea'), hexc('#a99fae'), np.clip(1 - du / .030, 0, 1)[:, None] ** 1.3); rgb = rgb + (white - rgb) * inside_[:, None]
            ir, iy = o['iris_r']; ix, iyc = cx + .002, base + .0145 + .003 * wide; e = np.hypot((X - ix) / ir, (Y - iyc) / iy); a2 = aa / ir; k = np.clip((1 - e) / a2 + .5, 0, 1) * inside_; t = np.clip((iyc - Y) / iy * .5 + .5, 0, 1); col = mix(lin(hexc(o['iris'])) * .55, lin(hexc(o['iris2'])), (t ** 1.7)[:, None]); col = srgb(col); rim = ss(.70, .94, e)[:, None]; col = mix(col, hexc('#120c10'), rim * .92); pu = np.clip((.40 - e) / a2 + .5, 0, 1)[:, None]; col = mix(col, hexc('#0b070a'), pu); shd = np.clip(1 - du / .022, 0, 1)[:, None]; col = mix(col, hexc('#0d090d'), shd * .75); rgb = rgb + (col - rgb) * k[:, None]
            g = np.clip((1 - np.hypot((X - ix + .011) / .0098, (Y - iyc - .0135) / .0118)) / (aa / .0098) + .5, 0, 1) * np.clip(inside_ * 1.2, 0, 1); rgb = over(rgb, hexc('#ffffff'), g); g2 = np.clip((1 - np.hypot((X - ix - .013) / .0052, (Y - iyc + .015) / .0052)) / (aa / .0052) + .5, 0, 1) * inside_; rgb = over(rgb, hexc('#ffe9cf'), g2 * .75)
        lw = o['lash']; UU = np.r_[U, [(xo + o['wing'], yo2 + (.004 if not (smile and close) else -.012) - .010 * (1 - close) * 0)]] if not (close > .8 and not smile) else np.r_[U, [(xo + o['wing'] * .7, yo2 - .010)]]; rgb = over(rgb, hexc('#120c12'), line2(X, Y, UU, [lw * .35, lw * .75, lw * 1.0, lw * 1.12, lw * 1.25, lw * .75, .0015], aa)); rgb = over(rgb, hexc('#5a2f2a'), line2(X, Y, L[1:] if close < .8 else L[2:4], [.002, .004, .0062, .0055], aa) * (.85 if close < .8 else .3))
        C = U[1:5] + np.array([[.000, .4], [.0, 1], [.002, 1.0], [.004, .75]]) * [1, o['lid'] * (1 if close < .8 else 1.6)]; rgb = over(rgb, hexc('#9b5b45'), line2(X, Y, C, [.001, .0045, .0050, .001], aa) * .9); return rgb
    def brow(s, rgb, X, Y, aa, angry=0., smile=0., sad=0.):
        o = s.o; a, b, c = (np.array(o[k], float) for k in ('brow_in', 'brow_mid', 'brow_out')); a = a + [0, -.020 * angry + .006 * smile + .012 * sad]; b = b + [0, -.012 * angry + .010 * smile]; c = c + [0, .002 * angry + .002 * smile - .008 * sad]; m = mix(a, b, .5) + [0, .004]; w = o['brow_w']; k = line2(X, Y, [a, m, b, mix(b, c, .55) + [0, .003], c], [w * .55, w * .95, w, w * .72, .003], aa * 1.4); rgb = over(rgb, hexc(o['brow']), k * .97); h = line2(X, Y, [a + [.0, .010], a + [.030, .018]], [.002, .006, .001], aa); return over(rgb, hexc(o['brow']), h * .6)
    def mouth(s, rgb, X, Y, aa, kind='calm'):
        o = s.o; w, y = o['mouth_w'], o['mouth_y']; c = hexc(o['mouth'])
        if kind == 'calm':
            rgb = over(rgb, mix(hexc(o['skin']), hexc('#c96f62'), .55), area2(X, Y, [(-w * .72, y), (-.014, y + .0105), (0, y + .0085), (.014, y + .0105), (w * .72, y), (0, y - .002)], aa * 2) * o['lip'] * 4); rgb = over(rgb, mix(hexc(o['skin']), hexc('#d07a6b'), .5), area2(X, Y, [(-w * .62, y - .004), (0, y - .003), (w * .62, y - .004), (.022, y - .0225), (-.022, y - .0225)], aa * 2.5) * o['lip'] * 3.4); gr = o['grin']; rgb = over(rgb, c * .62, line2(X, Y, [(-w, y - .001 + gr), (-w * .55, y - .0005 + gr * .15), (0, y + .0015 - gr * .25), (w * .55, y - .0005 + gr * .15), (w, y - .0005 + gr)], np.array([.002, .0060, .0075, .0060, .002]) * o['mouth_k'], aa)); rgb = over(rgb, hexc(o['shade']), line2(X, Y, [(-.030, y - .036), (0, y - .0395), (.030, y - .036)], [.001, .0075, .001], aa * 2) * .65)
        elif kind == 'shout':
            q = [(-w * .74, y + .006), (0, y + .019), (w * .74, y + .006), (w * .55, y - .028), (0, y - .046), (-w * .55, y - .028)]; rgb = over(rgb, hexc('#4a1518'), area2(X, Y, q, aa)); rgb = over(rgb, hexc('#f5ece4'), area2(X, Y, [(-w * .60, y + .008), (0, y + .0165), (w * .60, y + .008), (w * .45, y - .002), (0, y + .003), (-w * .45, y - .002)], aa)); rgb = over(rgb, hexc('#a8423f'), area2(X, Y, [(-w * .38, y - .030), (0, y - .021), (w * .38, y - .030), (0, y - .043)], aa)); rgb = over(rgb, c * .45, line2(X, Y, q + q[:1], .005, aa)); rgb = over(rgb, hexc(o['shade']), line2(X, Y, [(-.030, y - .058), (0, y - .062), (.030, y - .058)], [.001, .009, .001], aa * 2) * .7)
        elif kind == 'smile':
            rgb = over(rgb, c * .62, line2(X, Y, [(-w * 1.04, y + .012), (-w * .6, y + .001), (0, y - .003), (w * .6, y + .001), (w * 1.04, y + .012)], [.004, .0065, .0072, .0065, .004], aa)); rgb = over(rgb, hexc(o['shade']), line2(X, Y, [(-.026, y - .034), (0, y - .037), (.026, y - .034)], [.001, .0075, .001], aa * 2) * .6)
        return rgb
    def skin(s, X, Y, Z, aa, ao=None):
        """base skin with painted shadow shapes, without eyes, brows, mouth"""
        o = s.o; sk, sh = hexc(o['skin']), hexc(o['shade']); A = np.abs(X); rgb = np.tile(sk, (len(X), 1)); fr = ss(.02, .14, Z)
        rgb = over(rgb, sh, ss(.16, -.04, Y) * .35 * ss(.30, .10, Z)); rgb = over(rgb, sh, ss(.02, .30, .33 - Z) * .30 * (Y < .9))      # sides and jaw turn away
        rgb = over(rgb, hexc('#e88f78'), np.exp(-((A - .195) / .075) ** 2 - ((Y - .365) / .040) ** 2) * o['blush'] * 2.2 * fr); rgb = over(rgb, hexc('#fbdcb9'), np.exp(-(X / .10) ** 2 - ((Y - .62) / .07) ** 2) * .5 * fr); rgb = over(rgb, hexc('#fbdcb9'), np.exp(-((A - .16) / .06) ** 2 - ((Y - .395) / .025) ** 2) * .35 * fr)
        rgb = over(rgb, sh, np.exp(-((A - .100) / .045) ** 2 - ((Y - .492) / .020) ** 2) * .50 * fr); rgb = over(rgb, sh, np.exp(-((A - .165) / .08) ** 2 - ((Y - .505) / .012) ** 2) * .28 * fr)      # hollow between brow and eye
        n = area2(X, Y, [(-.012, .475), (-.030, .41), (-.026, .345), (-.044, .300), (-.040, .272), (-.018, .268), (-.013, .30), (-.012, .36), (-.010, .43)], aa * 3.0); rgb = over(rgb, sh, n * .55 * fr); rgb = over(rgb, hexc('#ffe9cf'), line2(X, Y, [(.004, .45), (.006, .38), (.006, .318)], [.002, .010, .016], aa * 3) * .8 * fr)
        u = area2(X, Y, [(-.036, .272), (-.018, .279), (0, .268), (.018, .279), (.036, .272), (.026, .258), (0, .250), (-.026, .258)], aa * 2); rgb = over(rgb, sh * .92, u * .75 * fr)
        for g in (1, -1): rgb = over(rgb, hexc('#6b3027'), line2(X * g, Y, [(.010, .2675), (.020, .271), (.031, .2695)], [.002, .0085, .003], aa * 1.2) * fr); rgb = over(rgb, hexc('#a8634c'), line2(X * g, Y, [(.036, .302), (.046, .288), (.040, .272)], [.001, .005, .001], aa * 1.5) * .7 * fr)
        rgb = over(rgb, sh, np.exp(-(X / .030) ** 2 - ((Y - .228) / .016) ** 2) * .22 * fr); rgb = over(rgb, sh, ss(.055, .005, Y) * .5 * fr)
        if o['stubble']:      # a shadow, not a mask: upper lip and jaw, clean cheeks, soft edge, sideburns
            B_ = pch([0, .05, .095, .15, .22, .30, .36], [.236, .232, .165, .150, .200, .330, .40], A); k = ss(B_ + .060, B_ - .070, Y) * (1 - .9 * np.exp(-(X / .075) ** 2 - ((Y - o['mouth_y']) / .022) ** 2)) * (1 - .55 * np.exp(-(X / .05) ** 2 - ((Y - .125) / .022) ** 2)); rgb = rgb * (1 - (o['stubble'] * fr * k * .95)[:, None] * np.array([.42, .46, .40]))
        if o['wrinkle']:
            for g in (1, -1): rgb = over(rgb, sh * .85, line2(X * g, Y, [(.055, .285), (.085, .235), (.092, .185)], [.001, .007, .001], aa * 1.5) * o['wrinkle'] * fr); rgb = over(rgb, sh * .85, line2(X * g, Y, [(.085, .425), (.13, .408), (.18, .412)], [.001, .005, .001], aa * 1.5) * o['wrinkle'] * .8 * fr); rgb = over(rgb, sh * .8, line2(X * g, Y, [(.018, .505), (.013, .54)], [.001, .005, .001], aa * 1.5) * o['wrinkle'] * fr)
            for y in (.625, .665): rgb = over(rgb, sh * .9, line2(X, Y, [(-.12, y), (0, y + .006), (.12, y)], [.001, .005, .001], aa * 1.5) * o['wrinkle'] * .7 * fr)
        return rgb
    def draw(s, X, Y, Z, aa, close=0., angry=0., smile=0., sad=0., wide=0., mouth='calm'):
        rgb = s.skin(X, Y, Z, aa); fr = Z > .08; i = np.where(fr)[0]
        if len(i):
            c = rgb[i]; x, y = X[i], Y[i]; a = np.abs(x); c = s.eye(c, a, y, aa, close, angry, smile, wide)
            # highlights must sit on the same side in both eyes: redraw the right one unmirrored
            c = s.brow(c, a, y, aa, angry, smile, sad); c = s.mouth(c, x, y, aa, mouth); k = s.o['stache']; my, w = s.o['mouth_y'], s.o['mouth_w']
            if k:      # a trimmed moustache of two wings that reach well past the corners of the mouth, with a clear parting. Never narrow (a tuft under the nose has a hateful meaning), never thin and drooping (stage villain)
                W_ = s.o.get('stache_w', .100); u = np.clip(a / W_, 0, 1); th = .75 + .25 * min(k, 1.); lo_ = my + .0135 - .0125 * u ** 2.2; hi_ = lo_ + (.0315 + .004 * np.exp(-((u - .34) / .22) ** 2)) * th * (1 - u ** 2.6) ** .8 - .010 * np.exp(-(a / .0085) ** 2)
                hs = hair_noise(a * 300 + (y - my) * 210, (y - my) * 60 + a * 25 + 9.); m = ss(lo_ - .0030, lo_ + .0035, y + (hs - .5) * .005) * ss(hi_ + .0040, hi_ - .0060, y + (hs - .5) * .0055) * ss(W_ * 1.02, W_ * .97, a); part = np.exp(-(a / .0060) ** 2) * ss(my + .012, my + .036, y) * .75
                hc = mix(hexc(s.o['brow']), hexc(s.o['shade']), .16); c = over(c, hc * (.86 + .44 * hs)[:, None], m * (1 - part) * (.66 + .32 * min(k, 1.))); c = over(c, hexc(s.o['shade']) * .92, np.exp(-((y - lo_ + .0045) / .0040) ** 2) * ss(W_ * .95, W_ * .6, a) * .40 * min(k, 1.) * (1 - m))
            rgb[i] = c
        sc = s.o['scar']
        if sc: rgb = over(rgb, hexc('#d98f7c'), line2(X, Y, sc, [.002, .007, .008, .002], aa) * fr); rgb = over(rgb, hexc('#fbe0c8'), line2(X + .004, Y, sc, [.001, .003, .003, .001], aa) * fr * .8)
        return rgb
PATCH = dict(x=(-.30, .30), y=(.395, .600)); MPATCH = dict(x=(-.115, .115), y=(.115, .245))
EXPR = {'half': dict(close=.55), 'closed': dict(close=1.), 'angry': dict(angry=1.), 'smile': dict(close=1., smile=1.)}; MOUTHS = ('shout', 'smile')
