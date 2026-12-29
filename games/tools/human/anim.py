"""Animation engine: control curves (pelvis, chest, head, feet on the ground, hands on a weapon) -> 58-bone local quaternions.
A clip is a function that fills a Ctl object with curves; solve() does the IK, twist bones, fingers and clavicles.
Units: metres, degrees, seconds.  Space: glTF (+Y up, +Z forward, +X = the person's left).
yaw + = turn left, pitch + = lean/look down-forward, roll + = lean to the person's right.
"""
import numpy as np
from rig import *
import grips
SG = {'l': 1., 'r': -1.}

# ------------------------------------------------------------------ curves
def K(t, keys, loop=None):
    """keyed spline. keys: [(time, value[, mode])], value = number or tuple.
    mode of a key: 's' smooth (default) 'f' stop/settle (flat tangent) 'l' corner 'h' hold the value until the next key
                   'a' arrive hard (value reached at full speed, e.g. contact) 'd' depart at full speed
    loop = period: the curve repeats (keys inside [0, period))."""
    keys = [k if len(k) > 2 else (*k, 's') for k in keys]; keys = sorted(keys, key=lambda k: k[0]); T = np.array([k[0] for k in keys], float); V = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in keys]); M = [k[2] for k in keys]; sc = np.ndim(keys[0][1]) == 0
    t = np.asarray(t, float)
    if len(T) == 1: o = np.repeat(V, len(t), 0); return o[:, 0] if sc else o
    if loop:
        if T[-1] - T[0] > loop - 1e-6 and len(T) > 2: T, V, M = T[:-1], V[:-1], M[:-1]
        n = len(T); r = min(n, 3); T = np.concatenate([T[-r:] - loop, T, T[:r] + loop]); V = np.concatenate([V[-r:], V, V[:r]]); M = M[-r:] + M + M[:r]; t = np.mod(t, loop)
    n = len(T); h = np.diff(T); s = np.diff(V, axis=0) / np.maximum(h, 1e-6)[:, None]; m = np.zeros_like(V)
    for i in range(n):
        if i == 0: m[i] = 0 if M[i] in 'sf' else s[0]
        elif i == n - 1: m[i] = 0 if M[i] in 'sf' else s[-1]
        else:
            a, b = s[i - 1], s[i]; w = h[i - 1] / (h[i - 1] + h[i]); c = a * (1 - w) + b * w; lim = 3 * np.minimum(np.abs(a), np.abs(b)); m[i] = np.where(a * b <= 0, 0, np.sign(c) * np.minimum(np.abs(c), lim))
    ml, mr = m.copy(), m.copy()          # tangent on the left side / right side of the key
    for i in range(n):
        if M[i] == 'f': ml[i] = mr[i] = 0
        if M[i] == 'l': ml[i] = s[i - 1] if i else 0; mr[i] = s[i] if i < n - 1 else 0
        if M[i] == 'a' and i: ml[i] = 1.9 * s[i - 1]; mr[i] = m[i] if 0 else np.zeros_like(m[i])
        if M[i] == 'd' and i < n - 1: mr[i] = 1.9 * s[i]
    j = np.clip(np.searchsorted(T, t, 'right') - 1, 0, n - 2); u = np.clip((t - T[j]) / h[j], 0, 1)[:, None]; H = h[j][:, None]
    o = (2*u**3 - 3*u**2 + 1) * V[j] + (u**3 - 2*u**2 + u) * H * mr[j] + (-2*u**3 + 3*u**2) * V[j + 1] + (u**3 - u**2) * H * ml[j + 1]
    hold = np.array([M[k] == 'h' for k in range(n)])[j]; o = np.where((hold & (t < T[j + 1]))[:, None], V[j], o); return o[:, 0] if sc else o
def ramp(t, a, b): u = np.clip((np.asarray(t, float) - a) / max(b - a, 1e-6), 0, 1); return u * u * u * (u * (6 * u - 15) + 10)
def pulse(t, a, b, c, d): return ramp(t, a, b) * (1 - ramp(t, c, d))
def osc(t, period, amp=1., phase=0., k=1): return amp * np.sin(2 * np.pi * (k * np.asarray(t, float) / period + phase))
def wob(t, dur, amp=1., seed=0, lo=1, hi=4):
    """slow periodic noise that loops in dur"""
    r = np.random.default_rng(seed); t = np.asarray(t, float); o = np.zeros_like(t); s = 0
    for k in range(lo, hi + 1): a = r.uniform(.5, 1) / k; o += a * np.sin(2 * np.pi * (k * t / dur + r.uniform())); s += a
    return o * amp / s
def spring(x, fps, f=3., z=.5, loop=False, gain=1.):
    """damped spring that follows x (T,k): lag + overshoot. f = Hz, z = damping"""
    x = np.asarray(x, float); one = x.ndim == 1; X = x[:, None] if one else x; w = 2 * np.pi * f; dt = 1 / fps; p = X[0].copy(); v = np.zeros_like(p); o = np.zeros_like(X); sub = 4
    for it in range(4 if loop else 1):
        for i in range(len(X)):
            for _ in range(sub): v += (w * w * (X[i] - p) - 2 * z * w * v) * dt / sub; p = p + v * dt / sub
            o[i] = p
        if loop: X[-1] = X[0]
    if loop: o[-1] = o[0]
    o = X + (o - X) * gain; return o[:, 0] if one else o
