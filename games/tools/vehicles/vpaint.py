# vpaint.py — 텍스처를 칸마다 칠한다. 모든 무늬는 "차의 어느 자리인가"(3차원 위치)로 정하므로 전개 모양과 상관없다.
# 결과: 색(sRGB), 가림·거칠기·금속(ORM), 법선. 불탄 차 색(burnt)도 같은 지도에서 만든다.
import numpy as np, os, math, time
from vkit import *
import vbake
from scipy.ndimage import gaussian_filter, map_coordinates

H = os.path.dirname(os.path.abspath(__file__)); G = os.path.dirname(os.path.dirname(H)); NF = G + '/art/vehicles/cache/noise.npy'
_vol = None
def vol():
    """이어 붙는 3차원 노이즈 덩어리(네 겹)"""
    global _vol
    if _vol is None:
        if os.path.exists(NF): _vol = np.load(NF)
        else:
            r = np.random.default_rng(1950); L = []
            for k in range(4): x = gaussian_filter(r.standard_normal((72, 72, 72)), 1.05, mode='wrap'); L.append(((x - x.mean()) / x.std()).astype(np.float32))
            _vol = np.stack(L); os.makedirs(os.path.dirname(NF), exist_ok=True); np.save(NF, _vol)
    return _vol
def N(p, f, o=4, seed=0, gain=.5, s=(1, 1, 1)):
    """평균 0, 표준편차 1 쯤인 겹친 노이즈. f = 1 m 안의 얼룩 수"""
    V = vol(); q = p.astype(np.float32, copy=False) * (np.array(s, np.float32) * np.float32(f * 3.4)); r = np.zeros(len(p), np.float32); a, t = 1.0, 0.0
    for k in range(o):
        off = (np.array([hash01(seed, k, 1), hash01(seed, k, 2), hash01(seed, k, 3)]) * 71).astype(np.float32); r += np.float32(a) * map_coordinates(V[(seed + k) % 4], (q * np.float32(2 ** k) + off).T, order=1, mode='grid-wrap', prefilter=False, output=np.float32); t += a * a; a *= gain
    return r / math.sqrt(t)
def sm(a, b, x): t = np.clip((x - a) / (b - a + 1e-12), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (np.asarray(b, np.float32) - a) * t[:, None]
def C(*c): return np.array(c, np.float32) / 255

# 재질 기본값: 색, 거칠기, 금속
BASE = dict(clear=((90, 104, 108), .08, 0), paint=((78, 82, 52), .66, 0), cast=((76, 80, 51), .72, 0), wheel=((76, 79, 51), .70, 0), metal=((88, 84, 78), .50, .75), gunmetal=((72, 76, 50), .60, 0), rubber=((46, 44, 42), .90, 0), track=((82, 72, 62), .62, .45), wood=((158, 130, 92), .82, 0), woodp=((80, 82, 54), .78, 0), canvas=((112, 106, 76), .95, 0), glass=((30, 36, 40), .10, 0), dark=((20, 20, 20), .9, 0), grille=((62, 64, 44), .72, 0), exhaust=((92, 66, 50), .88, .1),
            lamp=((206, 208, 200), .16, 0), lampred=((120, 22, 18), .25, 0), cable=((74, 68, 62), .62, .55), leather=((88, 60, 40), .78, 0), rope=((150, 128, 90), .95, 0), drum=((112, 48, 36), .62, 0), jerry=((76, 80, 52), .64, 0), burlap=((134, 118, 86), .97, 0), black=((34, 34, 34), .62, 0), brass=((150, 118, 60), .38, .85), white=((206, 204, 194), .6, 0), hullred=((96, 40, 32), .72, 0), hullgrey=((104, 112, 118), .62, 0), deck=((86, 92, 94), .78, 0), alu=((168, 170, 172), .36, .85), blue=((38, 48, 66), .55, 0), skin=((112, 106, 76), .95, 0), seat=((92, 88, 62), .9, 0), coal=((24, 23, 24), .8, 0), sand=((140, 122, 90), .97, 0), dial=((40, 40, 40), .5, 0), yellow=((196, 156, 40), .6, 0), red=((140, 34, 26), .6, 0), flag=((236, 234, 226), .9, 0), mast=((150, 124, 84), .7, 0))

class P:
    """칠하는 동안의 자료 묶음"""
    pass

def decal_mask(t, dens):
    """글자·별 그림을 흑백으로 만든다"""
    from PIL import Image, ImageDraw, ImageFont
    S = 256
    if 'star' in t:
        im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); c = S / 2; R = S * .47; r = R * .382; pts = []
        for i in range(10): a = -math.pi / 2 + i * math.pi / 5; q = R if i % 2 == 0 else r; pts.append((c + q * math.cos(a), c + q * math.sin(a)))
        d.polygon(pts, fill=255)
        if t.get('ringw'): d.ellipse((2, 2, S - 3, S - 3), outline=255, width=int(S * .045))
        if t.get('circle'): d.ellipse((2, 2, S - 3, S - 3), outline=255, width=int(S * .05))
        return np.asarray(im, np.float32) / 255
    if 'bar' in t: return np.ones((8, 64), np.float32)
    if 'roundel' in t:                          # 별과 양쪽 막대(미 공군 표지)
        im = Image.new('L', (S * 2, S), 0); d = ImageDraw.Draw(im); c = S; R = S * .40; r = R * .382; pts = []
        d.rectangle((S * .04, S * .37, S * 1.96, S * .67), fill=255)
        d.ellipse((c - S * .44, S / 2 - S * .44, c + S * .44, S / 2 + S * .44), fill=70)
        for i in range(10): a = -math.pi / 2 + i * math.pi / 5; q = R if i % 2 == 0 else r; pts.append((c + q * math.cos(a), S / 2 + q * math.sin(a)))
        d.polygon(pts, fill=255); return np.asarray(im, np.float32) / 255
    f = ImageFont.truetype(G + '/shared/fonts/' + t.get('font', FONT), int(S * .9)); bb = f.getbbox(t['text'], stroke_width=t.get('bold', 0)); im = Image.new('L', (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), 0); d = ImageDraw.Draw(im); d.text((4 - bb[0], 4 - bb[1]), t['text'], font=f, fill=255, stroke_width=t.get('bold', 0))
    a = np.asarray(im, np.float32) / 255
    if t.get('stencil'):                        # 글자 가운데를 끊어 스텐실처럼
        w = a.shape[1]; k = max(3, int(a.shape[0] * .055)); cy = a.shape[0] // 2; a = a.copy(); a[cy - k // 2:cy + k // 2 + 1] *= .0
    return a
