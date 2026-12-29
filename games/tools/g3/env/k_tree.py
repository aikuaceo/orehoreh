# 나무: 줄기는 모형, 잎은 카메라를 보는 그림판(meta.leaf = [x,y,z,w,h,칸,기울기,nx,ny,nz,가려짐,흔들림])
from mk import *
B1,B2,RED,BURN,BARE='#6e554a','#8a6a58','#b06f50','#3a2f35','#75625c'
def path(R,p,d,L,m=6,wob=.12,up=0.):      # 구불구불한 길
    p=np.array(p,float); d=np.array(d,float); d/=np.linalg.norm(d); q=[p.copy()]
    for i in range(m): d+=R.normal(0,wob,3)+np.array([0,up,0]); d/=np.linalg.norm(d); p=p+d*L/m; q.append(p.copy())
    return np.array(q),d
class Leaves:
    def __init__(s,R): s.R=R; s.L=[]
    def add(s,p,w,h,cell,n,ao=1.,roll=0,flex=1.): n=np.array(n,float); n/=np.linalg.norm(n)+1e-9; s.L.append([round(float(v),3) for v in (p[0],p[1],p[2],w,h,cell,roll,n[0],n[1],n[2],np.clip(ao,0,1),flex)])
def pine(name,seed,H=7.5,lean=.35,flat=1.,spread=2.6,n=7,tall=False):
    p=Piece(name,seed); R=p.R; a0=R.random()*6.28; m=9; ts=np.linspace(0,1,m); a1=a0+R.uniform(1.6,2.6); pts=[]
    for t in ts: b=lean*(math.sin(t*3.1)*.55*(0 if tall else 1)+t*.7); c=lean*.8*math.sin(t*5.2+1)*t*(0.3 if tall else 1); pts.append([math.cos(a0)*b*H*.33+math.cos(a1)*c*H*.18,-.35+(H+.35)*t,math.sin(a0)*b*H*.33+math.sin(a1)*c*H*.18])
    pts=np.array(pts); r=.030*H*(1-ts*.80)+.02; col=lambda t: mix(B1,RED,smooth(.25,.65,t))
    for i in range(m-1): p.tube(pts[i:i+2],[r[i],r[i+1]],8,cap=False,closed=False,col=col(ts[i]),lay='bark',ang=80,uv=1)
    for k in range(4): a=k*1.6+.4; p.tube([pts[0]+[math.cos(a)*r[0]*.5,.35,math.sin(a)*r[0]*.5],pts[0]+[math.cos(a)*r[0]*1.9,.12,math.sin(a)*r[0]*1.9],pts[0]+[math.cos(a)*r[0]*3,.0,math.sin(a)*r[0]*3]],[r[0]*.5,r[0]*.36,.02],6,cap=False,closed=False,col=B1,lay='bark')
    L=Leaves(R); at=lambda t: np.array([np.interp(t,ts,pts[:,k]) for k in range(3)]); top=at(1.); C=[]
    def cloud(c,sz,out,ao,big=1):
        for i in range(big): d=R.normal(0,1,3)*np.array([.34,.10,.34])*sz; w=sz*R.uniform(1.15,1.5); L.add(c+d+[0,.10*sz*i,0],w,w*R.uniform(.62,.76)*flat,int(R.integers(0,4)),[out[0]*.45+d[0]*.5,.85,out[2]*.45+d[2]*.5],ao*(.80+.2*i/max(1,big-1)),R.normal(0,.10),.8)
    for i in range(n):
        t=(.40 if not tall else .52)+.55*(i+.5*R.random())/n; q=at(t); a=a0+i*2.4+R.normal(0,.35); ln=spread*(1.12-.62*((t-.4)/.6))*R.uniform(.78,1.15); d=np.array([math.cos(a),.30+.25*R.random(),math.sin(a)]); b,_=path(R,q,d,ln,5,.16,-.03); rr=np.interp(t,ts,r)*.5; p.tube(b,np.linspace(rr,.03,6),5,cap=False,closed=False,col=mul(RED,.92),lay='bark',ang=80)
        ao=.52+.42*(t-.4)/.6; cloud(b[-1]+[0,.12,0],1.25*(1.12-.35*t),d,ao+.05,4); cloud(b[3]+[0,.22,0],1.05,d,ao,2); s=R.choice([-1,1]); e=b[3]+np.array([-d[2]*s,.12,d[0]*s])*.75; p.tube([b[3],e],[.05,.025],4,cap=False,closed=False,col=RED,lay='bark'); cloud(e+[0,.1,0],.98,d,ao,3)
    cloud(top+[0,.05,0],1.55,[0,1,0],1.,5); cloud(top+[.45,-.32,.2],1.25,[.5,1,0],.92,3); cloud(top+[-.5,-.4,-.2],1.25,[-.5,1,0],.90,3)
    p.save(ao=1.,rays=32,grad=.10,meta=dict(leaf=L.L,leafcol=['#3f7440','#5f9444'],leafflex=.8))
