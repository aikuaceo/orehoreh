# 붓 엔진 파이썬 쪽: Canvas 에 획을 긋는다.  /opt/art/bin/python -I  로 실행하는 스크립트에서 sys.path 에 이 폴더를 넣고 import brush
import ctypes, os, subprocess, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); SO=os.path.join(H,'libbrush.so')
if not os.path.exists(SO): subprocess.check_call(['gcc','-O3','-march=native','-shared','-fPIC','-o',SO,os.path.join(H,'brush.c'),'-lm'])
L=ctypes.CDLL(SO)
class Par(ctypes.Structure): _fields_=[(k,ctypes.c_float) for k in 'width opacity dry streak cvar taper0 taper1 edge wob press load soft'.split()]+[('mode',ctypes.c_int),('wrap',ctypes.c_int),('seed',ctypes.c_uint32)]
fp=np.ctypeslib.ndpointer(np.float32,flags='C'); ip=np.ctypeslib.ndpointer(np.int32,flags='C')
L.bs_many.argtypes=[fp,ctypes.c_int,ctypes.c_int,fp,ip,fp,ctypes.c_void_p,ctypes.c_int]; L.bs_noise.argtypes=[fp,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_uint32]
D=dict(width=10,opacity=.8,dry=.2,streak=.5,cvar=.1,taper0=.12,taper1=.25,edge=0,wob=0,press=.2,load=1.,soft=.3,mode=0,wrap=0,seed=1)
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)],np.float32)
class Canvas:
    def __init__(s,w,h,bg=None,wrap=0): s.w,s.h,s.wrap=w,h,wrap; s.a=np.zeros((h,w,4),np.float32); s.q=[]; s.n=0; (s.fill(bg) if bg is not None else None)
    def fill(s,c): c=hexc(c) if isinstance(c,str) else c; s.a[...,:3]=c; s.a[...,3]=1; return s
    def stroke(s,pts,col,**k):
        col=hexc(col) if isinstance(col,str) else np.asarray(col,np.float32); s.n+=1; o=dict(D); o['wrap']=s.wrap; o['seed']=s.n*7919+13; o.update(k); s.q.append((np.asarray(pts,np.float32).reshape(-1,2),col,o))
        if len(s.q)>20000: s.flush()
        return s
    def flush(s):
        if not s.q: return s
        P=(Par*len(s.q))(); C=np.zeros((len(s.q),4),np.float32); N=np.zeros(len(s.q),np.int32); pts=[]
        for i,(p,c,o) in enumerate(s.q):
            for k,v in o.items(): setattr(P[i],k,int(v) if k in('mode','wrap','seed') else float(v))
            C[i,:3]=c[:3]; N[i]=len(p); pts.append(p)
        L.bs_many(s.a,s.w,s.h,np.concatenate(pts).astype(np.float32),N,C,ctypes.addressof(P),len(s.q)); s.q=[]; return s
    def rgb(s): s.flush(); return np.clip(s.a[...,:3],0,1)
    def alpha(s): s.flush(); return np.clip(s.a[...,3],0,1)
def curve(x,y,ang,length,bend=0,n=8):
    t=np.linspace(0,1,n); a=ang+bend*(t-.5); dx=np.cos(a),np.sin(a); s=length/(n-1); X=np.concatenate([[0],np.cumsum(dx[0][:-1])*s]); Y=np.concatenate([[0],np.cumsum(dx[1][:-1])*s]); X-=X[n//2]; Y-=Y[n//2]; return np.stack([x+X,y+Y],1).astype(np.float32)
def noise(w,h,fx,fy=None,seed=1): o=np.zeros((h,w),np.float32); L.bs_noise(o,w,h,fx,fy or fx,seed); return o
def fbm(w,h,f,o=5,seed=1,fy=None,gain=.5):
    s=np.zeros((h,w),np.float32); a=1; t=0
    for i in range(o): s+=a*noise(w,h,min(f<<i,w//2),min((fy or f)<<i,h//2),seed+i*17); t+=a; a*=gain
    return s/t
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
