# 이어지는 소리(엔진·기차·걷는 무리)와 배경음. 모두 주기 P 로 완전히 이어진다.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *


def circ(x, P, xf=1.0):
    """길이 P(초) 의 고리로 만든다: 끝을 처음에 같은 세기로 겹친다"""
    n = secs(P)
    k = secs(xf)
    assert len(x) >= n + k, (len(x) / SR, P + xf)
    y = x[:n].copy()
    a = np.sin(np.linspace(0, np.pi / 2, k))
    b = np.cos(np.linspace(0, np.pi / 2, k))
    if x.ndim == 2:
        a = a[:, None]
        b = b[:, None]
    y[:k] = x[:k] * a + x[n:n + k] * b
    return y


def cadd(y, s, at, g=1.0):
    """고리에 더하기(끝을 넘으면 처음으로)"""
    n = len(y)
    i = secs(at) % n
    k = 0
    while k < len(s):
        m = min(len(s) - k, n - i)
        y[i:i + m] += s[k:k + m] * g
        k += m
        i = 0
    return y


def cnoise(n, r, shape):
    """고리로 이어지는 잡음. shape(f)->진폭"""
    X = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    y = np.fft.irfft(X * shape(np.maximum(f, 1)), n)
    return y / (np.std(y) + 1e-12)


def cslow(n, r, fmax, lo=0.0):
    """고리로 이어지는 느린 흔들림(표준편차 1)"""
    X = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    y = np.fft.irfft(X * ((f <= fmax) & (f > lo)), n)
    return y / (np.std(y) + 1e-12)


def bandshape(a, b, o=2):
    return lambda f: 1 / np.sqrt((1 + (a / f) ** (2 * o)) * (1 + (f / b) ** (2 * o)))


def cfilt(y, fn):
    """고리에 거르개(주파수 영역이라 이음매가 없다)"""
    f = np.fft.rfftfreq(len(y), 1 / SR)
    H = fn(np.maximum(f, 1))
    if y.ndim == 2:
        return np.stack([np.fft.irfft(np.fft.rfft(y[:, c]) * H, len(y)) for c in range(2)], 1)
    return np.fft.irfft(np.fft.rfft(y) * H, len(y))


def cconv(y, ir):
    """고리 울림"""
    n = len(y)
    if ir.ndim == 1:
        ir = ir[:, None]
    k = int(np.ceil(len(ir) / n)) * n
    w = pad(ir, k).reshape(-1, n, ir.shape[1]).sum(0)
    yy = y if y.ndim == 2 else np.stack([y] * ir.shape[1], 1)
    return np.stack([np.fft.irfft(np.fft.rfft(yy[:, c]) * np.fft.rfft(w[:, c % w.shape[1]]), n) for c in range(yy.shape[1])], 1)


def cswbp(z, fc, bw):
    """고리 잡음에 움직이는 대역 통과(양쪽에 감아 붙여 계산)"""
    k = 4096 * 2
    zz = np.concatenate([z[-k:], z, z[:k]])
    ff_ = np.concatenate([fc[-k:], fc, fc[:k]])
    return swbp(zz, ff_, bw, 2048)[k:k + len(z)]


# ------------------------------------------------ 탈것
def engine(P, rps, cyl, r, pipe, rough=.25, noise=.5):
    """내연 기관: 폭발마다 배기관이 울린다. 실린더마다 세기가 달라 털털거린다"""
    n = secs(P)
    y = np.zeros(n)
    fires = int(round(P * rps * cyl / 2))
    amp = 1 + rough * r.standard_normal(cyl)
    L = secs(.09)
    t = np.arange(L) / SR
    for k in range(fires):
        a = amp[k % cyl] * (1 + .12 * r.standard_normal())
        s = np.zeros(L)
        for f, g, T in pipe:
            s += g * np.sin(2 * np.pi * f * (1 + r.normal(0, .01)) * t) * np.exp(-t / T)
        s += norm(bp(white(L, r), 250, 2600, 1) * np.exp(-t / .006)) * noise * .5
        cadd(y, s * (1 - np.exp(-t / .0007)), (k + r.normal(0, .03)) * P / fires, a)
    return y


