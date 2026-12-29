#!/usr/bin/env python3
# 모의실험 장(raw 10층)들을 게임용 꾸러미로 묶는다.
#   한 꾸러미 = 회색 그림 한 장(4096 폭). 10층(R L T F K A E U V B)을 2칸 x 5줄로 놓고, 층마다 장면들을 빈틈없이 채운 같은 배치(2048 폭)를 쓴다.
#   장면마다 보이는 부분만 잘라 넣고 자리 정보(rects)를 sheets.js 에 적는다.
# 쓰는 법: pack.py            → GROUPS 에 있는 꾸러미 가운데 원본이 모두 있는 것을 다시 묶는다
#          pack.py he fuel    → 그 꾸러미만
import sys, os, glob, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.abspath(HERE + '/../../..'); SIM = G + '/art/g2fx/sim'; OUT = G + '/g2/assets/fx'; W = 2048

def rd(p):
    b = open(p, 'rb').read(); h = np.frombuffer(b[:16], np.int32); return np.frombuffer(b[16:], np.float32).reshape(h[2], h[1], h[0]).copy()
def code(E, g): return np.clip(1 - np.exp(-np.power(np.maximum(E, 0) * g, .45)), 0, 1)
def rs(I, w, h, box): return np.stack([np.asarray(Image.fromarray(p).resize((w, h), Image.LANCZOS if w >= (box[2] - box[0]) else Image.HAMMING, box=box)) for p in I])
class Sky:  # 아래에서부터 채우는 자리 찾기(4px 단위)
    def __init__(s, w): s.w = w; s.top = np.zeros(w // 4, int)
    def flat(s): s.top[:] = s.top.max(); return int(s.top.max())
    def put(s, w, h):
        n = w // 4; best = None
        for x in range(0, s.w // 4 - n + 1):
            y = s.top[x:x + n].max(); waste = (y - s.top[x:x + n]).sum()
            if best is None or (y + h, waste) < best[:2]: best = (y + h, waste, x, y)
        _, _, x, y = best; s.top[x:x + n] = y + h; return x * 4, int(y)

def prep(name, S):
    fs = sorted(glob.glob(f"{SIM}/{S['src']}/f*.raw")); n = S['n']; times = S.get('times'); loop = S.get('loop', 0)
    if len(fs) < n + loop: print(name, '원본 모자람', len(fs), '/', n + loop); return None
    I = [rd(f) for f in fs[:n + loop]]; H0, W0 = I[0].shape[1:]; I = [x if x.shape[2] == W0 else np.clip(rs(x, W0, H0, (0, 0, x.shape[2], x.shape[1])), -99, 99) for x in I]  # 뒤쪽 장면은 작게 그려도 된다
    if loop:  # 끝을 처음과 겹쳐 이어지게
        for i in range(loop):
            k = (i + .5) / loop; k = k * k * (3 - 2 * k); I[i] = I[i] * k + I[n + i] * (1 - k)
        I = I[:n]
    if 'post' in S: I = [S['post'](x, i / (n - 1)) for i, x in enumerate(I)]
    dts = np.full(n, 1. / S['fps']) if 'fps' in S else np.append(np.diff(times), 0); fw_m = S['fw_m']
    if not S.get('still'):
        for i, x in enumerate(I):  # 속도(m/s) → 다음 장까지 움직임(그림 폭 비율), 빈 곳은 가까운 값으로 채운다
            uv = x[7:9] * dts[i] * S.get('tk', 1) / fw_m; w = np.clip(x[5], 0, 1) * (x[5] > .02); sg = W0 / 60
            den = ndi.gaussian_filter(w, sg) + 1e-5; sm = np.stack([ndi.gaussian_filter(c * w, sg) / den for c in uv])
            den2 = ndi.gaussian_filter(w, sg * 5) + 1e-6; far = np.stack([ndi.gaussian_filter(c * w, sg * 5) / den2 for c in uv]); k = np.clip(den / .06, 0, 1); x[7:9] = sm * k + far * (1 - k)
        M = max(float(np.percentile(np.abs(np.concatenate([np.zeros(8)] + [x[7:9][:, x[5] > .05].ravel()[::7] for x in I])), 99.5)), .004)
    else: M = .01
    tiles = []; dens = S['dens']
    for i, x in enumerate(I):
        vis = np.maximum(x[5], code(x[6], S['eg'])) > .012; ys, xs = np.where(vis)
        if len(ys) == 0: ys, xs = np.array([H0 // 2]), np.array([W0 // 2])
        d = dens(i / (n - 1)) if callable(dens) else dens  # 이 장의 그림 폭 전체에 해당하는 px
        sc = d / W0; pad = 4 / sc; x0, x1, y0, y1 = max(0, xs.min() - pad), min(W0, xs.max() + 1 + pad), max(0, ys.min() - pad), min(H0, ys.max() + 1 + pad)
        w = max(int(np.ceil((x1 - x0) * sc / 4) * 4), 8); h = max(int(np.ceil((y1 - y0) * sc / 4) * 4), 8); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; bw, bh = min(w / sc, W0), min(h / sc, H0)
        X0 = min(max(cx - bw / 2, 0), W0 - bw); Y0 = min(max(cy - bh / 2, 0), H0 - bh)
        t = rs(x, w, h, (X0, Y0, X0 + bw, Y0 + bh)); A = np.clip(t[5], 0, 1); e = np.ones((h, w), np.float32); e[0] = e[-1] = 0; e[:, 0] = e[:, -1] = 0; e[1] *= .5; e[-2] *= .5; e[:, 1] *= .5; e[:, -2] *= .5
        A = np.where(A < .008, 0, A) * e; g = S.get('gain', 1.)
        for p in (0, 1, 2, 3, 4, 9): t[p] = np.clip(t[p] * g, 0, 1) * e * (A > 0)
        t[5] = A; t[6] = code(t[6], S['eg']) * e; t[7:9] = t[7:9] / M * .5 + .50196; tiles.append((t, [w, h, X0 / W0, 1 - (Y0 + bh) / H0, (X0 + bw) / W0, 1 - Y0 / H0]))
    d = dict(fw=S['fw'], fh=int(round(S['fw'] * H0 / W0)), n=n, kind=S.get('kind', 0), shape=S.get('shape', 0), base=S['base'], m=fw_m, mv=round(M, 4))
    if times: d['times'] = [round(float(t), 3) for t in times]
    if loop: d['loop'] = True
    print(f"  {name}: {n}장 mv={M:.3f} 투명도 {max(t[0][5].max() for t in tiles):.2f} 불빛 {max(t[0][6].max() for t in tiles):.2f}"); return d, tiles

def group(gname, names, q):
    L = [];
    for k in names:
        r = prep(k, SPEC[k])
        if r is None: continue  # 아직 원본이 없는 것은 빼고 묶는다(그 시트는 임시 그림을 쓴다)
        L.append((k, *r))
    if not L: return None
    sky = Sky(W); bands = []; y0 = 0
    for mode in (1, 0):
        T = [(k, i, t) for k, d, ts in L if (d['kind'] == 1) == (mode == 1) for i, t in enumerate(ts)]
        if not T: continue
        T.sort(key=lambda a: (-a[2][1][1], -a[2][1][0])); D = {k: d for k, d, _ in L}
        for k, i, (t, r) in T: x, y = sky.put(r[0], r[1]); D[k].setdefault('_r', {})[i] = (x, y, r, t)
        y1 = sky.flat(); bands.append([mode, y0, y1 - y0]); y0 = y1
    H = y0; P = np.zeros((10, H, W), np.float32); P[7:9] = .50196
    for k, d, _ in L:
        R = d.pop('_r'); flat = []
        for i in range(d['n']):
            x, y, r, t = R[i]; P[:, y:y + r[1], x:x + r[0]] = t; flat += [x, y, r[0], r[1]] + [int(round(v * 8192)) for v in r[2:]]
        d['pack'] = gname; d['rects'] = flat
    im = np.zeros((5 * H, 2 * W), np.uint8)
    for p in range(10): im[(p // 2) * H:(p // 2 + 1) * H, (p % 2) * W:(p % 2 + 1) * W] = (np.clip(P[p], 0, 1) * 255 + .5).astype(np.uint8)
    os.makedirs(OUT, exist_ok=True); f = f'{OUT}/{gname}.webp'; tmp = f'{G}/art/g2fx/{gname}.webp'; Image.fromarray(im).convert('RGB').save(tmp, quality=q, method=6); os.replace(tmp, f); print(f'{gname}: {W}x{H} {os.path.getsize(f) / 1e6:.2f}MB 띠 {bands}')
    return dict(file=gname + '.webp', h=H, bands=bands), {k: d for k, d, _ in L}

HET = [0, .02, .045, .075, .11, .15, .2, .26, .34, .44, .56, .7, .88, 1.1, 1.36, 1.7, 2.1, 2.6, 3.2, 3.9, 4.7, 5.6, 6.6, 7.8]
FUT = [0, .04, .09, .15, .22, .3, .4, .51, .64, .78, .94, 1.12, 1.32, 1.54, 1.78, 2.05, 2.35, 2.7, 3.1, 3.55, 4.05, 4.6, 5.2, 5.9]
WAT = [0, .05, .11, .18, .27, .38, .52, .7, .92, 1.18, 1.48, 1.82, 2.2, 2.6, 3.05, 3.6]
lerp = lambda a, b, k: a + (b - a) * min(max(k, 0), 1)
def topfade(y0, y1):  # 그림 위쪽 끝을 부드럽게
    def f(x, t):
        H = x.shape[1]; y = 1 - (np.arange(H) + .5) / H; k = np.clip((y1 - y) / (y1 - y0), 0, 1); k = (k * k * (3 - 2 * k))[None, :, None].astype(np.float32); x[:7] *= k; x[9:] *= k; return x
    return f
def sidefade(x, t):  # 양 끝을 부드럽게
    W = x.shape[2]; u = np.abs((np.arange(W) + .5) / W * 2 - 1); k = np.clip((1 - u) / .16, 0, 1); k = (k * k * (3 - 2 * k))[None, None, :].astype(np.float32); x[:7] *= k; x[9:] *= k; return x
_NZ = {}
def noise(H, W, cell, seed=5):  # 가로세로로 이어지는 부드러운 잡음 0..1. cell = 덩어리 크기(그림 폭 비율)
    k = (H, W, cell, seed)
    if k not in _NZ:
        r = np.random.default_rng(seed); a = 0; w = 0
        for o, g in ((1, 1.), (.5, .55), (.25, .3)): b = ndi.gaussian_filter(r.standard_normal((H, W)).astype(np.float32), W * cell * o * .5, mode='wrap'); a = a + g * b / b.std(); w += g * g
        a = a / np.sqrt(w); _NZ[k] = np.clip(.5 + a * .27, 0, 1).astype(np.float32)
    return _NZ[k]
def ragged(x, side=None, top=None, amp=.2, cell=.22, roll=0.):  # 가장자리를 뭉게뭉게한 잡음 모양으로 흩어지게 한다. side=(처음, 끝) top=(처음, 끝)은 가운데에서 가장자리까지 0..1
    H, W = x.shape[1:]; n = np.roll(noise(H, W, cell), -int(round(roll * H)), 0) - .5; k = np.ones((H, W), np.float32)
    if side: u = np.abs((np.arange(W) + .5) / W * 2 - 1)[None, :]; q = np.clip((side[1] - u - n * amp) / (side[1] - side[0]), 0, 1); k *= q * q * (3 - 2 * q); q = np.clip((1 - u) / .05, 0, 1); k *= q
    if top: y = 1 - (np.arange(H) + .5)[:, None] / H; q = np.clip((top[1] - y - n * amp) / (top[1] - top[0]), 0, 1); k *= q * q * (3 - 2 * q); q = np.clip((1 - y) / .03, 0, 1); k *= q
    k = k[None].astype(np.float32); x[:7] *= k; x[9:] *= k; return x
def ringedge(x, t):  # 땅을 기어 퍼지는 먼지 고리가 그림 끝에서 칼로 자른 듯 끊기지 않게, 둥근 앞자락을 뭉게뭉게 흩어지게 한다
    H, W = x.shape[1:]; n = np.roll(noise(H, W, .16), int(t * W * .3), 1) - .5; u = (np.arange(W) + .5)[None, :] / W * 2 - 1; y = 1 - (np.arange(H) + .5)[:, None] / H; v = np.clip((.30 - y) / .30, 0, 1)
    q = np.clip((.97 - np.sqrt(u * u + v * v * .92) - n * .30) / .30, 0, 1); k = (q * q * (3 - 2 * q) * np.clip((1 - np.abs(u)) / .05, 0, 1))[None].astype(np.float32); x[:7] *= k; x[9:] *= k; return x
SPEC = {
    'he': dict(src='he', n=24, times=HET, fw=256, fw_m=12, base=.10, eg=1, shape=1, dens=lambda t: 356 if t * 23 < 8.5 else lerp(316, 196, (t * 23 - 9) / 9), post=topfade(.86, .985)),
    'fuel': dict(src='fuel', n=24, times=FUT, tk=1.2, fw=256, fw_m=28, base=.07, eg=1, shape=2, dens=lambda t: 340 if t * 23 < 9.5 else lerp(300, 192, (t * 23 - 10) / 9), post=lambda x, t: ragged(x, (.80, .97), (.84, .99), .16, .20, t * .35)),
    'column': dict(src='column', n=28, loop=8, fps=7.5, fw=128, fw_m=8.4, base=.02, eg=1, shape=4, dens=112, post=lambda x, t: ragged(x, (.72, .95), (.50, .97), .34, .30, t * 27 / 28)),
    'flame': dict(src='flame', n=24, loop=8, fps=22, fw=128, fw_m=2.4, base=.04, eg=1, shape=3, dens=116, post=topfade(.80, .985)),
    'water': dict(src='water', n=16, times=WAT, fw=128, fw_m=7.2, base=.06, eg=1, shape=1, dens=lambda t: lerp(200, 140, t * 2)),
    **{'puff' + c: dict(src='puff' + c, n=16, fps=5, fw=128, fw_m=4, base=0, eg=1, kind=1, shape=0, dens=112) for c in 'ABCD'},
    **{'spurt' + c: dict(src='spurt' + c, n=16, fps=22, fw=128, fw_m=1.4, base=.10, eg=1, shape=1, dens=lambda t: lerp(190, 112, t * 2)) for c in 'AB'},
    'ring': dict(src='ring', n=16, times=[0, .04, .09, .16, .25, .37, .53, .75, 1.02, 1.37, 1.82, 2.37, 3.07, 3.87, 4.77, 5.77], fw=256, fw_m=18, base=.22, eg=1, shape=0, dens=lambda t: lerp(300, 224, (t * 15 - 6) / 6), post=ringedge),
    'flash': dict(src='flash', n=8, fps=1, fw=128, fw_m=1, base=0, eg=1, kind=2, shape=6, dens=160, still=1),
    'jet': dict(src='jet', n=8, fps=1, fw=96, fw_m=1, base=.055, eg=1, kind=2, shape=6, dens=108, still=1),
}
GROUPS = {'base': (['puffA', 'puffB', 'puffC', 'puffD', 'spurtA', 'spurtB', 'ring', 'flash', 'jet'], 84), 'he': (['he'], 82), 'fuel': (['fuel'], 82), 'burn': (['column', 'flame'], 80), 'water': (['water'], 80)}
FH = dict(column=256, water=256, jet=192, flame=192, ring=80)
if __name__ == '__main__':
    J = G + '/art/g2fx/sheets.json'; cur = json.load(open(J)) if os.path.exists(J) else {'packs': {}, 'sheets': {}}
    for g in (sys.argv[1:] or GROUPS):
        r = group(g, *GROUPS[g])
        if r: cur['packs'][g] = r[0]; cur['sheets'].update(r[1])
    json.dump(cur, open(J, 'w'), separators=(',', ':')); js = lambda d: json.dumps(d, separators=(',', ':'), ensure_ascii=False)
    out = ['// 효과 그림 목록. tools/g2/fx/pack.py 가 만든다(손으로 고치지 말 것). 꾸러미(pack)가 없는 시트는 셰이더가 만든 임시 그림을 쓴다.', '// kind 0 = 땅에 서는 그림(햇빛 두 방향 + 불빛 + 투명도), 1 = 돌려 쓰는 연기 뭉치, 2 = 빛만 더하는 그림', '// rects = 장면마다 여덟 값: 꾸러미 안 자리 x y w h(px, 왼쪽 위 기준), 그림 전체에서 차지하는 범위 u0 v0 u1 v1(8192 분의 1, 왼쪽 아래 기준)', 'export const PACKS = ' + js(cur['packs']) + ';', 'export const SHEETS = {']
    for k, v in SPEC.items():
        d = cur['sheets'].get(k) or dict(fw=v['fw'], fh=FH.get(k, v['fw']), n=v['n'], kind=v.get('kind', 0), shape=v.get('shape', 0), base=v['base'], m=v['fw_m'], **({'times': v['times']} if 'times' in v else {}), **({'loop': True} if v.get('loop') else {}))
        out.append(f'  {k}: {js(d)},')
    open(G + '/art/g2fx/sheets.tmp', 'w').write('\n'.join(out) + '\n};\n'); os.replace(G + '/art/g2fx/sheets.tmp', G + '/g2/js/fx/sheets.js')
    print('파일 합계 %.2f MB, 높이 합 %d' % (sum(os.path.getsize(f) for f in glob.glob(OUT + '/*.webp')) / 1e6, sum(v['h'] for v in cur['packs'].values())))
