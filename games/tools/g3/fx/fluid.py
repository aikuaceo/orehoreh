# 2차원 유체 모형(되감기 흐름 + FFT 압력). 불길·폭발·먹 번짐의 필름(플립북)을 만드는 바탕.
import numpy as np
def bil(a, x, y):                                    # 주기 경계 이중선형 추출
    h, w = a.shape; x0 = np.floor(x).astype(np.int32); y0 = np.floor(y).astype(np.int32); fx = (x - x0).astype(np.float32); fy = (y - y0).astype(np.float32); x0 %= w; y0 %= h; x1 = (x0 + 1) % w; y1 = (y0 + 1) % h
    return (a[y0, x0] * (1 - fx) + a[y0, x1] * fx) * (1 - fy) + (a[y1, x0] * (1 - fx) + a[y1, x1] * fx) * fy
class Fluid:
    def __init__(s, h, w, visc=0.0, vort=0.0):
        s.h, s.w = h, w; s.u = np.zeros((h, w), np.float32); s.v = np.zeros((h, w), np.float32); s.Y, s.X = np.mgrid[0:h, 0:w].astype(np.float32)
        ky = np.fft.fftfreq(h)[:, None] * 2 * np.pi; kx = np.fft.rfftfreq(w)[None, :] * 2 * np.pi; s.kx, s.ky = kx, ky; s.k2 = kx * kx + ky * ky; s.k2[0, 0] = 1; s.visc = visc; s.vort = vort
    def adv(s, a, dt, sharp=True):                   # 맥코맥: 덜 뭉개진다
        bx, by = s.X - s.u * dt, s.Y - s.v * dt; f = bil(a, bx, by)
        if not sharp: return f
        g = bil(f, s.X + s.u * dt, s.Y + s.v * dt); r = f + (a - g) * .5
        x0 = np.floor(bx).astype(np.int32) % s.w; y0 = np.floor(by).astype(np.int32) % s.h; x1 = (x0 + 1) % s.w; y1 = (y0 + 1) % s.h
        q = np.stack([a[y0, x0], a[y0, x1], a[y1, x0], a[y1, x1]]); return np.clip(r, q.min(0), q.max(0))
    def project(s):
        U = np.fft.rfft2(s.u); V = np.fft.rfft2(s.v); d = (s.kx * U + s.ky * V) / s.k2; U -= s.kx * d; V -= s.ky * d
        if s.visc: m = np.exp(-s.visc * s.k2); U *= m; V *= m
        s.u = np.fft.irfft2(U, s=(s.h, s.w)).astype(np.float32); s.v = np.fft.irfft2(V, s=(s.h, s.w)).astype(np.float32)
    def confine(s, dt):
        if not s.vort: return
        w = (np.roll(s.v, -1, 1) - np.roll(s.v, 1, 1) - np.roll(s.u, -1, 0) + np.roll(s.u, 1, 0)) * .5; a = np.abs(w); gx = (np.roll(a, -1, 1) - np.roll(a, 1, 1)) * .5; gy = (np.roll(a, -1, 0) - np.roll(a, 1, 0)) * .5; l = np.sqrt(gx * gx + gy * gy) + 1e-5; s.u += s.vort * dt * gy / l * w; s.v -= s.vort * dt * gx / l * w
    def step(s, dt, force=None):
        u, v = s.adv(s.u, dt), s.adv(s.v, dt); s.u, s.v = u, v
        if force: force(s, dt)
        s.confine(dt); s.project()
def noise1(t, seed, oct=3):                          # 부드러운 1차원 흔들림
    r = np.random.default_rng(seed); v = 0; a = 1; n = 0
    for o in range(oct): p = r.uniform(0, 6.28, 3); f = r.uniform(.8, 1.3, 3) * 2 ** o; v = v + a * sum(np.sin(t * f[i] + p[i]) for i in range(3)) / 3; n += a; a *= .55
    return v / n
