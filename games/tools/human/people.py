"""The base bodies as numpy arrays (no Blender needed).
    p = people.get('man_kr')        -> Person: .v (19158,3) rest vertices, .rig, .W (19158,58) weights, .scale (game scale for the real height)
    m = people.mesh('man_kr', 'near', parts=('head','hands'))  -> dict(v,n,uv,tri,W,joints,weights,part ...)
All men share ONE skeleton (the 1.68 m one): taller men are the same skeleton with .scale = height/1.68, so every clip fits every man exactly.
Every body has the same topology: a mask, a UV map, a garment or a LOD made for one body works on all.
"""
import os, ctypes, subprocess, hashlib, numpy as np
import mh, rig, skin
from rig import IDX, NB, NAMES, S2, FING, qmul, qinv, qrot, q2m, qx, qy, qz, twist_y, unit
HERE = os.path.dirname(os.path.abspath(__file__))
SOLE = .024      # shoe sole under the bare foot (the rest pose stands on it, so boots have room above y=0)
def _m(**k): d = dict(gender=1., age=.5, race=(1, 0, 0), muscle=.66, weight=.40, proportions=.85, height=.55); d.update(k); return d
ARM = {'arms/measure-upperarm-length-incr': .55}
PEOPLE = {
 'man_kr':  dict(h=1.68, skel='man', macro=_m(age=.48), detail={**ARM}),
 'man_eu':  dict(h=1.76, skel='man', macro=_m(race=(0, 1, 0), weight=.45), detail={**ARM}),
 'man_af':  dict(h=1.76, skel='man', macro=_m(race=(0, 0, 1), weight=.40), detail={**ARM}),
 'man_tr':  dict(h=1.72, skel='man', macro=_m(race=(.12, .88, 0), age=.56, weight=.48, muscle=.7), detail={**ARM}),
 'man_sea': dict(h=1.64, skel='man', macro=_m(race=(.72, 0, .28), weight=.38), detail={**ARM}),
 'woman_kr': dict(h=1.57, skel='woman', macro=_m(gender=0., age=.5, muscle=.5, weight=.42, height=.55, proportions=.8, cup=.42), detail={'arms/measure-upperarm-length-incr': .45}),
 'elder_man_kr': dict(h=1.62, skel='elder_man', macro=_m(age=.9, muscle=.42, weight=.38, proportions=.6), detail={'arms/measure-upperarm-length-incr': .5}),
 'elder_woman_kr': dict(h=1.48, skel='elder_woman', macro=_m(gender=0., age=.92, muscle=.42, weight=.45, proportions=.6, cup=.4), detail={'arms/measure-upperarm-length-incr': .45}),
 'child_kr': dict(h=1.24, skel='child', macro=_m(age=.172, muscle=.5, weight=.42, proportions=.6), detail={}),
}
SKEL_H = {'man': 1.68}
BODY = None
def _raw(name):
    s = PEOPLE[name]; v = mh.shape(detail=s['detail'], **s['macro']); b = mh.rng('body'); v[:, 1] -= v[b][:, 1].min(); v[:, 0] -= 0
    H = SKEL_H.get(s['skel'], s['h']); v *= H / v[b][:, 1].max(); v[:, 1] += SOLE * (H / 1.68); return v
_rigs = {}
def get_rig(skel):
    if skel not in _rigs:
        n = next(k for k, s in PEOPLE.items() if s['skel'] == skel); H = SKEL_H.get(skel, PEOPLE[n]['h'])
        _rigs[skel] = rig.rig_from_shape(_raw(n), sole=SOLE * H / 1.68, name=skel, height=H); _socket(_rigs[skel])
    return _rigs[skel]
def _socket(R):
    """rest transform of the weapon socket = the grip (see grips.py)"""
    import grips; p, q = grips.weapon_in_hand(R); i, h = IDX['weapon_r'], IDX['hand_r']; R.lp[i], R.lq[i] = p, q; R.P[i] = R.P[h] + qrot(R.Q[h], p); R.Q[i] = qmul(R.Q[h], q)

