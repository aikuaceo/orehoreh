# 궁궐 문 앞: 두 층 다섯 칸 대문, 돌기단, 궁담, 해치, 품계석 자리의 돌등, 뒤편 큰 전각. 앞은 +Z
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cmk import *
from k_house import giwa
T2=math.tau; RD,RD2='#a5402f','#7c3028'; GN,GN2='#4f8a74','#3a6b62'; SG,SG2,SG3='#b6aaa8','#93878e','#cdc3bd'
def brackets(p,W,D,y,h=.62,n=None):          # 창방·평방과 공포: 단청 띠 둘과 삐죽 나온 부재
    for s in (1,-1):
        with p.at(0,0,0,0 if s>0 else math.pi):
            p.plank((-W/2,y+.16,D/2),(W/2,y+.16,D/2),.26,.32,col='#ffffff',lay='dancheong',grain=None,uv=.55,bev=0); p.plank((-W/2-.1,y+.40,D/2),(W/2+.1,y+.40,D/2),.44,.16,col=GN,bev=0)
            m=n or round(W/1.15)
            for k in range(m+1):
                x=-W/2+k*W/m; p.plank((x,y+.62,D/2-.30),(x,y+.62,D/2+.42),.20,.20,col=GN,bev=0); p.plank((x,y+.84,D/2-.30),(x,y+.86,D/2+.70),.20,.18,col='#c97a44',bev=0); p.plank((x-.34,y+.74,D/2+.16),(x+.34,y+.74,D/2+.16),.16,.14,col=GN2,bev=0)
    for s in (1,-1):
        with p.at(0,0,0,s*math.pi/2):
            p.plank((-D/2,y+.16,W/2),(D/2,y+.16,W/2),.26,.32,col='#ffffff',lay='dancheong',grain=None,uv=.55,bev=0); p.plank((-D/2-.1,y+.40,W/2),(D/2+.1,y+.40,W/2),.44,.16,col=GN,bev=0)
            m=max(2,round(D/1.3))
            for k in range(m+1): x=-D/2+k*D/m; p.plank((x,y+.64,W/2-.3),(x,y+.66,W/2+.5),.20,.20,col=GN,bev=0); p.plank((x,y+.86,W/2-.3),(x,y+.88,W/2+.70),.20,.16,col='#c97a44',bev=0)
