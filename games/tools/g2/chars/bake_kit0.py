"""임시 부품(머리·철모·모자·요대·총, 꼭짓점 색): g2kit 의 진짜 부품이 없거나 불러오지 못했을 때만 쓴다 -> g2/assets/chars/body/kit0.json"""
import sys
GAMES = '/work/games'; sys.path[:0] = [GAMES + '/tools/human', GAMES + '/tools/g2/chars']
import numpy as np
import people, dress, props
from raster import normals
from rig import *
from pack import Pack
p = people.get('man_kr'); R = p.rig; o = dress.load('field', 'man_kr'); LV = ('near', 'mid', 'far'); H0 = R.P[IDX['head']]; jk = o.mesh('near', 'jacket')
def one(b, n): w = np.zeros((n, NB)); w[:, IDX[b]] = 1; return w
def head(l):
    m = o.skin(l, ('head',)); h = m['v'] - H0; y, z, x = h[:, 1] - R.eye[1], h[:, 2] - R.eye[2], np.abs(h[:, 0]); c = np.tile([.50, .33, .235], (len(h), 1)); line = np.where(z > -.035, .058 - .35 * np.maximum(x - .035, 0), np.where(z > -.085, .030, -.045)); hair = (m['W'][:, IDX['head']] > .5) & (y > line); c[hair] = (.022, .018, .016)
    f = z > -.03; brow = f & (np.abs(y - .022) < .007) & (x > .012) & (x < .052); c[brow] = (.09, .055, .04); eye = f & (np.abs(y) < .008) & (np.abs(x - .031) < .013); c[eye] = (.06, .04, .035); sock = f & (np.abs(y - .003) < .016) & (np.abs(x - .031) < .022) & ~eye & ~brow; c[sock] *= .72; lip = f & (np.abs(y + .066) < .006) & (x < .024); c[lip] = (.33, .15, .115); c[f & (y < -.078)] *= .86; c[(m['v'][:, 1] < H0[1] - .035) & ~hair] *= .72
    return m['v'], m['tri'], c, m['W'], m['n']
def dome(prof, n=20, sx=1., sz=1., c0=(0, 0, 0), front=None):
    """옆모습 prof [(반지름, 높이)] 를 돌려 만든 껍데기. front(각도, k) -> 높이를 더함"""
    a = np.arange(n) / n * 2 * np.pi; V, F = [], []
    for k, (r, y) in enumerate(prof): V += [[np.sin(t) * r * sx, y + (front(t, k) if front else 0), np.cos(t) * r * sz] for t in a]
    for k in range(len(prof) - 1):
        for j in range(n): q = (j + 1) % n; F += [[k*n+j, k*n+q, (k+1)*n+q], [k*n+j, (k+1)*n+q, (k+1)*n+j]]
    return np.array(V) + c0, np.array(F)
def back(v, f, c, fi):
    """안쪽 면: 점을 따로 두어야 법선이 0 이 되지 않는다"""
    u, q = np.unique(fi, return_inverse=True); return np.r_[v, v[u]], np.r_[f, q.reshape(-1, 3)[:, ::-1] + len(v)], np.r_[c, np.asarray(c)[u] * .5]
