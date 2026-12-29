"""Folds of clothes drawn as strokes. A fold is a line that starts where cloth is pulled or pressed (armpit, elbow, belt, crotch, knee, ankle) and runs out over the surface: a ridge with a sharper hollow on one side.
Every line is walked over the garment itself, so it bends round sleeves and legs; spacing, length and strength are uneven on purpose. Places are those of the plain young man (1.68 m).
    s = Cloth(mesh, size, part, seed); FOLDS[part](s, amp=1., belt=1., …); gx, gy, shade = s.out()"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
import bake
from rig import *
F4 = np.float32; PI2 = 2 * np.pi
def ss(x, a=0., b=1.): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
SH, EL, WR = np.array([.199, 1.355, .011]), np.array([.387, 1.142, .010]), np.array([.515, 1.021, .190])
U1, U2 = unit(EL - SH), unit(WR - EL); L1, L2 = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL); FL = unit(U2 - U1 * (U2 @ U1))      # FL = the hollow side of the elbow
LEG = lambda y: (np.interp(y, [.092, .499, .92], [.184, .141, .104]), np.interp(y, [.092, .499, .92], [.007, .02, -.014]))
class Cloth:
    def __init__(s, m, q, part, seed=1, k=None):
        ARM = [i for i, x in enumerate(NAMES) if x.startswith(('upperarm', 'lowerarm', 'hand')) or x[:-6].endswith(('thumb', 'index', 'middle', 'ring', 'pinky'))]; T = m['tri']; X, c = bake.fill(q, m['uv'][T], np.c_[m['v'], m['n'], m['W'][:, ARM].sum(1)][T].astype(F4)); s.q, s.part, s.r = q, part, np.random.default_rng(seed); s.on = c > 0; s.ix = np.where(s.on.ravel())[0]; X = X.reshape(-1, 7)[s.ix]; s.p, s.n, s.arm = X[:, :3], unit(X[:, 3:6]), X[:, 6]; s.H = np.zeros(len(s.ix), F4); s.tree = cKDTree(s.p)
        a = np.abs(np.cross(*(lambda u: (u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]))(np.c_[m['uv'], np.zeros(len(m['uv']))][T]))[:, 2]); v3 = m['v'][T]; A = np.linalg.norm(np.cross(v3[:, 1] - v3[:, 0], v3[:, 2] - v3[:, 0]), axis=1); s.k = np.sqrt(np.median((a / np.maximum(A, 1e-9))[A > 1e-6])) * q
        j = s.r.choice(len(s.ix), min(30000, len(s.ix)), replace=False); s.cp, s.cn, s.ca = s.p[j], s.n[j], s.arm[j]; s.ct = cKDTree(s.cp); x, y, z = s.cp.T; s.side = np.sign(x)
        if part == 'jacket':
            s.th = np.arctan2(x, z - .025); s.tor = s.ca < .30; P = np.stack([np.abs(x), y, z], 1); t1 = (P - SH) @ U1; t2 = (P - EL) @ U2; q1, q2 = P - SH - t1[:, None] * U1, P - EL - t2[:, None] * U2; d1 = np.linalg.norm(q1, axis=1) + np.maximum(t1 - L1, 0); d2 = np.linalg.norm(q2, axis=1) + np.maximum(-t2, 0); lo = d2 < d1; s.t = np.where(lo, L1 + np.maximum(t2, 0), np.minimum(t1, L1)); Q, U = np.where(lo[:, None], q2, q1), np.where(lo[:, None], U2, U1); s.fa = np.arctan2((Q * np.cross(U, FL)).sum(1), Q @ FL)      # 0 = hollow of the elbow
        else: s.y0 = y.min(); xa, za = LEG(y); s.fa = np.arctan2(np.abs(x) - xa, z - za); s.th = np.arctan2(x, z)      # 0 = front of the leg, + = outside
    # ---------------------------------------------------------- where a line starts
    def torso(s, th, y): d = np.abs((s.th - th + np.pi) % PI2 - np.pi) * .15 + np.abs(s.cp[:, 1] - y) + 9 * (~s.tor); return int(np.argmin(d))
    def sleeve(s, sd, t, fa): d = np.abs((s.fa - fa + np.pi) % PI2 - np.pi) * .055 + np.abs(s.t - t) + 9 * (s.side != sd) + 9 * (s.ca < .45); return int(np.argmin(d))
    def leg(s, sd, y, fa): d = np.abs((s.fa - fa + np.pi) % PI2 - np.pi) * .075 + np.abs(s.cp[:, 1] - y) + 9 * (s.side != sd); return int(np.argmin(d))
    def near(s, p, n=None): d = np.linalg.norm(s.cp - p, axis=1) + (0 if n is None else .05 * (1 - s.cn @ np.asarray(n, float))); return int(np.argmin(d))
    def limb(s, i, sd, a):      # direction on a limb: a = 0 along it (towards the hand or the foot), 90 degrees round it
        p, n = s.cp[i], s.cn[i]
        if s.part == 'jacket': ax = (U2 if s.t[i] > L1 else U1) * [sd, 1, 1]
        else: ax = np.array([sd * .10, -1., 0]); ax /= np.linalg.norm(ax)
        c = np.cross(ax, n) * sd; return ax * np.cos(np.radians(a)) + c * np.sin(np.radians(a))
    # ---------------------------------------------------------- walk and press
    def fold(s, i, d, L, w, a, turn=0., wob=.10, root=.12, tip=.75, fall=0., flip=None, both=False):
        """line from cloud point i in direction d (or a function of the point number), length L, half width w, height a (metres); turn = bend in degrees per 10 cm, fall = pull of the ground on the direction, both = grows to both sides of i"""
        if both: j = s.path(i, -np.asarray(d, float), L * .5, -turn, wob, fall)[0]; k = s.path(i, d, L * .5, turn, wob, fall); P = np.concatenate([j[::-1][:-1], k[0]]); return s.press(P, w, a, .35, .65, flip)
        P, _ = s.path(i, d, L, turn, wob, fall); return s.press(P, w, a, root, tip, flip)
    def path(s, i, d, L, turn, wob, fall, step=.005):
        p, n = s.cp[i].astype(float), s.cn[i].astype(float); d = np.asarray(d, float); d = unit(d - n * (d @ n)); o = [p.copy()]; w0, w1 = s.r.uniform(0, PI2), s.r.uniform(25, 55)
        for j in range(max(int(L / step), 3)):
            c = np.cross(n, d); b = np.radians(turn) * step / .10 + wob * np.sin(w0 + w1 * j * step) * step / .02; d = d + c * b + np.array([0, -fall * step / .02, 0]); d = unit(d - n * (d @ n)); p = p + d * step; e, k = s.ct.query(p, k=7); k = k[s.cn[k] @ n > .35]
            if not len(k) or e[0] > .016: break
            n = unit(s.cn[k].mean(0)); c = s.cp[k].mean(0); p = p - n * ((p - c) @ n); o.append(p.copy())
        return np.array(o), step
    def press(s, P, w, a, root, tip, flip=None):
        if len(P) < 4: return
        T = unit(np.gradient(P, axis=0)); _, i = s.ct.query(P); N = s.cn[i]; La = np.cross(N, T) * (flip if flip else s.r.choice((-1, 1))); m = len(P); st = np.linalg.norm(np.diff(P, axis=0), axis=1).mean(); b = np.unique(np.concatenate([np.asarray(x, int) for x in s.tree.query_ball_point(P[::2], 2.9 * w + st)])); x = s.p[b]; _, j = cKDTree(P).query(x); r = x - P[j]; u = (r * La[j]).sum(1); v = (r * T[j]).sum(1); h = (r * N[j]).sum(1); ok = (s.n[b] * N[j]).sum(1) > .25; ok &= np.abs(h) < .022; f = np.clip((j + v / st) / (m - 1), -.2, 1.2); ta = ss(f, -.02, root) * ss(1.02 - f, 0, tip); ww = w * (.55 + .45 * np.sin(np.pi * np.clip(f, 0, 1) ** .8)) + 1e-4; u = u / ww; pr = np.exp(-u ** 2) - .62 * np.exp(-((u - 1.45) / .62) ** 2) - .16 * np.exp(-((u + 1.7) / .9) ** 2); h = a * ta * pr * ok; H = s.H[b]; s.H[b] = np.where(np.abs(h) > np.abs(H), h + .40 * H, H + .40 * h)
    def out(s, blur=.8, dark=.42):
        """gradient (pixels) and shade picture"""
        q = s.q; h = np.zeros(q * q, F4); h[s.ix] = s.H; on = s.on; m = on.astype(F4); hole = gaussian_filter(m, blur); h = gaussian_filter(h.reshape(q, q), blur) / np.maximum(hole, .3); gy, gx = np.gradient(h * F4(s.k)); e = gaussian_filter(m, 1.2) > .97; gx[~e] = gy[~e] = 0
        lo = lambda w: gaussian_filter(h * m, w * s.k) / np.maximum(gaussian_filter(m, w * s.k), .05)
        d = (h - lo(.012)) / .0022; d2 = (h - lo(.030)) / .0045; sh = 1 - dark * ss(-d, .05, 1.1) * .62 - dark * ss(-d2, .1, 1.2) * .55 + .05 * ss(d, .2, 1.4); sh[~on] = 1; return gx, gy, sh
def uneven(r, a, b, gap, spread=.55):
    """places from a to b, about gap apart, never even"""
    o, x = [], a + gap * r.uniform(0, .8)
    while x < b: o.append(x); x += gap * np.exp(r.normal(0, spread))
    return o
def jacket(s, amp=1., belt=1., waist=1.0, y1=1.034, y0=.990, loose=1., arm=1., pit=1.):
    r = s.r; U = r.uniform
    if belt:
        for th in uneven(r, -np.pi, np.pi, .235, .5): s.fold(s.torso(th, y1 + U(-.004, .010)), (r.normal(0, .22), 1, 0), float(np.clip(np.exp(r.normal(np.log(.060), .55)), .022, .16)), U(.0060, .0125), belt * amp * U(.0016, .0042), turn=r.normal(0, 30), root=.16, tip=.85)
        for th in uneven(r, -np.pi, np.pi, .30, .5): s.fold(s.torso(th, y0 - U(0, .010)), (r.normal(0, .16), -1, 0), float(np.clip(np.exp(r.normal(np.log(.052), .5)), .022, .11)), U(.0060, .0125), belt * amp * U(.0012, .0032), turn=r.normal(0, 16), root=.16, tip=.85)
        for sd in (1, -1):      # cloth hanging over the belt at the sides
            for th in (1.25, 1.75, 2.2): s.fold(s.torso(sd * (th + r.normal(0, .12)), 1.066 + U(-.008, .012)), (-sd * np.cos(th), .25 * r.normal(), np.sin(th) * -1), U(.05, .10), U(.009, .013), belt * amp * U(.0022, .0036), turn=U(-30, 30), both=True)
    for sd in (1, -1):
        for back in (0, 1):
            A = np.array([sd * .150, 1.262, -.055 if back else .080]); n = (0, 0, -1 if back else 1)
            for an, L in zip((-78, -52, -30, -9, 14, 40), (.06, .10, .15, .13, .10, .055)):
                if r.random() < .14: continue
                an = np.radians(an + r.normal(0, 8)); dr = np.array([-sd * np.cos(an), np.sin(an), 0]); s.fold(s.near(A + dr * U(.004, .030) + [0, U(-.012, .012), 0], n), dr, L * U(.65, 1.25), U(.0062, .0115), pit * amp * U(.0022, .0042), turn=sd * r.normal(-6, 16), root=.18, tip=.85)
        if loose:      # long soft folds: shoulder blade to waist, and from the shoulder over the chest
            for x, y, L, bk in ((.105, 1.330, .20, 1), (.060, 1.300, .17, 1), (.135, 1.250, .13, 1), (.118, 1.215, .12, 0), (.030, 1.200, .10, 0)): s.fold(s.near((sd * (x + r.normal(0, .010)), y + r.normal(0, .012), -.09 if bk else .12), (0, 0, -1 if bk else 1)), (-sd * U(.05, .35), -1, 0), L * U(.75, 1.2), U(.011, .016), loose * amp * U(.0016, .0028), turn=sd * r.normal(0, 14), wob=.16, root=.4, tip=.6)
            s.fold(s.near((sd * .085, 1.425, .02), (0, .8, .5)), (sd * .5, -.4, .8), U(.06, .09), .010, amp * .0016, root=.3)
        # sleeve
        for f0 in uneven(r, -.9, .9, .34): s.fold(s.sleeve(sd, L1 + r.normal(0, .020), f0 * .6), s.limb(s.sleeve(sd, L1, f0 * .6), sd, r.choice((-1, 1)) * U(68, 104)), U(.045, .085), U(.0050, .0085), arm * amp * U(.0030, .0052), turn=r.normal(0, 28), both=True)
        for t0 in uneven(r, L1 - .075, L1 + .075, .021, .35): i = s.sleeve(sd, t0, U(-.8, .8)); g = np.sign(t0 - L1) or 1; s.fold(i, s.limb(i, sd, r.choice((-1, 1)) * (90 + g * U(4, 30))), U(.05, .10), U(.0055, .0090), arm * amp * U(.0026, .0048), turn=g * r.choice((-1, 1)) * U(0, 25), both=True)
        for t0 in (L1 + .012, L1 + .040): i = s.sleeve(sd, t0 + r.normal(0, .005), np.pi + r.normal(0, .3)); s.fold(i, s.limb(i, sd, 90), U(.06, .09), U(.008, .012), arm * amp * U(.0022, .0034), turn=U(15, 45), both=True)
        for f0 in uneven(r, -2.6, 2.6, 1.25): i = s.sleeve(sd, U(.03, L1 - .13), f0); s.fold(i, s.limb(i, sd, r.choice((-1, 1)) * U(18, 46)), U(.09, .17), U(.0085, .0140), arm * amp * U(.0018, .0034), turn=r.normal(0, 14), wob=.15, root=.3, tip=.7)
        for t0 in uneven(r, L1 + .085, L1 + L2 - .030, .026, .4): i = s.sleeve(sd, t0, U(-3.1, 3.1)); s.fold(i, s.limb(i, sd, r.choice((-1, 1)) * U(52, 100)), U(.045, .105), U(.0055, .0095), arm * amp * U(.0022, .0044), turn=r.normal(0, 26), both=True)
def trousers(s, amp=1., wide=0., stack=1., y0=None, knee=1.):
    r = s.r; U = r.uniform; y0 = s.y0 if y0 is None else y0
    for sd in (1, -1):
        for bk in (0, 1):      # crotch: out of the inside seam, up and across
            A = np.array([sd * .012, .795 - .015 * bk, -.075 if bk else .085]); n = (0, 0, -1 if bk else 1)
            for an, L in zip((-48, -24, -4, 15, 34, 54), (.09, .13, .15, .12, .09, .06)):
                if r.random() < .12: continue
                an = np.radians(an + r.normal(0, 7)); dr = np.array([sd * np.cos(an), np.sin(an), 0]); s.fold(s.near(A + dr * U(.012, .034), n), dr, L * U(.65, 1.2), U(.0065, .0115), amp * U(.0024, .0044), turn=sd * r.normal(4, 14), root=.16, tip=.85)
        for y, f, L, a in ((.80, 1.2, .20, 155), (.74, .75, .19, 158), (.67, 1.5, .16, 150), (.70, 2.5, .17, 196), (.64, 3.0, .12, 170)): i = s.leg(sd, y + r.normal(0, .012), f + r.normal(0, .15)); s.fold(i, s.limb(i, sd, (180 - a) * (1 if a < 180 else 1)), L * U(.7, 1.15), U(.010, .016), amp * U(.0018, .0034), turn=r.normal(0, 12), wob=.16, root=.3, tip=.7)      # long ones down the thigh
        i = s.leg(sd, .738, np.pi); s.fold(i, s.limb(i, sd, 92), U(.08, .11), .012, amp * .0030, turn=12, both=True)      # under the seat
        for y in uneven(r, max(.440, y0 + .02), .552, .0185, .35): i = s.leg(sd, y, np.pi + r.normal(0, .45)); s.fold(i, s.limb(i, sd, r.choice((-1, 1)) * U(70, 108)), U(.050, .100), U(.0052, .0088), knee * amp * U(.0028, .0052), turn=r.normal(0, 26), both=True)      # hollow of the knee
        for y, t in ((.462, 32), (.436, 26), (.408, 18), (.562, -30), (.586, -18)):
            if y < y0 + .015: continue
            i = s.leg(sd, y + r.normal(0, .005), r.normal(0, .35)); s.fold(i, s.limb(i, sd, 90), U(.055, .095), U(.0070, .0110), knee * amp * U(.0020, .0036), turn=t * U(.6, 1.3) * sd, both=True)      # round the knee cap
        top = .385
        if y0 < .30:
            for y in uneven(r, y0 + .012, top, .0225, .42): g = 1 - ss((y - y0) / .22); i = s.leg(sd, y, U(-3.1, 3.1)); s.fold(i, s.limb(i, sd, r.choice((-1, 1)) * U(52, 96)), U(.055, .125), U(.0065, .0115), stack * amp * (U(.0018, .0034) + .0022 * g), turn=r.normal(0, 24), both=True)
            for f in uneven(r, -np.pi, np.pi, .55): i = s.leg(sd, y0 + .010, f); s.fold(i, s.limb(i, sd, 180 + r.normal(0, 22)), U(.022, .055), U(.0055, .0085), stack * amp * U(.0022, .0040), root=.1, tip=.85)
def skirt(s, amp=1., y1=1.17):
    """pleats that open downwards"""
    r = s.r; U = r.uniform; P = s.cp
    for th in uneven(r, -np.pi, np.pi, .20, .35): i = int(np.argmin(np.abs((np.arctan2(P[:, 0], P[:, 2]) - th + np.pi) % PI2 - np.pi) * .15 + np.abs(P[:, 1] - y1 - .01 * r.normal()))); s.fold(i, (np.sin(th) * .25, -1, np.cos(th) * .25), U(.40, .95), U(.010, .017), amp * U(.0030, .0060), turn=r.normal(0, 3), wob=.05, root=.05, tip=.25)
# ---------------------------------------------------------- the same places as a woven net of creases
def _hash(i, seed): i = i.astype(np.int64); h = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647 + seed * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return (h ^ (h >> 16)) & 0xffffffff
def vn(p, seed=0):
    """smooth value noise -1..1, one cell per unit"""
    q = np.asarray(p, np.float32); i = np.floor(q); f = q - i; f = f * f * f * (f * (f * 6 - 15) + 10); i = i.astype(np.int64); o = 0.
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1): o = o + (f[..., 0] if x else 1 - f[..., 0]) * (f[..., 1] if y else 1 - f[..., 1]) * (f[..., 2] if z else 1 - f[..., 2]) * (_hash(i + [x, y, z], seed) / F4(0xffffffff) * 2 - 1).astype(F4)
    return o
rg = lambda x, p=2.: np.maximum(1.10 - np.sqrt(x * x + .0121) * 1.45, 0) ** p      # rounded back, wide hollow
gs = lambda x, m, w: np.exp(-((x - m) / w) ** 2)
st = lambda *a: np.stack(np.broadcast_arrays(*a), 1).astype(F4)
def arm_uv(P): 
    t1 = (P - SH) @ U1; t2 = (P - EL) @ U2; q1, q2 = P - SH - t1[:, None] * U1, P - EL - t2[:, None] * U2; d1 = np.linalg.norm(q1, axis=1) + np.maximum(t1 - L1, 0); d2 = np.linalg.norm(q2, axis=1) + np.maximum(-t2, 0); lo = d2 < d1; Q, U = np.where(lo[:, None], q2, q1), np.where(lo[:, None], U2, U1); return np.where(lo, L1 + np.maximum(t2, 0), np.minimum(t1, L1)), np.arctan2((Q * np.cross(U, FL)).sum(1), Q @ FL)
def net(s, amp=1., belt=1., sleeve=1., body=1., pit=1., fine=1., leg=1., stack=1., knee=1., tied=1., y0=None, sd=3, yb=(1.034, .990)):
    p = s.p; x, y, z = p.T; g = np.sign(x) + (x == 0); h = np.zeros(len(p), F4)
    if s.part == 'jacket':
        P = np.stack([np.abs(x), y, z], 1); t, f = arm_uv(P); c, n = np.cos(f), np.sin(f); a = ss(s.arm, .25, .8); w = vn(st(c * 1.3, n * 1.3, t * 8 + 9 * g), sd + 2)
        k = st(t * 21 + .55 * np.sin(f + 1 + g) + .9 * w, c * 1.1 + 4 * g, n * 1.1); e = .38 + 1.05 * gs(t, L1, .070) * (.62 + .38 * c) + .55 * gs(t, L1 + L2 - .045, .045) + .30 * gs(t, 0, .06); h += sleeve * a * e * (.0078 * rg(vn(k, sd + 1)) + .0016 * rg(vn(k * [2.2, 1.4, 1.4], sd + 6)))
        q = f - t * 9 * g; h += sleeve * a * .0066 * gs(t, .17, .10) * rg(vn(st(np.cos(q) * 2.1 + 5 * g, np.sin(q) * 2.1, t * 5 + .5 * w), sd + 20))
        b = 1 - a; th = np.arctan2(x, z - .025); ct, nt = np.cos(th), np.sin(th); fr = z > .011; dx, dy = np.abs(x) - .165, y - 1.268; r = np.hypot(dx, dy); ph = np.arctan2(dy, dx); w = vn(st(ph * 1.2, r * 14, 5 + fr), sd) * .7; k = st(ph * 2.5 + fr * 7.3 + 3 * g + w, r * 6, sd); h += pit * b * gs(r, .078, .064) * (.0082 * rg(vn(k, sd)) + .0016 * rg(vn(k * [2.1, 1.6, 1], sd + 4))) * ss(vn(st(ph * .9 + 2 * fr, g * 3.3, 0), sd + 40), -.55, .25)
        w = vn(p * [6, 9, 6], sd + 7); k = st(ct * 2.6 + .4 * w, nt * 2.6 + .4 * w, y * 3.4); h += body * b * (.55 + .55 * (z < 0)) * ss(1.43 - y, 0, .06) * ss(y, yb[1], yb[0]) * (.0062 * rg(vn(k, sd + 8)) + .0010 * rg(vn(k * [2, 2, 2.4], sd + 9)))
        up = np.where(y > yb[0], np.exp(-np.maximum(y - yb[0], 0) / .040), 0); dn = np.where(y < yb[1], np.exp(-np.maximum(yb[1] - y, 0) / .036), 0); k = st(ct * 5.0 + .3 * w, nt * 5.0 + .3 * w, y * 5); h += belt * b * (.0074 * up + .0056 * dn) * rg(vn(k, sd + 30), 1.6); k = st(y * 24 + .9 * np.sin(2 * th + g) + .9 * w, ct * 1.5, nt * 1.5); h += belt * b * .0078 * gs(y, yb[0] + .040, .032) * (.55 + .45 * (np.abs(nt) > .5)) * rg(vn(k, sd + 31))
    else:
        y0 = s.y0 if y0 is None else y0; ax = np.abs(x); xa, za = LEG(y); f = np.arctan2(ax - xa, z - za); c, n = np.cos(f), np.sin(f); w = vn(st(c * 1.3, n * 1.3, y * 8 + 9 * g), sd + 2)
        r = np.hypot(ax - .010, y - .792); ph = np.arctan2(y - .792, ax - .010); bk = z < 0; k = st(ph * 2.5 + bk * 5.3 + g * 3 + .6 * w, r * 6, sd); h += leg * gs(r, .078, .066) * (.0086 * rg(vn(k, sd)) + .0016 * rg(vn(k * [2.1, 1.7, 1], sd + 4)))
        q = f + y * 6.8; k = st(np.cos(q) * 1.9 + 5 * g, np.sin(q) * 1.9, y * 4.0 + .5 * w); h += leg * gs(y, .665, .115) * (.0076 * rg(vn(k, sd + 20)) + .0010 * rg(vn(k * [2, 2, 1.8], sd + 21)))
        k = st(y * 32 + .8 * np.sin(f + 1 + g) + .8 * w, c * 1.1 + 4 * g, n * 1.1); h += knee * gs(y, .500, .062) * (.56 - .44 * c) * (.0100 * rg(vn(k, sd + 1)) + .0020 * rg(vn(k * [2.1, 1.4, 1.4], sd + 6)))
        k = st(y * 26 - 1.1 * f * f * (np.abs(f) < 1.5) + .6 * w, c * .8 + 4 * g, n * .8); h += knee * (.0072 * gs(y, .420, .030) + .0050 * gs(y, .575, .026)) * ss(c, .1, .8) * rg(vn(k, sd + 12))
        lo = ss(.45 - y, 0, .06) * (.42 + 1.05 * (1 - ss(y - y0, 0, .20))); k = st(y * 24 + .8 * np.sin(f + 2 + g) + 1.1 * w, c * 1.15 + 4 * g, n * 1.15); h += stack * lo * (.0084 * rg(vn(k, sd + 13)) + .0016 * rg(vn(k * [2.2, 1.4, 1.4], sd + 14)))
        if tied: h += tied * .0040 * np.exp(-np.maximum(y - y0 - .006, 0) / .024) * rg(vn(st(c * 3.6 + 5 * g, n * 3.6, y * 7), sd + 16), 1.6)
    q = p * [1, .9, 1] + vn(p * 14, sd + 10)[:, None] * .010; h += fine * (.0008 * rg(vn(q * 34, sd + 11), 1.7) + .0003 * rg(vn(q * 76, sd + 12), 1.5)); s.H = s.H + F4(amp) * (h - np.median(h)).astype(F4)
def leather(s, amp=1., sd=3):
    """walking folds across the instep and round the ankle"""
    x, y, z = s.p.T; g = np.sign(x) + (x == 0); w = vn(s.p * 30, sd); sole = ss(y, .020, .034); a = z - .085 - .55 * (y - .05); h = sole * gs(a, .035, .030) * ss(y, .035, .055) * .0030 * rg(vn(st(a * 105 + .8 * w, x * 14 + 5 * g, 0), sd + 1)); h += sole * gs(y, .135, .038) * .0034 * rg(vn(st(y * 72 + 8 * np.abs(z) + .9 * w, x * 10 + 4 * g, z * 10), sd + 2)); h += .0004 * rg(vn(s.p * 120, sd + 3)); s.H = s.H + F4(amp) * (h - np.median(h)).astype(F4)
def quilt(s, gap=.041, high=.0068, seed=4):
    """padded cloth: seams run down each cut piece, never quite straight nor even; the cotton between them has gathered in lumps and is pressed flat where the body bends and rubs -> 0..1 how near a seam (for the colour)"""
    from scipy.ndimage import label
    q = s.q; L, k = label(s.on); L = L.ravel()[s.ix]; Y, X = np.unravel_index(s.ix, (q, q)); X, Y = X / s.k, Y / s.k; r = np.random.default_rng(seed); d = np.full(len(X), 9.); half = np.full(len(X), .02); lid = np.zeros(len(X)); x, y, z = s.p.T
    for i in range(1, k + 1):
        m = L == i
        if m.sum() < 1500: continue
        a, b = X[m].min(), X[m].max(); c = [a - gap * r.uniform(.2, .8)]
        while c[-1] < b + gap: c.append(c[-1] + gap * float(np.clip(1 + r.normal(0, .17), .62, 1.42)))
        c = np.array(c); wob = .0034 * vn(st(Y[m] * 5 + 11 * i, X[m] * 4, 0), seed) + .0011 * vn(st(Y[m] * 26 + 7 * i, X[m] * 9, 0), seed + 1); u = X[m] + wob; j = np.clip(np.searchsorted(c, u), 1, len(c) - 1); lo, hi = c[j - 1], c[j]; d[m] = np.minimum(u - lo, hi - u); half[m] = (hi - lo) / 2; lid[m] = np.where(u - lo < hi - u, j - 1, j) + 40 * i; wide = m.copy()
    t = np.clip(d / half, 0, 1); lump = np.clip(.62 + .85 * vn(st(X * 17 + lid * 3.1, Y * 13, L * 1.7), seed + 2) + .25 * vn(s.p * 40, seed + 3), .18, 1.35); flat = np.ones(len(X))
    if s.part == 'jacket': P = np.stack([np.abs(x), y, z], 1); tt, f = arm_uv(P); arm = ss(s.arm, .25, .8); flat -= .55 * arm * gs(tt, L1, .055) + .60 * (1 - arm) * gs(y, 1.012, .030)
    else: ax = np.abs(x); xa, za = LEG(y); flat -= .50 * gs(y, .485, .055) * ss(z - za, 0, .04) + .45 * (z < 0) * gs(y, .80, .07)
    h = high * lump * flat * (1 - (1 - t) ** 2.4) ** .62; h += .0021 * np.exp(-(d / .0085) ** 2) * vn(st(lid * 5.3, Y * 125, 0), seed + 5) * flat; h -= .0012 * np.exp(-(d / .0016) ** 2); s.H = s.H + (h - np.median(h)).astype(F4); s.seam = np.exp(-(d / .0021) ** 2) * (.72 + .28 * np.sign(np.sin(Y * 2 * np.pi / .0062))); s.lump = lump * flat * t; return s.seam
def skirt_net(s, amp=1., y1=1.17, n=3.6, sd=3):
    x, y, z = s.p.T; th = np.arctan2(x, z); w = vn(s.p * 5, sd); d = ss(y1 - y, 0, .55); k = st(np.cos(th) * n + .25 * w, np.sin(th) * n + .25 * w, y * 1.1); h = (.0030 + .0100 * d) * rg(vn(k, sd + 1), 1.4) + (.0016 + .003 * d) * rg(vn(k * [2.1, 2.1, 2], sd + 2)); q = s.p + vn(s.p * 14, sd + 10)[:, None] * .010; h += .0009 * rg(vn(q * 36, sd + 11), 1.7); s.H = s.H + F4(amp) * (h - np.median(h)).astype(F4)
def soil(s, amp=1., mud=1., sweat=1., ridge=1.):
    """where cloth gets faded, greasy, sweaty and muddy -> colour factors (one row per texel of s.ix): places that mean something, no camouflage spots"""
    p, n = s.p, s.n; x, y, z = p.T; g = np.sign(x) + (x == 0); o = np.ones((len(p), 3), F4); wv = vn(p * 9 + 40, 1); w2 = vn(p * 27 + 7, 2); w3 = vn(p * 75, 3)
    def tint(k, c): k = np.clip(k * amp, 0, 1)[:, None]; o[:] = o * (1 - k + k * np.asarray(c, F4))
    o *= (1 + .035 * wv + .030 * w2 + .030 * w3)[:, None]; tint(ss(n[:, 1], .25, .95) * (.75 + .5 * w2), (1.10, 1.09, 1.05)); tint(ss(-n[:, 1], .1, .8) * .7, (.88, .87, .86))
    if s.part == 'jacket':
        P = np.stack([np.abs(x), y, z], 1); t, f = arm_uv(P); a = ss(s.arm, .25, .8); b = 1 - a; c = np.cos(f)
        tint(a * gs(t, L1 + .005, .055) * ss(-c, .1, .9) * (.75 + .6 * w2), (.86, .82, .74)); tint(a * gs(t, L1 + .002, .022) * ss(-c, .5, 1.) * (.8 + .8 * w3), (1.22, 1.20, 1.14)); tint(a * ss(t, L1 + L2 - .10, L1 + L2 - .015) * (.75 + .5 * w2 + .3 * w3), (.76, .73, .67)); tint(a * ss(t, L1 + .03, L1 + L2 - .06) * ss(-n[:, 1], -.2, .8) * (.6 + .5 * wv), (.88, .86, .81))
        r = np.hypot(np.abs(x) - .150, (y - 1.240) * .8); tint(sweat * gs(r, .0, .062) * (.8 + .5 * w2), (.76, .76, .77)); tint(sweat * b * (z < 0) * gs(x, 0, .055 + .02 * wv) * ss(y, 1.12, 1.24) * ss(1.43 - y, 0, .05) * .7, (.80, .80, .81))
        tint(b * ss(y, 1.415, 1.450) * gs(np.abs(x), .0, .085) * (.8 + .4 * w3), (.80, .77, .71)); tint(b * (z > 0) * gs(x, 0, .030) * (.45 + .4 * w2), (.86, .84, .79)); tint(b * ss(1.0 - y, .02, .13) * (.55 + .5 * w2), (.86, .83, .77)); tint(b * (z > 0) * gs(y, 1.13, .10) * (.35 + .4 * wv), (.90, .88, .83))
    elif s.part == 'trousers':
        ax = np.abs(x); xa, za = LEG(y); f = np.arctan2(ax - xa, z - za); c = np.cos(f); u = gs(y, .478, .058) * ss(c, .15, .95); tint(u * (.85 + .6 * w2 + .3 * w3), (.72, .67, .58)); tint(gs(y, .482, .030) * ss(c, .55, 1.) * (.5 + 1.1 * w3), (1.28, 1.24, 1.14)); tint(ss(c, .2, .9) * gs(y, .66, .10) * (.55 + .5 * wv), (.86, .83, .77)); tint((z < 0) * gs(y, .81, .075) * (.75 + .5 * w2), (.80, .77, .71)); tint(gs(ax - xa, .085, .03) * gs(y, .86, .05) * .7, (.82, .80, .74))
        k = ss(.46 - y + .10 * wv + .05 * w2, 0, .34); tint(mud * k * (.75 + .3 * w2), (.86, .76, .61)); sp = .6 * vn(p * [88, 70, 88] + 3, 9) + .5 * vn(p * [210, 170, 210], 12); tint(mud * ss(sp, .46 - .34 * k, .78 - .34 * k) * ss(.60 - y, 0, .30) * .55, (.74, .64, .50))
    elif s.part == 'boots':
        o[:] = o * np.array([.86, .84, .84], F4); tint(ss(vn(p * 60, 5), .15, .7) * .7, (.80, .80, .82)); tint(ss(.075 - y + .02 * wv, 0, .055) * (.75 + .5 * w2) * mud, (1.10, 1.28, 1.52)); tint(ss(z, .165, .215) * ss(y, .012, .03) * (.35 + .9 * np.maximum(w3, 0)) , (1.35, 1.40, 1.50)); tint(ss(w3 * .6 + w2 * .5, .42, .75) * .6, (1.30, 1.36, 1.44)); tint(ss(y, .20, .28) * .5, (.86, .85, .84))
    else: k = ss(.55 - y + .10 * wv, 0, .40); tint(mud * k * (.7 + .3 * w2), (.84, .77, .66)); tint(gs(y, .95, .12) * (z > 0) * (.4 + .4 * wv), (.88, .86, .82))
    if hasattr(s, 'seam'): tint(s.seam * .8, (.60, .57, .52)); tint(ss(s.lump, .55, 1.15) * .6, (1.12, 1.11, 1.07)); tint(ss(vn(p * [22, 16, 22], 77), .30, .75) * .55, (.84, .80, .73))
    q = s.q; h = np.zeros(q * q, F4); h[s.ix] = s.H; h = h.reshape(q, q); m = s.on.astype(F4); lo = gaussian_filter(h * m, .010 * s.k) / np.maximum(gaussian_filter(m, .010 * s.k), .05); d = ((h - lo) / .0022).ravel()[s.ix]; tint(ridge * ss(d, .45, 1.8) * (.50 + .6 * w3), (1.11, 1.10, 1.07)); R = np.ones((q * q, 3), F4); R[s.ix] = o; return R.reshape(q, q, 3)
FOLDS = dict(jacket=jacket, trousers=trousers, skirt=skirt)
