"""얼굴과 손: MakeHuman(CC0) 머리에 모양 변화를 섞고, 색은 모두 여기서 그린다(사진 없음).
한 머리 = people 의 몸 이름(HEAD[..].who 를 새로 만들어 넣음) + 색 설정. 그림 자리는 head_<이름>."""
from core import *
import atlas
from atlas import region, uv as UV2, noise, white, ss as sst, col, mix, splat, scratches
from raster import normals, tri_of
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image
import bake
TW, TH = 286, 360
# ------------------------------------------------------------------ 사람들
def _d(**k): return k
E2 = lambda **k: k
KR = (.705, .535, .415); EU = (.780, .600, .505); AF = (.355, .235, .170); TR = (.680, .505, .395); SEA = (.560, .405, .300)
def _x(race='asian', **k):
    """표정 단위(MakeHuman expression units): LR = 양쪽. 게임의 사람은 멍하지 않다: 눈썹을 모으고 입을 다문다"""
    o = {}
    for a, w in k.items():
        a = a.replace('_', '-'); l, r = w if isinstance(w, tuple) else (w, w)
        if 'LR' in a: o[f'expression/units/{race}/' + a.replace('LR', 'left')] = l; o[f'expression/units/{race}/' + a.replace('LR', 'right')] = r
        else: o[f'expression/units/{race}/{a}'] = w
    return o
