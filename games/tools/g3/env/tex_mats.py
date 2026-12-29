# 재질 결 묶음: 256x256 그림 20장을 5x4 로 모아 g3/assets/env/mats.webp 로. 정점 색에 곱해 쓰므로 0.5 가 "그대로"다.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from brush import *; from PIL import Image
from scipy.ndimage import gaussian_filter as gf
OUT=os.path.join(H,'../../../g3/assets/env/'); S=256; K=2; W=S*K
NAMES='plain wood bark canvas thatch giwa rockv rockh mud plaster stone burlap metal rust brick concrete snow lattice leaf soil'.split()
G=lambda v:[v,v,v]
def tint(v,cool=(.96,.95,1.10),warm=(1.06,1.0,.90),k=1.):   # 어두운 곳은 보랏빛, 밝은 곳은 따뜻하게
    t=np.clip(v,0,1)[...,None]; c=np.array(cool)*(1-t)+np.array(warm)*t; return v[...,None]*(1+(c-1)*k)
def fin(v,mean=.5,std=.10,lo=.12,hi=.95,**k): v=(v-v.mean())/max(v.std(),1e-4)*std+mean; return np.clip(tint(np.clip(v,lo,hi),**k),0,1)
def bg(v=.5): return Canvas(W,W,np.array(G(v)),wrap=3)
def plain(R):
    c=bg(); 
    for i in range(420): x,y=R.random(2)*W; v=.5+R.normal(0,.12); c.stroke(curve(x,y,R.normal(.4,.5),R.uniform(60,190),R.normal(0,.6)),G(v),width=R.uniform(16,52),opacity=.55,dry=R.uniform(.2,.8),streak=.5,cvar=.08)
    return fin(c.rgb()[...,0],std=.055)
def wood(R,dark=False):
    c=bg(.5); n=4   # 널빤지 네 줄, 결은 가로
    for p in range(n):
        y0=p*W/n; base=.5+R.normal(0,.05)
        for i in range(12): c.stroke(curve(R.random()*W,y0+R.uniform(6,W/n-6),R.normal(0,.02),W*1.1,0),G(base+R.normal(0,.05)),width=R.uniform(20,44),opacity=.8,dry=0,streak=.4)
        for i in range(34): y=y0+R.uniform(5,W/n-5); c.stroke(curve(R.random()*W,y,R.normal(0,.03),R.uniform(90,W*.9),R.normal(0,.12)),G(base+R.choice([-.17,-.1,.09,.15])*R.uniform(.5,1.2)),width=R.uniform(1.6,7),opacity=R.uniform(.35,.85),dry=R.uniform(.2,1),streak=.8,cvar=.1,wob=2)
        if R.random()<.8:
            kx,ky=R.random()*W,y0+R.uniform(35,W/n-35)
            for r in range(3): t=np.linspace(0,6.3,18); c.stroke(np.stack([kx+np.cos(t)*(5+r*7)*1.7,ky+np.sin(t)*(3+r*4.5)],1),G(base-.2+r*.05),width=3.2,opacity=.7,taper0=0,taper1=0)
        c.stroke(curve(W/2,y0+4,0,W*1.3,0),G(.72),width=5,opacity=.55,dry=.3,streak=.7,taper0=0,taper1=0); c.stroke(curve(W/2,y0-1,0,W*1.3,0),G(.10),width=6,opacity=.95,dry=0,streak=.15,taper0=0,taper1=0)
        ex=R.random()*W; c.stroke([[ex,y0+4],[ex+R.normal(0,2),y0+W/n-4]],G(.16),width=4,opacity=.85,taper0=0,taper1=0)
    return fin(c.rgb()[...,0],std=.125)
def bark(R):
    c=bg(.42)
    for i in range(700): v=.42+R.normal(0,.2); c.stroke(curve(R.random()*W,R.random()*W,R.normal(0,.12),R.uniform(40,170),R.normal(0,.35)),G(v),width=R.uniform(4,17),opacity=R.uniform(.5,.95),dry=R.uniform(.1,.9),streak=.6,cvar=.12,wob=3)
    for i in range(110): c.stroke(curve(R.random()*W,R.random()*W,R.normal(0,.2),R.uniform(40,150),R.normal(0,.6)),G(.08),width=R.uniform(2,6),opacity=.8,wob=4)
    return fin(c.rgb()[...,0],std=.14)
