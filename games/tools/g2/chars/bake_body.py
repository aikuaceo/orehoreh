"""옷 입은 몸 묶음: /opt/art/bin/python -I <games>/tools/g2/chars/bake_body.py [nk field pva parka ...]
tools/human/dress.py 의 옷(재킷·바지·군화)에 손과 목 안쪽을 더해 한 메시 · 한 그림(1024)으로 합친다
  -> g2/assets/chars/body/<이름>.json, <이름>_c.webp(색) _n.webp(주름) _o.webp(빨강 = 그늘, 초록 = 거칠기, 파랑 = 자리: 255 윗옷 170 바지 85 신발 0 살, 512)
몸 모양(kr eu af tr sea)은 점의 자리만 다르고 나머지는 같이 쓴다. 첫 모양은 <이름>.json 에, 나머지는 <이름>_x.json 에 담아 필요한 임무만 불러온다. 머리와 목은 g2kit 의 부품이라 넣지 않는다."""
import sys, os
GAMES = '/work/games'; sys.path[:0] = [GAMES + ('/art/human/dev' if os.environ.get('HUM') == 'dev' else '/tools/human'), GAMES + '/tools/g2/chars']      # HUM=dev: humanoid 의 아직 올리지 않은 판으로 굽는다
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
import people, dress, bake, mh
from raster import tri_of
from rig import *
from pack import Pack
OUT = os.environ.get('CHARS_OUT') or GAMES + '/g2/assets/chars/body'; LV = ('near', 'mid', 'far'); S = 1024; HR = 1024; Q = 2.0 / 32767
MEN = ('kr', 'eu', 'af', 'tr', 'sea'); SKIN = np.array([.700, .520, .405])
# 이름: 옷 틀, 몸 모양, 색 바꾸기(부품 -> 곱하는 값), 목 안쪽에 보이는 속옷 색, belt = 허리띠에 눌린 주름의 세기, crisp = 솔기와 주름 골을 색으로 또렷하게 하는 정도, flow = 흐르는 주름의 세기, iron = 부품마다 (둥근 물결, 얼룩)을 남기는 비율
LOOKS = {
 'nk': dict(outfit='tunic', who=('kr',), tint={}, under=(.72, .70, .62), belt=1., crisp=1.),
 'field': dict(outfit='field', who=MEN, tint={}, under=(.34, .35, .24), belt=1., crisp=1.),
 'm43': dict(outfit='m43', who=MEN, tint={}, under=(.34, .35, .24), belt=.9, crisp=1.),
 'summer': dict(outfit='summer', who=('kr',), tint={}, under=(.70, .68, .60), belt=.9, crisp=1.),
 'student': dict(outfit='student', who=('kr',), tint={}, under=(.80, .80, .78), belt=.8, crisp=.8),
 'hanbok': dict(outfit='hanbok', who=('kr',), tint={}, under=(.78, .76, .70), belt=0., crisp=.6, side=0., hull=dict(jacket=(1.25, .95, .9)), flow=1.05, iron=dict(jacket=(.32, .10), trousers=(.28, .10))),
 'chima': dict(outfit='chima', who=('kr',), tint={}, under=(.80, .79, .75), belt=0., crisp=.6, side=0., hull=dict(skirt=(1.17, .74, 1.)), loose=.010),
 'pva': dict(outfit='quilted', who=('kr',), tint={}, under=(.30, .31, .33), belt=.6, crisp=.7, flow=.7, iron=dict(jacket=(.95, .5), trousers=(.9, .5))),
 'parka': dict(outfit='parka', hood=1, who=MEN, tint={}, under=(.33, .33, .23), belt=.9, crisp=1.),
}
_h = {}; KEEP = os.environ.get('CHARS_CACHE')      # 손 그림을 적어 두는 파일(제 손으로 구운 것만 읽는다)
def handset():
    """손의 그림 조각들: 원래 UV 에서 이어진 조각마다 {점, 상자}, 그리고 HR 크기 그림"""
    if _h: return _h
    import pickle; key = [HR, os.path.getmtime(GAMES + '/art/human/pub/outfits/field/info.json'), os.path.getmtime(__file__) if not KEEP else 0]
    if KEEP and os.path.exists(KEEP):
        k, d = pickle.load(open(KEEP, 'rb'))
        if k == key: _h.update(d); return _h
    o = dress.load('field', 'man_kr'); H = {l: o.skin(l, ('hands',)) for l in LV}; b = mh.base()['uv']; q = mh.faces('body'); u = mh.face_uv('body'); t = cKDTree(b); use = {l: t.query(H[l]['uv'])[1] for l in LV}; r = people.region(); C = np.zeros(len(b), bool); C[np.concatenate(list(use.values()))] = True; f2 = (r[q] == 2).all(1); C[u[f2]] = True
    vi = np.zeros(len(b), int); vi[u.ravel()] = q.ravel(); f = C[u].all(1); par = np.arange(len(b))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a in u[f]:
        for k in range(3): x, y = find(a[k]), find(a[k + 1]); par[x] = y
    lab = np.full(len(b), -1); ids = {}
    for i in np.where(C)[0]: lab[i] = ids.setdefault(find(i), len(ids))
    isl = [np.where(lab == k)[0] for k in range(len(ids))]
    p = people.get('man_kr'); n = people.smooth_normals(p.v, q); fh = (np.isin(q, np.unique(q[f2]))).any(1) | f; qf, tf = q[fh], u[fh]; tri = np.concatenate([qf[:, [0, 1, 2]], qf[:, [0, 2, 3]]]); tu = np.concatenate([tf[:, [0, 1, 2]], tf[:, [0, 2, 3]]]); used = np.unique(tri); occ = np.ones(len(p.v)); occ[used] = bake.occlusion(p.v[used], n[used], [(p.v, tri_of(q))], nd=96, res=600, bias=.003, maxd=.05)
    W = people.get('man_kr').W; g = lambda e: W[:, [i for i, x in enumerate(NAMES) if x[:-2].endswith(e) and x[:-6].endswith(tuple(FING)) or (e == '_t' and x[:-2] in ('lowerarm', 'lowerarm_twist_01'))]].sum(1); at = np.stack([occ, g('_03'), g('_02'), g('_01'), g('_t')], 1)[tri]; X, c = bake.fill(HR, b[tu], at.astype(np.float32)); a = np.clip((X[..., 0] - .15) / .6, 0, 1); a = np.maximum(a, np.clip(X[..., 4] * 2.2, 0, 1)); nz = bake.noise(512, 14, 3); nz = np.asarray(Image.fromarray(nz.astype(np.float32)).resize((HR, HR))); X = X.astype(np.float32); a = a.astype(np.float32)
    j = 4 * X[..., 1] * X[..., 2] + 4 * X[..., 2] * X[..., 3]; col = SKIN * (1 - .16 * X[..., 1:2] * [-.2, .8, .9]) * (1 - .15 * np.clip(j, 0, 1)[..., None] * [.6, 1, 1.1]) * (.50 + .50 * a[..., None] ** .8 * [1, 1, 1]) * (1 + .07 * nz[..., None]); col[c == 0] = SKIN * .75
    _h.update(H=H, use=use, lab=lab, isl=isl, uv=b, img=np.clip(col, 0, 1) * 255, ao=np.clip(a, 0, 1) * 255)
    if KEEP: pickle.dump((key, dict(_h)), open(KEEP, 'wb'))
    return _h
