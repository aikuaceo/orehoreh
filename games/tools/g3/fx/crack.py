# 땅 갈라짐 그림(1024): R 갈라진 틈까지의 가까움(1=틈 속), G 금이 닿는 시각(0 가운데~1 끝), B 깨진 판의 명암(.5=평평)
import sys, os, numpy as np; from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, label; from PIL import Image
OUT = sys.argv[1]; N = 1024; tmp = os.environ.get('FXTMP', '/tmp'); r = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 11)
W = np.zeros((N, N), np.float32); T = np.zeros((N, N), np.float32); M = np.zeros((N, N), bool); C = N / 2; R = N * .47
def put(x, y, w, t):
    i, j = int(round(y)), int(round(x))
    if 2 < i < N - 3 and 2 < j < N - 3 and w > W[i, j]: M[i, j] = True; W[i, j] = w; T[i, j] = t
paths = []
def grow(x, y, a, w, t, L, depth, rad):
    s = 0; pts = []; kink = 0
    while s < L:
        if s >= kink: da = r.normal(0, .42 if depth == 0 else .55); kink = s + r.uniform(16, 46) * (1 if depth == 0 else .7); a0 = np.arctan2(y - C, x - C); a = a + da; dev = (a - a0 + np.pi) % (2 * np.pi) - np.pi; a -= dev * (.55 if depth == 0 else .12)
        x += np.cos(a); y += np.sin(a); s += 1; rr = np.hypot(x - C, y - C); 
        if rr > R * rad: break
        ww = w * max(0, 1 - s / L) ** .8 * (.8 + .35 * np.sin(s * .13 + a * 3) * r.uniform(.6, 1)); tt = t + s / R * .92; put(x, y, max(ww, .25), tt); pts.append((x, y, ww, tt, a))
        if depth < 3 and r.random() < (.0125 if depth == 0 else .008) and s > 24: grow(x, y, a + r.choice([-1, 1]) * r.uniform(.55, 1.2), ww * r.uniform(.45, .8), tt, L * r.uniform(.22, .46), depth + 1, min(1, rad * 1.02))
    paths.append(pts)
K = 8
for k in range(K): a = (k + r.uniform(-.26, .26)) / K * 6.2832; grow(C + 7 * np.cos(a), C + 7 * np.sin(a), a, r.uniform(12, 23), 0, R * r.uniform(.78, 1.25), 0, r.uniform(.8, 1.0))
main = [p for p in paths if len(p) > R * .5]; main.sort(key=lambda p: np.arctan2(p[len(p) // 3][1] - C, p[len(p) // 3][0] - C))
for i in range(len(main)):                            # 이웃한 큰 금을 잇는 둥근 금(충격 자국)
    p, q = main[i], main[(i + 1) % len(main)]
    for f in np.sort(r.uniform(.12, .85, 3) + np.array([0, .03, .06])):
        u, v = p[min(len(p) - 1, int(f * R))], q[min(len(q) - 1, int((f + r.uniform(-.05, .07)) * R)) if int((f) * R) < len(q) else -1]
        a0, a1 = np.arctan2(u[1] - C, u[0] - C), np.arctan2(v[1] - C, v[0] - C); d = (a1 - a0 + 2 * np.pi) % (2 * np.pi); r0, r1 = np.hypot(u[0] - C, u[1] - C), np.hypot(v[0] - C, v[1] - C)
        if d > 1.7 or r.random() < .12: continue
        n = int(max(r0, r1) * d) + 2; ph = r.uniform(0, 6, 3); w0 = r.uniform(3, 11) * (1 - f * .55); seg = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 7), r.normal(0, .035 * R * (.4 + f), 7) * np.array([0, 1, 1, 1, 1, 1, 0]))
        for s in range(n): z = s / n; ang = a0 + d * z; rr = r0 + (r1 - r0) * z + seg[s]; put(C + np.cos(ang) * rr, C + np.sin(ang) * rr, max(.3, w0 * (.25 + .95 * abs(2 * z - 1) ** 1.4)), u[3] + .05 + abs(z - .5) * -.04)
d, (iy, ix) = edt(~M, return_indices=True); w = W[iy, ix]; t = T[iy, ix]; g = gf(r.standard_normal((N, N)), 2.0); g /= g.std(); g2 = gf(r.standard_normal((N, N)), 6); g2 /= g2.std(); dd = d - w + g * .7 + g2 * .5
# 판 나누기: 틈으로 둘러싸인 조각마다 기울기를 달리한다
solid = d > np.maximum(1.0, w * .55); lb, n = label(solid); tilt = r.normal(0, 1, (n + 1, 2)); lift = r.uniform(-1, 1, n + 1); size = np.bincount(lb.ravel(), minlength=n + 1); Y, X = np.mgrid[0:N, 0:N].astype(np.float32); rad = np.hypot(X - C, Y - C) / R
lava = (size < 9000) & (size > 420) & (r.random(n + 1) < .40); lava[0] = False; hot = gf((lava[lb] & solid).astype(np.float32), 1.2); hot = hot * np.clip(1.25 - rad, 0, 1)
gy, gx = np.gradient(gf(np.minimum(d, 14), 1.6)); sh = -(gx * .75 + gy * .66) * .95; near = np.exp(-np.maximum(dd, 0) / 9); shade = .5 + .5 * np.clip(sh * near * 1.3 + (lift[lb] * .20 + (tilt[lb][..., 0] * (X - C) + tilt[lb][..., 1] * (Y - C)) / N * .22) * (lb > 0) + g * .035, -1, 1)
Rf = np.clip(1 - np.maximum(dd, 0) / 34, 0, 1) ** 1.5; Rf = np.where(dd < 0, .80 + .20 * np.clip(-dd / 6, 0, 1), Rf * .80); Rf = np.maximum(Rf, hot * (.84 + .10 * np.clip(g2 * .5 + .5, 0, 1))); edge = np.clip((1.0 - rad) / .10, 0, 1); Rf *= edge; shade = .5 + (shade - .5) * edge
tt = np.clip(np.maximum(gf(t, 1.0), rad * .55), 0, 1); im = np.stack([Rf, tt, shade], -1); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT, optimize=True); print(OUT, im.shape, os.path.getsize(OUT) // 1024, 'KB', '판', n, '용암', int(lava.sum()))
bg = np.array([196, 150, 98], np.float32) / 255; c = bg * (.28 + .85 * shade[..., None]); a = Rf[..., None]; heat = np.clip((a - .30) / .7, 0, 1); lc = np.where(a > .93, [1, .95, .7], np.where(a > .84, [1, .72, .2], np.where(a > .78, [1, .42, .08], [.62, .10, .05]))); c = c * (1 - .82 * np.clip(a * 1.6 + .25 * edge[..., None], 0, 1)); c = np.where(a > .70, lc, c + heat ** 2 * np.array([.7, .10, .02])); Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((768, 768), Image.LANCZOS).save(tmp + '/crack_prev.png')
