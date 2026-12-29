# 진영 물건: 상자, 통, 천막, 망루, 모래주머니, 철망, 대포, 트럭 … 그리고 부서진 조각들
from mk import *
W1,W2,W3,DK='#9c7350','#7a573f','#b98d61','#513a31'; OL,OL2,OL3='#76764e','#5f6042','#8f8f66'; CV,CV2='#d3c5a6','#ab9b80'; IR,IR2='#5f5d68','#8b8993'; ROPE='#c0a676'; BAG='#bda77a'
def j(R,c,k=.1): return np.clip(hexc(c)*(1+(R.random()*2-1)*k),0,1)
def bits(name,L,**kw):      # 파편: [(pivot,r,fn,soft)]
    for i,b in enumerate(L):
        p=Piece(f'{name}#{i}',90+i); b[2](p); p.save(ao=.25,rays=24,ground=False,grad=.08,meta=dict(pivot=[float(x) for x in b[0]],r=b[1],soft=1 if len(b)>3 and b[3] else 0))
def frame(p,w,h,d,t=.09,c=W3,bev=.014):  # 상자 테두리 각목
    for sx in (-1,1):
        for sz in (-1,1): 
            with p.at(sx*(w/2-t*.32),0,sz*(d/2-t*.32)): p.box(t,h,t,bev=bev,col=j(p.R,c),grain=.8)
    for y in (0,h-t):
        for s in (-1,1): 
            with p.at(0,y,s*(d/2-t*.28)): p.box(w-t*.6,t,t*.9,bev=bev,col=j(p.R,c),grain=.8)
            with p.at(s*(w/2-t*.28),y,0): p.box(t*.9,t,d-t*.6,bev=bev,col=j(p.R,c),grain=.8)
def crates():
    def crate(p,w=.98,h=.86,d=.92,c=W1,c2=W3):
        p.box(w*.93,h*.95,d*.93,bev=.02,col=c,lay='wood',uv=1/h,y=.02); frame(p,w,h,d,.1,c2)
        for s in (-1,1): p.plank((-w*.40,.10,s*(d/2+.005)),(w*.40,h-.10,s*(d/2+.005)),.095,.035,up=(0,0,1),col=j(p.R,c2),bev=.01)
    p=Piece('crate',3); crate(p); p.save()
    bits('crate',[((0,.43,s*.45),.26,lambda p:[p.plank((-.46,(k-1)*.26,0),(.46,(k-1)*.26+p.R.normal(0,.02),0),.23,.05,up=(0,0,1),col=j(p.R,W1,.16)) for k in range(3)]) for s in (-1,1)]+[((s*.45,.43,0),.2,lambda p:[p.plank((-.40,k*.2-.1,0),(.40,k*.2-.1,.02),.18,.05,up=(0,0,1),col=j(p.R,W1,.16)) for k in range(2)]) for s in (-1,1)]+[((.2*s,.8,.2*s),.16,lambda p:p.plank((-.48,0,0),(.45,0,.03),.10,.09,col=j(p.R,W3,.14))) for s in (-1,1)]+[((0,.1,.1),.14,lambda p:p.plank((-.30,0,0),(.33,0,0),.16,.05,col=j(p.R,W2,.14)))])
    p=Piece('crate_long',4); crate(p,1.7,.52,.62,W1,W2); 
    for x in (-.5,.5):
        with p.at(x,0,0): p.box(.05,.54,.65,bev=.01,col=IR,lay='metal')
    p.save()
    def ammo(p,c=OL):
        p.box(1.06,.40,.46,bev=.022,col=c,lay='wood',uv=2.3); 
        for x in (-.36,.36):
            with p.at(x,0,0): p.box(.085,.425,.49,bev=.012,col=OL2,lay='metal')
        with p.at(0,.36,0): p.box(1.09,.07,.49,bev=.015,col=mul(c,1.12),lay='wood',uv=2.3)
        for s in (-1,1): p.rod((s*.545,.2,-.09),(s*.545,.2,.09),.017,n=5,col=ROPE)
        with p.at(0,.27,.235): p.box(.12,.09,.03,bev=.01,col=IR2,lay='metal')
    p=Piece('ammo',5); ammo(p); p.save()
    bits('ammo',[((0,.2,s*.22),.2,lambda p:p.box(1.04,.36,.04,bev=.012,y=-.18,col=j(p.R,OL),lay='wood',uv=2.3)) for s in (-1,1)]+[((0,.4,0),.2,lambda p:p.box(1.06,.05,.46,bev=.012,col=j(p.R,OL3),lay='wood',uv=2.3)),((-.5,.2,0),.13,lambda p:p.box(.05,.36,.42,bev=.01,y=-.18,col=OL2,lay='wood',uv=2.3))]+[((.2*k-.2,.1,0),.07,lambda p:p.rod((-.17,0,0),(.17,0,0),.035,.012,n=6,col='#c9a04e',lay='metal')) for k in range(3)])
    p=Piece('ammo_open',6); p.box(1.06,.36,.46,bev=.02,col=OL,lay='wood',uv=2.3,skip='t'); 
    with p.at(0,.34,0): p.box(.98,.01,.38,col='#3a3426')
    with p.at(0,.36,-.24,rx=-1.9): p.box(1.08,.05,.48,bev=.012,col=OL3,lay='wood',uv=2.3)
    for k in range(9): p.rod((-.42+k*.105,.30,-.14),(-.42+k*.105,.37,.12),.036,.018,n=6,col='#d0a852',lay='metal')
    p.save()
def drum(p,c,c2,n=14,h=.90,r=.30):
    p.lathe([[r*.93,0,mul(c,.7)],[r,.025,c2],[r*.985,.05,c],[r*.985,h*.30,c],[r*1.035,h*.325,c2],[r*.985,h*.35,c],[r*.985,h*.64,c],[r*1.035,h*.665,c2],[r*.985,h*.69,c],[r*.985,h*.95,c],[r,h*.975,c2],[r*.94,h,c2],[r*.88,h*.985,mul(c,.8)]],n,lay='metal',ang=40,tile=2)
    with p.at(r*.45,h*.98,0): p.lathe([[.05,0,c2],[.05,.03,c2]],7)
