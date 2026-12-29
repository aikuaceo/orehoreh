"""Garments of the crowd soldiers: shape (Piece) and picture (Pt) of each patch, by family."""
from gear import *
from paint import *
INK = '#241a22'
# ---------------------------------------------------------------- shapes
TUNIC = [(.775, .244, .204, .200, dict(w=skirt_w(.62))), (.885, .214, .176, .172, dict(w=skirt_w(.22))), (.985, .184, .150, .130, {}), (1.055, .198, .162, .132, {}), (1.20, .236, .184, .150, {}), (1.325, .236, .164, .142, {}), (1.405, .168, .122, .114, {}), (1.447, .088, .088, .080, {})]
QUILT = [(.735, .262, .226, .204, dict(w=skirt_w(.65))), (.86, .238, .202, .184, dict(w=skirt_w(.25))), (.985, .206, .172, .154, {}), (1.06, .220, .186, .158, {}), (1.20, .254, .204, .172, {}), (1.325, .252, .184, .164, {}), (1.408, .170, .134, .126, {}), (1.450, .096, .098, .090, {})]
COAT = [(.46, .250, .220, .200, dict(w=skirt_w(.92))), (.64, .236, .204, .186, dict(w=skirt_w(.75))), (.84, .210, .176, .160, dict(w=skirt_w(.3))), (.985, .188, .154, .136, {}), (1.055, .198, .162, .134, {}), (1.20, .228, .180, .150, {}), (1.325, .226, .162, .142, {}), (1.405, .162, .122, .114, {}), (1.447, .090, .090, .082, {})]
JEOGORI = [(.845, .226, .190, .182, dict(w=skirt_w(.34))), (.96, .206, .172, .150, {}), (1.06, .204, .168, .140, {}), (1.20, .216, .172, .144, {}), (1.325, .212, .152, .134, {}), (1.405, .152, .114, .108, {}), (1.447, .084, .084, .078, {})]
CHIMA = [(.250, .292, .268, .276, dict(w=skirt_w(.9))), (.50, .264, .238, .238, dict(w=skirt_w(.8))), (.78, .222, .192, .184, dict(w=skirt_w(.4))), (1.00, .180, .150, .134, {}), (1.12, .178, .148, .126, {})]
SLIM = (.060, .076, .074, .066, .062, .059, .054, .052); PUFF = (.078, .102, .106, .098, .093, .088, .080, .074); REG = (.068, .092, .092, .082, .078, .076, .068, .063)
BREECH = ((.094, .104), (.126, .126), (.120, .114), (.086, .092), (.084, .090), (.068, .074)); BAGGY = ((.096, .106), (.122, .128), (.114, .120), (.102, .108), (.100, .106), (.066, .072)); STRAIGHT = ((.094, .104), (.104, .114), (.094, .100), (.080, .086), (.078, .084), (.074, .082))
def far_prof(p): return [p[0], p[len(p) // 2 - 1], p[-4], p[-2], p[-1]] if D.far else p
def trunk_(patch, prof, region=1): D.prof = prof; return trunk(patch, far_prof(prof), seg=sg(10, 6), region=region, cap=not D.far or True)
def collar(patch='collar', r=(.098, .108, .096), y0=1.412, y1=1.478, open_=0.):
    """standing collar"""
    q = [Ring((0, Y(y0), .014), r[0] + .014, r[1] + .012, r[2] + .010, w={S3: 1}, v=0), Ring((0, Y(y1), .020), r[0] - .006, r[1] - .006, r[2] - .010, w={S3: .5, NK: .5}, v=.9), Ring((0, Y(y1 - .012), .020), r[0] - .020, r[1] - .020, r[2] - .022, w={S3: .5, NK: .5}, v=1.)]
    return [] if D.far else [loft(q, 9, patch, (0, 0), 1)]
def sleeves(patch, r=REG, region=1, end=.93, cap=2): return sleeve(patch, r if not D.far else tuple(r), end, sg(7, 4), region, cap) if not D.far else far_sleeve(patch, r, end, region)
def far_sleeve(patch, r, end, region):
    d1, d2 = unit(EL - SH), unit(WR - EL); q = [(np.array([.100, SH[1] + .002, .006]), np.array([1, -.35, 0.]), {S3: 1}, 0, 0), (lerp(SH, EL, .10) - (0, .012, 0), unit(np.array([1, -1.05, 0.])), {'clavicle_l': .3, 'upperarm_l': .7}, 1, .22), (EL, unit(d1 + d2), {'upperarm_l': .5, 'lowerarm_l': .5}, 4, .55), (lerp(EL, WR, end), d2, {'lowerarm_twist_01_l': 1}, 7, 1)]; R = []
    for c, d, w, i, v in q: ax, ay = limb_axes(d); R.append(Ring(c, r[i] * 1.02, r[i] * 1.04, r[i] * 1.04, ax=ax, ay=ay, p=2.6, w=w, v=v))
    a = loft(R, 4, patch, (0, 1), region); return [a, a.mirror()]
def legs(patch, r=BREECH, region=1, ys=None, low=.275):
    ys = ys or (.815, .70, .56, .435, .345, low)
    if D.far: ys, r = [ys[i] for i in (0, 2, 3, 5)], [r[i] for i in (0, 2, 3, 5)]
    if D.far:
        R = []
        for i, (y, (a, b), w) in enumerate(zip(ys, r, ({P: .6, 'thigh_l': .4}, {'thigh_l': 1}, {'thigh_l': .5, 'calf_l': .5}, {'calf_l': 1}))): c = lerp(HIP, KN, (HIP[1] - y) / (HIP[1] - KN[1])) if y > KN[1] else lerp(KN, AN, (KN[1] - y) / (KN[1] - AN[1])); R.append(Ring(c, a, b, b, p=2.6, w=w))
        q = loft(R[::-1], 4, patch, (0, 0), region); return [q, q.mirror()]
    return leg(patch, r, ys, 7, region)
def boots(patch='boot', top=.33, r=((.075, .083), (.069, .077), (.058, .066)), region=0):
    if D.far:
        c0 = lerp(KN, AN, (KN[1] - top) / (KN[1] - AN[1])); q = [loft([Ring(AN + (0, .02, 0), .052, .060, .060, w={'foot_l': 1}, v=.45, p=3), Ring(c0, r[0][0] * 1.08, r[0][1] * 1.08, r[0][1] * 1.08, w={'calf_l': 1}, v=1, p=3)], 4, patch, (0, 0), region)]; x0 = AN[0] + .004; k = FOOT
        q.append(loft([Ring((x0, .062, AN[2] - .064 * k), .044 * k, .062, .062, ay=(0, 1, 0), w={'foot_l': 1}, v=0, p=3), Ring((x0, .066, AN[2] + .02 * k), .052 * k, .070, .066, ay=(0, 1, 0), w={'foot_l': 1}, v=.15, p=3), Ring((x0 + .005, .036, AN[2] + .165 * k), .048 * k, .036, .036, ay=(0, 1, 0), w={'ball_l': 1}, v=.42, p=3)], 4, patch, (1, 1), region)); return q + [x.mirror() for x in q]
    return boot(patch, top, r, seg=7, region=region)
def fists(region=3):
    if not D.far: return hands('skin', region)
    o = []
    for s in 'lr':
        c, h = J[f'hand_{s}'], q2m(S.Q[IDX[f'hand_{s}']]); d = h[:, 1]; q = box((-.040, -.052, -.046), (.040, .052, .046), 'skin', {f'hand_{s}': 1}, region=region, M=(np.stack([h[:, 0], h[:, 1], h[:, 2]], 1), c + d * .055)); o.append(q)
    return o
def open_hands(region=3, k=HAND * .92):
    """relaxed hands of people who carry nothing: flat palm, fingers a little bent, thumb apart. hand bone: Y along the fingers, -X the thumb, Z the palm"""
    if D.far: return fists(region)
    c, h = J['hand_l'], q2m(S.Q[IDX['hand_l']]); X, Y_, Z = h[:, 0], h[:, 1], h[:, 2]; W = {'hand_l': 1}; at = lambda x, y, z: c + (X * x + Y_ * y + Z * z) * k
    palm = loft([Ring(at(x, y, z), rx * k, rb * k, rf * k, ax=X, ay=-Z, p=2.5, w=W, v=v) for x, y, z, rx, rf, rb, v in ((0, .160, .040, .022, .010, .009, 0), (0, .124, .018, .037, .013, .012, .22), (0, .078, .005, .042, .016, .015, .52), (.001, .032, .001, .035, .018, .017, .78), (0, -.014, 0, .026, .021, .021, 1))], 7, 'skin', (1, 0), region, front=2.4)
    thumb = loft([Ring(at(x, y, z), r * k, r * k, r * k, ax=X, ay=-Z, w=W, v=v) for x, y, z, r, v in ((-.055, .098, .030, .007, .55), (-.055, .062, .020, .0125, .7), (-.030, .018, .006, .014, .95))], 4, 'skin', (1, 0), region); q = [palm, thumb]; return q + [p.mirror() for p in q]
def headp(patch='head', region=4, who='man_kr', top=False):
    if not D.far: return head(patch, who, top, region)
    H = head_rings(who); pick = (0, 2, 4, 7); q = []; vs = np.interp(HYS, [-.12, -.07, .128, .16], [0, .10, .94, 1.]); t6 = np.array([0, .17, .33, .435, .565, .67, .83, 1.])
    for i in pick:
        yo = HYS[i]; r = np.interp(t6, HTS, H[i]) * (HEAD if i else 1.05) * (1.04 if i else 1); q.append(Ring((0, HJ[1] + yo * HEAD, .012), 1, 1, 1, p=2, w={NK: 1} if i == 0 else HW, v=vs[i], d=(lambda t, r=r: np.outer(np.cos(-np.pi / 2 + t * 2 * np.pi) * (r - 1), (1, 0, 0)) + np.outer(np.sin(-np.pi / 2 + t * 2 * np.pi) * (r - 1), (0, 0, 1)))))
    a = loft(q, 0, patch, (0, 1), region, ts=t6, front=1.75); c = np.array([0, HJ[1] + .03 * HEAD, .015]); e = unit((a.v - c) * np.array([1.1, .55, .9])); k = (a.v[:, 1] > HJ[1] - .06 * HEAD)[:, None]; a.n = np.where(k, unit(a.n * .4 + e * .7), a.n); return [a]
# ---------------------------------------------------------------- pictures
def geo_of(ps, w, h): P, N = grid_sample(ps[0].grid if isinstance(ps, list) else ps.grid, int(h * SS), int(w * SS)); P = P.copy(); P[..., 1] -= DY; return P, N
def pocket(p, x, y, w, h, c, flap=.35, line=INK, a=.75):
    """x, y = middle of the upper edge"""
    p.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - .004, y - h), (x - w / 2 + .004, y - h)], li(c, .06), .9, line=(.0050, line, a)); f = h * flap
    if flap: p.line([(x - w / 2, y - f - .006), (x, y - f - .014), (x + w / 2, y - f - .006)], .016, VIO, .8, None, mul=True); p.poly([(x - w / 2 - .003, y + .002), (x + w / 2 + .003, y + .002), (x + w / 2 + .002, y - f), (x, y - f - .010), (x - w / 2 - .002, y - f)], li(c, .10), 1., line=(.0054, line, a)); p.ell(x, y - f + .004, .0065, col=sh(c, 1.5), a=.95)
