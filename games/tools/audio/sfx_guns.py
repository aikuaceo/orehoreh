# 총과 포. 구성: 폭풍파(프리들랜더 파형) + 실제 총성 조각 + 가스 난류 + 몸통 + 낮은 울림 + 쇳소리 + 메아리
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *


def friedlander(n, T, b=1.1):
    t = np.arange(n) / SR
    return (1 - t / T) * np.exp(-b * t / T)


def gun(r, T=.0005, crack=1.0, real=1.0, turb=(.010, 400, 7000, .8), body=(.030, 220, 1500, .9), low=(150, 58, .06, 1.0), drive=3.0, ground=.005, tail=(1.1, 2600, .30, 7, .25), tailg=.5, tilt=0.0, sh=None, res=None, dur=None):
    """T: 폭풍파 양압 시간(총이 클수록 길다). tail=(길이, 밝기, 감쇠, 메아리 수, 간격)"""
    d = dur or (tail[0] + .1)
    n = secs(d)
    nb = secs(.35)
    x = np.zeros(nb)
    # 1. 폭풍파와 땅 반사
    k = secs(max(.004, T * 9))
    p = friedlander(k, T)
    add(x, p, 0, 1.0 * crack)
    add(x, lp(-p, 3500), ground * r.uniform(.85, 1.15), .45 * crack)
    add(x, lp(p, 2200), ground * r.uniform(2.0, 2.8), .28 * crack)
    # 2. 실제 총성에서 온 결
    S = shots()
    f, s = S[(r.integers(len(S)) if sh is None else sh) % len(S)]
    s = shift(s, r.uniform(-2.5, 1.0) - 12 * np.log2(max(.3, T / .0005)) * .55)
    add(x, s, .0002, .9 * real)
    # 3. 가스 난류
    tau, lo, hi, g = turb
    z = bp(white(nb, r), lo, hi, 1) * expd(nb, tau) * (1 - np.exp(-np.arange(nb) / SR / .0006))
    x += norm(z) * g
    # 4. 몸통: 저역 통과가 닫히며 어두워진다
    tau, lo, hi, g = body
    z = swlp(white(nb, r), hi * (.25 + 2.2 * np.exp(-np.arange(nb) / SR / .025)), 1, 256)
    z = hp(z, lo, 1) * expd(nb, tau)
    x += norm(z) * g
    if res:
        for f0, q, g in res:
            x += g * norm(reson(x, f0 * r.uniform(.97, 1.03), q))
    # 5. 낮은 울림
    f0, f1, tau, g = low
    x += pad(thump(.34, f0 * r.uniform(.95, 1.05), f1, tau, .022), nb) * g * .42
    if tilt:
        x = shelf(x, 1800, tilt)
    x = norm(x)
    x = sat(x, drive)
    x = hp(x, 34, 2)
    x = fade(norm(x), .0002, .12)
    y = np.zeros(n)
    add(y, x, 0)
    # 6. 메아리
    td, dark, dec, sl, sp = tail
    src = pad(hp(lp(x, dark * 1.8, 1), max(140, min(330, .14 / T)), 2), nb)
    ir = field_ir(td, int(r.integers(1 << 30)), near=.03, slaps=sl, dark=dark, tail=dec, spread=sp)
    w = conv(src, ir)[:n]
    w = norm(hp(w, 90, 1))
    y[:len(w)] += w * tailg * seg(len(w), [(0, 0), (.012, .3), (.05, 1), (td, 1)])
    return y


def fin(y, d, a=.0002, b=None):
    y = pad(y, secs(d))
    return fade(y, a, b or d * .35)


