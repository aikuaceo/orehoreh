# M1903 스프링필드 계열. a4: 저격형(짧은 2.5배 조준경, 레드필드 받침), a1: 유너틀 8배(해병).  단위 인치 → I 배
from kit import *
def interp(tab,ys):
    t=np.array(tab,float); from numpy import interp as f
    # 부드러운 보간(단조 3차)
    from scipy.interpolate import PchipInterpolator as P
    return np.stack([P(t[:,0],t[:,k])(ys) for k in range(1,t.shape[1])],1)
def stock(variant):
    # y, 반폭, 위, 아래, 위지수, 아래지수
    T=[(-12.72,.80,-1.70,-6.35,2.6,2.8),(-11.5,.86,-1.62,-5.92,2.5,2.7),(-9.5,.86,-1.45,-5.18,2.4,2.6),(-7.5,.82,-1.28,-4.45,2.3,2.5),(-6.2,.78,-1.13,-3.98,2.25,2.4),(-5.4,.75,-1.02,-3.70,2.2,2.3),(-4.9,.735,-.96,-3.52,2.2,2.2),(-4.55,.73,-.93,-3.36,2.15,2.2),(-4.25,.725,-.92,-3.21,2.1,2.15),(-3.95,.72,-.88,-3.06,2.1,2.1),(-3.6,.715,-.80,-2.86,2.1,2.1),(-3.2,.715,-.69,-2.62,2.1,2.1),(-2.7,.73,-.56,-2.36,2.2,2.2),(-2.1,.76,-.42,-2.14,2.4,2.3),(-1.5,.81,-.31,-1.98,2.8,2.6),(-.8,.87,-.20,-1.86,3.4,3.0),(0,.92,-.12,-1.78,4.2,3.4),(1,.945,-.06,-1.74,5.0,3.6),(2.5,.955,-.03,-1.72,5.5,3.7),(4.5,.955,-.02,-1.70,5.5,3.7),(6,.95,-.01,-1.66,5.2,3.5),(7.2,.93,.02,-1.60,4.8,3.2),(8.4,.90,.06,-1.52,4.4,2.9),(10,.86,.09,-1.42,4.0,2.7),(12.5,.80,.10,-1.30,3.8,2.55),(15,.755,.11,-1.19,3.6,2.5),(17.5,.72,.11,-1.10,3.6,2.45),(19.4,.70,.11,-1.03,3.6,2.4),(22,.655,.10,-.94,3.6,2.4),(24.5,.61,.09,-.87,3.6,2.4),(26.6,.575,.08,-.82,3.6,2.4),(27.9,.56,.07,-.80,3.6,2.4)]
    ys=np.concatenate([np.linspace(-12.72,-6.2,11),np.linspace(-5.7,-2.4,12),np.linspace(-2.1,1.2,8),np.linspace(2.4,8,7),np.linspace(9.4,27.9,13)]); A=interp(T,ys); secs=[]
    for y,(w,zt,zb,et,eb) in zip(ys,A):
        s=superell(w*I,zt*I,zb*I,32,et,eb,y=y*I)
        # 개머리 위(볼 닿는 곳)는 위로 갈수록 좁다
        if y<-3.6:
            k=min(1,(-3.6-y)/1.2); z=(s[:,2]-zb*I)/((zt-zb)*I); s[:,0]*=1-k*.26*np.clip(z-.35,0,1)
        secs.append(s)
    # 총열 옆: 손가락 홈(a1)
    if variant=='a1':
        for y,s in zip(ys,secs):
            if 9<y<17: pass
    dens=[1.0]*len(ys); cut1,cut2=np.searchsorted(ys,-6.0),np.searchsorted(ys,8.2)
    o=[loft('butt',secs[:cut1+1],'walnut',.45,60,cap1=False),loft('grip',secs[cut1:cut2+1],'walnut',1.45,60,cap0=False,cap1=False),loft('fore',secs[cut2:],'walnut',1.0,60,cap0=False)]
    return o
