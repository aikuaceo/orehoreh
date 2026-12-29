# 3번 게임의 새 주인공 「무인」: 발질 셋, 네 신의 울음, 기합, 사방이 열리는 소리, 사신강림
#   python -I sfx_muin.py                만들기(열 가지, 그림은 art/sound/chk/sfx_muin.png)
#   python -I sfx_muin.py roar_tiger     하나만
#   python -I pack.py muin               shared/sfx/p_muin.mp3 하나로 묶고 목록에 더한다
# 울음과 기합은 목청(folds)과 목구멍의 울림(throat)을 식으로 만든 것이다. 누구의 목소리도 흉내 내지 않았다.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *
from sfx_blade import drum, thunder_burst
from scipy.interpolate import PchipInterpolator

A = 'gse:opengameart/'


def K(n, i):
    return 'gse:impact-sounds/%s_00%d' % (n, i)


def fin(y, d, a=.0005, b=.1):
    return fade(norm(pad(y, secs(d))), a, b)


def loud(x, L):
    """가장 센 순간의 크기를 L(dB)에 맞춘다. 켜마다 몫을 눈에 보이게 적으려고 쓴다"""
    return x * db(L - lmax(pad(x, max(len(x), secs(.15)))))


def put(y, x, at=0):
    add(y, x, at, 1.0)


def mold(n, *pts):
    """점 (초, 값) 을 부드럽게 잇는 곡선"""
    x, y = zip(*pts)
    return PchipInterpolator(x, y)(np.clip(np.arange(n) / SR, x[0], x[-1]))


def slow(n, r, f):
    """느리게 흔들리는 값(-1~1 언저리)"""
    return norm(lp(white(n, r), f))


def tint(y, pts, k=1.0, most=24):
    """긴 시간 평균 음색을 목표 쪽으로 k 만큼 옮긴다. pts = {Hz: 그 옥타브의 세기 dB}"""
    n = len(y)
    f, P = sg.welch(y, SR, nperseg=min(n, 4096))
    f, P = f[2:], P[2:]
    e = 10 * np.log10(P * f + 1e-16)
    q = np.geomspace(40, 16000, 60)
    w = np.exp(-.5 * (np.log2(f[None] / q[:, None]) / .22) ** 2)
    have = (w * e).sum(1) / w.sum(1)
    want = np.interp(np.log(q), np.log(sorted(pts)), [pts[a] for a in sorted(pts)])
    g = want - have
    g = np.clip((g - np.average(g, weights=10 ** (want / 10))) * k, -most, most)
    X = np.fft.rfft(y, 2 * n)
    h = np.interp(np.log(np.maximum(np.fft.rfftfreq(2 * n, 1 / SR), 20)), np.log(q), g)
    return np.fft.irfft(X * 10 ** (h / 20), 2 * n)[:n]


def echoes(y, r, d, hits):
    """산에 부딪혀 돌아오는 메아리. hits = [(늦는 시간, 원래보다 몇 dB, 어두움 Hz)]. 멀수록 작고 어둡고 번진다"""
    n = secs(d)
    out = pad(y, n).copy()
    L = lmax(y)
    for at, g, dark in hits:
        m = secs(.03 + .12 * at)
        b = lp(white(m, r) * np.hanning(m), dark, 1)
        w = conv(lp(pad(y, n), dark, 2), b)
        put(out, loud(w, L + g)[:n], max(0, at - m / SR / 2))
    return out


