# 고지전 물건: 교통호, 엄폐호, 토치카, 구덩이 둔덕, 부러진 나무, 탄피 … 앞은 +Z
from mk import *
from k_camp import j, bagrow, W1, W2, W3, DK, OL, OL2, IR, IR2, ROPE, BAG
SO,SO2,SO3='#7d6250','#5f4a42','#9a7c62'; BK='#3b2d30'
def berm(p,L,w,h,z=0,col=SO,seed=0,nu=8,nv=5,ends=True):     # 흙 둔덕(가로로 긴)
    def fn(u,v): e=min(1,min(u,1-u)*6) if ends else 1; e=e*e*(3-2*e); a=math.sin(math.pi*v)**.8; return [(u-.5)*L,-.12+(h+.12)*a*e*(1+.10*math.sin(u*13+seed)+.06*math.sin(u*29+v*7+seed)),z+(v-.5)*w*(1+.08*math.sin(u*9+seed))]
    p.grid(nu,nv,fn,col=col,lay='soil',uvk=(L*.35,w*.35),ang=70,closed=False,cf=lambda u,v:mix(col,SO3,.25+.35*math.sin(u*17+v*5+seed)),out=.5)
def boards(p,L,h,z,face,n=None,col=W2):     # 흙막이 널: face = 보이는 쪽(+1/-1)
    m=n or max(2,round(h/.26))
    for k in range(m): y=.02+(k+.5)*h/m; p.plank((-L/2,y,z),(L/2,y+p.R.normal(0,.01),z+p.R.normal(0,.01)),h/m*.93,.05,up=(0,0,1),col=j(p.R,col,.2),bev=0)
    for x in np.linspace(-L/2+.25,L/2-.25,max(2,round(L/1.2))): p.rod((x,-.2,z+face*.06),(x+p.R.normal(0,.02),h+.12,z+face*.06),.055,n=5,col=j(p.R,W2,.15),lay='bark')
def trenches():
    def wall(p,L,s,z,bags=2,h=1.05):       # s: 안쪽 방향
        berm(p,L*1.02,1.7,h+.10,z-s*.80,seed=p.R.random()*9,ends=False); boards(p,L,h,z,s)
        with p.at(0,h+.02,z-s*.42,0 if s>0 else math.pi): bagrow(p,bags,round(L/.62),0)
    p=Piece('trench',301); wall(p,3.2,1,-.62); wall(p,3.2,-1,.62,1); 
    for k in range(9): p.plank((-1.55+k*.39,.05,-.42),(-1.55+k*.39+p.R.normal(0,.02),.05,.42),.30,.04,col=j(p.R,W2,.2),bev=0)
    for s in (-1,1): p.plank((-1.6,.02,s*.25),(1.6,.02,s*.25),.09,.05,col=W2,bev=0)
    p.save(ao=1.1,grad=.12)
    p=Piece('trench_half',302); wall(p,3.2,1,0); p.save(ao=.9,grad=.12)
    p=Piece('trench_low',303); wall(p,3.2,1,0,1,.55); p.save(ao=.9,grad=.12)
    p=Piece('trench_end',304); wall(p,1.6,1,-.62); wall(p,1.6,-1,.62,1); 
    with p.at(-.8,0,0,-math.pi/2): berm(p,2.6,1.4,1.1,-.6,seed=4); boards(p,1.25,1.05,.0,1)
    p.save(ao=1.1,grad=.12)
    p=Piece('berm',305); berm(p,4.2,2.6,.85,seed=2); p.save(ao=.6,grad=.1,ground=False)
    p=Piece('berm_small',306); berm(p,2.6,1.9,.5,seed=5,nu=6,nv=4); p.save(ao=.5,grad=.1,ground=False)
