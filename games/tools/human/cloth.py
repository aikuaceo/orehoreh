"""Clothes made from the helper-tights surface of the base mesh. Numpy and a small C cloth solver, no Blender. The easy way is dress.py (whole uniforms in one call); this file has the building blocks:
    T = cloth.sew(cloth.trousers('man_kr', loose=.020, bottom='tuck'))              # 'tuck' into boots or leggings, 'straight', 'band' (tied at the ankle)
    Tl, Th = cloth.drape(T)                                                         # cloth simulation: light garment (game mesh) and fine garment (folds for the normal map)
    J = cloth.sew(cloth.jacket('man_kr', loose=.016, length=.15, collar='fold', cuff='band', belt=True, over=[Tl])); Jl, Jh = cloth.drape(J, over=[Tl])
    B = cloth.sew(cloth.boots('man_kr', height=.17))
    skin = cloth.skin_left('man_kr', 'near', [Jl, Tl, B])                           # the skin that is still visible (2 cm continue below every edge)
    Jw = cloth.refit(Jl, 'woman_kr')                                                # the same garment on another body
A Garment has .v .q (quads) .W (weights for the 58 bones) .uv (per corner) .lab (panel of each quad) .covers (tights vertices below it) .loops (named edge loops).
All bodies share one topology: a garment has the same faces, panels and UVs on every body, so UV map and textures are made once."""
import numpy as np
from scipy.spatial import cKDTree
import scipy.sparse as sp
import mh, people, skin
from rig import *
from raster import normals, tri_of
_g = {}
def grid():
    """ring structure of the tights, measured on the young man (template) and valid for every body"""
    if _g: return _g
    q = mh.faces('helper-tights'); v = people.get('man_kr').v; R = people.get('man_kr').rig; ef, nb = {}, {}
    for i, f in enumerate(q.tolist()):
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]
            if a != b: ef.setdefault((min(a, b), max(a, b)), []).append(i); nb.setdefault(a, set()).add(b); nb.setdefault(b, set()).add(a)
    K = lambda a, b: (min(a, b), max(a, b))
    def loop(a, b):
        L = [a, b]
        while len(L) < 60:
            x, y = L[-2], L[-1]
            if len(ef[K(x, y)]) == 1: n = [c for c in nb[y] if c != x and len(ef[K(y, c)]) == 1]
            else: n = [c for c in nb[y] if c != x and not set(ef[K(y, c)]) & set(ef[K(x, y)])] if len(nb[y]) == 4 else []
            if len(n) != 1: return None
            if n[0] == L[0]: return L
            L.append(n[0])
    seen, rings = set(), dict(neck=[], torso=[], arm_l=[], arm_r=[], leg_l=[], leg_r=[])
    for a, b in list(ef):
        l = loop(a, b)
        if not l or tuple(sorted(l)) in seen: continue
        seen.add(tuple(sorted(l))); c, s, n = v[l].mean(0), np.ptp(v[l], 0), len(l)
        if n == 26 and c[1] > 1.3: rings['neck'].append(l)
        elif n == 36 and s[0] > .2 and .85 < c[1] < 1.34: rings['torso'].append(l)
        elif n == 12 and abs(c[0]) > .2: rings['arm_l' if c[0] > 0 else 'arm_r'].append(l)
        elif n == 18 and c[1] < .84 and abs(c[0]) > .05: rings['leg_l' if c[0] > 0 else 'leg_r'].append(l)
    for k, r in rings.items(): r.sort(key=lambda l: (-v[l].mean(0)[1]) if k in ('neck', 'torso') or v[l].mean(0)[1] > .1 or k[:3] == 'arm' else .5 + v[l].mean(0)[2])
    for k in ('arm_l', 'arm_r'): rings[k].sort(key=lambda l: abs(v[l].mean(0)[0]))
    _g.update(q=q, ef=ef, nb=nb, rings=rings, v=v, K=K, R=R); return _g
def _param():
    """per base vertex on the template: limb ('t','al','ar','ll','lr'), position s along the limb (0 shoulder / hip, 1 elbow / knee, 2 wrist / ankle), angle a round the limb (0 = front, + = towards the person's left)"""
    g = grid()
    if 'limb' in g: return g
    v, R = g['v'], g['R']; W = skin.full_weights(); n = len(v); limb = np.zeros(n, int); s = np.zeros(n); a = np.zeros(n); w = lambda *k: W[:, [i for i, b in enumerate(NAMES) if any(b.startswith(x) for x in k)]]
    for j, (sd, sg) in enumerate((('l', 1), ('r', -1))):
        for t, (A, B_, C_), names, off in (('a', ('upperarm', 'lowerarm', 'hand'), ('upperarm', 'lowerarm', 'hand', *FING), 1), ('l', ('thigh', 'calf', 'foot'), ('thigh', 'calf', 'foot', 'ball'), 3)):
            A, B_, C_ = [R.P[IDX[f'{x}_{sd}']] for x in (A, B_, C_)]; m = W[:, [IDX[b] for b in NAMES if b.endswith('_' + sd) and b.startswith(names)]].sum(1) > .5; limb[m] = off + j
            t1 = ((v - A) @ (B_ - A)) / ((B_ - A) @ (B_ - A)); t2 = ((v - B_) @ (C_ - B_)) / ((C_ - B_) @ (C_ - B_)); u = np.where(t1 < 1, t1, 1 + np.clip(t2, 0, 9)); s[m] = u[m]
            d = unit(np.where((u < 1)[:, None], B_ - A, C_ - B_)); ax = np.where((u < 1)[:, None], A + (B_ - A) * np.clip(t1, -1, 1)[:, None], B_ + (C_ - B_) * np.clip(t2, 0, 1)[:, None]); r = v - ax; r -= d * (r * d).sum(1, keepdims=True); f = np.array([0, 0, 1.]) - d * d[:, 2:3]; f = unit(f); l = np.cross(d, f); a[m] = np.arctan2((r * l).sum(1), (r * f).sum(1))[m]
    m = limb == 0; c = np.array([0, 0, 0.]); z = np.interp(v[:, 1], [.85, 1.0, 1.1, 1.3, 1.45], [.0, .015, .0, -.015, .0]); a[m] = np.arctan2(v[m, 0], v[m, 2] - z[m]); s[m] = v[m, 1]; g.update(limb=limb, s=s, a=a); return g

class Garment:
    """v (n,3), q (m,4), W (n,58), src (n) base vertex or -1, lab (m) panel names, d (n) looseness, pin (n) 0..1 what the simulation must not move, rims [(vertex loop, kind)]"""
    def copy(g): h = Garment(); h.__dict__.update({k: (x.copy() if isinstance(x, np.ndarray) else x) for k, x in g.__dict__.items()}); return h
    def normals(g): return normals(g.v, tri_of(g.q))
    @property
    def tri(g): return tri_of(g.q)
def flood(seed, walls):
    """faces of the tights reached from a seed face without crossing the edges of the given rings"""
    g = grid(); cut = {g['K'](a, b) for l in walls for a, b in zip(l, l[1:] + l[:1])}; q = g['q']; seen = {seed}; st = [seed]
    while st:
        f = st.pop(); x = q[f]
        for k in range(4):
            a, b = int(x[k]), int(x[(k + 1) % 4])
            if a == b or g['K'](a, b) in cut: continue
            for h in g['ef'][g['K'](a, b)]:
                if h not in seen: seen.add(h); st.append(h)
    return np.array(sorted(seen))
def face_near(p):
    g = grid(); return int(np.argmin(np.linalg.norm(g['v'][g['q']].mean(1) - np.asarray(p), axis=1)))
def lap(q, n):
    e = np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]); e = e[e[:, 0] != e[:, 1]]; e = np.unique(np.sort(e, 1), axis=0); d = np.maximum(np.bincount(e.ravel(), minlength=n), 1); A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); return sp.diags(1. / d) @ A
def border(q):
    """open borders as ordered loops"""
    c = {}
    for f in q.tolist():
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]
            if a != b: c.setdefault((min(a, b), max(a, b)), []).append((a, b))
    nx = {x[0][0]: x[0][1] for x in c.values() if len(x) == 1}; L = []
    while nx:
        a = next(iter(nx)); l = [a]; b = nx.pop(a)
        while b in nx: l.append(b); b = nx.pop(b)
        L.append(l)
    return L
_sk = {}
def _surface(who):
    """dense points of the skin with normals (for pushing cloth out of the body)"""
    if who not in _sk:
        p = people.get(who); q = np.concatenate([mh.faces('body'), mh.faces('helper-tights')]); n = normals(p.v, tri_of(mh.faces('body'))); nt = normals(p.v, tri_of(mh.faces('helper-tights'))); b = mh.faces('body'); r = people.region(); b = b[(r[b] != 2).all(1)]; c = p.v[b].mean(1); cn = unit(n[b].mean(1)); u = np.unique(b); _sk[who] = (cKDTree(np.r_[p.v[u], c]), np.r_[p.v[u], c], np.r_[n[u], cn], nt)
    return _sk[who]
def push_out(v, who, dmin, k=4, extra=None):
    """moves points until they are dmin away from the skin (extra = other surfaces as [(points, normals, distance)])"""
    v = v.copy()
    for t, P, N, D in [(*_surface(who)[:3], dmin)] + [(cKDTree(e[0]), e[0], e[1], e[2]) for e in (extra or [])]:
        d, i = t.query(v, k=k); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); n = unit((N[i] * w[..., None]).sum(1)); s = (((v[:, None] - P[i]) * N[i]).sum(-1) * w).sum(1); m = (s < D) & (d[:, 0] < .09); v += n * np.where(m, np.clip(D - s, 0, .05), 0)[:, None]
    return v
def pull_in(v, who, dmax, k=4):
    """moves points that are farther than dmax from the skin back to it (cloth pushed into a boot)"""
    t, P, N, _ = _surface(who); d, i = t.query(v, k=k); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); n = unit((N[i] * w[..., None]).sum(1)); s = (((v[:, None] - P[i]) * N[i]).sum(-1) * w).sum(1); return v - n * np.maximum(s - dmax, 0)[:, None]
def _start(who, faces, h=None):
    g = grid(); q = g['q'][faces]; ids, inv = np.unique(q, return_inverse=True); G = Garment(); G.who = who; p = people.get(who); G.k = p.rig.height / 1.68; G.src = ids; G.q = inv.reshape(-1, 4).astype(np.int32); G.v = p.v[ids].copy(); G.W = p.W[ids].copy(); G.lab = np.array(['x'] * len(q), dtype='<U12'); G.pin = np.zeros(len(ids)); G.d = np.zeros(len(ids)); G.rims = []; G.covers = np.zeros(19158, bool); G.covers[ids] = True; G.loops = {}; G.par = np.c_[_param()['limb'][ids], _param()['s'][ids], _param()['a'][ids]]; return G
def _relax(G, who, it=16, k=.55, fix=None, floor=.6, extra=None):
    """takes the anatomy out of the surface: smooth, but never closer to the skin than floor x looseness"""
    A = lap(G.q, len(G.v)); f = np.zeros(len(G.v), bool) if fix is None else fix
    for i in range(it): x = A @ G.v; G.v[~f] += k * (x - G.v)[~f]; G.v = push_out(G.v, who, np.maximum(G.d * floor, .0035 * G.k), extra=extra)
    return G
