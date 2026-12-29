# 먹 터짐 필름(플립북 8x4칸, 칸 128): 물속에 떨어진 먹이 손가락처럼 뻗고 둥근 머리로 말리며 옅어진다. R 먹 A(사방), G 먹 B(위로 치솟음), B 흙먼지 구름(만화 명암용 두께)
import sys, os, time, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fluid import *; from scipy.ndimage import gaussian_filter as gf, zoom; from PIL import Image
OUT = sys.argv[1]; C = 128; NF = 32; which = sys.argv[2] if len(sys.argv) > 2 else 'abc'; tmp = os.environ.get('FXTMP', '/tmp'); t0 = time.time()
def burst(seed, jets, up=0.0, n=320, steps=150, r0=15, spread=1.0, fadeK=1.0, visc=.10, power=1.0, grav=0.0, sm=.8, pw=1.15, core=1.0, crop=200, cyo=.5):
    s = Fluid(n, n, visc=visc, vort=.35); r = np.random.default_rng(seed); cx, cy = n / 2, n * (.5 + up * .16); dx, dy = s.X - cx, s.Y - cy; d = np.hypot(dx, dy); a = np.arctan2(dy, dx); D = np.clip(1.6 - d / r0, 0, 1).astype(np.float32); J = []
    for k in range(jets): th = (k + r.uniform(-.28, .28)) / jets * 6.2832 + .3; J.append((th, r.uniform(.45, 1.25) * (1 + up * .9 * np.clip(-np.sin(th), -.6, 1)), r.uniform(3.2, 7.5)))
    for th, st, wd in J:                              # 먹을 품은 물줄기: 앞으로 밀리며 둥근 머리(버섯 모양)가 생긴다
        px, py = np.cos(th), np.sin(th); al = dx * px + dy * py; ac = -dx * py + dy * px; m = np.exp(-(ac / wd) ** 2) * np.exp(-((al - r0 * .8) / (r0 * .9)) ** 2) * st * 15 * spread * power; s.u += (px * m).astype(np.float32); s.v += (py * m).astype(np.float32); D = np.maximum(D, np.exp(-(ac / (wd * .8)) ** 2 - ((al - r0 * 1.15) / (r0 * .5)) ** 2) * 1.0)
    # 작은 물방울들
    for _ in range(14 if core else 0): th = r.uniform(0, 6.28); q = r.uniform(1.4, 2.6) * r0; rr = r.uniform(1.6, 4.2); D = np.maximum(D, np.clip(1.5 - np.hypot(dx - np.cos(th) * q, dy - np.sin(th) * q) / rr, 0, 1))
    s.project(); fr = []
    for i in range(steps):
        def force(s, dt): s.u *= .986; s.v = s.v * .986 + grav * np.clip(D, 0, 1)
        s.step(1, force); g = 5.0 * spread * np.exp(-i / 8) * np.exp(-(d / 60) ** 2); su, sv = s.u, s.v; s.u, s.v = su + np.cos(a) * g * np.clip(d / 12, 0, 1), sv + np.sin(a) * g * np.clip(d / 12, 0, 1); D = s.adv(D, 1); s.u, s.v = su, sv
        D = np.maximum(D * (1 - .0045 * fadeK) - .0011 * fadeK * (i / 40) ** 1.2, 0); fr.append(D.copy())
    ts = np.round(np.linspace(0, 1, NF) ** pw * (steps - 1)).astype(int); y0 = int(np.clip(cy - crop * cyo, 0, n - crop)); x0 = int(cx - crop / 2); return np.array([fr[i][y0:y0 + crop, x0:x0 + crop] for i in ts])
def fit(fr, sm=.7, gain=1.0): return np.array([np.clip(gf(zoom(gf(f, .9), (C / f.shape[0], C / f.shape[1]), order=1), sm) * gain, 0, 1) for f in fr])
def sheet(fr): return np.block([[fr[r * 8 + c] for c in range(8)] for r in range(NF // 8)])
def edge(fr): y, x = np.mgrid[0:C, 0:C]; m = np.minimum(np.minimum(x, C - 1 - x), np.minimum(y, C - 1 - y)) / 6.; return fr * np.clip(m, 0, 1)
if 'a' in which: np.save(tmp + '/ia.npy', edge(fit(burst(33, 9, spread=1.5, power=1.15, crop=216, steps=130), .6, 1.1))); print('먹A', time.time() - t0)
if 'b' in which: np.save(tmp + '/ib.npy', edge(fit(burst(17, 9, up=1.0, grav=.022, spread=1.35, power=1.15, crop=224, cyo=.66, steps=130), .6, 1.1))); print('먹B', time.time() - t0)
if 'c' in which: np.save(tmp + '/ic.npy', edge(fit(burst(21, 10, spread=1.0, r0=27, visc=.24, power=.75, fadeK=.85, core=0, crop=190, steps=130), 1.0, 1.0))); print('먼지', time.time() - t0)
im = np.stack([sheet(np.load(tmp + '/i' + k + '.npy')) for k in 'abc'], -1); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(OUT, optimize=True); print(OUT, im.shape, os.path.getsize(OUT) // 1024, 'KB')
bg = np.array([200, 160, 108], np.float32); prev = []
for i in range(3): v = im[..., i][..., None]; a = np.clip((v - .10) / .08, 0, 1) * (np.clip(v * 1.6, .25, 1) if i < 2 else 1); c = np.where(v > .55, 12, np.where(v > .3, 26, 58)) * np.ones(3) if i < 2 else np.where(v > .6, 1.12, np.where(v > .32, .95, .78)) * np.array([232, 205, 160]); prev.append(bg * (1 - a) + c * a)
Image.fromarray(np.clip(np.concatenate(prev, 0), 0, 255).astype(np.uint8)).save(tmp + '/ink_prev.png')
