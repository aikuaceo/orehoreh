"""Light versions for crowds (no Blender).
    crowd.reduce('soldier.json', 'soldier_crowd.json')     one skinned GLB -> 24 bones, 2 weights per vertex, hands closed round the weapon (fits g3/js/core/vat.js: bakeVat needs <= 25 bones)
    crowd.vat('soldier_crowd.json', 'man', {'run':'c_run'}, 'crowd.vat.json', fps=15)      vertex-animation texture: position + normal of every vertex per frame
    crowd.bones('man', {...}, 'crowd.bones.json', fps=20)  bone-matrix texture (3 x 4 per bone), the light alternative: vatFrom() of g3/js/core/vat.js reads it
All three read and write .glb or the packed .json (loadGLB of shared/bin.js)."""
import sys, os, json, base64, struct
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import people, rig, skin, grips, clips, lib
SG = {'l': 1, 'r': -1}
from rig import *
from glb import GLB, Read, CT, TY
KEEP = ['pelvis', 'spine_02', 'spine_03', 'neck_01', 'head'] + [f'{b}_{s}' for b in ('clavicle', 'upperarm', 'lowerarm', 'lowerarm_twist_01', 'hand', 'thigh', 'calf', 'foot', 'ball') for s in S2] + ['weapon_r']      # 24
def merge_map(keep=KEEP):
    """(58, len(keep)) matrix: where the weight of every full bone goes"""
    M = np.zeros((NB, len(keep)))
    for i, n in enumerate(NAMES):
        if n == 'spine_01' and n not in keep: M[i, keep.index('pelvis')] = M[i, keep.index('spine_02')] = .5; continue
        j = i
        while j >= 0 and NAMES[j] not in keep: j = PARENT[j]
        M[i, keep.index(NAMES[j]) if j >= 0 else 0] = 1
    return M
def limit(W, n=2):
    W = W.copy(); o = np.argsort(-W, 1)[:, n:]; np.put_along_axis(W, o, 0, 1); return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
def close_hands(R, fingers=('support', 'grip')):
    """skin matrices that only bend the fingers (left, right pose names of grips.FP)"""
    lq = R.lq.copy()[None]
    for k, n in zip(S2, fingers):
        a = grips.fingers(n, 1)[0]
        for i, f in enumerate(FING):
            for j in range(3): b = IDX[f'{f}_0{j+1}_{k}']; lq[:, b] = qmul(R.lq[b], qmul(qz(SG[k] * a[i, j, 2:3]), qmul(qy(SG[k] * a[i, j, 1:2]), qx(a[i, j, :1]))))
    P, Q = R.fk(lq); return R.skin_mats(P, Q)[0]
def _prims(g):
    """every skinned primitive -> (node, mesh, prim, W (n,58) by our bone order)"""
    j = g.j
    for ni, nd in enumerate(j['nodes']):
        if 'skin' not in nd or 'mesh' not in nd: continue
        jn = [j['nodes'][k]['name'] for k in j['skins'][nd['skin']]['joints']]
        for p in j['meshes'][nd['mesh']]['primitives']:
            a = p['attributes']; J, w = g.acc(a['JOINTS_0']).astype(int), g.acc(a['WEIGHTS_0']); W = np.zeros((len(J), NB))
            for c in range(J.shape[1]): np.add.at(W, (np.arange(len(J)), [IDX.get(jn[x], 0) for x in J[:, c]]), w[:, c])
            yield ni, nd, p, W / np.maximum(W.sum(1, keepdims=True), 1e-9)
def _save(j, b, path):
    j['buffers'][0]['byteLength'] = len(b); s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); raw = struct.pack('<III', 0x46546C67, 2, 28 + len(s) + len(b)) + struct.pack('<II', len(s), 0x4E4F534A) + s + struct.pack('<II', len(b), 0x4E4942) + bytes(b)
    open(path, 'wb').write(raw if path.endswith('.glb') else json.dumps({'b64': base64.b64encode(raw).decode()}).encode()); return os.path.getsize(path)
