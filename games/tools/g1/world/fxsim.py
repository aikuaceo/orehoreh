# 효과 그림의 뼈대: 부풀며 식는 연기 덩어리(빛을 받는 울퉁불퉁한 공)와 날아가는 흙덩이를 계산해 정해 둔 색띠로 그린다
import numpy as np
def hx(s): s = s.lstrip('#'); return [int(s[i:i + 2], 16) for i in (0, 2, 4)]
def pal(s): return np.array([hx(c) for c in s.split()], np.uint8)
FIRE = pal('#36292a #5a3a2a #96491f #dd601b #ff8f22 #ffc23d #ffe98a #fffbe6')          # 식음 → 뜨거움
SMOKE = pal('#29262c #3c383c #56504f #746c67 #978e84 #bab1a4'); SMOKE_D = pal('#1c1a20 #2b282d #3e3a3e #565053 #726b69 #8f8781'); SMOKE_W = pal('#767c86 #959ba3 #b4b9bd #d0d3d3 #e6e7e4 #f8f8f4')
DUST = pal('#6b5540 #86705a #a18a70 #baa389 #d0bba0 #e4d3ba'); DIRT = pal('#2c2019 #453226 #614935 #806248 #a08060 #bfa07e'); SNOWP = pal('#8ba0ba #aabccf #c6d4e1 #dde7ef #eef4f8 #ffffff'); SANDP = pal('#857049 #a28b5d #bfa674 #d5c08f #e6d6ab #f4e9c9')
WATERP = pal('#3f7690 #5d94a9 #86b6c4 #b0d3da #d6eaec #f8fdfd')
def noise_tile(seed, n=256, octs=((8, .42), (16, .28), (32, .18), (64, .12))):
    R = np.random.default_rng(seed); o = np.zeros((n, n))
    for p, w in octs:
        g = R.random((p, p)) * 2 - 1; x = np.arange(n) / n * p; i = np.floor(x).astype(int); f = x - i; f = f * f * (3 - 2 * f); j = (i + 1) % p; a = g[np.ix_(i, i)] * (1 - f)[None] + g[np.ix_(i, j)] * f[None]; b = g[np.ix_(j, i)] * (1 - f)[None] + g[np.ix_(j, j)] * f[None]; o += w * (a * (1 - f)[:, None] + b * f[:, None])
    return o / np.abs(o).max()
NZ = [noise_tile(s) for s in range(5)]; NF = [noise_tile(s + 40, 256, ((32, .5), (64, .5))) for s in range(3)]
def smp(N, u, v): return N[np.floor(v).astype(int) & 255, np.floor(u).astype(int) & 255]
class Puff:
    __slots__ = 'x y z vx vy vz g drag t0 life r0 r1 heat cool p s ero wx up bump rise fade'.split()
    def __init__(self, **k):
        for q, v in dict(x=0, y=0, z=0, vx=0, vy=0, vz=0, g=0, drag=3, t0=0, life=1, r0=4, r1=10, heat=0, cool=3, p=SMOKE, s=0, ero=.55, wx=0, up=0, bump=.3, rise=.35, fade=0).items(): setattr(self, q, v)
        for q, v in k.items(): setattr(self, q, v)
    def at(s, a):
        k = (1 - np.exp(-s.drag * a)) / s.drag if s.drag > 0 else a
        return s.x + s.vx * k + s.wx * a * a, s.y + s.vy * k, max(0, s.z + s.vz * k + s.up * a - s.g * a * a / 2) if s.g else s.z + s.vz * k + s.up * a
