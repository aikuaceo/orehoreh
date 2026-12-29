# 먹산 띠(hills.webp 2048x768, 세 겹)와 구름(clouds.webp 2048x512: R 덩어리, G 밝기). 좌우로 이어진다.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from brush import *; from PIL import Image
from scipy.ndimage import gaussian_filter as gf
OUT=os.path.join(H,'../../../g3/assets/env/'); ART=os.path.join(H,'../../../art/g3env/'); W=2048; HH=256; K=1
def ridge1(R,n,amp,rough,sharp=1.):       # 한 봉우리 윤곽 -1..1 → 높이 0..1
    x=np.linspace(-1,1,n); y=np.maximum(0,1-np.abs(x)**sharp); d=np.zeros(n); f=3; a=rough
    for o in range(6):
        g=R.normal(0,1,f+3); d+=a*np.interp(np.linspace(0,f,n),np.arange(f+3),g); f*=2; a*=.52
    return x,np.clip(y+d*y**.35*.5,0,None)*amp
def layer(R,kind):
    c=Canvas(W,HH,np.array([.9,.9,.9]),wrap=1); c.a[...,3]=0; A=np.zeros((HH,W),np.float32); T=np.ones((HH,W),np.float32); xs=np.arange(W)
    if kind==0: M=[(R.uniform(0,W),R.uniform(120,330),R.uniform(.45,.97),R.uniform(.9,1.4),.20) for _ in range(17)]
    elif kind==1: M=[(R.uniform(0,W),R.uniform(150,360),R.uniform(.32,.72),R.uniform(1.0,1.6),.22) for _ in range(17)]
    else: M=[(R.uniform(0,W),R.uniform(200,430),R.uniform(.20,.42),R.uniform(1.3,2.1),.16) for _ in range(16)]
    M.sort(key=lambda m:-m[2]); strokes=[]
    for (cx,hw,amp,sh,ro) in M:
        n=int(hw*2); x,y=ridge1(R,n,amp,ro,sh); prof=np.zeros(W); ix=(np.arange(n)+int(cx-hw))%W; np.maximum.at(prof,ix,y); top=HH-prof*HH*.98; yy=np.arange(HH)[:,None]; d=yy-top[None]; ins=(prof[None]>0)&(d>=-1)
        cov=smooth(-1.2,.8,d)*(prof[None]>.004); depth=np.clip(d/(HH*np.maximum(prof[None],.12)*1.0),0,1)
        g=fbm(W,HH,16,4,seed=int(R.integers(1e6)),fy=4); dark={0:.52,1:.30,2:.16}[kind]; tone=dark+(1-dark)*smooth({0:.10,1:.18,2:.30}[kind],1.0,depth+ (g-.5)*.5)*{0:1.,1:.98,2:.86}[kind]; edge=np.exp(-np.clip(d,0,99)/3.)*.22; tone=np.clip(tone-edge,0,1)
        T=np.where(ins,T*(1-cov)+tone*cov,T); fade=1-smooth(.62,1.0,depth)*{0:.85,1:.80,2:.45}[kind]; A=np.where(ins,np.maximum(A*(1-cov*fade),0)+cov*fade,A)
        # 준법: 능선에서 비탈을 따라 흘러내리는 붓질
        cc=Canvas(W,HH,wrap=1); cc.a[...,:3]=T[...,None]; cc.a[...,3]=1; k=int(hw*{0:.30,1:.55,2:.5}[kind]); slope=np.gradient(y*HH)
        for i in range(k):
            j=R.integers(4,n-4); px=(cx-hw+j); py=HH-y[j]*HH*.98+R.uniform(0,y[j]*HH*.55); s=-slope[j]; a=np.clip(1.57-np.sign(s)*min(abs(s),1.6)*.42,.6,2.55)+R.normal(0,.13); L=R.uniform(8,34)*(1.2 if kind<2 else .8); v=R.choice([.16,.26,.86]) if kind else R.choice([.42,.5,.9]); dd=(py-(HH-y[j]*HH*.98))/(HH*max(y[j],.1)); cc.stroke(curve(px,py+L*.5,a,L,R.normal(0,.4),6),[v,v,v],width=R.uniform(1.4,5.5 if kind else 4),opacity=R.uniform(.25,.7)*(1-dd*1.2),dry=R.uniform(.4,1.2),streak=.8,taper0=.05,taper1=.5)
        if kind>=1:   # 능선의 솔숲: 작은 점과 세로획
            for i in range(int(hw*(1.5 if kind==2 else .55))):
                j=int(np.clip(R.normal(n/2,n*.26),3,n-4)); px=cx-hw+j; py=HH-y[j]*HH*.98+abs(R.normal(0,HH*(.05 if kind==1 else .06))); h=R.uniform(2.5,6) if kind==1 else R.uniform(5,12); v=R.uniform(.05,.26); cc.stroke([[px-h*.35,py-h*.2],[px+h*.35,py-h*.2+R.normal(0,.6)]],[v,v,v],width=h*.62,opacity=.8*(1 if kind==2 else .7),taper0=.4,taper1=.4,streak=.4)
                if kind==2 and R.random()<.22: cc.stroke([[px,py-h*.1],[px+R.normal(0,.8),py-h*1.15]],[v,v,v],width=1.8,opacity=.8,taper0=0); [cc.stroke(curve(px+R.normal(0,h*.25),py-h*(.7+.25*q),R.normal(0,.12),h*(1.15-.25*q),-.3,5),[v,v,v],width=2.6,opacity=.85,taper0=.3,taper1=.3) for q in range(3)]
        q=cc.rgb()[...,0]; m=ins&(depth<1.0); T=np.where(m,q,T)
        # 나무 끝이 능선 위로 나온 자리
        up=(~ins)&(q<T-.02); A=np.where(up,np.maximum(A,np.clip((1-q)*1.25,0,1)*(q<.6)),A); T=np.where(up,np.minimum(T,q),T)
    A=gf(A,.5,mode=('nearest','wrap')); return T,np.clip(A,0,1)
