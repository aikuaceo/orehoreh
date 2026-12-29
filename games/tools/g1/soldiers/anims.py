"""동작 목록. 각 함수는 (방향 번호 i, 무기 다루기 H) → 자세 목록. 방향마다 무기 각도를 조금씩 달리해 잘 보이게 한다."""
from poses import *
import core
S_,SE_,E_,NE_,N_=range(5)

class Hold:
    """무기 다루는 법. pos 는 가슴 기준 오른손 자리, dir 은 총구 방향(방향 번호별)."""
    grip=dict(r=V(0,-.8,-.4),l=V(0,-.6,8.0)); recoil=2.2; kick=9; muzzle=V(0,.35,16.4); tip=22.0; use='lr'
    def idle(s,i): return [((-3.0,-4.4,5.2),(.62,-.30,.62)),((-3.2,-4.3,5.2),(.50,-.28,.78)),((-3.4,-3.9,4.8),(.30,-.26,.92)),((-3.2,-3.8,5.0),(.25,-.02,.95)),((-2.6,-3.6,5.0),(.75,.22,.55))][i]
    def run(s,i,p): # p: 0..1 걸음 위상
        a=sin(2*pi*p); return [((-3.0,-3.6,5.6),(.78,.34+.08*a,.38)),((-3.0,-3.6,5.4),(.62,.22+.08*a,.60)),((-3.0,-3.4,5.0),(.36,.18+.08*a,.86)),((-3.0,-3.4,5.0),(.30,.26+.08*a,.86)),((-2.4,-3.2,5.0),(.80,.46+.08*a,.40))][i]
    def aim(s,i): return [((-2.4,1.4,5.6),(.22,-.30,.93)),((-2.4,1.1,5.4),(.06,-.03,1)),((-2.6,1.2,5.2),(0,.0,1)),((-3.0,1.4,5.0),(-.10,.04,1)),((-8.2,1.2,3.4),(-.20,.36,.9))][i]
    def gun(s,P,spec): P.grip=s.grip; P.use=s.use; return P.gun(*spec) if len(spec)<=2 else P.gun(spec[0],spec[1],roll=spec[2])

def stand(w=3.6,l=1.9,r=-1.7,bend=0.,ty=14):
    p=Pose('Idle_A',0.); p.hR=p.cR=p.nR=np.eye(3); p.hP=V(0,HIP-bend,0); p.cP=V(0,HIP+9.85-bend,0); p.nP=V(0,HIP+14.55-bend,0)
    p.foot('l',w,0,l,yaw=ty); p.foot('r',-w,0,r,yaw=-ty); p.knee('l',.25,0,1); p.knee('r',-.25,0,1); return p

def idle(i,H):
    F=[]
    for j in range(4):
        p=stand(); dy=(0,0,-1,-1)[j]; hy=(0,-1,-1,0)[j]; p.breathe(dy,hy); pos,d=H.idle(i)[:2]; d=(d[0],d[1]+(0,.02,.05,.03)[j],d[2]); H.gun(p,(pos,d)); F.append(p)
    return F

def walk(i,H):
    F=[]
    for j in range(6):
        u=j/6; p=Pose('Walking_A',u); p.up(0,HIP-7.0,0); p.cR=rblend(p.cR,np.eye(3),.6); p.headflat(); p.lean(4); p.headflat(); b=abs(sin(2*pi*u))*1.2; p.breathe(b-.5,b-.5)
        for k in 'lr': f=p.ft[k]; f[1]=V(f[1][0],2.45+max(0,f[1][1]-2.6)*1.5,f[1][2]*1.35)
        pos,d=H.idle(i)[:2]; a=sin(2*pi*u); H.gun(p,((pos[0],pos[1]+.3*a,pos[2]),(d[0],d[1]+.06*a,d[2]))); F.append(p)
    return F

