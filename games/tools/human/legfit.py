"""Keeps the soles of a figure on the ground when its feet are bigger and its legs shorter than those of the body the clips were made for
(game 3's crowd: legs x .87, feet x 1.27: the toes of the walks dip up to 2.8 cm into the ground). numpy only, needs tools/human on the path.

  in tools/g3/crowd/build.py, mats(), after  P, Q = S.fk(...) :   P, Q = legfit.lift(P, Q, S)          (import legfit: tools/human is on its path)
  other shoes: legfit.lift(P, Q, S, sole=(heel, ball, toe)), z of the finished sole in the rest pose, in metres (the ankle joint of the crowd is at z = .004)
The ankle is raised by exactly the depth of the lowest sole point (a smooth curve over time), hip and knee are solved again, the foot keeps its direction.
Deeper than `deep` nothing is corrected (a flying body, whose height the engine adds later); in between it fades, so nothing jumps."""
import numpy as np
from rig import IDX, NB, PARENT, qmul, qinv, qrot, unit
SOLE = (-.079, .125, .231)      # heel, ball, toe tip of the finished crowd shoe
def _between(a, b): a, b = unit(a), unit(b); q = np.concatenate([np.cross(a, b), 1 + (a * b).sum(-1, keepdims=True)], -1); return q / np.linalg.norm(q, axis=-1, keepdims=True)
def depth(P, Q, S, k, sole=SOLE):
    """height of the lowest sole point of foot k, (T,)"""
    f, b = IDX[f'foot_{k}'], IDX[f'ball_{k}']; o = []
    for j, z in ((f, sole[0]), (f, sole[1]), (b, sole[1]), (b, sole[2])): p = np.array([S.P[f][0], 0, z]); o.append(P[:, j, 1] + qrot(qmul(Q[:, j], np.broadcast_to(qinv(S.Q[j]), Q[:, j].shape)), np.broadcast_to(p - S.P[j], P[:, j].shape))[:, 1])
    return np.minimum.reduce(o)
def lift(P, Q, S, deep=.06, soft=.003, sole=SOLE):
    P, Q = np.array(P, float), np.array(Q, float)
    for k in 'lr':
        th, ca, fo = (IDX[f'{b}_{k}'] for b in ('thigh', 'calf', 'foot')); y = depth(P, Q, S, k, sole); r = np.clip((-y - deep * .6) / (deep * .6), 0, 1); u = soft * np.logaddexp(0, -y / soft) * (1 - r * r * (3 - 2 * r))
        if u.max() < 1e-4: continue
        h, K, A = P[:, th].copy(), P[:, ca].copy(), P[:, fo].copy(); B = A + u[:, None] * [0, 1., 0]; l1, l2 = np.linalg.norm(S.lp[ca]), np.linalg.norm(S.lp[fo]); x = B - h; L = np.linalg.norm(x, axis=1); n = x / L[:, None]; m = K - h; m = m - (m * n).sum(1, keepdims=True) * n
        fw = qrot(qmul(Q[:, th], np.broadcast_to(qinv(S.Q[th]), Q[:, th].shape)), np.broadcast_to([0, 0, 1.], m.shape)); fw = fw - (fw * n).sum(1, keepdims=True) * n; m = unit(m + fw * .02)      # a straight leg bends its knee forwards
        c = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1); K2 = h + n * (l1 * c)[:, None] + m * (l1 * np.sqrt(1 - c * c))[:, None]; q1, q2 = _between(K - h, K2 - h), _between(A - K, B - K2); old = P.copy(); oq = Q.copy()
        for b in range(NB):      # hip, knee and what hangs on them (twist joints); the foot and the toes keep their direction
            t = b
            while t >= 0 and t not in (th, ca, fo): t = PARENT[t]
            if t < 0: continue
            if t == fo: P[:, b] = old[:, b] + (B - A); continue
            q = q1 if t == th else q2; Q[:, b] = qmul(q, oq[:, b]); P[:, b] = (h if t == th else K2) + qrot(q, old[:, b] - (h if t == th else K))
    return P, Q