@snd('tank_engine', 1, lv=-13, phone=-4.5, pack='tank_engine', max=4, loop=True)
def tank_engine(i, r):  # 전차: 낮은 디젤 박동 + 궤도가 철컥거리고 삐걱인다
    P = 5.0
    n = secs(P)
    y = engine(P, 13.6, 12, r, ((52, 1.0, .030), (96, .9, .022), (178, .55, .014), (330, .32, .008), (640, .16, .005)), .30, .6)
    y = norm(sat(norm(y), 2.4))
    tr = np.zeros(n)
    links = int(P * 15.2)
    for k in range(links):
        s = norm(rec('gse:impact-sounds/impactPlate_light_00%d' % (k % 5)))[:secs(.12)]
        cadd(tr, shift(s, r.uniform(-7, -2)) * .5, (k + r.normal(0, .05)) * P / links, r.uniform(.4, 1))
        cadd(tr, clack(r, .04, (700, 1500, 2600), tau=.005), (k + .5 + r.normal(0, .06)) * P / links, r.uniform(.15, .5))
    y += norm(tr) * .34
    for k in range(3):  # 궤도 삐걱임
        m = secs(r.uniform(.25, .5))
        t = np.arange(m) / SR
        f = r.uniform(950, 1500) * (1 + .06 * np.sin(2 * np.pi * r.uniform(5, 9) * t))
        s = (osc(f) + .5 * osc(f * 2.01) + .25 * osc(f * 3.02)) * np.sin(np.pi * t / t[-1]) ** 1.5
        cadd(y, s, P * (k + r.uniform(.2, .6)) / 3, .045)
    y += cnoise(n, r, bandshape(60, 420, 1)) * .10
    return norm(cfilt(y, lambda f: 1 / np.sqrt(1 + (32 / f) ** 4)))


@snd('truck_engine', 1, lv=-16, phone=-5, pack='truck_engine', max=4, loop=True)
def truck_engine(i, r):  # 군용 트럭: 가벼운 6기통과 기어 울음, 덜컹이는 짐칸
    P = 4.0
    n = secs(P)
    y = engine(P, 24.5, 6, r, ((74, 1.0, .020), (148, .8, .013), (290, .5, .008), (560, .3, .005)), .16, .5)
    y = norm(sat(norm(y), 2.0))
    t = np.arange(n) / SR
    for f, g in ((round(588 * P) / P, .05), (round(882 * P) / P, .03), (round(1176 * P) / P, .02)):
        y += g * np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * t * 1 / P * 3))
    for k in range(9):
        s = norm(rec('gse:impact-sounds/%s_00%d' % (['impactWood_light', 'impactPlate_light'][k % 2], k % 5)))[:secs(.15)]
        cadd(y, s, P * r.random(), r.uniform(.05, .16))
    y += cnoise(n, r, bandshape(180, 2400, 1)) * (1 + .3 * cslow(n, r, 9)) * .13
    for k in range(26):                                          # 적재함 판자와 사슬
        cadd(y, clack(r, .03, (800, 1500, 2700), tau=.004, tone=.006), P * r.random(), r.uniform(.03, .13))
    return norm(cfilt(y, lambda f: 1 / np.sqrt(1 + (38 / f) ** 4)))


