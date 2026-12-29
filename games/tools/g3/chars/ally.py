"""The five Korean companions of 무명 (all fictional): ./run.sh ally.py dalgu|seoyun|haneul|museon|bau [--fast]"""
from body import *
WOOD, STRAW = '#8f6238', '#c9a25c'
def wood_fx(c, rgb): n = noise(np.c_[c.s * 5, c.t * c.part.size[1] * 6, 0 * c.s], 3.); rgb = rgb * (.86 + .28 * n)[:, None]; return over(rgb, hexc('#d9ac73'), ss(.60, .78, n) * .45)
def straw_fx(c, rgb): st = np.sin((c.t * c.part.size[1] + c.s * .02) * 420) * .5 + .5; return rgb * (.72 + .38 * st)[:, None]
def rope_fx(c, rgb): st = np.sin((c.t * c.part.size[1] * 1. + c.s * .018) * 520) * .5 + .5; return rgb * (.68 + .42 * st)[:, None]
def headband(b, col='#f1ebdd', w=.046, off=.036, knot=62, yc=((0, .735), (60, .705), (110, .625), (180, .545)), tails=1):
    H = b.H; TH_ = H.TH; d = np.degrees(np.minimum(TH_, 2 * np.pi - TH_)); y0 = pch(*zip(*yc), d); G_ = [H.base(TH_, y0 + dy, o) for dy, o in ((-w, .012), (-w * .94, off), (w * .94, off + .004), (w, .012))]; b.a.add(P_('band', H.world(np.array(G_)), lambda v: b.sk.one(v, 'head'), 'cloth', True, 1., col=col, folds=[((u, .45), (u + .10, .55), (u + .2, .45)) for u in (.05, .3, .55, .8)], fw=(.001, .005, .001)))
    if knot is not None:
        p = H.base(np.radians(knot), np.asarray(pch(*zip(*yc), abs(knot))), off + .02); o = H.world(p); n = unit((p - [0, p[1], -.05])); ph = np.linspace(0, 2 * np.pi, 7, endpoint=False); X = unit(np.cross([0, 1, 0], n)); b.a.add(P_('bknot', np.array([o + n * z + (np.outer(np.sin(ph) * r, X) + np.outer(np.cos(ph) * r, [0, 1, 0])) for z, r in ((-.010, .0), (-.008, .017), (.004, .019), (.012, .010), (.013, 0))]), lambda v: b.sk.one(v, 'head'), 'cloth', True, .8, auto=o, col=col))
        for k, (dx, dy) in enumerate(((.05, -.055), (.062, -.018))):
            q = np.array([o, o + X * np.sign(knot) * dx * .5 + n * .016 + [0, dy * .3, 0], o + X * np.sign(knot) * dx * 1.1 + n * .012 + [0, dy, 0], o + X * np.sign(knot) * dx * 1.55 + n * .0 + [0, dy * 1.9, 0]]); L = lock(b.sk, f'bt{k}', q, [.008, .013, .014, .013], [.004, .004, .003, .002], n, 'head', 4, 6, 'cloth', .8, p=2.6); L.meta['col'] = col; b.a.add(L)
def armband(b, text='의', side='l', col='#f3efe4', ink='#1f3f86', u=(.42, .76), r=1.02):
    """white band round the upper sleeve with a letter (never a red cross)"""
    S, E, H = arm_path(b.sk); K_ = b.sk.k['arms'] * r; us = [u[0], u[0] + .012, (u[0] + u[1]) / 2, u[1] - .012, u[1]]; R = [(x, .056 * K_ + (0 if 0 < k < 4 else -.006), .068 * K_ + (0 if 0 < k < 4 else -.006), .062 * K_ + (0 if 0 < k < 4 else -.006), 0.) for k, x in enumerate(us)]; G_, path, T, D, N = sleeve(b.sk, 'ab', R, 12); G_, path = G_[1:], path[1:]; W = lambda v: b.sk.along(v, ['upperarm_twist_01_l', 'upperarm_l', 'lowerarm_l'], [S, mix(S, E, .45), E, H], .045); im = textmask(text)
    def fx(c, rgb):
        w, h = c.part.size; x = ((c.s - .75 + .5) % 1 - .5) * w; y = (c.t - .5) * h; s_ = h * .86; q = im[np.clip(((y / s_ + .5) * 128).astype(int), 0, 127), np.clip(((.5 - x / s_ / 1.) * 128).astype(int), 0, 127)] * (np.abs(x) < s_ / 2) * (np.abs(y) < s_ / 2); e = np.minimum(c.t, 1 - c.t) * h; return over(over(rgb, hexc(ink), q), INK, lk(e - .012, .0022, c.px * 1.3) * .8)
    p = P_('armband_l', G_, W, 'cloth', True, 1.7, auto=path, col=col, fx=fx, br=.02); b.a.add(p if side == 'l' else p.mirror('armband_r', b.sk, share=False)); return p
def textmask(t, font='NotoSansKR'):
    """white letter on black, 128 x 128, from the shared OFL fonts"""
    from PIL import ImageDraw, ImageFont; from fontTools.ttLib import TTFont; import glob, tempfile; f = sorted(glob.glob(GAMES + f'/shared/fonts/{font}*.woff2'))[-1]; q = ART + '/' + os.path.basename(f)[:-6] + '.ttf'
    if not os.path.exists(q): z = TTFont(f); z.flavor = None; z.save(q)
    im = Image.new('L', (128, 128)); d = ImageDraw.Draw(im); k = ImageFont.truetype(q, int(118 / max(1, len(t) * .92))); bb = d.textbbox((0, 0), t, font=k, stroke_width=2); d.text((64 - (bb[0] + bb[2]) / 2, 64 - (bb[1] + bb[3]) / 2), t, fill=255, font=k, stroke_width=2, stroke_fill=255); return np.asarray(im, float) / 255
