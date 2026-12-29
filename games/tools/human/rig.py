"""One skeleton for everybody: MPFB2 'game_engine' names (53 bones) + 4 twist bones + 1 weapon socket = 58.
Space: metres, +Y up, person faces +Z, +X = the person's left.  Quaternions are (x,y,z,w) as in glTF.

Rest frames (so that a pose means the same on every body)
  Root pelvis spine_* neck_01 head : identity (axes = world axes)
  limbs  : Y along the bone, X = hinge axis: a POSITIVE turn about X always FLEXES (elbow, knee, fingers, wrist toward the palm)
  right side = mirror of the left side: same sign on X, opposite sign on Y and Z
  hand   : Y = wrist -> middle knuckle, Z = out of the palm
  weapon_r (child of hand_r): Z = barrel direction, Y = up of the weapon, X = left side of the weapon, origin = where the right hand holds the stock
"""
import json, os, numpy as np
import mh
S2 = ('l', 'r'); FING = ('thumb', 'index', 'middle', 'ring', 'pinky')
def _bones():
    B = [('Root', None), ('pelvis', 'Root'), ('spine_01', 'pelvis'), ('spine_02', 'spine_01'), ('spine_03', 'spine_02'), ('neck_01', 'spine_03'), ('head', 'neck_01')]
    for s in S2:
        B += [(f'clavicle_{s}', 'spine_03'), (f'upperarm_{s}', f'clavicle_{s}'), (f'upperarm_twist_01_{s}', f'upperarm_{s}'), (f'lowerarm_{s}', f'upperarm_{s}'), (f'lowerarm_twist_01_{s}', f'lowerarm_{s}'), (f'hand_{s}', f'lowerarm_{s}')]
        for f in FING: B += [(f'{f}_01_{s}', f'hand_{s}'), (f'{f}_02_{s}', f'{f}_01_{s}'), (f'{f}_03_{s}', f'{f}_02_{s}')]
        if s == 'r': B += [('weapon_r', 'hand_r')]
    for s in S2: B += [(f'thigh_{s}', 'pelvis'), (f'calf_{s}', f'thigh_{s}'), (f'foot_{s}', f'calf_{s}'), (f'ball_{s}', f'foot_{s}')]
    return B
BONES = _bones(); NAMES = [b for b, _ in BONES]; IDX = {b: i for i, b in enumerate(NAMES)}; PARENT = np.array([-1 if p is None else IDX[p] for _, p in BONES]); NB = len(BONES)
CUBE = {'pelvis': 'joint-pelvis', 'spine_01': 'joint-spine-4', 'spine_02': 'joint-spine-3', 'spine_03': 'joint-spine-2', 'neck_01': 'joint-neck', 'head': 'joint-head'}
for _s in S2:
    CUBE.update({f'clavicle_{_s}': f'joint-{_s}-clavicle', f'upperarm_{_s}': f'joint-{_s}-shoulder', f'lowerarm_{_s}': f'joint-{_s}-elbow', f'hand_{_s}': f'joint-{_s}-hand', f'thigh_{_s}': f'joint-{_s}-upper-leg', f'calf_{_s}': f'joint-{_s}-knee', f'foot_{_s}': f'joint-{_s}-ankle', f'ball_{_s}': f'joint-{_s}-foot-1'})
    for _i, _f in enumerate(FING):
        for _k in (1, 2, 3): CUBE[f'{_f}_0{_k}_{_s}'] = f'joint-{_s}-finger-{_i+1}-{_k}'

# ---------------------------------------------------------------- quaternions (..., 4) xyzw
def qmul(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); x1, y1, z1, w1 = np.moveaxis(a, -1, 0); x2, y2, z2, w2 = np.moveaxis(b, -1, 0)
    return np.stack([w1*x2 + x1*w2 + y1*z2 - z1*y2, w1*y2 - x1*z2 + y1*w2 + z1*x2, w1*z2 + x1*y2 - y1*x2 + z1*w2, w1*w2 - x1*x2 - y1*y2 - z1*z2], -1)
def qinv(q): return np.asarray(q, float) * np.array([-1, -1, -1, 1.])
def qrot(q, v):
    q, v = np.asarray(q, float), np.asarray(v, float); u, w = q[..., :3], q[..., 3:]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)
def qnorm(q): q = np.asarray(q, float); return q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-12)
def qaxis(axis, deg):
    """turn by deg about axis (broadcasts over deg)"""
    a = np.asarray(axis, float); a = a / np.linalg.norm(a, axis=-1, keepdims=True); h = np.radians(np.asarray(deg, float)) / 2; return np.concatenate([a * np.sin(h)[..., None], np.broadcast_to(np.cos(h)[..., None], np.broadcast_shapes(a.shape[:-1], h.shape) + (1,))], -1)