def build(variant='a4'):
    reset(); st=stock(variant)
    # 약실 윗면 홈: 쇠가 앉을 자리(총열 홈은 덮개에 가려 생략). 노리쇠 손잡이가 내려오는 홈
    cut=box('hn',(1.2*I,.62*I,1.0*I),(1.05*I,.95*I,-.12*I),.10*I,3,register=False,mat='walnut'); boolean(st[1],cut)
    # 개머리판(쇠)
    ys=[-12.78,-12.72]; from math import sin,cos
    bp=[superell(.80*I,-1.70*I,-6.35*I,32,2.6,2.8,y=-12.72*I),superell(.80*I,-1.70*I,-6.35*I,32,2.6,2.8,y=-12.80*I),superell(.74*I,-1.78*I,-6.27*I,32,2.6,2.8,y=-12.86*I)]
    loft('buttplate',bp,'park',.35,40)
    # 윗덮개(나무)
    hg=[];Y=[7.55,7.7,8.6,10,12,14,16.5,18.9,19.35,22,24.5,26.6,27.0]; h0=7.55
    if variant=='a1': h0=10.75; Y=[10.75,10.9,12,14,16.5,18.9,19.35,22,24.5,26.6,27.0]
    for y in Y:
        r=np.interp(y,[7.5,9,12,19,27],[.815,.80,.735,.66,.585]); r*= .97 if y in(h0,27.0) else 1; lo=np.interp(y,[7.5,27],[.02,.07]); a0=math.asin(min(.9,lo/r)); s=[]
        for t in np.linspace(a0,math.pi-a0,17): s.append((math.cos(t)*r*1.03*I,y*I,math.sin(t)*r*I))
        ri=r-.17
        for t in np.linspace(math.pi-a0,a0,9): s.append((math.cos(t)*ri*I,y*I,max(lo,math.sin(t)*ri)*I))
        hg.append(np.array(s))
    loft('handguard',hg,'walnut',1.15,50)
    # 총열
    lathe('barrel',[(7.2*I,.60*I),(8.7*I,.585*I),(9.3*I,.52*I),(12*I,.43*I),(20*I,.36*I),(30.2*I,.312*I),(30.62*I,.31*I),(30.72*I,.285*I),(30.75*I,.25*I),(30.74*I,.19*I),(30.6*I,.155*I),(30.0*I,.15*I)],22,mat='park',dens=.95,cap0=False)
    # 약실 고리(앞), 뒤 다리, 왼쪽 벽, 오른쪽 턱
    lathe('ring',[(5.8*I,.60*I),(5.84*I,.655*I),(7.36*I,.655*I),(7.42*I,.62*I),(7.43*I,.5*I)],28,mat='park',dens=1.4)
    ws=[]
    for y,zt in [(1.55,.02),(1.62,.24),(2.9,.30),(3.05,.20),(3.55,.20),(3.7,.33),(5.85,.36)]:
        ws.append(np.array([(-.70*I,y*I,-.35*I),(-.40*I,y*I,-.35*I),(-.40*I,y*I,(zt-.04)*I),(-.44*I,y*I,zt*I),(-.62*I,y*I,zt*I),(-.69*I,y*I,(zt-.10)*I)]))
    loft('wallL',ws,'park',1.5,30)
    wr=[]
    for y,zt in [(1.3,-.10),(2.9,-.05),(5.85,-.04)]:
        wr.append(np.array([(.40*I,y*I,-.35*I),(.70*I,y*I,-.35*I),(.69*I,y*I,(zt-.07)*I),(.62*I,y*I,zt*I),(.42*I,y*I,zt*I)]))
    loft('wallR',wr,'park',1.3,30)
    # 뒤 다리(무지개꼴)
    br=[]
    for y,r in [(1.62,.60),(1.68,.655),(2.86,.655),(2.92,.60)]:
        s=[(math.cos(t)*r*I,y*I,math.sin(t)*r*I) for t in np.linspace(-.25,math.pi+.25,19)]+[(math.cos(t)*.37*I,y*I,math.sin(t)*.37*I) for t in np.linspace(math.pi+.25,-.25,13)]; br.append(np.array(s))
    loft('bridge',br,'park',1.5,35)
    # 꼬리(탱)
    tg=[]
    for y,w,z in [(1.65,.60,.02),(.6,.56,-.03),(-.4,.48,-.105),(-1.1,.38,-.20),(-1.50,.30,-.265),(-1.72,.21,-.305),(-1.84,.10,-.33)]:
        tg.append(np.array([(-w*I,y*I,(z-.4)*I),(w*I,y*I,(z-.4)*I),(w*I,y*I,(z-.055)*I),((w-.05)*I,y*I,(z-.012)*I),(.3*w*I,y*I,z*I),(-.3*w*I,y*I,z*I),((-w+.05)*I,y*I,(z-.012)*I),(-w*I,y*I,(z-.055)*I)]))
    loft('tang',tg,'park',1.5,30); lathe('tangscrew',[(0,.13*I),(.03*I,.13*I),(.045*I,.10*I)],14,(0,-1.30*I,-.262*I),(0,-.22,1),mat='bright',dens=1.3,cap0=False)
    # 급탄 바닥(윗면에서 들여다보이는 곳)과 아래 방아쇠울
    box('follower',(.62*I,3.0*I,.12*I),(.02*I,4.3*I,-.42*I),.03*I,2,mat='bright',dens=.9)
    box('wellL',(.05*I,3.3*I,.5*I),(-.37*I,4.3*I,-.45*I),0,mat='park',dens=.5); box('wellR',(.05*I,3.3*I,.5*I),(.38*I,4.3*I,-.45*I),0,mat='park',dens=.5)
    g=[(y*I,z*I) for y,z in [(6.35,-1.62),(6.35,-1.74),(2.35,-1.84),(1.95,-2.02),(1.55,-2.55),(1.05,-2.86),(.2,-2.98),(-.75,-2.86),(-1.25,-2.52),(-1.5,-2.1),(-1.9,-1.98),(-3.1,-2.52),(-3.1,-2.44),(-1.95,-1.86),(-1.38,-1.96),(-1.12,-2.45),(-.68,-2.74),(.2,-2.86),(.98,-2.75),(1.42,-2.46),(1.75,-1.98),(1.95,-1.72)]]
    extrude('guard',g[::-1],.56*I,'yz',0,.035*I,2,mat='park',dens=.8)
    # 방아쇠
    tr=[]
    for y,z,w in [(.10,-1.6,.10),(.06,-1.85,.12),(-.02,-2.1,.13),(-.05,-2.35,.13),(0,-2.55,.12),(.08,-2.68,.09)]:
        tr.append(np.array([(-w*I,(y-.02)*I,z*I),(0,(y-.075)*I,z*I),(w*I,(y-.02)*I,z*I),(w*I,(y+.08)*I,z*I),(-w*I,(y+.08)*I,z*I)]))
    loft('trigger',tr,'bright',1.2,50,node='trigger')
    # 노리쇠 몸통 + 손잡이
    lathe('boltbody',[(.45*I,.345*I),(.5*I,.352*I),(5.9*I,.352*I),(5.95*I,.33*I)],20,mat='bright',dens=1.3,node='bolt')
    ex=[np.array([(math.cos(t)*r*I,y*I,math.sin(t)*r*I) for r,t in [(.35,.55),(.35,-.10),(.43,-.05),(.44,.22),(.43,.5)]]) for y in (1.4,3.4,5.7)]; loft('extractor',ex,'bright',1.2,40,node='cock'); lathe('exring',[(3.0*I,.36*I),(3.02*I,.405*I),(3.42*I,.405*I),(3.44*I,.36*I)],20,mat='bright',dens=1.2,cap0=False,cap1=False,node='cock')
    root=[(.10,.98,.05),(.42,.98,-.02),(.68,.96,-.16),(.92,.90,-.40),(1.12,.78,-.70),(1.26,.62,-.98),(1.33,.50,-1.18)]; R=[.26,.235,.20,.175,.155,.145,.15]
    tube('bolthandle',[(x*I,y*I,z*I) for x,y,z in root],[r*I for r in R],12,'bright',1.4,'bolt',flat=1.0)
    d=Vector((.22,-.36,-.62)).normalized(); c=Vector((1.44*I,.36*I,-1.44*I)); K=[]
    for k in range(9): a=-math.pi/2+math.pi*k/8; K.append((math.sin(a)*.375*I,max(1e-6,math.cos(a)*.365*I)))
    K[0]=(K[0][0],.0001); K[-1]=(K[-1][0],.0001); K=K[1:]; K[0]=(-.36*I,.15*I); lathe('boltknob',K,16,tuple(c),tuple(d),mat='bright',dens=1.4,node='bolt',cap0=False,cap1=False)
    # 노리쇠 뒤덮개 + 안전 손잡이 + 공이뭉치(돌지 않는다)
    lathe('sleeve',[(-.30*I,.30*I),(-.26*I,.385*I),(.12*I,.41*I),(.40*I,.41*I),(.46*I,.36*I)],22,mat='park',dens=1.5,node='cock')
    lathe('cockrod',[(-1.02*I,.235*I),(-.98*I,.25*I),(-.28*I,.25*I)],16,mat='bright',dens=1.4,node='cock',cap1=False)
    kn=[(-1.62*I,.20*I),(-1.60*I,.285*I),(-1.52*I,.325*I)]
    for i in range(4): y=-1.46+i*.10; kn+=[(y*I,.325*I),((y+.03)*I,.30*I),((y+.06)*I,.30*I),((y+.07)*I,.325*I)]
    kn+=[(-1.05*I,.32*I),(-1.0*I,.25*I)]; lathe('cockpiece',kn,20,mat='bright',dens=1.5,node='cock',cap1=False)
    lathe('safepin',[(-.55*I,.10*I),(-.52*I,.135*I),(.05*I,.135*I)],12,(-.05*I,0,.44*I),mat='bright',dens=1.3,node='cock')
    sf=[(-.05,.42),(.10,.46),(.14,.62),(.06,.86),(-.10,1.0),(-.34,1.02),(-.44,.93),(-.40,.78),(-.22,.62),(-.16,.47)]
    extrude('safety',[(x*I,z*I) for x,z in sf][::1],.13*I,'xz',-.32*I,.025*I,2,mat='bright',dens=1.5,node='cock'); move(PARTS[-1],rot=(0,-38,0),pivot=(-.05*I,0,.44*I))
    # 탄창 차단 손잡이(왼쪽)
    box('cutoff',(.10*I,.55*I,.36*I),(-.74*I,1.55*I,-.02*I),.035*I,2,mat='bright',dens=1.3,rot=(0,8,0)); lathe('cutpin',[(1.25*I,.10*I),(1.95*I,.10*I)],10,(-.68*I,0,-.18*I),mat='park',dens=1)
    # 띠쇠 두 개와 고리
    def band(name,y0,y1,yw,mat='park',extra=0):
        S=[]
        for y,g in [(y0,.0),(y0+.02,.035),(y1-.02,.035),(y1,.0)]:
            w=np.interp(y,[17.5,19.4,22,26.6,27.9],[.72,.70,.655,.575,.56]); r=np.interp(y,[12,19,27],[.735,.66,.585]); zb=np.interp(y,[17.5,19.4,22,26.6,27.9],[-1.10,-1.03,-.94,-.82,-.80]); s=[]
            for k in range(28):
                t=-math.pi/2+2*math.pi*k/28; c,q=math.cos(t),math.sin(t)
                if q>=0: x,z=c*(r*1.03+g),q*(r+g); x=math.copysign(max(abs(x),0),c); 
                else: x=math.copysign(abs(c)**(2/2.4),c)*(w+g); z=-abs(q)**(2/2.4)*(-zb+g)
                s.append((x*I,y*I,z*I))
            S.append(np.array(s))
        return loft(name,S,mat,1.1,35)
    band('bandlow',19.15,19.72,0); band('bandup',26.55,27.75,0)
    box('buttonlug',(.42*I,1.05*I,.36*I),(0,27.2*I,-.98*I),.04*I,2,mat='park',dens=.7); box('stackswivel',(.55*I,.14*I,.10*I),(0,26.75*I,-1.02*I),.03*I,1,mat='park',dens=.6)
    tube('swivlow',[(-.62*I,19.4*I,-1.10*I),(-.66*I,19.35*I,-1.32*I),(-.60*I,19.25*I,-1.50*I),(-.3*I,19.2*I,-1.56*I),(.3*I,19.2*I,-1.56*I),(.60*I,19.25*I,-1.50*I),(.66*I,19.35*I,-1.32*I),(.62*I,19.4*I,-1.10*I)],.075*I,8,'park',.8); box('swivlug',(.5*I,.36*I,.22*I),(0,19.42*I,-1.12*I),.04*I,2,mat='park',dens=.7)
    tube('swivbutt',[(-.62*I,-9.2*I,-5.02*I),(-.66*I,-9.1*I,-5.3*I),(-.55*I,-9.05*I,-5.46*I),(.55*I,-9.05*I,-5.46*I),(.66*I,-9.1*I,-5.3*I),(.62*I,-9.2*I,-5.02*I)],.075*I,6,'park',.3)
    # 조준경
    if variant=='a4': scope_short()
    else: scope_unertl(); rear_sight(); front_sight()
    # 실탄 (.30-06)
    cartridge()
    # 멜빵(천)
    pth=[(0,19.2,-1.52),(.02,17.6,-1.98),(.06,14.5,-2.66),(.10,11.0,-3.26),(.12,7.0,-3.86),(.10,3.0,-4.42),(.06,-1.0,-4.92),(.02,-5.0,-5.33),(0,-7.6,-5.49),(0,-9.05,-5.42)]
    from scipy.interpolate import CubicSpline as CS
    t=np.linspace(0,1,len(pth)); q=CS(t,np.array(pth))(np.linspace(0,1,34)); wd=[(1,0,.10*math.sin(k/33*7)) for k in range(34)]
    ribbon('sling',[(x*I,y*I,z*I) for x,y,z in q],1.15*I,.10*I,wd,'canvas' if variant=='a4' else 'leather',.62,'body',70)
    if variant=='a1':   # 두 겹 가죽끈과 놋쇠 갈고리, 고리
        q2=CS(t,np.array(pth))(np.linspace(.08,.62,22)); ribbon('sling2',[(x*I,y*I,(z-.13)*I) for x,y,z in q2],1.12*I,.09*I,(1,0,0),'leather',.62,'body',70)
        for yy in (6.4,10.2): 
            k=np.argmin(abs(q[:,1]-yy)); kx,ky,kz=q[k]; box('keeper%d'%int(yy),(1.30*I,.52*I,.36*I),(kx*I,ky*I,(kz-.06)*I),.05*I,2,mat='leather',dens=.8,rot=(12,0,0))
        k=np.argmin(abs(q[:,1]-1.6)); kx,ky,kz=q[k]
        for sx in(-1,1): tube('hook%d'%sx,[((kx+sx*.28)*I,(ky+dy)*I,(kz+dz)*I) for dy,dz in ((-.45,-.02),(-.30,.10),(.10,.11),(.34,.08),(.42,-.02))],.045*I,6,'brass',.9)
        box('hookpl',(.78*I,.30*I,.06*I),(kx*I,(ky-.38)*I,(kz+.06)*I),.015*I,1,mat='brass',dens=.9,rot=(12,0,0))
    box('slingloop',(1.34*I,.40*I,.24*I),(.05*I,15.4*I,-2.48*I),.05*I,2,mat='park' if variant=='a4' else 'brass',dens=.8,rot=(12,0,0))
    winter_wrap(variant)
    return PARTS
