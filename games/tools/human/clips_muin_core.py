"""Body mechanics for the taekkyeon set of game 3 (clips_muin.py).  Numpy only.
A move = curves for pelvis, chest, head + two tracks per limb:
  leg  : G keys (foot on the ground: x, z, yaw out, roll, y, toe) and A keys (free leg as seen from the hip: direction, stretch, where the knee looks, ankle)
         w = 0 ground .. 1 free.  Directions are ROOT space: az 0 = front, + = the man's left, 180 = back; el -90 = down, 0 = level, 90 = up.
  arm  : A keys in the CHEST frame, mirrored: az 0 = front, 90 = own side, 180 = back, -90 = across the chest; el as above; ext .3-1; turn of the elbow (+ = up/out); pronate, wrist flex, wrist dev
         or hand targets in root / chest / pelvis space (H keys) with a weight.
yaw + = turn left, pitch + = lean forward, roll + = lean to the man's right (same as anim.py).  Lengths for the 1.68 m man."""
import numpy as np
from rig import *
import anim, grips
from anim import K, ramp, pulse, osc, wob, spring, lag, cat, SG, two_bone, twist, continuous, Anim, smooth
from moves import foot_offset, sole_low, KQ, gait, hermite, palm
D2R = np.pi / 180
def vec(az, el): a, e = np.radians(az), np.radians(el); return np.stack([np.sin(a) * np.cos(e), np.sin(e) * np.ones_like(a), np.cos(a) * np.cos(e)], -1)
def ss(a, b, x): u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def wrap(a): return (np.asarray(a, float) + 180) % 360 - 180
def dirK(t, keys, loop=None):
    """spline through directions. keys (t, (az, el), mode)"""
    o = K(t, [(k[0], tuple(vec(*k[1])), k[2] if len(k) > 2 else 's') for k in keys], loop); return unit(o)

def swivel(dv, pole, loop, sig=3.):
    """dv (T,3) limb directions, pole (T,3) wanted elbow directions -> elbow directions whose turn about the limb is smooth (no flips in fast swings)"""
    T = len(dv); n = T - 1 if loop else T; rep = 3 if loop else 1; D = np.concatenate([dv[:n]] * rep); P = np.concatenate([pole[:n]] * rep); P = unit(P - (P * D).sum(1, keepdims=True) * D + 1e-9); E = np.zeros_like(D); E[0] = P[0]
    for i in range(1, len(D)): e = qrot(qbetween(D[i - 1], D[i]), E[i - 1]); e = e - (e @ D[i]) * D[i]; E[i] = e / np.linalg.norm(e)
    X = np.cross(D, E); f = np.unwrap(np.arctan2((P * X).sum(1), (P * E).sum(1))); m = int(np.ceil(sig * 3)); k = np.exp(-.5 * (np.arange(-m, m + 1) / sig) ** 2); k /= k.sum(); f = np.convolve(np.pad(f, m, mode='edge' if not loop else 'reflect', **({} if not loop else dict(reflect_type='odd'))), k, 'valid'); o = E * np.cos(f)[:, None] + X * np.sin(f)[:, None]; o = o[n:2 * n] if loop else o
    return np.concatenate([o, o[:1]]) if loop else o
