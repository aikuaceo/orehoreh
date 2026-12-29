"""Building blocks for clips: stances, gait generator, aiming, weapon carries. Lengths are for the 1.68 m man; s.h scales them."""
import numpy as np
from rig import *
import anim, grips
from anim import K, ramp, pulse, osc, wob, spring, lag, cat, path, SG, Ctl, solve

def start(R, name, dur, loop=False, **meta):
    s = Ctl(R, dur, loop, 60, name); s.h = R.height / 1.68; s.meta.update(meta); s.chest = np.zeros((s.T, 3)); s.head = np.zeros((s.T, 3)); return s

# ------------------------------------------------------------------ feet
def foot_offset(R, k, roll, tip=0.):
    """ankle offset from the foot base point for a roll angle (same rule as anim.solve)"""
    roll = np.asarray(roll, float); an, bl = R.P[IDX[f'foot_{k}']], R.P[IDX[f'ball_{k}']]; heel = np.array([0, 0, -.062 * R.height / 1.68]); ball = np.array([bl[0] - an[0], 0, bl[2] - an[2] + .008]); A = np.array([0, an[1], 0]); a = heel + qrot(qx(np.minimum(roll, 0)), np.broadcast_to(A - heel, roll.shape + (3,))); return ball + qrot(qx(np.maximum(roll, 0)), a - ball)
def sole_low(R, k, roll, toe):
    """height of the lowest sole point (heel, ball, toe tip) above the foot base point"""
    h = R.height / 1.68; an, bl = R.P[IDX[f'foot_{k}']], R.P[IDX[f'ball_{k}']]; r = np.radians(np.maximum(roll, 0)); n = np.radians(np.minimum(roll, 0)); f = bl[2] - an[2] + .008; heel = np.sin(r) * (f + .062 * h); ball = np.sin(-n) * (f + .062 * h); tip = ball + np.sin(np.radians(toe) - n) * .075 * h; return np.minimum(np.minimum(heel, ball), tip)
def gait(s, v, D, z0, hs=-20, to=55, flat=.12, rise=.42, swing=(), width=None, yaw=6, tz=-.35, cycles=1, phase=0., hs_side=0., clear=.022):
    """walking / running on the spot. v = ground speed (m/s for this rig), D = share of the stride on the ground, z0 = middle of the contact path in front of the rest ankle,
    hs / to = foot pitch at heel strike / toe-off, flat = phase where the sole is flat, rise = phase where the heel leaves the ground,
    swing = [(u 0..1, ankle z, ankle y, pitch)], tz = foot speed (times v) just before landing. Phase 0 = left heel strike."""
    R, T = s.R, s.dur / cycles; h = s.h; s.meta['speed'] = round(v, 4); s.meta['steps'] = [round((T * c + p * T) % s.dur, 3) for c in range(cycles) for p in ((1 - phase) % 1, (1.5 - phase) % 1)]; s.ph = {}
    for k in S2:
        f = s.foot[k]; ph = (s.t / T + phase + (0 if k == 'l' else .5)) % 1.; s.ph[k] = ph; st = ph < D; L = v * T
        roll_st = np.interp(ph, [0, 1], [0, 0]); roll_st = K(np.clip(ph, 0, D), [(0, hs, 'd'), (flat, 0, 'f'), (rise, 0, 'f'), (D, to, 'l')])
        zst = z0 * h + L * (D / 2 - ph)
        # swing: C1 ankle path
        def off(r): return foot_offset(R, k, np.array([r]))[0]
        e = 1e-3; droll = (K(np.array([D]), [(0, hs, 'd'), (flat, 0, 'f'), (rise, 0, 'f'), (D, to, 'l')])[0] - K(np.array([D - e]), [(0, hs, 'd'), (flat, 0, 'f'), (rise, 0, 'f'), (D, to, 'l')])[0]) / e
        a0 = off(to) + [0, 0, z0 * h - L * D / 2]; v0 = (off(to) - off(to - droll * e)) / e + [0, 0, -L]; a1 = off(hs) + [0, 0, z0 * h + L * D / 2]; v1 = np.array([0, -.25 * h, tz * L])
        tk = [0.] + [q[0] for q in swing] + [1.]; X = np.array([a0[1:]] + [[q[2] * h, q[1] * h] for q in swing] + [a1[1:]]); rk = np.array([to] + [q[3] for q in swing] + [hs], float); dur = 1 - D
        u = np.clip((ph - D) / dur, 0, 1); an = hermite(tk, X, u, v0[1:] * dur, v1[1:] * dur); rl = hermite(tk, rk[:, None], u, np.array([droll * dur * .8]), np.array([0.]))[:, 0]
        roll = np.where(st, roll_st, rl); o = foot_offset(R, k, roll); f.roll[:] = roll; f.p[:, 2] = np.where(st, zst, an[:, 1] - o[:, 2]); f.p[:, 1] = np.where(st, 0, an[:, 0] - o[:, 1]); f.toe[:] = np.where(st, 0, -np.maximum(rl, 0) * ramp(u, 0, .22) * .8 + 12 * pulse(u, .5, .85, .9, 1.))
        low = f.p[:, 1] + sole_low(R, k, f.roll, f.toe); want = clear * h * np.sin(np.pi * np.clip(u, 0, 1)) ** .7; f.p[:, 1] += np.where(st, 0, np.maximum(want - low, 0))
        w = (s.R.P[IDX[f'foot_{k}']][0] * SG[k] if width is None else width * h) + hs_side * h; f.p[:, 0] = SG[k] * w; f.yaw[:] = SG[k] * yaw
    return s