def fir(name,seed,H=9.,r0=2.2,n=8):
    p=Piece(name,seed); R=p.R; p.tube([(0,-.3,0),(.03,H*.4,0),(0,H*.95,.02)],[.022*H,.015*H,.03],7,cap=False,closed=False,col=B1,lay='bark',ang=80); L=Leaves(R)
    for i in range(n):
        t=i/(n-1); y=H*(.20+.74*t); r=r0*(1-t)**.85+.18; m=max(2,round(7*(1-t)+1.5))
        for k in range(m): a=k/m*6.283+i*1.3+R.normal(0,.2); q=np.array([math.cos(a)*r*.62,y-r*.16+R.normal(0,.08),math.sin(a)*r*.62]); w=max(.75,r*.95)*R.uniform(.95,1.2); L.add(q,w*1.25,w*.80,int(R.integers(0,4)),[math.cos(a)*.75,.55,math.sin(a)*.75],.50+.5*t,math.cos(a)*-.22+R.normal(0,.06),.6)
        L.add([0,y+.12,0],max(.8,r*1.5),max(.6,r*.72),int(R.integers(0,4)),[0,1,.2],.55+.45*t,0,.6)
    L.add([0,H*.99,0],.70,.95,1,[0,1,.2],1.,0,.6); p.save(ao=.6,rays=24,grad=.10,meta=dict(leaf=L.L,leafcol=['#2f5f4a','#4b8058'],leafflex=.6))
def limbs(p,R,q,d,L,r,dep,ends,wob=.13,up=.03,col=BARE,nk=(2,3),shrink=.66,sides=6,ang=(.45,.95),lite=0):
    b,e=path(R,q,d,L,5 if dep>1 else 4,wob,up); r_=np.linspace(r,r*.55 if dep>0 else r*.25,len(b)); b_=b
    if lite: k_=[0,2,len(b)-1] if len(b)>3 else [0,len(b)-1]; b_=[b[i] for i in k_]; r_=r_[k_]
    p.tube(b_,r_,max(3,sides),cap=False,closed=False,col=np.clip(hexc(col)*(1+R.normal(0,.05)),0,1),lay='bark',ang=85)
    if dep<=0: ends.append((b[-1],e,b[-2])); return
    k=int(R.integers(nk[0],nk[1]+1)); a0=R.random()*6.28; x=np.cross(e,[.3,1,.2]); x/=np.linalg.norm(x); y=np.cross(e,x)
    for i in range(k): a=a0+i*6.283/k+R.normal(0,.3); s=R.uniform(*ang); nd=e*math.cos(s)+(x*math.cos(a)+y*math.sin(a))*math.sin(s); limbs(p,R,b[-1] if i<2 else b[-2],nd,L*shrink*R.uniform(.85,1.15),r*.55*R.uniform(.85,1.05),dep-1,ends,wob,up,col,nk,shrink,sides-(2 if lite else 1),ang,lite)