@snd('train_run', 1, lv=-14, pack='train_run', max=2, loop=True)
def train_run(i, r):  # 증기 기관차: 칙칙폭폭, 선로 이음매, 쇠바퀴
    P = 6.0
    n = secs(P)
    y = np.zeros(n)
    rev = 7  # 6초에 일곱 바퀴, 한 바퀴에 네 번
    for k in range(rev * 4):
        a = [1.0, .72, .88, .66][k % 4]
        m = secs(.26)
        t = np.arange(m) / SR
        z = swbp(colored(m, r, -.4), 1500 * np.exp(-t / .09) + 420, 2.0, 512) * (1 - np.exp(-t / .010)) * np.exp(-t / .075)
        cadd(y, norm(z), (k + r.normal(0, .02)) * P / (rev * 4), a * .75)
        cadd(y, thump(.16, 105, 58, .045, .03, att=.006), k * P / (rev * 4), a * .55)
    for k in range(8):  # 이음매: 타당-타당
        for q, g in ((0, 1), (.105, .8), (.33, .55), (.435, .45)):
            s = norm(shift(rec('gse:impact-sounds/impactMetal_heavy_00%d' % (k % 5)), -9))[:secs(.2)]
            cadd(y, s, k * P / 8 + q, .26 * g)
            cadd(y, thump(.14, 150, 70, .03, .015), k * P / 8 + q, .34 * g)
    y += cnoise(n, r, bandshape(70, 520, 1)) * .16
    y += cnoise(n, r, bandshape(1800, 6000, 1)) * (1 + .5 * cslow(n, r, 6)) * .035
    return norm(cfilt(sat(norm(y), 1.5), lambda f: 1 / np.sqrt(1 + (36 / f) ** 4)))


@snd('crowd_walk', 1, lv=-22, pack='crowd_walk', max=2, loop=True)
def crowd_walk(i, r):  # 피란길: 많은 발걸음, 짐 스치는 소리, 수레 삐걱임(말소리는 알아들을 수 없게)
    P = 10.0
    n = secs(P)
    y = np.zeros(n)
    for p in range(17):  # 사람마다 걸음이 다르다
        st = r.uniform(.50, .66)
        c = int(round(P / st))
        g = r.uniform(.25, 1) ** 1.4
        of = r.random()
        sh = r.uniform(-4, 3)
        for k in range(c):
            s = norm(rec(['gse:rpg-audio/footstep0%d' % (r.integers(8)), 'gse:impact-sounds/footstep_grass_00%d' % r.integers(5)][int(r.integers(2))]))[:secs(.3)]
            cadd(y, lp(shift(s, sh), 1500 + 5000 * g, 1), (k + of + r.normal(0, .03)) * P / c, g * r.uniform(.6, 1) * .5)
    for k in range(20):
        s = norm(rec('gse:rpg-audio/cloth%d' % r.integers(1, 5)))[:secs(.6)]
        cadd(y, s, P * r.random(), r.uniform(.05, .16))
    for k in range(7):  # 소달구지 바퀴
        s = norm(rec('gse:rpg-audio/creak%d' % (k % 3 + 1)))[:secs(.9)]
        cadd(y, shift(s, r.uniform(-7, -2)), P * (k + r.random() * .6) / 7, r.uniform(.10, .22))
    m = rec('gse:opengameart/crowd-1')
    m = circ(m[secs(.6):], P, 1.5) if len(m) > secs(12.2) else circ(np.tile(m, 2), P, 1.5)
    y += norm(cfilt(m, bandshape(160, 620, 2))) * .16
    return norm(y)


# ------------------------------------------------ 배경음(스테레오)
def two(f):
    return np.stack([f(0), f(1)], 1)


def widen(a, b, w=.6):
    """같은 부분 a 와 서로 다른 b0,b1"""
    return np.stack([a + w * b[0], a + w * b[1]], 1)


def recloop(name, P, r, lo=30, hi=16000, xf=1.4):
    """녹음에서 두 자리를 골라 좌우로 두고 고리로 만든다"""
    x = rec(name)
    x = trim(x, -45)
    while len(x) < secs(P + xf + .2):  # 짧은 녹음은 겹쳐 늘린다
        k = secs(min(1.0, len(x) / SR * .3))
        w = np.linspace(0, 1, k)
        x = np.concatenate([x[:-k], x[-k:] * np.sqrt(1 - w) + x[:k] * np.sqrt(w), x[k:]])
    L = circ(x, P, xf)
    R = np.roll(L, secs(P * .47))
    y = np.stack([L, R], 1)
    return cfilt(y, bandshape(lo, hi, 1)) / (np.std(L) + 1e-9)