def nurse_side(b): pass
# ------------------------------------------------------------------ 달구
def dalgu():
    b = Body('dalgu', 'man', dict(S=1.05, legs=.82, trunk=1.04, neck=.78, shoulder=1.20, arms=1.02, hands=1.46, head=1.52, feet=1.34), dict(nose=1.10, jaw=1.22, wide=1.08, short=.045, chinw=1.25), dict(skin='#dda57a', shade='#ae6e4c', blush=.12, brow_w=.040, brow_in=(.050, .512), brow_mid=(.150, .552), brow_out=(.255, .530), up=(.4500, .4830, .4690), eye_w=.0700, iris_r=(.0355, .0405), iris='#2e1a12', iris2='#6e4227', stubble=.42, wrinkle=.30, mouth_w=.074, mouth_k=1.5, mouth='#7d3d35', grin=.010, lip=.06)); b.H.cover = [(0, .69), (.34, .62)]
    cream, vest, tr = '#e4d8bd', '#54506a', '#a58f70'
    def vfx(c, rgb):      # dark open vest over the cream jacket
        x, y = c.p[:, 0], c.p[:, 1]; th = np.degrees(np.abs(np.arctan2(x, c.p[:, 2]))); aa = c.px * 1.3; edge = pch([-.2, .1, .5, .85, 1.1], [30, 26, 24, 34, 70], b.T(y)); d = (edge - th) * .0026; B, D, L = tones(vest); f = [stroke(c, q, (.001, .012, .002), side=1 if k % 2 else -1) for k, q in enumerate(TF)]; v = cloth_col(c, B, D, L, (.92, 1.05), .8, .05, f); rgb = over(rgb, v, fk(d, aa)); rgb = over(rgb, INK, lk(d, .0045, aa)); rgb = over(rgb, L, lk(d + .012, .0020, aa) * .6)
        for g in (1, -1): q = bx(x, y, g * .125, b.Y(.20), .038, .030, .004); fr = c.n[:, 2] > .1; rgb = over(rgb, INK, lk(q, .0028, aa) * fr * .8); rgb = over(rgb, L, lk(y - b.Y(.20) - .026, .003, aa) * fk(q, aa) * fr * .6)
        vt = b.T(y); vd = np.abs(x) - pch([.64, .78, .90, 1.0, 1.2], [0, .046, .092, .115, .12], vt); sk_ = over(np.tile(hexc(b.skin) * .97, (len(x), 1)), hexc(b.shade), np.clip((1 - c.ao) * 1.3, 0, .8)); rgb = over(rgb, sk_, fk(vd, aa) * (c.p[:, 2] > 0) * (vt > .60))      # bare neck and chest between the collar strips
        return over(rgb, INK, fk(c.t * c.part.size[1] - .005, aa) * .8)
    b.coat('top', [(-.19, .056, .052, .044), (-.10, .054, .050, .042), (.02, .052, .050, .040), (.16, .046, .046, .036), (.30, .050, .052, .038), (.46, .054, .058, .038), (.60, .054, .056, .034)], cream, 18, 1.05, fx=vfx, neck=.082)
    b.git(cream, low=.40); b.belt(.13, .062, .013, '#3f4a68', buckle=None, off=.002)
    b.sleeves(cream, 1.30, 1.02, C=11, roll=.16, drop=.004); b.forearms(1.42); b.hands()
    b.trousers(tr, 1.20, 1.70, bag=.016, gather=.72); b.shaft('#e0d3b6', 1.62, 1.99, 1.08, fx=lambda c, rgb: over(rgb, tones('#e0d3b6')[1], np.max([lk((c.t - t - .04 * np.cos(c.s * 6.28)) * c.part.size[1], .0035, c.px * 1.3) for t in (.2, .36, .52, .68, .84)], 0) * .8)); b.shoes(STRAW, 'straw')
    # towel at the belt
    q = [b.on(-62, float(b.Y(t)), .020)[0] for t in (.15, .04, -.12, -.26)]; n = b.on(-62, float(b.Y(.1)), 0)[1]; L = lock(b.sk, 'towel', q, [.034, .040, .044, .046], [.008, .008, .007, .006], n, 'pelvis', 6, 6, 'cloth', .8, p=3.); L.meta.update(col='#efe9dc', folds=[((.1, .1), (.12, .9)), ((.3, .1), (.3, .9))], fw=(.004, .003, .002), fx=lambda c, rgb: over(rgb, hexc('#5a78ae'), lk((1 - c.t) * c.part.size[1] - .030, .008, c.px * 1.3))); b.a.add(L)
    b.head(2.1, .066, cap=.022); headband(b, knot=-64)
    rng = np.random.default_rng(4); S = []      # short bristly hair
    for r, m, l in ((.0, 1, .085), (.10, 6, .090), (.19, 11, .085), (.265, 15, .075)):
        for k in range(m): an = 2 * np.pi * (k + .5 * (m % 2)) / m + rng.uniform(-.10, .10); S.append((np.array([np.sin(an) * r, .0, np.cos(an) * r * 1.12 - .06]), l * rng.uniform(.85, 1.2), rng.uniform(-.2, .2, 2)))
    for k, (p, l, j) in enumerate(S):
        y = np.interp(np.hypot(p[0], p[2] + .06), [0, .12, .22, .30], [1.0, .975, .915, .80]); r = np.array([p[0], y - .02, p[2]]); up = unit(np.array([p[0] * 2.4 + j[0], .75, (p[2] + .06) * 2.0 + .35 + j[1]])); b.a.add(lock(b.sk, f'sp{k}', b.H.world(np.array([r, r + up * l * .6, r + up * l + [0, -.018, .012]])), [.026, .021, .002], [.012, .010, .001], [0, .2, 1], 'head', 4, 3, 'lock', .6, p=2.))
    b.locks([([(74 * g, .66, .012), (72 * g, .54, .022), (70 * g, .42, .020)], [.040, .040, .010], [.012, .012, .004]) for g in (1, -1)])
    # the A-frame with its load, on the back
    S3 = 'spine_03'; zb = float(-b.ring(float(b.Y(.6)), 0, 0, .06)[2]); h = b.sk.k['trunk']; Y = lambda t: float(b.Y(t)); zz = zb - .012
    for g in (1, -1): b.rod(f'pole{g}', [(g * .175, Y(-.42), zz + .02), (g * .135, Y(.45), zz - .012), (g * .070, Y(1.42), zz - .030)], [.021, .019, .014], S3, WOOD, 6, 5, fx=wood_fx); b.rod(f'fork{g}', [(g * .150, Y(.08), zz), (g * .165, Y(.30), zz - .20), (g * .175, Y(.62), zz - .34)], [.018, .015, .010], S3, WOOD, 6, 5, fx=wood_fx)
    for k, t in enumerate((-.06, .40, .84, 1.22)): x = np.interp(t, [-.42, .45, 1.42], [.175, .135, .070]); b.rod(f'bar{k}', [(-x, Y(t), zz - .006), (x, Y(t), zz - .006)], .012, S3, WOOD, 5, fx=wood_fx)
    b.box('pad', (0, Y(.50), zb + .012), (.20, .30, .030), S3, STRAW, C=8, p=4., fx=straw_fx)
    def crate(c, rgb):
        x = np.where(c.face == 0, c.q[:, 2], c.q[:, 0]); aa = c.px * 1.3; pl = np.max([lk(c.q[:, 1] - y, .004, aa) for y in (-.045, .045)], 0) * (c.face != 1); rgb = over(rgb, tones(WOOD)[1], pl); ed = fk(np.abs(x) * -1 + (np.where(c.face == 0, c.h[2], c.h[0]) - .026), aa) * (c.face != 1); rgb = over(rgb, hexc('#b98a55'), ed * .9); return over(rgb, INK, lk(np.abs(x) - (np.where(c.face == 0, c.h[2], c.h[0]) - .026), .0035, aa) * (c.face != 1) * .8)
    b.box('crate', (0, Y(.34), zz - .165), (.38, .235, .24), S3, '#9c7040', C=8, p=9., fx=lambda c, rgb: wood_fx(c, crate(c, rgb)), edge=.05)
    b.box('sack', (.0, Y(.92), zz - .160), (.42, .21, .27), S3, '#d8cba6', C=10, p=3., edge=.35, fx=lambda c, rgb: over(cloth_col(c, *tones('#d8cba6'), (.9, 1.05), .8, .06, [stroke(c, q, (.001, .014, .002)) for q in (((.1, .2), (.13, .5), (.1, .8)), ((.35, .25), (.38, .5), (.33, .75)), ((.62, .2), (.6, .5), (.66, .8)), ((.86, .3), (.84, .55), (.9, .8)))]), INK, 0 * c.s))
    b.lathe('mat', [(-.24, 0), (-.24, .060), (-.232, .068), (.232, .068), (.24, .060), (.24, 0)], S3, STRAW, (0, Y(1.27), zz - .115), (1, 0, 0), 9, fx=straw_fx)
    for k, x in enumerate((-.105, .105)): r = .012; b.rod(f'rope{k}', [(x, Y(.60), zz - .02), (x, Y(1.10), zz - .030), (x, Y(1.42), zz - .115), (x, Y(1.12), zz - .30), (x, Y(.60), zz - .300), (x, Y(.12), zz - .292)], .0095, S3, '#a88349', 5, 12, up=(1, 0, 0), fx=rope_fx)
    for g in (1, -1): f = lambda d, t, o=.012: b.on(d * g, float(b.Y(t)), o)[0]; q = [np.array([g * .105, Y(.95), zb + .010]), f(118, 1.00), f(86, 1.045), f(54, .99), f(40, .82), f(42, .60), f(58, .40), f(88, .24), f(122, .16), np.array([g * .15, Y(.10), zb + .015])]; n = [np.array([0, .2, -1]), *[b.on(d * g, float(b.Y(t)))[1] for d, t in ((118, 1.0), (86, 1.03), (54, .99), (40, .82), (42, .6), (58, .4), (88, .24), (122, .16))], np.array([0, 0, -1.])]; p = strip(b.sk, f'strap{g}', q, n, .036, .015, b.wbody, 'gear', .9, 18, 5); p.meta.update(col=STRAW, fx=straw_fx); b.a.add(p)
    def staff():
        W = 'weapon_r'; b.rod('staff', [(0, 0, -.42), (0, .004, .10), (.0, -.004, .78)], [.0165, .0185, .0170], W, WOOD, 7, 6, up=(0, 1, 0), fx=wood_fx)
        for g in (1, -1): b.rod(f'fk{g}', [(0, 0, .76), (g * .030, 0, .83), (g * .052, 0, .93)], [.015, .013, .010], W, WOOD, 6, 4, up=(0, 1, 0), fx=wood_fx)
        b.lathe('wrap', [(-.05, .012), (-.05, .021), (.05, .021), (.05, .012)], W, '#d9ccb0', (0, 0, .0), C=8, fx=rope_fx)
    b.weapon(staff); return b
