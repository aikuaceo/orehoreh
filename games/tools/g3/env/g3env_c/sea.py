# 항구와 바닷가: 고깃배, 잔교, 덕장, 그물, 등대, 해벽, 상륙정, LST, 창고, 크레인, 기름 탱크, 증기선. 앞(이물)은 +Z
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cmk import *
SAIL,SAIL2='#c98f5a','#8f5f3f'
def boats():
    # 돛배: 기울어진 돛대에 접은 황톳빛 돛
    p=Piece('c_boat_sail',501); at,sec=hull(p,8.6,2.7,1.0,c='#9a6f4e',c2='#64442f'); 
    p.tube([(0,.3,.7),(.03,3.6,.35),(.06,7.0,-.10)],[.13,.115,.07],8,col='#a87d55',lay='wood')
    y=1.9; p.tube([(-.05,y,.1),(.1,y+.55,-3.7)],[.07,.05],6,col=W2,lay='bark')
    p.tube([(-.02+.05*math.sin(t*9),y+.30+.55*t+.06*math.sin(t*13),.05-3.6*t) for t in np.linspace(0,1,9)],[.12,.20,.24,.25,.25,.24,.22,.17,.10],8,noise=.12,col=SAIL,lay='canvas')
    for t in (.12,.32,.52,.72,.9): q=[0,y+.30+.55*t,.05-3.6*t]; p.tube([[.25*math.cos(a),q[1]+.25*math.sin(a),q[2]] for a in np.linspace(0,6.28,8)],.022,4,cap=False,col=ROPE,out=0)
    q=at(1,1); r=at(0,1); 
    for a,b in (((.05,6.6,-.05),(0,q[1],q[2])),((.05,6.6,-.05),(r[0]*.9,r[1],r[2])),((.05,6.6,-.05),(-r[0]*.9,r[1],r[2]))): p.rod(a,b,.014,n=3,col=ROPE,out=0)
    p.plank((.55,1.05,-3.2),(1.7,1.45,-6.4),.16,.07,col=W3); p.plank((1.7,1.45,-6.4),(2.05,1.35,-7.4),.30,.05,col=W3)      # 노
    with p.at(-.5,.5,1.9,.4): p.blob(.55,.28,.5,8,4,noise=.2,col='#6b6a4e',lay='burlap',uv=1.5)
    with p.at(.45,.5,2.6): p.lathe([[.26,0,'#b98d61'],[.32,.30,'#c9a272'],[.29,.30,'#8a6246']],9,lay='burlap')
    p.save(ao=1.3,grad=.14)
    # 통통배: 뒤쪽 조타실과 굴뚝, 뱃전 푸른 띠
    p=Piece('c_boat_motor',502); at,sec=hull(p,9.4,2.9,1.1,shb=.95,c='#a5785a',c2='#5f4230',band='#55708f',dk='#a98a66',beams=2)
    with p.at(0,.45,-2.2): 
        p.box(1.7,1.55,2.0,bev=.03,col='#d9d0bd',lay='wood',uv=.9); 
        for s in (-1,1): 
            with p.at(s*.86,0,0,s*math.pi/2): p.pane(1.3,.62,.02,.75,'window','#8fa4ad',uv=(1.3,.6))
        p.pane(1.3,.62,1.02,.75,'window','#8fa4ad',uv=(1.3,.6)); p.box(2.1,.12,2.5,y=1.55,bev=.03,col='#7d5a46',lay='wood'); p.box(1.74,.16,2.04,y=.55,bev=.01,col='#55708f',lay='wood')
        p.lathe([[.13,1.6,IR],[.12,2.5,IR],[.16,2.52,'#b8433c'],[.16,2.72,'#b8433c'],[.10,2.74,'#2a2230']],8,lay='metal')
    p.tube([(0,.3,1.0),(0,4.6,.8)],[.10,.06],7,col='#a87d55',lay='wood'); p.plank((-.9,3.6,.85),(.9,3.6,.85),.08,.08,col=W2); q=at(1,1); r=at(0,1)
    for a,b in (((0,4.5,.8),(0,q[1],q[2])),((0,4.5,.8),(.9,2.1,-1.4)),((0,4.5,.8),(-.9,2.1,-1.4))): p.rod(a,b,.014,n=3,col=ROPE,out=0)
    with p.at(.2,.5,2.3,.3): p.blob(.75,.34,.7,9,4,noise=.2,col='#7c6d4c',lay='burlap',uv=1.5)
    for k in range(5): 
        with p.at(-.5+k*.28,.86+.05*(k%2),2.5+.12*(k%3)): p.blob(.12,.10,.12,6,4,col='#d98a3c')
    for sg in (-1,1):
        for t in (.35,.6): 
            q=at(t,.62,sg)
            with p.at(q[0]+sg*.10,q[1],q[2]): p.lathe([[.10,-.22,'#3a3238'],[.19,-.16,'#4a4048'],[.19,.16,'#4a4048'],[.10,.22,'#3a3238']],7)
    p.save(ao=1.3,grad=.14)
    # 거룻배: 작은 노 젓는 배
    p=Piece('c_skiff',503); at,sec=hull(p,4.8,1.55,.62,shb=.38,shs=.2,rock=.16,rkb=.5,nu=8,nv=3,deck=.22,beams=3,c='#a87b55',c2='#6c4a35'); p.plank((.35,.72,-1.7),(1.0,1.0,-3.6),.12,.05,col=W3); p.plank((1.0,1.0,-3.6),(1.15,.98,-4.2),.22,.04,col=W3); p.save(ao=.8,grad=.14)
    # 나룻배: 넓고 납작한 배(한강). 짐과 사람을 싣는다
    p=Piece('c_ferry',504); at,sec=hull(p,10.5,3.4,.80,bow=.66,stern=.70,shb=.55,shs=.35,rock=.20,rkb=.8,rks=.5,nu=10,nv=3,deck=.30,beams=3,c='#94694a',c2='#5d4130'); p.plank((.9,1.0,-4.2),(2.2,1.5,-7.6),.16,.07,col=W3); p.plank((2.2,1.5,-7.6),(2.5,1.45,-8.6),.32,.05,col=W3); p.tube([(-.6,.3,3.9),(-.65,3.3,3.8)],.05,6,col=W2,lay='bark'); p.save(ao=.9,grad=.14)
    # 뒤집어 놓은 배
    p=Piece('c_boat_over',505); 
    with p.at(0,1.02,0,0,0,math.pi): hull(p,6.2,2.1,.85,shb=.35,shs=.2,rock=.2,nu=8,nv=4,beams=0,c='#8a6248',c2='#54392c')
    for z in (-1.6,1.6): 
        with p.at(0,0,z): p.box(2.4,.22,.25,bev=.02,col=W2,lay='wood')
    p.save(ao=.9,grad=.10)
    # 부서진 배: 늑골이 드러남
    p=Piece('c_boat_wreck',506); L=6.4
    for k in range(8):
        t=k/7; s=2*t-1; w=1.15*(1-.5*abs(s)**2.4); h=1.0+.5*s*s
        for sg in (-1,1): 
            if (k*3+sg)%7==0: continue
            p.tube([(0,.05+.2*s*s,s*L/2),(sg*w*.7,.12+.2*s*s,s*L/2),(sg*w,h*(.6+.4*p.R.random()),s*L/2)],[.08,.075,.05],5,col='#6a4a3a',lay='wood')
    p.tube([(0,.02,-L/2),(0,.02,0),(0,.3,L/2),(0,1.5,L/2+.5)],.10,6,col='#5b4034',lay='wood')
    for sg,v0 in ((-1,.18),(-1,.42),(1,.18)): p.grid(6,1,lambda u,v,sg=sg,v0=v0:[sg*(1.15*(1-.5*abs(2*u*.8-1)**2.4)*(.75+.25*(v0+v*.2)/.6)),v0+v*.22+.25*(2*u*.8-1)**2,(2*u*.8-1)*L/2],thick=.05,col=j(p.R,'#7d5a44',.1),lay='wood',uvk=(2,.25))
    p.save(ao=.9,grad=.10)
