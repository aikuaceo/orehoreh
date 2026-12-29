"""겨울 버드나무(willow_w) 그림을 새로 그린다: 줄기·굵은 가지·늘어진 잔가지, 가지 윗면의 눈. 원본 그림판은 art/g2env_f/trees_w_orig.webp 에 둔다.
/opt/art/bin/python -I willow_thin.py"""
import json, os, shutil, math, numpy as np
from PIL import Image, ImageDraw
G = '/work/games/'; F = G + 'g2/assets/env/veg/g2env_f_trees_w_a.webp'; O = G + 'art/g2env_f/trees_w_orig.webp'; FN = F.replace('_a.webp', '_n.jpg'); ON = O.replace('.webp', '_n.jpg')
for a, b in ((F, O), (FN, ON)):
    if not os.path.exists(b): shutil.copyfile(a, b)
rng = np.random.default_rng(23); im = Image.open(O).convert('RGBA'); A = np.asarray(im, np.float32).copy() / 255; W, H = im.size; u, v, w, h = json.load(open(G + 'g2/assets/env/veg/g2env_f.json'))['g2env_f_trees_w']['willow_w']['uv']; x0, y0, x1, y1 = [int(round(q)) for q in (u * W, v * H, (u + w) * W, (v + h) * H)]
n = y1 - y0; SS = 4; N = n * SS; C = np.zeros((N, N, 4), np.float32); layers = []
def stroke(P, r0, r1, col, snow=0., z=0.): layers.append((z, [tuple(p) for p in P], r0, r1, col, snow))
bark = np.array((.105, .088, .070)); twig = np.array((.180, .150, .092)); limbs = []
def limb(p, a, L, r, depth, z):
    """위로 뻗다 바깥으로 휘는 굵은 가지"""
    P = [np.array(p, float)]; m = 14; a0 = a
    for i in range(m): t = i / m; a += rng.normal(0, .07) + (math.copysign(.055, math.cos(a0)) * (-1 if False else 1)) * (-.6 if depth == 0 else -.2) * 0 + rng.normal(0, .02); P.append(P[-1] + L / m * np.array((math.cos(a), -math.sin(a))))
    stroke(P, r, r * .42, bark * rng.uniform(.8, 1.15) * (1 - .25 * z), 1., z); limbs.append((P, r, depth, z, a)); return P, a
def drop(p, a, L, z, up=.0):
    """늘어지는 잔가지: 끝이 살짝 솟았다가 제 무게로 처진다"""
    q = np.array(p, float); vx, vy = math.cos(a) * rng.uniform(.35, 1.0), -abs(math.sin(a)) * rng.uniform(.3, 1.) - up; P = [q]; st = L / 26; w = rng.uniform(.8, 1.25)
    for i in range(26): vy += .17 * w; vx *= .90; l = math.hypot(vx, vy); q = q + st * np.array((vx / l, vy / l)) + (rng.normal(0, .0011), 0); P.append(q)
    b = rng.uniform(.62, 1.25) * (1 - .35 * z); stroke(P, rng.uniform(.0007, .0013), .0004, twig * b * np.array((1, rng.uniform(.94, 1.04), rng.uniform(.8, 1.15))), .15, z)
# 줄기
T = [np.array((.500, .99)), np.array((.497, .90)), np.array((.492, .82)), np.array((.489, .75)), np.array((.492, .70))]; stroke(T, .0215, .0165, bark, .3, .0); fork = T[-1]
for i, (a, L, r) in enumerate([(2.62, .25, .0098), (2.18, .29, .0120), (1.75, .33, .0122), (1.38, .35, .0118), (.95, .30, .0112), (.50, .25, .0095), (2.42, .22, .0075), (1.05, .33, .0078)]):
    z = 0. if i < 6 else .5; P, a1 = limb(fork + rng.normal(0, .004, 2) + (0, .02 * (i > 5)), a, L, r, 0, z)
    for j in range(5): k = rng.integers(5, 14); b = a + rng.choice((-1, 1)) * rng.uniform(.30, .85); limb(P[k], b, L * rng.uniform(.30, .55), r * rng.uniform(.34, .5), 1, z + rng.uniform(0, .4))
