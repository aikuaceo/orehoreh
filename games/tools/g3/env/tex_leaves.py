# 잎 무더기 시트(leaves.webp 1024x1024, 4x4 칸, 배경 투명). 밝기만 있는 그림이라 정점 색으로 물들인다.
#  0~3 솔잎 구름(납작) 4~7 넓은 잎 무더기 8~9 은행잎 10~11 덤불 12 갈대 13 마른 잔가지 14 솔가지 끝 15 옥수수·수수 잎
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from brush import *; from PIL import Image
from scipy.ndimage import gaussian_filter as gf
OUT=os.path.join(H,'../../../g3/assets/env/'); ART=os.path.join(H,'../../../art/g3env/'); S=256; K=2; W=S*K; G=lambda v:[v,v,v]
def new(): c=Canvas(W,W,wrap=0); c.a[...,:3]=.25; return c
def burst(c,R,x,y,r,v,n=16,up=True,w=3.2):      # 솔잎 한 다발: 위쪽으로 펼친 부챗살
    for i in range(n):
        a=(-1.57+R.uniform(-1.45,1.45)) if up else R.uniform(0,6.28); L=r*R.uniform(.65,1.1); c.stroke([[x,y],[x+np.cos(a)*L*.5,y+np.sin(a)*L*.5+L*.02],[x+np.cos(a)*L,y+np.sin(a)*L+L*.10]],G(np.clip(v+R.normal(0,.06),.03,.98)),width=w*R.uniform(.8,1.3),opacity=.95,taper0=.05,taper1=.5,streak=.2,dry=.1)
def pine(R,flat):
    c=new(); cx,cy=W/2,W*.54; rx,ry=W*.42,W*flat; P=[]
    for i in range(60): a=R.uniform(0,6.283); q=np.sqrt(R.random())*.86; c.stroke(curve(cx+np.cos(a)*rx*q,cy+np.sin(a)*ry*q*.8+W*.01,R.normal(0,.2),W*.16,0),G(.12+R.random()*.10),width=W*.075,opacity=1,taper0=.4,taper1=.4)
    for i in range(210): a=R.uniform(0,6.283); q=np.sqrt(R.random())*.98; P.append((cx+np.cos(a)*rx*q*(1+.10*np.sin(a*5)),cy+np.sin(a)*ry*q-(1-q*q)*ry*.25))
    P.sort(key=lambda p:p[1]-0)
    for x,y in P: t=np.clip((cy+ry-y)/(2*ry),0,1); burst(c,R,x,y,W*.078,.12+.52*t**1.1+R.normal(0,.04),12,w=4.2)
    for x,y in P[:80]: t=np.clip((cy+ry-y)/(2*ry),0,1); burst(c,R,x+R.normal(0,8),y+R.normal(4,6),W*.066,.46+.42*t,8,w=3.2)
    return c
def broad(R,sz=1.,asp=.86):
    c=new(); cx,cy=W/2,W*.52; rx,ry=W*.40,W*.40*asp
    for lay in range(4):
        for i in range([150,130,95,60][lay]):
            a=R.uniform(0,6.283); q=np.sqrt(R.random())*(1.0-.10*lay); x=cx+np.cos(a)*rx*q*(1+.08*np.sin(a*6+1)); y=cy+np.sin(a)*ry*q-lay*W*.022; t=np.clip((cy+ry-y)/(2*ry),0,1); v=.10+.17*lay+.26*t+R.normal(0,.05); d=np.arctan2(y-cy,x-cx)+R.normal(0,.7); L=W*.085*sz*R.uniform(.7,1.2); c.stroke(curve(x,y,d,L,R.normal(0,.7),7),G(np.clip(v,.03,.98)),width=L*.52,opacity=1,taper0=.45,taper1=.5,streak=.22,dry=.05,cvar=.05)
    return c
