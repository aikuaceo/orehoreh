"""build.py types nk_rifle,rok_rifle ..  -> g3/assets/chars/crowd/<type>.json + <family>.webp
   build.py sheet nk_rifle,civ out.png   -> software picture without a browser
   build.py motion                       -> motion.json (all clips in one bone-matrix table)"""
import sys, os, json, base64, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fam import *
OUT = os.environ.get('CROWD_OUT') or GAMES + '/g3/assets/chars/crowd'; b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
_atl = {}
def atlas(f):
    if f not in _atl: A = Atlas(); ATL[f](A); _atl[f] = A.pack()
    return _atl[f]
def rects(pack):
    """patch places of a pack = those of its first atlas; every other atlas of the pack must agree"""
    return atlas(next(t['atlas'] for t in TYPES.values() if t['pack'] == pack))[0]
def merge(ps, R, opts):
    v, n, uv, W, tri, pk, hull = [], [], [], [], [], [], []; o = 0
    for p in ps:
        u0, v0, u1, v1, _ = R[p.patch]; v.append(p.v); n.append(p.n); uv.append(np.c_[u0 + np.clip(p.uv[:, 0], 0, 1) * (u1 - u0), v0 + np.clip(p.uv[:, 1], 0, 1) * (v1 - v0)]); W.append(p.W); tri.append(p.tri + o); pk.append(np.tile([0 if p.opt is None else opts.index(p.opt) + 1, p.region, 0], (len(p.v), 1))); hull.append(np.full(len(p.tri), p.hull)); o += len(p.v)
    return [np.concatenate(x) for x in (v, n, uv, W, tri, pk, hull)]
def dedup(v, n, uv, W, tri, pk):
    k = np.c_[np.round(v * 4e3), np.round(n * 60), np.round(uv * 2048), pk].astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); t = inv[tri]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; o = np.argsort(i); r = np.empty(len(o), int); r[o] = np.arange(len(o)); i = i[o]; return v[i], n[i], uv[i], W[i], r[t], pk[i]
def hullof(v, W, tri, pk, uv):
    """closed shell: welded vertices, smooth normals, faces turned inside out"""
    ids = weld(np.c_[v, pk[:, :1] * 1.0], 1.5e-4); u, i = np.unique(ids, return_index=True); t = ids[tri]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; V = v[i]; N = normals(V, t); return V, N, uv[i], W[i], t[:, ::-1], np.c_[pk[i][:, :2], np.ones(len(i), int)]
def quant(m, two=2):
    v, n, uv, W, tri, pk = m; W = hc.limit(W, two); o = np.argsort(-W, 1)[:, :2]; w = np.take_along_axis(W, o, 1); w0 = np.clip(np.round(w[:, 0] * 255), 0, 255).astype(np.uint8); o = np.where(w > 0, o, o[:, :1])
    return dict(nv=len(v), nt=len(tri), pos=b64(np.round(v * 8000).astype(np.int16)), nrm=b64(np.clip(np.round(n * 127), -127, 127).astype(np.int8)), uv=b64(np.clip(np.round(uv * 65535), 0, 65535).astype(np.uint16)), bone=b64(o.astype(np.uint8)), w0=b64(w0), pk=b64(pk.astype(np.uint8)), idx=b64(tri.astype(np.uint16)))
def make(name):
    T_ = TYPES[name]; R, im, k = atlas(T_['atlas']); D.far = 0; near = T_['build'](); D.far = 1; far = T_['build'](); D.far = 0; opts = [x for x in dict.fromkeys(p.opt for p in near + far) if x]; M = []
    for ps, h in ((near, True), (far, True)):
        v, n, uv, W, tri, pk, hu = merge(ps, R, opts); a = dedup(v, n, uv, W, tri, pk)
        if h: H = hullof(v, W, tri[hu], pk, uv); a = [np.concatenate([x, y + (len(a[0]) if i == 4 else 0)]) for i, (x, y) in enumerate(zip(a, H))]
        M.append(a)
    return M, opts, T_, near, far
