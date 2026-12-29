# 맞는 소리, 발소리, 신호(호루라기·나팔·무전), 화면 단추(종이·연필·도장·타자기)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *


def fin(y, d=None, a=.0005, b=None):
    d = d or len(y) / SR
    y = pad(y, secs(d))
    return fade(norm(y), a, b or d * .3)


def K(n, i):
    return 'gse:impact-sounds/%s_00%d' % (n, i)


# ------------------------------------------------ 맞는 소리
@snd('hit_dirt', 5, lv=-19, pack='hits', max=6, gap=.035, jit=.12)
def hit_dirt(i, r):
    d = .38
    y = np.zeros(secs(d))
    add(y, thump(.16, 210 + 20 * i, 70, .032, .012), 0, .8)
    z = bp(white(secs(.2), r), 350, 3200, 1) * expd(secs(.2), .022)
    add(y, norm(z), 0, .75)
    add(y, norm(shift(trim(rec(K('impactMining', i))), 2)), 0, .4)
    y += norm(debris(d, r, 120, 900, 7000, .03, .10, .5)) * .3
    return fin(sat(norm(y), 1.6), d)


@snd('hit_metal', 5, lv=-17, pack='hits', max=5, gap=.05, jit=.10)
def hit_metal(i, r):  # 장갑판과 쇠붙이에 맞는다: 딱딱한 첫소리 뒤에 제멋대로 우는 쇳소리
    d = .75
    y = np.zeros(secs(d))
    add(y, norm(trim(rec(K('impactMetal_heavy', i)))), 0, .75)
    f0 = [430, 560, 380, 690, 490][i]
    m = np.zeros(secs(d))
    for k, q in enumerate((1, 1.42, 1.87, 2.31, 2.83, 3.49, 4.26, 5.08, 6.13, 7.4, 8.9, 11.2)):
        f = f0 * q * r.uniform(.97, 1.03)
        if f < 15000:
            for s_ in (0, 1):                                      # 두 겹으로 어긋나 떨린다
                m += r.uniform(.35, 1) * (1 + 1.2 * np.exp(-(np.log2(f / 2400) / .9) ** 2)) * np.sin(2 * np.pi * f * (1 + s_ * r.uniform(.002, .008)) * np.arange(len(m)) / SR + r.uniform(0, 6.28)) * np.exp(-6.91 * np.arange(len(m)) / SR / (r.uniform(.28, .62) * (1000 / f) ** .28))
    add(y, norm(m), 0, .62)
    add(y, click(r, .015, 2500, 14000, .0016), 0, .8)
    return fin(sat(norm(y), 1.4), d, .0002, .35)


@snd('hit_wood', 5, lv=-18, pack='hits', max=5, gap=.05, jit=.12)
def hit_wood(i, r):
    y = np.zeros(secs(.42))
    add(y, norm(trim(rec(K('impactWood_heavy', i)))), 0, .9)
    z = bp(white(secs(.08), r), 1500, 9000) * expd(secs(.08), .008)
    add(y, norm(z), 0, .5)
    y += norm(debris(.42, r, 45, 1200, 7000, .02, .1, .2)) * .22
    return fin(y, .42)


@snd('hit_body', 5, phone=-4, lv=-19, pack='hits', max=5, gap=.05, jit=.12)
def hit_body(i, r):  # 두꺼운 군복에 맞는 둔탁한 소리(피 튀는 느낌이 나지 않게 천과 둔탁함만)
    y = np.zeros(secs(.3))
    add(y, norm(trim(rec(K('impactPunch_medium', i)))), 0, .7)
    add(y, thump(.14, 170, 82, .03, .012), 0, .6)
    add(y, norm(trim(rec(K('impactSoft_medium', i)))), .004, .45)
    add(y, norm(hp(trim(rec('gse:rpg-audio/cloth%d' % (i % 4 + 1))), 700)[:secs(.12)]), 0, .4)
    add(y, norm(bp(white(secs(.05), r) * expd(secs(.05), .009), 500, 3200, 1)), 0, .5)
    return fin(lp(y, 5200, 1), .3)


@snd('melee_swing', 5, lv=-23, pack='melee', max=5, gap=.05, jit=.12)
def melee_swing(i, r):  # 개머리판·총검을 휘두른다
    d = .34
    n = secs(d)
    t = np.arange(n) / SR
    c = [.13, .15, .12, .16, .14][i]
    f = 380 + [900, 700, 1100, 620, 820][i] * np.exp(-((t - c) / .06) ** 2)
    z = swbp(white(n, r), f, 1.5, 512) * np.exp(-((t - c) / .055) ** 2)
    c1 = norm(trim(rec('gse:rpg-audio/cloth%d' % (i % 4 + 1))))
    y = norm(z)
    add(y, c1[:secs(.25)], .02, .16)
    return fin(y, d, .01)


