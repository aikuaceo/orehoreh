# 효과 장면들 → g1/assets/fx/*.png + index.json     python -I fx_make.py [-n 이름,이름] [-v 미리보기.png]
import sys, os, json, argparse; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np; from PIL import Image; from concurrent.futures import ProcessPoolExecutor
from fxsim import *
OUT = os.path.abspath(os.path.join(D, '../../../art/g1world/src/fx')); FX = {}      # 낱장은 여기, 게임에는 merge.py fx 가 모아 놓는다
def fx(id, w, h, ax, ay, n, fps, **k):
    def deco(fn): FX[id] = dict(fn=fn, w=w, h=h, ax=ax, ay=ay, n=n, fps=fps, **k); return fn
    return deco
U = lambda R, a, b: R.uniform(a, b)
# ── 폭발 ── S: 크기 배수
def explosion(S, seed, W, H, ax, ay, n, fps, smoke=SMOKE, ground=DUST, dirt=DIRT, fuel=0, jets=7):
    R = np.random.default_rng(seed); P = []; sq = np.sqrt(S); T = n / fps; L = min(1.15, T)
    for i in range(int(16 + 14 * S)):                      # 불덩이: 바깥으로 터지며 위로
        a = i * 2.4 + U(R, -.5, .5); v = np.sqrt((i + .5) / (16 + 14 * S)) * 235 * S * U(R, .8, 1.15); P.append(Puff(vx=np.cos(a) * v, vy=np.sin(a) * v * .55, z=U(R, 3, 10) * S, vz=U(R, 20, 190) * S, drag=7.2, t0=U(R, 0, .04), life=U(R, .40, .74) * L * (1.25 if fuel else 1), r0=8 * S, r1=U(R, 11, 19) * S, heat=U(R, 1.05, 1.5), cool=U(R, 2.2, 4.4) * (.6 if fuel else 1), p=smoke, s=int(R.integers(99)), ero=U(R, .48, .66), up=20 * sq, bump=.36, fade=.5))
    for i in range(int(13 + 11 * S)):                      # 오르며 흩어지는 연기
        a = i * 2.4; v = U(R, .15, 1) * 150 * S; P.append(Puff(vx=np.cos(a) * v, vy=np.sin(a) * v * .5 - 4, z=U(R, 6, 18) * S, vz=U(R, 40, 300) * S, drag=3.9, t0=U(R, .06, .2), life=U(R, .62, 1.0) * (T - .1), r0=4 * S, r1=U(R, 9, 19) * S, heat=U(R, .3, 1.0), cool=U(R, 3, 6) * (.6 if fuel else 1), p=smoke, s=int(R.integers(99)), ero=U(R, .34, .6), up=30 * sq, wx=14 * S, bump=.42, fade=1))
    for i in range(int(14 + 12 * S)):                      # 땅을 훑는 먼지
        a = i / (14 + 12 * S) * 6.283 + U(R, -.2, .2); v = U(R, .7, 1.12) * 300 * S; P.append(Puff(vx=np.cos(a) * v, vy=np.sin(a) * v, z=2, vz=U(R, 4, 26), drag=5.4, t0=.02, life=U(R, .30, .56) * L, r0=4 * S, r1=U(R, 6, 11) * S, p=ground, s=int(R.integers(99)), ero=.15, bump=.38, fade=1))
    J = []
    for j in range(jets):                                  # 솟는 흙기둥
        a = (j + .5) / jets * 2.7 - 1.35 + U(R, -.17, .17); J.append(dict(a=a, x=U(R, -7, 7) * S + a * 9 * S, L=U(R, .62, 1.08) * 98 * S * (1 - .22 * abs(a)), w=U(R, 3.4, 5.6) * S ** .8, T=U(R, .30, .46) * (.75 + .3 * S), t0=.035 + U(R, 0, .03), p=dirt, s=int(R.integers(99))))
    R.shuffle(J)
    cl = clods(R, int(18 + 22 * S), 170 * S + 30, 400 * sq, r=(.9, 2.2 * sq + .6), p=dirt); sp = clods(R, int(8 + 10 * S), 260 * sq, 300 * sq, r=(.6, 1.0), p=np.array([FIRE[4], FIRE[5], FIRE[6], FIRE[6], FIRE[7], FIRE[7]]), g=420); out = []; light = []
    for f in range(n):
        t = (f + .35) / fps; C = np.zeros((H, W, 4), np.uint8); t2 = t - .5 / fps
        if .05 < t2 < .22: rr_ = (18 + 330 * t2 * (1 - t2 * 1.6)) * S; w = max(1.2, 4.5 * S * (1 - t2 / .2)); ring(C, ax, ay, rr_ * 1.25, w, (255, 244, 214) if t2 < .09 else (222, 196, 160), 255 if t2 < .12 else 150, brk=-.2 if t2 > .05 else 0, seed=seed)
        drawclods(C, cl[::2], t, ax, ay); [jet(C, q, t, ax, ay) for q in J[::2]]; B, HT = draw(P, t, W, H, ax, ay, under=1.0); C = over(C, B); [jet(C, q, t, ax, ay + 5 * S) for q in J[1::2]]; drawclods(C, cl[1::2], t, ax, ay); drawclods(C, sp, t, ax, ay, .03)
        if f == 0: C[:] = 0; star(C, ax, ay - 8 * S, 58 * S, seed, [(1.0, FIRE[4]), (.86, FIRE[5]), (.7, FIRE[6]), (.52, FIRE[7])], 11, .5)
        elif f == 1: star(C, ax, ay - 9 * S, 44 * S, seed + 1, [(1.0, FIRE[6]), (.74, FIRE[7])], 9, .62)
        elif f == 2: star(C, ax, ay - 9 * S, 24 * S, seed + 2, [(1.0, FIRE[7])], 8, .7)
        out.append(C); light.append(round(float(np.clip((HT > .35).sum() / (900 * S * S), 0, 1) if f > 1 else 1), 2))
    return out, light
