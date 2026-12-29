"""Helmet with net, leaves and scrim; field cap; radio headset; scarf; web straps; field glasses. (Shapes first made for tools/g2/ui/person.py and wear.py of this project, here with new materials and finer parts.)"""
from face import *
def dirt_mix(m, c, amount, scale=7., col=(.105, .078, .050)): return m.mix(m.math('MULTIPLY', m.ramp(m.noise(scale, 7, .68, dist=.7), .50, .72), amount), c, col)
# ---------------------------------------------------------------- M1 helmet
def helmet(d, net=True, leaves=60, scrim=40, grass=0, strap='chin', tilt=(4., 0.), up=0., seed=1, mud=.5, col=(70, 74, 50), k=1., scratch=.6):
    r = np.random.default_rng(seed); c = np.array([0, d.eye[1] + (.040 + up) * d.k, d.eye[2] - .078 * d.k]); A_, B_, H = .1400 * k * d.k, .1190 * k * d.k, .1360 * k * d.k; rot = q2m(ypr(0, tilt[0], tilt[1]))
    def shell(ph, t, off=0.):      # ph 0 = front (+Z), t 0 = top .. 1 = rim
        ph, t = np.broadcast_arrays(np.asarray(ph, float), np.asarray(t, float)); th = t * np.pi / 2; sx, cz = np.sin(ph), np.cos(ph); ra = 1 / np.sqrt((sx / B_) ** 2 + (cz / A_) ** 2); prof = np.sin(th) ** .93; y = H * np.cos(th) ** .96; low = -.022 * np.exp(-((np.abs(ph) - 1.75) / .62) ** 2) - .012 * np.exp(-((np.abs(ph) - np.pi) / .7) ** 2) + .006 * np.exp(-(ph / .5) ** 2); q = np.clip((t - .80) / .20, 0, 1); y = y + low * np.clip((t - .55) / .45, 0, 1) ** 1.6 - .006 * q ** 2; fl = (.024 * np.exp(-(ph / .62) ** 2) + .009 + .008 * np.exp(-((np.abs(ph) - np.pi) / .8) ** 2)) * q ** 1.9; R_ = ra * prof + fl; p = np.stack([R_ * sx, y, R_ * cz], -1)
        if np.any(off):
            e = 1e-3; a = shell(ph + e, np.maximum(t, .02)) - shell(ph - e, np.maximum(t, .02)); b = shell(ph, np.minimum(np.maximum(t, .02) + e, 1)) - shell(ph, np.maximum(t, .02) - e); n = unit(np.cross(b, a)); n = np.where((t < .03)[..., None], [0, 1, 0], n); p = p + n * np.asarray(off)[..., None] if np.ndim(off) else p + n * off
        return p
    put = lambda p: d.head(c + np.asarray(p) @ rot.T); d.hput, d.hshell, d.hrot = put, shell, rot
    nu, nt = 144, 56; ph, t = np.meshgrid(np.linspace(-np.pi, np.pi, nu, endpoint=False), np.linspace(.0, 1, nt) ** .9, indexing='ij'); sh = shell(ph, t); dent = 0 * ph
    for _ in range(5): a0, t0, w0 = r.uniform(-np.pi, np.pi), r.uniform(.2, .85), r.uniform(.010, .022); q = np.linalg.norm(sh - shell(np.array(a0), np.array(t0)), axis=-1); dent -= r.uniform(.0006, .0016) * np.exp(-(q / w0) ** 2)
    v = put(shell(ph, t, dent)).reshape(-1, 3); f = np.array([(i * nt + j, i * nt + j + 1, ((i + 1) % nu) * nt + j + 1, ((i + 1) % nu) * nt + j) for i in range(nu) for j in range(nt - 1)]); edge = ss(t, .90, 1.).ravel(); m = M('steel', rough=.72, spec=.4)
    gr = m.vor(620); big = m.noise(9, 6, .65); C0 = np.array(lin(*col)); cc_ = m.mix(m.ramp(big, .35, .72), tuple(C0 * .68), tuple(C0 * 1.25)); cc_ = m.mix(m.ramp(m.noise(55, 5, .7), .35, .75), cc_, tuple(C0 * 1.55 + .01)); sc = m.math('MULTIPLY', m.ramp(m.noise(30, 9, .82, dist=.9), .60, .655), scratch); ew = m.math('MULTIPLY', m.attr('edge'), m.ramp(m.noise(120, 5, .7), .40, .62)); wear = m.math('MAXIMUM', sc, m.math('MULTIPLY', ew, scratch * 1.3)); cc_ = m.mix(wear, cc_, (.20, .185, .165)); cc_ = dirt_mix(m, cc_, mud, 6.); hf = m.math('ADD', m.math('MULTIPLY', m.ramp(gr, 0, .55, 1, 0), 1.), m.math('ADD', m.math('MULTIPLY', m.noise(300, 3), .6), m.math('MULTIPLY', sc, -1.4))); m.set(Base_Color=cc_, Roughness=m.mix(wear, (.74,) * 3, (.38,) * 3), Metallic=m.math('MULTIPLY', wear, .55), Normal=m.bump(hf, .0007, .8)); mesh('helmet', v, f, m, attrs=dict(edge=edge), solid=.0016, subsurf=1)
    rimp = put(shell(np.linspace(-np.pi, np.pi, 220), np.ones(220))); tubes('rim', [rimp], .0018, m)
    v2 = put(shell(ph, t * .97) * [.955, .94, .955] - [0, .004, 0]).reshape(-1, 3); ml = M('liner', rough=.85, color=(.016, .015, .011)); mesh('liner', v2, f[:, ::-1], ml)
    # sweat band of the liner, seen from below
    bp = np.linspace(-np.pi, np.pi, 90); bb = shell(bp, np.full(90, .90)) * [.90, 1, .90] - [0, .004, 0]; bv, bf, _ = ribbon(put(bb), put(bb * [.8, 1, .8]) - put(bb), .022); mb = M('sweat', rough=.6, color=(.095, .055, .030)); mesh('sweatband', bv, bf, mb, solid=.0015)
    onto = lambda u, w: (np.arctan2(u, w), np.hypot(u, w)); T_ = np.linspace(0, 1, 60)
    def arc(p_): p = shell(np.full(60, p_), T_); return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    AT = np.array([arc(a) for a in np.linspace(-np.pi, np.pi, 73)])
    def st(ph_, q):      # arc length -> t
        i = np.clip(((ph_ + np.pi) / (2 * np.pi) * 72), 0, 71.999); j = i.astype(int); w = i - j; o = np.empty(len(ph_))
        for z_ in range(len(ph_)): o[z_] = np.interp(q[z_], AT[j[z_]] * (1 - w[z_]) + AT[j[z_] + 1] * w[z_], T_, right=1.6)
        return o
    if net:
        L = []; pit = .0165 * d.k; ext = .25
        for fam in (0, 1):
            for i in range(-16, 17):
                w = np.linspace(-ext, ext, 170); a = np.full_like(w, i * pit * 1.414); u_, w_ = ((a + w) / 1.414, (w - a) / 1.414) if fam == 0 else ((a - w) / 1.414, (a + w) / 1.414); u_ = u_ + .0016 * np.sin(w * 61 + i * 2.1 + fam); w_ = w_ + .0016 * np.sin(w * 53 + i * 1.3); ph_, q = onto(u_, w_); t_ = st(ph_, q); ok = t_ < 1.0; p = shell(ph_, np.minimum(t_, 1), .0022 + .0009 * np.sin(w * 170 + i)); seg = []
                for j in range(len(w)):
                    if ok[j]: seg.append(p[j])
                    elif len(seg) > 1: L.append(put(np.array(seg))); seg = []
                    else: seg = []
                if len(seg) > 1: L.append(put(np.array(seg)))
        mn = M('net', rough=.95, spec=.2); mn.set(Base_Color=mn.mix(mn.ramp(mn.noise(26, 4), .35, .65), lin(66, 62, 40), lin(118, 108, 72)), Normal=mn.bump(mn.wave(1100, 2), .0005, .8)); tubes('net', L, .00095, mn, 2)
        band = shell(np.linspace(-np.pi, np.pi, 180), np.full(180, .735) + .012 * np.sin(np.linspace(0, 9, 180)), .0036); v_, f_, _ = ribbon(put(band), put(shell(np.linspace(-np.pi, np.pi, 180), np.full(180, .735), .02)) - put(band), .0145); mb = M('band', rough=.85, color=(.022, .022, .018), spec=.3); mesh('band', v_, f_, mb, solid=.0012)
    if scrim:
        cols = [lin(96, 88, 56), lin(60, 64, 38), lin(120, 100, 68), lin(50, 46, 32), lin(82, 84, 52)]; parts = [[] for _ in cols]
        for i in range(scrim):
            q = .235 * math.sqrt(r.random()); a = r.uniform(-np.pi, np.pi); u0, w0 = q * math.sin(a), q * math.cos(a); dd = r.uniform(0, 2 * np.pi); L = r.uniform(.045, .085); tt = np.linspace(-.5, .5, 13); u, w = u0 + tt * L * math.sin(dd) + .004 * np.sin(tt * 9 + i), w0 + tt * L * math.cos(dd); p_ = np.arctan2(u, w); T = np.minimum(st(p_, np.hypot(u, w)), 1.0); hgt = .0038 + r.uniform(.002, .009) * np.cos(tt * np.pi) ** 2 + .0016 * np.sin(tt * 21 + i); p = shell(p_, T, hgt); nn = shell(p_, T, hgt + .01) - p; nn = nn + unit(np.cross(np.gradient(p, axis=0), nn)) * .01 * np.sin(tt * 5 + r.uniform(0, 6))[:, None] * .8; wd = r.uniform(.012, .021) * (1 - .35 * np.abs(2 * tt) ** 3) * (1 + .12 * np.sin(tt * 40 + i)); parts[i % len(cols)].append(ribbon(put(p), d.headn(nn @ rot.T), wd)[:2])
        for cl, q in zip(cols, parts):
            if q: v_, f_ = join(q); ms = M('scrim', rough=.95, spec=.1); w = ms.math('ADD', ms.wave(420, 1.5, axis='X'), ms.wave(420, 1.5, axis='Z')); ms.set(Base_Color=ms.mix(ms.ramp(ms.noise(70, 5, .7), .3, .7), tuple(np.array(cl) * .55), tuple(np.array(cl) * 1.25)), Normal=ms.bump(w, .0009, .8), Sheen_Weight=.25); mesh('scrim', v_, f_, ms, solid=.0009, subsurf=1)
    if leaves or grass: _leaves(d, shell, put, st, leaves, grass, r)
    if strap == 'liner': linerstrap(d, shell, put)
    elif strap: chinstrap(d, shell, put, strap)
