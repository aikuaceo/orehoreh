"""두루마리 띠의 바탕: 가로로 이어지는 먹 산수 → g3/assets/ui/strip.webp (1800x250, 좌우가 이어진다)"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from ink import *
W,H=1800,250; rg=np.random.default_rng(8); x=np.arange(W)/W*2*math.pi; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def per(seed,fs,ps): r=np.random.default_rng(seed); return sum(p*np.sin(f*x+r.random()*6.28)*(.6+.4*np.sin((f//3+1)*x+r.random()*6.28)) for f,p in zip(fs,ps))
def loopnoise(f,seed): n=norm(fbm(W+400,H,f,None,5,.55,seed=seed)); t=np.clip((np.arange(400))/400,0,1)[None,:]; a=n[:,:W].copy(); a[:,:400]=n[:,:400]*t+n[:,W:W+400]*(1-t); return a
n1,n2=loopnoise(.01,3),loopnoise(.05,4); im=np.ones((H,W,3),np.float32)*np.array((233,222,199),np.float32); im*=(.93+.09*n1+.04*n2)[...,None]
for i,(base,amp,fs,ps,d,col) in enumerate([(120,1,(3,5,8,13,21,34),(16,13,9,6,4,2.4),.26,(122,124,118)),(150,1,(4,7,11,17,29,43),(18,13,9,6,4,2.4),.36,(92,92,86)),(196,1,(5,9,14,23,37,55),(14,11,8,5,3,2),.52,(62,58,52))]):
    r=base-np.abs(per(20+i,fs,ps))*1.25-6*norm(per(60+i,(60,97,140),(1,1,.8)))*(1.4-.3*i); dy=yy-r[None,:]; m=smooth(-1.2,1.2,dy)*np.exp(-np.clip(dy,0,None)/(34+16*i))*d*(.62+.6*n1+.3*n2); im=im*(1-m[...,None])+np.array(col,np.float32)*m[...,None]
    e=np.exp(-(dy/1.5)**2)*(.25+.18*i)*smooth(.25,.6,n2); im=im*(1-e[...,None])+np.array((40,35,30),np.float32)*e[...,None]
k=Ink(W,H,seed=5,pscale=1.2)
for i in range(120):
    a,b=40+rg.random()*(W-80),214+rg.random()*34; l=6+10*rg.random(); [k.stroke([(a+j*2.6,b,.8),(a+j*2.6+(j-1.5)*2.4+rg.normal(0,1),b-l,.1)],R=.9,ink=1,dry=.4,grain=.6,amt=.42) for j in range(4)]
a=k.alpha(2.0)[...,None]; im=im*(1-a)+np.array((44,38,32),np.float32)*a
Image.fromarray(im.clip(0,255).astype(np.uint8)).save(ROOT+'/g3/assets/ui/strip.webp',quality=70,method=6); Image.fromarray(im.clip(0,255).astype(np.uint8)).save(ROOT+'/art/g3ui/out/strip.png'); print(os.path.getsize(ROOT+'/g3/assets/ui/strip.webp')//1024,'KB')
