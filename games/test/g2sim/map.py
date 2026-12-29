# 장소 지도 그리기: python -I map.py <자료.json> <그림.png>
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
d = json.load(open(sys.argv[1])); W, H = d['W'], d['H']; k, x0, z0 = d['k'], d['x0'], d['z0']
h = np.array(d['h'], dtype=float).reshape(d['ny'], d['nx']); lo, hi = np.nanmin(h), np.nanmax(h); q = (h - lo) / max(1e-6, hi - lo)
gy, gx = np.gradient(h, d['cell']); sh = np.clip((-gx * .6 - gy * .6), -1, 1)
b = 112 + 95 * q + 62 * sh; rgb = np.stack([b, b, b * .86], -1)
if d.get('water') is not None:
    w = h < d['water'] - .05; rgb[w] = np.stack([70 + 30 * q, 105 + 30 * q, 140 + 20 * q], -1)[w]
im = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')).resize((W, H), Image.BICUBIC); g = ImageDraw.Draw(im, 'RGBA')
X = lambda x: (x - x0) * k; Y = lambda z: (z - z0) * k
try: F = lambda s: ImageFont.load_default(s)
except Exception: F = lambda s: ImageFont.load_default()
def text(x, y, t, col, s=13, w=2): g.text((x, y), t, fill=col, font=F(s), stroke_width=w, stroke_fill=(255, 255, 255, 235))
e = d['eye']
for r in range(50, 450, 50): g.ellipse([X(e[0]) - r * k, Y(e[2]) - r * k, X(e[0]) + r * k, Y(e[2]) + r * k], outline=(0, 0, 0, 60)); text(X(e[0]) + 3, Y(e[2]) - r * k - 14, f'{r}m', (60, 60, 60), 11, 1)
import math
for a in d['yr']: g.line([X(e[0]), Y(e[2]), X(e[0] - math.sin(a) * 420), Y(e[2] - math.cos(a) * 420)], fill=(220, 30, 30, 200), width=1)
C = ['#c0392b', '#1f5fbf', '#1c8a4d', '#8e44ad', '#c77d0a', '#0f8f9b', '#b3387a', '#555555']
for x, z, s, c, n in d['dots']:
    x, y = X(x), Y(z); g.rectangle([x - s, y - s, x + s, y + s], fill=c)
for i, (n, p) in enumerate(d['paths']):
    c = C[i % 8]; pts = [(X(a[0]), Y(a[1])) for a in p]; g.line(pts, fill=c, width=3, joint='curve'); a = pts[0]; g.ellipse([a[0] - 6, a[1] - 6, a[0] + 6, a[1] + 6], fill=c)
    b, t = pts[-1], pts[-2]; an = math.atan2(b[1] - t[1], b[0] - t[0]); R = lambda u, v: (b[0] + u * math.cos(an) - v * math.sin(an), b[1] + u * math.sin(an) + v * math.cos(an)); g.polygon([R(9, 0), R(-7, 6), R(-7, -6)], fill=c)
for x, z, s, c, n in d['dots']:
    if n: text(X(x) + s + 2, Y(z) - 7, n, c, 11)
for i, (n, p) in enumerate(d['paths']): m = p[len(p) // 2]; text(X(m[0]) + 6, Y(m[1]) - 16, n, C[i % 8], 14, 3)
im.save(sys.argv[2])
