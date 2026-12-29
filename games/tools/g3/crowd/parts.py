"""The pieces a crowd soldier is made of. Every function returns a list of Piece in the stylised rest pose (see kit.py)."""
from kit import *
import functools
HJ = J['head']; HC = np.array([0, HJ[1], .020])      # head joint, axis of the head
def Y(y): return y + DY      # body heights are written as on the real 1.68 m man
P, S2_, S3, NK, HD = 'pelvis', 'spine_02', 'spine_03', 'neck_01', 'head'
def tw(y):
    """weights of the trunk at height y (real man)"""
    if y <= .95: return {P: 1}
    if y <= 1.07: return mix_w({P: 1}, {S2_: 1}, (y - .95) / .12)
    if y <= 1.15: return mix_w({S2_: 1}, {S3: 1}, (y - 1.07) / .08)
    if y <= 1.42: return {S3: 1}
    return mix_w({S3: 1}, {NK: 1}, min(1, (y - 1.42) / .05) * .6)
def skirt_w(k):
    """hem weights, at most two bones and no jump: short hems = pelvis + the thigh of that side (nothing in the middle), long skirts (k >= .7) = both thighs"""
    def f(t):
        x = np.cos(-np.pi / 2 + t * 2 * np.pi); side = 'l' if x > 0 else 'r'
        if k >= .7: q = min(1., abs(x) / .75); q = q * q * (3 - 2 * q); return {'thigh_l': .5 + .5 * q * np.sign(x), 'thigh_r': .5 - .5 * q * np.sign(x)}
        q = min(1., abs(x) / .6); q = q * q * (3 - 2 * q) * k * (1 if np.sin(-np.pi / 2 + t * 2 * np.pi) > -.3 else .55); return {f'thigh_{side}': q, P: 1 - q}
    return f
# ------------------------------------------------------------------ trunk and limbs
def trunk(patch, prof, seg=10, region=1, collar=True, inner=.12, cap=True, front=1.):
    """prof: [(y, rx, rf, rb, options)] from the hem up. options: v, sharp, w, p"""
    R = []; y0, rx, rf, rb, o0 = prof[0]
    if cap: R.append(Ring((0, Y(y0 + (.05 if o0.get('w') else inner)), .01), rx * .84, rf * .84, rb * .84, w=o0.get('w') or tw(y0 + inner), v=0.))      # closes the skirt from below; it moves exactly like the hem, so it never shows through the back
    for i, (y, rx, rf, rb, o) in enumerate(prof): R.append(Ring((0, Y(y), o.get('z', .012)), rx, rf, rb, p=o.get('p', 2.3), w=o.get('w') or tw(y), v=o.get('v'), sharp=o.get('sharp', i == 0), f=o.get('f')))
    vs = [r.v for r in R]
    if all(v is None for v in vs[1:]):      # length -> texture, the inside of the skirt gets the lowest 4 %
        L = np.r_[0, np.cumsum([abs(a[0] - b[0]) + .25 * abs(a[1] - b[1]) for a, b in zip(prof[1:], prof[:-1])])]; L = .05 + .95 * L / L[-1]
        for r, l in zip(R[1 if cap else 0:], L): r.v = l
    return loft(R, seg, patch, (1 if cap else 0, 1 if not collar else 0), region, front=front)
def limb_axes(d, front=(0, 0, 1)):
    d = unit(d); ay = np.asarray(front, float) - np.dot(front, d) * d; ay = unit(ay); ax = np.cross(d, ay); return ax, ay
SH, EL, WR = J['upperarm_l'], J['lowerarm_l'], J['hand_l']; HIP, KN, AN = J['thigh_l'], J['calf_l'], J['foot_l']
def sleeve(patch, r=(.070, .090, .083, .074, .070, .066, .060, .056), end=.93, seg=7, region=1, cap=2, bulge=0.):
    """left sleeve from inside the chest to the cuff; r = radii at 8 places"""
    d1, d2 = unit(EL - SH), unit(WR - EL); q = [(np.array([.085, SH[1] + .008, .004]), np.array([1, -.20, 0.]), {S3: 1}, r[0] * .96), (np.array([.158, SH[1] - .004, .006]), np.array([1, -.50, 0.]), {S3: .45, 'clavicle_l': .55}, r[0] * 1.04), (SH + (.010, -.022, 0), np.array([1, -1.05, 0.]), {'clavicle_l': .35, 'upperarm_l': .65}, r[1] * .93), (lerp(SH, EL, .30), d1, {'upperarm_l': 1}, r[2]), (lerp(SH, EL, .66), d1, {'upperarm_l': 1}, r[3]), (EL, unit(d1 + d2), {'upperarm_l': .5, 'lowerarm_l': .5}, r[4]), (lerp(EL, WR, .34), d2, {'lowerarm_l': 1}, r[5]), (lerp(EL, WR, .72), d2, {'lowerarm_l': .5, 'lowerarm_twist_01_l': .5}, r[6]), (lerp(EL, WR, end), d2, {'lowerarm_twist_01_l': 1}, r[7])]
    R = []
    for i, (c, d, w, rr) in enumerate(q):
        ax, ay = limb_axes(d); ry = rr * (1.10 if i < 3 else 1.02); R.append(Ring(c, rr, ry, ry, ax=ax, ay=ay, p=2.05, w=w))
    a = loft(R, seg, patch, (0, cap), region); return [a, a.mirror()]
