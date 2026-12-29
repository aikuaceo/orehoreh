"""무기마다 다른 자세: 기관단총, 자동소총, 삼각대 기관총, 박격포, 로켓포, 권총, 나팔, 수류탄병, 의무병, 공병, 지게, 민간인."""
from anims import *
import anims, core
I=np.eye(3)
class Carbine(Hold): grip=dict(r=V(0,-.8,-.4),l=V(0,-.7,5.4)); muzzle=V(0,.3,13.0); tip=13.4; recoil=1.7; kick=8
class Smg(Hold):
    grip=dict(r=V(0,-.9,-.6),l=V(0,-2.0,3.2)); muzzle=V(0,.4,11.6); tip=11.8; recoil=1.0; kick=5
    def aim(s,i): return [((-2.4,.0,5.0),(.30,-.30,.93)),((-2.4,-.2,5.0),(.10,-.03,1)),((-2.6,.0,4.8),(0,.02,1)),((-3.0,.6,4.8),(-.10,.06,1)),((-8.0,.4,3.4),(-.24,.36,.9))][i]
class Bar(Hold):
    grip=dict(r=V(0,-.9,-.8),l=V(0,-1.3,7.0)); muzzle=V(0,.3,19.2); tip=19.4; recoil=1.5; kick=4
    def aim(s,i): return [((-2.4,-.8,5.2),(.28,-.26,.93)),((-2.4,-1.0,5.0),(.10,-.02,1)),((-2.6,-1.0,4.8),(0,.03,1)),((-3.0,-.4,4.8),(-.10,.07,1)),((-8.0,-.4,3.4),(-.26,.38,.9))][i]
class Tube(Hold):
    """어깨에 메는 긴 통"""
    grip=dict(r=V(0,-2.2,-.2),l=V(0,-2.0,5.2)); muzzle=V(0,1.4,16.0); tip=16; recoil=.8; kick=3
    def idle(s,i): return [((-8.6,4.6,.6),(.05,.16,1)),((-8.6,4.6,.6),(.05,.16,1)),((-8.6,4.4,.6),(.0,.20,1)),((-8.6,4.6,.6),(.0,.24,1)),((-8.8,4.8,.6),(-.05,.30,1))][i]
    def run(s,i,p): a=sin(2*pi*p); q=s.idle(i); return ((q[0][0],q[0][1]-.4,q[0][2]-.6),(q[1][0],q[1][1]+.10*a,1))
    def aim(s,i): return [((-8.6,4.8,1.6),(.04,-.03,1)),((-8.6,4.8,1.6),(.02,-.02,1)),((-8.6,4.6,1.6),(0,.02,1)),((-8.8,4.8,1.6),(-.02,.04,1)),((-9.0,5.0,1.6),(-.08,.10,1))][i]
class Heavy(Hold):
    """두 손으로 허리에 든 기관총, 쏠 때는 삼각대"""
    grip=dict(r=V(0,-2.0,-5.0),l=V(0,1.5,6.6)); muzzle=V(0,.4,17.8); dmuzzle=V(0,10.0,20.0); tip=17.8
    def idle(s,i): return [((-3.4,-3.6,6.6),(.66,-.26,.60)),((-3.6,-3.6,6.4),(.52,-.24,.78)),((-3.8,-3.4,6.4),(.26,-.20,.94)),((-3.6,-3.2,6.4),(.22,.04,.95)),((-3.0,-3.0,6.0),(.72,.26,.56))][i]
    def run(s,i,p): a=sin(2*pi*p); q=s.idle(i); return ((q[0][0],q[0][1]+.6,q[0][2]),(q[1][0],q[1][1]+.18+.07*a,q[1][2]))
