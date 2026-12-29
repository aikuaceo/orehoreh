"""Whole people of game 2 in any moment of any clip, drawn without browser or Blender (needs no lane): body + kit parts + weapon, colour, normal and shade pictures, sun and sky.
    /opt/art/bin/python -I tools/g2/chars/posed.py out.png "body=pva parts=head_kr1,cap_pva,belt weapon=mosin clip=crouch_aim t=.5 yaw=25" "…" [size=360,460] [over=art/soldiers3d/over/assets/chars] [kit=…] [frame=.9,.95]
one picture per description; yaw may be a list (25,120,205); lod=near|mid|far; frame = height of the middle, half height (m); pitch = camera looks down (degrees); fov = narrow lens distance view when given"""
import sys, os, json, base64, struct; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]
import numpy as np; import quick; from PIL import Image; from raster import View; from functools import lru_cache
GAMES = quick.GAMES; A = GAMES + '/g2/assets/chars/'; unit = quick.unit; LV = dict(near=0, mid=1, far=2)
qm = lambda a, b: np.stack([a[..., 3] * b[..., 0] + a[..., 0] * b[..., 3] + a[..., 1] * b[..., 2] - a[..., 2] * b[..., 1], a[..., 3] * b[..., 1] - a[..., 0] * b[..., 2] + a[..., 1] * b[..., 3] + a[..., 2] * b[..., 0], a[..., 3] * b[..., 2] + a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0] + a[..., 2] * b[..., 3], a[..., 3] * b[..., 3] - a[..., 0] * b[..., 0] - a[..., 1] * b[..., 1] - a[..., 2] * b[..., 2]], -1)
def mat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
class Moves:
    def __init__(s, f=A + 'anims_man.json'):
        m, a = quick.load(f); s.m = m; s.names = m['names']; s.pa = m['parent']; s.I = {n: i for i, n in enumerate(s.names)}; s.lp = np.array(m['rest']['p'], float); s.lq = np.array(m['rest']['q'], float); q = a['q'].astype(np.int64)
        if m.get('q3'):
            f_ = 32767 / 46339; k = (q[:, 0] & 1) | ((q[:, 1] & 1) << 1); X = q * f_; w = np.sqrt(np.maximum(0, 1073676289 - (X ** 2).sum(1))); o = np.empty((len(q), 4)); i = np.arange(len(q))
            for j in range(4):
                r = k == j; c = [x for x in range(4) if x != j]; o[r, j] = w[r]
                for n, d in enumerate(c): o[r, d] = X[r, n]
            q = o
        s.q = q / 32767.; s.p = a['p'].astype(float); K_ = 1.68 / m['height']; s.lp *= K_; s.p *= K_; s.R0 = s.fk(s.lq, s.lp[1]); s.P0, s.Q0 = s.R0; s.k = 1 / K_
    def fk(s, lq, pel, wpn=None):
        n = len(s.names); P, Q = np.zeros((n, 3)), np.zeros((n, 4)); Q[0] = lq[0]
        for i in range(1, n): a = s.pa[i]; x = pel if i == 1 else wpn if wpn is not None and s.names[i] == 'weapon_r' else s.lp[i]; P[i] = P[a] + mat(Q[a]) @ x; q = qm(Q[a], lq[i]); Q[i] = q / np.linalg.norm(q)
        return P, Q
    def at(s, clip, t):
        c = s.m['clips'][clip]; L = s.lq.copy(); L[c['s']] = s.q[c['so']:c['so'] + len(c['s'])]; x = (t % c['d'] if c['l'] else min(max(t, 0), c['d'])) / c['d'] * (c['n'] - 1); i = min(int(x), c['n'] - 2); u = x - i; na = len(c['a']); a, b = s.q[c['o'] + i * na:c['o'] + (i + 1) * na], s.q[c['o'] + (i + 1) * na:c['o'] + (i + 2) * na]; sg = np.sign((a * b).sum(1, keepdims=True)); sg[sg == 0] = 1; r = a * (1 - u) + b * sg * u; L[c['a']] = r / np.linalg.norm(r, axis=1, keepdims=True); f = lambda o: s.p[o + i] * (1 - u) + s.p[o + i + 1] * u; return s.fk(L, f(c['p']), f(c['w']) if c.get('w', -1) >= 0 else None)
    def mats(s, P, Q):
        M = np.stack([mat(q) @ mat(q0).T for q, q0 in zip(Q, s.Q0)]); T = P - np.einsum('bij,bj->bi', M, s.P0); M, T = np.concatenate([M, np.tile(np.eye(3), (6, 1, 1))]), np.concatenate([T, np.zeros((6, 3))]); qs = lambda i: qm(Q[i], s.Q0[i] * [-1, -1, -1, 1])
        for k, (a, b) in enumerate((('thigh_l', 'calf_l'), ('thigh_r', 'calf_r'), ('upperarm_l', 'lowerarm_l'), ('upperarm_r', 'lowerarm_r'))): i, j = s.I[a], s.I[b]; x, y = qs(i), qs(j); h = x + y * (1 if x @ y >= 0 else -1); R = mat(h / np.linalg.norm(h)); M[59 + k] = R; T[59 + k] = P[j] - R @ s.P0[j]      # 무릎·팔꿈치의 돕는 뼈(rig.js helpers)
        i, l, r = s.I['pelvis'], s.I['calf_l'], s.I['calf_r']; f_ = M[i] @ [0, 0, 1.]; y_ = np.arctan2(f_[0], f_[2]); u = np.clip((P[i][1] - .56) / .24, 0, 1); u = u * u * (3 - 2 * u); hq = np.array([0, np.sin(y_ / 2), 0, np.cos(y_ / 2)]); R = mat(hq); J_ = s.P0[i]; Th = M[i] @ J_ + T[i] - R @ J_; a, b = qs(l), qs(r); h = a + b * (1 if a @ b >= 0 else -1); h /= np.linalg.norm(h); C_ = mat(h); K_ = (s.P0[l] + s.P0[r]) / 2; Tc = (M[l] @ K_ + T[l] + M[r] @ K_ + T[r]) / 2 - C_ @ K_
        q = h * (1 - u) + hq * (1 if hq @ h >= 0 else -1) * u; R = mat(q / np.linalg.norm(q)); g_ = J_ * u + K_ * (1 - u); M[63] = R; T[63] = u * (mat(hq) @ g_ + Th) + (1 - u) * (C_ @ g_ + Tc) - R @ g_      # 치마의 흔들리는 뼈(rig.js hang): 서 있으면 골반에서 곧게, 앉으면 두 종아리의 가운데
        return M, T
    def skin(s, v, n, J, W, P, Q): M, T = s.mats(P, Q); w = W / np.maximum(W.sum(1, keepdims=True), 1e-9); return np.einsum('vk,vkij,vj->vi', w, M[J], v) + np.einsum('vk,vki->vi', w, T[J]), unit(np.einsum('vk,vkij,vj->vi', w, M[J], n))
