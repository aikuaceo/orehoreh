# 불길 필름(플립북 8x4칸, 칸 128): R 횃불(꼭 맞게 되풀이), G 옆으로 이어 붙는 들불(되풀이), B 폭발 불덩이(한 번). 값 = 뜨거움. 셰이더가 단계별로 끊어 칠한다.
# 횃불·들불은 솟는 바람 + 번갈아 떠오르는 소용돌이(운동학 흐름)에 열을 흘려 만든다. 흐름이 주기적이라 이음매가 없다.
import sys, os, time, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fluid import *; from scipy.ndimage import gaussian_filter as gf, zoom; from PIL import Image
OUT = sys.argv[1]; C = 128; NF = 32; which = sys.argv[2] if len(sys.argv) > 2 else 'abc'; tmp = os.environ.get('FXTMP', '/tmp'); t0 = time.time()
def kin(tongues, n=208, sub=6, wrap=False, cool=.030, soft=1.0, wind=2.05, seed=1):
    # tongues: [{x, w(밑 너비), s(세기), ph, v:[(위상, 옆 어긋남, 세기, 크기)…]}]
    Y, X = np.mgrid[0:n, 0:n].astype(np.float32); x = X / n; y = 1 - (Y + .5) / n; T = np.zeros((n, n), np.float32); P = NF * sub; r = np.random.default_rng(seed); out = []
    def field(t):
        U = np.zeros_like(x); V = np.zeros_like(x); S = np.zeros_like(x)
        for g in tongues:
            dx = x - g['x']; 
            if wrap: dx = (dx + .5) % 1 - .5
            sw = g['w'] * (.62 + .38 * np.clip(1 - y * 1.1, 0, 1)); up = np.exp(-(dx / (sw * 1.5)) ** 2); V += up * wind * (.42 + 1.0 * np.sqrt(np.clip(y, 0, 1))) * g.get('up', 1); U += -dx * 1.15 * np.exp(-(dx / .22) ** 2) * np.exp(-((y - .16) / .26) ** 2) * g.get('pin', 1)
            for k, (ph, off, st, sz) in enumerate(g['v']):
                h = (t + ph + g['ph']) % 1.0; yy = .05 + 1.12 * h ** 1.12; xx = off * (1 + .45 * h) + .02 * np.sin(6.28 * (t * 2 + ph * 3)); q = 1.45 * st * np.sin(np.pi * np.clip(h * 1.15 + .06, 0, 1)) ; R = sz * (.7 + .9 * h); ex, ey = dx - xx, y - yy; f = q * np.exp(-(ex * ex + ey * ey) / (R * R)) / R; U += -ey * f; V += ex * f
            fl = 1 + .13 * np.sin(6.28 * (t * 3 + g['ph'])) + .09 * np.sin(6.28 * (t * 5 + .3 + g['ph'])); S = np.maximum(S, g['s'] * fl * np.exp(-(np.abs(dx) / (g['w'] * .62)) ** 2.6 - ((y - .045) / .048) ** 2))
        return U, V, S
    for i in range(P * 3):
        t = (i / P) % 1.0; U, V, S = field(t); k = n / P * 1.0; bx, by = X - U * k * 1.0, Y + V * k * 1.0; f = bil(T, bx, by); g = bil(f, X + U * k, Y - V * k); q = f + (T - g) * .5; x0 = np.floor(bx).astype(np.int32) % n; y0 = np.floor(by).astype(np.int32) % n; x1 = (x0 + 1) % n; y1 = (y0 + 1) % n; c = np.stack([T[y0, x0], T[y0, x1], T[y1, x0], T[y1, x1]]); T = np.clip(q, c.min(0), c.max(0))
        T = np.maximum(T - cool / sub * 6 / 6 * (.55 + .9 * y), 0); T = np.maximum(T, np.clip(S, 0, 1.12)); T[-2:] *= .5; T[:3] = 0
        if not wrap: T[:, :2] = T[:, -2:] = 0
        if i >= P * 2 and (i - P * 2) % sub == 0: a = gf(T, soft, mode=('nearest', 'wrap' if wrap else 'nearest')); out.append(a)
    return np.array(out)
