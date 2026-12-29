"""Small GLB writer/reader (numpy, no Blender): characters, clip library, packing to .json for the host that refuses .glb"""
import json, struct, base64, os, numpy as np
from rig import *
CT = {np.dtype('int8'): 5120, np.dtype('uint8'): 5121, np.dtype('int16'): 5122, np.dtype('uint16'): 5123, np.dtype('uint32'): 5125, np.dtype('float32'): 5126}; TY = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4', 16: 'MAT4'}
class GLB:
    def __init__(s): s.j = {'asset': {'version': '2.0', 'generator': 'games/tools/human'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'accessors': [], 'bufferViews': [], 'buffers': [{}]}; s.b = bytearray(); s._c = {}
    def view(s, raw, target=None):
        while len(s.b) % 4: s.b.append(0)
        v = {'buffer': 0, 'byteOffset': len(s.b), 'byteLength': len(raw)}
        if target: v['target'] = target
        s.b += raw; s.j['bufferViews'].append(v); return len(s.j['bufferViews']) - 1
    def acc(s, a, norm=False, target=None, minmax=False, dedupe=False):
        a = np.ascontiguousarray(a); a = a.reshape(len(a), -1) if a.ndim > 1 else a; k = None
        if dedupe:
            k = (a.tobytes(), a.dtype.str, a.shape, norm)
            if k in s._c: return s._c[k]
        w = 1 if a.ndim == 1 else a.shape[1]; raw = a.tobytes()
        if target == 34962 and (a.itemsize * w) % 4:      # vertex attributes must be 4-byte aligned per element
            st = (a.itemsize * w + 3) // 4 * 4; o = np.zeros((len(a), st), np.uint8); o[:, :a.itemsize * w] = np.frombuffer(raw, np.uint8).reshape(len(a), -1); raw = o.tobytes()
        else: st = None
        v = s.view(raw, target)
        if st: s.j['bufferViews'][v]['byteStride'] = st
        d = {'bufferView': v, 'componentType': CT[a.dtype], 'count': len(a), 'type': TY[w]}
        if norm: d['normalized'] = True
        if minmax: d['min'] = np.atleast_1d(a.min(0)).astype(float).tolist(); d['max'] = np.atleast_1d(a.max(0)).astype(float).tolist()
        s.j['accessors'].append(d); i = len(s.j['accessors']) - 1
        if k: s._c[k] = i
        return i
    def pool(s, kind, a, norm=False, minmax=False):
        """accessor in a shared buffer view (keeps the JSON of clip libraries small); equal arrays are stored once"""
        a = np.ascontiguousarray(a); k = (kind, a.tobytes(), a.shape)
        if k in s._c: return s._c[k]
        P = s.__dict__.setdefault('_pools', {})
        if kind not in P: s.j['bufferViews'].append({'buffer': 0}); P[kind] = (len(s.j['bufferViews']) - 1, bytearray())
        v, b = P[kind]; d = {'bufferView': v, 'byteOffset': len(b), 'componentType': CT[a.dtype], 'count': len(a), 'type': TY[1 if a.ndim == 1 else a.shape[1]]}; b += a.tobytes()
        if norm: d['normalized'] = True
        if minmax: d['min'] = [float(a.min())]; d['max'] = [float(a.max())]
        s.j['accessors'].append(d); s._c[k] = len(s.j['accessors']) - 1; return s._c[k]
    def node(s, name, parent=None, **k): s.j['nodes'].append({'name': name, **k}); i = len(s.j['nodes']) - 1; (s.j['scenes'][0]['nodes'] if parent is None else s.j['nodes'][parent].setdefault('children', [])).append(i); return i
    def skeleton(s, R, parent=None):
        ids = []
        for i, n in enumerate(R.names): ids.append(s.node(n, parent if R.parent[i] < 0 else ids[R.parent[i]], translation=np.round(R.lp[i], 6).tolist(), rotation=np.round(R.lq[i], 7).tolist()))
        s.bones = ids; return ids
    def skin(s, R):
        M = np.zeros((NB, 4, 4)); M[:, 3, 3] = 1; r = np.swapaxes(q2m(R.Q), 1, 2); M[:, :3, :3] = r; M[:, :3, 3] = -np.einsum('bij,bj->bi', r, R.P)
        s.j.setdefault('skins', []).append({'joints': s.bones, 'skeleton': s.bones[0], 'inverseBindMatrices': s.acc(np.swapaxes(M, 1, 2).reshape(-1, 16).astype(np.float32))}); return len(s.j['skins']) - 1
    def image(s, path): raw = open(path, 'rb').read(); s.j.setdefault('images', []).append({'bufferView': s.view(raw), 'mimeType': 'image/png' if path.endswith('.png') else 'image/jpeg'}); s.j.setdefault('textures', []).append({'source': len(s.j['images']) - 1, 'sampler': 0}); s.j.setdefault('samplers', [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]); return len(s.j['textures']) - 1
    def material(s, name='mat', color=(.8, .8, .8, 1), rough=.85, metal=0., tex=None, normal=None, two=False, **k):
        p = {'baseColorFactor': list(color) + [1] * (4 - len(color)), 'roughnessFactor': rough, 'metallicFactor': metal}
        if tex: p['baseColorTexture'] = {'index': s.image(tex)}
        m = {'name': name, 'pbrMetallicRoughness': p, **k}
        if normal: m['normalTexture'] = {'index': s.image(normal)}
        if two: m['doubleSided'] = True
        s.j.setdefault('materials', []).append(m); return len(s.j['materials']) - 1
    def prim(s, v, tri, n=None, uv=None, W=None, col=None, mat=None, quant=False):
        a = {'POSITION': s.acc(v.astype(np.float32), target=34962, minmax=True)}
        if n is not None: a['NORMAL'] = s.acc(np.round(n * 127).astype(np.int8), True, 34962) if quant else s.acc(n.astype(np.float32), target=34962)
        if uv is not None: u = np.asarray(uv, float).copy(); u[:, 1] = 1 - u[:, 1]; a['TEXCOORD_0'] = s.acc(u.astype(np.float32), target=34962)
        if col is not None: c = np.clip(np.asarray(col, float), 0, 1); c = c if c.shape[1] == 4 else np.c_[c, np.ones(len(c))]; a['COLOR_0'] = s.acc(np.round(c * 255).astype(np.uint8), True, 34962)
        if W is not None:
            o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w = w / w.sum(1, keepdims=True); q = np.floor(w * 255 + .5).astype(int); q[:, 0] += 255 - q.sum(1); o = np.where(q > 0, o, 0); a['JOINTS_0'] = s.acc(o.astype(np.uint8), target=34962); a['WEIGHTS_0'] = s.acc(q.astype(np.uint8), True, 34962)
        t = np.asarray(tri).reshape(-1); p = {'attributes': a, 'indices': s.acc(t.astype(np.uint16 if len(v) < 65535 else np.uint32), target=34963)}
        if mat is not None: p['material'] = mat
        if quant: s.ext('KHR_mesh_quantization')
        return p
    def ext(s, n):
        for k in ('extensionsUsed', 'extensionsRequired'):
            if n not in s.j.setdefault(k, []): s.j[k].append(n)
    def mesh(s, prims, name, skin=None, parent=None, **k): s.j.setdefault('meshes', []).append({'name': name, 'primitives': prims}); d = {'mesh': len(s.j['meshes']) - 1, **k}; d.update({'skin': skin} if skin is not None else {}); return s.node(name, parent, **d)
    def anim(s, name, tracks, extras=None):
        """tracks: list of (bone index, 'rotation'|'translation', times, values)"""
        A = {'name': name, 'channels': [], 'samplers': []}
        for b, path, t, v in tracks:
            o = s.pool('q', np.round(np.clip(v, -1, 1) * 32767).astype(np.int16), True) if path == 'rotation' else s.pool('p', np.asarray(v, np.float32))
            A['samplers'].append({'input': s.pool('t', np.asarray(t, np.float32), minmax=True), 'output': o}); A['channels'].append({'sampler': len(A['samplers']) - 1, 'target': {'node': s.bones[b], 'path': path}})
        if extras: A['extras'] = extras
        s.j.setdefault('animations', []).append(A)
    def bytes(s):
        for v, b in s.__dict__.pop('_pools', {}).values():
            while len(s.b) % 4: s.b.append(0)
            s.j['bufferViews'][v].update(byteOffset=len(s.b), byteLength=len(b)); s.b += b
        while len(s.b) % 4: s.b.append(0)
        s.j['buffers'][0]['byteLength'] = len(s.b); j = json.dumps(s.j, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); return struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.b), 0x4E4942) + bytes(s.b)
    def save(s, path):
        """.glb = binary, .json = packed for shared/bin.js loadGLB()"""
        b = s.bytes(); open(path, 'wb').write(b if path.endswith('.glb') else json.dumps({'b64': base64.b64encode(b).decode()}).encode()); return os.path.getsize(path)

class Read:
    """tiny reader: .j json, .acc(i) numpy array, .local(node)"""
    def __init__(s, path):
        b = open(path, 'rb').read(); b = base64.b64decode(json.loads(b)['b64']) if path.endswith('.json') else b; n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]
    def acc(s, i):
        a = s.j['accessors'][i]; bv = s.j['bufferViews'][a['bufferView']]; dt = {v: k for k, v in CT.items()}[a['componentType']]; w = {v: k for k, v in TY.items()}[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride', dt.itemsize * w); n = a['count']
        r = np.frombuffer(s.b, np.uint8, count=st * (n - 1) + dt.itemsize * w, offset=o); r = np.lib.stride_tricks.as_strided(r, (n, dt.itemsize * w), (st, 1)).copy().view(dt).reshape(n, w).astype(np.float64)
        if a.get('normalized'): r = np.maximum(r / np.iinfo(dt).max, -1)
        return r[:, 0] if w == 1 else r