def _leaves(d, shell, put, st, n, grass, r):
    cols = [lin(70, 86, 42), lin(54, 72, 36), lin(88, 98, 50), lin(112, 98, 52), lin(62, 78, 46)]; parts = [[] for _ in cols]; tw = []; prof = np.array([[0, .06], [.12, .34], [.28, .62], [.42, .66], [.55, .92], [.68, .84], [.80, .92], [.90, .60], [1, .04]]); k = 0
    while k < n:
        q = .23 * math.sqrt(r.random()); a = r.uniform(-np.pi, np.pi); u, w = q * math.sin(a), q * math.cos(a); ph = np.array([a]); T = np.minimum(st(ph, np.array([q])), .97); p0 = put(shell(ph, T, .004))[0]; nn = unit(put(shell(ph, T, .02))[0] - p0); tang = unit(np.cross(nn, r.normal(0, 1, 3))); L = r.uniform(.05, .10); dd = unit(tang * r.uniform(.8, 1.3) + nn * r.uniform(.10, .75)); t = np.linspace(0, 1, 6)[:, None]; tip = p0 + dd * L * t + nn * .012 * t ** 2
        if d.keep_clear and (tip @ np.array([0, 0, 1.])).max() > d.head(d.eye)[2] + .02 and tip[:, 1].min() < d.head(d.eye)[1] + .055: continue      # nothing hangs into the face
        tw.append(tip)
        for j in range(r.integers(3, 7)):
            b = tip[r.integers(1, 6)]; e = unit(dd * r.uniform(.3, 1.) + r.normal(0, .75, 3) + nn * .25); sz = r.uniform(.020, .040); sd = unit(np.cross(e, nn + r.normal(0, .5, 3))); up = np.cross(sd, e); x = prof[:, 0]; wv = prof[:, 1] * sz * .30; bend = -.22 * sz * x ** 2 * r.uniform(0, 1.6); ctr = b + np.outer(x * sz, e) + np.outer(bend, up); fold = r.uniform(.1, .45); v = np.stack([ctr - sd * wv[:, None] + up * (wv * fold)[:, None], ctr, ctr + sd * wv[:, None] + up * (wv * fold)[:, None]], 1).reshape(-1, 3); f = [(3 * i + c, 3 * i + c + 1, 3 * i + 4 + c, 3 * i + 3 + c) for i in range(len(x) - 1) for c in (0, 1)]; parts[r.integers(0, len(cols))].append((v, f)); k += 1
    for i in range(grass):
        q = .22 * math.sqrt(r.random()); a = r.uniform(-np.pi, np.pi); ph = np.array([a]); T = np.minimum(st(ph, np.array([q])), .97); p0 = put(shell(ph, T, .003))[0]; nn = unit(put(shell(ph, T, .02))[0] - p0); dd = unit(np.cross(nn, r.normal(0, 1, 3)) + nn * r.uniform(.3, 1.1)); L = r.uniform(.06, .13); t = np.linspace(0, 1, 9); P = p0 + np.outer(t * L, dd) + np.outer(-.35 * L * t ** 2.2, [0, 1, 0])
        if d.keep_clear and P[:, 2].max() > d.head(d.eye)[2] + .015 and P[:, 1].min() < d.head(d.eye)[1] + .055: continue
        parts[(3, 2, 0)[i % 3]].append(ribbon(P, np.cross(np.gradient(P, axis=0), r.normal(0, 1, 3)), .0042 * (1 - t ** 3) + .0004)[:2])
    for c, q in zip(cols, parts):
        if q: v, f = join(q); m = M('leaf', rough=.52, spec=.35); vn = m.ramp(m.noise(45, 4), .3, .7); m.set(Base_Color=dirt_mix(m, m.mix(vn, tuple(np.array(c) * .55), tuple(np.array(c) * 1.35)), .5, 14), Normal=m.bump(m.noise(260, 3), .0006, .7)); mesh('leaf', v, f, m, subsurf=1)
    if tw: tubes('twig', tw, .0010, M('twig', rough=.9, color=lin(82, 64, 44)), 1)
