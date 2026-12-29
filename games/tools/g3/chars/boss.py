"""captain_pva: a fictional assault commander in a long quilted winter coat with fur, carrying a broadsword. Dignified, not a monster; no star, no insignia. ./run.sh boss.py [--fast]"""
from body import *
import sword as SW
COAT, COAT2, FUR, LEA, LIN, WRAP = '#8b7d57', '#74694a', '#7d5f44', '#54301e', '#5e3a2a', '#b9a57e'
def quilt(c, rgb, u, v, w=.052, on=1.):
    """padded cloth: vertical channels with stitched seams"""
    x = (u / w) % 1; aa = c.px / w * 1.3; B, D, L = tones(COAT, .5, .26); rgb = over(rgb, D, (ss(.62, 1., x) + ss(.16, 0., x) * .6) * .42 * on); rgb = over(rgb, L, np.exp(-((x - .36) / .10) ** 2) * .42 * on); st = (np.sin(v / .0075 * np.pi) > -.35); return over(rgb, D * .62, lk(np.minimum(x, 1 - x), .055, aa) * (.55 + .4 * st) * on)
def man(name):
    """the commander himself, before any cloth"""
    b = Body(name, 'man', dict(S=1., legs=1.05, trunk=1.05, neck=.84, shoulder=1.20, arms=1.05, hands=1.24, head=1.27, feet=1.22), dict(nose=1.06, jaw=1.16, wide=1.03, chinw=1.18, short=.02),
             dict(skin='#dba87c', shade='#a86a48', blush=.05, brow='#17131a', brow_w=.036, brow_in=(.054, .497), brow_mid=(.152, .527), brow_out=(.260, .520), up=(.4440, .4735, .4660), lo=(.4310,), eye_w=.0660, iris_r=(.0300, .0350), iris='#1d120e', iris2='#5a3a24', stubble=.36, wrinkle=.62, grin=.004, mouth_w=.066, mouth_k=1.25, mouth='#74382f', lip=.05), size=1024, lod=0); b.H.cover = [(0, .665), (.22, .655), (.36, .60)]; return b
def straps(b):
    sk, Y, S3 = b.sk, lambda t: float(b.Y(t)), 'spine_03'
    # straps, holster, map case, field glasses
    def stitch(c, rgb): w = c.part.size[0]; e = np.where(c.s < .5, c.s * 2, 2 - c.s * 2); return over(rgb, tones(LEA)[2], lk(np.abs(e - .5) - .36, .03, .03) * (np.sin(c.t * c.part.size[1] / .012 * np.pi) > -.2) * .8)
    b.band('cross', [(-62, .16), (-46, .32), (-26, .48), (4, .64), (34, .82), (60, .95), (92, .99), (128, .945), (156, .76), (184, .52), (214, .30), (240, .16)], .040, .014, LEA, .002, 26, 6, paint='gear', fx=stitch, br=.08)
    p, n = b.on(-74, Y(.02), .040); X = unit(np.cross([0, 1, 0], n)); R = np.stack([X, unit(np.cross(n, X)), n], 1); PV = lambda v: sk.one(v, 'pelvis')
    def flap(c, rgb): f = c.face == 2; q = c.q; aa = c.px * 1.3; rgb = over(rgb, INK, lk(q[:, 1] + .018 + np.abs(q[:, 0]) * -.25, .0035, aa) * f * .9); return over(rgb, hexc('#c39a55'), fk(ci(q[:, 0], q[:, 1], 0, -.026, .009), aa) * f)
    b.box('holster', p + [0, -.055, 0], (.082, .165, .046), 'pelvis', LEA, R, C=8, p=4., fx=flap, edge=.20)
    p, n = b.on(112, Y(-.02), .045); X = unit(np.cross([0, 1, 0], n)); R = np.stack([X, unit(np.cross(n, X)), n], 1); b.box('mapcase', p + [0, -.070, 0], (.175, .205, .040), 'pelvis', '#6d4527', R, C=8, p=7., fx=flap, edge=.14)
    zf = b.on(0, Y(.60), .0)[0][2]
    for g in (1, -1): b.lathe(f'glass{g}', [(-.052, 0), (-.052, .024), (-.040, .026), (-.012, .025), (.010, .018), (.048, .0165), (.050, .020), (.062, .020), (.064, .014)], S3, '#2c2b33', (g * .031, Y(.60) - .0, zf + .030), (0, 1, .10), 9, fx=lambda c, rgb: over(rgb, hexc('#8f7a4a'), lk(c.t - .52, .05, .02)))
    b.box('glassb', (0, Y(.60) + .012, zf + .034), (.052, .018, .018), S3, '#2c2b33', C=4, p=6.)
    for g in (1, -1): q = [np.array([g * .030, Y(.60) + .035, zf + .036]), b.on(16 * g, Y(.80), .012)[0], b.on(38 * g, Y(.96), .016)[0]]; b.rod(f'gstrap{g}', q, .0065, S3, LEA, 5, 6, up=(1, 0, 0), W=b.wbody)
