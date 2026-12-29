#!/usr/bin/env python3
# 총구 화염 그림: 가스 줄기를 이루는 점 수십만 개를 난류로 흔들어 뿌린다. 앞에서 본 별 모양 8장(flash), 옆에서 본 혀 모양 8장(jet)
import numpy as np, os, sys
from scipy import ndimage as ndi
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.abspath(HERE + '/../../..'); SIM = G + '/art/g2fx/sim'
def noise(rng, n, cells, dim=2):  # 부드러운 잡음 한 장
    a = rng.normal(size=(dim, cells + 3, cells + 3)); return np.stack([ndi.zoom(x, n / (cells + 3) * 1.0, order=3)[:n, :n] if False else np.asarray(Image.fromarray(x.astype(np.float32)).resize((n, n), Image.BICUBIC)) for x in a])
def warp(rng, P, amp, S=512, c0=(0, 0)):  # 점들을 여러 크기의 소용돌이로 흔든다. 멀리 나간 점일수록 크게
    r = np.hypot(P[:, 0] - c0[0], P[:, 1] - c0[1])
    for c, k in ((5, 1.), (11, .55), (24, .30), (52, .16)):
        f = noise(rng, S, c); i = np.clip(((P * .5 + .5) * (S - 1)).astype(int), 0, S - 1); P = P + f[:, i[:, 1], i[:, 0]].T * (amp * k * np.clip(r, 0, 1) ** .8)[:, None]
    return P
def splat(P, w, W, H, x0, x1, y0, y1): h, _, _ = np.histogram2d(P[:, 1], P[:, 0], bins=(H, W), range=((y0, y1), (x0, x1)), weights=w); return h[::-1].astype(np.float32)
def soft(I, s0, s1, R):  # 가운데는 또렷, 끝은 흐리게
    a = ndi.gaussian_filter(I, s0); b = ndi.gaussian_filter(I, s1); k = np.clip(R, 0, 1) ** 1.5; return a * (1 - k) + b * k
def save(d, i, E):
    os.makedirs(d, exist_ok=True); H, W = E.shape; I = np.zeros((10, H, W), np.float32); I[6] = E; I[5] = np.clip(1 - np.exp(-np.power(np.maximum(E, 0), .45)), 0, 1)
    with open(f'{d}/f{i:03d}.raw', 'wb') as f: np.array([W, H, 10, 0], np.int32).tofile(f); I.tofile(f)
def lobe(rng, ang, L, wd, n, sub=16, core=.0):  # 한 방향으로 뻗는 불줄기: 가는 줄기 여럿의 묶음
    k = rng.integers(0, sub, n); sa = ang + rng.normal(size=sub) * wd; sl = L * rng.uniform(.45, 1, sub); q = rng.random(n) ** .8; r = core + q * sl[k]; a = sa[k] + rng.normal(size=n) * wd * .16 * (1 + 1.5 * q)
    w = (1 - q) ** .85 * (.5 + rng.random(sub))[k]; return np.stack([np.cos(a) * r, np.sin(a) * r], 1), w
def front(rng, W, t):
    P = []; w = []; nl = [5, 4, 6, 3, 5, 7, 4, 2][t]; a0 = rng.random() * 6.28; big = rng.integers(0, nl)
    for i in range(nl):
        L = rng.uniform(.42, .80) * (1.2 if i == big else 1); p, q = lobe(rng, a0 + (i + rng.uniform(-.28, .28)) / nl * 6.283, min(L, .93), rng.uniform(.07, .17), 60000, 14); P.append(p); w.append(q * rng.uniform(.6, 1.2))
    for i in range(26): p, q = lobe(rng, rng.random() * 6.283, rng.uniform(.22, .60), .05, 7000, 4); P.append(p); w.append(q * .8)
    p = rng.normal(size=(150000, 2)) * [.13, .12]; P.append(p); w.append(np.full(len(p), 1.1))
    P = warp(rng, np.concatenate(P), .075) * 1.45; I = splat(P, np.concatenate(w), W, W, -1, 1, -1, 1) * (W / 512) ** 2; y, x = np.mgrid[0:W, 0:W] / W * 2 - 1; return soft(I, W / 512 * 1.5, W / 512 * 6, np.hypot(x, y) * 1.25)
def side(rng, W, H, t):  # 총구는 아래 가운데(0, 0.06). 위로 뿜는다. 단위: 그림 높이 = 2, 폭 = 1
    P = []; w = []; kind = ['long', 'ball', 'fork', 'long', 'ball', 'side', 'long', 'fork'][t]; up = np.pi / 2
    def add(p, q, k=1.): P.append(p); w.append(q * k)
    if kind in ('long', 'side'): p, q = lobe(rng, up + rng.normal() * .03, 1.55 if kind == 'long' else 1.1, .075, 190000, 26); add(p, q, 1.1)
    if kind == 'fork':
        for s in (-1, 1): p, q = lobe(rng, up + s * rng.uniform(.12, .24), rng.uniform(1.0, 1.5), .06, 95000, 14); add(p, q, 1.05)
    if kind == 'ball':
        p, q = lobe(rng, up, 1.0, .10, 90000, 18); add(p, q); c = rng.normal(size=(120000, 2)) * [.13, .20] + [0, .72]; add(c, np.full(len(c), .62))
    for s in (-1, 1):  # 총구 둘레로 퍼지는 짧은 옆 줄기
        for j in range(3 if kind != 'side' else 5): p, q = lobe(rng, up + s * rng.uniform(.75, 1.75), rng.uniform(.14, .30) * (1.4 if kind == 'side' else 1), .12, 20000, 7); add(p, q, .8)
    c = np.abs(rng.normal(size=(120000, 2))) * [.055, .15]; c[:, 0] *= rng.choice([-1, 1], len(c)); add(c, np.full(len(c), 1.3))
    P = np.concatenate(P); y = np.clip(P[:, 1], 0, 2); P = warp(rng, P * [1, .5] - [0, .5], .075, c0=(0, -.5)) * [1, 2] + [0, 1]; P[:, 1] += .11
    I = splat(P, np.concatenate(w), W, H, -.5, .5, 0, 2) * (W / 256) ** 2; yy, xx = np.mgrid[0:H, 0:W]; return soft(I, W / 256 * 1.3, W / 256 * 5, (1 - yy / H) * 1.1)
if __name__ == '__main__':
    W = 320
    for i in range(8):
        E = front(np.random.default_rng(100 + i), W, i); E *= .10; save(SIM + '/flash', i, E)
        E = side(np.random.default_rng(300 + i), 224, 448, i); E *= .030; save(SIM + '/jet', i, E)
    print('ok')
