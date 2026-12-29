# 겹 배경 '고지의 저녁' 1120x440, 다섯 겹 → g1/assets/map/title_0..4.png       python -I title_make.py [미리보기.png]
import sys, os, json; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np; from PIL import Image; import fxsim as FX
A = os.path.abspath(os.path.join(D, '../../../g1/assets')); W, H = 1120, 440; hx = FX.hx; YY, XX = np.mgrid[0:H, 0:W]; B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32; BD = np.tile(B4, (H // 4, W // 4)); RG = np.random.default_rng(7)
def P(s): return np.array([hx(c) for c in s.split()], float)
def band(v, C, dith=.55): n = len(C); i = np.floor(np.clip(v, 0, .9999) * (n - 1) + (BD - .5) * dith + .5).astype(int).clip(0, n - 1); return C[i]
def nz(sx, sy, seed, ox=0): return FX.smp(FX.NZ[seed % 5], (XX + ox) * 256 / sx, YY * 256 / sy)
def layer(): return np.zeros((H, W, 4))
def setp(L, m, c, a=255): L[..., :3][m] = c if isinstance(c, np.ndarray) and c.ndim == 2 else np.array(hx(c) if isinstance(c, str) else c, float); L[..., 3][m] = a; return L
def ridge(seed, y0, amp, f=1.0, pk=()):                            # 한국 산: 부드러운 어깨에 잔 능선
    r = np.random.default_rng(seed); x = np.arange(W + 1); h = np.zeros(W + 1)
    for k, a in ((1, .55), (2.3, .3), (4.7, .17), (9.1, .09), (19, .045), (41, .03)): h += a * np.sin(x / W * 6.2832 * k * f + r.uniform(0, 6.28))
    y = y0 - amp * h
    for px, pw, ph in pk: y -= ph * np.clip(1 - np.abs(x - px) / pw, 0, 1) ** 1.35
    return y[:W] + np.round(np.interp(np.arange(W), np.arange(0, W + 4, 4), r.uniform(-1, 1, W // 4 + 1)))
def mount(L, y, C, seed, rim=None, fog=None, depth=90, rx=0):            # C 밝은 쪽→어두운 쪽
    m = YY >= y[None]; g = np.gradient(np.convolve(np.pad(y, 12, 'edge'), np.ones(25) / 25, 'same')[12:-12]); n = nz(150, 260, seed) * .6 + nz(60, 150, seed + 1) * .4; d = (YY - y[None]) / depth
    lit = .5 - g[None] * rx * 1.2 + n * .55 - d * .25; c = band(np.clip(1 - lit, 0, 1), P(C), .5)
    if fog is not None: t = np.clip(d * 1.1 - .15, 0, 1)[..., None]; c = c * (1 - t * .8) + np.array(hx(fog)) * t * .8; c = np.round(c / 6) * 6
    L[..., :3][m] = c[m]; L[..., 3][m] = 255
    if rim: k = m & (YY < y[None] + 1.3); L[..., :3][k] = hx(rim)
    return L
SHEETS = {}
def sheet(p): SHEETS.setdefault(p, Image.open(A + '/' + p).convert('RGBA')); return SHEETS[p]
PI = json.load(open(A + '/props/index.json')); UI = json.load(open(A + '/units/index.json')); FI = json.load(open(A + '/fx/index.json'))
def prop(id): d = PI[id]; x, y, w, h = d['rect']; return np.array(sheet(d['png']).crop((x, y, x + w, y + h))), d['anchor']
def unit(id, anim, d8, f=0):
    u = UI[id]; a = u['anims'].get(anim) or u['anims']['idle']; k = a['start'] + min(d8, 8 - d8) * a['n'] + f % a['n']; cw, ch = u['cell']; i = np.array(sheet(u['png']).crop((k % u['cols'] * cw, k // u['cols'] * ch, k % u['cols'] * cw + cw, k // u['cols'] * ch + ch))); ax, ay = u['anchor']
    return (i[:, ::-1], (cw - ax, ay)) if d8 > 4 else (i, (ax, ay))
def fx(id, f): d = FI[id]; cw, ch = d['cell']; return np.array(sheet(d['png']).crop((f % d['cols'] * cw, f // d['cols'] * ch, f % d['cols'] * cw + cw, f // d['cols'] * ch + ch))), d['anchor']
def night(im, ramp, rim=None, dirs=((-1, 0), (0, -1)), k=1, gain=1.0, base=None):  # 밝기만 남겨 밤 색띠로 바꾸고 빛 쪽 가장자리를 밝힌다
    if k != 1: im = np.array(Image.fromarray(im).resize((max(1, round(im.shape[1] * k)), max(1, round(im.shape[0] * k))), Image.NEAREST if k > 1 else Image.BOX)); im[..., 3] = np.where(im[..., 3] > 120, 255, 0)
    a = im[..., 3] > 100; l = (im[..., :3] * [.3, .55, .15]).sum(2) / 255 * gain; R_ = P(ramp); o = np.zeros(im.shape); o[..., :3] = R_[np.clip((l * len(R_) * 1.15).astype(int), 0, len(R_) - 1)]; o[..., 3] = np.where(a, 255, 0)
    if rim:
        s = max(1, int(k)); e = np.zeros_like(a)
        for dx, dy in dirs: q = np.zeros_like(a); H2, W2 = a.shape; ys, xs = np.nonzero(a); y2, x2 = ys + dy * s, xs + dx * s; ok = (y2 < 0) | (y2 >= H2) | (x2 < 0) | (x2 >= W2); ok2 = ok.copy(); ok2[~ok] = ~a[y2[~ok], x2[~ok]]; e[ys[ok2], xs[ok2]] = True
        up = np.zeros_like(a); up[s:] = ~a[:-s]; up[:s] = True; yy = np.arange(a.shape[0])[:, None] / a.shape[0]; w = np.where(up & a, .95, .55) * np.clip(1.12 - yy * 1.05, 0, 1); o[..., :3][e] = (o[..., :3] * (1 - w[..., None]) + np.array(hx(rim)) * w[..., None])[e]
    return o
def put(L, im, x, y, a=1.0, add=False):
    im = np.asarray(im, float); h, w = im.shape[:2]; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return L
    s = im[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] / 255 * a; d = L[y0:y1, x0:x1]; T = al + d[..., 3:4] / 255 * (1 - al); d[..., :3] = np.where(T > 0, (s[..., :3] * al + d[..., :3] * d[..., 3:4] / 255 * (1 - al)) / np.maximum(T, 1e-6), 0); d[..., 3:4] = T * 255; return L
def spr(L, r, x, y, *a, k=1, **kw): im, an = r; return put(L, night(im, *a, k=k, **kw), x - an[0] * k, y - an[1] * k)
FIREX = ((262, 6), (318, 4), (352, 9), (520, 4), (846, 5))           # 먼 불빛 (x, 크기)
def sky():
    L = layer(); v = (YY / 262.) ** 1.15 + .055 * nz(700, 420, 1) + .10 * np.exp(-((XX - 330) / 330.) ** 2) * np.clip(YY / 262, 0, 1) - .05 * np.clip((XX - 700) / 420, 0, 1); C = P('#0a0e24 #0f1531 #171d42 #232551 #352c5c #4e3463 #6e3d64 #924a60 #b85a55 #d8744d #ee9750 #f9bd66'); L[..., :3] = band(v, C, .5); L[..., 3] = 255
    for _ in range(210): x, y = RG.integers(4, W - 4), int(RG.beta(1, 2.3) * 175); L[y, x, :3] = hx(RG.choice(['#f3ead0', '#9aa7cf', '#6f7cab', '#55608f']))
    for x, y, w, h, sd in ((150, 118, 260, 20, 2), (430, 82, 200, 13, 3), (690, 148, 300, 19, 4), (960, 96, 230, 17, 1), (40, 176, 210, 13, 3), (560, 190, 260, 12, 2), (880, 196, 210, 10, 4), (300, 158, 170, 11, 1)):       # 아래쪽이 불빛에 물든 구름
        n = nz(190, 46, sd, x * 3) * .5 + nz(70, 22, sd + 1, x) * .3; d = 1 - ((XX - x) / (w / 2)) ** 2 - ((YY - y) / (h / 2)) ** 2 + n * 1.5; m = d > .25; t = np.clip(.5 + (YY - y) / h * .8 + n * .3, 0, 1); far = np.clip((y - 60) / 140, 0, 1); c = band(t, P('#1b1d42 #2b2750 #46315c #6d3e60 #9c4f58 #cf7350') * (.55 + .45 * far) + P('#14183a #14183a #1c1d42 #2a2650 #352c58 #4a3560') * (.45 - .45 * far), .5); L[..., :3][m] = c[m]
    return L
def far():
    L = layer(); y1 = ridge(3, 236, 26, 1.0, ((210, 190, 34), (640, 210, 40), (960, 170, 30))); mount(L, y1, '#a8566a #8a4a66 #6c3f60 #573659', 2, '#f0a05e', '#a45a62', 60, .5); y2 = ridge(11, 256, 20, 1.6, ((90, 150, 36), (440, 150, 26), (820, 220, 46))); mount(L, y2, '#6f4263 #58385c #453052 #372a4a', 3, '#d88358', '#74445f', 64, .5)
    y3 = ridge(19, 283, 13, 2.0, ((30, 160, 24), (620, 170, 18), (1060, 160, 30)))
    for x, s in FIREX:                                               # 산 너머 싸움터의 불
        yb = y3[x] + 1; q = np.hypot((XX - x) / (s * 8.), (YY - yb) / (s * 3.4)); w = np.clip(1 - q + (BD - .5) * .4, 0, 1) ** 1.2; w = np.round(w * 5) / 5 * (L[..., 3] > 0); L[..., :3] += w[..., None] * np.array([150, 84, 18]); m = np.hypot((XX - x) / (s * 1.5), (YY - yb) / (s * .9)) < 1; L[..., :3][m] = hx('#ff9a3c'); m = np.hypot((XX - x) / (s * .9), (YY - yb) / (s * .6)) < 1; L[..., :3][m] = hx('#ffe9a0')
        im, an = fx('smoke_col_s', int(x) % 20); n = night(im, '#241d3c #33264a #463056 #5c3a5e #7a4860', None, k=.5 + s * .05, gain=1.15); put(L, n, x - an[0] * (.5 + s * .05), yb - an[1] * (.5 + s * .05) + 3, .86)
    mount(L, y3, '#473155 #38294b #2c2341 #241e39', 4, '#a8604f', '#3b2b4d', 60, .5); L[..., :3] = np.clip(L[..., :3], 0, 255); return L
def valley():
    L = layer(); y0 = ridge(23, 302, 5, 1.4); mount(L, y0, '#2f2643 #261f39 #1d1930 #171428', 1, None, None, 90); x = XX.astype(float)
    yc = 314 + 5 * np.sin(x / 95. + .6) + 3 * np.sin(x / 41.); hw = (4 + 9 * np.exp(-((x - 520) / 210.) ** 2)) * np.clip((x - 210) / 60, 0, 1) * np.clip((900 - x) / 60, 0, 1); m = np.abs(YY - yc) < hw + nz(90, 60, 2) * 1.6; w = nz(170, 11, 3) * .6 + nz(60, 8, 1) * .4; g = np.exp(-((XX - 380) / 260.) ** 2); d = (YY - yc) / np.maximum(hw, 1); c = band(np.clip(.44 - d * .20 + w * .42 + g * .24, 0, 1), P('#1d1b40 #2f2650 #4d3560 #7c4a60 #b06250 #e08a50 #ffc678'), .4); L[..., :3][m] = c[m]; e = m & ~np.roll(m, 1, 0); L[..., :3][e] = hx('#0f0e20'); e = m & ~np.roll(m, -1, 0); L[..., :3][e] = hx('#6b4450')
    NR = '#110f22 #1c1832 #292242 #3a2e52 #51395a #71495c'
    for x, y, id, k in ((446, 338, 'choga_a', .46), (500, 336, 'choga_b', .46), (398, 342, 'choga_c', .46), (552, 341, 'giwa_a', .46), (472, 350, 'choga_a', .46), (356, 346, 'choga_b', .46), (590, 347, 'choga_a', .46)): spr(L, prop(id), x, y, NR, '#c0704e', k=k, dirs=((-1, 0),))
    im, an = fx('fire_l', 5); put(L, np.array(Image.fromarray(im).resize((im.shape[1] // 2, im.shape[0] // 2), Image.NEAREST)), 500 - an[0] / 2, 332 - an[1] / 2); q = np.hypot((XX - 498) / 70, (YY - 342) / 15); t = (q + (BD - .5) * .3 < 1) & (L[..., 3] > 0) & ~m; L[..., :3][t] = np.clip(L[..., :3][t] * 1.5 + [44, 16, 2], 0, 255); im, an = fx('smoke_col', 9); put(L, night(im, '#1a1730 #262040 #382a4e #533555 #7c4858', None, k=.8), 502 - an[0] * .8, 318 - an[1] * .8, .82)
    for i in range(34): x = int(RG.uniform(0, W)); y = int(RG.uniform(330, 372)); (not m[min(H - 1, y), x]) and not 320 < x < 625 and spr(L, prop(['pine_a', 'pine_b', 'pine_c', 'deadtree_a', 'broad_autumn_a'][i % 5]), x, y, NR, '#7d4b52', k=.42, dirs=((-1, 0),))
    fl = (884, 112); q = np.hypot(XX - fl[0], YY - fl[1])                 # 조명탄
    w = np.clip(1 - q / 96, 0, 1) ** 2.1; k = (L[..., 3] == 0) & (w * 1.25 > BD * .9 + .03); L[..., :3][k] = hx('#ffdc94'); L[..., 3][k] = np.clip(w[k] * 190, 24, 150); k = q < 13; L[..., :3][k] = hx('#fff3cc'); L[..., 3][k] = 150
    im, an = fx('flare', 2); put(L, im, fl[0] - an[0], fl[1] - an[1] + 10)
    for i in range(16): x, y = fl[0] + 8 + i * 5 + 3 * np.sin(i), fl[1] - 26 - i * 4; r = 1.1 + i * .10; s = np.hypot(XX - x, YY - y) < r; L[..., :3][s] = hx('#a59dba'); L[..., 3][s] = max(26, 118 - i * 7)
    return L
def ridgey(): x = np.arange(W); return 366 - 78 * np.exp(-((x - 905) / 250.) ** 2) - 24 * np.exp(-((x - 250) / 170.) ** 2) + 9 * np.sin(x * .021 + 1) + 3 * np.sin(x * .07) + np.round(np.interp(x, np.arange(0, W + 5, 5), np.random.default_rng(5).uniform(-1.4, 1.4, W // 5 + 2)[:len(np.arange(0, W + 5, 5))]))
def hillr():
    L = layer(); y = ridgey(); mount(L, y, '#3b2f4c #2b233d #1f1a31 #171428 #100f20', 3, '#c98a5e', None, 80, .7); g = L[..., 3] > 0; NR = '#0d0c1b #151328 #1f1b36 #2f2744 #4a3850 #6d4c55'; RM = '#eeb678'; at = lambda x: float(y[int(np.clip(x, 0, W - 1))])
    f = np.exp(-(((XX - 884) / 230.) ** 2 + ((YY - 300) / 90.) ** 2)); k = g & (nz(90, 60, 2) * .5 + nz(34, 24, 3) * .5 + f * .9 + (BD - .5) * .5 > .62); L[..., :3][k] = np.clip(L[..., :3][k] * 1.28 + [16, 13, 6], 0, 255)               # 조명탄 빛이 닿은 땅
    tr = np.array([[612, 26], [676, 30], [742, 24], [806, 27], [868, 22], [936, 27], [1000, 23], [1062, 29], [1124, 25]], float); ty = np.interp(np.arange(W), tr[:, 0], tr[:, 1]); yt = y + ty; m = (XX > 612) & (YY > yt[None] - 5) & (YY < yt[None] + 7); L[..., :3][m] = hx('#0a0915'); m2 = (XX > 612) & (YY > yt[None] + 7) & (YY < yt[None] + 9.5); L[..., :3][m2] = hx('#6b4c4e'); m3 = (XX > 612) & (YY > yt[None] - 6.4) & (YY < yt[None] - 5); L[..., :3][m3] = hx('#a7755a')      # 참호 줄
    for i in range(46):                                                # 철조망
        x = 606 - i * 13; yy_ = at(max(0, x)) + 3
        if x < 372: break
        if i % 3 == 0: L[int(yy_) - 13:int(yy_), x:x + 2, :3] = hx('#0d0c1b'); L[int(yy_) - 13:int(yy_), x:x + 2, 3] = 255; L[int(yy_) - 13:int(yy_), x - 1, :3] = hx('#c98a5e'); L[int(yy_) - 13:int(yy_), x - 1, 3] = 255
        for t in range(13): yw = at(max(0, x - t)); [L.__setitem__((int(yw + o + (t % 13 - 6) ** 2 * .06), max(0, x - t)), (*hx('#b07a5a' if (t + o) % 4 else '#ffd9a0'), 255)) for o in (-10, -4)]
    spr(L, prop('bunker'), 1010, at(1010) + 22, NR, RM); spr(L, prop('deadtree_a'), 566, at(566) + 5, NR, RM); spr(L, prop('deadtree_b'), 150, at(150) + 6, NR, RM); spr(L, prop('pine_b'), 60, at(60) + 8, NR, RM); spr(L, prop('pine_a'), 14, at(14) + 14, NR, RM)
    for x in range(640, 990, 32):
        if not 838 < x < 880: spr(L, prop('sandbag_h'), x, at(x) + 15 + (x // 32 % 2), NR, RM)
    for i, (x, u, an, d, f_) in enumerate(((655, 'rok_rifle', 'aim', 6, 0), (693, 'rok_bar', 'aim', 6, 0), (725, 'rok_rifle', 'idle', 6, 0), (764, 'rok_officer', 'idle', 6, 0), (806, 'rok_mg', 'aim', 6, 0), (901, 'rok_rifle', 'reload', 5, 2), (934, 'rok_radio', 'idle', 6, 0), (968, 'rok_rifle', 'aim', 6, 0))): im, a = unit(u, an, d, f_); im = im.copy(); im[a[1] - 7:] = 0; put(L, night(im, NR, RM), x - a[0], at(x) + 22 - a[1] + 5)
    for x, u, an, d, f_ in ((338, 'rok_rifle', 'walk', 2, 1), (302, 'rok_rifle', 'walk', 2, 3), (268, 'rok_medic', 'walk', 2, 5), (232, 'porter', 'walk', 2, 2), (196, 'porter', 'walk', 2, 4)): im, a = unit(u, an, d, f_); put(L, night(im, NR, RM), x - a[0], at(x) - a[1] + 6)      # 능선을 오르는 줄
    im, an = prop('flag'); n = night(im, NR, RM); put(L, im.astype(float) * [.80, .72, .82, 1], 858 - an[0], at(858) + 14 - an[1]); return L
def near():
    L = layer(); x = np.arange(W); y = 412 - 20 * np.exp(-((x - 60) / 190.) ** 2) - 34 * np.exp(-((x - 1080) / 210.) ** 2) + 4 * np.sin(x * .017) + np.round(np.interp(x, np.arange(0, W + 5, 5), np.random.default_rng(9).uniform(-2, 2, W // 5 + 2)[:len(np.arange(0, W + 5, 5))])); mount(L, y, '#1c182c #14121f #0e0c18 #0a0913', 2, '#7f5749', None, 60, .3); NR = '#07070f #0d0c19 #151327 #211c35 #332a42 #4c3948'; RM = '#f2b47a'; at = lambda q: float(y[int(np.clip(q, 0, W - 1))])
    for q in range(6, W, 7): h = RG.integers(3, 12); s = RG.integers(-2, 3); [L.__setitem__((slice(max(0, int(at(q)) - t), max(0, int(at(q)) - t) + 1), slice(min(W - 2, max(0, q + s * t // 8)), min(W - 1, max(1, q + s * t // 8 + 1)))), (*hx('#0e0c18' if t < h - 2 else '#a06c50'), 255)) for t in range(h)]
    for q in (962, 1018, 1074): spr(L, prop('sandbag_h'), q, at(q) + 12, NR, RM, k=2)
    for q in (990, 1046, 1102): spr(L, prop('sandbag_h'), q, at(q) - 6, NR, RM, k=2)
    for x_, u, an, d in ((66, 'rok_rifle', 'aim', 3), (150, 'rok_officer', 'idle', 3)): im, a = unit(u, an, d); put(L, night(im, NR, RM, k=2), x_ - a[0] * 2, at(x_) + 40 - a[1] * 2)
    im, a = unit('rok_mg', 'aim', 5); put(L, night(im, NR, RM, k=2), 1036 - a[0] * 2, at(1036) + 8 - a[1] * 2)
    for q in (1000, 1060, 1116): spr(L, prop('sandbag_h'), q, at(q) + 28, NR, RM, k=2)
    return L
def save(L, i, n):
    I = np.clip(np.round(L), 0, 255).astype(np.uint8); I[I[..., 3] == 0] = 0; lv = np.array([0, 26, 60, 110, 160, 210, 255]); I[..., 3] = lv[np.abs(I[..., 3][..., None].astype(int) - lv).argmin(-1)]; u = np.unique(I[..., 3]); rgb = Image.fromarray(I[..., :3]).quantize(n, method=Image.Quantize.MEDIANCUT, dither=0).convert('RGB'); I[..., :3] = np.where(I[..., 3:4] > 0, np.asarray(rgb), 0); cols, inv = np.unique(I.reshape(-1, 4), axis=0, return_inverse=True)
    p = f'{A}/map/title_{i}.png'; im = Image.fromarray(inv.reshape(H, W).astype(np.uint8), 'P') if len(cols) <= 256 else Image.fromarray(I)
    if len(cols) <= 256: im.putpalette(cols[:, :3].astype(np.uint8).tobytes()); im.save(p, optimize=True, transparency=bytes(cols[:, 3].astype(np.uint8)))
    else: im.save(p, optimize=True)
    print(i, len(cols), os.path.getsize(p) // 1024, 'KB'); return Image.open(p).convert('RGBA')
if __name__ == '__main__':
    Ls = [save(f(), i, n) for i, (f, n) in enumerate(((sky, 40), (far, 40), (valley, 60), (hillr, 60), (near, 24)))]; O = Image.new('RGBA', (W, H)); [O.alpha_composite(l) for l in Ls]
    if len(sys.argv) > 1: O.save(sys.argv[1])
    p = A + '/map/index.json'; I = json.load(open(p)); I['_title'] = dict(w=W, h=H, horizon=262, layers=[dict(png=f'map/title_{i}.png', depth=d) for i, d in enumerate((0, .10, .28, .60, 1.0))], flare=[884, 122]); json.dump(I, open(p, 'w'), separators=(',', ':'))