def pier():
    p=Piece('c_pier',511); L=4.; W=2.8     # 잔교 한 칸: 바닥 위가 y=0, 다리는 물속으로
    for k in range(11): z=-L/2+(k+.5)*L/11; p.plank((-W/2+p.R.normal(0,.05),p.R.normal(0,.012),z),(W/2+p.R.normal(0,.05),p.R.normal(0,.012),z),L/11*.93,.09,col=j(p.R,'#a98560',.18),bev=.012)
    for x in (-1.05,1.05): p.plank((x,-.16,-L/2),(x,-.16,L/2),.18,.22,col=W2)
    for s in (-1,1): 
        p.tube([(s*1.2,-3.6,-.9),(s*1.22,.55 if s>0 else .30,-.9)],[.15,.13],8,col='#6f5140',lay='bark'); p.tube([(s*1.2,-3.6,1.1),(s*1.2,-.1,1.1)],[.14,.13],8,col='#6f5140',lay='bark')
    p.plank((-1.2,-1.6,-.9),(1.2,-.4,-.9),.13,.10,up=(0,0,1),col=W2)
    p.save(ao=.9,ground=False,grad=.22)
    p=Piece('c_quaystone',512); L=6.      # 돌 방파제 한 칸: 윗면이 y=0, 폭 3.6
    for k in range(4):
        for i in range(3): 
            with p.at(-1.2+i*1.2+p.R.normal(0,.03),-.5,-L/2+(k+.5)*L/4+p.R.normal(0,.04),p.R.normal(0,.02)): p.box(1.14,.5+p.R.normal(0,.015),L/4*.96,bev=.06,col=j(p.R,'#a59aa2',.10),lay='rockh',uv=.45)
    for s in (-1,1): p.grid(6,3,lambda u,v,s=s:[s*(1.78+1.5*v+.12*math.sin(u*17+v*5)),-.15-3.2*v,(u-.5)*L*(-s)],col=ST,lay='stone',uvk=(2.0,1.4),closed=False,out=.7,cf=lambda u,v:mix(ST,'#5f5a68',v*.9))
    for z in (-2.,2.): p.tube([(1.45,-.1,z),(1.45,.55,z)],[.17,.15],8,col=IR,lay='metal')
    p.save(ao=.9,ground=False,grad=.12)