SY, CY = .766, .643
def draw(puffs, t, W, H, ax, ay, loop=None, L=(-.55, -.58, .60), under=0.0, fire=FIRE, hot=1.0):
    """puffs 를 시각 t 에 그린다. loop 이 있으면 그 주기로 되풀이. 돌려줌: (RGBA, 뜨거운 정도 배열)"""
    Z = np.full((H, W), -1e9); HT = np.zeros((H, W)); C = np.zeros((H, W, 4), np.uint8)
    for q in puffs:
        ages = [t - q.t0] if not loop else [t - q.t0 + m * loop for m in range(int(np.ceil(q.life / loop)) + 1)]
        for a in ages:
            if a < 0 or a >= q.life: continue
            k = a / q.life; x, y, z = q.at(a); X = x + ax; Y = y * SY - z * CY + ay; r = q.r0 + (q.r1 - q.r0) * (1 - (1 - min(1, k / max(.01, q.rise + .0) if q.rise < 1 else k)) ** 2) if q.rise < 1 else q.r0 + (q.r1 - q.r0) * k
            if r < .4: continue
            R = r * 1.45 + 1; x0, x1, y0, y1 = max(0, int(X - R)), min(W, int(X + R) + 1), max(0, int(Y - R)), min(H, int(Y + R) + 1)
            if x0 >= x1 or y0 >= y1: continue
            yy, xx = np.mgrid[y0:y1, x0:x1]; dx, dy = xx + .5 - X, yy + .5 - Y; N = NZ[q.s % 5]; ox, oy = q.s * 37.7, q.s * 91.3; sc = 26 / max(6., r); n1 = smp(N, dx * sc + ox + a * 9, dy * sc + oy + a * 14); n2 = smp(NF[q.s % 3], dx * sc * 1.6 + oy, dy * sc * 1.6 + ox + a * 22)
            rr = r * (1 + q.bump * n1 + q.bump * .35 * n2); d2 = (dx * dx + dy * dy) / (rr * rr); m = d2 < 1; h = np.sqrt(np.clip(1 - d2, 0, 1))
            if k > q.ero: th = (k - q.ero) / (1 - q.ero); m &= h * .62 + .38 * (n2 * .5 + .5) + .10 * n1 > th * 1.02
            dep = y * CY + z * SY + r * h; Zb = Z[y0:y1, x0:x1]; up = m & (dep > Zb)
            if not up.any(): continue
            tone = (dx / rr * L[0] + dy / rr * L[1] + h * L[2]) + n2 * .10 + n1 * .08; ht = q.heat * np.exp(-q.cool * a) * hot * (.50 + .62 * h) + n1 * .13 * min(1, q.heat * 2) + n2 * .05 * min(1, q.heat * 2); P = q.p; ti = np.clip(np.floor((tone * .62 + .30) * len(P)), 0, len(P) - 1).astype(int); col = P[ti]
            if under and q.heat: gl = np.clip((dy / rr) * .9 + .1, 0, 1) * under * np.exp(-q.cool * .5 * a); col = np.clip(col + gl[..., None] * np.array([120, 46, 8]), 0, 255).astype(np.uint8)
            if q.fade: col = (col + (P[-2].astype(float) - col) * min(.62, k * .8 * q.fade)).astype(np.uint8)
            f = ht > (.36 if q.p is SMOKE_W else .17); fi = np.clip(np.floor((ht - .13) / .87 * 8.6), 0, 7).astype(int); col = np.where(f[..., None], fire[fi], col)
            Zb[up] = dep[up]; HT[y0:y1, x0:x1][up] = np.where(f, ht, 0)[up]; Cb = C[y0:y1, x0:x1]; Cb[..., :3][up] = col[up]; al = 255 if not q.fade or k < .5 else 214 if k < .68 else 164 if k < .84 else 112; Cb[..., 3][up] = np.where(f, 255, al)[up]
    return C, HT
def over(a, b):                                             # b 를 a 위에
    m = b[..., 3] > 0; o = a.copy(); al = b[..., 3:4] / 255.; o[..., :3] = np.where(m[..., None], np.where(a[..., 3:4] > 0, b[..., :3] * al + a[..., :3] * (1 - al), b[..., :3]), a[..., :3]); o[..., 3] = np.maximum(a[..., 3], b[..., 3]); return o
def disc(C, x, y, r, col, a=255):
    H, W = C.shape[:2]; x0, x1, y0, y1 = max(0, int(x - r - 1)), min(W, int(x + r + 2)), max(0, int(y - r - 1)), min(H, int(y + r + 2))
    if x0 >= x1 or y0 >= y1: return
    yy, xx = np.mgrid[y0:y1, x0:x1]; m = (xx + .5 - x) ** 2 + (yy + .5 - y) ** 2 <= r * r; C[y0:y1, x0:x1][m] = list(col) + [a]
