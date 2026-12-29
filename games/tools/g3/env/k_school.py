# 학교: 긴 나무 교사, 교문, 종, 철봉, 책걸상, 쌀가마니 … 앞은 +Z
from mk import *
from k_camp import j, W1, W2, W3, DK, IR, IR2, ROPE, BAG
from k_house import giwa, base, GI, GI2, PL, ST, ST2, TM
from k_town import storey, tinroof
CO,CO3='#a79ea4','#beb4b6'
def school():
    p=Piece('school',501); W,D,y,h=21.0,6.2,.42,2.95; base(p,W,D,.42,.28)
    storey(p,W,D,y,h,['window','window','window','blank','window','window','window'],col='#7a5a47',lay='wood',tc='#efe6d6')
    p.plank((-W/2,y+h*.985,D/2+.06),(W/2,y+h*.985,D/2+.06),.26,.10,col='#e9dfcd',lay='plaster',grain=None,bev=0)
    for s in (-1,1): p.plank((s*(W/2-.02),y,D/2+.05),(s*(W/2-.02),y+h,D/2+.05),.22,.14,up=(0,0,1),col='#e9dfcd',grain=None,bev=0)
    giwa(p,W+1.6,D+1.7,y+h+.02,1.95,hip=False,nu=16,nv=4,up=.05)
    with p.at(0,0,D/2+1.1):       # 현관
        for s in (-1,1): p.plank((s*1.25,0,.9),(s*1.25,2.95,.9),.20,.20,up=(0,0,1),col='#efe6d6',bev=.02)
        p.box(3.3,.24,2.6,y=0,col=ST,lay='stone',uv=.42); p.pane(2.0,2.35,-1.02,.42,'gate','#7d5a46')
        for s in (1,-1): p.grid(3,4,lambda u,v,s=s:[s*1.9*v,2.95+1.05*(1-v),(-1.4+2.7*u)*s],thick=.09,uvk=(1.4,.9),lay='giwa',cf=lambda u,v:mix(GI,GI2,.4*u),ang=40)
        p.add([[-1.55,2.98,1.05],[1.55,2.98,1.05],[0,3.86,1.05]],[[0,1,2]],col=PL,lay='plaster',uv=.5,closed=False,out=0)
        with p.at(0,2.62,1.02): p.sign('학교',1.25,.42,col='#e6d1a0')
    p.save(ao=1.7,grad=.10,meta=dict(bell=[W/2+.55,3.1,D/2+.35]))
    p=Piece('schoolgate',502)
    for s in (-1,1):
        with p.at(s*3.5,0,0):
            p.box(.86,2.35,.86,bev=.03,col='#a8604a',lay='brick',uv=.62); p.box(1.08,.20,1.08,y=2.35,bev=.03,col=CO3,lay='concrete',uv=.5); p.box(.70,.22,.70,y=2.55,bev=.06,col=CO3,lay='concrete',uv=.5); p.lathe([[.20,2.77,CO3],[.24,2.92,CO3],[.16,3.10,CO3],[.0,3.16,CO3]],8,lay='plain')
    with p.at(-3.5,1.15,.46): p.box(.36,1.05,.06,col='#e2cfa2',lay='wood',uv=1.)
    with p.at(-3.5,1.62,.50): p.sign('학교',.34,.34,t=.02,col='#e2cfa2',edge=None) if 0 else None
    with p.at(3.05,0,.35,-1.15):       # 열린 쇠문 한 짝
        for k in range(9): p.rod((-.02-k*.29,.12,0),(-.02-k*.29,1.75+.12*math.sin(k/8*math.pi),0),.022,n=4,col=IR,lay='metal')
        p.plank((0,.25,0),(-2.36,.25,0),.07,.05,col=IR,lay='metal',grain=None,bev=0); p.plank((0,1.55,0),(-2.36,1.55,0),.07,.05,col=IR,lay='metal',grain=None,bev=0)
    p.save(ao=.7,grad=.10)
    p=Piece('bell',503); p.lathe([[.045,-.02,'#8f6a34'],[.10,-.08,'#b98a42'],[.15,-.14,'#c99c48'],[.17,-.34,'#c99c48'],[.21,-.48,'#b98a42'],[.27,-.56,'#d8ae5c'],[.255,-.585,'#7d5a2c'],[.0,-.42,'#4a3626']],12,lay='metal'); p.rod((0,-.3,0),(0,-.72,0),.018,n=5,col=IR); p.lathe([[.0,-.62,IR2],[.05,-.67,IR2],[.0,-.73,IR2]],7); p.rod((0,-.70,0),(.02,-1.55,.02),.014,n=4,col=ROPE); p.rod((0,.10,0),(0,-.06,0),.02,n=5,col=IR); p.save(ao=0,ground=False)
    p=Piece('belltree',504)       # 종을 매단 나무 틀
    for s in (-1,1): p.plank((s*.85,-.2,0),(s*.62,3.05,0),.17,.17,up=(0,0,1),col=W2,bev=.02); p.plank((s*.80,.02,-.55),(s*.70,1.3,0),.09,.09,up=(0,0,1),col=W2,bev=0)
    p.plank((-1.05,2.95,0),(1.05,2.95,0),.20,.18,col=W2,bev=.02)
    for s in (1,-1): p.grid(3,3,lambda u,v,s=s:[(2*u-1)*1.35*s,3.12+.55*(1-v)**1.2,s*.78*v],thick=.08,uvk=(1.2,.5),lay='giwa',cf=lambda u,v:mix(GI,GI2,.4*u),ang=40)
    p.save(ao=.6)
