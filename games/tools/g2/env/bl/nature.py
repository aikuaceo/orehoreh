"""자연물: 폴리헤이븐 바위·그루터기·쓰러진 나무를 줄여서(decimate) 도구함 겉면으로 바꾸고, 부러진 나무·뿌리·돌무더기를 만든다 → kit/nature.json"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from geo import *
S = '/work/ph/'
def load(name):
    """glTF → 여러 덩어리 [(정점 Nx3(y 위), 삼각형)] (떨어진 조각별)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{S}{name}/{name}.gltf'); obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']; return obs
def simplify(o, tris):
    import bmesh
    dg = bpy.context.evaluated_depsgraph_get(); me = o.data; n = sum(len(p.vertices) - 2 for p in me.polygons); bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); m2 = bpy.data.meshes.new('s'); bm.to_mesh(m2); bm.free(); q = bpy.data.objects.new('s', m2); bpy.context.scene.collection.objects.link(q); md = q.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, tris / max(1, n)); md.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); e = q.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); V = np.array([v.co[:] for v in e.vertices]); V = np.column_stack([V[:, 0], V[:, 2], -V[:, 1]]); N = np.array([v.normal[:] for v in e.vertices]); N = np.column_stack([N[:, 0], N[:, 2], -N[:, 1]]); F = [tuple(t.vertices) for t in e.loop_triangles]; return V, N, F
def put(g, V, N, F, layer, col=(1, 1, 1), size=None, seat=.12, uvs=1., bark=False):
    """size=가장 긴 가로 길이. seat=바닥에 묻히는 비율. 상자 투영 UV"""
    lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; k = (size / max(hi[0] - lo[0], hi[2] - lo[2])) if size else 1; V = (V - np.array((c[0], lo[1] + (hi[1] - lo[1]) * seat, c[2]))) * k; g.set(layer, col, True); mp = {}
    for f in F:
        fn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); ax = int(np.argmax(np.abs(fn))); ids = []
        for i in f:
            key = (i, ax)
            if key not in mp: p = V[i]; uv = (p[1], p[0] + p[2]) if bark else [(p[2], p[1]), (p[0], p[2]), (p[0], p[1])][ax]; dirt = lerp(.62, 1.05, smooth(-.05, .45 * (hi[1] - lo[1]) * k, p[1])); g.col = tuple(cc * dirt * (1 + .16 * nz(p[0] * .8, p[1] * .8, p[2] * .8)) for cc in col); mp[key] = g.v(tuple(p), tuple(N[i]), uv[0] * uvs, uv[1] * uvs)
            ids.append(mp[key])
        g.tri(*ids)
    return g
