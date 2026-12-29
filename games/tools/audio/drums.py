# 타악기. 우리 악기(북·대북·장구·꽹과리·징·박)는 막과 쇠의 진동 비율로 합성하고 실제 손북·큰북 녹음(CC0)의 첫소리를 섞는다.
# 이름마다 세기 3층 x 변주 3~4개. 값은 (n,2) 스테레오, 가장 센 소리의 50ms 음량을 REF(-20) 로 맞춘다.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
from band import cached, tiny, vsco, sf, _peak50, REF, NPM, herm

MEMB = [1, 1.594, 2.136, 2.296, 2.653, 2.918, 3.156, 3.501, 3.6, 4.06, 4.6, 5.13]        # 둥근 막의 진동 비율


def src(path, rate=1.):
    p = NPM + '/sonic/package/samples/' + path + '.flac'
    x = decode(p, SR, 1)[:, 0]
    x = hp(x, 35, 2)
    a = np.abs(x)
    i = max(0, int(np.argmax(a > a.max() * .04)) - 20)
    x = x[i:]
    x = x / a.max()
    if rate != 1.:
        n = int((len(x) - 4) / rate)
        x = herm(x[:, None].astype(np.float32), np.arange(n) * rate)[:, 0]
    return x.astype(np.float64)


def skin(f, r, d, dec=.5, drop=.12, dropt=.05, hard=.7, modes=12, detune=.01, slope=.7, noise=.8, nlo=250, nhi=5000, nd=.016, spread=1.):
    """막 울림: 모드마다 감쇠가 다르고, 세게 칠수록 음이 살짝 높았다가 내려온다. noise 는 채가 가죽을 때리는 소리"""
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    fm = 1 + drop * hard * np.exp(-t / dropt)
    ph = 2 * np.pi * np.cumsum(fm) / SR
    for k, m in enumerate(MEMB[:modes]):
        g = (hard ** (.3 * k)) / (1 + k * .45 * slope) * r.uniform(.75, 1.2)
        tau = dec / (1 + .85 * (m - 1)) / 3
        y += g * np.sin(ph * f * m * (1 + r.normal(0, detune)) + r.uniform(-.4, .4)) * np.exp(-t / tau)
    y /= np.abs(y).max() + 1e-9
    nz = bp(r.standard_normal(n), nlo, nhi, 1) * np.exp(-t / nd)
    nb = bp(r.standard_normal(n), max(60, f * 1.5), f * 9, 1) * np.exp(-t / (nd * 3))     # 통이 웅 하고 받는 소리
    y = y + nz / (np.abs(nz).max() + 1e-9) * noise * (.35 + .65 * hard) + nb / (np.abs(nb).max() + 1e-9) * noise * .55
    y *= np.clip(t / .0008, 0, 1)
    return fade(y, 0, d * .4)


def click(r, d=.012, lo=900, hi=7000):
    n = secs(d * 5)
    t = np.arange(n) / SR
    z = bp(r.standard_normal(n), lo, hi, 2) * np.exp(-t / (d * .4))
    return z / np.abs(z).max()


def mixat(parts):
    n = max(len(x) + secs(at) for x, at, g in parts)
    y = np.zeros(n)
    for x, at, g in parts:
        add(y, x, at, g)
    return y


def wide(y, r, w=.18):
    return stereo(y, w, int(r.integers(1, 9999)), .009)


def norm(y):
    return y * db(REF - _peak50(y))


V3 = (.35, .65, 1.)                                      # 세기 층: 여림·보통·셈


def three(fn, n=3):
    """fn(hard, r, i) -> 모노/스테레오. 층마다 n 변주"""
    out = []
    for li, h in enumerate(V3):
        L = []
        for i in range(n):
            y = fn(h, rs(1000 * (li + 1) + i * 37 + 5), i)
            if y.ndim == 1:
                y = wide(y, rs(77 + i + li * 9))
            L.append(fade(norm(y), .0003, min(.15, len(y) / SR * .25)).astype(np.float32))
        out.append(L)
    return out


@cached
def buk():
    """소리북·풍물북: 가죽 울림이 또렷한 중간 북"""
    real = [src('drum_tom_lo_hard', .92), src('drum_tom_lo_hard', .86)]

    def f(h, r, i):
        y = skin(98 * r.uniform(.98, 1.02), r, 1.0, dec=.55, drop=.22, hard=h, noise=1.0, nlo=300, nhi=4500, nd=.013)
        a = real[i % 2] * expd(len(real[i % 2]), .1)
        return lp(mixat([(y, 0, 1), (a, 0, .55), (click(r, .009, 700, 6000), 0, .55 * h)]), 1800 + 10000 * h, 1)
    return three(f, 4)


