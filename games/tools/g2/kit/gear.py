"""모자·머리카락·장구. 부품 함수는 M 을 돌려준다: 머리 것은 뼈 하나(bone), 몸에 두르는 것은 58뼈 무게(W).
PART[이름] = dict(fn, bone | skin, kind, pack, tris=(가까이, 중간, 멀리), skel)"""
from core import *
from core import _out
import heads, dress
from atlas import noise as _n
PART = {}
def part(name, pack, tris, bone=None, kind='gear', **k):
    def f(fn): PART[name] = dict(fn=fn, pack=pack, tris=tris, bone=bone, kind=kind, **k); return fn
    return f
# ------------------------------------------------------------------ 입은 몸
_fit = {}
def fit(outfit='field'):
    if outfit not in _fit:
        o = dress.load(outfit, 'man_kr'); J, T = o.mesh('near', 'jacket'), o.mesh('near', 'trousers'); f = Fit([J, T]); arm = [i for i, n in enumerate(NAMES) if n.startswith(('upperarm', 'lowerarm', 'hand', *FING))]; w = f.W[:, arm].sum(1); f.torso = (w[f.t].max(1) < .55); f.occ = [(J['v'], J['tri']), (T['v'], T['tri'])]; _fit[outfit] = f
    return _fit[outfit]
def waist(y, n=48, out=.002, cz=.030, smooth=2):
    """허리를 도는 고리: (자리 n,3), 바깥 방향, 무게. 각 0 = 앞, + = 사람의 왼쪽"""
    f = fit(); a = np.arange(n) / n * 2 * PI; d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); o = np.tile((0, y, cz), (n, 1)); T, I, B = f.hit(o, d, mask=f.torso); T = np.where(np.isfinite(T), T, np.nanmean(T)); m = np.maximum(T, np.maximum(np.roll(T, 1), np.roll(T, -1)) - .006); T = np.maximum(smooth1(m, smooth, True), T - .001) + out; P = o + d * T[:, None]; t = np.roll(P, -1, 0) - np.roll(P, 1, 0); N = unit(np.cross(A(0, 1, 0), t)); N = np.where((N * d).sum(1, keepdims=True) < 0, -N, N); W = f.weights(np.maximum(I, 0), B); W[I < 0] = 0; W = W.mean(0) * .35 + W * .65; W /= W.sum(1, keepdims=True); return P, N, W, a
def loopz(X): return np.concatenate([X, X[:1]])
def turn(X):
    """고리를 반 바퀴 돌려 그림의 이음매가 뒤통수로 가게 한다"""
    X = np.asarray(X, float); return np.roll(X, X.shape[-2] // 2, axis=-2)
def whole(X, ulen):
    """둘레를 그림의 정수 바퀴로 나누는 길이: 고리가 처음과 만나는 자리에서 무늬와 색이 이어진다"""
    L = np.linalg.norm(np.diff(loopz(np.asarray(X, float)), axis=0), axis=1).sum(); return L / max(1, round(L / ulen))
def belt(y, w, reg, th=.003, n=None, out=.0025, ulen=.35):
    """허리띠: 닫힌 끈"""
    n = n or lv(32, 20, 12); P, N, W, a = waist(y, n, out + lv(.0015, .003, .005)); m = ribbon(loopz(P), loopz(N), w, th, reg, ulen); return near_w(m, P, W)
def near_w(m, P, W, k=1):
    """길의 가장 가까운 점의 무게를 준다"""
    from scipy.spatial import cKDTree
    d, i = cKDTree(P).query(m.v, k=2); w = 1 / (d + 1e-3) ** 2; w /= w.sum(1, keepdims=True); return m.weight((W[i] * w[..., None]).sum(1))
def on_belt(m, ang, y, out=.004, tilt=0., cz=.030):
    """Z 앞을 보는 물건을 허리의 각도 ang(도, + = 사람의 왼쪽) 자리에 붙인다. 무게는 한 덩어리"""
    P, N, W, a = waist(y, 72, 0.); i = int(round(ang / 360 * 72)) % 72; w = np.arange(-2, 3); p = P[(i + w) % 72].mean(0) * .4 + P[i] * .6; n = unit(N[(i + w) % 72].mean(0)); R = np.stack([np.cross((0, 1, 0), n), A(0, 1, 0), n], 1); W0 = W[(i + w) % 72].mean(0); m = m.copy().rot(rx(tilt)); return m.rot(R).move(p + n * out).weight(limit1(W0))
def limit1(w): w = np.asarray(w, float).copy(); o = np.argsort(-w)[4:]; w[o] = 0; return w / w.sum()
def cross(shoulder=(.085, 1.46, .0), hip=(-.165, 1.02, .03), n=36, out=0., smooth=2, start=0.):
    """어깨에서 반대쪽 허리로 비스듬히 도는 고리 (탄띠, 모포 말이)"""
    f = fit(); s, h = A(shoulder), A(hip); c = (s + h) / 2; e1 = unit(s - h); e2 = A(0, 0, 1.); a = np.arange(n) / n * 2 * PI + start; d = np.outer(np.cos(a), e1) + np.outer(np.sin(a), e2); T, I, B = f.hit(np.tile(c, (n, 1)), d, mask=f.torso); bad = ~np.isfinite(T); T[bad] = np.interp(np.where(bad)[0], np.where(~bad)[0], T[~bad]); m = np.maximum(T, np.maximum(np.roll(T, 1), np.roll(T, -1)) - .008); T = np.maximum(smooth1(m, smooth, True), T - .001) + out; P = c + d * T[:, None]; W = f.weights(np.maximum(I, 0), B); W[I < 0] = _w(spine_03=.6, clavicle_l=.4) if s[0] > 0 else _w(spine_03=.6, clavicle_r=.4); W = smooth1(W, 3, True); W /= W.sum(1, keepdims=True); t = np.roll(P, -1, 0) - np.roll(P, 1, 0); N = unit(d - unit(t) * (d * unit(t)).sum(1, keepdims=True)); return P, N, W, a
def _w(**k): w = np.zeros(NB); [w.__setitem__(IDX[b], x) for b, x in k.items()]; return w / w.sum()
# ------------------------------------------------------------------ 머리 둘레
_sk = None
def skull(phi, y, extra=.006, cz=.034, who=('kr1', 'kr2', 'kr3')):
    """모자 안쪽 크기: 각 phi(0 앞, + 왼쪽), 높이 y 에서 머리의 가장 먼 거리(귀 빼고)"""
    global _sk
    if _sk is None:
        V = []
        for n in who: P = heads.get(n); r = people.region(); v = P.v[:13380][r[:13380] == 1]; e = (np.abs(v[:, 0]) > .0745) & (v[:, 1] < 1.63) & (v[:, 2] < .05); V.append(v[~e & (v[:, 1] > 1.5)])
        _sk = np.concatenate(V)
    v = _sk; a = np.arctan2(v[:, 0], v[:, 2] - cz); q = np.hypot(v[:, 0], v[:, 2] - cz); phi, y = np.broadcast_arrays(np.asarray(phi, float), np.asarray(y, float)); o = np.zeros(phi.shape)
    for i in np.ndindex(phi.shape): da = np.abs((a - phi[i] + PI) % (2 * PI) - PI); m = (da < .22) & (np.abs(v[:, 1] - y[i]) < .010); o[i] = q[m].max() if m.any() else np.nan
    return o + extra
def dome(rimf, top, prof, n=24, reg='h_m1', cz=.034, inner=.93, lip=.012, cr=60., inreg='liner', thick=True):
    """철모: rimf(각) -> (반지름, 높이). prof = [(높이 비 h, 반지름 비 q[, 앞에서 더할 값])] 테(h=0)에서 꼭대기로"""
    n = lv(n, 16, 10); prof = [prof[i] for i in lv(range(len(prof)), sorted({0, 2, 4, 6, 8, len(prof) - 1} & set(range(len(prof)))), sorted({0, 3, 6, len(prof) - 1}))]; thick = thick and D[0] < 2; a = np.arange(n) / n * 2 * PI; r, y = rimf(a); f = np.clip(np.cos(a), 0, 1) ** 2; Q, S = [], []
    for p in prof: h, q = p[:2]; g = p[2] if len(p) > 2 else 0; k = q + g * f; Q.append(np.stack([np.sin(a) * r * k, y + (top - y) * h, cz + np.cos(a) * r * k], 1))
    Q = np.array(Q); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=-1).mean(1))]; tp = A(0, top, cz); L = l[-1] + np.linalg.norm(Q[-1] - tp, axis=1).mean(); s = 1 - l / L; b = np.r_[a, 2 * PI]; UV = np.stack([.5 + .485 * s[:, None] * np.sin(b)[None], .5 + .485 * s[:, None] * np.cos(b)[None]], -1); m = [grid(Q, UV, reg, True, cr=cr), fan(Q[-1], tp, reg, UV[-1, :-1], (.5, .5), cr=cr)]; c = A(0, 1.58, cz); m = join(*[q if (q.fn() * (q.v[q.t].mean(1) - c)).sum() > 0 else q.flip() for q in m])
    if thick:
        R0 = Q[0]; R1 = R0 - unit((R0 - [0, 0, cz]) * [1, 0, 1]) * .0035 + [0, .0005, 0]; rr = np.hypot(R0[:, 0], R0[:, 2] - cz); ks = [int(np.argmin([abs(p[0] - x) for p in prof])) for x in (.08, .34)]; inn = lambda q, k: np.stack([q[:, 0] * k, q[:, 1], cz + (q[:, 2] - cz) * k], 1); R2, R3 = inn(Q[ks[0]], .965), inn(Q[ks[1]], .945); u = np.stack(np.broadcast_arrays((np.arange(n + 1) / n)[None] * .9 + .05, np.array([.05, .15, .35, .95])[:, None]), -1); i = join(grid(np.array([R0, R1, R2]), u[:3], inreg, True, cr=20.), grid(np.array([R2, R3]), u[2:], inreg, True, cr=20.)); w = i.v[i.t].mean(1); d = A(0, 1.52, cz) - w; bad = (i.fn() * d).sum(1) < 0; i.t[bad] = i.t[bad][:, ::-1]; i.uv[bad] = i.uv[bad][:, ::-1]; m = join(m, i)
    return m
