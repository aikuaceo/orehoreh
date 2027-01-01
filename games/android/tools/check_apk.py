# 다 만든 앱 파일을 다시 뜯어 본다: 누르지 않은 파일이 네 칸 자리에 맞는지, 꼭 있어야 할 것이 있는지, 넣으면 안 되는 것이 섞이지 않았는지.
#   python3 -I android/tools/check_apk.py <앱.apk>      잘못된 것이 있으면 1 로 끝난다
# 모두 담은 앱인지 게임 하나만 담은 앱인지는 앱 이름표(id)로 안다. 담긴 것을 보고 짐작하지 않으므로, 게임이 빠진 채 만들어진 앱을 '하나만 담은 앱'으로 잘못 보지 않는다.
import sys, os, struct, zipfile, collections, re
p = sys.argv[1]; z = zipfile.ZipFile(p); f = open(p, 'rb'); bad = []; ext = collections.Counter(); size = collections.Counter(); n = 0; wrong = []; HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def pool(b, at):                                                                                    # 안드로이드가 쓰는 글자 묶음
    k, _, flags, start = struct.unpack_from('<IIII', b, at + 8); out = []; two = lambda s: (b[s] & 127) << 8 | b[s + 1] if b[s] & 128 else b[s]
    for i in range(k):
        s = at + start + struct.unpack_from('<I', b, at + 28 + 4 * i)[0]
        if flags & 256: s += 2 if b[s] & 128 else 1; m = two(s); s += 2 if b[s] & 128 else 1; out.append(b[s:s + m].decode('utf-8', 'replace'))
        else: m, = struct.unpack_from('<H', b, s); out.append(b[s + 2:s + 2 + 2 * m].decode('utf-16-le', 'replace'))
    return out
def tags(b):                                                                                        # 앱 설명서(AndroidManifest.xml)의 꼬리표들: [(이름, {속성: 글})]
    at, S, out = 8, [], []
    while at < len(b):
        t, _, m = struct.unpack_from('<HHI', b, at)
        if t == 1: S = pool(b, at)
        if t == 0x102: name, s, w, k = struct.unpack_from('<IHHH', b, at + 20); A = [struct.unpack_from('<IIIHBBI', b, at + 16 + s + w * i) for i in range(k)]; out.append((S[name], {S[a[1]]: S[a[2]] if a[2] < len(S) else a[6] for a in A}))
        at += m
    return out
for i in z.infolist():
    f.seek(i.header_offset); h = f.read(30); a, b = struct.unpack('<HH', h[26:30]); at = i.header_offset + 30 + a + b
    if i.compress_type == 0 and at % 4: bad.append(i.filename)
    e = i.filename.rsplit('.', 1)[-1]; ext[e] += 1; size[e] += i.compress_size; n += 1
