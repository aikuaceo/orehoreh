"""Three swords for 무명. Frame of the weapon bone: Z along the blade, Y away from the edge, origin = right hand. ./run.sh sword.py"""
from hero import *
def blade(W, z0, z1, w0, w1, th, bend, name, tip=.075, paint='blade', dens=1.5, straight=False):
    z = np.r_[np.linspace(z0, z1 - tip, 12), z1 - tip * .62, z1 - tip * .30, z1 - tip * .08, z1]; t = (z - z0) / (z1 - z0); w = mix(w0, w1, t); k = np.r_[np.ones(12), .86, .56, .18, .0]; cy = bend * t ** 2; R = []
    for a, b, c, d in zip(z, w, k, cy):
        back = b * .5 if not straight else b * .5 * mix(1, c, .5); e = back - b * c if not straight else -b * .5 * c; tt = th * (.35 + .65 * c); m = mix(back, e, .42); R.append([[tt * .32, back + d, a], [tt * .5, mix(back, e, .16) + d, a], [tt * .5, m + d, a], [0, e + d, a], [-tt * .5, m + d, a], [-tt * .5, mix(back, e, .16) + d, a], [-tt * .32, back + d, a]])
    G_ = np.array(R); p = np.stack([0 * z, cy, z], 1); return P_(name, G_, W, paint, True, dens, auto=p)
def ringpart(W, name, z, r, prof, paint, C=16, dens=1., petals=0, amp=0., oval=1., n_=8):
    """plate or collar round the blade axis: prof = [(dz, k)]"""
    a = np.linspace(0, 2 * np.pi, C, endpoint=False); k = 1 + amp * np.cos(a * petals) if petals else 1.; G_ = np.array([np.stack([np.sin(a) * r * q * k, np.cos(a) * r * q * k * oval, np.full(C, z + dz)], 1) for dz, q in prof]); c = np.array([[0, 0, z + dz] for dz, _ in prof]); return P_(name, G_, W, paint, True, dens, auto=np.array([0, 0, z]))
def octa(W, name, z, r, th, paint, dens=1., C=8, cut=.0):
    a = np.linspace(0, 2 * np.pi, C, endpoint=False) + np.pi / C; pr = [(-th / 2, 0), (-th / 2, .92), (-th * .2, 1), (th * .2, 1), (th / 2, .92), (th / 2, 0)]; G_ = np.array([np.stack([np.sin(a) * r * q, np.cos(a) * r * 1.12 * q, np.full(C, z + dz)], 1) for dz, q in pr]); return P_(name, G_, W, paint, True, dens, auto=np.array([0, 0, z]))
def torus(W, name, c, R0, r, paint, C=20, c2=8, dens=1., sy=1.):
    a = np.linspace(0, 2 * np.pi, C + 1); G_ = []
    for x in a: d = np.array([0, np.cos(x) * sy, np.sin(x)]); q = c + d * R0; b = np.linspace(0, 2 * np.pi, c2, endpoint=False); G_.append(q + np.outer(np.cos(b) * r, d) + np.outer(np.sin(b) * r, [1, 0, 0]))
    G_ = np.array(G_); return P_(name, G_, W, paint, True, dens, auto=G_.mean(1))
def tassel(sk, a, z, L=.20):
    b = sk.extra['tas_']['bones']; tip = sk.P[b[-1]] + qrot(sk.Q[b[-1]], np.array(sk.extra['tas_']['tip'])); P0 = np.array([sk.P[i] for i in b] + [tip]); Q, o = sk.Q[sk.i('weapon_r')], sk.p('weapon_r'); inv = lambda p: qrot(qinv(Q), p - o); L0 = np.array([inv(p) for p in P0]); W = lambda v, L0=L0: sk.along(v, [sk.names[i] for i in b], L0, .03); n = [1, 0, .01]; d = unit(L0[1] - L0[0]); s = L0[0]; e = L0[-1]; a.add(lock(sk, 'tascord', [s - d * .005, s + d * .035, s + d * .055], [.003, .003, .003], [.003, .003, .003], n, W, 5, 4, 'cord', .8)); c = s + d * .062; ph = np.linspace(0, 2 * np.pi, 8, endpoint=False); X = unit(np.cross(d, n)); Y = np.cross(d, X); a.add(P_('tasknot', np.array([c + d * h + np.outer(np.cos(ph) * r, X) + np.outer(np.sin(ph) * r, Y) for h, r in ((-.014, 0), (-.008, .009), (0, .012), (.008, .009), (.012, .006))]), W, 'tknot', True, 1., auto=c)); a.add(P_('tasfringe', np.array([c + d * h + np.outer(np.cos(ph) * r, X) + np.outer(np.sin(ph) * r, Y) for h, r in ((.010, .006), (.020, .010), (.05, .013), (.10, .016), (.135, .015), (.137, 0))]), W, 'tassel', True, 1., auto=c + d * .06))