def hermite(tk, X, u, m0, m1):
    """C1 path through X at tk with given end tangents, Catmull-Rom inside"""
    tk = np.asarray(tk, float); X = np.asarray(X, float); n = len(tk); M = np.zeros_like(X); M[0], M[-1] = m0, m1
    for i in range(1, n - 1): a, b = tk[i] - tk[i-1], tk[i+1] - tk[i]; M[i] = ((X[i] - X[i-1]) / a * b + (X[i+1] - X[i]) / b * a) / (a + b)
    j = np.clip(np.searchsorted(tk, u, 'right') - 1, 0, n - 2); H = (tk[j+1] - tk[j]); w = ((u - tk[j]) / H)[:, None]; H = H[:, None]; return (2*w**3-3*w**2+1)*X[j] + (w**3-2*w**2+w)*H*M[j] + (-2*w**3+3*w**2)*X[j+1] + (w**3-w**2)*H*M[j+1]
def fit_legs(s, knee=8., keep=.0, legs=('l', 'r'), it=4, soft=.012):
    """lower the pelvis just enough so that no planted leg is straighter than `knee` degrees"""
    R = s.R
    for _ in range(it):
        need = []
        for k in legs:
            f = s.foot[k]; H = R.P[1] + s.pel + qrot(ypr(*s.pel_r.T), R.lp[IDX[f'thigh_{k}']]); a = foot_offset(R, k, f.roll); A = f.p + qrot(qy(f.yaw), a); l1, l2 = R.len(f'thigh_{k}', f'calf_{k}'), R.len(f'calf_{k}', f'foot_{k}'); Dm = np.sqrt(l1*l1 + l2*l2 + 2*l1*l2*np.cos(np.radians(knee))); hz = np.hypot(H[:, 0] - A[:, 0], H[:, 2] - A[:, 2]); top = A[:, 1] + np.sqrt(np.maximum(Dm**2 - hz**2, 1e-4)); need.append(np.where(f.w > .5, H[:, 1] - top, -1.))
        d = np.stack(need); m = d.max(0); m = np.log(np.exp((d - m) / soft).sum(0)) * soft + m; s.pel[:, 1] -= np.where(m > -soft * 2, soft * np.log1p(np.exp(np.clip(m / soft, -50, 50))), 0)
    return s

