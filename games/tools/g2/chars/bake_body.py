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
import people, dress, bake, mh, strokes, collars, civil
from raster import normals
from raster import tri_of
from rig import *
from pack import Pack
OUT = os.environ.get('CHARS_OUT') or GAMES + '/g2/assets/chars/body'; LV = ('near', 'mid', 'far'); S = 1024; HR = 1024; Q = 2.0 / 32767
MEN = ('kr', 'eu', 'af', 'tr', 'sea'); SKIN = np.array([.700, .520, .405])
# 이름: 옷 틀, 몸 모양, 색 바꾸기(부품 -> 곱하는 값), 목 안쪽에 보이는 속옷 색, belt = 허리띠에 눌린 주름의 세기, crisp = 솔기와 주름 골을 색으로 또렷하게 하는 정도, flow = 흐르는 주름의 세기, iron = 부품마다 (둥근 물결, 얼룩)을 남기는 비율
LOOKS = {
 'nk': dict(cuff=0.22, collar='shut', legs=dict(taper=.03, fill=.03), outfit='tunic', who=('kr',), tint={}, under=(.72, .70, .62), belt=1., crisp=1.),
 'field': dict(cuff=0.20, collar='open', legs={}, outfit='field', who=MEN, tint={}, under=(.34, .35, .24), belt=1., crisp=1.),
 'm43': dict(cuff=0.18, collar='wide', legs={}, outfit='m43', who=MEN, tint={}, under=(.34, .35, .24), belt=.9, crisp=1.),
 'summer': dict(cuff=0.20, collar='open', legs=dict(taper=.05), outfit='summer', who=('kr',), tint={}, under=(.70, .68, .60), belt=.9, crisp=1.),
 'student': dict(cuff=0.12, legs=dict(taper=.04), outfit='student', who=('kr',), tint={}, under=(.80, .80, .78), belt=.8, crisp=.8),
 'hanbok': dict(rib=1, inset=.022, outfit='hanbok', who=('kr', 'em', 'child'), tint={}, under=(.78, .76, .70), belt=0., crisp=.6, side=0., hull=dict(jacket=(1.25, .95, .9)), flow=1.05, iron=dict(jacket=(.32, .10), trousers=(.28, .10))),
 'chima': dict(rib=1, outfit='chima', who=('woman', 'ew', 'child'), tint={}, under=(.80, .79, .75), belt=0., crisp=.6, side=0., hull=dict(skirt=(1.17, .74, 1.)), loose=.010),
 'pva': dict(cuff=0.14, quilt=dict(jacket=((.068, .855, .170, .968), (.260, .855, .360, .968), (.232, .61, .256, .90))), new=dict(jacket=dict(amp=.55, strokes=.25, dark=.28, net=dict(fine=0.)), trousers=dict(amp=.55, strokes=.25, dark=.28, net=dict(fine=0.))), collar='pad', legs=dict(taper=.08), outfit='quilted', who=('kr',), tint={}, under=(.30, .31, .33), belt=.6, crisp=.7, flow=.7, iron=dict(jacket=(.95, .5), trousers=(.9, .5))),
 'parka': dict(cuff=0.14, legs={}, outfit='parka', hood=1, who=MEN, tint={}, under=(.33, .33, .23), belt=.9, crisp=1.),
}
# 남자가 아닌 몸 모양(제 뼈대를 쓴다). 그림과 무게는 같은 옷의 남자 것과 함께 쓴다. 점은 키 1.68m 로 늘린 뒤 뼈마디마다 남자 뼈대의 자리로 옮겨 적는다(bind) -> 부품(머리·모자·지게)과 같은 틀에서 움직인다
ALT = dict(woman='woman_kr', em='elder_man_kr', ew='elder_woman_kr', child='child_kr')
def PN(w): return ALT.get(w) or 'man_' + w
def bind(v, J, W, w):
    """v(n,3) 를 사람 w 의 쉬는 자세에서 남자 뼈대의 쉬는 자세로 옮긴다: v' = v*k - 합 무게*(그 사람의 마디 - 남자의 마디)"""
    if w in MEN: return v
    g, m = people.get(PN(w)).rig, people.get('man_kr').rig; k = 1.68 / g.height; D = np.zeros((NBX, 3)); D[:len(g.P)] = g.P * k - m.P
    for n, i in HELP.items(): D[i] = D[IDX[n]]
    D[SWAY] = D[IDX['pelvis']]
    return v * k - np.einsum('nk,nkj->nj', W / W.sum(1, keepdims=True), D[J])
_h = {}; KEEP = os.environ.get('CHARS_CACHE')      # 손 그림을 적어 두는 파일(제 손으로 구운 것만 읽는다)
def fingers(p, n, uv, tri, q, shape):
    """손의 잔모습: 손톱(뿌리·끝의 때), 마디 주름, 손등의 힘줄과 핏줄, 손바닥 금, 묻은 때 -> (색 곱수, 높이 m, 1m 의 그림 점 수)"""
    vn, ss, gs, st, rg = strokes.vn, strokes.ss, strokes.gs, strokes.st, strokes.rg; X, c = bake.fill(q, uv, np.c_[p.v, n][tri].astype(np.float32)); K0 = np.where(c.ravel() > 0)[0]; X = X.reshape(-1, 6)[K0]; P, N = X[:, :3].astype(float), unit(X[:, 3:].astype(float)); used = np.unique(tri); W = p.W; _, i = cKDTree(p.v[used]).query(P); wi = W[used][i]; o = np.ones((len(P), 3)); h = np.zeros(len(P)); J = p.rig.P
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; a = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; t3 = p.v[tri]; A = np.linalg.norm(np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]), axis=1) / 2; k = np.sqrt(np.median((a / np.maximum(A, 1e-12))[A > 1e-9])) * q
    def tint(w, m): w = np.clip(w, 0, 1)[:, None]; o[:] = o * (1 - w + w * np.asarray(m))
    n1, n2, n3_ = vn(P * 55 + 3, 1), vn(P * 170 + 9, 2), vn(P * 420, 3); tint(np.ones(len(P)), 1 + .0 * SKIN); o *= (1 + .05 * n1 + .05 * n2 + .04 * n3_)[:, None]
    for sd in 'lr':
        D = []; hand = J[IDX['hand_' + sd]]
        for fg in ('thumb', 'index', 'middle', 'ring', 'pinky'):
            j1, j2, j3 = (J[IDX[f'{fg}_0{q_}_{sd}']] for q_ in (1, 2, 3)); d12, d3 = unit(j2 - j1), unit(j3 - j2); ax = np.cross(d12, d3); w3, w2, w1 = (wi[:, IDX[f'{fg}_0{q_}_{sd}']] for q_ in (3, 2, 1)); vw = p.W[:, IDX[f'{fg}_03_{sd}']]; tip = ((p.v[vw > .6] - j3) @ d3).max(); mid = p.v[vw > .6]; back = -np.cross(unit(ax), d3) if np.linalg.norm(ax) > .04 else (D[-1] if D else np.array([0, 1., 0])); D.append(back) if fg != 'thumb' else None; lat = np.cross(d3, back)
            ctr = mid[((mid - j3) @ d3) > tip * .3]; cl = np.median((ctr - j3) @ lat); t = (P - j3) @ d3; x = (P - j3) @ lat - cl; up = N @ back; on = w3 > .5; nw = dict(thumb=.0072, index=.0056, middle=.0058, ring=.0055, pinky=.0046)[fg]; ln = nw * 1.12; tt = tip - t; u, v = x / nw, (tt - ln * .62) / (ln * .62 + .0006); inside = np.abs(u) ** 2.6 + np.abs(v) ** 3.2; nail = on * (up > .05) * ss(1.10 - inside, 0, .16); rim = on * (up > -.1) * np.exp(-((inside - 1.12) / .20) ** 2)
            tint(rim * .85, (.62, .50, .46)); tint(nail, (1.13, 1.09, 1.12)); tint(nail * ss(v, .45, .95), (1.06, 1.07, 1.09)); tint(nail * ss(-v, .62, .9), (.74, .68, .60)); tint(nail * gs(u, -.25, .28) * .6, (1.12, 1.12, 1.13)); h += .00045 * nail * (1 - .35 * u * u) - .00030 * rim
            for jj, dd, ww, r in ((j3, d3, np.maximum(w3, w2), 1.), (j2, unit(j3 - j1), np.maximum(w2, w1), 1.15)):      # 마디: 손등 쪽은 가로 잔주름과 붉은 기, 바닥 쪽은 접힌 금 하나
                z = (P - jj) @ dd; m = (ww > .3); dor = ss(up, .1, .7) * m; pal = ss(-up, .1, .7) * m; wob = .0007 * n2; ln3 = sum(np.exp(-((z - q_ + wob) / .00055) ** 2) for q_ in (-.0034, -.0012, .0010, .0032)); tint(dor * gs(z, 0, .0062) * .75, (1.03, .84, .80)); tint(dor * ln3 * .42 * r, (.70, .60, .56)); h -= .00028 * dor * ln3; h += .0007 * dor * gs(z, 0, .0055); cr = np.exp(-((z + wob) / .0008) ** 2); tint(pal * cr * .55, (.66, .50, .46)); h -= .0005 * pal * cr
            kn = j1; r = np.linalg.norm(P - kn, axis=1); dh = np.mean(D, 0) if D else back; wh = wi[:, IDX['hand_' + sd]]; du = N @ unit(dh)
            if fg != 'thumb':
                tint(ss(du, .1, .8) * gs(r, .004, .011) * .55, (1.05, .82, .78)); ax_ = unit(kn - hand); z = (P - hand) @ ax_; q_ = P - hand - z[:, None] * ax_; l_ = q_ @ np.cross(ax_, unit(dh)); L_ = np.linalg.norm(kn - hand); m = (wh + w1 > .3) * ss(du, .15, .7) * ss(z, .02, .045) * ss(L_ + .002 - z, 0, .02); td = np.exp(-(l_ / .0021) ** 2); tint(m * td * .6, (1.07, 1.06, 1.05)); tint(m * gs(np.abs(l_), .0058, .0028) * .45, (.86, .82, .80)); h += .0009 * m * td
        dh = unit(np.mean(D, 0)); m = np.isin(np.argmax(wi, 1), [IDX[x + sd] for x in ('hand_', 'lowerarm_', 'index_01_', 'middle_01_', 'ring_01_', 'pinky_01_')]) * ss(N @ dh, .1, .7); vein = rg(vn(P * [62, 62, 62] + n1[:, None] * .25, 21) * 1.5, 5.); tint(m * vein * .34, (.80, .86, .92)); h += .0006 * m * vein; pm = np.isin(np.argmax(wi, 1), [IDX['hand_' + sd]]) * ss(-(N @ dh), .2, .8); cr = rg(vn(P * [34, 34, 60] + 4, 31) * 2.2, 9.); tint(pm * cr * .5, (.70, .54, .50)); h -= .0006 * pm * cr; tint(pm * .5, (1.06, 1.00, .98))
    g = ss(n1 * .6 + n2 * .5 + .10, .18, .75); tint(g * .42, (.74, .67, .58)); tint(ss(n2 * .7 + n3_ * .5, .30, .8) * .30, (.70, .62, .54)); M = np.ones((shape[0] * shape[1], 3), np.float32); M[K0] = o; H = np.zeros(shape[0] * shape[1], np.float32); H[K0] = h; return M.reshape(*shape, 3), H.reshape(shape), k