def qx(d): return qaxis((1, 0, 0), d)
def qy(d): return qaxis((0, 1, 0), d)
def qz(d): return qaxis((0, 0, 1), d)
def ypr(yaw=0, pitch=0, roll=0):
    """body turn in world axes: yaw + = to the left, pitch + = lean/look forward-down, roll + = lean to the person's right"""
    return qmul(qmul(qy(np.asarray(yaw, float)), qx(np.asarray(pitch, float))), qz(np.asarray(roll, float)))
def slerp(a, b, t):
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); t = np.asarray(t, float)[..., None] if np.ndim(t) else np.float64(t)
    d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); th = np.arccos(d); s = np.sin(th); near = s < 1e-5; s = np.where(near, 1, s)
    return qnorm(np.where(near, a + (b - a) * t, (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / s))
def nlerp(a, b, t): return slerp(a, b, t)
def qlog(q):
    q = np.asarray(q, float); q = np.where(q[..., 3:] < 0, -q, q); n = np.linalg.norm(q[..., :3], axis=-1, keepdims=True); an = 2 * np.arctan2(n, q[..., 3:]); return q[..., :3] * np.where(n < 1e-9, 2., an / np.maximum(n, 1e-9))   # rotation vector (rad)
def qexp(r):
    r = np.asarray(r, float); n = np.linalg.norm(r, axis=-1, keepdims=True); return np.concatenate([r * np.where(n < 1e-9, .5, np.sin(n / 2) / np.maximum(n, 1e-9)), np.cos(n / 2)], -1)
def m2q(m):
    m = np.asarray(m, float); sh = m.shape[:-2]; m = m.reshape(-1, 3, 3); q = np.zeros((len(m), 4)); t = np.trace(m, axis1=1, axis2=2)
    K = np.stack([m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2], m[:, 1, 1] - m[:, 0, 0] - m[:, 2, 2], m[:, 2, 2] - m[:, 0, 0] - m[:, 1, 1], t], 1); k = K.argmax(1)
    for c in range(4):
        i = np.where(k == c)[0]
        if not len(i): continue
        r = np.sqrt(np.maximum(1 + K[i, c], 1e-12)); M = m[i]
        if c == 3: q[i] = np.stack([(M[:, 2, 1] - M[:, 1, 2]) / (2 * r), (M[:, 0, 2] - M[:, 2, 0]) / (2 * r), (M[:, 1, 0] - M[:, 0, 1]) / (2 * r), r / 2], 1)
        else:
            a, b, d = c, (c + 1) % 3, (c + 2) % 3; o = np.zeros((len(i), 4)); o[:, a] = r / 2; o[:, b] = (M[:, b, a] + M[:, a, b]) / (2 * r); o[:, d] = (M[:, d, a] + M[:, a, d]) / (2 * r); o[:, 3] = (M[:, d, b] - M[:, b, d]) / (2 * r); q[i] = o
    return qnorm(q).reshape(sh + (4,))
def q2m(q):
    x, y, z, w = np.moveaxis(qnorm(q), -1, 0); return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
def frame(y, x):
    """rotation whose Y axis is y and whose X axis is as near as possible to x -> quaternion"""
    y = np.asarray(y, float); x = np.asarray(x, float); y = y / np.linalg.norm(y, axis=-1, keepdims=True); x = x - (x * y).sum(-1, keepdims=True) * y; x = x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
    return m2q(np.stack([x, y, np.cross(x, y)], -1))
def twist_y(q):
    """angle (deg) of the turn about local Y inside q (swing-twist)"""
    q = np.asarray(q, float); a = 2 * np.degrees(np.arctan2(q[..., 1], q[..., 3])); return (a + 180) % 360 - 180
def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

# ---------------------------------------------------------------- the skeleton
class Rig:
    """names, parent, P (rest joint positions, world), Q (rest world quaternions), lp / lq (rest local), sole (thickness of the shoe sole)"""
    def __init__(s, P, Q, sole=.0, name='man', height=1.68):
        s.names, s.parent, s.P, s.Q, s.sole, s.name, s.height = NAMES, PARENT, np.asarray(P, float), qnorm(Q), sole, name, height
        s.lp = np.zeros((NB, 3)); s.lq = np.zeros((NB, 4))
        for i in range(NB):
            p = PARENT[i]
            if p < 0: s.lp[i] = s.P[i]; s.lq[i] = s.Q[i]
            else: s.lp[i] = qrot(qinv(s.Q[p]), s.P[i] - s.P[p]); s.lq[i] = qmul(qinv(s.Q[p]), s.Q[i])
    def len(s, a, b): return np.linalg.norm(s.P[IDX[a]] - s.P[IDX[b]])
    def fk(s, lq, pelvis=None, root=None, wpn=None):
        """lq (T,NB,4) local quaternions, pelvis (T,3) local position of the pelvis under Root (None = rest) -> world P (T,NB,3), Q (T,NB,4)"""
        lq = np.asarray(lq, float); T = lq.shape[0]; P = np.zeros((T, NB, 3)); Q = np.zeros((T, NB, 4))
        for i in range(NB):
            p = PARENT[i]; l = np.broadcast_to(s.lp[i], (T, 3))
            if i == 1 and pelvis is not None: l = pelvis
            if i == IDX['weapon_r'] and wpn is not None: l = wpn
            if p < 0: P[:, i] = 0 if root is None else root; Q[:, i] = lq[:, i]
            else: P[:, i] = P[:, p] + qrot(Q[:, p], l); Q[:, i] = qmul(Q[:, p], lq[:, i])
        return P, Q
    def skin_mats(s, P, Q):
        """(T,NB,3,4) matrices that move rest vertices to the pose"""
        dq = qmul(Q, qinv(s.Q)); R = q2m(dq); t = P - np.einsum('tbij,bj->tbi', R, s.P); return np.concatenate([R, t[..., None]], -1)
    def save(s, path): json.dump({'name': s.name, 'height': s.height, 'sole': s.sole, 'bones': [{'name': NAMES[i], 'parent': None if PARENT[i] < 0 else NAMES[PARENT[i]], 'head': np.round(s.P[i], 6).tolist(), 'quat': np.round(s.Q[i], 7).tolist()} for i in range(NB)]}, open(path, 'w'), indent=0)
    @staticmethod
    def load(path): j = json.load(open(path)); return Rig([b['head'] for b in j['bones']], [b['quat'] for b in j['bones']], j['sole'], j['name'], j['height'])

