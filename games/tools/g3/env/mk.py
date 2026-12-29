# 조각 만드는 도구(블렌더 bmesh + 자체 AO). 좌표는 three.js 와 같다: Y 위, 앞 +Z, 단위 m.
#   P=Piece('crate'); P.box(.9,.8,.9,bev=.03,col='#8a6544',lay='wood'); P.save()  → 마지막에 pack('core') 로 묶는다
import sys, os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import bpy, bmesh, numpy as np, math, ctypes, json, base64, subprocess
from mathutils import Vector
SO=os.path.join(H,'libtrace.so')
if not os.path.exists(SO): subprocess.check_call(['gcc','-O3','-march=native','-shared','-fPIC','-o',SO,os.path.join(H,'trace.c'),'-lm'])
TR=ctypes.CDLL(SO); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); ip=np.ctypeslib.ndpointer(np.int32,flags='C'); F_=ctypes.c_float; I_=ctypes.c_int
TR.tr_build.argtypes=[fp,I_,ip,I_]; TR.tr_ao.argtypes=[fp,fp,I_,I_,F_,F_,F_,F_,fp]; TR.tr_ray.argtypes=[fp,fp,I_,F_,fp]
OUT=os.path.join(H,'../../../g3/assets/env/'); LAY={n:i for i,n in enumerate('plain wood bark canvas thatch giwa rockv rockh mud plaster stone burlap metal rust brick concrete snow lattice leaf soil'.split())}
from signs import SIGN, EXLAY; LAY.update(EXLAY)
def hexc(h):
    if not isinstance(h,str): return np.asarray(h,np.float64)
    h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
def mix(a,b,t): return hexc(a)*(1-t)+hexc(b)*t
def mul(a,k): return hexc(a)*k
def rotm(ry=0,rx=0,rz=0):
    cy,sy,cx,sx,cz,sz=math.cos(ry),math.sin(ry),math.cos(rx),math.sin(rx),math.cos(rz),math.sin(rz)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
_P=np.random.default_rng(5).random((256,256,1)); 
def vnoise(p,f=1.,seed=0):   # 3D 를 대충 흔드는 값 잡음 -1..1
    p=np.asarray(p,np.float64)*f+seed*17.13; g=np.random.default_rng(977).random((64,64,64)); i=np.floor(p).astype(int); t=p-i; t=t*t*(3-2*t); r=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): r=r+g[(i[...,0]+a)%64,(i[...,1]+b)%64,(i[...,2]+c)%64]*(t[...,0] if a else 1-t[...,0])*(t[...,1] if b else 1-t[...,1])*(t[...,2] if c else 1-t[...,2])
    return r*2-1
G64=np.random.default_rng(977).random((64,64,64))
def vnoise(p,f=1.,seed=0):
    p=np.asarray(p,np.float64)*f+seed*17.13+100; i=np.floor(p).astype(int); t=p-i; t=t*t*(3-2*t); r=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): r=r+G64[(i[...,0]+a)%64,(i[...,1]+b)%64,(i[...,2]+c)%64]*(t[...,0] if a else 1-t[...,0])*(t[...,1] if b else 1-t[...,1])*(t[...,2] if c else 1-t[...,2])
    return r*2-1
def fbm3(p,f=1.,o=4,seed=0): 
    s=0;a=1;w=0
    for k in range(o): s=s+vnoise(p,f*2**k,seed+k*3)*a; w+=a; a*=.5
    return s/w