def drums():
    for nm,c,c2 in (('barrel','#66785b','#8f9f7c'),('fuel','#a9412f','#d6694c')):
        p=Piece(nm,11); drum(p,c,c2); p.save()
        bits(nm,[((0,.72,0),.24,lambda p,c=c,c2=c2:p.lathe([[.29,-.14,c],[.30,.0,c],[.31,.1,c2],[.27,.13,mul(c,.8)]],11,cap=(False,True),lay='rust',closed=False)),((0,.2,0),.24,lambda p,c=c,c2=c2:p.lathe([[.28,-.16,mul(c,.7)],[.30,-.12,c2],[.29,.13,c]],11,cap=(True,False),lay='rust',closed=False))]+[((s*.22,.45,.05*s),.2,lambda p,c=c,s=s:p.grid(3,2,lambda u,v:[.30*math.sin((u-.5)*2.1),(v-.5)*.42+.05*math.sin(u*9),.30*math.cos((u-.5)*2.1)-.25],thick=.02,col=c,lay='rust')) for s in (-1,1)])
    p=Piece('drum_down',12); 
    with p.at(-.45,.30,0,0,0,-math.pi/2): drum(p,'#66785b','#8f9f7c')
    p.save()
    p=Piece('jerry',13); 
    for k in range(3):
        with p.at(-.32+k*.31,0,p.R.normal(0,.04),p.R.normal(0,.1)): p.box(.17,.46,.34,bev=.035,col=j(p.R,OL),lay='metal'); p.rod((0,.50,-.09),(0,.50,.07),.018,n=5,col=OL2); p.rod((0,.44,.12),(0,.53,.12),.03,n=6,col=OL2)
    p.save()
    p=Piece('jar',14); prof=lambda k:[[.17*k,0,'#4a3029'],[.20*k,.02,'#54362c'],[.31*k,.18*k,'#6b4334'],[.375*k,.40*k,'#7d4f3b'],[.35*k,.58*k,'#744a39'],[.27*k,.70*k,'#5d3b2f'],[.255*k,.73*k,'#5d3b2f'],[.30*k,.765*k,'#93654d']]; p.lathe(prof(1.),14,cap=(True,False),lay='plain',uv=1,ang=60); p.lathe([[.325,.76,'#8a5d47'],[.33,.79,'#a0725a'],[.20,.835,'#8d6049'],[.07,.85,'#8d6049'],[.055,.90,'#a37760'],[.0,.91,'#a37760']],14,cap=(True,False)); p.save()
    def shard(p,c): 
        a=p.R.uniform(.35,.6); p.grid(2,2,lambda u,v:[.34*math.sin((u-.5)*a*3)*(1-.5*v*u),(v-.5)*.34*(1-.3*u),.34*math.cos((u-.5)*a*3)-.30],thick=.028,col=j(p.R,c,.2))
    bits('jar',[((.25*math.cos(a),.3+.12*math.sin(a*2),.25*math.sin(a)),.14,lambda p:shard(p,'#7d4f3b')) for a in np.arange(6)*1.05]+[((0,.8,0),.16,lambda p:p.lathe([[.32,0,'#8a5d47'],[.33,.03,'#a0725a'],[.07,.08,'#8d6049'],[.0,.13,'#a37760']],10,cap=(True,False)))])
def cloth_tent(p,L,Ht,D,c,c2,wall=0.,open_=True,patch=0,seedph=0.,nx=7):
    ridge=lambda x: Ht-.17*(1-(abs(x)/(L/2))**2)*(L/4)
    def side(s):
        def fn(u,v):
            x=(u-.5)*L; h=ridge(x); 
            if wall: 
                if v<.62: q=v/.62; y=h*(1-q)+(wall+.10)*q-.10*math.sin(q*math.pi)*(1.1+.6*math.sin(u*19+seedph)); z=(D/2+.12)*q
                else: q=(v-.62)/.38; y=(wall+.10)*(1-q)+.02*q; z=D/2+.12-.10*q+.05*math.sin(u*23+seedph)*q
            else: y=h*(1-v)+.03*v-.17*math.sin(v*math.pi)*(.8+.6*math.sin(u*17+seedph+s))*Ht/2.2; z=D/2*v*(1+.03*math.sin(u*21+s*2))
            return [x*(1+.012*math.sin(v*9)),max(.02,y),s*z]
        f=(lambda u,v: fn(1-u,v)) if s<0 else fn
        def cf(u,v): t=.12+.55*v+.35*abs(math.sin(u*8.5+seedph+s*1.3))*(.4+v*.6); return mix(c,c2,min(1,t))
        p.grid(nx,5,f,thick=.035,uvk=(L*.35,D*.28),cf=cf,lay='canvas',ang=60)
    side(1); side(-1)
    for s in (-1,1):   # 앞뒤 막이
        x=s*(L/2-.03); h=ridge(L/2); w=D/2
        pt=[(0,h)]+([(w*.98,wall),(w,.02)] if wall else [(w,.02)])
        if s<0 or not open_:
            q=[[x,h-.03,0]]+([[x,wall,w*.98]] if wall else [])+[[x,.02,w]]+[[x,.02,0]]; r=[[a,b,-e] for a,b,e in q]
            for Q in (q,r): n=len(Q); p.add(Q,[list(range(n))],col=mix(c,c2,.75),lay='canvas',uv=.35,closed=False,out=0); 
            p.rod((x+s*.03,0,0),(x+s*.03,h,0),.035,n=6,col=W2)
        else:
            for z in (-1,1):   # 걷어 올린 앞자락
                p.grid(3,4,lambda u,v: [x+s*(.05+.38*u*v+.05*math.sin(v*8)), (h-.05)*(1-v)+.04, z*(w*v*(1-u*.62)+.02)],col=c,cf=lambda u,v:mix(c,c2,.25+.5*u+.2*v),lay='canvas',thick=.03,uvk=(.6,.8))
            q=[[x-s*.35,h-.15,0],[x-s*.35,.02,-w*.86],[x-s*.35,.02,w*.86]]; p.add(q,[[0,1,2]],col='#2b2030',closed=False,out=0)
            p.rod((x+s*.02,-.1,0),(x+s*.02,h+.28,0),.05,.04,n=7,col=W2,lay='bark')
    for sz in (-1,1):   # 당김줄과 말뚝
        for x in np.linspace(-L/2,L/2,3 if L<5 else 4):
            y=(wall+.05) if wall else .55; z=(D/2+.12) if wall else D/2*.80; e=(x*1.05,.0,sz*(D/2+(.95 if wall else .62))); p.rod((x,y,sz*z),e,.011,n=3,col=ROPE,out=0); p.rod((e[0],-.1,e[2]),(e[0]+.02,.18,e[2]+sz*.07),.025,.03,n=4,col=W2)
    for s in (-1,1): p.rod((s*L/2,ridge(L/2)+.1,0),(s*(L/2+1.0),0,0),.011,n=3,col=ROPE,out=0)
    for k in range(patch): u=p.R.uniform(.2,.8); s=p.R.choice([-1,1]); v=p.R.uniform(.3,.6); x=(u-.5)*L; h=ridge(x); y=h*(1-v)-.02; z=s*(D/2*v+.05); an=math.atan2(h,D/2); p.st.append((rotm(0,s*(math.pi/2-an)*1.0,0),np.array([x,y,z]),1.)); p.box(.42,.42,.02,bev=0,y=-.2,col=mix(c,'#8d7a5c',.45),lay='burlap',uv=1.4,out=0); p.st.pop()