class Pistol(Hold):
    grip=dict(r=V(0,-1.0,-.2),l=V(0,-1.0,-.2)); use='r'; muzzle=V(0,1.1,5.2); tip=5.2; recoil=1.0; kick=22
    def idle(s,i): return [((-8.0,-6.6,2.4),(-.05,-.5,.85)),((-8.0,-6.4,2.4),(0,-.4,.9)),((-7.6,-6.2,2.8),(0,-.35,.93)),((-8.2,-6.0,2.4),(0,-.2,1)),((-9.0,-6.0,1.8),(-.2,.1,1))][i]
    def run(s,i,p): a=sin(2*pi*p); return ((-7.8,-3.6+1.2*a,3.6),(-.1,.55+.2*a,.8))
    def aim(s,i): return [((-4.4,2.0,10.6),(.10,-.12,1)),((-4.4,2.2,10.6),(.04,-.02,1)),((-4.6,2.4,10.8),(0,.02,1)),((-5.4,2.6,10.4),(-.06,.06,1)),((-9.6,3.4,8.2),(-.16,.24,1))][i]
    def gun(s,P,spec): P.grip=s.grip; P.use='r'; P.stretch=1.12; P.gun(*spec); P.hand['l']=P.cP+P.cR@V(8.6,-6.4,1.6); P.elb['l']=V(1,.1,-.5); return P
class Sling(Hold):
    """총을 등에 메고 두 손은 비운다. hold: 손에 든 것을 붙이는 함수(p,i,왼손,오른손)"""
    use=''; muzzle=V(0,.35,16.4)
    def __init__(s,carry=None,gun=True): s.carry=carry; s.has=gun
    def gun(s,P,spec=None):
        P.use=''; P.wpn=(P.cR@frame((-.50,.86,-.05),(0,0,-1)),P.cP+P.cR@V(2.2,-3.2,-8.4)) if s.has else None
        if s.carry: s.carry(P)
        return P
def with_(H,**k):
    """같은 다루기에 값만 바꾼 것"""
    c=type('H',(type(H),),k); o=c.__new__(c); o.__dict__.update(H.__dict__); return o

# ---------- 개머리판 치기(총검이 없는 무기) ----------
def butt(i,H):
    """개머리판을 앞으로 돌려 크게 밀어 친다"""
    F=[]; K_=[(-1.6,-6,-20,(-3.2,-2.0,3.0),(.30,.55,.80)),(-2.8,-12,-36,(-7.0,2.6,-.6),(.20,1.0,-.10)),(2.2,15,22,(-1.0,1.2,10.6),(.06,.16,-.98)),(3.2,19,30,(-.2,.2,12.4),(.02,.06,-1.0)),(1.4,10,12,(-1.8,-1.4,8.0),(.35,.75,-.35)),(-.4,2,-4,(-3.0,-3.4,5.2),(.45,.1,.85))]
    for j,(z,ln,tw,g,d) in enumerate(K_):
        p=stand(3.6,2,-2,.6); p.up(0,-.4 if j in(2,3) else 0,z); p.foot('l',3.2,(0,1,.4,0,0,0)[j],(2,2.4,5.2,6.6,5,2.4)[j],yaw=4); p.foot('r',-3.9,0,(-2.4,-3,-3.2,-3.8,-3.2,-2)[j],yaw=-40,pitch=(0,0,16,26,8,0)[j]); p.lean(ln,tw); p.headflat(); p.nP+=V(0,0,.5 if j in(2,3) else -.2)
        q=V(*g); dd=V(*d)
        if i==N_: q=q+[V(-4.4,2.0,-.6),V(-3.0,1.2,-.4),V(-6.6,3.0,-3.2),V(-7.0,3.6,-3.4),V(-6.4,2.4,-1.6),V(-5.0,2.0,-.6)][j]; dd=[V(-.1,.9,.4),V(-.25,.95,-.2),V(.25,-.80,-.55),V(.25,-.86,-.45),V(-.1,.8,.2),V(-.1,.9,.4)][j]
        if i==S_ and j in (2,3): q=q+V(-2.6,-1.4,-1.0); dd=dd+V(-.34,.10,0)
        c=p.cP; p.grip=H.grip; p.use=H.use; p.wpn=(frame(dd),c+q); p.stretch=1.22 if j in (2,3) else 1.; p.face='shout' if j in (2,3) else 'aim'; F.append(p)
    return F