@fx('explo_s', 96, 100, 48, 70, 16, 22)
def _(d): return explosion(.62, 5, 96, 100, 48, 70, 16, 22)
@fx('explo_m', 160, 164, 80, 116, 20, 20)
def _(d): return explosion(1.05, 11, 160, 164, 80, 116, 20, 20)
@fx('explo_l', 248, 252, 124, 178, 24, 18)
def _(d): return explosion(1.65, 23, 248, 252, 124, 178, 24, 18)
@fx('explo_fuel', 200, 214, 100, 150, 24, 18)
def _(d): return explosion(1.3, 31, 200, 214, 100, 150, 24, 18, smoke=SMOKE_D, fuel=1, jets=2)
@fx('explo_snow', 160, 164, 80, 116, 20, 20)
def _(d): return explosion(1.05, 17, 160, 164, 80, 116, 20, 20, ground=SNOWP, dirt=SNOWP, jets=8)

# ── 총구 불꽃 ── 오른쪽을 본다. 기준점 = 총구
def flame(C, x0, y0, L, W, seed, cols, k=1.0, side=0.0):
    """총구 화염: 둥근 뿌리 + 앞으로 뻗은 혀 여러 갈래(길이와 각도가 제각각)"""
    H, Wd = C.shape[:2]; yy, xx = np.mgrid[0:H, 0:Wd]; dx, dy = xx + .5 - x0, yy + .5 - y0; n = smp(NF[seed % 3], dx * 2.2 + seed * 40, dy * 2.2 + seed * 17); R = np.random.default_rng(seed * 7 + 1); f = 1 - np.hypot(dx - W * .55, dy * 1.08) / (W * .95) + n * .16
    tg = [(0, 1.0, .52), (.20 + R.uniform(0, .1), R.uniform(.5, .74), .34), (-.20 - R.uniform(0, .1), R.uniform(.5, .74), .34)] + ([(.52 + R.uniform(0, .2), side * R.uniform(.6, 1), .26), (-.52 - R.uniform(0, .2), side * R.uniform(.6, 1), .26), (1.05 + R.uniform(0, .25), side * R.uniform(.34, .6), .24), (-1.05 - R.uniform(0, .25), side * R.uniform(.34, .6), .24)] if side else [])
    for a, l, w in tg:
        X = dx * np.cos(a) + dy * np.sin(a); Y = -dx * np.sin(a) + dy * np.cos(a); u = X / (L * l); wd = W * w * np.clip(1 - u, 0, 1) ** .8 * (.55 + 1.3 * np.clip(u, 0, 1) * np.clip(1 - u, 0, 1) * 2) + .25; f = np.maximum(f, np.where((u > 0) & (u < 1), (1 - np.abs(Y + n * 1.1) / wd) * (1 - u * .55) + .12 * (1 - u), -1))
    for th, c in cols: C[f > th + (1 - k)] = list(c) + [255]
FC4 = [(.0, FIRE[3]), (.16, FIRE[4]), (.34, FIRE[5]), (.48, FIRE[6]), (.62, FIRE[7])]
@fx('muzzle_s', 30, 18, 3, 9, 3, 40, additive=1)
def _(d):
    o = []
    for i, (L, W, k) in enumerate(((20, 5.2, 1), (24, 6, .86), (12, 3.6, .62))): C = np.zeros((18, 30, 4), np.uint8); flame(C, 3, 9, L, W, i + 1, FC4, k, .5 if i < 2 else 0); o.append(C)
    return o, [1, .9, .3]
@fx('muzzle_m', 46, 30, 4, 15, 4, 36, additive=1)
def _(d):
    o = []
    for i, (L, W, k) in enumerate(((30, 8.4, 1), (38, 9.4, .92), (28, 8, .7), (14, 5, .5))): C = np.zeros((30, 46, 4), np.uint8); flame(C, 4, 15, L, W, i + 3, FC4, k, .6 if i < 3 else 0); o.append(C)
    return o, [1, 1, .6, .2]
@fx('muzzle_l', 136, 96, 14, 48, 12, 24)
def _(d):
    R = np.random.default_rng(8); P = []
    for i in range(26): k = i / 26; P.append(Puff(x=6 + k * 40, y=0, vx=U(R, 60, 240) * (1 - k * .3), vy=U(R, -60, 60), vz=U(R, -4, 34), z=6, drag=5.4, t0=U(R, .02, .08), life=U(R, .22, .48), r0=5, r1=U(R, 7, 13), heat=U(R, .5, 1.15), cool=U(R, 7, 12), p=SMOKE_W if i % 3 else SMOKE, s=i, ero=.3, up=12, fade=1, bump=.4))
    for s in (-1, 1):
        for i in range(6): P.append(Puff(x=4, vx=U(R, -10, 50), vy=s * U(R, 70, 210), z=5, drag=7, t0=.03, life=U(R, .2, .36), r0=3.6, r1=U(R, 5, 8), heat=.6, cool=12, p=SMOKE_W, s=40 + i, ero=.25, fade=1))
    o = []; lt = []
    for f in range(12):
        t = (f + .3) / 24; C = np.zeros((96, 136, 4), np.uint8); B, HT = draw(P, t, 136, 96, 14, 52); C = over(C, B)
        if f < 4: q = np.zeros_like(C); flame(q, 14, 48, (64, 92, 74, 40)[f], (17, 21, 16, 9)[f], f + 5, FC4, (1, 1, .8, .6)[f], (.62, .66, .5, 0)[f]); C = over(C, q)
        o.append(C); lt.append(round([1, 1, .7, .4, .2, .1][f], 2) if f < 6 else 0)
    return o, lt
def streak(cols):
    """예광탄: 화살처럼 보이지 않게 머리를 뭉툭하게 만들지 않고, 뒤로 갈수록 가늘고 옅은 한 줄로 그린다"""
    C = np.zeros((5, 30, 4), np.uint8)
    for x in range(30):
        k = x / 29; c = cols[3] if k > .82 else cols[2] if k > .56 else cols[1] if k > .3 else cols[0]; C[2, x] = list(c) + [int(12 + 243 * k ** 1.7)]
        if k > .5: C[1, x] = C[3, x] = list(cols[1]) + [int(70 * (k - .5) / .5)]
    C[1, 29] = C[3, 29] = 0; return C