def web_mat(name, c, dirt=.45, rib=1150, rough=.92):
    """cotton webbing: uv in metres (x across, y along)"""
    m = M(name, rough=rough, spec=.2); u = m.n('UVMap'); u.uv_map = 'UVMap'; uv = u.outputs[0]; c = np.array(c); r1 = m.wave(rib / 6.283 * 3.1416 / 2, 0, v=uv, axis='Y'); r2 = m.wave(rib / 6.283 * 3.1416 / 1.2, .3, v=uv, axis='X'); n = m.noise(38, 6, .65); b = m.mix(m.ramp(n, .30, .72), tuple(c * .62), tuple(c * 1.22)); b = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1., r1), .16), b, tuple(c * .35)); eg = m.math('ABSOLUTE', m.sep(uv, 0)); b = m.mix(m.ramp(eg, .010, .024), b, m.mix(1., b, (1.22, 1.20, 1.14), 'MULTIPLY')); b = dirt_mix(m, b, dirt, 10); h = m.math('ADD', m.math('MULTIPLY', r1, 1.), m.math('ADD', m.math('MULTIPLY', r2, .45), m.math('MULTIPLY', m.noise(500, 3), .6))); m.set(Base_Color=b, Normal=m.bump(h, .0005, .8), Sheen_Weight=.15); return m
