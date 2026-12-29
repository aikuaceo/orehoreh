"""탈것·소품 법선 뽑기.  python -I normals.py vehicles|props [이름,이름 …]
pix.render 와 똑같은 모형·카메라(50도)로 자리만 다시 그려 도트마다 평균 법선·재료를 남긴다(그늘 셈은 하지 않아 원래 굽기보다 훨씬 빠르다).
결과: art/g1_depth/n/raw/v_<탈것>.z · p_<소품>.z (pickle+zlib). 색 그림의 알파와 도트 하나까지 견준다. 게임 파일은 tools/g1/normals_pack.py"""
import sys, os, json, pickle, zlib, time, importlib
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); G = os.path.abspath(D + '/../../..'); RAW = G + '/art/g1_depth/n/raw'
import numpy as np, mesh, mats, pix
from pix import SY, CY, normals, _L
CAM = np.array([[1, 0, 0], [0, -SY, CY], [0, CY, SY]])               # 모형 좌표(x 오른쪽, y 보는 쪽, z 위) → 화면 기준(x 오른쪽, y 위, z 보는 쪽)
METAL = 'metal metal_d steel rust brass glass glass_d tin tin_rust drum_r drum_b hull_g hull_n hull_r cloth_steel hole'.split(); PAINT = 'drab drab_s drab_nk nk_p nk_d us_p us_d track tile tile_p tile_r ridge_t eave_t jar ice water ammo black yellow red blue orange clay_g canvas_p'.split(); LEAF = 'pine pine_l leaf leaf_y leaf_o leaf_g leaf_r grass skin snow snow_s'.split()
def classes():
    n = len(mats.RAMP); c = np.zeros(n, np.uint8); inv = {v: k for k, v in mesh.MATS.items()}
    for i in range(n):
        s = inv.get(i, ''); c[i] = 3 if s in METAL or 'metal' in s or 'steel' in s or 'gun' in s else 2 if s in PAINT or s.startswith(('us_', 'nk_', 'veh', 'rubber', 'tire')) else 1 if s in LEAF or s.startswith(('leaf', 'pine', 'snow')) else 0
    return c
def render_n(m, scale=1.0, ss=4, pad=3, clip=None, outline=True, snow=0.0, **k):
    """돌려주는 값: dict(img 색 없는 알파 그림, ax, ay, NN 법선, MM 재료, GG 묶음)"""
    m = m.copy(); m.V = m.V * scale; V = m.V; sx = V[:, 0]; sy = V[:, 1] * SY - V[:, 2] * CY; dp = V[:, 1] * CY + V[:, 2] * SY
    x0, x1, y0, y1 = int(np.floor(sx.min())) - pad, int(np.ceil(sx.max())) + pad, int(np.floor(sy.min())) - pad, int(np.ceil(sy.max())) + pad
    if clip: x0, y0, x1, y1 = clip
    W, H = x1 - x0, y1 - y0; pv = np.ascontiguousarray(np.stack([(sx - x0) * ss, (sy - y0) * ss, dp], 1), np.float32); q = W * H * ss * ss
    z = np.full(q, -1e9, np.float32); idb = np.full(q, -1, np.int32); ba = np.zeros(2 * q, np.float32); _L.raster(pv, np.ascontiguousarray(m.F, np.int32), len(m.F), W * ss, H * ss, z, idb, ba); ba = ba.reshape(-1, 2)
    on = np.nonzero(idb >= 0)[0]; t = idb[on]; w0, w1 = ba[on, 0:1], ba[on, 1:2]; w2 = 1 - w0 - w1; f = m.F[t]; un, vn = normals(m); N = un[t].copy(); s = m.sm[t]
    if s.any(): r = vn[f[s, 0]] * w0[s] + vn[f[s, 1]] * w1[s] + vn[f[s, 2]] * w2[s]; r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9); N[s] = r
    fl = ((un[t] @ np.array([0, CY, SY])) < 0) & (np.abs(m.N0[f[:, 0]]).sum(1) == 0); N[fl] *= -1; N = N @ CAM.T
    M = m.mat[t]; pyx = (on // (W * ss)) // ss * W + (on % (W * ss)) // ss; keep = np.array([1 + 3 * a['keep'] for a in mats.FLAG], np.float32); kw = np.bincount(pyx, weights=keep[M], minlength=W * H)
    best = np.full(W * H, -1); bw = np.zeros(W * H)
    for a in np.unique(M): c = np.bincount(pyx[M == a], minlength=W * H) * keep[a]; b = c > bw; best[b] = a; bw[b] = c[b]
    op = (kw >= ss * ss * .5) & (best >= 0); mine = best[pyx] == M; NN = np.stack([np.bincount(pyx[mine], weights=N[mine, c], minlength=W * H) for c in range(3)], 1); NN /= np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-6); NN[~op] = 0
    up = NN @ CAM[:, 2]; gr = np.zeros(W * H, int); gr[pyx[mine]] = m.grp[t][mine] % 250 + 1; O = op.reshape(H, W); mc = classes(); MM = np.where(op, mc[np.maximum(best, 0)], 0)
    if snow > 0: MM = np.where(op & (up > .92 - .42 * snow), 1, MM)
    al = O.copy()
    if outline:
        no_ = np.array([a['noout'] for a in mats.FLAG] + [0]) > 0; Mi = best.reshape(H, W)
        for dy, dx in ((1, 0), (0, 1), (0, -1), (-1, 0)): o = np.roll(np.roll(O, dy, 0), dx, 1); mm = np.roll(np.roll(Mi, dy, 0), dx, 1); al |= o & ~O & ~no_[mm]
    for st in k.get('stamps') or []: pass
    C = np.zeros((H, W, 4), np.uint8); C[..., 3] = al * 255
    return dict(img=C, ax=-x0, ay=-y0, W=W, H=H, x0=x0, y0=y0, shadow=None, sax=0, say=0, z=np.where(O, 0, -1e9), NN=np.round(NN * 127).astype(np.int8).reshape(H, W, 3), MM=MM.astype(np.uint8).reshape(H, W), GG=np.where(op, gr, 0).astype(np.uint8).reshape(H, W))