# ------------------------------------------------ 목소리: 목청과 목구멍
def folds(f, r, oq=.62, sub=(1.,), shim=.08, jit=.012, soft=3500, up=2):
    """떨리는 목청. f = 표본별 높이(Hz). oq = 한 번 떨 때 열려 있는 몫(작을수록 죄고 거칠다).
    sub = 떨릴 때마다 되풀이되는 세기: (1,.4,.6) 이면 셋에 하나만 세서 높이의 1/3 빠르기로 그르렁거린다.
    shim·jit = 세기와 간격의 고르지 않음. 돌려주는 것: 소리, 열린 정도(숨소리를 여닫는다), 떨린 횟수"""
    n = len(f)
    g = np.repeat(f, up) / SR / up
    ph = np.cumsum(g)
    N = int(ph[-1] * 1.2) + 9
    j = np.clip(1 + jit * r.standard_normal(N), .6, 1.5)
    ph = np.cumsum(g * j[ph.astype(int)])
    k = np.minimum(ph.astype(int), N - 1)
    p = ph - k
    a = np.resize(np.asarray(sub, float), N) * np.clip(1 + shim * r.standard_normal(N), .08, 2.5)
    tp = oq * .68
    u, v = np.pi * p / tp, .5 * np.pi * (p - tp) / (oq - tp)
    d = np.where(p < tp, .5 * np.pi / tp * np.sin(u), np.where(p < oq, -.5 * np.pi / (oq - tp) * np.sin(v), 0)) * a[k]
    o = np.where(p < tp, .5 - .5 * np.cos(u), np.where(p < oq, np.cos(v), 0)) * a[k]
    d, o = (sg.resample_poly(q, 1, up)[:n] for q in (d, o))
    return lp(d - d.mean(), soft, 1), np.clip(o, 0, None), ph[::up]


def throat(x, F, B, hop=32):
    """목구멍과 입: 움직이는 공명(Hz 곡선 F, 폭 B)을 차례로 지난다"""
    y = np.asarray(x, float)
    for f, b in zip(F, B):
        z, out = np.zeros(2), np.empty(len(y))
        f = np.broadcast_to(f, len(y))
        c = -np.exp(-2 * np.pi * b / SR)
        for i in range(0, len(y), hop):
            q = 2 * np.exp(-np.pi * b / SR) * np.cos(2 * np.pi * f[i] / SR)
            out[i:i + hop], z = sg.lfilter([1 - q - c], [1, -q, -c], y[i:i + hop], zi=z)
        y = out
    return y


def mouth(m, shut, wide):
    """입을 여는 정도 m(0~1) 에 따라 공명들을 옮긴다"""
    return [a * (b / a) ** m for a, b in zip(shut, wide)]


# ------------------------------------------------ 발질
@snd('kick_whoosh', 3, lv=-15.5, pack='muin', max=6, gap=.03, jit=.08)
def kick_whoosh(i, r):  # 다리가 바람을 가른다. 닿기 .05초 앞에 부르므로 .06초쯤에 가장 세다
    d = .25
    n = secs(d)
    t = np.arange(n) / SR
    c = [.062, .069, .056][i]
    s = np.where(t < c, [.031, .035, .028][i], [.054, .062, .048][i])
    b = np.exp(-np.abs((t - c) / s) ** 1.7)
    lo, hi = [150, 130, 165][i], [660, 560, 780][i]
    f = lo + (hi - lo) * np.exp(-np.abs((t - c) / (s * 1.05)) ** 1.5)
    y = loud(swbp(white(n, r), f, 1.5, 512) * b, -10)
    y += loud(swbp(white(n, r), 70 + f * .26, 1.2, 1024) * b, -14)                   # 굵은 다리의 무게
    fl = np.interp(t, [0, c, d], [38, 82, 40])
    fl = np.clip(1 + 1.1 * np.sin(2 * np.pi * np.cumsum(fl) / SR + r.uniform(0, 6)), .05, 2.2)
    y += loud(swbp(white(n, r), 1100 + 1300 * b, 1.6, 256) * fl * b ** 1.4, -16.5)   # 통 넓은 무명 바지가 펄럭인다
    return fin(lp(y, 6500, 1), d, .004, .07)