def things():
    p=Piece('chinbar',511)
    for k,h in enumerate((1.45,1.85,2.25)):
        x0,x1=-2.4+k*1.6,-.8+k*1.6; p.rod((x0,h,0),(x1,h,0),.028,n=6,col=IR2,lay='metal')
        for x in ((x0,x1) if k==2 else (x0,)): p.plank((x,-.2,0),(x,h+.08+(.2 if x>-2.3 else 0),0),.12,.12,up=(0,0,1),col=W1,bev=.01)
    p.save(ao=.4)
    def desk(p,c=W1): 
        p.box(1.05,.05,.42,y=.62,col=c,lay='wood',uv=1.2,bev=.01); p.box(.95,.14,.36,y=.48,col=mul(c,.85),lay='wood',uv=1.2)
        for x in (-.46,.46):
            for z in (-.16,.16): p.plank((x,0,z),(x,.62,z),.05,.05,up=(0,0,1),col=mul(c,.8),bev=0)
    def chair(p,c=W1): 
        p.box(.40,.04,.36,y=.36,col=c,lay='wood',uv=1.2); p.box(.38,.16,.03,y=.58,col=c,lay='wood') if 0 else None
        for x in (-.17,.17): p.plank((x,0,.15),(x,.36,.15),.04,.04,up=(0,0,1),col=mul(c,.8),bev=0); p.plank((x,0,-.15),(x,.78,-.18),.04,.04,up=(0,0,1),col=mul(c,.8),bev=0)
        p.plank((-.19,.70,-.175),(.19,.70,-.175),.14,.03,col=c,bev=0)
    p=Piece('desks',512)       # 책걸상으로 막은 자리
    for x,y,z,ry,rx,rz,f in ((-1.2,0,0,.1,0,0,desk),(0,0,.05,-.08,0,0,desk),(1.25,0,-.05,.14,0,0,desk),(-.65,.67,0,.05,0,0,desk),(.62,.67,.02,-.1,0,3.14,desk),(-1.75,0,.5,.7,0,0,chair),(1.9,.15,.45,-.6,0,1.45,chair),(.0,.68,.42,.3,1.4,0,chair)):
        with p.at(x,y+(.64 if rz>3 else 0),z,ry,rx,rz): f(p,j(p.R,W1,.12))
    p.save(ao=.6)
    p=Piece('desk',513); desk(p); 
    with p.at(0,0,-.52): chair(p)
    p.save(ao=.4)
    def sack(p,c): p.lathe([[.0,-.50,mul(c,.8)],[.20,-.50,c],[.255,-.40,c],[.27,-.12,mul(c,1.05)],[.27,.12,mul(c,1.05)],[.255,.40,c],[.20,.50,c],[.0,.50,mul(c,.8)]],9,lay='thatch',ang=70); [p.lathe([[.275,q-.02,ROPE],[.292,q,ROPE],[.275,q+.02,ROPE]],8) for q in (-.28,0,.28)]
    p=Piece('ricesacks',514)
    for r,(n,y) in enumerate(((4,.26),(3,.70),(2,1.14))):
        for k in range(n):
            with p.at((k-(n-1)/2)*.56,y,p.R.normal(0,.03),0,math.pi/2,p.R.normal(0,.05)): sack(p,j(p.R,'#c9ab6c',.12))
    p.save(ao=.7)
    p=Piece('ricesacks_low',515)
    for k in range(4):
        with p.at((k-1.5)*1.04,.26+0*k,p.R.normal(0,.04),math.pi/2+p.R.normal(0,.08),math.pi/2,0): sack(p,j(p.R,'#c9ab6c',.12))
    for k in range(3):
        with p.at((k-1.0)*1.04,.72,p.R.normal(0,.04),math.pi/2+p.R.normal(0,.08),math.pi/2,0): sack(p,j(p.R,'#c9ab6c',.12))
    p.save(ao=.6)
    p=Piece('podium',516); p.box(2.6,.62,1.9,bev=.02,col='#8c6c50',lay='wood',uv=.8); p.box(2.8,.08,2.1,y=.62,bev=.02,col='#b08a66',lay='wood',uv=.8)
    for k in range(3): 
        with p.at(-1.6-.0*k,0,-.3): p.box(.34*(3-k),.21*(k+1),.9,col='#a07d5b',lay='wood',uv=.8) if k==0 else None
    p.save(ao=.5)
    p=Piece('flagpole',517); p.box(.9,.34,.9,bev=.04,col=CO3,lay='concrete',uv=.6); p.rod((0,.3,0),(0,8.4,0),.06,.035,n=7,col='#efe9dc'); p.lathe([[.0,8.36,'#d8ae5c'],[.09,8.44,'#d8ae5c'],[.0,8.55,'#d8ae5c']],8); p.save(ao=.3)
    p=Piece('swing',518)
    for s in (-1,1):
        for z in (-.7,.7): p.rod((s*1.5,-.2,z),(s*1.35,3.0,0),.075,n=6,col=W2,lay='bark')
    p.rod((-1.7,2.95,0),(1.7,2.95,0),.075,n=6,col=W2,lay='bark')
    for x in (-.65,.65):
        for e in (-.22,.22): p.rod((x+e,2.95,0),(x+e,.52,.12),.014,n=3,col=ROPE)
        p.box(.52,.05,.24,y=.48,col=W1,lay='wood') if 0 else None; q=p.at(x,.48,.12); q.__enter__(); p.box(.54,.05,.24,col=W1,lay='wood'); q.__exit__()
    p.save(ao=.3)
    p=Piece('docboxes',519)       # 문서 상자
    for x,y,z,r,w in ((-.5,0,0,.1,.8),(.45,0,.08,-.15,.7),(-.1,.45,.02,.3,.7),(.9,0,-.55,.5,.6)):
        with p.at(x,y,z,r): p.box(w,.44,.5,bev=.02,col=j(p.R,'#a5794f',.1),lay='wood',uv=1.); p.box(w+.03,.06,.53,y=.40,col=W2,lay='wood'); p.box(w*.6,.02,.34,y=.47,col='#efe6d2',lay='plain') if y>0 else None
    p.save(ao=.5)
def build(): school(); things()
