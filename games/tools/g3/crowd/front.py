"""front.py: the crowd people of game 3, second generation. Same painter's kit as the companions (tools/g3/chars), light enough for hundreds of men.
Every garment is built and painted fine; the near and the far shape only keep some rows and columns of the same grid, so both use one picture.
    /opt/art/bin/python -I tools/g3/crowd/front.py nk look            picture art/toonchars/tmp/nk.jpg (no files of the game are touched)
    CROWD_OUT=<folder> /opt/art/bin/python -I tools/g3/crowd/front.py nk pack [atlas]      p_nk.json, a_nk.webp, crowd.json (only the types of this pack are replaced)
Rest pose, joints and the 24 bones are those of tools/g3/crowd/kit.py: motion.json fits both generations."""
import sys, os, json, base64, gzip, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE) + '/chars')
from soldier import *
from kit import _L, _fp, _ip, _up, _cf
import crowd as hc
OUT = os.environ.get('CROWD_OUT') or GAMES + '/g3/assets/chars/crowd'; PIC = os.environ.get('CROWD_PIC') or GAMES + '/art/toonchars/tmp'
BONES = hc.KEEP; MM = hc.merge_map(); LEG = .87; R0 = people.get_rig('man'); ANK = float(R0.P[IDX['foot_l'], 1]); FAST = '--fast' in sys.argv
def style_rig(R=R0, leg=LEG):
    """same rest rotations, shorter legs (copy of kit.py of the crowd: the baked motion belongs to it)"""
    lp = R.lp.copy()
    for s in 'lr':
        for b in (f'calf_{s}', f'foot_{s}'): lp[IDX[b]] *= leg
    lp[IDX['pelvis'], 1] = ANK + (lp[IDX['pelvis'], 1] - ANK) * leg; P = np.zeros((NB, 3))
    for i in range(NB): P[i] = lp[i] if PARENT[i] < 0 else P[PARENT[i]] + qrot(R.Q[PARENT[i]], lp[i])
    return Rig(P, R.Q, R.sole, 'crowd', R.height)
RS = style_rig()
class CSk(Sk):
    """joints of the crowd rig, own thickness: only the shapes are stylised"""
    def __init__(s, base='man', hands=1.40, head=1.52, feet=1.27, trunk=1., arms=1., body=None, **k):
        super().__init__('man', S=1., legs=LEG, hands=hands, head=head, feet=feet); s.rig = RS; s.P = [p.copy() for p in RS.P]; s.Q = [q.copy() for q in RS.Q]; s.k = dict(legs=LEG, feet=feet, hands=hands, head=head, trunk=trunk, arms=arms, neck=1.); s.body = body or 'man_kr'; s.warp()
class CAsm(Asm):
    """remembers for every part: group (what a type is made of), region for the game shader, outline yes or no, rows x columns of the near and the far shape"""
    def __init__(s, *a): super().__init__(*a); s.names = set(); s.cur = dict(grp='base', reg=1, hull=True, ln=None, lf=None)
    def add(s, *ps):
        g = s.cur['grp']
        for p in ps:
            p.name = p.name if p.name.startswith(g + '.') else g + '.' + p.name; p.rect_of = p.rect_of if not p.rect_of or '.' in p.rect_of else g + '.' + p.rect_of; assert p.name not in s.names, p.name; s.names.add(p.name); p.meta.update(s.cur); s.parts.append(p)
        return ps[-1]
class CFace(Face):
    """mouths that can be read from afar"""
    def mouth(s, rgb, X, Y, aa, kind='calm'):
        if kind not in ('yell', 'gasp'): return super().mouth(rgb, X, Y, aa, kind)
        o = s.o; y = o['mouth_y'] + .004; c = hexc(o['mouth']); w, up, dn = (.080, .024, .074) if kind == 'yell' else (.046, .018, .052); q = [(-w, y + up * .55), (-w * .45, y + up), (0, y + up * .92), (w * .45, y + up), (w, y + up * .55), (w * .80, y - dn * .45), (0, y - dn), (-w * .80, y - dn * .45)]
        rgb = over(rgb, hexc(o['shade']) * .9, area2(X, Y, [(a * 1.22, y + (b - y) * 1.25) for a, b in q], aa * 6) * .55); rgb = over(rgb, hexc('#471317'), area2(X, Y, q, aa)); rgb = over(rgb, hexc('#fbf3ea'), area2(X, Y, [(-w * .82, y + up * .50), (0, y + up * .82), (w * .82, y + up * .50), (w * .70, y + up * .02), (0, y + up * .10), (-w * .70, y + up * .02)], aa)); rgb = over(rgb, hexc('#b3463f'), area2(X, Y, [(-w * .50, y - dn * .58), (0, y - dn * .40), (w * .50, y - dn * .58), (0, y - dn * .92)], aa)); return over(rgb, c * .42, line2(X, Y, q + q[:1], .0085, aa))