@snd('kick_hit', 3, lv=-14, pack='muin', max=6, gap=.04, jit=.10)
def kick_hit(i, r):  # 발등이 솜 누빈 가슴을 친다: 둔탁한 몸통 울림 + 짧은 '딱'
    d = .30
    f = [1, .92, 1.07][i]
    y = np.zeros(secs(d))
    put(y, loud(thump(d, 150 * f, 66 * f, .050, .016, att=.0012), -10))             # 몸통(66~150Hz)
    put(y, loud(thump(.14, 262 * f, 150 * f, .020, .010, att=.0008), -15))          # 가슴의 빈 속
    p = trim(rec(K('impactPunch_heavy', [1, 3, 4][i])))
    put(y, loud(p * expd(len(p), .07), -15))
    put(y, loud(trim(rec(K('impactSoft_medium', i + 1))), -16), .003)
    m = secs(.10)
    q = np.arange(m) / SR
    z = white(m, r) * (np.exp(-q / .0036) + .07 * np.exp(-q / .016))
    put(y, loud(bp(z, 700, [3400, 2800, 4000][i], 1), -15), .0004)                  # 발등이 닿는 '딱'
    put(y, loud(bp(white(m, r) * np.exp(-q / .013), 240, 900, 1), -16), .001)       # 솜과 무명이 눌린다
    put(y, loud(hp(trim(rec('gse:rpg-audio/cloth%d' % (i + 1))), 600)[:secs(.09)], -30), .010)
    return fin(sat(norm(y), 2.0), d, .0003, .12)


@snd('cloth_snap', 2, lv=-20.5, pack='muin', max=3, gap=.06, jit=.12)
def cloth_snap(i, r):  # 무명 바지가 팽팽히 당겨진다: 스치다가 '팟'
    d = .12
    n = secs(d)
    t = np.arange(n) / SR
    c = [.020, .025][i]
    m = secs(.05)
    q = np.arange(m) / SR
    y = loud(swbp(white(n, r), 1300 + 2200 * np.clip(t / c, 0, 1), 1.4, 256) * np.clip(t / c, 0, 1) ** 2.2 * (t < c), -30)
    T = [.00046, .00058][i]
    put(y, loud(lp(np.where(q < T, 1 - 2 * q / T, 0), 8000, 1), -20), c)            # 천이 홱 펴지며 공기를 친다
    put(y, loud(bp(white(m, r) * np.exp(-q / .0023), 800, 7000, 1), -18), c)
    put(y, loud(bp(white(m, r) * np.exp(-q / .0050), 260, 1000, 1), -19), c)        # 두툼한 천의 몸통
    for a, g in ((.010, -26), (.019, -29), (.031, -34)):                            # 남은 떨림
        put(y, loud(bp(white(m, r) * np.exp(-q / .0028), 900, 5200, 1), g), c + a * r.uniform(.9, 1.15))
    return fin(y, d, .002, .03)