def tents():
    p=Piece('tent',21); cloth_tent(p,3.8,2.25,3.3,CV,CV2,patch=2); p.save(ao=1.3,grad=.12)
    p=Piece('tent_olive',22); cloth_tent(p,5.4,2.9,4.2,'#a3a173','#6e6e48',wall=1.15,seedph=2); p.save(ao=1.6,grad=.12)
    p=Piece('tent_big',23); cloth_tent(p,8.2,3.7,5.8,'#dccfb2','#a99a83',wall=1.35,seedph=4,nx=10); p.save(ao=2.0,grad=.12)
    p=Piece('tent_torn',24); cloth_tent(p,4.4,1.7,3.5,'#a8987e','#6f6053',patch=3,seedph=7); 
    with p.at(.6,.7,.8,.4,.9,.2): p.box(1.4,.02,.9,bev=0,col='#4a3d3c',lay='canvas')
    p.save(ao=1.2,grad=.2)
    bits('tent',[((sx*.95,1.2,sz*.85),.3,lambda p,sx=sx,sz=sz:p.grid(4,3,lambda u,v:[(u-.5)*1.7,.13*math.sin(u*5+sx)*math.cos(v*4+sz),(v-.5)*1.5],thick=.025,col=CV,cf=lambda u,v:mix(CV,CV2,.2+.5*abs(math.sin(u*6+v*3))),lay='canvas',uvk=(.6,.6)),1) for sx in (-1,1) for sz in (-1,1)]+[((s*1.8,1.1,0),.12,lambda p:p.rod((0,-1.0,0),(.05,1.0,0),.05,.04,n=7,col=W2,lay='bark')) for s in (-1,1)]+[((0,2.0,0),.12,lambda p:p.rod((-1.0,0,0),(1.0,.04,0),.045,n=7,col=W2,lay='bark')),((0,.4,.9),.16,lambda p:p.box(.6,.3,.4,bev=.05,col='#7f7a55',lay='burlap'))])
def wheel(p,r,w=.09,n=14,sp=10,c=W2,hub=DK,tire='#6d6864',axis='x'):
    # x 축으로 도는 나무 바퀴(원점=가운데)
    A=np.arange(n)/n*2*np.pi; ring=lambda q,x: np.stack([np.full(n,x),np.sin(A)*q,np.cos(A)*q],1); V=np.concatenate([ring(r,-w/2),ring(r,w/2),ring(r*.80,w/2),ring(r*.80,-w/2)]); F=[];C=[]
    for i in range(n):
        k=(i+1)%n
        for a,b,cc in ((0,1,tire),(1,2,c),(2,3,mul(c,.7)),(3,0,c)): F.append([a*n+i,a*n+k,b*n+k,b*n+i]); C.append(cc)
    p.add(V,F,cols=C,ang=40,lay='bark')
    for i in range(sp): a=i/sp*2*np.pi; p.rod((0,math.sin(a)*.05,math.cos(a)*.05),(0,math.sin(a)*r*.84,math.cos(a)*r*.84),w*.26,n=4,col=c)
    p.rod((-w*.9,0,0),(w*.9,0,0),r*.17,n=8,col=hub); p.rod((-w*1.3,0,0),(w*1.3,0,0),r*.07,n=6,col=IR)
def tyre(p,r,w,n=14,c='#3c3842',hub='#7c7d4c'):
    p.st.append((rotm(0,0,-math.pi/2),np.zeros(3),1.)); p.lathe([[r*.62,-w/2,c],[r*.92,-w/2,mul(c,1.1)],[r,-w*.30,mul(c,1.25)],[r,w*.30,mul(c,1.25)],[r*.92,w/2,mul(c,1.1)],[r*.62,w/2,c],[r*.52,w*.30,hub],[r*.2,w*.34,mul(hub,1.1)],[r*.16,w*.52,mul(hub,1.2)],[.0,w*.52,hub]],n,cap=(True,False),lay='plain',ang=38); p.st.pop()
def carts():
    def body(p):
        for k in range(5): p.plank((-.46+k*.23,.68,-1.15),(-.46+k*.23,.68+p.R.normal(0,.008),1.15),.215,.055,col=j(p.R,W1,.12))
        for s in (-1,1): 
            p.plank((s*.60,.92,-1.15),(s*.60,.92,1.15),.30,.05,up=(1,0,0),col=j(p.R,W3)); [p.plank((s*.62,.62,z),(s*.64,1.14,z),.07,.05,up=(1,0,0),col=W2) for z in (-1.0,0,1.0)]; p.tube([(s*.44,.62,1.1),(s*.44,.60,-1.2),(s*.36,.50,-2.2),(s*.30,.58,-2.9)],[.05,.05,.045,.035],6,col=W2,lay='bark')
        p.rod((-.34,.57,-2.82),(.34,.57,-2.82),.035,n=6,col=W2); p.rod((-.80,.56,.1),(.80,.56,.1),.05,n=7,col=DK)
    p=Piece('cart',31); body(p)
    for s in (-1,1):
        with p.at(s*.76,.56,.1): wheel(p,.56)
    p.blob(.36,.24,.5,8,5,y=.98,col='#d1b06a',lay='burlap',noise=.12); 
    with p.at(-.15,1.24,.25,.4): p.blob(.28,.18,.42,8,5,col='#c4a363',lay='burlap',noise=.12)
    with p.at(.2,.72,-.7,.2): p.box(.5,.36,.4,bev=.02,col=W2,lay='wood',uv=2.2)
    p.rod((-.55,1.1,.1),(.55,1.12,.2),.015,n=4,col=ROPE); p.save(ao=.9)
    bits('cart',[((s*.76,.56,.1),.4,lambda p:wheel(p,.56)) for s in (-1,1)]+[((-.4+k*.27,.7,.2),.2,lambda p:p.plank((0,0,-.8),(.04,0,.75),.21,.055,col=j(p.R,W1,.15))) for k in range(4)]+[((s*.6,.95,0),.2,lambda p:p.plank((0,0,-.9),(0,0,.9),.28,.05,col=j(p.R,W3,.15))) for s in (-1,1)]+[((.1,1.0,.1),.28,lambda p:p.blob(.34,.2,.42,7,4,col='#d1b06a',lay='burlap',noise=.15)),((0,.6,-2),.14,lambda p:p.rod((0,0,-.8),(.05,0,.8),.05,.035,n=6,col=W2,lay='bark'))])
    p=Piece('cart_broken',32); 
    with p.at(0,-.16,0,0,.10,.22): body(p)
    with p.at(.76,.40,.1,0,0,.1): wheel(p,.56)
    with p.at(-1.25,.08,.5,.5,0,math.pi/2-.12): wheel(p,.56)
    p.save(ao=.9)