@snd('melee_hit', 5, lv=-16, pack='melee', max=5, gap=.05, jit=.10)
def melee_hit(i, r):  # 주먹·개머리판: 짧게 '퍽', 천과 가죽이 터지는 소리가 앞에 선다
    y = np.zeros(secs(.42))
    add(y, norm(trim(rec(K('impactPunch_heavy', i)))), 0, .6)
    add(y, thump(.2, 165, 70, .036, .012), 0, .6)
    add(y, norm(trim(rec(K('impactWood_medium', i)))), .002, .45)
    n = secs(.16)
    t = np.arange(n) / SR
    z = norm(bp(white(n, r) * (np.exp(-t / .011) + .22 * np.exp(-t / .045)), 420, 3400, 1))          # 살과 군복의 '착'
    add(y, z, 0, 1.0)
    add(y, norm(hp(trim(rec('gse:rpg-audio/cloth%d' % (i % 4 + 1))), 500)[:secs(.2)]), .008, .4)
    add(y, clack(r, .03, (640, 1050, 1900), tau=.006, tone=.02), .001, .35)
    return fin(sat(norm(y), 2.2), .42)


@snd('bayonet', 4, lv=-18, pack='melee', max=4, gap=.08, jit=.08)
def bayonet(i, r):  # 총검을 꽂거나 내지른다: 쇠 스치는 "스릉"
    y = np.zeros(secs(.7))
    x = norm(trim(rec('gse:rpg-audio/drawKnife%d' % (i % 3 + 1))))
    if i == 3:
        x = shift(x, -2)
    add(y, x[:secs(.55)], 0, .8)
    add(y, metal(.65, 2350 + 130 * i, (1, 1.48, 2.09, 2.96, 3.9), .5, r), .06, .11)
    return fin(y, .7, b=.3)


@snd('grenade_pin', 3, lv=-23, pack='mech', max=3, gap=.08, jit=.05)
def grenade_pin(i, r):  # 안전핀: 찰칵-팅
    y = np.zeros(secs(.55))
    add(y, clack(r, .03, (2600, 4300, 6700), tau=.003), 0, .5)
    add(y, metal(.4, 4700 + 200 * i, (1, 1.42, 2.1, 2.9), .3, r), .045, .30)
    add(y, clack(r, .05, (1500, 2800, 4700), tau=.005), .20 + .02 * i, .8)
    add(y, metal(.3, 3100, (1, 1.7, 2.6), .18, r), .20 + .02 * i, .14)
    return fin(y, .55, .0003, .2)


@snd('grenade_bounce', 4, lv=-21, pack='mech', max=4, gap=.05, jit=.10)
def grenade_bounce(i, r):  # 수류탄이 땅에 튄다
    y = np.zeros(secs(.32))
    add(y, thump(.12, 260, 120, .020, .01), 0, .62)
    add(y, norm(trim(rec(K('impactTin_medium', i % 5)))), 0, .45)
    add(y, clack(r, .03, (690, 1150, 1900, 3100), tau=.0025, tone=.02, noise=.6), 0, .42)       # 무쇠 껍질
    add(y, norm(bp(white(secs(.08), r), 400, 4500) * expd(secs(.08), .012)), 0, .5)
    add(y, norm(bp(white(secs(.05), r), 300, 2600) * expd(secs(.05), .010)), .10 + .02 * i, .16)
    return fin(y, .32)


@snd('steps_dirt', 8, lv=-27, pack='steps', max=6, gap=.05, jit=.12)
def steps_dirt(i, r):  # 군화가 흙을 밟는다
    a = norm(trim(rec('gse:rpg-audio/footstep0%d' % (i % 8))))
    b = norm(trim(rec(K('footstep_grass', i % 5))))
    y = np.zeros(secs(.36))
    add(y, a, 0, .7)
    add(y, b, .006, .45)
    add(y, thump(.09, 130, 66, .02, .01), 0, .3)
    g = np.zeros(secs(.2))                                       # 자갈과 마른 흙이 부서지는 알갱이
    for k in range(16):
        q = .16 * r.random() ** 1.4
        add(g, click(r, r.uniform(.003, .012), 700, 5200, r.uniform(.0008, .003)), q, r.uniform(.15, 1) * (1 - q * 4))
    add(y, norm(g), .004, .42)
    return fin(lp(y, 8500, 1), .36)


