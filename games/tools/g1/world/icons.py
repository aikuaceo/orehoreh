# 아이콘 48x48 → g1/assets/icons/{icons.png,index.json}      python -I icons.py [-v 미리보기.png] [-n 이름조각,…]
import sys, os, json, argparse; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np; from PIL import Image; import ico_obj as O, kit, mesh, fxsim as FX, veh; from ico_obj import draw, join, turn, box, cyl, tube, rod, X, ball
OUT = os.path.abspath(os.path.join(D, '../../../g1/assets/icons')); N = 48; Y, XX = np.mgrid[0:N, 0:N]
BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32; BD = np.tile(BAY, (12, 12)); hx = FX.hx
def P(s): return np.array([hx(c) for c in s.split()], float)
def field(v, cols, dith=1.0):                                   # v 0..1 → 색띠(무늬로 섞음)
    n = len(cols); q = np.clip(v, 0, .9999) * (n - 1); i = np.floor(q + (BD - .5) * dith + .5).astype(int).clip(0, n - 1); return cols[i]
def new(cols, y0=0, y1=47, dith=.42): C = np.zeros((N, N, 4)); C[..., :3] = field((Y - y0) / (y1 - y0), P(cols) if isinstance(cols, str) else cols, dith); C[..., 3] = 255; return C
def clear(): return np.zeros((N, N, 4))
def put(C, im, x=0, y=0, a=1.0, tint=None):
    im = np.asarray(im, float); h, w = im.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(N, x + w), min(N, y + h)
    if x0 >= x1 or y0 >= y1: return C
    s = im[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] / 255 * a; rgb = s[..., :3] if tint is None else np.array(tint, float)[None, None]; d = C[y0:y1, x0:x1]; A = al + d[..., 3:4] / 255 * (1 - al); d[..., :3] = np.where(A > 0, (rgb * al + d[..., :3] * d[..., 3:4] / 255 * (1 - al)) / np.maximum(A, 1e-6), 0); d[..., 3:4] = A * 255; return C
def fill(C, m, col, a=1.0): C[..., :3][m] = C[..., :3][m] * (1 - a) + np.array(hx(col) if isinstance(col, str) else col, float) * a; C[..., 3][m] = np.maximum(C[..., 3][m], 255 * a); return C
def glow(C, x, y, r, col, a=.8, steps=4):                          # 켜켜이 밝아지는 빛
    d = np.hypot(XX + .5 - x, Y + .5 - y) / r
    for k in range(steps): m = d + (BD - .5) * .10 < 1 - k / steps; C[..., :3][m] += np.array(hx(col), float) * a / steps
    np.clip(C, 0, 255, C); return C
def rays(C, x, y, n, col, a=.25, ph=0, w=.5, r0=0): t = (np.arctan2(Y + .5 - y, XX + .5 - x) / 6.2832 * n + ph) % 1; return fill(C, (t < w) & (np.hypot(XX - x, Y - y) > r0), col, a)
def hill(C, base, amp, col, seed=0, lit=None):
    x = np.arange(N); h = base + amp * (np.sin(x * .11 + seed) * .6 + np.sin(x * .23 + seed * 2.7) * .3 + np.sin(x * .53 + seed * 1.3) * .12); m = Y >= h[None]; fill(C, m, col)
    if lit: fill(C, m & (Y < h[None] + 1.2), lit)
    return C
def seg(C, p, q, col, w=1, w2=None, a=1.0):                       # 굵기가 변하는 선
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.dot(d, d); t = np.clip(((XX + .5 - p[0]) * d[0] + (Y + .5 - p[1]) * d[1]) / max(L, 1e-6), 0, 1); e = np.hypot(XX + .5 - p[0] - t * d[0], Y + .5 - p[1] - t * d[1]); return fill(C, e < (w + ((w if w2 is None else w2) - w) * t) / 2 + .12, col, a)
def trail(C, p, q, w=5, cols='#7c2f1c #dd5a20 #ffb03a #fff0b8'):   # p 꼬리 → q 앞
    K = cols.split()
    for i, c in enumerate(K): f = i / len(K); p2 = np.array(p) * (1 - f * .72) + np.array(q) * f * .72; seg(C, p2, q, c, .4, w * (1 - f * .66))
    return C
def star(C, x, y, r, seed=1, cols='#a5301a #ff8a1f #ffd257 #fffbe6', spikes=9, inner=.40, sq=1): B = np.zeros((N, N, 4), np.uint8); FX.star(B, x, y, r, seed, [(1 - .24 * i, hx(c)) for i, c in enumerate(cols.split())], spikes, inner, sq); return put(C, B)
def puffs(C, L, pal='#7d6f66 #9d9086 #bdb1a3 #ddd3c3 #f3ecdd', out='#3a302c'):  # 연기 덩이: [(x,y,r)…]
    K = P(pal); M = np.zeros((N, N), int) - 1
    for k, (x, y, r) in enumerate(L):
        dx, dy = (XX + .5 - x) / r, (Y + .5 - y) / r; d = np.hypot(dx, dy) + .12 * np.sin(np.arctan2(dy, dx) * 7 + k); m = d < 1; t = np.clip(.62 - (dx * .5 + dy * .62) * .62 + (BD - .5) * .14, 0, .999); M[m] = (t[m] * len(K)).astype(int)
    m = M >= 0; e = np.zeros_like(m); e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]
    if out: fill(C, e & ~m, out)
    C[..., :3][m] = K[M[m]]; C[..., 3][m] = 255; return C