KHAKI = lin(118, 106, 70); OLIVE = lin(82, 80, 52); STEEL = (.30, .29, .27); BRASS = (.26, .20, .10)
def metal(name, c=STEEL, rough=.42): m = M(name, rough=rough, metal=1., color=c); m.set(Base_Color=m.mix(m.ramp(m.noise(90, 5, .7), .45, .65), tuple(np.array(c) * .45), c), Roughness=m.ramp(m.noise(140, 4), .3, .7, rough * .7, rough * 1.4)); return m
def linerstrap(d, shell, put, w=.0115):
    """the thin leather strap of the liner, worn over the front of the brim"""
    a = np.linspace(-1.62, 1.62, 110); t = .955 - .125 * np.cos(a / 1.62 * np.pi / 2) ** 1.4; P = put(shell(a, t, .0030)); N = put(shell(a, t, .02)) - P; m = M('lstrap', rough=.5, spec=.45); m.set(Base_Color=m.mix(m.ramp(m.noise(70, 5, .7), .35, .68), lin(38, 25, 15), lin(98, 66, 40)), Normal=m.bump(m.vor(500), .0004, .6)); v, f, uv = ribbon(P, N, w, .08); mesh('lstrap', v, f, m, solid=.0020, subsurf=1); i = 34; b = P[i]; n = unit(N[i]); tt = unit(P[i + 1] - P[i - 1]); x = np.cross(tt, n); q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]) * [.0085, .0060]; mt = metal('buckle', BRASS); tubes('lb', [b + n * .0026 + np.outer(q[:, 0], x) + np.outer(q[:, 1], tt)], .0010, mt)
def chinstrap(d, shell, put, mode, w=.0155):
    m = web_mat('chinweb', lin(98, 90, 58), .5); A_ = put(shell(np.array([1.52, -1.52]), np.array([.96, .96]), -.004)); T = Tree((d.fv2, d.f)); J = d.head(d.eye + np.array([0, -.118, -.012]) * d.k)
    if mode == 'chin':
        cen = d.head(d.eye + np.array([0, -.045, -.055]) * d.k); X = unit(A_[0] - A_[1]); D = unit(J - cen); D = unit(D - X * (D @ X)); P, N = [], []
        for a in np.linspace(-np.pi / 2, np.pi / 2, 81):
            q = X * -math.sin(a) + D * math.cos(a); h = T.ray(cen + q * .30, -q)
            if h[0] is not None and abs(a) < 1.38: P.append(h[0] + q * .0014); N.append(q)
        P = np.concatenate([[A_[1]], P[2:-2], [A_[0]]]); N = np.concatenate([[-X], N[2:-2], [X]]); P = spline(P, 120); N = np.array([np.interp(np.linspace(0, 1, 120), np.linspace(0, 1, len(N)), N[:, i]) for i in range(3)]).T
        for _ in range(8): P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
        kd = cKDTree(d.fv2); _, i = kd.query(P); s = ((P - d.fv2[i]) * d.fn[i]).sum(1); near = np.linalg.norm(P - d.fv2[i], axis=1) < .02; P = P + d.fn[i] * (np.maximum(.0008 - s, 0) * near)[:, None]; d.strap = P
        v, f, uv = ribbon(P, N, w); mesh('strap', v, f, m, uv=uv, solid=.0016); mt = metal('buckle', BRASS)
        for i in (84,): b = P[i]; t = unit(P[i + 1] - P[i - 1]); n = unit(N[i]); x = np.cross(t, n); q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]) * [.0112, .0075]; tubes('buckle', [b + n * .0026 + np.outer(q[:, 0], x) + np.outer(q[:, 1], t), np.array([b + n * .0030 - x * .011, b + n * .0030 + x * .011])], .0011, mt); v, f, uv = ribbon(P[i - 6:i + 9] + N[i - 6:i + 9] * .0016, N[i - 6:i + 9], w * .98); mesh('strap2', v, f, m, uv=uv, solid=.0014)
    else:      # hooked up over the brim behind: only a short piece shows at each side
        for sg in (1, -1): a = np.linspace(1.52, 2.35, 40) * sg; P = put(shell(a, np.full(40, 1.0) - .02, .004) - np.c_[0 * a, .010 * np.sin(np.linspace(0, np.pi, 40)), 0 * a]); N = put(shell(a, np.full(40, .98), .03)) - P; v, f, uv = ribbon(P, N, w); mesh('strap', v, f, m, uv=uv, solid=.0016)