# ------------------------------------------------ 네 신. k 는 길이 배수(사신강림에서는 짧게 부른다)
def tiger(r, k=1.0):
    """백호: 숨을 내뿜으며 여는 입, 1초에 25~40번 끊기는 그르렁거림, 닫히며 가라앉는 끝"""
    n = secs(1.2 * k)
    T = lambda *p: mold(n, *[(a * k, b) for a, b in p])
    f = T((0, 76), (.06, 95), (.17, 116), (.36, 110), (.55, 93), (.72, 76), (1.2, 54)) * (1 + .03 * slow(n, r, 14))
    G, at = [], [0]                                                                   # 떨림 셋이나 넷에 하나가 세다: 1초에 25~40번, 기계처럼 고르지는 않게
    while at[-1] < 200 * k + 20:
        G.append(int(r.choice([3, 3, 3, 4])))
        at.append(at[-1] + G[-1])
    v, o, ph = folds(f, r, .62, np.concatenate([(1, .32, .52, .38)[:q] for q in G]), .20, .03, 3800)
    w, o2, _ = folds(f * .742, r, .60, (1, .5), .30, .06, 2800)                      # 덩치가 큰 만큼 목청이 두 겹으로 어긋난다
    puff = T((0, 1.0), (.10, .75), (.3, .62), (.6, .75), (.85, 1.1), (1.2, 1.3))
    x = norm(v) * .8 + norm(w) * .30 + white(n, r) / 4 * (.10 + 1.1 * o + .30 * o2) * puff * 1.6
    m = T((0, .05), (.07, .42), (.18, 1), (.38, .94), (.56, .45), (.75, .06), (1.2, 0))
    y = throat(x, mouth(m, (225, 610, 1090, 1680, 2350), (540, 1010, 1560, 2140, 2800)), (110, 140, 190, 270, 380))
    y = tint(y, {63: -15, 125: -8, 250: -4, 500: -2, 1000: -4, 2000: -9, 4000: -16, 8000: -27, 16000: -45}, .85)
    y *= 1 - .55 * (.5 - .5 * np.cos(2 * np.pi * np.interp(ph[:n] - .4, at, np.arange(len(at)))))   # 목젖이 떨리며 숨을 끊는다
    s = white(n, r) * np.clip(o, 0, 1.4) ** 1.3 * (.35 + .65 * m)                     # 목을 긁고 나오는 쉰 숨
    y = loud(y, -10) + loud(bp(s, 2200, 4200, 1), -20.5) + loud(bp(s, 3800, 8000, 1), -27)
    q = lp(pad(shift(trim(rec(A + 'roar-1')), -1.5)[secs(.03):], n), 4500, 4)         # 녹음한 짐승 소리를 얇게 깔아 결을 살린다
    e = T((0, 0), (.03, .5), (.10, .9), (.20, 1), (.40, .94), (.55, .60), (.68, .24), (.80, .06), (.95, 0), (1.2, 0))
    return loud(loud(y, -10) + loud(q, -18), -10) * e


def dragon(r, k=1.0):
    """청룡: 긴 목에서 울리는 낮은 울음이 천천히 흘러내리고 천둥이 함께 구른다"""
    n = secs(1.4 * k)
    t = np.arange(n) / SR
    T = lambda *p: mold(n, *[(a * k, b) for a, b in p])
    g = T((0, 150), (.12, 212), (.28, 206), (.60, 168), (.95, 124), (1.2, 99), (1.4, 88))
    g = g * (1 + .013 * np.sin(2 * np.pi * np.cumsum(T((0, 4), (1.4, 6))) / SR) * np.clip(t / .25, 0, 1) + .012 * slow(n, r, 9))
    h, oh, _ = folds(g, r, .66, (1,), .07, .012, 3200)                               # 길게 우는 목소리
    h2, _, _ = folds(g * .9935 * (1 + .006 * slow(n, r, 5)), r, .62, (1,), .10, .016, 3000)   # 아주 조금 어긋난 목청 하나 더: 몸집
    v, o, ph = folds(g * .5, r, .54, (1, .60), .18, .03, 2800)                       # 한 옥타브 아래의 그르렁거림
    x = norm(h) * .75 + norm(h2) * .50 + norm(v) * .85 + white(n, r) / 4 * (.06 + .6 * o + .3 * oh) * 1.3
    m = T((0, 0), (.14, .85), (.32, 1), (.70, .6), (1.1, .15), (1.4, 0))
    y = throat(x, mouth(m, (170, 380, 640, 900, 1250, 1700, 2300), (290, 600, 900, 1250, 1650, 2200, 2900)), (75, 85, 100, 130, 170, 230, 330))
    p = np.interp(np.arange(n) - SR * (.0036 + .0026 * t / (1.4 * k)), np.arange(n), y)   # 비늘 덮인 긴 몸을 타고 도는 되울림
    y = tint(norm(y) + norm(p) * .5, {63: -13, 125: -5, 250: -3, 500: -4, 1000: -6, 2000: -10, 4000: -18, 8000: -30, 16000: -50}, .85)
    y *= np.clip(1 + .22 * slow(n, r, 7), .5, 1.5) * (1 - .30 * (.5 - .5 * np.cos(np.pi * ph[:n])))   # 고르지 않은 숨, 두 번에 한 번 꺾이는 떨림
    e = T((0, 0), (.05, .45), (.15, 1), (.45, .96), (.80, .74), (1.05, .40), (1.25, .10), (1.4, 0))
    b = hp(pad(thunder_burst(1, r), n), 60, 2)                                       # 천둥: 앞의 벼락은 누르고 뒤의 구름을 살린다
    return loud(y * e, -10) + loud(b * T((0, .45), (.10, .5), (.30, 1), (.80, 1.5), (1.2, 1), (1.4, .2)), -13)


