"""바람에 다져진 눈(g2env_f_snow): 되풀이되는 점무늬 없이 잔물결·눈결만 있는 이음매 없는 한 장(7m).
/opt/art/bin/python -I snow.py [미리보기.jpg]"""
import sys, os, json, numpy as np
from PIL import Image, ImageFilter
G = '/work/games/'; OUT = G + 'g2/assets/env/ground/'; S = 1024; rng = np.random.default_rng(51)
def noise(beta, ax=1., ay=1., lo=1., hi=1e9, s=S):
    f = np.fft.fft2(rng.normal(0, 1, (s, s))); y, x = np.meshgrid(np.fft.fftfreq(s) * s * ay, np.fft.fftfreq(s) * s * ax, indexing='ij'); r = np.hypot(x, y); r[0, 0] = 1; a = np.real(np.fft.ifft2(f * np.where((r < lo) | (r > hi), 0, r ** (-beta / 2)))); a -= a.mean(); return (a / a.std()).astype(np.float32)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def warp(a, dx, dy): y, x = np.mgrid[0:S, 0:S]; return a[(y + dy).astype(int) % S, (x + dx).astype(int) % S]
big = noise(3.4, lo=1, hi=9); mid = noise(2.6, lo=5, hi=60); wob = noise(3.4, lo=1, hi=6) * 11; wob2 = noise(3.4, lo=1, hi=6) * 11; bl = lambda a, q: np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * q) ** 2 * (np.fft.fftfreq(S)[:, None] ** 2 + np.fft.fftfreq(S)[None] ** 2)))).astype(np.float32)
rip = noise(1.8, 2.3, .42, lo=9, hi=30); rip = warp(rip, wob, wob2); r1 = bl((.5 + .5 * np.tanh(rip * .8)).astype(np.float32), 2.2) * ss(-.6, 1.2, big + .4 * mid)            # 바람결: 가로로 누운 잔물결
sas = bl(warp(noise(2.8, 1.7, .40, lo=3, hi=18), wob, wob2), 2.); s1 = ss(.35, 1.6, sas)                                                       # 눈등
crust = ss(.6, 1.3, noise(2.2, lo=8, hi=120) + .4 * big); grain = noise(.2, lo=120); g2 = noise(1.1, lo=50)
h = .50 + .12 * big + .034 * mid + .060 * (r1 - .5) + .085 * s1 - .022 * bl(crust.astype(np.float32), 1.5) + .0035 * g2 + .003 * grain; h = (h - h.min()) / (h.max() - h.min())
l = 1 + .045 * big + .030 * mid + .08 * (s1 - .3) + .03 * (r1 - .5) - .055 * crust * (1 - s1) + .022 * g2 + .026 * grain; blue = np.clip(.5 - .35 * big + .4 * crust - .5 * s1, 0, 1)[..., None]
c = np.array((.412, .4246, .45)) * l[..., None]; c = c * (1 - blue * .10) + c * np.array((.93, .985, 1.05)) * blue * .10; sp = (rng.random((S, S)) > .9985).astype(np.float32); sp = np.asarray(Image.fromarray((sp * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)), np.float32) / 255; c = c * (1 + sp[..., None] * .5)
n = 512; hs = np.asarray(Image.fromarray((h * 65535).astype(np.int32)).resize((n, n), Image.BOX), np.float32) / 65535 if False else h.reshape(n, 2, n, 2).mean((1, 3)); k = 8.5; dx = (np.roll(hs, -1, 1) - np.roll(hs, 1, 1)) * k; dy = (np.roll(hs, -1, 0) - np.roll(hs, 1, 0)) * k; ln = np.sqrt(dx * dx + dy * dy + 1); N = np.dstack([-dx / ln * .5 + .5, dy / ln * .5 + .5, hs])
sr = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.clip(v, 1e-6, 1) ** (1 / 2.4) - .055); im = Image.fromarray((np.clip(sr(c), 0, 1) * 255 + .5).astype(np.uint8)); im.save(OUT + 'g2env_f_snow_a.webp', quality=72, method=6); Image.fromarray((np.clip(N, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT + 'g2env_f_snow_n.jpg', quality=84, subsampling=0)
f = OUT + 'g2env_f.json'; J = json.load(open(f)) if os.path.exists(f) else {}; J['g2env_f_snow'] = {'size': 7.0, 'avg': [round(float(x), 4) for x in c.mean((0, 1))], 'rough': .74, 'nk': 1.0}; json.dump(J, open(f, 'w')); print(J, os.path.getsize(OUT + 'g2env_f_snow_a.webp') // 1024, os.path.getsize(OUT + 'g2env_f_snow_n.jpg') // 1024, 'KB')
if len(sys.argv) > 1:
    # 비스듬한 해로 비춘 모양도 함께 본다
    L = np.array((.55, .35, .45)); L = L / np.linalg.norm(L); nn = N * 2 - 1; nz = np.sqrt(np.maximum(.05, 1 - nn[..., 0] ** 2 - nn[..., 1] ** 2)); d = np.clip(nn[..., 0] * L[0] + nn[..., 1] * L[1] + nz * L[2], 0, 1)[..., None]; cc = c.reshape(n, 2, n, 2, 3).mean((1, 3)) * (.5 + d * 1.6); lit = Image.fromarray((np.clip(sr(cc), 0, 1) * 255).astype(np.uint8)); b = Image.new('RGB', (1536, 1024)); [b.paste(lit, (x, y)) for x in (0, 512) for y in (0, 512)]; b.paste(im.resize((512, 512)), (1024, 0)); b.paste(Image.fromarray((np.clip(N, 0, 1) * 255).astype(np.uint8)), (1024, 512)); b.save(sys.argv[1], quality=90)