_T = lambda race='asian', k=1.: _x(race, eyebrows_LR_down=(.42 * k, .34 * k), mouth_compression=.28 * k, eye_LR_slit=.10 * k)
HEAD = {
 # 이름: base = 바탕 몸, f = 얼굴 변화(MakeHuman 표적과 표정), tone 피부, brow 눈썹 굵기, hair 머리색, stub 수염 자국, old 주름, iris 눈동자, red 붉은 기. L = facebake.py(Cycles 로 굽는 살빛)의 값
 'kr1': _d(base='man_kr', macro=dict(age=.575), f={'head/head-rectangular': .45, 'head/head-fat-decr': .55, 'head/head-age-incr': .30, 'head/head-scale-vert-incr': .15, '*cheek/cheek-bones-incr': .85, '*cheek/cheek-volume-decr': 1.05, '*cheek/cheek-inner-decr': .35, 'chin/chin-width-incr': .45, 'chin/chin-bones-incr': .70, 'chin/chin-height-incr': .25, 'nose/nose-hump-incr': .30, 'nose/nose-scale-vert-incr': .30, 'nose/nose-scale-horiz-incr': .15, 'mouth/mouth-upperlip-volume-decr': .60, 'mouth/mouth-lowerlip-volume-decr': .50, 'mouth/mouth-scale-horiz-incr': .35, 'mouth/mouth-laugh-lines-in': .40, '*eyes/eye-scale-decr': .25, '*eyes/eye-bag-incr': .30, 'eyebrows/eyebrows-trans-down': .35, 'neck/measure-neck-circ-incr': .25, 'asym/asym-jaw-1-r': .30, 'asym/asym-nose-1-l': .25, **_T(k=1.1)}, tone=(.690, .500, .374), brow=1.15, stub=.45, old=.42, iris='dk', red=.55, seed=11, L=_d(stub=.80, old=.55, red=.80, dirt=.70, lips=(146, 96, 82), brow=dict(w=1.20, n=1000, arch=.75, y=0., gap=0.), lash=.85, freck=.55)),
 'kr2': _d(base='man_kr', macro=dict(age=.665), f={'head/head-square': .60, 'head/head-age-incr': .55, 'head/head-fat-decr': .25, 'chin/chin-width-incr': .75, 'chin/chin-bones-incr': .75, 'chin/chin-height-incr': .15, '*cheek/cheek-bones-incr': .70, '*cheek/cheek-volume-decr': .60, 'nose/nose-scale-horiz-incr': .40, 'nose/nose-hump-incr': .30, 'nose/nose-scale-vert-incr': .30, 'nose/nose-width2-incr': .30, '*eyes/eye-scale-decr': .35, '*eyes/eye-height2-decr': .25, '*eyes/eye-bag-incr': .60, 'eyebrows/eyebrows-trans-down': .55, 'mouth/mouth-laugh-lines-in': .75, 'mouth/mouth-upperlip-volume-decr': .75, 'mouth/mouth-lowerlip-volume-decr': .55, 'mouth/mouth-scale-horiz-incr': .45, 'neck/measure-neck-circ-incr': .45, 'asym/asym-brown-1-l': .30, 'asym/asym-jaw-2-l': .25, **_T(k=1.25)}, tone=(.640, .450, .328), brow=1.45, stub=.62, old=.75, iris='dk', red=.7, seed=23, L=_d(stub=1.0, old=.85, red=.72, dirt=.85, lips=(138, 90, 76), brow=dict(w=1.42, n=1200, arch=.50, y=.0003, gap=0.), lash=.75, freck=.65)),
 'kr3': _d(base='man_kr', macro=dict(age=.620), f={'head/head-oval': .35, 'head/head-scale-vert-incr': .30, 'head/head-fat-decr': .50, 'head/head-age-incr': .45, '*cheek/cheek-bones-incr': .60, '*cheek/cheek-volume-decr': .95, '*cheek/cheek-inner-decr': .30, 'nose/nose-scale-vert-incr': .45, 'nose/nose-hump-incr': .45, 'nose/nose-point-down': .25, 'nose/nose-width2-decr': .10, 'chin/chin-height-incr': .40, 'chin/chin-bones-incr': .50, 'chin/chin-prominent-incr': .20, '*eyes/eye-scale-decr': .25, '*eyes/eye-bag-incr': .45, '*ears/ear-wing-incr': .35, '*ears/ear-scale-incr': .20, 'mouth/mouth-laugh-lines-in': .60, 'mouth/mouth-upperlip-volume-decr': .55, 'mouth/mouth-lowerlip-volume-decr': .45, 'mouth/mouth-scale-horiz-incr': .20, 'eyebrows/eyebrows-trans-down': .30, 'neck/measure-neck-circ-incr': .15, 'asym/asym-eye-1-l': .25, 'asym/asym-mouth-1-r': .25, **_x(eyebrows_LR_inner_up=(.20, .10), eyebrows_LR_down=(.32, .28), mouth_compression=.25, eye_LR_slit=.12)}, tone=(.718, .530, .405), brow=1.0, stub=.55, old=.58, iris='dk', red=.55, seed=37, dirt=.65, L=_d(stub=.90, old=.70, red=.85, dirt=.65, lips=(152, 100, 88), brow=dict(w=1.05, n=900, arch=.95, y=.0006, gap=.001), lash=.9, freck=.75)),
 'kr4': _d(base='man_kr', macro=dict(age=.640), f={'head/head-round': .25, 'head/head-square': .30, 'head/head-age-incr': .50, 'nose/nose-scale-horiz-incr': .50, 'nose/nose-width3-incr': .35, 'nose/nose-scale-vert-incr': .15, '*cheek/cheek-bones-incr': .75, '*cheek/cheek-volume-decr': .50, 'chin/chin-width-incr': .60, 'chin/chin-bones-incr': .55, '*eyes/eye-scale-decr': .30, '*eyes/eye-height2-decr': .25, '*eyes/eye-bag-incr': .50, 'mouth/mouth-laugh-lines-in': .65, 'mouth/mouth-upperlip-volume-decr': .40, 'mouth/mouth-lowerlip-volume-decr': .25, 'mouth/mouth-scale-horiz-incr': .40, 'eyebrows/eyebrows-trans-down': .40, 'neck/measure-neck-circ-incr': .50, 'asym/asym-nose-1-r': .30, 'asym/asym-ear-1-l': .25, **_T(k=1.15)}, tone=(.606, .420, .300), brow=1.3, stub=.50, old=.62, iris='dk', red=.75, seed=41, dirt=.75, L=_d(stub=.90, old=.75, red=.78, dirt=.85, lips=(136, 88, 74), brow=dict(w=1.34, n=1100, arch=.62, y=.0004, gap=0.), lash=.8, freck=.60)),
 'eu1': _d(base='man_eu', macro=dict(age=.57), f={'head/head-rectangular': .40, 'head/head-fat-decr': .35, 'head/head-age-incr': .25, 'mouth/mouth-laugh-lines-in': .35, '*eyes/eye-bag-incr': .30, '*eyes/eye-scale-decr': .15, 'neck/measure-neck-circ-incr': .20, '*cheek/cheek-bones-incr': .30, '*cheek/cheek-volume-decr': .40, 'mouth/mouth-upperlip-volume-decr': .5, 'mouth/mouth-lowerlip-volume-decr': .3, 'chin/chin-prominent-incr': .2, 'chin/chin-bones-incr': .30, 'asym/asym-jaw-1-l': .3, **_x('caucasian', eyebrows_LR_down=(.40, .32), mouth_compression=.25, eye_LR_opened_up=.18)}, tone=(.800, .604, .510), hair=(.150, .098, .058), brow=.9, stub=0.45, old=0.40, iris='bl', red=.62, seed=53, freck=.9, dirt=.65, lash=1.065, L=_d(stub=0.75, old=0.50, red=1.0, dirt=.62, lips=(178, 112, 102), brow=dict(w=.95, n=820, arch=.7, y=-.0004, gap=.0005), lash=.9, freck=.95, mel=.62, hred=.45, bbase=.24, hair=(.060, .034, .018))),
 'eu2': _d(base='man_eu', macro=dict(age=.64), f={'head/head-age-incr': .45, '*eyes/eye-scale-decr': .20, 'neck/measure-neck-circ-incr': .35, 'chin/chin-bones-incr': .40, 'nose/nose-hump-incr': .5, 'nose/nose-scale-vert-incr': .30, 'head/head-oval': .45, '*cheek/cheek-volume-decr': .55, '*cheek/cheek-bones-incr': .35, 'chin/chin-height-incr': .25, 'mouth/mouth-scale-horiz-incr': .2, 'eyebrows/eyebrows-trans-down': .3, 'mouth/mouth-laugh-lines-in': .35, '*eyes/eye-bag-incr': .25, 'asym/asym-nose-1-r': .3, **_x('caucasian', eyebrows_LR_down=(.55, .45), mouth_compression=.30, eye_LR_opened_up=.12)}, tone=(.729, .541, .439), hair=(.085, .056, .038), brow=1.15, stub=0.70, old=0.62, iris='br', red=.62, seed=59, freck=.7, dirt=.7, lash=1.065, L=_d(stub=1.00, old=0.75, red=.85, dirt=.75, lips=(158, 102, 90), brow=dict(w=1.2, n=1000, arch=.55, y=-.0003, gap=0.), lash=.9, freck=.5, mel=.86, hred=.30, bbase=.34, hair=(.030, .019, .012))),
 'af1': _d(base='man_af', macro=dict(age=.57), f={'head/head-age-incr': .20, 'mouth/mouth-laugh-lines-in': .35, '*cheek/cheek-volume-decr': .45, 'chin/chin-bones-incr': .35, 'head/head-square': .30, 'chin/chin-width-incr': .3, '*cheek/cheek-bones-incr': .30, 'mouth/mouth-lowerlip-volume-decr': .2, 'asym/asym-jaw-1-r': .25, **_x('african', eyebrows_LR_down=(.40, .32), mouth_compression=.20, eye_LR_opened_up=.12)}, tone=(.392, .262, .188), hair=(.024, .021, .020), brow=1.1, stub=0.35, old=0.35, iris='dk', red=.35, seed=61, dirt=.4, lash=1.08, L=_d(stub=0.60, old=0.45, red=.30, dirt=.35, lips=(98, 60, 52), brow=dict(w=1.1, n=900, arch=.7, y=0., gap=0.), lash=.9, freck=.10, mel=1.)),
 'af2': _d(base='man_af', macro=dict(age=.62), f={'head/head-age-incr': .35, 'mouth/mouth-laugh-lines-in': .50, '*eyes/eye-bag-incr': .30, 'chin/chin-bones-incr': .40, 'nose/nose-scale-horiz-decr': .55, 'nose/nose-scale-vert-incr': .25, 'head/head-oval': .55, 'mouth/mouth-upperlip-volume-decr': .45, 'mouth/mouth-lowerlip-volume-decr': .45, '*cheek/cheek-bones-incr': .45, '*cheek/cheek-volume-decr': .30, 'chin/chin-height-incr': .2, 'asym/asym-nose-1-l': .25, **_x('african', eyebrows_LR_down=(.32, .42), mouth_compression=.25, eye_LR_opened_up=.12)}, tone=(.478, .325, .231), hair=(.024, .021, .020), brow=1.0, stub=0.35, old=0.45, iris='dk', red=.35, seed=67, dirt=.4, lash=1.08, L=_d(stub=0.60, old=0.60, red=.35, dirt=.40, lips=(118, 74, 64), brow=dict(w=1.0, n=850, arch=.8, y=0., gap=0.), lash=.95, freck=.15, mel=1.)),
 'tr1': _d(base='man_tr', macro=dict(age=.62), f={'head/head-age-incr': .35, '*eyes/eye-bag-incr': .30, 'nose/nose-hump-incr': .45, 'nose/nose-scale-depth-incr': .25, 'chin/chin-prominent-incr': .25, 'chin/chin-bones-incr': .30, '*cheek/cheek-volume-decr': .35, 'mouth/mouth-upperlip-volume-decr': .5, 'mouth/mouth-laugh-lines-in': .25, 'asym/asym-nose-1-l': .25, **_x('caucasian', eyebrows_LR_down=(.45, .38), mouth_compression=.22, eye_LR_opened_up=.12)}, tone=(.686, .502, .392), hair=(.044, .034, .029), brow=1.0, stub=0.70, old=0.55, iris='br', red=.55, seed=71, must=1, dirt=.6, lash=1.07, L=_d(stub=1.00, old=0.65, red=.75, dirt=.68, lips=(150, 98, 84), brow=dict(w=1.35, n=1200, arch=.6, y=-.0002, gap=-.001), lash=1., freck=.3, mel=.96)),
 'sea1': _d(base='man_sea', macro=dict(age=.58), f={'head/head-age-incr': .25, '*cheek/cheek-volume-decr': .60, 'mouth/mouth-laugh-lines-in': .40, 'chin/chin-bones-incr': .45, 'chin/chin-width-incr': .30, '*eyes/eye-scale-decr': .15, 'nose/nose-scale-horiz-incr': .15, 'head/head-oval': .3, '*cheek/cheek-bones-incr': .30, 'mouth/mouth-lowerlip-volume-decr': .2, 'asym/asym-jaw-1-l': .25, **_T(k=.9)}, tone=(.565, .404, .298), brow=1.1, stub=0.30, old=0.38, iris='dk', red=.45, seed=73, dirt=.5, L=_d(stub=0.50, old=0.50, red=.55, dirt=.55, lips=(132, 84, 72), brow=dict(w=1.1, n=950, arch=.8, y=0., gap=0.), lash=1., freck=.2)),
 'woman_kr': _d(base='woman_kr', f={'head/head-oval': .45, '*cheek/cheek-bones-incr': .25, 'mouth/mouth-upperlip-volume-decr': .60, 'mouth/mouth-lowerlip-volume-decr': .55, 'mouth/mouth-trans-backward': .2, 'mouth/mouth-scale-horiz-decr': .15, 'nose/nose-scale-horiz-decr': .20, 'nose/nose-point-width-decr': .2, '*eyes/eye-scale-incr': .20, 'chin/chin-width-decr': .15, 'eyebrows/eyebrows-trans-up': .1, 'asym/asym-mouth-2-r': .2, **_x(eyebrows_LR_inner_up=.45, mouth_compression=.12)}, tone=(.769, .580, .459), brow=.55, stub=0., old=.10, iris='dk', red=.75, seed=79, dirt=.3, grow=1.02, lips=1.1, hairline=-.013, L=_d(stub=0., old=.14, red=.90, dirt=.38, lips=(170, 106, 94), brow=dict(w=.82, n=720, arch=1.1, y=.0006, gap=.0008), lash=1.5, freck=.35, fem=True, bbase=.24)),
 'elder_man': _d(base='elder_man_kr', f={'*cheek/cheek-bones-incr': .30, '*eyes/eye-bag-incr': .25, **_x(eyebrows_LR_inner_up=.25, eye_LR_slit=.15)}, tone=(.620, .447, .337), hair=(.470, .450, .420), brow=1.25, stub=.35, old=1., iris='dk', red=.55, seed=83, must=1, dirt=.35, hairline=.012, grow=1.03, L=_d(stub=.55, old=1., red=.75, dirt=.42, lips=(144, 96, 86), brow=dict(w=1.25, n=900, arch=.7, y=.0004, gap=.0005), lash=.6, freck=.95, mel=.10, hred=.1, bbase=.05, hair=(.34, .32, .29))),
 'elder_woman': _d(base='elder_woman_kr', f={**_x(eyebrows_LR_inner_up=.35, eye_LR_slit=.10)}, tone=(.659, .478, .369), hair=(.400, .385, .365), brow=.45, stub=0., old=.95, iris='dk', red=.60, seed=89, dirt=.3, grow=1.06, L=_d(stub=0., old=.92, red=.80, dirt=.36, lips=(152, 100, 90), brow=dict(w=.70, n=460, arch=.9, y=.0004, gap=.001), lash=.6, freck=.8, mel=.22, hred=.1, bbase=.08, fem=True, hair=(.26, .245, .225))),
 'child': _d(base='child_kr', f={**_x(eyebrows_LR_inner_up=.40)}, tone=(.753, .565, .447), brow=.60, stub=0., old=0., iris='dk', red=.95, seed=97, dirt=.55, grow=1.22, L=_d(stub=0., old=0., red=1.15, dirt=.55, lips=(176, 108, 96), brow=dict(w=.72, n=560, arch=1.0, y=.0010, gap=.001), lash=1.35, freck=.2, fem=True, bbase=.22)),
}
def who(n):
    """머리 이름 -> people 이름 (처음 부를 때 몸 목록에 더한다)"""
    k = 'kit_' + n
    if k not in people.PEOPLE:
        h = HEAD[n]; s = people.PEOPLE[h['base']]; d = dict(s['detail'])
        for a, b in h.get('f', {}).items(): d[a] = d.get(a, 0) + b
        people.PEOPLE[k] = dict(h=s['h'], skel=s['skel'], macro={**s['macro'], **h.get('macro', {})}, detail=d)
    return k