def punch(i,H):
    """맨손 밀치기(의무병·민간)"""
    F=[]; K_=[(-1.4,-6,-22,(-6.5,-3.0,-3.0)),(-2.0,-8,-30,(-7.0,-1.0,-4.4)),(2.2,12,22,(-1.0,.6,9.6)),(3.0,15,28,(.4,.4,10.2)),(1.6,8,10,(-3.4,-1.6,7.0)),(0,2,-4,(-6.4,-5.0,3.0))]
    for j,(z,ln,tw,g) in enumerate(K_):
        p=stand(3.6,2,-2,.6); p.up(0,0,z); p.foot('l',3.2,0,(2,2.4,5.2,6.2,5,2.4)[j],yaw=4); p.foot('r',-3.9,0,(-2.4,-3,-3.2,-3.8,-3.2,-2)[j],yaw=-40); p.lean(ln,tw); p.headflat(); H.gun(p,H.idle(i)[:2]); p.use=''; p.stretch=1.12
        p.hand['r']=p.cP+V(*g)+(V(-4,1,0) if i==N_ and j in (2,3) else 0); p.elb['r']=V(-1,-.3,-.2); p.hand['l']=p.cP+p.cR@V(4.5,-2.0,5.0); p.elb['l']=V(1,-.6,-.2); p.face='shout' if j in (2,3) else 'aim'; F.append(p)
    return F

# ---------- 놓고 쏘는 기관총 ----------
GY=(20,6,0,-8,-24); GX=(-1.5,0,0,-1.5,-7.0)   # 앞·뒤 모습에서 총이 몸에 가리지 않게 돌리고 비킨다
def gunner(i,H,shake=0.,j=0,zb=-.6):
    p=stand(); p.dir=i; p.hP=V(0,5.2,-7.4+zb); p.cP=p.hP+V(0,9.3,.9); p.nP=p.cP+V(0,4.6,.5); p.foot('l',4.4,0,p.hP[2]+4.6,yaw=16); p.knee('l',.35,.8,1); p.foot('r',-4.0,.6,p.hP[2]-4.4,pitch=62,yaw=-16); p.knee('r',-.35,-1,.6)
    p.lean(12); p.headflat(); p.nP+=V(0,(0,-.5,0)[j],(0,-.8,0)[j]); o=V(GX[i],0,zb); Q=ry(GY[i]); p.wpn=None; p.extra['dep']=(Q,o); p.extra['depg']=(Q@rx(-shake*2.2),o+Q@V(0,0,-shake)); g=o+Q@V(0,H.dmuzzle[1]-1.9,-3.4-shake)
    p.hand['r']=g+V(-1.7,0,0); p.hand['l']=g+V(1.7,.4,0); p.elb['r']=V(-1,-.5,-.2); p.elb['l']=V(1,-.5,-.2); p.face='aim'; return p
def g_aim(i,H): return [gunner(i,H)]
def g_fire(i,H): return [gunner(i,H,.5,0),gunner(i,H,1.3,1),gunner(i,H,.4,2)]
def g_reload(i,H):
    F=[]
    for j in range(5):
        p=gunner(i,H); g=p.extra['dep'][1]+V(0,H.dmuzzle[1],2.4); p.hand['l']=[g+V(5,-3.6,0),g+V(5.6,-4.6,.6),g+V(3.4,.4,.4),g+V(1.6,2.6,.2),g+V(1.7,-2.0,-5.4)][j]; p.elb['l']=V(1,.3,-.2)
        if j in (1,2,3): p.head(10)
        F.append(p)
    return F
# 바퀴 달린 기관총: 늘 끌고 다닌다
def cart(p,H,roll=0.,z=0.,shake=0.,bob=0.):
    i=getattr(p,'dir',2); Q=ry(GY[i]*.8); o=V(GX[i],bob,z); p.wpn=None; p.extra['dep']=(Q,o); p.extra['depg']=(Q@rx(-shake*2),o+Q@V(0,0,-shake)); p.extra['whl']=(Q@rx(roll),o+Q@V(0,4.2,4.4)); g=o+Q@V(0,H.dmuzzle[1]-1.0,-3.8)
    p.hand['r']=g+V(-1.8,0,0); p.hand['l']=g+V(1.8,0,0); p.elb['r']=V(-1,-.4,-.2); p.elb['l']=V(1,-.4,-.2); return p
def c_idle(i,H):
    F=[]
    for j in range(4): p=gunner(i,H); p.breathe((0,0,-.6,-.6)[j],(0,-.6,-1,0)[j]); cart(p,H,0,-2.0); p.face='norm'; F.append(p)
    return F
