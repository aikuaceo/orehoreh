"""Weapons, headgear, webbing, packs and civilian things for the crowd soldiers. D.far = 1 builds the light version."""
from parts import *
class D: far = 0; prof = None; body = None      # prof: the upper garment of the man being built (set by trunk_), straps lie on it
def trunk_at(y):
    p = D.prof; ys = [r[0] for r in p]; return tuple(np.interp(y, ys, [r[i] for r in p]) for i in (1, 2, 3))
def surf(x, y, front, off, normal=False):
    """point on the outside of the garment, off metres above the cloth"""
    rx, rf, rb = trunk_at(y); r = rf if front else rb; p = 2.3; u = min(.985, abs(x) / rx); z = (1 - u ** p) ** (1 / p); n = unit(np.array([np.sign(x) * u ** (p - 1) / rx, 0, z ** (p - 1) / r])); q = np.array([x + n[0] * off, Y(y), .012 + (z * r + n[2] * off) * (1 if front else -1)]); return (q, n * (1, 1, 1 if front else -1)) if normal else q
def drape(p, n, off, high=1.25):
    """moves strap points along their normals onto the outermost cloth of the man being built (trunk, and the sleeves near the shoulder)"""
    if not D.body: return p
    p = np.array(p, float); T0 = [b.v[b.tri] for b in D.body[:1]]; T1 = [b.v[b.tri] for b in D.body]
    for i in range(len(p)):
        T = np.concatenate(T1 if p[i][1] - DY > high else T0); o = p[i] + n[i] * .12; d = -n[i]; a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-12; f = np.where(ok, 1 / np.where(ok, det, 1), 0); q = o - a; u = f * (q * h).sum(1); r = np.cross(q, e1); v = f * (r @ d); t = f * (e2 * r).sum(1); m = ok & (u > -.02) & (v > -.02) & (u + v < 1.02) & (t > 0)
        if m.any():
            k = .12 - t[m].min() + off
            if -.03 < k < .075: p[i] = p[i] + n[i] * k
    return p
def cross(side, low, off, top=.090, n=4):
    """loop over one shoulder and round the other hip, lying on the cloth; returns points and weights"""
    s = side; rl = trunk_at(low)[0]; q = []; ts = np.linspace(.0, 1, n)
    f = lambda t: (np.interp(t, [0, 1], [-top, rl * .90]), 1.375 + (low + .045 - 1.375) * t ** 1.12)
    A = [surf(s * f(t)[0], f(t)[1], True, off, True) for t in ts]; B = [surf(s * f(t)[0], f(t)[1], False, off, True) for t in ts[::-1]]; T = (np.array([-s * top, Y(1.452) + off * .9, .006]), unit(np.array([-s * .45, 1., 0]))); H = [(np.array([s * (rl + off), Y(low), z]), np.array([s * 1., 0, 0])) for z in ((.045, -.030) if not D.far else (.006,))]
    def over(front):      # the shoulder is round: a point between chest (or back) and the top of the shoulder
        a, n_ = surf(-s * top, 1.424, front, off * .8, True); return a, unit(n_ * .75 + np.array([-s * .2, .8, 0]))
    q = [T] + ([over(True)] if not D.far else []) + A + H + B + [over(False)] + [T]; N_ = np.array([b for _, b in q]); P_ = drape(np.array([a for a, _ in q]), N_, off); return P_, [tw(p[1] - DY) if p[1] - DY < 1.42 else {S3: 1} for p in P_], N_
