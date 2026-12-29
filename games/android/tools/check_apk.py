# 다 만든 앱 파일을 다시 뜯어 본다: 누르지 않은 파일이 네 칸 자리에 맞는지, 꼭 있어야 할 것이 있는지, 넣으면 안 되는 것이 섞이지 않았는지.
#   python3 -I android/tools/check_apk.py <앱.apk>
import sys, struct, zipfile, collections, re
p = sys.argv[1]; z = zipfile.ZipFile(p); f = open(p, 'rb'); bad = []; ext = collections.Counter(); size = collections.Counter(); n = 0
for i in z.infolist():
    f.seek(i.header_offset); h = f.read(30); a, b = struct.unpack('<HH', h[26:30]); at = i.header_offset + 30 + a + b
    if i.compress_type == 0 and at % 4: bad.append(i.filename)
    e = i.filename.rsplit('.', 1)[-1]; ext[e] += 1; size[e] += i.compress_size; n += 1
names = set(z.namelist()); need = ['AndroidManifest.xml', 'classes.dex', 'resources.arsc', 'assets/same.txt', 'assets/hub/index.html', 'assets/g1/index.html', 'assets/g2/index.html', 'assets/g3/index.html']
print('파일', n, '| 자리 어긋남', len(bad), bad[:3], '| 빠진 것', [x for x in need if x not in names] or '없음', '| 깨진 것', z.testzip() or '없음')
odd = [x for x in names if re.search(r'(^|/)(ref|refs|bak|node_modules|\.git)/|\.(p12|jks|keystore|pem|map|bak|py|sh)$', x)]; print('섞이면 안 되는 것', odd[:8] or '없음'); same = [l.split('\t') for l in z.read('assets/same.txt').decode().splitlines() if l]; print('한 벌만 담은 것', len(same), '| 가리키는 곳이 없는 것', [a for a, b in same if 'assets/' + b not in names][:4] or '없음')
print('종류별 크기(MB)', ' · '.join(f'{k} {v / 1048576:.1f}' for k, v in size.most_common(9)))