def handset():
    """손의 그림 조각들: 원래 UV 에서 이어진 조각마다 {점, 상자}, 그리고 HR 크기 그림"""
    if _h: return _h
    import pickle; key = [HR, os.path.getmtime(GAMES + '/art/human/pub/outfits/field/info.json'), os.path.getmtime(__file__) if not KEEP else 0]
    if KEEP and os.path.exists(KEEP):
        k, d = pickle.load(open(KEEP, 'rb'))
        if k == key: _h.update(d); return _h
    o = dress.load('field', 'man_kr'); H = {l: o.skin(l, ('hands',)) for l in LV}; b = mh.base()['uv']; q = mh.faces('body'); u = mh.face_uv('body'); t = cKDTree(b); use = {l: t.query(H[l]['uv'])[1] for l in LV}; r = people.region(); C = np.zeros(len(b), bool); C[np.concatenate(list(use.values()))] = True; f2 = (r[q] == 2).all(1); C[u[f2]] = True; C[u[C[u].any(1)]] = True      # 손목 끝의 한 줄까지 같은 조각에 넣는다(빠지면 줄무늬가 생긴다)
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
    j = 4 * X[..., 1] * X[..., 2] + 4 * X[..., 2] * X[..., 3]; col = SKIN * (1 - .16 * X[..., 1:2] * [-.2, .8, .9]) * (1 - .15 * np.clip(j, 0, 1)[..., None] * [.6, 1, 1.1]) * (.50 + .50 * a[..., None] ** .8 * [1, 1, 1]) * (1 + .07 * nz[..., None]); fm, hh, kh = fingers(p, n, b[tu], tri, HR, col.shape[:2]); col = col * fm; hh = gaussian_filter(hh, .7); gy, gx = np.gradient(hh * kh); on = gaussian_filter((c > 0).astype(np.float32), 1.) > .97; gx[~on] = gy[~on] = 0; nor = np.stack([-gx, gy, np.ones_like(gx)], -1); nor /= np.linalg.norm(nor, axis=-1, keepdims=True); col[c == 0] = SKIN * .75
    _h.update(H=H, use=use, lab=lab, isl=isl, uv=b, img=np.clip(col, 0, 1) * 255, ao=np.clip(a, 0, 1) * 255, nor=(nor * .5 + .5) * 255)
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
    p = people.get(PN(who)); K = p.rig.height / 1.68; body = np.unique(mh.faces('body')); P = p.v[body]; f = P[P[:, 2] > -.02 * K]; t = cKDTree(f[:, :2]); xs, ys = np.linspace(-.082, .082, 7) * K, np.array([1.462, 1.435, 1.405, 1.370, 1.330]) * K; V = []
    for j, y in enumerate(ys):
        for x in xs * (.74 if j == 0 else .9 if j == 1 else 1): d, i = t.query((x, y), k=6); z = f[i, 2]; w = np.where(z > z.max() - .02, 1 / (d + .003), 0); V.append([x, y, (z * w).sum() / w.sum() - ((.004 if j < 2 else .007) + (.007, .007, .004, .001, 0)[j] * (who in ('woman', 'em', 'ew', 'child'))) * K])      # 여자·노인·아이: 머리 쪽 목이 앞에 오게 위 줄을 더 안으로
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
def iron(p, c, ao, w, k, keep, wash, s0=.0085):
    """다림질: 위장 무늬나 때처럼 보이던 1~6cm 의 둥근 물결(기울기 p)과 그 색(c)·그늘(ao)을 줄인다. 가는 주름·솔기·주머니와 큰 그늘은 그대로. k = 1m 의 그림 점 수, keep·wash = 남기는 비율"""
    f = np.float32; m = w > 0
    for i in range(2): x = p[..., i]; p[..., i] = (x - f(1 - keep) * (soft(x, w, s0 * k) - soft(x, w, .060 * k))) * w
    for i in range(4): x = c[..., i] if i < 3 else ao; l = np.log(np.maximum(x, 6.)); l = np.minimum(np.exp(l - f(1 - wash) * (soft(l, w, min(s0, .0060) * k) - soft(l, w, .075 * k))), 255); x[m] = l[m]
    return p, c, ao
def unquilt(d, c, ao, w, k, boxes):
    """자로 그은 듯한 누비 줄을 지우고 바탕만 남긴다. boxes = 그대로 둘 자리(주머니, 단추 줄) (x0, y0, x1, y1) 그림의 비율"""
    q = w.shape[0]; keep = np.zeros((q, q), np.float32)
    for x0, y0, x1, y1 in boxes: keep[int(y0 * q):int(y1 * q), int(x0 * q):int(x1 * q)] = 1
    keep = gaussian_filter(keep, q / 260); m = w > 0
    for i in range(2): d[..., i] = d[..., i] * keep
    for i in range(4):
        x = c[..., i] if i < 3 else ao; y = np.minimum(soft(np.minimum(x, 250), w, .014 * k), 255); x[m] = (y * (1 - keep) + x * keep)[m]
    return d, c, ao
