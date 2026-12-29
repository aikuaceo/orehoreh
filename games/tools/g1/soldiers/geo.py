"""병사 조립용 기본 도형. 단위는 '도트 한 칸'에 가깝게 잡는다. 도형은 (V 꼭짓점, N 법선, F 삼각형)."""
import numpy as np
from math import *

def rx(a): c,s=cos(radians(a)),sin(radians(a)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=cos(radians(a)),sin(radians(a)); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=cos(radians(a)),sin(radians(a)); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def nrm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)

FINE=1      # 큰 상반신을 그릴 때는 도형을 더 잘게 나눈다
class M:
    def __init__(s,V,N,F): s.V=np.asarray(V,float); s.N=np.asarray(N,float); s.F=np.asarray(F,int).reshape(-1,3)
    def move(s,x=0,y=0,z=0): return M(s.V+np.array([x,y,z],float),s.N,s.F)
    def rot(s,R): return M(s.V@R.T,s.N@R.T,s.F)
    def rx(s,a): return s.rot(rx(a))
    def ry(s,a): return s.rot(ry(a))
    def rz(s,a): return s.rot(rz(a))
    def scale(s,x=1,y=None,z=None):
        if y is None: y=x
        if z is None: z=x
        k=np.array([x,y,z],float); F=s.F if x*y*z>0 else s.F[:,::-1]
        return M(s.V*k,nrm(s.N/k),F)
    def bend(s,f):
        """꼭짓점을 함수 f(V)->V 로 휘고 법선을 다시 구한다."""
        V=f(s.V.copy()); return M(V,vnorm(V,s.F),s.F)
    def __add__(s,o): return join([s,o])

def join(L):
    V=[];N=[];F=[];k=0
    for m in L: V.append(m.V);N.append(m.N);F.append(m.F+k);k+=len(m.V)
    return M(np.concatenate(V),np.concatenate(N),np.concatenate(F))

def vnorm(V,F):
    """같은 자리의 꼭짓점을 묶어 매끈한 법선을 구한다."""
    key=np.round(V*200).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); A=np.zeros((inv.max()+1,3))
    for j in range(3): np.add.at(A,inv[F[:,j]],fn)
    return nrm(A[inv])

def grid(nu,nv,wrap=False):
    F=[]; 
    for j in range(nv-1):
        for i in range(nu-1):
            a=j*nu+i; F+=[[a,a+1,a+nu],[a+1,a+nu+1,a+nu]]
    return np.array(F)

def ell(a,b,c,e1=1.,e2=1.,nu=28,nv=17,v0=-90,v1=90,u0=0,u1=360):
    """초타원체. a,b,c = 가로(x) 높이(y) 앞뒤(z) 반지름. e<1 이면 네모에 가까워진다. u 는 +z 에서 +x 로 돈다."""
    nu,nv=(nu-1)*FINE+1,(nv-1)*FINE+1; f=lambda w,m: np.sign(w)*np.abs(w)**m
    v=np.radians(np.linspace(v0,v1,nv)); u=np.radians(np.linspace(u0,u1,nu)); U,Vv=np.meshgrid(u,v)
    cv,sv,cu,su=np.cos(Vv),np.sin(Vv),np.cos(U),np.sin(U)
    P=np.stack([a*f(cv,e1)*f(su,e2),b*f(sv,e1),c*f(cv,e1)*f(cu,e2)],-1).reshape(-1,3)
    N=np.stack([f(cv,2-e1)*f(su,2-e2)/a,f(sv,2-e1)/b,f(cv,2-e1)*f(cu,2-e2)/c],-1).reshape(-1,3)
    F=grid(nu,nv); return M(P,nrm(N),F)

def smooth_prof(P,k=4):
    """옆모습 꺾은선을 부드러운 곡선으로(점은 그대로 지난다)"""
    Q=[]; n=len(P)
    for i in range(n-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,n-1)]
        for t in np.arange(k)/k: Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    Q.append(P[-1]); Q=np.array(Q); Q[:,0]=np.maximum(Q[:,0],0); return Q

