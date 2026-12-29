"""f_civ.py: the people on the roads of 1950 (men, women, elders, boys and girls, a mother with a baby on her back) and the carriers with their A-frames.
One pack, one picture: everybody shares jacket, sleeves, hands and shoes. Skirts, waistcoats (region 2) and wrapping cloths (region 7) are painted in a neutral tone; the game gives them one of several colours per person."""
from ours import *
from folk import bun
from ally import wood_fx, straw_fx, rope_fx, STRAW, WOOD
IV, IV2, NEU, WH = '#eae2cf', '#ddd2ba', '#d2cecb', '#f6f2e8'
# colours of jackets, trousers and coats: most people wear undyed cotton, some pale indigo, grey or jade; in winter more dark dyed cloth
DYE = (IV, IV, '#f1ece0', IV, '#c9d3dc', '#cbc9c6', '#c3d0c4', '#ddcac2')
DYEW = (IV, '#efe9db', IV, '#c3cedb', '#93a0b6', '#b3b4bb', '#8f9a95', '#d6c1ba')
def rz(d): a = np.radians(d); return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.]])
def onhead(b, H, f, *a, **k):
    """builds hair or a hat on another skull; the painters look at that skull too"""
    n0 = len(b.a.parts); o = b.H; b.H = H; f(*a, **k); b.H = o
    def wrap(fx):
        def g(c, rgb):
            o = b.H; b.H = H
            try: return fx(c, rgb)
            finally: b.H = o
        return g
    for p in b.a.parts[n0:]:
        if p.meta.get('fx'): p.meta['fx'] = wrap(p.meta['fx'])
    return b
import copy
def part_rows(b, src, name, grp, a, e, near, far, reg=1, back=False):
    """rows a..e of a finished garment as an own piece that uses the picture of the whole garment"""
    R, C = src.meta['grid'].shape[:2]; V = src.v.reshape(R, C, 3)[a:e]; r = e - a; ix = np.arange(r * C).reshape(r, C); A, B_, D, E_ = ix[:-1, :-1].ravel(), ix[:-1, 1:].ravel(), ix[1:, 1:].ravel(), ix[1:, :-1].ravel(); t = np.concatenate([np.stack([A, B_, D], 1), np.stack([A, D, E_], 1)]); src.n = vnormals(src.v, src.tri) if src.n is None else src.n; N = src.n.reshape(R, C, 3)[a:e]
    if (np.cross(V.reshape(-1, 3)[t[:, 1]] - V.reshape(-1, 3)[t[:, 0]], V.reshape(-1, 3)[t[:, 2]] - V.reshape(-1, 3)[t[:, 0]]) * N.reshape(-1, 3)[t[:, 0]]).sum() < 0: t = t[:, ::-1]
    p = Part(name, V.reshape(-1, 3), t, src.st.reshape(R, C, 2)[a:e].reshape(-1, 2), src.size, src.W.reshape(R, C, -1)[a:e].reshape(r * C, -1), src.paint, src.dens, src.name, N.reshape(-1, 3), shape=(r, C), **{k: v for k, v in src.meta.items() if k in ('col', 'fx', 'folds', 'fw', 'br')}); b.g(grp, reg, near, far); b.a.add(p); return p
def hairdome(b, grp, edge, off, col, near=((0, 1, 2, 4, 6, 7), 14), far=((1, 3, 5, 7), 7), fx=None, name='dome', reg=0, tuck=.012, paint='cloth', C=20, top=None, hull=True, rim=None, under=-.060):
    """hair or a cloth that follows the skull: edge = [(degrees from the front, height)] of the lower rim, off = [(share of the way to the crown, distance from the skull)]"""
    H = b.H; th = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; d = np.degrees(np.abs((th + np.pi) % (2 * np.pi) - np.pi)); crown = top or 1.0
    def shape(edge, tuck):
        e = pch(*map(np.array, zip(*edge)), d); G_ = [H.base(th, np.minimum(e + .010, .99), tuck)]
        for u in (0, .16, .36, .58, .78, .92): y = e + (.985 - e) * u; o = np.interp(u, [q[0] for q in off], [q[1] for q in off]); P = H.base(th, y, o); P[:, 1] += (crown - 1.) * u + .02 * u; G_.append(P)
        G_.append(np.tile([0, 1.012 + off[-1][1] * .8 + (crown - 1.), -.03], (C, 1))); return H.world(np.array(G_))
    # the picture is laid out on the first shape; the piece itself has its lower rim turned in under the skin (the head of the crowd is coarse, a rim that lies on it leaves a gap)
    b.g(grp, reg, near, far, hull=hull); p = b.a.add(P_(name, shape(edge, tuck), lambda v: b.sk.one(v, 'head'), paint, True, 1., col=col, fx=fx, br=.05)); q = shape(rim or edge, under); p.v2 = np.concatenate([q, q[:, :1]], 1).reshape(-1, 3); return p
def strands(b, part=True, shine='#77789c', dark='#17141c', k=26):
    """combed hair: fine strands from the parting back to the nape, one soft highlight"""
    def f(c, rgb):
        q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2] + .06); y = q[:, 1]; s_ = np.sin((np.abs(q[:, 0]) * 1.2 + y * .55 + q[:, 2] * .25) * k * 1.9 + 2 * np.sin(a * 2)); rgb = over(rgb, hexc(dark), ss(.35, .95, s_) * .55); rgb = over(rgb, hexc(shine), np.exp(-((y - .86 + .05 * np.cos(a)) / .045) ** 2) * ss(-.3, .6, np.cos(a - .5)) * (.35 + .35 * ss(-.4, .8, s_)))
        if part: rgb = over(rgb, hexc('#d9a986'), fk(np.abs(q[:, 0]) - .009, c.px / b.H.H * 1.4) * ss(-.12, .05, q[:, 2]) * ss(.74, .80, y))
        return rgb
    return f
def cropfx(b, col, tip):
    def f(c, rgb): q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); n = noise(np.c_[a * 5, q[:, 1] * 6, 0 * a], 6.); rgb = over(rgb, hexc(col) * .55, ss(.45, .85, n) * .7); return over(rgb, hexc(tip), np.exp(-((q[:, 1] - .92) / .05) ** 2) * ss(-.2, .7, np.cos(a - .6)) * .55)
    return f
def pouch(b, grp, name, c, ax, prof, col, ears=True, C=12, oval=1., bone=None, near=(7, 9), far=(5, 6), reg=7, X=None, seed=0, squash=None, **m):
    """a wrapping cloth full of household things, tied on top: prof = [(along, radius)] from the bottom; the last rows are the two ends of the knot"""
    ax = unit(np.asarray(ax, float)); X = unit(np.cross([0, 0, 1.], ax) if X is None else np.asarray(X, float)); X = unit(X - ax * (X @ ax)); Z = np.cross(X, ax); th = np.linspace(0, 2 * np.pi, C, endpoint=False); G_ = []; n = len(prof)
    for i, (z, r) in enumerate(prof):
        lump = 1 + (.055 * np.sin(th * 3 + seed + i * .5) + .035 * np.sin(th * 5 + 2 * seed)) * (0 < i < n - 3); kx, kz = (1.75, .42) if ears and i >= n - 2 else (1., oval)
        G_.append(np.asarray(c, float) + ax * (z + (.022 * np.abs(np.sin(th)) if ears and i == n - 1 else 0))[..., None] * 1. + np.outer(np.sin(th) * r * lump * kx, X) + np.outer(np.cos(th) * r * lump * kz, Z) if np.ndim(z + (.022 * np.abs(np.sin(th)) if ears and i == n - 1 else 0)) else np.asarray(c, float) + ax * z + np.outer(np.sin(th) * r * lump * kx, X) + np.outer(np.cos(th) * r * lump * kz, Z))
    B, D, L = tones(col, .5, .30); zk = prof[n - 4][0]; z0, z1 = prof[0][0], prof[-1][0]
    def f(c_, rgb):
        q = c_.p - np.asarray(c); h = q @ ax; a = np.arctan2(q @ X, q @ Z); u = np.clip((h - z0) / max(zk - z0, 1e-4), 0, 1.4); fold = np.sin(a * 7 + 1.4 * np.sin(a * 2 + seed) + u * 1.2); k = ss(.30, .95, u); rgb = over(rgb, D, ss(.25, .95, fold) * k * .62); rgb = over(rgb, L, ss(.45, .95, -fold) * k * .40); rgb = over(rgb, D, ss(.45, .0, u) * .45); rgb = over(rgb, INK, lk(h - zk - .006, .007, c_.px * 1.3) * .75 * ears); s_ = np.abs(((a / np.pi * 2 + .2 * seed) % 1) - .5); return over(rgb, L, np.exp(-((u - .58) / .16) ** 2) * ss(-.2, .7, np.cos(a - .6)) * .35)
    b.g(grp, reg, near, far); W = bone if callable(bone) else (lambda v: b.sk.one(v, bone)); p = b.a.add(P_(name, np.array(G_), W, 'cloth', True, .85, auto=np.array([np.asarray(c, float) + ax * z for z, _ in prof]), col=col, fx=f, br=.05, **m)); return p
