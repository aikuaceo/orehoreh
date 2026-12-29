"""모래주머니 더미 천 흉내(PBD): 모래를 채운 자루를 한 층씩 떨어뜨려 눌리고 주름지게 만든다. 블렌더 없이 돈다.
쓰기: nice -n 10 /opt/art/bin/python -I bag_sim.py <이름…>   → art/g2env/sim/<이름>.npz (verts, normals, uv, bag, faces) → bl/nest.py 가 읽는다
원점 = 눈(y=0), 앞 = -Z. 더미 = [층][자루]=(x, z, yaw, 채움, 묶은 목?)"""
import sys, math, time, numpy as np
from scipy.spatial import cKDTree
OUT = '/work/games/art/g2env/sim/'
L0, W0, NU, NV = .66, .40, 32, 20
VMAX = W0 ** 3 * (L0 / (math.pi * W0) - .142 * (1 - 10 ** (-L0 / W0)))
def topo():
    top = np.arange((NU + 1) * (NV + 1)).reshape(NU + 1, NV + 1); bot = top.copy(); n = top.size
    for i in range(1, NU):
        for j in range(1, NV): bot[i, j] = n; n += 1
    con = {}
    def add(a, b, r, k):
        if a != b: con.setdefault((min(a, b), max(a, b)), (r, k))
    du, dv = L0 / NU, W0 / NV
    for S in (top, bot):
        for i in range(NU + 1):
            for j in range(NV + 1):
                if i < NU: add(S[i, j], S[i + 1, j], du, 1.)
                if j < NV: add(S[i, j], S[i, j + 1], dv, 1.)
                if i < NU and j < NV: add(S[i, j], S[i + 1, j + 1], math.hypot(du, dv), .35); add(S[i + 1, j], S[i, j + 1], math.hypot(du, dv), .35)
                if i < NU - 1: add(S[i, j], S[i + 2, j], 2 * du, .10)
                if j < NV - 1: add(S[i, j], S[i, j + 2], 2 * dv, .10)
    groups = []; used = []
    for (a, b), (r, k) in sorted(con.items(), key=lambda t: (-t[1][1], t[1][0], t[0])): # 겹치지 않는 묶음으로 나누기
        for g, u in zip(groups, used):
            if a not in u and b not in u: g.append((a, b, r, k)); u.add(a); u.add(b); break
        else: groups.append([(a, b, r, k)]); used.append({a, b})
    F = []
    for i in range(NU):
        for j in range(NV):
            a, b, c, d = top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1]; F += [(a, d, c), (a, c, b)]; a, b, c, d = bot[i, j], bot[i + 1, j], bot[i + 1, j + 1], bot[i, j + 1]; F += [(a, b, c), (a, c, d)]
    uv = np.zeros((n, 2)); ij = np.zeros((n, 2)); side = np.zeros(n)
    for S, s in ((top, 1), (bot, -1)):
        for i in range(NU + 1):
            for j in range(NV + 1): uv[S[i, j]] = (i * du, j * dv); ij[S[i, j]] = (i / NU, j / NV); side[S[i, j]] = 0 if (S[i, j] == top[i, j] and s < 0) else s
    return n, [np.array(g) for g in groups], np.array(F), uv, ij, side, top, bot
N, GR, FA, UV, IJ, SIDE, TOP, BOT = topo()
def rot(yaw): c, s = math.cos(yaw), math.sin(yaw); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def smoothn(r, n, k): # 매끄러운 잡음
    a = r.normal(size=(5, 4)); u = IJ * (np.array([4, 3])); i = np.minimum(u.astype(int), [3, 2]); f = u - i; g = lambda di, dj: a[i[:, 0] + di, i[:, 1] + dj]; return k * ((g(0, 0) * (1 - f[:, 0]) + g(1, 0) * f[:, 0]) * (1 - f[:, 1]) + (g(0, 1) * (1 - f[:, 0]) + g(1, 1) * f[:, 0]) * f[:, 1])
