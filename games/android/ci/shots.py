# 찍은 화면을 작게 줄여 글(base64)로 로그에 찍는다. 로그만 읽을 수 있는 곳에서도 꺼내 볼 수 있게 하려는 것이다(games/ios/ci/shots.sh 와 같은 꼴).
#   python3 games/android/ci/shots.py <그림 폴더>
import base64, glob, io, os, sys
from PIL import Image
L = sorted(glob.glob(os.path.join(sys.argv[1], '*.png'))); print('찍은 화면', len(L))
for f in L:
    n = os.path.basename(f)[:-4]
    try: im = Image.open(f).convert('RGB')
    except Exception as e: print('shot', n, '읽지 못함', e); continue
    size = im.size; im.thumbnail((1000, 1000)); b = io.BytesIO(); im.save(b, 'JPEG', quality=62); t = base64.b64encode(b.getvalue()).decode()
    print(f'-----BEGIN SHOT {n}-----'); print('\n'.join(t[i:i + 1000] for i in range(0, len(t), 1000))); print(f'-----END SHOT {n}-----'); print(f'shot {n}: {size[0]} {size[1]}, {len(b.getvalue())} bytes as jpeg')
