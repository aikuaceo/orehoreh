# 먹 튐 필름(8x4칸, 칸 128): 붓을 세게 턴 자국(마른 결의 뾰족한 획 대여섯) + 그 아래 물에 풀리는 옅은 먹구름. R 먹 A, G 먹 B(위로), B 흙먼지(부드럽고 넓은 뭉치)
# 쓰기: inkfilm.py <brush.png> <출력.png> <미리보기.png> [배경 그림]
import sys, os, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, zoom
BR, OUT, PREV = sys.argv[1:4]; BG = sys.argv[4] if len(sys.argv) > 4 else None; TMP = os.environ.get('FXTMP', 'art/g3fx/tex'); C, NF, S = 128, 32, 256
br = np.asarray(Image.open(BR).convert('RGB'), np.float32) / 255; bh = br.shape[0] // 4; stroke = lambda i: br[(i // 3) * bh:(i // 3 + 1) * bh, :, i % 3]
rng = np.random.default_rng(5); y, x = np.mgrid[0:S, 0:S].astype(np.float32); X, Y = (x + .5) / S - .5, .5 - (y + .5) / S
from functools import lru_cache
@lru_cache(None)
def noise(seed, f, oct=4):
    r = np.random.default_rng(seed); o = np.zeros((S, S), np.float32); a = 1; t = 0
    for _ in range(oct): g = r.random((f + 3, f + 3)).astype(np.float32); o += a * zoom(g, S / (f), order=3)[:S, :S]; t += a; a *= .5; f *= 2
    return (o / t - o.min() / t) / ((o.max() - o.min()) / t)
N1, N2, N3 = noise(1, 5), noise(2, 9), noise(3, 4)
ease = lambda t, k: 1 - np.exp(-t * k)
def flick(t, a, L, w, sid, off, bend, born, flip, wear):
    # 축을 따라 q(0 밑동..1 끝), 옆 p. 머리는 순식간에 뻗고 꼬리는 가운데부터 마른다
    tt = t - born
    if tt <= 0: return np.zeros((S, S), np.float32)
    c, s = np.cos(a), np.sin(a); dr = off + .05 * ease(tt, 3); u = (X * c + Y * s - dr) / L; v = (-X * s + Y * c) / w - bend * (u * u) * (L / w) * .5; h = ease(tt, 16); q = u / max(h, .05)
    m = (q > 0) & (q < 1) & (abs(v) < .5); smp = mc(stroke(sid), [np.clip((v * flip + .5) * bh, 0, bh - 1), np.clip(q * .96 + .02, 0, 1) * (br.shape[1] - 1)], order=1) * m
    er = np.clip((tt - .16) / (wear * 1.25), 0, 1.6); lim = er * 1.25 - q * .55 + (N2 - .5) * .35; return np.clip(smp * 1.15 - np.clip(lim, 0, 2), 0, 1) * np.clip(q * 9, 0, 1) ** .5
def blob(t, r, seed, sx, sy, a): c, s = np.cos(a), np.sin(a); nx = noise(seed, 4); R = r * (.7 + .5 * ease(t, 20)); d = np.hypot((X * c + Y * s) / sx, (-X * s + Y * c) / sy) / R + (nx - .5) * 1.15 + (N2 - .5) * .35; return np.clip((1.25 - d) * 1.9, 0, 1) * np.clip(1 - np.clip(t - .10, 0, 1) * 2.5 * (.35 + N1), 0, 1)
def drops(seed, n, up): 
    r = np.random.default_rng(seed); L = []
    for _ in range(n): a = r.uniform(0, 6.283); L.append((a if r.random() > up else r.uniform(.5, 2.6), r.uniform(.20, .46), r.pareto(2.2) * .006 + .005, r.uniform(1.2, 3.2)))
    return L
