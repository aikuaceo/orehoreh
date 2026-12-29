# 연기 기둥 통째로 굽기: 부피를 계산해 다섯 쪽 빛을 따로 담는다. python smoke.py <출력 앞이름> <씨앗> <크기배율> [모양]
# 결과 npz: a(불투명도) r l u f b(오른쪽·왼쪽·위·앞·뒤 빛) h(밑불). 묶는 것은 smoke_pack.py
import numpy as np, sys, time, os
from scipy.ndimage import map_coordinates, gaussian_filter, gaussian_filter1d
from PIL import Image
OUT = sys.argv[1]; seed = int(sys.argv[2]); S = float(sys.argv[3]); KIND = sys.argv[4] if len(sys.argv) > 4 else 'tall'; T0 = time.time(); rg = np.random.default_rng(seed); tick = lambda s: print(f'{s} {time.time()-T0:.1f}s', flush=True)
# 모양: 높이 1 기준. 밑 반지름, 위로 퍼지는 정도, 굽이, 깊이, 부서지는 정도
P = {'tall': dict(r0=.026, r1=.150, pw=.72, wob=.055, thick=1.0, fray=.55, aspect=.46), 'wide': dict(r0=.050, r1=.190, pw=.60, wob=.045, thick=1.1, fray=.42, aspect=.58), 'thin': dict(r0=.014, r1=.105, pw=.86, wob=.085, thick=.62, fray=.95, aspect=.40)}[KIND]
NY = int(640 * S); NX = int(NY * P['aspect']); NZ = int(NX * .62); W = P['aspect']; D = W * .62; f32 = np.float32
# ---------- 되풀이되는 3차원 잡음 두 장: 동글동글한 것(워리)과 부드러운 것
def worley(n, m, s):  # 되풀이되는 칸마다 점 하나, 둘레 27칸만 본다
    o = np.random.default_rng(s).random((m, m, m, 3)).astype(f32); c = (np.arange(n, dtype=f32) + .5) / n * m; i = np.floor(c).astype(int); fr = c - i; best = np.full((n, n, n), 9., f32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1): q = o[np.ix_((i + dx) % m, (i + dy) % m, (i + dz) % m)]; best = np.minimum(best, (q[..., 0] + (dx - fr)[:, None, None]) ** 2 + (q[..., 1] + (dy - fr)[None, :, None]) ** 2 + (q[..., 2] + (dz - fr)[None, None, :]) ** 2)
    return np.clip(1 - np.sqrt(best) / 1.02, 0, 1)
def soft(n, m, s): a = np.random.default_rng(s).normal(size=(n, n, n)).astype(f32); a = gaussian_filter(a, n / m / 2.6, mode='wrap'); return a / a.std()
nv = 72 if S < .5 else 96; W1 = worley(nv, 4, seed + 1); W2 = worley(nv, 7, seed + 2); N1 = soft(nv, 4, seed + 3); N2 = soft(nv, 4, seed + 4); tick('잡음')
smp = lambda V, x, y, z: map_coordinates(V, [np.mod(x, 1) * nv, np.mod(y, 1) * nv, np.mod(z, 1) * nv], order=1, mode='grid-wrap', prefilter=False, output=f32)
yv = (np.arange(NY) + .5) / NY; r = P['r0'] + P['r1'] * yv ** P['pw']; s = np.cumsum(1 / r) / NY  # 반지름에 맞춰 늘어나는 높이 자: 결이 위로 갈수록 커진다
ph = rg.random(6) * 6.28; cx = P['wob'] * yv ** .8 * (np.sin(yv * 6.1 + ph[0]) + .45 * np.sin(yv * 13.3 + ph[1])) * .62; cz = P['wob'] * yv ** .8 * (np.sin(yv * 5.2 + ph[2]) + .45 * np.sin(yv * 11.7 + ph[3])) * .5
xg = ((np.arange(NX) + .5) / NX - .5) * W; zg = ((np.arange(NZ) + .5) / NZ - .5) * D
rho = np.zeros((NY, NX, NZ), f32); B = 40
for j0 in range(0, NY, B):  # 높이 토막마다(메모리를 아낀다), 기둥 둘레의 점만 셈한다
    J = slice(j0, min(NY, j0 + B)); rr = r[J][:, None, None]; X = np.broadcast_to((xg[None, :, None] - cx[J][:, None, None]) / rr, (J.stop - J.start, NX, NZ)); Z = np.broadcast_to((zg[None, None, :] - cz[J][:, None, None]) / rr, X.shape); M = X * X + Z * Z < 5.2; X = X[M].astype(f32); Z = Z[M].astype(f32); Y = np.broadcast_to(s[J][:, None, None], M.shape)[M].astype(f32); yy = np.broadcast_to(yv[J][:, None, None], M.shape)[M].astype(f32)
    up = np.clip((yy - .28) / .72, 0, 1); wx = smp(N1, X * .15 + .1, Y * .15, Z * .15 + .3) * (.18 + .16 * up); wz = smp(N2, X * .15 + .6, Y * .15 + .2, Z * .15) * .16; w = smp(N2, X * .33, Y * .33 + .7, Z * .33) * (.07 + .07 * up); x = X + wx + w; z = Z + wz - w
    n1 = smp(W1, x * .23 + .13, Y * .215, z * .23 + .31); n2 = smp(W1, x * .52 + .53, Y * .50 + .2, z * .52 + .11); n3 = smp(W2, x * .66 + .21, Y * .64 + .4, z * .66 + .77); n4 = smp(W2, x * 1.45 + .4, Y * 1.4, z * 1.45); nn = .50 * n1 + .27 * n2 + .15 * n3 + .08 * n4
    q = np.sqrt(x * x + z * z * 1.05); cov = 1.02 - .52 * q ** 1.7 - .34 * P['fray'] * up ** 1.3; edge = .10 + .20 * up; e = np.clip((nn - (1 - cov) * .92) / edge, 0, 1); e = e * e * (3 - 2 * e); e *= np.clip((2.0 - q) / .25, 0, 1)
    fr = smp(N1, x * .9 + .3, Y * .9, z * .9) * .5; e *= np.clip(1 + (fr - .35) * up * 1.3 * P['fray'], .08, 1.4); e *= np.clip(1.0 - .82 * up ** 1.1, .08, 1) * np.clip(yy / .006, 0, 1); E = np.zeros(M.shape, f32); E[M] = e; rho[J] = E