def fences():
    def f(p,L=2.4,h=1.05):
        n=int(L/.27)
        for k in range(n): x=-L/2+.13+k*L/n; hh=h*p.R.uniform(.84,1.12); p.plank((x,-.05,p.R.normal(0,.012)),(x+p.R.normal(0,.035),hh,p.R.normal(0,.02)),.20,.045,up=(0,0,1),col=j(p.R,W1,.17),bev=.02)
        for y in (.28,.78): p.plank((-L/2-.05,y+p.R.normal(0,.03),-.05),(L/2+.05,y+p.R.normal(0,.03),-.05),.09,.05,up=(0,0,1),col=j(p.R,W2))
    p=Piece('fence',41); f(p); p.save(ao=.5)
    bits('fence',[((-1.0+i*.4,.5,0),.14,lambda p:p.plank((0,-.48,0),(p.R.normal(0,.05),.5,0),.19,.045,up=(0,0,1),col=j(p.R,W1,.2),bev=.02)) for i in range(6)]+[((0,.5,0),.12,lambda p:p.plank((-.7,0,0),(.6,.05,0),.09,.05,up=(0,0,1),col=j(p.R,W2)))])
    p=Piece('palisade',42)     # 끝을 깎은 통나무 울
    for k in range(9): x=-1.72+k*.43; h=2.5*p.R.uniform(.9,1.08); r=.20*p.R.uniform(.88,1.1); p.tube([(x,-.3,0),(x+p.R.normal(0,.02),h*.55,p.R.normal(0,.03)),(x+p.R.normal(0,.04),h,p.R.normal(0,.03)),(x+p.R.normal(0,.03),h+.42,0)],[r,r*.96,r*.9,.02],7,col=j(p.R,W2,.16),lay='bark',ang=50)
    for y in (.8,1.9): p.rod((-1.95,y,.22),(1.95,y+.05,.22),.075,n=6,col=W1,lay='bark'); [p.lathe([[.235,y-.05,ROPE],[.25,y,ROPE],[.235,y+.05,ROPE]],7) for _ in (0,)][:0]
    p.save(ao=.7)
    p=Piece('spikes',43)       # 뾰족 말뚝 방책
    p.rod((-1.6,.42,0),(1.6,.48,.0),.10,n=7,col=W2,lay='bark')
    for k in range(7): x=-1.35+k*.45; s=1 if k%2 else -1; p.tube([(x,-.12,-s*.75),(x,.45,0),(x+p.R.normal(0,.03),1.0,s*.62),(x,1.16,s*.80)],[.075,.075,.07,.01],6,col=j(p.R,W1,.15),lay='bark')
    p.save(ao=.6)
    p=Piece('hedgehog',44); 
    for a,b in (((-.8,0,-.45),(.8,1.35,.45)),((.8,0,-.45),(-.8,1.35,.45)),((0,0,.95),(0,1.35,-.95))): 
        p.plank(a,b,.17,.035,col='#7d5a4c',lay='rust',grain=None,uv=1); p.plank(a,b,.035,.15,col='#8b6452',lay='rust',grain=None,uv=1)
    p.save(ao=.6)
    p=Piece('gatewood',45)     # 진영 문: 통나무 기둥과 가로대
    for s in (-1,1): p.tube([(s*2.6,-.3,0),(s*2.6,2.4,0),(s*2.56,4.7,0)],[.21,.19,.16],8,col=W2,lay='bark'); p.rod((s*2.6,.0,.9),(s*2.6,1.9,.1),.08,n=6,col=W1,lay='bark'); p.lathe([[.0,0]],3) if 0 else None
    p.tube([(-3.2,4.15,0),(0,4.05,.03),(3.2,4.18,0)],[.15,.16,.14],7,col=W1,lay='bark'); p.tube([(-2.9,3.35,0),(2.9,3.38,0)],[.09,.09],6,col=W1,lay='bark')
    with p.at(0,3.45,.12): p.box(2.4,.62,.07,bev=.02,col=W3,lay='wood',uv=1.6)
    p.save(ao=1.)
def bagrow(p,rows,n,arc=0,wob=.05,c=BAG,k=1.):
    for r in range(rows):
        m=n-(.5 if r%2 else 0) if arc==0 else n-(r%2)*.5; m=int(math.ceil(m)) if r%2==0 else int(m); 
        for i in range(m):
            u=(i-(m-1)/2)*.60*k; a=u/arc if arc else 0; x=math.sin(a)*arc if arc else u; z=arc-math.cos(a)*arc if arc else 0
            with p.at(x+p.R.normal(0,wob*.4),.13*k+r*.225*k,z+p.R.normal(0,wob),-a+p.R.normal(0,.10),p.R.normal(0,.05),p.R.normal(0,.05)): p.blob(.34*k,.15*k,.21*k,7,3,pw=.66,noise=.06,col=j(p.R,c,.13),lay='burlap',uv=1.3)
def bags():
    p=Piece('sandbags',51); bagrow(p,4,4); p.save(ao=.5)
    p=Piece('sandbags_low',52); bagrow(p,2,4); p.save(ao=.5)
    p=Piece('sandbags_arc',53); bagrow(p,4,8,2.3); p.save(ao=.7)
    p=Piece('sandbags_pile',54); 
    for k in range(11): a=k*2.4; r=.25*math.sqrt(k); 
    for k in range(12):
        a=k*2.4; r=.24*math.sqrt(k)
        with p.at(math.cos(a)*r,.13+.17*max(0,2-r*2.2),math.sin(a)*r,a+1,p.R.normal(0,.12),p.R.normal(0,.12)): p.blob(.33,.145,.205,8,4,pw=.72,noise=.08,col=j(p.R,BAG,.13),lay='burlap',uv=1.3)
    p.save(ao=.5)
    bits('sandbags',[((-1.0+i*.4,.2+.25*(i%3),0),.2,lambda p:p.blob(.33,.14,.2,7,4,pw=.72,noise=.1,col=j(p.R,BAG,.14),lay='burlap',uv=1.3)) for i in range(6)])