def shelf(sizes, w, h, gap=5):
    """상자들을 줄줄이 놓는다. 들어갈 때까지 줄인다 -> (배율, 자리)"""
    k = 1.
    while True:
        o, x, y, r, ok = {}, 0, 0, 0, True
        for i in sorted(range(len(sizes)), key=lambda i: -sizes[i][1]):
            a, b = sizes[i][0] * k, sizes[i][1] * k
            if x + a > w: x, y, r = 0, y + r + gap, 0
            if a > w or y + b > h: ok = False; break
            o[i] = (x, y, a, b); x += a + gap; r = max(r, b)
        if ok: return k, o
        k *= .97
def throat(who):
    """목깃 안쪽에 보이는 앞가슴: 몸 겉면을 따라 휜 작은 판(7x5)"""
    p = people.get('man_' + who); K = p.rig.height / 1.68; body = np.unique(mh.faces('body')); P = p.v[body]; f = P[P[:, 2] > -.02 * K]; t = cKDTree(f[:, :2]); xs, ys = np.linspace(-.082, .082, 7) * K, np.array([1.462, 1.435, 1.405, 1.370, 1.330]) * K; V = []
    for j, y in enumerate(ys):
        for x in xs * (.74 if j == 0 else .9 if j == 1 else 1): d, i = t.query((x, y), k=6); z = f[i, 2]; w = np.where(z > z.max() - .02, 1 / (d + .003), 0); V.append([x, y, (z * w).sum() / w.sum() - (.004 if j < 2 else .007) * K])
    V = np.array(V); T = np.array([[a, a + 7, a + 8] for j in range(4) for a in range(j * 7, j * 7 + 6)] + [[a, a + 8, a + 1] for j in range(4) for a in range(j * 7, j * 7 + 6)]); from raster import normals; n = normals(V, T)
    if n[:, 2].mean() < 0: T = T[:, ::-1]; n = -n
    d, i = cKDTree(P).query(V, k=4); W = p.W[body][i].mean(1); return V, T, n, W / W.sum(1, keepdims=True), np.stack([np.tile(np.linspace(.04, .96, 7), 5), np.repeat(np.linspace(.04, .96, 5), 7)], 1)