def sg(n, f): return f if D.far else n
HW = {HD: 1}
# ---------------------------------------------------------------- weapons (socket frame, chunky)
def rifle(patch='gun', bayonet=True, length=.92, mag='box', scope=False):
    """bolt action or self loading rifle: wood stock, steel barrel, bright bayonet"""
    k = length / .92
    if D.far:
        q = [zloft([(-.30, -.014, .022, .060, 0), (-.05, .020, .023, .030, .3), (.58 * k, .050, .022, .024, 1)], 4, patch + '_wood', p=8), zloft([(.55 * k, .055, .013, .013, 0), (.90 * k, .055, .013, .013, 1)], 4, patch + '_steel', p=8)]
        if bayonet: q.append(zloft([(.88 * k, .052, .010, .020, 0), (1.24 * k, .056, .002, .003, 1)], 4, 'blade', p=8, cap=(0, 1)))
        return on_weapon(q)
    q = [zloft([(-.31, -.016, .022, .064, 0), (-.30, -.015, .024, .066, .02), (-.15, .002, .024, .050, .2), (-.05, .020, .021, .030, .34), (.03, .030, .027, .036, .45), (.20, .040, .027, .033, .62), (.44, .047, .024, .028, .84), (.62 * k, .051, .021, .023, 1)], 6, patch + '_wood', p=2.8),
         zloft([(.60 * k, .056, .013, .013, 0), (.92 * k, .056, .012, .012, 1)], 5, patch + '_steel'), zloft([(-.02, .068, .015, .016, .1), (.17, .072, .016, .016, .6)], 5, patch + '_steel'),
         box((-.062, .055, .035), (-.012, .073, .053), patch + '_steel', {'weapon_r': 1}, hull=False), box((-.008, .064, .84 * k), (.008, .098, .858 * k), patch + '_steel', {'weapon_r': 1}, hull=False)]
    if mag == 'box': q.append(box((-.016, -.030, .06), (.016, .020, .125), patch + '_steel', {'weapon_r': 1}, hull=False))
    if mag == 'long': q.append(box((-.016, -.085, .075), (.016, .02, .13), patch + '_steel', {'weapon_r': 1}))
    if bayonet: q.append(zloft([(.88 * k, .050, .010, .021, 0), (.96 * k, .052, .009, .022, .2), (1.26 * k, .058, .002, .003, 1)], 4, 'blade', p=2.))
    return on_weapon(q)
def smg(patch='gun', kind='drum'):
    """drum = PPSh, box = M3 / Thompson, side = Sten / Owen"""
    if D.far:
        q = [zloft([(-.30, -.014, .024, .056, 0), (.24, .045, .026, .034, 1)], 4, patch + '_wood', p=8), zloft([(.22, .056, .024, .026, 0), (.52, .056, .022, .024, 1)], 4, patch + '_steel', p=8)]
        if kind == 'drum': q.append(loft([Ring((0, -.045, .125), .082, .082, .082, ax=(1, 0, 0), ay=(0, 1, 0), w={'weapon_r': 1}), Ring((0, -.045, .185), .082, .082, .082, ax=(1, 0, 0), ay=(0, 1, 0), w={'weapon_r': 1})], 6, patch + '_steel', (1, 1)))
        else: q.append(box((-.018, -.19, .12), (.018, .02, .17), patch + '_steel', {'weapon_r': 1}))
        return on_weapon(q)
    q = [zloft([(-.31, -.016, .023, .062, 0), (-.15, .002, .025, .050, .3), (-.05, .020, .022, .030, .5), (.04, .034, .028, .036, .7), (.24, .044, .026, .032, 1)], 6, patch + '_wood', p=2.8), zloft([(-.02, .070, .020, .020, .1), (.20, .066, .022, .024, .4), (.24, .058, .027, .029, .5), (.50, .058, .025, .027, .9), (.53, .058, .016, .017, 1)], 6, patch + '_steel')]
    if kind == 'drum': q.append(loft([Ring((0, -.050, .120), .084, .084, .084, ax=(1, 0, 0), ay=(0, 1, 0), w={'weapon_r': 1}, v=0, sharp=True), Ring((0, -.050, .190), .084, .084, .084, ax=(1, 0, 0), ay=(0, 1, 0), w={'weapon_r': 1}, v=1, sharp=True)], 9, 'drum', (2, 2)))
    elif kind == 'side': q.append(box((.02, .035, .12), (.21, .075, .165), patch + '_steel', {'weapon_r': 1}))
    else: q.append(box((-.017, -.20, .115), (.017, .02, .165), patch + '_steel', {'weapon_r': 1}))
    return on_weapon(q)