def tower_():
    def tw(p,h,w,t,roof=True):
        for sx in (-1,1):
            for sz in (-1,1): p.tube([(sx*w,-.3,sz*w),(sx*(w+t)/2,h*.5,sz*(w+t)/2),(sx*t,h,sz*t)],[.17,.155,.14],7,col=j(p.R,W2,.1),lay='bark')
        lv=[.12*h,.46*h,.80*h]
        for i,y in enumerate(lv):
            q=w+(t-w)*y/h
            for a,b in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
                e=1.1; p.rod((a[0]*q*(e if a[0]!=b[0] else 1),y,a[1]*q*(e if a[1]!=b[1] else 1)),(b[0]*q*(e if a[0]!=b[0] else 1),y+p.R.normal(0,.05),b[1]*q*(e if a[1]!=b[1] else 1)),.085,n=6,col=j(p.R,W1,.12),lay='bark')
                if i<2: y2=lv[i+1]; r=w+(t-w)*y2/h; p.rod((a[0]*q,y,a[1]*q),(b[0]*r,y2,b[1]*r),.06,n=5,col=j(p.R,W2,.12),lay='bark'); (p.rod((b[0]*q,y,b[1]*q),(a[0]*r,y2,a[1]*r),.06,n=5,col=j(p.R,W2,.12),lay='bark') if a[1]==b[1] else 0)
        for sx in (-1,1):
            for sz in (-1,1):
                for y in lv: q=w+(t-w)*y/h; 
        e=t+.55; n=9
        for k in range(n): x=-e+(k+.5)*2*e/n; p.plank((x,h+.05,-e-.05),(x,h+.05+p.R.normal(0,.01),e+.05*p.R.random()),2*e/n*.95,.07,col=j(p.R,W3,.14),bev=0)
        for a in range(4):
            with p.at(0,h+.08,0,a*math.pi/2):
                m=7
                for k in range(m): 
                    if a==0 and k==3: continue
                    x=-e+.15+k*(2*e-.3)/(m-1); p.plank((x,0,e-.03),(x+p.R.normal(0,.03),.95+p.R.normal(0,.07),e-.03),  .30,.05,up=(0,0,1),col=j(p.R,W1,.17),bev=0)
                p.rod((-e,.88,e+.04),(e,.90,e+.04),.05,n=5,col=W2,lay='bark')
        if roof:
            y=h+2.35
            for sx in (-1,1):
                for sz in (-1,1): p.rod((sx*(e-.12),h,sz*(e-.12)),(sx*(e-.18),y+.1,sz*(e-.18)),.085,n=6,col=W2,lay='bark')
            for a in range(4):
                with p.at(0,y,0,a*math.pi/2): R=e+.65; p.grid(5,4,lambda u,v:[(u-.5)*2*R*(1-v*.86),-.06+1.35*v**.92-.07*math.sin(u*31)*(1-v)*(.6),R*(1-v*.90)],thick=.13,uvk=(1.6,1.0),col='#c79a5c',cf=lambda u,v:mix('#cda263','#a87b4a',.25+.6*abs(math.sin(u*17+a))),lay='thatch',ang=50)
            with p.at(0,y+1.12,0): p.lathe([[.42,0,'#a87b4a'],[.30,.25,'#cda263'],[.0,.55,'#d8b274']],8,cap=(True,False),lay='thatch')
        for k in range(int(h/.42)): y=.25+k*.42; z=w+(t-w)*y/h+.32-.0*k; p.rod((-.28,y,z),(.28,y,z),.035,n=4,col=W3)
        for s in (-1,1): p.rod((s*.28,-.1,w+.36),(s*.28,h+.5,t+.32),.045,n=5,col=W2)
    p=Piece('tower',61); tw(p,6.6,1.75,1.25); p.save(ao=1.8,grad=.14)
    p=Piece('tower_low',62); tw(p,3.6,1.5,1.25); p.save(ao=1.6,grad=.14)
    p=Piece('tower_ruin',63); tw(p,5.0,1.7,1.35,False); p.save(ao=1.6,grad=.18,tint=lambda q,n,c:c*np.array([.62,.55,.58])*(1-.25*smooth(3,5.6,q[1])))
def barb(p,c,k=.065):
    d=p.R.normal(0,1,3); d/=np.linalg.norm(d); e=np.cross(d,p.R.normal(0,1,3)); e/=np.linalg.norm(e); p.add([c-d*k,c+e*.016,c+d*k,c-e*.016],[[0,1,2,3]],col=IR2,closed=False,out=0)
def wires():
    def knife(p):     # 거마(나무 X 틀에 철망)
        for x in (-1.45,1.45): p.rod((x,-.1,-.55),(x+.02,1.1,.50),.06,n=6,col=W2,lay='bark'); p.rod((x,-.1,.55),(x-.02,1.1,-.50),.06,n=6,col=W2,lay='bark')
        p.rod((-1.7,.56,0),(1.7,.58,0),.055,n=6,col=W1,lay='bark')
        def strand(a,b,sag=.06,m=7):
            q=[np.array(a)*(1-t)+np.array(b)*t-np.array([0,sag*math.sin(t*math.pi),0]) for t in np.linspace(0,1,m)]; p.tube(q,.013,3,cap=False,col=IR,out=0,closed=False)
            for k in range(1,m*2-1): t=k/(m*2-1); c=np.array(a)*(1-t)+np.array(b)*t-np.array([0,sag*math.sin(t*math.pi),0]); barb(p,c)
        for y,z in ((1.02,.44),(1.02,-.44),(.24,.38),(.24,-.38),(.80,.0),(.62,.30),(.62,-.30)): strand((-1.45,y,z),(1.45,y,z))
        strand((-1.45,1.02,.44),(1.45,.24,.38)); strand((-1.45,.24,-.38),(1.45,1.02,-.44))
    p=Piece('wire',71); knife(p); p.save(ao=.6)
    p=Piece('wire_coil',72); L=3.4; n=7; m=n*11; q=[]
    for i in range(m+1): t=i/m; a=t*n*2*np.pi; r=.42*(1+.08*math.sin(i*1.3)); q.append((-L/2+L*t+.09*math.cos(a),.42+math.sin(a)*r,math.cos(a)*r))
    p.tube(q,.014,3,cap=False,col=IR,out=0,closed=False,ang=90)
    for i in range(0,m,2): barb(p,np.array(q[i]))
    for x in (-1.6,0,1.6): p.rod((x,-.2,.05),(x+.03,1.0,0),.035,n=5,col=W2)
    p.save(ao=.5)
    p=Piece('wire_fence',73)
    for x in (-1.9,-.0,1.9): p.tube([(x,-.3,0),(x+p.R.normal(0,.03),1.35,p.R.normal(0,.03))],[.06,.05],6,col=W2,lay='bark')
    for y in (.35,.75,1.15):
        for s in (0,1): a=(-1.9+s*1.9,y,0); b=(s*1.9,y+p.R.normal(0,.03),0); q=[np.array(a)*(1-t)+np.array(b)*t-np.array([0,.06*math.sin(t*math.pi),0]) for t in np.linspace(0,1,6)]; p.tube(q,.012,3,cap=False,col=IR,out=0,closed=False); [p.rod(np.array(a)*(1-t)+np.array(b)*t+np.array([0,.05-.06*math.sin(t*math.pi),0]),np.array(a)*(1-t)+np.array(b)*t-np.array([0,.05+.06*math.sin(t*math.pi),.02]),.009,n=3,col=IR2,out=0) for t in np.linspace(.1,.9,5)]
    p.save(ao=.5)