def canvas(R):
    c=bg(.52)
    for i in range(46): v=.52+R.normal(0,.13); c.stroke(curve(R.random()*W,R.random()*W,1.57+R.normal(0,.16),R.uniform(160,460),R.normal(0,.3)),G(v),width=R.uniform(20,60),opacity=.6,dry=R.uniform(0,.5),streak=.35,cvar=.05,soft=.5)
    for i in range(24): c.stroke(curve(R.random()*W,R.random()*W,1.57+R.normal(0,.2),R.uniform(120,360),R.normal(0,.4)),G(R.choice([.30,.74])),width=R.uniform(3,10),opacity=.5,dry=.5,streak=.6)
    v=gf(c.rgb()[...,0],1.2,mode='wrap'); yy,xx=np.mgrid[0:W,0:W]; v+=.018*np.sin(xx*np.pi/2.)*np.sin(yy*np.pi/2.); v+=(fbm(W,W,4,5,seed=3)-.5)*.12
    c2=Canvas(W,W,np.stack([v]*3,-1).copy(),wrap=3); 
    for y in (0,): 
        c2.stroke(curve(W/2,y+3,0,W*1.3,0),G(.32),width=5,opacity=.6,taper0=0,taper1=0); c2.stroke(curve(W/2,y+9,0,W*1.3,0),G(.68),width=4,opacity=.5,taper0=0,taper1=0)
        for k in range(26): c2.stroke([[k*W/26,y+13],[k*W/26+8,y+13]],G(.25),width=2.4,opacity=.7)
    return fin(c2.rgb()[...,0],std=.085)
def thatch(R):
    c=bg(.4)
    for lay in range(4):
        for i in range(420): y=(lay+R.random())*W/4; x=R.random()*W; v=np.clip(.30+.36*((y%(W/4))/(W/4))+R.normal(0,.13),.05,.95); c.stroke(curve(x,y,1.57+R.normal(0,.16),R.uniform(50,120),R.normal(0,.35)),G(v),width=R.uniform(3,8),opacity=.9,dry=R.uniform(.1,.6),streak=.7,cvar=.14)
        for i in range(50): x=R.random()*W; y=lay*W/4+R.uniform(-6,14); c.stroke(curve(x,y,1.57+R.normal(0,.25),R.uniform(24,54),0),G(.12),width=R.uniform(4,9),opacity=.75)
    return fin(c.rgb()[...,0],std=.14)
def giwa(R):     # 기와: 세로로 내려오는 수키와 줄 4개, 가로로 겹치는 단 6개
    c=bg(.30); n=4; m=6
    for i in range(n):
        x=(i+.5)*W/n
        for j in range(m):
            y=(j+.5)*W/m; b=.5+R.normal(0,.06)
            c.stroke([[x-W/n*.5,y-W/m*.45],[x-W/n*.5,y+W/m*.46]],G(b*.62),width=W/n*.62,opacity=.95,taper0=0,taper1=0,streak=.3); c.stroke(curve(x-W/n*.5,y+W/m*.44,0,W/n*.6,-.9),G(.13),width=7,opacity=.9,taper0=.1,taper1=.1)
            c.stroke([[x,y-W/m*.5],[x,y+W/m*.45]],G(b),width=W/n*.46,opacity=1,taper0=0,taper1=0,streak=.25,cvar=.05); c.stroke([[x-W/n*.10,y-W/m*.46],[x-W/n*.10,y+W/m*.40]],G(min(.95,b+.24)),width=W/n*.11,opacity=.8,dry=.3,streak=.6); c.stroke([[x+W/n*.17,y-W/m*.46],[x+W/n*.17,y+W/m*.44]],G(b-.22),width=W/n*.12,opacity=.8,streak=.5)
            c.stroke(curve(x,y+W/m*.47,0,W/n*.48,.9),G(.10),width=6,opacity=.95,taper0=.05,taper1=.05); c.stroke(curve(x,y+W/m*.40,0,W/n*.42,.9),G(.80),width=4,opacity=.55,dry=.3,taper0=.1,taper1=.2)
    return fin(c.rgb()[...,0],std=.17)
def rockv(R):    # 부벽준: 도끼로 찍은 듯 넓고 마른 세로 붓질
    c=bg(.5); 
    for i in range(300): v=.5+R.normal(0,.15); c.stroke(curve(R.random()*W,R.random()*W,1.57+R.normal(0,.22),R.uniform(90,300),R.normal(0,.35)),G(v),width=R.uniform(22,70),opacity=.7,dry=R.uniform(.2,.9),streak=.55,cvar=.08,soft=.35)
    for i in range(210): x,y=R.random(2)*W; a=1.57+R.normal(.15,.28); v=R.choice([.24,.32,.70,.80]); c.stroke(curve(x,y,a,R.uniform(40,150),R.normal(0,.3)),G(v),width=R.uniform(8,30),opacity=R.uniform(.4,.8),dry=R.uniform(.7,1.3),streak=.9,cvar=.1,taper0=.03,taper1=.5,soft=.2)
    for i in range(44): x,y=R.random(2)*W; c.stroke(curve(x,y,1.57+R.normal(0,.3),R.uniform(60,220),R.normal(0,.7)),G(.10),width=R.uniform(2,5),opacity=.75,wob=5,press=.6)
    return fin(c.rgb()[...,0],std=.115)