# regions: 0 leather, metal (keeps its colour) 1 cloth (tint per man) 2 light tint 3 skin 4 face 5 cloth hat 6 steel hat 7 weapon
class CBody(Body):
    def __init__(s, name, sk=None, hd=None, drop=.016, size=1024):
        s.name = name; s.sk = CSk(**(sk or {})); s.hd = {**dict(nose=1.0, jaw=1.08, wide=1.02, short=.045, chinw=1.15), **(hd or {})}; s.H = Head(s.sk, lod=0, **s.hd); s.H.chin -= drop; s.H.cover = [(0, .685), (.20, .672), (.36, .61)]; s.face = Face(); s.a = CAsm(s.sk, name, size); s.meas(); s.skin = s.face.o['skin']; s.shade = s.face.o['shade']; s.col = {}; s.types = {}; s.ctx = []; s.heads = {}
    def g(s, grp, reg=1, n=None, f=None, hull=True): s.a.cur = dict(grp=grp, reg=reg, hull=hull, ln=n, lf=f); return s
    def q(s, n=None, f=None, **k): s.a.cur = {**s.a.cur, 'ln': n, 'lf': f, **k}; return s
    # ---------------------------------------- head: one fine skull; the game shows the face of the man through the texture cell
    def skull(s, grp='head', H=None, near=None, far=None, neck=.053, top=.74, ears=True):
        H = H or s.H; ps = H.parts(2.0, ears, hide=False); K = 2 * H.K + 1; h = ps[0]; h.meta['shape'] = (len(H.YS), K); dg = np.degrees(H.TH); dg = np.minimum(dg, 360 - dg); i0 = [int(np.argmin(np.abs(dg[:H.K + 1] - d))) for d in (near or (0, 9.5, 23, 42, 65, 92, 126, 180))]; i1 = [int(np.argmin(np.abs(dg[:H.K + 1] - d))) for d in (far or (0, 32, 78, 130, 180))]
        co = lambda L: sorted({H.K + x for x in L} | {H.K - x for x in L}); ro = lambda L: [int(np.argmin(np.abs(H.YS - y))) for y in L]; s.g(grp, 4); h.meta.update(pick=((ro((0, .05, .135, .19, .25, .305, .39, .48, .65, .815)), co(i0)), (ro((0, .165, .48, .815)), co(i1))), H=H); s.a.add(h); s.q(hull=False, reg=3)
        for e in ps[1:]: e.meta['shape'] = (6, 13); s.q((3, 6), None); s.a.add(e)
        n = H.neck(neck); n.meta['shape'] = (6, 15); s.q((3, 7), (2, 5)); s.a.add(n); s.heads[grp] = H; return s
    # ---------------------------------------- hands bent round the gun, a tool, or at rest
    def fists(s, grp, left='support', right='grip', off=((0, 0, 0), (0, 0, 0)), near=90, far=14, scale=None):
        """both hands bent round the gun, a tool or at rest; the light shapes are thinned after the fingers are closed"""
        k = scale or s.sk.k['hands']; F_ = hc.close_hands(R0, (left, right)); dy = RS.P[IDX['hand_r']] - R0.P[IDX['hand_r']]; s.g(grp, 3); body = s.sk.body; m = people.mesh('man_kr' if body.startswith('man') else body, 'near', parts=('hands',)); V, N_ = skin.lbs(m['v'], m['W'], F_, m['n'])
        def one(sd):
            sg = 1 if sd == 'l' else -1; f = m['v'][:, 0] * sg > 0; tr = m['tri'][f[m['tri']].all(1)]; u, inv = np.unique(tr, return_inverse=True); c = R0.P[IDX['weapon_r']] * [-sg, 1, 1]; return c + (V[u] - c) * k + dy + np.array(off[0 if sd == 'l' else 1]), inv.reshape(-1, 3), m['uv'][u], N_[u], m['W'][u], m['src'][u]
        ref = one('l'); lo, hi = ref[2].min(0), ref[2].max(0); st = lambda uv: np.clip((uv - lo) / (hi - lo), 0, 1)
        for sd in 'lr':
            v, i3, uv, n, W, src = one(sd); kk = np.linalg.norm(v[i3[:, 0]] - v[i3[:, 1]], axis=1).sum() / np.linalg.norm(uv[i3[:, 0]] - uv[i3[:, 1]], axis=1).sum(); p = Part('hand_' + sd, v, i3, st(uv), tuple((hi - lo) * kk), pad(W, s.sk.nb), 'hand', 1., None if sd == 'l' else 'hand_l', n); s.a.add(p); q, pg = np.unique(src, return_inverse=True); P0 = np.zeros((len(q), 3)); P0[pg] = v; L = []
            for goal in (near, far): t, _ = people._simplify(i3, pg, len(q), [P0], np.ones(len(q)), np.zeros(len(q)), goal, wb=2., ws=.6, shape=3.); u, inv = np.unique(t, return_inverse=True); L.append(Part('x', v[u], inv.reshape(-1, 3), st(uv[u]), p.size, pad(W[u], s.sk.nb), n=n[u]))
            p.meta['meshes'] = L; p.meta['fh'] = False
        return s
