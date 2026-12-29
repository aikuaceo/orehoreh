# 연기 기둥 한 토막(위아래로 이어지는 무늬)을 부피 그대로 계산해 빛 다섯 방향으로 굽는다. 결과: smoke_l(R=오른쪽 빛 G=왼쪽 빛 B=위 빛), smoke_a(R=불투명도 G=앞 빛 B=뒤에서 비치는 빛)
import numpy as np, sys, time
from scipy.spatial import cKDTree
from scipy.ndimage import zoom, gaussian_filter
from PIL import Image
OUT=sys.argv[1]; seed=int(sys.argv[2]) if len(sys.argv)>2 else 3; T0=time.time(); rg=np.random.default_rng(seed)
NX,NY,NZ=168,360,136; WX,WY,WZ=2.75,6.0,2.5; dx=WX/NX; dy=WY/NY; dz=WZ/NZ  # 가로 ±1.375, 높이 6(되풀이), 깊이 ±1.25
x=((np.arange(NX)+.5)/NX-.5)*WX; y=(np.arange(NY)+.5)*dy; z=((np.arange(NZ)+.5)/NZ-.5)*WZ
def sph(n): v=rg.normal(size=(n,3)); return v/np.linalg.norm(v,axis=1,keepdims=True)
# 뭉게뭉게: 큰 덩이 위에 중간 덩이, 그 위에 작은 덩이
n0=13; c0=np.stack([np.clip(rg.normal(0,.17,n0),-.28,.28),(np.arange(n0)+rg.uniform(-.3,.3,n0))*WY/n0,rg.normal(0,.12,n0)],1); r0=rg.uniform(.42,.62,n0)
def sprout(c,r,k,lo,hi,out=.86):
    C=np.repeat(c,k,0); Rr=np.repeat(r,k); d=sph(len(C)); d[:,1]=d[:,1]*.85+.12; d/=np.linalg.norm(d,axis=1,keepdims=True); rr=Rr*rg.uniform(lo,hi,len(C)); return C+d*(Rr*out)[:,None],rr
c1,r1=sprout(c0,r0,34,.30,.52); c2,r2=sprout(c1,r1,13,.28,.56); c3,r3=sprout(c2,r2,7,.28,.52)
def nz(f,s):  # 위아래로 이어지는 부드러운 잡음
    nx,ny,nzz=max(4,int(WX*f)+3),max(4,int(round(WY*f))),max(4,int(WZ*f)+3); a=np.random.default_rng(s).normal(size=(nx,ny,nzz)).astype(np.float32); a=np.concatenate([a[:,-4:],a,a[:,:4]],1); fx,fy,fz=(nx-3)/NX,ny/NY,(nzz-3)/NZ
    from scipy.ndimage import map_coordinates; from scipy.interpolate import make_interp_spline
    def ax(a,axis,n,f0,o): q=(np.arange(n)*f0+o); i=np.floor(q).astype(int); t=(q-i).astype(np.float32); sh=[1,1,1]; sh[axis]=n; t=t.reshape(sh); g=lambda k:np.take(a,np.clip(i+k,0,a.shape[axis]-1),axis); w0=(1-t)**3/6; w1=(3*t**3-6*t*t+4)/6; w2=(-3*t**3+3*t*t+3*t+1)/6; w3=t**3/6; return g(-1)*w0+g(0)*w1+g(1)*w2+g(2)*w3
    b=ax(ax(ax(a,1,NY,fy,4),0,NX,fx,1),2,NZ,fz,1); return b/b.std()*.75
def fit(b): return b
X,Y,Z=np.meshgrid(x,y,z,indexing='ij'); W=[fit(nz(1.7,20+i))*.105+fit(nz(4.5,30+i))*.048+fit(nz(11,40+i))*.020 for i in range(3)]; P=np.stack([(X+W[0]).ravel(),(Y+W[1]).ravel(),(Z+W[2]).ravel()],1).astype(np.float32); sd=np.full(len(P),9.,np.float32)
for c,r in ((c0,r0),(c1,r1),(c2,r2),(c3,r3)):
    c=c.copy(); c[:,1]%=WY; cc=np.concatenate([c,c+[0,WY,0],c-[0,WY,0]]); rr=np.concatenate([r,r,r]); q=(cc[:,1]>-1)&(cc[:,1]<WY+1); cc=cc[q]; rr=rr[q]; t=cKDTree(cc); d,i=t.query(P,k=3,workers=2); s=(d-rr[i]).min(1); sd=np.minimum(sd,s.astype(np.float32)); print('겹',len(c),round(time.time()-T0,1),flush=True)