def ringc(C, x, y, r, w, col, a=1.0, brk=None): d = np.hypot(XX + .5 - x, Y + .5 - y); m = np.abs(d - r) < w / 2; m = m if brk is None else m & (((np.arctan2(Y + .5 - y, XX + .5 - x) / 6.2832 * brk[0] + brk[1]) % 1) < brk[2]); return fill(C, m, col, a)
def stars(C, n, seed, y1=26): R = np.random.default_rng(seed); [fill(C, (XX == R.integers(1, 47)) & (Y == R.integers(1, y1)), R.choice(['#f3ead0', '#a9b7d6', '#7d8cb4'])) for _ in range(n)]; return C
def letter(C, s, x, y, col, bg=None, size=11, pad=2):              # 글자 붙이기(의무 표시 '의')
    T = kit.text(s, size); h, w = len(T), len(T[0]); x, y = int(x - w / 2), int(y - h / 2)
    if bg: fill(C, (XX >= x - pad - 1) & (XX < x + w + pad + 1) & (Y >= y - pad) & (Y < y + h + pad) | (XX >= x - pad) & (XX < x + w + pad) & (Y >= y - pad - 1) & (Y < y + h + pad + 1), '#2a1c18'); fill(C, (XX >= x - pad) & (XX < x + w + pad) & (Y >= y - pad) & (Y < y + h + pad), bg)
    for j, r in enumerate(T):
        for i, c in enumerate(r):
            if c == '#' and 0 <= x + i < N and 0 <= y + j < N: C[y + j, x + i, :3] = hx(col); C[y + j, x + i, 3] = 255
    return C
def frame(C): e = (XX == 0) | (XX == 47) | (Y == 0) | (Y == 47); C[..., :3][e] *= .62; e2 = ((XX == 1) | (Y == 1)) & ~e; C[..., :3][e2] = np.clip(C[..., :3][e2] * 1.12 + 10, 0, 255); d = np.maximum(np.abs(XX - 23.5), np.abs(Y - 23.5)) / 23.5; C[..., :3] *= (1 - .16 * np.clip((d + (BD - .5) * .1 - .74) / .26, 0, 1))[..., None]; return C
def vehi(id, s, yaw=35, pitch=20, at=(0, 0), tur=0, gun=None, **k):
    V = veh.LAND[id]; h = V['hull'](); m = h[0] if isinstance(h, tuple) else h
    if V['turret']: t = V['turret'](); m = m + (t[0] if isinstance(t, tuple) else t).rot(tur)
    m = m.warp(lambda A: np.stack([A[:, 0], A[:, 2], A[:, 1]], 1)); return draw(m, s, at, yaw=yaw, pitch=pitch, **k)
def sil(im, col): im = np.asarray(im).copy(); im[..., :3] = hx(col); return im
def man(helm='#525c35', body='#6b5a3a', gun=1):                    # 멀리 보이는 작은 병사 그림자
    return None
R = {}
def ic(*ids):
    def f(fn):
        for i in ids: R[i] = fn
        return fn
    return f
NIGHT, DUSK, DAY, FIELD = '#141a33 #1f2a4c #33416a #5a5f86', '#3b2238 #6f2f38 #b5502f #ec9640 #ffd27a', '#3f6f9c #5f92b8 #8cb6cc #c3d9d6 #ece2bd', '#3c4a2c #56683a #7d8a4a #b0ae66'
# ═════ 지휘 기술: 네모 가득 그린 장면 ═════
@ic('sk_barrage')
def _():
    C = new(DUSK, 0, 34); hill(C, 33, 3, '#5b3230', 1, '#8a4a35'); hill(C, 39, 2, '#3a2426', 4)
    for x, y, s in ((38, 3, .9), (21, 1, .7)): trail(C, (x + 17, y - 17), (x + 1, y + 3), 6, '#a5301a #f07a26 #ffd257'); put(C, draw(O.artyshell(), s * .62, (x - 27, 17 - y), roll=139))
    glow(C, 17, 36, 26, '#ff9a3a', .8); star(C, 17, 35, 20, 5, spikes=11, inner=.46); puffs(C, [(6, 44, 6), (29, 44, 6), (18, 47, 7), (38, 46, 5)], '#4a3128 #6d4a38 #97694c #c39468 #e9c795'); [seg(C, (17, 33), (17 + 24 * np.cos(a), 33 - 22 * np.sin(a)), '#3a2426', 1, 2) for a in (.5, 1.2, 1.9, 2.7)]; return frame(C)
@ic('sk_airstrike')
def _():
    C = new(DAY, 0, 47); puffs(C, [(4, 40, 6), (12, 43, 7), (22, 45, 6), (43, 9, 5), (37, 11, 4)], '#c7d3d2 #dfe6df #f3f3e6 #fffdf2', None); im = turned('f51', .56, 140, 32, (2, -4))
    for x, y in ((9, 30), (20, 36)): trail(C, (x + 13, y - 13), (x, y), 5); put(C, draw(O.rocketp(), .26, (x - 25, 23 - y), roll=-138))
    put(C, im); return frame(C)
def turned(id, s, yaw, pitch=30, at=(0, 0), roll=0): m = veh.LAND[id]['hull'](); m = m.warp(lambda A: np.stack([A[:, 0], A[:, 2], A[:, 1]], 1)); return draw(m, s, at, yaw=yaw, pitch=pitch, roll=roll)
@ic('sk_charge')
def _():
    C = new('#3d1518 #6e1f1c #a83524 #df6a33 #ffb75a', 47, 0); rays(C, 37, 8, 11, '#ffd98a', .22, .1); put(C, draw(O.garand(1, sling=0), .60, (-5, -5), roll=43)); star(C, 37, 8, 9, 3, '#ffb03a #ffe59a #ffffff', 4, .2); [seg(C, p, q, '#ffe9b0', .5, 1.6, .85) for p, q in (((2, 21), (17, 7)), ((29, 46), (43, 31)), ((6, 10), (13, 3)))]; return frame(C)
@ic('sk_rally')
def _():
    C = new('#5d3d17 #8f6220 #c8932f #edc659 #fff0b2', 47, 0); rays(C, 24, 25, 12, '#fff3bd', .42, .2); [ringc(C, 32, 15, r, 2, '#fff8de', .9, (4, .62, .30)) for r in (13, 18, 23)]; put(C, draw(O.whistle(), .98, (-2, -3), yaw=-16, pitch=10, roll=12)); return frame(C)
@ic('sk_aid')
def _():
    C = new('#17332a #245341 #3b7a58 #6dab74 #bfdc9a', 47, 0); rays(C, 24, 27, 10, '#e2f2b8', .2, .3); [ringc(C, 24, 27, r, 1.4, '#dff3b4', .55) for r in (20, 25)]; put(C, draw(O.bag('khaki'), .86, (0, -1), yaw=-16, pitch=10)); letter(C, '의', 25, 32, '#b8322a', '#f7f0dc'); [plus(C, x, y) for x, y in ((6, 11), (42, 9), (41, 40))]; return frame(C)