def gate():
    p=Piece('c_palace_gate',901); W,D=17.6,6.2; H=4.3; B=1.0
    with p.at(0,0,0): p.box(W+4.4,B+.6,D+4.0,bev=.06,y=-.6,col=SG,lay='stone',uv=.36); p.box(W+4.9,.24,D+4.5,y=B-.22,col=SG3,lay='stone',uv=.36,bev=.04)
    for k in range(4): p.plank((-6.4,B-.14-.26*k,D/2+2.3+.42*k),(6.4,B-.14-.26*k,D/2+2.3+.42*k),.50,.30,col=SG3 if k%2==0 else SG,lay='stone',grain=None,bev=.02)
    n=5; w=W/n
    for i in range(n+1):
        for z in (-D/2,0,D/2):
            x=-W/2+i*w
            with p.at(x,B,z): p.lathe([[.42,-.02,SG3],[.40,.12,SG3],[.27,.13,RD2],[.265,H*.5,RD],[.25,H+.2,RD]],10,lay='wood',cap=(False,False),tile=2)
    for i in range(n):         # 문짝(가운데 줄), 가운데 칸은 열려 있다
        x=-W/2+(i+.5)*w
        with p.at(x,B,0):
            p.plank((-w/2,.14,0),(w/2,.14,0),.30,.28,col=RD2,bev=0); p.box(w-.5,.9,.10,y=H-.9,col=RD2,lay='wood',uv=.6); [p.plank((q*(w-.6)/8,H-.85,.08),(q*(w-.6)/8,H-.02,.08),.06,.05,up=(0,0,1),col=GN,bev=0) for q in range(-3,4)]
            for s in (-1,1):
                op=i in(1,2,3)
                with p.at(s*(w/2-.28),0,0,s*(-1.25 if op else 0)): 
                    q=(w-.56)/2; p.plank((-s*q/2,.28,0),(-s*q/2,H-.95,0),q,.10,up=(0,0,1),col=RD,lay='gate',grain=None,bev=0)
                    for y in (1.0,1.9,2.8): p.plank((-s*.06,y,.07),(-s*(q-.05),y,.07),.07,.03,up=(0,0,1),col='#c9a24a',lay='metal',bev=0)
    brackets(p,W,D,B+H,n=15); giwa(p,W+4.6,D+4.4,B+H+1.05,2.3,gab=.42,up=.62,nu=16,nv=4,face='gate')
    # 위층
    y2=B+H+2.45; W2_,D2=W-3.4,D-2.2; h2=1.95
    p.box(W2_+.5,.22,D2+.5,y=y2-.2,col=RD2,lay='wood',uv=.6,bev=0)
    n2=11
    for s in (1,-1):
        with p.at(0,y2,0,0 if s>0 else math.pi):
            for i in range(n2+1): x=-W2_/2+i*W2_/n2; p.plank((x,0,D2/2),(x,h2+.1,D2/2),.24,.20,up=(0,0,1),col=RD,bev=0)
            for i in range(n2):
                with p.at(-W2_/2+(i+.5)*W2_/n2,0,D2/2-.04): p.pane(W2_/n2-.2,h2-.05,0,.0,'gate','#8f4a38')
        with p.at(0,y2,0,s*math.pi/2):
            for i in range(4): x=-D2/2+i*D2/3; p.plank((x,0,W2_/2),(x,h2+.1,W2_/2),.24,.20,up=(0,0,1),col=RD,bev=0)
            for i in range(3):
                with p.at(-D2/2+(i+.5)*D2/3,0,W2_/2-.04): p.pane(D2/3-.2,h2-.05,0,0,'gate','#8f4a38')
    brackets(p,W2_,D2,y2+h2,n=13); giwa(p,W2_+4.6,D2+4.4,y2+h2+1.05,2.9,gab=.44,up=.62,nu=16,nv=5,face='gate',ridge=.46)
    for s in (-1,1):        # 용마루 끝 장식(취두)
        with p.at(s*((W2_+4.6)/2-(D2+4.4)*.24+.1),y2+h2+3.95,0): p.box(.55,.95,.42,bev=.08,y=0,taper=(.55,.8),col='#5b6071',lay='giwa',uv=.8)
    with p.at(0,B+H+2.02,(D+4.4)/2-1.75,0,-.16): p.box(3.5,1.25,.14,bev=.03,y=0,col='#2f3a4a',lay='wood',uv=.5); p.box(3.8,.12,.2,y=-.08,col=RD,bev=0); p.box(3.8,.12,.2,y=1.22,col=RD,bev=0); letters(p,'돈화문',.86,0,.63,.09,col='#f0dca0',font='SongMyung',gap=.20)
    p.save(ao=2.0,rays=44,grad=.06)
def wall():
    p=Piece('c_palace_wall',911); L=8.
    p.box(L,.9,.95,y=-.35,bev=.05,col=SG2,lay='stone',uv=.40)
    for r in range(4): p.box(L,.52,.82-.03*r,y=.55+r*.52,bev=.03,col=mix(SG,SG3,.25*r),lay='stone',uv=.42)
    p.box(L,.16,1.02,y=2.62,col='#e6dcc8',lay='plaster',bev=0)
    for s in (1,-1): p.grid(8,2,lambda u,v,s=s:[(2*u-1)*L/2*s,3.18-.42*v**1.1,s*.78*v],thick=.10,uvk=(L*.8,.6),lay='giwa',cf=lambda u,v:mix(GI,GI2,.25+.35*v),ang=50)
    p.box(L,.20,.26,y=3.12,col='#4c5162',lay='giwa',uv=.8,bev=.03); p.save(ao=1.0,grad=.12)
    p=Piece('c_palace_wall_broken',912); L=8.
    p.box(L,.9,.95,y=-.35,bev=.05,col=SG2,lay='stone',uv=.40)
    for r in range(4): w=(L-1.2-r*1.5); x=-(L-w)/2; q=p.at(x,0,0); q.__enter__(); p.box(w,.52,.82-.03*r,y=.55+r*.52,bev=.03,col=mix(SG,SG3,.25*r),lay='stone',uv=.42); q.__exit__()
    with p.at(-L/2+1.4,0,0): 
        for s in (1,-1): p.grid(4,2,lambda u,v,s=s:[(2*u-1)*1.35*s,3.18-.42*v**1.1,s*.78*v],thick=.10,uvk=(2.2,.6),lay='giwa',cf=lambda u,v:mix(GI,GI2,.25+.35*v),ang=50)
        p.box(2.7,.16,1.02,y=2.62,col='#e6dcc8',lay='plaster',bev=0); p.box(2.7,.20,.26,y=3.12,col='#4c5162',lay='giwa',uv=.8,bev=.03)
    for k in range(13):
        s=p.R.uniform(.3,.62)
        with p.at(p.R.uniform(.2,L/2),-.05,p.R.uniform(.2,2.0),p.R.random()*3,p.R.normal(0,.3),p.R.normal(0,.3)): p.box(s*1.4,s*.8,s,bev=.03,col=j(p.R,SG if k%3 else GI2,.10),lay='stone' if k%3 else 'giwa',uv=.6)
    p.save(ao=1.0,grad=.12)
