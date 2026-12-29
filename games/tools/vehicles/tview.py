# tview.py — 텍스처까지 입힌 모습을 브라우저·블렌더 없이 바로 본다(rast.c 를 gcc 로 미리 묶어 둠): python -I tview.py <id>[:burnt] out.jpg "35,12;90,4;150,18;20,40" [--res 900x520] [--cols 2] [--at x,y,z] [--zoom 1.5] [--fov 34] [--hide a,b] [--sea 1] [--sun -40,48] [--rot turret:y:20,gun:x:-5]
#  재료: cache/<id>.pkl(모양) + cache/<id>_tex.npz(색·거칠기·법선). 앞 = +z(원본 축). 보라색 = 뒤집힌 면
import sys, os, math, time, ctypes, pickle; os.environ['DRY'] = '1'; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
from PIL import Image
import vkit
CA = os.path.dirname(os.path.dirname(H)) + '/art/vehicles/cache'; so = ctypes.CDLL(CA + '/rast.so'); fp = lambda a: np.ascontiguousarray(a, np.float32).ctypes.data_as(ctypes.c_void_p)
def load(id):
    if id.endswith(':code'):                  # 모양 코드에서 바로(텍스처 없이 재질 색만). 모서리 깎기 전 모습
        import build as B, prev as V; v = B.model(id.split(':')[0]); bs = {k: c[0] for k, c in v.paint.get('base', {}).items()}; v.flat = np.array([q.opt.get('color') or bs.get(q.mat) or V.COL.get(q.mat, (140, 120, 140)) for q in v.pieces], np.float32) / 255; z = np.zeros((4, 4, 3), np.uint8); return v, z, z, z
    burnt = id.endswith(':burnt'); id = id.split(':')[0]; v = pickle.load(open(f'{CA}/{id}.pkl', 'rb')); z = np.load(f'{CA}/{id}_tex.npz'); c, o, n = z['c'], z['orm'], z['n']
    if burnt: c = np.load(f'{CA}/{id}_burnt.npz')['c']; o = o.copy(); o[..., 1] = np.maximum(o[..., 1], 215); o[..., 2] = 0
    return v, c, o, n