for P, r, d, z, a in list(limbs):
    for k in range(3, len(P)):
        for _ in range(4 if d else 3):
            if rng.random() < .52: drop(P[k] + rng.normal(0, .003, 2), a + rng.normal(0, 1.0), rng.uniform(.14, .44) * (1 if P[k][1] < .55 else .72), z + rng.uniform(-.3, .5), rng.uniform(0, .9))
layers.sort(key=lambda s: -s[0]); I = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(I); sr = lambda c: tuple(int(255 * np.clip(q, 0, 1) ** (1 / 2.2) + .5) for q in c)
for z, P, r0, r1, col, sn in layers:
    m = len(P) - 1
    for i in range(m):
        t = i / m; r = (r0 + (r1 - r0) * t) * N; a, b = P[i], P[i + 1]; A2, B2 = (a[0] * N, a[1] * N), (b[0] * N, b[1] * N); w = max(1, int(round(2 * r))); dx, dy = B2[0] - A2[0], B2[1] - A2[1]; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l, dx / l
        if ny > 0: nx, ny = -nx, -ny
        d.line([A2, B2], fill=(*sr(col * (1 - .3 * t)), 255), width=w)
        if r > 2.5: d.ellipse([B2[0] - r, B2[1] - r, B2[0] + r, B2[1] + r], fill=(*sr(col * (1 - .3 * t)), 255)); s = r * .45; d.line([(A2[0] - r * .35, A2[1]), (B2[0] - r * .35, B2[1])], fill=(*sr(col * 1.45), 255), width=max(1, int(r * .7)))          # 왼쪽에서 드는 빛
        if sn and r > 1.6 and abs(dx) / l > .30 and rng.random() < sn * .9: s = r * .62; d.line([(A2[0] + nx * s, A2[1] + ny * s), (B2[0] + nx * s, B2[1] + ny * s)], fill=(*sr((.62, .66, .72)), 255), width=max(2, int(r * .5)))
c = np.asarray(I, np.float32) / 255; c = c.reshape(n, SS, n, SS, 4); a = c[..., 3:]; al = a.mean((1, 3)); rgb = ((c[..., :3] ** 2.2 * a).mean((1, 3)) / np.maximum(al, 1e-4)) ** (1 / 2.2); m = al[..., 0] > 0
for _ in range(20):                                                                                                                              # 빈 곳으로 색 번짐(작은 그림에서 테두리가 희지 않게)
    s = np.zeros_like(rgb); k = np.zeros((n, n, 1), np.float32)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): q = np.roll(m, (dy, dx), (0, 1))[..., None]; s += np.roll(rgb, (dy, dx), (0, 1)) * q; k += q
    f = ~m & (k[..., 0] > 0); rgb[f] = (s / np.maximum(k, 1))[f]; m |= f
rgb[~m] = rgb[m].mean(0); A[y0:y1, x0:x1, :3] = rgb; A[y0:y1, x0:x1, 3] = np.clip(al[..., 0] * 1.18, 0, 1); o = Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); o.save(F, quality=80, alpha_quality=78, method=6, exact=True)
# 법선: 가지 다발을 둥근 덩이로
nm = Image.open(ON).convert('RGB'); s = nm.size[0] / W; q = int(n * s); yy, xx = np.mgrid[0:q, 0:q] / q; X, Y = (xx - .5) / .5, (yy - .55) / .5; z = np.sqrt(np.clip(1 - .5 * X * X - .5 * Y * Y, .1, 1)); nn = np.dstack([X * .6, -Y * .55, z]); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); nm.paste(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)), (int(round(x0 * s)), int(round(y0 * s)))); nm.save(FN, quality=84)
print(os.path.getsize(F) // 1024, 'KB', '가지', len(layers), '덮임', round(float(al.mean()), 3)); b = Image.new('RGB', (1180, 580), (150, 158, 166)); p = im.crop((x0, y0, x1, y1)); b.paste(p, (0, 0), p); q = o.crop((x0, y0, x1, y1)); b.paste(q, (600, 0), q); t = q.resize((60, 60), Image.LANCZOS); b.paste(t, (560, 500), t); b.save(G + 'art/g2env_f/wil.jpg', quality=90)