def body_shade(p, belt=.995, hem=.80, k=1.):
    """what every upper garment gets: sides, armpits, under the belt, towards the hem"""
    p.plane('A'); y = p.P[..., 1]; p.shade(ss(.30, .95, np.abs(p.N[..., 0])) * ss(1.36, 1.24, y), .55 * k); p.shade(ss(.90, .78, y), .35 * k)
    if belt: p.shade(np.exp(-((y - belt + .040) / .020) ** 2), .85 * k); p.shade(np.exp(-((y - belt - .036) / .016) ** 2), .35 * k)
    p.put(ss(1.36, 1.44, y) * ss(-.2, .6, p.N[..., 1]), li(p.base, .30), .35)
def tunic_folds(p, k=1., seed=1, belt=True):
    r = np.random.default_rng(seed)
    for side in ('F', 'B'):
        p.plane(side)
        for s in (1, -1):
            p.fold([(s * .205, 1.33), (s * .150, 1.285), (s * .085, 1.265)], .030, k, side=s); p.fold([(s * .212, 1.26), (s * .160, 1.20), (s * .110, 1.185)], .026, .85 * k, side=s); p.fold([(s * .196, 1.17), (s * .130, 1.11), (s * .075, 1.05)], .030, k, side=s)
            if belt: p.fold([(s * .135, 1.075), (s * .118, 1.035), (s * .112, 1.005)], .022, k, side=s); p.fold([(s * .055, 1.07), (s * .048, 1.035), (s * .050, 1.005)], .018, .8 * k, side=-s)
            p.fold([(s * .150, .955), (s * .160, .88), (s * .172, .80)], .030, k, side=s); p.fold([(s * .070, .955), (s * .078, .89), (s * .074, .80)], .026, .9 * k, side=-s)
