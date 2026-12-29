# 앱 표시(아이콘): 우리 모형 창고의 철모를 새벽빛에 비춰 굽고, 뒤에 새벽 산과 전선을 깐다
#   /opt/art/bin/python -I android/art/icon.py <철모 npz> <철모 그림.png>
import sys, math, numpy as np, bpy, bmesh
z = np.load(sys.argv[1], allow_pickle=False); out = sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
v = z['v0'].copy(); c = (v.min(0) + v.max(0)) / 2; v = (v - c) * 6.2; tri = z['tri0']
me = bpy.data.meshes.new('helmet'); me.from_pydata([(p[0], -p[2], p[1]) for p in v], [], [tuple(int(i) for i in t) for t in tri]); me.update()
ob = bpy.data.objects.new('helmet', me); sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
s = ob.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 3
def mat(name, base, rough, build=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough
    if build: build(m.node_tree, b)
    return m
def paint(t, b):      # 낡은 국방색: 큰 얼룩과 잔 긁힘, 그물 자국
    n, l = t.nodes, t.links; co = n.new('ShaderNodeTexCoord')
    a = n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = 2.6; a.inputs['Detail'].default_value = 9; l.new(co.outputs['Object'], a.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .34; r.color_ramp.elements[0].color = (.036, .040, .017, 1); r.color_ramp.elements[1].position = .7; r.color_ramp.elements[1].color = (.098, .100, .046, 1); l.new(a.outputs['Fac'], r.inputs['Fac']); l.new(r.outputs['Color'], b.inputs['Base Color'])
    f = n.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 120; f.inputs['Detail'].default_value = 3; l.new(co.outputs['Object'], f.inputs['Vector']); g = n.new('ShaderNodeBump'); g.inputs['Strength'].default_value = .16; g.inputs['Distance'].default_value = .01; l.new(f.outputs['Fac'], g.inputs['Height']); l.new(g.outputs['Normal'], b.inputs['Normal'])
ob.data.materials.append(mat('od', (.07, .075, .03), .56, paint))
# 그물: 철모를 살짝 부풀린 껍질의 모서리를 줄로 만든다
def net():
    import mathutils
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); em = ev.to_mesh(); bv = mathutils.bvhtree.BVHTree.FromPolygons([x.co.copy() for x in em.vertices], [tuple(p.vertices) for p in em.polygons])
    cu = bpy.data.curves.new('net', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0072; cu.bevel_resolution = 2; N, K = 30, 60
    def on(th, ph):
        d = mathutils.Vector((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph))); hit = bv.ray_cast(d * 4 + mathutils.Vector((0, 0, -.12)), -d)
        return hit[0] + hit[1].normalized() * .009 if hit and hit[0] else None
    for s in (1, -1):
        for i in range(N):
            pts = []
            for k in range(K + 1):
                ph = math.radians(-14 + 104 * k / K); th = 2 * math.pi * i / N + s * .92 * k / K; q = on(th, ph)
                if q is None: continue
                pts.append(q)
            if len(pts) < 8: continue
            sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
            for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new('net', cu); sc.collection.objects.link(o); o.data.materials.append(mat('rope', (.135, .120, .062), .9)); ev.to_mesh_clear()
net()
def lamp(kind, at, power, color, size=1.5, look=(0, 0, 0)):
    import mathutils
    l = bpy.data.lights.new('l', kind); l.energy = power; l.color = color; l.size = size; o = bpy.data.objects.new('l', l); o.location = at; o.rotation_euler = (mathutils.Vector(look) - mathutils.Vector(at)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
lamp('AREA', (2.6, 1.3, 1.5), 210, (1, .60, .30), 1.1); lamp('AREA', (-2.4, 1.6, 1.4), 60, (.52, .66, 1), 1.4); lamp('AREA', (-1.4, -3.2, 2.4), 92, (1, .90, .78), 2.2)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.24, .29, .40, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .34
import mathutils
cam = bpy.data.cameras.new('c'); cam.lens = 86; co = bpy.data.objects.new('c', cam); co.location = (-1.45, -5.4, .62); co.rotation_euler = (mathutils.Vector((0, 0, -.03)) - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(co); sc.camera = co
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 72; sc.cycles.use_denoising = True; r.film_transparent = True; r.resolution_x = r.resolution_y = 864; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = out; r.threads_mode = 'FIXED'; r.threads = 2; sc.view_settings.view_transform = 'AgX'
bpy.ops.render.render(write_still=True); print('ok', out)
