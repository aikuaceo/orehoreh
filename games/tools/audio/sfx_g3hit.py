# 3번 게임의 맞는 소리 넷: 칼이 솜옷을 치는 '착'(hit_cut, hit_cut_big), 발등이 누빈 가슴을 치는 '탁'(hit_kick, hit_kick_big)
#   python -I sfx_g3hit.py            만들기(네 가지, 그림은 art/sound/chk/sfx_g3hit.png)
#   python -I sfx_g3hit.py hit_cut    하나만
#   python -I pack.py g3hit           shared/sfx/p_g3hit.mp3 하나로 묶고 목록에 더한다
#   python -I mixsim.py               싸움 곡 위에 얹어 음악보다 얼마나 크게 들리는지 잰다
# 왜 새로 만들었나: 전화기 스피커는 380Hz 아래를 거의 내지 못한다. 예전 소리(hit_body, kick_hit)는 힘이 그 아래에 몰려 있어 음악에 묻혔다.
# 그래서 힘의 대부분을 1~6kHz 의 짧은 첫소리에 두고, 몸통(120~300Hz)은 조금만 받친다. 7kHz 위는 덜어 내어 귀가 따갑지 않게 한다.
# 첫소리는 0.02초쯤 고르게 버티다가 뚝 끊긴다. 뾰족한 한 점보다 같은 봉우리에서 음량이 훨씬 크게 재어지고, 끝을 닫아 '착', '탁' 의 받침처럼 들리게 하려는 것이다.
# 여기 적힌 것은 모두 재어서 맞춘 값이다. 아직 사람 귀로 들어 보지는 않았다. 놀이에서 부르는 크기는 mixsim.py 의 CALL 에 적어 두었다(놀이 코드에는 따로 옮겨 적어야 한다). 거기에 pack.py 의 HIT 배만큼 더 커져 제 길로 나간다.
# 1번·2번 게임도 hit_body 와 melee_hit 를 쓰므로 그 소리와 파일은 그대로 두고, 이름과 묶음을 새로 냈다.
# 피 튀는 느낌의 소리는 넣지 않는다. 두꺼운 솜옷이 터지고 눌리는 소리뿐이다.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *


def K(n, i):
    return 'gse:impact-sounds/%s_00%d' % (n, i)


def fin(y, d, a=.0003, b=.08):
    return fade(norm(pad(hp(y, 45, 2), secs(d))), a, b)      # 아주 낮은 떨림과 한쪽 쏠림(DC)을 걷고, 앞뒤 끝을 0 으로 맺는다


def loud(x, L):
    """가장 센 순간의 크기를 L(dB)에 맞춘다. 켜마다 몫을 눈에 보이게 적으려고 쓴다"""
    return x * db(L - lmax(pad(x, max(len(x), secs(.15)))))


def put(y, x, at=0):
    add(y, x, at, 1.0)


def band(r, n, lo, hi, hold, tau, att=.0003):
    """한 띠의 잡음: 곧바로 서서(att) hold 초 버티다가 tau 로 뚝 떨어진다. 높은 띠를 먼저 끊으면 소리가 위에서 아래로 내려앉는다"""
    t = np.arange(n) / SR
    e = (1 - np.exp(-t / att)) * np.where(t < hold, 1.0, np.exp(-np.maximum(t - hold, 0) / tau))
    return bp(white(n, r), lo, hi, 2) * e


def rip(r, n, depth, step=(.003, .006), tau=.0018):
    """솜옷의 올이 잇달아 끊기는 떨림: 1 과 (1-depth) 사이를 고르지 않게 오르내리는 곱수. 3~6ms 마다 다시 튄다. 0 이면 매끈한 '탁'"""
    t = np.arange(n) / SR
    g = np.zeros(n)
    at = 0.0
    while at < .07:
        g = np.maximum(g, np.where(t >= at, np.exp(-np.maximum(t - at, 0) / tau), 0))
        at += r.uniform(*step)
    return 1 - depth * (1 - g)