def rgba_decal(k):
    """색이 있는 표지. 크기 128:63 안팎의 RGBA (0..1)"""
    from PIL import Image, ImageDraw
    U = 512; W, Hh = U * 2, U; im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); BL, WH, RD = (32, 42, 74, 255), (222, 220, 212, 255), (158, 34, 34, 255); cx, cy, R = W / 2, Hh / 2, U * .44; e = U * .030
    x0, x1, y0, y1 = cx - R * 2.0, cx + R * 2.0, cy - R * .26, cy + R * .26
    if k in ('usaf', 'rokaf'):
        d.rectangle((x0 - e, y0 - e, x1 + e, y1 + e), fill=BL); d.rectangle((x0, y0, x1, y1), fill=WH); d.rectangle((x0, cy - R * .085, x1, cy + R * .085), fill=RD)
    if k == 'taegukgi':                         # 태극기(국기법 비례 3:2). 깃대는 왼쪽
        W = 1080; Hh = 720; im = Image.new('RGBA', (W, Hh), (238, 236, 228, 255)); d = ImageDraw.Draw(im); u = Hh / 24; c = np.array((W / 2, Hh / 2)); r = 6 * u; th = math.atan2(24, 36); RD, BL, BK = (196, 34, 48, 255), (24, 62, 132, 255), (24, 24, 26, 255); b = (c[0] - r, c[1] - r, c[0] + r, c[1] + r); g = math.degrees(th)
        d.pieslice(b, 180 + g, 360 + g, fill=RD); d.pieslice(b, g, 180 + g, fill=BL); ax = np.array((math.cos(th), math.sin(th))); q = c - ax * r / 2; d.ellipse((q[0] - r / 2, q[1] - r / 2, q[0] + r / 2, q[1] + r / 2), fill=RD); q = c + ax * r / 2; d.ellipse((q[0] - r / 2, q[1] - r / 2, q[0] + r / 2, q[1] + r / 2), fill=BL)
        for sx, sy, bars in ((-1, -1, (1, 1, 1)), (1, 1, (0, 0, 0)), (1, -1, (0, 1, 0)), (-1, 1, (1, 0, 1))):       # 건 곤 감 리
            e = np.array((sx * math.cos(th), sy * math.sin(th))); n_ = np.array((-e[1], e[0]))
            for i, full in enumerate(bars):
                o = c + e * u * (6 + 3 + .5 + 1.5 * i)
                for a0, a1 in (((-3, 3),) if full else ((-3, -.25), (.25, 3))): d.polygon([tuple(o + n_ * a * u + e * h_ * u) for a, h_ in ((a0, -.5), (a1, -.5), (a1, .5), (a0, .5))], fill=BK)
        return np.asarray(im, np.float32) / 255
    if k == 'usaf':
        d.ellipse((cx - R - e, cy - R - e, cx + R + e, cy + R + e), fill=BL); pts = []
        for i in range(10): a = -math.pi / 2 + i * math.pi / 5; q = R if i % 2 == 0 else R * .382; pts.append((cx + q * math.cos(a), cy + q * math.sin(a)))
        d.polygon(pts, fill=WH)
    elif k == 'rokaf':                          # 태극: 위 빨강, 아래 파랑. 왼쪽 작은 원은 빨강, 오른쪽 작은 원은 파랑
        d.ellipse((cx - R - e, cy - R - e, cx + R + e, cy + R + e), fill=BL); d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=WH); r = R * .86; TR, TB = (188, 36, 44, 255), (28, 62, 132, 255); b = (cx - r, cy - r, cx + r, cy + r)
        d.pieslice(b, 180, 360, fill=TR); d.pieslice(b, 0, 180, fill=TB); d.ellipse((cx - r, cy - r / 2, cx, cy + r / 2), fill=TR); d.ellipse((cx, cy - r / 2, cx + r, cy + r / 2), fill=TB)
    return np.asarray(im, np.float32) / 255
FONT = 'BlackHanSans-Regular.ttf'
def find_font():
    global FONT
    fs = os.listdir(G + '/shared/fonts')
    for want in ('DoHyeon', 'Do_Hyeon', 'dohyeon', 'BlackHan', 'Noto'):
        for f in fs:
            if want.lower() in f.lower().replace('-', '') and f.lower().endswith(('.ttf', '.otf', '.woff2', '.woff')): FONT = f; return

def layout(v, R):
    """전개 지도를 만들고 부속별 제자리 좌표까지 준비"""
    m = vbake.maps(v, R); m.pcs = v.pieces; return m

def local_coords(v, m, sel, i):
    """부품 i 의 칸들을 부속 자체 좌표로 되돌린다(바퀴·링크 무늬용)"""
    p = v.pieces[i]; loc = p.opt.get('loc'); q = m.p[sel]
    if loc is None: return q - np.array(v.world_pivot(p.node), np.float32)
    Rm, t = loc; return (q - np.array(t, np.float32)) @ np.array(Rm, np.float32)

