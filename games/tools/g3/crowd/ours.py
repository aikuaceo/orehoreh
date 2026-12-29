"""ours.py: guns, clothes and gear of our side, shared by f_rok.py and f_west.py"""
from gearbox import *
# ================================================================== guns
# what is worn over what (1 = the game draws it 1.2 cm closer to the camera): straps and collars never sink into a padded coat
LAY_OURS = {**{k: 1 for k in ('belt', 'beltw', 'beltg', 'bando', 'bandos', 'bando2', 'scarf', 'arm', 'arms')}, **{k: 3 for k in ('bandow', 'bandog', 'mit')}, 'scarfw': 2, 'scarfg': 2}
def gar(b, grp='m1', wood='#8a4f2b', steel='#454a52', sling='#9a8a58'):
    """eight shot rifle: long stock, bare muzzle with the gas tube below"""
    rifle(b, grp, 1.10, wood, steel, .50, 1.10, None, False, sling, (.30, .49), back=-.31); b.weapon(lambda: b.q((2, 5), None).rod('gas', [(0, .030, .47), (0, .030, .66)], .0125, 'weapon_r', steel, 6, up=(0, 1, 0))); return b
def carb(b, grp='carb', wood='#8f5630', steel='#454a52', sling='#9a8a58'):
    """short light rifle with a straight magazine"""
    return rifle(b, grp, .92, wood, steel, .40, .98, (.028, .130, .050, .080), False, sling, (.385,), back=-.30)
def enf(b, grp='enf', wood='#9a6034', steel='#4a4d58', sling='#a5966a', fore=.70):
    """bolt action rifle wooded to the muzzle, ten shot magazine in front of the trigger"""
    rifle(b, grp, 1.06, wood, steel, fore, 1.12, (.032, .085, .078, .085), True, sling, (.34, .68), back=-.31); return b
def mas(b, grp='mas', wood='#7d5434', steel='#4c505c', sling='#7a5a3a'): return rifle(b, grp, 1.02, wood, steel, .48, 1.12, None, True, sling, (.28, .47), back=-.31)
def autor(b, grp='bar', wood='#7f4a2a', steel='#3f434e'):
    """heavy automatic rifle: steel body, box magazine, folded legs under the barrel"""
    W = 'weapon_r'; b.g(grp, 7)
    def f():
        b.q((5, 6), (3, 4)).rod('stock', [(0, .030, -.08), (0, .012, -.15), (0, -.006, -.23), (0, -.030, -.33)], np.array([.024, .024, .031, .040]), W, wood, 8, 12, up=(0, 1, 0), fx=grainy())
        b.q((4, 4), (4, 4)).box('body', (0, .046, .055), (.042, .082, .300), W, steel, C=4, p=8., edge=.10); b.q((4, 4), (4, 4)).box('mag', (0, -.060, .085), (.030, .150, .080), W, steel, C=4, p=8.); b.q((3, 6), (2, 4)).rod('fore', [(0, .040, .20), (0, .042, .30), (0, .046, .43)], [.030, .033, .026], W, wood, 7, up=(0, 1, 0), fx=grainy())
        b.q((3, 5), (2, 3)).rod('barrel', [(0, .056, .40), (0, .056, .60), (0, .056, .84)], [.0145, .0130, .0125], W, steel, 6, up=(0, 1, 0)); b.q((2, 4), None).rod('gas', [(0, .024, .42), (0, .024, .66)], .012, W, steel, 5, up=(0, 1, 0)); b.q((2, 4), None).rod('muz', [(0, .056, .80), (0, .056, .86)], .018, W, steel, 6, up=(0, 1, 0))
        for g in (1, -1): b.q((2, 3), None).rod(f'leg{g}', [(.012 * g, .036, .72), (.026 * g, .008, .46)], .0070, W, steel, 4, up=(0, 1, 0))
        b.q((3, 4), None, hull=False).rod('grip', [(0, .000, -.02), (0, -.050, -.045)], [.018, .016], W, wood, 6, up=(0, 0, 1))
    b.weapon(f); return b
