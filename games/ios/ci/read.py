#!/usr/bin/env python3
"""시험에서 나온 것을 읽어 판단하는 도구 (smoke.sh 가 부른다).

    read.py look <화면.png>            텅 빈 화면인가. "그림 …" 이면 0, "빈 화면 …" 이면 1 로 끝난다
    read.py battle <g1|g2|g3> <기록>   싸움 화면에 갔는가, 싸움이 10초 넘게 흘렀는가, 100장 넘게 그렸는가, 메모리가 터무니없이 커지지 않았는가. 됐으면 0
    read.py fighting <g1|g2|g3> <기록> 마지막 살핌 줄에서 지금 싸우고 있는가(싸움 화면이고 시계가 흐르는 중). 그러면 0
    read.py pages <기록…>              화면마다: 본 시간, 그린 장수, 메모리(처음→끝, 가장 많을 때), 오류와 경고, 없는 파일
    read.py swaps <기록>               그림을 맡는 과정이 도중에 바뀌었으면(죽고 새로 켜졌으면) 그 번호들
    read.py lost <죽인 것> <load.txt> <기록…>   시험이 죽이지 않았는데 웹 화면이나 그림을 맡는 과정이 죽은 적이 있는가. 없으면 0, 맥이 멈춰 있던 바로 그때 한 번이면 10, 그 밖에는 11
    read.py last <이름> <기록>         마지막 살핌 줄에서 그 값 하나 (pid 는 '웹 화면/그림' 과정의 번호, mem 은 '앱/웹 화면/그림' 의 MB)
    read.py foot <웹 화면/그림>        두 과정(번호)이 지금 쥔 메모리(MB)를 띄어 적는다
    read.py peak <웹 화면/그림> <기록> <줄> <초>        기록의 그 줄 뒤에서 ci/again.js 가 끝날 때까지 두 과정의 메모리를 쉬지 않고 재어, 가장 많을 때를 적는다. 도중에 멈췄거나 끝나지 않으면 1
    read.py again <기록> <줄>          그 줄 뒤에서 ci/again.js 가 전투를 마치고 쉴 때마다의 메모리. 두 전투를 한 바퀴 더 돌아도 60MB 넘게 늘지 않았으면 0, 늘었으면 2, 다 재지 못했으면 1
    read.py opening <g1|g2|g3> <기록> <줄>   그 줄 뒤에서 ci/again.js 가 전투를 하나 여는 데 걸린 시간들(싸움의 시계로 흐른 만큼은 뺀다). 평균이 그 게임의 여느 때를 크게 넘지 않았으면 0, 넘었으면 2, 재지 못했으면 1
    read.py long <기록> <줄>           그 줄 뒤에서 서로 다른 전투 넷을 세 바퀴 이어 한 메모리(smoke.sh long). 마지막 바퀴의 평균이 둘째 바퀴보다 50MB 넘게 늘지 않았으면 0, 늘었으면 2, 다 재지 못했으면 1
    read.py rest <기록> <줄>           그 줄 뒤의 마지막 살핌 셋에서 가장 작을 때의 메모리: 웹 화면과 그림(MB)을 띄어 적는다
    read.py stands <g1|g2|g3> <기록>   게임이 눕지 않고 바로 서 있는가, 그 게임이 그릴 줄 아는 꼴의 자리를 받았는가. 맞으면 0
    read.py differ <앞.png> <뒤.png>   두 그림에서 달라진 점이 몇 % 인가. 10% 가 넘으면 0
    read.py load <load.txt>            맥이 가장 힘들었던 때
    read.py crash <폴더> [맥의 폴더…]  앱이나 웹 화면이 스스로 죽은 기록에서 까닭과 자리. 맥의 폴더에서는 그 밖에 죽은 것의 이름만
    read.py app <Keepers.app> <all|g1|g2|g3> [store]   앱 꾸러미를 열어 이름표, 홈 화면의 이름, 아이콘, 방향, 담긴 게임이 맞는지. store 는 정식 출시용(시험 단추도, 시연뿐인 '함께하기' 화면도 없어야 한다). 맞으면 0
    read.py apps <listapps.plist> <g1 g2 g3 …>         시험기에 깔린 앱의 목록에서: 게임 하나만 담은 앱들(그리고 함께 깔린 정식 출시용)이 나란히 깔려 있고 저마다 맞는지. 맞으면 0

<기록> 은 앱이 표준 오류에 남긴 줄이다(App/AppDelegate.swift 의 Log, App/GameViewController.swift 의 살핌).
이 글 자체가 잘못되어 멈추면 3 으로 끝난다: '아니다'(1)와 헷갈리지 않게 하려는 것이다.
"""
import collections
import ctypes
import glob
import json
import os
import plistlib
import re
import struct
import subprocess
import sys
import tempfile
import time