def rope(b, grp, name, pts, r=.0085, near=(8, 4), far=None, W=None, reg=0, n=14, col='#b08a54'): b.g(grp, reg, near, far, hull=False).rod(name, pts, r, W or b.wbody, col, 5, n, up=(1, 0, 0), fx=rope_fx, cap=False); return b
def shoulderstraps(b, grp, col, z, reg=7, w=.040, top=.95, low=.10, near=(9, 3)):
    """cloth or straw straps from the load over both shoulders and back under the arms"""
    b.g(grp, reg, near, None, hull=False); Y = lambda t: float(b.Y(t))
    for g in (1, -1):
        f = lambda d, t, o=.031: b.on(d * g, Y(t), o); K_ = [f(120, 1.00), f(88, 1.045), f(56, .99), f(42, .82), f(43, .60), f(58, .40), f(90, .24), f(124, .16)]; q = [np.array([g * .095, Y(top), z])] + [k[0] for k in K_] + [np.array([g * .13, Y(low), z])]; n = [np.array([0, .2, -1.])] + [k[1] for k in K_] + [np.array([0, 0, -1.])]; p = strip(b.sk, f'sst{g}', q, n, w, .024, b.wbody, 'cloth', .9, 18, 4); p.meta.update(col=col, br=.05, fx=straw_fx if col == STRAW else (lambda c, rgb: over(rgb, INK, ss(.86, .96, np.abs(((c.s * 2) % 1) - .5) * 2) * .6))); b.a.add(p)
    return b
