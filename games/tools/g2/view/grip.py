# 손 자세 풀이: 무기 표면(부호 거리 격자)에 손바닥·손가락 살이 닿고, 파고들지 않고, 관절이 편한 자세를 최적화로 찾는다.
# 무기 좌표: +Y 앞, +X 오른쪽, +Z 위 (미터)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from arms import *
from mathutils.bvhtree import BVHTree
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize
import fit as F0, fast as FA
r_=math.radians
def winding(Q,T,ch=4000000):
    """감김 수: 점 Q (n,3), 삼각형 T (m,3,3)"""
    o=np.zeros(len(Q)); n=max(1,ch//max(1,len(T)))
    for i in range(0,len(Q),n):
        q=Q[i:i+n,None,:]; a=T[None,:,0]-q; b=T[None,:,1]-q; c=T[None,:,2]-q; la,lb,lc=[np.sqrt((v*v).sum(2)) for v in(a,b,c)]; num=(a*np.cross(b,c)).sum(2); den=la*lb*lc+(a*b).sum(2)*lc+(b*c).sum(2)*la+(c*a).sum(2)*lb; o[i:i+n]=np.arctan2(num,den).sum(1)/(2*math.pi)
    return o
class SDF:
    """부품마다 부호 거리를 재서 가장 가까운(작은) 값을 합친 격자"""
    def __init__(s,npz,lo,hi,h=.0022,skip=('round','lens'),names=None,only=None,extra=(),maxd=.03,moved=None):
        z=npz if isinstance(npz,dict) else np.load(npz,allow_pickle=True); info=json.loads(str(z['info'])); lo=np.array(lo,float); hi=np.array(hi,float); n=np.ceil((hi-lo)/h).astype(int)+1; s.lo=lo; s.h=h; s.n=n
        g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1).reshape(-1,3); d=np.full(len(g),maxd)
        for i,x in enumerate(info):
            if x['node'] in skip or (names and x['name'] in names) or (only and x['name'] not in only): continue
            P=z['p'][z['part']==i].reshape(-1,3).astype(float)
            if len(P)==0: continue
            if moved and x['node'] in moved: P=P@moved[x['node']][0].T+moved[x['node']][1]
            if (P.min(0)>hi+maxd).any() or (P.max(0)<lo-maxd).any(): continue
            k=np.nonzero(((g>P.min(0)-maxd)&(g<P.max(0)+maxd)).all(1))[0]
            if len(k)==0: continue
            T_=P.reshape(-1,3,3); ds=FA.BVH(T_,np.zeros_like(T_)).dist(g[k],maxd).astype(float)
            neg=np.nonzero(ds<0)[0]
            if len(neg):   # 끝이 뚫린 껍질에서는 가까운 면의 방향만으로 안팎을 알 수 없다: 감김 수로 확인
                wn=FA.winding(T_,g[k[neg]]); bad=np.abs(wn)<.5; ds[neg[bad]]=np.abs(ds[neg[bad]])
            d[k]=np.minimum(d[k],ds)
        d=d.reshape(n); far=d>=maxd-1e-9
        if far.any(): from scipy.ndimage import distance_transform_edt as E_; d=np.where(far,maxd+E_(far)*h,d)   # 먼 곳도 기울기가 있도록
        s.g=d.astype(np.float32)
    def __call__(s,P):
        q=(P-s.lo)/s.h; o=np.maximum(0,np.maximum(-q,q-(s.n-1))).max(1)*s.h; return map_coordinates(s.g,np.clip(q,0,s.n-1).T,order=1,mode='nearest')+o
    def box(s,size,at,rot=(0,0,0)):
        """상자 하나를 더한다(가상 물체)"""
        G_=np.stack(np.meshgrid(*[s.lo[i]+np.arange(s.n[i])*s.h for i in range(3)],indexing='ij'),-1); M=np.array(Euler([r_(a) for a in rot]).to_matrix()); q=np.abs((G_-np.array(at))@M)-np.array(size)/2; v=np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0); s.g=np.minimum(s.g,v.astype(np.float32)); return s
    def capsule(s,a,b,r):
        G_=np.stack(np.meshgrid(*[s.lo[i]+np.arange(s.n[i])*s.h for i in range(3)],indexing='ij'),-1); a=np.array(a,float); b=np.array(b,float); ab=b-a; t=np.clip(((G_-a)@ab)/max(1e-9,ab@ab),0,1)[...,None]; v=np.linalg.norm(G_-a-ab*t,axis=-1)-r; s.g=np.minimum(s.g,v.astype(np.float32)); return s
