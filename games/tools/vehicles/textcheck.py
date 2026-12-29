# textcheck.py — 거울처럼 뒤집혀 보이는 글자를 찾는다: python -I textcheck.py [id…]  (cache/<id>.pkl 을 읽는다)
# 글자가 칠해지는 판(텍스처를 가진 원본)을 반대쪽 판이 거울 모양으로 나눠 쓰면 그쪽 글자가 뒤집힌다.
import os, sys, glob, pickle; os.environ['DRY'] = '1'; os.environ['LITE'] = '1'; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, build as B; id_ = id
def tris(p):
    m = p.m; P = []; U = []
    for i, f in enumerate(m.f):
        for k in range(1, len(f) - 1): P.append([m.v[f[0]], m.v[f[k]], m.v[f[k + 1]]]); U.append([m.uv[i][0], m.uv[i][k], m.uv[i][k + 1]] if m.uv is not None else [[0, 0]] * 3)
    return np.array(P, float).reshape(-1, 3, 3), np.array(U, float).reshape(-1, 3, 2)
def hand(p):
    P, U = tris(p); a = U[:, 1] - U[:, 0]; b = U[:, 2] - U[:, 0]; s = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; return np.sign(s[np.argmax(np.abs(s))])
gx, gy = np.meshgrid(np.linspace(.06, .94, 12), np.linspace(.12, .88, 6)); G = np.stack([gx.ravel(), gy.ravel()], 1); bad = 0
for id in sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(B.CA + '/*.pkl')):
    if not os.path.exists(f'{B.CA}/{id}_rt.json'): continue
    v = pickle.load(open(f'{B.CA}/{id}.pkl', 'rb')); dep = {}; ix = {id_(q): k for k, q in enumerate(v.pieces)}
    for p in v.pieces:
        if p.owner is not None: dep.setdefault(ix[id_(p.owner)], []).append(p)
    out = []; n = 0
    for d in list(v.decals):
        if 'text' not in d and 'rgba' not in d: continue
        t = d.get('text', '그림'); n += 1; nn = np.array(d['n'], float); nn /= np.linalg.norm(nn); u = np.array(d.get('up', (0, 1, 0)), float); u -= nn * np.dot(u, nn)
        if np.linalg.norm(u) < 1e-3: u = np.array((0, 0, 1.)); u -= nn * np.dot(u, nn)
        u /= np.linalg.norm(u); rr = np.cross(u, nn); hh = d['h']; ww = d.get('w', hh * .62 * max(1, len(str(t)))); at = np.array(d['at'], float); hit = {}; miss = {}
        for i, p in enumerate(v.pieces):
            if p.opt.get('nouv') or p.variant or (d.get('node') and p.node != d['node']) or (d.get('mats') and p.mat not in d['mats']): continue
            q = np.asarray(p.m.v) - at; z = q @ nn
            if z.min() > d.get('depth', .25) or z.max() < -d.get('depth', .25) or np.abs(q @ rr).min() > ww and np.sign((q @ rr).min()) == np.sign((q @ rr).max()): continue
            P, _ = tris(p); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); L = np.linalg.norm(N, axis=1) + 1e-12; k = (N @ nn) / L > d.get('nmin', .35); P = P[k]
            if not len(P): continue
            Q = P - at; X = np.stack([Q @ rr / ww + .5, .5 - Q @ u / hh], 2); Z = Q @ nn; a, b, c = X[:, 0], X[:, 1], X[:, 2]; D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); D = np.where(np.abs(D) < 1e-12, 1e-12, D); cnt = 0
            for g in G:
                w1 = ((g[0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (g[1] - a[:, 1])) / D; w2 = ((b[:, 0] - a[:, 0]) * (g[1] - a[:, 1]) - (g[0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / D; s = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1)
                if s.any() and (np.abs((Z[:, 0] * (1 - w1 - w2) + Z[:, 1] * w1 + Z[:, 2] * w2)[s]) < d.get('depth', .25)).any(): cnt += 1
            if cnt >= 3: (hit if p.owner is None else miss)[i] = cnt
        for i, c in hit.items():
            m = [q for q in dep.get(i, []) if hand(q) != hand(v.pieces[i])]
            if m: out.append(f"  뒤집힘 '{t}' 판 {i}({v.pieces[i].mat}/{v.pieces[i].node}, 점 {c}) → 반대쪽 {len(m)}판 " + ', '.join(f"{q.node}@{np.round(np.asarray(q.m.v).mean(0), 1).tolist()}" for q in m[:3]))
        if not hit and miss: out.append(f"  안 칠해짐 '{t}' (나눠 쓰는 판 {list(miss)[:3]})")
    print(id, '글자', n, '문제', len(out)); [print(x) for x in out]; bad += len(out) > 0
print('문제 있는 탈것', bad)
