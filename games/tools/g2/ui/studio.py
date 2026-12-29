"""Blender studio for the pictures of people in game 2 (title sniper, radio portraits). Everything is built here from CC0 parts:
MakeHuman/MPFB2 base body (CC0), Poly Haven textures and skies (CC0), g2view's rifle; helmet, net, leaves, webbing, hair are made by this file.
    test/heavy /opt/art/bin/python -I tools/g2/ui/portraits.py noeul out.png [--q 1]
The body and cloth tools are a frozen copy of tools/human (art/g2ui/studio), so that work going on there cannot break these pictures."""
import sys, os, math, json, base64, random
GA = '/work/games'; S = os.path.dirname(GA); HU = GA + '/art/g2ui/studio'; sys.path.insert(0, HU)
import numpy as np, bpy, mathutils
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mh, people, clips, cloth, skin
from rig import *
TEX = S + '/ph/_tex/'; HDRI = S + '/ph/_hdri/'
def B(v): v = np.asarray(v, float); return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)      # glTF (Y up, faces +Z) -> Blender (Z up, faces -Y)
def lin(*c): c = np.array(c, float) / 255; return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4))
def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

# ---------------------------------------------------------------- scene
def scene(w, h, spp=64, threads=3, transparent=True, look='AgX - Medium High Contrast', exposure=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    s.render.threads_mode = 'FIXED'; s.render.threads = threads; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100; s.render.film_transparent = transparent
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.use_persistent_data = False
    return s
def camera(pos, look, fov=None, lens=None, roll=0, focus=None, fstop=2.8, sensor=36):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); o.location = B(pos); d = Vector(B(look)) - Vector(B(pos)); q = d.to_track_quat('-Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ mathutils.Quaternion((0, 0, 1), roll)
    c.sensor_fit = 'VERTICAL'; c.sensor_height = 24
    if fov: c.angle_y = math.radians(fov)
    elif lens: c.lens = lens
    if focus: c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop
    c.clip_start = .01; bpy.context.scene.camera = o; return o
def light(kind, pos, look, power, size=.5, color=(1, 1, 1), size_y=None, spread=None):
    l = bpy.data.lights.new(kind, kind); l.energy = power; l.color = color; o = bpy.data.objects.new(kind, l); bpy.context.scene.collection.objects.link(o); o.location = B(pos); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(B(look)) - Vector(B(pos))).to_track_quat('-Z', 'Y')
    if kind == 'AREA':
        l.size = size
        if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
        if spread: l.spread = math.radians(spread)
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    return o
def sky(hdr=None, strength=1., yaw=0, tint=(1, 1, 1), top=None, bottom=None):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); bg.inputs['Strength'].default_value = strength; tc = t.nodes.new('ShaderNodeTexCoord')
    if hdr:
        m = t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value = (0, 0, math.radians(yaw)); e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(HDRI + hdr); t.links.new(tc.outputs['Generated'], m.inputs['Vector']); t.links.new(m.outputs['Vector'], e.inputs['Vector'])
        x = t.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = tint; t.links.new(e.outputs['Color'], x.inputs[0]); t.links.new(x.outputs[0], bg.inputs['Color'])
    else:
        sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'], sp.inputs[0]); r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[0].color = (*(bottom or (.05, .05, .045)), 1); r.color_ramp.elements[1].position = .75; r.color_ramp.elements[1].color = (*(top or (.5, .6, .65)), 1)
        a = t.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .5; a.inputs[2].default_value = .5; t.links.new(sp.outputs['Z'], a.inputs[0]); t.links.new(a.outputs[0], r.inputs['Fac']); t.links.new(r.outputs['Color'], bg.inputs['Color'])
def render(path, border=None):
    s = bpy.context.scene; s.render.filepath = path
    if border: s.render.use_border = True; s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = border
    bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- materials (small node language)