def rifle(p,bayo=True,c=W1):      # 총구 +Y, 길이 1.25
    p.plank((0,-.02,0),(0,.30,.0),.055,.13,up=(1,0,0),col=c,bev=.012,taper=(1,1)); p.plank((.0,.28,.02),(0,.42,.035),.05,.075,up=(1,0,0),col=mul(c,.9),bev=0); p.plank((0,.40,.035),(0,.88,.035),.048,.055,up=(1,0,0),col=c,bev=0); p.rod((0,.80,.05),(0,1.22,.05),.014,n=4,col=IR,lay='metal'); p.rod((0,.42,.06),(0,.56,.06),.022,n=4,col=IR2,lay='metal'); p.rod((.0,.47,.05),(.07,.45,.04),.010,n=4,col=IR2)
    if bayo: p.plank((0,1.16,.03),(0,1.50,.03),.03,.008,up=(1,0,0),col='#c9c8d2',grain=None,lay='metal',bev=0)
    p.tube([(0,.12,-.055),(0,.45,-.075),(0,.80,-.0)],.012,4,col='#8b6f4d',cap=False,closed=False,out=0)
def bitsnpieces():
    p=Piece('stuck_rifle',81)
    with p.at(.02,1.30,0,.3,math.pi,0): rifle(p)
    p.save(ao=.3)
    p=Piece('rifle_helmet',82)
    with p.at(0,1.28,0,.4,math.pi,0): rifle(p)
    with p.at(.0,1.22,.0,0,.12,.16): p.lathe([[.165,0,'#6c6f45'],[.17,.02,'#8a8c5c'],[.155,.08,'#7c7d4c'],[.11,.145,'#7c7d4c'],[.0,.17,'#8a8c5c']],10,lay='metal',ang=70)
    p.save(ao=.3)
    p=Piece('rifle_stack',83)
    for a in (0,2.1,4.2):
        with p.at(math.sin(a)*.36,0,math.cos(a)*.36,a,-.27,0): rifle(p,True)
    p.save(ao=.4)
    p=Piece('rifle_down',84)
    with p.at(0,.05,-.6,.2,math.pi/2,0): rifle(p,True)
    p.save(ao=.2)
    p=Piece('helmet',85)
    with p.at(0,.02,0,.4,.25,.2): p.lathe([[.165,0,'#5f623d'],[.175,.02,'#8a8c5c'],[.155,.09,'#7c7d4c'],[.11,.15,'#7c7d4c'],[.0,.175,'#8a8c5c']],10,lay='metal',ang=70)
    p.save(ao=.25)
    p=Piece('stake',86); p.tube([(0,-.25,0),(.02,.5,.01),(.07,1.15,.03),(.075,1.25,.03)],[.06,.055,.045,.01],6,col=W2,lay='bark'); p.save(ao=.3)
    p=Piece('shovel',87); 
    with p.at(0,0,0,.4,.16,.1): p.rod((0,.2,0),(0,1.15,0),.02,n=6,col=W3); p.box(.2,.28,.02,bev=.008,taper=(1.1,1),col=IR2,lay='metal',y=-.05); p.rod((-.08,1.16,0),(.08,1.16,0),.02,n=5,col=W2)
    p.save(ao=.2)
    p=Piece('logs',88)
    for k,(x,y) in enumerate(((-.32,.16),(0,.16),(.32,.16),(-.16,.43),(.16,.43),(0,.70))): p.tube([(x,y,-1.05+p.R.normal(0,.08)),(x,y,1.05+p.R.normal(0,.08))],.16*p.R.uniform(.9,1.05),8,col=j(p.R,W2,.15),lay='bark'); 
    p.save(ao=.4)
    p=Piece('planks',89)
    for k in range(6): a=p.R.normal(0,.5); p.plank((-math.cos(a)*.8,.04+k*.035,-math.sin(a)*.8+p.R.normal(0,.12)),(math.cos(a)*.8,.04+k*.045,math.sin(a)*.8),.2,.045,col=j(p.R,W1,.2))
    p.save(ao=.4)
    p=Piece('campfire',90)
    for k in range(9):
        a=k/9*2*np.pi
        with p.at(math.cos(a)*.52,.05,math.sin(a)*.52,a): p.blob(.14,.11,.13,5,3,noise=.22,col=j(p.R,'#8c8094',.14),lay='rockh')
    for k in range(6): a=k*1.05; p.tube([(math.cos(a)*.44,.05,math.sin(a)*.44),(-math.cos(a)*.05,.52,-math.sin(a)*.05)],[.065,.05],6,col=j(p.R,'#4f3730',.15),lay='bark')
    p.lathe([[.30,.01,'#ff9a3c'],[.0,.05,'#ffd27a']],8,cap=(False,False),closed=False,out=0,glow=.9)
    p.save(ao=.4)
    p=Piece('cookpot',91)
    for k in range(3): a=k*2.09; p.rod((math.cos(a)*.75,-.05,math.sin(a)*.75),(math.cos(a)*-.04,1.55,math.sin(a)*-.04),.035,n=5,col=W2,lay='bark')
    p.rod((0,1.5,0),(0,.85,0),.01,n=3,col=IR,out=0); p.lathe([[.12,.42,'#3a3540'],[.26,.46,'#453f4a'],[.30,.62,'#4d4752'],[.27,.78,'#5a5460'],[.30,.80,'#6c6672'],[.27,.79,'#2c2830'],[.0,.74,'#8a6a4a']],12,cap=(True,False),lay='metal'); p.save(ao=.5)
    p=Piece('stump',92); p.lathe([[.40,-.1,'#5c463e'],[.30,.12,'#6b5145'],[.265,.45,'#7a5d4c'],[.25,.55,'#8a6a54'],[.225,.565,'#cfa574'],[.0,.55,'#dcb684']],11,cap=(False,False),lay='bark',closed=False,ang=45); [p.tube([(math.cos(a)*.18,.16,math.sin(a)*.18),(math.cos(a)*.42,.02,math.sin(a)*.42),(math.cos(a)*.66,-.10,math.sin(a)*.66)],[.12,.08,.03],6,col='#604a40',lay='bark') for a in (0,1.4,2.7,4.1,5.2)]; p.save(ao=.4)
    p=Piece('flag',93); p.tube([(0,-.25,0),(.0,1.9,0),(.03,3.7,0)],[.055,.048,.036],7,col=W2,lay='bark'); p.lathe([[.06,3.7,'#c9a35a'],[.07,3.76,'#e2c27a'],[.0,3.92,'#e2c27a']],7); 
    p.grid(7,4,lambda u,v:[.03+1.7*u,3.55-1.15*v-.16*u*u+.05*math.sin(u*7),.16*math.sin(u*6.5+v*.6)*u],thick=.018,col='#b8423a',cf=lambda u,v:mix('#c24a40','#8f302f',.5+.5*math.sin(u*6.5+1)),lay='canvas',uvk=(.8,.5)); p.save(ao=.4)
    bits('flag',[((0,.8,0),.1,lambda p:p.rod((0,-.9,0),(.0,.85,.03),.055,.045,n=7,col=W2,lay='bark')),((0,2.6,0),.1,lambda p:p.rod((0,-.9,0),(.04,1.0,0),.047,.036,n=7,col=W2,lay='bark')),((.8,3.0,0),.12,lambda p:p.grid(4,3,lambda u,v:[(u-.5)*1.6,(.5-v)*1.1,.12*math.sin(u*6+v)],thick=.018,col='#b8423a',lay='canvas',uvk=(.8,.5)),1)])
    p=Piece('basket',94); p.lathe([[.20,0,'#8f6f43'],[.27,.12,'#b08a55'],[.31,.27,'#c29c63'],[.33,.30,'#d2ae74'],[.28,.29,'#7d6040'],[.0,.24,'#c0483a']],12,cap=(True,False),lay='burlap'); [p.blob(.07,.07,.07,6,4,col=j(p.R,'#c8503c',.2)) for _ in ()]; p.save(ao=.3)
    p=Piece('bundle',95); p.blob(.42,.30,.36,9,6,y=.28,noise=.14,col='#c9bda6',lay='canvas'); p.tube([(-.10,.58,0),(0,.70,.02),(.12,.62,.05)],[.09,.05,.08],6,col='#b8ab92',lay='canvas'); [p.tube([(x,.05,z),(x*.6,.50,z*.6),(0,.60,0)],.018,4,col='#8a6f4e',cap=False,closed=False,out=0) for x,z in ((.4,.1),(-.4,.1),(.05,.36),(.05,-.36))]; p.save(ao=.4)
