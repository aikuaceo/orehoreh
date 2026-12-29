"""gearbox.py: faces, clothes, hats, gear and guns shared by the families of the crowd (f_*.py). Built on front.py and the actor kit"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from front import *
import io
sys.path.insert(0, os.path.dirname(HERE) + '/chars')
# ================================================================== faces: six people of one side
EYE = dict(eye_w=.0885, up=(.4500, .4990, .4760), lo=(.4205,), iris_r=(.0440, .0520), lash=.0225, lid=.0150, brow_w=.044, mouth_k=2.05, mouth_w=.070, lip=.08)      # read from afar: larger eyes, strong brows and mouth line
def F6(skins, L, **common): return [dict(face={**EYE, **common, 'skin': a, 'shade': b, **x}) for (a, b), x in zip(skins, L)]
KR = (('#e9ba92', '#bd7b58'), ('#dfab80', '#b06f48'), ('#e4b388', '#b7774f'), ('#f0c5a0', '#c88a65'), ('#dba67b', '#ab6b46'), ('#e2b086', '#b47350'))
MEN = (dict(brow_w=.038, brow_in=(.056, .514), brow_mid=(.156, .546), brow_out=(.246, .526)),
       dict(brow_w=.059, brow_in=(.050, .506), brow_mid=(.150, .540), brow_out=(.262, .528), stubble=.40, mouth_w=.0784),
       dict(brow_w=.046, wrinkle=.75, stache=.9, eye_w=.0829, open_=.90, brow_in=(.054, .512), brow_mid=(.160, .538), brow_out=(.262, .506)),
       dict(brow_w=.036, eye_w=.0941, lo=(.4175,), brow_in=(.060, .520), brow_mid=(.152, .552), brow_out=(.236, .536), blush=.20, mouth_w=.0605),
       dict(brow_w=.054, open_=.84, eye_w=.0862, stubble=.62, brow_in=(.052, .500), brow_mid=(.158, .530), brow_out=(.262, .512), wrinkle=.35),
       dict(brow_w=.064, brow_in=(.052, .510), brow_mid=(.148, .550), brow_out=(.258, .540), scar=[(.205, .47), (.180, .40), (.196, .335)], stubble=.22, mouth_w=.0739))
CMEN = (dict(brow_w=.040, brow_in=(.054, .512), brow_mid=(.150, .542), brow_out=(.250, .524)),
        dict(brow_w=.056, eye_w=.0850, brow_in=(.050, .504), brow_mid=(.152, .536), brow_out=(.266, .520), stubble=.55, mouth_w=.080),
        dict(brow_w=.044, wrinkle=.85, stubble=.30, eye_w=.0800, open_=.86, brow_in=(.052, .508), brow_mid=(.162, .534), brow_out=(.264, .502)),
        dict(brow_w=.036, eye_w=.0950, lo=(.4170,), brow_in=(.060, .522), brow_mid=(.152, .552), brow_out=(.238, .538), blush=.28, mouth_w=.060),
        dict(brow_w=.052, open_=.84, eye_w=.0840, stubble=.25, brow_in=(.050, .500), brow_mid=(.156, .528), brow_out=(.264, .514), wrinkle=.30),
        dict(brow_w=.048, brow_in=(.056, .514), brow_mid=(.150, .546), brow_out=(.250, .532), mouth_w=.076, blush=.14))
def LG(end, n=8, m=4, near=(-.10, .30, .60, .92, 1.12, 1.36, 1.80), far=(-.10, .60, .92)):
    """rows of trousers with the hem at `end` (1 knee, 2 ankle) for the near and the far shape"""
    u = [x for x in (-.10, .06, .30, .60, .92, 1.12, 1.36, 1.60, 1.80, 1.97) if x < end - .04]; e = len(u); f = lambda L: tuple([u.index(x) for x in L if x in u and x < end - .12]); return (f(near) + (e, e + 1), n), (f(far) + (e,), m)
# ================================================================== things painted or built the same way for many
def grainy(k=.16, worn='#c98a52', amt=.35):
    def f(c, rgb): n = brushy(c, k=.6); return over(rgb * (1 + k * n)[:, None], hexc(worn), ss(.35, .8, n) * amt)
    return f
def wrap(col, w=.040, slope=.040):
    """puttee: a band wound round the leg"""
    def f(c, rgb): h = c.part.size[1]; v = (c.t * h - c.s * slope) / w; q = v % 1; B, D, L = tones(col); rgb = over(rgb, D, ss(.50, 1., q) * .80); rgb = over(rgb, L, np.exp(-((q - .26) / .13) ** 2) * .55); return over(rgb, INK, lk(np.minimum(q, 1 - q), .10, .06) * .75)
    return f
def boards(b, col, edge, w=.022):
    """shoulder boards, painted on the tunic"""
    def f(c, rgb): x, z = np.abs(c.p[:, 0]), c.p[:, 2] - b.sk.p('upperarm_l')[2]; aa = c.px * 1.4; up = ss(.35, .55, c.n[:, 1]); d = bx(x, z, .138, .004, .050, w, .010); rgb = over(rgb, INK, fk(d - .0035, aa) * up); rgb = over(rgb, hexc(edge), fk(d, aa) * up); return over(rgb, hexc(col), fk(d + .0060, aa) * up)
    return f
def rifle(b, grp, L=1.04, wood='#93552c', steel='#4a4d5a', fore=.60, k=1.10, mag=(.028, .070, .060, .085), bolt=True, sling='#8c7a4e', bands=(.36, .56), guard=True, back=-.31, top=True):
    """bolt action rifle in the frame of the weapon bone. L = length from butt to muzzle, fore = end of the wooden stock"""
    W = 'weapon_r'; b.g(grp, 7); mz = L + back
    def f():
        b.q((8, 6), (4, 4)).rod('stock', [(0, .032, fore), (0, .028, fore * .55), (0, .022, .10), (0, .002, .0), (0, -.012, -.07), (0, -.024, -.13), (0, -.040, back)], np.array([.017, .022, .026, .021, .020, .026, .040]) * k, W, wood, 8, 12, up=(0, 1, 0), fx=grainy(), oval=1.)
        b.q(((1, 2, 3, 4), 5), ((1, 3, 4), 3)).rod('barrel', [(0, .052, .02), (0, .052, fore), (0, .052, mz)], np.array([.0165, .0140, .0125]) * k, W, steel, 6, up=(0, 1, 0)); b.q((4, 4), None, hull=False)
        b.box('recv', (0, .050, .005), (.036, .036, .17), W, steel, C=4, p=8., edge=.12)
        if mag: b.box('mag', (0, .0 - mag[1] * .30, mag[3]), (mag[0], mag[1], mag[2]), W, steel, C=4, p=8.)
        if bolt: b.q((3, 4), None).rod('bolt', [(-.012, .052, -.030), (-.050, .040, -.034), (-.070, .026, -.036)], [.0085, .0085, .0125], W, '#8d93a0', 5, up=(0, 0, 1))
        if top: b.rod('fs', [(0, .056, mz - .035), (0, .092, mz - .035)], [.008, .006], W, steel, 4)
        for i, z in enumerate(bands): b.q((2, 6), None).rod(f'bd{i}', [(0, .036, z - .012), (0, .036, z + .012)], .0275 * k, W, steel, 7, up=(0, 1, 0), cap=False)
        if sling: b.q((6, 3), None).a.add(sl(b, sling, fore, back))
    b.weapon(f); return b
def sl(b, col, fore, back):
    q = np.array([[0, .008, fore * .86], [.004, -.050, fore * .55], [.006, -.092, .16], [.006, -.110, -.05], [.002, -.080, back + .06]]); L = lock(b.sk, 'sling', q, [.011, .013, .014, .013, .010], [.0035] * 5, np.array([1., 0, 0]), 'weapon_r', 4, 9, 'cloth', .6, p=3.); L.meta.update(col=col, br=.03); return L
def spike(b, grp, z0, z1, col='#aeb6c4'): b.g(grp, 7, (3, 4), (2, 3)); b.weapon(lambda: b.rod('spike', [(0, .050, z0), (0, .052, z0 + .05), (0, .056, z1)], [.013, .012, .0025], 'weapon_r', col, 5, up=(0, 1, 0), fx=lambda c, rgb: over(rgb, np.ones(3), ss(.2, .8, c.n[:, 1]) * .5))); return b
def leaves(b, grp, spots, col=('#8a9a48', '#5f7a3a', '#a39c4e'), size=.120, bone='head', reg=5, W=None, wide=.30, droop=.35):
    """single big leaves stuck into a net, folded along the rib, closed so that both sides show. spots = [(point, outward, direction)]"""
    b.g(grp, reg); rng = np.random.default_rng(6)
    def f(c, rgb): B, D, L = tones(c.part.meta['col']); rgb = mix(D, L, ss(.0, .95, c.t)[:, None]) * (.92 + .16 * noise(c.p, 60.)[:, None]); r = np.abs(c.s - .25); r = np.minimum(r, np.abs(c.s - .75)); return over(rgb, hexc('#3c4a20'), ss(.055, .03, r) * .8)
    for i, (p, n, d) in enumerate(spots):
        p, n, d = np.asarray(p, float), unit(np.asarray(n, float)), unit(np.asarray(d, float)); k = size * rng.uniform(.85, 1.2); x = unit(np.cross(n, d)); a = p - n * .006; m = p + d * k * .46 + n * k * .20; e = p + d * k + n * k * (.20 - droop * rng.uniform(.6, 1.2)); w = k * wide; G_ = np.array([[a] * 4, [m - x * w, m + n * k * .070, m + x * w, m - n * k * .015], [e] * 4]); fn = lambda v: b.sk.one(v, bone)
        b.a.add(P_(f'lf{i}', G_, W or fn, 'cloth', True, .8, auto=np.array([a, m + n * k * .02, e]), rect_of=f'lf{i % 3}' if i > 2 else None, col=col[i % 3], fx=f, br=.0))
    return b
def sprigs(b, grp, spots=((-58, .90, .5), (47, .92, -.5), (82, .88, .25), (126, .91, -.3), (172, .90, .2), (-132, .92, -.15), (-92, .88, .3), (-20, 1.02, .9), (64, 1.03, -.5), (-150, 1.02, .2)), size=.150, cap=False):
    """twigs in the helmet net: leaves that hang from the crown over the edge. spots = (degrees, height, sideways)"""
    H = b.H; c0 = H.world(np.array([0, .60, -.04])); sp = []; PY, PR = ([.70, .84, .92, .975, 1.0], [.39, .43, .46, .40, .22]) if cap else ([.656, .76, .89, 1.0, 1.07, 1.092], [.412, .402, .356, .266, .142, 0])
    for d, y, k in spots: a = np.radians(d); r = np.interp(y, PY, PR); tl = .085 * np.cos(a) * r; p = H.world(np.array([np.sin(a) * r, y + tl, np.cos(a) * r * 1.12 - .010])); n = unit(p - c0); dn = unit(np.array([np.sin(a), -.55 if y < .98 else .05, np.cos(a)])); X = unit(np.cross(n, dn)); sp.append((p, n, dn + X * k))
    return leaves(b, grp, sp, size=size, wide=.33, droop=.25)
def ssh(b, grp, col, net=False, rag=False):
    """round Soviet style steel helmet with a flared rim"""
    b.g(grp, 6, (6, 12), (4, 7)); y, t = .600, .075
    def hf(c, rgb):
        q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); aa = c.px / b.H.H * 1.3; e = q[:, 1] - t * q[:, 2]; B, D, L = tones(col, .5, .30); rgb = over(rgb, L, np.exp(-((q[:, 1] - .95) / .05) ** 2) * ss(-.1, .6, np.cos(a - .5)) * .60); rgb = over(rgb, D, ss(.74, .60, e) * .55); rgb = over(rgb, INK, lk(e - y - .052, .010, aa) * .8)
        if net:
            u = a * .42; g = .074; w = np.minimum(np.abs(((u + e) / g) % 1 - .5), np.abs(((u - e) / g) % 1 - .5)) * g; ro = ss(1.12, 1.02, q[:, 1]); rgb = over(rgb, hexc('#3f3a24'), fk(w - .0075, aa) * ro * .92); rgb = over(rgb, hexc('#a8a066'), fk(w - .0030, aa) * ro * .55); d = np.hypot(((u + e) / g) % 1 - .5, ((u - e) / g) % 1 - .5); rgb = over(rgb, hexc('#2f2b1c'), ss(.20, .12, d) * ro * .8)
        return rgb
    R = [(y + .024, .376, .404, .430), (y - .004, .446, .488, .496), (y + .014, .454, .496, .502), (y + .056, .412, .440, .470), (y + .16, .402, .426, .466), (y + .29, .356, .378, .416), (y + .40, .266, .282, .316), (y + .470, .142, .150, .172), (y + .490, 0, 0, 0)]; b.hat('helmet', R, 'cloth', 16, t, hf, 1.05, -.01, col=col, br=.03); b.g(grp, 0, (4, 3), None, hull=False)
    for g in (1, -1): b.a.add(skull_lock(b.H, b.sk, f'chin{g}', [(82 * g, .60, .046), (76 * g, .40, .036), (62 * g, .22, .036), (34 * g, .075, .036), (0, .000, .036)], [.024, .020, .018, .018, .018], [.007] * 5, 'head', 8, 'gear', .6, 4, 3., col='#5a4630'))
    return b
def star(b, x0, y0, r, col='#a8322a'):
    """small five pointed badge on the front of a cap (head units)"""
    def f(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; x, y = q[:, 0] - x0, q[:, 1] - y0; a = np.arctan2(x, y); k = np.abs((a / (2 * np.pi / 5) + .5) % 1 - .5) * 2 * np.pi / 5; rr = np.hypot(x, y); d = rr * np.cos(np.pi / 5 * 0 + k) * .55 + rr * np.sin(k) * .95 - r * .52; on = q[:, 2] > .1; rgb = over(rgb, INK, fk(d - .012, aa) * on); return over(rgb, hexc(col), fk(d, aa) * on)
    return f
def fieldcap(b, grp, col, badge=None, high=0., visor=.15):
    """soft cap with a short peak"""
    b.g(grp, 5, (6, 12), (4, 7)); y = .700
    def f(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; e = q[:, 1] - .09 * q[:, 2]; B, D, L = tones(col); rgb = over(rgb, D, fk(np.abs(e - (y + .040)) - .036, aa) * .30); rgb = over(rgb, INK, lk(e - (y + .082), .009, aa) * .8); rgb = over(rgb, L, np.exp(-((q[:, 1] - 1.0) / .05) ** 2) * .4); return badge(c, rgb) if badge else rgb
    b.hat('cap', [(y, .344, .388, .434), (y - .008, .374, .418, .464), (y + .085, .382, .426, .470), (y + .145, .432, .462, .494, 2.1), (y + .215 + high, .446, .466, .500, 2.1), (y + .275 + high, .400, .414, .450, 2.05), (y + .306 + high, .22, .23, .26, 2.), (y + .312 + high, 0, 0, 0)], 'cloth', 16, .09, f, 1.0, -.012, col=col, br=.05, folds=[((.1, .62), (.18, .72), (.27, .64)), ((.6, .64), (.7, .73), (.78, .63))]); b.q((3, 6), (2, 3)).visor(tuple_dark(col), y + .010, (.362, .404), visor, 60, .060, 9, 'visor', .09); return b
def tuple_dark(c, k=.86): v = np.clip(hexc(c) * k, 0, 1); return '#%02x%02x%02x' % tuple(int(round(x * 255)) for x in v)
def sidecap(b, grp, col, badge=None, side=-1):
    """boat shaped cap worn over one ear"""
    b.g(grp, 5, (5, 10), (3, 6)); y = .735
    def f(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; e = q[:, 1] - .10 * q[:, 2] - .10 * side * q[:, 0]; fl = y + .115 + .035 * np.cos(np.arctan2(q[:, 0], q[:, 2]) * 2); rgb = over(rgb, INK, lk(e - fl, .010, aa) * .85); rgb = over(rgb, tones(col)[2], fk(e - fl, aa) * .20); return badge(c, rgb) if badge else rgb
    lean = lambda k: (lambda th: k * np.sin(th) * side); b.hat('scap', [(y, .340, .396, .440, 2.15, lean(.05)), (y - .010, .368, .424, .468, 2.15, lean(.05)), (y + .110, .360, .430, .468, 2.1, lean(.05)), (y + .235, .170, .420, .450, 1.9, lean(.02)), (y + .285, .030, .380, .410, 1.9), (y + .270, 0, .0, .0)], 'cloth', 16, .10, f, 1.0, -.012, col=col, br=.05); return b
def beltset(b, grp, col='#6a4326', buckle='#c9a45a', w=.050, t=.170, pouch=(), th=.012, pc=None, reg=0):
    """waist belt with ammunition pouches. pouch = [(degrees, width, height, depth)]"""
    b.g(grp, reg, (4, 11), ((1, 2), 6)).q((4, 11), ((1, 2), 6), fh=False).belt(t, w, th, col, buckle=buckle); b.g(grp, reg, (4, 4), None)
    for i, (d, a, h, z) in enumerate(pouch): p, n = b.on(d, float(b.Y(t)) - .004, z * .5 + .006); X = unit(np.cross([0, 1, 0], n)); b.box(f'pou{i}', p, (a, h, z), lambda v: b.sk.wt(v, 12, keep=('pelvis', 'spine')), pc or col, np.stack([X, [0, 1, 0], n], 1), C=4, p=9., edge=.14, fx=lambda c, rgb: over(over(over(rgb, INK, lk(c.q[:, 1] + .004 - .06 * np.abs(c.q[:, 0]), .0045, c.px * 1.3) * (c.face == 2) * .9), tones(pc or col)[2], ss(.0, .02, c.q[:, 1]) * (c.face == 2) * .35), hexc('#d6b469'), fk(ci(c.q[:, 0], c.q[:, 1], 0, -.012, .0075), c.px * 1.3) * (c.face == 2)))
    return b
def satchel(b, grp, col='#8f8254', deg=72, t=-.02, size=(.175, .160, .065), strap=True, sg=1, reg=2):
    """canvas bag on the hip with a strap over the other shoulder"""
    b.g(grp, reg, (4, 6), (4, 4)); p, n = b.on(deg * sg, float(b.Y(t)), size[2] * .5 + .012); X = unit(np.cross([0, 1, 0], n)); aa_ = 1.3
    def f(c, rgb): q = c.q; aa = c.px * aa_; o = c.face == 2; rgb = over(rgb, tones(col)[2], fk(-q[:, 1] - .012, aa) * o * .30); rgb = over(rgb, INK, lk(q[:, 1] + .014, .0050, aa) * o * .85); return over(rgb, hexc('#5a4526'), fk(bx(np.abs(q[:, 0]), q[:, 1], .042, -.020, .010, .022, .003), aa) * o)
    b.box('bag', p, size, lambda v: b.sk.wt(v, 12, keep=('pelvis', 'spine_01')), col, np.stack([X, [0, 1, 0], n], 1), C=8, p=5., edge=.22, fx=f)
    if strap: b.g(grp, reg, (9, 3), None, hull=False); b.band('bagst', [(deg * sg, .10), (52 * sg, .32), (26 * sg, .56), (-4 * sg, .80), (-34 * sg, .96), (-66 * sg, 1.02), (-104 * sg, .98), (-140 * sg, .82), (-172 * sg, .56), (-212 * sg, .32), (-250 * sg, .12)], .034, .010, col, .008, 22, 4, br=.05)
    return b
def coatroll(b, grp, col='#8b7a58', sg=1, r=.036, tie='#5c4a30'):
    """rolled greatcoat worn across the chest: the mark of the Korean People's Army of 1950"""
    b.g(grp, 2, (9, 6), (6, 3)); K_ = [(78, .16), (52, .36), (26, .58), (-4, .80), (-34, .955), (-64, 1.03), (-104, 1.00), (-140, .84), (-172, .58), (-212, .34), (-250, .16), (-282, .16)]; q = [b.on(d * sg, float(b.Y(t)), r * .78) for d, t in K_]
    def f(c, rgb): u = (c.t * 11) % 1; rgb = over(rgb, tones(col)[1], np.maximum(ss(.55, .0, np.abs(np.sin(c.s * 6.283 * 1.5 + c.t * 9))) * .35, 0)); w = lk(np.abs(((c.t * 5) % 1) - .5), .055, .03); return over(rgb, hexc(tie), w * .9)
    pts = catmull(np.array([x[0] for x in q]), 22); G_, _ = sweep(np.r_[pts, pts[:1]], r * 1.06, r * .86, catmull(np.array([x[1] for x in q + q[:1]]), 23), 7, 2.2, 0., (False, False)); b.a.add(P_('roll', G_, b.wbody, 'cloth', True, .75, auto=np.r_[pts, pts[:1]], col=col, fx=f, br=.07)); return b
