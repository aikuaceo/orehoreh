"""KayKit character clips (Kay Lousberg, CC0) -> the 58-bone skeleton of this folder.
    a = retarget.convert('Digging', people.get_rig('man'), tool='shovel')      # -> anim.Anim, the same object that clips.build returns
    python -I retarget.py list                                   # the 132 clips of the pack
    python -I retarget.py strip Digging [out.jpg] [tool=shovel]  # film strip with the numbers that count (slide, reach, depth)
The ready ones are registered as clips like all others (clips.build('dig', R), group 'kk'): dig pick hammer saw chop crawl sneak sit_chair pickup pushups walk_back strafe_l strafe_r roll_f ...
How it works: every source bone gets the frame rule of rig.py (Y along the bone, X = hinge) in the source's T-pose; that turns its motion into world directions of our limbs, whatever the proportions are.
Pelvis and feet are scaled with the length of the legs, the contact point of a standing foot (heel, sole or ball) is found and held still (or moved with one even speed for loops on the spot, -> meta 'speed'), the legs
then reach the feet by two-bone IK; hands on a tool are placed by IK from the tool. The rest (elbow poles, forearm twist, ground guard, export) is the solver of anim.py."""
import sys, os, glob, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rig import *
import anim, grips, people, mh
from glb import Read
SRC = os.environ.get('KAYKIT', os.path.join(mh.GAMES, '../pk/_nice2dev_assets-3d-games/package/files/kaykit-animations'))
PACK = os.path.join(mh.GAMES, 'art/human/kaykit.npz')      # the used clips, stored here so that they can be rebuilt without the pack
J = ['root', 'hips', 'spine', 'chest', 'head'] + [f'{b}.{s}' for s in 'lr' for b in ('upperarm', 'lowerarm', 'wrist', 'hand', 'upperleg', 'lowerleg', 'foot', 'toes')]; JI = {n: i for i, n in enumerate(J)}
JP = {'root': None, 'hips': 'root', 'spine': 'hips', 'chest': 'spine', 'head': 'chest'}
for _s in 'lr': JP.update({f'upperarm.{_s}': 'chest', f'lowerarm.{_s}': f'upperarm.{_s}', f'wrist.{_s}': f'lowerarm.{_s}', f'hand.{_s}': f'wrist.{_s}', f'upperleg.{_s}': 'hips', f'lowerleg.{_s}': f'upperleg.{_s}', f'foot.{_s}': f'lowerleg.{_s}', f'toes.{_s}': f'foot.{_s}'})
_c = {}
def _lin(tk, v, t):
    """linear keys -> values at t (quaternions with the short way)"""
    if len(tk) == 1: return np.repeat(v[:1], len(t), 0)
    if v.shape[1] == 4: v = v * np.concatenate([[1], np.cumprod(np.where((v[1:] * v[:-1]).sum(1) < 0, -1, 1))])[:, None]
    o = np.stack([np.interp(t, tk, v[:, i]) for i in range(v.shape[1])], 1); return qnorm(o) if v.shape[1] == 4 else o
def names():
    """{clip: file} of the whole pack (needs the pack on this machine)"""
    if 'names' not in _c: _c['names'] = {a['name']: f for f in sorted(glob.glob(SRC + '/rig-medium-*.glb')) for a in Read(f).j['animations']}
    return _c['names']
def rest():
    """rest pose (T-pose) of the source skeleton: local position and rotation per joint"""
    if 'rest' not in _c:
        if os.path.exists(PACK): z = np.load(PACK); _c['rest'] = z['rest_p'], z['rest_q']
        else: r = Read(SRC + '/mannequin-medium.glb'); N = {n['name']: n for n in r.j['nodes']}; _c['rest'] = np.array([N[j].get('translation', [0, 0, 0]) for j in J], float), qnorm(np.array([N[j].get('rotation', [0, 0, 0, 1]) for j in J], float))
    return _c['rest']