def plus(C, x, y): return star(C, x, y, 4.5, 2, '#8fd48a #f4ffd8', 4, .25)        # 반짝임(십자 표식 아님: 마름모 별)
@ic('sk_fortify')
def _():
    C = new('#6d5a3a #94794a #c1a365 #e6cd8d', 47, 0); hill(C, 34, 1.5, '#6b4a33', 2, '#916a48'); put(C, draw(O.shovel(), .66, (6, 4), roll=-62)); put(C, draw(O.bags(), .80, (-1, -9), pitch=20)); [fill(C, np.hypot(XX - x, Y - y) < r, '#4a3022') for x, y, r in ((40, 22, 1.6), (36, 17, 1.2), (43, 28, 1.3), (30, 14, 1))]; return frame(C)
@ic('sk_flare')
def _():
    C = new(NIGHT, 0, 40); stars(C, 22, 4, 20); glow(C, 25, 25, 27, '#8a7440', 1.15, 6); hill(C, 38, 2.6, '#1f2440', 3, '#6d6a62'); hill(C, 43, 1.6, '#12142a', 1, '#3c3d50'); put(C, draw(O.chute(), .62, (1, 11), pitch=16)); rays(C, 25, 27, 9, '#fff4c4', .16, .2, .4, 7); star(C, 25, 28, 12, 7, '#e0a43c #ffe48a #ffffff', 8, .34); return frame(C)
def jige():                                                       # 지게: 두 새고자리, 세장, 등태, 작대기 위의 짐
    o = [tube([(s * 13, -26, 0), (s * 9, 6, 0), (s * 6, 30, 0)], [2.6, 2.4, 2], 8, 'stockw', ln=2) for s in (-1, 1)] + [tube([(s * 11.4, -9, 0), (s * 11, -11, 16), (s * 10.6, -6, 24)], [2.2, 2, 1.6], 7, 'stockw', ln=2) for s in (-1, 1)] + [box(21 - i * 3, 2.4, 2.6, (0, y, -1.3), 'stockd', ln=2) for i, y in enumerate((-16, -2, 12, 24))]
    return join(o + [O.crate(27, 15, 17).move(0, -1, 3), O.ammobox().scale(.68).move(0, 15, 4), tube([(-12, 26, 8), (0, 26, 20), (12, 26, 8)], 1, 6, 'rope')])
@ic('sk_resupply')
def _():
    C = new('#33482c #4d6a38 #789046 #b4b763 #ecdf9b', 47, 0); rays(C, 24, 20, 10, '#fff2b8', .2, .1); hill(C, 41, 1.6, '#4a3a24', 3, '#7a5f38'); put(C, draw(jige(), .74, (-1, -1), yaw=-26, pitch=12)); [put(C, draw(O.round_(), .36, (x, y), roll=r)) for x, y, r in ((16, -16, -20), (19, -12, 24))]; return frame(C)
@ic('sk_smoke')
def _():
    C = new('#2f3b45 #465763 #66798a', 0, 47); puffs(C, [(8, 20, 9), (24, 12, 11), (39, 17, 10), (44, 30, 8), (15, 31, 9), (31, 26, 11), (5, 35, 7)], '#7b8691 #9aa5ad #bcc5c8 #dbe0dd #f6f6ee', '#36424c'); hill(C, 43, 1, '#2c3426', 1, '#56613a'); put(C, draw(join([cyl(7, 24, (0, 0, 0), 'y', 18, mat='gunl', cap='gunm', ln=2), cyl(7.3, 5, (0, 9, 0), 'y', 18, mat='olive', ln=2), cyl(3, 4, (0, 24, 0), 'y', 10, mat='gunm', ln=2), tube([(2, 27, 0), (10, 25, 0), (11, 8, 0)], 1.5, 6, 'gunl', ln=2)]), .84, (5, -11), roll=-62)); puffs(C, [(16, 32, 5), (10, 27, 6)], '#aab3b8 #cbd2d1 #e8ebe5 #ffffff', None); return frame(C)
@ic('sk_atvolley')
def _():
    C = new(DUSK, 0, 40); hill(C, 34, 2, '#4c2b2e', 2, '#81463a'); put(C, vehi('t34', .34, 205, 16, (13, 8)), tint=hx('#2c1c26')); put(C, vehi('t34', .34, 205, 16, (13, 8)), a=.55); [(trail(C, (4 + 6 * i, 47 - 3 * i), (25 + 7 * i, 24 - 5 * i), 5 - i), put(C, draw(O.rocketp(), .34 - .04 * i, (3 + 7 * i, 3 + 5 * i), roll=46))) for i in range(2)]; star(C, 40, 13, 10, 6, spikes=9); put(C, draw(O.bazooka(), .60, (-20, -20), roll=44)); return frame(C)
@ic('sk_tank')
def _():
    C = new('#53402a #8a6a3c #c79e58 #efd08c', 47, 0); rays(C, 24, 26, 12, '#fff0c0', .22, .2); hill(C, 38, 1.4, '#4c3a24', 3, '#7e6238'); puffs(C, [(4, 41, 6), (44, 41, 6), (12, 44, 5), (37, 45, 5)], '#6e5636 #937547 #b99a62 #dcc48c', None); put(C, vehi('m4a3e8', .56, 58, 16, (0, -1))); return frame(C)
@ic('sk_mortarfire')
def _():
    C = new('#24303c #3d5058 #6f7d68 #b2a468 #ecd592', 0, 47); hill(C, 40, 1.4, '#3a3a24', 2, '#66623a'); im = draw(O.mortar(), .72, (-3, -5), yaw=-24, pitch=14); star(C, 32, 8, 14, 4, spikes=9); put(C, im); glow(C, 32, 9, 13, '#ff9a3a', .5); [(trail(C, (x - 5, y + 9), (x, y), 3, '#c9b68c #fff2c8'), put(C, draw(O.shell(), .34, (x - 24, 24 - y + 1), roll=-20))) for x, y in ((41, 14), (12, 9))]; return frame(C)
