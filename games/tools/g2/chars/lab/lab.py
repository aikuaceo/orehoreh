"""Portrait studio of game 2: scene, light, materials, meshes, hair strands (Blender as a module, Cycles on the CPU).
All coordinates are glTF space (metres, Y up, the person faces +Z, the person's left = +X). Sources: MakeHuman/MPFB2 base body (CC0); everything else is made here."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); GAMES = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE)))); S_ = os.path.dirname(GAMES)
for p in (GAMES + '/tools/human', HERE):
    if p not in sys.path: sys.path.insert(0, p)
import numpy as np
import mh, people, cloth, skin
from rig import *
try:
    import bpy, mathutils; from mathutils import Vector; from mathutils.bvhtree import BVHTree
except ImportError: bpy = None
TEX = S_ + '/ph/_tex/'; HDRI = S_ + '/ph/_hdri/'
def B(v): v = np.asarray(v, float); return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)
def lin(*c): c = np.array(c, float) / 255; return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4))
def lin1(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def ss(x, a=0., b=1.): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
# ---------------------------------------------------------------- scene
def scene(w, h, spp=64, threads=2, look='AgX - Medium High Contrast', exposure=0., thr=.02, clay=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = thr; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3
    s.render.threads_mode = 'FIXED'; s.render.threads = threads; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100; s.render.film_transparent = True; s.cycles_curves.shape = 'RIBBONS'
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.use_persistent_data = False; return s
def camera(pos, look, fov=20., roll=0, focus=None, fstop=2.8):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); o.location = B(pos); d = Vector(B(look)) - Vector(B(pos)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('-Z', 'Y') @ mathutils.Quaternion((0, 0, 1), roll); c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.angle_y = math.radians(fov); c.clip_start = .01
    if focus: c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o; return o
def light(kind, pos, look, power, size=.5, color=(1, 1, 1), size_y=None, spread=None):
    l = bpy.data.lights.new(kind, kind); l.energy = power; l.color = color; o = bpy.data.objects.new(kind, l); bpy.context.scene.collection.objects.link(o); o.location = B(pos); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(B(look)) - Vector(B(pos))).to_track_quat('-Z', 'Y')
    if kind == 'AREA':
        l.size = size
        if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
        if spread: l.spread = math.radians(spread)
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    return o
def sky(strength=1., top=(.5, .6, .65), bottom=(.05, .05, .045)):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); bg.inputs['Strength'].default_value = strength; tc = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'], sp.inputs[0]); r = t.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .35; e[0].color = (*bottom, 1); e[1].position = .75; e[1].color = (*top, 1); a = t.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .5; a.inputs[2].default_value = .5; t.links.new(sp.outputs['Z'], a.inputs[0]); t.links.new(a.outputs[0], r.inputs['Fac']); t.links.new(r.outputs['Color'], bg.inputs['Color'])
def render(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
# ---------------------------------------------------------------- materials (small node language)
class M:
    def __init__(s, name, rough=.8, metal=0., color=(.5, .5, .5), spec=.5):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.p = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED'); s.set(**{'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec}); s.p.inputs['Base Color'].default_value = (*color, 1); s._tc = None
    def set(s, **k):
        for a, v in k.items():
            i = s.p.inputs[a.replace('_', ' ')]
            if hasattr(v, 'links'): s.t.links.new(v, i)
            else: i.default_value = (*v, 1) if hasattr(v, '__len__') and len(v) == 3 and i.type == 'RGBA' else v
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
    def vor(s, scale=10, v=None, feature='F1', out=0): a = s.n('TexVoronoi'); a.feature = feature; s.put(a.inputs['Vector'], v or s.coord()); a.inputs['Scale'].default_value = scale; return a.outputs[out]
    def wave(s, scale=10, dist=0., v=None, axis='X'): a = s.n('TexWave'); a.bands_direction = axis; s.put(a.inputs['Vector'], v or s.coord()); a.inputs['Scale'].default_value = scale; a.inputs['Distortion'].default_value = dist; return a.outputs[1]
    def math(s, op, a, b=0., c=0.): m = s.n('Math'); m.operation = op; s.put(m.inputs[0], a); s.put(m.inputs[1], b); s.put(m.inputs[2], c); return m.outputs[0]
    def ramp(s, x, lo, hi, a=0., b=1.): m = s.n('MapRange'); m.interpolation_type = 'SMOOTHSTEP'; s.put(m.inputs[0], x); m.inputs[1].default_value = lo; m.inputs[2].default_value = hi; m.inputs[3].default_value = a; m.inputs[4].default_value = b; return m.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        m = s.n('Mix'); m.data_type = 'RGBA'; m.blend_type = mode; m.clamp_factor = True; s.put(m.inputs[0], f)
        for i, v in ((6, a), (7, b)): s.put(m.inputs[i], (*v, 1) if hasattr(v, '__len__') and len(v) == 3 else v)
        return m.outputs[2]
    def scale(s, v, k): m = s.n('Mapping'); m.inputs['Scale'].default_value = k if hasattr(k, '__len__') else (k,) * 3; s.put(m.inputs['Vector'], v); return m.outputs[0]
    def img(s, path, raw=False, v=None, ext='REPEAT', interp='Cubic'):
        t = s.n('TexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.extension = ext; t.interpolation = interp
        if raw: t.image.colorspace_settings.name = 'Non-Color'
        if v is None: u = s.n('UVMap'); u.uv_map = 'UVMap'; v = u.outputs[0]
        s.put(t.inputs['Vector'], v); return t.outputs[0]
    def box(s, path, scale=1., raw=False, v=None):
        t = s.n('TexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.projection = 'BOX'; t.projection_blend = .25
        if raw: t.image.colorspace_settings.name = 'Non-Color'
        s.put(t.inputs['Vector'], s.scale(v or s.coord(), scale)); return t.outputs[0]
    def bump(s, h, dist=.001, strength=1., normal=None):
        b = s.n('Bump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist; s.put(b.inputs['Height'], h)
        if normal is not None: s.t.links.new(normal, b.inputs['Normal'])
        return b.outputs[0]
    def sep(s, v, k=0): a = s.n('SeparateXYZ'); s.put(a.inputs[0], v); return a.outputs[k]
    def bw(s, c): a = s.n('RGBToBW'); s.put(a.inputs[0], c); return a.outputs[0]
# ---------------------------------------------------------------- objects
def link(o, mat=None):
    bpy.context.scene.collection.objects.link(o)
    if mat: o.data.materials.append(mat.m if isinstance(mat, M) else mat)
    return o
def mesh(name, v, f, mat=None, smooth=True, uv=None, attrs=None, subsurf=0, solid=0., off=1.):
    """v (n,3) glTF space, f (m,3|4) faces (int array or list), uv per vertex (n,2) or per corner (m,k,2), attrs {name: (n,) or (n,3)}"""
    me = bpy.data.meshes.new(name); v = B(v)
    if isinstance(f, np.ndarray):
        k = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), k, np.int32)); me.update(calc_edges=True)
    else: me.from_pydata([tuple(x) for x in v], [], [tuple(int(i) for i in q) for q in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    if uv is not None:
        uv = np.asarray(uv, np.float32)
        if uv.ndim == 2: li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uv = uv[li]
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1: me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', a)
        elif k.startswith('p_'): me.attributes.new(k, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', a.ravel())
        else: me.color_attributes.new(k, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[a, np.ones(len(a), np.float32)].astype(np.float32).ravel())
    o = link(bpy.data.objects.new(name, me), mat)
    if solid: m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = solid; m.offset = off
    if subsurf: m = o.modifiers.new('u', 'SUBSURF'); m.levels = m.render_levels = subsurf
    return o
def strands(name, P, rad, mat, tip=.35):
    """hair: P (n strands, k points, 3), rad = radius at the root (number or per strand)"""
    P = np.asarray(P, float); n, k = P.shape[:2]; c = bpy.data.hair_curves.new(name); c.add_curves([k] * n); c.attributes['position'].data.foreach_set('vector', B(P).astype(np.float32).ravel()); r = np.broadcast_to(np.asarray(rad, float).reshape(-1, 1) * np.linspace(1, tip, k), (n, k)); a = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.ascontiguousarray(r, np.float32).ravel()); return link(bpy.data.objects.new(name, c), mat)
def hair_mat(name='hair', melanin=.95, red=.25, rough=.28, radial=.35, color=None, coat=.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; [t.nodes.remove(x) for x in list(t.nodes)]; o = t.nodes.new('ShaderNodeOutputMaterial'); h = t.nodes.new('ShaderNodeBsdfHairPrincipled'); t.links.new(h.outputs[0], o.inputs[0]); i = h.inputs
    if color is None: h.parametrization = 'MELANIN'; i['Melanin'].default_value = melanin; i['Melanin Redness'].default_value = red; i['Random Color'].default_value = .25
    else: h.parametrization = 'COLOR'; i['Color'].default_value = (*color, 1)
    i['Roughness'].default_value = rough; i['Radial Roughness'].default_value = radial; i['Random Roughness'].default_value = .2; return m
def tubes(name, lines, rad, mat, res=3, cyclic=False):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = rad; c.bevel_resolution = res; c.use_fill_caps = True
    for L in lines:
        if len(L) < 2: continue
        s = c.splines.new('POLY'); s.points.add(len(L) - 1); s.points.foreach_set('co', np.c_[B(L), np.ones(len(L))].astype(np.float32).ravel()); s.use_cyclic_u = cyclic
    return link(bpy.data.objects.new(name, c), mat)
def ribbon(P, N, w, bow=.06):
    """a strap: centre line P (k,3), face normal N (k,3), width w -> v, f, uv in metres (3 vertices across)"""
    P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); N = unit(N - (N * T).sum(1, keepdims=True) * T); X = np.cross(T, N); wv = (np.full(len(P), w) if np.ndim(w) == 0 else np.asarray(w)) / 2; v = np.stack([P - X * wv[:, None], P + N * wv[:, None] * bow, P + X * wv[:, None]], 1).reshape(-1, 3); f = np.array([(3 * i + j, 3 * i + j + 1, 3 * i + 4 + j, 3 * i + 3 + j) for i in range(len(P) - 1) for j in (0, 1)]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; uv = np.stack([np.stack([-wv, l], 1), np.stack([0 * wv, l], 1), np.stack([wv, l], 1)], 1).reshape(-1, 2); return v, f, uv
def join(parts):
    v, f, o = [], [], 0
    for a, b in parts: v.append(np.asarray(a, float)); f += [tuple(i + o for i in q) for q in b]; o += len(a)
    return np.concatenate(v), f
def spline(P, n):
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-7]]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(d / d[-1], P)(np.linspace(0, 1, n))
class Tree:
    """ray casts and nearest points in glTF space on a list of (v, f)"""
    def __init__(s, *parts):
        v, f, o = [], [], 0
        for a, b in parts: v.append(np.asarray(a, float)); f += [tuple(int(i) + o for i in dict.fromkeys(np.asarray(q).tolist())) for q in b]; o += len(a)
        s.t = BVHTree.FromPolygons([tuple(x) for x in np.concatenate(v)], f)
    def ray(s, o, d, far=1e9): h = s.t.ray_cast(Vector(o), Vector(d), far); return (None, None, None) if h[0] is None else (np.array(h[0]), np.array(h[1]), h[3])
    def near(s, p): h = s.t.find_nearest(Vector(p)); return np.array(h[0]), np.array(h[1]), h[3]
# ---------------------------------------------------------------- noise at any points (numpy)
def _hash(i, seed): i = i.astype(np.int64); h = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647 + seed * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = h ^ (h >> 16); return h
def vnoise(p, scale=1., seed=0):
    """smooth value noise -1..1 at the points p (n,3), scale = cells per metre"""
    q = np.asarray(p, np.float64) * scale; i = np.floor(q); f = q - i; f = f * f * f * (f * (f * 6 - 15) + 10); o = 0.
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1): w = (f[..., 0] if x else 1 - f[..., 0]) * (f[..., 1] if y else 1 - f[..., 1]) * (f[..., 2] if z else 1 - f[..., 2]); o = o + w * (_hash(i + [x, y, z], seed) / 0xffffffff * 2 - 1)
    return o
def fbm(p, scale=1., octaves=4, seed=0, gain=.5, lac=2.03):
    o, a, k = 0., 1., 0.
    for j in range(octaves): o = o + a * vnoise(p, scale * lac ** j, seed + j * 17); k += a; a *= gain
    return np.clip(o / k * 1.6, -1, 1)
def worley(p, scale=1., seed=0):
    """distance to the nearest of random points (cells) and its random number"""
    q = np.asarray(p, np.float64) * scale; i = np.floor(q); best = np.full(q.shape[:-1], 9.); rid = np.zeros(q.shape[:-1])
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                c = i + [x, y, z]; g = np.stack([_hash(c, seed + k) / 0xffffffff for k in (0, 101, 202)], -1); d = np.linalg.norm(c + g - q, axis=-1); m = d < best; best = np.where(m, d, best); rid = np.where(m, g[..., 0], rid)
    return best, rid