@snd('rifle', 5, lv=-9.5, pack='guns', max=8, gap=.035, jit=.05)
def rifle(i, r):  # M1 개런드: 굵고 날카로운 한 발, 곧이어 노리쇠가 왕복한다
    y = gun(r, T=.00055, crack=1.0, real=1.0, turb=(.009, 500, 8000, .7), body=(.034, 180, 1900, .95), low=(165, 62, .062, 1.05), drive=3.4, tail=(1.15, 2700, .26, 7, .26), tailg=.42)
    add(y, clack(r, .05, (1300, 2400, 3700, 5200)), .042, .10)
    add(y, clack(r, .05, (1000, 1900, 3100, 4600)), .078, .13)
    return fin(y, 1.2)


@snd('rifle_bolt', 4, lv=-8.5, pack='guns', max=4, gap=.05, jit=.03)
def rifle_bolt(i, r):  # 저격용 볼트액션(M1903A4): 군더더기 없이 단단하고, 산울림이 길다
    y = gun(r, T=.0006, crack=1.15, real=1.0, turb=(.008, 450, 9000, .65), body=(.042, 150, 1700, 1.0), low=(150, 52, .085, 1.25), drive=3.6, tail=(2.4, 2300, .55, 10, .42), tailg=.46)
    return fin(y, 2.5, b=1.2)


def ridge(x, r, d, at=((.33, -.6, 2000, -12), (.60, .55, 1550, -15), (.97, -.3, 1100, -18.5), (1.45, .4, 780, -23)), tail=.62, dark=2100, g=.42):
    """쏜 사람이 듣는 산울림(스테레오): 건너편 능선들이 좌우에서 차례로 대답하고, 어두워지며 골짜기로 퍼진다"""
    n = secs(d)
    src = pad(hp(lp(x, 4200, 1), 230, 2), secs(.35))
    a, b = (pad(conv(src, field_ir(d, int(r.integers(1 << 30)), near=.045, slaps=9, dark=dark, tail=tail, spread=.5)), n) for _ in (0, 1))
    w = np.stack([a * .8 + b * .4, a * .4 + b * .8], 1)                # 좌우가 조금 다른 확산
    y = w / np.abs(w).max() * g * seg(n, [(0, 0), (.015, .25), (.06, 1), (d, 1)])[:, None]
    for t, p, f, v in at:
        t *= r.uniform(.92, 1.1)
        m = secs(.05 + .09 * t)
        e = conv(src, white(m, r) * np.exp(-np.arange(m) / (m * .28)))   # 총소리를 번지게 해 되돌린다
        e = fade(norm(lp(e, f * r.uniform(.88, 1.12), 2)), .008, .1)
        q = (p + 1) * np.pi / 4
        add(y, np.stack([e * np.cos(q), e * np.sin(q)], 1), t, db(v))
    return y


def own(r, d, parts=(), **k):
    """내 어깨에서 나는 한 발: 가운데서 꽉 차게 터지고, 산울림은 넓게 퍼진다"""
    x = gun(r, tail=(.45, 2600, .12, 4, .12), tailg=.16, dur=.55, **k)
    x = carry(x, -3.6)                                                 # 휴대전화에서도 우리 편 총보다 크게 들리게 가운데 소리를 살린다
    for t, m, g in parts:
        add(x, clack(r, .05, m), t, g)
    y = ridge(x, r, d)
    y[:len(x)] += x[:, None]
    for c in (0, 1):                                                   # 땅과 풀숲에서 곧바로 돌아오는 짧은 되튐: 좌우가 다르다
        for _ in range(3):
            add(y[:, c], lp(hp(x[:secs(.12)], 300, 1), 4200, 1), r.uniform(.007, .031), .16)
    return fade(norm(y), .0002, d * .45)


@snd('sniper', 4, lv=-7.5, pack='own', max=3, gap=.08, jit=.03, st=True)
def sniper(i, r):  # M1C 저격소총, 내가 쏜 한 발(스테레오, 산울림 2.4초)
    return own(r, 2.4, ((.042, (1300, 2400, 3700, 5200), .10), (.078, (1000, 1900, 3100, 4600), .13)), T=.00056, crack=1.1, real=1.05, turb=(.011, 520, 8500, .8), body=(.058, 230, 2700, 1.3), low=(150, 50, .10, 1.2), drive=3.8, tilt=1.5)