_ml = None
def _mouth():
    """입술 안쪽 가장자리의 꼭짓점 (위, 아래)"""
    global _ml
    if _ml is None:
        q = people.outer_body(False)[0]; e = {}
        for f in q.tolist():
            for j in range(4):
                a, b = f[j], f[(j + 1) % 4]
                if a != b: k = (min(a, b), max(a, b)); e[k] = e.get(k, 0) + 1
        v = people.get('man_kr').v; b = np.unique([x for k, c in e.items() if c == 1 for x in k]); b = b[(v[b, 2] > .08) & (np.abs(v[b, 0]) < .04) & (v[b, 1] > 1.50) & (v[b, 1] < 1.56)]; o = b[np.argsort(v[b, 0])]; l, r = o[0], o[-1]; my = np.interp(v[b, 0], [v[l, 0], v[r, 0]], [v[l, 1], v[r, 1]]); xs = v[b, 0]; ym = np.array([np.mean(v[b[np.abs(xs - x) < .004], 1]) for x in xs]); _ml = (b[v[b, 1] >= ym], b[v[b, 1] < ym])
    return _ml
_done = set()
def get(n):
    """입을 다문 머리"""
    k = who(n); P = people.get(k)
    if k in _done: return P
    _done.add(k); up, lo = _mouth(); v = P.v; xs = np.linspace(v[np.r_[up, lo], 0].min(), v[np.r_[up, lo], 0].max(), 40); yu = np.interp(xs, *_srt(v[up])); yl = np.interp(xs, *_srt(v[lo])); gap = np.maximum(yu - yl, 0); mid = yl + gap * .52; c = v[np.r_[up, lo]].mean(0); d = v - c; near = (np.abs(d[:, 0]) < .04) & (np.abs(d[:, 1]) < .022) & (d[:, 2] > -.03); i = np.where(near)[0]; x = v[i, 0]; gm, yu_, yl_ = np.interp(x, xs, mid), np.interp(x, xs, yu), np.interp(x, xs, yl); hi = v[i, 1] > gm; dy = np.where(hi, v[i, 1] - yu_, yl_ - v[i, 1]); f = np.exp(-(np.maximum(dy, 0) / .0075) ** 2); gg = np.interp(x, xs, gap); v[i, 1] += np.where(hi, -(.48 * gg + .0002), .52 * gg - .0002) * f
    r = people.region(); q = mh.faces('body'); nn = people.smooth_normals(P.v, q); k = np.clip((1.440 - people.get('man_kr').v[:19158, 1]) / .035, 0, 1); k = np.where((r[:19158] == 0), k, 0) if len(r) >= 19158 else np.where(r == 0, k[:len(r)], 0); P.v[:len(k)] -= nn[:len(k)] * (k * .012)[:, None]; return P      # 옷깃 속 살은 안으로 넣는다