def dropf(t, D):
    o = np.zeros((S, S), np.float32)
    for a, q, r, e in D:
        d = q * ease(t, 13) + .03 * t; cx, cy = np.cos(a) * d, np.sin(a) * d - .10 * t * t; dx, dy = X - cx, Y - cy; u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a); k = r * max(0, 1 - t * 1.25)      # 멀리 갈수록 길쭉하다
        if k > .002: o = np.maximum(o, np.clip(1.6 - np.hypot(u / (1 + (e - 1) * (1 - ease(t, 6))), v) / k, 0, 1))
    return o
def cloud(name): return np.load(f'{TMP}/{name}.npy').astype(np.float32)
def up2(f): return zoom(f, S / f.shape[0], order=1)
def film(seed, spec, cl, up, cld):
    r = np.random.default_rng(seed); D = drops(seed + 9, 34, up); fr = []
    for i in range(NF):
        t = i / (NF - 1); v = np.zeros((S, S), np.float32)
        for (a, L, w, sid, off, bend, born) in spec: v = np.maximum(v, flick(t, np.radians(a), L, w, sid, off, bend, born, 1 if sid % 2 else -1, .62))
        v = np.maximum(v, blob(t, *cld)); v = np.maximum(v, dropf(t, D)); q = min(NF - 1, 3 + int(i * .93)); w = up2(cl[q]); w = w / max(.12, float(np.percentile(w[w > .05], 88)) if (w > .05).any() else 1); warm = np.clip(t * 9, 0, 1); hole = np.clip((t - .42) * 1.25, 0, 1); wash = np.clip(np.clip(w, 0, 1.1) - hole * (.10 + 1.05 * N1), 0, 1) * .50 * warm
        v = np.maximum(gf(v, .8), wash); e = np.clip(np.minimum(np.minimum(x, S - 1 - x), np.minimum(y, S - 1 - y)) / 10, 0, 1); fr.append(zoom(gf(v * e, .9), .5, order=1))
    return np.clip(np.array(fr), 0, 1)
A = film(11, [(24, .44, .17, 6, .01, .5, 0), (152, .40, .15, 1, .0, -.6, .01), (205, .37, .19, 5, .0, .7, .0), (318, .42, .13, 6, .02, -.4, .015), (88, .30, .12, 1, .03, .6, .02), (262, .26, .10, 7, .04, .3, .02), (122, .34, .06, 7, .06, .3, .01), (348, .38, .05, 7, .06, -.5, .02)], cloud('ia'), 0, (.105, 21, 1.35, .85, .5))
B = film(17, [(78, .47, .17, 5, -.04, .5, 0), (112, .44, .15, 6, -.02, -.7, .01), (47, .38, .12, 1, .0, .8, .02), (150, .33, .11, 6, .02, -.5, .02), (18, .30, .09, 7, .03, .6, .01), (232, .22, .12, 1, .02, .4, .0), (300, .24, .10, 6, .02, -.4, .01), (95, .46, .05, 7, .02, .2, .02)], cloud('ib'), .6, (.095, 27, .85, 1.25, .2))
# ── 흙먼지: 크고 부드러운 뭉치 다섯이 옆으로 퍼지며 엷어진다. 가장자리는 붓으로 문지른 듯 풀린다
def dust():
    r = np.random.default_rng(3); L = [(-.60, .10, 1.05, .0), (.55, .05, 1.0, .02), (.02, .42, 1.2, .0), (-.25, -.05, .9, .03), (.32, .34, .82, .05), (-.42, .40, .74, .06)]; fr = []; W1, W2 = noise(41, 3, 5), noise(42, 6, 4); st = stroke(5); 
    for i in range(NF):
        t = i / (NF - 1); e = 1 - (1 - t) ** 2.4; px, py = X + (W1 - .5) * (.10 + .08 * t), Y + (W2 - .5) * (.08 + .06 * t); g = np.zeros((S, S), np.float32); 
        for cx, cy, s, b in L: k = .10 + .26 * e; R = (.085 + .135 * e) * s; d = np.hypot(px - cx * k, (py + .13 - cy * k - .05 * e) * 1.12) / R; g = 1 - (1 - g) * (1 - np.clip(1.25 - d, 0, 1) ** 1.25 * .82)
        g *= np.clip((Y + .40 + (W2 - .5) * .10) * 9, 0, 1); er = np.clip((t - .10) / .90, 0, 1) ** 1.15; g = np.clip(g * (1.0 - .30 * er) - er * (.18 + .72 * W2) * .95, 0, 1); ed = np.clip(np.minimum(np.minimum(x, S - 1 - x), np.minimum(y, S - 1 - y)) / 14, 0, 1); fr.append(zoom(gf(g * ed, 1.6), .5, order=1))
    return np.clip(np.array(fr) * 1.08, 0, 1)
