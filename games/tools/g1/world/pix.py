# 모형 → 도트 그림. 카메라: 직교, 내려다보는 각 50도. 빛: 왼쪽 위.
import ctypes, os, numpy as np
from PIL import Image
import mesh, mats
_L = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'core.so'))
_f = np.ctypeslib.ndpointer(np.float32, flags='C'); _i = np.ctypeslib.ndpointer(np.int32, flags='C')
_L.raster.argtypes = [_f, _i, ctypes.c_int, ctypes.c_int, ctypes.c_int, _f, _i, _f]; _L.raster.restype = None
_L.occl.argtypes = [_f, _f, ctypes.c_int, _f, ctypes.c_int, _f, ctypes.c_int, _i, ctypes.c_int, ctypes.c_float, ctypes.c_float, ctypes.c_int, _f]; _L.occl.restype = None
ELEV = np.radians(50); SY, CY = np.sin(ELEV), np.cos(ELEV)           # 땅의 세로 줄임, 높이 줄임
def nrm(v): v = np.array(v, float); return v / np.linalg.norm(v)
LSH = nrm([-.50, -.26, .84])                                         # 그림자를 만드는 빛(왼쪽 위 뒤)
LKEY = nrm([-.52, .22, .83])                                         # 색 단계를 정하는 빛(앞면도 조금 받게)
def hemi(n=28, seed=1):                                              # 고르게 퍼진 위쪽 방향들
    i = np.arange(n) + .5; z = i / n; r = np.sqrt(1 - z * z); a = np.pi * (1 + 5 ** .5) * i; return np.stack([np.cos(a) * r, np.sin(a) * r, z * .92 + .08], 1).astype(np.float32)
HEMI = hemi()
def occl(P, N, D, V, F, res=1.0, bias=.8, cosw=1):
    P = np.ascontiguousarray(P, np.float32); N = np.ascontiguousarray(N, np.float32); D = np.ascontiguousarray(np.atleast_2d(D), np.float32); out = np.ones(len(P), np.float32)
    if len(P) and len(F): _L.occl(P, N, len(P), D, len(D), np.ascontiguousarray(V, np.float32), len(V), np.ascontiguousarray(F, np.int32), len(F), res, bias, cosw, out)
    return out

def normals(m):
    a, b, c = m.V[m.F[:, 0]], m.V[m.F[:, 1]], m.V[m.F[:, 2]]; fn = np.cross(b - a, c - a); L = np.linalg.norm(fn, axis=1, keepdims=True); un = fn / np.maximum(L, 1e-9)
    vn = np.zeros_like(m.V); s = m.sm
    # 부드러운 면은 위치가 같은 점끼리 법선을 모은다(먼저 바깥을 보도록 맞춘 뒤)
    if s.any():
        for k in range(3): np.add.at(vn, m.F[s, k], fn[s])
        vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
        k = np.abs(m.N0).sum(1) > 0; vn[k] = m.N0[k]
    return un, vn