def to_world(sk, part):
    """parts are drawn in the frame of the weapon bone"""
    Q, o = sk.Q[sk.i('weapon_r')], sk.p('weapon_r'); part.v = qrot(Q, part.v) + o; part.meta['grid'] = qrot(Q, part.meta['grid']) + o; return part
def sword(sk, a, kind):
    W = lambda v: sk.one(v, 'weapon_r'); n0 = len(a.parts)
    if kind == 0:      # plain hwando: iron guard with eight corners, leather grip
        a.add(blade(W, .066, .985, .038, .031, .0085, .020, 'blade')); a.add(octa(W, 'guard', .060, .033, .007, 'iron')); a.add(ringpart(W, 'habaki', .072, .020, [(-.008, .85), (-.008, 1), (.010, .92), (.012, .7)], 'brass', 8, .8, oval=1.1)); g = [(-.176, .0), (-.176, .015), (-.168, .0175), (-.10, .0155), (-.03, .0150), (.040, .0165), (.056, .0170), (.057, 0)]
        a.add(ringpart(W, 'grip', 0, 1., [(z, r) for z, r in g], 'leather', 10, 1.2, oval=1.18)); a.add(ringpart(W, 'pommel', -.176, .0195, [(-.010, 0), (-.009, .75), (-.002, 1.), (.012, 1.), (.014, .9)], 'iron', 10, 1., oval=1.15)); tassel(sk, a, -.18)
    elif kind == 1:      # better one: petal guard, brass fittings, dark wood grip
        a.add(blade(W, .066, 1.035, .042, .034, .0090, .016, 'blade', .085, 'blade1')); a.add(ringpart(W, 'guard', .060, .037, [(-.004, 0), (-.004, .93), (-.001, 1), (.002, 1), (.004, .93), (.004, 0)], 'brass', 24, 1., 6, .10, 1.06)); a.add(ringpart(W, 'habaki', .074, .022, [(-.010, .85), (-.010, 1), (.014, .92), (.016, .7)], 'brass', 8, .8, oval=1.1)); g = [(-.176, 0), (-.176, .0155), (-.165, .0180), (-.10, .0158), (-.03, .0152), (.040, .0168), (.056, .0175), (.057, 0)]
        a.add(ringpart(W, 'grip', 0, 1., g, 'wood', 10, 1.2, oval=1.18)); a.add(ringpart(W, 'ferr', .044, .0195, [(-.010, .9), (-.009, 1), (.010, 1), (.011, .9)], 'brass', 10, .8, oval=1.15)); a.add(ringpart(W, 'pommel', -.178, .0205, [(-.018, 0), (-.016, .55), (-.006, 1.), (.016, 1.), (.018, .9)], 'brass', 10, 1., oval=1.15)); tassel(sk, a, -.19)
    else:      # ring-pommel sword 환두대도: straight, wide, gold ring with a small bird-like leaf
        a.add(blade(W, .070, 1.085, .050, .044, .0100, .0, 'blade', .10, 'blade2')); a.add(ringpart(W, 'guard', .062, .030, [(-.007, 0), (-.007, .9), (-.004, 1), (.006, 1), (.009, .85), (.009, 0)], 'gold', 12, 1., 0, 0, 1.32)); g = [(-.170, 0), (-.170, .0165), (-.160, .0180), (-.10, .0165), (-.03, .0160), (.040, .0175), (.056, .0180), (.057, 0)]; a.add(ringpart(W, 'grip', 0, 1., g, 'silver', 10, 1.2, oval=1.2)); a.add(ringpart(W, 'ferr', -.160, .0210, [(-.014, .9), (-.013, 1), (.012, 1), (.014, .9)], 'gold', 10, .8, oval=1.15)); a.add(torus(W, 'ring', np.array([0, 0, -.212]), .034, .0068, 'gold', 20, 7, 1., 1.12)); a.add(lock(sk, 'leaf', [[0, .0, -.182], [0, .006, -.205], [0, -.004, -.224], [0, .004, -.238]], [.004, .010, .008, .002], [.003, .0045, .004, .001], [1, 0, 0], W, 6, 7, 'gold', 1.)); tassel(sk, a, -.24)
    for p in a.parts[n0:]: to_world(sk, p); p.n = None
