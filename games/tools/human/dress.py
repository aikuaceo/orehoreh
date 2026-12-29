"""Finished uniforms in one call (numpy, no Blender).
    import dress
    o = dress.load('field', 'man_kr')            # Outfit (from pub/outfits, a second); dress.build('field') makes it new (about two minutes)
    o.mesh('near', 'jacket')                     # dict(v, tri, n, uv, W) in glTF space: ready for GLB.prim or body.mesh_object. Parts: o.parts, levels: near mid far
    o.tex['jacket']                              # {'c': colour, 'n': normal, 'ao': occlusion} file paths
    o.skin('near')                               # head, hands and what else is still visible of the body
    dress.write('field', 'man_eu', 'x.json')     # whole dressed character as GLB (packed) with all three levels
Outfits: see OUTFITS. An outfit is built once on its base body (man_kr, chima: woman_kr) and refitted to every other body."""
import os, sys, json, numpy as np
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scipy.spatial import cKDTree
import mh, people, cloth, bake
from rig import *
GAMES = mh.GAMES; PUB = mh.PUB + '/outfits'
LEVELS = ('near', 'mid', 'far')
class Part:
    def __init__(s, name, L, H, canvas=None, tris=(1500, 700, 300), size=1024, base=(.4, .42, .3), around=(), drop=((), ('hem',), ('hem',)), rw=None, rough=.95, under=None, lining=None, **col):
        """L light and H fine garment, canvas = function that draws the tailoring, tris = triangles near/mid/far, base = colour, under = height (m) of the lower edge of the garment worn above: what is higher is cut away, lining = height below which the inside gets its own faces (long coats, skirts)"""
        s.__dict__.update(locals()); s.__dict__.pop('s')
# ------------------------------------------------------------------ the uniforms
def field(who='man_kr'):
    """cotton field uniform of the Republic of Korea and UN troops: shirt jacket with two breast pockets, belt line, trousers bloused into russet boots"""
    T = cloth.sew(cloth.trousers(who, loose=.020, bottom='tuck', boot=.185, calf=1.35)); Tl, Th = cloth.drape(T); J = cloth.sew(cloth.jacket(who, over=[T], loose=.0165, length=.10, vneck=.03, waist=.22, blouse=1.75, flare=.08)); Jl, Jh = cloth.drape(J, over=[Tl]); B = cloth.sew(cloth.boots(who, height=.185))
    def jc(c): c.seams(); c.placket(buttons=(1.375, 1.29, 1.205, 1.12, .985, .885)); [c.pocket((.088 * k, 1.300), .125, .145, flap=.052) for k in (1, -1)]
    def tc(c): c.seams(); [c.pocket((.135 * k, .945, .06), .012, .15, flap=0, turn=18 * k) for k in (1, -1)]; [c.pocket((.085 * k, .93), .13, .14, flap=.05, back=True) for k in (1, -1)]; c.under(.80)
    return [Part('jacket', Jl, Jh, jc, (1500, 700, 300), 1024, (.415, .425, .300), [Tl]), Part('trousers', Tl, Th, tc, (900, 430, 200), 1024, (.400, .405, .290), [B], under=.80, mud=.8), Part('boots', B, None, laces, (560, 240, 90), 512, (.300, .190, .115), [Tl], rough=.6, wear=.9, mud=.6, vary=.03, weave=.008, trim={'sole': (.10, .085, .075)})]
def laces(c, top=9.):
    """toe cap seam, tongue, lacing and heel seam of a boot"""
    G = c.G; P = c.P; x0 = {1: .172, -1: -.172}; g = c.c > 0
    sg = np.where(P[..., 0] > 0, 1, -1); L = [np.array(G.v[G.loops[f'sole_{s}']]) for s in S2]; cx = np.where(sg > 0, L[0][:, 0].mean(), L[1][:, 0].mean()); z1 = max(l[:, 2].max() for l in L); y, z = P[..., 1] / G.k, P[..., 2]; m = g & c.on('boot'); R = people.get(G.who).rig; fx = np.where(sg > 0, R.P[IDX['foot_l'], 0], R.P[IDX['foot_r'], 0]); bx = np.where(sg > 0, R.P[IDX['ball_l'], 0], R.P[IDX['ball_r'], 0]); zf, zb = R.P[IDX['foot_l'], 2], R.P[IDX['ball_l'], 2]; mid = fx + (bx - fx) * np.clip((z - zf) / (zb - zf), 0, 1.3); u = (P[..., 0] - mid) * sg; line = lambda d, w=.0016: np.exp(-(d / w) ** 2)
    front = z > zf + .012; top_ = m & front & (y > .070) & (y < top); cap = m & (z > z1 - .062); d = z - (z1 - .062); c.h += (.0012 * cap * np.clip(-(-d) / .002, 0, 1) - .0010 * line(d) * m).astype(np.float32); c.shade *= np.where(m, 1 - .35 * line(d), 1).astype(np.float32)      # toe cap
    s = np.where(top_ & (z < z1 - .085), 1, 0); q = np.abs(np.abs(u) - .017); c.h -= (.0014 * line(q, .0018) * s).astype(np.float32); c.shade *= (1 - .42 * line(q, .0022) * s).astype(np.float32); c.shade *= (1 - .18 * (np.abs(u) < .016) * s).astype(np.float32)
    t = np.where(y > .115, y, .115 - (z - zf - .045) * .62); ph = (t / .0165) % 1 - .5; la = np.minimum(np.abs(ph + u / .036 * .5), np.abs(ph - u / .036 * .5)) * .0165; on = s * (np.abs(u) < .019); c.h += (.0020 * np.exp(-(la / .0021) ** 2) * on).astype(np.float32); c.shade *= (1 - .30 * on * (np.exp(-((la - .0040) / .002) ** 2))).astype(np.float32); c.mask = np.where((la < .0024) & (on > 0), 3, c.mask).astype(np.float32); c.seams(skip=(), hem=.008, collar=0)
def shoes(c):
    """low canvas shoe: rubber edge, toe cap, laces"""
    laces(c)
