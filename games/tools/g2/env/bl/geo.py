"""전장 모형 도구(블렌더 파이썬). 좌표는 three.js 와 같다: 미터, +Y 위, 모형의 앞 = +Z(플레이어 쪽), 바닥 y=0.
g = G('이름'); g.set('brick', tint); g.box(...); ... ; save('farm', [g, ...])
- set(재질 이름, 색 곱, solid): 뒤이어 그리는 면의 겉면. 재질 이름은 assets/env/surf/index.json.
- solid=True 인 면은 총알·물리 충돌 그물에도 들어간다(작은 장식은 False).
- 저장할 때 큰 면은 잘게 나누고 꼭짓점마다 주변광 가림(AO)을 굽는다."""
import math, random, json, base64, os, sys
import numpy as np
import bpy  # mathutils 를 쓰려면 먼저 불러야 한다
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt, convex_hull_2d
OUT = '/work/games/g2/assets/env/kit/'
MAT = {'wood': 'wood', 'plank': 'wood', 'plankdk': 'wood', 'bark': 'wood', 'thatch': 'wood', 'straw': 'dirt', 'tile': 'tile', 'clay': 'dirt', 'plaster': 'stone', 'render': 'stone', 'brick': 'brick', 'brickold': 'brick', 'concrete': 'stone', 'peel': 'stone', 'stone': 'stone', 'granite': 'stone', 'fieldstone': 'stone', 'rock': 'stone', 'burlap': 'dirt', 'canvas': 'cloth', 'rust': 'metal', 'steel': 'metal', 'tin': 'tin', 'sign': 'wood', 'glass': 'stone', 'brick2': 'brick', 'whitew': 'stone', 'asphalt': 'stone', 'paper': 'wood', 'cloth': 'cloth', 'signs': 'wood', 'soil': 'dirt', 'char': 'wood', 'snow': 'snow'}
def lerp(a, b, t): return a + (b - a) * t
def smooth(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def nz(x, y=0., z=0., s=1.): return noise.noise(Vector((x * s, y * s, z * s)))
def fbm(x, y=0., z=0., s=1., o=4): return noise.fractal(Vector((x * s, y * s, z * s)), 1., 2., o)
class G:
    def __init__(s, name, seed=1):
        s.name = name; s.p = []; s.n = []; s.t = []; s.c = []; s.l = []; s.i = []; s.isol = []; s.iocc = []; s.occ = True; s.M = Matrix.Identity(4); s.st = []; s.layer = 'wood'; s.col = (1, 1, 1); s.sol = True; s.r = random.Random(seed); s.cover = []; s.mg = []; s.stand = []; s.roof = []; s.pts = {}; s.seed = seed
    def set(s, layer, col=None, solid=None):
        s.layer = layer
        if col is not None: s.col = (col, col, col) if isinstance(col, (int, float)) else col
        if solid is not None: s.sol = solid
        return s
    def vary(s, col, k=.12): f = 1 + s.r.uniform(-k, k); h = s.r.uniform(-k, k) * .25; return (col[0] * f * (1 + h), col[1] * f, col[2] * f * (1 - h))
    def push(s, x=0, y=0, z=0, yaw=0, pitch=0, roll=0, sc=1): s.st.append(s.M.copy()); s.M = s.M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Y') @ Matrix.Rotation(pitch, 4, 'X') @ Matrix.Rotation(roll, 4, 'Z') @ (Matrix.Scale(sc, 4) if not isinstance(sc, tuple) else Matrix.Diagonal((*sc, 1))); return s
    def pop(s): s.M = s.st.pop(); return s
    # 만들어 둔 다른 모형을 붙인다
    def add(s, o, x=0, y=0, z=0, yaw=0, pitch=0, roll=0, sc=1, tint=None, remap=None):
        s.push(x, y, z, yaw, pitch, roll, sc); b = len(s.p); m3 = s.M.to_3x3().inverted_safe().transposed(); flip = s.M.determinant() < 0
        for k in range(len(o.p)): s.p.append(tuple(s.M @ Vector(o.p[k]))); s.n.append(tuple((m3 @ Vector(o.n[k])).normalized())); s.t.append(o.t[k]); c = o.c[k]; s.c.append(tuple(c[j] * (tint[j] if tint else 1) for j in range(3))); s.l.append((remap or {}).get(o.l[k], o.l[k]))
        for (a, c, d), so, oc in zip(o.i, o.isol, o.iocc): s.i.append((a + b, d + b, c + b) if flip else (a + b, c + b, d + b)); s.isol.append(so); s.iocc.append(oc)
        for (x0, z0, f, kd, h) in o.cover: q = s.M @ Vector((x0, 0, z0)); s.cover.append((q.x, q.z, f + yaw, kd, h))
        s.pop(); return s
    def v(s, p, n, u, w):
        q = s.M @ Vector(p); m = (s.M.to_3x3() @ Vector(n)); m.normalize(); s.p.append((q.x, q.y, q.z)); s.n.append((m.x, m.y, m.z)); s.t.append((u, w)); s.c.append(s.col); s.l.append(s.layer); return len(s.p) - 1
    def tri(s, a, b, c): s.i.append((a, b, c)); s.isol.append(s.sol); s.iocc.append(s.occ)
    def quad(s, a, b, c, d, flip=False, uo=0, vo=0, ns=None):
        A, B, C, D = map(Vector, (a, b, c, d)); n = (B - A).cross(D - A)
        if n.length < 1e-9: n = (C - B).cross(D - B)
        n.normalize(); L = (B - A).length; H = (D - A).length; T = [(0, 0), (0, L), (H, L), (H, 0)] if flip else [(0, 0), (L, 0), (L, H), (0, H)]
        i = [s.v(q, ns[k] if ns else n, T[k][0] + uo, T[k][1] + vo) for k, q in enumerate((A, B, C, D))]; s.tri(i[0], i[1], i[2]); s.tri(i[0], i[2], i[3]); return s
    def box(s, x, y, z, w, h, d, long=None, jit=0, faces='tbnsew', uo=None):
        X, Z = w / 2, d / 2; L = long or ('x' if w >= d and w >= h else 'z' if d >= h else 'y'); r = s.r; uo = r.random() * 3 if uo is None else uo; vo = r.random() * 3; P = {}
        for a in (-1, 1):
            for b in (0, 1):
                for c in (-1, 1): P[a, b, c] = (x + a * X + r.uniform(-jit, jit), y + b * h + r.uniform(-jit, jit), z + c * Z + r.uniform(-jit, jit))
        f = L == 'y'
        if 's' in faces: s.quad(P[-1, 0, 1], P[1, 0, 1], P[1, 1, 1], P[-1, 1, 1], f, uo, vo)
        if 'n' in faces: s.quad(P[1, 0, -1], P[-1, 0, -1], P[-1, 1, -1], P[1, 1, -1], f, uo, vo + .4)
        if 'e' in faces: s.quad(P[1, 0, 1], P[1, 0, -1], P[1, 1, -1], P[1, 1, 1], f, uo, vo + .7)
        if 'w' in faces: s.quad(P[-1, 0, -1], P[-1, 0, 1], P[-1, 1, 1], P[-1, 1, -1], f, uo, vo + .2)
        if 't' in faces: s.quad(P[-1, 1, 1], P[1, 1, 1], P[1, 1, -1], P[-1, 1, -1], L == 'z', uo, vo + .5)
        if 'b' in faces: s.quad(P[-1, 0, -1], P[1, 0, -1], P[1, 0, 1], P[-1, 0, 1], L == 'z', uo, vo + .9)
        return s
    def beam(s, a, b, w, h=None, roll=0, taper=1, uo=None):
        h = h or w; A, B = Vector(a), Vector(b); f = (B - A); L = f.length
        if L < 1e-5: return s
        f /= L; r = Vector((1, 0, 0)) if abs(f.y) > .98 else Vector((f.z, 0, -f.x)).normalized(); u = f.cross(r)
        if u.y < 0: u = -u; r = -r
        if roll: q = Matrix.Rotation(roll, 3, f); r = q @ r; u = q @ u
        uo = s.r.random() * 4 if uo is None else uo; vo = s.r.random() * 3
        def q(e, i, j): c = B if e else A; k = taper if e else 1; return c + r * (i * w / 2 * k) + u * (j * h / 2 * k)
        def F(p0, p1, p2, p3, v):  # 바깥을 보게
            n = (p1 - p0).cross(p3 - p0); mid = (p0 + p2) / 2 - (A + B) / 2
            if n.dot(mid - f * mid.dot(f) if abs(n.normalized().dot(f)) < .5 else mid) < 0: s.quad(p1, p0, p3, p2, False, uo, v)
            else: s.quad(p0, p1, p2, p3, False, uo, v)
        F(q(0, -1, 1), q(1, -1, 1), q(1, 1, 1), q(0, 1, 1), vo); F(q(0, 1, -1), q(1, 1, -1), q(1, -1, -1), q(0, -1, -1), vo + .3); F(q(0, 1, 1), q(1, 1, 1), q(1, 1, -1), q(0, 1, -1), vo + .6); F(q(0, -1, -1), q(1, -1, -1), q(1, -1, 1), q(0, -1, 1), vo + .9); F(q(0, -1, -1), q(0, -1, 1), q(0, 1, 1), q(0, 1, -1), vo); F(q(1, -1, -1), q(1, 1, -1), q(1, 1, 1), q(1, -1, 1), vo + .5); return s
    def tube(s, pts, r, seg=6, cap=True, us=1., wob=0.):
        P = [Vector(p) for p in pts]; n = len(P); R = r if callable(r) else (lambda t: r); base = len(s.p); L = 0; pr = None; uo = s.r.random() * 2; r0 = max(.02, R(0))
        for k in range(n):
            f = (P[min(n - 1, k + 1)] - P[max(0, k - 1)]).normalized(); L += (P[k] - P[k - 1]).length if k else 0; u = pr or (Vector((1, 0, 0)) if abs(f.y) > .9 else Vector((0, 1, 0))); u = (u - f * u.dot(f)).normalized(); pr = u; w = f.cross(u); t = k / (n - 1)
            for q in range(seg + 1):
                a = q % seg / seg * 6.28318; d = u * math.cos(a) + w * math.sin(a); rr = R(t) * (1 + (wob * nz(P[k].x * 2 + d.x, P[k].y * 2 + d.y, P[k].z * 2 + d.z, 2.3) if wob else 0)); s.v(P[k] + d * rr, d, uo + L * us, q / seg * max(.1, 6.283 * r0) * us)
        for k in range(n - 1):
            for q in range(seg): a = base + k * (seg + 1) + q; b = a + seg + 1; s.tri(a, a + 1, b); s.tri(a + 1, b + 1, b)
        if cap:
            for e in (0, n - 1):
                f = (P[e] - P[1 if e == 0 else n - 2]).normalized(); im = s.M.inverted(); ring = [im @ Vector(s.p[base + e * (seg + 1) + q]) for q in range(seg)]; c = s.v(P[e], f, 0, 0); ids = [s.v(ring[q], f, (ring[q] - P[e]).dot(pr), (ring[q] - P[e]).dot(f.cross(pr))) for q in range(seg)]
                for q in range(seg): a, b = ids[q], ids[(q + 1) % seg]; s.tri(c, a, b) if e else s.tri(c, b, a)
        return s
    # 한 면만 있는 띠(새끼줄·문살처럼 가늘어서 뒷면이 안 보이는 것). up = 띠가 바라보는 쪽
    def rib(s, a, b, w, up=(0, 1, 0)):
        A, B, U = Vector(a), Vector(b), Vector(up); f = (B - A).normalized(); r = f.cross(U).normalized() * (w / 2); o = s.sol; s.sol = s.occ = False; s.quad(A - r, A + r, B + r, B - r, True) if (A + r - A + r).cross(B - A).dot(U) > 0 else s.quad(A + r, A - r, B - r, B + r, True); s.sol = o; s.occ = True; return s
    # 앞면만 있는 막대(문살·창살): xy 평면, z 앞
    def bar(s, x, y, z, w, h): o = s.sol; s.sol = s.occ = False; s.quad((x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h, z), (x - w / 2, y + h, z), h > w); s.sol = o; s.occ = True; return s
    def cyl(s, x, y, z, r0, r1, h, seg=10, cap=True): return s.tube([(x, y, z), (x, y + h, z)], lambda t: r0 + (r1 - r0) * t, seg, cap)
    # 돌림판 모양(항아리·드럼통): prof=[(반지름,높이)…] 아래→위
    def lathe(s, x, y, z, prof, seg=12, vs=1., close=True):
        n = len(prof); b = len(s.p); L = 0
        for k, (r, h) in enumerate(prof):
            a, c = prof[max(0, k - 1)], prof[min(n - 1, k + 1)]; dr, dh = c[0] - a[0], c[1] - a[1]; ln = math.hypot(dr, dh) or 1
            if k: L += math.hypot(r - prof[k - 1][0], h - prof[k - 1][1])
            for q in range(seg + 1): t = q / seg * 6.28318; s.v((x + math.cos(t) * r, y + h, z - math.sin(t) * r), (math.cos(t) * dh / ln, -dr / ln, -math.sin(t) * dh / ln), t * .3 * vs, L * vs)
        for k in range(n - 1):
            for q in range(seg): a = b + k * (seg + 1) + q; c = a + seg + 1; s.tri(a, a + 1, c); s.tri(a + 1, c + 1, c)
        return s
    # 매개변수 면: fn(u,v)->(x,y,z), u,v 0..1. uv=fn2(u,v,p)
    def sheet(s, fn, nu, nv, uv=None, flip=False, both=False):
        P = [[Vector(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]; b = len(s.p); su = [[0] * (nu + 1) for _ in range(nv + 1)]; sv = [[0] * (nu + 1) for _ in range(nv + 1)]
        for j in range(nv + 1):
            for i in range(1, nu + 1): su[j][i] = su[j][i - 1] + (P[j][i] - P[j][i - 1]).length
        for i in range(nu + 1):
            for j in range(1, nv + 1): sv[j][i] = sv[j - 1][i] + (P[j][i] - P[j - 1][i]).length
        for sd in ((0, 1) if both else (0,)):
            fl = flip != bool(sd)
            for j in range(nv + 1):
                for i in range(nu + 1):
                    d1 = P[j][min(nu, i + 1)] - P[j][max(0, i - 1)]; d2 = P[min(nv, j + 1)][i] - P[max(0, j - 1)][i]; n = d1.cross(d2)
                    if n.length < 1e-9: n = Vector((0, 1, 0))
                    n.normalize(); T = uv(i / nu, j / nv, P[j][i]) if uv else (su[j][i], sv[j][i]); s.v(P[j][i], -n if fl else n, *T)
            o = b + sd * (nu + 1) * (nv + 1)
            for j in range(nv):
                for i in range(nu): a = o + j * (nu + 1) + i; c = a + nu + 1; q = ((a, a + 1, c + 1), (a, c + 1, c)); [s.tri(*(t if not fl else t[::-1])) for t in q]
        return s
    # 두께 있는 판(벽): 2차원 바깥선·구멍을 파서 세운다. frame(u,v,w)->(x,y,z); u=가로, v=높이, w=두께(0=앞면, 1=뒷면)
    def slab(s, outline, holes, frame, thick, front, back=None, edge=None, cf=None, cb=None, ce=None, grid=1.1, uo=0, vo=0, edgeskip=None):
        pts = [Vector(p) for p in outline]; E = [(i, (i + 1) % len(pts)) for i in range(len(pts))]; F = [list(range(len(pts)))]
        for h in holes: b = len(pts); pts += [Vector(p) for p in h]; E += [(b + i, b + (i + 1) % len(h)) for i in range(len(h))]
        if grid:
            us = [p.x for p in pts]; vs = [p.y for p in pts]; u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs); nu = max(1, round((u1 - u0) / grid)); nv = max(1, round((v1 - v0) / grid)); from_in = lambda p: inside(p, outline) and not any(inside(p, h) for h in holes)
            for i in range(nu + 1):
                for j in range(nv + 1):
                    p = (u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv)
                    if from_in(p) and min(segd(p, outline), *[segd(p, h) for h in holes] or [9]) > grid * .3: pts.append(Vector(p))
        vo2, ed, fa, *_ = delaunay_2d_cdt(pts, E, [], 0, 1e-5); im = lambda q, w: frame(q.x, q.y, w)
        keep = [f for f in fa if (lambda c: inside(c, outline) and not any(inside(c, h) for h in holes))(((vo2[f[0]].x + vo2[f[1]].x + vo2[f[2]].x) / 3, (vo2[f[0]].y + vo2[f[1]].y + vo2[f[2]].y) / 3))]
        save = (s.layer, s.col); used = {}
        for w, lay, col in ((0, front, cf), (thick, back or front, cb or cf)):
            s.set(lay, col or save[1]); ids = {}
            f0 = keep[0]; a, b, c = [Vector(im(vo2[k], w)) for k in f0]; n = (b - a).cross(c - a).normalized(); out = Vector(im(vo2[f0[0]], 0)) - Vector(im(vo2[f0[0]], thick or .1)); fl = n.dot(out if w == 0 else -out) < 0; n = -n if fl else n
            for f in keep:
                q = [ids[k] if k in ids else ids.setdefault(k, s.v(im(vo2[k], w), n, vo2[k].x + uo, vo2[k].y + vo)) for k in f]; s.tri(*(q[::-1] if fl else q))
            if not thick: break
        if thick:
            cnt = {}
            for f in keep:
                for k in range(len(f)): a, b = f[k], f[(k + 1) % len(f)]; cnt.setdefault((min(a, b), max(a, b)), []).append((a, b))
            s.set(edge or back or front, ce or cf or save[1])
            for (a, b), l in cnt.items():
                if len(l) != 1: continue
                a, b = l[0]; A, B = vo2[a], vo2[b]
                if edgeskip and edgeskip(A, B): continue
                p0, p1, p2, p3 = im(A, 0), im(B, 0), im(B, thick), im(A, thick); m = Vector(((A.x + B.x) / 2, (A.y + B.y) / 2)); d = (B - A); nn = Vector((d.y, -d.x)).normalized() * .02; n3 = Vector(im(m + nn, 0)) - Vector(im(m, 0)); q = (Vector(p1) - Vector(p0)).cross(Vector(p3) - Vector(p0)); io = inside((m.x + nn.x, m.y + nn.y), outline) and not any(inside((m.x + nn.x, m.y + nn.y), h) for h in holes); n3 = -n3 if io else n3
                s.quad(p0, p1, p2, p3) if q.dot(n3) > 0 else s.quad(p1, p0, p3, p2)
        s.layer, s.col = save; return s
    # 깨진 돌·콘크리트 덩이(볼록)
    def chunk(s, x, y, z, size, sq=.7, n=9, uvs=1.):
        import bmesh; r = s.r; bm = bmesh.new(); e = Euler((r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))).to_matrix() if sq > .5 else Euler((r.uniform(-.3, .3), r.uniform(0, 6), r.uniform(-.3, .3))).to_matrix()
        for k in range(n): d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); q = Vector((max(-.72, min(.72, d.x)), max(-.72, min(.72, d.y)), max(-.72, min(.72, d.z)))); bm.verts.new((e @ Vector((q.x * size[0], q.y * size[1], q.z * size[2]))) + Vector((x, y, z)))
        try: bmesh.ops.convex_hull(bm, input=bm.verts)
        except Exception: bm.free(); return s
        for f in bm.faces:
            nn = f.normal; c = f.calc_center_median() - Vector((x, y, z)); nn = -nn if nn.dot(c) < 0 else nn; ax = max(range(3), key=lambda k: abs(nn[k])); vs = [v.co.copy() for v in f.verts]; fl = f.normal.dot(c) < 0; ids = [s.v(q, nn, *[(q.z, q.y), (q.x, q.z), (q.x, q.y)][ax]) for q in vs]; ids = ids[::-1] if fl else ids
            for k in range(1, len(ids) - 1): s.tri(ids[0], ids[k], ids[k + 1])
        bm.free(); return s
    # 모래주머니. l,w,h = 길이·너비·두께, nu,nv = 촘촘함
    def bag(s, x, y, z, yaw=0, l=.64, w=.38, h=.2, nu=8, nv=5, pitch=0, roll=0, k=1., sd=None):
        sd = s.r.random() * 99 if sd is None else sd; b0 = len(s.p); s.push(x, y, z, yaw, pitch, roll); a, b = l / 2, w / 2; near = nu > 12
        def f(u, v, top):
            U, V = math.sin((u - .5) * 3.14159), math.sin((v - .5) * 3.14159); eu, ev = abs(U), abs(V)
            X = U * a * (1 - .05 * ev ** 4 * (1 - eu ** 2)); Z = V * b * (1 - .10 * (1 - eu ** 2) * ev ** 6 - .22 * smooth(.62, 1, eu) ** 1.5); hh = max(0., (1 - eu ** 5.5) * (1 - ev ** 3.4)) ** .48
            n1 = nz(X * 3.1 + sd, Z * 3.1, sd) * .5 + nz(X * 7.3 - sd, Z * 7.3, sd + 3) * .22; tw = .10 * nz(sd, 3.3) * U * V; Y = h * .5 * (1 + (hh if top else -hh * (.90 if hh > .3 else 1)) * (1 + .30 * n1) + tw + .16 * nz(sd + 7, U * .8)); fold = 0
            if near and top: fold = (.010 * math.sin(V * 17 + sd + 3 * nz(sd, U * 3)) * smooth(.35, .95, eu) + .007 * math.sin(U * 21 + sd * 2 + 3 * nz(sd + 5, V * 3)) * smooth(.4, .95, ev) + .006 * nz(X * 16, Z * 16, sd) + .010 * -abs(nz(X * 6, Z * 9, sd + 9))) * (h / .2)
            return (X, Y + fold * min(1, hh * 2), Z)
        uo, vo = s.r.random() * 2, s.r.random() * 2; uv = lambda u, v, p: (uo + u * l, vo + v * w)
        s.sheet(lambda u, v: f(u, 1 - v, True), nu, nv, uv); s.sheet(lambda u, v: f(u, 1 - v, False), max(4, nu // 2), max(4, nv // 2), uv, flip=True); s._seam(b0, l, w); s.pop(); return s
    def _seam(s, b0, l, w):
        m3 = s.M.to_3x3(); im = s.M.inverted()
        for k in range(b0, len(s.p)):
            q = im @ Vector(s.p[k]); e = max(abs(q.x) / (l / 2), abs(q.z) / (w / 2))
            if e > .80: d = m3 @ Vector((q.x / l * (3 if abs(q.x) / l > abs(q.z) / w else .6), 0, q.z / w * (3 if abs(q.z) / w >= abs(q.x) / l else .6))); d.normalize(); t = smooth(.80, .98, e); s.n[k] = tuple((Vector(s.n[k]) * (1 - t) + d * t + Vector((0, .15 * t, 0))).normalized())
    # 간판: 칸 번호(pack_sign.py)를 네 점(왼아래·오른아래·오른위·왼위)에 붙인다. 세로 간판(12~15)은 up=True 로 위가 U 0 이 되게
    def sign(s, cell, a, b, c, d, up=False):
        u0, v0 = (cell % 2) * 2., (cell // 2) * .5; e = .012; A, B, C, D = map(Vector, (a, b, c, d)); n = (B - A).cross(D - A).normalized(); lay = s.layer; s.layer = 'sign'; U = [(u0 + e, v0 + .5 - e), (u0 + 2 - e, v0 + .5 - e), (u0 + 2 - e, v0 + e), (u0 + e, v0 + e)]
        if up: U = [(u0 + 2 - e, v0 + .5 - e), (u0 + 2 - e, v0 + e), (u0 + e, v0 + e), (u0 + e, v0 + .5 - e)]
        i = [s.v(q, n, *U[k]) for k, q in enumerate((A, B, C, D))]; s.tri(i[0], i[1], i[2]); s.tri(i[0], i[2], i[3]); s.layer = lay; return s
    # ---------- 마무리 ----------
    def tess(s, L=1.2):
        for _ in range(6):
            mid = {}; ni = []; nsl = []; nso = []; again = False; key = lambda k: (round(s.p[k][0], 4), round(s.p[k][1], 4), round(s.p[k][2], 4))
            def lng(a, b): return math.dist(s.p[a], s.p[b]) > L
            def m(a, b):
                q = (min(a, b), max(a, b))
                if q not in mid: mid[q] = len(s.p); s.p.append(tuple((s.p[a][k] + s.p[b][k]) / 2 for k in range(3))); n = Vector(s.n[a]) + Vector(s.n[b]); s.n.append(tuple(n.normalized())); s.t.append(((s.t[a][0] + s.t[b][0]) / 2, (s.t[a][1] + s.t[b][1]) / 2)); s.c.append(tuple((s.c[a][k] + s.c[b][k]) / 2 for k in range(3))); s.l.append(s.l[a])
                return mid[q]
            for (a, b, c), so, oc in zip(s.i, s.isol, s.iocc):
                pa, pb, pc = s.p[a], s.p[b], s.p[c]; e3 = (math.dist(pa, pb), math.dist(pb, pc), math.dist(pc, pa)); le = max(e3)
                if le > L: sp = sum(e3) / 2; ar = math.sqrt(max(0, sp * (sp - e3[0]) * (sp - e3[1]) * (sp - e3[2]))); thin = 2 * ar / le < .24
                else: thin = True
                if thin: ni.append((a, b, c)); nsl.append(so); nso.append(oc); continue
                e = [lng(a, b), lng(b, c), lng(c, a)]; k = sum(e)
                if not k: ni.append((a, b, c)); nsl.append(so); nso.append(oc); continue
                again = True
                if k == 3: x, y, z = m(a, b), m(b, c), m(c, a); T = [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
                else:
                    while not (e[0] and (k == 1 or e[1])): a, b, c = b, c, a; e = e[1:] + e[:1]
                    x = m(a, b)
                    if k == 1: T = [(a, x, c), (x, b, c)]
                    else: y = m(b, c); T = [(x, b, y), (a, x, y), (a, y, c)]
                ni += T; nsl += [so] * len(T); nso += [oc] * len(T)
            s.i, s.isol, s.iocc = ni, nsl, nso
            if not again: break
        return s
    # 가까이서 볼 수 있게 살짝 흔들기(같은 자리는 같이 움직여 틈이 없다)
    def rough(s, k=.02, f=1.7, only=None, fy=1.):
        for j, p in enumerate(s.p):
            if only and s.l[j] not in only: continue
            d = noise.noise_vector(Vector(p) * f); s.p[j] = (p[0] + d.x * k, p[1] + d.y * k * fy, p[2] + d.z * k)
        return s
    def bake(s, rays=40, dist=2.6, ground=True, gy=0., k=1.):
        bv = BVHTree.FromPolygons([Vector(p) for p in s.p], [t for t, o in zip(s.i, s.iocc) if o] or [(0, 0, 0)]); rnd = random.Random(5); D = []
        for j in range(rays): u = (j + .5) / rays; a = j * 2.399963; r = math.sqrt(u); D.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - u)))
        s.a = []; cache = {}
        for p, n in zip(s.p, s.n):
            key = (round(p[0], 2), round(p[1], 2), round(p[2], 2), round(n[0], 1), round(n[1], 1), round(n[2], 1))
            if key in cache: s.a.append(cache[key]); continue
            N = Vector(n); T = (Vector((0, 1, 0)) if abs(n[1]) < .9 else Vector((1, 0, 0))).cross(N).normalized(); B = N.cross(T); O = Vector(p) + N * .012; hit = 0
            for x, y, z in D:
                d = T * x + B * y + N * z; h = bv.ray_cast(O, d, dist); t = h[3]
                if ground and d.y < -1e-4: tg = (gy - O.y) / d.y; t = tg if tg >= 0 and (t is None or tg < t) else t; t = 0 if O.y < gy else t
                if t is not None and t < dist: hit += (1 - (t / dist)) ** .8
            a = .10 + .90 * max(0., 1 - hit / rays * k) ** 1.15; cache[key] = a; s.a.append(a)
        return s
    def box3(s): P = np.array(s.p); return P.min(0), P.max(0)
def inside(p, poly):
    x, y = p[0], p[1]; c = False; n = len(poly); j = n - 1
    for i in range(n):
        xi, yi = poly[i][0], poly[i][1]; xj, yj = poly[j][0], poly[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
        j = i
    return c
def segd(p, poly):
    m = 1e9; n = len(poly)
    for i in range(n): a, b = poly[i], poly[(i + 1) % n]; dx, dy = b[0] - a[0], b[1] - a[1]; l = dx * dx + dy * dy or 1e-9; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l)); m = min(m, math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t))
    return m