mx = np.abs(xg) / (W / 2); rho *= np.clip((1 - mx) / .10, 0, 1)[None, :, None].astype(f32); rho *= np.clip((1 - np.abs(zg) / (D / 2)) / .10, 0, 1)[None, None, :].astype(f32); tick('밀도')
# ---------- 빛: 밀도를 쌓아 그늘을 셈한다. 두 겹(짙은 그늘 + 속까지 스며드는 빛)
h = 1 / NY; K = 62 * P['thick']; lit = lambda t: .66 * np.exp(-t * K * .50) + .34 * np.exp(-t * K * .10)
def cum(a, ax, rev): b = np.flip(a, ax) if rev else a; c = np.cumsum(b, ax, dtype=f32) - b * .5; return np.flip(c, ax) if rev else c
def slant(sg, up):  # 옆 위에서 비스듬히: 위쪽 줄을 옆으로 밀어 가며 쌓는다
    L = np.empty_like(rho); t = np.zeros((NX, NZ), f32); k = sg / np.tan(np.radians(up)); st = 1 / np.sin(np.radians(up)) ; acc = 0.
    for j in range(NY - 1, -1, -1):
        L[j] = lit((t + rho[j] * .5 * st) * h); t = t + rho[j] * st; m = np.floor(k * (NY - j)) - np.floor(k * (NY - j - 1)); m = int(m)
        if m > 0: t = np.concatenate([t[m:], np.zeros((m, NZ), f32)], 0)
        elif m < 0: t = np.concatenate([np.zeros((-m, NZ), f32), t[:m]], 0)
    return L
bl = lambda L: gaussian_filter(L, .8)
LR = slant(1, 38); LL = slant(-1, 38); LU = lit(cum(rho, 0, True) * h); LF = lit(cum(rho, 2, True) * h); LB = lit(cum(rho, 2, False) * h); tick('빛')
Tv = np.exp(-cum(rho, 2, True) * h * K); a = 1 - np.exp(-rho * h * K); w = Tv * a; A = w.sum(2); Dv = np.maximum(A, 1e-4); im = lambda L: (w * L).sum(2) / Dv; ch = dict(a=A, r=im(LR), l=im(LL), u=im(LU), f=im(LF), b=im(LB))
m = np.clip(A * 4, 0, 1)
def fill(c):
    o = c.copy(); 
    for sg in (3, 9, 26): g = gaussian_filter(c * m, sg); q = gaussian_filter(m, sg); v = g / np.maximum(q, 1e-4); o = np.where((m < .5) & (q > .02) & (o == c), v, o)
    return np.where(A > .04, c, o)
for k in 'rlufb': ch[k] = np.clip(fill(ch[k]), 0, 1)
ch = {k: np.flipud(v).astype(np.float16) for k, v in ch.items()}; np.savez_compressed(OUT + '.npz', **ch, W=W)
al = ch['a'][..., None].astype(f32); bg = np.linspace(.36, .52, NY)[:, None, None] * np.array([.86, .95, 1.0]); pv = []
for sr, sl, dk in ((.8, .05, .05), (.05, .8, .05), (.35, .35, .30)): c = dk * ((ch['u'][..., None] * 1.3 + ch['f'][..., None] * .5 + .25) * np.array([.80, .92, 1.0]) + (ch['r'][..., None] * sr + ch['l'][..., None] * sl) * np.array([1.9, 1.6, 1.25])); pv.append(np.clip(bg * (1 - al) + c * al, 0, 1) ** (1 / 2.2))
Image.fromarray((np.concatenate(pv + [np.repeat(al, 3, 2)], 1) * 255).astype(np.uint8)).save(OUT + '.jpg', quality=92); tick('끝 ' + str({k: (round(float(v.min()), 2), round(float(v.mean()), 2), round(float(v.max()), 2)) for k, v in ch.items()}))
