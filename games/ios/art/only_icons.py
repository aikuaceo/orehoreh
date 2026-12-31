# 게임 하나만 담은 앱(build.mjs --only)의 아이콘 셋, 1024칸. 안드로이드 것(android/only)과 같은 그림이다.
#   안드로이드에 넣은 그림은 보이는 자리가 288칸뿐이라 늘리면 흐려진다. 그래서 그것을 그린 붓(android/art/only.py)을 그대로 읽어 큰 종이에 다시 그린다. 쓰는 그림은 모두 이 게임들 안에 있는 것이다.
#   아이폰은 표시의 모서리를 스스로 둥글게 깎으므로 네모 그대로, 투명한 곳 없이(RGB) 낸다. 작은 크기들은 Xcode 가 이 한 장으로 만든다.
#   /opt/art/bin/python -I ios/art/only_icons.py <games 폴더> <보기 그림.png>
import sys, os, json
from PIL import Image, ImageDraw
G, sample = sys.argv[1:3]; BIG = 2                                                                  # 두 배로 그린 뒤 줄인다
body = open(G + '/android/art/only.py', encoding='utf-8').read().split('\n# 전화기에서 보일 모습')[0]; a, b = body.index('def save('), body.index('rgba = lambda'); body = body[:a] + body[b:]
for old, new in (('K = 3;', f'K = {32 * BIG} / 9;'), ('N = 432 * K;', 'N = round(432 * K);')): assert body.count(old) == 1, old; body = body.replace(old, new)      # 432칸의 가운데 288칸이 1024칸이 되는 크기
made = {}
def save(g, back, front):
    im = Image.alpha_composite(back.convert('RGBA'), front)
    if g == 'g1':      # 도트 그림: 72칸 가운데 45칸을 쓴다. 아이폰 홈 화면의 180칸짜리 표시에서 점 하나가 꼭 네 칸이 되어 번지지 않는다
        im = im.resize((72, 72), Image.NEAREST).resize((1024, 1024), Image.NEAREST, box=(13.5, 13.5, 58.5, 58.5))
    else: e = im.width // 6; im = im.crop((e, e, im.width - e, im.width - e)).resize((1024, 1024), Image.LANCZOS)
    made[g] = im = im.convert('RGB'); d = f'{G}/ios/App/Assets.xcassets/AppIcon-{g}.appiconset'; os.makedirs(d, exist_ok=True); im.save(d + '/icon-1024.png', optimize=True, compress_level=9)
    with open(d + '/Contents.json', 'w') as f: f.write(json.dumps({'images': [{'filename': 'icon-1024.png', 'idiom': 'universal', 'platform': 'ios', 'size': '1024x1024'}], 'info': {'author': 'xcode', 'version': 1}}, indent=2, separators=(',', ' : ')) + '\n')
sys.argv = ['only.py', G, sample]; exec(compile(body, 'android/art/only.py', 'exec'), {'__name__': 'only', 'save': save})
# 홈 화면에서 보일 모습: 모서리를 둥글게 깎아 모두 담은 앱의 표시와 나란히, 큰 것과 실제 크기(180칸, 120칸)
sheet = Image.new('RGB', (1240, 480), (236, 238, 242)); old = Image.open(G + '/ios/App/Assets.xcassets/AppIcon.appiconset/icon-1024.png').convert('RGB')
for j, im in enumerate((made['g1'], made['g2'], made['g3'], old)):
    for w, x, y in ((280, 0, 10), (180, 0, 295), (120, 170 + 10, 325)):
        m = Image.new('L', (w * 4, w * 4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, w * 4 - 1), w * 4 * .225, fill=255); sheet.paste(im.resize((w, w), Image.LANCZOS), (15 + j * 305 + x, y), m.resize((w, w), Image.LANCZOS))
sheet.save(sample); print('ok', {g: os.path.getsize(f'{G}/ios/App/Assets.xcassets/AppIcon-{g}.appiconset/icon-1024.png') for g in made})