@snd('sniper_bolt', 4, lv=-7, pack='own', max=2, gap=.1, jit=.03, st=True)
def sniper_bolt(i, r):  # M1903A4 볼트액션, 내가 쏜 한 발: 군더더기 없이 단단하고 더 깊다
    return own(r, 2.6, (), T=.00061, crack=1.2, real=1.05, turb=(.010, 460, 9000, .78), body=(.066, 210, 2500, 1.4), low=(138, 46, .12, 1.3), drive=4.0, tilt=1.5)


@snd('rifle_enemy', 5, lv=-12.5, pack='guns', max=8, gap=.035, jit=.07)
def rifle_enemy(i, r):  # 모신나강: 높고 마른 "땅" 소리, 조금 떨어져서 난다
    y = gun(r, T=.00042, crack=.9, real=1.0, turb=(.012, 700, 6500, .6), body=(.026, 320, 2300, .8), low=(210, 88, .04, .55), drive=2.6, res=[(1150, .06, .32), (720, .07, .2)], tail=(1.35, 2100, .36, 8, .34), tailg=.6, tilt=-2)
    y = lp(y, 7800, 1)
    return fin(y, 1.4)


@snd('carbine', 4, lv=-12, pack='guns', max=6, gap=.035, jit=.06)
def carbine(i, r):  # M1 카빈: 짧고 가벼운 "탁"
    y = gun(r, T=.00034, crack=.95, real=.9, turb=(.006, 700, 9000, .7), body=(.020, 300, 2600, .8), low=(230, 105, .032, .7), drive=2.8, tail=(.7, 2900, .16, 5, .18), tailg=.34, tilt=1.5)
    add(y, clack(r, .04, (1700, 2900, 4400)), .036, .10)
    add(y, clack(r, .04, (1500, 2500, 4000)), .066, .10)
    return fin(y, .75)


@snd('pistol', 4, lv=-12.5, pack='guns', max=4, gap=.05, jit=.06)
def pistol(i, r):  # 권총: 뭉툭한 "퍽"
    y = gun(r, T=.0004, crack=.8, real=.9, turb=(.007, 500, 6000, .6), body=(.024, 260, 1700, .9), low=(260, 120, .030, .8), drive=2.6, tail=(.55, 2400, .13, 4, .14), tailg=.32)
    add(y, clack(r, .04, (2100, 3300, 5100)), .048, .09)
    return fin(y, .6)


def ppsh(r, tail=.16):
    y = gun(r, T=.0003, crack=.9, real=.85, turb=(.0055, 800, 9000, .75), body=(.013, 380, 3000, .75), low=(270, 140, .018, .6), drive=2.6, ground=.0035, tail=(.32, 3000, .08, 3, .08), tailg=.22, tilt=1.0, dur=.4)
    add(y, clack(r, .03, (1900, 3400, 5600), tau=.004), .026, .16)
    return y


@snd('smg', 5, lv=-13.5, pack='guns', max=8, gap=.045, jit=.07)
def smg(i, r):  # PPSh-41 한 발: 짧고 마른 소리. 1초에 15발
    return fin(ppsh(r), .3)


@snd('smg_burst', 4, lv=-12.5, pack='guns2', max=5, gap=.12, jit=.05)
def smg_burst(i, r):  # 따발총 연사 4~7발
    k = [5, 4, 7, 6][i]
    y = np.zeros(secs(k * .066 + .5))
    t = 0.0
    for j in range(k):
        add(y, ppsh(r) * r.uniform(.8, 1.0), t)
        t += .0655 * r.uniform(.95, 1.05)
    w = conv(lp(y, 2600), field_ir(.6, 40 + i, slaps=5, dark=2200, tail=.16))[:len(y)]
    return fin(y + norm(w) * .22, len(y) / SR, b=.3)