def lag(x, fps, sec, loop=False):
    """same curve, later by sec"""
    x = np.asarray(x, float); n = len(x); i = np.arange(n) - sec * fps
    if loop: i = np.mod(i, n - 1)
    else: i = np.clip(i, 0, n - 1)
    a = np.floor(i).astype(int); b = np.minimum(a + 1, n - 1); f = (i - a).reshape((-1,) + (1,) * (x.ndim - 1)); return x[a] * (1 - f) + x[b] * f
def cat(*c): return np.stack(np.broadcast_arrays(*c), -1)

# ------------------------------------------------------------------ control set
class Limb: pass
class Ctl:
    def __init__(s, R, dur, loop=False, fps=60, name=''):
        s.R, s.dur, s.loop, s.fps, s.name = R, dur, loop, fps, name; s.T = int(round(dur * fps)) + 1; s.t = np.linspace(0, dur, s.T); T = s.T; Z = lambda k=None: np.zeros(T) if k is None else np.zeros((T, k))
        s.pel, s.pel_r, s.chest, s.head = Z(3), Z(3), None, None      # chest/head: (T,3) yaw pitch roll in root space; None = follow
        s.spine_w = (.28, .34, .38); s.neck_w = .45; s.head_rel = None; s.neck_add = None
        s.clav = {k: Z(2) for k in S2}; s.clav_auto = {k: 1. for k in S2}
        s.foot, s.hand = {}, {}
        for k in S2:
            f = Limb(); a = R.P[IDX[f'foot_{k}']]; f.p = np.tile([a[0], 0, a[2]], (T, 1)); f.yaw, f.roll, f.bank, f.toe, f.tip = Z(), Z(), Z(), Z(), Z(); f.knee = Z(); f.w = np.ones(T); f.fk = Z(7); s.foot[k] = f          # fk: hip flex, abduct, ext-rot, knee, dorsiflex, foot yaw, toes
            h = Limb(); h.p = None; h.q = None; h.w = Z(); h.pole = np.tile([.35 * SG[k], -.75, -.55], (T, 1)); h.auto = True; h.wt = (1., 1., 1., 1.); h.fk = Z(7); h.fk[:, 0] = 6; h.fk[:, 1] = 9; h.fk[:, 3] = 14; h.fing = grips.fingers('relax', T); s.hand[k] = h                # fk: flex, abduct, int-rot, elbow, pronate, wrist flex, wrist dev
        s.wp, s.wq = None, None; s.grip = 'rifle'; s.soft = .015; s.meta = {}; s.root = None; s.root_yaw = None; s.post = []
    def k(s, *keys): return K(s.t, list(keys), s.dur if s.loop else None)
    # -------- small helpers used by the clips
    def feet(s, l=None, r=None, yaw=None):
        """stand: l/r = (x, z) in metres from the root; yaw = (left, right) degrees outward"""
        for k, v in (('l', l), ('r', r)):
            if v is not None: s.foot[k].p[:, 0] = v[0]; s.foot[k].p[:, 2] = v[1]
        if yaw is not None: s.foot['l'].yaw[:] = yaw[0]; s.foot['r'].yaw[:] = -yaw[1]
    def fingers(s, side, name_or_keys):
        s.hand[side].fing = grips.fingers(name_or_keys, s.T) if isinstance(name_or_keys, str) else grips.finger_keys(name_or_keys, s.t, s.dur if s.loop else None)
    def weapon(s, p, r=None, q=None, space=None, hold=('r', 'l')):
        """weapon path in root space (space=(P,Q) arrays: relative to that frame). p (T,3), r = (yaw,pitch,roll) or q. The named hands hold it."""
        p = np.broadcast_to(np.asarray(p, float), (s.T, 3)); q = ypr(*np.moveaxis(np.broadcast_to(np.asarray(r, float), (s.T, 3)), -1, 0)) if q is None else np.broadcast_to(q, (s.T, 4))
        if space is not None: P, Q = space; p, q = P + qrot(Q, p), qmul(Q, q)
        s.wp, s.wq = p.copy(), q.copy(); s.meta.setdefault('prop', s.grip); s.meta['grip'] = s.grip
        for h in hold: s.hold(h)
    def hold(s, side, w=1., grip=None, off=(0, 0, 0)):
        """put a hand on the weapon with the grip of s.grip"""
        gp, gq = grips.hand_on_weapon(s.R, grip or s.grip, side); h = s.hand[side]; h.p = s.wp + qrot(s.wq, gp + np.asarray(off, float)); h.q = qmul(s.wq, gq); h.w = np.broadcast_to(np.asarray(w, float), (s.T,)).copy(); h.grip = grip or s.grip; f = grips.GRIP[grip or s.grip].get('f' + side)
        if f: s.fingers(side, f)
    def chest_frame(s):
        """world frame (P,Q) of spine_03 for the present pelvis and chest curves"""
        P, Q = _spine(s); return P[:, IDX['spine_03']], Q[:, IDX['spine_03']]
    def frame(s, bone):
        P, Q = _spine(s); return P[:, IDX[bone]], Q[:, IDX[bone]]
    def eye(s, side='r'):
        P, Q = s.frame('head'); e = s.R.eye * [SG[side], 1, 1]; return P + qrot(Q, e)