def bottle(b, grp, col='#7b7144', deg=-104, t=.03, size=(.100, .130, .062), reg=2): b.g(grp, reg, (4, 6), None); p, n = b.on(deg, float(b.Y(t)), size[2] * .5 + .008); X = unit(np.cross([0, 1, 0], n)); b.box('canteen', p, size, lambda v: b.sk.wt(v, 12, keep=('pelvis', 'spine_01')), col, np.stack([X, [0, 1, 0], n], 1), C=8, p=2.8, edge=.3, fx=lambda c, rgb: over(rgb, INK, lk(c.q[:, 1] - .030, .005, c.px * 1.3) * .8)); return b
def backpack(b, grp, col='#8b7f50', size=(.27, .27, .12), t=.52, roll=None, strap='#6f5a36', reg=2, flap=True):
    """pack on the back, with or without a rolled blanket"""
    zb = float(b.ring(float(b.Y(t)), 0, 0, .030)[3] - b.ring(float(b.Y(t)), 0, 0, .030)[2]); S3 = b.wbody; b.g(grp, reg, (4, 8), (4, 4)); y = float(b.Y(t))
    def f(c, rgb): q = c.q; aa = c.px * 1.3; o = (c.face == 2) & (c.sg < 0); hh = size[1] / 2; rgb = over(rgb, tones(col)[2], fk(-q[:, 1] + .01, aa) * o * .25); rgb = over(rgb, INK, lk(q[:, 1] - .004 - .05 * np.cos(q[:, 0] * 9), .0060, aa) * o * .85); return over(rgb, hexc(strap), fk(np.abs(np.abs(q[:, 0]) - size[0] * .24) - .011, aa) * (c.face != 0) * .95)
    b.box('pack', (0, y, zb - size[2] * .5), size, S3, col, C=8, p=5., edge=.22, fx=f)
    if roll: b.g(grp, reg, (4, 6), (4, 4)); b.lathe('broll', [(-size[0] * .66, 0), (-size[0] * .66, .052), (-size[0] * .60, .060), (size[0] * .60, .060), (size[0] * .66, .052), (size[0] * .66, 0)], S3, roll, (0, y + size[1] * .5 + .040, zb - size[2] * .45), (1, 0, 0), 9, fx=lambda c, rgb: over(over(rgb, tones(roll)[1], np.where(np.abs(c.n[:, 0]) > .8, ss(.3, .7, np.sin(np.hypot(c.p[:, 1] - c.part.v[:, 1].mean(), c.p[:, 2] - c.part.v[:, 2].mean()) * 420) * .5 + .5), 0) * .8), hexc(strap), fk(np.abs(np.abs(c.p[:, 0]) - size[0] * .30) - .012, c.px * 1.3) * .95))
    b.g(grp, 0, (6, 3), None, hull=False)
    for g in (1, -1): b.band(f'pst{g}', [(118 * g, .98), (86 * g, 1.035), (54 * g, .98), (40 * g, .80), (44 * g, .58), (70 * g, .42), (104 * g, .36)], .032, .012, strap, .008, 14, 4, br=.05)
    return b
