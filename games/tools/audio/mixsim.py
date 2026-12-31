# 3번 게임의 맞는 소리를 싸움 곡 위에 얹어, 놀이 속 크기 그대로 견준다. 귀로 듣기 전에 숫자로 먼저 본다(놀이 코드는 건드리지 않는다)
#   python -I mixsim.py                    예전 소리와 새 소리를 아래 CALL 값으로 견준다
#   python -I mixsim.py hit_cut=.9 hit_kick=.7 layer=.6    부르는 값을 바꿔 본다(이름=값. layer 는 겹치는 둘째 소리)
#   python -I mixsim.py --scan             부르는 값을 바꿔 가며 표를 낸다(값을 고를 때)
#   python -I mixsim.py --out <폴더>       들어 볼 파일(예전/새것, 12초, mp3)을 그 폴더에 쓴다. 폴더를 안 적으면 art/sound/mixsim
#   python -I mixsim.py --nolim            효과음 누르개 흉내를 빼고 빨리 본다
# 놀이 속 크기(shared/audio.js): 효과음 = 조각 x 목록의 vol x 부르는 값 x 효과음 길(.9). 음악 = 파일 x 음악 길(.7). 마지막에 둘 다 x 전체(.9)
#   맞는 소리는 한 줄짜리(모노)라 두 스피커에서 똑같이 난다. 그래서 음량은 두 줄을 더해 잰다(음악과 같은 잣대). 조각 하나만 잰 값(목록의 lv)보다 3dB 크게 나온다
#   목록에 hit 가 적힌 소리(주인공이 맞힌 소리 넷)는 누르개를 거치지 않는 제 길로 나가고, 그 길에서 hit 배 커진다. 그동안 음악은 3dB 물러선다(여기서는 물러서지 않은 음악과 견준다. 실제로는 3dB 더 벌어진다)
#   놀이가 실제로 섞은 소리에서 재려면 test/g3_mix.mjs 로 받아 적고 mixrec.py 로 잰다
#   그 밖의 효과음 길에는 누르개가 있다(-8dB 부터, 6:1). 음악은 거치지 않는다. 다 더한 값이 -1dBFS 를 넘으면 마지막의 둥근 누름이 일한다
# 재는 것: K 가중 50ms 음량(dsp.lmax 와 같은 잣대). 음악은 가장 큰 12초 토막. 맞는 소리는 1초에 6번, 변주를 돌려 가며, 놀이와 같은 빠르기 흔들림
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *

MUSIC, MUSV, SFXV, MASTER = 'g3_battle', .7, .9, .9
PASS, PER = 12.0, 1 / 6.0
PHONE = 380                                    # 전화기 스피커가 거의 못 내는 낮은 소리의 위 끝(Hz). phone.py 와 같다
SWORD, KICK = (.9, 1.15), (.92, 1.12)          # 놀이가 주는 빠르기: field.js .9+rand*.25, skills_muin/play.js .92+rand*.2
# 부르는 값. 예전 것은 g3 코드에 적힌 그대로, 새것은 이 도구로 고른 값(놀이 코드에는 사람이 옮겨 적는다)
CALL = {'hit_cut': .80, 'hit_cut_big': .85, 'hit_kick': .80, 'hit_kick_big': .85, 'layer': .50}     # layer = 여섯 넘게 맞았을 때 0.03초 뒤에 겹치는 둘째 소리(빠르기 .8)
OLD = [('예전 칼 보통', 'hit_body', .45, SWORD), ('예전 칼 크게', 'melee_hit', .70, SWORD), ('예전 발 보통', 'kick_hit', .50, KICK), ('예전 발 크게', 'kick_hit', .80, KICK)]
NEW = [('새 칼 보통', 'hit_cut', SWORD), ('새 칼 크게', 'hit_cut_big', SWORD), ('새 발 보통', 'hit_kick', KICK), ('새 발 크게', 'hit_kick_big', KICK)]
REF = [('사신무', 'sasin', 1.0), ('큰 칼 휘두름', 'sword_heavy', .75), ('칼 휘두름', 'sword_slash', .42), ('발 휘두름', 'kick_whoosh', .55), ('발 휘두름(마무리)', 'kick_whoosh', .85)]
MAN = json.load(open(os.path.join(G, 'shared', 'audio.json')))
_pk = {}