def line(C, x0, y0, x1, y1, col, a=255, w=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        t = i / max(1, n); x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for dx in range(w):
            for dy in range(w):
                X, Y = int(np.floor(x)) + dx - (w - 1) // 2, int(np.floor(y)) + dy - (w - 1) // 2
                if 0 <= X < C.shape[1] and 0 <= Y < C.shape[0]: C[Y, X] = list(col) + [a]
def clods(R, n, v, vz, ang=None, spread=3.14, r=(1.0, 3.2), p=DIRT, g=520, t0=0, y=.7):
    """포물선으로 튀는 덩이 목록"""
    o = []
    for _ in range(n): a = R.uniform(-spread, spread) + (ang if ang is not None else 0); s = R.uniform(.25, 1) * v; o.append(dict(vx=np.cos(a) * s, vy=np.sin(a) * s * y, vz=R.uniform(.35, 1) * vz, r=R.uniform(*r), p=p, g=g, t0=t0 + R.uniform(0, .02), k=R.integers(1, 4)))
    return o
def drawclods(C, cl, t, ax, ay, dt=.045, stop=True):
    for q in cl:
        a = t - q['t0']
        if a < 0: continue
        T = 2 * q['vz'] / q['g']; land = a > T
        if land and stop: continue
        f = lambda s: (ax + q['vx'] * s, ay + q['vy'] * s * SY - (q['vz'] * s - q['g'] * s * s / 2) * CY); x, y = f(a); P = q['p']; x2, y2 = f(max(0, a - dt)); line(C, x2, y2, x, y, P[1], 255, 1 if q['r'] < 2 else 2); disc(C, x, y, q['r'], P[q['k']])
        if q['r'] > 1.6: disc(C, x - q['r'] * .3, y - q['r'] * .35, q['r'] * .5, P[min(5, q['k'] + 2)])
def star(C, cx, cy, R0, seed, cols, spikes=9, inner=.42, sq=.86):
    """섬광: 뾰족한 별 모양 겹겹"""
    H, W = C.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; dx, dy = xx + .5 - cx, (yy + .5 - cy) / sq; a = np.arctan2(dy, dx); d = np.hypot(dx, dy); Rn = np.random.default_rng(seed); amp = Rn.uniform(.55, 1.12, spikes); ph = Rn.uniform(0, 6.28); s = (a + ph) / 6.28318 * spikes; i = np.floor(s).astype(int) % spikes; f = s - np.floor(s); pk = (1 - np.abs(f * 2 - 1)) ** 2.2; r = inner + (1 - inner) * pk * amp[i]
    for k, (sc, c) in enumerate(cols): C[d < R0 * sc * r] = list(c) + [255]
def ring(C, cx, cy, r, w, col, a=255, sq=SY, brk=0, seed=0, dith=False):
    H, W = C.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; dx, dy = xx + .5 - cx, (yy + .5 - cy) / sq; d = np.hypot(dx, dy); m = np.abs(d - r) < w / 2 / np.clip(np.hypot(dx / np.maximum(d, 1e-6), dy / np.maximum(d, 1e-6) * 1.0), .5, 1)
    if brk: an = np.arctan2(dy, dx); m &= smp(NZ[seed % 5], np.cos(an) * 40 + 90 + seed * 7, np.sin(an) * 40 + 90) > brk
    if dith: m &= (xx + yy) % 2 == 0
    C[m] = list(col) + [a]

def jet(C, q, t, ax, ay):
    """흙기둥 한 줄기: 뿌리는 굵고 끝은 가늘다. 시간이 지나면 뿌리부터 끊어져 흩어진다"""
    a = t - q['t0']
    if a < 0 or a > q['T']: return
    k = a / q['T']; ext = 1 - np.exp(-a * 13); s0 = np.clip((k - .16) / .84, 0, 1) ** .9; dx, dy = np.sin(q['a']), -np.cos(q['a']) * .92; Ln = q['L']; P = q['p']; n = int(Ln * 1.6); N = NZ[q['s'] % 5]
    for i in range(n):
        s_ = i / n
        if s_ < s0 or s_ > .995: continue
        d = s_ * Ln * ext; x = ax + q['x'] + dx * d; y = ay + dy * d + 150 * a * a * s_ * s_; nn = N[(i * 5 + q['s'] * 31) & 255, (q['s'] * 57 + int(a * 60)) & 255]; w = q['w'] * (1 - s_) ** .75 * (1 - k * .55) * (1 + .5 * nn) + .55
        if k > .35 and nn < (k - .35) * 1.5 - .35: continue
        xx0, xx1 = int(np.floor(x - w)), int(np.ceil(x + w))
        for X in range(xx0, xx1):
            if abs(X + .5 - x) > w: continue
            u = (X + .5 - x) / max(w, .5); c = 1 if u > .45 else 2 if u > -.1 else 3 if u > -.6 else 4
            if s_ > .8: c = min(3, c)
            Y = int(np.floor(y))
            if 0 <= X < C.shape[1] and 0 <= Y < C.shape[0]: C[Y, X] = list(P[c]) + [255]