OLIVE, OLIVE2, WEB = '#6f7550', '#666b48', '#a89a6c'
def helmet(b, col='#59603f', y=.60, tilt=.085, k=1., fx=None, net=False, strap=True, name='helmet'):
    """steel helmet M1: round shell with a small lip in front"""
    def hf(c, rgb):
        q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); aa = c.px / b.H.H * 1.3; e = q[:, 1] - tilt * q[:, 2]; B, D, L = tones(col, .5, .30); rgb = over(rgb, L, np.exp(-((q[:, 1] - .93) / .035) ** 2) * ss(.0, .5, np.cos(a - .5)) * .5); rgb = over(rgb, D, ss(.70, .58, e) * .45); rgb = over(rgb, INK, lk(e - y - .030, .0055, aa) * .75)
        if net:
            u, v = a * .42, e; w = np.minimum(np.abs(((u + v) / .052) % 1 - .5), np.abs(((u - v) / .052) % 1 - .5)) * .052; rgb = over(rgb, D * .8, fk(w - .0036, aa) * ss(1.10, 1.02, q[:, 1]) * .85); w2 = np.minimum(np.abs(((u + v) / .052) % 1 - .5), np.abs(((u - v) / .052) % 1 - .5))
        return fx(c, rgb, q, e, a, aa) if fx else rgb
    R = [(y + .022, .372 * k, .405 * k, .430 * k), (y - .004, .405 * k, .470 * k, .470 * k), (y + .010, .412 * k, .482 * k, .478 * k), (y + .040, .404 * k, .440 * k, .470 * k), (y + .16, .398 * k, .420 * k, .465 * k, 2.1), (y + .30, .352 * k, .370 * k, .415 * k, 2.05), (y + .41, .262 * k, .275 * k, .315 * k, 2.), (y + .475, .140 * k, .145 * k, .170 * k, 2.), (y + .492, 0, 0, 0)]
    b.hat(name, R, 'cloth', 16, tilt, hf, 1.25, -.01, col=col, br=.03)
    if strap:
        for g in (1, -1): q = [(82 * g, .60, .040), (76 * g, .40, .030), (62 * g, .22, .030), (34 * g, .075, .030), (0, .000, .030)]; b.a.add(skull_lock(b.H, b.sk, f'chin{g}', q, [.018, .015, .014, .014, .014], [.006] * 5, 'head', 7, 'gear', .6, 4, 3., col='#4a3b2a'))
def short_hair(b, fr=((-20, 12), (6, 8), (24, 10)), side=True):
    """a few locks in front and beside the ears"""
    L = []
    if side: L += [([(75 * g, .64, .016), (72 * g, .52, .024), (70 * g, .41, .020)], [.036, .034, .008], [.012, .012, .004]) for g in (1, -1)]
    b.locks(L)