# ---------------------------------------------------------------- cloth caps
def cloth_shader(name, c, dirt=.4, scale=1., fuzz=.18, crease=.0, worn=.5):
    """cotton drill without uv: fine twill, slubs, faded ridges, dust"""
    m = M(name, rough=.93, spec=.16); c = np.array(c); b = m.mix(m.ramp(m.noise(9 * scale, 6, .62), .30, .72), tuple(c * .66), tuple(c * 1.20)); b = m.mix(m.ramp(m.noise(150, 4, .7), .35, .75), b, tuple(np.minimum(c * 1.35 + .006, 1))); b = m.mix(m.math('MULTIPLY', m.ramp(m.noise(700, 2, .6), .45, .75), .35), b, tuple(c * .35)); b = dirt_mix(m, b, dirt, 5 * scale); tw = m.math('ADD', m.wave(330, .5, axis='DIAGONAL'), m.math('MULTIPLY', m.noise(800, 2), .9)); n = m.bump(m.noise(48, 5, .62), .0022, .55); m.set(Base_Color=b, Normal=m.bump(tw, .0005, .75, n), Sheen_Weight=fuzz, Sheen_Roughness=.6); return m
def cap(d, c, tilt=6, up=.0, seed=1, brim=.054, roll=0., mat=None):
    """M1943 field cap: soft crown with a stitched edge, band, stiff stitched brim"""
    k = d.k; o = d.eye + np.array([0, .034 + up, -.080]) * k; rot = q2m(ypr(0, tilt, roll)); put = lambda p: d.head(o + np.asarray(p) @ rot.T); A_, B_ = .1075 * k, .0880 * k; nu, nt = 180, 64; ph = np.linspace(-np.pi, np.pi, nu, endpoint=False); pt = np.array([(0., .080), (.28, .0815), (.55, .080), (.78, .0745), (.94, .066), (1.03, .056), (1.055, .044), (1.045, .034), (1.022, .0275), (1.014, .023), (1.016, .010), (1.014, -.004), (1.0, -.010)]); ti = np.linspace(0, len(pt) - 1, nt); from scipy.interpolate import PchipInterpolator as PI_; rr = PI_(range(len(pt)), pt[:, 0])(ti); yy = PI_(range(len(pt)), pt[:, 1])(ti) * k; r = np.random.default_rng(seed); W = [(r.uniform(2, 9), r.uniform(.3, 1.4), r.uniform(0, 6.3), r.uniform(.4, 1.)) for _ in range(7)]; v = []
    for a in ph:
        w = np.clip((yy / k - .026) / .022, 0, 1) * np.clip(rr * 1.5, 0, 1); n1 = sum(q * np.sin(np.round(fa) * a + fb * ti * .8 + p0) for fa, fb, p0, q in W) / 3.2; ridge = (1 - np.abs(np.sin(2.5 * a + .55 * ti + 1.7 * n1))) ** 3; q = (1 + (.030 * n1 + .022 * ridge) * w) * rr; h = yy + (.0050 * n1 + .0035 * ridge) * w - .008 * k * np.exp(-((a - .5) / 1.) ** 2) * (rr < .9) * w; ra = 1 / np.sqrt((np.sin(a) / B_) ** 2 + (np.cos(a) / A_) ** 2); v.append(np.stack([np.sin(a) * ra * q, h, np.cos(a) * ra * q], 1))
    v = put(np.array(v)).reshape(-1, 3); f = np.array([(i * nt + j, i * nt + j + 1, ((i + 1) % nu) * nt + j + 1, ((i + 1) % nu) * nt + j) for i in range(nu) for j in range(nt - 1)]); m = mat or cloth_shader('cap', c); mesh('cap', v, f, m, solid=.0022, subsurf=1); a = np.linspace(-1.02, 1.02, 61); V = []; ell = lambda s: s / np.sqrt((np.sin(a) / B_) ** 2 + (np.cos(a) / A_) ** 2)
    def br(t, lift=0.): ra = ell(1.016); e_ = brim * k * t * np.cos(a / 1.02 * np.pi / 2) ** .62; return np.stack([np.sin(a) * (ra + e_ * .55), -.003 * k - .009 * k * t ** 1.4 - .010 * k * np.abs(a) ** 2 * t + lift + np.zeros(61), np.cos(a) * ra + e_], 1)
    V = put(np.array([br(t) for t in np.linspace(0, 1, 13)])).reshape(-1, 3); mesh('brim', V, np.array([(j * 61 + i, j * 61 + i + 1, (j + 1) * 61 + i + 1, (j + 1) * 61 + i) for j in range(12) for i in range(60)]), m, solid=.0032, subsurf=1); mt = M('stitch', rough=.9, color=tuple(np.array(c) * .55)); dash = lambda P: [P[i:i + 2] for i in range(0, len(P) - 2, 3)]; L = []
    for t in (.20, .36, .52, .68, .84, .95): L += dash(spline(put(br(t, .0034)), 170))
    for h, s in ((.0215, 1.0225), (.0225, 1.0225), (-.0060, 1.020)): e = np.linspace(-np.pi, np.pi, 361); L += dash(put(np.stack([np.sin(e) / np.sqrt((np.sin(e) / B_) ** 2 + (np.cos(e) / A_) ** 2) * s, np.full(361, h * k), np.cos(e) / np.sqrt((np.sin(e) / B_) ** 2 + (np.cos(e) / A_) ** 2) * s], 1)))
    tubes('capstitch', L, .00036, mt, 1)
