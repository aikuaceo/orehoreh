# 브라우저가 실제로 섞은 싸움 소리(test/g3_mix.mjs 가 갈래마다 받아 적은 것)에서, 주인공의 타격 소리가 다른 소리에 얼마나 묻히는지 잰다
#   python -I mixrec.py <앞이름> [<앞이름> ...]        (<앞이름>.i16 과 <앞이름>.json 을 읽는다)
# 잣대: K 가중. 50ms 는 순간의 세기, 125ms 는 아주 짧은 소리가 귀에 얼마나 크게 들리는지에 가까운 값. 전화기 = 380Hz 아래를 걷어 낸 뒤
#   타격-음악, 타격-나머지(음악+다른 효과음)는 그 소리가 난 바로 그 순간끼리 견준 차이의 가운데 값(괄호는 아래 10%: 가장 붐빌 때)
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dsp import *
from scipy.signal import lfilter


def fast(x, tau, sr):
    p = kweight(np.stack([x, x], 1)) ** 2
    a = np.exp(-1 / (tau * sr))
    return -0.691 + 10 * np.log10(lfilter([1 - a], [1, -a], p.sum(1)) + 1e-12)


def box(x, win, sr):
    p = (kweight(np.stack([x, x], 1)) ** 2).sum(1)
    n = int(win * sr)
    c = np.concatenate([np.zeros(n), np.cumsum(p)])
    return -0.691 + 10 * np.log10((c[n:] - c[:-n]) / n + 1e-12)


def load(pre):
    J = json.load(open(pre + '.json'))
    a = np.fromfile(pre + '.i16', '<i2').reshape(-1, J['ch']).astype(np.float64) / J['scale']
    return J, {n: a[:, i] for i, n in enumerate(J['names'])}


def main():
    for pre in sys.argv[1:]:
        J, X = load(pre)
        sr = J['sr']
        t0 = J['t0'] - (4096 - 128) / sr
        old = not J['bus']['hitBus']
        hit, fx, mus = X['hit'], X['fx'], X['music']
        if old:                                                                # 예전 틀: 타격 소리도 효과음 누르개를 거친다. 누르개가 실제로 한 일(앞뒤의 크기 비)을 타격 소리에 곱하고, 효과음에서는 뺀다
            n = int(.002 * sr)
            w = np.ones(n) / n
            lag = int(np.argmax(np.correlate(fx[sr:sr * 6], X['fxpre'][sr:sr * 6 - 600], 'valid')))     # 누르개가 늦추는 만큼(6ms 쯤)
            pp = np.roll(X['fxpre'], lag)
            g = np.sqrt((np.convolve(fx ** 2, w, 'same') + 1e-9) / (np.convolve(pp ** 2, w, 'same') + 1e-9))
            hit = np.roll(hit, lag) * J['bus']['sfx'] * np.minimum(g, 1.5)
            fx = fx - hit
        rest = mus + fx
        T = {}
        for lab, f in (('온 띠', lambda x: x), ('전화기', lambda x: hp(x, 380, 4))):
            for win in ('50', '125'):
                T[lab, win] = [(box(f(x), .05, sr) if win == '50' else fast(f(x), .125, sr)) for x in (hit, mus, rest)]
        print('== %s  %s %s  타격 %d번, 싸움 %.0f초  %s' % (os.path.basename(pre), J['hero'], J['battle'], len(J['hits']), J['sim'], '예전 틀(누르개 함께)' if old else '타격 길 따로'))
        A = np.array([s for s in range(len(hit)) if 0]) if 0 else None
        for kind in sorted({h[1] for h in J['hits']}):
            R = {k: [] for k in T}
            pk, ov = [], []
            for h in J['hits']:
                if h[1] != kind or h[3] > 0:
                    continue
                a = int((h[0] - t0) * sr)
                e = a + int(.30 * sr)
                if a < 0 or e > len(hit) or np.abs(hit[a:e]).max() < .02:
                    continue
                for k, (H, M, Q) in T.items():
                    j = a + int(np.argmax(H[a:e]))
                    R[k].append((H[j], H[j] - M[j], H[j] - Q[j]))
                pk.append(np.abs(hit[a:e]).max())
                ov.append(max(np.abs(X['mL'][a:e]).max(), np.abs(X['mR'][a:e]).max()))
            if not pk:
                continue
            s = '  %-12s %2d번 봉우리 %5.1f |' % (kind, len(pk), todb(np.median(pk)))
            for k in T:
                v = np.array(R[k])
                s += ' %s %sms: 크기 %5.1f, 음악보다 %+5.1f, 나머지보다 %+5.1f (%+5.1f) |' % (k[0], k[1], np.median(v[:, 0]), np.median(v[:, 1]), np.median(v[:, 2]), np.percentile(v[:, 2], 10))
            print(s)
        m = np.maximum(np.abs(X['mL']), np.abs(X['mR']))
        o = X['out']
        act = m > .8
        print('  스피커로 가는 값: 봉우리 %.2f dBFS, 0.8 을 넘은 시간 %.3f%%, 1.0 을 넘은 시간 %.3f%%  | 음악 가운데 %.1f LUFS(50ms)  | 모두 섞은 음량 %.1f LUFS' % (todb(m.max()), 100 * act.mean(), 100 * (m > 1).mean(), float(np.median(box(mus, .05, sr)[sr:])), lufs(np.stack([o, o], 1))))


if __name__ == '__main__':
    main()
