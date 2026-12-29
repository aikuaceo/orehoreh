# untext.py — 다 칠한 그림에서 글자 하나를 둘레 색으로 메워 지운다: python -I untext.py <id> "A-12" [--dry crop.png]
# 좌우가 나눠 쓰는 판에 적힌 번호가 한쪽에서 뒤집혀 보일 때, 전체를 다시 칠하지 않고 고치는 길이다(textcheck.py 가 찾아 준다).
import os, sys, pickle; os.environ['DRY'] = '1'; os.environ['LITE'] = '1'; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, build as B, vpaint
from scipy.ndimage import gaussian_filter, binary_dilation, map_coordinates
id, word = sys.argv[1:3]; crop = sys.argv[4] if '--dry' in sys.argv else None; v = pickle.load(open(f'{B.CA}/{id}.pkl', 'rb')); f = f'{B.CA}/{id}_tex.npz'; z = dict(np.load(f)); C = z['c']; R = C.shape[0]; vpaint.find_font(); m = vpaint.layout(v, R)
M = np.zeros(R * R, bool); PI = np.full(R * R, -1); PI[m.idx] = m.piece; PI = PI.reshape(R, R); hit = set()
for d in v.decals:
    if d.get('text') != word: continue
    a = vpaint.decal_mask(d, m.dens); nn = np.array(d['n'], float); nn /= np.linalg.norm(nn); u = np.array(d.get('up', (0, 1, 0)), float); u -= nn * np.dot(u, nn); u /= np.linalg.norm(u); rr = np.cross(u, nn); hh = d['h']; ww = d.get('w', hh * a.shape[1] / a.shape[0]); q = m.p - np.array(d['at'], np.float32); x = q @ rr / ww + .5; y = .5 - q @ u / hh; h = q @ nn
    s = (x > 0) & (x < 1) & (y > 0) & (y < 1) & (np.abs(h) < d.get('depth', .25)) & (m.n @ nn > d.get('nmin', .35))
    if d.get('node'): s &= np.array([p.node == d['node'] for p in v.pieces])[m.piece]
    s = np.nonzero(s)[0]
    if not len(s): continue
    k = map_coordinates(a, [y[s] * a.shape[0] - .5, x[s] * a.shape[1] - .5], order=1, mode='constant'); w = s[k > .03]; M[m.idx[w]] = True; hit |= set(np.unique(m.piece[w]).tolist())
M = M.reshape(R, R); print(id, word, '글자 칸', int(M.sum()), '판', hit); assert M.any()
S = np.isin(PI, list(hit)); G = binary_dilation(M, iterations=2) & S; ys, xs = np.nonzero(G); y0, y1, x0, x1 = max(0, ys.min() - 40), min(R, ys.max() + 41), max(0, xs.min() - 40), min(R, xs.max() + 41)
A = C[y0:y1, x0:x1].astype(np.float32); g = G[y0:y1, x0:x1]; ok = (S[y0:y1, x0:x1] & ~g).astype(np.float32); out = np.zeros_like(A); W = np.zeros(g.shape, np.float32)
for sg, wt in ((3, 1.0), (8, .02), (20, .0004)):      # 가까운 색을 먼저, 모자라면 먼 색으로 메운다
    for j in range(3): out[..., j] += wt * gaussian_filter(A[..., j] * ok, sg)
    W += wt * gaussian_filter(ok, sg)
low = out / np.maximum(W, 1e-9)[..., None]; n2 = np.maximum(gaussian_filter(ok, 3), 1e-6); hf = A - np.stack([gaussian_filter(A[..., j] * ok, 3) / n2 for j in range(3)], 2)
best = None                                            # 잔무늬는 옆자리에서 옮겨 온다: 글자와 겹치지 않는 가장 가까운 자리
for r in range(6, 40, 2):
    for dy, dx in ((r, 0), (-r, 0), (0, r), (0, -r)):
        o2 = np.roll(ok, (dy, dx), (0, 1))[g].mean()
        if best is None or o2 > best[0] + .02: best = (o2, dy, dx)
print('잔무늬 자리', best); T = np.roll(hf, best[1:], (0, 1)) * np.roll(ok, best[1:], (0, 1))[..., None]; e = np.clip(gaussian_filter(g.astype(np.float32), .8) * 1.6, 0, 1)[..., None] * S[y0:y1, x0:x1, None]; N = np.clip(A * (1 - e) + (low + T) * e, 0, 255)
if crop:
    from PIL import Image; I = np.concatenate([A, N], 0 if A.shape[1] > A.shape[0] else 1).astype(np.uint8); Image.fromarray(I).resize((I.shape[1] * 4, I.shape[0] * 4), Image.NEAREST).save(crop)
else:
    from scipy.ndimage import distance_transform_edt
    C = C.copy(); C[y0:y1, x0:x1] = (N + .5).astype(np.uint8); ii = distance_transform_edt(PI < 0, return_distances=False, return_indices=True); z['c'] = C[ii[0], ii[1]]      # 판 둘레의 여분 칸도 새 색으로
    np.savez(f + '.n.npz', **z); os.replace(f + '.n.npz', f); v.decals = [d for d in v.decals if d.get('text') != word]; g = f'{B.CA}/{id}.pkl'; pickle.dump(v, open(g + '.n', 'wb')); os.replace(g + '.n', g); print('고침', f)
