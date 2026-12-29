"""Portraits (bust, transparent background, looking to the left) from the same models that walk in the field.
    ./run.sh portrait.py dalgu seoyun haneul museon bau captain [size=2048] [h=860] [--draft]      ->  art/g3hero/out/bust_<name>.png  (and .webp with --save)
The model is painted again at a higher density (only the parts that are visible), posed with the game's own pose code, subdivided so that round things look round, and shaded in slices to stay small in memory."""
from ally import *
from strip import Pack, sim
from kit import _L, _fp, _ip, _cf, SUN, SHADE, MIDC
import boss
#            clip set, clip, time, camera yaw (deg, + = he looks to the right), camera height, crop (top above the crown, bottom) in head heights, head tilt
POSE = dict(dalgu=('hero', 'idle', 1.1), seoyun=('nurse', 'idle', 1.0), haneul=('hero', 'idle', .6), museon=('hero', 'idle', .8), bau=('hero', 'idle', 1.4), captain=('hero', 'idle', 1.0))      # stances with both arms down (weapons are left out)
CAM = dict(dalgu=dict(yaw=-27, top=.15, bot=.70, dx=.10), seoyun=dict(yaw=-28, top=.12, bot=.80, dx=.07), haneul=dict(yaw=-28, top=.18, bot=.80, dx=.07), museon=dict(yaw=-27, top=.17, bot=.70, dx=.08), bau=dict(yaw=-27, top=.17, bot=.70, dx=.10), elder=dict(yaw=-27, top=.30, bot=.66, dx=.05, fs=.45, cs=.62), woman=dict(yaw=-28, top=.12, bot=.72, dx=.07), child=dict(yaw=-27, top=.13, bot=.58, dx=.04), soldier=dict(yaw=-27, top=.18, bot=.70, dx=.07, fs=.80), jack=dict(yaw=-27, top=.24, bot=.72, dx=.08, fs=.50), captain=dict(yaw=-26, top=.24, bot=.76, dx=.06), captain_s=dict(top=.20, bot=.72), seoyun_w=dict(top=.24, fs=.75), haneul_w=dict(top=.22), mehmet=dict(yaw=-27, top=.18, bot=.70, dx=.08))      # yaw < 0 = he looks to the left (the story puts companions on the right side: nothing is mirrored, letters stay readable)
ABROAD = dict(elder=.55, woman=.25, child=.45, soldier=.22, tefera=.25, mehmet=.20, pieter=.35, marcel=.30, thomas=.22, jack=.45, ramon=.45, carlos=.32, somchai=.40, nikos=.35)      # the calm smile of the companions from abroad
MOOD = dict(dalgu=dict(smile=.45, mouth='smile'), seoyun=dict(smile=.35, mouth='smile'), haneul=dict(smile=.40, mouth='smile'), museon=dict(smile=.15), bau=dict(smile=.30), captain=dict())      # calm and warm: the same picture has to fit sad lines too

def tess(v, n, on, uv, tri, k, q=.72):
    """k rounds of midpoint subdivision; new points are pulled onto the smooth surface the corner normals describe (Phong tessellation)"""
    for _ in range(k):
        e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1); key = e[:, 0].astype(np.int64) * len(v) + e[:, 1]; u, idx, inv = np.unique(key, return_index=True, return_inverse=True); a, b = e[idx].T; m = (v[a] + v[b]) / 2; na, nb = n[a], n[b]
        pa = m - ((m - v[a]) * na).sum(1, keepdims=True) * na; pb = m - ((m - v[b]) * nb).sum(1, keepdims=True) * nb; c = np.clip((na * nb).sum(1, keepdims=True), 0, 1); w = q * ss(.0, .5, c); M = len(v); v2 = m * (1 - w) + (pa + pb) / 2 * w      # sharp corners (normals far apart) stay sharp
        v = np.concatenate([v, v2]); n = np.concatenate([n, unit(na + nb)]); on = np.concatenate([on, unit(on[a] + on[b])]); uv = np.concatenate([uv, (uv[a] + uv[b]) / 2]); N = len(tri); x, y, z = (inv[:N] + M, inv[N:2 * N] + M, inv[2 * N:] + M); tri = np.concatenate([np.stack(t, 1) for t in ((tri[:, 0], x, z), (x, tri[:, 1], y), (z, y, tri[:, 2]), (x, y, z))]).astype(np.int32)
    return v, n, on, uv, tri

