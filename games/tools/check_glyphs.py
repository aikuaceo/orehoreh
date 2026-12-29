#!/usr/bin/env python3
# 글꼴에 없는 글자를 찾는다. 글을 고치거나 늘린 뒤, 포장하기 전에 돌린다.
#   /opt/art/bin/python -I tools/check_glyphs.py g1 [g2 g3]      (fontTools 필요)
# 화면에 나올 수 있는 글(js·json·html·css 의 문자열)에 쓰인 한글과 기호가 그 게임이 쓰는 글꼴마다 들어 있는지 본다.
# 빠진 글자가 있으면 그 글자만 다른 글꼴로 그려져 줄이 울퉁불퉁해진다. 빠진 것이 있으면 1로 끝난다.
import os, re, sys, glob, json
from fontTools.ttLib import TTFont
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAN = re.compile('[가-힣]')
def strip(t):                                    # 주석을 뺀다(문자열 안의 // 는 남긴다)
    t = re.sub(r'/\*.*?\*/', ' ', t, flags=re.S)
    return '\n'.join(re.sub(r'(?<![:\'"`\\])//[^\'"`]*$', '', l) for l in t.split('\n'))
def texts(root, skip=()):
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in ('vendor', 'node_modules', 'fonts')]
        for f in fs:
            p = os.path.join(d, f)
            if f.endswith(('.js', '.mjs', '.html', '.css')) or (f.endswith('.json') and size(p) < 400000):
                if any(s in p for s in skip): continue
                try:
                    t = open(p, encoding='utf8').read()
                    if not f.endswith('.css') and not HAN.search(t): continue      # 한글이 없는 자료(모형 묶음)는 빨리 지나간다
                    yield p, strip(t)
                except (UnicodeDecodeError, FileNotFoundError): pass
def size(p):                                     # 다른 사람이 막 바꾸고 있는 파일은 건너뛴다
    try: return os.path.getsize(p)
    except OSError: return 1 << 30
def han(c): return '가' <= c <= '힣'
fonts = {os.path.basename(p)[:-6]: set(TTFont(p, lazy=True).getBestCmap()) for p in sorted(glob.glob(G + '/shared/fonts/*.woff2')) if not os.path.basename(p).startswith('record-')}
bad = 0
for game in (sys.argv[1:] or ['g1', 'g2', 'g3']):
    used, where = {}, {}
    for root in (f'{G}/{game}', f'{G}/shared'):
        for p, t in texts(root, ('nations.js',)):
            for m in re.finditer(r'[가-힣]+', t):
                for c in m.group(0):
                    if c not in used: used[c] = 0; where[c] = (os.path.relpath(p, G), t[max(0, m.start() - 8):m.end() + 6].replace('\n', ' '))
                    used[c] += 1
    css = ''.join(t for p, t in texts(f'{G}/{game}') if p.endswith(('.css', '.html', '.js')))
    mine = [f for f in fonts if f in css or re.sub(r'-\d+$|-Bold$', '', f) in css]
    print(f'■ {game}: 쓰인 한글 {len(used)}자, 쓰는 글꼴 {", ".join(mine) or "?"}')
    for f in mine or fonts:
        miss = sorted((c for c in used if ord(c) not in fonts[f]), key=lambda c: -used[c])
        if miss:
            bad += len(miss); print(f'  {f}: 빠진 글자 {len(miss)} → {"".join(miss[:60])}')
    allm = sorted({c for f in (mine or fonts) for c in used if ord(c) not in fonts[f]})
    for c in allm[:24]: print(f'     {c}  {where[c][0]}  「{where[c][1]}」')
print('빠진 글자 없음' if not bad else f'빠진 글자 모두 {bad}'); sys.exit(1 if bad else 0)
