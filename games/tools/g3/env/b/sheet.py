# 그려 둔 모습을 한 장에 모은다: sheet.py <폴더> <나올 그림> <칸 수> <한 칸 폭> 이름…   (앞에 @파일 을 쓰면 그 그림을 그대로 한 칸에 넣는다. 예: 벤치마크)
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
D,O,k,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); L=[]
for n in sys.argv[5:]:
    if n[0]=='@': L.append((n[1:],os.path.basename(n))); continue
    f=f'{D}/{n}.png'
    if not os.path.exists(f): continue
    try: lb=json.load(open(f'{D}/{n}.json')).get('label',n)
    except Exception: lb=n
    L.append((f,lb))
h=round(w*390/844); r=(len(L)+k-1)//k; S=Image.new('RGB',(k*w+(k+1)*4,r*(h+4)+4),(24,24,26)); d=ImageDraw.Draw(S)
import glob
F=glob.glob('/usr/share/fonts/**/NotoSansCJK-Regular.ttc',recursive=True)+glob.glob('/usr/share/fonts/**/Nanum*Gothic.ttf',recursive=True); f=ImageFont.truetype(F[0],12) if F else ImageFont.load_default(12)
for i,(p,lb) in enumerate(L):
    im=Image.open(p).convert('RGB'); a=im.width/im.height; W,H=(im.width,round(im.width/2.164)) if a<2.164 else (round(im.height*2.164),im.height); im=im.crop((0,0,W,H)).resize((w,h),Image.LANCZOS); x,y=4+i%k*(w+4),4+i//k*(h+4); S.paste(im,(x,y))
    if not F: lb=lb.encode('ascii','replace').decode()
    b=d.textbbox((x+4,y+2),lb,font=f); d.rectangle((b[0]-3,b[1]-2,b[2]+3,b[3]+2),fill=(0,0,0)); d.text((x+4,y+2),lb,font=f,fill=(255,235,190))
S.save(O,quality=88); print(O,S.size)
