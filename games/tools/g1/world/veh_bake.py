# 탈것 굽기 → g1/assets/vehicles/<id>.png + index.json     python -I veh_bake.py id,id… (없으면 전부) [-v 미리보기.png]
import sys, os, json, argparse; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, pix, mats, mesh, veh, veh2; from mesh import box, cyl, ball, join, Mesh; from PIL import Image
from concurrent.futures import ProcessPoolExecutor
try: import veh3, veh4
except ImportError: pass
OUT = os.path.abspath(os.path.join(D, '../../../art/g1world/src/vehicles'))      # 낱장은 여기, 게임에는 merge.py vehicles 가 모아 놓는다
def mk(f, *a):
    r = f(*a); return r if isinstance(r, tuple) else (r, None)
def yaw(k, n): a = np.pi / 2 + k * 2 * np.pi / n; return np.degrees(np.arctan2(np.sin(a) / pix.SY, np.cos(a)))       # 화면 각도가 정확히 고르게 나오도록 땅 위 각도를 고친다
def proj(p, q): a = np.radians(q); x, y = p[0] * np.cos(a) - p[1] * np.sin(a), p[0] * np.sin(a) + p[1] * np.cos(a); return x, y * pix.SY - p[2] * pix.CY
def droop(m, d): return m
def wreck(id, V):
    """부서진 모습: 기울고, 포탑은 돌아가 내려앉고, 그을리고, 끊어진 궤도와 조각이 흩어진다"""
    R = np.random.default_rng(sum(map(ord, id))); L, W, H = V['size']; veh.CREW[0] = False; f = V.get('wreck') or V['hull']; h = mk(f, -8)[0] if 'gun' in f.__code__.co_varnames[:f.__code__.co_argcount] else mk(f)[0]; o = [h.rot(R.uniform(3, 5), 'x').rot(-R.uniform(1.5, 3.5), 'y').move(0, 0, -1.5)]; h_ = V.get('hull')
    if V['turret']:
        r, z, _ = V['ring']; T = V['turret'](-9); t = (T[0] if isinstance(T, tuple) else T).rot(11, 'x', (0, 0, z)).rot(5, 'y', (0, 0, z)).rot(R.uniform(26, 44)).move(-9, 8, -2.4); o += [t, cyl(r * .8, 1.2, (2, -2, z - .4), n=14, mat='hole'), ball(3.4, 3.4, 2.2, (r * .55, -r * .5, z + .6), 8, 'ember')]
        o += [box(5.4, 11, 2, (L * .36 - i * 5.6, -W * .5 - 6 - 3 * np.sin(i * .5), .2 + (i % 2) * .4), 'track').rot(R.uniform(-9, 9), 'z', (L * .36 - i * 5.6, -W * .5 - 6, 0)) for i in range(int(L / 11))]
    for i in range(9): x, y = R.uniform(-L * .62, L * .62), R.choice([-1, 1]) * R.uniform(W * .55, W * .8); s = R.uniform(2.5, 6); o.append(box(s, s * .7, 1.6, (0, 0, 0), R.choice(['metal_d', 'char', 'rust'])).rot(R.uniform(0, 180)).move(x, y, 0))
    return join(o)
def bake(id):
    V = veh.LAND[id]; C = V.get('cell', 144); cw, ch = (C, C) if np.isscalar(C) else C; ax, ay = V.get('anchor', (cw // 2, round(ch * .583))); clip = (-ax, -ay, cw - ax, ch - ay); n = V.get('dirs', 32); nw = V.get('wdirs', 16); ground = V.get('ground', True)
    H, hz = mk(V['hull']); T = tz = occ = None
    if V['turret']: T, tz = mk(V['turret']); r, z, h = V['ring']; occ = cyl(r, h, (0, 0, z), n=14, mat='nk_p')
    F = {'hull': [], 'turret': [], 'shadow': [], 'wreck': []}; cut = 0; opt = V.get('opt', {})
    for k in range(n):
        q = yaw(k, n); r = pix.render(H.rot(q), clip=clip, occ=occ.rot(q) if occ is not None else None, ground=ground, **opt); F['hull'].append(r['img']); full = pix.render(H.rot(q), ground=False, ao=0, shadow=False) if k % 8 == 0 else None
        if full is not None: cut += (full['img'][..., 3] > 0).sum() != (r['img'][..., 3] > 0).sum()
        if ground and r['shadow'] is not None:
            S = r['shadow']; I = np.zeros((ch, cw, 4), np.uint8); x, y = int(ax - r['sax']), int(ay - r['say']); x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(S.shape[1], cw - x), min(S.shape[0], ch - y); I[y + y0:y + y1, x + x0:x + x1] = S[y0:y1, x0:x1]; F['shadow'].append(I)
        if T is not None: F['turret'].append(pix.render(T.rot(q), clip=clip, ground=False)['img'])
    if nw:
        w = wreck(id, V)
        veh.CREW[0] = True
        for k in range(nw): F['wreck'].append(pix.render(w.rot(yaw(k, nw)), clip=clip, ground=False, burn=V.get('burn', 1.0), light=.97)['img'])
    mz = tz or hz; muz = [[round(ax + proj(mz, yaw(k, n))[0], 1), round(ay + proj(mz, yaw(k, n))[1], 1)] for k in range(n)] if mz else None
    parts, fr = {}, []
    for p, m in (('hull', n), ('turret', n), ('wreck', nw), ('shadow', n)):
        if F[p]: parts[p] = dict(start=len(fr)) | ({'dirs': m} if m != n else {}); fr += F[p]
    cols = 8; rows = -(-len(fr) // cols); S = np.zeros((rows * ch, cols * cw, 4), np.uint8)
    for i, f in enumerate(fr): S[i // cols * ch:(i // cols + 1) * ch, i % cols * cw:(i % cols + 1) * cw] = f
    S[S[..., 3] == 0] = 0; u, inv = np.unique(S.reshape(-1, 4), axis=0, return_inverse=True); nc = len(u); fn = f'{OUT}/{id}.png'
    if nc > 256:
        op = S[..., 3] == 255; px = S[op][:, :3]; S[op, :3] = np.asarray(Image.fromarray(px[None]).quantize(250, dither=0).convert('RGB'))[0]; u, inv = np.unique(S.reshape(-1, 4), axis=0, return_inverse=True)
    im = Image.fromarray(inv.reshape(S.shape[:2]).astype(np.uint8), 'P'); im.putpalette(u[:, :3].astype(np.uint8).tobytes()); im.save(fn, optimize=True, transparency=bytes(u[:, 3].astype(np.uint8)))
    L, W, Hh = V['size']; e = dict(png=f'vehicles/{id}.png', cell=[cw, ch], cols=cols, anchor=[ax, ay], dirs=n, parts=parts, size=dict(len=L, wid=W, h=Hh))
    if muz: e['muzzle'] = muz
    return id, e, len(fr), nc, os.path.getsize(fn), int(cut)
if __name__ == '__main__':
    P = argparse.ArgumentParser(); P.add_argument('ids', nargs='?', default=''); a = P.parse_args(); ids = [i for i in (a.ids.split(',') if a.ids else veh.LAND) if i]; os.makedirs(OUT, exist_ok=True); p = OUT + '/index.json'
    with ProcessPoolExecutor(2) as ex:
        for id, e, k, nc, sz, cut in ex.map(bake, ids):
            idx = json.load(open(p)) if os.path.exists(p) else {}; idx[id] = e; json.dump(idx, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(id, k, '장', nc, '색', sz // 1024, 'KB', '칸에서 잘림!' if cut else '', flush=True)
