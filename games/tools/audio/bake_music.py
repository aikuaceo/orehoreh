# 섞어 둔 곡(art/sound/mix/*.npy)을 mp3 로 굽고, 다시 풀어 봉우리를 확인하고, 목록(audio.json)을 고친다.
#   python -I bake_music.py [이름…]     이름이 없으면 mp3 보다 새로운 것만
import sys, os, time, json, glob, subprocess, shlex
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
import pack

MIX, OUT, META = os.path.join(ART, 'mix'), os.path.join(G, 'shared', 'music'), os.path.join(ART, 'music_meta.json')


# 평균 비트레이트(kbps, 평균 방식 ABR). 모두 합쳐 14MB 를 넘지 않게 나눈다: 악기가 많은 곡에 더, 조용한 곡에 덜
KBPS = dict(title=88, victory=92, armistice=82, battle_full=92, battle_charge=92, boss=96, g3_battle=96, g3_boss=96, battle_winter=88, battle_tension=88, battle_night=76, battle_siege=80, map=84, village=80, result=80, story_warm=80, briefing=76, memorial=72, story_sad=72)


def bake(names):
    tmp = os.path.join(ART, 'mix', 'tmp%d' % os.getpid())          # 함께 도는 다른 굽기와 섞이지 않게
    os.makedirs(tmp, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    J = {}
    todo = {n: 1.0 for n in names}
    for turn in range(3):
        Q = []
        for n, g in todo.items():
            y = np.load(os.path.join(MIX, n + '.npy'))
            (y * g).astype('<f4').tofile(os.path.join(tmp, n + '.raw'))
            m = json.load(open(os.path.join(MIX, n + '.json')))
            q = '-abr 1 -b:a %dk' % KBPS.get(n, m['kbps'])
            r, o, d = (shlex.quote(os.path.join(tmp, n + e)) for e in ('.raw', '.mp3', '.dec'))
            L = ['set -e']
            L.append('ffmpeg -nostdin -hide_banner -loglevel error -y -f f32le -ar %d -ac 2 -i %s -map_metadata -1 -c:a libmp3lame %s -joint_stereo 1 -compression_level 0 -write_xing 1 -id3v2_version 0 %s' % (SR, r, q, o))
            L.append('ffmpeg -nostdin -hide_banner -loglevel error -y -i %s -f f32le %s' % (o, d))
            Q.append(L)
        S = []
        for a in range(0, len(Q), 4):                             # 네 곡씩 묶어 함께 줄을 선다
            S.append(os.path.join(tmp, 'enc%d.sh' % a))
            open(S[-1], 'w').write('\n'.join(sum(Q[a:a + 4], [])) + '\n')
        queue(*S)
        nxt = {}
        for n, g in todo.items():
            z = np.fromfile(os.path.join(tmp, n + '.dec'), '<f4').reshape(-1, 2).astype(float)
            pk = truepeak(z)
            if pk > -1.0 and turn < 2:
                nxt[n] = g * db(-1.08 - pk)
                continue
            m = json.load(open(os.path.join(MIX, n + '.json')))
            kb = m.pop('kbps', None)
            src = os.path.join(tmp, n + '.mp3')
            size = os.path.getsize(src)
            j = ''
            if m['loop']:                                         # 되풀이 자리: 앞뒤 20ms 가 같은지
                a, b, k = int(round(m['loopStart'] * SR)), int(round(m['loopEnd'] * SR)), int(.02 * SR)
                e = z[b - k:b] - z[a - k:a]
                j = '  loop 차이 %.0f dB, 이음 튐 %.4f(보통 %.4f)' % (todb(np.sqrt((e ** 2).mean()) / (np.sqrt((z[a - k:a] ** 2).mean()) + 1e-9)), np.abs(z[a] - z[b - 1]).max(), np.abs(np.diff(z[a - k:a + k], axis=0)).max())
            os.replace(src, os.path.join(OUT, n + '.mp3'))
            J[n] = m
            print('%-15s %6.1fs %5.0f kB  LUFS %.1f  TP %.2f%s' % (n, len(z) / SR, size / 1000, lufs(z), pk, j))
        todo = nxt
        if not todo:
            break
    A = json.load(open(META)) if os.path.exists(META) else {}
    open(META, 'w').write(json.dumps({**A, **J}, indent=1))
    for f in glob.glob(os.path.join(tmp, '*')):
        os.remove(f)
    os.rmdir(tmp)


def claim(n):
    """같은 곡을 두 굽기가 함께 잡지 않게 표시해 둔다"""
    f = os.path.join(MIX, n + '.claim')
    if os.path.exists(f) and time.time() - os.path.getmtime(f) > 900:
        os.remove(f)
    try:
        os.close(os.open(f, os.O_CREAT | os.O_EXCL))
        return True
    except FileExistsError:
        return False


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x[0] != '-']
    most = max([int(x[2:]) for x in sys.argv[1:] if x[:2] == '-n'] or [99])   # -n5 : 한 번에 다섯 곡까지
    if not a:
        for f in sorted(glob.glob(os.path.join(MIX, '*.npy')), key=os.path.getmtime):
            n = os.path.basename(f)[:-4]
            o = os.path.join(OUT, n + '.mp3')
            if n[0] != '_' and '.tmp' not in n and len(a) < most and (not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(f)) and claim(n):
                a.append(n)
    try:
        if a:
            bake(a)
    finally:
        for n in a:
            f = os.path.join(MIX, n + '.claim')
            if os.path.exists(f):
                os.remove(f)
    pack.manifest()
    F = glob.glob(os.path.join(OUT, '*.mp3'))
    print('음악 %d곡 %.2f MB' % (len(F), sum(map(os.path.getsize, F)) / 1e6))