def blade(b, grp, z0, z1, col='#c3cad6', y=.028):
    """knife shaped bayonet"""
    b.g(grp, 7, (4, 4), (3, 3)); b.weapon(lambda: b.rod('blade', [(0, y, z0), (0, y, z0 + .09), (0, y + .002, z1 - .05), (0, y + .006, z1)], [.0165, .0185, .0165, .0015], 'weapon_r', col, 4, up=(0, 1, 0), oval=.45, fx=lambda c, rgb: over(over(rgb, np.ones(3), ss(.2, .8, c.n[:, 1]) * .55), hexc('#4a4038'), fk(c.t - .16, .02)))); return b
# ================================================================== clothes
def utility(b, grp, col, r=1.0, vee=.84, vcol='#c9c39d', pockets=((.62, .086, .046, .050),), low=(), end=1.88, btn='#4d4a30', collar=.050, more=None, roll=0., hem=-.24, C=12):
    """cotton field jacket or shirt with a turned down collar, open at the throat"""
    k = .030 * r; b.g(grp, 1, TP0, TP1).coat('top', [(hem, k + .016, k + .018, k + .014), (hem * .5, k + .008, k + .010, k + .008), (.02, k, k + .003, k + .002), (.17, k - .012, k - .007, k - .008), (.33, k - .002, k + .002, k), (.50, k + .004, k + .007, k + .003), (.62, k + .003, k + .004, k - .002)], col, 20, 1., fx=jacket_fx(b, col, btn=btn, pockets=pockets, low=low, n=5, y0=.02, y1=.80 if vee else .96, vee=vee, vcol=vcol, more=more), neck=.064)
    b.q((4, 9), (2, 5), hull=False).shirtcollar(col, collar, 14, point=.040); sleeve_(b, col, end, roll, C); return b
def sleeve_(b, col, end=1.88, roll=0., C=12, r=1.14):
    if not roll: b.q(SL0, SL1).sleeves(col, r, end, C=C); return b
    e = sum(u < end - .05 for u in (-.36, -.14, .05, .34, .66, .96, 1.12, 1.42, 1.70)); b.q(((0, 2, 4) + ((6,) if e > 6 else ()) + (e, e + 1, e + 2), 8), ((0, 3, e, e + 1), 4)).sleeves(col, r + .02, end, C=C, roll=.24 * roll)
    for p in b.a.parts[-2:]: V = p.v.reshape(p.meta['grid'].shape); V[-1] = V[-1].mean(0) + (V[-1] - V[-1].mean(0)) * .66; p.v = V.reshape(-1, 3)      # the cuff closes round the arm
    b.q((3, 7), (2, 4)).forearms(1.18); return b
def tuple_light(c, k=1.12): v = np.clip(hexc(c) * k, 0, 1); return '#%02x%02x%02x' % tuple(int(round(x * 255)) for x in v)
def hipbag(b, grp, col='#a59867', deg=78, t=-.02, sg=-1, size=(.165, .150, .075)): return satchel(b, grp, col, deg, t, size, True, sg)
def fieldpack(b, grp, col='#98905e', roll='#7d8a5a', size=(.25, .27, .115), tool=False, t=.52):
    backpack(b, grp, col, size, t, roll=roll, strap='#8d8052')
    if tool: p, n = b.on(180, float(b.Y(t)), size[2] + .035); b.q((3, 5), None); b.box('spade', p + np.array([.0, -.02, 0]), (.090, .130, .022), b.wbody, '#5b6340', C=6, p=3., edge=.2); b.rod('handle', [p + np.array([0, .04, 0]), p + np.array([0, .20, .015])], .011, b.wbody, '#a0733f', 5, up=(1, 0, 0))
    return b