def c_push(clip,n,ln,dz):
    def f(i,H):
        F=[]
        for j in range(n):
            u=j/n; p=Pose(clip,u); p.dir=i; p.up(0,HIP-7.0-.6,-8.6); p.cR=rblend(p.cR,I,.6); p.headflat()
            for k in 'lr': q=p.ft[k]; q[1]=V(q[1][0]+(1 if k=='l' else -1)*.8,2.45+max(0,q[1][1]-2.6)*1.4,(q[1][2]+8.6)*1.25-8.6-1)
            p.lean(ln); p.headflat(); p.nP+=V(0,-.4,.8); b=abs(sin(2*pi*u))*.7; cart(p,H,360*u*(1 if n==6 else 1)/1,-1.0,0,0); p.breathe(b-.3,b-.3); p.packlag=V(0,.7*cos(4*pi*u),0); F.append(p)
        return F
    return f
def c_aim(i,H): p=gunner(i,H); cart(p,H,0,-2.0); return [p]
def c_fire(i,H):
    F=[]
    for j,s in enumerate((.4,1.2,.3)): p=gunner(i,H,0,j); cart(p,H,0,-2.0,s); F.append(p)
    return F
def c_reload(i,H):
    F=g_reload(i,H)
    for p in F: h=p.hand['l']; cart(p,H,0,-2.0); p.hand['l']=h+V(0,0,-1)
    return F
def c_melee(i,H): return butt_free(i,H)
def butt_free(i,H):
    F=punch(i,H)
    for p in F: p.dir=i; cart(p,H,0,-2.0); p.up(0,0,-7); [p.ft[k].__setitem__(1,p.ft[k][1]+V(0,0,-7)) for k in 'lr']
    return F

# ---------- 박격포 ----------
class Mort(Hold):
    use='r'; grip=dict(r=V(0,-1.4,1.0),l=V(0,-1.4,1.0)); muzzle=V(0,0,10.6); dmuzzle=V(0,16.4,10.2); tip=10.6
    def idle(s,i): return [((-7.6,4.6,.0),(.02,.42,1)),((-7.6,4.6,.0),(.02,.42,1)),((-7.6,4.4,.0),(0,.42,1)),((-7.6,4.6,.0),(0,.46,1)),((-7.8,4.8,.0),(-.05,.55,1))][i]
    def run(s,i,p): a=sin(2*pi*p); q=s.idle(i); return ((q[0][0],q[0][1]-.4,q[0][2]-.4),(q[1][0],q[1][1]+.08*a,1))
MO=V(-5.6,0,-2.6)   # 포 자리
def mpose(i,H,hy=5.2,ln=6,duck=0.,rec=0.):
    p=stand(); b=V(5.0,0,-2.2); p.hP=b+V(0,hy,0); p.cP=p.hP+V(0,9.3,.6); p.nP=p.cP+V(0,4.6,.3); p.foot('l',b[0]+4.0,0,b[2]+4.4,yaw=22); p.knee('l',.4,.8,1); p.foot('r',b[0]-3.0,.6,b[2]-4.8,pitch=62,yaw=-10); p.knee('r',-.2,-1,.6)
    p.lean(ln+duck,16); p.headflat(); p.wpn=None; p.extra['dep']=(I,MO+0); p.extra['depg']=(I,MO+V(0,-rec*.8,-rec*.6)); return p
MZ=lambda p: p.extra['depg'][1]+V(0,16.6,10.2)   # 포구
def m_aim(i,H):
    p=mpose(i,H); m=MZ(p); p.hand['r']=p.cP+V(-3.4,-5.0,6.0); p.hand['l']=p.cP+V(1.8,-5.4,6.4); p.elb['r']=V(-1,-.6,0); p.elb['l']=V(1,-.6,0); p.extra['item']=(rx(10),p.hand['r']+V(1.4,1.6,1.0)); return [p]