@snd('wind', 1, lv=-24, pack='amb_wind', loop=True, st=True)
def wind(i, r):  # 산등성이 바람
    P = 16.0
    n = secs(P)
    g = np.exp(.52 * cslow(n, r, .38)).clip(.3, 3.2)              # 돌풍: 몇 초에 한 번 몰려왔다 간다

    def ch(c):
        q = np.random.default_rng(100 + c)
        a = cswbp(cnoise(n, q, lambda f: f ** -.45), 250 * (1 + .55 * cslow(n, q, .4)).clip(.4, 2.6), 1.7)
        b = cswbp(cnoise(n, q, lambda f: f ** -.2), 760 * (1 + .30 * cslow(n, q, .7)).clip(.5, 2), .55)
        c_ = cnoise(n, q, bandshape(1600, 5200, 1))
        return norm(a) * .9 * g + norm(b) * .24 * g ** 1.7 + c_ * .024 * g ** 2
    y = two(ch)
    x = recloop('gse:opengameart/wind-4', P, r, 60, 6000)
    return y / np.std(y) * .85 + x * .45 * (g ** .8)[:, None]


@snd('snow_wind', 1, lv=-22, pack='amb_snow', loop=True, st=True)
def snow_wind(i, r):  # 장진호의 눈보라: 높고 날카롭게 우는 바람
    P = 16.0
    n = secs(P)
    g = np.exp(.58 * cslow(n, r, .42)).clip(.25, 3.4)

    def ch(c):
        q = np.random.default_rng(200 + c)
        a = cswbp(cnoise(n, q, lambda f: f ** -.4), 330 * (1 + .6 * cslow(n, q, .5)).clip(.35, 2.8), 1.5)
        y = norm(a) * .8 * g
        for f, gg in ((610, .30), (930, .22), (1420, .12)):  # 능선과 철조망이 우는 소리
            h = cslow(n, q, .6)
            y += norm(cswbp(cnoise(n, q, lambda f: f ** 0), f * (1 + .16 * h).clip(.6, 1.6), .16)) * gg * np.clip(g * (1 + .7 * h), 0, 3) ** 1.6
        s = cnoise(n, q, bandshape(3800, 11000, 1)) * np.clip(1 + .8 * cslow(n, q, 3.0), 0, 3) * g
        return y + s * .045
    return two(ch)


@snd('rain', 1, lv=-23, pack='amb_rain', loop=True, st=True)
def rain(i, r):  # 장대비: 고른 빗소리와 가까운 물방울
    P = 14.0
    n = secs(P)
    x = recloop('gse:opengameart/rain-1', P, r, 120, 15000)
    x2 = recloop('gse:opengameart/rain-2', P * .5 + 2.4, r, 200, 15000) if False else 0
    y = x * .75
    base = two(lambda c: cnoise(n, np.random.default_rng(300 + c), lambda f: bandshape(500, 9000, 1)(f) * f ** -.25))
    y = y + base * .40
    dr = np.zeros((n, 2))
    for k in range(230):
        m = secs(r.uniform(.004, .02))
        f = np.exp(r.uniform(np.log(700), np.log(5200)))
        s = np.sin(2 * np.pi * np.cumsum(f * (1 + .4 * np.arange(m) / m)) / SR) * expd(m, m / SR * .3) + bp(white(m, r), 1500, 9000, 1) * expd(m, .0015) * .5
        p = r.uniform(-1, 1)
        for c in (0, 1):
            q = dr[:, c]
            cadd(q, s, 0 + P * ((k + r.random()) / 230), .35 * r.uniform(.15, 1) ** 2 * np.sqrt(.5 * (1 + (2 * c - 1) * p)))
    return y + dr / (np.std(dr) + 1e-9) * .20