@snd('steps_snow', 8, lv=-25, pack='steps', max=6, gap=.05, jit=.12)
def steps_snow(i, r):  # 눈을 밟는다: 뽀드득
    a = norm(trim(rec(K('footstep_snow', i % 5))))
    y = np.zeros(secs(.42))
    add(y, shift(a, [-2, 0, -3, 1, -1, -4, 2, -2.5][i]), 0, .9)
    n = secs(.22)
    t = np.arange(n) / SR
    g = np.zeros(n)
    for k in range(22):  # 눈 결정이 눌리는 알갱이
        add(g, click(r, .006, 1500, 8000, .0012), .02 + .17 * r.random(), r.uniform(.2, 1))
    add(y, g * np.sin(np.pi * np.clip(t / .2, 0, 1)), .01, .28)
    return fin(y, .42)


@snd('steps_stone', 5, lv=-26, pack='steps', max=6, gap=.05, jit=.12)
def steps_stone(i, r):
    y = np.zeros(secs(.3))
    add(y, norm(trim(rec(K('footstep_concrete', i)))), 0, .8)
    add(y, clack(r, .02, (900, 1700, 2900), tau=.003, tone=.004), 0, .22)          # 군화 징이 돌에 닿는다
    return fin(y, .3)


@snd('steps_wood', 5, lv=-26, pack='steps', max=6, gap=.05, jit=.12)
def steps_wood(i, r):  # 마룻장: 군홧발에 널이 울리고 못이 삐걱인다
    y = np.zeros(secs(.34))
    f = [310, 345, 280, 365, 325][i]
    w = metal(.2, f, (1, 1.83, 2.9, 4.3, 6.1), .10, r, gains=(1, .8, .6, .4, .25), spread=.02)
    add(y, norm(w), 0, .55)
    add(y, norm(trim(rec(K('footstep_wood', i)))), 0, .45)
    add(y, norm(trim(rec(K('impactWood_light', i)))), .001, .5)
    add(y, norm(bp(white(secs(.05), r) * expd(secs(.05), .007), 700, 5000, 1)), 0, .4)
    add(y, norm(w) * .5, r.uniform(.055, .075), .4)                # 뒤꿈치 다음 앞꿈치
    return fin(y, .34)


@snd('glass', 4, lv=-17, pack='hits', max=3, gap=.08, jit=.08)
def glass(i, r):  # 유리창이 깨진다
    y = np.zeros(secs(1.1))
    add(y, norm(trim(rec(K('impactGlass_heavy', i)))), 0, .9)
    add(y, norm(trim(rec(K('impactGlass_medium', (i + 2) % 5)))), .05, .5)
    add(y, norm(hp(white(secs(.09), r) * expd(secs(.09), .014), 2500)), 0, .35)                   # 금이 가며 '챙'
    for k in range(90):                                                                          # 조각이 쏟아진다
        q = .03 + .85 * r.random() ** 1.9
        f = np.exp(r.uniform(np.log(1900), np.log(9500)))
        add(y, metal(.14, f, (1, 1.47, 2.09), r.uniform(.02, .09), r), q, .15 * r.uniform(.15, 1) ** 1.5 * np.exp(-q / .38))
    return fin(y, 1.1, b=.4)


@snd('splash', 4, lv=-15, pack='hits', max=4, gap=.08, jit=.10)
def splash(i, r):  # 포탄이 물에 떨어지거나 사람이 물에 뛰어든다
    d = 1.5
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    x = norm(trim(rec('gse:opengameart/splash-%d' % [3, 5, 2, 3][i])))
    if i == 3:
        x = shift(x, -4)
    add(y, x, 0, .8)
    z = swbp(white(n, r), 380 + 2600 * np.exp(-t / .22), 2.0) * (1 - np.exp(-t / .012)) * np.exp(-t / .26)
    y += norm(z) * .5
    y += pad(thump(.3, 120, 46, .07, .03), n) * .5
    for k in range(40):
        q = .35 + 1.0 * r.random()
        f = r.uniform(900, 3200)
        m = secs(.03)
        add(y, np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.arange(m) / m)) / SR) * expd(m, .008), q, .08 * r.uniform(.3, 1))
    return fin(y, d, b=.6)


