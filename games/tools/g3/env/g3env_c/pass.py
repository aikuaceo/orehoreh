# 죽미령 고갯길: T-34 줄, 무반동총, 우의 덮은 개인호, 붉은 흙 벼랑, 이정표, 지프, 포탄 상자. 앞은 +Z
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cmk import *
G,G2,G3='#6a7450','#4c5640','#8d9670'; TR='#3f3a42'
def prism(p,prof,w0,w1=None,col=G,lay='metal',uv=.5,x=0,**k):   # 옆모습 [[z,y]…] 을 폭 w 로 밀어낸 덩이. w1=위쪽 폭
    y=[q[1] for q in prof]; lo,hi=min(y),max(y); W=lambda q:w0 if w1 is None else w0+(w1-w0)*(q-lo)/max(1e-6,hi-lo); n=len(prof)
    V=[[x-W(b)/2,b,a] for a,b in prof]+[[x+W(b)/2,b,a] for a,b in prof]; F=[list(range(n)),[n+i for i in range(n)][::-1]]+[[i,n+i,n+(i+1)%n,(i+1)%n] for i in range(n)]
    ar=sum(prof[i][0]*prof[(i+1)%n][1]-prof[(i+1)%n][0]*prof[i][1] for i in range(n))
    if ar>0: F=[f[::-1] for f in F]
    bev=k.pop('bev',0)
    if bev: V,F,B=p._bev(V,F,bev); p.add(V,F,col=col,lay=lay,uv=uv,bevf=B,**k)
    else: p.add(V,F,col=col,lay=lay,uv=uv,**k)
def track(p,x,L=5.5,h=.84,w=.5,wheels=5,r=.40,col=TR,wc=G2):
    m=8; prof=[]
    for i in range(m+1): a=-math.pi/2+math.pi*i/m; prof.append([L/2-h/2+math.cos(a)*h/2,h/2+math.sin(a)*h/2])
    for i in range(m+1): a=math.pi/2+math.pi*i/m; prof.append([-L/2+h/2+math.cos(a)*h/2,h/2+math.sin(a)*h/2])
    prism(p,prof,w,col=col,lay='metal',uv=.9,x=x)
    s=1 if x>0 else -1
    for i in range(wheels):
        z=-L/2+h/2+.05+(L-h-.1)*i/(wheels-1)
        with p.at(x+s*(w/2-.03),h/2,z,0,0,-s*math.pi/2): p.lathe([[r,0,mul(wc,.75)],[r,.07,wc],[r*.62,.05,mul(wc,1.2)],[r*.25,.12,mul(wc,1.35)]],10,cap=(False,True),lay='metal')
    for i in range(12):
        z=-L/2+h*.4+(L-h*.8)*i/11; p.add(*_bar(x,h+.005,z,w+.04,.05,.14),col=mul(col,1.4),lay='metal',out=0)
def _bar(x,y,z,w,h,d):
    V=[[x-w/2,y,z-d/2],[x+w/2,y,z-d/2],[x+w/2,y,z+d/2],[x-w/2,y,z+d/2]]; return V,[[3,2,1,0]]
