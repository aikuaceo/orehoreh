# vlite.py — 블렌더 없이 진짜 모양을 만든다: 모서리 깎기(한 단)와 가려진 면 지우기를 가벼운 셈으로 한다. LITE=1 python -I build.py <id> geo
import os, math, ctypes, numpy as np, vkit as K
def clean(m, d=1e-5):
    """같은 자리의 꼭짓점을 하나로, 쪼그라든 면은 버린다"""
    key = {}; ix = [key.setdefault(tuple(q), len(key)) for q in np.round(m.v / d).astype(np.int64).tolist()]; V = np.zeros((len(key), 3)); V[ix] = m.v; F, T = [], []
    for q, t in zip(m.f, m.tag):
        r = [ix[i] for i in q]; r = [a for a, b in zip(r, r[1:] + r[:1]) if a != b]
        if len(set(r)) >= 3: F.append(r); T.append(t)
    return V, F, T
def newell(V, q):
    p = V[q]; n = np.cross(p, np.roll(p, -1, 0)).sum(0); return n / (np.linalg.norm(n) + 1e-30)
def bevel(m, w, seg=1, ang=30, convex_only=False, sel=None, fix=True):
    if not w: return m
    V, F, T = clean(m); N = [newell(V, q) for q in F]; E = {}; at = {}
    for f, q in enumerate(F):
        n = len(q)
        for i, a in enumerate(q): E.setdefault((a, q[(i + 1) % n]), []).append(f); at.setdefault(a, []).append((f, q[i - 1], q[(i + 1) % n]))
    B = set()
    for (a, b), fs in E.items():
        g = E.get((b, a))
        if a > b or not g or len(fs) != 1 or len(g) != 1: continue
        n1, n2 = N[fs[0]], N[g[0]]; c = float(np.clip(n1 @ n2, -1, 1)); d = V[b] - V[a]; d = d / np.linalg.norm(d); s = float(np.cross(n1, n2) @ d); an = math.degrees(math.acos(c)) * (1 if s >= 0 else -1)
        if abs(an) < ang or (convex_only and an < 0) or (sel is not None and not sel(V[a], V[b])): continue
        B.add((a, b)); B.add((b, a))
    if not B: return K.M(V, F, None, T)
    U = lambda a, b: (V[b] - V[a]) / (np.linalg.norm(V[b] - V[a]) + 1e-30)
    def corner(v, f, p, n):
        """w=1 일 때 이 모서리 점의 옮김: ('A',벡터) 둘 다 깎음 / 미끄러짐은 변마다 따로 모은다"""
        i0 = np.cross(N[f], U(p, v)); i1 = np.cross(N[f], U(v, n)); k = 1 + float(i0 @ i1); return (i0 + i1) / max(k, .15)
    slide = {}
    for v, cs in at.items():
        for f, p, n in cs:
            bi, bo = (p, v) in B, (v, n) in B
            if bi == bo: continue
            a, b = (n, p) if bi else (p, n); da, db = U(v, a), U(v, b); s = 1 / max(.2, float(np.linalg.norm(np.cross(da, db)))); slide[(v, a)] = max(slide.get((v, a), 0), s)
    # 겹치지 않을 만큼만 깎는다(블렌더의 clamp 와 같이 온 부품에 한 값)
    lim = w; sh = {}
    for v, cs in at.items():
        for f, p, n in cs:
            if (p, v) in B and (v, n) in B: o = corner(v, f, p, n); sh[(f, v)] = o
    for f, q in enumerate(F):
        for i, a in enumerate(q):
            b = q[(i + 1) % len(q)]; L = np.linalg.norm(V[b] - V[a]); d = (V[b] - V[a]) / (L + 1e-30); t = 0
            for v, sg in ((a, 1), (b, -1)):
                if (f, v) in sh: t += max(0, sg * float(sh[(f, v)] @ d))
                elif (a, b) not in B: t += slide.get((v, b if v == a else a), 0)
            if t > 1e-9: lim = min(lim, .92 * L / t)
    w = max(lim, 0)
    if w < 1e-6: return K.M(V, F, None, T)
    P, key = [], {}
    def pt(x):
        k = tuple(np.round(x / 1e-6).astype(np.int64).tolist()); 
        if k not in key: key[k] = len(P); P.append(x)
        return key[k]
    C = {}
    for v, cs in at.items():
        for f, p, n in cs:
            bi, bo = (p, v) in B, (v, n) in B; sl = lambda a: V[v] + U(v, a) * slide.get((v, a), 0) * w
            C[(f, v)] = [pt(V[v] + sh[(f, v)] * w)] if bi and bo else [pt(sl(n))] if bi else [pt(sl(p))] if bo else list(dict.fromkeys((pt(sl(p)), pt(sl(n)))))
    O, G = [], []
    def add(q, t):
        q = [a for a, b in zip(q, q[1:] + q[:1]) if a != b]
        if len(set(q)) >= 3: O.append(tuple(q)); G.append(t)
    for f, q in enumerate(F): add([x for v in q for x in C[(f, v)]], T[f])
    for a, b in B:
        if a < b: fa, fb = E[(a, b)][0], E[(b, a)][0]; add([C[(fa, b)][0], C[(fa, a)][-1], C[(fb, a)][0], C[(fb, b)][-1]], 1)
    for v, cs in at.items():
        if not any((v, n) in B or (p, v) in B for f, p, n in cs): continue
        nx = {n: (f, p) for f, p, n in cs}; pv = {p for f, p, n in cs}; left = {f for f, _, _ in cs}
        for f0, p0, n0 in sorted(cs, key=lambda c: c[2] in pv):
            if f0 not in left: continue
            q, f, p = [], f0, p0
            while f in left:
                left.discard(f); q += C[(f, v)][::-1]
                if p not in nx: break
                f, p = nx[p]
            add(list(q), 1)
    return K.M(np.array(P), O, None, G)