def rockh(R):    # 피마준과 가로 켜
    c=bg(.5)
    for i in range(260): v=.5+R.normal(0,.15); c.stroke(curve(R.random()*W,R.random()*W,R.normal(0,.16),R.uniform(110,330),R.normal(0,.35)),G(v),width=R.uniform(18,56),opacity=.7,dry=R.uniform(.2,.9),streak=.55,cvar=.08)
    for i in range(300): x,y=R.random(2)*W; c.stroke(curve(x,y,R.normal(.1,.22),R.uniform(50,190),R.normal(0,.6)),G(R.choice([.18,.26,.74,.82])),width=R.uniform(2.5,9),opacity=R.uniform(.4,.8),dry=R.uniform(.4,1.1),streak=.8,wob=4)
    return fin(c.rgb()[...,0],std=.11)
def mud(R):
    c=bg(.5)
    for i in range(340): v=.5+R.normal(0,.11); c.stroke(curve(R.random()*W,R.random()*W,R.normal(.2,.7),R.uniform(50,160),R.normal(0,.9)),G(v),width=R.uniform(18,54),opacity=.6,dry=R.uniform(.2,.8),streak=.5)
    for i in range(190): c.stroke(curve(R.random()*W,R.random()*W,R.uniform(0,3.14),R.uniform(10,30),R.normal(0,.4)),G(R.choice([.76,.82,.24])),width=R.uniform(1.8,3.2),opacity=.75)
    for i in range(16): c.stroke(curve(R.random()*W,R.random()*W,R.uniform(0,3.14),R.uniform(50,150),R.normal(0,1.2)),G(.16),width=2.4,opacity=.7,wob=7)
    return fin(c.rgb()[...,0],std=.085)
def plaster(R):
    c=bg(.52)
    for i in range(260): v=.52+R.normal(0,.08); c.stroke(curve(R.random()*W,R.random()*W,R.normal(.6,.6),R.uniform(60,220),R.normal(0,.6)),G(v),width=R.uniform(26,70),opacity=.55,dry=R.uniform(.2,.9),streak=.5)
    for i in range(36): x=R.random()*W; c.stroke(curve(x,R.random()*W,1.57+R.normal(0,.05),R.uniform(60,240),0),G(.34),width=R.uniform(5,22),opacity=.28,dry=.6,streak=.7)
    for i in range(14): c.stroke(curve(R.random()*W,R.random()*W,R.uniform(0,3.1),R.uniform(20,80),R.normal(0,.9)),G(.26),width=2.6,opacity=.6,wob=5)
    return fin(c.rgb()[...,0],std=.06)
def cells(R,n,asp=1.,jit=.4,rows=None):
    # 줄 맞춘 돌: 줄마다 어긋난 칸
    rows=rows or n; pts=[]; 
    for j in range(rows):
        for i in range(n): pts.append(((i+(j%2)*.5+R.uniform(-jit,jit)*.5)/n*W%W,(j+.5+R.uniform(-jit,jit)*.4)/rows*W))
    P=np.array(pts); yy,xx=np.mgrid[0:W,0:W]; d1=np.full((W,W),1e9); d2=d1.copy(); id_=np.zeros((W,W),int); wx=(fbm(W,W,6,4,seed=R.integers(1e6))-.5)*26; wy=(fbm(W,W,6,4,seed=R.integers(1e6))-.5)*26
    for k,(px,py) in enumerate(P):
        dx=np.abs(xx+wx-px); dx=np.minimum(dx,W-dx)*n/W*asp; dy=np.abs(yy+wy-py); dy=np.minimum(dy,W-dy)*rows/W; d=(dx**2.6+dy**2.6)**(1/2.6); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); d1=np.where(m,d,d1); id_=np.where(m,k,id_)
    return d1,d2,id_,P