def wrap(name,y0,y1,prof,turns,w=1.5,th=.055,at=(0,0),phase=0,mat='cloth',dens=.75,node='wrap',seg=15,lift=.02,seed=1):
    """헝겊 띠를 나선으로 감는다. prof(y)->(반폭, 위, 아래, 지수) 인치. 감길 때마다 조금씩 두께와 폭이 다르다"""
    rs=np.random.RandomState(seed); n=int(seg*turns)+1; S=[]; jt=rs.randn(n+4,3)*.5; jt=(jt[:-4]+jt[1:-3]*1.5+jt[2:-2]*1.5+jt[3:-1])/2.5
    for i in range(n):
        t=i/(n-1); a=phase+t*turns*2*math.pi; yc=y0+(y1-y0)*t+.10*math.sin(a*.63+seed); ed=min(1,min(t,1-t)*turns/.30); hw=w/2*(1+.12*jt[i,0])*(.25+.75*ed); c,s_=math.cos(a),math.sin(a); row=[]
        for u,l in [(-1,-.2),(-.95,.55),(-.5,.80),(0,1.05),(.5,1.50),(.92,1.85),(1,1.45),(.93,1.0),(0,-.5)]:
            y=yc+u*hw+.06*jt[i,1]+.03*math.sin(a*3+u*2); W,zt,zb,e=prof(min(max(y,min(y0,y1)-.8),max(y0,y1)+.8)); zc=(zt+zb)/2; r=lift+th*l*(.8+.25*jt[i,2]*abs(u)); x=math.copysign(abs(c)**(2/e),c)*(W+r); z=zc+math.copysign(abs(s_)**(2/e),s_)*((zt-zb)/2+r); row.append(((at[0]+x)*I,y*I,(at[1]+z)*I))
        S.append(np.array(row))
    return loft(name,S,mat,dens,50,node)