def orient(v, f, c):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); bad = (n * (v[f].mean(1) - c)).sum(1) < 0; f = f.copy(); f[bad] = f[bad][:, ::-1]; return f
HC = H0 + np.array([0, R.eye[1] + .030, R.eye[2] - .083])      # 철모의 가운데(관자놀이 높이 조금 위)
def helmet(kind, l):
    n = {'near': 28, 'mid': 18, 'far': 12}[l]
    if kind == 'nk': prof = [(.012, .128), (.055, .119), (.092, .092), (.112, .050), (.119, .010), (.128, -.018), (.140, -.034), (.139, -.038), (.121, -.022), (.108, .010)]; fr = lambda t, k: -.010 * (1 - np.cos(t)) * .5 * (k > 4) + (.004 * np.cos(t) if k in (6, 7) else 0); col = (.105, .108, .062); sx, sz = 1.0, 1.13
    else: prof = [(.012, .132), (.058, .123), (.096, .096), (.117, .054), (.124, .012), (.127, -.016), (.135, -.030), (.134, -.034), (.124, -.020), (.110, .010)]; fr = lambda t, k: (.012 * max(np.cos(t), 0) - .006 * max(-np.cos(t), 0)) * (k > 4); col = (.095, .098, .062); sx, sz = 1.0, 1.16
    v, f = dome(prof, n, sx, sz, HC, fr); f = orient(v, f, HC + [0, -.02, 0]); fi = f[f.max(1) >= 7 * n]; c = np.tile(col, (len(v), 1)); c[7 * n:] *= .4; v, f, c = back(v, f, c, fi); return v, f, c, one('head', len(v)), None
def cap(l):
    n = {'near': 24, 'mid': 16, 'far': 10}[l]; prof = [(.012, .112), (.060, .108), (.096, .092), (.108, .060), (.108, .022), (.107, .000)]; v, f = dome(prof, n, .93, 1.05, HC + [0, -.004, 0]); f = orient(v, f, HC); c = np.tile([.30, .245, .150], (len(v), 1)); a = np.linspace(-1.0, 1.0, 9); vis = np.array([[np.sin(t) * .100 * .93, -.002, np.cos(t) * .108 * 1.05] for t in a] + [[np.sin(t) * .112, -.020 - .004 * abs(t), np.cos(t) * .108 * 1.05 + .040 * np.cos(t * 1.2)] for t in a]) + HC; vf = np.array([[i, i + 9, i + 10] for i in range(8)] + [[i, i + 10, i + 1] for i in range(8)]); v2, f2, c2 = np.r_[v, vis], np.r_[f, vf + len(v)], np.r_[c, np.tile([.21, .17, .105], (18, 1))]; v2, f2, c2 = back(v2, f2, c2, vf + len(v)); return v2, f2, c2, one('head', len(v2)), None
def waist(y, n, d):
    """재킷 겉면을 따라 허리를 두르는 고리"""
    c0 = np.array([0, y, -.005]); a = np.arange(n) / n * 2 * np.pi; q = jk['v']; k = np.abs(q[:, 1] - y) < .035; k &= np.abs(q[:, 0]) < .24; P = q[k] - c0; an = np.arctan2(P[:, 0], P[:, 2]); r = np.hypot(P[:, 0], P[:, 2]); out = []
    for t in a: w = np.abs(np.arctan2(np.sin(an - t), np.cos(an - t))) < .30; rr = np.percentile(r[w], 85) + d if w.any() else .15; out.append([np.sin(t) * rr, y, c0[2] + np.cos(t) * rr])
    return np.array(out)
def sidew(v):
    """허리에 두른 것의 뼈 무게: 가까운 재킷의 점을 따른다"""
    from scipy.spatial import cKDTree
    d, i = cKDTree(jk['v']).query(v, k=4); w = jk['W'][i].mean(1); return w / w.sum(1, keepdims=True)
def belt(l, col=(.17, .10, .055)):
    n = {'near': 26, 'mid': 16, 'far': 10}[l]; y = 1.005; a, b = waist(y + .022, n, .006), waist(y - .022, n, .006); r = (a + b) / 2; a[:, [0, 2]] = b[:, [0, 2]] = r[:, [0, 2]]; v = np.r_[a, b]; f = np.array([[j, j + n, (j + 1) % n + n] for j in range(n)] + [[j, (j + 1) % n + n, (j + 1) % n] for j in range(n)]); f = orient(v, f, np.array([0, y, 0])); return v, f, np.tile(col, (len(v), 1)), sidew(v), None