@snd('fire', 1, lv=-24, pack='amb_fire', loop=True, st=True)
def fire(i, r):  # 타는 마을·모닥불
    P = 12.0
    n = secs(P)
    x = recloop('gse:opengameart/campfire-1', P, r, 70, 14000)
    rum = two(lambda c: cnoise(n, np.random.default_rng(400 + c), lambda f: bandshape(45, 260, 1)(f) * f ** -.3) * np.clip(1 + .5 * cslow(n, np.random.default_rng(410 + c), 6), .1, 3))
    y = x * .75 + rum * .55
    cr = np.zeros((n, 2))
    t = 0
    while t < P:
        t += r.exponential(.075)
        b = click(r, r.uniform(.002, .014), 900, 9500, r.uniform(.0005, .0035)) * r.uniform(.1, 1) ** 2.2
        p = r.uniform(-.8, .8)
        for c in (0, 1):
            cadd(cr[:, c], b, t, np.sqrt(.5 * (1 + (2 * c - 1) * p)))
    return y + norm(cr) * 2.6


@snd('river', 1, lv=-24, pack='amb_river', loop=True, st=True)
def river(i, r):  # 강물
    P = 13.0
    n = secs(P)
    x = recloop('gse:opengameart/water_flow-2', P, r, 120, 14000, 1.2)
    y = recloop('gse:opengameart/water_flow-3', P, r, 120, 14000, 1.2)
    low = two(lambda c: cnoise(n, np.random.default_rng(500 + c), lambda f: bandshape(120, 700, 1)(f) * f ** -.3) * np.clip(1 + .25 * cslow(n, np.random.default_rng(510 + c), 1.5), .3, 2))
    return x * .7 + np.roll(y, secs(3), 0) * .35 + low * .35


@snd('sea', 1, lv=-23, pack='amb_sea', loop=True, st=True)
def sea(i, r):  # 파도
    P = 17.0
    n = secs(P)
    t = np.arange(n) / SR
    y = np.zeros((n, 2))
    for k in range(3):
        c = P * (k + .35) / 3
        d = (t - c + P / 2) % P - P / 2
        e = np.where(d < 0, np.exp(d / 1.15), np.exp(-d / 1.7)) * (.85 + .15 * r.random())
        for q in (0, 1):
            z = cnoise(n, np.random.default_rng(600 + 10 * k + q), lambda f: f ** -.35)
            f = 380 + 1500 * np.exp(-((d - .1 - .12 * q) / .9) ** 2)
            y[:, q] += norm(cswbp(z, f, 2.2)) * e
    low = two(lambda c: cnoise(n, np.random.default_rng(660 + c), lambda f: bandshape(40, 260, 1)(f) * f ** -.4))
    y = y / np.std(y) * .9 + low * .30
    for k in range(3):
        x = norm(rec('gse:opengameart/ocean_wave-%d' % (k + 1)))
        for c in (0, 1):
            cadd(y[:, c], x, P * (k + .12 + .015 * c) / 3, 1.0)
    for k in range(2):
        x = norm(hp(rec('gse:opengameart/seagull-%d' % [2, 4][k]), 900))
        w = lp(x, 5000, 1)
        for c in (0, 1):
            cadd(y[:, c], w, P * (.28 + .47 * k) + .01 * c, [.16, .10][c ^ k])
    return y


@snd('night', 1, lv=-29, pack='amb_night', loop=True, st=True)
def night(i, r):  # 여름밤 풀벌레와 먼 소쩍새
    P = 16.0
    n = secs(P)
    t = np.arange(n) / SR
    x = recloop('gse:opengameart/crickets-2', P, r, 900, 15000)
    y = x * .42
    air = two(lambda c: cnoise(n, np.random.default_rng(700 + c), lambda f: bandshape(70, 420, 1)(f) * f ** -.4) * np.clip(1 + .4 * cslow(n, np.random.default_rng(710 + c), .5), .2, 2))
    y = y + air * .30
    w = np.zeros(n)  # 소쩍- 소쩍- (두 음으로 우는 밤새)
    for k in range(4):
        b = 1.2 + 1.55 * k
        for q, f, L in ((0, 1190, .13), (.21, 880, .30)):
            m = secs(L)
            u = np.arange(m) / m
            s = osc(f * (1 + .02 * np.sin(np.pi * u))) * np.sin(np.pi * u) ** .8
            cadd(w, s + .1 * osc(np.full(m, f * 2.)) * np.sin(np.pi * u), b + q, 1)
    w = cconv(w, hall_ir(2.2, .05, 71, .4))
    return y + w / (np.abs(w).max()) * np.array([.55, .35])


