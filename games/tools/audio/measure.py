# 게임에 실리는 모든 소리 파일을 다시 풀어 잰다: 길이, 용량, 음량(ffmpeg ebur128), 참 봉우리, 앞뒤 끝값, 되풀이 이음매
#   python -I measure.py [music|sfx|이름 조각]
import sys, os, json, glob, re, shlex
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *


def main():
    pick = sys.argv[1] if len(sys.argv) > 1 else ''
    M = json.load(open(os.path.join(G, 'shared', 'audio.json')))
    T = os.path.join(ART, 'meas')
    os.makedirs(T, exist_ok=True)
    F = [f for f in sorted(glob.glob(os.path.join(G, 'shared', 'music', '*.mp3')) + glob.glob(os.path.join(G, 'shared', 'sfx', '*.mp3'))) if pick in f]
    loops, lens = {}, {}
    for kind in ('music', 'ambient', 'sfx'):
        for k, d in M[kind].items():
            f = d.get('file') or d['files'][0]
            lens[f] = d.get('len')
            if d.get('loopEnd'):
                loops[f] = (d['loopStart'], d['loopEnd'])
    S = []
    for a in range(0, len(F), 12):
        L = []
        for f in F[a:a + 12]:
            o = os.path.join(T, os.path.basename(f))
            L.append('ffmpeg -nostdin -hide_banner -y -i %s -f f32le %s -af ebur128=peak=true -f null - 2>&1 | tail -14 > %s' % (shlex.quote(f), shlex.quote(o + '.dec'), shlex.quote(o + '.txt')))
        S.append(os.path.join(T, 'm%d.sh' % a))
        open(S[-1], 'w').write('\n'.join(L) + '\n')
    queue(*S)
    size = {'music': 0, 'sfx': 0}
    worst = -99
    print('%-26s %7s %6s %6s %6s %6s %7s  %s' % ('파일', 'kB', '초', 'LUFS', 'LRA', '봉우리', '길이차', '되풀이'))
    for f in F:
        rel = os.path.relpath(f, os.path.join(G, 'shared'))
        o = os.path.join(T, os.path.basename(f))
        t = open(o + '.txt').read()
        g = lambda p: float((re.findall(p, t) or ['nan'])[-1])
        I, LRA, TP = g(r'I:\s+(-?[\d.]+|-inf) LUFS'), g(r'LRA:\s+(-?[\d.]+)'), g(r'Peak:\s+(-?[\d.]+)')
        z = np.fromfile(o + '.dec', '<f4')
        d = lens.get(rel)
        ch = 2 if d and abs(len(z) / 2 / SR - d) < abs(len(z) / SR - d) else 1
        z = z.reshape(-1, ch).astype(float)
        s = ''
        if rel in loops:
            a, b = (int(round(x * SR)) for x in loops[rel])
            k = int(.02 * SR)
            e = z[b - k:b] - z[a - k:a]
            j, n = np.abs(z[a] - z[b - 1]).max(), np.abs(np.diff(z[a - k:a + k], axis=0)).max()
            s = '앞뒤 20ms 차이 %.0f dB, 이음 튐 %.4f / 보통 %.4f%s' % (20 * np.log10(np.sqrt((e ** 2).mean()) / (np.sqrt((z[a - k:a] ** 2).mean()) + 1e-9) + 1e-9), j, n, '' if j <= n * 1.3 + 1e-3 else '  <-- 확인')
        kb = os.path.getsize(f) / 1000
        size[rel.split('/')[0]] += kb
        worst = max(worst, TP)
        print('%-26s %7.1f %6.1f %6.1f %6.1f %6.1f %7d  %s%s' % (rel, kb, len(z) / SR, I, LRA, TP, len(z) - round((d or 0) * SR), s, '' if TP <= -1 else '  <-- 봉우리'))
        os.remove(o + '.dec')
        os.remove(o + '.txt')
    print('음악 %.2f MB, 효과음과 배경음 %.2f MB, 가장 높은 봉우리 %.1f dBTP, 파일 %d' % (size['music'] / 1000, size['sfx'] / 1000, worst, len(F)))


if __name__ == '__main__':
    main()
