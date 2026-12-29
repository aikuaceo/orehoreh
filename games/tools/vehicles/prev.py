# prev.py — 블렌더와 브라우저 없이 numpy 만으로 모양을 바로 그려 본다(몇 초): python -I prev.py <id> out.jpg "35,10;90,3;150,12" [--res 900x520] [--cols 2] [--at x,y,z] [--zoom 1] [--fov 34] [--hide a,b]
import sys, os, math, time; os.environ['DRY'] = '1'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, build as B
from PIL import Image
COL = dict(paint=(92, 94, 66), metal=(120, 118, 112), rubber=(42, 41, 40), canvas=(126, 120, 92), wood=(128, 100, 68), woodp=(96, 92, 68), glass=(40, 52, 58), clear=(150, 170, 176), black=(34, 34, 34), dark=(20, 20, 20), track=(84, 76, 66), wheel=(86, 86, 62), cast=(88, 88, 64), lamp=(220, 214, 190), lampred=(170, 40, 30), exhaust=(92, 62, 44), cable=(70, 66, 58), brass=(176, 140, 70), gunmetal=(58, 58, 58), seat=(100, 90, 66), burlap=(150, 132, 96), navy=(112, 120, 126), deck=(92, 96, 98), house=(136, 142, 146), alu=(184, 186, 186), aluw=(190, 192, 192), hullb=(110, 50, 40), yellow=(206, 160, 40), red=(150, 40, 30), leather=(96, 66, 44), jerry=(84, 86, 60), rope=(170, 150, 110), flag=(236, 236, 230), eng=(120, 120, 114), dial=(30, 30, 30), drum=(80, 70, 56), strap=(120, 108, 78), grille=(30, 30, 30))
def draw(v, yaw, pitch, W, H, at=None, zoom=1, fov=34, hide=(), man=True, ss=2):
    P = []; N = []; T = []; C = []; n = 0; bs = {k: c[0] for k, c in v.paint.get('base', {}).items()}
    b = v.buffers(local=False); keep = np.array([v.pieces[i].node not in hide for i in b['piece']]); tri = b['tri'][keep]; pc = b['piece'][keep]
    pos, nrm = b['pos'], b['nrm']; col = np.array([v.pieces[i].opt.get('color') or bs.get(v.pieces[i].mat) or COL.get(v.pieces[i].mat, (140, 120, 140)) for i in range(len(v.pieces))], float)[pc] / 255; clear = np.array([v.pieces[i].mat == 'clear' for i in pc])
    lo, hi = pos.min(0), pos.max(0); c = np.array(at if at else (lo + hi) / 2, float); R = np.linalg.norm(hi - lo) / 2; W2, H2 = W * ss, H * ss; f = H2 / 2 / math.tan(math.radians(fov / 2)); th = min(math.radians(fov / 2), math.atan(math.tan(math.radians(fov / 2)) * W / H)); d = R * 1.02 / math.sin(th) / zoom
    if man:      # 1.75 m 사람 상자
        x0, z0 = lo[0] - .9, lerp_(lo[2], hi[2], .72); g0 = 0 if v.info.get('ground', True) and v.info.get('kind') != 'plane' else lo[1]; q = np.array([(x, y, z) for x in (x0 - .22, x0 + .22) for y in (g0, g0 + 1.75) for z in (z0 - .14, z0 + .14)]); fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        for k in fs: nn = np.cross(q[k[1]] - q[k[0]], q[k[2]] - q[k[0]]); nn /= np.linalg.norm(nn); j = len(pos); pos = np.vstack([pos, q[list(k)]]); nrm = np.vstack([nrm, [nn] * 4]); tri = np.vstack([tri, [(j, j + 1, j + 2), (j, j + 2, j + 3)]]); col = np.vstack([col, [(.62, .28, .22)] * 2]); clear = np.append(clear, [False, False])
    a, p = math.radians(yaw), math.radians(pitch); F = -np.array([math.sin(a) * math.cos(p), math.sin(p), math.cos(a) * math.cos(p)]); eye = c - F * d; Rt = np.cross(F, (0, 1, 0)); Rt /= np.linalg.norm(Rt); U = np.cross(Rt, F)
    q = pos - eye; X, Y, Z = q @ Rt, q @ U, q @ F; sx = W2 / 2 + f * X / Z; sy = H2 / 2 - f * Y / Z; zb = np.full((H2, W2), 1e9); im = np.zeros((H2, W2, 3)); g = np.linspace(.78, .62, H2)[:, None, None] * np.array([1.0, 1.02, 1.03]); im[:] = g; hz = H2 / 2 - f * math.tan(-p) if abs(p) < 1.2 else -1
    sun = np.array([.45, .78, .44]); sun /= np.linalg.norm(sun); S = np.stack([sx, sy], 1)[tri]; ZT = Z[tri]; NT = nrm[tri]; ar = (S[:, 1, 0] - S[:, 0, 0]) * (S[:, 2, 1] - S[:, 0, 1]) - (S[:, 1, 1] - S[:, 0, 1]) * (S[:, 2, 0] - S[:, 0, 0]); ok = (ZT.min(1) > .05) & (abs(ar) > 1e-6) & (S[:, :, 0].max(1) > 0) & (S[:, :, 0].min(1) < W2) & (S[:, :, 1].max(1) > 0) & (S[:, :, 1].min(1) < H2)
    # 삼각형마다 화면 넓이에 맞춰 점을 뿌리고, 화소마다 가장 가까운 점을 고른다(반복문 없음)
    I = np.nonzero(ok)[0]; cnt = np.minimum(np.ceil(np.abs(ar[I]) * .5 * 4.6 + 2), 4e5).astype(int); rg = np.random.default_rng(1)
    for cl in (False, True):
        J0 = I[clear[I] == cl]; m0 = cnt[clear[I] == cl]
        if not len(J0): continue
        cs = np.cumsum(m0); part = (cs // 1500000).astype(int)
        for q_ in np.unique(part):
            J = J0[part == q_]; m = m0[part == q_]
            k = np.repeat(J, m); u = rg.random(len(k)); w = rg.random(len(k)); fl = u + w > 1; u[fl] = 1 - u[fl]; w[fl] = 1 - w[fl]; t0 = 1 - u - w; px = (S[k, 0, 0] * t0 + S[k, 1, 0] * u + S[k, 2, 0] * w).astype(int); py = (S[k, 0, 1] * t0 + S[k, 1, 1] * u + S[k, 2, 1] * w).astype(int); z = 1 / (t0 / ZT[k, 0] + u / ZT[k, 1] + w / ZT[k, 2])
            g_ = (px >= 0) & (px < W2) & (py >= 0) & (py < H2); k, u, w, t0, px, py, z = (a_[g_] for a_ in (k, u, w, t0, px, py, z)); idx = py * W2 + px; g_ = z < zb.ravel()[idx] - 1e-4; k, u, w, t0, z, idx = (a_[g_] for a_ in (k, u, w, t0, z, idx)); od = np.lexsort((z, idx)); idx = idx[od]; first = np.append(True, idx[1:] != idx[:-1]); od = od[first]; idx = idx[first]; k = k[od]
            nn = t0[od][:, None] * NT[k, 0] + u[od][:, None] * NT[k, 1] + w[od][:, None] * NT[k, 2]; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; back = (nn @ F) > .15; nn[back] *= -1; L = np.clip(nn @ sun, 0, 1) * .85 + .30 + .22 * nn[:, 1]; h = np.clip(nn @ ((sun - F) / np.linalg.norm(sun - F)), 0, 1) ** 24 * .22; c3 = np.clip(col[k] * L[:, None] + h[:, None], 0, 1); c3[back] = c3[back] * .6 + (.12, 0, .10)      # 뒷면은 자줏빛
            fl3 = im.reshape(-1, 3)
            if cl: fl3[idx] = fl3[idx] * .65 + c3 * .35
            else:
                fl3[idx] = c3; zb.ravel()[idx] = z[od]
                from scipy.ndimage import minimum_filter as mf, distance_transform_edt as dt      # 작은 구멍 메우기
                hole = (zb > 1e8) & (mf(zb, 3) < 1e8) & (mf((zb > 1e8).astype(np.uint8) * 0 + (zb < 1e8), 1) == 0); near = np.sum([np.roll(zb < 1e8, r_, a_) for r_, a_ in ((1, 0), (-1, 0), (1, 1), (-1, 1))], 0) >= 3; hole &= near
                if hole.any(): ii = dt(zb > 1e8, return_distances=False, return_indices=True); im[hole] = im[ii[0][hole], ii[1][hole]]; zb[hole] = zb[ii[0][hole], ii[1][hole]]
    from scipy.ndimage import gaussian_filter as gf           # 오목한 곳을 어둡게(화면 깊이 차이)
    big = np.where(zb > 1e8, d * 1.4, zb); r = max(2, 5 * ss); occ = np.clip((big - gf(big, r)) / (R * .10), 0, 1); im *= (1 - .55 * occ ** .7)[:, :, None]; e = abs(big - gf(big, 1.0)) / (R * .04); im *= (1 - .22 * np.clip(e * 1.5 - .5, 0, 1))[:, :, None]
    return np.asarray(Image.fromarray((np.clip(im, 0, 1) ** (1 / 1.15) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS))
def lerp_(a, b, k): return a + (b - a) * k
if __name__ == '__main__':
    A = sys.argv[1:]; o = {A[i][2:]: A[i + 1] for i in range(len(A)) if A[i].startswith('--')}; id, out, vs = A[:3]; W, H = map(int, o.get('res', '900x520').split('x')); t = time.time(); v = B.model(id)
    for q in v.pieces: q.m = q.m
    V = [tuple(map(float, x.split(','))) for x in vs.split(';')]; at = tuple(map(float, o['at'].split(','))) if 'at' in o else None; I = [draw(v, a, b, W, H, at, float(o.get('zoom', 1.5)), float(o.get('fov', 34)), tuple(o.get('hide', '').split(','))) for a, b in V]; c = int(o.get('cols', 1 if len(I) < 2 else 2)); rows = [np.hstack(I[i:i + c] + [np.zeros_like(I[0])] * (c - len(I[i:i + c]))) for i in range(0, len(I), c)]; Image.fromarray(np.vstack(rows)).save(out, quality=88); print(out, f'{time.time() - t:.1f}s')