def ginkgo(R):
    c=new(); cx,cy=W/2,W*.52
    for lay in range(4):
        for i in range([130,110,85,55][lay]):
            a=R.uniform(0,6.283); q=np.sqrt(R.random())*(1-.1*lay); x=cx+np.cos(a)*W*.40*q; y=cy+np.sin(a)*W*.37*q-lay*W*.02; t=np.clip((cy+W*.37-y)/(W*.74),0,1); v=.16+.16*lay+.26*t+R.normal(0,.05); d=R.uniform(0,6.28); L=W*.05*R.uniform(.8,1.25)
            for k in (-.45,-.15,.15,.45): c.stroke([[x,y],[x+np.cos(d+k)*L*.6,y+np.sin(d+k)*L*.6],[x+np.cos(d+k)*L,y+np.sin(d+k)*L]],G(np.clip(v,.03,.98)),width=L*.42,opacity=1,taper0=.85,taper1=.12,streak=.2)
    return c
def bush(R):
    c=new(); 
    for lay in range(4):
        for i in range([150,130,90,60][lay]):
            a=R.uniform(3.14,6.283); q=np.sqrt(R.random())*(1-.09*lay); x=W/2+np.cos(a)*W*.44*q; y=W*.97+np.sin(a)*W*(.60+.10*np.sin(a*7))*q; t=np.clip((W*.97-y)/(W*.6),0,1); v=.07+.15*lay+.36*t+R.normal(0,.05); d=np.arctan2(y-W,x-W/2)+R.normal(0,.6); L=W*.075*R.uniform(.7,1.25); c.stroke(curve(x,y,d,L,R.normal(0,.8),7),G(np.clip(v,.03,.98)),width=L*.46,opacity=1,taper0=.45,taper1=.5,streak=.22)
    return c
def reed(R):
    c=new()
    for i in range(46):
        x=W/2+R.normal(0,W*.13); a=-1.57+R.normal(0,.20)+(x-W/2)/W*1.1; L=W*R.uniform(.55,.93); b=R.normal(0,.5)+(x-W/2)/W*1.6; p=[[x,W*.99]]; 
        for k in range(1,9): aa=a+b*(k/8)**2; p.append([p[-1][0]+np.cos(aa)*L/8,p[-1][1]+np.sin(aa)*L/8])
        v=.22+.42*R.random(); c.stroke(p,G(v),width=R.uniform(4,9),opacity=1,taper0=.02,taper1=.75,streak=.3)
        if R.random()<.42: q=p[-1]; [c.stroke(curve(q[0]+R.normal(0,5),q[1]+k*7-10,-1.57+R.normal(0,.5),30,R.normal(0,.6),5),G(.62+R.normal(0,.1)),width=8,opacity=.9,taper0=.3,taper1=.4,streak=.7) for k in range(5)]
    return c
def twig(R):
    c=new()
    def br(x,y,a,L,w,d):
        p=[[x,y]]; 
        for k in range(6): a+=R.normal(0,.16); x+=np.cos(a)*L/6; y+=np.sin(a)*L/6; p.append([x,y])
        c.stroke(p,G(.20+R.normal(0,.05)),width=w,opacity=1,taper0=0,taper1=.35,streak=.3)
        if d>0:
            for k in range(3 if d>1 else 4): q=p[R.integers(2,7)]; br(q[0],q[1],a+R.choice([-1,1])*R.uniform(.35,.95),L*R.uniform(.45,.72),w*.6,d-1)
    for i in range(3): br(W/2+R.normal(0,10),W*.99,-1.57+R.normal(0,.45),W*.55,11,3)
    return c
def tip(R):
    c=new(); c.stroke([[W*.08,W*.60],[W*.45,W*.55],[W*.86,W*.42]],G(.16),width=11,opacity=1,taper1=.6)
    for i in range(34): t=R.random(); x=W*(.14+.76*t); y=W*(.60-.02*t-.17*t*t); burst(c,R,x,y+R.normal(-4,9),W*.115,.16+.4*R.random(),11,w=4.0)
    return c