def beast():       # 해치: 앉아서 고개를 돌린 돌짐승
    p=Piece('c_haetae',921); C,C2,C3='#b4aaa6','#8f858c','#cfc6bf'
    p.box(2.0,.9,2.9,y=-.3,bev=.06,col=SG2,lay='stone',uv=.4); p.box(1.75,.5,2.6,y=.6,bev=.06,col=SG,lay='stone',uv=.4); p.box(1.95,.18,2.8,y=1.06,bev=.04,col=SG3,lay='stone',uv=.4)
    Y=1.24
    # 몸통: 엉덩이에서 가슴으로 솟는다
    p.tube([(0,Y+.45,-.95),(0,Y+.68,-.55),(0,Y+.95,0),(0,Y+1.18,.45),(0,Y+1.30,.72)],[.42,.60,.60,.56,.42],10,col=C,lay='rockh')
    for s in (-1,1):
        with p.at(s*.46,Y+.38,-.62): p.blob(.26,.42,.52,8,5,noise=.03,col=C,lay='rockh')
        with p.at(s*.48,Y+.12,-.22): p.blob(.20,.14,.44,7,4,col=C3,lay='rockh')
        p.tube([(s*.36,Y+1.05,.55),(s*.40,Y+.55,.78),(s*.38,Y+.10,.82)],[.24,.19,.17],8,col=C,lay='rockh')
        with p.at(s*.38,Y+.12,.96): p.blob(.21,.14,.28,7,4,col=C3,lay='rockh')
        for k in range(3): p.rod((s*.38+(-.1+.1*k),Y+.06,1.14),(s*.38+(-.1+.1*k),Y+.18,1.18),.045,.03,5,col=C2,lay='rockh')
    # 머리: 넓은 얼굴, 부릅뜬 눈, 코, 벌린 입, 갈기 소용돌이
    with p.at(0,Y+1.72,.82,.32,-.06):
        p.blob(.52,.46,.50,10,7,noise=.02,col=C,lay='rockh')
        with p.at(0,-.10,.36): p.blob(.34,.22,.26,8,5,col=C3,lay='rockh')
        with p.at(0,.06,.60): p.blob(.15,.10,.10,7,4,col=C3,lay='rockh')
        with p.at(0,-.26,.50): p.box(.46,.09,.16,bev=.02,col='#4a424c',lay='plain'); 
        for q in (-.16,-.06,.06,.16): p.rod((q,-.14,.62),(q,-.24,.62),.028,.012,4,col=C3,lay='plain')
        for s in (-1,1):
            with p.at(s*.23,.14,.43): p.blob(.12,.12,.09,8,5,col='#e4dcd2',lay='rockh')
            with p.at(s*.23,.14,.51): p.blob(.055,.055,.04,6,4,col='#3f3842',lay='plain')
            p.tube([(s*.10,.27,.46),(s*.26,.34,.42),(s*.42,.26,.32)],[.05,.07,.03],6,col=C2,lay='rockh')
            p.tube([(s*.42,.22,.02),(s*.62,.38,-.06),(s*.60,.18,-.10)],[.11,.09,.03],6,col=C2,lay='rockh')
        for k in range(11): a=-2.1+4.2*k/10; q=p.at(math.sin(a)*.50,math.cos(a)*.44,-.10,0,0,-a); q.__enter__(); p.blob(.14,.17,.15,6,4,col=mix(C2,C3,.3+.4*(k%2)),lay='rockh'); q.__exit__()
        p.rod((0,.42,.16),(0,.70,.06),.09,.03,7,col=C3,lay='rockh')
    for k in range(9): a=(k/8-.5)*2.6; q=p.at(math.sin(a)*.44,Y+1.34-.05*abs(k-4),.60-.30*abs(math.sin(a))); q.__enter__(); p.blob(.13,.15,.12,6,4,col=mix(C2,C3,.3+.4*(k%2)),lay='rockh'); q.__exit__()
    with p.at(0,Y+1.18,1.10): p.lathe([[.0,-.12,'#c9a24a'],[.13,-.06,'#c9a24a'],[.13,.06,'#c9a24a'],[.0,.12,'#c9a24a']],8,lay='metal')
    p.tube([(0,Y+.62,-1.15),(0,Y+1.10,-1.30),(.10,Y+1.40,-1.12),(.0,Y+1.36,-.92)],[.17,.20,.15,.05],7,col=C2,lay='rockh')
    p.save(ao=.9,rays=56,grad=.12)