def wraps(c, y0=.105, pitch=.042):
    """cloth bandages wound round the shin (puttees) above a canvas shoe"""
    G = c.G; P = c.P; y = P[..., 1] / G.k; R = people.get(G.who).rig; sg = np.where(P[..., 0] > 0, 1, -1); cx = np.where(sg > 0, R.P[IDX['calf_l'], 0] + (R.P[IDX['foot_l'], 0] - R.P[IDX['calf_l'], 0]) * np.clip((R.P[IDX['calf_l'], 1] - P[..., 1]) / (R.P[IDX['calf_l'], 1] - R.P[IDX['foot_l'], 1]), 0, 1), 0); cx = np.where(sg < 0, -np.where(sg < 0, R.P[IDX['calf_l'], 0] + (R.P[IDX['foot_l'], 0] - R.P[IDX['calf_l'], 0]) * np.clip((R.P[IDX['calf_l'], 1] - P[..., 1]) / (R.P[IDX['calf_l'], 1] - R.P[IDX['foot_l'], 1]), 0, 1), 0), cx); cz = np.interp(P[..., 1], [R.P[IDX['foot_l'], 1], R.P[IDX['calf_l'], 1]], [R.P[IDX['foot_l'], 2], R.P[IDX['calf_l'], 2]]); a = np.arctan2((P[..., 0] - cx) * sg, P[..., 2] - cz); f = ((y - y0) / pitch + a / (2 * np.pi) + .18 * np.sin(a) * .5) % 1; m = (c.c > 0) & (y > y0) & c.on('boot'); st = np.clip(f / .07, 0, 1) * np.clip((1 - f) / .9, 0, 1)
    c.h += (.0030 * st * m).astype(np.float32); c.shade *= np.where(m, 1 - .36 * np.exp(-(f / .10) ** 2) - .20 * np.exp(-((1 - f) / .05) ** 2), 1).astype(np.float32); c.zone = m; laces(c, y0)
def quilted(who='man_kr'):
    """padded cotton winter uniform of the Chinese People's Volunteers: vertical quilting, five buttons, trousers tied at the ankle, canvas shoes"""
    T = cloth.sew(cloth.trousers(who, loose=.030, bottom='band')); Tl, Th = cloth.drape(T, bend=22., slack=(.015, .06)); J = cloth.sew(cloth.jacket(who, over=[T], loose=.030, length=.17, collar='fold', collar_h=.026, cuff='open', belt=False, flare=.05)); Jl, Jh = cloth.drape(J, over=[Tl], bend=22., slack=(.015, .05)); B = cloth.sew(cloth.boots(who, height=.13, heel=0., sole=.018))
    def jc(c): c.quilt(.043, .0065); c.seams(double=0); c.placket(buttons=(1.37, 1.265, 1.16, 1.055, .95), width=.030); [c.pocket((.125 * k, .985), .13, .15, flap=.045) for k in (1, -1)]
    def tc(c): c.quilt(.043, .0060); c.seams(double=0); c.under(.73)
    return [Part('jacket', Jl, Jh, jc, (1500, 700, 300), 1024, (.500, .440, .290), [Tl], mud=.7, wear=.7), Part('trousers', Tl, Th, tc, (900, 430, 200), 1024, (.490, .430, .285), [B], under=.73, mud=.9, wear=.7), Part('boots', B, None, shoes, (480, 220, 90), 512, (.300, .285, .210), [Tl], rough=.9, wear=.5, mud=.7, vary=.03, trim={'sole': (.26, .22, .17)})]
def tunic(who='man_kr'):
    """summer uniform of the North Korean People's Army: pullover shirt with standing collar and belt line, wide-thighed trousers, wrap leggings and canvas shoes"""
    T = cloth.sew(cloth.trousers(who, loose=.022, bottom='tuck', boot=.36, cut='breeches')); Tl, Th = cloth.drape(T); J = cloth.sew(cloth.jacket(who, over=[T], loose=.0155, length=.17, collar='stand', collar_h=.032, cuff='band', belt=True, flare=.16)); Jl, Jh = cloth.drape(J, over=[Tl]); B = cloth.sew(cloth.boots(who, height=.36, d=.0075, heel=.003, sole=.018))
    def jc(c): c.seams(skip=()); half(c); [c.pocket((.085 * k, 1.295), .115, .135, flap=.050) for k in (1, -1)]
    def tc(c): c.seams(); c.under(.73); patch(c, .50, .085)
    return [Part('jacket', Jl, Jh, jc, (1500, 700, 300), 1024, (.560, .520, .365), [Tl], mud=.6), Part('trousers', Tl, Th, tc, (900, 430, 200), 1024, (.545, .505, .355), [B], under=.73, mud=.8), Part('boots', B, None, wraps, (560, 260, 100), 512, (.200, .180, .140), [], rough=.92, wear=.5, mud=.6, vary=.03, zone=(.500, .465, .330), trim={'sole': (.17, .14, .11)})]
def half(c, y1=1.16, w=.036, buttons=(1.40, 1.31, 1.22)):
    """short button strip of a pullover shirt, in the middle of the chest"""
    G = c.G; y, x = c.P[..., 1] / G.k, c.P[..., 0] / G.k; m = (c.c > 0) & c.on('front'); d = np.maximum(np.abs(x) - w / 2, y1 - y); c.h += (.0022 * bake._ss(-d / .002 + .5) * m).astype(np.float32); c._stitch(np.where(m, d, 9.)); c.shade *= np.where(m, 1 - .30 * np.exp(-(np.maximum(d, 0) / .003) ** 2) * (d > -.0006), 1).astype(np.float32); c.h -= (.0016 * np.exp(-((x - w / 2 + .004) / .0012) ** 2) * m * (y > y1)).astype(np.float32); [c.button(c.at((.0035, k * G.k))) for k in buttons]
def patch(c, y, h):
    """reinforced knees"""
    G = c.G; q = c.P[..., 1] / G.k; m = (c.c > 0) & c.on('front'); d = np.abs(q - y) - h; c.h += (.0014 * bake._ss(-d / .002 + .5) * m).astype(np.float32); c._stitch(np.where(m, d, 9.))