def add_rows(G, loop, rows, lab, d=None):
    """sews new rows of quads to an open border. rows = [(positions (n,3), weights (n,58) or None)]"""
    n = len(loop); prev = list(loop); ids = [prev]
    for P, W in rows:
        o = len(G.v); G.v = np.r_[G.v, P]; G.W = np.r_[G.W, G.W[prev] if W is None else W]; G.src = np.r_[G.src, -np.ones(n, int)]; G.pin = np.r_[G.pin, np.zeros(n)]; G.d = np.r_[G.d, np.full(n, G.d[prev].mean())]; G.par = np.r_[G.par, G.par[prev]]; cur = list(range(o, o + n)); f = [[prev[i], cur[i], cur[(i + 1) % n], prev[(i + 1) % n]] for i in range(n)]; G.q = np.r_[G.q, np.array(f, np.int32)]; G.lab = np.r_[G.lab, [lab] * n if isinstance(lab, str) else lab].astype('<U12'); prev = cur; ids.append(cur)
    return ids
def ring_ids(G, base_loop): m = {int(b): i for i, b in enumerate(G.src) if b >= 0}; return [m[b] for b in base_loop]
def ccw(G, loop):
    """the border loop in the direction that keeps new faces facing out"""
    e = {(f[k], f[(k + 1) % 4]) for f in G.q.tolist() for k in range(4)}; return loop if (loop[1], loop[0]) in e or (loop[0], loop[1]) not in e else [loop[0]] + loop[:0:-1]

# ------------------------------------------------------------------ building blocks
def _tab(x, *kv): kv = sorted(kv); return np.interp(x, [k for k, _ in kv], [v for _, v in kv])
def _facing(G, lab, centre):
    """turns the quads of the panel so that they look away from centre (n,3 per quad or one point)"""
    m = np.where(G.lab == lab)[0]; f = G.q[m]; c = G.v[f].mean(1); n = np.cross(G.v[f[:, 2]] - G.v[f[:, 0]], G.v[f[:, 3]] - G.v[f[:, 1]]); C = centre(c) if callable(centre) else centre; bad = ((c - C) * n).sum(1) < 0; G.q[m[bad]] = f[bad][:, ::-1]
def hem(G, loop, axis, wall=.005, depth=.018, lab='hem'):
    """turned-in edge: gives the open border a thickness and hides the inside. axis = direction (3) that points back into the garment"""
    k = G.k; P = G.v[loop]; c = P.mean(0); ax = unit(np.asarray(axis, float)); r = P - c; r -= np.outer(r @ ax, ax); u = unit(r); a = P - u * wall * k; b = a + ax * depth * k; o = len(G.q); ids = add_rows(G, loop, [(a, None), (b, None)], lab); f = G.q[o:]; c0 = G.v[f].mean(1); n = np.cross(G.v[f[:, 2]] - G.v[f[:, 0]], G.v[f[:, 3]] - G.v[f[:, 1]]); ref = np.where(np.arange(len(f))[:, None] < len(loop), -ax, -np.tile(u, (2, 1))); bad = (n * ref).sum(1) < 0; G.q[o:][bad] = f[bad][:, ::-1]; return ids
def plug(G, loop, axis, wall=.004, depth=.018, every=1):
    """a small disc a little inside an opening (cuff, collar, boot top, hem), so that one never looks through a hollow garment. axis = direction into the garment -> dict(v, tri, n, W)"""
    k = G.k; ids = np.array(loop)[::every]; P = G.v[ids]; c = P.mean(0); ax = unit(np.asarray(axis, float)); r = P - c; r -= np.outer(r @ ax, ax); v = P - unit(r) * wall * k + ax * depth * k; n = len(ids); v = np.r_[v, v.mean(0)[None]]; t = np.array([[i, (i + 1) % n, n] for i in range(n)], np.int32); nr = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]).sum(0); t = t[:, ::-1] if nr @ ax > 0 else t; return dict(v=v, tri=t, n=np.tile(-ax, (n + 1, 1)), W=np.r_[G.W[ids], G.W[ids].mean(0)[None]])
def _wmix(G, ids, W, k): G.W[ids] = G.W[ids] * (1 - np.reshape(k, (-1, 1))) + W * np.reshape(k, (-1, 1)); G.W[ids] /= G.W[ids].sum(1, keepdims=True)
def _bones(**k): w = np.zeros(NB); [w.__setitem__(IDX[b], x) for b, x in k.items()]; return w / w.sum()
def _limb_ring(G, who, sd, t, s, rad, n, ang, el=1.):
    """a ring of points round the forearm or shin: s = 1..2 along it, rad = radius, ang = angle of every point, el = flattening"""
    R = people.get(who).rig; A, C = (R.P[IDX[f'{x}_{sd}']] for x in (('lowerarm', 'hand') if t == 'a' else ('calf', 'foot'))); d = unit(C - A); f = unit(np.array([0, 0, 1.]) - d * d[2]); l = np.cross(d, f); return A + (C - A) * (s - 1) + rad * (np.outer(np.cos(ang), f) + np.outer(np.sin(ang), l) * el)

