"""무명: the hero of game 3. python hero.py [outfit 0|1|2 ...] [--fast]"""
from garb import *
from face import *
OUT = GAMES + '/g3/assets/chars/hero'; ART = GAMES + '/art/g3hero/out'
def skel():
    sk = Sk('man', S=.965, legs=1.10, trunk=1.04, neck=.93, shoulder=1.05, arms=1.05, hands=1.14, head=1.22); return sk
FACE = Face()
# ---------------------------------------------------------------- body surface under the clothes (y, half width, front, back, centre z, power)
TORSO = [(.79, .012, .012, .014, .004, 2.0), (.80, .050, .062, .066, .004, 2.0), (.84, .118, .098, .106, .004, 2.1), (.89, .150, .114, .120, .006, 2.2), (.94, .160, .122, .118, .010, 2.2), (1.00, .150, .116, .106, .012, 2.2), (1.06, .138, .110, .098, .016, 2.2), (1.10, .133, .108, .092, .020, 2.2), (1.16, .139, .114, .093, .020, 2.25), (1.22, .152, .124, .100, .020, 2.3), (1.29, .170, .132, .109, .018, 2.35), (1.35, .186, .132, .114, .012, 2.4), (1.395, .196, .122, .112, .004, 2.35), (1.430, .178, .103, .104, -.002, 2.2), (1.455, .128, .086, .088, -.002, 2.1), (1.474, .090, .071, .072, .000, 2.05), (1.490, .067, .060, .060, .002, 2.0)]
SKT = [(1.085, .141, .120, .102, .018, 2.15), (1.00, .184, .143, .134, .012, 2.2), (.90, .212, .158, .158, .006, 2.2), (.78, .228, .170, .174, .002, 2.15), (.62, .252, .188, .190, -.004, 2.15), (.46, .264, .200, .202, -.010, 2.1), (.30, .264, .204, .210, -.014, 2.0)]
TO, SK = Tube(TORSO), Tube(sorted(SKT))
CH = dict(f=(24, 72), b=(108, 156)); YK = (1.045, .83, .61, .39); KNOT = -122
def bones(sk, o):
    """spring bones. stiff = pull back to the pose, damp, g = weight, r = thickness for collisions"""
    for sd, g in (('L', 1), ('R', -1)):
        for k, a in enumerate(CH['f'] + CH['b']):
            th = np.radians(a) * g; pts = [SK.at(th, y, -.004) for y in YK]; sk.chain(f'sk{sd}_{"abcd"[k]}', 'pelvis', pts, x=np.cross([0, 1, 0], [np.sin(th), 0, np.cos(th)]), kind='skirt', stiff=[.30, .16, .10] if k < 2 else [.24, .12, .07], damp=.90, g=.9, wind=.55, r=.030, legs=True)
    th = np.radians(KNOT); w = SK.at(th, 1.075, .030); n = unit(w * [1, 0, 1]); tx = np.cross([0, 1, 0], n); d = np.array([0, -1, 0]) + n * .22
    for k, (dx, L) in enumerate(((.026, .70), (-.028, .55))): p0 = w + [0, -.012, 0] + tx * dx; pts = [p0 + unit(d + tx * dx * 5) * L * t for t in (0, .33, .66, 1.)]; sk.chain(f'sash{k+1}_', 'pelvis', pts, x=tx, kind='ribbon', stiff=[.10, .05, .03], damp=.93, g=.8, wind=1.25, r=.030, legs=True, on=[['skR_c', .10], ['skR_d', .02]])
