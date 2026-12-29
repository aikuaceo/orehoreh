# 샘골 마을 짓기: 열두 구역 × (폐허·복구·온기) 모형과 땅, 사람, 기차. 그늘(AO)은 블렌더 Cycles 로 굽는다.
# 실행: test/heavy /opt/art/bin/python tools/g2/town/town.py [nobake]
import sys,os,json,math,base64,time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); G=os.path.abspath(HERE+'/../../..')
from parts import *; from land import *
OUT=G+'/g2/assets/ui/town'; os.makedirs(OUT,exist_ok=True); hf=lambda x,z:float(H(x,z))
IND=(.45,.52,.66); OCH=(.90,.70,.42); OFF=(1,.97,.90); RED=(.74,.33,.25); GRN=(.56,.63,.44); IRON=(.24,.25,.27)
S={}   # (구역,상태) → Geo
def geo(k,st):
    if (k,st) not in S: g=Geo(seed=hash((k,st).__repr__().encode().hex())%9999 if False else sum(map(ord,k+st))*7+3); g.hfn=hf; S[k,st]=g
    return S[k,st]
def at(k,st): x,z,r=BL[k][:3]; g=geo(k,st); return g.push(x,padlevel(k),z,r)
def local(k):  # 구역 안 좌표에서 땅 높이(담·울타리·나무용)
    x0,z0,r=BL[k][:3]; c,s=math.cos(r),math.sin(r); y0=padlevel(k); return lambda x,z:hf(x0+c*x+s*z,z0-s*x+c*z)-y0
def rubble(g,n,rx,rz,mat='stone',tint=(.62,.61,.60)):
    for i in range(n): a=g.rng.uniform(-1,1,2); s=g.rng.uniform(.10,.30); x,z=a[0]*rx,a[1]*rz; g.rock((x,g.hfn(x,z)+s*.25,z),s,mat,tint)
CR=[]
def crater(g,x,z,r): 
    w=g.O+g.R@np.array([x,0,z],float); CR.append((round(float(w[0]),2),round(float(w[2]),2),r))
    for i in range(int(16*r)): a=g.rng.uniform(0,6.28); q=r*g.rng.uniform(.85,1.25); s=g.rng.uniform(.10,.26); g.rock((x+math.cos(a)*q,g.hfn(x+math.cos(a)*q,z+math.sin(a)*q)+s*.2,z+math.sin(a)*q),s,'rubble',(.55,.53,.50))
# ── 우물 ──
def well():
    k='well'; L=local(k)
    with at(k,'ruin') as g:
        g.hfn=L
        for i in range(16): a=i/16*6.28; s=.30; g.rng.random()<.6 and g.rock((math.cos(a)*1.05,.18+g.rng.uniform(0,.3),math.sin(a)*1.05),s,tint=(.6,.6,.61)); 
        g.cyl((0,-.3,0),(0,.05,0),.95,.95,'burnt',(.35,.35,.36),seg=12); rubble(g,26,3.4,3.2); g.beam((-1.3,.1,.4),(1.2,.9,-.3),.16,.16,'char'); g.beam((-1.2,0,-1),(-1.35,1.5,-1.1),.15,.15,'char'); g.beam((.6,.1,1.4),(2.2,.15,.6),.14,.14,'char'); g.rock((2.4,.1,1.8),.34)
    with at(k,'built') as g:
        g.hfn=L
        for i in range(26): a=i/26*6.28+g.rng.uniform(-.1,.1); q=2.0+.55*(i%2); g.rock((math.cos(a)*q,.03,math.sin(a)*q),.36,'cobble',(.95,.95,.92),sq=(1,.25,.9),part=.05)
        g.lathe([(2.0,-.1),(2.0,.07),(1.2,.10)],'stone',(1.02,1,.96),seg=20,part=.08,smooth=False)
        for j in range(4):
            for i in range(13): a=(i+.5*(j%2))/13*6.283; g.rock((math.cos(a)*1.02,.18+j*.215,math.sin(a)*1.02),.21,tint=(1.02,1,.96),sq=(1.1,.62,.85),rough=.12,part=.15+j*.06)
        g.lathe([(1.18,.93),(1.18,1.05),(.78,1.05),(.78,.5)],'stone',(1.12,1.1,1.05),seg=16,part=.42,smooth=False); g.cyl((0,.40,0),(0,.42,0),.78,.78,'plain',(.10,.20,.24),seg=16,part=.42)
        for sx in (-1,1): g.box((sx*1.45,1.2,0),(.17,2.5,.17),'wood',WD,part=.5)
        g.box((0,2.42,0),(3.3,.17,.17),'wood',WD,part=.56); thatch(g,2.7,1.5,.85,2.42,ov=.45,p=.66,ropes=False); g.cyl((-1.2,1.85,0),(1.2,1.85,0),.09,.09,'newwood',seg=8,part=.6); g.tube([(0,1.85,.09),(0,1.2,.10)],.02,'plain',(.75,.62,.42),seg=3,part=.7); g.lathe([(.17,0),(.22,.34)],'newwood',seg=9,c=(0,.92,.1),part=.72); g.quad((-.2,1.24,-.1),(.2,1.24,-.1),(.2,1.24,.3),(-.2,1.24,.3),'plain',(.2,.34,.38),part=.72)
    with at(k,'life') as g:
        g.hfn=L
        for (x,z,r) in ((-2.0,1.5,.34),(-2.6,.9,.27),(2.2,1.7,.30)): jar(g,x,L(x,z),z,r,(.30,.19,.13))
        g.lathe([(.5,0),(.62,.3),(.6,.30),(.5,.12)],'newwood',seg=12,c=(1.7,.06,2.4)); basket(g,2.5,0,2.4,.36,(.55,.66,.30)); basket(g,-1.6,.02,2.5,.33,(.9,.88,.8))
        a,b=(-4.4,-3.0),(-.6,-3.6); [g.cyl((p[0],L(*p),p[1]),(p[0],L(*p)+2.1,p[1]),.05,.04,'wood',seg=5) for p in (a,b)]; g.tube([(a[0]+(b[0]-a[0])*t,2.05-.5*t*(1-t),a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,9)],.015,'plain',(.7,.6,.45),seg=3)
        for i,c in enumerate(((1.02,1,.96),(.55,.62,.78),(1.02,1,.97),(.86,.52,.44))): t=.12+i*.21; p=np.array(a)+(np.array(b)-np.array(a))*t; q=np.array(a)+(np.array(b)-np.array(a))*(t+.16); y=2.05-.5*(t+.08)*(1-t-.08); g.quad((p[0],y-1.05,p[1]),(q[0],y-1.05,q[1]),(q[0],y,q[1]),(p[0],y,p[1]),'cloth',c,flag=SWAY,two=True)
        for i in range(12): a=g.rng.uniform(0,6.28); q=g.rng.uniform(3.0,4.2); x,z=math.cos(a)*q,math.sin(a)*q; foliage(g,(x,L(x,z)+.18,z),(.4,.22,.4),14,[hx('#7fa048'),hx('#a5bb58'),hx('#e7d36a')],size=.24)
        lamp(g,1.45,2.0,.25,.14,hang=.36)
# ── 초가 골목 ──
HO=[(-8.6,-1.5,.16,7.2,'KDW'),(1.6,-3.0,-.05,8.0,'KDOD'),(9.8,1.5,-.24,6.4,'DDK')]
def homes1():
    k='homes1'; L=local(k)
    with at(k,'ruin') as g:
        g.hfn=L
        for i,(x,z,r,w,f) in enumerate(HO):
            with g.push(x,0,z,r): ruinhouse(g,w,4.2,2.2,'clay','thatch',keep=(.55,.40,.62)[i])
        wallrun(g,[(-13.5,5.2),(-9,6.2),(-4,6.0)],1.0,None,brk=.8,tint=(.7,.7,.7)); wallrun(g,[(1.5,6.4),(7,6.0),(12.6,6.6)],1.0,None,brk=.85,tint=(.7,.7,.7)); rubble(g,40,13,8); stump(g,-13,-6,3); stump(g,5.6,-7.6,2.6); stump(g,13.2,-4,2.4); crater(g,-3.6,2.6,1.5); g.lathe([(.25,0),(.38,.3),(.40,.55),(.28,.6)],'plain',(.3,.19,.13),seg=9,c=(5.1,0,1.8))
    with at(k,'built') as g:
        g.hfn=L
        for i,(x,z,r,w,f) in enumerate(HO):
            p0=i*.06
            with g.push(x,0,z,r): 
                plinth(g,w+1.0,5.4,.36); timber(g,w,4.2,2.15,.36,len(f),f,'clay',recess=1.05 if i!=2 else .8); g.box((.6 if i==0 else 0,.66,1.62),(w*.62,.08,.92),'newwood',(.92,.86,.78),part=.55); thatch(g,w,4.2,1.75,2.42,p=.66+p0); chimney(g,-w/2-.75,-1.2,1.7)
        for a in ([(-13.6,5.6),(-9.2,6.4),(-3.6,6.3)],[(.8,6.4),(7,6.1),(13.0,6.6)],[(-13.6,5.6),(-14.3,-1)],[(13.0,6.6),(14.2,1.5)]): wallrun(g,a,1.05,'thatch')
        fence(g,[(-4.4,-1),(-4.0,3.5)]); fence(g,[(6.3,-2.4),(5.8,3.4)])
    with at(k,'life') as g:
        g.hfn=L
        for i,(x,z) in enumerate(((3.4,1.1),(4.0,1.5),(3.7,2.0),(4.5,1.0),(3.2,1.7),(4.4,2.0),(-5.6,1.4),(-5.3,2.0),(-5.9,2.1))): jar(g,x,0,z,.24+.10*g.rng.random())
        tree(g,-12.4,-6.6,6.4,'persim'); tree(g,6.0,-7.6,6.0,'persim'); tree(g,13.4,-5,5.4,'gold')
        for (x,z,w,d,c) in ((-1.0,4.2,3.6,1.7,'#8fae4e'),(9.6,5.0,4.2,1.3,'#7d9a45')): crops(g,x,z,w,d,3,hx(c),.34,wide=.22,step=.3)
        for i in range(9): x=2.2+(i%5)*.13; g.tube([(-10.6+i*.32,2.62-.05*(i%2),1.92),(-10.6+i*.32,2.15,1.95)],.035,'plain',(.80,.20,.12) if i%2 else (.92,.80,.45),seg=4)
        for (x,z,r) in ((-6.8,3.3,.4),(-7.7,3.6,.36),(1.0,2.6,.42)): basket(g,x,0,z,r,(.80,.22,.12) if x<-7 else (.93,.82,.5))
        g.grid(lambda u,v:np.array([-11.4+u*2.4,.04+.02*math.sin(u*9),2.6+v*1.6]),6,4,'thatch',(1.05,.9,.62),flip=True); 
        for i in range(60): a=g.rng.random(2); g.ball((-11.3+a[0]*2.2,.09,2.7+a[1]*1.4),.075,'plain',(.82,.16,.10),lv=0,sq=(1.6,.5,.7))
        for (x,z,h) in ((-8.6,3.7,1.9),(1.6,2.2,1.9),(9.8,4.8,1.9)): lamp(g,x+2.0,2.0,z-.9,.15,hang=.35)
        for (x,z) in ((-3.0,5.4),(.2,5.5),(12.3,5.4),(-13.0,3)): foliage(g,(x,.4,z),(.55,.45,.55),36,[hx('#8aa646'),hx('#c9563a'),hx('#e8d16a')],size=.26)
