#!/usr/bin/env python3
# 공용 글꼴(shared/fonts)에 글자를 더한다. 지금 들어 있는 글자는 그대로 두고, 아래 MORE 와 명령줄로 준 글자를 더해 다시 자른다.
#   /opt/art/bin/python -I tools/fonts_subset.py <원본 글꼴 폴더> <새 폴더> [더할 글자]
# 원본: @expo-google-fonts 꾸러미의 ttf (OFL). check_glyphs.py 가 빠진 글자를 알려 준다.
import sys, os, glob
from fontTools.ttLib import TTFont
from fontTools import subset
SRC = {'BlackHanSans': 'black-han-sans/package/400Regular/BlackHanSans_400Regular.ttf', 'DoHyeon': 'do-hyeon/package/400Regular/DoHyeon_400Regular.ttf',
  'EastSeaDokdo': 'east-sea-dokdo/package/400Regular/EastSeaDokdo_400Regular.ttf', 'GowunBatang-400': 'gowun-batang/package/400Regular/GowunBatang_400Regular.ttf',
  'NanumBrush': 'nanum-brush-script/package/400Regular/NanumBrushScript_400Regular.ttf', 'NotoSansKR-400': 'noto-sans-kr/package/400Regular/NotoSansKR_400Regular.ttf',
  'NotoSansKR-700': 'noto-sans-kr/package/700Bold/NotoSansKR_700Bold.ttf', 'NotoSansKR-900': 'noto-sans-kr/package/900Black/NotoSansKR_900Black.ttf',
  'NotoSerifKR-700': 'noto-serif-kr/package/700Bold/NotoSerifKR_700Bold.ttf', 'NotoSerifKR-900': 'noto-serif-kr/package/900Black/NotoSerifKR_900Black.ttf',
  'SongMyung': 'song-myung/package/400Regular/SongMyung_400Regular.ttf'}
MORE = '얬뻰뺸쌰쎤쩄뼜펲숀튠뮨쭌힣꿨뀄넜뎄렸볐뺐썼웠졌쳤켰텼폈혔갰냈댔랬맸뱄샜앴쟀챘캤탰팼했껬넀뗐멨벴셌엤젰켔펬힜뿅쌕쏼좍좟쨘쫀쭝췻퀭퐁횃훼흽'
src, out, extra = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else '')
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/shared/fonts'; os.makedirs(out, exist_ok=True)
for name, p in SRC.items():
    old = f'{here}/{name}.woff2'; now = set(TTFont(old, lazy=True).getBestCmap()); f = TTFont(f'{src}/{p}'); have = set(f.getBestCmap())
    want = now | {ord(c) for c in MORE + extra}; opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.hinting = False; opt.desubroutinize = False; opt.name_IDs = ['*']; opt.notdef_outline = True
    s = subset.Subsetter(opt); s.populate(unicodes=want & have); s.subset(f); subset.save_font(f, f'{out}/{name}.woff2', opt)
    print(f'{name:16} 글자 {len(now)} → {len(want & have)}, 크기 {os.path.getsize(old)} → {os.path.getsize(f"{out}/{name}.woff2")}, 원본에도 없음: {"".join(chr(c) for c in sorted(want - have) if c > 0xac00)[:30]}')