# ---------------------------------------------------------------- headset
def lathe(put, c, ax, prof, mat, n=48, name='lathe', sub=1):
    ax = unit(np.asarray(ax, float)); u = unit(np.cross(ax, [.1, 1, .2])); w = np.cross(ax, u); a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.concatenate([np.asarray(c) + ax * h + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r for r, h in prof]); return mesh(name, put(V), np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]), mat, subsurf=sub)
def headset(d, cable=True, over=.0, size=.86):
    """radio operator's receivers: black shells, leather cushions, two steel wires over the hair with a leather pad, cloth-covered cord"""
    k, e = d.k, d.eye; bk = M('bakelite', rough=.36, spec=.5); bk.set(Base_Color=bk.mix(bk.ramp(bk.noise(60, 6, .7), .50, .72), (.013, .013, .013), (.055, .050, .043)), Roughness=bk.ramp(bk.noise(90, 5), .3, .7, .24, .55)); st = metal('wire', (.36, .35, .33), .34); le = M('leather', rough=.55, spec=.4); le.set(Base_Color=le.mix(le.ramp(le.noise(70, 5, .7), .35, .68), (.030, .017, .010), (.085, .048, .027)), Normal=le.bump(le.vor(420), .0008, .7)); ear = {}
    for sg in (1, -1):
        c = e + np.array([sg * (.0815 + over), -.010, -.090]) * k; ax = unit(np.array([sg * 1., -.06, .10])); K = k * size; lathe(d.head, c, ax, [(0, .001), (.031 * K, .001), (.0345 * K, .003), (.0355 * K, .009), (.0345 * K, .016), (.030 * K, .0195), (.022 * K, .0205), (.0215 * K, .0190), (.014 * K, .0190), (.0135 * K, .0215), (0, .0215)], bk, name='shell'); lathe(d.head, c, ax, [(.017 * K, -.0165), (.028 * K, -.0175), (.0365 * K, -.0125), (.0385 * K, -.006), (.0360 * K, .001), (.028 * K, .0015)], le, name='cushion'); ear[sg] = c + ax * .010
        for a in np.radians((40, 160, 280)): u = unit(np.cross(ax, [.1, 1, .2])); w = np.cross(ax, u); lathe(d.head, c + ax * .0195 + (u * math.cos(a) + w * math.sin(a)) * .0262 * K, ax, [(0, .002), (.0022, .002), (.0026, .001), (.0026, -.001)], st, 12, 'screw', 0)
    t = np.linspace(-1.40, 1.40, 70); up = .1085 + over
    for dz in (-.0085, .0085): arc = np.stack([np.sin(t) * (.0925 + over) * k, e[1] + .004 + np.cos(t) * up * k, np.full(70, e[2] - .085 * k) + dz * (1 - .55 * np.abs(t / 1.4) ** 3) * k], 1); arc = np.concatenate([[ear[-1]], arc, [ear[1]]]); tubes('hband', [d.head(spline(arc, 120))], .0016, st, 4)
    q = np.abs(t) < .62; mid = np.stack([np.sin(t[q]) * (.0925 + over) * k, e[1] + .0045 + np.cos(t[q]) * up * k, np.full(q.sum(), e[2] - .085 * k)], 1); P = d.head(mid); v, f, uv = ribbon(P, P - d.head(np.array([[0, e[1], e[2] - .085 * k]])), .031 * k, .25); mesh('pad', v, f, le, solid=.0045, subsurf=1)
    d.earc = ear
    if cable: C = M('cord', rough=.85, color=(.022, .020, .017)); C.set(Normal=C.bump(C.wave(900, .5, axis='DIAGONAL'), .0006, .8)); return ear, C
# ---------------------------------------------------------------- on the clothes
def pressed(P, N, tree, off, reach=.20, it=6):
    Q = []
    for p, n in zip(P, N): h = tree.ray(p + n * reach, -n, reach * 2); Q.append(h[0] + n * off if h[0] is not None else p)
    Q = np.array(Q)
    for _ in range(it): Q[1:-1] = np.where(True, Q[1:-1] * .5 + (Q[:-2] + Q[2:]) * .25, 0)
    R = []
    for q, n in zip(Q, N): h = tree.ray(q + n * reach, -n, reach * 2); s = 0 if h[0] is None else max((h[0] + n * off * .7 - q) @ n, 0); R.append(q + n * s)
    return np.array(R)
