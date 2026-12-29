#!/usr/bin/env python3
# 모의실험 상태(state.bin, 알갱이 없는 장면)를 더 성긴 격자로 옮긴다: 뒤쪽 장면을 빨리 끝내려고.
# coarsen.py <폴더> NX NY NZ LX  nx ny nz   (LX = 가로 길이 m, 가운데 정렬. 칸 크기 = LX/NX)
import sys, numpy as np
from scipy import ndimage as ndi
d = sys.argv[1]; NX, NY, NZ = map(int, sys.argv[2:5]); LX = float(sys.argv[5]); nx, ny, nz = map(int, sys.argv[6:9]); H = LX / NX; h = LX / nx; N = NX * NY * NZ
b = open(d + '/state.bin', 'rb').read(); t = np.frombuffer(b[:4], np.float32)[0]; f = np.frombuffer(b[4:8], np.int32)[0]; pn = np.frombuffer(b[8:16], np.uint64)[0]; assert pn == 0 and len(b) == 16 + N * 36, (pn, len(b), N)
V = np.frombuffer(b, np.float32, N * 4, 16).reshape(NZ, NY, NX, 4); S = np.frombuffer(b, np.float32, N * 4, 16 + N * 16).reshape(NZ, NY, NX, 4); P = np.frombuffer(b, np.float32, N, 16 + N * 32).reshape(NZ, NY, NX)
z = ((np.arange(nz) + .5) * h - nz * h / 2 + NZ * H / 2) / H - .5; y = (np.arange(ny) + .5) * h / H - .5; x = ((np.arange(nx) + .5) * h - nx * h / 2 + NX * H / 2) / H - .5
def rs(a):
    a = ndi.gaussian_filter(a, .5 * h / H * .7, mode='nearest')
    for ax, c in ((0, z), (1, y), (2, x)):
        c = np.clip(c, 0, a.shape[ax] - 1.001); i = c.astype(int); k = (c - i).astype(np.float32); sh = [1, 1, 1]; sh[ax] = -1; k = k.reshape(sh); a = np.take(a, i, ax) * (1 - k) + np.take(a, i + 1, ax) * k
    return a.astype(np.float32)
o = open(d + '/state.bin', 'wb'); o.write(b[:16]); o.write(np.stack([rs(V[..., i]) for i in range(4)], -1).tobytes()); o.write(np.stack([rs(S[..., i]) for i in range(4)], -1).tobytes()); o.write(rs(P).tobytes()); o.close(); print('t', t, 'f', f, '→', nx, ny, nz)
