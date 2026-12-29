"""무기고·준비 화면의 소총 옆모습(투명 배경)을 블렌더 없이 그린다(셈 몇 초).  /opt/art/bin/python -I tools/g2/ui/rifle_flat.py <m1903a4|m1c|unertl> <out.png>
   그다음 art_pack.py rifle <id> <out.png> → art_index.mjs. 더 좋은 그림은 rifle_still.py(블렌더)."""
import sys, os, json, base64, time; import numpy as np; from PIL import Image
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); name, out = sys.argv[1], sys.argv[2]; YAW = np.radians(14); W = 2160; t0 = time.time()
j = json.load(open(G + f'/g2/assets/view/{name}.json')); b = base64.b64decode(j['b64']); im = lambda s, c: np.asarray(Image.open(G + f'/g2/assets/view/{name}{s}.jpg').convert('RGB'), np.float32) / 255
C, Nm, R = im('_c', 1) ** 2.2, im('_n', 0) * 2 - 1, im('_m', 0); V, UV, F, LENS, n0 = [], [], [], [], 0
for g in j['meta']['groups']:
    q = np.frombuffer(b, np.uint16, g['pos'][1], g['pos'][0]).reshape(-1, 4)[:, :3] / 65535; v = np.array(g['min']) + q * np.array(g['ext']); uv = np.frombuffer(b, np.uint16, g['uv'][1], g['uv'][0]).reshape(-1, 2) / 65535; f = np.frombuffer(b, np.uint16, g['idx'][1], g['idx'][0]).reshape(-1, 3).astype(int)
    V.append(v); UV.append(uv); F.append(f + n0); LENS.append(np.full(len(f), g['name'] != 'body' and 'lens' in g['name'])); n0 += len(v)
V, UV, F, LENS = np.concatenate(V), np.concatenate(UV), np.concatenate(F), np.concatenate(LENS); print(name, [g['name'] for g in j['meta']['groups']], len(F))
# 총구(-Z)가 왼쪽: 보는 이는 +X 쪽에서 약간 앞으로 돌아 본다. x' = z 방향, y' = 위, z' = 보는 이 쪽
cy, sy = np.cos(YAW), np.sin(YAW); X = V[:, 2] * cy + V[:, 0] * sy; Y = V[:, 1]; Z = V[:, 0] * cy - V[:, 2] * sy; P = np.stack([X, Y, Z], 1)
key = np.round(V, 5); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); fl = np.linalg.norm(fn, axis=1, keepdims=True); fu = fn / np.maximum(fl, 1e-12)
# 각진 모서리는 살린다: 면마다 꼭짓점 법선을 비슷한 방향의 이웃 면으로만 고른다
vn = np.zeros((inv.max() + 1, 3)); np.add.at(vn, inv[F].ravel(), np.repeat(fn, 3, 0)); vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12); CN = vn[inv[F]]; CN = np.where((CN * fu[:, None]).sum(-1, keepdims=True) > .72, CN, fu[:, None])
lo, hi = P.min(0), P.max(0); s = W * .965 / (hi[0] - lo[0]); H = int((hi[1] - lo[1]) * s + W * .035) + 2; px = (P[:, 0] - lo[0]) * s + W * .0175; py = H - ((P[:, 1] - lo[1]) * s + W * .0175); D = np.full((H, W), -1e9, np.float32); TI = np.full((H, W), -1, np.int32); B1 = np.zeros((H, W), np.float32); B2 = np.zeros((H, W), np.float32)
for i, (a, c, d) in enumerate(F):
    x0, y0, x1, y1, x2, y2 = px[a], py[a], px[c], py[c], px[d], py[d]; ar = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
    if abs(ar) < 1e-6: continue
    u0, u1, w0, w1 = max(0, int(np.ceil(min(x0, x1, x2) - .5))), min(W - 1, int(max(x0, x1, x2) - .5)), max(0, int(np.ceil(min(y0, y1, y2) - .5))), min(H - 1, int(max(y0, y1, y2) - .5))
    if u0 > u1 or w0 > w1: continue
    gx, gy = np.arange(u0, u1 + 1) + .5, (np.arange(w0, w1 + 1) + .5)[:, None]; l1 = ((gx - x0) * (y2 - y0) - (gy - y0) * (x2 - x0)) / ar; l2 = ((x1 - x0) * (gy - y0) - (y1 - y0) * (gx - x0)) / ar; m = (l1 >= -1e-5) & (l2 >= -1e-5) & (l1 + l2 <= 1.00001)
    if not m.any(): continue
    z = P[a, 2] + l1 * (P[c, 2] - P[a, 2]) + l2 * (P[d, 2] - P[a, 2]); S = np.s_[w0:w1 + 1, u0:u1 + 1]; m &= z > D[S]; D[S][m] = z[m]; TI[S][m] = i; B1[S][m] = l1[m]; B2[S][m] = l2[m]
