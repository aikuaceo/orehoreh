# 작은 스피커(휴대전화)에서 얼마나 작아지는지: 350Hz 아래를 잃었을 때의 순간 음량 차이(dB). 0 에 가까울수록 잘 들린다
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *


def loss(x):
    w = secs(.4) if len(x) > secs(1) else None
    return lmax(hp(x, 380, 4)) - lmax(x)


if __name__ == '__main__':
    R = []
    for f in sorted(glob.glob(os.path.join(RAW, '*.npz'))):
        k = os.path.basename(f)[:-4]
        if sys.argv[1:] and k not in sys.argv[1:]:
            continue
        z = np.load(f)
        L = [z[q].astype(float) for q in z.files]
        R.append((np.mean([loss(x) for x in L]), k, np.mean([centroid(x) for x in L])))
    print('  '.join('%s %.1f(%.0f)' % (k, l, c) for l, k, c in sorted(R)))
