"""3D 조립 모형 → 도트 그림. 재료 번호·법선·깊이를 8배 크기로 그린 뒤 도트로 바꾼다."""
import os, ctypes as C, numpy as np
from math import *
from geo import *
HERE=os.path.dirname(os.path.abspath(__file__)); ART=os.path.abspath(os.path.join(HERE,'../../../art/g1soldiers'))
SO=os.path.join(ART,'libpx.so')
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(os.path.join(HERE,'px.c')):
    os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC "{HERE}/px.c" -o "{SO}" -lm')
L=C.CDLL(SO); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); ip=np.ctypeslib.ndpointer(np.int32,flags='C'); up=np.ctypeslib.ndpointer(np.uint16,flags='C')
L.raster.argtypes=[C.c_int,C.c_int,fp,C.c_void_p,C.c_int,ip,up,fp,C.c_void_p,up]
L.reduce.argtypes=[C.c_int,C.c_int,C.c_int,up,fp,fp,fp,C.c_int,C.c_int,C.c_float,fp,fp,C.c_int,up,fp,fp,fp,fp]

CELL=64; AX,AY=32,54; S=8; ELEV=28.0
YAW=[0,45,90,135,180]   # S SE E NE N
LIGHT=nrm([-0.42,0.80,0.50])   # 보는 사람 기준: 왼쪽 위 앞

class Surf:
    """표면 하나의 성질: 재료, 묶음(안쪽 선을 긋는 단위), 다수결 무게, 명암 치우침."""
    def __init__(s,mat,grp,w=1.,cov=2.,bias=0.,flat=None,noline=False,sh=1.,thin=False,tex=None):
        s.mat,s.grp,s.w,s.cov,s.bias,s.flat,s.noline,s.sh,s.thin,s.tex=mat,grp,w,cov,bias,flat,noline,sh,thin,tex; s.bone=None

class Model:
    def __init__(s): s.parts=[]; s.surfs=[None]; s.grps={}; s._b=None
    def add(s,bone,mesh,mat,grp=None,**k):
        g=s.grps.setdefault(grp or bone,len(s.grps)+1); s.surfs.append(Surf(mat,g,**k)); s.surfs[-1].bone=bone; s.parts.append((bone,mesh,len(s.surfs)-1)); s._b=None; return len(s.surfs)-1
    def swatch(s,mat,grp,**k):
        """모양 없이 색만 가진 표면(무늬가 갈아 끼울 때 쓴다)"""
        g=s.grps.setdefault(grp,len(s.grps)+1); s.surfs.append(Surf(mat,g,**k)); return len(s.surfs)-1
    def baked(s):
        if s._b is None:
            by={}
            for b,m,i in s.parts: by.setdefault(b,[]).append((m,i))
            s._b={b:(np.concatenate([m.V for m,_ in l]),np.concatenate([m.N for m,_ in l]),
                     np.concatenate([m.F+o for (m,_),o in zip(l,np.cumsum([0]+[len(m.V) for m,_ in l[:-1]]))]),
                     np.concatenate([np.full(len(m.F),i,np.uint16) for m,i in l])) for b,l in by.items()}
        return s._b

def view(yaw,elev=None):
    e=radians(ELEV if elev is None else elev); c,s=cos(e),sin(e); Rv=np.array([[1,0,0],[0,c,-s],[0,s,c]]); return Rv@ry(yaw)

def project(p,yaw):
    """모형 좌표 → 도트 좌표(칸 안의 x,y)"""
    q=view(yaw)@np.array(p,float); return AX+q[0], AY-q[1], q[2]

HEAD_ELEV=13.0   # 머리는 덜 내려다본다(얼굴이 보이게 하는 도트 게임의 속임수)
TILT={'head':HEAD_ELEV,'hmark':HEAD_ELEV}
def snaps(frames,Rv,zoom=1.):
    """큰 덩어리(머리, 몸통, 발)를 도트 칸에 맞춰 놓아 장면마다 모양이 흔들리지 않게 한다."""
    def d(b,q=1.):
        p=Rv@frames[b][1]*zoom; return (round(p[0]*q)/q-p[0],round(p[1]*q)/q-p[1])
    o={'*':d('chest')}; o['head']=o['hmark']=d('head')
    for k in ('ftl','ftr'):
        if k in frames: o[k]=d(k)
    return o