def edge(p, y, w=.007, a=.8, col=INK): p.plane('A'); d = np.abs(p.P[..., 1] - y); p.put(ss(w, w * .4, d), col, a)
def sleeve_pic(c, w=112, h=192, cuff=True, k=1., quilt=False, W=.46, H=.66):
    p = Pt(w, h, W, H, c); p.noise(.03); p.shade(ss(.16, .02, p.U) + ss(.84, .98, p.U), .55); p.shade(ss(.0, .05, p.Y) * ss(.13, .06, p.Y), .30)
    if quilt: quilt_lines(p, k=k)
    for x, y, d, s, kk in ((-.10, .16, .10, 1, .8), (.06, .20, -.10, -1, .8), (-.12, .335, .13, 1, 1.1), (.02, .355, .11, 1, 1.), (.13, .34, -.11, -1, 1.1), (-.07, .40, .12, -1, .9), (.09, .42, -.10, 1, .9), (-.12, .52, .12, 1, .7), (.10, .545, -.10, -1, .7)): p.fold([(x - d * .5, y - .035), (x, y), (x + d * .5, y + .004)], .026 if not quilt else .034, kk * k, side=s)
    if cuff: p.put(ss(H - .070, H - .066, p.Y), li(c, .08), .6); p.line([(-.3, H - .070), (.3, H - .070)], .0060, INK, .85, None); p.line([(-.3, H - .080), (.3, H - .080)], .018, VIO, .7, None, mul=True); p.ell(.10, H - .036, .008, col=sh(c, 1.6))
    p.shade(ss(H - .012, H, p.Y), .8); return p