_g = np.random.default_rng(7).uniform(-1, 1, (24, 24, 24)).astype(np.float32)
def n3(*p): c = [np.asarray(a, np.float32) % 23. for a in p]; f = [np.floor(a) for a in c]; c = [i + (a - i) ** 2 * (3 - 2 * (a - i)) for a, i in zip(c, f)]; return map_coordinates(_g, [a.ravel() for a in c], order=1, mode='wrap').reshape(c[0].shape)
BELT = 1.012      # 허리띠 가운데 높이(키 1.68m 기준)
def swell(v, W, k, b, side=.010):
    """허리띠 위로 살짝 부푼 웃옷과 그 아래로 퍼지는 자락: 밖으로 미는 거리(m)와 기울기(높이, 둘레)"""
    ARM = [i for i, x in enumerate(NAMES) if x.startswith(('upperarm', 'lowerarm', 'hand', 'clav')) or x[:-6].endswith(tuple(FING))]
    tor = 1 - np.clip((W[:, ARM].sum(1) - .05) / .3, 0, 1); th = np.arctan2(v[:, 0], v[:, 2] - .025 * k); y = v[:, 1] / k; s = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
    f = lambda y, t: side * np.abs(np.sin(t)) ** 1.5 * np.exp(-((y - 1.085) / .062) ** 2) + b * (.0075 * np.exp(-((y - 1.083) / .030) ** 2) * (1 + .5 * np.cos(7 * t + 1)) + .0065 * s((.975 - y) / .10) * (1 + .75 * np.cos(9 * t + .6)))
    return f(y, th) * tor * k, (f(y + .004, th) - f(y - .004, th)) / .008 * tor, (f(y, th + .02) - f(y, th - .02)) / .04 / .145 * tor, th
def hull(m, W, k, y0, y1, a):
    """허리띠 없는 옷: 가슴(y0)에서 밑단(y1)까지 곧게 떨어지도록 잘록한 데를 밖으로 민다 -> 둘레 방향마다 두 높이의 반지름을 재는 함수"""
    v = m['v']; n = 24; ARM = [i for i, x in enumerate(NAMES) if x.startswith(('upperarm', 'lowerarm', 'hand', 'clav')) or x[:-6].endswith(tuple(FING))]; tor = 1 - np.clip((W[:, ARM].sum(1) - .05) / .3, 0, 1); th = np.arctan2(v[:, 0], v[:, 2] - .025 * k); r = np.hypot(v[:, 0], v[:, 2] - .025 * k); y = v[:, 1] / k
    def ring(h):
        o = np.zeros(n)
        for i in range(n): d = np.abs((th - (i / n * 2 * np.pi - np.pi) + np.pi) % (2 * np.pi) - np.pi); q = (np.abs(y - h) < .05) & (d < .30) & (tor > .5); o[i] = np.percentile(r[q], 85) if q.sum() > 1 else np.nan
        i = np.arange(n); g = ~np.isnan(o); return np.interp(i, i[g], o[g], period=n)
    a0, a1 = ring(y0), ring(y1); at = lambda A, t: np.interp((t + np.pi) / (2 * np.pi) * n, np.arange(n), A, period=n)
    def f(v, W, n_):
        th = np.arctan2(v[:, 0], v[:, 2] - .025 * k); r = np.hypot(v[:, 0], v[:, 2] - .025 * k); y = v[:, 1] / k; tor = 1 - np.clip((W[:, ARM].sum(1) - .05) / .3, 0, 1); t = np.clip((y0 - y) / (y0 - y1), 0, 1); w = np.clip((y0 + .02 - y) / .05, 0, 1) * np.clip((y - y1 + .02) / .05, 0, 1); want = at(a0, th) * (1 - t) + at(a1, th) * t; d = np.maximum(want - r, 0) * a * w * tor; u = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); c = np.clip(d / .03, 0, 1)[:, None] * .7; s = np.sign((n_ * u).sum(1, keepdims=True)); q = n_ * (1 - c) + s * u * c; return v + u * d[:, None], q / np.linalg.norm(q, axis=1, keepdims=True)
    return f
