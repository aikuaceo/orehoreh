# 서리꽃 그림(512): 얼음 결정이 자라는 모형(Kobayashi 상전이)으로 자란 순서를 얻는다. R 자란 순서(0 먼저~1 나중, 255=안 자람은 0 으로 뒤집음), G 결정의 등줄기(높이), B 얼음판 깎인 면의 명암
import sys, os, time, numpy as np; from scipy.ndimage import gaussian_filter as gf, zoom, distance_transform_edt as edt; from PIL import Image
OUT = sys.argv[1]; tmp = os.environ.get('FXTMP', '/tmp'); n = 400; dx = .03; dt = 1.7e-4; eps = .0098; tau = 3e-4; K = 1.95; al = .9; ga = 10.; delta = .055; J = 6; r = np.random.default_rng(4); t0 = time.time()
Y, X = np.mgrid[0:n, 0:n].astype(np.float32); p = np.zeros((n, n), np.float32); T = np.zeros((n, n), np.float32); th = np.zeros((n, n), np.float32); arr = np.full((n, n), 9., np.float32); seeds = []
for k in range(7): a = k * 2.399 + .4; q = (.0 if k == 0 else r.uniform(.12, .27)) * n; seeds.append((n / 2 + np.cos(a) * q, n / 2 + np.sin(a) * q, r.uniform(0, 1.05)))
best = np.full((n, n), 1e9, np.float32)
for (x, y, a) in seeds: d = np.hypot(X - x, Y - y); p[d < 3.2] = 1; m = d < best; best[m] = d[m]; th[m] = a
def lap(a): return (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) * 2 / 3 + (np.roll(np.roll(a, 1, 0), 1, 1) + np.roll(np.roll(a, 1, 0), -1, 1) + np.roll(np.roll(a, -1, 0), 1, 1) + np.roll(np.roll(a, -1, 0), -1, 1)) / 6 - a * 10 / 3
gx = lambda a: (np.roll(a, -1, 1) - np.roll(a, 1, 1)) / (2 * dx); gy = lambda a: (np.roll(a, -1, 0) - np.roll(a, 1, 0)) / (2 * dx); steps = int(sys.argv[2]) if len(sys.argv) > 2 else 3600
for i in range(steps):
    px, py = gx(p), gy(p); a = np.arctan2(py, px); c = np.cos(J * (a - th)); e = eps * (1 + delta * c); de = -eps * delta * J * np.sin(J * (a - th)); f = gy(e * de * px) - gx(e * de * py); m = al / np.pi * np.arctan(ga * K * 0 + ga * (1 - T) * -1 * -1 - ga * 0 * T) if False else al / np.pi * np.arctan(ga * (1 - T))
    dp = (f + e * e * lap(p) / dx ** 2 + p * (1 - p) * (p - .5 + m)) / tau; dp += (p * (1 - p)) * .012 / tau * (r.random((n, n), np.float32) - .5); dp *= dt * .6; p = p + dp; T = T + dt * .6 * lap(T) / dx ** 2 + K * dp; hit = (p > .5) & (arr > 1.5); arr[hit] = i / steps
    if i % 600 == 0: print(i, round(time.time() - t0, 1), float((p > .5).mean()))
print('자람', (p > .5).mean(), time.time() - t0); np.savez(tmp + '/frost.npz', arr=arr, p=p)
