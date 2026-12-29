# 먹 튐 필름(플립북 8x4칸, 칸 128): 붓으로 후려친 먹처럼 날카로운 물줄기가 뻗고, 가운데 막이 찢겨 구멍이 나고, 줄기가 방울로 끊어지며 물속처럼 휘어 사라진다.
# R 먹 A(사방), G 먹 B(위로 치솟음), B 만화 먼지(둥근 뭉치의 두께). 값 .5 = 가장자리, 아래쪽은 번진 옅은 먹
import sys, os, time, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
OUT = sys.argv[1]; C = 128; NF = 32; SS = 3; N = C * SS; tmp = os.environ.get('FXTMP', '/tmp'); T0 = time.time()
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); X0 = (xx + .5) / N * 2 - 1; Y0 = 1 - (yy + .5) / N * 2       # 위가 +
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def curl(seed, s=5.0):
    r = np.random.default_rng(seed); f = gf(r.normal(size=(N, N)).astype(np.float32), N / s / 2.2, mode='wrap'); f /= np.abs(f).max(); gy, gx = np.gradient(f); m = np.sqrt((gx ** 2 + gy ** 2).mean()) * 2; return gy / m, -gx / m
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def splash(seed, up=0.0, jets=30, reach=.92, grav=.10):
    r = np.random.default_rng(seed); J = []
    for k in range(jets):
        th = (k + r.uniform(-.42, .42)) / jets * 6.2832; big = r.random() < .3; sp = r.uniform(.42, .78) if not big else r.uniform(.72, 1.0); w = r.uniform(.034, .058) if big else r.uniform(.010, .026)
        if up: sp *= .55 + .75 * np.clip(np.sin(th), -.35, 1) ** 1.0 * up + .25
        J.append((th, sp, w, r.uniform(0, 6.28), r.uniform(2, 4.5), r.uniform(-.5, .5)))
    H = [(r.uniform(-.24, .24), r.uniform(-.24, .24) + .10 * up, r.uniform(.05, .13), r.uniform(.10, .34)) for _ in range(13)]; S = [(r.uniform(0, 6.28), r.uniform(.55, 1.05), r.uniform(.008, .026), r.uniform(.0, .12)) for _ in range(34)]; c1, c2 = curl(seed + 5, 4.0), curl(seed + 9, 9.0); fr = []
    for i in range(NF):
        t = i / (NF - 1); warp = .010 + .115 * t ** 1.5; X = X0 + (c1[0] * .8 + c2[0] * .35) * warp; Y = Y0 + (c1[1] * .8 + c2[1] * .35) * warp + grav * t * t * .9 - .10 * up * t; g = 1 - np.exp(-3.9 * (t + .055)); d = np.hypot(X, Y - .06 * up); a = np.arctan2(Y, X)
        R0 = (.13 + .20 * g) * (1 + .10 * np.sin(a * 5 + 1.3) + .07 * np.sin(a * 9 + .4)) - .10 * sst(.35, 1, t); f = d - R0                 # 가운데 막
        for th, sp, w, ph, nb, bend in J:
            L = reach * sp * g; b = L * .93 * sst(.13, .72, t + (sp - .6) * .12); dx, dy = np.cos(th), np.sin(th); s = X * dx + Y * dy; q = -X * dy + Y * dx + bend * .10 * np.clip(s, 0, 1) ** 2; u = np.clip((s - b) / max(L - b, 1e-3), 0, 1); so = s - np.clip(s, b, L); beads = .5 + .5 * np.cos(u * nb * 6.2832 + ph); br = sst(.22, .85, t); wd = w * (1.18 - .75 * u) * (1 - br * .95 * (1 - beads)) * (1 - .30 * t); f = smin(f, np.hypot(q, so) - wd, .030); hd = w * (1.25 + .25 * beads.mean()) * (1 - .35 * t); f = smin(f, np.hypot(q, s - L) - hd, .018)
        for th, sp, w, dl in S:
            q = max(0, g * 1.12 - dl) * sp * reach; px, py = np.cos(th) * q, np.sin(th) * q * (1 if not up else (1.1 if np.sin(th) > 0 else .5)); f = np.minimum(f, np.hypot(X - px, Y - py) - w * (1 - .4 * t))
        for hx, hy, hr, ht in H: rr = hr * 1.9 * sst(ht, ht + .42, t); f = -smin(-f, np.hypot((X - hx * (1 + 1.2 * t)) * 1.1, Y - hy * (1 + 1.2 * t)) - rr, .02) if rr > .002 else f      # 막에 난 구멍
        soft = .030 + .115 * t; v = np.clip(.5 - f / (2 * soft), 0, 1); m = np.minimum(np.minimum(xx, N - 1 - xx), np.minimum(yy, N - 1 - yy)) / (5. * SS); fr.append((v * np.clip(m, 0, 1)).reshape(C, SS, C, SS).mean((1, 3)))
    return np.array(fr)
