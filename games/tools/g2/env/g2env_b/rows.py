# 이어지는 풀 띠 그림판 g2env_b_rows: 벼 둘, 갈대(푸른·마른), 억새 띠와 그 무더기.  /opt/art/bin/python -I rows.py [미리보기.jpg]
# 512 px = 3 m(가로로 이어진다). 줄마다 [이름, 높이 px]. 색 _a.webp(알파), 법선 _n.jpg(절반 크기), 자리표 g2env_b_rows.json
import numpy as np, os, sys, json, math
from PIL import Image, ImageDraw
ENV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..')) + '/g2/assets/env/'; G = ENV + 'veg/'
W, K, PPM, GAP = 512, 4, 512 / 3.0, 6
ROWS = [('rice_s', 64), ('rice_a', 96), ('rice_b', 96), ('turf', 100), ('turf_d', 100), ('reed', 352), ('reed_d', 352), ('eul', 232), ('reed_c', 352), ('reed_dc', 352), ('eul_c', 232), ('turf_c', 100), ('turf_dc', 100)]
def mix(a, b, t): return [a[i] * (1 - t) + b[i] * t for i in range(3)]
class Pad:
    def __init__(s, h, wrap):
        s.h, s.wrap = h, wrap; s.c = Image.new('RGBA', (W * K, h * K), (0, 0, 0, 0)); s.n = Image.new('RGB', (W * K, h * K), (128, 168, 220)); s.dc, s.dn = ImageDraw.Draw(s.c), ImageDraw.Draw(s.n)
    def poly(s, P, col, nrm):
        c = tuple(int(max(0, min(1, v)) * 255) for v in col) + (255,); L = math.sqrt(sum(v * v for v in nrm)) or 1; q = tuple(int((v / L * .5 + .5) * 255) for v in nrm); X = [p[0] for p in P]
        for o in ((-1, 0, 1) if s.wrap else (0,)):
            d = o * W * K
            if max(X) + d < 0 or min(X) + d > W * K: continue
            Q = [(p[0] + d, p[1]) for p in P]; s.dc.polygon(Q, fill=c); s.dn.polygon(Q, fill=q)
def px(h, x, y): return (x * PPM * K, (h - 2) * K - y * PPM * K)
def blade(p, h, x, y, a, L, w, bend, col, tip, sh, ao, n=7, mid=1.12):  # a = 위에서 옆으로 기운 각, bend = 끝으로 갈수록 더 눕는 양
    X, Y, A = x, y, a; pts = [(X, Y, A)]; st = L / n
    for i in range(n): A += bend / n * (.5 + i / n); X += math.sin(A) * st; Y += math.cos(A) * st; pts.append((X, Y, A))
    prof = lambda t: w * (.55 + .45 * min(1, t * 4)) * (1 - max(0, t - .35) / .65) ** .75
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; (x0, y0, a0), (x1, y1, a1) = pts[i], pts[i + 1]; w0, w1 = prof(t0) / 2, prof(t1) / 2; c0 = mix(col, tip, t0 ** 1.4); g = sh * ao(y0)
        for s, b in ((-1, .80), (1, mid)):
            nx = s * .55 * math.cos(a0) + .25 * math.sin(a0); ny = .55 * abs(math.sin(a0)) + .22
            P = [px(h, x0, y0), px(h, x1, y1), px(h, x1 + s * w1 * math.cos(a1), y1 - s * w1 * math.sin(a1)), px(h, x0 + s * w0 * math.cos(a0), y0 - s * w0 * math.sin(a0))]; p.poly(P, [v * g * b for v in c0], (nx, ny, .8))
    return pts
def stem(p, h, x, H, lean, w, col, sh, ao, n=6):
    P = []
    for i in range(n + 1): t = i / n; P.append((x + lean * H * t ** 1.8, H * t))
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[i + 1]; g = sh * ao(y0); a = w * (1 - .5 * i / n) / 2; b = w * (1 - .5 * (i + 1) / n) / 2
        p.poly([px(h, x0 - a, y0), px(h, x1 - b, y1), px(h, x1, y1), px(h, x0, y0)], [v * g * .82 for v in col], (-.6, .1, .8)); p.poly([px(h, x0, y0), px(h, x1, y1), px(h, x1 + b, y1), px(h, x0 + a, y0)], [v * g * 1.1 for v in col], (.6, .1, .8))
    return P
