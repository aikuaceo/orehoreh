# 효과음 공통: 등록부, 재료(금속 울림, 실제 총성 조각, 실제 녹음), 만들기
import sys, os, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
import dsp as D

REG = {}
RAW = os.path.join(ART, 'sfx_raw')
os.makedirs(RAW, exist_ok=True)


def snd(name, n=1, lv=-14, pack='misc', max=6, gap=.03, jit=.06, loop=False, st=False, kbps=None, phone=-3.0):
    """효과음 등록. 함수는 (번호, 난수) 를 받아 소리(모노 또는 스테레오)를 돌려준다.
    lv = 게임에서 들릴 순간 음량 목표(K 가중 50ms 최대, LUFS)
    phone = 작은 스피커에서 잃어도 되는 크기(dB). 이보다 많이 잃으면 carry() 가 가운데 소리를 보탠다"""
    def w(f):
        REG[name] = dict(f=f, n=n, lv=lv, pack=pack, max=max, gap=gap, jit=jit, loop=loop, st=st, kbps=kbps, phone=phone)
        return f
    return w


def seed_of(name, i):
    return int(hashlib.md5(('%s/%d' % (name, i)).encode()).hexdigest()[:8], 16)


# ---------------------------------------------------------------- 실제 녹음(CC0) 불러오기
_mem = {}


def rec(path, ch=1):
    """npm 폴더 안의 소리를 표준 표본율로(캐시). path 는 'gse:opengameart/rain-1' 처럼 짧게 쓴다."""
    k, p = path.split(':', 1) if ':' in path else ('', path)
    full = {'gse': NPM + '/gse/package/public/sounds/%s.mp3', 'fast': NPM + '/fast/package/sounds/%s.flac', 'mcw': NPM + '/mcw/package/audio/%s.wav', 'sonic': NPM + '/sonic/package/samples/%s.flac', 'vsco1': NPM + '/mini1/package/%s.wav', 'vsco2': NPM + '/mini2/package/%s.wav', 'tiny': NPM + '/tiny/package/samples/%s.mp3'}[k] % p
    key = hashlib.md5((full + str(ch)).encode()).hexdigest()[:16]
    c = os.path.join(CACHE, key + '.npy')
    if key in _mem:
        return _mem[key].copy()
    if os.path.exists(c):
        x = np.load(c).astype(np.float64)
    else:
        x = decode(full, ch=ch)
        if ch == 1:
            x = x[:, 0]
        if k in ('gse', 'mcw'):
            x = hp(x - x.mean(0), 45, 2)  # 녹음에 섞인 아주 낮은 울림을 걷어 낸다
        np.save(c, x.astype(np.float32))
    _mem[key] = x
    return x.copy()


def trim(x, thr=-50, pre=.002, post=.02):
    m = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    k = np.where(m > m.max() * db(thr))[0]
    if not len(k):
        return x
    return x[max(0, k[0] - secs(pre)):min(len(x), k[-1] + secs(post))]


def norm(x, p=1.0):
    return x / (np.abs(x).max() + 1e-12) * p


_shots = None


def shots():
    """실제 총성 녹음에서 한 발씩 잘라 낸 조각(첫 70ms, 잡음 제거)"""
    global _shots
    if _shots is None:
        _shots = []
        for f in ('gunshot-1', 'gunshot-2', 'gunshot-3', 'gunshot-4'):
            x = rec('gse:opengameart/' + f)
            a = np.abs(x)
            last = -10 ** 9
            on = []
            for i in np.where(a > .25 * a.max())[0]:
                if i - last > secs(.12):
                    on.append(i)
                last = i
            for i in on:
                s = x[max(0, i - 30):i + secs(.09)].copy()
                if len(s) < secs(.05):
                    continue
                s = fade(s, .0003, .05)
                _shots.append((f, norm(hp(s, 60))))
    return _shots


