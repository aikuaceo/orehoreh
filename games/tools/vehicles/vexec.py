# vexec.py — 비행기 겉에 창과 이음선을 붙이는 도우미
from vkit import *
def pane3(v, SF, pts, face, key, s=1, mat='glass', off=.008, node='hull', th=0, bow=0):
    """몸통 겉에 얇은 판(창, 문)을 붙인다. face='side': pts=(z,y), 's' 쪽 옆면 · 'front': pts=(x,y) 앞면"""
    hit = (lambda a, b: SF.hit((s * 9, b, a), (-s, 0, 0))) if face == 'side' else (lambda a, b: SF.hit((a, b, 40), (0, 0, -1))); at = lambda a, b, o: (lambda r: tuple(np.array(r[0]) + r[1] * o))(hit(a, b))
    P = [at(a, b, off) for a, b in pts]; c2 = np.mean(pts, 0); n = hit(*c2)[1]; k = len(P)
    if k == 4:                                     # 굽은 겉면을 따라가도록 잘게 나눈다
        nu, nv = 5, 4; G = [[tuple(lerp(lerp(pts[0][i], pts[1][i], u / nu), lerp(pts[3][i], pts[2][i], u / nu), w / nv) for i in (0, 1)) for u in range(nu + 1)] for w in range(nv + 1)]; m = M([at(*q, off) for r in G for q in r], [(w * (nu + 1) + u, w * (nu + 1) + u + 1, (w + 1) * (nu + 1) + u + 1, (w + 1) * (nu + 1) + u) for w in range(nv) for u in range(nu)]); P = [at(*q, off) for q in G[0]] + [at(*r[-1], off) for r in G[1:]] + [at(*q, off) for q in G[-1][-2::-1]] + [at(*r[0], off) for r in G[-2:0:-1]]
    else: I = [at(*(c2 + (np.array(q) - c2) * .55), off + .003) for q in pts]; m = M(P + I + [at(*c2, off + .004)], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [(k + i, k + (i + 1) % k, 2 * k) for i in range(k)])
    N = face_normals(m)[0].mean(0); m = m if np.dot(N, n) > 0 else m.flip()
    if th: m = thicken(m, th)
    v.add(m, mat, node, nocull=1, smooth=70, uvk=.8 if mat == 'glass' else 1.0)
    if mat == 'glass': v.seams.append((P + P[:1], .022, .006, 'line'))
def sline(v, SF, pts, s, w=.012, d=.005, closed=True):
    """옆면 이음선(정비 뚜껑, 문 테두리)"""
    Q = list(pts) + ([pts[0]] if closed else []); L = []
    for a, b in zip(Q, Q[1:]): n = max(2, int(math.dist(a, b) / .25)); L += [tuple(SF.hit((s * 9, lerp(a[1], b[1], t / n), lerp(a[0], b[0], t / n)), (-s, 0, 0))[0]) for t in range(n)]
    L.append(tuple(SF.hit((s * 9, Q[-1][1], Q[-1][0]), (-s, 0, 0))[0])); v.seams.append((L, w, d, 'line'))
def half(m, s):
    """x=0 평면으로 잘라 s 쪽 반만 남긴다"""
    V = [tuple(p) for p in m.v]; F = []; mid = {}
    for q in m.f:
        o = []
        for a, b in zip(q, q[1:] + q[:1] if isinstance(q, list) else tuple(q[1:]) + (q[0],)):
            xa, xb = s * V[a][0], s * V[b][0]
            if xa > -1e-9: o.append(a)
            if (xa > 1e-9 and xb < -1e-9) or (xa < -1e-9 and xb > 1e-9):
                k = (min(a, b), max(a, b))
                if k not in mid: t = xa / (xa - xb); mid[k] = len(V); V.append(tuple(V[a][i] + (V[b][i] - V[a][i]) * t for i in range(3)))
                o.append(mid[k])
        if len(o) > 2 and max(s * V[i][0] for i in o) > 1e-6: F.append(tuple(o))
    use = sorted({i for f in F for i in f}); mp = {i: j for j, i in enumerate(use)}; return M([V[i] for i in use], [tuple(mp[i] for i in f) for f in F])
