"""그림 한 장(atlas 2048): 자리 배치와 재질 붓. 자리마다 색 c(sRGB 0..1), 높이 h(화소 단위), 거칠기 r, 금속 m, 그늘 a 를 그린다.
띠 자리(strip)는 왼쪽 3/4 이 한 바퀴이고 오른쪽 1/4 은 처음과 같다(core.wrap)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
SIZE = 2048; PAD = 3; SS = 2
R = {}       # 이름 -> (w, h, strip)
P = {}       # 이름 -> 붓
def region(name, w, h, strip=False):
    def f(fn): R[name] = (w, h, strip); P[name] = fn; return fn
    return f
def layout(names=None, size=SIZE):
    """선반 채우기: 높은 것부터. -> {이름: (x,y,w,h)}"""
    o = {}; it = sorted((n for n in (names or R)), key=lambda n: (-R[n][1], -R[n][0], n)); shelves = []; y = 0
    for n in it:
        w, h, _ = R[n]; W, H = w + 2 * PAD, h + 2 * PAD; best = None
        for s in shelves:
            if s[1] >= H and s[2] + W <= size and (best is None or s[1] < best[1]): best = s
        if best is None: best = [y, H, 0]; shelves.append(best); y += H
        o[n] = (best[2] + PAD, best[0] + PAD, w, h); best[2] += W
    if y > size: raise SystemExit(f'그림 자리가 넘침: {y} > {size}')
    return o, y
# ------------------------------------------------------------------ 붓
def rng(s): return np.random.default_rng(abs(hash(s)) % (2 ** 31) if isinstance(s, str) and False else (sum(ord(c) * 31 ** i for i, c in enumerate(str(s))) % (2 ** 31)))
def noise(w, h, cx, cy, seed=0, oct=3, tile=False, gain=.5):
    """부드러운 얼룩 -1..1. cx, cy = 가로·세로 칸 수. tile = 가로로 이어짐"""
    r = rng(seed); o = np.zeros((h, w)); a, k = 1., 0.
    for _ in range(oct):
        nx, ny = max(2, int(round(cx))), max(2, int(round(cy))); g = r.uniform(-1, 1, (ny + 3, nx + (0 if tile else 3))); g = np.c_[g, g[:, :4]] if tile else g; Y, X = np.meshgrid((np.arange(h) + .5) / h * ny + 1, (np.arange(w) + .5) / w * nx + 1, indexing='ij'); o += a * map_coordinates(g, [Y, X], order=3, mode='nearest'); k += a; a *= gain; cx *= 2.1; cy *= 2.1
    return np.clip(o / k * 1.5, -1, 1)
def white(w, h, seed=0, s=0.): n = rng(seed).normal(0, 1, (h, w)); return n if not s else (lambda g: g / g.std())(gaussian_filter(n, s, mode='wrap'))
def ss(x, a=0., b=1.): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def col(*c): return np.array(c[0] if len(c) == 1 else c, float)
def mix(a, b, k): k = np.asarray(k, float); k = k[..., None] if k.ndim == 2 else k; return a * (1 - k) + b * k
def uv(w, h): return np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
def full(w, h, c): return np.broadcast_to(col(c), (h, w, 3)).copy()
def out(c, h=None, r=.85, m=0., a=1.):
    H, W = c.shape[:2]; f = lambda x: np.broadcast_to(np.asarray(x, float), (H, W)).copy(); return dict(c=np.clip(c, 0, 1), h=f(0. if h is None else h), r=np.clip(f(r), .05, 1), m=np.clip(f(m), 0, 1), a=np.clip(f(a), 0, 1))
def tileable(fn):
    """띠 붓: 한 바퀴(폭의 3/4)를 그리고 처음을 이어 붙인다"""
    def g(w, h):
        k = int(round(w * .75)); o = fn(k, h); return {n: np.concatenate([x, x[:, :w - k]], 1) for n, x in o.items()}
    return g
def strip(name, w, h): return lambda fn: region(name, w, h, True)(tileable(fn))
def scratches(w, h, n, seed=0, ln=(.03, .2), wd=1, ang=None, tile=False):
    """긁힌 줄 0..1"""
    r = rng(seed); im = Image.new('L', (w * 2, h * 2), 0); d = ImageDraw.Draw(im); L = max(w, h) * 2
    for _ in range(n):
        x, y = r.uniform(0, w * 2), r.uniform(0, h * 2); a = r.uniform(0, 2 * np.pi) if ang is None else ang + r.normal(0, .25); l = r.uniform(*ln) * L; b = r.uniform(-.3, .3); p = [(x + np.cos(a + b * t) * l * t, y + np.sin(a + b * t) * l * t) for t in np.linspace(0, 1, 5)]
        for o in ((0,) if not tile else (-2 * w, 0, 2 * w)): d.line([(q[0] + o, q[1]) for q in p], fill=int(r.uniform(90, 255)), width=wd)
    return np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
def splat(w, h, n, r0, r1, seed=0, soft=.5):
    """작은 얼룩점 0..1"""
    r = rng(seed); o = np.zeros((h, w)); Y, X = np.mgrid[0:h, 0:w]
    for _ in range(n):
        x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(r0, r1); a, b, c_, d_ = int(max(0, y - 2 * q)), int(min(h, y + 2 * q + 1)), int(max(0, x - 2 * q)), int(min(w, x + 2 * q + 1))
        if b <= a or d_ <= c_: continue
        d = np.hypot(X[a:b, c_:d_] - x, (Y[a:b, c_:d_] - y) * r.uniform(.7, 1.4)) / q; o[a:b, c_:d_] = np.maximum(o[a:b, c_:d_], ss(1 + soft - d, 0, soft) * r.uniform(.4, 1))
    return o
def edge(w, h, px):
    """네 변까지의 거리로 만든 테두리 0..1 (px 화소 폭)"""
    x = np.minimum(np.arange(w) + .5, w - np.arange(w) - .5); y = np.minimum(np.arange(h) + .5, h - np.arange(h) - .5); return np.minimum(x[None], y[:, None]) / px
def rectd(w, h, x0, y0, x1, y1, rad=0.):
    """둥근 네모까지의 거리(안쪽 음수, 화소). 좌표는 0..1"""
    X, Y = np.arange(w) + .5, np.arange(h) + .5; qx = np.abs(X[None] - (x0 + x1) / 2 * w) - (x1 - x0) / 2 * w + rad; qy = np.abs(Y[:, None] - (y0 + y1) / 2 * h) - (y1 - y0) / 2 * h + rad; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rad
def dirt(c, k, seed=0, dc=(.33, .28, .21), cells=5):
    h, w = c.shape[:2]; n = noise(w, h, cells * w / max(w, h) + 1, cells * h / max(w, h) + 1, 'd' + str(seed), 4); return mix(c, col(dc), np.clip((n * .5 + .35) * k, 0, .8))
def stitchline(d, off, X, pitch, wd=1.1):
    """가장자리에서 off 화소 안쪽의 박음질: (홈, 실)"""
    g = np.exp(-((d + off) / wd) ** 2); s = g * (np.sin(X * 2 * np.pi / pitch) > -.35); return g, s
def weave(w, h, seed, fx, fy, k=.5):
    """짜임: 가로·세로 실"""
    X, Y = np.meshgrid(np.arange(w), np.arange(h)); return (np.sin(X * 2 * np.pi / fx) * .5 + np.sin(Y * 2 * np.pi / fy) * .5) * k + white(w, h, seed, .6) * (1 - k)
def cloth(w, h, c, seed, vary=.10, dirty=.35, fold=.0, tile=False, wv=(3.1, 3.1), rough=.95):
    n = noise(w, h, 4 * w / max(w, h) + 1, 4 * h / max(w, h) + 1, seed, 4, tile); f = weave(w, h, seed, *wv); b = full(w, h, c) * (1 + vary * n + .035 * f)[..., None]; b = mix(b, col(.36, .31, .23), np.clip(noise(w, h, 3 * w / max(w, h) + 1, 3 * h / max(w, h) + 1, str(seed) + 'x', 4, tile) * .5 + .15, 0, 1) * dirty); return b, f * .22
# ------------------------------------------------------------------ 재질 띠와 판
def wood(c0, c1, seed, gloss=.55, wear=.5):
    def f(w, h):
        X, Y = uv(w, h); wob = noise(w, h, 5, 2, seed + 'w', 3, True); g = noise(w, h, 9, h / 2.4, seed, 3, True, .7); rg = np.sin((Y * 7 + wob * 1.3 + noise(w, h, 4, 3, seed + 'r', 2, True) * .8) * 2 * np.pi); f2 = noise(w, h, 26, h / 1.3, seed + 'f', 2, True); k = np.clip(.5 + .30 * g + .20 * rg + .12 * f2, 0, 1); c = mix(col(c0), col(c1), k); c = np.broadcast_to(c, (h, w, 3)).copy(); pore = np.clip(f2 - .55, 0, 1) * 2; c *= (1 - .45 * pore)[..., None]
        use = np.clip(noise(w, h, 6, 3, seed + 'u', 3, True) * .8 + .1, 0, 1); c = mix(c, c * .55, use * .55); sc = scratches(w, h, 26, seed + 's', (.01, .07), 2, None, True); c = mix(c, np.minimum(c * 1.7 + .06, 1), sc * .45 * wear); dent = splat(w, h, 16, 1.5, 4, seed + 'p'); c = mix(c, c * .45, dent * .55); return out(c, g * .7 + rg * .25 - pore * .9 - dent * 1.6 - sc * .7, gloss + .16 * use - .1 * k + .2 * sc)
    return f
strip('wood_us', 512, 96)(wood((.235, .135, .080), (.40, .25, .150), 'us', .56))
strip('wood_su', 512, 96)(wood((.300, .145, .065), (.52, .285, .135), 'su', .47, .7))
strip('wood_raw', 256, 64)(wood((.40, .30, .20), (.60, .48, .34), 'raw', .9, .3))
def steel(c0, seed, metal, rough, bright=.55, rust=.25, flat=False):
    def f(w, h):
        n = noise(w, h, 6, 3, seed, 4, not flat); fine = white(w, h, seed, .7); c = full(w, h, c0) * (1 + .20 * n + .05 * fine)[..., None]; sc = scratches(w, h, 60 if not flat else 34, seed + 's', (.01, .10), 1, None, not flat); hi = col(.52, .52, .51); k = sc * .5 * bright
        if flat: e = np.clip(1.15 - edge(w, h, w * .030), 0, 1) * np.clip(.62 + .8 * noise(w, h, 14, 9, seed + 'e', 3), 0, 1); k = np.maximum(k, e * bright * 1.35)
        else: Y = uv(w, h)[1]; q = np.clip(noise(w, h, 24, 4, seed + 'e', 3, True) * .9 - .25, 0, 1); k = np.maximum(k, q * .55 * bright)
        c = mix(c, hi, np.clip(k, 0, 1)); ru = np.clip(noise(w, h, 9, 5, seed + 'r', 4, not flat) * 1.4 - .55, 0, 1) * rust; c = mix(c, col(.30, .17, .10), ru); return out(c, fine * .10 - sc * .5 - ru * .4, rough + .14 * n - .16 * k + .35 * ru, metal * (1 - .75 * ru))
    return f
strip('steel', 256, 64)(steel((.155, .160, .170), 'bl', .62, .42)); region('steel_p', 128, 96)(steel((.165, .170, .178), 'blp', .62, .44, flat=True))
strip('park', 256, 64)(steel((.215, .222, .205), 'pk', .45, .60, .45, .12)); region('park_p', 128, 96)(steel((.222, .230, .212), 'pkp', .45, .60, .55, .12, True))
strip('paint', 256, 64)(steel((.265, .285, .195), 'pt', .12, .68, .30, .3)); region('paint_p', 128, 96)(steel((.270, .290, .200), 'ptp', .12, .68, .40, .3, True))
strip('brass', 128, 32)(steel((.42, .335, .180), 'br', .6, .46, .5, .2))
region('dark', 32, 32)(lambda w, h: out(full(w, h, (.045, .043, .040)) * (1 + .15 * noise(w, h, 3, 3, 'dk'))[..., None], 0, .95))
def webbing(c0, seed, dirty=.45):
    def f(w, h):
        X, Y = np.meshgrid(np.arange(w), np.arange(h)); y = (np.arange(h) + .5) / h; rib = np.sin(X * 2 * np.pi / 6.0) * .5 + np.sin(X * 2 * np.pi / 12 + Y * 2 * np.pi / 4) * .5; n = noise(w, h, 7, 2, seed, 4, True); c = full(w, h, c0) * (1 + .09 * n + .06 * rib)[..., None]; e = np.minimum(y, 1 - y)[:, None] * np.ones((1, w)); s = np.exp(-((e - .14) / .022) ** 2); st = s * (np.sin(X * 2 * np.pi / 9) > -.3); c = c * (1 - .22 * s)[..., None]; c = mix(c, col(c0) * 1.25, st * .5); ed = np.clip(1 - e / .05, 0, 1); c = mix(c, np.minimum(col(c0) * 1.35 + .05, 1), ed * np.clip(n + .3, 0, 1) * .5); c = mix(c, col(.31, .26, .19), np.clip(noise(w, h, 5, 2, seed + 'd', 4, True) * .6 + .15, 0, 1) * dirty); return out(c, rib * .5 - s * 1.2 + st * .9, .95)
    return f
strip('web', 256, 48)(webbing((.47, .455, .330), 'wk')); strip('web_g', 256, 48)(webbing((.330, .345, .240), 'wg')); strip('web_w', 128, 48)(webbing((.70, .67, .58), 'ww', .5))
def leather(c0, seed, dirty=.35, flat=False):
    def f(w, h):
        X = np.meshgrid(np.arange(w), np.arange(h))[0]; n = noise(w, h, 6, 3, seed, 4, not flat); p = noise(w, h, w / 5, h / 5, seed + 'p', 2, not flat); c = full(w, h, c0) * (1 + .16 * n + .07 * p)[..., None]; cr = np.clip(1 - np.abs(noise(w, h, 9, 5, seed + 'c', 3, not flat)) * 9, 0, 1); c *= (1 - .22 * cr)[..., None]
        e = np.clip(edge(w, h, 1), 0, 99) if flat else np.minimum(np.arange(h) + .5, h - np.arange(h) - .5)[:, None] * np.ones((1, w)); q = h * .11; s = np.exp(-((e - q) / 1.3) ** 2); st = s * (np.sin(X * 2 * np.pi / 7) > -.2); c = c * (1 - .35 * s)[..., None]; c = mix(c, col(.55, .45, .30), st * .55); wr = np.clip(1 - e / (h * .06), 0, 1) * np.clip(.55 + noise(w, h, 16, 4, seed + 'e', 3, not flat), 0, 1); c = mix(c, np.minimum(col(c0) * 1.9 + .06, 1), wr * .55); return out(dirt(c, dirty * .6, seed), p * .35 - cr * .9 - s * 1.1 + st * .7, .56 + .12 * n + .1 * wr)
    return f
strip('leather', 256, 48)(leather((.300, .180, .105), 'lb')); region('leather_p', 128, 128)(leather((.290, .175, .105), 'lbp', .35, True)); strip('leather_k', 128, 32)(leather((.12, .105, .095), 'lk', .3))
def cloth_strip(c0, seed, dirty=.35, vary=.10, wv=(3.1, 3.1)):
    def f(w, h): c, g = cloth(w, h, c0, seed, vary, dirty, tile=True, wv=wv); return out(c, g, .96)
    return f
strip('cloth_nk', 256, 128)(cloth_strip((.500, .435, .285), 'cnk')); strip('cloth_od', 256, 128)(cloth_strip((.375, .380, .265), 'cod')); strip('cloth_pva', 256, 128)(cloth_strip((.475, .420, .270), 'cpv'))
strip('canvas', 256, 128)(cloth_strip((.420, .415, .290), 'cvs', .45, .12, (2.6, 2.6)))
def wool(c0, seed, stripe=None):
    def f(w, h):
        n = noise(w, h, 6, 4, seed, 4, True); fz = white(w, h, seed, .8) * .5 + white(w, h, seed + 'z', 1.6) * .5; c = full(w, h, c0) * (1 + .12 * n + .07 * fz)[..., None]
        if stripe is not None: y = uv(w, h)[1]; c = mix(c, col(stripe), (np.abs(y - .16) < .035) * .7)
        return out(dirt(c, .35, seed), fz * .55, 1.)
    return f
strip('wool_nk', 256, 128)(wool((.375, .325, .250), 'wnk')); strip('wool_us', 256, 128)(wool((.300, .285, .190), 'wus', (.20, .19, .12)))
# ------------------------------------------------------------------ 주머니와 작은 것
@region('pouch_us', 128, 128)
def _pouch_us(w, h):
    """M1923 탄띠 주머니 한 칸: 덮개와 똑딱단추"""
    c, g = cloth(w, h, (.455, .440, .315), 'pus', .10, .40, wv=(3, 6)); X = np.meshgrid(np.arange(w), np.arange(h))[0]; y = (np.arange(h) + .5)[:, None] / h * np.ones((1, w)); d = rectd(w, h, .03, .03, .97, .58, 14); fl = ss(-d / 3 + .5); hh = g + 3.2 * fl; sh = np.exp(-(np.maximum(d, 0) / (h * .05)) ** 2) * (d > 0); c = c * (1 - .55 * sh)[..., None]; c = mix(c, np.minimum(c * 1.12, 1), fl); gr, st = stitchline(d, h * .035, X, 8); c = c * (1 - .22 * gr)[..., None]; c = mix(c, col(.62, .60, .46), st * .4); hh += -1.2 * gr + .9 * st
    e = np.clip(edge(w, h, 1), 0, 99); c = c * (1 - .35 * np.exp(-(e / (h * .035)) ** 2))[..., None]; q = np.hypot((uv(w, h)[0] - .5) * w, (uv(w, h)[1] - .46) * h) / h; c = mix(c, col(.24, .245, .20), ss(.050 - q, 0, .006)); c = mix(c, col(.55, .54, .46), ss(.022 - q, 0, .008) * .8); c = c * (1 - .35 * np.exp(-((q - .055) / .014) ** 2))[..., None]; hh += 3 * ss(.052 - q, 0, .02); bul = np.exp(-((uv(w, h)[0] - .5) / .33) ** 4) * np.exp(-((uv(w, h)[1] - .72) / .24) ** 2); return out(c, hh + bul * 6, .95 - .3 * ss(.05 - q, 0, .01), .4 * ss(.05 - q, 0, .01))
@region('pouch_mosin', 128, 96)
def _pouch_mosin(w, h):
    """가죽 탄입대 한 칸"""
    o = leather((.310, .185, .105), 'pm', .45, True)(w, h); c, hh = o['c'], o['h']; X = np.meshgrid(np.arange(w), np.arange(h))[0]; d = rectd(w, h, .02, .02, .98, .60, 16); fl = ss(-d / 3 + .5); sh = np.exp(-(np.maximum(d, 0) / (h * .06)) ** 2) * (d > 0); c = c * (1 - .6 * sh)[..., None]; gr, st = stitchline(d, h * .045, X, 7); c = c * (1 - .3 * gr)[..., None]; c = mix(c, col(.55, .44, .28), st * .5); hh = hh + 3.5 * fl - 1.3 * gr + st; s = rectd(w, h, .43, .30, .57, .86, 5); k = ss(-s / 2 + .5); c = c * (1 - .45 * np.exp(-(np.maximum(s, 0) / 4) ** 2) * (s > 0))[..., None]; c = mix(c, col(.25, .145, .085), k * .7); hh += 2.4 * k; q = np.hypot((uv(w, h)[0] - .5) * w, (uv(w, h)[1] - .76) * h) / h; b = ss(.055 - q, 0, .012); c = mix(c, col(.50, .42, .24), b); return out(c, hh + 3 * b, o['r'] - .12 * b, .5 * b)
@region('buckle_nk', 96, 64)
def _buckle(w, h):
    """네모난 놋쇠 버클 (문양 없음)"""
    c = full(w, h, (.42, .335, .175)) * (1 + .12 * noise(w, h, 4, 3, 'bk'))[..., None]; e = edge(w, h, h * .12); k = np.clip(e, 0, 1); c = c * (.55 + .5 * k)[..., None]; X, Y = uv(w, h); q = np.abs(np.abs(X - .5) - .30) < .02; c = c * (1 - .35 * q)[..., None]; c = mix(c, col(.85, .74, .48), scratches(w, h, 14, 'bk', (.05, .3)) * .5); return out(c, np.minimum(e, 1) * 4 - q * 2, .38, .65)
# ------------------------------------------------------------------ 철모 (가운데 = 꼭대기, 가장자리 = 테)
def polar(w, h): X, Y = uv(w, h); x, y = (X - .5) * 2, (Y - .5) * 2; return np.hypot(x, y) / .97, np.arctan2(x, y), x, y      # 반지름(테=1), 각(0=앞, +=사람의 왼쪽), x, y
def helmet_paint(c0, seed, rough=.78, chips=1., mud=.5):
    def f(w, h):
        q, a, x, y = polar(w, h); n = noise(w, h, 5, 5, seed, 4); g = white(w, h, seed, .6); c = full(w, h, c0) * (1 + .14 * n + .05 * g)[..., None]; c = c * (1.10 - .16 * np.clip(q, 0, 1))[..., None]; dust = np.clip(1 - q * 1.35, 0, 1) * .16; c = mix(c, col(.52, .48, .37), dust * (1 + n * .6)); rim = np.exp(-((q - .985) / .022) ** 2); ch = np.clip(noise(w, h, 26, 26, seed + 'c', 3) * 1.6 + .15, 0, 1) * rim * chips; sc = scratches(w, h, 46, seed + 's', (.015, .10), 2) * .55 * chips; sp = splat(w, h, 26, 1.2, 3.4, seed + 'p') * (rng(seed).uniform(0, 1, (h, w)) > -1) * .8 * chips; k = np.clip(np.maximum(np.maximum(ch, sc * .7), sp * .8), 0, 1); c = mix(c, col(.42, .42, .39), k * .8); ru = np.clip(noise(w, h, 12, 12, seed + 'r', 4) * 1.5 - .7, 0, 1) * .5; c = mix(c, col(.29, .19, .12), ru); md = np.clip(noise(w, h, 6, 6, seed + 'm', 4) * .9 + (q - .72) * 1.5, 0, 1) * mud; c = mix(c, col(.35, .30, .22), md * .7); c = c * (1 - .38 * np.exp(-((q - .90) / .035) ** 2))[..., None]; return out(c, g * .7 + n * .4 - k * 1.2, rough + .1 * md - .22 * k, .06 + .5 * k)
    return f
region('h_m1', 256, 256)(helmet_paint((.275, .285, .195), 'hm1')); region('h_nk', 256, 256)(helmet_paint((.285, .315, .215), 'hnk', .62, 1.15))
region('liner', 64, 32)(lambda w, h: out(full(w, h, (.17, .155, .12)) * (1 + .2 * noise(w, h, 4, 3, 'ln'))[..., None], 0, .9))
def netting(base, seed, c0=(.33, .30, .19), n=15, wd=.17, leaf=0):
    """그물: 바탕 철모 위에 마름모 끈"""
    def f(w, h):
        o = base(w, h); q, a, x, y = polar(w, h); wx = x + .035 * noise(w, h, 5, 5, seed + 'x', 2); wy = y + .035 * noise(w, h, 5, 5, seed + 'y', 2); u, v = (wx + wy) * n / 2.83, (wx - wy) * n / 2.83; du, dv = np.abs((u + .5) % 1 - .5), np.abs((v + .5) % 1 - .5); d = np.minimum(du, dv); kn = np.hypot(du, dv); tw = np.sin((u + v) * 30) * .5 + .5; k = np.maximum(ss(wd / 2 + .03 - d, 0, .05), ss(wd * .95 - kn, 0, .05)); s = ss(wd / 2 + .13 - d, 0, .12) * (1 - k); c = o['c'] * (1 - .55 * s)[..., None]; sc = full(w, h, c0) * (1 + .25 * noise(w, h, 9, 9, seed, 3) + .18 * (tw - .5))[..., None]; sc = dirt(sc, .3, seed); c = mix(c, sc, k); return dict(c=c, h=o['h'] * (1 - k) + 4.2 * k + .7 * tw * k, r=o['r'] * (1 - k) + .97 * k, m=o['m'] * (1 - k), a=o['a'] * (1 - .35 * s))
    return f
region('h_m1_net', 256, 256)(netting(helmet_paint((.265, .275, .19), 'hm1b'), 'nm1', (.37, .345, .225), 15)); region('h_nk_net', 256, 256)(netting(helmet_paint((.28, .305, .21), 'hnkb', .7), 'nnk', (.40, .355, .225), 13, .16))
# ------------------------------------------------------------------ 모으기
def paint(names, L, size=SIZE, log=False):
    """모든 자리를 그려 한 장으로: color(H,W,3) uint8, normal, orm(AO·거칠기·금속)"""
    C = np.zeros((size, size, 3), np.float32); C[:] = (.3, .3, .25); N = np.zeros((size, size, 3), np.float32); N[..., 2] = 1; O = np.ones((size, size, 3), np.float32); O[..., 1] = .9; O[..., 2] = 0; q = size // SIZE if size >= SIZE else 1
    for n in names:
        x, y, w, h = L[n]; o = P[n](w * SS, h * SS); hh = o['h'] / SS; gy, gx = np.gradient(gaussian_filter(hh, .5)); nn = np.stack([-gx * 1.0, gy * 1.0, np.ones_like(gx)], -1)
        if 'n' in o: nn = np.stack([nn[..., 0] + o['n'][..., 0], nn[..., 1] + o['n'][..., 1], nn[..., 2] * np.maximum(o['n'][..., 2], .2)], -1)
        d = lambda a: a.reshape(h, SS, w, SS, *a.shape[2:]).mean((1, 3)); c = d(np.clip(o['c'], 0, 1) ** 2.2) ** (1 / 2.2); nn = d(nn); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); orm = np.stack([d(o['a']), d(o['r']), d(o['m'])], -1); e = PAD
        for dst, src in ((C, c), (N, nn), (O, orm)): dst[y - e:y + h + e, x - e:x + w + e] = np.pad(src, ((e, e), (e, e), (0, 0)), 'edge')
        if log: print(' ', n, w, h, flush=True)
    return C, N, O
region('red', 24, 24)(lambda w, h: out(full(w, h, (.52, .075, .055)) * (1 + .1 * noise(w, h, 3, 3, 'rd'))[..., None], 0, .6))
def hairtex(c0, seed):
    def f(w, h):
        q, a, x, y = polar(w, h); r = rng(seed); im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); cx, cy = w * .5, h * .42
        for _ in range(2600):
            px, py = r.uniform(0, w), r.uniform(0, h); an = np.arctan2(py - cy, px - cx) + r.normal(0, .25) + .35; l = r.uniform(6, 20); d.line([(px, py), (px + np.cos(an) * l, py + np.sin(an) * l)], fill=int(r.uniform(60, 255)), width=1)
        s = np.asarray(im, float) / 255; n = noise(w, h, 6, 6, seed, 4); c = full(w, h, c0) * (.75 + .9 * s + .25 * n)[..., None]; return out(c, s * 1.6 + n * .8, .55 + .15 * n - .1 * s)
    return f
region('hair_blk', 128, 128)(hairtex((.070, .056, .048), 'hbk')); region('hair_br', 112, 112)(hairtex((.190, .130, .082), 'hbr')); region('hair_gr', 112, 112)(hairtex((.440, .425, .400), 'hgr'))
@region('ppsh_j', 128, 64, True)
@tileable
def _ppsh_j(w, h):
    """구멍 난 총열 덮개: 한 바퀴(폭의 3/4) = 0.29 m, 세로 = 둘레"""
    o = steel((.155, .160, .170), 'ppj', .62, .42)(w, h); X, Y = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); k = np.zeros((h, w)); rim = np.zeros((h, w))
    for i in range(6):
        for v0 in (.02, .27, .52, .77, 1.02):
            dx = np.maximum(np.abs(X - (i + .5) / 6) - .040, 0) * w; dy = (Y - v0) * h; d = np.hypot(dx, dy) - h * .052; k = np.maximum(k, ss(-d / 1.6 + .5)); rim = np.maximum(rim, np.exp(-((d - 1.5) / 1.6) ** 2))
    c = mix(o['c'], col(.018, .018, .020), k * .96); c = mix(c, col(.42, .42, .42), rim * .22 * (1 - k)); return dict(c=c, h=o['h'] - 4 * k, r=np.clip(o['r'] + .5 * k, 0, 1), m=o['m'] * (1 - k), a=1 - .6 * k)
@region('drum', 128, 128)
def _drum(w, h):
    """원통 탄창: 가운데 뚜껑, 눌린 테"""
    o = steel((.160, .165, .172), 'dr', .62, .40, .8, .2, True)(w, h); q, a, x, y = polar(w, h); q = np.hypot(x, y); g = lambda r0, wd: np.exp(-((q - r0) / wd) ** 2); c = o['c'] * (1 - .55 * g(.88, .018) - .35 * g(.60, .020) - .30 * g(.24, .02))[..., None]; hi = np.clip(noise(w, h, 18, 18, 'drh', 3) + .3, 0, 1); c = mix(c, col(.50, .50, .50), (g(.92, .02) * .55 + g(.63, .018) * .35 + g(.985, .02) * .5) * hi); return dict(c=c, h=o['h'] - 2.2 * g(.60, .03) + 1.6 * g(.70, .06) - 2 * g(.88, .02) + 2 * g(.20, .05), r=o['r'], m=o['m'], a=np.ones((h, w)))
# ------------------------------------------------------------------ 둘째 묶음: 덮개, 주머니, 잎, 짚, 털
def glyph_ui(w, h, cx, cy, s):
    """'의' 글자 (동그라미 + 가로획 + 세로획). s = 글자 높이(0..1 of h). -> 0..1"""
    X, Y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5); x, y = (X - cx * w) / (s * h), (Y - cy * h) / (s * h); t = .062; q = np.hypot((x + .17) / 1.0, (y + .22) / .92); a = np.abs(q - .20) - t; b = np.maximum(np.abs(x + .12) - .36, np.abs(y - .20 + .06 * (x + .12)) - t); c = np.maximum(np.abs(x - .37) - t, np.abs(y - .02) - .50); d = np.minimum(np.minimum(a, b), c); return ss(-d * s * h / 1.2 + .5)
@region('h_m1_med', 256, 256)
def _h_m1_med(w, h):
    """위생병 철모: 흰 바탕 띠에 '의' (적십자 없음)"""
    o = helmet_paint((.275, .285, .195), 'hm1', .8, 1.)(w, h); q, a, x, y = polar(w, h); n = noise(w, h, 14, 14, 'med', 3); X, Y = uv(w, h); d = np.hypot((X - .5) / 1.0, (Y - .5 - .27) / .92) * 2; k = ss((.215 - d) / .02 + .5) * np.clip(1.05 - .5 * np.clip(n - .2, 0, 1), 0, 1); d2 = np.hypot((X - .5), (Y - .5 + .29) / .92) * 2; k2 = ss((.17 - d2) / .02 + .5) * np.clip(1.05 - .5 * np.clip(n - .2, 0, 1), 0, 1); wh = mix(full(w, h, (.80, .78, .71)), col(.50, .46, .36), np.clip(n * .5 + .15, 0, 1) * .5); c = mix(o['c'], wh, np.maximum(k, k2)); g = np.maximum(glyph_ui(w, h, .5, .5 + .272, .155), np.flipud(np.fliplr(glyph_ui(w, h, .5, .5 + .292, .125)))); c = mix(c, col(.10, .14, .09), g * .92); return dict(c=c, h=o['h'] + .8 * np.maximum(k, k2), r=o['r'], m=o['m'] * (1 - np.maximum(k, k2)), a=o['a'])
@region('h_m1_camo', 256, 256)
def _h_m1_camo(w, h):
    """얼룩무늬 위장포를 씌운 철모"""
    q, a, x, y = polar(w, h); b, g = cloth(w, h, (.44, .42, .30), 'camo', .08, .3); r = rng('camo2'); L = np.zeros((h, w)); X, Y = uv(w, h); c = b
    for tone, cnt, s in (((.235, .255, .150), 34, (.035, .085)), ((.345, .255, .165), 26, (.03, .07)), ((.150, .165, .105), 20, (.018, .045))):
        for _ in range(cnt):
            cx, cy, an, s0 = r.uniform(0, 1), r.uniform(0, 1), r.uniform(0, 3.14), r.uniform(*s); u, v = (X - cx) * np.cos(an) + (Y - cy) * np.sin(an), -(X - cx) * np.sin(an) + (Y - cy) * np.cos(an); th = np.arctan2(v, u); rad = s0 * (1 + .28 * np.sin(th * 3 + cx * 9) + .16 * np.sin(th * 7 + cy * 9)); k = ss((rad - np.hypot(u / 1.5, v)) / .006 + .5); c = mix(c, col(tone) * (1 + .1 * noise(w, h, 6, 6, 'cm', 2))[..., None], k * .92)
    w1 = np.exp(-(np.sin(a * 5 + 2 * noise(w, h, 3, 3, 'cw', 2)) / .16) ** 2) * ss((q - .35) / .4); c = c * (1 - .25 * w1)[..., None]; e = np.exp(-((q - .93) / .02) ** 2); c = c * (1 - .4 * e)[..., None]; return out(c, g - 2.2 * w1 - 2 * e, .95)
@region('cant_us', 96, 128)
def _cant_us(w, h):
    c, g = cloth(w, h, (.435, .425, .300), 'cant', .10, .5, wv=(3, 5)); X, Y = uv(w, h); hh = g.copy(); Xp = np.meshgrid(np.arange(w), np.arange(h))[0]
    for s in (-1, 1): d = np.maximum(np.abs(X - .5 - s * .20) * w - w * .155, (Y - .40 + .10 * np.abs(X - .5 - s * .2) * 4) * h); k = ss(-d / 2 + .5); hh += 3 * k; c = c * (1 - .5 * np.exp(-(np.maximum(d, 0) / 5) ** 2) * (d > 0))[..., None]; gr, st = stitchline(d, 5, Xp, 7); c = c * (1 - .2 * gr)[..., None]; q = np.hypot((X - .5 - s * .17) * w, (Y - .30) * h) / h; c = mix(c, col(.22, .22, .18), ss(.030 - q, 0, .006)); hh += 2 * ss(.030 - q, 0, .012)
    e = np.exp(-((Y - .52) / .012) ** 2); c = c * (1 - .15 * e)[..., None]; return out(c, hh, .96)
@region('canvas_p', 96, 96)
def _canvas_p(w, h):
    c, g = cloth(w, h, (.425, .420, .295), 'cvp', .12, .5, wv=(3, 3)); X = np.meshgrid(np.arange(w), np.arange(h))[0]; e = np.clip(edge(w, h, 1), 0, 99); gr = np.exp(-((e - h * .07) / 1.5) ** 2); st = gr * (np.sin(X * 2 * np.pi / 8) > -.3); c = c * (1 - .28 * gr)[..., None]; c = mix(c, col(.60, .58, .44), st * .4); c = c * (1 - .3 * np.exp(-(e / (h * .03)) ** 2))[..., None]; return out(c, g - 1.4 * gr + st, .95)
@region('pouch_pva', 96, 96)
def _pouch_pva(w, h):
    c, g = cloth(w, h, (.470, .415, .265), 'ppv', .12, .5, wv=(3, 3)); X, Y = uv(w, h); Xp = np.meshgrid(np.arange(w), np.arange(h))[0]; m = np.exp(-((X - .5) * w / 2.) ** 2); d = (Y - .34) * h; k = ss(-d / 2 + .5); c = c * (1 - .45 * np.exp(-(np.maximum(d, 0) / 6) ** 2) * (d > 0) - .3 * m)[..., None]; e = np.clip(edge(w, h, 1), 0, 99); c = c * (1 - .35 * np.exp(-(e / 4) ** 2))[..., None]; b = np.minimum(np.hypot((X - .25) * w, (Y - .27) * h), np.hypot((X - .75) * w, (Y - .27) * h)); c = mix(c, col(.70, .64, .50), ss(4.5 - b, 0, 1.5) * .8); return out(c, g + 3 * k - 2.5 * m, .96)
@region('pouch_drum', 128, 128)
def _pouch_drum(w, h):
    """둥근 탄창 주머니"""
    c, g = cloth(w, h, (.440, .415, .290), 'pdr', .12, .5, wv=(3, 3)); X, Y = uv(w, h); q = np.hypot(X - .5, Y - .5) * 2; e = np.exp(-((q - .93) / .02) ** 2); d = rectd(w, h, .28, -.1, .72, .52, 10); k = ss(-d / 2.5 + .5); c = c * (1 - .5 * np.exp(-(np.maximum(d, 0) / 6) ** 2) * (d > 0) - .25 * e)[..., None]; bt = np.hypot((X - .5) * w, (Y - .44) * h) / h; c = mix(c, col(.42, .34, .18), ss(.034 - bt, 0, .008)); return out(c, g + 3 * k - 2 * e + 2 * ss(.034 - bt, 0, .015), .95)
def bando(c0, seed, cells, flap):
    def f(w, h):
        c, g = cloth(w, h, c0, seed, .10, .45, True, wv=(3, 3)); X, Y = uv(w, h); hh = g; u = (X * cells) % 1; s = np.exp(-(np.minimum(u, 1 - u) * w / cells / 2.2) ** 2); c = c * (1 - .42 * s)[..., None]; b = np.sin(np.pi * u) ** .6 * np.sin(np.pi * np.clip((Y - .06) / .88, 0, 1)) ** .5; hh = hh + b * 7 - 2 * s; d = (Y - flap) * h; c = c * (1 - .40 * np.exp(-(np.maximum(d, 0) / 4) ** 2) * (d > 0))[..., None]; hh = hh + 2.2 * ss(-d / 2 + .5); q = np.hypot((u - .5) * w / cells, (Y - flap + .09) * h); c = mix(c, col(.66, .60, .46), ss(3.4 - q, 0, 1.4) * .8); ed = np.minimum(Y, 1 - Y) * h; c = c * (1 - .35 * np.exp(-(ed / 4) ** 2))[..., None]; return out(c, hh, .96)
    return f
strip('bando_pva', 256, 80)(bando((.480, .425, .275), 'bpv', 6, .42)); strip('bando_us', 256, 56)(bando((.375, .380, .265), 'bus', 5, .40))
strip('cloth_w', 192, 96)(cloth_strip((.640, .620, .555), 'cw', .38, .08, (3, 3)))
@region('pack_us', 160, 192)
def _pack_us(w, h):
    """배낭 뒷면: 덮개, 끈 둘, 버클, 'US' 같은 글자 없음"""
    c, g = cloth(w, h, (.415, .410, .285), 'pk', .12, .5, wv=(3, 4)); X, Y = uv(w, h); Xp = np.meshgrid(np.arange(w), np.arange(h))[0]; hh = g; d = rectd(w, h, .03, -.2, .97, .50, 12); k = ss(-d / 3 + .5); hh = hh + 4 * k; c = c * (1 - .55 * np.exp(-(np.maximum(d, 0) / 8) ** 2) * (d > 0))[..., None]; gr, st = stitchline(d, 6, Xp, 8); c = c * (1 - .2 * gr)[..., None]; c = mix(c, col(.60, .58, .44), st * .4)
    for x in (.27, .73): q = np.abs(X - x) * w; k = ss((w * .038 - q) / 1.5 + .5); c = c * (1 - .4 * np.exp(-(np.maximum(q - w * .038, 0) / 3) ** 2) * (1 - k))[..., None]; c = mix(c, col(.47, .455, .33) * (1 + .1 * np.sin(Y * h * 1.2))[..., None], k); hh = hh + 3 * k; b = ss((np.maximum(np.abs(X - x) * w - w * .055, np.abs(Y - .60) * h - h * .018)) * -1 / 1.5 + .5); c = mix(c, col(.30, .28, .20), b); hh = hh + 2 * b
    for y in (.72, .86): e = np.exp(-((Y - y + .015 * np.sin(X * 9)) / .012) ** 2); c = c * (1 - .28 * e)[..., None]; hh = hh - 2.5 * e
    e = np.clip(edge(w, h, 1), 0, 99); c = c * (1 - .3 * np.exp(-(e / 5) ** 2))[..., None]; return out(c, hh, .95)
@region('radio', 128, 160)
def _radio(w, h):
    o = steel((.270, .290, .200), 'rad', .10, .66, .55, .35, True)(w, h); c, hh = o['c'], o['h']; X, Y = uv(w, h)
    for x0, y0, x1, y1 in ((.06, .05, .94, .56), (.06, .66, .94, .95)): d = rectd(w, h, x0, y0, x1, y1, 6); e = np.exp(-(d / 1.8) ** 2); c = c * (1 - .45 * e)[..., None]; hh = hh - 2 * e
    for x in (.18, .82): b = ss(-rectd(w, h, x - .055, .55, x + .055, .68, 2) / 1.5 + .5); c = mix(c, col(.34, .35, .30), b); hh = hh + 3 * b
    for x, y, r_ in ((.30, .20, .055), (.52, .20, .040), (.72, .20, .055), (.30, .38, .035)): q = np.hypot((X - x) * w, (Y - y) * h) / w; b = ss(r_ - q, 0, .012); c = mix(c, col(.07, .07, .065), b); hh = hh + 3 * b; c = c * (1 - .3 * np.exp(-((q - r_ - .01) / .012) ** 2))[..., None]
    b = ss(-rectd(w, h, .46, .33, .88, .46, 2) / 1.5 + .5); c = mix(c, col(.60, .57, .44), b * .85); ln = b * (np.sin(Y * h * 1.05) > .2) * (np.abs(X - .67) < .17); c = mix(c, col(.12, .12, .10), ln * .7); return dict(c=c, h=hh, r=o['r'], m=o['m'], a=o['a'])
@region('bag_med', 128, 112)
def _bag_med(w, h):
    """위생 가방: 흰 동그라미에 '의'"""
    c, g = cloth(w, h, (.425, .420, .295), 'bmd', .11, .45, wv=(3, 4)); X, Y = uv(w, h); Xp = np.meshgrid(np.arange(w), np.arange(h))[0]; hh = g; d = rectd(w, h, .02, -.2, .98, .74, 10); k = ss(-d / 3 + .5); hh = hh + 3.5 * k; c = c * (1 - .5 * np.exp(-(np.maximum(d, 0) / 7) ** 2) * (d > 0))[..., None]; gr, st = stitchline(d, 6, Xp, 8); c = c * (1 - .2 * gr)[..., None]; c = mix(c, col(.6, .58, .44), st * .4); q = np.hypot((X - .5) * w, (Y - .36) * h) / h; n = noise(w, h, 9, 8, 'bm', 3); wh = mix(full(w, h, (.80, .78, .71)), col(.50, .45, .35), np.clip(n * .5 + .12, 0, 1) * .5); c = mix(c, wh, ss(.285 - q, 0, .012) * np.clip(1.1 - .5 * np.clip(n - .3, 0, 1), 0, 1)); c = mix(c, col(.10, .14, .09), glyph_ui(w, h, .5, .36, .36) * .92); return out(c, hh, .95)
@region('armband', 192, 64)
def _armband(w, h):
    c, g = cloth(w, h, (.80, .78, .72), 'arm', .05, .28, wv=(3, 3)); X, Y = uv(w, h); f = noise(w, h, 7, 3, 'armf', 3); e = np.minimum(Y, 1 - Y) * h; c = c * (1 - .25 * np.exp(-(e / 3) ** 2))[..., None]; k = glyph_ui(w, h, .25 + .0, .5, .74); k = np.maximum(k, glyph_ui(w, h, .75, .5, .74)); c = mix(c, col(.10, .14, .09), k * .92); return out(c, g + f * 4, .95)
def leafset(c0, c1, seed, blade):
    def f(w, h):
        c = np.zeros((h, w, 3)); hh = np.zeros((h, w)); k = w // 4; X, Y = uv(k, h)
        for i in range(4): t = i / 3; b = mix(col(c0), col(c1), (t * .7 + .3 * (noise(k, h, 3, 4, seed + str(i), 3) * .5 + .5))); mid = np.exp(-((X - .5) * k / 1.8) ** 2); v = np.sin((Y * h * .45 + np.abs(X - .5) * k * (.9 if not blade else .05)) * (1 if not blade else 0)) * .5; b = b * (1 + .10 * v + .16 * white(k, h, seed + str(i), 1.2) * .5)[..., None]; b = mix(b, np.minimum(b * 1.45, 1), mid * .5); b = mix(b, col(.36, .27, .13), np.clip(noise(k, h, 3, 3, seed + 'b' + str(i), 3) - .1, 0, 1) * .8); c[:, i * k:(i + 1) * k] = b; hh[:, i * k:(i + 1) * k] = -mid * 2 + v * .6
        return out(c, hh, .72)
    return f
region('leaf', 128, 64)(leafset((.215, .275, .115), (.330, .345, .155), 'lf', False)); region('grass', 128, 64)(leafset((.235, .285, .115), (.430, .415, .200), 'gs', True))
def fur(c0, seed):
    def f(w, h):
        r = rng(seed); im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); n = noise(w, h, 10, 5, seed, 3, True)
        for _ in range(3600):
            x, y = r.uniform(0, w), r.uniform(-4, h); a = np.pi / 2 + n[int(np.clip(y, 0, h - 1)), int(x)] * 1.1 + r.normal(0, .25); l = r.uniform(6, 15); [d.line([(x + o, y), (x + o + np.cos(a) * l, y + np.sin(a) * l)], fill=int(r.uniform(70, 255)), width=1) for o in (0, w, -w)]
        s = np.asarray(im, float) / 255; c = full(w, h, c0) * (.52 + .85 * s + .30 * n)[..., None]; return out(c, s * 2.2 + n * 3, .97, 0, .62 + .38 * np.clip(s + n * .5 + .3, 0, 1))
    return f
strip('fur', 256, 80)(fur((.330, .250, .165), 'fur')); strip('fur_w', 192, 72)(fur((.600, .580, .530), 'fuw'))
strip('felt', 192, 96)(wool((.420, .350, .240), 'felt'))
def straw(w, h):
    q, a, x, y = polar(w, h); n = noise(w, h, 8, 8, 'str', 3); r_ = np.sin(q * 62) * .5 + .5; b = np.sin(a * 90 + np.floor(q * 62 / 6.283) * 2.1) * .5 + .5; k = r_ * .55 + b * .45; c = mix(full(w, h, (.50, .38, .19)), col(.76, .63, .38), k); c = c * (1 + .14 * n)[..., None]; c = mix(c, col(.33, .25, .15), np.clip(noise(w, h, 5, 5, 'st2', 4) * .6, 0, 1) * .5); return out(c, k * 2.4, .85)
region('straw', 160, 160)(straw)
def strawweave(w, h): X, Y = np.meshgrid(np.arange(w), np.arange(h)); n = noise(w, h, 8, 4, 'sw', 3, True); k = (np.sin(X * 2 * np.pi / 8 + (np.floor(Y / 6) % 2) * np.pi) * .5 + .5) * .6 + (np.sin(Y * 2 * np.pi / 6) * .5 + .5) * .4; c = mix(full(w, h, (.42, .32, .17)), col(.72, .60, .37), k) * (1 + .15 * n)[..., None]; return out(dirt(c, .3, 'sw'), k * 2.2, .9)
strip('straw_s', 96, 32)(strawweave); region('straw_p', 64, 96)(strawweave)
@region('crate', 160, 80)
def _crate(w, h):
    """탄약 상자: 널빤지와 검은 글씨 '탄약' 대신 줄과 숫자 .30"""
    o = wood((.40, .30, .20), (.60, .48, .34), 'crt', .88, .4)(w, h); X, Y = uv(w, h); c, hh = o['c'], o['h']; g = np.exp(-((Y - .5) * h / 1.3) ** 2); c = c * (1 - .65 * g)[..., None]; hh = hh - 4 * g; e = np.clip(edge(w, h, 1), 0, 99); c = c * (1 - .4 * np.exp(-(e / 3) ** 2))[..., None]
    from PIL import ImageFont as IF
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); f = IF.load_default(int(h * .26)); d.text((w * .5, h * .27), 'CAL .30', 255, f, anchor='mm'); d.text((w * .5, h * .74), '250 CARTRIDGES', 255, IF.load_default(int(h * .15)), anchor='mm'); s = np.asarray(im, float) / 255 * np.clip(1.1 - .7 * np.clip(noise(w, h, 20, 10, 'crs', 2), 0, 1), 0, 1); c = mix(c, col(.09, .08, .07), s * .82); return dict(c=c, h=hh, r=o['r'], m=o['m'], a=o['a'])