class Shadow:
    """depth picture seen from the light; test(points) -> 0 lit .. 1 in the shadow of something else"""
    def __init__(s, groups, c, S, R=.75, K=2600):
        s.K = K; s.f = -S; s.o = np.asarray(c, float) + S * 25.; s.r = unit(np.cross(s.f, (0, 1, 0))); s.u = np.cross(s.r, s.f); s.fl = K / (2 * R) * 25.; s.z = np.full(K * K, 1e9, F); i2 = np.full(K * K, -1, np.int32); b2 = np.zeros((K * K, 2), F)
        for g in groups: tr = np.ascontiguousarray(g[3], np.int32); _L.gbuf(K, K, len(tr), _ip(tr), _fp(np.ascontiguousarray(s.proj(g[0]).astype(F))), 0, 0, _cf(0), _fp(s.z), _ip(i2), _fp(b2))
    def proj(s, v): p = v - s.o; z = p @ s.f; return np.stack([s.K / 2 + (p @ s.r) / z * s.fl, s.K / 2 - (p @ s.u) / z * s.fl, z], 1)
    def test(s, P, bias, soft=.7):
        q = s.proj(P); r = np.zeros(len(P)); T = [(np.cos(a) * soft * m, np.sin(a) * soft * m) for a, m in ((.4, 1), (1.97, 1), (3.54, 1), (5.11, 1))] + ([(np.cos(a) * soft * .5, np.sin(a) * soft * .5) for a in (1.2, 2.77, 4.34, 5.9)] if soft > 1 else [])
        for dx, dy in T: x, y = np.clip((q[:, 0] + dx).astype(int), 0, s.K - 1), np.clip((q[:, 1] + dy).astype(int), 0, s.K - 1); r += s.z[y * s.K + x] < q[:, 2] - bias
        return ss(.0, 1., r / len(T))