def shape_of(p): g = p.meta.get('grid'); return p.meta['shape'] if 'shape' in p.meta else g.shape[:2] if g is not None else None
def greedy(V, W, k, sym=False):
    """which k of the N lines of points stay: always the first and the last; the others are dropped where the shape and the weights change least"""
    N = len(V); keep = list(range(N)); d = np.linalg.norm(np.diff(V, axis=0), axis=2).mean(1); s = np.r_[0, np.cumsum(np.maximum(d, 1e-6))]
    def err(a, b):
        if b - a < 2: return 0.
        j = np.arange(a + 1, b); t = ((s[j] - s[a]) / (s[b] - s[a]))[:, None, None]; return float((np.linalg.norm(V[j] - (V[a] * (1 - t) + V[b] * t), axis=2).mean(1) + .035 * np.abs(W[j] - (W[a] * (1 - t) + W[b] * t)).sum(2).mean(1)).sum())
    while len(keep) > k:
        best = None; n = len(keep)
        for i in range(1, n - 1):
            m = n - 1 - i
            if sym:
                if i > m or (i != m and n - k < 2): continue
                e = err(keep[i - 1], keep[i + 1]) + (err(keep[m - 1], keep[m + 1]) if i != m else 0) if m - i != 1 else 2 * err(keep[i - 1], keep[m + 1]); L = (i, m) if i != m else (i,); e = e / len(L)
            else: e, L = err(keep[i - 1], keep[i + 1]), (i,)
            if best is None or e < best[0]: best = (e, L)
        if best is None: break
        keep = [x for i, x in enumerate(keep) if i not in best[1]]
    return keep
def thin(p, lod):
    """the light shape of a part: rows x columns of its fine grid -> Part (normals and picture places of the fine one)"""
    if p.n is None: p.n = vnormals(p.v, p.tri)
    if 'meshes' in p.meta: return p.meta['meshes'][lod]
    sh = shape_of(p); want = p.meta['ln' if lod == 0 else 'lf']
    if sh is None: return p if lod == 0 or want else None
    R, C = sh; V, N_ = p.v.reshape(R, C, 3), p.n.reshape(R, C, 3); W = (p.W[:, :NB] @ MM).reshape(R, C, -1); closed = np.abs(V[:, 0] - V[:, -1]).max() < 1e-6
    if 'pick' in p.meta: ri, ci = p.meta['pick'][lod]; k = 1.
    else:
        if want is None:
            if lod: return None
            want = (R, C - closed)
        sym = closed and np.abs(V - V[:, ::-1] * [-1, 1, 1]).max() < 2e-3; ri = [i % R for i in want[0]] if not np.isscalar(want[0]) else greedy(V, W, min(R, want[0])); ci = list(want[1]) if not np.isscalar(want[1]) else greedy(V.transpose(1, 0, 2), W.transpose(1, 0, 2), min(C, want[1] + closed), sym)
    v, n = V[ri][:, ci].copy(), N_[ri][:, ci]
    if closed and 'pick' not in p.meta:      # a ring with few corners looks thinner than the fine one: the lost area is given back
        ar = lambda G, c: np.linalg.norm(np.cross(G[:, :-1] - c, G[:, 1:] - c).sum(1), axis=1); c = V[ri][:, :-1].mean(1, keepdims=True); a0, a1 = ar(V[ri], c), ar(v, c); k = np.where(a1 > 1e-7, np.sqrt(np.maximum(a0, 1e-12) / np.maximum(a1, 1e-9)), 1.); v = c + (v - c) * np.clip(k, 1, 1.12)[:, None, None]
    r, c = len(ri), len(ci); ix = np.arange(r * c).reshape(r, c); a, b, d, e = ix[:-1, :-1].ravel(), ix[:-1, 1:].ravel(), ix[1:, 1:].ravel(), ix[1:, :-1].ravel(); t = np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)]); v, n = v.reshape(-1, 3), n.reshape(-1, 3); fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 2e-7; t, fn = t[ok], fn[ok]
    if (fn * n[t].mean(1)).sum() < 0: t = t[:, ::-1]
    q = Part(p.name, v, t, p.st.reshape(R, C, 2)[ri][:, ci].reshape(-1, 2), p.size, p.W.reshape(R, C, -1)[ri][:, ci].reshape(r * c, -1), n=n); cut = p.meta.get('cut')
    if cut is not None: q.tri = q.tri[~cut(q.v)[q.tri].all(1)]
    return q