TP0, TP1 = ((0, 2, 3, 5, 7, 9, 11, 13), 12), ((0, 3, 8, 13), 6)      # rows of a tunic: hem, belt, chest, neck
SL0, SL1 = ((1, 2, 3, 4, 6, 7, 9, 11, 12), 7), ((1, 3, 6, 11), 4)      # rows of a sleeve that must stay: shoulder, elbow, cuff
def ppsh(b, grp, wood='#93552c', steel='#454955'):
    """short gun with a round drum"""
    b.g(grp, 7); W = 'weapon_r'
    def jacket(c, rgb): a = np.abs(((c.s * 6 + .5) % 1) - .5) / 6 * c.part.size[0]; z = ((c.t * c.part.size[1] / .046) % 1 - .5) * .046; return over(rgb, hexc('#15131a'), fk(np.hypot(a * 1.1, z * .55) - .0072, c.px * 1.3) * ss(.10, .16, c.t) * ss(.98, .90, c.t))
    def f():
        b.q((8, 6), (4, 4)).rod('stock', [(0, .020, .20), (0, .016, .10), (0, .002, .0), (0, -.012, -.07), (0, -.024, -.13), (0, -.040, -.30)], np.array([.029, .029, .023, .023, .029, .044]), W, wood, 8, 11, up=(0, 1, 0), fx=grainy()); b.q((4, 6), (3, 4)).rod('jack', [(0, .056, .17), (0, .056, .20), (0, .056, .49), (0, .052, .53)], [.026, .031, .030, .022], W, steel, 8, up=(0, 1, 0), fx=jacket); b.q((4, 4), None).box('recv', (0, .054, .06), (.048, .048, .26), W, steel, C=4, p=8., edge=.12); b.q((2, 5), None).rod('muz', [(0, .054, .50), (0, .054, .56)], .014, W, '#2b2d36', 6, up=(0, 1, 0))
        b.q((4, 10), (4, 6)).lathe('drum', [(-.032, 0), (-.032, .072), (-.026, .080), (.026, .080), (.032, .072), (.032, 0)], W, '#3c404c', (0, -.056, .150), (0, 0, 1), 12, fx=lambda c, rgb: over(over(rgb, tones(steel)[2], fk(np.abs(np.hypot(c.s * 0, 0 * c.s) + np.linalg.norm(qrot(qinv(c.sk.Q[c.sk.i('weapon_r')]), c.p - c.sk.p('weapon_r'))[:, :2] - [0, -.056], axis=1) - .050) - .006, c.px * 1.3) * .6), INK, fk(np.linalg.norm(qrot(qinv(c.sk.Q[c.sk.i('weapon_r')]), c.p - c.sk.p('weapon_r'))[:, :2] - [0, -.056], axis=1) - .014, c.px * 1.3) * .8)); b.q((5, 3), None, hull=False).a.add(sl(b, '#8c7a4e', .30, -.28))
    b.weapon(f); return b