def parka(who='man_kr'):
    """long winter parka of the UN and Republic of Korea troops with the hood on the back, waist cord, two chest and two skirt pockets; winter boots with rubber feet"""
    T = cloth.sew(cloth.trousers(who, loose=.024, bottom='tuck', boot=.24)); Tl, Th = cloth.drape(T); J = cloth.sew(cloth.jacket(who, over=[T], loose=.034, length=.33, rows=7, collar='hood', cuff='wide', belt=True, flare=.14)); Jl, Jh = cloth.drape(J, over=[Tl], bend=9., slack=(.03, .12)); B = cloth.sew(cloth.boots(who, height=.24, d=.0095, heel=.006))
    def jc(c): c.seams(collar=.008); c.placket(buttons=(1.36, 1.25, 1.14, .93, .82, .71), width=.045); [c.pocket((.110 * k, 1.27), .14, .17, flap=.060, bellows=True) for k in (1, -1)]; [c.pocket((.120 * k, .845), .17, .19, flap=.065, bellows=True) for k in (1, -1)]
    def tc(c): c.seams(); c.under(.57)
    def bc(c): laces(c); y = c.P[..., 1] / c.G.k; c.zone = (c.c > 0) & c.on('boot') & (y < .095 + .02 * np.clip(c.P[..., 2] / .1, -1, 1)); d = y - (.095 + .02 * np.clip(c.P[..., 2] / .1, -1, 1)); c.h += (.0018 * bake._ss(-d / .0025) * c.on('boot')).astype(np.float32); c.shade *= np.where(c.on('boot'), 1 - .3 * np.exp(-(d / .003) ** 2), 1).astype(np.float32)
    return [Part('jacket', Jl, Jh, jc, (1700, 780, 330), 1024, (.395, .390, .285), [Tl], mud=.5, lining=.86), Part('trousers', Tl, Th, tc, (760, 360, 170), 1024, (.385, .385, .285), [B], under=.57, mud=.8), Part('boots', B, None, bc, (560, 240, 90), 512, (.330, .235, .150), [Tl], rough=.65, wear=.8, mud=.5, vary=.03, weave=.008, zone=(.150, .125, .105), trim={'sole': (.09, .08, .07)})]
WHITE = (.830, .815, .765); SOCK = (.80, .79, .75)
def rubber(c, sock=SOCK):
    """Korean rubber shoes (gomusin): low boat-shaped shoe with a turned-up toe, cotton sock above"""
    G = c.G; y, z = c.P[..., 1] / G.k, c.P[..., 2]; L = [np.array(G.v[G.loops[f'sole_{s}']]) for s in S2]; z1 = max(l[:, 2].max() for l in L); z0 = min(l[:, 2].min() for l in L); m = (c.c > 0) & c.on('boot'); u = np.clip((z - z0) / (z1 - z0), 0, 1); e = y - np.interp(u, [0, .15, .45, .72, .86, 1.], [.074, .070, .056, .052, .070, .10]); c.zone = m & (e > 0); c.h += (.0020 * bake._ss(-e / .002 + .5) * m).astype(np.float32); c.shade *= np.where(m, 1 - .45 * np.exp(-(np.maximum(e, 0) / .0035) ** 2) * (e > -.001), 1).astype(np.float32)
def lapel(c, top=1.452, x0=.060, x1=-.046, y1=1.235, w=.046, band=.0135, paper=(.93, .92, .89)):
    """crossed collar of a Korean jacket: the wearer's left side lies over the right one; collar band with the white paper strip on its edge"""
    G = c.G; x, y = c.P[..., 0] / G.k, c.P[..., 1] / G.k; f = (c.c > 0) & (c.on('front') | c.on('collar'))
    def side(sg):      # distance to the line from the neck to the closing point, positive on the outer side
        a, b = np.array([x0 * sg, top]), np.array([x1 * sg, y1]); d = b - a; l = np.hypot(*d); t = np.array([d[0], d[1]]) / l; n = np.array([-t[1], t[0]]) * (1 if sg > 0 else -1); r = (x - a[0]) * n[0] + (y - a[1]) * n[1]; s = (x - a[0]) * t[0] + (y - a[1]) * t[1]; r = r + .010 * np.sin(np.clip(s / l, 0, 1) * np.pi); return r, s, l
    sm = lambda x: bake._ss(x / .0034 + .5); r, s, l = side(1); q, s2, _ = side(-1); over = f * sm(r) * (s < l + .004); under = f * (1 - sm(r)) * sm(q)      # soft masks: no steps at the edges
    for m, d, ss, edge in ((under, q, s2, f * (1 - sm(r))), (over, r, s, f * (s < l + .004))):
        e = lambda k, wd: np.exp(-((d - k) / wd) ** 2) * m; p = m * sm(band - d) * bake._ss((l * .74 - ss) / .004 + .5); c.h += (.0016 * bake._ss(d / .002) * bake._ss((w - d) / .002 + .5) * m + .0008 * p).astype(np.float32); c.shade *= (1 - .30 * e(w, .0022) - .18 * e(band, .0016)).astype(np.float32); c.shade *= (1 - .40 * np.exp(-(d / .0026) ** 2) * edge).astype(np.float32); c.paint(p, paper)
    k = np.exp(-(np.abs(r) / .0026) ** 2) * f * (s >= l) * (y > .9); c.shade *= (1 - .30 * k).astype(np.float32); c.h -= (.0010 * k).astype(np.float32)      # edge of the upper side runs down to the hem
def ribbons(J, who, under=(), knot=(-.040, 1.238), long=.27, short=.23, w=.036):
    """the two breast ribbons (goreum) tied once, as flat bands that lie on the jacket and, where they hang lower, on the garments under it"""
    x, y = knot; K = J.k; zf = cloth.relief([J, *under]); B = lambda n: [dict(spine_03=.55 - .45 * k / (n - 1), spine_02=.45 + .10 * k / (n - 1), spine_01=.35 * k / (n - 1)) for k in range(n)]; o = []
    def band(xs, ys, lift, w, W, thick):
        S = cloth.strip(who, np.c_[xs, ys, zf(xs * K, ys * K) / K + lift], w, W, lab='ribbon', thick=thick); i = np.arange(len(S.v)) % len(xs); S.v[:, 2] += zf(S.v[:, 0], S.v[:, 1]) - zf(xs[i] * K, ys[i] * K); return S      # the whole width follows the cloth
    for dx, l, li in ((.012, long, .0105), (-.022, short, .0070)):
        t = np.linspace(0, 1, 7); o.append(band(x + dx * t + .006 * np.sin(t * 5 + dx * 90), y - l * t, li + .003 * t, w * (.80 + .25 * t), B(7), .0012))
    t = np.linspace(-1, 1, 5); lx = x + .040 + .040 * t; o.append(band(lx, y + .004 + .012 * t, .009 + .010 * (1 - t * t), w * (.70 + .35 * t ** 2), dict(spine_03=.6, spine_02=.4), .0014)); return o
