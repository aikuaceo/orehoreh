# 큰 모음 그림을 반으로 잘라 읽기 좋게 한다: cut.py <묶음>  → art/g3env_b/tmp_a.jpg, tmp_b.jpg
import sys
from PIL import Image
D='/work/games/art/g3env_b/'
im=Image.open(D+sys.argv[1]+'.jpg'); W,H=im.size; n=round((H-4)/392) or 1; h=(H-4)/n; k=(n+1)//2; c=int(4+h*k)
im.crop((0,0,W,min(H,c))).save(D+'tmp_a.jpg',quality=88)
if n>1: im.crop((0,c-4,W,H)).save(D+'tmp_b.jpg',quality=88)
print(W,H,n)
