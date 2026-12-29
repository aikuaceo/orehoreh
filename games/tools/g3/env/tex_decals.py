# 땅에 붙이는 붓 그림 시트(decals.webp 1024x1024, 4x4 칸, 투명)
#  0 갈라진 땅 1 갈라진 땅2 2 자갈 3 자갈2 | 4 바퀴 자국(세로로 이어짐) 5 전차 궤도 자국(세로로 이어짐) 6 포탄 구덩이 7 그을음 | 8 웅덩이 9 지푸라기 10 낙엽 11 밝은 마른 붓질 | 12 어두운 마른 붓질 13 발자국 한 쌍 14 부서진 나무 조각 15 흙 위 발자국
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from brush import *; from PIL import Image
from scipy.ndimage import gaussian_filter as gf
OUT=os.path.join(H,'../../../g3/assets/env/'); ART=os.path.join(H,'../../../art/g3env/'); S=256; K=2; W=S*K
def new(w=0): c=Canvas(W,W,wrap=w); return c
DK='#4a3340'; DK2='#6a4a48'; LT='#f0d3a0'; ST='#8d7d92'
def crack(R,n=5,col=DK,lt=LT,w=7.):
    c=new()
    def br(x,y,a,L,w,d):
        p=[[x,y]]; m=9
        for k in range(m): a+=R.normal(0,.36); x+=np.cos(a)*L/m; y+=np.sin(a)*L/m; p.append([x,y])
        p=np.array(p); c.stroke(p+[1.5,w*.55+1.5],lt,width=w*.8,opacity=.55,taper0=0,taper1=.7,dry=.5); c.stroke(p,col,width=w,opacity=.92,taper0=0,taper1=.8,press=.7,streak=.2)
        if d>0:
            for k in range(3): q=p[R.integers(2,m)]; br(q[0],q[1],a+R.choice([-1,1])*R.uniform(.5,1.2),L*R.uniform(.4,.7),w*.6,d-1)
    a0=R.uniform(0,6)
    for i in range(n): br(W/2,W/2,a0+i*6.283/n+R.normal(0,.2),W*R.uniform(.28,.42),w,2)
    return c
def pebbles(R,n=26,big=1.):
    c=new()
    for i in range(n):
        a=R.uniform(0,6.283); q=np.sqrt(R.random()); x=W/2+np.cos(a)*W*.40*q; y=W/2+np.sin(a)*W*.40*q; r=R.uniform(6,19)*big*(1.15-q*.5); v=R.uniform(.85,1.15); col=hexc(ST)*v
        c.stroke([[x-r*.55+4,y+r*.42],[x+r*.65+4,y+r*.42]],DK,width=r*1.15,opacity=.55,taper0=.4,taper1=.4); c.stroke([[x-r*.55,y],[x+r*.55,y]],col,width=r*1.35,opacity=1,taper0=.38,taper1=.38,streak=.15); c.stroke([[x-r*.45,y-r*.26],[x+r*.3,y-r*.30]],np.clip(col*1.45,0,1),width=r*.55,opacity=.9,taper0=.4,taper1=.4)
    return c
def wheel(R):
    c=new(2)
    for s in (.30,.70):
        for i in range(26): c.stroke(curve(W*s+R.normal(0,9),R.random()*W,1.57+R.normal(0,.05),R.uniform(90,300),R.normal(0,.12)),DK2,width=R.uniform(5,17),opacity=R.uniform(.2,.55),dry=.8,streak=.8)
        for e in (-1,1):
            for i in range(9): c.stroke(curve(W*s+e*W*.045+R.normal(0,3),R.random()*W,1.57+R.normal(0,.03),R.uniform(80,220),0),LT if e<0 else DK,width=R.uniform(4,9),opacity=.5,dry=.8,streak=.8)
    return c
def track(R):
    c=new(2)
    for s in (.24,.76):
        for i in range(12): c.stroke(curve(W*s,R.random()*W,1.57,R.uniform(120,320),0),DK2,width=W*.15,opacity=.22,dry=.7,streak=.7)
        for k in range(20): y=(k+.5)*W/20; c.stroke([[W*(s-.075),y+R.normal(0,2)],[W*(s+.075),y+R.normal(0,2)]],DK,width=8,opacity=R.uniform(.45,.8),taper0=.05,taper1=.05,dry=.3,streak=.5); c.stroke([[W*(s-.07),y+8],[W*(s+.07),y+8]],LT,width=5,opacity=R.uniform(.2,.45),dry=.6,streak=.8)
    return c
