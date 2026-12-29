# 얼음 결(ice.webp 512, 이어짐): R 하얀 금, G 깊은 속금과 기포, B 서리 얼룩
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from brush import *; from PIL import Image; from scipy.ndimage import gaussian_filter as gf
S=1024; R=np.random.default_rng(9); OUT=os.path.join(H,'../../../g3/assets/env/')
def cracks(n,w,seed,dep=2):
    R=np.random.default_rng(seed); c=Canvas(S,S,np.zeros(3),wrap=3)
    def br(x,y,a,L,w,d):
        p=[[x,y]]; m=max(5,int(L/46))
        for k in range(m): a+=R.normal(0,.20)+(R.random()<.16)*R.choice([-1,1])*R.uniform(.4,.9); x+=np.cos(a)*L/m; y+=np.sin(a)*L/m; p.append([x,y])
        c.stroke(p,[1,1,1],width=w,opacity=.95,taper0=.02,taper1=.6,press=.9,streak=.25,wob=1.5); c.stroke(p,[.55,.55,.55],width=w*4.5,opacity=.32,dry=.9,streak=.9,taper1=.6)
        if d>0:
            for k in range(3): q=p[R.integers(1,m)]; br(q[0],q[1],a+R.choice([-1,1])*R.uniform(.5,1.2),L*R.uniform(.3,.6),w*.55,d-1)
    for i in range(n): br(R.random()*S,R.random()*S,R.random()*6.28,R.uniform(380,820),w,dep)
    return c.rgb()[...,0]
r=cracks(5,7,3); g=cracks(9,5,8,1); c=Canvas(S,S,(g[...,None]*np.ones(3)*.8).astype(np.float32).copy(),wrap=3)
for i in range(150): x,y=R.random(2)*S; q=R.uniform(3,10); c.stroke([[x-q*.4,y],[x+q*.4,y]],[.9,.9,.9],width=q,opacity=.6,taper0=.4,taper1=.4)
g=gf(c.rgb()[...,0],1.4,mode='wrap'); b=fbm(S,S,4,6,seed=71); b=np.clip((b-b.mean())/b.std()*.22+.5,0,1); f=Canvas(S,S,np.stack([b]*3,-1).astype(np.float32).copy(),wrap=3)
for i in range(260): x,y=R.random(2)*S; v=np.clip(b[int(y),int(x)]+R.normal(.02,.12),0,1); f.stroke(curve(x,y,R.normal(.3,.4),R.uniform(60,220),R.normal(0,.4)),[v,v,v],width=R.uniform(10,44),opacity=.6,dry=.9,streak=.8)
b=f.rgb()[...,0]; o=np.stack([r,g,b],-1).reshape(512,2,512,2,3).mean((1,3)); Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(OUT+'ice.webp',quality=82,method=6); print('ice',os.path.getsize(OUT+'ice.webp'))
