# 잎 진 나무와 떨기 그림(내 그림, 2D 생성): 이른 봄과 겨울의 산. 결과는 woods.py 의 pack 이 읽는 npz (ba_a ba_b ba_c 나무, bs_a bs_b 떨기)
#   test/calc /opt/art/bin/python -I tools/g2/env/g2env_c/bare.py [이름…]
import numpy as np, math, sys, time
from PIL import Image, ImageDraw
TMP = '/work/games/art/g2env_c/woods/'; SS = 3
class Card:
    def __init__(s, name, seed, w, h, half): s.name, s.w, s.h, s.half, s.R, s.items = name, w, h, half, np.random.default_rng(seed), []
    def u(s, a, b): return float(s.R.uniform(a, b))
    def branch(s, p, a, L, r, z, lv, mx, up=.30, wob=.22, dens=.62, rmin=.0045):
        n = max(4, int(L / (.16 if lv < 2 else .10))); q = np.array(p, float); pts = [tuple(q)]; rs = [r]; side = 1 if s.R.random() < .5 else -1; a0 = a
        for i in range(n):
            t = (i + 1) / n; a += s.u(-wob, wob) + (0 - a) * up / n * (1.5 if lv else .4); q = q + np.array([math.sin(a), math.cos(a)]) * L / n; pts.append(tuple(q)); rk = max(rmin, r * (1 - .72 * t)); rs.append(rk)
            if lv < mx and t > (.30 if lv == 0 else .12) and s.R.random() < dens * (1 if lv else .85):
                side = -side; ln = L * s.u(.38, .66) * (1.08 - .55 * t); s.branch(q.copy(), a + side * s.u(.40, .95), ln, max(rmin, rk * s.u(.48, .72)), z + s.u(-.30, .30), lv + 1, mx, up, wob * 1.12, dens, rmin)
        s.items.append((z, lv, pts, rs))
    def draw(s, bark=(.112, .098, .084), snow=0.):
        W, H = s.w * SS, s.h * SS; sc = W / (2 * s.half); mh = s.h / s.w * 2 * s.half; xs = [p[0] for q in s.items for p in q[2]]; x0, x1 = min(xs), max(xs); ym = max(p[1] for q in s.items for p in q[2]); cx = (x0 + x1) / 2; keep = abs(cx) > s.half * .30; off = cx * .7 if keep else 0
        fit = min(1.25, (s.half - .06) / max(x1 - off, off - x0), mh * .975 / ym); P = lambda p: (W / 2 + (p[0] - off) * fit * sc, H - (p[1] * fit + mh * .012) * sc); s.items.sort(key=lambda q: q[0]); xm = max(x1 - off, off - x0) * fit
        A = Image.new('L', (W, H), 0); C = Image.new('RGB', (W, H), 0); N = Image.new('RGB', (W, H), (128, 128, 255)); da, dc, dn = map(ImageDraw.Draw, (A, C, N)); E = lambda c: tuple(int(max(0, min(1, v)) ** .5 * 255) for v in c); nn = lambda n: tuple(int(v / math.sqrt(sum(q * q for q in n)) * 127.5 + 127.5) for v in n)
        for z, lv, pts, rs in s.items:
            dp = .55 + .45 * max(0, min(1, z * .6 + .5)); w0 = 1 + .06 * lv; sh = s.u(.86, 1.12) * dp; col = (bark[0] * w0, bark[1] * w0 * (1 - .012 * lv), bark[2] * w0 * (1 - .035 * lv)); q = [P(p) for p in pts]
            for i in range(len(q) - 1):
                a, b = q[i], q[i + 1]; r = (rs[i] + rs[i + 1]) / 2 * sc * fit; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) + 1e-6; ox, oy = -dy / L, dx / L; dome = (pts[i][0] - off) * fit / xm
                if r < 1.6: g = sh * s.u(.9, 1.1); wd = max(1, round(2 * r)); da.line([a, b], fill=255, width=wd); dc.line([a, b], fill=E([c * g for c in col]), width=wd); dn.line([a, b], fill=nn((dome * .7 + ox * .4, .25, .8)), width=wd); continue
                m = min(9, max(2, int(r * .8)))
                for j in range(m):
                    t = (j + .5) / m * 2 - 1; f = r * t; g = sh * (.62 + .38 * math.sqrt(1 - t * t)) * (1 + .16 * math.sin(i * 2.3 + j * 3.1 + z * 9)); c = [v * g for v in col]
                    if snow and -oy * t > .3 and abs(dx) / L > .4: c = [.60 * dp, .64 * dp, .69 * dp]
                    e = [(a[0] + ox * f, a[1] + oy * f), (b[0] + ox * f, b[1] + oy * f)]; wd = max(1, math.ceil(2 * r / m) + 1); da.line(e, fill=255, width=wd); dc.line(e, fill=E(c), width=wd); dn.line(e, fill=nn((ox * t, -oy * t + .05, math.sqrt(max(.05, 1 - t * t)))), width=wd)
        al = np.asarray(A, np.float32) / 255; c = (np.asarray(C, np.float32) / 255) ** 2; n = np.asarray(N, np.float32) / 127.5 - 1; bx = lambda x: x.reshape(s.h, SS, s.w, SS, -1).mean((1, 3)); a = bx(al[..., None])[..., 0]; dv = np.maximum(a, 1e-4)[..., None]; c = bx(c * al[..., None]) / dv; n = bx(n * al[..., None]); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-5); a = np.clip(a * 1.5, 0, 1)
        np.savez_compressed(TMP + s.name + '.npz', c=c.astype(np.float16), a=a.astype(np.float16), n=n.astype(np.float16), size=np.array([2 * s.half, mh])); print(s.name, '조각', len(s.items), '맞춤', round(fit, 2), '덮음', round(float(a.mean()), 3), 'm', [round(float(v), 4) for v in (c * a[..., None]).sum((0, 1)) / a.sum()], flush=True); return c, a