def winter_wrap(variant):
    fore=lambda y: (np.interp(y,[8,12.5,17.5,19.4,24.5,27.9],[.90,.80,.735,.715,.63,.58]),np.interp(y,[8,12,19,27],[.83,.76,.69,.61]),np.interp(y,[8.4,12.5,17.5,19.4,24.5,27.9],[-1.52,-1.30,-1.10,-1.03,-.87,-.80]),2.7)
    wrap('wrapA',20.3,25.6,fore,4.2,1.65,seed=2); wrap('wrapB',13.6,16.9,fore,2.6,1.7,phase=2.2,seed=5)
    if variant=='a1':
        tb=lambda r: (lambda y: (r(y),r(y),-r(y),2.0)); c=(0,1.52); wrap('wrapC',9.6,12.6,tb(lambda y:.40),4.6,1.05,.045,c,1.0,dens=.9,seg=12,seed=3); wrap('wrapD',2.1,4.9,tb(lambda y:.40),4.4,1.0,.045,c,.4,dens=1.2,seg=12,seed=4)
    if variant=='a4':
        tb=lambda r: (lambda y: (r(y),r(y),-r(y),2.0)); c=(0,1.5)
        wrap('wrapC',8.95,10.5,tb(lambda y:.53),2.4,1.0,.045,c,1.0,dens=1.0,seg=14,seed=3); wrap('wrapD',-.15,.75,tb(lambda y: np.interp(y,[-.4,.05,.5,.95,1.4],[.66,.66,.575,.49,.44])),1.8,.85,.045,c,.4,dens=1.25,seg=14,seed=4)
    bt=lambda y: (np.interp(y,[-12.7,-9.5,-7.5,-6.2],[.84,.90,.86,.82]),np.interp(y,[-12.7,-9.5,-7.5,-6.2],[-1.66,-1.42,-1.25,-1.10]),np.interp(y,[-12.7,-9.5,-7.5,-6.2],[-6.35,-5.2,-4.47,-4.0]),2.5)
    wrap('wrapE',-10.6,-7.9,bt,2.3,1.7,dens=.55,seg=16,seed=6,phase=.8)
