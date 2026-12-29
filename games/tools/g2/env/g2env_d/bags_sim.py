"""모래 자루를 하나씩 천 계산으로 눕히고 쌓는다 → art/g2env_d/tmp/bags_<이름>.npz (꼭짓점, 면, UV, 솔기 거리)
쓰기: python bags_sim.py <이름> [프레임]. 자루 하나 = 앞뒤 두 장을 솔기로 꿰맨 베개. 속을 채우는 힘(압력)과 솔기 오므림으로 주름이 생긴다."""
import bpy, sys, math, time, numpy as np
from mathutils import Matrix, Euler
OUT = '/work/games/art/g2env_d/tmp/'
NX, NY = 34, 22
def pillow(L, W, seed):  # 두 장짜리 베개: 가장자리는 함께 쓴다
    r = np.random.default_rng(seed); P, F, UV, E = [], [], [], []; top, bot = {}, {}
    for j in range(NY + 1):
        for i in range(NX + 1):
            u, v = i / NX, j / NY; edge = i in (0, NX) or j in (0, NY); e = min(u, 1 - u, 1) * L, min(v, 1 - v) * W; d = min(e)
            x, y = (u - .5) * L, (v - .5) * W; t = .030 * min(1, d / .05) ** .6; top[i, j] = len(P); P.append((x, y, t)); UV.append((u * L, v * W)); E.append(d)
            if edge: bot[i, j] = top[i, j]
            else: bot[i, j] = len(P); P.append((x, y, -t)); UV.append((u * L, v * W + W * 1.1)); E.append(d)
    for j in range(NY):
        for i in range(NX):
            a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1); F.append([top[q] for q in (a, b, c, d)]); F.append([bot[q] for q in (a, d, c, b)])
    P = np.array(P); P[:, 2] += r.normal(0, .0016, len(P)); return P, F, np.array(UV), np.array(E)
def mesh(name, P, F):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P], [], F); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def collider(o, th=.004, fr=8): m = o.modifiers.new('C', 'COLLISION'); o.collision.thickness_outer = th; o.collision.cloth_friction = fr; o.collision.damping = .6; return o
def drop(name, L, W, pos, yaw, seed, frames, press, squash=None, flat=.62):
    P, F, UV, E = pillow(L, W, seed); o = mesh(name, P, F); o.matrix_world = Matrix.Translation(pos) @ Euler((0, 0, yaw)).to_matrix().to_4x4()
    vg = o.vertex_groups.new(name='seam'); [vg.add([int(i)], float(max(0, 1 - e / .022)), 'REPLACE') for i, e in enumerate(E) if e < .022]
    c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality = 6; s.mass = .55; s.tension_stiffness = s.compression_stiffness = 22; s.shear_stiffness = 9; s.bending_stiffness = .22; s.tension_damping = s.compression_damping = 6; s.air_damping = 2.2; s.use_pressure = True; s.uniform_pressure_force = press; s.pressure_factor = 1.; s.vertex_group_shrink = 'seam'; s.shrink_min = 0.; s.shrink_max = .22; s.time_scale = 1.0
    k = c.collision_settings; k.use_collision = True; k.distance_min = .004; k.collision_quality = 3; k.use_self_collision = False; k.friction = 12
    sc = bpy.context.scene; c.point_cache.frame_start = 1; c.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); n = len(P); V = np.empty(n * 3); ev.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); M = np.array(o.matrix_world); V = V @ M[:3, :3].T + M[:3, 3]; bpy.data.objects.remove(o); sc.frame_set(1); return V, F, UV, E
if __name__ == '__main__':
    name = sys.argv[1]; fr = int(sys.argv[2]) if len(sys.argv) > 2 else 40; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.gravity = (0, 0, -9.8); sc.render.fps = 24
    import json; plan = json.load(open(OUT + f'plan_{name}.json')); T = time.time(); R = []
    if plan.get('floor') is not None: g = mesh('floor', np.array([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)]) + (0, 0, plan['floor']), [[0, 1, 2, 3]]); collider(g)
    for i, b in enumerate(plan['bags']):
        V, F, UV, E = drop(f'b{i}', b.get('l', .74), b.get('w', .47), b['p'], b.get('yaw', 0), i * 7 + 3, b.get('fr', fr), b.get('press', 5.)); lo, hi = V.min(0), V.max(0); print(i, 'z', np.round([lo[2], hi[2]], 3), '크기', np.round(hi - lo, 3), round(time.time() - T, 1), flush=True)
        R.append(V); collider(mesh(f'fix{i}', V, F))
    np.savez_compressed(OUT + f'bags_{name}.npz', V=np.array(R), F=np.array(F), UV=UV, E=E); print('끝', round(time.time() - T, 1))