def over_shoulder(d, tree, x0, x1, x2, y1=1.18, y2=1.20, off=.0032, n=110, c=(1.335, -.005)):
    """path of a strap from the front waist over the shoulder to the back, tight on the cloth: rays from outside toward a line inside the chest. x0 = at the front bottom, x1 = on the shoulder, x2 = at the back bottom"""
    cy, cz = c; a = np.linspace(-.92, np.pi + .75, n); s_ = np.clip(a / np.pi, -.35, 1.3); x = np.interp(a, [-.92, .9, np.pi / 2, 2.3, np.pi + .75], [x0, x1 * .5 + x0 * .5 + (x1 - x0) * .25, x1, x1, x2]); P, N = [], []
    for ai, xi in zip(a, x):
        q = np.array([0, math.sin(ai), math.cos(ai)]); o = np.array([xi, cy, cz]); h = tree.ray(d.chest(o + q * .45), d.chestn(-q), .45)
        if h[0] is not None: P.append(h[0]); N.append(d.chestn(q))
    P, N = np.array(P), np.array(N)
    for _ in range(26):      # stretched band: it bridges the hollows, never sinks into the cloth
        Q = P.copy(); Q[1:-1] = (P[:-2] + P[2:]) / 2; g = ((Q - P) * N).sum(1); P = P + N * np.maximum(g, -.0002)[:, None] * .8 + (Q - P - N * g[:, None]) * .3
    return P + N * off, N
def web(d, tree, x=(.080, .092, .060), w=.038, c=KHAKI, dirt=.5, rib=1150, th=.0024, **k):
    Q, N = over_shoulder(d, tree, *x, **k); v, f, uv = ribbon(Q, N, w, .03); mesh('web', v, f, web_mat('web', c, dirt, rib), uv=uv, solid=th, subsurf=1); X = np.cross(unit(np.gradient(Q, axis=0)), N); Nn = unit(N); sm = M('wst', rough=.9, color=tuple(np.array(c) * .42)); L = [spline(Q + X * s * (w / 2 - .0035) + Nn * (th * .55 + .0011), 420) for s in (1, -1)]; tubes('webst', [q[i:i + 2] for q in L for i in range(0, len(q) - 2, 3)], .00038, sm, 1); return Q, N
def thong(d, tree, x=(.030, .080, .02), w=.0105, c=(70, 46, 28)):
    """narrow leather strap of field glasses or a map case"""
    Q, N = over_shoulder(d, tree, *x, off=.0040); v, f, uv = ribbon(Q, N, w, .08); m = M('thong', rough=.5, spec=.45); C = np.array(lin(*c)); m.set(Base_Color=m.mix(m.ramp(m.noise(70, 5, .7), .35, .68), tuple(C * .45), tuple(C * 1.5)), Normal=m.bump(m.vor(500), .0004, .6)); mesh('thong', v, f, m, solid=.0022, subsurf=1); return Q, N
def at_height(d, Q, y):
    """number of the front point of a strap at the rest height y"""
    M = d.M[IDX['spine_03']]; r = (Q - M[:, 3]) @ M[:, :3]; f = np.where(r[:, 2] > .03)[0]; return int(f[np.argmin(np.abs(r[f, 1] - y))])
def buckle(Q, N, i, w=.045, mat=None, size=1.):
    """a flat wire buckle with its bar on a strap"""
    m = mat or metal('steelb'); b = Q[i]; t = unit(Q[i + 1] - Q[i - 1]); n = unit(N[i]); x = np.cross(t, n); W, H = w / 2 + .0035, .0135 * size; a = np.linspace(0, 2 * np.pi, 41); s = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .35 * W, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .35 * H], 1); tubes('bk', [b + n * .0042 + np.outer(s[:, 0], x) + np.outer(s[:, 1], t), np.array([b + n * .0046 - x * W, b + n * .0046 + x * W])], .0015, m)