def bunkers():
    def logs(p,L,n,y,z0,z1,r=.13,col=W2):
        for k in range(n): z=z0+(k+.5)*(z1-z0)/n; p.tube([(-L/2-p.R.random()*.2,y,z),(L/2+p.R.random()*.2,y+p.R.normal(0,.02),z)],r*p.R.uniform(.9,1.08),6,col=j(p.R,col,.18),lay='bark')
    p=Piece('bunker',311); W,D,H=4.2,3.4,1.55
    for s in (-1,1):
        with p.at(s*W/2,0,0,s*math.pi/2): bagrow(p,6,5,0)
    with p.at(0,0,D/2): 
        for s in (-1,1):
            with p.at(s*1.45,0,0): bagrow(p,6,2,0)
        with p.at(0,0,0): bagrow(p,2,3,0)
        p.box(1.75,.75,.1,y=.55,col='#221a20',lay='plain'); p.plank((-1.0,1.32,.12),(1.0,1.32,.12),.18,.22,col=W1); 
        for x in (-.92,0,.92): p.rod((x,.4,.10),(x,1.35,.10),.075,n=6,col=W2,lay='bark')
    logs(p,W+.8,10,H+.10,-D/2-.1,D/2+.45)
    with p.at(0,H+.18,0): p.grid(8,6,lambda u,v:[(u-.5)*(W+.7),.62*(math.sin(math.pi*u)*math.sin(math.pi*v))**.5*(1+.1*math.sin(u*11+v*5)),(v-.5)*(D+.5)],col=SO,lay='soil',uvk=(2,1.6),ang=70,closed=False,cf=lambda u,v:mix(SO,SO3,.2+.4*math.sin(u*9+v*6)),out=1)
    for x,z,r in ((-1.5,1.35,.1),(-.75,1.45,-.1),(0,1.42,.05),(.75,1.45,.0),(1.5,1.35,-.1)): 
        with p.at(x,H+.42,z,r): p.blob(.34,.15,.21,7,3,pw=.66,noise=.06,col=j(p.R,BAG,.13),lay='burlap',uv=1.3)
    with p.at(0,0,-D/2-.2): berm(p,W+1.4,2.6,H+.3,-.2,seed=3)
    p.save(ao=1.6,grad=.12)
    p=Piece('dugout',312)       # 비탈에 뚫은 굴 입구
    with p.at(0,0,-1.0): p.grid(9,6,lambda u,v:[(u-.5)*5.2,2.35*math.sin(math.pi*u)**.7*(1-v)**.8-.1,-1.6+3.0*v if abs(u-.5)>.17 else min(-1.6+3.0*v,.35)],col=SO,lay='soil',uvk=(2,1.2),ang=70,closed=False,cf=lambda u,v:mix(SO,SO3,.2+.4*math.sin(u*9+v*6)),out=1)
    p.box(1.3,1.75,.1,y=0,col='#1d161c',lay='plain'); 
    for s in (-1,1): p.rod((s*.75,-.1,.06),(s*.72,1.9,.06),.13,n=7,col=W2,lay='bark')
    p.tube([(-1.1,1.88,.08),(1.1,1.92,.08)],.15,7,col=W2,lay='bark')
    for s in (-1,1):
        with p.at(s*1.45,0,.35,-s*.25): bagrow(p,5,2,0)
    with p.at(0,2.02,.1): bagrow(p,1,4,0)
    p.save(ao=1.6,grad=.12)
    p=Piece('pillbox',313)      # 콘크리트 토치카
    p.box(4.0,2.0,3.2,bev=.22,y=-.3,taper=(.92,.92),col='#9b949c',lay='concrete',uv=.4); p.box(4.6,.42,3.8,bev=.12,y=1.62,taper=(.94,.94),col='#aaa2a8',lay='concrete',uv=.4)
    with p.at(0,.95,1.50): p.box(1.9,.34,.12,col='#1d161c',lay='plain'); p.plank((-1.05,.40,.06),(1.05,.40,.06),.14,.10,col='#8a838c',lay='concrete',grain=None)
    for x,z,r in ((-2.2,1.4,.6),(2.3,1.3,-.5),(2.5,.6,-1.2)): 
        with p.at(x,0,z,r): bagrow(p,3,2,0)
    p.save(ao=1.4,grad=.12)
    p=Piece('mortar_pit',314); bagrow(p,3,13,6.0); p.save(ao=.7)