# colours of skirts and waistcoats (first list) and of wrapping cloths (second list): muted plant dyes, much blue because these are our people; no strong red, no enemy brown
PALA = ('#46568a', '#3a3f5c', '#7b90b4', '#6f9a8c', '#74597a', '#a87f8c', '#83828f', '#56705c')
PALB = ('#5672ac', '#5d929b', '#8f86b4', '#bd8478', '#d9cfb9', '#88a07a', '#9c9aa6', '#7a5a74')
'''people'''
def civ():
    b = CBody('civ', dict(head=1.62), dict(nose=.92, jaw=1.03, wide=1.0, short=.050, chinw=1.14)); Y = lambda t: float(b.Y(t)); b.H.cover = None; sk = b.sk; up = np.array([0, 1., 0])
    HM = b.H; WOM = dict(hl={0: .905, 8: .880, 20: .830, 34: .765, 46: .69, 55: .59, 64: .47, 72: .37, 80: .32, 90: .34, 104: .34, 120: .28, 140: .20, 160: .16, 180: .15}); HW = Head(sk, lod=0, **{**b.hd, **WOM}); HW.chin = HM.chin; HW.cover = None
    HC = Head(CSk(head=2.02), lod=0, nose=.46, jaw=1.00, wide=1.06, short=.100, chinw=1.10); HC.chin -= .012; HC.cover = None
    b.skull('head', HM); b.skull('headc', HC, ears=True, neck=.046); b.fists('rh', 'relax*.75+fist*.25', 'relax*.45+fist*.55')
    # ---------------------------------------- the short jacket, shared by everybody
    k = .034; SKN = ('#e6b68e', '#bb7c58')
    def fx(c, rgb):
        x, y = c.p[:, 0], c.p[:, 1]; aa = c.px * 1.3; vt = b.T(y); front = c.n[:, 2] > .05; vd = np.abs(x) - pch([.70, .80, .88, 1.05, 1.2], [-.02, .0, .034, .076, .10], vt); s_ = over(np.tile(hexc(SKN[0]), (len(x), 1)), hexc(SKN[1]), np.clip((1 - c.ao) * 1.3, 0, .8)); rgb = over(rgb, s_, fk(vd, aa) * front * (vt > .76))
        xo = pch([-.30, -.02, .20, .46, .60], [-.100, -.086, -.062, -.036, -.030], vt); rgb = over(rgb, INK, lk(x - xo, .0045, aa) * front * (vt < .50) * .75); rgb = over(rgb, hexc(WH), lk(x - xo - .008, .006, aa) * front * (vt < .50) * .6)      # his left side lies over the right one
        return over(rgb, INK, fk(c.t * c.part.size[1] - .006, aa) * .7)
    b.g('full', 1, hull=False); full = b.coat('top', [(-.20, k + .024, k + .026, k + .018), (-.09, k + .014, k + .017, k + .011), (.05, k + .003, k + .007, k + .002), (.20, k - .002, k + .002, k - .003), (.35, k + .005, k + .008, k + .001), (.49, k + .009, k + .012, k + .001), (.62, k + .007, k + .009, k - .004)], IV, 20, 1.15, fx=fx, neck=.066); full.meta.update(ghost=True, aok=.66); n = full.meta['grid'].shape[0]; hy = sk.p('thigh_l')[1]
    def hemW(v):
        """the hem of jacket and waistcoat gives way to the thighs"""
        o = b.wbody(v); O = np.zeros((len(v), sk.nb)); x, y = v[:, 0], v[:, 1]; m = ss(hy, hy - .11, y) * .62 * ss(.015, .11, np.abs(x)); O[:, sk.i('pelvis')] = 1 - m
        for n_, w in (('l', x >= 0), ('r', x < 0)): O[:, sk.i('thigh_' + n_)] += m * w
        q = ss(hy + .02, hy - .01, y)[:, None]; return o * (1 - q) + O * q
    full.W = hemW(full.v)
    part_rows(b, full, 'top', 'up', 4, n, ((0, 1, 2, 3, 5, 7, 9), 12), ((0, 2, 5, 9), 6)); part_rows(b, full, 'top', 'lo', 0, 5, ((0, 1, 2, 4), 12), ((0, 4), 6))
    def git(g):
        def fg(c, rgb): a = (c.s * 2) % 1; a = a if g < 0 else 1 - a; rgb = over(rgb, INK, ss(.84, .96, np.abs(a - .5) * 2) * .7); on = ss(.70, .62, c.t); rgb = over(rgb, hexc('#fffef8'), fk(a - .42, .09) * on); return over(rgb, INK, lk(a - .42, .05, .09) * on * .7)
        return fg
    b.g('up', 1, (8, 3), (3, 3), hull=False)
    for nm, g, off in (('R', -1, .003), ('L', 1, .009)): b.band('git' + nm, [(170 * g, 1.065), (135 * g, 1.062), (100 * g, 1.045), (66 * g, 1.00), (42 * g, .90), (22 * g, .78), (6 * g, .665)] + ([(-10 * g, .55), (-24 * g, .43)] if g > 0 else []), .058, .012, IV, off, 16, 4, dens=1.3, fx=git(g))
    b.q(SL0, SL1).sleeves(IV, 1.27, 1.87, C=12, drop=.012)
    def ribbon(grp, col, reg):      # the tied ribbon on the chest: one loop, two long ends
        b.g(grp, reg, (4, 4), (2, 3), hull=False)
        for nm, q, w in (('ta', [(-17, .47), (-15, .30), (-13, .12), (-13, -.08)], .044), ('tb', [(-24, .47), (-29, .32), (-32, .17), (-33, .02)], .042)): b.band(nm, q, w, .010, col, .022, 8, 4, br=.05)
        b.q((3, 4), None).band('tc', [(-20, .47), (-33, .53), (-46, .50), (-36, .44), (-21, .45)], .034, .010, col, .024, 7, 4, br=.05)
    ribbon('rib', NEU, 2); ribbon('ribm', IV, 1)
    # ---------------------------------------- lower halves
    b.g('leg', 1, *LG(1.66)).trousers(IV2, 1.24, 1.66, bag=.022, gather=.66, C=12); b.g('foot', 1, (3, 7), (2, 4)).shaft(WH, 1.58, 1.99, 1.06, fx=lambda c, rgb: over(rgb, INK, lk((c.t - .22) * c.part.size[1], .010, c.px * 1.3) * .5)); b.g('foot', 0, (7, 7), (4, 4)).shoes('#6b6f86', 'shoe', C=9)
    ank = float(sk.p('foot_l')[1]); hip, knee = sk.p('thigh_l')[1], sk.p('calf_l')[1]
    def lower(grp, name, t0, y1, a0, a1, col, fx, reg, near, far, rows=10, C=22, wave=.030, e=.8):
        """skirt or coat tail from the chest down: follows the back above the hips and both thighs below"""
        y0 = Y(t0); th = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; sg = lambda x, p: np.sign(x) * np.abs(x) ** p; R = []
        for u in np.linspace(0, 1, rows): y = mix(y0, y1, u); q = u ** e; r0 = b.ring(max(y, b.bt[0, 0]), *a0); x, f, bk = (mix(r0[i], a1[i], q) for i in range(3)); zc = mix(r0[3], b.ring(Y(0), 0, 0, 0)[3], u); fo = 1 + wave * u * np.cos(th * 7 + 1.); R.append(np.stack([sg(np.sin(th), .92) * x * fo, np.full(C, y), zc + sg(np.cos(th), .92) * np.where(np.cos(th) > 0, f, bk) * fo], 1))
        R.append(R[-1] * [.93, 1, .93] + [0, .006, 0])
        def W(v):
            o = b.wbody(v); O = np.zeros((len(v), sk.nb)); x, y = v[:, 0], v[:, 1]; k_ = ss(hip + .06, hip - .16, y); L = ss(-.075, .075, x); lo = ss(knee + .05, knee - .16, y) * .30; m_ = k_ * .88 * ss(.004, .105, np.abs(x)); O[:, sk.i('pelvis')] = 1 - m_      # never more than two bones: the hip and the thigh of this side
            for n_, w in (('l', x >= 0), ('r', x < 0)): O[:, sk.i('thigh_' + n_)] += m_ * w
            m = ss(Y(.10), Y(-.05), y)[:, None]; return o * (1 - m) + O * m
        R = np.array(R); b.g(grp, reg, near, far); return b.a.add(P_(name, R, W, 'cloth', True, .95, auto=np.stack([[0, r[:, 1].mean(), r[:, 2].mean()] for r in R]), col=col, fx=fx, br=.05))
    B2, D2, L2 = tones(NEU, .42, .35)
    def pleats(c, rgb):
        a = np.arctan2(c.p[:, 0], c.p[:, 2]); u = 1 - c.t if c.part.v[0, 1] < c.part.v[-1, 1] else c.t; w = np.sin(a * 13 + 1.6 * np.sin(u * 3 + a * 2)); rgb = over(rgb, D2, ss(.30, .98, w) * (.30 + .40 * u)); rgb = over(rgb, L2, ss(.55, 1., -w) * .45); w2 = np.sin(a * 7 + 1.); rgb = over(rgb, D2, ss(.2, .95, -w2) * ss(.35, 1., u) * .40); rgb = over(rgb, D2 * .7, ss(.055, .0, u) * .75); aa = c.px * 1.3; return over(rgb, INK, lk((1 - u) * c.part.size[1] - .030, .004, aa) * .55)
    lower('chima', 'skirt', .385, ank + .050, (k - .008, k - .004, k - .010), (.288, .282, .304), NEU, pleats, 2, ((0, 1, 3, 5, 7, 9, 10), 14), ((0, 4, 9), 8))
    def dfx(c, rgb):
        x = c.p[:, 0]; aa = c.px * 1.3; fr = c.n[:, 2] > .05; B, D, L = tones(IV); a = np.arctan2(x, c.p[:, 2]); rgb = over(rgb, INK, lk(x + .036 + .10 * ss(Y(.3), ank + .2, c.p[:, 1]), .0050, aa) * fr * .85); rgb = over(rgb, D, ss(.2, .95, np.sin(a * 6 + 1.)) * ss(Y(.1), ank + .3, c.p[:, 1]) * .50); rgb = over(rgb, INK, lk(np.abs(a) - 1.62, .020, aa * 5) * ss(Y(.05), Y(-.1), c.p[:, 1]) * .6); h = c.p[:, 1] - c.part.v[:, 1].min(); return over(rgb, INK, lk(h - .030, .0045, aa) * .5)
    lower('duru', 'tail', .35, ank + .265, (k + .005, k + .008, k + .001), (.266, .284, .250), IV, dfx, 1, ((0, 2, 4, 6, 8, 10), 12), ((0, 5, 9), 6), rows=10, wave=.022)
    # ---------------------------------------- waistcoat: open in front, neutral picture, coloured by the game
    th = np.radians(np.linspace(19, 341, 17)); ys = [Y(-.215), Y(-.06), Y(.14), Y(.34), Y(.54), Y(.70), Y(.86), Y(.97), Y(1.045)]; vo = [.036, .034, .027, .024, .024, .024, .024, .024, .024]; B, D, L = tones(NEU, .45, .3); tp = b.top
    def vfx(c, rgb):
        d = np.minimum(c.s, 1 - c.s) * c.part.size[0]; aa = c.px * 1.3; x, y = c.p[:, 0], c.p[:, 1]; rgb = over(rgb, INK, lk(d - .012, .004, aa) * .7); rgb = over(rgb, L, lk(d - .022, .005, aa) * .5); q = bx(np.abs(x), y, .118, Y(.17), .038, .032, .005); fr = c.n[:, 2] > .1; rgb = over(rgb, INK, lk(q, .0045, aa) * fr * .85); rgb = over(rgb, L, lk(y - Y(.17) - .026, .005, aa) * fk(q, aa) * fr * .6); rgb = over(rgb, D, ss(.35, .9, noise(c.p * [1, .5, 1], 9.)) * .35)
        for t in (.10, .28, .46): q = ci(x, y, .058, Y(t), .010); rgb = over(over(rgb, INK, fk(q - .004, aa) * fr), hexc('#e8dfc8'), fk(q, aa) * fr)
        return rgb
    G_ = np.array([tp.at(th, np.full(len(th), max(y, Y(-.195))), o) for y, o in zip(ys, vo)]); G_[0][:, 1] = ys[0]; b.g('vest', 2, (8, 13), (4, 7)).a.add(P_('vest', G_, hemW, 'cloth', False, 1., auto=np.array([0, Y(.5), tp.at(np.array([0.]), np.array([Y(.5)]))[0, 2] * 0]), col=NEU, fx=vfx, br=.05))
    # winter: the waistcoat gets a trimming of cream fur (baeja); over the high skirt of the women it ends above the hips
    vs = b.a.parts[-1]; vs.meta['grid'] = G_; v2 = copy.copy(vs); v2.v = np.array([tp.at(th, np.full(len(th), max(y, Y(-.195))), o) for y, o in zip(ys, [.05, .05, .052, .047, .034, .026, .024, .024, .024])]).reshape(-1, 3); v2.n = None; part_rows(b, v2, 'vestw', 'vestw', 2, 9, ((0, 1, 2, 3, 4, 5, 6), 13), ((0, 2, 4, 6), 7), reg=2); FURT = dict(paint='fur', tuft=(.030, .040), br=.05); edge = [(64, 1.045), (42, .985), (27, .87), (20, .70), (19, .45)]; low_ = lambda t: [(d, t) for d in (22, 60, 100, 140, 180, 220, 260, 300, 338)]
    for grp, ts, tb_ in (('fur', (.20, -.02, -.20), -.205), ('furw', (.30, .16), .135)):
        b.g(grp, 1, (7, 4), (4, 3), hull=False)
        for g in (1, -1): b.band(f'{grp}{g}', [(g * d, t) for d, t in edge + [(19, t) for t in ts]], .046, .020, CREAM, .030 if grp == 'fur' else .036, 14, 4, W=hemW, rect_of='fur.fur1' if (grp, g) != ('fur', 1) else None, **FURT)
        b.q((10, 4), (6, 3)).band(f'{grp}h', low_(tb_), .050, .022, CREAM, .038 if grp == 'fur' else .050, 18, 4, W=hemW, rect_of='fur.furh' if grp == 'furw' else None, **FURT)
    # ---------------------------------------- hair and hats
    hairdome(b, 'crop', [(0, .800), (30, .790), (52, .690), (70, .560), (90, .600), (110, .500), (135, .300), (180, .235)], [(0, .018), (.3, .040), (1, .048)], '#2b2831', fx=cropfx(b, '#2b2831', '#74759a'), near=((0, 1, 3, 5, 7), 12), far=((1, 4, 7), 6))
    onhead(b, HW, hairdome, b, 'whair', [(0, .895), (14, .870), (34, .775), (54, .600), (72, .430), (92, .370), (120, .290), (180, .200)], [(0, .020), (.3, .036), (1, .040)], '#2c2731', near=((0, 1, 3, 5, 7), 12), far=((1, 4, 7), 6), fx=strands(b), rim=[(0, .805), (14, .800), (34, .755), (54, .600), (72, .430), (92, .370), (120, .290), (180, .200)]); b.g('whair', 0, (5, 7), (3, 5)); bun(b, (0, .270, -.470), .96); b.a.parts[-1].meta.update(col='#2c2731', fx=None); b.a.parts[-1].paint = 'cloth'; b.a.parts[-1].meta['fx'] = lambda c, rgb: over(over(rgb, hexc('#17141c'), ss(.2, .9, np.sin(c.s * 40 + c.t * 9)) * .6), hexc('#77789c'), ss(.45, .9, c.n[:, 1]) * .5)
    q = b.H.world(np.array([[x, .290 + .02 * x, -.560] for x in (-.30, 0, .30)])); b.q((2, 4), None).rod('pin', q, [.0075, .0075, .0075], 'head', '#d8d4e2', 5, up=(0, 0, 1))
    def towelfx(c, rgb): q = HM.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); B, D, L = tones(WH, .55, .2); rgb = over(rgb, D, ss(.30, .95, np.sin(q[:, 1] * 30 + 3.0 * np.cos(a) + 2 * noise(c.p, 9.))) * .45); rgb = over(rgb, hexc('#6f8fc4'), lk(q[:, 1] - np.interp(np.degrees(np.abs(a)), [0, 60, 110, 180], [.745, .56, .40, .28]), .020, c.px / HM.H * 1.3) * .8); return rgb
    hairdome(b, 'wtow', [(0, .715), (30, .690), (56, .500), (80, .330), (110, .250), (150, .160), (180, .110)], [(0, .040), (.25, .070), (.7, .070), (1, .060)], WH, near=((0, 1, 3, 5, 7), 13), far=((1, 4, 7), 7), fx=towelfx, reg=5, tuck=.020)
    for j, (d, L_) in enumerate(((171, .34), (190, .28))): b.q((3, 4), None).a.add(skull_lock(HM, sk, f'wt{j}', [(d, .30, .070), (d + 2, .16, .095), (d + 5, .30 - L_, .105)], [.060, .095, .110], [.014] * 3, 'head', 6, 'cloth', .8, 4, 3., col=WH, br=.05))
    headband(b, 'towel', WH, True, .700)
    for p in b.a.parts:
        if p.meta['grp'] == 'towel': p.meta['reg'] = 5
    onhead(b, HC, hairdome, b, 'cropc', [(0, .790), (30, .790), (52, .700), (72, .560), (92, .560), (120, .400), (180, .300)], [(0, .010), (.3, .020), (1, .024)], '#4a4655', near=((0, 1, 3, 5, 7), 12), far=((1, 4, 7), 6), fx=cropfx(b, '#4a4655', '#8a8cab'))
    def bobfx(c, rgb): q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); s_ = np.sin(a * 34 + 1.5 * np.sin(a * 5)); rgb = over(rgb, hexc('#17141c'), ss(.30, .95, s_) * .60); return over(rgb, hexc('#8386ae'), np.exp(-((q[:, 1] - .84 + .03 * np.sin(a * 9)) / .038) ** 2) * ss(-.4, .5, np.cos(a - .4)) * .75)
    onhead(b, HC, hairdome, b, 'bob', [(0, .640), (34, .640), (46, .560), (56, .200), (90, .120), (180, .090)], [(0, .062), (.25, .078), (1, .056)], '#2c2731', near=((0, 1, 3, 5, 7), 16), far=((1, 4, 7), 8), fx=bobfx, C=24, tuck=.030)
    gat_(b); beard_(b)
    # winter caps that cover the ears, dark cloth with a rim of fur (nambawi)
    def namfx(c, rgb):
        q = b.H.local(c.p); a = np.arctan2(q[:, 0], q[:, 2]); u = 1 - c.t if c.part.v[0, 1] > c.part.v[-1, 1] else c.t; B, D, L = tones('#3f4a72', .5, .30); rgb = np.tile(B, (len(a), 1)); rgb = over(rgb, L, np.exp(-((u - .62) / .10) ** 2) * ss(-.3, .7, np.cos(a - .5)) * .55); rgb = over(rgb, D, ss(.5, .95, np.sin(a * 4)) * ss(.9, .5, u) * .5); f_, fd, fl = tones(CREAM, .42, .3); n = noise(np.c_[a * 9, u * 30, 0 * a], 3.); fur = over(np.tile(f_, (len(a), 1)), fd, ss(.40, .80, n) * .75); fur = over(fur, fl, ss(.45, .15, n) * .6); m = fk(u - .245 - .030 * (n - .5), .02); rgb = over(rgb, fur, m); return over(rgb, INK, lk(u - .262 - .030 * (n - .5), .012, .02) * .8)
    NM = [(0, .770), (26, .760), (48, .640), (64, .420), (90, .270), (120, .190), (150, .110), (180, .070)]
    hairdome(b, 'nam', NM, [(0, .062), (.16, .088), (.36, .070), (.7, .062), (1, .058)], '#3f4a72', near=((0, 1, 2, 4, 6, 7), 14), far=((1, 3, 5, 7), 7), fx=namfx, reg=5, tuck=.024); onhead(b, HC, hairdome, b, 'namc', NM, [(0, .076), (.16, .104), (.36, .094), (.7, .084), (1, .066)], '#3f4a72', near=((0, 1, 2, 4, 6, 7), 14), far=((1, 3, 5, 7), 7), fx=namfx, reg=5, tuck=.020)
    def feltfx(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; r = np.hypot(q[:, 0], q[:, 2]); e = q[:, 1] - .05 * q[:, 2]; return over(rgb, hexc('#3b3d4e'), fk(np.abs(e - .775) - .040, aa) * fk(r - .47, aa))
    b.g('felt', 5, ((0, 1, 2, 4, 6, 7, 8, 9), 12), ((1, 2, 4, 7, 9), 7)).hat('felt', [(.700, .345, .388, .436), (.690, .520, .555, .580), (.706, .545, .580, .604), (.720, .515, .550, .575), (.722, .378, .418, .462), (.830, .366, .404, .446), (.985, .318, .350, .384), (1.055, .240, .282, .306), (1.025, .110, .160, .180), (1.010, 0, 0, 0)], 'cloth', 18, .05, feltfx, 1.0, -.01, col='#9497a3', br=.05)
    # ---------------------------------------- things they carry
    zb = -float(b.ring(Y(.55), 0, 0, k + .004)[2] - b.ring(Y(.55), 0, 0, 0)[3]); bx_ = b.wbody
    pouch(b, 'bojb', 'boj', (.0, Y(.36), zb - .135), (0, 1, 0), [(-.165, .02), (-.160, .110), (-.095, .180), (.0, .195), (.085, .160), (.140, .070), (.160, .040), (.205, .062), (.222, .012)], NEU, bone=bx_, X=(1, 0, 0), oval=.78, near=(8, 10), far=(5, 6), seed=1); b.g('bojb', 7, (9, 4), (4, 3), hull=False).band('bst', [(80, .12), (54, .32), (28, .56), (-4, .80), (-34, .96), (-66, 1.03), (-104, 1.00), (-140, .86), (-170, .66)], .062, .016, NEU, .026, 20, 5, br=.05, fx=lambda c, rgb: over(rgb, D, ss(.3, .9, np.sin(c.s * 25 + c.t * 4)) * .5))
    pouch(b, 'hb', 'hbu', HM.world(np.array([0, 1.155, -.03])), (0, 1, 0), [(-.066, .06), (-.060, .150), (.000, .205), (.070, .195), (.125, .130), (.160, .055), (.176, .036), (.216, .058), (.232, .012)], NEU, bone='head', X=(1, 0, 0), oval=.92, near=(8, 10), far=(5, 6), seed=2); b.g('hb', 1, (3, 8), None).lathe('ring', [(-.020, .060), (-.018, .098), (.012, .108), (.022, .080)], 'head', WH, HM.world(np.array([0, 1.070, -.03])), (0, 1, 0), 10, paint='cloth', fx=rope_fx)
    arm = unit(sk.p('hand_l') - sk.p('lowerarm_l')); hand = sk.p('hand_l') + arm * .125
    pouch(b, 'hbu', 'bag', hand + arm * .150, -arm, [(-.115, .02), (-.110, .075), (-.055, .118), (.015, .112), (.070, .068), (.105, .030), (.125, .022), (.160, .040), (.172, .008)], NEU, bone='hand_l', X=(1, 0, 0), oval=.86, near=(7, 8), far=(4, 5), seed=3)
    # bedding, rolled and tied, with the family pot and a gourd bowl
    c0 = np.array([0, Y(.70), zb - .120]); h3 = np.array([.225, .165, .115])
    def bedfx(c, rgb): q = c.p - c0; aa = c.px * 1.3; B, D, L = tones(NEU, .45, .35); v = q[:, 1] / .066 + .12 * np.sin(q[:, 0] * 14); e = np.abs((v % 1) - .5); rgb = over(rgb, D, ss(.30, .5, e) * .75); rgb = over(rgb, L, ss(.22, .0, e) * .35); return over(rgb, INK, ss(.44, .5, e) * .55)
    b.g('bed', 7, (6, 9), (4, 6)).box('bed', c0, h3 * 2, bx_, NEU, C=12, p=4.2, edge=.42, fx=bedfx, paint='cloth'); b.g('bed', 1, (4, 8), (3, 5)).lathe('mat', [(-.250, .0), (-.250, .058), (.250, .058), (.250, 0)], bx_, '#dcc48e', c0 + [0, -.235, .010], (1, 0, 0), 10, paint='cloth', fx=straw_fx)
    for g in (1, -1): x = g * .125; rope(b, 'bed', f'rp{g}', [c0 + [x, -.30, .02], c0 + [x, -.235, -.075], c0 + [x, -.05, -.128], c0 + [x, .14, -.118], c0 + [x, .180, -.02], c0 + [x, .15, .105]], .0095)
    shoulderstraps(b, 'bed', '#b9a071', zb + .01, reg=0)
    b.g('pot', 0, (6, 9), (4, 6)).lathe('pot', [(-.070, 0), (-.066, .075), (-.020, .128), (.030, .134), (.036, .150), (.044, .150), (.050, .128), (.052, 0)], bx_, '#4b4c58', c0 + [-.035, .236, -.005], (0, 1, 0), 12, fx=lambda c, rgb: over(rgb, hexc('#9a9db0'), np.exp(-((c.p[:, 1] - c.part.v[:, 1].mean()) / .018) ** 2) * ss(.2, .9, c.n @ unit(np.array([.5, .3, -.6]))) * .7)); b.g('pot', 0, (4, 8), (3, 5)).lathe('gourd', [(.0, .118), (.034, .112), (.070, .075), (.086, .0)], bx_, '#c89b57', c0 + [-.035, .286, -.005], (0, 1, 0), 10, fx=lambda c, rgb: over(rgb, hexc('#f0cf94'), ss(.4, .95, c.n[:, 1]) * .5))
    baby_(b, zb)
    # the boy's books in a cloth, tied across the back
    b.g('book', 7, (4, 7), (3, 4)).box('book', (.02, Y(.50), zb - .050), (.30, .165, .085), bx_, NEU, rz(28), C=8, p=5., edge=.30, fx=lambda c, rgb: over(over(rgb, D, ss(.2, .9, np.sin(c.q[:, 0] * 30 + c.q[:, 1] * 18)) * .45), INK, lk(c.q[:, 0], .006, c.px * 1.3) * (c.face == 2) * .6)); b.g('book', 7, (9, 4), (4, 3), hull=False).band('bkst', [(196, .44), (240, .24), (282, .24), (318, .42), (350, .64), (378, .84), (400, .97), (430, 1.03), (470, .98), (508, .80), (530, .66)], .052, .013, NEU, .010, 20, 5, br=.05)
    # walking stick of the elder (frame of the weapon bone)
    b.g('cane', 0, (4, 5), (2, 4)); b.weapon(lambda: b.rod('cane', [(0, 0, -.16), (0, .004, .10), (0, -.004, .45), (0, 0, .80)], [.0165, .0150, .0140, .0115], 'weapon_r', '#8a5a35', 6, up=(0, 1, 0), fx=wood_fx))
    aframe_(b, zb)
    S = EYE; worry = dict(calm=dict(angry=-.55), loud=dict(angry=-.90, wide=.45, mouth='gasp')); GREY = dict(hair='#a7a2a4', hair_d='#7c7780', hair_l='#e2dcd6'); DK = dict(hair='#2b2831', hair_d='#1a1720', hair_l='#74759a')
    face = lambda skin, x, **o: dict(face={**EYE, 'skin': skin[0], 'shade': skin[1], **x}, **{**dict(col=DK), **worry, **o})
    F_ = [face(('#dfac84', '#b2704d'), dict(MEN[0], blush=.12)), face(('#d0996d', '#9e5f3e'), dict(MEN[4], stubble=.50, wrinkle=.45)),
          face(('#ebba92', '#c4825e'), dict(brow='#2a1f22', brow_w=.028, brow_in=(.062, .528), brow_mid=(.156, .552), brow_out=(.244, .528), eye_w=.0930, up=(.4500, .5020, .4790), lash=.0265, wing=.014, blush=.30, mouth='#a8483f', lip=.35, mouth_w=.058, iris='#2f1d17', iris2='#7a5138'), H=HW),
          face(('#e0ab80', '#b0714e'), dict(brow='#3a2c2c', brow_w=.028, brow_in=(.060, .518), brow_mid=(.158, .542), brow_out=(.250, .512), eye_w=.0850, open_=.88, lash=.0230, wing=.008, wrinkle=.60, blush=.18, mouth='#97463c', lip=.22, mouth_w=.062), H=HW),
          face(('#d8a67e', '#a86d4b'), dict(brow='#c9c3bd', brow_w=.050, brow_in=(.056, .510), brow_mid=(.156, .548), brow_out=(.268, .508), eye_w=.0800, open_=.80, wrinkle=1., stache=1., stache_w=.155), col=GREY),
          face(('#eebd93', '#c9845f'), dict(brow='#2a2024', brow_w=.030, brow_in=(.074, .545), brow_mid=(.152, .570), brow_out=(.222, .552), eye_w=.0990, up=(.4540, .5120, .4880), lo=(.4130,), iris_r=(.0520, .0620), iris='#33201a', iris2='#8f6040', lash=.0230, blush=.42, mouth_w=.052, mouth='#a9493c'), head='headc')]
    T = dict(
        civ_m=dict(base='head up rh foot ', h=1.70, set='civ', opts=dict(man='', elder='beard', tie='ribm', lo='lo leg', duru='duru leg', crop='crop', towel='towel', felt='felt', gat='gat', vest='vest', bojb='bojb', bed='bed pot', hbu='hbu', cane='cane'), faces=dict(man=[0, 1], elder=[4]), size=dict(elder=.965), gait=dict(cane='cane', bed='load', bojb='load'),
            variants=[['man', 'lo', 'crop', 'vest', 'bed'], ['elder', 'duru', 'gat', 'cane', 'tie'], ['man', 'lo', 'towel', 'crop', 'bojb', 'tie'], ['man', 'duru', 'felt', 'crop', 'hbu', 'tie'], ['elder', 'lo', 'vest', 'towel', 'crop', 'cane'], ['man', 'lo', 'felt', 'crop', 'vest', 'bojb']]),
        civ_w=dict(base='head up rh foot chima rib ', h=1.66, set='civ', opts=dict(hair='whair', wtow='wtow', headb='hb', bojb='bojb', hbu='hbu', baby='baby'), faces=dict(baby=[2], hair=[2, 3], wtow=[3, 2]), size=dict(hair=.955, wtow=.95), gait=dict(headb='head', bojb='load'),
            variants=[['hair', 'headb'], ['wtow', 'baby'], ['wtow', 'headb', 'hbu'], ['hair', 'bojb'], ['hair', 'hbu'], ['wtow', 'bojb']]),
        civ_c=dict(base='headc up rh foot ', h=1.20, set='civ', opts=dict(boy='lo leg ribm cropc', girl='chima rib bob', book='book', hbu='hbu', bojb='bojb'), faces=dict(boy=[5], girl=[5]), size=dict(boy=.70, girl=.68), gait=dict(bojb='load'),
            variants=[['boy', 'book'], ['girl', 'hbu'], ['boy', 'bojb'], ['girl', 'book'], ['boy'], ['girl']]),
        # the same people in winter: fur-trimmed waistcoats, caps over the ears, long coats
        civ_m_winter=dict(dye=DYEW, base='head up rh foot leg ', h=1.70, set='civ', opts=dict(man='', elder='beard', lo='lo vest fur', duru='duru vestw furw', crop='crop', towel='towel', nam='nam', bojb='bojb', bed='bed pot', hbu='hbu', cane='cane'), faces=dict(man=[0, 1], elder=[4]), size=dict(elder=.965), gait=dict(cane='cane', bed='load', bojb='load'),
            variants=[['man', 'duru', 'nam', 'crop', 'hbu'], ['elder', 'duru', 'nam', 'cane'], ['man', 'lo', 'towel', 'crop', 'bed'], ['man', 'lo', 'nam', 'crop', 'bojb'], ['man', 'duru', 'towel', 'crop', 'bojb'], ['elder', 'lo', 'nam', 'hbu']]),
        civ_w_winter=dict(dye=DYEW, base='head up rh foot chima rib ', h=1.66, set='civ', opts=dict(hair='whair', wtow='wtow', nam='nam', baeja='vestw furw', headb='hb', bojb='bojb', hbu='hbu', baby='baby'), faces=dict(baby=[2], hair=[2, 3], wtow=[3, 2]), size=dict(hair=.955, wtow=.95), gait=dict(headb='head', bojb='load'),
            variants=[['hair', 'nam', 'baeja', 'hbu'], ['wtow', 'baby'], ['wtow', 'baeja', 'headb'], ['hair', 'nam', 'baeja', 'bojb'], ['wtow', 'baeja', 'hbu'], ['hair', 'nam', 'baeja']]),
        civ_c_winter=dict(dye=DYEW, base='headc up rh foot namc ', h=1.20, set='civ', opts=dict(boy='lo leg cropc vest fur', girl='chima rib bob vestw furw', book='book', hbu='hbu', bojb='bojb'), faces=dict(boy=[5], girl=[5]), size=dict(boy=.70, girl=.68), gait=dict(bojb='load'),
            variants=[['boy', 'book'], ['girl'], ['boy'], ['girl', 'hbu'], ['boy', 'bojb'], ['girl', 'book']]),
        porter=dict(base='head up lo leg rh foot jig ', h=1.70, set='porter', opts=dict(towel='towel', hair='crop', vest='vest', tie='ribm', arm='arm', crate='crate', sacks='sacks', cans='cans', mat='mat', stick='stick'), faces=dict(towel=[0, 1], hair=[1, 0]), gait=dict(stick='staff'),
        variants=[['towel', 'hair', 'vest', 'crate', 'mat', 'stick'], ['hair', 'arm', 'sacks', 'stick', 'tie'], ['towel', 'hair', 'cans', 'arm', 'stick', 'tie'], ['hair', 'vest', 'sacks', 'mat', 'stick'], ['towel', 'hair', 'crate', 'arm', 'stick', 'tie'], ['hair', 'vest', 'cans', 'stick']]))
    b.pal = {'n': NEU, 2: PALA, 7: PALB, 'n1': IV, 1: DYE}
    # what lies over what. 1 = 1.2 cm
    low = lambda y0, n_: (lambda v: ss(y0, y0 - .06, v[:, 1]) * n_); b.lay = {'vest': 3, 'vestw': 3, 'fur': 4, 'furw': 4, 'chima': low(hip - .06, 3), 'duru': low(hip - .04, 4), 'rib': 1, 'ribm': 1, 'nam': 2, 'namc': 2, 'rh': 4, 'beard': 5, 'baby': 4, 'baby.tie0': 5, 'baby.tie1': 5, 'bojb.bst': 5, 'book.bkst': 5,
             **{f'{g}.{n_}{s_}': 5 for g, n_ in (('bed', 'sst'), ('jig', 'sst'), ('bed', 'rp')) for s_ in (1, -1)}}
    # the crowd of the road: [piece, outfit] = one person, [piece, outfit, piece, outfit] = a grown-up with a child at the hand; kids = who stands in for a person called with a small scale
    b.extra = dict(civ=dict(set='civ', h=1.66, parts=['civ_m', 'civ_w', 'civ_c'], order=[[1, 0, 2, 0], [0, 0], [1, 1], [0, 1], [1, 3, 2, 5], [0, 2], [1, 2], [0, 5, 2, 4], [1, 4], [0, 4], [1, 1, 2, 3], [0, 3], [1, 5]], kids=[[2, 0], [2, 3], [2, 4], [2, 1], [2, 2], [2, 5]]),
                   civ_winter=dict(set='civ', h=1.66, parts=['civ_m_winter', 'civ_w_winter', 'civ_c_winter'], order=[[1, 5, 2, 0], [0, 0], [1, 1], [0, 1], [1, 2, 2, 1], [0, 2], [1, 3], [0, 3, 2, 2], [1, 4], [0, 4], [1, 1, 2, 3], [0, 5], [1, 0]], kids=[[2, 0], [2, 1], [2, 2], [2, 3]]))
    return b, F_, ['full up rh foot lo leg head crop', 'up lo leg vest fur', 'up chima vestw furw', 'head nam', 'headc namc', 'head up chima rib whair hb foot rh hbu', 'head up chima baby wtow', 'head up duru leg gat beard ribm cane', 'headc up lo leg cropc book', 'headc up chima bob', 'up lo leg bojb towel felt', 'up lo leg bed pot', 'head up lo leg jig crate mat towel arm', 'up lo leg jig sacks', 'up lo leg jig cans stick'], T
def gat_(b, y=.785, col='#33313c'):
    """horsehair hat: thin wide brim, tall round crown, ribbon under the chin"""
    b.g('gat', 5, ((0, 1, 3, 4, 6, 7, 9), 14), ((1, 3, 4, 7, 9), 8))
    def f(c, rgb):
        q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 0], q[:, 2]); brim = r > .345; rgb = over(rgb, hexc('#7e7b8c'), np.where(brim, np.maximum(lk((r / .055) % 1 - .5, .16, aa / .055), lk((a / .10) % 1 - .5, .14, .12) * .7), lk((q[:, 1] / .05) % 1 - .5, .16, aa / .05)) * .45); rgb = over(rgb, hexc('#a6a3b4'), np.exp(-((r - .60) / .035) ** 2) * .45 * brim * ss(-.6, .5, np.cos(a - .5))); rgb = over(rgb, hexc('#8a88a0'), np.exp(-((a - .5) / .35) ** 2) * ~brim * .35); return over(rgb, hexc('#16141b'), fk(np.abs(q[:, 1] - y - .070) - .024, aa) * ~brim)
    b.hat('gat', [(y + .020, .300, .335, .385), (y - .034, .660, .680, .705, 2.05), (y - .020, .684, .704, .729, 2.05), (y - .004, .660, .680, .705, 2.05), (y + .046, .318, .345, .390), (y + .060, .296, .322, .360), (y + .200, .268, .292, .324), (y + .375, .240, .260, .288), (y + .395, .215, .234, .260), (y + .400, 0, 0, 0)], 'cloth', 26, .03, f, 1.0, -.01, col=col, br=.03)
    b.g('gat', 0, (3, 14), (2, 7), hull=False); H = b.H; th = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi; d = np.degrees(np.abs((th + np.pi) % (2 * np.pi) - np.pi)); e = np.interp(d, [0, 60, 110, 180], [.735, .700, .640, .600]); b.a.add(P_('mang', H.world(np.array([H.base(th, e + dy, o) for dy, o in ((-.045, .016), (.0, .026), (.050, .016))])), lambda v: b.sk.one(v, 'head'), 'cloth', True, .8, col='#2b2932'))
