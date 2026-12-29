# 탈것 미리보기: python -I veh_try.py id[,id] out.png [배율] [방향 수]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pix, mats, mesh, veh, veh2, veh3, veh4; from PIL import Image
f0 = lambda f: (lambda r: r[0] if isinstance(r, tuple) else r)(f())
ids = sys.argv[1].split(','); k = int(sys.argv[3]) if len(sys.argv) > 3 else 2; n = int(sys.argv[4]) if len(sys.argv) > 4 else 8; ims = []
for id in ids:
    V = veh.LAND[id]; C = V.get('cell', 144); ax, ay = V.get('anchor', (C // 2, round(C * .583))); clip = (-ax, -ay, C - ax, C - ay)
    for i in range(n):
        a = np.pi / 2 + i * 2 * np.pi / n; yaw = np.degrees(np.arctan2(np.sin(a) / pix.SY, np.cos(a))); m = f0(V["hull"]).rot(yaw); occ = None; T = None
        if V['turret']: r, z, h = V['ring']; occ = mesh.cyl(r, h, (0, 0, z), n=14, mat='nk_p').rot(yaw); T = V['turret']()[0].rot(yaw - 20)
        r = pix.render(m, clip=clip, occ=occ); I = Image.new('RGBA', (C, C), (76, 105, 84, 255)); S = r['shadow']
        if S is not None: I.alpha_composite(Image.fromarray(S), (max(0, int(ax - r['sax'])), max(0, int(ay - r['say'])))) if ax >= r['sax'] and ay >= r['say'] else None
        I.alpha_composite(Image.fromarray(r['img']))
        if T is not None: I.alpha_composite(Image.fromarray(pix.render(T, clip=clip, ground=False)['img']))
        ims.append(I.resize((C * k, C * k), 0))
pix.sheet(ims, cols=4 if n >= 8 else n).save(sys.argv[2])