def leg(patch, r=((.100, .118), (.106, .116), (.094, .100), (.076, .082), (.082, .088), (.066, .072)), ys=(.815, .70, .56, .435, .345, .275), seg=7, region=1, cap=0, out=0.):
    """left trouser leg from the crotch down. r = (side, front) radii at heights ys (already with the short legs)"""
    R = []; w = [{P: .6, 'thigh_l': .4}, {'thigh_l': 1}, {'thigh_l': 1}, {'thigh_l': .5, 'calf_l': .5}, {'calf_l': 1}, {'calf_l': 1}, {'calf_l': 1}]
    for i, y in enumerate(ys):
        c = lerp(HIP, KN, (HIP[1] - y) / (HIP[1] - KN[1])) if y > KN[1] else lerp(KN, AN, (KN[1] - y) / (KN[1] - AN[1])); c = c.copy(); c[0] -= .012 if i == 0 else 0; c[0] += out if 0 < i < 3 else 0; a, b = r[i]; ww = {'thigh_l': 1} if y > KN[1] + .05 and i else {'calf_l': 1} if y < KN[1] - .05 else w[i] if i in (0, 3) else {'thigh_l': .5, 'calf_l': .5}
        R.append(Ring(c, a, b, b, p=2.2, w=ww))
    q = loft(R[::-1], seg, patch, (cap, 0), region); return [q, q.mirror()]
def boot(patch, top=.33, r=((.072, .080), (.064, .072), (.054, .062)), ys=None, seg=7, foot='boot', region=0, sole=.02):
    """shaft (or puttee, or sock) and shoe"""
    ys = ys or (top, (top + .13) / 2 + .02, .125); R = []
    for y, (a, b) in zip(ys, r):
        c = lerp(KN, AN, (KN[1] - y) / (KN[1] - AN[1])); R.append(Ring(c, a, b, b, p=2.2, w={'calf_l': 1} if y > .16 else {'calf_l': .5, 'foot_l': .5}, v=.45 + .55 * (y - ys[-1]) / (ys[0] - ys[-1])))
    q = [loft(R[::-1], seg, patch, (0, 1), region)]; k = FOOT; x0 = AN[0] + .004; F = []
    Z = [(-.066, .030, .060, .046), (-.046, .044, .094, .050), (.010, .046, .118, .0), (.075, .052, .078, 0), (.135, .054, .058, 0), (.178, .034, .038, 0)]      # z, half width, height
    for i, (z, a, h, _) in enumerate(Z):
        z, a, h = z * k, a * k, h * (1.06 if i == 2 else 1.1) * (1 if foot == 'boot' else .94); F.append(Ring((x0 + (.006 if i > 2 else 0), h / 2, AN[2] + z), a, h / 2, h / 2, ax=(1, 0, 0), ay=(0, 1, 0), p=2.9, w={'foot_l': 1} if z < .09 else {'foot_l': .45, 'ball_l': .55} if z < .13 else {'ball_l': 1}, v=.42 * (z - Z[0][0] * k) / ((Z[-1][0] - Z[0][0]) * k)))
    q.append(loft(F, 8 if seg > 6 else 6, patch, (1, 1), region)); return q + [x.mirror() for x in q]
@functools.lru_cache(None)
def _fist():
    m = people.mesh('man_kr', 'far', ('hands',)); from skin import lbs; F = hc.close_hands(R0, ('support', 'grip')); v = lbs(m['v'], m['W'], F); return v, m['tri'], m['uv']
def hands(patch='skin', region=3, scale=HAND):
    """the closed fists of the shared body, a little larger"""
    v, tri, _ = _fist(); out = []
    for s, sg in (('l', 1), ('r', -1)):
        k = v[:, 0] * sg > 0; idx = -np.ones(len(v), int); idx[k] = np.arange(k.sum()); t = idx[tri[k[tri].all(1)]]; h0 = R0.P[IDX[f'hand_{s}']]; q = v[k]; a = q @ q2m(R0.Q[IDX[f'hand_{s}']]); q = (q - h0) * scale + J[f'hand_{s}']; loc = (v[k] - h0) @ q2m(R0.Q[IDX[f'hand_{s}']]); keep = loc[:, 1] > -.045; t = t[keep[t].all(1)]
        ids = weld(q, 1e-4); n = normals(q, t, ids); c = q.mean(0); n = unit(n * .7 + unit(q - c) * .5); uv = np.c_[np.clip(.5 + loc[:, 0] * 8 * (1 if s == 'l' else 1), .02, .98), np.clip(1 - (loc[:, 1] + .02) / .16, .02, .98)]; W = np.repeat(wts({f'hand_{s}': 1}), len(q), 0); out.append(Piece(q, n, uv, t, W, patch, region))
    return out
