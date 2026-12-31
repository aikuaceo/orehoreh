# 아이폰 앱 표시(아이콘) 1024칸. 안드로이드 앱 표시와 같은 그림이다.
#   뒤(새벽 하늘, 산줄기, 전선)는 android/art/compose.py 와 같은 식으로 크게 다시 그리고, 앞(철모)은 android/res/drawable-nodpi/ic_front.webp 를 키워 얹는다.
#   아이폰은 표시의 모서리를 스스로 둥글게 깎으므로 네모 그대로, 투명한 곳 없이(RGB) 낸다. 작은 크기들은 Xcode 가 이 한 장으로 만든다.
#   python3 -I ios/art/make_icon.py android/res/drawable-nodpi ios/App/Assets.xcassets/AppIcon.appiconset/icon-1024.png [가운데에서 쓸 칸 수=330]
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
res, out = sys.argv[1:3]; CROP = float(sys.argv[3]) if len(sys.argv) > 3 else 330.0
OUT = 1024; S = OUT / CROP; FULL = int(round(432 * S)); SS = 2; N = FULL * SS; K = N / 432.0     # 432칸 그림 전체를 FULL 칸으로, 그리기는 두 배로 한 뒤 줄인다
y = np.linspace(0, 1, N)[:, None]; stops = [(0, (13, 19, 34)), (.30, (38, 42, 66)), (.46, (112, 72, 78)), (.565, (214, 124, 62)), (.62, (250, 186, 104)), (1, (250, 186, 104))]
sky = np.stack([np.interp(y[:, 0], [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], -1)[:, None, :].repeat(N, 1).astype('float32')
xx = np.linspace(0, 1, N, dtype='float32')[None, :]; glow = np.exp(-(((xx - .66) / .26) ** 2 + ((y.astype('float32') - .60) / .13) ** 2))[..., None]; sky = np.clip(sky + glow * np.array([64, 44, 14], dtype='float32'), 0, 255)
im = Image.fromarray(np.clip(sky, 0, 255).astype('uint8')); del sky, glow; d = ImageDraw.Draw(im)
def ridge(base, amp, seed, color):
    r = np.random.default_rng(seed); x = np.arange(N) / N; h = np.zeros(N)
    for k, a in ((2, 1), (5, .5), (11, .24), (23, .11), (47, .05)): h += a * np.sin(2 * math.pi * (k * x + r.random()))
    pts = [(i, (base - amp * (h[i] + .6)) * N) for i in range(0, N, 2)]; d.polygon(pts + [(N, N), (0, N)], fill=color); return pts
ridge(.625, .026, 3, (116, 74, 70)); ridge(.672, .024, 12, (62, 45, 54)); line = ridge(.735, .021, 5, (22, 24, 30)); ridge(.83, .02, 9, (13, 15, 19))
def stroke(q, pts, w, fill):      # 굵은 줄: 점마다 동그라미를 찍는다(선을 이으면 이음매 자국이 남는다)
    r = w / 2
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for t in (0, .5): x = x0 + (x1 - x0) * t; yy = y0 + (y1 - y0) * t; q.ellipse((x - r, yy - r, x + r, yy + r), fill=fill)
g = Image.new('RGBA', (N, N)); q = ImageDraw.Draw(g); stroke(q, line, 5.2 * K, (255, 96, 40, 255)); b = g.filter(ImageFilter.GaussianBlur(7 * K)); im.paste(b, (0, 0), b); im.paste(g, (0, 0), g); q = ImageDraw.Draw(im); stroke(q, line, 1.7 * K, (255, 205, 150))
back = im.resize((FULL, FULL), Image.LANCZOS).convert('RGBA')
f = Image.open(res + '/ic_front.webp').convert('RGBA'); a = np.asarray(f).astype('float32') / 255; a[..., :3] *= a[..., 3:4]      # 가장자리가 번지지 않게 투명도를 곱한 채로 키운다
big = Image.fromarray((a * 255 + .5).astype('uint8'), 'RGBA').resize((FULL, FULL), Image.BICUBIC).filter(ImageFilter.GaussianBlur(.9)); p = np.asarray(big).astype('float32') / 255
al = np.clip(p[..., 3:4], 0, 1); bk = np.asarray(back).astype('float32')[..., :3] / 255; mix = np.clip(p[..., :3] + bk * (1 - al), 0, 1); soft = Image.fromarray((mix * 255 + .5).astype('uint8'), 'RGB')
sharp = soft.filter(ImageFilter.UnsharpMask(radius=2.4, percent=70, threshold=1))                                                   # 키우며 흐려진 그물 줄을 조금 또렷하게: 철모 안쪽에만
inner = Image.fromarray((np.clip((al[..., 0] - .97) / .03, 0, 1) * 255).astype('uint8'), 'L').filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(3))
full = Image.composite(sharp, soft, inner)
o = (FULL - OUT) // 2; icon = full.crop((o, o, o + OUT, o + OUT)); icon.save(out, optimize=True, compress_level=9); print('ok', out, icon.size, icon.mode, 'crop', CROP, 'full', FULL)