def m1919(r, d=.7, tg=.3):
    y = gun(r, T=.0005, crack=1.0, real=.95, turb=(.008, 450, 7500, .75), body=(.024, 170, 1700, 1.0), low=(150, 72, .034, 1.0), drive=3.6, tail=(.6, 2300, .15, 4, .16), tailg=tg, dur=d + .1)
    add(y, clack(r, .05, (650, 1200, 2100, 3300, 5200), tau=.006, tone=.03), .038, .20)
    add(y, clack(r, .05, (800, 1500, 2700, 4400), tau=.005, tone=.03), .082, .16)
    return y


@snd('mg', 5, lv=-11, pack='guns', max=8, gap=.05, jit=.05)
def mg(i, r):  # M1919 한 발: 묵직한 "탕" 과 쇠붙이 왕복 소리. 1초에 7~8발
    return fin(m1919(r), .6)


@snd('mg_burst', 4, lv=-10, pack='guns2', max=5, gap=.15, jit=.04)
def mg_burst(i, r):
    k = [4, 5, 6, 8][i]
    y = np.zeros(secs(k * .128 + 1.0))
    t = 0.0
    for j in range(k):
        add(y, m1919(r, .5, .18) * r.uniform(.86, 1.0), t)
        t += .128 * r.uniform(.97, 1.03)
    w = conv(lp(y, 2200), field_ir(1.0, 60 + i, slaps=6, dark=2000, tail=.24))[:len(y)]
    return fin(y + norm(w) * .3, len(y) / SR, b=.6)


def m2(r, d=1.1, tg=.4):
    y = gun(r, T=.0011, crack=1.1, real=1.0, turb=(.014, 220, 5200, .9), body=(.045, 90, 1100, 1.1), low=(120, 43, .085, 1.5), drive=4.2, tail=(1.0, 1700, .28, 6, .26), tailg=tg, dur=d + .1, tilt=-1)
    add(y, clack(r, .07, (420, 800, 1500, 2600, 4100), tau=.008, tone=.04), .055, .16)
    return y


@snd('mg50', 4, lv=-8, pack='guns', max=6, gap=.06, jit=.04)
def mg50(i, r):  # M2 중기관총 한 발: 느리고 무거운 "쿵"
    return fin(m2(r), 1.0)


@snd('mg50_burst', 3, lv=-7.5, pack='guns2', max=4, gap=.2, jit=.03)
def mg50_burst(i, r):
    k = [3, 4, 5][i]
    y = np.zeros(secs(k * .122 + 1.5))
    t = 0.0
    for j in range(k):
        add(y, m2(r, .7, .2) * r.uniform(.9, 1.0), t)
        t += .122 * r.uniform(.98, 1.03)
    w = conv(lp(y, 1700), field_ir(1.5, 80 + i, slaps=7, dark=1500, tail=.35))[:len(y)]
    return fin(sat(norm(y + norm(w) * .3), 1.5), len(y) / SR, b=.9)


@snd('shot_far', 5, lv=-20, pack='guns', max=6, gap=.05, jit=.12)
def shot_far(i, r):  # 먼 총성: 어둡고 길게 구른다
    y = gun(r, T=.0009, crack=.4, real=.5, turb=(.02, 250, 1800, .5), body=(.05, 140, 900, .8), low=(120, 70, .06, .6), drive=1.5, tail=(1.7, 1100, .42, 11, .45), tailg=1.1)
    y = lp(y, 1500 + 500 * (i % 3), 2)
    return fin(y, 1.7, .004, .9)