# 우툴두툴한 구멍(포탄 자국)
def jag(r, x, y, rx, ry=None, n=11, k=.35): ry = ry or rx; return [(x + math.cos(a) * rx * f, y + math.sin(a) * ry * f) for a, f in [(i / n * 6.28318 + r.uniform(-.15, .15), 1 + r.uniform(-k, k)) for i in range(n)]]
# 무너진 윗변: x0..x1 사이에서 fn(x)=높이 를 계단처럼 깨뜨린다(오른쪽→왼쪽 순서로 돌려준다)
def brokentop(r, x0, x1, fn, step=.45, k=.22):
    P = []; x = x1
    while x > x0 + step * .4: h = fn(x) + r.uniform(-k, k); P.append((x, h)); w = step * r.uniform(.5, 1.5); x2 = max(x0, x - w); P.append((x2 + .02, h + r.uniform(-.05, .05))); x = x2
    P.append((x0, fn(x0) + r.uniform(-k, k))); return P
def save(pack, models, rays=40):
    os.makedirs(OUT, exist_ok=True); layers = []; out = {}; blob = bytearray(); lay = lambda n: layers.index(n) if n in layers else (layers.append(n) or len(layers) - 1); mats = sorted(set(MAT.values()))
    def put(a): o = len(blob); blob.extend(a.tobytes()); blob.extend(b'\0' * (-len(blob) % 4)); return o
    tot = 0
    for g in models:
        P0 = [i for i, so in zip(g.i, g.isol) if so]; cp = list(g.p); cl = list(g.l)
        used = sorted({k for t in P0 for k in t}); wm = {}; w = {}
        for k in used: q = tuple(round(c, 3) for c in cp[k]); w[k] = wm.setdefault(q, len(wm))
        cpos = np.array(list(wm.keys()) or [(0, 0, 0)], np.float64); ctri = [(w[a], w[b], w[c]) for a, b, c in P0 if len({w[a], w[b], w[c]}) == 3]; cmat = [mats.index(MAT.get(cl[a], 'stone')) for a, b, c in P0 if len({w[a], w[b], w[c]}) == 3]
        ro = getattr(g, 'opt', {}); g.tess(ro.get('tess', 1.25)); g.bake(ro.get('rays', rays), ro.get('dist', 2.6), ro.get('ground', True), ro.get('gy', 0.), ro.get('k', 1.)); P = np.array(g.p, np.float64); lo = np.minimum(P.min(0), cpos.min(0)); hi = np.maximum(P.max(0), cpos.max(0)); sc = np.maximum(hi - lo, 1e-3) / 65535; q = lambda A: np.round((A - lo) / sc).astype(np.uint16)
        n = len(g.p); assert n < 65536, g.name; col = np.clip(np.column_stack([np.array(g.c) * 127.5, np.array(g.a) * 255]), 0, 255).astype(np.uint8); uv = np.array(g.t); uv -= np.floor(uv.min(0) / 4) * 4 if 'sign' in g.l else np.floor(uv.min(0)); uv = np.clip(np.round(uv * 512), 0, 65535).astype(np.uint16)
        out[g.name] = {'n': n, 'ni': len(g.i) * 3, 'lo': [round(float(v), 4) for v in lo], 'sc': [float(f'{v:.6g}') for v in sc], 'p': put(q(P)), 'o': put(np.round(np.array(g.n) * 127).astype(np.int8)), 't': put(uv), 'c': put(col), 'l': put(np.array([lay(k) for k in g.l], np.uint8)), 'i': put(np.array(g.i, np.uint16).ravel()), 'cn': len(wm), 'ci': len(ctri) * 3, 'cp': put(q(cpos)), 'cx': put(np.array(ctri, np.uint16).ravel()), 'cm': put(np.array(cmat, np.uint8)), 'hi': [round(float(v), 3) for v in hi]}
        for k in ('cover', 'mg', 'stand', 'roof'):
            if getattr(g, k): out[g.name][k] = [[round(v, 3) if isinstance(v, float) else v for v in c] for c in getattr(g, k)]
        if g.pts: out[g.name]['pts'] = {k: [round(c, 3) for c in v] for k, v in g.pts.items()}
        tot += len(g.i); print(f'{g.name:16s} v{n} t{len(g.i)} col{len(ctri)} size {[round(float(v), 2) for v in hi - lo]}', flush=True)
    f = OUT + pack + '.json'; json.dump({'v': 1, 'layers': layers, 'mats': mats, 'models': out, 'data': base64.b64encode(bytes(blob)).decode()}, open(f, 'w'), separators=(',', ':')); print(pack, 'models', len(models), 'tris', tot, 'KB', os.path.getsize(f) // 1024, 'layers', layers, flush=True)