def leg_pic(c, w=112, h=168, k=1., quilt=False, W=.62, H=.56, seam=True, knee=.17):
    p = Pt(w, h, W, H, c); p.noise(.03); p.shade(ss(.20, .02, p.U) + ss(.80, .98, p.U), .45); p.shade(ss(.40, .56, p.Y), .30); p.shade(ss(.08, .0, p.Y), .55)
    if quilt: quilt_lines(p, k=k)
    for x, y, d, s, kk in ((-.12, .47, .16, 1, 1.), (.10, .44, -.17, -1, 1.), (-.08, .36, .14, 1, .8), (.10, .32, -.13, -1, .7), (-.11, knee + .045, .14, 1, 1.), (.09, knee + .035, -.13, -1, 1.), (-.05, knee - .035, .14, -1, 1.), (.09, knee - .045, -.12, 1, 1.), (-.13, .075, .12, 1, .9), (.05, .060, .12, 1, .9), (.17, .070, -.10, -1, .8)): p.fold([(x - d * .5, y - .038), (x, y), (x + d * .5, y + .006)], .030 if not quilt else .038, kk * k, side=s)
    if seam:
        for q in (-.155, .155): p.line([(q, .02), (q, H)], .0040, INK, .40, None)
    p.line([(-.4, .004), (.4, .004)], .010, INK, .6, None); return p