@snd('tank_gun', 4, lv=-6, pack='boom', max=3, gap=.1, jit=.04)
def tank_gun(i, r):  # 전차포(76~90mm): 귀를 때리는 폭풍파, 40Hz 로 떨어지는 충격, 포신의 쇳소리, 산울림
    y = gun(r, T=.0042, crack=1.3, real=.8, turb=(.035, 120, 6500, 1.0), body=(.10, 60, 900, 1.2), low=(95, 34, .17, 1.9), drive=5.0, ground=.009, tail=(3.2, 1500, .75, 12, .55), tailg=.55)
    m = metal(.9, 410, (1, 1.52, 2.31, 3.4, 4.9, 6.3), .5, r)
    add(y, bp(m, 300, 5000), .012, .035)
    add(y, clack(r, .12, (380, 760, 1400, 2500), tau=.012, tone=.05), .32, .05)
    return fin(y, 3.3, b=1.8)


@snd('howitzer', 3, lv=-7.5, pack='boom', max=3, gap=.1, jit=.04)
def howitzer(i, r):  # 곡사포 발사(105mm): 전차포보다 둥글고 낮다
    y = gun(r, T=.0055, crack=.9, real=.5, turb=(.05, 90, 3600, .9), body=(.13, 50, 600, 1.2), low=(80, 31, .22, 2.0), drive=4.0, ground=.011, tail=(3.0, 1100, .8, 9, .6), tailg=.6, tilt=-3)
    return fin(y, 3.1, b=1.8)


@snd('mortar_launch', 4, lv=-13, pack='boom', max=5, gap=.06, jit=.08)
def mortar_launch(i, r):  # 박격포: 관 속에서 "통-" 하고 튀어 나간다
    n = secs(.9)
    t = np.arange(n) / SR
    f0 = [118, 128, 108, 122][i] * r.uniform(.98, 1.02)
    f = f0 * (1 + .55 * np.exp(-t / .018))
    y = np.zeros(n)
    for k, g, q in ((1, 1.0, .10), (2.02, .55, .07), (3.05, .42, .05), (4.1, .22, .035), (5.2, .13, .028)):
        y += g * np.sin(2 * np.pi * np.cumsum(f * k) / SR) * np.exp(-t / q)
    y *= 1 - np.exp(-t / .0025)
    puff = bp(white(n, r), 250, 2600, 1) * np.exp(-t / .045) * (1 - np.exp(-t / .004))
    y = y * .9 + norm(puff) * .55
    y += pad(metal(.6, 910, (1, 1.61, 2.43, 3.9), .28, r), n) * .05
    y += pad(shift(shots()[int(r.integers(18))][1], -9), n) * .4
    y = sat(norm(y), 2.2)
    w = conv(y, field_ir(.9, int(r.integers(1 << 30)), slaps=5, dark=1500, tail=.22))[:n]
    return fin(y + norm(w) * .28, .9, .0005, .5)


@snd('shell_whistle', 4, lv=-17, pack='boom', max=3, gap=.15, jit=.08)
def shell_whistle(i, r):  # 떨어지는 포탄: 높은 휘파람이 낮아지며 가까워진다(끝에 폭발음을 이어 부른다)
    d = [1.5, 1.8, 1.25, 1.6][i]
    n = secs(d)
    t = np.arange(n) / SR
    u = t / d
    f = 2350 * (1 - .10 * i) * (1 - .62 * u ** 1.7)
    f *= 1 + .006 * lp(white(n, r), 9) * 60 * .2
    a = .06 + .94 * u ** 2.2
    tone = osc(f) + .35 * osc(f * 2.01) + .12 * osc(f * 3.02)
    nz = swbp(white(n, r), f * 1.05, .35, 1024)
    air = swlp(white(n, r), 900 + 3500 * u, 1)
    y = norm(tone * (1 + .25 * np.sin(2 * np.pi * (23 + 6 * i) * t))) * .42 + norm(nz) * .55 + norm(air) * .28
    return fade(y * a, .12, .012)