def patterns(v, m, h, shade, col, ro, me):
    """부속마다의 생김새 무늬(바퀴살, 접지 무늬, 궤도판, 철망, 널판지, 밧줄 꼬임 …) → 높이 h(m), 음영 shade"""
    fine_ = lambda s: N(m.p[s], 14, 3, 3)
    order = np.argsort(m.piece, kind='stable'); b = np.searchsorted(m.piece[order], np.arange(len(v.pieces) + 1))
    for i, p in enumerate(v.pieces):
        s = order[b[i]:b[i + 1]]
        if not len(s) or p.owner is not None: continue
        o = p.opt; mt = p.mat; q = None
        def L():
            nonlocal q
            if q is None: q = local_coords(v, m, s, i)
            return q
        if o.get('spokes'):                     # 부챗살 바퀴 원판: 살 사이가 움푹하다
            l = L(); r = np.hypot(l[:, 1], l[:, 2]); a = np.arctan2(l[:, 2], l[:, 1]); k = o['spokes']; f = np.abs(((a * k / TAU) % 1) - .5) * 2; r0, r1 = o.get('span', (.40, .74)); RR = r.max() * 1.0
            t = sm(r0, r0 + .06, r / RR) * (1 - sm(r1 - .05, r1, r / RR)); w = 1 - sm(.34, .56, f * (.75 + .5 * (1 - r / RR))) if o.get('ribs', 1) else 0; d = t * (1 - (1 - sm(.30, .52, f))); d = t * sm(.30, .50, f); h[s] -= .016 * d; shade[s] *= 1 - .62 * d * (1 if (l[:, 0] > 0).any() else 1)
        if o.get('holes'):                      # 둥근 구멍 뚫린 원판
            l = L(); r = np.hypot(l[:, 1], l[:, 2]); a = np.arctan2(l[:, 2], l[:, 1]); k = o['holes']; RR = o.get('R', r.max()); rc = RR * o.get('hr', .66); da = (((a * k / TAU) % 1) - .5) * TAU / k; dd = np.hypot(r * np.cos(da) - rc, r * np.sin(da)); w = RR * o.get('hs', .10); d = 1 - sm(w * .82, w, dd); h[s] -= .012 * d; shade[s] *= 1 - .93 * d; rim = np.exp(-((dd - w * 1.15) / (w * .16)) ** 2); h[s] += .003 * rim
        if o.get('tread'):
            l = L(); R, w = o['R'], o['w']; r = np.hypot(l[:, 1], l[:, 2]); a = np.arctan2(l[:, 2], l[:, 1]) / TAU; x = l[:, 0] / (w / 2); out = sm(R - .045 * R / .4, R - .012 * R / .4, r); kind = o['tread']; n = round(26 * R / .4 / 2) * 2
            if kind == 'ndt': g = np.abs((((a * n) + .5 * (x > 0)) % 1) - .5) * 2; lug = sm(.40, .54, g) * sm(.16, .24, np.abs(x)); mid = sm(.3, .45, np.abs((((a * n * 2)) % 1) - .5) * 2) * (1 - sm(.10, .16, np.abs(x))); lug = np.maximum(lug, mid)
            elif kind == 'lug': g = (((a * n * .8) + .5 * (x > 0) - np.abs(x) * .55) % 1); lug = sm(0, .08, g) * (1 - sm(.44, .52, g)) * sm(.04, .10, np.abs(x))
            elif kind == 'road': lug = np.minimum(sm(.10, .22, np.abs(((x * 2.6 + .12 * np.sin(a * TAU * n * 1.5)) % 1) - .5) * 2), 1)
            else: lug = np.ones(len(s))
            h[s] += .012 * R / .4 * (lug - 1) * out; shade[s] *= 1 - .6 * (1 - lug) * out
            sw = 1 - sm(R - .06 * R / .4, R - .035 * R / .4, r); h[s] += sw * .0016 * np.sin(r * 2 * np.pi / (.016 * R / .4)) * sm(0, .02, r - r.min() - .02)
        if mt == 'track' and o.get('loc') is not None and o.get('pat', 'waffle'):
            l = L(); k = o.get('pat', 'waffle'); outer = 1 - sm(-.012, -.004, l[:, 1])
            if k == 'waffle':
                gx = np.abs(((l[:, 0] / .083) % 1) - .5) * 2; gz = np.abs(l[:, 2]) / .086; web = np.maximum(sm(.70, .86, gx), np.maximum(1 - sm(.06, .14, gz), sm(.80, .92, gz))); h[s] += outer * .014 * (web - 1); shade[s] *= 1 - .55 * outer * (1 - web)
            elif k == 'chevron':
                f = ((l[:, 2] / .15 + np.abs(l[:, 0]) * 2.4) % 1); web = sm(.18, .30, f) * (1 - sm(.62, .74, f)); h[s] += outer * .016 * (web - 1); shade[s] *= 1 - .5 * outer * (1 - web)
        if mt == 'grille' or o.get('louver'):
            l = m.p[s]; ax = o.get('along', 2); ax = 'xyz'.index(ax) if isinstance(ax, str) else ax; sp = o.get('louver', .05) if o.get('louver') else .05; f = ((l[:, ax] / sp) % 1); sl = sm(.0, .16, f) * (1 - sm(.62, .9, f)); h[s] += .010 * (sl - 1); shade[s] *= .30 + .70 * sl
            if o.get('mesh'): pass
        if o.get('meshgrid'):
            l = m.p[s]; sp = o['meshgrid']; ax = o.get('axes', (0, 2)); f = np.maximum(sm(.55, .8, np.abs(((l[:, ax[0]] / sp) % 1) - .5) * 2), sm(.55, .8, np.abs(((l[:, ax[1]] / sp) % 1) - .5) * 2)); shade[s] *= .25 + .75 * f; h[s] += .003 * (f - 1)
        if o.get('twist'):
            U = m.uvp[s]; f = np.sin((U[:, 0] * 1.0 + U[:, 1] * .55) * TAU / .0145); h[s] += .0016 * f; shade[s] *= .82 + .18 * (f > -.5)
        if mt in ('wood', 'woodp') or o.get('planks'):      # 나뭇결과 널판지 이음. planks=줄 수(또는 (축,폭)), axisp=널이 늘어선 축, grain=결 방향
            l = L() if o.get('loc') is not None else m.p[s]; A3 = lambda a: 'xyz'.index(a) if isinstance(a, str) else a; ext = l.max(0) - l.min(0); ax = A3(o.get('grain', int(np.argmax(ext)))); st = [24, 24, 24]; st[ax] = 1.4; g = N(l, 1, 4, i % 11, s=st, gain=.7); h[s] += .0012 * g; f = np.clip(g * .5, -1, 1); shade[s] *= 1 - .22 * np.maximum(0, -f); col[s] *= (1 + .13 * f)[:, None]
            if mt == 'woodp': wr = sm(.75, 1.7, N(l, 1, 4, 13 + i % 5, s=[9 if a != ax else 1.1 for a in range(3)]) + .35 * fine_(s)); col[s] = mix(col[s], C(138, 118, 88) * (1 + .12 * f)[:, None], wr * .75 * v.paint.get('wear', 1)); ro[s] += .1 * wr
            if o.get('planks'):
                if isinstance(o['planks'], tuple): a2, wd = o['planks']; c0 = o.get('plank0', 0)
                else: a2 = A3(o.get('axisp', 'y')); lo = l[:, a2].min(); wd = (l[:, a2].max() - lo) / o['planks']; c0 = lo
                t = (l[:, a2] - c0) / wd; gw = .005 / wd; f = np.abs((t % 1) - .5) * 2; gap = sm(1 - gw * 5, 1 - gw * 1.6, f); h[s] -= .007 * gap; shade[s] *= 1 - .80 * gap; k = np.floor(t + 1e-4).astype(int); tone = np.array([hash01(int(z), 5, i) for z in range(int(k.min()), int(k.max()) + 1)], np.float32)[k - k.min()]; col[s] *= (.84 + .32 * tone)[:, None]
        if mt == 'cast': h[s] += .0011 * N(m.p[s], 26, 3, 5) + .0008 * N(m.p[s], 7, 2, 9)
        if mt in ('canvas', 'burlap', 'seat'):
            l = m.p[s]; h[s] += .006 * N(l, 3.2, 3, 21) * o.get('wrinkle', 1) + .0006 * N(l, 60, 2, 22)
        if o.get('jerry'):                      # 기름통 눌림 무늬(X자)
            l = L(); u, w = l[:, 0], l[:, 1] - .215; d = np.minimum(np.abs(u * .78 - w * .62), np.abs(u * .78 + w * .62)); ins = sm(.155, .125, np.abs(u)) * sm(.19, .155, np.abs(w)); front = sm(.055, .07, np.abs(l[:, 2])); k = ins * (1 - sm(.010, .022, d)) * front; h[s] -= .008 * k; shade[s] *= 1 - .35 * k
        if o.get('ribs'):                       # 눌러 만든 갈비(골) : (축, 간격, 폭, 깊이)
            a2, sp, wd, dp = o['ribs']; l = m.p[s]; f = np.abs((((l[:, a2] - o.get('rib0', 0)) / sp) % 1) - .5) * sp; k = 1 - sm(wd * .35, wd * .5, f); h[s] += dp * k; shade[s] *= 1 - .25 * np.exp(-((f - wd * .5) / (wd * .18)) ** 2)
        if o.get('panel'):                      # 판 이음선 : [(축, 자리), …]
            l = m.p[s]
            for a2, c0 in o['panel']: d = np.abs(l[:, a2] - c0); k = 1 - sm(.0025, .007, d); h[s] -= .003 * k; shade[s] *= 1 - .55 * k