class Piece:
    all={}
    def __init__(s,name,seed=1): s.name=name; s.R=np.random.default_rng(seed); s.v=[]; s.f=[]; s.n=0; s.st=[(np.eye(3),np.zeros(3),1.)]; s.meta={}; s.d=dict(col='#999999',lay='plain',bev=0,hi=.20,flex=0,glow=0,out=1.,uv=1.,jit=0,ang=52,vary=.06)
    # 자리 옮기기: with P.at(x,y,z,ry,rx,rz,s): …
    def at(s,x=0,y=0,z=0,ry=0,rx=0,rz=0,k=1.): return _At(s,rotm(ry,rx,rz),np.array([x,y,z],float),k)
    def _T(s,V):
        V=np.asarray(V,np.float64)
        for M,t,k in reversed(s.st): V=(V*k)@M.T+t
        return V
    # 면 묶음 더하기. faces: 인덱스 목록, attrs: 면마다 (색, 결, 빛남, 외곽선, 부드러움 각도), uv: 면 꼭짓점마다 [u,v] 또는 None(평면 펼침)
    def add(s,V,faces,col=None,lay=None,uvs=None,flex=None,glow=None,out=None,ang=None,uv=None,vary=None,bevf=None,hi=None,cols=None,closed=True):
        d=s.d; V=np.asarray(V,np.float64)
        if closed:
            c0=V.mean(0); vol=0.
            for f in faces:
                q=V[list(f)]-c0
                for i in range(1,len(q)-1): vol+=q[0]@np.cross(q[i],q[i+1])
            if vol<0: faces=[list(f)[::-1] for f in faces]; uvs=[None if u is None else np.asarray(u)[::-1] for u in uvs] if uvs is not None else None
        col=hexc(col if col is not None else d['col']); lay=LAY[lay or d['lay']]; hi=d['hi'] if hi is None else hi; vary=d['vary'] if vary is None else vary; k=1+(s.R.random()*2-1)*vary; W=s._T(V); fx=np.zeros(len(V)) if flex is None else (flex(V) if callable(flex) else np.full(len(V),float(flex))); uvk=d['uv'] if uv is None else uv; uo=s.R.random(2)*7
        for i in range(len(W)): s.v.append((W[i][0],W[i][1],W[i][2],fx[i]))
        for q,f in enumerate(faces):
            c=(hexc(cols[q]) if cols is not None else col)*k
            if bevf is not None and bevf[q]: c=np.minimum(c*(1+hi)+hi*.10,1)
            if uvs is not None and uvs[q] is not None: u=uvs[q]
            else:
                P=V[list(f)]; n=np.cross(P[1]-P[0],P[-1]-P[0]); a=np.abs(n); u=(P[:,[0,2]] if a[1]>=a[0] and a[1]>=a[2] else (P[:,[2,1]] if a[0]>a[2] else P[:,[0,1]]))*uvk+uo
            s.f.append((tuple(int(i)+s.n for i in f),c,lay,glow if glow is not None else d['glow'],out if out is not None else d['out'],ang if ang is not None else d['ang'],np.asarray(u,np.float64)))
        s.n+=len(V); return s
    # bmesh 로 모서리를 깎아 더한다
    def _bev(s,V,F,bev,seg=1,only=None):
        bm=bmesh.new(); vs=[bm.verts.new(tuple(p)) for p in V]; 
        for f in F: 
            try: bm.faces.new([vs[i] for i in f])
            except ValueError: pass
        bm.normal_update()
        if bev>0:
            es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.35 and (only is None or only(e))]
            if es: bmesh.ops.bevel(bm,geom=es,offset=bev,segments=seg,profile=.6,affect='EDGES',material=1,clamp_overlap=True)
        bm.verts.index_update(); V2=np.array([tuple(v.co) for v in bm.verts]); F2=[[v.index for v in f.verts] for f in bm.faces]; B=[f.material_index==1 for f in bm.faces]; bm.free(); return V2,F2,B
    def box(s,w,h,d,bev=None,y=0,taper=(1,1),jit=None,grain=None,skip='',**k):   # 원점 = 바닥 가운데
        bev=s.d['bev'] if bev is None else bev; jit=s.d['jit'] if jit is None else jit; X,Z=w/2,d/2; tx,tz=taper; V=np.array([[-X,0,-Z],[X,0,-Z],[X,0,Z],[-X,0,Z],[-X*tx,h,-Z*tz],[X*tx,h,-Z*tz],[X*tx,h,Z*tz],[-X*tx,h,Z*tz]],float); V[:,1]+=y
        if jit: V+=(s.R.random(V.shape)*2-1)*jit
        F=[[0,1,2,3],[7,6,5,4],[3,2,6,7],[1,0,4,5],[2,1,5,6],[0,3,7,4]]; 
        if skip: F=[f for q,f in zip('btfkrl',F) if q not in skip]
        V2,F2,B=s._bev(V,F,min(bev,min(w,h,d)*.42)) if bev>0 else (V,F,[False]*6)
        if grain:   # 널빤지 하나: 결이 긴 쪽으로 흐르고 틈이 없는 자리만 쓴다
            L=[w,h,d]; ax=int(np.argmax(L)); row=int(s.R.integers(0,4)); uo=s.R.random()*5; uvs=[]
            for f in F2:
                P=V2[f]; n=np.cross(P[1]-P[0],P[-1]-P[0]); na=int(np.argmax(np.abs(n))); oth=[a for a in (0,1,2) if a!=ax and a!=na] or [(ax+1)%3]; o=oth[0]; q=(P[:,o]-V2[:,o].min())/max(np.ptp(V2[:,o]),1e-6); uvs.append(np.stack([P[:,ax]*grain+uo,row*.25+.035+.18*q],1))
            k['uvs']=uvs; k.setdefault('lay','wood')
        return s.add(V2,F2,bevf=B,**k)
    # 간판: 널판에 글자. 앞은 +Z, 원점은 판 가운데
    def sign(s,text,w,h,t=.05,col='#d8bd8a',edge='#6d4c38',back=False,z=0):
        L,k,neg=SIGN[text]; 
        with s.at(0,-h/2,z): s.box(w,h,t,bev=min(.018,t*.4),col=edge if not neg else mul(edge,.8),lay='wood',uv=1.2)
        for d in ((1,-1) if back else (1,)):
            x=w/2-.03; y=h/2-.025; V=np.array([[-x,-y,d*(t/2+.004)],[x,-y,d*(t/2+.004)],[x,y,d*(t/2+.004)],[-x,y,d*(t/2+.004)]],float); V[:,0]*=d; V[:,2]+=z; n0=len(s.f); s.add(V,[[0,1,2,3]],col=col,uvs=[np.array([[.02,(k+.97)/4],[.98,(k+.97)/4],[.98,(k+.03)/4],[.02,(k+.03)/4]])],closed=False,out=0,vary=.02); f=s.f[n0]; s.f[n0]=(f[0],f[1],L)+f[3:]
        return s
    # 리본: 면 위에 붙는 띠(새끼줄, 물감 줄). pts=[[x,y,z]…], up=[[…]…] 또는 하나
    def ribbon(s,pts,w,up=(0,1,0),**k):
        P=np.array(pts,float); T=np.gradient(P,axis=0); U=np.array(up,float); U=np.repeat(U[None],len(P),0) if U.ndim==1 else U; X=np.cross(T,U); X/=np.linalg.norm(X,axis=1)[:,None]+1e-9; V=np.concatenate([P-X*w/2,P+X*w/2]); m=len(P); k.setdefault('out',0); return s.add(V,[[i,i+m,i+m+1,i+1] for i in range(m-1)],closed=False,**k)
    # 네모 한 장(문, 창, 벽지): 가운데 아래가 원점, 앞은 +Z
    def pane(s,w,h,z=0,y=0,lay='lattice',col='#efe6cf',uv=(1,1),uo=(0,0),**k):
        u,v=uv; V=[[-w/2,y,z],[w/2,y,z],[w/2,y+h,z],[-w/2,y+h,z]]; k.setdefault('out',0); return s.add(V,[[0,1,2,3]],col=col,lay=lay,uvs=[np.array([[uo[0],uo[1]+v],[uo[0]+u,uo[1]+v],[uo[0]+u,uo[1]],[uo[0],uo[1]]])],closed=False,**k)
    def plank(s,a,b,w,t,bev=.012,up=(0,1,0),**k):     # a→b 로 놓인 널빤지. w = 폭, t = 두께(up 쪽)
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); x=(b-a)/L; up=np.array(up,float); 
        if abs(x@up)>.96: up=np.array([0,0,1.])
        z=np.cross(x,up); z/=np.linalg.norm(z); y=np.cross(z,x); s.st.append((np.stack([x,y,z],1),(a+b)/2,1.)); k.setdefault('grain',.7); s.box(L,t,w,bev=bev,y=-t/2,**k); s.st.pop(); return s
    def tube(s,pts,r,n=8,cap=True,bev=0,twist=0,tile=None,noise=0,**k):     # 굵기가 변하는 관(나무 줄기, 기둥, 밧줄)
        P=np.array(pts,float); m=len(P); r=np.full(m,r,float) if np.isscalar(r) else np.array(r,float); T=np.gradient(P,axis=0) if m>2 else np.repeat((P[1]-P[0])[None],2,0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; up=np.array([0,0,1.]) if abs(T[0][1])>.8 else np.array([0,1.,0]); x=np.cross(up,T[0]); x/=np.linalg.norm(x); V=[]; Ls=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
        for i in range(m):
            x=x-T[i]*(x@T[i]); x/=np.linalg.norm(x)+1e-9; y=np.cross(T[i],x); a=np.arange(n)/n*2*np.pi+twist*i; rr=r[i]*(1+(s.R.random(n)*2-1)*noise); V.append(P[i]+(np.cos(a)*rr)[:,None]*x+(np.sin(a)*rr)[:,None]*y)
        V=np.concatenate(V); F=[];U=[]; tl=tile or max(1,round(2*np.pi*max(r.max(),.02)*1.2)); us=k.pop('ulen',.8)
        for i in range(m-1):
            for j in range(n): a,b=i*n+j,i*n+(j+1)%n; F.append([a,b,b+n,a+n]); U.append(np.array([[j/n*tl,Ls[i]*us],[(j+1)/n*tl,Ls[i]*us],[(j+1)/n*tl,Ls[i+1]*us],[j/n*tl,Ls[i+1]*us]]))
        if k.get('lay','')=='wood': U=[np.stack([u[:,1],.035+.18*(u[:,0]%1.0001)],1) for u in U]
        if cap:
            if r[0]>.002: F.append(list(range(n))[::-1]); U.append(None)
            if r[-1]>.002: F.append([(m-1)*n+j for j in range(n)]); U.append(None)
        k.setdefault('ang',70); return s.add(V,F,uvs=U,**k)
    def rod(s,a,b,r0,r1=None,n=6,**k): return s.tube([a,b],[r0,r0 if r1 is None else r1],n,**k)
    def lathe(s,prof,n=12,cap=(True,True),tile=2,**k):     # 옆모습 [[r,y,색?],…]
        V=[];F=[];U=[];C=[]; m=len(prof); L=0; col=k.pop('col',s.d['col'])
        for p in prof: a=np.arange(n)/n*2*np.pi; V.append(np.stack([np.cos(a)*p[0],np.full(n,p[1]),-np.sin(a)*p[0]],1))
        for i in range(m-1):
            d=math.hypot(prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1]); c=mix(prof[i][2] if len(prof[i])>2 else col,prof[i+1][2] if len(prof[i+1])>2 else col,.5)
            for j in range(n): a,b=i*n+j,i*n+(j+1)%n; F.append([a,b,b+n,a+n]); U.append(np.array([[j/n*tile,L],[(j+1)/n*tile,L],[(j+1)/n*tile,L+d],[j/n*tile,L+d]])); C.append(c)
            L+=d
        if cap[0] and prof[0][0]>.002: F.append(list(range(n))[::-1]); U.append(None); C.append(hexc(prof[0][2] if len(prof[0])>2 else col))
        if cap[1] and prof[-1][0]>.002: F.append([(m-1)*n+j for j in range(n)]); U.append(None); C.append(hexc(prof[-1][2] if len(prof[-1])>2 else col))
        return s.add(np.concatenate(V),F,uvs=U,cols=C,**k)
    def hull(s,pts,bev=.05,seg=1,**k):       # 점들을 감싼 볼록 덩이(바위)
        bm=bmesh.new(); [bm.verts.new(tuple(p)) for p in pts]; g=bmesh.ops.convex_hull(bm,input=bm.verts); 
        for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
        bmesh.ops.dissolve_limit(bm,angle_limit=.12,verts=bm.verts,edges=bm.edges); bm.normal_update()
        if bev>0: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.40],offset=bev,segments=seg,profile=.6,affect='EDGES',material=1,clamp_overlap=True)
        bm.verts.index_update(); V=np.array([tuple(v.co) for v in bm.verts]); F=[[v.index for v in f.verts] for f in bm.faces]; B=[f.material_index==1 for f in bm.faces]; bm.free(); cf=k.pop('cf',None)
        if cf: k['cols']=[cf(V[f].mean(0),np.cross(V[f[1]]-V[f[0]],V[f[-1]]-V[f[0]])) for f in F]
        return s.add(V,F,bevf=B,**k)
    def grid(s,nu,nv,fn,thick=0,uvk=(1,1),two=False,wrapu=False,**k):      # 곡면 fn(u,v)->[x,y,z] (0..1)
        V=np.array([fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)],float); F=[];U=[]; uo=k.pop('uo',(0,0))
        for j in range(nv):
            for i in range(nu): a=j*(nu+1)+i; F.append([a,a+1,a+nu+2,a+nu+1]); U.append(np.array([[i/nu,j/nv],[(i+1)/nu,j/nv],[(i+1)/nu,(j+1)/nv],[i/nu,(j+1)/nv]])*np.array(uvk)+np.array(uo))
        cf=k.pop('cf',None)
        if cf: k['cols']=[cf((f[0]%(nu+1)+.5)/nu,(f[0]//(nu+1)+.5)/nv) for f in F]
        if thick:
            N=np.zeros_like(V)
            for f in F: P=V[f]; n=np.cross(P[1]-P[0],P[3]-P[0]); N[f]+=n
            N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; W=V-N*thick; b=len(V); F2=[f[::-1] for f in F]; E=[]
            for i in range(nu): E.append([i+1,i,i+b,i+1+b]); q=nv*(nu+1)+i; E.append([q,q+1,q+1+b,q+b])
            for j in range(nv): q=j*(nu+1); E.append([q,q+nu+1,q+nu+1+b,q+b]); q+=nu; E.append([q+nu+1,q,q+b,q+nu+1+b])
            n0=len(F); F=F+[[i+b for i in f] for f in F2]+E; U=U+[u[::-1] for u in U]+[None]*len(E); V=np.concatenate([V,W])
            if 'cols' in k: k['cols']=list(k['cols'])+[mul(c,.72) for c in k['cols']]+[mul(k['cols'][0],1.1)]*len(E)
        elif two: n0=len(F); F=F+[f[::-1] for f in F]; U=U+[u[::-1] for u in U]; k['cols']=(list(k['cols'])*2 if 'cols' in k else None)
        if not thick: k['closed']=False; k.setdefault('out',0.)
        return s.add(V,F,uvs=U,**k)
    def blob(s,rx,ry,rz,nu=8,nv=5,pw=.8,noise=0,y=0,**k):   # 모서리 둥근 덩이(모래주머니, 짚더미)
        sg=lambda a,p: np.sign(a)*np.abs(a)**p; V=[];F=[];U=[]
        for j in range(nv+1):
            ph=-np.pi/2+np.pi*j/nv
            for i in range(nu): th=2*np.pi*i/nu; V.append([rx*sg(np.cos(ph),pw)*sg(np.cos(th),pw),ry*sg(np.sin(ph),pw)+y,-rz*sg(np.cos(ph),pw)*sg(np.sin(th),pw)])
        V=np.array(V); 
        if noise: V*=1+vnoise(V+s.R.random(3)*30,1.7/max(rx,rz))[:,None]*noise
        for j in range(nv):
            for i in range(nu): a,b=j*nu+i,j*nu+(i+1)%nu; f=[a,b,b+nu,a+nu]; f=f if j not in (0,nv-1) else ([a,b+nu,a+nu] if j==0 else [a,b,b+nu]); F.append(f); U.append(None)
        k.setdefault('ang',80); return s.add(V,F,**k)
    # 마무리: 법선, 가려짐, 위아래 색 흐름을 넣고 압축한 배열로
    def save(s,ao=.9,rays=64,ground=True,gk=.75,grad=.16,tint=None,eps=.01,flat=False,cull=False,meta=None,scale=None,top=None):
        V=np.array([v[:3] for v in s.v],np.float64); FX=np.array([v[3] for v in s.v]); 
        if scale: V*=scale
        # 같은 자리 점 합치기
        key=np.round(V*2000).astype(np.int64); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); T=[];TF=[]
        for q,f in enumerate(s.f):
            g=f[0]
            for i in range(1,len(g)-1): T.append((g[0],g[i],g[i+1])); TF.append(q)
        T=np.array(T,np.int32); A=V[T]; fn=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); ar=np.linalg.norm(fn,axis=1); ok=ar>1e-10; T,TF,fn,ar=T[ok],np.array(TF)[ok],fn[ok],ar[ok]; FNp=np.zeros((len(s.f),3)); np.add.at(FNp,TF,fn); FA=np.linalg.norm(FNp,axis=1)+1e-12; FN=FNp/FA[:,None]
        inc=[[] for _ in range(inv.max()+1)]
        for q,f in enumerate(s.f):
            for i in set(inv[list(f[0])]): inc[i].append(q)
        TR.tr_build(V.astype(np.float32),len(V),T,len(T)); cache={}; pos=[];nor=[];sn=[];col=[];aux=[];uv=[];idx=[]; SM={}
        for i,L in enumerate(inc): 
            if L: n=np.zeros(3); seen=[]; 
            for q in L:
                if all(FN[q]@z<.98 for z in seen): seen.append(FN[q]); n+=FN[q]
            if L: SM[i]=n/(np.linalg.norm(n)+1e-9)
        fv={}
        for q,f in enumerate(s.f):
            if FA[q]<1e-10: continue
            g,c,lay,glow,out,ang,uvs=f; ca=math.cos(math.radians(ang)); ids=[]
            for w,i in enumerate(g):
                p=inv[i]
                if flat: n=FN[q]
                else:
                    L=inc[p]; n=np.zeros(3)
                    for z in L:
                        if FN[z]@FN[q]>ca and s.f[z][5]>=ang*.5: n+=FN[z]*FA[z]
                    n/=np.linalg.norm(n)+1e-12
                    if not np.any(n): n=FN[q]
                k=(p,round(n[0]*40),round(n[1]*40),round(n[2]*40),round(c[0]*255),round(c[1]*255),round(c[2]*255),lay,round(glow*50),round(uvs[w][0]*500),round(uvs[w][1]*500)); j=cache.get(k)
                if j is None: j=cache[k]=len(pos); pos.append(V[first[p]]); nor.append(n); sn.append(SM[p]); col.append((c[0],c[1],c[2],FX[i])); aux.append((lay,1.,glow,out)); uv.append(uvs[w])
                ids.append(j)
            for i in range(1,len(ids)-1): idx.append((ids[0],ids[i],ids[i+1]))
        pos,nor,sn,col,aux,uv,idx=[np.array(x,np.float64) for x in (pos,nor,sn,col,aux,uv,idx)]; o=np.zeros(len(pos),np.float32); y0=pos[:,1].min(); hh=max(np.ptp(pos[:,1]),.01)
        TR.tr_ao(pos.astype(np.float32).copy(),nor.astype(np.float32).copy(),len(pos),rays,ao,(0. if ground is True else ground) if ground is not False else -1e9,gk if ground is not False else 0.,eps,o); aux[:,1]=np.clip((o-.08)/.84,0,1)**.9
        t=np.clip((pos[:,1]-y0)/hh,0,1); g=1-grad*.7+grad*1.4*t; col[:,:3]*=g[:,None]; col[:,:3]*=np.where(nor[:,1:2]>.6,np.array([[1.05,1.03,.98]]),np.where(nor[:,1:2]<-.4,np.array([[.86,.82,.95]]),1))
        if tint: col[:,:3]=np.array([tint(p,n,c[:3]) for p,n,c in zip(pos,nor,col)])
        if top: tc,a0,a1,amt=top; w=smooth(a0,a1,nor[:,1]+vnoise(pos,1.1)*.18)[:,None]*amt; col[:,:3]=col[:,:3]*(1-w)+hexc(tc)*w
        s.o=dict(pos=pos,nor=nor,sn=sn,col=np.clip(col,0,1),aux=aux,uv=uv,idx=idx.astype(np.int64)); s.meta.update(meta or {}); Piece.all[s.name]=s; return s
class _At:
    def __init__(s,P,M,t,k): s.P=P; s.a=(M,t,k)
    def __enter__(s): s.P.st.append(s.a); return s.P
    def __exit__(s,*a): s.P.st.pop()
def pack(name,names=None):
    # 한 조각 = 자리 u16x3, 색 u8x4, 덧붙임 u8x4, 결 좌표 i16x2(/512), 법선 i8x3, 외곽 법선 i8x3, 번호 u16
    B=bytearray(); J={}; tot=0
    for n,p in Piece.all.items():
        if names and n not in names: continue
        o=p.o; lo=o['pos'].min(0); sz=np.maximum(np.ptp(o['pos'],0),1e-5); m=len(o['pos']); parts=[((o['pos']-lo)/sz*65535+.5).astype('<u2'),(o['col']*255+.5).astype('u1'),np.clip(np.stack([o['aux'][:,0],o['aux'][:,1]*255,o['aux'][:,2]*255,np.clip(o['aux'][:,3],0,1)*255],1)+.5,0,255).astype('u1'),np.clip(np.round((o['uv']-np.floor(o['uv'].min(0)))*512),-32768,32767).astype('<i2'),np.round(o['nor']*127).astype('i1'),np.round(o['sn']*127).astype('i1'),o['idx'].astype('<u2' if m<65536 else '<u4')]
        off=len(B)
        for a in parts: B+=a.tobytes(); B+=b'\0'*(-len(B)%4)
        J[n]=dict(o=off,n=m,i=int(o['idx'].size),lo=[round(float(x),4) for x in lo],sz=[round(float(x),4) for x in sz],**p.meta); tot+=len(o['idx'])
    open(OUT+f'kit_{name}.json','w').write(json.dumps(dict(v=1,pieces=J,bin=base64.b64encode(bytes(B)).decode()),separators=(',',':'))); print('pack',name,len(J),'조각',tot,'삼각형',os.path.getsize(OUT+f'kit_{name}.json')//1024,'KB')