def raw(name, fps=30):
    """local tracks of a source clip: duration, p (T,21,3), q (T,21,4). Channels that the file leaves out keep the rest pose"""
    if os.path.exists(PACK):
        z = np.load(PACK)
        if name + '|q' in z: return float(z[name + '|d']), z[name + '|p'].astype(float), qnorm(z[name + '|q'].astype(float))
    f = names()[name]; r = Read(f); a = [a for a in r.j['animations'] if a['name'] == name][0]; d = max(r.j['accessors'][s['input']]['max'][0] for s in a['samplers']); n = max(int(round(d * fps)), 1) + 1; t = np.linspace(0, d, n); p0, q0 = rest(); p, q = np.tile(p0, (n, 1, 1)), np.tile(q0, (n, 1, 1))
    for c in a['channels']:
        nm = r.j['nodes'][c['target']['node']]['name']
        if nm not in JI or c['target']['path'] == 'scale': continue
        s = a['samplers'][c['sampler']]; v = _lin(r.acc(s['input']), r.acc(s['output']), t)
        if c['target']['path'] == 'rotation': q[:, JI[nm]] = v
        else: p[:, JI[nm]] = v
    return d, p, q
def world(p, q):
    P, Q = np.zeros_like(p), np.zeros_like(q)
    for i, n in enumerate(J):
        k = JP[n]
        if k is None: P[:, i], Q[:, i] = p[:, i], q[:, i]
        else: k = JI[k]; P[:, i] = P[:, k] + qrot(Q[:, k], p[:, i]); Q[:, i] = qmul(Q[:, k], q[:, i])
    return P, Q
def _ypr(q):
    m = q2m(q); return np.degrees(np.stack([np.unwrap(np.arctan2(m[..., 0, 2], m[..., 2, 2])), -np.arcsin(np.clip(m[..., 1, 2], -1, 1)), np.unwrap(np.arctan2(m[..., 1, 0], m[..., 1, 1]))], -1))
def _runs(m, loop):
    """index runs of True; for loops a run may go over the seam (indices continue past the end)"""
    n = len(m); o = []; i = 0
    if m.all(): return [np.arange(n)]
    st = int(np.argmin(m)) if loop else 0; k = np.arange(n) + st if loop else np.arange(n); a = m[k % n] if loop else m
    while i < n:
        if a[i]:
            j = i
            while j + 1 < n and a[j + 1]: j += 1
            o.append(k[i:j + 1]); i = j + 1
        else: i += 1
    return o
def _close(m, ok, loop, r=2):
    """closes gaps of up to 2 r frames in a standing phase if the foot stays low meanwhile"""
    n = len(m); p = np.r_[m[-3 * r:], m, m[:3 * r]] if loop else np.r_[[False] * 3 * r, m, [False] * 3 * r]; w = 2 * r + 1; d = np.convolve(p, np.ones(w), 'same') > .5; e = np.convolve(d, np.ones(w), 'same') > w - .5; return m | (e[3 * r:3 * r + n] & ok)
def _spread(idx, val, n, loop):
    """values known at idx (may lie past the end of a loop) -> smooth values for all frames"""
    i = np.concatenate(idx); v = np.concatenate(val)
    if loop: i = np.concatenate([i - n, i, i + n]); v = np.concatenate([v, v, v])
    o = np.argsort(i, kind='stable'); i, v = i[o], v[o]; t = np.arange(n); j = np.clip(np.searchsorted(i, t, 'right') - 1, 0, len(i) - 1); k = np.minimum(j + 1, len(i) - 1); u = np.clip((t - i[j]) / np.maximum(i[k] - i[j], 1), 0, 1); u = u * u * (3 - 2 * u); return v[j] * (1 - u)[:, None] + v[k] * u[:, None]