def lmg(patch='gun', kind='pan'):
    """pan = DP-27, top = Bren / ZB-26, bar = BAR"""
    if D.far: q = [zloft([(-.32, -.014, .026, .064, 0), (.10, .034, .028, .040, 1)], 4, patch + '_wood', p=8), zloft([(.08, .052, .026, .032, 0), (.95, .056, .017, .018, 1)], 4, patch + '_steel', p=8)]
    else: q = [zloft([(-.34, -.018, .025, .072, 0), (-.17, .000, .027, .054, .3), (-.05, .020, .023, .032, .5), (.05, .032, .029, .040, .7), (.12, .038, .029, .040, 1)], 6, patch + '_wood', p=2.8), zloft([(-.02, .062, .024, .030, .0), (.14, .060, .030, .042, .2), (.40, .056, .027, .033, .5), (.44, .056, .017, .017, .55), (.88, .056, .016, .016, .9), (.90, .056, .026, .026, .92), (1.0, .056, .030, .030, 1)], 6, patch + '_steel')]
    if kind == 'pan': q.append(loft([Ring((0, .108, .14), .118, .118, .118, w={'weapon_r': 1}, v=0, sharp=True, ax=(1, 0, 0), ay=(0, 0, 1)), Ring((0, .142, .14), .104, .104, .104, w={'weapon_r': 1}, v=1, sharp=True, ax=(1, 0, 0), ay=(0, 0, 1))], sg(9, 6), 'drum', (2, 2) if not D.far else (1, 1)))
    elif kind == 'top': q.append(box((-.017, .08, .10), (.017, .27, .16), patch + '_steel', {'weapon_r': 1}, M=(rot(x=-10), np.array([0, 0, .02]))))
    else: q.append(box((-.019, -.12, .13), (.019, .02, .19), patch + '_steel', {'weapon_r': 1}))
    for s in ((-1, 1) if not D.far else ()): q.append(tube([(s * .012, .040, .70), (s * .050, .004, .46)], .008, 4, patch + '_steel', {'weapon_r': 1}, hull=False))
    return on_weapon(q)
def pistol(patch='gun'):
    return on_weapon([zloft([(-.045, .050, .015, .022, 0), (.20, .052, .013, .018, 1)], sg(5, 4), patch + '_steel', p=3), box((-.014, -.05, -.02), (.014, .04, .03), patch + '_wood', {'weapon_r': 1}, hull=False)])
def grenade(patch='gun'):
    """stick grenade"""
    if D.far: return on_weapon([zloft([(-.09, .0, .015, .015, 0), (.10, 0, .015, .015, .45), (.11, 0, .038, .038, .5), (.22, 0, .038, .038, 1)], 5, patch + '_wood')])
    return on_weapon([zloft([(-.10, .0, .018, .018, 0), (-.06, 0, .014, .014, .2), (.10, 0, .015, .015, 1)], 5, patch + '_wood'), zloft([(.09, 0, .034, .034, 0), (.10, 0, .040, .040, .1), (.21, 0, .040, .040, .9), (.225, 0, .032, .032, 1)], 7, patch + '_steel')])
def bugle():
    if D.far: return on_weapon([zloft([(-.16, .02, .012, .012, 0), (.14, .02, .016, .016, .6), (.27, .02, .062, .062, 1)], 5, 'brass')])
    q = [zloft([(-.20, .02, .016, .016, 0), (-.185, .02, .009, .009, .05), (.08, .02, .013, .013, .45), (.20, .02, .030, .030, .75), (.27, .02, .064, .064, .97), (.275, .02, .067, .067, 1)], 7, 'brass', (1, 0)), zloft([(.272, .02, .066, .066, 0), (.17, .02, .018, .018, 1)], 7, 'brass', (0, 1), hull=False)]
    a = np.linspace(0, 2 * np.pi, 9); q.append(tube(np.c_[0 * a, -.030 + .040 * np.cos(a), .02 + .115 * np.sin(a)], .011, 5, 'brass', {'weapon_r': 1}, ref=(1, 0, 0), cap=(0, 0))); q.append(box((-.004, -.10, -.02), (.004, .0, .09), 'redcloth', {'weapon_r': 1}, hull=False)); return on_weapon(q)
def sling_rifle(patch='gun', side=-1, bayonet=False):
    """a rifle carried across the back"""
    ps = rifle(patch, bayonet=bayonet); M = rot(z=0); ax = unit(np.array([side * .34, -1, 0.])); up = unit(np.array([0, 0, -1.])); lx = np.cross(up, ax); T = np.stack([lx, up, ax], 1); c = np.array([side * .10 * -1, Y(1.36), -.155])
    for p in ps: v = (p.v - WT) @ WR_; n = p.n @ WR_; p.v = (v * np.array([.9, .9, .95])) @ T.T + c; p.n = n @ T.T; p.W = np.repeat(wts({S3: 1}), len(p.v), 0)
    return ps
# ---------------------------------------------------------------- headgear (yo = metres above the head joint, radii on a real head)
def dome(patch, rows, seg, cap=1, **k):
    R = []
    for r in rows: o = r[4] if len(r) > 4 else {}; R.append(hring(r[0], r[1], r[2], r[3], z=o.get('z', 0), p=o.get('p', 2.1), v=o.get('v'), sharp=o.get('sharp', False), f=o.get('f'), d=o.get('d')))
    return loft(R, seg, patch, (0, cap), **k)