@lru_cache(None)
def moves(skel='man'):
    """다른 뼈대(여자·노인·아이): 키를 1.68m 로 늘리고, 점은 남자 뼈대의 마디 자리에 묶여 있다(bake_body.bind). 제 동작이 없으면 남자 동작을 빌린다"""
    if skel == 'man': return Moves()
    n = f'anims_{skel}.json'; o = Moves(next(p for p in (A + n, GAMES + '/art/human/for_g2/' + n) if os.path.exists(p))); o.P0 = moves().R0[0]; return o
SK = dict(woman='woman', em='elder_man', ew='elder_woman', child='child')
@lru_cache(None)
def pics(f, small=0): im = Image.open(f).convert('RGB'); im = im.resize((small, small), Image.BOX) if small else im; return np.asarray(im, float)
@lru_cache(None)
def kitix(K): return json.load(open(K + 'index.json'))
@lru_cache(None)
def pack(f): raw = base64.b64decode(json.load(open(f))['b64']); n = struct.unpack('<I', raw[:4])[0]; return raw, 4 + n, json.loads(raw[4:4 + n])['m']
def part(K, n, lv):
    ix = kitix(K); e = ix['parts'].get(n); w = e is None; e = e or ix['weapons'][n]; raw, b, m = pack(K + ix['packs'][e['pack']]); l = m[('w_' if w else '') + n]; off, nv, ni, ox, oy, oz, s, sk = l[min(lv, len(l) - 1)]; a4 = lambda x: x + ((-x) & 3); p = off; rd = lambda t, c: np.frombuffer(raw, t, c, b + p)
    P = rd(np.int16, nv * 3).reshape(-1, 3) * (s / 32767) + [ox, oy, oz]; p = a4(p + nv * 6); N = rd(np.int8, nv * 3).reshape(-1, 3) / 127.; p = a4(p + nv * 3); U = rd(np.uint16, nv * 2).reshape(-1, 2) / 65535.; p = a4(p + nv * 4); C = rd(np.uint8, nv * 3).reshape(-1, 3) / 255.; p = a4(p + nv * 3); J = W = None
    if sk: J = rd(np.uint8, nv * 4).reshape(-1, 4); p = a4(p + nv * 4); W = rd(np.uint8, nv * 4).reshape(-1, 4).astype(float); p = a4(p + nv * 4)
    I = rd(np.uint16, ni).reshape(-1, 3).astype(int); return dict(v=P, n=unit(N), uv=U, c=C, J=J, W=W, tri=I, e=e, weapon=w)
