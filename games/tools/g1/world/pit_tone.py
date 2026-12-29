"""포탄 구덩이와 그을음 자국의 어둠 덜기(높낮이 빛이 안쪽을 한 번 더 어둡게 하므로).  /opt/art/bin/python -I tools/g1/world/pit_tone.py
   art/g1world/src/props_raw/decor.png → g1/assets/props/decor.png. decor 시트를 새로 구우면 그 장을 props_raw 에 옮기고 다시 돌린다."""
import os, json; import numpy as np; from PIL import Image
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); RAW, OUT = f'{G}/art/g1world/src/props_raw', f'{G}/g1/assets/props'; I = json.load(open(f'{OUT}/index.json')); A = np.asarray(Image.open(f'{RAW}/decor.png').convert('RGBA')).astype(np.float32); done = set()
for k, d in I.items():
    if not k.startswith(('decal_crater', 'decal_scorch')) or tuple(d['rect']) in done: continue
    done.add(tuple(d['rect'])); x, y, w, h = d['rect']; P = A[y:y + h, x:x + w]; V = P[..., :3].max(-1); on = P[..., 3] > 0; soil = np.array([150, 158, 172] if 'snow' in k else [104, 80, 58], np.float32); m = np.clip((130 - V) / 110, 0, 1) * (.42 if 'crater' in k else .25); P[..., :3] = np.where(on[..., None], P[..., :3] * (1 - m[..., None]) + soil * m[..., None], 0)
    if 'scorch' in k: P[..., 3] *= .78
A = A.round().clip(0, 255).astype(np.uint8); A[A[..., 3] == 0] = 0; u, inv, n = np.unique(np.ascontiguousarray(A).view(np.uint32).reshape(-1), return_inverse=True, return_counts=True); u = u.view(np.uint8).reshape(-1, 4); msg = f'{len(u)}색'
if len(u) > 256:
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from merge import reduce
    z = u[:, 3] == 0; m = u.copy(); m[~z], e, mx = reduce(u[~z], n[~z]); u, i2 = np.unique(m, axis=0, return_inverse=True); inv = i2.reshape(-1)[inv.reshape(-1)]; msg += f' → {len(u)}색, 평균 차 {e:.2f}, 가장 큰 차 {mx:.1f}'
q = Image.fromarray(inv.reshape(A.shape[:2]).astype(np.uint8), 'P'); q.putpalette(u[:, :3].tobytes()); f = f'{OUT}/decor.png'; q.save(f + '.tmp', 'PNG', optimize=True, transparency=bytes(u[:, 3])); os.replace(f + '.tmp', f); print(len(done), '그림', msg, os.path.getsize(f) // 1024, 'KB')