def broadsword(b):
    sk = b.sk
    # broadsword: heavy blade widening to a cut point, iron guard, long wrapped grip, ring with a rust-brown cloth
    Q, o = sk.Q[sk.i('weapon_r')], sk.p('weapon_r'); wp = lambda *q: qrot(Q, np.array(q, float)) + o; sk.chain('cl_', 'weapon_r', [wp(0, 0, -.262), wp(.01, -.105, -.290), wp(.012, -.22, -.305), wp(.010, -.33, -.312)], x=(1, 0, 0), kind='ribbon', stiff=[.05, .03, .02], damp=.93, g=.9, wind=1.1, r=.01)
    def dao():
        W = lambda v: sk.one(v, 'weapon_r'); z = np.array([.075, .20, .36, .52, .66, .77, .84, .885, .915]); bk = np.array([.026, .027, .029, .032, .036, .040, .036, .012, -.030]); ed = np.array([-.026, -.032, -.042, -.054, -.066, -.076, -.078, -.066, -.046]); th = np.array([.013, .012, .011, .010, .0095, .009, .0075, .005, .0015]); R = []
        for a_, y1, y0, t_ in zip(z, bk, ed, th): m = mix(y1, y0, .55); R.append([[t_ * .35, y1, a_], [t_ * .5, mix(y1, y0, .14), a_], [t_ * .5, m, a_], [0, y0, a_], [-t_ * .5, m, a_], [-t_ * .5, mix(y1, y0, .14), a_], [-t_ * .35, y1, a_]])
        b.a.add(P_('dblade', np.array(R), W, 'steel', True, 1.5, auto=np.stack([0 * z, (bk + ed) / 2, z], 1), fl=.80)); M = dict(col='#4b4c58'); BR = dict(col='#a57f45')
        for p in (SW.octa(W, 'dguard', .060, .046, .011, 'metal'), SW.ringpart(W, 'dhab', .078, .025, [(-.012, .85), (-.012, 1), (.016, .94), (.018, .6)], 'metal', 8, .8, oval=1.25), SW.ringpart(W, 'dferr', -.196, .0215, [(-.014, .9), (-.013, 1), (.012, 1), (.014, .9)], 'metal', 10, .8, oval=1.1), SW.torus(W, 'dring', np.array([0, 0, -.246]), .036, .0075, 'metal', 16, 6, 1.)): p.meta.update(**(BR if p.name in ('dferr', 'dhab') else M)); b.a.add(p)
        g = SW.ringpart(W, 'dgrip', 0, 1., [(-.200, 0), (-.200, .0175), (-.10, .0180), (.0, .0172), (.050, .0190), (.051, 0)], 'gear', 10, 1.2, oval=1.2); g.meta.update(col='#7b4632', fx=lambda c, rgb: over(over(rgb, tones('#7b4632')[1], ss(-.3, .8, np.sin(c.t * 2 * np.pi * 15 + c.s * 6.283)) * .9), tones('#7b4632')[2], ss(.7, 1., np.sin(c.t * 2 * np.pi * 15 + c.s * 6.283 + 2.4)) * .6)); b.a.add(g)
    b.weapon(dao)
    ids = sk.extra['cl_']['bones']; tip = sk.P[ids[-1]] + qrot(sk.Q[ids[-1]], np.array(sk.extra['cl_']['tip'])); P0 = np.array([sk.P[i] for i in ids] + [tip])
    for k, (dx, L, w0) in enumerate(((.010, 1., .030), (-.012, .78, .026))): q = P0[0] + (P0 - P0[0]) * L + np.array([[dx * t, 0, dx * t * .8] for t in (0, 1, 2.2, 3.4)]); W = lambda v, q=q: sk.along(v, [sk.names[i] for i in ids], P0, .04); p = lock(sk, f'cloth{k}', q, [.008, w0 * .8, w0, w0 * 1.1, w0 * 1.05], [.007, .006, .005, .004, .003], qrot(Q, np.array([1., .1, .0])), W, 6, 9, 'cloth', .9, p=3.); p.meta.update(col='#8b4a33', folds=[((.10, .05), (.13, .9)), ((.32, .05), (.29, .9)), ((.62, .05), (.66, .9)), ((.86, .05), (.84, .9))], fw=(.004, .005, .002), br=.05); b.a.add(p)
