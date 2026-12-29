"""먹 그림 도구. brush.c 를 불러 붓질, 방울, 번짐, 담묵(옅은 먹 바림)을 만든다.
   쓰는 법:  from ink import Ink ;  k=Ink(800,400,seed=1); k.stroke([(x,y,누름),...],R=30); k.save('a.webp')"""
import ctypes, os, numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'../../..'))
SO=os.path.join(ROOT,'art/g3ui/brush.so')
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(os.path.join(HERE,'brush.c')):
    os.makedirs(os.path.dirname(SO),exist_ok=True); os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC -o {SO} {HERE}/brush.c -lm')
L=ctypes.CDLL(SO); F=ctypes.POINTER(ctypes.c_float); cf=ctypes.c_float; ci=ctypes.c_int; cu=ctypes.c_uint32
class B(ctypes.Structure): _fields_=[('R',cf),('nb',ci),('ink',cf),('dry',cf),('grain',cf),('amt',cf),('hair',cf),('asp',cf),('split',cf),('jit',cf),('t0',cf),('t1',cf),('seed',cu),('lag',cf),('add',cf),('streak',cf),('side',cf),('nibA',cf),('nib',cf)]
L.stroke.argtypes=[F,F,F,ci,ci,F,F,F,ci,ctypes.POINTER(B)]; L.blot.argtypes=[F,F,F,ci,ci]+[cf]*8+[cu]; L.diffuse.argtypes=[F,F,ci,ci,ci,cf]; L.fbm.argtypes=[F,ci,ci,cf,cf,ci,cf,cf,cf,cu]
L.blot.argtypes=[F,F,F,ci,ci,cf,cf,cf,cf,cf,cf,cf,cf,cu]
def P(a): return a.ctypes.data_as(F)
def fbm(w,h,fx,fy=None,oct=4,gain=.5,ox=0,oy=0,seed=1):
    o=np.empty((h,w),np.float32); L.fbm(P(o),w,h,fx,fx if fy is None else fy,oct,gain,ox,oy,seed); return o
def norm(a,lo=2,hi=98): l,hh=np.percentile(a,[lo,hi]); return np.clip((a-l)/(hh-l+1e-9),0,1).astype(np.float32)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def blur(a,s): return nd.gaussian_filter(a,s,mode='nearest').astype(np.float32)
_papers={}
def paper(w,h,seed=1,scale=1.0):
    """한지 결. 잔 알갱이와 길게 엉킨 섬유가 섞여 있다. 0..1"""
    k=(w,h,seed,scale)
    if k in _papers: return _papers[k]
    r=np.random.default_rng(seed); g=blur(r.random((h,w)).astype(np.float32),.7*scale); g=norm(g)
    im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im); n=int(w*h/900/scale**2)
    for i in range(n):
        x,y=r.random()*w,r.random()*h; a=r.random()*6.283; l=(14+60*r.random()**2)*scale; b=r.normal(0,.35); q=[]
        for j in range(9): q.append((x,y)); x+=math.cos(a)*l/8; y+=math.sin(a)*l/8; a+=b/3+r.normal(0,.12)
        d.line(q,fill=int(70+185*r.random()),width=max(1,int(round(scale*(1+r.random())))))
    f=norm(blur(np.asarray(im,np.float32),.8*scale),2,99.5); m=norm(fbm(w,h,.022/scale,None,3,.5,seed=seed+5)); g2=norm(blur(r.random((h,w)).astype(np.float32),1.7*scale))
    H=norm(.44*g+.26*g2+.30*f+.16*m,1,99); _papers[k]=H; return H
def spline(pts,step=.9,ease=True):
    """(x,y,p) 점들을 지나는 부드러운 곡선으로 촘촘히 나눈다 (centripetal Catmull-Rom)"""
    p=np.array([(q[0],q[1],q[2] if len(q)>2 else 1) for q in pts],np.float64)
    if len(p)==2: p=np.vstack([p[0],(p[0]*2+p[1])/3,(p[0]+p[1]*2)/3,p[1]])
    a=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); out=[]
    for i in range(1,len(a)-2):
        p0,p1,p2,p3=a[i-1:i+3]; d=lambda u,v:max(np.hypot(*(u[:2]-v[:2])),1e-4)**.5; t0=0; t1=t0+d(p0,p1); t2=t1+d(p1,p2); t3=t2+d(p2,p3); n=max(2,int(np.hypot(*(p2[:2]-p1[:2]))/step)); t=np.linspace(t1,t2,n,endpoint=False)[:,None]
        A1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1; A2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2; A3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3; B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2; B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3; out.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    q=np.vstack(out+[p[-1:]]); q[:,2]=np.clip(q[:,2],.004,2); return q