def run(i,H):
    F=[]
    for j in range(8):
        u=j/8; p=Pose('Running_HoldingRifle',u); p.cR=rblend(p.cR,np.eye(3),.45); y0=6.6; dy=(p.hP[1]-y0)*1.7+.7; p.up(0,dy,0)
        for k in 'lr':  # 걸음을 더 크게
            f=p.ft[k]; lift=max(0,f[1][1]-2.55); f[1]=V(f[1][0]*.95,2.45+lift*1.45,f[1][2]*1.5)
            if i in (S_,N_): sg=1 if k=='l' else -1; f[1]=V(sg*(3.1+.25*min(lift,4)),2.45+lift*(1.75 if i==S_ else 1.5),f[1][2]*.75)
        p.lean(7 if i in (S_,N_) else 13); p.headflat(); p.nP=p.nP+V(0,-.3,.8); H.gun(p,H.run(i,u)); q=(u*2)%1.; p.packlag=V(0,1.1*cos(2*pi*(q-.30)),-.5); F.append(p)
    return F

def aimpose(i,H,back=0.,kick=0.,lean=5.,jolt=0.):
    p=stand(3.9,2.6,-2.6,.8); p.foot('r',-4.1,0,-3.0,yaw=-38); p.foot('l',3.4,0,3.0,yaw=6); p.lean(lean,-14); p.headflat(); p.nP+=V(0,-.3,.5)
    if jolt: d=V(0,0,-jolt); p.cP=p.cP+d; p.nP=p.nP+d*1.1; p.hP=p.hP+d*.4; p.packlag=V(0,.8*jolt,0)
    pos,d=H.aim(i)[:2]; Q=ry(14); d=Q@V(*d); pos=Q@V(*pos); H.gun(p,(pos,d)); 
    p.face='aim'
    if back or kick: R,P=p.wpn; p.wpn=(R@rx(-kick),P-R@V(0,0,back))
    return p
def aim(i,H): return [aimpose(i,H)]
def fire(i,H): r=H.recoil; k=H.kick; return [aimpose(i,H,r*.5,k*.3,1,.5),aimpose(i,H,r*1.2,k,-5,1.4),aimpose(i,H,r*.4,k*.3,2,.5)]

def kneel(i,H,back=0.,kick=0.,lean=6.,jolt=0.):
    p=stand(); p.hP=V(0,5.6,-.8); p.cP=V(0,15.0,-.2); p.nP=V(0,19.6,.2)
    p.foot('l',3.4,0,3.8,yaw=4); p.knee('l',.1,.7,1); p.foot('r',-3.6,.6,-5.2,pitch=62,yaw=-10); p.knee('r',-.25,-1,.6); p.lean(lean,-14); p.headflat()
    if jolt: d=V(0,0,-jolt); p.cP=p.cP+d; p.nP=p.nP+d*1.1; p.packlag=V(0,.8*jolt,0)
    pos,d=H.aim(i)[:2]; Q=ry(14); H.gun(p,(Q@V(*pos),Q@V(*d)))
    p.face='aim'
    if back or kick: R,P=p.wpn; p.wpn=(R@rx(-kick),P-R@V(0,0,back))
    return p
def crouch(i,H): return [kneel(i,H)]
def crouchfire(i,H): r=H.recoil; k=H.kick; return [kneel(i,H,r*.5,k*.3,3,.4),kneel(i,H,r*1.2,k,-2,1.2),kneel(i,H,r*.4,k*.3,4,.4)]

def reload(i,H):
    F=[]; base=[((-3.0,-2.4,5.4),(.50,.55,.62)),((-3.0,-3.2,5.4),(.55,.50,.60)),((-3.0,-2.6,5.4),(.55,.50,.60)),((-3.0,-3.4,5.4),(.52,.44,.66)),((-2.6,-.4,5.4),(.25,.22,.95))]
    for j in range(5):
        p=stand(3.7,1.4,-1.2,.3); p.breathe((0,-.4,-.2,-1,0)[j]); pos,d=base[j]; d=list(d)
        if i in (E_,NE_): d[0]*=.35
        if i==N_: d=[-.10,.92,.34]; pos=(pos[0]-4.6,pos[1]+1.4,pos[2]-1.6)      # 뒤에서도 총이 어깨 옆으로 보이게
        H.gun(p,(pos,d)); R,P=p.wpn
        if j in (1,2,3):
            p.use='l'; tg={1:p.hP+V(-5.2,3.0,3.4),2:P+R@V(-.6,5.6,1.8),3:P+R@V(-.2,2.2,1.8)}[j]; p.hand['r']=tg; p.elb['r']=V(-1,-.4,-.5)
        if j in (1,2,3): p.head(12)
        F.append(p)
    return F