def quilt_lines(p, step=.052, k=1.):
    x = (p.X / step) % 1; d = np.minimum(x, 1 - x); wob = 1.; p.put(ss(.13, .03, d), VIO * .74, .85 * k, True); p.put(ss(.25, .42, x) * ss(.62, .48, x), (1.13, 1.11, 1.05), .8 * k, True)
    y = ((p.Y + .013 * np.sin(p.X * 90 + 1)) / .034 + np.floor(p.X / step) * .5) % 1; p.put(ss(.24, .06, np.minimum(y, 1 - y)) * ss(.10, .22, d), VIO, .33 * k, True)
def boot_pic(c='#2c211d', kind='jack', sole='#17120f', wrap='#77694a', w=96, h=112, hi=.35):
    """jack = high leather boots, puttee = cloth wrapped legs and leather shoes, gaiter = canvas leggings, cloth = straw or cloth shoes, combat = buckle boots"""
    p = Pt(w, h, .44, .55, c); y = p.V; u = np.abs(p.U - .5) * 2; top = {'jack': c, 'puttee': wrap, 'gaiter': wrap, 'cloth': wrap, 'combat': c}[kind]
    p.put(ss(.43, .445, y), top, 1.); p.shade(ss(.62, .95, u), .55)
    if kind == 'puttee':
        for i in range(8): q = .46 + i * .068; d = y - (q + .045 * (p.U - .5)); p.put(ss(.030, .0, d) * (d > 0), VIO * .92, .8, True); p.put(ss(.007, .002, np.abs(d)), INK, .72)
    elif kind == 'gaiter':
        p.line([(.105, .24), (.105, .55)], .006, INK, .7, None)
        for i in range(6): p.ell(.118, .268 + i * .048, .0070, col='#2a2420'); p.line([(.105, .268 + i * .048), (.135, .268 + i * .048)], .0035, INK, .6, None)
        p.put(ss(.46, .44, y) * ss(.42, .44, y), INK, .7)
    else:
        for q in (.52, .60): p.fold([(-.13, .55 * q), (0, .55 * (q + .015)), (.12, .55 * (q - .01))], .020, .8)
        p.put(ss(.35, .0, u) * ss(.45, .6, y), li(top, .22), hi); p.put(ss(.975, .985, y), INK, .7)
    if kind == 'combat': p.put(ss(.80, .81, y) * ss(.97, .96, y), li(c, .10), 1.); [p.line([(-.2, .55 * q), (.2, .55 * q)], .0045, INK, .8, None) for q in (.80, .885, .97)]
    p.put(ss(.24, .02, u) * ss(.44, .36, y) * ss(.10, .2, y), li(c, .28), hi * 1.3); p.put(ss(.76, .80, u) * (y < .435), sole, 1.); p.put(ss(.43, .438, y) * ss(.452, .444, y), INK, .8)
    if kind in ('puttee', 'gaiter', 'combat'): [p.line([(-.045, .55 * q), (.045, .55 * q)], .0050, INK, .8) for q in (.17, .205, .24, .275)]
    return p
def helmet_pic(c, star=True, strap=True, net=False, w=128, h=72, dent=True):
    p = Pt(w, h, .80, .26, c); v = p.V; p.noise(.05, 12); p.shade(ss(.34, .10, v), .55); p.put(ss(.45, .80, v) * ss(1., .86, v) * np.exp(-((p.U - .60) / .10) ** 2), li(c, .55), .55); p.put(ss(.08, .06, v), INK, .85); p.put(np.exp(-((v - .15) / .035) ** 2), li(c, .20), .55)
    if net:
        a = (p.X + p.Y) / .034 % 1; b = (p.X - p.Y) / .034 % 1; k = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)); p.put(ss(.16, .06, k) * (v > .1), sh(c, 1.8), .75)
    if star: star5(p, 0, .108, .040, '#cf2a1c')
    return p
def star5(p, x, y, r, col, line=True):
    a = np.pi / 2 + np.arange(10) * np.pi / 5; q = [(x + (r if i % 2 == 0 else r * .42) * np.cos(t), y + (r if i % 2 == 0 else r * .42) * np.sin(t)) for i, t in enumerate(a)]; p.poly(q, col, 1., line=(.004, INK, .8) if line else None); return p