# ── 기와집 ──
def homes2():
    k='homes2'; L=local(k); H1=(-1.0,-3.6,0,11,5.0); H2=(-8.0,3.0,pi/2,7.0,4.0)
    with at(k,'ruin') as g:
        g.hfn=L
        with g.push(H1[0],0,H1[1]): ruinhouse(g,11,5,2.5,'white','giwa',keep=.62,y0=.6)
        with g.push(H2[0],0,H2[1],H2[2]): ruinhouse(g,7,4,2.2,'white','giwa',keep=.38,y0=.35)
        wallrun(g,[(-11,8.2),(-5,8.6),(-1,8.4)],1.3,None,brk=.7,tint=(.7,.7,.72)); wallrun(g,[(3,8.4),(11,8.2),(11.4,0)],1.3,None,brk=.8,tint=(.7,.7,.72)); rubble(g,34,10,8); crater(g,4.6,3.4,1.7); stump(g,9.4,-6,3.2)
        for i in range(26): q=g.rng.uniform(-1,1,2); g.box((q[0]*6,.08,1.8+q[1]*2.2),(.30,.05,.24),'giwa',(.75,.76,.8),rot=rotY(g.rng.uniform(0,6))@rotX(g.rng.uniform(-.5,.5)),b=0)
    with at(k,'built') as g:
        g.hfn=L
        with g.push(H1[0],0,H1[1]): plinth(g,12.4,7.0,.62); timber(g,11,5,2.5,.62,5,'DOODD','white',recess=1.2); g.box((0,1.0,1.9),(10.8,.09,1.2),'newwood',(.92,.84,.74),part=.55); giwa(g,11,5,2.5,3.10,hip=True)
        with g.push(H2[0],0,H2[1],H2[2]): plinth(g,8.0,5.4,.35); timber(g,7,4,2.2,.35,3,'KDD','white',recess=.8); giwa(g,7,4,2.0,2.52,hip=False,ov=.7,p=.74)
        for i in range(3): g.box((-1.0,.12+i*.18,.3-i*.34),(2.4,.24,.42),'stone',(1.1,1.08,1.04),part=.12)
        for a in ([(-11,8.4),(-2.0,8.4)],[(2.0,8.4),(11.2,8.4)],[(11.2,8.4),(11.4,-7)],[(-11.4,8.4),(-11.6,-1)]): wallrun(g,a,1.35,'giwa',th=.46)
        for sx in (-1,1): g.box((sx*1.55,1.35,8.4),(.24,2.7,.24),'wood',WD,part=.5)
        with g.push(0,0,8.4): giwa(g,2.8,1.0,.8,2.62,ov=.45,hip=False,p=.8,gap=.3)
        g.box((0,2.5,8.4),(3.3,.2,.2),'wood',WD,part=.6); g.quad((-1.4,.15,8.4),(-1.0,.15,7.1),(-1.0,2.3,7.1),(-1.4,2.3,8.4),'wood',two=True,part=.7,uv=((0,0),(.9,0),(.9,1.5),(0,1.5))); g.quad((1.4,.15,8.4),(1.0,.15,7.1),(1.0,2.3,7.1),(1.4,2.3,8.4),'wood',two=True,part=.7,uv=((0,0),(.9,0),(.9,1.5),(0,1.5)))
    with at(k,'life') as g:
        g.hfn=L; g.box((8.4,.14,-3.2),(4.0,.28,3.0),'stone',(1.02,1,.97),b=.05,sub=(4,1,3))
        for i in range(15): jar(g,6.9+(i%5)*.76+g.rng.uniform(-.06,.06),.28,-4.2+(i//5)*.86,.25+.13*(1-(i//5)/2)+.05*g.rng.random())
        tree(g,9.2,4.6,6.2,'red'); tree(g,-9.8,-7.6,7.0,'pine',.6); foliage(g,(5.2,.45,6.9),(1.5,.5,.5),70,[hx('#8aa646'),hx('#e6a5b0'),hx('#f1d9dd')],size=.24); foliage(g,(-4.6,.4,7.2),(1.7,.45,.4),64,[hx('#7d9a45'),hx('#e8c84e')],size=.24)
        with g.push(4.6,0,3.0,.2): g.box((0,.42,0),(3.0,.10,2.0),'newwood',(1,.92,.80),sub=(4,1,3)); [g.box((sx*1.3,.2,sz*.8),(.12,.4,.12),'wood') for sx in (-1,1) for sz in (-1,1)]; basket(g,.7,.47,.3,.3,(.95,.42,.10)); basket(g,-.8,.47,-.3,.28,(.93,.82,.5))
        for x in (-3.4,1.4): lamp(g,x,2.55,-.35,.16,hang=.4)
        for x in (-1.55,1.55): lamp(g,x,2.0,8.75,.16,hang=.4)
# ── 장터 ──
def market():
    k='market'; L=local(k); ST=[(-7.6,-4.2,.10,3.0,2.2,OFF,None),(-3.4,-5.6,-.05,3.0,2.2,IND,(1,.97,.9)),(5.8,-5.2,-.10,3.2,2.2,OCH,None),(8.4,.4,-1.25,3.0,2.1,OFF,(.80,.42,.32)),(-8.4,2.2,1.30,3.0,2.1,GRN,None),(3.6,4.4,.06,2.8,2.0,OFF,None)]
    with at(k,'ruin') as g:
        g.hfn=L
        for i,(x,z,r,w,d,c,s) in enumerate(ST):
            with g.push(x,0,z,r):
                for sx in (-1,1): g.beam((sx*w/2,0,-d/2),(sx*w/2+g.rng.uniform(-.6,.6),g.rng.uniform(.6,1.9),-d/2+g.rng.uniform(-.5,.5)),.10,.10,'char')
                g.box((g.rng.uniform(-.5,.5),.32,.2),(1.9,.08,.9),'char',(2.2,2.0,1.8),rot=rotZ(g.rng.uniform(-.5,.5))@rotY(g.rng.uniform(-.6,.6))); ph=g.rng.uniform(0,6); g.grid(lambda u,v:np.array([(u-.5)*w*.95,.10+.16*abs(math.sin(u*7+ph)*math.sin(v*5+ph)),(v-.4)*d]),9,6,'cloth',np.array(c)*.48,flip=True)
                for q in range(3): g.box((g.rng.uniform(-1.4,1.4),.17,g.rng.uniform(-.4,1.4)),(.42,.34,.42),'wood',(.7,.68,.66),rot=rotY(g.rng.uniform(0,3))@rotX(g.rng.uniform(-.7,.7)))
        with g.push(-.2,0,-7.4): ruinhouse(g,6.5,3.6,2.3,'clay','thatch',keep=.4)
        crater(g,1.4,.4,2.0); rubble(g,46,11,8)
        with g.push(-3.4,0,2.0,.7): [g.lathe([(.62,0),(.66,.05),(.60,.09)],'char',(1.8,1.6,1.4),seg=14,c=(sx,.35,0)) for sx in (0,)]; g.beam((-1.6,.15,0),(1.6,.55,.1),.10,.10,'char'); g.box((0,.45,.4),(1.5,.08,1.0),'char',(2,1.8,1.6),rot=rotZ(.24))
    with at(k,'built') as g:
        g.hfn=L
        for i,(x,z,r,w,d,c,s) in enumerate(ST):
            with g.push(x,0,z,r): awning(g,w,d,2.0,c,.55+i*.05,s); g.box((0,.66,.25),(w-.35,.07,1.1),'newwood',(1,.94,.84),part=.5,sub=(4,1,2)); [g.box((sx*(w/2-.35),.32,.25+sz*.42),(.08,.64,.08),'wood',part=.45) for sx in (-1,1) for sz in (-1,1)]
        with g.push(-.2,0,-7.4): plinth(g,7.4,4.6,.25); timber(g,6.6,3.8,2.2,.25,3,'OOD','clay',recess=.0); thatch(g,6.6,3.8,1.7,2.36,p=.68)
        signbox(g,(-1.4,2.18,-5.36),1.7,.62,(0,.25,.5,.5),part=.9)
        with g.push(-3.0,.25,-6.6): g.box((0,.32,0),(1.9,.64,.9),'clay',(.85,.8,.74),part=.5); [g.lathe([(.36,0),(.40,.10),(.34,.14)],'plain',(.16,.16,.17),seg=12,c=(sx,.62,0),part=.6) for sx in (-.45,.45)]
    with at(k,'life') as g:
        g.hfn=L; P=[((.93,.40,.10),(.86,.20,.14)),((.62,.72,.36),(.95,.93,.85)),((.92,.80,.46),(.70,.30,.16)),((.40,.24,.34),(.95,.66,.20)),((.90,.89,.80),(.55,.66,.30)),((.72,.36,.20),(.88,.78,.50))]
        for i,(x,z,r,w,d,c,s) in enumerate(ST):
            with g.push(x,0,z,r):
                for j in range(5):
                    xx=-w/2+.5+j*(w-1.0)/4; cc=P[i][j%2]
                    if i==3 and j%2==0: g.box((xx,.80,.25),(.42,.18+.1*(j%3),.62),'cloth',[IND,OFF,RED,GRN,OCH][j],b=.03)
                    elif i==4: jar(g,xx,.70,.2,.17+.05*(j%2),(.42,.40,.36) if j%2 else (.55,.50,.42),lid=False)
                    else:
                        for q in range(9): g.ball((xx+(q%3-1)*.15,.77+(.10 if q==4 else 0),.25+(q//3-1)*.17),.095,'plain',np.array(cc)*g.rng.uniform(.88,1.1),lv=0)
                basket(g,w/2+.35,0,.9,.36,P[i][0]); basket(g,w/2+.1,0,1.6,.32,P[i][1]) if i%2 else sack(g,-w/2-.2,0,1.0,.36)
        for (x,z,r) in ((-2.2,-3.9,0),(.4,-3.9,.05)):
            with g.push(x,0,z,r): g.box((0,.62,0),(1.7,.07,.72),'newwood'); [g.box((sx*.7,.3,0),(.08,.6,.5),'wood') for sx in (-1,1)]; [g.box((0,.32,sz*.72),(1.6,.06,.26),'newwood',(.9,.85,.76)) for sz in (-1,1)]; [g.lathe([(.05,0),(.11,.09),(.10,.09)],'plain',(.95,.94,.90),seg=8,c=(sx,.655,.12)) for sx in (-.5,0,.5)]
        with g.push(-3.0,.25,-6.6): [g.cyl((sx,.72,0),(sx,.725,0),.33,.33,'plain',(.86,.78,.62),seg=12) for sx in (-.45,.45)]; g.quad((-.75,.08,.46),(.75,.08,.46),(.75,.36,.46),(-.75,.36,.46),'plain',(1,.45,.12),flag=FIRE)
        # 소달구지
        with g.push(-1.6,0,2.4,.5): g.box((0,.72,0),(2.2,.10,1.3),'newwood',(.9,.82,.7),sub=(3,1,2)); [g.box((0,.92,sz*.63),(2.2,.30,.06),'newwood',(.85,.76,.62)) for sz in (-1,1)]; [wheel(g,(sx*0,.55,sz*.82),.55) for sx in (1,) for sz in (-1,1)]; [g.beam((1.0,.70,sz*.45),(2.9,.78,sz*.36),.08,.08,'wood') for sz in (-1,1)]; [sack(g,-.6+j*.55,.78,(-1)**j*.24,.34) for j in range(3)]; crate(g,(.75,.77,.1),.44,.2)
        pts=[(-9.6,2.9),(-3,3.4),(3.6,2.9),(9.4,3.2)]; [g.cyl((x,0,zz),(x,3.3,zz),.06,.05,'wood',(1.1,1,.9),seg=6) for x,zz in ((-9.6,-1.6),(9.9,-2.6))]
        A,B=np.array([-9.6,3.25,-1.6]),np.array([9.9,3.25,-2.6]); line=lambda t:A+(B-A)*t-np.array([0,1.1*4*t*(1-t)*.5,0]); g.tube([line(t) for t in np.linspace(0,1,22)],.016,'plain',(.25,.22,.2),seg=3)
        for i in range(9): p=line((i+.7)/9.4); lamp(g,p[0],p[1]-.24,p[2],.15)
def wheel(g,c,r,ax='z',mat='wood',spokes=8,part=.9,w=.09):
    a=[2*pi*i/18 for i in range(19)]; g.tube([(c[0]+math.cos(t)*r,c[1]+math.sin(t)*r,c[2]) for t in a],.055,mat,(1,.9,.8),seg=4,part=part); [g.beam((c[0],c[1],c[2]),(c[0]+math.cos(2*pi*i/spokes)*r,c[1]+math.sin(2*pi*i/spokes)*r,c[2]),.05,.05,mat,part=part,b=0) for i in range(spokes)]; g.cyl((c[0],c[1],c[2]-w),(c[0],c[1],c[2]+w),.10,.10,mat,seg=8,part=part)
# ── 진료소 ──
def clinic():
    k='clinic'; L=local(k)
    with at(k,'ruin') as g:
        g.hfn=L
        with g.push(-1.6,0,-1.6): ruinhouse(g,9,5.2,2.8,'white','tin',keep=.66,y0=.3)
        for i in range(9): q=g.rng.uniform(-1,1,2); g.box((-1.6+q[0]*5,.25+g.rng.uniform(0,.5),-1.4+q[1]*3.4),(1.5,.03,.8),'tin',(.7,.66,.62),rot=rotY(g.rng.uniform(0,6))@rotX(g.rng.uniform(-.7,.7)),b=0)
        rubble(g,30,8,6); crater(g,5.4,2.8,1.5); stump(g,7.2,-4,2.8)
    with at(k,'built') as g:
        g.hfn=L
        with g.push(-1.6,0,-1.6):
            plinth(g,9.8,6.0,.34,rocks=False); timber(g,9,5,2.7,.34,5,'WWDWW','white',(1.03,1.02,1),side='PW',wood=(1.0,.94,.86),back='PWPWP'); a,b=5.1,3.2
            for sg in (1,-1): g.grid(lambda u,v,sg=sg:np.array([(2*u-1)*a,3.02+1.5*(1-v),sg*b*v]),10,6,'tin',(.72,.80,.80),flip=sg<0,uvfn=lambda u,v:((2*u-1)*a/1.7,v*3.5/1.7),part=.72); g.grid(lambda u,v,sg=sg:np.array([(2*u-1)*a,2.97+1.5*(1-v),sg*b*v]),6,2,'wood',(.6,.55,.5),flip=sg>0,part=.72)
            for sx in (-1,1): g.add([(sx*4.5,3.05,2.6),(sx*4.5,3.05,-2.6),(sx*4.5,4.35,0)],[(0,1,2) if sx>0 else (0,2,1)],'white',part=.6); [g.beam((sx*5.1,4.5,0),(sx*5.1,3.02,sz*3.2),.06,.20,'wood',(1.1,1,.9),part=.76) for sz in (-1,1)]
            g.cyl((3.2,3.6,-1.2),(3.2,5.3,-1.2),.13,.13,'tin',(.6,.58,.56),seg=8,part=.8); signbox(g,(0,2.82,2.72),2.0,.66,(0,0,.5,.25),part=.9)
            with g.push(0,0,3.1): [g.box((sx*1.0,1.3,.4),(.12,2.0,.12),'wood',(1.1,1,.9),part=.5) for sx in (-1,1)]; g.box((0,2.42,.15),(2.5,.06,1.4),'tin',(.72,.80,.80),rot=rotX(.24),part=.8)
    with at(k,'life') as g:
        g.hfn=L
        with g.push(6.0,0,-.6,-.25):   # 군용 천막
            Hh,w,d=2.5,2.2,2.6; prof=[(-w,0),(-w*.96,1.25),(0,Hh),(w*.96,1.25),(w,0)]; V=[];F=[];n=6
            for i in range(n+1):
                for (x,y) in prof: z=-d+2*d*i/n; V.append((x,y-(.10*math.sin(pi*i/n) if 0<abs(x)<w else 0),z))
            for i in range(n):
                for q in range(4): a_=i*5+q; F.append((a_,a_+5,a_+6,a_+1))
            g.add(V,F,'cloth',(.50,.52,.38),smooth=False); g.add([(-w,0,-d),(w,0,-d),(w*.96,1.25,-d),(0,Hh,-d),(-w*.96,1.25,-d)],[(1,0,4),(1,4,2),(2,4,3)],'cloth',(.46,.48,.35)); g.add([(-w,0,d),(-.55,0,d),(0,Hh,d),(-w*.96,1.25,d)],[(0,1,2),(0,2,3)],'cloth',(.52,.54,.40)); g.add([(w,0,d),(.55,0,d),(0,Hh,d),(w*.96,1.25,d)],[(1,0,2),(0,3,2)],'cloth',(.52,.54,.40)); g.quad((-.5,0,d-.3),(.5,0,d-.3),(.2,2.0,d-.3),(-.2,2.0,d-.3),'plain',(1,.70,.36),flag=WIN)
            for sx in (-1,1):
                for sz in (-1,0,1): g.tube([(sx*w*.96,1.25,sz*d),(sx*(w+1.1),0,sz*d*1.1)],.014,'plain',(.75,.7,.6),seg=3)
        with g.push(-3.8,0,3.0): g.box((0,.45,0),(2.2,.07,.42),'newwood'); [g.box((sx*.9,.22,0),(.07,.44,.36),'wood') for sx in (-1,1)]
        crate(g,(3.4,0,1.6),.55,.3,(.78,.82,.70)); crate(g,(3.9,0,2.2),.5,.9,(.78,.82,.70)); crate(g,(3.55,.55,1.7),.45,.6,(.78,.82,.70)); lamp(g,-1.6+1.35,2.2,2.2,.16,hang=.3); lamp(g,-1.6-1.35,2.2,2.2,.16,hang=.3); tree(g,-8.0,-4.6,5.6,'gold'); foliage(g,(-4.6,.3,1.9),(1.7,.36,.35),56,[hx('#7d9a45'),hx('#e6a5b0'),hx('#e8c84e')],size=.24)
        g.tube([(-7.6,2.2,2.2),(-5.6,2.0,2.6),(-3.6-.0,2.2,1.4)],.015,'plain',(.7,.6,.45),seg=3); g.cyl((-7.6,0,2.2),(-7.6,2.25,2.2),.05,.04,'wood',seg=5)
        for t in (.12,.38,.62): p=np.array([-7.6+t*4,1.98,2.2+t*.2]); g.quad((p[0],p[1]-1.1,p[2]),(p[0]+.85,p[1]-1.1,p[2]+.05),(p[0]+.85,p[1],p[2]+.05),(p[0],p[1],p[2]),'cloth',(1.05,1.04,1.0),flag=SWAY,two=True)
# ── 학교 ──
def school():
    k='school'; L=local(k); W=20
    with at(k,'ruin') as g:
        g.hfn=L
        with g.push(0,0,-4.6): ruinhouse(g,W,6.0,2.9,'white','tin',keep=.6,y0=.4)
        with g.push(-3,0,-4.6): [g.beam((sx,.4,-2.6),(sx+.4,3.6+g.rng.uniform(-.8,.4),0),.16,.16,'char') for sx in (-5,-1.5,2,7)]
        for i in range(12): q=g.rng.uniform(-1,1,2); g.box((q[0]*11,.12,1.5+q[1]*3),(.62,.05,.42),'char',(2,1.9,1.7),rot=rotY(g.rng.uniform(0,6))@rotX(g.rng.uniform(-.5,.5)),b=0)
        crater(g,5.2,3.8,2.2); crater(g,-7.4,5.6,1.3); rubble(g,46,13,9); g.beam((9.6,0,2.4),(11.4,3.6,1.8),.09,.09,'plain',(.5,.5,.5)); stump(g,-13,-2,3.4); stump(g,13.4,-6,3)
    with at(k,'built') as g:
        g.hfn=L
        with g.push(0,0,-4.6):
            plinth(g,W+1,7,.42,rocks=False); g.box((0,.42+1.45,0),(W-.1,2.9,5.7),'newwood',(.80,.86,.78),part=.35,sub=(14,4,4),b=.02,rep=1.9); 
            for i in range(9):
                x=-W/2+1.25+i*2.19
                if i==4: continue
                g.box((x,.42+1.65,2.86),(1.62,1.50,.10),'white',(1.05,1.05,1.02),part=.44,b=.01); [g.quad((x-.72+q*.74,.42+.98,2.925),(x-.72+q*.74+.68,.42+.98,2.925),(x-.72+q*.74+.68,.42+2.32,2.925),(x-.72+q*.74,.42+2.32,2.925),'plain',(.42,.54,.58),flag=WIN,part=.5) for q in (0,1)]; [g.box((x,.42+yy,2.95),(1.5,.05,.04),'white',part=.5,b=0) for yy in (1.42,1.86)]
            for sx in (-1,1): [g.quad((sx*(W/2-.02),1.4,z-.7*sx*-1),(sx*(W/2-.02),1.4,z+.7*sx*-1),(sx*(W/2-.02),2.7,z+.7*sx*-1),(sx*(W/2-.02),2.7,z-.7*sx*-1),'plain',(.42,.54,.58),flag=WIN,part=.5) for z in (-1.2,1.2)]
            a,b,Hh=W/2+.55,3.65,2.0
            for sg in (1,-1): g.grid(lambda u,v,sg=sg:np.array([(2*u-1)*a,3.30+Hh*(1-v),sg*b*v]),22,8,'slate',flip=sg<0,uvfn=lambda u,v:((2*u-1)*a/3,v*4.1/3),part=.72); g.grid(lambda u,v,sg=sg:np.array([(2*u-1)*a,3.24+Hh*(1-v),sg*(b-.02)*v]),8,2,'wood',(.6,.55,.5),flip=sg>0,part=.72); g.box((0,3.24,sg*b),(2*a,.16,.06),'white',part=.74,b=0)
            for sx in (-1,1): g.add([(sx*(W/2-.05),3.3,2.9),(sx*(W/2-.05),3.3,-2.9),(sx*(W/2-.05),5.0,0)],[(0,1,2) if sx>0 else (0,2,1)],'newwood',(.80,.86,.78),part=.6); [g.beam((sx*a,3.34+Hh,0),(sx*a,3.30,sz*b),.07,.20,'white',part=.76) for sz in (-1,1)]
            g.box((0,3.36+Hh,0),(2*a,.14,.3),'slate',(.8,.82,.85),part=.8)
            # 현관
            with g.push(0,0,3.6): g.box((0,.30,.5),(3.4,.24,2.0),'stone',(1.1,1.08,1.05),part=.2); [g.box((sx*1.3,1.7,1.2),(.20,2.7,.20),'white',part=.5) for sx in (-1,1)]; g.box((0,1.55,-.78),(1.9,2.3,.08),'wood',(.9,.8,.68),part=.5); g.quad((-.8,1.5,-.73),(.8,1.5,-.73),(.8,2.5,-.73),(-.8,2.5,-.73),'plain',(.42,.54,.58),flag=WIN,part=.55); g.add([(-1.9,3.0,1.6),(1.9,3.0,1.6),(0,4.15,1.6)],[(0,1,2)],'newwood',(.82,.88,.80),part=.7)
            with g.push(0,0,3.6):
                for sg in (1,-1): g.quad((0,4.28,1.8),(0,4.28,-1.6),(sg*2.1,3.0,-1.6),(sg*2.1,3.0,1.8),'slate',part=.78,two=True,uv=((0,0),(1.1,0),(1.1,.85),(0,.85)))
                signbox(g,(0,3.36,1.66),2.4,.62,(0,.5,.75,.75),part=.92,frame=False)
            g.cyl((6.0,4.2,-1.4),(6.0,6.3,-1.4),.28,.26,'stone',(.95,.82,.74),seg=8,part=.8)
        for x in (-5.6,5.6): g.box((x,.45,8.6),(.6,1.5,.6),'stone',(1.1,1.08,1.05),part=.3); 
        wallrun(g,[(-14.2,8.6),(-6.2,8.6)],.8,None,part=.3); wallrun(g,[(6.2,8.6),(14.2,8.6)],.8,None,part=.3)
        flagpole(g,-3.4,1.6,8.4,.95)
    with at(k,'life') as g:
        g.hfn=L
        with g.push(9.6,0,3.6,-.35): [g.beam((sx*1.7,0,sz*.8),(sx*1.7,2.7,0),.11,.11,'newwood') for sx in (-1,1) for sz in (-1,1)]; g.beam((-1.9,2.7,0),(1.9,2.7,0),.13,.13,'newwood'); [(g.tube([(x-.24,2.65,0),(x-.24,.55,.0)],.016,'plain',(.7,.6,.42),seg=3),g.tube([(x+.24,2.65,0),(x+.24,.55,.0)],.016,'plain',(.7,.6,.42),seg=3),g.box((x,.52,0),(.62,.05,.26),'newwood')) for x in (-.8,.8)]
        with g.push(-9.4,0,2.8,.3): g.beam((-1.8,.95,0),(1.8,.35,0),.30,.07,'newwood'); g.box((0,.32,0),(.26,.64,.4),'wood')
        with g.push(6.0,0,-.4): [g.cyl((sx*.55,0,0),(sx*.55,2.5,0),.07,.06,'wood',seg=6) for sx in (-1,1)]; g.box((0,2.5,0),(1.5,.12,.16),'wood'); g.lathe([(.26,0),(.22,.10),(.17,.28),(.08,.36)],'plain',(.80,.60,.26),seg=10,c=(0,2.02,0))
        for x in (-13.2,13.0): tree(g,x,-1.8,7.6,'gold')
        tree(g,13.2,-8.4,6.6,'red'); tree(g,-13.6,-8.6,7.4,'pine')
        for i in range(8): x=-9+i*2.55; abs(x)>2.2 and foliage(g,(x,.35,-.9),(.85,.36,.32),26,[hx('#7d9a45'),hx('#e88a9a'),hx('#f3e2e4'),hx('#e8c84e')],size=.24)
        for i in range(6): g.quad((-6+i*1.9,.03,3.2),(-6+i*1.9+.06,.03,3.2),(-6+i*1.9+.06,.03,6.2),(-6+i*1.9,.03,6.2),'plain',(1.1,1.08,1.0)) if i<4 else None
        lamp(g,-1.3,2.75,.42,.15,hang=.2); lamp(g,1.3,2.75,.42,.15,hang=.2)
# ── 방앗간 ──
def mill():
    k='mill'; L=local(k); y0=padlevel(k)
    with at(k,'ruin') as g:
        g.hfn=L
        with g.push(-.4,0,-.6): ruinhouse(g,6.4,4.4,2.4,'clay','thatch',keep=.5)
        c=(1.6,.7,4.2); [g.tube([(c[0]+math.cos(t)*2.0,c[1]-.6+math.sin(t)*2.0*.9,c[2]+(sd)*.42+math.sin(t)*.7) for t in np.linspace(.5+sd,4.2+sd,14)],.075,'char',(1.8,1.7,1.6),seg=4) for sd in (-1,1)]; [g.beam((c[0],c[1]-.5,c[2]),(c[0]+math.cos(a)*1.9,c[1]-.5+math.sin(a)*1.7,c[2]+math.sin(a)*.7),.09,.09,'char',(1.7,1.6,1.5)) for a in (.6,1.5,2.4,3.3)]; rubble(g,24,6,3.2); g.lathe([(.62,0),(.62,.26),(.12,.26),(.12,0)],'stone',(.7,.7,.7),seg=14,c=(-4.2,.1,2.2))
    with at(k,'built') as g:
        g.hfn=L
        with g.push(-.4,0,-.6): plinth(g,7.2,5.2,.3); timber(g,6.4,4.4,2.35,.3,3,'WKP','clay'); thatch(g,6.4,4.4,1.85,2.55,p=.68)
        # 물길(홈통)과 받침
        zc=float(sz(26.1))-BL[k][1]; yw=float(wl(26.1))-y0; [g.box((x,yw+1.7,zc-.1),(.14,4.6+yw*0,.14),'wood',part=.6) for x in (3.6,6.2)]
        g.beam((2.05,yw+4.42,zc-.1),(8.6,yw+4.72,zc-.1),.62,.07,'newwood',part=.7); [g.beam((2.05,yw+4.56,zc-.1+s_*.31),(8.6,yw+4.86,zc-.1+s_*.31),.06,.30,'newwood',(.9,.82,.7),part=.7) for s_ in (-1,1)]; g.quad((2.05,yw+4.52,zc-.38),(2.05,yw+4.52,zc+.18),(8.6,yw+4.82,zc+.18),(8.6,yw+4.82,zc-.38),'plain',(.55,.72,.76),part=.74)
        [g.box((1.6,yw+1.3,zc+s_*1.0),(.28,3.4,.28),'wood',part=.5) for s_ in (-1,1)]
    with at(k,'life') as g:
        g.hfn=L; [sack(g,-4.0+q*.7,(.02 if q<3 else .46),1.5+.1*(q%2),.38,q*.4) for q in range(3)]; [sack(g,-3.6+q*.7,.44,1.55,.36,q) for q in range(2)]
        with g.push(-5.3,0,-.6,.3): g.lathe([(.3,0),(.42,.25),(.48,.62),(.40,.62),(.30,.4)],'stone',(1.05,1.03,1),seg=12)
        g.grid(lambda u,v:np.array([-3.2+u*2.8,.05,2.5+v*1.1]),6,3,'thatch',(1.02,.9,.66),flip=True); g.grid(lambda u,v:np.array([-3.0+u*2.4,.09+.05*math.sin(u*pi)*math.sin(v*pi),2.65+v*.8]),8,4,'plain',(.95,.82,.50),flip=True); tree(g,-6.6,-3.0,6.2,'gold'); lamp(g,1.4,2.2,2.2,.15,hang=.35); lamp(g,-2.4,2.2,2.2,.15,hang=.35)
        for (x,z) in ((4.8,1.6),(5.4,.6),(-6.6,2.4)): foliage(g,(x,L(x,z)+.4,z),(.6,.5,.6),36,[hx('#8aa646'),hx('#b9a045'),hx('#d9a534')],size=.28)
def millwheel():
    g=Geo(5); r=2.15; w=.78
    for sd in (-1,1): g.tube([(math.cos(t)*r,math.sin(t)*r,sd*w/2) for t in np.linspace(0,2*pi,33)],.075,'newwood',(.86,.76,.62),seg=4); [g.beam((0,0,sd*w/2),(math.cos(i*pi/4)*r,math.sin(i*pi/4)*r,sd*w/2),.10,.08,'newwood',(.80,.70,.58),b=0) for i in range(8)]
    for i in range(16): a=i*pi/8; ca,sa=math.cos(a),math.sin(a); g.add([(ca*r*.86,sa*r*.86,-w/2),(ca*r*.86,sa*r*.86,w/2),(math.cos(a+.16)*r*1.10,math.sin(a+.16)*r*1.10,w/2),(math.cos(a+.16)*r*1.10,math.sin(a+.16)*r*1.10,-w/2)],[(0,1,2,3),(3,2,1,0)],'newwood',(.92,.82,.68))
    g.cyl((0,0,-1.25),(0,0,1.25),.15,.15,'wood',seg=10); return g
# ── 돌다리 ──
def bridge():
    k='bridge'; x0,zc=BL[k][:2]; zc=float(sz(x0)); yw=float(wl(x0)); HL=6.2; w=1.75; top=lambda z:max(hf(x0,zc-HL),hf(x0,zc+HL))*0+float(np.interp(z,[-HL,HL],[hf(x0,zc-HL),hf(x0,zc+HL)]))+.95*(1-(z/HL)**2)
    def arch(z,R=2.6): return yw-.6+math.sqrt(max(0,(R+.05)**2-z*z)) if abs(z)<R else -9
    def build(g,cut=None,tint=(1,1,1)):
        n=30; zs=np.linspace(-HL,HL,n+1); 
        for i in range(n):
            a,b=zs[i],zs[i+1]; m=(a+b)/2
            if cut and cut[0]<m<cut[1]: continue
            ya,yb=top(a),top(b); la,lb=max(arch(a),yw-1.4),max(arch(b),yw-1.4)
            if la>ya-.5 : la=ya-.5
            if lb>yb-.5 : lb=yb-.5
            p=.1+.6*(1-abs(m)/HL)
            for sx in (1,-1): X=x0+sx*w; V=[(X,la,zc+a),(X,lb,zc+b),(X,yb,zc+b),(X,ya,zc+a)]; g.add(V,[(0,1,2,3) if sx<0 else (3,2,1,0)],'stone',tint,uv=[(a/2.2,la/2.2),(b/2.2,lb/2.2),(b/2.2,yb/2.2),(a/2.2,ya/2.2)],part=p)
            g.add([(x0-w,ya,zc+a),(x0+w,ya,zc+a),(x0+w,yb,zc+b),(x0-w,yb,zc+b)],[(3,2,1,0)],'cobble',np.array(tint)*1.02,uv=[(0,a/2.2),(1.6,a/2.2),(1.6,b/2.2),(0,b/2.2)],part=p); g.add([(x0-w,la,zc+a),(x0+w,la,zc+a),(x0+w,lb,zc+b),(x0-w,lb,zc+b)],[(0,1,2,3)],'stone',np.array(tint)*.6,part=p)
            if cut and (abs(m-cut[0])<.5 or abs(m-cut[1])<.5): zz=a if m>cut[1] else b; g.add([(x0-w,min(la,lb),zc+zz),(x0+w,min(la,lb),zc+zz),(x0+w,max(ya,yb),zc+zz),(x0-w,max(ya,yb),zc+zz)],[(0,1,2,3),(3,2,1,0)],'rubble',np.array(tint)*.8)
            if i%2==0:
                for sx in (1,-1): g.box((x0+sx*(w-.05),(ya+yb)/2+.16,zc+m),(.34,.42,(b-a)*2-.04),'stone',np.array(tint)*np.array([1.12,1.1,1.05]),b=.04,part=min(1,p+.15))
        for i in range(13):  # 홍예돌
            t=pi*(i+.5)/13; R=2.75; z=math.cos(t)*R; y=yw-.6+math.sin(t)*R
            if cut and cut[0]<z<cut[1]: continue
            for sx in (1,-1): g.box((x0+sx*(w+.03),y,zc+z),(.14,.56,.40),'stone',np.array(tint)*np.array([1.18,1.15,1.08]),rot=rotX(-(t-pi/2)),b=.03,part=.3+.3*math.sin(t))
    with geo(k,'ruin').push() as g: build(g,(-2.3,2.0),(.72,.72,.74)); [g.rock((x0+g.rng.uniform(-2.6,2.6),yw-.35+g.rng.uniform(0,.35),zc+g.rng.uniform(-2.4,2.4)),g.rng.uniform(.25,.62),tint=(.72,.72,.74)) for i in range(26)]; [g.beam((x0+q,top(-3)+.05,zc-3.2),(x0+q+.1,top(3)-.12+.1*q,zc+3.0),.30,.07,'char',(2.4,2.2,2.0)) for q in (-.35,.02)]
    with geo(k,'built').push() as g: build(g)
    with geo(k,'life').push() as g:
        for i,(x,z) in enumerate(((-3.6,3.3),(-5.0,3.6),(-6.4,4.0))): xx=x0+x; zz=float(sz(xx))+2.35; g.rock((xx,float(wl(xx))+.10,zz),.62,'stone',(1.1,1.08,1.04),sq=(1.2,.35,.8),lv=1); 
        basket(g,x0-4.3,hf(x0-4.3,float(sz(x0-4.3))+4.2),float(sz(x0-4.3))+4.2,.36,(.95,.94,.90)); basket(g,x0-5.8,hf(x0-5.8,float(sz(x0-5.8))+4.3),float(sz(x0-5.8))+4.3,.34,(.60,.66,.80))
        for sx in (-1,1):
            for sg in (-1,1): xx,zz=x0+sx*(w+.1),zc+sg*(HL-.3); y=top(sg*(HL-.3)); g.box((xx,y+.55,zz),(.34,1.1,.34),'stone',(1.15,1.12,1.06)); g.box((xx,y+1.35,zz),(.36,.42,.36),'plain',(1,.78,.46),flag=LAMP); giwacap(g,xx,y+1.60,zz,.46)
        for i in range(34):
            x=g.rng.uniform(-36,36); s_=g.rng.choice([-1,1]); z=float(sz(x))+s_*g.rng.uniform(2.9,3.9)
            if abs(x-x0)<3 or abs(x-26)<5: continue
            foliage(g,(x,hf(x,z)+.35,z),(.45,.42,.45),12,[hx('#8a9a4e'),hx('#c0ac58'),hx('#a9b765')],size=.5,flat=.8)
def giwacap(g,x,y,z,s): g.add([(x-s,y,z-s),(x+s,y,z-s),(x+s,y,z+s),(x-s,y,z+s),(x,y+s*.7,z)],[(1,0,4),(2,1,4),(3,2,4),(0,3,4),(0,1,2,3)],'giwa',(.9,.92,.95),part=.95)
# ── 대장간 ──
def smith():
    k='smith'; L=local(k)
    with at(k,'ruin') as g: g.hfn=L; ruinhouse(g,7.6,5,2.5,'clay','thatch',keep=.42); rubble(g,30,7,5.4); g.box((-1.6,.8,-.8),(1.5,1.1,1.2),'stone',(.55,.54,.54),b=.1); crater(g,4.2,3.4,1.3); stump(g,-6.6,-3.6,2.8); g.box((1.8,.5,1.2),(.6,.22,.24),'plain',(.2,.2,.21),rot=rotZ(.6))
    with at(k,'built') as g:
        g.hfn=L; plinth(g,8.4,5.8,.28); [g.box((sx*3.7,1.55,sz*2.3),(.20,2.6,.20),'wood',WD,part=.25) for sx in (-1,0,1) for sz in (-1,1)]; g.box((0,1.5,-2.35),(7.5,2.4,.14),'clay',part=.35,sub=(8,4,1)); g.box((-3.7,1.5,-.6),(.14,2.4,3.4),'clay',part=.35,sub=(1,4,5)); [g.box((0,2.78,sz*2.3),(7.8,.20,.20),'wood',WD,part=.4) for sz in (-1,1)]; thatch(g,7.6,5,1.8,2.85,p=.7)
        g.box((-1.8,.72,-1.1),(1.9,.95,1.5),'stone',(.95,.86,.8),b=.05,part=.45,sub=(3,2,3)); g.box((-1.8,1.9,-1.75),(1.5,1.6,.5),'clay',(.75,.68,.62),part=.5,top=(.55,.9)); g.quad((-2.4,1.22,-.95),(-1.2,1.22,-.95),(-1.2,1.22,-1.5),(-2.4,1.22,-1.5),'plain',(1,.42,.10),flag=FIRE,part=.6); g.cyl((.5,.28,.2),(.5,.82,.2),.30,.27,'bark',seg=9,part=.55); g.box((.5,.94,.2),(.62,.20,.20),'plain',(.26,.27,.29),part=.6,b=.03); g.add([(.80,1.04,.10),(.80,1.04,.30),(1.16,1.02,.2),(.8,.9,.2)],[(0,1,2),(1,3,2),(0,2,3)],'plain',(.26,.27,.29),part=.6); signbox(g,(1.9,2.42,2.46),2.0,.60,(.5,.25,1,.5),part=.92)
    with at(k,'life') as g:
        g.hfn=L
        for i in range(8): x=-3.0+i*.86; g.tube([(x,2.3,-2.22),(x,1.45,-2.2)],.028,'newwood',seg=4); g.box((x,1.38,-2.18),(.24 if i%2 else .10,.20,.05),'plain',IRON,b=.01)
        with g.push(2.5,0,2.9,-.15): g.box((0,.55,0),(2.6,.07,.9),'newwood'); [g.box((sx*1.1,.27,0),(.08,.54,.7),'wood') for sx in (-1,1)]; [(g.lathe([(.10,0),(.21,.07),(.23,.16),(.215,.16)],'plain',(.40,.43,.36) if q%2 else (.46,.47,.48),seg=11,c=(-1.0+q*.5,.59,.05)),g.tube([(-1.0+q*.5+.23*math.cos(t),.75+.16*math.sin(t),.05) for t in np.linspace(0,pi,7)],.012,'plain',IRON,seg=3)) for q in range(5)]
        with g.push(-4.9,0,2.2,.3): [g.lathe([(.25,.0),(.24,.09),(.17,.18),(.05,.225)],'plain',(.36,.40,.30),seg=11,c=((q%3)*.42-.4,(q//3)*.16,(q//2)*.18)) for q in range(6)]
        tree(g,-7.0,-3.8,6.2,'red'); basket(g,4.6,0,1.2,.38,(.3,.31,.33)); [g.cyl((-3.0+q*.2,.35+.22*(q%2),-2.75),(-3.0+q*.2,.35+.22*(q%2),-3.6),.10,.10,'bark',(1.2,1.05,.9),seg=6) for q in range(9)]; lamp(g,-1.9,2.35,2.5,.15,hang=.3)
# ── 정거장 ──
def station():
    k='station'; L=local(k); y0=padlevel(k); zr=-51.5-BL[k][1]; PH=.75
    def platform(g,t,brk=0): 
        for i in range(12):
            if brk and g.rng.random()<.25: continue
            g.box((-13+i*2.36,PH/2-.25-(g.rng.uniform(0,.3) if brk else 0),zr+3.3),(2.32,PH+.5,2.6),'stone',np.array(t),b=.04,part=.1+.02*i,rot=rotZ(g.rng.uniform(-.05,.05) if brk else 0)); g.box((-13+i*2.36,PH+.01-(.1 if brk else 0),zr+3.3),(2.34,.06,2.7),'plain',np.array(t)*np.array([.74,.72,.68]),b=.01,part=.12+.02*i)
    with at(k,'ruin') as g: g.hfn=L; platform(g,(.72,.72,.74),1); g.push(0,0,1.4); ruinhouse(g,9.4,4.6,2.9,'white','tin',keep=.62,y0=.3); g.pop(); rubble(g,40,12,6); crater(g,-8.6,2.4,1.9); g.beam((8.4,0,3.4),(9.6,3.2,3.0),.12,.12,'char'); stump(g,-12,5,3); [g.box((g.rng.uniform(-10,10),.3+PH*(z<0),z),(1.4,.03,.7),'tin',(.66,.6,.56),rot=rotY(g.rng.uniform(0,6))@rotX(g.rng.uniform(-.5,.5)),b=0) for z in g.rng.uniform(-6,5,10)]
    with at(k,'built') as g:
        g.hfn=L; platform(g,(1.04,1.02,.98))
        with g.push(0,0,1.0):
            plinth(g,10.2,5.4,.32,rocks=False); g.box((0,.32+.55,0),(9.3,1.1,4.5),'newwood',(.66,.52,.40),part=.34,sub=(8,2,4),b=.02); g.box((0,.32+2.0,0),(9.2,1.9,4.4),'white',(1.0,.97,.88),part=.38,sub=(8,3,4),b=.02); [g.box((x,.32+1.5,2.24),(.14,3.0,.10),'wood',(1,.9,.8),part=.42) for x in (-4.6,-2.4,-.95,.95,2.4,4.6)]
            for x in (-3.5,3.5): g.box((x,2.0,2.26),(1.5,1.35,.08),'wood',(1,.9,.8),part=.44); [g.quad((x-.66+q*.68,1.42,2.32),(x-.66+q*.68+.62,1.42,2.32),(x-.66+q*.68+.62,2.58,2.32),(x-.66+q*.68,2.58,2.32),'plain',(.42,.54,.58),flag=WIN,part=.5) for q in (0,1)]
            g.box((0,1.45,2.25),(1.7,2.25,.08),'wood',(.8,.7,.6),part=.46); [g.quad((-.76+q*.78,1.5,2.30),(-.76+q*.78+.70,1.5,2.30),(-.76+q*.78+.70,2.45,2.30),(-.76+q*.78,2.45,2.30),'plain',(.42,.54,.58),flag=WIN,part=.5) for q in (0,1)]
            a,b,Hh=5.3,3.25,2.6
            for sg in (1,-1): g.grid(lambda u,v,sg=sg:np.array([(2*u-1)*a,3.20+Hh*(1-v)**1.12,sg*b*v]),14,9,'slate',(1.0,.80,.74),flip=sg<0,uvfn=lambda u,v:((2*u-1)*a/3,v*4.2/3),part=.72); g.grid(lambda u,v,sg=sg:np.array([(2*u-1)*a,3.14+Hh*(1-v)**1.12,sg*(b-.02)*v]),6,4,'wood',(.6,.55,.5),flip=sg>0,part=.72)
            for sx in (-1,1): g.add([(sx*4.6,3.25,2.3),(sx*4.6,3.25,-2.3),(sx*4.6,5.25,0)],[(0,1,2) if sx>0 else (0,2,1)],'white',(1,.97,.88),part=.6); [g.beam((sx*a,3.24+Hh,0),(sx*a,3.16,sz*b),.07,.20,'white',part=.76) for sz in (-1,1)]
            g.box((0,3.28+Hh,0),(2*a,.14,.28),'slate',(.8,.66,.62),part=.8); g.push(0,0,2.4); g.add([(-1.5,3.3,1.0),(1.5,3.3,1.0),(0,4.5,1.0)],[(0,1,2)],'white',(1,.97,.88),part=.76); [g.quad((0,4.66,1.2),(0,4.66,-2.0),(sg*1.8,3.2,-1.0),(sg*1.8,3.2,1.2),'slate',(1.0,.80,.74),two=True,part=.8,uv=((0,0),(1.0,0),(1.0,.8),(0,.8))) for sg in (1,-1)]; [g.box((sx*1.35,1.8,1.0),(.14,3.0,.14),'wood',(1,.9,.8),part=.6) for sx in (-1,1)]; g.pop(); signbox(g,(0,2.98,3.46),1.9,.62,(.5,0,1,.25),part=.92); g.cyl((3.4,4.4,-.9),(3.4,6.2,-.9),.20,.18,'stone',(.95,.78,.7),seg=8,part=.82)
        with g.push(9.0,PH,zr+2.9): [g.box((sx*.95,.75,0),(.12,1.5,.12),'wood',part=.8) for sx in (-1,1)]; signbox(g,(0,1.25,.07),1.9,.66,(.5,0,1,.25),part=.92)
        with g.push(-10.5,PH,zr+2.4): g.cyl((0,0,0),(0,4.6,0),.08,.06,'plain',(.92,.9,.86),seg=6,part=.7); g.box((.55,4.2,0),(1.1,.22,.05),'plain',(.78,.18,.12),rot=rotZ(-.35),part=.85)
    with at(k,'life') as g:
        g.hfn=L
        for x in (-6.4,5.4): 
            with g.push(x,PH,zr+3.8): g.box((0,.42,0),(1.9,.07,.42),'newwood'); g.box((0,.75,-.2),(1.9,.34,.05),'newwood'); [g.box((sx*.8,.2,0),(.07,.4,.36),'wood') for sx in (-1,1)]
        for x in (-8.2,-1.5,3.0,11.4): g.cyl((x,PH,zr+2.4),(x,PH+2.9,zr+2.4),.05,.04,'plain',(.25,.28,.27),seg=6); lamp(g,x,PH+3.0,zr+2.4,.17)
        [crate(g,(x,PH+y,zr+z),.5,r) for x,y,z,r in ((-4.2,0,3.9,.2),(-3.6,0,3.7,.6),(-3.95,.5,3.8,.4))]; [sack(g,x,PH+.02,zr+3.9,.36,x) for x in (7.0,7.6)]; tree(g,-12.4,4.6,7.4,'gold'); tree(g,12.6,4.4,6.6,'red'); [foliage(g,(x,.32,4.6),(1.0,.34,.34),34,[hx('#7d9a45'),hx('#e88a9a'),hx('#e8c84e')],size=.24) for x in (-3.8,3.8)]; lamp(g,-1.35,2.7,4.5,.16,hang=.3); lamp(g,1.35,2.7,4.5,.16,hang=.3)
def rails():
    g=geo('_land','base'); P=RAILS; hwid=.72; y=RY+.14
    for i in range(0,len(P)-1):
        a,b=P[i],P[i+1]; d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]]); [g.beam((a[0]+n[0]*s*hwid,y+.13,a[1]+n[1]*s*hwid),(b[0]+n[0]*s*hwid,y+.13,b[1]+n[1]*s*hwid),.08,.13,'plain',(.42,.36,.32),b=0) for s in (-1,1)]
        L=np.linalg.norm(b-a); m=max(1,int(L/.62)); [g.box((a[0]+(b-a)[0]*(q+.5)/m,y,a[1]+(b-a)[1]*(q+.5)/m),(.22,.14,2.3),'wood',(.82,.78,.74),rot=math.atan2(-d[1],d[0]),b=0) for q in range(m)]
# ── 느티나무 ──
def bigtree():
    k='tree'; L=local(k)
    def trunk(g,mat,tint,char=False):
        g.rng=np.random.default_rng(44); out=[]; g.tube([(0,-.4,0),(.05,.6,0),(.12,1.8,.05),(.05,2.9,0)],[1.25,.86,.72,.80],mat,tint,seg=11,part=.0); [g.tube([(math.cos(a)*.6,.65,math.sin(a)*.6),(math.cos(a)*1.3,.18,math.sin(a)*1.3),(math.cos(a)*2.1,-.12,math.sin(a)*2.1)],[.34,.24,.08],mat,tint,seg=6) for a in np.linspace(.2,6.0,7)]
        for a in np.linspace(0,6.283,6)[:-1]+.35: limb(g,(math.cos(a)*.25,2.6,math.sin(a)*.25),(math.cos(a)*.9,1.0,math.sin(a)*.9),3.0,.42,2,out,mat,tint,part=.02,spread=.75,up=.16,kids=3)
        return out
    with at(k,'ruin') as g: g.hfn=L; trunk(g,'char',(1.5,1.45,1.4)); rubble(g,22,7,6); [g.beam((g.rng.uniform(-6,6),.12,g.rng.uniform(2,5)),(g.rng.uniform(-6,6),.3,g.rng.uniform(2,5)),.16,.16,'char') for i in range(5)]; g.box((3.4,.22,3.4),(2.6,.09,1.7),'char',(2,1.9,1.7),rot=rotZ(.24)@rotY(.4))
    with at(k,'built') as g:
        g.hfn=L; out=trunk(g,'bark',(1.05,1,.96)); cols=[hx(c) for c in ('#7d9a45','#93ab4c','#6c8a3c')]; [foliage(g,p,(1.15,.8,1.15),30,cols,size=.55,part=.35+.5*g.rng.random()) for p in out if p[0]>-1.5 or g.rng.random()<.45]
        with g.push(3.0,0,3.7,-.12): g.box((0,.44,0),(3.6,.10,2.3),'newwood',(1,.92,.8),part=.7,sub=(4,1,3)); [g.box((sx*1.6,.2,sz*.95),(.14,.42,.14),'wood',part=.6) for sx in (-1,1) for sz in (-1,1)]
        for i in range(18): a=i/18*6.283; g.rock((math.cos(a)*2.5,.1,math.sin(a)*2.5),.30,tint=(1.05,1.03,1),sq=(1,.7,.9),part=.2)
    with at(k,'life') as g:
        g.hfn=L; cols=[hx(c) for c in ('#8fa545','#b5a840','#d8a838','#e0b74a','#c98a2f')]
        g2=Geo(1); g2.hfn=L; out=trunk(g2,'bark',(1,1,1)); g.rng=np.random.default_rng(9); [foliage(g,np.array(p)*np.array([1.04,1.03,1.04]),(1.6,1.0,1.6),42,cols,size=.58) for p in out]; foliage(g,(0,7.4,0),(5.0,2.0,5.0),420,cols,size=.62,shell=.75)
        with g.push(-3.4,0,3.2,.35): g.box((0,.44,0),(2.8,.10,2.0),'newwood',(.96,.88,.76),sub=(4,1,3)); [g.box((sx*1.2,.2,sz*.8),(.14,.42,.14),'wood') for sx in (-1,1) for sz in (-1,1)]
        for (x,z,y) in ((2.2,2.0,3.4),(-2.6,1.6,3.5),(.4,3.2,3.7),(4.2,.6,3.7),(-4.2,.2,3.8)): lamp(g,x,y,z,.18,hang=.7)
        basket(g,3.4,.50,3.4,.26,(.95,.42,.10)); [g.rock((x,.12,z),.3,tint=(1.05,1.03,1),sq=(1.2,.6,1)) for x,z in ((-5.4,4.4),(5.8,4.6),(0,5.6))]
        for i in range(90): a=g.rng.uniform(0,6.28); q=g.rng.uniform(1.4,7); x,z=math.cos(a)*q,math.sin(a)*q; g.box((x,L(x,z)+.03,z),(.16,.01,.12),'plain',cols[2+i%3],rot=g.rng.uniform(0,6),b=0)
# ── 종탑 언덕 ──
def bell():
    k='bell'; x0,z0=BL[k][:2]; y0=hf(x0,z0)
    def steps(g,brk=0):
        P=smoothline([(-15,-53),(-17,-55.4),(-19.2,-57.6),(-21,-59.6)],16)
        for i,p in enumerate(P):
            if brk and g.rng.random()<.35: continue
            g.box((p[0],hf(*p)+.06,p[1]),(1.9,.24,.62),'stone',np.array([1.05,1.03,1])*(.68 if brk else 1),rot=-.75+(g.rng.uniform(-.3,.3) if brk else 0),b=.04,part=.05+i*.02)
    with geo(k,'ruin').push() as g:
        steps(g,1); g.push(x0,y0,z0); [g.beam((sx*1.4,0,sz*1.4),(sx*1.4+g.rng.uniform(-1.2,1.2),g.rng.uniform(.8,3.0),sz*1.4+g.rng.uniform(-1,1)),.24,.24,'char') for sx in (-1,1) for sz in (-1,1)]; g.push(.9,.55,1.5,0,1.15,.35); bellshape(g,(.42,.44,.38)); g.pop(); [g.box((g.rng.uniform(-3,3),.1,g.rng.uniform(-2,3.4)),(.30,.05,.24),'giwa',(.75,.76,.8),rot=rotY(g.rng.uniform(0,6))@rotX(g.rng.uniform(-.5,.5)),b=0) for i in range(30)]; [g.rock((g.rng.uniform(-3.4,3.4),.1,g.rng.uniform(-3,3.4)),g.rng.uniform(.15,.4),tint=(.65,.65,.67)) for i in range(20)]; g.beam((-2.2,.3,.4),(1.6,.5,-.8),.22,.22,'char'); g.pop(); [stump(g,x0+x,z0+z,3) for x,z in ((-6,-2),(5.5,-3),(-4.5,4.5),(6.5,3))]
    with geo(k,'built').push() as g:
        steps(g); g.push(x0,y0,z0); g.box((0,.10,0),(5.4,.6,5.4),'stone',(1.05,1.03,1),b=.06,part=.2,sub=(5,1,5)); [g.box((sx*1.6,2.0,sz*1.6),(.30,3.4,.30),'wood',(1.05,.80,.62),part=.4,rot=rotZ(sx*.04)) for sx in (-1,1) for sz in (-1,1)]; [g.box((0,3.62,sz*1.55),(3.9,.26,.26),'wood',(1.05,.8,.62),part=.5) for sz in (-1,1)]; [g.box((sx*1.55,3.40,0),(.24,.24,3.9),'wood',(1.05,.8,.62),part=.5) for sx in (-1,1)]; g.box((0,3.5,0),(.26,.26,3.6),'wood',(1.05,.8,.62),part=.55); giwa(g,3.4,3.4,1.9,3.72,ov=1.0,hip=True,p=.74); g.push(0,1.55,0); bellshape(g,(.62,.60,.40),part=.68); g.pop(); g.pop(); [tree(g,x0+x,z0+z,5.6,'pine',.5) for x,z in ((-6.2,-2.4),(6.0,-3.6))]
    with geo(k,'life').push() as g:
        [tree(g,x0+x,z0+z,h,'pine') for x,z,h in ((-7.6,2.4,7),(-4.8,-6.8,7.8),(3.0,-7.2,8),(8.6,1.6,6.4),(-9.4,-4,6.6))]; P=smoothline([(-13.4,-53.6),(-16,-56),(-18.6,-58.6),(-20,-60.4)],6)
        for p in P: y=hf(p[0]+1.5,p[1]+.9); g.box((p[0]+1.5,y+.45,p[1]+.9),(.26,.9,.26),'stone',(1.15,1.12,1.06)); g.box((p[0]+1.5,y+1.08,p[1]+.9),(.30,.34,.30),'plain',(1,.78,.46),flag=LAMP); giwacap(g,p[0]+1.5,y+1.28,p[1]+.9,.36)
        for i in range(26): a=g.rng.uniform(0,6.28); q=g.rng.uniform(4,8.5); x,z=x0+math.cos(a)*q,z0+math.sin(a)*q; foliage(g,(x,hf(x,z)+.2,z),(.5,.26,.5),14,[hx('#8aa646'),hx('#e88a9a'),hx('#e8c84e'),hx('#c0ac58')],size=.26)
def bellshape(g,t,part=.7): g.lathe([(.62,0),(.66,.05),(.64,.22),(.60,.6),(.55,1.0),(.45,1.25),(.24,1.40),(.10,1.46)],'plain',t,seg=16,part=part); [g.lathe([(r+.02,y-.03),(r+.035,y),(r+.02,y+.03)],'plain',np.array(t)*1.15,seg=16,part=part) for r,y in ((.645,.20),(.555,.98))]; g.tube([(0,1.42,-.14),(0,1.66,-.12),(0,1.66,.12),(0,1.42,.14)],.05,'plain',t,seg=5,part=part)
# ── 바깥 자연: 산자락 솔숲, 논밭 ──
def nature():
    g=geo('_land','base'); r=np.random.default_rng(77); n=0; H1=hx
    F=[(27,27.5,17,6.6,8,'#d9b04a',.62),(25.5,19.3,12.5,3.2,4,'#dcb850',.62),(-37.5,21.5,8,7,9,'#d9b04a',.62),(33,-2.6,12,3.4,4,'#cda444',.6),(-37,-3,7,10,12,'#7ea24a',.42),(-37,-16,7,8,10,'#d0b050',.5),(33,-29,11,12,14,'#d9b04a',.62),(-4.5,-32.5,5.5,8,10,'#7ea24a',.4),(34,-40.5,9,6,7,'#c9a94a',.6),(-37,53,8,16,18,'#d9b04a',.62),(-8,28.6,9,3.6,5,'#86a84c',.4)]
    infield=lambda x,z,m:any(abs(x-q[0])<q[2]/2+m and abs(z-q[1])<q[3]/2+m for q in F)
    def free(x,z,m=1.5,rd=1.5,st=5): return all(abs(x-b[0])>b[3]+m or abs(z-b[1])>b[4]+m for b in BL.values()) and abs(z-float(sz(x)))>st and float(raild(x,z))>4 and all(float(distline(p,x,z))>w+rd for w,p in ROADL) and not infield(x,z,m)
    while n<56:
        x,z=r.uniform(-45,45),r.uniform(-90,66)
        if not (abs(x)>35 or z<-66 or n>48) or not free(x,z,1): continue
        g.rng=np.random.default_rng(n*13+5); tree(g,x,z,r.uniform(5.5,8.5),['pine','pine','pine','gold','green'][n%5] if n<49 else ['persim','gold','red','green'][n%4],part=0); n+=1
    # 풀포기, 들꽃, 돌
    P=[];Q=[];g.rng=np.random.default_rng(5); PAL=[H1(c) for c in ('#7f8a3e','#94963f','#a89c4c','#6f7f3a','#b7a558','#8a9446')]
    for i in range(9000):
        x,z=r.uniform(-45,45),r.uniform(-90,66)
        if len(P)>3300 or not free(x,z,-2.6,.15,3.4): continue
        s=r.uniform(.45,1.0); c=PAL[r.integers(6)]*(.8 if abs(x)>35 or z<-66 else 1); P.append((x,hf(x,z)-.05,z,s*1.15,s*.62,c))
        if r.random()<.05: Q.append((x+.3,hf(x+.3,z)-.05,z,.7,.62,[H1('#e6a0b4'),H1('#f0e6e2'),H1('#e8c84e'),H1('#b39ad0')][r.integers(4)]))
    for w,p in ROADL:  # 길섶
        for (a,b),(a2,b2) in zip(p[::3],p[3::3]):
            L=math.hypot(a2-a,b2-b) or 1
            for sg in (-1,1):
                if r.random()<.62: o=w+r.uniform(.15,.75); x=a-(b2-b)/L*o*sg; z=b+(a2-a)/L*o*sg; free(x,z,-3.4,-.2,3.4) and P.append((x,hf(x,z)-.05,z,r.uniform(.6,1.1),r.uniform(.3,.6),PAL[r.integers(6)]))
    tufts(g,P,'rice',0.); tufts(g,Q,'rice',0.)
    for i in range(130):
        x,z=r.uniform(-44,44),r.uniform(-88,64)
        if free(x,z,-1,.4,3): s=r.uniform(.12,.42); g.rock((x,hf(x,z)+s*.1,z),s,'stone',(.9,.88,.82),sq=(1,.7,1))
    f=geo('_field','life'); d=geo('_field','ruin')
    for (x,z,w,dd,rows,c,h) in F: crops(f,x,z,w,dd,rows,hx(c),h,part=.3); crops(d,x,z,w,dd,max(2,rows//2),np.array([.22,.20,.17]),.16,flag=0,part=0,step=.6)
    # 볏가리와 허수아비
    for (x,z) in ((17.6,33.0),(19.6,33.6),(36.6,33.4),(-31.2,25.6),(-32.2,20.4),(26.0,-33.4),(25.6,-24.6),(-31.0,58.8),(-31.4,49.6),(40.6,-1.2)):
        y=hf(x,z); s=f.rng.uniform(.9,1.15); f.lathe([(.98*s,-.1),(1.06*s,.35),(.86*s,1.15*s),(.42*s,1.85*s),(.16*s,2.15*s),(.05*s,2.45*s)],'thatch',(1.14,1.02,.78),seg=13,c=(x,y,z)); f.tube([(x+math.cos(a)*.93*s,y+1.0*s,z+math.sin(a)*.93*s) for a in np.linspace(0,6.283,14)],.035,'thatch',(.8,.66,.42),seg=4)
    for (x,z,c) in ((29,27.2,'#c9d2d8'),(-36.4,-3.5,'#d9a08a'),(33.6,-28.6,'#e6dcc2')):
        y=hf(x,z); f.beam((x,y-.1,z),(x,y+2.0,z),.07,.07,'wood',b=0); f.beam((x-.85,y+1.42,z),(x+.85,y+1.48,z),.06,.06,'wood',b=0); f.lathe([(.30,.55),(.26,.95),(.24,1.35),(.10,1.55)],'cloth',hx(c),seg=8,c=(x,y,z)); [f.box((x+sg*.56,y+1.36,z),(.52,.26,.10),'cloth',hx(c),b=.02,flag=SWAY) for sg in (-1,1)]; f.ball((x,y+1.76,z),.16,'cloth',(.95,.9,.78),lv=1); f.lathe([(.42,1.84),(.12,2.02),(.02,2.08)],'thatch',(1.1,1,.8),seg=10,c=(x,y,z))
    # 전봇대: 온전한 줄 / 부러진 줄
    main=ROADL[0][1]; w0=ROADL[0][0]; acc=0.; pol=[]; last=None
    for i in range(1,len(main)):
        L=math.hypot(main[i][0]-main[i-1][0],main[i][1]-main[i-1][1]); acc+=L
        if acc>15: acc=0.; dx,dz=(main[i][0]-main[i-1][0])/L,(main[i][1]-main[i-1][1])/L; x,z=main[i][0]-dz*(w0+1.5),main[i][1]+dx*(w0+1.5); abs(z-float(sz(x)))>4.6 and all(abs(x-b[0])>b[3]*.62 or abs(z-b[1])>b[4]*.62 for k,b in BL.items()) and pol.append((x,z))
    for i,(x,z) in enumerate(pol):
        y=hf(x,z); f.cyl((x,y-.3,z),(x,y+6.4,z),.13,.09,'wood',(.62,.58,.54),seg=7); f.beam((x-.8,y+5.9,z),(x+.8,y+5.9,z),.10,.10,'wood',(.6,.56,.52),b=0); [f.cyl((x+q,y+5.95,z),(x+q,y+6.12,z),.05,.045,'plain',(.92,.92,.88),seg=6) for q in (-.7,.7)]
        if last is not None:
            for q in (-.7,.7): a=np.array([last[0]+q,last[1]+6.1,last[2]]); b=np.array([x+q,y+6.1,z]); f.tube([a+(b-a)*t-np.array([0,2.2*t*(1-t),0]) for t in np.linspace(0,1,8)],.022,'plain',(.10,.10,.11),seg=3)
        last=(x,y,z); th=d.rng.uniform(-.5,.5); hh=d.rng.uniform(1.6,4.2); d.cyl((x,y-.3,z),(x+th*hh*.5,y+hh,z+d.rng.uniform(-.4,.4)),.13,.10,'char',(1.5,1.4,1.3),seg=6)
        if i%2: a=d.rng.uniform(0,6.28); d.cyl((x+.6,y+.15,z+.4),(x+.6+math.cos(a)*3.4,hf(x+.6+math.cos(a)*3.4,z+.4+math.sin(a)*3.4)+.12,z+.4+math.sin(a)*3.4),.11,.09,'char',(1.5,1.4,1.3),seg=6)
    # 폐허에만: 모래주머니 진지, 철조망, 포탄 자국, 버려진 상자
    d.hfn=hf
    for (cx,cz,a0) in ((7.4,14.2,.2),(-2.6,34.5,3.1),(-9.4,-14.6,1.2),(14.6,-37.4,.9)):
        for q in range(3):
            for i in range(9-q): a=a0+(i+q*.5)*.34; x,z=cx+math.cos(a)*1.7,cz+math.sin(a)*1.7; d.ball((x,hf(x,z)+.13+q*.21,z),.27,'cloth',(.60,.55,.42),lv=1,sq=(1.25,.52,.8))
    for (x0,z0,x1,z1) in ((10.5,13,17,10.4),(-6.6,33.6,-13,35.4),(-15,-12,-21,-9.6)):
        L=math.hypot(x1-x0,z1-z0); n_=int(L/.16); d.tube([(x0+(x1-x0)*i/n_+math.cos(i*.9)*.05,hf(x0+(x1-x0)*i/n_,z0+(z1-z0)*i/n_)+.42+math.sin(i*.9)*.42,z0+(z1-z0)*i/n_+math.cos(i*.9)*.40) for i in range(n_)],.016,'plain',(.26,.22,.20),seg=3)
        for i in range(4): t=i/3; x,z=x0+(x1-x0)*t,z0+(z1-z0)*t; d.beam((x,hf(x,z)-.1,z),(x+.12,hf(x,z)+1.1,z),.07,.07,'char',(1.6,1.5,1.4),b=0)
    m=0
    while m<20:
        x,z=r.uniform(-32,33),r.uniform(-60,62)
        if abs(z-float(sz(x)))<5.4 or float(raild(x,z))<3 or any(abs(x-b[0])<b[3]-1 and abs(z-b[1])<b[4]-1 for b in BL.values()): continue
        d.rng=np.random.default_rng(m+400); crater(d,x,z,d.rng.uniform(1.0,2.2)); m+=1
    for i in range(9): x,z=r.uniform(-30,30),r.uniform(-56,60); free(x,z,.5) and stump(d,x,z,r.uniform(2,4))
    return F
# ── 사람들 ── 팔다리 표시: 10 왼다리 11 오른다리 12 왼팔 13 오른팔
SK=(.86,.66,.50); HA=(.13,.11,.10); WH=(1.02,1.0,.95)
def person(kind):
    g=Geo(7); h=1.0; k=kind; sc=dict(boy=.70,girl=.68,kid=.56).get(k,1.0); g.push(sc=sc)
    top=dict(man=WH,farmer=WH,woman=WH,mother=(.98,.92,.80),girl=(.95,.80,.42),boy=(.62,.66,.58),grandpa=WH,student=(.20,.22,.27),soldier=(.42,.44,.32),nurse=(.44,.46,.34),kid=(.84,.44,.36),smith=(.80,.74,.62),sitman=WH,sitwoman=(.98,.94,.86),wash=WH)[k]; bot=dict(man=(.93,.90,.82),farmer=(.84,.80,.70),woman=(.36,.42,.56),mother=(.30,.32,.38),girl=(.72,.30,.30),boy=(.36,.36,.34),grandpa=WH,student=(.20,.22,.27),soldier=(.40,.41,.31),nurse=(.42,.44,.33),kid=(.95,.92,.84),smith=(.42,.38,.33),sitman=(.93,.90,.82),sitwoman=(.40,.36,.44),wash=(.42,.48,.62))[k]
    skirt=k in('woman','mother','girl','sitwoman','wash'); sit=k in('sitman','sitwoman'); sq=k=='wash'; dy=-.44 if sit else -.40 if sq else 0
    if sit or sq:
        if skirt: g.lathe([(.36,.02),(.37,.12),(.24,.34),(.16,.46)],'cloth',bot,seg=9,c=(0,0,.06))
        else: [g.tube([(s*.10,.16,0),(s*.17,.16,.30),(s*.06,.10,.36)],[.10,.085,.06],'cloth',bot,seg=5) for s in (-1,1)]
    elif skirt: g.lathe([(.29,.10),(.27,.30),(.20,.70),(.14,.95)],'cloth',bot,seg=10); [g.box((s*.09,.06,.03),(.09,.11,.20),'plain',WH,b=.02,flag=10 if s<0 else 11) for s in (-1,1)]
    elif k=='grandpa': g.lathe([(.27,.16),(.25,.40),(.20,.80),(.18,1.0)],'cloth',top,seg=10); [g.box((s*.09,.08,.03),(.09,.14,.22),'plain',(.3,.28,.26),b=.02,flag=10 if s<0 else 11) for s in (-1,1)]
    else: [(g.tube([(s*.085,.88,0),(s*.09,.48,.01),(s*.085,.10,0)],[.105,.088 if k in('soldier','student','nurse') else .10,.055],'cloth',bot,seg=6,flag=10 if s<0 else 11),g.box((s*.085,.05,.035),(.095,.10,.23),'plain',(.24,.18,.13) if k in('soldier','nurse','student') else (.88,.84,.74),b=.02,flag=10 if s<0 else 11)) for s in (-1,1)]
    g.push(0,dy,0); g.lathe([(.15,.86),(.185,1.0),(.20,1.18),(.205,1.30),(.13,1.40),(.055,1.43)],'cloth',top,seg=9); g.cyl((0,1.40,0),(0,1.50,0),.05,.05,'plain',SK,seg=6); g.ball((0,1.60,.01),.115,'plain',SK,lv=1,sq=(.92,1.1,1)); g.ball((0,1.635,-.02),.122,'plain',HA if k!='grandpa' else (.75,.74,.72),lv=1,sq=(.95,.98,1.0))
    if k=='girl': g.box((0,1.55,-.02),(.235,.17,.21),'plain',HA,b=.04)
    if k in('woman','mother','sitwoman','wash','nurse'): g.ball((0,1.60,-.14),.06,'plain',HA,lv=0)
    arm=lambda s,pts,fl:(g.tube(pts,[.062,.056,.046],'cloth',top,seg=5,flag=fl),g.ball(pts[-1],.045,'plain',SK,lv=0,flag=fl))
    if k in('woman',): arm(-1,[(-.21,1.32,0),(-.27,1.06,.03),(-.22,.86,.10)],12); arm(1,[(.20,1.32,0),(.33,1.50,.02),(.20,1.80,.02)],0); basket(g,0,1.72,0,.30,(.93,.84,.50))
    elif k=='mother': [arm(s,[(s*.20,1.32,0),(s*.25,1.08,-.05),(s*.10,1.02,-.16)],0) for s in (-1,1)]; g.ball((0,1.18,-.20),.17,'cloth',(.86,.52,.44),lv=1,sq=(1,1.1,.8)); g.ball((0,1.40,-.21),.085,'plain',SK,lv=1); g.ball((0,1.42,-.235),.085,'plain',HA,lv=1)
    elif k=='farmer': 
        arm(-1,[(-.21,1.32,0),(-.27,1.06,.06),(-.22,.92,.20)],0); arm(1,[(.21,1.32,0),(.29,1.06,.03),(.28,.84,.10)],13); g.lathe([(.30,1.66),(.10,1.76),(.02,1.80)],'thatch',(1.1,1,.8),seg=10)
        [g.beam((s*.18,.45,-.24),(s*.07,1.62,-.20),.04,.04,'newwood',(.8,.7,.55),b=0) for s in (-1,1)]; g.push(0,.92,-.42); [g.tube([(q*.10-.2,0,-.16+.09*(q%3)),(q*.10-.2,.95+.06*(q%2),-.14+.09*(q%3))],.07,'thatch',(1.05,.95,.72),seg=5) for q in range(5)]; g.pop()
    elif k=='grandpa': arm(-1,[(-.21,1.32,0),(-.28,1.06,.03),(-.24,.86,.12)],12); arm(1,[(.21,1.32,0),(.30,1.08,.08),(.30,.96,.26)],0); g.cyl((.30,.02,.30),(.30,1.05,.27),.018,.018,'wood',seg=4); g.lathe([(.27,1.66),(.265,1.675),(.10,1.68),(.09,1.84),(.0,1.85)],'plain',(.10,.10,.11),seg=12); g.ball((0,1.51,.09),.055,'plain',(.86,.85,.83),lv=0,sq=(.8,1.5,.6))
    elif k in('sitman','sitwoman'): [arm(s,[(s*.20,1.30,0),(s*.25,1.06,.10),(s*.10,.94,.26)],0) for s in (-1,1)]; g.lathe([(.24,1.66),(.09,1.74),(.02,1.78)],'thatch',(1.1,1,.8),seg=9) if k=='sitman' else None
    elif sq: [arm(s,[(s*.19,1.28,.04),(s*.22,1.02,.22),(s*.08,.82,.40)],13) for s in (-1,1)]
    elif k=='smith': arm(-1,[(-.21,1.32,0),(-.26,1.08,.10),(-.12,.98,.32)],0); arm(1,[(.21,1.32,0),(.32,1.20,.12),(.24,1.42,.30)],13); g.beam((.24,1.44,.22),(.24,1.52,.55),.03,.03,'wood',flag=13,b=0); g.box((.24,1.52,.56),(.08,.16,.08),'plain',(.25,.26,.28),flag=13,b=0); g.box((0,1.08,.17),(.30,.52,.03),'cloth',(.36,.26,.18),b=0)
    else: [arm(s,[(s*.21,1.32,0),(s*.265,1.07,.02),(s*.245,.85,.07)],12 if s<0 else 13) for s in (-1,1)]
    if k=='soldier': g.lathe([(.165,1.60),(.16,1.68),(.11,1.77),(.02,1.80)],'plain',(.36,.38,.27),seg=11); g.box((0,.96,.0),(.40,.06,.30),'cloth',(.55,.52,.38),b=.01)
    if k=='nurse': g.lathe([(.145,1.66),(.15,1.71),(.10,1.76),(.01,1.77)],'plain',(.42,.44,.33),seg=9); g.box((-.262,1.17,.01),(.135,.085,.135),'cloth',(1.05,1.05,1.02),b=.01,flag=12)
    if k=='student': g.lathe([(.13,1.68),(.15,1.74),(.02,1.76)],'plain',(.16,.17,.21),seg=9); g.box((0,1.685,.12),(.17,.02,.10),'plain',(.10,.10,.12),b=0); g.box((-.20,.92,.10),(.10,.24,.30),'cloth',(.60,.52,.38),b=.02)
    if k=='man': g.lathe([(.28,1.665),(.27,1.675),(.13,1.69),(.115,1.79),(.0,1.81)],'thatch',(1.12,1.02,.84),seg=11)
    if k in('girl','boy') : pass
    g.pop(); g.pop(); return g
def animal(kind):
    g=Geo(9)
    if kind=='hen': g.ball((0,.20,0),.13,'plain',(.72,.40,.20),lv=1,sq=(.8,.85,1.25)); g.ball((0,.34,.14),.062,'plain',(.74,.42,.22),lv=0); g.box((0,.40,.14),(.02,.06,.07),'plain',(.85,.12,.10),b=0); g.add([(0,.33,.26),(-.02,.34,.19),(.02,.34,.19)],[(0,1,2),(0,2,1)],'plain',(.92,.7,.2)); g.add([(-.06,.24,-.12),(.06,.24,-.12),(0,.44,-.26)],[(0,1,2),(0,2,1)],'plain',(.22,.18,.14)); [g.box((s*.05,.05,.01),(.02,.12,.02),'plain',(.9,.66,.2),b=0) for s in (-1,1)]
    if kind=='dog': t=(.86,.66,.36); g.ball((0,.42,0),.17,'plain',t,lv=1,sq=(.8,.85,1.9)); g.ball((0,.62,.34),.125,'plain',t,lv=1); g.ball((0,.58,.46),.065,'plain',np.array(t)*.9,lv=0,sq=(.9,.8,1.3)); [g.add([(s*.10,.69,.32),(s*.04,.72,.34),(s*.09,.82,.32)],[(0,1,2),(0,2,1)],'plain',np.array(t)*.8) for s in (-1,1)]; [g.tube([(sx*.09,.36,sz*.24),(sx*.09,.02,sz*.25)],[.05,.035],'plain',t,seg=4,flag=10 if sx*sz>0 else 11) for sx in (-1,1) for sz in (-1,1)]; g.tube([(0,.50,-.30),(0,.70,-.42),(0,.80,-.32)],[.04,.05,.02],'plain',t,seg=4)
    if kind=='ox': t=(.66,.42,.22); g.ball((0,1.05,0),.46,'plain',t,lv=2,sq=(.86,.88,1.75)); g.ball((0,1.36,.92),.22,'plain',t,lv=1,sq=(.8,.95,1.3)); g.ball((0,1.25,1.20),.13,'plain',np.array(t)*1.25,lv=1); g.tube([(0,1.2,.5),(0,1.34,.86)],[.30,.20],'plain',t,seg=7); [g.tube([(s*.12,1.52,.86),(s*.24,1.62,.90),(s*.24,1.76,.98)],[.045,.035,.01],'plain',(.88,.84,.74),seg=5) for s in (-1,1)]; [g.tube([(sx*.26,.86,sz*.52),(sx*.25,.45,sz*.55),(sx*.25,.03,sz*.53)],[.14,.09,.08],'plain',np.array(t)*.92,seg=6) for sx in (-1,1) for sz in (-1,1)]; g.tube([(0,1.25,-.78),(0,.95,-.92),(0,.55,-.90)],[.04,.03,.05],'plain',np.array(t)*.7,seg=4)
    if kind=='duck': g.ball((0,.08,0),.14,'plain',(.96,.95,.90),lv=1,sq=(.8,.7,1.3)); g.ball((0,.26,.14),.065,'plain',(.96,.95,.9),lv=0); g.tube([(0,.12,.10),(0,.26,.14)],.04,'plain',(.96,.95,.9),seg=4); g.box((0,.245,.225),(.05,.02,.08),'plain',(.95,.62,.15),b=0)
    return g
def train():
    out={}; g=Geo(11); BK=(.17,.18,.19); RD=(.55,.16,.12)
    g.cyl((0,1.95,-2.2),(0,1.95,2.9),.80,.80,'plain',BK,seg=16,rows=4); g.cyl((0,1.95,2.9),(0,1.95,3.35),.84,.80,'plain',(.13,.13,.14),seg=16); [g.cyl((0,1.95,z-.04),(0,1.95,z+.04),.825,.825,'plain',(.30,.30,.30),seg=16,cap=False) for z in (-1.4,0,1.4)]; g.cyl((0,2.6,2.7),(0,3.45,2.7),.20,.26,'plain',BK,seg=10); g.lathe([(.36,0),(.36,.3),(.24,.52),(.0,.56)],'plain',BK,seg=10,c=(0,2.6,1.2)); g.lathe([(.28,0),(.28,.22),(.0,.42)],'plain',(.62,.48,.22),seg=10,c=(0,2.62,-.2)); g.box((0,1.02,.3),(1.7,.30,7.0),'plain',(.14,.14,.15),b=.03); g.box((0,2.45,-3.0),(2.3,2.3,1.7),'plain',BK,b=.05); g.box((0,3.68,-3.05),(2.7,.12,2.2),'plain',(.12,.12,.13),b=.04); [g.quad((s*1.16,2.6,-2.55),(s*1.16,2.6,-3.4),(s*1.16,3.3,-3.4),(s*1.16,3.3,-2.55),'plain',(1,.72,.36),flag=WIN,two=True) for s in (-1,1)]
    for s in (-1,1): [g.cyl((s*.72,.62,z),(s*.88,.62,z),.60,.60,'plain',RD,seg=14) for z in (-1.7,-.2,1.3)]; g.beam((s*.93,.62,-1.7),(s*.93,.62,1.5),.05,.10,'plain',(.55,.55,.55),b=0); g.cyl((s*.86,.92,2.2),(s*.86,.92,3.0),.27,.27,'plain',BK,seg=10); [g.cyl((s*.72,.36,z),(s*.84,.36,z),.34,.34,'plain',RD,seg=12) for z in (2.7,)]
    g.add([(-1.0,.25,3.9),(1.0,.25,3.9),(.9,.9,3.55),(-.9,.9,3.55)],[(0,1,2,3)],'plain',(.2,.2,.21)); g.cyl((0,2.35,3.36),(0,2.35,3.55),.17,.17,'plain',(1,.86,.55),seg=10,flag=LAMP); out['loco']=g
    g=Geo(12); g.box((0,1.55,0),(2.2,1.5,4.2),'plain',BK,b=.05); g.grid(lambda u,v:np.array([(u-.5)*2.0,2.3+.36*math.sin(u*pi)*math.sin(v*pi)+.05*math.sin(u*40)*math.sin(v*50),-(v-.5)*3.9]),12,18,'plain',(.10,.10,.11)); [g.cyl((s*.72,.40,z),(s*.84,.40,z),.40,.40,'plain',RD,seg=12) for s in (-1,1) for z in (-1.3,0,1.3)]; out['tender']=g
    g=Geo(13); g.box((0,2.05,0),(2.35,2.0,9.2),'newwood',(.42,.52,.42),b=.04,sub=(1,3,8),rep=2.2); g.box((0,1.0,0),(2.3,.22,9.4),'plain',(.16,.16,.17)); g.grid(lambda u,v:np.array([(u-.5)*2.6,3.05+.42*math.sin(u*pi),-(v-.5)*9.6]),10,4,'plain',(.34,.34,.33)); g.box((0,2.98,0),(2.45,.12,9.5),'plain',(.72,.66,.50),b=.01)
    for s in (-1,1):
        for i in range(7): z=-3.75+i*1.25; P=[(s*1.185,1.95,z+s*.36),(s*1.185,1.95,z-s*.36),(s*1.185,2.70,z-s*.36),(s*1.185,2.70,z+s*.36)]; g.quad(*P,'plain',(1,.74,.40),flag=WIN)
        [g.cyl((s*.72,.42,z),(s*.84,.42,z),.42,.42,'plain',(.2,.2,.21),seg=12) for z in (-3.4,-2.4,2.4,3.4)]
    out['car']=g; return out
def pack(g,ao=None):
    d=g.pack(); V,N,U,C,M,F=(d[k] for k in 'VNUCMF'); bad=np.linalg.norm(N,axis=1)<.5; N=N.copy(); N[bad]=(0,1,0); a=np.ones(len(V)) if ao is None else ao; lf=M[:,2]==LEAF; a=np.where(lf,.45+.55*a,a)
    p=np.round(V*256).astype('<i2'); q=np.abs(N).sum(1,keepdims=True); o=N[:,:2]/q; neg=N[:,2]<0; w=(1-np.abs(o[:,::-1]))*np.where(o>=0,1,-1); o=np.where(neg[:,None],w,o); n=np.round(np.clip(o,-1,1)*127).astype('i1'); u=np.round(np.clip(U,-31.9,31.9)*1024).astype('<i2'); c=np.round(np.clip(np.column_stack([C/1.6,a]),0,1)*255).astype('u1'); m=np.round(M*np.array([1,255,1,255])).astype('u1'); f=F.astype('<u4').reshape(-1)
    dl=lambda a,t:np.diff(a,axis=0,prepend=np.zeros((1,)+a.shape[1:],a.dtype)).astype(t)   # 앞 점과의 차이로 적어 잘 눌리게
    cols=[dl(p[:,i],'<i2').tobytes() for i in range(3)]+[dl(n[:,i],'i1').tobytes() for i in range(2)]+[dl(u[:,i],'<i2').tobytes() for i in range(2)]+[dl(c[:,i],'u1').tobytes() for i in range(4)]+[dl(m[:,i],'u1').tobytes() for i in range(4)]+[dl(f.astype('<i4'),'<i4').tobytes()]
    return dict(n=len(V),t=len(f)),b''.join(cols)
def build():
    [f() for f in (well,homes1,homes2,market,clinic,school,mill,bridge,smith,station,bigtree,bell,rails)]; return nature()
def shrink(d,k=.5):  # 잎 네모는 구멍이 많으니 절반 크기로 줄여 그늘을 구한다
    V=d['V'].copy(); F=d['F']; lf=(d['M'][:,2]==LEAF)&(d['M'][:,0]==LAY['leaf']); T=F[lf[F[:,0]]]; c=V[T].mean(1); s=np.zeros_like(V); n=np.zeros(len(V)); [(np.add.at(s,T[:,i],c),np.add.at(n,T[:,i],1)) for i in range(3)]; q=n>0; V[q]+= (s[q]/n[q][:,None]-V[q])*k; return V
def bake():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SPP','40')); sc.render.threads_mode='FIXED'; sc.render.threads=4; w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=5.0; mat=bpy.data.materials.new('m'); ob={}
    for (k,st),g in S.items():
        d=g.pack(); V=shrink(d)[:,[0,2,1]]*np.array([1,-1,1]); me=bpy.data.meshes.new(f'{k}/{st}'); me.from_pydata(V.tolist(),[],d['F'].tolist()); me.validate(); me.materials.append(mat); me.color_attributes.new(name='ao',type='FLOAT_COLOR',domain='POINT'); me.color_attributes.active_color_index=0; o=bpy.data.objects.new(f'{k}/{st}',me); sc.collection.objects.link(o); ob[k,st]=o
    gx=np.arange(X0,X1+.01,.5); gz=np.arange(Z0,Z1+.01,.5); XX,ZZ=np.meshgrid(gx,gz); HH=H(XX,ZZ); nx=len(gx); V=np.column_stack([XX.ravel(),-ZZ.ravel(),HH.ravel()]); F=[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(len(gz)-1) for i in range(nx-1)]; me=bpy.data.meshes.new('ground'); me.from_pydata(V.tolist(),[],F); gm=bpy.data.materials.new('g'); gm.use_nodes=True; nt=gm.node_tree; nt.nodes.clear(); ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=16; ao.inputs['Distance'].default_value=4.5; em=nt.nodes.new('ShaderNodeEmission'); ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(ao.outputs['AO'],em.inputs['Color']); nt.links.new(em.outputs[0],ou.inputs[0]); me.materials.append(gm); gr=bpy.data.objects.new('ground',me); sc.collection.objects.link(gr)
    cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=max(X1-X0,Z1-Z0); co=bpy.data.objects.new('c',cam); co.location=((X0+X1)/2,-(Z0+Z1)/2,60); sc.collection.objects.link(co); sc.camera=co; res={}
    PH=[a for a in sys.argv[2:]] or ['ruin','built','img_ruin','img_built']; ST=dict(ruin=('ruin','base'),built=('built','life','base'))
    for ph in PH:
        img=ph.startswith('img_'); phase=ph.replace('img_',''); states=ST[phase]; sc.cycles.samples=int(os.environ.get('SPP','12'))
        for (k,st),o in ob.items(): o.hide_render=st not in states
        if img:
            for o in ob.values(): o.visible_camera=False
            sc.render.resolution_x=920; sc.render.resolution_y=1600; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='BW'; sc.view_settings.view_transform='Raw'; sc.cycles.samples=12; sc.cycles.use_denoising=False; sc.render.filepath=f'{G}/art/g2ui/town/ao_{phase}.png'; bpy.ops.render.render(write_still=True)
        else:
            res={}
            for (k,st),o in ob.items():
                if st not in states or (st=='base' and phase=='ruin'): continue
                bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO',target='VERTEX_COLORS'); a=np.empty(len(o.data.vertices)*4,'f4'); o.data.color_attributes['ao'].data.foreach_get('color',a); res[f'{k}/{st}']=a[::4].copy()
            np.savez_compressed(f'{G}/art/g2ui/town/ao_{phase}.npz',**res)
        print(ph,'초',round(time.time()-t0,1),flush=True)
def export(FIELDS):
    import zlib; ao={}
    for ph in ('ruin','built'):
        f=f'{G}/art/g2ui/town/ao_{ph}.npz'; os.path.exists(f) and ao.update(dict(np.load(f)))
    meta=[]; blob=b''
    def put(name,g,a=None,**x): 
        nonlocal blob
        if a is not None and len(a)!=g.n: print('그늘 다시 구워야 함',name); a=None
        h,b=pack(g,a); meta.append(dict(id=name,o=len(blob),**h,**x)); blob+=b
    for (k,st),g in S.items(): put(f'{k}/{st}',g,ao.get(f'{k}/{st}'),lights=g.lights) if g.lights else put(f'{k}/{st}',g,ao.get(f'{k}/{st}'))
    put('wheel',millwheel()); [put('p/'+k,person(k)) for k in PEOPLE]; [put('a/'+k,animal(k)) for k in ('hen','dog','ox','duck')]; [put('t/'+k,g) for k,g in train().items()]
    gx=np.arange(X0,X1+.01,1.0); gz=np.arange(Z0,Z1+.01,1.0); XX,ZZ=np.meshgrid(gx,gz); hh=np.round(H(XX,ZZ)*256).astype('<i2').tobytes(); b64=lambda b:base64.b64encode(b).decode(); z=zlib.compressobj(9,zlib.DEFLATED,-15); comp=z.compress(blob)+z.flush()
    J=dict(v=1,raw=len(blob),chunks=meta,land=dict(x0=X0,z0=Z0,w=len(gx),h=len(gz),step=1,d=b64(hh)),blocks={k:[v[0],v[1],v[2],v[3],v[4],round(padlevel(k) if k!='bell' else hf(v[0],v[1]),3)] for k,v in BL.items()},stream=[[x,round(float(sz(x)),2),round(float(wl(x)),2)] for x in range(-46,47,2)],rail=[[round(float(a),2),round(float(b),2)] for a,b in RAILS[::2]],railY=RY+.27,roads=[[w,[[round(float(a),2),round(float(b),2)] for a,b in P[::4]]] for w,P in ROADL],wheel=[BL['mill'][0]+1.6,round(float(wl(26.1))+1.75,2),round(float(sz(26.1)),2)],data=b64(comp))
    json.dump(CR,open(G+'/art/g2ui/town/craters.json','w')); open(OUT+'/town.json','w').write(json.dumps(J,ensure_ascii=False,separators=(',',':'))); print('craters',len(CR),'town.json',os.path.getsize(OUT+'/town.json')//1024,'KB raw',len(blob)//1024)
PEOPLE=('man','farmer','woman','mother','girl','boy','grandpa','student','soldier','nurse','kid','smith','sitman','sitwoman','wash')
if __name__=='__main__':
    t0=time.time(); FIELDS=build(); tot={}
    for (k,st),g in S.items(): tot[k]=tot.get(k,'')+f' {st}:{g.tris()}/{g.verts()}'
    if 'v' in sys.argv: [print(k,v) for k,v in tot.items()]
    print('합계',sum(g.tris() for g in S.values()),sum(g.verts() for g in S.values()),'초',round(time.time()-t0,1),flush=True)
    if 'bake' in sys.argv: bake()
    export(FIELDS); print('초',round(time.time()-t0,1))