def shoot(model,frames,yaw,S=S,cell=CELL,ax=AX,ay=AY,elev=None,snap=None,light=LIGHT,zoom=1.,LW=256,lbias=1.3,helev=None):
    """frames: 뼈 이름 → (R,P). 돌려주는 값: 도트 단위 표면 번호, 법선, 깊이, 그늘, 채움."""
    Rv=view(yaw,elev); B=model.baked(); VV=[];NN=[];FF=[];SS=[];k=0
    if snap is None: snap=snaps(frames,Rv,zoom)
    HV=view(yaw,HEAD_ELEV if helev is None else helev); own=lambda b: b in TILT and (elev is None or helev is not None)
    for b,(V,N,F,sid) in B.items():
        fr=frames.get(b)
        if fr is None: continue
        R=(HV if own(b) else Rv)@fr[0]; P=Rv@fr[1]; v=(V@R.T+P)*zoom; n=N@R.T
        o=snap.get(b,snap['*']); v=v+np.array([o[0],o[1],0])
        VV.append(v);NN.append(n);FF.append(F+k);SS.append(sid);k+=len(V)
    V=np.concatenate(VV);N=np.concatenate(NN);F=np.ascontiguousarray(np.concatenate(FF),np.int32);sid=np.ascontiguousarray(np.concatenate(SS),np.uint16)
    W=cell*S; scr=np.ascontiguousarray(np.stack([(ax+V[:,0])*S,(ay-V[:,1])*S,V[:,2]],1),np.float32)
    # 빛에서 본 깊이(드리운 그늘)
    l=light; lx=nrm(np.cross([0,1,0],l)); ly=np.cross(l,lx); q=2.2*LW/256; U=V/zoom
    lc=np.stack([U@lx*q+LW/2,LW*.75-U@ly*q,U@l],1).astype(np.float32)
    LZ=np.full(LW*LW,-1e9,np.float32); Id=np.zeros(LW*LW,np.uint16)
    L.raster(LW,LW,np.ascontiguousarray(lc),None,len(F),F,sid,LZ,None,Id)
    A=np.ascontiguousarray(np.concatenate([N,lc],1),np.float32); Z=np.full(W*W,-1e9,np.float32); AB=np.zeros(W*W*6,np.float32); I=np.zeros(W*W,np.uint16)
    L.raster(W,W,scr,A.ctypes.data,len(F),F,sid,Z,AB.ctypes.data,I)
    ns=len(model.surfs); wgt=np.array([1]+[s.w for s in model.surfs[1:]],np.float32); cov=np.array([9]+[s.cov for s in model.surfs[1:]],np.float32)
    n=cell*cell; oi=np.zeros(n,np.uint16);on=np.zeros(n*3,np.float32);oz=np.full(n,-1e9,np.float32);osh=np.zeros(n,np.float32);oc=np.zeros(n,np.float32)
    L.reduce(S,cell,cell,I,Z,AB,LZ,LW,LW,lbias,wgt,cov,ns,oi,on,oz,osh,oc)
    hv=HV if own('head') else Rv; hp=Rv@frames['head'][1] if 'head' in frames else np.zeros(3); ho=snap.get('head',(0,0)); base=frames['head'][1] if 'head' in frames else 0
    def proj(p,vec=False):
        """머리 위의 한 점 → 도트 좌표"""
        if vec: q=hv@p*zoom; return np.array([q[0],-q[1],q[2]])
        q=(hp+hv@(p-base))*zoom; return np.array([ax+q[0]+ho[0],ay-q[1]-ho[1],q[2]])
    def local(b,x,y,z):
        """도트 (x,y) 와 깊이 z → 뼈 b 의 좌표"""
        R,P=frames[b]; o=snap.get(b,snap['*']); Q=HV if own(b) else Rv; v=np.stack([x+.5-ax-o[0],ay-(y+.5)-o[1],z],-1)/zoom-Rv@P; return v@Q@R
    return dict(local=local,proj=proj,id=oi.reshape(cell,cell),n=on.reshape(cell,cell,3),z=oz.reshape(cell,cell),sh=osh.reshape(cell,cell),cov=oc.reshape(cell,cell),I=I.reshape(W,W),AB=AB.reshape(W,W,6))