def bird(r, k=1.0):
    """주작: 튀어 오르듯 시작해 맑고 길게 뻗다 흘러내리는 울음. 아래에서 불꽃이 탁탁 튄다"""
    d = 1.0 * k
    n = secs(d)
    t = np.arange(n) / SR
    T = lambda *p: mold(n, *[(a * k, b) for a, b in p])
    f = T((0, 930), (.035, 1420), (.10, 1790), (.19, 1850), (.42, 1740), (.60, 1500), (.76, 1230), (1.0, 1050))
    trill = np.sin(2 * np.pi * np.cumsum(T((0, 29), (.25, 21), (.6, 12), (1.0, 9))) / SR)
    f = f * (1 + trill * T((0, .004), (.05, .030), (.20, .016), (.55, .010), (1.0, .012)) + .005 * slow(n, r, 34))
    ph = 2 * np.pi * np.cumsum(f) / SR
    hot = T((0, .3), (.10, 1), (.40, .85), (.70, .36), (1.0, .1))
    y = np.sin(ph)
    for q, a, p in ((2, .82, .6), (3, .55, 1.1), (4, .30, 2.0), (5, .17, .3), (6, .08, 1.7)):
        y += a * hot ** (.6 + .25 * q) * np.sin(q * ph + p)
    f2 = 2 * np.pi * np.cumsum(f * T((0, .70), (.2, .765), (.5, .73), (1.0, .70))) / SR   # 새는 목청이 둘이라 다른 음이 함께 난다
    y += (np.sin(f2) + .5 * np.sin(2 * f2 + 1)) * T((0, 0), (.08, 1), (.35, .7), (.6, .2), (1.0, 0)) * .30
    y *= 1 + hot * (.20 * norm(lp(white(n, r), 150)) + .13 * trill)
    y = loud(y, -10) + loud(swbp(white(n, r), f * 1.9, 1.0, 512), -26)
    e = T((0, 0), (.015, .6), (.065, 1), (.125, .66), (.24, .97), (.42, .88), (.60, .52), (.74, .17), (.85, 0), (1.0, 0))
    y = echoes(y * e, r, d, [(.17 * k, -13, 5200), (.30 * k, -17, 3800)])
    return y + loud(fire(r, d), -18.5)


def fire(r, d, thick=46):
    """타오르는 불: 낮게 이는 불길과 튀는 불티"""
    n = secs(d)
    t = np.arange(n) / SR
    c = np.clip(t / .04, 0, 1) * np.clip((d - t) / (d * .45), 0, 1)
    y = loud(swbp(colored(n, r, -.6), 240 + 520 * np.exp(-((t - .10) / .10) ** 2), 2.4, 512) * np.clip(1 + .8 * slow(n, r, 19), .1, 3) * c, -14)
    z = np.zeros(n)
    s = [shift(trim(rec(A + 'twig_snap-%d' % j)), -5) for j in (1, 2)]
    q = .012
    while q < d - .05:
        g = r.uniform(.10, 1) ** 1.6 * (1 - .5 * q / d)
        if r.random() < .25:                                                          # 마른 가지가 터지는 녹음
            b = s[int(r.integers(2))]
            a = int(r.uniform(.1, .7) * len(b))
            add(z, norm(b[a:a + secs(.03)] * expd(len(b[a:a + secs(.03)]), .009)), q, g * .8)
        else:
            m = secs(.025)
            u = np.arange(m) / SR
            p = r.uniform(520, 1500)
            add(z, norm(bp(white(m, r) * np.exp(-u / r.uniform(.0004, .0022)), 1100, 8500, 1)) + .35 * np.sin(2 * np.pi * p * u) * np.exp(-u / .003), q, g)
        q += r.exponential(1 / thick)
    return y + loud(z, -11)