# ------------------------------------------------ 신호
@snd('whistle', 3, lv=-18, pack='signal', max=2, gap=.2, jit=.03)
def whistle(i, r):  # 구령 호루라기(구슬이 도는 떨림)
    pat = [[(0, .75)], [(0, .16), (.23, .16), (.46, .62)], [(0, .30), (.38, .85)]][i]
    d = pat[-1][0] + pat[-1][1] + .35
    n = secs(d)
    y = np.zeros(n)
    f0 = [2780, 2860, 2700][i]
    for a, L in pat:
        m = secs(L)
        t = np.arange(m) / SR
        rate = 41 + 7 * np.sin(2 * np.pi * 1.3 * t)
        ph = 2 * np.pi * np.cumsum(rate) / SR
        trem = .60 + .40 * np.sin(ph)
        fm = f0 * (1 + .012 * np.sin(ph) - .03 * np.exp(-t / .02))
        s = (osc(fm) + .32 * osc(fm * 1.045 + 5) + .10 * osc(fm * 2.0) + .05 * osc(fm * 3.0)) * trem
        s += norm(swbp(white(m, r), fm * 1.1, .7, 512)) * .16 * (.5 + .5 * trem)
        add(y, fade(s, .012, .035), a)
    y = norm(y)
    w = conv(y, field_ir(.9, 31 + i, slaps=5, dark=5200, tail=.2))[:n]
    return fin(y + norm(w) * .16, d, .001, .3)


def brass(f, d, r, bright=1.0, vib=.004, breath=.05):
    """나팔 소리: 세게 불수록 위 배음이 열린다"""
    n = secs(d)
    t = np.arange(n) / SR
    a = np.minimum(1, t / .035) * np.minimum(1, (d - t) / .06)
    a = np.clip(a, 0, 1) * (1 - .15 * np.exp(-t / .08) + .1)
    ff_ = f * (1 - .03 * np.exp(-t / .025)) * (1 + vib * np.sin(2 * np.pi * 5.6 * t + r.uniform(0, 6)) * np.minimum(1, t / .3) + .0022 * norm(lp(white(n, r), 12)))
    ph = 2 * np.pi * np.cumsum(ff_) / SR
    y = np.zeros(n)
    for k in range(1, 22):
        if f * k > 15000:
            break
        g = 1 / k ** .55 * np.exp(-((k * f) / (2600 * bright)) ** 1.1)
        y += g * np.sin(k * ph + .3 * k) * a ** (1 + .16 * k)
    y = np.tanh(y * 1.5)
    z = bp(white(n, r), 700, 6000) * a
    return y / 2 + z * breath * .3


@snd('bugle', 3, lv=-16, pack='signal', max=2, gap=.5, jit=.0)
def bugle(i, r):  # 중공군의 나팔: 밤 산골짜기에 울리는 자연 배음 가락(지어낸 가락)
    f = 392.0 * [1, .97, 1.03][i]  # 으뜸 배음
    R = {'a': 1.0, 'b': 4 / 3, 'c': 5 / 3, 'd': 2.0}
    song = [[('a', .16), ('a', .16), ('b', .32), ('c', .32), ('b', .16), ('c', .16), ('d', .95)],
            [('b', .5), ('a', .22), ('b', .22), ('c', .5), ('b', .9)],
            [('d', .36), ('c', .18), ('d', .18), ('c', .36), ('b', .36), ('a', 1.05)]][i]
    d = sum(q for _, q in song) + 2.1
    n = secs(d)
    y = np.zeros(n)
    t = 0
    for k, q in song:
        add(y, brass(f * R[k] * r.uniform(.996, 1.004), q * .94, r, .8, .006), t, r.uniform(.85, 1))
        t += q
    y = peak(y, 1100, 4, 1.0)
    y = lp(y, 5200, 1)
    w = conv(y, field_ir(2.4, 50 + i, near=.12, slaps=9, dark=2600, tail=.75, spread=.6))[:n]
    return fin(norm(y) * .72 + norm(w) * .42, d, .002, 1.4)


@snd('radio_on', 4, lv=-23, pack='signal', max=2, gap=.15, jit=.04)
def radio_on(i, r):  # 무전기: 딸깍, 치지직 하고 열린다
    d = [.5, .42, .6, .46][i]
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    add(y, clack(r, .03, (1500, 2600, 4200), tau=.003), 0, .8)
    z = bp(white(n, r), 500, 2900, 2)
    cr = (r.random(n) < .0035) * r.standard_normal(n) * 6
    z = z + bp(cr, 600, 3000, 1) * 3
    env = seg(n, [(0, 0), (.03, 0), (.036, 1), (.12, .75), (d - .1, .4), (d - .05, .9), (d - .012, 0), (d, 0)])
    y += norm(z) * env * .7
    w = osc(np.full(n, 1450.) + 260 * np.sin(2 * np.pi * 3.3 * t + i)) * np.exp(-((t - .09) / .035) ** 2)
    y += w * .10
    add(y, clack(r, .03, (1700, 2900, 4700), tau=.003), d - .035, .45)
    return fin(sat(norm(y), 1.6), d, .0003, .01)