@ic('sk_naval')
def _():
    C = new('#263a55 #4b6b86 #8fa5a2 #e2c98d', 0, 30); fill(C, Y >= 31, '#1f4560'); [fill(C, (Y == y) & (((XX + s) % 13) < w), '#5d94a9') for y, s, w in ((33, 2, 5), (36, 8, 7), (40, 1, 6), (44, 6, 8))]
    m = join([X([(-46, -4), (30, -4), (44, 9), (-46, 7)], -13, 13, 'navy', ln=2), box(26, 18, 22, (-24, 16, -11), 'navy', ln=2), box(16, 12, 16, (-26, 30, -8), 'navy', ln=2), rod(0, 0.1, 0, .1, 'navy'), cyl(1.4, 26, (-26, 40, 0), 'y', 6, mat='gunl'), box(18, 11, 17, (6, 13, -8.5), 'navy', ln=2, taper=(.8, .9)), rod(14, 42, 16, 2.2, 'gunl', -3.6), rod(14, 42, 16, 2.2, 'gunl', 3.6), box(16, 9, 5, (-24, 32, 6), 'glassv', ln=2)]); star(C, 42, 13, 14, 5, spikes=9); put(C, draw(m, .52, (-4, -2), yaw=-26, pitch=14)); glow(C, 41, 13, 14, '#ff9a3a', .5); fill(C, (Y > 37) & (np.abs(XX - 21) < 21 - (Y - 37) * .8) & ((XX + Y * 3) % 5 < 2), '#cfe6e4'); return frame(C)
@ic('sk_snipe')
def _():
    C = new('#0b0c10 #14161c', 0, 47); m = np.hypot(XX + .5 - 24, Y + .5 - 24) < 20.5; S = new('#8aa3a0 #b4c0a4 #dccf9c', 6, 30); hill(S, 27, 2, '#5d6a42', 2, '#87935a'); hill(S, 35, 1.4, '#434f30', 4, '#6b7845'); put(S, draw(O.helmet('fur', strap=0), .30, (0, 0), pitch=10)); fill(S, (np.abs(XX - 23.5) < 5) & (Y > 26) & (Y < 34), '#7a6a44'); C[m] = S[m]; fill(C, m & ((np.abs(XX + .5 - 24) < .6) | (np.abs(Y + .5 - 24) < .6)) & (np.hypot(XX + .5 - 24, Y + .5 - 24) > 3.4), '#1a120f'); fill(C, m & ((np.abs(XX + .5 - 24) < 1.6) | (np.abs(Y + .5 - 24) < 1.6)) & (np.hypot(XX + .5 - 24, Y + .5 - 24) > 12), '#1a120f'); fill(C, np.hypot(XX + .5 - 24, Y + .5 - 24) < 1.6, '#e8452c'); ringc(C, 24, 24, 21, 1.6, '#4b5560'); ringc(C, 24, 24, 19.6, 1, '#1a120f', .5); fill(C, m & (XX + Y < 25) & (XX + Y > 21), '#ffffff', .28); return frame(C)
@ic('sk_paradrop')
def _():
    C = new(DAY, 0, 47); puffs(C, [(42, 38, 6), (34, 42, 7), (24, 45, 6)], '#c7d3d2 #dfe6df #f3f3e6 #fffdf2', None); put(C, turned('c47', .20, 155, 30, (12, 16))); put(C, draw(O.chute(), .46, (-15, 6), pitch=14)); put(C, draw(O.crate(), .24, (-15, -5), yaw=-28, pitch=20)); put(C, draw(O.chute('redc'), .78, (3, 2), pitch=14)); put(C, draw(O.crate(), .48, (3, -17), yaw=-28, pitch=20)); return frame(C)
@ic('sk_grenade')
def _():
    C = new('#3a1c1c #742c20 #bf5a2c #f3a850', 47, 0); star(C, 11, 38, 15, 5, spikes=10); [ringc(C, 9, 50, r, 2.2, '#ffe2a0', .75, (5, .52, .17)) for r in (31, 38, 45)]; put(C, draw(O.grenade(), 1.12, (5, 1), roll=-24)); return frame(C)
@ic('sk_focus')
def _():
    C = new('#1e2a22 #324433 #566a44 #8c9555', 0, 47); hill(C, 37, 1.6, '#2a3022', 2, '#555f38'); [trail(C, p, (31, 19), 3.4, '#c9661f #ffc44a #fff7cf') for p in ((1, 45), (14, 47), (-2, 30))]; ringc(C, 31, 19, 12, 2, '#e8452c'); ringc(C, 31, 19, 6, 1.4, '#ffd9a0'); fill(C, ((np.abs(XX + .5 - 31) < 1) | (np.abs(Y + .5 - 19) < 1)) & (np.hypot(XX + .5 - 31, Y + .5 - 19) > 9) & (np.hypot(XX + .5 - 31, Y + .5 - 19) < 16), '#e8452c'); star(C, 31, 19, 7, 2, '#ff8a1f #ffe59a #ffffff', 8, .36); return frame(C)
@ic('sk_mine')
def _():
    C = new('#2c1d16 #4a3022 #6b4a33 #8f6a47', 47, 0); glow(C, 24, 20, 20, '#8a2c18', 1.0); fill(C, np.hypot((XX + .5 - 24) / 21, (Y + .5 - 30) / 11) < 1, '#2a1a14'); put(C, draw(O.mine(), .80, (0, -4), pitch=36, yaw=20)); fill(C, (np.hypot((XX + .5 - 24) / 23, (Y + .5 - 32) / 13) > .92 + BD * .1) & (Y > 33), '#7a5439'); [fill(C, np.hypot(XX - x, Y - y) < r, '#a27a52') for x, y, r in ((7, 40, 1.6), (40, 42, 2), (22, 45, 1.4), (33, 44, 1.1))]; ringc(C, 24, 14, 11, 1.4, '#ff8a4a', .8, (2, .55, .4)); ringc(C, 24, 14, 15.5, 1.4, '#ff8a4a', .5, (2, .57, .36)); return frame(C)