def jeogori(who, T, over, rib=True, **kw):
    """sewn and draped Korean jacket with ribbons -> light, fine"""
    J = cloth.jacket(who, over=over, collar='stand', belt=False, vneck=.05, **kw)
    if rib: J = cloth.join([J, *ribbons(J, who, over)])
    J = cloth.sew(J); b = J.copy(); Jl, Jh = cloth.drape(J, over=T, slack=(.04, .10), bend=5.)
    if rib: G = [Jl.copy(), Jh.copy(), *T]; [cloth.lay(x, [b, *over], G) for x in (Jl, Jh)]
    return Jl, Jh
def hanbok(who='man_kr'):
    """white cotton everyday clothes of Korean men: jeogori with crossed collar and ribbons, wide baji tied at the ankles, rubber shoes"""
    T = cloth.sew(cloth.trousers(who, loose=.056, bottom='band')); Tl, Th = cloth.drape(T, slack=(.05, .12), bend=5.); Jl, Jh = jeogori(who, [Tl], [T], loose=.028, length=.09, collar_h=.020, cuff='wide', flare=.05); B = cloth.sew(cloth.boots(who, height=.105, heel=0., sole=.012))
    def jc(c): c.seams(double=0, collar=0); lapel(c)
    def tc(c): c.seams(double=0); c.under(.81); y = c.P[..., 1] / c.G.k; k = (c.c > 0) & (np.abs(y - .150) < .011); d = np.abs(y - .150) - .011; c.h += (.0018 * bake._ss(-d / .002) * (c.c > 0)).astype(np.float32); c.shade *= np.where(c.c > 0, 1 - .30 * np.exp(-(d / .003) ** 2), 1).astype(np.float32)      # ankle ties
    return [Part('jacket', Jl, Jh, jc, (1500, 700, 300), 1024, WHITE, [Tl], mud=.20, wear=.2, vary=.022), Part('trousers', Tl, Th, tc, (900, 430, 200), 1024, (.815, .800, .750), [B], under=.81, mud=.38, wear=.2, vary=.022), Part('boots', B, None, rubber, (460, 210, 90), 512, (.86, .85, .82), [Tl], rough=.55, wear=.3, mud=.55, vary=.02, weave=.008, zone=SOCK, trim={'sole': (.72, .70, .66)})]
def chima(who='woman_kr'):
    """white jeogori and dark skirt of a Korean woman (calf length for walking and working), rubber shoes"""
    S = cloth.sew(cloth.skirt(who, top=1.20, bottom=.24, flare=.30, loose=.03)); Sl, Sh = cloth.drape(S, slack=(.22, .02), bend=3.); Jl, Jh = jeogori(who, [Sl], [S], loose=.018, length=0, end=1.13, collar_h=.018, cuff='open'); B = cloth.sew(cloth.boots(who, height=.15, heel=0., sole=.012))
    def jc(c): c.seams(double=0, collar=0); lapel(c, y1=1.215)
    def sc(c): c.seams(double=0)
    return [Part('jacket', Jl, Jh, jc, (1300, 620, 260), 1024, WHITE, [Sl], mud=.16, wear=.2, vary=.022), Part('skirt', Sl, Sh, sc, (900, 420, 170), 1024, (.170, .175, .215), [B], under=1.13, mud=.5, wear=.3, vary=.05, lining=1.10), Part('boots', B, None, rubber, (460, 210, 90), 512, (.86, .85, .82), [Sl], rough=.55, wear=.3, mud=.5, vary=.02, weave=.008, zone=SOCK, trim={'sole': (.72, .70, .66)})]
def student(who='man_kr'):
    """black school uniform with standing collar and five brass buttons, khaki wrap leggings, canvas shoes (volunteer students of 1950)"""
    T = cloth.sew(cloth.trousers(who, loose=.020, bottom='tuck', boot=.36)); Tl, Th = cloth.drape(T); J = cloth.sew(cloth.jacket(who, over=[T], loose=.018, length=.13, collar='stand', collar_h=.036, cuff='open', belt=False, flare=.05)); Jl, Jh = cloth.drape(J, over=[Tl], bend=6., slack=(.025, .10)); B = cloth.sew(cloth.boots(who, height=.36, d=.0075, heel=.003, sole=.018)); BR = (.74, .60, .30)
    def jc(c): c.seams(double=0); c.placket(buttons=(), width=.030); [c.button(c.at((.004, y * c.G.k), 'front_l'), .0088, .0030, BR) for y in (1.375, 1.265, 1.155, 1.045, .935)]; c.pocket((.090, 1.285), .105, .016, flap=0)
    def tc(c): c.seams(); c.under(.77)
    return [Part('jacket', Jl, Jh, jc, (1500, 700, 300), 1024, (.150, .155, .190), [Tl], mud=.35, wear=.8), Part('trousers', Tl, Th, tc, (900, 430, 200), 1024, (.150, .155, .185), [B], under=.77, mud=.6, wear=.8), Part('boots', B, None, wraps, (560, 260, 100), 512, (.170, .165, .165), [], rough=.92, wear=.5, mud=.5, vary=.03, zone=(.470, .440, .320), trim={'sole': (.20, .18, .16)})]
