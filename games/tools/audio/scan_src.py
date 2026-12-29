# 내려받은 CC0 소리의 특징을 재고(길이, 중심 주파수, 크기) 필요한 것만 그림으로 본다
import sys, os, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsp as D, numpy as np
P = D.NPM + '/gse/package/public/sounds/opengameart/'
pats = sys.argv[2:]
items = []
for p in pats:
    base = p if '/' in p else 'gse/package/public/sounds/opengameart/' + p
    for f in sorted(glob.glob(D.NPM + '/' + base)):
        x = D.decode(f, ch=1)[:, 0]
        n = os.path.basename(f).rsplit('.', 1)[0]
        print('%-28s %.2fs pk%6.1f lufs%6.1f cen%6.0f' % (n, len(x) / D.SR, D.todb(np.abs(x).max()), D.lufs(x), D.centroid(x)))
        items.append(('%s %.2fs c%.0f' % (n, len(x) / D.SR, D.centroid(x)), x))
D.sheet(items, sys.argv[1], cols=5, w=330, h=130)
