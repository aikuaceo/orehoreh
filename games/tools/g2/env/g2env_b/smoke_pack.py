# 구운 연기 셋(npz)을 그림 두 장과 자리표로 묶는다. python smoke_pack.py <npz…> <출력 앞이름> <높이px>
import numpy as np, sys, json, os
from PIL import Image
*F, OUT, H = sys.argv[1:]; H = int(H); cells, A, L, x = [], [], [], 0
for f in F:
    d = np.load(f); h, w = d['a'].shape; W = int(round(w * H / h)); rs = lambda c: np.clip(np.asarray(Image.fromarray(d[c].astype(np.float32)).resize((W, H), Image.LANCZOS)), 0, 1); q = np.sqrt
    # 기둥이 있는 폭만 잘라 넣는다
    a = rs('a'); use = np.where((a > .02).any(0))[0]; i0, i1 = max(0, use[0] - 3), min(W, use[-1] + 4); c = (i0 + i1) / 2 / W - .5
    A.append(np.stack([a, q(rs('f')), q(rs('b'))], 2)[:, i0:i1]); L.append(np.stack([q(rs('r')), q(rs('l')), q(rs('u'))], 2)[:, i0:i1]); cells.append(dict(x=x, w=(i1 - i0) / W * float(d['W']), n=i1 - i0, c=round(float(c), 4))); x += i1 - i0
W = x; js = [dict(u0=round(c['x'] / W, 5), u1=round((c['x'] + c['n']) / W, 5), v0=0, v1=1, w=round(c['w'], 4), c=c['c']) for c in cells]
sv = lambda T, n, q: Image.fromarray((np.concatenate(T, 1) * 255 + .5).astype(np.uint8)).save(n, quality=q, method=6)
sv(A, OUT + '_a.webp', 88); sv(L, OUT + '_l.webp', 84); json.dump(dict(cells=js, h=H), open(OUT + '.json', 'w')); print(W, H, js, [os.path.getsize(OUT + e) // 1024 for e in ('_a.webp', '_l.webp')])