def rid(u, w=.85): return np.exp(-((((u + np.pi) % (2 * np.pi)) - np.pi) / w) ** 2)
def seg(P, a, b): d = b - a; L = np.linalg.norm(d); u = d / L; t = (P - a) @ u; q = P - a - t[:, None] * u; return t, q, np.linalg.norm(q, axis=1) + np.maximum(-t, 0) + np.maximum(t - L, 0), u, L
def folds(o, p, q, L, CO=None):
    """주름(strokes.py: 겨드랑이·팔꿈치·허리·사타구니·무릎·발목에서 흘러나오는 골)과 때 -> (gx, gy, 그늘, 색 곱수, 1m 의 그림 점 수, 덮인 자리)"""
    m = o.mesh('near', p); s = strokes.Cloth(m, q, p, L.get('seed', 5)); nw = L.get('new', {}); k = nw.get(p, {}); st = k.get('strokes', .5); v = L.get('belt', 0)
    if p == 'skirt': strokes.skirt_net(s, k.get('amp', 1.))
    elif p == 'boots': strokes.leather(s, k.get('amp', 1.))
    else:
        if st: strokes.FOLDS[p](s, amp=st, **({'belt': v} if p == 'jacket' else {}))
        strokes.net(s, k.get('amp', 1.), belt=v, **k.get('net', {}))
    if L.get('quilt'): strokes.quilt(s, **L['quilt'].get('how', {}))
    gx, gy, sh = s.out(dark=k.get('dark', .42))
    if CO and p == 'jacket': sh.reshape(-1)[s.ix] *= CO.shade(s.p, s.n)
    return gx, gy, sh, strokes.soil(s, **k.get('soil', {})), s.k, s.on.astype(np.float32)
def renorm(v0, v1, n0, tri):
    """모양을 바꾼 만큼만 법선을 돌린다(솔기에서 갈라지지 않게 같은 자리의 점은 하나로 본다)"""
    _, i, j = np.unique(np.round(v0, 4), axis=0, return_index=True, return_inverse=True); w = i[j.ravel()]; n = n0 + normals(v1, tri, w) - normals(v0, tri, w); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def legs(m, w, amt=.65, taper=.10, fill=.04):
    """바짓가랑이의 겉선: 무릎에서 홀쭉해졌다가 종아리에서 풍선처럼 부푸는 것을 곧게 편다"""
    g = people.get(PN(w)).rig; k = g.height / 1.68; A, K_, H_ = (g.P[IDX[n]] for n in ('foot_l', 'calf_l', 'thigh_l')); ys = [A[1], K_[1], H_[1]]; v = m['v']; yy = v[:, 1]; lo = yy.min(); s = strokes.ss; gs = strokes.gs
    def polar(v): xa, za = np.interp(v[:, 1], ys, [A[0], K_[0], H_[0]]), np.interp(v[:, 1], ys, [A[2], K_[2], H_[2]]); a, b = np.abs(v[:, 0]) - xa, v[:, 2] - za; return np.arctan2(a, b), np.hypot(a, b), a, b, xa, za
    f0, r0 = polar(v)[:2]
    def f(v, n, tri):
        fa, r, a, b, xa, za = polar(v); y = v[:, 1]; q = np.exp(-((y[:, None] - yy[None]) / (.036 * k)) ** 2 - (np.abs((fa[:, None] - f0[None] + np.pi) % (2 * np.pi) - np.pi) / .42) ** 2) + 1e-9; rb = (q * r0).sum(1) / q.sum(1); T = 1 - taper * gs(y / k, .33, .075) + fill * gs(y / k, .535, .045); c = amt * s(y - lo, .02 * k, .10 * k) * s(.735 * k - y, 0, .07 * k); z = (r + (rb * T - r) * c) / np.maximum(r, 1e-6); u = v.copy(); u[:, 0] = np.where(c > 0, np.sign(v[:, 0]) * (xa + a * z), v[:, 0]); u[:, 2] = np.where(c > 0, za + b * z, v[:, 2]); return u, renorm(v, u, n, tri)
    return f
def cowl(h, w, CO, c0, seed):
    """누운 모자의 그림: 가로 = 목을 돌아, 세로 = 안감 -> 털 테두리 -> 자루 -> 밑면"""
    Lu, Lv = CO.size; v, u = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing='ij'); X, Y = u * Lu, v * Lv; vs = CO.vs * Lv; P = np.stack([X, Y, 0 * X], -1).reshape(-1, 3); n = lambda f, sd: strokes.vn(P * f, seed + sd).reshape(h, w); s = strokes.ss; ins = 1 - s(Y, vs[1] - .012, vs[1] - .002); fur = s(Y, vs[1] - .010, vs[1] - .002) * (1 - s(Y, vs[2] + .004, vs[2] + .011)); under = s(Y, vs[7] - .004, vs[7] + .006); mid = np.abs(X - Lu / 2); seams = sum(np.exp(-((X - q * Lu + .002 * n((9, 9, 1), 9)) / .0016) ** 2) for q in (.5, .335, .665)) * (1 - fur) * (1 - ins); hemst = np.exp(-((Y - vs[2] - .020) / .0012) ** 2)
    pile = np.clip(.5 + .5 * n((210, 90, 1), 1) + .4 * n((420, 180, 1), 2), 0, 1); hair = np.clip(.5 + .55 * n((330, 70, 1), 3) + .35 * n((700, 160, 1), 4), 0, 1); c = np.ones((h, w, 3)) * c0 * (1 + .05 * n((22, 26, 1), 5) + .035 * n((150, 150, 1), 6))[..., None]; lay = lambda k, m: c.__imul__(1 - np.clip(k, 0, 1)[..., None] + np.clip(k, 0, 1)[..., None] * np.array(m)); put_ = lambda k, col: c.__iadd__((col - c) * np.clip(k, 0, 1)[..., None]); put_(ins, np.array([112., 102., 78.]) * (.45 + .75 * pile[..., None])); put_(fur, np.array([134., 114., 84.]) * (.35 + .95 * hair[..., None]))
    out = (1 - ins) * (1 - fur); lay(out * s(Y, vs[3], vs[4]) * (1 - s(Y, vs[5], vs[6])) * .7, (1.10, 1.09, 1.05)); lay(seams * .8, (.62, .60, .56)); lay(hemst * out * (.55 + .45 * np.sign(np.sin(X * 2 * np.pi / .0055))) * .7, (.64, .62, .58)); lay(under, (.50, .49, .46)); lay(out * s(n((17, 24, 1), 7), .2, .75) * .45, (.84, .81, .75))
    a = np.abs(X / Lu - .5); w1 = n((6, 9, 1), 8); H = out * (.0085 * strokes.rg(n((11, 30, 1), 10) + .25 * w1, 1.7) * s(Y, vs[2] + .006, vs[3] + .01) + .0050 * strokes.rg(n((26, 13, 1), 11) + .2 * w1, 1.7) * s(Y, vs[5] - .03, vs[6]) + .0010 * strokes.rg(n((44, 44, 1), 12))) + .0030 * (fur * hair + .6 * ins * pile) - .0018 * seams; H = gaussian_filter(H, .7); gy, gx = np.gradient(H); gx *= w / Lu; gy *= h / Lv; N = np.stack([-gx, gy, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); lo = gaussian_filter(H, (.012 * h / Lv, .012 * w / Lu)); ao = 255 * (1 - .50 * ins * (1 - v)) * (1 - .55 * under) * (1 - .42 * np.clip((lo - H) / .0020, 0, 1)); return np.clip(c, 0, 255), (N * .5 + .5) * 255, ao
def stub(HW, W0, uv, W, tri, deep=.050):
    """손목을 소매 속까지 잇는다: 손 메시의 잘린 가장자리를 팔꿈치 쪽으로 밀어 넣은 고리 -> 점, 법선, uv, 무게, 면"""
    v = HW[W0]['v']; _, i, j = np.unique(np.round(v, 4), axis=0, return_index=True, return_inverse=True); j = j.ravel(); T = j[tri]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); N_ = len(i); key = E[:, 0] * N_ + E[:, 1]; rev = E[:, 1] * N_ + E[:, 0]; B = E[~np.isin(key, rev)]; ids, q = np.unique(B, return_inverse=True); q = q.reshape(-1, 2); rep = i[ids]; n = len(rep); V, NN = {}, {}; sd = np.where(v[rep, 0] > 0, 0, 1); far = np.zeros(n, bool)
    for w in HW:
        g = people.get(PN(w)).rig; a = HW[w]['v'][rep]; new = np.empty_like(a); nr = np.empty_like(a)
        for k, s in enumerate('lr'):
            m = sd == k; h, e = g.P[IDX['hand_' + s]], g.P[IDX['lowerarm_' + s]]; u = unit(e - h); d = (a[m] - h) @ u; r = a[m] - h - d[:, None] * u; new[m] = h + u * deep + r * .86; nr[m] = unit(r); far[m] = d > -.045
        V[w] = np.concatenate([a, new]); NN[w] = np.concatenate([HW[w]['n'][rep], nr])
    t = np.concatenate([np.stack([q[:, 1], q[:, 0], q[:, 0] + n], 1), np.stack([q[:, 1], q[:, 0] + n, q[:, 1] + n], 1)]); t = t[far[t % n].all(1)]; Wn = np.zeros((n * 2, W.shape[1])); Wn[:n] = W[rep]
    for k, s in enumerate('lr'): Wn[n:][sd == k, IDX['lowerarm_twist_01_' + s] if 'lowerarm_twist_01_' + s in IDX else IDX['lowerarm_' + s]] = 1
    fu = np.zeros((n, 2)); g = people.get(PN(W0)).rig      # 고리의 그림 자리: 손목 살빛 한 점(손의 그림 조각이 갈리는 곳을 가로지르면 검은 줄이 생긴다)
    for k, s in enumerate('lr'): h, e = g.P[IDX['hand_' + s]], g.P[IDX['lowerarm_' + s]]; t_ = (v - h) @ unit(h - e); c = np.where((np.sign(v[:, 0]) == (1 if s == 'l' else -1)) & (t_ > .012) & (t_ < .030))[0]; fu[sd == k] = uv[c[np.argmin(np.abs(uv[c] - np.median(uv[c], 0)).sum(1))]]
    return V, NN, np.concatenate([fu, fu]), Wn, t
