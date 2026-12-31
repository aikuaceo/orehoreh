# 게임 하나만 담은 앱(build.mjs --only)의 아이콘 셋을 그린다: 1안 도트로 그린 모래주머니와 철모, 2안 조준경 속의 산, 3안 어둠에서 튀어나오는 백호.
#   /opt/art/bin/python -I android/art/only.py <games 폴더> <보기 그림.png>
#   쓰는 그림은 모두 이 게임들 안에 있는 것이다: g1/css/tex/icons_big.png(철모), g1/css/title/sky.png(저녁 하늘의 빛깔), g3/assets/ui/muin/tiger.webp(백호). 2안 것은 여기서 다 그린다.
#   한 장은 432칸이고 전화기에는 가운데 288칸만 보인다(둥글게 잘린다). 뒤(ic_back)와 앞(ic_front)은 따로 움직이므로 앞 그림도 보이는 자리 밖까지 그려 둔다.
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
G, sample = sys.argv[1:3]; K = 3; N = 432 * K; Y, X = np.mgrid[0:N, 0:N]; R = np.hypot(X - N / 2 + .5, Y - N / 2 + .5) / K; made = {}
def save(g, back, front):
    d = f'{G}/android/only/{g}/drawable-nodpi'; os.makedirs(d, exist_ok=True); b, f = [i if i.width == 432 else i.resize((432, 432), Image.LANCZOS) for i in (back.convert('RGB'), front)]
    b.save(d + '/ic_back.webp', quality=94, method=6); f.save(d + '/ic_front.webp', quality=95, method=6); made[g] = Image.alpha_composite(b.convert('RGBA'), f).crop((72, 72, 360, 360))
rgba = lambda c, a: Image.fromarray(np.dstack([np.broadcast_to(np.asarray(c, 'float32'), (N, N, 3)), np.broadcast_to(a, (N, N)) * 255]).clip(0, 255).astype('uint8'), 'RGBA')
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def waves(seed, base, amp):                                                                        # 산줄기 한 줄: 칸마다의 높이
    r = np.random.default_rng(seed); x = np.arange(N) / N; return (base - amp * sum(a * np.sin(2 * math.pi * (k * x + r.random())) for k, a in ((2, 1), (5, .5), (11, .24), (23, .11), (47, .05)))) * N

# ── 1안: 점 하나가 6칸. 48칸짜리 작은 아이콘에서 점 하나가 꼭 한 칸이 된다
C = 72; sky = np.asarray(Image.open(G + '/g1/css/title/sky.png').convert('RGB')); tone = []
for p in sky[:200, 630].tolist() + [[253, 231, 164]]:                                              # 제목 화면 하늘의 빛깔을 위에서부터 차례로
    if p not in tone and sum(p) > (sum(tone[-1]) if tone else 0): tone.append(p)
tone = np.array(tone, 'uint8'); y, x = np.mgrid[0:C, 0:C]; sun = np.hypot(x - 35.5, (y - 33) * 1.05); bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[y % 4, x % 4] / 16 - .47
v = np.clip(8.9 - np.clip(sun - 15, 0, 99) * .24 - np.clip(26 - y, 0, 26) * .05, 0, 8.9) + bayer * .9; a = tone[np.clip(np.round(v), 0, len(tone) - 1).astype(int)].copy(); a[sun < 15.5] = tone[-1]
back = Image.fromarray(a)
o = np.asarray(Image.open(G + '/g1/css/tex/icons_big.png').convert('RGBA')).copy(); o[21:, :13] = 0; o[21:, 27:] = 0; f = Image.new('RGBA', (C, C)); f.alpha_composite(Image.fromarray(o).crop((8, 3, 32, 23)), (24, 17))   # 철모와 그 아래 얼굴만
INK = {'#': (12, 13, 8), 'L': (243, 225, 165), 'o': (200, 184, 132), 's': (153, 137, 95), 'd': (109, 95, 63)}; BAG = """
...###########...
.##LLLLLLLoooo##.
#LLoooooooooooos#
#Loooooooooossos#
#oosooooooooooss#
#soosssoooooossd#
.##ssssssssddd##.
...###########...""".strip('\n').split('\n')                                                          # 모래주머니 하나: 위 왼쪽에서 빛을 받고 아래가 어둡다
def bag(l, t, s):
    for j, row in enumerate(BAG):
        for i, k in enumerate(row):
            if k != '.' and 0 <= l + i < C and 0 <= t + j < C: f.putpixel((l + i, t + j), tuple(int(e * s) for e in INK[k]) + (255,))
ImageDraw.Draw(f).rectangle((0, 41, C, C), fill=INK['#']); r = np.random.default_rng(3)
for j in range(6):
    for i in range(-1, 6): bag(i * 15 - (j % 2) * 7 - 3 + int(r.integers(-1, 2)), 37 + j * 6 + int(r.integers(0, 2)) * (j > 0), (1, .94, .84, .72, .6, .48)[j])
save('g1', back.resize((432, 432), Image.NEAREST), f.resize((432, 432), Image.NEAREST))