def captain():
    b = man('captain')
    sk, Y = b.sk, lambda t: float(b.Y(t)); S3 = 'spine_03'; yb = Y(.10)
    # coat: upper part, belt line, skirt on springs
    def upper(c, rgb):
        u = np.arctan2(c.p[:, 0], c.p[:, 2]) * .165; t = b.T(c.p[:, 1]); rgb = quilt(c, rgb, u, c.p[:, 1], on=ss(1.06, .98, t)); x, y = c.p[:, 0], c.p[:, 1]; aa = c.px * 1.3; fr = (c.n[:, 2] > .05) * 1.; e = .072 - x * 1.; B, D, L = tones(COAT); fl = fk(np.abs(x) - .076, aa) * fr      # smooth double-breasted front
        rgb = over(rgb, cloth_col(c, B, D, L, (.95, 1.05), .7, .05, [stroke(c, q, (.001, .010, .002), side=1 if k % 2 else -1) for k, q in enumerate(((((.47, .82), (.50, .72), (.49, .62)), ((.55, .52), (.52, .44), (.48, .40)), ((.46, .30), (.50, .24), (.54, .22)))))]), fl); rgb = over(rgb, INK, lk(np.abs(x) - .076, .0034, aa) * fr * .85); rgb = over(rgb, L, lk(np.abs(x) - .068, .0024, aa) * fr * .5)
        for g in (1, -1):
            for ty in (.30, .50, .70, .89): cx, cy = g * .046, Y(ty); d = ci(x, y, cx, cy, .0135); rgb = over(rgb, D * .7, fk(ci(x, y, cx + .003, cy - .005, .0135), aa * 1.6) * fr * .7); rgb = over(rgb, INK, fk(d - .003, aa) * fr); rgb = over(rgb, hexc('#8c6a3a'), fk(d, aa) * fr); rgb = over(rgb, hexc('#d9b679'), fk(ci(x, y, cx - .003, cy + .003, .0058), aa) * fr)
        sc = ss(.885, .895, t - .05 * ss(20, 90, np.degrees(np.abs(np.arctan2(x, c.p[:, 2]))))); S_ = '#6a7078'; w = np.sin((t * 26 + np.sin(u * 40) * .8)) * .5 + .5; q = mix(tones(S_)[1], tones(S_)[2], (w * .7)[:, None]); return over(over(rgb, q, sc), INK, lk(t - .890 - .05 * ss(20, 90, np.degrees(np.abs(np.arctan2(x, c.p[:, 2])))), .012, .01) * .8)
    b.coat('top', [(-.02, .062, .060, .052), (.10, .058, .056, .046), (.24, .058, .058, .044), (.40, .064, .066, .046), (.56, .068, .068, .044), (.66, .066, .064, .040)], COAT, 24, 1.0, fx=upper, neck=.074, folds=False)
    # (the scarf is painted on the top of the coat)
    r0 = b.ring(yb, .058, .056, .046); k = 1.0; T = [(yb + .03, r0[0], r0[1], r0[2], r0[3], 2.2)]
    for y, o in ((.92, .022), (.80, .046), (.64, .074), (.48, .094), (.34, .104)): T.append((y * yb / 1.06, r0[0] + o, r0[1] + o * .80, r0[2] + o * 1.02, r0[3] - o * .12, 2.15))
    def low(c, rgb):
        a = np.arctan2(c.p[:, 0], c.p[:, 2]); rgb = quilt(c, rgb, a * .215, c.p[:, 1], .058); p = c.part.meta['panel']; aa = c.px * 1.3; w, h = c.part.size
        if p == 'f': e = np.minimum(c.s, 1 - c.s) * w; ed = c.s * w if (np.abs(a)[c.s < .5].mean() if (c.s < .5).any() else 9) < 1. else (1 - c.s) * w; B, D, L = tones(COAT); rgb = over(rgb, B, fk(ed - .052, aa)); rgb = over(rgb, INK, lk(ed - .052, .0034, aa) * .85); rgb = over(rgb, L, lk(ed - .012, .0030, aa) * .5)
        x, y = c.p[:, 0], c.p[:, 1]
        for g in (1, -1): q = np.stack([(np.abs(a) - 1.02) * .20, y - yb + .19], 1); d = bx(q[:, 0], q[:, 1] - q[:, 0] * .10, 0, 0, .062, .024, .006); rgb = over(rgb, INK, fk(d - .003, aa) * (p == 'f')); rgb = over(rgb, tones(COAT)[0] * 1.02, fk(d, aa) * (p == 'f')); rgb = over(rgb, tones(COAT)[2], lk(d + .005, .0022, aa) * (p == 'f') * .6); break
        return rgb
    b.tails(T, yb + .03, (.375, .345, .315, .325), COAT, LIN, fx=low, fur=(.062, FUR), wind=.45, g=1.1, stiff=((.32, .17, .11), (.26, .13, .08)), fold=.018, front=(-2., 7.), top_a=(1.28, 1.12, .92, .98))
    b.belt(.115, .064, .016, LEA, buckle='#b98f4c', C=24, off=.004)
    straps(b)
    # shearling collar: stands behind the neck, opens in front and lies on the chest
    C = 25; dg = np.linspace(-176, 176, C) + 180.; a = np.radians(dg); d0 = np.abs((dg + 180) % 360 - 180); nz = sk.p('neck_01')[2]; yn = b.N; zz = np.where(np.arange(C) % 2, 1, -1); ff = ss(100, 18, d0); R_ = []
    for k, (rr, dy, zg) in enumerate(((.074, .066, 0), (.094, .080, .005), (.130, .066, .009), (.158, .026, .009), (.166, -.020, .009), (.150, -.052, .006))):
        q = rr + zz * zg * (1 if k % 2 else -1); yy = yn + dy - ff * (.040 + .070 * ss(0, 1, k / 3)) - np.exp(-(d0 / 24) ** 2) * (.030 + .110 * k / 5); p = np.stack([np.sin(a) * q * 1.14, yy + zz * zg * .7, nz + .004 + np.cos(a) * q * (1.02 - .06 * ff)], 1); u = ss(1.5, 3.5, k) * ss(120, 40, d0)
        for m in range(C):
            if u[m] > 0: pt = b.top.at(np.arctan2(p[m, 0], p[m, 2] - nz), min(p[m, 1], b.N - .01), .012 + (.030 if k in (2, 3) else .022 if k == 4 else 0.)); p[m] = mix(p[m], [mix(p[m, 0], pt[0], .6), p[m, 1], pt[2]], u[m])
        R_.append(p)
    b.a.add(P_('fcollar', np.array(R_), lambda v: sk.wt(v, 10, keep=('spine', 'neck', 'clavicle')), 'fur', False, 1.2, auto=np.array([0, yn - .02, nz]), col=FUR, tuft=(.036, .052)))
    # sleeves with fur cuffs, leather gloves on the hands
    def slv(c, rgb): S, E, H_ = arm_path(sk); w = c.part.size[0]; return quilt(c, rgb, c.s * w, c.t * c.part.size[1], w / round(w / .054), on=ss(.02, .10, c.t))
    b.sleeves(COAT, 1.36, 1.74, C=13, fx=slv, drop=.004, folds=SF)
    k = sk.k['arms']; R_ = [(u, a_ * k, b_ * k, c_ * k, 0.) for u, a_, b_, c_ in ((1.58, .050, .056, .052), (1.60, .062, .068, .064), (1.68, .068, .076, .071), (1.78, .067, .076, .070), (1.86, .060, .068, .062), (1.875, .040, .046, .042))]; G_, path, Tn, D_, N_ = sleeve(sk, 'fcuff', R_, 12); zz = np.where(np.arange(12) % 2, 1, -1)[None, :, None] * np.array([0, .05, .07, .07, .06, 0, 0])[:len(G_), None, None]; G_ = G_ + (G_ - path[:, None]) * zz; S, E, H_ = arm_path(sk); W = lambda v: sk.along(v, ['lowerarm_l', 'lowerarm_twist_01_l'], [E, mix(E, H_, .45), H_], .045); p = b.a.add(P_('fcuff_l', G_, W, 'fur', True, 1.1, auto=path, col=FUR, tuft=(.034, .046))); b.a.add(p.mirror('fcuff_r', sk)); b.hands('near')
    # legs: padded trousers, cloth wrapped felt boots
    def leg(c, rgb): w = c.part.size[0]; return quilt(c, rgb, c.s * w, c.t * c.part.size[1], w / round(w / .06), on=.8)
    b.trousers('#574a34', .86, 1.46, bag=.012, fx=leg, folds=False)
    def wrapfx(c, rgb): h = c.part.size[1]; v = (c.t * h - c.s * .040) / .040; f = v % 1; rgb = over(rgb, tones(WRAP)[1], ss(.55, 1., f) * .75); rgb = over(rgb, tones(WRAP)[2], np.exp(-((f - .30) / .12) ** 2) * .5); return over(rgb, INK, lk(np.minimum(f, 1 - f), .07, .05) * .7)
    b.shaft(WRAP, 1.28, 1.99, .86, C=12, fx=wrapfx, dens=.9); b.shoes('#4a3426', 'boot')
    # head: clean face, short dark hair, fur hat with side flaps on springs
    b.head(2.4, .056, cap=.020, rows=(0, .3, 1.)); H = b.H; b.col = dict(hair='#2b2830', hair_d='#17151c', hair_l='#5d5866'); b.locks([([(74 * g, .66, .016), (72 * g, .50, .026), (71 * g, .36, .022)], [.034, .032, .012], [.010, .010, .004]) for g in (1, -1)])
    def crown(c, rgb): q = H.local(c.p); u = np.arctan2(q[:, 0], q[:, 2]) * .40; aa = c.px / H.H * 1.3; m = np.min([np.abs((u - x + 1.2566) % 2.5133 - 1.2566) for x in (0, .628, 1.2566, -.628)], 0); return over(rgb, INK, lk(m, .010, aa) * ss(1.14, 1.08, q[:, 1]) * .7)
    b.hat('hatc', [(.80, .420, .440, .470), (.98, .415, .430, .465), (1.09, .360, .375, .410), (1.145, .230, .240, .270), (1.165, .09, .095, .11), (1.167, 0, 0, 0)], 'cloth', 16, .05, crown, 1., -.01, col=COAT2, br=.05)
    # fur band: low on the nape, high at the sides (ear flaps tied up), a separate flap over the brow
    zz = np.where(np.arange(24) % 2, 1, -1); nk = lambda t: -.150 * ss(75, 150, np.degrees(np.abs((t + np.pi) % (2 * np.pi) - np.pi))); sd = lambda t: .070 * np.exp(-((np.degrees(np.abs((t + np.pi) % (2 * np.pi) - np.pi)) - 92) / 34) ** 2); b.hat('hatf', [(.585, .398, .418, .452, 2.15, lambda t: nk(t) + zz * -.010), (.592, .450, .468, .505, 2.15, lambda t: nk(t) + zz * -.012), (.680, .486, .496, .540, 2.15, lambda t: nk(t) * .8 + zz * .008), (.820, .502, .492, .552, 2.2, lambda t: nk(t) * .3 + sd(t) * .5 + zz * -.006), (.950, .498, .478, .538, 2.2, lambda t: sd(t) + zz * .012), (.975, .452, .440, .492, 2.15, lambda t: sd(t) + zz * -.008), (.930, .418, .420, .465, 2.15, lambda t: sd(t) * .6)], 'fur', 24, .060, None, 1.2, -.01, col=FUR, tuft=(.034, .046))
    a = np.radians(np.linspace(-44, 44, 11)); e = np.cos(np.linspace(-np.pi / 2, np.pi / 2, 11)) ** .5; zf_ = np.where(np.arange(11) % 2, 1, -1) * .012; q = lambda y, o, k=0.: H.base(a, np.full(11, y), o) + np.stack([0 * a, (y - .70) * (e - 1) * .35 + zf_ * k, 0 * a], 1); b.a.add(P_('hatfl', H.world(np.array([q(.655, .125), q(.680, .182), q(.800, .212), q(.950, .222, 1), q(1.050, .206, 1), q(1.035, .140), q(.90, .115)])), lambda v: sk.one(v, 'head'), 'fur', False, 1.2, auto=H.world(np.array([0, .84, .20])), col=FUR, tuft=(.034, .046)))
    for g in (1, -1): r0 = H.world(np.array([[g * .30, 1.045, -.02], [g * .14, 1.185, -.035], [g * .02, 1.195, -.04]])); b.rod(f'tie{g}', r0, .0055, 'head', '#c9b48a', 4, 5, up=(0, 0, 1))
    broadsword(b); return b