# ------------------------------------------------------------------ picture: a strip of six people (calm, loud, bare skin) over the clothes
def flow(R, W, H, seg):
    """skyline packing that starts from a given outline (seg = [(x, y, width)]): [(w, h)] -> [(x, y)] or None"""
    o = sorted(range(len(R)), key=lambda i: (-R[i][1], -R[i][0])); seg = list(seg); out = [None] * len(R)
    for i in o:
        w, h = R[i]; best = None
        for a in range(len(seg)):
            x = seg[a][0]
            if x + w > W + 1e-9: break
            y = 0; b = a; left = w
            while left > 1e-9 and b < len(seg): y = max(y, seg[b][1]); left -= seg[b][2]; b += 1
            if left > 1e-9 or y + h > H + 1e-9: continue
            if best is None or (y + h, x) < best[:2]: best = (y + h, x, y)
        if best is None: return None
        t, x, y = best; out[i] = (x, y); n = []
        for sx, sy, sw in seg:
            if sx + sw <= x + 1e-9 or sx >= x + w - 1e-9: n.append((sx, sy, sw)); continue
            if sx < x - 1e-9: n.append((sx, sy, x - sx))
            if sx + sw > x + w + 1e-9: n.append((x + w, sy, sx + sw - x - w))
        n.append((x, t, w)); n.sort(); seg = [n[0]]
        for q in n[1:]:
            if abs(q[1] - seg[-1][1]) < 1e-9: seg[-1] = (seg[-1][0], seg[-1][1], seg[-1][2] + q[2])
            else: seg.append(q)
    return out