# ------------------------------------------------------------------ jacket
def jacket(who, loose=.016, length=.15, collar='fold', cuff='band', belt=True, sleeve=2.0, flare=.10, vneck=0., quilt=0., puff=.007, collar_h=None, smooth=16, rows=4, over=(), end=None, waist=.42, blouse=1.05):
    """tunic, field jacket or padded coat. loose = play in metres, length = how far the skirt hangs below the hip line (y .90), collar 'fold' 'stand' 'hood' (lying on the back) 'none', cuff 'band' 'open' 'wide' 'roll',
    sleeve = end of the sleeve (0 shoulder, 1 elbow, 2 wrist), vneck = metres the neckline drops at the front, over = garments worn below (trousers), quilt = distance of the stitched lines in metres (0 = none), end = height where a short jacket stops (Korean jeogori 1.14; use length=0 with it), waist / blouse = play at the belt and just above it (times loose)"""
    g = grid(); p = people.get(who); r = g['rings']; K = p.rig.height / 1.68; ends = []
    for sd in S2:
        L = r[f'arm_{sd}']; sm = [np.mean(_param()['s'][l]) for l in L]; want = {'band': min(sleeve, 1.70), 'wide': min(sleeve, 1.93), 'open': min(sleeve, 1.93), 'roll': min(sleeve, 1.35)}[cuff]; ends.append(L[int(np.argmin(np.abs(np.array(sm) - want)))])
    neck = r['neck'][3]; hemr = r['torso'][-1] if end is None else r['torso'][int(np.argmin([abs(g['v'][l].mean(0)[1] - end) for l in r['torso']]))]; G = _start(who, flood(face_near((.06, 1.22, .10)), [neck, hemr, *ends])); G.kind = 'jacket'; limb, s, a = G.par.T; n0 = _surface(who)[3][G.src]; t = limb == 0; EX = [(o.v, o.normals(), .0055 * K) for o in over]
    # looseness
    d = np.zeros(len(G.v)); top = _tab(s, (.90, 1.15), (.97, 1.05), (1.0, waist), (1.03, waist), (1.065, blouse), (1.12, blouse * 1.05), (1.22, .85), (1.32, .55), (1.40, .30), (1.46, .25)) if belt else _tab(s, (.90, 1.5), (1.03, 1.8), (1.12, 1.55), (1.22, .95), (1.32, .55), (1.40, .30), (1.46, .25)); d[t] = top[t]
    arm = _tab(s, (0, .55), (.3, .85), (.8, 1.0), (1.0, 1.0), (1.3, 1.15), (1.6, 1.5 if cuff == 'band' else 1.35), (1.72, 1.25 if cuff == 'band' else 1.15 if cuff == 'open' else 1.45), (2, 1.35 if cuff == 'band' else .55 if cuff == 'open' else 1.5)); d[~t] = arm[~t]; d += np.where(t, 0, .55 * np.clip(-n0[:, 1], 0, 1)) + np.where(t & (s > 1.2) & (s < 1.36), .5 * np.clip(-n0[:, 1], 0, 1), 0); G.d = d * loose * K; G.v = G.v + n0 * G.d[:, None]
    if vneck:
        i = np.array(ring_ids(G, neck)); f = np.exp(-(a[i] / .75) ** 2); G.v[i, 1] -= vneck * f * K; G.v[i, 2] += .010 * f * K
    fix = np.zeros(len(G.v), bool); fix[ring_ids(G, neck)] = True; _relax(G, who, smooth, fix=fix, extra=EX); G.v = push_out(G.v, who, G.d * .5, extra=EX)
    if not belt:      # an unbelted coat hangs straight down from the chest and the shoulder blades
        ids_ = {int(b): i_ for i_, b in enumerate(G.src) if b >= 0}; up_ = None
        for l in r['torso']:
            if not all(b in ids_ for b in l) or g['v'][l].mean(0)[1] > 1.27: continue
            i_ = np.array([ids_[b] for b in l]); o_ = np.argsort(a[i_]); i_ = i_[o_]; cz = np.array([0, 0, .0]); rv = (G.v[i_] - cz) * [1, 0, 1]; rr = np.linalg.norm(rv, axis=1); fz = np.abs(np.cos(a[i_])) ** 1.5
            if up_ is not None: yk = G.v[i_][:, 1].mean() / K; nr = np.maximum(rr, up_ * (.985 * fz + (.975 if yk > 1.13 else .998) * (1 - fz))); G.v[i_] += rv / rr[:, None] * (nr - rr)[:, None] * [1, 0, 1]; rr = nr
            up_ = rr
        fix[:] = False; fix[ring_ids(G, neck)] = True; _relax(G, who, 3, fix=fix, extra=EX)
    # panels
    c = G.v[G.q].mean(1); fl = np.array([np.bincount(limb[f].astype(int), minlength=5).argmax() for f in G.q]); nq = np.cross(G.v[G.q[:, 2]] - G.v[G.q[:, 0]], G.v[G.q[:, 3]] - G.v[G.q[:, 1]]); aq = np.arctan2(np.sin(a)[G.q].mean(1), np.cos(a)[G.q].mean(1)); zt = np.interp(c[:, 1], [1.30 * K, 1.40 * K], [0, -.02 * K]); G.lab[:] = np.where(np.abs(aq) < np.pi / 2, 'front', 'back')
    sh = (c[:, 1] > 1.33 * K) & (fl == 0); G.lab[sh] = np.where(c[sh, 2] > zt[sh] + .0 * K, 'front', 'back'); G.lab[fl == 1] = 'sleeve_l'; G.lab[fl == 2] = 'sleeve_r'; fr = G.lab == 'front'; G.lab[fr] = np.where(c[fr, 0] > 0, 'front_l', 'front_r')
    # skirt of the jacket
    if length > 0:
        i = ring_ids(G, hemr); P = G.v[i]; cc = P.mean(0) * [0, 1, 1]; hs = mh.faces('helper-skirt'); us = np.unique(hs); ts = cKDTree(g['v'][us]); rowsv = []; an = a[i]; base = P - cc
        for j in range(1, rows + 1):
            y = length * j / rows * K; q_ = P.copy(); q_[:, 1] = P[:, 1] * (1 - j / rows) + P[:, 1].mean() * (j / rows) - y; q_[:, [0, 2]] = cc[[0, 2]] + base[:, [0, 2]] * (1 + flare * j / rows); q_ = push_out(q_, who, .010 * K, extra=EX); _, ii = ts.query((q_ / K)); rowsv.append((q_, p.W[us[ii]] * .8 + .2 * _bones(pelvis=1)))
        eq = {}; [eq.setdefault((min(f_[k], f_[(k + 1) % 4]), max(f_[k], f_[(k + 1) % 4])), j_) for j_, f_ in enumerate(G.q.tolist()) for k in range(4)]; lab = np.array([G.lab[eq[(min(x, y), max(x, y))]] for x, y in zip(i, i[1:] + i[:1])], dtype='<U12'); o = len(G.q); ids = add_rows(G, i, rowsv, np.tile(lab, 1)) if 0 else None
        prev = i
        for P_, W_ in rowsv: prev = add_rows(G, prev, [(P_, W_)], lab)[-1]
        f = G.q[o:]; c0 = G.v[f].mean(1); n = np.cross(G.v[f[:, 2]] - G.v[f[:, 0]], G.v[f[:, 3]] - G.v[f[:, 1]]); bad = ((c0 - cc) * n * [1, 0, 1]).sum(1) < 0; G.q[o:][bad] = f[bad][:, ::-1]; new = np.arange(len(G.src)) >= len(G.par) - 36 * rows; A = lap(G.q, len(G.v)); keep = prev
        G.d[new] = loose * K
        for _ in range(10): x = A @ G.v; m = new.copy(); m[keep] = False; G.v[m] += .5 * (x - G.v)[m]; G.v = np.where(new[:, None], push_out(G.v, who, .009 * K, extra=EX), G.v)
        W = G.W.copy(); m = np.where(new)[0]
        for _ in range(3): G.W[m] = G.W[m] * .5 + (A @ G.W)[m] * .5
        G.W /= G.W.sum(1, keepdims=True); hem(G, prev, (0, 1, 0), .006, .03); G.loops['hem'] = prev
    if length <= 0: i = ring_ids(G, hemr); hem(G, i, (0, 1, 0), .006, .03); G.loops['hem'] = i
    # cuffs
    for sd, e in zip(S2, ends):
        i = ring_ids(G, e); an = a[i]; R = p.rig; dr = unit(R.P[IDX[f'hand_{sd}']] - R.P[IDX[f'lowerarm_{sd}']]); wr = np.array(r[f'arm_{sd}'][-2]); wc = p.v[wr].mean(0); rad = np.linalg.norm(p.v[wr] - wc, axis=1).mean()
        if cuff == 'band':
            s0 = float(np.mean(s[i])); rr = rad + .0115 * K; mk = lambda s_, k_: _limb_ring(G, who, sd, 'a', s_, rr * k_, 12, an, .92); W1 = _bones(**{f'lowerarm_twist_01_{sd}': .55, f'lowerarm_{sd}': .45}); W2 = _bones(**{f'lowerarm_twist_01_{sd}': .92, f'lowerarm_{sd}': .08})
            ids = add_rows(G, i, [(mk(1.775, 1.02), np.tile(W1, (12, 1)))], f'sleeve_{sd}'); ids2 = add_rows(G, ids[-1], [(mk(1.785, 1.13), None), (mk(1.875, 1.10), np.tile(W2, (12, 1))), (mk(1.985, 1.12), np.tile(W2, (12, 1)))], f'cuff_{sd}'); last = ids2[-1]; ctr = lambda c, sd=sd: (lambda A, B: A + (B - A) * np.clip(((c - A) @ (B - A)) / ((B - A) @ (B - A)), 0, 1.2)[:, None])(R.P[IDX[f'lowerarm_{sd}']], R.P[IDX[f'hand_{sd}']]); _facing(G, f'cuff_{sd}', ctr); _facing(G, f'sleeve_{sd}', ctr) if 0 else None; f = np.where((G.lab == f'sleeve_{sd}') & (np.arange(len(G.q)) >= len(G.q) - 12 * 4))[0]; q_ = G.q[f]; n = np.cross(G.v[q_[:, 2]] - G.v[q_[:, 0]], G.v[q_[:, 3]] - G.v[q_[:, 1]]); c0 = G.v[q_].mean(1); bad = ((c0 - ctr(c0)) * n).sum(1) < 0; G.q[f[bad]] = q_[bad][:, ::-1]; G.pin[sum(ids2, [])] = 1; hem(G, last, -dr, .004, .02); G.loops[f'cuff_{sd}'] = last
        else:
            if cuff in ('open', 'wide') and sleeve >= 2: W2 = _bones(**{f'lowerarm_twist_01_{sd}': .92, f'lowerarm_{sd}': .08}); P_ = G.v[i]; cp = P_.mean(0); wc_ = R.P[IDX[f'hand_{sd}']]; P2 = wc_ + (P_ - cp) * (.93 if cuff == 'open' else 1.04) - dr * ((P_ - cp) @ dr)[:, None] + dr * (.006 if cuff == 'open' else -.004) * K; i = add_rows(G, i, [(P2, np.tile(W2, (12, 1)))], f'sleeve_{sd}')[-1]; f = np.where(np.arange(len(G.q)) >= len(G.q) - 12)[0]; q_ = G.q[f]; n = np.cross(G.v[q_[:, 2]] - G.v[q_[:, 0]], G.v[q_[:, 3]] - G.v[q_[:, 1]]); c0 = G.v[q_].mean(1); bad = ((c0 - (cp + wc_) / 2) * n).sum(1) < 0; G.q[f[bad]] = q_[bad][:, ::-1]
            hem(G, i, -dr, .005 if cuff != 'roll' else .010, .02); G.loops[f'cuff_{sd}'] = i
    # collar
    i = ring_ids(G, neck); an = a[i]; W3 = _bones(spine_03=.55, neck_01=.45); W4 = _bones(spine_03=.40, neck_01=.60); N = G.v[i]; nc = N.mean(0); jn, jh = p.rig.P[IDX['neck_01']], p.rig.P[IDX['head']]; ax = unit(jh - jn + [0, .02, 0]); fr = .5 + .5 * np.cos(an)
    if collar != 'none':
        nr = np.array(g['rings']['neck'][2]); rn = np.linalg.norm((p.v[nr] - p.v[nr].mean(0))[:, [0, 2]], axis=1).mean(); H = (collar_h or (.036 if collar == 'stand' else .030)) * K; ra = N - nc; ra -= np.outer(ra @ ax, ax); ua = unit(ra); lift = lambda h, k_: N + np.outer(np.broadcast_to(h, (len(N),)), ax) - ua * k_ * K
        if collar == 'hood':
            b_ = 1 - fr; gp = np.exp(-(an / .22) ** 2); m_ = lambda h, o_: N + ax * (np.asarray(h) * K)[:, None] + ua * (np.asarray(o_) * K)[:, None]; R1 = [m_(.022 + .020 * b_, -.002 + 0 * b_), m_(.040 + .044 * b_ - .012 * gp, .004 + .014 * b_), m_(.041 + .039 * b_ - .014 * gp, .014 + .046 * b_), m_(.018 + .010 * b_, .022 + .080 * b_), m_(-.006 - .038 * b_ - .010 * gp, .024 + .092 * b_), m_(-.022 - .103 * b_ ** 1.5 - .012 * gp, .020 + .066 * b_)]; ids = add_rows(G, i, [(x, np.tile(w, (26, 1))) for x, w in zip(R1, (W3, W4, W4, W3, W3, _bones(spine_03=1)))], 'collar'); jc = [k for k in range(len(G.v) - 26 * 6) if G.par[k, 0] == 0 and G.v[k, 1] > 1.15 * K]; jn_ = G.normals()[jc]
            for q_, d_ in ((-1, .007), (-2, .020), (-3, .016)): x = np.array(ids[q_]); G.v[x] = push_out(G.v[x], who, .012 * K, extra=[(G.v[jc], jn_, d_ * K)])
            x = np.array(ids[-1]); add_rows(G, ids[-1], [(G.v[x] - ua * .010 * K + ax * .012 * K, None)], 'collar')
        elif collar == 'stand': R1 = [lift(H * .5, .004), lift(H * .95, .008), lift(H, .010), lift(H * .55, .013)]; ids = add_rows(G, i, [(x, np.tile(w, (26, 1))) for x, w in zip(R1, (W3, W4, W4, W3))], 'collar')
        else:
            A_ = np.abs(an); H = H * (1 - .30 * np.exp(-(A_ / .5) ** 2)); pt = np.exp(-((A_ - .40) / .20) ** 2); gap = np.exp(-(A_ / .16) ** 2); fall = ((collar_h or .030) / .030 * (.041 + .020 * pt) * (1 - .55 * gap)) * K; spread = (.009 + .014 * fr + .010 * pt) * K      # two points left and right of the opening, a notch in the middle
            R1 = [lift(H * .55, .003), lift(H, .005), N + ax * (H * 1.05)[:, None] + ua * .0025 * K, N + ax * (H - fall * .45)[:, None] + ua * (spread * .75)[:, None], N + ax * (H - fall)[:, None] + ua * spread[:, None]]; R1[0] = N + ax * (H * .55)[:, None] - ua * .003 * K; R1[1] = N + ax * H[:, None] - ua * .005 * K; ids = add_rows(G, i, [(x, np.tile(w, (26, 1))) for x, w in zip(R1, (W3, W4, W4, W4, W3))], 'collar'); lo = np.array(ids[-1]); G.v[lo] = push_out(G.v[lo], who, .013 * K); jc = [k for k in range(len(G.v) - 26 * 5) if G.par[k, 0] == 0 and G.v[k, 1] > 1.2 * K]; jn_ = G.normals()[jc]; G.v[lo] = push_out(G.v[lo], who, 0, extra=[(G.v[jc], jn_, .006 * K)]); md = np.array(ids[-2]); G.v[md] = push_out(G.v[md], who, 0, extra=[(G.v[jc], jn_, .009 * K)]); add_rows(G, ids[-1], [(G.v[lo] - ua * .004 * K + ax * .004 * K, None)], 'collar')
        f = np.where(G.lab == 'collar')[0]; rowi = (f - f[0]) // 26; q_ = G.q[f]; n = np.cross(G.v[q_[:, 2]] - G.v[q_[:, 0]], G.v[q_[:, 3]] - G.v[q_[:, 1]]); c0 = G.v[q_].mean(1); rad_ = c0 - (nc + np.outer((c0 - nc) @ ax, ax)); outside = (n * rad_).sum(1) > 0; want = np.isin(rowi, (0, 1) if collar == 'stand' else (3, 4))      # visible side out
        want = {'stand': [1, 1, 1, 0], 'fold': [0, 0, 0, 1, 1, 1], 'hood': [0, 0, 1, 1, 1, 1, 1]}[collar]; bad = outside != np.array(want, bool)[rowi]; flat = np.abs((n * rad_).sum(1)) < 0; G.q[f[bad]] = q_[bad][:, ::-1]; G.pin[np.unique(G.q[f])] = 1; G.lab[f[rowi == rowi.max()]] = 'hem' if collar != 'stand' else 'collar'      # the strip turned under is its own piece of the pattern
        G.loops['neck'] = i; G.loops['collar'] = ids
    else: hem(G, i, -ax, .004, .02); G.loops['neck'] = i
    if belt: G.loops['belt'] = [ring_ids(G, l) for l in r['torso'] if .985 < g['v'][l].mean(0)[1] < 1.045]; [G.pin.__setitem__(l, 1.) for l in G.loops['belt'][1:2]]
    G.quilt = quilt; G.puff = puff; pr = _param(); G.covers |= _tv() & (((pr['limb'] == 1) | (pr['limb'] == 2)) & (pr['s'] < {'band': 1.97, 'wide': 1.96, 'open': 1.96, 'roll': 1.32}[cuff] if sleeve >= 2 else pr['s'] < sleeve - .05) & (pr['limb'] > 0) & (pr['limb'] < 3)) | (_tv() & (g['v'][:, 1] < 1.3) & (g['v'][:, 1] > (.90 - length if end is None else end) + .03) & (pr['limb'] != 1) & (pr['limb'] != 2)); _finish(G, who); return G