@fx('tracer', 30, 5, 27, 2, 1, 1, additive=1)
def _(d): return [streak([FIRE[4], FIRE[5], FIRE[6], FIRE[7]])]
@fx('tracer_nk', 30, 5, 27, 2, 1, 1, additive=1)
def _(d): return [streak(pal('#1f6b3a #35a34d #7ddc6a #ccf7a0'))]

# ── 맞는 자리 ──
def hit(W, H, ax, ay, n, fps, dirt, dust, seed, S=1.0, njet=4):
    R = np.random.default_rng(seed); J = [dict(a=(j + .5) / njet * 1.8 - .9 + U(R, -.15, .15), x=U(R, -2, 2), L=U(R, .6, 1.1) * 24 * S, w=U(R, 1.6, 2.6) * S, T=U(R, .18, .28), t0=0, p=dirt, s=int(R.integers(99))) for j in range(njet)]; P = [Puff(vx=np.cos(a) * U(R, 20, 60) * S, vy=np.sin(a) * U(R, 14, 40) * S, z=2, vz=U(R, 6, 50) * S, drag=6, t0=.01, life=U(R, .2, .36), r0=1.8 * S, r1=U(R, 3.4, 5.4) * S, p=dust, s=i, ero=.2, fade=1, bump=.4) for i, a in enumerate(np.linspace(0, 6.28, 9)[:-1])]; cl = clods(R, int(9 * S), 60 * S, 170 * np.sqrt(S), r=(.6, 1.5), p=dirt, g=620); o = []
    for f in range(n): t = (f + .4) / fps; C = np.zeros((H, W, 4), np.uint8); B, _ = draw(P, t, W, H, ax, ay); C = over(C, B); [jet(C, q, t, ax, ay) for q in J]; drawclods(C, cl, t, ax, ay, .03); o.append(C)
    return o
for id, dt, du, sd in (('hit_dirt', DIRT, DUST, 3), ('hit_snow', SNOWP, SNOWP, 5), ('hit_stone', pal('#3f3d3d #5b5856 #7b7772 #9d9890 #bcb7ac #d6d1c4'), pal('#7f7a73 #97928a #b0aba1 #c5c0b5 #d8d3c8 #ebe7dc'), 7), ('hit_sand', SANDP, SANDP, 9), ('hit_wood', pal('#38241a #553824 #744f31 #946d45 #b28d60 #d3b184'), DUST, 11)):
    fx(id, 40, 44, 20, 38, 8, 24)(lambda d, dt=dt, du=du, sd=sd: hit(40, 44, 20, 38, 8, 24, dt, du, sd))
@fx('hit_spark', 36, 36, 18, 18, 6, 30, additive=1)
def _(d):
    R = np.random.default_rng(4); L = [(U(R, 0, 6.28), U(R, .55, 1.1)) for _ in range(11)]; o = []
    for f in range(6):
        C = np.zeros((36, 36, 4), np.uint8); k = f / 5
        for i, (a, l) in enumerate(L): r1 = 16 * l * min(1, .45 + k * .9); r0 = 16 * l * max(0, k * 1.15 - .18); line(C, 18 + np.cos(a) * r0, 18 + np.sin(a) * r0 * .85, 18 + np.cos(a) * r1, 18 + np.sin(a) * r1 * .85, FIRE[5 if k > .6 else 6 if k > .25 else 7], 255 if k < .7 else 150)
        if f < 3: star(C, 18, 18, (9, 7, 4)[f], 3 + f, [(1, FIRE[5]), (.75, FIRE[6]), (.5, FIRE[7])], 6, .4)
        o.append(C)
    return o, [1, .8, .5, .2, 0, 0]

# ── 연기 ──
@fx('smoke_puff', 48, 52, 24, 38, 12, 16)
def _(d):
    R = np.random.default_rng(6); P = [Puff(vx=np.cos(a) * U(R, 10, 46), vy=np.sin(a) * U(R, 8, 26), z=5, vz=U(R, 6, 60), drag=3.6, t0=U(R, 0, .06), life=U(R, .45, .74), r0=3.4, r1=U(R, 6, 10.5), p=SMOKE, s=i * 3, ero=.3, up=14, fade=1, bump=.38) for i, a in enumerate(np.linspace(0, 6.28, 12)[:-1])]; return [draw(P, (f + .5) / 16, 48, 52, 24, 38)[0] for f in range(12)]
def column(W, H, ax, ay, n, fps, pl, seed, r=(6, 17), up=46, heat=0, wx=5, m=15, loops=2.4, w0=5, fade=.8):
    R = np.random.default_rng(seed); T = n / fps; P = [Puff(x=U(R, -w0, w0), y=U(R, -3, 3), vx=U(R, -8, 8), z=4, drag=0, t0=i * T / m, life=T * loops * U(R, .8, 1), r0=r[0] * U(R, .8, 1.2), r1=r[1] * U(R, .8, 1.15), up=up * U(R, .86, 1.12), heat=heat * U(R, .6, 1.1), cool=2.6, wx=wx, p=pl, s=int(R.integers(99)), ero=.42, rise=1, fade=fade, bump=.36) for i in range(m)]; return [draw(P, (f + .5) / fps, W, H, ax, ay, loop=T)[0] for f in range(n)]
@fx('smoke_col', 104, 168, 40, 154, 24, 12, loop=1)
def _(d): return column(104, 168, 40, 154, 24, 12, SMOKE_D, 4, (7, 19), 46, .55, 2.0, 20, 2.3)
@fx('smoke_col_s', 52, 84, 20, 76, 20, 12, loop=1)
def _(d): return column(52, 84, 20, 76, 20, 12, SMOKE, 9, (3.6, 10), 27, 0, 2, 18, 1.9, 2.2)
@fx('smoke_screen', 176, 120, 88, 92, 28, 10, loop=1)
def _(d):
    R = np.random.default_rng(3); T = 2.8; P = [Puff(x=U(R, -52, 52), y=U(R, -12, 14), vx=U(R, -10, 12), z=U(R, 2, 10), drag=0, t0=i * T / 26, life=T * U(R, 1.1, 1.5), r0=U(R, 8, 13), r1=U(R, 21, 29), up=U(R, 6, 17), p=SMOKE_W, s=int(R.integers(99)), ero=.56, rise=1, bump=.3, fade=.5) for i in range(26)]; return [draw(P, (f + .5) / 10, 176, 120, 88, 92, loop=T)[0] for f in range(28)]