def scarf(b, col, r=.080, h=.050, side=26, C=16, lift=0.):
    """thick neckerchief instead of a shirt collar, knot and two short ends in front (blue = our side, readable from afar)"""
    nz = b.sk.p('neck_01')[2] + .006; y = b.N + .020; a = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; wv = .007 * np.sin(a * 5 + .6) + .005 * np.sin(a * 3); R = lambda rr, yy, f=1.: np.stack([np.sin(a) * (rr + wv * f), y + yy - np.cos(a) * .030 + wv * .8, nz + np.cos(a) * (rr + wv * f) * 1.06], 1)
    G_ = np.array([R(r - .004, -.020), R(r + .022, -.022), R(r + .034, -.004), R(r + .028, h * .50), R(r + .012, h * .92), R(r - .008, h), R(r - .022, h * .70, .3)]); fo = [((x, .12), (x + .05, .40), (x + .13, .62), (x + .17, .86)) for x in (.01, .13, .26, .40, .52, .64, .77, .89)]
    b.a.add(P_('scarf', G_, lambda v: b.sk.wt(v, 8, keep=('spine', 'neck', 'clavicle')), 'cloth', True, 1.1, col=col, folds=fo, br=.05, fw=(.010, .007, .003)))
    t = np.radians(side); k = np.array([np.sin(t) * (r + .040 + lift * .6), y - .030, nz + np.cos(t) * (r + .044 + lift * .8)]); n = unit(np.array([np.sin(t), .10, np.cos(t)])); S = lambda v: b.sk.wt(v, 8, keep=('spine', 'clavicle')); b.box('sknot', k, (.044, .040, .036), S, col, np.stack([unit(np.cross([0, 1, 0], n)), np.cross(n, unit(np.cross([0, 1, 0], n))), n], 1), C=8, p=2.6, edge=.35)
    for j, (dx, L_) in enumerate(((-.034, .115), (.030, .135))):
        q = []
        for u in (0., .35, .7, 1.): x = k[0] + dx * u * 1.2; yy = k[1] - .008 - L_ * u; th = np.arctan2(x, .12); f = b.top.at(th, yy, .016 + lift); q.append([f[0] * .4 + x * .6, yy, max(f[2], k[2] - .030 * u)])
        b.a.add(P2(b, f'send{j}', q, n, col))
def P2(b, name, q, n, col): L = lock(b.sk, name, np.array(q), [.020, .034, .042, .030], [.010, .010, .009, .006], n, 'spine_03', 6, 6, 'cloth', 1., p=3.); L.meta.update(col=col, folds=[((.12, .1), (.14, .9)), ((.36, .15), (.34, .85))], fw=(.004, .003, .002)); return L
def webbing(b, belt='#8d8258', cans=True):
    b.belt(.17, .052, .010, belt, buckle='#6d6748')
    for d in ((30, 56, -30, -56) if cans else (40, -40)): p, n = b.on(d, float(b.Y(.15)), .026); X = unit(np.cross([0, 1, 0], n)); b.box(f'pou{d}', p, (.066, .080, .036), lambda v: b.sk.wt(v, 12, keep=('pelvis', 'spine')), belt, np.stack([X, [0, 1, 0], n], 1), C=4, p=9., edge=.12, fx=lambda c, rgb: over(over(rgb, INK, lk(c.q[:, 1] - .004, .003, c.px * 1.3) * (c.face == 2) * .8), hexc('#4c4630'), fk(ci(c.q[:, 0], c.q[:, 1], 0, -.006, .006), c.px * 1.3) * (c.face == 2)))
def canteen(b, deg=-108, t=.06, col='#7d7550'): p, n = b.on(deg, float(b.Y(t)), .040); X = unit(np.cross([0, 1, 0], n)); b.box('canteen', p, (.105, .135, .060), lambda v: b.sk.wt(v, 12, keep=('pelvis', 'spine')), col, np.stack([X, [0, 1, 0], n], 1), C=8, p=2.8, edge=.3, fx=lambda c, rgb: over(rgb, INK, lk(c.q[:, 1] - .030, .003, c.px * 1.3) * .7))
def leggings(b, col='#a8996b', boot='#5b3b28'):
    def lf(c, rgb): aa = c.px * 1.3; h = c.part.size[1]; s_ = ((c.s - .25 + .5) % 1 - .5) * c.part.size[0]; rgb = over(rgb, INK, lk(s_, .0026, aa) * .8); m = np.max([lk((c.t - t) * h, .004, aa) for t in (.22, .36, .50, .64, .78)], 0) * fk(np.abs(s_) - .018, aa); rgb = over(rgb, hexc('#4b3f28'), m); return over(rgb, INK, np.maximum(lk(c.t * h - .012, .002, aa), lk((1 - c.t) * h - .010, .002, aa)) * .6)
    b.shaft(col, 1.42, 1.99, 1.02, fx=lf, roll=.03); b.shoes(boot, 'boot')
def carbine(b, L=.90, wood='#7e4a27', steel='#3b3d47', mag=True):
    """light rifle in the frame of the weapon bone"""
    W = 'weapon_r'
    def st(c, rgb): n = brushy(c, k=.6); return over(rgb * (1 + .16 * n)[:, None], hexc('#c98a52'), ss(.35, .8, n) * .35)
    b.rod('stock', [(0, .030, .46 * L / .9), (0, .024, .22), (0, .018, .06), (0, -.006, -.05), (0, -.022, -.12), (0, -.034, -.27)], [.018, .022, .024, .019, .024, .036], W, wood, 7, 9, up=(0, 1, 0), fx=st); b.rod('barrel', [(0, .046, .10), (0, .046, .46), (0, .046, L * .80)], [.0115, .0105, .0095], W, steel, 6, 4, up=(0, 1, 0)); b.box('recv', (0, .040, .045), (.034, .046, .20), W, steel, C=4, p=8., edge=.12)
    if mag: b.box('mag', (0, -.030, .105), (.026, .105, .046), W, steel, C=4, p=8.)
    b.rod('sight', [(0, .050, L * .765), (0, .078, L * .765)], .0055, W, steel, 4); b.rod('guard', [(0, .012, .030), (0, -.022, .012), (0, -.016, -.028), (0, .006, -.040)], .0042, W, steel, 4, 5, up=(1, 0, 0)); b.rod('bandr', [(0, .036, .435 * L / .9), (0, .036, .455 * L / .9)], .0235, W, steel, 6, up=(0, 1, 0))
