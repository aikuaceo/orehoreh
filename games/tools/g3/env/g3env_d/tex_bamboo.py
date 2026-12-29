# 댓잎 시트(g3env_d_bamboo.webp 1024x1024, 4x4 칸 가운데 맨 윗줄 넷만 쓴다). 도구함의 잎 시트처럼 밝기만 있는 그림.
# 실행: /opt/art/bin/python -I tools/g3/env/g3env_d/tex_bamboo.py
import sys, os; H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H0,'..'))
import numpy as np; from brush import *; from PIL import Image
OUT=os.path.join(H0,'../../../../g3/assets/env/'); ART=os.path.join(H0,'../../../../art/g3env_d/'); S=256; K=2; W=S*K; G=lambda v:[v,v,v]
def leaf(c,R,x,y,a,L,v,w):   # 가운데가 넓고 끝이 뾰족한 잎. 끝으로 갈수록 아래로 처진다
    p=[[x,y]]; q=a
    for i in range(6):
        p.append([p[-1][0]+np.cos(q)*L/6,p[-1][1]+np.sin(q)*L/6]); q+=(1.45-q)*.09 if abs(q-1.45)<3 else 0
    c.stroke(p,G(np.clip(v,.04,.98)),width=w,opacity=1,taper0=.32,taper1=.72,streak=.16,dry=.03,cvar=.04)
def spray(R,n,dirx):
    c=Canvas(W,W,wrap=0); c.a[...,:3]=.25; cx,cy=W*.5,W*.30
    nodes=[]
    for b in range(n):
        a=R.uniform(-.55,3.7); r=W*R.uniform(.05,.30); x=cx+np.cos(a)*r*1.15; y=cy+np.sin(a)*r*.75+W*.04; nodes.append((x,y))
        c.stroke([[cx,cy-W*.02],[(cx+x)/2+R.normal(0,8),(cy+y)/2-W*.02],[x,y]],G(.22),width=W*.010,opacity=1,taper0=.2,taper1=.6)
    for lay in range(3):
        for (x,y) in nodes:
            for k in range([5,5,4][lay]):
                a=1.45+R.normal(0,.78); L=W*R.uniform(.17,.29); xx=x+R.normal(0,W*.018); yy=y+R.normal(0,W*.016)-lay*W*.012
                t=np.clip(1-(yy-W*.08)/(W*.62),0,1); leaf(c,R,xx,yy,a,L,.10+.24*lay+.30*t+R.normal(0,.05),W*R.uniform(.026,.038))
    return c
from scipy.ndimage import gaussian_filter as gf
o=np.zeros((S*4,S*4,4),np.uint8)
for i in range(4):
    R=np.random.default_rng(900+i*7); c=spray(R,[9,11,8,12][i],0); a=c.alpha(); v=c.rgb()[...,0]; ed=gf((a>.5).astype(np.float32),4); v=v*np.where(a>.5,.74+.26*smooth(.5,.95,ed),1)
    m=a>.02; q=gf(v*m,6)/np.maximum(gf(m.astype(np.float32),6),1e-3); v=np.where(m,v,q); a=a.reshape(S,K,S,K).mean((1,3)); v=v.reshape(S,K,S,K).mean((1,3)); a[:3]=0; a[:,:3]=0; a[:,-3:]=0; a[-3:]=0
    s=np.clip(v,0,1)[...,None]; rgb=np.clip(v[...,None]*(np.array([.90,.94,1.14])*(1-s)+np.array([1.05,1.03,.88])*s),0,1); o[0:S,i*S:(i+1)*S,:3]=(rgb*255).astype(np.uint8); o[0:S,i*S:(i+1)*S,3]=(np.clip(a,0,1)*255).astype(np.uint8)
im=Image.fromarray(o,'RGBA'); im.save(OUT+'g3env_d_bamboo.webp',quality=84,alpha_quality=88,method=6,exact=True); print(os.path.getsize(OUT+'g3env_d_bamboo.webp'))
bg=Image.new('RGBA',(1024,256),(70,70,104,255)); bg.alpha_composite(im.crop((0,0,1024,256))); bg.convert('RGB').save(ART+'bamboo_view.png')
