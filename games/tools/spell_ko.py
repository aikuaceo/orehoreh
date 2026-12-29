#!/usr/bin/env python3
"""한글 맞춤법 검사: 게임 코드·자료·글에서 한국어 낱말을 뽑아 hunspell(ko)로 확인한다.
쓰는 법: python3 -I tools/spell_ko.py g1/js shared/campaign.js [...]        (폴더나 파일)
        python3 -I tools/spell_ko.py --allow tools/spell_ok.txt g2/js
결과: 사전에 없는 낱말, 나온 횟수, 처음 나온 자리와 앞뒤 글. 고유명사는 맞는 말이어도 나올 수 있으니 눈으로 고른다.
맞는 말로 확인한 낱말은 tools/spell_ok.txt 에 한 줄에 하나씩 적으면 다음부터 나오지 않는다."""
import os, re, subprocess, sys, collections
here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]; allow = os.path.join(here, 'spell_ok.txt')
if args and args[0] == '--allow': allow = args[1]; args = args[2:]
ok = set()
if os.path.exists(allow): ok = {l.strip() for l in open(allow, encoding='utf8') if l.strip() and not l.startswith('#')}
files = []
for a in args:
    if os.path.isdir(a):
        for d, _, fs in os.walk(a):
            if 'vendor' in d or '/assets/' in d + '/': continue
            files += [os.path.join(d, f) for f in fs if f.endswith(('.js', '.mjs', '.html', '.md', '.txt', '.csv'))]
    else: files.append(a)
where = {}; count = collections.Counter()
for f in sorted(files):
    t = open(f, encoding='utf8', errors='replace').read()
    if f.endswith(('.js', '.mjs')):                                      # 주석은 빼고 글자열만
        t = re.sub(r'/\*[\s\S]*?\*/', lambda m: '\n' * m[0].count('\n'), t); t = re.sub(r'(^|[\s;{},)])//[^\n]*', r'\1', t)
    for n, line in enumerate(t.split('\n'), 1):
        for m in re.finditer(r'[가-힣]+', line):
            w = m[0]
            if len(w) < 2: continue
            count[w] += 1
            if w not in where: where[w] = (os.path.relpath(f), n, line[max(0, m.start() - 26):m.end() + 22].strip())
JOSA = '은 는 이 가 을 를 의 에 에서 에게 에는 에도 에만 에서는 에서도 로 으로 로는 으로는 로도 와 과 도 만 까지 부터 처럼 보다 마다 라 이라 라고 이라고 라는 이라는 란 이란 나 이나 야 이야 아 입니다 였습니다 이었습니다 들 들이 들은 들을 들의 들에게 들도 쯤 씩 뿐 밖에 한테 께 께서 하고 랑 이랑 요 이요 여 이여 엔 에선 인 일 였다 이다 예요 이에요 죠 이죠 든 이든 대로 조차 마저 끼리'.split()
JOSA = sorted(set(JOSA), key=len, reverse=True); memo = {}
def known(w):                                                              # 확인한 낱말(줄기)들이 이어지고 끝에 토씨가 붙은 꼴이면 맞다
    if w in memo: return memo[w]
    r = w in ok
    if not r:
        for i in range(len(w), 1, -1):
            if w[:i] in ok and (not w[i:] or w[i:] in JOSA or known(w[i:])): r = True; break
    memo[w] = r; return r
words = [w for w in where if not known(w)]
out = subprocess.run(['hunspell', '-d', 'ko', '-i', 'utf-8', '-l'], input='\n'.join(words), capture_output=True, text=True).stdout.split('\n')
bad = [w for w in dict.fromkeys(out) if w]
sus = re.compile(r'[쎩쏜뜬경][누니]|끄어|닝다|습니[^다까]|읍니다|됬|됌|안되요|되요|할께|햇|엇습|잇습|웬지|몇일|어의없|금새|설겆|희안|역활|댓가|오랫만|뵈요|꺼에요|꺼야|건내|들어나|일일히|곰곰히|깨끗히|틈틈히|갯수|촛점|헛점|싯점|잇점')
print(f'낱말 {len(where)}개 가운데 확인할 낱말 {len(bad)}개')
for w in sorted(bad, key=lambda w: (0 if sus.search(w) else 1, -count[w], w)):
    f, n, c = where.get(w, ('?', 0, '')); print(f"{'!!' if sus.search(w) else '  '} {w} x{count[w]}  {f}:{n}  …{c}…")
extra = [w for w in where if sus.search(w) and w not in bad]
if extra: print('사전에는 있지만 자주 틀리는 꼴:', ', '.join(f"{w}({where[w][0]}:{where[w][1]})" for w in extra[:40]))