CELL = 1 / 8      # width of one person in the picture
class Sheet:
    def __init__(s, b, faces, size=1024, ss_=2):
        """faces: six dicts {face: numbers of Face, col: hair colours, head: name of the skull group, loud: how the second row looks}"""
        s.b, s.faces, s.S, s.ss = b, faces, size, ss_; a = b.a; own = [p for p in a.parts if not p.rect_of]; m = 2.5 * size / 1024; cw = size * CELL; s.cw = cw; hd = next(p for p in own if p.meta['reg'] == 4); hw = cw - 2 * m; hh = hw * hd.size[1] / hd.size[0]; s.hh = hh + 2 * m; s.rect = {}; s.px = {}
        for p in own:
            if p.meta['reg'] == 4: s.rect[p.name] = (m, m, hw, hh); s.px[p.name] = hw / p.size[0]
        sk_ = [p for p in own if p.meta['reg'] == 3]; k = hw / hd.size[0]
        for _ in range(60):      # hands, ears, neck of one person in one cell
            R = [(p.size[0] * p.dens * k + 2 * m, p.size[1] * p.dens * k + 2 * m) for p in sk_]; P = flow(R, cw, cw * .60, [(0, 0, cw)])
            if P: break
            k *= .95
        s.bh = max(y + r[1] for (x, y), r in zip(P, R)) if sk_ else 0; y0 = 2 * s.hh; s.yb = y0
        for p, (x, y), r in zip(sk_, P, R): s.rect[p.name] = (x + m, y0 + y + m, r[0] - 2 * m, r[1] - 2 * m); s.px[p.name] = k * p.dens
        rest = [p for p in own if p.meta['reg'] not in (3, 4)]; y1 = y0 + s.bh; lo, hi = 20., 4000.; dim = lambda p, px: (np.ceil(max(5, p.size[0] * p.dens * px)), np.ceil(max(5, p.size[1] * p.dens * px))); n6 = len(faces); fit = lambda px: flow([(d[0] + 2 * m, d[1] + 2 * m) for d in (dim(p, px) for p in rest)], size, size, [(0, y1, n6 * cw), (n6 * cw, 0, size - n6 * cw)])
        for _ in range(22):
            q = (lo * hi) ** .5
            if fit(q): lo = q
            else: hi = q
        for p, (x, y) in zip(rest, fit(lo)): s.rect[p.name] = (x + m, y + m, *dim(p, lo)); s.px[p.name] = lo * p.dens
        s.pxm = lo; s.fw = cw / size; s.fh = s.hh / size
    def uv(s, p, st): x, y, w, h = s.rect[p.rect_of or p.name]; return np.stack([(x + st[:, 0] * w) / s.S, 1 - (y + (1 - st[:, 1]) * h) / s.S], 1)
    def shade(s, outfits, nd=60):
        """occlusion of every part inside the first outfit that wears it"""
        s.occ = {}; a = s.b.a
        for o in outfits:
            L = [p for p in a.parts if p.meta['grp'] in o.split()]; gh = {p.name for p in a.parts if p.meta.get('ghost')}; M = [(p.v, p.tri) for p in L if p.rect_of not in gh or not any(q.meta['grp'] in o.split() for q in a.parts if q.name == p.rect_of)]; todo = [p for p in L if p.name not in s.occ and not p.rect_of]
            for p in todo:
                if p.n is None: p.n = vnormals(p.v, p.tri)
            if not todo: continue
            v = np.concatenate([p.v for p in todo]); occ = bake.occlusion(v, np.concatenate([p.n for p in todo]), M, nd=nd, res=500, maxd=.40); i = 0
            for p in todo: o_ = occ[i:i + len(p.v)]; k_ = p.meta.get('aok', .62 if '.leg_' in p.name else .22); s.occ[p.name] = k_ + (1 - k_) * o_; i += len(p.v)      # legs move apart: no black seat
        for p in a.parts:
            if not p.rect_of and p.name not in s.occ: raise SystemExit('no outfit shows ' + p.name)
    def paint(s):
        S = int(s.S * s.ss); im = np.zeros((S * S, 4), F); cov = np.zeros(S * S, np.uint8); idm = np.full(S * S, -1, np.int32); bc = np.zeros((S * S, 2), F); b = s.b; q0 = s.ss
        def brush(p, fn, dx=0., dy=0., **kw):
            x, y, w, h = (v * q0 for v in s.rect[p.name]); x += dx * q0; y += dy * q0; uv = np.stack([(x + p.st[:, 0] * w) / S, 1 - (y + (1 - p.st[:, 1]) * h) / S], 1); q = np.ascontiguousarray(uv[p.tri].reshape(-1, 6), F); e = 4 * q0; X0, Y0, X1, Y1 = int(max(0, x - e)), int(max(0, y - e)), int(min(S, x + w + e + 1)), int(min(S, y + h + e + 1)); _L.uvid(S, len(p.tri), _fp(q), _cf(1.6), _ip(idm), _fp(bc)); win = idm.reshape(S, S)[Y0:Y1, X0:X1]; yy, xx = np.nonzero(win >= 0); i = (yy + Y0) * S + xx + X0; own = idm[i].copy(); win[:] = -1
            if not len(i): return
            be = np.c_[bc[i], 1 - bc[i].sum(1)][..., None]; tr = p.tri[own]; g = lambda a: (a[tr] * be).sum(1); c = Ctx(); c.p, c.n, c.part, c.sk = g(p.v), unit(g(p.n)), p, b.sk; st = g(p.st); c.s, c.t = st[:, 0], st[:, 1]; c.ao = (s.occ[p.name][tr][..., None] * be).sum(1)[:, 0]; c.x = {}; c.px = 1. / (s.px[p.name] * q0); r = fn(c, **kw); im[i, :3] = np.clip(r[0] if isinstance(r, tuple) else r, 0, 1); im[i, 3] = 1; cov[i] = 1
        PT = getattr(b, 'Paint', None) or APaint; base = PT(b.H, b.face, b.col).funcs()
        for p in b.a.parts:
            if not p.rect_of and p.meta['reg'] not in (3, 4): brush(p, base[p.paint])
        for k, f in enumerate(s.faces):
            grp = f.get('head', 'head'); H = f.get('H') or b.heads[grp]; P = PT(H, CFace(**f['face']), {**b.col, **f.get('col', {})}); fn = P.funcs(); hd = next(p for p in b.a.parts if p.meta['reg'] == 4 and p.meta['grp'] == grp); brush(hd, fn['skin_face'], k * s.cw, 0, **f.get('calm', {})); brush(hd, fn['skin_face'], k * s.cw, s.hh, **f.get('loud', dict(angry=1., wide=.35, mouth='yell')))
            for p in b.a.parts:
                if p.meta['reg'] == 3 and not p.rect_of and (p.meta['grp'] == grp or not p.meta['grp'].startswith('head')): brush(p, fn[p.paint], k * s.cw)
        _L.spread(S, 4, _fp(im), _up(cov), 10 * int(q0)); n = int(s.S); a = im.reshape(S, S, 4)[..., :3].reshape(n, int(q0), n, int(q0), 3).mean((1, 3)); c2 = cov.reshape(S, S)[::int(q0), ::int(q0)]; a[c2 == 0] = a[c2 == 0] * 0 + a[c2 > 0].mean(0); s.tex = np.clip(a, 0, 1); return s.tex