def dp27(b, grp, wood='#8a5029', steel='#454955'):
    """light machine gun with a flat pan on top and two legs"""
    b.g(grp, 7); W = 'weapon_r'
    def pan(c, rgb): q = qrot(qinv(c.sk.Q[c.sk.i('weapon_r')]), c.p - c.sk.p('weapon_r')) - np.array([0, .115, .13]); r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 0], q[:, 2]); up = c.n @ qrot(c.sk.Q[c.sk.i('weapon_r')], np.array([0, 1., 0])) > .5; rgb = over(rgb, tones(steel)[2], (.5 + .5 * np.sin(a * 2 + 1.)) * up * .35); rgb = over(rgb, INK, (lk(r - .040, .006, c.px) + lk(np.abs(((a / .5236) % 1) - .5) * .5236 * r, .004, c.px) * fk(np.abs(r - .068) - .026, c.px)) * up * .75); return rgb
    def f():
        b.q((7, 6), (4, 4)).rod('stock', [(0, .030, .06), (0, .010, .0), (0, -.010, -.07), (0, -.026, -.14), (0, -.048, -.33)], np.array([.028, .024, .025, .034, .050]), W, wood, 8, 9, up=(0, 1, 0), fx=grainy()); b.q((4, 4), (4, 4)).box('recv', (0, .050, .13), (.056, .064, .30), W, steel, C=4, p=8., edge=.12); b.q((4, 6), (3, 4)).rod('barrel', [(0, .056, .27), (0, .056, .30), (0, .056, .58), (0, .056, .60)], [.020, .027, .025, .016], W, steel, 7, up=(0, 1, 0)); b.q((4, 6), (3, 4)).rod('muz', [(0, .056, .58), (0, .056, .84), (0, .056, .86), (0, .056, .93)], [.014, .013, .017, .027], W, '#363945', 7, up=(0, 1, 0))
        b.q((4, 12), (4, 6)).lathe('pan', [(-.016, 0), (-.016, .100), (-.008, .116), (.010, .114), (.018, .094), (.020, 0)], W, '#4d515e', (0, .115, .13), (0, 1, 0), 14, fx=pan); b.q((3, 4), None)
        for g in (1, -1): b.rod(f'leg{g}', [(g * .010, .030, .60), (g * .046, -.020, .50), (g * .052, -.030, .32)], [.009, .009, .012], W, steel, 4)
    b.weapon(f); return b
def stickgr(b, grp, wood='#a9713f', steel='#5b6049'): b.g(grp, 7); b.weapon(lambda: (b.q((3, 5), (3, 4)).rod('han', [(0, 0, -.10), (0, 0, .10)], [.016, .015], 'weapon_r', wood, 6, up=(0, 1, 0), fx=grainy()), b.q((4, 7), (4, 5)).lathe('can', [(.09, 0), (.095, .036), (.105, .040), (.205, .040), (.215, .034), (.218, 0)], 'weapon_r', steel, (0, 0, 0), (0, 0, 1), 10, fx=lambda c, rgb: over(rgb, tones(steel)[2], lk(np.abs(c.t - .5) - .16, .03, .02) * .7)))); return b
def pistol(b, grp, steel='#454955', grip='#6b3f24'):
    b.g(grp, 7); b.weapon(lambda: (b.q((4, 4), (4, 4)).box('slide', (0, .060, .080), (.030, .040, .235), 'weapon_r', steel, C=4, p=8., edge=.12), b.q((4, 4), None).box('grip', (0, .004, -.004), (.028, .105, .052), 'weapon_r', grip, C=4, p=7., edge=.12), b.q((4, 3), None, hull=False).rod('guard', [(0, .038, .080), (0, .010, .070), (0, .010, .035), (0, .030, .026)], .0055, 'weapon_r', steel, 4, up=(1, 0, 0)))); return b
def slung(b, grp, of, side=1, low=(-.30, 1.16), z=.0):
    """the same gun carried across the back: a copy of the parts of the group `of`, moved"""
    Q, o = b.sk.Q[b.sk.i('weapon_r')], b.sk.p('weapon_r'); p0, n0 = b.on(180, float(b.Y(.60)), .050); ax = unit(np.array([side * .52, 1., 0])); up = np.array([0, 0, -1.]); R = np.stack([np.cross(up, ax), up, ax], 1); src = [p for p in b.a.parts if p.meta['grp'] == of]; b.g(grp, 7)
    for p in src: q = qrot(qinv(Q), p.v - o); v = (q - [0, .02, .12]) @ R.T + p0 + [0, 0, z]; r = Part(p.name.split('.')[1], v, p.tri, p.st, p.size, b.wbody(v * [.2, 0, 0] + [0, float(b.Y(.6)), -.1]), p.paint, p.dens, p.name, **{k: x for k, x in p.meta.items() if k not in ('grp', 'on')}); r.meta['grid'] = p.meta['grid']; ln, lf = p.meta['ln'], p.meta['lf']; b.q(ln, lf, hull=p.meta['hull']); r.rect_of = p.rect_of or p.name; b.a.add(r)
    return b