def _spine(s):
    R, T = s.R, s.T; P = np.zeros((T, NB, 3)); Q = np.zeros((T, NB, 4)); Q[:, 0] = [0, 0, 0, 1]; qp = ypr(*s.pel_r.T); Q[:, 1] = qp; P[:, 1] = R.P[1] + s.pel; qc = qp if s.chest is None else ypr(*s.chest.T); a = np.cumsum(s.spine_w) / sum(s.spine_w)
    for b, w in zip(('spine_01', 'spine_02', 'spine_03'), a): i = IDX[b]; p = PARENT[i]; Q[:, i] = slerp(qp, qc, np.full(T, w)); P[:, i] = P[:, p] + qrot(Q[:, p], R.lp[i])
    qh = qc if s.head is None else ypr(*s.head.T)
    if s.head_rel is not None: qh = qmul(qc, ypr(*s.head_rel.T))
    i, j = IDX['neck_01'], IDX['head']; Q[:, i] = slerp(qc, qh, np.full(T, s.neck_w))
    if getattr(s, 'neck_q', None) is not None: Q[:, i] = s.neck_q
    if getattr(s, 'head_q', None) is not None: qh = s.head_q
    P[:, i] = P[:, IDX['spine_03']] + qrot(qc, R.lp[i]); P[:, j] = P[:, i] + qrot(Q[:, i], R.lp[j]); Q[:, j] = qh; return P, Q

def two_bone(A, B, l1, l2, pole, soft=.015):
    """A = shoulder/hip, B = target, pole = direction the middle joint points to -> middle joint, end, turning axis, over-reach (m)"""
    d = B - A; D = np.linalg.norm(d, axis=-1); n = d / np.maximum(D, 1e-9)[:, None]; L = l1 + l2; s = max(soft * L, 1e-6); over = np.maximum(D - L, 0); D2 = np.where(D > L - s, L - s * np.exp(-(D - (L - s)) / s), D); D2 = np.maximum(D2, abs(l1 - l2) + .01)
    m = pole - (pole * n).sum(-1, keepdims=True) * n; m = unit(m); c = np.clip((l1 * l1 + D2 * D2 - l2 * l2) / (2 * l1 * D2), -1, 1); E = A + n * (l1 * c)[:, None] + m * (l1 * np.sqrt(1 - c * c))[:, None]; return E, A + n * D2[:, None], unit(np.cross(m, n)), over + (D2 < D - .002) * (D - D2) * (over == 0)

def wrist_angles(R, k, Ql, Qh):
    """supination (+), flexion (+ toward the palm), deviation (+ toward the thumb) of the hand from its rest, degrees"""
    g = SG[k]; q = qmul(qinv(qmul(Ql, R.lq[IDX[f'hand_{k}']])), Qh); tw = twist_y(q); sw = qmul(q, qy(-tw)); v = np.degrees(qlog(sw)); return -g * tw, v[..., 0], g * v[..., 2]
def arm_cost(R, k, S, H, Qh, qc, Pc, pole, L1, L2, n=48, wt=(1., 1., 1., 1.)):
    """discomfort of the arm for n elbow positions around the line shoulder -> hand: (n,T) cost, (n,T,3) elbow directions"""
    g = SG[k]; T = len(S); d = H - S; D = np.linalg.norm(d, axis=1); u = d / np.maximum(D, 1e-9)[:, None]; b = qrot(qc, pole); b = unit(b - (b * u).sum(1, keepdims=True) * u); c = np.cross(u, b); a = np.linspace(-np.pi * .75, np.pi * .75, n); h = R.height / 1.68
    m = b[None] * np.cos(a)[:, None, None] + c[None] * np.sin(a)[:, None, None]      # (n,T,3)
    D2 = np.minimum(D, (L1 + L2) * .999); cs = np.clip((L1*L1 + D2*D2 - L2*L2) / (2 * L1 * np.maximum(D2, 1e-6)), -1, 1); E = S + u * (L1 * cs)[:, None] + m * (L1 * np.sqrt(1 - cs*cs))[None, :, None]; ax = unit(np.cross(m, np.broadcast_to(u, m.shape))); il = frame(H - E, ax); sup, fl, dv = wrist_angles(R, k, il, np.broadcast_to(Qh, il.shape))
    iu = frame(E - S, ax); tu = -g * twist_y(qmul(qinv(R.lq[IDX[f'upperarm_{k}']]), qmul(qinv(np.broadcast_to(getattr(natural_pole, 'qcl'), iu.shape)), iu)))
    ex = lambda x, lo, hi: np.maximum(x - hi, 0) + np.maximum(lo - x, 0)
    J = wt[0] * ((fl / 48) ** 2 + (ex(dv, -22, 8) / 20) ** 2 + (ex(sup, -10, 95) / 30) ** 2 + (ex(tu, -55, 60) / 40) ** 2) + wt[1] * 1.6 * (1 - np.cos(a))[:, None]
    eo = g * qrot(qinv(qc), E - S)[..., 0] / h; J = J + wt[3] * (np.maximum(eo - .07, 0) / .085) ** 2
    if len(wt) < 5 or wt[4] > 0:      # an elbow above the line shoulder -> hand looks like a chicken wing
        ey = qrot(qinv(qc), E - S)[..., 1] / h; hy = qrot(qinv(qc), H - S)[..., 1] / h; J = J + (wt[4] if len(wt) > 4 else 1.) * (np.maximum(ey - np.maximum(hy * .5, 0) - .01, 0) / .07) ** 2
    for f, w in ((0., 1.), (.5, .8)):
        e = qrot(qinv(qc), E * (1 - f) + H * f - Pc) / h; inside = 1 - np.hypot(e[..., 0] / .205, (e[..., 2] - .045) / .165); J = J + wt[2] * w * 30 * np.maximum(inside, 0) * (e[..., 1] < .24)
    return J, m