def soft(a, w, s):
    """옷이 있는 자리(w)만 섞는 흐리기. 넓은 흐리기는 작게 줄여서 한다(셈과 메모리를 아낀다)"""
    f = max(1, int(s / 3.5)); H, W = a.shape; z = (max(8, W // f), max(8, H // f)); dn = lambda x: x if f == 1 else np.asarray(Image.fromarray(x.astype(np.float32)).resize(z, Image.BOX)); n, d = gaussian_filter(dn(a * w), s / f), gaussian_filter(dn(w), s / f); o = n / np.maximum(d, 1e-3); return o if f == 1 else np.asarray(Image.fromarray(o).resize((W, H), Image.BILINEAR))
def iron(p, c, ao, w, k, keep, wash):
    """다림질: 위장 무늬나 때처럼 보이던 1~6cm 의 둥근 물결(기울기 p)과 그 색(c)·그늘(ao)을 줄인다. 가는 주름·솔기·주머니와 큰 그늘은 그대로. k = 1m 의 그림 점 수, keep·wash = 남기는 비율"""
    f = np.float32; m = w > 0
    for i in range(2): x = p[..., i]; p[..., i] = (x - f(1 - keep) * (soft(x, w, .0085 * k) - soft(x, w, .060 * k))) * w
    for i in range(4): x = c[..., i] if i < 3 else ao; l = np.log(np.maximum(x, 6.)); l = np.minimum(np.exp(l - f(1 - wash) * (soft(l, w, .0060 * k) - soft(l, w, .075 * k))), 255); x[m] = l[m]
    return p, c, ao
def rid(u, w=.85): return np.exp(-((((u + np.pi) % (2 * np.pi)) - np.pi) / w) ** 2)
def seg(P, a, b): d = b - a; L = np.linalg.norm(d); u = d / L; t = (P - a) @ u; q = P - a - t[:, None] * u; return t, q, np.linalg.norm(q, axis=1) + np.maximum(-t, 0) + np.maximum(t - L, 0), u, L
def folds(o, p, q, b, amp):
    """옷 그림에 더하는 주름의 높이(m)를 기울기로 바꾼 것 -> (gx, gy, 그늘, 1m 의 그림 점 수, 덮인 자리). 주름은 당겨지는 곳에서 한 방향으로 흐르는 선이다: 오금, 무릎 아래, 허벅지, 사타구니, 발목, 팔꿈치, 겨드랑이, 허리띠"""
    m = o.mesh('near', p); a = np.abs(np.cross(*(lambda u: (u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]))(np.c_[m['uv'], np.zeros(len(m['uv']))][m['tri']]))[:, 2]); v3 = m['v'][m['tri']]; A = np.linalg.norm(np.cross(v3[:, 1] - v3[:, 0], v3[:, 2] - v3[:, 0]), axis=1); k = np.sqrt(np.median((a / np.maximum(A, 1e-9))[A > 1e-6])) * q
    ARM = [i for i, x in enumerate(NAMES) if x.startswith(('upperarm', 'lowerarm', 'hand')) or x[:-6].endswith(tuple(FING))]
    X, c = bake.fill(q, m['uv'][m['tri']], np.c_[m['v'], m['W'][:, ARM].sum(1)][m['tri']].astype(np.float32)); f4 = np.float32; K0 = np.where(c.ravel() > 0)[0]; x, y, z, arm = (X[..., i].ravel()[K0].astype(f4) for i in range(4)); del X; h = np.zeros_like(x); sh = np.ones_like(x); ax = np.abs(x); ss = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); gs = lambda v, r: np.exp(-(v / r) ** 2); pi2 = 2 * np.pi
    n1, n2 = n3(x * 6 + 5, y * 6, z * 6 + 9), n3(x * 14 + 3, y * 9 + 7, z * 14); gate = np.clip(.65 + .8 * n1, .15, 1.2)
    if p == 'jacket':
        th = np.arctan2(x, z - .025); tor = 1 - np.clip((arm - .1) / .3, 0, 1)
        if b:
            e = lambda d, r: np.exp(-np.clip(d, 0, 9) / r) * np.clip(d / .010, 0, 1); up, dn = e(y - 1.037, .050) * np.clip(.65 + n1, .1, 1.3), e(.987 - y, .085) * np.clip(.65 - n1, .1, 1.3); r1, r2 = np.abs(np.cos((24 * th + 3 * n2) / 2)) ** .7, np.abs(np.cos((19 * th + 2.4 * n2 + 2) / 2)) ** .7
            h += tor * b * (.0034 * up * r1 + .0030 * dn * r2); sh *= 1 - tor * b * (.22 * gs(np.abs(y - BELT) - .028, .012) + .14 * up * (1 - r1) + .13 * dn * (1 - r2))
        d, g = np.hypot(ax - .160, y - 1.265), np.arctan2(y - 1.265, .160 - ax); h += amp * tor * .0026 * gs(d - .050, .040) * rid(g * pi2 / .34 + 1.5 * n1) * gate      # 겨드랑이에서 가슴과 등으로
        P = np.stack([ax, y, z], 1); p0, p1, p2 = (np.array(v) for v in ((.199, 1.355, .011), (.387, 1.142, .010), (.515, 1.021, .190))); t1, q1, d1, u1, L1 = seg(P, p0, p1); t2, q2, d2, u2, L2 = seg(P, p1, p2); fl = u2 - u1 * (u2 @ u1); fl /= np.linalg.norm(fl); on = np.clip((arm - .3) / .4, 0, 1); lo = d2 < d1; t = np.where(lo, L1 + t2, t1); qq = np.where(lo[:, None], q2, q1); r = np.linalg.norm(qq, axis=1) + 1e-6; inn = (qq @ fl) / r; sd = qq @ np.cross(u1, fl) / r
        h += amp * on * (.0030 * np.clip(inn * 1.3 + .1, 0, 1) * gs(t - L1, .048) * rid(pi2 * (t + .004 * n2) / .021) + .0022 * np.clip(.5 - inn, 0, 1) * gs(t - L1 - .045, .035) * rid(pi2 * (t - .020 * inn) / .030) + .0024 * ss(t, .03, .10) * (1 - ss(t, L1 - .10, L1 - .03)) * rid(pi2 * (t + .034 * sd - .012 * inn + .006 * n1) / .050) * gate + .0026 * ss(t, L1 + .12, L1 + L2 * .92) * rid(pi2 * (t + .010 * sd + .008 * n2) / .029))
    if p == 'trousers':
        xa, za = np.interp(y, [.092, .499, .92], [.184, .141, .104]), np.interp(y, [.092, .499, .92], [.007, .02, -.014]); ph = np.arctan2(ax - xa, z - za); cp, sp = np.cos(ph), np.sin(ph); F, B = np.clip(cp * 1.3 + .1, 0, 1), np.clip(-cp * 1.3 + .15, 0, 1); y0 = m['v'][:, 1].min() + .006
        h += amp * (.0032 * B * gs(y - .497, .046) * rid(pi2 * (y - .010 * cp * cp + .004 * n2) / .021)      # 오금
            + .0028 * F * gs(y - .438, .036) * rid(pi2 * (y - .032 * (1 - cp)) / .029) + .0021 * F * gs(y - .560, .032) * rid(pi2 * (y + .030 * (1 - cp)) / .031)      # 무릎 아래와 위
            + .0034 * np.clip(F + .6 * np.clip(sp, 0, 1), 0, 1) * gs(y - .690, .075) * rid(pi2 * (y - .066 * sp + .010 * n1) / .054) * gate + .0028 * B * gs(y - .680, .080) * rid(pi2 * (y + .050 * sp + .010 * n1) / .052) * gate)      # 허벅지: 바깥 골반에서 안쪽 무릎으로
        d, g = np.hypot(ax * .8, y - .790), np.arctan2(y - .790, ax + .006); h += amp * .0036 * gs(d - .062, .040) * rid(g * pi2 / .36 + n1) * (.4 + .6 * np.abs(cp))      # 사타구니에서 부챗살로
        h += amp * .0036 * np.exp(-np.clip(y - y0, 0, 9) / .060) * ss(y, y0, y0 + .012) * rid(pi2 * (y + .008 * np.cos(ph + 2 * n1) + .007 * n2) / .027)      # 발목에 쌓인 주름
    w = n3(x * 7, y * 7, z * 7 + 4) * .22; a1 = n3(x * 12 + w * 9, y * 27 + w * 14, z * 12 + 3); h += np.clip(.5 + .9 * n3(x * 5 + 2, y * 6, z * 5 + 8), .12, 1) * .0009 * (1 - np.abs(a1)) ** 5; H = np.zeros(q * q, f4); H[K0] = h; O = np.ones(q * q, f4); O[K0] = sh; w = (c > 0).astype(f4); H = gaussian_filter(H.reshape(q, q), .9); gy, gx = np.gradient(H * f4(k)); e = gaussian_filter(w, 1.2) > .97; gx[~e] = gy[~e] = 0; return gx, gy, O.reshape(q, q), k, w