def summer(who='man_kr'):
    """thin cotton summer uniform of the Chinese People's Volunteers (1951-53): turn-down collar, four pockets, wrap leggings, canvas shoes"""
    T = cloth.sew(cloth.trousers(who, loose=.022, bottom='tuck', boot=.34)); Tl, Th = cloth.drape(T); J = cloth.sew(cloth.jacket(who, over=[T], loose=.0175, length=.145, collar='fold', collar_h=.028, cuff='open', belt=True, waist=.45, blouse=1.3, flare=.09)); Jl, Jh = cloth.drape(J, over=[Tl]); B = cloth.sew(cloth.boots(who, height=.34, d=.0075, heel=.002, sole=.018))
    def jc(c): c.seams(); c.placket(buttons=(1.375, 1.275, 1.175, 1.075, .93)); [c.pocket((.085 * k, 1.300), .110, .125, flap=.045) for k in (1, -1)]; [c.pocket((.118 * k, .935), .135, .12, flap=.045) for k in (1, -1)]
    def tc(c): c.seams(); c.under(.755)
    return [Part('jacket', Jl, Jh, jc, (1500, 700, 300), 1024, (.485, .470, .325), [Tl], mud=.6), Part('trousers', Tl, Th, tc, (900, 430, 200), 1024, (.475, .460, .320), [B], under=.755, mud=.8), Part('boots', B, None, wraps, (560, 260, 100), 512, (.240, .225, .180), [], rough=.92, wear=.5, mud=.6, vary=.03, zone=(.440, .420, .300), trim={'sole': (.22, .19, .15)})]
def m43(who='man_kr'):
    """field jacket M1943 of the UN and Republic of Korea troops: longer, four large pockets, waist cord, open collar; combat boots with buckled cuffs"""
    T = cloth.sew(cloth.trousers(who, loose=.023, bottom='tuck', boot=.245, calf=1.25)); Tl, Th = cloth.drape(T); J = cloth.sew(cloth.jacket(who, over=[T], loose=.024, length=.17, collar='fold', collar_h=.038, cuff='band', belt=True, waist=.55, blouse=1.35, flare=.10, vneck=.045)); Jl, Jh = cloth.drape(J, over=[Tl], bend=6., slack=(.03, .12)); B = cloth.sew(cloth.boots(who, height=.245, d=.0085, heel=.008))
    def jc(c): c.seams(); c.placket(buttons=(), width=.045); [c.pocket((.098 * k, 1.300), .135, .155, flap=.060, bellows=True) for k in (1, -1)]; [c.pocket((.118 * k, .930), .150, .150, flap=.062, bellows=True) for k in (1, -1)]
    def tc(c): c.seams(); c.under(.73); [c.pocket((.135 * k, .945, .06), .012, .15, flap=0, turn=18 * k) for k in (1, -1)]
    def bc(c):      # leather cuff with two buckles on the outside
        laces(c, .165); y = c.P[..., 1] / c.G.k; m = (c.c > 0) & c.on('boot'); d = .165 - y; c.h += (.0020 * bake._ss(-d / .0025) * m).astype(np.float32); c.shade *= np.where(m, 1 - .34 * np.exp(-(d / .003) ** 2), 1).astype(np.float32); x = np.abs(c.P[..., 0]) / c.G.k; R = people.get(c.G.who).rig; ax = R.P[IDX['calf_l'], 0] + (R.P[IDX['foot_l'], 0] - R.P[IDX['calf_l'], 0]) * .55
        for h in (.187, .222): q = np.abs(y - h) - .0065; s_ = m & (x > ax - .02); c.h += (.0016 * bake._ss(-q / .002 + .5) * s_).astype(np.float32); c.shade *= np.where(s_, 1 - .32 * np.exp(-(np.maximum(q, 0) / .0022) ** 2) * (q > -.001), 1).astype(np.float32); bk = s_ & (q < .002) & (np.abs(c.P[..., 2] - R.P[IDX['foot_l'], 2] - .025) < .010); c.paint(bk, (.62, .60, .52)); c.h += (.0012 * bk).astype(np.float32)
    return [Part('jacket', Jl, Jh, jc, (1500, 700, 300), 1024, (.365, .370, .270), [Tl], mud=.5), Part('trousers', Tl, Th, tc, (820, 400, 180), 1024, (.375, .378, .280), [B], under=.73, mud=.8), Part('boots', B, None, bc, (560, 240, 90), 512, (.285, .185, .115), [Tl], rough=.6, wear=.9, mud=.6, vary=.03, weave=.008, trim={'sole': (.10, .085, .075)})]
OUTFITS = {'field': dict(fn=field, ko='야전복'), 'quilted': dict(fn=quilted, ko='누비옷'), 'tunic': dict(fn=tunic, ko='여름 군복(북)'), 'parka': dict(fn=parka, ko='겨울 파카'), 'm43': dict(fn=m43, ko='야전 상의'), 'summer': dict(fn=summer, ko='여름 군복(중)'), 'student': dict(fn=student, ko='학생복'), 'hanbok': dict(fn=hanbok, ko='흰 바지저고리'), 'chima': dict(fn=chima, ko='치마저고리', base='woman_kr')}
# ------------------------------------------------------------------ build, save, load
class Outfit:
    def __init__(s, name, who, z, info): s.name, s.who, s.z, s.info = name, who, z, info; s.parts = info['parts']; d = f'{PUB}/{name}/'; s.tex = {p: {k: d + f'{p}_{k}.webp' for k in ('c', 'n', 'ao')} for p in s.parts}
    def mesh(s, level, part):
        """the garment on this body: dict(v, tri, n, uv, W)"""
        g = lambda k: s.z[f'{part}_{level}_{k}']; W = np.zeros((len(g('v')), NB)); np.put_along_axis(W, g('j').astype(int), g('w') / 255., 1); return cloth.refit(dict(v=g('v').astype(float), tri=g('tri').astype(np.int32), n=g('n') / 127., uv=g('uv').astype(float), W=W), s.who, s.info.get('base', 'man_kr'))
    def skin(s, level, parts=('head', 'hands', 'body', 'feet'), uv='mh', soft=None):
        G = cloth.Garment(); G.covers = np.unpackbits(s.z['covers'])[:19158].astype(bool); o = cloth.skin_left(s.who, level, [G], parts=parts, uv=uv, soft=soft, worn=[s.mesh(level, p) for p in s.parts])
        if 'skirt' in s.parts:      # the legs end 12 cm above the hem of the skirt and taper a little: more would come through the cloth in a run
            R = people.get(s.who).rig; K = R.height / 1.68; v = o['v'].copy(); W = o['W'].copy()
            for x, sg in (('l', 1), ('r', -1)):
                a, b = R.P[IDX['calf_' + x]], R.P[IDX['foot_' + x]]; m = np.where((v[:, 0] * sg > 0) & (np.abs(v[:, 0]) < .25 * K) & (v[:, 1] > .23 * K) & (v[:, 1] < .95 * K))[0]; y = np.minimum(v[m, 1], .36 * K); c = a + (b - a) * ((y - a[1]) / (b[1] - a[1]))[:, None]; f = 1 - .52 * np.clip((y / K - .215) / .065, 0, 1); q = m[v[m, 1] > .36 * K]; v[m, 0] = c[:, 0] + (v[m, 0] - c[:, 0]) * f; v[m, 2] = c[:, 2] + (v[m, 2] - c[:, 2]) * f; v[m, 1] = y; W[q] = 0; W[q, IDX['calf_' + x]] = 1
            o = dict(o, v=v, W=W)
        return o
