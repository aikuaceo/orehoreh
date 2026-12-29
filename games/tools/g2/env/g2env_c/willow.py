# 겨울 수양버들 그림(내 그림, 2D 생성): 휘어 오르는 가지에서 길이가 제각각인 실가지가 늘어진다. 결과는 woods.py 의 pack 이 읽는 npz
#   /opt/art/bin/python -I tools/g2/env/g2env_c/willow.py
import numpy as np, math, os, sys
from PIL import Image, ImageDraw
TMP = '/work/games/art/g2env_c/woods/'; SS = 3
def tree(name, seed, w, h, half, trunk, limbs, snow=1.):
    R = np.random.default_rng(seed); u = lambda a, b: float(R.uniform(a, b)); W, H = w * SS, h * SS; sc = W / (2 * half); mh = h / w * 2 * half
    P = lambda p: (W / 2 + p[0] * sc, H - (p[1] + mh * .012) * sc)
    items = [] # (깊이, 종류, 점들, 굵기들, 색)
    def limb(p, a, L, r, z, lv, dz):
        pts = [tuple(p)]; n = max(6, int(L / .16)); q = np.array(p, float); rs = [r]; tips = []; bend = u(.10, .34) * (1 if a > 0 else -1)
        for i in range(n):
            t = i / n; a += bend * .16 * (.5 + t) + u(-.10, .10); q = q + np.array([math.sin(a), math.cos(a)]) * L / n; pts.append(tuple(q)); rs.append(r * (1 - .80 * (i + 1) / n)); zz = z + dz * t
            if lv < 2 and i > n * .22 and R.random() < (.42 if lv == 0 else .30): sd = -1 if R.random() < .5 else 1; limb(q.copy(), a + sd * u(.35, .85), L * u(.34, .58) * (1.05 - .5 * t), rs[-1] * u(.5, .72), zz, lv + 1, u(-.5, .5))
            if lv >= 1 or t > .30: tips.append((q.copy(), a, zz, t))
        items.append((z - .02, 'l', pts, rs, None)); return tips and hang(tips, lv)
    def hang(tips, lv):
        c = 0
        for q, a, z, t in tips:
            c -= 1
            if c < 0: grp = u(.30, 1.0) ** 1.3; c = int(u(2, 6)); on = R.random() < .52; low = u(.35, 2.7); hue = u(.84, 1.18)
            if not on: continue
            for _ in range(int(u(2, 4.4))):
                top = q[1]; ln = min(top - low * u(.7, 1.3), (.5 + 3.5 * grp) * u(.35, 1.10)); s = u(-.55, .55) + math.sin(a) * .35; x, y = q; pts = [(x, y)]; m = max(6, int(ln / .19)); up = u(.02, .16); sw = u(-.05, .05)
                if ln < .4: continue
                for i in range(1, m + 1): k = i / m; d = k * ln; pts.append((x + s * (1 - math.exp(-d / .42)) * .62 + sw * k * k * ln * .5 + u(-.008, .008), y + up * math.sin(min(1, d / .35) * math.pi) - max(0, d - .10)))
                items.append((z + u(-.25, .25), 'h', pts, u(.0100, .0155), u(.78, 1.16) * hue))
    x0, y1, r0 = trunk; nT = 34; w0, w1 = u(0, 6), u(0, 6); pts = [(x0 * (i / nT) ** 1.4 + .035 * math.sin(i * .21 + w0) + .02 * math.sin(i * .43 + w1), y1 * i / nT) for i in range(nT + 1)]; tr = [r0 * (.86 + .50 * math.exp(-i / 5.) + .10 * math.exp(-(nT - i) / 6.)) for i in range(nT + 1)]
    for a, L, z, k in limbs: limb(np.array([pts[-1][0] + u(-.08, .08), y1 * k]), a, L, r0 * u(.50, .66), z, 0, u(-.3, .5))
    items.append((.05, 't', pts, tr, None)); items.sort(key=lambda q: q[0])
    A = Image.new('L', (W, H), 0); C = Image.new('RGB', (W, H), 0); N = Image.new('RGB', (W, H), (128, 128, 255)); da, dc, dn = map(ImageDraw.Draw, (A, C, N)); E = lambda c: tuple(int(max(0, min(1, v)) ** .5 * 255) for v in c); xs = [p[0] for q in items for p in q[2]]; xm = max(map(abs, xs)) + .1; ym = max(p[1] for q in items for p in q[2]); fit = min(1, (half - .10) / xm, (mh * .975) / ym); items = [(z, kd, [(p[0] * fit, p[1] * fit) for p in pts], [t * fit for t in th] if kd != 'h' else th, cv) for z, kd, pts, th, cv in items]; xm *= fit; ym *= fit; print('맞춤', round(fit, 2), name, '너비', round(xm * 2, 2), '키', round(ym, 2), '조각', len(items))
    for z, kd, pts, th, cv in items:
        dp = max(0, min(1, z * .5 + .5))
        for i in range(len(pts) - 1):
            a, b = P(pts[i]), P(pts[i + 1]); mx = (pts[i][0] + pts[i + 1][0]) / 2 / xm; my = pts[i][1] / ym; dome = np.array([mx * .9, .10 + .55 * max(0, my - .55), math.sqrt(max(.08, 1 - mx * mx))])
            if kd == 'h':
                k = i / len(pts); g = (.42 + .58 * dp) * cv * (1.05 - .30 * k); c = (.250 * g, .196 * g, .098 * g); wd = max(1, round(th * sc * (1 - .45 * k))); n = dome * .8 + np.array([math.sin(cv * 91) * .5, 0, .2])
                n /= np.linalg.norm(n); da.line([a, b], fill=255, width=wd); dc.line([a, b], fill=E(c), width=wd); dn.line([a, b], fill=tuple(int(v * 127.5 + 127.5) for v in n), width=wd)
            else:
                r = (th[i] + th[i + 1]) / 2 * sc; g = .55 + .45 * dp; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) + 1e-6; ox, oy = -dy / L, dx / L; m = max(1, int(r)) if r > 1.2 else 1
                for j in range(m): # 둥근 가지: 가로로 나눈 결
                    s = (j + .5) / m * 2 - 1; f = r * s; nn = np.array([ox * s, -oy * s, math.sqrt(max(.05, 1 - s * s))]); bark = (.070 + .02 * math.sin(i * 1.9 + j * 2.7)) * g * (.78 + .22 * math.sqrt(1 - s * s)); c = (bark * 1.12, bark * .96, bark * .78); flat = abs(dx) / L; topside = -oy * s
                    if snow and topside > .42 and flat > .38 and R.random() < .9 * snow: c = (.60 * g, .64 * g, .69 * g)
                    q0, q1 = (a[0] + ox * f, a[1] + oy * f), (b[0] + ox * f, b[1] + oy * f); wd = max(1, math.ceil(2 * r / m) + 1); da.line([q0, q1], fill=255, width=wd); dc.line([q0, q1], fill=E(c), width=wd); dn.line([q0, q1], fill=tuple(int(v * 127.5 + 127.5) for v in nn), width=wd)
    al = np.asarray(A, np.float32) / 255; c = (np.asarray(C, np.float32) / 255) ** 2; n = np.asarray(N, np.float32) / 127.5 - 1; bx = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3)); a = bx(al[..., None])[..., 0]; dv = np.maximum(a, 1e-4)[..., None]; c = bx(c * al[..., None]) / dv; n = bx(n * al[..., None]); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-5)
    aa = np.clip(a * 1.35, 0, 1); np.savez_compressed(TMP + name + '.npz', c=c.astype(np.float16), a=aa.astype(np.float16), n=n.astype(np.float16), size=np.array([2 * half, mh])); return c, aa
