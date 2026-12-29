# 게임들이 부르는 소리 이름을 모아 목록(audio.json)에 있는지 본다: python -I uses.py
import re, glob, json, os
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
M = json.load(open(G + '/shared/audio.json'))
have = {'sfx': set(M['sfx']), 'music': set(M['music']), 'ambient': set(M['ambient'])}
use = {}
for f in glob.glob(G + '/g[123]/**/*.js', recursive=True) + glob.glob(G + '/shared/*.js') + glob.glob(G + '/g[123]/**/*.json', recursive=True):
    if '/vendor/' in f or os.path.getsize(f) > 3e6:
        continue
    s = open(f, errors='ignore').read()
    for kind, pat in (('sfx', r"(?:audio\.|\b)(?:sfx|loop)\(\s*'([a-z0-9_]+)'"), ('music', r"(?:audio\.)music\(\s*'([a-z0-9_]+)'"), ('ambient', r"(?:audio\.)ambient\(\s*'([a-z0-9_]+)'"), ('music', r"\bmusic\s*:\s*'([a-z0-9_]+)'"), ('ambient', r"\bambient\s*:\s*'([a-z0-9_]+)'"), ('sfx', r"\bsfx\s*:\s*'([a-z0-9_]+)'")):
        for n in re.findall(pat, s):
            use.setdefault((kind, n), set()).add(os.path.relpath(f, G))
for (k, n), fs in sorted(use.items()):
    ok = n in have[k] or (k == 'sfx' and n in have['ambient'])
    if not ok:
        print('없음', k, n, sorted(fs)[:4])
print(len(use), '가지 이름을 쓴다')
print('쓰는 이름:', ' '.join(sorted({n for k, n in use})))
