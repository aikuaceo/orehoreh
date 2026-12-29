"""Stylised heads: one parametric skull, painted faces with expression patches, hair caps and locks.
Head space: units of the head height H (chin 0 .. crown 1), x to the person's left, z forward from the head axis."""
from kit import *
from kit import _L, _fp, _ip, _up, _cf
AN = np.radians([0, 4.5, 9.5, 15.5, 23, 32, 42, 53, 65, 78, 92, 108, 126, 144, 162, 180])
TH = np.r_[AN, 2 * np.pi - AN[-2:0:-1]]      # 30 columns, dense in front, symmetrical
YS = np.array([0, .018, .05, .09, .135, .165, .19, .215, .25, .275, .305, .345, .39, .425, .46, .495, .535, .59, .66, .74, .815, .88, .93, .97, .993, 1.])
AN1 = np.radians([0, 7, 15, 25, 38, 53, 72, 96, 124, 152, 180]); YS1 = np.array([0, .03, .075, .135, .19, .25, .305, .39, .46, .535, .63, .74, .84, .92, .975, 1.])      # companions
class Head:
    """shape tables may be changed per person: w (half width), f (front), b (back) as {y: value}"""
    W = {0: .046, .025: .092, .06: .128, .10: .160, .15: .196, .20: .228, .25: .252, .31: .272, .40: .291, .48: .301, .58: .309, .70: .315, .80: .298, .88: .250, .94: .182, .98: .10, 1: .001}
    FR = {0: .300, .025: .340, .06: .356, .11: .346, .16: .350, .21: .354, .25: .348, .30: .343, .40: .348, .46: .347, .52: .362, .60: .366, .70: .348, .80: .290, .88: .208, .94: .126, .98: .045, 1: -.029}
    BK = {0: .150, .05: .115, .10: .060, .15: .0, .20: -.075, .25: -.165, .30: -.26, .40: -.365, .50: -.415, .60: -.432, .70: -.425, .80: -.375, .88: -.295, .94: -.205, .98: -.11, 1: -.031}
    def __init__(s, sk, H=None, nose=1., jaw=1., wide=1., eye=None, up=0., lod=0, hl=None, short=0., chinw=1., **kw):
        s.lod = lod; s.short = short; s.gy = np.linspace(-.2, .6, 161); s.gw = s.gy + short * np.clip(1 - s.gy / .55, 0, 1.3) ** 1.5; s.chinw = chinw
        an = AN1 if lod else AN; s.K = len(an) - 1; s.TH = np.r_[an, 2 * np.pi - an[-2:0:-1]]; s.YS = YS1 if lod else YS; s.HL = hl or s.HL; s.sk = sk; s.o = sk.p('head'); hv = sk.bv[sk.br][sk.bW[sk.br][:, IDX['head']] > .9]; s.H = H or float(sk.bv[sk.br][:, 1].max() - hv[:, 1].min()) * 1.0; s.chin = float(sk.bv[sk.br][:, 1].max()) - s.H; s.z0 = s.o[2] - .012; s.nose = nose; s.jaw = jaw; s.wide = wide; s.kw = kw
        s.tw = s.tab(s.W); s.tf = s.tab(s.FR); s.tb = s.tab(s.BK)
    @staticmethod
    def tab(d): k = sorted(d); return np.array(k, float), np.array([d[q] for q in k], float)
    def base(s, th, y, off=0.):
        """bare skull (no features): points in head units"""
        w = pch(*s.tw, y) * s.wide; w = w * (1 + (s.jaw - 1) * (1 - ss(.12, .42, y))) * (1 + (s.chinw - 1) * (1 - ss(.02, .16, y))); f, b = pch(*s.tf, y), pch(*s.tb, y); c = (f + b) / 2; c = np.where(y > .25, mix(c, -.03, ss(.25, .55, y)), c); sn, cs = np.sin(th), np.cos(th); p = 2.0 + .42 * ss(.05, .2, y) * (1 - ss(.62, .85, y)); e = 2 / p; x = np.sign(sn) * np.abs(sn) ** e * (w + off); z = c + np.where(cs > 0, np.sign(cs) * np.abs(cs) ** e * (f - c + off), np.sign(cs) * np.abs(cs) ** (2 / 2.1) * (c - b + off)); return np.stack([x, np.broadcast_to(y, x.shape), z], -1)
    def feat(s, P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; fr = ss(.05, .2, z); ax = np.abs(x); d = 0
        h = pch([.20, .268, .288, .312, .37, .44, .50, .56], [0, .004, .046, .066, .046, .022, .008, 0], y); w = pch([.20, .28, .31, .40, .50, .6], [.030, .046, .044, .034, .030, .028], y); d = d + s.nose * h * np.clip(1 - ax / w, 0, 1) ** 1.05
        d = d - .020 * np.exp(-((ax - .145) / .085) ** 2 - ((y - .455) / .045) ** 2) + .006 * np.exp(-((ax - .12) / .10) ** 2 - ((y - .53) / .025) ** 2) + .010 * np.exp(-((ax - .20) / .07) ** 2 - ((y - .37) / .06) ** 2)
        d = d + .012 * np.exp(-(ax / .055) ** 2 - ((y - .198) / .016) ** 2) + .012 * np.exp(-(ax / .045) ** 2 - ((y - .166) / .014) ** 2) - .008 * np.exp(-(ax / .05) ** 2 - ((y - .130) / .015) ** 2)
        Q = P.copy(); Q[..., 2] += d * fr; return Q
    def world(s, P):
        P = np.asarray(P, float)
        if s.short: P = P.copy(); y = P[..., 1]; P[..., 1] = np.interp(y, s.gy, s.gw) + np.where(y < s.gy[0], y - s.gy[0], 0) + np.where(y > s.gy[-1], y - s.gy[-1], 0)
        return P * s.H + np.array([0, s.chin, s.z0])
    def local(s, p):
        q = (np.asarray(p) - np.array([0, s.chin, s.z0])) / s.H
        if s.short: y = q[..., 1]; q[..., 1] = np.interp(y, s.gw, s.gy) + np.where(y < s.gw[0], y - s.gw[0], 0) + np.where(y > s.gw[-1], y - s.gw[-1], 0)
        return q
    def parts(s, dens=2.2, ears=True, hide=True):
        TH, YS = s.TH, s.YS; y = YS[:, None]; th = TH[None]; B = s.base(np.broadcast_to(th, (len(YS), len(TH))), np.broadcast_to(y, (len(YS), len(TH)))); P = s.feat(B); P, B = np.roll(P, -s.K, 1), np.roll(B, -s.K, 1); v, tri, st, size = grid(s.world(P), True); st, size, blocks = s.face_uv(P); vb, _, _, _ = grid(s.world(B), True); nb = vnormals(vb, tri); nf = vnormals(v, tri); sph = unit(s.local(v) - [0, .50, -.10]); fr = ss(.0, .25, s.local(vb)[:, 2])[:, None]; n = unit(nb * (1 - .45 * fr) + sph * .45 * fr + nf * .22 * fr)
        W = s.sk.one(v, 'head'); low = ss(.30, .10, s.local(v)[:, 1]) * ss(.12, -.05, s.local(v)[:, 2]); W[:, IDX['head']] = 1 - .5 * low; W[:, IDX['neck_01']] = .5 * low; o = [Part('head', v, tri, st, size, W, 'skin_face', dens, n=n, on=vnormals(v, tri), blocks=blocks)]; T_ = s.tab(s.HL); q = s.local(v); d_ = np.degrees(np.abs(np.arctan2(q[:, 0], q[:, 2] + .05))); hid = q[:, 1] > pch(*T_, d_) + .085
        if hide: o[0].keep(~hid[tri].all(1))
        if ears: o += s.ear(dens)
        return o
    def face_uv(s, P):
        """uneven texture shares: the front of the face gets most of the room, the parts under the hair very little"""
        TH, YS, K = s.TH, s.YS, s.K; P = np.concatenate([P, P[:, :1]], 1); th = np.r_[TH[K:], 2 * np.pi + TH[:K], 3 * np.pi]; m = (th[1:] + th[:-1]) / 2; d = np.degrees(np.abs((m + np.pi) % (2 * np.pi) - np.pi)); w = pch([0, 48, 62, 85, 180], [1, 1, .55, .22, .10], d); ds = (np.linalg.norm(np.diff(P, axis=1), axis=2)[(YS > .18) & (YS < .75)]).mean(0) * w; S_ = np.r_[0, np.cumsum(ds)]; ym = (YS[1:] + YS[:-1]) / 2; wt = pch([0, .06, .12, .62, .72, .82, 1], [.5, .8, 1, 1, .6, .22, .12], ym); dt = np.linalg.norm(np.diff(P, axis=0), axis=2)[:, 0] * wt; T = np.r_[0, np.cumsum(dt)]; st = np.stack([np.tile(S_ / S_[-1], (len(YS), 1)), np.tile((T / T[-1])[:, None], (1, len(S_)))], -1).reshape(-1, 2); S1, T1 = S_ / S_[-1], T / T[-1]; blocks = {}
        for nm, x, y0, y1 in (('eye', .285, .400, .600), ('mouth', .085, .112, .246)):      # areas that change with the expression
            r = [k for k in range(len(YS)) if y0 - .04 <= YS[k] <= y1 + .04]; k0 = int((np.degrees(TH[:K + 1]) < 54).sum()) - 1; f = slice(K - k0, K + k0 + 1); a = min(np.interp(-x, P[k, f, 0], S1[f]) for k in r); b = max(np.interp(x, P[k, f, 0], S1[f]) for k in r); blocks[nm] = [a, b, float(np.interp(y0, YS, T1)), float(np.interp(y1, YS, T1))]
        return st, (float(S_[-1] * s.H), float(T[-1] * s.H)), blocks
    def ear(s, dens):
        c = np.array([.322 * s.wide, .440, -.060]); R = []; n = 12 if s.lod == 0 else 10      # a thin shell that leans back: the front edge lies on the skull, the rear edge stands off
        for r, h in ((.70, -.040), (.98, .000), (1.0, .015), (.86, .022), (.52, .004), (0., -.002)):
            a = np.linspace(0, 2 * np.pi, n, endpoint=False); up = np.cos(a); y = .094 * r * up * (1 + .06 * up); z = -.050 * r * np.sin(a) * (1 + .26 * up) - .016 * r * up; R.append(np.stack([c[0] + h - .42 * z + .10 * y - .006, c[1] + y, c[2] + z], 1))
        v, tri, st, size = grid(s.world(np.array(R)), True, auto=s.world(c - [.05, 0, 0])); L = Part('ear_l', v, tri, st, (size[0] * .6, size[1]), s.sk.one(v, 'head'), 'skin_ear', dens * .8); return [L, L.mirror('ear_r', s.sk)]
    def neck(s, r=.056, dens=1.):
        a, b = s.sk.p('neck_01'), s.sk.p('head'); y = np.linspace(a[1] - .035, s.chin + .30 * s.H, 6); t = (y - y[0]) / (y[-1] - y[0]); z = mix(a[2] + .012, s.z0 - .055 * s.H * 0 - .018, t); path = np.stack([0 * y, y, z], 1); P = loft(path, [1, 0, 0], [0, 0, 1], r * mix(1.18, .98, t), np.stack([r * mix(1.05, 1.0, t), r * mix(1.15, 1.0, t)], 1), 14); v, tri, st, size = grid(P, True); W = s.sk.along(v, ['spine_03', 'neck_01', 'head'], [a - [0, .1, 0], a + [0, .01, 0], b - [0, .01, 0], b + [0, .1, 0]], .03); return Part('neck', v, tri, st, size, W, 'skin_neck', dens)
    # ------------------------------------------------ hair
    HL = {0: .800, 14: .806, 28: .800, 40: .790, 50: .745, 58: .665, 66: .560, 73: .440, 80: .385, 88: .455, 97: .530, 108: .520, 120: .400, 135: .270, 150: .190, 165: .150, 180: .140}
    def cap(s, off=.030, hl=None, name='hair', paint='hair', dens=1.1, rows=(0, .035, .12, .25, .40, .55, .70, .84, .94, 1.), lift=None):
        """shell of hair from the hairline to the crown"""
        TH = s.TH; T = s.tab(hl or s.HL); dg = np.degrees(np.minimum(TH, 2 * np.pi - TH)); h = pch(*T, dg); r = np.array(rows)[:, None]; y = h[None] + (1 - h[None]) * (1 - (1 - r) ** 1.35); y = np.minimum(y, .9995); o = off * (ss(0, .06, r) * .9 + .1) * (1 + (0 if lift is None else lift(np.broadcast_to(TH[None], y.shape), y))); P = s.base(np.broadcast_to(TH[None], y.shape), y, 0.); q = s.base(np.broadcast_to(TH[None], y.shape), y, .02); nn = q - P; ln = np.linalg.norm(nn, axis=-1, keepdims=True); sp = unit(P - np.array([0, .55, -.05])); nn = np.where(ln > 1e-4, nn / np.maximum(ln, 1e-6), sp); nn = unit(nn + sp); P = P + nn * o[..., None]; v, tri, st, size = grid(s.world(P), True); return Part(name, v, tri, st, size, s.sk.one(v, 'head'), paint, dens)
    def on_skull(s, deg, y, off=.03): return s.base(np.radians(np.asarray(deg, float)), np.asarray(y, float), off)
def gauss1(d, h, T):
    """hairline height smoothed over a few degrees"""
    return (pch(*T, np.abs(d - 7)) + pch(*T, np.minimum(d + 7, 180)) + 2 * h) / 4
def lock(sk, name, pts, w, h, up, W, C=6, n=9, paint='lock', dens=1.2, roll=0., rect_of=None, tw=None, p=1.7):
    """tapered lock of hair through the points pts; w, h = half width and half thickness at positions tw (0..1)"""
    q = catmull(pts, n); t = np.linspace(0, 1, n); f = lambda a: np.full(n, a) if np.isscalar(a) else pch(np.linspace(0, 1, len(a)) if tw is None else tw, a, t); P, _ = sweep(q, f(w), f(h), up, C, p, roll, (True, True)); v, tri, st, size = grid(P, True, auto=np.r_[q[:1], q, q[-1:]]); return Part(name, v, tri, st, size, W(v) if callable(W) else sk.one(v, W), paint, dens, rect_of, grid=np.concatenate([P, P[:, :1]], 1))

# ------------------------------------------------------------------ painting helpers on face coordinates
def poly2(X, Y, pts, n=40, smooth=True):
    """distance to a 2D curve, position along it 0..1, side (+ left of the direction)"""
    q = catmull(np.c_[pts, np.zeros(len(pts))], n) if smooth and len(pts) > 2 else np.c_[np.asarray(pts, float), np.zeros(len(pts))]; q = np.ascontiguousarray(q, F); l = np.linalg.norm(np.diff(q, axis=0), axis=1); cum = np.ascontiguousarray(np.r_[0, np.cumsum(l)] / l.sum(), F); p = np.ascontiguousarray(np.c_[X, Y, 0 * X], F); nr = np.ascontiguousarray(np.tile([0, 0, 1], (len(X), 1)), F); d, t, sd = (np.zeros(len(X), F) for _ in range(3)); _L.polyd(len(X), _fp(p), _fp(nr), len(q), _fp(q), _fp(cum), _cf(9.), _fp(d), _fp(t), _fp(sd)); return d, t, sd
def line2(X, Y, pts, w, aa, n=40, smooth=True):
    """coverage of a brush line; w = width or list of widths along it"""
    d, t, sd = poly2(X, Y, pts, n, smooth); ww = w if np.isscalar(w) else pch(np.linspace(0, 1, len(w)), w, t); return np.clip((ww / 2 - d) / aa + .5, 0, 1) * np.clip(ww / aa, 0, 1)
def inside(X, Y, q):
    r = np.zeros(len(X), bool)
    for (x0, y0), (x1, y1) in zip(q[:-1], q[1:]):
        if y0 == y1: continue
        r ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
    return r
def area2(X, Y, pts, aa, n=80, smooth=True):
    """coverage of a closed shape"""
    P = np.asarray(pts, float); q = catmull(np.r_[P, P[:1]], n) if smooth else np.r_[P, P[:1]]; ins = inside(X, Y, q); d, _, _ = poly2(X, Y, q, smooth=False); return np.clip(np.where(ins, d, -d) / aa + .5, 0, 1)
def over(rgb, col, k): return rgb + (np.asarray(col) - rgb) * np.clip(np.asarray(k), 0, 1)[..., None]

def skull_lock(H, sk, name, K_, w, h, W='head', n=10, paint='lock', dens=1.6, C=6, p=1.7, **m):
    """lock over the skull: K_ = [(degrees from the front (+ = his left), height, distance from the skull)]"""
    K_ = np.asarray(K_, float); pts = H.world(np.array([H.base(np.radians(d), np.asarray(y), o) for d, y, o in K_])); c = H.world(np.array([0, .52, -.05])); q = catmull(pts, n); up = unit(q - c); t = np.linspace(0, 1, n); f = lambda a: np.full(n, a) if np.isscalar(a) else pch(np.linspace(0, 1, len(a)), a, t); P, _ = sweep(q, f(w) * H.H, f(h) * H.H, up, C, p, 0., (True, True)); v, tri, st, size = grid(P, True, auto=np.r_[q[:1], q, q[-1:]]); return Part(name, v, tri, st, size, W(v) if callable(W) else sk.one(v, W), paint, dens, None, grid=np.concatenate([P, P[:, :1]], 1), **m)
