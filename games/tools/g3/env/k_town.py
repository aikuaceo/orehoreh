# 읍내와 다리: 콘크리트 다리, 나무다리, 석축, 가게, 벽돌집과 폐허, 전봇대. 앞은 +Z (다리는 Z 방향으로 놓인다)
from mk import *
from k_camp import j, W1, W2, W3, DK, OL, OL2, IR, IR2, ROPE, BAG
from k_house import giwa, walls, base, GI, GI2, PL, ST, ST2, TM, hang
CO,CO2,CO3='#a79ea4','#847b87','#beb4b6'; BR,BR2='#a8604a','#7e4438'
def bridges():
    def rail(p,L,x,broken=False):     # 난간: 기둥과 두 줄 가로대
        n=max(2,round(L/1.6))
        for k in range(n+1): z=-L/2+k*L/n; 
        for k in range(n):
            z=-L/2+(k+.5)*L/n
            with p.at(x,0,z-L/n/2): p.box(.26,.95,.26,bev=.03,col=CO,lay='concrete',uv=.6)
            if broken and p.R.random()<.4: continue
            for y in (.34,.74): p.plank((x,y,z-L/n/2),(x,y+p.R.normal(0,.01),z+L/n/2),.13,.16,col=CO3,lay='concrete',grain=None,bev=.02,uv=.6)
    def deck(p,L,W=6.6):
        p.box(W,.42,L,bev=.04,y=-.42,col=CO,lay='concrete',uv=.33); 
        for x in (-W/2+.35,W/2-.35): 
            with p.at(x,0,0): p.box(.62,.16,L,bev=.03,col=CO3,lay='concrete',uv=.4)
        for x in (-2.2,0,2.2): 
            with p.at(x,-1.15,0): p.box(.42,.75,L*.995,bev=.03,col=CO2,lay='concrete',uv=.33)
        for k in range(round(L/2.2)): z=-L/2+(k+.5)*L/round(L/2.2); p.plank((-W/2+.3,-.70,z),(W/2-.3,-.70,z),.26,.42,col=CO2,lay='concrete',grain=None,bev=.02)
    p=Piece('bridge_span',401); deck(p,8.); rail(p,8.,-3.05); rail(p,8.,3.05); p.save(ao=1.8,ground=False,grad=.10)
    p=Piece('bridge_pier',402); 
    p.hull(np.array([[x*k,y,z*k] for y,k in ((-6.2,1.06),(-1.55,1.)) for x,z in ((-2.9,-.55),(2.9,-.55),(3.5,0),(2.9,.55),(-2.9,.55),(-3.5,0))]),bev=.06,col=CO2,lay='concrete',uv=.33); p.box(7.0,.42,1.5,bev=.05,y=-1.58,col=CO,lay='concrete',uv=.4); p.save(ao=1.6,ground=False,grad=.24)
    p=Piece('bridge_end',403); p.box(8.6,7.0,3.0,bev=.08,y=-7.0,col=CO2,lay='stone',uv=.36)
    for s in (-1,1):
        with p.at(s*3.45,0,.2): p.box(.75,1.75,.75,bev=.06,col=CO,lay='concrete',uv=.5); p.box(.95,.20,.95,bev=.04,y=1.75,col=CO3,lay='concrete'); 
    p.save(ao=1.6,ground=False)
    p=Piece('bridge_broken',404); L=4.6; deck(p,L); rail(p,L,-3.05,True); rail(p,L,3.05,True)
    for k in range(9): x=p.R.uniform(-3,3); p.tube([(x,-.25,L/2-.2),(x+p.R.normal(0,.1),-.3,L/2+.5),(x+p.R.normal(0,.2),-.8-p.R.random()*.6,L/2+.8+p.R.random()*.4)],.025,4,col='#7a4a3a',lay='rust',out=0)
    for k in range(7): 
        with p.at(-2.8+k*.95,-.42,L/2+p.R.uniform(-.1,.3),p.R.normal(0,.5),p.R.normal(0,.2)): p.box(p.R.uniform(.6,1.1),.40,p.R.uniform(.5,1.0),bev=.03,jit=.08,col=CO,lay='concrete',uv=.4)
    p.save(ao=1.6,ground=False)
    p=Piece('truss_span',405); deck(p,8.,6.0); T='#6f7486'
    for s in (-1,1):
        x=s*2.85; H=4.6; p.plank((x,H,-4),(x,H,4),.34,.32,col=T,lay='metal',grain=None); p.plank((x,.35,-4),(x,.35,4),.30,.28,col=T,lay='metal',grain=None)
        for k in range(5): z=-4+k*2; p.plank((x,.3,z),(x,H,z),.22,.20,up=(1,0,0),col=T,lay='metal',grain=None,bev=0)
        for k in range(4): z=-4+k*2; a,b=((.4,z),(H-.1,z+2)) if k<2 else ((H-.1,z),(.4,z+2)); p.plank((x,a[0],a[1]),(x,b[0],b[1]),.18,.16,up=(1,0,0),col=T,lay='metal',grain=None,bev=0)
    for k in range(3): z=-4+k*4; p.plank((-2.85,4.6,z),(2.85,4.6,z),.22,.2,col=T,lay='metal',grain=None,bev=0)
    for k in range(2): z=-4+k*4; p.plank((-2.85,4.6,z),(2.85,4.6,z+4),.12,.1,col=T,lay='metal',grain=None,bev=0); p.plank((2.85,4.6,z),(-2.85,4.6,z+4),.12,.1,col=T,lay='metal',grain=None,bev=0)
    p.save(ao=1.6,ground=False)
    p=Piece('bridge_wood',406); L=6.
    for k in range(16): z=-L/2+(k+.5)*L/16; p.plank((-1.6,0,z),(1.6+p.R.normal(0,.05),0,z),L/16*.94,.09,col=j(p.R,W1,.18),bev=.01)
    for x in (-1.2,0,1.2): p.tube([(x,-.20,-L/2),(x,-.18,L/2)],.14,7,col=W2,lay='bark')
    for z in (-2.6,0,2.6):
        for s in (-1,1): p.rod((s*1.45,-2.4,z),(s*1.45,1.0,z),.11,n=7,col=W2,lay='bark')
        p.tube([(-1.7,-.42,z),(1.7,-.42,z)],.12,7,col=W2,lay='bark')
    for s in (-1,1): p.rod((s*1.45,.92,-L/2),(s*1.45,.95,L/2),.06,n=6,col=W1,lay='bark'); p.rod((s*1.45,.48,-L/2),(s*1.45,.5,L/2),.045,n=5,col=W1,lay='bark')
    p.save(ao=.9,ground=False)
    p=Piece('bank_wall',408); p.grid(8,4,lambda u,v:[(u-.5)*6,-3.4*v+.03*math.sin(u*23+v*9),.9*v+.05*math.sin(u*31+v*17)],col=ST,lay='stone',uvk=(2.6,1.6),closed=False,out=.6,cf=lambda u,v:mix(ST,ST2,v*.8)); 
    with p.at(0,-.10,-.25): p.box(6,.24,.7,bev=.04,col='#b3a8ae',lay='rockh',uv=.5)
    p.save(ao=.8,ground=False)