def _tv():
    m = np.zeros(19158, bool); m[np.unique(grid()['q'])] = True; return m
def _finish(G, who): G.W = skin.limit(G.W); G.rims = None
def _params_all(G):
    """limb parameters for the vertices that were added (from the nearest tights vertex)"""
    g = _param(); u = np.unique(g['q']); k = G.k; _, i = cKDTree(g['v'][u]).query(G.v / k); m = G.src < 0; G.par[m] = np.c_[g['limb'][u[i]], g['s'][u[i]], g['a'][u[i]]][m]; return G.par

# ------------------------------------------------------------------ trousers
def trousers(who, loose=.020, bottom='tuck', boot=.17, waist=1.03, crotch=.012, quilt=0., puff=.006, smooth=14, cut='straight', calf=1.):
    """calf = extra width below the knee (1 = none). bottom 'tuck' = bloused into boots or leggings of height boot, 'straight' = open hem over the shoe, 'band' = tied at the ankle (padded or Korean trousers). cut 'breeches' = wide thighs, narrow shins"""
    g = grid(); p = people.get(who); r = g['rings']; K = p.rig.height / 1.68; hs = lambda L: np.array([g['v'][l].mean(0)[1] for l in L]); w = r['torso'][int(np.argmin(np.abs(hs(r['torso']) - waist)))]; yb = {'tuck': max(boot - .035, .10), 'band': .108, 'straight': .108}[bottom]; ends = [r[f'leg_{sd}'][int(np.argmin(np.abs(hs(r[f'leg_{sd}'][:-6]) - yb)))] for sd in S2]
    G = _start(who, flood(face_near((.10, .80, .10)), [w, *ends])); G.kind = 'trousers'; limb, s, a = G.par.T; n0 = _surface(who)[3][G.src]; t = limb == 0; y0 = g['v'][G.src][:, 1]
    e = float(np.mean(s[ring_ids(G, ends[0])])); an_ = p.rig.P[IDX['foot_l']][1] / K; kn_ = p.rig.P[IDX['calf_l']][1] / K; up_r = [l for l in r['leg_l'] if g['v'][l].mean(0)[1] > .09]; tb = float(np.mean(s[ring_ids(G, up_r[int(np.argmin([abs(g['v'][l].mean(0)[1] - boot) for l in up_r]))])])) if bottom == 'tuck' else 9.; leg = _tab(s, (0, .75), (.35, .85), (.75, 1.0), (1.0, 1.05), (1.3, 1.25), *(((tb - .20, 1.7), (tb - .06, 1.6), (tb - .005, .12), (3., .08)) if bottom == 'tuck' else ((e - .28, 1.75), (e - .10, 1.6), (e - .02, .55), (e + .2, .45)) if bottom == 'band' else ((1.6, 1.7), (2.2, 2.2)))); leg = leg * (_tab(s, (0, 1.1), (.45, 1.55), (.8, 1.2), (1.0, .85), (1.25, .55), (1.6, .45)) if cut == 'breeches' else _tab(s, (.8, 1.), (1.15, calf), (3., calf))); d = np.where(t, _tab(y0, (.80, .70), (.90, .80), (.98, .45), (1.05, .25)), leg)
    inner = np.clip(-n0[:, 0] * np.sign(g['v'][G.src][:, 0]), 0, 1); d *= np.where(limb >= 3, 1 - .35 * inner * (s < .5), 1); d += np.where(~t, .35 * np.clip(-n0[:, 2], 0, 1) * _tab(s, (.7, 0), (.95, 1), (1.2, 1), (1.4, .3)), 0); G.d = d * loose * K; G.v = G.v + n0 * G.d[:, None]
    fix = np.zeros(len(G.v), bool); fix[ring_ids(G, w)] = True
    for l in ends: fix[ring_ids(G, l)] = bottom != 'straight'
    x0 = g['v'][G.src][:, 0]; A = lap(G.q, len(G.v))
    for i in range(smooth):
        x = A @ G.v; G.v[~fix] += .55 * (x - G.v)[~fix]; G.v = push_out(G.v, who, np.maximum(G.d * .6, .0035 * K))
        for sg, l in ((1, 3), (-1, 4)): m = (limb == l) & (y0 < .80); G.v[m, 0] = sg * np.maximum(G.v[m, 0] * sg, .004 * K)
    if bottom == 'tuck' or bottom == 'band':      # cloth hangs over the top edge of the boot
        for sd, l in zip(S2, ends):
            m = (limb == (3 if sd == 'l' else 4)); b = np.exp(-((s - ((tb if bottom == 'tuck' else e) - .10)) / .10) ** 2) * m; G.v[:, 1] -= .012 * K * b
    c = G.v[G.q].mean(1); cx = c[:, 0]; aq = np.arctan2(np.sin(a)[G.q].mean(1), np.cos(a)[G.q].mean(1)); G.lab[:] = np.where(np.abs(aq) < np.pi / 2, 'front', 'back'); G.lab = np.array([f'{x}_{"l" if k > 0 else "r"}' for x, k in zip(G.lab, cx)], dtype='<U12')
    i = ring_ids(G, w); hem(G, i, (0, -1, 0), .003, .02); G.loops['waist'] = i; G.pin[i] = 1
    for sd, l in zip(S2, ends):
        i = ring_ids(G, l); G.loops[f'end_{sd}'] = i; hem(G, i, (0, 1, 0), .004, .02)
        if bottom != 'straight': G.pin[i] = 1
    if bottom == 'tuck': m = (_params_all(G)[:, 0] >= 3) & (G.par[:, 1] > tb - .012); G.v[m] = pull_in(G.v[m], who, .0030 * K)
    if bottom == 'tuck': G.pin[(G.par[:, 0] >= 3) & (G.par[:, 1] > tb + .03)] = 1
    G.bottom = bottom; G.tucked = tb - .012 if bottom == 'tuck' else 9.; G.quilt = quilt; G.puff = puff; _finish(G, who); return G

