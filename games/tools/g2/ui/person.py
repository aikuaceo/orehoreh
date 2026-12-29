"""People for studio.py: skin, eyes, hair, helmet with net and leaves, field clothes, straps. All coordinates glTF space (Y up, the person faces +Z, left side +X)."""
from studio import *
from scipy.spatial import cKDTree
SKIN = {'mid': lin(196, 150, 118), 'tan': lin(178, 130, 98), 'fair': lin(214, 170, 142)}
def expr(**k):      # expression units of the asian set, both sides
    o = {}
    for a, w in k.items():
        a = a.replace('_', '-')
        for n in ([f'expression/units/asian/{a.replace("LR", sd)}' for sd in ('left', 'right')] if 'LR' in a else [f'expression/units/asian/{a}']): o[n] = w
    return o
CAST = {
 # 노을 하사: 서른 중반, 볕에 탄 얼굴, 침착한 눈
 'noeul': dict(h=1.70, skel='man', macro=people._m(age=.60, muscle=.62, weight=.38), detail={**people.ARM, 'head/head-rectangular': .35, 'chin/chin-width-incr': .25, 'chin/chin-jaw-drop-incr': .15, '*cheek/cheek-bones-incr': .35, '*cheek/cheek-volume-decr': .35, 'nose/nose-hump-incr': .25, 'mouth/mouth-laugh-lines-in': .3, '*eyes/eye-height2-decr': .15, **expr(eyebrows_LR_down=.35, mouth_compression=.25, mouth_corner_puller=.22, eye_LR_slit=.18)}),
 # 도담 중위: 스물아홉, 반듯한 정찰대장
 'dodam': dict(h=1.74, skel='man', macro=people._m(age=.50, muscle=.62, weight=.40), detail={**people.ARM, 'head/head-oval': .3, 'chin/chin-prominent-incr': .25, 'nose/nose-greek-incr': .2, 'eyebrows/eyebrows-angle-up': .2, '*cheek/cheek-bones-incr': .15, 'neck/neck-scale-horiz-incr': .1, **expr(eyebrows_LR_down=.22, mouth_compression=.2)}),
 # 새벽 상병: 스무 살, 앳된 통신병
 'saebyeok': dict(h=1.67, skel='man', macro=people._m(age=.40, muscle=.5, weight=.42), detail={**people.ARM, 'head/head-round': .4, '*cheek/cheek-volume-incr': .25, 'mouth/mouth-scale-vert-incr': .1, '*eyes/eye-scale-incr': .18, '*ears/ear-wing-incr': .25, **expr(eyebrows_LR_inner_up=.35, mouth_corner_puller=.1, eye_LR_opened_up=.12)}),
 # 아름 중위: 스물여덟, 간호장교
 'areum': dict(h=1.60, skel='woman', macro=people._m(gender=0., age=.47, muscle=.48, weight=.40, height=.55, proportions=.8, cup=.42), detail={'arms/measure-upperarm-length-incr': .45, 'head/head-oval': .45, '*eyes/eye-scale-incr': .10, 'chin/chin-width-decr': .15, **expr(mouth_corner_puller=.22, eyebrows_LR_inner_up=.12)}),
 # 참매: 뒷모습만 나온다
 'chammae': dict(h=1.72, skel='man', macro=people._m(age=.5, muscle=.66, weight=.42), detail={**people.ARM}),
}
people.PEOPLE.update(CAST)

def soft(name, f):
    """one failing part must not cost the whole picture"""
    try: return f()
    except Exception as e:
        import traceback; print('!!', name, repr(e), traceback.format_exc().splitlines()[-3][:160], flush=True)