def render(groups, w, h, eye, at, fov, aa=3, line=2.6, sun=(-.62, .56, .55), rimdir=(.75, .25, -.60), steps=(.40, .60, .022), bg=None):
    """groups [(v, n, on, tri, uv, tex, kind)]: kind 0 cloth, 1 skin, 2 face, -1 lining without outline -> RGBA float picture"""
    W, H = w * aa, h * aa; eye = np.asarray(eye, float); f = unit(np.asarray(at, float) - eye); r = unit(np.cross(f, (0, 1, 0))); u = np.cross(r, f); fl = (H / 2) / np.tan(np.radians(fov) / 2); S = unit(r * sun[0] + u * sun[1] - f * sun[2]); RD = unit(r * rimdir[0] + u * rimdir[1] - f * rimdir[2])
    def proj(v): p = v - eye; z = p @ f; return np.ascontiguousarray(np.stack([W / 2 + (p @ r) / np.maximum(z, 1e-3) * fl, H / 2 - (p @ u) / np.maximum(z, 1e-3) * fl, z], 1).astype(F))
    SH = Shadow(groups, at, S); SF = Shadow([g for g in groups if g[6] != 2], at, S)      # the face itself throws no shadow on the face
    zb = np.full(W * H, 1e9, F); idm = np.full(W * H, -1, np.int32); bc = np.zeros((W * H, 2), F); base = 0; D = []
    for v, n, on, tri, uv, tex, kind in groups:
        tr = np.ascontiguousarray(tri, np.int32); s = proj(v); d = np.stack([on @ r, -(on @ u)], 1); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-5); wv = line * aa * (1 + .38 * (-(on @ S))) * (.86 + .28 * noise(v, 14.)); so = s.copy(); so[:, :2] += (d * wv[:, None]).astype(F)      # ink line: thicker on the shadow side, a little uneven
        if kind >= 0: _L.gbuf(W, H, len(tr), _ip(tr), _fp(so), 2, 1000000000, _cf(.0014), _fp(zb), _ip(idm), _fp(bc))
        _L.gbuf(W, H, len(tr), _ip(tr), _fp(s), 1, base, _cf(0), _fp(zb), _ip(idm), _fp(bc)); D.append((base, v, n, tr, uv, tex, kind)); base += len(tr)
    out = np.zeros((h, w, 4), np.float32); INKL = lin(hexc('#1b1420'))
    for y0 in range(0, h, 48):
        y1 = min(h, y0 + 48); a0, a1 = y0 * aa * W, y1 * aa * W; ids = idm[a0:a1]; bcs = bc[a0:a1]; col = np.zeros((a1 - a0, 4)); m = ids >= 1000000000; col[m, :3] = INKL; col[m, 3] = 1
        for b0, v, n, tr, uv, tex, kind in D:
            i = np.where((ids >= b0) & (ids < b0 + len(tr)))[0]
            if not len(i): continue
            T = tr[ids[i] - b0]; b = np.c_[bcs[i], 1 - bcs[i].sum(1)][..., None]; N = unit((n[T] * b).sum(1)); P = (v[T] * b).sum(1); q = (uv[T] * b).sum(1); K = tex.shape[0]; x = np.clip(q[:, 0] * K - .5, 0, K - 1.001); y = np.clip((1 - q[:, 1]) * K - .5, 0, K - 1.001); xi, yi = x.astype(int), y.astype(int); fx, fy = (x - xi)[:, None], (y - yi)[:, None]; tl = lambda a, c: tex[a, c, :3]; a = lin((tl(yi, xi) * (1 - fx) + tl(yi, xi + 1) * fx) * (1 - fy) + (tl(yi + 1, xi) * (1 - fx) + tl(yi + 1, xi + 1) * fx) * fy)
            hh = (N @ S) * .5 + .5; e = steps[2] * (1.8 if kind == 2 else 1.); m1 = ss(steps[0] - e, steps[0] + e, hh)[:, None]; hi = ss(steps[1] - e, steps[1] + e, hh)[:, None]; lit = 1 - (SF.test(P, .004, 4.5) * FS if kind == 2 else SH.test(P + N * .004, .009) * CS)[:, None]; m1 = m1 * lit; hi = hi * lit
            if kind >= 1: warm = np.array([1.02, .74, .70]); tone = (SHADE * .55 + SUN * .30) * warm * (1 - m1) + SUN * (.80 + .20 * hi) * np.array([1., .97, .94] if kind else 1.) * m1      # skin: only one step, warm shadow
            else: tone = (SHADE * 1.45 * (1 - m1) + MIDC * 1.08 * m1) * (1 - hi) + SUN * hi      # a little more fill light than in the field
            g = (a @ [.3, .59, .11])[:, None]; c = np.maximum(0, g + (a - g) * (1.10 + .16 * (1 - m1))) * tone; V = unit(eye - P); fr = 1 - np.clip((N * V).sum(1), 0, 1); rr = ss(.50, .62, fr) * ss(.05, .35, N @ RD) * (.85 if kind < 1 else .55); c = c + (a * .80 + .12) * lin(hexc('#ffe7bd')) * rr[:, None]; col[i, :3] = c; col[i, 3] = 1
        q = col.reshape(y1 - y0, aa, w, aa, 4).mean((1, 3)); al = np.maximum(q[..., 3:], 1e-6); out[y0:y1, :, :3] = srgb(np.clip(q[..., :3] / al, 0, 1)); out[y0:y1, :, 3] = q[..., 3]
    return out