def kneel(s, side, knee, back=8., roll=78., pel=(0, 0), knee_y=.058, w=None):
    """one knee on the ground. knee = (x, z) of the knee, back = direction of the shin (degrees outward from straight back), pel = (x, z) of the pelvis. Sets the foot, its pole and the pelvis height"""
    R = s.R; h = s.h; g = SG[side]; f = s.foot[side]; T = s.T; k = np.broadcast_to(np.asarray(knee, float) * h, (T, 2)); pel = np.broadcast_to(np.asarray(pel, float) * h, (T, 2)); s.pel[:, 0] = pel[:, 0]; s.pel[:, 2] = pel[:, 1]; hip0 = R.P[1] * [1, 0, 1] + s.pel * [1, 0, 1] + qrot(ypr(*s.pel_r.T), R.lp[IDX[f'thigh_{side}']]); l1, l2 = R.len(f'thigh_{side}', f'calf_{side}'), R.len(f'calf_{side}', f'foot_{side}')
    dh = np.hypot(hip0[:, 0] - k[:, 0], hip0[:, 2] - k[:, 1]); s.pel[:, 1] = knee_y * h + np.sqrt(np.maximum(l1**2 - np.minimum(dh, l1 * .97)**2, 1e-4)) - hip0[:, 1] - R.P[1][1]
    b = np.broadcast_to(np.asarray(back, float), (T,)); f.roll[:] = roll; o = foot_offset(R, side, f.roll); ay = o[:, 1]; r = np.sqrt(l2**2 - (ay - knee_y * h)**2); d = np.stack([g * np.sin(np.radians(b)), 0 * b, -np.cos(np.radians(b))], 1); K_ = np.stack([k[:, 0], np.full(T, knee_y * h), k[:, 1]], 1); A = K_ + d * r[:, None]; A[:, 1] = ay; f.yaw[:] = -g * b; q = qrot(qy(f.yaw), o); f.p[:] = A - q; f.p[:, 1] = 0
    H = hip0.copy(); H[:, 1] = R.P[1][1] + s.pel[:, 1] + hip0[:, 1]; f.pole = K_ - (H + A) / 2; return s

# ------------------------------------------------------------------ weapon carries (hold point and yaw/pitch/roll in the chest frame, metres for the 1.68 m man)
CARRY = {
 'low':    ((-.156, -.020, .182), (47, 28, 13)),        # patrol ready: butt by the right shoulder, muzzle down-left
 'port':   ((-.120, -.120, .208), (59, -33, -2)),       # port arms: diagonal in front of the chest, muzzle up-left
 'run':    ((-.150, -.070, .208), (51, 4, 8)),          # combat run: across the body, muzzle left
 'hip':    ((-.200, -.120, .105), (13, -5, 3)),         # fire from the hip / charge
}
def carry(s, a, b=None, w=None, add_p=None, add_r=None, hold=('r', 'l'), grip=None):
    """weapon in the chest frame. a, b = CARRY names (or (p, r)); w = blend 0..1 from a to b; add_p/add_r = small motion on top (T,3)"""
    if grip: s.grip = grip
    A = CARRY[a] if isinstance(a, str) else a; p = np.tile(np.array(A[0]) * s.h, (s.T, 1)); q = np.tile(ypr(*A[1]), (s.T, 1))
    if b is not None: B = CARRY[b] if isinstance(b, str) else b; w_ = np.broadcast_to(w, (s.T,)); p = p + (np.array(B[0]) * s.h - p) * w_[:, None]; q = slerp(q, np.tile(ypr(*B[1]), (s.T, 1)), w_)
    if add_p is not None: p = p + np.asarray(add_p) * s.h
    if add_r is not None: q = qmul(ypr(*np.asarray(add_r, float).T), q)
    P, Q = s.chest_frame(); s.weapon(p, q=q, space=(P, Q), hold=hold); return s

POCKET = np.array([-.124, .208, .104])          # where the butt sits, chest frame
SIGHT = np.array([0, .090, -.050])              # where the eye should be, weapon frame (further back is fine)
BUTT = np.array([0, -.035, -.275])
def aim(s, r, w=1., roll=20., pocket=(0, 0, 0), grip=None, kick=None, sight=SIGHT, back=.16, hold=('r', 'l')):
    """shoulder the weapon and bring the eye behind the sights. r = (T,3) yaw pitch roll of the weapon in root space; w = 0..1 how far the head is on the stock; kick = (T,) metres backwards"""
    s.grip = grip or s.grip; R = s.R; h = s.h; sight = np.asarray(sight) * h; r = np.broadcast_to(np.asarray(r, float), (s.T, 3)); q = ypr(*r.T); Pc, Qc = s.chest_frame(); b = Pc + qrot(Qc, (POCKET + np.asarray(pocket)) * h); p = b - qrot(q, BUTT * h)
    w = np.broadcast_to(np.asarray(w, float), (s.T,)); qh = qmul(q, ypr(2., 3., roll)); i, j = IDX['neck_01'], IDX['head']; Pn = Pc + qrot(Qc, R.lp[i]); L = np.linalg.norm(R.lp[j]); n = qrot(q, np.array([0, 0, 1.])); a = p + qrot(q, sight * [1, 1, 0]); c = Pn + qrot(qh, R.eye * [-1, 1, 1]); d = a - c; bb = (n * d).sum(1); disc = bb**2 - ((d * d).sum(1) - L * L); z = -bb + np.sqrt(np.maximum(disc, 0)); z = np.clip(z, sight[2] - back * h, sight[2]); need = a + n * z[:, None] - c
    base = qrot(Qc, R.lp[j]); ax = np.cross(base, need); an = np.degrees(np.arctan2(np.linalg.norm(ax, axis=1), (base * need).sum(1))); lim = np.where(an > 48, 48 + 8 * (1 - np.exp(-(an - 48) / 8)), an); qn = qmul(qaxis(unit(ax + 1e-9), lim), Qc); got = c + qrot(qn, R.lp[j]); err = got - (a + n * z[:, None])       # shift the weapon by the rest of the error
    err -= n * np.maximum((err * n).sum(1), 0)[:, None]; p = p + err * w[:, None]; s.aim_err = float(np.linalg.norm(err, axis=1).max()); s.aim_z = (float(z.min()), float(z.max())); s.neck_ang = float(an.max())
    if kick is not None: p = p - n * np.asarray(kick)[:, None] * h
    P0, Q0 = anim._spine(s); s.neck_q = slerp(Q0[:, i], qn, w); s.head_q = slerp(Q0[:, j], qh, w); s.weapon(p, q=q, hold=hold); return s