def rear_sight():
    """M1905 사다리 가늠자: 접힌 채로 조준경 아래에 남아 있다"""
    S=[]
    for y,r in [(7.46,.60),(7.52,.665),(7.95,.675),(8.0,.63),(10.35,.60),(10.42,.655),(10.70,.655),(10.76,.58)]: S.append((y*I,r*I))
    lathe('sightbase',S,26,mat='park',dens=1.2,cap0=False,cap1=False)
    base=[(y*I,z*I) for y,z in [(8.05,.55),(10.35,.55),(10.35,.70),(10.05,.755),(8.35,.80),(8.10,.78)]]; extrude('sightbed',base[::-1],.62*I,'yz',0,.03*I,2,mat='park',dens=1.2)
    for sx in(-1,1): box('leafrail%d'%sx,(.12*I,1.95*I,.085*I),(sx*.23*I,9.25*I,.835*I),.018*I,1,mat='bright',dens=1.2,rot=(-1.6,0,0))
    box('leafend',(.58*I,.20*I,.10*I),(0,10.22*I,.812*I),.02*I,1,mat='bright',dens=1.2); box('leafslide',(.66*I,.34*I,.13*I),(0,8.85*I,.855*I),.03*I,2,mat='bright',dens=1.3)
    for sx,l in ((1,.30),(-1,.16)): lathe('sightknob%d'%sx,[(0,.17*I),(.03*I,.20*I),(l*.75*I,.20*I),(l*I,.16*I)],16,(sx*.40*I,8.30*I,.70*I),(sx,0,0),mat='bright',dens=1.3,cap0=False)
def front_sight():
    lathe('fsband',[(28.95*I,.33*I),(28.98*I,.42*I),(30.05*I,.42*I),(30.08*I,.33*I)],18,mat='park',dens=.8,cap0=False,cap1=False); g=[(y*I,z*I) for y,z in [(29.0,.38),(30.0,.38),(30.0,.55),(29.9,.60),(29.1,.60),(29.0,.55)]]; extrude('fsbase',g[::-1],.30*I,'yz',0,.02*I,1,mat='park',dens=.8)
    b=[(y*I,z*I) for y,z in [(29.15,.58),(29.95,.58),(29.80,.93),(29.42,.96),(29.28,.88)]]; extrude('fsblade',b[::-1],.052*I,'yz',0,0,1,mat='park',dens=.8)