'''packs'''
def schoolcap(b, grp, col='#343644', badge='#d9b25c'):
    """school cap: flat round top, black peak, plain round badge"""
    b.g(grp, 5, (6, 12), (4, 7)); y = .705
    def f(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; e = q[:, 1] - .09 * q[:, 2]; B, D, L = tones(col); rgb = over(rgb, D, fk(np.abs(e - (y + .040)) - .036, aa) * .5); rgb = over(rgb, INK, lk(e - (y + .084), .009, aa) * .8); rgb = over(rgb, L, np.exp(-((q[:, 1] - 1.01) / .05) ** 2) * .6); d = np.hypot(q[:, 0], q[:, 1] - .845) - .045; on = q[:, 2] > .1; return over(over(rgb, INK, fk(d - .012, aa) * on), hexc(badge), fk(d, aa) * on)
    b.hat('scap', [(y, .344, .388, .434), (y - .006, .372, .416, .462), (y + .090, .380, .424, .466), (y + .165, .438, .478, .500, 2.1), (y + .220, .448, .486, .500, 2.1), (y + .262, .400, .430, .450, 2.05), (y + .278, .22, .24, .25, 2.), (y + .282, 0, 0, 0)], 'cloth', 16, .10, f, 1.0, -.012, col=col, br=.04); b.q((3, 6), (2, 3)).visor('#23222e', y + .010, (.362, .406), .140, 58, .068, 9, 'visor', .09, fx=lambda c, rgb: over(rgb, hexc('#8a8ea8'), np.exp(-((c.s - .36) / .05) ** 2) * ss(.2, .6, c.n[:, 1]) * .7)); return b
def headband(b, grp, col='#f3efe4', tails=True, y=.700):
    """plain cloth band round the head, knotted behind"""
    b.g(grp, 2, (4, 12), (2, 7)); t = .10
    def f(c, rgb): q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); return over(rgb, tones(col)[1], ss(.5, 1., np.sin(a * 9 + q[:, 1] * 60)) * .35)
    b.hat('hband', [(y - .006, .345, .390, .425), (y, .372, .416, .446), (y + .090, .374, .418, .454), (y + .098, .345, .390, .425)], 'cloth', 16, t, f, 1.0, -.012, col=col, br=.03)
    if tails:
        for j, (d, L_) in enumerate(((170, .30), (192, .24))): b.q((3, 4), None).a.add(skull_lock(b.H, b.sk, f'ht{j}', [(d, .70, .030), (d + 3, .55, .060), (d + 6, .70 - L_ - .06, .075)], [.050, .085, .100], [.012] * 3, 'head', 6, 'cloth', .8, 4, 3., col=col))
    return b
def crophair(b, grp, col='#2b2730', y=.735, tilt=.16, k=1.):
    """short cropped hair as one smooth cap (men without a hat)"""
    b.g(grp, 0, (5, 12), (3, 7)); B, D, L = tones(col, .5, .3)
    def f(c, rgb): q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); rgb = over(rgb, D, ss(.35, .9, noise(np.c_[a * 3, q[:, 1] * 2.2, 0 * a], 7.)) * .6); return over(rgb, hexc('#6d6a88'), np.exp(-((q[:, 1] - .93) / .040) ** 2) * ss(-.2, .7, np.cos(a - .6)) * .55)
    b.hat('crop', [(y - .02, .318 * k, .330 * k, .420 * k), (y, .338 * k, .356 * k, .446 * k), (y + .10, .338 * k, .362 * k, .440 * k), (y + .19, .278 * k, .310 * k, .366 * k), (y + .25, .175 * k, .195 * k, .235 * k), (y + .275, 0, 0, 0)], 'cloth', 16, tilt, f, 1.0, -.012, col=col, br=.05); return b
def knitcap(b, grp, col='#7c8a72'):
    """woollen cap with a turned up edge"""
    b.g(grp, 5, (6, 12), (4, 7)); y = .690
    def f(c, rgb): q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); e = q[:, 1] - .09 * q[:, 2]; B, D, L = tones(col); rgb = over(rgb, D, ss(.35, .9, np.sin(a * 24)) * .45); return over(rgb, INK, lk(e - (y + .125), .010, c.px / b.H.H * 1.3) * .75)
    b.hat('knit', [(y, .346, .390, .430), (y - .006, .378, .424, .462), (y + .118, .386, .432, .470), (y + .140, .366, .410, .452), (y + .250, .322, .350, .390, 2.05), (y + .335, .190, .205, .230, 2.), (y + .365, 0, 0, 0)], 'cloth', 16, .09, f, 1.0, -.012, col=col, br=.05); return b