def crisp(c, n, m, a):
    """주름 그림에서 등줄기와 골을 찾아 색에 옮긴다: 솔기·주머니·주름이 흐린 날과 먼 거리에서도 읽힌다"""
    e = gaussian_filter(m.astype(float), 1.2) > .97; nx, ny = [np.where(m, n[..., i] / 127.5 - 1, 0) for i in (0, 1)]; d = np.gradient(nx, axis=1) - np.gradient(ny, axis=0); d[~e] = 0; s1, s2 = gaussian_filter(d, .7), gaussian_filter(d, 2.0); v = 2.1 * s1 + 1.2 * s2; f = 1 + a * (.13 * np.clip(v, 0, 1) - .30 * np.clip(-v, 0, .9)); return c * f[..., None]
def hood(m, w):
    """등에 얹힌 모자: 겉쪽은 가슴 등뼈만 따르게 한다. 목을 따르면 조준하느라 목을 굽힐 때 등에서 7cm 까지 들린다. 목에 닿는 안쪽 깃만 목을 따른다"""
    # 뒤쪽 점에만 건다: 옆과 앞깃은 목을 따라야 목과 깃 사이가 벌어지지 않는다
    r = people.get('man_' + w).rig; k = r.height / 1.68; a, b = IDX['neck_01'], IDX['spine_03']; W = m['W'].copy(); c = r.P[a]; x = r.P[IDX['head']] - c + np.array([0, .02, 0]); x = x / np.linalg.norm(x)
    q = m['v'] - c; q = q - np.outer(q @ x, x); f = np.clip((np.linalg.norm(q, axis=1) / k - .082) / .030, 0, 1) * np.clip((-q[:, 2] / k - .035) / .045, 0, 1) * ((W[:, a] + W[:, b] > .95) & (W[:, a] > .01)); W[:, b] += W[:, a] * f; W[:, a] *= 1 - f; return W