def cuffs(m, w, amt=.20):
    """손목에서 단추로 여민 소매: 끝 7cm 를 손목 쪽으로 오므린다"""
    g = people.get(PN(w)).rig; k = g.height / 1.68; ARM = [i for i, x in enumerate(NAMES) if x.startswith(('lowerarm', 'hand')) or x[:-6].endswith(tuple(FING))]; J = {}; v = m['v']; W = m['W']; on = W[:, ARM].sum(1) > .5
    for s, sg in (('l', 1), ('r', -1)):
        e, h = g.P[IDX['lowerarm_' + s]], g.P[IDX['hand_' + s]]; u = unit(h - e); q = v[on & (v[:, 0] * sg > 0)]; t = (q - e) @ u; end = t.max(); r = q[t > end - .025 * k]; c = r.mean(0); J[sg] = (e, u, end, c - e - u * ((c - e) @ u))
    def f(v, n, tri, W):
        o = v.copy(); a = W[:, ARM].sum(1)
        for sg, (e, u, end, c) in J.items(): t = (v - e) @ u; ax = e + u * t[:, None] + c; z = 1 - amt * strokes.ss(t, end - .080 * k, end - .022 * k) + amt * .30 * strokes.gs(t, end - .105 * k, .030 * k); i = (v[:, 0] * sg > 0) & (a > .5); o[i] = (ax + (v - ax) * z[:, None])[i]
        return o, renorm(v, o, n, tri)
    return f
NBX = 64; SWAY = 63; HELP = dict(calf_l=59, calf_r=60, lowerarm_l=61, lowerarm_r=62)      # 무릎과 팔꿈치의 돕는 뼈(chars/rig.js helpers): 반만 돌아서, 굽힌 관절의 바깥쪽이 납작해지지 않고 둥글게 남는다
def bend(W, v, part, w):
    """옷의 무게(n,58) -> (n,64): 무릎(바지)과 팔꿈치(윗옷) 둘레를 돕는 뼈에, 치마의 아래쪽은 골반에서 늘어져 흔들리는 뼈(63, rig.js hang)에 나누어 맡긴다"""
    o = np.zeros((len(W), NBX)); o[:, :W.shape[1]] = W; g = people.get(PN(w)).rig; k = g.height / 1.68; ss = strokes.ss
    if part == 'skirt': f = .44 * ss(.80 * k - v[:, 1], 0, .52 * k); o *= (1 - f)[:, None]; o[:, SWAY] = f
    if part not in ('trousers', 'jacket'): return o
    for s in 'lr':
        up, lo, end, h = (('thigh_', 'calf_', 'foot_', .105) if part == 'trousers' else ('upperarm_', 'lowerarm_', 'hand_', .085)); A_, J, E = (g.P[IDX[x + s]] for x in (up, lo, end)); own = [i for i, n in enumerate(NAMES) if n in (up + s, up + 'twist_01_' + s, lo + s, lo + 'twist_01_' + s)]; m = W[:, own].sum(1) > .5
        if not m.any(): continue
        e0, e1 = unit(J - A_), unit(E - J); ax = unit(e0 + e1); out = np.array([0, 0, 1.]) if part == 'trousers' else -(unit(A_ - J) + unit(E - J)); out = unit(out - ax * (out @ ax)); q = v - J; t = q @ ax; r = q - t[:, None] * ax; fr = (r @ out) / np.maximum(np.linalg.norm(r, axis=1), 1e-6); b = np.clip(1 - (t / (h * k)) ** 2, 0, 1) ** 1.6 * (.18 + .74 * ss(fr, -.55, .60)) * m; o *= (1 - b)[:, None]; o[:, HELP[lo + s]] += b
        if part == 'jacket':      # 소매 끝 3 cm 는 손목을 따라 조금 돌아간다(손목을 꺾어도 살이 소매를 뚫지 않게)
            t = (v - J) @ e1; fa = [IDX[x + s] for x in ('lowerarm_', 'lowerarm_twist_01_') if x + s in IDX]; on = o[:, fa].sum(1) > .5; c = .42 * ss(t, t[on].max() - .034 * k, t[on].max() - .004 * k) * on; tk = o[:, fa] * c[:, None]; o[:, fa] -= tk; o[:, IDX['hand_' + s]] += tk.sum(1)
    return o
def wristw(HW, W0, W):
    """손 메시의 무게: 손목 가장자리로 갈수록 손보다 아래팔을 따라간다(끝에서 소매와 같은 만큼)"""
    g = people.get(PN(W0)).rig; v = HW[W0]['v']; W = W.copy(); k = g.height / 1.68
    for s, sg in (('l', 1), ('r', -1)):
        e, h = g.P[IDX['lowerarm_' + s]], g.P[IDX['hand_' + s]]; u = unit(h - e); t = (v - h) @ u; m = v[:, 0] * sg > 0; fa = IDX['lowerarm_twist_01_' + s] if 'lowerarm_twist_01_' + s in IDX else IDX['lowerarm_' + s]; a = (1 - strokes.ss(t, -.020 * k, .022 * k)) * m; w0 = W[:, IDX['hand_' + s]]; goal = np.minimum(w0, .42 + .58 * (1 - a)); W[:, fa] += w0 - goal; W[:, IDX['hand_' + s]] = goal
    return W
_sh = {}
def shorts(l, low):
    """윗옷 자락 밑의 엉덩이와 가랑이: 몸의 살을 조금 부풀려 바지 색으로 입힌다. 쪼그리거나 쓰러질 때 자락이 들려도 속이 비어 보이지 않는다 -> 살의 점 번호, 면"""
    if (l, low) not in _sh:
        q, t = people.outer_body(); P = people.get('man_kr'); v, W = P.v, P.W; r = people.region(); arm = W[:, [i for i, n in enumerate(NAMES) if n.startswith(('clavicle', 'upperarm', 'lowerarm', 'hand')) or n[:-6].endswith(tuple(FING))]].sum(1); y = v[q][:, :, 1]; k = (y.min(1) > low) & (y.max(1) < low + .30) & (r[q] == 0).all(1) & (arm[q] < .2).all(1); tv, tt, e = people.simplify_sym(q[k], t[k], dict(near=190, mid=100, far=48)[l], np.ones(len(v)), [v], ws=1.); E = np.concatenate([tv[:, [0, 1]], tv[:, [1, 2]], tv[:, [2, 0]]]).astype(np.int64); B_ = E[~np.isin(E[:, 0] * 100000 + E[:, 1], E[:, 1] * 100000 + E[:, 0])]; nx = {int(a): int(b) for a, b in B_}; F_ = []
        while nx:      # 작은 구멍(살의 다른 조각이 있던 자리)은 부채꼴로 메운다
            a0 = next(iter(nx)); lp = [a0]; c = nx.pop(a0)
            while c != a0 and c in nx: lp.append(c); c = nx.pop(c)
            if len(lp) > 2 and np.linalg.norm(np.diff(v[lp + [a0]], axis=0), axis=1).sum() < .30: F_ += [(lp[0], lp[i + 1], lp[i]) for i in range(1, len(lp) - 1)]
        tv = np.concatenate([tv, np.array(F_, tv.dtype).reshape(-1, 3)]); u_, i_ = np.unique(tv, return_inverse=True); _sh[l, low] = (u_, i_.reshape(-1, 3))
    return _sh[l, low]