@fx('rocket_trail', 28, 28, 14, 16, 9, 20)
def _(d):
    R = np.random.default_rng(2); P = [Puff(vx=np.cos(a) * 16, vy=np.sin(a) * 12, z=2, vz=U(R, 4, 22), drag=3, t0=0, life=U(R, .3, .44), r0=2.6, r1=U(R, 4.4, 7), heat=.9, cool=13, p=SMOKE_W, s=i, ero=.25, fade=1, bump=.36) for i, a in enumerate(np.linspace(0, 6.28, 7)[:-1])]; return [draw(P, (f + .4) / 20, 28, 28, 14, 16)[0] for f in range(9)]

# ── 불 ── 되풀이
FN = [noise_tile(90 + i, 128, ((8, .55), (16, .32), (32, .13))) for i in range(3)]
def burning(W, H, ax, ay, n, fps, S, seed, w0, m, tongues=3):
    """불길: 위로 흐르는 되풀이 잡음에 혀 모양 가면을 씌워 색띠로 자른다. 되풀이가 맞물리도록 한 바퀴에 타일 하나를 지난다"""
    R = np.random.default_rng(seed); T = n / fps; yy, xx = np.mgrid[0:H, 0:W]; dx = (xx + .5 - ax) / w0; up = (ay + 2 * S - yy - .5); Hh = m * S; v = up / Hh; o = []; lt = []; sc = 128 / (Hh * 1.55); tg = [(U(R, -.8, .8), U(R, .55, 1.0), U(R, .26, .42), U(R, 0, 6.28)) for _ in range(tongues)]; tg[0] = (0, 1.08, .5, 0)
    cl = [dict(x=U(R, -w0, w0) * .8, t0=U(R, 0, T), v=U(R, 44, 84) * S ** .6, w=U(R, 0, 6.28)) for _ in range(int(5 + 4 * S))]
    for f in range(n):
        q = f / n; tm = q * 6.28318; sx = dx * w0 * sc * 1.15; n1 = FN[seed % 3][np.floor(up * sc * .95 - q * 128).astype(int) % 128, np.floor(sx + 30 + 5 * np.sin(v * 3 - tm)).astype(int) % 128]; n2 = FN[(seed + 1) % 3][np.floor(up * sc * 1.7 - q * 256).astype(int) % 128, np.floor(sx * 1.8 + 77).astype(int) % 128]
        env = np.full((H, W), -9.)
        for x0, hh, ww, ph in tg:
            h_ = hh * (1 + .16 * np.sin(tm * (1 if ph < 3 else 2) + ph)); u = v / h_; cx = x0 * (1 - .35 * np.clip(u, 0, 1)) + .22 * np.sin(u * 3.4 - tm + ph) * np.clip(u, 0, 1); wd = ww * (np.clip(1 - u, 0, 1) ** .72) * (1.0 + .55 * np.clip(.28 - u, 0, 1)) + .015; e = 1 - ((dx - cx) / wd) ** 2 - np.clip(u, 0, 2) ** 2.0 * .55; env = np.maximum(env, e)
        base = 1 - dx ** 2 * 1.02 - np.clip(v * 3.6, 0, 9) ** 2; env = np.maximum(env, base * .9); g = env + n1 * .62 + n2 * .26 - .12 * np.clip(v, 0, 1); g[(v < 0) & (((dx * 1.03) ** 2 + (up / (5.5 * S)) ** 2) > 1)] = -9; C = np.zeros((H, W, 4), np.uint8)
        for th, c in ((.0, FIRE[2]), (.13, FIRE[3]), (.30, FIRE[4]), (.52, FIRE[5]), (.78, FIRE[6]), (1.06, FIRE[7])): C[g > th] = list(c) + [255]
        for c_ in cl:
            a = (f / fps - c_['t0']) % T; y = ay - a * c_['v'] * 1.2 - 8 * S; x = ax + c_['x'] + np.sin(a * 7 + c_['w']) * 3
            if a < .66 and 0 <= int(y) < H and 0 <= int(x) < W: C[int(y), int(x)] = list(FIRE[4 if a > .4 else 6]) + [255]
        o.append(C); lt.append(round(float(.82 + .18 * np.sin(tm * 2)), 2))
    return o, lt
@fx('fire_loop', 48, 70, 24, 60, 14, 15, loop=1)
def _(d): return burning(48, 70, 24, 60, 14, 15, 1.0, 5, 12, 46, 3)
@fx('fire_s', 28, 40, 14, 34, 12, 15, loop=1)
def _(d): return burning(28, 40, 14, 34, 12, 15, .55, 7, 6.6, 46, 2)
@fx('fire_l', 104, 120, 52, 104, 16, 15, loop=1)
def _(d): return burning(104, 120, 52, 104, 16, 15, 1.7, 9, 33, 48, 6)
@fx('napalm', 256, 172, 128, 136, 26, 18)
def _(d):
    R = np.random.default_rng(12); P = []
    for i in range(74): x = U(R, -1, 1); d_ = (x + 1) * .13; P.append(Puff(x=x * 94, y=U(R, -10, 14), vx=U(R, 10, 70), z=2, vz=U(R, 20, 190), drag=4.4, t0=d_ + U(R, 0, .1), life=U(R, .5, 1.02), r0=6, r1=U(R, 11, 20), heat=U(R, 1.1, 1.5), cool=U(R, 1.5, 3), p=SMOKE_D, s=int(R.integers(99)), ero=.5, up=26, bump=.38, fade=.6))
    for i in range(40): x = U(R, -1, 1); P.append(Puff(x=x * 88, y=U(R, -8, 8), z=14, vz=U(R, 70, 240), drag=3.6, t0=.2 + (x + 1) * .13 + U(R, 0, .16), life=U(R, .6, .98), r0=5, r1=U(R, 12, 21), heat=.5, cool=4, p=SMOKE_D, s=int(R.integers(99)), ero=.4, up=30, wx=10, bump=.4, fade=1))
    cl = clods(R, 34, 190, 330, r=(.7, 1.6), p=np.array([FIRE[3], FIRE[4], FIRE[5], FIRE[6], FIRE[6], FIRE[7]]), g=460); o = []; lt = []
    for f in range(26): t = (f + .5) / 18; C, HT = draw(P, t, 256, 172, 128, 136, under=1.0); drawclods(C, cl, t, 128, 136, .04); o.append(C); lt.append(round(float(np.clip((HT > .35).sum() / 6000, 0, 1)), 2))
    return o, lt