def turtle(r, k=1.0):
    """현무: 바위 판이 땅을 찍고, 자갈이 튀고, 얼음에 금이 간다"""
    d = .9 * k
    n = secs(d)
    t = np.arange(n) / SR
    y = loud(thump(d, 104, 38, .13 * k ** .5, .045, att=.0012), -9)
    y += pad(loud(thump(.22, 215, 92, .038, .014, att=.0006), -13), n)
    rock = np.zeros(n)                                                               # 돌의 짧은 울림
    for f, g in ((146, 1), (232, .9), (318, .9), (451, .8), (596, .7), (828, .6), (1140, .5), (1590, .4), (2230, .3)):
        for s in (1, r.uniform(1.03, 1.09)):
            f1 = f * s * r.uniform(.97, 1.03)
            rock += g * r.uniform(.6, 1) * np.sin(2 * np.pi * f1 * t + r.uniform(0, 6.28)) * np.exp(-6.91 * t / (r.uniform(.10, .19) * (300 / f1) ** .25))
    y += loud(rock * np.clip(t / .0008, 0, 1), -13)
    y += loud(swlp(colored(n, r, -.5), 320 + 5200 * np.exp(-t / .018), 1, 256) * np.exp(-t / .055), -13)   # 땅이 부서지는 소리
    put(y, loud(shift(trim(rec(A + 'ground_slam-2')), -4), -13))
    put(y, loud(shift(trim(rec(K('impactMining', int(r.integers(5))))), -7), -14))
    y = loud(sat(norm(y), 2.2), -10)
    y += loud(debris(d, r, 120, 420, 4200, .045, .22 * k ** .5, stone=.35), -21)    # 자갈
    y += loud(debris(d, r, 38, 170, 700, .06, .24 * k ** .5, stone=.2), -22)        # 굵은 돌
    y += loud(crack(n, r, .085 * k ** .5), -18)
    w = conv(y, field_ir(.6, int(r.integers(1 << 30)), near=.05, slaps=5, dark=1500, tail=.16))[:n]
    return y + loud(w, -24)


def crack(n, r, at):
    """언 강에 금이 가는 소리: 높은 소리가 먼저 닿고 낮은 소리가 뒤따라 '쩌엉' 하고 내려온다"""
    y = np.zeros(n)
    for q, g in ((0, 1), (.026, .55), (.071, .72), (.098, .35)):
        m = secs(.085)
        u = np.arange(m) / SR
        f = 900 + 7600 * np.exp(-u / .0085)
        add(y, osc(f, r.uniform(0, 6)) * np.exp(-u / .017) * np.clip(u / .0004, 0, 1), at + q, .5 * g)
        add(y, click(r, .012, 2400, 13000, .0012), at + q, .9 * g)
    s = hp(trim(rec(A + 'ice-2')), 1200, 2)[secs(.43):secs(.62)]                     # 얼음 녹음을 조금
    put(y, loud(s * expd(len(s), .05), lmax(y) - 7), at + .004)
    return y


@snd('roar_tiger', 1, lv=-11, pack='muin', max=2, gap=.12, jit=.05)
def roar_tiger(i, r):
    y = sat(norm(tiger(r)), 2.2)
    return fin(echoes(y, r, 1.2, [(.40, -12, 1700), (.60, -17, 1200), (.74, -21, 900)]), 1.2, .004, .25)


@snd('roar_dragon', 1, lv=-10.5, pack='muin', max=2, gap=.12, jit=.04)
def roar_dragon(i, r):
    y = sat(norm(dragon(r)), 1.8)
    return fin(echoes(y, r, 1.4, [(.34, -15, 1300), (.62, -19, 900)]), 1.4, .004, .30)