def tinroof(p,W,D,y0,H,c='#8f7f86',c2='#6f5f68',gable=True):
    for s in (1,-1): p.grid(6,2,lambda u,v,s=s:[(2*u-1)*W/2*s,y0+H*(1-v),s*D/2*v],thick=.07,uvk=(W*.42,.9),lay='tin',cf=lambda u,v:mix(c,c2,.25+.5*abs(math.sin(u*9))),ang=40)
    p.box(W+.05,.10,.24,y=y0+H-.03,col=mul(c,.8),lay='metal')
    if gable:
        for s in (1,-1): x=s*(W/2-.35); p.add([[x,y0-.05,D/2-.3],[x,y0-.05,-D/2+.3],[x,y0+H*(1-.6/D)-.05,0]],[[0,1,2] if s>0 else [2,1,0]],col=PL,lay='plaster',uv=.5,closed=False,out=0)
def storey(p,W,D,y,h,front,sides=True,col=PL,lay='plaster',tc='#5e4238',lit=False):       # 앞 칸: door shop window blank
    t=.14; n=len(front); w=W/n
    for s in (-1,1):
        with p.at(s*(W/2-t/2),y,0): p.box(t,h,D,col=col,lay=lay,uv=.42)
    with p.at(0,y,-D/2+t/2): p.box(W,h,t,col=col,lay=lay,uv=.42)
    for i,k in enumerate(front):
        with p.at(-W/2+(i+.5)*w,y,D/2-t/2):
            if k=='blank': p.box(w,h,t,col=col,lay=lay,uv=.42)
            elif k=='window':
                p.box(w,h*.32,t,col=col,lay=lay,uv=.42); p.box(w,h*.20,t,y=h*.80,col=col,lay=lay,uv=.42); q=w*.68
                for s in (-1,1):
                    with p.at(s*(q/2+(w-q)/4),0,0): p.box((w-q)/2,h*.50,t,y=h*.31,col=col,lay=lay,uv=.42)
                p.pane(q,h*.49,.0,h*.315,'window','#c9d2d6' if not lit else '#ffdf9a',glow=.8 if lit else 0); p.plank((-q/2-.08,h*.31,.10),(q/2+.08,h*.31,.10),.14,.07,col=tc,bev=0); p.plank((-q/2-.06,h*.81,.09),(q/2+.06,h*.81,.09),.10,.08,col=tc,bev=0)
            elif k=='shop':
                p.box(w,h*.20,t,y=h*.80,col=col,lay=lay,uv=.42); p.box(w*.96,h*.26,t*.8,col='#8a6048',lay='wood',uv=.8); p.pane(w*.96,h*.54,.0,h*.26,'window','#b9c2c4' if not lit else '#ffdf9a',uv=(2,1),glow=.8 if lit else 0); [p.plank((s*w*.48,0,.04),(s*w*.48,h*.82,.04),.12,.10,up=(0,0,1),col=tc,bev=0) for s in (-1,1)]
            elif k=='door':
                p.box(w,h*.18,t,y=h*.82,col=col,lay=lay,uv=.42); q=min(1.2,w*.7)
                for s in (-1,1):
                    with p.at(s*(q/2+(w-q)/4),0,0): p.box((w-q)/2,h*.82,t,col=col,lay=lay,uv=.42)
                p.pane(q,h*.82,.0,0,'gate','#7d5a46'); [p.plank((s*q/2,0,.07),(s*q/2,h*.83,.07),.10,.08,up=(0,0,1),col=tc,bev=0) for s in (-1,1)]
            elif k=='dark': p.pane(w,h,-.3,0,'plain','#2a2026')
    p.plank((-W/2-.02,y+h,D/2+.02),(W/2+.02,y+h,D/2+.02),.14,.16,col=tc,bev=0)