FIGHT = {'g1': 'battle', 'g2': 'mission', 'g3': 'field'}
NAME = {'g1': '방어선', 'g2': '저격수', 'g3': '무명'}
ID = os.environ.get('OREH_ID_BASE') or 'com.orehoreh.keepers'      # 앱 이름표의 앞부분. TestFlight 로 올릴 때만 저장소의 변수로 바꿀 수 있다(testflight.sh)
WAY = {'all': ['Portrait', 'LandscapeLeft', 'LandscapeRight'], 'g1': ['LandscapeLeft', 'LandscapeRight'], 'g2': ['Portrait'], 'g3': ['LandscapeLeft', 'LandscapeRight']}


def lines(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            return [x[7:] for x in f.read().split('\n') if x.startswith('[oreh] ')]
    except OSError:
        return []


def probes(path):
    out = []
    for x in lines(path):
        if x.startswith('살핌 {'):
            try:
                out.append(json.loads(x[3:]))
            except ValueError:
                pass
    return out


# ── 화면이 비었는가: 작게 줄여(sips) 밝기가 얼마나 흩어져 있는지, 한 색이 얼마나 덮고 있는지 본다
def dots(png):
    with tempfile.TemporaryDirectory() as d:
        bmp = os.path.join(d, 'a.bmp')
        subprocess.run(['sips', '-Z', '120', '-s', 'format', 'bmp', png, '--out', bmp], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
        with open(bmp, 'rb') as f:
            b = f.read()
    off, (w, h), bits = struct.unpack_from('<I', b, 10)[0], struct.unpack_from('<ii', b, 18), struct.unpack_from('<H', b, 28)[0]
    n, step, row = bits // 8, abs(h), (w * bits + 31) // 32 * 4
    return [(b[i + 2], b[i + 1], b[i]) for y in range(step) for i in range(off + y * row, off + y * row + w * n, n)]


def look(png, least='4'):
    """찍은 화면이 비었는지. least 는 '그림'으로 칠 가장 작은 흩어짐: 가림막('중대를 모으는 중')과 안내 글은 10 아래, 그려진 첫 화면과 싸움은 28 위로 나온다"""
    px = dots(png)
    lum = [.3 * r + .59 * g + .11 * bl for r, g, bl in px]
    mean = sum(lum) / len(lum)
    dev = (sum((x - mean) ** 2 for x in lum) / len(lum)) ** .5
    top = collections.Counter((r >> 4, g >> 4, bl >> 4) for r, g, bl in px).most_common(1)[0][1] / len(px)
    blank = dev < float(least) or top > .97
    print(f"{'빈 화면' if blank else '그림'}: 밝기 {mean:.0f}, 흩어짐 {dev:.0f}, 한 색이 {top * 100:.0f}%")
    return 1 if blank else 0


def differ(before, after):
    a, b = dots(before), dots(after)
    far = 100 if len(a) != len(b) else sum(max(abs(x - y) for x, y in zip(p, q)) > 24 for p, q in zip(a, b)) * 100 // len(a)
    print(f'{far}%')
    return 0 if far > 10 else 1


# ── 싸움
def battle(game, path):
    P = [p for p in probes(path) if f'/{game}/' in p.get('href', '')]
    F = [p for p in P if p.get('ready') and p.get('screen') == FIGHT[game]]
    if not F:
        last = P[-1] if P else {}
        print(f"싸움 화면({FIGHT[game]})을 본 적이 없음. 마지막: 화면 {last.get('screen')}, 글 {str(last.get('text'))[:80]!r}")
        return 1
    text = F[-1].get('text')
    F = [p for p in F if isinstance(p.get('fight'), dict) and isinstance(p['fight'].get('t'), (int, float))]      # 싸움의 시계가 있는 것만 싸움으로 친다: '전투를 열지 못했습니다' 라는 글이 떠 있어도 화면의 이름은 싸움이다
    if not F:
        print(f'싸움 화면({FIGHT[game]})에는 갔으나 싸움이 열리지 않음. 글: {str(text)[:120]!r}')
        return 1
    clock = [p['fight']['t'] for p in F]
    ran = sum(b - a for a, b in zip(clock, clock[1:]) if b > a)      # 싸움의 시계가 흐른 만큼(싸움이 여러 판이면 더한다)
    fps = [p.get('fps') or 0 for p in F]
    n = [(p.get('n') or {}).get('drawn', 0) for p in F]
    frames = sum(max(0, b - a) for a, b in zip(n, n[1:]))
    s = F[-1].get('stats') or {}
    calls = max([(p.get('stats') or {}).get('drawCalls') or (p.get('stats') or {}).get('calls') or 0 for p in F if isinstance(p.get('stats'), dict)] or [0])
    tris = max([(p.get('stats') or {}).get('tris') or 0 for p in F if isinstance(p.get('stats'), dict)] or [0])
    ends = [f"{k} {F[0]['fight'].get(k)}→{F[-1]['fight'].get(k)}" for k in ('enemy', 'ours', 'alive', 'targets', 'wave') if k in (F[-1].get('fight') or {})]
    hit = [p['fight']['kills'] for p in F if isinstance(p['fight'].get('kills'), (int, float))]
    if hit:
        ends.insert(0, f'쓰러뜨린 적 {sum(max(0, b - a) for a, b in zip(hit, hit[1:]))}')      # 판이 바뀌면 0 부터 다시 센다
    print(f"싸우는 것을 {len(F)}번 봄({(len(F) - 1) * 5}초쯤), 싸움 시계로 {ran:.0f}초 흐름, "
          f"그 사이 그린 장수 {frames}, 1초 장수 가장 적을 때 {min(fps)} 가운데 {sorted(fps)[len(fps) // 2]} 많을 때 {max(fps)}, 한 장에 그린 덩어리 {calls} 세모 {tris}, 품질 {s.get('quality', '?')}, 도화지 {F[-1].get('canvas')}, {' · '.join(ends)}, 장치 {F[-1].get('gl')}")
    # 싸우는 동안의 보통 값에는 좁은 잣대를 댄다. 방어선은 전투를 여는 몇 초 동안 그림만 1000MB 안팎까지 부풀었다 돌아온다(게임 쪽에서 고칠 일이다. README 의 5). 그 때문에 늘 빨갛다면 다른 잘못이 가려지므로,
    # 잠깐의 값에는 그보다 넉넉한 잣대를 대어 지금보다 나빠지면 걸리게 하고, 얼마나 부푸는지는 smoke.sh 의 again 이 따로 재어 사람이 보게 한다(LOOK)
    M = [x for x in map(weight, P) if x]
    web, gfx, mid = max([m[1] for m in M] or [0]), max([m[2] for m in M] or [0]), sorted(m[2] for m in map(weight, F) if m)
    mid = mid[len(mid) // 2] if mid else 0
    print(f'메모리는 웹 화면 {web}MB, 그림 {gfx}MB 까지, 싸우는 동안 그림은 보통 {mid}MB')
    if web > 1000 or gfx > 1400 or mid > 400:
        print('메모리가 너무 커짐(잣대 1000, 1400, 400)')
        return 1
    if ran >= 10 and frames >= 100 and calls > 0:
        return 0
    print('싸움 화면에는 갔으나 싸움이 제대로 흐르지 않음(시계 10초, 100장이 되지 않음): 됐다고 치지 않음')
    return 1


# 살핌 한 줄의 메모리 [앱, 웹 화면, 그림] (MB). 그림을 맡는 과정이 새로 켜지는 중이면 그 자리에 ? 가 온다
def weight(p):
    m = str(p.get('mem') or '')
    return [int(v) for v in m.split('/')] if re.fullmatch(r'\d+/\d+/\d+', m) else None


def fighting(game, path):
    P = probes(path)[-3:]
    F = [p for p in P if f'/{game}/' in p.get('href', '') and p.get('screen') == FIGHT[game] and isinstance(p.get('fight'), dict)]
    t = [p['fight'].get('t') or 0 for p in F]
    now = bool(F) and F[-1] is P[-1] and t[-1] > 0 and (len(t) < 2 or t[-1] > t[-2])
    print(f"시계 {t[-1] if t else 0}초, 1초에 {F[-1].get('fps') if F else 0}장")
    return 0 if now else 1


# ── 화면마다 셈
def pages(paths):
    for path in paths:
        rows, cur = [], None
        for x in lines(path):
            if x.startswith('열기 '):
                cur = {'url': x[3:].split('/', 3)[-1], 'probe': [], 'err': [], 'warn': [], 'miss': []}
                rows.append(cur)
            elif cur is None:
                continue
            elif x.startswith('살핌 {'):
                try:
                    cur['probe'].append(json.loads(x[3:]))
                except ValueError:
                    pass
            elif x.startswith('화면 오류: '):
                cur['err'].append(x[7:])
            elif x.startswith('화면 경고: '):
                cur['warn'].append(x[7:])
            elif x.startswith('없는 파일 ') or x.startswith('열지 못함'):
                cur['miss'].append(x)
        for r in rows:
            n = [(p.get('n') or {}) for p in r['probe']]
            seen = collections.Counter(str(p.get('screen')) for p in r['probe'])
            print(f"{os.path.basename(path)[:-4]} · {r['url']}: 살핌 {len(r['probe'])}번, 그린 장수 {max([x.get('drawn', 0) for x in n] or [0])}(부른 횟수 {max([x.get('raf', 0) for x in n] or [0])}), "
                  f"오류 {len(r['err'])}, 경고 {len(r['warn'])}, 없는 파일 {len(r['miss'])}, 화면 {' '.join(f'{k}×{v}' for k, v in seen.items()) or '-'}")
            m = [x for x in map(weight, r['probe']) if x]
            if m:
                print('    메모리(MB): ' + ', '.join(f"{name} {m[0][i]}→{m[-1][i]}(가장 많을 때 {max(x[i] for x in m)})" for i, name in enumerate(('앱', '웹 화면', '그림')) if i < len(m[0])) + f", {(len(m) - 1) * 5}초쯤 동안")
            if swapped(r['probe']):
                print('    그림을 맡는 과정이 죽고 새로 켜짐: ' + swapped(r['probe']))
            for kind, L in (('오류', r['err']), ('경고', r['warn']), ('빠짐', r['miss'])):
                for t, k in collections.Counter(L).most_common(6):
                    print(f"    {kind}{f' ×{k}' if k > 1 else ''}: {t[:260]}")
    return 0


# 살핌 줄의 pid 는 '웹 화면/그림'. 뒤의 것이 바뀌었으면 그 사이에 그림을 맡는 과정이 죽은 것이다(앱이 죽은 것은 아니지만, 담아 둔 그림이 날아간다)
def swapped(P):
    g = [str(p.get('pid') or '').partition('/')[2] for p in P]
    g = [x for x, y in zip(g, [''] + g) if x and x != '0' and x != y]
    return ' → '.join(g) if len(g) > 1 else ''


def swaps(path):
    print(swapped(probes(path)))
    return 0


# 앱은 '과정이 닫힘 … 시:분:초' 라고 적고 같은 게임을 다시 연다. <죽인 것> 에는 시험이 일부러 죽일 때마다 '시:분:초 기록 이름' 을 한 줄씩 적어 둔다: 죽인 뒤 2분 안에 같은 기록에 나온 것은 그 일로 친다.
# 그 밖에 죽은 것은 앱이 알아차려 다시 열었더라도 놀던 사람이 하던 싸움을 잃는 일이므로 '안 됨'이다. 다만 파수꾼(guard.sh, 11초쯤마다 적는다)마저 30초 넘게 적지 못한 바로 그때라면, 맥이 멈춰 그림을 맡는 과정이 대답하지 못한 것이다.
# 그림 과정이 죽으면 게임은 앱이 알아차릴 때까지 빈 그림을 읽으려다 오류를 남긴다. 그 오류는 게임의 탓이 아니므로 이름을 바꾸어 적는다(까닭이 된 일은 여기서 따로 센다)
def seconds(t):
    h, m, x = t.split(':')
    return int(h) * 3600 + int(m) * 60 + int(x)


def later(a, b):
    return (b - a) % 3600      # a 부터 b 까지 몇 초. 시험기와 맥의 시간대가 달라도, 자정을 넘겨도 맞게 분과 초만 본다(한 갈래는 45분을 넘지 않는다)


def lost(killed, load, *paths):
    with open(killed, encoding='utf-8') as f:
        K = [[seconds(x.split(' ', 1)[0]), x.split(' ', 1)[1], False] for x in f.read().split('\n') if x]
    with open(load, encoding='utf-8') as f:
        T = [seconds(x[:8]) for x in f if ' 메모리단계 ' in x]
    stalls, out = [(a, later(a, b)) for a, b in zip(T, T[1:]) if later(a, b) > 30], []
    for path in filter(os.path.exists, paths):      # 아무것도 켜 보지 못했으면 기록도 없다
        with open(path, encoding='utf-8', errors='replace') as f:
            old = f.read().split('\n')
        new, start = list(old), 0
        for i, x in enumerate(old):
            if x.startswith('[oreh] 열기 '):
                start = i
                continue
            m = re.match(r'\[oreh\] (?:뒤에 있는 동안 )?(그림|화면) 과정이 닫힘.*?(\d\d:\d\d:\d\d)?$', x)
            if not m:
                continue
            when = seconds(m.group(2)) if m.group(2) else None
            mine = next((k for k in K if not k[2] and k[1] == path and when is not None and later(k[0] - 5, when) <= 125), None)      # 죽인 때는 죽이고 나서 적으므로 앱의 줄보다 조금 늦을 수 있다
            if mine:
                mine[2] = True
            else:
                out.append((f"{os.path.basename(path)[:-4]} {x[7:]}", when is not None and any(later(a, when) <= n + 10 for a, n in stalls)))
            for j in range(start, i) if m.group(1) == '그림' else ():
                if re.search('InvalidStateError|그림 장치를 잃음', old[j]):
                    new[j] = old[j].replace('[oreh] 화면 오류: ', '[oreh] 화면 오류(그림 과정을 잃은 뒤): ', 1)
        if new != old:
            with open(path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(new))
    print(' / '.join(t + (' (맥이 멈춰 있던 때)' if held else '') for t, held in out))
    return 0 if not out else 10 if len(out) == 1 and out[0][1] else 11


def last(name, path):
    P = probes(path)
    v = P[-1].get(name) if P else None
    print('' if v is None else v)
    return 0


# ── 어떤 일을 하는 동안 과정들의 메모리가 어디까지 커지는가. 맥이 세어 주는 값(phys_footprint)으로, 아이폰이 메모리가 모자라 앱을 끌 때 보는 것과 같은 값이다
def held(pid):
    b = (ctypes.c_uint64 * 64)()
    try:
        if ctypes.CDLL('/usr/lib/libproc.dylib').proc_pid_rusage(int(pid), 0, b) == 0:
            return b[9] >> 20
    except (OSError, ValueError):
        pass
    r = subprocess.run(['ps', '-o', 'rss=', '-p', str(pid)], capture_output=True, text=True).stdout.strip()      # 알려 주지 않으면 ps 의 값으로
    return int(r) // 1024 if r.isdigit() else 0


def foot(pids):
    print(*[held(p) for p in pids.split('/')[:2]])
    return 0


def peak(pids, path, mark, secs):
    P, top, line, k, end = pids.split('/')[:2], [0, 0], '', 0, time.time() + float(secs)
    while not line and time.time() < end:
        top = [max(t, held(p)) for t, p in zip(top, P)]
        if k % 10 == 0:
            with open(path, encoding='utf-8', errors='replace') as f:
                line = next((x for x in f.read().split('\n')[int(mark):] if re.search('화면 경고: 되풀이 (끝|멈춤)', x)), '')
        k += 1
        time.sleep(.03)
    print(f"가장 많을 때 웹 화면 {top[0]}MB, 그림 {top[1]}MB ({line.split('경고: ', 1)[1] if line else '끝나지 않음'})")
    return 0 if '되풀이 끝' in line else 1


def after(path, mark):
    with open(path, encoding='utf-8', errors='replace') as f:
        return f.read().split('\n')[int(mark):]


def again(path, mark):
    near, R = [], []
    for x in after(path, mark):
        if x.startswith('[oreh] 살핌 {'):
            try:
                near.append(weight(json.loads(x[10:])))
            except ValueError:
                pass
        elif x.startswith('[oreh] 화면 경고: 되풀이 ') and '번째 쉼 끝 ' in x:
            m = [n for n in near[-2:] if n]      # 쉬는 동안의 마지막 두 줄에서 작은 쪽
            R.append((x.split(':')[-1], min(n[1] for n in m), min(n[2] for n in m)) if m else (x.split(':')[-1], 0, 0))
    print(' → '.join(f'{b} {w}/{g}MB' for b, w, g in R) + ' (전투를 마치고 쉴 때의 웹 화면/그림)')
    if len(R) < 4 or not all(w and g for _, w, g in R):
        print('다 재지 못함')
        return 1
    more = [R[-1][i] - R[-3][i] for i in (1, 2)]      # 같은 전투끼리, 두 전투를 한 바퀴 더 돌기 앞(둘째)과 뒤(넷째). 이 둘은 smoke.sh 가 버린 것을 치우게 한 뒤의 값이다. 첫째는 한 번 읽어 두고 계속 쓰는 것이 아직 덜 찼으므로 견주지 않는다
    print(f'한 바퀴 더 돌아 늘어난 것: 웹 화면 {more[0]:+d}MB, 그림 {more[1]:+d}MB')
    return 2 if max(more) > 60 else 0


# 전투를 여는 데 걸린 시간. 그림 메모리를 아끼려던 고침이 아이폰에서만 방어선의 전투를 세 배 늦게 열리게 한 적이 있는데(여느 때 5~10초, 그때 14~27초), 메모리만 보던 시험은 그대로 통과했다
# 맥이 힘들 때를 헤아려 여느 때의 평균(7초, 19초, 7초)에 넉넉히 더한 값을 넘을 때만 사람이 보게 한다
SLOW = {'g1': 13, 'g2': 32, 'g3': 15}


def opening(game, path, mark):
    T = [int(m[2]) - float(m[1]) for m in (re.search(r'화면 경고: 되풀이 \d+번째 전투를 마침 .*싸움 시계 ([\d.]+)초까지 \((\d+)초 걸림\)', x) for x in after(path, mark)) if m]
    if not T:
        print('재지 못함')
        return 1
    mean = sum(T) / len(T)
    print(f"전투를 하나 여는 데 평균 {mean:.0f}초 ({', '.join(f'{t:.0f}' for t in T)}초)" + (f' - 여느 때보다 크게 느림({SLOW[game]}초를 넘음)' if mean > SLOW[game] else ''))
    return 2 if mean > SLOW[game] else 0


# 오래 이어 하기: 서로 다른 전투 넷을 세 바퀴. 판마다 버린 것을 치우게 한 뒤의 값이라, 바퀴끼리 견주면 쌓이는지가 보인다. 첫 바퀴는 한 번 읽어 두고 계속 쓰는 것이 차는 동안이므로 견주지 않는다
def long(path, mark):
    near, R = [], []
    for x in after(path, mark):
        if x.startswith('[oreh] 살핌 {'):
            try:
                near.append(weight(json.loads(x[10:])))
            except ValueError:
                pass
        elif x.startswith('[oreh] 화면 경고: 되풀이 ') and '번째 쉼 끝 ' in x:
            m = [n for n in near[-2:] if n]
            R.append((x.split(':')[-1], min(n[1] for n in m), min(n[2] for n in m)) if m else (x.split(':')[-1], 0, 0))
    k = len({r[0] for r in R}) or 1
    for i in range(0, len(R), k):
        print(f"{i // k + 1}바퀴: " + ', '.join(f'{b} {w}/{g}MB' for b, w, g in R[i:i + k]))
    if len(R) < 3 * k or not all(w and g for _, w, g in R):
        print(f'다 재지 못함({len(R)}판)')
        return 1
    mean = [[sum(r[j] for r in R[i:i + k]) / k for j in (1, 2)] for i in range(0, len(R) - k + 1, k)]
    more = [mean[-1][j] - mean[1][j] for j in (0, 1)]
    print(f'바퀴마다의 평균(웹 화면/그림): ' + ' → '.join(f'{w:.0f}/{g:.0f}MB' for w, g in mean) + f'. 둘째 바퀴에서 마지막 바퀴까지 늘어난 것: 웹 화면 {more[0]:+.0f}MB, 그림 {more[1]:+.0f}MB')
    return 2 if max(more) > 50 else 0


def rest(path, mark):
    M = [weight(json.loads(x[10:])) for x in after(path, mark) if x.startswith('[oreh] 살핌 {')]
    M = [m for m in M if m][-3:]
    print(min(m[1] for m in M), min(m[2] for m in M))
    return 0


# 게임은 받은 자리가 제 방향과 다르게 길쭉하면 90도 누워 그린다(shared/orient.js). 앱이 방향을 돌리거나 자리를 알맞게 주었으면 눕지 않는다
def stands(game, path):
    p = (probes(path) or [{}])[-1]
    w, h = (int(v) for v in str(p.get('size') or '0x0').split('x'))
    ok = p.get('rot') in ('0', None) and w > 0 and (w <= h * 1.41 if game == 'g2' else h <= w * 1.26)
    print(f"자리 {w}x{h}, {'바로 섬' if ok else '누웠거나 자리가 맞지 않음(rot ' + str(p.get('rot')) + ')'}")
    return 0 if ok else 1


def load(path):
    try:
        with open(path, encoding='utf-8') as f:
            L = [x for x in f.read().split('\n') if ' 메모리단계 ' in x]
    except OSError:
        L = []
    if not L:
        print('적은 것이 없음')
        return 0
    num = lambda r, x: float((re.search(r, x) or [0, 0])[1])
    print(f"{L[0][:8]}부터 {L[-1][:8]}까지 {len(L)}번 적음. 메모리단계 가장 높을 때 {max(num(r'메모리단계 (\d+)', x) for x in L):.0f}(1 보통, 2 모자람, 4 바닥), 남은 메모리 가장 적을 때 {min(num(r'남음 (\d+)%', x) for x in L):.0f}%, "
          f"스왑 가장 많을 때 {max(num(r'스왑 (\d+)MB', x) for x in L):.0f}MB, 디스크 가장 적을 때 {min(num(r'디스크 (\d+)MB', x) for x in L):.0f}MB, 부담 가장 클 때 {max(num(r'부담 ([\d.]+)', x) for x in L):.0f}")
    print(f"메모리(RSS) 가장 많을 때: 앱 {max(num(r'앱(\d+)', x) for x in L):.0f}MB, 웹 화면 {max(num(r'웹(\d+)', x) for x in L):.0f}MB(과정 {max(num(r'웹\d+\((\d+)개', x) for x in L):.0f}개까지), 그림 {max(num(r'그림(\d+)', x) for x in L):.0f}MB, "
          f"맥에서 대신 그리는 과정 {max(num(r'맥의그림(\d+)', x) for x in L):.0f}MB, 시험기의 과정 {max(num(r'시험기\d+\((\d+)개', x) for x in L):.0f}개까지")
    at = lambda x: sum(int(v) * k for v, k in zip(x[:8].split(':'), (3600, 60, 1)))
    gap = [(at(b) - at(a), a[:8]) for a, b in zip(L, L[1:]) if at(b) - at(a) > 30]
    if gap:
        print('파수꾼마저 멈춰 있던 때: ' + ', '.join(f'{t}부터 {n}초' for n, t in gap))
    step = max(1, len(L) // 40)
    for x in L[::step] + ([L[-1]] if (len(L) - 1) % step else []):
        print('  ' + x[:330])
    return 0


def crash(folder, *mac):
    hit = [f for f in sorted(glob.glob(os.path.join(folder, '*.ips'))) if re.search(r'keepers|webkit', os.path.basename(f), re.I)]
    for f in hit:
        try:
            with open(f, encoding='utf-8', errors='replace') as h:
                head, body = h.readline(), h.read()
            j = json.loads(body)
            t = j.get('threads', [])[j.get('faultingThread', 0)] if j.get('threads') else {}
            img = j.get('usedImages', [])
            fr = [f"{x.get('symbol') or hex(x.get('imageOffset', 0))} ({(img[x['imageIndex']].get('name') if x.get('imageIndex', -1) < len(img) else '?')})" for x in t.get('frames', [])[:14]]
            print(f"{os.path.basename(f)}: {j.get('procName')} {json.dumps(j.get('exception'), ensure_ascii=False)} {json.dumps(j.get('termination'), ensure_ascii=False)[:300]} {json.dumps(j.get('asi'), ensure_ascii=False)[:400]}")
            print('    ' + ' < '.join(fr))
        except Exception as e:
            print(f'{os.path.basename(f)}: 읽지 못함 {e}')
    other = collections.Counter()
    for f in [f for d in mac for f in glob.glob(os.path.join(d, '*.ips'))]:
        name = re.sub(r'-\d{4}-\d\d-\d\d-\d+.*$', '', os.path.basename(f))
        if re.search(r'keepers|webkit', name, re.I):
            continue
        try:
            with open(f, encoding='utf-8', errors='replace') as h:
                h.readline()
                j = json.loads(h.read())
            if name == 'JetsamEvent':      # 맥이 메모리가 모자라 끈 것들: 무엇을, 왜, 얼마나 쥐고 있을 때
                size = (j.get('memoryStatus') or {}).get('pageSize') or 16384
                K = [f"{p.get('name')} {p['reason']} {p.get('rpages', 0) * size >> 20}MB" for p in j.get('processes', []) if p.get('reason')]
                print(f"맥이 메모리가 모자라 끈 것({os.path.basename(f)}, 가장 큰 것 {j.get('largestProcess')}): {', '.join(K[:12]) or '없음'}")
            why = (j.get('termination') or {}).get('indicator') or (j.get('exception') or {}).get('signal') or j.get('reason') or ''
        except Exception:
            why = ''
        other[f'{name}({str(why)[:60]})' if why else name] += 1
    if other:
        print('그 밖에 이 맥에서 죽은 것(우리 앱이 아님): ' + ', '.join(f'{n}×{k}' for n, k in other.most_common(14)))
    return len(hit)


# ── 앱 꾸러미 열어 보기: build.mjs 가 적은 대로 나왔는가
def inside(path, which, store):
    with open(os.path.join(path, 'Info.plist'), 'rb') as f:
        p = plistlib.load(f)
    with open(os.path.join(path, 'web/files.txt'), encoding='utf-8') as f:
        real = dict((x.split('\t') * 2)[:2] for x in f.read().split('\n') if x)      # 이름 → 실제로 담긴 이름(똑같은 파일은 한 벌만 담는다)
    names = list(real)

    def text(name):
        with open(os.path.join(path, 'web', real[name]), encoding='utf-8') as f:
            return f.read()
    one, test = which != 'all', which != 'all' and not store
    parts, trial = sorted({n.split('/')[0] for n in names}), [n for n in names if n.endswith('/trial.js')]
    way = [x.replace('UIInterfaceOrientation', '') for x in p.get('UISupportedInterfaceOrientations', [])]
    # 시연뿐인 '함께하기'가 열리는 게임: index.html 에 정식이라는 표가 없거나, 기록 화면이 그 표를 보지 않으면 열린다(build.mjs 가 --release 에서만 표를 넣는다)
    give = [g for g in parts if g != 'hub' and not ('<meta name="store" content="apple">' in text(f'{g}/index.html') and 'meta[name="store"]' in text(f'{g}/shared/record_ui.js') and text(f'{g}/shared/record.js').count('STORE') > 3)]
    code = [g for g in parts if any(re.search('후원사 영상이 들어갈 자리입니다|결제하지 않습니다|마음 보태기|시연이라', text(n)) for n in names if n.startswith(g + '/') and re.search(r'\.m?js$', n))]      # 그 화면의 코드(shared/record_give.js)가 담긴 곳. 정식 출시용에는 아예 없어야 한다
    icon = ((p.get('CFBundleIcons') or {}).get('CFBundlePrimaryIcon') or {}).get('CFBundleIconName')
    want = {'이름표': (p.get('CFBundleIdentifier'), ID + (f'.{which}' if one else '') + ('.test' if test else '')),
            '이름': (p.get('CFBundleDisplayName'), (NAME[which] + (' 시험' if test else '')) if one else '지켜낸 사람들'),
            '아이콘': (icon, 'AppIcon' + (f'-{which}' if one else '')),
            '아이폰의 방향': (way, WAY[which]),
            '켜질 때의 바탕': ((p.get('UILaunchScreen') or {}).get('UIColorName'), 'Night' if one else 'Launch'),
            '돌아올 자리의 이름표': (p.get('NSUserActivityTypes'), [f"{p.get('CFBundleIdentifier')}.at"]),
            '담긴 것': (parts, [which] if one else ['g1', 'g2', 'g3', 'hub']),
            '발열 점검': (trial, [f'{which}/trial.js'] if test else []),
            "시연뿐인 '함께하기'": (bool(give), not store),
            '그 화면의 코드': (code, [] if store else parts)}
    bad = [f'{k} {a}(바라던 것 {b})' for k, (a, b) in want.items() if a != b]
    if one:
        if ('trial.js' in text(f'{which}/index.html')) != test:
            bad.append('index.html 의 발열 점검 한 줄')
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, L in os.walk(path) for f in L) / 1e6
    return f"{p.get('CFBundleIdentifier')} 「{p.get('CFBundleDisplayName')}」 아이콘 {icon}, 방향 {'+'.join(way)}, 담긴 것 {'+'.join(parts)} {len(names)}개, 발열 점검 {'있음' if trial else '없음'}, 시연뿐인 '함께하기' {'있음' if give else '없음'}, 버전 {p.get('CFBundleShortVersionString')}({p.get('CFBundleVersion')}), {size:.0f}MB", bad


def app(path, which, store=''):
    line, bad = inside(path, which, store == 'store')
    print(line + (' / 틀린 것: ' + '; '.join(bad) if bad else ''))
    return 1 if bad else 0


def apps(listing, *want):
    with open(listing, 'rb') as f:
        ours = {k: v for k, v in plistlib.load(f).items() if k.startswith(ID)}
    out, wrong = [], 0
    for g in want:
        a = ours.pop(f'{ID}.{g}.test', None)
        if not a:
            out.append(f'{g}: 깔려 있지 않음')
            wrong = 1
            continue
        line, bad = inside(a['Path'], g, False)
        shown = a.get('CFBundleDisplayName')      # 시험기가 홈 화면에 쓰는 이름
        if shown != f'{NAME[g]} 시험':
            bad.append(f'시험기가 아는 이름 {shown}')
        out.append(line + (' / 틀린 것: ' + '; '.join(bad) if bad else ''))
        wrong = wrong or bool(bad)
    for g in NAME:      # 정식 출시용은 이름표가 달라(.test 가 없다) 시험용과 나란히 깔린다
        a = ours.pop(f'{ID}.{g}', None)
        if a:
            line, bad = inside(a['Path'], g, True)
            out.append('나란히 깔린 정식 출시용: ' + line + (' / 틀린 것: ' + '; '.join(bad) if bad else ''))
            wrong = wrong or bool(bad)
    a = ours.pop(ID, None)      # 모두 담은 앱. 대문을 보는 갈래에는 함께 깔려 있다. 이름표가 달라 서로 덮어쓰지 않는다
    if a:
        line, bad = inside(a['Path'], 'all', False)
        out.append('나란히 깔린 모두 담은 앱: ' + line + (' / 틀린 것: ' + '; '.join(bad) if bad else ''))
        wrong = wrong or bool(bad)
    if ours:
        out.append('함께 깔린 다른 것: ' + ' '.join(ours))
        wrong = 1
    print(' | '.join(out))
    return 1 if wrong else 0


if __name__ == '__main__':
    what, a = sys.argv[1], sys.argv[2:]
    try:
        rc = {'app': app, 'apps': apps, 'look': look, 'differ': differ, 'battle': battle, 'fighting': fighting, 'last': last, 'swaps': swaps, 'lost': lost, 'foot': foot, 'peak': peak, 'again': again, 'opening': opening, 'long': long, 'rest': rest, 'stands': stands, 'load': load, 'crash': crash}[what](*a) if what != 'pages' else pages(a)
    except Exception as e:
        print(f'read.py {what} 가 멈춤: {type(e).__name__} {e}', file=sys.stderr)
        rc = 3
    sys.exit(rc)