def curve(a, *kv):
    """각(도, 0..180, 좌우 같음) -> 값, 부드럽게"""
    from scipy.interpolate import PchipInterpolator
    k = np.array(kv, float); d = np.degrees(np.abs((a + PI) % (2 * PI) - PI)); return PchipInterpolator(k[:, 0], k[:, 1])(d)
def rim_m1(a): return curve(a, (0, .1500), (25, .1455), (50, .1290), (75, .1165), (90, .1145), (110, .1175), (140, .1290), (180, .1365)), curve(a, (0, 1.6330), (20, 1.6280), (45, 1.6060), (70, 1.5860), (90, 1.5800), (120, 1.5760), (150, 1.5740), (180, 1.5750))
M1P = [(0, 1.0, .0), (.035, .985, -.012), (.085, .957, -.022), (.17, .938, -.020), (.33, .905, -.008), (.52, .822), (.69, .690), (.83, .515), (.93, .320), (.985, .145)]
@part('helmet_m1', 'us', (760, 300, 90), 'head', 'hat')
def helmet_m1(reg='h_m1', strap=True):
    """M1 철모: 앞 챙이 살짝 들리고 옆이 귀 위까지 내려온다"""
    m = dome(rim_m1, 1.738, M1P, 24, reg)
    if strap and D[0] < 2: m = join(m, chin_over(), chin_web())
    return m
def chin_over():
    """속철모의 가죽 끈을 챙 위로 넘긴 모양"""
    a = np.radians(np.linspace(-78, 78, lv(15, 9))); r, y = rim_m1(a); h = .13 + .02 * np.cos(a * 1.1); f = np.clip(np.cos(a), 0, 1) ** 2; q = np.interp(h, [p[0] for p in M1P], [p[1] for p in M1P]) - .021 * f; P = np.stack([np.sin(a) * r * q, y + (1.738 - y) * h, .034 + np.cos(a) * r * q], 1); N = unit(np.stack([np.sin(a), 0 * a + .25, np.cos(a)], 1)); return ribbon(P + N * .0006, N, .012, .0014, 'leather', .3).tint(.60, .58, .58)
def chin_web():
    """턱끈을 뒤로 넘겨 채운 모양: 철모에 붙은 얇은 띠"""
    a = np.radians(np.linspace(100, 260, lv(17, 9))); r, y = rim_m1(a); h = .10; q = np.interp(h, [p[0] for p in M1P], [p[1] for p in M1P]); P = np.stack([np.sin(a) * r * q, y + (1.738 - y) * h, .034 + np.cos(a) * r * q], 1); N = unit(np.stack([np.sin(a), 0 * a + .2, np.cos(a)], 1)); return ribbon(P + N * .0004, N, .012, .0010, 'web_g', .3).tint(.62, .64, .58)
part('helmet_m1_net', 'us', (620, 240, 80), 'head', 'hat')(lambda: helmet_m1('h_m1_net', False))
def rim_ssh(a): return curve(a, (0, .1470), (30, .1410), (60, .1265), (90, .1200), (120, .1255), (150, .1370), (180, .1430)), curve(a, (0, 1.6200), (35, 1.6120), (65, 1.5960), (90, 1.5880), (130, 1.5820), (180, 1.5790))
SSP = [(0, 1.0), (.05, .972), (.13, .925), (.21, .905), (.36, .880), (.54, .800), (.70, .672), (.84, .495), (.94, .295), (.988, .13)]
@part('helmet_nk', 'nk', (740, 300, 90), 'head', 'hat')
def helmet_nk(reg='h_nk', strap=True):
    """북한군 철모(SSh-40 꼴): 둥글고, 테가 치마처럼 벌어진다. 아래쪽에 못 여섯"""
    m = dome(rim_ssh, 1.737, SSP, 24, reg)
    if D[0] == 2: return m
    a = np.radians((28, 90, 152, 208, 270, 332)); r, y = rim_ssh(a); h = .25; q = np.interp(h, [p[0] for p in SSP], [p[1] for p in SSP]); riv = []
    for i in range(6): p = A(np.sin(a[i]) * r[i] * q, y[i] + (1.737 - y[i]) * h, .034 + np.cos(a[i]) * r[i] * q); n = unit(A(np.sin(a[i]), .15, np.cos(a[i]))); X = unit(np.cross((0, 1, 0), n)); Y = np.cross(n, X); t = np.arange(5) / 5 * 2 * PI; riv.append(fan(p + .0052 * (np.outer(np.cos(t), X) + np.outer(np.sin(t), Y)), p + n * .0024, 'paint_p', cr=80.))
    m = join(m, only(0, *riv))
    return join(m, chin_strap('leather', rim_ssh, .016)) if strap else m
part('helmet_nk_net', 'nk', (620, 240, 80), 'head', 'hat')(lambda: helmet_nk('h_nk_net', False))
def chin_strap(reg, rim, w=.016, n=None, drop=.0):
    """턱에 건 끈: 테의 옆(귀 앞)에서 턱 밑으로, 뺨에 붙는다"""
    n = n or lv(17, 11, 7); f = Fit([dict(v=heads.get('kr1').v, tri=heads.tri_of((lambda q: q[(people.region()[q] == 1).all(1)])(people.outer_body()[0])), W=heads.get('kr1').W)]); t = np.linspace(-1, 1, n); s = np.abs(t); an = np.radians(np.interp(s, [0, 1], [0, 112])) * np.sign(t); z = np.interp(s, [0, .35, 1], [.103, .088, .052]); o = np.stack([0 * t, np.full(n, 1.548), z], 1); d = np.stack([np.sin(an), -np.cos(an), 0 * t], 1); T, I, B = f.hit(o, d); T = np.where(np.isfinite(T), T, .08); T = np.maximum(smooth1(T, 3), T - .001) + .0025; P = o + d * T[:, None]; k = s > .80; r, y = rim(np.array([np.radians(78)])); x1 = float(r[0]) * .86; P[k, 0] = np.sign(t[k]) * np.maximum(np.abs(P[k, 0]), np.interp(s[k], [.80, 1], [.080, x1])); P[:, 1] = np.where(k, np.maximum(P[:, 1], np.interp(s, [.8, 1], [1.565, float(y[0]) + .012])), P[:, 1]); o = both(ribbon(P, d, w, .002, reg, .3)); return o.tint(.60, .58, .58) if reg.startswith('leather') else o
# ------------------------------------------------------------------ 천 모자
def capring(y, bulge, n=24, extra=.006, fr=0.):
    a = np.arange(n) / n * 2 * PI; R = skull(a, np.full(n, y), extra); R = np.where(np.isfinite(R), R, np.nanmean(R)); R = smooth1(R, 2, True) * bulge; return np.stack([np.sin(a) * R, np.full(n, y) + fr * np.cos(a), .034 + np.cos(a) * R], 1)