def natural_pole(R, k, S, H, Qh, qc, Pc, pole, L1, L2, n=48, beta=5., wt=(1., 1., 1., 1.)):
    """elbow direction (chest space bias `pole`) that keeps the wrist, the forearm turn and the elbow comfortable. All (T,..) arrays -> (T,3) world pole"""
    J, m = arm_cost(R, k, S, H, Qh, qc, Pc, pole, L1, L2, n, wt); J = J - J.min(0); w = np.exp(-beta * J); return unit((m * w[..., None]).sum(0)), J
def steady_pole(R, k, S, H, Qh, qc, Pc, pole, L1, L2, fps, loop=False, lam=1., n=48, wt=(1., 1., 1., 1.)):
    """like natural_pole, but the best way of the elbow through the whole clip (dynamic programming): fast ways cost, so the elbow never swaps sides from one frame to the next. (T,3) world pole"""
    J, m = arm_cost(R, k, S, H, Qh, qc, Pc, pole, L1, L2, n, wt); T = len(S); d = H - S; D = np.linalg.norm(d, axis=1); D2 = np.minimum(D, (L1 + L2) * .999); cs = np.clip((L1*L1 + D2*D2 - L2*L2) / (2 * L1 * np.maximum(D2, 1e-6)), -1, 1)
    E = m * (L1 * np.sqrt(1 - cs*cs))[None, :, None]; dt = 60. / fps; F = J[:, 0].copy(); back = []; rng = list(range(1, T)) * (2 if loop else 1)      # elbow relative to the line shoulder -> hand
    for t in rng: X = ((E[:, None, t] - E[None, :, t - 1]) ** 2).sum(-1) / (.055 * R.height / 1.68) ** 2 / dt * lam; tot = F[None] + X; j = tot.argmin(1); F = tot[np.arange(n), j] + J[:, t] * dt; back.append(j)
    c = [int(F.argmin())]
    for j in back[::-1]: c.append(int(j[c[-1]]))
    c = np.array(c[::-1])[-T:]; return m[c, np.arange(T)]
def free_grip(s, k, S, qc, Pc, qs, L1, L2, free):
    """let the hand turn a little on the handle so that the wrist stays comfortable. free = ((axis, lo, hi, n, rest, soft deg), (axis, lo, hi, n, rest, soft deg)), axes in the weapon frame.
    Best path over a small grid of turns (dynamic programming), then smoothed. Returns hand position and rotation."""
    R, T = s.R, s.T; h = s.hand[k]; G = grips.GRIP[h.grip][k]; hs = R.height / 1.68; q0 = grips.axes(G['x'], G['y']); at = np.asarray(G['at'], float); hold = np.asarray(G['hold'], float) * hs; A, B = free; va, vb = np.linspace(A[1], A[2], A[3]), np.linspace(B[1], B[2], B[3]); st = max(1, T // 60); ti = np.unique(np.r_[np.arange(0, T, st), T - 1]); C = []; natural_pole.qcl = qs[ti]; fl = getattr(h, 'flip', None); fl = np.zeros(T) if fl is None else np.asarray(fl, float)      # flip = degrees that the grip is turned end for end over time (180 = thumb towards the pommel, for driving a blade down)
    for a in va:
        for b in vb: q = qmul(qaxis(B[0], b), qmul(qaxis(np.tile(A[0], (len(ti), 1)), a + fl[ti]), q0)); p = at - qrot(q, hold); J, _ = arm_cost(R, k, S[ti], s.wp[ti] + qrot(s.wq[ti], p), qmul(s.wq[ti], q), qc[ti], Pc[ti], h.pole[ti], L1, L2, 20, h.wt); C.append(J.min(0) + ((a - A[4]) / A[5]) ** 2 + ((b - B[4]) / B[5]) ** 2)
    C = np.array(C).T; ga, gb = [x.ravel() for x in np.meshgrid(va, vb, indexing='ij')]; dT = (s.t[1] - s.t[0]) * st; X = ((ga[:, None] - ga[None]) ** 2 + (gb[:, None] - gb[None]) ** 2) / (620. * dT / .0167) ** 1 * .35; n = len(ti); F = C[0].copy(); back = []
    rng = range(1, n) if not s.loop else list(range(1, n)) * 2
    for i in rng: tot = F[:, None] + X; j = tot.argmin(0); F = tot[j, np.arange(len(j))] + C[i]; back.append(j)
    c = [int(F.argmin())]
    for j in back[::-1]: c.append(int(j[c[-1]]))
    c = np.array(c[::-1])[-n:]; av, bv = np.interp(np.arange(T), ti, ga[c]), np.interp(np.arange(T), ti, gb[c]); w = getattr(h, 'free_smooth', 4); ab = smooth(np.stack([av, bv], 1), w, s.loop); h.grip_turn = ab
    q = qmul(qaxis(np.tile(B[0], (T, 1)), ab[:, 1]), qmul(qaxis(np.tile(A[0], (T, 1)), ab[:, 0] + fl), q0)); p = at - qrot(q, hold); return s.wp + qrot(s.wq, p), qmul(s.wq, q)
def smooth(x, k, loop=False):
    """low pass (binomial, k frames)"""
    if k < 1: return x
    x = np.asarray(x, float); w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); y = np.concatenate([x[-k-1:-1], x, x[1:k+1]]) if loop else np.concatenate([np.repeat(x[:1], k, 0), x, np.repeat(x[-1:], k, 0)]); return np.stack([np.convolve(y[:, i], w, 'valid') for i in range(x.shape[1])], 1)

