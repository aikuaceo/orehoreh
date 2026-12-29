# 그림 → RGBA 날것(첫 줄이 위). three 는 flipY=false 로 올리므로 뒤집지 않는다
import sys
from PIL import Image
a=Image.open(sys.argv[1]).convert('RGBA'); open(sys.argv[2],'wb').write(a.tobytes()); open(sys.argv[2]+'.txt','w').write(f'{a.width} {a.height}')