def stamp_points(v, m, h, shade):
    """볼트·리벳을 높이 무늬로 찍는다. v.stamps = [(점들, 반지름, 높이)]"""
    if not v.stamps: return
    from scipy.spatial import cKDTree
    T = cKDTree(m.p, leafsize=48, balanced_tree=False, compact_nodes=False)
    for pts, r, hh in v.stamps:
        for q, ids in zip(pts, T.query_ball_point(np.array(pts), r * 1.9, workers=1)):
            if not ids: continue
            ids = np.array(ids); d = np.linalg.norm(m.p[ids] - np.array(q, np.float32), axis=1); h[ids] += hh * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)); shade[ids] *= 1 - .45 * np.exp(-((d - r * 1.12) / (r * .28)) ** 2)

def seams(v, m, h, shade, me, edgew):
    """용접선·이음선. v.seams = [(점들, 폭, 높이, 종류)]"""
    from scipy.spatial import cKDTree
    for pts, w, hh, kind in v.seams:
        P0 = np.array(pts, float); seg = []
        for a, b in zip(P0[:-1], P0[1:]): L = np.linalg.norm(b - a); k = max(2, int(L / (w * .5))); seg.append(a + (b - a) * np.linspace(0, 1, k)[:, None])
        S = np.concatenate(seg); lo, hi = S.min(0) - w * 2.5, S.max(0) + w * 2.5; near = np.nonzero(((m.p > lo.astype(np.float32)) & (m.p < hi.astype(np.float32))).all(1))[0]
        if not len(near): continue
        d, _ = cKDTree(S).query(m.p[near], distance_upper_bound=w * 2.5, workers=1); g = np.isfinite(d); ok = near[g]; x = d[g].astype(np.float32)
        if kind == 'weld': bead = np.sqrt(np.clip(1 - (x / w) ** 2, 0, 1)); h[ok] += hh * bead * (1 + .35 * N(m.p[ok], 45, 2, 31)); shade[ok] *= 1 - .3 * np.exp(-((x - w * 1.1) / (w * .4)) ** 2)
        else: k = 1 - sm(w * .4, w, x); h[ok] -= hh * k; shade[ok] *= 1 - .6 * k