def closure(m, puff, w, vi, t, Z0, tro=None, inset=.009):
    """몸의 살 vi 를 윗옷 자락 안쪽까지 넓혀 자락과 다리 사이를 막는다: 자락보다 위의 점은 윗옷에 붙어 윗옷과 함께 움직이고, 아래의 점은 다리를 따라간다"""
    g = people.get(PN(w)); k = g.rig.height / 1.68; arm = [i for i, n in enumerate(NAMES) if n.startswith(('clavicle', 'upperarm', 'lowerarm', 'hand'))]; v = puff(m); W = m['W']; on = (W[:, arm].sum(1) < .15) & (v[:, 1] < 1.10 * k); v, W = v[on], W[on]; z0 = -.010 * k; th = np.arctan2(v[:, 0], v[:, 2] - z0); ra = np.hypot(v[:, 0], v[:, 2] - z0); hem = np.percentile(v[:, 1], 3); f = .20 * k
    tr = cKDTree(np.concatenate([np.stack([(th + d) * f, v[:, 1]], 1) for d in (-2 * np.pi, 0, 2 * np.pi)])); P = g.v[vi]; nn = people.smooth_normals(g.v, mh.faces('body'))[vi]; a = np.arctan2(P[:, 0], P[:, 2] - z0); y = np.maximum(P[:, 1], hem + .014 * k); d, i = tr.query(np.stack([a * f, y], 1), k=4); i = i % len(v); q = 1 / (d + .004) ** 2; q /= q.sum(1, keepdims=True); r = (ra[i] * q).sum(1) - inset * k; J = np.stack([np.sin(a) * r, y, z0 + np.cos(a) * r], 1); s = strokes.ss(P[:, 1], hem - .040 * k, hem + .004 * k)[:, None]
    P = P + nn * .004 * k
    if tro is not None:      # 바지가 덮는 곳에서는 바지 안쪽에 머문다(위쪽 가장자리 2 cm 에서만 바지 밖으로 이어진다)
        tv, tn = tro; d_, i_ = cKDTree(tv).query(P, k=6); q_ = 1 / (d_ + .003) ** 2; q_ /= q_.sum(1, keepdims=True); c_, n_ = np.einsum('nk,nkj->nj', q_, tv[i_]), unit(np.einsum('nk,nkj->nj', q_, tn[i_])); top = np.array([tv[(np.abs(tv[:, 0] - x) < .03) & ((tv[:, 2] - z0) * (z - z0) > -.0005), 1].max(initial=0.) for x, z in P[:, [0, 2]]]); in_ = (d_[:, 0] < .045) * strokes.ss(top - P[:, 1], .004 * k, .024 * k); P = P - n_ * (np.maximum(((P - c_) * n_).sum(1) + .007 * k, 0) * in_)[:, None]
    p = P * (1 - s) + J * s; Wo = np.zeros((len(vi), W.shape[1])); B = people.get('man_kr').W[vi]; Wo[:, :B.shape[1]] = B; Wo = Wo * (1 - s) + np.einsum('nk,nkb->nb', q, W[i]) * s; n = normals(p, t); n = n * np.sign((n * nn).sum(1, keepdims=True) + 1e-9); return p, n, Wo
def unlid(M, W0):
    """윗옷 자락 안쪽을 가로막던 어두운 뚜껑(누운 원판)을 뗀다. 이제 엉덩이 천(closure)이 막으므로 그 앞으로 비어져 나오지 않게. 자락 안쪽의 세로 띠는 남긴다"""
    m = M[W0]; v, t = m['v'], m['tri']; fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); ny = np.abs(fn[:, 1]) / np.maximum(np.linalg.norm(fn, axis=1), 1e-12); c = v[t].mean(1); g = people.get(PN(W0)).rig.height / 1.68; low = c[:, 1] < v[:, 1].min() + .16 * g; th = np.arctan2(v[:, 0], v[:, 2] + .01); hem = np.array([v[np.abs((th - a + np.pi) % (2 * np.pi) - np.pi) < .35, 1].min() for a in np.arctan2(c[:, 0], c[:, 2] + .01)]); u = m['uv'][t]; flat = (u.max(1) - u.min(1)).max(1) < .02; drop = low & (ny > .55) & flat & (c[:, 1] > hem + .018 * g)
    t = t[~drop]; ids = np.unique(t); new = np.full(len(v), -1); new[ids] = np.arange(len(ids)); return {w: {**{k: M[w][k][ids] for k in ('v', 'n', 'uv', 'W')}, 'tri': new[t]} for w in M}
def tuck(M, W0, d=.026):
    """윗옷 자락 안쪽의 세로 띠를 몸 쪽으로 기울인다: 자락 위에서 옷이 안으로 휘는 곳(저고리의 배)에서 띠가 겉으로 비어져 나오지 않게"""
    m = M[W0]; u = m['uv'][m['tri']]; flat = (u.max(1) - u.min(1)).max(1) < .02; ids = np.setdiff1d(np.unique(m['tri'][flat]), np.unique(m['tri'][~flat])); o = {}
    for w in M:
        k = people.get(PN(w)).rig.height / 1.68; v = M[w]['v'].copy(); hem = v[:, 1].min(); q = ids[(v[ids, 1] < hem + .12 * k) & (v[ids, 1] > hem + .010 * k)]; r = v[q][:, [0, 2]] - [0, -.010 * k]; L_ = np.linalg.norm(r, axis=1); f = np.maximum(1 - d * k * strokes.ss(v[q, 1], hem + .008 * k, hem + .034 * k) / np.maximum(L_, 1e-6), .3); v[q, 0] = r[:, 0] * f; v[q, 2] = r[:, 1] * f - .010 * k; o[w] = {**M[w], 'v': v}
    return o
def tile(R, at, n, w=None):
    """그림에서 비어 있는 높이 n, 너비 w(없으면 n) 화소 자리"""
    u = np.zeros((S + 1, S + 1)); f = u[1:, 1:]
    for x, y, a, h in [*R.values(), *at.values()]: f[max(0, int(y) - 3):int(y + h) + 4, max(0, int(x) - 3):int(x + a) + 4] = 1
    c = u.cumsum(0).cumsum(1); w = w or n; b = c[n:, w:] - c[:-n, w:] - c[n:, :-w] + c[:-n, :-w]; i = np.argwhere(b < .5)
    return None if not len(i) else (int(i[-1][1]) + 2, int(i[-1][0]) + 2, w - 4, n - 4)