def willow(R):
    c=new()
    for i in range(64):
        x=W*(.5+R.uniform(-.36,.36)); y=W*(.03+.20*abs(x/W-.5)+R.uniform(0,.16)); L=W*R.uniform(.45,.80); p=[[x,y]]; a=1.57+(x/W-.5)*.35
        for k in range(8): a+=R.normal(0,.05); p.append([p[-1][0]+np.cos(a)*L/8,p[-1][1]+np.sin(a)*L/8])
        v=.16+.40*(i/64)+R.normal(0,.05); c.stroke(p,G(v*.8),width=3,opacity=1,taper0=0,taper1=.5)
        for q in range(1,9):
            for s_ in (-1,1): x0,y0=p[q]; c.stroke(curve(x0+s_*7,y0+R.uniform(-8,8),1.57+s_*.55+R.normal(0,.15),24,0,4),G(np.clip(v+R.normal(.04,.07),.04,.98)),width=6.5,opacity=1,taper0=.35,taper1=.55)
    return c
def corn(R):
    c=new()
    for s in range(3):
        x=W*(.26+.24*s)+R.normal(0,8); hgt=W*R.uniform(.78,.94); c.stroke([[x,W],[x+R.normal(0,6),W-hgt*.5],[x+R.normal(0,10),W-hgt]],G(.30),width=13,opacity=1,taper0=0,taper1=.5)
        for i in range(9): y=W-hgt*(.12+.095*i); sd=1 if i%2 else -1; L=W*R.uniform(.24,.36); a=-1.57+sd*R.uniform(.5,.85); p=[[x,y]]; [p.append([p[-1][0]+np.cos(a+sd*k*.30)*L/7,p[-1][1]+np.sin(a+sd*k*.30)*L/7]) for k in range(8)]; c.stroke(p,G(.26+.05*i+R.normal(0,.06)),width=17,opacity=1,taper0=.25,taper1=.7,streak=.3)
        for k in range(7): c.stroke(curve(x+R.normal(0,8),W-hgt-8,-1.57+R.normal(0,.5),40,0,4),G(.72),width=5,opacity=.95,taper1=.6)
    return c
R=lambda i:np.random.default_rng(300+i); cells=[pine(R(0),.20),pine(R(1),.17),pine(R(2),.23),pine(R(3),.26),broad(R(4)),broad(R(5),1.15,.8),broad(R(6),.9,.95),broad(R(7),1.0,.7),ginkgo(R(8)),ginkgo(R(9)),bush(R(10)),bush(R(11)),reed(R(12)),twig(R(13)),willow(R(14)),corn(R(15))]
o=np.zeros((4*S,4*S,4),np.uint8)
for i,c in enumerate(cells):
    a=c.alpha(); v=c.rgb()[...,0]; ed=gf((a>.5).astype(np.float32),5); v=v*np.where(a>.5,.72+.28*smooth(.5,.95,ed),1)      # 덩이 가장자리는 먹처럼 짙게
    m=a>.02; q=gf(v*m,6)/np.maximum(gf(m.astype(np.float32),6),1e-3); v=np.where(m,v,q); a=a.reshape(S,K,S,K).mean((1,3)); v=v.reshape(S,K,S,K).mean((1,3)); a[:2]=0; a[:,:2]=0; a[:,-2:]=0; a[-1:]=0
    y,x=divmod(i,4); t=np.clip(v,0,1)[...,None]; rgb=np.clip(v[...,None]*(np.array([.90,.94,1.14])*(1-t)+np.array([1.05,1.03,.88])*t),0,1); o[y*S:(y+1)*S,x*S:(x+1)*S,:3]=(rgb*255).astype(np.uint8); o[y*S:(y+1)*S,x*S:(x+1)*S,3]=(np.clip(a,0,1)*255).astype(np.uint8)
im=Image.fromarray(o,'RGBA'); im.save(OUT+'leaves.webp',quality=84,alpha_quality=90,method=6,exact=True); bgc=Image.new('RGBA',im.size,(188,170,196,255)); bgc.alpha_composite(im); bgc.convert('RGB').save(ART+'leaves_view.png'); print('leaves',os.path.getsize(OUT+'leaves.webp'))
