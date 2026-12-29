# 잎이 있는 수양버들 두 그루(그림판 g2env_b_willow): 줄기 → 큰 가지 → 갈래마다 늘어진 실가지와 잎.  /opt/art/bin/python -I willow.py [미리보기.jpg]
# 한 칸 512 px = 9.6 m. 빛깔은 풀빛에 가까운 가운데 값이라 물들임(tint)으로 여름·가을을 만든다. 색 _a.webp(알파), 법선 _n.jpg(절반), 자리표 .json
import numpy as np, os, sys, json, math
from PIL import Image, ImageDraw
G = os.environ.get('OUT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..')) + '/g2/assets/env/veg/'
W, H, K, M = 512, 480, 4, 9.6; S = W * K / M
def px(x, y): return ((x + M / 2) * S, H * K - 6 * K - y * S)
def clampc(c): return tuple(int(max(0, min(1, v)) * 255) for v in c)
def nrm(v): L = math.sqrt(sum(q * q for q in v)) or 1; return tuple(int((q / L * .5 + .5) * 255) for q in v)
class Pic:
    def __init__(s): s.c = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0)); s.n = Image.new('RGB', (W * K, H * K), (128, 168, 220)); s.dc = ImageDraw.Draw(s.c); s.dn = ImageDraw.Draw(s.n)
    def poly(s, P, col, n): Q = [px(*p) for p in P]; s.dc.polygon(Q, fill=clampc(col) + (255,)); s.dn.polygon(Q, fill=nrm(n))
def limb(p, P, w0, w1, col, sh):  # 둥근 가지: 세로로 세 띠(어둠·가운데·밝음)
    n = len(P) - 1
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[i + 1]; L = math.hypot(x1 - x0, y1 - y0) or 1; tx, ty = -(y1 - y0) / L, (x1 - x0) / L; a, b = w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n
        for j in range(4): u, v = j / 2 - 1, (j + 1) / 2 - 1; m = (u + v) / 2; g = sh * (.62 + .42 * max(0, 1 - abs(m + .35)) + .10 * math.sin(i * 5.1 + j * 2.7)); p.poly([(x0 + tx * a * u / 2, y0 + ty * a * u / 2), (x1 + tx * b * u / 2, y1 + ty * b * u / 2), (x1 + tx * b * v / 2, y1 + ty * b * v / 2), (x0 + tx * a * v / 2, y0 + ty * a * v / 2)], [c * g for c in col], (tx * m, ty * m + .15, .8))
def curve(x0, y0, x1, y1, sag, r, n=9): return [(x0 + (x1 - x0) * t + r.normal(0, .035), y0 + (y1 - y0) * t + sag * math.sin(math.pi * t) + r.normal(0, .03)) for t in np.linspace(0, 1, n)]
def strand(p, x, y, out, L, col, sh, r, dens=1.0):  # 실가지 하나: 조금 바깥으로 휘었다가 곧장 처진다. 잎은 길쭉하고 아래로 누워 있다
    n = max(6, int(L / .10)); X, Y = x, y; A = out * r.uniform(.8, 1.3); w = r.normal(0, .06); pts = []
    for i in range(n): A *= .80; A += w * .12; X += math.sin(A) * .10; Y -= math.cos(A) * .10 * (1 if i > 2 else .55); pts.append((X, Y, A))
    for i in range(0, n - 1, 2): a, b = pts[i], pts[min(n - 1, i + 2)]; p.poly([(a[0] - .006, a[1]), (b[0] - .005, b[1]), (b[0] + .005, b[1]), (a[0] + .006, a[1])], [.30 * sh, .27 * sh, .13 * sh], (0, .2, .9))
    for i in range(n):
        x0, y0, a = pts[i]; t = i / n
        for s in (-1, 1):
            if r.random() > dens * (.98 - .25 * t): continue
            l = r.uniform(.13, .21) * (1 - .3 * t); q = a + s * r.uniform(.22, .62); wd = l * r.uniform(.15, .22); dx, dy = math.sin(q), -math.cos(q); tx, ty = -dy, dx; g = sh * r.uniform(.78, 1.22) * (1 - .22 * t); c = [v * g for v in col]; m = (x0 + dx * l * .45, y0 + dy * l * .45); e = (x0 + dx * l, y0 + dy * l)
            p.poly([(x0, y0), (m[0] - tx * wd / 2, m[1] - ty * wd / 2), e], [v * .84 for v in c], (-.35 + s * .25, .30, .8)); p.poly([(x0, y0), e, (m[0] + tx * wd / 2, m[1] + ty * wd / 2)], [v * 1.10 for v in c], (.35 + s * .25, .30, .8))