# ------------------------------------------------------------------ pack
def weld(v, tol=1.5e-4): k = np.round(v / tol).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); return inv.ravel()
def solid(q, uv, reg, hull, lay=0):
    """one piece for the game: shape + its outline shell (joined points, smooth normals, faces inside out)"""
    W = hc.limit(q.W[:, :NB] @ MM, 2); k = np.c_[np.round(q.v * 4e3), np.round(q.n * 60), np.round(uv * 4096)].astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); t = inv[q.tri]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; o = np.argsort(i); r = np.empty(len(o), int); r[o] = np.arange(len(o)); i = i[o]; t = r[t]; v, n, u, w = q.v[i], unit(q.n[i]), uv[i], W[i]; h = np.zeros(len(v), int)
    if hull:
        ids = weld(v); _, j = np.unique(ids, return_index=True); T = ids[t]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; V = v[j]; N = vnormals(V, T); m = len(v); t = np.r_[t, T[:, ::-1] + m]; v, n, u, w, h = np.r_[v, V], np.r_[n, N], np.r_[u, u[j]], np.r_[w, w[j]], np.r_[h, np.ones(len(V), int)]
    y_ = np.clip(np.round(lay(v) if callable(lay) else np.full(len(v), lay)), 0, 15).astype(int); return dict(v=v, n=n, uv=u, W=w, tri=t, rg=np.full(len(v), reg) + 8 * h + 16 * np.where(h > 0, 0, y_))