def reduce(src, dst, keep=KEEP, maxw=2, fingers=('support', 'grip'), skel='man'):
    """rewrites joints, weights and inverse bind matrices of a character GLB made with our skeleton. The full bone tree stays in the file (all clips keep working), only the skin gets smaller"""
    g = Read(src); j = g.j; b = bytearray(g.b); R = people.get_rig(skel); M = merge_map(keep); F = close_hands(R, fingers) if fingers else None; nm = {n['name']: i for i, n in enumerate(j['nodes']) if 'name' in n}; done = {}
    def put(a, norm=False, minmax=False):
        while len(b) % 4: b.append(0)
        a = np.ascontiguousarray(a); j['bufferViews'].append({'buffer': 0, 'byteOffset': len(b), 'byteLength': a.nbytes}); b.extend(a.tobytes()); d = {'bufferView': len(j['bufferViews']) - 1, 'componentType': CT[a.dtype], 'count': len(a), 'type': TY[a.shape[1]]}
        if norm: d['normalized'] = True
        if minmax: d['min'], d['max'] = a.min(0).astype(float).tolist(), a.max(0).astype(float).tolist()
        j['accessors'].append(d); return len(j['accessors']) - 1
    for ni, nd, p, W in list(_prims(g)):
        a = p['attributes']; key = (a['POSITION'], a['JOINTS_0'])
        if key not in done:
            v = g.acc(a['POSITION']); n = g.acc(a['NORMAL']) if 'NORMAL' in a else None
            if F is not None: r = skin.lbs(v, W, F, n); v, n = r if n is not None else (r, None)
            w = limit(W @ M, maxw); o = np.argsort(-w, 1)[:, :4]; q = np.take_along_axis(w, o, 1); q = np.floor(q * 255 + .5).astype(int); q[:, 0] += 255 - q.sum(1); o = np.where(q > 0, o, 0)
            done[key] = dict(POSITION=put(v.astype(np.float32), minmax=True), JOINTS_0=put(o.astype(np.uint8)), WEIGHTS_0=put(q.astype(np.uint8), True), **({'NORMAL': put(n.astype(np.float32))} if n is not None else {}))
        a.update(done[key])
    MI = np.zeros((NB, 4, 4)); MI[:, 3, 3] = 1; r = np.swapaxes(q2m(R.Q), 1, 2); MI[:, :3, :3] = r; MI[:, :3, 3] = -np.einsum('bij,bj->bi', r, R.P); ib = put(np.swapaxes(MI[[IDX[n] for n in keep]], 1, 2).reshape(-1, 16).astype(np.float32))
    for s in j['skins']: s['joints'] = [nm[n] for n in keep]; s['inverseBindMatrices'] = ib; s.pop('skeleton', None)
    # drop the arrays nobody uses any more
    used = set()
    for m in j.get('meshes', []):
        for p in m['primitives']: used.update(p['attributes'].values()); used.add(p['indices'])
    used.add(ib)
    for an in j.get('animations', []):
        for s in an['samplers']: used.update((s['input'], s['output']))
    am = {}; acc = []; views = {}; nb = bytearray(); nv = []
    for i in sorted(used): am[i] = len(acc); acc.append(j['accessors'][i])
    vs = [a['bufferView'] for a in acc] + [x['bufferView'] for x in j.get('images', []) if 'bufferView' in x]
    for v in dict.fromkeys(vs):
        while len(nb) % 4: nb.append(0)
        o = j['bufferViews'][v]; views[v] = len(nv); nv.append(dict(o, byteOffset=len(nb))); nb += b[o.get('byteOffset', 0):o.get('byteOffset', 0) + o['byteLength']]
    for a in acc: a['bufferView'] = views[a['bufferView']]
    for x in j.get('images', []):
        if 'bufferView' in x: x['bufferView'] = views[x['bufferView']]
    for m in j.get('meshes', []):
        for p in m['primitives']: p['attributes'] = {k: am[v] for k, v in p['attributes'].items()}; p['indices'] = am[p['indices']]
    for s in j['skins']: s['inverseBindMatrices'] = am[ib]
    for an in j.get('animations', []):
        for s in an['samplers']: s['input'], s['output'] = am[s['input']], am[s['output']]
    j['accessors'], j['bufferViews'] = acc, nv; return _save(j, nb, dst)