def shops():
    def awn(p,x0,x1,y,z,c='#b9b09a',c2='#8a7f78',d=1.1): p.grid(6,2,lambda u,v:[x0+(x1-x0)*u,y-.42*v-.06*math.sin(u*math.pi*3)*v,z+d*v],thick=.03,col=c,lay='canvas',uvk=(1.5,.6),cf=lambda u,v:mix(c,c2,.5 if int(u*6)%2 else 0)); [p.rod((x,y-.42,z+d-.03),(x,0,z+d-.03),.035,n=5,col=W2) for x in (x0+.05,x1-.05)]
    p=Piece('shop0',411); base(p,6.0,4.4,.16,.12); storey(p,6.0,4.4,.16,2.7,['shop','door','shop']); giwa(p,7.6,6.2,2.98,1.6,hip=False,nu=8,nv=4,up=.12); 
    with p.at(0,2.52,2.34): p.sign('쌀 상회',2.6,.62,col='#e6d1a0')
    awn(p,-2.9,-1.0,2.3,2.2); p.save(ao=1.6,grad=.10)
    p=Piece('shop1',412); base(p,5.4,4.6,.16,.12); storey(p,5.4,4.6,.16,2.6,['shop','door']); storey(p,5.4,4.6,2.84,2.3,['window','window'],col='#a08c74',lay='wood'); tinroof(p,6.2,5.6,5.16,1.35); 
    with p.at(-.2,2.86,2.42): p.sign('춘천 여관',3.6,.62,col='#d8c092')
    with p.at(2.75,3.7,2.75,math.pi/2): p.sign('약방',1.05,.46,back=True,col='#e6d1a0')
    p.save(ao=1.7,grad=.10)
    p=Piece('shop2',413); base(p,6.4,4.8,.16,.12); storey(p,6.4,4.8,.16,2.7,['shop','shop','door'],col='#c7b49a'); storey(p,6.4,4.8,2.94,2.3,['window','window','window'],col='#c7b49a'); giwa(p,7.8,6.4,5.30,1.5,hip=False,nu=8,nv=4,up=.12)
    with p.at(-.8,2.92,2.52): p.sign('철물점',3.2,.66,col='#cfb98c')
    awn(p,-3.1,.9,2.45,2.4,'#7f8f7a','#b9b09a'); p.save(ao=1.7,grad=.10)
    p=Piece('shop3',414); base(p,5.0,4.4,.16,.12); storey(p,5.0,4.4,.16,2.9,['shop','door'],col='#93a0a0'); p.box(5.3,1.35,.25,y=3.0,bev=0,col='#93a0a0',lay='plaster',uv=.42) if 0 else None
    with p.at(0,3.05,2.05): p.box(5.2,1.25,.22,col='#93a0a0',lay='plaster',uv=.42); p.box(5.4,.16,.36,y=1.22,col='#c9c2ba',lay='plain')
    tinroof(p,5.2,4.6,3.06,.9); 
    with p.at(0,3.62,2.24): p.sign('이발관',3.0,.68,col='#efe0ba')
    p.lathe([[.10,1.2,'#e9e2d6'],[.10,1.45,'#b8433c'],[.10,1.70,'#e9e2d6'],[.10,1.95,'#4a6a94'],[.10,2.1,'#e9e2d6']],8) if 0 else None; p.save(ao=1.6,grad=.10)