def to_normal(m, h, strength=1.0):
    """높이(m) → 탄젠트 공간 법선. 전개 조각 밖은 이웃 값으로 메운 뒤 미분한다"""
    R = m.R; Hh = np.zeros(R * R, np.float32); Hh[m.idx] = h; Hh = Hh.reshape(R, R); mk = np.zeros(R * R, bool); mk[m.idx] = True; mk = mk.reshape(R, R); Hh = vbake.dilate(Hh, mk)
    gx = (np.roll(Hh, -1, 1) - np.roll(Hh, 1, 1)) * .5; gy = (np.roll(Hh, -1, 0) - np.roll(Hh, 1, 0)) * .5; gx = gx.reshape(-1)[m.idx]; gy = gy.reshape(-1)[m.idx]
    lu = np.linalg.norm(m.T, axis=1) / R; lv = np.linalg.norm(m.B, axis=1) / R; sx = np.clip(gx / np.maximum(lu, 1e-6) * strength, -1.6, 1.6); sy = np.clip(gy / np.maximum(lv, 1e-6) * strength, -1.6, 1.6)
    n = np.stack([-sx, sy, np.ones_like(sx)], 1); return n / np.linalg.norm(n, axis=1, keepdims=True)

def paint(v, CA, R=2048, opt={}):
    from PIL import Image
    t0 = time.time(); find_font(); m = layout(v, R); K = v.paint; S = K.get
    ao = np.load(f'{CA}/{v.id}_ao.npy').astype(np.float32) / 65535; ao = np.asarray(Image.fromarray(ao).resize((R, R), Image.BICUBIC)).reshape(-1)[m.idx]
    # 전개 좌표(m) — 밧줄 꼬임처럼 길이 방향 무늬에 쓴다
    yy, xx = np.divmod(m.idx, R); m.uvp = np.stack([xx, yy], 1).astype(np.float32) / R * (v.size / m.dens)
    del yy, xx; nt = len(m.p); print(f'  지도 {time.time() - t0:.1f}s 칸 {nt}', flush=True)
    # 메모리를 아끼려고 부품 묶음(30만 칸쯤)씩 나누어 칠한다. 한 부품은 쪼개지 않는다
    yr = np.percentile(m.p[:, 1], (2, 98)); wb = bool(v.info.get('burnt') or opt.get('burnt')); order = np.argsort(m.piece, kind='stable'); cs = np.append(0, np.cumsum(np.bincount(m.piece, minlength=len(v.pieces)))); f8 = lambda a: np.clip(a * 255 + .5, 0, 255).astype(np.uint8)
    CO, OR, HH, BU = np.empty((nt, 3), np.uint8), np.empty((nt, 3), np.uint8), np.empty(nt, np.float32), np.empty((nt, 3), np.uint8) if wb else None; i0 = 0
    while i0 < len(v.pieces):
        i1 = i0 + 1
        while i1 < len(v.pieces) and cs[i1 + 1] - cs[i0] < 300000: i1 += 1
        s = order[cs[i0]:cs[i1]]; i0 = i1
        if not len(s): continue
        q = vbake.Maps(); q.R, q.matnames, q.dens = m.R, m.matnames, m.dens
        for k in ('idx', 'p', 'n', 'T', 'B', 'piece', 'mat', 'tint', 'edge', 'uvp'): setattr(q, k, getattr(m, k)[s])
        c, o, h, b = _paint(v, q, ao[s], yr, wb); CO[s] = f8(c); OR[s] = f8(o); HH[s] = h
        if wb: BU[s] = f8(b)
        del q, c, o, h, b
    del m.p, m.n, m.edge, m.uvp, order, ao; print(f'  칠 {time.time() - t0:.1f}s', flush=True)
    NM = f8(to_normal(m, HH, S('bump', 1.0)) * .5 + .5); mk = np.zeros(R * R, bool); mk[m.idx] = True; mk = mk.reshape(R, R); from scipy.ndimage import distance_transform_edt; ii = distance_transform_edt(~mk, return_distances=False, return_indices=True)
    def img(a): x = np.zeros((R * R, 3), np.uint8); x[m.idx] = a; return x.reshape(R, R, 3)[ii[0], ii[1]]
    np.savez(f'{CA}/{v.id}_tex.npz', c=img(CO), orm=img(OR), n=img(NM))
    if wb: np.savez(f'{CA}/{v.id}_burnt.npz', c=img(BU))
    print(f'  저장 {time.time() - t0:.1f}s', flush=True)

