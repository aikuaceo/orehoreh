# 장소의 결 그림(g2/assets/env/**/*_n.jpg)을 묶을 때만 webp 로 바꿔 담기 위한 곳간. 원본과 개발 중인 게임은 .jpg 그대로 쓴다.
#   /opt/art/bin/python -I tools/g2/env/normals_webp.py <jpg 파일…>   → art/g2lead/webp/<내용 지문>.webp (이미 있으면 건너뜀)
# tools/g2/slim.mjs 가 부른다. 30초가 넘을 것 같으면 test/calc 로 먼저 한 번 돌려 두면 된다.
import os, sys, hashlib
from PIL import Image
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); K = os.path.join(G, 'art/g2lead/webp'); os.makedirs(K, exist_ok=True); a = b = 0
for f in sys.argv[1:]:
    d = open(f, 'rb').read(); out = os.path.join(K, hashlib.sha1(d).hexdigest()[:16] + '.webp')
    if not os.path.exists(out):
        im = Image.open(f).convert('RGB'); im.save(out + '.tmp', 'WEBP', quality=82, method=5, use_sharp_yuv=True); os.replace(out + '.tmp', out)
    a += len(d); b += os.path.getsize(out)
print(len(sys.argv) - 1, '장', a // 1024, '→', b // 1024, 'KB')