def _srt(p): o = np.argsort(p[:, 0]); return p[o, 0], p[o, 1]
# ------------------------------------------------------------------ 그림 펴기: MakeHuman 의 머리 그림판을 돌리고, 얼굴을 넓게 뒤통수를 좁게
_fx = PchipInterpolator([0, .05, .10, .1417, .20, .27, .345], [0, .150, .288, .368, .430, .472, .497]); _fy = PchipInterpolator([.635, .70, .76, .80, .8375, .875, .91, .945, .9945], [.004, .055, .140, .235, .410, .560, .705, .830, .932])
def headuv(u):
    """MakeHuman uv (n,2) -> 자리 안 0..1 (왼쪽 위가 0). 목 아래 띠는 맨 아래로"""
    u = np.asarray(u, float); a = u[:, 1] - .48333; isl = u[:, 0] > .6; x = .5 + np.sign(a) * _fx(np.clip(np.abs(a), 0, .345)); y = _fy(np.clip(u[:, 0], .635, .9945)); nx = .5 + (u[:, 0] - .3803) * 4.4; ny = .945 + (.976 - u[:, 1]) / .10 * .052; return np.stack([np.where(isl, x, np.clip(nx, .004, .996)), np.where(isl, y, np.clip(ny, .942, .997))], 1)
_side = None
def _flip():
    """그림의 오른쪽이 사람의 왼쪽(+X)이 되도록 하는 부호"""
    global _side
    if _side is None:
        q, t = people.outer_body(); u = mh.base()['uv']; v = people.get('man_kr').v; m = (u[t][:, :, 0] > .6).all(1); _side = 1. if np.corrcoef(u[t[m]][:, :, 1].ravel(), v[q[m]][:, :, 0].ravel())[0, 1] > 0 else -1.
    return _side
def huv(u): p = headuv(u); return p if _flip() > 0 else np.c_[1 - p[:, 0], p[:, 1]]
# ------------------------------------------------------------------ 줄이기: 눈·입술·코를 지키는 나만의 단계 (목 아래로 옷깃 속까지 이어진다)
HL = dict(near=2150, mid=880, far=330); _hl = {}
def faces_of():
    """머리와 목, 그리고 옷깃 속의 윗가슴"""
    q, t = people.outer_body(); r = people.region(); v = people.get('man_kr').v; k = (r[q] == 1).all(1); c = v[q]; low = ((r[q] == 0) | (r[q] == 1)).all(1) & (c[:, :, 1].min(1) > 1.350) & (np.abs(c[:, :, 0]).max(1) < .118); return q[k | low], t[k | low]
def weld_lips(q, t, v):
    """중간·멀리: 위아래 입술 가장자리를 한 점으로 붙인다(입이 벌어지지 않게)"""
    up, lo = _mouth(); m, side = people.mirror(); e = 1e-5; u = up[v[up, 0] >= -e]; j = {}
    for a in lo[v[lo, 0] >= -e]: b = u[np.argmin(np.abs(v[u, 0] - v[a, 0]))]; j[int(a)] = int(b); j[int(m[a])] = int(m[b])
    M_ = np.arange(len(v)); M_[list(j)] = list(j.values()); c = v[q].mean(1); q2 = M_[q]; bad = np.array([len(set(x)) < 3 or (len(set(x)) == 3 and len(set(y)) == 4) for x, y in zip(q2.tolist(), q.tolist())]); return q2[~bad], t[~bad]
def hlod(level):
    if level in _hl: return _hl[level]
    import hashlib, inspect; key = hashlib.sha1((inspect.getsource(hlod) + inspect.getsource(faces_of) + inspect.getsource(weld_lips) + str(HL)).encode()).hexdigest()[:8]; f = GAMES + f'/art/g2kit/cache/hlod_{level}_{key}.npz'; os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f):
        q, t = faces_of(); v = get('kr1').v; r = people.region()
        if level != 'near': q, t = weld_lips(q, t, v)
        w = np.full(len(v), 3.); w[r == 0] = 1.2; w[(r == 1) & (v[:, 1] < 1.46)] = 3.; y, z, ax = v[:, 1], v[:, 2], np.abs(v[:, 0]); front = (r == 1) & (z > .055) & (y > 1.485) & (y < 1.632); w[front] = 14; e0 = mh.cube(v, 'joint-l-eye'); m, side = people.mirror(); vv = np.where(v[:, :1] < 0, v * [-1, 1, 1], v); d = np.linalg.norm((vv - e0) * [.8, 1.25, 1], axis=1); fr = level != 'far'; w[(r == 1) & (d < .034)] = 90 if fr else 20; w[(r == 1) & (d < .0255)] = 420 if fr else 34; nose = front & (ax < .024) & (y > 1.545) & (y < 1.585) & (z > .115); w[nose] = 60; up, lo = _mouth(); mc = v[np.r_[up, lo]].mean(0); lp = np.linalg.norm((v - mc) * [.55, 1.15, .7], axis=1) < .0145; w[(r == 1) & lp] = 150 if fr else 30; w[np.r_[up, lo]] = 260 if fr else 30; jaw = (r == 1) & (y > 1.475) & (y < 1.53) & (ax > .03) & ~front; w[jaw] = 7; ear = (r == 1) & (ax > .070) & (y > 1.54) & (y < 1.63); w[ear] = {'near': 8, 'mid': 9, 'far': 13}[level]; w[(r == 1) & (y > 1.655)] = 2.4; L = np.where(side == 1)[0]; w[m[L]] = w[L]
        sh = [get(n).v for n in list(HEAD)[:1]] + [people.get(k).v for k in ('man_eu', 'man_af') if k in people.PEOPLE]; tv, tt, e = people.simplify_sym(q, t, HL[level], w, sh, ws=3. if level == 'near' else 1.2); np.savez(f, tv=tv, tt=tt); print('머리 줄이기', level, len(tv), round(e * 1000, 3))
    x = np.load(f); _hl[level] = (x['tv'], x['tt']); return _hl[level]
# ------------------------------------------------------------------ 굽기: 자리의 화소마다 몸의 자리·법선·그늘
_bk = {}
def baked(n, S=TH * atlas.SS):
    """n 머리의 화소별 값: p0(본보기 자리), p(이 머리의 자리), nn(법선), occ, mu(MakeHuman uv), ok"""
    if n in _bk: return _bk[n]
    q, t = faces_of(); tr, wv, wt = people.quads_to_wedge_tris(q, t); U = mh.base()['uv']; P = get(n); p0 = people.get('man_kr').v; b = tri_of(people.outer_body()[0]); nn = normals(P.v, b); ev = tri_of(np.concatenate([mh.faces('helper-l-eye'), mh.faces('helper-r-eye')])); use = np.unique(wv); oc = np.ones(len(P.v)); oc[use] = bake.occlusion(P.v[use], nn[use], [(P.v, b), (P.v, ev)], nd=128, res=900, bias=.0025, maxd=.25); A_ = mh.faces('body'); e = np.concatenate([A_[:, [i, (i + 1) % 4]] for i in range(4)]); import cloth; L = cloth.lap(A_, len(P.v)); cav = ((L @ P.v - P.v) * nn).sum(1)
    at = np.c_[p0, P.v, nn, oc, cav * 1000][wv][tr]; at = np.concatenate([at, U[wt][tr]], 2); T = huv(U[wt])[tr]; T = np.stack([T[..., 0] * TW / TH, 1 - T[..., 1]], -1); X, c = bake.fill(S, T, at, pad=10); W = int(round(S * TW / TH)); X, c = X[:, :W], c[:, :W]; _bk[n] = dict(p0=X[..., :3], p=X[..., 3:6], nn=unit(X[..., 6:9]), occ=np.clip(X[..., 9], 0, 1), cav=X[..., 10], mu=X[..., 11:13], ok=c > 0); return _bk[n]
