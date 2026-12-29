# 게임들이 나중에 부르기 시작한 이름들: 상자·종이·무전·환호·기합·치료·사기·박격포 착탄·조명탄
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *
from sfx_boom import boom


def fin(y, d, a=.0003, f=.1):
    return fade(pad(y, secs(d)), a, min(f, d * .6))


def saw(f, r):
    """접힘을 줄인 톱니파(목청 대신 쓴다). f 는 표본별 주파수"""
    dt = f / SR
    p = (np.cumsum(dt) + r.random()) % 1
    y = 2 * p - 1
    a = p < dt
    b = p > 1 - dt
    q = p[a] / dt[a]
    y[a] -= q + q - q * q - 1
    q = (p[b] - 1) / dt[b]
    y[b] -= q * q + q + q + 1
    return y


def voices(d, r, n, f0, sylls, spread=.12, rough=.25, bright=1.0, tight=False):
    """여러 사람이 함께 외친다. f0=(낮은 끝, 높은 끝 Hz), sylls=[(시작, 길이, 앞 입모양, 뒤 입모양, 높이 배)] 입모양=(F1,F2,F3). 스테레오 대신 모노"""
    N = secs(d)
    y = np.zeros(N)
    for v in range(n):
        base = np.exp(r.uniform(np.log(f0[0]), np.log(f0[1])))
        sc = r.normal(1.02, .06)
        late = r.uniform(0, spread) if tight else abs(r.normal(0, spread))
        dist = r.uniform(.35, 1)
        for (t0, du, A, B, hi) in sylls:
            du = du * r.uniform(.82, 1.12)
            m = secs(du)
            if m < 200:
                continue
            t = np.arange(m) / SR
            u = t / du
            fr = base * hi * r.normal(1, .02) * (1 + .16 * np.sin(np.pi * np.clip(u * 1.25, 0, 1)) - .20 * np.clip((u - .72) / .28, 0, 1)) * (1 + .010 * np.sin(2 * np.pi * r.uniform(5, 7.5) * t + r.uniform(0, 6)))
            jit = np.interp(t, np.arange(0, du + .02, .01), r.standard_normal(len(np.arange(0, du + .02, .01))) * .010)
            z = saw(fr * (1 + jit), r)
            z = z + white(m, r) * rough * (.5 + .5 * np.sin(np.pi * u))                 # 목이 쉬도록 지르는 거친 숨
            g = np.clip(t / r.uniform(.05, .11), 0, 1)
            o = np.zeros(m)
            for q, (gg, bw) in enumerate(((1, .30), (.85 * bright, .24), (.5 * bright, .16))):
                fc = (A[q] + (B[q] - A[q]) * (3 * g ** 2 - 2 * g ** 3)) * sc
                o += norm(swbp(z, fc, bw * 2.2, 512)) * gg
            o += hp(z, 3400, 1) * .05 * bright
            e = np.clip(t / r.uniform(.03, .07), 0, 1) ** .7 * np.clip((du - t) / (du * .38), 0, 1) ** .8
            add(y, norm(o) * e, t0 + late * (1 if t0 < .05 else 1.0), dist)
    return norm(y)


U, AH, EO, MAN, SE, E_ = (360, 760, 2400), (760, 1220, 2600), (560, 980, 2550), (720, 1250, 2600), (480, 1850, 2650), (520, 1750, 2600)