def m_fire(i,H):
    F=[]
    p=mpose(i,H,6.0,4); m=MZ(p); p.hand['r']=m+V(1.4,3.4,-.2); p.hand['l']=m+V(2.4,1.6,-1.2); p.elb['r']=V(.4,-.6,-.6); p.elb['l']=V(1,-.5,-.2); p.stretch=1.15; p.extra['item']=(I,m+V(0,4.0,.4)); p.face='norm'; F.append(p)
    p=mpose(i,H,4.6,14,8,1.3); p.head(14); p.nP+=V(.6,-1.6,-.6)
    for k,sg in (('r',-1),('l',1)): p.hand[k]=p.nP+V(sg*8.4,4.2,2.4); p.elb[k]=V(sg,-.5,.2)
    p.face='closed'; F.append(p)
    p=mpose(i,H,5.0,10,2,.3); p.nP+=V(.2,-.8,0)
    for k,sg in (('r',-1),('l',1)): p.hand[k]=p.nP+V(sg*8.8,1.6,3.6); p.elb[k]=V(sg,-.6,.2)
    F.append(p); return F
def m_reload(i,H):
    F=[]
    for j in range(5):
        p=mpose(i,H,(5.2,4.6,5.0,5.8,6.0)[j],(8,20,12,5,4)[j]); m=MZ(p); t=[p.cP+V(3.4,-7.0,5.4),p.cP+V(4.4,-9.4,5.0),p.cP+V(.8,-3.4,7.4),m+V(3.6,.4,-1.6),m+V(1.6,3.4,-.4)][j]
        p.hand['l']=t+V(1.2,0,0); p.hand['r']=t+V(-1.4,.4,0); p.elb['r']=V(-1,-.6,0); p.elb['l']=V(1,-.6,0); p.stretch=1.12
        if j: p.extra['item']=(I,t+V(0,1.6,.6))
        if j in (0,1): p.head(14)
        F.append(p)
    return F

# ---------- 로켓포 ----------
def t_reload(i,H):
    F=[]
    for j in range(5):
        p=kneel(i,H,lean=4); pos,d=H.aim(i)[:2]; H.gun(p,(pos,d)); p.use='l'; R,P=p.wpn; b=P+R@V(0,1.4,-13.6)
        t=[p.hP+V(-6.4,1.6,-2.0),b+V(-3.0,-2.0,-3.4),b+V(-1.0,-.4,-2.6),b+V(-.4,0,.6),P+R@H.grip['r']][j]; p.hand['r']=t; p.elb['r']=V(-1,-.2,-.6); p.stretch=1.15
        if j in (1,2,3): p.extra['item']=(R,t+R@V(0,.6,(2.0,2.0,2.4,3.6)[j]))
        if j in (1,2): p.head(4,-14 if i in (E_,SE_,S_) else 14)
        F.append(p)
    return F

# ---------- 던지기로 싸우는 병사 ----------
def carry_item(p): p.extra['item']=(rz(12),p.hand['r']+V(-.3,1.6,.6))
class Thrower(Sling):
    def gun(s,P,spec=None):
        super().gun(P,spec); return P
def h_idle(i,H,item=True):
    """빈손으로(또는 오른손에 물건을 들고) 서 있기"""
    F=[]
    for j in range(4):
        p=stand(); dy=(0,0,-1,-1)[j]; p.breathe(dy,(0,-1,-1,0)[j]); H.gun(p); X=side(i); sr=-1 if i in (S_,SE_) else 1
        p.hand['r']=p.cP+V(-7.6,-4.2,4.2) if i!=E_ else p.cP+V(-6.4,-4.2,5.4); p.elb['r']=V(-1,-.5,-.3); p.hand['l']=p.cP+V(8.0,-6.8,1.6); p.elb['l']=V(1,0,-.4)
        if H.carry: H.carry(p)
        F.append(p)
    return F
def h_walk(i,H):
    F=walk_free(i,H,'Walking_A',6); return F
def walk_free(i,H,clip,n,ln=4,hold=True):
    F=[]
    for j in range(n):
        u=j/n; p=Pose(clip,u); p.up(0,HIP-7.0,0); p.cR=rblend(p.cR,I,.6); p.headflat(); p.lean(ln); p.headflat(); b=abs(sin(2*pi*u))*1.2; p.breathe(b-.5,b-.5)
        for k in 'lr': f=p.ft[k]; f[1]=V(f[1][0],2.45+max(0,f[1][1]-2.6)*1.5,f[1][2]*1.35)
        H.gun(p); a=sin(2*pi*u); p.hand['r']=p.cP+V(-7.6,-5.0+.6*abs(a),1.8-4.4*a); p.hand['l']=p.cP+V(7.8,-5.6+.6*abs(a),1.8+4.4*a); p.elb['r']=V(-1,-.1,-.6); p.elb['l']=V(1,-.1,-.6)
        if H.carry: H.carry(p)
        F.append(p)
    return F
