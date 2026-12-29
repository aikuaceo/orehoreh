"""낱장 그림(art/g1world/src/<kind>/*.png + index.json)을 몇 장으로 모아 g1/assets/<kind>/ 에 놓는다. 파일 수를 줄이려는 것이다.
   python -I merge.py fx|vehicles        색인에는 at:[x,y](그 그림이 시작되는 자리)가 더해지고 나머지 칸은 그대로다."""
import sys, os, json; import numpy as np; from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); G = os.path.abspath(os.path.join(D, '../../..'))
GRP = {'fx': (2048, [('a', 'explo_s explo_m explo_l explo_fuel napalm muzzle_s muzzle_m muzzle_l tracer tracer_nk rocket_trail fire_loop fire_s fire_l spark flare hit_spark glow glow_white shell_fall'),
                     ('b', 'smoke_puff smoke_col smoke_col_s smoke_screen dust_run dust_veh hit_dirt hit_sand hit_stone hit_wood explo_snow snow_puff snow_run hit_snow debris_* shell_case leaf leaf_o shockwave'), ('c', '*')]),
       'vehicles': (2688, [('sea', 'lst freighter landing_craft landing_craft_empty rubber_boat rubber_boat_empty ferry ferry_empty'), ('rail', 'mika_loco rail_*'), ('air', 'f51 f51_rok f4u c47'), ('gun', 'gun57 gun76_nk gun105 gun3in'), ('car', 'jeep ox_cart us_truck')])}
def pack(items, W):                                        # 키 순서대로 가장 낮은 자리에 놓는다(하늘선 채우기)
    sky = [(0, 0, W)]; pos = {}; order = sorted(items, key=lambda q: (-q[2], -q[1])); Hm = 0
    for id, w, h in order:
        best = None
        for i in range(len(sky)):
            x = sky[i][0]; y = 0; r = w; j = i
            if x + w > W: continue
            while r > 0: y = max(y, sky[j][1]); r -= sky[j][2]; j += 1
            if best is None or (y + h, x) < best[:2]: best = (y + h, x, y)
        t, x, y = best; pos[id] = (x, y); Hm = max(Hm, t); new = []
        for sx, sy, sw in sky:
            if sx + sw <= x or sx >= x + w: new.append((sx, sy, sw)); continue
            if sx < x: new.append((sx, sy, x - sx))
            if sx + sw > x + w: new.append((x + w, sy, sx + sw - x - w))
        new.append((x, t, w)); new.sort(); sky = []
        for s in new:
            if sky and sky[-1][1] == s[1]: sky[-1] = (sky[-1][0], s[1], sky[-1][2] + s[2])
            else: sky.append(s)
    return pos, Hm
def reduce(u, n, k=256):                                   # RGBA 색을 k 개로: 비친 정도를 곱한 색 공간에서 묶는다. 자주 쓰는 색은 그대로 지킨다
    a = u[:, 3:4] / 255; P = np.concatenate([u[:, :3] * a, u[:, 3:4] * 1.1], 1).astype(np.float32); w = np.sqrt(n.astype(np.float32)); C = [int(np.argmax(w))]; d = ((P - P[C[0]]) ** 2).sum(1)
    for _ in range(k - 2): i = int(np.argmax(d * w)); C.append(i); d = np.minimum(d, ((P - P[i]) ** 2).sum(1))
    C = P[C]
    for _ in range(24):
        L = np.concatenate([((P[i:i + 512, None] - C[None]) ** 2).sum(2).argmin(1) for i in range(0, len(P), 512)]); s = np.bincount(L, w, len(C))
        C = np.stack([np.bincount(L, w * P[:, c], len(C)) / np.maximum(s, 1e-6) for c in range(4)], 1).astype(np.float32); C[s == 0] = P[0]
    e = np.sqrt(((P - C[L]) ** 2).sum(1)); al = np.clip(C[:, 3:4] / 1.1, 1, 255); al[al > 250] = 255; rgb = np.clip(C[:, :3] / (al / 255), 0, 255); return np.concatenate([rgb, al], 1).round().astype(np.uint8)[L], float((e * n).sum() / n.sum()), float(e.max())