def hair_bones(sk, H, back=.40):
    """long hair at the back (3 chains), front strands, side locks, headband tails"""
    w = lambda *p: H.world(np.array(p, float))
    for n, x, L in (('hairC', 0., 1.), ('hairL', .055, .88), ('hairR', -.050, .80)): p0 = w(x, .27, -.52 + abs(x) * .4); pts = [p0 + np.array([x * .95 * t, -back * L * t, -.075 * np.sin(t * 2.9)]) for t in (0, .33, .66, 1.)]; sk.chain(n + '_', 'head', pts, kind='hair', stiff=[.20, .11, .07], damp=.92, g=.8, wind=1.2, r=.035, body=True)
    S = lambda *K_: [w(*H.base(np.radians(d), np.asarray(y), o)) for d, y, o in K_]
    for g, s in ((1, 'L'), (-1, 'R')): sk.chain(f'lock{s}_', 'head', S((66 * g, .62, .045), (63 * g, .38, .050), (56 * g, .12, .075)), kind='hair', stiff=[.42, .20], damp=.88, g=.6, wind=.8, r=.012); sk.chain(f'fr{s}_', 'head', S((26, .79, .075), (38, .61, .080), (46, .43, .070)) if g > 0 else S((-14, .80, .080), (-31, .62, .085), (-42, .42, .075)), kind='hair', stiff=[.50, .26], damp=.86, g=.5, wind=.7, r=.010)
    for k, x in enumerate((.045, -.05)): p0 = w(x, .50, -.455); sk.chain(f'band{k+1}_', 'head', [p0, p0 + [x * .10, -.13, -.035], p0 + [x * .28, -.26, -.045], p0 + [x * .5, -.40 - .02 * k, -.040]], kind='ribbon', stiff=[.10, .05, .03], damp=.94, g=.6, wind=1.9, r=.030, body=True, on=[['hairC_', .05]])
# ---------------------------------------------------------------- parts
def hands(sk, a, dens=1.25):
    m = people.mesh('man_kr', 'near', parts=('hands',)); v = sk.bv[m['src']]; f = v[:, 0] > 0; tr = m['tri'][f[m['tri']].all(1)]; u, inv = np.unique(tr, return_inverse=True); v = v[u]; W = pad(sk.bW[m['src']][u], sk.nb); uv = m['uv'][u]; lo, hi = uv.min(0), uv.max(0); st = (uv - lo) / (hi - lo); ed = np.linalg.norm(v[inv.reshape(-1, 3)[:, 0]] - v[inv.reshape(-1, 3)[:, 1]], axis=1).sum(); eu = np.linalg.norm(uv[inv.reshape(-1, 3)[:, 0]] - uv[inv.reshape(-1, 3)[:, 1]], axis=1).sum(); k = ed / eu; L = Part('hand_l', v, inv.reshape(-1, 3), st, tuple((hi - lo) * k), W, 'hand', dens).islands(); a.add(L, L.mirror('hand_r', sk))