def inner(p, L, uvs):
    """openings and insides of the near and middle level: rim, lining and a dark disc in cuffs, hem, collar and boot tops, a full lining below the height p.lining"""
    G = p.L; R = people.get(G.who).rig; o = []; dark, shade = uvs
    for k, l in G.loops.items():
        if k.startswith('cuff_'): o.append((l, R.P[IDX['lowerarm_' + k[-1]]] - R.P[IDX['hand_' + k[-1]]], .0042, .024, 1, 'cuff'))
        elif k == 'neck': 0      # the skin goes on 5.5 cm under the collar, that closes it
        elif k == 'hem': o.append((l, (0, 1, 0), .0045, .045, 1, 'hem'))      # short: a deep straight lining would cut through the folds
        elif k.startswith('top_'): o.append((l, (0, -1, 0), .0035, .008, 2, 'top'))
        elif k.startswith('end_') and getattr(G, 'bottom', '') == 'straight': o.append((l, (0, 1, 0), .004, .035, 1, 'end'))
    for j, m in enumerate(L):
        add = []; first = {}
        for i_, s_ in enumerate(m['src']): first.setdefault(int(s_), i_)
        for l, ax, wall, depth, rim, k_ in o:
            ids = [x for x in l if x in first]      # the points of this level on the edge, in order
            if j == 2 and rim < 2 or len(ids) < 3: continue      # far: only the boot tops are closed
            ax = unit(np.asarray(ax, float)); P = G.v[ids]; W = G.W[ids]; n = len(ids); r = P - P.mean(0); r -= np.outer(r @ ax, ax); u = unit(r); a = P - u * wall * G.k; b = a + ax * depth * G.k; b += (b.mean(0) - b) * .06; nx = np.roll(np.arange(n), -1); I = np.arange(n); V, N, UV, T, WW = [], [], [], [], []; off = 0
            lit = u if k_ in ('hem', 'end') else -u      # the lining of a hem is lit like the outside: where a fold shows it, it looks like cloth in the shade and not like a hole
            def band(p0, p1, nr, uv, ns=None):
                nonlocal off
                t = np.concatenate([np.c_[I, nx, n + nx], np.c_[I, n + nx, n + I]]); v = np.r_[p0, p1]; c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); bad = (c * np.r_[nr, nr][t[:, 0]]).sum(1) < 0; t[bad] = t[bad][:, ::-1]; ns = nr if ns is None else ns; V.append(v); N.append(np.r_[ns, ns]); UV.append(np.tile(uv, (2 * n, 1))); T.append(t + off); WW.append(np.r_[W, W]); off += 2 * n
            if rim and j < 2:
                if j == 0: band(P, a, np.tile(-ax, (n, 1)), shade); band(a, b, -u, shade, lit)
                else: band(P, b, -u, shade, lit)
            v = np.r_[b, b.mean(0)[None]]; t = np.c_[I, nx, np.full(n, n)]; nr = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]).sum(0); t = t[:, ::-1] if nr @ ax > 0 else t; V.append(v); N.append(np.tile(-ax, (n + 1, 1))); UV.append(np.tile(shade if p.canvas is wraps else dark, (n + 1, 1))); T.append(t + off); WW.append(np.r_[W, W.mean(0)[None]])
            add.append(dict(v=np.concatenate(V), n=np.concatenate(N), uv=np.concatenate(UV), tri=np.concatenate(T), W=np.concatenate(WW)))
        if p.lining and j < 2:
            y = m['v'][:, 1] / G.k; t = m['tri']; c = m['v'][t].mean(1); fn = np.cross(m['v'][t[:, 1]] - m['v'][t[:, 0]], m['v'][t[:, 2]] - m['v'][t[:, 0]]); ctr = np.array([0, 0, m['v'][y < p.lining][:, 2].mean()]); f = (y[t] < p.lining).all(1) & (((c - ctr) * fn * [1, 0, 1]).sum(1) > 0); ids, inv = np.unique(t[f], return_inverse=True); add.append(dict(v=m['v'][ids] - m['n'][ids] * .003 * G.k, tri=inv.reshape(-1, 3)[:, ::-1].astype(np.int32), n=-m['n'][ids], W=m['W'][ids], uv=m['uv'][ids]))
        for a in add: b = len(m['v']); m.update(v=np.r_[m['v'], a['v']], n=np.r_[m['n'], a['n']], W=np.r_[m['W'], a['W']], uv=np.r_[m['uv'], a['uv']], tri=np.r_[m['tri'], a['tri'] + b].astype(np.int32))
