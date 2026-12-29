# 무늬 그림첩(1024, 2x2칸): 0 북(삼태극), 1 연꽃, 2 구름 고리, 3 작은 것 넷(낙관 '무명', 불꽃, 초승달, 북두칠성)
# R 선(먹·빛 줄), G 면(색 번호나 명암), B 칠해지는 순서 또는 보조 면
import sys, os, numpy as np; from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf; from PIL import Image, ImageDraw
OUT = sys.argv[1]; tmp = os.environ.get('FXTMP', '/tmp'); S = 3; N = 512 * S; Y, X = np.mgrid[0:N, 0:N].astype(np.float32); x = (X + .5) / N * 2 - 1; y = (Y + .5) / N * 2 - 1; rr = np.hypot(x, y); an = np.arctan2(y, x); T = 2 * np.pi; rg = np.random.default_rng(5)
nz = lambda s, k: (lambda a: a / a.std())(gf(np.random.default_rng(k).standard_normal((N // 3, N // 3)), s)).repeat(3, 0).repeat(3, 1)
down = lambda a: np.array(Image.fromarray(a.astype(np.float32)).resize((512, 512), Image.BOX))
new = lambda: (lambda im: (im, ImageDraw.Draw(im)))(Image.new('L', (N, N), 0)); px = lambda v: (v * .5 + .5) * N
def curve(d, P, w): P = np.array(P, float); w = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(w)), w) if np.ndim(w) else np.full(len(P), w); [d.ellipse([px(a) - q * N / 2, px(b) - q * N / 2, px(a) + q * N / 2, px(b) + q * N / 2], fill=255) for (a, b), q in zip(P, w)]
band = lambda r0, r1: ((rr > r0) & (rr < r1)).astype(np.float32)
# ── 0 북: 삼태극 + 구름 띠 + 못 ──
def tomoe():
    R0 = .56; out = np.zeros((N, N), np.float32); lab = np.zeros((N, N), np.int32)
    for k in range(3):                                # 큰 원을 셋으로 나누는 소용돌이: 각도에 반지름을 더해 휜다
        pass
    q = np.clip(rr / R0, 0, 1); a = (an + 2.35 * (1 - q) ** 0.9 * 1.15 + np.pi) / T * 3; lab = (np.floor(a) % 3).astype(int); f = a % 1; dl = np.minimum(f, 1 - f) / 3 * T * np.maximum(rr, .02); line = ((dl < .013 + .012 * q) & (rr < R0)).astype(np.float32)
    heads = np.zeros_like(line)
    return lab, line, rr < R0
lab, tl, inside = tomoe(); im, d = new(); L0 = np.maximum(tl, band(.555, .60)); L0 = np.maximum(L0, band(.80, .825)); L0 = np.maximum(L0, band(.945, .985))
for k in range(12):                                   # 띠 안의 구름 덩굴
    a0 = k / 12 * T; t = np.linspace(0, 1, 160); sg = 1 if k % 2 else -1; c = np.array([np.cos(a0), np.sin(a0)]) * .70; R = .078; ang = a0 + sg * (t * 1.35 * T); q = R * (1 - t) ** .8 + .006; curve(d, np.stack([c[0] + np.cos(ang) * q, c[1] + np.sin(ang) * q], 1), [.017, .02, .015, .012, .022]); a1 = a0 + T / 24; e = np.linspace(a0 + sg * .02, a0 + T / 12 - sg * .02, 60); curve(d, np.stack([np.cos(e) * (.70 + .075 * np.sin((e - a0) * 12)), np.sin(e) * (.70 + .075 * np.sin((e - a0) * 12))], 1), [.008, .018, .008])
for k in range(28): a0 = k / 28 * T; d.ellipse([px(np.cos(a0) * .885) - .032 * N / 2, px(np.sin(a0) * .885) - .032 * N / 2, px(np.cos(a0) * .885) + .032 * N / 2, px(np.sin(a0) * .885) + .032 * N / 2], fill=255)
L0 = np.maximum(L0, np.array(im) / 255.); G0 = np.where(inside, np.choose(lab, [.35, .62, .90]), np.where(rr < .80, .15, np.where(rr < .985, .08, 0))); B0 = np.clip(1 - rr, 0, 1); c0 = (L0, G0, B0)
# ── 1 연꽃: 겹잎 여덟 장 + 가운데 연밥 ──
def petals(n, r0, r1, wid, off):
    a = ((an + off) / T * n) % 1 - .5; u = (rr - r0) / (r1 - r0); w = wid * np.sin(np.pi * np.clip(u, 0, 1) ** .72) ** .8 * (1 - .55 * np.clip(u, 0, 1) ** 5); lat = np.abs(a) / n * T * np.maximum(rr, .01); return (u > 0) & (u < 1) & (lat < w), lat / np.maximum(w, 1e-4), np.clip(u, 0, 1)
p2, l2, u2 = petals(8, .30, .97, .20, T / 16); p1, l1, u1 = petals(8, .20, .74, .165, 0); edge = lambda m, w: (edt(m) < w * N / 2) & m; G1 = np.where(p2, .30 + .55 * u2 * (1 - l2 * .5), 0); G1 = np.where(p1, .35 + .65 * u1 * (1 - l1 * .5), G1); L1 = np.maximum(edge(p2, .016) & ~p1, edge(p1, .016)); vein = lambda p, l, u: p & (np.abs((l * 3.0) % 1 - .5) < .07) & (u > .35) & (u < .86); L1 = L1 | (vein(p2, l2, u2) & ~p1) | vein(p1, l1, u1); core = rr < .205; G1 = np.where(core, .9, G1); L1 = (L1 & ~core) | ((rr > .185) & (rr < .205))
for k in range(9): a0 = k / 8 * T; q = 0 if k == 8 else .115; L1 = L1 | (np.hypot(x - np.cos(a0) * q, y - np.sin(a0) * q) < .024)
c1 = (L1.astype(np.float32), G1, 1 - rr)
# ── 2 구름 고리 ──
im, d = new(); fi, df = new()
for k in range(9):
    a0 = k / 9 * T; ca, sa = np.cos(a0), np.sin(a0); M = lambda u, v: np.stack([ca * u - sa * v, sa * u + ca * v], 1); t = np.linspace(0, 1, 180)
    for sg, R, off in ((1, .115, .085), (-1, .095, -.105)): ang = np.pi * .5 * sg + sg * t * 1.4 * T; q = R * (1 - t) ** .78 + .008; u = .70 + np.cos(ang) * q; v = off + np.sin(ang) * q; df.ellipse([px((M(np.array([.70]), np.array([off])))[0, 0]) - R * N / 2, px((M(np.array([.70]), np.array([off])))[0, 1]) - R * N / 2, px((M(np.array([.70]), np.array([off])))[0, 0]) + R * N / 2, px((M(np.array([.70]), np.array([off])))[0, 1]) + R * N / 2], fill=255); curve(d, M(u, v), [.026, .030, .022, .018, .030])
    e = np.linspace(0, 1, 90); curve(d, M(.70 - .10 + .035 * np.sin(e * np.pi), -.20 + e * .42), [.006, .026, .006]); curve(d, M(.86 + .05 * np.sin(e * np.pi), -.16 + e * .30), [.004, .022, .004])
c2 = (np.array(im) / 255., np.array(fi) / 255. * .7, 1 - rr)
# ── 3 작은 것 넷 ──
H = N // 2
def seal():
    q = 256 * S; im = Image.new('L', (q, q), 0); d = ImageDraw.Draw(im); u = q / 100; w = 6.6 * u
    d.rounded_rectangle([7 * u, 7 * u, 93 * u, 93 * u], 5 * u, fill=255); e = Image.new('L', (q, q), 0); c = ImageDraw.Draw(e)
    bar = lambda x0, y0, x1, y1: c.rounded_rectangle([min(x0, x1) * u - w / 2, min(y0, y1) * u - w / 2, max(x0, x1) * u + w / 2, max(y0, y1) * u + w / 2], 1.6 * u, fill=255)
    box = lambda x0, y0, x1, y1: (bar(x0, y0, x1, y0), bar(x0, y1, x1, y1), bar(x0, y0, x0, y1), bar(x1, y0, x1, y1))
    box(33, 18, 67, 31); bar(17, 40, 83, 40); bar(50, 40, 50, 50)                                     # 무
    box(18, 58, 44, 72); bar(78, 55, 78, 79); bar(60, 61, 78, 61); bar(60, 70, 78, 70); c.ellipse([33 * u, 76.5 * u, 70 * u, 90.5 * u], fill=255); c.ellipse([33 * u + w * .92, 76.5 * u + w * .62, 70 * u - w * .92, 90.5 * u - w * .62], fill=0)   # 명
    a = np.array(im) / 255. * (1 - np.array(e) / 255.); g = gf(rg.standard_normal((q, q)), 4.5); g /= g.std(); g2 = gf(rg.standard_normal((q, q)), 1.6); g2 /= g2.std(); a = gf(a, 2.2) + g * .085 + g2 * .06; hole = gf(rg.standard_normal((q, q)), 9); hole /= hole.std(); return np.clip((a - .5) * 9 + .5, 0, 1) * np.clip(2.1 - hole * .9, 0, 1).clip(0, 1)
def flame():                                          # 불꽃 무늬(화염문)
    q = H; im = Image.new('L', (q, q), 0); d = ImageDraw.Draw(im); P = lambda pts: [((a * .5 + .5) * q, (b * .5 + .5) * q) for a, b in pts]; t = np.linspace(0, 1, 60)
    def tongue(cx, h, w, bend, by=.80): l = [(cx - w * np.sin(np.pi * s ** .62) ** .9 * (1 - s) ** .35 + bend * np.sin(s * 3.6) * s, by - h * s) for s in t]; r_ = [(cx + w * np.sin(np.pi * s ** .55) ** .9 * (1 - s) ** .35 + bend * np.sin(s * 3.6) * s, by - h * s) for s in t[::-1]]; d.polygon(P(l + r_), fill=255)
    tongue(0, 1.62, .34, .20); tongue(-.36, 1.05, .22, -.16, .78); tongue(.38, 1.12, .22, .14, .78); tongue(-.62, .62, .13, -.10, .72); tongue(.64, .66, .13, .12, .72); return np.array(im) / 255.
u = np.linspace(-1, 1, H)[None, :]; v = np.linspace(-1, 1, H)[:, None]; moon = ((np.hypot(u, v) < .86) & (np.hypot(u - .34, v + .18) > .74)).astype(np.float32); im = Image.new('L', (H, H), 0); d = ImageDraw.Draw(im); st = [(-.78, -.40), (-.44, -.46), (-.16, -.24), (.14, -.10), (.20, .34), (.66, .42), (.76, .02)]; P2 = lambda a: ((a[0] * .5 + .5) * H, (a[1] * .5 + .5) * H)
for a, b in list(zip(st, st[1:])) + [(st[6], st[3])]: d.line([P2(a), P2(b)], fill=150, width=int(.03 * H))
for a in st: q = .085 * H / 2 * 1.5; c = P2(a); d.ellipse([c[0] - q, c[1] - q, c[0] + q, c[1] + q], fill=255)
quad = np.block([[seal(), flame()], [moon, np.array(im) / 255.]]); sm = gf(quad, 3) ; c3 = (quad, sm, np.clip(edt(quad > .5) / 40, 0, 1))
cells = [np.stack([down(c) for c in k], -1) for k in (c0, c1, c2, c3)]; im = np.block([[[cells[0]], [cells[1]]], [[cells[2]], [cells[3]]]]) if False else np.concatenate([np.concatenate(cells[:2], 1), np.concatenate(cells[2:], 1)], 0); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT, optimize=True); print(OUT, im.shape, os.path.getsize(OUT) // 1024, 'KB'); Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(tmp + '/marks_prev.png')
