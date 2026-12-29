import sys, os, glob, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
from scan_vsco import f0_of
NM = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
R = {}
for d in sorted(glob.glob(NPM + '/tiny/package/samples/*')):
    k = os.path.basename(d); L = []
    for f in sorted(glob.glob(d + '/*.mp3')):
        x = decode(f); m = x.mean(1); b = os.path.basename(f)[:-4]
        a = np.abs(m); on = int(np.argmax(a > a.max() * .03))
        g = re.match(r'^([A-G])(s?)(\d)(-[pf])?$', b)
        nom = NM[g[1]] + (1 if g[2] else 0) + 12 * (int(g[3]) + 1) if g else None
        f0 = f0_of(m[on:], SR) if nom else 0
        md = 69 + 12 * np.log2(max(f0, 1) / 440)
        L.append((b, nom, round(md, 2), round(len(m) / SR, 2), round(todb(a.max()), 1), round(lufs(m), 1), x.shape[1]))
    R[k] = L
    print(k, ' '.join('%s:%s%s/%.1fs/%.0f' % (b, nom if nom else '', ('(%+.2f)' % (md - nom)) if nom else '', du, lu) for b, nom, md, du, pk, lu, ch in L))
