# 3번 게임: 검, 먹, 불·얼음·천둥·바람. 큰 북과 북 굴림
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *


def fin(y, d=None, a=.0005, b=None):
    d = d or len(y) / SR
    y = pad(y, secs(d))
    return fade(norm(y), a, b or d * .3)


def swish(d, r, c, w0, lo, hi, bw=1.2, low=0.0):
    """칼이 공기를 가른다: 가운데(c)에서 가장 빠르고 밝다. 앞은 짧고 뒤는 길다"""
    n = secs(d)
    t = np.arange(n) / SR
    s = np.where(t < c, w0 * .55, w0)
    e = np.exp(-np.abs((t - c) / s) ** 1.7)
    f = lo + (hi - lo) * np.exp(-np.abs((t - c) / (s * 1.1)) ** 1.5)
    z = norm(swbp(white(n, r), f, bw, 512)) * e
    z2 = norm(swbp(white(n, r), f * 2.7, .8, 512)) * e ** 1.6 * .35
    y = z + z2
    if low:
        y += norm(swbp(white(n, r), f * .28, 1.4, 1024)) * e * low
    return y


BLADE = (1, 1.39, 1.92, 2.51, 3.27, 4.15, 5.4)


@snd('sword_slash', 6, lv=-15.5, pack='blade', max=6, gap=.035, jit=.10)
def sword_slash(i, r):
    d = .46
    c = [.055, .06, .05, .07, .055, .065][i]
    y = swish(d, r, c, [.055, .065, .048, .075, .06, .05][i], [700, 600, 900, 520, 760, 680][i], [3600, 3000, 4700, 2600, 3900, 5200][i], 1.25, .35)
    y = norm(y)
    m = metal(d, [2050, 1820, 2420, 1650, 2230, 2640][i], BLADE, .36, r, bright=1.4) * (1 - np.exp(-np.arange(secs(d)) / SR / .008))
    z = np.zeros(secs(d))
    add(z, norm(m), c * .7, .20)
    y = y + z
    x = norm(trim(rec('gse:rpg-audio/knifeSlice%s' % ['', '2'][i % 2])))
    add(y, shift(x, [-1, 1, 2, -3, 0, 3][i]), .01, .28)
    w = conv(y, field_ir(.5, 200 + i, slaps=3, dark=3600, tail=.13))[:secs(d)]
    return fin(y + norm(w) * .14, d, .002, .22)


@snd('sword_heavy', 4, lv=-11.5, pack='blade', max=4, gap=.06, jit=.07)
def sword_heavy(i, r):  # 온 힘을 실은 한 칼: 낮은 바람과 땅을 치는 무게
    d = 1.0
    c = [.10, .12, .09, .11][i]
    y = norm(swish(d, r, c, .11, [260, 220, 300, 240][i], [2100, 1700, 2600, 1900][i], 1.7, .9))
    n = secs(d)
    y += pad(np.concatenate([np.zeros(secs(c)), thump(.6, 125, 46, .11, .04)]), n) * .6
    add(y, shift(shots()[(3 + 4 * i) % 18][1], -8), c, .5)
    z = swlp(colored(n, r, -.6), 260 + 3800 * np.exp(-np.maximum(np.arange(n) / SR - c, 0) / .07), 1) * np.where(np.arange(n) / SR < c, 0, np.exp(-(np.arange(n) / SR - c) / .16))
    y += norm(z) * .6
    m = metal(d, [1180, 1040, 1320, 1110][i], BLADE, .75, r, bright=1.3)
    z = np.zeros(n)
    add(z, norm(m), c, .30)
    y += z
    add(y, norm(trim(rec('gse:impact-sounds/impactPlate_heavy_00%d' % i))), c, .34)
    y = sat(norm(y), 1.9)
    w = conv(y, field_ir(.9, 210 + i, slaps=5, dark=2200, tail=.25))[:n]
    return fin(y + norm(w) * .2, d, .003, .5)