@snd('battle_far', 1, lv=-20, phone=-4.5, pack='amb_battle', loop=True, st=True)
def battle_far(i, r):  # 산 너머 전투: 포성과 총성이 구른다
    P = 20.0
    n = secs(P)
    y = np.zeros((n, 2))
    Z = [np.load(os.path.join(RAW, 'explosion_far.npz'))[k].astype(np.float64) for k in np.load(os.path.join(RAW, 'explosion_far.npz')).files]
    S = [np.load(os.path.join(RAW, 'shot_far.npz'))[k].astype(np.float64) for k in np.load(os.path.join(RAW, 'shot_far.npz')).files]
    for k in range(13):
        s = shift(Z[int(r.integers(len(Z)))], r.uniform(-5, 1))
        p = r.uniform(-.8, .8)
        g = r.uniform(.25, 1) ** 1.3
        at = P * (k + r.random()) / 13
        for c in (0, 1):
            cadd(y[:, c], lp(s, 900 - 350 * p * (1 - 2 * c), 1), at + .0006 * p * (2 * c - 1) + .0006, g * np.sqrt(.5 * (1 + (2 * c - 1) * p)))
    for k in range(9):  # 기관총 점사가 멀리서
        m = int(r.integers(3, 11))
        gap = r.choice([.125, .07, .135])
        at = P * (k + r.random()) / 9
        p = r.uniform(-.9, .9)
        g = r.uniform(.10, .30)
        s = shift(S[int(r.integers(len(S)))], r.uniform(-2, 3))[:secs(.9)]
        for j in range(m):
            for c in (0, 1):
                cadd(y[:, c], s, at + j * gap * r.uniform(.96, 1.04), g * r.uniform(.7, 1) * np.sqrt(.5 * (1 + (2 * c - 1) * p)))
    for k in range(16):
        s = shift(S[int(r.integers(len(S)))], r.uniform(-3, 4))
        p = r.uniform(-1, 1)
        for c in (0, 1):
            cadd(y[:, c], s, P * r.random(), .22 * r.uniform(.3, 1) * np.sqrt(.5 * (1 + (2 * c - 1) * p)))
    air = two(lambda c: cnoise(n, np.random.default_rng(800 + c), lambda f: bandshape(35, 210, 1)(f) * f ** -.5) * np.clip(1 + .4 * cslow(n, np.random.default_rng(810 + c), .6), .2, 2))
    y = y / np.std(y) + air * .28
    return np.tanh(y / 5) * 5