def gear():
    # 덕장: 오징어를 널었다
    p=Piece('c_rack',521); L=4.8
    for x in (-L/2,0,L/2):
        for s in (-1,1): p.tube([(x+p.R.normal(0,.03),0,s*.85),(x,2.25,-s*.10)],[.055,.045],6,col=j(p.R,W2,.1),lay='bark')
    for y,z in ((2.12,0),(1.45,.36),(1.45,-.36)): 
        p.tube([(-L/2-.35,y+.03,z),(0,y-.03,z),(L/2+.35,y+.02,z)],.04,6,col=W3,lay='bark'); n=13
        for k in range(n):
            x=-L/2+(k+.5)*L/n+p.R.normal(0,.03); q=.20+p.R.random()*.05; c=j(p.R,'#e3cdb8' if k%4 else '#cfa48e',.08); h=.46
            V=[[x-.02,y-.02,z+.02],[x+.02,y-.02,z+.02],[x+q*.55,y-.15,z+.03],[x+q*.42,y-.34,z+.02],[x+.05,y-h,z+.02],[x-.05,y-h,z+.02],[x-q*.42,y-.34,z+.02],[x-q*.55,y-.15,z+.03]]; p.add(V,[[7,6,5,4,3,2,1,0]],col=c,closed=False,out=0); p.add([[a,b,cc-.04] for a,b,cc in V],[[0,1,2,3,4,5,6,7]],col=mul(c,.86),closed=False,out=0)
    p.save(ao=.7,grad=.10)
    bits('c_rack',[((s*1.3,1.4,0),.2,lambda p:[p.rod((-1.1,.1*k,.1*k),(1.1,.08*k,0),.045,n=5,col=j(p.R,W2,.15),lay='bark') for k in range(2)]) for s in (-1,1)]+[((s*1.8,.9,0),.2,lambda p:p.rod((0,-.9,.2),(.05,.9,-.1),.05,n=5,col=j(p.R,W2,.15),lay='bark')) for s in (-1,0,1)]+[((s*1.2,1.7,.1),.12,lambda p:[p.add([[x-.1,.1,0],[x+.1,.1,0],[x+.03,-.3,.02],[x-.03,-.3,.02]],[[0,1,2,3],[3,2,1,0]],col=j(p.R,'#e3cdb8',.1),closed=False,out=0) for x in (-.3,0,.3)],1) for s in (-1,0,1)])
    # 장대에 널어 말리는 그물
    p=Piece('c_net',522); 
    for x in (-2.6,0,2.6): p.tube([(x,-.2,0),(x+.05,2.7+.1*math.sin(x),0)],[.075,.055],7,col=W2,lay='bark')
    f=lambda u,v:[(u-.5)*5.3,2.62-.35*math.sin(u*math.pi*2)**2-v*(1.85+.25*math.sin(u*7)),.05+.35*v+.10*math.sin(u*15+v*4)]
    N=17; M=6
    for i in range(N): p.tube([f(min(1,max(0,(i+q*.5*((-1)**i))/N)),q/M) for q in range(M+1)],.013,3,col='#8f7f5e',out=0,cap=False)
    for q in range(1,M+1): p.tube([f(i/14,q/M) for i in range(15)],.013 if q<M else .03,3,col='#8f7f5e' if q<M else '#6d5d44',out=0,cap=False)
    p.tube([f(i/14,0) for i in range(15)],.035,4,col=ROPE,out=0)
    for i in range(12): 
        with p.at(*f((i+.5)/12,0)): p.blob(.09,.075,.075,6,3,col=j(p.R,'#d98a3c' if i%3 else '#d9c9a8',.1))
    p.save(ao=.4)
    p=Piece('c_netpile',523)
    p.blob(1.05,.52,.8,10,5,noise=.22,y=.18,col='#7a6b4c',lay='burlap',uv=1.4); 
    with p.at(.7,.05,.5,.4): p.blob(.55,.30,.5,8,4,noise=.2,y=.1,col='#55665a',lay='burlap',uv=1.4)
    for k in range(9): a=p.R.random()*6.28; r=.5+p.R.random()*.4; q=p.at(math.cos(a)*r,.55-.35*r+.18,math.sin(a)*r*.8); q.__enter__(); p.blob(.13,.10,.11,6,3,col=j(p.R,'#d98a3c' if k%3 else '#d9c9a8',.12)); q.__exit__()
    p.tube([(-1.0,.08,.6),(-.4,.3,.9),(.3,.12,1.05),(1.0,.06,1.0),(1.6,.05,.6)],.03,4,col=ROPE,out=0); p.save(ao=.6)
    # 생선 상자 묶음
    p=Piece('c_fishbox',524)
    def fb(p,fish=True):
        p.box(.92,.24,.56,bev=.012,col=j(p.R,W3,.08),lay='wood',uv=2.,skip='t'); p.box(.86,.02,.50,y=.13,col='#6a6f82',lay='plain')
        if fish: 
            for k in range(7): 
                with p.at(-.33+k*.11,.17,p.R.normal(0,.03),p.R.normal(0,.12)): p.blob(.05,.045,.21,6,3,col=j(p.R,'#aebccb' if k%3 else '#8fa0b6',.1),lay='metal')
    with p.at(-.15,0,0,.1): fb(p,False)
    with p.at(-.10,.25,.03,-.05): fb(p)
    with p.at(.95,0,.15,.5): fb(p)
    p.save(ao=.6)
    bits('c_fishbox',[((s*.3,.25,0),.2,lambda p:[p.plank((-.45,q*.12,0),(.45,q*.12,.02),.11,.03,up=(0,0,1),col=j(p.R,W3,.15)) for q in range(2)]) for s in (-1,1,0)]+[((s*.3,.4,.1),.1,lambda p:[p.blob(.05,.045,.21,6,3,col='#aebccb',lay='metal')]) for s in (-2,-1,1,2)])
    # 문어 단지 줄
    p=Piece('c_pots',525)
    for k in range(7):
        with p.at(-1.2+k*.42+p.R.normal(0,.04),.16,p.R.normal(0,.1)+(.36 if k%2 else 0),p.R.random()*3,math.pi/2*(.85 if k%3 else 0)): p.lathe([[.11,-.16,'#6b4334'],[.18,-.05,'#86563f'],[.17,.10,'#7d4f3b'],[.12,.16,'#93654d'],[.09,.12,'#2c2026']],8,cap=(True,False))
    p.tube([(-1.5,.04,.5),(-.6,.05,.62),(.4,.04,.55),(1.6,.04,.7)],.022,4,col=ROPE,out=0); p.save(ao=.4)
    p=Piece('c_bollard',526); p.lathe([[.26,0,IR],[.24,.05,IR],[.15,.12,IR],[.14,.42,IR],[.22,.48,IR2],[.21,.56,IR2],[.05,.60,IR2]],9,lay='metal'); p.tube([(.17*math.cos(a),.22+.035*a/6.28,.17*math.sin(a)) for a in np.linspace(0,18.8,20)],.035,4,col=ROPE,out=0); p.save(ao=.4)
    p=Piece('c_anchor',527); p.rod((0,.15,0),(0,.62,-1.05),.055,n=6,col=IR,lay='rust'); p.rod((-.42,.58,-.98),(.42,.58,-.98),.04,n=5,col=IR,lay='rust'); p.tube([(-.62,.55,.05),(-.35,.16,.22),(0,.08,.26),(.35,.16,.22),(.62,.55,.05)],[.03,.06,.08,.06,.03],6,col=IR,lay='rust'); p.save(ao=.4)
    # 등대
    p=Piece('c_lighthouse',531); W_='#f1ece2'; 
    p.lathe([[2.1,-1.2,ST2],[2.0,.0,ST],[1.95,.35,'#b9afb4']],12,lay='stone',ang=30); p.lathe([[1.42,.35,W_],[1.28,1.6,W_],[1.06,4.6,W_],[.96,6.2,W_]],14,lay='plaster',cap=(False,False),tile=4,closed=False,out=1); p.lathe([[1.22,6.2,'#c9c2ba'],[1.42,6.32,'#c9c2ba'],[1.42,6.50,'#d9d2c8'],[.8,6.52,'#d9d2c8']],14,ang=30)
    for k in range(10): a=k/10*6.283; p.rod((1.34*math.cos(a),6.5,1.34*math.sin(a)),(1.34*math.cos(a),7.1,1.34*math.sin(a)),.025,n=4,col=IR)
    p.tube([(1.34*math.cos(a),7.1,1.34*math.sin(a)) for a in np.linspace(0,6.283,13)],.03,4,col=IR,cap=False)
    p.lathe([[.62,6.52,'#ffe6a8'],[.62,7.55,'#ffe6a8']],8,cap=(False,False),glow=.95,closed=False,out=0,ang=20); [p.rod((.66*math.cos(k/8*6.283+.39),6.5,.66*math.sin(k/8*6.283+.39)),(.66*math.cos(k/8*6.283+.39),7.6,.66*math.sin(k/8*6.283+.39)),.035,n=4,col='#7a2f2c') for k in range(8)]
    p.lathe([[.92,7.55,'#8f3430'],[.84,7.72,'#b8433c'],[.45,8.10,'#b8433c'],[.10,8.32,'#8f3430'],[.0,8.36,'#8f3430']],12); p.rod((0,8.3,0),(0,8.95,0),.03,n=4,col=IR)
    with p.at(0,.35,1.30,0,-.08): p.box(.95,1.75,.2,bev=.03,col='#c9c2ba',lay='plain'); p.pane(.7,1.55,.11,.02,'gate','#7d5a46')
    for y,r in ((2.9,1.19),(4.7,1.06)):
        with p.at(0,y,r-.02,0,-.07): p.pane(.42,.62,.04,0,'window','#5b6480',uv=(.5,.5)); p.box(.6,.10,.14,y=-.1,col='#c9c2ba')
    p.save(ao=1.6,grad=.10)
