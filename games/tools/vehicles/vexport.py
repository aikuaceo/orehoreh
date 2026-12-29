# vexport.py — Vehicle → GLB. 마스터(art/vehicles/<id>.glb)는 부품 노드와 재질 이름(paint metal rubber canvas glass …)을 그대로 살린다
import numpy as np, os, io, json
from vkit import *
CLAY = dict(paint=(.30, .33, .20), cast=(.28, .31, .19), wheel=(.27, .30, .18), metal=(.32, .31, .30), gunmetal=(.24, .26, .17), rubber=(.055, .053, .05), track=(.17, .145, .12), wood=(.42, .30, .17), canvas=(.36, .32, .20), glass=(.03, .04, .05), dark=(.02, .02, .02), grille=(.12, .13, .09), exhaust=(.22, .12, .07), lamp=(.7, .7, .66), cable=(.2, .19, .17), leather=(.2, .12, .07), rope=(.45, .37, .25), drum=(.33, .12, .08), jerry=(.25, .27, .16), burlap=(.42, .36, .25))
def _emit(v, path, mats, prims_of):
    g = GLB(); mi = {k: g.material(**m) for k, m in mats.items()}; idx = {}
    order = list(v.nodes); used = {p.node for p in v.pieces if p.mat is not None}
    keep = set()
    for n in used:
        while n: keep.add(n); n = v.nodes[n]['parent']
    for n in order:
        if n not in keep and n != 'root': continue
        nd = v.nodes[n]; pv = np.array(nd['pivot']); pp = np.array(v.nodes[nd['parent']]['pivot']) if nd['parent'] else np.zeros(3); k = dict(name=v.id if n == 'root' else n)
        if np.any(np.abs(pv - pp) > 1e-9): k['translation'] = [float(x) for x in (pv - pp)]
        ex = {a: b for a, b in nd.items() if a not in ('name', 'pivot', 'parent')}
        if ex: k['extras'] = ex
        pr = prims_of(g, n, mi)
        if pr: k['mesh'] = g.mesh(n, pr)
        idx[n] = g.node(**k)
    for n in idx:
        p = v.nodes[n]['parent']
        if p: g.j['nodes'][idx[p]].setdefault('children', []).append(idx[n])
    g.j['scenes'][0]['nodes'] = [idx['root']]; root = g.j['nodes'][idx['root']]
    ex = dict(id=v.id, **v.info, **{k: v.extras[k] for k in ('zones', 'seats', 'sockets')}); ex['tracks'] = v.extras.get('tracks'); root['extras'] = {k: x for k, x in ex.items() if x}
    return g