# ------------------------------------------------------------------ boots, shoes
def boots(who, height=.17, d=.0075, sole=.024, heel=.010, shaft=1., smooth=22, lab='boot'):
    """boot or shoe: height of the shaft above the ground (.17 ankle boot, .10 shoe, .30 high boot), sole = thickness, heel = extra step under the heel"""
    g = grid(); p = people.get(who); r = g['rings']; K = p.rig.height / 1.68; G = None; parts = []
    for sd, sg in (('l', 1), ('r', -1)):
        L = r[f'leg_{sd}']; hs = np.array([g['v'][l].mean(0)[1] for l in L]); flat = [l for l in _foot_loops() if np.sign(g['v'][l].mean(0)[0]) == sg][0]; up = [l for l, h in zip(L, hs) if h > .09]; e = up[int(np.argmin(np.abs(np.array([g['v'][l].mean(0)[1] for l in up]) - height)))]
        H = _start(who, flood(face_near((.187 * sg, .070, .05)), [e, flat])); limb, s, a = H.par.T; n0 = _surface(who)[3][H.src]; i = ring_ids(H, flat); j = ring_ids(H, e); sh = np.clip((H.v[:, 1] / K - .115) / .03, 0, 1); H.v += n0 * (d * K * (1 + .45 * sh))[:, None]; fix = np.zeros(len(H.v), bool); fix[j] = True; zt = (H.v[:, 2] - H.v[i].mean(0)[2]) / K; H.v[:, 1] += np.clip(n0[:, 1], 0, 1) * .013 * K * np.clip((zt - .055) / .04, 0, 1); H.v[:, 2] += .006 * K * np.clip((zt - .09) / .03, 0, 1); A = lap(H.q, len(H.v)); base = sole * K; H.v[i, 1] = base; x0 = H.v.copy()
        c = H.v[i].mean(0); toe = H.v[:, 2] > c[2] + .055 * K
        for it in range(smooth): x = A @ H.v; k = np.where(toe, .55, .35)[:, None]; H.v += np.where(fix[:, None], 0, k * (x - H.v)); H.v = push_out(H.v, who, .0068 * K); H.v[i, 1] = base; lowr = (H.v[:, 1] > base) & (H.v[:, 1] < base + .030 * K) & ~fix; ro = (H.v - H.v[i].mean(0)) * [1, 0, 1]; H.v[lowr] += (unit(ro) * .0016 * K)[lowr]
        # sole: outline from the smoothed ring, widened, straight down, heel step
        P = H.v[i].copy(); o = P - P.mean(0); w = unit(o * [1, 0, 1]); z = (P[:, 2] - P[:, 2].min()) / np.ptp(P[:, 2]); st = heel * K * (z < .36); out = P + w * .0030 * K; ids = add_rows(H, i, [(out, None), (out * [1, 0, 1] + [0, .001, 0], None)], 'sole'); low = ids[-1]; n = len(low)
        # bottom: strip between the two sides
        rot = int(np.argmin(H.v[low][:, 2])); lp = low[rot:] + low[:rot]; f = [[lp[k], lp[k + 1], lp[n - 1 - k], lp[(n - k) % n]] for k in range(n // 2)]; f = [x if len(set(x)) == 4 else [y for y in dict.fromkeys(x)] for x in f]; f = [x if len(x) == 4 else x + x[-1:] for x in f if len(x) > 2]; H.q = np.r_[H.q, np.array(f, np.int32)]; H.lab = np.r_[H.lab[:], ['sole'] * len(f)].astype('<U12'); H.lab[H.lab == 'x'] = lab
        H.pin[:] = 1; k = np.where(H.lab == 'sole')[0]; q_ = H.q[k]; nn = np.cross(H.v[q_[:, 2]] - H.v[q_[:, 0]], H.v[q_[:, 3]] - H.v[q_[:, 1]]); cc = H.v[q_].mean(1); bad = ((cc - [P[:, 0].mean(), .05, P[:, 2].mean()]) * nn * [1, 1, 1]).sum(1) < 0; bad[:len(i)] = nn[:len(i), 1] < 0; H.q[k[bad]] = q_[bad][:, ::-1]      # the first ring is the ledge on top of the sole
        H.v = push_out(H.v, who, np.where(H.v[:, 1] > .10 * K, .0085, .0068) * K); H.v[i, 1] = base; lb = list(j); hem(H, lb, (0, -1, 0), .004, .02); H.loops = {f'top_{sd}': lb, f'sole_{sd}': i}; parts.append(H)
    G = join(parts); G.kind = 'boots'; G.quilt = 0; G.puff = 0; G.covers |= _tv() & (_param()['limb'] >= 3) & (g['v'][:, 1] < height - .01); _finish(G, who); return G
def _foot_loops():
    g = grid()
    if 'foot' not in g:
        v = g['v']; L = []; seen = set()
        for a, b in list(g['ef']):
            if v[a, 1] > .06 or v[b, 1] > .06: continue
            l = [a, b]
            while len(l) < 40:
                x, y = l[-2], l[-1]; n = [c for c in g['nb'][y] if c != x and not set(g['ef'][g['K'](y, c)]) & set(g['ef'][g['K'](x, y)])] if len(g['nb'][y]) == 4 else []
                if len(n) != 1 or n[0] == l[0]: break
                l.append(n[0])
            if len(l) == 26 and len(n) == 1 and n[0] == l[0] and np.ptp(v[l], 0)[2] > .2 and tuple(sorted(l)) not in seen: seen.add(tuple(sorted(l))); L.append(l)
        g['foot'] = L
    return g['foot']
def join(P):
    G = P[0].copy()
    for H in P[1:]:
        o = len(G.v); G.q = np.r_[G.q, H.q + o]; G.loops.update({k: [x + o for x in l] for k, l in H.loops.items()}); G.covers |= H.covers
        for k in ('v', 'W', 'src', 'lab', 'pin', 'd', 'par'): setattr(G, k, np.concatenate([getattr(G, k), getattr(H, k)]))
    return G

# ------------------------------------------------------------------ finer mesh (Catmull-Clark) that keeps weights, panels and UV corners
def subdivide(G, smooth=True):
    """every quad -> 4. The old vertices keep their numbers. UV corners (G.uv (m,4,2)) are split linearly"""
    H = G.copy(); q = G.q; n = len(G.v); m = len(q); E = np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]); S = np.sort(E, 1); u, inv = np.unique(S, axis=0, return_inverse=True); inv = inv.ravel().reshape(4, m).T; ne = len(u); deg = u[:, 0] == u[:, 1]; fe = np.zeros(ne, int); np.add.at(fe, inv.ravel(), 1)
    def lin(x): return np.concatenate([x, (x[u[:, 0]] + x[u[:, 1]]) / 2, x[q].mean(1)])
    H.W = lin(G.W); H.pin = lin(G.pin); H.d = lin(G.d); H.par = np.concatenate([G.par, G.par[u[:, 0]], G.par[q[:, 0]]]); H.src = np.r_[G.src, -np.ones(ne + m, int)]; v = lin(G.v)
    if smooth:
        fc = G.v[q].mean(1); mid = v[n:n + ne]; es = np.zeros((ne, 3)); np.add.at(es, inv.ravel(), np.repeat(fc, 4, 0)); inn = fe == 2; ep = mid.copy(); ep[inn] = (G.v[u[inn, 0]] + G.v[u[inn, 1]] + es[inn]) / 4; F = np.zeros((n, 3)); nf = np.zeros(n); np.add.at(F, q.ravel(), np.repeat(fc, 4, 0)); np.add.at(nf, q.ravel(), 1); M = np.zeros((n, 3)); ev = np.zeros(n); g_ = ~deg
        for k in (0, 1): np.add.at(M, u[g_, k], mid[g_]); np.add.at(ev, u[g_, k], 1)
        b = np.zeros(n, bool); bb = (fe == 1) & g_; b[u[bb].ravel()] = True; nv = np.maximum(ev, 1)[:, None]; P = (F / np.maximum(nf, 1)[:, None] + 2 * M / nv + (nv - 3) * G.v) / nv; B_ = np.zeros((n, 3)); bc = np.zeros(n)
        for k in (0, 1): np.add.at(B_, u[bb, k], mid[bb]); np.add.at(bc, u[bb, k], 1)
        P[b] = (B_[b] / np.maximum(bc[b], 1)[:, None] + G.v[b]) / 2; v[:n] = P; v[n:n + ne] = ep
    H.v = v; c = n + ne + np.arange(m); e = n + inv; H.q = np.stack([np.stack([q[:, k], e[:, k], c, e[:, (k - 1) % 4]], 1) for k in range(4)], 1).reshape(-1, 4).astype(np.int32); H.lab = np.repeat(G.lab, 4)
    if getattr(G, 'uv', None) is not None:
        U = G.uv; mu = (U + np.roll(U, -1, 1)) / 2; cu = U.mean(1); H.uv = np.stack([np.stack([U[:, k], mu[:, k], cu, mu[:, (k - 1) % 4]], 1) for k in range(4)], 1).reshape(-1, 4, 2)
    return H

# ------------------------------------------------------------------ seams, UV map (as-rigid-as-possible flattening of every panel)
def _wedges(q, S):
    """corner ids after cutting the edges S -> (m,4) wedge numbers, wedge -> vertex, island of every quad"""
    m = len(q); par = list(range(4 * m)); fp = list(range(m))
    def find(p, x):
        while p[x] != x: p[x] = p[p[x]]; x = p[x]
        return x
    e = {}
    for i, f in enumerate(q.tolist()):
        for k in range(4):
            for j in range(k): 
                if f[j] == f[k]: par[find(par, 4*i+k)] = find(par, 4*i+j)
            a, b = f[k], f[(k + 1) % 4]
            if a != b: e.setdefault((min(a, b), max(a, b)), []).append((i, k))
    for ab, x in e.items():
        if ab in S or len(x) != 2: continue
        (i, k), (j, l) = x; fp[find(fp, i)] = find(fp, j)
        for c in ab: ci = 4*i + (k if q[i][k] == c else (k+1) % 4); cj = 4*j + (l if q[j][l] == c else (l+1) % 4); par[find(par, ci)] = find(par, cj)
    r = np.array([find(par, x) for x in range(4 * m)]); u, inv = np.unique(r, return_inverse=True); vv = np.zeros(len(u), int); vv[inv] = q.ravel(); isl = np.unique([find(fp, i) for i in range(m)], return_inverse=True)[1]; return inv.reshape(m, 4), vv, isl
def flatten(P, T, it=12, U0=None, scale=None, weight=None):
    """vertices (n,3), triangles -> (n,2) with as little stretching as possible: conformal start (or U0), then as-rigid-as-possible steps. scale = wanted enlargement per triangle, weight = importance per triangle"""
    import scipy.sparse.linalg as sl
    n, m = len(P), len(T); e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; x = unit(e1); z = unit(np.cross(e1, e2)); y = np.cross(z, x); L = np.zeros((m, 3, 2)); L[:, 1, 0] = np.linalg.norm(e1, axis=1); L[:, 2, 0] = (e2 * x).sum(1); L[:, 2, 1] = np.maximum((e2 * y).sum(1), 1e-7); L = L if scale is None else L * np.asarray(scale)[:, None, None]; A = np.sqrt(np.maximum(L[:, 1, 0] * L[:, 2, 1], 1e-14))
    W = [(L[:, (k + 2) % 3] - L[:, (k + 1) % 3]) / A[:, None] for k in range(3)]; r = np.arange(m); I, J, V = [], [], []
    for k in range(3): c = T[:, k]; a, b = W[k][:, 0], W[k][:, 1]; I += [r, r, r + m, r + m]; J += [c, c + n, c, c + n]; V += [a, -b, b, a]
    M = sp.coo_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (2 * m, 2 * n)).tocsc(); i0 = int(np.argmax(np.linalg.norm(P - P.mean(0), axis=1))); i1 = int(np.argmax(np.linalg.norm(P - P[i0], axis=1))); pin = np.array([i0, i1, i0 + n, i1 + n]); pv = np.array([0, np.linalg.norm(P[i0] - P[i1]), 0, 0]); fr = np.setdiff1d(np.arange(2 * n), pin); F = M[:, fr]; b = -M[:, pin] @ pv; u = np.zeros(2 * n); u[pin] = pv; u[fr] = sl.spsolve((F.T @ F + 1e-12 * sp.eye(len(fr))).tocsc(), F.T @ b); U = np.stack([u[:n], u[n:]], 1)
    if U0 is not None: a2 = lambda X: np.abs((X[T[:, 1], 0] - X[T[:, 0], 0]) * (X[T[:, 2], 1] - X[T[:, 0], 1]) - (X[T[:, 2], 0] - X[T[:, 0], 0]) * (X[T[:, 1], 1] - X[T[:, 0], 1])).sum(); U = U0 * np.sqrt((L[:, 1, 0] * L[:, 2, 1]).sum() / a2(U0))
    cot = np.zeros((m, 3)); 
    for k in range(3): a, b_ = L[:, (k + 1) % 3] - L[:, k], L[:, (k + 2) % 3] - L[:, k]; cot[:, k] = np.clip((a * b_).sum(1) / np.maximum(np.abs(a[:, 0] * b_[:, 1] - a[:, 1] * b_[:, 0]), 1e-12), .02, 20) * (1 if weight is None else np.asarray(weight))      # weight of the edge opposite to corner k
    I, J, V = [], [], []
    for k in range(3): a, b_, c = T[:, (k + 1) % 3], T[:, (k + 2) % 3], cot[:, k]; I += [a, b_, a, b_]; J += [b_, a, a, b_]; V += [-c, -c, c, c]
    K_ = sp.coo_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (n, n)).tocsc() + sp.coo_matrix(([1.], ([0], [0])), (n, n)); lu = sl.splu(K_.tocsc())
    for _ in range(it):
        S = np.zeros((m, 2, 2))
        for k in range(3): a, b_ = (k + 1) % 3, (k + 2) % 3; S += cot[:, k, None, None] * np.einsum('mi,mj->mij', U[T[:, a]] - U[T[:, b_]], L[:, a] - L[:, b_])
        th = np.arctan2(S[:, 1, 0] - S[:, 0, 1], S[:, 0, 0] + S[:, 1, 1]); c, s = np.cos(th), np.sin(th); Rm = np.stack([np.stack([c, -s], -1), np.stack([s, c], -1)], 1); B = np.zeros((n, 2))
        for k in range(3): a, b_ = (k + 1) % 3, (k + 2) % 3; d = cot[:, k, None] * np.einsum('mij,mj->mi', Rm, L[:, a] - L[:, b_]); np.add.at(B, T[:, a], d); np.add.at(B, T[:, b_], -d)
        U = np.stack([lu.solve(B[:, 0]), lu.solve(B[:, 1])], 1)
    return U
