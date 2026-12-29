"""장면을 넘기는 큰 붓: 다섯 번의 넓은 붓질이 화면을 덮는다. R=언제 덮이는지(0..255). 결과: g3/assets/ui/wipe.webp"""
import numpy as np, sys
from PIL import Image
from ink import *
W,H=480,270; k=Ink(W,H,seed=11,time=True)
rows=[(-10,30,.00,.30,1,58),(8,98,.16,.46,-1,62),(-4,160,.34,.64,1,64),(6,222,.52,.82,-1,62),(0,262,.70,.96,1,46)]
for x0,y,a,b,d,R in rows:
    xs=np.linspace(-70,W+70,9); r=np.random.default_rng(int(y)); pts=[(x,y+r.normal(0,5)+8*np.sin(x*.012+y),.92+.12*r.random()) for x in xs]
    if d<0: pts=pts[::-1]
    k.stroke(pts,R=R,ink=1.5,dry=.42,grain=.75,amt=1.1,hair=1.5,split=.7,jit=.6,t=(a,b),lag=.35,add=.6,streak=.9)
T=k.T.copy(); D=np.clip(k.D,0,1.4)
# 붓이 스치지 않은 자리와 옅은 자리는 조금 늦게 채워진다
late=np.clip(1-(D/.85),0,1); T2=np.where(T<0,1.0,T); T2=np.clip(T2+late*.16,0,1.0)
n=norm(fbm(W,H,.03,None,4,.5,seed=5)); base=np.linspace(.1,.9,H)[:,None]*np.ones((1,W)); hole=(T<0)|(D<.04); T2=np.where(hole,np.clip(base+.16+(n-.5)*.2,0,1),T2)
T2=norm(T2,0,100); R8=(T2*255).astype(np.uint8); out=np.dstack([R8,R8,R8]); Image.fromarray(out,'RGB').save('../../../g3/assets/ui/wipe.webp',quality=88,method=6); Image.fromarray(R8).save('../../../art/g3ui/out/wipe.png'); print(T2.min(),T2.max(),hole.mean())