def qbetween(a, b): c = np.cross(a, b); q = np.array([*c, 1 + a @ b]); return q / max(np.linalg.norm(q), 1e-9)
class LegT: pass
class Move:
    def __init__(s, R, name, dur, loop=False, fps=60, **meta):
        s.R, s.name, s.dur, s.loop, s.fps = R, name, dur, loop, fps; s.T = int(round(dur * fps)) + 1; s.t = np.linspace(0, dur, s.T); s.h = R.height / 1.68; s.L = dur if loop else None; s.meta = dict(meta); T = s.T
        s.pel = np.zeros((T, 3)); s.pr = np.zeros((T, 3)); s.ch = None; s.cx = np.zeros((T, 3)); s.hd = None; s.hx = None; s.pq = s.cq = None; s.look = dict(yaw=0., pitch=4., lim=72., lo=-38., hi=34., soft=2, roll=0.)
        s.spine_w = (.28, .34, .38); s.neck_w = .45; s.leg, s.arm = {}, {}; s.clav = {k: np.zeros((T, 2)) for k in S2}; s.clav_auto = {k: 1. for k in S2}; s.fing = {k: grips.fingers('relax*.55+open*.45', T) for k in S2}
        for k in S2:
            f = LegT(); f.G = np.zeros((T, 6)); f.G[:, 0] = R.P[IDX[f'foot_{k}']][0] / s.h; f.bank = np.zeros(T); f.kn = np.full(T, 8.); f.pv = None; f.A = None; f.Ap = None; f.w = np.zeros(T); f.frame = None; s.leg[k] = f
            a = LegT(); a.d = np.tile(vec(40, -80), (T, 1)); a.v = np.tile([.95, 0, 12, 4, 0.], (T, 1)); a.space = 'chest'; a.H = None; a.w = np.zeros(T); a.drag = None; a.flop = .035; s.arm[k] = a
        s.floor = 0.; s.fit = 6.; s.rep = {}
    def k(s, *keys): return K(s.t, list(keys), s.L)
    # ---------------- body
    def body(s, *keys, lead=None):
        """keys (t, dict(pel, pr, ch|cx, hd|hx, cl, cr), mode): a channel is keyed only where it is named; lead = {channel: seconds earlier}"""
        lead = lead or {}; got = {}
        for q in keys:
            t, d = q[0], q[1]; m = q[2] if len(q) > 2 else 's'
            for c, v in d.items():
                mm = m
                if isinstance(v, list): v, mm = v
                tt = t - lead.get(c, 0); tt = tt % s.L if s.L else (tt if 0 < t < s.dur else t); got.setdefault(c, []).append((tt, v, mm))
        for c, v in got.items():
            w = K(s.t, v, s.L)
            if c == 'pel': s.pel = w.copy()
            elif c == 'pr': s.pr = w.copy()
            elif c == 'ch': s.ch = w.copy()
            elif c == 'cx': s.cx = w.copy()
            elif c == 'hd': s.hd = w.copy()
            elif c == 'hx': s.hx = w.copy()
            elif c == 'cl': s.clav['l'] = w.copy()
            elif c == 'cr': s.clav['r'] = w.copy()
        return s
    # ---------------- legs
    def ground(s, side, *keys, kn=None, bank=None, pv=None):
        """pv = yaw (degrees) at which x, z are meant: all other turns of the foot happen on its ball"""
        f = s.leg[side]; f.pv = pv; f.G = K(s.t, [(k[0], tuple(list(k[1]) + [0] * (6 - len(k[1]))), k[2] if len(k) > 2 else 's') for k in keys], s.L)
        if kn is not None: f.kn = s.k(*kn) if isinstance(kn, list) else np.full(s.T, float(kn))
        if bank is not None: f.bank = s.k(*bank) if isinstance(bank, list) else np.full(s.T, float(bank))
        return s
    def air(s, side, keys, w, frame=None):
        """keys (t, (az, el, ext, knee az, knee el, dorsiflex, toe, foot turn), mode); w keys (t, 0..1); frame None = root, 'yaw' = turns with the pelvis yaw, 'pel' = pelvis"""
        f = s.leg[side]; f.frame = frame; f.d = dirK(s.t, [(k[0], k[1][:2], *(k[2:] or ('s',))) for k in keys], s.L); f.p = dirK(s.t, [(k[0], k[1][3:5], *(k[2:] or ('s',))) for k in keys], s.L); r = K(s.t, [(k[0], (k[1][2], *(list(k[1][5:]) + [0] * (8 - len(k[1])))), *(k[2:] or ('s',))) for k in keys], s.L); f.ext, f.ank = r[:, 0], r[:, 1:]; f.A = True; f.w = np.clip(s.k(*w), 0, 1); return s
    # ---------------- arms
    def swing(s, side, *keys, space='chest', drag=None, flop=None):
        """keys (t, (az, el, ext, elbow turn, pronate, wrist flex, wrist dev), mode)"""
        a = s.arm[side]; a.space = space; a.d = dirK(s.t, [(k[0], k[1][:2], *(k[2:] or ('s',))) for k in keys], s.L); a.v = K(s.t, [(k[0], tuple(list(k[1][2:]) + [0] * (7 - len(k[1]))), *(k[2:] or ('s',))) for k in keys], s.L)
        if drag is not None: a.drag = drag
        if flop is not None: a.flop = flop
        return s
    def hand(s, side, keys, w, hold=(0, .085, .025)):
        """keys (t, space, palm centre xyz, (finger dir, palm dir), mode): the palm goes to a place. space root | chest | pelvis | head"""
        s.arm[side].H = (keys, hold); s.arm[side].w = np.clip(s.k(*w), 0, 1) if isinstance(w, list) else np.full(s.T, float(w)); return s
    def fingers(s, side, x):
        for k in (S2 if side == 'b' else (side,)): s.fing[k] = grips.fingers(x, s.T) if isinstance(x, str) else grips.finger_keys(x, s.t, s.L)
        return s
    # ---------------- solve
    def spine(s):
        R, T = s.R, s.T; P = np.zeros((T, NB, 3)); Q = np.zeros((T, NB, 4)); Q[:, 0] = [0, 0, 0, 1]; qp = ypr(*s.pr.T) if s.pq is None else s.pq; qc = s.cq if s.cq is not None else ypr(*s.ch.T) if s.ch is not None else qmul(qp, ypr(*s.cx.T)); Q[:, 1] = qp; P[:, 1] = R.P[1] + s.pel * s.h; a = np.cumsum(s.spine_w) / sum(s.spine_w)
        for b, w in zip(('spine_01', 'spine_02', 'spine_03'), a): i = IDX[b]; p = PARENT[i]; Q[:, i] = slerp(qp, qc, np.full(T, w)); P[:, i] = P[:, p] + qrot(Q[:, p], R.lp[i])
        if s.hx is not None: qh = qmul(qc, ypr(*s.hx.T))
        elif s.hd is not None: qh = ypr(*s.hd.T)
        else:      # the eyes stay on the target as long as the neck allows
            L = s.look; yc = anim.yaw_of(qc); g = lambda v: v if np.ndim(v) else np.full(T, float(v)); r = wrap(g(L['yaw']) - yc); lim = L['lim']; r = np.clip(r, -lim, lim)
            if L['soft']: r = smooth(r[:, None], L['soft'], s.loop)[:, 0]
            fw = qrot(qc, np.array([0, 0, 1.])); pc = -np.degrees(np.arcsin(np.clip(fw[:, 1], -1, 1))); pt = np.clip(g(L['pitch']) - pc, L['lo'], L['hi']) + pc; qh = ypr(yc + r, pt, g(L['roll']))
        i, j = IDX['neck_01'], IDX['head']; Q[:, i] = slerp(qc, qh, np.full(T, s.neck_w)); P[:, i] = P[:, IDX['spine_03']] + qrot(qc, R.lp[i]); P[:, j] = P[:, i] + qrot(Q[:, i], R.lp[j]); Q[:, j] = qh; return P, Q
    def foot_g(s, k):
        """ankle point, foot and toe rotation of the ground track (reverse foot: heel, ball, tip)"""
        R, T, f, g = s.R, s.T, s.leg[k], SG[k]; fo, ba = IDX[f'foot_{k}'], IDX[f'ball_{k}']; an, bl = R.P[fo], R.P[ba]; y0 = np.array([an[0], 0, an[2]]); G = f.G; roll, toe = G[:, 3], G[:, 5]; heel = np.array([0, 0, -.062 * s.h]); ball = np.array([bl[0] - y0[0], 0, bl[2] - y0[2] + .008]); A = np.array([0, an[1], 0]); rp, rn = np.maximum(roll, 0), np.minimum(roll, 0); qh = qx(rn); a = np.broadcast_to(A, (T, 3)); a = heel + qrot(qh, a - heel); a = ball + qrot(qx(rp), a - ball); ql = qmul(qx(rp), qh); qb = qz(-g * f.bank); a = qrot(qb, a); ql = qmul(qb, ql); yw = qy(g * G[:, 2]); p = np.stack([G[:, 0], np.maximum(G[:, 4], 0), G[:, 1]], 1) * s.h
        if f.pv is not None: of = ball * [1, 0, 1]; p = p + qrot(qy(np.full(T, g * f.pv)), of) - qrot(yw, of)      # the foot turns on its ball, not on the heel
        return p + qrot(yw, a), qmul(qmul(yw, ql), R.Q[fo]), qmul(qmul(qmul(yw, qmul(qb, qh)), qx(-toe)), R.Q[ba]), yw
    def solve(s):
        R, T = s.R, s.T; P, Q = s.spine(); lift = np.zeros(T)
        if s.fit:      # lower the pelvis so that no standing leg is over-stretched
            for _ in range(5):
                need = []
                for k in S2: H = P[:, 1] + qrot(Q[:, 1], R.lp[IDX[f'thigh_{k}']]); A = s.foot_g(k)[0]; l1, l2 = R.len(f'thigh_{k}', f'calf_{k}'), R.len(f'calf_{k}', f'foot_{k}'); Dm = np.sqrt(l1*l1 + l2*l2 + 2*l1*l2*np.cos(np.radians(s.fit))); hz = np.hypot(H[:, 0] - A[:, 0], H[:, 2] - A[:, 2]); need.append(np.where(s.leg[k].w < .02, H[:, 1] - A[:, 1] - np.sqrt(np.maximum(Dm**2 - hz**2, 1e-4)), -1.))
                d = np.maximum(np.stack(need).max(0), 0)
                if d.max() < 1e-4: break
                d = np.maximum(smooth(d[:, None], 2, s.loop)[:, 0], d * .6); lift += d; s.pel[:, 1] -= d / s.h; P, Q = s.spine()
        s.lower = lift; qc = Q[:, IDX['spine_03']]; Pc = P[:, IDX['spine_03']]
        for k in S2:      # ---- arms
            a = s.arm[k]; g = SG[k]; c, u, l, d = (IDX[f'{b}_{k}'] for b in ('clavicle', 'upperarm', 'lowerarm', 'hand')); P[:, c] = Pc + qrot(qc, R.lp[c]); q0 = qmul(qc, R.lq[c]); L1, L2 = R.len(f'upperarm_{k}', f'lowerarm_{k}'), R.len(f'lowerarm_{k}', f'hand_{k}'); La = L1 + L2; dc = a.d * [g, 1, 1]
            if a.space == 'root': dc = qrot(qinv(qc), dc)
            if a.drag: dc = unit(spring(dc, s.fps, a.drag[0], a.drag[1], s.loop, a.drag[2] if len(a.drag) > 2 else 1.))
            S0 = P[:, c] + qrot(q0, R.lp[u]); ext = np.clip(a.v[:, 0], .25, .995); v = dc * ext[:, None]; Hik = None
            if a.H is not None: Hik, Qik = s.hand_path(k, P, Q); w = a.w[:, None]; v = v * (1 - w) + qrot(qinv(qc), Hik - S0) / La * w
            up = np.clip(v[:, 1] + .30, 0, 1.4) * 17 * s.clav_auto[k] + s.clav[k][:, 0]; rch = np.clip((np.linalg.norm(v, axis=1) - .55) / .4, 0, 1); fw = np.clip(v[:, 2] * 17 * rch + np.clip(v[:, 0] * -g, 0, 1) * 14 * rch, -14, 22) * s.clav_auto[k] + s.clav[k][:, 1]; qs = qmul(qmul(qc, qmul(qz(g * up), qy(-g * fw))), R.lq[c]); Q[:, c] = qs; S = P[:, c] + qrot(qs, R.lp[u]); P[:, u] = S
            H = S + qrot(qc, dc) * (La * ext)[:, None]
            if Hik is not None: H = H * (1 - w) + Hik * w
            dv = unit(qrot(qinv(qc), H - S)); wd, wu = ss(.50, .95, -dv[:, 1]), ss(.40, .92, dv[:, 1]); wb = ss(.1, .8, -dv[:, 2]) * (1 - wd - wu); pole = (1 - wd - wu - wb)[:, None] * np.array([.42 * g, -1., -.25]) + wd[:, None] * np.array([.42 * g, .05, -1.]) + wu[:, None] * np.array([1. * g, .0, .30]) + wb[:, None] * np.array([.75 * g, .55, -.2]); pole = unit(pole - (pole * dv).sum(1, keepdims=True) * dv); pole = qrot(qaxis(dv, -g * a.v[:, 1]), pole)
            if getattr(a, 'pole', None) is not None: pw = getattr(a, 'pole_w', 1.); pole = unit(pole * (1 - pw) + np.asarray(a.pole, float) * [g, 1, 1] * pw)
            pole = swivel(unit(H - S), qrot(qc, pole), s.loop, getattr(a, 'sig', 3.)); E, H, ax, over = two_bone(S, H, L1, L2, pole, .02); Qu, Ql = frame(E - S, ax), frame(H - E, ax); wr = a.v[:, 2:].copy(); Qh = qmul(qmul(Ql, qy(g * wr[:, 0])), qmul(R.lq[d], qmul(qx(wr[:, 1]), qz(g * wr[:, 2]))))
            if a.flop:      # loose wrist: the hand drags behind the forearm
                dq = qmul(np.roll(Ql, -1, 0), qinv(np.roll(Ql, 1, 0))); om = qlog(dq) * s.fps / 2
                if not s.loop: om[0], om[-1] = om[1], om[-2]
                else: om[0] = om[-1] = qlog(qmul(Ql[1], qinv(Ql[-2]))) * s.fps / 2
                om = smooth(om, 2, s.loop); r = -om * a.flop; m = np.linalg.norm(r, axis=1, keepdims=True); r = r * (.62 * np.tanh(m / .62) / np.maximum(m, 1e-6)); r *= (1 - a.w)[:, None]; ay = qrot(Qh, np.array([0, 1., 0])); r = r - (r * ay).sum(1, keepdims=True) * ay; Qh = qmul(qexp(r), Qh)
            if Hik is not None: Qh = slerp(Qh, Qik, a.w); s.rep[f'arm_{k}'] = float((over * (a.w > .98)).max())
            Q[:, u], Q[:, l], Q[:, d] = Qu, Ql, Qh; P[:, l] = S + qrot(Qu, R.lp[l]); P[:, d] = P[:, l] + qrot(Ql, R.lp[d])
            for i, n in enumerate(FING):
                q = Q[:, d]
                for j in range(3): b = IDX[f'{n}_0{j+1}_{k}']; e = s.fing[k][:, i, j]; q = qmul(q, qmul(R.lq[b], qmul(qz(g * e[:, 2]), qmul(qy(g * e[:, 1]), qx(e[:, 0]))))); Q[:, b] = q
        for k in S2:      # ---- legs
            f = s.leg[k]; g = SG[k]; th, ca, fo, ba = (IDX[f'{b}_{k}'] for b in ('thigh', 'calf', 'foot', 'ball')); qp = Q[:, 1]; H = P[:, 1] + qrot(qp, R.lp[th]); P[:, th] = H; l1, l2 = R.len(f'thigh_{k}', f'calf_{k}'), R.len(f'calf_{k}', f'foot_{k}'); A, Qg, Qbg, yw = s.foot_g(k); py = qy(anim.yaw_of(qp)); mid = slerp(py, yw, np.full(T, .62)); pole = qrot(mid, np.stack([g * np.sin(np.radians(f.kn)), 0 * f.kn, np.cos(np.radians(f.kn))], 1)); w = f.w; QF = None
            if f.A is not None:
                fr = py if f.frame == 'yaw' else qp if f.frame == 'pel' else np.tile([0, 0, 0, 1.], (T, 1)); da = qrot(fr, f.d); Aa = H + da * ((l1 + l2) * np.clip(f.ext, .28, .999))[:, None]; pa = qrot(fr, f.p); A = A * (1 - w)[:, None] + Aa * w[:, None]; pole = unit(pole) * (1 - w)[:, None] + unit(pa) * w[:, None]
            def leg(A):
                E, F, ax, over = two_bone(H, A, l1, l2, pole, .004); Qt, Qk = frame(E - H, ax), frame(F - E, ax); Qf, Qb = Qg, Qbg
                if f.A is not None: Qfa = qmul(Qk, qmul(R.lq[fo], qmul(qz(-g * f.ank[:, 2]), qx(-f.ank[:, 0])))); Qba = qmul(Qfa, qmul(R.lq[ba], qx(f.ank[:, 1]))); Qf, Qb = slerp(Qg, Qfa, w), slerp(Qbg, Qba, w)
                return E, F, Qt, Qk, Qf, Qb, over
            E, F, Qt, Qk, Qf, Qb, over = leg(A)
            for _ in range(2):      # keep the sole above the ground
                rf = qmul(Qf, qinv(R.Q[fo])); rb = qmul(Qb, qinv(R.Q[ba])); an = R.P[fo]; heel = F + qrot(rf, np.array([0, -an[1], -.062 * s.h])); bj = F + qrot(rf, R.P[ba] - an); bl = bj + qrot(rb, np.array([0, -R.P[ba][1], .008])); tp = bj + qrot(rb, np.array([0, -R.P[ba][1], .075 * s.h])); low = np.minimum(np.minimum(heel[:, 1], bl[:, 1]), tp[:, 1]) - s.floor
                if low.min() > -.002: break
                A = A + np.stack([0 * low, np.maximum(-low, 0), 0 * low], 1); E, F, Qt, Qk, Qf, Qb, over = leg(A)
            s.rep[f'leg_{k}'] = float((over * (w < .02)).max()); Q[:, th], Q[:, ca], Q[:, fo], Q[:, ba] = Qt, Qk, Qf, Qb
        lq = np.zeros((T, NB, 4)); iw = IDX['weapon_r']
        for i in range(NB):
            if 'twist' in NAMES[i] or i == iw: continue
            p = PARENT[i]; lq[:, i] = Q[:, i] if p < 0 else qmul(qinv(Q[:, p]), Q[:, i])
        lq[:, iw] = R.lq[iw]; twist(R, lq); lq = continuous(lq); pel = P[:, 1].copy()
        if s.loop: lq[-1] = lq[0] * np.sign((lq[-1] * lq[0]).sum(-1, keepdims=True)); pel[-1] = pel[0]
        s.meta['_rep'] = s.rep; a = Anim(R, s.t, lq, pel, None, s.name, s.loop, s.fps, s.meta); a.move = s; return a
    def hand_path(s, k, P, Q):
        keys, hold = s.arm[k].H; T = s.T; ks = []
        for q in keys:
            t, sp, p, r = q[:4]; m = q[4] if len(q) > 4 else 's'; F = (np.zeros((T, 3)), np.tile([0, 0, 0, 1.], (T, 1))) if sp == 'root' else (P[:, IDX[{'chest': 'spine_03'}.get(sp, sp)]], Q[:, IDX[{'chest': 'spine_03'}.get(sp, sp)]]); g = SG[k]; mir = np.array([g, 1, 1.]) if sp != 'root' or True else 1.
            rq = palm(k, np.asarray(r[0], float) * mir, np.asarray(r[1], float) * mir); pos = np.asarray(p, float) * mir * s.h - qrot(rq, np.asarray(hold) * s.h); ks.append((t, *F, pos, rq, m))
        return anim.path(ks, s.t, s.L)