@ic('sk_stim')
def _():
    C = new('#1c3a38 #2f625a #56967c #a4cf9d', 47, 0); [ringc(C, 24, 24, r, 1.6, '#e7f8c8', a) for r, a in ((22, .55), (28, .35))]; put(C, draw(O.bandage(), 1.04, (0, -1), yaw=-24, pitch=14)); letter(C, '의', 37, 13, '#b8322a', '#f7f0dc', 9, 2); [plus(C, x, y) for x, y in ((7, 9), (41, 39))]; return frame(C)
@ic('sk_suppress')
def _():
    C = new('#2b2118 #5a3f22 #a4702e #eab650', 47, 0); [seg(C, (30, 21), (49, y), '#ffe59a', .8, 1.6) for y in (2, 9, 17, 26, 34)]; star(C, 35, 19, 13, 3, spikes=8); put(C, draw(O.m1919(), .66, (-11, -5), yaw=-34, pitch=14)); return frame(C)
@ic('sk_salvo')
def _():
    C = new('#24303c #44545a #86876a #dcc37c', 0, 47); [(trail(C, (x + 4, y + 17), (x, y), 4, '#a5633a #f0a04a #fff0b8'), put(C, draw(O.shell(), .66, (x - 24, 24 - y - 1), roll=12))) for x, y in ((9, 19), (24, 11), (39, 19))]; puffs(C, [(8, 42, 7), (24, 44, 8), (40, 42, 7)], '#7d6f66 #9d9086 #bdb1a3 #ddd3c3', None); return frame(C)
@ic('sk_rocket')
def _(): C = new('#1f2636 #3a3f55 #7a5a55 #d98a4a', 0, 47); puffs(C, [(3, 45, 8), (11, 44, 6), (4, 34, 5)], '#8a6a58 #b48d70 #dcbf98', None); trail(C, (2, 47), (22, 27), 13); put(C, draw(O.rocketp(), .82, (8, 8), roll=45)); return frame(C)
@ic('sk_rush')
def _(): C = new('#4a3a20 #7c6432 #b99c50 #ead68e', 47, 0); [seg(C, (-2, y), (x, y), '#fff3c4', .6, 2, .9) for y, x in ((8, 16), (15, 9), (22, 12), (30, 8))]; hill(C, 41, 1, '#5b4327', 3, '#8a6a3c'); puffs(C, [(5, 42, 6), (13, 45, 5)], '#8a6d45 #ad8d5c #d0b27c #ecd6a4', None); put(C, draw(O.boots(), .98, (5, -1), yaw=-14, pitch=10, roll=-14)); return frame(C)
@ic('sk_aimed')
def _(): C = new('#9db4b0 #c5caa6 #ead9a2', 0, 28); hill(C, 26, 2, '#6b7a49', 2, '#93a05c'); hill(C, 33, 1.5, '#4c5a34', 4, '#718046'); put(C, draw(O.helmet('fur', strap=0), .26, (0, 3), pitch=10)); ringc(C, 24, 24, 21, 7, '#1d2026'); ringc(C, 24, 24, 18, 1.4, '#565f69', 1); ringc(C, 24, 24, 24, 1.2, '#3a4048', 1); fill(C, (np.abs(XX + .5 - 24) < 2.2) & (Y > 25), '#22252b'); fill(C, (np.abs(XX + .5 - 23) < .7) & (Y > 26), '#646d76'); fill(C, (np.abs(np.abs(XX + .5 - 24) - 8.5) < 1.6) & (Y > 29) & (Y < 43), '#22252b'); fill(C, (np.abs(XX + .5 - 24) < 10) & (Y > 39) & (Y < 44), '#22252b'); star(C, 24, 24, 5, 2, '#ff8a4a #ffe9c0', 4, .24); return frame(C)
# ═════ 전투 방식: 장면 ═════
def tgflag(s=.56, at=(6, 9), roll=0, base=None, w=34, h=23):         # 태극기(아주 작게): 흰 바탕, 태극, 네 귀의 괘
    C = put(clear() if base is None else base, draw(O.flag('whit', w, h), s, at, roll=roll)); m = (C[..., :3].min(2) > 150) & (C[..., 3] > 0)
    if base is not None: B = put(clear(), draw(O.flag('whit', w, h), s, at, roll=roll)); m = (B[..., :3].min(2) > 105) & (B[..., 3] > 0) & (np.ptp(B[..., :3], axis=2) < 40)
    else: m = (C[..., :3].min(2) > 105) & (C[..., 3] > 0) & (np.ptp(C[..., :3], axis=2) < 40)
    ys, xs = np.nonzero(m); cx, cy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2; r = (ys.max() - ys.min()) * .27; dx, dy = XX + .5 - cx, Y + .5 - cy; d = np.hypot(dx, dy) < r; up = dy < np.where(dx < 0, -.12, .12) * r * np.sin(np.abs(dx) / r * 3.1) * 3; fill(C, d & up, '#d23a30'); fill(C, d & ~up, '#2f5aa8')
    W, H = (xs.max() - xs.min()) * .36, (ys.max() - ys.min()) * .33; [fill(C, m & (np.abs(XX + .5 - cx - a * W) + np.abs(Y + .5 - cy - b * H) < max(1.2, r * .42)), '#2a2a30') for a in (-1, 1) for b in (-1, 1)]; return C