def trunk(sk, a, C=24):
    y = np.array([.79, .80, .84, .89, .96, 1.03, 1.10, 1.155, 1.21, 1.265, 1.32, 1.365, 1.40, 1.43, 1.452, 1.472, 1.490]); th = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; G_ = TO.at(th[None], y[:, None]); W = lambda v: sk.wt(v, 10, drop=('lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'thigh', 'calf', 'head')); a.add(P_('torso', G_, W, 'torso', True, 1.15))
def skirt(sk, a, hem=(.47, .43, .345, .385)):
    d2 = np.degrees
    def W(th_, tt, v, ch):
        w = np.zeros((len(v), sk.nb)); a0, a1 = ch; f = np.clip((np.abs(np.degrees(th_)) - a0) / (a1 - a0), 0, 1); f = f * f * (3 - 2 * f); y = v[:, 1]; k = 'ab' if ch == CH['f'] else 'cd'; yy = np.interp(-y, [-YK[0], -YK[1], -YK[2], -YK[3]], [0, 1, 2, 3]); p = 1 - ss(YK[0] + .035, YK[0] - .05, y); seg = np.stack([1 - ss(.72, 1.28, yy), ss(.72, 1.28, yy) * (1 - ss(1.72, 2.28, yy)), ss(1.72, 2.28, yy)], 1); w[:, 1] = p
        for q, ff in zip(k, (1 - f, f)):
            for j in range(3): w[:, sk.i(f'skL_{q}{j+1}')] += (1 - p) * ff * seg[:, j]
        return w
    rows = np.linspace(0, 1, 9); e_ = lambda deg: pch([0, 85, 140, 180], hem, np.clip(deg, 0, 180))
    for name, ch, C, e0, e1 in (('skf', CH['f'], 7, (3., 25.), (88., 76.)), ('skb', CH['b'], 8, (82., 93.), (184., 168.))):
        c = np.linspace(0, 1, C); T, Cc = np.meshgrid(rows, c, indexing='ij'); th = np.radians(mix(mix(e0[0], e0[1], T ** .8), mix(e1[0], e1[1], T), Cc)); hy = e_(np.degrees(th)); y = mix(1.085, hy, T ** .97); pl = np.cos(th * (7.2 if name == 'skf' else 6.6) + (.9 if name == 'skf' else 2.6)) * ss(.10, 1., T) * .016; G_ = SK.at(th, y, pl); ps = shell(name + 'L', sk, G_[::-1], lambda v, th=th[::-1].ravel(), T=T, ch=ch: W(th, T, v, ch), 'skirt', 'lining', .011, 1.0, .30); a.add(*ps)
        for p in ps: a.add(p.mirror(p.name.replace('L', 'R', 1), sk))
def arms(sk, a, wide=1.):
    k = wide; R = [(-.36, .030, .060, .050, 0.), (-.16, .044, .084, .066, 0.), (.03, .052, .086, .070, 0.), (.25, .055, .078, .064, 0.), (.50, .054, .074, .060, .05), (.75, .054, .082 * k, .058, .10), (1.0, .056, .098 * k, .058, .18), (1.25, .052, .115 * k, .056, .30), (1.50, .049, .134 * k, .054, .40), (1.75, .047, .152 * k, .052, .48), (1.93, .046, .166 * k, .050, .52)]
    G_, path, T, D, N = sleeve(sk, 'sl', R); S, E, H = arm_path(sk); inner = np.array([G_[-1] * .985 + path[-1] * .015 - T[-1] * .002, mix(G_[-1], path[-1], .10) - T[-1] * .045, mix(G_[-2], path[-2], .35) - T[-2] * .03])
    if 'slvL_1' not in sk.names: o = path[-1] + D[-1] * .040 - T[-1] * .055; sk.chain('slvL_', 'lowerarm_twist_01_l', [o, o + D[-1] * .068, o + D[-1] * .136 * k], x=T[-1], kind='sleeve', stiff=[.16, .10], damp=.86, g=1.1, wind=.6, r=.012); sk.chain('slvR_', 'lowerarm_twist_01_r', [q * [-1, 1, 1] for q in (o, o + D[-1] * .068, o + D[-1] * .136 * k)], x=T[-1] * [-1, 1, 1], kind='sleeve', stiff=[.16, .10], damp=.86, g=1.1, wind=.6, r=.012)
    def W(v):
        w = sk.along(v, ['clavicle_l', 'upperarm_twist_01_l', 'upperarm_l', 'lowerarm_l', 'lowerarm_twist_01_l'], [S - unit(E - S) * .12, S - unit(E - S) * .02, mix(S, E, .45), E, mix(E, H, .45), H], .05); t = ss(.9, 1.7, 1 + (v - E) @ unit(H - E) / np.linalg.norm(H - E)); d = (v - mix(E, H, .8)) @ D[-1]; h = ss(.030, .085, d) * t; h2 = ss(.075, .150, d) * t; w = w * (1 - h)[:, None]; w[:, sk.i('slvL_1')] += h - h2 * h; w[:, sk.i('slvL_2')] += h2 * h; return w
    A = a.add(P_('sleeve_l', G_, W, 'sleeve', True, 1.05, auto=path)); B = P_('cuff_l', inner, W, 'cuffin', True, .5); n = vnormals(B.v, B.tri); cen = path[-1]
    if (((B.v - cen) * n).sum(1)).mean() > 0: B.tri = B.tri[:, ::-1]
    a.add(B); a.add(A.mirror('sleeve_r', sk)); a.add(B.mirror('cuff_r', sk))
def legs(sk, a):
    A, B, C_ = leg_axis(sk); T = [(-.06, .058, .070, .066, .0), (.08, .070, .084, .080, 0), (.30, .080, .094, .092, 0), (.55, .080, .092, .092, .002), (.78, .080, .090, .088, .004), (.94, .078, .087, .086, .004), (1.04, .075, .081, .083, .002), (1.11, .064, .069, .072, -.002), (1.14, .050, .052, .056, -.004)]
    G_, path, X, Z = limb_rings(A, B, C_, T, 14); G_[0, :, 0] = np.maximum(G_[0, :, 0], -.01); G_[1, :, 0] = np.maximum(G_[1, :, 0], .004); W = lambda v: sk.along(v, ['pelvis', 'thigh_l', 'calf_l'], [A + [0, .2, 0], A + [0, .02, 0], B, C_], .075); L = a.add(P_('trous_l', G_, W, 'trousers', True, .8, auto=path)); a.add(L.mirror('trous_r', sk))
    T2 = [(1.07, .058, .060, .064, -.004), (1.10, .063, .064, .070, -.006), (1.18, .063, .063, .074, -.010), (1.32, .061, .060, .076, -.012), (1.50, .054, .053, .066, -.010), (1.68, .046, .046, .054, -.006), (1.82, .041, .043, .048, -.002), (1.93, .042, .046, .048, 0), (1.99, .043, .048, .048, 0)]
    G2, p2, _, _ = limb_rings(A, B, C_, T2, 12); W2 = lambda v: sk.along(v, ['calf_l', 'foot_l'], [B, C_ + [0, .01, 0], C_ - [0, .2, 0]], .03); L = a.add(P_('wrap_l', G2, W2, 'wraps', True, .8, auto=p2)); a.add(L.mirror('wrap_r', sk))
def feet(sk, a):
    """white sock and straw shoe"""
    an, ba = sk.p('foot_l'), sk.p('ball_l'); ax = unit((ba - an) * [1, 0, 1]); sd = np.array([ax[2], 0, -ax[0]]); o = an * [1, 0, 1]; k = sk.k['feet']
    R = [(-.066, .034, .016, .060), (-.050, .037, .012, .072), (-.02, .039, .010, .088), (.02, .040, .010, .090), (.06, .043, .010, .070), (.10, .047, .010, .055), (.135, .048, .010, .046), (.165, .043, .011, .042), (.188, .031, .014, .040), (.203, .014, .022, .037)]
    def ring(z, hw, y0, y1, pw=2.6, C=10): th = np.linspace(0, 2 * np.pi, C, endpoint=False); s, c = np.sin(th), np.cos(th); e = 2 / pw; x = np.sign(s) * np.abs(s) ** e * hw; y = (y0 + y1) / 2 + np.sign(c) * np.abs(c) ** e * (y1 - y0) / 2; return o + np.outer(np.full(C, z), ax) + np.outer(x, sd) + np.outer(y, [0, 1, 0])
    G_ = np.array([ring(z * k, w * k, y0 * k, y1 * k) for z, w, y0, y1 in R]); cen = G_.mean(1); G_ = np.concatenate([np.repeat(cen[:1, None], 10, 1), G_, np.repeat(cen[-1:, None], 10, 1)]); W = lambda v: sk.along(v, ['foot_l', 'ball_l'], [an * [1, 0, 1], ba * [1, 0, 1], ba * [1, 0, 1] + ax * .2], .025); L = a.add(P_('sock_l', G_, W, 'sock', True, .8, auto=np.r_[cen[:1], cen, cen[-1:]])); a.add(L.mirror('sock_r', sk))
    S = [(-.076, .022), (-.068, .037), (-.045, .043), (0, .043), (.05, .045), (.10, .052), (.14, .053), (.172, .046), (.196, .032), (.210, .014)]; lo = np.array([ring(z * k, w * k, 0, .020 * k, 3.2, 10) for z, w in S]); c2 = lo.mean(1); lo = np.concatenate([np.repeat(c2[:1, None], 10, 1), lo, np.repeat(c2[-1:, None], 10, 1)]); L = a.add(P_('sole_l', lo, W, 'straw', True, .7, auto=np.r_[c2[:1], c2, c2[-1:]])); a.add(L.mirror('sole_r', sk))
    # straw toe cap and side cords
    cap = np.array([ring(z * k, (w + .004) * k, .004 * k, (y1 + .004) * k, 2.4, 10) for z, w, _, y1 in [(.118, .048, 0, .047), (.140, .049, 0, .046), (.165, .044, 0, .043), (.190, .031, 0, .040), (.207, .013, 0, .035)]]); c3 = cap.mean(1); cap = np.concatenate([cap, np.repeat(c3[-1:, None], 10, 1)]); L = a.add(P_('toe_l', cap, W, 'straw', True, .7, auto=np.r_[c3, c3[-1:]])); a.add(L.mirror('toe_r', sk))
def strip(sk, name, pts, nrm, w, h, W, paint, dens=1., n=20, C=6, taper=None, cap=True):
    """flat band along pts (3D) lying on a surface with normals nrm: w = width, h = thickness"""
    q = catmull(pts, n); m = unit(catmull(nrm, n)); t = np.linspace(0, 1, n); f = lambda x: pch(np.linspace(0, 1, len(x)), x, t) if not np.isscalar(x) else np.full(n, x); G_, _ = sweep(q, f(w) / 2, f(h) / 2, m, C, 3.2 if C > 6 else 2.6, 0., (cap, cap)); return P_(name, G_, W, paint, True, dens, auto=np.r_[q[:1], q, q[-1:]] if cap else q)
def collar(sk, a):
    W = lambda v: sk.wt(v, 10, drop=('lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'thigh', 'calf', 'head', 'upperarm'))
    def pt(deg, y, off): th = np.radians(deg); e = 1e-3; p = TO.at(th, y, off); n = unit(np.cross(TO.at(th + e, y, off) - TO.at(th - e, y, off), TO.at(th, y + e, off) - TO.at(th, y - e, off))); return p, -n if n @ (p - np.array([0, y, 0])) < 0 else n
    def run(K_, off): q = [pt(d, y, off) for d, y in K_]; return np.array([x[0] for x in q]), np.array([x[1] for x in q])
    # inner white collar, then the robe collar; the left side lies over the right one (as on every hanbok)
    for nm, g, off, ye in (('R', -1, .006, 1.13), ('L', 1, .012, 1.115)):
        K_ = [(180 * g, 1.494), (150 * g, 1.494), (118 * g, 1.490), (88 * g, 1.480), (62 * g, 1.455), (42 * g, 1.415), (24 * g, 1.36), (4 * g, 1.295), (-18 * g, 1.225), (-40 * g, ye)]; p, n = run(K_, off + .003); a.add(strip(sk, 'white' + nm, p + [0, .010, 0] * np.array([[1]] * 6 + [[.9]] * 4), n, .030, .010, W, 'white', 1.1, 18, 4)); K2 = [(d, y - (.018 if k < 4 else .014)) for k, (d, y) in enumerate(K_)]; p, n = run(K2, off + .002); p2 = p + np.array([[-g * (0 if k < 4 else .012), -.006, 0] for k in range(len(p))]); a.add(strip(sk, 'git' + nm, p2, n, .046, .014, W, 'collar', 1.1, 18, 4))
def sash(sk, a):
    th = np.linspace(0, 2 * np.pi, 24, endpoint=False) + np.pi; T = Tube([(1.030, .147, .126, .110, .016), (1.05, .152, .131, .114, .016), (1.075, .154, .133, .115, .017), (1.105, .150, .130, .111, .018), (1.128, .144, .124, .104, .019)]); y = np.array([1.026, 1.034, 1.06, 1.085, 1.11, 1.124, 1.130]); G_ = T.at(th[None], y[:, None]); G_[0] = T.at(th, 1.034, -.014); G_[-1] = T.at(th, 1.124, -.014); G_[2:5] += (unit(G_[2:5] * [1, 0, 1]) * .002); W = lambda v: sk.wt(v, 12, keep=('pelvis', 'spine')); a.add(P_('sash', G_, W, 'sash', True, 1.0))
    t0 = np.radians(KNOT); c = SK.at(t0, 1.076, .036); ph = np.linspace(0, 2 * np.pi, 10, endpoint=False); n = unit(c * [1, 0, 1]); X = np.cross([0, 1, 0], n); K_ = []
    for u, r in zip(np.linspace(-1, 1, 7), (.0, .62, .92, 1., .92, .62, .0)): K_.append(c + np.outer(np.cos(ph) * r * .030, [0, 1, 0]) + np.outer(np.sin(ph) * r * .030, X) + n * u * .024)
    a.add(P_('knot', np.array(K_), sk.wt(np.zeros((1, 3)), 1)[:1] * 0 if False else (lambda v: sk.one(v, 'pelvis')), 'sashknot', True, .8, auto=c))
    for s in (1, -1):      # two loops of the bow
        q = np.array([c + X * s * .012, c + X * s * .050 + np.array([0, .020, 0]) + n * .012, c + X * s * .082 + np.array([0, -.004, 0]) + n * .010, c + X * s * .060 + np.array([0, -.030, 0]) + n * .004, c + X * s * .014 + np.array([0, -.012, 0])]); L = lock(sk, f'loop{s}', q, [.010, .020, .022, .018, .010], [.006, .009, .010, .008, .005], n, 'pelvis', 6, 9, 'sashknot', .8); a.add(L)
    for k in (1, 2):
        b = sk.extra[f'sash{k}_']['bones']; P0 = np.array([sk.P[i] for i in b] + [sk.P[b[-1]] + qrot(sk.Q[b[-1]], np.array(sk.extra[f'sash{k}_']['tip']))]); W = lambda v, b=b, P0=P0: sk.along(v, [sk.names[i] for i in b], P0, .05); L = lock(sk, f'tail{k}', np.r_[P0, [P0[-1] + (P0[-1] - P0[-2]) * .06]], [.018, .034, .042, .047, .051, .048], [.007, .007, .006, .006, .005, .004], n, W, 6, 11, 'sashtail', 1.0, p=3.); a.add(L)
def head(sk, a, H):
    a.add(*H.parts(2.4)); a.add(H.neck(.052)); a.add(H.cap(.034))
    # headband
    y = np.array([-.046, -.043, 0., .043, .046]); deg = np.degrees(TH); d = np.minimum(deg, 360 - deg); yc = pch([0, 60, 110, 180], [.722, .695, .612, .520], d); G_ = []
    for k, dy in enumerate(y): G_.append(H.base(TH, yc + dy, .012 if k in (0, 4) else .038 + .022 * ss(60, 100, d)))
    a.add(P_('band', H.world(np.array(G_)), sk.one(np.zeros((5 * 31, 3)), 'head'), 'band', True, 1.2))
    w = lambda *p: H.world(np.array(p, float)); kp = w(0, .515, -.492); ph = np.linspace(0, 2 * np.pi, 8, endpoint=False); K_ = [kp + np.c_[np.cos(ph) * r * .017, np.sin(ph) * r * .015, np.full(8, z)] for z, r in ((.012, 0), (.008, .8), (0, 1), (-.010, .8), (-.014, 0))]; a.add(P_('bandknot', np.array(K_), lambda v: sk.one(v, 'head'), 'band2', True, .8, auto=kp))
    for k in (1, 2): b = sk.extra[f'band{k}_']['bones']; P0 = np.array([sk.P[i] for i in b] + [sk.P[b[-1]] + qrot(sk.Q[b[-1]], np.array(sk.extra[f'band{k}_']['tip']))]); a.add(lock(sk, f'btail{k}', P0, [.008, .015, .017, .018, .017], [.004, .004, .004, .003, .002], [0, 0, -1], lambda v, b=b, P0=P0: sk.along(v, [sk.names[i] for i in b], P0, .04), 6, 10, 'band2', 1.0, p=3.))
    # topknot: bound stem and a folded knot
    c0 = np.array([0, .955, -.11]); ax = unit(np.array([0, 1., -.22])); R = [(.0, .135), (.035, .100), (.060, .070), (.085, .066), (.100, .092), (.132, .124), (.180, .130), (.225, .108), (.258, .064), (.272, .0)]; ph = np.linspace(0, 2 * np.pi, 12, endpoint=False); X = np.array([1., 0, 0]); Z = np.cross(X, ax); a.add(P_('topknot', H.world(np.array([c0 + ax * h + np.outer(np.sin(ph) * r * 1.0, X) + np.outer(np.cos(ph) * r * 1.06, Z) for h, r in R])), lambda v: sk.one(v, 'head'), 'hairknot', True, 1.1, auto=H.world(np.array([c0 + ax * h for h, r in R])))); a.add(P_('knottie', H.world(np.array([c0 + ax * h + np.outer(np.sin(ph) * r, X) + np.outer(np.cos(ph) * r * 1.04, Z) for h, r in ((.052, .060), (.054, .074), (.072, .078), (.090, .074), (.092, .056))])), lambda v: sk.one(v, 'head'), 'band2', True, .7, auto=H.world(np.array([c0 + ax * h for h in (.052, .054, .072, .090, .092)]))))
    pin = np.array([w(-.20, 1.045, -.135), w(0, 1.030, -.125), w(.22, 1.012, -.118)]); a.add(lock(sk, 'pin', pin, [.0035, .0045, .0055], [.0035, .0045, .0055], [0, 1, 0], 'head', 6, 5, 'pin', .6))
    # locks
    def chainW(name, *n2):
        b = sk.extra[name]['bones']; P0 = np.array([sk.P[i] for i in b] + [sk.P[b[-1]] + qrot(sk.Q[b[-1]], np.array(sk.extra[name]['tip']))])
        def W(v): q = sk.along(v, ['head'] + [sk.names[i] for i in b], np.r_[[P0[0] + unit(P0[0] - P0[1]) * .06], P0], .035); return q
        return P0, W
    # the long hair is gathered at the nape and falls in one tail of three locks
    ph = np.linspace(0, 2 * np.pi, 12, endpoint=False); c0, c1 = np.array([0, .47, -.30]), np.array([0, .245, -.535]); ax = unit(c1 - c0); X = np.array([1., 0, 0]); Z = np.cross(X, ax); L_ = np.linalg.norm(c1 - c0); K_ = [(-.03, .255, .20), (.25, .238, .165), (.55, .172, .118), (.80, .100, .078), (.95, .064, .056), (1.0, .056, .050)]; tk = np.linspace(0, 1, len(K_)); G_ = np.array([c0 + ax * L_ * h + np.outer(np.sin(ph) * rx, X) + np.outer(np.cos(ph) * rz, Z) + [0, -.03 * np.sin(h * 3.0), 0] for h, rx, rz in K_]); a.add(P_('gather', H.world(G_), lambda v: sk.one(v, 'head'), 'gather', True, 1.2, auto=H.world(np.array([c0 + ax * L_ * h for h, _, _ in K_]))))
    R = [(.97, .050, .046), (.975, .070, .064), (1.05, .074, .068), (1.12, .068, .062), (1.125, .05, .046)]; a.add(P_('hairtie', H.world(np.array([c0 + ax * L_ * h + np.outer(np.sin(ph[::2]) * rx, X) + np.outer(np.cos(ph[::2]) * rz, Z) for h, rx, rz in R])), lambda v: sk.one(v, 'head'), 'tie', True, .7, auto=H.world(np.array([c0 + ax * L_ * h for h, _, _ in R]))))
    for k, (nm, g) in enumerate((('hairC_', 0), ('hairL_', 1), ('hairR_', -1))):
        P0, W = chainW(nm); d = P0[-1] - P0[-2]; a.add(lock(sk, f'back{k}', np.r_[P0, [P0[-1] + d * .55 + np.array([.010 * g, 0, .012])]], [[.013, .040, .050, .040, .024, .001], [.011, .030, .036, .028, .015, .001], [.011, .028, .034, .025, .013, .001]][k], [[.012, .028, .032, .024, .012, .001], [.010, .022, .024, .017, .009, .001], [.010, .021, .022, .016, .008, .001]][k], [0, 0, -1], W, 6, 11, 'lock', 1.2, p=1.7))
    for k, (x, y, dx, L) in enumerate(((.13, .20, .10, .30), (-.14, .22, -.12, .24), (.05, .16, .03, .22))): r0 = np.array([x, y, -.38]); a.add(lock(sk, f'nape{k}', [w(*(r0 + [0, .10, .03])), w(*r0), w(*(r0 + [dx * .4, -L * .55, -.02])), w(*(r0 + [dx, -L, .03]))], [.010, .013, .009, .001], [.006, .008, .006, .001], [0, 0, -1], 'head', 5, 6, 'lock', .8, p=1.7))
    # loose strands over the headband: long ones on spring bones, short ones on the head
    for nm, ch, K_, w_, h_ in (
        ('fr1', 'frR_', [(-3, .925, .022), (-8, .85, .075), (-20, .73, .092), (-32, .60, .088), (-41, .47, .078), (-44, .345, .070)], [.016, .034, .036, .030, .019, .001], [.012, .017, .016, .013, .008, .001]),
        ('fr2', 'frR_', [(-8, .925, .020), (-20, .85, .062), (-36, .72, .072), (-47, .59, .068), (-53, .47, .060)], [.014, .028, .028, .019, .001], [.010, .014, .013, .009, .001]),
        ('fr3', 'frL_', [(4, .925, .022), (13, .85, .070), (26, .73, .084), (38, .60, .080), (46, .47, .070), (47, .385, .066)], [.015, .030, .031, .025, .015, .001], [.012, .016, .015, .012, .007, .001]),
        ('fr4', 'frL_', [(12, .925, .020), (27, .84, .058), (42, .72, .066), (53, .60, .062), (58, .50, .055)], [.013, .025, .025, .017, .001], [.010, .013, .012, .008, .001])):
        P0, W = chainW(ch); a.add(skull_lock(H, sk, nm, K_, w_, h_, W, 10, paint='lock'))
    a.add(skull_lock(H, sk, 'fr5', [(0, .93, .022), (-2, .86, .068), (-7, .75, .084), (-8, .665, .080), (-5, .60, .072)], [.011, .021, .019, .012, .001], [.009, .012, .010, .007, .001], 'head', 8)); a.add(skull_lock(H, sk, 'fr6', [(3, .92, .020), (7, .84, .058), (12, .74, .066), (14, .675, .060)], [.009, .016, .013, .001], [.007, .009, .007, .001], 'head', 7))
    for g, s in ((1, 'L'), (-1, 'R')):
        P0, W = chainW(f'lock{s}_'); a.add(skull_lock(H, sk, f'side{s}', [(70 * g, .80, .028), (67 * g, .66, .050), (64.5 * g, .50, .052), (63 * g, .36, .052), (58 * g, .20, .064), (50 * g, .06, .088)], [.016, .031, .030, .025, .016, .001], [.010, .014, .013, .011, .007, .001], W, 10)); a.add(skull_lock(H, sk, f'sideb{s}', [(82 * g, .74, .024), (77 * g, .60, .040), (74 * g, .46, .046), (73 * g, .30, .055)], [.013, .022, .018, .001], [.008, .011, .009, .001], W, 8))
    for k, (dx, dz, L) in enumerate(((.10, -.06, .16), (-.12, -.02, .14), (.02, -.15, .17))): r0 = np.array([0, 1.185, -.155]); a.add(lock(sk, f'tuft{k}', [w(*(r0 + [dx * .3, 0, dz * .3])), w(*(r0 + [dx * .9, .045, dz * .9])), w(*(r0 + [dx * 1.5, .02, dz * 1.6 - .03]))], [.010, .009, .001], [.006, .005, .001], [0, 1, .2], 'head', 5, 5, 'lock', .8))
def scabbard(sk, a):
    d = unit(np.array([.37, -.31, .72])); c = np.array([.212, .995, -.115]); q = [c - d * .33, c + d * .52]
    if 'scab1' not in sk.names: sk.add('scab1', 'pelvis', c + [0, .10, -.06], d, x=(1, 0, 0)); sk.extra['scab'] = dict(bones=[sk.i('scab1')], tip=[0, .4, 0], kind='scabbard', stiff=[.30], damp=.88, g=.35, wind=0, r=.02, frame='pelvis', out=[1, 0], on=[['skL_b', .16], ['skL_c', .10]])
    t = np.linspace(0, 1, 9); path = mix(q[0], q[1], t[:, None]) + np.outer(np.sin(t * np.pi) * -.012, [0, 1, 0]); up = np.cross(d, [1, 0, 0]); G_, _ = sweep(path, .0125, np.r_[.026, np.full(7, .025), .022], up, 8, 2.6, 0., (True, True)); a.add(P_('scab', G_, lambda v: sk.one(v, 'scab1'), 'scab', True, .8, auto=np.r_[path[:1], path, path[-1:]]))
    for k, u in enumerate((.20, .52)): p = mix(q[0], q[1], u); W = lambda v: sk.one(v, 'scab1'); e = SK.at(np.radians(146 if k == 0 else 88), 1.085, .012); a.add(lock(sk, f'cord{k}', [p + up * .024, mix(p, e, .55) + [.02, -.01, 0], e], .0045, .0045, [1, 0, 0], lambda v, e=e, p=p: (lambda s_: (lambda w: w)(np.stack([1 - s_, s_], 1) @ np.stack([sk.one(np.zeros((1, 3)), 'scab1')[0], sk.one(np.zeros((1, 3)), 'pelvis')[0]])))(np.clip((v - p) @ (e - p) / ((e - p) @ (e - p)), 0, 1)), 5, 6, 'cord', .5))
def full_skel(o=0):
    """every bone all outfits and swords need, always in the same order"""
    from sword import tas_bones
    sk = skel(); H = Head(sk); bones(sk, o); hair_bones(sk, H); a = Asm(sk, 'x'); arms(sk, a); scabbard(sk, a); tas_bones(sk); return sk, H