def telegraph():
    p=Piece('pole',101); p.tube([(0,-.4,0),(.02,3.5,0),(.05,7.4,.02)],[.15,.13,.10],8,col='#85644c',lay='bark'); 
    for y in (6.9,6.35): 
        p.plank((-.95,y,.1),(.95,y+.02,.1),.11,.09,col=W2)
        for x in (-.85,-.5,.5,.85): p.lathe([[.03,y+.05,IR],[.05,y+.08,'#dcd6e2'],[.055,y+.14,'#f1ecf4'],[.03,y+.2,'#dcd6e2']],6) if 0 else None
    for y in (6.9,6.35):
        for x in (-.85,-.5,.5,.85):
            with p.at(x,y+.05,.1): p.lathe([[.025,0,IR],[.05,.05,'#dcd6e2'],[.055,.11,'#f1ecf4'],[.0,.16,'#dcd6e2']],6,cap=(True,False))
    p.save(ao=.4,grad=.08)
    p=Piece('pole_broken',102); p.tube([(0,-.4,0),(.05,1.6,0),(.16,2.6,.04),(.2,2.9,.06)],[.15,.14,.11,.02],8,col='#6b5146',lay='bark'); 
    with p.at(.25,2.5,0,.3,0,-1.2): p.tube([(0,0,0),(0,2.4,0),(0,4.2,0)],[.12,.11,.10],8,col='#85644c',lay='bark'); p.plank((-.8,3.7,.1),(.8,3.7,.1),.11,.09,col=W2)
    p.save(ao=.5)
    p=Piece('mast',103)     # 무전 돛대
    for s in range(3): a=s*2.094; p.rod((math.cos(a)*.42,-.1,math.sin(a)*.42),(math.cos(a)*.10,9.5,math.sin(a)*.10),.035,n=5,col=IR2,lay='metal')
    for i in range(13):
        y=.4+i*.68; r=.42-.32*y/9.5; r2=.42-.32*(y+.68)/9.5
        for s in range(3): a=s*2.094; b=a+2.094; p.rod((math.cos(a)*r,y,math.sin(a)*r),(math.cos(b)*r,y,math.sin(b)*r),.016,n=3,col=IR2,out=0); p.rod((math.cos(a)*r,y,math.sin(a)*r),(math.cos(b)*r2,y+.68,math.sin(b)*r2),.016,n=3,col=IR2,out=0)
    p.rod((0,9.4,0),(0,12.2,0),.03,.015,n=5,col=IR); [p.rod((0,8.6,0),(math.cos(a)*4.2,0,math.sin(a)*4.2),.012,n=3,col=IR,out=0) for a in (0.5,2.6,4.7)]; p.save(ao=.4)