# ================================================================== winter things, boots, hats of the nations
def share(b, new, old):
    """the group `new` uses the pictures of the group `old` (same things built over another coat)"""
    own = {p.name for p in b.a.parts}
    for p in b.a.parts:
        if p.meta['grp'] == new and not p.rect_of and f"{old}.{p.name.split('.', 1)[1]}" in own: p.rect_of = f"{old}.{p.name.split('.', 1)[1]}"
        elif p.meta['grp'] == new and p.rect_of and p.rect_of.startswith(new + '.') and f"{old}.{p.rect_of.split('.', 1)[1]}" in own: p.rect_of = f"{old}.{p.rect_of.split('.', 1)[1]}"
    return b
def mitts(b, grp, col, left='support', right='grip'):
    b.fists(grp, left, right, near=64)
    for p in b.a.parts:
        if p.meta['grp'] == grp: p.meta.update(reg=1, col=col, br=.05); p.paint = 'cloth'
    return b
def cboot(b, grp, col='#6b4329', cuff='#7c5133', top=1.46):
    """ankle boots with a high leather cuff and two buckles"""
    def f(c, rgb): h = c.part.size[1]; aa = c.px * 1.3; rgb = over(rgb, INK, np.max([lk((c.t - t) * h, .0050, aa) for t in (.34, .62)], 0) * .85); rgb = over(rgb, tones(cuff)[2], np.max([lk((c.t - t) * h + .012, .008, aa) for t in (.34, .62)], 0) * .6); return over(rgb, hexc('#d6c08a'), np.max([fk(ci(((c.s - .30 + .5) % 1 - .5) * c.part.size[0], (c.t - t) * h, 0, 0, .010), aa) for t in (.34, .62)], 0))
    b.g(grp, 0, (3, 7), (2, 4)).shaft(cuff, top, 1.99, 1.02, fx=f, roll=.03); b.g(grp, 0, (8, 7), (4, 4)).shoes(col, 'boot', C=9); return b
def furroll(b, grp, col, r=.092, h=.070, lod=((5, 12), (3, 6)), front=.050):
    """thick soft fur roll round the neck, lower in front"""
    nz = b.sk.p('neck_01')[2] + .004; y = b.N + .012; C = 18; a = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; fr = .5 + .5 * np.cos(a); wv = .006 * np.sin(a * 5 + .7)
    R = lambda rr, yy: np.stack([np.sin(a) * (rr + wv) * 1.06, y + yy - fr ** 1.5 * front + wv, nz + np.cos(a) * (rr + wv) * 1.04 + .020 * fr], 1); G_ = np.array([R(r + .004, -.040), R(r + .044, -.030), R(r + .060, h * .25), R(r + .040, h * .82), R(r + .002, h), R(r - .020, h * .7)])
    b.g(grp, 0, *lod).a.add(P_('froll', G_, lambda v: b.sk.wt(v, 9, keep=('spine', 'neck', 'clavicle')), 'fur', True, .9, col=col, tuft=(.030, .040), dk=.74, li=.5)); return b
def earflaps(b, grp, col=None, cloth='#7d8662'):
    """fur ear flaps of the cap worn below a helmet"""
    b.g(grp, 5, (5, 5), (3, 4))
    for g in (1, -1): b.a.add(same(f'{grp}.ef1' if g < 0 else None, skull_lock(b.H, b.sk, f'ef{g}', [(92 * g, .70, .062), (90 * g, .50, .078), (86 * g, .28, .074), (80 * g, .08, .064), (76 * g, -.02, .052)], [.130, .165, .160, .115, .045], [.030, .038, .038, .030, .012], 'head', 7, 'fur', .8, 6, 2.6, col=col or CREAM, tuft=(.036, .046))))
    return b