@snd('sword_ring', 4, lv=-18, pack='blade', max=4, gap=.05, jit=.05)
def sword_ring(i, r):  # 칼날끼리 부딪혀 운다: 날이 긁히는 '챙' 뒤에 겹겹의 쇠 울음
    d = 1.35
    n = secs(d)
    t = np.arange(n) / SR
    f0 = [1180, 1390, 1020, 1270][i]
    y = np.zeros(n)
    for k, q in enumerate((1, 1.58, 2.04, 2.72, 3.31, 3.98, 4.86, 5.77, 6.9, 8.3, 9.9)):
        f = f0 * q * r.uniform(.985, 1.015)
        if f < 17000:
            T = r.uniform(.55, 1.25) * (3000 / f) ** .35
            g = r.uniform(.4, 1) * (1 + 1.6 * np.exp(-(np.log2(f / 4200) / .7) ** 2)) * (.45 if k == 0 else 1)
            for s_ in (0, 1):
                y += g * np.sin(2 * np.pi * f * (1 + s_ * r.uniform(.0012, .004)) * t + r.uniform(0, 6.28)) * np.exp(-6.91 * t / T)
    y = norm(y)
    m = secs(.09)
    q = np.arange(m) / SR
    add(y, norm(swbp(white(m, r), 3200 + 5200 * q / .09, .7, 256)) * np.exp(-q / .03) * np.clip(q / .002, 0, 1), 0, .85)         # 날이 미끄러지며 긁힌다
    add(y, norm(trim(rec('gse:impact-sounds/impactMetal_medium_00%d' % i))), 0, .6)
    add(y, click(r, .012, 3000, 15000, .0014), 0, .9)
    return fin(y, d, .0002, .6)


@snd('ink_burst', 6, lv=-16, pack='elem', max=6, gap=.04, jit=.12)
def ink_burst(i, r):  # 적이 먹으로 흩어진다: 부드러운 바람, 한지가 찢기고 먹물이 튄다
    d = .72
    n = secs(d)
    t = np.arange(n) / SR
    c = .05
    f = 260 + [1300, 1000, 1700, 1150, 1500, 900][i] * np.exp(-np.maximum(t - c, 0) / .12)
    y = norm(swbp(colored(n, r, -.4), f, 2.4, 512)) * (1 - np.exp(-t / .012)) * np.exp(-t / .16)
    y += pad(thump(.3, 140, 58, .07, .03), n) * .55
    p = norm(trim(rec('gse:opengameart/paper-%d' % (i % 5 + 1))))[:secs(.4)]
    add(y, shift(p, [-3, -5, -2, -6, -4, -1][i]), .005, .34)
    for k in range(14):  # 먹 방울
        q = .06 + .42 * r.random() ** 1.3
        m = secs(.035)
        f = r.uniform(420, 1500)
        add(y, np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.arange(m) / m)) / SR) * expd(m, .009), q, .16 * r.uniform(.3, 1))
    return fin(y, d, .002, .35)


@snd('fire_burst', 4, lv=-10.5, pack='elem', max=4, gap=.05, jit=.08)
def fire_burst(i, r):
    d = 1.6
    n = secs(d)
    t = np.arange(n) / SR
    z = colored(n, r, -.6)
    f = 200 + [3400, 2800, 4200, 3100][i] * np.exp(-t / .13) + 700 * np.exp(-((t - .30) / .18) ** 2)
    y = norm(swlp(z, f * 1.4, 1)) * (1 - np.exp(-t / .006)) * (np.exp(-t / .2) * .8 + .5 * np.exp(-t / .5)) * np.clip(1 + .75 * norm(lp(white(n, r), 22)), .1, 3)
    y += pad(thump(.7, 105, 38, .16, .05), n) * .8
    y = sat(norm(y), 2.6)
    cr = np.zeros(n)  # 타닥타닥
    for k in range(46):
        q = .08 + 1.3 * r.random() ** 1.2
        add(cr, click(r, r.uniform(.003, .012), 1200, 9000, r.uniform(.0006, .003)), q, r.uniform(.15, 1) * np.exp(-q / .7))
    y += cr * .3
    return fin(y, d, .0008, .7)