class Anim:
    """solved clip: t, lq (T,NB,4), pel (T,3), wpn (T,3) or None, P, Q (world), meta"""
    def __init__(s, R, t, lq, pel, wpn, name, loop, fps, meta): s.R, s.t, s.lq, s.pel, s.wpn, s.name, s.loop, s.fps, s.meta = R, t, lq, pel, wpn, name, loop, fps, meta; s.dur = float(t[-1]); s.P, s.Q = R.fk(lq, pel, wpn=wpn)
    def refk(s): s.P, s.Q = s.R.fk(s.lq, s.pel, wpn=s.wpn); return s

def _kids(i):
    o = [i]
    for j in range(i + 1, NB):
        if PARENT[j] in o: o.append(j)
    return o
def _guard(s, P, Q, floor):
    """keep elbows, hands, knees, ankles and toes above the ground by turning the limb upwards (soft)"""
    h = s.R.height / 1.68; k = .008 * h
    def lift(i, pt, r, w=1.):
        d = pt() - P[:, i]; L = np.linalg.norm(d, axis=1); y = d[:, 1] + P[:, i, 1]; m = floor + r * h; x = np.clip((y - m) / k, -60, 60); want = np.where(x > 12, y, m + k * np.log1p(np.exp(x))); a0 = np.arcsin(np.clip(d[:, 1] / L, -1, 1)); a1 = np.arcsin(np.clip((want - P[:, i, 1]) / L, -1, 1)); u = d * [1, 0, 1]; u = u / np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]; dq = qaxis(np.cross(u, np.array([0, 1., 0])) + 1e-9, np.degrees(np.maximum(a1 - a0, 0)) * w)
        for j in _kids(i): Q[:, j] = qmul(dq, Q[:, j]); P[:, j] = P[:, i] + qrot(dq, P[:, j] - P[:, i])
    for sd in S2:
        u, l, d = (IDX[f'{b}_{sd}'] for b in ('upperarm', 'lowerarm', 'hand')); th, ca, fo, ba = (IDX[f'{b}_{sd}'] for b in ('thigh', 'calf', 'foot', 'ball'))
        for a, b in ((th, ca), (ca, fo), (fo, ba)): P[:, b] = P[:, a] + qrot(Q[:, a], s.R.lp[b])
        lift(u, lambda: P[:, l], .046); lift(l, lambda: P[:, d], .034); lift(d, lambda: P[:, d] + qrot(Q[:, d], np.array([0, .165, .012]) * h), .012); lift(d, lambda: P[:, d] + qrot(Q[:, d], np.array([0, .08, .02]) * h), .022)
        w = 1. ; lift(th, lambda: P[:, ca], .056); lift(ca, lambda: P[:, fo], .052); lift(fo, lambda: P[:, ba], .026); tip = lambda: P[:, ba] + qrot(qmul(Q[:, ba], qinv(s.R.Q[ba])), np.array([0, -.005, .075]) * h); lift(fo, tip, .018)
        v = unit(P[:, fo] - P[:, ca]); w = np.clip((np.hypot(v[:, 0], v[:, 2]) - .45) / .3, 0, 1); an = s.R.P[fo]; lift(ca, lambda: P[:, fo] + qrot(qmul(Q[:, fo], qinv(s.R.Q[fo])), np.array([0, -an[1], -.062 * h])), .004, w * w * (3 - 2 * w))      # the heel of a leg that lies or flies