def cull(s, rays=26, dist=2.5, keep=()):
    so = ctypes.CDLL(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'art/vehicles/cache/ao.so')); q_ = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t)); Fl, I, U8 = ctypes.c_float, ctypes.c_int, ctypes.c_ubyte
    D = []; ga = math.pi * (3 - math.sqrt(5))
    for i in range(rays * 2): y = 1 - (i + .5) / rays; r = math.sqrt(max(0, 1 - y * y)); D.append((r * math.cos(ga * i), y, r * math.sin(ga * i)))
    D = np.array(D, np.float32); by = {}; hidden = {}
    for p in s.pieces: by.setdefault(p.node, []).append(p)
    for nd, ps in by.items():
        if s.nodes[nd].get('kind') == 'track': continue
        V, X = [], []
        for p in ps:
            if p.variant or p.opt.get('noocc') or p.mat in ('glass', 'clear'): continue
            V += [p.m.v[[q[0], q[i], q[i + 1]]] for q in p.m.f for i in range(1, len(q) - 1)]
        if not V: continue
        tri = np.ascontiguousarray(np.array(V, np.float32).reshape(-1, 9)); S, FI, NS, own, nf = [], [], [], [], 0
        for p in ps:
            if p.opt.get('nocull') or p.variant: hidden[id(p)] = [False] * len(p.m.f); continue
            N, A = K.face_normals(p.m); own.append((p, nf))
            for i, q in enumerate(p.m.f):
                c = p.m.v[list(q)]; o = c.mean(0); L = [o] + [o + (x - o) * .86 for x in c] + [(o + (c[j] + c[(j + 1) % len(q)]) / 2) / 2 for j in range(len(q))]
                if A[i] > .25: L += [o + (x - o) * .45 for x in c]
                S += L; FI += [nf] * len(L); NS.append(N[i]); nf += 1
        if not nf: continue
        S = np.ascontiguousarray(np.array(S, np.float32)); FI = np.array(FI, np.int32); NS = np.ascontiguousarray(np.array(NS, np.float32)); vis = np.zeros(nf, np.uint8)
        so.seen(q_(tri, Fl), I(len(tri)), q_(S, Fl), q_(FI, I), I(len(S)), q_(NS, Fl), q_(D, Fl), I(len(D)), Fl(dist), q_(vis, U8))
        for p, k in own: hidden[id(p)] = [not x for x in vis[k:k + len(p.m.f)]]
    gone = 0; grp = {}
    for p in s.pieces: grp.setdefault(id(p.owner or p), []).append(p)
    for ps in grp.values():
        if any(id(p) not in hidden for p in ps): continue
        H = np.array([hidden[id(p)] for p in ps]).all(0)
        if not H.any(): continue
        gone += int(H.sum()) * len(ps)
        for p in ps: k = [i for i in range(len(H)) if not H[i]]; m = p.m; p.m = K.M(m.v, [m.f[i] for i in k], [m.uv[i] for i in k], [m.tag[i] for i in k], [m.grp[i] for i in k])
    s.pieces = [p for p in s.pieces if len(p.m.f)]; return gone
def install(): K.bevel = bevel; K.weld = lambda m, d=1e-5: (lambda c: K.M(c[0], c[1], None, c[2]))(clean(m, d)); K.Vehicle.cull = cull
