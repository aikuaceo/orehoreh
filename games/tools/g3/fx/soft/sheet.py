# 날것 그림들을 시각을 적어 한 장으로 모은다: sheet.py out W H cols crop scale f:t …
import sys
from PIL import Image,ImageDraw
out,W,H,cols,crop,sc=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],float(sys.argv[6]); L=sys.argv[7:]
ims=[]
for s in L:
    f,t=s.rsplit(':',1); im=Image.frombytes('RGB',(W,H),open(f,'rb').read())
    if crop!='-':
        x,y,w,h=[float(v) for v in crop.split(',')]; im=im.crop((int(x*W),int(y*H),int((x+w)*W),int((y+h)*H)))
    if sc!=1: im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
    d=ImageDraw.Draw(im); d.text((4,2),f'{float(t):.2f}',fill='white',stroke_width=2,stroke_fill='black'); ims.append(im)
w,h=ims[0].size; r=(len(ims)+cols-1)//cols; o=Image.new('RGB',(w*cols,h*r))
for i,im in enumerate(ims): o.paste(im,(i%cols*w,i//cols*h))
o.save(out)