def breathe(s, amp=1., per=None, ph=0.):
    """slow breath: chest opens, shoulders rise a little"""
    n = max(1, round(s.dur / (per or 3.6))); b = .5 - .5 * np.cos(2 * np.pi * (n * s.t / s.dur + ph)); b = b ** 1.15; s.chest[:, 1] -= 1.5 * amp * b; s.head[:, 1] += .35 * amp * b
    for k in S2: s.clav[k][:, 0] += 1.9 * amp * b
    s.pel[:, 1] += .0025 * amp * b * s.h; s.breath = b; return s

# ------------------------------------------------------------------ pose sequences
def KQ(t, keys, loop=None):
    """spline through rotations. keys = [(time, quat xyzw, mode)]"""
    ks = sorted([k if len(k) > 2 else (*k, 's') for k in keys], key=lambda k: k[0]); q = [np.asarray(ks[0][1], float)]
    for k in ks[1:]: a = np.asarray(k[1], float); q.append(-a if (a * q[-1]).sum() < 0 else a)
    if loop and (q[0] * q[-1]).sum() < 0 and len(q) > 2: q[-1] = -q[-1]
    return qnorm(K(t, [(k[0], tuple(a), k[2]) for k, a in zip(ks, q)], loop))
DIM = dict(pel=3, pr=3, ch=3, hd=3, cl=2, cr=2, al=7, ar=7, wl=1, wr=1, kl=1, kr=1, neck=1)
def seq(s, keys, lead=None, base=None):
    """key poses. keys = [(time, dict(channel=value,...)[, mode])]. A channel is keyed only in the poses that name it.
    channels: pel (x,y,z offset, m of the 1.68 m man)  pr/ch/hd (yaw,pitch,roll of pelvis/chest/head in root space)  cl/cr (shoulder up, forward)
              al/ar (arm FK: flex, abduct, inward turn, elbow, pronate, wrist flex, wrist deviation)  wl/wr (0 FK .. 1 IK)  kl/kr (knee out)
              fl/fr (foot x, z, yaw out, roll, y, toe)  gun (px,py,pz,yaw,pitch,roll in the chest frame, or a CARRY name)
    lead = {channel: seconds} moves a channel earlier (+) or later (-) than the pose times: overlap."""
    lead = lead or {}; L = s.dur if s.loop else None; h = s.h; got = {}
    for k in keys:
        t, d = k[0], k[1]; m = k[2] if len(k) > 2 else 's'
        for c, v in d.items():
            mm = m
            if isinstance(v, list): v, mm = v
            tt = t - lead.get(c, 0); tt = tt % L if L else (tt if 0 < t < s.dur else t); got.setdefault(c, []).append((tt, v, mm))
    for c, v in got.items():
        if c == 'gun':
            v = [(a, (*CARRY[b][0], *CARRY[b][1]) if isinstance(b, str) else b, m) for a, b, m in v]; p = K(s.t, [(a, tuple(b[:3]), m) for a, b, m in v], L); q = KQ(s.t, [(a, ypr(*b[3:6]), m) for a, b, m in v], L); s.gun_p, s.gun_q = p, q; continue
        if c in ('fl', 'fr'):
            f = s.foot[c[1]]; g = SG[c[1]]; w = K(s.t, [(a, tuple(list(b) + [0] * (6 - len(b))), m) for a, b, m in v], L); f.p[:, 0], f.p[:, 2], f.p[:, 1] = w[:, 0] * h, w[:, 1] * h, np.maximum(w[:, 4], 0) * h; f.yaw[:] = g * w[:, 2]; f.roll[:] = w[:, 3]; f.toe[:] = w[:, 5]; continue
        w = K(s.t, v, L)
        if c == 'pel': s.pel[:] = w * h
        elif c == 'pr': s.pel_r[:] = w
        elif c == 'ch': s.chest[:] = w
        elif c == 'hd': s.head[:] = w
        elif c in ('cl', 'cr'): s.clav[c[1]][:] = w
        elif c in ('al', 'ar'): s.hand[c[1]].fk[:] = w
        elif c in ('kl', 'kr'): s.foot[c[1]].knee[:] = w
        elif c in ('wl', 'wr'): s.ikw = getattr(s, 'ikw', {}); s.ikw[c[1]] = np.clip(w, 0, 1)
    return s
