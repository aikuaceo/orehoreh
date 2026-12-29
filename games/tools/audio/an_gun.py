# 실제 총성 녹음의 시간·주파수 특성을 재서 합성의 기준으로 삼는다
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsp as D, numpy as np
P = D.NPM + '/gse/package/public/sounds/opengameart/'
def onsets(x, thr=.25, gap=.12):
    a = np.abs(x); on = []; last = -1e9
    for i in np.where(a > thr * a.max())[0]:
        if i - last > gap * D.SR: on.append(i)
        last = i
    return on
def table(x, i, name):
    s = x[max(0, i - 40):i + D.secs(1.2)]
    e = []
    for a, b in ((0, .003), (.003, .01), (.01, .03), (.03, .06), (.06, .12), (.12, .25), (.25, .5), (.5, 1.0)):
        z = s[D.secs(a):D.secs(b)]
        e.append(D.todb(np.sqrt((z ** 2).mean())) if len(z) > 10 else -99)
    pk = D.todb(np.abs(s).max())
    print('%-14s pk%6.1f | RMS dB rel peak: ' % (name, pk) + ' '.join('%6.1f' % (v - pk) for v in e))
    for a, b in ((0, .012), (.012, .06), (.06, .2), (.2, .6)):
        z = s[D.secs(a):D.secs(b)]
        if len(z) > 60: print('      %4d-%4dms oct(31..16k) ' % (a * 1000, b * 1000) + ' '.join('%5.0f' % v for v in D.octaves(z * np.hanning(len(z)))))
for f in sys.argv[1:]:
    x = D.decode(f if '/' in f else P + f + '.mp3', ch=1)[:, 0]
    on = onsets(x)
    print(f, 'onsets', [round(i / D.SR, 3) for i in on])
    for k, i in enumerate(on[:3]): table(x, i, os.path.basename(f) + '#%d' % k)