@snd('cry_bird', 1, lv=-14, pack='muin', max=2, gap=.12, jit=.04)
def cry_bird(i, r):
    return fin(sat(norm(bird(r)), 1.3), 1.0, .003, .14)


@snd('thud_turtle', 1, lv=-10, pack='muin', max=2, gap=.10, jit=.05)
def thud_turtle(i, r):
    return fin(turtle(r), .9, .0003, .30)


# ------------------------------------------------ 기합
@snd('shout_ik', 3, lv=-13.5, pack='muin', max=2, gap=.20, jit=.04)
def shout_ik(i, r):  # 배에서 밀어 올린 짧고 굵은 숨. 말이 아니라 소리다: 숨이 터지고, 목이 닫히고, 남은 숨이 샌다
    d = .35
    n = secs(d)
    t = np.arange(n) / SR
    f0, stop = [(172, .172), (156, .194), (186, .158)][i]
    f = f0 * mold(n, (0, .78), (.035, 1.12), (.08, 1.15), (stop, .84), (d, .72)) * (1 + .016 * slow(n, r, 26))
    v, o, _ = folds(f, r, .46, (1, .68), .13, .024, 7000)                             # 나이 든 목: 떨림이 고르지 않고 쉬었다
    e = mold(n, (0, 0), (.010, .55), (.032, 1), (.09, .97), (stop - .030, .82), (stop, 0), (d, 0))
    x = swlp(norm(v), 900 + 6500 * e ** 1.5, 1, 256) + white(n, r) / 4 * (.06 + .80 * o)   # 힘을 줄수록 밝아진다
    S, W = [((430, 1480, 2480), (350, 1950, 2720)), ((590, 1540, 2400), (460, 1700, 2540)), ((460, 1230, 2320), (375, 1460, 2440))][i]
    m = mold(n, (0, 0), (.05, .35), (stop, 1), (d, 1))
    F = mouth(m, S + (3350, 4200), W + (3300, 4150))
    y = throat(x, F, (110, 130, 170, 230, 300)) * e
    y = tint(y, {63: -30, 125: -14, 250: -5, 500: -1, 1000: -4, 2000: -4, 4000: -10, 8000: -22, 16000: -40}, .75)
    z = throat(white(n, r), [q * 1.02 for q in F], (170, 190, 260, 340, 420))         # 앞의 'ㅎ' 과, 닫힌 뒤 새는 숨
    a = stop + .022
    b = np.clip((t - a) / .003, 0, 1) * (np.exp(-np.maximum(t - a, 0) / .024) + .16 * np.clip((d - t) / .12, 0, 1))
    y = loud(y, -10) + loud(z * np.exp(-((t - .010) / .010) ** 2), -21) + loud(z * b, -24)
    h = bp(white(n, r), 3600, 8200, 1)                                                # 이 사이로 새는 바람
    y += loud(h * np.clip(o, 0, 1.4) * e, -27) + loud(h * b, -31)
    y = sat(norm(y), 1.7)
    return fin(hp(echoes(y, r, d, [(.075, -19, 2400)]), 80, 2), d, .002, .06)