def lining(m, w, n=18):
    """목과 파카 모자 사이를 메우는 안감 고리(없으면 넓은 깃 옆으로 뒤 배경이 비친다). 색은 모자 안쪽의 색을 그대로 쓴다. 점, 법선, 색 자리를 빌릴 옷의 점, 무게, 면"""
    p = people.get('man_' + w); g = p.rig; k = g.height / 1.68; a, b = IDX['neck_01'], IDX['spine_03']; c = g.P[a]; x = g.P[IDX['head']] - c + np.array([0, .02, 0]); x = x / np.linalg.norm(x); u = np.cross(x, [1., 0, 0]); u = -u / np.linalg.norm(u); u = u if u[2] > 0 else -u; e = np.cross(u, x)
    def polar(P): q = P - c; h = q @ x; return np.arctan2(q @ e, q @ u), np.hypot(q @ e, q @ u), h
    W = m['W']; H = np.where((W[:, a] + W[:, b] > .95) & (W[:, a] > .3))[0]; th, ra, hh = polar(m['v'][H]); S = p.v[np.unique(mh.faces('body'))]; ts, rs, hs = polar(S); V, N, src, UP = [[], [], []], [[], [], []], [], []      # 법선은 옆을 본다: 눈이 쌓이지 않고 그늘져 보인다
    gap = lambda q, t: np.abs((q - t + np.pi) % (2 * np.pi) - np.pi)
    for t in np.linspace(0, 2 * np.pi, n, endpoint=False):
        i = np.where(gap(th, t) < .30)[0]; i = i[np.argmin(ra[i])]; d = u * np.cos(t) + e * np.sin(t); y = hh[i]; near = (gap(ts, t) < .30) & (np.abs(hs - y) < .014 * k) & (rs < ra[i] + .01 * k); rin = (rs[near].max() if near.any() else ra[i] - .015 * k) - .004 * k; src.append(H[i])
        for j, (R_, y_) in enumerate(((min(rin, ra[i] - .004 * k), y + .006 * k), (ra[i] + .004 * k, y - .012 * k), (ra[i] + (.006 + .022 * (.5 - .5 * np.cos(t))) * k, y - .050 * k))): V[j].append(c + x * y_ + d * R_); N[j].append(d * .98 - x * .2); UP.append(x)
    F = np.array([[q, (q + 1) % n + 0, 0] for q in range(n)]); T = np.concatenate([np.stack([F[:, 0] + n * j, F[:, 0] + n * (j + 1), F[:, 1] + n * (j + 1)], 1) for j in (0, 1)] + [np.stack([F[:, 0] + n * j, F[:, 1] + n * (j + 1), F[:, 1] + n * j], 1) for j in (0, 1)]); V, N = np.concatenate(V), np.concatenate(N)
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); bad = fn @ UP[0] < 0; T[bad] = T[bad][:, ::-1]; Q_ = np.zeros((n * 3, W.shape[1]))
    for j, w_ in enumerate((.6, .45, .2)): Q_[n * j:n * (j + 1), a] = w_; Q_[n * j:n * (j + 1), b] = 1 - w_
    return V, N, np.tile(src, 3), Q_, T