def docks():
    # 돌 해벽 한 칸(6 m): 윗면 y=0, 앞면이 +Z 로 내려간다
    def wall(p,L=6.,h=5.6,lad=False):
        p.grid(6,5,lambda u,v:[(u-.5)*L,-h*v,.10+.55*v+.05*math.sin(u*29+v*17)],col=ST,lay='stone',uvk=(2.0,1.9),closed=False,out=.6,cf=lambda u,v:mix('#a49aa0' if v<.5 else ST,'#4d5058',smooth(.45,.95,v)))
        for k in range(4):
            with p.at(-L/2+(k+.5)*L/4,-.42,-.42,0): p.box(L/4*.975,.48+p.R.normal(0,.01),1.15,bev=.05,col=j(p.R,'#b8adb1',.07),lay='rockh',uv=.5)
    p=Piece('c_seawall',541); wall(p); p.save(ao=1.0,ground=False,grad=.06)
    p=Piece('c_seawall_b',542); wall(p)       # 해벽 + 녹슨 쇠고리와 배 닿는 나무
    for x in (-1.9,1.9): p.tube([(x,-.15,.38),(x,-4.8,.72)],.15,7,col='#5b463c',lay='bark')
    p.tube([(.25*math.cos(a),-1.2+.25*math.sin(a),.42) for a in np.linspace(0,6.283,11)],.035,5,col=IR,lay='rust',cap=False); p.save(ao=1.0,ground=False,grad=.06)
    p=Piece('c_ladder',543)          # 갈고리 달린 상륙 사다리: 해벽에 걸친다. 위 끝이 y=0
    for x in (-.24,.24): p.plank((x,-5.2,1.35),(x,.55,.10),.09,.06,up=(0,0,1),col=W3,bev=0); p.tube([(x,.5,.12),(x,.72,-.10),(x,.55,-.42),(x,.30,-.46)],.03,5,col=IR,lay='metal')
    for k in range(17): t=(k+.5)/17; p.rod((-.24,-5.2+5.75*t,1.35-1.25*t),(.24,-5.2+5.75*t,1.35-1.25*t),.026,n=5,col=W3)
    p.save(ao=.3,ground=False)
    # 상륙정(LCVP): 앞문이 내려가는 네모난 배
    def lcvp(p,ramp=0.):
        G,G2='#7f8a92','#5d6771'; L=10.6; W=3.2; H=2.0
        for sg in (-1,1): p.grid(6,3,(lambda u,v,sg=sg:[sg*(W/2*(1 if 1 else 0)-.12*(1-v)),-.7+(H+.7)*v+.25*max(0,(1-u if sg>0 else u)-.7)*v,((1-u if sg>0 else u)-.5)*L]),thick=.14,uvk=(3.4,1.),lay='metal',cf=lambda u,v:mix(G2,G,.25+.3*v+.15*math.sin(u*11)),ang=40)
        p.box(W,.12,L*.98,y=.05,col='#5b5148',lay='wood',uv=.6); 
        with p.at(0,-.7,-L/2+.1): p.box(W-.2,2.7,.16,col=G,lay='metal',uv=.5)
        with p.at(0,.1,-L/2+1.35): p.box(W-.3,1.15,2.3,bev=.05,col=mul(G,.9),lay='metal',uv=.5); p.box(1.0,.9,.9,y=1.15,bev=.04,col=G,lay='metal',uv=.5); p.tube([(-.5+.24*math.cos(a),2.0+.24*math.sin(a),.6) for a in np.linspace(0,6.283,9)],.03,4,col=IR,cap=False)
        with p.at(0,-.05,L/2-.02,0,ramp): 
            p.box(W-.18,2.25,.14,bev=.02,col=mul(G,1.06),lay='metal',uv=.6); [p.plank((-W/2+.2,.25+q*.36,.09),(W/2-.2,.25+q*.36,.09),.06,.05,up=(0,0,1),col=G2,bev=0) for q in range(6)]
        for sg in (-1,1): p.rod((sg*(W/2),H+.02,-L/2+.2),(sg*(W/2),H+.25,L/2-.2),.05,n=5,col=G2); p.rod((sg*W/2,H-.1,-L/2+3.2),(sg*W/2,H+.95,-L/2+3.2),.035,n=5,col=IR); p.rod((sg*W/2,H+.75,-L/2+3.2),(sg*W/2+sg*.03,H+.8,-L/2+4.3),.05,.03,n=6,col=IR,lay='metal')
        for k in range(3):
            for sg in (-1,1): 
                with p.at(sg*(W/2+.12),.55,-L/2+2.0+k*2.7): p.lathe([[.10,-.24,'#3a3238'],[.20,-.17,'#4a4048'],[.20,.17,'#4a4048'],[.10,.24,'#3a3238']],7)
    p=Piece('c_lcvp',551); lcvp(p); p.save(ao=1.2,ground=False,grad=.12)
    p=Piece('c_lcvp_open',552); lcvp(p,1.75); p.save(ao=1.2,ground=False,grad=.12)