def h_run(i,H):
    F=[]
    for j in range(8):
        u=j/8; p=Pose('Running_A',u); p.cR=rblend(p.cR,I,.45); dy=(p.hP[1]-6.6)*1.7+.7; p.up(0,dy,0)
        for k in 'lr':
            f=p.ft[k]; lift=max(0,f[1][1]-2.55); f[1]=V(f[1][0]*.95,2.45+lift*1.45,f[1][2]*1.5)
            if i in (S_,N_): sg=1 if k=='l' else -1; f[1]=V(sg*(3.1+.25*min(lift,4)),2.45+lift*(1.75 if i==S_ else 1.5),f[1][2]*.75)
        p.lean(8 if i in (S_,N_) else 14); p.headflat(); p.nP=p.nP+V(0,-.3,.8); a=sin(2*pi*u+.5); H.gun(p)
        p.hand['r']=p.cP+V(-7.4,-2.6+1.6*max(0,-a),2.4-7.0*a); p.hand['l']=p.cP+V(7.4,-2.6+1.6*max(0,a),2.4+7.0*a); p.elb['r']=V(-1,-.2,-1.2); p.elb['l']=V(1,-.2,-1.2); q=(u*2)%1.; p.packlag=V(0,1.1*cos(2*pi*(q-.30)),-.5)
        if H.carry: H.carry(p)
        F.append(p)
    return F
def h_crouch(i,H):
    p=kneel(i,H); H.gun(p); p.hand['r']=p.cP+V(-6.0,-3.0,5.4); p.hand['l']=p.cP+V(5.6,-6.0,5.6); p.elb['r']=V(-1,-.6,0); p.elb['l']=V(1,-.4,0); p.face='norm'
    if H.carry: H.carry(p)
    return [p]
def th_aim(i,H): F=throw(i,H); return [F[2]]
def th_fire(i,H): F=throw(i,H); return [F[3],F[4],F[5]]
def th_crouch(i,H): return h_crouch(i,H)

# ---------- 권총 장교 ----------
def o_blow(i,H):
    """호루라기: 왼손을 입에, 오른손은 앞을 가리킨다"""
    F=[]
    for j in range(4):
        p=stand(3.6,2.4,-2.2,(.4,0,0,.3)[j]); p.lean((-4,-9,-7,-2)[j],(6,10,10,4)[j]); p.headflat(); p.wpn=None; p.use=''; p.stretch=1.25; m=p.nP+V(0,2.4,7.6); p.hand['l']=m+V(1.4,-.4,.6); p.elb['l']=V(1,-.7,.2)
        r=[V(-7.5,.4,6.4),V(-6.4,2.2,12.4),V(-6.4,2.8,12.8),V(-7.2,1.2,9.6)][j]
        if i in (N_,S_): r=r+V(-3.0,2.6,-1.6)
        p.hand['r']=p.cP+r; p.elb['r']=V(-1,-.4,.1); p.face='blow'; F.append(p)
    return F
def o_melee(i,H):
    F=punch(i,H)
    for p in F: p.wpn=(frame((.1,.5,1)),p.hand['r']-frame((.1,.5,1))@V(0,-1.0,-.2)); p.use=''
    return F
def o_reload(i,H):
    F=[]
    for j in range(5):
        p=stand(3.7,1.4,-1.2,.3); H.gun(p,((-3.6,-1.6,6.4),(.10,.55,.8))); R,P=p.wpn; p.hand['l']=[p.cP+V(7,-7.4,2),p.cP+V(5.6,-9.0,3.6),P+R@V(.6,-4.2,.2),P+R@V(.2,-2.4,0),P+R@V(.4,2.4,.6)][j]; p.elb['l']=V(1,-.5,-.1)
        if j in (1,2,3): p.head(12)
        F.append(p)
    return F
def o_throw(i,H): return throw(i,with_(Sling(None,False)))