import re
STRAP = re.compile(r'\.(bagst|pst|cross|gst|bando|st\d|bst|bkst|sst|rp|send)')      # straps that lie on a jacket: two layers up, so they never sink into the cloth
class Pack:
    """all pieces of a family once; types only list them. b.types[name] = {base: 'groups', opts: {option: 'groups'}}.
    b.lay = {piece or group: layer 0..15 (a number, or a function of the points)}: the game draws a piece as if it lay 1.2 cm per layer closer to the camera, so a waistcoat hides the jacket under it in every pose"""
    def __init__(s, b, sh):
        s.b, s.sh = b, sh; s.pc = {}; s.L = []
        for p in b.a.parts:      # a second shape with the same layout of the picture (rims turned in under the skin)
            if getattr(p, 'v2', None) is not None: assert p.v2.shape == p.v.shape, p.name; p.v = p.v2; p.n = None; p.v2 = None
        for lod in (0, 1):
            for p in b.a.parts:
                if p.meta.get('ghost'): continue
                q = thin(p, lod)
                if q is None or not len(q.tri): continue
                far_hull = lod == 0 or p.meta.get('fh', True); s.pc[lod, p.name] = len(s.L); L_ = getattr(b, 'lay', {}); ly = L_.get(p.name, 2 if STRAP.search(p.name) else L_.get(p.meta['grp'], 0)); s.L.append(solid(q, sh.uv(p, q.st), p.meta['reg'], p.meta['hull'] and far_hull, ly))
    def of(s, T, lod):
        """[[piece, option number]] of a type"""
        o = []; names = list(T.get('opts', {}))
        for k, grps in [(0, T['base'])] + [(i + 1, T['opts'][n]) for i, n in enumerate(names)]:
            for p in s.b.a.parts:
                if p.meta['grp'] in grps.split() and (lod, p.name) in s.pc: o.append([s.pc[lod, p.name], k])
        return o
    def tris(s, T, lod, var=None): names = list(T.get('opts', {})); return sum(len(s.L[p]['tri']) for p, k in s.of(T, lod) if var is None or not k or names[k - 1] in var)
    def mesh(s, T, lod, var): names = list(T.get('opts', {})); return [s.L[p] for p, k in s.of(T, lod) if not k or names[k - 1] in var]
    def write(s, pack):
        c = np.concatenate; L = s.L; PC = []; nv = nt = 0; b64 = lambda a: base64.b64encode(gzip.compress(np.ascontiguousarray(a).tobytes(), 9, mtime=0)).decode()
        for m in L: PC.append([nv, len(m['v']), nt, len(m['tri'])]); nv += len(m['v']); nt += len(m['tri'])
        W = c([m['W'] for m in L]); o = np.argsort(-W, 1)[:, :2]; w = np.take_along_axis(W, o, 1); o = np.where(w > 0, o, o[:, :1]); q = dict(nv=nv, nt=nt, pieces=PC, types={n: dict(opts=list(T.get('opts', {})), near=s.of(T, 0), far=s.of(T, 1)) for n, T in s.b.types.items()}, z=dict(pos=b64(np.round(c([m['v'] for m in L]) * 8000).astype(np.int16)), nrm=b64(np.clip(np.round(c([m['n'] for m in L]) * 127), -127, 127).astype(np.int8)), uv=b64(np.clip(np.round(c([m['uv'] for m in L]) * 65535), 0, 65535).astype(np.uint16)), bone=b64(o.astype(np.uint8)), w0=b64(np.clip(np.round(w[:, 0] * 255), 0, 255).astype(np.uint8)), rg=b64(c([m['rg'] for m in L]).astype(np.uint8)), idx=b64(c([m['tri'] for m in L]).astype(np.uint16)))); assert max(p[1] for p in PC) < 65536
        save(f'p_{pack}.json', json.dumps(q, separators=(',', ':')).encode()); print('pack', pack, 'pieces', len(PC), 'verts', nv, 'tris', nt, 'KB', os.path.getsize(f'{OUT}/p_{pack}.json') // 1024)
def save(n, b): p = f'{OUT}/{n}'; open(p + '.new', 'wb').write(b); os.replace(p + '.new', p)
def index(pack, rows, sh, extra=None):
    """the types of this pack in crowd.json. rows: name -> {geo, atlas, variants, faces, size, set, h}"""
    p = OUT + '/crowd.json'; j = json.load(open(p)) if os.path.exists(p) else json.load(open(GAMES + '/g3/assets/chars/crowd/crowd.json')); j['v'] = int(time.time())
    for n, r in rows.items(): j['types'][n] = {k: v for k, v in dict(pack=pack, geo=r['geo'], atlas=f"a_{r['atlas']}.webp", opts=r['opts'], variants=r['variants'], fw=round(sh.fw, 6), fh=round(sh.fh, 6), fn=6, faces=r.get('faces'), size=r.get('size'), set=r.get('set', 'foe'), h=r.get('h', 1.7), pal=r.get('pal'), gait=r.get('gait'), hd=[round(float(sh.b.sk.p('head')[1]) + .07, 4), round(float(sh.b.H.z0), 4), round(float(sh.b.Y(1.)), 4)], v=2).items() if v is not None}
    j['types'].update(extra or {}); save('crowd.json', json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode())
# ------------------------------------------------------------------ look without a browser
_mo = None
def motion():
    """the motion table of the game: frames x 24 x 3 x 4"""
    global _mo
    if _mo is None:
        m = json.load(open(OUT + '/motion.json' if os.path.exists(OUT + '/motion.json') else GAMES + '/g3/assets/chars/crowd/motion.json')); z = m.get('z', {}); u = np.frombuffer(gzip.decompress(base64.b64decode(z['b64'])) if 'b64' in z else base64.b64decode(m['b64']), np.uint8).astype(np.int64); n = m['frames'] * 216; r = (np.cumsum((u[:n] | u[n:2 * n] << 8).reshape(216, -1), 1) & 0xffff).astype(np.uint16).astype(np.int16).T.reshape(-1, 24, 9).astype(float); M = np.zeros((len(r), 24, 3, 4)); M[..., 0, :3] = r[..., :3] * m['rot']; M[..., 1, :3] = r[..., 4:7] * m['rot']; M[..., 2, :3] = np.cross(M[..., 0, :3], M[..., 1, :3]); M[..., 0, 3], M[..., 1, 3], M[..., 2, 3] = r[..., 3] * m['pos'], r[..., 7] * m['pos'], r[..., 8] * m['pos']; _mo = m, M
    return _mo
def pose(clip, t, st='foe'):
    """24 skin matrices of the crowd rig at t seconds of a clip of the set st"""
    if clip is None: M = np.zeros((24, 3, 4)); M[:, :3, :3] = np.eye(3); return M
    m, M = motion(); d = m['sets'][st][clip]; f = int(t * d['fps']); f = f % d['count'] if d['loop'] else min(f, d['count'] - 1); return M[d['start'] + f]
_dy = {}
def dyed(tex, col, neu):
    k = (id(tex), col)
    if k not in _dy: _dy[k] = np.clip(tex * (hexc(col) / hexc(neu)), 0, 1).astype(np.float32)
    return _dy[k]
def man(pk, name, var, face, clip='idle', t=0., st='foe', lod=0, at=(0, 0, 0), yaw=0., tilt=None, tex=None):
    """one posed man -> items for preview()"""
    T = pk.b.types[name]; M = pose(clip, t, st); o = []; sh = pk.sh; tex = sh.tex if tex is None else tex; y = np.radians(yaw); R = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]]); f6, lo = face % 6, face >= 6; L_ = [T['faces'][o] for o in var if o in T.get('faces', {})]; f6 = L_[0][f6 % len(L_[0])] if L_ else f6; c0 = np.array([0, pk.b.sk.p('head')[1] + .07, pk.b.H.z0])
    for m in pk.mesh(T, lod, var):
        nb_ = m['rg'] < 8; keep = nb_[m['tri'][:, 0]]; tri = m['tri'][keep]; reg = m['rg'][0] % 8; v = m['v']
        if tilt is not None and reg in (5, 6): v = v + np.cross(np.radians(tilt), v - c0)
        A = np.einsum('nb,bij->nij', m['W'], M); v = np.einsum('nij,nj->ni', A[..., :3], v) + A[..., 3]; n = unit(np.einsum('nij,nj->ni', A[..., :3], m['n'])); uv = m['uv'].copy()
        if reg in (3, 4): uv[:, 0] += f6 * sh.fw
        if reg == 4 and lo: uv[:, 1] -= sh.fh
        tx = tex if not getattr(pk.b, 'pal', None) or reg not in pk.b.pal else dyed(tex, pk.b.pal[reg][(face * 5 + 3 * reg + int(t * 10)) % len(pk.b.pal[reg])], pk.b.pal['n'])
        v = v @ R.T + np.asarray(at); n = n @ R.T; hull = (~nb_).any(); on = n
        if hull:      # smooth normals of the shell for the outline
            on = vnormals(v[nb_], tri); on = np.r_[on, np.zeros((len(v) - len(on), 3))]
        o.append((v.astype(np.float64), n, on, tri.astype(np.int32), uv, tx, len(tri) if hull else 0))
    return o
def look(pk, rows, path, w=1500, h=430, cam=(0, 1.9, 9.), fov=None, bg=('#b9a98a', '#8f8062')):
    """rows = list of lists of man() arguments (dicts); every row one strip"""
    ims = []
    for r in rows:
        it = []; n = len(r); dx = 1.02
        for i, k in enumerate(r): k = dict(k); it += man(pk, k.pop('name'), k.pop('var'), k.pop('face', i), at=((i - (n - 1) / 2) * dx, 0, 0), **k)
        W = dx * n * 1.02; d = 14.; f = np.degrees(2 * np.arctan(W * h / w / 2 / d)); ims.append(preview(it, w, h, (0, 2.9, d), (0, .86, 0), f, bg=bg, line=1.15, res_h=h * .75))
    Image.fromarray(np.concatenate([np.asarray(x) for x in ims])).save(path, quality=90); print('saved', path)