def ships():
    # LST: 앞문을 활짝 열고 널다리를 내린 큰 상륙함. 길이 44 m, 이물 +Z. y=0 이 물금
    p=Piece('c_lst',561); L=44.; W=9.4; G,G2,G3='#8a939c','#626c78','#a3abb2'; H=5.2
    def side(sg,u,v):
        t=1-u if sg>0 else u; s=2*t-1; k=1-.10*max(0,-s-.75)/.25-(.42*(max(0,s-.72)/.28)**1.7); y0=-1.6; h=H+.9*max(0,(s-.55)/.45)**1.6; return [sg*W/2*k*(.94+.06*v),y0+(h-y0)*v,s*L/2]
    for sg in (-1,1): p.grid(16,5,lambda u,v,sg=sg:side(sg,u,v),thick=.25,uvk=(11,2.4),lay='metal',cf=lambda u,v:mix(G2,G,.2+.6*v+.10*math.sin(u*37+v*9)) if v>.28 else mix('#6d4a44','#59434a',.5+.5*math.sin(u*23)),ang=35)
    p.grid(16,2,lambda u,v:[(2*v-1)*(side(1,1-u,1)[0]-.1),side(1,1-u,1)[1]-.75,(2*u-1)*L/2],col=G3,lay='metal',uvk=(11,2),closed=False,cf=lambda u,v:mix(G3,G2,.25+.2*math.sin(u*29)))
    with p.at(0,-1.6,-L/2): p.box(W*.9,H+1.6,.3,col=G,lay='metal',uv=.4)
    p.pane(W*.5,4.6,L/2-1.3,-.6,'plain','#241f2e'); 
    for sg in (-1,1):      # 열린 앞문
        with p.at(sg*2.75,-1.4,L/2-.2,sg*.95): p.box(.35,H+2.1,3.9,bev=.08,taper=(1,1.12),col=mul(G,1.05),lay='metal',uv=.4)
    with p.at(0,-.2,L/2-1.0,0,1.42): p.box(4.4,6.4,.22,bev=.03,col='#6a6b70',lay='metal',uv=.4); [p.plank((-2.1,.4+q*.62,.14),(2.1,.4+q*.62,.14),.10,.08,up=(0,0,1),col=G2,bev=0) for q in range(10)]
    # 고물 쪽 집과 다리
    with p.at(0,H-.75,-L/2+7.2): 
        p.box(7.6,2.6,9.6,bev=.06,col=G3,lay='metal',uv=.35); p.box(6.0,2.3,6.6,y=2.6,bev=.06,col=G,lay='metal',uv=.35); p.box(6.6,.18,7.3,y=4.9,col=G2,lay='metal')
        with p.at(0,5.0,.8): p.box(3.6,1.7,3.0,bev=.05,col=G3,lay='metal',uv=.35); p.box(4.2,.15,3.6,y=1.7,col=G2); p.pane(3.0,.55,1.52,.85,'plain','#39405a'); 
        for x in (-2.4,-1.2,0,1.2,2.4): 
            with p.at(x,1.2,4.82): p.pane(.42,.42,0,0,'plain','#39405a')
        for x in (-1.6,0,1.6): 
            with p.at(x,3.6,3.32): p.pane(.7,.5,0,0,'plain','#39405a')
        with p.at(0,4.9,-2.6): p.lathe([[.95,0,G2],[.88,2.4,G2],[.95,2.45,'#3a3642'],[.92,3.0,'#3a3642'],[.7,2.9,'#1e1a24']],10,lay='metal')
        p.tube([(0,6.6,1.2),(0,13.2,1.0)],[.16,.07],6,col=G2); p.plank((-2.0,10.4,1.1),(2.0,10.4,1.1),.12,.12,col=G2,bev=0); p.rod((0,13.,1.),(-2.0,10.4,1.1),.02,n=3,col=IR,out=0); p.rod((0,13.,1.),(2.0,10.4,1.1),.02,n=3,col=IR,out=0)
    for z,x in ((17.5,0),(14.5,-3.2),(14.5,3.2),(-20,0),(-13.5,-4.0),(-13.5,4.0)):       # 포좌
        y=H-.75+(.35 if z>16 else 0)+(2.6 if z<-13 and z>-15 else 0)
        with p.at(x,y,z): p.lathe([[1.15,0,G2],[1.25,1.1,G],[1.12,1.1,G2]],9,cap=(True,False),lay='metal'); p.rod((0,.9,0),(.25,2.0,1.7 if z>0 else -1.6),.07,.045,n=6,col=IR,lay='metal')
    for sg in (-1,1):       # 매단 작은 배
        with p.at(sg*(W/2-.4),H+.7,-L/2+15): 
            p.blob(.75,.55,2.6,8,5,pw=.8,col='#8f98a0',lay='metal',y=.3); [p.tube([(-sg*.3,-1.4,z),(-sg*.2,.9,z),(sg*.35,1.6,z)],.08,5,col=G2) for z in (-1.8,1.8)]
    for z in np.linspace(-4,12,5):
        with p.at(p.R.normal(0,1.2),H-.75,z,p.R.normal(0,.1)): p.box(p.R.uniform(1.6,2.8),p.R.uniform(.9,1.5),2.0,bev=.04,col=j(p.R,OL,.15),lay='canvas',uv=.4)
    p.rod((0,H+7.0,-L/2+9),(0,H+1.2,L/2-1),.03,n=3,col=IR,out=0); p.save(ao=2.4,ground=False,grad=.06)
    p=Piece('c_lst_name',562); 
    for sg in (-1,1):
        with p.at(sg*(W/2-.62),3.0,L/2-7.6,sg*(math.pi/2+.10*0)): letters(p,'문산호',1.25,z=.20 if 1 else 0,col='#f1ece2')
    p.save(ao=.01,ground=False,grad=0)
    # 먼바다의 증기선(검은 그림자)
    p=Piece('c_steamer',563); L=34.; C,C2='#4c4456','#6d6274'
    for sg in (-1,1): p.grid(10,2,lambda u,v,sg=sg:[sg*(2.6*(1-abs(2*(1-u if sg>0 else u)-1)**3.2*.85)),-1.2+(3.6+.9*(2*(1-u if sg>0 else u)-1)**2)*v,(2*(1-u if sg>0 else u)-1)*L/2],thick=.2,uvk=(6,1),lay='metal',cf=lambda u,v:mix(C,C2,v*.4))
    p.box(4.4,.2,L*.86,y=2.1,col=C2,lay='wood',uv=.4)
    with p.at(0,2.2,-1.5): p.box(4.0,2.2,7.0,col=C2,lay='metal',uv=.4,bev=.05); p.box(3.0,1.8,3.2,y=2.2,col=C2,lay='metal',uv=.4,bev=.05); p.lathe([[.8,2.2,C],[.75,6.6,C],[.6,6.6,'#1e1a24']],9)
    for z in (9,-10.5): p.tube([(0,2.,z),(0,10.,z)],[.18,.08],5,col=C); p.rod((0,3.2,z),(0,7.4,z+4.6),.07,n=4,col=C)
    p.save(ao=1.8,ground=False,grad=.05)
    # 군함 그림자
    p=Piece('c_warship',564); L=52.; C,C2='#7a8494','#99a2ae'
    for sg in (-1,1): p.grid(12,2,lambda u,v,sg=sg:[sg*(2.9*(1-abs(2*(1-u if sg>0 else u)-1)**2.8*.92)),-1.2+(3.4+1.5*max(0,2*(1-u if sg>0 else u)-1)**2)*v,(2*(1-u if sg>0 else u)-1)*L/2],thick=.2,uvk=(8,1),lay='metal',cf=lambda u,v:mix(C,C2,.2+v*.5))
    p.box(4.6,.2,L*.80,y=1.9,col=C2,lay='metal',uv=.3)
    with p.at(0,2.,3.): p.box(4.2,2.4,9.,col=C2,lay='metal',uv=.3,bev=.05); p.box(3.4,2.2,5.,y=2.4,col=C,lay='metal',uv=.3,bev=.05); p.box(2.6,1.6,3.,y=4.6,col=C2,lay='metal',uv=.3,bev=.05); p.tube([(0,6.,0),(0,14.,-.3)],[.25,.1],6,col=C); p.plank((-1.9,10.5,-.2),(1.9,10.5,-.2),.15,.15,col=C,bev=0)
    for z in (-5.,-9.5): q=p.at(0,2.,z); q.__enter__(); p.lathe([[1.1,0,C],[.95,4.4,C],[.98,4.5,'#3a3642'],[.9,5.0,'#3a3642'],[.7,5.,'#1e1a24']],9); q.__exit__()
    for z,d in ((13.,1),(17.5,1),(-14.5,-1),(-19.,-1)): 
        with p.at(0,2.+(1.5 if z==13. or z==-14.5 else 0),z): p.box(2.6,1.3,2.6,col=C2,lay='metal',uv=.3,bev=.12); [p.rod((x,.8,d*1.2),(x,1.4,d*4.4),.13,.10,n=6,col=C) for x in (-.5,.5)]
    p.save(ao=1.8,ground=False,grad=.05)
