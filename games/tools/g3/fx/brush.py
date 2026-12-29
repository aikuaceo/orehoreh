# 붓질 그림첩: 가로 1024, 세로 128 짜리 획 12개를 4줄 x RGB 에 담는다. 값 = 먹의 세기(문턱을 올리면 갈필처럼 결을 따라 사라진다).
# 획 하나 = 붓털 다발 흉내: 누르는 힘·먹의 양·털끼리의 벌어짐이 길이에 따라 바뀌고, 먹이 모자라면 종이결이 드러난다.
import sys, os, numpy as np; from scipy.ndimage import gaussian_filter as gf, map_coordinates; from scipy.interpolate import PchipInterpolator as pch; from PIL import Image
OUT = sys.argv[1]; W, H = 1024, 128; tmp = os.environ.get('FXTMP', '/tmp')
def vnoise(r, fy, fx, h, w):                          # 매끈한 격자 잡음
    g = r.standard_normal((max(2, int(fy) + 4), max(2, int(fx) + 4))); y = np.linspace(1, fy + 1, h); x = np.linspace(1, fx + 1, w); return map_coordinates(g, np.meshgrid(y, x, indexing='ij'), order=3, mode='nearest')
def stroke(seed, press, width=.86, load=1.0, use=.5, streak=1.0, grain=.35, waver=.02, fray=.10, split=.0, drops=0, asym=0.0, soft=.10, clump=.5):
    r = np.random.default_rng(seed); u = np.linspace(0, 1, W)[None, :]; v = np.linspace(-1, 1, H)[:, None]; P = pch([p[0] for p in press], [p[1] for p in press])(u[0]); P = gf(P, 10)[None, :]; P = P * (1 + .06 * vnoise(r, 1, 16, 1, W) * np.clip(P * 2, 0, 1))
    c = waver * vnoise(r, 1, 5, 1, W)[0][None, :] + asym * (1 - P); wd = np.maximum(width * P, .004); s = (v - c) / wd                              # 붓 안의 옆 자리 -1..1
    n2 = lambda fs, fu, k: map_coordinates(gf(r.standard_normal((int(fs * 2.4) + 8, int(fu) + 8)), .55), [np.clip((s * .5 + .5) * fs + 2 + .5 * k * np.interp(u[0], np.linspace(0, 1, 9), r.standard_normal(9))[None, :], 0, fs * 2.4), np.broadcast_to(u * fu + 2, s.shape)], order=3, mode='nearest')
    big = n2(7, 2.2, .8); mid = n2(26, 4, 1.2); fine = n2(88, 7, 2.0); hair = n2(190, 11, 3.0); st = clump * big + .55 * mid + .85 * fine + .62 * hair
    g = gf(r.standard_normal((H, W)), .7); g /= g.std(); g2 = gf(r.standard_normal((H, W)), 2.2); g2 /= g2.std()
    ink = load - use * u ** 1.25 * (1 + .3 * big); edge = 1 - np.abs(s) ** (3.4); e2 = np.clip((1 - np.abs(s) + fray * (.8 * mid + .7 * fine)) / .16, -1, 1)
    q = ink * .95 + streak * .42 * st * (.35 + .9 * np.clip(1.25 - ink, 0, 1.4)) - .10 + .20 * edge - grain * (.55 * g + .35 * g2) * np.clip(1.25 - ink, .05, 1.2) * .5
    if split: q -= split * np.clip(n2(9, 3, 1.0) * 1.6 - .2, 0, 2) * np.clip(u * 1.6 - .25, 0, 1)
    q = q * np.clip(P * 3.5, 0, 1) + np.clip(P - .75, 0, 1) * .3; a = np.clip(q, 0, 1.25) / 1.25; a = a * np.clip(e2, 0, 1)
    if drops:                                         # 튄 먹방울
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        for _ in range(drops):
            x = r.uniform(.04, .97); j = int(x * (W - 1)); side = r.choice([-1, 1]); y = c[0, j] + side * (wd[0, j] + abs(r.normal(0, .16)) + .02); rr = r.uniform(.8, 1.0) * np.exp(r.normal(.9, .55)); L = r.uniform(1, 4.5)
            if abs(y) > .93: continue
            cx, cy = x * W, (y * .5 + .5) * H; x0, x1 = int(max(0, cx - 60)), int(min(W, cx + 60)); d = np.hypot((X[:, x0:x1] - cx) / L, Y[:, x0:x1] - cy); a[:, x0:x1] = np.maximum(a[:, x0:x1], np.clip(1.4 - d / rr, 0, 1) * r.uniform(.5, .95))
    m = np.clip(np.minimum(np.arange(H), np.arange(H)[::-1]) / 3., 0, 1)[:, None] * np.clip(np.minimum(np.arange(W), np.arange(W)[::-1]) / 3., 0, 1)[None, :]; return np.clip(gf(a, (.45, .8)) * m, 0, 1)