def bricks():
    def facade(p,W,H,floors,n,ruin=None,t=.32,c=BR):       # 창 난 벽돌 벽: ruin(x)->남은 높이
        fh=H/floors; w=W/n
        for f in range(floors):
            for i in range(n):
                x=-W/2+(i+.5)*w; y=f*fh; top=ruin(x) if ruin else H
                if y>top: continue
                h=min(fh,top-y); door=f==0 and i==n//2
                def seg(sw,sh,sy,sx=0): 
                    sh=min(sh,h-sy)
                    if sh<=.05: return
                    with p.at(x+sx,y,0): p.box(sw,sh,t,y=sy,col=j(p.R,c,.07),lay='brick',uv=.62,vary=0)
                q=w*.46; b=0 if door else fh*.30
                if b: seg(w,b,0)
                seg((w-q)/2,fh*.50 if not door else fh*.80,b,-(q/2+(w-q)/4)); seg((w-q)/2,fh*.50 if not door else fh*.80,b,(q/2+(w-q)/4)); seg(w,fh*.20,fh*.80)
                if h>fh*.8:
                    with p.at(x,y+fh*.78,t/2): p.box(q+.3,.18,.12,col=CO3,lay='concrete')
                    if not ruin: 
                        with p.at(x,y,0): p.pane(q,fh*.80-b,-.05,b,'gate' if door else 'window','#6d4c3c' if door else '#aeb8bc')
                if b and h>b: 
                    with p.at(x,y+b-.05,t/2+.03): p.box(q+.24,.10,.16,col=CO3,lay='concrete')
    p=Piece('brick0',421); W,D,H=7.2,5.0,6.2
    with p.at(0,0,D/2): facade(p,W,H,2,5)
    for s in (-1,1):
        with p.at(s*W/2,0,0,s*math.pi/2): facade(p,D,H,2,3)
    p.box(W,H,.3,y=0,col=BR,lay='brick',uv=.62) if 0 else None
    with p.at(0,H,0): p.box(W+.6,.30,D+.7,col=CO3,lay='concrete',uv=.4,bev=.03); p.box(W+.2,.55,D+.3,y=.30,col=BR,lay='brick',uv=.62); p.box(W+.4,.12,D+.5,y=.82,col=CO3,lay='concrete',bev=.02)
    p.save(ao=1.8,grad=.10)
    r1=lambda seed,H,k: (lambda x,s=np.random.default_rng(seed).random(4): H*(.42+k*(.5+.5*math.sin(x*1.1+s[0]*6))+.12*math.sin(x*3.7+s[1]*6)))
    for i,(W,H,fl,n,k) in enumerate(((7.6,6.2,2,5,.46),(6.2,8.2,3,4,.38),(5.4,4.4,1,3,.5))):
        p=Piece('brick_ruin'+str(i),422+i); f=r1(422+i,H,k)
        facade(p,W,H,fl,n,ruin=f)
        with p.at(-W/2,0,-1.6,math.pi/2): facade(p,3.2,H,fl,2,ruin=lambda x:f(-W/2)*(.55+.12*x))
        with p.at(W/2,0,-1.2,-math.pi/2): facade(p,2.4,H,fl,2,ruin=lambda x:f(W/2)*(.45-.12*x))
        for q in range(13): 
            with p.at(p.R.uniform(-W/2,W/2),0,p.R.uniform(-1.6,1.3),p.R.random()*3,p.R.normal(0,.3),p.R.normal(0,.3)): z=p.R.uniform(.2,.55); p.box(z*1.5,z*.7,z,bev=0,jit=.07,col=j(p.R,BR if q%3 else CO,.15),lay='brick' if q%3 else 'concrete',uv=.62)
        for q in range(3): x=p.R.uniform(-W/3,W/3); p.plank((x,.15,.6),(x+p.R.normal(0,1.2),1.6+p.R.random(),-1.4),.18,.16,col='#4a3634',bev=0)
        p.save(ao=1.6,grad=.06,tint=lambda q,n,c,H=H,f=f:c*(1-.42*smooth(.55,1.0,q[1]/max(1,f(q[0])))))
    for i in range(2):
        p=Piece('rubble'+str(i),428+i)
        with p.at(0,-.1,0): p.blob(1.7+.5*i,.62,1.2,10,4,noise=.3,y=.0,col='#8d7772',lay='soil',uv=.6)
        for q in range(18): 
            a=p.R.random()*6.28; r=1.9*p.R.random()**.6; y=.55*(1-(r/2.0)**2); z=p.R.uniform(.16,.5)
            with p.at(math.cos(a)*r,max(0,y),math.sin(a)*r*.7,p.R.random()*3,p.R.normal(0,.4),p.R.normal(0,.4)): p.box(z*1.5,z*.6,z*.9,bev=0,jit=.05,col=j(p.R,[BR,CO,CO3,BR2][q%4],.12),lay='brick' if q%2 else 'concrete',uv=.62)
        for q in range(2): a=p.R.random()*3; p.plank((-1.3*math.cos(a),.2,-1.0*math.sin(a)),(1.4*math.cos(a),1.1,1.0*math.sin(a)),.17,.13,col=W2,bev=0)
        p.save(ao=.9)
    p=Piece('church',431); 
    with p.at(0,0,0): storey(p,5.2,8.0,0,3.6,['window','door','window'],col='#b9a08c',lay='brick'); 
    for s in (1,-1): p.grid(6,3,lambda u,v,s=s:[s*3.1*v,3.6+2.6*(1-v),(2*u-1)*4.3*(-s)],thick=.1,uvk=(4,1.6),lay='tin',cf=lambda u,v:mix('#6f6a78','#85808e',.3+.4*math.sin(u*9)),ang=40)
    for z in (4.0,-4.0): p.add([[-2.55,3.6,z],[2.55,3.6,z],[0,5.9,z]],[[0,1,2] if z>0 else [2,1,0]],col='#b9a08c',lay='brick',uv=.6,closed=False,out=0)
    with p.at(0,0,3.4): p.box(2.0,6.6,2.0,col='#b39a86',lay='brick',uv=.6,bev=.03); p.box(2.3,.25,2.3,y=6.5,col=CO3,lay='concrete',bev=.03); p.lathe([[1.45,6.7,'#6f6a78'],[.0,9.6,'#85808e']],4,lay='tin',cap=(True,False),ang=20,tile=4); p.rod((0,9.4,0),(0,10.6,0),.05,n=5,col=IR); p.rod((-.32,10.2,0),(.32,10.2,0),.05,n=5,col=IR); p.pane(.9,1.3,1.01,4.6,'window','#5a5460'); p.pane(1.1,2.1,1.01,.0,'gate','#6d4c3c')
    p.save(ao=1.8,grad=.10)