_uvc = {}
def sew(G, margin=.012, small=None):
    """UV map G.uv (m,4,2): one island per panel, hardly any stretching, up on the garment = up in the texture, the same scale everywhere (linings and soles smaller). G.uvscale = texture units per metre.
    The layout is cached per pattern (same faces and panels), so all bodies share it"""
    import hashlib, os
    key = hashlib.md5(G.q.tobytes() + '|'.join(G.lab.tolist()).encode() + repr((margin, small)).encode()).hexdigest()[:14]; f = mh.CACHE + f'/uv_{G.kind}_{key}.npz'
    if key not in _uvc:
        if not os.path.exists(f):
            S = seams(G); w, vv, isl = _wedges(G.q, S); U = np.zeros((len(vv), 2)); up = _updir(G); size = {'hem': .30, 'sole': .5, **(small or {})}; boxes = []; members = []
            for k in range(isl.max() + 1):
                fs = np.where(isl == k)[0]; q = w[fs]; ids, inv = np.unique(q, return_inverse=True); q = inv.reshape(-1, 4); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; P = G.v[vv[ids]]; u = flatten(P, T); J = np.zeros(2)
                a, b = P[q[:, 2]] - P[q[:, 0]], P[q[:, 3]] - P[q[:, 1]]; ua, ub = u[q[:, 2]] - u[q[:, 0]], u[q[:, 3]] - u[q[:, 1]]; d = up[fs]; aa, bb, ab = (a * a).sum(1), (b * b).sum(1), (a * b).sum(1); da, db = (a * d).sum(1), (b * d).sum(1); D = np.maximum(aa * bb - ab * ab, 1e-14); J = (((da * bb - db * ab) / D)[:, None] * ua + ((db * aa - da * ab) / D)[:, None] * ub).sum(0); th = np.arctan2(J[0], J[1]); c, s = np.cos(th), np.sin(th); u = u @ np.array([[c, s], [-s, c]]) * size.get(str(G.lab[fs[0]]), 1.); u -= u.min(0); boxes.append(np.ptp(u, 0)); members.append((ids, u))
            pos, W, H = _shelf(boxes, margin); s = 1 / max(W, H)
            for (ids, u), p in zip(members, pos): U[ids] = (u + p) * s
            np.savez_compressed(f, w=w, U=U, s=s)
        z = np.load(f); _uvc[key] = (z['w'], z['U'], float(z['s']))
    w, U, s = _uvc[key]; G.uv = U[w]; G.uvscale = s; return G

# ------------------------------------------------------------------ draping
_sdf = {}
def relief(Gs, skip=('ribbon', 'hem'), h=.0025):
    """height map z(x, y) of the front of draped garments (the outermost surface, a little widened and smoothed) -> function(x, y)"""
    from scipy.ndimage import maximum_filter, gaussian_filter, map_coordinates, distance_transform_edt
    P = np.concatenate([g.v[g.q[~np.isin(g.lab, skip)]] for g in Gs]); n = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); P = P[n[:, 2] > 0]; a = np.linspace(0, 1, 6); u, v = [x.ravel() for x in np.meshgrid(a, a)]; w = np.stack([(1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v]); Q = np.einsum('qkc,ks->qsc', P, w).reshape(-1, 3); o = Q[:, :2].min(0) - .02; S = np.ceil((Q[:, :2].max(0) + .02 - o) / h).astype(int) + 1; Z = np.full(S, -9.); c = np.round((Q[:, :2] - o) / h).astype(int); np.maximum.at(Z, (c[:, 0], c[:, 1]), Q[:, 2])
    e = Z < -8; d, k = distance_transform_edt(e, return_indices=True); Z = Z[k[0], k[1]]; Z = gaussian_filter(maximum_filter(Z, 7), 2.); return lambda x, y: map_coordinates(Z, [(np.atleast_1d(x) - o[0]) / h, (np.atleast_1d(y) - o[1]) / h], order=1, mode='nearest')
def lay(S, before, Gs, lab='ribbon'):
    """S = garment with flat bands (label lab) on its front: hangs the bands on the draped garments Gs. They hang straight down from the highest place above them and do not follow the folds; the distance that every point had from the undraped garments `before` stays"""
    v = np.unique(S.q[S.lab == lab]); a, b = relief(before), relief(Gs); x, y = S.v[v, 0], S.v[v, 1]; h = S.v[v, 2] - a(x, y); q = S.q[S.lab == lab]; par = {int(i): int(i) for i in v}
    def f(i):
        while par[i] != i: i = par[i]
        return i
    for r in q.tolist():
        for k in range(3): par[f(r[k])] = f(r[k + 1])
    band = np.array([f(int(i)) for i in v]); K = S.k
    for g in np.unique(band):
        m = band == g; X, Y = x[m], y[m]
        if np.ptp(X) > np.ptp(Y): S.v[v[m], 2] = b(X, Y).max() - .002 * K + h[m]; continue      # the bow
        ys = np.linspace(Y.max(), Y.min(), 60); z = []
        for p in ys: w = np.argsort(np.abs(Y - p))[:8]; u = np.linspace(X[w].min(), X[w].max(), 5); z.append(b(u, np.full(5, p)).max())
        z = np.maximum.accumulate(z); z = np.convolve(np.r_[np.full(6, z[0]), z, np.full(6, z[-1])], np.hanning(15)[1:-1] / np.hanning(15).sum(), 'valid'); S.v[v[m], 2] = np.interp(-Y, -ys, z) + h[m]
    return S
def front_z(G, x, y, lift=.004):
    """z of the front of a garment at x, y (metres of the 1.68 m body), a little lifted"""
    n = G.normals(); f = np.where(n[:, 2] > .2)[0]; P = G.v[f] / G.k; d = np.hypot(P[:, 0] - x, P[:, 1] - y); i = np.argsort(d)[:5]; w = 1 / (d[i] + .004); return float((P[i, 2] * w).sum() / w.sum()) + lift
def body_grid(who, over=(), h=.009):
    """signed distance to the skin (and to the garments worn below) on a grid"""
    p = people.get(who); key = (who, h, tuple(hash(o.v.tobytes()) for o in over))
    if key not in _sdf:
        t, P, N, _ = _surface(who); pts, nr, off = [P], [N], [np.zeros(len(P))]
        for o in over: c = o.v[o.q].mean(1); no = o.normals(); vis = o.lab != 'hem'; u = np.unique(o.q[vis]); mid = [(o.v[o.q[vis][:, k]] + o.v[o.q[vis][:, (k + 1) % 4]]) / 2 for k in (0, 1)]; mn = [unit(no[o.q[vis][:, k]] + no[o.q[vis][:, (k + 1) % 4]]) for k in (0, 1)]; pts.append(np.concatenate([o.v[u], c[vis], *mid])); nr.append(np.concatenate([no[u], unit(no[o.q].mean(1))[vis], *mn])); off.append(np.full(len(pts[-1]), .0015))
        q = mh.faces('body'); r = people.region(); A = np.concatenate(pts); lo, hi = P.min(0) - .10, P.max(0) + .10; n = np.ceil((hi - lo) / h).astype(int) + 1; X = np.stack(np.meshgrid(*[lo[k] + h * np.arange(n[k]) for k in (2, 1, 0)], indexing='ij'), -1)[..., ::-1].reshape(-1, 3); D = np.full(len(X), .08, np.float32)
        for a, b, o in zip(pts, nr, off):
            tr = cKDTree(a); d, i = tr.query(X, k=4, distance_upper_bound=.085); m = np.isfinite(d[:, 0]); d, i = d[m], i[m]; ok = np.isfinite(d); i = np.where(ok, i, i[:, :1]); w = np.where(ok, 1 / (d + 2e-3) ** 2, 0); w /= w.sum(1, keepdims=True); s = (((X[m][:, None] - a[i]) * b[i]).sum(-1) * w).sum(1) - (o[i] * w).sum(1); far = d[:, 0] > .03; s = np.where(far, np.sign(s) * d[:, 0], s)
            if a is not P: tan = np.sqrt(np.maximum((np.linalg.norm(X[m] - a[i[:, 0]], axis=1) ** 2 - ((X[m] - a[i[:, 0]]) * b[i[:, 0]]).sum(1) ** 2), 0)); s = np.where(tan > .017, .08, np.maximum(s, -.03))      # a garment is an open surface: beyond its edge it does nothing
            D[m] = np.minimum(D[m], s)
        _sdf[key] = (n, lo, h, D.astype(np.float32))
    return _sdf[key]
def _solve(H, H0, over, slack, ex, frames, sub, bend, stretch, thick, gravity, mu, hold, seed, damp):
    """one run of the C solver. H = start positions, H0 = the cut (rest lengths come from it)"""
    import ctypes, os, subprocess
    so = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'libsim.so'); src = so.replace('libsim.so', 'sim.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', so, src, '-lm'])
    L = ctypes.CDLL(so); n = len(H.v); q = H.q; E = np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]); E = np.unique(np.sort(E[E[:, 0] != E[:, 1]], 1), axis=0); D = np.concatenate([q[:, [0, 2]], q[:, [1, 3]]]); D = D[D[:, 0] != D[:, 1]]; B = []; adj = [[] for _ in range(n)]; P = H0.v
    for a, b in E.tolist(): adj[a].append(b); adj[b].append(a)
    for c in range(n):      # bending: the vertices two steps apart along the threads
        a = adj[c]
        if len(a) != 4: continue
        d = unit(P[a] - P[c]); g_ = d @ d.T; j = int(np.argmin(g_[0])); o = [k for k in (1, 2, 3) if k != j]; B += [(a[0], a[j]), (a[o[0]], a[o[1]])]
    B = np.array(B); up = _limb_axis(H0); av = lambda e: unit(up[e[:, 0]] + up[e[:, 1]]); le = lambda e: np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1)
    def sl(e): d = unit(P[e[:, 0]] - P[e[:, 1]]); c = (d * av(e)).sum(1) ** 2; x = (ex[e[:, 0]] + ex[e[:, 1]]) / 2; return 1 + (slack[0] * (1 - c) + slack[1] * c) * x
    e = np.concatenate([E, D, B]); lab = np.r_[np.zeros(len(E), int), np.ones(len(D), int), np.full(len(B), 2)]; rest = le(e) * sl(e); rest[lab == 2] *= .99; h0 = np.median(le(E)); comp = np.choose(lab, [2e-7 / stretch, 3e-6 / stretch, 4e-6 / bend * (h0 / .014)]); low = np.choose(lab, [.25, .2, 1.]); r = np.random.default_rng(seed); o = r.permutation(len(e)); e, rest, comp, low = e[o], rest[o], comp[o], low[o]
    gn, lo, h, D_ = body_grid(H.who, over); w = np.where(H.pin > .5, 0., 1.); x = np.ascontiguousarray(H.v + r.normal(0, .0003, H.v.shape) * w[:, None], np.float64).copy(); tg = np.ascontiguousarray(H0.v, np.float64).copy(); tw = np.full(n, float(hold)); p = lambda a, c: a.ctypes.data_as(ctypes.POINTER(c)); d_ = ctypes.c_double; e = np.ascontiguousarray(e, np.int32); lo = np.ascontiguousarray(lo, np.float64); rest, comp, low = [np.ascontiguousarray(k) for k in (rest, comp, low)]
    L.drape(n, p(x, d_), p(w, d_), len(e), p(e, ctypes.c_int), p(rest, d_), p(comp, d_), p(low, d_), int(gn[0]), int(gn[1]), int(gn[2]), p(lo, d_), d_(h), p(D_, ctypes.c_float), d_(.0022 * H.k), d_(mu), d_(gravity), int(frames), int(sub), d_(damp), d_(thick * H.k), p(tg, d_), p(tw, d_), ctypes.c_uint(seed)); return x