@snd('radio_off', 2, lv=-24, pack='signal', max=2, gap=.15, jit=.04)
def radio_off(i, r):
    n = secs(.26)
    y = np.zeros(n)
    z = norm(bp(white(n, r), 600, 2800, 2)) * seg(n, [(0, .8), (.12, .7), (.14, 0), (.26, 0)])
    y += z * .7
    add(y, clack(r, .03, (1500, 2700, 4500), tau=.003), .14, .7)
    return fin(sat(norm(y), 1.5), .26, .002, .03)


@snd('morse', 3, lv=-26, pack='signal', max=1, gap=.3, jit=.0)
def morse(i, r):  # 전신 시험 신호(뜻 없는 V, VVV, K 부호)
    code = ['...-', '...- ...-', '-.- ...-'][i]
    u = .068
    y = np.zeros(secs(3.0))
    t = .06
    f = 690 + 25 * i
    for c in code:
        if c == ' ':
            t += u * 2
            continue
        L = u if c == '.' else u * 3
        m = secs(L)
        tt_ = np.arange(m) / SR
        s = np.sin(2 * np.pi * f * tt_) + .18 * np.sin(2 * np.pi * 2 * f * tt_) + .06 * np.sin(2 * np.pi * 3 * f * tt_)
        add(y, fade(s, .004, .006), t)
        t += L + u
    d = t + .12
    y = pad(y, secs(d))
    z = bp(white(len(y), r), 400, 2600, 1)
    y = y * .8 + norm(z) * .055
    return fin(bp(y, 320, 3000, 1), d, .02, .06)


@snd('ship_horn', 2, phone=-5, lv=-15, pack='horns', max=1, gap=.5, jit=.02)
def ship_horn(i, r):  # 뱃고동: 두 관이 겹친 낮은 울림
    d = [3.4, 2.6][i]
    n = secs(d + 1.4)
    t = np.arange(n) / SR
    a = np.clip(np.minimum(t / .18, (d - t) / .28), 0, 1)
    y = np.zeros(n)
    for f, g in ((98.0, 1), (123.5, .8), (146.8, .45)):
        f *= [1, .84][i]
        ph = 2 * np.pi * np.cumsum(f * (1 - .035 * np.exp(-t / .12)) * (1 + .0016 * norm(lp(white(n, r), 6)))) / SR
        for k in range(1, 24):
            y += g / k ** .75 * np.exp(-(k * f / 1500) ** 1.2) * np.sin(k * ph + k * .7) * a ** (1 + .05 * k)
    y = sat(norm(y), 1.7)
    y += norm(bp(white(n, r), 200, 2600, 1)) * a * .05
    w = conv(y, field_ir(2.2, 21, near=.2, slaps=7, dark=1200, tail=.7, spread=.7))[:n]
    return fin(norm(y) + norm(w) * .3, d + 1.4, .02, 1.0)


@snd('train_whistle', 2, lv=-15, pack='horns', max=1, gap=.5, jit=.02)
def train_whistle(i, r):  # 증기 기관차 기적: 여러 관의 화음과 김 새는 소리
    pat = [[(0, .5), (.72, 1.9)], [(0, 2.3)]][i]
    d = pat[-1][0] + pat[-1][1] + 1.5
    n = secs(d)
    y = np.zeros(n)
    for a0, L in pat:
        m = secs(L + .25)
        t = np.arange(m) / SR
        a = np.clip(np.minimum(t / .09, (L + .12 - t) / .16), 0, 1)
        bend = 1 - .045 * np.exp(-t / .07) - .05 * np.clip((t - L + .1) / .3, 0, 1)
        s = np.zeros(m)
        for f, g in ((466, 1), (554, .85), (698, .7), (831, .4)):  # 단조 느낌의 네 관
            ph = 2 * np.pi * np.cumsum(f * bend * (1 + .002 * norm(lp(white(m, r), 10)))) / SR
            for k, h in ((1, 1), (2, .28), (3, .22), (4, .07), (5, .06)):
                s += g * h * np.sin(k * ph + k)
        s = norm(s) * a
        s += norm(bp(white(m, r), 900, 8000, 1)) * a * .17
        add(y, s, a0)
    w = conv(y, field_ir(2.4, 23, near=.15, slaps=8, dark=2400, tail=.7, spread=.6))[:n]
    return fin(norm(y) * .8 + norm(w) * .38, d, .01, 1.1)


