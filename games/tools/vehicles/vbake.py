# vbake.py — 텍스처 칸마다 "차의 어디인가"를 알아낸다(위치·법선·재질·모서리 거리)와 빛 가림(AO) 굽기
import numpy as np, math
from vkit import *
from vkit import _corner

def raster(tris_uv, R):
    """삼각형마다 텍스처 공간에 그려, 칸 → (삼각형 번호, 무게중심 좌표)"""
    pid = np.full((R, R), -1, np.int32); b1 = np.zeros((R, R), np.float32); b2 = np.zeros((R, R), np.float32)
    P = tris_uv * R - .5
    lo = np.floor(P.min(1)).astype(int); hi = np.ceil(P.max(1)).astype(int); lo = np.clip(lo, 0, R - 1); hi = np.clip(hi, 0, R - 1)
    d = (P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 2, 0] - P[:, 0, 0]) * (P[:, 1, 1] - P[:, 0, 1])
    for i in np.nonzero(np.abs(d) > 1e-9)[0]:
        x0, y0 = lo[i]; x1, y1 = hi[i]; a, b, c = P[i]
        X = np.arange(x0, x1 + 1); Y = np.arange(y0, y1 + 1)[:, None]; k = 1 / d[i]
        u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) * k; v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) * k
        e = 1e-3; m = (u >= -e) & (v >= -e) & (u + v <= 1 + e)
        if not m.any(): continue
        s = (slice(y0, y1 + 1), slice(x0, x1 + 1)); pid[s][m] = i; b1[s][m] = u[m]; b2[s][m] = v[m]
    return pid, b1, b2

class Maps:
    """valid 칸만 1차원으로 편 자료. p=위치, n=법선, mat=재질 번호, piece=부품 번호, edge=볼록 모서리까지 거리(m), ao"""
    pass

def owner_buffers(v):
    """텍스처를 가진 원본 부품만. 삼각형별 부품 번호와 함께 돌려준다(바탕 자세, 차 전체 좌표)"""
    out = dict(pos=[], nrm=[], uv=[], tri=[], piece=[], tag=[]); n = 0
    for i, p in enumerate(v.pieces):
        if p.owner is not None or p.opt.get('nouv'): continue
        a = _corner(p.m, p.smooth); out['pos'].append(a['pos']); out['nrm'].append(a['nrm']); out['uv'].append(a['uv']); out['tri'].append(a['tri'] + n); out['piece'].append(np.full(len(a['tri']), i)); out['tag'].append(a['tag']); n += len(a['pos'])
    return {k: np.concatenate(x) for k, x in out.items()}

def edge_points(v, step=.012):
    """칠이 벗겨질 볼록 모서리를 점으로 뿌린다. 전개 조각의 경계이면서 꺾인 곳, 또는 깎은 면"""
    pts, wt = [], []
    for p in v.pieces:
        if p.owner is not None or p.opt.get('wear', 1) == 0 or p.mat in ('rubber', 'canvas', 'glass', 'leather', 'rope'): continue
        m = p.m; N, A = face_normals(m); key = {}; pid = [key.setdefault(tuple(q), len(key)) for q in np.round(m.v, 5)]; ed = {}
        for i, q in enumerate(m.f):
            for j in range(len(q)): a, b = q[j], q[(j + 1) % len(q)]; ed.setdefault((min(pid[a], pid[b]), max(pid[a], pid[b])), []).append((i, a, b))
        for e, fs in ed.items():
            if len(fs) != 2: continue
            (i, a, b), (j, _, _) = fs; c = np.dot(N[i], N[j])
            if m.tag[i] or m.tag[j]: ok = c < math.cos(rad(18))
            else: ok = c < math.cos(rad(33)) and m.grp[i] != m.grp[j]
            if not ok: continue
            ci = m.v[list(m.f[i])].mean(0); cj = m.v[list(m.f[j])].mean(0)
            if np.dot(N[i], cj - ci) > 1e-5: continue                        # 오목한 곳은 뺀다
            A0, B0 = m.v[a], m.v[b]; L = np.linalg.norm(B0 - A0); k = max(2, int(L / step) + 1)
            pts.append(A0 + (B0 - A0) * np.linspace(0, 1, k)[:, None]); wt.append(np.full(k, p.opt.get('wear', 1.0)))
    if not pts: return np.zeros((1, 3)) + 1e6, np.ones(1)
    return np.concatenate(pts), np.concatenate(wt)