# ── 먼지·눈·물 ──
def puffs8(W, H, ax, ay, n, fps, p, seed, m, v, r, up=10, life=(.26, .44), g=0):
    R = np.random.default_rng(seed); P = [Puff(x=U(R, -3, 3), vx=U(R, -v, v), vy=U(R, -v, v) * .5, z=1.5, vz=U(R, 4, 34), drag=4, t0=U(R, 0, .05), life=U(R, *life), r0=r * .45, r1=r * U(R, .7, 1.15), p=p, s=int(R.integers(99)), ero=.22, up=up, fade=1, bump=.4) for i in range(m)]; return [draw(P, (f + .4) / fps, W, H, ax, ay)[0] for f in range(n)]
fx('dust_run', 26, 20, 13, 15, 7, 18)(lambda d: puffs8(26, 20, 13, 15, 7, 18, DUST, 3, 5, 24, 4.6)); fx('dust_veh', 52, 40, 26, 30, 10, 16)(lambda d: puffs8(52, 40, 26, 30, 10, 16, DUST, 5, 10, 60, 8.6, 14, (.36, .6))); fx('snow_puff', 44, 36, 22, 27, 9, 18)(lambda d: puffs8(44, 36, 22, 27, 9, 18, SNOWP, 7, 9, 52, 7, 12, (.3, .48))); fx('snow_run', 26, 20, 13, 15, 7, 18)(lambda d: puffs8(26, 20, 13, 15, 7, 18, SNOWP, 9, 5, 24, 4.4))
def splash(S, W, H, ax, ay, n, fps, seed):
    """물기둥: 뾰족한 가시가 아니라 둥근 물덩이가 줄줄이 솟았다가 떨어지고, 둘레에 왕관처럼 튀는 물과 물방울이 난다"""
    R = np.random.default_rng(seed); q = np.sqrt(S); P = []
    for i in range(int(10 + 9 * S)):
        k = i / (9 + 9 * S); P.append(Puff(x=U(R, -4, 4) * S, vx=U(R, -34, 34) * S * (1.2 - k), vy=U(R, -10, 10) * S, z=1, vz=(90 + 250 * k) * q, g=820, drag=1.1, t0=U(R, 0, .035), life=U(R, .30, .40) + .13 * k * q, r0=U(R, 3.6, 5.2) * S * (1.1 - .55 * k), r1=U(R, 1.6, 2.8) * S, p=WATERP, s=int(R.integers(99)), ero=.30, fade=1, bump=.5))
    for i, a in enumerate(np.linspace(0, 6.283, int(13 + 6 * S))[:-1]): P.append(Puff(x=np.cos(a) * 5 * S, y=np.sin(a) * 3 * S, vx=np.cos(a) * U(R, 60, 104) * S, vy=np.sin(a) * U(R, 60, 104) * S, z=1, vz=U(R, 40, 150) * q, g=560, drag=3.2, t0=U(R, 0, .03), life=U(R, .24, .44), r0=2.5 * S, r1=U(R, 3.4, 5.6) * S, p=WATERP, s=i * 3, ero=.24, fade=1, bump=.45))
    cl = clods(R, int(20 + 12 * S), 96 * S, 300 * q, r=(.6, max(.9, 1.5 * S)), p=WATERP, g=640); o = []
    for f in range(n):
        t = (f + .4) / fps; C = np.zeros((H, W, 4), np.uint8)
        for r_, dl in ((1, 0), (.72, .1)):
            if t > dl: ring(C, ax, ay, (8 + 74 * (t - dl) * (1 - (t - dl) * .5)) * S * r_, 1.6, (214, 236, 238), 200 if t < .3 else 110, brk=-.25 + t * .5, seed=seed)
        B, _ = draw(P, t, W, H, ax, ay); C = over(C, B); drawclods(C, cl, t, ax, ay, .03); o.append(C)
    return o
fx('splash', 92, 96, 46, 78, 14, 22)(lambda d: splash(1.0, 92, 96, 46, 78, 14, 22, 4)); fx('splash_l', 168, 176, 84, 146, 17, 20)(lambda d: splash(1.85, 168, 176, 84, 146, 17, 20, 8)); fx('splash_s', 40, 40, 20, 32, 9, 22)(lambda d: splash(.42, 40, 40, 20, 32, 9, 22, 6)); fx('hit_water', 40, 40, 20, 32, 9, 24)(lambda d: splash(.36, 40, 40, 20, 32, 9, 24, 12))