def inside(p,i,tip,m=2.2):
    """무기 끝이 칸(64x64) 밖으로 나가면 무기 축을 따라 당긴다."""
    R,P=p.wpn
    for _ in range(3):
        t=P+R@tip; x,y=core.project(t,YAWS[i])[:2]; a=R@V(0,0,1); dx,dy=core.project(t+a,YAWS[i])[:2]; dx-=x; dy-=y; k=0
        if x>63-m and dx>.1: k=max(k,(x-(63-m))/dx)
        if x<m and dx<-.1: k=max(k,(x-m)/dx)
        if y<m and dy<-.1: k=max(k,(y-m)/dy)
        if y>63-m and dy>.1: k=max(k,(y-(63-m))/dy)
        P=P-a*k
    p.wpn=(R,P)
def melee(i,H):
    F=[]
    K_=[(-2.6,0,-8,-24,0,(-1.6,-2.2,-4.0),2.0,-2.4),(-3.4,-.4,-12,-34,0,(-1.8,-1.2,-6.0),2.4,-3.0),(1.0,-.8,14,8,1,(-1.0,-.6,7.0),5.6,-3.6),(3.2,-1.2,20,16,2,(-.6,-.4,9.4),7.6,-4.4),(1.6,-.8,12,4,1,(-1.4,-1.6,5.0),5.8,-3.4),(-.6,0,4,-8,0,(-2.4,-2.6,1.0),2.6,-1.8)]
    for j,(z,y,ln,tw,st,g,fl,fr) in enumerate(K_):
        p=stand(3.6,2,-2,.6); p.up(0,y,z); p.foot('l',3.2,(.0,1.0,.6,0,0,0)[j],fl,yaw=4); p.foot('r',-3.9,(0,0,0,.4,0,0)[j],fr,yaw=-40,pitch=(0,0,20,34,10,0)[j]); p.lean(ln,tw); p.headflat(); p.nP+=V(0,0,.6 if st else -.2)
        d=[(.10,.10,1),(.12,.14,1),(.02,-.04,1),(0,-.06,1),(.05,0,1),(.2,-.1,1)][j]; d=list(d)
        if i==S_: d[0]+=.22; d[1]-=.12
        if i==N_: d[1]+=.42; d[0]-=.40
        c=p.cP; q=ry(0); p.grip=dict(r=H.grip['r'],l=V(*H.grip['l'])*V(1,1,.82)); p.use='lr'
        p.wpn=(frame(d),V(c[0]-2.2+g[0]*.3-(5.6 if i==N_ else 0),c[1]-1.6+g[1]*.5,c[2]+4.6+g[2]*(.75 if i==N_ else 1))); p.bayonet=True; p.face='shout' if st else 'aim'; inside(p,i,V(0,-.35,H.tip)); F.append(p)
    return F

def throw(i,H,item='grenade'):
    F=[]; us=(.10,.24,.36,.46,.58,.86)
    for j,u in enumerate(us):
        p=Pose('Throw',u); p.headflat(.85); p.lean((0,-6,-12,6,16,4)[j],(0,-10,-16,8,16,2)[j]); p.headflat(.7)
        sR=p.cP+p.cR@V(-SHX,SHY,0)
        tr=[V(1.5,-5.5,6.2),V(-3.5,-5.5,-3.0),V(-3.2,4.6,-7.2),V(-.6,9.6,2.6),V(2.6,-1.5,8.8),V(0,-6,5.5)][j]; p.hand['r']=sR+p.cR@tr; p.elb['r']=[V(-1,-.6,0),V(-1,.2,-.4),V(-1,-.2,-.4),V(-1,.4,.2),V(-1,.5,.4),V(-1,-.5,0)][j]
        if i in (S_,N_,SE_,NE_) and j in (1,2,3):
            w={S_:1.,N_:1.,SE_:.7,NE_:.7}[i]; q=[None,V(-8.0,-1.0,-3.0),V(-8.6,6.4,-3.5),V(-6.4,10.6,2.0)][j]; p.stretch=1.22; p.hand['r']=lerp(p.hand['r'],sR+q,w); p.elb['r']=V(-1,-.5,.1)
        sL=p.cP+p.cR@V(SHX,SHY,0); tl=[V(-1.5,-6,5.5),V(1.5,-4.8,6.8),V(2.0,-3.0,8.0),V(2.2,-4.5,6.0),V(3.4,-7,-1.0),V(1,-7.5,2.0)][j]; p.hand['l']=sL+p.cR@tl; p.elb['l']=V(1,-.5,-.3)
        # 총은 등에 멘다(팔 동작이 잘 보이게)
        p.wpn=(p.cR@frame((-.50,.86,-.05),(0,0,-1)),p.cP+p.cR@V(2.2,-3.2,-8.4)); p.use=''
        if j<4: p.extra['item']=(np.eye(3),p.hand['r']+[toward(i)*2.2+V(0,1.2,0),V(-1.6,1.4,0),V(-1.4,2.2,0),V(-.8,2.6,.6)][j])
        p.face='shout' if j in (3,4) else 'norm'; F.append(p)
    return F

