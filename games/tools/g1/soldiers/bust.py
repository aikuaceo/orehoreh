"""128x128 상반신 그림 틀. 빚은 얼굴(거리장)과 모자·옷(3D 조립)을 도트로 바꾼 뒤, 옷깃·머리칼은 다각형으로, 눈·눈썹·입은 디자인한 도트로 올린다."""
import os, sys, numpy as np
import geo; from geo import *
import core, style
from core import Model, Surf, shoot, view, ART
from style import mat, shift, N4, MATS
from PIL import Image, ImageDraw
W=128; ZM=3.8; YB=27; EL=5; HE=3; OX=9; JX,JY=56+OX,70; I3=np.eye(3)
LB=nrm([-.46,.62,.64])      # 상반신의 빛: 왼쪽 위 앞

# ---------- 빚은 얼굴 ----------
def head_sdf(jaw=1.,chin=0.,cheek=1.,nose=1.,long=0.,brow=1.,wide=1.):
    """jaw 턱 너비, chin 턱 길이, cheek 볼살, nose 코 크기, long 얼굴 길이, brow 눈썹뼈"""
    def f(P):
        P=P.copy(); P[:,0]/=wide; A=P.copy(); A[:,0]=np.abs(A[:,0]); y0=-long
        d=sd_ell(P,(0,8.6,-.6),(7.15,6.6,7.5)); d=smin(d,sd_ell(P,(0,4.4+y0*.4,.7),(6.35,5.6+long*.4,5.7)),1.6)
        d=smin(d,sd_cap(A,(4.35*jaw,1.7+y0*.6,-.2),(1.5*jaw,-1.35+y0-chin,3.7),2.15,1.95),1.7)           # 턱선
        d=smin(d,np.linalg.norm(P-np.array([0,-1.5+y0-chin,4.5]),axis=-1)-1.75,1.4)
        d=smin(d,sd_ell(A,(3.5,3.2+y0*.5,3.3),(2.6*cheek,2.2*cheek,2.4)),1.8)                              # 볼
        d=smin(d,sd_cap(A,(0,7.0,6.0),(3.4,7.1,4.8),.80*brow),1.0)                                         # 눈썹뼈
        d=smax(d,-sd_ell(A,(3.0,4.95+y0*.2,8.0),(2.3,1.4,1.75)),1.4)                                        # 눈두덩
        d=smin(d,sd_cap(P,(0,5.7,6.1),(0,2.75+y0*.5,7.55+.30*nose),.50,.72*nose),.9)                       # 콧등
        d=smin(d,np.linalg.norm(P-np.array([0,2.55+y0*.5,7.45+.42*nose]),axis=-1)-.78*nose,.5); d=smin(d,np.linalg.norm(A-np.array([.75*nose,2.4+y0*.5,6.9]),axis=-1)-.55*nose,.5)
        d=smin(d,sd_ell(P,(0,.35+y0*.8,5.2),(2.2,1.5,1.45)),1.2)                                             # 입 둘레
        return d
    return f
_C={}
def head_mesh(**k):
    key=tuple(sorted(k.items()))
    if key not in _C:
        fn=os.path.join(ART,'head_%s.npz'%('_'.join('%s%g'%q for q in key) or 'base')); src=os.path.getmtime(__file__)
        if os.path.exists(fn) and os.path.getmtime(fn)>src: z=np.load(fn); _C[key]=M(z['V'],z['N'],z['F'])
        else: m=nets(head_sdf(**k),(-8.6,-6,-9),(8.6,16,10),.24); np.savez(fn,V=m.V,N=m.N,F=m.F); _C[key]=m
    return _C[key]

def neck(m,skin='S_k',w=3.9,dy=0.):
    """목. 턱 그늘이 드리운다"""
    m.add('neck',lathe([(w*1.55,-9.6),(w*1.16,-7.6),(w,-5.4),(w*.98,-2.0),(w*1.02,1.5),(w,3)],sz=.98).rx(8).move(0,dy,-1.7),skin,'neck',bias=-.12)
def ear(m,skin='S_k',s=-1,x=6.75,y=4.0,z=-1.1,k=1.):
    """가까운 쪽 귀의 덩어리. 안쪽 골은 도트로 찍는다(EAR)"""
    m.add('head',ell(1.15*k,2.5*k,1.75*k,.85,.9).rx(-10).rz(s*-9).move(s*x,y,z),skin,'ear',sh=0,bias=.1)