def convert(name, R=None, loop=None, tool=None, out=None, speed=None, lat=1.35, up=1., sway=.8, bend=1., arms=1., adduct=16., head=.8, guard=0., stance=.030, hold=('r', 'l'), quick=1., fing=None, lift=0., drop=0., step=1., high=1., axis='hands', meta=None, flip=False, still=False, cut=None, clear=.025, touch=None):
    """name = clip of the pack; loop: None = found from the first and last frame; tool = weapon or tool held by the hands (a grip of grips.GRIP, flip = its head is on the side of the right hand); lat = sideways scale of feet and hips (m per unit), up, sway = strength of the vertical and
    horizontal movement of the pelvis, bend = strength of the bending of the back, arms, head = strength of arm and head motion, adduct = degrees that the hanging upper arms come nearer to the body (the source is very stout), quick = play faster, fing = (left, right) finger poses, lift = metres added to the pelvis (lying clips), drop = metres that the whole body is lowered (chairs), step, high = length and height of the steps (the source takes very long strides), axis = the tool lies along the line between the 'hands' or sits firmly in the 'right' hand, still = no treadmill even if the feet move, clear = metres that heel and toe stay above the ground during a step, touch = (hand, height, to the left, forward): the finger tips of this hand go down to that height at the lowest moment, moved sideways and forward by that much"""
    R = R or people.get_rig('man'); d, p, q = raw(name)
    if cut: i0, i1 = (int(round(x * 30)) for x in cut); p, q = p[i0:i1 + 1], q[i0:i1 + 1]; d = (len(p) - 1) / 30
    P, Q = world(p, q); p0, q0 = rest(); P0, Q0 = (x[0] for x in world(p0[None], q0[None])); e = np.degrees(2 * np.arccos(np.clip(np.abs((q[0] * q[-1]).sum(-1)), 0, 1))).max(); loop = (e < 3 and d > .3) if loop is None else loop
    s = anim.Ctl(R, d / quick, loop, name=out or name); t = s.t * quick; tk = np.linspace(0, d, len(p)); T = s.T; h = R.height / 1.68; n_ = T - 1 if loop else T
    P = np.stack([_lin(tk, P[:, i], t) for i in range(len(J))], 1); Q = np.stack([_lin(tk, Q[:, i], t) for i in range(len(J))], 1)
    if loop: P[-1], Q[-1] = P[0], Q[0]
    sm = lambda x, k=2: anim.smooth(x, k, loop); D = lambda n: qmul(Q[:, JI[n]], qinv(Q0[JI[n]])); g = {'l': 1., 'r': -1.}; ident = np.array([0, 0, 0, 1.])
    soft = lambda q_, k: slerp(np.broadcast_to(ident, q_.shape), q_ * np.sign(np.where(q_[..., 3:] == 0, 1, q_[..., 3:])), np.full(T, k)) if k != 1 else q_
    # ---- body
    qp = D('hips'); qc = qmul(qp, soft(qmul(qinv(qp), D('chest')), bend)); qh = qmul(qc, soft(qmul(qinv(D('chest')), D('head')), head)); s.pel_r = _ypr(qnorm(sm(anim.continuous(qp[:, None])[:, 0]))); s.chest = _ypr(qnorm(sm(anim.continuous(qc[:, None])[:, 0]))); s.head = _ypr(qnorm(sm(anim.continuous(qh[:, None])[:, 0])))
    th, fo, ba = IDX['thigh_l'], IDX['foot_l'], IDX['ball_l']; hc0 = np.array([0, P0[JI['upperleg.l']][1], P0[JI['upperleg.l']][2]]); hc = P[:, JI['hips']] + qrot(D('hips'), hc0 - P0[JI['hips']]); leg = np.linalg.norm(P0[JI['upperleg.l']] - P0[JI['lowerleg.l']]) + np.linalg.norm(P0[JI['lowerleg.l']] - P0[JI['foot.l']]); K = (R.len('thigh_l', 'calf_l') + R.len('calf_l', 'foot_l')) / leg; k = np.array([lat * h, K, K]); H0 = np.array([0, R.P[th][1], R.P[th][2]])
    dv = hc - hc0; mean = dv[:n_].mean(0) if loop else dv[0] * 0; mv = mean * [1, 1, 1] + (dv - mean) * [sway, up, sway]; Hc = H0 + mv * k + [0, (lift - drop) * h, 0]
    # ---- feet: contact point of heel, sole or ball
    G, C, F = {}, {}, {}; uy = qrot(qp, np.array([0, 1., 0]))[:, 1]; cw = np.clip((uy - .25) / .4, 0, 1); cw = (cw * cw * (3 - 2 * cw))[:, None]      # feet of a lying body are not planted
    for sd in S2:
        x = np.array([g[sd], 1, 1]); an, bl = R.P[fo] * x, R.P[ba] * x; he = np.array([an[0], 0, an[2] - .062 * h]); a0, b0 = P0[JI['foot.' + sd]], P0[JI['toes.' + sd]]; h0 = a0 * [1, 0, 1] + [0, 0, -.07]; qd = D('foot.' + sd); sc = np.array([1, high, step]); aS, bS = P[:, JI['foot.' + sd]], P[:, JI['toes.' + sd]]; m_ = (aS - a0)[:n_].mean(0) * [0, 0, 1] if loop else np.zeros(3); aS, bS = (x_ + ((aS - a0 - m_) * (sc - 1)) for x_ in (aS, bS)); hS = aS + qrot(qd, h0 - a0); dr = np.array([0, drop * h, 0]); b_ = bl + (bS - b0) * k - dr; h_ = he + (hS - h0) * k - dr; f = qrot(qd, np.array([0, 0, 1.])); pit = -np.degrees(np.arcsin(np.clip(f[:, 1], -1, 1))); w = np.clip((pit + 7) / 14, 0, 1); w = (w * w * (3 - 2 * w))[:, None]
        ank = w * (b_ - qrot(qd, bl - an)) + (1 - w) * (h_ - qrot(qd, he - an)); qy_ = qy(anim.yaw_of(qd)); org = w * (b_ - qrot(qy_, (bl - an) * [1, 0, 1])) + (1 - w) * (h_ - qrot(qy_, (he - an) * [1, 0, 1])); ank = ank * cw + (an + (aS - a0) * k - dr) * (1 - cw); low = lambda a_, qd=qd, bl=bl, an=an, he=he: np.minimum(a_[:, 1] + qrot(qd, bl - an)[:, 1] - bl[1] * .9, a_[:, 1] + qrot(qd, he - an)[:, 1]); F[sd] = dict(ank=ank, off=ank - (an + (aS - a0) * k), qd=qd, qy=qy_, org=org, low=low, pit=pit, an=an, bl=bl); C[sd] = low(ank)
    we = {sd: np.exp(-np.clip(C[sd], 0, .5) / (.05 * h))[:, None] + 1e-3 for sd in S2}; Hc = Hc + sm(sum(we[sd] * F[sd]['off'] for sd in S2) / sum(we.values()), 5); s.pel = sm(Hc - qrot(qp, H0 - R.P[1]) - R.P[1])      # the source has very long feet: on tiptoe our pelvis comes nearer to the toes
    fps = s.fps; vz = {sd: np.gradient(F[sd]['org'][:, 2]) * fps for sd in S2}; vx = {sd: np.gradient(F[sd]['org'][:, 0]) * fps for sd in S2}; tread = 0.
    if loop and not still:
        z = np.concatenate([vz[sd][C[sd] < stance * h * .7] for sd in S2]); tread = float(np.median(z)) if len(z) else 0.; tread = 0. if abs(tread) < .12 else tread
    if speed: tread = -speed
    rep = {}; ON = {sd: _close(((C[sd] < stance * h) & (np.abs(vz[sd] - tread) < .55 + .5 * abs(tread)) & (np.abs(vx[sd]) < .55))[:n_], (C[sd] < stance * h * 1.3)[:n_], loop) for sd in S2}
    if loop and tread and not speed and not any(len(i) >= 4 for sd in S2 for i in _runs(ON[sd], loop)):      # the source eases its strides: the average speed of the foot that is down counts
        ON = {sd: (C[sd] < stance * h * .7)[:n_] for sd in S2}; z = [(F[sd]['org'][i[-1] % n_, 2] - F[sd]['org'][i[0] % n_, 2]) / (len(i) - 1) * fps for sd in S2 for i in _runs(ON[sd], loop) if 4 <= len(i) < n_]; tread = float(np.mean(z)) if z else tread
    for sd in S2:
        f = F[sd]; on = ON[sd]; r_ = [i for i in _runs(on, loop) if len(i) >= 4]; ank = f['ank'][:n_].copy()
        if r_:
            dx = []
            for i in r_: o = f['org'][:n_][i % n_].copy(); line = np.zeros((len(i), 3)); tt = (i - i.mean()) / fps; line[:, 2] = tread * tt; m = np.median(o - line, 0); dx.append(np.c_[(line + m - o)[:, 0], -C[sd][:n_][i % n_], (line + m - o)[:, 2]])
            ank += _spread(r_, dx, n_, loop)
            for a_, b_i in zip(r_, r_[1:] + ([r_[0] + n_] if loop else [])):      # a step from one stand to the next leaves the ground
                i = np.arange(a_[-1] + 1, b_i[0]); 
                if len(i) < 4: continue
                j_ = i % n_; far = np.linalg.norm((ank[b_i[0] % n_] - ank[a_[-1] % n_])[[0, 2]] - [0, tread * (b_i[0] - a_[-1]) / fps]); hi = (f['low'](np.r_[ank, ank[:1]] if loop else ank)[j_]).max(); u = (np.arange(len(i)) + 1) / (len(i) + 1); ank[j_, 1] += max(min(.055 * h, .22 * far) - max(hi, 0), 0) * np.sin(np.pi * u) ** 2
                sw = np.r_[ank, ank[:1]] if loop else ank; sole = np.minimum(f['low'](sw), sw[:, 1] + qrot(f['qd'], f['bl'] - f['an'] + np.array([0, -f['bl'][1], .083 * h]))[:, 1])[j_]; ank[j_, 1] += anim.smooth(np.maximum(clear * h * min(far / (.25 * h), 1) * np.minimum(np.sin(np.pi * u) * 2.2, 1) - sole, 0)[:, None], 2, False)[:, 0]      # heel and toe do not brush the ground on the way
        lo = f['low'](np.r_[ank, ank[:1]] if loop else ank); ank = np.r_[ank, ank[:1]] if loop else ank; ank[:, 1] += np.maximum(-lo, 0); st = np.zeros(T); m_ = np.zeros(n_); [m_.__setitem__(i % n_, 1) for i in r_]; st[:n_] = m_; st = np.r_[st[:-1], st[0]] if loop else st; f['st'] = sm(st[:, None], 2)[:, 0]
        x = s.foot[sd]; x.ank = sm(ank, 1); x.q = qmul(f['qd'], R.Q[IDX['foot_' + sd]]); hip = P[:, JI['upperleg.' + sd]]; dl = unit(P[:, JI['foot.' + sd]] - hip); ax = qrot(D('lowerleg.' + sd), np.array([1., 0, 0])); x.pole = sm(unit(np.cross(dl, ax)), 3); rep['contacts_' + sd] = [(round(float(i[0] / fps), 2), round(float((i[-1] + 1) / fps), 2)) for i in r_]
    PP, QQ = anim._spine(s); need = np.zeros(T)      # the pelvis comes down when a standing foot could not reach the ground
    for sd in S2:
        Hj = PP[:, 1] + qrot(QQ[:, 1], R.lp[IDX['thigh_' + sd]]); v = Hj - s.foot[sd].ank; Lm = .992 * (R.len(f'thigh_{sd}', f'calf_{sd}') + R.len(f'calf_{sd}', f'foot_{sd}')); dh = np.linalg.norm(v[:, [0, 2]], axis=1); need = np.maximum(need, np.maximum(v[:, 1] - np.sqrt(np.maximum(Lm ** 2 - dh ** 2, 0)), 0) * np.clip((.8 - dh / Lm) / .2, 0, 1) * np.clip(F[sd]['st'] * 3, 0, 1) * cw[:, 0])
    if need.max() > .002:
        r_ = 3; e_ = np.r_[need[-r_ - 1:-1], need, need[1:r_ + 1]] if loop else np.r_[[need[0]] * r_, need, [need[-1]] * r_]; s.pel[:, 1] -= sm(np.stack([e_[i:i + T] for i in range(2 * r_ + 1)]).max(0)[:, None], r_)[:, 0]
    # ---- arms: directions of the source, wrist kept in the range of a real one
    CP, CQ = s.chest_frame(); hp, hq = {}, {}
    for sd in S2:
        G_ = g[sd]; ub, lb, db = (IDX[f'{b}_{sd}'] for b in ('upperarm', 'lowerarm', 'hand')); ax0 = np.array([0, -G_, 0]); fr = lambda n: frame(np.array([G_, 0, 0.]), ax0); Cu, Cl = (qmul(qinv(Q0[JI[f'{b}.{sd}']]), fr(b)) for b in ('upperarm', 'lowerarm')); Ch = qmul(qinv(Q0[JI[f'hand.{sd}']]), frame(np.array([G_, 0, 0.]), np.array([0, 0, -G_]) * (1 if sd == 'l' else -1) * -1 if 0 else np.array([0, 0, -1.]) if sd == 'l' else np.array([0, 0, 1.])))
        qu, ql, qw = qmul(Q[:, JI[f'upperarm.{sd}']], Cu), qmul(Q[:, JI[f'lowerarm.{sd}']], Cl), qmul(Q[:, JI[f'hand.{sd}']], Ch); S = CP + qrot(CQ, R.P[ub] * [1, 1, 1] - R.P[IDX['spine_03']]); cor = qmul(CQ, qinv(D('chest'))); u_ = qrot(qmul(qinv(CQ), qmul(cor, qu)), np.array([0, 1., 0])); ad = adduct * np.clip(u_[:, 0] * G_ / .5, 0, 1) * np.clip((.35 - u_[:, 1]) / .5, 0, 1); cor = qmul(qmul(CQ, qz(-G_ * ad)), qmul(qinv(CQ), cor)); qu, ql, qw = qmul(cor, qu), qmul(cor, ql), qmul(cor, qw)
        lr = qmul(qinv(ql), qw); tw = twist_y(lr); sw = qmul(lr, qy(-tw)); v = qlog(sw); an = np.degrees(np.linalg.norm(v, axis=1)); lim = 52 * np.tanh(an / 52) / np.maximum(an, 1e-6); qw = qmul(ql, qmul(qexp(v * lim[:, None]), qy(tw))); L1, L2 = R.len(f'upperarm_{sd}', f'lowerarm_{sd}'), R.len(f'lowerarm_{sd}', f'hand_{sd}')
        hp[sd] = sm(S + qrot(qu, np.array([0, L1, 0])) + qrot(ql, np.array([0, L2, 0])), 1); hq[sd] = qnorm(sm(anim.continuous(qw[:, None])[:, 0], 1)); x = s.hand[sd]; x.p, x.q, x.w = hp[sd], hq[sd], np.full(T, 1. * (arms > 0)); x.auto = False; dl = unit(hp[sd] - S); ax = qrot(ql, np.array([1., 0, 0])); bent = np.degrees(np.arccos(np.clip((qrot(qu, np.array([0, 1., 0])) * qrot(ql, np.array([0, 1., 0]))).sum(1), -1, 1))); pw = np.clip((bent - 6) / 14, 0, 1)[:, None]; dflt = qrot(CQ, np.array([.35 * G_, -.75, -.55])); x.pole_root = sm(unit(unit(np.cross(dl, ax)) * pw + unit(dflt) * (1 - pw)), 4)
        if touch and touch[0] == sd:
            tip = (hp[sd] + qrot(hq[sd], np.array([0, .165, .012]) * h))[:, 1]; w = np.clip((tip.max() - tip) / (tip.max() - tip.min()), 0, 1); w = w ** 3 * (10 - 15 * w + 6 * w * w); x.p = hp[sd] = sm(hp[sd] + w[:, None] * np.array([touch[2], touch[1] - tip.min(), touch[3]]) * [h, 1, h], 2)
        if fing: s.fingers(sd, fing[0 if sd == 'l' else 1])
    if tool:
        s.grip = tool; gr = grips.GRIP[tool]; pal = lambda sd: hp[sd] + qrot(hq[sd], np.array([0, .070, .030]) * h); a, b = pal('r'), pal('l'); z = unit(b - a) * (-1 if flip else 1); z = unit(sm(z, 3)); ho = np.clip((np.linalg.norm(z[:, [0, 2]], axis=1) - .35) / .5, 0, 1)[:, None]; pr = lambda v_: unit(v_ - (v_ * z).sum(-1, keepdims=True) * z); yh = pr(np.array([0, 1., 0])) * ho + pr(qrot(qy(anim.yaw_of(CQ)), np.array([0, 0, 1.]))) * (1 - ho); gw = grips.weapon_in_hand(R, tool)[1]; qr_ = qmul(hq['r'], gw)
        if axis == 'right': z, yh = qrot(qr_, np.array([0, 0, 1.])), qrot(qr_, np.array([0, 1., 0]))
        z = unit(sm(z, 3)); yv = unit(sm(unit(yh - (yh * z).sum(-1, keepdims=True) * z), 4)); xv = unit(np.cross(yv, z)); yv = np.cross(z, xv); q_ = m2q(np.stack([xv, yv, z], -1)); mid = (a + b) / 2; hl = np.asarray(gr['l']['at'], float) if gr.get('l') else np.zeros(3); hr = np.asarray(gr['r']['at'], float); wp = sm(mid - qrot(q_, (hl + hr) / 2 * h) if 'l' in hold and gr.get('l') and axis != 'right' else a - qrot(q_, hr * h), 1); wq = qnorm(sm(anim.continuous(q_[:, None])[:, 0], 1)); mv = np.zeros_like(wp)
        for _ in range(8 if 'l' in hold and gr.get('l') else 0):      # an arm that cannot reach the handle pulls the tool nearer
            for sd in hold:
                g_p, _q = grips.hand_on_weapon(R, tool, sd); S = CP + qrot(CQ, R.P[IDX[f'upperarm_{sd}']] - R.P[IDX['spine_03']]); v = wp + mv + qrot(wq, g_p) - S; dd = np.linalg.norm(v, axis=1, keepdims=True); mv -= v / dd * np.maximum(dd - .975 * (R.len(f'upperarm_{sd}', f'lowerarm_{sd}') + R.len(f'lowerarm_{sd}', f'hand_{sd}')), 0)
        s.weapon(wp + sm(mv, 4), q=wq, hold=hold)
        for sd in hold:
            x = s.hand[sd]; x.auto = True
            if axis == 'hands' or sd == 'l': x.free = (((1, 0, 0), -30, 40, 8, 0, 60), ((0, 0, 1), -180, 160, 18, 0, 400)); x.wt = (1., 1.2, .6, 0., .5)      # round handles: the hand may turn on the wood
    s.guard = guard; s.meta.update(meta or {}); s.meta['speed'] = round(-tread, 2) if abs(tread) > 0 else 0
    if not tool: s.meta.setdefault('prop', None)
    a = anim.solve(s); a.meta['_contacts'] = rep
    for sd in S2:      # toes stay flat while the heel comes up
        i, j = IDX['ball_' + sd], IDX['foot_' + sd]; f = F[sd]; w = f['st'] * np.clip(f['pit'] / 12, 0, 1); flat = qmul(qinv(a.Q[:, j]), qmul(f['qy'], R.Q[i])); a.lq[:, i] = slerp(np.broadcast_to(R.lq[i], flat.shape), flat, w)
    a.refk(); a.lq = anim.continuous(a.lq); return a