# ------------------------------------------------------------------ report on a solved move
def report(a, lunge=None):
    """numbers that show faults: hip range, knee, centre of mass over the foot, foot speed on the ground"""
    R = a.R; s = getattr(a, 'move', None); P, Q = a.P, a.Q; o = {}
    m = {'pelvis': .14, 'spine_01': .10, 'spine_02': .12, 'spine_03': .17, 'head': .08}; W = 0; C = 0
    for b, w in m.items(): C = C + P[:, IDX[b]] * w; W += w
    for k in S2:
        for x, y, w in (('thigh', 'calf', .10), ('calf', 'foot', .045), ('foot', 'ball', .015), ('upperarm', 'lowerarm', .027), ('lowerarm', 'hand', .016), ('hand', 'hand', .006)): C = C + (P[:, IDX[f'{x}_{k}']] * .55 + P[:, IDX[f'{y}_{k}']] * .45) * w; W += w
    o['com'] = C / W
    for k in S2:
        g = SG[k]; th = qmul(qinv(Q[:, 1]), Q[:, IDX[f'thigh_{k}']]); d = qrot(th, np.array([0, 1., 0])); o[f'flex_{k}'] = np.degrees(np.arctan2(d[:, 2], -d[:, 1])); o[f'abd_{k}'] = np.degrees(np.arcsin(np.clip(d[:, 0] * g, -1, 1))); u, v = unit(P[:, IDX[f'calf_{k}']] - P[:, IDX[f'thigh_{k}']]), unit(P[:, IDX[f'foot_{k}']] - P[:, IDX[f'calf_{k}']]); o[f'knee_{k}'] = np.degrees(np.arccos(np.clip((u * v).sum(1), -1, 1))); y = np.minimum(P[:, IDX[f'foot_{k}'], 1] - R.P[IDX[f'foot_{k}']][1], P[:, IDX[f'ball_{k}'], 1] - R.P[IDX[f'ball_{k}']][1]); o[f'y_{k}'] = y
        v = np.gradient(P[:, IDX[f'ball_{k}']], a.t, axis=0); o[f'v_{k}'] = np.hypot(v[:, 0], v[:, 2])
    return o
