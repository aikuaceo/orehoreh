# vdry.py — 블렌더 없이 모양 코드를 시험할 때(DRY=1) vkit 의 몇 함수를 대신한다.
# 모서리 깎기와 구멍 뚫기는 건너뛰므로 확인용일 뿐이고, 진짜 모양은 test/heavy 안에서 블렌더로 만든다.
import numpy as np, vkit as K
def _area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
def tri2d(loops):
    """귀 자르기(구멍은 다리를 놓아 하나로 잇는다)"""
    P = [p for l in loops for p in l]; o = []; s = 0
    for l in loops: o.append(list(range(s, s + len(l)))); s += len(l)
    O = o[0] if _area(loops[0]) > 0 else o[0][::-1]
    for l, ids in zip(loops[1:], o[1:]):
        h = ids if _area(l) < 0 else ids[::-1]; k = max(range(len(h)), key=lambda i: P[h[i]][0]); h = h[k:] + h[:k]; a = P[h[0]]; b = min(range(len(O)), key=lambda i: (P[O[i]][0] - a[0]) ** 2 + (P[O[i]][1] - a[1]) ** 2 + (1e6 if P[O[i]][0] < a[0] else 0)); O = O[:b + 1] + h + [h[0]] + O[b:]
    T = []; g = 0
    while len(O) > 3 and g < 5000:
        n = len(O); ok = False
        for i in range(n):
            a, b, c = O[i - 1], O[i], O[(i + 1) % n]; A, B, C = P[a], P[b], P[c]; cr = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
            if cr <= 1e-14: continue
            if any(q not in (a, b, c) and all((V[0] - U[0]) * (P[q][1] - U[1]) - (V[1] - U[1]) * (P[q][0] - U[0]) > 1e-12 for U, V in ((A, B), (B, C), (C, A))) for q in O): continue
            T.append((a, b, c)); O.pop(i); ok = True; break
        g += 1
        if not ok: T.append((O[0], O[1], O[2])); O.pop(1)
    return T + [tuple(O)]
class Surf:
    def __init__(s, m):
        t = np.array([(q[0], q[i], q[i + 1]) for q in m.f for i in range(1, len(q) - 1)]); s.a, s.b, s.c = (np.asarray(m.v, float)[t[:, i]] for i in range(3))
    def hit(s, o, d, off=0.0):
        o = np.array(o, float); d = np.array(d, float); d /= np.linalg.norm(d); e1, e2 = s.b - s.a, s.c - s.a; h = np.cross(d, e2); D = (e1 * h).sum(1); ok = abs(D) > 1e-14; f = np.where(ok, 1 / np.where(ok, D, 1), 0); q = o - s.a; u = f * (q * h).sum(1); r = np.cross(q, e1); w = f * (r @ d); t = f * (e2 * r).sum(1); ok &= (u >= -1e-9) & (w >= -1e-9) & (u + w <= 1 + 1e-9) & (t > 1e-9)
        if not ok.any(): raise ValueError('표면을 못 찾음 %s %s' % (tuple(o), tuple(d)))
        t = np.where(ok, t, 1e18); i = int(t.argmin()); n = np.cross(e1[i], e2[i]); n /= np.linalg.norm(n) + 1e-30; n = n if n @ d < 0 else -n; return o + d * t[i] + n * off, n
def install():
    K.tri2d = tri2d; K.Surf = Surf; K.weld = lambda m, d=1e-5: m; K.bevel = lambda m, w, seg=1, ang=30, convex_only=False, sel=None, fix=True: m; K.subdiv = lambda m, n=1: m; K.boolean = lambda a, b, op='DIFFERENCE': a
    K.triangulate = lambda m: K.M(m.v, [(q[0], q[i], q[i + 1]) for q in m.f for i in range(1, len(q) - 1)]); K.Vehicle.cull = lambda s, *a, **k: 0