# ------------------------------------------------------------------ head
def _cast(v, tri, o, d):
    a, b, c = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]; e1, e2 = b - a, c - a; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-12; f = 1 / np.where(ok, det, 1); s = o - a; u = f * (s * h).sum(1); q = np.cross(s, e1); w = f * (q * d).sum(1); t = f * (e2 * q).sum(1); k = ok & (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (t > 1e-6); return t[k].max() if k.any() else np.nan
HTS = np.array([0, .14, .255, .355, .435, .5, .565, .645, .745, .86, 1.])
HYS = (-.120, -.070, -.050, -.026, .010, .042, .064, .098, .128)      # neck, under the jaw, chin, mouth, nose tip, eyes, brow, forehead, top
@functools.lru_cache(None)
def head_rings(who='man_kr'):
    m = people.mesh(who, 'near', ('head',)); v, tri = m['v'], m['tri']; h = R0.P[IDX['head']]; o = []
    for yo in HYS:
        a = -np.pi / 2 + HTS * 2 * np.pi; z0 = .016 if yo > -.06 else .020; r = []
        for x in a:
            q = [_cast(v, tri, np.array([0, h[1] + yo + e, z0]), np.array([np.cos(x), 0, np.sin(x)])) for e in ((-.004, 0, .004) if yo != .010 else (0,))]; r.append(np.nanmean(q) if np.isfinite(q).any() else np.nan)
        r = np.array(r); k = np.isfinite(r); r = np.interp(HTS, HTS[k], r[k]) if k.sum() > 1 else np.full(len(HTS), .06); r = (r + r[::-1]) / 2; o.append(r)
    return np.array(o)
def head(patch='head_kr', who='man_kr', top=False, region=3, jaw=1.):
    """head from a ray-cast real head, 10 x 6 (8 with the bare skull); the texture gives the face most of its width"""
    H = head_rings(who); R = []; n = len(HYS) if top else 8; vs = np.interp(HYS, [-.12, -.07, .128, .16], [0, .10, .94, 1.])
    for i in range(n):
        yo = HYS[i]; r = H[i].copy()
        if i == 4: r[5] += .006      # nose
        if i == 5: r[5] -= .004; r[4] -= .004; r[6] -= .004
        if i in (2, 3): r[3] *= jaw; r[7] *= jaw
        k = HEAD if i else 1.05; c = np.array([0, HJ[1] + yo * HEAD * (1 if i else .95), .016 * 1 + (.047 - .016) * (1 - HEAD) * .35]); w = {NK: 1} if i == 0 else {HD: 1}; z0 = .016 if yo > -.06 else .020
        R.append(Ring(c, 1, 1, 1, p=2, w=w, v=vs[i], d=(lambda t, r=r * k: np.outer(np.cos(-np.pi / 2 + t * 2 * np.pi) * (r - 1), (1, 0, 0)) + np.outer(np.sin(-np.pi / 2 + t * 2 * np.pi) * (r - 1), (0, 0, 1)))))
    q = loft(R, 0, patch, (0, 1), region, ts=HTS, front=1.75); c = np.array([0, HJ[1] + .03 * HEAD, .015]); e = unit((q.v - c) * np.array([1.1, .55, .9])); k = (q.v[:, 1] > HJ[1] - .06 * HEAD)[:, None]; q.n = np.where(k, unit(q.n * .55 + e * .6), q.n); return [q]
def hring(yo, rx, rf, rb, x=0., z=0., **k):
    """ring around the head: yo above the head joint and radii as on a real head"""
    return Ring((x, HJ[1] + yo * HEAD, HC[2] + z), rx * HEAD, rf * HEAD, rb * HEAD, w={HD: 1}, **k)
# ------------------------------------------------------------------ weapons: built in the socket frame (Z = muzzle, Y = up, origin = right hand)
WR_ = q2m(S.Q[IDX['weapon_r']]); WT = J['weapon_r']
THICK, LONG, STOCK = 1.36, 1.06, .74      # weapons are drawn stouter than real ones
def on_weapon(ps):
    for p in ps: p.v = (p.v * np.c_[np.full(len(p.v), THICK), np.full(len(p.v), THICK * .96), np.where(p.v[:, 2] > 0, LONG, STOCK)] - (0, .03 * (THICK - 1), 0)) @ WR_.T + WT; p.n = p.n @ WR_.T; p.W = np.repeat(wts({'weapon_r': 1}), len(p.v), 0)
    return ps
def zloft(rows, seg, patch, cap=(1, 1), p=2.4, **k):
    """rows (z, y centre, half width x, half height y, v)"""
    return loft([Ring((r[5] if len(r) > 5 else 0, r[1], r[0]), r[2], r[3], r[3], ax=(1, 0, 0), ay=(0, 1, 0), p=p, w={'weapon_r': 1}, v=r[4] if len(r) > 4 else None, sharp=len(r) > 6) for r in rows], seg, patch, cap, **k)