def posts():
    p=Piece('telepole',441); p.tube([(0,-.4,0),(.02,3.5,0),(.04,7.6,0)],[.15,.13,.10],8,col='#85644c',lay='bark')
    for y,w in ((7.2,1.0),(6.6,.8)): 
        p.plank((-w,y,.12),(w,y,.12),.13,.11,col=W2)
        for x in (-w+.12,-w*.4,w*.4,w-.12): p.lathe([[.03,y+.06,'#dfe6e4'],[.055,y+.10,'#f2f6f2'],[.045,y+.20,'#dfe6e4'],[.0,y+.22,'#dfe6e4']],6) if 0 else None; q=p.at(x,y+.05,.12); q.__enter__(); p.lathe([[.035,0,'#c9d4d2'],[.06,.05,'#eef4f0'],[.05,.16,'#c9d4d2'],[.0,.18,'#c9d4d2']],6); q.__exit__()
    p.plank((-.35,5.9,.08),(.35,6.55,.08),.06,.05,up=(0,0,1),col=W2,bev=0); p.save(ao=.5,meta=dict(wire=[[-.88,7.44,.12],[-.4,7.44,.12],[.4,7.44,.12],[.88,7.44,.12]]))
    p=Piece('lamppost',442); p.lathe([[.18,0,IR],[.16,.3,IR],[.075,.4,IR],[.06,3.2,IR]],8,lay='metal'); p.rod((0,3.1,0),(.5,3.35,0),.03,n=5,col=IR); 
    with p.at(.5,2.92,0): p.lathe([[.07,0,'#ffe6ae'],[.15,.14,'#ffefc8'],[.17,.30,'#ffe6ae'],[.24,.34,IR],[.05,.46,IR]],9,glow=.5)
    p.save(ao=.3)
    p=Piece('barricade',443)       # 책상, 문짝, 손수레로 막은 자리
    with p.at(-.9,0,0,.15): p.box(1.5,.85,.7,col=W1,lay='wood',uv=1.,bev=.02)
    with p.at(.7,0,.1,-.2,.3): p.box(1.3,1.7,.09,col='#8f5f42',lay='gate',uv=.5,bev=.01)
    with p.at(.2,0,-.4,.4): p.box(1.2,.6,.6,col='#7d6a58',lay='wood',uv=1.,bev=.02)
    with p.at(-.7,.85,0,-.2): p.box(.9,.55,.5,col=W3,lay='wood',uv=1.,bev=.02)
    for k in range(5): 
        with p.at(1.4+p.R.normal(0,.25),.12+.24*(k//2),.35+p.R.normal(0,.2),p.R.normal(0,.3)): p.blob(.34,.15,.21,7,3,pw=.66,noise=.06,col=j(p.R,BAG,.13),lay='burlap',uv=1.3)
    p.rod((-1.9,.05,.5),(-.2,1.75,-.1),.05,n=6,col=W2,lay='bark'); p.save(ao=.7)
def build(): bridges(); shops(); bricks(); posts()