def plume(p, h, x, y, a, L, r, cols, sh, side, silver=False):  # 갈대 이삭: 한쪽으로 처지는 가는 술. 억새(silver): 부채꼴로 갈라진 곧은 술
    A = a; X, Y = x, y
    if silver:
        for i in range(11): b = a + (i / 10 - .5) * .95 + r.normal(0, .05); l = L * r.uniform(.72, 1.05) * (1 - .25 * abs(i / 10 - .5)); blade(p, h, x, y + r.uniform(0, .03), b, l, .013, side * r.uniform(.25, .7), cols[r.integers(len(cols))], mix(cols[0], (1, 1, 1), .25), sh, lambda q: 1, n=5, mid=1.06)
        return
    n = 15
    for i in range(n):
        t = i / n; A += side * .055; X += math.sin(A) * L / n; Y += math.cos(A) * L / n; q = math.sin(math.pi * min(1, .16 + t * .92)) ** .7
        for j in range(3): s = side if r.random() < .68 else -side; blade(p, h, X, Y, A + s * r.uniform(.45, 1.0), L * .34 * q * r.uniform(.6, 1.1), .011, s * r.uniform(.5, 1.3), cols[r.integers(len(cols))], cols[r.integers(len(cols))], sh * r.uniform(.85, 1.15), lambda q: 1, n=3, mid=1.06)
def reeds(h, wrap, dry, r, cx=None, half=None):
    p = Pad(h, wrap); top = h / PPM - .03; layers = 5; ao = lambda y: .22 + .78 * min(1, max(0, y) / (top * .62)) ** 1.15
    G1 = [(.31, .37, .16), (.35, .42, .19), (.27, .35, .17), (.40, .43, .20)]; G2 = [(.56, .47, .30), (.62, .53, .35), (.48, .40, .26), (.66, .58, .41)]; T1, T2 = (.50, .53, .28), (.72, .64, .47)
    for q in range(layers):
        b = 1 - q / (layers - 1); sh = (1 - .52 * b); n = 26 if wrap else 11
        for i in range(n):
            if wrap: x = (i + r.uniform(-.45, .45)) / n * 3; e = 1
            else: u = r.normal(0, .44); u = max(-1, min(1, u)); x = cx + u * half * .78; e = 1 - .34 * abs(u) ** 2
            H = (top - (.27 if dry else .20)) * r.uniform(.70, .99) * e; lean = r.normal(.05, .055) + (0 if wrap else u * .13); d = dry * r.uniform(.6, 1) if dry else (1 if r.random() < .06 else 0) * r.uniform(.3, .8); base = mix(G1[r.integers(4)], G2[r.integers(4)], d); tip = mix(T1, T2, d); s0 = sh * r.uniform(.88, 1.12)
            P = stem(p, h, x, H, lean, .017, mix(base, (.55, .50, .30), .35), s0, ao); m = r.integers(6, 9)
            for j in range(m):
                t = .16 + .80 * (j + r.uniform(-.3, .3)) / m; X, Y = x + lean * H * t ** 1.8, H * t; s = 1 if (j + i) % 2 else -1; s = s if r.random() < .78 else 1; blade(p, h, X, Y, s * r.uniform(.28, .62) + lean, r.uniform(.34, .58) * (1.12 - .35 * t), r.uniform(.022, .034), s * r.uniform(.7, 1.9), base, tip, s0 * r.uniform(.86, 1.14), ao)
            if dry and r.random() < (.62 if q > 1 else .8): plume(p, h, P[-1][0], P[-1][1], lean * 1.6, r.uniform(.24, .34), r, [(.66, .57, .47), (.58, .48, .40), (.74, .66, .56), (.52, .42, .36)], .82 + .3 * (q / layers), 1 if r.random() < .8 else -1)
            else: blade(p, h, P[-1][0], P[-1][1] - .02, lean * 1.6, r.uniform(.22, .34), .024, r.uniform(-.6, 1.0), base, tip, s0, ao)
        if q < 3:
            for i in range(60 if wrap else 22):
                x = r.uniform(0, 3) if wrap else cx + max(-1, min(1, r.normal(0, .45))) * half * .8; blade(p, h, x, r.uniform(0, .25), r.normal(0, .5), r.uniform(.25, .5), .026, r.normal(0, .9), G2[r.integers(4)] if r.random() < .55 else G1[r.integers(4)], T2, sh * .8, ao)
    return p