# ── 베기·찌르기 ── 오른쪽을 본다
ST = pal('#7fa6c9 #bcd6e6 #eaf4f7 #ffffff')
@fx('slash', 64, 56, 24, 28, 6, 26, additive=1)
def _(d):
    o = []; yy, xx = np.mgrid[0:56, 0:64]; dx, dy = xx + .5 - 20, (yy + .5 - 28) / .84; a = np.arctan2(dy, dx); r = np.hypot(dx, dy)
    for f in range(6):
        C = np.zeros((56, 64, 4), np.uint8); hd = -1.25 + 2.7 * min(1, (f + 1) / 3.4); tl = -1.35 + 2.7 * max(0, (f - 1.2) / 4.2); u = np.clip((a - tl) / max(.05, hd - tl), 0, 1); on = (a > tl) & (a < hd); w = 8.6 * np.sin(np.pi * u ** 1.5) ** .8 * (1 - f / 9); R0 = 29 + f * .8
        for k, c, al in ((1, ST[0], 170), (.7, ST[1], 235), (.42, ST[3], 255)): m = on & (r < R0) & (r > R0 - w * k - .5); C[m] = list(c) + [al if f < 4 else al // 2]
        o.append(C)
    return o
@fx('stab', 56, 20, 8, 10, 5, 28, additive=1)
def _(d):
    o = []
    for f in range(5):
        C = np.zeros((20, 56, 4), np.uint8); yy, xx = np.mgrid[0:20, 0:56]; x0, x1 = (4 + f * 9 if f > 1 else 4), min(54, 24 + f * 15); u = np.clip((xx - x0) / max(1, x1 - x0), 0, 1); on = (xx >= x0) & (xx <= x1); w = (4.4 - f * .5) * np.sin(np.pi * u ** 1.8) ** .7 + .5; dy = np.abs(yy + .5 - 10)
        for k, c, al in ((1, ST[0], 170), (.62, ST[1], 230), (.3, ST[3], 255)): C[on & (dy < w * k + (.2 if k < .5 else 0))] = list(c) + [al if f < 3 else al // 2]
        o.append(C)
    return o

# ── 고리 ──
def castring(col, kind, seed, W=68, H=84, ax=34, ay=64, n=16):
    R = np.random.default_rng(seed); Q = [(U(R, -23, 23), U(R, -9, 9), U(R, 0, .5), U(R, .8, 1.25), int(R.integers(3))) for _ in range(13)]; o = []
    G = {'chev': ['..#..', '.###.', '##.##', '#...#'], 'down': ['#...#', '##.##', '.###.', '..#..'], 'spk': ['..#..', '..#..', '#####', '..#..', '..#..'], 'dia': ['.#.', '###', '.#.']}
    for f in range(n):
        k = f / (n - 1); C = np.zeros((H, W, 4), np.uint8); r = 11 + 17 * (1 - (1 - min(1, k * 1.9)) ** 2); al = int(255 * min(1, (1 - k) * 2.4)); ring(C, ax, ay, r, 2.6 * (1 - k * .5), col[1], al); ring(C, ax, ay, r - 1.2, 1, col[3], al); ring(C, ax, ay, r * .68, 1, col[0], al // 2, brk=-.1, seed=f % 5)
        if f < 9:                                          # 솟는 빛줄기: 아래 진하고 위로 옅게
            Rb = np.random.default_rng(seed * 31)
            for q in range(9):
                an = Rb.uniform(0, 6.28); X = int(ax + np.cos(an) * r * .86); Yb = ay + np.sin(an) * r * .86 * SY; L_ = Rb.uniform(20, 44) * np.sin(min(1, (f + 1.5) / 9) * np.pi); wd = 1 + int(Rb.integers(2))
                for j in range(int(L_)):
                    y = int(Yb - j); al_ = int(150 * (1 - j / L_) ** 1.2)
                    if 0 <= y < H: 
                        for x in range(X, X + wd):
                            if 0 <= x < W and C[y, x, 3] < al_: C[y, x] = list(col[1 if j > L_ * .5 else 2]) + [al_]
        for x, y, t0, v, g in Q:
            a = k - t0
            if a < 0 or a > .5: continue
            Y = ay + y * .7 - a * 78 * v * (1 if kind != 'down' else -1) - (0 if kind != 'down' else 40); X = ax + x; P = G[kind if g else 'dia']; c = col[3] if a < .2 else col[2] if a < .36 else col[1]
            for j, l in enumerate(P):
                for i, ch in enumerate(l):
                    yy_, xx_ = int(Y) + j - 2, int(X) + i - 2
                    if ch == '#' and 0 <= yy_ < H and 0 <= xx_ < W: C[yy_, xx_] = list(c) + [255 if a < .36 else 160]
        o.append(C)
    return o
HEAL = pal('#2f7d4f #4fb36a #97e08c #e6ffd6'); BUFF = pal('#a8641a #e09a2c #ffd35c #fff6c9'); DEB = pal('#4a3466 #7550a0 #a884cf #e2d0f5'); BLU = pal('#215a86 #3a8fc4 #7cc9ec #dcf5ff')
fx('heal_ring', 68, 84, 34, 64, 16, 18, additive=1)(lambda d: castring(HEAL, 'spk', 3)); fx('buff_ring', 68, 84, 34, 64, 16, 18, additive=1)(lambda d: castring(BUFF, 'chev', 5)); fx('debuff_ring', 68, 84, 34, 64, 16, 18, additive=1)(lambda d: castring(DEB, 'down', 7)); fx('guard_ring', 68, 84, 34, 64, 16, 18, additive=1)(lambda d: castring(BLU, 'dia', 9))
def selring(col, r, n=12, ticks=4, W=None):
    W = int(r * 2 + 12); H = int(W * .8); cx, cy = W / 2, H / 2; o = []
    for f in range(n):
        C = np.zeros((H, W, 4), np.uint8); ring(C, cx, cy, r, 1.5, col[1], 255); ring(C, cx, cy, r + 1.2, 1, col[0], 130); q = f / n * 6.283 / ticks; yy, xx = np.mgrid[0:H, 0:W]; dx, dy = xx + .5 - cx, (yy + .5 - cy) / SY; a = np.arctan2(dy, dx); d = np.hypot(dx, dy)
        for i in range(ticks): an = q + i * 6.283 / ticks; da = np.abs((a - an + np.pi) % 6.28318 - np.pi); C[(da < .20) & (np.abs(d - r) < 2.1)] = list(col[3]) + [255]; C[(da < .36) & (np.abs(d - r) < 1.2)] = list(col[2]) + [255]
        o.append(C)
    return o
for id, c, r, tk in (('sel_ally', HEAL, 13, 4), ('sel_leader', BUFF, 16, 4), ('sel_enemy', pal('#7a1a16 #c43a28 #f07a4a #ffdcb0'), 13, 4), ('sel_player', BLU, 17, 6), ('sel_veh', HEAL, 34, 8)): W_ = int(r * 2 + 12); fx(id, W_, int(W_ * .8), W_ // 2, int(W_ * .8) // 2, 12, 12, loop=1, flat=1)(lambda d, c=c, r=r, tk=tk: selring(c, r, 12, tk))
def marker(col, n=8, W=40, H=36):
    o = []
    for f in range(n):
        k = f / (n - 1); C = np.zeros((H, W, 4), np.uint8); al = int(255 * min(1, 2.2 * (1 - k) + .1)); ring(C, W / 2, H - 13, 15 - 9 * k, 1.6, col[2], al); ring(C, W / 2, H - 13, 6 + 3 * k, 1, col[1], al); y = int(H - 20 - abs(np.sin(k * 6.28)) * 5)
        for j, l in enumerate(['#######', '.#####.', '..###..', '...#...']):
            for i, ch in enumerate(l):
                if ch == '#': C[y + j - 3, W // 2 - 3 + i] = list(col[3 if j < 2 else 2]) + [al]
        o.append(C)
    return o
fx('cmd_move', 40, 36, 20, 23, 8, 14)(lambda d: marker(HEAL)); fx('cmd_attack', 40, 36, 20, 23, 8, 14)(lambda d: marker(pal('#7a1a16 #c43a28 #f07a4a #ffdcb0')))
@fx('shell_fall', 92, 74, 46, 37, 12, 14, loop=1, flat=1)
def _(d):
    o = []; c = pal('#7a1a16 #d0402a #ff8a52 #ffe2b8')
    for f in range(12):
        C = np.zeros((74, 92, 4), np.uint8); k = f / 12; yy, xx = np.mgrid[0:74, 0:92]; dx, dy = xx + .5 - 46, (yy + .5 - 37) / SY; a = np.arctan2(dy, dx); r = np.hypot(dx, dy); seg = np.floor((a + k * .5236) / .2618) % 2 == 0; C[(np.abs(r - 40) < 1.2) & seg] = list(c[1]) + [235]; r2 = 40 - 30 * k; C[np.abs(r - r2) < .9] = list(c[2]) + [int(90 + 150 * k)]
        for i in range(4): an = i * 1.5708; da = np.abs((a - an + np.pi) % 6.28318 - np.pi); C[(da * r < 1.1) & (r > 30) & (r < 46)] = list(c[3]) + [240]
        C[(r < 40) & (C[..., 3] == 0) & ((xx + yy) % 4 == 0)] = list(c[1]) + [70]; o.append(C)
    return o
@fx('shockwave', 232, 184, 116, 92, 9, 24, additive=1, flat=1)
def _(d):
    o = []
    for f in range(9): C = np.zeros((184, 232, 4), np.uint8); k = (f + .6) / 9; r = 112 * (1 - (1 - k) ** 2.2); w = 13 * (1 - k) + 1; ring(C, 116, 92, r - w * .5, w * 1.5, (190, 120, 60), int(110 * (1 - k))); ring(C, 116, 92, r, w * .8, (255, 214, 150), int(220 * (1 - k) + 20)); ring(C, 116, 92, r + w * .2, max(1, w * .34), (255, 248, 226), int(255 * (1 - k * .8))); o.append(C)
    return o
def glowdisc(n, col, steps=7, p=1.7):
    yy, xx = np.mgrid[0:n, 0:n]; d = np.hypot(xx + .5 - n / 2, yy + .5 - n / 2) / (n / 2); v = np.clip(1 - d, 0, 1) ** p * steps; b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16; q = np.floor(v + b[yy % 4, xx % 4] * .55) / steps; C = np.zeros((n, n, 4), np.uint8); C[..., :3] = col; C[..., 3] = np.clip(q * 255, 0, 255); C[C[..., 3] == 0] = 0; return C
fx('glow', 96, 96, 48, 48, 1, 1, additive=1)(lambda d: [glowdisc(96, (255, 190, 96))]); fx('glow_white', 96, 96, 48, 48, 1, 1, additive=1)(lambda d: [glowdisc(96, (226, 238, 255))])
@fx('flare', 56, 64, 28, 28, 10, 12, loop=1, additive=1)
def _(d):
    o = []; g = glowdisc(52, (255, 226, 170), 6)
    for f in range(10):
        C = np.zeros((64, 56, 4), np.uint8); C[2:54, 2:54] = g; k = (1, .86, 1.1, .92, 1.04, .84, 1.08, .94, 1.0, .9)[f]
        for a in (0, 1.5708): 
            for s in (-1, 1): L = 23 * k; line(C, 28 + np.cos(a) * s * 3, 28 + np.sin(a) * s * 3, 28 + np.cos(a) * s * L, 28 + np.sin(a) * s * L, (255, 236, 190), 200)
        star(C, 28, 28, 11 * k, 5 + f, [(1, (255, 214, 130)), (.76, (255, 244, 210)), (.5, (255, 255, 250))], 8, .5, 1); R = np.random.default_rng(3)
        for i in range(6): t = (f / 10 + i / 6) % 1; X, Y = int(28 + (i - 2.5) * 2.4 * (1 + t)), int(34 + t * 28); C[min(63, Y), X] = list(FIRE[6 if t < .5 else 5]) + [int(255 * (1 - t * .7))]
        o.append(C)
    return o
# ── 돌며 날아가는 조각 ── 3차원 모형을 돌려 그린다
def debris(mk, seed, n=8, s=1.0, cell=18):
    import pix; o = []
    for f in range(n): m = mk(); a = f / n * 360; m = m.rot(a, 'x').rot(a * .5 + 30, 'y').rot(a + seed * 40, 'z'); r = pix.render(m, s, ground=False, shadow=False, ao=0, clip=(-(cell // 2), -(cell // 2), cell - cell // 2, cell - cell // 2)); o.append(r['img'])
    return o
import mesh as MS
D3 = dict(debris_wood=lambda: MS.box(12, 3.4, 2.2, (0, 0, -1.1), 'wood_p', taper=(.8, 1)), debris_wood_b=lambda: MS.box(8, 5, 1.8, (0, 0, -1), 'woodl_p'), debris_stone=lambda: MS.rockmesh(5, 4.4, 4, (0, 0, -2), 'rock', 3, 8, 12), debris_brick=lambda: MS.box(7, 4.4, 3.4, (0, 0, -1.7), 'brick_p'), debris_metal=lambda: MS.box(10, 6, 1.3, (0, 0, -.6), 'metal') + MS.box(5, 2, 2, (2, 1, 0), 'rust'), debris_tile=lambda: MS.box(7, 5.4, 1.4, (0, 0, -.7), 'tile_p'), debris_wheel=lambda: MS.cyl(6.4, 3, (0, 0, -1.5), n=14, mat='black', cap='metal'), debris_dirt=lambda: MS.rockmesh(4.4, 4, 3.6, (0, 0, -2), 'soil_d', 6, 6, 10), debris_snow=lambda: MS.rockmesh(4.4, 4, 3.6, (0, 0, -2), 'snow_s', 6, 6, 10))
for i, (k, mk) in enumerate(D3.items()): fx(k, 18, 18, 9, 9, 8, 16, loop=1)(lambda d, mk=mk, i=i: debris(mk, i))
fx('shell_case', 8, 8, 4, 4, 6, 20, loop=1)(lambda d: debris(lambda: MS.cyl(1.1, 5, (0, 0, -2.5), n=6, mat='brass'), 1, 6, 1, 8))
fx('leaf', 9, 9, 4, 4, 6, 10, loop=1)(lambda d: debris(lambda: MS.quad((-3, -1.6, 0), (3, -1.4, .6), (3, 1.4, 0), (-3, 1.6, .6), 'leaf_y'), 2, 6, 1, 9)); fx('leaf_o', 9, 9, 4, 4, 6, 10, loop=1)(lambda d: debris(lambda: MS.quad((-3, -1.6, 0), (3, -1.4, .6), (3, 1.4, 0), (-3, 1.6, .6), 'leaf_o'), 3, 6, 1, 9))
@fx('spark', 9, 9, 4, 4, 4, 14, loop=1, additive=1)
def _(d):
    o = []
    for f, r in enumerate((1, 2, 3, 2)): C = np.zeros((9, 9, 4), np.uint8); line(C, 4 - r, 4, 4 + r, 4, FIRE[5]); line(C, 4, 4 - r, 4, 4 + r, FIRE[5]); C[4, 4] = list(FIRE[7]) + [255]; o.append(C)
    return o

def main():
    A = argparse.ArgumentParser(); A.add_argument('-n', default=''); A.add_argument('-v', default=''); A.add_argument('-k', type=int, default=2); A.add_argument('-c', type=int, default=0); A.add_argument('-b', default='58,82,72'); a = A.parse_args(); os.makedirs(OUT, exist_ok=True)
    ids = [i for i in FX if not a.n or any(q in i for q in a.n.split(','))]; idx = {}; p = OUT + '/index.json'
    if a.n and os.path.exists(p): idx = json.load(open(p))
    with ProcessPoolExecutor(2) as ex: res = dict(zip(ids, ex.map(run, ids)))
    tot = 0; ims = []
    for i in ids:
        d = FX[i]; fr, light = res[i]; cols = min(len(fr), max(1, 2048 // d['w'])); rows = -(-len(fr) // cols); S = np.zeros((rows * d['h'], cols * d['w'], 4), np.uint8)
        for j, f in enumerate(fr): S[j // cols * d['h']:(j // cols + 1) * d['h'], j % cols * d['w']:(j % cols + 1) * d['w']] = f
        S[S[..., 3] == 0] = 0; u, inv = np.unique(S.reshape(-1, 4), axis=0, return_inverse=True)
        if len(u) > 256:                                    # 색이 많으면 불투명한 것과 비치는 것을 나누어 색을 줄인다
            al = np.array([0, 60, 112, 164, 214, 255]); A2 = al[np.abs(S[..., 3:4].astype(int) - al).argmin(-1)].astype(np.uint8); T2 = S.copy(); T2[..., 3] = A2
            for mk, nc in ((A2 == 255, 140), ((A2 > 0) & (A2 < 255), 26)):
                if mk.any(): px = S[mk][:, :3]; T2[mk, :3] = np.asarray(Image.fromarray(px[None]).quantize(nc, dither=0).convert('RGB'))[0]
            S = T2; S[S[..., 3] == 0] = 0; u, inv = np.unique(S.reshape(-1, 4), axis=0, return_inverse=True)
        f_ = f'{OUT}/{i}.png'
        if len(u) <= 256: q = Image.fromarray(inv.reshape(S.shape[:2]).astype(np.uint8), 'P'); q.putpalette(u[:, :3].astype(np.uint8).tobytes()); q.save(f_, optimize=True, transparency=bytes(u[:, 3].astype(np.uint8)))
        else: Image.fromarray(S).save(f_, optimize=True)
        tot += os.path.getsize(f_); e = dict(png=f'fx/{i}.png', cell=[d['w'], d['h']], cols=cols, n=len(fr), fps=d['fps'], additive=bool(d.get('additive')), anchor=[d['ax'], d['ay']])
        for k in ('loop', 'flat', 'glow'):
            if d.get(k): e[k] = d[k]
        if light: e['light'] = light
        idx[i] = e; ims.append((i, fr))
    json.dump(idx, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(len(ids), '개', tot // 1024, 'KB', [(i, FX[i]['n']) for i in ids])
    if a.v:
        bg = tuple(int(q) for q in a.b.split(',')); rows = []
        for i, fr in ims:
            st = fr if not a.c else fr[::max(1, -(-len(fr) // a.c))]; w, h = fr[0].shape[1], fr[0].shape[0]; I = Image.new('RGBA', (w * len(st), h), bg + (255,))
            for j, f in enumerate(st):
                if FX[i].get('additive'): b = np.asarray(I.crop((j * w, 0, j * w + w, h))).astype(int); b[..., :3] = np.clip(b[..., :3] + f[..., :3].astype(int) * f[..., 3:4] // 255, 0, 255); I.paste(Image.fromarray(b.astype(np.uint8)), (j * w, 0))
                else: I.alpha_composite(Image.fromarray(f), (j * w, 0))
            rows.append(I)
        W = max(r.width for r in rows); O = Image.new('RGBA', (W, sum(r.height + 3 for r in rows)), (30, 34, 32, 255)); y = 0
        for r in rows: O.paste(r, (0, y)); y += r.height + 3
        O.resize((O.width * a.k, O.height * a.k), 0).save(a.v)
def run(i): r = FX[i]['fn'](FX[i]); return r if isinstance(r, tuple) else (r, None)
if __name__ == '__main__': main()
