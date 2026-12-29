# M1 개런드. 한 모형에 두 모습: 저격형 M1C(왼쪽으로 비켜 단 조준경, 끈으로 묶은 가죽 볼 받침, 나팔 소염기 = node 'sniper')와 보통 M1(가늠자). 단위 인치 → I 배
from kit import *
from m1903 import interp, wrap, scope_short
ST=[(-13.1,.79,-1.30,-6.42,2.6,2.8),(-12,.86,-1.22,-6.02,2.5,2.7),(-10,.87,-1.09,-5.28,2.4,2.6),(-8,.85,-.96,-4.68,2.3,2.5),(-6.8,.81,-.87,-4.36,2.25,2.4),(-6.0,.78,-.83,-4.20,2.2,2.3),(-5.3,.765,-.86,-4.08,2.2,2.2),(-4.7,.755,-.94,-3.88,2.15,2.2),(-4.1,.745,-.99,-3.55,2.1,2.15),(-3.6,.745,-.97,-3.20,2.1,2.1),(-3.1,.76,-.86,-2.88,2.1,2.1),(-2.6,.80,-.66,-2.64,2.3,2.2),(-2.1,.85,-.47,-2.50,2.6,2.4),(-1.4,.91,-.33,-2.40,3.2,2.8),(-.6,.965,-.23,-2.32,4.0,3.2),(.4,1.0,-.16,-2.24,4.8,3.5),(1.6,1.02,-.11,-2.17,5.2,3.6),(3,1.02,-.09,-2.10,5.5,3.6),(4.6,1.01,-.07,-2.02,5.5,3.5),(6,1.0,-.05,-1.93,5.2,3.4),(7.4,.97,.0,-1.82,4.6,3.1),(9,.93,.04,-1.72,4.2,2.8),(11,.88,.07,-1.60,4.0,2.6),(13,.83,.08,-1.49,3.8,2.5),(15,.79,.09,-1.40,3.6,2.45),(16.4,.765,.09,-1.34,3.6,2.4)]
def sect(y): return interp(ST,np.atleast_1d(y))[0]
def ring_at(y,g=0.,n=32): w,zt,zb,et,eb=sect(y); return superell((w+g)*I,(zt+g)*I,(zb-g)*I,n,et,eb,y=y*I)
def arch(name,ys,r_of,a_of,th,mat='walnut',dens=1.1,n=19,end=.965,smooth=50,node='body',xk=1.03):
    """총열을 덮는 나무 덮개: 각도 a_of(y) 부터 반대쪽까지의 활꼴 껍질"""
    S=[]
    for i,y in enumerate(ys):
        r=r_of(y)*(end if i in(0,len(ys)-1) else 1); a0=a_of(y); ri=r-th; S.append(np.array([(math.cos(t)*r*xk*I,y*I,math.sin(t)*r*I) for t in np.linspace(a0,math.pi-a0,n)]+[(math.cos(t)*ri*I,y*I,math.sin(t)*ri*I) for t in np.linspace(math.pi-a0,a0,n//2)]))
    return loft(name,S,mat,dens,smooth,node)
def build(variant='-'):
    reset(); ys=np.concatenate([np.linspace(-13.1,-6.8,11),np.linspace(-6.3,-2.6,13),np.linspace(-2.1,1.6,8),np.linspace(3,8,5),np.linspace(9.6,16.35,8)]); secs=[]
    for y in ys:
        s=ring_at(y); w,zt,zb,et,eb=sect(y)
        if y<-4.4: k=min(1,(-4.4-y)/1.4); z=(s[:,2]-zb*I)/((zt-zb)*I); s[:,0]*=1-k*.24*np.clip(z-.35,0,1)
        secs.append(s)
    c1,c2=np.searchsorted(ys,-6.2),np.searchsorted(ys,8.1)
    st=[loft('butt',secs[:c1+1],'walnut',.45,60,cap1=False),loft('grip',secs[c1:c2+1],'walnut',1.35,60,cap0=False,cap1=False),loft('fore',secs[c2:],'walnut',1.0,60,cap0=False)]
    loft('buttplate',[ring_at(-13.1,.0),superell(.79*I,-1.30*I,-6.42*I,32,2.6,2.8,y=-13.18*I),superell(.73*I,-1.38*I,-6.34*I,32,2.6,2.8,y=-13.24*I)],'park',.3,40)
    # ---- 총몸 ----
    L=lambda n,p,seg=24,mat='park',d=1.2,at=(0,0,0),ax=(0,1,0),**k: lathe(n,[(a*I,b*I) for a,b in p],seg,tuple(q*I for q in at),ax,mat=mat,dens=d,**{**dict(cap0=False,cap1=False),**k})
    B=lambda n,sz,at,bv=.03,seg=2,mat='park',d=1.2,rot=(0,0,0),**k: box(n,tuple(q*I for q in sz),tuple(q*I for q in at),bv*I,seg,mat=mat,dens=d,rot=rot,**k)
    # 뒤쪽 다리(가늠자 아래에서 개머리 쪽으로 흘러내리는 등)
    S=[superell(w*I,zt*I,-.50*I,28,e,4.0,y=y*I) for y,w,zt,e in [(-2.78,.34,-.50,2.2),(-2.70,.46,-.40,2.3),(-2.45,.58,-.20,2.4),(-2.05,.68,.10,2.6),(-1.75,.735,.31,2.8),(-1.55,.75,.39,3.0),(-.5,.76,.41,3.2),(.9,.76,.41,3.2),(1.48,.755,.41,3.2),(1.55,.73,.385,3.2)]]
    loft('heel',S,'park',1.7,40)
    # 앞 고리
    S=[superell(w*I,zt*I,-.45*I,28,2.7,4,y=y*I) for y,w,zt in [(5.86,.71,.55),(5.92,.755,.60),(7.05,.755,.60),(7.30,.74,.585),(7.36,.70,.55)]]; loft('ring',S,'park',1.4,40)
    # 왼쪽 벽, 오른쪽 턱, 탄창 안벽
    S=[np.array([(-.755*I,y*I,-.42*I),(-.42*I,y*I,-.42*I),(-.42*I,y*I,(zt-.05)*I),(-.47*I,y*I,zt*I),(-.66*I,y*I,zt*I),(-.73*I,y*I,(zt-.06)*I),(-.757*I,y*I,(zt-.16)*I)]) for y,zt in [(1.45,.40),(1.75,.36),(2.0,.31),(4.9,.31),(5.3,.36),(5.95,.50)]]; loft('wallL',S,'park',1.5,35)
    S=[np.array([(.42*I,y*I,-.42*I),(.73*I,y*I,-.42*I),(.73*I,y*I,(zt-.05)*I),(.68*I,y*I,zt*I),(.45*I,y*I,zt*I),(.42*I,y*I,(zt-.04)*I)]) for y,zt in [(1.45,.12),(2.1,.04),(5.2,.04),(5.95,.10)]]; loft('wallR',S,'park',1.3,35)
    for sx in(-1,1): B('well%d'%sx,(.05,3.7,1.2),(sx*.44,3.95,-.85),0,0,d=.5)
    B('wellF',(.86,.05,1.2),(0,5.80,-.85),0,0,d=.5); B('wellB',(.86,.05,1.2),(0,2.10,-.85),0,0,d=.5)
    B('follower',(.60,2.9,.10),(-.04,4.05,-.52),.03,2,'bright',1.0,(0,7,0)); B('followrib',(.18,2.6,.10),(.14,4.05,-.47),.03,2,'bright',1.0)
    B('cliplatch',(.10,.95,.24),(-.80,2.55,-.20),.03,2,'bright',1.3); L('latchpin',[(-.05,.07),(.05,.07)],10,'bright',1.2,(-.86,2.95,-.20),(-1,0,0),cap0=True,cap1=True)
    # ---- 가늠자 ----
    for sx in(-1,1):
        w=[(y*I,z*I) for y,z in [(-1.62,.30),(-.52,.30),(-.52,.72),(-.62,.96),(-.80,1.04),(-1.30,1.04),(-1.52,.92),(-1.62,.70)]]; extrude('ear%d'%sx,w[::-1],.15*I,'yz',sx*.40*I,.025*I,2,mat='park',dens=1.7)
    c=[(y*I,z*I) for y,z in [(-.60,.36),(.42,.38),(.36,.46),(-.05,.62),(-.35,.80),(-.55,.86),(-.62,.80)]]; extrude('sightcover',c[::-1],.66*I,'yz',0,.03*I,2,mat='park',dens=1.6)
    B('sightbase',(.64,.70,.40),(0,-1.18,.52),.03,2,'park',1.5); B('sightslide',(.30,.17,.30),(0,-.88,.77),.03,2,'bright',1.6)
    S=[]
    for r0,r1 in [(.235,-.06),(.235,.06),(.070,.06),(.070,-.06),(.235,-.06)]: S.append(np.array([(math.cos(t)*r0*I,(-.88+r1)*I,(1.13+math.sin(t)*r0)*I) for t in np.linspace(0,2*math.pi,21)[:-1]]))
    loft('aperture',S,'bright',1.7,35,cap0=False,cap1=False)
    for sx in(-1,1):
        P=[(0,.16),(.10,.16),(.11,.40),(.13,.455)]
        for i in range(4): q=.145+i*.066; P+=[(q,.47),(q+.034,.47),(q+.050,.450)]
        P+=[(.415,.46),(.44,.42),(.445,.24),(.40,.22),(.40,.09),(.45,.08),(.46,.02)]; L('knob%d'%sx,P,26,'park',1.8,(sx*.475,-1.07,.60),(sx,0,0))
    # ---- 노리쇠와 작동대 ----
    S=[superell(w*I,zt*I,-.33*I,22,2.4,2.2,y=y*I) for y,w,zt in [(1.22,.30,.28),(1.26,.34,.33),(1.9,.35,.36),(2.0,.36,.335),(4.7,.36,.335),(4.8,.36,.375),(6.32,.36,.375),(6.40,.33,.34)]]; loft('boltbody',S,'bright',1.5,40,node='bolt')
    B('lugR',(.42,.78,.24),(.44,5.25,.13),.05,2,'bright',1.4,node='bolt'); B('lugL',(.20,.70,.22),(-.38,5.25,.02),.04,1,'bright',1.0,node='bolt'); B('extr',(.10,1.1,.12),(.22,5.75,.33),.03,1,'bright',1.4,(0,30,0),node='bolt'); L('fpin',[(1.02,.05),(1.05,.09),(1.24,.09)],10,'bright',1.0,node='bolt',cap0=True); L('ejector',[(6.38,.05),(6.42,.045)],8,'brass',1.0,(-.16,0,.10),node='bolt',cap1=True)
    S=[np.array([(x0*I,y*I,zb*I),(x1*I,y*I,zb*I),(x1*I,y*I,(zt-.06)*I),((x1-.05)*I,y*I,zt*I),((x0+.03)*I,y*I,zt*I),(x0*I,y*I,(zt-.04)*I)]) for y,x0,x1,zb,zt in [(3.25,.735,.84,-.13,.02),(3.35,.735,.875,-.19,.08),(4.2,.735,.885,-.21,.12),(4.45,.62,.89,-.21,.30),(4.65,.56,.89,-.21,.36),(5.75,.56,.89,-.21,.36),(5.95,.62,.885,-.21,.26),(6.25,.735,.88,-.21,.13),(7.35,.74,.875,-.24,.08),(7.75,.74,.86,-.30,.02)]]; loft('oprod',S,'park',1.7,40,node='oprod')
    H=[(.74,4.98,.10),(.90,4.97,.12),(1.06,4.93,.15),(1.22,4.86,.20),(1.37,4.76,.27),(1.48,4.65,.35),(1.545,4.56,.42)]; R=[.20,.175,.155,.15,.155,.165,.12]; tube('ophandle',[(x*I,y*I,z*I) for x,y,z in H],[r*I for r in R],12,'park',1.8,'oprod',flat=1.25)
    L('oprodtube',[(16.6,.265),(25.95,.265)],14,'park',.8,(0,0,-.74))
    # ---- 방아쇠울, 안전장치, 방아쇠 ----
    g=[(y*I,z*I) for y,z in [(2.10,-2.06),(2.10,-2.20),(1.62,-2.30),(1.45,-2.62),(1.05,-2.98),(.25,-3.12),(-.75,-3.06),(-1.40,-2.78),(-1.85,-2.52),(-2.45,-2.62),(-2.45,-2.50),(-1.80,-2.38),(-1.30,-2.62),(-.72,-2.93),(.25,-2.99),(.98,-2.86),(1.32,-2.55),(1.48,-2.20),(1.60,-2.06)]]; extrude('guard',g[::-1],.56*I,'yz',0,.035*I,2,mat='park',dens=.8)
    B('guardplate',(.74,3.9,.10),(0,.2,-2.27),.02,1,'park',.7); B('safety',(.36,.10,.62),(0,1.30,-2.52),.03,2,'bright',1.0,(14,0,0))
    tr=[]
    for y,z,w in [(.10,-2.05,.10),(.05,-2.25,.12),(-.03,-2.45,.13),(-.05,-2.62,.13),(0,-2.78,.12),(.08,-2.90,.09)]: tr.append(np.array([(-w*I,(y-.02)*I,z*I),(0,(y-.075)*I,z*I),(w*I,(y-.02)*I,z*I),(w*I,(y+.08)*I,z*I),(-w*I,(y+.08)*I,z*I)]))
    loft('trigger',tr,'bright',1.2,50,node='trigger')
    # ---- 나무 덮개 두 개, 띠쇠 ----
    arch('hgrear',[7.40,7.55,8.6,10,11.6,13.4,15,16.2,16.38],lambda y: np.interp(y,[7.4,9,12,16.4],[.80,.79,.735,.68]),lambda y: math.asin(.09/np.interp(y,[7.4,9,12,16.4],[.80,.79,.735,.68])),.17,dens=1.15)
    arch('hgfront',[16.92,17.06,18.6,20.6,22.6,24.4,25.7,25.86],lambda y: np.interp(y,[17,22,25.9],[.665,.625,.60]),lambda y:-.72,.15,dens=.85,n=23)
    S=[]
    for y,g in [(16.30,0),(16.33,.05),(16.93,.05),(16.96,0)]:
        w,zt,zb,et,eb=sect(16.35); s=[]
        for k in range(30):
            t=-math.pi/2+2*math.pi*k/30; c_,q=math.cos(t),math.sin(t)
            if q>=0: x,z=c_*(.70+g),q*(.685+g)
            else: x=math.copysign(abs(c_)**(2/2.4),c_)*(.70+g); z=-abs(q)**(2/2.4)*(1.06+g)
            s.append((x*I,y*I,z*I))
        S.append(np.array(s))
    loft('bandlow',S,'park',1.1,35); L('bandpin',[(-.80,.055),(.80,.055)],8,'bright',.8,(0,16.62,-.30),(1,0,0),cap0=True,cap1=True)
    S=[]
    for y,g in [(15.78,0),(15.82,.035),(16.30,.035)]: S.append(ring_at(y,g,30))
    # 멜빵 고리와 멜빵(천)
    B('swivlug',(.5,.36,.24),(0,15.4,-1.45),.04,2,'park',.7); tube('swivlow',[(x*I,(15.4+y)*I,z*I) for x,y,z in [(-.60,0,-1.45),(-.66,-.05,-1.66),(-.60,-.14,-1.84),(-.3,-.18,-1.90),(.3,-.18,-1.90),(.60,-.14,-1.84),(.66,-.05,-1.66),(.60,0,-1.45)]],.075*I,8,'park',.8)
    tube('swivbutt',[(x*I,(-9.6+y)*I,z*I) for x,y,z in [(-.60,0,-5.12),(-.66,.1,-5.38),(-.55,.15,-5.55),(.55,.15,-5.55),(.66,.1,-5.38),(.60,0,-5.12)]],.075*I,6,'park',.3)
    from scipy.interpolate import CubicSpline as CS
    pth=[(0,15.2,-1.88),(.02,13.8,-2.34),(.06,11.2,-3.0),(.10,8.2,-3.58),(.12,4.6,-4.12),(.10,1.0,-4.62),(.06,-2.4,-5.05),(.02,-5.9,-5.42),(0,-8.2,-5.58),(0,-9.45,-5.52)]; t=np.linspace(0,1,len(pth)); q=CS(t,np.array(pth))(np.linspace(0,1,32)); wd=[(1,0,.10*math.sin(k/31*7+.6)) for k in range(32)]
    ribbon('sling',[(x*I,y*I,z*I) for x,y,z in q],1.15*I,.10*I,wd,'canvas',.62,'body',70); B('slingloop',(1.34,.40,.24),(.05,12.0,-2.80),.05,2,'park',.8,(12,0,0))
    # ---- 총열 끝, 가스통, 가늠쇠 ----
    L('barrel',[(25.6,.32),(30.30,.30),(30.38,.27),(30.40,.24),(30.39,.18),(30.2,.155),(29.6,.15)],20,'park',.95)
    L('gasring',[(25.86,.58),(25.90,.64),(26.42,.64),(26.52,.52),(26.9,.42)],24,'park',.9); L('gascyl',[(25.88,.26),(25.90,.36),(29.50,.36),(29.52,.30)],20,'park',.9,(0,0,-.72)); L('gaslock',[(29.50,.36),(29.52,.43),(29.90,.43),(29.92,.32)],16,'park',.9); L('gasplug',[(29.50,.30),(29.52,.38),(29.98,.38),(30.02,.33),(30.03,.12),(29.94,.10)],18,'park',.9,(0,0,-.74))
    B('gasweb',(.30,3.0,.40),(0,28.0,-.38),.03,1,'park',.7); B('baylug',(.36,.62,.32),(0,28.25,-1.18),.04,2,'park',.7); tube('stack',[(x*I,y*I,z*I) for x,y,z in [(-.30,27.3,-1.05),(-.42,27.32,-1.3),(-.30,27.34,-1.6),(.1,27.34,-1.68),(.38,27.32,-1.45)]],.07*I,6,'park',.6)
    B('fsbase',(.50,1.0,.22),(0,29.02,.38),.03,1,'park',1.0)
    for sx in(-1,1): w=[(y*I,z*I) for y,z in [(28.62,.40),(29.46,.40),(29.40,.95),(29.22,1.16),(28.98,1.16),(28.78,.86)]]; extrude('fswing%d'%sx,w[::-1],.09*I,'yz',sx*.245*I,.02*I,1,mat='park',dens=1.1); move(PARTS[-1],rot=(0,sx*9,0),pivot=(sx*.245*I,0,.4*I))
    B('fsblade',(.075,.30,.60),(0,29.10,.76),.008,1,'park',1.1)
    clip8(); 
    # ================= 저격형 부품 =================
    n0=len(PARTS); cx,cz,dy=-.80,1.66,-1.15; scope_short(cx,cz,dy,mount=False,node='sniper')
    # 총몸 왼쪽의 판 + 손잡이 달린 받침(그리핀 앤 하우 꼴) + 고리 둘
    B('mplate',(.17,4.5,.66),(-.835,2.95,-.02),.03,2,'park',1.4,node='sniper')
    for y in (1.05,2.2,3.7,4.85): L('mscrew%d'%int(y*10),[(0,.13),(.025,.13),(.04,.10)],12,'bright',1.2,(-.918,y,-.20),(-1,0,0),node='sniper',cap1=True)
    S=[np.array([(x*I,y*I,z*I) for x,z in [(-.92,-.12),(-1.14,-.08),(-1.20,.02),(-1.20,.62),(-1.12,.95),(cx-.18,cz-.50),(cx+.18,cz-.50),(-.80,.96),(-.92,.66)]]) for y in (.92,.98,4.92,4.98)]; loft('mbracket',S,'park',1.5,35,node='sniper')
    for i,y in enumerate((1.62,4.36)):
        L('lever%d'%i,[(0,.24),(.02,.27),(.13,.27),(.16,.23),(.17,.10),(.20,.09),(.21,.02)],20,'bright',1.5,(-1.20,y,.24),(-1,0,0),node='sniper'); tube('leverarm%d'%i,[(-1.30*I,(y-.10)*I,.24*I),(-1.33*I,(y-.45)*I,.22*I),(-1.37*I,(y-.80)*I,.18*I),(-1.42*I,(y-1.02)*I,.15*I)],[.11*I,.095*I,.10*I,.11*I],10,'bright',1.5,'sniper',flat=.6)
        y2=(1.30,5.55)[i]; L('sring%d'%i,[(y2-.27,.45),(y2-.26,.56),(y2-.23,.58),(y2+.23,.58),(y2+.26,.56),(y2+.27,.45)],26,'park',1.5,(cx,0,cz),node='sniper')
        for s in(-1,1): B('sear%d%d'%(i,s),(.22,.40,.30),(cx+s*.60,y2,cz),.04,2,'park',1.3,node='sniper'); L('searsc%d%d'%(i,s),[(0,.085),(.05,.085),(.07,.06)],10,'bright',1.2,(cx+s*.62,y2,cz+.15),(0,0,1),node='sniper',cap1=True)
    B('mfoot',(.42,.62,.60),(-1.0,5.30,.72),.05,2,'park',1.2,(0,-14,0),node='sniper')
    cheekpad()
    L('flashhider',[(29.70,.45),(29.74,.52),(30.42,.52),(30.50,.47),(30.62,.43),(30.80,.44),(33.05,.83),(33.10,.80),(33.05,.76),(31.0,.38),(30.4,.33)],26,'park',.8,node='sniper'); B('fhclamp',(.42,.9,.34),(0,29.3,-1.14),.04,2,'park',.6,node='sniper')
    fore=lambda y: (np.interp(y,[8,11,16.4,17,25.8],[.96,.90,.79,.70,.64]),np.interp(y,[8,11,16.4,17,25.8],[.82,.78,.72,.69,.63]),np.interp(y,[8,11,16.4,17,25.8],[-1.80,-1.62,-1.36,-1.05,-1.02]),2.6)
    wrap('wrapA',18.2,24.0,fore,4.0,1.7,seed=2); wrap('wrapB',12.3,15.0,fore,2.3,1.7,phase=2.2,seed=5)
    return PARTS
def clip8(node='clip'):
    """여덟 발 클립. 기준점: 클립 가운데(PIVOTS)"""
    ox,oy,oz=PIV; c=[(-.02,.18),(0,.235),(.05,.236),(.06,.205),(.10,.205),(.12,.232),(1.90,.218),(2.08,.172),(2.45,.168),(2.46,.150),(2.85,.128),(3.08,.075),(3.20,.01)]
    for i in range(8):
        k=i//2; s=1 if i%2 else -1; x=s*.205; z=(k-1.5)*.41+(.10 if s>0 else -.10); lathe('rd%d'%i,[(y*I,r*I) for y,r in c],9,(ox+x*I,oy-1.62*I,oz+z*I),mat='brass',dens=.34,node=node,cap1=False,smooth=50)
    U=[(-.455,-.86),(-.455,.70),(-.40,.80),(.40,.95),(.455,.88),(.455,-.70)]
    for sx in(-1,1):
        w=[(y*I,z*I) for y,z in [(-1.72,-.80),(-.95,-.84),(-.25,-.70),(-.12,-.40),(-.30,-.10),(-.12,.25),(-.25,.72),(-.95,.90),(-1.72,.86)]]; o=extrude('clipside%d'%sx,w[::-1],.035*I,'yz',sx*.462*I,0,1,mat='blue',dens=.7,node=node+'e'); move(o,(ox,oy,oz))
    b=box('clipback',(.94*I,.035*I,1.70*I),(ox,oy-1.72*I,oz+.03*I),0,0,mat='blue',dens=.6,node=node+'e'); box('cliptop',(.94*I,.62*I,.035*I),(ox,oy-1.41*I,oz+.90*I),0,0,mat='blue',dens=.6,node=node+'e',rot=(0,-6,0)); box('clipbot',(.94*I,.62*I,.035*I),(ox,oy-1.41*I,oz-.84*I),0,0,mat='blue',dens=.6,node=node+'e',rot=(0,-6,0))
PIV=(1.0,0,0)
def cheekpad():
    """왼쪽 볼이 닿는 가죽 받침: 솜을 넣어 도톰하고, 구멍에 가죽끈을 꿰어 개머리 밑으로 돌려 묶었다"""
    Y=np.concatenate([[-12.25,-12.18],np.linspace(-11.7,-6.0,13),[-5.55,-5.48]]); S=[]; n=26
    def pt(y,t,g):
        w,zt,zb,et,eb=sect(y); s=(zt+zb)/2; c,q=math.cos(t),math.sin(t); e=et if q>0 else eb; x=math.copysign(abs(c)**(2/e),c)*(w+g); z=s+math.copysign(abs(q)**(2/e),q)*((zt-zb)/2+g); k=min(1,(-4.4-y)/1.4) if y<-4.4 else 0; x*=1-k*.24*max(0,(z-zb)/(zt-zb)-.35); return x,z
    t0,t1=math.radians(38),math.radians(196)
    for i,y in enumerate(Y):
        ed=min(1,min(y+12.25,-5.48-y)/.9+.02); ed=math.sqrt(max(0,ed)); o=[]
        for t in np.linspace(t0,t1,n):
            u=(t-t0)/(t1-t0); side=math.exp(-((u-.66)/.26)**2); g=.055+.075*ed+.40*side*ed*(1-.18*math.exp(-((u-.52)/.05)**2)); g*=.25+.75*min(1,min(u,1-u)/.05); g+=.012*math.sin(y*5.3+u*9)*ed; x,z=pt(y,t,g); o.append((x*I,y*I,z*I))
        for t in np.linspace(t1,t0,9): x,z=pt(y,t,-.03); o.append((x*I,y*I,z*I))
        S.append(np.array(o))
    loft('cheekpad',S,'leather',.95,65,node='sniper')
    for i,y in enumerate(np.linspace(-11.6,-6.1,6)):
        P=[]
        for t in np.linspace(t1-.10,t1+math.radians(208),17): x,z=pt(y+(.45*(t-t1)/3.6),t,.075+.05*math.exp(-((t-t1)/.12)**2)); P.append((x*I,(y+(.45*(t-t1)/3.6))*I,z*I))
        tube('lace%d'%i,P,.055*I,6,'lace',.55,'sniper'); x,z=pt(y,t1-.11,.10); x2,z2=pt(y,t1-.11,.4); lathe('eyelet%d'%i,[(-.02*I,.12*I),(.03*I,.125*I),(.045*I,.10*I),(.03*I,.065*I)],12,(x*I,y*I,z*I),(x2-x,0,z2-z),mat='brass',dens=.9,node='sniper',cap0=False,cap1=False)
APART=('wrap','sniper'); PIVOTS={'clip':(1.0,0,0),'clipe':(1.0,0,0),'trigger':(0,.30*I,-2.05*I)}; META={'*':{}}
def paint(A,var):
    from paint import walnut,dents,steel,scratch_metal,rubber,weave,leather,plain,sst,cmix,np,fbm,noise
    from m1903 import paint_cloth
    y,x,z=A.p[:,1]/I,A.p[:,0]/I,A.p[:,2]/I; g=lambda c,w: np.exp(-((y-c)/w)**2); W=A.bymat('walnut')
    grease=np.clip(1.0*g(-3.6,2.0)+.85*g(11.2,3.0)*(z<.35)+.35*g(3.5,3)*(z<-.6)+.5*g(-7,2.0)*(z>-2.2),0,1); walnut(A,W,grease,seed=11); dents(A,W,60,15,.00012,.30); k=A.scratches(W,120,(8,60),(1,1),29); A.col=cmix(A.col,(.20,.115,.062),k*.35); A.rough+=k*.08; A.hgt-=k*.00002; k=A.scratches(W,60,(10,80),(1,2),39); A.col*=(1-.40*k)[:,None]; A.hgt-=k*.00003
    s=A.bymat('park'); steel(A,s,(.056,.060,.056),.50,seed=11,wear=.9); s=A.byname('barrel'); steel(A,s,(.045,.047,.044),.46,seed=12,turn=.6,wear=.9)
    s=A.byname('oprod','ophandle'); steel(A,s,(.050,.052,.050),.44,worn=(.42,.41,.39),seed=13,wear=1.35,oil=.5)
    s=A.bymat('blue'); steel(A,s,(.017,.019,.024),.33,worn=(.30,.30,.295),wear=.75,grain=.5,oil=.35,rust=.03,seed=14,turn=.35); s=A.bymat('bright'); steel(A,s,(.105,.105,.10),.34,worn=(.46,.45,.43),wear=1.0,grain=.8,oil=.6,rust=.08,seed=16,turn=.5)
    s=A.byname('boltbody','lugR','lugL','extr'); steel(A,s,(.16,.158,.15),.32,worn=(.50,.49,.47),wear=1.1,grain=.8,oil=.7,rust=.05,seed=17)
    s=A.bymat('brass'); steel(A,s,(.50,.33,.13),.30,worn=(.72,.52,.24),wear=.6,grain=.5,oil=.5,rust=.0,seed=18,turn=.5); s=A.byname('rd*')&(A.p[:,1]>.86*I); steel(A,s,(.42,.20,.10),.32,worn=(.60,.34,.2),wear=.3,rust=0,seed=19)
    rubber(A,A.bymat('rubber'),13); plain(A,A.bymat('black'),(.006,.006,.006),.7); plain(A,A.bymat('lens'),(.01,.01,.02),.1); M=A.bymat('park')|A.bymat('blue')|A.bymat('bright'); scratch_metal(A,M,420,13)
    s=A.bymat('leather'); leather(A,s,(.145,.062,.024),14,.72,.44,(1,.8,1)); 
    # 볼이 닿아 검게 길든 곳과 바느질
    P_=A.p; pad=s.astype(np.float32); face=np.exp(-((y+8.4)/2.3)**2-((z+1.35)/.75)**2)*(x<.25)*pad; A.col*=(1-.45*face)[:,None]; A.rough-=.12*face; w,zt,zb,_,_=interp(ST,y).T; zz=(zt+zb)/2; tt=np.degrees(np.arctan2((z-zz)/((zt-zb)/2),x/w))%360; d1=np.abs((tt-188.)/57.3*1.1); d2=np.abs((tt-46.)/57.3*1.0); d3=np.abs(y+12.02); d4=np.abs(y+5.70); inn=(tt>44)&(tt<190)
    for d,u in ((d1,y),(d2,y),(d3+(~inn)*9,tt/57.3*1.3),(d4+(~inn)*9,tt/57.3*1.3)):
        on=np.exp(-(d/.030)**2)*(((u/.17)%1)<.62)*pad; gr=np.exp(-(d/.055)**2)*pad; A.hgt+=on*.00016-gr*.00012; A.col*=(1-.35*gr*(1-on))[:,None]; A.col=cmix(A.col,(.30,.22,.13),on*.8); A.rough+=.2*on
    s=A.bymat('lace'); plain(A,s,(.20,.12,.058),.72,seed=5,var=.3)
    paint_cloth(A,A.bymat('cloth')); s=A.byname('sling'); weave(A,s,(.082,.080,.044),.0011,3,(A.p[s][:,0]*1.0,np.hypot(A.p[s][:,1],A.p[s][:,2])))