def scope_unertl(cx=0.0,cz=1.52,node='body'):
    """유너틀 8배: 길이 24인치의 가는 관, 큰 대물부, 표적용 받침 두 개와 눈금 손잡이"""
    a=(cx*I,0,cz*I); L=lambda n,p,seg=28,mat='blue',d=1.4,**k: lathe(n,[(y*I,r*I) for y,r in p],seg,a,mat=mat,dens=d,node=node,**{**dict(cap0=False,cap1=False),**k}); T=.378
    L('eyepiece',[(-1.72,.36),(-1.90,.42),(-1.94,.475),(-1.92,.515),(-1.80,.525),(-1.32,.525),(-1.28,.495),(-.10,.495),(-.05,.475),(.45,.475)],30,'blue',1.7)
    kr=[(.45,.475)]
    for i in range(6): y=.47+i*.085; kr+=[(y,.545),(y+.045,.545),(y+.06,.522),(y+.075,.522)]
    kr+=[(.99,.545),(1.02,.50),(1.10,.46),(1.45,.42),(1.80,T)]; L('eyelock',kr,30,'blue',1.6)
    L('utube',[(1.80,T),(18.75,T)],24,'blue',1.05)
    L('stopring',[(8.75,T),(8.76,.52),(8.82,.545),(9.10,.545),(9.16,.52),(9.17,T)],26,'park',1.3); lathe('stopscrew',[(0,.07*I),(.09*I,.07*I),(.10*I,.05*I)],10,(cx*I,8.96*I,(cz+.52)*I),(0,0,1),mat='bright',dens=1.2,node=node,cap0=False)
    L('objbell',[(18.6,T),(18.72,.40),(19.75,.665),(19.95,.70),(20.10,.70)],30,'blue',1.0)
    kr=[(20.10,.70)]
    for i in range(7): y=20.12+i*.095; kr+=[(y,.775),(y+.05,.775),(y+.065,.748),(y+.085,.748)]
    kr+=[(20.80,.775),(20.84,.72)]; L('objring',kr,34,'park',1.0); L('objtube',[(20.84,.72),(22.55,.72),(22.62,.745),(22.90,.745),(22.95,.72),(22.93,.67),(22.2,.655),(21.9,.60)],32,'blue',.9)
    # 등줄기(앞받침이 미끄러지는 홈쇠)
    box('rib',(.16*I,6.2*I,.09*I),(cx*I,13.4*I,(cz+T+.012)*I),.015*I,1,mat='blue',dens=1.0,node=node)
    def mount(n,y,knobs):
        base=[(q*I,z*I) for q,z in [(y-.62,.56),(y+.62,.56),(y+.62,.76),(y+.52,.83),(y-.52,.83),(y-.62,.76)]]; extrude(n+'base',base[::-1],.40*I,'yz',cx*I,.02*I,1,mat='park',dens=1.3,node=node)
        box(n+'shoe',(.66*I,.62*I,.26*I),(cx*I,y*I,.93*I),.04*I,2,mat='blue',dens=1.4,node=node); lathe(n+'clamp',[(-.46*I,.09*I),(-.44*I,.14*I),(-.36*I,.14*I),(-.35*I,.08*I),(.36*I,.08*I),(.37*I,.19*I),(.41*I,.215*I),(.52*I,.215*I),(.55*I,.18*I)],18,(cx*I,y*I,.90*I),(1,0,0),mat='bright',dens=1.3,node=node)
        S=[]
        for q,o in ((-.17,-.03),(-.15,0),(.15,0),(.17,-.03)):   # 네모난 고리: 바깥은 둥근 네모, 안은 빈 원
            out=superell((.60+o)*I,(cz+.62+o)*I,(cz-.62-o)*I,32,3.4,3.4,cx=cx*I,y=(y+q)*I); S.append(out)
        inn=[]
        for q in (.17,-.17): inn.append(np.array([(cx*I+math.cos(t)*.44*I,(y+q)*I,cz*I+math.sin(t)*.44*I) for t in [-math.pi/2+2*math.pi*k/32 for k in range(32)]]))
        S+=inn+[S[0]]; loft(n+'ring',S,'blue',1.5,35,node,cap0=False,cap1=False); lathe(n+'plunger',[(0,.15*I),(.30*I,.15*I),(.32*I,.11*I),(.46*I,.09*I)],14,((cx-.42)*I,y*I,(cz-.44)*I),(-.72,0,-.70),mat='blue',dens=1.3,node=node,cap0=False)
        if knobs:
            for ax,at in (((0,0,1),(cx*I,y*I,(cz+.60)*I)),((1,0,0),((cx+.58)*I,y*I,cz*I))):
                P=[(0,.17),(.02,.20),(.34,.20),(.35,.19),(.36,.265),(.40,.285),(.66,.285),(.68,.262)]
                for i in range(4): z=.69+i*.06; P+=[(z,.30),(z+.03,.30),(z+.045,.28)]
                P+=[(.94,.30),(.98,.27),(1.0,.12)]; lathe(n+'knob%d'%(ax[0]),[(l*I,r*I) for l,r in P],26,at,ax,mat='bright' if False else 'park',dens=1.7,node=node,cap0=False)
        else:
            for ax,at in (((0,0,1),(cx*I,y*I,(cz+.60)*I)),((1,0,0),((cx+.58)*I,y*I,cz*I))): lathe(n+'scr%d'%(ax[0]),[(0,.11*I),(.10*I,.11*I),(.12*I,.07*I)],14,at,ax,mat='bright',dens=1.2,node=node,cap0=False)
    mount('mr',6.55,True); mount('mf',13.75,False)
    lens('lensR',a,-1.62*I,.42*I,-1,.10*I,node); lens('lensF',a,22.1*I,.60*I,1,.12*I,node)