def beard_(b):
    """soft white beard in three broad locks"""
    H = b.H; f = float(H.base(np.array([0.]), np.array([.05]), 0.)[0, 2]); b.g('beard', 0, (4, 5), (3, 4))
    for k_, (x, l, w) in enumerate(((-.085, .27, .070), (.085, .27, .070), (.0, .46, .100))): e = 1 - (x / .16) ** 2; q = np.array([(x * .80, .085, f * (.84 + .16 * e) + .004), (x * 1.04, -.010, f * (.92 + .13 * e) + .024), (x * .80, -.010 - l * .52, f * (.92 + .13 * e) + .020), (x * .30, -.010 - l, f * .98 + .020)]); b.a.add(lock(b.sk, f'bd{k_}', H.world(q), np.array([.75, 1.15, .85, .06]) * w * H.H, np.array([.30, .60, .46, .05]) * w * H.H, [0, 0, 1], 'head', 6, 8, 'cloth', 1.2, p=2.)); b.a.parts[-1].meta.update(col='#e9e4dc', fx=lambda c, rgb: over(rgb, hexc('#a39da6'), ss(.2, .95, np.sin(c.s * 38 + c.t * 3)) * .55))
def baby_(b, zb):
    """a baby asleep on the back, held by a quilted wrap that is tied over the breast"""
    Y = lambda t: float(b.Y(t)); C = 20; th = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; bk = np.clip(-np.cos(th), 0, 1); R = []
    for t, o, bu in ((.03, .016, .020), (.05, .046, .070), (.20, .044, .125), (.38, .040, .165), (.55, .038, .165), (.68, .038, .130), (.74, .034, .090), (.72, .008, .055)): P = b.top.at(th, np.full(C, Y(t)), o); P[:, 2] -= bk ** 1.2 * bu; P[:, 0] *= 1 + .06 * bk * (1 - bk); R.append(P)
    B, D, L = tones(NEU, .45, .35)
    def f(c, rgb): a = np.arctan2(c.p[:, 0], c.p[:, 2] + .05); y = c.p[:, 1]; u = a / .30; v = y / .085; d = np.abs(np.sin((u + v) * np.pi / 1.)) * np.abs(np.sin((u - v) * np.pi / 1.)); rgb = over(rgb, D, ss(.30, .0, d) * .55); rgb = over(rgb, L, ss(.55, 1., d) * .35); top_ = ss(Y(.64), Y(.68), y); return over(rgb, L, top_ * .55)
    b.g('baby', 7, (7, 12), (4, 7)).a.add(P_('wrap', np.array(R), b.wbody, 'cloth', True, .9, col=NEU, fx=f, br=.05, auto=np.stack([[0, r[:, 1].mean(), r[:, 2].mean()] for r in R])))
    b.g('baby', 7, (3, 4), None, hull=False)
    for j, (d0, d1) in enumerate(((-6, -14), (6, 12))): b.band(f'tie{j}', [(d0, .60), (d1, .46), (d1 * 1.3, .30)], .040, .012, NEU, .050, 6, 4, br=.05)
    c = np.array([.030, Y(.98), zb - .150]); fw = unit(np.array([.80, .10, -.60])); up = unit(np.array([.22, 1., .10])); X = unit(np.cross(up, fw)); up = np.cross(fw, X); r = .100; th = np.linspace(0, 2 * np.pi, 18, endpoint=False) + np.pi; G_ = []
    for u in (-1, -.86, -.55, -.15, .25, .60, .88, 1): s_ = np.sqrt(max(0, 1 - u * u)); wide = 1.05 - .10 * u; G_.append(c + up * u * r * 1.02 + np.outer(np.sin(th) * s_ * r * wide, X) + np.outer(np.cos(th) * s_ * r * 1.04, fw))
    def bf(c_, rgb):      # sleeping face, red cheeks, a little hair
        q = c_.p - c; x, y, z = q @ X / r, q @ up / r, q @ fw / r; aa = c_.px / r * 1.3; fr = z > .1; rgb = over(rgb, hexc('#d38c66'), ss(.1, -.7, y) * .35); rgb = over(rgb, hexc('#e88b77'), np.exp(-(((np.abs(x) - .50) / .20) ** 2 + ((y + .20) / .16) ** 2)) * .75 * fr); yy = y + .02 + .9 * (np.abs(x) - .36) ** 2; rgb = over(rgb, hexc('#38242a'), lk(yy - .0, .085, aa) * fk(np.abs(np.abs(x) - .36) - .19, aa) * fr); rgb = over(rgb, hexc('#a8473f'), fk(np.hypot(x / 1.5, y + .42) - .070, aa) * fr); hl = .50 + .10 * np.cos(np.arctan2(x, z) * 9) * .5 - .55 * ss(.35, -.4, z); return over(rgb, hexc('#2f2a33'), fk(hl - y, aa * 2))
    b.g('baby', 0, (7, 10), (4, 6)).a.add(P_('bhead', np.array(G_), b.wbody, 'cloth', True, 1.6, auto=np.array([c + up * u * r for u in (-1, -.86, -.55, -.15, .25, .60, .88, 1)]), col='#f4c9a4', fx=bf, br=.0))