def eul(h, wrap, r, cx=None, half=None):
    p = Pad(h, wrap); top = h / PPM - .03; layers = 4; ao = lambda y: .20 + .80 * min(1, max(0, y) / (top * .55)) ** 1.1; C = [(.52, .47, .26), (.46, .45, .24), (.60, .52, .31), (.40, .42, .22)]; T = (.74, .66, .46)
    for q in range(layers):
        sh = 1 - .48 * (1 - q / (layers - 1)); n = 10 if wrap else 5
        for i in range(n):
            if wrap: x = (i + r.uniform(-.4, .4)) / n * 3; e = 1
            else: u = max(-1, min(1, r.normal(0, .42))); x = cx + u * half * .72; e = 1 - .30 * u * u
            for j in range(26): a = r.normal(0, .24) + (0 if wrap else u * .22); blade(p, h, x + r.normal(0, .035), 0, a, top * e * r.uniform(.55, .98), r.uniform(.011, .018), (1 if a > 0 else -1) * r.uniform(.5, 1.7), C[r.integers(4)], T, sh * r.uniform(.84, 1.16), ao, n=8, mid=1.2)
            for j in range(3 if q else 2): l = r.normal(.03, .08) + (0 if wrap else u * .1); H = top * e * r.uniform(.66, .84); P = stem(p, h, x + r.normal(0, .04), H, l, .010, (.62, .54, .34), sh, ao); plume(p, h, P[-1][0], P[-1][1], l * 1.7, r.uniform(.19, .25), r, [(.80, .76, .68), (.72, .67, .58), (.86, .83, .77)], .8 + .28 * q / layers, 1 if r.random() < .75 else -1, silver=True)
    return p
def turf(h, wrap, dry, r, cx=None, half=None):  # 들풀: 가는 잎 사이에 넓은 잎(쑥·질경이)과 이삭 몇 대
    p = Pad(h, wrap); top = h / PPM - .02; layers = 5; ao = lambda y: .30 + .70 * min(1, max(0, y) / (top * .55)); G1 = [(.33, .42, .17), (.40, .48, .21), (.28, .37, .16), (.45, .49, .23), (.36, .44, .22)]; G2 = [(.60, .50, .31), (.66, .56, .36), (.50, .42, .27), (.55, .49, .30)]; T1, T2 = (.55, .60, .30), (.76, .68, .48)
    env = [r.uniform(.55, 1) for _ in range(12)]; hv = lambda x: np.interp((x / 3 * 12) % 12, range(13), env + env[:1])
    for q in range(layers):
        b = 1 - q / (layers - 1); sh = 1 - .46 * b
        for i in range(230 if wrap else 84):
            if wrap: x = r.uniform(0, 3); e = hv(x)
            else: u = max(-1, min(1, r.normal(0, .46))); x = cx + u * half; e = 1 - .62 * u * u
            d = r.random() < (.88 if dry else .10); base = (G2 if d else G1)[r.integers(4 if d else 5)]; H = top * e * r.uniform(.34, 1.0) ** (1.3 - .5 * b); k = r.random()
            if k < .10 and not dry:
                for j in range(r.integers(3, 6)): blade(p, h, x + r.normal(0, .02), H * .1 * j, r.normal(0, .8), r.uniform(.07, .13), r.uniform(.030, .048), r.normal(0, .9), mix(base, (.30, .42, .20), .5), T1, sh * r.uniform(.8, 1.1), ao, n=5, mid=1.22)
            elif k < .15: P = stem(p, h, x, H * .96, r.normal(0, .12), .006, mix(base, (.55, .5, .3), .5), sh, ao); plume(p, h, P[-1][0], P[-1][1] - .03, r.normal(0, .3), .07, r, [(.60, .52, .36), (.70, .62, .44)], sh, 1, silver=False)
            else: blade(p, h, x, 0, r.normal(.04, .30), H * r.uniform(.85, 1.2), r.uniform(.007, .013), r.normal(.1, 1.0), base, T2 if d else T1, sh * r.uniform(.82, 1.18), ao, n=6, mid=1.16)
    return p