def t34():
    p=Piece('c_t34',601)
    for x in (-1.24,1.24): track(p,x)
    prism(p,[[-2.7,.42],[2.3,.42],[2.85,.95],[2.85,1.0],[-3.0,1.0]],1.9,col=G2); prism(p,[[-3.0,.98],[2.92,.98],[1.45,1.66],[-2.5,1.66]],3.0,2.12,col=G,bev=.03)
    p.hull([(sx*1.0*k,y,z) for sx in (-1,1) for (k,y,z) in ((.86,1.62,1.35),(.60,1.62,-1.25),(1.0,1.62,.35),(.62,2.42,1.15),(.52,2.40,-1.0),(.76,2.44,.15),(.98,2.0,.9),(.72,2.0,-1.5))],bev=.07,seg=2,col=mul(G,1.06),lay='metal')
    with p.at(-.36,2.40,-.12): p.lathe([[.34,0,G2],[.33,.26,G],[.22,.31,G3]],10,lay='metal')
    with p.at(.38,2.42,.1): p.lathe([[.27,0,G2],[.25,.06,G3]],9,lay='metal')
    with p.at(0,1.98,1.30): p.box(.86,.46,.34,bev=.07,y=-.23,col=G2,lay='metal')
    p.tube([(0,2.02,1.4),(0,2.05,3.3),(0,2.08,5.0)],[.135,.10,.085],8,col=G,lay='metal'); p.tube([(0,2.075,4.9),(0,2.085,5.12)],[.11,.11],8,col=G2,lay='metal')
    with p.at(.52,1.36,2.02,0,-.46): p.box(.40,.30,.12,bev=.03,col=G2,lay='metal')
    with p.at(-.55,1.40,1.98,0,-1.1): p.box(.62,.44,.08,bev=.03,col=G2,lay='metal')
    with p.at(1.12,1.32,2.05): p.pane(.30,.30,.42,-.06,'plain','#ffeeb0',glow=1.)
    for x in (-1.32,1.32):
        for z in (-1.35,.1): 
            with p.at(x,1.35,z,0,math.pi/2): p.lathe([[.20,-.42,G2],[.22,-.38,mul(G,1.1)],[.22,.38,mul(G,1.1)],[.20,.42,G2]],9,lay='metal')
        p.plank((x*.98,1.06,2.9),(x*.98,1.06,-3.0),.62,.05,col=G,lay='metal',bev=0)
    for x in (-.5,.5): 
        with p.at(x,.98,-2.95,0,-.5): p.lathe([[.12,0,G2],[.12,.34,TR]],8,lay='metal')
    with p.at(-1.0,1.66,-1.9): p.box(.7,.30,.9,bev=.1,col='#8f8462',lay='canvas')
    p.plank((-.9,1.70,-2.3),(1.1,1.72,-2.2),.24,.18,col=W2,lay='bark')
    p.save(ao=1.0,grad=.22,top=('#a89f86',.75,.95,.22))
def guns():
    # 75밀리 무반동총
    p=Piece('c_rr75',611); C,C2='#737a58','#50573f'
    for a in (0,2.15,4.13): p.rod((0,.62,0),(math.sin(a)*.72,.02,math.cos(a)*.72),.038,.028,6,col=C2,lay='metal')
    with p.at(0,.62,0): p.lathe([[.10,0,C2],[.10,.16,C]],8,lay='metal')
    p.tube([(0,.88,-.95),(0,.90,-.55)],[.12,.13],10,col=C2,lay='metal'); p.tube([(0,.90,-.60),(0,.96,1.35)],[.085,.07],10,col=C,lay='metal'); p.tube([(0,.957,1.25),(0,.963,1.40)],[.082,.082],10,col=C2,lay='metal')
    p.box(.16,.18,.34,bev=.02,y=1.0,col=C2,lay='metal'); p.rod((-.14,1.0,.05),(-.14,1.16,.30),.03,.03,6,col=TR,lay='metal'); p.rod((0,.84,-.3),(.34,.78,-.32),.022,.022,5,col=C2,lay='metal')
    for i,(x,z) in enumerate(((.75,-.7),(.95,-.55),(.85,-.95))):
        with p.at(x,.06,z,.4+i*.3,math.pi/2): p.lathe([[.045,-.30,'#c8a24e'],[.045,.14,'#c8a24e'],[.042,.16,C],[.012,.34,C2]],7,lay='metal')
    p.save(ao=.6,grad=.12)
    # 우의를 덮은 개인호
    p=Piece('c_poncho',612); R=p.R; C,C2='#6c7452','#4b543d'
    p.grid(8,6,lambda u,v:[(u-.5)*2.5,.95*(1-abs(2*v-1)**1.5)*(1-.42*abs(2*u-1)**2)+.05*math.sin(u*9+v*5)+.02,(v-.5)*2.0*(1+.12*math.sin(u*7))],thick=.035,col=C,lay='canvas',uvk=(1.4,1.2),cf=lambda u,v:mix(C2,C,.35+.5*math.sin(3.14*v)+.15*math.sin(u*21)),ang=60)
    for x in (-.86,.86): p.rod((x,0,0),(x,1.02,0),.030,.024,5,col=W1,lay='bark')
    for x,z in ((-1.35,.9),(1.35,.9),(-1.35,-.9),(1.35,-.9)): p.rod((x*.92,.10,z),(x*1.12,0,z*1.12),.014,.014,4,col=ROPE,lay='plain')
    p.grid(14,3,lambda u,v:[math.sin(u*TAU_)*(1.55+.5*v)*(1+.06*math.sin(u*31)),.34*math.sin(3.14*min(1,v*1.05))*(1+.25*math.sin(u*TAU_*3+1)),math.cos(u*TAU_)*(1.15+.5*v)],col='#8a5a42',lay='mud',uvk=(3,.5),cf=lambda u,v:mix('#6d4536','#a06c4c',.3+.5*v+.2*math.sin(u*40)),closed=False)
    p.save(ao=.9,grad=.18)