def ridecap(b, grp, col, band, badge=None, peak='#2b2228'):
    """officer's cap: band, moderate crown, dark shining peak"""
    b.g(grp, 5, (6, 12), (4, 7)); y = .690
    def f(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; e = q[:, 1] - .09 * q[:, 2]; rgb = over(rgb, hexc(band), fk(np.abs(e - (y + .055)) - .052, aa)); rgb = over(rgb, INK, (lk(e - (y + .110), .009, aa) + lk(e - (y + .008), .008, aa)) * .8); rgb = over(rgb, hexc('#d9b25c'), lk(e - (y + .020), .012, aa) * (q[:, 2] > .12) * .9); rgb = over(rgb, tones(col)[2], np.exp(-((q[:, 1] - 1.05) / .06) ** 2) * .5); return badge(c, rgb) if badge else rgb
    b.hat('ocap', [(y, .346, .390, .436), (y - .006, .376, .420, .466), (y + .112, .384, .430, .472), (y + .205, .455, .505, .505, 2.1), (y + .262, .468, .520, .500, 2.1), (y + .310, .420, .470, .440, 2.05), (y + .325, .22, .25, .24, 2.), (y + .328, 0, 0, 0)], 'cloth', 16, .11, f, 1.0, -.012, col=col, br=.04); b.g(grp, 5, (3, 6), (2, 3)).visor(peak, y + .006, (.366, .410), .150, 58, .075, 9, 'visor', .09, fx=lambda c, rgb: over(rgb, hexc('#8a7f92'), np.exp(-((c.s - .36) / .05) ** 2) * ss(.2, .6, c.n[:, 1]) * .7)); return b
def officer(b, C1, C2, leather='#5e3823', boot='#3a2b26', tie='#97402c', rank=True):
    """fitted coat, cross belt, wide breeches, tall boots"""
    Y = lambda t: float(b.Y(t)); fx = jacket_fx(b, C1, btn='#c9a45a', pockets=((.62, .084, .044, .046),), low=((-.04, .100, .050, .054),), n=5, y0=.02, y1=.95, more=boards(b, '#c4a251', '#8f3f2c') if rank else None)
    b.g('otop', 1, TP0, TP1).coat('top', [(-.30, .056, .054, .052), (-.13, .040, .040, .040), (.02, .028, .030, .030), (.17, .012, .016, .018), (.33, .024, .028, .028), (.50, .030, .034, .030), (.62, .030, .032, .028)], C1, 20, 1., fx=fx, neck=.062); b.q((4, 9), (2, 5), hull=False).standcollar(C1, .050, .070, .064, fx=lambda c, rgb: over(b.f_stand(c, rgb), hexc(tie or C1), fk(bx(np.abs(c.p[:, 0]), (c.t - .25) * c.part.size[1], .036, 0, .022, .012, .003), c.px * 1.3) * (c.n[:, 2] > 0) * (c.t < .45) * bool(tie))); b.q(SL0, SL1).sleeves(C1, 1.08, 1.88, C=12)
    b.g('olegs', 1, *LG(1.30)).trousers(C2, 1.14, 1.30, bag=.020, gather=.72, C=12); b.g('oboot', 0, (4, 7), (2, 4)).shaft(boot, 1.22, 1.99, .98, fx=lambda c, rgb: over(rgb, tones(boot)[2], np.exp(-((((c.s + .12) % 1) - .12) / .05) ** 2) * .55), roll=.04); b.q((8, 7), (4, 4)).shoes(boot, 'boot', C=9, lace=boot)
    b.g('ogear', 0).q((4, 11), ((1, 2), 6), fh=False); b.belt(.17, .054, .013, leather, buckle='#d0a85c'); b.q((9, 3), (6, 3), hull=False); b.band('cross', [(-66, .17), (-40, .42), (-14, .66), (18, .88), (52, 1.01), (92, 1.02), (130, .95), (160, .74), (196, .46), (232, .17)], .036, .012, leather, .008, 22, 4, paint='gear', br=.08)
    p, n = b.on(-74, Y(.05), .034); X = unit(np.cross([0, 1, 0], n)); R = np.stack([X, unit(np.cross(n, X)), n], 1); fl = lambda c, rgb: over(over(rgb, INK, lk(c.q[:, 1] + .010 - np.abs(c.q[:, 0]) * .25, .0045, c.px * 1.3) * (c.face == 2) * .9), hexc('#d0a85c'), fk(ci(c.q[:, 0], c.q[:, 1], 0, -.020, .009), c.px * 1.3) * (c.face == 2)); b.q((4, 6), None, hull=True).box('hol', p + [0, -.040, 0], (.078, .150, .044), 'pelvis', leather, R, C=8, p=4., fx=fl, edge=.20)
    b.g('map', 0, (4, 6), (4, 4)); p, n = b.on(108, Y(.0), .038); X = unit(np.cross([0, 1, 0], n)); b.box('mapc', p + [0, -.050, 0], (.165, .190, .040), 'pelvis', '#7c4e2c', np.stack([X, unit(np.cross(n, X)), n], 1), C=8, p=7., fx=fl, edge=.14)
    b.g('glass', 0, (5, 6), None); zf = b.on(0, Y(.66), 0.)[0][2]
    for i, g in enumerate((1, -1)): b.lathe(f'fg{i}', [(-.052, 0), (-.052, .025), (.004, .025), (.012, .018), (.056, .020), (.056, 0)], 'spine_03', '#2c2b33', (g * .032, Y(.66), zf + .028), (0, 1, .10), 8, rect_of='glass.fg0' if i else None)
    b.q((4, 3), None, hull=False)
    for g in (1, -1): b.band(f'gst{g}', [(12 * g, .74), (24 * g, .86), (42 * g, .98), (70 * g, 1.05)], .013, .006, leather, .003, 8, 4)
    if rank: ridecap(b, 'ocap', C1, '#7a3528', star(b, 0, .885, .042, '#d9b25c'))
    return b
# ================================================================== winter: padded cotton, fur
FUR = '#8a6a48'
def quilty(col, w=.066, amt=1., keep=None):
    """padded cotton: soft swelling strips between rows of stitches that never run quite straight, puckered here and there"""
    def f(c, rgb):
        n = max(3, int(round(c.part.size[0] / w))); x = (c.s * n + .22 * (noise(c.p * [1, .55, 1], 7.) - .5)) % 1; aa = c.px / w * 1.3; e = np.minimum(x, 1 - x); B, D, L = tones(col, .5, .28); k = amt * (keep(c) if keep else 1.); u = noise(c.p * [1, .7, 1], 5.); rgb = over(rgb, D, (ss(.52, 1., x) * .34 + ss(.24, 0., x) * .16) * k * (.6 + .8 * u)); rgb = over(rgb, L, np.exp(-((x - .40) / .17) ** 2) * .34 * k); v = c.t * c.part.size[1]
        rgb = over(rgb, D * .74, lk(e, .042, aa) * (.16 + .34 * (np.sin(v / .011 * np.pi) > -.1)) * k); pk = np.exp(-(e / .24) ** 2) * ss(.56, .78, noise(c.p * [1, 2.4, 1], 30.)); return over(rgb, D * .92, pk * .62 * k)
    return f
def roundish(c, rgb, col, k=.55): return over(over(rgb, tones(col, .5, .28)[1], ss(.25, -.75, c.n[:, 1]) * k), tones(col)[2], ss(.35, .95, c.n[:, 1]) * .35)      # form shading of tubes and rolls
def same(of, p):
    """p uses the picture of the part `of`"""
    p.rect_of = of; return p
def furhat(b, grp, col, fur=FUR, tied='flapu', down='flapd'):
    """padded cap with a fur band and ear flaps: tied up on the crown or hanging down"""
    H, one = b.H, lambda v: b.sk.one(v, 'head'); zz = lambda n, k: np.where(np.arange(n) % 2, 1, -1) * k; b.g(grp, 5, (5, 12), (3, 6))
    def crown(c, rgb): q = H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]) / (2 * np.pi) * 8 + .5; x = a % 1; B, D, L = tones(col, .5, .28); rgb = over(rgb, D, (ss(.62, 1., x) * .5 + ss(.18, 0, x) * .3)); rgb = over(rgb, D * .6, lk(np.minimum(x, 1 - x), .045, .03) * .6); return over(rgb, L, np.exp(-((x - .4) / .15) ** 2) * ss(.95, 1.12, q[:, 1]) * .5)
    b.hat('crown', [(.84, .425, .445, .470), (.98, .432, .452, .478), (1.09, .385, .405, .430), (1.150, .255, .270, .290), (1.172, 0, 0, 0)], 'cloth', 16, .05, crown, 1.0, -.01, col=col, br=.04)
    b.g(grp, 5, (5, 14), (3, 7)); nk = lambda th: -.105 * ss(85, 150, np.degrees(np.abs((th + np.pi) % (2 * np.pi) - np.pi))); zg = lambda k: (lambda th: nk(th) + zz(len(th), k))
    b.hat('furb', [(.655, .400, .420, .450, 2.15, nk), (.640, .455, .478, .505, 2.15, zg(.012)), (.760, .505, .528, .550, 2.15, nk), (.890, .492, .512, .535, 2.15, zg(.014)), (.925, .430, .450, .475, 2.15, nk)], 'fur', 18, .05, None, .8, -.01, col=fur, tuft=(.040, .052))
    b.g(tied, 5, (5, 5), (3, 4))
    for g in (1, -1): b.a.add(same(f'{tied}.fu1' if g < 0 else None, skull_lock(H, b.sk, f'fu{g}', [(96 * g, .70, .130), (94 * g, .86, .150), (90 * g, 1.02, .100), (84 * g, 1.12, .020)], [.115, .125, .100, .030], [.030, .034, .030, .012], 'head', 6, 'fur', .75, 6, 2.6, col=fur, tuft=(.036, .046))))
    b.g(down, 5, (5, 5), (4, 4))
    for g in (1, -1): b.a.add(same(f'{down}.fd1' if g < 0 else None, skull_lock(H, b.sk, f'fd{g}', [(98 * g, .76, .118), (95 * g, .54, .128), (91 * g, .28, .122), (87 * g, .02, .112), (86 * g, -.12, .098)], [.120, .165, .180, .150, .050], [.032, .042, .042, .034, .012], 'head', 7, 'fur', .8, 6, 2.6, col=fur, tuft=(.036, .046))))
    return b
