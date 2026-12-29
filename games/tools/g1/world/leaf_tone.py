"""나뭇잎 빛깔 낮추기: 나무와 덤불이 사람보다 먼저 보이지 않게 한다(빛 셈이 잎 위쪽을 한 번 더 밝히므로 그림은 그만큼 어둡게).
   /opt/art/bin/python -I tools/g1/world/leaf_tone.py          art/g1world/src/props_raw/{nature,tree}.png → g1/assets/props/ (자리와 크기는 그대로, 노멀 시트도 그대로 맞는다)
   build.py 로 nature·tree 시트를 새로 구우면: 구운 장을 props_raw 에 먼저 옮기고(--fresh) 다시 돌린다."""
import sys, os, json, shutil; import numpy as np; from PIL import Image
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); RAW, OUT = f'{G}/art/g1world/src/props_raw', f'{G}/g1/assets/props'
if '--fresh' in sys.argv: [shutil.copy2(f'{OUT}/{f}.png', f'{RAW}/{f}.png') for f in ('nature', 'tree')]
I = json.load(open(f'{OUT}/index.json'))
# 이름 앞부분: (어두운 데 곱, 밝은 데 곱, 채도 곱, 색상 옮김°)
TONE = {'zelkova_autumn': (.84, .84, .84, 0), 'zelkova': (.72, .74, .9, 12), 'broad_summer': (.76, .78, .9, 9), 'broad_spring': (.78, .78, .84, 9), 'broad_autumn': (.84, .84, .84, 0), 'poplar_autumn': (.84, .84, .84, 0), 'poplar': (.78, .8, .9, 9),
        'pine_a': (.9, .92, .95, 8), 'pine_b': (.9, .92, .95, 8), 'pine_c': (.9, .92, .95, 8), 'bush_a': (.74, .76, .88, 9), 'bush_autumn': (.82, .82, .82, 0), 'bush_spring': (.76, .76, .84, 9), 'bush_azalea': (.8, .84, .88, 7), 'reed_a': (.9, .84, .92, 4), 'reed_b': (.9, .84, .92, 4)}
for sheet in ('nature', 'tree'):
    A = np.asarray(Image.open(f'{RAW}/{sheet}.png').convert('RGBA')).copy(); done = set(); seen = 0
    for k, d in I.items():
        if not isinstance(d, dict) or d.get('png') != f'props/{sheet}.png' or tuple(d['rect']) in done: continue
        t = next((TONE[p] for p in sorted(TONE, key=len, reverse=True) if k.startswith(p)), None)
        if k == 'bush_autumn': t = TONE['bush_autumn']
        if not t or k in ('zelkova_winter', 'zelkova_snow', 'zelkova_stump'): continue
        done.add(tuple(d['rect'])); x, y, w, h = d['rect']; P = A[y:y + h, x:x + w].astype(np.float32); R, Gc, B = P[..., 0], P[..., 1], P[..., 2]; V = P[..., :3].max(-1); au = 'autumn' in k
        leaf = (P[..., 3] > 0) & (V > 34) & ((R > B * 1.5) & (Gc > B * 1.12) if au else (Gc > R * 1.02) & (Gc > B * 1.1)); lo, hi, sat, hue = t; e = np.clip((V - 60) / 110, 0, 1); m = lo + (hi - lo) * e * e * (3 - 2 * e)
        g = P[..., :3].mean(-1, keepdims=True); Q = (g + (P[..., :3] - g) * sat) * m[..., None]
        if hue: a = np.radians(hue); c, s = np.cos(a), np.sin(a) / np.sqrt(3); q = (1 - c) / 3; M = np.array([[c + q, q - s, q + s], [q + s, c + q, q - s], [q - s, q + s, c + q]], np.float32); Q = Q @ M.T
        P[..., :3][leaf] = np.clip(Q[leaf], 0, 255); A[y:y + h, x:x + w] = P.round().astype(np.uint8); seen += 1
    A[A[..., 3] == 0] = 0; u, inv, n = np.unique(np.ascontiguousarray(A).view(np.uint32).reshape(-1), return_inverse=True, return_counts=True); u = u.view(np.uint8).reshape(-1, 4); msg = f'{len(u)}색'
    if len(u) > 256:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from merge import reduce
        z = u[:, 3] == 0; m = u.copy(); m[~z], e, mx = reduce(u[~z], n[~z]); u, i2 = np.unique(m, axis=0, return_inverse=True); inv = i2.reshape(-1)[inv.reshape(-1)]; msg += f' → {len(u)}색, 평균 차 {e:.2f}, 가장 큰 차 {mx:.1f}'
    q = Image.fromarray(inv.reshape(A.shape[:2]).astype(np.uint8), 'P'); q.putpalette(u[:, :3].tobytes()); f = f'{OUT}/{sheet}.png'; q.save(f + '.tmp', 'PNG', optimize=True, transparency=bytes(u[:, 3])); os.replace(f + '.tmp', f); print(sheet, seen, '그림', msg, os.path.getsize(f) // 1024, 'KB')
