"""Closed eyes and two speaking mouths for the hero's story picture (g3/assets/ui/muin/calm.webp stays as it is).
   nice -n 10 python -I muin_lips.py   ->  art/toonchars/lips/muin_l.webp (closed eyes | mouth a | mouth b), muin_l.json (places), muin.jpg (sheet to look at)
The jaw is lowered by moving the painted pixels under the lip line down, the gap is painted dark; the lids are painted over the open eyes."""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
G = '/work/games/'; O = G + 'art/toonchars/lips/'; S = 6
src = Image.open(G + 'g3/assets/ui/muin/calm.webp').convert('RGBA'); W, H = src.size; A = np.asarray(src).astype(np.float32) / 255
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
def curve(P, n=60):
    P = np.array(P, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, t[-1], n); m = np.gradient(P, t, axis=0); i = np.clip(np.searchsorted(t, u) - 1, 0, len(t) - 2); h = (t[i + 1] - t[i])[:, None]; s = ((u - t[i])[:, None]) / h
    return (2 * s ** 3 - 3 * s ** 2 + 1) * P[i] + (s ** 3 - 2 * s ** 2 + s) * h * m[i] + (-2 * s ** 3 + 3 * s ** 2) * P[i + 1] + (s ** 3 - s ** 2) * h * m[i + 1]
def mask(box, poly, blur=0.):
    x0, y0, x1, y1 = box; im = Image.new('L', ((x1 - x0) * S, (y1 - y0) * S)); ImageDraw.Draw(im).polygon([((x - x0) * S, (y - y0) * S) for x, y in poly], fill=255); im = im.filter(ImageFilter.GaussianBlur(blur * S)) if blur else im; return np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX)).astype(np.float32)[..., None] / 255
def stroke(box, P, w):
    c = curve(P); d = np.gradient(c, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]; w = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(w)), w)[:, None] / 2; return mask(box, np.r_[c + n * w, (c - n * w)[::-1]].tolist())
over = lambda a, c, m: a * (1 - m) + c * m
Z = lambda pts: [(260 + x / 4, 370 + y / 4) for x, y in pts]
# ---- eyes
E = (282, 396, 556, 446); x0, y0, x1, y1 = E; eye = A[y0:y1, x0:x1, :3].copy(); yy = np.linspace(y0, y1, y1 - y0)[:, None, None]
for lid, crease, lash in (([(112, 190), (165, 160), (255, 150), (340, 163), (425, 203), (446, 236), (404, 257), (334, 271), (245, 266), (190, 242), (148, 212)], [(104, 180), (180, 152), (262, 146), (350, 166), (446, 214)], [(140, 206), (192, 244), (252, 268), (336, 272), (440, 246)]),
                         ([(826, 234), (848, 200), (920, 165), (1010, 152), (1092, 168), (1150, 198), (1118, 222), (1070, 253), (980, 271), (900, 263), (850, 246)], [(818, 214), (900, 170), (1000, 146), (1092, 164), (1160, 194)], [(832, 240), (900, 264), (980, 273), (1062, 257), (1130, 212)])):
    m = mask(E, Z(lid), 1.1); cx = Z(lid)[5][0] * .5 + Z(lid)[0][0] * .5; k = np.clip((yy - 408) / 25, 0, 1) ** 1.1; xx = np.linspace(x0, x1, x1 - x0)[None, :, None]; inn = np.clip(1 - np.abs(xx - 416) / 74, 0, 1) ** 1.3; c_ = hx('#6b412f') * (1 - k) + hx('#b17e60') * k; c_ = c_ * (1 - .62 * inn) + hx('#4a2a1e') * .62 * inn; eye = over(eye, c_, m); eye = over(eye, hx('#5a3425'), stroke(E, Z(crease), [.6, 2.4, 2.9, 2.2, .6]) * .9); eye = over(eye, hx('#1c0f0b'), stroke(E, Z(lash), [.8, 3.6, 4.6, 4.2, 1.0])); eye = over(eye, hx('#cd9a7b'), stroke(E, [(x, y - 6.2) for x, y in Z(lash)][1:4], [.3, 3.0, .3]) * .40)