def hit(i,H):
    F=[]
    for j in range(2):
        p=stand(3.8,1.8,-2.6,.8*(1+j)); p.lean((-20,8)[j],(16,6)[j],(6,2)[j]); p.headflat(.3); p.head((-16,10)[j],0,(8,-3)[j]); p.nP+=V(0,-.4,-.6)
        H.gun(p,[((-4.6,-4.4,5.0),(.92,.34,.2)),((-3.6,-4.2,5.0),(.75,-.05,.6))][j]); p.face='hurt'; F.append(p)
    return F

LYAW=(66,32,0,-42,-78)   # 누울 때 옆으로 돌려 화면에 길게 보이게
def body_down(i,ang,h,j=0,spread=1.,yaw=1.,legs=((0,0),(0,0)),slide=0.):
    """뒤로 ang 도 넘어간 몸. h: 엉덩이 높이"""
    p=stand(); p.hP=V(0,h,0); a=radians(ang); up=V(0,cos(a),-sin(a)); R=rx(-ang); p.hR=R; p.cR=R; p.cP=p.hP+up*9.6; p.nR=R; p.nP=p.cP+up*4.7
    for k,sg,(la,lb) in (('l',1,legs[0]),('r',-1,legs[1])):
        t=radians(la); d=V(sg*.22*spread,-cos(t),sin(t)); hj=p.hP+R@V(sg*3.3,1.9,0); b=radians(la-lb); d2=V(sg*.25*spread,-cos(b),sin(b)); an=hj+nrm(d)*3.95+nrm(d2)*2.75
        an[1]=max(an[1],1.7); p.ft[k]=[rx(-(la-lb)*.9),an]; p.kn[k]=V(0,1,.35)
    p.yaw=LYAW[i]*yaw; p.off=ry(p.yaw)@V(0,0,10.5*sin(radians(ang))); p.wpn=None; return p
def arms(p,L,Rr):
    for k,sg,t in (('l',1,L),('r',-1,Rr)): p.hand[k]=p.cP+p.cR@V(sg*SHX,SHY,0)+p.cR@V(*t); p.elb[k]=p.cR@V(sg,-.2,.5)
    return p

def fall(i,H):
    F=[]
    p=stand(3.8,1.6,-2.4,1.6); p.lean(-22,14,6); p.headflat(.3); p.head(-14); H.gun(p,((-4.8,-3.6,4.8),(.92,.42,.15))); p.face='hurt'; F.append(p)
    p=body_down(i,46,5.6,yaw=.45,legs=((38,20),(14,30))); arms(p,(3.5,4.5,6),(-4.5,4,5)); g=p.hand['r']; p.wpn=(frame((.75,.1,.65)),V(-8,8.5,7)); p.use=''; p.face='hurt'; F.append(p)
    p=body_down(i,74,3.6,yaw=.8,legs=((66,24),(40,40))); arms(p,(5,4,4.5),(-6,3,3)); p.wpn=(frame((.95,.18,.25)),V(-7,5.5,3)); p.use=''; p.face='hurt'; F.append(p)
    p=body_down(i,86,3.6,yaw=1,legs=((96,16),(78,34))); arms(p,(7,1.5,2.4),(-7.5,1,2.0)); p.wpn=(frame((.95,.02,.32)),V(-8.5,2.0,4)); p.use=''; p.face='closed'; F.append(p)
    F.append(down(i,H)[0]); return F
