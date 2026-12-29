# 섞은 곡에서 '틱' 하는 끊김을 찾는다: 9kHz 위만 남기고, 0.7ms 보다 짧게 솟는 자리를 센다(북·심벌의 치는 순간은 뒤가 이어지므로 빠진다)
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *


def clicks(y, thr=14.0):
    x = hp(y if y.ndim == 1 else y.mean(1), 9000, 4)
    e = np.abs(x)
    k = secs(.0007)
    c = np.concatenate([[0], np.cumsum(e ** 2)])
    def rms(a, b):                                              # 표본마다 [a,b) 구간의 세기
        i = np.clip(np.arange(len(e)) + a, 0, len(e)); j = np.clip(np.arange(len(e)) + b, 0, len(e))
        return np.sqrt((c[j] - c[i]) / np.maximum(j - i, 1) + 1e-14)
    near = rms(-k // 2, k // 2 + 1)
    before, after = rms(-secs(.012), -k), rms(k, secs(.012))
    r = near / np.maximum(np.maximum(before, after), 2e-5)
    r[near < 6e-4] = 0
    out = []
    for i in np.argsort(-r)[:4000]:
        if r[i] < thr:
            break
        if all(abs(i - q) > secs(.02) for q, _ in out):
            out.append((int(i), float(r[i])))
    return out


if __name__ == '__main__':
    names = sys.argv[1:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(os.path.join(ART, 'mix', '*.npy'))) if '.tmp' not in f]
    for n in names:
        y = np.load(os.path.join(ART, 'mix', n + '.npy')).astype(float)
        L = clicks(y)
        print('%-15s %d곳 %s' % (n, len(L), ' '.join('%.3fs(x%.0f)' % (i / SR, q) for i, q in sorted(L)[:10])))