# ------------------------------------------------ 사방이 열린다, 사신강림
@snd('sabang_open', 1, lv=-11.5, pack='muin', max=1, gap=.5, jit=.0)
def sabang_open(i, r):  # 네 신이 모두 대답했다: 큰북과 징, 몰아가는 북, 솟아오르는 태평소. 끝을 맺지 않고 열어 둔다
    from solo import taepyeongso
    from band import midi
    d = 2.5
    n = secs(d)
    y = np.zeros(n)
    put(y, loud(drum('daebuk', 2, 0), -13))
    put(y, loud(drum('buk', 2, 1), -17))
    put(y, loud(drum('jing', 2, 0), -20), .004)
    g, q, k = .235, .34, 0
    while q < 1.30:                                                                  # 북이 점점 촘촘하고 세게
        u = q / 1.30
        put(y, loud(drum('buk', 0 if u < .45 else 1 if u < .85 else 2, k), -23 + 9.5 * u), q)
        if u > .8:
            put(y, loud(drum('bukens', 1, k), -19), q)
        q += g
        g = max(.074, g * .80)
        k += 1
    put(y, loud(drum('daebuk', 2, 1), -10), 1.36)                                    # 열리는 순간
    put(y, loud(drum('bukens', 2, 2), -14), 1.36)
    put(y, loud(drum('buk', 2, 2), -14), 1.36)
    put(y, loud(drum('kk', 1, 0), -23), 1.36)
    put(y, loud(drum('jing', 2, 1), -16.5), 1.364)
    N = [(.10, .26, midi('A4'), .72, ('push',)), (.36, .30, midi('D5'), .80, ()), (.66, .26, midi('F5'), .84, ('g-2',)), (.92, .44, midi('G5'), .90, ('slide',)), (1.36, 1.02, midi('A5'), 1.0, ('slide', 'deep'))]
    s = pad(taepyeongso(N, 5).astype(float), n)
    put(y, loud(s * mold(n, (0, .30), (.9, .52), (1.32, .72), (1.44, 1), (1.9, .92), (2.5, .3)), -13))
    w = conv(y, field_ir(1.4, 71, near=.05, slaps=6, dark=2600, tail=.45))[:n]
    return fin(sat(norm(y + loud(w, -22)), 1.1), d, .0004, .75)


SASIN = (.58, 1.05, 1.45, 1.88, 2.60)   # 용, 범, 새, 거북, 큰 타격이 나는 때(초). 화면의 차례가 바뀌면 여기만 고친다


@snd('sasin', 1, lv=-8, pack='muin', max=1, gap=.6, jit=.0)
def sasin(i, r):  # 사신강림: 처음에 한 번만 부른다. 네 신이 차례로 울고, 큰북과 징이 함께 떨어진다
    d = max(3.5, SASIN[4] + .9)
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    u = np.clip(t / SASIN[0], 0, 1)                                                  # 여는 숨: 땅이 낮게 울고 바람이 모인다
    y += loud(swbp(white(n, r), 180 + 1300 * u ** 2, 1.7) * np.where(t < SASIN[0], u ** 1.8, np.exp(-(t - SASIN[0]) / .10)), -24)
    put(y, loud(drum('daebuk', 0, 0), -21), 0)
    put(y, loud(drum('daebuk', 0, 1), -23), .32)
    for at, (fn, k, L) in zip(SASIN, ((dragon, .50, -15), (tiger, .50, -14.5), (bird, .52, -17), (turtle, .62, -14))):
        x = sat(norm(fn(r, k)), 1.6)
        put(y, loud(fade(x, .003, len(x) / SR * .35), L), at)
    b = SASIN[4]
    a = b - .36                                                                      # 거꾸로 차오르는 바람
    q = np.clip((t - a) / (b - a), 0, 1)
    y += loud(swbp(white(n, r), 260 + 3600 * q ** 2.4, 1.5) * q ** 2.6 * (t < b), -20)
    s = np.zeros(n)
    for kind, j, L, late in (('daebuk', 0, -10, 0), ('daebuk', 2, -12, .006), ('boom', 0, -13, 0), ('bukens', 1, -14, .004), ('buk', 1, -14, 0),
                             ('jing', 0, -15.5, .003), ('jing', 1, -19, .010), ('kk', 1, -24, .002)):
        put(s, loud(drum(kind, 2, j), L), b + late)
    put(s, loud(thump(.5, 170, 48, .10, .030, att=.001), -13), b)
    y += loud(sat(norm(s), 1.8), -8.5)
    w = conv(y, field_ir(1.6, 73, near=.06, slaps=7, dark=1900, tail=.5))[:n]
    return fin(sat(norm(y + loud(w, -21)), 1.05), d, .003, .55)


if __name__ == '__main__':
    main()