@snd('rocket', 3, lv=-10, pack='boom', max=3, gap=.1, jit=.05)
def rocket(i, r):  # 바주카: 펑 하는 점화 뒤에 쉬익 멀어지는 로켓
    d = 1.25
    n = secs(d)
    t = np.arange(n) / SR
    y = pad(gun(r, T=.0011, crack=.8, real=.6, turb=(.02, 200, 5500, .9), body=(.05, 120, 1100, 1.0), low=(130, 55, .06, 1.1), drive=3.2, tail=(1.0, 1900, .22, 5, .25), tailg=.3), n)
    fc = 5200 * np.exp(-t / .5) + 500
    j = swbp(white(n, r), fc, 1.9, 1024)
    env = (1 - np.exp(-t / .018)) * np.exp(-t / .30)
    flut = 1 + .35 * lp(white(n, r), 60) * 9
    y = y * .85 + norm(j * env * np.clip(flut, .3, 2)) * .8
    w = conv(y, field_ir(1.0, 90 + i, slaps=5, dark=1800, tail=.25))[:n]
    return fin(sat(norm(y + norm(w) * .2), 1.6), d, b=.6)


@snd('ricochet', 5, lv=-20, pack='hits', max=3, gap=.09, jit=.10)
def ricochet(i, r):  # 도비탄: 맞는 "딱" 뒤로 회전하는 탄의 "피이잉"
    d = [.75, .9, .6, 1.0, .7][i]
    n = secs(d)
    t = np.arange(n) / SR
    f0, f1 = [(4200, 1700), (3400, 1250), (5200, 2300), (2900, 1500), (4700, 1400)][i]
    f = f1 + (f0 - f1) * np.exp(-t / (d * .42))
    f *= 1 + .012 * np.sin(2 * np.pi * (75 + 25 * i) * t)
    a = np.exp(-t / (d * .27)) * (1 - np.exp(-t / .006))
    am = 1 + .5 * np.sin(2 * np.pi * (120 + 30 * i) * t * (1 - .35 * t / d))
    y = (osc(f) + .3 * osc(f * 2.02) + .15 * osc(f * 2.9)) * a * am * .5
    y += norm(swbp(white(n, r), f, .25, 512) * a) * .4
    add(y, click(r, .02, 1500, 12000, .002), 0, .9)
    add(y, metal(.15, 2600, (1, 1.7, 2.6), .06, r), 0, .12)
    w = conv(y, field_ir(.6, 120 + i, slaps=4, dark=3500, tail=.14))[:n]
    return fin(y + norm(w) * .2, d, b=d * .5)


@snd('bullet_flyby', 6, lv=-17, pack='hits', max=5, gap=.05, jit=.10)
def bullet_flyby(i, r):  # 귀 옆을 스치는 총알: 초음속 "딱" + 짧은 바람 소리
    d = .32
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    t0 = .012
    k = secs(.00024)
    N = np.linspace(1, -1, k)
    add(y, N, t0, 1.0)
    add(y, -lp(N, 6000), t0 + .0021 * r.uniform(.8, 1.4), .4)
    y = lp(y, 13000, 1)
    c = t - t0
    f = np.where(c < 0, 5200, 5200 * np.exp(-np.maximum(c, 0) / .05) + 900)
    a = np.where(c < 0, np.exp(c / .004), np.exp(-np.maximum(c, 0) / [.03, .045, .022, .06, .035, .05][i]))
    z = swbp(white(n, r), f, [.9, 1.3, .6, 1.1, 1.6, .7][i], 256)
    y = y * [1, .85, 1, .6, .3, 0.0][i] + norm(z * a) * [.45, .6, .35, .7, .8, .9][i]
    if i >= 4:  # 느린 탄: "쉭"
        y = lp(y, 9000)
    return fin(norm(y), d, b=.12)


@snd('garand_ping', 3, lv=-19, pack='mech', max=2, gap=.1, jit=.02)
def garand_ping(i, r):  # 개런드 클립이 튀어나오는 "핑"
    y = metal(1.0, 3520, (1, 1.337, 1.86, 2.41, 3.02, 3.9), .85, r, gains=(1, .55, .42, .3, .2, .1), spread=.006)
    y *= 1 + .12 * np.sin(2 * np.pi * 7.5 * np.arange(len(y)) / SR)
    y += pad(clack(r, .04, (1900, 3300, 5200)), len(y)) * .5
    add(y, metal(.35, 2900, (1, 1.61, 2.3), .2, r), .16 + .04 * i, .16)
    return fin(norm(y), .95, .0002, .4)