@cached
def daebuk():
    """대북: 가슴을 치는 큰북"""
    real = [src('drum_bass_hard', .8), src('perc_impact2', .7)]
    bd = [z.x.mean(1) for z in vsco('bdrum')]

    def f(h, r, i):
        y = skin(58 * r.uniform(.98, 1.02), r, 2.4, dec=1.2, drop=.3, dropt=.06, hard=h, noise=1.1, nlo=160, nhi=3000, nd=.022)
        b = bd[1 + i % 2] if h > .8 else bd[0 if h > .5 else 3]
        a = real[0] * expd(len(real[0]), .2)
        return lp(mixat([(y, 0, 1), (b / np.abs(b).max(), 0, .7), (a, .002, .45), (click(r, .014, 400, 4500), 0, .7 * h)]), 900 + 8000 * h ** 1.3, 1)
    return three(f, 4)


@cached
def bukens():
    """북 여럿이 함께: 여러 사람이 조금씩 어긋나게 친다"""
    def f(h, r, i):
        n = secs(2.2)
        y = np.zeros((n, 2))
        for k in range(8):
            q = skin(r.choice([62, 68, 76, 90, 104]) * r.uniform(.97, 1.03), r, 1.8, dec=.8, drop=.26, hard=h * r.uniform(.85, 1.05), noise=1.05, nlo=220, nhi=4200, nd=.017)
            c = click(r, .011, 700, 6500) * .5 * h
            at, p = max(0, r.normal(.010, .006)), r.uniform(-.85, .85)
            g = r.uniform(.6, 1)
            add(y, panst(q, p), at, g)
            add(y, panst(c, p), at, g)
        return lp(y, 1100 + 9500 * h ** 1.3, 1)
    return three(f, 4)


@cached
def rim():
    """북 테두리: 딱"""
    def f(h, r, i):
        n = secs(.35)
        t = np.arange(n) / SR
        y = np.zeros(n)
        for m, g, d in ((640, 1, .03), (1130, .8, .022), (1720, .7, .016), (2650, .5, .011), (3900, .35, .008)):
            y += g * np.sin(2 * np.pi * m * r.uniform(.96, 1.04) * t) * np.exp(-t / (d * (1 + h * .3)))
        return mixat([(y, 0, 1), (click(r, .006, 1500, 9000), 0, .9 * h), (skin(180, r, .3, dec=.12, hard=h, noise=.5), 0, .3)])
    return three(f, 4)


@cached
def gung():
    """장구 궁편: 낮고 둥근 '덩·궁'"""
    ghe = [src('tabla_ghe1', .8), src('tabla_ghe5', .78), src('tabla_ghe3', .82)]

    def f(h, r, i):
        y = skin(116 * r.uniform(.98, 1.02), r, .8, dec=.45, drop=-.1, dropt=.09, hard=h, modes=8, noise=.7, nlo=200, nhi=2600, nd=.012)
        a = ghe[i % 3]
        return lp(mixat([(y, 0, 1), (a, 0, .6), (click(r, .008, 500, 3500), 0, .3 * h)]), 1300 + 6000 * h, 1)
    return three(f, 3)


@cached
def chae():
    """장구 채편: 대나무 채로 치는 '덕·따'"""
    na = [src('tabla_tas1', .82), src('tabla_na', .8), src('tabla_tas3', .85)]

    def f(h, r, i):
        y = skin(352 * r.uniform(.985, 1.015), r, .42, dec=.15, drop=.06, dropt=.02, hard=h, modes=12, noise=1.2, nlo=1200, nhi=9000, nd=.009, slope=.3)
        return hp(mixat([(y, 0, 1), (na[i % 3] * expd(len(na[i % 3]), .05), 0, .5), (click(r, .006, 2500, 12000), 0, 1.2 * h)]), 180, 1)
    return three(f, 4)


@cached
def giduk():
    """채편 겹침 '기덕'"""
    C = chae()

    def f(h, r, i):
        l = V3.index(h)
        a, b = C[max(0, l - 1)][i % 4].mean(1), C[l][(i + 1) % 4].mean(1)
        return mixat([(a, 0, .5), (b, .058, 1)])
    return three(f, 3)


KK = [1, 1.51, 1.94, 2.32, 2.71, 3.18, 3.62, 4.21, 4.78, 5.52, 6.3, 7.4, 8.7, 10.1, 11.9]