def scope_short(cx=0.0,cz=1.50,dy=0.0,mount=True,node='body'):
    """M84 형 2.2~2.5배 조준경: 고무 눈받이, 짧은 몸통, 상자형 조절부"""
    a=(cx*I,dy*I,cz*I); L=lambda n,p,seg=28,mat='blue',d=1.5,**k: lathe(n,[(y*I,r*I) for y,r in p],seg,a,mat=mat,dens=d,node=node,**k)
    rb=[(-1.05,.50),(-1.75,.565),(-1.98,.60),(-2.08,.655),(-2.12,.70),(-2.08,.735),(-1.98,.735),(-1.88,.70)]
    for i in range(5): y=-1.80+i*.17; rb+=[(y,.695),(y+.03,.735),(y+.09,.735),(y+.12,.695)]
    rb+=[(-.90,.70),(-.80,.68),(-.74,.655)]
    L('eyecup',rb,30,'rubber',1.7,cap0=False,cap1=False)
    L('eyetube',[(-.98,.47),(-1.0,.52)],28,'black',.8,cap0=False,cap1=False)
    L('eyebell',[(-.80,.60),(-.74,.655),(-.40,.655),(-.38,.635),(-.30,.635),(-.28,.655),(.05,.655),(.10,.63),(.50,.565),(.95,.48),(1.15,.445),(1.4,.4375)],30,'blue',1.6,cap0=False,cap1=False)
    # 초점 고리(깔쭉이)
    kr=[(1.42,.4375),(1.44,.50),(1.50,.515),(1.74,.515),(1.80,.50),(1.82,.4375)]; L('focus',kr,30,'park',1.4,cap0=False,cap1=False)
    L('tube',[(1.40,.4375),(3.62,.4375)],26,'blue',1.4,cap0=False,cap1=False); L('tube2',[(5.38,.4375),(8.6,.4375)],26,'blue',1.2,cap0=False,cap1=False)
    L('hood',[(8.55,.4375),(8.60,.52),(8.66,.54),(8.95,.54),(9.0,.525),(10.9,.525),(10.98,.545),(11.10,.545),(11.14,.52),(11.12,.485),(10.4,.48),(9.9,.42)],28,'blue',1.0,cap0=False,cap1=False)
    # 조절부 상자
    hb=[]
    for y,w,zt,zb in [(3.60,.44,.44,-.44),(3.66,.56,.58,-.50),(3.80,.60,.62,-.52),(5.20,.60,.62,-.52),(5.34,.56,.58,-.50),(5.40,.44,.44,-.44)]: hb.append(superell(w*I,(cz+zt)*I,(cz+zb)*I,24,3.6,3.2,cx=cx*I,y=(y+dy)*I))
    loft('turretbox',hb,'blue',1.5,38,node=node)
    def knob(n,at,ax,h=.52,r=.40):
        P=[(0,r+.05),(.06,r+.05),(.08,r-.02),(.12,r-.02)]; 
        for i in range(3): z=.13+i*.085; P+=[(z,r),(z+.03,r+.018),(z+.055,r+.018),(z+.075,r)]
        P+=[(h-.10,r),(h-.04,r-.03),(h,r-.09)]; return lathe(n,[(l*I,q*I) for l,q in P],26,at,ax,mat='park',dens=1.6,node=node,cap0=False)
    k1=knob('elev',(cx*I,(4.5+dy)*I,(cz+.60)*I),(0,0,1)); box('elevslot',(.34*I,.07*I,.03*I),(cx*I,(4.5+dy)*I,(cz+1.115)*I),0,mat='black',dens=1.4,rot=(0,0,25),node=node)
    k2=knob('wind',((cx+.58)*I,(4.5+dy)*I,cz*I),(1,0,0),.46,.36)
    # 왼쪽 막음 나사
    lathe('leftcap',[(0,.24*I),(.05*I,.24*I),(.07*I,.20*I)],18,((cx-.60)*I,(4.5+dy)*I,cz*I),(-1,0,0),mat='park',dens=1.4,node=node,cap0=False)
    if mount:
        base=[(y*I,z*I) for y,z in [(1.95,.60),(7.35,.60),(7.42,.70),(7.38,.86),(5.95,.90),(5.80,.80),(5.2,.755),(3.4,.755),(3.1,.80),(2.95,.88),(1.98,.88),(1.90,.70)]]; extrude('base',base[::-1],.62*I,'yz',0,.04*I,2,mat='park',dens=1.4,node=node)
        for i,y in enumerate((2.45,6.70)):
            lathe('sring%d'%i,[((y-.30)*I,.45*I),((y-.29)*I,.555*I),((y-.26)*I,.575*I),((y+.26)*I,.575*I),((y+.29)*I,.555*I),((y+.30)*I,.45*I)],28,(cx*I,0,cz*I),mat='park',dens=1.5,node=node,cap0=False,cap1=False)
            for s in(-1,1): box('ear%d%d'%(i,s),(.24*I,.46*I,.30*I),((cx+s*.60)*I,y*I,(cz)*I),.04*I,2,mat='park',dens=1.3,node=node)
            for s in(-1,1): lathe('earscrew%d%d'%(i,s),[(0,.095*I),(.05*I,.095*I),(.07*I,.07*I)],12,((cx+s*.60)*I,y*I,(cz+.15)*I),(0,0,1),mat='bright',dens=1.3,node=node,cap0=False)
            extrude('neck%d'%i,[(x*I,z*I) for x,z in [(-.36,.84),(.36,.84),(.30,cz-.38),(-.30,cz-.38)]],.50*I,'xz',y*I,.02*I,1,mat='park',dens=1.2,node=node)
        for s in(-1,1):
            lathe('windscrew%d'%s,[(0,.17*I),(.10*I,.17*I),(.12*I,.21*I),(.24*I,.21*I),(.27*I,.17*I)],18,(s*.30*I,2.45*I,.80*I),(s,0,0),mat='bright',dens=1.4,node=node,cap0=False)
    # 유리 두 장
    lens('lensR',a,-.90*I,.475*I,-1,.16*I,node); lens('lensF',a,10.35*I,.45*I,1,.10*I,node)
def lens(name,at,y,r,face,bulge,node='body'):
    P=[]; n=7
    for i in range(n): t=i/(n-1); P.append((face*(bulge*(1-t*t)),max(1e-6,t*r)))
    ob=lathe(name,[(y+p[0],p[1]) for p in P],28,at,mat='lens',dens=.2,cap0=False,cap1=False,node='lens'); 
    ob['face']=face; return ob