TAU_=math.tau
def banks():
    # 길을 내느라 깎은 붉은 흙 벼랑: 폭 8 m, 앞은 +Z. y=0 이 길바닥
    for k,(H,sd) in enumerate(((4.6,1),(3.4,2),(5.6,3))):
        p=Piece('c_bank_'+'abc'[k],620+k); W=8.4; A,B,C='#8f4d36','#c07a52','#5f3730'
        def f(u,v,H=H,sd=sd):
            x=(u-.5)*W; e=1-abs(2*u-1)**5*.55; n=float(fbm3(np.array([[x*.45,v*2.2,sd*7.]]),1.,3,sd)[0]); r=.55*math.sin(x*1.9+sd*2+math.sin(v*4)*.4)*(1-v*.5); h=H*e*(1+.10*math.sin(x*.9+sd)); y=h*min(1,v*1.18)-.35*(1-v); z=1.3-1.9*v**1.5+.34*r*math.sin(3.14*min(1,v*1.1))+.55*n*(1-abs(2*v-1)**3)
            if v>.86: z-=(v-.86)*15.; y=h*(1+(v-.86)*.55)
            return [x,y,z]
        def cf(u,v,sd=sd):
            q=.5+.5*math.sin(v*17+math.sin(u*11+sd)*1.3); m=mix(A,B,.18+.5*q*abs(math.sin(u*23+v*3))); m=m*(1-.35*max(0,1-v*3))+hexc(C)*.35*max(0,1-v*3); return m if v<.88 else mix('#7d8a42','#4c6a30',.4+.4*math.sin(u*19))
        p.grid(22,9,f,col=A,lay='rockv',uvk=(3.2,1.8),cf=cf,closed=False,ang=42)
        for i in range(9):          # 드러난 뿌리와 돌
            u=.06+.88*p.R.random(); q=f(u,.80); s=p.R.normal(0,.35); p.tube([(q[0],q[1]+.1,q[2]+.04),(q[0]+s*.5,q[1]-.5,q[2]+.36),(q[0]+s,q[1]-1.0-.5*p.R.random(),q[2]+.42)],[.045,.03,.008],4,col='#6d4a38',lay='bark',out=0)
        for i in range(6):
            u=.05+.9*p.R.random(); v=.1+.5*p.R.random(); q=f(u,v); r=.16+.22*p.R.random(); p.hull([(q[0]+r*x,q[1]+r*.7*y,q[2]+r*.7*z) for x,y,z in p.R.normal(0,.6,(12,3))],bev=.03,col=mix('#8a7a80','#a5907f',p.R.random()),lay='rockh')
        for i in range(7):          # 발치에 흘러내린 흙
            x=(p.R.random()-.5)*W*.95; r=.35+.5*p.R.random()
            with p.at(x,-.05,1.35+.5*p.R.random(),p.R.random()*6): p.blob(r,r*.32,r*.8,7,4,noise=.25,col=mix('#7d4634','#a5674a',p.R.random()),lay='mud')
        p.save(ao=1.6,grad=.20,ground=True)
