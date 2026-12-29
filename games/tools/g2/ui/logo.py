# 제목 글씨 「저격수」: 칠이 벗겨진 두꺼운 글자 + 조준선 눈금. → g2/assets/ui/title/logo.webp
import os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage as nd
G=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..'); W,H,S=1080,470,2; w,h=W*S,H*S; rng=np.random.default_rng(8)
def noise(c,o=5,seed=1):
    r=np.random.default_rng(seed); a=np.zeros((h,w)); am=1; q=c*S
    for i in range(o):
        g=r.normal(size=(int(h/max(q,1))+4,int(w/max(q,1))+4)); yy,xx=np.mgrid[0:h,0:w]; a+=am*nd.map_coordinates(g,[yy/max(q,1)+1,xx/max(q,1)+1],order=1); q/=2; am*=.6
    return (a-a.mean())/a.std()
f=ImageFont.truetype(G+'/art/g2ui/town/BlackHanSans.ttf',392*S); im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im); x=0; adv=[]
# 글자 사이를 좁혀 한 덩어리로
for ch in '저격수': b=f.getbbox(ch); adv.append((ch,b)); 
tot=sum(b[2]-b[0] for _,b in adv)+2*8*S; x=(w-tot)/2
for ch,b in adv: d.text((x-b[0],h/2-222*S),ch,font=f,fill=255); x+=b[2]-b[0]+8*S
m=np.asarray(im,float)/255; sd=nd.distance_transform_edt(m>.5)-nd.distance_transform_edt(m<=.5); n1,n2,n3=noise(46,5,1),noise(9,4,2),noise(150,4,3)
sd2=sd+1.6*S*n2*.35-1.2*S*np.clip(n1-.9,0,2); body=np.clip(sd2/S+.5,0,1)
# 벗겨진 자리: 가장자리일수록, 아래쪽일수록 잘 벗겨진다
yy,xx=np.mgrid[0:h,0:w]; edge=np.exp(-np.clip(sd,0,None)/(9*S)); chip=n1*.62+n2*.42+edge*1.15+(yy/h-.5)*.9; ck=np.clip((chip-1.72)*3.2,0,1)
scr=np.zeros((h,w)); sim=Image.new('L',(w,h),0); sdw=ImageDraw.Draw(sim)
for i in range(120): x0,y0=rng.uniform(0,w),rng.uniform(0,h); a=rng.normal(-.45,.22); L=rng.uniform(20,190)*S; sdw.line([x0,y0,x0+math.cos(a)*L,y0+math.sin(a)*L],fill=int(rng.uniform(80,255)),width=rng.integers(1,S+2))
scr=np.asarray(sim.filter(ImageFilter.GaussianBlur(.5*S)),float)/255; ck=np.clip(ck+scr*(n3>-.2)*.75,0,1)
hx=lambda s:np.array([int(s[i:i+2],16) for i in (1,3,5)],float)/255; t=np.clip((yy/h-.18)/.66,0,1)[...,None]; paint=hx('#fbf3dc')*(1-t)+hx('#d9c79c')*t; paint=paint*(1+.05*n1+.035*n2+.02*rng.normal(size=(h,w)))[...,None]; steel=(hx('#4d4a3a')*(1+.12*n1+.10*n2)[...,None])
hgt=np.clip(sd/(2.6*S),0,1)*.62-ck*.30; gy,gx=np.gradient(nd.gaussian_filter(hgt,.8*S)); lit=np.clip((gx*.55+gy*.85)*6.5*S/2,-.6,.75)[...,None]; col=paint*(1-ck[...,None])+steel*ck[...,None]; col=np.clip(col*(1+lit*.62),0,1)
out=np.zeros((h,w,4)); ol=np.clip((sd+2.0*S)/S,0,1); sh=nd.gaussian_filter(np.roll(ol,(5*S,2*S),(0,1)),9*S)*.80; out[...,:3]=hx('#0d1210'); out[...,3]=np.maximum(sh,ol*.55); A=body[...,None]; out[...,:3]=out[...,:3]*(1-A)+col*A; out[...,3]=np.maximum(out[...,3],body)
# 조준선: 좌우로 뻗은 가는 눈금줄, 가운데 가까이에는 끊긴다
rt=Image.new('L',(w,h),0); rd=ImageDraw.Draw(rt); cy=int(h*.835)
for sg in (-1,1):
    x0=w/2+sg*26*S; x1=w/2+sg*w*.455; rd.line([x0,cy,x1,cy],fill=235,width=int(2.4*S)); rd.line([x1-sg*92*S,cy,x1,cy],fill=235,width=int(7*S)); [rd.line([w/2+sg*(26+k*38)*S,cy-(11 if k%2 else 7)*S,w/2+sg*(26+k*38)*S,cy+(11 if k%2 else 7)*S],fill=235,width=int(2.2*S)) for k in range(1,9)]
r=np.asarray(rt.filter(ImageFilter.GaussianBlur(.4*S)),float)/255*(1-.55*np.clip(n2-.6,0,1)); c=hx('#efe5c9'); a=r[...,None]; o3=out[...,3:4]; na=a+o3*(1-a); out[...,:3]=np.where(na>0,(c*a+out[...,:3]*o3*(1-a))/np.maximum(na,1e-4),0); out[...,3:4]=na
dt=np.clip((6.5*S-np.hypot(xx-w/2,yy-cy))/S,0,1)[...,None]; out[...,:3]=out[...,:3]*(1-dt)+hx('#ff8f1f')*dt; out[...,3:4]=np.maximum(out[...,3:4],dt)
I=Image.fromarray((np.clip(out,0,1)*255+.5).astype('uint8'),'RGBA').resize((W,H),Image.LANCZOS); bb=I.getbbox(); I=I.crop((0,max(0,bb[1]-4),W,min(H,bb[3]+4))); I.save(G+'/g2/assets/ui/title/logo.webp',quality=90,method=6); b=Image.new('RGB',I.size,(70,86,90)); b.paste(I,(0,0),I); b.save(G+'/art/g2ui/shots/logo.jpg',quality=92); print(I.size,os.path.getsize(G+'/g2/assets/ui/title/logo.webp')//1024,'KB')
