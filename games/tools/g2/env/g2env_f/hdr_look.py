"""HDR 하늘 고르기: 이름들을 작은 띠 그림으로 늘어놓는다. python -I hdr_look.py out.jpg 이름 이름 …"""
import sys, importlib.util, numpy as np
from PIL import Image, ImageDraw
sp = importlib.util.spec_from_file_location('sky', '/work/games/tools/g2/env/sky.py'); sky = importlib.util.module_from_spec(sp); sp.loader.exec_module(sky)
out, names = sys.argv[1], sys.argv[2:]; W = 1100; ims = []
for n in names:
    h = sky.read_hdr(f'{sky.S}{n}_puresky_1k.hdr'); u = h[:h.shape[0] // 2]; u = u[int(u.shape[0] * .25):]; l = (u * (.2126, .7152, .0722)).sum(-1); u = u / np.percentile(l, 55) * .22; x = u.max(-1, keepdims=True); c = np.where(x > .6, .6 + .4 * (1 - np.exp(-(x - .6) / .4)), x); u = u * c / np.maximum(x, 1e-6)
    im = Image.fromarray((sky.srgb(u) * 255).astype(np.uint8)).resize((W, 200), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), n, fill=(255, 255, 0)); ims.append(im)
o = Image.new('RGB', (W, 206 * len(ims))); [o.paste(i, (0, 206 * j)) for j, i in enumerate(ims)]; o.save(out, quality=88)
