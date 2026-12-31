# 효과음을 묶음 파일(mp3)로 굽고 shared/audio.json 을 쓴다.
#   python -I pack.py            모든 묶음
#   python -I pack.py guns ui    그 묶음만 다시 굽는다(목록은 언제나 전체를 다시 쓴다)
# 묶음 안의 자리(cuts)는 [시작 초, 길이 초]. 이어지는 소리는 주기 앞뒤로 0.15초를 더 담고 loopStart/loopEnd 를 적는다.
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *
import sfx_guns, sfx_boom, sfx_foley, sfx_blade, sfx_amb, sfx_more, sfx_muin, sfx_g3hit
for m in ('sfx_sting',):
    if os.path.exists(os.path.join(HERE, m + '.py')):
        __import__(m)

GAP = .09
PAD = .15
META = os.path.join(ART, 'pack_meta.json')
# mp3 음질: 순간음이 많은 것은 가변(-q:a), 잡음뿐인 배경은 낮은 값
AB = '-abr 1 -b:a %dk'
Q = {'ui': '-q:a 5', 'steps': '-q:a 6', 'body': '-q:a 6', 'signal': '-q:a 6', 'horns': '-q:a 6', 'boom2': '-q:a 6', 'plane': '-q:a 6', 'elem': '-q:a 6', 'bells': '-q:a 6', 'muin': '-q:a 5', 'g3hit': '-q:a 3', 'sting': AB % 112, 'own': AB % 80,
     'amb_wind': AB % 80, 'amb_snow': AB % 80, 'amb_rain': AB % 88, 'amb_fire': AB % 104, 'amb_river': AB % 88, 'amb_sea': AB % 84, 'amb_night': AB % 80, 'amb_battle': AB % 80, 'amb_city': AB % 84, 'amb_village': AB % 84}
FAR = {'rifle': 'shot_far', 'rifle_bolt': 'shot_far', 'rifle_enemy': 'shot_far', 'carbine': 'shot_far', 'pistol': 'shot_far', 'mg': 'shot_far', 'smg': 'shot_far', 'mg50': 'shot_far', 'explosion_big': 'explosion_far', 'explosion_small': 'explosion_far', 'tank_gun': 'explosion_far', 'howitzer': 'explosion_far'}
DUCK = {'sniper': [.55, .9], 'sniper_bolt': [.5, 1.1], 'power_up': [.45, 1.2], 'sting_win': [.12, 3.2], 'sting_lose': [.12, 3.2], 'chord_memorial': [.25, 3.0], 'gong': [.5, 1.6], 'ult_strike': [.3, 1.4], 'bell': [.55, 2.0], 'sabang_open': [.45, 2.6], 'sasin': [.3, 5]}


# 같은 이름으로 번갈아 나올 곡(싸움이 마흔다섯이라 한 곡만으로는 물린다)
ALT = {'battle_full': ['battle_charge'], 'battle_night': ['battle_siege']}
# 아직 굽지 않은 이름을 먼저 쓰기 시작해도 소리가 나게, 비슷한 소리로 이어 둔다
ALIAS = {'sniper': 'rifle', 'sniper_bolt': 'rifle_bolt'}

# 한 번만 나오는 곡이 끝나면 이어서 나올 곡
THEN = {'victory': 'result'}

# 화면 소리: 놀이가 멈춰도 들리고 먹먹해지지 않는다(audio.js 의 ui 길)
UI = ('ui', 'sting')

# 주인공이 맞힌 소리: 효과음 누르개를 거치지 않는 제 길로 보내고 그 길에서 이만큼 키운다(audio.js 의 bus.hit). 보통 +6dB, 큰 것 +5dB. 값은 놀이에서 받아 적은 소리로 재어 골랐다(mixrec.py)
HIT = {'hit_cut': 2.0, 'hit_kick': 2.0, 'hit_cut_big': 1.78, 'hit_kick_big': 1.78}

# 싸움 곡이 나오기 시작하면 미리 풀어 둘 묶음(그 묶음의 이름 하나씩)
WARM = ['rifle', 'sniper', 'explosion_small', 'hit_body', 'mag_in', 'tank_gun', 'mg_burst', 'steps_dirt']
WARM3 = ['sword_slash', 'hit_body', 'melee_hit', 'ink_burst', 'explosion_small', 'rifle', 'kick_hit', 'hit_cut', 'hit_kick']


def raw(k):
    p = os.path.join(RAW, k + '.npz')
    z = np.load(p)
    return [z[q].astype(np.float64) for q in z.files]