names = set(z.namelist()); base = ['AndroidManifest.xml', 'classes.dex', 'resources.arsc', 'assets/same.txt']; T = tags(z.read('AndroidManifest.xml')); id = T[0][1]['package']; who = re.fullmatch(r'com\.orehoreh\.keepers(?:\.(g[123]))?(\.test)?', id); one = who and who[1]; test = bool(who and who[2])
label = ({'g1': '방어선', 'g2': '저격수', 'g3': '무명'}[one] + ' 시험' * test) if one else '지켜낸 사람들'; words = pool(z.read('resources.arsc'), 12); seen = [w for w in words if not w.startswith('res/')]
print('앱 이름표', id, '| 이름', ' · '.join(seen), '|', f'게임 하나만({one})' if one else '모두 담은 앱', '| 시험용' if test else '| 정식용'); wrong += [f'모르는 앱 이름표 {id}'] * (not who) + [f'이름이 {label} 이어야 함'] * (label not in seen)
edition = T[0][1].get('versionName'); print('판 이름', edition); wrong += [f"정식용의 판 이름에 시험이라는 말이 있음: {edition}"] * bool(one and not test and re.search('시험|시연', str(edition)))      # 전화기의 앱 정보와 장터에 그대로 보인다
if one: print('건너뜀: 대문과 나머지 두 게임이 들어 있는지는 보지 않는다. 게임 하나만 담은 앱이다(대신 섞여 들지 않았는지 본다)')
need = base + [f'assets/{g}/index.html' for g in ([one] if one else ['hub', 'g1', 'g2', 'g3'])]; gone = [x for x in need if x not in names]; broken = z.testzip()
print('파일', n, '| 자리 어긋남', len(bad), bad[:3], '| 빠진 것', gone or '없음', '| 깨진 것', broken or '없음'); wrong += [f'자리 어긋남 {len(bad)}'] * bool(bad) + [f'빠진 것 {gone}'] * bool(gone) + [f'깨진 것 {broken}'] * bool(broken)
odd = [x for x in names if re.search(r'(^|/)(ref|refs|bak|node_modules|\.git)/|\.(p12|jks|keystore|pem|map|bak|py|sh)$', x)] + [x for x in sorted(names) if x.startswith('assets/') and x not in base and x.split('/')[1] not in ([one] if one else ['hub', 'g1', 'g2', 'g3'])]; print('섞이면 안 되는 것', odd[:8] or '없음'); same = [l.split('\t') for l in z.read('assets/same.txt').decode().splitlines() if l]; lost = [a for a, b in same if 'assets/' + b not in names]; print('한 벌만 담은 것', len(same), '| 가리키는 곳이 없는 것', lost[:4] or '없음'); wrong += [f'섞이면 안 되는 것 {len(odd)}'] * bool(odd) + [f'가리키는 곳이 없는 것 {len(lost)}'] * bool(lost)
# 발열 점검 단추(trial.js): 게임 하나만 담은 시험 앱에만 있어야 한다
page = lambda g: z.read(f'assets/{g}/index.html') if f'assets/{g}/index.html' in names else b''; want = bool(one and test); has = [g for g in ('hub', 'g1', 'g2', 'g3') if f'assets/{g}/trial.js' in names or b'trial.js' in page(g)]; both = bool(one) and f'assets/{one}/trial.js' in names and b'src="./trial.js"' in page(one); ok = both if want else not has
print('발열 점검 단추', '있음' if both else has or '없음', '(게임 하나만 담은 시험 앱이므로 있어야 한다)' if want else '(없어야 한다: ' + ('정식 앱' if one else '모두 담은 앱은 대문에서 점검한다') + ')'); wrong += ['발열 점검 단추'] * (not ok)
# 정식으로 내는 앱이라는 표: 있어야 아직 시연뿐인 '함께하기'가 열리지 않는다(shared/record_ui.js 의 STORE). 시험 앱에는 없어야 한다
mark = [g for g in ('hub', 'g1', 'g2', 'g3') if b'<meta name="store" content="play">' in page(g)]; fit = mark == ([one] if one and not test else []); print('정식이라는 표', mark or '없음', '(시연뿐인 함께하기를 닫는다)' if mark else ''); wrong += ['정식이라는 표'] * (not fit)
if one and not test:      # 표를 넣어도 기록 화면이 그것을 보지 않는 옛 묶음이면 시연이 그대로 열린다
    code = b''.join(z.read(x) for x in names if x.startswith(f'assets/{one}/') and x.endswith('.js')); heed = b'meta[name="store"]' in code and re.search(rb'!STORE\b', code) is not None; print('그 표를 보는 기록 화면', '있음' if heed else '없음'); wrong += ['정식이라는 표를 보지 않는 묶음(시연이 그대로 열린다)'] * (not heed)
# 그 화면의 코드(shared/record_give.js, 게임을 묶으면 c_….js): 정식 앱에는 아예 없어야 하고, 시험 앱에는 게임마다 꼭 한 벌이어야 한다
SAY = re.compile('후원사 영상이 들어갈 자리입니다|결제하지 않습니다|마음 보태기|시연이라'.encode()); demo = collections.Counter(x.split('/')[1] for x in names if x.startswith('assets/') and re.search(r'\.m?js$', x) and SAY.search(z.read(x))); demo.update(a.split('/')[0] for a, b in same if re.search(r'\.m?js$', a) and SAY.search(z.read('assets/' + b) if 'assets/' + b in names else b''))
ok = dict(demo) == ({} if one and not test else {g: 1 for g in ([one] if one else ['hub', 'g1', 'g2', 'g3'])}); print('함께하기 시연의 코드', dict(demo) or '없음', '' if ok else '(정식 앱에는 없어야 하고 시험 앱에는 게임마다 하나)'); wrong += ['함께하기 시연의 코드'] * (not ok)
# 여러 앱을 함께 깔 때 부딪치는 것: 이름표 말고도 자료 창구(provider)와 새로 만든 권한의 이름은 전화기 안에서 하나뿐이어야 하고, 한 사용자로 묶는 표시(sharedUserId)는 없어야 한다
clash = [f'{t} {a[k]}' for t, k in (('provider', 'authorities'), ('permission', 'name'), ('permission-group', 'name'), ('permission-tree', 'name')) for q, a in T if q == t and not str(a.get(k)).startswith(id + '.')] + [f'sharedUserId {a["sharedUserId"]}' for q, a in T if 'sharedUserId' in a]
pics = {q: os.path.join(HERE, 'only', one, 'drawable-nodpi', q) if one else os.path.join(HERE, 'res/drawable-nodpi', q) for q in ('ic_back.webp', 'ic_front.webp')}; differ = [q for q, s in pics.items() if [z.read(x) for x in names if re.fullmatch(r'res/drawable-nodpi[^/]*/' + re.escape(q), x)] != [open(s, 'rb').read()]]
print('함께 깔 때 부딪칠 것', clash or '없음', '| 제 아이콘이 아닌 것', differ or '없음'); wrong += clash + [f'아이콘 {q}' for q in differ]
print('종류별 크기(MB)', ' · '.join(f'{k} {v / 1048576:.1f}' for k, v in size.most_common(9)))
print('이상 없음' if not wrong else '!! 잘못된 것: ' + ' / '.join(wrong)); sys.exit(bool(wrong))