def clips(name):
    """목록(audio.json)의 자리대로 묶음에서 조각을 잘라 온다. audio.js 의 cut() 과 같다"""
    d = MAN['sfx'][name]
    f = d['files'][0]
    if f not in _pk:
        _pk[f] = decode(os.path.join(G, 'shared', f), ch=1)[:, 0]
    b = _pk[f]
    o = .0251 if d.get('len') and len(b) / SR - d['len'] > .0125 else 0       # 푸는 쪽이 앞에 빈 자리를 남겼을 때(audio.js 의 lead)
    return [b[secs(a + o):secs(a + o) + secs(l)] for a, l in d['cuts']], d


def lev(d):
    """목록에 적힌 크기 x 타격 길의 배수 x 효과음 길"""
    return d.get('vol', 1) * d.get('hit', 1) * SFXV


def play(c, rate):
    """빠르기를 바꿔 읽는다(브라우저처럼 두 표본 사이를 곧게 잇는다)"""
    return np.interp(np.arange(int(len(c) / rate)) * rate, np.arange(len(c)), c)


def one(L, d, rr, r, k):
    return play(L[k % len(L)], r.uniform(*rr) * (1 + (r.random() - .5) * d.get('jitter', .06)))


def track(name, call, rr, r, dur=PASS, per=PER):
    """1초에 6번, 변주를 돌려 가며 놓은 맞는 소리만의 줄(효과음 길을 나온 크기)과 놓은 자리들"""
    L, d = clips(name)
    y = np.zeros(secs(dur) + SR)
    at, t, k = [], .06, 0
    while t < dur - .45:
        s = secs(t + r.uniform(-.015, .015))
        c = one(L, d, rr, r, k)
        y[s:s + len(c)] += c
        at.append(s)
        k += 1
        t += per
    return y[:secs(dur)] * call * lev(d), at


def two(x):
    return x if x.ndim == 2 else np.stack([x, x], 1)


def mom(x, win=.05, hop=.01):
    """K 가중 50ms 음량을 0.01초마다(두 줄을 더한다)"""
    p = (kweight(two(x)) ** 2).sum(1)
    b, h = secs(win), secs(hop)
    c = np.concatenate([[0], np.cumsum(p)])
    i = np.arange(0, len(p) - b + 1, h)
    return -0.691 + 10 * np.log10((c[i + b] - c[i]) / b + 1e-12)


BANDS = [('온 띠', lambda x: x), ('전화기', lambda x: hp(x, PHONE, 4)), ('1~5kHz', lambda x: bp(x, 1000, 5000, 4))]


