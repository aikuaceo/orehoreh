# 큰 칼(봉화검) 무늬: 세로 1024 x 가로 256. 위(v=0)=칼코등이 쪽, 아래=칼끝. R 새김 무늬까지의 가까움(1=홈 속), G 무늬를 따라 흐르는 순서(0~1), B 쇠의 거침·담금질 물결
import sys, os, numpy as np; from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf; from PIL import Image, ImageDraw
OUT = sys.argv[1]; S = 3; W, H = 256 * S, 1024 * S; tmp = os.environ.get('FXTMP', '/tmp'); im = Image.new('L', (W, H), 0); flow = np.zeros((H, W), np.float32); fw = np.zeros((H, W), np.float32); dr = ImageDraw.Draw(im); r = np.random.default_rng(3); pts = []
def pen(P, w, f=None):                                # 붓처럼 굵기가 변하는 곡선
    P = np.array(P, float); n = len(P); w = np.broadcast_to(w, n) if np.ndim(w) == 0 else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)
    for i, (x, y) in enumerate(P): q = w[i] * S; dr.ellipse([x * S - q, y * S - q, x * S + q, y * S + q], fill=255); pts.append((x * S, y * S, f[i] if f is not None else y / 1024))
def spiral(x, y, a, R, turn, dirn, w0, f0, flame=True):  # 당초문: 말려 들어가는 덩굴
    n = 220; t = np.linspace(0, 1, n); rr = R * (1 - t) ** .85 + R * .06; ang = a + dirn * turn * 2 * np.pi * t ** .9; cx = x - np.cos(a) * R * 1.06; cy = y - np.sin(a) * R * 1.06; P = np.stack([cx + np.cos(ang) * rr, cy + np.sin(ang) * rr], 1); pen(P, [w0, w0 * 1.15, w0 * .8, w0 * .55, w0 * 1.5], f0 + t * .05)
    if flame:                                         # 덩굴 바깥으로 솟는 불꽃 잎
        for q, L in ((.10, .95), (.24, .8), (.40, .62)):
            i = int(q * n); px, py = P[i]; ox, oy = np.cos(ang[i]), np.sin(ang[i]); tx, ty = -oy * dirn, ox * dirn; m = 40; s = np.linspace(0, 1, m)[:, None]; pen(np.array([px, py]) + (np.array([ox, oy]) * s * .55 + np.array([tx, ty]) * (s ** 1.8) * -.75) * R * L, [w0 * 1.5, w0 * 1.25, w0 * .7, .3], np.full(m, f0 + .05))
yy = np.linspace(70, 905, 900); stem = np.stack([128 + 24 * np.sin((yy - 70) / 835 * np.pi * 3.6), yy], 1); pen(stem, [10, 10, 9, 8, 7, 5, 2])
for k in range(7):                                    # 줄기 양옆 덩굴
    y = 128 + k * 112; x = 128 + 24 * np.sin((y - 70) / 835 * np.pi * 3.6); side = 1 if k % 2 else -1; R = 43 - k * 1.6; spiral(x + side * 5, y, np.pi if side > 0 else 0, R, 1.25, -side, 8.6 - k * .45, y / 1024); spiral(x - side * 4, y + 58, 0 if side > 0 else np.pi, R * .58, 1.0, side, 6.4 - k * .3, (y + 58) / 1024, False)
# 칠성: 북두칠성 일곱 별을 줄로 잇는다(칠성검). 아래쪽에 크게
stars = [(84, 250), (120, 342), (168, 420), (104, 500), (170, 584), (150, 690), (88, 650)]
st = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(st)
for i, (x, y) in enumerate(stars): q = 23 * S; sd.ellipse([x * S - q, y * S - q, x * S + q, y * S + q], fill=255)
for a, b in zip(stars, stars[1:]): sd.line([a[0] * S, a[1] * S, b[0] * S, b[1] * S], fill=255, width=11 * S)
clear = np.array(st) > 0; base = np.array(im); base[edt(~clear) < 9 * S] = 0; base = np.maximum(base, np.array(st)); im = Image.fromarray(base); dr = ImageDraw.Draw(im)
for (x, y) in stars: q = 11 * S; dr.ellipse([x * S - q, y * S - q, x * S + q, y * S + q], fill=0); q = 5.5 * S; dr.ellipse([x * S - q, y * S - q, x * S + q, y * S + q], fill=255)
for x0 in (16, 240): dr.line([x0 * S, 20 * S, x0 * S, 930 * S], fill=255, width=9 * S)          # 테두리 줄
for y in (14, 44): dr.line([12 * S, y * S, 244 * S, y * S], fill=255, width=10 * S)
for k in range(5): x = 28 + k * 40; dr.polygon([(x * S, 52 * S), ((x + 20) * S, 92 * S), ((x + 40) * S, 52 * S)], outline=255, fill=0, width=6 * S)
A = np.array(im) > 127; d = edt(~A) / S; din = edt(A) / S; R_ = np.where(A, .72 + .28 * np.clip(din / 3.2, 0, 1), .72 * np.clip(1 - d / 20, 0, 1) ** 1.6)
P = np.array(pts); F = np.zeros((1024, 256), np.float32); yy = np.arange(1024) / 1024; F += yy[:, None]
g = lambda sy, sx, k: (lambda a: a / a.std())(gf(np.random.default_rng(k).standard_normal((1024, 256)), (sy, sx), mode='wrap')); X = np.arange(256)[None, :] / 255; grit = .5 + .12 * g(9, .9, 1) + .06 * g(1, 1, 2) + .10 * g(40, 6, 3); ham = np.clip(1 - np.abs(np.abs(X - .5) * 2 - (.80 + .05 * g(14, 200, 5))) / .05, 0, 1); B = np.clip(grit + ham * .22, 0, 1)
R1 = np.array(Image.fromarray((R_ * 255).astype(np.uint8)).resize((256, 1024), Image.LANCZOS)) / 255.; out = np.stack([R1, F, B], -1); Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT, optimize=True); print(OUT, out.shape, os.path.getsize(OUT) // 1024, 'KB')
c = np.array([58, 14, 16]) * (.6 + B[..., None] * .9); a = np.clip((R1[..., None] - .66) / .08, 0, 1); hal = np.clip(R1[..., None] / .72, 0, 1) ** 2; c = c + hal * np.array([120, 30, 4]); c = c * (1 - a) + a * np.array([255, 178, 60]); Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(tmp + '/sword_prev.png')