# ---------- 나팔수 ----------
def bug_low(p): R=ry(-16)@rx(30); p.extra['bug']=(R,p.hand['r']+R@V(0,0,-2.4)+V(0,.3,.8))
def b_blow(i,H):
    F=[]
    for j in range(4):
        p=stand(3.7,2.2,-2.2,(.6,0,0,.2)[j]); p.lean((-6,-15,-13,-8)[j]); p.headflat(.75); H.gun(p); m=p.nP+p.nR@V(0,2.2,7.0); d=V(*[(.30,.38,.9),(.16,.42,.9),(.0,.50,.9),(-.18,.62,.8),(-.62,.60,.6)][i]); d[1]+=(-.12,.04,.08,0)[j]; R=frame(d); q=m if i!=N_ else m+V(-5.0,1.0,-1); p.extra['bug']=(R,q)
        p.hand['r']=q+R@V(-.4,-1.4,3.0); p.elb['r']=V(-1,-.5,.1); p.hand['l']=p.cP+V(7.4,-6.2,1.0); p.elb['l']=V(1,.1,-.6); p.stretch=1.1; p.face='blow'; F.append(p)
    return F

# ---------- 의무병 ----------
def bag_hand(p): pass
def md_heal(i,H):
    """무릎 꿇고 붕대를 감는다"""
    F=[]
    for j in range(4):
        p=kneel(i,H,lean=20); H.gun(p); p.up(0,(0,-.4,0,-.4)[j],0); p.head(12); a=2*pi*j/4; c=p.cP+V(0,-6.4,7.6); p.hand['r']=c+V(-2.2+1.4*cos(a),1.8*sin(a),0); p.hand['l']=c+V(2.4-1.0*cos(a),-1.4*sin(a),.4); p.elb['r']=V(-1,-.2,-.2); p.elb['l']=V(1,-.2,-.2); p.extra['item']=(ry(90),p.hand['r']+V(1.4,.6,1.2)); p.extra['bagw']=(I,V(7.0,0,4.6)); p.stretch=1.08; F.append(p)
    return F
# ---------- 공병 ----------
def e_dig(i,H):
    F=[]
    for j in range(4):
        p=stand(4.0,3.0,-2.6,(1.4,2.4,1.4,.8)[j]); p.lean((18,28,16,4)[j],(-10,-8,6,24)[j]); p.headflat(.8); H.gun(p); c=p.cP
        P0=[V(-1.0,-5.4,8.0),V(-.4,-7.4,8.2),V(-.4,-4.0,8.6),V(-3.4,.8,6.6)][j]; d=[V(.06,-.92,.42),V(.04,-.90,.44),V(.0,-.20,1),V(-.72,.50,.46)][j]
        if i==N_: P0=P0+V(-4.6,2.0,-1.0)
        R=frame(d,(0,0,1) if j<2 else (0,1,0)); p.extra['shv']=(R,c+P0); p.hand['r']=c+P0+R@V(0,.4,-5.6); p.hand['l']=c+P0+R@V(0,.4,1.4); p.elb['r']=V(-1,-.1,-.3); p.elb['l']=V(1,-.3,0); p.stretch=1.12
        if j in (2,3): p.extra['clod']=(I,c+P0+R@V(0,1.6,10.4)+V(0,(0,0,0,1.6)[j],0))
        F.append(p)
    return F

