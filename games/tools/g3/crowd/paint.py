"""Hand-drawn style texture atlas for the crowd soldiers: flat cloth colour, hard shadow shapes, ink lines. numpy only.
Every patch is painted twice as large as in the finished atlas."""
import numpy as np
from PIL import Image
SS = 2
def rgb(h):
    if not isinstance(h, str): return np.asarray(h, float)
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
VIO = np.array([.74, .68, .84])       # multiplies a colour into its shadow (violet-blue, as the light in toon.js)
def sh(c, k=1.): return rgb(c) * (1 - k + k * VIO)
def li(c, k=.2): c = rgb(c); return c + (np.array([1., .97, .88]) - c) * k
def mixc(a, b, t): return rgb(a) * (1 - t) + rgb(b) * t
def ss(a, b, x): t = np.clip((x - a) / (b - a + 1e-12), 0, 1); return t * t * (3 - 2 * t)
class Pt:
    """a patch; W x H metres; strokes are given in metres: x from the middle (u = .5), y from the bottom"""
    def __init__(s, w, h, W=1., H=1., col='#808080', geo=None):
        s.w, s.h, s.W, s.H = int(w * SS), int(h * SS), W, H; u = (np.arange(s.w) + .5) / s.w; v = 1 - (np.arange(s.h) + .5) / s.h; s.U, s.V = np.meshgrid(u, v); s.X, s.Y = (s.U - .5) * W, s.V * H; s.m = None; s.c = np.ones((s.h, s.w, 3)) * rgb(col); s.base = rgb(col); s.P = s.N = None; s.px = W / s.w; s.rng = np.random.default_rng(7)
        if geo is not None: s.P, s.N = geo
    def plane(s, side='A'):
        """draw in the real x / y of the body: F front half, B back half, A the plain patch"""
        if side == 'A': s.X, s.Y, s.m, s.px = (s.U - .5) * s.W, s.V * s.H, None, s.W / s.w; return s
        s.X, s.Y = s.P[..., 0], s.P[..., 1]; f = s.N[..., 2]; s.m = ss(-.10, .10, f if side == 'F' else -f); s.px = .004 / SS; return s
    def put(s, k, col, a=1., mul=False, at=None):
        k = np.clip(k, 0, 1) * a; col = rgb(col)
        if at is not None:
            k = (k if s.m is None else k * s.m[at])[..., None]; c = s.c[at]; s.c[at] = c * (1 - k + k * col) if mul else c * (1 - k) + col * k; return s
        k = (k if s.m is None else k * s.m)[..., None]; s.c = s.c * (1 - k + k * col) if mul else s.c * (1 - k) + col * k; return s
    def near(s, pts, pad):
        lo, hi = np.min(pts, 0) - pad, np.max(pts, 0) + pad; return np.nonzero((s.X >= lo[0]) & (s.X <= hi[0]) & (s.Y >= lo[1]) & (s.Y <= hi[1]))
    def _d(s, pts, at=None):
        pts = np.asarray(pts, float); X, Y = (s.X, s.Y) if at is None else (s.X[at], s.Y[at]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; D = np.full(X.shape, 1e9); T = np.zeros(X.shape); S = np.zeros(X.shape)
        for i in range(len(pts) - 1):
            a, d = pts[i], pts[i + 1] - pts[i]; q = max(d @ d, 1e-12); t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / q, 0, 1); ex, ey = X - a[0] - t * d[0], Y - a[1] - t * d[1]; e = np.hypot(ex, ey); k = e < D; D[k] = e[k]; T[k] = ((L[i] + t * (L[i + 1] - L[i])) / L[-1])[k]; S[k] = np.sign(ex * d[1] - ey * d[0])[k]
        return D, T, S
    @staticmethod
    def curve(pts, n=6):
        """Catmull-Rom through the points"""
        p = np.asarray(pts, float)
        if len(p) < 3: return p
        q = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; o = []
        for i in range(1, len(q) - 2):
            for t in np.arange(n) / n: o.append(.5 * ((2 * q[i]) + (-q[i - 1] + q[i + 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (-q[i - 1] + 3 * q[i] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
        o.append(p[-1]); return np.array(o)
    def line(s, pts, w=.006, col='#241a20', a=.85, taper='both', soft=None, mul=False, curve=True, side=0):
        """tapered brush stroke, w = full width in metres; side = +-1 paints only one side of the path (a fold)"""
        q = s.curve(pts) if curve else np.asarray(pts, float); e = soft or s.px * 1.2; at = s.near(q, w / 2 + 2 * e); D, T, S = s._d(q, at)
        r = w / 2 * (np.clip(np.sin(np.pi * np.clip(T, 0, 1)), 0, 1) ** .6 if taper == 'both' else (1 - T) ** .7 if taper == 'end' else 1.); k = ss(r + e, r - e, D) * (r > 0)
        if side: k = k * (S * side >= 0)
        return s.put(k, col, a, mul, at)
    def poly(s, pts, col, a=1., soft=None, mul=False, line=None, curve=False):
        p = s.curve(np.r_[pts, [pts[0]]])[:-1] if curve else np.asarray(pts, float); e = soft or s.px; at = s.near(p, 2 * e + (line[0] if line else 0)); X, Y = s.X[at], s.Y[at]; ins = np.zeros(X.shape, bool); n = len(p)
        for i in range(n):
            (x0, y0), (x1, y1) = p[i], p[(i + 1) % n]
            if y0 == y1: continue
            c = (Y < y0) != (Y < y1); ins ^= c & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
        D, _, _ = s._d(np.r_[p, [p[0]]], at); sd = np.where(ins, -D, D); s.put(ss(e, -e, sd), col, a, mul, at)
        if line: w, c, al = line; s.put(ss(w / 2 + s.px, w / 2 - s.px, D), c, al, False, at)
        return s
    def ell(s, x, y, rx, ry=None, col='#fff', a=1., soft=None, mul=False, rot=0.):
        ry = ry or rx; c, q = np.cos(rot), np.sin(rot); g = (soft or s.px * 1.2) * 1.5; at = s.near([(x - max(rx, ry), y - max(rx, ry)), (x + max(rx, ry), y + max(rx, ry))], g); dx, dy = s.X[at] - x, s.Y[at] - y; X, Y = dx * c + dy * q, -dx * q + dy * c; r = np.sqrt((X / rx) ** 2 + (Y / ry) ** 2); e = (soft or s.px * 1.2) / min(rx, ry); return s.put(ss(1 + e, 1 - e, r), col, a, mul, at)
    def fold(s, pts, w=.03, k=1., side=1):
        """cel fold: a hard shadow wedge on one side of the path, a dark core line, a light edge on the other side"""
        s.line(pts, w * 2, VIO * .98, .80 * k, 'both', soft=s.px * 1.2, mul=True, side=side); s.line(pts, w * .28, VIO * .62, .75 * k, 'both', mul=True); q = s.curve(pts); d = np.gradient(q, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); s.line(q - np.c_[d[:, 1], -d[:, 0]] * side * w * .42, w * .55, (1.20, 1.17, 1.10), .75 * k, 'both', mul=True, curve=False); return s
    def shade(s, k, a=1., col=None): return s.put(k, VIO if col is None else col, a, True)
    def tone(s, k): s.c = s.c * k[..., None] if np.ndim(k) else s.c * k; return s
    def noise(s, amp=.03, f=9):
        r = s.rng; g = r.random((f + 2, f + 2)); y, x = np.linspace(0, f, s.h), np.linspace(0, f, s.w); iy, ix = y.astype(int), x.astype(int); fy, fx = (y - iy)[:, None], (x - ix)[None]; n = (g[iy][:, ix] * (1 - fx) + g[iy][:, ix + 1] * fx) * (1 - fy) + (g[iy + 1][:, ix] * (1 - fx) + g[iy + 1][:, ix + 1] * fx) * fy; s.c = s.c * (1 + (n - .5)[..., None] * 2 * amp); return s
class Atlas:
    def __init__(s, size=(1024, 512)): s.size = size; s.p = {}; s.cols = {}
    def add(s, name, pt, cols=1): s.p[name] = pt; s.cols[name] = cols; return pt
    def pack(s, pad=2):
        """shelves; returns {name: (u0, v0, u1, v1)} (v up, first column) and the picture"""
        SW, SH_ = s.size; it = sorted(s.p.items(), key=lambda x: (-x[1].h, -x[1].w)); k = 1.
        while True:
            x = y = rowh = 0; pos = {}; ok = True
            for n, p in it:
                w, h = int(np.ceil(p.w / SS * k)), int(np.ceil(p.h / SS * k))
                if x + w > SW: x = 0; y += rowh; rowh = 0
                if y + h > SH_ or w > SW: ok = False; break
                pos[n] = (x, y, w, h); x += w; rowh = max(rowh, h)
            if ok: break
            k *= .97
        s.k = k; im = np.zeros((SH_, SW, 3)); R = {}
        for n, (x, y, w, h) in pos.items():
            p = s.p[n]; c = s.cols[n]; cw = w // c
            for j in range(c):
                sub = p.c[:, p.w // c * j:p.w // c * (j + 1)]; q = Image.fromarray((np.clip(sub, 0, 1) * 255 + .5).astype(np.uint8)).resize((cw - 2 * pad, h - 2 * pad), Image.LANCZOS); q = np.pad(np.asarray(q, float) / 255, ((pad, pad), (pad, pad), (0, 0)), 'edge'); im[y:y + h, x + j * cw:x + (j + 1) * cw] = q
            R[n] = ((x + pad) / SW, 1 - (y + h - pad) / SH_, (x + cw - pad) / SW, 1 - (y + pad) / SH_, cw / SW)
        return R, Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)), k
# ------------------------------------------------------------------------------------------------ faces
def face_patch(w=84, h=104, people=(), hair='#1d1719', r=.092, front=1.75):
    """people: list of dicts(skin, brow, stub, mous, mouth 'calm'|'shout'|'fear', age, eye, beard, es eye size, nw nose, mw mouth, cheek). one cell each"""
    n = len(people); full = Pt(w * n, h, 1, 1)
    for j, q in enumerate(people):
        L = dict(skin='#c98f68', brow=1., stub=0., mous=0, mouth='calm', worry=0., age=0., eye='#20161a', beard=0, hair=hair, burn=1., es=1., nw=1., mw=1., cheek=1., lash=0, lip=None, by=0., top=.077, part=0); L.update(q); p = Pt(w, h, 1, 1, L['skin']); H = rgb(L['hair']); S0 = rgb(L['skin']); lnc = S0 * np.array([.30, .20, .24]); dark = S0.mean() < .42; W_ = '#efe6da' if not dark else '#e9dfd0'; M = L['mouth']
        x = (p.U - .5) * 2; th = -np.sign(x) * np.abs(x) ** front * np.pi; p.X = th * r; p.Y = np.interp(p.V, [0, .10, .94, 1.], [-.12, -.07, .128, .16]); p.px = r * .55 / (w * SS) * 3.2; A = np.abs(p.X)
        p.put(ss(.034, .054, p.Y) * 1., S0 * np.array([.74, .64, .72]), .55); p.put(ss(.075, .098, A) * ss(-.055, -.02, p.Y), S0 * np.array([.80, .70, .76]), .65); p.put(ss(-.046, -.060, p.Y), S0 * np.array([.62, .50, .60]), .92)
        [p.ell(s * .040, -.004, .017, .011, S0 * np.array([1.07, .84, .80]), .55 * L['cheek'], .012) for s in (1, -1)]
        if L['age'] > .3 or L['cheek'] < .6: [p.poly([(s * .066, .004), (s * .046, -.012), (s * .038, -.034), (s * .060, -.030)], S0 * np.array([.78, .66, .72]), .7, .004) for s in (1, -1)]
        p.ell(0, .012, .0085 * L['nw'], .030, li(S0, .30), .60, .006); p.ell(0, .058, .040, .010, li(S0, .16), .5, .01); p.ell(0, -.046, .016, .008, li(S0, .16), .6, .006)
        hl = ss(.082, .088, A + np.clip(.03 - p.Y, 0, .1) * .35) * ss(-.010 - .02 * L['burn'], .004 - .02 * L['burn'], p.Y); line = L['top'] - (.25 * A + 30 * np.maximum(0, A - .045) ** 2 if L['part'] else 0 * A); p.put(np.clip(hl + ss(-.003, .003, p.Y - line), 0, 1), H, 1.)
        if L['part']: p.put(ss(.0042, .0022, A) * ss(-.002, .004, p.Y - line), S0 * np.array([.92, .84, .84]), .9); p.put(ss(.009, .0, np.abs(p.Y - line)) * ss(.0, .01, A), H, .35)      # parted in the middle, the forehead stays free
        for s in (1, -1): p.ell(s * .150, .012, .016, .030, S0 * .96, 1., .003); p.ell(s * .150, .012, .008, .020, S0 * np.array([.66, .52, .56]), .9, .003)
        p.put(ss(.17, .19, A) * ss(-.045, -.03, p.Y), H, 1.)
        if L['stub']: b = ss(-.012, -.026, p.Y - .10 * np.clip(A - .045, 0, 1)) * ss(-.064, -.050, p.Y); p.put(np.clip(b, 0, 1), mixc(S0, H, .55), .62 * L['stub'])
        nw = L['nw']; p.poly([(-.0015, .034), (-.0105 * nw, .008), (-.0155 * nw, -.006), (-.004, -.0095), (.0, -.004)], S0 * np.array([.70, .56, .62]), .75, .002); p.line([(-.0135 * nw, -.0075), (0, -.0115), (.0135 * nw, -.0075)], .0050, lnc, .85)
        o = {'shout': 1.12, 'fear': 1.30, 'calm': 1.}[M]; es = L['es']; g = H if L['age'] < .8 else rgb('#a39c94')
        for s in (1, -1):
            ex, ey = s * .0325, .0285; k = es
            p.poly([(ex - s * .0165 * k, ey - .002), (ex - s * .006, ey + .0085 * o * k), (ex + s * .008, ey + .0090 * o * k), (ex + s * .0185 * k, ey + .003), (ex + s * .009, ey - .0065 * k), (ex - s * .008, ey - .0068 * k)], W_, 1., .0012, curve=True); p.ell(ex + s * .0005, ey + .0008, .0082, .0092 * min(o, 1.12) * k, L['eye'], 1., .0010); p.ell(ex + .0028, ey + .0045, .0024, .0024, '#ffffff', .95, .0008)
            p.line([(ex - s * .0180 * k, ey - .003), (ex - s * .007, ey + .0088 * o * k), (ex + s * .008, ey + .0095 * o * k), (ex + s * (.0215 + .004 * L['lash']) * k, ey + .0015 + .003 * L['lash'])], .0066 + .0012 * L['lash'], lnc * .55, 1., 'both'); p.line([(ex - s * .010, ey - .0078 * k), (ex + s * .004, ey - .0084 * k), (ex + s * .015, ey - .0035)], .0026, lnc, .7)
            by = .049 + L['by'] + {'shout': -.003, 'fear': .004, 'calm': 0}[M]; b = L['brow']; ln = {'shout': -.0085, 'fear': .0050, 'calm': -.0050}[M]; q_ = 1. if M == 'fear' else L['worry'] if M == 'calm' else 0.; ln = ln * (1 - q_) + .0050 * q_; p.line([(ex - s * .0225, by + ln), (ex - s * .008, by + .0020 + .002 * q_), (ex + s * .010, by + .0062 - .0042 * q_), (ex + s * .0255, by - .0015 - .0055 * q_)], .0100 * b, g, 1., 'both')
            if M == 'shout': p.line([(ex - s * .020, by - .008), (ex - s * .0225, by + .004)], .0030, lnc, .7)
            if M == 'shout' or L['age'] > 0: p.line([(s * .019, -.004), (s * .030, -.020), (s * .031, -.034)], .0036, lnc, .45 + .4 * L['age'] if M != 'shout' else .8)
            elif not L['lash']: p.line([(s * .021, -.010), (s * .029, -.024)], .0030, lnc, .45)
            if L['age'] > .5: p.line([(ex + s * .02, ey - .004), (ex + s * .030, ey - .010)], .0025, lnc, .6); p.line([(ex + s * .02, ey + .002), (ex + s * .031, ey + .002)], .0025, lnc, .5); p.line([(ex - s * .012, ey - .014), (ex + s * .010, ey - .015)], .0025, lnc, .5)
        if L['age'] > .4: p.line([(-.03, .066), (0, .069), (.03, .066)], .0028, lnc, .5); p.line([(-.024, .060), (0, .0625), (.024, .060)], .0024, lnc, .4)
        mw = L['mw']
        if M == 'shout': p.poly([(-.0190 * mw, -.0215), (0, -.0190), (.0190 * mw, -.0215), (.0165 * mw, -.036), (0, -.0425), (-.0165 * mw, -.036)], '#3a1218', 1., .0014, curve=True); p.poly([(-.0150 * mw, -.0225), (0, -.0205), (.0150 * mw, -.0225), (.0125 * mw, -.0265), (-.0125 * mw, -.0265)], '#f1e9de', 1., .001); p.ell(0, -.0385, .009, .004, '#a8483f', .8, .002)
        elif M == 'fear': p.ell(0, -.0310, .0110 * mw, .0065, '#4a1c20', 1., .0014); p.line([(-.0095, -.0400), (0, -.0415), (.0095, -.0400)], .0030, S0 * np.array([.70, .54, .58]), .8)
        else:
            p.line([(-.0185 * mw, -.0275), (-.006, -.0252), (.006, -.0252), (.0185 * mw, -.0275)], .0052 if not L['lip'] else .0044, lnc * .8, .95); p.line([(-.0095, -.0335), (0, -.0352), (.0095, -.0335)], .0034, S0 * np.array([.70, .54, .58]), .8)
            if L['lip']: p.poly([(-.0125, -.0262), (0, -.0235), (.0125, -.0262), (0, -.0325)], L['lip'], .75, .0016, curve=True); p.line([(-.0135, -.0268), (0, -.0274), (.0135, -.0268)], .0030, lnc * .8, .9)
        if L['mous']: p.line([(-.0245, -.0215 - (.004 if L['mous'] > 1.3 else 0)), (-.011, -.0140), (0, -.0152), (.011, -.0140), (.0245, -.0215 - (.004 if L['mous'] > 1.3 else 0))], .0100 * L['mous'], g if L['age'] < .8 else '#dcd7cf', 1., 'both')
        if L['beard']: p.put(ss(-.030, -.040, p.Y - .16 * np.clip(A - .025, 0, 1)) * ss(.082, .070, A), g if L['age'] < .8 else '#e6e2da', L['beard'])
        full.c[:, w * SS * j:w * SS * (j + 1)] = p.c
    return full
def hand_patch(w=84, h=18, people=()):
    """one strip of skin with finger lines under each face"""
    n = len(people); full = Pt(w * n, h, 1, 1)
    for j, q in enumerate(people): p = Pt(w, h, .1, .16, q['skin']); s0 = rgb(q['skin']); [p.line([(x, .0), (x, .075)], .0042, s0 * np.array([.42, .28, .32]), .85) for x in (-.025, 0, .025)]; p.shade(ss(.35, .0, p.V), .55); p.put(ss(.5, .7, p.V), li(s0, .12), .5); full.c[:, w * SS * j:w * SS * (j + 1)] = p.c
    return full