def _limb_axis(G):
    """per vertex: the direction along the limb (sleeves, legs) or up (body)"""
    par = _params_all(G); R = people.get(G.who).rig; o = np.tile([0, 1., 0], (len(G.v), 1)); l, s = par[:, 0], par[:, 1]
    for k, (a, b, c) in {1: ('upperarm_l', 'lowerarm_l', 'hand_l'), 2: ('upperarm_r', 'lowerarm_r', 'hand_r'), 3: ('thigh_l', 'calf_l', 'foot_l'), 4: ('thigh_r', 'calf_r', 'foot_r')}.items(): A, B, C = [R.P[IDX[x]] for x in (a, b, c)]; m = l == k; o[m] = np.where((s[m] < 1)[:, None], unit(A - B), unit(B - C))
    return o
def folds(G):
    """where a worn uniform wrinkles: more at elbows, knees, crotch and above the belt or the boots, calm on chest, shoulders, thighs and shins"""
    l, s, _ = _params_all(G).T; s0 = s; arm = _tab(s, (-.2, .5), (.15, .75), (.45, .45), (.85, 1.25), (1.15, 1.25), (1.45, .65), (1.75, 1.2), (2., .8)); leg = _tab(s, (-.1, .9), (.1, .95), (.38, .45), (.72, .7), (.95, 1.35), (1.2, 1.15), (1.45, .55), (1.68, 1.1), (1.85, 1.35)); bod = _tab(s, (.70, .35), (.90, .5), (1.0, .6), (1.05, 1.25), (1.14, .95), (1.25, .5), (1.36, .35), (1.45, .25)); return np.where(l == 0, bod, np.where(l < 3, arm, leg))
def drape(G, over=(), slack=(.03, .13), extra=folds, frames=(45, 0), sub=12, bend=4., stretch=1., thick=.006, gravity=5., mu=.6, hold=.6, damp=4., seed=0, polish=1, cache=True, verbose=True):
    """real folds in seconds. The cloth is cut larger than its shape: slack = (round the body, along the limb), 0.05 = 5 %; it buckles, falls and lies on the body. over = garments worn below.
    extra = function(garment) -> factor on the slack per vertex; hold = how strongly the shape is kept; bend = stiffness of the cloth (large = wide folds).
    Returns (light garment that follows the folds roughly, fine garment with the folds: 16 x the quads)"""
    import hashlib, os, time
    H1 = subdivide(G); H2 = subdivide(H1); fac = lambda H: np.ones(len(H.v)) if extra is None else np.asarray(extra(H), float); key = hashlib.md5(b''.join([G.v.round(5).tobytes(), G.q.tobytes(), G.pin.tobytes(), fac(H1).tobytes(), *[o.v.round(5).tobytes() for o in over], repr((G.who, slack, frames, sub, bend, stretch, thick, gravity, mu, hold, damp, seed, polish, 9)).encode()])).hexdigest()[:14]; f = mh.CACHE + f'/drape_{G.kind}_{key}.npy'; J = G.copy(); H = H2.copy()
    if cache and os.path.exists(f): H.v = np.load(f).astype(float)
    else:
        t0 = time.time(); A1 = H1.copy(); A1.v = _solve(H1, H1, over, slack, fac(H1), frames[0], sub, bend, stretch, thick * 1.4, gravity, mu, hold, seed, damp); S = subdivide(A1); S.v = _solve(S, H2, over, slack, fac(H2), frames[1], sub + 4, bend, stretch, thick, gravity, mu, hold, seed, damp * 2) if frames[1] else S.v; A = lap(S.q, len(S.v)); x = S.v; fr = (H2.pin < .5)[:, None]
        for _ in range(polish): x = x + .55 * (A @ x - x) * fr; x = x - .5 * (A @ x - x) * fr
        H.v = x
        if verbose: print(f'drape {G.kind}: {len(x)} points, {time.time() - t0:.1f} s, moved up to {np.linalg.norm(x - H2.v, axis=1).max() * 100:.1f} cm', flush=True)
        np.save(f, x.astype(np.float32))
    A = lap(H.q, len(H.v)); x = H.v.copy()
    for _ in range(6): x = x + .5 * (A @ x - x)
    J.v = x[:len(G.v)].copy(); return J, H

def seams(G):
    """edges (a, b) where the cloth is cut open: borders of the panels and one line along the under side of every tube"""
    q = G.q; e = {}
    for i, f in enumerate(q.tolist()):
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]
            if a != b: e.setdefault((min(a, b), max(a, b)), []).append(i)
    S = {k for k, x in e.items() if len(x) == 2 and G.lab[x[0]] != G.lab[x[1]]}
    # tubes and rings: cut where the angle round the axis jumps
    for lab in np.unique(G.lab):
        if not (lab.startswith(('sleeve', 'cuff', 'collar', 'hem', 'boot', 'sole'))): continue
        f = np.where(G.lab == lab)[0]
        for comp in _comps(q[f]):
            c = q[f[comp]]; vs = np.unique(c); P = G.v[vs]; C = P.mean(0); w, U = np.linalg.eigh(np.cov((P - C).T)); s = lab[-1]; R = people.get(G.who).rig
            if lab.startswith(('sleeve', 'cuff')): A, B_, D = [R.P[IDX[f'{x}_{s}']] for x in ('upperarm', 'lowerarm', 'hand')]; t = np.clip(((P - A) @ (B_ - A)) / ((B_ - A) @ (B_ - A)), -1, 9); ax = np.where(((P - B_) @ (D - B_) > 0)[:, None], D - B_, B_ - A); o = np.where(((P - B_) @ (D - B_) > 0)[:, None], B_ + (D - B_) * (((P - B_) @ (D - B_)) / ((D - B_) @ (D - B_)))[:, None], A + (B_ - A) * t[:, None]); ref = np.array([0, -1., 0])
            elif lab.startswith('boot') or lab.startswith('sole'): ax = np.tile([0, 1., 0], (len(P), 1)); o = np.c_[np.full(len(P), C[0]), P[:, 1], np.full(len(P), C[2] - .05 if lab[0] == 'b' else C[2])]; ref = np.array([0, 0, -1.])
            else: ax = np.tile(U[:, 0] if lab == 'collar' or np.ptp(P[:, 1]) > .03 else [0, 1., 0], (len(P), 1)); o = np.tile(C, (len(P), 1)); ref = np.array([0, 0, -1.])
            ax = unit(ax); r = P - o; r -= ax * (r * ax).sum(1, keepdims=True); f0 = unit(ref - ax * (ax @ ref)[:, None]); l0 = np.cross(ax, f0); an = np.arctan2((r * l0).sum(1), (r * f0).sum(1)); an = dict(zip(vs.tolist(), an))      # 0 = under side: cut the edges that cross 0 -> take the edge chain nearest to 0
            near = _chain(c, an); S |= near
    return S
def _comps(q):
    """connected pieces of a set of quads -> list of face index arrays"""
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
    u, inv = np.unique(q, return_inverse=True); inv = inv.reshape(q.shape); n = len(u); m = len(q); A = sp.coo_matrix((np.ones(m * 4), (np.repeat(np.arange(m), 4), inv.ravel())), (m, n)).tocsr(); k, l = connected_components(A @ A.T, False); return [np.where(l == i)[0] for i in range(k)]
def _chain(q, an):
    """cheapest path of edges from one border of a tube to the other, staying close to angle 0"""
    import heapq
    e = {}
    for f in q.tolist():
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]
            if a != b: e[(min(a, b), max(a, b))] = e.get((min(a, b), max(a, b)), 0) + 1
    nb = {}
    for (a, b), c in e.items(): nb.setdefault(a, []).append((b, c)); nb.setdefault(b, []).append((a, c))
    bd = {}
    for (a, b), c in e.items():
        if c == 1: bd.setdefault(a, []).append(b); bd.setdefault(b, []).append(a)
    lp = {}; k = 0
    for s in bd:
        if s in lp: continue
        st = [s]; lp[s] = k
        while st:
            for y in bd[st.pop()]:
                if y not in lp: lp[y] = k; st.append(y)
        k += 1
    if k < 2: return set()
    st = min((x for x in lp if lp[x] == 0), key=lambda x: abs(an[x])); D = {st: 0.}; Q = [(0., st)]; pr = {}
    while Q:
        d, x = heapq.heappop(Q)
        if d > D[x]: continue
        if lp.get(x, 0) not in (0,) and x in lp: break
        for y, c in nb[x]:
            if c == 1: continue
            z = d + .05 + abs(an[y])
            if z < D.get(y, 1e9): D[y] = z; pr[y] = x; heapq.heappush(Q, (z, y))
    else: return set()
    o = set()
    while x in pr: o.add((min(x, pr[x]), max(x, pr[x]))); x = pr[x]
    return o
def _updir(G):
    """the direction that shall point up in the texture, per quad (sleeves: towards the shoulder)"""
    o = np.tile([0, 1., 0], (len(G.q), 1)); R = people.get(G.who).rig
    for s in S2:
        for n in ('sleeve', 'cuff'): m = G.lab == f'{n}_{s}'; o[m] = unit(R.P[IDX[f'upperarm_{s}']] - R.P[IDX[f'hand_{s}']])
    m = G.lab == 'sole'; o[m] = (0, .2, 1); return o
def _shelf(sizes, m):
    """packs rectangles into a square: tries several widths and keeps the tightest"""
    o = sorted(range(len(sizes)), key=lambda i: -sizes[i][1]); best = None; A = sum(w * h for w, h in sizes); wmax = max(w for w, h in sizes)
    for W in np.linspace(max(wmax + 2 * m, np.sqrt(A) * .9), np.sqrt(A) * 1.9, 60):
        pos = [None] * len(sizes); free = [(m, m, W - m, 1e9)]; H = 0      # skyline: list of (x, y, x1)
        sky = [[0., W, m]]
        for i in o:
            w, h = sizes[i][0] + m, sizes[i][1] + m; b = None
            for k in range(len(sky)):
                x = sky[k][0]
                if x + w > W - m + 1e-9: break
                y = 0; j = k
                while j < len(sky) and sky[j][0] < x + w - 1e-9: y = max(y, sky[j][2]); j += 1
                if b is None or y + h < b[0] - 1e-9: b = (y + h, x, y)
            if b is None: break
            t, x, y = b; pos[i] = (x + m, y); H = max(H, t); new = []
            for a, b_, yy in sky:
                if b_ <= x + 1e-9 or a >= x + w - 1e-9: new.append([a, b_, yy]); continue
                if a < x: new.append([a, x, yy])
                if b_ > x + w: new.append([x + w, b_, yy])
            new.append([x, x + w, t]); sky = sorted(new)
        else:
            z = max(W, H + m)
            if best is None or z < best[0]: best = (z, pos, W, H + m)
    return [np.array(p) for p in best[1]], best[2], best[3]

