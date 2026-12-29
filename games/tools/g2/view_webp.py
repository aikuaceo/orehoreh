# 무기·팔 그림(g2/assets/view/*.jpg)을 webp 로 바꾼다. 원본 jpg 는 art/g2view/jpg/ 로 옮겨 둔다.
# 무기를 새로 구워 jpg 가 생기면 다시 돌린다: test/calc /opt/art/bin/python -I tools/g2/view_webp.py      게임은 .webp 만 읽는다(g2/js/view/materials.js)
# 견줌: 팔 법선 749KB → 267KB, 100% 로 키워 나란히 봐도 살결 무늬가 같다(art/g2lead/img/v/arm_n_cmp.png)
import os, sys, glob, shutil
from PIL import Image
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); V = os.path.join(G, 'g2/assets/view'); K = os.path.join(G, 'art/g2view/jpg'); os.makedirs(K, exist_ok=True)
a = b = 0
for f in sorted(glob.glob(os.path.join(V, '*.jpg'))):
    n = os.path.basename(f)[:-4]; kind = n[-2:]; out = os.path.join(V, n + '.webp')
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(f): a += os.path.getsize(f); b += os.path.getsize(out); continue
    im = Image.open(f).convert('RGB')
    im.save(out + '.tmp', 'WEBP', quality={'_n': 82, '_m': 80}.get(kind, 86), method=5, use_sharp_yuv=True)
    sa, sb = os.path.getsize(f), os.path.getsize(out + '.tmp'); a += sa; b += sb; os.replace(out + '.tmp', out); shutil.copy2(f, os.path.join(K, n + '.jpg'))
    print(n, im.size[0], sa // 1024, '→', sb // 1024, 'KB', flush=True)
print('모두', a // 1024, '→', b // 1024, 'KB')