def view(D, yaw, pitch, W, H, at=None, zoom=1.5, fov=34, hide=(), sea=0, sun=(-40, 48), ss=2, man=True, ground=None):
    v, c, o, n = D; b = v.buffers(local=False); nodes = [p.node for p in v.pieces]; keep = np.array([nodes[i] not in hide for i in b['piece']]); T = b['tri'][keep].astype(np.int32); pc = b['piece'][keep]; P, N, U = b['pos'].astype(np.float32), b['nrm'].astype(np.float32), b['uv'].astype(np.float32); mats = [p.mat for p in v.pieces]; F = np.array([1 if mats[i] == 'clear' else 3 if v.pieces[i].opt.get('nocull') else 0 for i in range(len(mats))], np.uint8)[pc]; TC = np.zeros((len(T), 3), np.float32)
    if hasattr(v, 'flat'): TC = v.flat[pc]; F = np.where(F == 0, 4, F).astype(np.uint8)
    lo, hi = P.min(0), P.max(0); ctr = np.array(at if at else (lo + hi) / 2, float); Rr = np.linalg.norm(hi - lo) / 2; plane = v.info.get('kind') == 'plane'; gy = ground if ground is not None else (0.0 if not plane else float(lo[1]) - .02)
    if man:
        x0, z0 = lo[0] - .9, lo[2] + (hi[2] - lo[2]) * .72
        for (x1, x2, y1, y2, zz) in ((-.10, .10, 1.50, 1.75, .10), (-.23, .23, .85, 1.48, .13), (-.20, -.02, 0, .85, .09), (.02, .20, 0, .85, .09)):
            q = np.array([(x, y, z) for x in (x0 + x1, x0 + x2) for y in (gy + y1, gy + y2) for z in (z0 - zz, z0 + zz)], np.float32)
            for k in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): f4 = q[list(k)]; nn = np.cross(f4[1] - f4[0], f4[2] - f4[0]); nn = nn / np.linalg.norm(nn); j = len(P); P = np.vstack([P, f4]); N = np.vstack([N, [nn] * 4]); U = np.vstack([U, np.zeros((4, 2))]); T = np.vstack([T, [(j, j + 1, j + 2), (j, j + 2, j + 3)]]); F = np.append(F, [2, 2]); TC = np.vstack([TC, [(.62, .50, .40)] * 2])
    P, N, U, TC = (np.ascontiguousarray(a, np.float32) for a in (P, N, U, TC)); T = np.ascontiguousarray(T, np.int32); F = np.ascontiguousarray(F, np.uint8)
    sa, sp = math.radians(sun[0]), math.radians(sun[1]); sd = np.array([math.sin(sa) * math.cos(sp), math.sin(sp), math.cos(sa) * math.cos(sp)]); lx = np.cross((0, 1, 0), sd); lx /= np.linalg.norm(lx); ly = np.cross(sd, lx); S = 2048; px, py = P @ lx, P @ ly; sc = (S - 8) / max(np.ptp(px), np.ptp(py)); L = np.concatenate([lx, ly, sd, [px.min() - 4 / sc, py.min() - 4 / sc, sc]]).astype(np.float32); SZ = np.empty((S, S), np.float32)
    so.shadow(fp(P), len(T), T.ctypes.data_as(ctypes.c_void_p), F.ctypes.data_as(ctypes.c_void_p), fp(L), S, SZ.ctypes.data_as(ctypes.c_void_p))
    W2, H2 = W * ss, H * ss; th = min(math.radians(fov / 2), math.atan(math.tan(math.radians(fov / 2)) * W / H)); d = Rr * 1.02 / math.sin(th) / zoom; f = H2 / 2 / math.tan(math.radians(fov / 2)); a, p = math.radians(yaw), math.radians(pitch); fw = -np.array([math.sin(a) * math.cos(p), math.sin(p), math.cos(a) * math.cos(p)]); eye = ctr - fw * d; eye[1] = max(eye[1], gy + .15); rt = np.cross(fw, (0, 1, 0)); rt /= np.linalg.norm(rt); up = np.cross(rt, fw)
    cam = np.concatenate([eye, rt, up, fw, [f, W2 / 2, H2 / 2]]).astype(np.float32); Z = np.empty((H2, W2), np.float32); I = np.empty((H2, W2, 3), np.float32); c, o, n = (np.ascontiguousarray(q) for q in (c, o, n)); vp = lambda q: q.ctypes.data_as(ctypes.c_void_p)
    so.draw(vp(P), vp(N), vp(U), len(T), vp(T), vp(F), vp(TC), c.shape[0], vp(c), vp(o), vp(n), vp(cam), W2, H2, vp(Z), vp(I), vp(L), S, vp(SZ), ctypes.c_float(gy), int(sea), 1)
    return np.asarray(Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS))
if __name__ == '__main__':
    A = sys.argv[1:]; pos = []; o = {}; i = 0
    while i < len(A):
        if A[i].startswith('--'): o[A[i][2:]] = A[i + 1]; i += 2
        else: pos.append(A[i]); i += 1
    ids, out, vs = pos[0].split('+'), pos[1], [tuple(map(float, x.split(','))) for x in pos[2].split(';')]; W, H_ = map(int, o.get('res', '900x520').split('x')); t = time.time(); I = []
    for id in ids:
        D = load(id); at = tuple(map(float, o['at'].split(','))) if 'at' in o else None
        for a, b in vs: I.append(view(D, a, b, W, H_, at, float(o.get('zoom', 1.5)), float(o.get('fov', 34)), tuple(o.get('hide', '').split(',')), int(o.get('sea', 1 if D[0].info.get('kind') == 'ship' else 0)), tuple(map(float, o.get('sun', '-40,48').split(',')))))
    c = int(o.get('cols', 1 if len(I) < 2 else 2)); rows = [np.hstack(I[i:i + c] + [np.zeros_like(I[0])] * (c - len(I[i:i + c]))) for i in range(0, len(I), c)]; Image.fromarray(np.vstack(rows)).save(out, quality=88); print(out, f'{time.time() - t:.1f}s')