def pack(names=('wi_a', 'wi_b')): # 작은 그림판 하나: g2env_c_willow_a.webp, _n.jpg, 목록은 g2env_c_index.json 의 g2env_c_willow
    import json, importlib.util
    OUT = '/work/games/g2/assets/env/veg/'; D = [np.load(TMP + n + '.npz') for n in names]; H = max(d['a'].shape[0] for d in D); W = sum(d['a'].shape[1] for d in D); A = np.zeros((H, W, 4), np.float32); N = np.full((H, W, 3), .5, np.float32); N[..., 2] = 1; x = 0; idx = {}
    def bleed(rgb, a, n=16):
        w = (a > .03).astype(np.float32)[..., None]; c = rgb * w
        for _ in range(n):
            t = c.copy(); k = w.copy()
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): t += np.roll(c, (dy, dx), (0, 1)); k += np.roll(w, (dy, dx), (0, 1))
            c = np.where(w > 0, c, np.where(k > 0, t / np.maximum(k, 1e-6), 0)); w = np.where(w > 0, w, (k > 0).astype(np.float32))
        return np.where(w > 0, c, (rgb * a[..., None]).sum((0, 1)) / max(a.sum(), 1e-6))
    for n, d in zip(names, D):
        a = d['a'].astype(np.float32); h, w = a.shape; y = H - h; A[y:, x:x + w, :3] = bleed(d['c'].astype(np.float32), a); A[y:, x:x + w, 3] = a; N[y:, x:x + w] = bleed(d['n'].astype(np.float32), a) * .5 + .5; mw, mh = d['size']; idx[n] = {'uv': [x / W, y / H, w / W, h / H], 'w': round(float(mw), 3), 'h': round(float(mh), 3), 'm': [round(float(v), 4) for v in (d['c'].astype(np.float32) * a[..., None]).sum((0, 1)) / max(a.sum(), 1e-6)]}; x += w
    sr = np.where(A[..., :3] <= .0031308, A[..., :3] * 12.92, 1.055 * np.clip(A[..., :3], 1e-6, 1) ** (1 / 2.4) - .055); im = Image.fromarray((np.dstack([np.clip(sr, 0, 1), np.clip(A[..., 3], 0, 1)]) * 255 + .5).astype(np.uint8), 'RGBA'); im.save(OUT + 'g2env_c_willow_a.tmp', 'WEBP', quality=72, alpha_quality=78, method=4, exact=True); Image.fromarray((np.clip(N, 0, 1) * 255 + .5).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + 'g2env_c_willow_n.tmp', 'JPEG', quality=76)
    f = OUT + 'g2env_c_index.json'; J = json.load(open(f)) if os.path.exists(f) else {}; J['g2env_c_willow'] = idx; open(f + '.tmp2', 'w').write(json.dumps(J, separators=(',', ':'))); [os.replace(OUT + a, OUT + b) for a, b in (('g2env_c_willow_a.tmp', 'g2env_c_willow_a.webp'), ('g2env_c_willow_n.tmp', 'g2env_c_willow_n.jpg'), ('g2env_c_index.json.tmp2', 'g2env_c_index.json'))]; print('willow', W, H, {q: os.path.getsize(OUT + 'g2env_c_willow' + q) // 1024 for q in ('_a.webp', '_n.jpg')}, 'KB')
def show(L, out):
    ims = []
    for c, a in L: s = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055); bg = np.array([.62, .67, .71]); ims.append((np.clip(s * a[..., None] + bg * (1 - a[..., None]), 0, 1) * 255).astype(np.uint8))
    H = max(i.shape[0] for i in ims); Image.fromarray(np.hstack([np.pad(i, ((H - i.shape[0], 0), (0, 8), (0, 0)), constant_values=160) for i in ims])).save(out, quality=90)
if __name__ == '__main__':
    import time; t0 = time.time(); which = sys.argv[1:] or ['a', 'b']
    if 'a' in which: tree('wi_a', 21, 448, 448, 4.3, (.22, 2.5, .27), [(-.98, 3.6, -.3, .92), (-.52, 4.3, .35, 1.0), (-.10, 4.2, -.45, 1.0), (.30, 4.4, .25, 1.0), (.72, 4.0, -.15, .97), (1.12, 3.0, .45, .88)])
    if 'b' in which: tree('wi_b', 34, 400, 448, 3.9, (-.35, 2.9, .24), [(-1.10, 2.7, .3, .80), (-.62, 3.8, -.3, .97), (-.12, 4.4, .3, 1.0), (.42, 3.9, -.4, 1.0), (.95, 3.3, .2, .95)])
    print(round(time.time() - t0, 1), '초'); L = []
    for n in ('wi_a', 'wi_b'):
        if os.path.exists(TMP + n + '.npz'): d = np.load(TMP + n + '.npz'); L.append((d['c'].astype(np.float32), d['a'].astype(np.float32)))
    show(L, TMP + '../b/willow.jpg')
    if 'pack' in which: pack()