def tilt(ps, x=0, z=0, y=0, about=.07, off=(0, 0, 0)):
    """tips headgear: x > 0 forward, z > 0 to his right"""
    c = np.array([0, HJ[1] + about * HEAD, HC[2]]); M = rot(x, y, z)
    for p in ps: p.v = (p.v - c) @ M.T + c + np.asarray(off); p.n = p.n @ M.T
    return ps
def helmet_ssh(patch='helmet'):
    """round steel helmet with a small flared edge (SSh-40)"""
    if D.far: return [dome(patch, [(.052, .118, .134, .124), (.105, .110, .120, .118), (.160, .074, .080, .080), (.182, .02, .02, .02)], 6)]
    return tilt([dome(patch, [(.060, .092, .100, .096, {'v': 0}), (.048, .121, .140, .126, {'v': .04, 'sharp': True}), (.062, .117, .131, .122, {'v': .12}), (.095, .112, .121, .119, {'v': .35}), (.135, .098, .105, .106, {'v': .62}), (.165, .070, .075, .078, {'v': .85}), (.182, .030, .032, .034, {'v': .97})], 10)], 4)
def helmet_m1(patch='helmet', net=False):
    """American M1: round, deep, small brim"""
    if D.far: return [dome(patch, [(.050, .120, .144, .122), (.105, .114, .122, .120), (.162, .078, .082, .084), (.186, .02, .02, .02)], 6)]
    return tilt([dome(patch, [(.062, .092, .100, .096, {'v': 0}), (.050, .122, .150, .122, {'v': .04, 'sharp': True}), (.060, .117, .134, .119, {'v': .12}), (.095, .115, .124, .120, {'v': .36}), (.138, .102, .108, .109, {'v': .64}), (.170, .074, .078, .082, {'v': .87}), (.188, .030, .032, .034, {'v': .97})], 10)], 3)
def helmet_mk2(patch='helmet'):
    """British shallow steel helmet with a wide brim"""
    if D.far: return [dome(patch, [(.092, .160, .172, .172), (.112, .110, .118, .118), (.165, .055, .06, .06)], 6)]
    return tilt([dome(patch, [(.088, .090, .10, .10, {'v': 0}), (.078, .164, .178, .178, {'v': .06, 'sharp': True}), (.100, .118, .126, .126, {'v': .36}), (.135, .100, .108, .108, {'v': .6}), (.165, .066, .070, .070, {'v': .85}), (.176, .03, .03, .03, {'v': .96})], 10)], 5)
def cap_field(patch='cap', visor=.045, soft=1., star=True):
    """soft cloth cap with a visor (NK and Chinese summer cap)"""
    q = [dome(patch, [(.062, .097, .134, .100, {'v': 0}), (.105, .100, .129, .106, {'v': .34}), (.150, .112 * soft, .126 * soft, .116 * soft, {'v': .62}), (.172, .098, .104, .102, {'v': .84}), (.180, .050, .052, .052, {'v': .96})], sg(9, 6))]
    a = np.linspace(-.95, .95, sg(5, 3)); r0 = np.c_[np.sin(a) * .097, 0 * a + .072, np.cos(a) * .130]; r1 = np.c_[np.sin(a) * .100, .058 - .010 * np.cos(a), np.cos(a) * (.124 + visor) - .012]; q.append(sheet(r0, r1, patch + '_visor', HEAD, HC)); return tilt(q, 3)
def cap_side(patch='cap2'):
    """side cap worn at an angle"""
    f = lambda t: 1.
    q = [dome(patch, [(.070, .092, .127, .100, {'v': 0}), (.110, .092, .127, .106, {'v': .45}), (.160, .052, .112, .098, {'v': .8}), (.186, .012, .092, .086, {'v': .98})], sg(8, 6))]; return tilt(q, 2, 7)
def cap_peaked(patch='cap', band=True, peak='leather'):
    """officer: wide flat top, band, shiny visor"""
    q = [dome(patch, [(.062, .097, .134, .100, {'v': 0}), (.108, .099, .129, .104, {'v': .30, 'sharp': True}), (.150, .134, .156, .130, {'v': .62}), (.168, .128, .158, .122, {'v': .80}), (.172, .060, .070, .060, {'v': .95})], sg(10, 6))]; a = np.linspace(-1., 1., sg(6, 3)); r0 = np.c_[np.sin(a) * .097, 0 * a + .074, np.cos(a) * .130]; r1 = np.c_[np.sin(a) * .100, .056 - .012 * np.cos(a), np.cos(a) * .164 - .012]; q.append(sheet(r0, r1, peak, HEAD, HC)); return tilt(q, 3)