def rice():
    A = Image.open(G + 'grass_a_a.webp').convert('RGBA'); N = Image.open(G + 'grass_a_n.jpg').convert('RGB'); u = [.1875, .625, .25, .09375]; w, h = A.size; c = A.crop((int(u[0] * w), int(u[1] * h), int((u[0] + u[2]) * w), int((u[1] + u[3]) * h))); w, h = N.size; m = N.crop((int(u[0] * w), int(u[1] * h), int((u[0] + u[2]) * w), int((u[1] + u[3]) * h))).resize(c.size, Image.BICUBIC); hills = [(c.crop((x - 34, 0, x + 34, 96)), m.crop((x - 34, 0, x + 34, 96))) for x in (38, 82, 128, 173, 218)]; out = []
    for q, (rows, size, dens, fill, TH) in enumerate([(1, .66, 1, 0, 64), (3, .92, 2, .30, 96), (4, 1.14, 3, .46, 96)]):
        r = np.random.default_rng(5 + q); k = 2; col = np.zeros((TH * k, W * k, 3), np.float32); alp = np.zeros((TH * k, W * k), np.float32); nor = np.tile(np.array([.5, .66, .86], np.float32), (TH * k, W * k, 1)); n = 14
        for j in range(rows):
            back = (rows - 1 - j) / max(1, rows - 1); y0 = int((TH - 2 - back * 13) * k)
            for i in range(n):
                for d in range(dens):
                    hi, hn = hills[r.integers(5)]; s = PPM / (256 / 1.08) * k * size * r.uniform(.84, 1.16); z = (max(4, int(hi.width * s * r.uniform(.9, 1.15))), max(4, int(hi.height * s))); a = np.asarray(hi.resize(z, Image.LANCZOS), np.float32) / 255; b = np.asarray(hn.resize(z, Image.BILINEAR), np.float32) / 255
                    if r.random() < .5: a = a[:, ::-1]; b = b[:, ::-1].copy(); b[..., 0] = 1 - b[..., 0]
                    x = int((i + .5 * (j & 1) + r.normal(0, .10)) / n * W * k) - z[0] // 2; t = np.linspace(1.62, .92, z[1])[:, None, None]; C = a[..., :3] * t * (1 - .34 * back) * r.uniform(.86, 1.12); al = np.clip(a[..., 3] * 1.7, 0, 1)
                    for yy in range(z[1]):
                        Y = y0 - z[1] + yy
                        if 0 <= Y < TH * k: X = (np.arange(z[0]) + x) % (W * k); o = al[yy][:, None]; col[Y, X] = col[Y, X] * (1 - o) + C[yy] * o; nor[Y, X] = nor[Y, X] * (1 - o) + b[yy] * o; alp[Y, X] = np.maximum(alp[Y, X], al[yy])
        hh = TH * k; y = np.arange(hh)[:, None]; r = np.random.default_rng(40 + q); wob = np.asarray(Image.fromarray((r.random((1, 64)) * 255).astype(np.uint8)).resize((W * k, 1), Image.BICUBIC), np.float32)[0] / 255; top = hh * (1 - fill * (.74 + .5 * wob)); K1 = np.clip((y - top[None, :]) / (6 * k), 0, 1) * (fill > 0); avg = (col * alp[..., None]).sum((0, 1)) / alp.sum(); base = avg * .58; miss = np.maximum(0, K1 - alp); col = np.where(alp[..., None] > .02, col, base); col = col * (1 - miss[..., None]) + base * miss[..., None]; alp = np.maximum(alp, K1)
        out.append((Image.fromarray((np.clip(np.dstack([col, alp]), 0, 1) * 255).astype(np.uint8), 'RGBA'), Image.fromarray((np.clip(nor, 0, 1) * 255).astype(np.uint8))))
    return out