def person(d, body, kit):
    """-> list of (v, n, uv, tri, C, N, O, colours)"""
    M = moves(SK.get(d.get('who'), 'man')); lv = d.get('lod', 'near'); P, Q = M.at(d.get('clip', 'idle_guard'), float(d.get('t', .4))) if d.get('clip') != 'rest' else (M.P0, M.Q0); B = d['body']; F = body if os.path.exists(body + B + '.json') else A + 'body/'; m, a = quick.load(F + B + '.json'); who = d.get('who', m['who'][0]); a = a if f'{lv}_p_{who}' in a else {**a, **quick.load(F + B + '_x.json')[1]}; W = a[lv + '_w'].astype(float); J = a[lv + '_j'].astype(int); v = a[f'{lv}_p_{who}'] * m['quant']; n = unit(a[f'{lv}_n_{who}'] / 127.); v, n = M.skin(v, n, J, W, P, Q); C, N, O = (pics(f'{F}{B}_{s}.webp') for s in 'cno'); O = np.asarray(Image.fromarray(O.astype(np.uint8)).resize(C.shape[1::-1], Image.BILINEAR), float); T_ = a[lv + '_i'].reshape(-1, 3).astype(int); U_ = a[lv + '_uv'] / 65535.; h_ = m['rects'].get('shorts'); g_ = np.zeros(len(T_), int)
    if h_: q_ = U_ * 1024; g_ = np.where(((q_[:, 0] > h_[0]) & (q_[:, 0] < h_[0] + h_[2]) & (q_[:, 1] > h_[1]) & (q_[:, 1] < h_[1] + h_[3]))[T_].all(1), 1 + (a[f'{lv}_p_{who}'][T_][:, :, 0].mean(1) > 0), 0)      # 엉덩이 천은 좌우가 같은 그림 자리를 쓰므로 따로 그린다
    o = [(v, n, U_, T_[g_ == 0], C, N, O, None)] + ([(v, n, None, T_[g_ > 0], C[int(h_[1] + h_[3] * .5), int(h_[0] + h_[2] * .5)] * .8, None, None, None)] if (g_ > 0).any() else [])
    K = kit if os.path.exists(kit + 'index.json') else A + 'kit/'; ix = kitix(K); hs = float(d.get('head', 1.0)); hc = np.array([0, 1.52, .03]); S = 1024
    for x in [q for q in d.get('parts', '').split(',') if q] + ([d['weapon']] if d.get('weapon') else []):
        r = part(K, x, LV[lv]); k = r['e'].get('kind'); v, n = r['v'], r['n']
        if r['weapon']: b = M.I['weapon_r']; R = mat(Q[b]); v, n = v @ R.T + P[b], n @ R.T
        else:
            if k in ('head', 'hair', 'hat'):
                fit = kitix(K)['parts'].get(d.get('face', ''), {}).get('fit', [1, 0]) if k == 'hat' else [1, 0]; y = v[:, 1]; g = np.clip((y - 1.44) / .06, 0, 1)[:, None]; v = v + (v - hc) * (hs - 1) * g
            if r['J'] is None: J, W = np.full((len(v), 4), M.I[r['e'].get('bone', 'head')]), np.tile([1., 0, 0, 0], (len(v), 1))
            else: J, W = r['J'].astype(int), r['W']
            v, n = M.skin(v, n, J, W, P, Q)
        o.append((v, n, r['uv'], r['tri'], *(pics(K + ix['tex_' + s], S) for s in 'cno'), r['c']) if k == 'head' else (v, n, r['uv'], r['tri'], pics(K + ix['tex_c'], S), None, None, r['c']))      # 머리가 아닌 부품은 좌우가 같은 그림을 쓰므로 점마다 빛을 셈한다
    return o