def cap_pic(c, band=None, star=True, w=112, h=64, seams=True):
    p = Pt(w, h, .74, .20, c); v = p.V; p.noise(.04); p.shade(ss(.34, .20, v), .4)
    if band: p.put(ss(.03, .05, v) * ss(.335, .315, v), band, 1.); p.put(ss(.335, .32, v) * ss(.30, .315, v), INK, .8)
    else: p.line([(-.4, .066), (.4, .066)], .005, INK, .7, None)
    if seams:
        for x in (-.24, -.12, .12, .24): p.line([(x, .066), (x * .8, .125), (x * .5, .19)], .0040, INK, .45, None); p.fold([(x + .03, .075), (x + .045, .105)], .018, .7)
    p.put(ss(.55, .75, v) * np.exp(-((p.U - .58) / .13) ** 2), li(c, .3), .5)
    if star: star5(p, 0, .050 if band is None else .036, .026, '#cf2a1c')
    return p
def fur_pic(c, fur, star=True, w=128, h=72):
    """cloth crown (v > .5) and fur band / flaps (v < .5)"""
    p = Pt(w, h, .84, .24, fur); r = np.random.default_rng(3); v = p.V
    for i in range(260): x, y = r.uniform(-.42, .42), r.uniform(0, .118); L = r.uniform(.010, .022); p.line([(x, y + L * .5), (x + r.uniform(-.006, .006), y - L * .5)], .0060, sh(fur, r.uniform(.8, 1.7)) if r.random() < .6 else li(fur, r.uniform(.2, .5)), .8, 'both')
    p.shade(ss(.12, .0, v), .6); p.put(ss(.485, .495, v), c, 1.); p.put(ss(.475, .485, v) * ss(.505, .495, v), INK, .8)
    # quilted crown: dark where it leaves the fur, light on the round top, eight seams that meet at a cloth button
    p.put(ss(.62, .50, v) * (v > .495), rgb(c) * np.array([.62, .56, .66]), .75); p.put(ss(.70, .90, v), li(c, .20), .8)
    for i in range(8):
        x = (i + .5) / 8 * .84 - .42; p.line([(x, .118), (x, .234)], .0062, INK, .60, None); p.put((v > .5) * np.exp(-((p.X - x - .026) / .020) ** 2), li(c, .24), .6)
    p.put(np.exp(-((v - .73) / .022) ** 2), rgb(c) * .60, .55); p.put(ss(.945, .960, v), rgb(c) * .55, 1.)
    if star: star5(p, 0, .070, .026, '#c22a1f')
    return p
def plain(c, w=32, h=32, W=.2, H=.2, edge_=True, noise=.04, hl=.0):
    p = Pt(w, h, W, H, c); p.noise(noise, 6); p.shade(ss(.35, .0, p.V), .5)
    if hl: p.put(np.exp(-((p.U - .5) / .12) ** 2), li(c, .5), hl)
    if edge_: k = np.minimum(np.minimum(p.U, 1 - p.U) * W, np.minimum(p.V, 1 - p.V) * H); p.put(ss(.006, .003, k), INK, .75)
    return p
def pouch_pic(c, w=36, h=36, flap=.45, stud='#2a2420'):
    p = plain(c, w, h, .08, .09); p.put(ss(flap + .03, flap - .10, p.V) * ss(flap - .18, flap - .06, p.V), VIO, .8, True); p.line([(-.04, .09 * flap), (.04, .09 * flap)], .0050, INK, .85, None); p.put(ss(flap, flap + .05, p.V), li(c, .12), .6); p.ell(0, .09 * flap + .006, .0050, col=stud); return p
def pack_pic(c, w=64, h=64, straps='#4a3a28'):
    p = plain(c, w, h, .30, .31); p.line([(-.15, .19), (0, .178), (.15, .19)], .007, INK, .85, None); p.line([(-.15, .182), (0, .168), (.15, .182)], .03, VIO, .8, None, mul=True); p.put(ss(.60, .66, p.V), li(c, .1), .5)
    for x in (-.075, .075): p.line([(x, .02), (x, .30)], .020, straps, 1., None); p.line([(x - .011, .02), (x - .011, .30)], .003, INK, .7, None); p.line([(x + .011, .02), (x + .011, .30)], .003, INK, .7, None); p.ell(x, .150, .014, .010, '#b7a77c')
    p.fold([(-.12, .06), (-.05, .085), (.02, .080)], .03, .9); return p
