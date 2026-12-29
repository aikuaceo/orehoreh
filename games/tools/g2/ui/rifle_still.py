"""무기고·준비 화면의 소총 그림(투명 배경).  test/heavy /opt/art/bin/python -I tools/g2/ui/rifle_still.py <m1903a4|m1c|unertl> <out.png> [배율=1 (1080x360)] [표본] [yaw]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wear import *
name, out = sys.argv[1], sys.argv[2]; K = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 24; YAW = float(sys.argv[5]) if len(sys.argv) > 5 else 14.
scene(int(1080 * K), int(360 * K), SPP, threads=3, look='AgX - Medium High Contrast', exposure=.15)
meta, parts = rifle(name); T = q2m(ypr(90 + YAW, 0, 0)) @ q2m(ypr(0, 0, 0)); P = np.concatenate([v for v, _, _ in parts.values()]); mid = (P.min(0) + P.max(0)) / 2      # 총구(-Z)가 화면 왼쪽을 향하게: 오른쪽 면이 보인다
tf = lambda v: (np.asarray(v) - mid) @ T.T
V = tf(P); print('span', V.min(0).round(3), V.max(0).round(3)); mg = rifle_mats(name)
for k, (v, uv, f) in parts.items():
    if k == 'body': mesh('gun', tf(v), f, mg, uv=np.c_[uv[:, 0], 1 - uv[:, 1]])
    else: mesh('lens', tf(v), f, M('lens', rough=.03, color=(.01, .014, .03), spec=1.))
w = V[:, 0].max() - V[:, 0].min(); c = (V.min(0) + V.max(0)) / 2; dist = 2.6; hv = w * 1.16 / 3; h = max(hv, (V[:, 1].max() - V[:, 1].min()) * 1.10)
camera(c + [0, .16, dist], c, fov=math.degrees(2 * math.atan(h / 2 / dist)))
sky('kloofendal_overcast_puresky_1k.hdr', .55, tint=(.86, .97, 1.05)); light('AREA', c + [-.7, 1.1, .9], c, 32, .8, (1., .97, .92)); light('AREA', c + [.9, .55, -.7], c, 22, .4, (1., .62, .34)); light('AREA', c + [-1.0, .3, -.6], c, 14, .4, (.60, .84, 1.)); light('AREA', c + [.3, -.6, .9], c, 3.5, .8, (.8, .9, 1.))
import time; t0 = time.time(); render(out); print('ok', out, round(time.time() - t0), 's')
