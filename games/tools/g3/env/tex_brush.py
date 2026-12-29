# 붓결 시트: R 굵은 붓질, G 붓털 결, B 물감 얼룩 (512, 사방으로 이어짐) → g3/assets/env/brush.webp
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from brush import *; from PIL import Image
from scipy.ndimage import gaussian_filter as gf
OUT=os.path.join(H,'../../../g3/assets/env/'); os.makedirs(OUT,exist_ok=True); S=512; R=np.random.default_rng(4)
def norm(x,k=2.2): x=(x-x.mean())/x.std(); return np.clip(.5+x/(2*k),0,1)
# R: 넓은 붓으로 겹쳐 칠한 바탕. 방향은 천천히 흐른다
c=Canvas(S,S,np.array([.5,.5,.5]),wrap=3); flow=fbm(S,S,2,3,seed=5)*6.28*1.2
for lay,(n,w0,w1,l0,l1,op) in enumerate([(260,46,92,120,260,.75),(420,24,52,70,180,.6),(520,12,28,50,120,.5)]):
    for i in range(n):
        x,y=R.random(2)*S; a=flow[int(y),int(x)]+R.normal(0,.28); v=np.clip(.5+R.normal(0,.19),.05,.95); c.stroke(curve(x,y,a,R.uniform(l0,l1),R.normal(0,.7)),[v,v,v],width=R.uniform(w0,w1),opacity=op*R.uniform(.6,1),dry=R.uniform(.1,.7),streak=R.uniform(.25,.6),cvar=.08,soft=.4,wob=1.5)
r=norm(gf(c.rgb()[...,0],.6,mode='wrap'),2.4)
# G: 마른 붓털 결
c=Canvas(S,S,np.array([.5,.5,.5]),wrap=3); flow2=fbm(S,S,3,3,seed=9)*6.28
for i in range(2600):
    x,y=R.random(2)*S; a=flow2[int(y),int(x)]+R.normal(0,.35); v=np.clip(.5+R.normal(0,.25),0,1); c.stroke(curve(x,y,a,R.uniform(24,90),R.normal(0,.5)),[v,v,v],width=R.uniform(5,18),opacity=R.uniform(.35,.85),dry=R.uniform(.5,1.1),streak=R.uniform(.6,1),cvar=.16,soft=.22)
g=norm(c.rgb()[...,0],2.5)
# B: 번진 물감 얼룩(테두리가 진한 수채 자국)
b=np.zeros((S,S),np.float32)
for k,(f,s,amp) in enumerate([(3,1,1.),(5,3,.7),(9,5,.45)]):
    n=fbm(S,S,f,5,seed=20+k); wx=fbm(S,S,4,4,seed=40+k)-.5; wy=fbm(S,S,4,4,seed=60+k)-.5; yy,xx=np.mgrid[0:S,0:S]; n=n[(yy+wy*90).astype(int)%S,(xx+wx*90).astype(int)%S]; q=(n-n.mean())/n.std(); lev=np.floor(q*1.6+.5); e=np.abs(q*1.6-lev); b+=amp*(lev*.5-(1-smooth(.0,.10,.5-np.abs(e)))*.35)
b=norm(gf(b,.9,mode='wrap'),2.4)
im=np.stack([r,g,b],-1); Image.fromarray((im*255+.5).astype(np.uint8)).save(OUT+'brush.webp',quality=88,method=6)
Image.fromarray(np.concatenate([np.repeat((im[...,i:i+1]*255).astype(np.uint8),3,2) for i in range(3)],1)).save(os.path.join(H,'../../../art/g3env/brush_view.png')); print(os.path.getsize(OUT+'brush.webp'),im.reshape(-1,3).mean(0),im.reshape(-1,3).std(0))
