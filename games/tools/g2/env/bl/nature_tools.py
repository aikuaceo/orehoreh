"""폴리헤이븐 모형을 읽어 줄이고 도구함 겉면으로 옮기는 공용 함수"""
from geo import *
S = '/work/ph/'
def load(name): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{S}{name}/{name}.gltf'); return sorted([o for o in bpy.context.scene.objects if o.type == 'MESH'], key=lambda o: o.name)
def simplify(o, tris):
    import bmesh
    me = o.data; n = sum(len(p.vertices) - 2 for p in me.polygons); bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); m2 = bpy.data.meshes.new('s'); bm.to_mesh(m2); bm.free(); q = bpy.data.objects.new('s', m2); bpy.context.scene.collection.objects.link(q); md = q.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, tris / max(1, n)); md.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); e = q.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); V = np.array([v.co[:] for v in e.vertices]); V = np.column_stack([V[:, 0], V[:, 2], -V[:, 1]]); N = np.array([v.normal[:] for v in e.vertices]); N = np.column_stack([N[:, 0], N[:, 2], -N[:, 1]]); return V, N, [tuple(t.vertices) for t in e.loop_triangles]
def get(name, tris, part=0): o = load(name); return simplify(o[part % len(o)], tris)
def put(g, V, N, F, layer, col=(1, 1, 1), size=None, seat=.12, uvs=1., bark=False, at=(0, 0, 0), yaw=0):
    lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; k = (size / max(hi[0] - lo[0], hi[2] - lo[2])) if size else 1; V = (V - np.array((c[0], lo[1] + (hi[1] - lo[1]) * seat, c[2]))) * k; g.set(layer, col, True); mp = {}; H = (hi[1] - lo[1]) * k; g.push(*at, yaw)
    for f in F:
        fn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); ax = int(np.argmax(np.abs(fn))); ids = []
        for i in f:
            key = (i, ax)
            if key not in mp: p = V[i]; uv = (p[1], p[0] + p[2]) if bark else [(p[2], p[1]), (p[0], p[2]), (p[0], p[1])][ax]; dirt = lerp(.62, 1.05, smooth(-.05, .45 * H, p[1])); g.col = tuple(cc * dirt * (1 + .16 * nz(p[0] * .8, p[1] * .8, p[2] * .8)) for cc in col); mp[key] = g.v(tuple(p), tuple(N[i]), uv[0] * uvs, uv[1] * uvs)
            ids.append(mp[key])
        g.tri(*ids)
    g.pop(); return g