def build(name):
    L = LOOKS[name]; o = dress.load(L['outfit'], 'man_kr'); h = handset(); H = h['H']; R, src = {}, {}
    PT = {'skirt': 'trousers'}; b0, cr = L.get('belt', 0), L.get('crisp', 0)      # 치마는 바지 자리에 놓는다
    for p in o.parts: uv = np.concatenate([o.mesh(l, p)['uv'] for l in LV]); src[p] = np.r_[np.maximum(uv.min(0) - .005, 0), np.minimum(uv.max(0) + .005, 1)]
    im = lambda f, m: np.asarray(Image.open(f).convert(m), np.float32); TS = {p: Image.open(o.tex[p]['c']).size for p in o.parts}; sz = {PT.get(p, p): ((src[p][2] - src[p][0]) * TS[p][0], (src[p][3] - src[p][1]) * TS[p][1]) for p in o.parts}      # 그림은 쓸 때 한 부품씩만 읽는다(메모리)
    s = min((S - 4) / (sz['jacket'][1] + sz['trousers'][1]), .66); R['jacket'] = (0, 0, sz['jacket'][0] * s, sz['jacket'][1] * s); R['trousers'] = (0, R['jacket'][3] + 4, sz['trousers'][0] * s, sz['trousers'][1] * s); x = max(R['jacket'][2], R['trousers'][2]) + 6; w = S - x - 1; k = min(w / sz['boots'][0], 480 / sz['boots'][1]); R['boots'] = (x, 0, sz['boots'][0] * k, sz['boots'][1] * k); y = R['boots'][3] + 6; R['throat'] = (x, y, w, 64); y += 70; hx, hy = x, y
    R = {a: tuple(int(round(v)) for v in b) for a, b in R.items()}; box = [np.r_[h['uv'][i].min(0) - .003, h['uv'][i].max(0) + .003] for i in h['isl']]; k, at = shelf([((b[2] - b[0]) * HR * 2, (b[3] - b[1]) * HR * 2) for b in box], w, S - hy - 2)
    C = np.zeros((S, S, 3), np.float32); C[:] = im(o.tex['jacket']['c'], 'RGB')[TS['jacket'][1] // 2].mean(0); N = np.tile(np.array([128., 128., 255.], np.float32), (S, S, 1)); O = np.full((S, S, 3), 255., np.float32); O[..., 1] *= .95; ID = dict(jacket=255., trousers=170., boots=85.)
    rs = lambda a, m, b, w, h: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), m).resize((w, h), Image.LANCZOS, box=b), float)
    def put(M, a, x, y): e = M[y:y + a.shape[0], x:x + a.shape[1]]; e[:] = a[:e.shape[0], :e.shape[1]]
    for p in o.parts:
        (x, y, w_, h_), (u0, v0, u1, v1) = R[PT.get(p, p)], src[p]; c, n, ao = im(o.tex[p]['c'], 'RGB').copy(), im(o.tex[p]['n'], 'RGB'), im(o.tex[p]['ao'], 'L').copy(); q = c.shape[0]
        if p != 'boots' and cr:
            gx, gy, sh, k_, w = folds(o, p, q, b0, 0. if p == 'skirt' else L.get('flow', 1.)); f4 = np.float32; n = n / f4(127.5) - 1; d = n[..., :2] / np.maximum(n[..., 2:], .25); del n
            if p != 'skirt': d, c, ao = iron(d, c, ao, w, k_, *L.get('iron', {}).get(p, (.45, .14) if p == 'jacket' else (.40, .15)))
            d[..., 0] -= gx; d[..., 1] += gy; n = np.concatenate([d, np.ones_like(d[..., :1])], -1); n /= np.sqrt((n * n).sum(-1, keepdims=True)); n = (n * f4(.5) + f4(.5)) * 255; del gx, gy, d; ao = ao * sh.astype(f4)
        b = (u0 * q, (1 - v1) * q, u1 * q, (1 - v0) * q); c, n, ao = rs(c, 'RGB', b, w_, h_), rs(n, 'RGB', b, w_, h_), rs(ao, 'L', b, w_, h_)
        if cr: c = crisp(c, n, ao > 0, cr * (1 if p == 'jacket' else .6))
        c = c * np.array(L['tint'].get(p, (1, 1, 1))); put(C, c * (1 - .20 * (1 - ao[..., None] / 255.)), x, y); put(N, n, x, y); put(O, np.stack([ao, np.full_like(ao, 255 * o.info['rough'][p]) * (1 - .12 * (p == 'boots') * (ao / 255.)), np.full_like(ao, ID[PT.get(p, p)])], -1), x, y)
    x, y, w_, h_ = R['throat']; g = np.linspace(0, 1, h_)[:, None, None]; sk, un = SKIN * .93 * 255, np.array(L['under']) * 255; e = np.clip((g - .50 - .10 * np.cos(np.linspace(-1.6, 1.6, w_))[None, :, None]) / .05, 0, 1); th = (sk * (1 - e) + un * e) * (1 - .55 * np.clip((g - .55) / .45, 0, 1)); put(C, np.broadcast_to(th, (h_, w_, 3)), x, y); put(O, np.broadcast_to(np.array([228., 215., 0.]), (h_, w_, 3)), x, y); O[int(hy) - 2:, max(0, int(hx) - 3):, 2] = 0
    for i, (a, b, w_, h_) in at.items():
        x, y, w_, h_ = int(hx + a), int(hy + b), max(4, int(w_)), max(4, int(h_)); u = box[i]; q = (u[0] * HR, (1 - u[3]) * HR, u[2] * HR, (1 - u[1]) * HR); put(C, rs(h['img'], 'RGB', q, w_, h_), x, y); put(O, np.stack([rs(h['ao'], 'L', q, w_, h_), np.full((h_, w_), 150.), np.zeros((h_, w_))], -1), x, y); at[i] = (x, y, w_, h_)
    sv = lambda a, f, q: Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(f'{OUT}/{f}.tmp.webp', quality=q, method=5) or os.replace(f'{OUT}/{f}.tmp.webp', f'{OUT}/{f}.webp'); sv(C, name + '_c', 86); sv(N, name + '_n', 88); Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f'{OUT}/{name}_o.tmp.webp', quality=84, method=5); os.replace(f'{OUT}/{name}_o.tmp.webp', f'{OUT}/{name}_o.webp')
    HU = {}
    for p in L.get('hull', {}):
        for w in L['who']: m = dress.load(L['outfit'], 'man_' + w).mesh('near', p); HU[w, p] = hull(m, m['W'], people.get('man_' + w).rig.height / 1.68, *L['hull'][p])
    def puff(m, w, p):      # 허리띠 위아래로 옷을 살짝 부풀린다(세 단계가 같은 식이라 바뀔 때 튀지 않는다)
        if p in L.get('hull', {}): return HU[w, p](m['v'], m['W'], m['n'])
        if p == 'jacket' and L.get('loose'): y = m['v'][:, 1] / people.get('man_' + w).rig.height * 1.68; return m['v'] + m['n'] * (L['loose'] * np.clip((y - 1.16) / .08, 0, 1) * np.clip((.30 - np.abs(m['v'][:, 0])) / .08, 0, 1))[:, None], m['n']      # 몸에 붙는 저고리: 목 부품의 어깨 살이 비치지 않게
        if p != 'jacket' or not cr: return m['v'], m['n']
        k = people.get('man_' + w).rig.height / 1.68; d, gy, gt, th = swell(m['v'], m['W'], k, b0, L.get('side', .016)); r = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); t = np.stack([np.cos(th), 0 * th, -np.sin(th)], 1); s = np.sign((m['n'] * r).sum(1, keepdims=True)); n = m['n'] - s * (gy[:, None] * [0, 1, 0] + gt[:, None] * t); return m['v'] + r * d[:, None], n / np.linalg.norm(n, axis=1, keepdims=True)
    def tuv(uv, r, b): x, y, w, h_ = r; return np.stack([(x + (uv[:, 0] - b[0]) / (b[2] - b[0]) * w) / S, (y + (b[3] - uv[:, 1]) / (b[3] - b[1]) * h_) / S], 1)
    K = Pack(dict(kind='body', name=name, lod={}, who=list(L['who']), quant=Q, scale={w: round(people.get('man_' + w).scale, 5) for w in L['who']}, rects=R, hand=[round(hx / S, 4), round(hy / S, 4), 1.01, 1.01])); tot = []; W0 = L['who'][0]; TH = {w: throat(w) for w in L['who']}; OF = {w: o if w == 'kr' else dress.load(L['outfit'], 'man_' + w) for w in L['who']}; X = Pack(dict(kind='body_more', name=name))
    for l in LV:
        V, NN, U, J, Wt, T_, base = {w: [] for w in L['who']}, {w: [] for w in L['who']}, [], [], [], [], 0
        def add(pos, nor, uv, W, tri):
            nonlocal base
            for w in L['who']: V[w].append(pos[w]); NN[w].append(nor[w])
            U.append(uv); j = np.argsort(-W, 1)[:, :4]; J.append(j); Wt.append(np.take_along_axis(W, j, 1)); T_.append(tri + base); base += len(uv)
        for p in o.parts:
            M = {w: OF[w].mesh(l, p) for w in L['who']}
            m = M[W0]; add({w: puff(M[w], w, p)[0] for w in M}, {w: puff(M[w], w, p)[1] for w in M}, tuv(m['uv'], R[PT.get(p, p)], src[p]), hood(m, W0) if p == 'jacket' and L.get('hood') else m['W'], m['tri'])
        if L.get('hood') and l != 'far': j_ = {w: OF[w].mesh('near', 'jacket') for w in L['who']}; ln = {w: lining(j_[w], w) for w in L['who']}; z = ln[W0]; add({w: ln[w][0] for w in ln}, {w: ln[w][1] for w in ln}, tuv(j_[W0]['uv'], R['jacket'], src['jacket'])[z[2]], z[3], z[4])
        if l != 'far': t = TH[W0]; x, y, w_, h_ = R['throat']; add({w: TH[w][0] for w in TH}, {w: TH[w][2] for w in TH}, np.stack([(x + t[4][:, 0] * w_) / S, (y + t[4][:, 1] * h_) / S], 1), t[3], t[1])
        if 'skirt' in o.parts:      # 치마 밑의 종아리: 살 색 한 점만 쓴다
            q = {w: OF[w].skin(l, ('body', 'feet')) for w in L['who']}; m = q[W0]; t = m['tri'][(m['v'][m['tri']][:, :, 1] < .46).all(1)]; u, t = np.unique(t, return_inverse=True); x, y, w_, h_ = R['throat']
            if len(u): add({w: q[w]['v'][u] for w in q}, {w: q[w]['n'][u] for w in q}, np.tile([(x + w_ * .5) / S, (y + h_ * .12) / S], (len(u), 1)), m['W'][u], t.reshape(-1, 3))
        m = H[l]; li = h['lab'][h['use'][l]]; uv = np.zeros((len(m['v']), 2))
        for i in at: k = li == i; uv[k] = tuv(m['uv'][k], at[i], box[i])
        HW = {w: OF[w].skin(l, ('hands',)) for w in L['who']}; assert all(len(HW[w]['v']) == len(m['v']) for w in HW); add({w: HW[w]['v'] for w in HW}, {w: HW[w]['n'] for w in HW}, uv, m['W'], m['tri'])
        W4 = np.concatenate(Wt); W4 = np.round(W4 / W4.sum(1, keepdims=True) * 255); W4[:, 0] += 255 - W4.sum(1); J4 = np.where(W4 > 0, np.concatenate(J), 0); tri = np.concatenate(T_)
        for w in L['who']: Z = K if w == W0 else X; Z.add(f'{l}_p_{w}', np.round(np.concatenate(V[w]) / Q).astype(np.int16)); Z.add(f'{l}_n_{w}', np.round(np.concatenate(NN[w]) * 127).astype(np.int8))
        K.add(f'{l}_uv', np.round(np.clip(np.concatenate(U), 0, 1) * 65535).astype(np.uint16)); K.add(f'{l}_j', J4.astype(np.uint8)); K.add(f'{l}_w', W4.astype(np.uint8)); K.add(f'{l}_i', tri.astype(np.uint16).ravel()); K.m['lod'][l] = [len(W4), len(tri)]; tot.append(len(tri))
    s = K.save(f'{OUT}/{name}.json'); sx = X.save(f'{OUT}/{name}_x.json') if len(L['who']) > 1 else 0; print(name, '삼각형', tot, s // 1024, '+', sx // 1024, 'KB  그림', [os.path.getsize(f'{OUT}/{name}_{k}.webp') // 1024 for k in 'cno'], 'KB  손 조각', len(at))
if __name__ == '__main__':
    for n in sys.argv[1:] or LOOKS: build(n)