def _sample(R, names, fps, once=()):
    """frames of several clips one after the other -> list of (name, Anim, frame indices), info"""
    o, info, n0 = [], {}, 0
    for g, n in lib.names_of(names):
        a = clips.build(n, R); loop = a.loop and g not in once; n = max(1, int(round(a.dur * fps))); k = np.round(np.arange(n if loop else n + 1) / fps * a.fps).astype(int).clip(0, len(a.t) - 1); o.append((g, a, k)); info[g] = dict(start=n0, count=len(k), dur=round(a.dur, 4), loop=bool(loop), **({'speed': a.meta['speed']} if a.meta.get('speed') else {})); n0 += len(k)
    return o, info, n0
def bones(skel, names, dst, fps=20, once=(), keep=KEEP):
    """bone matrices per frame, rows of a float texture: data[frame][bone][12] (3 rows x 4) = what vatFrom({data,bones,frames,fps,clips}) expects. Stored as int16 (rotation) + int16 (translation in 1/8 mm)"""
    R = people.get_rig(skel); s, info, n = _sample(R, names, fps, once); ix = [IDX[b] for b in keep]; D = np.concatenate([R.skin_mats(a.P[k], a.Q[k])[:, ix] for _, a, k in s]); rot = np.round(D[..., :3].clip(-1, 1) * 32767).astype(np.int16); tr = np.round(D[..., 3] * 8000).clip(-32767, 32767).astype(np.int16)
    raw = np.concatenate([rot.reshape(n, len(ix), 9), tr], 2).astype(np.int16).tobytes(); json.dump(dict(kind='bones', bones=len(ix), names=keep, frames=n, fps=fps, clips=info, rot=1 / 32767, pos=1 / 8000, b64=base64.b64encode(raw).decode()), open(dst, 'w')); return dict(frames=n, kb=os.path.getsize(dst) // 1024, gpu_kb=n * len(ix) * 48 // 1024)
def vat(src, skel, names, dst, fps=15, once=()):
    """vertex-animation texture of the first skinned primitive (vertex order of the GLB = gl_VertexID): position uint16 x3 inside a box + normal int8 x3 -> 9 bytes per vertex and frame"""
    g = Read(src); ni, nd, p, W = next(_prims(g)); v, nn = g.acc(p['attributes']['POSITION']), g.acc(p['attributes']['NORMAL']); R = people.get_rig(skel); s, info, n = _sample(R, names, fps, once); V, N = [], []
    for _, a, k in s: x, y = skin.lbs(v, W, R.skin_mats(a.P[k], a.Q[k]), nn); V.append(x); N.append(y)
    V, N = np.concatenate(V), np.concatenate(N); lo, hi = V.min((0, 1)), V.max((0, 1)); q = np.round((V - lo) / (hi - lo) * 65535).astype(np.uint16); m = np.round(N * 127).astype(np.int8)
    json.dump(dict(kind='verts', verts=len(v), frames=n, fps=fps, clips=info, min=lo.round(5).tolist(), max=hi.round(5).tolist(), b64=base64.b64encode(q.tobytes()).decode(), n64=base64.b64encode(m.tobytes()).decode()), open(dst, 'w')); return dict(verts=len(v), frames=n, kb=os.path.getsize(dst) // 1024, gpu_kb=len(v) * n * 12 // 1024, err_mm=round(float((hi - lo).max()) / 65535 * 500, 3))