def lathe(prof,nu=30,sx=1.,sz=1.,u0=0,u1=360,crease=False):
    """옆모습 prof=[(반지름,높이),…](위→아래 또는 아래→위)을 y 축으로 돌린다."""
    P=np.array(prof,float); nu=(nu-1)*FINE+1; P=smooth_prof(P) if FINE>1 and len(P)>3 else P; n=len(P); u=np.radians(np.linspace(u0,u1,nu))
    d=np.zeros_like(P); d[1:-1]=P[2:]-P[:-2]; d[0]=P[1]-P[0]; d[-1]=P[-1]-P[-2]
    nn=np.stack([d[:,1],-d[:,0]],-1)
    if nn[:,0].sum()<0: nn=-nn
    if np.allclose(P[0,0],0): nn[0]=[0,np.sign(P[0,1]-P[-1,1]) or 1]
    if np.allclose(P[-1,0],0): nn[-1]=[0,np.sign(P[-1,1]-P[0,1]) or 1]
    V=[];N=[]
    for (r,y),(a,b) in zip(P,nn):
        V.append(np.stack([r*np.sin(u)*sx,np.full_like(u,y),r*np.cos(u)*sz],-1)); N.append(np.stack([a*np.sin(u)/sx,np.full_like(u,b),a*np.cos(u)/sz],-1))
    return M(np.concatenate(V),nrm(np.concatenate(N)),grid(nu,n))

def disc(r,y=0,sx=1,sz=1,up=1,nu=24):
    nu=(nu-1)*FINE+1
    u=np.linspace(0,2*pi,nu); V=np.concatenate([[[0,y,0]],np.stack([r*sx*np.sin(u),np.full(nu,y),r*sz*np.cos(u)],-1)])
    return M(V,np.tile([0,up,0],(nu+1,1)),[[0,i+1,i+2] for i in range(nu-1)])

def cap(p0,p1,r0,r1=None,nu=14,nr=5,sq=1.):
    """양 끝이 둥근 원뿔대(팔다리). sq: 단면의 앞뒤 눌림."""
    r1=r0 if r1 is None else r1; p0=np.array(p0,float);p1=np.array(p1,float); L=np.linalg.norm(p1-p0); 
    pr=[]
    for a in np.linspace(-90,0,nr): pr.append((r0*cos(radians(a)),r0*sin(radians(a))))
    for a in np.linspace(0,90,nr): pr.append((r1*cos(radians(a)),L+r1*sin(radians(a))))
    m=lathe(pr,nu,1,sq)
    # y 축 → p1-p0
    y=(p1-p0)/(L+1e-9); h=np.array([0,0,1.]) if abs(y[2])<.9 else np.array([1.,0,0]); x=nrm(np.cross(y,h)); z=np.cross(x,y)
    R=np.stack([x,y,z],1); m=m.rot(R); m.V+=p0; return m

def box(w,h,d,cx=0,cy=0,cz=0):
    V=[];N=[];F=[]
    for ax in range(3):
        for s in (-1,1):
            n=np.zeros(3);n[ax]=s; a=(ax+1)%3;b=(ax+2)%3; k=len(V)
            for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
                p=np.zeros(3);p[ax]=s;p[a]=i;p[b]=j; V.append(p*np.array([w,h,d])/2);N.append(n)
            F+=[[k,k+1,k+2],[k,k+2,k+3]]
    m=M(V,N,F); return m.move(cx,cy,cz)

def rbox(w,h,d,e=.35,cx=0,cy=0,cz=0,nu=24,nv=13): return ell(w/2,h/2,d/2,e,e,nu,nv).move(cx,cy,cz)

def earclip(P):
    P=[tuple(map(float,p)) for p in P]; n=len(P); idx=list(range(n))
    ar=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))
    if ar<0: idx.reverse()
    T=[]; cr=lambda a,b,c:(P[b][0]-P[a][0])*(P[c][1]-P[a][1])-(P[b][1]-P[a][1])*(P[c][0]-P[a][0]); g=0
    while len(idx)>3 and g<2000:
        g+=1
        for i in range(len(idx)):
            a,b,c=idx[i-1],idx[i],idx[(i+1)%len(idx)]
            if cr(a,b,c)<=1e-9: continue
            if any(cr(a,b,p)>=-1e-9 and cr(b,c,p)>=-1e-9 and cr(c,a,p)>=-1e-9 for p in idx if p not in (a,b,c)): continue
            T.append((a,b,c)); idx.pop(i); break
        else: idx.pop(0)
    if len(idx)==3: T.append(tuple(idx))
    return T

def extr(poly,th,soft=.25):
    """옆모습 다각형 poly=[(앞뒤 z, 높이 y)…] 를 좌우 두께 th 로 민다(총·삽 같은 납작한 물건)."""
    P=np.array(poly,float); n=len(P); T=np.array(earclip(P)); c=P.mean(0); V=[];N=[];F=[]
    for s in (-1,1):
        k=len(V)
        for z,y in P:
            V.append((s*th/2,y,z)); N.append(nrm([s,(y-c[1])*soft/3,0]))
        F+=[(k+a,k+b,k+d) for a,b,d in T]
    ar=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)); sg=1 if ar>0 else -1
    for i in range(n):
        a,b=P[i],P[(i+1)%n]; d=b-a; nn=nrm([0,-d[0]*sg,d[1]*sg]); k=len(V)
        for s in (-1,1):
            for q in (a,b): V.append((s*th/2,q[1],q[0])); N.append(nrm(nn+np.array([s*soft,0,0])))
        F+=[(k,k+1,k+2),(k+1,k+3,k+2)]
    return M(V,N,F)