def scarf(d, c, seed=1, big=1., rolls=((.000, .080, .022), (.026, .073, .021), (.049, .066, .016))):
    """a wool scarf wound round the neck: deep soft folds, coarse knit, fuzzy edge"""
    r = np.random.default_rng(seed); n = d.R.P[IDX['neck_01']]; parts = []; m = M('wool', rough=1., spec=.08); C0 = np.array(c); u = m.n('UVMap'); u.uv_map = 'UVMap'; uv = u.outputs[0]; rib = m.wave(150, .8, v=uv, axis='X'); row = m.wave(210, .6, v=uv, axis='Y'); b = m.mix(m.ramp(m.noise(16, 6, .65), .3, .72), tuple(C0 * .58), tuple(C0 * 1.22)); b = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1., rib), .45), b, tuple(C0 * .30)); b = dirt_mix(m, b, .35, 9); m.set(Base_Color=b, Normal=m.bump(m.math('ADD', rib, m.math('ADD', m.math('MULTIPLY', row, .6), m.math('MULTIPLY', m.noise(420, 4, .7), 1.1))), .0013, .9), Sheen_Weight=.45, Sheen_Roughness=.5); V, F_, U, o = [], [], [], 0; na, nb = 200, 64
    for j, (h, R_, rr) in enumerate(rolls):
        a = np.linspace(0, 2 * np.pi, na, endpoint=False); ctr = np.stack([np.sin(a) * R_ * big, n[1] + h + .012 * np.sin(a + j * 2.) - .024 * np.cos(a) * (1 - j * .2) + .003 * np.sin(5 * a + j), n[2] + .012 + np.cos(a) * R_ * 1.06 * big], 1); T = unit(np.roll(ctr, -1, 0) - np.roll(ctr, 1, 0)); N = unit(np.cross([0, 1., 0], T)); Bn = np.cross(T, N); b_ = np.linspace(0, 2 * np.pi, nb, endpoint=False); q = b_[None]; w = a[:, None]; pl = (1 - np.abs(np.sin(2.5 * q + 1.5 * w + j + .8 * np.sin(2 * w + j)))) ** 1.6; p2 = (1 - np.abs(np.sin(4 * q - 2.5 * w + 2 * j + .9 * np.sin(3 * w)))) ** 2.; fold = .92 - .30 * pl - .16 * p2 + .10 * np.sin(q * 1 + 3 * w + j) + .05 * np.sin(9 * w + 2 * q); v = ctr[:, None] + (np.cos(q)[..., None] * N[:, None] * .85 + np.sin(q)[..., None] * Bn[:, None] * 1.12) * (rr * 1.12 * fold)[..., None]; f = np.array([(i * nb + k, ((i + 1) % na) * nb + k, ((i + 1) % na) * nb + (k + 1) % nb, i * nb + (k + 1) % nb) for i in range(na) for k in range(nb)]); V.append(v.reshape(-1, 3)); F_.append(f + o); o += na * nb; cu = np.stack([np.stack([np.tile(np.arange(nb), na), np.repeat(np.arange(na), nb)], 1)[f[:, i]] for i in range(4)], 1).astype(float); wr = cu.max(1, keepdims=True) - cu; cu[..., 0] = np.where(wr[..., 0] > nb / 2, cu[..., 0] + nb, cu[..., 0]); cu[..., 1] = np.where(wr[..., 1] > na / 2, cu[..., 1] + na, cu[..., 1]); U.append(cu * [2 * np.pi * rr / nb, 2 * np.pi * R_ / na])
    v = np.concatenate(V); W = np.zeros((len(v), NB)); W[:, IDX['spine_03']] = .6; W[:, IDX['neck_01']] = .4; v = skin.lbs(v, W, d.M); f = np.concatenate(F_); mesh('scarf', v, f, m, uv=np.concatenate(U)); nn = qnormals(v, f); i = r.choice(len(v), 5200); L = r.uniform(.002, .006, 5200)[:, None, None]; t = np.linspace(0, 1, 5)[None, :, None]; dn = unit(nn[i] + r.normal(0, .8, (5200, 3))); cu = unit(r.normal(0, 1, (5200, 3))); strands('fuzz', v[i][:, None] + L * t * dn[:, None] + L * .5 * t ** 2 * cu[:, None], .000022, hair_mat('fuzz', color=tuple(np.minimum(C0 * 1.6, 1)), rough=.6, radial=.6), .3); return v, f
def binocs(d, tree, drop=.215):
    n = d.R.P[IDX['neck_01']]; W = d.chest; c = np.array([0, n[1] - drop, .0]); z = d.v[(np.abs(d.v[:, 0]) < .03) & (np.abs(d.v[:, 1] - c[1]) < .03)][:, 2].max() + .044; m = M('bino', rough=.55, spec=.4); m.set(Base_Color=m.mix(m.ramp(m.noise(60, 6, .7), .52, .70), (.018, .018, .017), (.10, .085, .06)), Normal=m.bump(m.vor(700), .0006, .7)); br = metal('brass2', BRASS); a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    for sg in (1, -1):
        prof = [(.0, -.070), (.022, -.070), (.026, -.066), (.026, -.046), (.021, -.040), (.018, -.006), (.024, .002), (.024, .034), (.014, .040), (.0125, .056), (.016, .058), (.016, .066), (0, .064)]; V = np.concatenate([np.stack([sg * .034 + np.cos(a) * r, np.full(40, c[1] + h), z + np.sin(a) * r], 1) for r, h in prof]); mesh('tube', W(V), np.array([(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(len(prof) - 1) for j in range(40)]), m, subsurf=1)
    tubes('bridge', [W(np.array([[-.034, c[1] + .020, z], [.034, c[1] + .020, z]])), W(np.array([[-.034, c[1] - .036, z], [.034, c[1] - .036, z]]))], .008, m); lm = M('strap2', rough=.6, spec=.35); lm.set(Base_Color=lm.mix(lm.ramp(lm.noise(80, 5, .7), .35, .68), lin(46, 30, 18), lin(96, 64, 38)))
    for sg in (1, -1): P = spline([[sg * .040, c[1] + .030, z], [sg * .062, c[1] + .10, z - .008], [sg * .080, n[1] - .02, z - .050], [sg * .074, n[1] + .035, n[2] + .02], [sg * .035, n[1] + .060, n[2] - .060]], 70); N = unit(np.stack([P[:, 0] * .4, np.maximum(P[:, 1] - 1.40, 0) * 5., P[:, 2] * 1.5], 1)); P, N = W(P), d.chestn(N); lo = int(70 * .42); Q = P.copy(); Q[lo:] = pressed(P[lo:], N[lo:], tree, .006); v, f, uv = ribbon(Q, N, .011); mesh('bstrap', v, f, lm, solid=.0022)