def hills():
    o=np.zeros((HH*3,W,4),np.uint8)
    for k in range(3):
        T,A=layer(np.random.default_rng(210+k*3),k); T=np.where(A>.02,T,T); o[k*HH:(k+1)*HH,:,:3]=(np.clip(T,0,1)[...,None]*255).astype(np.uint8); o[k*HH:(k+1)*HH,:,3]=(A*255).astype(np.uint8)
    o[::HH,:,3]=0; im=Image.fromarray(o,'RGBA'); im.save(OUT+'hills.webp',quality=82,alpha_quality=85,method=6); v=Image.new('RGBA',im.size,(205,196,222,255)); v.alpha_composite(im); v.convert('RGB').save(ART+'hills_view.png'); print('hills',os.path.getsize(OUT+'hills.webp'))
def clouds():
    HC=512; R=np.random.default_rng(77); D=np.zeros((HC,W),np.float32); Lt=np.zeros((HC,W),np.float32)
    c=Canvas(W,HC,wrap=1); banks=[]
    for i in range(13): banks.append((R.uniform(0,W),HC-R.uniform(16,150),R.uniform(150,420),R.uniform(34,105)))
    for i in range(9): banks.append((R.uniform(0,W),HC-R.uniform(210,430),R.uniform(120,330),R.uniform(12,34)))
    banks.sort(key=lambda b:b[1])
    for (cx,cy,wd,ht) in banks:
        blobs=[]; n=int(wd/9)
        for i in range(n): u=R.normal(0,.42); u=np.clip(u,-1,1); h=(1-u*u)*ht*(.45+.75*R.random()); blobs.append((cx+u*wd*.5,cy-h*R.random(),max(8,h*R.uniform(.35,.62))))
        blobs.sort(key=lambda b:b[1]); 
        for px,py,r in blobs:       # 뭉게구름 덩이: 아래는 어둡고 위는 밝게, 짧고 둥근 붓질로
            for k in range(int(6+r*.55)):
                a=R.uniform(0,6.283); q=np.sqrt(R.random()); x=px+np.cos(a)*r*q; y=py+np.sin(a)*r*q*.78; l=np.clip(.55-(y-py)/r*.42-(y-cy)/ht*.10+(x-px)/r*-.12+R.normal(0,.07),.05,1); c.stroke(curve(x,y,a+1.57+R.normal(0,.3),r*R.uniform(.5,1.0),1.2,6),[l,l,l],width=r*R.uniform(.32,.6),opacity=.62,dry=R.uniform(.1,.7),streak=.35,taper0=.3,taper1=.4,soft=.45,cvar=.05)
        for k in range(int(wd/16)): c.stroke(curve(cx+R.normal(0,wd*.34),cy+R.uniform(0,ht*.22),R.normal(0,.05),R.uniform(60,220),R.normal(0,.2)),[.30,.30,.30],width=R.uniform(5,18),opacity=.32,dry=.8,streak=.6,taper0=.3,taper1=.5)
    for i in range(70): c.stroke(curve(R.uniform(0,W),HC-R.uniform(170,480),R.normal(-.04,.07),R.uniform(120,420),R.normal(0,.25)),[.8,.8,.8],width=R.uniform(4,16),opacity=.20,dry=1.0,streak=.9,taper0=.3,taper1=.6)
    a=c.alpha(); l=c.rgb()[...,0]; e=smooth(0,26,np.arange(HC))[:,None]*smooth(0,10,HC-1-np.arange(HC))[:,None]; a=gf(a,.7,mode=('nearest','wrap'))*e; l=gf(np.where(a>.02,l,.7),.8,mode=('nearest','wrap'))
    o=np.stack([a,l,a*0+.5],-1); Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(OUT+'clouds.webp',quality=80,method=6); sky=np.array([.55,.56,.80]); col=np.array([.62,.58,.77])*(1-l[...,None])+np.array([1,.96,.90])*l[...,None]; Image.fromarray((np.clip(sky*(1-a[...,None])+col*a[...,None],0,1)*255).astype(np.uint8)).save(ART+'clouds_view.png'); print('clouds',os.path.getsize(OUT+'clouds.webp'))
if __name__=='__main__':
    a=sys.argv[1:] or ['hills','clouds']
    if 'hills' in a: hills()
    if 'clouds' in a: clouds()