sd=sd.reshape(NX,NY,NZ)
nn=fit(nz(3,1))*.5+fit(nz(7,2))*.3+fit(nz(15,3))*.2; sd=sd+nn*.05+fit(nz(26,4))*.012; edge=.045+.16*np.clip(fit(nz(1.8,5))*.55+.35,0,1)**1.3
rho=np.clip((-sd+edge*.5)/edge,0,1); rho=rho*rho*(3-2*rho); rho*=np.clip(.75+nn*.35,.25,1.3); rho*=np.clip((1.36-np.abs(X))/.12,0,1)*np.clip((1.24-np.abs(Z))/.12,0,1); K=11.; print('밀도',round(time.time()-T0,1),flush=True)
def lit(t): return .70*np.exp(-t*K*.62)+.30*np.exp(-t*K*.15)
def roll2(a,sy,sz):  # a[y,z] 를 조금씩 밀기(높이는 이어짐)
    k=int(np.floor(sy)); f=sy-k; a=np.roll(a,-k,0)*(1-f)+np.roll(a,-k-1,0)*f; k=int(np.floor(sz)); f=sz-k; b=np.zeros_like(a); 
    def sh(k):
        o=np.zeros_like(a); 
        if k==0: return a
        if k>0: o[:,:-k]=a[:,k:]
        else: o[:,-k:]=a[:,:k]
        return o
    return sh(k)*(1-f)+sh(k+1)*f
def side(sg,up,fr):
    L=np.empty_like(rho); t=np.zeros((NY,NZ),np.float32); ln=np.sqrt(1+up*up+fr*fr); R=range(NX-1,-1,-1) if sg>0 else range(NX)
    for i in R: L[i]=lit(t+rho[i]*dx*ln*.5); t=roll2(t+rho[i]*dx*ln,up*dx/dy,fr*dx/dz)
    return L
def above(fr):
    L=np.empty_like(rho); t=np.zeros((NX,NZ),np.float32); ln=np.sqrt(1+fr*fr)
    for q in range(2):
        for j in range(NY-1,-1,-1):
            L[:,j]=lit(t+rho[:,j]*dy*ln*.5); t=(t+rho[:,j]*dy*ln)*.988; s=fr*dy/dz; k=int(s); f=s-k; o=np.zeros_like(t); o[:,:NZ-k]=t[:,k:]; o2=np.zeros_like(t); o2[:,:NZ-k-1]=t[:,k+1:]; t=o*(1-f)+o2*f
    return L
LR=side(1,.55,.45); LL=side(-1,.55,.45); LU=above(.55); cz=np.cumsum(rho,2)*dz; tot=cz[:,:,-1:]; LF=lit(tot-cz+rho*dz*.5); LB=lit(cz-rho*dz*.5); print('빛',round(time.time()-T0,1),flush=True)  # 보는 쪽 = +Z
Tv=np.exp(-(tot-cz)*K); a=1-np.exp(-rho*dz*K); w=Tv*a; A=w.sum(2); D=np.maximum(A,1e-4); im=lambda L:((w*L).sum(2)/D)
ch=[im(LR),im(LL),im(LU),A,im(LF),im(LB)]; ch=[np.flipud(c.T) for c in ch]  # 그림 위 = 높은 쪽
def fill(c,m):  # 빈 곳은 둘레 색으로 채워 가장자리가 검어지지 않게
    g=gaussian_filter(c*m,6,mode=('wrap','nearest'))/np.maximum(gaussian_filter(m,6,mode=('wrap','nearest')),1e-3); return c*m+g*(1-m)
m=np.clip(ch[3]*3,0,1); ch=[c if i==3 else fill(c,m) for i,c in enumerate(ch)]
def up(c): 
    c=np.concatenate([c[-4:],c,c[:4]],0); s=512/NY; b=np.asarray(Image.fromarray(c.astype(np.float32)).resize((256,int(round(c.shape[0]*s))),Image.LANCZOS)); o=int(round(4*s)); return b[o:o+512]
ch=[np.clip(up(c),0,1) for c in ch]; print([ (round(float(c.min()),2),round(float(c.mean()),2),round(float(c.max()),2)) for c in ch])
st=lambda L:Image.fromarray((np.stack(L,2)*255+.5).astype(np.uint8)); G1=lambda c:np.sqrt(np.clip(c,0,1))  # 어두운 쪽 단계를 아끼려고 제곱근으로 담는다
A1=st([G1(ch[0]),G1(ch[1]),G1(ch[2])]); A2=st([ch[3],G1(ch[4]),G1(ch[5])]); A1.save(OUT+'_l.webp',quality=86,method=6); A2.save(OUT+'_a.webp',quality=90,method=6)
al=ch[3][...,None]; bg=np.array([.45,.5,.52]); sun=np.array([1.,.8,.6]); pv=[]
for wr,wl in ((.9,.05),(.05,.9),(.3,.3)): c=.10*(ch[2][...,None]*np.array([.9,1,1.1])*1.6+ch[4][...,None]*.6)+.42*(ch[0][...,None]*wr+ch[1][...,None]*wl)*sun; pv.append(np.clip(bg*(1-al)+c*al,0,1)**(1/2.2))
Image.fromarray((np.concatenate(pv+[np.repeat(al,3,2)],1)*255).astype(np.uint8)).save(OUT.replace('assets/env/fx','')+'_pv.jpg' if False else sys.argv[3]); print('끝',round(time.time()-T0,1))