SUM, SUM2, LIN2, WRAP2 = '#aea06c', '#95895a', '#857a50', '#b3a47c'
def captain_s():
    """the same man in the summer of 1953: a light unlined cotton coat with rolled sleeves, a towel round the neck, a soft cap without any badge"""
    from ally import scarf
    b = man('captain_s'); sk, Y = b.sk, lambda t: float(b.Y(t)); yb = Y(.10)
    b.coat('top', [(-.02, .046, .048, .042), (.10, .040, .042, .034), (.24, .042, .044, .034), (.40, .048, .052, .036), (.56, .052, .054, .036), (.66, .052, .052, .034)], SUM, 22, 1.0, fx=jacket_fx(b, SUM, btn='#5f4d30', pockets=((.60, .088, .044, .046),), low=(), n=4, y0=.18, y1=.84, hem=False, vee=.80), neck=.070)
    r0 = b.ring(yb, .042, .044, .036); T = [(yb + .03, r0[0], r0[1], r0[2], r0[3], 2.2)]
    for y, o in ((.92, .014), (.80, .032), (.64, .056), (.48, .076), (.36, .088)): T.append((y * yb / 1.06, r0[0] + o, r0[1] + o * .80, r0[2] + o * 1.02, r0[3] - o * .12, 2.15))
    def low(c, rgb):
        a = np.arctan2(c.p[:, 0], c.p[:, 2]); p = c.part.meta['panel']; aa = c.px * 1.3; w, h = c.part.size; B, D, L = tones(SUM); u = np.abs(a)
        for x in (.62, 1.36, 2.12, 2.74): e = u - x - .10 * (yb - c.p[:, 1]); rgb = over(rgb, D, np.exp(-(e / .085) ** 2) * ss(yb, yb - .30, c.p[:, 1]) * .55); rgb = over(rgb, L, np.exp(-((e - .15) / .06) ** 2) * ss(yb, yb - .30, c.p[:, 1]) * .45)
        if p == 'f': ed = c.s * w if (u[c.s < .5].mean() if (c.s < .5).any() else 9) < 1. else (1 - c.s) * w; rgb = over(rgb, INK, lk(ed - .034, .0030, aa) * .7); rgb = over(rgb, L, lk(ed - .010, .0030, aa) * .6); q = np.stack([(u - 1.02) * .20, c.p[:, 1] - yb + .17], 1); d = bx(q[:, 0], q[:, 1], 0, 0, .058, .050, .010); rgb = over(rgb, INK, lk(d, .0034, aa) * .8); fl = bx(q[:, 0], q[:, 1], 0, .036, .062, .020, .006); rgb = over(over(rgb, B * 1.03, fk(fl, aa)), INK, lk(fl, .0032, aa) * .8)
        hh = (1 - c.t) * h if c.part.v[0, 1] > c.part.v[-1, 1] else c.t * h; return over(rgb, INK, lk(hh - .026, .0024, aa) * .6)
    b.tails(T, yb + .03, (.455, .42, .40, .41), SUM, LIN2, fx=low, wind=.62, g=.95, stiff=((.24, .13, .08), (.20, .10, .06)), fold=.024, thick=.008, front=(1., 11.), top_a=(1.28, 1.12, .92, .98))
    b.belt(.115, .062, .014, LEA, buckle='#b98f4c', C=22, off=.004); straps(b)
    b.shirtcollar(SUM, .058, point=.034, open_=24.); scarf(b, '#e6ddc6', .084, .026, side=-20, lift=.012)
    b.sleeves(SUM, 1.24, 1.10, C=12, roll=.16, drop=.004); b.forearms(1.28); b.hands('near')
    b.trousers(SUM2, .90, 1.46, bag=.014, gather=.68)
    def wrapfx(c, rgb): h = c.part.size[1]; v = (c.t * h - c.s * .040) / .040; f = v % 1; rgb = over(rgb, tones(WRAP2)[1], ss(.55, 1., f) * .75); rgb = over(rgb, tones(WRAP2)[2], np.exp(-((f - .30) / .12) ** 2) * .5); return over(rgb, INK, lk(np.minimum(f, 1 - f), .07, .05) * .7)
    b.shaft(WRAP2, 1.28, 1.99, .86, C=12, fx=wrapfx, dens=.9); b.shoes('#5d5034', 'shoe')
    b.head(2.4, .056, cap=.020, rows=(0, .3, 1.)); H = b.H; b.col = dict(hair='#2b2830', hair_d='#17151c', hair_l='#5d5866'); b.locks([([(74 * g, .66, .016), (72 * g, .50, .026), (71 * g, .36, .022)], [.034, .032, .012], [.010, .010, .004]) for g in (1, -1)])
    def capfx(c, rgb): q = H.local(c.p); aa = c.px / H.H * 1.3; e = q[:, 1] - .09 * q[:, 2]; B, D, L = tones(SUM); rgb = over(rgb, D, fk(np.abs(e - .745) - .036, aa) * .22); return over(rgb, INK, lk(e - .785, .0055, aa) * .75)
    b.hat('cap', [(.700, .340, .386, .430), (.692, .368, .412, .458), (.785, .374, .418, .462), (.835, .424, .456, .486, 2.1), (.905, .448, .474, .506, 2.1), (.966, .415, .428, .466, 2.05), (1.002, .22, .23, .26, 2.), (1.008, 0, 0, 0)], 'cloth', 18, .09, capfx, 1.2, -.012, col=SUM, br=.05, folds=[((.1, .62), (.18, .70), (.27, .64)), ((.6, .64), (.7, .71), (.78, .63)), ((.36, .60), (.43, .66), (.5, .61)), ((.84, .60), (.90, .67), (.97, .61))])
    b.visor(SUM2, .700, (.356, .398), .170, 58, .062, tilt=.09); broadsword(b); return b
if __name__ == '__main__':
    for n, f in (('captain', captain), ('captain_s', captain_s)):
        if n in sys.argv[1:] or (n == 'captain' and not [x for x in sys.argv[1:] if not x.startswith('-')]): f().finish(fast='--fast' in sys.argv, out=None if '--dry' in sys.argv else f'boss/{n}')      # ./run.sh boss.py [captain] [captain_s] [--fast] [--dry]
