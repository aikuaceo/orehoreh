# 땅 무늬: 128x128 이어 붙는 도트 무늬. 차분한 바탕색에 붓질 같은 작은 점만 드문드문. -> g1/assets/ground/tex.png, index.json
import sys, json, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np; from PIL import Image
OUT = os.path.join(D, '../../../g1/assets/ground'); N = 128
def hx(s): s = s.lstrip('#'); return [int(s[i:i + 2], 16) for i in (0, 2, 4)]
def tnoise(per, seed):                                     # 이어지는 값 잡음(주기 per 칸)
    R = np.random.default_rng(seed); g = R.random((per, per)); x = np.arange(N) / N * per; i = np.floor(x).astype(int); f = x - i; f = f * f * (3 - 2 * f); j = (i + 1) % per
    a = g[np.ix_(i, i)] * (1 - f)[None, :] + g[np.ix_(i, j)] * f[None, :]; b = g[np.ix_(j, i)] * (1 - f)[None, :] + g[np.ix_(j, j)] * f[None, :]; return a * (1 - f)[:, None] + b * f[:, None]
def scatter(n, seed, mind):                                # 고르게 흩어진 점(이어짐)
    R = np.random.default_rng(seed); P = []
    for _ in range(n * 30):
        p = R.random(2) * N; ok = True
        for q in P:
            d = np.abs(p - q); d = np.minimum(d, N - d)
            if d @ d < mind * mind: ok = False; break
        if ok: P.append(p)
        if len(P) >= n: break
    return [(int(p[0]), int(p[1])) for p in P], R
def put(T, x, y, pts, v):
    for dx, dy in pts: T[(y + dy) % N, (x + dx) % N] = v
# 바탕 무늬: T = 색 번호(0 어두움,1 바탕,2 밝음,3 더 밝음/특별)
def grass(seed, n1=62, n2=34, blades=True):
    T = np.ones((N, N), int); P, R = scatter(n1, seed, 10); A = [[(0, 0), (0, 1), (2, 1), (2, 0), (1, 2)], [(0, 0), (1, 1), (1, 0)], [(0, 0), (0, 1)], [(0, 1), (1, 0), (2, 1)], [(0, 0), (1, 0), (2, 0)]]
    for x, y in P: put(T, x, y, A[R.integers(len(A))], 0)
    P, R = scatter(n2, seed + 9, 14)
    for x, y in P: put(T, x, y, A[R.integers(len(A))], 2)
    return T
def dabs(seed, n1, n2, w=(2, 5)):                          # 흙·모래: 납작한 붓질
    T = np.ones((N, N), int)
    for n, v, s in ((n1, 0, 0), (n2, 2, 5)):
        P, R = scatter(n, seed + s, 9)
        for x, y in P:
            L = R.integers(*w); put(T, x, y, [(i, 0) for i in range(L)] + ([(i + 1, 1) for i in range(L - 2)] if L > 3 and R.random() < .6 else []), v)
    return T
def pebbled(seed, n1, n2, n3):
    T = dabs(seed, n1, n2); P, R = scatter(n3, seed + 77, 16)
    for x, y in P: put(T, x, y, [(0, 0), (1, 0), (0, 1), (1, 1)], 2); put(T, x, y, [(0, 0)], 3); put(T, x, y, [(1, 2), (2, 1), (2, 2)] if R.random() < .5 else [(0, 2), (1, 2)], 0)
    return T