def gongs(f, r, d, dec, h, drop=.02, dropt=.06, modes=KK, slope=.35, rise=.0, spread=.006, top=0., bloom=0.):
    """쇠 울림. top>0 이면 4kHz 언저리 배음이 가장 세다, bloom 은 높은 배음이 늦게 피는 시간"""
    n = secs(d)
    t = np.arange(n) / SR
    fm = 1 + drop * np.exp(-t / dropt) * h + rise * (1 - np.exp(-t / .5))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    y = np.zeros((n, 2))
    for k, m in enumerate(modes):
        if f * m > 15000:
            break
        for s in (0, 1):
            g = h ** (.25 * k) / (1 + k * slope) * r.uniform(.5, 1.3) * (1 + top * np.exp(-(np.log2(f * m / 3600) / .8) ** 2))
            tau = dec / (1 + .16 * k) / 2.3
            q = np.sin(ph * f * m * (1 + r.normal(0, spread)) + r.uniform(0, 6)) * np.exp(-t / tau) * (1 - np.exp(-t / (.0008 + bloom * k)))
            y += panst(q * g, (s * 2 - 1) * r.uniform(.1, .5))
    return y


@cached
def kkwaeng():
    """꽹과리: 날카롭게 '갱'"""
    def f(h, r, i):
        y = gongs(620 * r.uniform(.99, 1.01), r, 1.3, .85, h, drop=.055, dropt=.045, slope=.1, top=2.6)
        c = click(r, .006, 2500, 12000)
        return mix2(y, c, .7 * h)
    return three(f, 4)


@cached
def kkmute():
    """꽹과리 막음: '깽'"""
    def f(h, r, i):
        y = gongs(640 * r.uniform(.99, 1.01), r, .22, .12, h, drop=.05, dropt=.03, slope=.1, top=2.6)
        return mix2(y, click(r, .005, 2500, 12000), .8 * h)
    return three(f, 4)


def mix2(y, c, g):
    y = y / np.abs(y).max()
    y[:len(c)] += c[:, None] * g
    return y


@cached
def jing():
    """징: 솜방망이로 쳐서 크게 번지는 울음"""
    def f(h, r, i):
        d = 6.5
        n = secs(d)
        t = np.arange(n) / SR
        M = [1, 1.02, 1.49, 2.01, 2.52, 2.98, 3.61, 4.2, 4.95, 5.8, 6.9, 8.1]
        y = gongs(176 * r.uniform(.995, 1.005), r, d, 4.6, h, drop=-.018, dropt=.25, modes=M, slope=.16, rise=.004, spread=.003, bloom=.02)
        bloom = .45 + .55 * (1 - np.exp(-t / (.09 + .05 * h)))
        w = 1 + .22 * np.sin(2 * np.pi * 2.3 * t + 1) * np.exp(-t / 3)
        y *= (bloom * w)[:, None]
        k = skin(88, r, .4, dec=.3, hard=h, noise=.4, nhi=1400)
        y = y / np.abs(y).max()
        y[:len(k)] += k[:, None] * .3
        return y
    return three(f, 2)


@cached
def bak():
    """박: 나뭇조각 여섯 장을 펼쳤다 모아 치는 '착'"""
    def f(h, r, i):
        L = []
        for k in range(6):
            n = secs(.12)
            t = np.arange(n) / SR
            q = sum(np.sin(2 * np.pi * m * r.uniform(.94, 1.06) * t) * np.exp(-t / d) for m, d in ((1250, .012), (2100, .009), (3300, .006)))
            L.append((q + click(r, .004, 1500, 10000)[:n] if len(click(r, .004)) >= n else q, .0035 * k * r.uniform(.6, 1.3), .35 + .13 * k))
        return mixat(L)
    return three(f, 3)


@cached
def boom():
    """땅울림: 낮은 가락이 내려앉는 큰 한 방(영화 북)"""
    bd = [z.x.mean(1) for z in vsco('bdrum')]
    cb = src('misc_cineboom')

    def f(h, r, i):
        n = secs(3.4)
        t = np.arange(n) / SR
        fr = 34 + 34 * np.exp(-t / .11)
        s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .75) * np.clip(t / .003, 0, 1)
        q = skin(64, r, 2.6, dec=1.5, drop=.3, hard=h, noise=1.2, nlo=150, nhi=2600, nd=.03)
        b = bd[1 + i % 2]
        z = lp(cb[:secs(3)] * expd(len(cb[:secs(3)]), .9), 900, 1)
        y = mixat([(s, 0, .8), (q / np.abs(q).max(), .0, .8), (b / np.abs(b).max(), 0, .9), (z / np.abs(z).max(), 0, .4)])
        return sat(y / np.abs(y).max(), 1.3)
    return three(f, 3)