def _pal(V,W,N,AX,side):
    d=(W[:,0:1]+W[:,1:2])*np.array([0,0,-1.])
    for b in range(2,17): d=d+W[:,b:b+1]*AX[b][1]
    d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); return (N*d).sum(1)
class Solver:
    """x = [위치3, 회전벡터3, 손가락마다 (밑굽힘, 벌림, 가운데굽힘, 끝굽힘)×5, 엄지 비틀기]"""
    def __init__(s,side,puff=.0022):
        h=s.h=F0.Hand(side,puff); s.side=side; dom=h.dom; pal=_pal(h.V,h.W,h.N,h.A,side); s.pal=pal; y=h.V[:,1]; rs=np.random.RandomState(1)
        s.pen=np.nonzero((y>-.02))[0][::2]; ps=np.nonzero((dom==0)&(pal>.55)&(y>.012))[0]; s.palm=ps[::2]
        s.pads=[[np.nonzero((dom==2+3*k+j)&(pal>.70))[0] for j in range(3)] for k in range(5)]
        s.web=np.nonzero((dom<=2)&(h.V[:,1]>.03)&(h.V[:,1]<.075)&(h.V[:,0]*(1 if side=='L' else -1)>.028))[0]
        s.use=np.unique(np.concatenate([s.pen,s.palm,s.web]+[a for p in s.pads for a in p])); inv=np.full(len(h.V),-1); inv[s.use]=np.arange(len(s.use)); s.i=lambda a: inv[a]; s.Vu=h.Vp[s.use]; s.Wu=h.W[s.use]; s.nz=[np.nonzero(s.Wu[:,b]>1e-3)[0] for b in range(17)]
    def unpack(s,x,q=None):
        h=s.h; q=np.stack([np.eye(3)]*17); 
        for k in range(5):
            a,ab,b,c=x[6+4*k:10+4*k]; B=2+3*k; A=h.A; tw=x[26] if k==0 else 0; q[B]=rot(A[B][1],r_(ab))@rot(A[B][2],r_(tw))@rot(A[B][0],r_(a)); q[B+1]=rot(A[B+1][0],r_(b)); q[B+2]=rot(A[B+2][0],r_(c))
        w=x[3:6]; a=np.linalg.norm(w); R=rot(w/a,a) if a>1e-9 else np.eye(3); return R@s.R0,x[:3]*.001+s.t0,q
    def verts(s,R,t,q):
        Rb,pb=fk(s.h.J,q); o=np.zeros_like(s.Vu)
        for b in range(17):
            i=s.nz[b]
            if len(i): o[i]+=s.Wu[i,b:b+1]*((s.Vu[i]-s.h.J[b])@Rb[b].T+pb[b])
        s.Rb,s.pb=Rb,pb; return o@R.T+t
    def solve(s,sdf,palm,normal,fingers,point=(0,.072,-.012),w=None,fing=None,targets=None,elbow=None,contact=(1,1,1,1,1),palmw=1.0,webw=0.0,web_t=None,it=40,free=1.0,fix=(),neigh=1.0,verbose=True,rounds=2,gap=0.0,bias=None,maxcurl=(88,100,72),keep=0.0,x0=None,start=None,hold=0.0):
        """palm/normal/fingers: 처음 놓을 자리. targets: {손가락: (끝이 닿을 점, 무게)}. fing: 처음 굽힘 {k:(a,ab,b,c)}. elbow: 팔꿈치 쪽 점(무기 좌표)"""
        h=s.h; P=np.array(point,float)
        if s.side=='R': P=P*[-1,1,1]
        h.place(palm,normal,fingers,point=P); s.R0=h.R.copy(); s.t0=h.t.copy(); x=np.zeros(27);
        if start is not None: s.R0=np.array(start[0],float); s.t0=np.array(start[1],float)
        base={0:(12,0,18,18),1:(35,0,40,22),2:(38,0,42,24),3:(40,0,44,26),4:(42,0,46,28)}
        for k in range(5): x[6+4*k:10+4*k]=(fing or {}).get(k,base[k])
        if x0 is not None: x=np.array(x0,float)
        xs=x.copy(); W=dict(pen=1.0,palm=.02,pad=.012,reg=.0009,nat=.004); W.update(w or {}); tg=targets or {}; E=None if elbow is None else np.array(elbow,float); hs=1 if s.side=='L' else -1; fr=np.ones(27,bool)
        for f in fix:
            if f=='hand': fr[:6]=False
            else: fr[6+4*f:10+4*f]=False
        ip=s.i(s.pen); im=s.i(s.palm); iw=s.i(s.web); pd=[[s.i(a) for a in p] for p in s.pads]; D=6.0; hub=lambda d,D=D: np.sqrt(2*D*(np.sqrt(D*D+d*d)-D))*np.sign(d); hin=lambda v,l,u: min(0,v-l)+max(0,v-u); sq=math.sqrt
        npd=[[max(3,int(len(a)*.6)) for a in p] for p in pd]
        def res(x):
            R,t,q=s.unpack(x); V=s.verts(R,t,q); d=sdf(V)*1000; r=[]; r.append(np.minimum(d[ip]-gap,0)*sq(W['pen']/3))
            if palmw: m=hub(np.maximum(d[im],0)); r.append(m*sq(palmw*W['palm']*8/len(im)))
            if webw: m=np.sort(np.maximum(d[iw],0))[:14]; r.append(hub(m)*sq(webw*W['palm']*8/14))
            for k in range(5):
                if contact[k]:
                    for j in range(3): n=npd[k][j]; m=np.sort(np.maximum(d[pd[k][j]],0))[:n]; r.append(hub(m)*sq(contact[k]*W['pad']*(7 if j==2 else 5)/n))
            tip=[R@(s.pb[4+3*k]+s.Rb[4+3*k]@(h.TIP[k]-h.J[4+3*k])*1.0)+t for k in range(5)]; s.tips=tip
            for k,(T,ww) in tg.items(): r.append((tip[k]-np.asarray(T))*1000*sq(ww*.04))
            z=[]
            for k in range(5):
                a,ab,b,cc=x[6+4*k:10+4*k]
                if k: z+=[(cc-.62*b)*.035,(ab-xs[7+4*k])*.07]; L=((-12,maxcurl[0]),(-14,14),(0,maxcurl[1]),(-4,maxcurl[2]))
                else: z+=[(cc-.8*b)*.03,(ab-xs[7])*.035,x[26]*.035]; L=((-32,48),(-28,28),(-8,58),(-12,72))
                for v,(l,u) in zip((a,ab,b,cc),L): z.append(.25*hin(v,l,u))
                z+=[(v-w0)*.006 for v,w0 in zip((a,b),(xs[6+4*k],xs[8+4*k]))]
            if neigh:
                Mp=[[ (s.pb[b]+(s.pb[b+1] if b%3!=1 else s.pb[b]+s.Rb[b]@(h.TIP[(b-2)//3]-h.J[b])))/2 for b in range(2+3*k,5+3*k)] for k in range(5)]
                for k in range(1,4):
                    for j in range(3): dd=min(np.linalg.norm(Mp[k][j]-Mp[k+1][i]) for i in range(3))*1000; z.append(neigh*.3*max(0,19.0-dd))
                    for j in range(2): dn=np.linalg.norm(Mp[k][j]-Mp[k+1][j])*1000; z.append(neigh*.12*max(0,dn-25))
                for i in (1,2):
                    dd=min(np.linalg.norm(Mp[0][i]-Mp[1][j]) for j in range(3))*1000; z.append(neigh*.3*max(0,19-dd))
            z+=list(x[:3]*.02*free)+list(x[3:6]*57.3*.03*free)
            if E is not None: f=E-t; f/=np.linalg.norm(f); co=float(f@(R@np.array([0,-1.,0]))); ang=math.degrees(math.acos(max(-1,min(1,co)))); s.bend=ang; z.append(W.get('elbow',.12)*max(0,ang-25))
            if hold: z+=list(x[:3]*sq(hold)*.05)
            if keep: z+=list((x[6:]-xs[6:])*sq(keep)*.03)
            r.append(np.array(z,float)); return np.concatenate(r)
        scA=np.where(np.arange(27)<3,1.0,np.where(np.arange(27)<6,.02,2.0)); stages=([np.arange(6),np.arange(6,27)] if keep==0 else [])+[np.arange(27)]*rounds; nit=0
        from scipy.optimize import least_squares
        for st in stages:
            idx=np.array([i for i in st if fr[i]]); 
            if len(idx)==0: continue
            sc=scA[idx]
            def f(u): y=x.copy(); y[idx]=u*sc; return res(y)
            o=least_squares(f,x[idx]/sc,method='trf',diff_step=None,jac=lambda u: np.stack([(f(u+e)-f(u-e))/.6 for e in np.eye(len(u))*.3],1),max_nfev=it,ftol=1e-4,xtol=1e-4,gtol=1e-6); x[idx]=o.x*sc; nit+=o.nfev
        c=float((res(x)**2).sum()); R,t,q=s.unpack(x); V=s.verts(R,t,q); d=sdf(V)*1000; h.R,h.t,h.q=R,t,q; s.x=x; s.cost=c
        if verbose: print('it',nit,'cost %.2f'%c,'pen %.1fmm'%d[ip].min(),'palm',np.sort(d[im])[len(im)//2].round(1),'pads',[[round(float(np.sort(d[a])[len(a)//2]),1) for a in p] for p in pd],'bend',round(getattr(s,'bend',-1),0)); print('   move',x[:3].round(0),'rot',(x[3:6]*57.3).round(0),'F',[x[6+4*k:10+4*k].round(0).tolist() for k in range(5)],'tw',round(x[26]),{k:round(float(np.linalg.norm(s.tips[k]-np.asarray(v[0]))*1000),1) for k,v in tg.items()})
        return h
def multi(S,sdf,palms,axes_,normals,top=2,it=8,**k):
    """여러 자리에서 시작해 가장 나은 것을 고른다"""
    L=[]
    for p in palms:
        for f in axes_:
            for n in normals:
                n_=np.array(n,float); f_=np.array(f,float); kk=dict(k); kk.update(it=it,rounds=1,verbose=False); S.solve(sdf,p,n_,f_,**kk); L.append((S.cost,p,n,f)); 
    L.sort(key=lambda a:a[0]); print('starts',[(round(a[0],1),a[2],a[3]) for a in L[:4]],'worst',round(L[-1][0],1)); best=None
    for c,p,n,f in L[:top]:
        h=S.solve(sdf,p,n,f,verbose=False,**k)
        if best is None or S.cost<best[0]: best=(S.cost,p,n,f)
    return S.solve(sdf,best[1],best[2],best[3],**k),best
def save(out,path): json.dump(out,open(path,'w'))
