# 아이콘의 앞과 뒤를 그린다: 새벽 하늘 + 산줄기 + 전선(빛나는 한 줄) 앞에 철모
#   /opt/art/bin/python -I android/art/compose.py <철모 그림.png> <res/drawable-nodpi> <보기 그림.png>
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
helmet, res, sample = sys.argv[1:4]; K = 3; N = 432 * K; rng = np.random.default_rng(7)
y = np.linspace(0, 1, N)[:, None]; stops = [(0, (13, 19, 34)), (.30, (38, 42, 66)), (.46, (112, 72, 78)), (.565, (214, 124, 62)), (.62, (250, 186, 104)), (1, (250, 186, 104))]
sky = np.stack([np.interp(y[:, 0], [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], -1)[:, None, :].repeat(N, 1)
xx = np.linspace(0, 1, N)[None, :]; glow = np.exp(-(((xx - .66) / .26) ** 2 + ((y - .60) / .13) ** 2))[..., None]; sky = np.clip(sky + glow * np.array([64, 44, 14]), 0, 255)
im = Image.fromarray(sky.astype('uint8')); d = ImageDraw.Draw(im)
def ridge(base, amp, seed, color):
    r = np.random.default_rng(seed); x = np.arange(N) / N; h = np.zeros(N)
    for k, a in ((2, 1), (5, .5), (11, .24), (23, .11), (47, .05)): h += a * np.sin(2 * math.pi * (k * x + r.random()))
    pts = [(i, (base - amp * (h[i] + .6)) * N) for i in range(0, N, 2)]; d.polygon(pts + [(N, N), (0, N)], fill=color); return pts
ridge(.625, .026, 3, (116, 74, 70)); ridge(.672, .024, 12, (62, 45, 54)); line = ridge(.735, .021, 5, (22, 24, 30)); ridge(.83, .02, 9, (13, 15, 19))
g = Image.new('RGBA', (N, N)); q = ImageDraw.Draw(g); q.line(line, fill=(255, 96, 40, 255), width=int(5.2 * K), joint='curve'); b = g.filter(ImageFilter.GaussianBlur(7 * K)); im.paste(b, (0, 0), b); im.paste(g, (0, 0), g); q = ImageDraw.Draw(im); q.line(line, fill=(255, 205, 150), width=int(1.7 * K), joint='curve')
back = im.resize((432, 432), Image.LANCZOS); back.save(res + '/ic_back.webp', quality=94)
h = Image.open(helmet).convert('RGBA'); bb = h.getbbox(); h = h.crop(bb); w = 236 * K; h = h.resize((w, round(h.height * w / h.width)), Image.LANCZOS); a = np.asarray(h).astype('float32'); a[..., :3] = np.clip((a[..., :3] / 255) ** .80 * 255 * 1.06, 0, 255); h = Image.fromarray(a.astype('uint8'), 'RGBA')
f = Image.new('RGBA', (N, N)); at = ((N - w) // 2, int(.455 * N - h.height / 2)); sh = Image.new('RGBA', (N, N)); m = Image.new('L', (N, N)); m.paste(h.getchannel('A'), (at[0], at[1] + 7 * K)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(9 * K)).point(lambda v: int(v * .62))); f = Image.alpha_composite(f, sh); f.alpha_composite(h, at)
front = f.resize((432, 432), Image.LANCZOS); front.save(res + '/ic_front.webp', quality=95, method=6)
# 전화기에서 보일 모습: 가운데 288칸을 삼성의 둥근 네모로 자른다
full = Image.alpha_composite(back.convert('RGBA'), front).crop((72, 72, 360, 360)); S = 288; Y, X = np.mgrid[0:S, 0:S]; e = (np.abs((X - 143.5) / 144) ** 4.2 + np.abs((Y - 143.5) / 144) ** 4.2) < 1; full.putalpha(Image.fromarray((e * 255).astype('uint8')))
sheet = Image.new('RGB', (900, 330), (236, 238, 242)); x = 20
for s in (288, 144, 96, 64, 48): t = full.resize((s, s), Image.LANCZOS); sheet.paste(t, (x, 165 - s // 2), t); x += s + 36
sheet.save(sample); print('ok')