@cached
def snare():
    """군악 작은북"""
    S = [z.x.mean(1) for z in tiny('snare')] + [src('drum_snare_hard'), src('drum_snare_soft')]

    def f(h, r, i):
        a = S[i % 2]
        b = S[2] if h > .5 else S[3]
        b = b * expd(len(b), .09)
        y = mixat([(shelf(a / np.abs(a).max(), 1800, 5), 0, 1), (b / np.abs(b).max(), 0, .4), (skin(190, r, .3, dec=.12, hard=h, noise=.3), 0, .15)])
        return lp(hp(y, 130, 1), 2500 + 9500 * h, 1)
    return three(f, 4)


@cached
def crash():
    Z = [z.x for z in tiny('cymbal') if 'crash' in z.name]
    big = src('drum_cymbal_hard')

    def f(h, r, i):
        a = Z[i % 2][:, 0].astype(float)
        y = mixat([(a / np.abs(a).max(), 0, 1), (big / np.abs(big).max(), .003, .4 * h)])
        return lp(y, 3000 + 12000 * h, 1)
    return three(f, 2)


@cached
def swell():
    Z = [z.x[:, 0].astype(float) for z in tiny('cymbal') if 'swell' in z.name]
    return [[norm(wide(Z[0], rs(5), .3)).astype(np.float32)]] * 3


@cached
def metal():
    """쇠를 내리치는 소리(포탄 껍데기·쇠기둥): 낮은 쇳소리"""
    M = [1, 1.35, 1.83, 2.41, 3.03, 3.77, 4.52, 5.6, 6.9, 8.3]

    def f(h, r, i):
        y = gongs(330 * r.uniform(.97, 1.03), r, 1.4, .6, h, drop=.01, modes=M, slope=.03, spread=.012, top=1.8)
        y = mix2(y, click(r, .008, 1200, 9000), .8 * h)
        y += pad(skin(120, r, .5, dec=.2, hard=h, noise=.6), len(y))[:, None] * .4
        return y
    return three(f, 3)


@cached
def jong():
    """범종: 나무 당목이 부드럽게 닿고, 레(146.8Hz) 울음이 맥놀이로 느리게 숨쉰다"""
    M = [(1, 1., 9.5, .42), (1.0, .8, 9.0, -.31), (2.003, .16, 6, .7), (2.998, .5, 6.2, .9), (3.003, .42, 5.8, -.6), (4.07, .2, 3.6, 1.3), (5.41, .22, 2.6, 1.9), (6.72, .13, 1.9, 2.7), (8.3, .10, 1.3, 3.1), (10.2, .07, .9, 4), (12.6, .05, .6, 5)]

    def f(h, r, i):
        d = 9.5
        n = secs(d)
        t = np.arange(n) / SR
        y = np.zeros((n, 2))
        for k, (m, g, T, bt) in enumerate(M):
            a = g * h ** (.18 * k)
            q = np.sin(2 * np.pi * (146.83 * m + bt * .5) * t + r.uniform(0, 6.28)) * np.exp(-6.91 * t / T) * (1 - np.exp(-t / (.004 + .012 / (1 + k))))
            y += panst(q * a, r.uniform(-.35, .35))
        c = np.zeros(n)
        add(c, skin(118, r, .5, dec=.25, hard=h, noise=.5, nlo=150, nhi=1500, nd=.02), 0, .35)
        return y / np.abs(y).max() + c[:, None] * .5
    return three(f, 2)


@cached
def timp():
    """팀파니(음 높이 있음): tiny-orchestra 의 실제 표본"""
    return tiny('timpani')


ALL = dict(buk=buk, daebuk=daebuk, bukens=bukens, rim=rim, gung=gung, chae=chae, giduk=giduk, kk=kkwaeng, kkm=kkmute, jing=jing, bak=bak, boom=boom, snare=snare, crash=crash, swell=swell, metal=metal, jong=jong)

if __name__ == '__main__':
    import drums
    items = []
    for k, f in drums.ALL.items():
        L = getattr(drums, f.__name__)()
        x = L[2][0]
        print('%-8s layers %s dur %.2f  centroid soft %5.0f hard %5.0f  peak %.1f' % (k, [len(v) for v in L], len(x) / SR, centroid(L[0][0]), centroid(x), todb(np.abs(x).max())))
        items.append((k + ' f', x))
    sheet(items, ART + '/chk/drums.png', cols=4, w=380, h=150)