def pouches(l, xs, size, col):
    w = waist(1.0, 60, .004); V, F, C, k = [], [], [], 0; an = np.arctan2(w[:, 0], w[:, 2] + .005)
    for x in xs:
        i = np.abs(np.arctan2(np.sin(an - x), np.cos(an - x))).argmin(); c = w[i]; v, f, cc = props.box((-size[0] / 2, -size[1] * .62, -.004), (size[0] / 2, size[1] * .38, size[2]), col); s, co = np.sin(x), np.cos(x); v = np.stack([v[:, 0] * co + v[:, 2] * s, v[:, 1], -v[:, 0] * s + v[:, 2] * co], 1) + c; V.append(v); F.append(f + k); C.append(cc); k += len(v)
    v = np.concatenate(V); return v, np.concatenate(F), np.concatenate(C), sidew(v), None
K = Pack(dict(kind='kit0', parts={}, weapons={}))
def put(name, l, m):
    v, f, c, W, n = m; f = np.asarray(f); n = normals(v, f) if n is None else n; assert (np.linalg.norm(n, axis=1) > .5).all(), name; j = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, j, 1); w = np.round(w / w.sum(1, keepdims=True) * 255); w[:, 0] += 255 - w.sum(1); s = np.clip(np.asarray(c, float), 0, 1) ** (1 / 2.2)
    k = f'{name}_{l}'; K.add(k + '_p', np.round(v / 2.0 * 32767).astype(np.int16)); K.add(k + '_n', np.round(n * 127).astype(np.int8)); K.add(k + '_c', np.round(s * 255).astype(np.uint8)); K.add(k + '_j', np.where(w > 0, j, 0).astype(np.uint8)); K.add(k + '_w', w.astype(np.uint8)); K.add(k + '_i', f.astype(np.uint16).ravel()); K.m['parts'].setdefault(name, {})[l] = [len(v), len(f)]
for l in LV:
    put('head', l, head(l)); put('helmet_nk', l, helmet('nk', l)); put('helmet_m1', l, helmet('m1', l)); put('cap_nk', l, cap(l)); put('belt', l, belt(l)); put('belt_us', l, belt(l, (.20, .185, .115)))
    put('pouch_nk', l, pouches(l, (.42, .72, -.42, -.72), (.062, .075, .036), (.15, .085, .045))); put('pouch_smg', l, pouches(l, (.55, -1.1), (.150, .170, .055), (.26, .22, .14))); put('pouch_us', l, pouches(l, (.36, .66, .96, -.36, -.66, -.96), (.066, .092, .034), (.22, .205, .13)))
W = {'mosin': ('bolt_rifle', 'rifle', 1.0), 'm1': ('rifle', 'rifle', .985), 'carbine': ('rifle', 'rifle', .86), 'ppsh': ('smg', 'smg', 1.), 'dp27': ('lmg', 'lmg', 1.0), 'bar': ('lmg', 'lmg', .98)}
for n, (src, typ, k) in W.items():
    v, f, c = props.get(src); v = v * [1, 1, k]; c = np.asarray(c, float) * .85
    if n == 'bar': u = v.copy(); v = v[:]; keep = ~((v[f].mean(1)[:, 1] > .078) & (np.abs(v[f].mean(1)[:, 2] - .16) < .15)); f = f[keep]
    f = np.asarray(f); nn = normals(v, f); K.add(f'w_{n}_p', np.round(v / 2.0 * 32767).astype(np.int16)); K.add(f'w_{n}_n', np.round(nn * 127).astype(np.int8)); K.add(f'w_{n}_c', np.round(np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)); K.add(f'w_{n}_i', f.astype(np.uint16).ravel()); K.m['weapons'][n] = dict(type=typ, muzzle=[0, .055, round(float(v[:, 2].max()), 3)], grip2=[0, .01, .225 if typ == 'smg' else .32])
print({k: v['near'] for k, v in K.m['parts'].items()}, K.save(GAMES + '/g2/assets/chars/body/kit0.json') // 1024, 'KB')
