#!/usr/bin/env python3
"""GitHub 의 맥에서 쓸 시험기(시뮬레이터)를 하나 새로 만든다.

    python3 sim.py iphone|ipad <이름> [내보낼 일꾼을 적을 파일]

지금 고른 Xcode 가 쓸 수 있는 iOS 런타임(17.5 이상)을 새것부터 보면서, 가장 새 '보통 아이폰'(또는 보통 아이패드)이 있는 첫 런타임을 골라 만든다.
가장 새 런타임이라고 늘 보통 아이폰이 있는 것은 아니다: iOS 27.1 의 것에는 접는 아이폰(iPhone Duo)만 들어 있고, 그 시험기에서는 화면이 찍히지 않는다.
한 줄로 적는다: UDID|기기 이름|런타임 이름|런타임 빌드

파일을 주면, 우리 시험과 상관없는 시험기 속 일꾼(위젯, 시리, 건강, 뉴스, 지도 …)의 이름을 한 줄에 하나씩, 맥을 많이 쓰는 것부터 적는다.
새로 만든 시험기는 처음 켜질 때 이 일꾼들이 한꺼번에 돌아 맥의 셈틀 3개에 부담이 700 까지 쌓였다. smoke.sh boot 가 켜자마자 이들을 내보낸다.
"""
import glob
import json
import os
import plistlib
import re
import subprocess
import sys

QUIET = re.compile(r'chronod|assistantd|assistant_service|siri|biome|suggestd|duetexpert|proactive|knowledge|intelligence|generative|triald|contextstored|parsec|searchd|spotlight|linkd|modelmanager|momentsd'
                   r'|health|fitness|newsd|weather|tipsd|stocks|podcast|\.maps|navd|geod|routined|watchlist|videosubscription|voicememo|gamed|gamecenter|itunes|appstore|amsengagement|askpermission|asktod|financed|passd'
                   r'|cloudphoto|photoanalysis|mediaanalysis|familycircle|findmy|homed|homeenergy|nano|screentime|usagetracking|remindd|callhistory|translationd|studentd|progressd|apsd|diagnosticd', re.I)
FIRST = ['chronod', 'healthd', 'healthappd', 'fitness', 'intelligence', 'generative', 'biome', 'newsd', 'photoanalysis', 'mediaanalysis', 'suggestd', 'proactive', 'maps', 'geod', 'weather']      # chronod 가 위젯(하나에 메모리 250MB 쯤)을 수십 개 불러낸다
KEEP = re.compile(r'springboard|backboard|runningboard|install|webkit|safari|sharing|migrat|security|simulator', re.I)


def sh(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True, timeout=90).stdout


def ver(s):
    return tuple(int(x) for x in re.findall(r'\d+', str(s))[:3])


def fitting(runtimes, sdk):
    """쓸 수 있는 iOS 런타임을 새것부터"""
    ok = [r for r in runtimes if r.get('isAvailable') and (r.get('platform') == 'iOS' or str(r.get('name', '')).startswith('iOS ')) and ver(r.get('version', '0')) >= (17, 5)]
    fit = [r for r in ok if ver(r['version'])[:2] <= sdk[:2]] or ok        # Xcode 의 SDK 보다 새 런타임은 되도록 피한다
    return sorted(fit, key=lambda r: ver(r['version']), reverse=True)


def numbered(types, pattern):
    hit = [(int(m.group(1)), t) for t in types for m in [re.fullmatch(pattern, t.get('name', ''))] if m]
    return max(hit, key=lambda x: x[0])[1] if hit else None


def plain(types, kind):
    """보통 아이폰이나 보통 아이패드. 없으면 None"""
    if kind == 'iphone':
        phones = [t for t in types if t.get('productFamily') == 'iPhone' or t.get('name', '').startswith('iPhone')]
        return numbered(phones, r'iPhone (\d+)') or numbered(phones, r'iPhone (\d+) Pro')
    pads = [t for t in types if t.get('productFamily') == 'iPad' or t.get('name', '').startswith('iPad')]
    for pattern in (r'iPad \(A\d+\)', r'iPad \(\d+th generation\)', r'iPad Air 11-inch.*', r'iPad Pro 11-inch.*', r'iPad mini.*'):
        hit = [t for t in pads if re.fullmatch(pattern, t.get('name', ''))]
        if hit:
            return hit[-1]
    return None


def quiet(rt, path):
    root, names = rt.get('runtimeRoot') or '', set()
    for f in glob.glob(os.path.join(root, 'System/Library/Launch[DA]*/*.plist')):
        try:
            with open(f, 'rb') as h:
                label = plistlib.load(h).get('Label', '')
        except Exception:
            continue
        if QUIET.search(label) and not KEEP.search(label):
            names.add(label)
    names = sorted(names, key=lambda n: (next((i for i, w in enumerate(FIRST) if w in n.lower()), len(FIRST)), n))
    with open(path, 'w') as h:
        h.write('\n'.join(names) + '\n')
    print(f'내보낼 일꾼 {len(names)}개: ' + ' '.join(n.replace('com.apple.', '') for n in names), file=sys.stderr)


def main():
    kind, name = sys.argv[1], sys.argv[2]
    sdk = ver(sh('xcrun', '--sdk', 'iphonesimulator', '--show-sdk-version').strip())
    rts = fitting(json.loads(sh('xcrun', 'simctl', 'list', 'runtimes', '-j'))['runtimes'], sdk)
    if not rts:
        sys.exit('17.5 이상의 iOS 시험기 런타임이 없습니다')
    rt, dt = next(((r, d) for r in rts for d in [plain(r.get('supportedDeviceTypes', []), kind)] if d), (None, None))
    if not dt:
        sys.exit(f"보통 {kind} 이 있는 런타임이 없습니다: " + ', '.join(f"{r.get('name')} ({len(r.get('supportedDeviceTypes', []))}가지)" for r in rts))
    if rt is not rts[0]:
        print(f"{rts[0].get('name')} 에는 보통 {kind} 이 없어 {rt.get('name')} 을 씀", file=sys.stderr)
    udid = sh('xcrun', 'simctl', 'create', name, dt['identifier'], rt['identifier']).strip()
    if len(sys.argv) > 3:
        quiet(rt, sys.argv[3])
    print('|'.join([udid, dt['name'], rt.get('name', ''), rt.get('buildversion', '')]))


if __name__ == '__main__':
    main()