def ushanka(patch='fur', down=True):
    """quilted cap with fur flaps: the big winter silhouette"""
    q = [dome(patch, [(.066, .102, .114, .108, {'v': .0}), (.096, .128, .138, .134, {'v': .20}), (.134, .134, .142, .140, {'v': .42, 'sharp': True}), (.140, .112, .118, .118, {'v': .50}), (.182, .104, .110, .110, {'v': .68}), (.208, .074, .078, .078, {'v': .84}), (.219, .024, .026, .026, {'v': .97})], sg(10, 6))]
    if down:      # flaps over the ears, a little open
        for s in (1, -1):
            c = [Ring((s * r[0] * HEAD, HJ[1] + r[1] * HEAD, HC[2] + r[2] * HEAD), r[3] * HEAD, r[4] * HEAD, r[4] * HEAD, w=HW, p=2.6, v=v) for r, v in (((.100, .098, -.006, .024, .058), .22), ((.116, .045, -.004, .028, .062), .1), ((.124, -.014, .004, .026, .050), .05), ((.128, -.052, .012, .012, .022), .0))]; q.append(loft(c[::-1], sg(6, 4), patch, (1, 0)))
    return tilt(q, 2)
def beret(patch='cap', side=-1):
    """pulled down over one ear"""
    d = lambda y, dx: (lambda t: np.repeat(np.array([[side * dx, y, 0.]]), len(np.atleast_1d(t)), 0))
    q = [dome(patch, [(.078, .097, .126, .102, {'v': 0}), (.100, .100, .125, .105, {'v': .25}), (.132, .128, .130, .122, {'v': .55, 'd': d(-.004, .022)}), (.150, .118, .112, .112, {'v': .75, 'd': d(-.004, .024)}), (.162, .060, .06, .06, {'v': .95, 'd': d(-.002, .020)})], sg(10, 6))]; return tilt(q, 2, -side * -8)
def slouch(patch='cap', up=1):
    """Australian hat, left side pinned up"""
    def brim(t):
        a = -np.pi / 2 + np.atleast_1d(t) * 2 * np.pi; k = np.clip((np.cos(a) * up - .25) / .6, 0, 1) ** .8; return np.c_[-np.cos(a) * k * .070 * HEAD, k * .085 * HEAD, 0 * a]
    q = [dome(patch, [(.082, .098, .124, .104, {'v': .30}), (.078, .176, .188, .178, {'v': .0, 'sharp': True, 'd': brim}), (.088, .103, .127, .108, {'v': .32, 'sharp': True}), (.150, .096, .114, .102, {'v': .66}), (.184, .070, .084, .080, {'v': .9}), (.176, .02, .05, .05, {'v': 1.})], sg(12, 8))]; return tilt(q, 3, 3)
def gat():
    """black horsehair hat of an old man"""
    return tilt([dome('gat', [(.108, .086, .092, .092, {'v': .28}), (.104, .200, .205, .205, {'v': 0, 'sharp': True}), (.112, .086, .092, .092, {'v': .3, 'sharp': True}), (.215, .066, .070, .070, {'v': .9, 'sharp': True}), (.218, .02, .02, .02, {'v': 1})], sg(12, 8))], 2)
def towel(patch='white'):
    """white cloth tied round the head"""
    return [dome(patch, [(.078, .100, .128, .104, {'v': 0}), (.095, .107, .131, .111, {'v': .4}), (.118, .103, .121, .107, {'v': 1})], sg(9, 6), 0), box((-.03, HJ[1] + .085 * HEAD, HC[2] - .125 * HEAD), (.03, HJ[1] + .115 * HEAD, HC[2] - .10 * HEAD), patch, HW, hull=False)]
def hair(patch='hair', kind='short'):
    if kind == 'bun':      # a married woman: smooth hair parted in the middle, a low knot with a long pin (binyeo)
        q = [dome(patch, [(.000, .073, .046, .084, {'v': .0, 'z': -.012}), (.048, .082, .078, .094, {'v': .3}), (.100, .086, .106, .099, {'v': .6}), (.138, .070, .094, .082, {'v': .85}), (.156, .02, .03, .03, {'v': 1})], sg(10, 6)), loft([Ring((0, HJ[1] + y * HEAD, HC[2] - (.114 - .1 * abs(y - .012)) * HEAD), r * 1.18 * HEAD, r * HEAD, r * HEAD, w=HW) for y, r in ((-.030, .012), (-.010, .038), (.022, .043), (.044, .016))], sg(7, 4), 'hair', (1, 1))]
        if not D.far: q.append(box((-.078 * HEAD, HJ[1] + .006 * HEAD, HC[2] - .122 * HEAD), (.078 * HEAD, HJ[1] + .016 * HEAD, HC[2] - .112 * HEAD), 'whitehair', HW, hull=False))
        return q
    return [dome(patch, [(.040, .084, .078, .092, {'v': .0, 'z': -.010}), (.080, .094, .104, .100, {'v': .3}), (.118, .096, .110, .104, {'v': .6}), (.152, .072, .086, .082, {'v': .85}), (.168, .02, .03, .03, {'v': 1})], sg(9, 6))]