@snd('cheer', 3, lv=-14.5, pack='crowd', max=2, gap=.4, jit=.03, phone=-2)
def cheer(i, r):  # 와아— / 만세! 만세! / 와아아(길게)
    d = [2.6, 3.0, 3.4][i]
    if i == 1:
        y = voices(d, r, 26, (150, 285), [(.0, .34, (300, 900, 2400), MAN, 1.0), (.36, .72, SE, SE, 1.12), (1.25, .34, (300, 900, 2400), MAN, 1.05), (1.60, .85, SE, SE, 1.18)], .06)
    else:
        y = voices(d, r, 34, (145, 300), [(.0, [1.6, 2.3][i // 2], U, AH, 1.0), (.55, [1.3, 1.9][i // 2], U, AH, 1.12)], .16)
    c = norm(trim(rec('gse:opengameart/crowd-1')))[:secs(d)]
    y[:len(c)] += bp(c, 300, 3800, 1) / np.abs(c).max() * .22
    w = conv(y, field_ir(1.4, 900 + i, slaps=7, dark=2600, tail=.45))[:len(y)]
    return fin(sat(norm(y + norm(w) * .35), 1.6), d, .004, .7)


@snd('shout', 3, lv=-16, pack='crowd', max=2, gap=.25, jit=.04, phone=-2)
def shout(i, r):  # 기합: 여럿이 함께 '하!' '허이!' '돌격—'
    d = [.75, .95, 1.5][i]
    S = [[(.0, .36, (500, 1000, 2500), AH, 1.0)], [(.0, .16, (450, 900, 2500), EO, .95), (.17, .42, (330, 2100, 2800), (330, 2100, 2800), 1.1)],
         [(.0, .22, (380, 780, 2400), (430, 820, 2400), .95), (.24, .95, (480, 1000, 2500), (600, 1150, 2550), 1.08)]][i]
    y = voices(d, r, 16, (135, 240), S, .022, rough=.3, tight=True)
    w = conv(y, field_ir(1.0, 920 + i, slaps=6, dark=2600, tail=.35))[:len(y)]
    return fin(sat(norm(y + norm(w) * .22), 1.8), d, .002, .3)


@snd('ui_page', 4, lv=-26, pack='ui', max=2, gap=.05, jit=.06)
def ui_page(i, r):  # 수첩 한 장을 가볍게 넘긴다
    x = norm(trim(rec(['gse:opengameart/page_turn-3', 'gse:opengameart/page_turn-5', 'gse:rpg-audio/bookFlip2', 'gse:rpg-audio/bookFlip3'][i]), -22))[:secs(.42)]
    y = np.zeros(secs(.42))
    add(y, hp(x, 260), 0, .9)
    add(y, norm(bp(white(secs(.03), r) * expd(secs(.03), .005), 1800, 8000)), 0, .3)
    return fin(y, .42, .001, .18)


@snd('paper', 3, lv=-24, pack='ui', max=2, gap=.08, jit=.05)
def paper(i, r):  # 접힌 지도·편지를 편다
    y = np.zeros(secs(.7))
    add(y, norm(trim(rec('gse:opengameart/paper-%d' % [1, 3, 5][i]), -24))[:secs(.6)], 0, .9)
    add(y, norm(trim(rec('gse:opengameart/paper-%d' % [4, 2, 1][i]), -24))[:secs(.4)], .18, .45)
    return fin(hp(y, 200), .7, .0015, .25)


@snd('radio_beep', 3, lv=-26, pack='signal', max=2, gap=.12, jit=.02)
def radio_beep(i, r):  # 송수화기 단추: 딸깍, 짧은 잡음, 좁은 스피커의 '삑'
    d = [.30, .36, .42][i]
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    add(y, clack(r, .02, (1600, 2700, 4300), tau=.003), 0, .55)
    y += norm(bp(white(n, r), 600, 2800, 2)) * seg(n, [(0, 0), (.012, .30), (d - .05, .22), (d - .02, 0), (d, 0)])
    for k, (a, q, f) in enumerate([((.05, .11, 1020),), ((.05, .07, 1020), (.15, .10, 1020)), ((.05, .07, 1020), (.15, .13, 1280))][i]):
        e = np.clip((t - a) / .004, 0, 1) * np.clip((a + q - t) / .012, 0, 1)
        y += np.tanh(np.sin(2 * np.pi * f * t) * 1.8) * e * .5
    add(y, clack(r, .02, (1900, 3100, 4900), tau=.0025), d - .06, .35)
    return fin(bp(y, 380, 5200, 1), d, .0003, .02)


@snd('chest', 3, lv=-19, pack='signal', max=2, gap=.2, jit=.04)
def chest(i, r):  # 보급 상자: 걸쇠를 풀고 나무 뚜껑이 젖혀지고 안의 통조림이 달그락
    y = np.zeros(secs(1.1))
    add(y, norm(trim(rec('gse:rpg-audio/metalLatch'), -30)), 0, .6)
    add(y, clack(r, .06, (780, 1450, 2500, 3900), tau=.006, tone=.03), 0, .6)
    add(y, lp(norm(trim(rec('gse:rpg-audio/creak%d' % (i + 1)), -28)), 4200, 1)[:secs(.45)], .10, .32)
    k = [.36, .40, .33][i]
    add(y, norm(trim(rec('gse:impact-sounds/impactPlank_medium_00%d' % i))), k, .75)
    add(y, norm(trim(rec('gse:impact-sounds/impactWood_medium_00%d' % (i + 1)))), k + .004, .5)
    for q in range(5):
        add(y, metal(.22, r.uniform(1500, 3100), (1, 1.6, 2.4, 3.3), r.uniform(.05, .16), r), k + .05 + .30 * r.random(), r.uniform(.05, .13))
    return fin(y, 1.1, .0003, .3)


@snd('heal', 2, lv=-21, pack='signal', max=2, gap=.15, jit=.0)
def heal(i, r):  # 붕대를 찢어 감고, 놋그릇처럼 따뜻한 울림 셋
    y = np.zeros(secs(1.5))
    c = norm(hp(trim(rec('gse:rpg-audio/cloth%d' % (i + 1)), -30), 400))[:secs(.42)]
    add(y, c, 0, .6)
    z = white(secs(.16), r)
    add(y, norm(bp(z * np.clip(1 + 2 * norm(lp(white(len(z), r), 160)), 0, 3), 1200, 7000)) * np.linspace(.4, 1, len(z)) * np.linspace(1, 0, len(z)) ** .3, .02, .3)
    for k, f in enumerate([(349.23, 440.0, 523.25), (392.0, 493.88, 587.33)][i]):
        n = secs(1.3)
        t = np.arange(n) / SR
        q = sum(g * np.sin(2 * np.pi * f * m * t) * np.exp(-t / T) for m, g, T in ((1, 1, .5), (1.004, .5, .45), (2.0, .35, .3), (3.01, .16, .18), (4.2, .07, .09)))
        add(y, q * (1 - np.exp(-t / .012)), .10 + .10 * k, .26)
    return fin(y, 1.5, .001, .6)


@snd('buff', 3, lv=-17, pack='crowd', max=2, gap=.2, jit=.03)
def buff(i, r):  # 사기가 오른다: 소리북 두 번에 짧은 기합, 쇠가 가볍게 운다
    import drums
    d = 1.15
    y = np.zeros(secs(d))
    B = drums.buk()
    a, b = norm(B[1][i % 4].mean(1)), norm(B[2][(i + 1) % 4].mean(1))
    add(y, a, 0, .5)
    add(y, b, .15, .95)
    v = voices(.6, r, 10, (140, 230), [(.0, .30, (500, 1000, 2500), AH, 1.04)], .018, rough=.3, tight=True)
    add(y, v, .15, .42)
    add(y, metal(.8, [1480, 1320, 1661][i], (1, 2.0, 2.76, 3.9), .7, r, gains=(1, .5, .3, .15), spread=.002), .155, .07)
    w = conv(y, field_ir(1.0, 940 + i, slaps=5, dark=2400, tail=.35))[:len(y)]
    return fin(sat(norm(y + norm(w) * .15), 1.5), d, .0005, .5)


@snd('mortar_hit', 4, phone=-2, lv=-10, pack='boom2', max=5, gap=.05, jit=.10)
def mortar_hit(i, r):  # 박격포탄이 박힌다: 짧은 바람 소리 끝에 메마른 폭발, 흙이 쏟아진다
    d = [1.9, 1.7, 2.0, 1.8][i]
    y = np.zeros(secs(d))
    m = secs(.045)
    q = np.arange(m) / SR
    add(y, norm(swbp(white(m, r), 2600 - 16000 * q, .5, 256)) * (q / .045) ** 2, 0, .16)
    add(y, boom(r, d - .1, sub=(105, 40, .2, .9), fire=(9000, 230, .07, .2), rumble=(.4, 160, .4), deb=(90, .42, .5), tail=(1500, .42, .5), drive=5.0, dirt=1.1), .045, 1)
    return fade(sat(norm(y), 1.3), .002, .6)


@snd('flare', 2, lv=-21, pack='signal', max=2, gap=.5, jit=.03)
def flare(i, r):  # 조명탄이 터지고 낙하산에 매달려 지지직 탄다
    d = [3.0, 2.6][i]
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    add(y, shift(shots()[(5 + 6 * i) % 18][1], -4), 0, .55)
    add(y, thump(.2, 210, 95, .04, .02), 0, .4)
    z = bp(white(n, r), 1500, 8500, 1) * np.clip(1 + .5 * norm(lp(white(n, r), 26)) * 2, .1, 3)
    y += norm(z) * seg(n, [(0, 0), (.05, .1), (.3, .42), (d * .6, .26), (d, 0)])
    cr = (r.random(n) < .0012) * r.standard_normal(n)
    y += norm(bp(cr, 1800, 9000, 1)) * seg(n, [(0, 0), (.3, .35), (d, 0)])
    w = conv(y, field_ir(1.6, 960 + i, slaps=6, dark=2600, tail=.6))[:n]
    return fin(y + norm(w) * .2, d, .0004, 1.2)


@snd('bullet_slow', 2, lv=-15, pack='slow', max=1, gap=.4, jit=.02, phone=-4)
def bullet_slow(i, r):  # 총알을 따라가는 느린 화면: 공기가 말려들고, 낮게 웅웅거리다가 끝에서 빨려 들어간다
    d = [2.4, 1.8][i]
    n = secs(d)
    t = np.arange(n) / SR
    u = t / d
    spin = 1 + .55 * np.sin(2 * np.pi * np.cumsum(9 + 10 * u) / SR)                           # 탄두가 돈다
    y = norm(swbp(white(n, r), 700 + 900 * u ** 1.5, .8, 512)) * spin * (.35 + .65 * u ** 1.4) * .55
    y += norm(swbp(white(n, r), 3200 + 2600 * u, .35, 512)) * (.2 + .8 * u ** 2) * .16
    f = 92 - 26 * u
    y += np.tanh(osc(f) * 1.6) * (1 - np.exp(-t / .05)) * .42 * (.75 + .25 * np.sin(2 * np.pi * 5.2 * t))
    y += osc(f * 2.02) * .18 * spin
    add(y, thump(.5, 140, 42, .16, .06), 0, .8)
    y *= seg(n, [(0, 0), (.004, 1), (.25, .62), (d - .12, 1), (d - .02, .15), (d, 0)])
    return fin(sat(norm(y), 1.6), d, .002, .03)


@snd('slow_in', 2, lv=-20, pack='slow', max=1, gap=.3, jit=.02, phone=-4)
def slow_in(i, r):  # 시간이 느려진다: 소리가 아래로 빨려 내려간다
    d = [.9, 1.1][i]
    n = secs(d)
    t = np.arange(n) / SR
    z = swbp(white(n, r), 4200 * np.exp(-t / .22) + 160, .9, 256)
    y = norm(z) * np.exp(-t / (d * .42)) * (1 - np.exp(-t / .006))
    y += osc(260 * np.exp(-t / .25) + 48) * np.exp(-t / (d * .5)) * .7
    return fin(sat(norm(y), 1.5), d, .001, .3)


@snd('slow_out', 2, lv=-20, pack='slow', max=1, gap=.3, jit=.02, phone=-4)
def slow_out(i, r):  # 다시 제 빠르기로: 거꾸로 차오르다 툭 끊긴다
    d = [.6, .75][i]
    n = secs(d)
    t = np.arange(n) / SR
    u = t / d
    y = norm(swbp(white(n, r), 260 + 5200 * u ** 3, .9, 256)) * u ** 2.2
    y += osc(50 + 190 * u ** 2.5) * u ** 1.6 * .55
    y *= np.clip((d - t) / .018, 0, 1)
    return fin(sat(norm(y), 1.5), d, .003, .012)


if __name__ == '__main__':
    main()