def band(h, w, CO, c0, seed):
    """접은 깃의 그림: 세로 = 깃을 따라, 가로 = 목 안쪽 -> 꺾임 -> 자락 끝 -> 밑면. 가장자리 박음질, 바랜 꺾임, 때 묻은 안쪽"""
    Lu, Lv = CO.size; u, v = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing='ij'); X, Y = u * Lu, v * Lv; vs = CO.vs * Lv; P = np.stack([X, Y, 0 * X], -1).reshape(-1, 3); n = lambda f, sd: strokes.vn(P * f, seed + sd).reshape(h, w); s = strokes.ss; T, O_, E = vs[2], vs[3], vs[6]; ins = 1 - s(Y, T - .006, T + .001); end = np.minimum(X, Lu - X); edge = np.minimum(E - Y, np.where(Y > T, end, 9)); st = np.exp(-((edge - .0062) / .0011) ** 2) * (Y > T); dash = .55 + .45 * np.sign(np.sin(np.where(np.abs(E - Y) < end, X, Y) * 2 * np.pi / .0052)); under = s(Y, E - .0005, E + .0015)
    c = np.ones((h, w, 3)) * c0 * (1 + .05 * n((24, 40, 1), 1) + .04 * n((160, 160, 1), 2))[..., None]; mix = lambda k, m: c.__imul__(1 - np.clip(k, 0, 1)[..., None] + np.clip(k, 0, 1)[..., None] * np.array(m)); mix(ins, (.74, .70, .64)); mix(np.exp(-((Y - (T + O_) / 2) / .006) ** 2) * (.7 + .5 * n((70, 60, 1), 3)), (1.20, 1.18, 1.12)); mix(s(Y, O_, O_ + .01) * (1 - under) * .8, (1.07, 1.06, 1.03)); mix(st * dash * .8, (.62, .60, .56)); mix(np.exp(-(np.maximum(edge, 0) / .0022) ** 2) * (Y > T) * (.55 + .7 * n((110, 110, 1), 4)), (1.26, 1.24, 1.18)); mix(under, (.55, .53, .50)); mix(s(n((38, 38, 1), 5), .25, .8) * .5, (.86, .83, .77))
    H = .0034 * strokes.rg(n((15, 9, 1), 6), 1.5) * s(Y, O_ - .004, O_ + .016) + .0012 * strokes.rg(n((46, 30, 1), 7)) - .0009 * st + .0011 * s(edge, .0, .0055) * (Y > T); H[Y > E] = H[Y <= E].mean(); H = gaussian_filter(H, .7); gy, gx = np.gradient(H); gx *= w / Lv; gy *= h / Lu; N = np.stack([-gx, gy, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); lo = gaussian_filter(H, (.010 * h / Lu, .010 * w / Lv)); ao = 255 * (1 - .42 * ins) * (1 - .5 * under) * (1 - .30 * np.clip((lo - H) / .0012, 0, 1)); return np.clip(c, 0, 255), (N * .5 + .5) * 255, ao
def crisp(c, n, m, a):
    """주름 그림에서 등줄기와 골을 찾아 색에 옮긴다: 솔기·주머니·주름이 흐린 날과 먼 거리에서도 읽힌다"""
    e = gaussian_filter(m.astype(float), 1.2) > .97; nx, ny = [np.where(m, n[..., i] / 127.5 - 1, 0) for i in (0, 1)]; d = np.gradient(nx, axis=1) - np.gradient(ny, axis=0); d[~e] = 0; s1, s2 = gaussian_filter(d, .7), gaussian_filter(d, 2.0); v = 2.1 * s1 + 1.2 * s2; f = 1 + a * (.09 * np.clip(v, 0, 1) - .32 * np.clip(-v, 0, .9)); return c * f[..., None]
def hood(m, w):
    """등에 얹힌 모자: 겉쪽은 가슴 등뼈만 따르게 한다. 목을 따르면 조준하느라 목을 굽힐 때 등에서 7cm 까지 들린다. 목에 닿는 안쪽 깃만 목을 따른다"""
    # 뒤쪽 점에만 건다: 옆과 앞깃은 목을 따라야 목과 깃 사이가 벌어지지 않는다
    r = people.get(PN(w)).rig; k = r.height / 1.68; a, b = IDX['neck_01'], IDX['spine_03']; W = m['W'].copy(); c = r.P[a]; x = r.P[IDX['head']] - c + np.array([0, .02, 0]); x = x / np.linalg.norm(x)
    q = m['v'] - c; q = q - np.outer(q @ x, x); f = np.clip((np.linalg.norm(q, axis=1) / k - .082) / .030, 0, 1) * np.clip((-q[:, 2] / k - .035) / .045, 0, 1) * ((W[:, a] + W[:, b] > .95) & (W[:, a] > .01)); W[:, b] += W[:, a] * f; W[:, a] *= 1 - f; return W
def lining(m, w, n=18):
    """목과 파카 모자 사이를 메우는 안감 고리(없으면 넓은 깃 옆으로 뒤 배경이 비친다). 색은 모자 안쪽의 색을 그대로 쓴다. 점, 법선, 색 자리를 빌릴 옷의 점, 무게, 면"""
    p = people.get(PN(w)); g = p.rig; k = g.height / 1.68; a, b = IDX['neck_01'], IDX['spine_03']; c = g.P[a]; x = g.P[IDX['head']] - c + np.array([0, .02, 0]); x = x / np.linalg.norm(x); u = np.cross(x, [1., 0, 0]); u = -u / np.linalg.norm(u); u = u if u[2] > 0 else -u; e = np.cross(u, x)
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
    L = LOOKS[name]; o = dress.load(L['outfit'], PN(L['who'][0])); h = handset(); H = h['H']; R, src = {}, {}
    PT = {'skirt': 'trousers'}; b0, cr = L.get('belt', 0), L.get('crisp', 0)      # 치마는 바지 자리에 놓는다
    for p in o.parts: uv = np.concatenate([o.mesh(l, p)['uv'] for l in LV]); src[p] = np.r_[np.maximum(uv.min(0) - .005, 0), np.minimum(uv.max(0) + .005, 1)]
    W0 = L['who'][0]; OF = {w: o if w == W0 else dress.load(L['outfit'], PN(w)) for w in L['who']}; CO = collars.Collar(o, OF, L['who'], L['collar']) if L.get('collar') else collars.Hood(o, OF, L['who']) if L.get('hood') else None; CG = {l: CO.lay(l) for l in ('near', 'mid')} if CO else {}; JC = JR = TC = None
    im = lambda f, m: np.asarray(Image.open(f).convert(m), np.float32); TS = {p: Image.open(o.tex[p]['c']).size for p in o.parts}; sz = {PT.get(p, p): ((src[p][2] - src[p][0]) * TS[p][0], (src[p][3] - src[p][1]) * TS[p][1]) for p in o.parts}      # 그림은 쓸 때 한 부품씩만 읽는다(메모리)
    s = min((S - 4) / (sz['jacket'][1] + sz['trousers'][1]), .66); R['jacket'] = (0, 0, sz['jacket'][0] * s, sz['jacket'][1] * s); R['trousers'] = (0, R['jacket'][3] + 4, sz['trousers'][0] * s, sz['trousers'][1] * s); x = max(R['jacket'][2], R['trousers'][2]) + 6; w = S - x - 1; k = min(w / sz['boots'][0], 480 / sz['boots'][1]); R['boots'] = (x, 0, sz['boots'][0] * k, sz['boots'][1] * k); y = R['boots'][3] + 6; R['throat'] = (x, y, w, 64); y += 70; hx, hy = x, y
    if L.get('hood'): b = src['jacket']; m = o.mesh('near', 'jacket'); u = m['uv'][CO.drop['near']]; u = u[u[:, 1] > .54]; f_ = lambda x, y: (R['jacket'][0] + (x - b[0]) / (b[2] - b[0]) * R['jacket'][2], R['jacket'][1] + (b[3] - y) / (b[3] - b[1]) * R['jacket'][3]); (xa_, ya_), (xb_, yb_) = f_(u[:, 0].min(), u[:, 1].max()), f_(u[:, 0].max(), u[:, 1].min()); R['collar'] = (xa_ + 1, ya_ + 1, xb_ - xa_ - 2, yb_ - ya_ - 2)      # 옛 모자 조각이 있던 자리
    elif CO: cw = 66; R['collar'] = (S - 2 - cw, hy + 2, cw, min(300, S - hy - 6)); w -= cw + 8
    R = {a: tuple(int(round(v)) for v in b) for a, b in R.items()}; box = [np.r_[h['uv'][i].min(0) - .003, h['uv'][i].max(0) + .003] for i in h['isl']]; k, at = shelf([((b[2] - b[0]) * HR * 2, (b[3] - b[1]) * HR * 2) for b in box], w, S - hy - 2)
    C = np.zeros((S, S, 3), np.float32); C[:] = im(o.tex['jacket']['c'], 'RGB')[TS['jacket'][1] // 2].mean(0); N = np.tile(np.array([128., 128., 255.], np.float32), (S, S, 1)); O = np.full((S, S, 3), 255., np.float32); O[..., 1] *= .95; ID = dict(jacket=255., trousers=170., boots=85.)
    rs = lambda a, m, b, w, h: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), m).resize((w, h), Image.LANCZOS, box=b), float)
    def put(M, a, x, y): e = M[y:y + a.shape[0], x:x + a.shape[1]]; e[:] = a[:e.shape[0], :e.shape[1]]
    for p in o.parts:
        (x, y, w_, h_), (u0, v0, u1, v1) = R[PT.get(p, p)], src[p]; c, n, ao = im(o.tex[p]['c'], 'RGB').copy(), im(o.tex[p]['n'], 'RGB'), im(o.tex[p]['ao'], 'L').copy(); q = c.shape[0]
        if cr:
            gx, gy, sh, dirt, k_, w = folds(o, p, q, L, CO); f4 = np.float32; n = n / f4(127.5) - 1; d = n[..., :2] / np.maximum(n[..., 2:], .25); del n
            if L.get('quilt') and p != 'boots': d, c, ao = unquilt(d, c, ao, w, k_, L['quilt'].get(p, ()))
            if p not in ('skirt', 'boots'): d, c, ao = iron(d, c, ao, w, k_, *L.get('iron', {}).get(p, (.12, .10)), .0038)
            d[..., 0] -= gx; d[..., 1] += gy; n = np.concatenate([d, np.ones_like(d[..., :1])], -1); n /= np.sqrt((n * n).sum(-1, keepdims=True)); n = (n * f4(.5) + f4(.5)) * 255; del gx, gy, d; ao = ao * sh.astype(f4); JR = np.median(c[(w > 0) & (ao > 60)], 0) * np.array(L['tint'].get('jacket', (1, 1, 1))) if p == 'jacket' else JR; JC = np.median(c[(w > 0) & (ao > 60)], 0) if p == 'jacket' else JC; TC = np.median(c[(w > 0) & (ao > 60)], 0) if p == 'trousers' else TC; c = np.clip(c * dirt, 0, 255)
        b = (u0 * q, (1 - v1) * q, u1 * q, (1 - v0) * q); c, n, ao = rs(c, 'RGB', b, w_, h_), rs(n, 'RGB', b, w_, h_), rs(ao, 'L', b, w_, h_)
        if cr and p != 'boots': c = crisp(c, n, ao > 0, cr * .40)
        c = c * np.array(L['tint'].get(p, (1, 1, 1))); put(C, c * (1 - .20 * (1 - ao[..., None] / 255.)), x, y); put(N, n, x, y); put(O, np.stack([ao, np.full_like(ao, 255 * o.info['rough'][p]) * (1 - .12 * (p == 'boots') * (ao / 255.)), np.full_like(ao, ID[PT.get(p, p)])], -1), x, y)
    if CO: x, y, w_, h_ = R['collar']; c, n, ao = (cowl if L.get('hood') else band)(h_, w_, CO, JC * np.array(L['tint'].get('jacket', (1, 1, 1))), L.get('seed', 5)); put(C, c, x, y); put(N, n, x, y); put(O, np.stack([ao, np.full_like(ao, 255 * o.info['rough']['jacket']), np.full_like(ao, 255.)], -1), x, y)
    x, y, w_, h_ = R['throat']; g = np.linspace(0, 1, h_)[:, None, None]; sk, un = SKIN * .93 * 255, np.array(L['under']) * 255; e = np.clip((g - .50 - .10 * np.cos(np.linspace(-1.6, 1.6, w_))[None, :, None]) / .05, 0, 1); th = (sk * (1 - e) + un * e) * (1 - .55 * np.clip((g - .55) / .45, 0, 1)); put(C, np.broadcast_to(th, (h_, w_, 3)), x, y); put(O, np.broadcast_to(np.array([228., 215., 0.]), (h_, w_, 3)), x, y); O[int(hy) - 2:, max(0, int(hx) - 3):, 2] = 0
    for i, (a, b, w_, h_) in at.items():
        x, y, w_, h_ = int(hx + a), int(hy + b), max(4, int(w_)), max(4, int(h_)); u = box[i]; q = (u[0] * HR, (1 - u[3]) * HR, u[2] * HR, (1 - u[1]) * HR); put(C, rs(h['img'], 'RGB', q, w_, h_), x, y); put(N, rs(h['nor'], 'RGB', q, w_, h_), x, y); put(O, np.stack([rs(h['ao'], 'L', q, w_, h_), np.full((h_, w_), 150.), np.zeros((h_, w_))], -1), x, y); at[i] = (x, y, w_, h_)
    HX1 = R['collar'][0] - 3 if CO and not L.get('hood') else S      # 손의 자리(그늘 그림이 없는 낮은 화질에서는 이 네모로 살을 가린다)
    R['shorts'] = None if TC is None else next((z for z in (tile({**{k_: v_ for k_, v_ in R.items() if v_}, 'hand': (hx, hy, HX1 - hx, S - hy)}, {}, n) for n in (84, 68, 52, 40, 28)) if z), None)
    if L.get('rib'):      # 고름 한 폭의 그림 자리(세로로 긴 네모)
        z_ = next((z for z in (tile({k_: v_ for k_, v_ in R.items() if v_}, at, n, n // 3 + 4) for n in (170, 150, 130, 110, 90, 72, 60)) if z), None); assert z_, '고름 그림 자리가 없음'; x, y, w_, h_ = z_; R['ribbon'] = (x, y, w_, h_); c, n_, ao_ = civil.ribbon_pic(h_, w_, JR * L.get('ribtint', 1.02)); put(C, c, x, y); put(N, n_, x, y); put(O, np.stack([ao_, np.full((h_, w_), 235.), np.full((h_, w_), 255.)], -1), x, y)
    if R['shorts']:
        x, y, w_, h_ = R['shorts']; X_, Y_ = np.meshgrid(np.linspace(0, 1, w_), np.linspace(0, 1, h_)); q = np.stack([X_ * 9 + Y_ * 3, Y_ * 4, 0 * X_], -1).reshape(-1, 3); f_ = strokes.rg(strokes.vn(q, 77), 1.6).reshape(h_, w_); gy_, gx_ = np.gradient(f_); n_ = np.stack([-gx_ * 3.2, gy_ * 3.2, np.ones_like(f_)], -1); n_ /= np.linalg.norm(n_, axis=-1, keepdims=True); put(C, TC * np.array(L['tint'].get('trousers', (1, 1, 1))) * (.80 + .16 * f_)[..., None], x, y); put(N, (n_ * .5 + .5) * 255, x, y); put(O, np.stack([(52 + 96 * Y_ ** .8 + 30 * f_), np.full_like(f_, 255 * o.info['rough']['trousers']), np.full_like(f_, 170.)], -1), x, y)
    else: R.pop('shorts')
    sv = lambda a, f, q: Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(f'{OUT}/{f}.tmp.webp', quality=q, method=5) or os.replace(f'{OUT}/{f}.tmp.webp', f'{OUT}/{f}.webp'); sv(C, name + '_c', 86); sv(N, name + '_n', 88); Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f'{OUT}/{name}_o.tmp.webp', quality=84, method=5); os.replace(f'{OUT}/{name}_o.tmp.webp', f'{OUT}/{name}_o.webp')
    HU = {}
    for p in L.get('hull', {}):
        for w in L['who']: m = dress.load(L['outfit'], PN(w)).mesh('near', p); HU[w, p] = hull(m, m['W'], people.get(PN(w)).rig.height / 1.68, *L['hull'][p])
    LG = {w: legs(OF[w].mesh('near', 'trousers'), w, **L.get('legs', {})) for w in L['who']} if 'trousers' in o.parts and L.get('legs') is not None else {}
    CF = {w: cuffs(OF[w].mesh('near', 'jacket'), w, L['cuff']) for w in L['who']} if L.get('cuff') else {}
    def puff(m, w, p):      # 허리띠 위아래로 옷을 살짝 부풀린다(세 단계가 같은 식이라 바뀔 때 튀지 않는다)
        if p in L.get('hull', {}): return HU[w, p](m['v'], m['W'], m['n'])
        if p == 'trousers' and LG: return LG[w](m['v'], m['n'], m['tri'])
        if p == 'jacket' and L.get('loose'): y = m['v'][:, 1] / people.get(PN(w)).rig.height * 1.68; return m['v'] + m['n'] * (L['loose'] * np.clip((y - 1.16) / .08, 0, 1) * np.clip((.30 - np.abs(m['v'][:, 0])) / .08, 0, 1))[:, None], m['n']      # 몸에 붙는 저고리: 목 부품의 어깨 살이 비치지 않게
        if p != 'jacket' or not cr: return m['v'], m['n']
        if CF: v_, n_ = CF[w](m['v'], m['n'], m['tri'], m['W']); m = {**m, 'v': v_, 'n': n_}
        k = people.get(PN(w)).rig.height / 1.68; d, gy, gt, th = swell(m['v'], m['W'], k, b0, L.get('side', .016)); r = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); t = np.stack([np.cos(th), 0 * th, -np.sin(th)], 1); s = np.sign((m['n'] * r).sum(1, keepdims=True)); n = m['n'] - s * (gy[:, None] * [0, 1, 0] + gt[:, None] * t); return m['v'] + r * d[:, None], n / np.linalg.norm(n, axis=1, keepdims=True)
    def tuv(uv, r, b): x, y, w, h_ = r; return np.stack([(x + (uv[:, 0] - b[0]) / (b[2] - b[0]) * w) / S, (y + (b[3] - uv[:, 1]) / (b[3] - b[1]) * h_) / S], 1)
    K = Pack(dict(kind='body', name=name, lod={}, who=list(L['who']), quant=Q, scale={w: round(people.get(PN(w)).height / 1.68 if w in ALT else people.get(PN(w)).scale, 5) for w in L['who']}, rects=R, hand=[round(hx / S, 4), round(hy / S, 4), 1.01 if HX1 == S else round(HX1 / S, 4), 1.01])); tot = []; TH = {w: throat(w) for w in L['who']}; X = Pack(dict(kind='body_more', name=name))
    for l in LV:
        V, NN, U, J, Wt, T_, base = {w: [] for w in L['who']}, {w: [] for w in L['who']}, [], [], [], [], 0
        def add(pos, nor, uv, W, tri):
            nonlocal base
            for w in L['who']: V[w].append(pos[w]); NN[w].append(nor[w])
            U.append(uv); j = np.argsort(-W, 1)[:, :4]; J.append(j); Wt.append(np.take_along_axis(W, j, 1)); T_.append(tri + base); base += len(uv)
        for p in o.parts:
            M = {w: OF[w].mesh(l, p) for w in L['who']}
            if CO and p == 'jacket' and l in CG:      # 띠 모양 깃을 떼고 접은 깃을 단다
                dr = CO.drop[l]; keep = np.where(~dr)[0]; new = np.full(len(dr), -1); new[keep] = np.arange(len(keep)); t = M[W0]['tri']; t = new[t[~dr[t].any(1)]]; M = {w: {**{k_: M[w][k_][keep] for k_ in ('v', 'n', 'uv', 'W')}, 'tri': t} for w in M}
                ps, ns, u, wt, t = CG[l]; x, y, w_, h_ = R['collar']; u = u if L.get('hood') else u[:, ::-1]; add(ps, ns, np.stack([(x + 1 + u[:, 0] * (w_ - 2)) / S, (y + 1 + u[:, 1] * (h_ - 2)) / S], 1), wt, t)
            if p == 'jacket' and l != 'far' and TC is not None: M = unlid(M, W0)
            if p == 'jacket' and l != 'far' and 'inset' in L: M = tuck(M, W0)
            RB = None
            if p == 'jacket' and L.get('rib'): keep, old = civil.cut(M[W0]); RB = {w: M[w]['v'][old] for w in M}, M[W0]['W'][old]; ids = np.unique(keep); new = np.full(len(M[W0]['v']), -1); new[ids] = np.arange(len(ids)); M = {w: {**{k_: M[w][k_][ids] for k_ in ('v', 'n', 'uv', 'W')}, 'tri': new[keep]} for w in M}
            m = M[W0]; pf = {w: puff(M[w], w, p) for w in M}; add({w: pf[w][0] for w in M}, {w: pf[w][1] for w in M}, tuv(m['uv'], R[PT.get(p, p)], src[p]), bend(m['W'], pf[W0][0], p, W0) if l != 'far' or p == 'skirt' else m['W'], m['tri'])
            if RB:
                q2 = 'skirt' if 'skirt' in o.parts else 'trousers'; G_ = {w: civil.goreum([dict(v=pf[w][0], tri=m['tri']), (lambda n_, x_: dict(v=x_[0], tri=n_['tri']))(OF[w].mesh(l, q2), puff(OF[w].mesh(l, q2), w, q2))], RB[0][w], people.get(PN(w)).rig.height / 1.68, l) for w in M}; g_ = G_[W0]; x, y, w_, h_ = R['ribbon']
                add({w: G_[w][0] for w in M}, {w: G_[w][1] for w in M}, np.stack([(x + g_[2][:, 0] * w_) / S, (y + 1 + g_[2][:, 1] * (h_ - 2)) / S], 1), civil.gweight(g_[0], RB[0][W0], RB[1]), g_[3])
        if l != 'far': t = TH[W0]; x, y, w_, h_ = R['throat']; add({w: TH[w][0] for w in TH}, {w: TH[w][2] for w in TH}, np.stack([(x + t[4][:, 0] * w_) / S, (y + t[4][:, 1] * h_) / S], 1), t[3], t[1])
        if R.get('shorts'):
            top = OF[W0].mesh('near', 'trousers')['v'][:, 1].max() / people.get(PN(W0)).rig.height * 1.68; vi, t = shorts(l, round(top - .13, 2)); x, y, w_, h_ = R['shorts']; Z0 = people.get('man_kr').v[vi]; a_ = np.abs(np.arctan2(Z0[:, 0], Z0[:, 2] + .01)) / np.pi; pos, nor, Ws = {}, {}, None
            for w in L['who']: pos[w], nor[w], q = closure(OF[w].mesh('near', 'jacket'), lambda m, w=w: puff(m, w, 'jacket')[0], w, vi, t, Z0, puff(OF[w].mesh('near', 'trousers'), w, 'trousers'), L.get('inset', .009)); Ws = q if w == W0 else Ws
            add(pos, nor, np.stack([(x + 2 + a_ * (w_ - 4)) / S, (y + 2 + np.clip((1.02 - Z0[:, 1]) / (1.15 - top), 0, 1) * (h_ - 4)) / S], 1), Ws, t)
        if 'skirt' in o.parts:      # 치마 밑의 종아리
            q = {w: civil.shins(PN(w), l) for w in L['who']}; m = q[W0]; x, y, w_, h_ = R['ribbon']; add({w: q[w][0] for w in q}, {w: q[w][1] for w in q}, np.tile([(x + w_ * .3) / S, (y + h_ * .6) / S], (len(m[0]), 1)), m[2], m[3])      # 흰 속바지
        m = H[l]; li = h['lab'][h['use'][l]]; uv = np.zeros((len(m['v']), 2))
        for i in at: k = li == i; uv[k] = tuv(m['uv'][k], at[i], box[i])
        HW = {w: OF[w].skin(l, ('hands',)) for w in L['who']}; assert all(len(HW[w]['v']) == len(m['v']) for w in HW); WH = wristw(HW, W0, m['W']); add({w: HW[w]['v'] for w in HW}, {w: HW[w]['n'] for w in HW}, uv, WH, m['tri'])
        if l != 'far': add(*stub(HW, W0, uv, WH, m['tri']))
        W4 = np.concatenate(Wt); W4 = np.round(W4 / W4.sum(1, keepdims=True) * 255); W4[:, 0] += 255 - W4.sum(1); J4 = np.where(W4 > 0, np.concatenate(J), 0); tri = np.concatenate(T_)
        for w in L['who']: Z = K if w == W0 else X; Z.add(f'{l}_p_{w}', np.round(bind(np.concatenate(V[w]), J4.astype(int), W4, w) / Q).astype(np.int16)); Z.add(f'{l}_n_{w}', np.round(np.concatenate(NN[w]) * 127).astype(np.int8))
        K.add(f'{l}_uv', np.round(np.clip(np.concatenate(U), 0, 1) * 65535).astype(np.uint16)); K.add(f'{l}_j', J4.astype(np.uint8)); K.add(f'{l}_w', W4.astype(np.uint8)); K.add(f'{l}_i', tri.astype(np.uint16).ravel()); K.m['lod'][l] = [len(W4), len(tri)]; tot.append(len(tri))
    s = K.save(f'{OUT}/{name}.json'); sx = X.save(f'{OUT}/{name}_x.json') if len(L['who']) > 1 else 0; print(name, '삼각형', tot, s // 1024, '+', sx // 1024, 'KB  그림', [os.path.getsize(f'{OUT}/{name}_{k}.webp') // 1024 for k in 'cno'], 'KB  손 조각', len(at))
if __name__ == '__main__':
    for n in sys.argv[1:] or LOOKS: build(n)