@snd('bolt_open', 3, lv=-21, pack='mech', max=2, gap=.08, jit=.04)
def bolt_open(i, r):  # 노리쇠를 올려 뒤로: 철컥-드르륵-탁
    y = np.zeros(secs(.42))
    add(y, clack(r, .06, (1100, 2100, 3400, 5000)), .0, .7)
    s = secs(.13)
    z = bp(white(s, r), 1500, 6500) * np.sin(np.pi * np.arange(s) / s) ** .7 * (1 + .6 * np.sin(2 * np.pi * 95 * np.arange(s) / SR))
    add(y, norm(z), .075, .22)
    add(y, clack(r, .09, (620, 1250, 2200, 3600, 5400), tone=.03), .20 + .01 * i, 1.0)
    add(y, metal(.2, 3800, (1, 1.5, 2.2), .12, r), .215 + .01 * i, .10)
    return fin(norm(y), .42, b=.12)


@snd('bolt_close', 3, lv=-21, pack='mech', max=2, gap=.08, jit=.04)
def bolt_close(i, r):  # 밀어 넣고 잠근다: 드륵-철컥
    y = np.zeros(secs(.38))
    s = secs(.11)
    z = bp(white(s, r), 1300, 6000) * np.sin(np.pi * np.arange(s) / s) * (1 + .6 * np.sin(2 * np.pi * 110 * np.arange(s) / SR))
    add(y, norm(z), .0, .22)
    add(y, clack(r, .08, (700, 1400, 2500, 4100)), .11 + .008 * i, .85)
    add(y, clack(r, .07, (900, 1750, 2900, 4700, 6400), tone=.03), .19 + .01 * i, 1.0)
    return fin(norm(y), .38, b=.12)


@snd('mag_in', 3, lv=-21, pack='mech', max=2, gap=.08, jit=.05)
def mag_in(i, r):  # 클립·탄창을 끼운다
    y = np.zeros(secs(.42))
    x = trim(rec('gse:opengameart/reload-%d' % [2, 3, 4][i]))
    if i == 0:
        x = x[secs(.86):]
    add(y, norm(x), 0, .8)
    add(y, clack(r, .09, (520, 1050, 1900, 3200, 5200), tau=.008, tone=.03), .14, .9)
    add(y, norm(thump(.08, 170, 95, .02)), .14, .35)
    return fin(norm(y), .42, .0005, .12)


@snd('shell_case', 4, lv=-27, pack='mech', max=4, gap=.05, jit=.12)
def shell_case(i, r):  # 놋쇠 탄피가 돌밭에 떨어져 몇 번 튀고 구른다
    d = .85
    y = np.zeros(secs(d))
    f0 = [4150, 3700, 4700, 2900][i]
    t, gap, g = .0, [.17, .14, .15, .19][i], 1.0
    k = 0
    while t < d - .12 and g > .03:
        m = metal(.22, f0 * r.uniform(.985, 1.015), (1, 1.52, 2.17, 2.74, 3.5), r.uniform(.07, .19), r, gains=[r.uniform(.3, 1) for _ in range(5)])
        add(y, norm(m), t, g * .8)
        add(y, click(r, .006, 2500, 13000, .0009), t, g * .5)
        add(y, norm(bp(white(secs(.02), r) * expd(secs(.02), .003), 700, 3000)), t, g * .25)
        t += gap * r.uniform(.9, 1.1)
        gap = max(.022, gap * .66)
        g *= r.uniform(.5, .68) if k < 3 else .8
        k += 1
    return fin(y, d, .0002, .3)


if __name__ == '__main__':
    main()