def _mask(name):
    f = mh.SRC + f'/textures/mpfb_{name}.jpg'; im = Image.open(f).convert('L'); k = max(1, im.size[0] // 1024); return gaussian_filter(np.asarray(im.resize((im.size[0] // k, im.size[1] // k), Image.BOX), np.float32) / 255, 1.2 / k)      # 큰 그림(4096)을 그대로 펴면 한 장에 270MB 라 줄여서 읽는다
_mk = {}
def mask(name, mu):
    if name not in _mk: _mk[name] = _mask(name)
    a = _mk[name]; S = a.shape[0]; return np.clip(map_coordinates(a, [(1 - mu[..., 1]) * S - .5, mu[..., 0] * S - .5], order=1, mode='nearest'), 0, 1)
# ------------------------------------------------------------------ 얼굴 칠하기
def _g(p, c, r):
    """점 c 둘레의 부드러운 덩어리 (r = 반지름 xyz, m)"""
    return np.exp(-(((p - A(c)) / A(r)) ** 2).sum(-1))
EYE = A(.030, 1.5944, .1214)
def strokes(w, h, pts, n, seed, ln, wd, dirf, alpha=(120, 255)):
    """짧은 털 여러 가닥을 그린 가림판 0..1. pts(r) -> (x,y) 화소, dirf(x,y) -> 각"""
    r = atlas.rng(seed); from PIL import ImageDraw; k = 2; im = Image.new('L', (w * k, h * k), 0); d = ImageDraw.Draw(im)
    for _ in range(n):
        q = pts(r)
        if q is None: continue
        x, y = q; a = dirf(x, y) + r.normal(0, .22); l = r.uniform(*ln); d.line([(x * k, y * k), ((x + np.cos(a) * l) * k, (y + np.sin(a) * l) * k)], fill=int(r.uniform(*alpha)), width=wd)
    return np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
def face_old(n):
    H = HEAD[n]; B = baked(n); p, pp, nn, mu = B['p0'], B['p'], B['nn'], B['mu']; h, w = p.shape[:2]; s = H['seed']; x, y, z = p[..., 0], p[..., 1], p[..., 2]; ax = np.abs(x); tone = col(H['tone']); dark = tone.mean() < .35; old = H.get('old', 0)
    n1, n2, n3 = noise(w, h, 7, 8, f'f{s}', 4), noise(w, h, 24, 28, f'g{s}', 3), white(w, h, f'p{s}', .9)
    c = np.broadcast_to(tone, (h, w, 3)).copy() * (1 + .055 * n1 + .035 * n2 + .022 * n3)[..., None]
    warm = col(1.10, .86, .80) if not dark else col(1.14, .90, .84); cool = col(.94, .965, .965); yel = col(1.01, .995, .945)
    red = np.zeros((h, w)); L = lambda c_, r_, k: k * (_g(p, c_, r_) + _g(p, A(c_) * [-1, 1, 1], r_))
    red += L((.046, 1.566, .112), (.022, .018, .03), .85) + 1.0 * _g(p, (0, 1.561, .155), (.014, .012, .02)) + .5 * _g(p, (0, 1.515, .132), (.02, .012, .03)) + .75 * mask('ears', mu) + L((.050, 1.600, .100), (.012, .008, .03), .25); red = np.clip(red * (.85 + .4 * n2), 0, 1.3) * H['red']
    c = mix(c, c * warm, np.clip(red, 0, 1)); fore = np.clip((y - 1.612) / .03, 0, 1) * (z > .05); c = mix(c, c * yel, fore * .8); beard = np.clip((1.548 + np.clip((ax - .040) / .030, 0, 1) * .030 - y + .004 * n1) / .022, 0, 1) * np.clip((y - 1.478) / .015, 0, 1) * np.clip((z - .035) / .035, 0, 1); beard *= 1 - .55 * np.exp(-((ax - .028) / .010) ** 2) * (y > 1.535); beard = np.maximum(beard, np.exp(-((y - 1.5435) / .0055) ** 2) * (ax < .024) * (z > .10) * .9); beard = np.maximum(beard, np.exp(-((ax - .070) / .010) ** 2) * (y > 1.52) * (y < 1.60) * (z > .02) * (z < .075) * .6)
    c = mix(c, c * cool, beard * .55 * min(1, .25 + H['stub'] * 4))
    # 눈두덩, 눈 밑
    c = mix(c, c * (col(.80, .72, .72) if not dark else col(.8, .78, .78)), np.clip(L((.030, 1.5835, .118), (.017, .0075, .03), .42 + .30 * old) + L((.017, 1.598, .118), (.009, .012, .03), .35), 0, .8)); lid = mask('eyelids', mu); c = mix(c, c * col(.86, .76, .74), lid * .45)
    # 입술
    lip = np.clip(mask('lips', mu) * 1.25 - .06, 0, 1); lc = tone * (col(.86, .69, .67) if not dark else col(.80, .68, .68)); lc = np.broadcast_to(lc, c.shape) * (1 + .06 * n2 + .05 * n3)[..., None]; c = mix(c, lc, lip * min(.62 * H.get('lips', 1.), .9)); inm = np.clip(mask('inside-mouth', mu) * 1.5, 0, 1); my = 1.5325
    # 그늘 (구운 것)
    occ = B['occ']; ao = np.clip((occ - .10) / .62, 0, 1) ** .75; deep = 1 - ao; c = c * (1 - deep[..., None] * (1 - (col(.42, .26, .22) if not dark else col(.35, .27, .25)))); cv = np.clip(B['cav'], -1.2, 1.2); c = c * (1 - .10 * np.clip(cv, 0, 2) + .05 * np.clip(-cv, 0, 1))[..., None]
    # 주름
    hh = np.zeros((h, w)); seam = lambda d, wd: np.exp(-(d / wd) ** 2)
    nl = L((.0, 0, 0), (1, 1, 1), 0); t = np.clip((1.566 - y) / .040, 0, 1); lx = .0195 + .016 * t ** 1.1; fold = seam(ax - lx, .0022) * sst((1.566 - y) / .010) * sst((y - 1.530) / .010) * (z > .085); hh -= fold * (.15 + 2.6 * old); c = c * (1 - (.02 + .20 * old) * fold)[..., None]
    for i, yy in enumerate((1.632, 1.641, 1.650)): f = seam(y - yy - .0022 * np.sin(x * 70 + i * 2 + s) - .10 * ax ** 1.5, .0011) * (ax < .040) * (z > .06) * sst((.044 - ax) / .012); hh -= f * 2.2 * old; c = c * (1 - .16 * old * f)[..., None]
    for i in range(3): f = seam((y - 1.594) - (i - 1) * .0055 * (ax - .047) / .008, .0009) * sst((ax - .049) / .003) * sst((.063 - ax) / .005) * (z > .05); hh -= f * 1.8 * old; c = c * (1 - .15 * old * f)[..., None]
    bag = seam(np.hypot((ax - .030) / 1.55, (y - 1.592)) - .0108, .0013) * (y < 1.587) * (z > .08); hh -= bag * (.6 + 1.6 * old); c = c * (1 - (.10 + .10 * old) * bag)[..., None]
    # 살갗: 땀구멍, 잡티
    pore = white(w, h, f'q{s}', .8); hh += pore * .16 * (1 - lip) + n2 * .25; mole = splat(w, h, 9, 1.0, 2.0, f'm{s}') * (z > .05); c = mix(c, c * col(.55, .42, .38), mole * .55); fr = splat(w, h, 60, .8, 1.8, f'k{s}') * (z > .06); c = mix(c, c * col(.80, .70, .64), fr * .35 * H.get('freck', .5))
    # 수염 자국: 점과 푸른 그늘
    st = H['stub']; hc = col(H.get('hair', (.034, .029, .027))); sp = np.clip(white(w, h, f'b{s}', .75) * .55 + .15, 0, 1); c = mix(c, c * .72 + hc * .10, np.clip(beard * st * .75, 0, 1)); c = mix(c, hc * 1.5, np.clip(beard * st * sp * .60, 0, 1))
    if H.get('must'):      # 콧수염: 입꼬리를 조금 넘는 너비로 입술을 따라 내려온다(코 밑에만 있는 좁은 모양은 쓰지 않는다). 얇고, 가장자리는 털 결만 남는다
        mq = np.clip(ax / .0335, 0, 1); th = .0029 * (1 - mq ** 2.6) ** .55 * (1 - .32 * np.exp(-(mq / .13) ** 2)) + .0005; under = sst((nn[..., 1] + .62) / .22); m = np.exp(-((y - 1.5424 + .0100 * mq ** 1.6) / th) ** 2) * sst((1 - mq) / .30) * (z > .055) * under
        q = strokes(w, h, _pts(m, f'mu{s}'), 2200, f'mv{s}', (4, 9), 1, lambda X_, Y_: np.pi / 2 + np.clip((w / 2 - X_) / w * 16, -1.2, 1.2)); gr = float(hc.mean()) > .2; k = np.clip(np.maximum(m * (.18 if gr else .32), q * (m > .08) * (.25 + .75 * np.sqrt(np.clip(m, 0, 1))) * (.75 if gr else .92)), 0, 1); c = mix(c, hc * (1.0 if gr else 1.5), np.clip(k * (.80 if gr else 1.), 0, .86)); hh += (q * 1.6 + m * .8) * (m > .05)
    # 머리카락 (짧게 민 머리): 이마선
    ang = np.arctan2(ax, z - .035); hl = np.interp(ang, [0, .35, .62, .80, .95, 1.10, 1.35, 1.6, 1.9, 2.3, 3.15], [1.663, 1.662, 1.655, 1.640, 1.622, 1.600, 1.572, 1.584, 1.566, 1.541, 1.528]) + H.get('hairline', 0) * np.exp(-(ang / .6) ** 2); side_ = np.clip((ang - .75) / .5, 0, 1); hm = sst((y - hl + .0035 * n2 + .003 * n1 + .010 * side_) / (.009 + .024 * side_)) ** (1 + .4 * side_); ear = mask('ears', mu) * (np.hypot(ax - .078, y - 1.585) < .042); hm *= 1 - np.clip((ear - .35) * 3, 0, 1); bur = np.exp(-((ax - .0725) / .010) ** 2) * (y > 1.556) * (y < 1.61) * (z > .015) * (z < .060) * (1 - np.clip(ear * 2, 0, 1)); hm = np.maximum(hm, bur * .85); cut = H.get('crop', 1.); hd = strokes(w, h, _pts(hm, f'h{s}'), 9000, f'i{s}', (5, 12), 1, lambda X_, Y_: np.pi / 2 + (X_ - w / 2) / w * 1.6, (60, 220)); k = np.clip(hm * (.80 + .18 * hd + .06 * n3), 0, .97) * cut; hcol = np.broadcast_to(hc, c.shape) * (1 + .55 * hd + .15 * n1)[..., None]; c = mix(c, hcol, k); hh += hd * 1.2 * hm
    # 눈썹
    bx = np.clip((ax - .0125) / .0465, 0, 1); by = 1.6150 + .0032 * np.sin(np.clip(bx, 0, 1) * 2.55 - .05) - .0022 * sst((bx - .62) / .4) + H.get('browy', 0); bt = (.0034 * (1 - .80 * bx) + .0006) * H['brow'] ** .5; bm = np.exp(-((y - by) / np.maximum(bt, 1e-4)) ** 2) * sst((ax - .0095) / .0045) * sst((.0605 - ax) / .020) * (z > .075); bs = strokes(w, h, _pts(bm, f'br{s}'), int(1500 * H['brow']), f'bt{s}', (7, 14), 2, lambda X_, Y_: (-.42 if X_ > w / 2 else np.pi + .42)); grb = float(hc.mean()) > .2; k = np.clip(np.maximum(bm * (.12 if grb else .40), bs * (bm > .10) * (.62 if grb else .88)) * (.70 + .28 * min(H['brow'], 1.2)) * (1 - .35 * np.clip(1 - bx * 5, 0, 1)), 0, .92); c = mix(c, hc * (.85 if grb else 1.35), k); hh += bs * 1.3 * (bm > .1)
    # 속눈썹 선: 눈꺼풀 가장자리 = 눈알에 가까운 살
    e0, e1 = [mh.cube(get(n).v, f'joint-{q}-eye') for q in 'lr']; de = np.minimum(np.linalg.norm(pp - e0, axis=-1), np.linalg.norm(pp - e1, axis=-1)); er = np.median(np.linalg.norm(get(n).v[np.unique(mh.faces('helper-l-eye'))] - e0, axis=1)); up = pp[..., 1] > (e0[1] - .0005); kl = H.get('lash', 1.13); ln = sst((er * kl - de) / (er * .06)); c = mix(c, col(.045, .030, .026), np.clip(ln * np.where(up, 1.0, .55 if kl > 1.1 else .22), 0, .95)); wat = sst((er * 1.03 - de) / (er * .03)); c = mix(c, col(.12, .065, .055), wat * .8)
    # 입 사이 선
    c = mix(c, tone * col(.52, .36, .34), np.clip(inm, 0, 1) * .97); lipsh = np.clip(1 - occ * 1.8, 0, 1) * lip; c = mix(c, tone * col(.40, .26, .25), lipsh * .75)
    # 때와 먼지
    du = np.clip(noise(w, h, 5, 6, f'd{s}', 4) * .75 + .02, 0, 1) * H.get('dirt', .5); c = mix(c, c * col(.66, .60, .53), du * .55); smu = np.clip(noise(w, h, 9, 5, f'e{s}', 3) * 1.4 - .55, 0, 1) * (z > .04) * H.get('dirt', .5); c = mix(c, col(.20, .165, .13) * (.7 + tone.mean()), smu * .30)
    oil = np.clip(_g(p, (0, 1.575, .150), (.010, .03, .03)) + .8 * _g(p, (0, 1.64, .12), (.035, .02, .04)) + L((.045, 1.575, .11), (.018, .014, .03), .5), 0, 1); r = .62 - .16 * oil + .06 * n2 + .22 * hm * cut + .06 * beard - .14 * lip * (1 - deep) + .1 * du
    N = tangent(n); a = np.clip(.35 + .65 * ao, 0, 1); return dict(c=np.clip(c, 0, 1), h=hh * .55, r=np.clip(r, .3, .97), m=np.zeros((h, w)), a=a, n=N)
def face(n):
    """살빛은 facebake.py 가 구운 것(살 속으로 번지는 빛, 눈썹·속눈썹·수염 가닥, 위에서 오는 하늘빛의 그늘). 결의 높이와 거칠기는 아래 칠에서 그대로 쓴다"""
    o = face_old(n); f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faces', n + '.png')
    if not os.path.exists(f): return o
    H = HEAD[n]; c = np.asarray(Image.open(f).convert('RGB'), float) / 255; h, w = c.shape[:2]; p, nn = baked(n)['p0'], baked(n)['nn']; x, y, z = p[..., 0], p[..., 1], p[..., 2]; ax = np.abs(x); s = H['seed']
    if H.get('must'):
        hc = col(H.get('hair', (.034, .029, .027))); mq = np.clip(ax / .0335, 0, 1); th = .0029 * (1 - mq ** 2.6) ** .55 * (1 - .32 * np.exp(-(mq / .13) ** 2)) + .0005; under = sst((nn[..., 1] + .62) / .22); m = np.exp(-((y - 1.5424 + .0100 * mq ** 1.6) / th) ** 2) * sst((1 - mq) / .30) * (z > .055) * under
        q = strokes(w, h, _pts(m, f'mu{s}'), 2200, f'mv{s}', (4, 9), 1, lambda X_, Y_: np.pi / 2 + np.clip((w / 2 - X_) / w * 16, -1.2, 1.2)); gr = float(hc.mean()) > .2; k = np.clip(np.maximum(m * (.18 if gr else .32), q * (m > .08) * (.25 + .75 * np.sqrt(np.clip(m, 0, 1))) * (.75 if gr else .92)), 0, 1); c = mix(c, hc * (1.0 if gr else 1.5), np.clip(k * (.80 if gr else 1.), 0, .86))
    o['c'] = np.clip(c, 0, 1); o['a'] = 1 - .45 * (1 - np.clip(o['a'], 0, 1)); return o
def _pts(m, seed):
    """가림판의 진한 곳에서 점을 뽑는다"""
    ys, xs = np.where(m > .12); pr = m[ys, xs]; pr = pr / max(pr.sum(), 1e-9); r0 = atlas.rng('z' + str(seed)); idx = r0.choice(len(ys), 12000, p=pr) if len(ys) else []; it = iter(idx)
    def f(r):
        i = next(it, None); return None if i is None else (xs[i] + r.uniform(-.5, .5), ys[i] + r.uniform(-.5, .5))
    return f
def tangent(n, S=TH * atlas.SS, level='near'):
    """near 모형의 법선에 견준 고운 법선 (그림 가로 = +u, 세로 = 위)"""
    m = mesh(n, level, eyes=False, own=True); B = baked(n); t = m['tri']; T = m['uvl'][t]; T = np.stack([T[..., 0] * TW / TH, 1 - T[..., 1]], -1); v = m['v'][t]; e1, e2 = v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]; d1, d2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); tg = unit((e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det[:, None]); Y, c2 = bake.fill(S, T, np.concatenate([m['n'][t], np.repeat(tg[:, None], 3, 1), np.repeat(np.sign(det)[:, None, None], 3, 1)], 2), pad=10); Y, c2 = Y[:, :B['p'].shape[1]], c2[:, :B['p'].shape[1]]; N = unit(Y[..., :3]); tt = Y[..., 3:6]; tt = unit(tt - N * (tt * N).sum(-1, keepdims=True)); b = np.cross(N, tt) * np.sign(Y[..., 6:7]); q = B['nn']; o = np.stack([(q * tt).sum(-1), (q * b).sum(-1), np.maximum((q * N).sum(-1), .2)], -1); o[(c2 == 0) | ~B['ok']] = (0, 0, 1); return unit(np.clip(o, -.75, 1))
def to_man(n, v, nn, W):
    """다른 뼈대(여자·노인·아이)의 머리를 man 뼈대의 쉬는 자세로: 뼈마다 제자리에서 키우고 옮긴다"""
    k = people.PEOPLE[who(n)]['skel']
    if k == 'man': return v, nn
    A_, B_ = people.get_rig(k), RIG; s = HEAD[n].get('grow', 1.); o, m = np.zeros_like(v), np.zeros_like(nn); w = W / W.sum(1, keepdims=True)
    for b in np.where(w.max(0) > 1e-4)[0]:
        R_ = q2m(A_.Q[b]); T_ = q2m(B_.Q[b]); Rb = T_ @ R_.T if NAMES[b] in ('head', 'neck_01') else np.eye(3); Rb = np.eye(3); o += w[:, b:b + 1] * ((v - A_.P[b]) @ Rb.T * s + B_.P[b]); m += w[:, b:b + 1] * (nn @ Rb.T)
    return o, unit(m)
# ------------------------------------------------------------------ 모형
def mesh(n, level='near', eyes=True, own=False):
    """머리(목 포함) dict(v, tri, n, uvl(자리 안), W, r)"""
    P = get(n); tv, tt = hlod(level); U = mh.base()['uv']; k = tv.astype(np.int64) * 100000 + tt; u, inv = np.unique(k, return_inverse=True); vi, ti = u // 100000, u % 100000; nn = people.smooth_normals(P.v, mh.faces('body'))
    if level == 'far': f = normals(P.v, tv); nn = unit(nn * .4 + f * .6)
    v, nv, uv = P.v[vi].copy(), nn[vi], U[ti].copy()
    if level != 'far': q = people.get('man_kr').v[vi]; k = ((np.abs(q[:, 0]) < .036) & (q[:, 1] > 1.518) & (q[:, 1] < 1.572) & (q[:, 2] > .080))[:, None] * .85; nv = unit(nv * (1 - k) + unit(normals(P.v, tv))[vi] * k)  # 콧구멍·입꼬리 안쪽의 뒤집힌 법선이 하얗게 번쩍이지 않게
    else: li, le = mask('inside-mouth', uv), mask('lips', uv); g = (le > .7) & (li < .1); uv[li > .12] = uv[g].mean(0) if g.any() else uv[li > .12]
    if not own: v, nv = to_man(n, v, nv, P.W[vi])
    return dict(v=v, tri=inv.reshape(-1, 3), n=nv, uvl=huv(uv), W=P.W[vi], r='head_' + n)
def reg(n): region('head_' + n, TW, TH)(lambda w, h, n=n: face(n))
for _n in HEAD: reg(_n)
# ------------------------------------------------------------------ 눈알
IRIS = dict(dk=((.115, .062, .036), (.055, .028, .018)), br=((.235, .135, .070), (.09, .045, .025)), bl=((.33, .43, .50), (.13, .19, .25)), gr=((.30, .33, .23), (.12, .13, .08)))
def _eye(iris):
    def f(w, h):
        X, Y = UV2(w, h); x, y = (X - .5) * 2, (Y - .5) * 2; q = np.hypot(x, y); a = np.arctan2(y, x); n = noise(w, h, 5, 5, 'ey' + iris, 3); sc = atlas.full(w, h, (.520, .470, .440)) * (1 + .05 * n)[..., None]; sc = mix(sc, col(.55, .33, .28), np.clip((np.abs(x) - .45) * 1.1, 0, .6)); sc = sc * np.clip(1.0 - .85 * np.clip(-y + .12, 0, 1) * 1.6 - .25 * np.clip(y, 0, 1), .16, 1)[..., None]; R0 = .435; c0, c1 = IRIS[iris]; fib = .5 + .5 * np.sin(a * 46 + 5 * n) * .6 + .2 * n; ir = mix(col(c1), col(c0), np.clip(fib * np.clip(1.25 - q / R0, 0, 1) * 1.5, 0, 1)); ir = mix(ir, col(c0) * 1.5, np.clip(y * 1.6, 0, .5) * (q < R0)); ir = ir * (1 - .55 * sst((q - R0 * .82) / (R0 * .18)))[..., None]; k = sst((R0 - q) / .05); c = mix(sc, ir, k); c = mix(c, col(.012, .010, .010), sst((R0 * .40 - q) / .04)); sh = np.clip((-y - .05) * 1.5, 0, .8) * k; c = c * (1 - .6 * sh)[..., None]; gl = np.exp(-(((x + .13) / .075) ** 2 + ((y + .16) / .075) ** 2)); c = mix(c, col(.93, .94, .95), np.clip(gl * 1.25, 0, 1)); return atlas.out(c, 0, .12, 0, 1)
    return f
for _i in IRIS: region('eye_' + _i, 48, 48)(_eye(_i))
def eyes(n, level='near'):
    """눈알 앞면 (가까이: 고운 것, 멀리: 판)"""
    P = get(n); o = []
    for sd in 'lr':
        q = mh.faces(f'helper-{sd}-eye'); t = tri_of(q); ids = np.unique(t); c = (P.v[ids].min(0) + P.v[ids].max(0)) / 2; rad = np.median(np.linalg.norm(P.v[ids] - c, axis=1)); fw = unit(A(.10 if sd == 'l' else -.10, -.03, 1)); k, m = {'near': (3, 10), 'mid': (2, 7), 'far': (1, 5)}[level]; X = unit(np.cross((0, 1, 0), fw)); Y = np.cross(fw, X); th = np.linspace(0, 1.02, k + 1)[1:]; a = np.arange(m) / m * 2 * PI; Rr = rad * {'near': 1.012, 'mid': 1.03, 'far': 1.10}[level]; pts = [c + fw * Rr] + [c + Rr * (np.sin(t_) * (np.cos(b) * X + np.sin(b) * Y) + np.cos(t_) * fw) for t_ in th for b in a]; uv_ = [(.5, .5)] + [(.5 + .5 * np.sin(t_) / np.sin(1.02) * np.cos(b), .5 - .5 * np.sin(t_) / np.sin(1.02) * np.sin(b)) for t_ in th for b in a]; tr = [[0, 1 + j, 1 + (j + 1) % m] for j in range(m)] + [x for i in range(k - 1) for j in range(m) for x in ([1 + i * m + j, 1 + (i + 1) * m + j, 1 + (i + 1) * m + (j + 1) % m], [1 + i * m + j, 1 + (i + 1) * m + (j + 1) % m, 1 + i * m + (j + 1) % m])]; v = np.array(pts); wh = np.zeros((len(v), NB)); wh[:, IDX['head']] = 1; v = to_man(n, v, v * 0 + [0, 0, 1.], wh)[0]; o.append(M(v, tr, np.array(uv_)[np.array(tr)], 'eye_' + HEAD[n]['iris'], 80.).bone(head=1))
    return join(*o)
def as_m(d, cr=180.):
    """dict(v,tri,uvl,W,r) -> M"""
    return M(d['v'], d['tri'], d['uvl'][d['tri']], d['r'], cr, None, d['W'])
# ------------------------------------------------------------------ 손
HW = 176; HAND = {'kr': KR, 'eu': EU, 'af': AF}
def handuv(u):
    u = np.asarray(u, float); r = u[:, 0] > .562; x = np.where(r, 1.1242 - u[:, 0], u[:, 0]); return np.stack([(x - .3585) / .200, 1 - (u[:, 1] - .0085) / .200], 1)
def hands_mesh(level='near', base='man_kr', reg='hand_kr'):
    P = people.get(base); tv, tt = people.lod(level)['hands']; U = mh.base()['uv']; k = tv.astype(np.int64) * 100000 + tt; u, inv = np.unique(k, return_inverse=True); vi, ti = u // 100000, u % 100000; nn = people.smooth_normals(P.v, mh.faces('body')); return dict(v=P.v[vi].copy(), tri=inv.reshape(-1, 3), n=nn[vi], uvl=np.clip(handuv(U[ti]), 0, 1), W=P.W[vi], r=reg)
_hb = None
def _handbake(S=HW * atlas.SS):
    global _hb
    if _hb is None:
        q, t = people.outer_body(); r = people.region(); P = people.get('man_kr'); k = ((r[q] == 2).sum(1) >= 2) & (P.v[q][:, :, 0].mean(1) > 0); tr, wv, wt = people.quads_to_wedge_tris(q[k], t[k]); U = mh.base()['uv']; T = handuv(U[wt])[tr]; T = np.stack([T[..., 0], 1 - T[..., 1]], -1); b = tri_of(people.outer_body()[0]); nn = normals(P.v, b); use = np.unique(wv); oc = np.ones(len(P.v)); oc[use] = bake.occlusion(P.v[use], nn[use], [(P.v, b)], nd=96, res=900, bias=.002, maxd=.12); import cloth; L = cloth.lap(mh.faces('body'), len(P.v)); cav = ((L @ P.v - P.v) * nn).sum(1); hq = P.rig.Q[IDX['hand_l']]; lp = qrot(qinv(hq), P.v - P.rig.P[IDX['hand_l']]); ln = qrot(qinv(hq), nn); X, c = bake.fill(S, T, np.c_[lp, ln, oc, cav * 1000, U[:19158] * 0 if False else np.zeros((len(P.v), 1))][wv][tr], pad=8); X2, _ = bake.fill(S, T, U[wt][tr], pad=8); _hb = dict(p=X[..., :3], n=X[..., 3:6], occ=np.clip(X[..., 6], 0, 1), cav=X[..., 7], mu=X2)
    return _hb
def _hand(tone, seed):
    def f(w, h):
        B = _handbake(); p, ln = B['p'], B['n']; t = col(tone); dark = t.mean() < .35; n1, n2, n3 = noise(w, h, 6, 6, seed, 4), noise(w, h, 22, 22, seed + 'b', 3), white(w, h, seed, .8); c = np.broadcast_to(t * (.96 if not dark else 1), (h, w, 3)).copy() * (1 + .07 * n1 + .05 * n2 + .02 * n3)[..., None]; palm = sst(ln[..., 2], .0, .6); c = mix(c, c * (col(1.10, .94, .90) if not dark else col(1.75, 1.75, 1.70)), palm); L_ = p[..., 1]; kn = np.exp(-((L_ - .082) / .010) ** 2) * (ln[..., 2] < .1); c = mix(c, c * col(1.06, .80, .74), kn * .6); tip = sst(L_, .120, .165); c = mix(c, c * col(1.05, .84, .78), tip * .5); nail = mask('fingernails', B['mu']); c = mix(c, np.minimum(t * col(1.10, .92, .88), 1), nail * .8); oc = np.clip((B['occ'] - .12) / .6, 0, 1) ** .7; c = c * (1 - (1 - oc)[..., None] * (1 - col(.42, .28, .24))); cv = np.clip(B['cav'], -1, 1); c = c * (1 - .16 * np.clip(cv, 0, 1))[..., None]; g = np.clip(n1 * .5 + n2 * .4 + .15, 0, 1); c = mix(c, col(.24, .20, .15) * (.6 + t.mean()), g * .38); return dict(c=np.clip(c, 0, 1), h=n3 * .15 + n2 * .4 - np.clip(cv, 0, 1) * 1.2, r=.66 + .08 * n2 - .2 * nail, m=np.zeros((h, w)), a=.4 + .6 * oc)
    return f