@snd('ice_burst', 4, lv=-12, pack='elem', max=4, gap=.05, jit=.08)
def ice_burst(i, r):  # 얼음 창이 솟고 깨진다: 맑은 유리 배음, 갈라지는 소리
    d = 1.5
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    x = norm(trim(rec('gse:opengameart/ice-%d' % (i + 1))))[:secs(1.3)]
    add(y, fade(x, 0, len(x) / SR * .4), 0, .8)
    add(y, norm(trim(rec('gse:impact-sounds/impactGlass_heavy_00%d' % i))), 0, .55)
    for k in range(34):
        q = .02 + 1.0 * r.random() ** 1.6
        f = np.exp(r.uniform(np.log(1900), np.log(8200)))
        add(y, metal(.4, f, (1, 1.51, 2.33), r.uniform(.08, .32), r), q, .10 * r.uniform(.3, 1) * np.exp(-q / .55))
    y += pad(thump(.35, 150, 60, .07, .03), n) * .65
    sh = norm(swbp(white(n, r), 9000 * np.exp(-t / .5) + 2500, 1.2, 512)) * np.exp(-t / .3) * (1 - np.exp(-t / .01))
    y += sh * .22
    return fin(sat(norm(y), 1.5), d, .0005, .7)


@snd('thunder_burst', 4, lv=-9, pack='elem', max=4, gap=.06, jit=.07)
def thunder_burst(i, r):  # 벼락: 찢어지는 전기 소리 뒤에 하늘이 구른다
    d = 2.3
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    k = 0.0
    while k < .26:  # 가지치는 번개
        m = secs(r.uniform(.002, .02))
        add(y, hp(white(m, r), 900) * expd(m, m / SR * .4), k, r.uniform(.3, 1) * np.exp(-k / .12))
        k += r.exponential(.0075)
    y = norm(y)
    add(y, shift(shots()[int(r.integers(18))][1], -6), 0, 1.0)
    z = swlp(brown(n, r) * .4 + colored(n, r, -.8) * .6, 120 + 2600 * np.exp(-t / .22), 1)
    y += norm(z) * (1 - np.exp(-t / .02)) * np.exp(-t / .62) * np.clip(1 + .9 * norm(lp(white(n, r), 9)), .08, 3.2) * .9
    z = np.zeros(n)                                               # 공기를 찢는 '짜자작'
    for k in range(26):
        q = .02 + .55 * r.random() ** 1.7
        m = secs(r.uniform(.004, .03))
        add(z, bp(white(m, r), 700, 6500, 1) * expd(m, m / SR * .3), q, r.uniform(.2, 1) * np.exp(-q / .22))
    y += norm(z) * .8
    y += pad(thump(1.0, 92, 36, .24, .08), n) * .5
    return fin(sat(norm(y), 2.8), d, .0002, 1.1)


@snd('wind_burst', 4, lv=-12.5, pack='elem', max=4, gap=.06, jit=.08)
def wind_burst(i, r):  # 회오리: 감겨 올라가는 바람
    d = 1.5
    n = secs(d)
    t = np.arange(n) / SR
    sp = 5 + i
    wob = np.sin(2 * np.pi * (sp * t + 2.2 * t * t))
    f = 330 + 900 * np.sin(np.pi * np.clip(t / .8, 0, 1)) ** 2 * (1 + .3 * wob)
    z = norm(swbp(colored(n, r, -.3), f, 1.6)) * (1 + .4 * wob)
    z2 = norm(swbp(white(n, r), f * 2.9, .7)) * .28 * (1 - .4 * wob)
    env = (1 - np.exp(-t / .09)) * np.exp(-np.maximum(t - .35, 0) / .30)
    y = (z + z2) * env
    y += norm(lp(brown(n, r), 160)) * env * .4
    return fin(sat(norm(y), 1.4), d, .006, .6)


