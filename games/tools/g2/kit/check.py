"""묶음 검사:  python -I check.py [폴더]   (겉에서 본 첫 면이 뒤집혔나, 넓이 0 세모, 법선 길이, 무게 합, NaN)"""
import sys, os, json, base64, struct, numpy as np
d = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)) + '/../../../g2/assets/chars/kit'; ix = json.load(open(d + '/index.json')); P = {}
for p, f in ix['packs'].items(): b = base64.b64decode(json.load(open(f'{d}/{f}'))['b64']); n = struct.unpack('<I', b[:4])[0]; P[p] = (b, 4 + n, json.loads(b[4:4 + n])['m'])
def read(p, e):
    b, base, _ = P[p]; off, nv, ni, ox, oy, oz, s, sk = e; a4 = lambda x: x + (-x) % 4; o = off; g = lambda t, n: np.frombuffer(b, t, n, base + o); v = g('<i2', nv * 3).reshape(-1, 3) * (s / 32767) + [ox, oy, oz]; o = a4(o + nv * 6); nn = g('i1', nv * 3).reshape(-1, 3) / 127.; o = a4(o + nv * 3); uv = g('<u2', nv * 2); o = a4(o + nv * 4); c = g('u1', nv * 3); o = a4(o + nv * 3); w = None
    if sk: j = g('u1', nv * 4); o = a4(o + nv * 4); w = g('u1', nv * 4).reshape(-1, 4).astype(int); o = a4(o + nv * 4)
    return v, nn, w, g('<u2', ni).reshape(-1, 3)
DIR = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)], float); DIR /= np.linalg.norm(DIR, axis=1)[:, None]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def body():
    """가리는 몸: 저고리·바지·머리 (멀리 단계)"""
    import core, dress; o = dress.load('field', 'man_kr'); L = [(o.mesh('far', p)['v'], o.mesh('far', p)['tri']) for p in o.parts]; e = ix['parts']['head_kr1']; v, _, _, t = read(e['pack'], P[e['pack']][2]['head_kr1'][2]); L.append((v, t)); k = 0; V, T = [], []
    for v, t in L: V.append(v); T.append(np.asarray(t) + k); k += len(v)
    return np.concatenate(V), np.concatenate(T)
def back(v, t, k=15, wear=None):
    """겉에서 쏜 줄이 처음 만나는 면이 등을 보이는 비율 (방향마다)"""
    lo, hi = v.min(0), v.max(0); ctr, r = (lo + hi) / 2, np.linalg.norm(hi - lo) / 2; out = {}; own = len(t); pts = v
    if wear is not None: bv, bt = wear; near = (np.linalg.norm(bv[bt].mean(1) - ctr, axis=1) < r + .15); t = np.r_[t, bt[near] + len(v)]; v = np.r_[v, bv]
    a, b, c = (v[t[:, i]] for i in range(3)); e1, e2 = b - a, c - a; n = np.cross(e1, e2)
    for d_ in DIR:
        u = np.cross(d_, [0, 1, 0] if abs(d_[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d_, u); g = (np.arange(k) + .5) / k * 2 - 1; pu, pw = pts @ u - ctr @ u, pts @ w - ctr @ w; G = np.stack(np.meshgrid(g * np.abs(pu).max(), g * np.abs(pw).max()), -1).reshape(-1, 2) + 1e-4; o = ctr + G[:, :1] * u + G[:, 1:] * w - d_ * (r + .6); h = np.cross(d_, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-14; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o[:, None] - a[None]; uu = (s * h[None]).sum(2) * f; q = np.cross(s, e1[None]); vv = (q @ d_) * f; tt = (q * e2[None]).sum(2) * f; m = ok[None] & (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (tt > 0); T = np.where(m, tt, 9e9); i = T.argmin(1); hit = (T[np.arange(len(o)), i] < 9e8) & (i < own)
        if hit.sum(): out[tuple(int(np.sign(round(x, 3))) for x in d_)] = ((n[i[hit]] @ d_ > 0).mean(), int(hit.sum()))
    return out
BODY = body(); bad = 0; res = []; lv = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '0').split(',')]; only_ = sys.argv[3].split(',') if len(sys.argv) > 3 else None
for kind in ('parts', 'weapons'):
    for n, e in ix[kind].items():
        if only_ and n not in only_: continue
        for l, x in enumerate(P[e['pack']][2][n if kind == 'parts' else 'w_' + n]):
            v, nn, w, t = read(e['pack'], x); a = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1) / 2; ln = np.linalg.norm(nn, axis=1); z = int((a < 1e-9).sum()); q = int((ln < .9).sum()); s = 0 if w is None else int((w.sum(1) != 255).sum()); fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); opp = float(((fn[:, None] * nn[t]).sum(2) < 0).all(1).mean())
            if z or q or s or not np.isfinite(v).all() or opp > .01: print(f'!! {n}.{l}: 넓이0 {z} 법선짧음 {q} 무게합틀림 {s} 법선과 면이 반대 {opp:.3f}'); bad += 1
            if l in lv:
                b = back(v, t, wear=BODY if kind == 'parts' and e.get('kind') != 'head' else None); tot = sum(f * c for f, c in b.values()) / max(1, sum(c for _, c in b.values())); top = {"".join("-0+"[q + 1] for q in k_): round(float(f), 2) for k_, (f, c) in b.items() if k_[1] <= 0 and f > .03 and c > 8}; top and e.get('kind') == 'hat' and print(f'위·옆에서 뚫림 {n}.{l}', top)
                res.append((tot, n, l, len(t), {"".join("-0+"[q + 1] for q in k): round(float(f), 1) for k, (f, c) in b.items() if f > .3}))
res.sort(reverse=True, key=lambda r: r[0]); [print(f'{r[0]:.3f} {r[1]}.{r[2]} tris {r[3]} {r[4]}') for r in res if r[0] > .03 and not any(x in r[1] for x in ('leaf', 'grass'))]; print('나쁨', bad, '본 것', len(res))