def sheet(r0, r1, patch, k=1., c=(0, 0, 0), w=None, thick=.006, hull=True):
    """a thin plate between two edges (visors, flaps): top and bottom side"""
    r0, r1 = np.asarray(r0) * k, np.asarray(r1) * k; o = np.array([c[0], HJ[1] if w is None else c[1], c[2]]); n = len(r0); v = np.concatenate([r0, r1, r0 - (0, thick, 0), r1 - (0, thick, 0)]) + o; t = []
    for i in range(n - 1): a, b, e, d = i, i + 1, n + i, n + i + 1; t += [(a, e, d), (a, d, b), (2 * n + a, 2 * n + b, 2 * n + d), (2 * n + a, 2 * n + d, 2 * n + e), (e, 2 * n + e, 2 * n + d), (e, 2 * n + d, d)]
    t = np.array(t); a = v[t]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); s = fn[0][1]; t = t if s > 0 else t[:, ::-1]; u = np.linspace(0, 1, n); uv = np.concatenate([np.c_[u, 0 * u + 1], np.c_[u, 0 * u], np.c_[u, 0 * u + 1], np.c_[u, 0 * u]]); return Piece(v, normals(v, t), uv, t, np.repeat(wts(w or HW), len(v), 0), patch, 0, hull)
def leaves(n=9, seed=1, patch='leaf', big=1.):
    """twigs stuck in the helmet net"""
    r = np.random.default_rng(seed); out = []
    for i in range(sg(n, 5)):
        a = 2 * np.pi * (i + r.uniform(-.2, .2)) / sg(n, 5); e = r.uniform(.25, .95); d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); p = np.array([0, HJ[1] + .095 * HEAD, HC[2]]) + d * np.array([.112, .085, .118]) * HEAD; L, w = r.uniform(.07, .11) * big, r.uniform(.028, .042) * big; sd = unit(np.cross(d, (0, 1, .3))); t = unit(d * .8 + np.array([0, .5, 0]) + sd * r.uniform(-.7, .7)); sd = unit(np.cross(t, d) + 1e-3); v = np.array([p, p + t * L * .5 + sd * w, p + t * L, p + t * L * .5 - sd * w]); nn = unit(d + (0, .3, 0)); tri = np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]); out.append(Piece(v, np.tile(nn, (4, 1)), np.array([(.5, 0), (1, .5), (.5, 1), (0, .5)]), tri, np.repeat(wts(HW), 4, 0), patch, 0, False))
    return out
# ---------------------------------------------------------------- webbing: positions with real body heights
TR = {'y': 1.00, 'rx': .178, 'rf': .150, 'rb': .128}
def belt(patch='belt', y=.995, rx=None, rf=None, rb=None, h=.044, buckle=True):
    a = trunk_at(y); rx, rf, rb = [max(a[i], trunk_at(y - h / 2)[i], trunk_at(y + h / 2)[i]) + .004 for i in range(3)]
    q = [loft([Ring((0, Y(y - h / 2), .012), rx, rf, rb, p=2.3, w=tw(y), v=0, sharp=True), Ring((0, Y(y + h / 2), .012), rx, rf, rb, p=2.3, w=tw(y), v=1, sharp=True)], sg(10, 6), patch, (0, 0), hull=not D.far)]
    if buckle and not D.far: q.append(box((-.028, Y(y - .026), rf + .004), (.028, Y(y + .026), rf + .022), 'buckle', tw(y), hull=False))
    return q
def pouch(x, y, w=.075, h=.080, d=.045, patch='pouch', yaw=None, rx=None, rf=None, rb=None, ww=None):
    """box on the belt; x = angle in degrees from the front, + = his left"""
    rx, rf, rb = [q + .002 for q in trunk_at(max(y, .99))]; a = np.radians(x); p = np.array([np.sin(a) * rx, 0, .012 + np.cos(a) * (rf if np.cos(a) > 0 else rb)]); return [box((-w / 2, -h, -.012), (w / 2, .012, d), patch, ww or tw(y), M=(rot(y=x if yaw is None else yaw), p + (0, Y(y), 0)), taper=(1, 1, .94, .94))]