def solve(s):
    """IK, twist, fingers. A weapon that an arm cannot reach comes a little nearer (same shift for both hands, soft in time)"""
    a = _solve(s); tie = {}
    if s.wq is None or getattr(s, 'pull', True) is False: return a
    for _ in range(5):
        need = {k: v for k, v in s._need.items() if np.linalg.norm(v, axis=1).max() > .004}
        for k in s._need:
            h = s.hand[k]; d = qrot(qinv(s.wq), h.p - s.wp)[h.w > .98]; tie[k] = getattr(h, 'free', None) is not None or len(d) > 0 and np.abs(d - d.mean(0)).max() < .002
        need = {k: v for k, v in need.items() if tie[k]}
        if not need: break
        m = 4; sh = np.zeros((s.T, 3))
        for k, v in need.items():      # hold the largest pull for a moment, then smooth it
            v = np.concatenate([v[-m-1:-1], v, v[1:m+1]]) if s.loop else np.concatenate([np.repeat(v[:1], m, 0), v, np.repeat(v[-1:], m, 0)]); L = np.linalg.norm(v, axis=1); j = np.stack([L[i:len(L) - 2 * m + i] for i in range(2 * m + 1)]).argmax(0); sh += v[j + np.arange(s.T)] / len(need)
        sh = smooth(sh, m, s.loop) * 1.06; s.wp = s.wp + sh
        for k in 'rl':
            h = s.hand[k]
            if h.p is not None and tie.get(k) and getattr(h, 'free', None) is None: h.p = h.p + sh
        a = _solve(s)
    return a