def tick(n, f0, cyc=2.0):
    """날이나 발등이 닿는 바로 그 한 점: 두 번 떨고 마는 아주 짧은 떨림. 첫 1ms 안에 봉우리에 닿게 해 준다"""
    m = max(4, secs(cyc / f0))
    return pad(np.sin(2 * np.pi * f0 * np.arange(m) / SR) * np.sin(np.pi * np.arange(m) / m) ** 2, n)


def press(y, drive=3.0, top=6200):
    """봉우리를 둥글게 누른다(같은 크기에서 봉우리가 낮아진다). 가장 센 8ms 의 고른 세기를 잣대로 삼아, 잡음이 어쩌다 튄 한 점에 휘둘리지 않고 변주마다 똑같이 눌린다.
    누르면서 생긴 7kHz 위는 덜어 내고, 덜어 내며 다시 솟은 끝만 한 번 더 살짝 누른다"""
    y = lp(y, top, 4)
    k = secs(.008)
    ref = 2 * np.sqrt(np.convolve(y ** 2, np.ones(k) / k, 'same').max())
    return lp(sat(lp(sat(y / ref, drive), top, 4), 1.3), 9000, 2)


def body(name, i, tau):
    """녹음한 주먹질에서 앞의 빈 자리를 떼고 몸통 울림만 짧게 쓴다"""
    p = trim(rec(K(name, i)), thr=-18, pre=.001)
    return p * expd(len(p), tau)


def trail(r, n, lo, hi, tau, at, rise=.004, order=1):
    """솜옷이 스치고 솜이 꺼지며 남는 고른 잡음 꼬리. 첫소리가 닫힐 즈음(at 초)부터 올라온다"""
    t = np.arange(n) / SR - at
    return bp(colored(n, r, -.6), lo, hi, order) * np.exp(-np.maximum(t, 0) / tau) * np.clip(t / rise, 0, 1)


# ------------------------------------------------ 칼: 솜 누빈 겨울 군복을 친다
@snd('hit_cut', 5, lv=-13, pack='g3hit', max=6, gap=.045, jit=.10, phone=-1.5)
def hit_cut(i, r):  # 날이 닿는 'ㅊ'(3~6kHz)이 먼저 끊기고 'ㅏ'(2~3.6kHz)가 0.016초 버티다 닫힌다. 눌리는 솜의 '턱' 과 몸통은 그 안에 짧게 든다
    d = .16
    f = [1, .94, 1.06, .97, 1.03][i]
    n = secs(d)
    y = np.zeros(n)
    put(y, loud(band(r, n, 3200 * f, 5800 * f, .005, .003, .00025), -11.5))          # 날이 솜옷에 닿는 첫소리
    put(y, loud(band(r, n, 1900 * f, 3600 * f, .016, .003, .0006), -10.5))           # 솜옷이 갈라지는 '착'(전화기에서 가장 잘 들리는 띠)
    put(y, loud(band(r, n, 750 * f, 1900 * f, .012, .004, .001), -14.5))
    put(y, loud(band(r, n, 400 * f, 1100 * f, .009, .005, .001), -15.5))             # 두꺼운 솜이 눌리는 '턱'. 전화기에서는 이것이 무게다
    put(y, loud(thump(.06, 250 * f, 150 * f, .008, .006, att=.001), -20.5))          # 몸통(150~250Hz)은 조금만, 짧게
    put(y, loud(body('impactPunch_medium', i, .015), -27))
    put(y, loud(trail(r, n, 850, 1900, .028, .018, .004, 2), -31))                   # 스치는 솜옷이 아주 작게 남는다
    y += tick(n, 3600 * f) * np.abs(y).max() * .7
    return fin(press(y, 3.0) * rip(r, n, .32), d, .0003, .07)