# ---- mouth: jaw down by D points
M = (326, 580, 526, 742); mx0, my0, mx1, my1 = M; LIP = 597.4
def jaw(D, wide, teeth):
    h, w = my1 - my0, mx1 - mx0; Y, X = np.mgrid[my0:my1, mx0:mx1].astype(np.float32); lip = LIP + .0012 * (X - 425) ** 2 * .55; cx = np.clip(1 - ((X - 425) / wide) ** 2, 0, 1) ** .6; low = np.clip((my1 - 6 - Y) / (my1 - 6 - LIP), 0, 1); d = D * cx; hang = np.clip(1 - (np.abs(X - 425) / 96) ** 4, 0, 1)
    # where does this pixel come from? below the lowered lip line the picture is pushed together towards the chin
    yl = lip + d; f = np.clip((Y - yl) / np.maximum(my1 - 6 - yl, 1), 0, 1); sy = np.where(Y > yl, lip + 1.6 + (my1 - 6 - lip - 1.6) * f ** (1 - .10 * D / 14), Y); sy = np.where(Y >= my1 - 6, Y, sy); i = np.clip(np.floor(sy).astype(int), 0, H - 2); t = (sy - i)[..., None]; xi = X.astype(int); q = (A[i, xi, :3] * (1 - t) + A[i + 1, xi, :3] * t)
    c = [(x, LIP + .00066 * (x - 425) ** 2 - .9) for x in np.linspace(425 - wide, 425 + wide, 40)]; lo = [(x, LIP + .00066 * (x - 425) ** 2 + D * max(0, 1 - ((x - 425) / wide) ** 2) ** .6 + .4) for x in np.linspace(425 + wide, 425 - wide, 40)]; hole = mask(M, c + lo); q = over(q, hx('#431517'), hole)
    if teeth: q = over(q, hx('#efe7dc'), mask(M, [(x, LIP + .00066 * (x - 425) ** 2 - .4) for x in np.linspace(425 - wide * .74, 425 + wide * .74, 30)] + [(x, LIP + .00066 * (x - 425) ** 2 + 4.6 * max(0, 1 - ((x - 425) / (wide * .78)) ** 2) ** .5) for x in np.linspace(425 + wide * .74, 425 - wide * .74, 30)]))
    q = over(q, hx('#a8524a'), mask(M, [(425 + wide * .52 * np.cos(a), LIP + D * .98 + D * .42 * np.sin(a)) for a in np.linspace(np.pi, 2 * np.pi, 24)], .5) * hole); L = lambda s: [(x, LIP + .00066 * (x - 425) ** 2 + s * D * max(0, 1 - ((x - 425) / wide) ** 2) ** .6) for x in np.linspace(425 - wide, 425 + wide, 9)]
    q = over(q, hx('#2a1410'), stroke(M, L(0), [1.0, 3.2, 3.6, 3.2, 1.0])); return over(q, hx('#6b3a2b'), stroke(M, L(1), [.5, 2.0, 2.6, 2.0, .5]) * .9)
MA, MB = jaw(15.5, 58, True), jaw(9.5, 38, False)
def soft(im, r=5):      # the edge of a patch fades into the picture
    h, w = im.shape[:2]; y = np.minimum(np.arange(h), np.arange(h)[::-1]); x = np.minimum(np.arange(w), np.arange(w)[::-1]); a = np.clip(np.minimum(y[:, None], x[None]) / r, 0, 1) ** 1.2; return np.dstack([im, a])
P = [soft(eye), soft(MA), soft(MB)]; w, h = sum(p.shape[1] for p in P) + 4, max(p.shape[0] for p in P); st = np.zeros((h, w, 4), np.float32); x = 0; R = []
for p, b in zip(P, (E, M, M)): st[:p.shape[0], x:x + p.shape[1]] = p; R.append([b[0], b[1], p.shape[1], p.shape[0], x]); x += p.shape[1] + 2
Image.fromarray((st * 255 + .5).astype(np.uint8)).save(O + 'muin_l.webp', 'WEBP', quality=86, method=6); json.dump(dict(img='../ally/art/muin_l.webp', w=w, h=h, W=W, H=H, eye=R[0], a=R[1], b=R[2]), open(O + 'muin_l.json', 'w'))
def on(p, b): im = A.copy(); q = p[..., 3:]; im[b[1]:b[3], b[0]:b[2], :3] = over(im[b[1]:b[3], b[0]:b[2], :3], p[..., :3], q); return im
T = [A, on(P[0], E), on(P[1], M), on(P[2], M)]; sh = np.concatenate([(t[250:800, 150:700, :3] * t[250:800, 150:700, 3:] + .55 * (1 - t[250:800, 150:700, 3:])) for t in T], 1); Image.fromarray((sh * 255).astype(np.uint8)).save(O + 'muin.jpg', quality=90); import os; print(os.path.getsize(O + 'muin_l.webp'), w, h, R)