# ------------------------------------------------------------------ 서윤
def seoyun():
    b = Body('seoyun', 'woman', dict(S=1.03, legs=.88, trunk=.98, neck=.86, shoulder=1.02, arms=.98, hands=1.20, head=1.62, feet=1.18), dict(nose=.70, jaw=.95, wide=1.0, short=.062, chinw=1.10, hl={0: .800, 12: .800, 24: .775, 36: .735, 46: .68, 55: .58, 64: .46, 72: .36, 80: .31, 90: .33, 104: .32, 120: .27, 140: .20, 160: .16, 180: .15}), dict(skin='#f6d2b3', shade='#d99a7c', blush=.18, brow='#2a1c1e', brow_w=.0185, brow_in=(.062, .520), brow_mid=(.156, .549), brow_out=(.240, .530), up=(.4530, .4985, .4760), lo=(.4270,), eye_w=.0770, iris='#33211b', iris2='#8a5a3c', iris_r=(.0410, .0480), lash=.0180, wing=.014, lid=.0135, mouth_w=.050, mouth_y=.194, mouth='#a8433f', mouth_k=1.3, lip=.24, grin=.008)); b.col = dict(hair='#2a1e22', hair_d='#150f13', hair_l='#6b5060')
    OV, OV2 = '#828a5e', '#767e55'
    b.H.cover = None; vf = vneck(b); b.col.update(hair_d='#1d1a26', hair='#37323f', hair_l='#8a8fb4'); b.shine = (.80, .060, .80)
    def more(c, rgb):      # pen pocket and rank bars
        x, y = c.p[:, 0], c.p[:, 1]; fr = c.n[:, 2] > .1; aa = c.px * 1.3
        return over(rgb, hexc('#e9e2c8'), fk(bx(x, y, .070, b.Y(.62) + .030, .004, .016, .002), aa) * fr)
    b.coat('top', [(-.20, .030, .034, .030), (-.10, .026, .030, .028), (.02, .020, .026, .026), (.16, .012, .016, .016), (.30, .016, .020, .018), (.46, .020, .022, .020), (.62, .020, .022, .018)], OV, 18, 1.05, fx=jacket_fx(b, OV, pockets=((.60, .062, .032, .034),), low=((-.02, .078, .036, .040),), n=5, y0=.02, y1=.80, vee=.80, more=more), neck=.058)
    b.shirtcollar(OV, .046, point=.040); b.belt(.17, .046, .010, '#8d8258', buckle='#b7a468'); b.sleeves(OV, .88, 1.86, C=10); b.hands(); b.trousers(OV2, .90, 1.62); leggings(b); armband(b, '의')
    b.head(2.3, .046, cap=.034)
    # hair: parted above her left eye, a soft fringe swept across the forehead, the rest swept back over the ears, bun at the nape
    for g in (1, -1): b.locks([([(3 * g, .955, .030), (22 * g, .87, .060), (47 * g, .73, .072), (68 * g, .56, .076), (90 * g, .40, .070), (116 * g, .30, .055)], [.020, .050, .066, .068, .058, .012], [.012, .022, .026, .026, .022, .006])], f'pl{g}', n=9, C=6)
    b.locks([([(17, .935, .030), (4, .850, .056), (-14, .755, .066), (-34, .650, .068), (-52, .540, .066), (-63, .430, .056), (-68, .330, .044)], [.016, .050, .064, .058, .044, .028, .002], [.010, .016, .018, .018, .015, .011, .002]),
             ([(18, .940, .036), (8, .865, .062), (-6, .780, .074), (-22, .695, .078), (-38, .610, .074), (-50, .545, .064)], [.012, .034, .042, .036, .022, .002], [.008, .013, .015, .014, .010, .002]),
             ([(19, .930, .028), (30, .840, .056), (44, .720, .068), (56, .585, .070), (65, .440, .060), (70, .300, .046)], [.014, .040, .050, .044, .030, .002], [.010, .015, .018, .016, .012, .002]),
             ([(19, .925, .034), (25, .845, .062), (34, .750, .074), (43, .650, .074), (50, .570, .064)], [.010, .024, .028, .020, .002], [.008, .012, .013, .010, .002])], 'fr', n=9, C=6)
    ph = np.linspace(0, 2 * np.pi, 11, endpoint=False); c0, ax = np.array([0, .315, -.485]), unit(np.array([0, .25, -1.])); X = np.array([1., 0, 0]); Z = np.cross(X, ax); K_ = [(-.14, .0), (-.11, .13), (-.04, .195), (.04, .205), (.11, .150), (.145, .07), (.15, 0)]; b.a.add(P_('bun', b.H.world(np.array([c0 + ax * h + np.outer(np.sin(ph) * r * 1.12, X) + np.outer(np.cos(ph) * r * .92, Z) for h, r in K_])), lambda v: b.sk.one(v, 'head'), 'hairknot', True, 1., auto=b.H.world(c0)))
    b.lathe('net', [(-.030, .186), (-.026, .205), (.0, .212), (.010, .200)], 'head', '#efe9dc', b.H.world(c0 + ax * -.03) * 1., b.H.world(ax) - b.H.world(np.zeros(3)), 11, paint='cloth', W=lambda v: b.sk.one(v, 'head')) if False else None
    # folded white cap
    # folded nurse cap: a stiff band standing up from the hair, higher at the sides, a flat crown behind it
    n = 11; a = np.radians(np.linspace(-46, 46, n)); H = b.H; k_ = np.abs(np.linspace(-1, 1, n)); e = (1 - k_ ** 4) ** .5; w_ = .016 * (1 - k_ ** 2) - .046 * np.clip((k_ - .70) / .30, 0, 1) ** 1.6; q = lambda y, o, dy=0., dz=0.: H.base(a, np.full(n, y), o) + np.stack([0 * a, dy * np.ones(n), dz * e], 1); G_ = np.array([q(.868, .052), q(.866, .074), q(.915, .088, .010) + np.outer(w_ * .5, [0, 1, 0]), q(.945, .092, .052) + np.outer(w_, [0, 1, 0]), q(.945, .078, .056) + np.outer(w_, [0, 1, 0]), q(.945, .068, .018, -.02), q(.965, .066, .028, -.10), q(.965, .050, .004, -.17), q(.955, .036, -.02, -.19)]); b.a.add(P_('ncap', H.world(G_), lambda v: b.sk.one(v, 'head'), 'cloth', False, 1.3, auto=H.world(np.array([0, .75, -.05])), col='#f8f5ee', br=.02, fx=lambda c, rgb: over(over(rgb, hexc('#6f86ad'), lk((c.t - .285) * c.part.size[1], .0050, c.px * 1.3) * .95), hexc('#8f8aa0'), ss(.50, .56, c.t) * ss(.70, .60, c.t) * .45)))
    # medical bag on a strap
    p, n = b.on(-88, float(b.Y(-.10)), .055); Xx = unit(np.cross([0, 1, 0], n)); mask = textmask('의')
    def bag(c, rgb):
        q, aa = c.q, c.px * 1.3; f = c.face == 2; rgb = over(rgb, INK, lk(q[:, 1] - .005 + .006 * np.cos(q[:, 0] * 30), .003, aa) * (f | (c.face == 0)) * .85); d = bx(q[:, 0], q[:, 1], 0, -.030, .026, .026, .004); on = f & (c.sg > 0); rgb = over(rgb, hexc('#f3efe4'), fk(d, aa) * on); s_ = .044; m = mask[np.clip(((q[:, 1] + .030) / s_ * 128 + 64).astype(int) * -1 + 127, 0, 127), np.clip((q[:, 0] / s_ * 128 + 64).astype(int), 0, 127)] * (np.abs(q[:, 0]) < s_ / 2) * (np.abs(q[:, 1] + .030) < s_ / 2); return over(rgb, hexc('#1f3f86'), m * on)
    b.box('bag', p, (.190, .165, .085), lambda v: b.sk.wt(v, 12, keep=('pelvis', 'thigh_r')), '#b3a273', np.stack([Xx, [0, 1, 0], n], 1), C=8, p=8., edge=.14, fx=bag, dens=1.)
    b.band('bagst', [(-74, .06), (-52, .34), (-22, .62), (14, .82), (50, .945), (92, .985), (130, .945)], .030, .008, '#8b7c50', .004, 14, 4); b.band('bagsb', [(130, .945), (158, .80), (188, .56), (222, .30), (252, .08)], .030, .008, '#8b7c50', .004, 10, 4); return b