FLAT = {'belt', 'pouch', 'bag', 'canteen', 'cap_visor', 'gun_steel', 'leaf', 'bandolier', 'strap', 'scarf', 'white', 'badge', 'board', 'armband', 'sticks'}      # small flat things: no outline of their own from afar
GEO = bool(os.environ.get('CROWD_GEO'))      # 1 = shapes only: the painted atlases stay as they are
def write_pack(pack):
    """all pieces of a family once; the types only list them"""
    R = rects(pack); pool, V, N, U, BO, W0, RG, IX, PC = {}, [], [], [], [], [], [], [], []; nv = nt = 0; out = {}
    def put(p, hull):
        nonlocal nv, nt
        key = (p.patch, p.region, bool(p.hull), hull, np.round(p.v, 5).tobytes(), p.tri.tobytes(), np.round(p.uv, 4).tobytes())
        if key in pool: return pool[key]
        u0, v0, u1, v1, _ = R[p.patch]; uv = np.c_[u0 + np.clip(p.uv[:, 0], 0, 1) * (u1 - u0), v0 + np.clip(p.uv[:, 1], 0, 1) * (v1 - v0)]; pk = np.tile([0, p.region, 0], (len(p.v), 1)); a = dedup(p.v, p.n, uv, p.W, p.tri, pk)
        if hull and p.hull: H = hullof(p.v, p.W, p.tri, pk, uv); a = [np.concatenate([x, y + (len(a[0]) if i == 4 else 0)]) for i, (x, y) in enumerate(zip(a, H))]
        v, n, uv, W, t, pk = a; W = hc.limit(W, 2); o = np.argsort(-W, 1)[:, :2]; w = np.take_along_axis(W, o, 1); o = np.where(w > 0, o, o[:, :1]); V.append(v); N.append(n); U.append(uv); BO.append(o); W0.append(w[:, 0]); RG.append(pk[:, 1] + 8 * pk[:, 2]); IX.append(t); PC.append([nv, len(v), nt, len(t)]); nv += len(v); nt += len(t); pool[key] = len(PC) - 1; return pool[key]
    for name, T_ in TYPES.items():
        if T_['pack'] != pack or T_['build'] in [TYPES[n]['build'] for n in out]: continue
        D.far = 0; near = T_['build'](); D.far = 1; far = T_['build'](); D.far = 0; opts = [x for x in dict.fromkeys(p.opt for p in near + far) if x]; assert len(opts) < 24; q = lambda ps, h, few=(): [[put(p, h and p.patch not in few), 0 if p.opt is None else opts.index(p.opt) + 1] for p in ps]; out[name] = dict(opts=opts, near=q(near, True), far=q(far, True, FLAT), tn=[sum(len(p.tri) for p in near if p.opt is None or p.opt in v) for v in T_['variants']], tf=[sum(len(p.tri) for p in far if p.opt is None or p.opt in v) for v in T_['variants']])
    c = np.concatenate; q = dict(nv=nv, nt=nt, pieces=PC, pos=b64(np.round(c(V) * 8000).astype(np.int16)), nrm=b64(np.clip(np.round(c(N) * 127), -127, 127).astype(np.int8)), uv=b64(np.clip(np.round(c(U) * 65535), 0, 65535).astype(np.uint16)), bone=b64(c(BO).astype(np.uint8)), w0=b64(np.clip(np.round(c(W0) * 255), 0, 255).astype(np.uint8)), rg=b64(c(RG).astype(np.uint8)), idx=b64(c(IX).astype(np.uint16)), types={n: dict(opts=o['opts'], near=o['near'], far=o['far']) for n, o in out.items()}); assert max(p[1] for p in PC) < 65536
    save('p_' + pack + '.json', json.dumps(q, separators=(',', ':')).encode()); print('pack', pack, 'pieces', len(PC), 'verts', nv, 'tris', nt, 'KB', os.path.getsize(f'{OUT}/p_{pack}.json') // 1024); [print('   ', n, 'near', o['tn'], 'far', o['tf']) for n, o in out.items()]
    p = OUT + '/crowd.json'; j = json.load(open(p)) if os.path.exists(p) else dict(fmt=2, types={}); j['v'] = int(time.time())
    for n, T_ in TYPES.items():
        if T_['pack'] != pack: continue
        g = next(m for m in out if TYPES[m]['build'] is T_['build']); assert GEO or all(np.allclose(atlas(T_['atlas'])[0][k], R[k]) for k in R), n; j['types'][n] = {k: v for k, v in dict(pack=pack, geo=g, atlas='a_' + T_['atlas'] + '.webp', opts=out[g]['opts'], variants=T_['variants'], fw=R['head'][4], faces=T_.get('faces'), size=T_.get('size'), set=T_.get('set', 'foe'), h=T_.get('h', 1.7)).items() if v is not None}
    for f in dict.fromkeys(t['atlas'] for t in TYPES.values() if t['pack'] == pack and not GEO): im = atlas(f)[1]; tmp = f'{OUT}/a_{f}.webp.new'; im.save(tmp, 'WEBP', quality=90, method=6); os.replace(tmp, f'{OUT}/a_{f}.webp'); print('    atlas', f, 'scale', round(atlas(f)[2], 2), os.path.getsize(f'{OUT}/a_{f}.webp') // 1024, 'KB')
    save('crowd.json', json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode())
def save(n, b): p = f'{OUT}/{n}'; open(p + '.new', 'wb').write(b); os.replace(p + '.new', p)
def shade():
    """one very light man for the shadows of everybody"""
    D.far = 1; w = {'weapon_r': 1}; q = [loft([Ring((0, Y(y), .012), rx, rz, rz, w=tw(y) if y > .9 else {P: 1}) for y, rx, rz in ((.80, .20, .16), (1.0, .175, .14), (1.36, .205, .14), (1.45, .07, .07))], 5, 'x', (1, 1)), loft([hring(y, a, b, b) for y, a, b in ((-.07, .05, .06), (.05, .115, .125), (.12, .10, .105), (.18, .03, .03))], 6, 'x', (1, 1))] + far_sleeve('x', REG, 1.2, 1) + legs('x', STRAIGHT, low=.12)
    for s in (1, -1): q.append(box((s * AN[0] - .05, 0, AN[2] - .07), (s * AN[0] + .05, .09, AN[2] + .20), 'x', {'foot_l' if s > 0 else 'foot_r': 1}))
    q += on_weapon([zloft([(-.30, .0, .022, .05, 0), (1.1, .05, .012, .014, 1)], 4, 'x', p=8)]); D.far = 0; v, n, uv, W, tri, pk, hu = merge(q, {'x': (0, 0, 1, 1, 0)}, []); a = dedup(v, n * 0, uv * 0, W, tri, pk); m = quant(a, 1); m['grip'] = [round(float(c), 3) for c in WT]; p = OUT + '/shade.json'; save('shade.json', json.dumps(m, separators=(',', ':')).encode()); print('shade', m['nt'], 'tris', os.path.getsize(p) // 1024, 'KB')
def pose(ps, clip, t):
    a = clips.build(clip, S if 0 else R0); return a
_pc = {}
def posed(clip, t):
    """skin matrices (24,3,4) of our short-legged rig for a clip"""
    if clip is None: return None
    a = _pc.setdefault(clip, clips.build(clip, R0)); return mats(a, [min(1, t / a.dur) * (len(a.lq) - 1)])[0]
def mats(a, u):
    """matrices at the frames u, which may lie between two frames of the clip: the poses are blended. Taking the nearest frame instead makes every motion stutter (steps of 2, 3, 2, 3 frames)"""
    u = np.clip(np.asarray(u, float), 0, len(a.lq) - 1); i = np.minimum(u.astype(int), max(0, len(a.lq) - 2)); j = np.minimum(i + 1, len(a.lq) - 1); w = (u - i)[:, None]; mix = lambda x: np.array(x, float)[i] * (1 - w) + np.array(x, float)[j] * w
    q0, q1 = np.array(a.lq, float)[i], np.array(a.lq, float)[j]; q1 = np.where((q0 * q1).sum(-1, keepdims=True) < 0, -q1, q1); lq = q0 * (1 - w[..., None]) + q1 * w[..., None]; lq /= np.linalg.norm(lq, axis=-1, keepdims=True)
    pel = mix(a.pel); pel[:, 1] = ANK + (pel[:, 1] - ANK) * LEG; pel[:, [0, 2]] *= LEG; P, Q = S.fk(lq, pel, None, None if a.wpn is None else mix(a.wpn)); return S.skin_mats(P, Q)[:, [IDX[b] for b in BONES]]
RATE = dict(idle=8, aim=5, lie=4, crouch=5, cower=6, sit=5, talk=8, blow=10, wave=12, cheer=16)      # frames a second; everything else 24
VARY = {'foe': dict(idle=['k_ready', 'k_ready2'], charge=['c_charge', 'c_charge', 'k_charge2'], hit=['c_hit', 'k_hit2'], air=['c_air', 'k_air2', 'k_air3'], lie=['c_lie', 'k_lie2', 'k_lie3'], getup=['c_getup', 'c_getup', 'k_getup3'])}      # poses a man chooses by his number
def motion():
    """all clips of all sets in one table: float rows (3 x 4 per bone), rotation int16 / 32767, place int16 / 8000 m"""
    import sets, clips_crowd
    foe = dict(sets.G3_CROWD, idle='k_ready', crouch='crouch_idle', cower='duck'); V = VARY['foe']
    solo = dict(foe, idle='k_lead', charge='k_charge2', run='k_charge2', aim='k_lead', shoot='k_lead')      # weapon in one hand: officers, buglers, grenade throwers
    medic = dict(foe, idle='idle_civ', walk='walk_civ', run='run_civ', charge='run_civ', aim='idle_civ', shoot='idle_civ', stab='run_civ', swing='run_civ', crouch='crouch_idle')
    ST_ = {'foe': foe, 'gun': foe, 'solo': solo, 'medic': medic, 'civ': dict(sets.G3_CROWD_CIV, run='k_hurry', cower='cower', hit='c_hit', air='c_air', lie='c_lie', getup='c_getup'), 'porter': dict(sets.G3_CROWD_PORTER)}
    VA = {'foe': V, 'gun': {k: v for k, v in V.items() if k != 'charge'}, 'solo': {k: V[k] for k in ('hit', 'air', 'lie', 'getup')}, 'medic': {k: V[k] for k in ('hit', 'air', 'lie', 'getup')}, 'civ': dict(air=['c_air', 'k_air3'], lie=['c_lie', 'k_lie2'], getup=['c_getup', 'c_getup'])}
    ONCE = {'hit', 'throw', 'stab', 'swing', 'shoot', 'getup', 'cower'}; rows, out, seen, n0 = [], {}, {}, 0
    def put(g, c):
        nonlocal n0
        if c not in seen:
            a = clips.build(c, R0); fps = RATE.get(g, 24); loop = bool(a.loop) and g not in ONCE; n = max(2, int(round(a.dur * fps))); cnt = n if loop else n + 1; M = mats(a, np.arange(cnt) / n * (len(a.lq) - 1)); rows.append(M); seen[c] = dict(start=n0, count=cnt, fps=round(n / a.dur, 4), dur=round(float(a.dur), 4), loop=loop, speed=round(a.meta.get('speed', 0) * LEG, 3)); n0 += cnt      # speed: metres a second with these short legs
        return seen[c]
    vary = {}
    for s, d in ST_.items():
        out[s] = {g: put(g, c) for g, c in d.items()}
        for g, L in VA.get(s, {}).items():
            q = [g]
            for i, c in enumerate(L[1:]):
                nm = f'{g}{i + 2}'; out[s][nm] = put(g, c); q.append(nm)
            vary.setdefault(s, {})[g] = q
    M = np.concatenate(rows); q = np.empty((len(M), 24, 12), np.int16); q[..., [0, 1, 2, 4, 5, 6, 8, 9, 10]] = np.round(np.clip(M[..., :3].reshape(len(M), 24, 9), -1, 1) * 32767); q[..., [3, 7, 11]] = np.round(np.clip(M[..., 3], -4, 4) * 8000)
    # stored: two rotation rows and the place (the third row is the cross product), as differences from frame to frame, low bytes first and then high bytes: gzip likes that
    r = q[..., [0, 1, 2, 3, 4, 5, 6, 7, 11]].reshape(len(M), -1); d = r.copy(); d[1:] = r[1:] - r[:-1]; y = np.frombuffer(d.T.copy().tobytes(), np.uint8).reshape(-1, 2); z = y[:, 0].tobytes() + y[:, 1].tobytes()
    w = q.reshape(-1, 12) / 32767.; print('  third row off by at most %.5f' % np.abs(np.cross(w[:, 0:3], w[:, 4:7]) - w[:, 8:11]).max())
    import base64
    p = OUT + '/motion.json'; open(p + '.new', 'w').write(json.dumps(dict(fmt=2, bones=24, frames=len(M), rot=1 / 32767, pos=1 / 8000, names=BONES, sets=out, vary=vary, b64=base64.b64encode(z).decode()), separators=(',', ':'))); os.replace(p + '.new', p); print('motion', len(M), 'frames', os.path.getsize(p) // 1024, 'KB')
def draw(im, name, var=0, face=0, clip=None, t=0., x=0., z=0., yaw=0., far=False, line=True):
    M, opts, T_, _, _ = _mk(name); R, tex, k = atlas(T_['atlas']); v, n, uv, W, tri, pk = M[1 if far else 0]; tx = np.asarray(tex, float) / 255; tx = tx ** 2.2; on = T_['variants'][var % len(T_['variants'])]; bits = np.array([True] + [o in on for o in opts]); keep = bits[pk[tri[:, 0], 0]]; tri = tri[keep]; hullt = pk[tri[:, 0], 2] == 1; W = hc.limit(W, 2)
    F = posed(clip, t)
    if F is not None: A = np.einsum('nb,bij->nij', W, F); v = np.einsum('nij,nj->ni', A[..., :3], v) + A[..., 3]; n = np.einsum('nij,nj->ni', A[..., :3], n)
    r = rot(y=yaw); v = v @ r.T + (x, 0, z); n = n @ r.T; f = T_.get('faces'); face = (lambda l: l[(var // 3) % len(l)])(f[[o for o in f if o in on][0]]) + face // 6 * 6 if f else face; u = uv + np.c_[np.where(pk[:, 1] >= 3, face * R['head'][4], 0), 0 * uv[:, 0]]; uu = u; body = tri[~hullt]
    im.mesh(v, body, (1, 1, 1), n, uv=uu, tex=tx, cull=1)
    if line and hullt.any(): im._tris((v + n * .0065).astype(np.float32), tri[hullt].astype(np.int32), n, (.02, .015, .02), 2 if 0 else 0, 1)
_m = {}
def _mk(n):
    if n not in _m: _m[n] = make(n)
    return _m[n]
def sheet(names, out, clip='stand_guard', cols=None):
    from raster import View; from PIL import Image as I; far_ = 0
    rows = []
    for nm in names:
        nv = len(TYPES[nm]['variants']); im = View(1500, 460, eye=(0, 1.15, 9), at=(0, .84, 0), ortho=.98, ss=2, bg=(.62, .58, .52), key=(-.5, .8, .6)); im.ground(0, (.50, .45, .36), 6, grid=False); x = -2.85
        for i, (yaw, c, t, fc, far) in enumerate(((0, 'ready', 0, 0, 0), (0, 'ready', 0, 1, 0), (40, 'ready', 0, 2, 0), (90, 'ready', 0, 3, 0), (180, 'ready', 0, 4, 0), (25, 'c_charge', .15, 6, 0), (-35, 'c_run', .1, 11, 0), (20, 'ready', 0, 0, 1))): cc = c if TYPES[nm].get('set') != 'civ' else {None: None, 'ready': 'idle_civ', 'c_charge': 'run_civ', 'c_run': 'walk_civ'}[c]; draw(im, nm, i, fc, cc, t, x, 0, yaw, far); x += .82
        rows.append(np.asarray(im.image()))
    I.fromarray(np.concatenate(rows)).save(out)
if __name__ == '__main__':
    t0 = time.time(); c = sys.argv[1]
    if c == 'pack': [write_pack(n) for n in (sys.argv[2].split(',') if sys.argv[2] != 'all' else dict.fromkeys(t['pack'] for t in TYPES.values()))]
    if c == 'sheet': sheet(sys.argv[2].split(','), sys.argv[3])
    if c == 'motion': motion(); shade()
    if c == 'shade': shade()
    if c == 'atlas': atlas(sys.argv[2])[1].save(sys.argv[3])
    print('%.1f s' % (time.time() - t0))