CHILDLEN = {'clavicle': 'upperarm', 'upperarm': 'lowerarm', 'upperarm_twist_01': 'lowerarm', 'lowerarm': 'hand', 'lowerarm_twist_01': 'hand', 'thigh': 'calf', 'calf': 'foot', 'foot': 'ball'}
def warp(v, A, B, W):
    """move a shape from rig A to rig B (same topology), stretching along the limbs"""
    M = np.zeros((NB, 3, 4))
    for i, n in enumerate(NAMES):
        st = 1.; base, _, s = n.rpartition('_')
        if base in CHILDLEN: a, b = (f'{base.replace("_twist_01", "")}_{s}', f'{CHILDLEN[base]}_{s}'); st = B.len(a, b) / A.len(a, b)
        elif base[:-3] in FING and not n.endswith(('03_l', '03_r')): b = f'{base[:-1]}{int(base[-1])+1}_{s}'; st = B.len(n, b) / A.len(n, b)
        R = q2m(B.Q[i]) @ np.diag([1, st, 1]) @ q2m(A.Q[i]).T; M[i, :, :3] = R; M[i, :, 3] = B.P[i] - R @ A.P[i]
    return skin.lbs(v, W, M)

class Person: pass
_ppl = {}
def get(name):
    if name in _ppl: return _ppl[name]
    s = PEOPLE[name]; p = Person(); p.name = name; p.W = skin.full_weights().astype(float); p.rig = get_rig(s['skel']); v = _raw(name)
    own = rig.rig_from_shape(v, sym=True)
    p.v = v if name == next(k for k, q in PEOPLE.items() if q['skel'] == s['skel']) else warp(v, own, p.rig, p.W)
    p.height = s['h']; p.scale = s['h'] / p.rig.height; p.skel = s['skel']; _ppl[name] = p; return p

def head_scale(name):
    """head size against the young man (1 = 1.68 m man)"""
    v = lambda n: (lambda q: q[skin.full_weights()[:, IDX['head']] > .9][:13380])(get(n).v)
    a, b = v(name), v('man_kr'); return float(np.ptp(a[:, 1]) / np.ptp(b[:, 1]))

# ------------------------------------------------------------------ mirror map, wedges, regions
_mir = None
def mirror():
    global _mir
    if _mir is None:
        m = np.arange(19158); side = np.zeros(19158, int)
        for l in open(mh.SRC + '/mesh_metadata/hm08.mirror'):
            a = l.split(); m[int(a[0])] = int(a[1]); side[int(a[0])] = {'l': 1, 'r': -1, 'm': 0}[a[2]]
        _mir = (m, side)
    return _mir
def region(v=None):
    """per vertex: 0 torso/limbs, 1 head+neck, 2 hands, 3 feet"""
    W = skin.full_weights(); r = np.zeros(len(W), int); h = [IDX[x] for x in ('head', 'neck_01')]; f = [i for i, n in enumerate(NAMES) if any(n.startswith(x) for x in ('foot', 'ball'))]; ha = [i for i, n in enumerate(NAMES) if any(n.startswith(x) for x in ('hand',) + FING)]
    r[W[:, h].sum(1) > .5] = 1; r[W[:, ha].sum(1) > .5] = 2; r[W[:, f].sum(1) > .5] = 3
    m, side = mirror(); L = np.where(side == 1)[0]; r[m[L]] = r[L]; return r

# ------------------------------------------------------------------ test poses used while simplifying (joints keep their loops)
def pose_mats(R, d):
    lq = R.lq.copy()
    for k, (x, y, z) in d.items():
        for s in (S2 if k.endswith('*') else ('',)):
            n = k[:-1] + s if s else k; sg = -1 if n.endswith('_r') else 1; lq[IDX[n]] = qmul(lq[IDX[n]], qmul(qmul(qy(sg * y), qz(sg * z)), qx(x)))
    fix_twist(R, lq[None]); P, Q = R.fk(lq[None]); return R.skin_mats(P, Q)[0]
KT_LO, KT_UP = .70, -.72
def fix_twist(R, lq):
    """lq (T,NB,4): set the four twist bones from the hand and upper-arm turns (in place)"""
    for s in S2:
        a = twist_y(qmul(qinv(R.lq[IDX[f'hand_{s}']]), lq[:, IDX[f'hand_{s}']])); i = IDX[f'lowerarm_twist_01_{s}']; lq[:, i] = qmul(R.lq[i], qy(KT_LO * a))
        u = IDX[f'upperarm_{s}']; a = twist_y(qmul(lq[:, u], qinv(R.lq[u])) if 0 else qmul(qinv(R.lq[u]), lq[:, u])); i = IDX[f'upperarm_twist_01_{s}']; lq[:, i] = qmul(R.lq[i], qy(KT_UP * a))
    return lq