class Pile:
    def __init__(s, seed=1, ground=None): s.r = np.random.default_rng(seed); s.p = np.zeros((0, 3)); s.v = np.zeros((0, 3)); s.nb = 0; s.vol = []; s.tie = []; s.ground = ground or (lambda x, z: np.full_like(x, -1.05)); s.frozen = 0
    def add(s, x, y, z, yaw, fill=.60, tie=False, pitch=0):
        e = np.sin(np.pi * np.clip(IJ[:, 0], 0, 1)) ** .5 * np.sin(np.pi * np.clip(IJ[:, 1], 0, 1)) ** .5; hh = .075 * e; q = np.stack([(IJ[:, 0] - .5) * L0 * .86, SIDE * hh + smoothn(s.r, N, .012), (.5 - IJ[:, 1]) * W0 * .84], 1); q[:, 1] += q[:, 0] * math.tan(pitch); s.p = np.concatenate([s.p, q @ rot(yaw).T + np.array([x, y, z])]); s.v = np.concatenate([s.v, np.zeros((N, 3))]); s.nb += 1; s.vol.append(fill * VMAX); s.tie.append(tie); s.build()
    def build(s): off = np.arange(s.nb)[:, None] * N; s.G = [((g[:, 0].astype(int)[None] + off).ravel(), (g[:, 1].astype(int)[None] + off).ravel(), np.tile(g[:, 2], s.nb)[:, None], np.tile(g[:, 3], s.nb)[:, None]) for g in GR]; s.F = (FA[None] + off[:, :, None]).reshape(-1, 3)
    def normals(s):
        P = s.p; a, b, c = P[s.F[:, 0]], P[s.F[:, 1]], P[s.F[:, 2]]; fn = np.cross(b - a, c - a); n = np.zeros_like(P); 
        for k in range(3):
            for d in range(3): n[:, d] += np.bincount(s.F[:, k], fn[:, d], len(P))
        return n, fn
    def step(s, dt=1 / 60, it=9, grav=-6., damp=.93, mu=.55):
        s.v[:, 1] += grav * dt; s.v *= damp; old = s.p.copy(); s.p = s.p + s.v * dt; T = len(FA)
        for q in range(it):
            for i, j, r, k in s.G: d = s.p[i] - s.p[j]; l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; e = (l - r) / l; e = np.where(e < 0, e * .55, e) * k * .5 * d; s.p[i] -= e; s.p[j] += e
            n, fn = s.normals(); a = s.p[s.F[:, 0]]; vol = (a * fn).sum(1).reshape(s.nb, T).sum(1) / 6; g = n / 6.; g2 = (g * g).sum(1).reshape(s.nb, N).sum(1); lam = (np.array(s.vol) - vol) / (g2 + 1e-12); s.p += np.repeat(np.clip(lam, -30, 30), N)[:, None] * g * .8
            for b in range(s.nb):
                if s.tie[b]: R = b * N + TOP[NU - 3]; R2 = b * N + BOT[NU - 3]; ids = np.unique(np.concatenate([R, R2])); c = s.p[ids].mean(0); d = s.p[ids] - c; l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; s.p[ids] = c + d * np.minimum(1, (.030 + .4 * np.maximum(0, l - .030)) / l)
            if q % 3 == 2: s.collide(old, mu)
        s.v = (s.p - old) / dt; sp = np.linalg.norm(s.v, axis=1, keepdims=True); s.v *= np.minimum(1, 1.2 / (sp + 1e-9)); return float(sp.mean())
    def collide(s, old, mu):
        gy = s.ground(s.p[:, 0], s.p[:, 2]); u = s.p[:, 1] < gy; s.p[u, 1] = gy[u]; t = s.p[u] - old[u]; s.p[u, 0] -= t[:, 0] * mu; s.p[u, 2] -= t[:, 2] * mu
        if s.nb < 2: return
        n, _ = s.normals(); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; P = s.p.reshape(s.nb, N, 3); lo, hi = P.min(1) - .012, P.max(1) + .012; tr = [None] * s.nb; D = np.zeros_like(s.p); W = np.zeros(len(s.p)); m = .0055
        for a in range(s.nb):
            for b in range(s.nb):
                if a == b or (lo[a] > hi[b]).any() or (hi[a] < lo[b]).any(): continue
                w = np.nonzero(((P[a] > lo[b]) & (P[a] < hi[b])).all(1))[0]
                if not len(w): continue
                if tr[b] is None: tr[b] = cKDTree(P[b])
                d, i = tr[b].query(P[a][w], distance_upper_bound=.07); ok = np.isfinite(d); w = w[ok]; i = i[ok]; nn = n[b * N + i]; e = ((P[a][w] - P[b][i]) * nn).sum(1); h = e < m; 
                if not h.any(): continue
                w, i, nn, e = w[h], i[h], nn[h], np.minimum(m - e[h], .02); A, B = a * N + w, b * N + i; c = nn * e[:, None] * .5; np.add.at(D, A, c); np.add.at(W, A, 1); np.add.at(D, B, -c); np.add.at(W, B, 1)
        k = W > 0; s.p[k] += D[k] / np.maximum(1, W[k] * .8)[:, None]; t = s.p[k] - old[k]; s.p[k] -= t * mu * .5