def polarcap(rings, top, reg, n, cr=50., strip=False, ulen=.5):
    """고리들을 아래에서 위로 잇고 꼭대기를 막는다. 자리: 띠(둘레 u, 높이 v)"""
    Q = turn(rings); ulen = whole(Q[0], ulen); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=-1).mean(1))]; L = l[-1] + np.linalg.norm(Q[-1] - top, axis=1).mean(); per = np.linalg.norm(np.diff(loopz(Q[0]), axis=0), axis=1); u = np.r_[0, np.cumsum(per)] / ulen; UV = np.stack(np.broadcast_arrays(u[None], (1 - l / L)[:, None]), -1); m = grid(Q, UV, reg, True, False, True, cr); a = (np.arange(n) - n // 2) / n * 2 * PI; rr = np.linalg.norm(Q[-1] - top, axis=1) / ulen; f = fan(Q[-1], top, reg, np.stack([.38 + rr * np.sin(a) * .75, .5 + rr * np.cos(a) * 1.6], 1), (.38, .5), cr=cr); c = Q.mean((0, 1)) - [0, .03, 0]; ok = lambda q: q if (q.fn() * (q.v[q.t].mean(1) - c)).sum() > 0 else q.flip(); return join(ok(m), ok(f))
def visor(y0, w=62., out=.050, drop=.016, reg='cloth_nk', n=9, back=.004, base=None, th=.004, up=0.):
    """모자챙: 앞쪽 각 ±w 도"""
    a = np.radians(np.linspace(-w, w, n)); R = skull(a, np.full(n, y0), .006 + back) if base is None else base(a); k = np.cos(a / np.radians(w) * PI / 2) ** .62; P0 = np.stack([np.sin(a) * R, np.full(n, y0), .034 + np.cos(a) * R], 1); Rs = R + out * k; P2 = np.stack([np.sin(a) * Rs, y0 - drop * k + up * k - .006 * (np.abs(a) / np.radians(w)) ** 2, .034 + np.cos(a) * Rs], 1); P1 = (P0 + P2) / 2 + [0, .0035, 0]; Q = np.array([P0, P1, P2, P2 - [0, th, 0], P0 - [0, th + .002, 0]]); l = np.cumsum(np.r_[0, np.linalg.norm(np.diff(P2, axis=0), axis=1)]) / .5; UV = np.stack(np.broadcast_arrays(l[None], np.array([.10, .25, .42, .46, .8])[:, None]), -1); m = grid(Q, UV, reg, False, False, True, 40.); m = join(m); mid = m.v[m.t].mean(1); 
    if m.fn()[:, 1][: len(m.t) // 4].sum() < 0: m.flip()
    return m
def star(p, n, r=.011, reg='red', th=.0015):
    """작은 다섯모 별"""
    n = unit(A(n)); X = unit(np.cross((0, 1, 0), n)); Y = np.cross(n, X); a = np.arange(10) / 10 * 2 * PI + PI / 2; q = np.where(np.arange(10) % 2 == 0, r, r * .42); P = A(p) + np.outer(np.cos(a) * q, X) + np.outer(np.sin(a) * q, Y); return fan(P, A(p) + n * th, reg, cr=20.)
def badge(m, y, r=.011, reg='red', a=0., lift=.0016):
    """모자 앞면 높이 y 에 별을 붙인다"""
    p, q, w = (m.v[m.t[:, i]] for i in range(3)); o, d = A(0, y, .034), A(np.sin(a), 0, np.cos(a)); f = Fit([dict(v=m.v, tri=m.t, W=np.zeros((len(m.v), NB)))]); T, I, B = f.hit([o], [d]); n = f.n[I[0]]; n = n if n @ d > 0 else -n; return star(o + d * T[0] + n * lift, n, r, reg)
@part('cap_nk', 'nk', (420, 190, 70), 'head', 'hat')
def cap_nk(reg='cloth_nk', star_=True):
    """천 군모: 낮은 테, 부드러운 윗부분, 짧은 챙, 작은 붉은 별"""
    n = lv(24, 16, 10); a = np.arange(n) / n * 2 * PI; f = .5 + .5 * np.cos(a); R = [capring(1.622, 1.0, n, .005, .010), capring(1.640, 1.0, n, .0075, .008), capring(1.664, 1.02, n, .008, .004)]; b = R[-1]; c = A(0, 0, .034)
    def up(y, k, s=0): q = (b - c) * [k, 1, k] + c; q[:, 1] = y + s * f; return q
    R += [up(1.686, 1.03, .004), up(1.700, .965, .008), up(1.710, .83, .009), up(1.716, .60, .007), up(1.718, .32, .004)]; r_ = atlas_rng('capnk'); R = [q + (r_.normal(0, .0012, q.shape) if i > 2 else 0) for i, q in enumerate(R)]; m = polarcap(R, A(0, 1.716, .036), reg, n); band = ribbon(loopz(turn(R[1])), loopz(turn(unit((R[1] - c) * [1, 0, 1]))), .026, .0016, reg, whole(R[1], .5)); v = visor(1.633, 60, .046, .015, reg); return join(m, band, v, badge(m, 1.676) if star_ and D[0] < 2 else None)
def atlas_rng(s): import atlas; return atlas.rng(s)
# ------------------------------------------------------------------ 머리카락
HL_A = [0, .35, .62, .80, .95, 1.10, 1.35, 1.6, 1.9, 2.3, 3.15]
def trim(v, n, d, t):
    """d = 0 인 선을 따라 면을 자른다(d > 0 쪽만 남긴다). -> 자리, 법선, d, 면"""
    s = d[t] > 0; k = s.sum(1); keep = [t[k == 3]]; V, N_, D_, new = [v], [n], [d], {}; m = len(v)
    def cut(a, b):
        nonlocal m; key = (min(a, b), max(a, b))
        if key not in new: u = d[a] / (d[a] - d[b]); V.append((v[a] + (v[b] - v[a]) * u)[None]); N_.append(unit(n[a] + (n[b] - n[a]) * u)[None]); D_.append([0.]); new[key] = m; m += 1
        return new[key]
    o = []
    for q, w in zip(t[(k == 1) | (k == 2)], s[(k == 1) | (k == 2)]):
        i = int(np.where(w)[0][0]) if w.sum() == 1 else int(np.where(~w)[0][0]); a, b, c = q[i], q[(i + 1) % 3], q[(i + 2) % 3]; x, y = cut(a, b), cut(a, c)
        o += [(a, x, y)] if w.sum() == 1 else [(x, b, c), (x, c, y)]
    return np.concatenate(V), np.concatenate(N_), np.concatenate(D_), np.concatenate(keep + ([np.array(o)] if o else []))
def haircap(head='kr1', reg='hair_blk', lift=.0065, hl=(1.666, 1.665, 1.659, 1.645, 1.628, 1.612, 1.612, 1.618, 1.606, 1.560, 1.545), parting=0., front=.5, ear=.080):
    """머리카락 모자: 그 사람 머리 겉면을 조금 띄운다. hl = 각(HL_A)마다 머리선 높이"""
    P = heads.get(head); q, t = people.outer_body(); r = people.region(); k = (r[q] == 1).all(1); q = q[k]; v, n = heads.to_man(head, P.v, people.smooth_normals(P.v, mh.faces('body')), P.W); ax = np.abs(v[:, 0]); ang = np.arctan2(ax, v[:, 2] - .035); d = np.minimum(v[:, 1] - np.interp(ang, HL_A, hl), np.maximum(ear - ax, v[:, 1] - 1.62)); t_ = heads.tri_of(q); v, n, d, t_ = trim(v, n, d, t_); ids, inv = np.unique(t_, return_inverse=True); d = np.maximum(d, 0); g = np.clip(d[ids] / .016, 0, 1); f = np.clip((v[ids, 2] - .09) / .03, 0, 1); lf = lift * (1 - parting * np.exp(-(v[ids, 0] / .005) ** 2) * (v[ids, 2] > -.01)); V = v[ids] + n[ids] * (.0008 + lf * g ** .8 * (1 + front * f))[:, None]; V[:, 1] += .0030 * g * f; t_ = inv.reshape(-1, 3); a = np.arctan2(V[:, 0], V[:, 2] - .035); s = np.clip((V[:, 1].max() + .002 - V[:, 1]) / .16, 0, 1) ** .62; UV = np.stack([.5 + .48 * s * np.sin(a), .5 + .48 * s * np.cos(a)], 1); return M(V, t_, UV[t_], reg, 80.)
def hair_short(reg='hair_blk', lift=.0065): return haircap('kr1', reg, lift)
part('hair_short', 'core', (300, 140, 60), 'head', 'hair')(hair_short)
part('hair_short_br', 'us', (300, 140, 60), 'head', 'hair')(lambda: haircap('eu1', 'hair_br', .0075))
part('hair_af', 'us', (300, 140, 60), 'head', 'hair')(lambda: haircap('af1', 'hair_blk', .0045, front=.2))
def hair_woman(head='woman_kr', reg='hair_blk'):
    """쪽머리: 가운데 가르마, 뒷목 위의 쪽과 비녀"""
    m = haircap(head, reg, .0125, (1.654, 1.652, 1.644, 1.634, 1.627, 1.624, 1.625, 1.622, 1.594, 1.548, 1.532), .62, -.42); b = m.v[(np.abs(m.v[:, 0]) < .02) & (m.v[:, 1] < 1.575) & (m.v[:, 1] > 1.545) & (m.v[:, 2] < 0)]; z = b[:, 2].min() if len(b) else -.075; k = lathe([(.0005, -.030), (.020, -.027), (.033, -.013), (.036, .002), (.031, .017), (.018, .028), (.0005, .031)], lv(12, 9, 6), reg, 'z', uvp=lambda p, n: np.stack([.5 + .45 * (p[:, 0] / .036)[:, None] * np.cos(np.arange(n + 1) / n * 2 * PI)[None], .5 + .45 * (p[:, 0] / .036)[:, None] * np.sin(np.arange(n + 1) / n * 2 * PI)[None]], -1)).scale(1.12, .92, .85).rot(rx(12)).move(0, 1.556, z - .012); return join(m, k, only(1, cyl_((-.062, 1.560, z - .014), (.066, 1.556, z - .014), .0032, 'wood_raw', 5)))
part('hair_woman', 'civ', (430, 190, 76), 'head', 'hair', keep=1)(hair_woman)
part('hair_woman_grey', 'civ', (430, 190, 76), 'head', 'hair', keep=1)(lambda: hair_woman('elder_woman', 'hair_gr'))
part('hair_elder', 'civ', (300, 140, 60), 'head', 'hair')(lambda: haircap('elder_man', 'hair_gr', .0045, (1.684, 1.682, 1.672, 1.655, 1.636, 1.618, 1.614, 1.618, 1.606, 1.560, 1.545), 0, .1))
part('hair_child', 'civ', (320, 150, 64), 'head', 'hair')(lambda: haircap('child', 'hair_blk', .0130, (1.640, 1.640, 1.638, 1.634, 1.628, 1.624, 1.632, 1.632, 1.612, 1.566, 1.550), 0, .45, .096))
# ------------------------------------------------------------------ 북한군 장구
@part('belt_nk', 'nk', (260, 160, 96), None, 'belt')
def belt_nk(): return join(belt(1.012, .044, 'leather', .0032), on_belt(bbox(.052, .050, .006, .003, 'buckle_nk'), 0, 1.012, .004))
def pouches(m, angs, y, out=.004, tilt=0.): return join(*[on_belt(m, a, y, out, tilt) for a in angs])
@part('pouch_mosin', 'nk', (170, 90, 40), None, 'pouch')
def pouch_mosin():
    """가죽 탄입대 두 벌: 두 칸씩, 배 양옆"""
    one = bbox(.056, .076, .036, .008, 'pouch_mosin'); return pouches(one, (17, 34, -17, -34), 1.004, .003)
@part('blanket_roll', 'nk', (420, 200, 80), None, 'back')
def blanket_roll(reg='wool_nk', rad=.040, sh=(.088, 1.462, .0), hip=(-.160, 1.03, .03), tie='leather'):
    """어깨에 비스듬히 멘 모포 말이: 왼쪽 어깨에서 오른쪽 허리로"""
    n = lv(30, 20, 13); P, N, W, a = cross(sh, hip, n, rad * .80, 4); r_ = atlas_rng('blk'); rr = rad * (1 + .05 * np.sin(a * 5 + 1) + .03 * np.sin(a * 11)); Q = loopz(P); R = loopz(np.stack([rr, rr * .92], 1)); T, X, Y = frames(Q, (0, 0, 1)); m = lv(9, 7, 5); b = np.arange(m) / m * 2 * PI; NN = loopz(N); S = unit(np.cross(NN, T)); G = Q[:, None] + S[:, None] * (np.cos(b)[None, :, None] * R[:, None, :1]) + NN[:, None] * (np.sin(b)[None, :, None] * R[:, None, 1:]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))] / .5; UV = np.stack(np.broadcast_arrays(l[:, None], (np.arange(m + 1) / m)[None]), -1); g = _out(grid(G, UV, reg, True, False, True, 70.), Q); g = near_w(g, P, W); ties = []
    for i in (lv((4, 9, 21, 26), (3, 6, 14, 17), ())):
        c, t, nn, s = P[i], T[i], N[i], S[i]; b2 = np.arange(lv(9, 7)) / lv(8, 6) * 2 * PI; rg = rr[i] * 1.07; ties.append(ribbon(c + rg * (np.outer(np.cos(b2), s) + np.outer(np.sin(b2), nn) * .92), np.outer(np.cos(b2), s) + np.outer(np.sin(b2), nn), .014, .002, tie, .3).weight(W[i]))
    return join(g, *ties)
