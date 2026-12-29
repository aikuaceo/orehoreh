# 작은 모형 도구: 점·면을 모아 재질 칸, 물들임 색, 조립 순서, 표시(창불·펄럭임…)를 함께 적는다. 좌표는 three.js 와 같다(x 오른쪽, y 위, z 앞).
import math,numpy as np
LAY={n:i for i,n in enumerate(['thatch','slate','clay','white','wood','newwood','stone','dirt','cloth','tin','door','char','rubble','leaf','plain','sign','giwa','cobble','bark','burnt'])}
REP=dict(thatch=2.2,slate=3.0,clay=2.4,white=3.0,wood=1.5,newwood=1.5,stone=2.2,dirt=3.0,cloth=1.4,tin=1.7,door=1,char=1.3,rubble=2.0,leaf=1,plain=2.0,sign=1,giwa=2.4,cobble=2.2,bark=1.6,burnt=2.5)
N_,WIN,SWAY,LEAF,FIRE,LAMP,PAPER=0,1,2,3,4,5,6
def hx(s): return np.array([int(s[i:i+2],16) for i in (1,3,5)],float)/255
def rotY(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rotX(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rotZ(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
class Geo:
    def __init__(s,seed=1): s.V=[];s.N=[];s.U=[];s.C=[];s.M=[];s.F=[];s.n=0;s.R=np.eye(3);s.O=np.zeros(3);s.stack=[];s.part=0.;s.lights=[];s.tint=np.ones(3);s.rng=np.random.default_rng(seed);s.hfn=None
    def push(s,x=0,y=0,z=0,ry=0,rx=0,rz=0,sc=1): s.stack.append((s.R,s.O)); s.O=s.O+s.R@np.array([x,y,z],float); s.R=s.R@rotY(ry)@rotX(rx)@rotZ(rz)*sc; return s
    def pop(s): s.R,s.O=s.stack.pop()
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    def tris(s): return sum(len(f) for f in s.F)
    def verts(s): return s.n
    def add(s,V,F,mat,tint=None,uv=None,smooth=False,flag=0,part=None,rep=None,jit=.05,nrm=None):
        V=np.asarray(V,float); k=rep or REP[mat]; t=np.asarray(tint if tint is not None else [1,1,1],float)*s.tint*(1+s.rng.uniform(-jit,jit)); uv=None if uv is None else np.asarray(uv,float)
        if smooth or nrm is not None:
            T=[]
            for f in F: T+=[f] if len(f)==3 else [(f[0],f[1],f[2]),(f[0],f[2],f[3])]
            T=np.array(T,int); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); ok=np.linalg.norm(fn,axis=1)>1e-9; T=T[ok]; fn=fn[ok]
            if nrm is not None:
                nn=np.broadcast_to(np.asarray(nrm,float),V.shape).copy(); 
                if smooth!='keep': fl=(fn*nn[T].sum(1)).sum(1)<0; T[fl]=T[fl][:,::-1]
            else: nn=np.zeros_like(V); [np.add.at(nn,T[:,i],fn) for i in range(3)]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
            P=V; TT=T
        else:  # 면마다 따로 선 법선(점은 면 안에서만 나눠 쓴다)
            P=[];nn=[];TT=[];ix=[]
            for f in F:
                q=V[list(f)]; n=np.cross(q[1]-q[0],q[2]-q[0]) if len(f)==3 else np.cross(q[2]-q[0],q[3]-q[1]); l=np.linalg.norm(n)
                if l<1e-9: continue
                o=len(ix); ix+=list(f); nn+=[n/l]*len(f); TT.append((o,o+1,o+2)); len(f)==4 and TT.append((o,o+2,o+3))
            P=V[ix]; nn=np.array(nn); TT=np.array(TT); uv=None if uv is None else uv[ix]; 
            if hasattr(t,'ndim') and t.ndim==2: t=t[ix]
        if uv is None: ax=np.abs(nn).argmax(1); uv=np.where((ax==0)[:,None],P[:,[2,1]],np.where((ax==1)[:,None],P[:,[0,2]],P[:,[0,1]]))/k
        W=P@s.R.T+s.O; nw=nn@s.R.T; nw/=np.linalg.norm(nw,axis=1,keepdims=True)+1e-12; c=np.broadcast_to(t,(len(P),3)) if t.ndim==1 else t; c0=uv.mean(0); uv=uv-np.round(c0) if mat not in('sign','door','plain','leaf') else uv
        if flag in (LAMP,WIN,PAPER,FIRE) and len(P)<80: cc=W.mean(0); nn_=nw.mean(0); s.lights.append((round(float(cc[0]),2),round(float(cc[1]),2),round(float(cc[2]),2),flag,round(float(nn_[0]),2),round(float(nn_[2]),2)))
        s.V.append(W); s.N.append(nw); s.U.append(uv); s.C.append(np.clip(c,0,2)); p=s.part if part is None else part
        s.M.append(np.column_stack([np.full(len(P),LAY[mat]),np.full(len(P),p),np.full(len(P),flag),np.full(len(P),s.rng.random())])); s.F.append(TT+s.n); s.n+=len(P)
    # ── 기본꼴 ──
    def box(s,c,sz,mat,tint=None,rot=0,b=.02,sub=(1,1,1),top=None,rep=None,**k):  # 모서리를 깎은 상자. 깎은 면은 옆 면의 점을 나눠 쓴다(점 24개)
        hf=np.array(sz,float)/2; c=np.array(c,float); b=min(b,*(hf*.9)); R=rot if hasattr(rot,'shape') else rotY(rot); V=[];N=[];U=[];F=[];I={}; rp=rep or REP[mat]; L=int(np.argmax(sz)); off=s.rng.random(2)*3; grain=mat in('wood','newwood','char','bark','tin')
        for ax in range(3):
            u,v=(ax+1)%3,(ax+2)%3; nu,nv=sub[u],sub[v]
            if L!=ax and grain: v_=L; u_=u if v==L else v
            elif ax==1: u_,v_=0,2
            else: u_,v_=(2 if ax==0 else 0),1
            for sg in (-1,1):
                g=np.empty((nv+1,nu+1),int); I[ax,sg]=g
                for j in range(nv+1):
                    for i in range(nu+1):
                        p=np.zeros(3); p[ax]=sg*hf[ax]; p[u]=(-1+2*i/nu)*(hf[u]-b); p[v]=(-1+2*j/nv)*(hf[v]-b); n=np.zeros(3); n[ax]=sg; g[j,i]=len(V); V.append(p); N.append(n); U.append((p[u_]/rp+off[0],p[v_]/rp+off[1]))
                F+=[(g[j,i],g[j,i+1],g[j+1,i+1],g[j+1,i]) for j in range(nv) for i in range(nu)]
        if b>0:
            for a in range(3):
                u,v=(a+1)%3,(a+2)%3
                for su in (-1,1):
                    for sv in (-1,1): p1=I[u,su][:,-1 if sv>0 else 0]; p2=I[v,sv][-1 if su>0 else 0,:]; F+=[(p1[t],p1[t+1],p2[t+1],p2[t]) for t in range(sub[a])]
            e=lambda sg:-1 if sg>0 else 0
            for sx in (-1,1):
                for sy in (-1,1):
                    for sz_ in (-1,1): F.append((I[0,sx][e(sz_),e(sy)],I[1,sy][e(sx),e(sz_)],I[2,sz_][e(sy),e(sx)]))
        V=np.array(V)
        if top is not None: k_=(V[:,1]+hf[1])/(2*hf[1]); V[:,0]*=1+(top[0]-1)*k_; V[:,2]*=1+(top[1]-1)*k_
        s.add(V@R.T+c,F,mat,tint,uv=np.array(U),nrm=np.array(N)@R.T,**k)
    def beam(s,p0,p1,w,h,mat,tint=None,b=.015,**k):
        p0,p1=np.array(p0,float),np.array(p1,float); d=p1-p0; L=np.linalg.norm(d); d/=L; up=np.array([0,1,0.]) if abs(d[1])<.95 else np.array([1,0,0.]); x=np.cross(up,d); x/=np.linalg.norm(x); y=np.cross(d,x); s.box((p0+p1)/2,(w,h,L),mat,tint,rot=np.column_stack([x,y,d]),b=b,**k)
    def cyl(s,p0,p1,r0,r1,mat,tint=None,seg=8,cap=True,rows=1,smooth=True,bump=0,**k):
        p0,p1=np.array(p0,float),np.array(p1,float); d=p1-p0; L=np.linalg.norm(d); d/=L; up=np.array([0,1,0.]) if abs(d[1])<.95 else np.array([1,0,0.]); x=np.cross(up,d); x/=np.linalg.norm(x); y=np.cross(d,x); rp=REP[mat]; V=[];U=[];F=[]; tw=max(1,round(2*math.pi*max(r0,r1)/rp))
        for j in range(rows+1):
            t=j/rows; r=r0+(r1-r0)*t
            for i in range(seg+1):
                a=2*math.pi*i/seg; rr=r*(1+(bump*math.sin(a*3+j*1.7) if bump else 0)); V.append(p0+d*L*t+(x*math.cos(a)+y*math.sin(a))*rr); U.append((tw*i/seg,L*t/rp))
        for j in range(rows):
            for i in range(seg): a=j*(seg+1)+i; F.append((a,a+1,a+seg+2,a+seg+1))
        s.add(V,F,mat,tint,uv=U,smooth=smooth,**k)
        if cap:
            for (p,r,sg) in ((p0,r0,-1),(p1,r1,1)):
                if r<.004: continue
                V=[p]+[p+(x*math.cos(2*math.pi*i/seg)+y*math.sin(2*math.pi*i/seg))*r for i in range(seg)]; s.add(V,[(0,1+i,1+(i+1)%seg) for i in range(seg)],mat,tint,nrm=d*sg,**k)
    def lathe(s,prof,mat,tint=None,seg=12,c=(0,0,0),smooth=True,**k):  # prof: [(r,y)…] 아래→위
        V=[];F=[];U=[]; m=len(prof)
        for j,(r,y) in enumerate(prof):
            for i in range(seg+1): a=2*math.pi*i/seg; V.append((c[0]+math.cos(a)*r,c[1]+y,c[2]-math.sin(a)*r)); U.append((i/seg*2,y/REP[mat]))
        for j in range(m-1):
            for i in range(seg): a=j*(seg+1)+i; F.append((a,a+1,a+seg+2,a+seg+1))
        s.add(V,F,mat,tint,uv=U,smooth=smooth,**k)
    def grid(s,fn,nu,nv,mat,tint=None,uvs=(1,1),flip=False,smooth=True,uvfn=None,**k):
        V=[];U=[];F=[]
        for j in range(nv+1):
            for i in range(nu+1): u,v=i/nu,j/nv; V.append(fn(u,v)); U.append(uvfn(u,v) if uvfn else (u*uvs[0],v*uvs[1]))
        for j in range(nv):
            for i in range(nu): a=j*(nu+1)+i; q=(a,a+1,a+nu+2,a+nu+1); F.append(q[::-1] if flip else q)
        s.add(V,F,mat,tint,uv=U,smooth=smooth,**k)
    def tube(s,pts,r,mat,tint=None,seg=4,**k):
        pts=np.array(pts,float); n=len(pts); V=[];U=[];F=[]; L=0
        for j in range(n):
            d=pts[min(j+1,n-1)]-pts[max(j-1,0)]; d/=np.linalg.norm(d)+1e-9; up=np.array([0,1,0.]) if abs(d[1])<.9 else np.array([1,0,0.]); x=np.cross(up,d); x/=np.linalg.norm(x)+1e-9; y=np.cross(d,x); L+=np.linalg.norm(pts[j]-pts[j-1]) if j else 0; rr=r[j] if hasattr(r,'__len__') else r
            for i in range(seg+1): a=2*math.pi*i/seg; V.append(pts[j]+(x*math.cos(a)+y*math.sin(a))*rr); U.append((i/seg*.5,L/REP[mat]))
        for j in range(n-1):
            for i in range(seg): a=j*(seg+1)+i; F.append((a,a+1,a+seg+2,a+seg+1))
        s.add(V,F,mat,tint,uv=U,smooth=True,**k)
    _ico=None
    def ico(s,lv):
        if Geo._ico is None: Geo._ico={}
        if lv not in Geo._ico:
            t=(1+5**.5)/2; V=[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]; F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]; V=[np.array(v)/np.linalg.norm(v) for v in V]
            for _ in range(lv):
                c={};G_=[]
                def mid(a,b):
                    q=(min(a,b),max(a,b))
                    if q not in c: m=(V[a]+V[b])/2; V.append(m/np.linalg.norm(m)); c[q]=len(V)-1
                    return c[q]
                for (a,b,d) in F: x,y,z=mid(a,b),mid(b,d),mid(d,a); G_+=[(a,x,z),(b,y,x),(d,z,y),(x,y,z)]
                F=G_
            Geo._ico[lv]=(np.array(V),F)
        return Geo._ico[lv]
    def rock(s,c,r,mat='stone',tint=None,lv=None,sq=(1,.7,1),rough=.22,smooth=True,**k):
        lv=(1 if r>.27 else 0) if lv is None else lv; V,F=s.ico(lv); d=1+s.rng.uniform(-rough,rough,len(V)); R=rotY(s.rng.uniform(0,6.28))@rotX(s.rng.uniform(-.5,.5)); P=(V*d[:,None]*r)@R.T*np.array(sq)+np.array(c); s.add(P,F,mat,tint,smooth=smooth,uv=np.column_stack([V[:,0]+V[:,1]*.5,V[:,2]+V[:,1]*.5])*r/REP[mat]*1.6+s.rng.random(2),jit=.13,**k)
    def ball(s,c,r,mat='plain',tint=None,lv=1,sq=(1,1,1),**k): V,F=s.ico(lv); s.add(V*r*np.array(sq)+np.array(c),F,mat,tint,smooth=True,**k)
    def quad(s,a,b,c,d,mat,tint=None,uv=((0,0),(1,0),(1,1),(0,1)),two=False,**k):  # two: 양면
        s.add([a,b,c,d],[(0,1,2,3)],mat,tint,uv=np.array(uv,float),**k)
    def pack(s):
        V=np.vstack(s.V);N=np.vstack(s.N);U=np.vstack(s.U);C=np.vstack(s.C);M=np.vstack(s.M);F=np.vstack(s.F); return dict(V=V,N=N,U=U,C=C,M=M,F=F)