EAR=['..ssss..','.sS..Ss.','.S.hh.S.','S.hS..S.','S.S.h.S.','S.S.S.s.','S..SS.s.','.S.S..s.','.S.S.s..','..S..s..','..S.s...','...ss...']
def torso_sdf(sh=1.,fat=1.,drop=0.,puff=0.):
    """어깨와 가슴. sh 어깨 너비, fat 두께, drop 어깨 처짐, puff 솜옷처럼 부푼 정도"""
    def f(P):
        A=P.copy(); A[:,0]=np.abs(A[:,0]); w=12.2*sh
        d=sd_ell(P,(0,-15.0,-1.0),(11.4*sh*fat+puff,12.6,6.8*fat+puff)); d=smin(d,sd_cap(A,(0,-6.0-drop*.3,-1.4),(w,-7.6-drop,-1.2),3.7*fat+puff,3.8*fat+puff),2.4)
        d=smin(d,sd_cap(A,(w+.6,-8.2-drop,-1.0),(w+2.0,-23,.4),3.9*fat+puff,3.8*fat+puff),3.4); d=smin(d,sd_cap(A,(2.6,-1.9,-2.4),(9.0*sh,-5.9-drop*.6,-1.9),2.0,2.5*fat),2.4)
        return d
    return f
def torso_mesh(**k):
    key=('t',)+tuple(sorted(k.items()))
    if key not in _C:
        fn=os.path.join(ART,'torso_%s.npz'%('_'.join('%s%g'%q for q in key[1:]) or 'base'))
        if os.path.exists(fn) and os.path.getmtime(fn)>os.path.getmtime(__file__): z=np.load(fn); _C[key]=M(z['V'],z['N'],z['F'])
        else: m=nets(torso_sdf(**k),(-24,-21,-12),(24,5,12),.42); np.savez(fn,V=m.V,N=m.N,F=m.F); _C[key]=m
    return _C[key]
def curve(pts,closed=True,k=8):
    """점을 지나는 부드러운 곡선. 같은 점을 두 번 쓰면 그 자리는 뾰족해진다."""
    P=[np.array(p,float) for p in pts]; n=len(P); out=[]
    rng=range(n) if closed else range(n-1)
    for i in rng:
        a=P[(i-1)%n] if closed or i>0 else P[0]; b=P[i]; c=P[(i+1)%n]; d=P[(i+2)%n] if closed or i+2<n else P[-1]
        if np.allclose(b,c): out.append(b); continue
        if np.allclose(a,b): a=b
        for t in np.arange(k)/k: out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: out.append(P[-1])
    return np.array(out)
def mask(pts,q=8):
    im=Image.new('L',(W*q,W*q),0); ImageDraw.Draw(im).polygon([(float(x)*q,float(y)*q) for x,y in pts],fill=1); a=np.array(im,np.float32).reshape(W,q,W,q).mean((1,3)); return a
def ribbon(pts,wd):
    """곡선을 따라가는 띠의 다각형. wd: 너비 또는 점마다의 너비"""
    P=np.array(pts,float); n=len(P); D=np.gradient(P,axis=0); D/=np.linalg.norm(D,axis=1,keepdims=True)+1e-9; N=np.stack([-D[:,1],D[:,0]],1); w=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(wd)),wd) if np.ndim(wd) else np.full(n,wd); return np.concatenate([P+N*w[:,None]/2,(P-N*w[:,None]/2)[::-1]])