def e_melee(i,H):
    """야전삽을 머리 위로 치켜들었다가 크게 내려친다"""
    F=[]; K_=[(-1.2,-6,-22,(-4.0,2.0,4.0),(-.30,.90,-.10)),(-2.4,-14,-30,(-3.4,9.0,1.0),(-.10,.70,-.80)),(1.6,12,14,(-.8,4.0,9.0),(.05,.45,.90)),(3.0,22,22,(-.2,-2.6,10.2),(.04,-.42,.92)),(2.0,16,12,(-.8,-4.0,8.6),(.06,-.55,.84)),(-.2,2,-6,(-3.0,-3.2,5.6),(.30,.35,.85))]
    for j,(z,ln,tw,g,d) in enumerate(K_):
        p=stand(3.7,2.2,-2,.6); p.up(0,(0,.8,.2,-.6,-.4,0)[j],z); p.foot('l',3.3,(0,1.2,.5,0,0,0)[j],(2,2.6,5.4,6.6,5.6,2.6)[j],yaw=4); p.foot('r',-3.9,0,(-2.4,-3,-3.2,-3.8,-3.2,-2)[j],yaw=-40,pitch=(0,0,16,28,14,0)[j]); p.lean(ln,tw); p.headflat(); H.gun(p); q=V(*g); dd=V(*d)
        if i==N_: q=q+V(-5.4,2.4,-1.2); dd=dd+V(-.20,.40,0)
        if i==S_: q=q+V(-1.6,0,0); dd=dd+V(-.22,0,0)
        R=frame(dd,(0,1,0) if j!=1 else (0,.5,1)); c=p.cP; p.stretch=1.25; p.extra['shv']=(R,c+q+R@V(0,0,3.0)); p.hand['r']=c+q+R@V(0,.3,1.0); p.hand['l']=c+q+R@V(0,.3,-3.0); p.elb['r']=V(-1,-.2,.2); p.elb['l']=V(1,-.4,.2); p.face='shout' if j in (2,3) else 'aim'; F.append(p)
    return F

# ---------- 민간인 ----------
def cv_idle(i,H): return h_idle(i,H)
def cower(i,H):
    """머리를 감싸고 웅크린다"""
    p=stand(); p.hP=V(0,4.6,-1.2); p.cP=V(0,12.8,.4); p.nP=V(0,16.6,1.4); p.foot('l',3.0,0,2.0,yaw=8); p.knee('l',.2,.8,1); p.foot('r',-3.0,0,1.0,yaw=-8); p.knee('r',-.2,.8,1); p.lean(16); p.headflat(); p.head(10); p.wpn=None; p.use=''
    for k,sg in (('r',-1),('l',1)): p.hand[k]=p.nP+V(sg*7.6,7.0,3.4); p.elb[k]=V(sg,-.3,.6)
    p.stretch=1.05; p.face='closed'
    if H.carry: H.carry(p)
    return [p]
def mk(base=RIFLE,**k): d=dict(base); d.update(k); return {a:v for a,v in d.items() if v}
GUNNER=mk(aim=(g_aim,1,1,1),fire=(g_fire,3,16,0),reload=(g_reload,5,6,0),crouch=(g_aim,1,1,1),crouchfire=(g_fire,3,16,0),melee=(butt,6,12,0))
CART=mk(idle=(c_idle,4,4,1),walk=(c_push('Walking_A',6,14,0),6,8,1),run=(c_push('Running_A',8,20,0),8,12,1),aim=(c_aim,1,1,1),fire=(c_fire,3,16,0),reload=(c_reload,5,6,0),crouch=(c_aim,1,1,1),crouchfire=(c_fire,3,16,0),melee=(butt_free,6,12,0))
MORTAR=mk(aim=(m_aim,1,1,1),fire=(m_fire,3,9,0),reload=(m_reload,5,7,0),crouch=(m_aim,1,1,1),crouchfire=(m_fire,3,9,0),melee=(punch,6,12,0))
TUBE=mk(reload=(t_reload,5,6,0),melee=(butt,6,12,0))
SMG=mk(melee=(butt,6,12,0),fire=(fire,3,18,0),crouchfire=(crouchfire,3,18,0))
PISTOL=mk(melee=(o_melee,6,12,0),reload=(o_reload,5,6,0),blow=(o_blow,4,6,1))
GREN=mk(idle=(h_idle,4,4,1),walk=(h_walk,6,8,1),run=(h_run,8,13,1),aim=(th_aim,1,1,1),fire=(th_fire,3,11,0),reload=(h_idle,4,4,0),crouch=(h_crouch,1,1,1),crouchfire=(th_fire,3,11,0),melee=(punch,6,12,0))
FREE=mk(idle=(h_idle,4,4,1),walk=(h_walk,6,8,1),run=(h_run,8,13,1),crouch=(h_crouch,1,1,1),melee=(punch,6,12,0))
CIV=dict(idle=(cv_idle,4,3,1),walk=(h_walk,6,7,1),run=(h_run,8,12,1),crouch=(cower,1,1,1),cheer=RIFLE['cheer'])