BOX = {}; FS = CS = 1.      # how strong shadows fall on the face (hats) and on everything else
base = lambda name: name[:-2] if name[-2:] in ('_w', '_s') else name      # seoyun_w = winter clothes, captain_s = summer clothes: same person, same stance
keyof = lambda name: base(name) + {'_w': '_winter', '_s': '_summer'}.get(name[-2:], '')      # line in art.json: <id>_<season>
def builder(name):
    """-> (function that builds the person, folder of the pack). The ten companions from abroad come from tools/g3/chars_more/allies.py"""
    if name.startswith('captain'): return getattr(boss, name), 'boss'
    if name.endswith('_w'):
        import winter; n = name[:-2]; return (winter.WIN.get(n) or winter.guests()[n]), 'ally'
    if name in P: return P[name], 'ally'
    import folk
    if name in folk.FOLK: return folk.FOLK[name], '../../../art/g3hero/folk'
    import runpy; return runpy.run_path(GAMES + '/tools/g3/chars_more/allies.py', run_name='allies')['A'][name], 'allies'
def bust(name, size=2048, h=860, draft=False, clip=None, t=None, mood=None, **cam):
    mood = MOOD.get(base(name), dict(smile=ABROAD.get(base(name), .30), mouth='smile')) if mood is None else mood
    import time; T0 = time.time(); make, fold = builder(name); b = make(); a = b.a; cs, c0, t0 = POSE.get(base(name), ('hero', 'idle', .8)); o = {**CAM.get(base(name), dict(yaw=-27, top=.18, bot=.72, dx=.08)), **CAM.get(name, {}), **cam}; Hh = b.H.H; crown = b.H.world(np.array([[0, 1.0, 0]]))[0, 1]; cut = crown - (1 + o['bot'] + .35) * Hh
    a.parts = [p for p in a.parts if p.v[:, 1].max() > cut and not (p.W[:, b.sk.i('weapon_r')].max() > .5) and not (base(name) == 'captain' and p.name.startswith('cl_'))]; keep = {p.name for p in a.parts}; a.parts = [p for p in a.parts if not p.rect_of or p.rect_of in keep]
    for p in a.parts:
        if p.paint == 'fur': tw, th = p.meta.get('tuft', (.022, .034)); p.meta['tuft'] = (tw * .50, th * .62)      # finer hair for the close view
    a.size = 1024 if draft else size; a.pack().join(); a.ao(60); PC = (getattr(b, 'Paint', None) or APaint)(b.H, b.face, b.col); a.H = b.H; F_ = PC.funcs()
    if mood: f0 = F_['skin_face']; F_['skin_face'] = lambda c, **kw: f0(c, **{**mood, **kw})
    a.paint(F_, 1); pk = Pack(GAMES + f'/g3/assets/chars/{fold}/{name}.json', GAMES + f'/g3/assets/chars/{fold}/{name}.webp'); M, W_ = sim(pk, cs, [dict(plays=[[0, clip or c0, {}]], shots=[1. + (t0 if t is None else t)])]); it = posed(a, M[0]); v, n, on, tri, uv, tex, nl = it
    G_ = []; hc = None
    for k, p in enumerate(a.parts):
        f0 = a.first[k]; s = slice(f0, f0 + len(p.v)); kd = -1 if noline(p) else 2 if p.name == 'head' else 1 if p.name.startswith(('ear', 'neck', 'hand', 'farm')) else 0; vv, nn = v[s], n[s]
        if kd == 2:      # calm light on the face: normals blended with those of an egg
            B = M[0][b.sk.i('head')]; q = b.H.local(p.v); eg = unit(np.stack([q[:, 0] / .36 ** 2, (q[:, 1] - .46) / .60 ** 2, (q[:, 2] - .02) / .42 ** 2], 1)); eg = unit((b.H.world(eg) - b.H.world(np.zeros((1, 3)))) @ B[:, :3].T); fr = ss(.02, .16, q[:, 2]); nn = unit(nn * (1 - .72 * fr[:, None]) + eg * .72 * fr[:, None]); hc = B[:, :3] @ b.H.world(np.array([[0, .52, .0]]))[0] + B[:, 3]
        kk = (1 if draft else 2) if len(p.tri) < 1500 else 1; G_.append((*tess(vv, nn, on[s], uv[s], p.tri.astype(np.int64), kk), tex, kd))
    G_ = [(v_, n_, o_, t_, u_, x_, k_) for (v_, n_, o_, u_, t_, x_, k_) in G_]
    fw = M[0][b.sk.i('head')][:, :3] @ np.array([0, 0, 1.]); y = np.radians(o['yaw']) - np.arctan2(fw[0], fw[2]); d = np.array([-np.sin(y), .05, np.cos(y)]);      # turn measured from where the head points
    top = hc[1] + (.48 + o['top']) * Hh; bot = hc[1] - (.52 + o['bot']) * Hh; c = np.array([hc[0], (top + bot) / 2, hc[2]]) + np.array([np.cos(y), 0, np.sin(y)]) * o.get('dx', 0.) * Hh; fov = 14.; D = (top - bot) / 2 / np.tan(np.radians(fov) / 2); w = int(h * o.get('asp', .97))
    global FS, CS; FS, CS = o.get('fs', 1.), o.get('cs', 1.); im = render(G_, w, h, c + d * D, c, fov, aa=2 if draft else 3, line=2.5 * h / 860); ppm = h / (top - bot); rt = np.array([np.cos(y), 0, np.sin(y)]); hx = w / 2 + (hc - c) @ rt * ppm; hy = h / 2 - (hc[1] + .06 * Hh - c[1]) * ppm; sd = 1.16 * Hh * ppm; BOX[name] = [round(float(q), 3) for q in ((hx - sd / 2) / w, (hy - sd / 2) / h, sd / w, sd / h)]; print(name, 'px/m', round(a.px), 'tris', sum(len(g[3]) for g in G_), round(time.time() - T0, 1), 's'); return im