class M:
    def __init__(s, name, rough=.8, metal=0., color=(.5, .5, .5), spec=.5):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.p = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED'); s.set(**{'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec}); s.p.inputs['Base Color'].default_value = (*color, 1); s._tc = None
    def set(s, **k):
        for a, v in k.items():
            i = s.p.inputs[a.replace('_', ' ')]
            if hasattr(v, 'links'): s.t.links.new(v, i)
            else: i.default_value = v
        return s
    def n(s, kind, **k): return s.t.nodes.new('ShaderNode' + kind)
    def put(s, sock, v):
        if hasattr(v, 'is_output') or hasattr(v, 'links'): s.t.links.new(v, sock)
        else:
            try: sock.default_value = v
            except Exception: sock.default_value = (*v, 1) if hasattr(v, '__len__') and len(v) == 3 else v
    def coord(s, k='Object'):
        if not s._tc: s._tc = s.n('TexCoord')
        return s._tc.outputs[k]
    def attr(s, name, out='Fac'): a = s.n('Attribute'); a.attribute_name = name; return a.outputs[out]
    def noise(s, scale=10, detail=4, rough=.55, v=None, dist=0.): a = s.n('TexNoise'); s.put(a.inputs['Vector'], v or s.coord()); a.inputs['Scale'].default_value = scale; a.inputs['Detail'].default_value = detail; a.inputs['Roughness'].default_value = rough; a.inputs['Distortion'].default_value = dist; return a.outputs[0]
    def vor(s, scale=10, v=None, feature='F1'): a = s.n('TexVoronoi'); a.feature = feature; s.put(a.inputs['Vector'], v or s.coord()); a.inputs['Scale'].default_value = scale; return a.outputs[0]
    def wave(s, scale=10, dist=0., v=None, axis='X'): a = s.n('TexWave'); a.bands_direction = axis; s.put(a.inputs['Vector'], v or s.coord()); a.inputs['Scale'].default_value = scale; a.inputs['Distortion'].default_value = dist; return a.outputs[1]
    def math(s, op, a, b=0., c=0.): m = s.n('Math'); m.operation = op; s.put(m.inputs[0], a); s.put(m.inputs[1], b); s.put(m.inputs[2], c); return m.outputs[0]
    def ramp(s, x, lo, hi, a=0., b=1.): m = s.n('MapRange'); m.interpolation_type = 'SMOOTHSTEP'; s.put(m.inputs[0], x); m.inputs[1].default_value = lo; m.inputs[2].default_value = hi; m.inputs[3].default_value = a; m.inputs[4].default_value = b; return m.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        m = s.n('Mix'); m.data_type = 'RGBA'; m.blend_type = mode; m.clamp_factor = True; s.put(m.inputs[0], f)
        for i, v in ((6, a), (7, b)): s.put(m.inputs[i], (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v)
        return m.outputs[2]
    def img(s, path, scale=1., raw=False, v=None, box=True, ext='REPEAT'):
        t = s.n('TexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.extension = ext
        if raw: t.image.colorspace_settings.name = 'Non-Color'
        if box and v is None: t.projection = 'BOX'; t.projection_blend = .25
        mp = s.n('Mapping'); mp.inputs['Scale'].default_value = (scale,) * 3; s.put(mp.inputs['Vector'], v or s.coord()); s.t.links.new(mp.outputs[0], t.inputs['Vector']); return t.outputs[0]
    def bump(s, h, dist=.001, strength=1., normal=None):
        b = s.n('Bump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist; s.put(b.inputs['Height'], h)
        if normal is not None: s.t.links.new(normal, b.inputs['Normal'])
        return b.outputs[0]
    def rgb2bw(s, c): a = s.n('RGBToBW'); s.put(a.inputs[0], c); return a.outputs[0]

# ---------------------------------------------------------------- objects
def link(o, mat=None):
    bpy.context.scene.collection.objects.link(o)
    if mat: o.data.materials.append(mat.m if isinstance(mat, M) else mat)
    return o
def mesh(name, v, f, mat=None, smooth=True, uv=None, attrs=None, subsurf=0, solid=0., space='gl'):
    """v in glTF space (or Blender space with space='bl')"""
    me = bpy.data.meshes.new(name); v = B(v) if space == 'gl' else np.asarray(v, float); me.from_pydata([tuple(x) for x in v], [], [tuple(int(i) for i in q) for q in f]); me.validate(clean_customdata=False); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    if uv is not None: li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, np.float32)[li].ravel())
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1: me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', a)
        else: me.color_attributes.new(k, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[a, np.ones(len(a), np.float32)].astype(np.float32).ravel())
    o = link(bpy.data.objects.new(name, me), mat)
    if solid: m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = solid; m.offset = 1
    if subsurf: m = o.modifiers.new('u', 'SUBSURF'); m.levels = m.render_levels = subsurf
    return o
def strands(name, P, rad, mat):
    """hair: P (n strands, k points, 3) in glTF space, rad radius at the root (tapers) or (n,k)"""
    P = np.asarray(P, float); n, k = P.shape[:2]; c = bpy.data.hair_curves.new(name); c.add_curves([k] * n); c.attributes['position'].data.foreach_set('vector', B(P).astype(np.float32).ravel()); r = np.broadcast_to(np.asarray(rad, float).reshape(-1, 1) * np.linspace(1, .35, k), (n, k)) if np.ndim(rad) < 2 else rad
    a = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.ascontiguousarray(r, np.float32).ravel()); return link(bpy.data.objects.new(name, c), mat)
def tubes(name, lines, rad, mat, res=3):
    """round cords: list of (k,3) polylines in glTF space"""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = rad; c.bevel_resolution = res; c.use_fill_caps = True
    for L in lines:
        if len(L) < 2: continue
        s = c.splines.new('POLY'); s.points.add(len(L) - 1); s.points.foreach_set('co', np.c_[B(L), np.ones(len(L))].astype(np.float32).ravel())
    return link(bpy.data.objects.new(name, c), mat)
def ribbon(P, N, w, sides=1, taper=None):
    """a strap: centre line P (k,3), face normal N (k,3), width w -> v, f (3 vertices across)"""
    P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); N = unit(N - (N * T).sum(1, keepdims=True) * T); X = np.cross(T, N); wv = (np.full(len(P), w) if np.ndim(w) == 0 else np.asarray(w)) / 2
    v = np.stack([P - X * wv[:, None], P + N * wv[:, None] * .06, P + X * wv[:, None]], 1).reshape(-1, 3); f = [(3 * i + j, 3 * i + j + 1, 3 * i + 4 + j, 3 * i + 3 + j) for i in range(len(P) - 1) for j in (0, 1)]; return v, f
def join(parts):
    v, f, o = [], [], 0
    for a, b in parts: v.append(np.asarray(a, float)); f += [tuple(i + o for i in q) for q in b]; o += len(a)
    return np.concatenate(v), f
def subdiv_np(v, q, n=1, attrs=None):      # smooth (Catmull-Clark) subdivision through cloth.subdivide is only for garments; heads use a modifier
    raise NotImplementedError
def spline(P, n):
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(d / d[-1], P)(np.linspace(0, 1, n))