@ic('m_hold')
def _(): C = new(DUSK, 0, 40); hill(C, 30, 2, '#6b3a32', 2, '#9c5b40'); put(C, draw(O.helmet(), .62, (-9, 3), yaw=8, pitch=6)); put(C, draw(O.helmet(), .62, (11, 1), yaw=-14, pitch=6)); put(C, draw(O.bags(), .86, (0, -11), pitch=20)); return frame(C)
@ic('m_capture')
def _(): C = new(DAY, 0, 40); C = fill(C, Y >= 14 + np.abs(XX - 21) * .62 + 1.3 * np.sin(XX * .7), '#55682f'); fill(C, (Y >= 14 + np.abs(XX - 21) * .62 + 1.3 * np.sin(XX * .7)) & (XX > 21 + (Y - 14) * .35), '#3d4d26'); [seg(C, p, q, '#a48a55', 2) for p, q in (((14, 46), (24, 38)), ((24, 38), (17, 31)), ((17, 31), (22, 24)))]; tgflag(.58, (7, 8), 0, C); return frame(C)
@ic('m_cross')
def _(): C = new('#c9b577 #8c9a5a', 0, 9); fill(C, Y >= 9, '#2f6a86'); fill(C, (Y >= 9) & (Y < 11), '#d8ebe6'); [fill(C, (Y == y) & (((XX + s) % 15) < w), '#7db4c2') for y, s, w in ((15, 2, 6), (20, 9, 7), (27, 4, 5), (34, 11, 7), (41, 3, 8), (45, 8, 5))]; put(C, vehi('rubber_boat', .72, 62, 38, (0, -1))); [seg(C, p, q, '#e8f6f2', 1.4, .5) for p, q in (((9, 33), (3, 42)), ((35, 40), (40, 47)))]; return frame(C)
@ic('m_breakout')
def _():
    C = new('#2f2a30 #54464a #8b7062 #cfae86', 47, 0); ringc(C, 21, 26, 17, 4, '#7a2a22'); ringc(C, 21, 26, 17, 1.6, '#c8442f'); fill(C, (XX > 22) & (Y < 26) & (np.abs((XX - 22) + (Y - 25)) < 9), C[24, 24, :3])
    a = [(4, -4), (19, -4), (19, -12), (36, 0), (19, 12), (19, 4), (4, 4)]; put(C, draw(X(a, 0, 6, 'gold', ln=2), .96, (5, 5), roll=42)); return frame(C)
@ic('m_escort')
def _(): C = new('#7f9aa8 #b8c2a8 #e6d59c', 0, 30); hill(C, 26, 2.4, '#7c8650', 2, '#a2a865'); hill(C, 38, 1, '#8d7448', 4, '#b69a62'); put(C, vehi('ox_cart', .44, 158, 18, (0, -3))); return frame(C)
@ic('m_boss')
def _(): C = new('#1d0f14 #4b1519 #93261e #df5a2c', 0, 47); rays(C, 24, 24, 12, '#ff8a4a', .16, .2); puffs(C, [(4, 43, 6), (44, 43, 6), (14, 46, 6), (34, 46, 6)], '#3a1c1a #5c2a22 #8a4430', None); put(C, vehi('t34', .60, 66, 13, (0, -1), light=.94)); glow(C, 24, 26, 18, '#5c1608', .5); return frame(C)
@ic('m_night')
def _(): C = new(NIGHT, 0, 42); stars(C, 30, 9, 28); m = np.hypot(XX - 33, Y - 14) < 10; glow(C, 33, 14, 19, '#5a5f86', .7); fill(C, m, '#f3e3ae'); fill(C, m & (np.hypot(XX - 37.5, Y - 11) < 9), '#26305a'); fill(C, m & (np.hypot(XX - 30, Y - 17) < 2), '#cdb878'); hill(C, 34, 2.4, '#1b2140', 2, '#3a4570'); hill(C, 40, 1.4, '#0f1226', 5, '#28305a'); [put(C, sil(draw(O.helmet(strap=0), .3, (x, y), pitch=8), '#0b0d1c')) for x, y in ((-14, -13), (-4, -14), (7, -13.5))]; [seg(C, (24 + x + 3, 37 - 0), (24 + x + 9, 29), '#0b0d1c', 1) for x in (-14, -4, 7)]; return frame(C)
@ic('m_sea')
def _():
    C = new('#3f6f9c #86aec4 #e2dcb8', 0, 26); fill(C, Y >= 27, '#205070'); [fill(C, (Y == y) & (((XX + s) % 14) < w), '#6ea9bb') for y, s, w in ((29, 1, 5), (33, 8, 7), (38, 3, 6), (43, 9, 8))]; puffs(C, [(39, 9, 5), (33, 11, 4)], '#c7d3d2 #dfe6df #fffdf2', None); put(C, vehi('lst', .19, 24, 14, (-1, 1))); fill(C, (Y > 32) & (Y < 36) & (XX > 4) & (XX < 44) & ((XX * 3 + Y * 5) % 7 < 3), '#e6f4f0'); return frame(C)
@ic('m_peace')
def _():                                                       # 정전: 철모에 핀 꽃
    C = new('#e9b978 #f3d494 #cfe0bd #8fc0c0', 40, 0); rays(C, 24, 20, 12, '#fff6d0', .3, .3); hill(C, 36, 1.8, '#6f8a48', 2, '#9db866'); im = draw(turn(O.helmet(), 0, 0, 180), .88, (0, -9), pitch=-8); [seg(C, (24 + x * .3, 33), (24 + x, y), '#3f6a35', 1.6) for x, y in ((-8, 16), (0, 11), (9, 17))]; [flower(C, 24 + x, y, c) for x, y, c in ((-8, 15, '#ffffff'), (0, 10, '#ffd9e2'), (9, 16, '#fff2c0'))]; put(C, im); return frame(C)
def flower(C, x, y, c): [fill(C, np.hypot(XX + .5 - x - 3 * np.cos(a), Y + .5 - y - 3 * np.sin(a)) < 2.9, '#7a4a3a') for a in np.arange(5) / 5 * 6.2832 - 1.57]; [fill(C, np.hypot(XX + .5 - x - 3 * np.cos(a), Y + .5 - y - 3 * np.sin(a)) < 2.1, c) for a in np.arange(5) / 5 * 6.2832 - 1.57]; return fill(C, np.hypot(XX + .5 - x, Y + .5 - y) < 1.6, '#e6a02e')
# ═════ 물건: 배경 없는 그림 ═════
def thing(m, s, at=(0, 0), **k): return lambda: put(clear(), draw(m() if callable(m) else m, s, at, **({'fit': 45} | k)))
def two(*fs):
    def f():
        C = clear()
        for g in fs: put(C, g())
        return C
    return f