def path_body(pts, r=.03): return pts
def roll_cross(patch='roll', r=.052, side=1, low=.95, **_):
    """rolled blanket or rice bag worn across the body: from his right shoulder to his left hip (side = 1) and round the back"""
    p, w, _ = cross(side, low, r * .74, top=.098, n=2 if D.far else 4); return [tube(p, [(r, r * .90)] * len(p), sg(6, 4), patch, w, cap=(0, 0), ref=(0, 0, 1))]
def bandolier(patch='bandolier', side=1, w=.036, low=.985, t=.018, top=.086, **_):
    p, W, N = cross(side, low, .007 if not D.far else .013, top=top, n=3 if D.far else 5); return [flat(p, w, t, patch, W, N=N)]
def flat(p, w, t, patch, W, seg=4, N=None):
    """a flat strap lying on the trunk: outside follows the direction away from the body axis"""
    p = np.asarray(p, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); R = []
    for i in range(len(p)):
        if N is not None: o = N[i]
        else: o = p[i] * np.array([1, 0, 1]) - (0, 0, .012); o = unit(o + 1e-6) if np.linalg.norm(o) > .03 else np.array([0, 1., 0]); o = o + (np.array([0, 1.2, 0]) if p[i][1] > Y(1.40) else 0)
        o = unit(o - d[i] * np.dot(o, d[i])); ax = np.cross(d[i], o); R.append(Ring(p[i], w, t, .004, ax=ax, ay=o, p=5, w=W[i]))
    return loft(R, seg, patch, (0, 0))
def strap(pts, patch='strap', w=.018, t=.010, hull=False):
    """pts: (x, real height, z, bone); the points are laid on the garment, the shoulder point (height > 1.42) stays free"""
    q = []
    for x, y, z, _ in pts: q.append((np.array([x, Y(1.452) + .006, .006]), unit(np.array([np.sign(x) * .45, 1., 0]))) if y > 1.42 else surf(x, y, z > 0, .008, True))
    N_ = np.array([b for _, b in q]); return [flat(drape(np.array([a for a, _ in q]), N_, .008), w, t, patch, [{b: 1} if isinstance(b, str) else b for *_, b in pts], N=N_)]
def pack(patch='pack', w=.29, h=.30, d=.13, y=1.13, blanket='roll', z=-.128):
    q = [box((-w / 2, Y(y), z - d), (w / 2, Y(y + h), z + .02), patch, {S3: 1}, taper=(.92, .85, 1, 1))]
    if blanket: q.append(loft([Ring((x, Y(y + h + .045), z - d * .42), r, r, r, ax=(0, 0, 1), ay=(0, 1, 0), w={S3: 1}, v=v, sharp=False) for x, r, v in ((-w * .62, .045, 0), (-w * .60, .058, .06), (w * .60, .058, .94), (w * .62, .045, 1))] if not D.far else [Ring((x, Y(y + h + .045), z - d * .42), .056, .056, .056, ax=(0, 0, 1), ay=(0, 1, 0), w={S3: 1}, v=v) for x, v in ((-w * .60, 0), (w * .60, 1))], sg(7, 5), blanket, (1, 1)))
    if not D.far:
        for s in (1, -1): q += strap([(s * .100, 1.445, .01, S3), (s * .104, 1.405, .1, S3), (s * .112, 1.345, .118, S3), (s * .134, 1.265, .150, S3), (s * .185, 1.185, .110, S3)])
    return q
def bag(x=105, y=.99, w=.20, h=.20, d=.075, patch='bag'):
    return pouch(x, y, w, h, d, patch, ww={P: .75, ('thigh_l' if x > 0 else 'thigh_r'): .25})
def canteen(x=-140, y=.985, patch='canteen'):
    a = np.radians(x); p = np.array([np.sin(a) * .20, Y(y - .075), .012 + np.cos(a) * .165]); M = rot(y=x); R = [Ring(p + M @ np.array([0, yy, 0]), r, r2, r2, ax=M @ np.array([1., 0, 0]), ay=M @ np.array([0, 0, 1.]), w={P: 1}, v=v) for yy, r, r2, v in ((-.085, .040, .024, 0), (-.05, .062, .038, .3), (.03, .062, .038, .7), (.062, .028, .024, 1))]; return [loft(R, sg(7, 4), patch, (1, 1))]