yy, xx = np.nonzero(TI >= 0); ti = TI[yy, xx]; l1, l2 = B1[yy, xx][:, None], B2[yy, xx][:, None]; l0 = 1 - l1 - l2; f = F[ti]; uv = UV[f[:, 0]] * l0 + UV[f[:, 1]] * l1 + UV[f[:, 2]] * l2; N = CN[ti, 0] * l0 + CN[ti, 1] * l1 + CN[ti, 2] * l2; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); N[N[:, 2] < 0] *= -1
def tex(T): h, w = T.shape[:2]; return T[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)]
# 접선: 삼각형의 uv 기울기에서
e1, e2 = P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]; d1, d2 = UV[f[:, 1]] - UV[f[:, 0]], UV[f[:, 2]] - UV[f[:, 0]]; dt = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; dt = np.where(np.abs(dt) < 1e-12, 1e-12, dt)[:, None]; T = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / dt; T -= N * (T * N).sum(1, keepdims=True); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); Bt = np.cross(N, T) * np.sign(dt); nm = tex(Nm); N = T * nm[:, :1] - Bt * nm[:, 1:2] + N * nm[:, 2:3]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
c, r = tex(C).copy(), tex(R); ao, ro, me = r[:, :1], np.clip(r[:, 1:2], .12, 1), r[:, 2:3]; ln = LENS[ti]; c[ln] = (.01, .014, .03); ro[ln] = .08; me[ln] = 0; Vw = np.array([0, .06, 1.]); Vw /= np.linalg.norm(Vw)
def lit(d, col, p): d = np.array(d, float); d /= np.linalg.norm(d); h = d + Vw; h /= np.linalg.norm(h); nl = np.clip((N * d).sum(1, keepdims=True), 0, 1); nh = np.clip((N * h).sum(1, keepdims=True), 0, 1); a = ro ** 2; dd = a * a / (np.pi * (nh * nh * (a * a - 1) + 1) ** 2); f0 = .04 + (c - .04) * me; return (c * (1 - me) / np.pi + f0 * np.minimum(dd, 24) * .25) * nl * np.array(col) * p
up = N[:, 1:2] * .5 + .5; sky = np.array([.55, .68, .78]) * up + np.array([.16, .14, .11]) * (1 - up); f0 = .04 + (c - .04) * me; rv = 2 * (N @ Vw)[:, None] * N - Vw; ru = np.clip(rv[:, 1:2] * .5 + .5, 0, 1); env = np.array([.62, .76, .86]) * ru ** 2 + .10
L = c * (1 - me) * sky * ao * 1.0 + f0 * env * ao * (1.25 - .6 * ro) + lit((-.55, .85, .75), (1., .97, .92), 5.2) * ao + lit((.75, .45, -.30), (1., .62, .34), 4.) + lit((-.8, .25, -.35), (.6, .84, 1.), 3.) + lit((.2, -.6, .9), (.8, .9, 1.), .6)
L *= 1.28; L = L * (2.51 * L + .03) / (L * (2.43 * L + .59) + .14); A = np.zeros((H, W, 4), np.float32); A[yy, xx, :3] = np.clip(L, 0, 1); A[yy, xx, 3] = 1; h2, w2 = H // 2, W // 2; A = A[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2, 4).mean((1, 3)); al = A[..., 3:]; rgb = np.where(al > 0, A[..., :3] / np.maximum(al, 1e-6), 0) ** (1 / 2.2)
Image.fromarray((np.concatenate([rgb, al], -1) * 255 + .5).astype(np.uint8), 'RGBA').save(out); print('ok', out, (w2, h2), round(time.time() - t0, 1), 's')