FIST = {**{f'{f}_0{k}_*': ((55, 80, 55)[k-1], 0, 0) for f in FING[1:] for k in (1, 2, 3)}, **{f'thumb_0{k}_*': ((10, 30, 35)[k-1], 0, 0) for k in (1, 2, 3)}}
POSES = [{'lowerarm_*': (75, 0, 0), 'calf_*': (100, 0, 0), 'thigh_*': (-85, 0, 0), 'spine_02': (20, 0, 0), 'head': (-20, 0, 0), **FIST},
         {'upperarm_*': (0, 40, -55), 'thigh_*': (25, 0, 0), 'spine_02': (-15, 20, 0), 'neck_01': (10, 25, 0), 'head': (0, 25, 0), 'foot_*': (-30, 0, 0)}]

# ------------------------------------------------------------------ LODs
_dl = None
def _simplify(tri, pg, npos, shapes, rw, lock, target, wb=8., ws=3., shape=6., maxerr=1e9):
    global _dl
    if _dl is None:
        so = HERE + '/libdecimate.so'
        if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(HERE + '/decimate.cpp'): subprocess.check_call(['g++', '-O3', '-march=native', '-shared', '-fPIC', '-o', so, HERE + '/decimate.cpp'])
        _dl = ctypes.CDLL(so)
    P = np.ascontiguousarray(np.stack(shapes), np.float64); t = np.ascontiguousarray(tri, np.int32).copy(); pg = np.ascontiguousarray(pg, np.int32); rw = np.ascontiguousarray(rw, np.float64); lock = np.ascontiguousarray(lock, np.uint8); e = ctypes.c_double()
    p = lambda a, c: a.ctypes.data_as(ctypes.POINTER(c)); D = ctypes.c_double
    n = _dl.simplify(len(pg), p(pg, ctypes.c_int), npos, len(shapes), p(P, D), len(t), p(t, ctypes.c_int), p(rw, D), p(lock, ctypes.c_ubyte), D(wb), D(ws), int(target), D(maxerr), D(shape), ctypes.byref(e)); return t[:n], e.value
