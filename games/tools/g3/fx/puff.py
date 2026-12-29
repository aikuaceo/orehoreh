# 만화 먼지 필름(8x4칸, 칸 128): 넓고 둥근 뭉치 다섯. 톤은 둘(밝은 면·그늘). 사라질 때는 뭉치마다 안쪽부터 파여 초승달로 얇아진다.
# 값: 0 바깥 · .25~.45 그늘 · .55~1 밝은 면  → 셰이더에서 .13 과 .50 두 번만 끊는다. 결과는 먹 필름(splash.png)의 B 칸에 담는다: puff.py 먹필름.png 나갈파일.png
import sys, os, time, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf
SRC, OUT = sys.argv[1], sys.argv[2]; C = 128; NF = 32; SS = 3; N = C * SS; tmp = os.environ.get('FXTMP', '/tmp'); T0 = time.time()
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); X0 = (xx + .5) / N * 2 - 1; Y0 = 1 - (yy + .5) / N * 2
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def curl(seed, s):
    r = np.random.default_rng(seed); f = gf(r.normal(size=(N, N)).astype(np.float32), N / s / 2.2, mode='wrap'); f /= np.abs(f).max(); gy, gx = np.gradient(f); m = np.sqrt((gx ** 2 + gy ** 2).mean()) * 2; return gy / m, -gx / m
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
#      x, y, 반지름, 시작 늦음, 파이는 쪽(각)
L = [(.02, -.02, .47, .00, 4.4), (-.44, -.16, .33, .03, 5.6), (.45, -.14, .35, .05, 3.7), (-.20, .32, .31, .08, 5.0), (.24, .36, .27, .12, 4.1), (.62, .20, .15, .10, 3.6), (-.66, .16, .13, .14, 5.8)]
c1, c2 = curl(7, 3.2), curl(19, 7.0); fr = []
for i in range(NF):
    t = i / (NF - 1); g = 1 - np.exp(-3.6 * (t + .09)); wp = .020 + .06 * t; X = X0 + (c1[0] + .4 * c2[0]) * wp; Y = Y0 + (c1[1] + .4 * c2[1]) * wp - .05 * t; H = np.full((N, N), -1., np.float32); f = np.full((N, N), 9., np.float32)
    for x, y, r, dl, ha in L:
        k = np.clip((t - .26 - dl) / (.74 - dl), 0, 1); R = r * (.62 + .46 * g) * (1 - .18 * k); px, py = x * g * 1.12, y * g * 1.05 + .03 * t; d = np.hypot(X - px, Y - py); q = d - R
        if k > 0: hr = R * 1.06 * sst(0, 1, k) ** .8; off = R * (1.02 - .98 * k); q = np.maximum(q, hr - np.hypot(X - px - np.cos(ha) * off, Y - py - np.sin(ha) * off))     # 파임
        f = np.minimum(f, q); h = np.sqrt(np.clip(R * R - d * d, 0, None)) + .10 * (y + .3); H = np.where(d < R, smax(H, h, .05), H)
    hs = gf(H, 3.0); gy, gx = np.gradient(hs); nx, ny = -gx * N / 2, gy * N / 2; nl = np.sqrt(nx * nx + ny * ny + 1); lit = (nx * -.42 + ny * .72 + .52) / nl; lit = gf(lit, 2.0)
    v = np.where(True, .30 + .20 * np.clip((lit - .30) / .16 + 0, -1, 1) + .20, 0); m = np.clip(.5 - f / .03, 0, 1); mm = np.minimum(np.minimum(xx, N - 1 - xx), np.minimum(yy, N - 1 - yy)) / (5. * SS); fr.append((np.clip(v, .25, .75) * m * np.clip(mm, 0, 1)).reshape(C, SS, C, SS).mean((1, 3)))
S = np.block([[fr[r * 8 + c] for c in range(8)] for r in range(4)]); im = np.asarray(Image.open(SRC).convert('RGB')).copy(); im[..., 2] = np.clip(S * 255 + .5, 0, 255).astype(np.uint8); Image.fromarray(im).save(OUT, optimize=True); print(OUT, os.path.getsize(OUT) // 1024, 'KB', time.time() - T0)
bg = np.array([200, 160, 108], np.float32); v = S[..., None]; a = np.clip((v - .11) / .05, 0, 1) * .72; c = np.where(v > .5, 1, 0) * np.array([232, 205, 160]) + np.where(v > .5, 0, 1) * np.array([176, 146, 112]); Image.fromarray(np.clip(bg * (1 - a) + c * a, 0, 255).astype(np.uint8)).save(tmp + '/puff_prev.png')