# ------------------------------------------------------------------ 미군 장구
@part('belt_us', 'us', (260, 160, 96), None, 'belt')
def belt_us(): return join(belt(1.012, .052, 'web', .003), on_belt(bbox(.050, .054, .005, .002, 'brass'), 0, 1.012, .004))
@part('pouch_us', 'us', (330, 160, 60), None, 'pouch')
def pouch_us():
    """M1923 탄띠의 주머니 열 칸"""
    one = bbox(.056, .078, .021, .007, 'pouch_us'); return pouches(one, [s * a for a in (20, 41, 62, 84, 106) for s in (1, -1)], 1.012, .003)
# ================================================================== 끈과 매는 것
def rays(L, mask='torso', out=.002, sm=2):
    """[(원점, 방향)] -> 겉면의 길 (자리, 바깥 방향, 무게)"""
    f = fit(); o, d = np.array([x[0] for x in L], float), unit(np.array([x[1] for x in L], float)); T, I, B = f.hit(o, d, mask=f.torso if mask == 'torso' else mask); bad = ~np.isfinite(T); T[bad] = np.interp(np.where(bad)[0], np.where(~bad)[0], T[~bad]); T0 = T.copy(); T = np.maximum(smooth1(T, sm), T0 - .0015) + out; P = o + d * T[:, None]; W = f.weights(np.maximum(I, 0), B); W[I < 0] = 0; W = smooth1(W, 2); W = np.where(W.sum(1, keepdims=True) < .1, _w(spine_03=1), W); W /= W.sum(1, keepdims=True); N = np.where((I >= 0)[:, None], f.n[np.maximum(I, 0)], d); N = np.where((N * d).sum(1, keepdims=True) < 0, -N, N); N = unit(smooth1(N, 3) * .6 + d * .4); return P, N, W
def over(s=1, xf=.088, xt=.100, xb=.045, y0=1.03, yb=1.03, xb2=None, n=(9, 9, 9)):
    """멜빵 길: 앞 허리 -> 어깨 -> 등 -> 뒤 허리"""
    n = [max(3, int(round(k * lv(1, .7, .45)))) for k in n]; L = []
    for t in np.linspace(0, 1, n[0]): L.append(((s * (xf + (xt - xf) * t), y0 + (1.375 - y0) * t, .0), (0, 0, 1)))
    for a in np.linspace(12, 168, n[1]): L.append(((s * xt, 1.360, -.004), (0, np.sin(np.radians(a)), np.cos(np.radians(a)))))
    for t in np.linspace(0, 1, n[2]): x = np.interp(t, [0, .55, 1], [xt, xb, xb if xb2 is None else xb2]); L.append(((s * x, 1.375 + (yb - 1.375) * t, .0), (0, 0, -1)))
    return rays(L)
def strap(path, w, reg, th=.0025, ulen=.35, sl=None): P, N, W = path if sl is None else [q[sl] for q in path]; return near_w(ribbon(P, N, w, th, reg, ulen), P, W)
def sash(sh, hip, w, reg, th=.003, n=None, out=.001, ulen=.35, rad=0.): P, N, W, a = cross(sh, hip, n or lv(34, 20, 13), out, 3); return near_w(ribbon(loopz(P), loopz(N), w, th, reg, ulen), P, W)
def rigid(m, **k): return m.weight(limit1(_w(**k)))
def back(y, x=0.):
    """등의 겉면 z"""
    f = fit(); T, I, B = f.hit([(x, y, 0.)], [(0, 0, -1.)], mask=f.torso); return -float(T[0]) if np.isfinite(T[0]) else -.10
# ------------------------------------------------------------------ 미군·국군
@part('suspenders_us', 'us', (260, 120, 50), None, 'strap')
def suspenders_us(): return join(*[strap((lambda P, N, W: (P + N * .0042, N, W))(*over(s, .092, .098, .030, 1.03, 1.03, .075)), .036, 'web', .0045) for s in (1, -1)])   # 옷 주름에 묻히지 않게 4 mm 띄우고 두께를 준다
@part('canteen_us', 'us', (150, 70, 26), None, 'pouch')
def canteen_us(ang=-128, y=.925):
    """수통: 천 주머니와 두 단추, 위로 나온 뚜껑"""
    r = [rrect(.054, .026, .9, lv(3, 2, 1)), rrect(.066, .033, .9, lv(3, 2, 1)), rrect(.066, .033, .9, lv(3, 2, 1)), rrect(.046, .022, .9, lv(3, 2, 1))]; ys = (-.092, -.066, .058, .088); a = np.arange(len(r[0]) + 1) / len(r[0]); Q = np.array([np.c_[q[:, 0], np.full(len(q), y_), q[:, 1] + .033] for q, y_ in zip(r, ys)]); X = np.concatenate([Q[..., 0], Q[:, :1, 0]], 1); Z = np.concatenate([Q[..., 2], Q[:, :1, 2]], 1); U = np.stack([np.clip(.5 + X / .14, .02, .98), np.broadcast_to((1 - (np.array(ys) + .092) / .18)[:, None], X.shape)], -1); g = grid(Q, U, 'cant_us', True, cr=50.); g = join(g, fan(Q[0], Q[0].mean(0), 'cant_us', np.stack([.5 + Q[0][:, 0] / .14, np.full(len(r[0]), .97)], 1), (.5, .97), cr=50.), fan(Q[-1], Q[-1].mean(0), 'cant_us', np.stack([.5 + Q[-1][:, 0] / .14, np.full(len(r[0]), .03)], 1), (.5, .03), cr=50.)); g = _out(g, [(0, -.06, .033), (0, .06, .033)]); cap = lathe([(.0125, .085), (.0125, .100), (.0165, .101), (.0165, .118), (.0005, .120)], 8, 'leather_k', 'y').move(0, 0, .033); return on_belt(join(g, only(1, cap)), ang, y, -.009, 0)
