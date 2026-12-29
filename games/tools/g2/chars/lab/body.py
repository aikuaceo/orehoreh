"""The four radio voices as posed MakeHuman bodies: identity + expression targets, turn of head and chest, fine (Catmull-Clark) head mesh."""
from lab import *
import scipy.sparse as sp
from scipy.spatial import cKDTree
def ex(**k):      # expression units of the asian set; LR = both sides, a number or (left, right)
    o = {}
    for a, w in k.items():
        a = a.replace('_', '-')
        if 'LR' in a:
            l, r = w if isinstance(w, tuple) else (w, w); o[f'expression/units/asian/{a.replace("LR", "left")}'] = l; o[f'expression/units/asian/{a.replace("LR", "right")}'] = r
        else: o[f'expression/units/asian/{a}'] = w
    return o
_m = people._m
CAST = {
 # 노을 하사, 관측수: 서른 중반, 볕에 탄 마른 얼굴, 광대와 턱이 뚜렷하고 침착하다
 'noeul': dict(h=1.70, skel='man', macro=_m(age=.60, muscle=.62, weight=.36), detail={'head/head-rectangular': .45, 'head/head-fat-decr': .45, '*cheek/cheek-bones-incr': .75, '*cheek/cheek-volume-decr': .85, '*cheek/cheek-inner-decr': .35, 'chin/chin-width-incr': .40, 'chin/chin-bones-incr': .45, 'chin/chin-jaw-drop-incr': .20, 'nose/nose-hump-incr': .35, 'nose/nose-scale-vert-incr': .20, 'nose/nose-volume-incr': .15, 'mouth/mouth-laugh-lines-in': .45, 'mouth/mouth-upperlip-volume-decr': .45, 'mouth/mouth-scale-horiz-incr': .25, '*eyes/eye-height2-decr': .30, '*eyes/eye-bag-incr': .35, 'eyebrows/eyebrows-trans-down': .35, 'forehead/forehead-temple-decr': .3, 'neck/neck-scale-horiz-decr': .1, 'asym/asym-jaw-1-l': .35, 'asym/asym-nose-1-r': .3, 'asym/asym-brown-1-l': .3}),
 # 도담 중위, 정찰대장: 스물아홉, 네모지고 반듯한 얼굴, 짙고 곧은 눈썹
 'dodam': dict(h=1.74, skel='man', macro=_m(age=.52, muscle=.70, weight=.42), detail={'head/head-square': .55, 'chin/chin-prominent-incr': .35, 'chin/chin-width-incr': .55, 'chin/chin-bones-incr': .55, 'chin/chin-cleft-incr': .25, 'nose/nose-greek-incr': .35, 'nose/nose-scale-depth-incr': .20, 'nose/nose-width2-decr': .2, 'eyebrows/eyebrows-angle-up': .30, 'eyebrows/eyebrows-trans-down': .30, 'eyebrows/eyebrows-trans-forward': .25, '*cheek/cheek-bones-incr': .35, '*cheek/cheek-volume-decr': .45, 'mouth/mouth-lowerlip-volume-decr': .2, 'mouth/mouth-upperlip-volume-decr': .25, '*eyes/eye-scale-incr': .10, 'neck/neck-scale-horiz-incr': .25, 'asym/asym-mouth-1-l': .3, 'asym/asym-brown-2-r': .25}),
 # 새벽 상병, 통신: 스무 살, 둥글고 앳된 얼굴, 큰 눈, 조금 큰 귀
 'saebyeok': dict(h=1.67, skel='man', macro=_m(age=.385, muscle=.48, weight=.44), detail={'head/head-round': .55, '*cheek/cheek-volume-incr': .40, '*cheek/cheek-bones-decr': .20, 'nose/nose-scale-vert-decr': .25, 'nose/nose-point-up': .25, 'nose/nose-point-width-incr': .25, 'mouth/mouth-scale-vert-incr': .15, 'mouth/mouth-lowerlip-volume-incr': .1, '*eyes/eye-scale-incr': .40, '*ears/ear-wing-incr': .45, '*ears/ear-scale-incr': .15, 'chin/chin-height-decr': .30, 'chin/chin-width-decr': .15, 'asym/asym-eye-1-l': .25, 'asym/asym-ear-1-r': .3}),
 # 아름 중위, 간호장교: 스물여덟, 갸름하고 또렷한 얼굴
 'areum': dict(h=1.60, skel='woman', macro=_m(gender=0., age=.49, muscle=.50, weight=.40, height=.55, proportions=.8, cup=.42), detail={'head/head-oval': .55, 'head/head-fat-decr': .15, '*cheek/cheek-bones-incr': .30, '*eyes/eye-scale-incr': .40, 'chin/chin-width-decr': .25, 'chin/chin-height-decr': .15, 'nose/nose-width3-decr': .35, 'nose/nose-scale-horiz-decr': .35, 'nose/nose-point-width-decr': .35, 'mouth/mouth-lowerlip-volume-decr': .60, 'mouth/mouth-upperlip-volume-decr': .75, 'mouth/mouth-scale-horiz-decr': .15, '*cheek/cheek-volume-incr': .15, 'eyebrows/eyebrows-trans-up': .10, 'asym/asym-mouth-2-r': .2, 'asym/asym-brown-1-r': .2}),
}
MOOD = {
 'noeul': dict(calm=ex(eyebrows_LR_down=(.45, .35), mouth_compression=.25, mouth_corner_puller=.18, eye_LR_slit=.25), urgent=ex(eyebrows_LR_down=(.95, .80), mouth_open=.14, mouth_upward_retraction=.55, mouth_depression_retraction=.45, nose_compression=.35, eye_LR_opened_up=.22, mouth_part_later=.20), relief=ex(eyebrows_LR_inner_up=.25, mouth_corner_puller=.78, eye_LR_slit=.26, mouth_part_later=.20, mouth_open=.07)),
 'dodam': dict(calm=ex(eyebrows_LR_down=(.40, .55), mouth_compression=.35, eye_LR_slit=.10), urgent=ex(eyebrows_LR_down=(.95, 1.), mouth_open=.25, mouth_retraction=.40, nose_compression=.4, eye_LR_opened_up=.34, mouth_upward_retraction=.42), relief=ex(eyebrows_LR_up=.12, mouth_corner_puller=(.70), eye_LR_slit=.35)),
 'saebyeok': dict(calm=ex(eyebrows_LR_inner_up=(.35, .25), mouth_corner_puller=.10, eye_LR_opened_up=.12), urgent=ex(eyebrows_LR_inner_up=.80, eyebrows_LR_up=.30, mouth_open=.23, mouth_upward_retraction=.35, mouth_depression=.25, eye_LR_opened_up=.75), relief=ex(eyebrows_LR_up=.30, mouth_corner_puller=.90, mouth_part_later=.25, mouth_open=.06, eye_LR_slit=.35)),
 'areum': dict(calm=ex(mouth_corner_puller=.38, eyebrows_LR_inner_up=.18, eye_LR_opened_up=.05), urgent=ex(eyebrows_LR_down=.40, eyebrows_LR_inner_up=.60, mouth_open=.17, mouth_upward_retraction=.30, eye_LR_opened_up=.50, mouth_part_later=.2), relief=ex(mouth_corner_puller=.72, eyebrows_LR_up=.18, eye_LR_slit=.30)),
}
for k, d in CAST.items():
    for m, e in MOOD[k].items(): people.PEOPLE[f'{k}_{m}'] = dict(d, detail={**(people.ARM if d['skel'] == 'man' else {'arms/measure-upperarm-length-incr': .45}), **d['detail'], **e})