def yard():
    # 창고: 벽돌 아랫단, 큰 미닫이문 셋, 양철 지붕
    def ware(p,W=14.,D=8.5,H=4.6,R_=2.5,burnt=False,sign=None):
        c=BR if not burnt else '#7a4a3e'; n=3; w=W/n
        p.box(W+.5,.5,D+.5,y=-.25,col=ST,lay='stone',uv=.42,bev=.04)
        for s in (-1,1): 
            with p.at(s*(W/2-.12),.2,0): p.box(.24,H,D,col=c,lay='brick',uv=.55)
        with p.at(0,.2,-D/2+.12): p.box(W,H,.24,col=c,lay='brick',uv=.55)
        for i in range(n):
            x=-W/2+(i+.5)*w; q=w*.62
            with p.at(x,.2,D/2-.12):
                for s in (-1,1): 
                    with p.at(s*(q/2+(w-q)/4),0,0): p.box((w-q)/2,H,.24,col=j(p.R,c,.05),lay='brick',uv=.55,vary=0)
                p.box(q,H*.22,.24,y=H*.78,col=c,lay='brick',uv=.55)
                if burnt and i==1: p.pane(q,H*.78,-.3,0,'plain','#1f1a24')
                else: p.pane(q,H*.78,.04,0,'gate','#7f6a58' if i%2 else '#6d7a80',uv=(1.4,1)); p.plank((-q/2,H*.40,.10),(q/2,H*.40,.10),.12,.06,up=(0,0,1),col=W2,bev=0)
                p.plank((-q/2-.35,H*.80,.18),(q/2+.35,H*.80,.18),.14,.12,up=(0,0,1),col=IR,lay='metal',grain=None,bev=0)
            with p.at(-W/2+i*w,.2,D/2): p.box(.42,H,.34,col=mul(c,.92),lay='brick',uv=.55)
        with p.at(W/2,.2,D/2): p.box(.42,H,.34,col=mul(c,.92),lay='brick',uv=.55)
        for s in (-1,1):
            x=s*(W/2-.05); p.add([[x,H+.2,D/2],[x,H+.2,-D/2],[x,H+R_+.1,0]],[[0,1,2] if s>0 else [2,1,0]],col=c,lay='brick',uv=.55,closed=False,out=0)
        for s in (1,-1):
            f=lambda u,v,s=s:[(2*u-1)*(W/2+.45)*s,H+.25+R_*(1-v)-.12*math.sin(v*3.1),s*(D/2+.55)*v]
            if burnt and s>0:      # 앞 지붕은 군데군데 떨어져 나감
                for i in range(7):
                    if i in (2,3): continue
                    p.grid(1,2,lambda u,v,i=i:f((i+u)/7,v*(1 if i%3 else .6)),thick=.06,uvk=(W*.4/7,.9),lay='tin',cf=lambda u,v:mix('#7a5a50','#4a3f48',.4+.4*v))
                for i in range(8): p.plank(f(i/7*.98+.01,0),f(i/7*.98+.01,1),.16,.14,col='#3c2e30',bev=0)
            else: p.grid(9,2,f,thick=.08,uvk=(W*.4,.9),lay='tin',cf=lambda u,v:mix('#8a8f98' if not burnt else '#6a5a58','#7a5f58',.15+.5*abs(math.sin(u*13+1))*v),ang=40)
        p.box(W+1.,.14,.34,y=H+R_+.18,col='#6a6f7a',lay='metal')
        if sign:
            with p.at(0,H*.90+.2,D/2+.06): p.box(3.4,.86,.10,y=-.43,col='#e2d3ad',lay='wood',uv=1.,bev=.02); letters(p,sign,.56,z=.07,col='#33262c',w=3.0)
    p=Piece('c_warehouse',571); ware(p,sign='제삼 창고'); p.save(ao=2.2,grad=.08)
    p=Piece('c_warehouse_burnt',572); ware(p,burnt=True); 
    p.save(ao=2.2,grad=.05,tint=lambda q,n,c:c*(1-.45*float(smooth(2.2,5.2,q[1]))*(.6+.4*math.sin(q[0]*1.3))))
    # 부두 크레인
    p=Piece('c_crane',573); C='#7c7480'; C2='#645c6a'
    for sx in (-1,1):
        for sz in (-1,1): p.plank((sx*1.9,0,sz*1.9),(sx*1.2,4.2,sz*1.2),.30,.30,up=(1,0,0),col=C,lay='metal',grain=None,bev=.02)
    for y,w in ((.35,1.84),(4.2,1.2)):
        for s in (-1,1): p.plank((-w,y,s*w),(w,y,s*w),.26,.22,col=C2,lay='metal',grain=None); p.plank((s*w,y,-w),(s*w,y,w),.26,.22,col=C2,lay='metal',grain=None)
    for s in (-1,1): p.plank((-1.8,.5,s*1.8),(1.25,4.0,s*1.25),.14,.12,up=(0,0,1),col=C2,lay='metal',grain=None,bev=0); p.plank((s*1.8,.5,1.8),(s*1.25,4.,-1.25),.14,.12,up=(1,0,0),col=C2,lay='metal',grain=None,bev=0)
    p.lathe([[1.5,4.3,C2],[1.5,4.6,C]],12,lay='metal'); 
    with p.at(0,4.6,-.6): p.box(2.4,2.1,3.0,bev=.05,col='#a08a5c',lay='metal',uv=.5); p.box(2.7,.14,3.3,y=2.1,col=C2); p.pane(1.6,.8,1.52,.9,'window','#5b6480',uv=(1.,.6))
    lattice(p,(0,5.6,1.0),(0,13.6,8.2),.95,9,C,.13,.45,col2=C2); lattice(p,(0,6.7,-1.2),(0,10.4,-.9),.8,3,C,.12,.35,col2=C2); p.rod((0,10.4,-.9),(0,13.6,8.2),.035,n=4,col=IR,out=0); p.rod((0,10.4,-.9),(0,7.2,-2.4),.05,n=4,col=IR,out=0)
    p.rod((0,13.6,8.25),(0,7.2,8.35),.03,n=4,col=IR,out=0); 
    with p.at(0,6.9,8.35): p.blob(.22,.32,.16,7,4,col=IR,lay='metal'); p.tube([(0,-.3,0),(.18,-.5,0),(.05,-.75,0),(-.15,-.62,0)],.05,5,col=IR)
    p.save(ao=1.6,grad=.08)
    # 기름 탱크(위가 터져 그을림)
    p=Piece('c_oiltank',574); p.lathe([[4.6,0,'#a7a3a6'],[4.6,1.9,'#b2aeb0'],[4.66,1.95,'#8d8990'],[4.6,2.0,'#b2aeb0'],[4.6,3.9,'#a49fa4'],[4.66,3.95,'#8d8990'],[4.6,4.0,'#8f898f'],[4.5,5.6,'#5b525c'],[4.62,5.8,'#4a424c'],[3.6,5.7,'#2a2430'],[.0,5.2,'#1f1a24']],20,lay='rust',tile=10,ang=35); 
    for k in range(9): a=k*.7+p.R.random()*.4; p.grid(1,1,lambda u,v,a=a:[(4.55+.5*v)*math.cos(a+u*.32),5.7+v*(.5+.6*math.sin(k*2.)**2),(4.55+.5*v)*math.sin(a+u*.32)],thick=.06,col='#4a424c',lay='rust')
    for x in (-.25,.25): p.rod((x,0,4.75),(x,6.0,4.75),.035,n=4,col=IR)
    for k in range(13): p.rod((-.25,.4+k*.43,4.75),(.25,.4+k*.43,4.75),.025,n=4,col=IR,out=0)
    p.save(ao=1.8,grad=.05)
    # 방수포 덮은 짐 더미
    p=Piece('c_cargo',575); 
    for i,(x,y,z,w,h,d) in enumerate(((-.9,0,0,1.5,1.1,1.6),(.75,0,.1,1.6,1.2,1.5),(-.1,1.15,-.05,1.7,.9,1.4))):
        with p.at(x,y,z,p.R.normal(0,.05)): p.box(w,h,d,bev=.03,col=j(p.R,W1,.1),lay='wood',uv=1/h*.9)
    p.grid(8,5,lambda u,v:[(u-.5)*2.6*(1+.25*abs(2*v-1)),2.12-(abs(2*v-1)**2.2)*1.25-.16*abs(2*u-1)**3-.05*math.sin(u*17+v*9),(v-.5)*2.5*-1],thick=.05,col=OL,lay='canvas',uvk=(1.4,1.4),cf=lambda u,v:mix(OL3,OL2,.3+.4*abs(math.sin(u*9+v*5)))); [p.tube([(x,2.16-1.25*abs(2*v-1)**2.2,(v-.5)*2.52) for v in np.linspace(0,1,7)],.025,4,col=ROPE,out=0) for x in (-.7,.7)]; p.save(ao=1.0)
ALL=dict(boats=boats,pier=pier,gear=gear,docks=docks,ships=ships,yard=yard)
if __name__=='__main__':
    PK=dict(boats=[boats,pier,gear],port=[docks,ships,yard])      # 두 묶음: 나룻배·잔교·그물 / 항구와 큰 배
    for name in (sys.argv[1:] or PK): build(name,PK[name])
    for k,q in Piece.all.items():
        if '#' not in k: print(k,len(q.o['idx']),end='  ')
    print()