def puff(seed, n=15):
    r = np.random.default_rng(seed); B = []
    for k in range(n): th = (k + r.uniform(-.35, .35)) / n * 6.2832 * 2; o = k % 2; B.append((th, (.50 if o else .24) * r.uniform(.8, 1.15), (.21 if o else .30) * r.uniform(.8, 1.2), r.uniform(0, .30), r.uniform(-.1, .1)))
    c1, fr = curl(seed + 3, 5.0), []
    for i in range(NF):
        t = i / (NF - 1); g = 1 - np.exp(-3.4 * (t + .10)); X = X0 + c1[0] * .035; Y = Y0 + c1[1] * .035 - .10 * t; h = np.zeros((N, N), np.float32)
        for th, q, rad, dl, dy in B:
            e = np.clip((t - .30 - dl) / (.70 - dl * .6), 0, 1); R = rad * (.55 + .55 * g) * (1 - e ** 1.5); px, py = np.cos(th) * q * g * 1.18, np.sin(th) * q * g * .92 + dy
            if R > .008: dd = (X - px) ** 2 + (Y - py) ** 2; h = np.maximum(h, np.sqrt(np.clip(R * R - dd, 0, None)) / .34)
        m = np.minimum(np.minimum(xx, N - 1 - xx), np.minimum(yy, N - 1 - yy)) / (5. * SS); fr.append((np.clip(h, 0, 1) * np.clip(m, 0, 1)).reshape(C, SS, C, SS).mean((1, 3)))
    return np.array(fr)
def sheet(fr): return np.block([[fr[r * 8 + c] for c in range(8)] for r in range(NF // 8)])
A = splash(41); print('A', time.time() - T0); B = splash(58, up=1.0, jets=26, grav=.20); print('B', time.time() - T0); D = puff(12); print('C', time.time() - T0)
im = (np.stack([sheet(A), sheet(B), sheet(D)], -1) * 255 + .5).astype(np.uint8); Image.fromarray(im).save(OUT, optimize=True); print(OUT, im.shape, os.path.getsize(OUT) // 1024, 'KB', time.time() - T0)
bg = np.array([200, 160, 108], np.float32); prev = []
for i in range(3):
    v = im[..., i][..., None] / 255.; k = np.tile(np.arange(NF).reshape(4, 8).repeat(C, 0).repeat(C, 1)[..., None] / 31., (1, 1, 1))
    if i < 2: al = np.clip((v - (.20 + .16 * k)) / .06, 0, 1); dk = np.clip((v - (.36 + .30 * k)) / .06, 0, 1); a = al * (.45 + .55 * dk) * (1 - k ** 3); c = np.array([10, 9, 14]) * dk + np.array([88, 78, 84]) * (1 - dk)
    else: l = np.roll(np.roll(v, 4, 0), -4, 1); sh = v - l; a = np.clip((v - .06) / .05, 0, 1); c = np.where(sh > .02, 1.1, np.where(sh > -.06, .94, .80)) * np.array([222, 194, 148])
    prev.append(bg * (1 - a) + c * a)
Image.fromarray(np.clip(np.concatenate(prev, 0), 0, 255).astype(np.uint8)).save(tmp + '/splash_prev.png')