R.update(t_rifle=thing(lambda: O.garand(1), .46, roll=36), t_bar=thing(O.bar, .46, roll=30, yaw=-14), t_mg=thing(O.m1919, .52, yaw=-24, pitch=14), t_mortar=thing(O.mortar, .60, yaw=-24, pitch=16), t_at=thing(O.bazooka, .49, roll=32, yaw=-10), t_sniper=thing(lambda: O.garand(0, 1), .52, roll=32), t_scout=thing(O.binoc, .86, yaw=20, pitch=-24), t_radio=thing(O.radio, .72, yaw=-24, pitch=12), t_officer=thing(O.mapcase, .86, yaw=-14, pitch=-14),
         t_engineer=two(thing(O.pick, .55, roll=52), thing(O.shovel, .5, roll=132)), t_tank=lambda: put(clear(), vehi('m4a3e8', .50, 28, 24, fit=46)), eq_rifle=thing(lambda: O.garand(0), .56, roll=34), eq_helmet=thing(O.helmet, .98, yaw=10, pitch=8), eq_boots=thing(O.boots, .86, yaw=-14, pitch=12), eq_coat=thing(O.coat, .82, yaw=-8), eq_radio=thing(O.radio, .72, yaw=-24, pitch=12),
         res_supply=thing(O.crate, .86, yaw=-32, pitch=24), res_train=thing(O.book, .94, yaw=-20, pitch=12, roll=-8), res_food=thing(O.riceball, 1.08, pitch=8), res_ammo=thing(O.ammobox, .94, yaw=-30, pitch=22), e_rifle=thing(O.mosin, .43, roll=36), e_smg=thing(O.ppsh, .50, roll=30), e_mg=thing(O.dp28, .48, roll=22, yaw=-10, pitch=16), e_mortar=thing(lambda: O.mortar('gunl'), .60, yaw=-24, pitch=16), e_bugler=thing(O.bugle, .62, roll=24), e_tank=lambda: put(clear(), vehi('t34', .50, 28, 24, fit=46)), e_at=lambda: put(clear(), vehi('gun76_nk', .56, 24, 24, fit=46)),
         ui_defend=two(thing(O.helmet, .84, (0, 7), yaw=8, pitch=6), thing(O.bags, .74, (0, -11), pitch=20)), ui_attack=two(thing(lambda: O.garand(1, sling=0), .47, roll=48), thing(lambda: O.garand(1, sling=0), .47, yaw=180, roll=-48)), ui_automove=thing(O.boots, .92, yaw=-14, pitch=12, roll=-10), ui_gear=thing(O.gear, 1.05, yaw=-14, pitch=10), ui_log=thing(O.radio, .72, yaw=-24, pitch=12), stat_range=thing(lambda: O.garand(0, 1), .52, roll=32), stat_sight=thing(O.binoc, .86, yaw=20, pitch=-24), stat_atk=two(thing(O.round_, .80, (-9, 0), roll=-14), thing(O.round_, .80, (1, 2), roll=-14), thing(O.round_, .80, (11, 0), roll=-14)), stat_def=thing(O.helmet, .98, yaw=10, pitch=8), stat_speed=thing(O.boots, .92, yaw=-14, pitch=12, roll=-10), stat_morale=lambda: tgflag(.76, (0, 0), -6), stat_level=thing(O.chev, .98), stat_star=thing(O.star5, 1.08), stat_star0=thing(lambda: O.star5(20, 'gunm'), 1.08), compass=thing(O.compass, .98, pitch=-24, yaw=-10), bugle=thing(O.bugle, .62, roll=24), whistle=thing(O.whistle, .96, yaw=-16, pitch=10, roll=8), grenade=thing(O.grenade, 1.0, roll=-16), mine=thing(O.mine, .72, pitch=36, yaw=20), sandbag=thing(O.bags, .74, pitch=22), bandage=thing(O.bandage, .98, yaw=-24, pitch=14), parachute=thing(O.chute, .86, pitch=14), cutters=thing(O.cutters, .62, roll=40), shell=thing(O.artyshell, .95, roll=-35), rocket=thing(O.rocketp, .84, roll=35), up=thing(O.arrow, .98, yaw=-14, pitch=10))