@snd('bell', 2, phone=-5, lv=-18, pack='bells', max=2, gap=.3, jit=.0)
def bell(i, r):  # 절의 종·추모의 종: 낮고 길게, 맥놀이(에밀레 느낌)
    f = [146.8, 196.0][i]
    d = [6.5, 5.0][i]
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for q, g, k in ((.5, .55, 1.0), (1.0, 1.0, .85), (1.19, .5, .6), (1.5, .28, .42), (2.0, .62, .5), (2.52, .26, .3), (2.98, .22, .26), (4.1, .16, .16), (5.4, .10, .10), (6.8, .06, .06)):
        T = d * .95 * k
        bt = .55 / (1 + q)  # 맥놀이
        y += g * np.exp(-6.91 * t / T) * (np.sin(2 * np.pi * f * q * t) + .55 * np.sin(2 * np.pi * (f * q + bt) * t + 1))
    st = norm(bp(white(n, r), 180, 1700, 1) * np.exp(-t / .03))
    y = norm(y) * (1 - np.exp(-t / .004)) + st * .22
    return fin(y, d, .001, d * .45)


@snd('gong', 2, phone=-5, lv=-15, pack='bells', max=1, gap=.4, jit=.0)
def gong(i, r):  # 징: 치면 "지잉-" 하고 퍼지며 음이 살짝 올라간다
    f0 = [128, 152][i]
    d = 5.2
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    bend = 1 - .035 * np.exp(-t / .5)
    rat = (1, 1.48, 2.02, 2.55, 2.97, 3.6, 4.23, 4.98, 5.9, 6.7, 7.9, 9.3, 11.1, 13.2)
    for k, q in enumerate(rat):
        on = 1 - np.exp(-t / (.004 + .022 * k))  # 높은 배음이 늦게 피어난다
        T = 4.8 / (1 + .28 * k)
        ph = 2 * np.pi * np.cumsum(f0 * q * bend * (1 + r.normal(0, .002))) / SR
        g = 1 / (1 + k) ** .62
        y += g * on * np.exp(-6.91 * t / T) * np.sin(ph + r.uniform(0, 6)) * (1 + .25 * np.sin(2 * np.pi * (3.1 + .4 * k) * t))
    y = norm(y)
    y += norm(bp(white(n, r), 90, 1500, 1) * np.exp(-t / .035)) * .35
    return fin(sat(y, 1.3), d, .0006, 2.2)


# ------------------------------------------------ 화면(종이, 연필, 도장, 타자기)
@snd('ui_tap', 4, lv=-25, pack='ui', max=3, gap=.03, jit=.06)
def ui_tap(i, r):  # 연필 끝으로 책상을 톡
    y = np.zeros(secs(.11))
    add(y, thump(.05, 720 - 40 * i, 420, .010, .006, att=.0006), 0, .7)
    add(y, norm(trim(rec(K('impactWood_light', i))))[:secs(.09)], 0, .55)
    add(y, norm(bp(white(secs(.03), r) * expd(secs(.03), .004), 1500, 7000)), 0, .3)
    return fin(y, .11, .0003, .05)


@snd('ui_confirm', 3, lv=-21, pack='ui', max=2, gap=.06, jit=.03)
def ui_confirm(i, r):  # 나무 도장을 가볍게 "똑", 놋쇠 울림이 얇게 남는다
    y = np.zeros(secs(.5))
    add(y, clack(r, .04, ([587, 880, 1480], [587, 932, 1568], [554, 880, 1397])[i], tau=.0022, tone=.045, noise=.6), 0, .62)
    add(y, thump(.10, 330, 175, .022, .010, att=.0007), 0, .55)
    add(y, norm(trim(rec(K('impactWood_medium', i))))[:secs(.2)], 0, .42)
    add(y, norm(trim(rec('gse:opengameart/paper-%d' % [2, 4, 5][i])))[:secs(.18)], .01, .16)
    add(y, metal(.45, 1174.7, (1, 2.0, 2.76), .42, r, gains=(1, .35, .16), spread=.001), .012, .17)
    return fin(y, .5, .0004, .25)


@snd('ui_back', 3, lv=-24, pack='ui', max=2, gap=.05, jit=.05)
def ui_back(i, r):  # 종이를 도로 덮고 손끝으로 톡 누른다. 누르자마자 소리가 나야 한다
    y = np.zeros(secs(.3))
    add(y, metal(.10, [520, 480, 560][i], (1, 2.3, 3.9), .06, r, gains=(1, .5, .25), spread=.01), 0, .45)
    add(y, thump(.07, 330, 210, .014, .01, att=.0006), 0, .5)
    x = norm(trim(rec(['gse:rpg-audio/bookFlip1', 'gse:rpg-audio/bookFlip2', 'gse:rpg-audio/bookFlip3'][i]), -26))[:secs(.24)]
    add(y, x * np.linspace(1, .2, len(x)), .004, .6)
    add(y, norm(bp(white(secs(.03), r) * expd(secs(.03), .004), 1400, 6500)), 0, .3)
    return fin(y, .3, .0004, .1)