class Ink:
    def __init__(s,w,h,seed=1,pscale=1.0,time=False):
        s.w,s.h,s.seed=w,h,seed; s.H=paper(w,h,seed%5+1,pscale); s.D=np.zeros((h,w),np.float32); s.T=np.full((h,w),-1,np.float32) if time else None; s.r=np.random.default_rng(seed); s.n=0
    def stroke(s,pts,R=20,nb=None,ink=1.1,dry=.35,grain=.8,amt=1.0,hair=None,asp=.8,split=.5,jit=.5,t=(0,1),lag=.55,add=.25,step=.9,seed=None,raw=False,streak=.7,side=0,nibA=.785,nib=0):
        q=np.asarray(pts,np.float64) if raw else spline(pts,step); s.n+=1; nb=nb or int(min(900,max(16,R*R*.42+12))); hair=(hair or max(.9,min(2.2,.5+R*.03)))/max(R,1e-3)
        X,Y,Q=[np.ascontiguousarray(q[:,i],np.float32) for i in range(3)]; b=B(R,nb,ink,dry,grain,amt,hair,asp,split,jit,t[0],t[1],(seed if seed is not None else s.seed*1000+s.n)&0xffffffff,lag,add,streak,side,nibA,nib); L.stroke(P(s.D),P(s.T) if s.T is not None else None,P(s.H),s.w,s.h,P(X),P(Y),P(Q),len(X),ctypes.byref(b)); return q
    def blot(s,x,y,r,ang=0,elong=0,dens=1,rough=.5,t=1.0): s.n+=1; L.blot(P(s.D),P(s.T) if s.T is not None else None,P(s.H),s.w,s.h,x,y,r,ang,elong,dens,rough,t,(s.seed*7919+s.n)&0xffffffff)
    def spatter(s,x,y,ang,n=20,spread=.5,dist=(10,120),size=(.6,5),dens=.95,t=1.0,fall=1.7):
        for i in range(n):
            a=ang+s.r.normal(0,spread); d=dist[0]+(dist[1]-dist[0])*s.r.random()**fall; z=size[0]+(size[1]-size[0])*s.r.random()**3.2*(1-.5*d/dist[1]); s.blot(x+math.cos(a)*d,y+math.sin(a)*d,z,a,s.r.random()*1.3*(z<size[1]*.6),dens*(.7+.3*s.r.random()),.6,t)
    def bleed(s,amount=1.0,it=14,rough=.75,seed=3):
        """젖은 자국이 종이 결을 따라 번진다"""
        n=norm(fbm(s.w,s.h,.045,None,4,.55,seed=seed+s.seed)); C=np.clip(n*rough+(1-rough)*.5+(s.H-.5)*.7,0,1).astype(np.float32)*min(1,amount); C=np.ascontiguousarray(C,np.float32); L.diffuse(P(s.D),P(C),s.w,s.h,it,.22)
    def edge(s,k=.35,r=3.0):
        """마르면서 가장자리에 먹이 몰린다"""
        s.D=np.clip(s.D+k*np.clip(s.D-blur(s.D,r),0,1),0,3).astype(np.float32)
    def wash(s,mask,dens=.3,soft=6,gran=.35,edge=.25,warp=10,seed=0):
        """옅은 먹을 넓게 칠한다. mask: 0..1 배열"""
        h,w=s.h,s.w
        if warp:
            nx=(fbm(w,h,.012,None,4,.55,seed=seed+91+s.seed)-.5)*2*warp; ny=(fbm(w,h,.012,None,4,.55,seed=seed+92+s.seed)-.5)*2*warp; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); mask=nd.map_coordinates(mask.astype(np.float32),[yy+ny,xx+nx],order=1,mode='nearest')
        m=blur(mask,soft) if soft else mask; e=np.clip(m*(1-blur(m,max(2,soft*1.6)))*4,0,1); c=norm(fbm(w,h,.006,None,5,.55,seed=seed+93+s.seed)); g=1+gran*(s.H-.5)+.55*(c-.5); d=m*dens*g*(1+edge*e*1.6); s.D=s.D+np.clip(d,0,3).astype(np.float32); return m
    def alpha(s,k=1.9): return 1-np.exp(-k*np.clip(s.D,0,4))
    def rgba(s,k=1.9,tint=None):
        a=s.alpha(k); lo=np.array(tint or (52,52,56),np.float32); hi=np.array((20,17,14),np.float32) if tint is None else np.array(tint,np.float32)*.82; c=lo+(hi-lo)*np.clip(a,0,1)[...,None]; return np.dstack([c,a*255]).clip(0,255).astype(np.uint8)
    def save(s,path,k=1.9,tint=None,q=82,crop=None,size=None,on=None):
        im=Image.fromarray(s.rgba(k,tint),'RGBA')
        if crop=='auto': im=im.crop(im.getchannel('A').point(lambda v:255 if v>6 else 0).getbbox())
        elif crop: im=im.crop(crop)
        if size: im=im.resize(size,Image.LANCZOS)
        if on: b=Image.new('RGBA',im.size,on); b.alpha_composite(im); im=b.convert('RGB')
        im.save(path,quality=q,method=6) if path.endswith('.webp') else im.save(path); return im
