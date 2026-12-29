"""trim_body.py <in folder> <out folder> <triangles> names… : fewer triangles for the near level of finished bodies.
A vertex is dropped by moving its triangles to a neighbour (every kept vertex stays exactly where it was, with its picture place and its bones), the flattest places first.
Never touched: open edges, picture seams (doubled vertices), hands and neck. Cost in metres = distance from the new surface + shift of the picture + change of the bones."""
import sys, json, base64, struct, heapq, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pack import Pack
DT = {'i1': np.int8, 'u1': np.uint8, 'i2': np.int16, 'u2': np.uint16, 'f4': np.float32, 'i4': np.int32, 'u4': np.uint32}
def load(f):
    raw = base64.b64decode(json.load(open(f))['b64']); k = struct.unpack('<I', raw[:4])[0]; h = json.loads(raw[4:4 + k]); b = raw[4 + k:]
    A = {n: np.frombuffer(b, DT[t], c, o).reshape(-1, d) if d > 1 else np.frombuffer(b, DT[t], c, o) for n, (t, o, c, d) in h['arrays'].items()}; return h, A
def trim(P, uv, J, W, T, goal, lock):
    """P {who: (n,3) metres}; returns the kept vertices and the new triangles"""
    who = list(P); X = P[who[0]].astype(float); n = len(X); T = [tuple(int(x) for x in t) for t in T]; live = [True] * len(T); at = [set() for _ in range(n)]
    for i, t in enumerate(T):
        for v in t: at[v].add(i)
    w = np.zeros((n, 64)); np.add.at(w, (np.arange(n)[:, None], J), W / 255.); ed = {}
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): ed[min(a, b), max(a, b)] = ed.get((min(a, b), max(a, b)), 0) + 1
    fix = lock.copy()
    for (a, b), c in ed.items():
        if c != 2: fix[a] = fix[b] = True
    key = {}; dup = np.zeros(n, bool)
    for i, p in enumerate(map(tuple, np.round(X * 5000).astype(int))):
        if p in key: dup[i] = dup[key[p]] = True
        else: key[p] = i
    fix |= dup; nrm = lambda a, b, c: np.cross(b - a, c - a); UV = uv.astype(float) / 65535.
    def cost(u):
        """best neighbour for u -> (cost, neighbour)"""
        ring = [T[i] for i in at[u]]; nb = {v for t in ring for v in t if v != u}; best = (9., -1)
        if len(nb) != len(ring): return best
        for v in nb:
            new = [tuple(v if x == u else x for x in t) for t in ring if v not in t]; ok = True; c = 9.
            # shared neighbours must be exactly two, or the surface folds
            nv = {x for i in at[v] for x in T[i] if x != v}
            if len(nb & nv) != 2: continue
            for t0, t1 in zip([t for t in ring if v not in t], new):
                a, b = nrm(*X[list(t0)]), nrm(*X[list(t1)]); la, lb = np.linalg.norm(a), np.linalg.norm(b)
                if lb < 2e-7 or a @ b < .86 * la * lb: ok = False; break
                e = [np.linalg.norm(X[t1[i]] - X[t1[(i + 1) % 3]]) for i in range(3)]
                if lb / max(e) ** 2 < .12: ok = False; break      # no needles
            if not ok: continue
            for t1 in new:
                a, b, d = X[list(t1)]; N = nrm(a, b, d); L2 = N @ N; q = X[u]; s = np.array([nrm(q, b, d) @ N, nrm(a, q, d) @ N, nrm(a, b, q) @ N]) / L2
                if s.min() < -.12: continue
                s = np.clip(s, 0, 1); s /= s.sum(); g = np.linalg.norm(s @ X[list(t1)] - q) * 1.6 + np.linalg.norm(s @ UV[list(t1)] - UV[u]) * .9 + np.abs(s @ w[list(t1)] - w[u]).sum() * .045
                for k in who[1:3]: g = max(g, np.linalg.norm(s @ P[k][list(t1)] - P[k][u]) * 1.6)
                c = min(c, g)
            if c < best[0]: best = (c, v)
        return best
    H = []; stamp = [0] * n; cnt = len(T); worst = 0.
    for u in range(n):
        if not fix[u] and at[u]:
            c, v = cost(u)
            if v >= 0: heapq.heappush(H, (c, u, v, 0))
    dead = np.zeros(n, bool)
    while cnt > goal and H:
        c, u, v, s = heapq.heappop(H)
        if dead[u] or s != stamp[u]: continue
        c2, v2 = cost(u)
        if v2 < 0: continue
        if c2 > c + 1e-9 or v2 != v: stamp[u] += 1; heapq.heappush(H, (c2, u, v2, stamp[u])); continue
        nb = {x for i in at[u] for x in T[i] if x != u}; worst = max(worst, c)
        for i in list(at[u]):
            t = T[i]
            if v in t:
                live[i] = False; cnt -= 1
                for x in t: at[x].discard(i)
            else: T[i] = tuple(v if x == u else x for x in t); at[v].add(i)
        at[u] = set(); dead[u] = True
        for x in nb:
            if not fix[x] and not dead[x]:
                c, y = cost(x); stamp[x] += 1
                if y >= 0: heapq.heappush(H, (c, x, y, stamp[x]))
    T = np.array([t for t, l in zip(T, live) if l]); keep = np.unique(T); m = np.full(n, -1); m[keep] = np.arange(len(keep)); return keep, m[T], worst, int(dead.sum())
if __name__ == '__main__':
    src, out, goal = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(out, exist_ok=True)
    for name in sys.argv[4:]:
        F = [f for f in (f'{name}.json', f'{name}_x.json') if os.path.exists(f'{src}/{f}')]; D = [load(f'{src}/{f}') for f in F]; h, A = D[0]; q = h['quant']; P = {k[7:]: a * q for _, B in D for k, a in B.items() if k.startswith('near_p_')}
        uv = A['near_uv']; r = h['hand']; u = uv / 65535.; lock = (u[:, 0] > r[0] - .004) & (u[:, 1] > r[1] - .004) & (u[:, 0] < r[2] + .004); t = h['rects']['throat']; lock |= (u[:, 0] * 1024 > t[0] - 1) & (u[:, 1] * 1024 > t[1] - 1) & (u[:, 1] * 1024 < t[1] + t[3] + 1)
        T0 = A['near_i'].reshape(-1, 3); keep, T, worst, k = trim(P, uv, A['near_j'].astype(int), A['near_w'], T0, goal, lock)
        for f, (h, A) in zip(F, D):
            K = Pack({k_: v for k_, v in h.items() if k_ != 'arrays'})
            for n_, a in A.items(): K.add(n_, (T.astype(np.uint16).ravel() if n_ == 'near_i' else a[keep]) if n_.startswith('near_') else a)
            if 'lod' in K.m and 'near' in K.m['lod']: K.m['lod']['near'] = [len(keep), len(T)]
            K.save(f'{out}/{f}')
        print(name, len(T0), '->', len(T), 'triangles, vertices', len(uv), '->', len(keep), 'worst %.1f mm' % (worst * 1000), 'who', ','.join(P))