@snd('ui_open', 3, lv=-23, pack='ui', max=2, gap=.06, jit=.05)
def ui_open(i, r):  # 지도를 펼친다
    y = np.zeros(secs(.6))
    add(y, norm(trim(rec('gse:opengameart/page_turn-%d' % [2, 4, 1][i]), -22)), 0, .8)
    add(y, norm(trim(rec('gse:opengameart/paper-%d' % [5, 2, 4][i]), -24)), .10, .45)
    add(y, norm(bp(white(secs(.05), r) * expd(secs(.05), .012), 900, 6000)), 0, .35)
    return fin(y, .6, .0015, .2)


@snd('ui_deny', 2, lv=-22, pack='ui', max=2, gap=.12, jit=.02)
def ui_deny(i, r):  # 안 됩니다: 나무를 낮게 두 번
    y = np.zeros(secs(.34))
    for k, g in ((0, 1), (.115, .8)):
        f = [430, 390][i] * (1 if k == 0 else .84)
        w = metal(.12, f, (1, 2.45, 4.1, 5.9), .07, r, gains=(1, .5, .22, .1), spread=.01)        # 목탁 같은 빈 나무
        add(y, norm(w), k, .8 * g)
        add(y, norm(trim(rec(K('impactWood_medium', i + 1))))[:secs(.12)], k, .5 * g)
    return fin(lp(y, 4200, 1), .34, .0004, .1)


@snd('ui_gain', 3, lv=-21, pack='ui', max=3, gap=.05, jit=.0)
def ui_gain(i, r):  # 보급품을 받는다: 상자 뚜껑과 맑은 놋쇠 소리 둘
    y = np.zeros(secs(.85))
    add(y, norm(trim(rec(K('impactPlank_medium', i))))[:secs(.2)], 0, .3)
    for k, (f, g) in enumerate(((880.0, .8), (1318.5, 1.0)) if i < 2 else ((880.0, .7), (1174.7, .8), (1568.0, 1.0))):
        add(y, metal(.75, f, (1, 2.0, 2.99, 4.1), .7, r, gains=(1, .4, .2, .08), spread=.0008), .035 + .085 * k, .42 * g)
    return fin(y, .85, .0005, .4)


@snd('stamp', 3, phone=-4, lv=-16, pack='ui', max=2, gap=.1, jit=.03)
def stamp(i, r):  # 나무 도장을 "쾅"
    y = np.zeros(secs(.55))
    add(y, norm(bp(white(secs(.03), r) * np.linspace(0, 1, secs(.03)), 800, 4000)), 0, .05)
    add(y, thump(.24, 175, 66, .050, .014, att=.0009), .03, .8)
    add(y, norm(trim(rec(K('impactWood_heavy', i + 1)))), .03, .8)
    add(y, clack(r, .05, (430, 760, 1310, 2300), tau=.004, tone=.028, noise=.7), .03, .55)
    add(y, norm(trim(rec('gse:rpg-audio/bookPlace%d' % (i + 1)))), .034, .4)
    add(y, norm(trim(rec('gse:opengameart/paper-%d' % [1, 3, 5][i])))[:secs(.3)], .17, .13)
    return fin(sat(norm(y), 1.5), .55, .001, .2)


@snd('typewriter', 6, lv=-25, pack='ui', max=6, gap=.035, jit=.08)
def typewriter(i, r):  # 타자기 글쇠 한 번(글자가 찍힐 때마다 부른다)
    y = np.zeros(secs(.17))
    add(y, clack(r, .05, (1450, 2350, 3700, 5600, 7400), tau=.003, tone=.012), 0, .9)
    add(y, thump(.05, 330, 190, .010, .006, att=.0006), 0, .5)
    add(y, clack(r, .03, (2100, 3600, 5900), tau=.002, tone=.01), .055 + .006 * r.random(), .28)
    return fin(y, .17, .0002, .05)


