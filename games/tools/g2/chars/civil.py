"""민간인 옷에만 있는 것: 저고리 고름(두 가닥과 고)과 치마 밑의 종아리. bake_body.py 가 부른다.
    cut(m)            저고리에서 옛 고름 조각(이어지지 않은 작은 띠)을 떼어 낸다 -> 남길 면, 옛 고름의 점 번호
    goreum(ms, old, k, l)  옷 겉면을 따라 드리운 새 고름 -> 점, 법선, 그림 자리(0..1), 무게, 면
    ribbon_pic(h, w, c0)   고름의 그림(색, 주름, 그늘)
    shins(p, l)       종아리 둘(고리로 만든 대롱) -> 점, 법선, 무게, 면"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import mh, people, strokes
from raster import normals
from rig import *
from scipy.ndimage import gaussian_filter
def cut(m):
    v, t = m['v'], m['tri']; _, j = np.unique(np.round(v, 4), axis=0, return_inverse=True); T = j.ravel()[t]; n = T.max() + 1
    g = coo_matrix((np.ones(len(T) * 3), (T[:, [0, 1, 2]].ravel(), T[:, [1, 2, 0]].ravel())), (n, n)); k, lab = connected_components(g, False); lt = lab[T[:, 0]]; c = np.bincount(lt, minlength=k); small = np.isin(lt, np.where(c < 60)[0]); return t[~small], np.unique(t[small])
def _front(ms, step=.004):
    """옷 겉면(+z 쪽)의 높이를 재는 함수: z(x, y)"""
    S = []
    for m in ms:
        a = m['v'][m['tri']]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); a = a[(fn[:, 2] > 0) & (np.abs(a[:, :, 0]).min(1) < .15)]; e = np.linalg.norm(a[:, 1] - a[:, 0], axis=1) + np.linalg.norm(a[:, 2] - a[:, 0], axis=1); n = np.clip((e / step / 2).astype(int) + 2, 2, 14)
        for q in np.unique(n): i, j = np.meshgrid(np.arange(q + 1), np.arange(q + 1)); k = i + j <= q; b = np.stack([i[k], j[k]], 1) / q; b = np.c_[1 - b.sum(1), b]; S.append(np.einsum('pk,tkj->tpj', b, a[n == q]).reshape(-1, 3))
    S = np.concatenate(S); t = cKDTree(S[:, :2]); return lambda x, y: np.array([max([S[i, 2] for i in t.query_ball_point(p, .007)] or [S[t.query(p)[1], 2]]) for p in np.stack(np.broadcast_arrays(x, y), -1).reshape(-1, 2)]).reshape(np.broadcast(x, y).shape)
def goreum(ms, old, k, l):
    """ms = [저고리, 치마나 바지](이 사람 몸의 것), old = 옛 고름의 점(이 사람), k = 키/1.68"""
    V, N, U, T, b = [], [], [], [], 0; z = _front(ms); top = old[old[:, 1] > old[:, 1].max() - .030 * k]; c = np.array([np.median(old[old[:, 0] < 0, 0]) + .004 * k, np.sort(old[:, 1])[-1] - .012 * k]); nl = dict(near=6, mid=4, far=2)[l]; drop = (old[:, 1].max() - old[:, 1].min())
    def strip(X, Y, W_, lift, u0, u1, close=0.):
        nonlocal b
        X, Y, W_ = (np.asarray(a, float) for a in (X, Y, W_)); d = np.gradient(np.stack([X, Y], 1), axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); p = np.stack([-d[:, 1], d[:, 0]], 1); e = np.stack([np.stack([X, Y], 1) + p * W_[:, None] * s for s in (-.5, .5)], 1); zc = z(e[..., 0], e[..., 1]); zc = zc.max(1, keepdims=True) * .5 + zc * .5
        for _ in range(2): zc[1:-1] = np.maximum(zc[1:-1], (zc[:-2] + zc[2:]) / 2)      # 옷의 오목한 데는 건너뛰고 곧게 늘어진다
        P = np.concatenate([e, (zc + np.asarray(lift)[:, None])[..., None]], -1); n = len(X); f = np.array([[a, a + 1, a + 3, a + 2] for a in range(0, 2 * n - 2, 2)]); t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); q = P.reshape(-1, 3); fn = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); t = t[:, ::-1] if fn[:, 2].sum() < 0 else t
        nn = normals(q, t); nn = nn * np.sign(nn[:, 2:]) + np.stack([np.tile([-.28, .28], n) * np.sign(p[:, 0].mean() or 1), 0 * nn[:, 1], 0 * nn[:, 1]], 1); V.append(q); N.append(nn / np.linalg.norm(nn, axis=1, keepdims=True)); s = np.linspace(u0, u1, n); U.append(np.stack([np.tile([.06, .94], n), np.repeat(s, 2)], 1)); T.append(t + b); b += len(q)
    s = np.linspace(0, 1, nl); w = .030 * k; A, B = max(drop - .012 * k, .20 * k), max(drop + .020 * k, .23 * k)
    strip(c[0] + (.010 + .016 * s + .004 * np.sin(s * 5)) * k, c[1] - A * s * .90, w * (.62 + .46 * np.minimum(s * 3, 1)), .0045 * k + 0 * s, .30, 1.)      # 앞 가닥(짧다)
    strip(c[0] + (-.008 - .010 * s - .005 * np.sin(s * 4)) * k, c[1] - B * s, w * (.62 + .50 * np.minimum(s * 3, 1)), .0065 * k + 0 * s, .30, 1.)
    if l != 'far':
        q = np.linspace(0, 1, 5 if l == 'near' else 3); strip(c[0] + (.004 + .072 * q) * k, c[1] + (.006 + .010 * np.sin(q * np.pi) - .012 * q) * k, w * (.55 + .50 * np.sin(np.pi * np.minimum(q * .62 + .02, .5))), (.0055 + .0050 * np.sin(q * np.pi)) * k, .30, .02)      # 고(한쪽으로 접은 고리)
        strip(np.array([-.014, .001, .016]) * k + c[0], c[1] + np.array([.007, .004, .000]) * k, np.array([.020, .025, .020]) * k, np.array([.0060, .0115, .0070]) * k, .0, .12)      # 매듭
    return np.concatenate(V), np.concatenate(N), np.concatenate(U), np.concatenate(T)
def gweight(v, old, W):
    """새 고름의 무게: 옛 고름의 가까운 점을 따른다"""
    d, i = cKDTree(old).query(v, k=min(6, len(old))); q = 1 / (d + .004) ** 2; q /= q.sum(1, keepdims=True); o = np.einsum('nk,nkb->nb', q, W[i]); return o / o.sum(1, keepdims=True)
def ribbon_pic(h, w, c0, seed=3):
    """세로로 긴 고름 한 폭: 접힌 가장자리, 가운데 접은 자국, 매듭 밑에서 풀리는 잔주름, 끝의 때"""
    v, u = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing='ij'); n = lambda a, b, s: strokes.vn(np.stack([u * a, v * b, 0 * u], -1).reshape(-1, 3), seed + s).reshape(h, w); e = np.minimum(u, 1 - u); H = 1.1 * np.clip(e / .10, 0, 1) - .55 * np.exp(-((u - .5 - .05 * n(1, 4, 1)) / .035) ** 2) + 1.3 * strokes.rg(n(5, 2.2, 2), 1.5) * np.exp(-((v - .30) / .22) ** 2) + .5 * n(4, 9, 3); H = gaussian_filter(H, 1.0)
    gy, gx = np.gradient(H); N = np.stack([-gx * 1.5, gy * 1.5, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); c = np.ones((h, w, 3)) * c0 * (1 + .03 * n(30, 90, 4))[..., None]; c *= (1 - .26 * np.exp(-(e / .045) ** 2) - .10 * np.exp(-((v - .30) / .05) ** 2) - .14 * np.exp(-((u - .5) / .03) ** 2))[..., None]; dirt = np.clip(.55 * strokes.ss(v, .72, 1.) + .25 * n(3, 7, 5), 0, 1)[..., None]; c = c * (1 - dirt * (1 - np.array([.88, .82, .72]))); ao = 255 * (1 - .30 * np.exp(-((v - .13) / .05) ** 2) - .22 * np.exp(-(e / .06) ** 2)); return np.clip(c, 0, 255), (N * .5 + .5) * 255, np.clip(ao, 0, 255)
def shins(pn, l):
    """치마 밑의 종아리: 발목에서 무릎 아래까지. 치마 자락 12cm 위에서 가늘어진다"""
    p = people.get(pn); k = p.rig.height / 1.68; body = np.unique(mh.faces('body')); P, W = p.v[body], p.W[body]; hs = dict(near=(.125, .165, .215, .26, .31), mid=(.125, .18, .24, .31), far=(.13, .27))[l]; m = dict(near=9, mid=6, far=4)[l]; V, Ws, T, b = [], [], [], 0
    for x, sg in (('l', 1), ('r', -1)):
        a, f = p.rig.P[IDX['calf_' + x]], p.rig.P[IDX['foot_' + x]]; Q = P[P[:, 0] * sg > 0]; Qw = W[P[:, 0] * sg > 0]
        for h in hs:
            y = h * k; c = a + (f - a) * (y - a[1]) / (f[1] - a[1]); g = (1 - .62 * strokes.ss(h, .20, .30)) * (.92 + .20 * strokes.ss(h, .125, .165)); q = np.abs(Q[:, 1] - y) < .03 * k; r = Q[q] - c; th = np.arctan2(r[:, 0], r[:, 2]); ra = np.hypot(r[:, 0], r[:, 2]); ph = np.arange(m) / m * 2 * np.pi; R = np.array([np.percentile(ra[np.abs((th - t + np.pi) % (2 * np.pi) - np.pi) < 1.1], 60) for t in ph]) * g
            V.append(np.stack([c[0] + np.sin(ph) * R, 0 * ph + y, c[2] + np.cos(ph) * R], 1)); ws = np.zeros((m, W.shape[1]))
            if h > .24: ws[:, IDX['calf_' + x]] = 1
            else: d, i = cKDTree(Q).query(V[-1], k=4); ws = Qw[i].mean(1); ws /= ws.sum(1, keepdims=True)
            Ws.append(ws)
        for j in range(len(hs) - 1):
            i = np.arange(m); o = b + j * m; i2 = (i + 1) % m; T += [np.stack([o + i, o + i2, o + m + i2], 1), np.stack([o + i, o + m + i2, o + m + i], 1)]
        b += len(hs) * m
    V, T = np.concatenate(V), np.concatenate(T); n = normals(V, T); ax = np.concatenate([np.repeat([[p.rig.P[IDX['calf_' + x]][0], 0, p.rig.P[IDX['calf_' + x]][2]]], len(hs) * m, 0) for x in 'lr']); s = ((n * (V - ax)) * [1, 0, 1]).sum(1)
    if s.sum() < 0: T, n = T[:, ::-1], -n
    return V, n, np.concatenate(Ws), T