def draw(L, yaw=25., pitch=6., frame=(.9, .95), size=(360, 460), light='day', tints=None, fov=None, dist=8.):
    r, q = np.radians(yaw), np.radians(pitch); fw = np.array([np.sin(r) * np.cos(q), np.sin(q), np.cos(r) * np.cos(q)]); rt = np.array([np.cos(r), 0, -np.sin(r)]); sun = unit(rt * -.55 + np.array([np.sin(r), 0, np.cos(r)]) * .55 + np.array([0, .75, 0])); at = np.array([0, frame[0], .06]); kw = dict(fov=fov) if fov else dict(ortho=frame[1]); K = dict(day=dict(k=(2.7, 2.5, 2.2), sky=(.50, .56, .66), gnd=(.26, .23, .19)), overcast=dict(k=(.35, .35, .35), sky=(1.25, 1.3, 1.38), gnd=(.42, .39, .34)), night=dict(k=(.5, .6, .8), sky=(.22, .26, .36), gnd=(.08, .08, .09)))[light]
    V = View(*size, eye=at + fw * dist, at=at, key=(0, 1, 0), keycol=(0, 0, 0), sky=(1, 1, 1), gnd=(1, 1, 1), rim=0., exposure=.72, bg=(.42, .46, .48), **kw)
    for i, (v, n, uv, tri, C, N, O, c) in enumerate(L):
        if uv is None: b_ = (n[:, 1:2] * .5 + .5); lin_ = (np.asarray(C) / 255.) ** 2.2 * (np.clip(n @ sun, 0, 1)[:, None] * np.array(K['k']) * .55 + np.array(K['sky']) * b_ + np.array(K['gnd']) * (1 - b_)); V.mesh(v, tri, np.clip(lin_, 0, 4), n, False); continue
        if N is None: b_ = (n[:, 1:2] * .5 + .5); L_ = np.clip(n @ sun, 0, 1)[:, None] * np.array(K['k']) + np.array(K['sky']) * b_ + np.array(K['gnd']) * (1 - b_); V.mesh(v, tri, L_ * (1 if c is None else c), n, False, np.stack([uv[:, 0], 1 - uv[:, 1]], 1), ((np.asarray(C) / 255.) ** 2.2).astype(np.float32)); continue
        tx, _ = quick.lit((v, n), tri, uv, C, N, O, sun=sun, tint=(tints or {}).get(i, (1, 1, 1)), **K); V.mesh(v, tri, (1, 1, 1) if c is None else np.clip(c, 0, 1) * 1., n, False, np.stack([uv[:, 0], 1 - uv[:, 1]], 1), tx.astype(np.float32))
    return np.asarray(V.image())
def main(a):
    out, specs, kw = a[0], [], {}
    for x in a[1:]:
        if ' ' in x or 'body=' in x: specs.append(dict(y.split('=', 1) for y in x.split()))
        else: k, v = x.split('=', 1); kw[k] = v
    over = GAMES + '/' + kw.pop('over', 'art/soldiers3d/over/assets/chars') + '/'; kit = GAMES + '/' + kw.pop('kit', 'art/soldiers3d/over/assets/chars/kit') + '/'; cols = int(kw.pop('cols', 0)); size = tuple(int(x) for x in kw.pop('size', '360,460').split(',')); o = []
    for d in specs:
        L = person(d, over + 'body/', kit); fr = tuple(float(x) for x in d.get('frame', kw.get('frame', '.9,.95')).split(','))
        for y in d.get('yaw', kw.get('yaw', '25')).split(','): o.append(draw(L, float(y), float(d.get('pitch', kw.get('pitch', 6))), fr, size, d.get('light', kw.get('light', 'day'))))
    c = cols or len(o); o += [np.zeros_like(o[0])] * (-len(o) % c); Image.fromarray(np.concatenate([np.concatenate(o[i:i + c], 1) for i in range(0, len(o), c)], 0)).save(out)
if __name__ == '__main__': main(sys.argv[1:])