def stone(R):
    d1,d2,ii,P=cells(R,5,1,.55,6); e=d2-d1; b=.5+R.normal(0,.11,len(P))[ii]; v=b*smooth(.02,.16,e)+.10*(1-smooth(.02,.16,e)); yy,xx=np.mgrid[0:W,0:W]; gy=np.gradient(gf(smooth(0,.4,e),3,mode='wrap'),axis=0); gx=np.gradient(gf(smooth(0,.4,e),3,mode='wrap'),axis=1); v=v+np.clip((gy*1.0+gx*.6)*9,-.2,.3)
    c=Canvas(W,W,np.stack([v]*3,-1).astype(np.float32).copy(),wrap=3)
    for i in range(520): x,y=R.random(2)*W; q=v[int(y),int(x)]; 
    for i in range(700):
        x,y=R.random(2)*W; q=v[int(y),int(x)]
        if e[int(y),int(x)]>.16: c.stroke(curve(x,y,R.normal(.3,.8),R.uniform(14,44),R.normal(0,.6)),G(q+R.normal(0,.09)),width=R.uniform(5,17),opacity=.55,dry=.6,streak=.7)
    return fin(c.rgb()[...,0],std=.155)
def burlap(R):
    yy,xx=np.mgrid[0:W,0:W]; v=.5+.07*np.sin(xx*2*np.pi/8)*np.where((yy//4)%2==0,1,-1)+.05*np.sin(yy*2*np.pi/8); v+=(fbm(W,W,6,5,seed=8)-.5)*.5; c=Canvas(W,W,np.stack([v]*3,-1).astype(np.float32).copy(),wrap=3)
    for i in range(150): x,y=R.random(2)*W; c.stroke(curve(x,y,R.normal(0,.4),R.uniform(40,130),R.normal(0,.6)),G(.5+R.normal(0,.17)),width=R.uniform(10,34),opacity=.42,dry=.8,streak=.8)
    return fin(c.rgb()[...,0],std=.10)
def metal(R):
    c=bg(.5)
    for i in range(170): v=.5+R.normal(0,.08); c.stroke(curve(R.random()*W,R.random()*W,R.normal(0,.3),R.uniform(90,300),R.normal(0,.3)),G(v),width=R.uniform(20,62),opacity=.6,dry=R.uniform(.2,.8),streak=.4)
    for i in range(90): x,y=R.random(2)*W; c.stroke(curve(x,y,R.uniform(0,3.1),R.uniform(8,60),R.normal(0,.3)),G(R.choice([.85,.8,.22])),width=R.uniform(1.4,4),opacity=.7,dry=.6)
    for i in range(20): x,y=R.random(2)*W; c.stroke(curve(x,y,1.57,R.uniform(40,130),0),G(.24),width=R.uniform(5,15),opacity=.4,dry=.8,streak=.7)
    return fin(c.rgb()[...,0],std=.08)
def rust(R):
    v=.5+(fbm(W,W,5,6,seed=31)-.5)*1.1; c=Canvas(W,W,np.stack([v]*3,-1).astype(np.float32).copy(),wrap=3)
    for i in range(420): x,y=R.random(2)*W; c.stroke(curve(x,y,R.uniform(0,3.14),R.uniform(20,80),R.normal(0,1)),G(np.clip(v[int(y),int(x)]+R.normal(0,.16),.05,.95)),width=R.uniform(6,24),opacity=.6,dry=.7,streak=.8)
    return fin(c.rgb()[...,0],std=.15)
def brick(R):
    n,m=4,8; c=bg(.24)
    for j in range(m):
        for i in range(n):
            x=(i+.5+(j%2)*.5)*W/n; y=(j+.5)*W/m; b=.5+R.normal(0,.08); w=W/n*.92; h=W/m*.80; c.stroke([[x-w/2+3,y],[x+w/2-3,y]],G(b),width=h,opacity=1,taper0=0,taper1=0,streak=.3,cvar=.06,edge=0); c.stroke([[x-w/2+6,y-h*.36],[x+w/2-8,y-h*.36]],G(b+.22),width=6,opacity=.6,dry=.6,streak=.7); c.stroke([[x-w/2+4,y+h*.40],[x+w/2-3,y+h*.40]],G(b-.2),width=6,opacity=.6,dry=.4)
            for k in range(3): c.stroke(curve(x+R.uniform(-w/3,w/3),y+R.uniform(-h/4,h/4),R.normal(0,.3),R.uniform(16,50),0),G(b+R.normal(0,.1)),width=R.uniform(6,16),opacity=.5,dry=.6,streak=.8)
    return fin(c.rgb()[...,0],std=.13)
def concrete(R):
    c=bg(.5)
    for i in range(240): v=.5+R.normal(0,.09); c.stroke(curve(R.random()*W,R.random()*W,R.normal(0,.4),R.uniform(90,280),R.normal(0,.4)),G(v),width=R.uniform(20,66),opacity=.55,dry=R.uniform(.2,.8),streak=.45)
    for y in (0,W/2): c.stroke(curve(W/2,y+2,0,W*1.3,0),G(.26),width=4.5,opacity=.7,taper0=0,taper1=0); c.stroke(curve(W/2,y+8,0,W*1.3,0),G(.70),width=4,opacity=.4,taper0=0,taper1=0,dry=.4)
    for i in range(40): x=R.random()*W; c.stroke(curve(x,R.random()*W,1.57+R.normal(0,.04),R.uniform(60,210),0),G(R.choice([.3,.36,.66])),width=R.uniform(4,18),opacity=.35,dry=.8,streak=.7)
    for i in range(12): c.stroke(curve(R.random()*W,R.random()*W,R.uniform(0,3.1),R.uniform(50,160),R.normal(0,1.2)),G(.16),width=2.6,opacity=.75,wob=7)
    return fin(c.rgb()[...,0],std=.08)
def snow(R):
    c=bg(.55)
    for i in range(240): v=.55+R.normal(0,.07); c.stroke(curve(R.random()*W,R.random()*W,R.normal(.1,.3),R.uniform(90,300),R.normal(0,.5)),G(v),width=R.uniform(24,76),opacity=.5,dry=R.uniform(.2,.8),streak=.4,soft=.5)
    return fin(gf(c.rgb()[...,0],1.2,mode='wrap'),mean=.53,std=.045,cool=(.93,.96,1.10),warm=(1.02,1.0,.97))
def lattice(R):   # 창호지에 비친 띠살
    c=bg(.60)
    for i in range(80): c.stroke(curve(R.random()*W,R.random()*W,R.uniform(0,3.1),R.uniform(60,200),R.normal(0,.5)),G(.60+R.normal(0,.05)),width=R.uniform(26,70),opacity=.5,streak=.4)
    for i in range(9): x=(i)*W/8; c.stroke([[x,-20],[x,W+20]],G(.17),width=9 if i%8 else 20,opacity=.95,taper0=0,taper1=0,streak=.2)
    for y in (0,.09,.18,.44,.53,.62,.88): c.stroke([[-20,y*W],[W+20,y*W]],G(.17),width=8 if y else 20,opacity=.95,taper0=0,taper1=0,streak=.2)
    return np.clip(tint(c.rgb()[...,0]),0,1)
def leaf(R):
    c=bg(.36)
    for lay in range(3):
        for i in range(420): x,y=R.random(2)*W; v=.26+lay*.17+R.normal(0,.09); c.stroke(curve(x,y,R.uniform(0,6.3),R.uniform(20,46),R.normal(0,.8)),G(v),width=R.uniform(8,18),opacity=.95,dry=.2,streak=.35,taper0=.35,taper1=.45,cvar=.06)
    return fin(c.rgb()[...,0],std=.15)
def soil(R):
    c=bg(.46)
    for i in range(420): v=.46+R.normal(0,.12); c.stroke(curve(R.random()*W,R.random()*W,R.normal(0,.7),R.uniform(30,120),R.normal(0,.8)),G(v),width=R.uniform(12,42),opacity=.65,dry=R.uniform(.3,.9),streak=.6)
    for i in range(150): x,y=R.random(2)*W; r=R.uniform(4,13); c.stroke([[x-r*.5,y+2],[x+r*.5,y+2]],G(.16),width=r*1.5,opacity=.8,taper0=.4,taper1=.4); c.stroke([[x-r*.45,y],[x+r*.45,y]],G(.62+R.normal(0,.08)),width=r*1.2,opacity=.95,taper0=.4,taper1=.4)
    return fin(c.rgb()[...,0],std=.12)
if __name__=='__main__':
    only=sys.argv[1:]; A=np.zeros((4*S,5*S,3),np.uint8); src=os.path.join(H,'../../../art/g3env/mats_src.png')
    if only and os.path.exists(src): A=np.array(Image.open(src).convert('RGB'))
    for i,n in enumerate(NAMES):
        if only and n not in only: continue
        im=globals()[n](np.random.default_rng(100+i)); im=im.reshape(S,K,S,K,3).mean((1,3)); y,x=divmod(i,5); A[y*S:(y+1)*S,x*S:(x+1)*S]=(np.clip(im,0,1)*255+.5).astype(np.uint8)
    Image.fromarray(A).save(src); Image.fromarray(A).save(OUT+'mats.webp',quality=86,method=6); print('mats',os.path.getsize(OUT+'mats.webp'))