def r4(x):
    return round(float(x), 4)


def batch(jobs):
    """[(이름, 표본, ffmpeg 음질 옵션, 저역 통과)] 를 몇 묶음으로 나눠 heavy 에 함께 세우고 다시 풀어 본다 -> {이름: (mp3 경로, 되돌린 표본)}"""
    import shlex
    T = os.path.join(ART, 'enc')
    os.makedirs(T, exist_ok=True)
    out, S = {}, []
    for a in range(0, len(jobs), 11):
        L = ['set -e']
        for k, x, q, lo in jobs[a:a + 11]:
            x = x if x.ndim == 2 else x[:, None]
            x.astype('<f4').tofile(os.path.join(T, k + '.raw'))
            r, o, d = (shlex.quote(os.path.join(T, k + e)) for e in ('.raw', '.mp3', '.dec'))
            L.append('ffmpeg -nostdin -hide_banner -loglevel error -y -f f32le -ar %d -ac %d -i %s -map_metadata -1 -c:a libmp3lame %s -joint_stereo 1 -compression_level 0 -cutoff %d -write_xing 1 -id3v2_version 0 %s' % (SR, x.shape[1], r, q, lo, o))
            L.append('ffmpeg -nostdin -hide_banner -loglevel error -y -i %s -f f32le %s' % (o, d))
        S.append(os.path.join(T, 'enc%d_%d.sh' % (os.getpid(), a)))
        open(S[-1], 'w').write('\n'.join(L) + '\n')
    queue(*S)
    for f in S:
        os.remove(f)
    for k, x, q, lo in jobs:
        c = 1 if x.ndim == 1 else x.shape[1]
        out[k] = (os.path.join(T, k + '.mp3'), np.fromfile(os.path.join(T, k + '.dec'), '<f4').reshape(-1, c).astype(float))
        os.remove(os.path.join(T, k + '.raw'))
        os.remove(os.path.join(T, k + '.dec'))
    return out


def bake(only=None):
    meta = json.load(open(META)) if os.path.exists(META) else {}
    packs, jobs = {}, []
    for k, d in REG.items():
        if os.path.exists(os.path.join(RAW, k + '.npz')):
            packs.setdefault(d['pack'], []).append(k)
    for p, names in packs.items():
        if only and p not in only and p in meta:
            continue
        if any(REG[k]['loop'] for k in names):                   # 고리 하나가 파일 하나
            k = names[0]
            d = REG[k]
            x = raw(k)[0]
            y, v = level(x, d['lv'])
            if d['st']:                                           # 배경음은 평균 음량으로 맞춘다
                v = db(d['lv'] - lufs(np.concatenate([y, y[:secs(1)]])))
            n = secs(PAD)
            z = np.concatenate([y[-n:], y, y[:n]])
            f = 'sfx/%s.mp3' % (('amb_' + k) if d['st'] else k)
            meta[p] = dict(file=f, len=r4(len(z) / SR), loop=[r4(PAD), r4(PAD + len(y) / SR)], names={k: dict(vol=r4(v))})
            jobs.append((p, z, Q.get(p, '-q:a 6'), 15500))
        else:
            S = any(REG[k]['st'] for k in names)                  # 스테레오 묶음(마침 음악)
            Z = lambda d: np.zeros((secs(d), 2)) if S else np.zeros(secs(d))
            L = [Z(.05)]
            at = .05
            mm = {}
            for k in names:
                d = REG[k]
                cuts, vs, ys = [], [], []
                for x in raw(k):
                    y, v = level(x, d['lv'])
                    ys.append(y)
                    vs.append(v)
                for y, vv in zip(ys, vs):                         # 한 이름의 변주끼리 크기를 맞춘다
                    y = y * min(1.0, vv / max(vs))
                    cuts.append([r4(at), r4(len(y) / SR)])
                    L += [y, Z(GAP)]
                    at += (len(y) + secs(GAP)) / SR
                mm[k] = dict(vol=r4(max(vs)), cuts=cuts)
            z = np.concatenate(L)
            meta[p] = dict(file='sfx/p_%s.mp3' % p, len=r4(len(z) / SR), names=mm)
            jobs.append((p, z, Q.get(p, '-q:a 5'), 17500))
    todo = jobs
    for turn in range(4):                                         # mp3 로 줄이면 봉우리가 조금 솟는다. -1dB 를 넘으면 그만큼 낮춰 다시 굽고, 낮춘 만큼 vol 을 올린다
        R, nxt = batch(todo), []
        for p, z, q, lo in todo:
            f, y = R[p]
            m = meta[p]
            m['tp'] = round(truepeak(y), 2)
            if m['tp'] > -1.0 and turn < 3:
                k = db(-1.25 - m['tp'])
                for e in m['names'].values():
                    e['vol'] = r4(e['vol'] / k)
                nxt.append((p, z * k, q, lo))
                continue
            m['size'] = os.path.getsize(f)
            os.makedirs(os.path.join(G, 'shared', 'sfx'), exist_ok=True)
            os.replace(f, os.path.join(G, 'shared', m['file']))
            print('%-14s %6.1f kB  %5.1f s  %3.0f kbps  TP %.2f%s  %s' % (p, m['size'] / 1000, m['len'], m['size'] * 8 / m['len'] / 1000, m['tp'], '' if abs(len(y) - len(z)) < 2 else ' 길이 다름 %d' % (len(y) - len(z)), ' '.join(m['names'])), flush=True)
        todo = nxt
        if not todo:
            break
    old = json.load(open(META)) if os.path.exists(META) else {}   # 그사이 다른 묶음을 구운 기록이 있으면 살린다
    done = {j[0] for j in jobs}
    meta = {**old, **{k: v for k, v in meta.items() if k in done or k not in old}}
    json.dump(meta, open(META, 'w'), indent=0)
    return meta