def tree(seed, lean=0.0, wide=1.0, Hc=8.6, arcs=54, gap=1.0):
    r = np.random.default_rng(seed); p = Pic(); BK = (.30, .255, .20); GR = [(.40, .43, .17), (.44, .46, .19), (.36, .40, .16), (.48, .47, .21)]; R = 3.9 * wide
    dome = lambda u: (Hc - .15) * (1 - abs(u) ** 2.2 * .46) * (1 + .035 * math.sin(u * 7 + seed)); top = (lean * 2.4, 2.35); limbs = []
    for i, u in enumerate([-.96, -.68, -.40, -.14, .14, .40, .66, .94]): u += r.normal(0, .05); L = (top[0] * .7 + u * R * .66, dome(u) * r.uniform(.84, .96)); limbs.append(curve(top[0] + u * .10, top[1] - r.uniform(0, .35), L[0], L[1], .60 * abs(u), r))
    A = []  # 활처럼 휜 잔가지: (깊이, 점들)
    for i in range(arcs):
        l = limbs[i % len(limbs)]; q = l[r.integers(4, 9)] if i >= len(limbs) * 2 else l[-1]; out = 1 if q[0] - top[0] * .7 + r.normal(0, 1.1) > 0 else -1; reach = r.uniform(.50, 1.60) * (1 if i >= len(limbs) * 2 else .75); lift = r.uniform(.25, .85); x1 = q[0] + out * reach; u1 = min(1, abs(x1 - top[0] * .6) / R); y1 = min(q[1] - r.uniform(.05, .9), dome(u1) - .1)
        A.append((r.random(), [(q[0] + (x1 - q[0]) * t, min(q[1] + (y1 - q[1]) * t + lift * math.sin(math.pi * t) * (1 - .3 * t), dome(min(1, abs(q[0] + (x1 - q[0]) * t - top[0] * .6) / R)) + r.normal(0, .05))) for t in np.linspace(0, 1, 12)], reach, out))
    A.sort(key=lambda q: -q[0]); back = [q for q in A if q[0] >= .45]; front = [q for q in A if q[0] < .45]
    def spray(q, dim):  # 잔가지 하나와 거기 매달린 갈래들. 갈래와 갈래 사이는 하늘이 보이게 띄운다
        z, P, reach, out = q; lit = dim * (1.14 - .55 * z); c0 = GR[r.integers(4)]; limb(p, P, .055, .015, BK, .85 * dim); t = r.uniform(.02, .12)
        while t < 1.03:
            tt = min(.999, t); k = tt * 11; i = int(k); f = k - i; x, y = P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f; u = min(1, abs(x - top[0] * .6) / R); low = r.uniform(.45, 2.3) + .9 * (1 - u) * r.random(); Lk = max(.5, (y - low) * (r.uniform(.50, 1.0) if r.random() < .72 else r.uniform(.2, .5))); g = lit * r.uniform(.80, 1.20) * (1 + .10 * out * -1)
            for j in range(r.integers(2, 6)): c = [a * r.uniform(.9, 1.1) for a in c0]; strand(p, x + r.normal(0, .055), y + r.normal(0, .05), out * .55 * (1 - tt * .4) + r.normal(0, .16), Lk * r.uniform(.72, 1.06), c, g * r.uniform(.9, 1.1), r, .82)
            t += gap * r.uniform(.14, .34) / reach
    for q in back: spray(q, .62)
    limb(p, [(0, -.1), (lean * .5, .8), (lean * 1.3, 1.6), (top[0], top[1] + .1)], .74, .52, BK, 1.0)
    for i in range(14): a = r.uniform(-.34, .34); h = r.uniform(.1, 2.0); p.poly([(lean * h + a * .62, h), (lean * h + a * .62 + .02, h + r.uniform(.2, .5)), (lean * h + a * .62 + .04, h)], [v * r.uniform(.45, .7) for v in BK], (0, .2, .9))
    for e in (-1, 1): limb(p, curve(e * .20, .42, e * .62, -.08, .05, r, 4), .26, .10, BK, .9)
    for i, Lm in enumerate(limbs):
        limb(p, Lm, .28, .06, BK, .92)
        for j in range(3): q = Lm[r.integers(4, 8)]; s = 1 if r.random() < .5 else -1; limb(p, curve(q[0], q[1], q[0] + s * r.uniform(.5, 1.2), q[1] + r.uniform(.1, .7), .1, r, 5), .08, .03, BK, .85)
    for q in front: spray(q, 1.0)
    return p
