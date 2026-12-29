# 악기. 실제 연주 녹음(CC0: VSCO-2-CE, VCSL, 작은 모음 tiny-orchestra)과 FluidR3(MIT) 표본을 읽어
# 같은 꼴의 '구역(zone)' 목록으로 만들고, 음 하나를 원하는 높이·길이·셈여림·꺾임으로 내는 표본 연주기.
import sys, os, json, pickle, glob, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
import sf2

INST = os.path.join(ART, 'inst')
os.makedirs(INST, exist_ok=True)
REF = -20.                        # 모든 구역을 이 크기(K 가중)로 맞춰 둔다
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(s):
    """'D4' 'Bb3' 'F#5' -> 62 58 78"""
    if isinstance(s, (int, float)):
        return s
    m = re.match(r'^([A-G])([#b]*)(-?\d)$', s)
    assert m, 'bad note ' + repr(s)
    return NOTE[m[1]] + m[2].count('#') - m[2].count('b') + 12 * (int(m[3]) + 1)


NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
nname = lambda m: NAMES[int(round(m)) % 12] + str(int(round(m)) // 12 - 1)


def _level(x, a=None, b=None):
    """구간의 K 가중 크기(dB)"""
    k = kweight(x if x.ndim == 2 else x[:, None])
    k = k[a:b]
    return 10 * np.log10((k ** 2).sum(1).mean() + 1e-12) - .691


def _peak50(x):
    k = kweight(x if x.ndim == 2 else x[:, None])
    p = (k ** 2).sum(1)
    n = int(.05 * SR)
    c = np.convolve(p, np.ones(n) / n, 'valid') if len(p) > n else np.array([p.mean()])
    return 10 * np.log10(c.max() + 1e-12) - .691


class Zone:
    """x (n,2) 또는 (n,1) float32, root(음 높이), on 시작 표본, ls·le 반복점(없으면 None), v 셈여림 층"""
    __slots__ = ('x', 'root', 'on', 'ls', 'le', 'v', 'rr', 'dec', 'name')

    def __init__(s, x, root, on=0, ls=None, le=None, v=0, rr=0, dec=None, name=''):
        s.x, s.root, s.on, s.ls, s.le, s.v, s.rr, s.dec, s.name = x.astype(np.float32), float(root), int(on), ls, le, v, rr, dec, name


def loopfade(x, ls, le, n):
    """반복점을 겹쳐 이어 딸깍임을 없앤다"""
    n = int(min(n, ls, (le - ls) // 2))
    if n < 8:
        return x
    w = np.linspace(0, 1, n)[:, None]
    x = x.copy()
    x[le - n:le] = x[le - n:le] * np.sqrt(1 - w) + x[ls - n:ls] * np.sqrt(w)
    return x


def resamp(x, sr):
    if sr == SR:
        return x
    from math import gcd
    g = gcd(int(sr), SR)
    return sg.resample_poly(x, SR // g, int(sr) // g, axis=0)


def cached(f):
    """결과를 파일로 남겨 다음부터 바로 읽는다"""
    def g(*a):
        p = os.path.join(INST, f.__name__ + ('_' + '_'.join(str(v).replace('/', '-') for v in a) if a else '') + '.pkl')
        if os.path.exists(p):
            return pickle.load(open(p, 'rb'))
        r = f(*a)
        pickle.dump(r, open(p + '.tmp', 'wb'), 4)
        os.replace(p + '.tmp', p)
        return r
    g.__name__ = f.__name__
    return g


@cached
def vsco(kind):
    """VSCO-2-CE 원음(wav). 층마다 크기를 REF 로 맞춘다."""
    J = json.load(open(os.path.join(ART, 'vsco.json')))[kind]
    out = []
    for o in J:
        x, sr = read_wav(os.path.join(NPM, o['file']))
        x = resamp(x, sr)
        x = hp(x, 32 if kind in ('tuba', 'trombone', 'cello_sus', 'cello_spic', 'piano') else 60, 2)
        on = max(0, int(o['on'] * SR / sr) - int(.004 * SR))
        root = (o['nom'] + 12) if o['nom'] is not None else o['midi']
        if o['nom'] is not None and abs(o['midi'] - root) < .3:
            root = o['midi']
        end = int(o['end'] * SR / sr)
        if kind == 'piano':
            k = int(re.search(r'_(\d+)\.wav', o['file'])[1])
            root = 21 + 2 * k + (0 if k else 0)
            if abs(o['midi'] - root) < .5:
                root = o['midi']
        if kind in ('cello_spic', 'piano', 'timpani', 'bdrum'):
            n = {'cello_spic': 1.4, 'piano': 9, 'timpani': 3, 'bdrum': 3.4}[kind]
            y = x[on:on + int(n * SR)]
            y = y * db(REF - _peak50(y))
            y = fade(y, .0005, min(.25, len(y) / SR * .3))
            out.append(Zone(y, root, 0, v=o['v'], rr=o['rr'], name=os.path.basename(o['file'])))
        else:
            y = x[on:end]
            a, b = int(.5 * SR), max(int(.9 * SR), min(len(y) - int(.3 * SR), int(3 * SR)))
            y = y * db(REF - _level(y, a, b))
            y = fade(y, .001, .12)
            out.append(Zone(y, root, 0, v=o['v'], rr=o['rr'], name=os.path.basename(o['file'])))
    return out


@cached
def tiny(name):
    M = json.load(open(NPM + '/tiny/package/samples/manifest.json'))['instruments'][name]
    out = []
    for s in M['samples']:
        x = decode(NPM + '/tiny/package/samples/' + s['file'], SR)
        on = int(s.get('mark', 0) * SR)
        ls, le = (int(s['loopStart'] * SR), int(s['loopEnd'] * SR)) if 'loopEnd' in s else (None, None)
        root = s.get('midi', 60) + s.get('tune', 0) / 100     # tune: 센트 단위 어긋남
        y = x[max(0, on - 40):]
        o = max(0, on - 40)
        if le:
            ls, le = ls - o, min(le - o, len(y) - 1)
            g = _level(y, int(.5 * SR), int(2.6 * SR))
            y = loopfade(y, ls, le, .25 * SR)
        else:
            g = _peak50(y)
            y = fade(y, .0005, min(.2, len(y) / SR * .25))
        out.append(Zone(y * db(REF - g), root, 0, ls, le, v=1 if s.get('vel', 1) > .9 else 0, name=s['file']))
    return out


@cached
def sf(bank, prog, vel=100):
    """사운드폰트 악기. 좌우로 나뉜 표본은 하나로 묶는다."""
    Z = [z for z in sf2.zones(bank, prog) if z['vlo'] <= vel <= z['vhi']]
    g = {}
    for z in Z:
        g.setdefault((z['lo'], z['hi'], round(z['root'], 1)), []).append(z)
    out = []
    for (lo, hi, _), zz in sorted(g.items()):
        L = [z for z in zz if z['pan'] <= 0] or zz
        R = [z for z in zz if z['pan'] >= 0] or zz
        n = min(len(L[0]['x']), len(R[0]['x']))
        x = np.stack([L[0]['x'][:n], R[0]['x'][:n]], 1).astype(np.float64)
        z = L[0]
        k = SR / z['sr']
        x = resamp(x, z['sr'])
        ls, le = (int(round(z['ls'] * k)), int(round(z['le'] * k))) if z['loop'] else (None, None)
        if le is not None:
            le = min(le, len(x) - 1)
        a, h, d, s_, r = z['env'][1:]
        dec = d if s_ > 20 else None             # 100dB 줄어드는 데 걸리는 시간
        if le and dec is None and le - ls > .3 * SR:
            x = loopfade(x, ls, le, .12 * SR)
        lv = _level(x, int(.25 * SR), None) if dec is None and len(x) > .5 * SR else _peak50(x)
        zz = Zone(x * db(REF - lv), z['root'], 0, ls, le, dec=(dec, h) if dec else None, name=z['name'])
        out.append(zz)
    return out


@cached
def kit(name, sub):
    """@kition 묶음(CC0): 긴 opus 한 개를 구역으로 자른다"""
    d = NPM + '/' + name + '/package/instruments/' + sub + '/' + sub
    J = json.load(open(d + '.json'))
    x = decode(d + '.opus', 48000)
    out = []
    for z in J['zones']:
        y = x[z['start']:z['end']] * z['gain']
        y = resamp(y, 48000)
        m = np.abs(y).max(1)
        on = max(0, int(np.argmax(m > m.max() * .03)) - 30)
        y = y[on:]
        lp_ = z.get('loop')
        if lp_:
            ls, le = [int((v - z['start']) * SR / 48000) - on for v in lp_]
            y = loopfade(y, ls, le, .2 * SR)
            g = _level(y, int(.5 * SR), le)
        else:
            ls = le = None
            g = _peak50(y)
            y = fade(y, .0005, .2)
        out.append(Zone(y * db(REF - g), z['root'], 0, ls, le, v=0 if z['velocity'] < .9 else 1, name='%s%g' % (sub, z['root'])))
    return out


FORM = {                          # 모음마다 (울림 Hz, 크기 dB, 폭 Hz) 다섯: 베이스 테너 알토 소프라노
    'ah': [[(600, 0, 60), (1040, -7, 70), (2250, -9, 110), (2450, -9, 120), (2750, -20, 130)], [(650, 0, 80), (1080, -6, 90), (2650, -7, 120), (2900, -8, 130), (3250, -22, 140)],
           [(800, 0, 80), (1150, -4, 90), (2800, -20, 120), (3500, -30, 130), (4950, -50, 140)], [(800, 0, 80), (1150, -6, 90), (2900, -26, 120), (3900, -22, 130), (4950, -44, 140)]],
    'oo': [[(350, 0, 50), (600, -20, 60), (2400, -32, 120), (2675, -28, 140), (2950, -36, 160)], [(350, 0, 50), (600, -18, 60), (2700, -20, 100), (2900, -18, 120), (3300, -26, 160)],
           [(370, 0, 50), (700, -14, 60), (2700, -32, 120), (3500, -38, 150), (4950, -60, 200)], [(400, 0, 60), (760, -14, 70), (2800, -34, 130), (3800, -36, 160), (4950, -60, 200)]]}


@cached
def choir(vowel):
    """여러 사람이 함께 부르는 소리. 한 음에 열여섯 목소리가 저마다 조금 다른 높이·떨림·입 모양으로 부른다(합성)"""
    out = []
    n = int(5.2 * SR)
    t = np.arange(n) / SR
    c = np.arange(0, n + 441, 441)
    for p in range(43, 87, 2):
        r = rs(9000 + p + len(vowel) * 0 + (vowel == 'oo') * 500)
        y = np.zeros((n, 2), np.float32)
        for v in range(16):
            u = np.clip((p + r.normal(0, 3.5) - 50) / 9, 0, 2.99)                     # 0 베이스 … 3 소프라노
            F0, F1 = FORM[vowel][int(u)], FORM[vowel][int(u) + 1]
            w = u - int(u)
            sc = r.normal(1, .045)
            fm = [((a[0] * (1 - w) + b[0] * w) * sc * r.normal(1, .015), a[1] * (1 - w) + b[1] * w, (a[2] * (1 - w) + b[2] * w) * 1.7) for a, b in zip(F0, F1)]
            f = 440 * 2 ** ((p - 69 + r.normal(0, .09)) / 12)
            dr = np.interp(t, c / SR, np.convolve(r.standard_normal(len(c) + 40), np.hanning(41) / 14, 'valid')[:len(c)])
            vb = r.uniform(.10, .32) * np.sin(2 * np.pi * (r.normal(5.4, .4) * t + .12 * np.sin(2 * np.pi * r.uniform(.2, .5) * t)) + r.uniform(0, 6.28))
            ph = 2 * np.pi * np.cumsum(f * 2 ** ((dr * .05 + vb) / 12)) / SR + r.uniform(0, 6.28)
            am = 1 + .10 * np.interp(t, c / SR, np.convolve(r.standard_normal(len(c) + 24), np.hanning(25) / 9, 'valid')[:len(c)])
            K = int(min(44, 9500 / f))
            tl = r.uniform(.95, 1.25)                                                     # 목청의 기울기
            z = np.zeros(n, np.float32)
            for k in range(1, K + 1):
                q = f * k
                g = sum(10 ** (d / 20) / np.sqrt(1 + ((q - a) / (b / 2)) ** 2) for a, d, b in fm) * k ** -tl
                z += (g * np.sin(ph * k + r.uniform(0, 6.28))).astype(np.float32)
            z /= np.sqrt((z ** 2).mean()) + 1e-9
            nz = r.standard_normal(n)
            nz = sum(bp(nz, a - b, a + b, 1) * 10 ** (d / 20) for a, d, b in fm[:4])
            z = z * am + nz / nz.std() * .035
            a = (r.uniform(-.9, .9) + 1) * np.pi / 4
            y += np.stack([z * np.cos(a), z * np.sin(a)], 1).astype(np.float32) * r.uniform(.75, 1.1)
        y = loopfade(y, int(1.4 * SR), int(5.0 * SR), 1.1 * SR)
        out.append(Zone(y * db(REF - _level(y, int(.5 * SR), int(5 * SR))), p, 0, int(1.4 * SR), int(5.0 * SR), name='choir_%s%d' % (vowel, p)))
    return out


def herm(x, pos):
    """4점 에르미트 보간. x (n,ch), pos 실수 위치"""
    n = len(x)
    i = np.floor(pos).astype(np.int64)
    f = (pos - i).astype(np.float32)[:, None]
    np.clip(i, 0, n - 1, out=i)
    a, b, c, d = x[np.maximum(i - 1, 0)], x[i], x[np.minimum(i + 1, n - 1)], x[np.minimum(i + 2, n - 1)]
    c0, c1 = b, .5 * (c - a)
    c2 = a - 2.5 * b + 2 * c - .5 * d
    c3 = .5 * (d - a) + 1.5 * (b - c)
    return ((c3 * f + c2) * f + c1) * f + c0


def play(z, pitch, dur, skip=0., curve=None):
    """구역 z 를 pitch(미디 음 높이)로 dur 초. curve: 반음 단위 꺾임 배열(표본마다 또는 짧게)"""
    n = int(dur * SR)
    if n <= 0:
        return np.zeros((0, z.x.shape[1]), np.float32)
    r = 2 ** ((pitch - z.root) / 12)
    if curve is None:
        pos = np.arange(n) * r + skip * SR
    else:
        c = np.asarray(curve, float)
        if len(c) != n:
            c = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(c)), c)
        pos = np.cumsum(r * 2 ** (c / 12)) + skip * SR
    if z.le:
        m = pos >= z.le
        if m.any():
            pos[m] = z.ls + (pos[m] - z.ls) % (z.le - z.ls)
        y = herm(z.x, pos)
    else:
        k = int(np.searchsorted(pos, len(z.x) - 2))
        y = np.zeros((n, z.x.shape[1]), np.float32)
        y[:k] = herm(z.x, pos[:k])
        if k < n:
            q = min(k, int(.02 * SR))
            y[k - q:k] *= np.linspace(1, 0, q)[:, None]
    if z.dec:                                     # 사운드폰트의 뜯는 소리: 데시벨이 곧게 줄어든다
        d, h = z.dec
        t = np.arange(n) / SR
        y = y * (10 ** (-np.maximum(0, t - h) * 5 / d))[:, None]
    return y


def env(n, a, r, shape=1.):
    """앞 a 초 오르고 뒤 r 초 내리는 포락선(코사인)"""
    e = np.ones(n, np.float32)
    na, nr = min(n, max(1, int(a * SR))), min(n, max(1, int(r * SR)))
    e[:na] *= (.5 - .5 * np.cos(np.pi * np.arange(na) / na)) ** shape
    e[n - nr:] *= .5 + .5 * np.cos(np.pi * (np.arange(nr) + 1) / nr)
    return e


class Bank:
    """구역 모음에서 음에 맞는 것을 고른다"""

    def __init__(s, zones, lo=None, hi=None):
        s.z = sorted(zones, key=lambda z: z.root)
        s.layers = sorted({z.v for z in s.z})
        s.lo, s.hi = lo, hi

    def near(s, p, v=None, k=0):
        """음 p 에 가까운 순서로 k 번째 구역(층 v)"""
        c = [z for z in s.z if v is None or z.v == v] or s.z
        c = sorted(c, key=lambda z: abs(z.root - p) + (.01 if z.root < p else 0))
        same = [z for z in c if abs(z.root - c[0].root) < .4]
        if len(same) > 1:                         # 번갈아 치기(round robin)
            return same[k % len(same)]
        return c[k] if k < len(c) and abs(c[k].root - p) < 5 else c[0]


if __name__ == '__main__':
    import band                                   # 저장한 묶음이 어디서든 열리도록 모듈 이름으로 부른다
    for k in ('horn', 'trombone', 'tuba', 'cello_sus', 'cello_spic', 'violin_sus', 'piano', 'timpani', 'bdrum'):
        print(k, len(band.vsco(k)))
    for k in 'violins violas celli basses violinsPizz celliPizz harp flute oboe clarinet bassoon horn trumpet trombone tuba glockenspiel marimba timpani timpaniRoll cymbal bassdrum snareRoll snare triangle woodblock'.split():
        print('tiny', k, len(band.tiny(k)))
    for a in ((0, 52), (0, 53), (0, 107), (0, 8), (0, 14), (0, 42), (0, 40), (0, 24), (0, 116), (0, 44), (0, 77), (0, 106), (0, 47)):
        print('sf', a, len(band.sf(*a)))
    for a in (('kzit', 'zither'), ('kflu', 'flute'), ('kstr', 'strings')):
        print('kit', a, len(band.kit(*a)))
