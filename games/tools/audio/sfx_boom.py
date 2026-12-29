# 폭발과 큰 소리: 낮은 충격 + 포화된 잡음(차단 주파수가 내려온다) + 파편 + 긴 울림
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *


def boom(r, d, sub=(70, 27, .5, 1.0), fire=(9000, 140, .16, .42), punch=1.0, rumble=(.9, 110, .8), deb=(40, .5, .35), tail=(1200, .9, .5), drive=5.0, dist=0.0, dirt=.5):
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    # 폭풍파
    k = secs(.05)
    tp = np.arange(k) / SR
    T = .006
    add(y, (1 - tp / T) * np.exp(-1.1 * tp / T), 0, 1.0 * punch)
    s = shots()[int(r.integers(18))][1]
    add(y, shift(s, -14), 0, .8 * punch)
    # 낮은 충격(음이 내려간다)
    f0, f1, tau, g = sub
    y += thump(d, f0, f1, tau, .10, att=.004) * g * .85
    y += thump(d, f0 * 1.9, f1 * 1.8, tau * .35, .05, att=.002) * g * .5
    # 불덩이: 포화된 잡음, 밝음이 빠르게 닫힌다
    hi, lo, tc, tau2 = fire
    z = colored(n, r, -.7)
    fc = lo + (hi - lo) * np.exp(-t / tc)
    z = swlp(z, fc, 1, 512)
    lumps = 1 + .8 * norm(lp(white(n, r), 14)) + .5 * norm(lp(white(n, r), 45))
    z = z * (1 - np.exp(-t / .003)) * (.75 * np.exp(-t / tau2) + .25 * np.exp(-t / (tau2 * 2.8))) * np.clip(lumps, .15, 3)
    y += norm(z) * 1.15
    y = sat(norm(y), drive)
    # 구르는 울림
    a, fr, g = rumble
    z = lp(brown(n, r), fr, 2)
    z = z * (1 - np.exp(-t / .12)) * np.exp(-t / a) * np.clip(1 + .7 * norm(lp(white(n, r), 7)), .1, 3)
    y += norm(z) * g * .55
    # 파편
    rate, tau3, g = deb
    if g:
        y += norm(debris(d, r, rate, tau=tau3)) * g
    if dirt:
        z = bp(white(n, r), 900, 5200, 1) * np.exp(-((t - .35) / .28) ** 2) * np.clip(1 + norm(lp(white(n, r), 30)), 0, 3)
        y += norm(z) * dirt * .16
    # 메아리
    dk, dec, tg = tail
    w = conv(pad(hp(lp(y, dk * 2), 90), secs(.7)), field_ir(d, int(r.integers(1 << 30)), near=.06, slaps=9, dark=dk, tail=dec, spread=.5))[:n]
    y += norm(w) * tg * .5 * seg(n, [(0, 0), (.08, .5), (.3, 1), (d, 1)])
    if dist:
        y = lp(y, 5200 * (1 - dist) + 260, 2)
    return hp(y, 26, 2)


@snd('explosion_big', 5, phone=-2.5, lv=-6.5, pack='boom2', max=4, gap=.06, jit=.08)
def explosion_big(i, r):  # 포탄·폭탄: 가슴을 치는 충격, 흙과 돌이 쏟아진다
    d = [3.4, 3.0, 3.6, 3.1, 3.3][i]
    y = boom(r, d, sub=(78 - 4 * i, 27, .42, 1.15), fire=(9500, 170, .12, .36), rumble=(.95, 120, .75), deb=(46, .62, .30), tail=(1150, .85, .55), drive=5.5, dirt=.8)
    return fade(sat(norm(y), 1.4), .0002, 1.4)


@snd('explosion_small', 5, phone=-2, lv=-9, pack='boom2', max=6, gap=.05, jit=.10)
def explosion_small(i, r):  # 수류탄·박격포탄: 짧고 메마른 "쾅"
    d = [1.6, 1.45, 1.7, 1.5, 1.55][i]
    y = boom(r, d, sub=(120, 44, .16, .9), fire=(11000, 260, .065, .17), rumble=(.35, 170, .4), deb=(58, .34, .30), tail=(1700, .38, .5), drive=5.0, dirt=.7)
    return fade(sat(norm(y), 1.3), .0002, .6)


@snd('explosion_far', 5, phone=-5, lv=-16.5, pack='boom2', max=5, gap=.12, jit=.12)
def explosion_far(i, r):  # 산 너머 포격: 둥- 하고 길게 구른다
    d = [3.2, 2.8, 3.4, 3.0, 2.6][i]
    y = boom(r, d, sub=(62, 31, .38, .9), fire=(1600, 90, .22, .5), punch=.35, rumble=(1.0, 95, 1.1), deb=(0.001, .4, 0), tail=(520, 1.1, 1.0), drive=2.0, dist=.86, dirt=0)
    return fade(norm(y), .012, 1.5)