# ---------------------------------------------------------------- Catmull-Clark as a matrix: S @ values
def cc(q, n):
    m = len(q); E = np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]); u, inv, cnt = np.unique(np.sort(E, 1), axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); ne = len(u); I = np.arange
    F = sp.csr_matrix((np.full(4 * m, .25), (np.repeat(I(m), 4), q.ravel())), (m, n)); Mi = sp.csr_matrix((np.full(2 * ne, .5), (np.repeat(I(ne), 2), u.ravel())), (ne, n)); EF = sp.csr_matrix((np.ones(4 * m), (inv, np.tile(I(m), 4))), (ne, m)); inn = (cnt == 2).astype(float); D = sp.diags
    Ep = D(inn) @ (Mi * .5 + EF @ F * .25) + D(1 - inn) @ Mi; VE = sp.csr_matrix((np.ones(2 * ne), (u.ravel(), np.repeat(I(ne), 2))), (n, ne)); VF = sp.csr_matrix((np.ones(4 * m), (q.ravel(), np.repeat(I(m), 4))), (n, m)); val = np.maximum(np.asarray(VE.sum(1)).ravel(), 1); nf = np.maximum(np.asarray(VF.sum(1)).ravel(), 1); bv = np.zeros(n); bv[u[cnt == 1].ravel()] = 1; be = (cnt == 1).astype(float); nb = np.maximum(np.asarray((VE @ D(be)).sum(1)).ravel(), 1)
    In = D(1 / (val * nf)) @ VF @ F + D(2 / val ** 2) @ VE @ Mi + D((val - 3) / val); Bd = D(.5 / nb) @ VE @ D(be) @ Mi + D(np.full(n, .5)); Vp = D(1 - bv) @ In + D(bv) @ Bd; S = sp.vstack([Vp, Ep, F]).tocsr(); e = n + inv.reshape(4, m).T; c = n + ne + I(m); return S, np.stack([np.stack([q[:, k], e[:, k], c, e[:, (k - 1) % 4]], 1) for k in range(4)], 1).reshape(-1, 4)