def _solve(s):
    R, T = s.R, s.T; P, Q = _spine(s); rep = {}; s._need = {}; qc = Q[:, IDX['spine_03']]
    for f in s.post: f(P, Q)
    # ---- arms
    for k in S2:
        h = s.hand[k]; g = SG[k]; c, u, l, d = (IDX[f'{b}_{k}'] for b in ('clavicle', 'upperarm', 'lowerarm', 'hand')); P[:, c] = P[:, IDX['spine_03']] + qrot(qc, R.lp[c]); q0 = qmul(qc, R.lq[c])
        # target direction in chest space -> the shoulder girdle helps (raise, push forward)
        ref = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.]]).T; fk = h.fk; Rf = m2q(ref)
        qfk = qmul(qmul(qmul(qz(g * fk[:, 1]), qaxis((-1, 0, 0), fk[:, 0])), Rf), qy(g * fk[:, 2])); dirfk = qrot(qfk, np.array([0, 1., 0]))
        S0 = P[:, c] + qrot(q0, R.lp[u]); L1, L2 = R.len(f'upperarm_{k}', f'lowerarm_{k}'), R.len(f'lowerarm_{k}', f'hand_{k}')
        if h.p is not None: v = qrot(qinv(qc), h.p - S0) / (L1 + L2); v = v * h.w[:, None] + dirfk * .9 * (1 - h.w[:, None])
        else: v = dirfk * .9
        up = np.clip(v[:, 1] + .30, 0, 1.4) * 17 * s.clav_auto[k] + s.clav[k][:, 0]; rch = np.clip((np.linalg.norm(v, axis=1) - .55) / .4, 0, 1); fw = np.clip(v[:, 2] * 17 * rch + np.clip(v[:, 0] * -g, 0, 1) * 14 * rch, -14, 22) * s.clav_auto[k] + s.clav[k][:, 1]
        qs = qmul(qmul(qc, qmul(qz(g * up), qy(-g * fw))), R.lq[c]); Q[:, c] = qs; S = P[:, c] + qrot(qs, R.lp[u]); P[:, u] = S
        # FK arm
        Qu = qmul(qc, qfk); Ql = qmul(Qu, qx(fk[:, 3])); Qh = qmul(qmul(Ql, qy(g * fk[:, 4])), qmul(R.lq[d], qmul(qx(fk[:, 5]), qz(g * fk[:, 6]))))
        if h.p is not None and h.w.max() > 0:
            if getattr(h, 'free', None) is not None and s.wq is not None:
                if getattr(h, 'pole_root', None) is not None: h.pole = qrot(qinv(qc), np.broadcast_to(np.asarray(h.pole_root, float), (T, 3)))
                h.p, h.q = free_grip(s, k, S, qc, P[:, IDX['spine_03']], qs, L1, L2, h.free)
            if getattr(h, 'pole_root', None) is not None: h.pole = qrot(qinv(qc), np.broadcast_to(np.asarray(h.pole_root, float), (T, 3)))
            if h.auto: natural_pole.qcl = qs; pl = steady_pole(R, k, S, h.p, h.q, qc, P[:, IDX['spine_03']], h.pole, L1, L2, s.fps, s.loop, float(h.steady), wt=h.wt) if getattr(h, 'steady', 0) else natural_pole(R, k, S, h.p, h.q, qc, P[:, IDX['spine_03']], h.pole, L1, L2, wt=h.wt)[0]; pl = smooth(pl, 5, s.loop)
            else: pl = qrot(qc, h.pole)
            E, H, ax, over = two_bone(S, h.p, L1, L2, pl, s.soft); iu = frame(E - S, ax); il = frame(H - E, ax); w = h.w; rep[f'over_{k}'] = float((over * (w > .98)).max()); s._need[k] = (H - h.p) * ((w > .98) & (over > .003))[:, None]
            if w.min() >= .999: Qu, Ql, Qh = iu, il, h.q.copy()
            else:      # blend in the local space of each joint so the limb keeps its length
                a = slerp(Qu, iu, w); b = slerp(qmul(qinv(Qu), Ql), qmul(qinv(iu), il), w); e = slerp(qmul(qinv(Ql), Qh), qmul(qinv(il), h.q), w); Qu, Ql = a, qmul(a, b); Qh = qmul(Ql, e)
        Q[:, u], Q[:, l], Q[:, d] = Qu, Ql, Qh; P[:, l] = S + qrot(Qu, R.lp[l]); P[:, d] = P[:, l] + qrot(Ql, R.lp[d])
        for i, n in enumerate(FING):
            q = Q[:, d]
            for j in range(3): b = IDX[f'{n}_0{j+1}_{k}']; a = h.fing[:, i, j]; q = qmul(q, qmul(R.lq[b], qmul(qz(g * a[:, 2]), qmul(qy(g * a[:, 1]), qx(a[:, 0]))))); Q[:, b] = q
    # ---- legs
    for k in S2:
        f = s.foot[k]; g = SG[k]; th, ca, fo, ba = (IDX[f'{b}_{k}'] for b in ('thigh', 'calf', 'foot', 'ball')); qp = Q[:, 1]; H = P[:, 1] + qrot(qp, R.lp[th]); P[:, th] = H; an = R.P[fo] * [1, 1, 1]; bl = R.P[ba]; y0 = np.array([an[0], 0, an[2]])
        fk = f.fk; Rf = m2q(np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1.]]).T); Qt = qmul(qp, qmul(qmul(qmul(qz(g * fk[:, 1]), qaxis((-1, 0, 0), fk[:, 0])), Rf), qy(-g * fk[:, 2]))); Qk = qmul(Qt, qx(fk[:, 3])); Qf = qmul(Qk, qmul(R.lq[fo], qmul(qz(-g * fk[:, 5]), qx(-fk[:, 4])))); Qb = qmul(Qf, qmul(R.lq[ba], qx(fk[:, 6])))
        if f.w.max() > 0:
            # reverse foot: heel pivot (roll<0), ball pivot (roll>0), toe-tip pivot (tip>0)
            heel = np.array([0, 0, -.062 * R.height / 1.68]); ball = np.array([bl[0] - y0[0], 0, bl[2] - y0[2] + .008]); tip = np.array([ball[0], 0, ball[2] + .075 * R.height / 1.68]); A = np.array([0, an[1], 0]); rp, rn = np.maximum(f.roll, 0), np.minimum(f.roll, 0)
            qt = qx(f.tip); qb = qmul(qt, qx(rp)); qh = qx(rn); a = np.broadcast_to(A, (T, 3)); a = heel + qrot(qh, a - heel); a = ball + qrot(qx(rp), a - ball); a = tip + qrot(qt, a - tip); qloc = qmul(qmul(qt, qx(rp)), qh)
            qbk = qz(-g * f.bank); a = qrot(qbk, a); qloc = qmul(qbk, qloc); qbl = qmul(qbk, qt); yw = qy(f.yaw); ank = f.p + qrot(yw, a); Qfi = qmul(qmul(yw, qloc), R.Q[fo]); Qbi = qmul(qmul(qmul(yw, qmul(qbl, qh)), qx(-f.toe)), R.Q[ba])
            pole = qrot(slerp(qy(yaw_of(qp)), yw, np.full(T, .55)), np.array([0, 0, 1.])); kn = f.knee; side = qrot(slerp(qy(yaw_of(qp)), yw, np.full(T, .55)), np.array([g, 0, 0.])); pole = pole * np.cos(np.radians(kn))[:, None] + side * np.sin(np.radians(kn))[:, None]
            if hasattr(f, 'pole'): pw = getattr(f, 'pole_w', 1.); pole = f.pole if np.ndim(pw) == 0 and pw >= 1 else unit(pole) * (1 - np.broadcast_to(pw, (T,)))[:, None] + unit(f.pole) * np.broadcast_to(pw, (T,))[:, None]
            if getattr(f, 'ank', None) is not None: ank, Qfi = f.ank, f.q; Qbi = qmul(Qfi, R.lq[ba])      # free foot (sitting, climbing): ankle point and foot rotation given directly
            E, F, ax, over = two_bone(H, ank, R.len(f'thigh_{k}', f'calf_{k}'), R.len(f'calf_{k}', f'foot_{k}'), pole, .006); rep[f'reach_{k}'] = float((over * (f.w > .98)).max()); it = frame(E - H, ax); ic = frame(F - E, ax); w = f.w
            if w.min() >= .999: Qt, Qk, Qf, Qb = it, ic, Qfi, Qbi
            else:
                a = slerp(Qt, it, w); b = slerp(qmul(qinv(Qt), Qk), qmul(qinv(it), ic), w); Qf, Qb = slerp(Qf, Qfi, w), slerp(Qb, Qbi, w); Qt, Qk = a, qmul(a, b)
        Q[:, th], Q[:, ca], Q[:, fo], Q[:, ba] = Qt, Qk, Qf, Qb
    if getattr(s, 'guard', None) is not None: _guard(s, P, Q, float(s.guard))
    # ---- weapon socket
    iw, ih = IDX['weapon_r'], IDX['hand_r']; gp, gq = grips.weapon_in_hand(R, s.grip); wpn = None
    if s.wq is not None: lq_w = qmul(qinv(Q[:, ih]), s.wq); lp_w = qrot(qinv(Q[:, ih]), s.wp - P[:, ih])
    else: lq_w = np.tile(gq, (T, 1)); lp_w = np.tile(gp, (T, 1))
    if s.wq is not None and np.abs(lp_w - gp).max() < .004 and np.degrees(2 * np.arccos(np.clip(np.abs((lq_w * gq).sum(-1)), 0, 1))).max() < .6: lq_w[:] = gq; lp_w[:] = gp
    if np.abs(lp_w - R.lp[iw]).max() > 1e-6: wpn = lp_w
    # ---- to local
    lq = np.zeros((T, NB, 4))
    for i in range(NB):
        n = NAMES[i]
        if 'twist' in n or n == 'weapon_r': continue
        p = PARENT[i]; lq[:, i] = Q[:, i] if p < 0 else qmul(qinv(Q[:, p]), Q[:, i])
    lq[:, iw] = lq_w; twist(R, lq); lq = continuous(lq); pel = P[:, 1].copy()
    if s.loop: lq[-1] = lq[0] * np.sign((lq[-1] * lq[0]).sum(-1, keepdims=True)); pel[-1] = pel[0]
    m = dict(s.meta); m['_report'] = rep; return Anim(R, s.t, lq, pel, wpn, s.name, s.loop, s.fps, m)