def jige():
    """A-frame carrier with ammunition boxes and a rice bag"""
    w = {S3: 1}; q = []; z0 = -.165
    for s in (1, -1): q.append(tube([(s * .19, Y(.72), z0 - .02), (s * .15, Y(1.10), z0 - .01), (s * .07, Y(1.70), z0 - .03)], .021, sg(5, 4), 'wood', w)); q.append(tube([(s * .16, Y(.98), z0 - .01), (s * .17, Y(1.05), z0 - .34)], .016, sg(5, 4), 'wood', w))
    q.append(box((-.18, Y(1.02), z0 - .30), (.18, Y(1.21), z0 - .03), 'crate', w)); q.append(box((-.16, Y(1.215), z0 - .28), (.17, Y(1.38), z0 - .04), 'crate', w, M=(rot(y=5), np.array([.0, 0, -.0]))))
    R = [Ring((x, Y(1.46), z0 - .16), r, r * .85, r * .85, ax=(0, 0, 1), ay=(0, 1, 0), w=w, v=v) for x, r, v in ((-.19, .05, 0), (-.13, .095, .2), (.13, .095, .8), (.19, .05, 1))]; q.append(loft(R, sg(7, 5), 'sack', (1, 1)))
    if not D.far:
        for s in (1, -1): q += strap([(s * .100, 1.448, .01, S3), (s * .104, 1.40, .1, S3), (s * .112, 1.33, .130, S3), (s * .138, 1.24, .13, S3), (s * .18, 1.16, .110, S3)], 'rope', .022, .014)
    return q
def bundle_head(patch='bojagi'):
    """cloth bundle carried on the head"""
    y = HJ[1] + .165 * HEAD; R = [Ring((0, y + dy, HC[2]), r, r * .92, r * .92, w=HW, v=v, p=2.4) for dy, r, v in ((-.005, .07, 0), (.02, .15, .2), (.10, .175, .5), (.17, .13, .8), (.20, .035, .93), (.235, .055, 1))]; return [loft(R if not D.far else R[1:5], sg(8, 5), patch, (1, 1))]
def bundle_back(patch='bojagi'):
    R = [Ring((0, Y(y), -.235), r, d, d, w={S3: 1}, v=v, p=2.5) for y, r, d, v in ((1.03, .09, .06, 0), (1.09, .17, .115, .25), (1.24, .175, .12, .6), (1.35, .10, .07, 1))]; q = [loft(R, sg(8, 5), patch, (1, 1))]
    return q + ([] if D.far else strap([(x, y, z, tw(y) if y < 1.40 else {S3: 1}) for x, y, z in ((-.085, 1.30, -.15), (-.095, 1.39, -.10), (-.105, 1.445, .01), (-.095, 1.39, .10), (-.060, 1.31, .158), (.005, 1.215, .158), (.070, 1.13, .15), (.140, 1.06, .10), (.183, 1.03, .02), (.183, 1.03, -.02), (.120, 1.07, -.12))], patch, .024, .016))
def beard():
    """an old man's long white beard"""
    R = [Ring((0, HJ[1] + y * HEAD, HC[2] + z * HEAD), rx * HEAD, rz * HEAD, rz * HEAD, w=HW, v=v) for y, z, rx, rz, v in ((-.018, .095, .046, .024, 1), (-.055, .098, .042, .026, .7), (-.110, .092, .026, .018, .3), (-.150, .086, .006, .006, 0))]; return [loft(R[::-1], sg(6, 4), 'whitehair', (1, 0))]
def scarf(patch='scarf', back=False):
    """neck cloth, quilted collar or towel"""
    return [loft([Ring((0, Y(y), .016), rx, rf, rb, w=mix_w({S3: 1}, {NK: 1}, k), v=v) for y, rx, rf, rb, k, v in ((1.405, .118, .108, .098, 0, 0), (1.435, .112, .112, .100, .2, .35), (1.475, .094, .104, .092, .5, .75), (1.492, .080, .088, .078, .6, 1))], sg(9, 6), patch, (0, 0))]
def armband(patch='armband', side='l'):
    c = [lerp(SH, EL, t) for t in (.40, .74)]; d = unit(EL - SH); ax, ay = limb_axes(d); q = loft([Ring(x, .092, .094, .094, ax=ax, ay=ay, w={'upperarm_l': 1}, v=v, sharp=True) for x, v in zip(c, (1, 0))], sg(8, 6), patch); return [q if side == 'l' else q.mirror()]