def clay(v, path):
    names = sorted({p.mat for p in v.pieces}); mats = {n: dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[*CLAY.get(n, (.4, .4, .4)), 1], roughnessFactor=.62 if n != 'glass' else .1, metallicFactor=0)) for n in names}
    def prims(g, n, mi):
        o = []
        for m in names:
            b = v.buffers([n], [m])
            if b is not None: o.append(g.prim(b, mi[m]))
        return o
    _emit(v, path, mats, prims).save(path); print(path, os.path.getsize(path) // 1024, 'KB')
CLS = dict(paint='paint', cast='paint', wheel='paint', gunmetal='paint', grille='paint', jerry='paint', drum='paint', woodp='paint', white='paint', hullred='paint', hullgrey='paint', deck='paint', blue='paint', black='paint', yellow='paint', red='paint', alu='metal', metal='metal', track='metal', cable='metal', exhaust='metal', brass='metal', dark='dark', dial='dark', rubber='rubber', canvas='canvas', burlap='canvas', seat='canvas', leather='canvas', rope='canvas', skin='canvas', wood='wood', coal='dark', sand='canvas', glass='glass', clear='glass', lamp='lamp', lampred='lamp', rod='metal', spring='metal', eng='metal', chrome='metal', aluw='metal', aluf='metal', flag='canvas')
cls_of = lambda m: CLS.get(m, 'paint')          # 모르는 이름은 칠한 면으로 본다
def jpg(a, q=88, size=None, sub=0):
    from PIL import Image
    im = Image.fromarray(a)
    if size and size != im.size[0]: im = im.resize((size, size), Image.LANCZOS)
    f = io.BytesIO(); im.save(f, 'JPEG', quality=q, subsampling=sub, optimize=True); return f.getvalue()
def master(v, CA, path, size=2048):
    """부품 노드 + 재질별(paint metal rubber canvas wood glass lamp dark) 프리미티브. 텍스처 한 벌을 모두가 함께 쓴다"""
    z = np.load(f'{CA}/{v.id}_tex.npz'); size = min(size, z['c'].shape[0]); T = {}; allm = sorted({p.mat for p in v.pieces})
    def prims(g, n, mi):
        o = []
        for cl in sorted(set(CLS.values())):
            b = v.buffers([n], [k for k in allm if cls_of(k) == cl])
            if b is not None:
                r = np.argsort(b['detail'], kind='stable'); b['tri'] = b['tri'][r]; d = b['detail'][r]; o.append(g.prim(b, mi[cl], extras=dict(core=int((d < 2).sum()) * 3) if (d >= 2).any() else None))
        return o
    names = sorted(set(CLS.values())); tex = dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1), metallicFactor=1, roughnessFactor=1)
    mats = {n: dict(name=n, pbrMetallicRoughness=dict(tex), normalTexture=dict(index=2), occlusionTexture=dict(index=1), **({'doubleSided': True} if n == 'canvas' else {})) for n in names}
    g = _emit(v, path, mats, prims); g.image(jpg(z['c'], 90, size), name=v.id + '_color'); g.image(jpg(z['orm'], 88, min(size, 1024)), name=v.id + '_orm'); g.image(jpg(z['n'], 90, min(size, 1024)), name=v.id + '_normal')
    g.save(path); print(path, os.path.getsize(path) // 1024, 'KB')

def runtime(v, CA, res=2048):
    """게임용 원자료: 모든 부품을 한 덩어리로 합치고 꼭짓점마다 부품 번호를 단다. 앞이 -Z 가 되도록 반 바퀴 돌린다.
    cache/<id>_rt.json + _rt.bin (float32/uint32 날것) 과 무손실 텍스처. 다음은 optimize.mjs 가 줄이고 싼다"""
    from vkit import _corner
    flip = np.array([-1., 1, -1]); loose = [n for n, d in v.nodes.items() if d.get('kind') != 'track']; bones = [n for n in loose]; B = bytearray(); H = dict(id=v.id, info=v.info, meshes={}, bones=[], tex={})
    def put(a): o = len(B); B.extend(a.tobytes()); return [o, len(a), 1 if a.ndim == 1 else a.shape[1]]
    def store(name, acc):
        pos, nrm, uv, part, tri, det = (np.concatenate([a[i] for a in acc]) for i in range(6)); r = np.argsort(det, kind='stable')
        H['meshes'][name] = dict(pos=put(pos.astype('float32')), nrm=put(nrm.astype('float32')), uv=put(uv.astype('float32')), part=put(part.astype('uint32')), idx=put(tri[r].astype('uint32').reshape(-1)), det=put(det[r].astype('uint32')))
    allm = sorted({p.mat for p in v.pieces})
    for name, mats in (('body', [m for m in allm if m != 'clear']), ('clear', ['clear'])):
        acc, n = [], 0
        for bi, b in enumerate(bones):
            q = v.buffers([b], mats)
            if q is None: continue
            k = len(q['pos']); acc.append(((q['pos'] + np.array(v.nodes[b]['pivot'])) * flip, q['nrm'] * flip, q['uv'], np.full(k, bi), q['tri'] + n, q['detail'])); n += k
        if acc: store(name, acc)
    for b in bones:
        d = v.nodes[b]; p = np.array(d['pivot']); par = d['parent']; pp = np.array(v.nodes[par]['pivot']) if par else np.zeros(3)
        H['bones'].append(dict(name=b, parent=bones.index(par) if par else -1, pos=[round(float(x), 5) for x in (p - pp) * flip], **{k: x for k, x in d.items() if k not in ('name', 'pivot', 'parent')}))
    for key, kinds in getattr(v, 'links', {}).items():
        for i, parts in enumerate(kinds):
            acc, n = [], 0
            for ref, share, det in parts:
                o = v.keys[share]; a = _corner(M(ref.v, o.m.f, o.m.uv, o.m.tag, o.m.grp), o.smooth); k = len(a['pos']); acc.append((a['pos'] * flip, a['nrm'] * flip, a['uv'], np.zeros(k, int), a['tri'] + n, np.full(len(a['tri']), det))); n += k
            store(f'link_{key}_{i}', acc)
    f3 = lambda p: [round(-p[0], 4), round(p[1], 4), round(-p[2], 4)]
    H['zones'] = [dict(z, min=[round(-z['max'][0], 3), round(z['min'][1], 3), round(-z['max'][2], 3)], max=[round(-z['min'][0], 3), round(z['max'][1], 3), round(-z['min'][2], 3)]) for z in v.extras['zones']]
    H['seats'] = [dict(s, pos=f3(s['pos'])) for s in v.extras['seats']]; H['sockets'] = {k: dict(node=s['node'], pos=f3(np.array(s['pos']) - np.array(v.nodes[s['node']]['pivot'])), dir=f3(s['dir'])) for k, s in v.extras['sockets'].items()}
    H['tracks'] = {k: dict(x=-t['x'], length=round(t['length'], 4), count=t['count'], kinds=t['kinds'], key=t['key'], path=[[round(-z, 4), y, a] for z, y, a in t['path']]) for k, t in (v.extras.get('tracks') or {}).items()}
    P = np.concatenate([p.m.v for p in v.pieces if not p.opt.get('nobox')]); lo, hi = P.min(0), P.max(0); H['box'] = [[round(-hi[0], 3), round(lo[1], 3), round(-hi[2], 3)], [round(-lo[0], 3), round(hi[1], 3), round(-lo[2], 3)]]
    z = np.load(f'{CA}/{v.id}_tex.npz'); T = dict(color=z['c'], orm=z['orm'], normal=z['n'])
    if v.info.get('burnt') and os.path.exists(f'{CA}/{v.id}_burnt.npz'): b = np.load(f'{CA}/{v.id}_burnt.npz'); T['burnt'] = b['c']
    for k, a in T.items(): open(f'{CA}/{v.id}_rt_{k}.raw', 'wb').write(a.astype('uint8').tobytes()); H['tex'][k] = [a.shape[1], a.shape[0], a.shape[2]]
    open(f'{CA}/{v.id}_rt.bin', 'wb').write(bytes(B)); json.dump(H, open(f'{CA}/{v.id}_rt.json', 'w'), ensure_ascii=False)
