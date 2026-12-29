# 재료 녹음을 한 번에 풀어 둔다(ffmpeg 줄서기를 한 번만 하려고). 레시피에 적힌 이름을 찾아 캐시에 없는 것만 푼다.
import sys, os, glob, re, subprocess, shlex
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *

ROOT = {'gse': (NPM + '/gse/package/public/sounds/', '.mp3'), 'fast': (NPM + '/fast/package/sounds/', '.flac'), 'mcw': (NPM + '/mcw/package/audio/', '.wav'), 'sonic': (NPM + '/sonic/package/samples/', '.flac'), 'tiny': (NPM + '/tiny/package/samples/', '.mp3')}
want = set()
for f in glob.glob(os.path.join(HERE if 'HERE' in globals() else os.path.dirname(os.path.abspath(__file__)), 'sfx_*.py')):
    for k, p in re.findall(r"'(gse|fast|mcw|sonic|tiny):([^']+)'", open(f).read()):
        a, e = ROOT[k]
        for g in glob.glob(a + re.sub(r'%\d*[ds]', '*', p) + e):
            want |= {(k, g, 1), (k, g, 2)}
for d in ('impact-sounds', 'rpg-audio'):
    for g in glob.glob(ROOT['gse'][0] + d + '/*.mp3'):
        want.add(('gse', g, 1))
L = []
for k, f, ch in sorted(want):
    key = hashlib.md5((f + str(ch)).encode()).hexdigest()[:16]
    if not os.path.exists(os.path.join(CACHE, key + '.npy')):
        L.append((k, f, ch, key))
print(len(L), 'files')
T = os.path.join(ART, 'pre')
os.makedirs(T, exist_ok=True)
if L:
    sh = os.path.join(T, 'run.sh')
    open(sh, 'w').write('\n'.join('ffmpeg -nostdin -hide_banner -loglevel error -y -i %s -f f32le -ac %d -ar %d %s' % (shlex.quote(f), ch, SR, shlex.quote(os.path.join(T, key + '.raw'))) for k, f, ch, key in L))
    queue(sh)
    for k, f, ch, key in L:
        r = os.path.join(T, key + '.raw')
        if os.path.exists(r):
            x = np.fromfile(r, '<f4').astype(float).reshape(-1, ch)
            if ch == 1:
                x = x[:, 0]
            if len(x):
                if k in ('gse', 'mcw'):
                    x = hp(x - x.mean(0), 45, 2)
                np.save(os.path.join(CACHE, key + '.npy'), x.astype(np.float32))
            os.remove(r)
print('done')