def render(m, scale=1.0, ss=4, pad=3, lines=1.0, ao=1.0, shadow=True, sink=0.0, sh_alpha=(.36, .20), light=1.0, clip=None, detail=None, outline=True, tint=None, ground=True, key=None, thr=3.2, hi=1, snow=0.0, burn=0.0, stamps=None, occ=None):
    """돌려주는 값: dict(img RGBA, ax, ay, shadow RGBA, sax, say, z(깊이), P(위치))"""
    m = m.copy(); m.V = m.V * scale
    V = m.V; fx = ss; sx = V[:, 0]; sy = V[:, 1] * SY - V[:, 2] * CY; dp = V[:, 1] * CY + V[:, 2] * SY
    x0, x1, y0, y1 = int(np.floor(sx.min())) - pad, int(np.ceil(sx.max())) + pad, int(np.floor(sy.min())) - pad, int(np.ceil(sy.max())) + pad
    if clip: x0, y0, x1, y1 = clip
    W, H = x1 - x0, y1 - y0; pv = np.stack([(sx - x0) * ss, (sy - y0) * ss, dp], 1).astype(np.float32)
    z = np.full(W * H * ss * ss, -1e9, np.float32); idb = np.full(W * H * ss * ss, -1, np.int32); ba = np.zeros(2 * W * H * ss * ss, np.float32)
    F = np.ascontiguousarray(m.F, np.int32); _L.raster(np.ascontiguousarray(pv), F, len(F), W * ss, H * ss, z, idb, ba); ba = ba.reshape(-1, 2)
    on = np.nonzero(idb >= 0)[0]; t = idb[on]; w0, w1 = ba[on, 0:1], ba[on, 1:2]; w2 = 1 - w0 - w1
    if sink > 0: pass
    f = m.F[t]; P = V[f[:, 0]] * w0 + V[f[:, 1]] * w1 + V[f[:, 2]] * w2
    un, vn = normals(m); N = un[t].copy(); s = m.sm[t]
    if s.any():
        q = vn[f[s, 0]] * w0[s] + vn[f[s, 1]] * w1[s] + vn[f[s, 2]] * w2[s]; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); N[s] = q
    cam = np.array([0, CY, SY]); fl = ((un[t] @ cam) < 0) & (np.abs(m.N0[f[:, 0]]).sum(1) == 0); N[fl] *= -1                  # 언제나 보는 쪽을 향하게
    K = LKEY if key is None else nrm(key); d = N @ K
    OV, OF = (V, m.F) if occ is None else (np.vstack([V, occ.V * scale]), np.vstack([m.F, occ.F + len(V)]))      # occ: 그리지는 않고 그늘만 지우는 물체(포탑 등)
    A = occl(P, N, HEMI, OV, OF, res=max(.6, min(1.5, 1.0)), bias=1.1) if ao else np.ones(len(P), np.float32)
    Sx = np.ones(len(P), np.float32)
    if shadow: Sx = occl(P, N, np.stack([LSH, nrm(LSH + [.05, .03, 0]), nrm(LSH - [.05, .03, 0])]), OV, OF, res=1.6, bias=1.3, cosw=0); Sx = np.where((N @ LSH) < .02, .55, Sx)
    lit = np.where(d > 0, .34 + .47 * d, .34 + .25 * d) * light
    A2 = 1 - ao * (1 - np.clip(A * 1.18, 0, 1)) * .72
    sh = lit * A2 * (1 - .24 * (1 - np.clip(Sx, 0, 1)) * np.clip(d * 1.5 + .35, 0, 1))
    # ── 큰 픽셀로 모으기 ──
    M = m.mat[t]; G = m.grp[t]; nm = len(mats.RAMP)
    pyx = (on // (W * ss)) // ss * W + (on % (W * ss)) // ss; keep = np.array([1 + 3 * q['keep'] for q in mats.FLAG], np.float32)
    cnt = np.bincount(pyx, minlength=W * H).astype(np.float32); kw = np.bincount(pyx, weights=keep[M], minlength=W * H)
    used = np.unique(M); best = np.full(W * H, -1); bw = np.zeros(W * H)
    for q in used:
        c = np.bincount(pyx[M == q], minlength=W * H) * keep[q]; b = c > bw; best[b] = q; bw[b] = c[b]
    op = (kw >= ss * ss * .5) & (best >= 0)
    mine = best[pyx] == M; ssum = np.bincount(pyx[mine], weights=sh[mine], minlength=W * H); sc = np.bincount(pyx[mine], minlength=W * H); shade = ssum / np.maximum(sc, 1)
    # 대표 표본: 픽셀 가운데에 가장 가까운, 고른 재질의 점
    ox = (on % (W * ss)) % ss - (ss - 1) / 2; oy = (on // (W * ss)) % ss - (ss - 1) / 2; dist = ox * ox + oy * oy + np.where(mine, 0, 1e3) + ox * .01 + oy * .013
    order = np.lexsort((dist, pyx)); first = np.ones(len(order), bool); first[1:] = pyx[order][1:] != pyx[order][:-1]; rep = np.full(W * H, -1); rep[pyx[order[first]]] = order[first]
    px = np.nonzero(op)[0]; r = rep[px]; R = dict(P=P[r], N=N[r], t=t[r])
    P0 = m.P0[f[r, 0]] * w0[r] + m.P0[f[r, 1]] * w1[r] + m.P0[f[r, 2]] * w2[r]; UV = m.UV[f[r, 0]] * w0[r] + m.UV[f[r, 1]] * w1[r] + m.UV[f[r, 2]] * w2[r]
    under = best[px].copy(); snk = np.zeros(len(px), bool)
    if snow > 0:                                                      # 위를 보는 면에 눈을 얹는다
        q = R['N'][:, 2] + .16 * mesh.noise3(P0, .13, 5) + .10 * mesh.noise3(P0, .4, 6); k = (q > .92 - .42 * snow) & (A[r] > .5); best[px[k]] = mesh.MATS['snow_s']; snk = k
    if burn > 0:                                                      # 그을린 자리
        q = mesh.noise3(P0, .035, 17) * .7 + mesh.noise3(P0, .11, 18) * .3; k = q > .75 - 1.1 * burn; best[px[k]] = mesh.MATS['char_v' if burn > .9 else 'char']
        if burn > .9: q2 = mesh.noise3(P0, .06, 23) * .7 + mesh.noise3(P0, .19, 24) * .3; best[px[k & (q2 > .20)]] = mesh.MATS['rust_v']; best[px[k & (q2 < -.42)]] = mesh.MATS['ash_v']
    mp = best[px]; off = np.zeros(len(px)); bias = np.array([q['bias'] for q in mats.FLAG])[mp]
    for q in np.unique(mp):
        fn = mats.TEX[q]
        if fn is not None: k = mp == q; off[k] = fn(UV[k, 0], UV[k, 1], P0[k], R['N'][k]) * (detail if detail is not None else 1.0)
    for q in np.unique(under[snk]):                                   # 눈 밑의 결(기왓골, 이엉)이 옅게 비친다
        fn = mats.TEX[q]
        if fn is not None: k = snk & (under == q); o_ = fn(UV[k, 0], UV[k, 1], P0[k], R['N'][k]); n_ = mesh.noise3(P0[k], .05, 9); off[k] = np.where(o_ < -.65, np.where(n_ > -.25, -1, 0), 0)
    img = lambda v, fill=0, dt=float: (lambda a: (a.__setitem__(px, v), a.reshape(H, W))[1])(np.full(W * H, fill, dt))
    Mi = img(mp, -1, int); Gi = img(G[r], -1, int); Zi = img(z[on][r], -1e9); Ni = np.zeros((W * H, 3)); Ni[px] = R['N']; Ni = Ni.reshape(H, W, 3); Li = img(m.ln[t[r]], 0, int)
    base = shade[px] * 5; tn = np.floor(np.clip(base + bias, .15, 4.35)); O = op.reshape(H, W)
    T = img(tn, 0, int)
    # 외톨이 정리(무늬를 넣기 전에): 둘레와 톤이 모두 다른 점은 둘레에 맞춘다
    orp = np.array([q['orphan'] for q in mats.FLAG] + [0])
    for _ in range(2):
        same = np.zeros((H, W), int); tot = np.zeros((H, W), int); acc = np.zeros((H, W))
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            q = np.roll(np.roll(T, dy, 0), dx, 1); g = np.roll(np.roll(Gi, dy, 0), dx, 1); mm = np.roll(np.roll(Mi, dy, 0), dx, 1); ok = (g == Gi) & (mm == Mi) & O; same += ok & (q == T); tot += ok; acc += np.where(ok, q, 0)
        fix = (same == 0) & (tot >= 2) & (orp[Mi] > 0); T = np.where(fix, np.round(acc / np.maximum(tot, 1)).astype(int), T)
    Tf = T + 0.0; Tf.ravel()[px] = np.clip(T.ravel()[px] + np.where(np.abs(off) >= .5, np.round(off), 0), 0, 4); T = Tf.astype(int)
    # 모서리 밝게: 밝은 면이 아래·오른쪽의 어두운 면과 만나는 줄
    ed = np.array([q['edge'] for q in mats.FLAG] + [0]); bri = Ni @ K
    if hi:
        E = np.zeros((H, W), bool)
        for dy, dx in ((-1, 0), (0, -1)):
            nb = np.roll(np.roll(bri, dy, 0), dx, 1); g = np.roll(np.roll(Gi, dy, 0), dx, 1); zz = np.roll(np.roll(Zi, dy, 0), dx, 1); nn = np.roll(np.roll(Ni, dy, 0), dx, 1)
            E |= (g == Gi) & O & (np.sum(nn * Ni, 2) < .82) & (bri > nb + .12) & (np.abs(zz - Zi) < 3) & (bri > .35)
        T = np.where(E & (ed[Mi] > 0), np.minimum(T + 1, 4), T)
    # 안쪽 선: 앞 물체에 가려지는 쪽 픽셀을 짙게
    LN = np.zeros((H, W), bool)
    if lines:
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            q = np.roll(np.roll(Zi, dy, 0), dx, 1); g = np.roll(np.roll(Gi, dy, 0), dx, 1); l = np.roll(np.roll(Li, dy, 0), dx, 1); oo = np.roll(np.roll(O, dy, 0), dx, 1)
            LN |= O & oo & (Li > 0) & (l > 0) & (((q - Zi) > thr) | ((g != Gi) & ((q - Zi) > 1.1)) | ((g != Gi) & (l == 2) & (q > Zi)))
    RA = np.array(mats.RAMP); C = np.zeros((H, W, 4), np.uint8); c = RA[np.maximum(Mi, 0), T]; out = np.array(mats.OUT, float)
    dark = RA[np.maximum(Mi, 0), 0]; c = np.where(LN[..., None], dark * .62 + out * .38, c)
    if tint is not None: c = c * np.array(tint)
    C[..., :3] = np.clip(np.round(c), 0, 255); C[..., 3] = np.where(O, 255, 0)
    if outline:                                                       # 바깥 테두리 1px
        fo = np.array([q['out'] for q in mats.FLAG] + [0]); no_ = np.array([q['noout'] for q in mats.FLAG] + [0]) > 0; col = np.zeros((H, W, 3)); any_ = np.zeros((H, W), bool)
        for dy, dx in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            o = np.roll(np.roll(O, dy, 0), dx, 1); mm = np.roll(np.roll(Mi, dy, 0), dx, 1); use = o & ~O & ~any_ & ~no_[mm]; k = fo[mm][..., None]; col = np.where(use[..., None], out * (1 - k) + RA[np.maximum(mm, 0), 0] * k, col); any_ |= use
        C[any_, :3] = np.clip(np.round(col[any_] * (np.array(tint) if tint is not None else 1)), 0, 255); C[any_, 3] = 255
    for st in stamps or []:                                           # 다 그린 뒤 찍는 작은 글씨·무늬: (3차원 자리, 픽셀 무늬, 색들)
        (qx, qy, qz), pat, cols = st; u, v = int(round(qx * scale - x0)), int(round(qy * scale * SY - qz * scale * CY - y0)); h_, w_ = len(pat), max(len(l) for l in pat)
        for j, l in enumerate(pat):
            for i, ch in enumerate(l):
                if ch in cols and 0 <= v - h_ // 2 + j < H and 0 <= u - w_ // 2 + i < W: C[v - h_ // 2 + j, u - w_ // 2 + i, :3] = mats.hx(cols[ch]); C[v - h_ // 2 + j, u - w_ // 2 + i, 3] = 255
    res = dict(img=C, ax=-x0, ay=-y0, z=Zi, W=W, H=H, x0=x0, y0=y0)
    if ground:
        ns = np.array([q.get('nosh', 0) for q in mats.FLAG])[m.mat] == 0; res.update(ground_shadow(OV, np.vstack([m.F[ns], OF[len(m.F):]]) if not ns.all() else OF, sh_alpha))       # nosh: 안테나처럼 가늘어 그림자를 지우는 것
    return res

def ground_shadow(V, F, alpha=(.36, .20), contact=True):
    """땅에 지는 그림자: 2단 투명도의 먹색 그림"""
    hz = np.clip(V[:, 2], 0, None); ex = V[:, 0] - LSH[0] / LSH[2] * hz; ey = V[:, 1] - LSH[1] / LSH[2] * hz
    x0, x1 = int(np.floor(min(ex.min(), V[:, 0].min()))) - 4, int(np.ceil(max(ex.max(), V[:, 0].max()))) + 4; y0, y1 = int(np.floor(min(ey.min(), V[:, 1].min()) * SY)) - 4, int(np.ceil(max(ey.max(), V[:, 1].max()) * SY)) + 4
    W, H = x1 - x0, y1 - y0; s = 2; gx, gy = np.meshgrid((np.arange(W * s) + .5) / s + x0, ((np.arange(H * s) + .5) / s + y0) / SY); P = np.stack([gx.ravel(), gy.ravel(), np.full(gx.size, .05)], 1); N = np.tile([0, 0, 1.], (len(P), 1))
    D = np.stack([LSH, nrm(LSH + [.03, .02, 0]), nrm(LSH - [.03, .02, 0])]); S = 1 - occl(P, N, D, V, F, res=1.6, bias=.2, cosw=0); S = S.reshape(H, s, W, s).mean((1, 3))
    a = np.where(S > .72, alpha[0], np.where(S > .28, alpha[1], 0))
    if contact:
        A = occl(P[::1], N, HEMI[::2], V, F, res=1.0, bias=.2).reshape(H, s, W, s).mean((1, 3)); a = np.maximum(a, np.where(A < .5, alpha[1], 0))
    C = np.zeros((H, W, 4), np.uint8); C[..., :3] = (18, 14, 20); C[..., 3] = np.round(a * 255); C[a == 0] = 0
    ys, xs = np.nonzero(a)
    if len(ys) == 0: return dict(shadow=None, sax=0, say=0)
    y, x = ys.min(), xs.min(); C = C[y:ys.max() + 1, x:xs.max() + 1]; return dict(shadow=C, sax=-x0 - x, say=-y0 - y)

def trim(r):
    C = r['img']; ys, xs = np.nonzero(C[..., 3]); y, x = ys.min(), xs.min(); r['img'] = C[y:ys.max() + 1, x:xs.max() + 1]; r['ax'] -= x; r['ay'] -= y; return r
def save(C, path): Image.fromarray(C).save(path)
def compose(r, bg=(92, 116, 92), pad=12, k=1):
    """그림자와 그림을 바탕 위에 합쳐 본다"""
    I = r['img']; S = r.get('shadow'); L = max(r['ax'], r.get('sax') or 0) + pad; T = max(r['ay'], r.get('say') or 0) + pad
    Rr = max(I.shape[1] - r['ax'], (S.shape[1] - r['sax']) if S is not None else 0) + pad; B = max(I.shape[0] - r['ay'], (S.shape[0] - r['say']) if S is not None else 0) + pad
    im = Image.new('RGBA', (int(L + Rr), int(T + B)), tuple(bg) + (255,))
    if S is not None: im.alpha_composite(Image.fromarray(S), (int(L - r['sax']), int(T - r['say'])))
    im.alpha_composite(Image.fromarray(I), (int(L - r['ax']), int(T - r['ay']))); return im.resize((im.width * k, im.height * k), 0) if k > 1 else im
def sheet(ims, cols=6, bg=(60, 70, 60), gap=6):
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]; W = max(sum(i.width + gap for i in r) for r in rows); H = sum(max(i.height for i in r) + gap for r in rows); out = Image.new('RGBA', (W, H), tuple(bg) + (255,)); y = 0
    for r in rows:
        x = 0
        for i in r: out.paste(i, (x, y)); x += i.width + gap
        y += max(i.height for i in r) + gap
    return out