def aframe_(b, zb):
    """the wooden carrying frame, its loads and the forked stick"""
    Y = lambda t: float(b.Y(t)); S3 = b.wbody; zz = zb - .012; b.g('jig', 0, (3, 5), (2, 4))
    for g in (1, -1): b.q(((1, 3, 5), 5), ((1, 5), 4)).rod(f'pole{g}', [(g * .185, Y(-.52), zz + .02), (g * .140, Y(.45), zz - .012), (g * .070, Y(1.50), zz - .030)], [.022, .020, .015], S3, WOOD, 6, 5, fx=wood_fx, rect_of='jig.pole1' if g < 0 else None); b.q(((1, 3, 5), 5), ((1, 5), 4)).rod(f'fork{g}', [(g * .150, Y(.02), zz), (g * .165, Y(.24), zz - .21), (g * .175, Y(.60), zz - .37)], [.019, .016, .011], S3, WOOD, 6, 5, fx=wood_fx, rect_of='jig.fork1' if g < 0 else None)
    b.q(((1, 2), 4), None)
    for k_, t in enumerate((-.10, .40, 1.24)): x = np.interp(t, [-.52, .45, 1.50], [.185, .140, .070]); b.rod(f'bar{k_}', [(-x, Y(t), zz - .006), (x, Y(t), zz - .006)], .013, S3, WOOD, 5, fx=wood_fx)
    shoulderstraps(b, 'jig', STRAW, zb + .006, reg=0, w=.046)
    b.g('mat', 0, (4, 8), (3, 5)).lathe('mat', [(-.26, 0), (-.26, .064), (.26, .064), (.26, 0)], S3, STRAW, (0, Y(1.27), zz - .125), (1, 0, 0), 10, fx=straw_fx)
    def cf(c, rgb): x = np.where(c.face == 0, c.q[:, 2], c.q[:, 0]); aa = c.px * 1.3; hw = np.where(c.face == 0, c.h[2], c.h[0]); rgb = over(rgb, INK, np.max([lk(c.q[:, 1] - y, .0065, aa) for y in (-.045, .045)], 0) * (c.face != 1) * .8); ed = fk(hw - .034 - np.abs(x), aa) * (c.face != 1); rgb = over(rgb, hexc('#8b9058'), ed); rgb = over(rgb, INK, lk(np.abs(x) - hw + .034, .0055, aa) * (c.face != 1) * .8); return over(rgb, hexc('#e5dcae'), fk(bx(x, c.q[:, 1], .0, .0, .070, .012, .003), aa) * (c.face == 2) * .85)
    b.g('crate', 0, (4, 4), (4, 4)); b.box('crate', (0, Y(.34), zz - .175), (.42, .255, .26), S3, '#777c4c', C=4, p=12., edge=.06, fx=cf); b.box('crate2', (.01, Y(.84), zz - .170), (.35, .185, .23), S3, '#6d7347', C=4, p=12., edge=.06, fx=cf)
    sk_ = lambda s_: (lambda c, rgb: over(over(cloth_col(c, *tones('#d9cba4'), (.9, 1.05), .8, .06, [stroke(c, q, (.002, .018, .003)) for q in (((.1, .2), (.13, .5), (.1, .8)), ((.35, .25), (.38, .5), (.33, .75)), ((.62, .2), (.6, .5), (.66, .8)), ((.86, .3), (.84, .55), (.9, .8)))]), hexc('#5f84c0'), lk(c.q[:, 0], .030, c.px * 1.3) * (np.abs(c.q[:, 1]) < c.h[1] * .7) * (c.face == 2) * .75), hexc('#a7824c'), lk(c.q[:, 1] - s_ * c.h[1] * .72, .010, c.px * 1.3)))
    b.g('sacks', 0, (5, 8), (4, 5)); b.box('sack0', (0, Y(.26), zz - .180), (.44, .200, .28), S3, '#d9cba4', C=10, p=3., edge=.36, fx=sk_(1)); b.box('sack1', (.015, Y(.66), zz - .175), (.41, .190, .26), S3, '#d9cba4', C=10, p=3., edge=.36, fx=sk_(-1), rect_of='sacks.sack0'); b.box('sack2', (-.01, Y(1.04), zz - .160), (.36, .175, .23), S3, '#d9cba4', C=10, p=3., edge=.36, fx=sk_(1), rect_of='sacks.sack0')
    b.g('cans', 0, (4, 4), (4, 4))
    def jf(c, rgb): aa = c.px * 1.3; x = np.where(c.face == 0, c.q[:, 2], c.q[:, 0]); y = c.q[:, 1]; hw = np.where(c.face == 0, c.h[2], c.h[0]); d = np.minimum(np.abs(x / hw - y / c.h[1]), np.abs(x / hw + y / c.h[1])); rgb = over(rgb, tones('#6f7a4a')[1], lk(d, .16, .05) * (c.face != 1) * (np.abs(y) < c.h[1] * .8) * .8); return over(rgb, tones('#6f7a4a')[2], lk(np.abs(x) - hw * .86, .010, aa) * .6)
    for i, x in enumerate((-.115, .115)): b.box(f'can{i}', (x, Y(.46), zz - .165), (.200, .390, .175), S3, '#6f7a4a', C=4, p=9., edge=.12, fx=jf, rect_of='cans.can0' if i else None)
    b.q((4, 8), (3, 5)).lathe('drum', [(-.20, 0), (-.20, .095), (.20, .095), (.20, 0)], S3, '#5e6a48', (0, Y(1.07), zz - .155), (1, 0, 0), 10, fx=lambda c, rgb: over(rgb, tones('#5e6a48')[2], np.max([lk(c.p[:, 0] - x, .014, c.px * 1.3) for x in (-.085, .085)], 0) * .7))
    for g in (1, -1): x = g * .110; rope(b, 'jig', f'rp{g}', [(x, Y(.05), zz - .02), (x, Y(.06), zz - .315), (x, Y(.55), zz - .330), (x, Y(1.05), zz - .300), (x, Y(1.34), zz - .150), (x, Y(1.30), zz - .02)], .0095, near=(6, 4))
    def staff():
        b.q(((1, 3, 6, 7), 5), ((1, 6), 4)).rod('stick', [(0, 0, -.22), (0, .004, .20), (0, -.004, .82)], [.0165, .0185, .0170], 'weapon_r', WOOD, 6, 6, up=(0, 1, 0), fx=wood_fx)
        for g in (1, -1): b.q(((1, 4), 4), None).rod(f'fk{g}', [(0, 0, -.19), (g * .034, 0, -.28), (g * .060, 0, -.37)], [.016, .015, .013], 'weapon_r', WOOD, 5, 4, up=(0, 1, 0), fx=wood_fx)
    b.g('stick', 0, (4, 5), (2, 4)); b.weapon(staff); bluearm(b, 'arm', 'up'); b.a.parts[-1].meta['reg'] = 0
FAM = dict(civ=civ)
