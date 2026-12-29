# vrender.py — 만든 모델을 사이클스로 찍어 확인한다.  (test/heavy 로 실행)
# 사용: /opt/art/bin/python -I vrender.py in.glb out.jpg [--views q,side,rear,front,top] [--res 900x520] [--spp 16] [--fig] [--clay] [--zoom 1] [--at x,y,z] [--az 35 --el 12] [--hide wreck]
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, mathutils
V = mathutils.Vector
a = sys.argv[1:]; src, out = os.path.abspath(a[0]), os.path.abspath(a[1]); o = dict(views='q,side,rear', res='900x520', spp='14', zoom='1', at='', lens='55', bg='1', sun='3.4', pitch='')
i = 2
while i < len(a):
    k = a[i][2:]
    if i + 1 < len(a) and not a[i + 1].startswith('--'): o[k] = a[i + 1]; i += 2
    else: o[k] = True; i += 1
W, H = map(int, o['res'].split('x'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=src)
hide = o.get('hide', 'wk_'); hide = hide.split(',') if isinstance(hide, str) else []
show = o.get('only'); show = show.split(',') if isinstance(show, str) else None
ms = []
for ob in list(sc.objects):
    if ob.type != 'MESH': continue
    chain = []; q = ob
    while q: chain.append(q.name); q = q.parent
    if any(n.startswith(h) for n in chain for h in hide if h) or (show and not any(n.startswith(h) for n in chain for h in show)): ob.hide_render = True; continue
    ms.append(ob)
bpy.context.view_layer.update()
P = [ob.matrix_world @ V(c) for ob in ms for c in ob.bound_box]; mn = V([min(p[i] for p in P) for i in range(3)]); mx = V([max(p[i] for p in P) for i in range(3)]); c = (mn + mx) / 2; r = (mx - mn).length / 2
print('SIZE', [round(v, 2) for v in (mx - mn)], 'TRIS', sum(len(p.vertices) - 2 for ob in ms for p in ob.data.polygons), 'OBJ', len(ms))
if o.get('clay'):
    cm = bpy.data.materials.new('clay'); cm.use_nodes = True; b = cm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.42, .42, .4, 1); b.inputs['Roughness'].default_value = .55
    for ob in ms:
        ob.data.materials.clear(); ob.data.materials.append(cm)
def mat(col, ro=.9):
    m = bpy.data.materials.new('x'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = ro; return m
if not o.get('noground'):
    g = bpy.data.meshes.new('g'); s = max(60, r * 12); z = float(o.get('gz', 0)); g.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('g', g); sc.collection.objects.link(go)
    m = mat((.22, .19, .15)); nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.7; n.inputs['Detail'].default_value = 9; cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (.13, .115, .09, 1); cr.color_ramp.elements[1].color = (.3, .265, .21, 1); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); g.materials.append(m)
if o.get('fig'):   # 키 1.75 m 상자 사람
    def bx(x, y, z, sx, sy, sz):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); q = bpy.context.object; q.scale = (sx, sy, sz); q.data.materials.append(figm)
    figm = mat((.55, .42, .3)); fx = mn.x - .7; fy = mn.y + (mx.y - mn.y) * .35
    for sx in (-.1, .1): bx(fx + sx, fy, .43, .15, .17, .86)
    bx(fx, fy, 1.17, .46, .24, .62); bx(fx, fy, 1.62, .18, .2, .26)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements
e[0].position = 0; e[0].color = (.32, .31, .29, 1); e[1].position = 1; e[1].color = (.28, .38, .55, 1); q = e.new(.03); q.color = (.75, .78, .8, 1); q = e.new(.35); q.color = (.5, .6, .72, 1); bg.inputs[1].default_value = .85 * float(o['bg'])
l = bpy.data.lights.new('l', 'SUN'); l.energy = float(o['sun']); l.angle = .02; l.color = (1, .95, .87); lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(o['spp']); sc.render.threads_mode = 'FIXED'; sc.render.threads = int(o.get('threads', 2)); sc.cycles.max_bounces = 4; sc.cycles.use_adaptive_sampling = True
try: sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as ex: print('denoise', ex); sc.cycles.use_denoising = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(o.get('ev', .25)); sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.clip_end = 5000
# glTF 앞(+z) 은 블렌더에서 -Y. 방위각 0 = 앞에서 본 모습, 90 = 차의 왼쪽(+x)
VW = {'q': (35, 14), 'q2': (-38, 20), 'side': (90, 3), 'sideR': (-90, 3), 'rear': (148, 18), 'rear2': (-145, 12), 'front': (0, 5), 'back': (180, 5), 'top': (0, 89.9), 'hi': (40, 38), 'low': (28, 3), 'under': (40, -25)}
files = []
for vn in o['views'].split(','):
    if vn in VW: az, el = VW[vn]
    elif ':' in vn: az, el = map(float, vn.split(':'))
    else: az, el = float(o.get('az', 35)), float(o.get('el', 12))
    A, E = math.radians(az), math.radians(el); d = V((math.cos(E) * math.sin(A), -math.cos(E) * math.cos(A), math.sin(E)))
    tgt = c.copy()
    if o['at']: q = [float(t) for t in o['at'].split(',')]; tgt = V((q[0], -q[2], q[1]))
    ortho = vn in ('side', 'sideR', 'front', 'back', 'top') and not o.get('persp'); z = float(o['zoom'])
    if ortho:
        cam.type = 'ORTHO'; R = co.matrix_world; rq = d.to_track_quat('Z', 'Y'); ex = [max(abs((rq.inverted() @ (p - tgt))[k]) for p in P) for k in (0, 1)]; cam.ortho_scale = max(ex[0] * 2.12, ex[1] * 2.12 * W / H) / z; co.location = tgt + d * r * 4
    else:
        cam.type = 'PERSP'; cam.lens = float(o['lens']); fov = 2 * math.atan(18 / cam.lens); rq = d.to_track_quat('Z', 'Y'); L = [rq.inverted() @ (p - tgt) for p in P]; tx = math.tan(fov / 2); ty = tx * H / W
        D = max(max(abs(p.x) / tx, abs(p.y) / ty) + p.z for p in L) * 1.06; co.location = tgt + d * D / z
    co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    la = az + float(o.get('sunaz', 38)); le = float(o.get('sunel', 46)); lo.rotation_euler = V((math.cos(math.radians(le)) * math.sin(math.radians(la)), -math.cos(math.radians(le)) * math.cos(math.radians(la)), math.sin(math.radians(le)))).to_track_quat('Z', 'Y').to_euler()
    f = out if len(o['views'].split(',')) == 1 else out.rsplit('.', 1)[0] + '_' + vn.replace(':', '_') + '.jpg'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); files.append(f); print('saved', f, flush=True)
if len(files) > 1:
    from PIL import Image
    im = [Image.open(f) for f in files]; cols = int(o.get('cols', 1 if len(im) < 4 else 2)); rows = math.ceil(len(im) / cols); S = Image.new('RGB', (cols * W, rows * H))
    for k, x in enumerate(im): S.paste(x, ((k % cols) * W, (k // cols) * H))
    S.save(out, quality=90); print('sheet', out)
    for f in files: os.remove(f)
