"""Bodies, armature and clothes as Blender objects (bpy). Run with:  test/heavy /opt/art/bin/python -I your_script.py
    import sys; sys.path.insert(0, '<games>/tools/human'); import body
    body.reset()                                      # empty scene
    arm = body.armature('man')                        # 58-bone skeleton (skels: man woman elder_man elder_woman child)
    head = body.skin_object('man_kr', 'near', ('head','hands'), arm)      # a skinned mesh object, UV map 'UVMap' = MakeHuman layout
    ...
Blender space: Z up, the person faces -Y (so the exported GLB faces +Z).
"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, mathutils
import mh, rig, skin, people
from rig import *
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)      # glTF space -> Blender space
def B(v): return np.asarray(v, float) @ C.T
def G(v): return np.asarray(v, float) @ C                    # Blender -> glTF space

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

BLEN = {'Root': .15, 'pelvis': .1, 'spine_01': .06, 'spine_02': .06, 'spine_03': .2, 'neck_01': .08, 'head': .18}
def armature(skel='man', name=None):
    R = people.get_rig(skel) if isinstance(skel, str) else skel; n = name or 'rig'; a = bpy.data.armatures.new(n); o = bpy.data.objects.new(n, a); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); M = q2m(R.Q)
    kids = {i: [j for j in range(NB) if R.parent[j] == i] for i in range(NB)}
    for i, nm in enumerate(R.names):
        e = a.edit_bones.new(nm); y = B(M[i][:, 1]); z = B(M[i][:, 2]); base = nm[:-2] if nm[-2] == '_' else nm; L = BLEN.get(nm)
        if L is None:
            nx = people.CHILDLEN.get(base) or (f'{base[:-1]}{int(base[-1])+1}' if base[:-3] in FING and base[-1] in '12' else 'middle_01' if base == 'hand' else None)
            L = R.len(nm, f'{nx}_{nm[-1]}') * (.5 if 'twist' in nm else 1) if nx else .06 if base == 'ball' else .08 if base == 'weapon' else .022
        h = B(R.P[i]); e.head = h; e.tail = h + y * L; e.align_roll(mathutils.Vector(z)); e.use_connect = False; e.use_deform = nm not in ('Root', 'weapon_r')
        if R.parent[i] >= 0: e.parent = a.edit_bones[R.names[R.parent[i]]]
    bpy.ops.object.mode_set(mode='OBJECT'); o['skel'] = R.name; return o

def mesh_object(name, d, arm=None, mat=None, uvname='UVMap'):
    """d: dict(v, tri [or quads], n, uv, W[, col]) in glTF space -> Blender object with vertex groups and an Armature modifier"""
    f = d['tri'] if 'tri' in d else d['quads']; me = bpy.data.meshes.new(name); fl = [tuple(int(i) for i in dict.fromkeys(q)) for q in f]; me.from_pydata([tuple(x) for x in B(d['v'])], [], fl); me.update()
    li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
    if d.get('uv') is not None: me.uv_layers.new(name=uvname).data.foreach_set('uv', np.asarray(d['uv'], np.float32)[li].ravel())
    if d.get('col') is not None: c = np.asarray(d['col'], float); c = c if c.shape[1] == 4 else np.c_[c, np.ones(len(c))]; me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', c.astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    if d.get('n') is not None: me.normals_split_custom_set_from_vertices([tuple(x) for x in B(d['n'])])
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if d.get('W') is not None: set_weights(o, d['W'])
    if arm: bind(o, arm)
    return o
def set_weights(o, W):
    for b in range(W.shape[1]):
        i = np.where(W[:, b] > .003)[0]
        if len(i):
            g = o.vertex_groups.get(NAMES[b]) or o.vertex_groups.new(name=NAMES[b])
            for k in i: g.add([int(k)], float(W[k, b]), 'REPLACE')
def get_weights(o):
    W = np.zeros((len(o.data.vertices), NB)); m = {g.index: IDX.get(g.name) for g in o.vertex_groups}
    for v in o.data.vertices:
        for g in v.groups:
            if m.get(g.group) is not None: W[v.index, m[g.group]] = g.weight
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
def bind(o, arm):
    o.parent = arm; m = o.modifiers.get('Armature') or o.modifiers.new('Armature', 'ARMATURE'); m.object = arm; return o
def material(name, color=(.6, .45, .35), rough=.8, metal=0., tex=None, normal=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if tex: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex); m.node_tree.links.new(t.outputs['Color'], p.inputs['Base Color'])
    if normal: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(normal); t.image.colorspace_settings.name = 'Non-Color'; k = m.node_tree.nodes.new('ShaderNodeNormalMap'); m.node_tree.links.new(t.outputs['Color'], k.inputs['Color']); m.node_tree.links.new(k.outputs['Normal'], p.inputs['Normal'])
    return m
def skin_object(who, level='near', parts=('head', 'hands', 'body', 'feet'), arm=None, mat=None, name=None):
    return mesh_object(name or f'{who}_{"_".join(parts)}', people.mesh(who, level, parts), arm, mat)
def outfit_objects(name, who=None, level='near', arm=None, skin=None, parts=('head', 'hands', 'body', 'feet')):
    """a finished uniform of dress.py as Blender objects with its textures -> {'jacket': object, 'trousers': ..., 'boots': ..., 'skin': what is still visible of the body}"""
    import dress
    o = dress.load(name, who); r = {p: mesh_object(f'{name}_{p}', o.mesh(level, p), arm, material(f'{name}_{p}', (1, 1, 1), o.info['rough'][p], tex=o.tex[p]['c'], normal=o.tex[p]['n'])) for p in o.parts}
    r['skin'] = mesh_object(f'{o.who}_skin', o.skin(level, parts), arm, skin or material('skin', (.45, .33, .25), .7)); return r
def eye_object(who, arm=None, mat=None): return mesh_object(f'{who}_eyes', people.eyes(who), arm, mat)

def pose(arm, lq, pelvis=None, wpn=None):
    """set the armature to one frame: lq (58,4) local quaternions (xyzw), pelvis local position, wpn local position of the weapon socket"""
    R = people.get_rig(arm['skel'])
    for i, n in enumerate(NAMES):
        pb = arm.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; q = qmul(qinv(R.lq[i]), lq[i]); pb.rotation_quaternion = (q[3], q[0], q[1], q[2])
        for idx, val in ((1, pelvis), (IDX['weapon_r'], wpn)):
            if i == idx and val is not None: pb.location = qrot(qinv(R.lq[i]), np.asarray(val) - R.lp[i])
    bpy.context.view_layer.update()
def export_glb(path, objs, arm, **k):
    """Blender's own glTF exporter with the settings that keep our bone frames; path .glb, or .json = packed for shared/bin.js"""
    import base64, json
    for o in bpy.context.scene.objects: o.select_set(o == arm or o in objs)
    tmp = path if path.endswith('.glb') else path + '.tmp.glb'
    kw = dict(filepath=tmp, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_skins=True, export_all_influences=False, export_def_bones=False, export_rest_position_armature=True, export_animations=False, export_morph=False, export_tangents=False, export_image_format='AUTO', export_jpeg_quality=88); kw.update(k); bpy.ops.export_scene.gltf(**kw)
    if tmp != path: b = open(tmp, 'rb').read(); json.dump({'b64': base64.b64encode(b).decode()}, open(path, 'w')); os.remove(tmp)
    return os.path.getsize(path)
