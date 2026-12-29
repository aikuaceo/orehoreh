"""Fast software pictures of skinned figures (no GPU, no Blender): used for film strips and quick looks.
    from raster import View, sheet
    im = View(300, 420, eye=(2,1.2,3), at=(0,.9,0), fov=30)      # or ortho=1.1 (metres of half height)
    im.ground(); im.mesh(verts, tris, col=(.6,.6,.5), nrm=None); im.save('a.png')
"""
import os, ctypes, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); _so = HERE + '/libraster.so'
if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(HERE + '/raster.c'):
    subprocess.check_call(['gcc', '-O3', '-march=native', '-shared', '-fPIC', '-o', _so, HERE + '/raster.c', '-lm'])
_L = ctypes.CDLL(_so); F = np.float32; _fp = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); _ip = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_int))
nz = lambda v: np.asarray(v, float) / np.linalg.norm(v)

def normals(v, tri, weld=None):
    n = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]); t = tri if weld is None else weld[tri]
    N = np.stack([np.bincount(t.ravel(), np.repeat(n[:, k], 3), minlength=len(v)) for k in range(3)], 1)
    if weld is not None: N = N[weld]
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)

def tri_of(quads):
    q = np.asarray(quads); a = q[:, [0, 1, 2]]; b = q[:, [0, 2, 3]]; return np.concatenate([a, b[q[:, 3] != q[:, 2]]]).astype(np.int32)

class View:
    def __init__(s, w, h, eye=(0, 1, 5), at=(0, .9, 0), up=(0, 1, 0), fov=30, ortho=None, ss=2, bg=(.33, .36, .40), key=(.5, .9, .6), keycol=(1.9, 1.8, 1.6), sky=(.62, .70, .85), gnd=(.30, .27, .24), rim=.06, exposure=.72):
        s.w, s.h, s.ss = w, h, ss; s.W, s.H = w * ss, h * ss; s.eye = np.asarray(eye, float); f = nz(np.asarray(at, float) - s.eye); r = nz(np.cross(f, up)); u = np.cross(r, f)
        s.R = np.stack([r, u, f]); s.f = (s.H / 2) / np.tan(np.radians(fov) / 2); s.ortho = ortho; s.exp = exposure
        top, bot = np.array(bg) * 1.12, np.array(bg) * .92; g = np.linspace(0, 1, s.H)[:, None, None]; s.rgb = np.broadcast_to(top * (1 - g) + bot * g, (s.H, s.W, 3)).astype(F).copy(); s.z = np.full((s.H, s.W), 1e9, F)
        k = nz(key); s.key = k; s.L = np.concatenate([k, keycol, sky, gnd, -f, [rim]]).astype(F)
    def proj(s, v):
        p = (np.asarray(v, float) - s.eye) @ s.R.T
        if s.ortho: k = s.H / 2 / s.ortho; return np.stack([s.W / 2 + p[:, 0] * k, s.H / 2 - p[:, 1] * k, p[:, 2]], 1).astype(F)
        z = np.maximum(p[:, 2], .02); return np.stack([s.W / 2 + p[:, 0] / z * s.f, s.H / 2 - p[:, 1] / z * s.f, p[:, 2]], 1).astype(F)
    def _tris(s, v, tri, n, c, mode=0, cull=0, uv=None, tex=None):
        sc = s.proj(v); tri = np.ascontiguousarray(tri, np.int32); n = np.ascontiguousarray(n, F); c = np.ascontiguousarray(np.broadcast_to(np.asarray(c, F), (len(v), 3)), F)
        if not s.ortho: tri = tri[(sc[tri][:, :, 2] > .05).all(1)]; tri = np.ascontiguousarray(tri)
        u = t = None; tw = th = 0
        if tex is not None: u = np.ascontiguousarray(uv, F); t = np.ascontiguousarray(tex, F); th, tw = t.shape[:2]
        _L.tris(s.W, s.H, _fp(s.rgb), _fp(s.z), len(tri), _ip(tri), _fp(sc), _fp(n), _fp(c), _fp(s.L), mode, cull, _fp(u) if u is not None else None, _fp(t) if t is not None else None, tw, th)
    def mesh(s, v, tri, col=(.62, .6, .55), nrm=None, shadow=True, uv=None, tex=None, cull=0):
        v = np.asarray(v); n = normals(v, tri) if nrm is None else nrm
        if shadow and s.key[1] > .05 and getattr(s, 'gy', None) is not None:
            q = v - np.outer((v[:, 1] - s.gy) / s.key[1], s.key); q[:, 1] = s.gy + .002; s._tris(q, tri, n, (.55, .56, .62), mode=1)
        s._tris(v, tri, n, col, 0, cull, uv, tex)
    def ground(s, y=0., col=(.36, .35, .33), size=6., step=.25, off=(0., 0.), grid=True):
        """off = how far the ground has moved (x,z): lets the grid scroll under an in-place walk"""
        s.gy = y; a = size; v = np.array([[-a, y, -a], [a, y, -a], [a, y, a], [-a, y, a]], float); s._tris(v, np.array([[0, 2, 1], [0, 3, 2]]), np.tile([0, 1, 0], (4, 1)), col); s.z += 0
        if not grid: return
        n = int(a / step)
        for i in range(-n, n + 1):
            for ax in (0, 1):
                k = i * step + (off[ax] % step); p, q = ([k, y, -a], [k, y, a]) if ax == 0 else ([-a, y, k], [a, y, k]); c = .5 if (round((k - off[ax]) / step) % 4) else .68
                s.line(p, q, (c * .9, c * .9, c * .88), 1.0 * s.ss, .55, False, 12)
    def line(s, a, b, col=(1, .2, .1), wd=2., alpha=1., over=True, seg=1):
        P = s.proj(np.linspace(a, b, seg + 1))
        for i in range(seg):
            p, q = P[i], P[i + 1]
            if not s.ortho and (p[2] < .05 or q[2] < .05): continue
            _L.line(s.W, s.H, _fp(s.rgb), _fp(s.z), *[ctypes.c_float(float(x)) for x in (*p, *q, *col, alpha, wd)], 0 if over else 1)
    def dot(s, p, col=(1, .1, .1), r=5.): s.line(p, np.asarray(p, float) + 1e-6, col, r * s.ss)
    def image(s):
        a = np.clip(s.rgb * s.exp, 0, None); a = a / (1 + a * .28) * 1.18; a = np.clip(a, 0, 1) ** (1 / 2.2); a = a.reshape(s.h, s.ss, s.w, s.ss, 3).mean((1, 3)); return Image.fromarray((a * 255 + .5).astype(np.uint8))
    def save(s, p): s.image().save(p)

_font = None
def font(sz=13):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()
def sheet(rows, path=None, labels=None, title=None, gap=3):
    """rows: list of lists of PIL images -> one image"""
    h = [max(i.height for i in r) for r in rows]; w = max(sum(i.width + gap for i in r) for r in rows); top = 20 if title else 0
    S = Image.new('RGB', (w + gap, sum(h) + gap * (len(h) + 1) + top), (24, 26, 28)); d = ImageDraw.Draw(S); f = font()
    if title: d.text((6, 3), title, (240, 220, 150), f)
    y = gap + top
    for a, r in enumerate(rows):
        x = gap
        for b, i in enumerate(r):
            S.paste(i, (x, y))
            if labels and labels[a][b]: d.text((x + 4, y + 2), str(labels[a][b]), (250, 245, 220), f)
            x += i.width + gap
        y += h[a] + gap
    if path: S.save(path, quality=90)
    return S
