# VSCO-2-CE 악기 표본을 조사해 목록(JSON)을 만든다: 실제 음 높이, 시작점, 길이, 크기
import sys, os, glob, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *

NM = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def f0_of(x, sr, lo=28, hi=2500):
    """자기상관(여러 창의 가운데값)으로 기본 주파수"""
    k = int(sr * .5)
    st = int(sr * .25)
    v = []
    for a in range(st, max(st + 1, min(len(x) - k, int(sr * 2.2))), int(sr * .3)):
        s = x[a:a + k]
        if len(s) < k or np.abs(s).max() < 1e-4:
            continue
        s = s * np.hanning(k)
        F = np.fft.rfft(s, 2 * k)
        P = np.abs(F) ** 2
        ac = np.fft.irfft(P)[:k]
        ac /= ac[0]
        w = np.fft.irfft(np.abs(np.fft.rfft(np.hanning(k), 2 * k)) ** 2)[:k]
        ac = ac / np.maximum(w / w[0], .05)
        a0, a1 = int(sr / hi), int(sr / lo)
        z = ac[a0:a1]
        pk = [i for i in range(1, len(z) - 1) if z[i] > z[i - 1] and z[i] >= z[i + 1]]
        if not pk:
            continue
        m = max(z[i] for i in pk)
        i = next(i for i in pk if z[i] > .88 * m)
        y0, y1, y2 = z[i - 1], z[i], z[i + 1]
        d = .5 * (y0 - y2) / (y0 - 2 * y1 + y2 + 1e-12)
        v.append(sr / (a0 + i + d))
    return float(np.median(v)) if v else 0.0


def scan(files, pat, name, expect=None):
    out = []
    for f in sorted(files):
        m = re.search(pat, os.path.basename(f))
        if not m:
            continue
        x, sr = read_wav(f)
        mono = x.mean(1)
        a = np.abs(mono)
        pk = a.max()
        on = int(np.argmax(a > pk * .02))
        e = np.sqrt(np.convolve(mono ** 2, np.ones(int(sr * .05)) / (sr * .05), 'same'))
        end = len(e) - int(np.argmax(e[::-1] > e.max() * .03))
        f0 = f0_of(mono[on:], sr)
        md = 69 + 12 * np.log2(max(f0, 1) / 440)
        d = m.groupdict()
        nom = NM[d['n'][0]] + (1 if '#' in d['n'] else 0) + 12 * (int(d['o']) + 1) if d.get('n') else None
        out.append(dict(file=os.path.relpath(f, NPM), sr=sr, ch=x.shape[1], on=on, end=end, dur=round(end / sr, 2), midi=round(md, 2), nom=nom, v=int(d.get('v') or 1), rr=int(d.get('r') or 1), rms=round(todb(e[on:end].max()), 1), pk=round(todb(pk), 1)))
    print('==', name, len(out))
    for o in out:
        print('  %-34s sr%d ch%d on%.3f dur%5.2f midi%7.2f nom%s diff%s v%d rms%6.1f pk%6.1f' % (os.path.basename(o['file']), o['sr'], o['ch'], o['on'] / o['sr'], o['dur'], o['midi'], o['nom'], '%.2f' % (o['midi'] - o['nom']) if o['nom'] is not None else '-', o['v'], o['rms'], o['pk']))
    return out


if __name__ == "__main__":
    V1 = NPM + '/mini1/package/VSCO-2-CE/'
    V2 = NPM + '/mini2/package/VSCO-2-CE/'
    N = r'(?P<n>[A-G]#?)(?P<o>\d)'
    R = {}
    R['horn'] = scan(glob.glob(V1 + 'Brass/F Horn/sus/*.wav'), 'sus_' + N + r'_v(?P<v>\d)_(?P<r>\d)', 'horn')
    R['trombone'] = scan(glob.glob(V1 + 'Brass/Tenor Trombone/sus/*.wav'), 'sus_' + N + r'_v(?P<v>\d)_(?P<r>\d)', 'trombone')
    R['tuba'] = scan(glob.glob(V1 + 'Brass/Tuba/sus/*.wav'), 'sus_' + N + r'_v(?P<v>\d)_rr(?P<r>\d)', 'tuba')
    R['cello_sus'] = scan(glob.glob(V2 + 'Strings/Cello Section/susvib/*.wav'), 'susvib_' + N + r'_v(?P<v>\d)_(?P<r>\d)', 'cello sus')
    R['cello_spic'] = scan(glob.glob(V2 + 'Strings/Cello Section/spic/*.wav'), 'spic_' + N + r'_v(?P<v>\d)_RR(?P<r>\d)', 'cello spic')
    R['violin_sus'] = scan(glob.glob(V2 + 'Strings/Violin Section/susVib/*.wav'), 'susVib_' + N + r'_v(?P<v>\d)', 'violin sus')
    R['piano'] = scan(glob.glob(NPM + '/mini*/package/VSCO-2-CE/Keys/Upright Piano/*.wav'), r'dyn(?P<v>\d)_rr(?P<r>\d)_(?P<k>\d+)', 'piano')
    R['timpani'] = scan(glob.glob(V2 + 'Percussion/Timpani/*.wav'), r'Timpani(?P<k>\d)_Hit_v(?P<v>\d)_rr(?P<r>\d)', 'timpani')
    R['bdrum'] = scan(glob.glob(V2 + 'VSCO 1 Percussion/drums/bass/*.wav'), r'bdrum_(?P<k>\w+)_(?P<r>\d)', 'bass drum')
    json.dump(R, open(os.path.join(ART, 'vsco.json'), 'w'), indent=0)