@snd('typewriter_bell', 1, lv=-22, pack='ui', max=1, gap=.2, jit=.0)
def typewriter_bell(i, r):  # 줄 끝의 종과 되돌림
    y = np.zeros(secs(1.0))
    add(y, metal(.8, 2637, (1, 2.01, 2.8, 3.9), .75, r, gains=(1, .4, .22, .1), spread=.001), 0, .5)
    for k in range(9):
        add(y, clack(r, .02, (2400, 4100, 6500), tau=.0018), .24 + .028 * k, .35)
    add(y, clack(r, .06, (900, 1700, 3100), tau=.006), .53, .9)
    return fin(y, 1.0, .0003, .3)


@snd('pencil', 3, lv=-27, pack='ui', max=2, gap=.05, jit=.05)
def pencil(i, r):  # 연필로 긋는다
    x = norm(trim(rec(['fast:writing-and-drawing/writing-pencil-tick', 'fast:writing-and-drawing/writing-pencil-write', 'fast:writing-and-drawing/writing-pencil-draw'][i])))[:secs(.9)]
    return fin(x, len(x) / SR, .002, .06)


@snd('page', 3, lv=-23, pack='ui', max=2, gap=.06, jit=.05)
def page(i, r):  # 책장을 넘긴다
    return fin(norm(trim(rec('gse:opengameart/page_turn-%d' % [1, 2, 4][i]))), None, .003, .1)


# ------------------------------------------------ 몸
@snd('heartbeat', 2, phone=-7, lv=-17, pack='body', max=1, gap=.2, jit=.02)
def heartbeat(i, r):  # 두근: 작은 스피커에서도 들리도록 윗소리를 조금 섞는다
    y = np.zeros(secs(.62))
    for k, g, f in ((0, 1.0, 74), (.215 - .02 * i, .72, 62)):
        add(y, thump(.24, f * 1.6, f * .72, .055, .03, att=.006), k, g)
        add(y, lp(thump(.12, 260, 140, .022, .02, att=.004), 500), k, .34 * g)
    return fin(sat(norm(y), 2.2), .62, .003, .15)


def breath(d, r, up, i):
    n = secs(d)
    t = np.arange(n) / SR
    u = t / d
    env = np.sin(np.pi * np.clip(u, 0, 1) ** (.75 if up else .5)) ** 1.4
    z = white(n, r)
    y = np.zeros(n)
    F = ((620, 160, .7), (1480, 260, 1.0), (2650, 420, .7), (4100, 700, .4)) if up else ((480, 150, 1.0), (1180, 240, .8), (2350, 420, .4), (3600, 700, .18))
    for f, w, g in F:
        f = f * (1 + (.18 if up else -.14) * (u - .5)) * (1 + .03 * i)
        y += norm(swbp(z, f, w / f.mean() * 2.0, 512)) * g
    y += norm(hp(z, 3500, 1)) * (.18 if up else .08)
    return norm(y * env * (1 + .10 * norm(lp(white(n, r), 24))))


@snd('breath_in', 2, lv=-27, pack='body', max=1, gap=.3, jit=.03)
def breath_in(i, r):
    return fin(breath([.95, 1.15][i], r, True, i), None, .03, .1)


@snd('breath_out', 2, lv=-28, pack='body', max=1, gap=.3, jit=.03)
def breath_out(i, r):
    return fin(breath([1.35, 1.6][i], r, False, i), None, .04, .3)


@snd('scope_in', 2, lv=-26, pack='mech', max=1, gap=.1, jit=.03)
def scope_in(i, r):  # 눈을 조준경에 댄다: 천 스침, 작은 쇳소리, 고요해지는 바람
    y = np.zeros(secs(.42))
    add(y, norm(trim(rec('gse:rpg-audio/cloth%d' % (i + 1))))[:secs(.28)], 0, .5)
    add(y, clack(r, .04, (1300, 2500, 4300), tau=.003), .16, .5)
    n = secs(.4)
    t = np.arange(n) / SR
    z = swbp(white(n, r), 2600 * np.exp(-t / .13) + 260, 1.4, 512) * np.sin(np.pi * t / .4)
    add(y, norm(z), 0, .5)
    return fin(y, .42, .006, .12)


@snd('scope_out', 2, lv=-27, pack='mech', max=1, gap=.1, jit=.03)
def scope_out(i, r):
    y = np.zeros(secs(.36))
    n = secs(.32)
    t = np.arange(n) / SR
    z = swbp(white(n, r), 300 + 2300 * (t / .32) ** 1.5, 1.4, 512) * np.sin(np.pi * t / .32)
    add(y, norm(z), 0, .5)
    add(y, norm(trim(rec('gse:rpg-audio/cloth%d' % (i + 3))))[:secs(.25)], .06, .5)
    return fin(y, .36, .006, .12)


if __name__ == '__main__':
    main()