def crater(R):
    c=new()
    for i in range(150): a=R.uniform(0,6.283); r=W*R.uniform(.26,.44); x=W/2+np.cos(a)*r*.6; y=W/2+np.sin(a)*r*.6; c.stroke([[x,y],[W/2+np.cos(a)*r,W/2+np.sin(a)*r]],R.choice(['#7a5546','#a57a55','#5c404a']),width=R.uniform(8,26),opacity=R.uniform(.3,.7),dry=.8,streak=.8,taper0=.1,taper1=.6)
    for i in range(60): a=R.uniform(0,6.283); r=W*.24*R.random()**.5; c.stroke(curve(W/2+np.cos(a)*r,W/2+np.sin(a)*r,a+1.57,W*.18,1.),'#33242f',width=R.uniform(20,44),opacity=.45,dry=.4,taper0=.3,taper1=.4)
    for i in range(46): a=R.uniform(3.5,6.0); r=W*R.uniform(.24,.29); c.stroke(curve(W/2+np.cos(a)*r,W/2+np.sin(a)*r,a+1.57,W*.10,1.),LT,width=R.uniform(5,12),opacity=.55,dry=.7,streak=.8,taper0=.3,taper1=.4)
    return c
def scorch(R):
    c=new()
    for i in range(190): a=R.uniform(0,6.283); r=W*(.10+.36*R.random()**.8); c.stroke([[W/2+np.cos(a)*r*.25,W/2+np.sin(a)*r*.25],[W/2+np.cos(a)*r,W/2+np.sin(a)*r]],R.choice(['#241a26','#38262d','#4c343a']),width=R.uniform(14,44),opacity=R.uniform(.2,.55),dry=.9,streak=.8,taper0=.1,taper1=.7)
    return c
def puddle(R):
    yy,xx=np.mgrid[0:W,0:W]; r=np.hypot((xx-W/2)/(W*.40),(yy-W/2)/(W*.27)); r+=(fbm(W,W,4,4,seed=12)-.5)*.8; c=new(); a=smooth(1.0,.94,r); e=np.exp(-((r-.96)/.05)**2); c.a[...,:3]=(hexc('#8f97c8')*(1-smooth(1.,.2,r))[...,None]+hexc('#c9c6e6')*smooth(1.,.2,r)[...,None]); c.a[...,3]=a*.80; c.a[...,:3]=c.a[...,:3]*(1-e[...,None]*.6)+hexc('#4d3c50')*e[...,None]*.6; c.a[...,3]=np.maximum(c.a[...,3],e*.7*(r<1.05))
    for i in range(16): c.stroke(curve(W/2+R.normal(0,60),W/2+R.normal(0,34),0,R.uniform(40,150),0),'#f4effc',width=R.uniform(3,7),opacity=.6,taper0=.3,taper1=.4)
    return c
def straw(R,cols=('#e2c37a','#c79d56','#8f6a44'),n=230,L=(26,70),w=(2.4,5)):
    c=new()
    for i in range(n): a=R.uniform(0,6.283); q=R.random()**.7*.42; c.stroke(curve(W/2+np.cos(a)*W*q,W/2+np.sin(a)*W*q,R.uniform(0,3.14),R.uniform(*L),R.normal(0,.5)),str(R.choice(cols)),width=R.uniform(*w),opacity=.95,taper0=.05,taper1=.3)
    return c
def leaves(R):
    c=new()
    for i in range(70): a=R.uniform(0,6.283); q=R.random()**.6*.44; x=W/2+np.cos(a)*W*q; y=W/2+np.sin(a)*W*q; d=R.uniform(0,6.28); L=R.uniform(16,34); c.stroke(curve(x+3,y+5,d,L,.6),DK,width=L*.5,opacity=.4,taper0=.45,taper1=.5); c.stroke(curve(x,y,d,L,.6),str(R.choice(['#e0a63c','#c9702f','#b04a2c','#d9c04c'])),width=L*.5,opacity=1,taper0=.45,taper1=.5,streak=.3)
    return c
def dry(R,col,n=30):
    c=new(); a0=R.normal(0,.12)
    for i in range(n): c.stroke(curve(W/2+R.normal(0,W*.13),W/2+R.normal(0,W*.11),a0+R.normal(0,.12),R.uniform(120,330),R.normal(0,.35)),np.clip(hexc(col)*R.uniform(.88,1.1),0,1),width=R.uniform(18,60),opacity=R.uniform(.25,.6),dry=R.uniform(.7,1.25),streak=.9,taper0=.1,taper1=.5,soft=.25)
    return c