def quads_to_wedge_tris(q, tq):
    """quads (vertex idx) + uv idx -> tris of wedge ids, wedge->(vertex, uv)"""
    k = q.astype(np.int64) * 100000 + tq; u, inv = np.unique(k, return_inverse=True); w = inv.reshape(q.shape); a = w[:, [0, 1, 2]]; b = w[:, [0, 2, 3]]; keep = q[:, 3] != q[:, 2]
    return np.concatenate([a, b[keep]]), (u // 100000).astype(np.int32), (u % 100000).astype(np.int32)
def simplify_sym(q, tq, target, rw, shapes, lock=None, **kw):
    """symmetric simplification of a quad patch of the base mesh. returns tri (n,3) of (vertex, uv) index pairs -> (tv, tt)"""
    m, side = mirror(); left = (side[q] >= 0).all(1) & (side[q] > 0).any(1); ql, tl = q[left], tq[left]
    # wedge mirror from matching faces
    key = {tuple(sorted(x)): i for i, x in enumerate(q.tolist())}; wm = {}
    for x, t in zip(ql.tolist(), tl.tolist()):
        j = key[tuple(sorted(int(m[c]) for c in x))]; Q, T = q[j].tolist(), tq[j].tolist()
        for c, u in zip(x, t): wm[(c, u)] = (int(m[c]), T[Q.index(int(m[c]))])
    tri, wv, wt = quads_to_wedge_tris(ql, tl); used = np.unique(wv); idx = -np.ones(19158, int); idx[used] = np.arange(len(used))
    lk = np.zeros(len(used)) if lock is None else lock[used]
    t, err = _simplify(tri, idx[wv], len(used), [s[used] for s in shapes], rw[used], lk, target // 2, **kw)
    tv, tt = wv[t], wt[t]; mv = np.array([[wm[(int(a), int(b))] for a, b in zip(r, s)] for r, s in zip(tv, tt)]); rv, rt = mv[:, ::-1, 0], mv[:, ::-1, 1]
    return np.concatenate([tv, rv]).astype(np.int32), np.concatenate([tt, rt]).astype(np.int32), err

def _face_weight():
    """vertex importance: 1 = body, more = keep more triangles"""
    v = get('man_kr').v; r = region(); w = np.ones(len(v)); J = lambda c: mh.cube(v, c)
    w[r == 1] = 5.; w[r == 2] = 7.; w[r == 3] = 1.6
    face = (r == 1) & (v[:, 2] > J('joint-head')[2] + .02) & (v[:, 1] > J('joint-jaw')[1] - .02) & (v[:, 1] < J('joint-l-eye')[1] + .045); w[face] = 22.
    for c, rad, k in (('joint-l-eye', .028, 60), ('joint-r-eye', .028, 60), ('joint-mouth', .045, 34)):
        d = np.linalg.norm(v - (J(c) + (0, 0, .03 if 'mouth' in c else 0)), axis=1); w[(d < rad) & (r == 1)] = k
    ear = (r == 1) & (np.abs(v[:, 0]) > .068) & (v[:, 1] > J('joint-mouth')[1]); w[ear] = np.maximum(w[ear], 9)
    m, side = mirror(); L = np.where(side == 1)[0]; w[m[L]] = w[L]; return w
LODV = 6      # raise when anything below or in decimate.cpp changes: the finished levels are kept in the cache
LODS = {'near': dict(head=1900, hands=880, body=2100, feet=300), 'mid': dict(head=720, hands=420, body=1200, feet=160), 'far': dict(head=300, hands=130, body=620, feet=70)}
_lod = {}
_isl = None
def islands():
    """uv islands of the skin per face: 0 head, 1 inside of the mouth, 2 torso with limbs, 3 6 eye sockets, 4 7 hands (right, left), 5 8 feet (right, left)"""
    global _isl
    if _isl is None:
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
        t = mh.face_uv('body'); m = len(t); A = sp.coo_matrix((np.ones(m * 4), (np.repeat(np.arange(m), 4), t.ravel())), (m, len(mh.base()['uv']))).tocsr(); _isl = connected_components(A @ A.T, False)[1]
    return _isl
def _cap(q, t, faces_out):
    """closes the hole(s) that were left by removing faces (mouth line, eye openings) with a strip of quads between the upper and the lower edge -> (Q, T)"""
    e = {}
    for f, g in zip(q.tolist(), t.tolist()):
        for j in range(4):
            a, b = f[j], f[(j + 1) % 4]
            if a != b: e.setdefault((min(a, b), max(a, b)), []).append((a, b, g[j], g[(j + 1) % 4]))
    v = mh.base()['v']; nx = {x[0][1]: x[0][0] for x in e.values() if len(x) == 1}; tu = {}; m, side = mirror()
    for x in e.values():
        if len(x) == 1: tu[x[0][0]] = x[0][2]; tu[x[0][1]] = x[0][3]
    Q = []
    while nx:
        s = next(iter(nx)); l = [s]; y = nx.pop(s)
        while y in nx: l.append(y); y = nx.pop(y)
        if len(l) > 80 or len(l) < 6: continue
        if v[l][:, 0].mean() < -.005: continue      # the right eye is the mirror image of the left one
        x = v[l][:, 0]; n = len(l); a = int(np.argmin(np.abs(x) if min(x) < 0 else x)); b = int(np.argmax(x)); up = [l[(a + k) % n] for k in range((b - a) % n + 1)]; lo = [l[(a - k) % n] for k in range((a - b) % n + 1)]      # two rows from corner to corner
        if min(x) < 0:      # mouth: the left half only, both rows start on the middle line
            z = [c for c in l if side[c] == 0]; z = sorted(z, key=lambda c: v[c, 1]); lo_, up_ = z[0], z[-1]; ii = {c: k for k, c in enumerate(l)}; row = lambda c: [l[(ii[c] + d * k) % n] for d in ((1, -1) if side[l[(ii[c] + 1) % n]] > 0 else (-1, 1))[:1] for k in range((d * (b - ii[c])) % n + 1)]; up, lo = row(up_), row(lo_)
        i, k = 0, 0; f = []
        while i < len(up) - 1 or k < len(lo) - 1:      # zip the rows: quads where both advance, triangles for the rest
            xu = v[up[min(i + 1, len(up) - 1)], 0]; xl = v[lo[min(k + 1, len(lo) - 1)], 0]; w = (v[l][:, 0].max() - v[l][:, 0].min()) / n
            if i < len(up) - 1 and k < len(lo) - 1 and abs(xu - xl) < 1.4 * w: f.append([up[i], up[i + 1], lo[k + 1], lo[k]]); i += 1; k += 1
            elif i < len(up) - 1 and (k == len(lo) - 1 or xu < xl): f.append([up[i], up[i + 1], lo[k], lo[k]]); i += 1
            else: f.append([up[i], lo[k + 1], lo[k], lo[k]]); k += 1
        for g in f:
            g = [c for z, c in enumerate(g) if c not in g[:z]]
            if len(g) < 3: continue
            nr = np.cross(v[g[1]] - v[g[0]], v[g[2]] - v[g[0]]); g = g if nr[2] > 0 else g[::-1]; Q += [g + g[-1:], [int(m[c]) for c in (g[1], g[0], g[2], g[2])]] if len(g) == 3 else [g, [int(m[c]) for c in g[::-1]]]
    return np.array(Q, q.dtype).reshape(-1, 4), np.array([[tu[c] for c in g] for g in Q], t.dtype).reshape(-1, 4)
def outer_body(cap=True, eyes='open'):
    """quads of the visible skin without the inside of the mouth and the eye sockets -> (q, tq). cap = close the mouth line, eyes 'open' (for eyeballs) or 'shut' (openings closed: the eye is painted on the skin)"""
    q, t = mh.faces('body'), mh.face_uv('body'); l = islands(); k = ~np.isin(l, (1, 3, 6)); q, t = q[k], t[k]
    if not cap: return q, t
    Q, T = _cap(q, t, None); e = np.abs(mh.base()['v'][Q].mean(1)[:, 0]) > .012 if len(Q) else np.zeros(0, bool)      # the eyes are at x = +-0.03, the mouth in the middle
    if len(Q): e = np.repeat(np.array([e[max(0, i - 3):i + 4].mean() > .5 for i in range(len(e))]), 1) if 0 else np.abs(mh.base()['v'][Q].mean(1)[:, 1] - mh.cube(mh.base()['v'], 'joint-l-eye')[1]) < .02
    if eyes == 'open': Q, T = Q[~e], T[~e]
    return np.concatenate([q, Q]), np.concatenate([t, T])
def rims():
    """vertex loops that carry the face: ([mouth line], [left and right eyelid edge])"""
    import cloth; L = [l for l in cloth.border(outer_body(False)[0]) if len(l) < 80]; v = mh.base()['v']; m = [l for l in L if abs(v[l].mean(0)[0]) < .05]; return m, [l for l in L if l not in m]
def lod(level):
    """-> dict part -> (tv, tt) for the whole skin; parts head, hands, body, feet join without gaps (cut from one mesh)"""
    if level in _lod: return _lod[level]
    f = mh.CACHE + f'/lod{LODV}_{level}.npz'
    if not os.path.exists(f):
        q, t = outer_body(eyes='open' if level == 'near' else 'shut'); w = _face_weight(); k = get('man_kr'); mo, ey = rims(); hold = np.zeros(19158)
        if level == 'near': hold[[x for l in mo + ey for x in l]] = 1
        if level == 'mid': mr, sd_ = mirror(); keep_ = [x for l in mo + ey for x in l if sd_[x] >= 0]; o_ = sorted(keep_, key=lambda x: (round(k.v[x, 0], 3), k.v[x, 1])); a_ = np.array(o_)[::2]; hold[a_] = 1; hold[mr[a_]] = 1; w[[x for l in ey for x in l]] = 40
        if level == 'far': w[:] = np.where(w > 9, 9, w); c_ = mh.cube(k.v, 'joint-mouth') + (0, 0, .03); w[(np.linalg.norm(k.v - c_, axis=1) < .050) & (k.v[:, 1] < c_[1] + .016) & (region() == 1)] = 2.2      # small heads: calm mouth and eyes
        shapes = [k.v] + [skin.lbs(k.v, k.W, pose_mats(k.rig, p)) for p in POSES] + [get('man_eu').v, get('woman_kr').v]
        r = region(); fr = r[q].min(1); fr = np.where((r[q] == 1).sum(1) >= 2, 1, np.where((r[q] == 2).sum(1) >= 2, 2, np.where((r[q] == 3).sum(1) >= 2, 3, 0))); m, side = mirror(); out = {}
        # borders between parts are kept by locking their ring at half density: simplify each part with its rim locked
        for pid, pn in ((1, 'head'), (2, 'hands'), (3, 'feet'), (0, 'body')):
            s = fr == pid; inner = np.unique(q[s]); outer = np.unique(q[~s]); rim = np.intersect1d(inner, outer); lk = np.zeros(19158); lk[rim] = 1; lk[(hold > 0)] = 1
            tv, tt, e = simplify_sym(q[s], t[s], LODS[level][pn], w if level != 'far' else np.where(w > 9, 9, w), shapes, lk, ws=3. if level == 'near' else 1.); out[pn + '_v'], out[pn + '_t'] = tv, tt; print('lod', level, pn, len(tv), 'tris, rim', len(rim), 'err %.2e' % e)
        np.savez_compressed(f, **out)
    z = np.load(f); _lod[level] = {n: (z[n + '_v'], z[n + '_t']) for n in ('head', 'hands', 'feet', 'body')}; return _lod[level]

_suv = None
HEADBOX, HANDBOX, BODYBOX, EYEBOX = (0, .285, 1, 1), (0, 0, .53, .275), (.55, .055, 1, .275), (.55, .0, .60, .05)
def skin_uv():
    """our own texture layout for the skin (same indices as the MakeHuman one): the head fills the upper 70 % with the face enlarged, both hands share the lower left (right hand mirrored onto the left), body and feet are small, lower right"""
    global _suv
    if _suv is None:
        f = mh.CACHE + '/skin_uv4.npy'
        if not os.path.exists(f):
            import cloth
            uv = mh.base()['uv'].astype(float).copy(); t = mh.face_uv('body'); q = mh.faces('body'); l = islands(); v = get('man_kr').v; o = uv.copy(); fc = l == 0; ids, inv = np.unique(t[fc], return_inverse=True); f4 = inv.reshape(-1, 4); vi = np.zeros(len(ids), int); vi[f4] = q[fc]; op = ~np.isin(l, (1, 3, 6)); fcap = np.searchsorted(ids, _cap(q[op], t[op], None)[1]); f5 = np.concatenate([f4, fcap]); T = np.concatenate([f5[:, [0, 1, 2]], f5[:, [0, 2, 3]]]); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; P = v[vi].copy(); R_ = get('man_kr').rig; c = R_.P[IDX['head']] + np.array([0, .035, .085]); d = np.linalg.norm((P - c) * [1, .85, 1], axis=1)
            U0 = np.c_[uv[ids][:, 1], -uv[ids][:, 0]]; mag = .62 + 1.15 * np.exp(-(d / .070) ** 2.4); U = cloth.flatten(P, T, it=60, U0=U0, scale=mag[T].mean(1), weight=.25 + 3 * np.exp(-(d[T].mean(1) / .08) ** 2)); m, side = mirror(); key = {int(a): k for k, a in enumerate(vi)}      # symmetric about the middle of the face
            mid = [k for k, a in enumerate(vi) if side[a] == 0 and P[k, 2] > c[2] - .02]; ax = np.linalg.svd(U[mid] - U[mid].mean(0))[2][0]; ax = ax if ax @ (U[mid[int(np.argmax(P[mid][:, 1]))]] - U[mid[int(np.argmin(P[mid][:, 1]))]]) > 0 else -ax; U = (U - U[mid].mean(0)) @ np.array([[ax[1], ax[0]], [-ax[0], ax[1]]]); cnt = np.bincount(vi, minlength=19158)
            for k, a in enumerate(vi):
                if cnt[a] == 1 and side[a] > 0 and cnt[m[a]] == 1: j = key[int(m[a])]; x = (U[k, 0] - U[j, 0]) / 2; y = (U[k, 1] + U[j, 1]) / 2; U[k], U[j] = (x, y), (-x, y)
            def put(i, X, box, keep=True):
                lo, hi = X.min(0), X.max(0); w = np.array([box[2] - box[0], box[3] - box[1]]) - .008; s = w / (hi - lo); s = np.minimum(s, s.min() * 1.25) if keep else s; o[i] = np.array(box[:2]) + .004 + (w - (hi - lo) * s) / 2 + (X - lo) * s
            put(ids, U, HEADBOX)
            hb = HANDBOX; L_ = np.unique(t[l == 7]); R__ = np.unique(t[l == 4]); XL = uv[L_]; XR = uv[R__] * [-1, 1]; lo = np.minimum(XL.min(0), XR.min(0)); put(L_, XL, hb); put(R__, XR, hb); tz = np.unique(t[l == 2]); X = uv[tz]; w = .30; put(tz, X, (BODYBOX[0], BODYBOX[1], BODYBOX[0] + w, BODYBOX[3])); L_, R__ = np.unique(t[l == 8]), np.unique(t[l == 5]); fb = (BODYBOX[0] + w, BODYBOX[1], BODYBOX[2], BODYBOX[3]); put(L_, uv[L_], fb); put(R__, uv[R__] * [-1, 1], fb); oth = np.unique(t[np.isin(l, (1, 3, 6))]); o[oth] = (.02, .02)
            np.save(f, o)
        _suv = np.load(f)
    return _suv
def eye_uv(e):
    """front view of each eyeball in the little square EYEBOX"""
    o = np.zeros((len(e['v']), 2))
    for s in (1, -1): i = np.where(e['v'][:, 0] * s > 0)[0]; c = e['v'][i].mean(0); r = np.linalg.norm(e['v'][i] - c, axis=1).max(); o[i] = np.array([EYEBOX[0], EYEBOX[1]]) + .025 + (e['v'][i] - c)[:, :2] / r * .0235 * [s, 1]
    return o
_soft = {}
def soft_normals(name, it=14):
    """normals of a softened skin: the calm base for a baked normal map (the same for every level) and for small figures without one"""
    if name not in _soft:
        import cloth
        v = get(name).v.copy(); q = np.concatenate([outer_body(eyes='shut')[0]]); A = cloth.lap(q, len(v)); r = region(); k = np.where(r == 1, .5, np.where(r == 2, .35, .4))[:, None]; b = np.unique(q)
        for _ in range(it): x = A @ v; v[b] += (k * (x - v))[b]
        from raster import normals, tri_of
        _soft[name] = normals(v, tri_of(q))
    return _soft[name]
def pack(tv, tt, v, W, n=None, uv=None):
    """triangles given as (vertex, uv) index pairs -> compact arrays ready for export"""
    uvs = mh.base()['uv'] if uv is None else uv; k = tv.astype(np.int64) * 100000 + tt; u, inv = np.unique(k, return_inverse=True); vi, ti = u // 100000, u % 100000
    return dict(v=v[vi], tri=inv.reshape(-1, 3).astype(np.int32), uv=uvs[ti], W=W[vi], src=vi, n=None if n is None else n[vi])
def smooth_normals(v, quads):
    """normals from the full mesh, so low-poly meshes shade like the original"""
    from raster import normals, tri_of
    return normals(v, tri_of(quads))
def mesh(name, level='near', parts=('head', 'hands', 'body', 'feet'), soft=None, uv='mh'):
    """near keeps the normals of the full mesh; mid and far use softened ones (calm faces when small). soft=True for all levels when the baked skin normal map is used (skin.py). uv 'mh' = MakeHuman's layout, 'skin' = our own (skin_uv: big face, hands shared)"""
    p = get(name); L = lod(level); tv = np.concatenate([L[x][0] for x in parts]); tt = np.concatenate([L[x][1] for x in parts]); soft = level != 'near' if soft is None else soft; n = soft_normals(name) if soft else smooth_normals(p.v, mh.faces('body')); return pack(tv, tt, p.v, p.W, n, skin_uv() if uv == 'skin' else None)
def eyes(name, level='near'):
    """eyeballs (72 vertices each in the source) as triangles; far = none"""
    p = get(name); q = np.concatenate([mh.faces('helper-l-eye'), mh.faces('helper-r-eye')]); t = np.concatenate([mh.face_uv('helper-l-eye'), mh.face_uv('helper-r-eye')]); tr, wv, wt = quads_to_wedge_tris(q, t); m = pack(wv[tr], wt[tr], p.v, p.W, smooth_normals(p.v, q)); m['uv'] = eye_uv(m); return m
