# 손가락을 무기 표면에 닿을 때까지 굽혀 자세를 만든다. 무기 좌표(+Y 앞, +X 오른쪽, +Z 위).
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from arms import *
from mathutils.bvhtree import BVHTree
class Weapon:
    def __init__(s,npz,skip=('round','lens'),names=None):
        z=np.load(npz,allow_pickle=True); info=json.loads(str(z['info'])); ok=np.array([i['node'] not in skip and (names is None or i['name'] not in names) for i in info]); t=ok[z['part']]; P=z['p'][t].reshape(-1,3); s.P=z['p'][t]; s.T=BVHTree.FromPolygons([tuple(p) for p in P.tolist()],[(3*i,3*i+1,3*i+2) for i in range(len(P)//3)],epsilon=0)
    def sd(s,pts,maxd=.05):
        """부호 거리(안쪽 음수). 여러 물체가 겹쳐도 안쪽이면 음수가 되도록 광선으로 한 번 더 본다"""
        o=np.empty(len(pts))
        for i,p in enumerate(pts):
            v=Vector(p); c,n,_,d=s.T.find_nearest(v,maxd)
            if c is None: o[i]=maxd; continue
            o[i]=-d if (v-c).dot(n)<0 else d
        return o
class Hand:
    def __init__(s,side='L',puff=.0022):
        V,F,W,J,TIP,L=load(); s.side=side
        if side=='R': V=V*[-1,1,1]; J=J*[-1,1,1]; TIP=TIP*[-1,1,1]; F=F[:,::-1]
        k=V[:,1]>-.03; s.V=V; s.F=F; s.W=W; s.J=J; s.TIP=TIP; s.L=L; N=vnormals(V,F); s.Vp=V+N*puff; s.N=N; s.dom=W.argmax(1); s.k=k; JL=J*[-1,1,1] if side=='R' else J; TL=TIP*[-1,1,1] if side=='R' else TIP; AX=axes(JL,TL); m=np.array([-1,1,1])
        s.A={b:((-a[0]*m,-a[1]*m,-a[2]*m) if side=='R' else a) for b,a in AX.items()}   # 거울에서는 회전축 부호가 바뀐다
        s.q=np.stack([np.eye(3)]*17); s.ang={b:[0.,0.,0.] for b in range(2,17)}; s.R=np.eye(3); s.t=np.zeros(3)
    def setang(s,b,fl=None,ab=None,tw=None):
        a=s.ang[b]; 
        if fl is not None: a[0]=fl
        if ab is not None: a[1]=ab
        if tw is not None: a[2]=tw
        ax=s.A[b]; s.q[b]=rot(ax[1],a[1])@rot(ax[2],a[2])@rot(ax[0],a[0])
    def place(s,palm,normal,fingers,point=(0.0,.072,-.012)):
        """palm: 무기에서 손바닥 가운데가 닿을 곳, normal: 손바닥에서 무기 쪽 방향(손바닥이 바라보는 쪽), fingers: 손가락 방향"""
        z=-np.array(normal,float); z/=np.linalg.norm(z); y=np.array(fingers,float); y-=z*(y@z); y/=np.linalg.norm(y); x=np.cross(y,z); s.R=np.stack([x,y,z],1); s.t=np.array(palm,float)-s.R@np.array(point)
    def pts(s,sel=None,puff=True):
        R,p=fk(s.J,s.q); V=(s.Vp if puff else s.V); W=s.W
        if sel is not None: V=V[sel]; W=W[sel]
        return skin(V,W,s.J,R,p)@s.R.T+s.t
    def tip(s,k,off=0.0):
        R,p=fk(s.J,s.q); b=4+3*k; return s.R@(p[b]+R[b]@((s.TIP[k]-s.J[b])*(1+off)))+s.t
    def seat(s,w,gap=.0,step=.001,n=40):
        """손바닥 법선 방향으로 밀어 넣어 손바닥이 닿게"""
        sel=np.nonzero(s.k&(s.dom==0)&(s.V[:,2]<.0)&(s.V[:,1]>.02))[0][::3]; d=-s.R[:,2]
        for _ in range(n):
            m=np.sort(w.sd(s.pts(sel)))[:6].mean()
            if abs(m-gap)<.0004: break
            s.t=s.t+d*np.clip(m-gap,-.006,.006)
        return m
    def close(s,w,k,start=(0,0,0),ab=0,lim=(95,105,75),step=2.0,gap=.0004,couple=.55,tw=0):
        """손가락 k 를 닿을 때까지 굽힌다"""
        B=[2+3*k,3+3*k,4+3*k]; r=math.radians
        for b,a in zip(B,start): s.setang(b,r(a),0,0)
        s.setang(B[0],ab=r(ab),tw=r(tw)); sels=[np.nonzero((s.dom==b))[0][::2] for b in B]
        def pen(js): return min(w.sd(s.pts(sels[j]),.03).min() for j in js)
        # 처음부터 파고들면 편다
        a=list(start); it=0
        while pen((0,1,2))<gap and it<60: a[0]-=step; it+=1; s.setang(B[0],r(a[0]))
        for j in range(3):
            while a[j]<lim[j]:
                a[j]+=step; s.setang(B[j],r(a[j]))
                if j==1: s.setang(B[2],r(max(a[2],a[1]*couple*.0)))
                if pen(range(j,3))<gap: a[j]-=step; s.setang(B[j],r(a[j])); break
        return a
    def reach(s,k,target,start=(30,30,20),ab=0,w=None,free=3,lim=((-20,95),(0,110),(0,80)),thumb=False,pad=.0):
        """손가락 끝(살)이 target 에 오도록"""
        from scipy.optimize import minimize
        B=[2+3*k,3+3*k,4+3*k]; r=math.radians; T=np.array(target)
        def f(x):
            s.setang(B[0],r(x[0]),r(x[3]),r(x[4]) if len(x)>4 else 0); s.setang(B[1],r(x[1])); s.setang(B[2],r(x[2])); e=np.linalg.norm(s.tip(k)-T)*1000; c=0
            for v,(a,b) in zip(x[:3],lim): c+=max(0,a-v)**2*.05+max(0,v-b)**2*.05
            c+=max(0,abs(x[3])-22)**2*.05+ .002*(x[2]-.6*x[1])**2
            return e*e*.2+c
        x0=[*start,ab]+([0] if thumb else []); q=minimize(f,x0,method='Nelder-Mead',options=dict(maxiter=500,xatol=.2,fatol=.01)); f(q.x); return q.x,np.linalg.norm(s.tip(k)-T)
    def data(s):
        """게임용: 손 위치(무기 좌표), 손 회전, 뼈 회전 (모두 three 좌표계 x,z,-y 로)"""
        C=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); q3=lambda R:[round(float(v),5) for v in _quat(C@R@C.T)]
        return dict(p=[round(float(v),5) for v in C@s.t],q=q3(s.R),b=[q3(s.q[b]) for b in range(2,17)])
def _quat(R):
    q=Matrix(R.tolist()).to_quaternion(); return (q.x,q.y,q.z,q.w)