def woods():
    for i,(h,l) in enumerate(((2.6,.12),(1.7,-.2),(3.4,.05))):      # 포탄에 부러진 나무
        p=Piece('snag'+str(i),321+i); r=.30-.04*(i==1); p.tube([(0,-.3,0),(l*.3,h*.45,.02),(l,h*.82,.04)],[r*1.25,r*.92,r*.80],8,col='#5a4640',lay='bark',cap=False,noise=.05)
        for k in range(8): a=k/8*6.283; q=p.R.uniform(.12,.75); x,z=l+math.cos(a)*r*.62,.04+math.sin(a)*r*.62; p.rod((x,h*.74,z),(x+math.cos(a)*.05,h*.82+q,z+math.sin(a)*.05),r*.34,.01,n=4,col=j(p.R,['#c79c70','#8d6a50','#a87f5b'][k%3],.12),lay='wood')
        for k in range(3): a=k*2.1+i; y=h*(.30+.16*k); p.rod((l*.4,y,0),(l*.4+math.cos(a)*.55,y+.35,math.sin(a)*.55),.075,.02,n=5,col='#5a4640',lay='bark')
        for k in range(4): a=k*1.57+.4; p.rod((math.cos(a)*r*.6,.14,math.sin(a)*r*.6),(math.cos(a)*r*2.5,-.12,math.sin(a)*r*2.5),r*.42,.04,n=5,col='#524039',lay='bark')
        p.save(ao=.9,grad=.10)
    p=Piece('trunk_down',324); p.tube([(-2.2,.24,.1),(-.6,.26,0),(1.0,.22,-.05),(2.0,.20,-.05)],[.26,.23,.19,.15],8,col='#5a4640',lay='bark',noise=.05)
    for k in range(6): a=k*1.05; p.rod((-2.1,.24+math.sin(a)*.12,.1+math.cos(a)*.12),(-2.6-p.R.random()*.3,.24+math.sin(a)*.2,.1+math.cos(a)*.2),.07,.01,n=4,col='#b98d64',lay='wood')
    for x,a in ((-.9,.9),(.3,-1.2),(1.3,.7)): p.rod((x,.3,0),(x+.3,.3+abs(math.cos(a))*.6,math.sin(a)*.7),.06,.015,n=5,col='#5a4640',lay='bark')
    p.save(ao=.6)