def misc():
    p=Piece('c_stonelamp',931)      # 장명등
    p.lathe([[.62,-.1,SG2],[.60,.18,SG],[.46,.24,SG],[.24,.34,SG],[.20,1.15,SG],[.42,1.28,SG3],[.46,1.42,SG3]],8,lay='stone',ang=30); 
    for a in range(4): q=p.at(0,1.42,0,a*math.pi/2+math.pi/4); q.__enter__(); p.plank((0,0,.36),(0,.52,.36),.16,.14,up=(0,0,1),col=SG,lay='stone',bev=0); q.__exit__()
    p.lathe([[.22,1.44,'#ffcf7e'],[.24,1.70,'#ffe2a4'],[.18,1.92,'#ffcf7e']],8,lay='plain',glow=.75); p.lathe([[.72,1.92,GI],[.66,2.04,GI2],[.26,2.40,GI],[.14,2.46,SG3],[.16,2.62,SG3],[.0,2.74,SG3]],8,lay='stone',ang=30); p.save(ao=.7,grad=.12)
    p=Piece('c_woldae',932); W,D=20.,9.      # 문 앞 월대: 낮은 돌단과 가운데 계단
    p.box(W,1.1,D,y=-.6,bev=.05,col=SG,lay='stone',uv=.34); p.box(W+.3,.16,D+.3,y=.42,bev=.03,col=SG3,lay='stone',uv=.34)
    for x0,x1 in ((-2.6,2.6),): 
        for k in range(2): p.plank((x0,.34-.20*k,D/2+.36+.42*k),(x1,.34-.20*k,D/2+.36+.42*k),.46,.24,col=SG3,lay='stone',grain=None,bev=.02)
    p.save(ao=.9,grad=.10)
    p=Piece('c_hall',933); W,D=20.,9.; B=1.6; H=4.6        # 담 너머 큰 전각(지붕이 주인공)
    p.box(W+3,B,D+3,col=SG,lay='stone',uv=.36,bev=.05)
    for i in range(6):
        with p.at(-W/2+i*W/5,B,D/2): p.lathe([[.30,0,RD2],[.28,H,RD]],8,lay='wood',cap=(False,False))
    with p.at(0,B,D/2-.6): p.pane(W,H,0,0,'gate','#8a4636')
    p.plank((-W/2,B+H+.2,D/2),(W/2,B+H+.2,D/2),.4,.5,col='#ffffff',lay='dancheong',grain=None,uv=.55,bev=0); giwa(p,W+5,D+5,B+H+.6,2.2,gab=.36,up=.7,nu=14,nv=4,face='gate')
    with p.at(0,B+H+2.3,0): p.box(W-4.5,1.7,D-3,col=RD,lay='gate',uv=.4,bev=0)
    giwa(p,W,D+1.6,B+H+4.1,3.4,gab=.44,up=.7,nu=14,nv=5,face='gate',ridge=.5); p.save(ao=2.4,rays=32,grad=.05)
ALL=dict(gate=gate,wall=wall,beast=beast,misc=misc)
if __name__=='__main__': build('palace',[ALL[k] for k in (sys.argv[1:] or ALL)])
