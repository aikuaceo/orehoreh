# check.py — 뒤집힌 면(안쪽을 보는 부품)을 찾는다.  python -I check.py id…   음수 부피인 부품을 적는다
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, build as B
for id in sys.argv[1:]:
    v = B.model(id); bad = []
    for i, p in enumerate(v.pieces):
        m = p.m; c = m.v.mean(0); vol = ar = 0
        for q in m.f:
            P = m.v[list(q)]; n = np.zeros(3)
            for a in range(1, len(q) - 1): n += np.cross(P[a] - P[0], P[a + 1] - P[0]) / 2
            vol += np.dot(P.mean(0) - c, n) / 3; ar += np.linalg.norm(n)
        r = vol / (ar ** 1.5 + 1e-12)
        if r < -.004 and p.owner is None: bad.append((round(ar, 2), i, p.node, p.mat, [round(float(x), 2) for x in c], round(r, 3), p.opt.get('share') or getattr(p, 'share', '')))
    print(id, len(v.pieces), '뒤집힘?', len(bad)); [print('   ', b) for b in sorted(bad, key=lambda t: -t[0])[:14]]
