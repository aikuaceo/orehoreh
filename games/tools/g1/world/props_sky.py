"""낙하산: 사람용(흰·풀빛), 짐용(붉은). 줄이 모이는 아래 끝이 기준점이라 사람이나 상자 바로 위에 그리면 된다. 땅에 내려앉은 낙하산은 납작한 그림."""
import numpy as np
from mesh import *; import mats, mesh, pix; from pix import SY, CY; from kit import *; from reg import add
def gore(u, v, P, N):                                       # 열두 폭 이어 붙인 천: 폭마다 밝기가 번갈고 이음매가 있다
    a = (np.degrees(np.arctan2(P[:, 1], P[:, 0])) + 360) % 360; k = np.floor(a / 30); f = a / 30 - k; return np.where(k % 2 == 0, .62, -.62)
for n, c in (('chute_w', '#8f8f86 #b3b4a7 #d3d3c3 #ececdf #fbfbf4'), ('chute_g', '#38402a #525c3a #707a50 #919a6c #b3ba8d'), ('chute_r', '#7a2a22 #a53d2c #c95a3c #e07f55 #efa87c')): mats.mat(n, c, gore)
def canopy(m, R=25, H=19, z0=64, sway=0., puff=0.):
    n = 48; t = np.linspace(0, np.pi / 2, 9); ms = []
    def f(u, v):
        a = u * 2 * np.pi; sc = 1 + .035 * np.cos(a * 12) * (1 - v) ; r = R * np.cos(v * np.pi / 2) ** .8 * sc * (1 + puff * np.sin(a * 2)); return r * np.cos(a), r * np.sin(a), z0 + H * np.sin(v * np.pi / 2) - 1.6 * np.abs(np.cos(a * 6)) * (1 - v) ** 4 + 0 * u
    ms.append(surf(f, n, 9, m)); ms.append(cyl(2.4, 1, (0, 0, z0 + H - .6), n=8, mat='black'))
    for k in range(12):
        a = (k + .5) * np.pi / 6; ms.append(beam((R * .97 * np.cos(a), R * .97 * np.sin(a), z0 + .4), (0, 0, 4), .8, .8, 'cloth_w'))
    return join(ms).rot(sway, 'y', (0, 0, 0))
def chute(m, amp):
    def f(i): return canopy(m, sway=amp * np.sin(i * np.pi / 3), puff=.03 * np.cos(i * np.pi / 3)), {}
    return f
add('chute', chute('chute_w', 5), foot=None, h=80, frames=6, fps=5)
add('chute_g', chute('chute_g', 5), foot=None, h=80, frames=6, fps=5)
add('chute_r', chute('chute_r', 3.4), foot=None, h=80, frames=6, fps=4)
def down(m, seed):                                          # 땅에 내려앉아 바람에 부푼 천
    R = np.random.default_rng(seed); ph = R.random(4) * 6.28
    def f(u, v):
        a = u * 2 * np.pi; r = 31 * v ** .8 * (1 + .12 * np.sin(a * 3 + ph[0]) + .07 * np.sin(a * 5 + ph[1])); z = 6.2 * (1 - v ** 2) * (1 + .5 * np.sin(a * 2 + ph[2])) + 2.1 * np.abs(np.sin(a * 6 + v * 3)) * (v * (1 - v) * 4) + .4; return r * np.cos(a) * 1.18 + 6 * (1 - v), r * np.sin(a) * .9, z + 0 * u
    return join([surf(f, 60, 10, m)] + [tube([(-34 + k * 1.5, -9 + k * 5, .8), (-46 - 3 * np.sin(k), -4 + 2 * k, .6), (-58, 2 + np.cos(k), .6)], .5, 4, 'cloth_w') for k in range(4)])
add('chute_down', lambda: down('chute_w', 3), foot=None, h=5, flat=1); add('chute_down_g', lambda: down('chute_g', 5), foot=None, h=5, flat=1); add('chute_down_r', lambda: down('chute_r', 8), foot=None, h=5, flat=1)