def tuck(L, J, y0, k):
    """the garment L (three levels) disappears under the edge of the garment J (its height is about y0): what is far inside is cut away, the rest is pushed in, deeper where the meshes are coarse, and takes the weights of J, so that the two move together in every pose"""
    cut = (.06, .055, .03 if y0 < .62 else .058)                                # hidden length: a long coat swings over the thighs, a short jacket must not show the sky when it rises
    for j, (l, m) in enumerate(zip(L, J)):
        t = m['tri']; e, c = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0, return_counts=True); b = np.unique(e[c == 1]); h = m['v'][b]; o = m['v'][:, [0, 2]].mean(0); h = h[(np.abs(h[:, 1] / k - y0) < .09) & (np.hypot(*(h[:, [0, 2]] - o).T) < .24 * k)]; v = l['v']      # (not the cuffs, which hang at the same height)
        if len(h) > 2: f = lambda x: unit(x[:, [0, 2]] - o); hy = h[:, 1][cKDTree(f(h)).query(f(v), k=3)[1]].min(1)      # height of the edge on this side of the body
        else: hy = np.full(len(v), y0 * k)
        y = (v[:, 1] - hy) / k; b = np.clip((y + .07) / .07, 0, 1); b = (b * b * (3 - 2 * b))[:, None]; d, i = cKDTree(m['v']).query(v, k=4); w = 1 / (d + .01 * k) ** 2; w /= w.sum(1, keepdims=True); l['W'] = l['W'] * (1 - b) + (m['W'][i] * w[..., None]).sum(1) * b
        v = v - l['n'] * ((.015 * np.clip(y / .035, 0, 1) + (0, .006, .018 if y0 < .62 else .012)[j] * np.clip((y + .02) / .04, 0, 1)) * k)[:, None]; v[:, 1] -= np.maximum(y - cut[j], 0) * k; l['v'] = v; l['tri'] = l['tri'][~(y[l['tri']] > cut[j]).all(1)]
def sock(L, B, G):
    """trouser ends inside boots or leg wraps G (levels B): they reach 3.5 cm inside all around, move with the boots and lie further in where the meshes are coarse, so that no gap opens when the knee bends"""
    k = G.k; wall = np.unique(G.q[~np.isin(G.lab, ('hem', 'sole'))]); nb = G.normals()[wall]; tr = cKDTree(G.v[wall])
    for j, (l, m) in enumerate(zip(L, B)):
        v = l['v'].copy()
        for s, sg in (('l', 1), ('r', -1)):
            r = G.v[G.loops['top_' + s]]; c = r.mean(0); f = lambda x: unit((x - c)[:, [0, 2]]); a = np.where((v[:, 0] * sg > 0) & (v[:, 1] < c[1] + .12 * k) & (np.hypot(*(v - c)[:, [0, 2]].T) < .13 * k))[0]; hy = r[:, 1][cKDTree(f(r)).query(f(v[a]), k=3)[1]].min(1)      # height of the boot top on this side of the leg
            y = v[a, 1]; y0 = y.min(); y = y - np.maximum(y0 - (hy - .035 * k), 0) * np.clip((y0 + .055 * k - y) / (.05 * k), 0, 1); e = (hy - y) / k; b = np.clip((e + .05) / .05, 0, 1); b = (b * b * (3 - 2 * b))[:, None]
            q = np.where(m['v'][:, 0] * sg > 0)[0]; h, i = cKDTree(m['v'][q]).query(v[a], k=4); w = 1 / (h + .01 * k) ** 2; w /= w.sum(1, keepdims=True); l['W'][a] = l['W'][a] * (1 - b) + (m['W'][q[i]] * w[..., None]).sum(1) * b
            x = v[a].copy(); x[:, 1] = y; h, i = tr.query(x, k=4); w = 1 / (h + .006 * k) ** 2; w = (w / w.sum(1, keepdims=True))[..., None]; o = unit((nb[i] * w).sum(1)); g = ((x - (G.v[wall[i]] * w).sum(1)) * o).sum(1) + (.006 + .004 * j) * k      # how far it stands outside of the layer 6 mm under the boot surface
            l['v'][a] = x - o * (np.maximum(g, 0) * np.clip((e + .012) / .012, 0, 1))[:, None]
BELT = dict(field=1., tunic=1., m43=1., summer=1., parka=1.15, quilted=1.3)      # outfits worn with a belt (height 1.012 m on a person of 1.68 m, the height of the belts of game 2) and the depth of its folds
CRISP = dict(field=(1.6, .15, .08, .6), m43=(1.6, .15, .08, .6), student=(1.5, .15, .08, .6), tunic=(1.35, .08, .06, .6), summer=(1.35, .08, .06, .6), hanbok=(1.2, 0., .05, .6, .75), chima=(1.2, 0., .05, .6, .9), parka=(1.1, 0., .05, .6), quilted=(.7, 0., -.06, .85, .6), boots=(.6, 0., .05))      # how sharp the creases are drawn: bake.finish(k, km, kc[, even, flat])
def flare(L, k, out=.012, y0=.985):
    """below the belt the jacket stands off: the belt line stays where it is, the skirt of the jacket gets wider"""
    for l in L:
        v = l['v']; r = np.hypot(v[:, 0], v[:, 2]); m = r < .26 * k; t = np.clip((y0 - v[:, 1] / k) / .055, 0, 1); f = out * k * t * t * (3 - 2 * t); s = out * k * 6 * t * (1 - t) / (.055 * k); d = np.stack([v[:, 0], 0 * r, v[:, 2]], 1) / np.maximum(r, 1e-6)[:, None]; n = l['n']
        l['v'] = v + d * (f * m)[:, None]; l['n'] = unit(n + np.array([0, 1., 0]) * (s * (n * d).sum(1) * m)[:, None])
def _finish(name, d, p, L, dark):
    """crisp folds in the stored pictures (bake.finish) -> uv of the even patch for ribbons, or None"""
    b = dict(y0=1.012, k=p.L.k, amp=BELT[name]) if name in BELT and p.name == 'jacket' else None; kw = dict(zip(('k', 'km', 'kc', 'even', 'flat'), CRISP['boots' if p.name == 'boots' else name if name in CRISP else 'tunic'])); rb = np.isin(L[0]['src'], bake.ribbon_points(p.L))[L[0]['tri']].all(1); return bake.finish_files(f'{d}/{p.name}', L[0]['tri'][~rb], L[0]['uv'], L[0]['v'], belt=b, arms=.165 * p.L.k if p.name == 'jacket' and name != 'quilted' else None, plain=np.asarray(p.base) * .98 if rb.any() else None, avoid=dark, hole=np.asarray(p.base) * .50, **kw)