class Bust:
    def __init__(s,**k):
        s.m=Model(); s.over=[]; s.fr={'head':(I3,np.array([0,22.3,0.])),'neck':(I3,np.array([0,22.3,0.])),'chest':(I3,np.array([0,17.6,0.])),'back':(I3,np.array([0,17.6,0.]))}; s.head=dict(pitch=0,yaw=0,roll=0,dx=0,dy=0,dz=0); s.stamps=[]; s.__dict__.update(k)
    def add(s,bone,mesh,mat,grp=None,**k): return s.m.add(bone,mesh,mat,grp,**k)
    # --- 덧그림(다각형) --- 점은 화면 도트 (x,y) 또는 머리 기준 3D (x,y,z)
    def poly(s,pts,mat,tone=3,grp=None,shade=(),clip=None,curved=True,cov=.5,z=None,when='body',noline=False):
        s.over.append(dict(k='poly',pts=pts,mat=mat,tone=tone,grp=grp or 'o%d'%len(s.over),shade=shade,clip=clip,curved=curved,cov=cov,z=z,when=when,noline=noline)); return s
    def line(s,pts,wd,mat=None,tone=3,grp=None,**k): return s.poly(pts,mat,tone,grp,**dict(k,curved='line',wd=wd)) if False else s.over.append(dict(dict(k='line',pts=pts,wd=wd,mat=mat,tone=tone,grp=grp or 'o%d'%len(s.over),shade=(),clip=None,cov=.5,z=None,when='body',noline=False),**k))
    def px(s,b,p): return tuple(s.at(b,p)) if len(p)==3 else (p[0]+OX,p[1])
    def paint_over(s,b,T,g):
        m=s.m; id=b['id']; zc=float(b['z'].max())+2
        for o in s.over:
            P=[s.px(b,p) for p in o['pts']]
            if o['k']=='line': A=mask(ribbon(curve(P,False),o['wd'])); 
            else: A=mask(curve(P) if o['curved'] else P)
            M_=A>=o['cov']
            if o['clip']:
                ok=np.array(['bg' in o['clip']]+[any((q.mat==c.split('@')[0] and q.grp==m.grps.get(c.split('@')[1])) if '@' in c else q.mat.startswith(c) for c in o['clip']) if q else False for q in m.surfs[1:]]+[False]*0)[id]; M_&=ok
            if o['z'] is not None:   # 뒤에 놓는 것: 이미 그려진 더 앞의 것은 가리지 않는다
                M_&=np.where(id>0,b['z'],-1e9)<o['z']; b['z'][M_]=o['z']
            if o['mat'] is None: # 명암만 바꾼다
                t=o['tone']; T[M_]=np.maximum(T[M_]+t[0],1) if isinstance(t,tuple) else t; continue
            if o['tone'] is None: id[M_]=m.swatch(o['mat'],o['grp'],noline=True); continue   # 색만 바꾸고 명암은 그대로
            j=m.swatch(o['mat'],o['grp'],noline=o['noline']); id[M_]=j; T[M_]=o['tone']; g[M_]=m.surfs[j].grp; zc+=1
            if o['z'] is None: b['z'][M_]=zc
            for q in o['shade']:
                pts,t=q[0],q[1]; P2=[s.px(b,p) for p in pts]; A2=mask(ribbon(curve(P2,False),q[2])) if len(q)>2 else mask(curve(P2)); T[M_&(A2>=.5)]=t
        return T,g
    def render(s,S=6):
        h=s.head; P=np.array([h['dx'],22.3+h['dy'],h['dz']],float); s.fr['head']=(ry(h['yaw'])@rx(h['pitch'])@rz(h['roll']),P)
        Rv=view(YB,EL); q=Rv@np.array([0,22.3,0.])*ZM; ax=JX-q[0]; ay=JY+q[1]; s.ax,s.ay=ax,ay
        return shoot(s.m,s.fr,YB,S=S,cell=W,ax=ax,ay=ay,elev=EL,helev=HE,zoom=ZM,LW=1024,lbias=.45,light=LB)
    def at(s,b,p,bone='head'):
        """뼈 위의 한 점 → 도트 좌표"""
        R,P=s.fr[bone]; return b['proj'](P+R@np.array(p,float))[:2]
    def art(s,stamps=None,outline=True):
        b=s.render(); m=s.m; id=b['id']
        # 얼굴에는 챙 그늘만 드리운다(코·눈썹뼈가 만든 잔그늘은 뺀다)
        for j,q in enumerate(m.surfs):
            if q and q.mat.startswith('S_') and q.bone=='head':
                yy,xx=np.nonzero(id==j)
                if len(yy): L=b['local']('head',xx,yy,b['z'][yy,xx]); b['sh'][yy,xx]*=(L[:,1]>s.__dict__.get('shade_y',6.4))
        for _ in range(2):   # 혼자 튀어나온 점을 지운다
            on=id>0; n=sum(shift(on,dy,dx,False).astype(int) for dy,dx in N4); id[on&(n<=1)]=0
        T,g,d=tones(b,m)
        for j,q in enumerate(m.surfs):
            if q and q.tex:
                yy,xx=np.nonzero(id==j)
                if len(yy): L=b['local'](q.bone,xx,yy,b['z'][yy,xx]); q.tex(b,T,yy,xx,L)
        T=clusters(smooth(T,id),id,s.__dict__.get('nmin',26),{j:95 for j,q in enumerate(m.surfs) if q and q.mat.startswith('S_') and q.bone=='head'}); T,g=s.paint_over(b,T,g); T=style.lines(b,T,g,m); s.b=b
        return style.paint(b,T,m,stamps(b) if stamps else [],outline)