def maps(v, R):
    from scipy.spatial import cKDTree
    b = owner_buffers(v); pid, u, w = raster(b['uv'][b['tri']], R); ok = pid >= 0; idx = np.nonzero(ok.reshape(-1))[0]; t = pid.reshape(-1)[idx]; u = u.reshape(-1)[idx][:, None]; w = w.reshape(-1)[idx][:, None]
    T = b['tri'][t]; f = lambda a: a[T[:, 0]] * (1 - u - w) + a[T[:, 1]] * u + a[T[:, 2]] * w
    m = Maps(); m.R = R; m.idx = idx; m.p = f(b['pos']).astype(np.float32); n = f(b['nrm']); m.n = (n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)).astype(np.float32)
    # 삼각형 자체의 방향(전개 방향을 3차원 방향으로 바꾸는 데도 쓴다)
    P = b['pos'][b['tri']]; U = b['uv'][b['tri']]; e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-14, 1e-14, det)[:, None]
    m.T = ((e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det)[t].astype(np.float32); m.B = ((e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det)[t].astype(np.float32)   # dP/du, dP/dv (텍스처 1칸 기준 아님, 0..1 기준)
    m.piece = b['piece'][t]; names = sorted({p.mat for p in v.pieces}); m.matnames = names; pm = np.array([names.index(p.mat) for p in v.pieces]); m.mat = pm[m.piece]; m.tint = np.array([p.tint for p in v.pieces], np.float32)[m.piece]
    ep, ew = edge_points(v); tr = cKDTree(ep); d, i = tr.query(m.p, k=1, distance_upper_bound=.08, workers=1); i = np.minimum(i, len(ep) - 1); m.edge = np.where(np.isfinite(d), d / np.maximum(ew[i], .05), 1.0).astype(np.float32)
    m.dens = float(getattr(v, 'density', 100)); return m

def dilate(img, mask):
    from scipy.ndimage import distance_transform_edt
    i = distance_transform_edt(~mask, return_distances=False, return_indices=True); return img[i[0], i[1]]

def bake_ao(v, R=1024, samples=48, dist=1.2, ground=True, threads=2, out=None):
    """사이클스로 빛 가림을 굽는다. 원본 부품만 굽고 나머지는 그림자 역할"""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    b = owner_buffers(v); keep = np.array([v.pieces[i].mat != 'clear' for i in b['piece']]); b = dict(b, tri=b['tri'][keep]); me = bpy.data.meshes.new('own'); me.from_pydata(b['pos'].tolist(), [], b['tri'].tolist()); uv = me.uv_layers.new(name='uv'); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); U = b['uv'][li].copy(); U[:, 1] = 1 - U[:, 1]; uv.data.foreach_set('uv', U.astype(np.float32).reshape(-1)); me.update()
    o = bpy.data.objects.new('own', me); sc.collection.objects.link(o)
    pos, tri, n = [], [], 0
    for p in v.pieces:
        if (p.owner is None and not p.opt.get('nouv')) or p.variant or p.opt.get('noocc') or p.mat == 'clear': continue
        a = _corner(p.m, 180); pos.append(a['pos']); tri.append(a['tri'] + n); n += len(a['pos'])
    if n:
        m2 = bpy.data.meshes.new('occ'); m2.from_pydata(np.concatenate(pos).tolist(), [], np.concatenate(tri).tolist()); m2.update(); sc.collection.objects.link(bpy.data.objects.new('occ', m2))
    if ground:
        g = bpy.data.meshes.new('g'); s = 30; g.from_pydata([(-s, -.005, -s), (-s, -.005, s), (s, -.005, s), (s, -.005, -s)], [], [(0, 1, 2, 3)]); g.update(); sc.collection.objects.link(bpy.data.objects.new('g', g))
    img = bpy.data.images.new('ao', R, R, float_buffer=True, alpha=False); mt = bpy.data.materials.new('m'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear()
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 8; ao.inputs['Distance'].default_value = dist; em = nt.nodes.new('ShaderNodeEmission'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(ao.outputs['AO'], em.inputs['Color']); nt.links.new(em.outputs[0], ou.inputs[0])
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.nodes.active = tx; me.materials.append(mt)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = max(1, samples // 8); sc.render.threads_mode = 'FIXED'; sc.render.threads = threads; sc.cycles.use_denoising = False
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.bake(type='EMIT', margin=0, use_clear=True)
    a = np.empty(R * R * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(R, R, 4)[::-1, :, 0].copy()
    pid, _, _ = raster(b['uv'][b['tri']], R); mk = pid >= 0; a = dilate(a, mk)
    from scipy.ndimage import median_filter, gaussian_filter
    a = gaussian_filter(median_filter(a, 3), .6)
    if out: np.save(out, (np.clip(a, 0, 1) * 65535).astype(np.uint16))
    return a

def trace_ao(v, R=1024, ns=20, dist=1.2, ground=True, out=None):
    """블렌더 없이 빛 가림을 잰다(ao.c). bake_ao 와 같은 재료·같은 결과 꼴"""
    import ctypes, os
    from scipy.ndimage import uniform_filter, gaussian_filter
    so = ctypes.CDLL(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'art/vehicles/cache/ao.so')); q = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t)); F, I = ctypes.c_float, ctypes.c_int
    b = owner_buffers(v); tri = b['tri'][np.array([v.pieces[i].mat != 'clear' for i in b['piece']])]; oc = [b['pos'][tri].reshape(-1, 9)]
    for p in v.pieces:
        if (p.owner is None and not p.opt.get('nouv')) or p.variant or p.opt.get('noocc') or p.mat == 'clear': continue
        a = _corner(p.m, 180); oc.append(a['pos'][a['tri']].reshape(-1, 9))
    oc = np.ascontiguousarray(np.concatenate(oc), np.float32); pid, u, w = raster(b['uv'][tri], R); mk = pid >= 0; idx = np.nonzero(mk.reshape(-1))[0].astype(np.int32); t = pid.reshape(-1)[idx]; u = u.reshape(-1)[idx][:, None]; w = w.reshape(-1)[idx][:, None]; T = tri[t]
    f = lambda a: (a[T[:, 0]] * (1 - u - w) + a[T[:, 1]] * u + a[T[:, 2]] * w).astype(np.float32); P = np.ascontiguousarray(f(b['pos'])); N = f(b['nrm']); N = np.ascontiguousarray(N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), np.float32)
    X = b['pos'][tri]; g = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); g = (g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12))[t].astype(np.float32); g *= np.where((g * N).sum(1) < 0, -1, 1)[:, None].astype(np.float32); g = np.ascontiguousarray(g); r = np.empty(len(idx), np.float32)
    so.ao(q(oc, F), I(len(oc)), q(P, F), q(N, F), q(g, F), q(idx, I), I(R), I(len(idx)), I(ns), F(dist), I(int(ground)), q(r, F))
    a = np.zeros(R * R, np.float32); a[idx] = r; a = dilate(a.reshape(R, R), mk); a = gaussian_filter(uniform_filter(a, 3), .45)
    if out: np.save(out, (np.clip(a, 0, 1) * 65535).astype(np.uint16))
    return a