def brush_edge(im, seed=3):
    """the picture ends below and at its sides like one sweep of a dry brush (as the pictures of the hero do), never with a straight cut"""
    H, W = im.shape[:2]; y, x = np.mgrid[0:H, 0:W]; u = (x + .5) / W * 2 - 1; v = (y + .5) / H + .020 * u; nz = lambda a, b, o: hair_noise((a + o).ravel(), (b + 2.7 * o).ravel()).reshape(H, W)
    s1, s2, s3 = nz(u * 1.7, v * 44, 11 + seed) - .5, nz(u * 4.2, v * 105, 31 + seed) - .5, nz(u * 2.6, 0 * v, 57 + seed) - .5      # long streaks that run sideways, and a slow wave
    a = np.abs(u); lo = .988 - .058 * a ** 3.2 + .030 * s3; sd = .985 + .040 * (nz(0 * u, v * 7, 71 + seed) - .5); d = np.minimum(lo - v, np.where(v > .45, (sd - a) * .75 + .06 * ss(.62, .45, v), 1.)); m = ss(-.0035, .0035, d - .020 + .050 * s1 + .022 * s2); im = im.copy(); im[..., 3] *= m; return im
def save(im, name, game=None, q=86):
    im = brush_edge(np.asarray(im, float), sum(map(ord, name)) % 17)
    a = Image.fromarray(np.round(np.clip(im, 0, 1) * 255).astype(np.uint8), 'RGBA'); a.save(ART + f'/bust_{name}.png')
    if game:      # picture plus the line for the index: {bust, face box, looks}
        os.makedirs(game, exist_ok=True); f = f'{game}/{name}.webp'; a.save(f + '.tmp', 'WEBP', quality=q, alpha_quality=92, method=6); os.replace(f + '.tmp', f); J = f'{game}/art.json'; j = json.load(open(J)) if os.path.exists(J) else {}; j[keyof(name)] = dict(bust=f'../ally/art/{name}.webp', face=BOX[name], ratio=round(a.height / a.width, 3), look='L'); json.dump(j, open(J + '.tmp', 'w'), ensure_ascii=False, indent=0); os.replace(J + '.tmp', J); print(name, os.path.getsize(f) // 1024, 'KB', j[keyof(name)])
    return a
if __name__ == '__main__':
    kw = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); kw = {k: (int(v) if k in ('size', 'h') else float(v) if k not in ('clip',) else v) for k, v in kw.items()}
    for nm in [x for x in sys.argv[1:] if '=' not in x and not x.startswith('-')]: save(bust(nm, draft='--draft' in sys.argv, **kw), nm, GAMES + '/g3/assets/chars/ally/art' if '--game' in sys.argv else None)