KT_LO, KT_UP = .70, -.72
def twist(R, lq):
    """the forearm and upper-arm twist bones take a share of the turn. The turn is unwrapped and kept in the range a real arm has"""
    for k in S2:
        g = SG[k]; a = twist_y(qmul(qinv(R.lq[IDX[f'hand_{k}']]), lq[:, IDX[f'hand_{k}']])); a = np.degrees(np.unwrap(np.radians(a))); a = a + g * 360 * np.round((np.median(-g * a) - 45) / 360); i = IDX[f'lowerarm_twist_01_{k}']; lq[:, i] = qmul(R.lq[i], qy(KT_LO * a))
        a = twist_y(qmul(qinv(R.lq[IDX[f'upperarm_{k}']]), lq[:, IDX[f'upperarm_{k}']])); a = np.degrees(np.unwrap(np.radians(a))); a = a - 360 * np.round(np.median(a) / 360); i = IDX[f'upperarm_twist_01_{k}']; lq[:, i] = qmul(R.lq[i], qy(KT_UP * a))
def continuous(lq):
    d = (lq[1:] * lq[:-1]).sum(-1); s = np.concatenate([np.ones((1, lq.shape[1])), np.cumprod(np.where(d < 0, -1, 1), 0)]); return qnorm(lq) * s[..., None]
def yaw_of(q): f = qrot(q, np.array([0, 0, 1.])); u = qrot(q, np.array([0, 1., 0])); fy = f[..., 1]; h = np.where(np.abs(fy)[..., None] < .9, f, -u * np.sign(fy)[..., None]); return np.degrees(np.unwrap(np.arctan2(h[..., 0], h[..., 2])))

# ------------------------------------------------------------------ building blocks on solved clips
def path(keys, t, loop=None):
    """hand/prop path through moving frames. keys: [(time, frameP (T,3), frameQ (T,4), pos, quat[, mode])]; every key follows its own moving frame, neighbours are blended.
    mode 's' pass through, 'f' stop. returns p, q"""
    if loop and len(keys) > 1:
        ks = [k if len(k) > 5 else (*k, 's') for k in sorted(keys, key=lambda k: k[0])]; r = min(2, len(ks)); keys = [(k[0] - loop, *k[1:]) for k in ks[-r:]] + ks + [(k[0] + loop, *k[1:]) for k in ks[:r]]
    T = len(t); n = len(keys); tm = np.array([k[0] for k in keys], float); X = np.stack([k[1] + qrot(k[2], np.asarray(k[3], float)) for k in keys]); Y = np.stack([qmul(k[2], np.broadcast_to(np.asarray(k[4], float), (T, 4))) for k in keys]); md = [k[5] if len(k) > 5 else 's' for k in keys]
    j = np.clip(np.searchsorted(tm, t, 'right') - 1, 0, max(n - 2, 0)); i = np.arange(T)
    if n == 1: return X[0], Y[0]
    h = np.maximum(tm[j + 1] - tm[j], 1e-6); u = np.clip((t - tm[j]) / h, 0, 1)
    def tan(a):
        o = np.zeros((T, 3)); ok = (a > 0) & (a < n - 1); st = np.array([m == 'f' for m in md])[a]; ok &= ~st; q = i[ok]; o[ok] = (X[a[ok] + 1, q] - X[a[ok] - 1, q]) / (tm[a[ok] + 1] - tm[a[ok] - 1])[:, None]; return o
    v = u[:, None]; H = h[:, None]; p = (2*v**3 - 3*v**2 + 1) * X[j, i] + (v**3 - 2*v**2 + v) * H * tan(j) + (-2*v**3 + 3*v**2) * X[j + 1, i] + (v**3 - v**2) * H * tan(j + 1); return p, slerp(Y[j, i], Y[j + 1, i], u * u * (3 - 2 * u))