def rod(p0,p1,r,nu=10): return cap(p0,p1,r,r,nu,3)

def band(pts,w,th,ups):
    """끈: 점 pts 를 따라가는 너비 w, 두께 th 의 납작한 띠. ups 는 띠가 바라보는 바깥 방향."""
    P=np.array(pts,float); U=nrm(np.array(ups,float)); n=len(P); T=np.zeros_like(P); T[1:-1]=P[2:]-P[:-2];T[0]=P[1]-P[0];T[-1]=P[-1]-P[-2]; T=nrm(T)
    S=nrm(np.cross(T,U)); V=[];N=[];F=[]
    for i in range(n):
        o=P[i]+U[i]*th; V+=[o-S[i]*w/2,o+S[i]*w/2,P[i]-S[i]*w/2,P[i]+S[i]*w/2]; N+=[U[i]-S[i]*.5,U[i]+S[i]*.5,-S[i],S[i]]
    for i in range(n-1):
        a=i*4;b=a+4; F+=[(a,a+1,b),(a+1,b+1,b),(a,b,a+2),(b,b+2,a+2),(a+1,a+3,b+1),(b+1,a+3,b+3)]
    return M(V,nrm(N),F)

# ---------- 거리장 → 표면(큰 얼굴을 빚을 때) ----------
def nets(f,lo,hi,h):
    """거리장 f(P)->값(안쪽 음수)을 h 간격 격자로 재어 매끈한 표면을 만든다(표면 그물)."""
    lo=np.array(lo,float); hi=np.array(hi,float); n=np.ceil((hi-lo)/h).astype(int)+1; ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]; X=np.stack(np.meshgrid(*ax,indexing='ij'),-1); F=f(X.reshape(-1,3)).reshape(n)
    neg=F<0; c=n-1; S=np.zeros((*c,3)); K=np.zeros(c)
    for a in range(3):
        b,d=(a+1)%3,(a+2)%3; sl=[slice(None)]*3; s0=list(sl); s1=list(sl); s0[a]=slice(0,-1); s1[a]=slice(1,None); f0,f1=F[tuple(s0)],F[tuple(s1)]; cr=(f0<0)!=(f1<0); t=np.where(cr,f0/np.where(cr,f0-f1,1),0); P=X[tuple(s0)].copy(); P[...,a]+=t*h
        for i in (0,1):
            for j in (0,1):
                q=[slice(None)]*3; q[b]=slice(i,n[b]-1+i); q[d]=slice(j,n[d]-1+j); m=cr[tuple(q)]; S+=np.where(m[...,None],P[tuple(q)],0); K+=m
    act=K>0; idx=-np.ones(c,int); idx[act]=np.arange(act.sum()); V=S[act]/K[act][:,None]; Q=[]
    for a in range(3):
        b,d=(a+1)%3,(a+2)%3; s0=[slice(None)]*3; s1=list(s0); s0[a]=slice(0,-1); s1[a]=slice(1,None); n0,n1=neg[tuple(s0)],neg[tuple(s1)]; m=n0!=n1; e=np.argwhere(m); e=e[(e[:,b]>0)&(e[:,d]>0)&(e[:,b]<n[b]-1)&(e[:,d]<n[d]-1)]
        def I(db,dd): q=e.copy(); q[:,b]-=db; q[:,d]-=dd; return idx[q[:,0],q[:,1],q[:,2]]
        A,B,C_,D=I(1,1),I(0,1),I(0,0),I(1,0); fl=n0[e[:,0],e[:,1],e[:,2]]; q=np.where(fl[:,None],np.stack([A,B,C_,D],1),np.stack([A,D,C_,B],1)); Q.append(q)
    Q=np.concatenate(Q); T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); e=h*.5; N=np.stack([f(V+np.eye(3)[i]*e)-f(V-np.eye(3)[i]*e) for i in range(3)],1); return M(V,nrm(N),T)
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def sd_ell(P,c,r):
    q=(P-np.array(c,float))/np.array(r,float); k0=np.linalg.norm(q,axis=-1); k1=np.linalg.norm(q/np.array(r,float),axis=-1); return k0*(k0-1)/(k1+1e-9)
def sd_cap(P,a,b,r0,r1=None):
    a=np.array(a,float); b=np.array(b,float); r1=r0 if r1 is None else r1; d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-t[:,None]*d,axis=-1)-(r0+(r1-r0)*t)