def metal(d, f0, ratios, t60, r, gains=None, spread=.004, at=0.0, bright=1.0):
    """금속 울림: 어울리지 않는 배음들의 합. t60 은 첫 배음의 감쇠, 높을수록 빨리 준다."""
    n = secs(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for i, q in enumerate(ratios):
        f = f0 * q * (1 + r.normal(0, spread))
        if f > 19000:
            continue
        g = (gains[i] if gains else 1 / (1 + i) ** .7) * r.uniform(.8, 1.2)
        k = t60 / (1 + (f / f0 - 1) * .22 / bright)
        y += g * np.exp(-6.91 * t / k) * np.sin(2 * np.pi * f * t + r.uniform(0, 6.28))
    return y


def click(r, d=.012, lo=1200, hi=9000, tau=.0025):
    n = secs(d)
    return norm(bp(white(n, r) * expd(n, tau), lo, hi))


def clack(r, d=.06, body=(900, 1700, 2600, 4200, 6100), tau=.006, tone=.02, noise=1.0):
    """쇠와 나무가 맞물리는 소리(노리쇠, 탄창). 어울리지 않는 짧은 울림이 여럿 겹치고 저마다 스러진다"""
    n = secs(d + .16)
    t = np.arange(n) / SR
    y = norm(bp(white(n, r) * expd(n, tau), 600, 11000, 1)) * noise
    y += norm(bp(white(n, r) * expd(n, tau * 3.5), 250, 1600, 1)) * noise * .35
    z = np.zeros(n)
    for k, f in enumerate(body):
        for q, g in ((1, 1), (r.uniform(1.17, 1.34), .6), (r.uniform(1.5, 1.75), .4)):
            w = f * q * r.uniform(.96, 1.04)
            T = (.028 + tone * 1.3) * (1200 / w) ** .4 * r.uniform(.6, 1.5)
            z += g * r.uniform(.5, 1) / (1 + k * .15) * np.sin(2 * np.pi * w * t + r.uniform(0, 6.28)) * np.exp(-6.91 * t / T)
    y += norm(z) * .55 * (1 - np.exp(-t / .0002))
    k = secs(r.uniform(.003, .008))                       # 맞닿으며 한 번 더 떤다
    y[k:] += y[:-k] * r.uniform(.25, .45)
    return norm(fade(y, .0001, .04))


def thump(d, f0, f1, tau, drop=.03, ph=.0, att=.0015):
    """음 높이가 떨어지는 둥 소리"""
    n = secs(d)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / drop)
    y = osc(f, ph) * np.exp(-t / tau) * (1 - np.exp(-t / att))
    return fade(y, 0, d * .35)


def debris(d, r, rate=40, lo=500, hi=6000, t0=.15, tau=.6, stone=.7):
    """떨어지는 흙과 돌: 드문드문 튀는 알갱이"""
    n = secs(d)
    y = np.zeros(n)
    t = t0
    while t < d - .05:
        t += r.exponential(1 / rate) * (1 + 2.2 * max(0, t - t0) / tau * .5)
        if t >= d - .05:
            break
        g = np.exp(-(t - t0) / tau) * r.uniform(.15, 1) ** 1.6
        k = secs(r.uniform(.004, .03))
        f = np.exp(r.uniform(np.log(lo), np.log(hi)))
        z = white(k, r) * expd(k, k / SR * .3)
        z = bp(z, f * .6, min(f * 1.7, 18000), 1)
        if r.random() < stone * .5:
            z += reson(z, f * .8, .02) * 3
        add(y, norm(z), t, g)
    return y


def level(x, lv, peak_db=-1.5):
    """크기 맞추기: 파일은 되도록 크게 담고, 게임에서 쓸 vol 을 따로 돌려준다"""
    y = x / (np.abs(x).max() + 1e-12) * db(peak_db - .3)
    tp = truepeak(y)
    if tp > peak_db:
        y *= db(peak_db - tp)
    v = db(lv - lmax(y))
    return y, v


def loss(x):
    return lmax(hp(x, 380, 4)) - lmax(x)


def carry(x, target=-3.0, most=18):
    """작은 스피커에서도 들리게: 아주 낮은 소리에서 배음을 만들어 조금 보태고, 320Hz 아래를 필요한 만큼만 눌러 균형을 옮긴다"""
    if loss(x) >= target:
        return x
    s = lp(x, 170, 2)
    pk = np.abs(s).max() + 1e-12
    h = bp(np.tanh(s / pk * 6), 240, 1300, 2)
    h *= np.sqrt((s ** 2).mean() / ((h ** 2).mean() + 1e-15)) * db(-20)
    for g in np.arange(.75, most + .1, .75):
        y = shelf(x, 320, -g, False) + h * min(1, g / 6)
        if loss(y) >= target:
            break
    m = np.abs(y).max()
    return np.tanh(y / m * 1.25) / np.tanh(1.25) * np.abs(x).max()


def make(names=None, save=True, verbose=True):
    out = {}
    for k, d in REG.items():
        if names and k not in names:
            continue
        L = []
        for i in range(d['n']):
            x = np.asarray(d['f'](i, rs(seed_of(k, i))), dtype=np.float64)
            if d['phone'] is not None:
                x = carry(x, d['phone'])
            L.append(x)
        out[k] = L
        if save:
            np.savez(os.path.join(RAW, k + '.npz'), *[x.astype(np.float32) for x in L])
        if verbose:
            print('%-16s n%d  %s' % (k, len(L), ' '.join('%.2fs/%.0fHz/lm%.1f' % (len(x) / SR, centroid(x), lmax(x) - todb(np.abs(x).max())) for x in L[:4])), flush=True)
    return out


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('-')]
    me = [k for k, d in REG.items() if d['f'].__module__ == '__main__']
    o = make(a or me)
    if '--sheet' in sys.argv or 1:
        it = [('%s_%d %.2fs c%.0f' % (k, i + 1, len(x) / SR, centroid(x)), x) for k, L in o.items() for i, x in enumerate(L[:3])]
        p = os.path.join(ART, 'chk', os.path.basename(sys.argv[0]).replace('.py', '') + '.png')
        sheet(it, p, cols=6, w=270, h=110, wave=30)
        print(p)
