# 바위 · 절벽 · 돌기둥
from mk import *
RC,RT,RL='#76637c','#ab96a0','#c4afae'      # 몸통, 윗면, 밝은 모서리
def blockpts(R,w,h,d,j=.16,taper=.86,n=2):
    P=[]
    for sx in (-1,1):
        for sz in (-1,1):
            for q in range(n): P.append([sx*w/2*(1-R.random()*j*1.6),R.random()*h*.12,sz*d/2*(1-R.random()*j*1.6)]); P.append([sx*w/2*taper*(1-R.random()*j*1.4),h*(1-R.random()*.16),sz*d/2*taper*(1-R.random()*j*1.4)])
            P.append([sx*w/2*(1.02-R.random()*j),h*(.3+.4*R.random()),sz*d/2*(1.02-R.random()*j)])
    return np.array(P)
class Hulls:      # 서로 파묻힌 면을 버리며 덩이를 쌓는다
    def __init__(s): s.L=[]
    def add(s,P,M,t): s.L.append((np.asarray(P)@M.T+t))
    def planes(s):
        s.P=[]
        for W in s.L:
            bm=bmesh.new(); [bm.verts.new(tuple(p)) for p in W]; bmesh.ops.convex_hull(bm,input=bm.verts); bm.normal_update(); c=W.mean(0); pl=[]
            for f in bm.faces:
                n=np.array(f.normal); p=np.array(f.verts[0].co); 
                if n@(c-p)>0: n=-n
                pl.append(np.append(n,-n@p))
            s.P.append(np.array(pl)); bm.free()
    def inside(s,X,skip,m=.02): 
        X1=np.c_[X,np.ones(len(X))]
        for i,pl in enumerate(s.P):
            if i!=skip and len(pl) and np.all(X1@pl.T<-m): return True
        return False
def stack(name,seed,blocks,bev=.34,uv=.19,back=True,seg=1,cols=(RC,RT),ao=5.,grad=.20,ground=True,moss=None):
    p=Piece(name,seed); p.d.update(uv=uv,lay='rockv',out=.8,hi=.16,vary=.13); h=Hulls(); 
    for b in blocks: h.add(b[0],rotm(*b[1]),np.array(b[2]))
    h.planes(); y1=max(W[:,1].max() for W in h.L)
    for i,(W,b) in enumerate(zip(h.L,blocks)):
        n0=len(p.f); k=.9+.2*p.R.random(); cf=lambda c,n: mix(cols[0],cols[1],float(np.clip(n[1]/(np.linalg.norm(n)+1e-9),0,1))**1.5*.85+.10*c[1]/y1)*k
        p.hull(W,bev=bev*(b[3] if len(b)>3 else 1),seg=seg,cf=cf); keep=[]
        for f in p.f[n0:]:
            X=np.array([p.v[q][:3] for q in f[0]]); n=np.cross(X[1]-X[0],X[-1]-X[0]); n/=np.linalg.norm(n)+1e-9
            if h.inside(X,i) or (back and n[2]<-.35) or (ground and X[:,1].max()<-.2): continue
            keep.append((f[0],f[1],LAY['rockh'] if abs(n[1])>.72 else f[2])+f[3:])
        p.f[n0:]=keep
    p.save(ao=ao,rays=48,gk=.5,grad=grad,eps=.03); return p
def cliff(name,seed,L,H,D,step=3.7,front=.75,prof=None,**k):
    R=np.random.default_rng(seed); B=[]; n=max(2,round(L/step)); prof=prof or (lambda u:1-.42*abs(u*2)**2.2)
    for i in range(n):
        u=(i+.5)/n-.5; hh=H*prof(u)*R.uniform(.80,1.06); y=-1.2; x=u*L+R.normal(0,.35); z=-D*.2+R.uniform(-1,1)*D*.16; w0=step*R.uniform(1.15,1.6)
        while y<hh-1.2:
            q=min(hh-y,R.uniform(.34,.72)*H*.8); 
            if hh-y-q<2.2: q=hh-y
            w=w0*R.uniform(.88,1.12); d=D*R.uniform(.62,.95); B.append((blockpts(R,w,q+.5,d,taper=R.uniform(.80,.97)),(R.normal(0,.16),R.normal(0,.025),R.normal(0,.035)),(x+R.normal(0,.35),y,z+R.normal(0,.45)),1.)); y+=q*.97; w0*=R.uniform(.80,1.0)
    for i in range(round(n*front)):
        u=(i+R.random())/round(n*front)-.5; q=H*R.uniform(.12,.42)*prof(u); B.append((blockpts(R,step*R.uniform(.8,1.35),q+1.2,D*R.uniform(.35,.6),taper=R.uniform(.66,.9)),(R.normal(0,.3),R.normal(-.03,.03),R.normal(0,.05)),(u*L*1.04,-1.2,D*R.uniform(.22,.42)),.85))
    for i in range(round(n*.8)): u=R.random()-.5; q=R.uniform(.7,2.); B.append((blockpts(R,q*1.4,q,q*1.2,j=.3,taper=.7),(R.random()*6,0,0),(u*L*1.1,-.4,D*R.uniform(.5,.78)),.5))
    return stack(name,seed,B,**k)
def rocks():
    for i,(w,h,d) in enumerate([(2.2,1.5,1.7),(1.5,1.9,1.3),(2.8,1.1,1.9),(1.1,.8,.9)]):
        R=np.random.default_rng(40+i); B=[(blockpts(R,w,h+.3,d,j=.30,taper=.66),(R.random()*3,R.normal(0,.08),R.normal(0,.08)),(0,-.3,0),1.)]
        if i in (0,2): B.append((blockpts(R,w*.55,h*.55+.3,d*.6,j=.3,taper=.7),(R.random()*3,0,0),(w*.52,-.3,d*.25),.8))
        stack('rock'+str(i),40+i,B,bev=.13,uv=.34,back=False,ao=1.4,grad=.22)
    for i in range(3): R=np.random.default_rng(60+i); stack('pebble'+str(i),60+i,[(blockpts(R,.46+.1*i,.30,.40,j=.32,taper=.66),(0,0,0),(0,-.06,0),1.)],bev=0,uv=.6,back=False,ao=.3)
    R=np.random.default_rng(71); stack('boulder',71,[(blockpts(R,4.2,4.0,3.6,j=.28,taper=.62),(.3,.05,.04),(0,-.6,0),1.),(blockpts(R,2.6,2.0,2.2,j=.3,taper=.7),(1.,0,0),(2.2,-.5,1.2),.8),(blockpts(R,1.6,1.1,1.5,j=.3,taper=.7),(2.,0,0),(-2.2,-.3,1.4),.6)],bev=.26,uv=.24,back=False,ao=3)
def cliffs():
    cliff('cliff_a',3,22,18,7); cliff('cliff_b',5,16,24,8,prof=lambda u:1-.5*abs(u*2)**1.8); cliff('cliff_c',8,26,12,6,step=4.0); cliff('cliff_d',12,10,17,6,step=3.4,prof=lambda u:1-.6*abs(u*2)**1.6); cliff('cliff_e',21,30,20,9,step=4.6,prof=lambda u:.72+.28*np.sin(u*7+1)-.3*abs(u*2)**3); cliff('cliff_low',27,18,5.5,5,step=3.2,front=.6)
def build(): rocks(); cliffs()