# ── 2안: 조준경. 산은 뒤 그림, 통과 십자선은 앞 그림이라 화면을 넘길 때 산이 조금 움직인다
t = Y / N; stops = [(0, (74, 100, 104)), (.36, (128, 154, 152)), (.56, (206, 214, 196)), (1, (206, 214, 196))]; a = np.dstack([np.interp(t, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)])
for seed, base, amp, c, fog in ((4, .545, .030, (142, 166, 163), .55), (21, .600, .032, (94, 122, 122), .45), (8, .665, .030, (52, 78, 80), .34), (15, .722, .024, (22, 38, 41), 0)):
    top = waves(seed, base, amp)[None, :]; m = step(-1.2, 1.2, Y - top)[..., None]; mist = (fog * step(0, .10 * N, Y - top))[..., None]; a = a * (1 - m) + (np.array(c) * (1 - mist) + np.array((198, 208, 194)) * mist) * m
back = Image.fromarray(a.clip(0, 255).astype('uint8')); th = np.arctan2(Y - N / 2, X - N / 2); shine = .5 + .5 * np.cos(th + 2.25)
f = rgba((9, 13, 14), np.clip(.62 * step(84, 123, R) ** 1.6 + step(121.5, 123, R), 0, 1)); f.alpha_composite(rgba(np.array((44, 54, 55))[None, None] + np.array((120, 134, 130))[None, None] * (shine ** 3)[..., None], step(123, 124.5, R) * (1 - step(130, 131.5, R))))
L = Image.new('L', (N, N)); q = ImageDraw.Draw(L); m = N / 2
for ux, uy in ((-1, 0), (1, 0), (0, 1), (0, -1)):
    post = lambda r0, r1, w0, w1: q.polygon([(m + ux * r * K + uy * w * K, m + uy * r * K + ux * w * K) for r, w in ((r0, w0), (r1, w1), (r1, -w1), (r0, -w0))], fill=255)
    post(15, 125, 1.7, 1.7)
    if uy >= 0: post(52, 60, 1.7, 5); post(60, 125, 5, 5)
f.alpha_composite(rgba((10, 15, 16), np.asarray(L) / 255)); f.alpha_composite(rgba((255, 128, 48), .75 * np.exp(-(R / 13) ** 2))); f.alpha_composite(rgba((255, 142, 58), 1 - step(8, 9.2, R))); save('g2', back, f)

# ── 3안: 백호의 머리와 앞발. 등과 배는 어둠에 묻는다
def dusk(bg, glow):
    n = np.zeros((N, N), 'float32'); r = np.random.default_rng(5)
    for k in (5, 11, 23, 60): n += np.asarray(Image.fromarray(r.random((k * 3, k)).astype('float32')).resize((N, N), Image.BICUBIC)) / k ** .55
    n = (n - n.min()) / (n.max() - n.min()); d = np.hypot((X - .52 * N) / 1.12, Y - .50 * N) / K; g = np.exp(-(d / 118) ** 2)[..., None] * (.62 + .76 * n[..., None]); return Image.fromarray((np.array(bg) + np.array(glow) * g).clip(0, 255).astype('uint8'))
t = Image.open(G + '/g3/assets/ui/muin/tiger.webp').convert('RGBA'); s = .605 * K; t = t.resize((round(t.width * s), round(t.height * s)), Image.LANCZOS); cx, cy = 800 * s, 318 * s; f = Image.new('RGBA', (N, N)); f.paste(t, (round(N * .505 - cx), round(N * .485 - cy)))
u = np.asarray(f).astype('float32'); d = np.hypot((X - .53 * N) * (1 + .12 * (X < .53 * N)), Y - .475 * N) / K; u[..., :3] = ((u[..., :3] / 255) ** 1.12 * 268 * (1 - .86 * step(84, 158, d))[..., None]).clip(0, 255); u[..., 3] *= 1 - step(128, 196, d); f = Image.fromarray(u.astype('uint8'), 'RGBA')
save('g3', dusk((14, 10, 20), (150, 22, 26)), f)

# 전화기에서 보일 모습: 삼성의 둥근 네모와 구글의 동그라미로 잘라, 앞서 만든 앱의 아이콘과 나란히 놓는다
old = Image.alpha_composite(*[Image.open(f'{G}/android/res/drawable-nodpi/{n}.webp').convert('RGBA') for n in ('ic_back', 'ic_front')]).crop((72, 72, 360, 360)); y, x = np.mgrid[0:288, 0:288]; box = (np.abs((x - 143.5) / 144) ** 4.2 + np.abs((y - 143.5) / 144) ** 4.2) < 1; ring = np.hypot(x - 143.5, y - 143.5) < 144
sheet = Image.new('RGB', (900, 640), (236, 238, 242)); sheet.paste((22, 25, 31), (0, 320, 900, 640))
for j, i in enumerate((made['g1'], made['g2'], made['g3'], old)):
    for r in range(2):
        for w, m, l, t in ((192, box, 0, 30), (48, box, 0, 240), (48, ring, 72, 240)): k = i.copy(); k.putalpha(Image.fromarray((m * 255).astype('uint8'))); k = k.resize((w, w), Image.LANCZOS); sheet.paste(k, (20 + j * 220 + l, t + r * 320), k)
sheet.save(sample); print('ok')