def main():
    M = []; RK = (1.0, 1.02, 1.04)
    def rock(name, src, part, tris, size, seat=.14, col=RK, cover=None):
        obs = sorted(load(src), key=lambda o: o.name); o = obs[part % len(obs)]; V, N, F = simplify(o, tris); g = G(name, 1); put(g, V, N, F, 'rock', col, size, seat); a, b = g.box3(); h = b[1]; g.opt = {'dist': 1.4, 'tess': 9, 'rays': 28}
        if h > .55: g.cover = [(0, float(a[2]) - .45, math.pi, 'rock', round(min(1.7, float(h) * .85), 2))]
        M.append(g)
    rock('rock_a', 'namaqualand_boulder_02', 0, 420, 2.4); rock('rock_b', 'namaqualand_boulder_03', 0, 420, 2.0); rock('rock_c', 'namaqualand_boulder_05', 0, 380, 1.5); rock('rock_d', 'boulder_01', 0, 420, 3.0); rock('rock_e', 'rock_07', 0, 260, 1.1); rock('rock_f', 'rock_09', 0, 260, .9); rock('rock_big', 'coast_land_rocks_02', 0, 900, 6.5, .10); rock('rock_big2', 'coast_land_rocks_04', 0, 900, 7.5, .10); rock('cliff_a', 'rock_face_01', 0, 1100, 9., .06); rock('cliff_b', 'rock_face_02', 0, 1100, 9., .06)
    # 자갈·돌무더기
    g = G('stones', 41); r = g.r; [(g.set('rock', g.vary((1, 1.02, 1.04), .25), True), g.chunk(r.gauss(0, .8), .02, r.gauss(0, .7), (r.uniform(.06, .26), r.uniform(.05, .16), r.uniform(.06, .22)), .3, 9)) for _ in range(26)]; g.opt = {'dist': .6, 'tess': 9}; M.append(g)
    # 그루터기·쓰러진 나무
    for nm, src, tr, sz, ly in (('stump_a', 'tree_stump_01', 420, 1.1, 'bark'), ('stump_b', 'tree_stump_02', 420, 1.0, 'bark'), ('log_a', 'dead_tree_trunk', 700, 4.6, 'bark'), ('log_b', 'dead_tree_trunk_02', 700, 5.2, 'bark'), ('roots_a', 'root_cluster_01', 700, 1.6, 'bark')):
        obs = sorted(load(src), key=lambda o: -len(o.data.vertices)); V, N, F = simplify(obs[0], tr); g = G(nm, 2); put(g, V, N, F, ly, (.80, .84, .86), sz, .06, 1., True); g.opt = {'dist': 1., 'tess': 9, 'rays': 28}; h = g.box3()[1][1]
        if nm[:3] == 'log': g.cover = [(0, float(g.box3()[0][2]) - .4, math.pi, 'rock', round(float(h), 2))]
        M.append(g)
    # 포격에 부러진 나무(입체): 가까운 곳과 능선 실루엣용
    def curve(p, d, L, n, wob, r, up=0): P = [Vector(p)]; d = Vector(d).normalized(); [(d := (d + Vector((r.gauss(0, wob), r.gauss(0, wob) + up, r.gauss(0, wob)))).normalized(), P.append(P[-1] + d * (L / n))) for _ in range(n)]; return P, d
    for i, (H, R, nb, lean) in enumerate([(5.4, .17, 5, .06), (3.2, .20, 3, -.10), (6.8, .15, 8, .03), (4.2, .13, 5, .16), (1.9, .22, 1, .02)]):
        g = G('snag_' + 'abcde'[i], 60 + i); r = g.r; C = (.46, .47, .48); g.set('bark', C, True); P, d = curve((0, -.3, 0), (lean, 1, 0), H, 8, .035, r); g.tube(P, lambda t, R=R: R * (1.35 - .35 * min(1, t * 4)) * (1 - .32 * t), 8, False, wob=.18); e = P[-1]
        for k in range(8): a = k * .785; o = Vector((math.cos(a), 0, math.sin(a))) * R * .55; g.set('wood', (1.05, .92, .74), False); g.beam(e + o - Vector((0, .25, 0)), e + o * r.uniform(.6, 1.3) + d * r.uniform(.12, .85), R * .42, R * .22, r.uniform(0, 3), .12)
        for k in range(nb):
            t = r.uniform(.35, .95); p = P[int(t * 8)]; a = r.uniform(0, 6.28); Q, bd = curve(p, (math.cos(a), r.uniform(.2, .8), math.sin(a)), r.uniform(.25, .6) * H * .5, 5, .10, r); g.set('bark', C, False); g.tube(Q, lambda t, R=R: R * .36 * (1 - .75 * t), 5, True, wob=.1); [g.tube(curve(Q[r.randint(1, 5)], (r.gauss(0, 1), r.uniform(0, 1), r.gauss(0, 1)), r.uniform(.3, .9), 3, .12, r)[0], lambda t, R=R: R * .13 * (1 - .8 * t), 3, False) for _ in range(r.randint(1, 3))]
        g.opt = {'dist': 1., 'tess': 9, 'rays': 24}; M.append(g)
    # 가까운 자리용 소나무 줄기(진지 옆)
    g = G('trunk_pine', 70); r = g.r; P, d = curve((0, -.4, 0), (.05, 1, 0), 9., 14, .03, r); g.set('bark', (1.0, .98, .95), True); g.tube(P, lambda t: .21 * (1.5 - .5 * min(1, t * 6)) * (1 - .45 * t), 14, True, wob=.10); g.opt = {'dist': 1.4, 'tess': 2}; M.append(g)
    # 산비탈 잔가지 더미
    g = G('branches', 71); r = g.r
    for k in range(16): a = r.uniform(0, 6.28); Q, _ = curve((r.gauss(0, .7), r.uniform(.03, .25), r.gauss(0, .5)), (math.cos(a), r.uniform(-.05, .25), math.sin(a)), r.uniform(.7, 2.2), 4, .10, r); g.set('bark', g.vary((.6, .58, .55), .2), False); g.tube(Q, lambda t, R=r.uniform(.012, .035): R * (1 - .7 * t), 4, False); [g.tube(curve(Q[j], (r.gauss(0, 1), r.uniform(0, .6), r.gauss(0, 1)), r.uniform(.2, .6), 2, .1, r)[0], .007, 3, False) for j in (1, 2, 3)]
    g.opt = {'dist': .7, 'tess': 9}; M.append(g)
    save('nature', M)
main()