def boom(seed, h=288, w=288):
    s = Fluid(h, w, visc=.16, vort=.9); r = np.random.default_rng(seed); cx, cy = w / 2, h * .56; d = np.hypot(s.X - cx, (s.Y - cy) * 1.1); a = np.arctan2(s.Y - cy, s.X - cx); jag = sum(r.uniform(.3, 1) * np.cos(a * n + r.uniform(0, 6.28)) for n in range(3, 10)) / 2.6; T = np.clip(np.clip(1.25 - d / (20 + 6 * jag), 0, 1) * 2.2, 0, 1.15).astype(np.float32)
    push = np.exp(-((d - 14) / 15) ** 2) * (1 + .85 * jag); s.u += push * np.cos(a) * 11; s.v += push * np.sin(a) * 11 - push * 1.5; fr = []
    for i in range(172):
        def force(s, dt): s.v -= .055 * T * dt; s.u *= .985; s.v *= .985
        s.step(1, force); g = 8.2 * np.exp(-i / 9) * np.exp(-(d / 46) ** 2); su, sv = s.u, s.v; s.u, s.v = su + np.cos(a) * g * np.clip(d / 16, 0, 1), sv + np.sin(a) * g * np.clip(d / 16, 0, 1); T = s.adv(T, 1); s.u, s.v = su, sv; T = np.maximum(T - .0058 * (.45 + T), 0); fr.append(T.copy())
    ts = np.round(np.linspace(0, 1, NF) ** 1.25 * 150 + 1).astype(int); fr = np.array([fr[i] for i in ts]); k = 196; y0 = int(cy - k * .67); x0 = int(cx - k / 2); return fr[:, y0:y0 + k, x0:x0 + k]
def fit(fr, sm=.7, gain=1.0): return np.array([np.clip(gf(zoom(gf(f, .8), (C / f.shape[0], C / f.shape[1]), order=1), sm) * gain, 0, 1) for f in fr])
def sheet(fr): return np.block([[fr[r * 8 + c] for c in range(8)] for r in range(NF // 8)])
def edge(fr, side=True):
    y, x = np.mgrid[0:C, 0:C]; m = np.minimum(y, C - 1 - y) / 4.; m = np.minimum(m, np.minimum(x, C - 1 - x) / 4.) if side else m; return fr * np.clip(m, 0, 1)
if 'a' in which: np.save(tmp + '/fa.npy', edge(fit(kin([dict(x=.5, w=.155, s=1.12, ph=0, up=.92, v=[(.0, -.13, 1.5, .10), (.25, .12, -1.9, .105), (.5, -.115, 1.6, .09), (.75, .135, -1.55, .115)]), dict(x=.35, w=.085, s=1.0, ph=.37, up=.55, v=[(.1, -.075, .8, .065), (.6, .07, -.7, .06)]), dict(x=.66, w=.095, s=1.0, ph=.71, up=.62, v=[(.2, -.07, .7, .06), (.7, .085, -.9, .07)])], cool=.066, wind=1.42)))); print('횃불', time.time() - t0)
if 'b' in which: np.save(tmp + '/fb.npy', edge(fit(kin([dict(x=.08, w=.14, s=1.05, ph=.0, up=.62, v=[(.0, -.09, .95, .075), (.5, .09, -1.0, .075)]), dict(x=.33, w=.17, s=1.12, ph=.45, up=1.0, v=[(.1, -.10, 1.15, .085), (.36, .1, -1.0, .07), (.62, -.09, .9, .08), (.85, .11, -1.1, .08)]), dict(x=.57, w=.12, s=1.05, ph=.18, up=.50, v=[(.05, -.08, .9, .065), (.6, .09, -.9, .075)]), dict(x=.82, w=.17, s=1.1, ph=.70, up=.84, v=[(.0, -.1, 1.2, .08), (.45, .1, -1.1, .08), (.7, -.08, .7, .06)]), *[dict(x=q, w=.09, s=.80, ph=q * 3 % 1, up=.16, v=[(.3, .05, .3, .05)]) for q in (.20, .46, .69, .95)]], cool=.074, wind=1.42, wrap=True)), False)); print('들불', time.time() - t0)
if 'c' in which: np.save(tmp + '/fc.npy', edge(fit(boom(5), .8))); print('폭발', time.time() - t0)
im = np.stack([sheet(np.load(tmp + '/f' + k + '.npy')) for k in 'abc'], -1); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(OUT, optimize=True); print(OUT, im.shape, os.path.getsize(OUT) // 1024, 'KB')
def tone(v): p = np.array([[0, 0, 0], [120, 18, 12], [238, 70, 16], [255, 168, 40], [255, 236, 150], [255, 255, 236]], np.float32); return p[(v > .10).astype(int) + (v > .24) + (v > .42) + (v > .64) + (v > .86)]
prev = np.concatenate([tone(im[..., i]) for i in range(3)], 0); m = prev.sum(-1, keepdims=True) > 0; Image.fromarray(np.where(m, prev, np.array([190, 150, 100])).astype(np.uint8)).save(tmp + '/flame_prev.png')