Du = dust(); sheet = lambda f: np.block([[f[r * 8 + c] for c in range(8)] for r in range(4)]); im = np.stack([sheet(A), sheet(B), sheet(Du)], -1); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(OUT, optimize=True); print(OUT, im.shape, os.path.getsize(OUT) // 1024, 'KB')
# ── 미리보기: 실제 화면 위에 실제 크기로 얹어 본다
ss = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
def over(bg, f, cx, cy, size, k, kind, ang=0):
    n = int(size); r = Image.fromarray(f).resize((n, n), Image.BICUBIC).rotate(ang, Image.BICUBIC); d = np.asarray(r, np.float32); x0, y0 = int(cx - n / 2), int(cy - n / 2); H, W = bg.shape[:2]; sx, sy = max(0, -x0), max(0, -y0); ex, ey = min(n, W - x0), min(n, H - y0); 
    if ex <= sx or ey <= sy: return
    d = d[sy:ey, sx:ex]; R = bg[y0 + sy:y0 + ey, x0 + sx:x0 + ex]; w = .045
    if kind == 'ink': wash = ss(.17 + .16 * k, .17 + .16 * k + w, d); dk = ss(.52 + .10 * k, .52 + .10 * k + w, d); a = wash * (.42 + .56 * dk) * (1 - k ** 5); c = np.array([27, 23, 32]) * (1 - dk[..., None]) + np.array([5, 4, 8]) * dk[..., None]
    else: o = np.roll(np.roll(d, int(-n * .045), 1), int(n * .06), 0); lit = ss(-.02, .16, d - o + .05); a = ss(.06, .34, d) * .62; c = np.array([176, 140, 100]) * (1 - lit[..., None]) + np.array([246, 224, 178]) * lit[..., None]
    R[:] = R * (1 - a[..., None]) + c * a[..., None]
rows = []
for kind, fs, sz in (('ink', (A, B), (64, 150)), ('dust', (Du,), (60, 150))):
    for ph in (.06, .16, .36, .58, .80):
        b = np.asarray(Image.open(BG).convert('RGB').crop((1124, 780, 1686, 1040)), np.float32).copy() if BG else np.full((260, 562, 3), (200, 160, 108), np.float32); r = np.random.default_rng(9)
        for j in range(9): kf = ph ** (.80 if kind == 'ink' else .85); f = fs[j % len(fs)]; q = kf * 31; f0, f1 = f[int(q)], f[min(31, int(q) + 1)]; over(b, f0 + (f1 - f0) * (q % 1), 40 + j * 60, 90 + r.uniform(0, 110), (sz[0] + (sz[1] - sz[0]) * (1 - (1 - ph) ** 2.2)) * r.uniform(.6, 1.1), ph, kind, r.uniform(-180, 180) if kind == 'ink' and j % 2 == 0 else r.uniform(-20, 20))
        rows.append(b)
g = [np.concatenate(rows[i:i + 2], 1) for i in range(0, 10, 2)]; Image.fromarray(np.clip(np.concatenate(g, 0), 0, 255).astype(np.uint8)).save(PREV)
Image.fromarray((np.concatenate([im[..., 0], im[..., 1], im[..., 2]], 0) * 255).astype(np.uint8)).save(PREV.replace('.png', '_sheet.png'))