def down(i,H):
    p=body_down(i,90,2.9,yaw=1,legs=((92,4),(84,30))); arms(p,(6.5,-3.5,.6),(-7.5,2.5,.6)); p.wpn=(frame((.95,.0,.35)),V(-9,1.0,5)); p.use=''; p.face='closed'; return [p]
def getup(i,H):
    F=[]
    p=body_down(i,46,3.2,yaw=.8,legs=((80,34),(66,60))); arms(p,(5.5,-6.5,-3.5),(-4.5,-3,6)); p.headflat(.5); p.wpn=(frame((.9,.0,.4)),V(-8,1.4,5)); p.use=''; F.append(p)
    p=kneel(i,H,lean=26); p.up(0,-.8,.4); p.headflat(.8); p.yaw=LYAW[i]*.35; H.gun(p,((-3.4,-4.6,4.8),(.6,-.25,.7))); p.use='r'; p.hand['l']=p.cP+V(5.6,-9.5,5.4); p.elb['l']=V(1,.2,.2); F.append(p)
    p=stand(3.8,2.2,-2.0,2.2); p.lean(20); p.headflat(.9); H.gun(p,H.idle(i)[:2]); F.append(p); return F
def air(i,H):
    F=[]
    for j in range(2):
        p=body_down(i,(64,78)[j],7.0,yaw=.7,spread=1.6,legs=((92,(30,8)[j]),(58,(10,44)[j]))); arms(p,((6.5,5.0,3.5),(7.5,2.5,5.0))[j],((-7.5,3,4.0),(-6,6,2.0))[j]); p.wpn=(frame(((.75,.25,.5),(.9,.45,.1))[j]),p.hP+V(-5.0,(3.5,5.5)[j],7.5)); p.use=''; p.face='hurt'; F.append(p)
    return F
def cheer(i,H):
    """만세: 짧은 팔이 큰 머리 옆으로 보이도록 화면 좌우로 벌려 든다."""
    F=[]; X=side(i); sr=-1 if i in (S_,SE_) else 1
    for j in range(4):
        h=(0,2.6,4.2,1.6)[j]; p=stand(3.9,.8,-.8,(1.6,0,0,.6)[j]); p.up(0,h,0); p.stretch=1.45
        for k in 'lr': p.ft[k][1]=p.ft[k][1]+V(0,h*(1 if j!=1 else .6),0)
        a=(7.5,12.6,13.6,10.4)[j]; hr=p.cP+X*sr*(12.6,12.6,12.4,12.8)[j]+V(0,a,0)+toward(i)*1.5; hl=p.cP-X*sr*(12.6,12.4,12.2,12.8)[j]+V(0,a-1.0,0)+toward(i)*1.0
        p.hand['r']=hr; p.hand['l']=hl; p.elb['r']=X*sr+V(0,-1.4,0); p.elb['l']=-X*sr+V(0,-1.4,0); p.use=''
        d=X*sr*(.10,.20,.26,.18)[j]+V(0,1,0); p.wpn=(frame(d,up=toward(i)),hr-frame(d,up=toward(i))@V(0,-.5,2.4)); p.head(-4); p.face='happy'; F.append(p)
    return F
def salute(i,H):
    F=[]
    for j in range(2):
        p=stand(2.6,0,0,0,ty=24); p.use=''; p.stretch=1.12
        p.hand['r']=(p.cP+V(-8.8,2.0,3.6)) if j==0 else (p.nP+V(-8.6,7.6,2.6)); p.elb['r']=V(-1,-.35,.0) if j else V(-1,-.6,-.2)
        p.hand['l']=p.cP+V(8.4,-6.6,1.4); p.wpn=(frame((.04,1,.10),(0,0,-1)),p.cP+V(9.2,-9.6,1.6)); p.elb['l']=V(1,0,-.4); F.append(p)
    return F
RIFLE=dict(idle=(idle,4,4,1),walk=(walk,6,8,1),run=(run,8,13,1),aim=(aim,1,1,1),fire=(fire,3,14,0),reload=(reload,5,6,0),crouch=(crouch,1,1,1),crouchfire=(crouchfire,3,14,0),melee=(melee,6,12,0),throw=(throw,6,11,0),hit=(hit,2,10,0),air=(air,2,8,1),fall=(fall,5,11,0),down=(down,1,1,1),getup=(getup,3,6,0),cheer=(cheer,4,8,1),salute=(salute,2,5,0))