def tones(b,m,ks=.5):
    T,g,d=style.tones(b,m,light=LB,ks=ks); return T,g,d
def clusters(T,id,nmin=10,big=None):
    """너무 작은 명암 조각은 둘레의 다수 단계로 메운다."""
    from scipy.ndimage import label
    for t in range(1,8):
        for j in np.unique(id[(T==t)&(id>0)]):
            L_,n=label((T==t)&(id==j)); nm=(big or {}).get(int(j),nmin)
            if n<2 and (L_>0).sum()>=nm: continue
            for k in range(1,n+1):
                m=L_==k
                if m.sum()>=nm: continue
                r=np.zeros_like(m)
                for dy,dx in N4: r|=shift(m,dy,dx,False)
                r&=~m&(id==j)
                if r.sum()<3: continue
                v,c=np.unique(T[r],return_counts=True); T[m]=v[c.argmax()]
    return T
def smooth(T,id,n=2,lock=None):
    """같은 표면 안에서 3x3 최빈값으로 띠의 가장자리를 다듬는다."""
    for _ in range(n):
        C=np.zeros((8,)+T.shape,np.int16)
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                same=(shift(id,dy,dx)==id)&(id>0); t=shift(T,dy,dx); w=2 if (dy==0 or dx==0) else 1
                if dy==0 and dx==0: w=3
                for k in range(8): C[k]+=np.where(same&(t==k),w,0)
        N=C.argmax(0).astype(T.dtype); T=np.where(id>0,N if lock is None else np.where(lock,T,N),T)
    return T
import bpal
import bface
INK={'K':(30,18,24),'k':(150,84,62),'W':(248,246,240),'w':(200,202,214),'D':(34,22,28),'I':(92,56,40),'L':(158,104,66),'H':(255,255,255),'l':(176,100,74),'B':(44,28,28),'b':(84,56,50),
     'M':(120,52,44),'m':(168,92,70),'O':(86,26,32),'T':(250,246,238),'t':(206,196,190),'R':(196,104,86),'r':(206,96,92),'s':(208,140,98),'S':(168,95,66),'h':(255,234,207),'p':(236,150,116),'G':(70,52,50),'g':(172,124,98)}
def stamp(rows,cx,cy,ink,keep=None):
    """도트 무늬를 가운데 (cx,cy) 에 놓는다."""
    h=len(rows); w=max(map(len,rows)); x0=int(round(cx-(w-1)/2)); y0=int(round(cy-(h-1)/2)); return [(x0+i,y0+j,ink[c]) for j,r in enumerate(rows) for i,c in enumerate(r) if c!='.']
def face(B,b,eye='calm',brow='flat',mouth='line',nose='std',ink=None,ey=4.6,ex=3.05,by=7.5,my=.0,mx=.0,db=(0,0),dm=(0,0),dn=(0,0)):
    c=dict(INK,**(ink or {})); st=[]; E=bface.EYES[eye]; Q=bface.BROWS[brow]
    x,y=B.at(b,(0,2.5,8.0)); st+=stamp(bface.NOSE[nose],x+dn[0],y+dn[1],c)
    for k,s in (('near',-1),('far',1)):
        x,y=B.at(b,(s*ex,ey,6.7)); st+=stamp(E[k],x,y,c); x2,y2=B.at(b,(s*ex,by,6.6)); st+=stamp(Q[k],x2+db[0]*s,y2+db[1],c)
    x,y=B.at(b,(mx,my,6.9)); st+=stamp(bface.MOUTH[mouth],x+dm[0],y+dm[1],c); return st