class SPaint(object):
    def __init__(s, C): s.c = C
    def steel(s, c, a, b, l, groove=True):
        Q, o = c.sk.Q[c.sk.i('weapon_r')], c.sk.p('weapon_r'); q = qrot(qinv(Q), c.p - o); u = np.abs(((c.s * 2) + 1) % 2 - 1); u = np.where(c.s < .5, c.s * 2, 2 - c.s * 2); rgb = mix(hexc(a), hexc(b), ss(.10, .62, u)[:, None]); n = noise(q * [0, 3, 1.], 30.)[:, None]; rgb = rgb * (.94 + .12 * n); rgb = over(rgb, hexc(l), ss(.74, .86, u) * .95)
        if groove: rgb = over(rgb, hexc(a) * .62, np.clip(1 - np.abs(u - .34) / .045, 0, 1) * ss(.10, .14, q[:, 2]) * ss(.80, .72, q[:, 2]))
        z = q[:, 2]; rgb = over(rgb, hexc('#ffffff'), np.clip(1 - np.abs(((z * 1.6 + u * .10) % .52) - .2) / .05, 0, 1) * .38); return rgb
    def metal(s, c, a, b, l): h = c.n[:, 1] * .5 + .5; rgb = mix(hexc(a), hexc(b), ss(.2, .8, h)[:, None]); return over(over(rgb, hexc(l), ss(.72, .95, h) * .8), hexc(a) * .5, np.clip((1 - c.ao) * 1.2, 0, 1))
    def funcs(s):
        return dict(blade=lambda c: s.steel(c, '#7c8493', '#b4bcc8', '#eef4fa'), blade1=lambda c: s.steel(c, '#7f8ba0', '#c2ccd8', '#f6fbff'), blade2=lambda c: s.steel(c, '#8d98ad', '#d5dde6', '#ffffff', False), iron=lambda c: s.metal(c, '#2a2a33', '#5a5d69', '#a2a7b4'), brass=lambda c: s.metal(c, '#6b4a20', '#c0954a', '#f6dc98'), gold=lambda c: s.metal(c, '#8a5a1c', '#e0ad4a', '#fff0b8'), leather=s.leather, wood=s.wood, silver=s.silver, cord=lambda c: np.tile(hexc('#c62a2b'), (len(c.s), 1)) * (.8 + .2 * np.sin(c.t * 60))[:, None], tknot=lambda c: np.tile(hexc('#c62a2b'), (len(c.s), 1)) * (.85 + .25 * c.t)[:, None], tassel=lambda c: mix(hexc('#7d1520'), hexc('#d53a34'), (np.sin(c.s * 6.283 * 12) * .5 + .5)[:, None] * .8) * (1.05 - .15 * np.abs(c.t - .4))[:, None])
    def leather(s, c): rgb = np.tile(hexc('#4a2f22'), (len(c.s), 1)); z = c.t; b = np.sin(z * 2 * np.pi * 17 + c.s * 6.283); rgb = mix(hexc('#2c1a14'), hexc('#6b4630'), ss(-.6, .5, b)[:, None]); return over(rgb, hexc('#a47a55'), ss(.75, .98, b) * .5)
    def wood(s, c): l = np.sin(c.s * 6.283 * 9); rgb = mix(hexc('#2a1713'), hexc('#6d3d2a'), ss(-.5, .7, l)[:, None]); return over(rgb, hexc('#a9694a'), ss(.8, 1, l) * .5)
    def silver(s, c): b = np.sin(c.t * 2 * np.pi * 24); rgb = mix(hexc('#6d6f7c'), hexc('#d2d4d8'), ss(-.5, .6, b)[:, None]); return rgb
def tas_bones(sk):
    if 'tas_' in sk.extra: return
    Q, o = sk.Q[sk.i('weapon_r')], sk.p('weapon_r'); p = lambda *q: qrot(Q, np.array(q, float)) + o; sk.chain('tas_', 'weapon_r', [p(0, 0, -.186), p(0, -.075, -.200), p(0, -.17, -.215)], x=(1, 0, 0), kind='ribbon', stiff=[.05, .03], damp=.92, g=1., wind=.8, r=.01)
def build_swords(sk):
    a = Asm(sk, 'swords', 512); r = []
    for k in range(3): n0 = len(a.parts); sword(sk, a, k); r.append((n0, len(a.parts)))
    for k, (x, y) in enumerate(r):
        for p in a.parts[x:y]: p.name = f's{k}_{p.name}'
    a.pack().join(); a.ao(48); a.paint(SPaint(None).funcs(), 2); return a, r
def split(a, rng):
    """one sword out of the common atlas"""
    b = Asm(a.sk, a.name, a.size); b.parts = a.parts[rng[0]:rng[1]]; b.join(); b.tex = a.tex; return b