def small():
    p=Piece('shells',331)       # 탄피 더미
    for k in range(26): x,z=p.R.normal(0,.34,2); a=p.R.random()*6.28; y=.06+max(0,.16-.2*math.hypot(x,z)); p.rod((x-math.cos(a)*.16,y,z-math.sin(a)*.16),(x+math.cos(a)*.16,y+p.R.normal(0,.03),z+math.sin(a)*.16),.045,.042,n=6,col=j(p.R,'#c99c48',.14),lay='metal')
    p.save(ao=.3)
    p=Piece('stretcher',332); [p.rod((s*.27,.16,-1.05),(s*.27,.16,1.05),.03,n=5,col=W1) for s in (-1,1)]; p.grid(2,5,lambda u,v:[(u-.5)*.54,.16-.05*math.sin(math.pi*u),(v-.5)*1.7],thick=.02,col='#8d8a5f',lay='canvas',uvk=(.5,1.5)); [p.rod((s*.27,.16,q),(s*.27,0,q),.025,n=4,col=IR) for s in (-1,1) for q in (-.7,.7)]; p.save(ao=.3)
    p=Piece('ladder',333); [p.rod((s*.24,-.1,.0),(s*.21,2.3,-.35),.035,n=5,col=W1) for s in (-1,1)]; [p.rod((-.26,.2+k*.32,-.03-.05*k),(.26,.2+k*.32,-.03-.05*k),.026,n=4,col=W3) for k in range(7)]; p.save(ao=.2)
    p=Piece('radio',334); p.box(.95,.72,.5,col=W1,lay='wood',uv=1.2,bev=.02); 
    with p.at(0,.72,0): p.box(.62,.40,.30,bev=.02,col=OL,lay='metal'); p.pane(.5,.26,.156,.07,'plain','#4a4a3c'); [p.rod((x,.24,.15),(x,.24,.19),.035,n=7,col=IR2) for x in (-.16,0,.16)]; p.rod((.27,.4,-.1),(.30,2.0,-.12),.012,.006,n=4,col=IR,out=0)
    p.save(ao=.4)
    p=Piece('flare_pole',335); p.rod((0,-.2,0),(.03,1.5,0),.05,n=6,col=W2,lay='bark'); p.lathe([[.13,1.40,IR],[.15,1.62,IR2],[.0,1.60,'#ffb04a']],8,lay='metal'); p.save(ao=.2)
    p=Piece('wire_tangle',336)      # 겹 철조망: 말뚝 넷과 느슨한 고리
    for x,z in ((-1.7,-.6),(1.7,-.6),(-1.6,.6),(1.65,.65),(0,0)): p.rod((x,-.2,z),(x+p.R.normal(0,.05),1.05,z+p.R.normal(0,.05)),.04,n=5,col=IR,lay='metal')
    for z,y,r in ((-.35,.40,.40),(.35,.40,.40),(0,.85,.34)):
        n=6; m=n*8; q=[(-1.9+3.8*i/m+.06*math.cos(i/m*n*6.283),y+math.sin(i/m*n*6.283)*r,z+math.cos(i/m*n*6.283)*r) for i in range(m+1)]; p.tube(q,.014,3,cap=False,col=IR,out=0,closed=False)
        for i in range(2,m,4): c=np.array(q[i]); d=p.R.normal(0,1,3); d/=np.linalg.norm(d); e=np.cross(d,[0,1,.3]); e/=np.linalg.norm(e); p.add([c-d*.07,c+e*.016,c+d*.07,c-e*.016],[[0,1,2,3]],col=IR2,closed=False,out=0)
    p.save(ao=.4)
    # 눈 더미와 얼음 조각
    SN,SN2='#eef3ff','#c6d3f2'
    for i,(w,h,d) in enumerate(((3.4,.75,2.4),(2.0,.5,1.6),(5.2,1.1,3.2))):
        p=Piece('drift'+str(i),341+i); s=p.R.random()*9
        def fn(u,v): X,Z=(u-.5)*2,(v-.5)*2; r=min(1,math.hypot(X,Z)); return [X*w/2*(1-.25*abs(Z)**2),-.10+(h+.10)*max(0,1-r**2)**1.1*(1+.14*math.sin(u*9+s)),Z*d/2*(1-.25*abs(X)**2)+.25*h*max(0,1-r)]
        p.grid(9,7,fn,lay='snow',uvk=(w*.3,d*.3),col=SN,ang=80,closed=False,cf=lambda u,v:mix(SN,SN2,.25*v),out=.35); p.save(ao=.5,grad=.04,ground=False)
    p=Piece('ice_shards',344)
    for k in range(7):
        a=p.R.random()*6.28; r=.2+.9*p.R.random(); q=p.R.uniform(.35,.95)
        with p.at(math.cos(a)*r,-.12,math.sin(a)*r,p.R.random()*6,p.R.normal(0,.35),p.R.normal(0,.35)): p.hull(np.array([[-.36,0,-.10],[.38,0,-.08],[.30,q*.9,-.05],[-.22,q,-.06],[-.36,0,.09],[.36,0,.10],[.28,q*.88,.06],[-.20,q*.96,.07]])*p.R.uniform(.8,1.3),bev=.03,col=j(p.R,'#a9cfe8',.1),lay='snow',hi=.3)
    p.save(ao=.3,grad=.1)
    p=Piece('ice_ridge',345)
    for k in range(9):
        x=-1.8+k*.45; q=p.R.uniform(.25,.7)
        with p.at(x,-.1,p.R.normal(0,.12),p.R.normal(0,.5),p.R.normal(.35,.2),p.R.normal(0,.2)): p.box(.6,q,.13,bev=.03,jit=.05,col=j(p.R,'#b4d6ec',.1),lay='snow',hi=.35)
    p.save(ao=.3,grad=.1)
def signs():
    import k_house; k_house.jige()
    p=Piece('board_mine',338); [p.rod((s*.62,-.3,0),(s*.60,1.25,0),.045,n=5,col=W2,lay='bark') for s in (-1,1)]
    with p.at(0,.92,.05,0,0,p.R.normal(0,.03)): p.sign('지뢰 위험',1.30,.42,lay='wood',col='#e8dcc4',ink='#a8392e') if 'ink' in p.sign.__code__.co_varnames else p.sign('지뢰 위험',1.30,.42)
    p.save(ao=.3)
def build(): trenches(); bunkers(); woods(); small(); signs()
