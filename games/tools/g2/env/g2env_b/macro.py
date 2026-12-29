# 먼 비탈의 결 한 장: R=풀 덮임, G=밝기 결(.5=평균), B=높낮이. 항공 사진 땅(Poly Haven aerial_grass_rock, CC0, 15m)에서 뽑는다. python macro.py <그림 폴더> <출력.webp> <미리보기.jpg>
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter
P, OUT, PV = sys.argv[1:4]; op = lambda n: np.asarray(Image.open(f'{P}/{n}.jpg').convert('RGB'), np.float32) / 255
a = op('aerial_grass_rock_d'); d = op('aerial_grass_rock_disp')[..., 0]; g = lambda v, s: gaussian_filter(v, s, mode='wrap'); lin = a ** 2.2
sat = (a[..., 1] - a[..., 2]) / np.maximum(a.max(2), .05); sat = g(sat, 1.2); lo, hi = np.percentile(sat, [22, 72]); mask = np.clip((sat - lo) / (hi - lo), 0, 1)
L = np.log2(np.maximum(lin @ np.array([.3, .6, .1], np.float32), .004)); hp = L - g(L, 22); hp2 = g(L, 22) - g(L, 90); lum = hp * .85 + hp2 * .35; lum = np.clip(.5 + lum / 4.2, 0, 1); lum += .5 - lum.mean()
h = d - g(d, 60); h = h / np.percentile(np.abs(h), 99) * .5; f = hp - g(hp, 5); h = np.clip(.5 + h * .62 + np.clip(f, -1, 1) * .10 + (mask - .5) * .16, 0, 1)
o = (np.stack([mask, np.clip(lum, 0, 1), h], 2) * 255 + .5).astype(np.uint8); Image.fromarray(o).save(OUT, quality=80, method=6)
e = 2; gx = (np.roll(h, -e, 1) - np.roll(h, e, 1)); gz = (np.roll(h, -e, 0) - np.roll(h, e, 0)); sh = np.clip(.62 - gx * 3.2 - gz * 1.6, 0, 1.6); lu = 2 ** ((lum - .5) * 4.2)
soil = np.array([.17, .125, .085]); grass = np.array([.062, .082, .030]); m = np.clip((mask - .35) / .3, 0, 1)[..., None]; c = (soil * (1 - m) + grass * m) * (lu * sh)[..., None] * 2.4
Image.fromarray(np.concatenate([(np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8), o], 1)).resize((1600, 800), Image.LANCZOS).save(PV, quality=88); print([round(float(v), 3) for v in (mask.mean(), lum.mean(), lum.std(), h.mean(), h.std())])