@snd('city', 1, lv=-25, phone=-4, pack='amb_city', loop=True, st=True)
def city(i, r):  # 비어 버린 도시: 바람, 함석 덜컹임, 먼 포성, 무너지는 돌
    P = 18.0
    n = secs(P)
    g = np.clip(1 + .4 * cslow(n, r, .5), .2, 2.2)
    y = two(lambda c: norm(cswbp(cnoise(n, np.random.default_rng(900 + c), lambda f: f ** -.5), 230 * (1 + .4 * cslow(n, np.random.default_rng(905 + c), .4)).clip(.4, 2.2), 1.9)) * g)
    y = y / np.std(y) * .55
    y += two(lambda c: cnoise(n, np.random.default_rng(920 + c), bandshape(900, 4200, 1)) * np.exp(.6 * cslow(n, np.random.default_rng(925 + c), .5))) * .05      # 골목을 훑는 바람
    Z = [np.load(os.path.join(RAW, 'explosion_far.npz'))[k].astype(np.float64) for k in np.load(os.path.join(RAW, 'explosion_far.npz')).files]

    def put(s, at, g, p):
        for c in (0, 1):
            cadd(y[:, c], s, at, g * np.sqrt(.5 * (1 + (2 * c - 1) * p)))
    for k in range(4):                                            # 먼 포성
        put(lp(Z[k], 900, 1), P * (k + r.random() * .8) / 4, r.uniform(2.2, 4.2), r.uniform(-.7, .7))
    for k in range(6):                                            # 함석지붕이 덜컹인다
        s = norm(rec('gse:impact-sounds/impactTin_medium_00%d' % (k % 5)))
        a = P * (k + r.random() * .7) / 6
        q = r.uniform(-.9, .9)
        g0 = r.uniform(1.4, 2.8)
        for j, (dt, gg) in enumerate(((0, 1), (.21, .55), (.38, .7), (.47, .3))[:int(r.integers(2, 5))]):
            put(lp(shift(s, -4 - j % 2), 3000, 1), a + dt, g0 * gg, q)
    for k in range(4):                                            # 벽돌이 흘러내린다
        put(norm(debris(1.6, r, 22, 500, 4200, .02, .5, 1.0)), P * (k + r.random() * .7) / 4 + 1, r.uniform(1.4, 2.6), r.uniform(-.8, .8))
    for k in range(3):                                            # 문짝이 삐걱인다
        put(lp(norm(rec('gse:rpg-audio/creak%d' % (k + 1))), 3000, 1), P * (k + .4 + r.random() * .3) / 3, 1.9, r.uniform(-.7, .7))
    for k in range(2):                                            # 까마귀
        for j in range(3 - k):
            m = secs(.26)
            t = np.arange(m) / SR
            f = 760 * (1 + .10 * np.sin(np.pi * t / .26)) * r.uniform(.96, 1.04)
            v = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + white(m, r) * .22
            v = (bp(v, 900, 1500, 1) + .8 * bp(v, 1900, 2900, 1)) * np.sin(np.pi * np.clip(t / .26, 0, 1)) ** .6 * (1 + .5 * np.sign(np.sin(2 * np.pi * 62 * t)))
            put(norm(v), [4.1, 12.7][k] + .42 * j, [1.1, .7][k], [-.6, .75][k])
    return y + cconv(y, hall_ir(1.8, .03, 91, .4)) * .22


@snd('village', 1, lv=-26, pack='amb_village', loop=True, st=True)
def village(i, r):  # 마을의 한낮: 새, 바람에 흔들리는 나뭇잎, 먼 닭, 개울, 장작 패는 소리
    P = 18.0
    n = secs(P)
    y = recloop('gse:opengameart/forest-1', P, r, 350, 14000) * .65
    y += two(lambda c: cnoise(n, np.random.default_rng(950 + c), lambda f: bandshape(120, 900, 1)(f) * f ** -.35) * np.clip(1 + .4 * cslow(n, np.random.default_rng(955 + c), .5), .2, 2)) * .22
    y += recloop('gse:opengameart/water_flow-3', P, r, 500, 9000, 1.2) * .10

    def put(s, at, g, p):
        for c in (0, 1):
            cadd(y[:, c], s, at, g * np.sqrt(.5 * (1 + (2 * c - 1) * p)))
    put(lp(norm(rec('gse:freesound/rooster-4')), 2600, 1), 5.2, 2.4, -.6)
    for k in range(5):
        put(lp(norm(trim(rec('gse:opengameart/wood_chop-%d' % (k + 1)))), 2200, 1), 9.5 + 1.25 * k, 1.7, .65)
    put(norm(rec('gse:opengameart/bird-5')), 1.0, 1.1, .5)
    put(norm(rec('gse:opengameart/bird-3')), 13.6, 1.1, -.4)
    return y + cconv(y, hall_ir(1.2, .02, 96, .5)) * .12


if __name__ == '__main__':
    main()