def road():
    # 이정표
    p=Piece('c_milepost',631); p.box(.17,3.0,.17,bev=.02,y=-.2,taper=(.9,.9),col=W2,lay='wood')
    for y,t,rz,s in ((2.35,'오산',.04,1),(1.78,'수원',-.05,-1)):
        with p.at(.10*s,y,.11,0,0,rz):
            V=[[-.62,-.21,-.03],[.62,-.21,-.03],[.86,0,-.03],[.62,.21,-.03],[-.62,.21,-.03]]; V=[[a*s,b,c] for a,b,c in V]; V=V if s>0 else V[::-1]; n=len(V); V=V+[[a,b,c+.06] for a,b,c in V]; p.add(V,[list(range(n))[::-1],list(range(n,2*n))]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],col='#d8c39c',lay='wood',uv=1.); letters(p,t,.27,0,0,.036,col='#3a2a30',gap=.12)
    p.save(ao=.7,grad=.12)
    # 지프
    p=Piece('c_jeep',632); C,C2='#70764f','#4d543a'
    prism(p,[[-1.55,.52],[1.45,.52],[1.45,.98],[.42,1.04],[.30,1.02],[.30,.70],[-.95,.70],[-.95,1.02],[-1.55,1.02]],1.44,col=C,bev=.02)
    for x in (-.73,.73):
        p.plank((x,.94,1.62),(x,.90,.50),.30,.05,col=C,lay='metal',bev=0); p.plank((x,.94,1.62),(x,.70,1.72),.30,.05,up=(0,0,1),col=C,lay='metal',bev=0)
        for z in (1.02,-1.02):
            with p.at(x,.37,z,0,0,math.pi/2): p.lathe([[.18,-.10,C2],[.36,-.10,TR],[.385,-.04,TR],[.385,.06,TR],[.36,.12,TR],[.18,.10,C],[.05,.13,C2]],12,lay='metal')
    prism(p,[[1.47,.55],[1.52,.55],[1.52,.98],[1.47,.98]],1.0,col=C2)
    for x in (-.36,.36):
        with p.at(x,.80,1.53,0,math.pi/2): p.lathe([[.12,0,C2],[.12,.03,'#ffeeb4']],9,lay='plain',glow=.75)
    for i in range(7): p.rod((-.24+.08*i,.60,1.53),(-.24+.08*i,.94,1.53),.014,.014,4,col=C2,lay='metal')
    for x in (-.66,.66): p.rod((x,1.02,.36),(x,1.52,.22),.022,.022,5,col=C2,lay='metal')
    p.rod((-.66,1.52,.22),(.66,1.52,.22),.022,.022,5,col=C2,lay='metal'); p.rod((-.66,1.05,.36),(.66,1.05,.36),.022,.022,5,col=C2,lay='metal')
    for x in (-.35,.35):
        with p.at(x,.72,-.10): p.box(.48,.14,.46,bev=.04,col='#8a8462',lay='canvas')
        with p.at(x,.80,-.36,0,-.18): p.box(.48,.44,.10,bev=.04,col='#8a8462',lay='canvas')
    with p.at(0,.74,-1.18): p.box(1.0,.34,.50,bev=.06,col='#8f8a64',lay='canvas')
    with p.at(.36,1.08,.06,0,-.6): p.lathe([[.17,-.012,TR],[.19,0,TR],[.17,.012,TR]],10,cap=(False,False),lay='metal')
    with p.at(0,.78,-1.60,0,math.pi/2): p.lathe([[.16,-.08,C2],[.35,-.08,TR],[.37,0,TR],[.35,.08,TR],[.16,.08,C2]],11,lay='metal')
    p.save(ao=.9,grad=.20,top=('#a89f86',.8,1.,.16))
ALL=dict(t34=t34,guns=guns,banks=banks,road=road)
if __name__=='__main__': build('pass',[ALL[k] for k in (sys.argv[1:] or ALL)])
