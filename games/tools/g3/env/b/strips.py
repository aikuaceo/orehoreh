# 여러 그림의 윗부분(지평선 띠)만 모아 본다: strips.py <밖> <h> <묶음/이름>…
import sys
from PIL import Image, ImageDraw
D='/work/games/art/g3env_b/'
o,h,L=sys.argv[1],int(sys.argv[2]),sys.argv[3:]; n=len(L); im=Image.new('RGB',(844*2+4,((n+1)//2)*(h+4)))
for i,q in enumerate(L):
    a=Image.open(D+q+'.png').convert('RGB').crop((0,0,844,h)); x,y=(i%2)*848,(i//2)*(h+4); im.paste(a,(x,y)); ImageDraw.Draw(im).text((x+4,y+2),q,fill=(255,255,120))
im.save(D+o,quality=90); print(im.size)