def down(c, n):
    a = np.asarray(c, np.float32) / 255; a[..., :3] *= a[..., 3:]; c = np.dstack([np.asarray(Image.fromarray(a[..., i]).resize((W, H), Image.BOX)) for i in range(4)]); al = c[..., 3:]; avg = c[..., :3].sum((0, 1)) / al.sum()
    return np.dstack([np.where(al > .02, c[..., :3] / np.maximum(al, .02), avg), np.clip(al * 1.25, 0, 1)]), np.asarray(n.resize((W, H), Image.BOX), np.float32) / 255, avg
out = np.zeros((H, W * 2, 4), np.float32); on = np.zeros((H, W * 2, 3), np.float32); idx = {}
for i, a in enumerate([(3, .10, 1.0, 8.2), (11, -.14, .92, 7.6)]):
    c, n, avg = down(*(lambda q: (q.c, q.n))(tree(*a))); out[:, i * W:(i + 1) * W] = c; on[:, i * W:(i + 1) * W] = n; al = c[..., 3]; ys = np.where(al.max(1) > .3)[0]; idx['willow_' + 'ab'[i]] = dict(uv=[i * .5, 0, .5, 1], w=round(M, 2), h=round(H / W * M, 2), avg=[round(float(v), 3) for v in avg]); print(idx['willow_' + 'ab'[i]], 'cover', round(float(al.mean()), 2), 'top', ys[0])
I = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), 'RGBA'); I.save(G + 'g2env_b_willow_a.tmp.webp', quality=78, method=6, alpha_quality=82); Image.fromarray((on * 255).astype(np.uint8)).resize((W, H // 2), Image.BOX).save(G + 'g2env_b_willow_n.tmp.jpg', quality=74); json.dump(idx, open(G + 'g2env_b_willow.tmp.json', 'w'))
if len(sys.argv) > 1: bg = Image.new('RGB', I.size, (150, 165, 175)); bg.paste(I.convert('RGB'), (0, 0), I.getchannel('A')); bg.save(sys.argv[1], quality=92)
for e in ('_a.%s.webp', '_n.%s.jpg', '.%s.json'): os.replace(G + 'g2env_b_willow' + e % 'tmp', G + 'g2env_b_willow' + e.replace('.%s', ''))  # 다른 사람이 읽는 동안 반쪽 파일이 보이지 않게
print({f: os.path.getsize(G + f) for f in ('g2env_b_willow_a.webp', 'g2env_b_willow_n.jpg', 'g2env_b_willow.json')})
