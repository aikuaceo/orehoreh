# 진짜 게임으로 돌린 사진(g3lead 님의 art/g3lead/war/<폴더>/s_NN_이름.png)에서 내 무대만 골라 한 장에 모은다: python -I war_sheet.py <나올 파일> <폴더>:<번호,번호,…> …
import sys, glob, os
from PIL import Image, ImageDraw
G='/work/games/'; L=[]
for a in sys.argv[2:]:
    d,n=a.split(':')
    for k in n.split(','):
        f=[q for q in glob.glob(f'{G}art/g3lead/war/{d}/s_{k}_*.png') if not q.endswith(('_n.png','_r.png'))]
        if f: L.append(f[0])
        else: print('없음',d,k)
w,h=844,390; r=(len(L)+1)//2; out=Image.new('RGB',(w*2+4,r*(h+4)))
for i,f in enumerate(L):
    im=Image.open(f).convert('RGB')
    if im.size!=(w,h): im=im.resize((w,h),Image.LANCZOS)
    x,y=(i%2)*(w+4),(i//2)*(h+4); out.paste(im,(x,y)); ImageDraw.Draw(out).text((x+400,y+376),os.path.basename(f)[:-4],fill=(255,255,120))
out.save(G+sys.argv[1],quality=88); print(out.size,len(L))