def top_at(P, x, z, r=.12):
    if not len(P.p): return float(P.ground(np.array([x]), np.array([z]))[0])
    d = np.hypot(P.p[:, 0] - x, P.p[:, 2] - z) < r; g = float(P.ground(np.array([x]), np.array([z]))[0]); return max(g, float(np.percentile(P.p[d, 1], 90)) if d.any() else g)
def run(name, layers, seed=1, ground=None, settle=46, last=60, it=9):
    t0 = time.time(); P = Pile(seed, ground); r = P.r
    for li, lay in enumerate(layers):
        ys = [max(top_at(P, x + dx * math.cos(yw), z - dx * math.sin(yw)) for dx in (-.18, 0, .18)) for x, z, yw, *_ in lay]
        for (x, z, yw, *o), y in zip(lay, ys): P.add(x, y + .085, z, yw + r.normal() * .03, o[0] if o else r.uniform(.52, .66), o[1] if len(o) > 1 else False)
        for k in range(last if li == len(layers) - 1 else settle): sp = P.step(it=it)
        print(name, 'layer', li, 'bags', P.nb, 'speed %.3f' % sp, 'top %.3f' % P.p[:, 1].max(), '%.0fs' % (time.time() - t0), flush=True)
    n, _ = P.normals(); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; np.savez_compressed(OUT + name + '.npz', p=P.p.astype('f4'), n=n.astype('f4'), uv=UV.astype('f4'), ij=IJ.astype('f4'), side=SIDE.astype('i1'), top=TOP, bot=BOT, nb=P.nb, tie=np.array(P.tie))
H = math.pi / 2
def arc(z0, curve): return lambda x: z0 + curve * x * x
def piles(which):
    r = np.random.default_rng(5); f = arc(-1.56, .13)
    def row(xs, yawf, dz=0, fill=None, tie=None): return [(x + r.normal() * .012, f(x) + dz + r.normal() * .012, yawf(x) + r.normal() * .06, fill or r.uniform(.52, .66), bool(tie and r.random() < tie)) for x in xs]
    head = lambda x: H - x * .22; stretch = lambda x: -x * .24; hs = lambda a, b, d: np.arange(a, b, d)
    P = {
        'single': (([(0, 0, 0, .60, True)], [(.02, 0, H, .56, False)]), dict(ground=lambda x, z: np.zeros_like(x))),
        'bags': ((row(hs(-1.72, 1.75, .345), head), row(hs(-1.55, 1.6, .52), stretch, .10) + row(hs(-1.5, 1.6, .56), stretch, -.22), row(hs(-1.72, 1.75, .345), head, 0, None, .3), row([-1.52, -.98, -.44, .12, .70, 1.24], stretch, .06), row([-1.50, -1.13, -.79, 1.02, 1.38], head, 0, None, .3)), dict(ground=lambda x, z: np.full_like(x, -1.08))),
        'low': ((row(hs(-1.72, 1.75, .345), head), row(hs(-1.5, 1.6, .53), stretch, .08) + row(hs(-1.3, 1.6, .57), stretch, -.24), row([-1.55, -1.2, -.86, -.50, .98, 1.34, 1.66], head, 0, None, .3)), dict(ground=lambda x, z: np.full_like(x, -1.06))),
        'lip': (([(-1.40, -1.42, .3, .6), (-.86, -1.55, .12, .58), (-.30, -1.62, -.1, .5), (.34, -1.60, .06, .55), (.92, -1.52, -.16, .6), (1.46, -1.38, -.34, .62)], [(-1.62, -1.26, .5, .6), (-1.10, -1.50, .2, .6, True), (1.20, -1.46, -.24, .58), (1.66, -1.22, -.5, .6)], [(-1.36, -1.38, .34, .55), (1.44, -1.34, -.4, .52)]), dict(ground=lambda x, z: -.80 + .03 * np.sin(x * 3.1 + 1) + .10 * np.clip(np.abs(x) - .8, 0, 1))),
        'sill': (([(-.60, -1.24, .10, .60), (.02, -1.26, -.12, .54, True)], [(-.86, -1.22, H + .2, .58), (-.44, -1.24, H - .2, .5)]), dict(ground=lambda x, z: np.full_like(x, -.565))),
        'few': (([(-.40, -1.42, .3, .58), (.18, -1.50, -.08, .60), (.74, -1.44, -.22, .55, True)], [(-.12, -1.46, .12, .56), (.98, -1.38, H - .4, .5)]), dict(ground=lambda x, z: np.full_like(x, -.98) + .02 * np.sin(x * 4))),
    }; return P[which]
if __name__ == '__main__':
    for w in sys.argv[1:]: a, k = piles(w); run(w, a, **k)
