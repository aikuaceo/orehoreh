# pre.mjs 가 낸 세모를 작은 깊이 버퍼로 그린다: /opt/art/bin/python -I pre.py in.json out.png [눈높이] [화각] [내려보기]
import json, sys, numpy as np, math
from PIL import Image
J = json.load(open(sys.argv[1])); P = np.array(J['p']).reshape(-1, 3); N = np.array(J['n']).reshape(-1, 3); C = np.array(J['c']).reshape(len(P), -1); I = np.array(J['i']).reshape(-1, 3); W, H = 1200, 520; ey = float(sys.argv[3]) if len(sys.argv) > 3 else 7; fov = float(sys.argv[4]) if len(sys.argv) > 4 else 34; pit = math.radians(float(sys.argv[5]) if len(sys.argv) > 5 else -8)
q = P - np.array([0, ey, 0]); c, s = math.cos(pit), math.sin(pit); y = q[:, 1] * c - q[:, 2] * s * -1 * -1; z = -(q[:, 2] * c + q[:, 1] * s); y = q[:, 1] * c + (-q[:, 2]) * -s; z = (-q[:, 2]) * c + q[:, 1] * s; f = W / 2 / math.tan(math.radians(fov / 2)); X = W / 2 + q[:, 0] / z * f; Y = H / 2 - y / z * f
Z = np.full((H, W), 1e9); im = np.zeros((H, W, 3)) + np.array([.10, .085, .05]); L = np.array([.66, .55, .30]); L /= np.linalg.norm(L)
sh = np.clip(N @ L, 0, 1) * .9 + .32 + .10 * N[:, 1]; col = C[:, :3] * np.array([.587, .526, .443]) * (sh * C[:, 3] if C.shape[1] > 3 else sh)[:, None]
for a, b, d in I:
    x0, x1 = max(0, int(min(X[a], X[b], X[d]))), min(W - 1, int(max(X[a], X[b], X[d])) + 1); y0, y1 = max(0, int(min(Y[a], Y[b], Y[d]))), min(H - 1, int(max(Y[a], Y[b], Y[d])) + 1)
    if x1 <= x0 or y1 <= y0: continue
    D = (X[b] - X[a]) * (Y[d] - Y[a]) - (X[d] - X[a]) * (Y[b] - Y[a])
    if D >= 0: continue # 뒷면(화면 y 는 아래로)
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); w1 = ((gx - X[a]) * (Y[d] - Y[a]) - (X[d] - X[a]) * (gy - Y[a])) / D; w2 = ((X[b] - X[a]) * (gy - Y[a]) - (gx - X[a]) * (Y[b] - Y[a])) / D; w0 = 1 - w1 - w2; m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0); zz = w0 * z[a] + w1 * z[b] + w2 * z[d]; t = Z[y0:y1 + 1, x0:x1 + 1]; m &= zz < t; t[m] = zz[m]; im[y0:y1 + 1, x0:x1 + 1][m] = (w0[..., None] * col[a] + w1[..., None] * col[b] + w2[..., None] * col[d])[m]
Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(sys.argv[2])