@snd('hit_cut_big', 4, lv=-10.5, pack='g3hit', max=5, gap=.05, jit=.08, phone=-1.5)
def hit_cut_big(i, r):  # 크게 베거나 띄울 때: 더 길게 찢기고('촤악') 더 낮고 굵게 눌린다. 터져 나온 솜이 짧게 남는다
    d = .30
    f = [1, .94, 1.05, .97][i]
    n = secs(d)
    y = np.zeros(n)
    put(y, loud(band(r, n, 2900 * f, 5600 * f, .007, .004, .00025), -11.5))
    put(y, loud(band(r, n, 1700 * f, 3400 * f, .022, .004, .0006), -10.5))           # 길게 갈라지는 '촤악'
    put(y, loud(band(r, n, 680 * f, 1800 * f, .020, .006, .001), -14))
    put(y, loud(band(r, n, 360 * f, 1000 * f, .016, .009, .001), -14.5))             # 굵게 눌리는 솜
    put(y, loud(thump(.14, 210 * f, 105 * f, .024, .012, att=.001), -16.5))          # 몸통(105~210Hz)
    put(y, loud(body('impactPunch_heavy', i, .04), -23))
    put(y, loud(trail(r, n, 500, 2000, .045, .024, .010, 2), -27))                   # 터져 나온 솜과 먼지
    y += tick(n, 3200 * f) * np.abs(y).max() * .7
    return fin(press(y, 3.0) * rip(r, n, .38, (.0035, .0065), .0022), d, .0003, .14)


# ------------------------------------------------ 발: 솜 누빈 가슴을 발등으로 찬다
@snd('hit_kick', 4, lv=-12.5, pack='g3hit', max=6, gap=.045, jit=.10, phone=-1.5)
def hit_kick(i, r):  # kick_hit 에서 낮은 몸통을 줄이고, 발등이 닿는 '탁'(1.1~4.5kHz)을 앞세웠다. 칼보다 낮고 매끈하며(올이 끊기는 떨림이 없다), 솜이 푹 꺼지는 소리가 뒤를 받친다
    d = .22
    f = [1, .95, 1.05, .975][i]
    n = secs(d)
    y = np.zeros(n)
    put(y, loud(band(r, n, 1600 * f, 4500 * f, .004, .003, .00025), -11))            # 발등이 닿는 'ㅌ'
    put(y, loud(band(r, n, 1100 * f, 2600 * f, .012, .005, .0005), -11.5))           # '탁'
    put(y, loud(band(r, n, 450 * f, 1250 * f, .008, .010, .0008), -13.5))            # 솜과 무명이 눌린다
    put(y, loud(thump(.14, 150 * f, 70 * f, .022, .012, att=.0012), -22))            # 몸통(70~150Hz)
    put(y, loud(thump(.09, 262 * f, 150 * f, .016, .009, att=.0008), -21))           # 가슴의 빈 속
    put(y, loud(body('impactPunch_heavy', [1, 3, 4, 0][i], .03), -28))
    put(y, loud(trail(r, n, 560, 2100, .032, .012, .004, 2), -23.5))                 # 솜이 푹 꺼지는 '퍽'. 전화기에서는 낮은 몸통 대신 이것이 둔탁함을 낸다
    y += tick(n, 2600 * f) * np.abs(y).max() * .7
    return fin(press(y, 3.0, 5800), d, .0003, .09)


@snd('hit_kick_big', 3, lv=-10, pack='g3hit', max=5, gap=.05, jit=.08, phone=-1.5)
def hit_kick_big(i, r):  # 마무리 발질: 더 굵은 '탁' 과 깊은 몸통, 솜옷이 한 번 출렁인다
    d = .32
    f = [1, .94, 1.05][i]
    n = secs(d)
    y = np.zeros(n)
    put(y, loud(band(r, n, 1400 * f, 4200 * f, .005, .004, .00025), -11))
    put(y, loud(band(r, n, 950 * f, 2400 * f, .018, .006, .0005), -11.5))            # 굵은 '탁'
    put(y, loud(band(r, n, 400 * f, 1150 * f, .014, .012, .0008), -13))
    put(y, loud(thump(.20, 140 * f, 58 * f, .036, .018, att=.0012), -17.5))          # 깊은 몸통(58~140Hz)
    put(y, loud(thump(.12, 250 * f, 130 * f, .020, .011, att=.0008), -18.5))
    put(y, loud(body('impactPunch_heavy', [2, 0, 3][i], .05), -25))
    put(y, loud(trail(r, n, 520, 2000, .048, .018, .008, 2), -21))                   # 솜옷이 출렁이며 내뱉는 바람
    y += tick(n, 2300 * f) * np.abs(y).max() * .7
    return fin(press(y, 3.0, 5800), d, .0003, .14)


if __name__ == '__main__':
    main()