def at_hits(y, at, mus_m, hop=.01, win=.05):
    """맞는 순간마다: 그 소리의 가장 큰 50ms 음량, 그리고 바로 그 50ms 의 음악 음량"""
    m = mom(y)
    h, b = secs(hop), secs(win)
    H, Mu = [], []
    for s in at:
        a, e = max(0, (s - b) // h + 1), min(len(m), (s + secs(.09)) // h + 1)
        j = a + int(np.argmax(m[a:e]))
        H.append(m[j])
        Mu.append(mus_m[min(j, len(mus_m) - 1)])
    return np.array(H), np.array(Mu)


def loudest(x, dur):
    """가장 큰 dur 초 토막의 시작(초). 0.5초씩 옮겨 가며 K 가중 평균 세기를 견준다"""
    p = (kweight(x) ** 2).sum(1)
    c = np.concatenate([[0], np.cumsum(p)])
    i = np.arange(0, len(p) - secs(dur), secs(.5))
    return float(i[np.argmax(c[i + secs(dur)] - c[i])]) / SR


def pair(n1, c1, rr, n2, c2, rate2, delay, r, n=160):
    """첫 소리에 둘째 소리를 delay 초 뒤에 겹쳤을 때: 첫 소리만일 때보다 커진 만큼(dB)의 가운데 값, 겹친 것의 음량(온 띠, 전화기), 봉우리의 가장 높은 값(dBFS)과 첫 소리만의 봉우리"""
    (L1, d1), (L2, d2) = clips(n1), clips(n2)
    O = []
    for t in range(n):
        y = np.zeros(secs(.9))
        a = one(L1, d1, rr, r, t) * c1 * lev(d1)
        y[secs(.01):secs(.01) + len(a)] += a
        l1, p1 = lmax(two(y)), np.abs(y).max()
        b = play(L2[int(r.integers(len(L2)))], rate2 * (1 + (r.random() - .5) * d2.get('jitter', .06))) * c2 * lev(d2)
        y[secs(.01 + delay):secs(.01 + delay) + len(b)] += b
        O.append((lmax(two(y)) - l1, lmax(two(y)), lmax(two(hp(y, PHONE, 4))), np.abs(y).max(), p1))
    O = np.array(O)
    return float(np.median(O[:, 0])), float(np.median(O[:, 1])), float(np.median(O[:, 2])), todb(O[:, 3].max()), todb(O[:, 4].max())


# ---------------------------------------------------------------- 효과음 길의 누르개(어림)
class Limiter:
    """audio.js 가 효과음 길에 건 누르개(DynamicsCompressorNode: -8dB, 무릎 6, 6:1, 3ms/120ms)와 그 뒤의 되돌림(1/1.381)을 흉내 낸다.
    크로미움의 셈법을 기억에 의지해 옮긴 어림이다. 정적 곡선만은 스스로 확인한다: 이 값들에서 제 올림이 1.381 배로 나와야 audio.js 의 숫자와 맞는다"""

    def __init__(self, thr=-8.0, knee=6.0, ratio=6.0, att=.003, rel=.12):
        self.T, self.KT, self.sl, self.thr, self.knee = db(thr), db(thr + knee), 1 / ratio, thr, knee
        dB = lambda v: 20 * np.log10(np.maximum(v, 1e-9))
        self.dB = dB
        lo, hi, k = .1, 10000., 5.
        for _ in range(15):                                                   # 무릎 끝의 기울기가 1/ratio 가 되는 k 를 반씩 좁혀 찾는다
            v, v2 = self.KT, self.KT * 1.001
            if (dB(self.kc(v2, k)) - dB(self.kc(v, k))) / (dB(v2) - dB(v)) < self.sl:
                hi = k
            else:
                lo = k
            k = math.sqrt(lo * hi)
        self.k = k
        self.yKT = float(dB(self.kc(self.KT, k)))
        self.makeup = float(1 / self.curve(np.array([1.0]))[0]) ** .6
        self.att, self.rel = max(.001, att) * SR, rel * SR

    def kc(self, v, k):
        return np.where(v < self.T, v, self.T + (1 - np.exp(-k * (v - self.T))) / k)

    def curve(self, v):
        """들어온 크기 -> 나갈 크기(정적 곡선): 문턱까지 그대로, 무릎에서 휘고, 그 위는 6:1"""
        return np.where(v < self.KT, self.kc(v, self.k), 10 ** ((self.yKT + self.sl * (self.dB(v) - (self.thr + self.knee))) / 20))

    def run(self, x, trim=1 / 1.381):
        a = np.abs(x)
        at = np.where(a <= 1e-4, 1.0, self.curve(a) / np.maximum(a, 1e-9))
        rel = 10 ** ((np.maximum(2.0, -self.dB(at)) / (.0025 * SR)) / 20) - 1   # 재는 값이 되돌아가는 빠르기
        y1, y2, y3, y4 = (self.rel * z for z in (.09, .16, .42, .98))          # 많이 눌렸을수록 빨리 풀린다(크로미움의 네 점 곡선)
        kA = .9999999999999998 * y1 + 1.8432219684323923e-16 * y2 - 1.9373394351676423e-16 * y3 + 8.824516011816245e-18 * y4
        kB = -1.5788320352845888 * y1 + 2.3305837032074286 * y2 - .9141194204840429 * y3 + .1623677525612032 * y4
        kC = .5334142869106424 * y1 - 1.272736789213631 * y2 + .9258856042207512 * y3 - .18656310191776226 * y4
        kD = .08783463138207234 * y1 - .1694162967925622 * y2 + .08588057951595272 * y3 - .00429891410546283 * y4
        kE = -.042416883008123074 * y1 + .1115693827987602 * y2 - .09764676325265872 * y3 + .028494263462021576 * y4
        n = len(x)
        g = np.ones(n)
        det, cg, mx = 1.0, 1.0, -1.0
        at, rel = at.tolist(), rel.tolist()
        hp2 = math.pi / 2
        for i0 in range(0, n, 32):
            sc = math.asin(min(1.0, max(1e-6, det))) / hp2
            diff = 20 * math.log10(max(cg, 1e-9) / sc)
            if sc > cg:                                                       # 풀리는 중
                mx = -1.0
                u = .25 * (min(0.0, max(-12.0, diff)) + 12)
                rate = 10 ** ((5 / (kA + kB * u + kC * u * u + kD * u ** 3 + kE * u ** 4)) / 20)
            else:                                                             # 누르는 중
                mx = max(mx, diff)
                rate = 1 - (.25 / max(.5, mx)) ** (1 / self.att)
            for i in range(i0, min(n, i0 + 32)):
                v = at[i]
                det = det + (v - det) * rel[i] if v > det else v
                if det > 1.0:
                    det = 1.0
                if rate < 1:
                    cg += (sc - cg) * rate
                else:
                    cg = min(1.0, cg * rate)
                g[i] = math.sin(hp2 * cg)
        p = secs(.006)                                                        # 누르개는 소리를 6ms 늦춰 놓고 미리 본다. 여기서는 제자리에 맞춰 돌려준다
        return x * np.concatenate([g[p:], np.full(p, g[-1])]) * self.makeup * trim, g


def soft(x):
    """마지막의 둥근 누름(audio.js 의 WaveShaper): .8 까지는 그대로"""
    m = np.abs(x)
    return np.sign(x) * np.where(m <= .8, m, .8 + .19 * np.tanh((m - .8) / .19))


# ---------------------------------------------------------------- 한 가지 경우를 잰다
def peaks(name, call, rr, r, mus, top, n=240):
    """봉우리(dBFS, 전체 크기 .9 를 곱하기 전): 한 번 / 다섯이 이 이름의 가장 짧은 간격으로 / 다섯이 한꺼번에 / 다섯(간격)에 음악까지"""
    L, d = clips(name)
    g = call * lev(d)
    out = {'one': max(np.abs(play(c, q)).max() for c in L for q in (rr[0] * .95, 1.0, rr[1] * 1.05)) * g}
    for key, gap in (('gap', d.get('gap', .025)), ('once', 0.0)):
        P, PM = [], []
        for t in range(n):
            y = np.zeros(secs(gap * 5 + .8))
            k0 = int(r.integers(len(L)))
            for j in range(5):
                c = one(L, d, rr, r, k0 + j)
                s = secs(.005 + gap * j)
                y[s:s + len(c)] += c
            y *= g
            P.append(np.abs(y).max())
            a = top[t % len(top)] - secs(.005 + gap * (t % 5)) - int(np.argmax(np.abs(y[secs(.005):secs(.007)]))) if t < n * 2 // 3 else int(r.integers(len(mus) - len(y)))
            a = min(max(0, a), len(mus) - len(y))                             # 셋 가운데 둘은 음악의 높은 봉우리가 다섯 가운데 한 소리의 첫머리와 만나게, 나머지는 아무 데나
            PM.append(np.abs(mus[a:a + len(y)] + y[:, None]).max())
        out[key], out[key + '_med'], out[key + '_mus'] = max(P), float(np.median(P)), max(PM)
        out[key + '_top'] = np.abs(mus).max() + max(P)                        # 더 나쁠 수 없는 값: 음악의 봉우리와 다섯의 봉우리가 같은 쪽으로 딱 겹칠 때
        out[key + '_over'] = float(np.mean(np.array(PM) > db(-1.0)))
    return {k: (todb(v) if not k.endswith('_over') else v) for k, v in out.items()}


def case(label, name, call, rr, mus, MM, top, seed, lim=None):
    r = rs(seed)
    y, at = track(name, call, rr, r)
    R = dict(label=label, name=name, call=call, y=y)
    for (b, f), mm in zip(BANDS, MM):
        H, Mu = at_hits(f(y), at, mm)
        R[b] = dict(med=float(np.median(H)), p95=float(np.percentile(H, 95)), diff=float(np.median(H) - np.median(mm)), local=float(np.median(H - Mu)), low=float(np.percentile(H - Mu, 10)), win=float(np.mean(H - Mu > 0)))
    R['pk'] = peaks(name, call, rr, rs(seed + 1), mus, top)
    R['mix'] = todb(np.abs(mus + y[:, None]).max())
    if lim and not clips(name)[1].get('hit'):
        z, g = lim.run(y)
        H2, _ = at_hits(z, at, MM[0])
        R['lim'] = float(np.median(H2) - R['온 띠']['med'])
        R['gr'] = todb(g.min())
        R['z'] = z
    return R


def show(R):
    a, p, t, k = R['온 띠'], R['전화기'], R['1~5kHz'], R['pk']
    s = '%-13s %-12s %4.2f | %6.1f %6.1f | %+5.1f %+5.1f %+5.1f | %+5.1f %+5.1f %3.0f%% | %5.1f %5.1f %5.1f %5.1f %5.1f %5.1f' % (
        R['label'], R['name'], R['call'], a['med'], a['p95'], a['diff'], p['diff'], t['diff'], p['local'], p['low'], 100 * p['win'], k['one'], k['gap'], k['once'], k['gap_mus'], k['gap_top'], R['mix'])
    if 'lim' in R:
        s += ' | %+4.1f %5.1f' % (R['lim'], R['gr'])
    print(s, flush=True)


HEAD = ('%-13s %-12s %4s | %6s %6s | %5s %5s %5s | %5s %5s %4s | %5s %5s %5s %5s %5s %5s' % ('경우', '소리', '부름', '가운데', '위5%', '온 띠', '전화기', '1~5k', '가운데', '아래10', '이김', '하나', '5간격', '5한번', '5+음악', '상한', '6/초')) + ' | 누름 가장깊이'
NOTE = '''읽는 법
  가운데, 위5%   맞는 소리만의 50ms 음량(LUFS). 맞는 순간들의 가운데 값과 위 5%
  온 띠/전화기/1~5k   (맞는 소리의 가운데 값) - (음악의 가운데 값), dB. 전화기 = @Hz 아래를 걷어 낸 뒤, 1~5k = 그 띠만. 0 보다 커야 음악 위로 올라온다
  가운데/아래10/이김   전화기 띠에서, 맞는 바로 그 순간의 음악과 견준 차이의 가운데 값과 아래 10%, 그리고 음악보다 컸던 순간의 몫
  하나/5간격/5한번   효과음 길을 나온 봉우리(dBFS, 누르개 앞): 한 번 / 다섯이 그 이름의 가장 짧은 간격으로 / 다섯이 같은 순간에(한 이름으로는 못 일어난다. 다른 큰 소리 다섯이 겹칠 때의 어림)
  5+음악, 상한, 6/초   다섯(간격)을 음악의 높은 봉우리들 위에 얹어 본 가운데 가장 높았던 값, 두 봉우리가 같은 쪽으로 딱 겹친다고 친 상한, 12초 내내 1초에 6번 얹었을 때의 봉우리(dBFS, 누르개 없이)
                       다 더한 값이 -1.0 을 넘는 순간에는 마지막의 둥근 누름이 일한다
  누름, 가장깊이   누르개 흉내를 거친 뒤 맞는 소리의 음량이 달라진 만큼(dB)과 가장 깊이 눌린 순간(dB). 어림이다'''.replace('@', str(PHONE))


def main():
    A = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = None
    if '--out' in sys.argv:
        i = sys.argv.index('--out')
        out = sys.argv[i + 1] if i + 1 < len(sys.argv) and '=' not in sys.argv[i + 1] and not sys.argv[i + 1].startswith('--') else os.path.join(ART, 'mixsim')
        A = [a for a in A if a != out]
    call = dict(CALL)
    for a in A:
        k, v = a.split('=')
        call[k] = float(v)
    d = MAN['music'][MUSIC]
    full = decode(os.path.join(G, 'shared', d['file']), ch=2)
    t0 = loudest(full, PASS)
    mus = full[secs(t0):secs(t0 + PASS)] * MUSV * d.get('vol', 1)
    whole = full * MUSV * d.get('vol', 1)
    MM = [mom(f(mus)) for b, f in BANDS]
    WM = [mom(f(whole)) for b, f in BANDS]
    pk = np.abs(mus).max(1)
    top = []
    for i in np.argsort(pk)[::-1]:                                            # 음악의 높은 봉우리 40 곳(서로 0.05초 넘게 떨어진)
        if all(abs(i - j) > secs(.05) for j in top):
            top.append(int(i))
        if len(top) >= 40:
            break
    lim = None if '--nolim' in sys.argv else Limiter()
    print('음악 %s x %.1f: 길이 %.1f초, 가장 큰 %.0f초 토막은 %.1f초부터. 그 토막의 통합 음량 %.1f LUFS, 봉우리 %.1f dBFS' % (MUSIC, MUSV, len(full) / SR, PASS, t0, lufs(mus), todb(np.abs(mus).max())))
    for (b, f), m, w in zip(BANDS, MM, WM):
        print('  음악만 %-7s 50ms 음량: 가운데 %.1f, 위 5%% %.1f, 아래 5%% %.1f LUFS   (곡 전체로는 가운데 %.1f)' % (b, np.median(m), np.percentile(m, 95), np.percentile(m, 5), np.median(w)))
    if lim:
        print('누르개 흉내: 제 올림 %.3f 배(audio.js 에 적힌 값 1.381), 무릎 끝 %.1f dB 에서 %.1f dB 로' % (lim.makeup, lim.thr + lim.knee, lim.yKT))
    if '--scan' in sys.argv:
        print(HEAD)
        for lab, name, rr in NEW:
            for c in (.6, .7, .8, .9, 1.0, 1.1, 1.25):
                show(case(lab, name, c, rr, mus, MM, top, 7, lim))
        print(NOTE)
        return
    print(HEAD)
    R = {}
    for i, (lab, name, c, rr) in enumerate(OLD):
        R[lab] = case(lab, name, c, rr, mus, MM, top, 11 + i, lim)
        show(R[lab])
    for i, (lab, name, rr) in enumerate(NEW):
        R[lab] = case(lab, name, call[name], rr, mus, MM, top, 11 + i, lim)
        show(R[lab])
    print(NOTE)
    print('견줄 큰 소리(한 번 낼 때의 가장 큰 50ms 음량, 같은 잣대)')
    ref = {}
    for lab, name, c in REF:
        L, dd = clips(name)
        g = c * lev(dd)
        v = [[lmax(two(f(x * g))) for x in L] for b, f in BANDS]
        ref[lab] = float(np.median(v[0]))
        print('  %-16s %-12s %4.2f | 온 띠 %6.1f  전화기 %6.1f  1~5k %6.1f LUFS | 음악 가운데 값과의 차이 %+5.1f / %+5.1f / %+5.1f | 봉우리 %5.1f dBFS' % (
            lab, name, c, np.median(v[0]), np.median(v[1]), np.median(v[2]), np.median(v[0]) - np.median(MM[0]), np.median(v[1]) - np.median(MM[1]), np.median(v[2]) - np.median(MM[2]), todb(max(np.abs(x).max() for x in L) * g)))
    print('새 소리와 큰 소리의 사이(온 띠, dB. 음수면 새 소리가 작다)')
    for lab, name, rr in NEW:
        print('  %-11s 사신무보다 %+5.1f, 큰 칼 휘두름보다 %+5.1f' % (lab, R[lab]['온 띠']['med'] - ref['사신무'], R[lab]['온 띠']['med'] - ref['큰 칼 휘두름']))
    print('예전과 새것(같은 자리끼리, dB)')
    for (lo, _, _, _), (ln, _, _) in zip(OLD, NEW):
        print('  %-11s -> %-11s 온 띠 %+5.1f, 전화기 %+5.1f, 1~5k %+5.1f' % (lo, ln, *(R[ln][b]['med'] - R[lo][b]['med'] for b, f in BANDS)))
    r = rs(5)
    print('겹치는 둘째 소리(여섯 넘게 맞았을 때 0.03초 뒤, 빠르기 .8). 첫 소리와 같은 이름이면 놀이가 간격 때문에 버리므로 다른 이름이어야 한다')
    for n1, c1, rr, n2, c2 in (('melee_hit', .7, SWORD, 'hit_body', .4), ('hit_cut', call['hit_cut'], SWORD, 'hit_cut_big', call['layer']), ('hit_cut_big', call['hit_cut_big'], SWORD, 'hit_cut', call['layer']),
                               ('hit_kick', call['hit_kick'], KICK, 'hit_kick_big', call['layer']), ('hit_kick_big', call['hit_kick_big'], KICK, 'hit_kick', call['layer'])):
        o = pair(n1, c1, rr, n2, c2, .8, .03, r)
        print('  %-12s %.2f + %-12s %.2f | 첫 소리만보다 %+4.1f dB -> %6.1f LUFS (전화기 %6.1f) | 봉우리 %5.1f dBFS (첫 소리만 %5.1f)' % (n1, c1, n2, c2, *o))
    print('같은 순간에 서로 다른 두 이름이 함께 날 때(무인은 field.js 의 맞는 소리와 play.js 의 발 소리가 한 번에 같이 불린다)')
    for n1, c1, rr, n2, c2 in (('hit_body', .45, SWORD, 'kick_hit', .5), ('hit_cut', call['hit_cut'], SWORD, 'hit_kick', call['hit_kick']), ('hit_cut_big', call['hit_cut_big'], SWORD, 'hit_kick_big', call['hit_kick_big'])):
        o = pair(n1, c1, rr, n2, c2, 1.0, 0.0, r)
        print('  %-12s %.2f + %-12s %.2f | 첫 소리만보다 %+4.1f dB -> %6.1f LUFS (전화기 %6.1f) | 봉우리 %5.1f dBFS (첫 소리만 %5.1f)' % (n1, c1, n2, c2, *o))
    med = lambda lab, band='온 띠': R[lab][band]['diff']
    print('목표와 견주기(부르는 값: %s)' % ', '.join('%s %.2f' % (n, call[n]) for _, n, _ in NEW))
    print('  보통 맞는 소리가 음악의 가운데 값보다 3~5dB 크게(온 띠 / 전화기): 칼 %+.1f / %+.1f, 발 %+.1f / %+.1f' % (med('새 칼 보통'), med('새 칼 보통', '전화기'), med('새 발 보통'), med('새 발 보통', '전화기')))
    print('  큰 것은 보통보다 3dB 쯤 크게: 칼 %+.1f, 발 %+.1f' % (R['새 칼 크게']['온 띠']['med'] - R['새 칼 보통']['온 띠']['med'], R['새 발 크게']['온 띠']['med'] - R['새 발 보통']['온 띠']['med']))
    print('  사신무(1.0)보다 2dB 넘게 작게: 가장 가까운 것이 %+.1f' % max(R[lab]['온 띠']['med'] - ref['사신무'] for lab, _, _ in NEW))
    print('  큰 칼 휘두름(.75)보다 2dB 넘게 작게: 보통 %+.1f / %+.1f, 큰 것 %+.1f / %+.1f  <- 음악보다 3~5dB 크게와 함께는 맞출 수 없다(큰 칼 휘두름이 음악보다 %.1f dB 클 뿐이라서)' % (
        R['새 칼 보통']['온 띠']['med'] - ref['큰 칼 휘두름'], R['새 발 보통']['온 띠']['med'] - ref['큰 칼 휘두름'], R['새 칼 크게']['온 띠']['med'] - ref['큰 칼 휘두름'], R['새 발 크게']['온 띠']['med'] - ref['큰 칼 휘두름'], ref['큰 칼 휘두름'] - float(np.median(MM[0]))))
    print('  다섯이 겹쳐도 누르개 앞에서 -1dBFS 아래(그 이름의 가장 짧은 간격으로): %s' % ', '.join('%s %.1f' % (n, R[lab]['pk']['gap']) for lab, n, _ in NEW))
    if out:
        os.makedirs(out, exist_ok=True)
        h = len(mus) // 2
        for tag, a, b in (('old', '예전 칼 보통', '예전 발 보통'), ('new', '새 칼 보통', '새 발 보통')):
            y = np.concatenate([R[a]['z' if lim else 'y'][:h], R[b]['z' if lim else 'y'][h:]])      # 앞 6초는 칼, 뒤 6초는 발
            m = soft((mus + y[:, None]) * MASTER)
            p = os.path.join(out, 'mix_%s.mp3' % tag)
            encode_mp3(p, m, kbps=128)
            print('들어 볼 파일 %s  (앞 6초 칼, 뒤 6초 발. 봉우리 %.1f dBFS%s)' % (p, todb(np.abs(m).max()), ', 누르개는 흉내' if lim else ', 누르개 없이'))


if __name__ == '__main__':
    main()
