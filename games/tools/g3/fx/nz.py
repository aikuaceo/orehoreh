# 효과 그림 도구 공통: 이어붙는 노이즈, 거리장, 저장
import numpy as np
from scipy import ndimage as nd
from PIL import Image

def rng(seed): return np.random.default_rng(seed)

def perlin(n, freq, seed, tile=True):
    """n x n, 한 변에 freq 칸짜리 기울기 노이즈. 이어붙음."""
    r = rng(seed); a = r.uniform(0, 2*np.pi, (freq, freq)); gx, gy = np.cos(a), np.sin(a)
    t = np.arange(n) * freq / n; i = t.astype(int); f = t - i; u = f*f*f*(f*(f*6-15)+10)
    X, Y = np.meshgrid(i, i); FX, FY = np.meshgrid(f, f); U, V = np.meshgrid(u, u)
    def g(dx, dy):
        gxx = gx[(Y+dy) % freq, (X+dx) % freq]; gyy = gy[(Y+dy) % freq, (X+dx) % freq]
        return gxx*(FX-dx) + gyy*(FY-dy)
    a = g(0,0)*(1-U) + g(1,0)*U; b = g(0,1)*(1-U) + g(1,1)*U
    return (a*(1-V) + b*V) * 1.41

def fbm(n, freq, seed, oct=5, gain=.5, lac=2):
    s = np.zeros((n, n)); a = 1.; t = 0.
    for o in range(oct):
        if freq > n//2: break
        s += a*perlin(n, freq, seed+o*17); t += a; a *= gain; freq *= lac
    return s/t

def norm(a, lo=None, hi=None):
    lo = a.min() if lo is None else lo; hi = a.max() if hi is None else hi
    return np.clip((a-lo)/(hi-lo+1e-9), 0, 1)

def voronoi(n, cells, seed, jitter=1.):
    """이어붙는 보로노이: F1, F2, 칸 번호"""
    r = rng(seed); px = (np.arange(cells)[None, :] + .5 + (r.random((cells, cells))-.5)*jitter)/cells
    py = (np.arange(cells)[:, None] + .5 + (r.random((cells, cells))-.5)*jitter)/cells
    P = np.stack([px.ravel(), py.ravel()], 1); Q = []; I = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): Q.append(P + [dx, dy]); I.append(np.arange(len(P)))
    from scipy.spatial import cKDTree
    tr = cKDTree(np.concatenate(Q)); I = np.concatenate(I)
    t = (np.arange(n)+.5)/n; X, Y = np.meshgrid(t, t)
    d, k = tr.query(np.stack([X.ravel(), Y.ravel()], 1), k=2)
    return d[:, 0].reshape(n, n)*cells, d[:, 1].reshape(n, n)*cells, I[k[:, 0]].reshape(n, n)

def warp(img, dx, dy, mode='wrap', order=1):
    n, m = img.shape; Y, X = np.mgrid[0:n, 0:m].astype(float)
    return nd.map_coordinates(img, [Y+dy, X+dx], order=order, mode='grid-wrap' if mode == 'wrap' else 'constant')

def sdf(mask):
    """안쪽 +, 바깥 - (픽셀)"""
    return nd.distance_transform_edt(mask) - nd.distance_transform_edt(~mask)

def smooth(e0, e1, x):
    t = np.clip((x-e0)/(e1-e0), 0, 1); return t*t*(3-2*t)

def save(path, *ch, q=None):
    a = [np.clip(c, 0, 1) for c in ch]
    while len(a) < 3: a.append(np.zeros_like(a[0]))
    im = Image.fromarray((np.stack(a[:3], -1)*255+.5).astype(np.uint8))
    if path.endswith('.webp'): im.save(path, quality=q or 90, method=6)
    elif path.endswith('.jpg'): im.save(path, quality=q or 90, subsampling=0)
    else: im.save(path, optimize=True)
    import os; print(path, im.size, os.path.getsize(path)//1024, 'KB')