def pack(ns):
    """stores the raw tracks of the named clips in art/human/kaykit.npz (CC0), so that they can be converted again without the pack"""
    p0, q0 = rest(); o = {'rest_p': p0, 'rest_q': q0}
    for n in ns: d, p, q = raw(n); o[n + '|d'] = d; o[n + '|p'] = p.astype(np.float32); o[n + '|q'] = q.astype(np.float32)
    np.savez_compressed(PACK, **o); return os.path.getsize(PACK)
def store():
    import clips_kk; return pack([s for s, _ in clips_kk.KK.values()])
if __name__ == '__main__':
    a = sys.argv[1:] or ['list']
    if a[0] == 'list':
        for f in sorted(set(names().values())): print(os.path.basename(f) + ':', ' '.join(n for n, x in names().items() if x == f))
    if a[0] == 'store': print('art/human/kaykit.npz', store() // 1024, 'KB')
    if a[0] == 'strip':
        import check
        kw = dict(x.split('=') for x in a[2:] if '=' in x); f = [x for x in a[2:] if '=' not in x]; c = convert(a[1], **{k: (float(v) if v.replace('.', '').replace('-', '').isdigit() else v) for k, v in kw.items()}); check.strip(c, f[0] if f else a[1] + '.jpg', 10, prop=c.meta.get('prop')); print(c.name, 'dur %.2f loop %s speed %s' % (c.dur, c.loop, c.meta.get('speed')), c.meta['_report'], 'lowest', check.lowest(c))
