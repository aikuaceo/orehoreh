"""언 강의 얼음(g2env_f_ice): 푸른 잿빛 얼음, 흰 금, 바람에 쓸린 눈가루. 이음매 없는 1024 한 장이 14m 를 덮는다.
/opt/art/bin/python -I ice.py [미리보기.jpg]"""
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
G = '/work/games/'; OUT = G + 'g2/assets/env/ground/'; S = 1024; rng = np.random.default_rng(14)
def noise(beta, ax=1., ay=1., s=S, lo=1.):
    """이음매 없는 구름 무늬(0~1): beta 가 클수록 덩어리가 크다"""
    f = np.fft.fft2(rng.normal(0, 1, (s, s))); y, x = np.meshgrid(np.fft.fftfreq(s) * s * ay, np.fft.fftfreq(s) * s * ax, indexing='ij'); r = np.hypot(x, y); r[0, 0] = 1; a = np.real(np.fft.ifft2(f * np.where(r < lo, 0, r ** (-beta / 2)))); return (np.argsort(np.argsort(a.ravel())).reshape(s, s) / (s * s - 1)).astype(np.float32)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lines(L, k=2):
    """이어지는 금: L = [(점들, 굵기 px)]"""
    im = Image.new('L', (S * k, S * k), 0); d = ImageDraw.Draw(im)
    for P, w in L:
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                q = [(float((x + ox) * S * k), float((y + oy) * S * k)) for x, y in P]
                if max(a for a, _ in q) < 0 or min(a for a, _ in q) > S * k or max(b for _, b in q) < 0 or min(b for _, b in q) > S * k: continue
                for i in range(len(q) - 1): d.line([q[i], q[i + 1]], fill=255, width=max(1, int(round(w[i] * k if hasattr(w, '__len__') else w * k))))
    return np.asarray(im.resize((S, S), Image.LANCZOS), np.float32) / 255
def walk(p, a, n, st, turn=.12, kink=.10):
    P = [np.array(p, float)]; a0 = a
    for _ in range(n): a += rng.normal(0, turn) + (a0 - a) * .08 + (rng.normal(0, .8) if rng.random() < kink else 0); P.append(P[-1] + st * np.array((np.cos(a), np.sin(a)))); 
    return P
big, sec, hair = [], [], []
for i in range(6): a = rng.uniform(0, 6.28); P = walk(rng.random(2), a, 62, .018, .10, .06); big.append((P, np.interp(np.linspace(0, 1, 62), (0, .2, .8, 1), (1., 3.4, 3., .8)) * rng.uniform(.7, 1.2))); [sec.append((walk(P[j], a + rng.choice((-1, 1)) * rng.uniform(.5, 1.2), rng.integers(8, 22), .014, .16, .1), 1.2)) for j in rng.integers(4, 58, 5)]
for i in range(26): sec.append((walk(rng.random(2), rng.uniform(0, 6.28), rng.integers(10, 34), .013, .14, .12), rng.uniform(.7, 1.5)))
for i in range(90): hair.append((walk(rng.random(2), rng.uniform(0, 6.28), rng.integers(5, 18), .010, .2, .15), .6))
def blur(a, r): return np.asarray(Image.fromarray(np.tile((np.clip(a, 0, 1) * 255).astype(np.uint8), (3, 3))[S - 64:2 * S + 64, S - 64:2 * S + 64]).filter(ImageFilter.GaussianBlur(r)), np.float32)[64:-64, 64:-64] / 255
C1, C2, C3 = lines(big), lines(sec), lines(hair); n1, n2, n3, n4 = noise(3.2, lo=1), noise(2.4, lo=3), noise(1.3, lo=20), noise(2.6, 4.2, 1., lo=4)
deep, mid, milk = np.array((.050, .078, .094)), np.array((.120, .162, .184)), np.array((.31, .355, .375)); m = ss(.35, .95, .60 * n1 + .40 * n2)[..., None]; c = deep * (1 - ss(.08, .5, n1)[..., None]) + mid * ss(.08, .5, n1)[..., None]; c = c * (1 - m * .75) + milk * m * .75; c = c * (.90 + .20 * n3[..., None])
halo = np.clip(blur(C1, 9) * 3.2 * (.5 + n2), 0, 1)[..., None]; c = c * (1 - halo * .55) + milk * 1.15 * halo * .55; ck = np.clip(C1 * 1.0 + C2 * .75 * (.45 + .8 * n2) + C3 * .38 * n1, 0, 1)[..., None]; c = c * (1 - ck * .85) + np.array((.60, .645, .67)) * ck * .85
bub = np.zeros((S, S), np.float32); q = (rng.random((1400, 2)) * S).astype(int); q = q[n2[q[:, 1], q[:, 0]] > .55]; bub[q[:, 1], q[:, 0]] = 1; bub = np.clip(blur(bub, 1.3) * 7, 0, 1)[..., None] * .5; c = c * (1 - bub) + milk * 1.25 * bub
dust = ss(.58, .88, .60 * n4 + .34 * n2 + .06 * n3) * (.72 + .28 * n3); dust = np.clip(dust + .55 * blur(C1, 3) * ss(.4, .8, n2), 0, 1); c = c * (1 - dust[..., None] * .88) + np.array((.60, .64, .68)) * dust[..., None] * .88
dust = blur(dust, .8); h = np.clip(.30 + .10 * n1 + .42 * dust + .05 * n3 - .22 * np.clip(C1 + .6 * C2, 0, 1), 0, 1); hs = h[::2, ::2]; k = 5.5; dx = (np.roll(hs, -1, 1) - np.roll(hs, 1, 1)) * k; dy = (np.roll(hs, -1, 0) - np.roll(hs, 1, 0)) * k; l = np.sqrt(dx * dx + dy * dy + 1); N = np.dstack([-dx / l * .5 + .5, dy / l * .5 + .5, hs])
sr = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.clip(v, 1e-6, 1) ** (1 / 2.4) - .055); im = Image.fromarray((np.clip(sr(c), 0, 1) * 255 + .5).astype(np.uint8)); im.save(OUT + 'g2env_f_ice_a.webp', quality=74, method=6); Image.fromarray((np.clip(N, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT + 'g2env_f_ice_n.jpg', quality=82, subsampling=0)
info = {'g2env_f_ice': {'size': 13.0, 'avg': [round(float(x), 4) for x in c.mean((0, 1))], 'rough': .20, 'nk': .8}}; import os; J = json.load(open(OUT + 'g2env_f.json')) if os.path.exists(OUT + 'g2env_f.json') else {}; J.update(info); json.dump(J, open(OUT + 'g2env_f.json', 'w')); print(info, os.path.getsize(OUT + 'g2env_f_ice_a.webp') // 1024, os.path.getsize(OUT + 'g2env_f_ice_n.jpg') // 1024, 'KB')
if len(sys.argv) > 1: b = Image.new('RGB', (S + 512, S)); b.paste(im, (0, 0)); b.paste(im.resize((512, 512)), (S, 0)); b.paste(Image.fromarray((np.clip(N, 0, 1) * 255).astype(np.uint8)), (S, 512)); b.save(sys.argv[1], quality=88)