def trim_n(r):
    C = r['img']; ys, xs = np.nonzero(C[..., 3]); y, x = ys.min(), xs.min(); s = np.s_[y:ys.max() + 1, x:xs.max() + 1]
    for a in ('img', 'NN', 'MM', 'GG'): r[a] = r[a][s]
    r['ax'] -= x; r['ay'] -= y; return r
def errand():
    """긴 줄에서 얻은 자리에서 돌 때만: 사이사이에 짧은 일(jobs/*.sh)을 끼워 넣는다"""
    e = RAW + '/../errands.sh'
    if 'NO_ERRANDS' not in os.environ and os.path.exists(e): os.system(e)
def save(name, o): p = f'{RAW}/{name}.z'; open(p + '.tmp', 'wb').write(zlib.compress(pickle.dumps(o, 4), 1)); os.replace(p + '.tmp', p)
def vehicle(id, only=None):
    import veh, veh2, veh_bake as B, veh3, veh4
    V = veh.LAND[id]; C = V.get('cell', 144); cw, ch = (C, C) if np.isscalar(C) else C; ax, ay = V.get('anchor', (cw // 2, round(ch * .583))); clip = (-ax, -ay, cw - ax, ch - ay); n = V.get('dirs', 32); nw = V.get('wdirs', 16); opt = V.get('opt', {}); o = {}
    H, _ = B.mk(V['hull']); T = B.mk(V['turret'])[0] if V['turret'] else None; ks = range(n) if only is None else only; f = lambda r: (r['NN'], r['MM'], r['GG'], r['img'][..., 3] > 0)
    o['hull'] = [f(render_n(H.rot(B.yaw(k, n)), clip=clip, **opt)) for k in ks]
    if T is not None: o['turret'] = [f(render_n(T.rot(B.yaw(k, n)), clip=clip)) for k in ks]
    if nw and only is None: w = B.wreck(id, V); veh.CREW[0] = True; o['wreck'] = [f(render_n(w.rot(B.yaw(k, nw)), clip=clip)) for k in range(nw)]
    return o
def prop_all(ids):
    import reg
    pix.render = render_n; pix.trim = trim_n; pix.ground_shadow = lambda *a, **k: dict(shadow=None, sax=0, say=0)
    for m in sorted(os.listdir(D)):
        if m.startswith('props_') and m.endswith('.py'): importlib.import_module(m[:-3])
    for id in ids or list(reg.REG):
        if id not in reg.REG or os.path.exists(f'{RAW}/p_{id}.z') and '-f' not in sys.argv: continue           # 다른 이름으로 부르는 것(bush → bush_a)은 같은 자리를 쓴다
        errand(); d = reg.REG[id]; fr = []; mesh._G[0] = 0; t = time.process_time()
        for i in range(d['frames']):
            r = d['fn'](i) if d['frames'] > 1 else d['fn'](); m, k = r if isinstance(r, tuple) else (r, {}); q = m if isinstance(m, dict) else trim_n(render_n(m, **k)); fr.append(tuple(q.get(a) for a in ('NN', 'MM', 'GG')) + (q['img'][..., 3] > 0,))
        save('p_' + id, fr); print(id, fr[0][3].shape, '%.2f' % (time.process_time() - t), flush=True)
if __name__ == '__main__':
    kind = sys.argv[1]; ids = [i for a in sys.argv[2:] for i in a.split(',') if i and i != '-f']; os.makedirs(RAW, exist_ok=True)
    if kind == 'props': prop_all(ids)
    else:
        import veh, veh2, veh3, veh4
        for id in ids or 't34 m4a3e8 m46 m24 su76 m16 jeep us_truck nk_truck gun57 gun76_nk gun105 ox_cart gun3in'.split() + [i for i in veh.LAND]:
            if os.path.exists(f'{RAW}/v_{id}.z') and not ids: continue
            errand()
            if os.path.exists(f'{RAW}/v_{id}.z') and 'NO_ERRANDS' not in os.environ: continue
            t = time.process_time(); save('v_' + id, vehicle(id)); print(id, '%.1f' % (time.process_time() - t), flush=True)