# ------------------------------------------------------------------ 하늘
def haneul():
    b = Body('haneul', 'man', dict(S=.93, legs=.88, trunk=.96, neck=.86, shoulder=.94, arms=.99, hands=1.30, head=1.68, feet=1.26), dict(nose=.78, jaw=1.03, wide=1.03, short=.060, chinw=1.15), dict(skin='#f0c49d', shade='#cd8c6a', blush=.20, brow_w=.0300, brow_in=(.056, .514), brow_mid=(.154, .553), brow_out=(.248, .532), up=(.4540, .4995, .4780), lo=(.4270,), eye_w=.0765, iris='#33201a', iris2='#8f5d3b', iris_r=(.0405, .0480), lash=.0155, mouth_w=.060, mouth_k=1.4, mouth='#93483f', grin=.009, open_=1.04)); b.H.cover = [(0, .715), (.20, .70), (.36, .64)]
    NV = '#48608f'      # a lighter student navy: from behind and in shade it still reads as blue
    b.coat('top', [(-.21, .030, .032, .030), (-.11, .026, .028, .026), (.02, .022, .024, .024), (.18, .016, .020, .018), (.34, .020, .022, .020), (.50, .022, .022, .020), (.62, .022, .022, .018)], NV, 18, 1.05, fx=jacket_fx(b, NV, btn='#d2a64e', pockets=((.62, .072, .034, .036),), low=((-.03, .082, .038, .040),), n=5, y0=.02, y1=.95), neck=.062)
    b.standcollar(NV, .044, white='#f3efe6'); b.belt(.16, .040, .009, '#6b4a2e', buckle='#c9a14d'); b.sleeves(NV, .92, 1.88, C=10); b.hands(); b.trousers(NV, .93, 1.66, fx=None); leggings(b, '#a8996b', '#54382a'); armband(b, '학도')
    b.head(2.3, .049, cap=.022); b.locks([([(75 * g, .64, .016), (72 * g, .52, .026), (69 * g, .39, .022)], [.036, .034, .008], [.012, .012, .004]) for g in (1, -1)] + [([(-34, .76, .030), (-28, .67, .050), (-18, .60, .046)], [.030, .026, .001], [.012, .012, .002]), ([(30, .76, .030), (36, .67, .050), (44, .59, .044)], [.028, .024, .001], [.012, .012, .002])])
    def cf(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; e = q[:, 1] - .10 * q[:, 2]; rgb = over(rgb, hexc('#28365c'), fk(np.abs(e - .755) - .042, aa) * .9); rgb = over(rgb, INK, lk(e - .800, .005, aa)); d = np.hypot(q[:, 0], (e - .860)) - .032; rgb = over(rgb, INK, fk(d - .010, aa) * (q[:, 2] > 0)); return over(rgb, hexc('#d8ac52'), fk(d, aa) * (q[:, 2] > 0))
    b.hat('cap', [(.700, .335, .380, .430), (.695, .362, .402, .452), (.800, .368, .408, .458), (.850, .440, .470, .500, 2.1), (.915, .462, .490, .520, 2.1), (.975, .425, .440, .480, 2.05), (1.012, .22, .23, .27, 2.), (1.02, 0, 0, 0)], 'cloth', 16, .10, cf, 1.1, -.012, col='#40558a', br=.03, folds=[((.1, .62), (.18, .70), (.27, .64)), ((.6, .64), (.7, .71), (.78, .63)), ((.36, .60), (.43, .66), (.5, .61))]); b.visor('#1c1f2c', .700, (.352, .392), .185, 60, .070, tilt=.10, fx=lambda c, rgb: over(rgb, hexc('#77809a'), np.exp(-((c.s - .36) / .05) ** 2) * .55))
    # grenade bag across the chest
    b.band('gst', [(58, .10), (40, .34), (14, .60), (-14, .78), (-48, .935), (-92, .985), (-130, .945), (-160, .78), (-190, .52), (-226, .26), (-262, .08)], .034, .008, '#8b7c50', .004, 20, 4); p, n = b.on(92, float(b.Y(-.06)), .050); Xx = unit(np.cross([0, 1, 0], n)); b.box('gbag', p, (.170, .150, .080), lambda v: b.sk.wt(v, 12, keep=('pelvis', 'thigh_l')), '#a8996b', np.stack([Xx, [0, 1, 0], n], 1), C=8, p=8., edge=.14, fx=lambda c, rgb: over(rgb, INK, lk(c.q[:, 1] - .010, .003, c.px * 1.3) * (c.face != 1) * .85))
    for k, x in enumerate((-.045, .005, .052)): b.lathe(f'gr{k}', [(-.030, 0), (-.026, .018), (-.004, .025), (.018, .019), (.026, .010), (.040, .009), (.042, 0)], lambda v: b.sk.wt(v, 12, keep=('pelvis', 'thigh_l')), '#4c5636', p + Xx * x + [0, .082, 0] + n * .004, (0, 1, 0), 7, fx=lambda c, rgb: over(rgb, INK, np.maximum(lk(((c.s * 6) % 1 - .5) * .02, .003, c.px), lk(((c.t * 5) % 1 - .5) * .02, .003, c.px)) * .7))
    b.weapon(lambda: carbine(b, 1.02, mag=False)); return b
# ------------------------------------------------------------------ 무선
def museon():
    b = Body('museon', 'man', dict(S=.985, legs=.88, trunk=.99, neck=.86, shoulder=1.00, arms=1.0, hands=1.30, head=1.58, feet=1.26), dict(nose=.92, jaw=1.05, wide=1.01, short=.045, chinw=1.12), dict(skin='#ecc099', shade='#c68563', brow_w=.0275, brow_in=(.058, .512), brow_mid=(.158, .541), brow_out=(.246, .523), up=(.4520, .4895, .4730), lo=(.4310,), eye_w=.0730, iris_r=(.0375, .0435), iris='#2c1c16', iris2='#7d5236', mouth_w=.057, mouth_k=1.35, lip=.09)); b.H.cover = [(0, .685), (.20, .672), (.36, .61)]; S3 = 'spine_03'
    SG, SG2 = '#7b8f66', '#6f8060'      # greener and lighter than the brown of the other side
    b.coat('top', [(-.21, .034, .036, .032), (-.11, .030, .032, .030), (.02, .024, .028, .026), (.17, .016, .020, .018), (.33, .022, .024, .022), (.50, .024, .026, .022), (.62, .024, .024, .020)], SG, 18, 1.0, fx=jacket_fx(b, SG, vee=.84), neck=.062)
    scarf(b, '#78aed4', lift=.020); webbing(b, cans=False); canteen(b); b.sleeves(SG, .98, 1.88, C=10); b.hands(); b.trousers(SG2, .96, 1.62); leggings(b); b.head(2.2, .051, cap=.018, rows=(0, .3, 1.)); short_hair(b); helmet(b, net=True)
    # pack radio: two boxes, panel on top, whip antenna, handset
    zb = float(-b.ring(float(b.Y(.6)), 0, 0, .03)[2]); Y = lambda t: float(b.Y(t)); M = '#5d6644'
    def pan(c, rgb):
        q, aa = c.q, c.px * 1.3; h = c.h; f = c.face != 1; rgb = over(rgb, INK, lk(q[:, 1] + .045, .005, aa) * f * .9)
        for g in (1, -1): rgb = over(rgb, hexc('#b8ae7c'), fk(bx(np.where(c.face == 0, q[:, 2], q[:, 0]), q[:, 1], g * .075, -.045, .012, .018, .003), aa) * f); rgb = over(rgb, INK, lk(bx(np.where(c.face == 0, q[:, 2], q[:, 0]), q[:, 1], g * .075, -.045, .012, .018, .003), .0025, aa) * f)
        bk = (c.face == 2) & (c.sg < 0); rgb = over(rgb, tones(M)[2], lk(bx(q[:, 0], q[:, 1], 0, .075, .085, .055, .008), .005, aa) * bk * .8); rgb = over(rgb, INK, lk(bx(q[:, 0], q[:, 1], 0, .075, .092, .062, .008), .003, aa) * bk * .6); return over(rgb, tones(M)[2], lk(bx(q[:, 0], q[:, 1], 0, -.110, .075, .034, .006), .004, aa) * bk * .7)
    b.box('radio', (0, Y(.52), zb - .078), (.295, .370, .150), S3, M, C=8, p=10., edge=.07, fx=pan, dens=1.); top = Y(.52) + .185; b.box('panel', (0, top + .012, zb - .078), (.235, .034, .105), S3, '#33362f', C=4, p=9., edge=.2)
    for k, (x, r) in enumerate(((-.075, .018), (-.02, .014), (.035, .014))): b.lathe(f'knob{k}', [(0, r), (.018, r), (.020, 0)], S3, '#b9b08a', (x, top + .026, zb - .070), (0, 1, 0), 7)
    o = np.array([.105, top + .02, zb - .09]); d = unit(np.array([.06, 1, -.10])); L = .78; pts = [o + d * L * t for t in (0, .12, .42, .72, 1.)]; ids = b.sk.chain('ant_', S3, pts, x=(1, 0, 0), kind='ribbon', stiff=[.55, .40, .30, .24], damp=.90, g=.10, wind=.5, r=.01, cone=[.22, .20, .20, .20], lat=[.22, .4, .5, .6]); Wa = lambda v: b.sk.along(v, [b.sk.names[i] for i in ids], pts, .03); b.rod('ant', pts + [pts[-1] + d * .02], [.012, .0065, .0048, .0040, .0034, .0030], S3, '#23242a', 5, 12, up=(1, 0, 0), W=Wa); b.lathe('antb', [(-.02, .020), (.045, .018), (.05, .008)], S3, '#23242a', o, d, 7)
    for g in (1, -1): f = lambda dg, t, o=.010: b.on(dg * g, Y(t), o)[0]; q = [np.array([g * .085, Y(.90), zb - .004]), f(130, 1.00), f(92, 1.045), f(52, .985), f(38, .80), f(42, .56), f(62, .36), f(100, .26), np.array([g * .13, Y(.24), zb - .004])]; n = [np.array([0, .2, -1.]), *[b.on(dg * g, Y(t))[1] for dg, t in ((130, 1.), (92, 1.03), (52, .985), (38, .8), (42, .56), (62, .36), (100, .26))], np.array([0, 0, -1.])]; p = strip(b.sk, f'strap{g}', q, n, .036, .010, b.wbody, 'cloth', .8, 16, 4); p.meta.update(col=WEB, br=.03); b.a.add(p)
    # handset: one hangs on the strap, the other appears in the hand while he talks
    def handset(name, c, R, bone, k=1.):
        c = np.asarray(c, float); X, U, Z = np.asarray(R, float).T; q = np.array([c + U * y + Z * z for y, z in ((-.080, .012), (-.050, .0), (0, -.008), (.050, 0), (.080, .012))]); b.rod(name, q, [.017, .014, .013, .014, .017], bone, '#23242a', 6, 7, up=Z); b.lathe(name + 'a', [(-.012, 0), (-.012, .022), (.010, .026), (.012, 0)], bone, '#1b1c21', c - U * .080 + Z * .024, Z, 8); b.lathe(name + 'b', [(-.012, 0), (-.012, .022), (.010, .026), (.012, 0)], bone, '#1b1c21', c + U * .080 + Z * .024, Z, 8)
    p, n = b.on(38, Y(.80), .034); X = unit(np.cross([0, 1, 0], n)); b.sk.add('hs_a', S3, p, (0, 1, 0)); b.sk.add('hs_b', 'hand_r', b.sk.p('hand_r'), qrot(b.sk.Q[b.sk.i('hand_r')], [0, 1, 0])); handset('hsa', p, np.stack([X, [0, 1, 0], n], 1), 'hs_a')
    Q = b.sk.Q[b.sk.i('hand_r')]; o = b.sk.p('hand_r'); k = b.sk.k['hands']; w = lambda *v: qrot(Q, np.array(v, float)); gp, gq = grips.hand_on_weapon(b.sk.A, 'sword', 'r') if False else (None, None); R = np.stack([w(0, 1, 0), w(1, 0, 0), w(0, 0, 1)], 1); handset('hsb', o + w(0, .072 * k, .040 * k), R, 'hs_b')
    q = b.on(38, Y(.72), .040)[0]; b.rod('cable', [q, q + [.012, -.07, .015], b.on(58, Y(.42), .03)[0], b.on(96, Y(.40), .035)[0], np.array([.13, Y(.44), zb - .02])], .0075, S3, '#1f2026', 5, 14, up=(0, 0, 1), fx=lambda c, rgb: over(rgb, hexc('#6a6c78'), ss(.5, .9, np.sin(c.t * 190) * .5 + .5) * .7), W=b.wbody)
    b.weapon(lambda: carbine(b, .90)); return b
# ------------------------------------------------------------------ 바우
def bau():
    b = Body('bau', 'man', dict(S=1.05, legs=.84, trunk=1.05, neck=.78, shoulder=1.16, arms=1.03, hands=1.40, head=1.52, feet=1.32), dict(nose=1.06, jaw=1.20, wide=1.07, short=.040, chinw=1.25), dict(skin='#d29a6e', shade='#a2643f', blush=.08, brow='#120d10', brow_w=.040, brow_in=(.048, .500), brow_mid=(.152, .536), brow_out=(.252, .520), up=(.4490, .4810, .4680), eye_w=.0700, iris_r=(.0350, .0400), iris='#26160f', iris2='#6a4126', stubble=.50, wrinkle=.18, mouth_w=.072, mouth_k=1.5, mouth='#743630', grin=.006, lip=.05, scar=[(.135, .600), (.150, .555), (.160, .500), (.163, .405)])); b.H.cover = [(0, .665), (.20, .652), (.36, .59)]
    G1 = '#a0ab8c'; rng = np.random.default_rng(8); bl = [(rng.uniform(-3.1, 3.1), rng.uniform(.62, 1.08), rng.uniform(.10, .20), rng.integers(0, 3)) for _ in range(26)] + [(-.62, .84, .22, 0), (-.18, .97, .20, 1), (.20, .74, .19, 0), (.52, .92, .22, 2), (.86, .72, .20, 1), (-.92, .70, .17, 1), (.02, .86, .12, 2)]
    def camo(c, rgb, q, e, a, aa):
        for x, y, r, k in bl: d = np.hypot(((a - x + np.pi) % (2 * np.pi) - np.pi) * .42, (e - y) * 1.25) + (noise(c.p, 26.) - .5) * .10 - r * .55; rgb = over(rgb, hexc(('#5f7a43', '#96774a', '#4b4a37')[k]), fk(d, aa * 1.5) * .92)
        return over(rgb, INK, lk(e - .632, .005, aa) * .8)
    b.coat('top', [(-.20, .046, .048, .040), (-.10, .042, .044, .036), (.02, .036, .040, .032), (.16, .028, .032, .026), (.32, .032, .036, .030), (.48, .034, .038, .030), (.60, .034, .036, .026)], G1, 18, 1.0, fx=jacket_fx(b, G1, vee=.82), neck=.074)
    scarf(b, '#3f74b4', .090, .054, lift=.030); webbing(b); canteen(b); b.sleeves(G1, 1.20, 1.20, C=11, roll=.14); b.forearms(1.30); b.hands(); b.trousers('#8a9678', 1.10, 1.49, bag=.008, gather=.62); leggings(b, '#b3a67a'); b.head(2.2, .066, cap=.018, rows=(0, .3, 1.)); short_hair(b); helmet(b, '#a5a577', .582, fx=camo)
    def ammo(c, rgb): w, h = c.part.size; n = np.round(h / .030); x = (c.t * n) % 1; la = np.where(c.s < .25, c.s * 4, np.where(c.s > .75, (c.s - 1) * 4, np.sign(.5 - c.s))); rgb = np.tile(hexc('#d29a42'), (len(c.s), 1)); rgb = over(rgb, hexc('#fff0bb'), np.exp(-((x - .40) / .09) ** 2) * .9); rgb = over(rgb, hexc('#b5562a'), ss(.34, .42, la) * .95); k = .30 + .10 * ss(.40, 1., la); gap = ss(k, k + .07, np.abs(x - .5)); rgb = over(rgb, hexc('#2a1d18'), gap); return over(over(rgb, hexc('#474b38'), lk((la + .10) * w * .25, .011, c.px * 1.3) * .95), hexc('#2a1d18'), ss(.90, .99, np.abs(la)))
    b.band('ammo1', [(-60, .16), (-44, .36), (-20, .58), (10, .77), (46, .930), (88, .985), (126, .945), (158, .79), (190, .56), (228, .32), (268, .15)], .078, .015, '#c08a3c', .003, 26, 6, paint='gear', fx=ammo, dens=1.1); b.band('ammo2', [(60, .16), (44, .36), (20, .58), (-10, .77), (-46, .930), (-88, .985), (-126, .945), (-158, .79), (-190, .56), (-228, .32), (-268, .15)], .078, .015, '#c08a3c', .013, 26, 6, paint='gear', fx=ammo, dens=1.1)
    def mg():
        W, ST = 'weapon_r', '#3b3e49'; b.box('mrec', (0, .030, .070), (.062, .100, .320), W, ST, C=4, p=9., edge=.10, fx=lambda c, rgb: over(rgb, INK, (lk(c.q[:, 1] - .012, .003, c.px * 1.3) + lk(c.q[:, 2] - .05, .003, c.px * 1.3)) * (c.face == 0) * .8))
        def holes(c, rgb): h = c.part.size[1]; u = (c.s * 6) % 1; v = (c.t * h / .046 + (np.floor(c.s * 6) % 2) * .5) % 1; return over(rgb, hexc('#0f1015'), fk(np.hypot((u - .5) * c.part.size[0] / 6, (v - .5) * .046) - .0085, c.px * 1.3) * (c.t > .06) * (c.t < .94))
        b.lathe('mjack', [(.225, 0), (.225, .031), (.65, .030), (.655, .022)], W, ST, (0, .040, 0), C=9, fx=holes); b.lathe('mbar', [(.64, .013), (.76, .012), (.765, .022), (.86, .026), (.862, .010)], W, ST, (0, .040, 0), C=8); b.rod('mgrip', [(0, -.010, -.030), (0, -.055, -.050), (0, -.100, -.060)], [.019, .021, .019], W, '#4b3323', 6, up=(0, 0, 1)); b.rod('mstock', [(0, .036, -.090), (0, .030, -.20), (0, .016, -.30)], [.020, .017, .020], W, ST, 6, up=(0, 1, 0)); b.box('mbutt', (0, .000, -.325), (.036, .160, .040), W, ST, C=4, p=8.); b.rod('mhand', [(0, .072, .10), (0, .128, .105), (0, .130, .19), (0, .076, .20)], [.007, .011, .011, .007], W, '#4b3323', 5, up=(1, 0, 0)); b.rod('msight', [(0, .066, .62), (0, .10, .62)], .006, W, ST, 4)
        for g in (1, -1): b.rod(f'bip{g}', [(g * .012, .008, .63), (g * .038, -.030, .46), (g * .046, -.036, .36)], .0075, W, ST, 5, up=(0, 1, 0))
        q = [(.030, .040, .10), (.075, .035, .10), (.098, -.03, .10), (.094, -.13, .10), (.080, -.21, .10)]; P0 = np.array(q, float); m = np.array([[.3, 1, 0], [.6, 1, 0], [1, .3, 0], [1, 0, 0], [1, -.1, 0]], float); p = strip(b.sk, 'mbelt', P0, m, .060, .016, lambda v: b.sk.one(v, 'weapon_r'), 'gear', 1.1, 10, 6); p.meta.update(col='#c08a3c', fx=ammo); b.a.add(p)
    b.weapon(mg, 1.06); return b
P = dict(dalgu=dalgu, seoyun=seoyun, haneul=haneul, museon=museon, bau=bau)
if __name__ == '__main__':
    for n in [x for x in sys.argv[1:] if not x.startswith('-')]: b = P[n](); b.finish(fast='--fast' in sys.argv, out=None if '--dry' in sys.argv else f'ally/{n}')      # --dry: only the picture art/g3hero/out/<name>.jpg