def _paint(v, m, ao, yr, wb):
    """칸 묶음 하나를 칠한다 → 색, 가림·거칠기·금속, 높이(m), 불탄 색"""
    K = v.paint; S = K.get; p, n = m.p, m.n; nt = len(p); up = n[:, 1]
    base = dict(BASE); base.update(K.get('base', {}))
    col = np.zeros((nt, 3), np.float32); ro = np.zeros(nt, np.float32); me = np.zeros(nt, np.float32); isp = np.zeros(nt, bool)
    PAINT = {'paint', 'cast', 'wheel', 'gunmetal', 'grille', 'jerry', 'woodp', 'drum', 'white', 'hullred', 'hullgrey', 'deck', 'blue', 'black', 'yellow', 'red', 'clear', 'loco', 'beam', 'roof', 'car', 'carm', 'navy', 'navyd', 'navyw', 'skinp', 'skinw', 'mast', 'hullb', 'house'} ; pal = {}
    for k, nm in enumerate(m.matnames):
        c, r, g = base[nm]; s = m.mat == k; col[s] = C(*c); ro[s] = r; me[s] = g
        if nm in PAINT: isp |= s
    def M_(*names):
        r = np.zeros(nt, bool)
        for a in names:
            if a in m.matnames: r |= m.mat == m.matnames.index(a)
        return r
    big = N(p, .55, 3, 1); mid = N(p, 2.6, 4, 2); fine = N(p, 14, 3, 3)
    h = np.zeros(nt, np.float32); shade = np.ones(nt, np.float32)
    # 부품마다 다른 칠 색 (paintcol)
    for i, q in enumerate(v.pieces):
        if q.opt.get('color') is not None: s = m.piece == i; col[s] = C(*q.opt['color'])
        if q.opt.get('rough') is not None: s = m.piece == i; ro[s] = q.opt['rough']
    # ① 바랜 정도와 얼룩
    val = 1 + .085 * big + .055 * mid + .02 * fine + (m.tint - .5) * S('tint', .16); fade = np.clip(.10 + .30 * np.clip(up, 0, 1) + .10 * big, 0, .6) * S('fade', 1.0)
    fc = C(*S('fadecol', (128, 126, 92)))
    c1 = col * val[:, None]; c1 = np.where(isp[:, None], c1 + (fc - c1) * (fade * .55)[:, None], c1); col = np.clip(c1, 0, 1.2)
    ys = p[:, 1]; y0, y1 = yr; col *= (1 + S('modul', .16) * (isp * (.55 * np.clip(up, -1, 1) + .45 * (2 * (ys - y0) / max(y1 - y0, .1) - 1)) * .75))[:, None]      # 위는 밝게, 아래는 어둡게
    # 비에 씻긴 세로 자국
    side = np.clip(1 - np.abs(up) * 1.35, 0, 1); sk = S('streakf', 1.0); st = N(p, 1, 4, 7, s=(9 * sk, .45 * sk, 9 * sk)); k = S('streak', .13); col *= (1 - k * 1.15 * side * sm(.2, 1.7, st))[:, None]; col = mix(col, C(150, 140, 108), np.clip(side * sm(.7, 2.1, -st) * isp * k * 1.1, 0, .5))
    # 배·비행기의 철판 이음: plates=dict(mats, L 길이, H 높이, tone, dent, lw 줄 너비) — 판마다 색이 조금 다르고 가운데가 살짝 우그러진다
    if S('plates'):
        for g in (S('plates') if isinstance(S('plates'), list) else [S('plates')]):
            s = M_(*g['mats']); ax, ay = g.get('axes', (2, 1)); sel = np.nonzero(s)[0]; u = p[sel, ax] / g['L']; w = (p[sel, ay] - g.get('y0', 0)) / g['H']; row = np.floor(w).astype(int); u = u + (row % 2) * .5 + g.get('z0', 0); cu = np.floor(u).astype(int); key = (cu * 73856093 ^ row * 19349663 ^ (np.sign(n[sel, 0]) * 7).astype(int)) & 0xffff; rnd = np.sin(key * 12.9898) * 43758.5453; rnd -= np.floor(rnd); col[sel] *= (1 + (rnd - .5) * g.get('tone', .10))[:, None]
            du_ = np.minimum(u - cu, 1 - (u - cu)) * g['L']; dw_ = np.minimum(w - row, 1 - (w - row)) * g['H']; lw = g.get('lw', .012); k = np.maximum(1 - sm(lw * .4, lw, du_), 1 - sm(lw * .4, lw, dw_)); h[sel] -= g.get('depth', .004) * k; shade[sel] *= 1 - g.get('dark', .42) * k; h[sel] += g.get('dent', .010) * (N(p[sel], .9 / g['H'] * 1.2, 2, 88) * sm(0, .25 * g['H'], dw_) * sm(0, .15 * g['L'], du_))
            if g.get('rivet'): r_, sp_ = g['rivet']; off = lw + r_ * 1.6; q1 = np.hypot(np.abs(du_ - off), (np.abs(((p[sel, ay] / sp_) % 1) - .5)) * sp_); q2 = np.hypot(np.abs(dw_ - off), (np.abs(((p[sel, ax] / sp_) % 1) - .5)) * sp_); q_ = np.minimum(q1, q2); h[sel] += r_ * .55 * np.sqrt(np.clip(1 - (q_ / r_) ** 2, 0, 1)); shade[sel] *= 1 - .28 * np.exp(-((q_ - r_ * 1.1) / (r_ * .35)) ** 2)
    # ② 부속 무늬
    patterns(v, m, h, shade, col, ro, me); stamp_points(v, m, h, shade); seams(v, m, h, shade, me, None); h += isp * .00022 * N(p, 40, 2, 12)
    for g in S('areas', []):                    # 구역마다 다른 색(눈부심 막이, 띠, 배 바닥 …)
        E_ = dict(x=p[:, 0], y=p[:, 1], z=p[:, 2], nx=n[:, 0], ny=n[:, 1], nz=n[:, 2], sm=sm, np=np, N=lambda f, q=1: N(p, f, 3, q)); k = np.clip(np.asarray(eval(g['when'], {'__builtins__': {}}, E_), np.float32) * np.ones(nt, np.float32), 0, 1)
        if g.get('mats'): k = k * M_(*g['mats'])
        if g.get('node'): k = k * np.array([q2.node == g['node'] for q2 in v.pieces])[m.piece]
        col = mix(col, C(*g['color']) * (1 + .07 * big + .05 * mid)[:, None], k)
        if g.get('rough') is not None: ro += (g['rough'] - ro) * k
        if g.get('metal') is not None: me += (g['metal'] - me) * k
        if g.get('paint'): isp = isp | (k > .5)
    # ③ 표시(번호·별)
    for d in v.decals:
        rgba = rgba_decal(d['rgba']) if 'rgba' in d else None; a = rgba[..., 3] if rgba is not None else decal_mask(d, m.dens); nn = np.array(d['n'], float); nn /= np.linalg.norm(nn); u = np.array(d.get('up', (0, 1, 0)), float); u -= nn * np.dot(u, nn)
        if np.linalg.norm(u) < 1e-3: u = np.array((0, 0, 1.)); u -= nn * np.dot(u, nn)
        u /= np.linalg.norm(u); rr = np.cross(u, nn); hh = d['h']; ww = d.get('w', hh * a.shape[1] / a.shape[0]); q = p - np.array(d['at'], np.float32); x = q @ rr.astype(np.float32) / ww + .5; x = 1 - x if d.get('mirror') else x; y = .5 - q @ u.astype(np.float32) / hh; z = q @ nn.astype(np.float32)
        s = (x > 0) & (x < 1) & (y > 0) & (y < 1) & (np.abs(z) < d.get('depth', .25)) & (n @ nn.astype(np.float32) > d.get('nmin', .35));
        if d.get('node'): nid = np.array([q2.node == d['node'] for q2 in v.pieces]); s &= nid[m.piece]
        if d.get('mats'): s &= M_(*d['mats'])
        s = np.nonzero(s)[0]
        if not len(s): continue
        k = map_coordinates(a, [y[s] * a.shape[0] - .5, x[s] * a.shape[1] - .5], order=1, mode='constant'); wear = sm(-1.5, -.3, N(p[s], 9, 4, 41) + (1 - d.get('wear', .35)) * 1.6); k = k * wear * d.get('alpha', .93)
        if rgba is not None:
            cc = np.stack([map_coordinates(rgba[..., j], [y[s] * a.shape[0] - .5, x[s] * a.shape[1] - .5], order=1, mode='nearest') for j in range(3)], 1); col[s] = mix(col[s], cc * (1 + .05 * mid[s])[:, None], k); ro[s] += (.55 - ro[s]) * k; me[s] *= 1 - k; continue
        if 'roundel' in d:                      # 두 색 표지
            blue = np.clip(1 - np.abs(a - 70 / 255) * 6, 0, 1); kb = map_coordinates(blue, [y[s] * a.shape[0] - .5, x[s] * a.shape[1] - .5], order=1, mode='constant') * wear; kw = np.clip(k - .35, 0, 1) / .65; col[s] = mix(col[s], C(38, 44, 66), np.clip(kb, 0, 1)); col[s] = mix(col[s], C(214, 212, 204), np.clip(kw, 0, 1)); continue
        col[s] = mix(col[s], C(*d.get('color', (220, 218, 208))) * (1 + .06 * mid[s])[:, None], k)
    # ④ 모서리 닳음과 칠 벗겨짐
    ed = m.edge; w = S('wear', 1.0); nz = N(p, 9, 4, 51); nz2 = N(p, 34, 3, 52); wearable = isp & ~M_('wheel')
    scuff = (1 - sm(.004, .030, ed)) * sm(-1.2, 1.2, nz) * wearable * w; col = mix(col, np.clip(col * 1.34 + .035, 0, 1), np.clip(scuff * .60, 0, 1))
    chip = sm(.52, .72, (1 - sm(.001, .0135, ed)) * (.62 + .30 * nz + .22 * nz2)) * wearable * w; spot = sm(2.15, 2.5, N(p, 13, 4, 53) + .35 * nz2 + .4 * (ed < .06)) * wearable * w * S('spots', 1.0); chip = np.clip(np.maximum(chip, spot * .9), 0, 1)
    steel = C(*S('steel', (84, 80, 74))); rustc = C(104, 62, 38); rs = sm(-.6, 1.0, N(p, 6, 3, 54)) * S('rust', .5); cc = steel * (1 + .15 * nz2)[:, None]; cc = mix(cc, rustc, np.clip(rs, 0, 1)); col = mix(col, cc, chip); ro += (np.where(rs > .5, .82, .44) - ro) * chip; me += (.62 * (1 - np.clip(rs, 0, 1)) - me) * chip; h -= .0006 * chip
    # 녹물 자국: 세로로 길게
    ru = sm(1.25, 2.2, N(p, 1, 3, 55, s=(13 * sk, .9 * sk, 13 * sk)) + .5 * sm(.05, .0, ed)) * side * isp * S('rust', .5) * .8; col = mix(col, C(108, 66, 40), np.clip(ru, 0, .75));
    # 금속 부품: 닳은 밝은 면
    mt = M_('metal', 'track', 'gunmetal', 'cable'); hi = (1 - sm(.0, .016, ed)) * mt; col = mix(col, C(150, 146, 138), np.clip(hi * .5 * sm(-1, 1, nz2), 0, 1)); ro -= .14 * hi
    if 'track' in m.matnames:
        s = M_('track'); hs = np.clip(shade - .55, 0, .45) / .45; r2 = sm(-.5, 1.2, N(p, 5, 3, 56)); col = np.where(s[:, None], mix(col, C(112, 74, 50), r2 * .45 * s), col)
    # ⑤ 때, 먼지, 진흙, 그을음
    cav = np.clip(1 - ao, 0, 1); dirt = np.clip(cav * 1.15 - .12, 0, 1) * (.75 + .25 * sm(-1, 1, mid)); col = mix(col, col * C(118, 104, 86) * 1.05, np.clip(dirt * S('dirt', .85), 0, 1))
    gy = S('ground', 0.0); hy = S('dusty', 1.15); lowk = np.clip(1 - (p[:, 1] - gy) / hy, 0, 1); dn = .55 + .45 * sm(-1.2, 1.2, mid + .6 * fine); D1 = C(*S('dustcol', (148, 130, 100))); D2 = C(*S('mudcol', (92, 76, 57)))
    glassy = M_('glass', 'lamp', 'lampred'); lam = np.where(glassy, .30, 1.0)
    du = np.clip(lowk ** 1.5 * .72 + np.clip(up, 0, 1) ** 2 * .20 * S('topdust', 1.0) + cav * .14, 0, .85) * dn * S('dust', 1.0) * lam; col = mix(col, D1 * (1 + .05 * fine)[:, None], np.clip(du, 0, .88)); ro += (.96 - ro) * np.clip(du * 1.1, 0, 1); me *= 1 - np.clip(du * 1.05, 0, 1)
    low = np.clip(1 - (p[:, 1] - gy) / S('muddy', .80), 0, 1); ms = N(p, 4.5, 5, 61, gain=.6); m1 = sm(-.7, 1.3, ms + 2.3 * low - 1.45) * low ** .45 * .85; spk = sm(1.55, 2.1, N(p, 34, 2, 62) + 1.5 * low + .3 * ms) * (low > .04) * .75
    mud = np.clip(np.maximum(m1, spk) * S('mud', 1.0), 0, .93) * lam; mc = mix(np.tile(D2, (nt, 1)), D1 * .92, sm(-.8, 1.4, N(p, 11, 3, 64)) * .75); col = mix(col, mc * (1 + .07 * nz2)[:, None], mud); ro += (.95 - ro) * mud; me *= 1 - mud; h += .0028 * mud * (1 + .35 * nz2)
    for q, r, k in S('soot', []):               # 배기·총구 그을음: (자리, 반지름, 세기)
        d = np.linalg.norm(p - np.array(q, np.float32), axis=1); s = np.clip(1 - d / r, 0, 1) ** 1.5 * k * (.7 + .3 * sm(-1, 1, mid)); col = mix(col, C(26, 24, 22), np.clip(s, 0, .92)); ro += (.92 - ro) * s
    for q, r, k in S('oil', []): d = np.linalg.norm(p - np.array(q, np.float32), axis=1); s = np.clip(1 - d / r, 0, 1) * sm(-.4, .9, N(p, 7, 4, 63) + 1.2 * np.clip(1 - d / r, 0, 1)) * k; col = mix(col, C(30, 26, 20), np.clip(s, 0, .8)); ro += (.32 - ro) * np.clip(s, 0, 1)
    if S('wl'):                                 # 배의 물 높이: 물때 띠, 아래쪽 색, 소금기와 녹물
        g = S('wl'); y_ = p[:, 1] - g.get('y', 0) + .05 * mid; b_ = g.get('band', .35); outer = isp & (np.abs(n[:, 0]) + np.abs(n[:, 2]) + np.clip(-up, 0, 1) > .5) if not g.get('mats') else M_(*g['mats'])
        k = np.clip(1 - np.abs(y_) / b_, 0, 1) ** .6 * outer * (.72 + .28 * sm(-1, 1, fine)); col = mix(col, C(*g.get('slime', (52, 54, 42))) * (1 + .10 * fine)[:, None], np.clip(k * .85, 0, 1)); ro += (.55 - ro) * k * .6
        if g.get('below') is not None: k = (1 - sm(-.02, .04, y_)) * outer; col = mix(col, C(*g['below']) * (1 + .12 * mid + .08 * fine)[:, None], k * .92)
        k = sm(.9, 2.2, N(p, 1, 3, 91, s=(7, .5, 7))) * side * outer * np.clip(1 - (y_ - b_ * .3) / g.get('salt', 1.2), 0, 1) * (y_ > 0); col = mix(col, C(168, 170, 166), np.clip(k * .40, 0, .6))
    snow = S('snow', 0)
    if snow: sn = sm(.35, .75, up + .25 * mid * .5) * snow; col = mix(col, C(226, 230, 236), np.clip(sn, 0, 1)); ro += (.8 - ro) * sn; me *= 1 - sn
    # 어두운 구멍 재질은 그대로 어둡게
    s = M_('dark'); col = np.where(s[:, None], C(16, 16, 16), col)
    shade = np.clip(shade, .05, 1.1); aoc = 1 - (1 - np.clip(ao, 0, 1)) * S('aocol', .62); final = np.clip(col * (aoc * shade)[:, None], 0, 1)
    orm = np.stack([np.clip(ao * (.5 + .5 * shade), 0, 1), np.clip(ro, .06, 1), np.clip(me, 0, 1)], 1)
    return final, orm, h, burnt(v, m, ao, shade, up, side, big, mid, fine, nz, nz2, ed, M_)[0] if wb else None