def broad(name,seed,H=7.,cr=(2.9,2.2,2.9),cells=(4,5,6,7),n=70,size=1.7,trunk=.24,cols=('#4a8a34','#7fb444'),dep=1,fruit=None,cy=.66,th=.36,col=B2):
    p=Piece(name,seed); R=p.R; ends=[]; b,e=path(R,[0,-.3,0],[R.normal(0,.08),1,R.normal(0,.08)],H*th+.3,5,.05); p.tube(b,np.linspace(trunk*1.25,trunk*.85,6),8,cap=False,closed=False,col=col,lay='bark',ang=80)
    for k in range(4): a=k*1.57+.3; p.tube([[math.cos(a)*trunk*.5,.30,math.sin(a)*trunk*.5],[math.cos(a)*trunk*1.7,.07,math.sin(a)*trunk*1.7],[math.cos(a)*trunk*2.7,-.08,math.sin(a)*trunk*2.7]],[trunk*.5,trunk*.34,.02],6,cap=False,closed=False,col=col,lay='bark')
    for k in range(4): a=k*1.57+R.random(); limbs(p,R,b[-1],[math.cos(a)*.7,1,math.sin(a)*.7],H*.26,trunk*.55,dep,ends,.1,.05,col,(2,2),.8,6)
    L=Leaves(R); c=np.array([0,H*cy,0]); cr=np.array(cr)
    for i in range(n):
        g=(i+.5)/n; ph=math.acos(1-1.72*g); a=i*2.39996; d=np.array([math.sin(ph)*math.cos(a),math.cos(ph),math.sin(ph)*math.sin(a)]); q=.80+R.uniform(-.14,.14)+.08*math.sin(a*3+ph*4); w=size*R.uniform(.82,1.18); L.add(c+d*cr*q,w,w*.94,int(R.choice(cells)),d+[0,.25,0],.45+.55*smooth(-.8,.5,d[1]),R.normal(0,.5),1.)
    for i in range(n//5): d=R.normal(0,.42,3); L.add(c+d*cr,size*1.2,size*1.1,int(R.choice(cells)),[d[0],.4,d[2]],.30,R.normal(0,.5),1.)
    if fruit:
        for i in range(26): a=R.random()*6.28; ph=R.uniform(.5,2.0); d=np.array([math.sin(ph)*math.cos(a),math.cos(ph),math.sin(ph)*math.sin(a)]); q=c+d*cr*1.06; p.blob(.10,.085,.10,6,4,col=fruit,out=.5) if 0 else None
        for i in range(30):
            a=R.random()*6.28; ph=R.uniform(.5,2.1); d=np.array([math.sin(ph)*math.cos(a),math.cos(ph),math.sin(ph)*math.sin(a)]); q=c+d*cr*1.08
            with p.at(*q): p.blob(.12,.10,.12,6,4,col=np.clip(hexc(fruit)*R.uniform(.9,1.15),0,1),out=.5)
    p.save(ao=.9,rays=24,grad=.10,meta=dict(leaf=L.L,leafcol=list(cols),leafflex=1.))
def poplar(name,seed,H=11.,r=1.15):
    p=Piece(name,seed); R=p.R; p.tube([(0,-.3,0),(.05,H*.3,0),(0,H*.65,.05),(.03,H*.93,0)],[.24,.19,.11,.03],8,cap=False,closed=False,col='#8f7a66',lay='bark',ang=80); L=Leaves(R); n=58
    for k in range(9): a=k*2.4; y=H*(.20+.07*k); p.tube([(0,y,0),(math.cos(a)*r*.55,y+1.1,math.sin(a)*r*.55)],[.05,.02],4,cap=False,closed=False,col='#8f7a66',lay='bark')
    for i in range(n): t=(i+.5)/n; y=H*(.20+.80*t); q=r*(math.sin(min(1,t*1.55+.18)*1.57))*(1-max(0,t-.72)/.30*.9); a=i*2.4; w=R.uniform(1.15,1.55)*(1-.35*max(0,t-.7)/.3); L.add([math.cos(a)*q*.72,y,math.sin(a)*q*.72],w,w*1.12,int(R.choice([4,6,7])),[math.cos(a),.35,math.sin(a)],.52+.48*t,R.normal(0,.35),1.25)
    p.save(ao=.8,rays=24,grad=.1,meta=dict(leaf=L.L,leafcol=['#5d9138','#92bb50'],leafflex=1.3))
def willow(name,seed,H=6.2):
    p=Piece(name,seed); R=p.R; ends=[]; b,e=path(R,[0,-.3,0],[.15,1,0],H*.42,5,.08); p.tube(b,np.linspace(.36,.25,6),8,cap=False,closed=False,col=B1,lay='bark',ang=80)
    for k in range(5): a=k*1.26+R.random()*.5; limbs(p,R,b[-1],[math.cos(a)*.8,1.1,math.sin(a)*.8],H*.34,.13,0,ends,.08,.0,B1)
    L=Leaves(R)
    for (q,d,_) in ends:
        for i in range(6): o=R.normal(0,.55,3)*[1,.4,1]; w=R.uniform(1.5,2.0); L.add(q+o+[0,-.55,0],w,R.uniform(2.3,3.0),14,[q[0]+o[0],.55,q[2]+o[2]],.6+.3*R.random(),R.normal(0,.05),1.5)
    for i in range(12): a=i*2.4; r=R.uniform(.2,1.5); L.add([math.cos(a)*r,H*.86-r*.22,math.sin(a)*r],2.0,2.3,14,[math.cos(a)*r,1.,math.sin(a)*r],.9,R.normal(0,.06),1.4)
    p.save(ao=.9,rays=24,grad=.1,meta=dict(leaf=L.L,leafcol=['#6b9a3c','#a5c45a'],leafflex=1.6))
def bare(name,seed,H=6.5,col=BARE,trunk=.30,twigs=True,dep=3,th=.30,wide=.75):
    p=Piece(name,seed); R=p.R; ends=[]; b,e=path(R,[0,-.35,0],[R.normal(0,.22),1,R.normal(0,.22)],H*th+.35,6,.11); p.tube(b,np.linspace(trunk*1.35,trunk*.85,7),7,cap=False,closed=False,col=col,lay='bark',ang=80,noise=.08)
    for k in range(5): a=k*1.26+.3; p.tube([[math.cos(a)*trunk*.5,.40,math.sin(a)*trunk*.5],[math.cos(a)*trunk*1.8,.08,math.sin(a)*trunk*1.8],[math.cos(a)*trunk*3.2,-.1,math.sin(a)*trunk*3.2]],[trunk*.55,trunk*.36,.02],4,cap=False,closed=False,col=col,lay='bark')
    for k in range(3): a=k*2.1+R.random()*.8; limbs(p,R,b[-1],[math.cos(a)*wide,.8,math.sin(a)*wide],H*.27,trunk*.62,dep-1,ends,.20,.03,col,(2,3),.74,6,(.4,1.0),1)
    L=Leaves(R)
    if twigs:
        for (q,d,_) in ends: w=R.uniform(.9,1.35); L.add(q+d*w*.30,w,w,13,[d[0],.5,d[2]],.9,math.atan2(-d[0],max(d[1],.2))*.7+R.normal(0,.2),.25)
    p.save(ao=.9,rays=24,grad=.12,meta=dict(leaf=L.L,leafcol=['#8a7470','#a08a80'],leafflex=.4) if twigs else None)
def burnt():
    for i,(H,s) in enumerate(((3.6,3),(2.4,4),(4.8,6))):
        p=Piece(f'burnt{i}',200+i); R=p.R; b,e=path(R,[0,-.3,0],[R.normal(0,.14),1,R.normal(0,.14)],H+.3,7,.07); r=np.linspace(.27,.13,8); p.tube(b,r,8,col=BURN,lay='bark',ang=70,noise=.10)
        for k in range(5): a=k*1.26; p.tube([b[-1]+[math.cos(a)*.07,-.1,math.sin(a)*.07],b[-1]+[math.cos(a)*.10,R.uniform(.15,.6),math.sin(a)*.10]],[.07,.008],4,col='#6a4d40' if k%2 else '#8a6148',lay='bark')
        for k in range(s): t=int(R.integers(3,7)); a=R.random()*6.28; q,_=path(R,b[t],[math.cos(a),.6,math.sin(a)],R.uniform(.5,1.4),3,.2); p.tube(q,[.09,.07,.05,.015],5,cap=False,closed=False,col=BURN,lay='bark')
        for k in range(4): a=k*1.57; p.tube([[math.cos(a)*.14,.25,math.sin(a)*.14],[math.cos(a)*.5,.03,math.sin(a)*.5],[math.cos(a)*.8,-.1,math.sin(a)*.8]],[.14,.09,.02],6,cap=False,closed=False,col=BURN,lay='bark')
        p.save(ao=.6,grad=.16)
    p=Piece('fallen',210); p.tube([(-2.4,.24,0),(-1,.27,.05),(.6,.28,-.05),(2.2,.24,.1)],[.27,.25,.21,.15],8,col=BURN,lay='bark',ang=70,noise=.08); [p.tube(path(p.R,[x,.35,0],[p.R.normal(0,.5),1,p.R.normal(0,.8)],1.0,3,.2)[0],[.09,.06,.04,.01],5,cap=False,closed=False,col=BURN,lay='bark') for x in (-1.4,-.3,.8,1.6)]; p.save(ao=.6)
    p=Piece('sapling',211); L=Leaves(p.R); b,e=path(p.R,[0,-.2,0],[.05,1,0],1.9,5,.06); p.tube(b,np.linspace(.065,.03,6),6,cap=False,closed=False,col=B2,lay='bark')
    p.save(ao=.4)
def smalltree():    # 부서지는 작은 나무(잎도 모형)
    p=Piece('smalltree',220); R=p.R; p.tube([(0,-.25,0),(.04,.8,.02),(.0,1.7,0)],[.10,.08,.04],7,col=B2,lay='bark'); C=((0,2.15,0,.78),(.48,1.62,.2,.60),(-.46,1.66,-.15,.62),(.05,1.55,-.5,.55),(-.05,1.50,.5,.56))
    for x,y,z,r in C:
        with p.at(x,y,z,R.random()*6): p.blob(r,r*.82,r,9,6,pw=.95,noise=.22,col='#5f9a3c',lay='leaf',uv=.9)
    p.save(ao=.9,grad=.34); 
    from k_camp import bits
    bits('smalltree',[((x,y,z),.3,lambda p,r=r:p.blob(r*.75,r*.55,r*.75,7,5,pw=.95,noise=.3,col='#5f9a3c',lay='leaf',uv=.9),1) for x,y,z,r in C]+[((0,.5,0),.12,lambda p:p.tube([(0,-.6,0),(.03,.5,0)],[.10,.06],6,col=B2,lay='bark'))]*2)
def build():
    pine('pine0',301,7.6,.42); pine('pine1',302,6.2,.55,spread=2.9,n=6); pine('pine2',309,8.8,.30,n=8); pine('pine_tall',304,11.5,.14,spread=2.3,n=7,tall=True)
    fir('fir0',311,9.,2.2); fir('fir1',312,7.,1.9,7); fir('fir2',313,11.,2.4,9)
    broad('zelkova',321,8.6,(4.0,2.9,4.0),n=96,size=2.2,trunk=.42,dep=1); broad('tree0',322,5.6,(2.0,1.7,2.0),n=44,size=1.55,trunk=.17,dep=0); broad('tree1',323,6.8,(2.1,2.3,2.1),n=52,size=1.6,trunk=.19,dep=0); broad('ginkgo',324,9.,(2.2,3.6,2.2),cells=(8,9),n=74,size=1.65,trunk=.26,cols=('#d99a24','#f4cf4a'),dep=0,cy=.60,th=.24,col='#8d7a6c'); broad('persimmon',325,4.8,(1.9,1.4,1.9),n=30,size=1.35,trunk=.15,cols=('#a8702c','#c9973c'),dep=0,fruit='#ee7a2a')
    poplar('poplar0',331); poplar('poplar1',332,9.,1.0); willow('willow',335)
    bare('bare0',341,7.2); bare('bare1',342,5.6,wide=1.0,trunk=.26); bare('bare2',343,8.4,trunk=.36,th=.36); burnt(); smalltree()
