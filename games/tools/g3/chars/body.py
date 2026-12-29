"""Garments, hats and gear for the companions (5 heads tall), fitted by themselves to any body of tools/human.
b = Body('dalgu', 'man', sk=dict(...), hd=dict(...), face=dict(...));  b.coat(...); b.sleeves(...); b.trousers(...); ...  b.finish()
Heights are written as t: 0 = hip joint line (pelvis), 1 = base of the neck.  Colours: any hex, shadow and light tones are made from it."""
from hero_paint import *
import sys, os
INK = hexc('#231a26'); VIO = hexc('#3b2f58')
def tones(c, d=.50, l=.22):
    c = hexc(c) if isinstance(c, str) else np.asarray(c, float); return c, c * d * .80 + VIO * .20 * (1 - d) + c * .06, c + (np.array([1., .97, .88]) - c) * l
def bx(X, Y, cx, cy, hw, hh, r=.004): qx, qy = np.abs(X - cx) - hw + r, np.abs(Y - cy) - hh + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def ci(X, Y, cx, cy, r): return np.hypot(X - cx, Y - cy) - r
def fk(d, aa): return np.clip(-d / aa + .5, 0, 1)
def lk(d, w, aa): return np.clip((w / 2 - np.abs(d)) / aa + .5, 0, 1)
ARMS = ('lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')
class Body:
    def __init__(s, name, base='man', sk=None, hd=None, face=None, size=1024, lod=1, line=1.):
        s.name = name; s.sk = Sk(base, **{**dict(S=1., legs=.87, trunk=1., neck=.88, shoulder=1.04, arms=1., hands=1.28, head=1.52, feet=1.24), **(sk or {})}); s.H = Head(s.sk, lod=lod, **(hd or {})); s.face = Face(**(face or {})); s.a = Asm(s.sk, name, size); s.meas(); s.skin = s.face.o['skin']; s.shade = s.face.o['shade']; s.col = {}
    # ------------------------------------------------ measuring
    def meas(s):
        sk = s.sk; v, W = sk.bv[sk.br], sk.bW[sk.br]; tor = W[:, [i for i, n in enumerate(NAMES) if n.startswith(('pelvis', 'spine', 'neck', 'clavicle', 'thigh'))]].sum(1) > .55; s.P, s.N = sk.p('pelvis')[1], sk.p('neck_01')[1]; s.h = s.N - s.P; s.sx, s.sy = sk.p('upperarm_l')[:2]; R = []
        for y in np.arange(sk.p('calf_l')[1] + .05, s.sy - .01, .02):
            q = v[tor & (np.abs(v[:, 1] - y) < .018)]
            if len(q) > 20: R.append((y, np.quantile(np.abs(q[:, 0]), .985), q[:, 2].min(), q[:, 2].max()))
        R = np.array(R); k = np.array([.25, .5, .25]); Q = np.pad(R, ((1, 1), (0, 0)), mode='edge'); R[:, 1:] = Q[:-2, 1:] * k[0] + Q[1:-1, 1:] * k[1] + Q[2:, 1:] * k[2]; s.bt = R
    def Y(s, t): return s.P + np.asarray(t, float) * s.h
    def T(s, y): return (np.asarray(y, float) - s.P) / s.h
    def ring(s, y, ox, of, ob): x, z0, z1 = pch(s.bt[:, 0], s.bt[:, 1:], np.clip(y, s.bt[0, 0], s.bt[-1, 0])); zc = (z0 + z1) / 2; return x + ox, z1 - zc + of, zc - z0 + ob, zc
    # ------------------------------------------------ upper body
    def coat(s, name, rows, col, C=18, dens=1., fx=None, folds=True, neck=.064, top=.030, shoulder=1., W=None, slim=1., **m):
        """closed jacket. rows [(t, beside, front, back)] = room between body and cloth in metres, from the hem to the chest; the shoulders follow by themselves"""
        k = s.sk.k['trunk']; R = [(float(s.Y(t)), *s.ring(float(s.Y(t)), ox, of, ob), 2.25) for t, ox, of, ob in rows]; y0 = s.sy - .080 * k; r0 = s.ring(y0, *rows[-1][1:]); nz = s.sk.p('neck_01')[2] + .004; sh = s.sx * shoulder
        R = [r for r in R if r[0] < y0 - .02]
        for y, x, u in ((y0, r0[0], 0.), (s.sy - .030 * k, sh * .95, .16), (s.sy + .010 * k, sh * .93, .36), (s.sy + .042 * k, sh * .76, .60), (s.sy + .066 * k, sh * .55, .80), (s.sy + .084 * k, sh * .41, .92), (s.N + top, neck, 1.)): R.append((float(y), float(x), float(mix(r0[1], neck, u ** 1.35)), float(mix(r0[2], neck * 1.02, u ** 1.5)), float(mix(r0[3], nz, u)), float(mix(2.3, 2.05, u))))
        R.sort(); tb = Tube(R); y = np.array([r[0] for r in R]); th = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; G_ = tb.at(th[None], y[:, None]); W = W or (lambda v: s.sk.wt(v, 10, drop=ARMS + ('head',))); p = P_(name, G_, W, 'cloth', True, dens, col=col, fx=fx, folds=TF if folds is True else (folds or ()), fw=(.001, .012, .002), **m); s.a.add(p); s.top = tb if not hasattr(s, 'top') or m.get('main', True) else s.top; return p
    def on(s, deg, y, off=0., tb=None):
        """points on the jacket: (degrees from the front, + = his left; height in metres) -> point, normal"""
        tb = tb or s.top; th = np.radians(deg); e = 1e-3; f = lambda a, b: tb.at(a, b, off); p = f(th, y); n = unit(np.cross(f(th + e, y) - f(th - e, y), f(th, y + e) - f(th, y - e))); return p, (-n if n @ (p - np.array([0, y, 0])) < 0 else n)
    def band(s, name, pts, w, h, col, off=.004, n=14, C=4, paint='cloth', dens=.9, W=None, tb=None, taper=None, cap=True, **m):
        """strap or strip lying on the jacket. pts [(deg, t)]"""
        q = [s.on(d, float(s.Y(t)), off + h / 2, tb) for d, t in pts]; p = strip(s.sk, name, np.array([x[0] for x in q]), np.array([x[1] for x in q]), w, h, W or s.wbody, paint, dens, n, C, taper, cap); p.meta.update(col=col, **m); s.a.add(p); return p
    def wbody(s, v): return s.sk.wt(v, 10, drop=ARMS + ('thigh', 'calf', 'head', 'upperarm'))
    def belt(s, t=.20, w=.050, th=.010, col='#8a7a50', C=16, name='belt', buckle='#b9a26a', off=.004, tilt=0., **m):
        y = s.Y(t); a = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; G_ = np.array([s.top.at(a, y + dy * w + np.cos(a) * tilt, off + o) for dy, o in ((-.5, -.012), (-.5, th), (.5, th), (.5, -.012))]); W = lambda v: s.sk.wt(v, 12, keep=('pelvis', 'spine')); return s.a.add(P_(name, G_, W, 'cloth', True, .9, col=col, buckle=buckle, fx=s.f_belt, br=.03, **m))
    def standcollar(s, col, h=.046, r=.066, r2=.061, open_=0., white=None, C=14, name='collar', fx=None):
        nz = s.sk.p('neck_01')[2] + .006; y = s.N + .022; a = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; R = lambda rr, yy, k=1.: np.stack([np.sin(a) * rr, yy - np.cos(a) * .012 + 0 * a, nz + np.cos(a) * rr * 1.04 + (yy - y) * .15], 1); G_ = np.array([R(r + .004, y - .012), R(r + .002, y + h * .5), R(r2 + .003, y + h), R(r2 - .003, y + h - .001), R(r2 - .004, y + h * .55)]); return s.a.add(P_(name, G_, lambda v: s.sk.wt(v, 8, keep=('spine', 'neck', 'clavicle')), 'cloth', True, 1., col=col, fx=fx or s.f_stand, white=white))
    def shirtcollar(s, col, w=.050, C=16, r=.064, point=.036, name='collar', open_=16., stand=.030, fx=None, W=None):
        """turned-down collar with two points, open in front"""
        nz = s.sk.p('neck_01')[2] + .006; y = s.N + .026; a = np.radians(np.r_[np.linspace(open_, 180, C // 2 + 1)[:-1], np.linspace(180, 360 - open_, C // 2 + 1)]); d = np.degrees(np.minimum(a, 2 * np.pi - a)); pt = np.exp(-((d - open_ * 1.5) / 24) ** 2); R = lambda rr, dy: np.stack([np.sin(a) * rr, y + dy - np.cos(a) * .016, nz + np.cos(a) * rr * 1.05], 1); G_ = np.array([R(r - .006, stand * .4), R(r - .003, stand), R(r + .004, stand + .004), R(r + .016 + .006 * pt, stand * .35 - .004), R(r + .5 * w + .5 * point * pt, -w * .28 - point * pt)])
        low = G_[-1]; out = unit((low - [0, y, nz]) * [1, 0, 1]);
        for k in range(len(low)): th = np.arctan2(low[k, 0], low[k, 2] - nz); p = s.top.at(th, low[k, 1], .007); low[k] = [p[0] * .55 + low[k, 0] * .45, low[k, 1], p[2] * .75 + low[k, 2] * .25] if d[k] < 70 else p
        return s.a.add(P_(name, G_, W or (lambda v: s.sk.wt(v, 8, keep=('spine', 'neck', 'clavicle'))), 'cloth', False, 1.1, auto=np.array([0, y - .03, nz]), col=col, fx=fx or s.f_shirtcol))
    def git(s, col, white='#f3eee3', w=.050, low=.42):
        """crossing collar of the jeogori: his left side lies on top"""
        for nm, g, off in (('R', -1, .003), ('L', 1, .009)):
            K_ = [(180 * g, 1.065), (140 * g, 1.065), (100 * g, 1.050), (66 * g, 1.00), (42 * g, .90), (22 * g, .78), (2 * g, .64), (-20 * g, low + .06), (-36 * g, low)]; s.band('git' + nm, K_, w, .012, col, off, 16, 4, dens=1.1, fx=s.f_git, white=white)
    # ------------------------------------------------ arms and legs
    def sleeves(s, col, r=1., end=1.88, cuff=1., C=11, dens=1., fx=None, folds=True, puff=0., drop=.0, name='sleeve', start=-.36, roll=0., **m):
        """r = room, end = position of the hem (1 elbow, 2 wrist)"""
        K_ = s.sk.k['arms'] * r; T_ = [(-.36, .030, .060, .050), (-.14, .046, .076, .064), (.05, .053, .078, .068), (.34, .053, .064 + drop * .4, .060), (.66, .051 + puff, .060 + puff + drop * .7, .056 + puff), (.96, .050 + puff, .062 + puff + drop, .054 + puff), (1.12, .049 + puff * .8, .060 + puff * .9 + drop, .052 + puff * .8), (1.42, .044 + puff * .7, .052 + puff * .8 + drop, .047 + puff * .7), (1.70, .040 + puff * .4, .044 + puff * .5 + drop * .7, .042 + puff * .4), (1.88, .036, .040 + drop * .5, .038)]
        R = [(u, a * K_, b_ * K_, c * K_, 0.) for u, a, b_, c in T_ if u < end - .05]; q = pch([x[0] for x in T_], [x[1:] for x in T_], [end])[0] * K_ * (cuff if not roll else 1.); R += [(end - .03, *(q * (1.04 + roll)), 0.), (end, *(q * (1.04 + roll)), 0.), (end + .002, *(q * .80), 0.)]; G_, path, T, D, N = sleeve(s.sk, name, R, C); G_[-1] -= T[-1] * .030; S, E, H = arm_path(s.sk); W = lambda v: s.sk.along(v, ['clavicle_l', 'upperarm_twist_01_l', 'upperarm_l', 'lowerarm_l', 'lowerarm_twist_01_l'], [S - unit(E - S) * .12, S - unit(E - S) * .02, mix(S, E, .45), E, mix(E, H, .45), H], .045); p = s.a.add(P_(name + '_l', G_, W, 'cloth', True, dens, auto=path, col=col, folds=SF if folds is True else (folds or ()), fw=(.001, .012, .002), fx=fx or s.f_sleeve, dark_end=.030, **m)); s.a.add(p.mirror(name + '_r', s.sk)); return p
    def forearms(s, k=1.):
        R = [(.90, .036, .040, .037, 0), (1.10, .038, .043, .040, 0), (1.32, .037, .044, .040, 0), (1.60, .031, .034, .033, 0), (1.90, .026, .027, .030, 0), (2.02, .025, .026, .031, 0)]; R = [(u, a * k, b_ * k, c * k, 0.) for u, a, b_, c, _ in R]; G_, path, T, D, N = sleeve(s.sk, 'fa', R, 9); S, E, H = arm_path(s.sk); W = lambda v: s.sk.along(v, ['upperarm_l', 'lowerarm_l', 'lowerarm_twist_01_l'], [S, E, mix(E, H, .45), H], .045); p = s.a.add(P_('farm_l', G_, W, 'skin', True, .8, auto=path)); s.a.add(p.mirror('farm_r', s.sk))
    def hands(s, level='mid', dens=1.1):
        sk = s.sk; m = people.mesh('man_kr' if s.sk.body.startswith('man') else s.sk.body, level, parts=('hands',)); v = sk.bv[m['src']]; f = v[:, 0] > 0; tr = m['tri'][f[m['tri']].all(1)]; u, inv = np.unique(tr, return_inverse=True); v = v[u]; W = pad(sk.bW[m['src']][u], sk.nb); uv = m['uv'][u]; lo, hi = uv.min(0), uv.max(0); st = (uv - lo) / (hi - lo); i3 = inv.reshape(-1, 3); k = np.linalg.norm(v[i3[:, 0]] - v[i3[:, 1]], axis=1).sum() / np.linalg.norm(uv[i3[:, 0]] - uv[i3[:, 1]], axis=1).sum(); L = Part('hand_l', v, i3, st, tuple((hi - lo) * k), W, 'hand', dens).islands(); s.a.add(L, L.mirror('hand_r', sk))
    def trousers(s, col, r=1., end=1.60, bag=0., C=11, fx=None, folds=True, dens=.85, gather=0., name='leg', **m):
        """end 1 = knee, 2 = ankle. bag = extra room at the knee and calf"""
        A, B_, C_ = leg_axis(s.sk); k = s.sk.k['legs'] / .87 * r; T_ = [(-.10, .070, .084, .086, 0), (.06, .080, .094, .094, 0), (.30, .082, .092 + bag * .4, .094 + bag * .4, 0), (.60, .076 + bag * .6, .084 + bag * .7, .084 + bag * .6, .002), (.92, .070 + bag, .079 + bag, .076 + bag, .004), (1.12, .066 + bag, .072 + bag, .076 + bag, 0), (1.36, .063 + bag, .064 + bag, .076 + bag, -.004), (1.60, .058 + bag * .8, .058 + bag * .8, .068 + bag * .8, -.004), (1.80, .054 + bag * .4, .056 + bag * .4, .060 + bag * .4, -.002), (1.97, .054, .058, .058, 0)]
        T2 = [t for t in T_ if t[0] < end - .04]; q = pch([x[0] for x in T_], [x[1:] for x in T_], [end])[0]; T2 += [(end, *q), (end + .006, *(q[:3] * (.80 if not gather else gather)), q[3])]; T2 = [(u, a * k, b_ * k, c * k, z) for u, a, b_, c, z in T2]; G_, path, X, Z = limb_rings(A, B_, C_, T2, C); G_[0, :, 0] = np.maximum(G_[0, :, 0], -.008); G_[1, :, 0] = np.maximum(G_[1, :, 0], .003); W = lambda v: s.sk.along(v, ['pelvis', 'thigh_l', 'calf_l'], [A + [0, .2, 0], A + [0, .02, 0], B_, C_], .070); p = s.a.add(P_(name + '_l', G_, W, 'cloth', True, dens, auto=path, col=col, folds=LF if folds is True else (folds or ()), fw=(.001, .014, .003), fx=fx, **m)); s.a.add(p.mirror(name + '_r', s.sk)); return p
    def shaft(s, col, a=1.46, b_=1.98, r=1., C=10, name='shaft', fx=None, roll=0., dens=.8, folds=(), **m):
        """boot leg, legging or puttee between two positions of the lower leg"""
        A, B_, C_ = leg_axis(s.sk); k = s.sk.k['legs'] / .87 * r; T_ = [(1.30, .064, .065, .078, -.006), (1.50, .061, .062, .074, -.006), (1.70, .054, .056, .063, -.004), (1.86, .050, .055, .056, 0), (2.0, .050, .060, .056, .004)]; u = np.r_[a, np.linspace(a + .02, b_, 5)]; q = pch([x[0] for x in T_], [x[1:] for x in T_], u); q[:, :3] *= k; q[0, :3] *= .86; q[1:3, :3] *= 1 + roll; T2 = [(x, *y) for x, y in zip(u, q)]; G_, path, _, _ = limb_rings(A, B_, C_, T2, C); W = lambda v: s.sk.along(v, ['calf_l', 'foot_l'], [B_, C_ + [0, .015, 0], C_ - [0, .2, 0]], .03); p = s.a.add(P_(name + '_l', G_, W, 'cloth', True, dens, auto=path, col=col, fx=fx, folds=folds, br=.03, **m)); s.a.add(p.mirror(name + '_r', s.sk)); return p
    def shoes(s, col, kind='boot', C=9, name='shoe', dens=.8, high=1., sole=.020, **m):
        sk = s.sk; an, ba = sk.p('foot_l'), sk.p('ball_l'); ax = unit((ba - an) * [1, 0, 1]); sd = np.array([ax[2], 0, -ax[0]]); o = an * [1, 0, 1]; k = sk.k['feet']; h = {'boot': 1., 'shoe': .86, 'straw': .86}[kind]
        R = [(-.074, .030, .085 * h), (-.058, .041, .098 * h), (-.02, .044, .104 * h), (.03, .044, .096 * h), (.07, .047, .076 * h), (.11, .052, .062 * h), (.15, .053, .054), (.183, .043, .049), (.204, .022, .038)]; pw = 2.8; th = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; sn, cs = np.sin(th), np.cos(th); e = 2 / pw
        G_ = np.array([o + np.outer(np.full(C, z * k), ax) + np.outer(np.sign(sn) * np.abs(sn) ** e * w * k, sd) + np.outer(y1 * k / 2 + np.sign(cs) * np.abs(cs) ** e * y1 * k / 2, [0, 1, 0]) for z, w, y1 in R]); cen = G_.mean(1); G_ = np.concatenate([np.repeat(cen[:1, None], C, 1), G_, np.repeat(cen[-1:, None], C, 1)]); W = lambda v: sk.along(v, ['foot_l', 'ball_l'], [an * [1, 0, 1], ba * [1, 0, 1], ba * [1, 0, 1] + ax * .2], .025); p = s.a.add(P_(name + '_l', G_, W, 'shoe', True, dens, auto=np.r_[cen[:1], cen, cen[-1:]], col=col, kind=kind, frame=(o, ax, k), sole=sole, **m)); s.a.add(p.mirror(name + '_r', sk)); return p
    def tails(s, T, top, hem, col, lin, ch=((24, 72), (108, 156)), yk=None, C=(7, 8), rows=9, front=(3., 16.), side=(88., 84., 82., 86.), back=(184., 172.), fold=.016, thick=.012, name='tail', stiff=((.30, .16, .10), (.24, .12, .07)), g=.95, wind=.5, damp=.90, fur=None, fx=None, dens=1., top_a=None, **m):
        """long coat or robe below the belt: four panels on eight spring chains (sk<side>_<a..d>). T = Tube table of the open skirt (y, half width, front, back, centre z, power),
        top = height of the seam under the belt, hem = height of the hem at 0, 85, 140 and 180 degrees, fur = (height, colour) of a trimmed hem"""
        sk = s.sk; tb = Tube(sorted(T)); yk = yk or tuple(top + (min(hem) - top) * k for k in (.055, .33, .66, .98)); hy = lambda deg: pch([0, 85, 140, 180], hem, np.clip(deg, 0, 180))
        for sd, q in (('L', 1), ('R', -1)):
            for k, a in enumerate(ch[0] + ch[1]): th = np.radians(a) * q; sk.chain(f'sk{sd}_{"abcd"[k]}', 'pelvis', [tb.at(th, y, -.004) for y in yk], x=np.cross([0, 1, 0], [np.sin(th), 0, np.cos(th)]), kind='skirt', stiff=list(stiff[k > 1]), damp=damp, g=g, wind=wind, r=.030, legs=True, **({} if top_a is None else dict(max=top_a[k])))      # top_a: furthest swing of the four chains in radians (a heavy coat stays lower)
        def W(v, th, c, k):
            w = np.zeros((len(v), sk.nb)); f = np.clip((np.abs(np.degrees(th)) - c[0]) / (c[1] - c[0]), 0, 1); f = f * f * (3 - 2 * f); y = v[:, 1]; yy = np.interp(-y, [-q for q in yk], [0, 1, 2, 3]); p = 1 - ss(yk[0] + .035, yk[0] - .05, y); seg = np.stack([1 - ss(.72, 1.28, yy), ss(.72, 1.28, yy) * (1 - ss(1.72, 2.28, yy)), ss(1.72, 2.28, yy)], 1); w[:, 1] = p
            for q, ff in zip(k, (1 - f, f)):
                for j in range(3): w[:, sk.i(f'skL_{q}{j+1}')] += (1 - p) * ff * seg[:, j]
            return w
        r = np.linspace(0, 1, rows); out = []
        for nm, c, k, n, e0, e1, wv in (('f', ch[0], 'ab', C[0], front, side[:2], (7.2, .9)), ('b', ch[1], 'cd', C[1], side[2:], back, (6.6, 2.6))):
            u = np.linspace(0, 1, n); T_, U = np.meshgrid(r, u, indexing='ij'); th = np.radians(mix(mix(e0[0], e0[1], T_ ** .8), mix(e1[0], e1[1], T_), U)); h = hy(np.degrees(th)); y = mix(top, h, T_ ** .97); pl = lambda t_, a: np.cos(a * wv[0] + wv[1]) * ss(.10, 1., t_) * fold; G_ = tb.at(th, y, pl(T_, th)); tr = th[::-1].ravel()
            ps = shell(name + nm + 'L', sk, G_[::-1], lambda v, tr=tr, c=c, k=k: W(v, tr, c, k), 'cloth', 'cloth', thick, dens, .30)
            for i, p in enumerate(ps): p.meta.update(col=col if i == 0 else lin, fx=fx if i == 0 else None, panel=nm, lining=i > 0, **m)
            if fur:
                fh, fc = fur; tl = th[-1]; hl = h[-1]; zz = (np.arange(n) % 2) * .012; F = np.array([tb.at(tl, hl + dy + zz * zk, pl(1., tl) + o) for dy, o, zk in ((fh, -.002, 1), (fh * .93, .014, 1), (fh * .50, .024, 0), (fh * .10, .024, -1), (-.012, .010, -1), (-.004, -.014, -1))]); fr = np.tile(tl, 6); ps = list(ps) + [P_(name + nm + 'furL', F[::-1], lambda v, fr=fr, c=c, k=k: W(v, fr, c, k), 'fur', False, dens, auto=np.array([0, float(np.mean(hl)) + fh * .3, 0]), col=fc, tuft=(.036, .046))]
            for p in ps: out += [s.a.add(p), s.a.add(p.mirror(p.name.replace('L', 'R', 1), sk))]
        s.tail = tb; return out
    # ------------------------------------------------ head
    def head(s, dens=2.1, neck=.054, ears=True, cap=.030, hl=None, hair='hair', rows=(0, .14, .42, .72, 1.)):
        s.a.add(*s.H.parts(dens, ears)); n = s.H.neck(neck); s.a.add(n)
        if cap: s.a.add(s.H.cap(cap, hl, rows=rows, paint=hair, dens=.8))
    def hat(s, name, rows, paint='cloth', C=16, tilt=0., fx=None, dens=1., z0=0., deg=None, W=None, **m):
        """rings round the head: rows [(height, beside, front, back)] in head units; tilt lifts the front"""
        th = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; R = []
        for r in rows: y, a, f, bk = r[:4]; p = r[4] if len(r) > 4 else 2.15; e = 2 / p; sn, cs = np.sin(th), np.cos(th); z = np.sign(cs) * np.abs(cs) ** e * np.where(cs > 0, f, bk) + z0; R.append(np.stack([np.sign(sn) * np.abs(sn) ** e * a, y + tilt * z + (r[5](th) if len(r) > 5 else 0), z], 1))
        return s.a.add(P_(name, s.H.world(np.array(R)), W or (lambda v: s.sk.one(v, 'head')), paint, True, dens, fx=fx, **m))
    def visor(s, col, y=.70, r=(.345, .372), out=.17, span=62, drop=.055, n=9, name='visor', tilt=0., fx=None):
        a = np.radians(np.linspace(-span, span, n)); e = np.cos(np.linspace(-np.pi / 2, np.pi / 2, n)) ** .6; R = []
        for o, dy in ((0, .010), (1, 0), (1., -.012), (0, -.012)): R.append(np.stack([np.sin(a) * (r[0] + out * .55 * o * e), y + dy - drop * o * e + tilt * r[1], np.cos(a) * (r[1] + out * o * e)], 1))
        G_ = np.array(R); return s.a.add(P_(name, s.H.world(G_), lambda v: s.sk.one(v, 'head'), 'cloth', False, .8, auto=s.H.world(np.array([0, y - .0, .30])), col=col, fx=fx, br=.02))
    def locks(s, L, name='lk', paint='lock', C=5, n=6, dens=1.):
        """locks over the skull: [(points (deg, height, off), widths, thicknesses)]"""
        for k, (K_, w, h) in enumerate(L): s.a.add(skull_lock(s.H, s.sk, f'{name}{k}', K_, w, h, 'head', n, paint, dens, C))
    # ------------------------------------------------ things
    def box(s, name, c, size, bone, col, R=np.eye(3), C=8, p=6., fx=None, dens=.7, paint='gear', edge=.10, W=None, n=None, y=None, bev=None, **m):
        """box with soft corners. size (x, y, z), long axis = y of R; or give n (outward direction = z) with y (up) instead of R; bev = corner radius in metres"""
        if n is not None: Zv = unit(np.asarray(n, float)); Yv = np.asarray((0, 1, 0) if y is None else y, float); Yv = unit(Yv - Zv * (Yv @ Zv)); R = np.stack([np.cross(Yv, Zv), Yv, Zv], 1)
        if bev is not None: edge = float(np.clip(bev / (min(size[0], size[2]) / 2) / 2, .04, .5)); p = float(np.clip(12 - edge * 24, 2.6, 9.))
        c = np.asarray(c, float); a, h, b_ = np.asarray(size, float) / 2; X, Y_, Z = np.asarray(R, float).T; th = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi / C if C == 4 else np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi; q = min(a, b_) * edge * 2; path = np.array([c + Y_ * y for y in (-h, -h, -h + q * .6, h - q * .6, h, h)]); f = np.array([0, 1 - q / max(a, 1e-6) * .5, 1, 1, 1 - q / max(a, 1e-6) * .5, 0]); sn, cs = np.sin(th), np.cos(th); e = 2 / p; G_ = np.array([o + np.outer(np.sign(sn) * np.abs(sn) ** e * a * k, X) + np.outer(np.sign(cs) * np.abs(cs) ** e * b_ * k, Z) for o, k in zip(path, f)]); W = W or ((lambda v: s.sk.one(v, bone)) if isinstance(bone, str) else bone); return s.a.add(P_(name, G_, W, paint, True, dens, auto=c, col=col, fx=fx, box=(c, R, np.array([a, h, b_])), **m))
    def rod(s, name, pts, r, bone, col, C=6, n=None, paint='gear', dens=.7, up=(0, 0, 1), cap=True, fx=None, W=None, **m):
        q = np.asarray(pts, float); q = catmull(q, n) if n else q; r = np.broadcast_to(r, (len(q),)) if not np.isscalar(r) and len(r) == len(q) else (pch(np.linspace(0, 1, len(r)), r, np.linspace(0, 1, len(q))) if not np.isscalar(r) else np.full(len(q), r)); U = np.asarray(up, float); T = tangents(q); U = np.array([1., 0, 0]) if (np.abs((unit(U)[None] * T).sum(-1)) > .95).any() else U; G_, _ = sweep(q, r, r, U, C, 2., 0., (cap, cap)); W = W or ((lambda v: s.sk.one(v, bone)) if isinstance(bone, str) else bone); return s.a.add(P_(name, G_, W, paint, True, dens, auto=np.r_[q[:1], q, q[-1:]] if cap else q, col=col, fx=fx, **m))
    def lathe(s, name, prof, bone, col, o=(0, 0, 0), ax=(0, 0, 1), C=10, paint='gear', dens=.8, fx=None, oval=1., W=None, **m):
        """turned shape round an axis: prof [(along, radius)]"""
        ax = unit(np.asarray(ax, float)); X = unit(np.cross([0, 1, 0], ax)) if abs(ax[1]) < .9 else np.array([1., 0, 0]); Y_ = np.cross(ax, X); th = np.linspace(0, 2 * np.pi, C, endpoint=False); o = np.asarray(o, float); G_ = np.array([o + ax * z + np.outer(np.sin(th) * r, X) + np.outer(np.cos(th) * r * oval, Y_) for z, r in prof]); W = W or ((lambda v: s.sk.one(v, bone)) if isinstance(bone, str) else bone); return s.a.add(P_(name, G_, W, paint, True, dens, auto=np.array([o + ax * z for z, _ in prof]), col=col, fx=fx, **m))
    def weapon(s, f, k=1., off=(0, 0, 0)):
        """f() adds parts in the frame of the weapon bone (+Z forward, +Y up, origin = right hand); they are moved to the rest pose"""
        n0 = len(s.a.parts); f(); Q, o = s.sk.Q[s.sk.i('weapon_r')], s.sk.p('weapon_r')
        for p in s.a.parts[n0:]:
            p.v = qrot(Q, p.v * k + off) + o; p.meta['grid'] = qrot(Q, p.meta['grid'] * k + off) + o; p.size = tuple(x * k for x in p.size); p.n = None; p.meta['on'] = None; p.W = s.sk.one(p.v, 'weapon_r') if p.meta.get('wb') is None else p.W
            if 'box' in p.meta: c, R, h = p.meta['box']; p.meta['box'] = (qrot(Q, c * k + off) + o, q2m(Q) @ R, h * k)
    # ------------------------------------------------ painted details: f(c, rgb) -> rgb
    def f_belt(s, c, rgb):
        w, h = c.part.size; e = np.minimum(c.t, 1 - c.t) * h; aa = c.px * 1.3; rgb = over(rgb, INK, lk(e - .0185, .0020, aa) * .6); bk = c.part.meta.get('buckle')
        if bk: x, y = c.p[:, 0], c.p[:, 1] - c.part.v[:, 1].mean(); d = bx(x, y, 0, 0, .026, .021, .005); fr = c.n[:, 2] > .2; rgb = over(rgb, INK, fk(d - .003, aa) * fr); rgb = over(rgb, hexc(bk) * (.85 + .3 * ss(-.02, .02, y))[:, None], fk(d, aa) * fr); rgb = over(rgb, hexc(bk) * .45, fk(bx(x, y, 0, 0, .016, .011, .003), aa) * fr)
        return rgb
    def f_stand(s, c, rgb):
        t = c.t; w = c.part.meta.get('white'); h = c.part.size[1]
        if w: rgb = over(rgb, hexc(w), ss(.44, .47, t))
        rgb = over(rgb, INK, lk((t - .455) * h, .0024, c.px * 1.3) * .8); return over(rgb, INK, lk(c.p[:, 0], .0024, c.px * 1.3) * (c.n[:, 2] > 0) * (t < .45) * .8)
    def f_shirtcol(s, c, rgb): w, h = c.part.size; e = np.minimum(np.minimum(c.s, 1 - c.s) * w, c.t * h if c.part.v[0, 1] < c.part.v[-1, 1] else (1 - c.t) * h); return over(rgb, INK, lk(e - .0075, .0014, c.px * 1.3) * .5)
    def f_git(s, c, rgb): w = np.abs(((c.s * 2) % 1) - .5) * 2; rgb = over(rgb, hexc(c.part.meta['white']), (np.abs(c.s - .5) < .5) * 0.); return over(rgb, INK, ss(.84, .95, w) * .55)
    def f_sleeve(s, c, rgb): e = (1 - c.t) * c.part.size[1] - .030; rgb = over(rgb, INK, lk(e - .0225, .0020, c.px * 1.3) * .7); return over(rgb, INK * .8, fk(e, c.px * 1.5) * .85)
    def finish(s, fast=False, patches=PATCHES, look=True, out=None, size=None, q=84, extra=None):
        import time; t = time.time(); a = s.a; a.size = size or (512 if fast else a.size); a.pack(patches=patches).join(); a.ao(60); P = (getattr(s, 'Paint', None) or APaint)(s.H, s.face, s.col); P.shine = getattr(s, 'shine', None); a.H = s.H; a.paint(P.funcs(), 2 if '--fine' in sys.argv else 1); print(s.name, len(a.tri), 'tris', len(a.v), 'verts', s.sk.nb, 'bones, px/m', round(a.px), round(time.time() - t, 1), 's'); print(sorted([(len(p.tri), p.name) for p in a.parts], reverse=True)[:16])
        if look and '--nolook' not in sys.argv: s.look()
        if out:      # geometry and picture belong together: write both beside the live files first, then swap both at once (a build stopped halfway must never leave a new shape with an old picture)
            o = GAMES + '/g3/assets/chars/' + out; n = f'{o}.new{os.getpid()}'; k = a.export(n + '.json', extra=extra), a.save_tex(n + '.webp', q); os.replace(n + '.webp', o + '.webp'); os.replace(n + '.json', o + '.json'); print('pack', k[0] // 1024, 'KB, texture', k[1] // 1024, 'KB')
        return a
    def look(s, w=430, h=620):
        a = s.a; it = [posed(a)]; top = a.v[:, 1].max(); c0 = np.array([0, top * .52, 0]); V = [preview(it, w, h, c0 + np.array(e) * top / 1.7, c0, 26) for e in ((0, .25, 4.2), (2.9, .5, 3.0), (4.2, .25, 0), (-1.6, .6, -3.9))]; hc = a.H.world(np.array([0, .52, .06])); V += [preview(it, w, h, hc + np.array(e) * 1.05, hc, 24, res_h=600) for e in ((.0, .02, 1.0), (-.62, .06, .80))]; tile(V, 6, ART + f'/{s.name}.jpg')
        Image.fromarray((a.tex[..., :3] * 255).astype(np.uint8)).save(ART + f'/{s.name}_atlas.jpg', quality=88)
# folds in surface coordinates: jacket (s 0 = back, .5 = front), sleeve (s 0 = underside), leg (s 0 = front)
TF = [((.30, .84), (.34, .66), (.42, .50)), ((.70, .84), (.66, .66), (.58, .50)), ((.25, .70), (.27, .52), (.24, .36)), ((.75, .70), (.73, .52), (.76, .36)), ((.40, .30), (.42, .40), (.46, .50)), ((.60, .30), (.58, .40), (.54, .50)), ((.36, .02), (.38, .12), (.37, .24)), ((.64, .02), (.62, .12), (.63, .24)), ((.20, .84), (.12, .70), (.08, .52)), ((.80, .84), (.88, .70), (.92, .52)), ((.10, .30), (.08, .40), (.03, .48)), ((.90, .30), (.92, .40), (.97, .48)), ((.12, .02), (.11, .14), (.13, .24)), ((.88, .02), (.89, .14), (.87, .24))]
SF = [((.02, .30), (.12, .36), (.26, .34)), ((.95, .42), (1.05, .47), (1.18, .45)), ((.98, .56), (.88, .52), (.74, .57)), ((.44, .24), (.40, .36), (.34, .46)), ((.60, .50), (.54, .60), (.44, .68)), ((.12, .80), (.20, .74), (.32, .78)), ((.86, .76), (.78, .82), (.66, .79)), ((.70, .16), (.80, .26), (.92, .30))]
LF = [((.10, .04), (.17, .16), (.32, .22)), ((.90, .04), (.83, .15), (.68, .22)), ((.42, .04), (.50, .13), (.62, .18)), ((.90, .46), (.99, .50), (1.09, .47)), ((.88, .58), (.98, .62), (1.10, .57)), ((.40, .50), (.50, .55), (.62, .51)), ((.38, .62), (.49, .66), (.61, .63)), ((.26, .86), (.30, .74), (.25, .62)), ((.74, .86), (.70, .74), (.75, .62)), ((.05, .92), (.12, .84), (.24, .88)), ((.95, .90), (.86, .82), (.76, .86))]
class APaint(Paint):
    def __init__(s, H, face, col=None): super().__init__(H, face, col); s.sk = hexc(face.o['skin']); s.sh = hexc(face.o['shade']); s.deep = s.sh * np.array([.78, .70, .74])
    def p_skin_face(s, c, **kw):
        q = s.H.local(c.p); aa = c.px / s.H.H; X, Y, Z = q.T; rgb = s.face.draw(X, Y, Z, aa, **kw); e = c.part.meta.get('cover') or getattr(s.H, 'cover', None)
        if e: hl = pch(*zip(*e), np.abs(X)); rgb = over(rgb, s.deep, ss(hl - .060, hl - .020, Y) * (Z > .0) * .62)      # shadow of the hat
        rgb = over(rgb, s.deep, ss(.10, .02, Z) * ss(.25, .35, Y) * .45); h = hexc(s.c['hair']); return over(over(rgb, s.sh * .8, s.hairline(q, .030, .040) * .55), h, s.hairline(q, .012, .009))
    def p_skin_ear(s, c): q = s.H.local(c.p); rgb = np.tile(s.sk * .97, (len(c.s), 1)); d = np.hypot((q[:, 1] - .44) / .060, (q[:, 2] + .070) / .032); return over(rgb, s.deep, ss(1.05, .72, d) * .7)
    def p_skin_neck(s, c): q = s.H.local(c.p); e = .02 + .10 * np.clip(q[:, 2] / .3, -1, 1) - .05 * np.abs(q[:, 0]) / .2; rgb = over(np.tile(s.sk * .97, (len(c.s), 1)), s.sh * .92, ss(-.018, .018, q[:, 1] + e) * .92); return over(rgb, s.deep, np.clip((1 - c.ao) * .5, 0, .5))
    def p_skin(s, c): return over(np.tile(s.sk * .98, (len(c.s), 1)), s.sh, np.clip((1 - c.ao) * 1.2, 0, .8))
    def p_hand(s, c): rgb = over(np.tile(s.sk, (len(c.s), 1)), s.sh, np.clip((1 - c.ao) * 1.5, 0, .85)); l = qrot(qinv(c.sk.Q[c.sk.i('hand_l')]), c.p - c.sk.p('hand_l')); return over(rgb, mix(s.sk, hexc('#d9745a'), .3), ss(.07, .13, l[:, 1]) * .28)
    def p_cloth(s, c):
        m = c.part.meta; b, d, l = tones(m['col']); w = m.get('fw', (.001, .012, .002)); f = [stroke(c, q, w, side=1 if k % 2 else -1) for k, q in enumerate(m.get('folds') or ())]; g = [stroke(c, [(x + .022, y) for x, y in q], tuple(x * .5 for x in w), side=-1 if k % 2 else 1) for k, q in enumerate(m.get('folds') or ()) if k % 2 == 0]; rgb = cloth_col(c, b, d, l, m.get('grad', (.93, 1.05)), m.get('ao', .75), m.get('br', .045), f, g); return m['fx'](c, rgb) if m.get('fx') else rgb
    def p_gear(s, c):
        """wood, metal, leather, canvas: flat tone, worn light edges, dark joints"""
        m = c.part.meta; b, d, l = tones(m['col'], .5, m.get('lit', .20)); k = brushy(c, k=m.get('grain', .35)); rgb = np.tile(b, (len(c.s), 1)) * (1 + k * m.get('br', .10))[:, None]; rgb = over(rgb, d, np.clip((1 - c.ao) * 1.2, 0, 1) * .8)
        if 'box' in m: o, R, h = m['box']; q = (c.p - o) @ R; e = np.sort((h - np.abs(q)), 1)[:, 1]; rgb = over(rgb, l, ss(.0075, .0015, e) * .75); c.q, c.h = q, h; c.face = np.argmax(np.abs(c.n @ R), 1); c.sg = np.sign(np.take_along_axis(c.n @ R, c.face[:, None], 1)[:, 0])
        return m['fx'](c, rgb) if m.get('fx') else rgb
    def p_fur(s, c):
        """fur in scattered pointed locks that lie over each other (no rows, so it never looks woven); the hair runs along t (downwards)"""
        m = c.part.meta; b, d, l = tones(m['col'], m.get('dk', .60), m.get('li', .42)); w, h = c.part.size; tw, th = m.get('tuft', (.022, .034)); n = max(6, round(w / tw)); gy = th * .46; x = c.s.astype(np.float64) * n; y = c.t.astype(np.float64) * h / gy; ix, iy = np.floor(x), np.floor(y)
        H = lambda a, r, k: np.modf(np.abs(np.sin(a * 127.1 + r * 311.7 + k * 74.7) * 43758.5453))[0]; top = np.full(len(x), 1e9); rgb = np.tile(d * .92, (len(x), 1)).astype(np.float64)
        for dj in (-4, -3, -2, -1, 0):
            for di in (-2, -1, 0, 1, 2):
                a, r = ix + di, iy + dj; q = np.mod(a, n); L_ = 2.3 * (.65 + .85 * H(q, r, 4)); py = r + H(q, r, 2); dv = (y - py) / L_; g = (dv > 0) & (dv < 1) & (py < top)
                if not g.any(): continue
                q_, r_, dv = q[g], r[g], dv[g]; du = x[g] - a[g] - H(q_, r_, 1) - (H(q_, r_, 3) - .5) * 1.5 * dv - (H(q_, r_, 7) - .5) * .8 * dv ** 2; hw = (.52 + .30 * H(q_, r_, 5)) * (1 - dv) ** .62 * ss(-.02, .16, dv); k = np.abs(du) < hw; e = np.abs(du[k]) / np.maximum(hw[k], 1e-3); dv, q_, r_ = dv[k], q_[k], r_[k]
                z = mix(d, b, ss(.0, .50, dv)[:, None]) * (.90 + .20 * H(q_, r_, 6))[:, None]; z = over(z, l, ss(.35, .90, dv) * ss(.95, .30, e) * ss(.25, .75, H(q_, r_, 8)) * .75); z = over(z, d * .85, ss(.72, 1., e) * .50); w_ = np.where(g)[0][k]; rgb[w_] = z; top[w_] = py[w_]
        return over(rgb.astype(np.float32), d * .8, np.clip((1 - c.ao) * 1.3, 0, 1) * .75)
    def p_steel(s, c):
        """blade: dark back, light cutting edge, slanted gleams (frame of the weapon bone)"""
        m = c.part.meta; a, b, l = [hexc(x) for x in m.get('steel', ('#7c8493', '#b4bcc8', '#eef4fa'))]; Q, o = c.sk.Q[c.sk.i('weapon_r')], c.sk.p('weapon_r'); q = qrot(qinv(Q), c.p - o); u = np.where(c.s < .5, c.s * 2, 2 - c.s * 2); rgb = mix(a, b, ss(.05, .60, u)[:, None]) * (.94 + .12 * noise(q * [0, 3, 1.], 30.)[:, None]); rgb = over(rgb, l, ss(.66, .78, u) * .95); rgb = over(rgb, a * .60, lk(u - .30, .05, .02) * ss(.12, .16, q[:, 2]) * ss(m.get('fl', .7), m.get('fl', .7) - .08, q[:, 2])); return over(rgb, np.ones(3), np.clip(1 - np.abs(((q[:, 2] * 1.6 + u * .10) % .52) - .2) / .05, 0, 1) * .40)
    def p_metal(s, c):
        m = c.part.meta; b, d, l = tones(m['col'], .60, .55); h = c.n[:, 1] * .5 + .5; rgb = mix(d, b, ss(.2, .8, h)[:, None]); rgb = over(over(rgb, l, ss(.72, .95, h) * .8), d * .5, np.clip((1 - c.ao) * 1.2, 0, 1)); return m['fx'](c, rgb) if m.get('fx') else rgb
    def p_shoe(s, c):
        m = c.part.meta; b, d, l = tones(m['col'], .5, .25); o, ax, k = m['frame']; p = c.p * np.where(c.p[:, :1] < 0, [-1, 1, 1], 1) if 0 else c.p; q = p - o; z = q @ ax / k; y = p[:, 1] / k; x = q @ np.array([ax[2], 0, -ax[0]]) / k; aa = c.px * 1.3 / k; rgb = cloth_col(c, b, d, l, (1., 1.), .8, .04)
        if m['kind'] == 'straw': st = np.sin((c.p[:, 2] + c.p[:, 0] * .6 + c.p[:, 1] * 1.4) * 520) * .5 + .5; w = hexc('#e8e0d0'); rgb = mix(b * .55, b, np.clip(st * 1.1 + .25, 0, 1)[:, None]); up = fk(-(y - .030 - .010 * ss(.10, .15, z) - .02 * ss(-.03, -.07, z)), aa) * (z < .125 + .5 * np.maximum(0, .05 - y)); sock = cloth_col(c, w, tones(w)[1], tones(w)[2], (1, 1), .8, .02); rgb = over(rgb, sock, up); cd = np.max([lk(z - z0 - (y - .03) * .35, .0065, aa) for z0 in (-.03, .015, .06, .10)], 0) * up; return over(rgb, b * .8, cd)
        rgb = over(rgb, l, np.exp(-((z - .155) / .022) ** 2 - ((x + .015) / .016) ** 2) * .6); so = m['sole']; dn = ss(-.55, -.85, c.n[:, 1]); tr = np.maximum(lk((z / .017) % 1 - .5, .26, aa / .017) * fk(np.abs(z - .105) - .062, aa), fk(np.abs(z + .035) - .028, aa) * lk((z / .013) % 1 - .5, .30, aa / .013)); under = mix(np.tile(hexc('#5a4438'), (len(z), 1)), hexc('#33262a'), (.75 * tr)[:, None]); rgb = over(rgb, mix(np.tile(hexc('#2a1f22'), (len(z), 1)), under, dn[:, None]), fk(y - so, aa)); rgb = over(rgb, l, lk(y - so - .004, .0024, aa) * .5); rgb = over(rgb, d * .7, lk(z - .128 + np.abs(x) * .5, .0032, aa) * (y > so)); t = np.abs(x)
        for z0 in (.022, .042, .062, .082): rgb = over(rgb, hexc(m.get('lace', '#2a201c')), lk(z - z0 - (y * .1), .0055, aa) * (t < .020) * (y > .055))
        return rgb
    shine = None      # (height 0 chin .. 1 crown, half width, strength): a painted ring of light on the hair, so that black hair keeps its form from behind and at night
    def _ring(s, rgb, y, a, y0, w, k):
        z = hair_noise(a * 7.5 + 20, 0 * a + 3.5) * .60 + hair_noise(a * 19 + 40, 0 * a + 7.5) * .40; e0, e1 = y0 - w * (.35 + 1.1 * z), y0 + w * (.25 + .85 * (1 - z)); m = ss(e0 - .012, e0 + .012, y) * ss(e1 + .010, e1 - .010, y); return over(rgb, hexc(s.c['hair_l']), m * k)
    def p_hair(s, c):
        rgb = super().p_hair(c)
        if s.shine: q = s.H.local(c.p); y0, w, k = s.shine; a = np.arctan2(q[:, 0], q[:, 2] + .12); rgb = s._ring(rgb, q[:, 1], a, y0, w, k * ss(.22, -.04, q[:, 2]))
        return rgb
    def p_hairknot(s, c):
        rgb = super().p_hairknot(c)
        if s.shine: rgb = s._ring(rgb, c.n[:, 1] * .5 + .5, c.s * 6.283 * 1.4, .80, .10, s.shine[2])
        return rgb
    def p_lock(s, c): h = getattr(c.part, 'hc', None); return super().p_lock(c)
def pocket(rgb, x, y, cx, cy, hw, hh, col, aa, on=1., flap=.36, btn='#5c5232'):
    """breast pocket with a pointed flap"""
    b, d, l = tones(col); q = bx(x, y, cx, cy, hw, hh, .005); rgb = over(rgb, mix(b, l, .35), fk(q, aa) * on * .7); rgb = over(rgb, INK, lk(q, .0026, aa) * on * .8); yf = cy + hh - hh * 2 * flap - .008 * (1 - np.abs(x - cx) / hw); f = fk(yf - y, aa) * fk(q, aa) * on; rgb = over(rgb, mix(b, l, .55), f * .6); rgb = over(rgb, INK, lk(y - yf, .0026, aa) * fk(q, aa) * on * .85); return over(rgb, hexc(btn), fk(ci(x, y, cx, yf + .009, .0055), aa) * on) if btn else rgb
def jacket_fx(b, col, btn='#5c5232', pockets=((.62, .076, .040, .042),), low=((.02, .092, .046, .050),), n=5, y0=.10, y1=.97, hem=True, seam=True, more=None, vee=0., vcol=None):
    """front closing, buttons, pockets and seams of a uniform jacket. pockets [(t, x, half width, half height)]"""
    def f(c, rgb):
        x, y = c.p[:, 0], c.p[:, 1]; fr = (c.n[:, 2] > .12) * 1.; aa = c.px * 1.3; k = b.sk.k['trunk']; B, D, L = tones(col)
        for t, cx, hw, hh in tuple(pockets) + tuple(low):
            for g in (1, -1): rgb = pocket(rgb, x, y, g * cx * k, b.Y(t), hw * k, hh * k, col, aa, fr, btn=btn)
        rgb = over(rgb, INK, lk(x - .012, .0024, aa) * fr * .85); rgb = over(rgb, L, lk(x - .0155, .0016, aa) * fr * .5)
        for t in np.linspace(y0, y1, n): q = ci(x, y, .001, b.Y(t), .0068); rgb = over(rgb, INK, fk(q - .0022, aa) * fr); rgb = over(rgb, hexc(btn) if btn else B, fk(q, aa) * fr); rgb = over(rgb, hexc('#fff4d8'), fk(ci(x, y, -.001, b.Y(t) + .002, .0020), aa) * fr * .7)
        if hem: e = c.t * c.part.size[1]; rgb = over(rgb, D, fk(e - .006, aa) * .8); rgb = over(rgb, INK, lk(e - .020, .0014, aa) * .45)
        if vee: r = np.degrees(np.abs(np.arctan2(x, c.p[:, 2]))); d = (r - 40 * ss(b.Y(vee), b.N + .03, y)) * .0022; rgb = over(rgb, b.APv(c, vcol), fk(d, aa) * (y > b.Y(vee) - .01) * fr); rgb = over(rgb, INK, lk(d, .0028, aa) * (y > b.Y(vee) - .01) * fr * .8)
        return more(c, rgb) if more else rgb
    return f
def vneck(b):
    def f(c, vcol=None): sk = hexc(b.skin) * .97 if vcol is None else hexc(vcol); sh = hexc(b.shade) if vcol is None else tones(vcol)[1]; return over(np.tile(sk, (len(c.s), 1)), sh, np.clip((1 - c.ao) * 1.4, 0, .9))
    return f
Body.APv = lambda s, c, vcol=None: vneck(s)(c, vcol)