def main(kind):
    src, out = f'{G}/art/g1world/src/{kind}', f'{G}/g1/assets/{kind}'; I = json.load(open(src + '/index.json')); W, grp = GRP[kind]; left = list(I); idx = {}; made = set(); tot = 0
    for name, want in grp + [(None, '*')]:
        ids = [i for i in left if any(i == q or q.endswith('*') and i.startswith(q[:-1]) for q in want.split())]; left = [i for i in left if i not in ids]
        if name is None:                                   # 나머지는 낱장 그대로
            for i in ids: f = f'{i}.png'; open(f'{out}/{f}', 'wb').write(open(f'{src}/{f}', 'rb').read()); made.add(f); idx[i] = I[i]; tot += os.path.getsize(f'{out}/{f}')
            continue
        if not ids: continue
        im = {i: np.asarray(Image.open(f'{src}/{i}.png').convert('RGBA')).copy() for i in ids}
        if kind == 'fx':                                   # 칸 나누기를 바꾸어 빈 곳을 줄인다
            for i in ids:
                d = I[i]; cw, ch = d['cell']; n = d['n']; c0 = d['cols']; c1 = min(n, max(1, W // cw)); r = -(-n // c1)
                while r > 1 and -(-n // (c1 - 1)) == r: c1 -= 1
                B = np.zeros((r * ch, c1 * cw, 4), np.uint8)
                for f in range(n): B[f // c1 * ch:f // c1 * ch + ch, f % c1 * cw:f % c1 * cw + cw] = im[i][f // c0 * ch:f // c0 * ch + ch, f % c0 * cw:f % c0 * cw + cw]
                im[i] = B; I[i] = d | {'cols': c1}
        pos, H = pack([(i, im[i].shape[1] + 1, im[i].shape[0] + 1) for i in ids], W + 1); S = np.zeros((H - 1, max(pos[i][0] + im[i].shape[1] for i in ids), 4), np.uint8)
        for i in ids: x, y = pos[i]; S[y:y + im[i].shape[0], x:x + im[i].shape[1]] = im[i]
        S[S[..., 3] == 0] = 0; u, inv, n = np.unique(np.ascontiguousarray(S).view(np.uint32).reshape(-1), return_inverse=True, return_counts=True); u = u.view(np.uint8).reshape(-1, 4); msg = f'{len(u)}색'
        if len(u) > 256:
            z = u[:, 3] == 0; m = u.copy(); m[~z], e, mx = reduce(u[~z], n[~z]); u, i2 = np.unique(m, axis=0, return_inverse=True); inv = i2.reshape(-1)[inv.reshape(-1)]; msg += f' → {len(u)}색, 평균 차 {e:.2f}, 가장 큰 차 {mx:.1f}'
        q = Image.fromarray(inv.reshape(S.shape[:2]).astype(np.uint8), 'P'); q.putpalette(u[:, :3].tobytes()); f = f'sheet_{name}.png'; q.save(f'{out}/{f}', optimize=True, transparency=bytes(u[:, 3])); made.add(f); sz = os.path.getsize(f'{out}/{f}'); tot += sz; print(kind, name, S.shape[1], 'x', S.shape[0], len(ids), '개', msg, sz // 1024, 'KB')
        for i in ids: idx[i] = I[i] | {'png': f'{kind}/{f}', 'at': [int(v) for v in pos[i]]}
    json.dump({i: idx[i] for i in I}, open(out + '/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    old = [f for f in os.listdir(out) if f.endswith('.png') and f not in made]; [os.remove(f'{out}/{f}') for f in old if os.path.exists(f'{src}/{f}')]          # 원본이 src 에 있는 내 낱장만 치운다
    print(kind, len(made), '장', tot // 1024, 'KB, 치운 낱장', len(old))
if __name__ == '__main__': [main(k) for k in sys.argv[1:]]
