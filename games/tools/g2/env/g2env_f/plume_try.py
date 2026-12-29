"""연기 셰이더 시험(numpy): /opt/art/bin/python -I plume_try.py out.jpg — 모양이 정해지면 kit_g2env_f.js 의 plumes() 에 같은 식을 옮긴다.
위 줄 = 지금 셰이더와 같은 식. 땅에 가까울수록 짙은 안개(실제 장소처럼)를 섞어 본다."""
import sys, numpy as np
from PIL import Image
fr = lambda x: x - np.floor(x)
def hs(x, y): x, y = fr(x * 123.34), fr(y * 456.21); d = x * (x + 45.32) + y * (y + 45.32); x, y = x + d, y + d; return fr(x * y)
def vn(x, y):
    ix, iy = np.floor(x), np.floor(y); fx, fy = x - ix, y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); return (hs(ix, iy) * (1 - fx) + hs(ix + 1, iy) * fx) * (1 - fy) + (hs(ix, iy + 1) * (1 - fx) + hs(ix + 1, iy + 1) * fx) * fy
def fb(x, y, o=5):
    a, s = .5, 0
    for _ in range(o): s = s + a * vn(x, y); x, y = 1.6 * x + 1.2 * y, -1.2 * x + 1.6 * y; a *= .5
    return s
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def den(u, y, sd, lean, A, t=0.):
    yy = np.clip(y, 0, 2); c = lean * yy ** 1.5 + (vn(yy * 2.2 - t * .02, sd + 0 * yy) - .5) * .22 * yy + (vn(yy * 6. - t * .05, sd + 9. + 0 * yy) - .5) * .06 * np.sqrt(yy); w = .085 + .225 * yy ** .70; qx, qy = u - c, yy * A; e = qx / w; k = 7. / (1 + 1.1 * yy); px, py = qx * k, qy * k - t * .10; w1, w2 = fb(px * .8 + sd, py * .8 + sd, 4) - .47, fb(px * .8 + sd + 17.3, py * .8 + sd + 5.1, 4) - .47
    n = fb(px * 1.15 + w1 * 2.4 + sd * 2.1, py * 1.15 + w2 * 2.4 + sd); b = 1 - np.abs(2 * fb(px * 2.3 + w2 * 2.0 + sd, py * 2.3 + w1 * 2.0, 3) / .875 - 1); hi = ss(.12, .80, y); return 1.02 - e * e * .95 + .55 * (1 - hi) * np.exp(-e * e * 2.2) + (n - .47) * (3.0 - 1.45 * hi) + (b - .75) * 1.1 * (1 - .65 * hi)
def plume(W, H, sd, lean, A, dark, L, S, sx, glow=0.):
    u, y = np.meshgrid((np.arange(W) + .5) / W - .5, 1 - (np.arange(H) + .5) / H); d = den(u, y, sd, lean, A); s1, s2 = den(u + sx * .020, y + .62 * .020 / A, sd, lean, A), den(u + sx * .06, y + .62 * .06 / A, sd, lean, A); li = np.clip(.50 + .42 * (d - s1) + .34 * (d - s2), .06, 1.4); hi = ss(.12, .80, y); d = np.clip(d, 0, 1.2) * ss(0, .025, y); top = 1 - ss(.34, .96, y + .20 * (fb(u * 5 + sd, y * 4 * A, 3) - .44)); sd_ = 1 - ss(.36, .5, np.abs(u)); x = np.clip((d - .02) / (.83 + .45 * hi), 0, 1); a = x * x * (3 - 2 * x) * top * sd_ * (1 - .25 * y); dk = dark * (1 - .66 * ss(.08, .90, y))
    c = (np.array((.42, .42, .42)) * (1 - dk[..., None]) + np.array((.030, .029, .030)) * dk[..., None]); col = c * (np.array(L) * (.40 + 1.05 * li)[..., None] + np.array(S) * (np.clip(li - .60, 0, 1) ** 1.5)[..., None] * 1.1); return col, a * .96
if __name__ == '__main__':
    o = []
    for bg, L, S, sx, fog in (((.46, .52, .56), (.36, .40, .44), (.95, .82, .66), .5, .30), ((.24, .27, .33), (.19, .205, .245), (.95, .52, .28), -.7, .30), ((.055, .08, .115), (.07, .092, .125), (.15, .19, .26), .5, .2)):
        im = np.ones((520, 760, 3)) * np.array(bg) * np.linspace(1.25, .95, 520)[:, None, None]
        for x, w, h, sd, lean, dk in ((20, 230, 400, 1., .17, .85), (250, 300, 470, 8.1, .20, .85), (520, 220, 330, 15.3, -.16, .8)):
            c, a = plume(w, h, sd, lean, h / w, dk, L, S, sx); y = (1 - (np.arange(h) + .5) / h)[:, None, None]; f = fog + .55 * np.exp(-y * 5); c2 = c * (1 - f) + np.array(bg) * f; c = c2 + (c - c2) * .45 * np.exp(-y * 5); q = im[520 - h:520, x:x + w]; q[:] = q * (1 - a[..., None]) + c * a[..., None]
        o.append(im)
    im = np.concatenate(o, 1) * 1.6; im = im / (1 + im * .35); Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(sys.argv[1], quality=90)
