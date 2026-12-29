"""장 45개의 작은 그림 한 장 → g3/assets/ui/thumbs.webp (9x5 칸, 한 칸 240x132). 순서는 shared/campaign.js 의 BATTLES."""
import sys, json, os; from PIL import Image, ImageEnhance
ROOT=os.path.abspath(__file__).rsplit('/tools/',1)[0]; J=json.load(open(ROOT+'/art/g3ui/thumbs.json')); w,h=240,132; sh=Image.new('RGB',(9*w,5*h)); seen={}; used=[]
for i,b in enumerate(J):
    c=[b['bg']]+b['alt']; g=min(c[:3],key=lambda x:(seen.get(x,0)*2+c.index(x)*1.0)); k=seen.get(g,0); seen[g]=k+1; used.append(g); im=Image.open(f'{ROOT}/art/g3ui/src/bg/{g}.webp').convert('RGB'); W,H=im.size
    cw=int(min(W,H*w/h)*(.94 if k%2==0 else .72)); ch=int(cw*h/w); x0=[int((W-cw)*.5),int((W-cw)*.12),int((W-cw)*.9),int((W-cw)*.35)][k%4]; y0=int((H-ch)*(.62 if k%2 else .5)); t=im.crop((x0,y0,x0+cw,y0+ch)).resize((w,h),Image.LANCZOS)
    if k%2: t=t.transpose(Image.FLIP_LEFT_RIGHT)
    sh.paste(ImageEnhance.Contrast(t).enhance(1.12),(i%9*w,i//9*h))
sh.save(ROOT+'/g3/assets/ui/thumbs.webp',quality=74,method=6); sh.save(ROOT+'/art/g3ui/out/thumbs.png'); print({k:v for k,v in seen.items() if v>1}, os.path.getsize(ROOT+'/g3/assets/ui/thumbs.webp')//1024,'KB')