def feet(R):
    c=new()
    for sx,sy in ((.36,.66),(.63,.32)):
        c.stroke([[W*sx,W*(sy+.13)],[W*sx,W*(sy-.12)]],'#6f7fb4',width=W*.13,opacity=.85,taper0=.22,taper1=.35,streak=.1); c.stroke([[W*sx,W*(sy+.23)],[W*sx,W*(sy+.15)]],'#6f7fb4',width=W*.115,opacity=.85,taper0=.4,taper1=.3,streak=.1); c.stroke([[W*(sx+.055),W*(sy+.20)],[W*(sx+.065),W*(sy-.08)]],'#ffffff',width=9,opacity=.8,taper0=.3,taper1=.4)
    return c
def feetd(R):   # 흙 위의 군화 자국 한 쌍: 눌린 어두운 자리와 밀려난 밝은 흙
    c=new()
    for sx,sy in ((.35,.66),(.64,.32)):
        c.stroke([[W*(sx+.02),W*(sy+.15)],[W*(sx+.02),W*(sy-.13)]],'#d9b184',width=W*.17,opacity=.38,taper0=.25,taper1=.4,dry=.7,streak=.7); c.stroke([[W*sx,W*(sy+.12)],[W*sx,W*(sy-.12)]],'#5a3c36',width=W*.12,opacity=.72,taper0=.22,taper1=.35,streak=.35,dry=.3); c.stroke([[W*sx,W*(sy+.225)],[W*sx,W*(sy+.155)]],'#5a3c36',width=W*.105,opacity=.72,taper0=.4,taper1=.3,streak=.35,dry=.3)
        for k in range(4): y=sy+.08-k*.055; c.stroke([[W*(sx-.045),W*y],[W*(sx+.045),W*y]],'#3a2628',width=5,opacity=.55,taper0=.2,taper1=.2)
    return c
def planks(R):
    c=new()
    for i in range(11): a=R.uniform(0,6.283); q=R.random()*.32; x=W/2+np.cos(a)*W*q; y=W/2+np.sin(a)*W*q; d=R.uniform(0,3.1); L=R.uniform(70,170); w=R.uniform(10,20); p=curve(x,y,d,L,0,4); c.stroke(p+[5,8],DK,width=w,opacity=.5,taper0=.02,taper1=.06); c.stroke(p,str(R.choice(['#8a6447','#a07a55','#6d4e3c'])),width=w,opacity=1,taper0=.03,taper1=.08,streak=.4); c.stroke(p-[1,w*.25],'#d0a878',width=w*.22,opacity=.8,taper0=.05,taper1=.2)
    return c
R=lambda i:np.random.default_rng(500+i); cells=[crack(R(0)),crack(R(1),4,w=5.5),pebbles(R(2)),pebbles(R(3),15,1.6),wheel(R(4)),track(R(5)),crater(R(6)),scorch(R(7)),puddle(R(8)),straw(R(9)),leaves(R(10)),dry(R(11),'#f3d7a4'),dry(R(12),'#5f4250'),feet(R(13)),planks(R(14)),feetd(R(18))]
o=np.zeros((4*S,4*S,4),np.uint8)
for i,c in enumerate(cells):
    a=c.alpha(); v=c.rgb(); m=(a>.03).astype(np.float32); w=gf(m,7)+1e-3; fill=np.stack([gf(v[...,k]*m,7)/w for k in range(3)],-1); v=np.where(m[...,None]>0,v,fill); a=a.reshape(S,K,S,K).mean((1,3)); v=v.reshape(S,K,S,K,3).mean((1,3)); y,x=divmod(i,4)
    if i not in (4,5): a[:2]=0; a[-2:]=0
    a[:,:2]=0; a[:,-2:]=0; o[y*S:(y+1)*S,x*S:(x+1)*S,:3]=(np.clip(v,0,1)*255).astype(np.uint8); o[y*S:(y+1)*S,x*S:(x+1)*S,3]=(np.clip(a,0,1)*255).astype(np.uint8)
im=Image.fromarray(o,'RGBA'); im.save(OUT+'decals.webp',quality=82,alpha_quality=88,method=6,exact=True); b=Image.new('RGBA',im.size,(196,150,104,255)); b.alpha_composite(im); b.convert('RGB').save(ART+'decals_view.png'); print('decals',os.path.getsize(OUT+'decals.webp'))