R['st_defend'], R['st_attack'] = R['ui_defend'], R['ui_attack']
@ic('t_medic')
def _(): C = put(clear(), draw(O.bag(), .84, yaw=-16, pitch=10)); return letter(C, '의', 25, 32, '#b8322a', '#f7f0dc')
@ic('e_officer')
def _(): return put(put(clear(), draw(O.mapcase(), .74, (-6, 4), yaw=-14, pitch=-14)), draw(O.whistle(), .52, (11, -11), yaw=-16, pitch=10, roll=8))
@ic('e_grenadier')
def _(): C = clear(); [put(C, draw(O.stickg(), .72, (x, y), roll=r)) for x, y, r in ((-6, 0, 62), (6, 0, 118), (0, 2, 90))]; return C
@ic('ui_autoskill')
def _(): return star(clear(), 24, 24, 22, 4, '#2a1c18 #c9831f #ffd257 #fffbe6', 8, .42)
@ic('ui_drag')
def _(): C = clear(); [fill(C, (((np.abs(XX - 20) == 17) & (np.abs(Y - 20) <= 17)) | ((np.abs(Y - 20) == 17) & (np.abs(XX - 20) <= 17))) & (((XX + Y) // 4) % 2 == k), c) for k, c in ((0, '#fff3cf'), (1, '#2a1c18'))]; put(C, draw(X([(0, 0), (0, -24), (6, -18), (10, -27), (14, -25), (10, -17), (18, -17)], 0, 3, 'whit', ln=2), .92, (11, -10))); return C
@ic('ui_speed')
def _(): return put(put(clear(), draw(X([(-11, -13), (-11, 13), (9, 0)], 0, 5, 'gold', ln=2), 1.2, (-9, 0), yaw=-10)), draw(X([(-11, -13), (-11, 13), (9, 0)], 0, 5, 'gold', ln=2), 1.2, (10, 0), yaw=-10))
@ic('ui_pause')
def _(): return put(put(clear(), draw(box(10, 30, 5, (0, 0, 0), 'whit', ln=2), 1, (-9, 0), yaw=-12, pitch=8)), draw(box(10, 30, 5, (0, 0, 0), 'whit', ln=2), 1, (9, 0), yaw=-12, pitch=8))
@ic('ui_camlock')
def _(): return put(clear(), draw(join([box(30, 20, 14, (0, 0, 0), 'olive', ln=2), cyl(8, 8, (0, 0, 14), 'z', 18, mat='gunm', cap='gunl', ln=2), cyl(5.4, .8, (0, 0, 22), 'z', 16, mat='glas', cap='glas', ln=0), cyl(8, 5, (-8, 17, 4), 'z', 18, mat='gunm', cap='gunl', ln=2), cyl(6.4, 5, (8, 16, 4), 'z', 18, mat='gunm', cap='gunl', ln=2)]), .9, yaw=-24, pitch=14))
def dots(L, c='olive'):
    def f(): C = clear(); [put(C, draw(O.helmet(c, strap=0), .235, (x, y), pitch=30)) for x, y in sorted(L, key=lambda p: -p[1])]; return C
    return f
R.update(fm_line=dots([(x, y) for x in (-17, -8.5, 0, 8.5, 17) for y in (5, -5)]), fm_wedge=dots([(0, 14), (-6, 4), (6, 4), (-12, -6), (0, -5), (12, -6), (-18, -16), (-6, -15), (6, -15), (18, -16)]), fm_column=dots([(x, y) for x in (-5, 5) for y in (17, 8.5, 0, -8.5, -17)]), fm_loose=dots([(-16, 14), (1, 16), (16, 11), (-7, 3), (9, 1), (-17, -7), (0, -11), (17, -11), (-9, -18)]), fm_circle=dots([(17 * np.cos(a), 15 * np.sin(a)) for a in np.arange(10) / 10 * 6.2832]))
# ═════ 날씨 ═════
CLOUD = [(15, 25, 9), (27, 20, 11), (36, 27, 8), (24, 29, 9)]
def cloud(p='#8d9aa6 #b3bec4 #d5dbd9 #f3f3ea'): return puffs(clear(), CLOUD, p, '#2f3740')
@ic('w_day')
def _(): C = clear(); star(C, 24, 24, 22, 2, '#4a2a10 #e6a02e #ffd257', 12, .62); fill(C, np.hypot(XX + .5 - 24, Y + .5 - 24) < 10, '#ffe98a'); fill(C, np.hypot(XX + .5 - 22, Y + .5 - 21) < 5, '#fffbe6'); return C
@ic('w_cloud')
def _(): return cloud()
@ic('w_rain')
def _(): C = cloud('#5d6976 #7f8b97 #a6b0b8 #cbd2d4'); [seg(C, (x, y), (x - 3, y + 7), '#6fb2d8', 1.8) for x, y in ((14, 38), (23, 40), (32, 37), (40, 38))]; return C
@ic('w_snow')
def _(): C = cloud(); [star(C, x, y, 4.6, 2, '#5f86a8 #ffffff', 6, .4) for x, y in ((12, 41), (24, 43), (36, 41))]; return C
@ic('w_fog')
def _(): C = clear(); [seg(C, (x, y), (x + w, y), '#39434c', 6) for x, y, w in ((10, 14, 26), (6, 23, 30), (14, 32, 28), (9, 41, 22))]; [seg(C, (x, y), (x + w, y), '#c7d0d0', 3.6) for x, y, w in ((10, 14, 26), (6, 23, 30), (14, 32, 28), (9, 41, 22))]; return C
@ic('w_night')
def _(): C = clear(); m = np.hypot(XX - 22, Y - 24) < 18; m2 = np.hypot(XX - 31, Y - 19) < 15; e = np.hypot(XX - 22, Y - 24) < 19.4; fill(C, e & ~(np.hypot(XX - 31, Y - 19) < 13.6), '#2a1c18'); fill(C, m & ~m2, '#f3dc92'); fill(C, m & ~m2 & (XX + Y < 34), '#fff6cf'); star(C, 37, 13, 6, 2, '#ffd257 #ffffff', 4, .3); return C
@ic('w_wind')
def _(): C = clear(); [(seg(C, (5, y), (x, y), '#39434c', 5), seg(C, (5, y), (x, y), '#dfe6e2', 2.6), ringc(C, x, y - 5 * s, 5, 5, '#39434c', 1, (1, .75 if s > 0 else .25, .7)), ringc(C, x, y - 5 * s, 5, 2.6, '#dfe6e2', 1, (1, .75 if s > 0 else .25, .7))) for x, y, s in ((30, 18, 1), (36, 28, 1), (26, 37, -1))]; return C
@ic('w_storm')
def _(): C = cloud('#454d5a #636d7b #8791a0 #b1bac2'); put(C, draw(X([(2, 14), (10, 14), (4, 3), (11, 3), (-6, -17), (-1, -3), (-8, -3)], 0, 4, 'gold', ln=2), .92, (1, -12))); return C
def outline_px(C): return C
def main():
    A = argparse.ArgumentParser(); A.add_argument('-v', default=''); A.add_argument('-n', default=''); A.add_argument('-k', type=int, default=2); a = A.parse_args(); ids = [i for i in R if not a.n or any(q in i for q in a.n.split(','))]; ims = {}
    for i in ids: ims[i] = np.clip(np.round(R[i]()), 0, 255).astype(np.uint8)
    if a.v:
        W = 12 if len(ids) > 12 else 6; K = a.k; B = Image.new('RGBA', (W * 52 * K, -(-len(ids) // W) * 52 * K), (52, 56, 48, 255)); [B.alpha_composite(Image.fromarray(ims[i]).resize((48 * K, 48 * K), 0), (k % W * 52 * K + 2 * K, k // W * 52 * K + 2 * K)) for k, i in enumerate(ids)]; B.save(a.v)
    if not a.n:
        W = 12; H = -(-len(ids) // W) * 48; S = np.zeros((H, W * 48, 4), np.uint8); idx = {'_sheets': {'icons/icons.png': [W * 48, H]}}
        for k, i in enumerate(ids): x, y = k % W * 48, k // W * 48; S[y:y + 48, x:x + 48] = ims[i]; idx[i] = dict(png='icons/icons.png', rect=[x, y, 48, 48])
        S[S[..., 3] == 0] = 0; os.makedirs(OUT, exist_ok=True); im = Image.fromarray(S); im.save(OUT + '/icons.png', optimize=True); json.dump(idx, open(OUT + '/index.json', 'w'), separators=(',', ':')); print(len(ids), '개', os.path.getsize(OUT + '/icons.png') // 1024, 'KB')
if __name__ == '__main__': main()
