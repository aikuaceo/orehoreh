# 팔(장갑 낀 손 + 소매). MakeHuman(CC0) 손을 바탕으로 장갑을 부풀리고, 소매는 따로 만든다.
# 표준 자세: 원점 = 손목, +Y 손가락 쪽, +Z 손등. 왼손 엄지는 +X. 오른손은 X 를 뒤집는다. 뼈의 기본 회전은 모두 0(이동만) → 자세 = 뼈마다 회전값 하나.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
G=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')); ART=G+'/art/g2view/'
FING=['thumb','index','middle','ring','pinky']; BONES=['hand','fore']+[f'{f}{i}' for f in FING for i in(1,2,3)]   # 뿌리는 hand, fore(팔뚝)는 손목에서 뒤로
PARENT=[-1,0]+[p for k in range(5) for p in (0,2+3*k,3+3*k)]
def load():
    z=np.load(ART+'arm.npz',allow_pickle=True); b=list(z['bones']); h={n:z['heads'][i] for i,n in enumerate(b)}; t={n:z['tails'][i] for i,n in enumerate(b)}
    V=z['V'].astype(float); W=z['W'].astype(float); F=z['F']
    w=h['hand_l']; y=h['middle_01_l']-w; y/=np.linalg.norm(y); x=h['index_01_l']-h['pinky_01_l']; x-=y*(x@y); x/=np.linalg.norm(x); zz=np.cross(x,y); R=np.stack([x,y,zz]); f=lambda p:(p-w)@R.T
    V=f(V); H={n:f(p) for n,p in h.items()}; T={n:f(p) for n,p in t.items()}
    # 팔뚝을 -Y 로 곧게 편다
    a=H['lowerarm_l']; d=a/np.linalg.norm(a); Q=Vector(d).rotation_difference(Vector((0,-1,0))).to_matrix(); Q=np.array(Q); wf=W[:,0:1]/np.maximum(W.sum(1,keepdims=True),1e-6); wf=np.clip(wf,0,1); V=V*(1-wf)+(V@Q.T)*wf; H['lowerarm_l']=Q@a
    J=np.zeros((17,3)); J[1]=0; 
    for k,fn in enumerate(FING):
        for i in(1,2,3): J[2+3*k+i-1]=H[f'{fn}_0{i}_l']
    TIP=np.array([T[f'{fn}_03_l'] for fn in FING]); WW=np.zeros((len(V),17)); WW[:,1]=W[:,0]; WW[:,0]=W[:,1]
    for k in range(15): WW[:,2+k]=W[:,2+k]
    WW/=np.maximum(WW.sum(1,keepdims=True),1e-9); return V,F,WW,J,TIP,float(np.linalg.norm(a))
def axes(J,TIP):
    """손가락 마디의 굽힘 축(손바닥 쪽으로 굽히면 +)과 벌림 축"""
    lat=J[2+3]-J[2+12]; lat/=np.linalg.norm(lat); A={}
    for k in range(5):
        P=[J[2+3*k],J[3+3*k],J[4+3*k],TIP[k]]
        for i in range(3):
            d=P[i+1]-P[i]; d/=np.linalg.norm(d)
            ax=np.array([.03,.55,.83]) if k==0 else -lat      # 엄지는 손바닥을 가로질러, 나머지는 손바닥 쪽으로
            ax=ax-d*(ax@d); ax/=np.linalg.norm(ax); A[2+3*k+i]=(ax,np.cross(ax,d),d)   # (굽힘 축, 손가락 살 방향=벌림 축, 길이 방향)
    return A
def fk(J,q):
    """q: (17,3,3) 지역 회전 → 세계 회전 R, 관절 위치 p (손 기준)"""
    R=[None]*17; p=[None]*17
    for b in range(17):
        a=PARENT[b]
        if a<0: R[b]=q[b]; p[b]=J[b]*0
        else: R[b]=R[a]@q[b]; p[b]=p[a]+R[a]@(J[b]-J[a])
    return np.array(R),np.array(p)
def skin(V,W,J,R,p):
    o=np.zeros_like(V)
    for b in range(17):
        w=W[:,b:b+1]
        if w.max()>0: o+=w*((V-J[b])@R[b].T+p[b])
    return o
def rot(ax,a): 
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def glove_base(sub=1,puff=.0016,cut=-.075,kind='wool'):
    """한 단계 나눈 손을 부풀린다. 반환: V,F,W (표준 자세)"""
    V,F,W,J,TIP,L=load(); keep=[f for f in F if V[f][:,1].min()>cut]; us=sorted({i for f in keep for i in f}); m={a:i for i,a in enumerate(us)}; F=np.array([[m[i] for i in f] for f in keep]); V=V[us]; W=W[us]
    ob=mesh_obj('hand',V,F,None,'wool',1,180,register=False)
    for b in range(17): 
        g=ob.vertex_groups.new(name=BONES[b])
        for i in np.nonzero(W[:,b]>1e-4)[0]: g.add([int(i)],float(W[i,b]),'REPLACE')
    if sub: mo=ob.modifiers.new('s','SUBSURF'); mo.levels=sub; mo.render_levels=sub; apply(ob)
    return ob,J,TIP,L
def read(ob):
    me=ob.data; n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); W=np.zeros((n,17)); names={g.index:BONES.index(g.name) for g in ob.vertex_groups if g.name in BONES}
    for v in me.vertices:
        for g in v.groups:
            if g.group in names: W[v.index,names[g.group]]=g.weight
    return co.reshape(-1,3),[list(p.vertices) for p in me.polygons],W/np.maximum(W.sum(1,keepdims=True),1e-9)
def vnormals(V,F):
    N=np.zeros_like(V)
    for f in F:
        for a in range(1,len(f)-1):
            n=np.cross(V[f[a]]-V[f[0]],V[f[a+1]]-V[f[0]])
            for i in (f[0],f[a],f[a+1]): N[i]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def smooth(V,F,k,l=.5,w=None):
    n=len(V); from scipy.sparse import coo_matrix
    e=set()
    for f in F:
        for a in range(len(f)): e.add((f[a],f[(a+1)%len(f)])); e.add((f[(a+1)%len(f)],f[a]))
    e=np.array(list(e)); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)).tocsr(); d=np.asarray(A.sum(1)).ravel()
    for _ in range(k):
        M=A@V/d[:,None]; s=l if w is None else (l*w)[:,None]; V=V+(M-V)*s
    return V