def cottonband(b, grp, col='#c4b48a', sg=1, w=.076, off=.006):
    """cloth cartridge belt across the chest: a row of small pockets with tied flaps"""
    b.g(grp, 2, (9, 4), (5, 3), hull=True); B, D, L = tones(col)
    def f(c, rgb): v = c.t * c.part.size[1]; q = (v / .084) % 1; s_ = np.abs(((c.s * 2) % 1) - .5) * 2; aa = c.px / .084 * 1.3; rgb = over(rgb, D, ss(.70, 1., q) * .45 + ss(.10, .0, q) * .3); rgb = over(rgb, INK, lk(np.minimum(q, 1 - q), .045, aa) * .85); rgb = over(rgb, D * .7, lk(q - .42, .035, aa) * .75); return over(rgb, L, np.exp(-((q - .26) / .10) ** 2) * .55)
    b.band('bando', [(76 * sg, .10), (52 * sg, .32), (26 * sg, .56), (-4 * sg, .80), (-34 * sg, .96), (-66 * sg, 1.03), (-104 * sg, .99), (-140 * sg, .83), (-172 * sg, .57), (-212 * sg, .33), (-250 * sg, .12)], w, .022, col, off, 24, 6, fx=f, br=.03); return b
def ricetube(b, grp, col='#d3c69e', sg=-1, r=.037, tie='#7d6c46'):
    """long cloth tube with parched flour, tied round the shoulder"""
    b.g(grp, 2, (9, 5), (6, 3)); K_ = [(74, .12), (50, .34), (24, .58), (-6, .80), (-36, .955), (-66, 1.03), (-104, 1.00), (-140, .83), (-172, .57), (-212, .33), (-250, .14), (-284, .10)]; q = [b.on(d * sg, float(b.Y(t)), r * .72) for d, t in K_]; pts = catmull(np.array([x[0] for x in q]), 24); nr = catmull(np.array([x[1] for x in q]), 24); sw_ = r * (1 + .16 * np.sin(np.linspace(0, 24, 24)))
    f = lambda c, rgb: over(over(roundish(c, rgb, col), tones(col)[1], ss(.55, 1., np.abs(np.sin(c.t * 15.)) ** 6) * .5 + ss(.45, .8, noise(c.p * [1, 1, 1], 30.)) * .35), hexc(tie), lk(((c.t * 5) % 1) - .5, .055, .03) * .9); G_, _ = sweep(pts, sw_ * 1.02, sw_ * .92, nr, 7, 2.2, .3, (True, True)); b.a.add(P_('rice', G_, b.wbody, 'cloth', True, .7, auto=np.r_[pts[:1], pts, pts[-1:]], col=col, fx=f, br=.05)); return b
def mug(b, grp, col='#dfe0d6', deg=-118, t=-.02):
    """white enamel mug on the belt"""
    p, n = b.on(deg, float(b.Y(t)), .052); b.g(grp, 7, (4, 6), None, hull=True).lathe('mug', [(-.046, 0), (-.046, .040), (.040, .043), (.046, .046), (.044, .036), (.020, .034)], 'pelvis', col, p, (0, 1, 0), 9, dens=.8, fx=lambda c, rgb: over(rgb, hexc('#2c3a5c'), fk(np.abs(c.t - .63) - .035, .01) * .9)); return b
def grenadebag(b, grp, col='#a8965f', deg=-46, t=.34):
    """chest bag with stick grenades"""
    p, n = b.on(deg, float(b.Y(t)), .030); X = unit(np.cross([0, 1, 0], n)); R = np.stack([X, unit(np.cross(n, X)), n], 1); b.g(grp, 2, (4, 6), (4, 4)).box('gbag', p, (.135, .120, .052), b.wbody, col, R, C=8, p=6., edge=.18, fx=lambda c, rgb: over(rgb, INK, (lk(c.q[:, 0], .0050, c.px * 1.3) + lk(c.q[:, 1] - .020, .0050, c.px * 1.3)) * (c.face == 2) * .8)); b.g(grp, 7, (3, 5), (3, 3))
    for i, x in enumerate((-.036, .034)): b.rod(f'gst{i}', [p + R @ np.array([x, .040, .0]), p + R @ np.array([x * 1.1, .165, .004]), p + R @ np.array([x * 1.1, .180, .004])], [.013, .013, .010], b.wbody, '#b3783f', 6, up=n, fx=grainy(), rect_of=f'{grp}.gst0' if i else None)
    return b
def skirt(b, name, y0, y1, a0, a1, col, fx=None, C=22, rows=9, dens=.9, z=None, bow=.0, **m):
    """lower half of a long coat. a0, a1 = (beside, front, back) at the top and the hem; follows the thighs"""
    zc = float(b.ring(y0, 0, 0, 0)[3]) if z is None else z; hip, knee = b.sk.p('thigh_l')[1], b.sk.p('calf_l')[1]; th = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; sg = lambda x, e: np.sign(x) * np.abs(x) ** e; R = []
    for u in np.linspace(0, 1, rows): k = u ** .85; a, f, bk = (mix(a0[i], a1[i], k) for i in range(3)); y = mix(y0, y1, u); fo = 1 + .035 * k * np.cos(th * 7 + 1.); R.append(np.stack([sg(np.sin(th), .92) * a * fo, np.full(C, y) + bow * k * np.abs(np.sin(th)), zc + sg(np.cos(th), .92) * np.where(np.cos(th) > 0, f, bk) * fo], 1))
    R.append(R[-1] * [1, 1, 1] + (np.array([0, y1, zc]) - R[-1]) * .06 + [0, .004, 0])
    def W(v):
        O = np.zeros((len(v), b.sk.nb)); i = lambda n: b.sk.i(n); x, y = v[:, 0], v[:, 1]; k = ss(hip + .06, hip - .16, y); L = ss(-.07, .07, x); O[:, i('pelvis')] = 1 - k; lo = ss(knee + .05, knee - .16, y) * .30
        for n, w in (('l', L), ('r', 1 - L)): O[:, i('thigh_' + n)] += k * w * (1 - lo); O[:, i('calf_' + n)] += k * w * lo
        return O
    R = np.array(R); return b.a.add(P_(name, R, W, 'cloth', True, dens, auto=np.stack([[0, r[:, 1].mean(), zc] for r in R]), col=col, fx=fx, br=.05, **m))