# ------------------------------------------------------------------ body below the clothes, other bodies
def skin_left(who, level, garments, margin=.02, parts=('head', 'hands', 'body', 'feet'), tuck=.013, soft=None, uv='mh', deep=.055, worn=()):
    """the visible rest of the skin as a mesh dict like people.mesh: triangles below the garments are gone, margin = how far the skin continues below an edge, tuck = how deep the last hidden points are pushed in (long triangles of the coarse levels would come through the cloth), worn = the garment meshes of this level: what still sticks out of them is pushed under. All men get the same triangles"""
    me = people.get(who); p = people.get('man_kr') if me.skel == 'man' else me; K = p.rig.height / 1.68; cov = np.zeros(19158, bool)
    for g_ in garments: cov |= g_.covers
    ti = np.where(_tv())[0]; b = np.unique(mh.faces('body')); d, i = cKDTree(p.v[ti]).query(p.v[b]); r = people.region()[b]; c = cov[ti[i]] & (d < .055 * K) & (r != 2) & ((r != 1) | (d < .02 * K)); dn = cKDTree(p.v[b][~c]).query(p.v[b])[0]; hid = np.zeros(19158, bool); R_ = p.rig; edge = ((p.v[b][:, 1] > R_.P[IDX['neck_01'], 1] - .10 * K) & (np.abs(p.v[b][:, 0]) < .10 * K)) | (np.minimum(*[np.linalg.norm(p.v[b] - R_.P[IDX[f'hand_{s}']], axis=1) for s in S2]) < .13 * K); hid[b[c & (dn > np.where(edge, deep, margin) * K)]] = True      # one looks deep into collars and sleeves
    L = people.lod(level); tv = np.concatenate([L[x][0] for x in parts]); tt = np.concatenate([L[x][1] for x in parts]); k = ~hid[tv].all(1); p = me; K = p.rig.height / 1.68; n = people.smooth_normals(p.v, mh.faces('body')); v = p.v.copy(); soft = level != 'near' if soft is None else soft; v[b] -= n[b] * (tuck * K * (1 if level == 'near' else 1.4) * np.where(c, np.clip((dn / K - .006) / .016, 0, 1), 0))[:, None]
    if len(worn): u = np.unique(tv[k]); v[u] = _under(v[u], n[u], worn, {'near': .004, 'mid': .007, 'far': .012}[level] * K, K)
    return people.pack(tv[k], tt[k], v, p.W, people.soft_normals(who) if soft else n, people.skin_uv() if uv == 'skin' else None)
def _under(v, n, worn, gap, K, step=.006):
    """moves skin points that lie outside (or closer than gap below) the surface of the garments under it"""
    X, N = [], []
    for g in worn:
        t = g['tri']; a, b, c = (g['v'][t[:, i]] for i in range(3)); na, nb, nc = (g['n'][t[:, i]] for i in range(3)); fn = unit(np.cross(b - a, c - a)); m = np.ceil(np.maximum(np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1)), np.linalg.norm(c - b, axis=1)) / (step * K)).astype(int).clip(1, 12)
        for s in np.unique(m):
            q = m == s; g_ = [((i + 1 / 3) / s, (j + 1 / 3) / s) for i in range(s) for j in range(s - i)]
            for x, y in g_: X.append(a[q] + (b - a)[q] * x + (c - a)[q] * y); N.append(fn[q])
    X, N = np.concatenate(X), np.concatenate(N); T = cKDTree(X); v = v.copy()
    for _ in range(3):
        d, i = T.query(v, k=24, distance_upper_bound=.05 * K); ok = np.isfinite(d); i = np.where(ok, i, 0); e = v[:, None] - X[i]; h = (e * N[i]).sum(-1); lat = np.linalg.norm(e - h[..., None] * N[i], axis=-1); good = ok & ((N[i] * n[:, None]).sum(-1) > .25) & (lat < step * 1.1 * K) & (h > -gap) & (h < .014 * K); w = np.where(good, h, -9); j = w.argmax(1); r = np.arange(len(v)); m = good.any(1); v[m] -= (N[i[r, j]] * (h[r, j] + gap)[:, None])[m]
    return v
_rf = {}
def refit(m, who, frm='man_kr'):
    """a Garment or a mesh dict (v, n, ...) made for the body frm, moved onto the body who. Weights, faces and UVs stay the same"""
    if who == frm: return m
    if (frm, who) not in _rf: a, b = people.get(frm), people.get(who); i = np.unique(np.concatenate([mh.faces('helper-tights'), mh.faces('body')])); _rf[frm, who] = (cKDTree(a.v[i]), a.v[i], b.v[i], b.rig.height / a.rig.height)
    t, A, B, k = _rf[frm, who]; v = m.v if isinstance(m, Garment) else m['v']; d, i = t.query(v, k=10); w = 1 / (d + .012) ** 2; w /= w.sum(1, keepdims=True); x = (((v[:, None] - A[i]) * k + B[i]) * w[..., None]).sum(1)
    if isinstance(m, Garment): G = m.copy(); G.v = x; G.who = who; G.k = people.get(who).rig.height / 1.68; return G
    o = dict(m); o['v'] = x; return o

# ------------------------------------------------------------------ skirts (Korean chima, coats)
def skirt(who, top=1.03, bottom=.12, loose=.02, flare=.30, rows=16, over=(), kind='skirt', lab4=True):
    """a skirt hanging from the ring of the body at height top (1.03 waist, 1.22 below the arms for a Korean chima) down to bottom, flare = how much wider the lower edge is than the hips"""
    g = grid(); p = people.get(who); K = p.rig.height / 1.68; r = g['rings']['torso']; w = r[int(np.argmin([abs(g['v'][l].mean(0)[1] - top) for l in r]))]; pr = _param(); hs = np.unique(mh.faces('helper-skirt')); ts = cKDTree(g['v'][hs]); G = Garment(); G.who = who; G.k = K; G.kind = kind; ring = np.array(w); P0 = p.v[ring] + _surface(who)[3][ring] * .006 * K; c0 = P0.mean(0); an = np.arctan2(P0[:, 0] - c0[0], P0[:, 2] - c0[2]); hip = np.array([np.linalg.norm((p.v[l] - p.v[l].mean(0))[:, [0, 2]], axis=1).max() for l in r]).max()
    V, W, par = [P0], [p.W[ring]], [np.c_[pr['limb'][ring], pr['s'][ring], pr['a'][ring]]]; y0 = P0[:, 1].mean(); y1 = bottom * K; EX = [(o.v, o.normals(), .006 * K) for o in over]
    for j in range(1, rows + 1):
        u = (j / rows) ** .92; y = y0 + (y1 - y0) * u; ring_ = P0.copy(); ring_[:, 1] = P0[:, 1] * (1 - u) + y0 * u + (y - y0) * 1.; tr = np.clip((y0 - y) / (y0 - .90 * K), 0, 1) if y > .90 * K else 1.; rad = np.linalg.norm((P0 - c0)[:, [0, 2]], axis=1); want = rad * (1 - tr) + tr * (np.maximum(rad, hip * .93) + loose * K + flare * hip * np.clip((.90 * K - y) / (.90 * K - y1), 0, 1)); ring_[:, 0] = c0[0] + np.sin(an) * want; ring_[:, 2] = c0[2] * (1 - tr * .6) + np.cos(an) * want * .96; ring_ = push_out(ring_, who, .010 * K, extra=EX); V.append(ring_); q_ = ring_ / K; q_[:, 1] = np.maximum(q_[:, 1], g['v'][hs][:, 1].min()); _, ii = ts.query(q_); near = skin.lbs  # weights of the helper skirt, softened to the hips
        k_ = np.clip((1.0 - y / K) / .12, 0, 1); wb = p.W[hs[ii]]; W.append(wb * k_ + (1 - k_) * W[-1]); par.append(np.c_[np.zeros(36), np.full(36, y / K), an])
    G.v = np.concatenate(V); G.W = np.concatenate(W); G.par = np.concatenate(par); n = 36; G.q = np.array([[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(rows) for i in range(n)], np.int32); nq = np.cross(G.v[G.q[:, 2]] - G.v[G.q[:, 0]], G.v[G.q[:, 3]] - G.v[G.q[:, 1]]); c = G.v[G.q].mean(1)
    if ((c - c0) * nq * [1, 0, 1]).sum() < 0: G.q = G.q[:, ::-1]
    G.src = np.r_[ring, -np.ones(n * rows, int)]; am = np.tile(np.arctan2(np.sin(an) + np.sin(np.roll(an, -1)), np.cos(an) + np.cos(np.roll(an, -1))), rows); G.lab = np.array(['front_l' if 0 <= a < np.pi / 2 else 'front_r' if -np.pi / 2 < a < 0 else 'back_l' if a > 0 else 'back_r' for a in am], dtype='<U12'); G.pin = np.zeros(len(G.v)); G.pin[:n] = 1; G.d = np.full(len(G.v), loose * K); G.loops = {'waist': list(range(n)), 'hem': list(range(n * rows, n * rows + n))}; G.covers = _tv() & (pr['limb'] != 1) & (pr['limb'] != 2) & (g['v'][:, 1] < top) & (g['v'][:, 1] > bottom + .02); G.quilt = G.puff = 0
    A = lap(G.q, len(G.v)); fr = G.pin < .5
    for _ in range(4): x = A @ G.v; G.v[fr] += .4 * (x - G.v)[fr]; W_ = A @ G.W; G.W[fr] = G.W[fr] * .5 + W_[fr] * .5
    G.v[-n:, 1] = y1; hem(G, G.loops['hem'], (0, 1, 0), .004, .03); G.pin = np.r_[G.pin, np.zeros(len(G.v) - len(G.pin))]; _finish(G, who); return G
def strip(who, pts, width, weights, normal=(0, 0, 1.), lab='strip', thick=.0025, kind='strip'):
    """a flat band along points (ribbon, tie, strap, belt loop): weights = {bone: share} or one per point"""
    K = people.get(who).rig.height / 1.68; P = np.asarray(pts, float) * K; n = len(P); t = unit(np.gradient(P, axis=0)); N = np.broadcast_to(np.asarray(normal, float), (n, 3)); s = unit(np.cross(t, N)); w = np.broadcast_to(np.asarray(width, float), (n,))[:, None] * K / 2; N = unit(np.cross(s, t)); G = Garment(); G.who = who; G.k = K; G.kind = kind; G.v = np.concatenate([P - s * w + N * thick, P + s * w + N * thick, P - s * w - N * thick, P + s * w - N * thick]); q = []
    for i in range(n - 1): q += [[i, i + n, i + n + 1, i + 1], [i + 2 * n, i + 1 + 2 * n, i + 1 + 3 * n, i + 3 * n], [i, i + 1, i + 1 + 2 * n, i + 2 * n], [i + n, i + 3 * n, i + 1 + 3 * n, i + 1 + n]]
    q += [[n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1], [0, 2 * n, 3 * n, n]]; G.q = np.array(q, np.int32); c = G.v[G.q].mean(1); f = np.cross(G.v[G.q[:, 2]] - G.v[G.q[:, 0]], G.v[G.q[:, 3]] - G.v[G.q[:, 1]]); U = np.linspace(0, 1, 25)[:, None]; D = np.concatenate([P[i] + (P[i + 1] - P[i]) * U for i in range(n - 1)]); j = cKDTree(D).query(c)[1]; bad = ((c - D[j]) * f).sum(1) < 0; G.q[bad] = G.q[bad][:, ::-1]
    W = np.stack([_bones(**x) for x in ([weights] * n if isinstance(weights, dict) else weights)]); G.W = np.tile(W, (4, 1)); G.src = -np.ones(4 * n, int); G.lab = np.array([lab] * len(G.q), dtype='<U12'); G.pin = np.ones(4 * n); G.d = np.zeros(4 * n); G.par = np.zeros((4 * n, 3)); G.loops = {}; G.covers = np.zeros(19158, bool); G.quilt = G.puff = 0; return G