def ccuv(U): m = (U + np.roll(U, -1, 1)) / 2; c = U.mean(1); return np.stack([np.stack([U[:, k], m[:, k], c, m[:, (k - 1) % 4]], 1) for k in range(4)], 1).reshape(-1, 4, 2)
def qnormals(v, f): n = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); o = np.stack([np.bincount(f.ravel(), np.repeat(n[:, k], 4), minlength=len(v)) for k in range(3)], 1); return unit(o)
_topo = {}
def topo(level=3, low=1.335):
    """fine topology of head, neck and the opening of the collar: S (fine <- base vertices), quads, uv per fine vertex"""
    if (level, low) not in _topo:
        q, t = mh.faces('body'), mh.face_uv('body'); v = people.get('man_kr').v; k = (v[q][:, :, 1].min(1) > low) & (np.abs(v[q][:, :, 0]).max(1) < .135); q, t = q[k], t[k]; ids, inv = np.unique(q, return_inverse=True); q = inv.reshape(-1, 4); U = mh.base()['uv'][t]; S = sp.csr_matrix((np.ones(len(ids)), (np.arange(len(ids)), ids)), (len(ids), 19158))
        for _ in range(level): A, q = cc(q, S.shape[0]); S = A @ S; U = ccuv(U)
        uv = np.zeros((S.shape[0], 2)); uv[q.ravel()] = U.reshape(-1, 2); _topo[(level, low)] = (S.tocsr(), q, uv)
    return _topo[(level, low)]
class Dude:
    def __init__(s, who, mood='calm', yaw=0., pitch=0., roll=0., twist=0., lean=0., shrug=0., level=3):
        """yaw pitch roll = turn of the head in degrees (yaw + = to the person's left), twist = turn of the chest"""
        s.who, s.mood, s.key = who, mood, f'{who}_{mood}'; s.p = p = people.get(s.key); s.R = p.rig; s.v = p.v; s.W = p.W; lq = s.R.lq.copy()[None]
        def add(b, y, p_, r):
            i = IDX[b]; P, Q = s.R.fk(lq, None); d = ypr(y, p_, r); par = PARENT[i]; lq[0, i] = qmul(qinv(Q[0, par]), qmul(d, Q[0, i]))
        if twist or lean: add('spine_02', twist, lean, 0)
        if shrug: [add(f'clavicle_{x}', 0, 0, (-1 if x == 'l' else 1) * -shrug) for x in 'lr']
        if yaw or pitch or roll: add('neck_01', yaw * .4, pitch * .45, roll * .5); add('head', yaw * .6, pitch * .55, roll * .5)
        s.lq = lq; s.P, s.Q = (x[0] for x in s.R.fk(lq, None)); s.M = s.R.skin_mats(s.P[None], s.Q[None])[0]; s.vp = skin.lbs(s.v, s.W, s.M); s.hi = IDX['head']; s.k = people.head_scale(s.key)
        J = lambda n: mh.cube(s.v, n); s.eL, s.eR = J('joint-l-eye'), J('joint-r-eye'); s.eye = (s.eL + s.eR) / 2
        s.S, s.f, s.uv = topo(level); s.p0 = s.S @ people.get('man_kr').v; s.fv = s.S @ s.vp; s.fn = qnormals(s.fv, s.f); s.rest = s.S @ s.v
    def head(s, x): x = np.asarray(x, float); M = s.M[s.hi]; return x @ M[:, :3].T + M[:, 3]      # rest -> posed, rigid with the head
    def headn(s, n): return np.asarray(n, float) @ s.M[s.hi][:, :3].T
    def chest(s, x): x = np.asarray(x, float); M = s.M[IDX['spine_03']]; return x @ M[:, :3].T + M[:, 3]
    def chestn(s, n): return np.asarray(n, float) @ s.M[IDX['spine_03']][:, :3].T
    def mask(s, name):
        from PIL import Image; from scipy.ndimage import map_coordinates, gaussian_filter
        im = Image.open(mh.SRC + f'/textures/mpfb_{name}.jpg').convert('L'); k = max(1, im.size[0] // 2048); a = np.asarray(im.resize((im.size[0] // k, im.size[1] // k), Image.BOX), np.float32) / 255; a = gaussian_filter(a, .8); S = a.shape[0]; return np.clip(map_coordinates(a, [(1 - s.uv[:, 1]) * S - .5, s.uv[:, 0] * S - .5], order=1, mode='nearest'), 0, 1)