def cartridge(node='round'):
    c=[(-.02,.18),(0,.235),(.05,.236),(.06,.205),(.10,.205),(.12,.232),(1.90,.218),(2.08,.172),(2.44,.170),(2.45,.154),(2.62,.152),(2.85,.132),(3.05,.09),(3.17,.045),(3.20,.01)]
    lathe('round',[(y*I,r*I) for y,r in c],14,(.5,0,0),mat='brass',dens=.55,node=node)
META={'*':{}}
PIVOTS={'round':(.5,0,0),'trigger':(0,.30*I,-1.45*I)}
def paint(A,var):
    from paint import walnut,dents,steel,scratch_metal,rubber,weave,leather,plain,sst,cmix,np,fbm,noise
    y,x,z=A.p[:,1]/I,A.p[:,0]/I,A.p[:,2]/I; g=lambda c,w: np.exp(-((y-c)/w)**2)
    W=A.bymat('walnut'); grease=np.clip(1.0*g(-3.2,2.2)+.85*g(12.5,3.2)*(z<.35)+.30*g(3.5,3)*(z<-.6)+.5*g(-7,2.0)*(z>-2.2),0,1)
    walnut(A,W,grease,seed=0); dents(A,W,70,5,.00012,.30); k=A.scratches(W,130,(8,60),(1,1),9); A.col=cmix(A.col,(.20,.115,.062),k*.35); A.rough+=k*.08; A.hgt-=k*.00002
    k=A.scratches(W,70,(10,80),(1,2),19); A.col*=(1-.40*k)[:,None]; A.hgt-=k*.00003
    # 나무와 쇠가 맞닿는 곳: 기름 밴 검은 테
    s=A.bymat('park'); steel(A,s,seed=1,wear=.9); s=A.byname('barrel'); steel(A,s,(.045,.047,.044),.46,seed=2,turn=.6,wear=.9)
    s=A.bymat('blue'); steel(A,s,(.017,.019,.024),.33,worn=(.30,.30,.295),wear=.75,grain=.5,oil=.35,rust=.03,seed=4,turn=.35)
    s=A.bymat('bright'); steel(A,s,(.30,.292,.275),.33,worn=(.50,.49,.47),wear=.8,grain=.8,oil=.6,rust=.10,seed=6,turn=.8)
    s=A.byname('bolthandle','boltknob'); steel(A,s,(.085,.084,.078),.36,worn=(.46,.45,.43),wear=1.3,grain=.7,oil=.7,rust=.08,seed=7)
    s=A.bymat('brass'); steel(A,s,(.50,.33,.13),.30,worn=(.72,.52,.24),wear=.6,grain=.5,oil=.5,rust=.0,seed=8,turn=.5)
    rubber(A,A.bymat('rubber'),3); plain(A,A.bymat('black'),(.006,.006,.006),.7); plain(A,A.bymat('lens'),(.01,.01,.02),.1)
    M=A.bymat('park')|A.bymat('blue')|A.bymat('bright'); scratch_metal(A,M,420,3)
    if var=='a1': knob_marks(A)
    paint_cloth(A,A.bymat('cloth'))
    if var=='a1': leather(A,A.bymat('leather'),(.088,.036,.015),4,.8,.42)
    s=A.byname('sling') if var=='a4' else A.byname('__'); weave(A,s,(.082,.080,.044),.0011,3,(A.p[s][:,0]*1.0,np.hypot(A.p[s][:,1],A.p[s][:,2])))
def paint_cloth(A,s):
    """겨울 헝겊: 성긴 짜임, 접힌 결, 때"""
    from paint import weave,cmix,np,fbm
    weave(A,s,(.50,.50,.46),.0009,5,(np.arctan2(A.p[s][:,0],A.p[s][:,2]-.02)*.02,A.p[s][:,1]),.00006); P_=A.p[s]; fo=fbm(P_*np.array([1,3.2,1],np.float32),95,3,4); fo2=fbm(P_*np.array([1,2.2,1],np.float32),260,3,6); A.hgt[s]+=fo*.00045+fo2*.00012; d=np.clip(.35*fbm(P_,30,4,2)+(1-A.cav[s])*1.3+(1-A.ao[s])*.35-.10*fo,0,1); A.col[s]=cmix(A.col[s],(.155,.128,.088),d*.6)
def knob_marks(A):
    """눈금 손잡이의 흰 눈금"""
    from paint import cmix,np
    for nm,ax,at in (('mrknob0',2,(0,6.55*I,2.12*I)),('mrknob1',0,(.58*I,6.55*I,1.52*I))):
        s=A.byname(nm); q=A.p[s]-np.array(at); h=q[:,ax]/I; o=[k for k in(0,1,2) if k!=ax]; th=np.arctan2(q[:,o[1]],q[:,o[0]]); r=np.hypot(q[:,o[0]],q[:,o[1]])/I; f=(th/(2*np.pi)*25)%1; k=np.floor(th/(2*np.pi)*25)%5; m=(np.abs(f-.5)<.09)&(h>.40)&(h<.40+np.where(k==0,.20,.12))&(r>.26); n=(np.abs(q[:,o[0]])<.012*I)&(h>.05)&(h<.34); c=A.col[s]; c[m|n]=(.55,.54,.48); A.col[s]=c; R_=A.rough[s]; R_[m|n]=.6; A.rough[s]=R_; M_=A.metal[s]; M_[m|n]=0; A.metal[s]=M_
if __name__=='__main__':
    build('a4'); 
    for o in PARTS: finish_part(o)
    n={}
    for o in PARTS: n[o['node']]=n.get(o['node'],0)+tris(o)
    print(n,sum(n.values())); 