def guns():
    p=Piece('fieldgun',111)
    for s in (-1,1):
        with p.at(s*.78,.56,0): tyre(p,.56,.20,hub=OL2)
        p.plank((s*.18,.45,-.2),(s*.75,.16,-2.6),.13,.13,col=OL,lay='metal',grain=None); 
        with p.at(s*.80,.02,-2.72,s*-.24): p.box(.34,.34,.1,bev=.02,col=OL2,lay='metal')
    p.rod((-.80,.56,0),(.80,.56,0),.07,n=8,col=OL2,lay='metal'); 
    with p.at(0,.62,-.05): p.box(.42,.36,.62,bev=.04,col=OL,lay='metal')
    with p.at(0,1.10,-.30,0,-.16): p.box(.24,.22,1.2,bev=.03,col=OL3,lay='metal',y=-.11); p.st.append((rotm(0,math.pi/2,0),np.zeros(3),1.)); p.lathe([[.085,-.9,OL2],[.10,-.7,OL],[.085,.0,OL],[.068,.9,OL],[.06,2.2,OL],[.055,2.45,OL2],[.105,2.48,IR],[.105,2.80,IR],[.055,2.82,'#2a2630']],10,lay='metal'); p.st.pop(); p.rod((0,-.16,-.5),(0,-.16,1.0),.055,n=7,col=OL2,lay='metal')
    for s in (-1,1):   # 방패
        with p.at(s*.44,.42,.38,s*.10,-.14): p.box(.78,1.08,.035,bev=.012,col=OL,lay='metal',taper=(.86,1))
    with p.at(0,1.28,.36,0,-.14): p.box(.44,.22,.035,bev=.012,col=OL,lay='metal')
    p.save(ao=.8)
    p=Piece('mg',112)     # 바퀴 달린 중기관총
    for s in (-1,1):
        with p.at(s*.27,.20,0): wheel(p,.20,.05,10,6,OL2,IR,IR)
    p.rod((-.27,.2,0),(.27,.2,0),.03,n=6,col=IR); p.plank((0,.22,0),(0,.10,-.85),.10,.08,col=OL2,lay='metal',grain=None); 
    with p.at(0,.38,.0): p.box(.13,.18,.34,bev=.02,col=OL,lay='metal',y=-.02); p.st.append((rotm(0,math.pi/2,0),np.array([0,.07,.15]),1.)); p.lathe([[.065,0,OL],[.07,.03,OL3],[.07,.5,OL],[.06,.53,OL2],[.03,.55,IR],[.02,.68,IR]],9,lay='metal'); p.st.pop()
    for s in (-1,1): 
        with p.at(s*.20,.28,.12,s*.12): p.box(.30,.48,.025,bev=.01,col=OL,lay='metal')
    with p.at(.24,.0,-.1): p.box(.2,.2,.26,bev=.015,col=OL2,lay='metal')
    p.save(ao=.5)
    p=Piece('mortar',113); p.lathe([[.30,0,IR],[.30,.04,IR2],[.12,.06,IR]],10,lay='metal'); p.tube([(0,.05,-.02),(0,1.05,.46)],[.055,.055],9,col=OL2,lay='metal'); [p.rod((0,.80,.36),(s*.32,0,.62),.018,n=5,col=IR) for s in (-1,1)]; p.save(ao=.4)
def trucks():
    def truck(p,c=OL,c2=OL2,cover=True,burnt=False,canv='#8d8a5f'):
        L='rust' if burnt else 'metal'; tz='#2f2a33' if burnt else '#3c3842'
        for z in (1.72,-1.05,-1.95):
            for s in (-1,1):
                with p.at(s*.84,.46,z,0,0,0): tyre(p,.46 if not burnt else .40,.24 if z>0 else .34,12,tz,c2)
        with p.at(0,.62,-.1): p.box(.8,.18,4.7,bev=.02,col=mul(c2,.8),lay=L)
        with p.at(0,.80,1.75): p.box(1.02,.62,1.35,bev=.10,col=c,lay=L,taper=(.86,.96))   # 보닛
        with p.at(0,.72,2.46): p.box(.94,.66,.07,bev=.02,col=c2,lay=L); [p.plank((x,.06,.05),(x,.60,.05),.04,.03,up=(0,0,1),col=mul(c,1.1),grain=None,lay=L) for x in (-.33,-.2,-.07,.07,.2,.33)]
        for s in (-1,1):    # 흙받이, 전조등
            p.grid(5,1,lambda u,v:[s*(.58+.40*v),.62+.40*math.sin(min(1,u*1.25)*math.pi*.62),2.42-1.55*u],thick=.04,col=c,lay=L); 
            with p.at(s*.56,1.02,2.42,0,math.pi/2): p.lathe([[.06,-.08,c2],[.12,0,c],[.12,.05,mul(c,1.2)],[.0,.06,'#f4ecd0' if not burnt else '#3a343c']],9,cap=(True,False))
        with p.at(0,.36,2.62): p.box(1.75,.16,.10,bev=.02,col=c2,lay=L)
        with p.at(0,.82,.62): p.box(1.62,.74,1.05,bev=.05,col=c,lay=L)      # 운전칸
        with p.at(0,1.56,.62): p.box(1.56,.60,.98,bev=.05,col='#4b4a58' if not burnt else '#2f2a30',lay='plain',taper=(.94,.88))
        with p.at(0,2.13,.60): p.box(1.62,.09,1.08,bev=.04,col=mul(c,1.1),lay=L)
        for s in (-1,1): [p.rod((s*.77,1.5,z),(s*.72,2.16,z*.97+.02),.045,n=5,col=c,lay=L) for z in (.16,1.08)]
        p.rod((0,1.55,1.10),(0,2.14,1.05),.03,n=4,col=c)
        with p.at(0,.86,-1.45): p.box(1.86,.12,3.0,bev=.02,col=W2 if not burnt else '#51413f',lay='wood',uv=1.4); 
        for s in (-1,1): 
            with p.at(s*.93,.95,-1.45): p.box(.06,.52,3.0,bev=.015,col=W1 if not burnt else '#5a4744',lay='wood',uv=1.4)
        for z in (.05,-2.95):
            with p.at(0,.95,z): p.box(1.86,.52,.06,bev=.015,col=W1 if not burnt else '#5a4744',lay='wood',uv=1.4)
        if cover: p.grid(8,6,lambda u,v:[.98*math.cos(math.pi*(1-u))*(1+.0*v),1.36+(1.10-.05*abs(math.sin(v*math.pi*3)))*math.sin(math.pi*u)**.62,-2.98+3.06*v],thick=.05,col=canv,cf=lambda u,v:mix(canv,mul(canv,.68),.25+.6*abs(math.sin(v*9.4))),lay='canvas',uvk=(1.2,1.2),ang=60); p.add([[.95,1.36,-2.94],[-.95,1.36,-2.94],[-.72,2.18,-2.94],[0,2.40,-2.94],[.72,2.18,-2.94]],[[0,1,2,3,4]],col='#3a3440',closed=False,out=0)
        else: [p.tube([(-.93,1.4,z),(-.86,2.1,z),(-.45,2.42,z),(.45,2.42,z),(.86,2.1,z),(.93,1.4,z)],.025,5,col=IR if not burnt else '#4a3a3a',lay='rust') for z in (-2.85,-1.95,-1.05,-.1)]
    p=Piece('truck',121); truck(p); p.save(ao=1.2,grad=.14)
    p=Piece('truck_open',122); truck(p,cover=False); 
    for k in range(5):
        with p.at(p.R.uniform(-.45,.45),.98,-2.5+k*.55,p.R.normal(0,.2)): p.box(.7,.42,.45,bev=.02,col=j(p.R,OL if k%2 else W1,.12),lay='wood',uv=2.2)
    p.save(ao=1.2,grad=.14)
    p=Piece('truck_wreck',123); 
    with p.at(0,-.18,0,0,.02,.09): truck(p,'#6a5048','#4d3c3b',False,True)
    p.save(ao=1.2,grad=.2,tint=lambda q,n,c:c*(.72+.28*smooth(-.4,.6,vnoise(q[None],1.1)[0])))
def build():
    crates(); drums(); tents(); carts(); fences(); bags(); tower_(); wires(); bitsnpieces(); telegraph(); guns(); trucks()