CREAM = '#ece4cd'
def parka(b, grp, col='#7f8a68', fur=CREAM, hem=-.46, toggles=(.34, .52, .70)):
    """long smooth parka with a hood on the back, light fur round the neck and at the cuffs (ours)"""
    from winter import parka_fx, hood; P = parka_fx(b, col, toggles=toggles); b.g(grp, 1, TP0, TP1).coat('top', [(hem, .082, .082, .076), (hem * .5, .074, .076, .070), (-.02, .062, .066, .060), (.16, .050, .054, .050), (.33, .058, .062, .056), (.50, .062, .066, .056), (.62, .060, .062, .050)], col, 20, 1., fx=P, neck=.076)
    cf = lambda c, rgb: over(b.f_sleeve(c, rgb), hexc(fur) * (.90 + .16 * noise(c.p, 70.))[:, None], fk(.93 - c.t, .012)); b.q(SL0, SL1).sleeves(col, 1.46, 1.87, C=12, fx=cf); b.q(((0, 2, 4, 6), 7), (3, 4), hull=True); hood(b, col); furroll(b, grp, fur); return b
def greatcoat(b, grp, col='#7c8468', btn='#d9b566', lapel=True):
    """long double breasted woollen coat, two rows of buttons, wide collar"""
    Y = lambda t: float(b.Y(t)); B, D, L = tones(col)
    def f(c, rgb):
        x, y = c.p[:, 0], c.p[:, 1]; aa = c.px * 1.3; fr = c.n[:, 2] > .1; rgb = over(rgb, INK, lk(x - .052, .0040, aa) * fr * .85); rgb = over(rgb, L, lk(x - .043, .0040, aa) * fr * .5)
        for t in (.14, .32, .50, .68):
            for g in (1, -1): q = ci(x, y, .036 * g - .006, Y(t), .0115); rgb = over(over(rgb, INK, fk(q - .003, aa) * fr), hexc(btn), fk(q, aa) * fr)
        return rgb
    b.g(grp, 1, TP0, TP1).coat('top', [(-.12, .056, .056, .054), (-.04, .050, .050, .048), (.06, .042, .044, .042), (.17, .028, .032, .030), (.33, .038, .042, .038), (.50, .044, .048, .042), (.62, .042, .044, .036)], col, 20, 1., fx=f, neck=.070); b.q((4, 9), (2, 5), hull=False).shirtcollar(col, .066, 14, point=.050, stand=.044); b.q(SL0, SL1).sleeves(col, 1.28, 1.88, C=12)
    ro = b.ring(Y(-.02), .048, .048, .046); lo = float(b.sk.p('foot_l')[1]) + .235
    def sf(c, rgb): x = c.p[:, 0]; aa = c.px * 1.3; fr = c.n[:, 2] > .05; h = c.p[:, 1] - lo; rgb = over(rgb, INK, lk(x - .052 - .05 * ss(.5, 0, h), .0050, aa) * fr * .9); rgb = over(rgb, D, ss(.2, .9, np.cos(np.arctan2(x, c.p[:, 2]) * 7 + 1.)) * ss(.62, .0, h) * .55); rgb = over(rgb, INK, lk(np.abs(x) - .150 - .08 * (h - .3), .0045, aa) * fr * ss(.30, .34, h) * ss(.44, .40, h) * .7); return over(rgb, INK, lk(h - .026, .0045, aa) * .5)
    b.q((6, 12), (4, 7)); skirt(b, 'skirt', Y(.00), lo, ro[:3], (.285, .275, .265), col, sf); return b