@snd('ult_charge', 2, lv=-14, pack='elem', max=1, gap=.3, jit=.0)
def ult_charge(i, r):  # 궁극기 준비: 숨을 모으듯 커지는 북과 바람(끝에서 끊기고 곧 ult_strike 가 온다)
    d = [1.6, 1.1][i]
    n = secs(d)
    t = np.arange(n) / SR
    u = t / d
    y = norm(swbp(white(n, r), 200 + 2600 * u ** 2.2, 1.6)) * u ** 2
    y += norm(lp(brown(n, r), 140)) * u ** 1.6 * .6
    k = 0.0
    g = .24
    while k < d - .08:
        add(y, thump(.2, 130, 64, .05, .02), k, .15 + .55 * (k / d) ** 1.5)
        k += g
        g = max(.055, g * .87)
    return fin(sat(norm(y), 1.5), d, .02, .012)


@snd('ult_strike', 2, lv=-7, pack='elem', max=1, gap=.3, jit=.0)
def ult_strike(i, r):  # 무명검: 세상이 멈춘 뒤 떨어지는 한 획
    d = 2.6
    n = secs(d)
    t = np.arange(n) / SR
    y = norm(swish(d, r, .10, .10, 240, 3200, 1.8, .9)) * .8
    add(y, thump(1.4, 118, 34, .30, .06), .09, .85)
    add(y, norm(trim(rec('gse:impact-sounds/impactPlate_heavy_00%d' % (i + 1)))), .09, .6)
    add(y, clack(r, .2, (520, 980, 1700, 2900, 4600), tau=.012, tone=.12), .09, .6)
    m = metal(d, 620 + 90 * i, (1, 1.41, 1.93, 2.6, 3.4, 4.6, 6.1), 2.0, r, bright=1.6)
    add(y, norm(m), .09, .42)
    add(y, shift(shots()[3][1], -10), .09, .9)
    z = swlp(colored(n, r, -.8), 150 + 5200 * np.exp(-np.maximum(t - .09, 0) / .14), 1) * np.where(t < .09, 0, np.exp(-(t - .09) / .55))
    y += norm(z) * 1.0
    y = sat(norm(y), 2.4)
    w = conv(y, field_ir(2.2, 220 + i, slaps=9, dark=1600, tail=.6, spread=.5))[:n]
    return fin(y + norm(w) * .28, d, .003, 1.2)


# ------------------------------------------------ 북(음악에 쓰는 북과 같은 악기: drums.py)
def drum(kind, layer, i):
    import drums
    L = drums.ALL[kind]()[layer]
    return norm(L[i % len(L)].mean(1))


@snd('drum_hit', 5, lv=-11.5, pack='bells', max=4, gap=.05, jit=.03)
def drum_hit(i, r):  # 큰북 한 번: 진군과 결의
    d = 1.7
    y = pad(drum('daebuk', 2 if i != 3 else 1, i), secs(d))
    add(y, shift(drum('buk', 2, i), -3)[:secs(d)], .0, .45)
    w = conv(y, field_ir(1.4, 230 + i, slaps=5, dark=2000, tail=.4))[:secs(d)]
    return fin(sat(norm(y + norm(w) * .22), 1.5), d, .0003, .9)


@snd('drum_roll', 2, lv=-13.5, pack='bells', max=1, gap=.3, jit=.0)
def drum_roll(i, r):  # 북을 몰아친다: 점점 빠르고 세게, 마지막 한 방
    d = [2.4, 1.7][i]
    y = np.zeros(secs(d + 1.4))
    t, g, k = 0.0, .17, 0
    while t < d - .02:
        u = t / d
        add(y, drum('buk', 0 if u < .3 else 1 if u < .7 else 2, k)[:secs(.8)], t, (.2 + .6 * u ** 1.6) * r.uniform(.85, 1))
        if k % 4 == 0:
            add(y, drum('daebuk', 1, k)[:secs(1.2)], t, .14 + .3 * u)
        t += g * r.uniform(.96, 1.04)
        g = max(.062, g * .955)
        k += 1
    add(y, drum('daebuk', 2, i), d, 1.0)
    add(y, drum('buk', 2, i), d, .5)
    w = conv(y, field_ir(1.2, 240 + i, slaps=5, dark=2000, tail=.35))[:len(y)]
    return fin(sat(norm(y + norm(w) * .2), 1.5), None, .002, .9)


if __name__ == '__main__':
    main()