# ================================================================== more guns, frame of the weapon bone (+Z forward, +Y up)
def tommy(b, grp, wood='#8d5230', steel='#474b58'):
    """short gun with a straight magazine and a wooden fore grip"""
    b.g(grp, 7); W = 'weapon_r'
    def f():
        b.q((7, 6), (4, 4)).rod('stock', [(0, .022, .02), (0, .002, -.03), (0, -.016, -.10), (0, -.040, -.30)], np.array([.024, .022, .028, .044]), W, wood, 8, 9, up=(0, 1, 0), fx=grainy()); b.q((4, 4), (4, 4)).box('recv', (0, .046, .10), (.046, .056, .30), W, steel, C=4, p=8., edge=.12); b.q((4, 6), (2, 4)).rod('barrel', [(0, .052, .24), (0, .052, .27), (0, .052, .50), (0, .052, .54)], [.014, .017, .014, .019], W, steel, 7, up=(0, 1, 0), fx=lambda c, rgb: over(rgb, INK, lk(((c.t * 12) % 1) - .5, .28, .1) * ss(.10, .14, c.t) * ss(.62, .58, c.t) * .6)); b.q((3, 4), (3, 4))
        b.box('mag', (0, -.075, .155), (.026, .190, .052), W, '#3d414d', C=4, p=8., edge=.12); b.q((4, 5), None).rod('grip', [(0, .020, .310), (0, -.030, .305), (0, -.052, .300)], [.018, .019, .014], W, wood, 6, up=(0, 0, 1)); b.q((3, 4), None).rod('hand', [(0, .010, .0), (0, -.060, -.022)], [.018, .019], W, wood, 6, up=(0, 0, 1)); b.q((5, 3), None, hull=False).a.add(sl(b, '#a3936a', .30, -.28))
    b.weapon(f); return b
def zb26(b, grp, wood='#84502c', steel='#474b58'):
    """light machine gun with a curved magazine on top"""
    b.g(grp, 7); W = 'weapon_r'
    def f():
        b.q((7, 6), (4, 4)).rod('stock', [(0, .026, .02), (0, .008, -.05), (0, -.006, -.14), (0, -.022, -.33)], np.array([.022, .026, .032, .050]), W, wood, 8, 9, up=(0, 1, 0), fx=grainy()); b.q((4, 4), (4, 4)).box('recv', (0, .040, .14), (.050, .074, .32), W, steel, C=4, p=8., edge=.12); b.q((6, 6), (3, 4)).rod('barrel', [(0, .062, .28), (0, .062, .31), (0, .060, .60), (0, .060, .86), (0, .060, .88), (0, .060, .96)], [.018, .024, .021, .013, .015, .028], W, steel, 8, up=(0, 1, 0), fx=lambda c, rgb: over(rgb, INK, lk(((c.t * 26) % 1) - .5, .30, .1) * ss(.05, .08, c.t) * ss(.48, .46, c.t) * .65)); b.q((3, 5), None).rod('gas', [(0, .022, .28), (0, .022, .72)], [.011, .010], W, steel, 5, up=(0, 1, 0))
        b.q((5, 4), (3, 4)).rod('mag', [(0, .074, .10), (0, .130, .108), (0, .190, .128), (0, .240, .156)], [.026, .026, .026, .025], W, '#3d414d', 6, 7, up=(0, 0, 1), oval=1.6); b.q((3, 5), None).rod('hand', [(0, .010, .0), (0, -.066, -.020)], [.018, .020], W, wood, 6, up=(0, 0, 1)); b.q((3, 4), None)
        for g in (1, -1): b.rod(f'leg{g}', [(g * .012, .030, .70), (g * .034, -.020, .58), (g * .040, -.030, .42)], [.009, .009, .012], W, steel, 4)
        b.q((3, 4), None).rod('carry', [(.026, .080, .27), (.050, .105, .23), (.054, .105, .15)], [.008, .008, .013], W, wood, 5)
    b.weapon(f); return b
def bugle(b, grp, brass='#d9a840', cloth='#9b3b2a'):
    """brass bugle with a short tassel"""
    b.g(grp, 7); W = 'weapon_r'; fx = lambda c, rgb: over(over(rgb, hexc('#fff0b4'), np.exp(-((((c.s + .12) % 1) - .25) / .07) ** 2) * .75), hexc('#7d5218'), ss(.55, .85, (c.s + .12) % 1) * .55)
    def f():
        b.q((7, 9), (5, 6)).lathe('horn', [(-.17, .011), (-.165, .015), (-.10, .010), (.06, .013), (.16, .020), (.235, .038), (.275, .070), (.279, .072), (.262, .040), (.20, .015)], W, brass, (0, .020, 0), (0, 0, 1), 12, fx=fx); lo = [(0, .020, .10), (0, -.012, .135), (0, -.040, .10), (0, -.044, .0), (0, -.036, -.075), (0, -.008, -.095), (0, .018, -.07)]; b.q((7, 5), (5, 3)).rod('loop', lo, [.010] * 7, W, brass, 6, 13, up=(1, 0, 0), fx=fx, cap=False)
        S = lambda v: b.sk.one(v, W); q = np.array([(0, -.046, .04), (.006, -.095, .05), (.010, -.150, .045), (.004, -.205, .055)]); b.q((4, 4), (3, 3)).a.add(strip(b.sk, 'tass', q, np.array([[1., 0, .2]] * 4), np.array([.014, .050, .060, .046]), .008, S, 'cloth', .9, 7, 4, None, False)); b.a.parts[-1].meta.update(col=cloth)
    b.weapon(f); return b
def c96(b, grp, steel='#454955', wood='#7d4a28'):
    """long pistol with a round wooden grip"""
    b.g(grp, 7); W = 'weapon_r'; b.weapon(lambda: (b.q((4, 4), (4, 4)).box('body', (0, .052, .040), (.030, .050, .150), W, steel, C=4, p=8., edge=.12), b.q((3, 5), (2, 4)).rod('barrel', [(0, .062, .10), (0, .062, .245)], [.012, .010], W, steel, 6, up=(0, 1, 0)), b.q((4, 4), None).box('mag', (0, .010, .072), (.026, .060, .036), W, steel, C=4, p=8., edge=.12), b.q((4, 5), (3, 4)).rod('grip', [(0, .036, -.022), (0, -.010, -.030), (0, -.050, -.040)], [.016, .017, .022], W, wood, 6, up=(0, 0, 1), fx=grainy()))); return b
# ================================================================== summer things
def strawhat(b, grp, col='#cfae68', t=.70):
    """round straw hat hanging on the back"""
    p, n = b.on(180, float(b.Y(t)), .030); ax = unit(n + np.array([0, .30, 0])); b.g(grp, 2, (4, 11), (3, 7)); B, D, L = tones(col)
    def f(c, rgb): r = np.linalg.norm(np.cross(c.p - p, ax), axis=1); rgb = over(rgb, D, (.5 + .5 * np.sin(r * 320.)) * .40); a = np.arctan2(c.p[:, 1] - p[1], c.p[:, 0]); rgb = over(rgb, D * .8, ss(.6, .95, np.sin(a * 26. + r * 60)) * .30); rgb = over(rgb, INK, lk(r - .070, .006, c.px * 1.3) * .5); return over(rgb, L, ss(.10, .20, r) * .25)
    b.lathe('straw', [(-.012, 0), (.000, .205), (.010, .208), (.050, .105), (.105, .068), (.128, .030), (.130, 0)], b.wbody, col, p, ax, 14, paint='cloth', dens=.8, fx=f, br=.05); return b