def beretcap(b, grp, col='#2f3a58', side=-1, y=.715, band='#2a2522', badge=None):
    """soft beret pulled over one ear"""
    b.g(grp, 5, (6, 12), (4, 7)); sag = lambda a, u: (lambda th: a * np.clip(np.sin(th) * side, 0, 1) ** 1.3 * -1 + u * np.clip(-np.sin(th) * side, 0, 1))
    def f(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; e = q[:, 1] - .06 * q[:, 2]; rgb = over(rgb, hexc(band), fk(e - (y + .034), aa)); B, D, L = tones(col, .5, .30); rgb = over(rgb, D, ss(y + .18, y + .05, e) * .40); rgb = over(rgb, L, np.exp(-((q[:, 0] * -side - .10) / .12) ** 2 - ((q[:, 1] - 1.0) / .07) ** 2) * .6); return badge(c, rgb) if badge else rgb
    b.hat('beret', [(y - .010, .340, .384, .432), (y - .014, .372, .412, .460), (y + .044, .376, .416, .462), (y + .088, .478, .462, .505, 2.1, sag(.070, .030)), (y + .150, .510, .478, .520, 2.1, sag(.100, .055)), (y + .235, .430, .405, .445, 2.05, sag(.075, .055)), (y + .285, .225, .225, .245, 2., sag(.040, .035)), (y + .300, 0, 0, 0)], 'cloth', 16, .06, f, 1.1, -.01, col=col, br=.04); return b
def mk2(b, grp, col='#6d7450', y=.655, net=False):
    """wide flat steel helmet of the Commonwealth"""
    b.g(grp, 6, (6, 13), (4, 8))
    def f(c, rgb):
        q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 0], q[:, 2]); B, D, L = tones(col, .5, .30); rgb = over(rgb, D, ss(.45, .40, r) * ss(y + .12, y + .02, q[:, 1]) * .60); rgb = over(rgb, L, np.exp(-((q[:, 1] - .93) / .05) ** 2) * ss(-.1, .5, np.cos(a - .5)) * .6); rgb = over(rgb, INK, lk(r - .570, .009, aa) * .7)
        if net: g = .075; u = a * .45; w = np.minimum(np.abs(((u + r) / g) % 1 - .5), np.abs(((u - r) / g) % 1 - .5)) * g; ro = ss(.10, .20, r); rgb = over(rgb, D * .7, fk(w - .0075, aa) * ro * .9); rgb = over(rgb, L, fk(w - .0030, aa) * ro * .5)
        return rgb
    b.hat('helmet', [(y + .040, .374, .402, .428), (y - .012, .565, .585, .590), (y + .006, .598, .620, .620), (y + .036, .565, .585, .590), (y + .090, .414, .434, .458), (y + .195, .388, .405, .435), (y + .305, .320, .334, .362), (y + .390, .198, .208, .228), (y + .420, 0, 0, 0)], 'cloth', 18, .05, f, 1.1, -.01, col=col, br=.03); b.g(grp, 0, (4, 3), None, hull=False)
    for g in (1, -1): b.a.add(skull_lock(b.H, b.sk, f'chin{g}', [(82 * g, .60, .046), (76 * g, .40, .036), (62 * g, .22, .036), (34 * g, .075, .036), (0, .000, .036)], [.024, .020, .018, .018, .018], [.007] * 5, 'head', 8, 'gear', .6, 4, 3., col='#5a5136'))
    return b
