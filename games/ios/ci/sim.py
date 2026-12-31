#!/usr/bin/env python3
"""GitHub 의 맥에서 쓸 시험기(시뮬레이터)를 하나 새로 만든다.

    python3 sim.py iphone|ipad <이름>

지금 고른 Xcode 가 쓸 수 있는 iOS 런타임 가운데 17.5 이상이면서 가장 새것을 고르고,
그 런타임이 받쳐 주는 기기 가운데 가장 새 '보통 아이폰'(또는 보통 아이패드)을 골라 만든다.
한 줄로 적는다: UDID|기기 이름|런타임 이름|런타임 빌드
"""
import json
import re
import subprocess
import sys


def sh(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True, timeout=90).stdout


def ver(s):
    return tuple(int(x) for x in re.findall(r'\d+', str(s))[:3])


def runtime(runtimes, sdk):
    ok = [r for r in runtimes if r.get('isAvailable') and (r.get('platform') == 'iOS' or str(r.get('name', '')).startswith('iOS ')) and ver(r.get('version', '0')) >= (17, 5)]
    if not ok:
        return None
    fit = [r for r in ok if ver(r['version'])[:2] <= sdk[:2]] or ok        # Xcode 의 SDK 보다 새 런타임은 되도록 피한다
    return max(fit, key=lambda r: ver(r['version']))


def numbered(types, pattern):
    hit = [(int(m.group(1)), t) for t in types for m in [re.fullmatch(pattern, t.get('name', ''))] if m]
    return max(hit, key=lambda x: x[0])[1] if hit else None


def device(types, kind):
    if kind == 'iphone':
        phones = [t for t in types if t.get('productFamily') == 'iPhone' or t.get('name', '').startswith('iPhone')]
        return numbered(phones, r'iPhone (\d+)') or numbered(phones, r'iPhone (\d+) Pro') or (phones[-1] if phones else None)
    pads = [t for t in types if t.get('productFamily') == 'iPad' or t.get('name', '').startswith('iPad')]
    for pattern in (r'iPad \(A\d+\)', r'iPad \(\d+th generation\)', r'iPad Air 11-inch.*', r'iPad Pro 11-inch.*', r'iPad mini.*'):
        hit = [t for t in pads if re.fullmatch(pattern, t.get('name', ''))]
        if hit:
            return hit[-1]
    return pads[-1] if pads else None


def main():
    kind, name = sys.argv[1], sys.argv[2]
    sdk = ver(sh('xcrun', '--sdk', 'iphonesimulator', '--show-sdk-version').strip())
    rt = runtime(json.loads(sh('xcrun', 'simctl', 'list', 'runtimes', '-j'))['runtimes'], sdk)
    if not rt:
        sys.exit('17.5 이상의 iOS 시험기 런타임이 없습니다')
    dt = device(rt.get('supportedDeviceTypes', []), kind)
    if not dt:
        sys.exit(f"{rt.get('name')} 에 맞는 {kind} 기기 종류가 없습니다")
    udid = sh('xcrun', 'simctl', 'create', name, dt['identifier'], rt['identifier']).strip()
    print('|'.join([udid, dt['name'], rt.get('name', ''), rt.get('buildversion', '')]))


if __name__ == '__main__':
    main()