M = np.array([-1, 1, 1.])
def rig_from_shape(v, sole=0., name='man', height=1.68, sym=True):
    """v: full (19158,3) shape with the soles of the bare feet at y = sole"""
    P = np.zeros((NB, 3)); J = {}
    for b, c in CUBE.items(): J[b] = mh.cube(v, c)
    for s in S2:
        J[f'toe_{s}'] = mh.cube(v, f'joint-{s}-foot-2')
        for i, f in enumerate(FING): J[f'{f}_04_{s}'] = mh.cube(v, f'joint-{s}-finger-{i+1}-4')
    if sym:
        for k in list(J):
            if k.endswith('_l'): a = (J[k] + J[k[:-1] + 'r'] * M) / 2; J[k] = a; J[k[:-1] + 'r'] = a * M
            elif not k.endswith('_r'): J[k] = J[k] * [0, 1, 1]
    for b in CUBE: P[IDX[b]] = J[b]
    Q = np.tile([0, 0, 0, 1.], (NB, 1)); X = np.array([1., 0, 0])
    for s in S2:
        up, lo, ha = J[f'upperarm_{s}'], J[f'lowerarm_{s}'], J[f'hand_{s}']; hinge = unit(np.cross(lo - up, ha - lo))
        kn = {f: J[f'{f}_01_{s}'] for f in FING[1:]}; mid = kn['middle']; lat = unit(kn['pinky'] - kn['index']) * (1 if s == 'l' else -1)       # flexion axis of the hand: left -> little finger, right -> thumb side
        Q[IDX[f'clavicle_{s}']] = frame(up - J[f'clavicle_{s}'], (0, 0, -1) if s == 'l' else (0, 0, 1))
        for b in ('upperarm', 'upperarm_twist_01'): Q[IDX[f'{b}_{s}']] = frame(lo - up, hinge)
        for b in ('lowerarm', 'lowerarm_twist_01'): Q[IDX[f'{b}_{s}']] = frame(ha - lo, hinge)
        P[IDX[f'upperarm_twist_01_{s}']] = up; P[IDX[f'lowerarm_twist_01_{s}']] = lo + (ha - lo) * .5
        Q[IDX[f'hand_{s}']] = frame(mid - ha, lat)
        for f in FING:
            j = [J[f'{f}_0{k}_{s}'] for k in (1, 2, 3, 4)]; d = [unit(j[k + 1] - j[k]) for k in range(3)]
            curl = unit(np.cross(d[0], d[1]) + np.cross(d[1], d[2])); ax = curl if f == 'thumb' else unit(lat * 1.0 + curl * .35)
            for k in range(3): Q[IDX[f'{f}_0{k+1}_{s}']] = frame(d[k], ax)
        th, ca, fo, ba, to = (J[f'{b}_{s}'] for b in ('thigh', 'calf', 'foot', 'ball', 'toe'))
        Q[IDX[f'thigh_{s}']] = frame(ca - th, X); Q[IDX[f'calf_{s}']] = frame(fo - ca, X); Q[IDX[f'foot_{s}']] = frame(ba - fo, X); Q[IDX[f'ball_{s}']] = frame(to - ba, X)
    r = Rig(P, Q, sole, name, height); r.toe = {s: J[f'toe_{s}'] for s in S2}; r.tips = {f'{f}_{s}': J[f'{f}_04_{s}'] for f in FING for s in S2}
    e = (mh.cube(v, 'joint-l-eye') + mh.cube(v, 'joint-r-eye') * M) / 2; r.eye = e - r.P[IDX['head']] * [0, 1, 1]
    return r