def slouch(b, grp, col='#a3946c', side=1, y=.700, band='#6d6344'):
    """broad felt hat with one brim pinned up"""
    b.g(grp, 5, ((0, 1, 2, 4, 6, 7, 8, 9), 14), ((1, 2, 4, 6, 9), 8)); up = lambda k: (lambda th: k * np.clip(np.sin(th) * side, 0, 1) ** 1.6 - k * .10 * np.abs(np.cos(th)) ** 4)
    def f(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; r = np.hypot(q[:, 0], q[:, 2]); e = q[:, 1] - .05 * q[:, 2]; B, D, L = tones(col); rgb = over(rgb, D, ss(.60, .44, r) * ss(y + .06, y, e) * .5); return over(rgb, hexc(band), fk(np.abs(e - (y + .080)) - .042, aa) * fk(r - .48, aa))
    b.hat('slouch', [(y + .020, .348, .388, .438), (y - .004, .600, .640, .660, 2.1, up(.34)), (y + .016, .628, .668, .688, 2.1, up(.36)), (y + .034, .590, .630, .650, 2.1, up(.33)), (y + .036, .392, .432, .474), (y + .130, .382, .419, .459), (y + .270, .336, .378, .406, 2.05), (y + .330, .236, .276, .296, 2.), (y + .305, .100, .130, .140, 2.), (y + .300, 0, 0, 0)], 'cloth', 20, .05, f, 1.1, -.01, col=col, br=.04); return b
def web37(b, grp, col='#b3b68d', cross=True):
    """belt, two large front pouches and shoulder straps"""
    Y = lambda t: float(b.Y(t)); beltset(b, grp, col, '#b9a66a', .056, .170, (), .012); b.g(grp, 0, (4, 6), (4, 4))
    for i, d in enumerate((31, -31)): p, n = b.on(d, Y(.27), .034); X = unit(np.cross([0, 1, 0], n)); b.box(f'bp{i}', p, (.098, .165, .056), lambda v: b.sk.wt(v, 10, keep=('spine', 'pelvis')), col, np.stack([X, [0, 1, 0], n], 1), C=4, p=9., edge=.14, rect_of=f'{grp}.bp0' if i else None, fx=lambda c, rgb: over(over(over(rgb, INK, lk(c.q[:, 1] - .020, .0045, c.px * 1.3) * (c.face == 2) * .85), tones(col)[2], ss(.020, .05, c.q[:, 1]) * (c.face == 2) * .4), hexc('#c9b06a'), fk(ci(c.q[:, 0], c.q[:, 1], 0, .006, .0085), c.px * 1.3) * (c.face == 2)))
    b.q((8, 3), (5, 3), hull=False)
    for i, g in enumerate((1, -1)): b.band(f'st{i}', [(27 * g, .40), (30 * g, .62), (34 * g, .84), (46 * g, .99), (76 * g, 1.045), (112 * g, 1.02), (142 * g, .88), (168 * g, .66), (190 * g, .42), (206 * g, .19)], .040, .010, col, .014 + .004 * i, 20, 4, paint='gear', br=.05)
    return b
def armletter(b, grp, of='top', text='의', col='#f3efe4', ink='#1f3f86', side='l'):
    """white band with a letter (never a red cross)"""
    bluearm(b, grp, of, col, .0075, (3, 4), (.02, 1.0), side); from ally import textmask; im = textmask(text); p = b.a.parts[-1]; g = p.meta['grid'][0][:-1]; d = np.array([.80 if side == 'l' else -.80, 0, .60]); s0 = float(np.argmax((g - g.mean(0)) @ d)) / len(g)      # the letter looks outward and a little to the front
    def fx(c, rgb): w, h = p.size; x = ((c.s - s0 + .5) % 1 - .5) * w; y = (c.t - .5) * h; s_ = h * .92; q = im[np.clip(((y / s_ + .5) * 128).astype(int), 0, 127), np.clip(((.5 - x / s_) * 128).astype(int), 0, 127)] * (np.abs(x) < s_ / 2) * (np.abs(y) < s_ / 2); return over(rgb, hexc(ink), q)
    p.meta['fx'] = fx; p.dens = 1.6; return b
'''nations'''
def WF(rows):
    """six faces. rows: (skin, shade, brow, iris, light of the iris, hair or None, extras)"""
    BASE = (dict(brow_w=.038, brow_in=(.056, .514), brow_mid=(.156, .546), brow_out=(.246, .526)), dict(brow_w=.050, brow_in=(.050, .506), brow_mid=(.150, .540), brow_out=(.262, .528)), dict(brow_w=.042, eye_w=.0835, open_=.90, brow_in=(.054, .512), brow_mid=(.160, .538), brow_out=(.262, .506)), dict(brow_w=.036, eye_w=.0935, lo=(.4175,), brow_in=(.060, .520), brow_mid=(.152, .552), brow_out=(.236, .536), mouth_w=.0605), dict(brow_w=.050, open_=.86, eye_w=.0862, brow_in=(.052, .500), brow_mid=(.158, .530), brow_out=(.262, .512)), dict(brow_w=.052, brow_in=(.052, .510), brow_mid=(.148, .550), brow_out=(.258, .540), mouth_w=.0739)); o = []
    for q, (sk_, sh, br, i1, i2, hair, x) in zip(BASE, rows): d = dict(face={**EYE, **q, 'skin': sk_, 'shade': sh, 'brow': br, 'iris': i1, 'iris2': i2, **x}); d.update(dict(col=dict(hair=hair[0], hair_d=hair[1], hair_l=hair[2])) if hair else {}); o.append(d)
    return o
BR, DB, BL, GI_, BK = ('#4a3020', '#2a1a12', '#8a6236'), ('#2b1d18', '#17100e', '#6a5346'), ('#8a6a3a', '#5a4222', '#d9b878'), ('#7a4324', '#4a2613', '#c57f48'), ('#1a1517', '#0c090b', '#4a444c')      # hair: brown, dark, blond, ginger, black