def burnt(v, m, ao, shade, up, side, big, mid, fine, nz, nz2, ed, M_):
    """불탄 차: 그을음, 벗겨져 녹슨 철판, 재"""
    p = m.p; nt = len(p); char = C(34, 31, 29); rust = C(116, 68, 42); rust2 = C(86, 52, 36); ash = C(138, 132, 122)
    col = np.tile(char, (nt, 1)) * (1 + .16 * mid + .08 * fine)[:, None]
    r = sm(-.25, .85, .75 * big + .55 * mid + .22 * fine); col = mix(col, rust * (1 + .12 * nz2)[:, None], r * .62); col = mix(col, rust2, sm(.2, 1.4, nz) * .45)
    a = sm(.55, 1.6, N(p, 3.4, 4, 71) + .9 * np.clip(up, 0, 1)); col = mix(col, ash, a * .42); col = mix(col, C(150, 128, 104), (1 - sm(.002, .016, ed)) * .35)
    s = M_('rubber'); col = np.where(s[:, None], C(30, 28, 27) * (1 + .1 * mid)[:, None] + a[:, None] * .10, col)
    s = M_('wood', 'canvas', 'burlap', 'rope', 'leather', 'seat'); col = np.where(s[:, None], C(24, 21, 19) * (1 + .15 * mid)[:, None] + (a * .12)[:, None], col)
    s = M_('glass', 'dark', 'lamp'); col = np.where(s[:, None], C(20, 20, 20), col)
    gyy = np.clip(1 - p[:, 1] / .7, 0, 1); col = mix(col, C(104, 92, 74), gyy ** 1.6 * .5 * sm(-1, 1, mid))
    return np.clip(col * ((1 - (1 - np.clip(ao, 0, 1)) * .72) * shade)[:, None], 0, 1), None