def _kept(d, p, L, sure=False):
    """the pictures of the last build still fit this garment -> uv of its dark spot, otherwise None"""
    f = f'{d}/mesh.npz'; dk = json.load(open(d + '/info.json')).get('dark', {}).get(p.name) if os.path.exists(d + '/info.json') else None
    if sure and dk: return np.array(dk[0]), np.array(dk[1])
    if not (os.path.exists(f) and all(os.path.exists(f'{d}/{p.name}_{x}.webp') and os.path.getsize(f'{d}/{p.name}_{x}.webp') for x in ('c', 'n', 'ao'))): return None
    z = np.load(f)
    if f'{p.name}_near_uv' not in z: return None
    u, c = np.unique(z[f'{p.name}_near_uv'].round(5), axis=0, return_counts=True); a = set(map(tuple, u.round(4))); new = [tuple(x) for x in L[0]['uv'][~np.isin(L[0]['src'], bake.ribbon_points(p.L))].astype(np.float32).round(5).round(4)]
    if np.mean([x in a for x in new]) < .98: return None
    if dk: return np.array(dk[0]), np.array(dk[1])
    s = u[np.argsort(-c)[:2]]; s = s[np.argsort(-s[:, 0])]; return (s[0], s[1]) if np.sort(c)[-2] > 5 else (new[0], new[0])
def build(name, who=None, verbose=True, paint=True):
    """makes the outfit from the pattern and saves meshes and textures into pub/outfits/<name>/. paint='auto': keeps the pictures of the last build when the pattern is the same and makes only the meshes again (much faster); 'keep': without checking"""
    import time; t0 = time.time(); who = who or OUTFITS[name].get('base', 'man_kr'); d = f'{PUB}/{name}'; os.makedirs(d, exist_ok=True); P = OUTFITS[name]['fn'](who); out, info = {}, dict(ko=OUTFITS[name]['ko'], base=who, parts=[], tris={}, rough={}, dark={}, finish={}, plain={}); old = json.load(open(d + '/info.json')) if os.path.exists(d + '/info.json') else {}; cov = np.zeros(19158, bool); LV = {}
    for p in P:
        L = LV[p.name] = bake.lods(p.L, p.tris, drop=p.drop, rw=p.rw); duv = _kept(d, p, L, paint == 'keep') if paint in ('auto', 'keep') else None; cov |= p.L.covers; new = duv is None
        if duv is None:
            H = p.H or cloth.subdivide(cloth.subdivide(p.L)); c = bake.Canvas(H, p.size)
            if p.canvas: p.canvas(c)
            m = bake.maps(p.L, H, p.size, near=L[0], canvas=c, around=p.around); duv = bake.dark_spot(m); bake.save(m, f'{d}/{p.name}', base=p.base, **p.col)
        elif verbose: print(f'{name}/{p.name}: pictures kept', flush=True)
        pl = _finish(name, d, p, L, duv) if new or not old.get('finish', {}).get(p.name) else old.get('plain', {}).get(p.name)
        if pl is not None: info['plain'][p.name] = [round(float(x), 5) for x in pl]; bake.flat_bands(p.L, L, pl, p.size)
        info['dark'][p.name] = [np.round(x, 5).tolist() for x in duv]; info['finish'][p.name] = 1
    if name in BELT: flare(LV['jacket'], P[0].L.k)
    for p in P:
        if p.under: tuck(LV[p.name], LV[P[0].name], p.under, p.L.k)
        if getattr(p.L, 'tucked', 9.) < 5: sock(LV[p.name], LV['boots'], next(q.L for q in P if q.name == 'boots'))
    for p in P:
        L = LV[p.name]; inner(p, L, [np.array(x) for x in info['dark'][p.name]]); info['parts'].append(p.name); info['rough'][p.name] = p.rough; info['tris'][p.name] = [len(l['tri']) for l in L]
        for lv, l in zip(LEVELS, L):
            j = np.argsort(-l['W'], 1)[:, :4]; w = np.take_along_axis(l['W'], j, 1); w = np.round(w / w.sum(1, keepdims=True) * 255); w[:, 0] += 255 - w.sum(1)
            for k, a in dict(v=l['v'].astype(np.float32), tri=l['tri'].astype(np.uint16), n=np.round(l['n'] * 127).astype(np.int8), uv=l['uv'].astype(np.float32), j=j.astype(np.uint8), w=w.astype(np.uint8)).items(): out[f'{p.name}_{lv}_{k}'] = a
        if verbose: print(f'{name}/{p.name}: {info["tris"][p.name]} triangles, {time.time() - t0:.0f} s', flush=True)
    out['covers'] = np.packbits(cov); np.savez_compressed(f'{d}/mesh.npz', **out); json.dump(info, open(f'{d}/info.json', 'w'), ensure_ascii=False, indent=1); return load(name, who)
def load(name, who=None):
    d = f'{PUB}/{name}'
    if not os.path.exists(d + '/mesh.npz'): return build(name)
    info = json.load(open(d + '/info.json')); return Outfit(name, who or info.get('base', 'man_kr'), np.load(d + '/mesh.npz'), info)
def write(name, who, path, levels=LEVELS, eyes=True):
    """dressed character as one GLB: nodes near, mid, far, each with one mesh per part (materials are named like the parts; the textures stay beside it as files)"""
    import check, lib; from glb import GLB
    o = load(name, who); p = people.get(who); g = GLB(); sc = g.node(who, scale=[round(p.scale, 5)] * 3, extras={'skel': p.skel, 'height': p.height, 'outfit': name}); g.skeleton(p.rig, sc); sk = g.skin(p.rig); M = {x: g.material(x, (1, 1, 1, 1), o.info['rough'][x]) for x in o.parts}; ms = g.material('skin', (1, 1, 1, 1), .75); me = g.material('eye', (1, 1, 1, 1), .25)
    for l in levels:
        n = g.node(l, sc); s = o.skin(l); ps = [g.prim(m['v'], m['tri'], m['n'], m['uv'], m['W'], None, M[x], quant=False) for x in o.parts for m in (o.mesh(l, x),)] + [g.prim(s['v'], s['tri'], s['n'], s['uv'], s['W'], lib.plain_colors(who, s), ms)]
        if eyes and l != 'far': e = people.eyes(who); ps.append(g.prim(e['v'], e['tri'], e['n'], None, e['W'], lib.eye_colors(e), me))
        g.mesh(ps, l + '_mesh', sk, n)
    return g.save(path)
if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if a[0] != '-'] or OUTFITS: build(n, paint=True if '--paint' in sys.argv else 'auto')