def manifest():
    meta = json.load(open(META))
    man = {'note': '소리 목록. shared/audio.js 가 읽는다. tools/audio/pack.py 가 만든다. files 안의 cuts=[시작 초, 길이 초]', 'sfx': {}, 'music': {}, 'ambient': {}}
    for p, m in meta.items():
        for k, e in m['names'].items():
            d = REG.get(k)
            if not d:
                continue
            if d['st'] and d['loop']:
                man['ambient'][k] = dict(file=m['file'], loop=True, vol=e['vol'], len=m['len'], loopStart=m['loop'][0], loopEnd=m['loop'][1])
            elif d['loop']:
                man['sfx'][k] = dict(files=[m['file']], vol=e['vol'], max=d['max'], len=m['len'], loopStart=m['loop'][0], loopEnd=m['loop'][1])
            else:
                s = dict(files=[m['file']], cuts=e['cuts'], len=m['len'], vol=e['vol'], max=d['max'], gap=d['gap'], jitter=d['jit'])
                if k in FAR:
                    s['far'] = FAR[k]
                if d['pack'] in UI:
                    s['ui'] = 1
                if k in DUCK:
                    s['duck'] = DUCK[k]
                if k in HIT:
                    s['hit'] = HIT[k]
                man['sfx'][k] = s
    for k, v in ALIAS.items():
        if k not in man['sfx'] and v in man['sfx']:
            man['sfx'][k] = man['sfx'][v]
    mu = os.path.join(ART, 'music_meta.json')
    if os.path.exists(mu):
        man['music'] = json.load(open(mu))
        for k, d in man['music'].items():
            if k.startswith('g3_'):
                d['warm'] = WARM3
            elif k.startswith('battle_') or k == 'boss':
                d['warm'] = WARM
            if THEN.get(k) in man['music']:
                d['then'] = THEN[k]
            a = [x for x in ALT.get(k, []) if x in man['music']]
            if a:
                d['alt'] = a
    s = json.dumps(man, ensure_ascii=False, separators=(',', ':'))
    s = s.replace('},"', '},\n"').replace('":{"', '":{\n"', 0)
    p = os.path.join(G, 'shared', 'audio.json')
    t = '%s.%d' % (p, os.getpid())
    open(t, 'w').write(s)
    os.replace(t, p)
    tot = sum(os.path.getsize(f) for f in glob.glob(os.path.join(G, 'shared', 'sfx', '*')))
    mt = sum(os.path.getsize(f) for f in glob.glob(os.path.join(G, 'shared', 'music', '*')))
    print('sfx %d names, ambient %d, music %d | sfx+amb %.2f MB, music %.2f MB, files %d' % (len(man['sfx']), len(man['ambient']), len(man['music']), tot / 1e6, mt / 1e6, len(glob.glob(os.path.join(G, 'shared', 'sfx', '*'))) + len(glob.glob(os.path.join(G, 'shared', 'music', '*')))))


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('-')]
    if '--manifest' not in sys.argv:
        bake(a or None)
    manifest()