def step(s, side, t0, t1, to, lift=.055, roll=38, land=-14):
    """move a foot from where it is at t0 to `to` = (x, z, yaw out) at t1; heel leaves first, heel lands first"""
    f = s.foot[side]; t = s.t; h = s.h; u = np.clip((t - t0) / (t1 - t0), 0, 1); i0 = int(np.clip(round(t0 * s.fps), 0, s.T - 1)); a = np.array([f.p[i0, 0], f.p[i0, 2], f.yaw[i0]]); b = np.array([to[0] * h, to[1] * h, SG[side] * to[2]]); e = u * u * u * (u * (6 * u - 15) + 10); on = t >= t0; f.p[on, 0] = (a[0] + (b[0] - a[0]) * e)[on]; f.p[on, 2] = (a[1] + (b[1] - a[1]) * e)[on]; f.yaw[on] = (a[2] + (b[2] - a[2]) * e)[on]
    pre = min(.16, (t1 - t0) * .5); r = roll * pulse(t, t0 - pre, t0 + .12 * (t1 - t0), t0 + .25 * (t1 - t0), t0 + .8 * (t1 - t0)) + land * pulse(t, t0 + .55 * (t1 - t0), t0 + .9 * (t1 - t0), t1, t1 + .09); f.roll += r; m = (u > 0) & (u < 1); low = sole_low(s.R, side, f.roll, f.toe); up = lift * h * np.sin(np.pi * u) ** 1.2; f.p[m, 1] = np.maximum(up - np.minimum(low, 0) * 0, 0)[m]; f.toe[m] = np.maximum(f.toe[m], -np.maximum(f.roll[m], 0) * .5); return s
def gun(s, grip='rifle', hold=('r', 'l'), space=None, add_p=None, add_r=None):
    """use the gun curve made by seq()"""
    s.grip = grip; p, q = s.gun_p * s.h, s.gun_q
    if add_p is not None: p = p + np.asarray(add_p) * s.h
    if add_r is not None: q = qmul(ypr(*np.asarray(add_r, float).T), q)
    s.weapon(p, q=q, space=space or s.chest_frame(), hold=hold); return s
def hand_axes(y, x): return frame(np.asarray(y, float), np.asarray(x, float))
def palm(side, y, z):
    """hand rotation from finger direction y and palm direction z (in whatever frame the hand is keyed)"""
    y = unit(np.asarray(y, float)); z = np.asarray(z, float); z = unit(z - (z @ y) * y); return m2q(np.stack([np.cross(y, z), y, z], -1))
def reach(s, side, keys, w=None, fingers=None, hold_pt=(0, .085, .03)):
    """hand path through moving frames. keys = [(time, space, pos, rot[, mode])], space: 'gun' 'chest' 'pelvis' 'head' 'root' or a bone name of the spine;
    pos = where the middle of the palm goes (metres of the 1.68 m man), rot = quat or (fingers dir, palm dir); space 'gun' with pos = a grip name uses that grip."""
    R = s.R; T = s.T; h = s.h; ks = []
    for k in keys:
        t, sp, p, r = k[:4]; m = k[4] if len(k) > 4 else 's'
        if sp == 'gun': F = (s.wp, s.wq)
        elif sp == 'root': F = (np.zeros((T, 3)), np.tile([0, 0, 0, 1.], (T, 1)))
        else: F = s.frame({'chest': 'spine_03'}.get(sp, sp))
        if isinstance(p, str): gp, gq = grips.hand_on_weapon(R, p, side); ks.append((t, *F, gp, gq, m)); continue
        q = np.asarray(r, float) if np.ndim(r) == 1 and len(r) == 4 else palm(side, *r); pos = np.asarray(p, float) * h - qrot(q, np.asarray(hold_pt) * h); ks.append((t, *F, pos, q, m))
    H = s.hand[side]; H.p, H.q = path(ks, s.t, s.dur if s.loop else None); H.w = np.ones(T) if w is None else (np.asarray(w, float) if not isinstance(w, list) else np.clip(K(s.t, w, s.dur if s.loop else None), 0, 1))
    if fingers: s.fingers(side, fingers)
    return s