class Dude:
    def __init__(s, key, clip=None, t=0., yaw=0., pitch=0., roll=0., twist=0., arms=0.):
        """yaw pitch roll = turn of the head in degrees (yaw + = to the person's left), twist = turn of the chest"""
        s.key = key; s.p = p = people.get(key); s.R = p.rig; s.v = p.v; s.W = p.W; lq = s.R.lq.copy()[None]; pel = None; wpn = None
        if clip: a = clips.build(clip, s.R); i = min(int(t * a.fps), len(a.t) - 1); lq = a.lq[i:i + 1].copy(); pel = a.pel[i:i + 1]; wpn = None if a.wpn is None else a.wpn[i:i + 1]
        def add(b, y, p_, r):
            i = IDX[b]; P, Q = s.R.fk(lq, pel, wpn=wpn); w = Q[0, i]; ch = Q[0, IDX['spine_03']]; ref = qmul(ch, qinv(s.R.Q[IDX['spine_03']])) if b != 'spine_03' else np.array([0, 0, 0, 1.])
            d = qmul(ref, qmul(ypr(y, p_, r), qinv(ref))); par = PARENT[i]; lq[0, i] = qmul(qinv(Q[0, par]), qmul(d, w))
        if twist: add('spine_02', twist, 0, 0)
        if yaw or pitch or roll: add('neck_01', yaw * .4, pitch * .4, roll * .5); add('head', yaw * .6, pitch * .6, roll * .5)
        s.P, s.Q = (x[0] for x in s.R.fk(lq, pel, wpn=wpn)); s.M = s.R.skin_mats(s.P[None], s.Q[None])[0]; s.vp = skin.lbs(s.v, s.W, s.M); s.hi = IDX['head']; s.k = people.head_scale(key) if hasattr(people, 'head_scale') else 1.
        J = lambda n: mh.cube(s.v, n); s.eL, s.eR = J('joint-l-eye'), J('joint-r-eye'); s.eye = (s.eL + s.eR) / 2; s.f = mh.faces('body'); s.nr = s._normals(s.v)
    def swivel(s, side, deg):
        """turn the elbow about the line shoulder-wrist (+ = down for the right arm in an aiming pose); hand and weapon stay"""
        ids = [IDX[n + side] for n in ('upperarm_', 'upperarm_twist_01_', 'lowerarm_', 'lowerarm_twist_01_')]; a = s.P[ids[0]].copy(); w = s.P[IDX['hand_' + side]]; q = qaxis(unit(w - a), deg)
        for i in ids: s.P[i] = a + qrot(q, s.P[i] - a); s.Q[i] = qmul(q, s.Q[i])
        i = ids[3]; ax = unit(w - s.P[ids[2]]); s.Q[i] = qmul(qaxis(ax, -deg * .55), s.Q[i]); s.M = s.R.skin_mats(s.P[None], s.Q[None])[0]; s.vp = skin.lbs(s.v, s.W, s.M); return s
    def head(s, x): return skin.lbs(np.asarray(x, float).reshape(-1, 3), np.eye(NB)[np.full(np.asarray(x).reshape(-1, 3).shape[0], s.hi)], s.M).reshape(np.shape(x))      # rest -> posed, rigid with the head
    def headn(s, n): return np.asarray(n) @ s.M[s.hi][:, :3].T
    def _normals(s, v): f = s.f; n = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); o = np.zeros_like(v); [np.add.at(o, f[:, k], n) for k in range(4)]; return unit(o)
    def tree(s, posed=True):
        v = s.vp if posed else s.v; m = (s.v[s.f].mean(1)[:, 1] > .9 * s.R.height / 1.68); return BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(i) for i in q) for q in s.f[m]])

    # ------------------------------------------------ skin, eyes, brows
    def body(s, tone='mid', beard=0., dirt=.5, subsurf=2, cut=.060, hands=True, blush=1., lips=(.46, .24, .19), lipk=.55):
        v = s.v; h = s.eye; k = s.k; jn = s.R.P[IDX['neck_01']]; hw = s.W[:, [IDX[n] for n in NAMES if n.startswith(('hand', *FING))]].sum(1); ok = (v[:, 1] > jn[1] - cut) & (np.abs(v[:, 0]) < .16)
        if hands: ok |= hw > .4
        ok[mh.rng('body').max() + 1:] = False; f = s.f[ok[s.f].all(1)]
        g = lambda c, r, sq=(1, 1, 1): np.exp(-(((v - np.asarray(c)) * np.asarray(sq) / (r * k)) ** 2).sum(1)); nose = v[np.where((np.abs(v[:, 0]) < .004) & (v[:, 1] > h[1] - .06 * k) & (v[:, 1] < h[1] - .02 * k))[0]]; tip = nose[nose[:, 2].argmax()]
        red = .8 * g(tip, .014) + .5 * sum(g((sg * .038 * k, h[1] - .040 * k, h[2] + .005), .024) for sg in (1, -1)) + .9 * sum(g((sg * .078 * k, h[1] - .015 * k, h[2] - .085 * k), .030) for sg in (1, -1)) + .3 * g((0, h[1] - .10 * k, h[2] + .02), .02)
        dark = .9 * sum(g((e[0] + sg * .002, e[1] - .014 * k, e[2] + .02), .011, (.62, 1.5, .7)) for e, sg in ((s.eL, 1), (s.eR, -1))) + .75 * sum(g((e[0], e[1] + .010 * k, e[2] + .015), .009, (.6, 1.4, .7)) for e in (s.eL, s.eR))
        y = (v[:, 1] - h[1]) / k; z = (v[:, 2] - h[2]) / k; x = np.abs(v[:, 0]) / k; st = lambda t, a, b: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1)); mz = -.078
        bd = st(y, -.045, -.066) * st(y, -.150, -.122) * st(z, -.085, -.05) * (1 - .92 * np.exp(-(((y - mz) / .010) ** 2 + (x / .026) ** 2))) * (1 - .8 * st(x, .03, .012) * st(y, -.052, -.043)); lo = (x > .035) & (y > -.07); bd = np.where(lo, bd * st(y, -.035, -.075), bd)
        uv = np.zeros((len(v), 2)); fu = mh.face_uv('body'); T = mh.base(); 
        m = M('skin', rough=.47, spec=.42); base = SKIN[tone]; n1 = m.noise(28, 5, .6); n2 = m.noise(140, 3, .6); c = m.mix(m.ramp(n1, .3, .7), tuple(np.array(base) * .90), tuple(np.array(base) * 1.07)); c = m.mix(m.math('MULTIPLY', m.attr('red'), .50 * blush), c, tuple(np.array(base) * (1.05, .58, .50))); c = m.mix(m.math('MULTIPLY', m.attr('dark'), .42), c, tuple(np.array(base) * (.50, .38, .36)))
        lm = m.attr('lip'); c = m.mix(m.math('MULTIPLY', lm, lipk), c, tuple(np.array(base) * 0 + np.array(lips) * np.mean(base) / .30))
        if beard: dots = m.ramp(m.vor(900), .10, .32, 1, 0); b_ = m.math('MULTIPLY', m.attr('beard'), m.math('ADD', m.math('MULTIPLY', dots, .75), .35)); c = m.mix(m.math('MULTIPLY', b_, beard), c, (.030, .026, .026))
        if dirt: d_ = m.math('MULTIPLY', m.ramp(m.noise(11, 6, .68, dist=1.2), .52, .74), .55 * dirt); c = m.mix(d_, c, (.115, .085, .058))
        sh = m.ramp(m.noise(60, 4, .6), .3, .75, .40, .58); oil = m.math('SUBTRACT', sh, m.math('MULTIPLY', m.attr('oil'), .13)); m.set(Base_Color=c, Roughness=m.mix(lm, oil, (.46, .46, .46)))
        pore = m.math('ADD', m.math('MULTIPLY', m.ramp(m.vor(480), 0, .5), .6), m.math('ADD', m.math('MULTIPLY', m.noise(210, 4, .7), .9), m.math('MULTIPLY', m.noise(46, 5, .7), 1.6))); m.set(Normal=m.bump(pore, .00085, .8), Subsurface_Weight=.10, Subsurface_Scale=.007); m.p.inputs['Subsurface Radius'].default_value = (1, .32, .18)
        lipm = s._mask('lips'); oil_ = g((0, h[1] + .045 * k, h[2] + .02), .030) + g(tip, .016) + .6 * sum(g((sg * .034 * k, h[1] - .018 * k, h[2] + .016), .014) for sg in (1, -1))
        return mesh('skin', s.vp, f, m, attrs=dict(red=red, dark=dark, beard=np.clip(bd, 0, 1), lip=lipm, oil=np.clip(oil_, 0, 1)), subsurf=subsurf)
    def _mask(s, name):
        """per-vertex value of an MPFB mask picture (white = part)"""
        from PIL import Image
        im = np.asarray(Image.open(mh.SRC + f'/textures/mpfb_{name}.jpg').convert('L'), float) / 255; f = s.f; u = np.asarray(mh.face_uv('body')); T = np.asarray(mh.base()['vt'] if 'vt' in mh.base() else mh.base()['uv']); t = T[u.reshape(-1)]; px = im[np.clip(((1 - t[:, 1]) * (im.shape[0] - 1)).astype(int), 0, im.shape[0] - 1), np.clip((t[:, 0] * (im.shape[1] - 1)).astype(int), 0, im.shape[1] - 1)]
        o = np.zeros(len(s.v)); np.maximum.at(o, f.reshape(-1), px); return o
    def eyes(s, look=(0, 0), iris=(.040, .017, .008), wet=True):
        """look = (yaw, pitch) of the gaze in degrees relative to the head"""
        for e, grp in ((s.eL, 'helper-l-eye'), (s.eR, 'helper-r-eye')):
            q = mh.rng(grp); c = (s.v[q].min(0) + s.v[q].max(0)) / 2; r = (s.v[q].max(0) - s.v[q].min(0))[0] / 2; u, w = np.meshgrid(np.linspace(0, np.pi, 33), np.linspace(0, 2 * np.pi, 48, endpoint=False), indexing='ij'); d = np.stack([np.sin(u) * np.cos(w), np.sin(u) * np.sin(w), np.cos(u)], -1); bul = 1 + .045 * np.exp(-(u / .42) ** 4); L = (d * bul[..., None] * r).reshape(-1, 3)
            f = [(i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j) for i in range(32) for j in range(48)]; a = u.reshape(-1); g = q2m(ypr(look[0], look[1], 0)); v = s.head(c + L @ g.T); at = np.degrees(a)
            m = M('eye', rough=.35, spec=.5); A = m.attr('ang'); W = m.attr('wv'); fib = m.noise(3.2, 6, .8, v=m._comb(m, W, A) if hasattr(m, '_comb') else None); sc = m.mix(m.ramp(A, 30, 80), (.70, .655, .62), (.50, .30, .26)); ir = m.mix(m.ramp(fib, .35, .65), tuple(np.array(iris) * .6), tuple(np.array(iris) * 2.4)); ir = m.mix(m.ramp(A, 19, 24.5), ir, (.006, .004, .003)); col = m.mix(m.ramp(A, 23.5, 26.5), ir, sc); col = m.mix(m.ramp(A, 8.6, 9.8, 1, 0), col, (.001, .001, .001))
            m.set(Base_Color=col, Coat_Weight=1., Coat_Roughness=.02, Coat_IOR=1.38, Subsurface_Weight=.05, Subsurface_Scale=.004); mesh('eye', v, f, m, attrs=dict(ang=at, wv=w.reshape(-1)), subsurf=1)
    def lashes(s, amount=1.):
        T = s.tree(False); P = []; rng = np.random.default_rng(2)
        for sd, e in (('l', s.eL), ('r', s.eR)):
            for g, up, ln in ((f'helper-{sd}-eyelashes-2', 1, .0075), (f'helper-{sd}-eyelashes-1', -1, .0035)):
                try: i = mh.rng(g)
                except KeyError: continue
                a = s.v[i]; x0, x1 = a[:, 0].min(), a[:, 0].max(); n = int(90 * amount) if up > 0 else int(45 * amount)
                for x in rng.uniform(x0 + .001, x1 - .0005, n):
                    near = a[np.argsort(np.abs(a[:, 0] - x))[:6]]; b = near[near[:, 2].argmin()]; b = np.array([x, b[1], b[2] - .0008]); out = np.sign(e[0]) * (x - e[0]) * 18; d = unit(np.array([np.sign(e[0]) * out * 1.2 + rng.normal(0, .12), up * (.25 + rng.normal(0, .06)), 1.])); L = ln * rng.uniform(.7, 1.1); t = np.linspace(0, 1, 5)[:, None]; P.append(b + d * L * t + np.array([0, up * .55, -.15]) * L * t ** 2)
        m = M('lash', rough=.5, color=(.008, .006, .005)); return strands('lash', s.head(np.array(P)), .00006, m)
    def brows(s, n=330, thick=.000085, col=(.010, .008, .007), arch=.0, w=1., up=0.):
        T = s.tree(False); rng = np.random.default_rng(5); P = []; k = s.k
        for sg, e in ((1, s.eL), (-1, s.eR)):
            for _ in range(n):
                u = rng.beta(1.15, 1.25); x = (.0125 + .037 * u) * k; wid = np.interp(u, [0, .15, .55, 1], [.0040, .0050, .0044, .0013]) * w; y0 = e[1] + (.0205 + up + (.0050 + arch) * np.sin(min(u / .68, 1) * np.pi / 2) - .0075 * max(u - .62, 0) / .38) * k; y = y0 + rng.uniform(-1, 1) * wid; hit = T.ray_cast(Vector((sg * x, y, 1.)), Vector((0, 0, -1)))
                if hit[0] is None: continue
                b, nn = np.array(hit[0]), np.array(hit[1]); nn = nn if nn[2] > 0 else -nn; d = np.array([sg * np.interp(u, [0, .2, 1], [.25, .9, 1.]), np.interp(u, [0, .2, .6, 1], [1., .55, .10, -.45]) + (y0 - y) / wid * .25, 0]) + rng.normal(0, .14, 3); d = unit(d - nn * (d @ nn)); L = rng.uniform(.0052, .0088) * k; t = np.linspace(0, 1, 5)[:, None]; P.append(b - nn * .0004 + d * L * t + nn * (.0016 * np.sin(t * np.pi * .8)))
        m = M('brow', rough=.6, color=col, spec=.3); return strands('brow', s.head(np.array(P)), thick, m)
    def hair(s, line='short', n=9000, length=.008, col=(.010, .008, .007), rad=.00007, below=None, seed=3):
        """short hair that shows under a helmet or cap; below = rest height (metres over the eyes) under which hair is drawn"""
        v, f = s.v, s.f; k = s.k; c = v[f].mean(1); h = s.eye; x, y, z = np.abs(c[:, 0]) / k, (c[:, 1] - h[1]) / k, (c[:, 2] - h[2]) / k; wd = s.W[f].mean(1)[:, s.hi] > .5
        edge = np.where(z > -.045, .060 - .40 * np.maximum(x - .032, 0), np.where(z > -.090, np.interp(z, [-.090, -.045], [-.022, .040]), np.interp(z, [-.17, -.115, -.090], [-.070, -.045, -.022]))); ear = (np.abs(z + .092) < .030) & (np.abs(y + .012) < .034) & (x > .066)
        ok = wd & (y > edge) & ~ear
        if below is not None: ok &= y < below
        fi = np.where(ok)[0]; a = np.linalg.norm(np.cross(v[f[fi, 2]] - v[f[fi, 0]], v[f[fi, 3]] - v[f[fi, 1]]), axis=1); rng = np.random.default_rng(seed); pick = rng.choice(fi, n, p=a / a.sum()); u, w = rng.random((2, n, 1)); q = v[f[pick]]; P = (q[:, 0] * (1 - u) + q[:, 1] * u) * (1 - w) + (q[:, 3] * (1 - u) + q[:, 2] * u) * w; N = unit(s.nr[f[pick]].mean(1)); cy = (P[:, 1] - h[1]) / k; cz = (P[:, 2] - h[2]) / k
        dn = np.stack([np.zeros(n), np.full(n, -1.), np.where(cz < -.09, -.1, -.35)], 1) + rng.normal(0, .22, (n, 3)); dn = unit(dn - N * (dn * N).sum(1, keepdims=True)); fade = np.clip((cy - np.interp(cz, [-.17, -.115, -.09, -.045], [-.070, -.045, -.022, .040])) / .035, .25, 1); L = (length * fade * rng.uniform(.75, 1.15, n))[:, None, None]; t = np.linspace(0, 1, 5)[None, :, None]; Q = P[:, None] + L * t * (N[:, None] * (.75 - .45 * t) + dn[:, None] * (.45 + .55 * t))
        m = M('hair', rough=.42, color=col, spec=.45); return strands('hair', s.head(Q), rad, m)

    def bob(s, n=13000, end=-.118, top=.050, col=(.012, .008, .006), rad=.00008, seed=4):
        """straight hair cut at the jaw, tucked behind the ears and turned in at the ends"""
        v, f = s.v, s.f; k = s.k; h = s.eye; c = v[f].mean(1); x, y, z = np.abs(c[:, 0]) / k, (c[:, 1] - h[1]) / k, (c[:, 2] - h[2]) / k; wd = s.W[f].mean(1)[:, s.hi] > .5
        edge = np.where(z > -.045, .050 - .30 * np.maximum(x - .036, 0), np.where(z > -.090, np.interp(z, [-.090, -.045], [-.004, .034]), np.interp(z, [-.17, -.115, -.090], [-.060, -.035, -.004]))); fi = np.where(wd & (y > edge) & (y < top) & (z < -.020))[0]; a = np.linalg.norm(np.cross(v[f[fi, 2]] - v[f[fi, 0]], v[f[fi, 3]] - v[f[fi, 1]]), axis=1); rng = np.random.default_rng(seed); pick = rng.choice(fi, n, p=a / a.sum()); u, w = rng.random((2, n, 1)); q = v[f[pick]]; pos = (q[:, 0] * (1 - u) + q[:, 1] * u) * (1 - w) + (q[:, 3] * (1 - u) + q[:, 2] * u) * w
        reg = np.where((v[:, 1] > h[1] - .19 * k) & (s.W[:, s.hi] + s.W[:, IDX['neck_01']] > .5))[0]; T = cKDTree(v[reg]); lay = rng.beta(1.4, 1.8, n) * .019 * k + .002; e = h[1] + (end + rng.normal(0, .006, n)) * k; m_ = 18; st = (pos[:, 1] - e) / m_; Q = [pos.copy()]
        for i in range(1, m_ + 1):
            rz = (pos[:, 2] - h[2]) / k; tuck = np.clip((rz + .112) / .05, 0, 1); d = np.stack([np.zeros(n), np.full(n, -1.), -1.7 * tuck], 1); pos = pos + d * st[:, None]; dd, ii = T.query(pos); nn = s.nr[reg[ii]]; nn = unit(nn * [1, .25, 1]); dist = ((pos - v[reg[ii]]) * nn).sum(1); want = lay * min(1., i / 5); pos = pos + nn * np.clip(want - dist, 0, .03)[:, None]
            if i > m_ - 5: pos = pos - nn * (.0011 * (i - m_ + 5)) * k
            pos = pos + rng.normal(0, .00035, (n, 3)); Q.append(pos.copy())
        Q = np.stack(Q, 1); Q[:, 1:-1] = Q[:, 1:-1] * .5 + (Q[:, :-2] + Q[:, 2:]) * .25; m = M('hair', rough=.36, color=col, spec=.5); return strands('bob', s.head(Q), rad, m)

    # ------------------------------------------------ M1 helmet
    def helmet(s, net=True, leaves=60, scrim=40, strap='chin', tilt=(4., 0.), up=0., seed=1, mud=.5, col=lin(78, 80, 58), white=False, grass=0, k=1.):
        """tilt = (pitch forward, roll). Returns a function surf(phi, s, off) in rest space"""
        r = np.random.default_rng(seed); c = np.array([0, s.eye[1] + (.040 + up) * s.k, s.eye[2] - .078 * s.k]); A, B_, H = .1400 * k * s.k, .1190 * k * s.k, .1360 * k * s.k; rot = q2m(ypr(0, tilt[0], tilt[1]))
        def shell(ph, t, off=0.):      # ph 0 = front (+Z), t 0 = top .. 1 = rim
            ph, t = np.broadcast_arrays(np.asarray(ph, float), np.asarray(t, float)); th = t * np.pi / 2; sx, cz = np.sin(ph), np.cos(ph); ra = 1 / np.sqrt((sx / B_) ** 2 + (cz / A) ** 2); prof = np.sin(th) ** .93; y = H * np.cos(th) ** .96; low = -.022 * np.exp(-((np.abs(ph) - 1.75) / .62) ** 2) - .012 * np.exp(-((np.abs(ph) - np.pi) / .7) ** 2) + .006 * np.exp(-(ph / .5) ** 2); q = np.clip((t - .80) / .20, 0, 1); y = y + low * np.clip((t - .55) / .45, 0, 1) ** 1.6 - .006 * q ** 2; fl = (.024 * np.exp(-(ph / .62) ** 2) + .009 + .008 * np.exp(-((np.abs(ph) - np.pi) / .8) ** 2)) * q ** 1.9; R_ = ra * prof + fl; p = np.stack([R_ * sx, y, R_ * cz], -1)
            if np.any(off):
                e = 1e-3; a = shell(ph + e, np.maximum(t, .02)) - shell(ph - e, np.maximum(t, .02)); b = shell(ph, np.minimum(np.maximum(t, .02) + e, 1)) - shell(ph, np.maximum(t, .02) - e); n = unit(np.cross(b, a)); n = np.where((t < .03)[..., None], [0, 1, 0], n); p = p + n * np.asarray(off)[..., None] if np.ndim(off) else p + n * off
            return p
        put = lambda p: s.head(c + np.asarray(p) @ rot.T); s.hshell = shell; s.hput = put; s.hc = c; s.hrot = rot
        nu, nt = 96, 34; ph, t = np.meshgrid(np.linspace(-np.pi, np.pi, nu, endpoint=False), np.linspace(.0, 1, nt) ** .9, indexing='ij'); v = put(shell(ph, t)).reshape(-1, 3); f = [(i * nt + j, i * nt + j + 1, ((i + 1) % nu) * nt + j + 1, ((i + 1) % nu) * nt + j) for i in range(nu) for j in range(nt - 1)]; m = M('steel', rough=.72, spec=.35)
        gr = m.noise(900, 2, .6); big = m.noise(9, 6, .65); cc = m.mix(m.ramp(big, .35, .72), tuple(np.array(col) * .72), tuple(np.array(col) * 1.25)); scr = m.ramp(m.noise(34, 8, .8, dist=.6), .66, .72); cc = m.mix(m.math('MULTIPLY', scr, .5), cc, (.16, .15, .13)); cc = m.mix(m.math('MULTIPLY', m.ramp(m.noise(6, 7, .7), .50, .68), mud), cc, (.10, .075, .05)); m.set(Base_Color=cc, Roughness=m.ramp(scr, 0, 1, .74, .42), Normal=m.bump(gr, .0006, .5)); mesh('helmet', v, f, m, solid=.0016, subsurf=1)
        rimp = put(shell(np.linspace(-np.pi, np.pi, 160), np.ones(160))); tubes('rim', [rimp], .0019, m)
        # liner: dark inside, webbing band above the brow
        v2 = put(shell(ph, t * .97) * [.955, .94, .955] - [0, .004, 0]).reshape(-1, 3); ml = M('liner', rough=.85, color=(.012, .011, .008)); mesh('liner', v2, [q[::-1] for q in f], ml)
        sr = lambda ph_: None
        def onto(u, w):      # arc-length plane -> shell coordinates
            q = np.hypot(u, w); return np.arctan2(u, w), q
        T_ = np.linspace(0, 1, 60); 
        def arc(ph_): p = shell(np.full(60, ph_), T_); return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        AT = np.array([arc(a) for a in np.linspace(-np.pi, np.pi, 73)]); aa = np.linspace(-np.pi, np.pi, 73)
        def st(ph_, q):      # arc length -> t
            i = np.clip(((ph_ + np.pi) / (2 * np.pi) * 72), 0, 71.999); j = i.astype(int); w = i - j; o = np.empty(len(ph_))
            for z_ in range(len(ph_)): o[z_] = np.interp(q[z_], AT[j[z_]] * (1 - w[z_]) + AT[j[z_] + 1] * w[z_], T_, right=1.6)
            return o
        s.harc = (AT, aa, st)
        if net:
            L, KN = [], []; pit = .0185 * s.k; ext = .24
            for fam in (0, 1):
                for i in range(-14, 15):
                    w = np.linspace(-ext, ext, 150); a = np.full_like(w, (i + .5 * fam * 0) * pit * 1.414); u_, w_ = ((a + w) / 1.414, (w - a) / 1.414) if fam == 0 else ((a - w) / 1.414, (a + w) / 1.414); u_ = u_ + .0016 * np.sin(w * 61 + i * 2.1 + fam); w_ = w_ + .0016 * np.sin(w * 53 + i * 1.3); ph_, q = onto(u_, w_); t_ = st(ph_, q); ok = t_ < 1.0; p = shell(ph_, np.minimum(t_, 1), .0022 + .0009 * np.sin(w * 170 + i)); seg = []
                    for j in range(len(w)):
                        if ok[j]: seg.append(p[j])
                        elif len(seg) > 1: L.append(put(np.array(seg))); seg = []
                        else: seg = []
                    if len(seg) > 1: L.append(put(np.array(seg)))
            mn = M('net', rough=.95, spec=.2); mn.set(Base_Color=mn.mix(mn.ramp(mn.noise(26, 4), .35, .65), lin(74, 72, 48), lin(112, 104, 72)), Normal=mn.bump(mn.wave(900, 2), .0005, .6)); tubes('net', L, .00105, mn, 2)
            band = shell(np.linspace(-np.pi, np.pi, 180), np.full(180, .735) + .012 * np.sin(np.linspace(0, 9, 180)), .0036); v_, f_ = ribbon(put(band), put(shell(np.linspace(-np.pi, np.pi, 180), np.full(180, .735), .02)) - put(band), .0145); mb = M('band', rough=.8, color=(.022, .022, .018), spec=.3); mesh('band', v_, f_, mb, solid=.0012)
        if scrim: s._scrim(shell, put, st, scrim, r)
        if leaves or grass: s._leaves(shell, put, st, leaves, grass, r)
        if strap: s._strap(shell, put, strap)
        return shell
    def _scrim(s, shell, put, st, n, r):
        cols = [lin(96, 90, 58), lin(62, 66, 40), lin(120, 102, 70), lin(52, 48, 34), lin(82, 86, 54)]; parts = [[] for _ in cols]
        for i in range(n):
            q = .235 * math.sqrt(r.random()) ; a = r.uniform(-np.pi, np.pi); u0, w0 = q * math.sin(a), q * math.cos(a); d = r.uniform(0, 2 * np.pi); L = r.uniform(.045, .085); t = np.linspace(-.5, .5, 13); u, w = u0 + t * L * math.sin(d) + .004 * np.sin(t * 9 + i), w0 + t * L * math.cos(d); ph = np.arctan2(u, w); T = np.minimum(st(ph, np.hypot(u, w)), 1.0); hgt = .0038 + r.uniform(.002, .009) * np.cos(t * np.pi) ** 2 + .0016 * np.sin(t * 21 + i); p = shell(ph, T, hgt); nn = shell(ph, T, hgt + .01) - p; nn = nn + unit(np.cross(np.gradient(p, axis=0), nn)) * .01 * np.sin(t * 5 + r.uniform(0, 6))[:, None] * .8; wd = r.uniform(.012, .021) * (1 - .35 * np.abs(2 * t) ** 3) * (1 + .12 * np.sin(t * 40 + i)); parts[i % len(cols)].append(ribbon(put(p), s.headn(nn @ s.hrot.T), wd))
        for c, q in zip(cols, parts):
            if q: v, f = join(q); m = M('scrim', rough=.95, spec=.1); w = m.math('ADD', m.wave(420, 1.5, axis='X'), m.wave(420, 1.5, axis='Z')); m.set(Base_Color=m.mix(m.ramp(m.noise(70, 5, .7), .3, .7), tuple(np.array(c) * .55), tuple(np.array(c) * 1.25)), Normal=m.bump(w, .0009, .8), Sheen_Weight=.25); mesh('scrim', v, f, m, solid=.0009, subsurf=1)
    def _leaves(s, shell, put, st, n, grass, r):
        """twigs of oak-like leaves and grass pushed under the net"""
        cols = [lin(74, 92, 44), lin(58, 78, 38), lin(92, 104, 52), lin(108, 98, 54), lin(66, 84, 48)]; parts = [[] for _ in cols]; tw = []
        prof = np.array([[0, .06], [.12, .34], [.28, .62], [.42, .66], [.55, .92], [.68, .84], [.80, .92], [.90, .60], [1, .04]]); k = 0
        while k < n:
            q = .23 * math.sqrt(r.random()) ; a = r.uniform(-np.pi, np.pi); u, w = q * math.sin(a), q * math.cos(a); ph = np.array([a]); T = np.minimum(st(ph, np.array([q])), .97); p0 = put(shell(ph, T, .004))[0]; nn = unit(put(shell(ph, T, .02))[0] - p0); tang = unit(np.cross(nn, r.normal(0, 1, 3))); L = r.uniform(.05, .11); d = unit(tang * r.uniform(.8, 1.3) + nn * r.uniform(.10, .75)); t = np.linspace(0, 1, 6)[:, None]; tip = p0 + d * L * t + nn * .012 * t ** 2; tw.append(tip)
            for j in range(r.integers(3, 7)):
                b = tip[r.integers(1, 6)]; e = unit(d * r.uniform(.3, 1.) + r.normal(0, .75, 3) + nn * .25); sz = r.uniform(.020, .040); sd = unit(np.cross(e, nn + r.normal(0, .5, 3))); up = np.cross(sd, e); x = prof[:, 0]; wv = prof[:, 1] * sz * .30; bend = -.22 * sz * x ** 2 * r.uniform(0, 1.6); ctr = b + np.outer(x * sz, e) + np.outer(bend, up); fold = r.uniform(.1, .45); v = np.stack([ctr - sd * wv[:, None] + up * (wv * fold)[:, None], ctr, ctr + sd * wv[:, None] + up * (wv * fold)[:, None]], 1).reshape(-1, 3); f = [(3 * i + c, 3 * i + c + 1, 3 * i + 4 + c, 3 * i + 3 + c) for i in range(len(x) - 1) for c in (0, 1)]; parts[r.integers(0, len(cols))].append((v, f)); k += 1
        for i in range(grass):
            q = .22 * math.sqrt(r.random()); a = r.uniform(-np.pi, np.pi); ph = np.array([a]); T = np.minimum(st(ph, np.array([q])), .97); p0 = put(shell(ph, T, .003))[0]; nn = unit(put(shell(ph, T, .02))[0] - p0); d = unit(np.cross(nn, r.normal(0, 1, 3)) + nn * r.uniform(.3, 1.1)); L = r.uniform(.07, .17); t = np.linspace(0, 1, 9); P = p0 + np.outer(t * L, d) + np.outer(-.35 * L * t ** 2.2, [0, 1, 0]); parts[(3, 2, 0)[i % 3]].append(ribbon(P, np.cross(np.gradient(P, axis=0), r.normal(0, 1, 3)), .0042 * (1 - t ** 3) + .0004))
        for c, q in zip(cols, parts):
            if q:
                v, f = join(q); m = M('leaf', rough=.55, spec=.35); m.set(Base_Color=m.mix(m.ramp(m.noise(45, 4), .3, .7), tuple(np.array(c) * .6), tuple(np.array(c) * 1.3)), Transmission_Weight=0., Subsurface_Weight=.0); mesh('leaf', v, f, m, subsurf=1)
        if tw: tubes('twig', tw, .0010, M('twig', rough=.9, color=lin(82, 64, 44)), 1)
    def _strap(s, shell, put, mode, w=.016):
        T = s.tree(True); m = M('web', rough=.92, spec=.2); c = lin(104, 98, 66); m.set(Base_Color=m.mix(m.ramp(m.noise(40, 5), .3, .7), tuple(np.array(c) * .7), tuple(np.array(c) * 1.15)), Normal=m.bump(m.wave(520, 0, axis='Y'), .0005, .7)); A = put(shell(np.array([1.52, -1.52]), np.array([.96, .96]), -.004)); chin = s.head(s.v[mh.rng('joint-jaw')].mean(0)) if 0 else None; jaw = s.eye + np.array([0, -.118, -.012]) * s.k; J = s.head(jaw)
        if mode == 'chin':
            cen = s.head(s.eye + np.array([0, -.045, -.055]) * s.k); X = unit(A[0] - A[1]); D = unit(J - cen); D = unit(D - X * (D @ X)); P, N = [], []
            for a in np.linspace(-np.pi / 2, np.pi / 2, 61):
                d = X * -math.sin(a) + D * math.cos(a); h = T.ray_cast(Vector(cen + d * .30), Vector(-d)); 
                if h[0] is not None and abs(a) < 1.38: P.append(np.array(h[0]) + d * .0016); N.append(d)
            P = np.array(P); P = np.concatenate([[A[1]], P[2:-2], [A[0]]]); N = np.array(N); N = np.concatenate([[-X], N[2:-2], [X]]); P = spline(P, 90); N = np.array([np.interp(np.linspace(0, 1, 90), np.linspace(0, 1, len(N)), N[:, i]) for i in range(3)]).T
            for _ in range(6): P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
            v, f = ribbon(P, N, w); mesh('strap', v, f, m, solid=.0017)
            i = 66; b = P[i]; t = unit(P[i + 1] - P[i - 1]); n = N[i] / np.linalg.norm(N[i]); x = np.cross(t, n); q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]) * [.0115, .0085]; tubes('buckle', [b + n * .0025 + np.outer(q[:, 0], x) + np.outer(q[:, 1], t)], .0012, M('brass', rough=.42, metal=1, color=(.20, .16, .09)))
        else:      # hanging loose on both sides
            for sg, a in ((1, A[0]), (-1, A[1])):
                X = s.headn([sg, 0, 0]); dn = np.array([0, -1., 0]); t = np.linspace(0, 1, 26); L = .12 if sg > 0 else .10; P = a + np.outer(t * L, dn) + np.outer(.010 * np.sin(t * 3) , X) + np.outer(.016 * t ** 2, s.headn([0, 0, 1])); v, f = ribbon(P, np.tile(X, (26, 1)), w); mesh('strap', v, f, m, solid=.0017); e = P[-1]; z = s.headn([0, 0, 1]); tubes('hook', [np.array([e + z * .009, e - dn * 0 + z * .009 + dn * .012, e - z * .009 + dn * .012, e - z * .009, e + z * .009])], .0013, M('brass', rough=.42, metal=1, color=(.20, .16, .09)))
