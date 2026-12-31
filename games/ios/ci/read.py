#!/usr/bin/env python3
"""시험에서 나온 것을 읽어 판단하는 도구 (smoke.sh 가 부른다).

    read.py look <화면.png>            텅 빈 화면인가. "그림 …" 이면 0, "빈 화면 …" 이면 1 로 끝난다
    read.py battle <g1|g2|g3> <기록>   싸움 화면에 갔는가, 싸움이 10초 넘게 흘렀는가, 100장 넘게 그렸는가. 됐으면 0
    read.py fighting <g1|g2|g3> <기록> 마지막 살핌 줄에서 지금 싸우고 있는가(싸움 화면이고 시계가 흐르는 중). 그러면 0
    read.py pages <기록…>              화면마다: 본 시간, 그린 장수, 메모리(처음→끝, 가장 많을 때), 오류와 경고, 없는 파일
    read.py swaps <기록>               그림을 맡는 과정이 도중에 바뀌었으면(죽고 새로 켜졌으면) 그 번호들
    read.py lost <죽인 것> <기록…>     시험이 죽이지 않았는데 웹 화면이나 그림을 맡는 과정이 죽은 적이 있는가. 없으면 0, 한 번이면 1, 더 많으면 2
    read.py last <이름> <기록>         마지막 살핌 줄에서 그 값 하나 (pid 는 '웹 화면/그림' 과정의 번호, mem 은 '앱/웹 화면/그림' 의 MB)
    read.py foot <웹 화면/그림>        두 과정(번호)이 지금 쥔 메모리(MB)를 띄어 적는다
    read.py peak <웹 화면/그림> <기록> <줄> <글> <초>   기록의 그 줄 뒤에 그 글이 나올 때까지 두 과정의 메모리를 재어, 가장 많을 때를 적는다. 끝내 나오지 않으면 1
    read.py load <load.txt>            맥이 가장 힘들었던 때
    read.py crash <폴더> [맥의 폴더…]  앱이나 웹 화면이 스스로 죽은 기록에서 까닭과 자리. 맥의 폴더에서는 그 밖에 죽은 것의 이름만
    read.py app <Keepers.app> <all|g1|g2|g3> [store]   앱 꾸러미를 열어 이름표, 홈 화면의 이름, 아이콘, 방향, 담긴 게임이 맞는지. store 는 정식 출시용(시험 단추가 없어야 한다). 맞으면 0
    read.py apps <listapps.plist> <g1 g2 g3 …>         시험기에 깔린 앱의 목록에서: 게임 하나만 담은 앱들이 나란히 깔려 있고 저마다 맞는지. 맞으면 0

<기록> 은 앱이 표준 오류에 남긴 줄이다(App/AppDelegate.swift 의 Log, App/GameViewController.swift 의 살핌).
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
ID = 'com.orehoreh.keepers'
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
def look(png):
    with tempfile.TemporaryDirectory() as d:
        bmp = os.path.join(d, 'a.bmp')
        subprocess.run(['sips', '-Z', '120', '-s', 'format', 'bmp', png, '--out', bmp], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
        with open(bmp, 'rb') as f:
            b = f.read()
    off, (w, h), bits = struct.unpack_from('<I', b, 10)[0], struct.unpack_from('<ii', b, 18), struct.unpack_from('<H', b, 28)[0]
    n, step, row = bits // 8, abs(h), (w * bits + 31) // 32 * 4
    px = [(b[i + 2], b[i + 1], b[i]) for y in range(step) for i in range(off + y * row, off + y * row + w * n, n)]
    lum = [.3 * r + .59 * g + .11 * bl for r, g, bl in px]
    mean = sum(lum) / len(lum)
    dev = (sum((x - mean) ** 2 for x in lum) / len(lum)) ** .5
    top = collections.Counter((r >> 4, g >> 4, bl >> 4) for r, g, bl in px).most_common(1)[0][1] / len(px)
    blank = dev < 4 or top > .97
    print(f"{'빈 화면' if blank else '그림'}: 밝기 {mean:.0f}, 흩어짐 {dev:.0f}, 한 색이 {top * 100:.0f}%")
    return 1 if blank else 0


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
    ends = [f"{k} {F[0]['fight'].get(k)}→{F[-1]['fight'].get(k)}" for k in ('kills', 'enemy', 'ours', 'alive', 'targets', 'wave') if k in (F[-1].get('fight') or {})]
    print(f"싸우는 것을 {len(F)}번 봄({(len(F) - 1) * 5}초쯤), 싸움 시계로 {ran:.0f}초 흐름, "
          f"그 사이 그린 장수 {frames}, 1초 장수 가장 적을 때 {min(fps)} 가운데 {sorted(fps)[len(fps) // 2]} 많을 때 {max(fps)}, 한 장에 그린 덩어리 {calls} 세모 {tris}, 품질 {s.get('quality', '?')}, 도화지 {F[-1].get('canvas')}, {' · '.join(ends)}, 장치 {F[-1].get('gl')}")
    if ran >= 10 and frames >= 100 and calls > 0:
        return 0
    print('싸움 화면에는 갔으나 싸움이 제대로 흐르지 않음(시계 10초, 100장이 되지 않음): 됐다고 치지 않음')
    return 1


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
            m = [[int(v) for v in p['mem'].split('/')] for p in r['probe'] if re.fullmatch(r'\d+(/\d+)+', str(p.get('mem') or ''))]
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


# 앱은 '과정이 닫힘' 이라고 적고 같은 게임을 다시 연다. <죽인 것> 은 시험이 일부러 죽일 때마다 그때의 기록 이름을 한 줄씩 적어 둔 것이다.
# 그림 과정이 죽으면 게임은 앱이 알아차릴 때까지 빈 그림을 읽으려다 오류를 남긴다. 그 오류는 게임의 탓이 아니므로 이름을 바꾸어 적는다(까닭이 된 일은 여기서 따로 센다)
def lost(killed, *paths):
    with open(killed, encoding='utf-8') as f:
        asked, out = collections.Counter(f.read().split('\n')), []
    for path in filter(os.path.exists, paths):      # 아무것도 켜 보지 못했으면 기록도 없다
        with open(path, encoding='utf-8', errors='replace') as f:
            old = f.read().split('\n')
        new, start, n = list(old), 0, 0
        for i, x in enumerate(old):
            if x.startswith('[oreh] 열기 '):
                start = i
            elif re.match(r'\[oreh\] (뒤에 있는 동안 )?(그림|화면) 과정이 닫힘', x):
                n += 1
                for j in range(start, i) if '그림 과정' in x else ():
                    if re.search('InvalidStateError|그림 장치를 잃음', old[j]):
                        new[j] = old[j].replace('[oreh] 화면 오류: ', '[oreh] 화면 오류(그림 과정을 잃은 뒤): ', 1)
        if new != old:
            with open(path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(new))
        out += [os.path.basename(path)[:-4]] * (n - asked[path])
    print(' '.join(out))
    return min(len(out), 2)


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


def peak(pids, path, mark, text, secs):
    P, top, line, k, end = pids.split('/')[:2], [0, 0], '', 0, time.time() + float(secs)
    while not line and time.time() < end:
        top = [max(t, held(p)) for t, p in zip(top, P)]
        if k % 10 == 0:
            with open(path, encoding='utf-8', errors='replace') as f:
                line = next((x for x in f.read().split('\n')[int(mark):] if text in x), '')
        k += 1
        time.sleep(.03)
    print(f"{text.strip()}: 가장 많을 때 웹 화면 {top[0]}MB, 그림 {top[1]}MB ({line.split(text, 1)[1].strip() if line else '끝나지 않음'})")
    return 0 if line else 1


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
        names = [x.split('\t')[0] for x in f.read().split('\n') if x]
    one, test = which != 'all', which != 'all' and not store
    parts, trial = sorted({n.split('/')[0] for n in names}), [n for n in names if n.endswith('/trial.js')]
    way = [x.replace('UIInterfaceOrientation', '') for x in p.get('UISupportedInterfaceOrientations', [])]
    icon = ((p.get('CFBundleIcons') or {}).get('CFBundlePrimaryIcon') or {}).get('CFBundleIconName')
    want = {'이름표': (p.get('CFBundleIdentifier'), ID + (f'.{which}' if one else '') + ('.test' if test else '')),
            '이름': (p.get('CFBundleDisplayName'), (NAME[which] + (' 시험' if test else '')) if one else '지켜낸 사람들'),
            '아이콘': (icon, 'AppIcon' + (f'-{which}' if one else '')),
            '아이폰의 방향': (way, WAY[which]),
            '켜질 때의 바탕': ((p.get('UILaunchScreen') or {}).get('UIColorName'), 'Night' if one else 'Launch'),
            '돌아올 자리의 이름표': (p.get('NSUserActivityTypes'), [f"{p.get('CFBundleIdentifier')}.at"]),
            '담긴 것': (parts, [which] if one else ['g1', 'g2', 'g3', 'hub']),
            '발열 점검': (trial, [f'{which}/trial.js'] if test else [])}
    bad = [f'{k} {a}(바라던 것 {b})' for k, (a, b) in want.items() if a != b]
    if one:
        with open(os.path.join(path, f'web/{which}/index.html'), encoding='utf-8') as f:
            if ('trial.js' in f.read()) != test:
                bad.append('index.html 의 발열 점검 한 줄')
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, L in os.walk(path) for f in L) / 1e6
    return f"{p.get('CFBundleIdentifier')} 「{p.get('CFBundleDisplayName')}」 아이콘 {icon}, 방향 {'+'.join(way)}, 담긴 것 {'+'.join(parts)} {len(names)}개, 발열 점검 {'있음' if trial else '없음'}, {size:.0f}MB", bad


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
    if ours:
        out.append('함께 깔린 다른 것: ' + ' '.join(ours))
        wrong = 1
    print(' | '.join(out))
    return 1 if wrong else 0


if __name__ == '__main__':
    what, a = sys.argv[1], sys.argv[2:]
    sys.exit({'app': app, 'apps': apps, 'look': look, 'battle': battle, 'fighting': fighting, 'last': last, 'swaps': swaps, 'lost': lost, 'foot': foot, 'peak': peak, 'load': load, 'crash': crash}[what](*a) if what != 'pages' else pages(a))