@part('aid_us', 'us', (40, 24, 14), None, 'pouch')
def aid_us(ang=-33, y=.948): return on_belt(bbox(.105, .068, .034, .010, 'pouch_us', uv=(.02, .05, .98, .80)), ang, y, .001)
def cells(w, h, d, bev, reg, k, gap=.004): return [bbox(w, h, d, bev, reg, c=((i - (k - 1) / 2) * (w + gap), 0, 0)) for i in range(k)]
@part('pouch_carbine', 'us', (120, 60, 28), None, 'pouch')
def pouch_carbine(): return join(*[on_belt(join(*cells(.044, .092, .030, .008, 'pouch_us', 2, .003)), a, 1.002, .003) for a in (26, -26, 68)])
@part('belt_bar', 'us', (320, 150, 60), None, 'belt')
def belt_bar(): return join(belt(1.012, .050, 'web', .003), on_belt(bbox(.050, .054, .005, .002, 'brass'), 0, 1.012, .004), *[on_belt(bbox(.078, .140, .040, .010, 'pouch_us'), s * a, .985, .003) for a in (24, 52, 82) for s in (1, -1)])
@part('bandolier_us', 'us', (170, 90, 44), None, 'strap')
def bandolier_us(): return sash((-.085, 1.455, 0.), (.165, 1.05, .03), .068, 'bando_us', .017, out=.001, ulen=.56)
@part('pack_us', 'us', (420, 200, 80), None, 'back')
def pack_us():
    """야전 배낭과 어깨에 두른 모포 말이"""
    z = back(1.24) - .004; b = bbox(.29, .37, .130, .022, 'pack_us', side=(.02, .55, .98, .98)).rot(ry(180)).move(0, 1.225, z); fl = bbox(.20, .13, .05, .014, 'pouch_us').rot(ry(180)).move(0, 1.115, z - .126); n = lv(15, 10, 7); t = np.linspace(0, 1, n); P = spline([(.172, 1.04, z - .052), (.186, 1.20, z - .058), (.174, 1.35, z - .062), (.10, 1.428, z - .062), (0, 1.445, z - .062), (-.10, 1.428, z - .062), (-.174, 1.35, z - .062), (-.186, 1.20, z - .058), (-.172, 1.04, z - .052)], n); roll = tube(P, .050, 'wool_us', 9, (0, 0, 1), ulen=.5); tie = [] if D[0] else [tube(np.array([q + .0525 * (np.cos(a) * unit(np.cross(tt, (0, 0, 1))) + np.sin(a) * A(0, 0, 1)) for a in np.linspace(0, 2 * PI, 9)]), (.008, .0018), 'web_g', 4, caps=(0, 0), ulen=.3) for q, tt in ((P[2], unit(P[3] - P[1])), (P[n // 2], A(1, 0, 0)), (P[-3], unit(P[-2] - P[-4])))]; body = rigid(join(b, fl, roll, *tie), spine_03=.85, spine_02=.15); st = [strap(over(s, .110, .105, .105, 1.12, 1.30, n=(7, 9, 3)), .040, 'web', .003) for s in (1, -1)]; return join(body, *st)
@part('radio_scr300', 'us', (330, 170, 80), None, 'back')
def radio_scr300():
    """등에 진 무전기 SCR-300: 위 몸통, 아래 전지함, 안테나, 송수화기"""
    z = back(1.24) - .006; b = bbox(.285, .275, .150, .010, 'radio', side=(.08, .70, .92, .92)).rot(ry(180)).move(0, 1.300, z); bat = bbox(.300, .165, .160, .012, 'radio', uv=(.0, .62, 1, 1), side=(.08, .70, .92, .92)).rot(ry(180)).move(0, 1.075, z + .002); lid = box(.288, .016, .152, 'paint_p', c=(0, 1.443, z - .076)); an = join(cyl_((.105, 1.445, z - .040), (.105, 1.490, z - .040), .011, 'leather_k', 6), tube([(.105, 1.485, z - .040), (.110, 1.85, z - .055), (.120, 2.20, z - .095)], [.0045, .0035, .0012], 'steel', 4, caps=(0, 0), ulen=.4)); hs = join(cyl_((-.118, 1.395, z - .172), (-.118, 1.205, z - .176), .0135, 'leather_k', 6), cyl_((-.118, 1.392, z - .172), (-.118, 1.392, z - .148), .024, 'leather_k', 8), cyl_((-.118, 1.210, z - .176), (-.118, 1.210, z - .152), .022, 'leather_k', 8)); cord = tube(spline([(-.118, 1.205, z - .170), (-.150, 1.09, z - .185), (-.10, 1.02, z - .175), (-.02, 1.16, z - .165)], 9), .004, 'leather_k', 4, caps=(0, 0)); body = rigid(join(b, bat, only(1, lid, hs), an, only(0, cord)), spine_03=.85, spine_02=.15); return join(body, *[strap(over(s, .112, .108, .108, 1.10, 1.30, n=(7, 9, 3)), .048, 'web', .004) for s in (1, -1)])
def cyl_(p, q, r, reg='steel', n=8, caps=(1, 1), ulen=.3): d = A(q) - A(p); u = (0, 1, 0) if abs(unit(d)[1]) < .95 else (0, 0, 1); return tube([p, q], r, reg, n, u, caps, ulen)
@part('bag_medic', 'us', (300, 150, 70), None, 'strap')
def bag_medic():
    """위생병 가방 둘: 흰 동그라미 안의 '의'"""
    o = []
    for s in (1, -1): o += [on_belt(bbox(.225, .205, .085, .020, 'bag_med', side=(.0, .75, 1, .98), back=True), s * 96, .930, .004), sash((-s * .080, 1.455, 0.), (s * .155, 1.03, .02), .040, 'web', .003, out=.002 + .003 * (s < 0))]
    return join(*o)
@part('mapcase', 'core', (150, 80, 36), None, 'strap')
def mapcase(): return join(on_belt(bbox(.215, .195, .030, .010, 'leather_p', back=True), 104, .925, .004), only(1, on_belt(bbox(.215, .085, .036, .008, 'leather_p'), 104, .980, .005)), sash((-.082, 1.455, 0.), (.155, 1.03, .0), .018, 'leather', .003, out=.002))
@part('binoculars', 'core', (260, 110, 40), None, 'strap')
def binoculars():
    f = fit(); T, I, B = f.hit([(0, 1.235, 0.)], [(0, 0, 1.)], mask=f.torso); z = float(T[0]) + .012; m = []
    for s in (1, -1): m += [lathe([(.0005, -.052), (.0165, -.052), (.0175, -.020), (.0255, .012), (.0265, .058), (.0225, .058), (.0005, .050)], 10, 'leather_k', 'y').move(s * .034, 0, 0)]
    m += [cyl_((-.034, .020, 0), (.034, .020, 0), .009, 'steel', 6, (0, 0)), cyl_((0, -.030, 0), (0, .035, 0), .008, 'steel', 6)]; b = join(*m).rot(rx(180)).rot(rx(-9)).move(0, 1.235, z + .010); T, I, B = f.hit([(0, 1.24, 0.)], [(0, 0, 1.)], mask=f.torso); w = limit1(f.weights(I, B)[0]); b.weight(w); st = [strap(rays([((s * x, y, 0), (0, 0, 1)) for x, y in ((.034, 1.270), (.040, 1.310), (.048, 1.350), (.056, 1.388), (.062, 1.418), (.066, 1.436))], out=.003), .011, 'leather', .002) for s in (1, -1)]; return join(b, *st)
@part('armband_medic', 'us', (60, 36, 20), None, 'gear')
def armband_medic(s=1):
    """왼팔의 흰 완장 '의'"""
    f = fit(); sd = 'l' if s > 0 else 'r'; p, q = RIG.P[IDX['upperarm_' + sd]], RIG.P[IDX['lowerarm_' + sd]]; ax = unit(q - p); arm = f.W[:, [IDX['upperarm_' + sd], IDX['lowerarm_' + sd]] + [i for i, n in enumerate(NAMES) if n.startswith('upperarm') and n.endswith('_' + sd)]].sum(1); mask = arm[f.t].min(1) > .45; X = unit(np.cross(A(0, 0, 1.), ax)); X = X if X[0] * s > 0 else -X; Y = np.cross(ax, X); n = lv(16, 10, 6); a = np.arange(n) / n * 2 * PI; Q, Ws = [], []
    for t in (.34, .60): c = p + (q - p) * t; d = np.outer(np.cos(a), X) + np.outer(np.sin(a), Y); T, I, B = f.hit(np.tile(c, (n, 1)), d, mask=mask); T = np.where(np.isfinite(T), T, np.nanmean(T)); T = np.maximum(smooth1(T, 2, True), T - .001) + .004; Q.append(c + d * T[:, None]); Ws.append(f.weights(np.maximum(I, 0), B))
    U = np.stack(np.broadcast_arrays(((np.arange(n + 1) / n + .5) % 1.0001)[None], np.array([0., 1.])[:, None]), -1); U[:, :, 0] = 1 - (np.arange(n + 1) / n)[None]; Q = np.array(Q); k = n // 2; Q = np.roll(Q, k, 1); W = np.roll(np.array(Ws), k, 1).reshape(-1, NB); W = np.where(W.sum(1, keepdims=True) < .1, _w(**{'upperarm_' + sd: 1}), W); m = grid(Q, U, 'armband', True, cr=60.); m = _out(m, [p + (q - p) * .3, p + (q - p) * .65]); return m.weight(W / W.sum(1, keepdims=True))
@part('etool_us', 'us', (90, 50, 26), None, 'gear')
def etool_us(): return on_belt(join(bbox(.150, .200, .026, .010, 'canvas_p', back=True).move(0, -.02, 0), cyl_((0, -.11, .020), (0, -.36, .026), .0145, 'wood_raw', 6)), 158, .955, .002, -2)
# ------------------------------------------------------------------ 북한군·중공군
@part('canteen_nk', 'nk', (170, 80, 30), None, 'pouch')
def canteen_nk(ang=-122, y=.925):
    """알루미늄 수통: 초록 칠, 가죽끈"""
    m = lathe([(.0005, -.090), (.042, -.088), (.064, -.066), (.069, .000), (.062, .052), (.036, .074), (.0165, .080), (.0165, .092), (.0185, .093), (.0185, .108), (.0005, .110)], 12, 'paint', 'y', ulen=1.).scale(1, 1, .56).move(0, 0, .040); b = [ribbon([(x, .078, .040 + .014), (x, .045, .040 + .038), (x, -.02, .040 + .041), (x, -.075, .040 + .030)], [(0, .6, 1), (0, .2, 1), (0, 0, 1), (0, -.4, 1)], .014, .002, 'leather', .3) for x in (.026, -.026)]; return on_belt(join(m, only(0, *b)), ang, y, .000)
def disc(r, d, bev, reg, sreg, n=14, c=(0, 0, 0)):
    n = lv(n, 10, 7); a = np.arange(n) / n * 2 * PI + PI / n; R = lambda q, z: np.stack([np.cos(a) * q, np.sin(a) * q, np.full(n, z)], 1); f = fan(R(r - bev, d), (0, 0, d), reg, np.stack([.5 + .5 * (r - bev) / r * np.cos(a), .5 - .5 * (r - bev) / r * np.sin(a)], 1)); U = lambda v0, v1: np.stack(np.broadcast_arrays((np.arange(n + 1) / n * 2 * PI * r / .35)[None], np.array([v0, v1])[:, None]), -1); s = join(grid([R(r, 0), R(r, d - bev)], U(.95, .2), sreg, True, False, True, 40.), grid([R(r, d - bev), R(r - bev, d)], U(.2, .05), sreg, True, False, True, 40.)); f = f if f.fn()[:, 2].sum() > 0 else f.flip(); h = s.v[s.t].mean(1) * [1, 1, 0]; s = s if (s.fn() * h).sum() > 0 else s.flip(); bk = fan(R(r, 0), (0, 0, 0), sreg, np.stack([.4 + .2 * np.cos(a), .5 + .2 * np.sin(a)], 1)); bk = bk if bk.fn()[:, 2].sum() < 0 else bk.flip(); return join(f, s, bk).move(c)
@part('pouch_ppsh', 'nk', (110, 60, 30), None, 'pouch')
def pouch_ppsh(ang=58, y=.952): return on_belt(join(disc(.088, .062, .010, 'pouch_drum', 'canvas'), only(1, *[box(.030, .070, .004, 'canvas_p', c=(x, .080, .030)) for x in (.040, -.040)])), ang, y, .001)
@part('etool_nk', 'nk', (110, 60, 28), None, 'gear')
def etool_nk(): return on_belt(join(bbox(.150, .185, .016, .006, 'leather_p', back=True).move(0, -.03, 0), cyl_((0, -.115, .012), (0, -.40, .020), .0155, 'wood_raw', 6)), 128, .955, .002, -2)
SHL, SHR = (.086, 1.458, 0.), (-.086, 1.458, 0.)
@part('bandolier_pva', 'pva', (190, 100, 48), None, 'strap')
def bandolier_pva(): return sash(SHL, (-.170, 1.05, .03), .086, 'bando_pva', .020, out=.001, ulen=.50)
@part('rice_roll', 'pva', (420, 190, 80), None, 'back')
def rice_roll(): m = blanket_roll('cloth_pva', .034, (-.084, 1.458, .0), (.158, 1.02, .03), 'web_w'); return m.tint(1.0, 1.0, 1.0)
@part('pouch_grenade', 'pva', (300, 140, 60), None, 'pouch')
def pouch_grenade():
    """허리춤의 방망이 수류탄 주머니: 자루가 위로 나온다"""
    o = []
    for ang in (38, -40): o.append(on_belt(join(bbox(.115, .125, .046, .012, 'pouch_pva'), *[join(cyl_((x, .040, .024), (x * 1.15, .150, .030), .0105, 'wood_raw', 6), only(1, cyl_((x * 1.15, .146, .030), (x * 1.16, .162, .031), .0135, 'steel', 6))) for x in (.028, -.028)]), ang, .985, .003))
    return join(sash_belt('leather', .032), *o)
def sash_belt(reg, w, y=1.012): return belt(y, w, reg, .003)
@part('towel_neck', 'pva', (170, 90, 44), None, 'strap')
def towel_neck():
    """목에 두른 흰 수건"""
    n = lv(18, 12, 8); a = np.linspace(-172, 172, n); f = fit(); r = np.radians(a + 180); d = np.stack([np.sin(r), 0 * r + .10, np.cos(r)], 1); R = .076 + .008 * np.cos(r) + .014 * np.abs(np.sin(r)); c = A(0, 1.458, .008); P = c + np.stack([np.sin(r) * R, -.020 * np.cos(r) - .008, np.cos(r) * (R + .008)], 1); k = lv(7, 5, 4); m = tube(P, [(.020 * (1 + .14 * np.sin(i * 2.1)), .030 * (1 + .12 * np.cos(i * 1.7))) for i in range(n)], 'cloth_w', k, (0, 1, 0), ulen=.35); q = P[0] * .5 + P[-1] * .5; L = [((x, y, 0), (0, 0, 1)) for x, y in ((.012, 1.42), (.020, 1.37), (.024, 1.32), (.026, 1.27), (.027, 1.235))]; p, nn, w = rays(L, out=.004); L2 = [((x, y, 0), (0, 0, 1)) for x, y in ((-.010, 1.42), (-.022, 1.375), (-.028, 1.33), (-.031, 1.29))]; p2, n2, w2 = rays(L2, out=.007); W = _w(neck_01=.55, spine_03=.45); return join(m.weight(W), near_w(ribbon(p, nn, .050, .006, 'cloth_w', .35), p, w), near_w(ribbon(p2, n2, .050, .006, 'cloth_w', .35), p2, w2))
# ================================================================== 철모의 변화
def leaves(P, N, n, size, seed, down=.7, regs=('leaf',), lift=.004, W=None, spread=.9, wd=(.16, .26)):
    """풀잎·나뭇잎: 겉면의 점에서 잎 하나 = 세모 둘(가운데가 접힘). 빛깔은 잎마다 다르게"""
    r = atlas_rng(seed); k = r.permutation(len(P))[:n] if n <= len(P) else r.integers(0, len(P), n); v, t, u, c, w = [], [], [], [], []
    for i in k:
        nn = unit(N[i] + r.normal(0, .15, 3)); g = unit(r.normal(0, spread, 3) + A(0, -down, 0)); g = unit(g - nn * (g @ nn) + nn * r.uniform(.04, .38)); s = unit(np.cross(nn, g)); L = r.uniform(*size); b = L * r.uniform(*wd); p = P[i] + nn * lift; o = len(v); v += [p, p + g * L * .5 + s * b + nn * .002, p + g * L, p + g * L * .5 - s * b + nn * .002]; j = r.integers(0, 4); x0, x1 = j / 4 + .01, j / 4 + .24; m = (x0 + x1) / 2; t += [[o, o + 1, o + 2], [o, o + 2, o + 3]]; q = r.uniform(.55, 1.) * A(1, r.uniform(.88, 1.0), r.uniform(.75, 1.)); u += [[(m, .98), (x1, .5), (m, .02)], [(m, .98), (m, .02), (x0, .5)]]; c += [q * .72, q, q, q]; w += [i] * 4
    m = M(v, t, u, regs[0], 10., np.array(c)); return m if W is None else m.weight(W[np.array(w)])
def both(m): """앞뒤 모두 보이게"""; f = m.copy().flip(); f.c = f.c * .8; return join(m, f)
def shell_pts(m, step=.022):
    """그물 겉에서 고르게 뽑은 점과 법선"""
    a, b, c = (m.v[m.t[:, i]] for i in range(3)); n = m.fn(); ar = np.linalg.norm(n, axis=1) / 2; r = atlas_rng('sp'); k = r.choice(len(ar), 3000, p=ar / ar.sum()); u, v = r.uniform(0, 1, (2, 3000)); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]; return a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * v[:, None], unit(n[k])
@part('helmet_m1_leaf', 'us', (820, 340, 120), 'head', 'hat')
def helmet_m1_leaf():
    m = helmet_m1('h_m1_net', False); P, N = shell_pts(dome(rim_m1, 1.738, M1P, 24, 'h_m1_net', thick=False)); k = (P[:, 1] > 1.612) & (P[:, 1] < 1.722) & ~((P[:, 2] > .12) & (P[:, 1] < 1.640)); return join(m, both(leaves(P[k], N[k], lv(38, 20, 8), lv((.038, .070), (.05, .085), (.08, .12)), 'hl1')))
@part('helmet_nk_grass', 'nk', (820, 340, 120), 'head', 'hat')
def helmet_nk_grass():
    m = helmet_nk('h_nk_net', False); P, N = shell_pts(dome(rim_ssh, 1.737, SSP, 24, 'h_nk_net', thick=False)); k = (P[:, 1] > 1.615) & (P[:, 1] < 1.728) & ~((P[:, 2] > .11) & (P[:, 1] < 1.645)); return join(m, both(leaves(P[k], N[k], lv(42, 22, 9), lv((.07, .14), (.08, .15), (.10, .16)), 'hg1', regs=('grass',), down=.30, wd=lv((.055, .095), (.08, .12), (.12, .16)))))
part('helmet_m1_camo', 'us', (620, 240, 80), 'head', 'hat')(lambda: helmet_m1('h_m1_camo', False))
part('helmet_m1_medic', 'us', (620, 240, 80), 'head', 'hat')(lambda: helmet_m1('h_m1_med', True))
@part('cape_grass', 'core', (620, 290, 110), None, 'back')
def cape_grass():
    """어깨와 등을 덮은 풀 위장"""
    f = fit(); r = atlas_rng('cape'); L = []
    for _ in range(420):
        a = r.uniform(70, 290) if r.uniform() < .72 else r.uniform(-75, 75); y = r.uniform(1.12, 1.40) if 80 < a < 280 else r.uniform(1.30, 1.42); d = A(np.sin(np.radians(a)), r.uniform(0, .5), np.cos(np.radians(a))); L.append(((0, y, .01), d))
    o, d = np.array([x[0] for x in L]), unit(np.array([x[1] for x in L])); T, I, B = f.hit(o, d, mask=f.torso); k = np.isfinite(T); P, N, W = (o + d * T[:, None])[k], f.n[I[k]], f.weights(I[k], B[k]); return both(leaves(P, N, lv(150, 70, 26), lv((.10, .20), (.12, .22), (.18, .28)), 'cp', regs=('grass',), down=1.3, lift=.002, W=W, spread=.38, wd=lv((.045, .085), (.07, .11), (.11, .16))))
# ------------------------------------------------------------------ 천 모자·털모자
def crown(levels, reg, n=24, seed='c', wob=.0015, extra=.006, top=None, fr=0., ulen=.5):
    """[(높이, 부풀림, 앞을 들기)] 로 만드는 부드러운 모자 윗부분. 1.665 위는 같은 바탕 고리를 부풀린다"""
    n = lv(n, 16, 10); a = np.arange(n) / n * 2 * PI; f = .5 + .5 * np.cos(a); r_ = atlas_rng(seed); c = A(0, 0, .034); R = []; base = capring(1.660, 1.0, n, extra)
    for y, k, up in levels: q = capring(y - .010, k, n, extra, .010 * np.clip((1.690 - y) / .05, 0, 1)) if y < 1.664 else (base - c) * [k, 0, k] + c + [0, y, 0]; q = q.copy(); q[:, 1] += up * f; R.append(q + r_.normal(0, wob, q.shape) * (y > 1.65))
    t = R[-1].mean(0) if top is None else A(0, top, .034); return polarcap(R, t, reg, n, ulen=ulen), R
def bandring(R, w, th, reg, ulen=.5, y=None, out=None): c = A(0, 0, .034); N = unit((R - c) * [1, 0, 1]); return ribbon(loopz(turn(R + N * (out or 0))), loopz(turn(N)), w, th, reg, whole(R, ulen))
@part('cap_pva', 'pva', (480, 210, 80), 'head', 'hat')
def cap_pva(reg='cloth_pva'):
    """중공군 여름 모자: 부드럽고 납작한 윗부분, 짧은 천 챙, 휘장 없음"""
    m, R = crown([(1.634, 1, 0), (1.654, 1, 0), (1.670, 1.04, .002), (1.688, 1.10, .004), (1.702, 1.07, .007), (1.711, .92, .008), (1.716, .66, .006), (1.718, .34, .003)], reg, seed='cpva', wob=.002); return join(m, only(1, bandring(R[0] + [0, .010, 0], .026, .0018, reg)), visor(1.633, 62, .046, .015, reg))
@part('cap_nk_side', 'nk', (400, 180, 70), 'head', 'hat')
def cap_nk_side(reg='cloth_nk', star_=True):
    """개리슨 모자(필로트카): 앞뒤로 긴 배 모양, 오른쪽으로 조금 기울여 쓴다"""
    n = lv(22, 14, 10); a = np.arange(n) / n * 2 * PI; b = capring(1.634, 1.0, n, .006, -.004); f = lambda k, y, z=1., e=0.: np.stack([b[:, 0] * k, y + e * np.cos(a) ** 2, .034 + (b[:, 2] - .034) * z], 1); R = [b, f(1.0, 1.670, 1.012), f(.90, 1.692, 1.02, -.002), f(.66, 1.712, 1.01, -.005), f(.34, 1.728, .99, -.010), f(.05, 1.734, .96, -.016)]; m = polarcap(R, A(0, 1.732, .034), reg, n); fl = [b * [1.045, 1, 1.03] - [0, 0, .001], f(1.070, 1.664, 1.045, .010), f(1.045, 1.682, 1.040, .012), f(1.0, 1.680, 1.015, .012)]; l = np.arange(n + 1) / n * 1.; U = np.stack(np.broadcast_arrays(l[None], np.array([.95, .62, .45, .40])[:, None]), -1); s = _out(grid(turn(fl), U, reg, True, False, True, 40.), [(0, 1.63, .02), (0, 1.70, .05)]); m = join(m, s); return join(m, badge(m, 1.668) if star_ and D[0] < 2 else None).rot(rz(6), (0, 1.63, .034))
@part('cap_nk_officer', 'nk', (420, 190, 70), 'head', 'hat')
def cap_nk_officer():
    """장교 모자: 넓고 납작한 윗판, 붉은 띠, 검은 가죽 챙"""
    n = lv(24, 16, 10); a = np.arange(n) / n * 2 * PI; f = np.cos(a); b0, b1 = capring(1.628, 1, n, .006, .006), capring(1.645, 1, n, .007, .004); c = A(0, 0, .034); b1 = b1.copy(); b1[:, 1] = 1.666 + .003 * f; w = lambda k, y, up: np.stack([b1[:, 0] * k, np.full(n, y) + up * f, .034 + (b1[:, 2] - .034) * k * .98], 1); R = [b1, w(1.15, 1.680, .010), w(1.27, 1.698, .016), w(1.24, 1.707, .019), w(1.0, 1.714, .015), w(.5, 1.717, .009)]; m = polarcap(R, A(0, 1.718, .036), 'cloth_nk', n); U = np.stack(np.broadcast_arrays((np.arange(n + 1) / n)[None], np.array([.95, .05])[:, None]), -1); bd = _out(grid(np.array([b0, b1]), U, 'red', True, cr=60.), [(0, 1.63, .034), (0, 1.70, .034)]).tint(.50, .42, .42); v = visor(1.636, 62, .046, .026, 'leather_k', back=.004); return join(m, bd, v, badge(m, 1.681, .012) if D[0] < 2 else None)
def furcap(cloth='cloth_pva', fur='fur', down=False, frontfur=True):
    """털모자: 앞 털 덮개, 귀 덮개(올림·내림)"""
    n = lv(26, 16, 10); far_ = [(1.640, 1.02, 0), (1.668, 1.055, 0), (1.700, 1.06, 0), (1.724, .97, 0), (1.741, .74, 0), (1.748, .40, 0)]; m, R = crown(lv([(1.640, 1.02, 0), (1.666, 1.05, 0), (1.692, 1.065, .001), (1.712, 1.035, .003), (1.7275, .945, .004), (1.7395, .78, .004), (1.747, .55, .003), (1.7505, .28, .001)], far_, [(1.655, 1.02, 0), (1.700, 1.04, 0), (1.729, .90, 0), (1.746, .48, 0)]), cloth, 24, 'fc', .0020, .009, 1.7515); a = np.arange(n) / n * 2 * PI; b = capring(1.650, 1.0, n, .008); c = A(0, 0, .034); N = unit((b - c) * [1, 0, 1]); r_ = atlas_rng('fur'); jit = lambda k: r_.normal(0, k, (n, 3)); o = [m]; d = np.degrees(np.abs((a + PI) % (2 * PI) - PI))
    lo = np.interp(d, [0, 40, 75, 180], [1.626, 1.624, 1.618, 1.600]); hi = np.interp(d, [0, 38, 52, 75, 110, 180], [1.697, 1.694, 1.688, 1.702, 1.699, 1.682]) if not down else np.interp(d, [0, 38, 52, 180], [1.694, 1.690, 1.650, 1.640]); th = np.interp(d, [0, 40, 80, 180], [.017, .016, .021, .015]); P = lambda y, t: np.c_[(b + N * t[:, None])[:, 0], y, (b + N * t[:, None])[:, 2]]; pr = lv([(0, .60, .10), (.15, .98, .22), (.38, 1.14, .42), (.64, 1.10, .64), (.85, .84, .82), (.99, .44, .93)], [(0, .62, .10), (.32, 1.10, .36), (.72, 1.02, .70), (.99, .46, .93)], [(0, .85, .10), (.55, 1.35, .55), (1.0, .70, .93)]); Q = np.array([P(lo + .004, th * 0 - .004)] + [P(lo + (hi - lo) * k, th * f) + jit(.0021 if .1 < k < .9 else .0014) for k, f, _ in pr] + [P(hi - .005, th * 0 - .003)]); U = np.stack(np.broadcast_arrays((np.arange(n + 1) / n * 2.)[None], np.array([.02] + [v for *_, v in pr] + [.99])[:, None]), -1); o.append(_out(grid(Q, U, fur, True, False, True, 80.), [(0, 1.62, .034), (0, 1.70, .034)]))
    if down:
        for s in (1, -1):
            g = lv(8, 6, 4); an = np.radians(np.linspace(58, 176, g)); rr = skull(an * s, np.full(g, 1.635), .012); ys = [1.640, 1.600, 1.560, 1.520, 1.492]; Z = []
            for i, y in enumerate(ys): t = i / 4; rad = rr * (1 + .02 * t) + np.array([.004, .014, .017, .015, .012])[i] + .006 * np.sin(np.linspace(0, PI, g)); k = np.clip((an - an[0]) / (an[-1] - an[0]), 0, 1); aa = an + (an[g // 2] - an) * .20 * t ** 2; yy = y + (.030 * t) * (np.abs(k - .38) * 1.7) ** 1.6; Z.append(np.stack([s * np.sin(aa) * rad, yy, .034 + np.cos(aa) * rad], 1))
            Z = np.array(Z); U = np.stack(np.broadcast_arrays(np.linspace(0, .45, g)[None], np.linspace(.05, .95, 5)[:, None]), -1); f = grid(Z, U, cloth, False, False, True, 60.); f = _out(f, [(0, 1.50, .034), (0, 1.64, .034)]); inn = grid(Z - unit((Z - c) * [1, 0, 1]) * .012, U, fur, False, False, True, 60.); inn = _out(inn, [(0, 1.50, .034), (0, 1.64, .034)]).flip(); e = np.r_[Z[:, 0], Z[-1, 1:-1], Z[::-1, -1]]; ee = unit((e - c) * [1, 0, 1]); rim = tube(resample(e, lv(13, 8, 5)) - .004 * resample(ee, lv(13, 8, 5)), .0095, fur, lv(5, 4, 3), caps=(1, 1), ulen=.35); o += [f, inn, rim]
    else: o.append(only(1, join(tube(spline([(.088, 1.722, .034), (.066, 1.7435, .035), (.034, 1.7505, .036), (.0, 1.7525, .036), (-.034, 1.7505, .036), (-.066, 1.7435, .035), (-.088, 1.722, .034)], 9), .0028, cloth, 4, caps=(0, 0)), box(.016, .0065, .012, cloth, c=(0, 1.7545, .036)), *[box(.026, .0035, .010, cloth, c=(s_ * .019, 1.7530, .036 + s_ * .004)) for s_ in (1, -1)]).tint(.80, .77, .72)))      # 귀 덮개를 올려 묶은 끈: 납작한 매듭
    return join(*o)
part('hat_pva_fur', 'pva', (620, 260, 96), 'head', 'hat')(lambda: furcap())
part('hat_pva_fur_down', 'pva', (860, 360, 130), 'head', 'hat')(lambda: furcap(down=True))
part('hat_pva_white', 'pva', (620, 260, 96), 'head', 'hat')(lambda: furcap('cloth_w', 'fur_w'))
part('cap_pile', 'us', (620, 260, 96), 'head', 'hat')(lambda: join(furcap('cloth_od', 'fur').tint(.95, .92, .85)))
@part('cap_hbt', 'us', (480, 210, 80), 'head', 'hat')
def cap_hbt(reg='cloth_od'):
    m, R = crown([(1.634, 1, 0), (1.655, 1, 0), (1.672, 1.01, .002), (1.692, 1.00, .006), (1.706, .94, .008), (1.714, .78, .007), (1.717, .42, .004)], reg, seed='hbt', wob=.0022); return join(m, only(1, bandring(R[0] + [0, .008, 0], .024, .0018, reg)), visor(1.633, 60, .062, .020, reg))
@part('cap_student', 'core', (480, 210, 80), 'head', 'hat')
def cap_student():
    """검은 학생모: 납작한 윗판, 가죽 챙, 민무늬 놋쇠 모표"""
    m, R = crown([(1.636, 1, 0), (1.662, 1.0, 0), (1.684, 1.06, .004), (1.702, 1.13, .008), (1.710, 1.08, .010), (1.717, .84, .010), (1.719, .45, .006)], 'wool_us', seed='stu', wob=.001); m.tint(.30, .32, .46); v = visor(1.634, 60, .044, .022, 'leather_k'); return join(m, only(1, bandring(R[0] + [0, .012, 0], .010, .0020, 'leather_k', .3), badge(m, 1.672, .010, 'brass')), v)
def brimhat(crownlv, reg, brim, n=24, seed='bh', tint=None, up=None, band=None):
    """챙 넓은 모자. brim(각 라디안) -> (바깥으로 나가는 길이, 끝 높이)"""
    n2 = lv(n, 16, 10); m, R = crown(crownlv, reg, n, seed, .001, .007); b = R[0]; a = np.arange(n2) / n2 * 2 * PI; c = A(0, 0, .034); N = unit((b - c) * [1, 0, 1]); w, h = brim(a); P1 = b + N * (w * .5)[:, None]; P1[:, 1] = b[:, 1] + h * .30 + .003; P2 = b + N * w[:, None]; P2[:, 1] = b[:, 1] + h; Q = np.array([b, P1, P2, P2 - [0, .0035, 0], P1 - N * .003 - [0, .0035, 0], b - [0, .004, 0]]); per = .02 + .96 * (1 - np.abs(1 - np.arange(n2 + 1) / n2 * 2.)); U = np.stack(np.broadcast_arrays(per[None], np.array([.45, .7, .97, .97, .7, .5])[:, None]), -1); g = grid(turn(Q), U, reg, True, False, True, 50.); t = g.v[g.t].mean(1); fn = g.fn(); 
    if fn[:2 * n2, 1].sum() < 0: g.flip()
    o = join(m, g); o = o.tint(*tint) if tint else o; return join(o, only(1, bandring(R[0] + [0, .014, 0], .026, .0022, band, .4)) if band else None), R
@part('hat_straw', 'civ', (520, 230, 90), 'head', 'hat')
def hat_straw():
    """밀짚모자"""
    return brimhat([(1.640, 1.03, 0), (1.668, 1.01, 0), (1.694, .955, 0), (1.715, .85, 0), (1.730, .68, 0), (1.739, .44, 0), (1.742, .20, 0)], 'straw', lambda a: (.096 + .006 * np.cos(a * 3 + .5) + .003 * np.cos(a * 7), -.034 - .012 * np.cos(a * 2) + .006 * np.sin(a * 3) + .003 * np.sin(a * 5 + 1)), 28, 'str')[0]
@part('hat_slouch', 'un', (520, 230, 90), 'head', 'hat')
def hat_slouch():
    """오스트레일리아 군모: 왼쪽 챙을 접어 올림"""
    d = lambda a: np.exp(-((((a - PI / 2 + PI) % (2 * PI)) - PI) / .62) ** 2); return brimhat([(1.640, 1.01, 0), (1.685, 1.0, 0), (1.722, .94, .006), (1.742, .74, .010), (1.734, .35, .004)], 'felt', lambda a: (.078 - .055 * d(a), -.014 + .085 * d(a) + .006 * np.cos(a)), 28, 'slo', band='web')[0]
@part('helmet_mk3', 'un', (680, 280, 90), 'head', 'hat')
def helmet_mk3(reg='h_m1_net'):
    """영연방군 MkIII: 납작하게 벌어진 테"""
    rim = lambda a: (curve(a, (0, .158), (45, .152), (90, .146), (135, .152), (180, .156)), curve(a, (0, 1.632), (60, 1.618), (90, 1.612), (130, 1.606), (180, 1.602))); return join(dome(rim, 1.740, [(0, 1.0), (.055, .935), (.13, .860), (.24, .825), (.42, .775), (.62, .665), (.79, .510), (.92, .320), (.985, .14)], 24, reg, inner=.86), only(1, chin_strap('web_g', rim, .017)))
def beret(tint, reg='felt', side=-1, big=1.):
    """한쪽(side)으로 늘어뜨린 베레모"""
    n = lv(24, 16, 10); a = np.arange(n) / n * 2 * PI; b0, b1 = capring(1.628, 1, n, .006, .006), capring(1.645, 1, n, .006, .005); k = ss_(.5 + .5 * side * np.sin(a)); r_ = atlas_rng('brt'); f = lambda ta, dr: np.stack([b1[:, 0] * (ta[0] * (1 - k) + dr[0] * big * k), ta[1] * (1 - k) + dr[1] * k + .003 * np.cos(a), .034 + (b1[:, 2] - .034) * ((ta[0] * (1 - k) + dr[0] * big * k) * .5 + .5 * max(ta[0], .3 + .7 * dr[0] / 1.4))], 1); R = [b1, f((1.02, 1.668), (1.24, 1.654)), f((1.02, 1.686), (1.42, 1.656)), f((.96, 1.702), (1.34, 1.676)), f((.80, 1.713), (1.02, 1.700)), f((.52, 1.719), (.62, 1.714)), f((.25, 1.720), (.28, 1.719))]; R = [q + (r_.normal(0, .0018, q.shape) if i > 0 else 0) for i, q in enumerate(R)]; m = polarcap(R, A(0, 1.720, .034), reg, n); m.tint(*tint); U = np.stack(np.broadcast_arrays((np.arange(n + 1) / n * 1.8)[None], np.array([.95, .05])[:, None]), -1); bd = _out(grid(np.array([b0, b1]), U, 'leather_k', True, False, True, 60.), [(0, 1.62, .034), (0, 1.70, .034)]); return join(m, bd)
def ss_(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
part('beret_uk', 'un', (420, 190, 74), 'head', 'hat')(lambda: beret((1., .95, .78)))
part('beret_fr', 'un', (420, 190, 74), 'head', 'hat')(lambda: beret((.30, .36, .52), side=-1, big=.95))
@part('towel_head', 'civ', (350, 160, 64), 'head', 'hat', open=1)
def towel_head():
    """이마에 동여맨 무명 수건"""
    n = lv(22, 14, 9); a = np.arange(n) / n * 2 * PI; hug = lambda y, e: (lambda yy: np.stack([np.sin(a) * smooth1(np.nan_to_num(skull(a, yy, e), nan=.09), 1, True), yy, .034 + np.cos(a) * smooth1(np.nan_to_num(skull(a, yy, e), nan=.09), 1, True)], 1))(y + .014 * np.cos(a)); R_ = np.array([hug(1.626, .004), hug(1.632, .010), hug(1.645, .012), hug(1.658, .011), hug(1.668, .007), hug(1.671, -.004)]); U_ = np.stack(np.broadcast_arrays((np.arange(n + 1) / n * 1.)[None], np.array([.02, .15, .4, .65, .9, .98])[:, None]), -1); m = _out(grid(turn(R_), U_, 'cloth_w', True, False, True, 60.), [(0, 1.62, .034), (0, 1.68, .034)]); b = hug(1.645, .011); k = b[0]; kn = join(ball_(A(.012, k[1], k[2] + .007), .015, 'cloth_w'), only(1, *[ribbon([k + [s * .008 + .012, 0, .010], k + [s * .026 + .012, .012, .012], k + [s * .042 + .012, .002, .007]], [(0, .2, 1)] * 3, .020, .003, 'cloth_w') for s in (1, -1)])); return join(m, kn)
def ball_(c, r, reg, n=7): return lathe([(.0004, -r), (r * .75, -r * .66), (r, 0), (r * .75, r * .66), (.0004, r)], n, reg).move(c)
@part('scarf_white', 'civ', (360, 170, 70), 'head', 'hat', keep=1)
def scarf_white():
    """머릿수건: 이마 위에서 뒤로 감싸 뒷목에서 묶음"""
    n = lv(24, 16, 10); a = np.arange(n) / n * 2 * PI; f = .5 + .5 * np.cos(a); ys = [1.655 * f + 1.555 * (1 - f), 1.672 * f + 1.600 * (1 - f), 1.692 * f + 1.645 * (1 - f)]; R = []
    # 여자 머리에 쓸 때 .9 배로 줄어드는 만큼 앞을 더 띄운다(이마가 비쳐 나왔다)
    for i, y in enumerate(ys): q = skull(a, y, .013 + .004 * (1 - f) + lv(0, .002, .005) + (.003, .007, .008)[i] * f); q = np.where(np.isfinite(q), q, .1); q = smooth1(q, 2, True); R.append(np.stack([np.sin(a) * q, y, .034 + np.cos(a) * q], 1))
    c = A(0, 0, .034); up = lambda k, y: np.stack([R[2][:, 0] * k, np.full(n, y), .034 + (R[2][:, 2] - .034) * k], 1); R += [up(.93, 1.704), up(.80, 1.714), up(.58, 1.721), up(.30, 1.724)] if D[0] == 0 else [up(.90, 1.709), up(.46, 1.724)]      # 중간·멀리: 고리를 처음부터 적게 둔다(면을 줄이다 정수리가 내려앉아 머리카락이 비쳐 나왔다)
    m = polarcap(R if D[0] == 0 else [R[0], *R[2:]], A(0, 1.726, .030), 'cloth_w', n)
    if D[0] > 1: return m
    if D[0] == 1: return join(m, ball_((0, 1.560, R[0][n // 2, 2] - .004), .017, 'cloth_w', 5))
    hem = turn([R[0], R[1], R[2]]); hm = grid(hem, np.stack(np.broadcast_arrays((np.arange(n + 1) / n * 1.)[None], np.array([.95, .6, .3])[:, None]), -1), 'cloth_w', True, False, True); hm = _out(hm, [(0, 1.5, .034), (0, 1.7, .034)]).flip(); hm.c = hm.c * .6; m = join(m, hm); z = R[0][n // 2, 2]; t = [ribbon([(0, 1.560, z + .004), (s * .022, 1.530, z - .018), (s * .034, 1.480, z - .026)], [(0, .1, -1)] * 3, .040, .003, 'cloth_w') for s in (1, -1)]; return join(m, ball_((0, 1.560, z - .004), .017, 'cloth_w'), only(1, *t))
# ------------------------------------------------------------------ 지게
def aframe(load):
    z = back(1.30) - .015; o = []
    for s in (1, -1): o += [cyl_((s * .075, 1.545, z - .010), (s * .235, .50, z - .100), .0185, 'wood_raw', 7), cyl_((s * .170, .880, z - .060), (s * .185, 1.02, z - .420), .0145, 'wood_raw', 6)]
    for y, w in ((1.46, .10), (1.22, .135), (1.00, .165), (.80, .20)): o.append(cyl_((-w, y, z - .018 - .085 * (1.545 - y)), (w, y, z - .018 - .085 * (1.545 - y)), .0120, 'wood_raw', 6))
    pad = bbox(.20, .34, .022, .008, 'straw_p').move(0, 1.24, z - .012); body = rigid(join(*o, pad, *load(z)), spine_03=.75, spine_02=.25); return join(body, *[strap(over(s, .125, .100, .070, 1.08, 1.02, .14, n=(8, 9, 6)), .038, 'straw_s', .009) for s in (1, -1)])
@part('aframe_ammo', 'civ', (520, 250, 100), None, 'back')
def aframe_ammo():
    """지게에 탄약 상자 둘"""
    b = lambda y, z, w=0: join(box(.44, .175, .235, 'crate', c=(w, y, z), faces='xXyYzZ'), only(0, *[box(.030, .180, .240, 'wood_raw', c=(w + s * .165, y, z)) for s in (1, -1)])); return aframe(lambda z: [b(1.005, z - .215), b(1.190, z - .205, .012), only(1, tube(spline([(0, 1.36, z - .02), (0, 1.33, z - .18), (0, 1.20, z - .345), (0, .95, z - .345), (0, .82, z - .16)], 8), .006, 'straw_s', 4, caps=(0, 0)))])
@part('aframe_rice', 'civ', (520, 250, 100), None, 'back')
def aframe_rice():
    """지게에 주먹밥 광주리와 보자기, 물통"""
    def L(z):
        bk = lathe([(.0006, -.085), (.150, -.085), (.178, .020), (.186, .075), (.176, .080)], 14, 'straw', 'y').move(0, .985, z - .215); cl = lathe([(.176, 0), (.150, .045), (.080, .080), (.0006, .088)], 14, 'cloth_w', 'y', ulen=1.).move(0, 1.060, z - .215); can = join(lathe([(.0006, -.10), (.085, -.10), (.085, .075), (.050, .105), (.050, .125), (.0006, .126)], 12, 'park', 'y', ulen=1.).move(.04, 1.245, z - .200)); return [bk, cl, can]
    return aframe(L)
# ------------------------------------------------------------------ 영연방 장구
@part('belt_uk', 'un', (360, 170, 70), None, 'belt')
def belt_uk():
    """1937년식: 큰 앞주머니 둘, 멜빵"""
    f = fit(); o = [belt(1.012, .055, 'web', .003), on_belt(bbox(.052, .056, .005, .002, 'brass'), 0, 1.012, .004)]
    for s in (1, -1): T, I, B = f.hit([(s * .098, 1.085, 0.)], [(0, 0, 1.)], mask=f.torso); p = A(s * .098, 1.085, float(T[0]) + .001); o += [bbox(.100, .165, .058, .012, 'pouch_us').rot(ry(s * 12)).move(p).weight(limit1(f.weights(I, B)[0])), strap(over(s, .098, .100, .030, 1.10, 1.03, .070), .046, 'web', .003)]
    return join(*o)
@part('pack_uk', 'un', (120, 60, 30), None, 'back')
def pack_uk(): z = back(1.20) - .004; return rigid(join(bbox(.27, .26, .110, .018, 'pack_us', uv=(0, 0, 1, .74), side=(.02, .55, .98, .98)).rot(ry(180)).move(0, 1.215, z)), spine_03=.8, spine_02=.2)