def roll_pic(c, w=32, h=112, ties='#3a2c20'):
    """u round the roll, v along it"""
    p = Pt(w, h, .32, 1.5, c); p.noise(.05); p.shade(ss(.35, .02, np.abs(p.U - .5) * -1 + .5), .4)
    for i in range(6): y = .12 + i * .25; p.line([(-.2, y), (.2, y + .012)], .024, ties, .95, None); p.line([(-.2, y - .020), (.2, y - .008)], .03, VIO, .8, None, mul=True)
    for x in (-.09, .0, .10): p.line([(x, 0), (x + .02, .75), (x, 1.5)], .010, VIO * .9, .7, None, mul=True)
    return p
def end_roll(c): return roll_pic(c)
def bando_pic(c, w=28, h=112, n=11):
    """row of cloth cartridge pockets"""
    p = Pt(w, h, .10, 1.5, c); y = p.V * n % 1; p.put(ss(.10, .03, np.minimum(y, 1 - y)), INK, .8); p.put(ss(.12, .3, y) * ss(.45, .3, y), VIO, .45, True); p.put(ss(.62, .68, y) * ss(.74, .68, y), INK, .5); p.put(ss(.55, .8, y) * ss(.95, .85, y), li(c, .3), .5); return p
def gun_pics(A, wood='#7a4a28', steel='#33353d', blade='#cfd6de'):
    p = A.add('gun_wood', Pt(28, 96, .16, .95, wood)); r = np.random.default_rng(5); [p.line([(x, r.uniform(0, .4)), (x + r.uniform(-.01, .01), r.uniform(.5, .95))], .006, sh(wood, 1.5), .6) for x in r.uniform(-.08, .08, 9)]; p.put(np.exp(-((np.abs(p.U - .5) - .22) / .05) ** 2), li(wood, .35), .55); p.shade(ss(.30, .46, np.abs(p.U - .5)), .7); p.put(ss(.03, .02, p.V), '#22201f', 1.); [p.line([(-.08, .95 * q), (.08, .95 * q)], .020, sh(steel, .2), 1., None) for q in (.80, .985)]
    p = A.add('gun_steel', Pt(20, 48, .08, .4, steel)); p.put(np.exp(-((np.abs(p.U - .5) - .20) / .07) ** 2), li(steel, .60), .75); p.shade(ss(.32, .46, np.abs(p.U - .5)), .8)
    p = A.add('blade', Pt(14, 24, .05, .3, blade)); p.shade(ss(.25, .0, np.abs(p.U - .5)), .7); p.put(ss(.40, .5, np.abs(p.U - .5)), '#ffffff', .8)
    p = A.add('drum', Pt(32, 32, .2, .2, steel)); p.put(ss(.25, .5, p.V) * ss(.9, .7, p.V), li(steel, .4), .6); p.put(ss(.08, .03, np.abs((p.U * 9) % 1 - .5)), INK, .6)
def basics(A, st):
    """skin, belts, leather, metal"""
    L = st.get('leather', '#4a3020'); p = A.add('belt', Pt(128, 14, 1., .05, L)); p.put(ss(.16, .05, np.minimum(p.V, 1 - p.V)), INK, .85); p.put(np.exp(-((p.V - .62) / .12) ** 2), li(L, .35), .6)
    A.add('leather', plain(L, 24, 20, .1, .06, hl=.5)); p = A.add('strap', Pt(12, 64, .04, .8, st.get('strap', L))); p.put(ss(.14, .05, np.minimum(p.U, 1 - p.U)), INK, .85); p.put(np.exp(-((p.U - .5) / .1) ** 2), li(st.get('strap', L), .3), .5); A.add('buckle', plain(st.get('buckle', '#b59a55'), 14, 14, .05, .05, hl=.5))
    A.add('pouch', pouch_pic(st.get('pouch', L))); A.add('bag', pack_pic(st.get('web', '#7d7250'), 48, 48, L)) if st.get('bag', 1) else 0; A.add('canteen', plain(st.get('canteen', '#4d523c'), 32, 28, .3, .2, False, hl=.4))