def foot_at(s, side, ank, toe, top, pole=None, w=None):
    """free foot: ankle point (m, root space of the 1.68 m man), direction of the toes and of the instep. Used for sitting and climbing"""
    f = s.foot[side]; T = s.T; b = lambda v: np.broadcast_to(np.asarray(v, float), (T, 3)); z = unit(b(toe)); y = unit(b(top) - (b(top) * z).sum(-1, keepdims=True) * z); x = np.cross(y, z); f.ank = b(ank) * s.h; f.q = qmul(m2q(np.stack([x, y, z], -1)), s.R.Q[IDX[f'foot_{side}']])
    if pole is not None: f.pole = b(pole)
    if w is not None: f.w = np.broadcast_to(np.asarray(w, float), (T,)).copy()
    return s
def cross_legs(s, z=0.):
    """sit cross-legged: the right shin lies in front of the left one, outer edge of the feet on the ground"""
    foot_at(s, 'l', (-.035, .062, .185 + z), (-.93, -.12, .34), (.10, .42, .90), (.72, .10, .62)); foot_at(s, 'r', (.050, .062, .300 + z), (.94, -.12, .24), (-.05, .42, .90), (-.74, .10, .62)); return s

def runner(s, v, D, z0, sw, to, y0, amp, lean, chest, head, hs=-6, width=.070, arm=1., ct=13., pt=11.):
    """running at v m/s on the spot (free left arm). y0, amp = height and bounce of the pelvis, lean = pelvis, chest = (yaw, pitch), ct / pt = turning of chest and pelvis"""
    t, T, h = s.t, s.dur, s.h; w = 2 * np.pi / T; gait(s, v * h, D, z0, hs=hs, to=to, flat=.06, rise=.13, width=width, yaw=5, tz=-.5, swing=sw); p = 2 * w * t - 2 * np.pi * D
    s.pel[:, 1] = y0 * h - amp * h * np.cos(p); s.pel[:, 0] = .010 * h * np.sin(w * t); s.pel[:, 2] = .010 * h * np.sin(p); s.pel_r[:] = cat(-pt * np.cos(w * t - .35), lean * .55 + 2 * np.cos(p - .5), 4 * np.sin(w * t + .15)); s.chest[:] = cat(chest[0] + ct * np.cos(w * t - .55), chest[1] + 2.2 * np.cos(p - 1.1), -3 * np.sin(w * t)); s.head[:] = cat(1.5 * np.sin(w * t), head - 1.2 * np.cos(p - 1.1), 0 * t); s.p2 = p; s.w1 = w
    for k in S2: s.clav[k][:, 0] += 2 - 1.8 * np.cos(p - 1.2)
    a = np.cos(w * t - .25) * -1; b = np.cos(w * t - .75) * -1; s.hand['l'].fk[:] = cat(2 + 44 * a * arm, 15 + 3 * a, 14 + 8 * a, 84 + 22 * b, 10, 4 - 8 * b, 0 * t); s.fingers('l', 'relax*.6+fist*.4'); return s
def rifle_runner(s, v, D, z0, sw, to, y0, amp, lean, chest, head, gun='run', hs=-6, width=.066, ct=8.5, pt=9., k=1.):
    """the same with a rifle in both hands. gun = CARRY name or (p, r); the rifle swings a little against the shoulders"""
    runner(s, v, D, z0, sw, to, y0, amp, lean, chest, head, hs, width, 1., ct, pt); t, w, b = s.t, s.w1, np.cos(s.p2 - 1.3); s.hand['l'].fk[:] = (6, 9, 0, 14, 0, 0, 0)
    return carry(s, gun, add_p=cat(-.013 * k * np.sin(w * t - .3), -.013 * k * b, .008 * k * np.sin(s.p2)), add_r=cat(-4.8 * k * np.cos(w * t - 1.), 3.6 * k * b, 3.6 * k * np.sin(w * t - .7)))