S = [
    # 0 초승 검기(두 끝이 뾰족, 가운데가 묵직)      1 초승 검기(빠르고 결이 많음)                 2 둥근 획(처음 젖고 끝이 마름)
    stroke(1, [(0, 0), (.10, .30), (.30, .86), (.55, 1), (.78, .72), (1, 0)], load=1.15, use=.45, streak=1.0, fray=.08), stroke(2, [(0, 0), (.08, .35), (.30, .9), (.60, .95), (.85, .5), (1, 0)], load=.86, use=.55, streak=1.5, split=.5, fray=.16), stroke(3, [(0, .0), (.018, .8), (.06, 1), (.25, .82), (.6, .74), (.9, .5), (1, .12)], width=.80, load=1.25, use=.86, streak=1.15, split=.35, drops=26, fray=.08),
    # 3 둥근 획(많이 마름)                          4 큰 가로 획(묵직, 먹방울)                    5 큰 가로 획(비백: 갈필)
    stroke(4, [(0, .0), (.02, .7), (.08, .95), (.4, .85), (.8, .7), (1, .2)], width=.84, load=.92, use=.72, streak=1.7, split=.9, drops=18, fray=.18), stroke(5, [(0, 0), (.03, .75), (.08, 1), (.35, .84), (.7, .8), (.9, .62), (1, .0)], width=.78, load=1.4, use=.75, streak=.9, split=.25, drops=60, fray=.07), stroke(6, [(0, 0), (.02, .7), (.06, 1), (.4, .92), (.8, .8), (1, .15)], width=.84, load=.98, use=.75, streak=2.0, split=1.1, drops=40, fray=.20, clump=.8),
    # 6 짧은 삐침                                   7 가는 실선(굵기가 살아 있는)                 8 내려긋기(위가 넓고 끝이 뾰족)
    stroke(7, [(0, 0), (.06, .95), (.22, 1), (.5, .66), (1, 0)], load=1.2, use=.6, streak=1.2, split=.3, fray=.12), stroke(8, [(0, 0), (.08, .55), (.2, .28), (.4, .5), (.6, .3), (.78, .55), (1, 0)], width=.62, load=1.2, use=.4, streak=.8, waver=.10, fray=.10), stroke(9, [(0, .5), (.05, .95), (.3, .9), (.62, .62), (.85, .32), (1, 0)], width=.88, load=1.2, use=.45, streak=1.35, split=.45, drops=30, fray=.12),
    # 9 칼 자취(고른 결)                            10 바람 결(여러 가닥)                          11 거친 가장자리 띠(땅에 붙는 자국)
    stroke(10, [(0, .9), (.1, 1), (1, .95)], width=.94, load=1.0, use=.30, streak=1.6, split=.4, fray=.10), stroke(11, [(0, 0), (.15, .8), (.5, 1), (.8, .8), (1, 0)], width=.96, load=.62, use=.10, streak=2.9, split=1.3, fray=.25, clump=1.5, waver=.05), stroke(12, [(0, .8), (.1, 1), (.9, .95), (1, .7)], width=.80, load=1.1, use=.35, streak=1.1, drops=50, fray=.20),
]
im = np.concatenate([np.stack(S[r * 3:r * 3 + 3], -1) for r in range(4)], 0); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(OUT, optimize=True); print(OUT, im.shape, os.path.getsize(OUT) // 1024, 'KB')
bg = np.array([214, 178, 126], np.float32); rows = []
for s in S: a = np.clip((s[..., None] - .22) / .12, 0, 1); rows.append(bg * (1 - a) + np.array([14, 12, 18]) * a * (1.0) + (1 - a) * 0)
Image.fromarray(np.clip(np.concatenate(rows, 0), 0, 255).astype(np.uint8)).save(tmp + '/brush_prev.png')