def slabs(seed, w=32, h=32, crack=6):                      # 도시 포장
    T = np.ones((N, N), int); R = np.random.default_rng(seed)
    for j in range(0, N, h):
        for i in range(0, N, w):
            o = (j // h % 2) * w // 2; xs = [(i + o + k) % N for k in range(w)]; v = R.random()
            if v < .18: T[j:j + h, xs] = 4
            T[j, xs] = 0; T[j + 1, xs] = 2; T[j:j + h, xs[0]] = 0; T[j + 1:j + h, xs[1]] = 2
    for _ in range(crack):
        x, y = R.integers(0, N, 2); a = R.random() * 6.28
        for _ in range(R.integers(8, 22)): T[int(y) % N, int(x) % N] = 0; x += np.cos(a); y += np.sin(a); a += R.normal() * .5
    return T
def cobble(seed, s=8):
    T = np.ones((N, N), int); R = np.random.default_rng(seed)
    for r in range(N // s):
        for c in range(N // s):
            x = c * s + (r % 2) * s // 2; y = r * s; v = R.choice([1, 1, 1, 4, 2]); put(T, x, y, [(i, j) for i in range(1, s) for j in range(1, s - 1)], v); put(T, x, y, [(i, 0) for i in range(s)] + [(0, i) for i in range(s)] + [(1, 1), (s - 1, 1), (1, s - 2), (s - 1, s - 2)], 0); put(T, x, y, [(2, 1), (3, 1), (4, 1)], 2 if v != 2 else 3)
    return T
def rocky(seed):
    T = np.ones((N, N), int); n = tnoise(8, seed) * .6 + tnoise(16, seed + 1) * .4; T[n > .62] = 2; T[n < .36] = 4; P, R = scatter(26, seed + 3, 16)
    for x, y in P:
        a = R.random() * 6.28; px, py = x, y
        for _ in range(R.integers(5, 13)): T[int(py) % N, int(px) % N] = 0; T[int(py + 1) % N, int(px) % N] = 2; px += np.cos(a); py += np.sin(a) * .6; a += R.normal() * .4
    return T
def snow(seed):                                            # 바람결: 짧고 옅은 가로 획만. 큰 얼룩은 반복이 보이므로 넣지 않는다
    T = np.ones((N, N), int); P, R = scatter(40, seed, 13)
    for x, y in P: L = R.integers(4, 11); put(T, x, y, [(i, 0) for i in range(L)] + [(i + 2, -1) for i in range(max(0, L - 5))], 2)
    P, R = scatter(26, seed + 2, 16)
    for x, y in P: L = R.integers(3, 8); put(T, x, y, [(i, 0) for i in range(L)] + [(i + 2, 1) for i in range(max(0, L - 4))], 4)
    P, R = scatter(9, seed + 4, 28)
    for x, y in P: put(T, x, y, [(0, 0)], 3)
    return T
def ice(seed):
    T = np.ones((N, N), int); n = tnoise(5, seed); T[n > .64] = 2; T[n < .3] = 4; R = np.random.default_rng(seed)
    for _ in range(9):
        x, y = R.integers(0, N, 2).astype(float); a = R.random() * 6.28
        for k in range(R.integers(14, 40)):
            T[int(y) % N, int(x) % N] = 3; T[int(y + 1) % N, int(x) % N] = 0; x += np.cos(a); y += np.sin(a) * .7; a += R.normal() * .18
            if R.random() < .06: a += R.choice([-1, 1]) * .9
    return T
def water(seed, fr):                                       # 잔물결 4장: 가로로 긴 물결 조각이 오르내린다
    T = np.ones((N, N), int); P, R = scatter(30, seed, 17)
    for x, y in P:
        ph = R.integers(4); L = R.integers(5, 13); k = (fr + ph) % 4; dx = [0, 1, 2, 1][k]; w = [L, L + 2, L, L - 3][k]
        put(T, x + dx, y, [(i, 0) for i in range(w)], 2); put(T, x + dx + 2, y + 1, [(i, 0) for i in range(max(0, w - 4))], 0)
        if k == 1: put(T, x + dx + 2, y - 1, [(i, 0) for i in range(max(0, w - 6))], 3)
    return T
def furrow(seed, step=9, stub=True):                       # 논 바닥: 줄 맞춘 벼 그루
    T = np.ones((N, N), int); return T
SET = {  # 이름: (무늬, [어두움, 바탕, 밝음, 더 밝음, 다른 바탕])
    'grass_summer': (grass(11), '#44604f #4c6954 #57765b #668563 #486350'), 'grass_spring': (grass(12), '#5a7550 #658159 #728f62 #86a06c #5f7b54'),
    'grass_autumn': (grass(13), '#6a6142 #776e4b #867c55 #998d61 #706746'), 'grass_winter': (grass(14, 70, 30), '#6e6b57 #7a7762 #88846d #99957c #74715d'),
    'dirt': (pebbled(21, 60, 40, 14), '#6b5a46 #776550 #83715a #94826a #715f4b'), 'sand': (dabs(22, 52, 44), '#857657 #928262 #9f8f6e #b0a07d #8b7c5c'),
    'mud': (dabs(23, 64, 40, (3, 7)), '#4c3e32 #594a3b #675645 #7a6853 #524337'), 'snow': (snow(24), '#bcc8d6 #cbd5df #d8e0e8 #eaf0f5 #c4cfda'),
    'ice': (ice(25), '#87a9bb #9dbccb #afcbd7 #d2e4ea #93b3c3'), 'rock': (rocky(26), '#625e58 #74706a #827e76 #959187 #6b6761'),
    'city': (slabs(27, 32, 32, 0), '#726c63 #827c72 #8e887d #a09a8e #7a746a'), 'cobble': (cobble(28), '#5d584f #7b756a #898377 #a09a8c #716b61'),
    'beach': (dabs(29, 60, 46, (2, 6)), '#b09c75 #bfab82 #ccb990 #dccba4 #b8a47b'), 'trench': (dabs(30, 50, 34), '#4a3a2b #574534 #64513e #74604b #504030'),
    'gravel': (pebbled(31, 110, 80, 46), '#5a544c #6b655b #7d766a #938b7d #625c53'), 'ash': (dabs(32, 60, 34), '#3d3835 #4a4440 #58514b #6b635b #433e3a'),
    'soil': (dabs(33, 56, 40), '#584634 #65523e #735f49 #857058 #5e4c39'),
    'paddy_wet': (dabs(34, 20, 26, (4, 10)), '#4c6a66 #587873 #67887f #86a497 #527170'), 'paddy_dry': (pebbled(35, 60, 40, 4), '#7a693f #88764a #978457 #ab986a #816f45'), 'paddy_ice': (ice(36), '#9db4bf #b0c5ce #c0d3da #dfeaee #a6bcc6')}
for f in range(4): SET['water%d' % f] = (water(41, f), '#34647b #3c6f86 #4b8095 #7fabb4 #38697f')
if __name__ == '__main__':
    names = list(SET); cols = 8; rows = -(-len(names) // cols); S = np.zeros((rows * N, cols * N, 3), np.uint8); idx = {}
    for i, n in enumerate(names):
        T, c = SET[n]; pal = np.array([hx(q) for q in c.split()], np.uint8); x, y = i % cols * N, i // cols * N; S[y:y + N, x:x + N] = pal[T]; idx[n] = {'rect': [x, y, N, N], 'pal': c.split()}
    im = Image.fromarray(S).quantize(256, dither=0); os.makedirs(OUT, exist_ok=True); im.save(OUT + '/tex.png', optimize=True)
    json.dump({'_note': '이어 붙는 땅 무늬 128x128 (32px 타일 4x4). 색 순서: 어두움, 바탕, 밝음, 더 밝음, 다른 바탕', '_png': 'ground/tex.png', '_size': [cols * N, rows * N], '_tile': N, **idx}, open(OUT + '/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(S.shape, os.path.getsize(OUT + '/tex.png'))