def oak(name, seed, w, h, half, ht, r, limbs, mx=4, **o):
    k = Card(name, seed, w, h, half); u = k.u; n = 26; w0 = u(0, 6); x1 = u(-.3, .3); tr = [(x1 * (i / n) ** 1.3 + .05 * math.sin(i * .30 + w0), ht * i / n) for i in range(n + 1)]; k.items.append((.1, 0, tr, [r * (.84 + .55 * math.exp(-i / 3.5)) for i in range(n + 1)]))
    for a, L, z, t in limbs: k.branch(tr[int(n * t)], a, L, r * u(.46, .62), z, 0, mx, **o)
    return k
def bush(name, seed, w, h, half, stems, ht):
    k = Card(name, seed, w, h, half); u = k.u
    for x, m, s in stems:
        for i in range(m): k.branch((x + u(-.10, .10), 0), u(-.75, .75), ht * s * u(.62, 1.05), .013 * s, u(-.6, .6), 1, 3, up=.55, wob=.17, dens=.40, rmin=.0032)
    return k
if __name__ == '__main__':
    t0 = time.time(); D = {
        'ba_a': lambda: oak('ba_a', 5, 416, 448, 4.0, 2.3, .20, [(-1.05, 3.0, -.3, .80), (-.55, 3.9, .3, .97), (-.08, 4.3, -.4, 1.0), (.42, 4.0, .2, .98), (.98, 3.2, -.1, .86)]).draw(),
        'ba_b': lambda: oak('ba_b', 12, 272, 480, 2.55, 3.4, .13, [(-.80, 2.0, .2, .62), (.72, 2.1, -.2, .74), (-.42, 2.9, .3, .95), (.10, 3.7, -.3, 1.0), (.55, 2.6, .1, .93)]).draw(bark=(.125, .112, .098)),
        'ba_c': lambda: oak('ba_c', 23, 336, 336, 3.0, 1.3, .15, [(-1.2, 2.2, .2, .72), (-.62, 2.9, -.3, .96), (.02, 3.1, .3, 1.0), (.66, 2.9, -.2, .96), (1.15, 2.2, .1, .8)]).draw(bark=(.10, .088, .076)),
        'bs_a': lambda: bush('bs_a', 31, 272, 192, 1.42, [(-.75, 7, .8), (-.05, 10, 1.05), (.68, 8, .86)], 1.55).draw(bark=(.128, .100, .074)),
        'bs_b': lambda: bush('bs_b', 44, 336, 160, 1.90, [(-1.3, 6, .72), (-.6, 9, .96), (.15, 8, .82), (.9, 9, 1.0), (1.45, 5, .6)], 1.35).draw(bark=(.120, .098, .076))}
    which = [a for a in sys.argv[1:] if a in D] or list(D); L = [D[n]() for n in which]; print(round(time.time() - t0, 1), '초')
    ims = []
    for c, a in L: q = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055); bg = np.array([.62, .67, .71]); ims.append((np.clip(q * a[..., None] + bg * (1 - a[..., None]), 0, 1) * 255).astype(np.uint8))
    H = max(i.shape[0] for i in ims); Image.fromarray(np.hstack([np.pad(i, ((H - i.shape[0], 0), (0, 8), (0, 0)), constant_values=160) for i in ims])).save(TMP + '../b/bare.jpg', quality=90)