def down(c, n, h):
    a = np.asarray(c, np.float32) / 255; a[..., :3] *= a[..., 3:]; c = np.dstack([np.asarray(Image.fromarray(a[..., i]).resize((W, h), Image.BOX)) for i in range(4)]); al = c[..., 3:]; avg = c[..., :3].sum((0, 1)) / al.sum(); rgb = np.where(al > .03, c[..., :3] / np.maximum(al, .03), avg)
    return np.dstack([rgb, np.clip(al * 1.12, 0, 1)]), np.asarray(n.resize((W, h), Image.BOX), np.float32) / 255, avg
H = sum(h + GAP for _, h in ROWS); out = np.zeros((H, W, 4), np.float32); on = np.tile(np.array([.5, .66, .86], np.float32), (H, W, 1)); idx = {}; y = 0; R2 = rice(); ck = {'reed': (0, 21), 'reed_d': (1, 22), 'reed_c': (0, 23), 'reed_dc': (1, 24)}
only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
for name, h in ROWS:
    r = np.random.default_rng(abs(hash(name)) % 1000 if 0 else sum(map(ord, name)))
    if name.startswith('rice'): c, n = R2[['rice_s', 'rice_a', 'rice_b'].index(name)]
    elif name[-1] == 'c' and name != 'rice_a':  # 무더기 둘(왼쪽·오른쪽 1.5 m)
        ps = [(turf(h, False, name == 'turf_dc', r, cx, .60) if name.startswith('turf') else eul(h, False, r, cx, .52) if name.startswith('eul') else reeds(h, False, ck[name][0], r, cx, .60)) for cx in (.75, 2.25)]; c, n = ps[0].c, ps[0].n; box = (W * K // 2, 0, W * K, h * K); c.paste(ps[1].c.crop(box), box[:2]); n.paste(ps[1].n.crop(box), box[:2])
    else: p = turf(h, True, name == 'turf_d', r) if name.startswith('turf') else eul(h, True, r) if name == 'eul' else reeds(h, True, ck[name][0], r); c, n = p.c, p.n
    a, m, avg = down(c, n, h)
    if not name.startswith('rice'):  # 밑동: 칼로 자른 듯하지 않게 줄기마다 다른 높이에서 땅으로 스민다
        q = np.random.default_rng(900 + y); kn = lambda c: np.interp(np.arange(W) / W * c, np.arange(c + 1), (lambda v: np.append(v, v[0]))(q.random(c))); b = (.02 + .07 * kn(26) + .06 * kn(90) + .05 * kn(230) ** 2) * (1 if h > 150 else .55) * PPM; yy = (h - 1 - np.arange(h))[:, None]; t = np.clip((yy - b[None, :] + 1.5) / 3, 0, 1); a[..., 3] *= t * t * (3 - 2 * t)
    out[y:y + h] = a; on[y:y + h] = m; out[y + h:y + h + GAP, :, :3] = avg
    if name[-1] == 'c' and name != 'rice_a':
        for i in (0, 1): idx[name + str(i)] = dict(uv=[i * .5, y / H, .5, h / H], w=1.5, h=round(h / PPM, 3))
    else: idx[name] = dict(uv=[0, y / H, 1, h / H], w=3, h=round(h / PPM, 3))
    print(name, h, 'avg', [round(float(v), 3) for v in avg], 'cover', round(float(a[..., 3].mean()), 2)); y += h + GAP
I = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), 'RGBA'); I.save(G + 'g2env_b_rows_a.tmp.webp', quality=80, method=6, alpha_quality=85); Image.fromarray((on * 255).astype(np.uint8)).resize((W // 2, H // 2), Image.BOX).save(G + 'g2env_b_rows_n.tmp.jpg', quality=78); json.dump(idx, open(G + 'g2env_b_rows.tmp.json', 'w'))
if len(sys.argv) > 1: bg = Image.new('RGB', (W, H), (110, 132, 140)); bg.paste(I.convert('RGB'), (0, 0), I.getchannel('A')); bg.save(sys.argv[1], quality=90)
for e in ('_a.%s.webp', '_n.%s.jpg', '.%s.json'): os.replace(G + 'g2env_b_rows' + e % 'tmp', G + 'g2env_b_rows' + e.replace('.%s', ''))  # 다른 사람이 읽는 동안 반쪽 파일이 보이지 않게
print({f: os.path.getsize(G + f) for f in ('g2env_b_rows_a.webp', 'g2env_b_rows_n.jpg', 'g2env_b_rows.json')}, H)
