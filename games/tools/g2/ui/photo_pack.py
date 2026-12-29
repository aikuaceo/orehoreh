"""장소 사진을 게임에 넣는다: art/g2ui/photo_src/<전투 id>.jpg → g2/assets/ui/photo/p1.json … (첫 묶음 세 장, 나머지 여섯 장씩 묶은 webp, 780x500) 와 지도 카드용 작은 사진 한 장 photo/thumbs.webp, 목록 art.json
   /opt/art/bin/python -I tools/g2/ui/photo_pack.py"""
import os, glob, json, subprocess, base64, io, re; from PIL import Image, ImageEnhance, ImageStat
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); S = G + '/art/g2ui/photo_src/'; O = G + '/g2/assets/ui/photo/'; os.makedirs(O, exist_ok=True); L = sorted(glob.glob(S + '*.jpg')); P2 = G + '/art/g2ui/photo_peek/'; L += [f for f in sorted(glob.glob(P2 + '*.jpg')) if not os.path.exists(S + os.path.basename(f))];   # 진짜 임무에서 찍은 것이 먼저, 없으면 photo_still.py 의 그림
T, C = 116, 8; ids = []
sheet = Image.new('RGB', (T * C, T * ((len(L) + C - 1) // C or 1)))
ORD = re.findall(r"id:\s*'(\w+)'", open(G + '/shared/campaign.js', encoding='utf-8').read()); L.sort(key=lambda f: ORD.index(os.path.basename(f)[:-4]) if os.path.basename(f)[:-4] in ORD else 999); PK, where, N = {}, {}, 6      # 첫 묶음은 세 장: 첫 임무가 받는 양을 줄인다

for i, f in enumerate(L):
    k = os.path.basename(f)[:-4]; im = Image.open(f).convert('RGB'); b_ = io.BytesIO(); im.resize((780, round(780 * im.height / im.width)), Image.LANCZOS).save(b_, 'WEBP', quality=78, method=6); n = 'p1' if i < 3 else 'p%d' % ((i - 3) // N + 2); PK.setdefault(n, {})[k] = 'data:image/webp;base64,' + base64.b64encode(b_.getvalue()).decode(); where[k] = n
    w, h = im.size; s = int(h * .86); x = (w - s) // 2; y = int((h - s) * .55); t = im.crop((x, y, x + s, y + s)).resize((T, T), Image.LANCZOS); m = ImageStat.Stat(t.convert('L')).mean[0]
    if m < 62: t = ImageEnhance.Brightness(t).enhance(min(1.9, 62 / max(m, 8)))      # 밤 사진은 작은 칸에서 알아볼 수 있게 밝힌다
    sheet.paste(ImageEnhance.Contrast(t).enhance(1.08), (i % C * T, i // C * T)); ids.append(k)
if ids: sheet.save(O + 'thumbs.webp', quality=78, method=6); json.dump({'thumbs': {'cols': C, 'rows': sheet.height // T, 'ids': ids}, 'packs': where}, open(S + 'thumbs.json', 'w'))
for n, o in PK.items(): json.dump(o, open(O + n + '.json', 'w'))
for f in glob.glob(O + 'p*.json'):
    if os.path.basename(f)[:-5] not in PK: os.remove(f)
# 사진을 찍으면서 잰 바람·거리(<전투>.info.json)도 준비 화면 값에 넣는다. brief_info.mjs 로 잰 것이 더 새것이면 그대로 둔다
B = G + '/g2/assets/ui/brief.json'; J = json.load(open(B)) if os.path.exists(B) else {}; bt = os.path.getmtime(B) if J else 0; add = 0
for f in glob.glob(S + '*.info.json'):
    o = json.load(open(f))
    if o['id'] not in J or os.path.getmtime(f) > bt: J[o['id']] = {'wind': o['wind'], 'marks': o['marks']}; add += 1
if add: json.dump(J, open(B, 'w'), ensure_ascii=False, separators=(',', ':'))
print('사거리 카드', len(J), '임무', '(새로 %d)' % add)
print(len(ids), '장', round(sum(os.path.getsize(p) for p in glob.glob(O + '*.*')) / 1024), 'KB'); print(subprocess.run(['node', G + '/tools/g2/ui/art_index.mjs'], capture_output=True, text=True).stdout.strip())