def neckcloth(b, grp, col, r=.078, h=.046, side=24, reg=2, tail=True):
    """thick neckerchief with a knot and two short ends"""
    nz = b.sk.p('neck_01')[2] + .006; y = b.N + .020; C = 14; a = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; wv = .007 * np.sin(a * 5 + .6) + .005 * np.sin(a * 3); R = lambda rr, yy, f=1.: np.stack([np.sin(a) * (rr + wv * f), y + yy - np.cos(a) * .030 + wv * .8, nz + np.cos(a) * (rr + wv * f) * 1.06], 1); B, D, L = tones(col, .5, .3)
    b.g(grp, reg, (4, 10), (3, 6), hull=False).a.add(P_('scarf', np.array([R(r + .010, -.026), R(r + .032, -.010), R(r + .028, h * .50), R(r + .010, h * .95), R(r - .010, h)]), lambda v: b.sk.wt(v, 8, keep=('spine', 'neck', 'clavicle')), 'cloth', True, 1.1, col=col, br=.05, fx=lambda c, rgb: over(over(rgb, D, ss(.55, .95, np.sin(c.s * 44 + c.t * 7 + 3 * noise(c.p, 9.))) * .55), L, ss(.5, .9, np.sin(c.s * 44 + 2.4 + c.t * 7)) * .35)))
    t = np.radians(side); S = lambda v: b.sk.wt(v, 8, keep=('spine', 'clavicle')); k = np.array([np.sin(t) * (r + .030), y - .022, nz + np.cos(t) * (r + .036)]); n = unit(np.array([np.sin(t), .12, np.cos(t)])); X = unit(np.cross([0, 1, 0], n))
    if tail:
        b.q((4, 4), (3, 3), hull=False)
        for j, (dx, L_) in enumerate(((-.030, .125), (.034, .105))): q = [k + X * dx * u + np.array([0, -L_ * u, 0]) for u in (0, .5, 1.)]; q = [np.array([*(b.on(np.degrees(np.arctan2(p[0], p[2] - nz)), p[1], .012)[0] if i else p)]) for i, p in enumerate(q)]; b.a.add(strip(b.sk, f'send{j}', np.array(q), np.array([n] * 3), np.array([.030, .052, .060]), .008, S, 'cloth', 1., 6, 4, None, False)); b.a.parts[-1].meta.update(col=col, br=.05)
    return b
# ================================================================== our side
def m1hel(b, grp, col, net=False, band=None):
    """round American steel helmet with a small lip in front"""
    b.g(grp, 6, (6, 12), (4, 7)); y, t = .600, .085
    def hf(c, rgb):
        q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); aa = c.px / b.H.H * 1.3; e = q[:, 1] - t * q[:, 2]; B, D, L = tones(col, .5, .30); rgb = over(rgb, L, np.exp(-((q[:, 1] - .93) / .05) ** 2) * ss(-.1, .6, np.cos(a - .5)) * .60); rgb = over(rgb, D, ss(.72, .58, e) * .50); rgb = over(rgb, INK, lk(e - y - .036, .009, aa) * .8)
        if band: rgb = over(rgb, hexc(band), fk(np.abs(e - y - .075) - .030, aa) * .95)
        if net: u = a * .42; g = .070; w = np.minimum(np.abs(((u + e) / g) % 1 - .5), np.abs(((u - e) / g) % 1 - .5)) * g; ro = ss(1.12, 1.02, q[:, 1]); rgb = over(rgb, D * .72, fk(w - .0070, aa) * ro * .92); rgb = over(rgb, L, fk(w - .0026, aa) * ro * .50); d = np.hypot(((u + e) / g) % 1 - .5, ((u - e) / g) % 1 - .5); rgb = over(rgb, D * .6, ss(.20, .12, d) * ro * .8)
        return rgb
    b.hat('helmet', [(y + .022, .374, .406, .432), (y - .004, .410, .484, .474), (y + .010, .418, .496, .482), (y + .042, .408, .446, .474), (y + .16, .402, .424, .468, 2.1), (y + .30, .356, .374, .418, 2.05), (y + .41, .266, .278, .318, 2.), (y + .475, .142, .147, .172, 2.), (y + .492, 0, 0, 0)], 'cloth', 16, t, hf, 1.05, -.01, col=col, br=.03); b.g(grp, 0, (4, 3), None, hull=False)
    for g in (1, -1): b.a.add(skull_lock(b.H, b.sk, f'chin{g}', [(82 * g, .60, .046), (76 * g, .40, .036), (62 * g, .22, .036), (34 * g, .075, .036), (0, .000, .036)], [.024, .020, .018, .018, .018], [.007] * 5, 'head', 8, 'gear', .6, 4, 3., col='#5a5136'))
    return b
def legging(b, grp, col='#b3a67c', boot='#5b3b28', top=1.42):
    """canvas leggings laced at the side over ankle boots"""
    def lf(c, rgb): aa = c.px * 1.3; h = c.part.size[1]; s_ = ((c.s - .25 + .5) % 1 - .5) * c.part.size[0]; rgb = over(rgb, INK, lk(s_, .0045, aa) * .85); m = np.max([lk((c.t - t) * h, .0065, aa) for t in (.20, .36, .52, .68, .84)], 0) * fk(np.abs(s_) - .022, aa); rgb = over(rgb, hexc('#4b3f28'), m); return over(rgb, tones(col)[1], ss(.60, 1., c.t) * .4)
    b.g(grp, 1, (3, 7), (2, 4)).shaft(col, top, 1.99, 1.02, fx=lf, roll=.03); b.g(grp, 0, (8, 7), (4, 4)).shoes(boot, 'boot', C=9); return b
def cartbelt(b, grp, col='#94895c', w=.072, holster=None):
    """woven belt with a row of small ammunition pockets"""
    B, D, L = tones(col)
    def f(c, rgb): n = 12; x = (c.s * n) % 1; aa = c.px * n / c.part.size[0] * 1.3; h = (c.t - .5) * c.part.size[1]; out = ss(.25, .32, c.t) * ss(.75, .68, c.t); fr = fk(np.abs(c.p[:, 0]) - .045, c.px * 1.3) * (c.n[:, 2] > .3); k = out * (1 - fr); rgb = over(rgb, D, (ss(.72, 1., x) + ss(.12, 0, x)) * .55 * k); rgb = over(rgb, INK, lk(np.minimum(x, 1 - x), .055, aa) * k * .9); rgb = over(rgb, L, np.exp(-((x - .4) / .16) ** 2) * .45 * k); rgb = over(rgb, INK, lk(h - .010, .0045, c.px * 1.3) * k * .7); return over(rgb, hexc('#5a5136'), fk(np.abs(np.abs(c.p[:, 0]) - .014) - .010, c.px * 1.3) * fr * out * .9)
    b.g(grp, 0).q((4, 12), ((1, 2), 7), fh=False).belt(.165, w, .024, col, buckle=None, off=.004) if False else None
    y = float(b.Y(.165)); a = np.linspace(0, 2 * np.pi, 18, endpoint=False) + np.pi; G_ = np.array([b.top.at(a, y + dy * w, .004 + o) for dy, o in ((-.5, -.010), (-.5, .020), (.5, .018), (.5, -.010))]); b.g(grp, 0).q((4, 12), ((1, 2), 7), fh=False).a.add(P_('cbelt', G_, lambda v: b.sk.wt(v, 12, keep=('pelvis', 'spine')), 'cloth', True, .9, col=col, fx=f, br=.03)); return b
def bluearm(b, grp, of='top', col='#3f78c9', off=.0065, rows=(3, 4), u=(.10, .92), side='l'):
    """blue band round the upper arm (ours), laid over the sleeve of the group `of` so that it bends with it"""
    q = next(p for p in b.a.parts if p.name == f'{of}.sleeve_l'); sh = q.meta['grid'].shape[:2]; V, W = q.v.reshape(*sh, 3)[:, :-1], q.W.reshape(*sh, -1)[:, :-1]; A, B_ = rows; ring = lambda k: V[A] + (V[B_] - V[A]) * k; c = lambda k: ring(k).mean(0); out = lambda k: ring(k) + unit(ring(k) - c(k)) * off; wt = lambda k: W[A] + (W[B_] - W[A]) * k
    G_ = np.array([out(x) for x in u]); w = np.array([wt(x) for x in u]); w = np.concatenate([w, w[:, :1]], 1).reshape(-1, w.shape[-1]); b.g(grp, 2, (2, 7), (2, 4), hull=False); B, D, L = tones(col)
    p = P_('aband', G_, w, 'cloth', True, .9, auto=np.array([c(x) for x in u]), col=col, br=.04, fx=lambda c_, rgb: over(over(rgb, D, ss(.62, 1., c_.t) * .5), INK, lk(np.minimum(c_.t, 1 - c_.t) * c_.part.size[1] - .010, .003, c_.px * 1.3) * .5)); b.a.add(p if side == 'l' else p.mirror('aband', b.sk)); return b