@snd('explosion_fuel', 3, phone=-2.5, lv=-7, pack='boom2', max=3, gap=.1, jit=.06)
def explosion_fuel(i, r):  # 연료·탄약이 터진다: 두 번 부푸는 불덩이
    d = 3.4
    n = secs(d)
    t = np.arange(n) / SR
    y = boom(r, d, sub=(88, 30, .35, 1.0), fire=(8000, 200, .16, .34), rumble=(.8, 130, .7), deb=(36, .6, .25), tail=(1300, .8, .5), drive=4.5, dirt=.4)
    z = boom(r, d, sub=(60, 28, .5, 1.0), fire=(5200, 220, .32, .6), punch=.4, rumble=(1.0, 120, .9), deb=(20, .8, .2), tail=(1000, .9, .5), drive=3.5, dirt=.2)
    add(y, z, .16 + .05 * i, .85)
    w = swbp(colored(n, r, -.8), 260 + 900 * np.exp(-t / .5), 2.2) * (1 - np.exp(-t / .09)) * np.exp(-t / .7) * np.clip(1 + norm(lp(white(n, r), 11)), .1, 3)
    y += norm(w) * .4
    return fade(sat(norm(y), 1.4), .0002, 1.5)


@snd('building_collapse', 2, phone=-3, lv=-9.5, pack='boom2', max=2, gap=.3, jit=.05)
def building_collapse(i, r):  # 건물이 무너진다: 우지끈, 벽돌이 쏟아지고 먼지가 깔린다
    d = 3.6
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k in range(5):  # 나무 기둥이 부러진다
        x = norm(shift(rec('gse:impact-sounds/impactWood_heavy_00%d' % k), -5 - k))
        add(y, x, .02 + .10 * k + r.uniform(0, .04), .55)
    y += norm(debris(d, r, 95, 260, 3600, .10, .95, stone=1.0)) * .75
    for k in range(26):
        x = norm(shift(rec('gse:impact-sounds/impactMining_00%d' % (k % 5)), r.uniform(-11, -3)))
        add(y, x, .15 + 2.1 * r.random() ** 1.3, .5 * r.uniform(.3, 1))
    z = lp(brown(n, r), 190, 2) * seg(n, [(0, 0), (.2, .8), (.75, 1), (1.9, .5), (d, 0)]) * np.clip(1 + .8 * norm(lp(white(n, r), 8)), .1, 3)
    y += norm(z) * .85
    dust = bp(white(n, r), 700, 5000, 1) * seg(n, [(0, 0), (.4, .5), (1.2, 1), (2.4, .45), (d, 0)])
    y += norm(dust) * .14
    y = sat(norm(y), 2.2)
    w = conv(y, field_ir(1.2, 7 + i, slaps=6, dark=1200, tail=.35))[:n]
    return fade(norm(y + norm(w) * .22), .002, 1.2)


@snd('plane_pass', 3, lv=-13, pack='plane', max=2, gap=.5, jit=.04)
def plane_pass(i, r):  # 프로펠러 전투기가 머리 위를 지난다: 도플러로 음이 떨어진다
    d = [4.6, 4.2, 5.0][i]
    n = secs(d)
    t = np.arange(n) / SR
    tc = d * .46
    v = [150., 170., 135.][i]
    h = [55., 45., 80.][i]
    s = v * (t - tc)
    R = np.sqrt(s * s + h * h)
    vr = v * s / R
    dop = 340 / (340 + vr)
    f0 = [76, 84, 70][i]  # 폭발 주파수(엔진)
    ph = 2 * np.pi * np.cumsum(f0 * dop) / SR
    y = np.zeros(n)
    for k in range(1, 26):
        g = 1 / k ** .72 * (1.7 if k % 3 == 0 else 1) * (.75 + .5 * r.random())
        y += g * np.sin(k * ph + r.uniform(0, 6.28) + .25 * np.sin(ph * .5))
    y = sat(norm(y) * (1 + .18 * norm(lp(white(n, r), 40))), 1.8)
    prop = 1 + .28 * np.sin(ph * 1.0 / 2)
    nz = swbp(colored(n, r, -.6), 900 * dop ** 2.0, 2.4) * prop
    near = (h / R)
    y = norm(y) * .8 + norm(nz) * .5 * near ** .35
    y = swlp(y, 350 + 7800 * near ** 1.1, 1, 1024)
    y *= near ** 1.25
    y *= seg(n, [(0, 0), (.5, 1), (d - 1.1, 1), (d, 0)])
    # 지나간 직후의 공기 소리
    w = bp(white(n, r), 300, 3400, 1) * np.exp(-((t - tc - .12) / .30) ** 2)
    y = norm(y) + norm(w) * .22
    return fade(norm(y), .2, .5)


@snd('fire_whoosh', 3, lv=-13, pack='boom2', max=3, gap=.1, jit=.08)
def fire_whoosh(i, r):  # 불길이 확 번진다
    d = 1.3
    n = secs(d)
    t = np.arange(n) / SR
    z = swbp(colored(n, r, -.5), 240 + 1500 * np.exp(-((t - .18) / .16) ** 2) + 300 * np.exp(-t / .5), 2.6) * (1 - np.exp(-t / .05)) * np.exp(-t / .32) * np.clip(1 + .8 * norm(lp(white(n, r), 18)), .1, 3)
    return fade(sat(norm(z), 1.6), .004, .4)


if __name__ == '__main__':
    main()
