# 마을(영지) 전용 조각: 물레방아, 대장간, 좌판, 수련장, 진료소, 학교, 역참, 망루, 이름비 … 앞은 +Z
from mk import *
from k_camp import j, W1, W2, W3, DK, ROPE, IR, IR2, CV, CV2, cloth_tent
from k_house import thatch, walls, base, giwa, maru, chimney, hang, TH, TH2, TH3, MUD, MUD2, PL, ST, ST2, TM, GI, GI2, PAPER
WH,IND,OCH,HEMP,ROSE='#f3efe4','#3f5f8c','#d3a24c','#d9c8a2','#b06a5e'; LEAF,LEAF2,INK='#6f9a44','#9cbc58','#2a2530'
V=lambda *a: np.array(a,float)
def post(p,x,z,h,r=.10,y=0,c=W2,n=6): p.rod((x,y-.15,z),(x,y+h,z),r,r*.88,n=n,col=c,lay='wood')
def ring(p,x,r,w,t,n,c):      # x 축 둘레의 나무 테
    for k in range(n): a,b=k/n*2*math.pi,(k+1)/n*2*math.pi; p.plank((x,math.sin(a)*r,math.cos(a)*r),(x,math.sin(b)*r,math.cos(b)*r),w,t,up=(0,math.sin((a+b)/2),math.cos((a+b)/2)),col=j(p.R,c,.10),bev=0)
def sack(p,c=TH3,k=1.): p.blob(.30*k,.25*k,.42*k,8,4,pw=.75,noise=.05,y=.25*k,col=c,lay='burlap',uv=1.2)
def basket(p,r=.26,h=.24,c='#b88d52',fill=None):
    p.lathe([[r*.72,0,mul(c,.8)],[r*.95,h*.6,c],[r,h,mul(c,1.12)],[r*.88,h*.96,mul(c,.7)]],9,cap=(False,False),lay='thatch',tile=2)
    if fill: 
        for k in range(6): a=k*1.05+p.R.random(); q=r*.52*(k>0); _ball(p,math.cos(a)*q,h+(.04 if k==0 else 0),math.sin(a)*q,.09,j(p.R,fill,.2))
def _ball(p,x,y,z,r,c):
    with p.at(x,y,z): p.lathe([[0,-r],[r*.86,-r*.5],[r*.92,r*.35],[0,r]],6,col=c,lay='plain',ang=70)
def onggi(p,r=.30,h=.62,c='#7a4a3a'):
    p.lathe([[r*.62,0,mul(c,.7)],[r,h*.42,c],[r*.96,h*.66,mul(c,1.12)],[r*.60,h*.92,c],[r*.70,h,mul(c,1.25)],[r*.5,h*.99,mul(c,.4)]],9,cap=(False,True),lay='plain',ang=70)
def lampbox(p,c='#ffe2a0',g=.55): 
    p.box(.30,.36,.30,col=c,glow=g,lay='lattice',uv=2.2); p.box(.40,.05,.40,y=.36,col=TM); p.box(.36,.04,.36,y=-.04,col=TM)
# ── 방앗간 ─────────────────────────────────────────────
def mill():
    p=Piece('wwheel',701)       # 물레바퀴: 원점 = 굴대 가운데, x 축으로 돈다
    for x in (-.46,.46):
        ring(p,x,1.72,.30,.07,14,W2)
        for k in range(8): a=k/8*2*math.pi; p.plank((x,math.sin(a)*.12,math.cos(a)*.12),(x,math.sin(a)*1.62,math.cos(a)*1.62),.13,.07,up=(1,0,0),col=j(p.R,W1,.12),bev=0)
    for k in range(14): 
        a=(k+.5)/14*2*math.pi; r0,r1=1.46,1.92; p.plank((0,math.sin(a)*r0,math.cos(a)*r0),(0,math.sin(a+.10)*r1,math.cos(a+.10)*r1),.98,.06,up=(0,-math.sin(a+1.57),-math.cos(a+1.57)),col=j(p.R,'#8a6848',.14),bev=0)
    p.rod((-1.05,0,0),(1.05,0,0),.13,n=7,col=DK,lay='wood'); p.save(ao=.5,ground=False)
    p=Piece('trough',702)       # 물길 나무 홈통: 뒤(-Z)에서 앞(0)으로 흐른다. 원점 = 물 떨어지는 끝 아래 땅
    y=3.75
    for x in (-.24,.24): p.plank((x,y+.14,-4.6),(x,y+.02,.1),.28,.05,up=(1,0,0),col=j(p.R,W2,.1),bev=0)
    p.plank((0,y+.02,-4.6),(0,y-.10,.1),.50,.05,col=W2,bev=0); p.plank((0,y+.13,-4.6),(0,y+.02,.12),.40,.02,col='#9fd0dc',lay='plain',grain=None,bev=0,out=0)
    for z in (-3.9,-1.5):
        for s in (-1,1): p.plank((s*.62,-.3,z),(s*.24,y+.16,z),.13,.11,col=j(p.R,W2,.1),bev=0)
        p.plank((-.5,y-.14,z),(.5,y-.14,z),.12,.10,col=W1,bev=0)
    p.save(ao=.7,ground=False)
    p=Piece('millhouse',703); base(p,5.0,3.6,.34,.35,-1.0); walls(p,5.0,3.6,2.0,.34,['kitchen','plank','plank'],side=('plank',),col=MUD); thatch(p,7.0,5.6,2.55,1.75,n=22); 
    with p.at(.95,2.0,1.92): p.sign('방앗간',1.5,.38)
    p.save(ao=2.0,grad=.10)
    p=Piece('millbig',704); base(p,6.4,4.0,.42,.4,1.6); walls(p,6.4,4.0,2.5,.42,['window','plank','kitchen','window'],side=('plank','window'),fill='plaster',col=PL,tc='#6a4334'); giwa(p,8.4,6.0,3.05,1.65,nu=10,nv=4)
    with p.at(-.8,2.62,2.12): p.sign('방앗간',1.7,.42)
    p.save(ao=2.2,grad=.10)
    p=Piece('flour',705)
    for x,z,y,r in ((-.62,0,0,.1),(.02,.06,0,-.1),(.66,-.02,0,.08),(-.30,0,.44,.05),(.36,.04,.44,-.1),(1.25,.35,0,.9)):
        with p.at(x,y,z,r): sack(p,j(p.R,'#e3cfa0',.08))
    with p.at(-1.25,0,.5): basket(p,.34,.16,fill='#efe2c0')
    p.save(ao=.6)
# ── 대장간 ─────────────────────────────────────────────
def smith():
    def shed(name,seed,W,D,H,tile):
        p=Piece(name,seed); base(p,W,D,.20,.25)
        for x in ((-W/2+.12),0,(W/2-.12)): post(p,x,D/2-.12,H,.11,.2)
        for x in (-W/2+.12,W/2-.12): post(p,x,-D/2+.12,H,.11,.2)
        with p.at(0,.2,-D/2+.10): p.box(W-.3,H,.14,col=MUD2,lay='mud',uv=.45)
        for s in (-1,1):
            with p.at(s*(W/2-.10),.2,-D*.12,math.pi/2): p.box(D*.68,H*.55,.12,col=MUD,lay='mud',uv=.45)
        for z in (-D/2+.12,D/2-.12): p.plank((-W/2,H+.24,z),(W/2,H+.24,z),.16,.16,col=TM,bev=0)
        with p.at(-W*.24,.2,-D*.18):      # 화덕
            p.box(1.5,.82,1.15,bev=.05,col='#8f7f86',lay='stone',uv=.6); p.box(.92,.10,.66,y=.80,col='#ff7a22',glow=.95,lay='plain',out=0)
            with p.at(0,1.62,-.10): p.box(1.35,.75,.95,taper=(.42,.5),bev=.03,col='#9c8a88',lay='stone',uv=.6)
            with p.at(0,2.35,-.12): p.box(.52,H+.6,.50,bev=.03,col='#8d7b7c',lay='brick',uv=.8); p.box(.66,.14,.64,y=H+.55,bev=.02,col='#b0a2a0',lay='stone',uv=.6)
            for s in (-1,1): p.rod((s*.62,.8,.42),(s*.52,1.66,.30),.05,n=5,col=IR,lay='metal')
            p.plank((.85,.45,.1),(1.75,.60,.25),.55,.26,col='#7a4c38',lay='canvas',grain=None,bev=.03); p.rod((1.7,.6,.25),(2.15,.95,.3),.03,n=4,col=W1)      # 풀무
        for k,x in enumerate(np.linspace(W*.06,W*.40,5)):      # 벽에 건 연장
            y=H-.25-.1*(k%2); p.rod((x,y+.2,-D/2+.22),(x+.02,y-.72,-D/2+.24),.022,n=4,col=W1); p.plank((x-.10,y-.76,-D/2+.24),(x+.13,y-.72-.05*(k%3),-D/2+.24),.10,.03,up=(0,0,1),col=IR2,lay='metal',grain=None,bev=0)
        if tile: giwa(p,W+1.7,D+1.8,H+.45,1.35,nu=9,nv=4)
        else: thatch(p,W+1.4,D+1.5,H+.42,1.45,n=20)
        with p.at(W*.16,H-.02,D/2+.02): p.sign('대장간',1.45,.38)
        p.save(ao=1.8,grad=.10)
    shed('smithy',711,4.8,3.4,2.15,False); shed('smithy_big',712,6.4,3.8,2.45,True)
    p=Piece('forge0',713)       # 한데 화덕
    p.box(1.25,.62,.95,bev=.06,col='#8f7f86',lay='stone',uv=.6); p.box(.76,.08,.52,y=.60,col='#ff7a22',glow=.95,lay='plain',out=0)
    with p.at(0,.60,-.38): p.box(1.2,.62,.24,bev=.05,col='#7d6e76',lay='stone',uv=.6)
    p.plank((.70,.36,.05),(1.45,.48,.12),.46,.22,col='#7a4c38',lay='canvas',grain=None,bev=.03); p.save(ao=.6)
    p=Piece('anvil',714); p.lathe([[.33,0,'#7a5a44'],[.30,.5,'#8d6a50'],[.28,.52,'#c39a6c']],9,lay='bark'); 
    with p.at(0,.52,0): p.box(.22,.16,.20,taper=(.7,.8),col=IR,lay='metal'); p.box(.62,.17,.22,y=.16,bev=.02,col='#8b8894',lay='metal'); p.rod((.30,.25,0),(.56,.27,0),.085,.02,n=6,col='#8b8894',lay='metal')
    p.rod((-.12,.88,.02),(.10,1.0,.32),.02,n=4,col=W1); p.plank((-.20,.90,-.05),(-.06,.90,.09),.11,.11,col=IR2,lay='metal',grain=None,bev=0)
    with p.at(.95,0,.25): p.lathe([[.34,0,W2],[.38,.44,W1],[.34,.43,DK],[.0,.38,'#5f93a8']],10,cap=(False,False),lay='wood'); p.lathe([[.375,.10,IR],[.39,.15,IR]],10,cap=(False,False),lay='metal')
    p.save(ao=.6)
    p=Piece('irons',715)       # 고철 더미: 철길 토막, 깨진 솥, 바퀴
    for k in range(5): a=.15*k-.3; p.plank((-1.1+.1*k,.10+.09*k,-.25+.10*k),(.95-.05*k,.12+.10*k,a),.13,.12,col=j(p.R,'#7d6a62',.15),lay='rust',grain=None,bev=0)
    with p.at(.5,.12,.62,.3,-.25): p.lathe([[.10,0,IR],[.36,.12,IR2],[.44,.36,IR],[.39,.35,DK]],9,cap=(True,False),lay='metal')
    with p.at(-.62,.42,.5,.4,-1.2): p.lathe([[.40,-.05,IR],[.46,0,IR2],[.40,.05,IR],[.30,.05,IR],[.30,-.05,IR]],12,cap=(False,False),lay='metal'); [p.rod((0,0,0),(math.cos(a)*.34,0,math.sin(a)*.34),.03,n=4,col=IR) for a in (0,1.57,3.14,4.71)]
    p.save(ao=.6)
    p=Piece('toolrack',716)
    for x in (-1.0,1.0): p.plank((x,-.15,0),(x,1.55,0),.11,.11,up=(0,0,1),col=W2,bev=0); p.plank((x,.05,.32),(x,.8,0),.08,.07,col=W2,bev=0)
    for y in (.55,1.42): p.plank((-1.12,y,.02),(1.12,y,.02),.09,.07,up=(0,0,1),col=W1,bev=0)
    for k in range(6): x=-.82+k*.33; p.rod((x,.10,.10),(x+.03,1.5,.07),.022,n=4,col=W3); p.plank((x-.08,1.50-.02*(k%2),.08),(x+(.24 if k%2 else .14),1.56-.10*(k%2),.10),.11,.03,up=(0,0,1),col='#a9a6b2',lay='metal',grain=None,bev=0)
    p.save(ao=.5)
# ── 장터 ─────────────────────────────────────────────
def market():
    def stall(name,seed,c1,c2,goods):
        p=Piece(name,seed); W,D=2.7,1.7
        for x in (-W/2,W/2): post(p,x,D/2,1.95,.055,c=W1,n=5); post(p,x,-D/2,2.45,.055,c=W1,n=5)
        n=6
        for k in range(n):
            u0,u1=k/n,(k+1)/n; c=c1 if k%2 else c2; p.grid(1,3,lambda u,v,u0=u0,u1=u1:[(u0+(u1-u0)*u-.5)*(W+.5),2.52-.62*v-.10*math.sin(v*math.pi),(-D/2-.15)+(D+.85)*v],thick=.03,col=c,lay='canvas',uvk=(.3,.9))
            p.add([[(u0-.5)*(W+.5),1.90,D/2+.70],[(u1-.5)*(W+.5),1.90,D/2+.70],[(u1-.5)*(W+.5),1.70,D/2+.72],[((u0+u1)/2-.5)*(W+.5),1.60,D/2+.72],[(u0-.5)*(W+.5),1.70,D/2+.72]],[[4,3,2,1,0]],col=mul(c,.94),lay='canvas',closed=False)
        p.box(W-.1,.10,1.05,y=.72,col=W1,lay='wood',uv=.7); 
        for x in (-W/2+.15,0,W/2-.15): p.plank((x,0,.38),(x,.72,.38),.09,.09,up=(0,0,1),col=W2,bev=0)
        p.add([[-W/2+.05,.74,.53],[W/2-.05,.74,.53],[W/2-.05,.22,.55],[-W/2+.05,.22,.55]],[[3,2,1,0]],col=mix(c1,HEMP,.5),lay='canvas',uv=.6,closed=False)
        goods(p); p.save(ao=.9,grad=.10)
    def veg(p):
        for x,z,c in ((-1.0,.22,'#c8412e'),(-.42,.25,'#e09a35'),(.16,.20,LEAF),(.74,.25,'#e8e0c8'),(-.72,-.25,LEAF2),(.45,-.25,'#8c5a86')):
            with p.at(x,.82,z): basket(p,.25,.17,fill=c)
        with p.at(-1.0,0,1.15): basket(p,.34,.30,fill=LEAF)
        with p.at(.95,0,1.12): onggi(p,.30,.55)
    def pots(p):
        for x,z,r,h in ((-1.0,.2,.20,.42),(-.52,.24,.17,.30),(-.75,-.22,.23,.5),(-.05,.2,.21,.38),(.42,-.15,.24,.46),(.62,.25,.15,.26),(1.02,.15,.20,.44)):
            with p.at(x,.82,z): onggi(p,r,h,j(p.R,'#7a4a3a',.2))
        for x,r,h in ((-1.05,.36,.70),(-.35,.30,.52),(.85,.40,.82)):
            with p.at(x,0,1.18): onggi(p,r,h)
    def cloth(p):
        for k,c in enumerate((WH,IND,ROSE,OCH,'#6f8f6a','#e3b9b0','#8b7bb0')): x=-1.08+k*.36; p.rod((x,.94,-.35),(x,.94,.42),.135,n=8,col=c,lay='canvas'); p.rod((x+.18,1.16,-.3),(x+.18,1.16,.36),.125,n=8,col=mix(c,WH,.35),lay='canvas') if k%2 else None
        for k in range(5): x=-.95+k*.48; p.plank((x,1.86,.98),(x,1.40,1.0),.20,.05,up=(0,0,1),col=j(p.R,'#cda868',.15),lay='thatch',grain=None,bev=0)       # 짚신
        with p.at(1.0,0,1.15): p.box(.6,.42,.5,bev=.04,col='#a97d52',lay='wood',uv=.8)
    stall('stall_a',721,HEMP,'#c9b184',veg); stall('stall_b',722,IND,WH,pots); stall('stall_c',723,OCH,WH,cloth)
    p=Piece('goodsmat',724); p.box(2.7,.045,1.7,col='#cfae70',lay='thatch',uv=.8)
    for x,z,c in ((-1.0,.40,'#c8412e'),(-.38,.42,LEAF),(-1.0,-.35,'#e8dcc0'),(.95,-.42,'#e09a35')):
        with p.at(x,.04,z): basket(p,.27,.18,fill=c)
    for x,z,r,h in ((.25,-.35,.24,.46),(.62,-.2,.18,.32)):
        with p.at(x,.04,z): onggi(p,r,h)
    for k in range(4): 
        with p.at(.25+k*.28,.06,.42,.1): p.box(.11,.06,.26,bev=.02,col='#d8b878',lay='thatch') 
    p.save(ao=.5)
    p=Piece('chorong',725)       # 청사초롱 줄: 폭 6m
    for s in (-1,1): p.rod((s*3.0,-.2,0),(s*3.0,3.15,0),.07,.055,n=6,col=W2,lay='wood')
    f=lambda x:3.05-.42*(1-(x/3)**2); L=[(x,f(x),0) for x in np.linspace(-3,3,11)]; p.tube(L,.016,n=3,col=INK,lay='plain')
    for x in (-2.3,-1.15,0,1.15,2.3):
        with p.at(x,f(x)-.54,0): p.lathe([[.10,0,'#6a4334'],[.17,.04,'#4a74b4'],[.18,.22,'#5a86c4']],8,lay='plain',glow=.30,cap=(False,False)); p.lathe([[.18,.22,'#d9584a'],[.17,.40,'#e0665a'],[.10,.44,'#6a4334']],8,lay='plain',glow=.34,cap=(False,False)); p.rod((0,.44,0),(0,.55,0),.012,n=3,col=INK)
    p.save(ao=.3,ground=False)
    p=Piece('soupshop',726); base(p,5.4,3.4,.32,.4,-1.2); walls(p,5.4,3.4,2.1,.32,['kitchen','door','window'],fill='mud',col=MUD); thatch(p,7.2,5.2,2.6,1.6,n=22); maru(p,.0,2.6,1.75,2.5,.60)
    with p.at(-1.4,2.02,1.82): p.sign('국밥',1.0,.40)
    with p.at(-2.2,.0,2.6): p.lathe([[.42,0,'#8f7f86'],[.46,.42,'#9c8a88'],[.36,.44,'#6f6068']],9,cap=(False,True),lay='stone'); p.lathe([[.30,.44,IR],[.38,.58,IR2],[.30,.62,'#5a5560'],[.05,.72,IR]],10,cap=(False,True),lay='metal')
    p.save(ao=2.0,grad=.10)
# ── 수련장 ─────────────────────────────────────────────
def dojo():
    p=Piece('strawman',731); p.rod((0,-.3,0),(0,1.95,0),.075,n=6,col=W2,lay='wood'); p.rod((-.68,1.32,0),(.68,1.32,0),.055,n=6,col=W2,lay='wood')
    with p.at(0,.62,0): p.lathe([[.20,0,TH2],[.27,.30,TH],[.29,.62,TH3],[.20,.86,TH]],9,lay='thatch',ang=70)
    with p.at(0,1.62,0): p.lathe([[.10,0,TH2],[.19,.12,TH],[.18,.30,TH3],[.06,.42,TH2]],8,lay='thatch',ang=70)
    for y in (.80,1.10,1.42,1.70): p.lathe([[.285 if y<1.45 else .20,y-.03,ROPE],[.305 if y<1.45 else .215,y,ROPE],[.285 if y<1.45 else .20,y+.03,ROPE]],9,cap=(False,False),lay='plain')
    for s in (-1,1): p.rod((s*.40,1.32,0),(s*.72,1.30,0),.085,.10,n=7,col=TH,lay='thatch')
    p.save(ao=.5)
    p=Piece('weaponrack',732)
    for x in (-1.15,1.15): p.plank((x,-.15,0),(x,1.35,0),.12,.12,up=(0,0,1),col=TM,bev=0); p.plank((x,.03,.40),(x,.7,0),.09,.08,col=TM,bev=0)
    for y in (.50,1.22): p.plank((-1.28,y,.02),(1.28,y,.02),.10,.08,up=(0,0,1),col=TM,bev=0)
    for k in range(4): x=-.95+k*.36; p.rod((x,.04,.13),(x+.03,2.25,.06),.024,n=5,col='#a3784c',lay='wood'); p.plank((x+.03,2.22,.06),(x+.035,2.62,.055),.085,.025,up=(0,0,1),col='#c9c8d6',lay='metal',grain=None,bev=0); p.rod((x+.03,2.16,.06),(x+.03,2.23,.06),.045,n=5,col='#b0484a')
    for k in range(3): x=.52+k*.24; p.rod((x,.12,.12),(x+.01,1.32,.07),.032,.022,n=5,col='#c39a62',lay='wood')
    p.save(ao=.5)
    p=Piece('drum',733)
    for s in (-1,1): p.plank((s*.62,-.1,-.32),(s*.50,1.15,0),.09,.09,col=TM,bev=0); p.plank((s*.62,-.1,.32),(s*.50,1.15,0),.09,.09,col=TM,bev=0)
    p.plank((-.60,.32,0),(.60,.32,0),.08,.08,col=TM,bev=0)
    with p.at(0,1.12,-.36,0,math.pi/2): p.lathe([[.44,0,'#e9dcc0'],[.50,.05,'#7d4a38'],[.55,.36,'#96503e'],[.50,.67,'#7d4a38'],[.44,.72,'#f2e8d2']],14,lay='plain')
    p.save(ao=.6)
    q=Piece('poles7',734)
    for k in range(7):
        x,z=(0,0) if k==0 else (math.cos(k*1.047)*1.25,math.sin(k*1.047)*1.05); h=.55+.20*((k*3)%4)
        with q.at(x,0,z): q.lathe([[.17,-.2,W2],[.155,h,W2],[.14,h+.01,'#c79f70']],8,lay='bark')
    q.save(ao=.5)
    p=Piece('hall',735); W,D,y,H=7.4,4.4,.62,2.35; base(p,W,D,y,.55)      # 수련장 큰채: 앞이 트인 마루
    for k in range(3): 
        with p.at(0,k*.21-.02,D/2+.55+.72-k*.28): p.box(2.0,.21,.34,bev=.03,col='#a89ca4',lay='rockh',uv=.5)
    p.box(W-.2,.10,D-.2,y=y,col='#b08258',lay='wood',uv=.6)
    for x in np.linspace(-W/2+.15,W/2-.15,5): 
        for z in (D/2-.15,-D/2+.15): p.rod((x,y,z),(x,y+H,z),.13,n=8,col='#7a3f34',lay='wood')
    with p.at(0,y,-D/2+.16): p.box(W-.3,H,.10,col=PL,lay='plaster',uv=.5)
    for x in (-2.35,0,2.35): p.pane(1.35,1.5,-D/2+.25,y+.35,'lattice',PAPER,uv=(2,1))
    for s in (-1,1):
        with p.at(s*(W/2-.15),y,-D*.12,math.pi/2): p.box(D*.70,H,.10,col=PL,lay='plaster',uv=.5)
    for z in (D/2-.15,-D/2+.15): p.plank((-W/2,y+H+.10,z),(W/2,y+H+.10,z),.20,.24,col='#7a3f34',bev=0)
    p.add([[-W/2,y+H-.02,D/2-.03],[W/2,y+H-.02,D/2-.03],[W/2,y+H+.21,D/2-.03],[-W/2,y+H+.21,D/2-.03]],[[0,1,2,3]],col='#b9b0a8',lay='dancheong',uvs=[np.array([[0,.95],[7,.95],[7,.05],[0,.05]])],closed=False,out=0)
    giwa(p,W+2.3,D+2.2,y+H+.22,1.85,nu=11,nv=4)
    with p.at(0,y+H-.32,D/2+.02): p.sign('수련장',1.9,.50,col='#e0c58c')
    p.save(ao=2.4,grad=.10)
# ── 진료소 ─────────────────────────────────────────────
def ui(p,s,z=0.,c=INK):       # 먹으로 쓴 '의' (한 변 s, 가운데가 원점)
    n=12; R=s*.17; cx,cy=-.10*s,.16*s; pts=[[cx+math.cos(a)*R,cy+math.sin(a)*R*.95,z] for a in np.linspace(0,2*math.pi,n+1)]; p.ribbon(pts,s*.085,up=(0,0,1),col=c)
    p.ribbon([[-.36*s,-.16*s,z],[-.1*s,-.13*s,z],[.16*s,-.15*s,z]],s*.10,up=(0,0,1),col=c); p.ribbon([[.30*s,.42*s,z],[.31*s,0,z],[.29*s,-.44*s,z]],s*.105,up=(0,0,1),col=c)
def clinic():
    p=Piece('uibanner',741); p.rod((-.72,-.2,0),(-.72,3.55,0),.055,n=6,col=W2,lay='wood'); p.rod((-.85,3.35,0),(.72,3.35,0),.035,n=5,col=W2,lay='wood')
    p.grid(4,5,lambda u,v:[-.62+1.25*u,3.30-1.62*v,.05*math.sin(u*4+v*3)*v],thick=.03,col=WH,lay='canvas',uvk=(.5,.6))
    for z in (.085,-.085):
        with p.at(0,2.52,0,0 if z>0 else math.pi): ui(p,1.12,abs(z))
    p.save(ao=.4,ground=False)
    p=Piece('medtent',742); cloth_tent(p,5.0,2.75,3.9,'#f6f2e8','#cdc6bc',wall=1.15,seedph=3); 
    p.save(ao=1.5,grad=.10)
    p=Piece('herbrack',743)
    for x in (-1.1,1.1): p.plank((x,-.15,.35),(x,1.75,-.25),.08,.08,col=W2,bev=0); p.plank((x,-.15,-.55),(x,1.75,-.25),.08,.08,col=W2,bev=0)
    for r,(y,z) in enumerate(((.42,.16),(.88,.02),(1.34,-.12))): 
        p.plank((-1.2,y,z),(1.2,y,z),.50,.04,up=(0,1,.35),col=W1,bev=0)
        for k in range(3):
            with p.at(-.78+k*.78,y+.04,z,0,.33): p.lathe([[.30,0,'#c6a066'],[.35,.07,'#d9b87c'],[.31,.06,'#a8854e']],10,cap=(True,False),lay='thatch'); p.lathe([[.31,.035,j(p.R,('#8c9a4c','#c98f3c','#a65440','#6f8b45','#d7c086')[(r*3+k)%5],.15)],[.0,.10,j(p.R,('#9cae58','#d9a24c','#b8604a','#7f9b50','#e2cf98')[(r*3+k)%5],.1)]],9,cap=(False,False),lay='leaf')
    p.save(ao=.6)
    p=Piece('cot',744)
    for x in (-.85,.85):
        for z in (-.36,.36): p.plank((x,0,z),(x,.42,z),.08,.08,up=(0,0,1),col=W2,bev=0)
    p.box(1.95,.10,.88,y=.40,col=W1,lay='wood',uv=.8); p.box(1.85,.13,.82,y=.50,bev=.05,col='#f4f1ea',lay='canvas',uv=.7); 
    with p.at(-.68,.62,0): p.box(.38,.12,.56,bev=.05,col='#fffdf6',lay='canvas')
    with p.at(.34,.60,0): p.box(1.05,.07,.88,bev=.03,col='#9cb0a0',lay='canvas',uv=.7)
    p.save(ao=.5)
    p=Piece('clinichouse',745); W,D=7.0,3.8; base(p,W,D,.46,.5,.0); walls(p,W,D,2.35,.46,['window','door2','door2','window'],side=('window','mud'),fill='plaster',col='#f1ebdd',tc='#7d5a44'); maru(p,-1.8,1.8,1.95,2.6,.92); giwa(p,W+2.2,D+2.1,2.95,1.6,nu=11,nv=4)
    with p.at(0,2.62,2.02): p.sign('진료소',1.7,.44,col='#efe6cf')
    p.save(ao=2.3,grad=.10)
# ── 학교 ─────────────────────────────────────────────
def school():
    p=Piece('blackboard',751)
    for x in (-.82,.82): p.plank((x,-.1,.30),(x*.92,1.95,-.05),.09,.07,col=W2,bev=0); p.plank((x,-.1,-.62),(x*.92,1.85,-.10),.07,.07,col=W2,bev=0)
    with p.at(0,.78,.14,0,-.17): 
        p.box(2.05,1.16,.07,col=W1,lay='wood',uv=.8); p.pane(1.90,1.02,.045,.07,'plain','#33483f')
        c='#e9ecdf'; z=.056; w=.045
        for pts in ([(-.78,.88),(-.50,.88),(-.52,.60)],[(-.28,.90),(-.28,.60),(.0,.60)],[(.50,.88),(.22,.88),(.22,.60),(.50,.60)],[(-.72,.36),(-.1,.38)],[(-.72,.22),(.3,.24)]): p.ribbon([[x,y,z] for x,y in pts],w,up=(0,0,1),col=c)
        q=[[.62+math.cos(a)*.13,.78+math.sin(a)*.13,z] for a in np.linspace(0,2*math.pi,9)]; p.ribbon(q,w,up=(0,0,1),col=c)
    p.save(ao=.5)
    p=Piece('classmats',752)
    for r in range(2):
        for k in range(3):
            with p.at(-1.35+k*1.35,0,-.65+r*1.35,p.R.normal(0,.08)):
                p.box(1.1,.04,.80,col=j(p.R,'#cfae70',.08),lay='thatch',uv=.9); 
                with p.at(.26,.04,-.12,.3): p.box(.30,.13,.22,bev=.03,col=(IND,ROSE,OCH,'#6f8f6a','#8b7bb0','#c9b184')[r*3+k],lay='canvas')
                with p.at(-.20,.045,-.14,-.1): p.box(.32,.025,.24,col=WH)
    p.save(ao=.4)
    p=Piece('schoolhouse',753); W,D,y,H=9.6,4.4,.40,2.45; base(p,W,D,y,.35,.0); walls(p,W,D,H,y,['window','window','door2','window','window'],side=('window','plank'),fill='plaster',col='#e9dfc6',tc='#6a4a38')
    p.box(W+.06,.80,D+.06,y=y-.02,col='#8a6248',lay='wood',uv=.55); giwa(p,W+1.7,D+1.8,y+H+.12,1.55,hip=False,nu=12,nv=4,up=.12)
    with p.at(0,2.62+y*.5,D/2+.12): p.sign('학교',1.35,.50,col='#efe0b4')
    with p.at(0,y+H+1.35,0): p.box(1.0,.95,1.0,bev=.03,col='#e9dfc6',lay='plaster'); p.pane(.52,.52,.52,.2,'plain','#3a3038'); p.lathe([[.82,.95,GI2],[.0,1.65,GI]],4,lay='giwa',cap=(True,False),ang=20); p.rod((0,1.6,0),(0,2.0,0),.03,n=4,col=IR)
    p.save(ao=2.2,grad=.10)
# ── 역참 ─────────────────────────────────────────────
def station():
    p=Piece('posthut',761); base(p,3.8,2.9,.28,.3,1.0); walls(p,3.8,2.9,2.05,.28,['window','door'],side=('plank',),fill='mud',col=MUD); thatch(p,5.4,4.5,2.42,1.4,n=20)
    with p.at(-.95,2.02,1.56): p.sign('역참',1.05,.40)
    p.save(ao=1.8,grad=.10)
    p=Piece('stationhouse',762); W,D,y,H=7.6,4.0,.40,2.45; base(p,W,D,y,.4,-1.9); walls(p,W,D,H,y,['door2','window','plank','plank'],side=('window','plank'),fill='plaster',col=PL,tc='#6a4334'); giwa(p,W+1.9,D+2.0,y+H+.12,1.55,nu=10,nv=4)
    with p.at(-1.9,2.66,D/2+.12): p.sign('역참',1.35,.46,col='#e6d1a0')
    with p.at(2.0,0,D/2+.85):       # 짐 내리는 자리
        p.box(3.4,.55,1.5,bev=.03,col=W1,lay='wood',uv=.6)
        for x in (-1.55,1.55): p.rod((x,0,.62),(x,2.55,.62),.075,n=6,col=TM,lay='wood')
        p.grid(4,2,lambda u,v:[(u-.5)*3.9,2.95-.42*v,-.85+1.95*v],thick=.06,col='#a98f63',lay='canvas',uvk=(1.2,.6))
        for x,z,yy,c in ((-1.0,-.2,.55,'#a97d52'),(-.3,-.3,.55,'#8d6a48'),(-.68,-.25,1.0,'#b98d5c'),(.9,-.2,.55,HEMP)):
            with p.at(x,yy,z,.1): p.box(.62,.45,.5,bev=.03,col=c,lay='wood' if c!=HEMP else 'canvas',uv=.8)
    p.save(ao=2.2,grad=.10)
    p=Piece('bicycle',763); r=.34; B='#3c4a5c'      # 짐자전거: 앞은 +X
    for x in (-.56,.56):
        with p.at(x,r,0,0,math.pi/2): 
            n=14; A=np.arange(n)/n*2*np.pi; V_=np.concatenate([np.stack([np.cos(A)*q,np.full(n,h),np.sin(A)*q],1) for q,h in ((r,-.02),(r,.02),(r*.88,.02),(r*.88,-.02))]); F=[]
            for i in range(n):
                k=(i+1)%n
                for a,b in ((0,1),(1,2),(2,3),(3,0)): F.append([a*n+i,a*n+k,b*n+k,b*n+i])
            p.add(V_,F,col=INK,ang=50)
            for a in range(6): p.rod((0,0,0),(math.cos(a*1.047)*r*.9,0,math.sin(a*1.047)*r*.9),.007,n=3,col='#b9b6c2',out=0)
    for a,b in (((-.56,r,0),(-.10,r,0)),((-.56,r,0),(-.18,.78,0)),((-.10,r,0),(-.20,.88,0)),((-.10,r,0),(.38,.80,0)),((-.18,.76,0),(.40,.82,0)),((.56,r,0),(.38,.98,0))): p.rod(a,b,.022,n=5,col=B,lay='metal')
    p.rod((.34,.98,-.27),(.34,.98,.27),.018,n=5,col=IR2)
    with p.at(-.21,.90,0): p.box(.28,.07,.17,bev=.02,col='#5a3d30')
    with p.at(-.66,.72,0): p.box(.56,.03,.34,col=IR); p.box(.46,.30,.36,y=.03,bev=.04,col='#c9b184',lay='canvas'); p.box(.48,.03,.38,y=.16,col=ROPE)
    p.rod((-.30,.05,.12),(-.25,.35,.05),.016,n=4,col=IR); p.save(ao=.4)
    p=Piece('parcels',764)
    for x,z,y,w,h,d,c,l in ((-.7,0,0,.8,.52,.6,'#a97d52','wood'),(.15,.05,0,.7,.45,.6,HEMP,'canvas'),(.85,-.05,0,.55,.6,.55,'#8d6a48','wood'),(-.45,0,.52,.62,.40,.5,'#d8c49a','canvas'),(.30,.02,.45,.5,.36,.45,'#b98d5c','wood'),(.9,.62,0,.5,.32,.4,IND,'canvas'),(-1.0,.62,0,.45,.35,.45,ROSE,'canvas')):
        with p.at(x,y,z,p.R.normal(0,.12)): p.box(w,h,d,bev=.03,col=c,lay=l,uv=.8); p.box(w+.02,.04,.06,y=h*.98,col=ROPE); p.box(.06,.04,d+.02,y=h*.98,col=ROPE)
    p.save(ao=.6)
# ── 망루 ─────────────────────────────────────────────
def tower():
    def frame(p,h,w0,w1,c=W2,r=.12):
        for sx in (-1,1):
            for sz in (-1,1): p.rod((sx*w0,-.2,sz*w0),(sx*w1,h,sz*w1),r,r*.85,n=6,col=j(p.R,c,.1),lay='wood')
        L=lambda y:w0+(w1-w0)*y/h; m=max(1,round(h/2.3))
        for q in range(m):
            a,b=h*q/m+.25,h*(q+1)/m-.12
            for s in (-1,1): 
                for (x0,x1) in ((-1,1),(1,-1)): 
                    p.plank((x0*L(a),a,s*L(a)),(x1*L(b),b,s*L(b)),.09,.06,up=(0,0,1),col=W1,bev=0); p.plank((s*L(a),a,x0*L(a)),(s*L(b),b,x1*L(b)),.09,.06,up=(1,0,0),col=W1,bev=0)
    def deck(p,h,w,rail=.85):
        p.box(w*2,.14,w*2,y=h,col=W1,lay='wood',uv=.7)
        for s in (-1,1):
            for y in (h+rail*.55,h+rail): p.plank((-w,y,s*w),(w,y,s*w),.08,.06,up=(0,0,1),col=W2,bev=0); p.plank((s*w,y,-w),(s*w,y,w),.08,.06,up=(1,0,0),col=W2,bev=0)
            for x in (-w,0,w): p.plank((x,h,s*w),(x,h+rail,s*w),.08,.08,up=(0,0,1),col=W2,bev=0)
            p.plank((s*w,h,0),(s*w,h+rail,0),.08,.08,up=(0,0,1),col=W2,bev=0)
    def ladder(p,h,z,x=0,lean=.8):
        for s in (-1,1): p.rod((x+s*.24,-.1,z+lean),(x+s*.24,h+.5,z),.045,n=5,col=W3,lay='wood')
        n=round(h/.38); 
        for k in range(n): t=(k+.6)/n*h/(h+.5); p.rod((x-.24,(h+.6)*t-.1,z+lean*(1-t)),(x+.24,(h+.6)*t-.1,z+lean*(1-t)),.028,n=4,col=W3)
    p=Piece('lookout',771); frame(p,2.5,.95,.85); deck(p,2.5,1.0,.75); 
    for sx in (-1,1):
        for sz in (-1,1): p.rod((sx*.88,2.5,sz*.88),(sx*.86,4.15,sz*.86),.055,n=5,col=W2,lay='wood')
    thatch(p,2.9,2.7,4.15,.85,n=14,nr=3,rope=False); ladder(p,2.55,1.05); p.save(ao=1.2,grad=.14)
    p=Piece('mangru',772); frame(p,4.6,1.45,1.12,r=.15); deck(p,4.6,1.32,.9)
    for sx in (-1,1):
        for sz in (-1,1): p.rod((sx*1.16,4.6,sz*1.16),(sx*1.14,6.6,sz*1.14),.075,n=6,col=W2,lay='wood')
    thatch(p,3.9,3.7,6.6,1.25,n=18,nr=3,rope=True); ladder(p,4.7,1.38,-.55,1.1); p.save(ao=1.6,grad=.16)
    p=Piece('mangru_big',773)      # 돌 받침 위의 기와 망루
    p.box(4.4,2.3,4.4,bev=.06,y=-.2,taper=(.88,.88),col='#a59aa0',lay='stone',uv=.42); p.box(4.15,.26,4.15,y=2.1,bev=.04,col='#b8adb2',lay='rockh',uv=.5); p.pane(1.1,1.65,2.17,0,'plain','#3a2c30')
    for x in (-.62,.62): p.plank((x,0,2.18),(x,1.75,2.10),.22,.16,up=(0,0,1),col='#c1b6ba',lay='rockh',grain=None,bev=.02)
    p.plank((-.85,1.80,2.13),(.85,1.80,2.13),.26,.18,up=(0,0,1),col='#c1b6ba',lay='rockh',grain=None,bev=.02)
    for y0,h,w in ((2.36,2.45,1.62),(4.95,1.85,1.28)):
        for sx in (-1,1):
            for sz in (-1,1): p.rod((sx*w,y0,sz*w),(sx*w,y0+h,sz*w),.12,n=7,col='#7a3f34',lay='wood')
        for s in (-1,1): p.plank((-w,y0+h-.05,s*w),(w,y0+h-.05,s*w),.16,.20,col='#7a3f34',bev=0); p.plank((s*w,y0+h-.05,-w),(s*w,y0+h-.05,w),.16,.20,col='#7a3f34',bev=0)
        for s in (-1,1):
            for yy in (.42,.80): p.plank((-w,y0+yy,s*w),(w,y0+yy,s*w),.08,.06,up=(0,0,1),col='#8a4a3c',bev=0); p.plank((s*w,y0+yy,-w),(s*w,y0+yy,w),.08,.06,up=(1,0,0),col='#8a4a3c',bev=0)
    p.box(3.5,.12,3.5,y=2.34,col=W1,lay='wood',uv=.7); p.box(2.9,.12,2.9,y=4.90,col=W1,lay='wood',uv=.7)
    giwa(p,4.9,4.9,4.55,.62,nu=8,nv=3,ridge=.06); giwa(p,4.4,4.2,6.85,1.35,nu=8,nv=4)
    with p.at(0,3.05,0): p.lathe([[.32,0,'#b98a42'],[.27,.18,'#c99c48'],[.22,.55,'#b98a42'],[.08,.68,'#8f6a34']],10,cap=(False,True),lay='metal'); p.rod((0,.68,0),(0,1.5,0),.03,n=4,col=ROPE)
    p.save(ao=2.2,grad=.10)
    p=Piece('flagcloth',774)      # 흰 무명 바탕에 쪽빛 줄 깃발(세로)
    p.rod((0,-.2,0),(0,4.6,0),.06,.045,n=6,col=W2,lay='wood'); p.rod((0,4.35,0),(.95,4.35,0),.028,n=4,col=W2)
    p.grid(3,7,lambda u,v:[.06+.84*u,4.30-2.3*v,.10*math.sin(v*5+u*2)*v],thick=.02,cf=lambda u,v:hexc(IND) if .12<v<.24 or .76<v<.88 else hexc(WH),lay='canvas',uvk=(.4,1.),flex=.5); p.save(ao=.4,ground=False)
# ── 이름비 ─────────────────────────────────────────────
def stones():
    def rock(p,w,h,d,seed,c='#a09aa4',n=26):
        R=np.random.default_rng(seed); P=[]
        for k in range(n): a=R.random()*6.283; y=R.random()**.8; r=(1-.32*y**2.2); P.append([math.cos(a)*w/2*r*(.86+.14*R.random()),y*h,math.sin(a)*d/2*r*(.86+.14*R.random())])
        for k in range(8): a=k/8*6.283; P.append([math.cos(a)*w/2,-.2,math.sin(a)*d/2])
        p.hull(P,bev=.05,col=c,lay='rockv',uv=.5)
    p=Piece('rawstone',781); rock(p,1.25,1.75,.62,5); 
    for x,z,r in ((-.8,.35,.28),(.72,.42,.24),(.95,-.1,.2),(-.55,-.4,.25)):
        with p.at(x,0,z,r*9): p.hull([[math.cos(a)*r*q,y*r*.8,math.sin(a)*r*q*.8] for a in np.linspace(0,5.4,6) for y,q in ((-.3,1),(.5,.9),(1,.4))],bev=.02,col='#948c98',lay='rockh')
    p.save(ao=.7,grad=.14)
    p=Piece('stonebase',782); p.box(3.6,.28,3.0,y=-.08,bev=.05,col='#a89fa8',lay='rockh',uv=.5); p.box(2.6,.26,2.1,y=.20,bev=.05,col='#b4abb2',lay='rockh',uv=.5); p.box(1.7,.24,1.25,y=.46,bev=.04,col='#beb6bb',lay='rockh',uv=.5); p.save(ao=.7)
    p=Piece('namestele',783)       # 다듬었지만 글이 없는 돌
    p.box(1.05,1.95,.34,bev=.05,taper=(.94,.94),col='#c4bec6',lay='concrete',uv=.5); p.box(1.32,.20,.56,y=1.95,bev=.05,col='#a89fa8',lay='rockh',uv=.6); p.box(1.0,.16,.42,y=2.13,bev=.07,col='#b4abb2',lay='rockh',uv=.6); p.save(ao=.6,grad=.12)
    p=Piece('namestele_big',784)
    with p.at(0,0,.10):      # 거북 받침
        p.blob(1.05,.42,1.35,12,5,pw=.85,y=.42,col='#a89fa8',lay='rockh',uv=.6)
        with p.at(0,.46,1.36,0,-.35): p.box(.42,.40,.62,bev=.12,col='#b4abb2',lay='rockh',uv=.6)
        for x in (-.92,.92):
            for z in (-.75,.80):
                with p.at(x,0,z): p.box(.42,.30,.50,bev=.10,col='#9c949e',lay='rockh',uv=.6)
    with p.at(0,.78,0): p.box(1.32,2.7,.40,bev=.05,taper=(.96,.96),col='#cbc5cc',lay='concrete',uv=.5)
    with p.at(0,3.46,0): 
        p.box(1.85,.20,.82,bev=.06,col='#a89fa8',lay='rockh',uv=.6); p.box(1.70,.34,.70,y=.18,bev=.12,taper=(.45,.35),col='#b4abb2',lay='rockh',uv=.6); p.rod((-.55,.52,0),(.55,.52,0),.09,n=6,col='#9c949e',lay='rockh')
    p.save(ao=1.0,grad=.12)
    p=Piece('seokdeung',785); p.lathe([[.46,0],[.44,.16],[.30,.24],[.15,.32],[.14,.95],[.30,1.06],[.36,1.14]],8,col='#aaa2ac',lay='rockh',ang=30)
    with p.at(0,1.14,0): p.box(.40,.42,.40,col='#ffdf9a',glow=.42,lay='plain',out=0); [p.plank((sx*.21,0,sz*.21),(sx*.21,.42,sz*.21),.10,.10,up=(0,0,1),col='#a097a2',lay='rockh',grain=None,bev=0) for sx in (-1,1) for sz in (-1,1)]
    p.lathe([[.0,1.56,'#8f8792'],[.52,1.56,'#a097a2'],[.46,1.66,'#b4abb2'],[.16,1.86,'#aaa2ac'],[.10,1.96,'#aaa2ac'],[.12,2.04,'#b4abb2'],[.0,2.16,'#b4abb2']],8,cap=(False,False),lay='rockh',ang=30); p.save(ao=.6)
# ── 천막촌 · 밭 · 빈 터 · 길가 ─────────────────────────────────────
def camp():
    p=Piece('umjip',791)       # 움집: 장대에 거적을 덮은 집
    L,W,H=3.1,2.7,2.05
    for s in (1,-1): p.grid(5,4,lambda u,v,s=s:[(2*u-1)*L/2*s,H*(1-v**1.08)+.04*math.sin(u*9+v*5),s*(W/2*v+.05*math.sin(u*7))],thick=.13,uvk=(1.3,.9),lay='thatch',cf=lambda u,v:mix(TH2,TH,.25+.45*v+.2*math.sin(u*11+v*7)),ang=55)
    p.add([[-L/2+.12,0,-W/2+.15],[-L/2+.12,0,W/2-.15],[-L/2+.12,H-.12,0]],[[0,1,2]],col=mul(TH2,.8),lay='thatch',uv=.7,closed=False)
    p.add([[L/2-.12,0,W/2-.15],[L/2-.12,0,-W/2+.15],[L/2-.12,H-.12,0]],[[0,1,2]],col=mul(TH2,.8),lay='thatch',uv=.7,closed=False)
    p.add([[L/2-.10,0,.48],[L/2-.10,0,-.48],[L/2-.10,1.25,-.18],[L/2-.10,1.25,.18]],[[0,1,2,3]],col='#2c2026',closed=False,out=0); p.grid(2,3,lambda u,v:[L/2+.02+.16*v,1.42-1.35*v,.10+(.62)*u+.10*v],thick=.05,col='#b99a68',lay='burlap',uvk=(.4,.8))
    for x in (-L/2+.05,L/2-.02):
        for s in (-1,1): p.rod((x,-.1,s*W/2*.98),(x,H+.32,-s*.16),.05,n=5,col=W2,lay='wood')
    p.rod((-L/2-.2,H+.06,0),(L/2+.2,H+.06,0),.06,n=5,col=W2,lay='wood')
    for x in (-.8,.0,.8): p.ribbon([[x,H*(1-v)+.09,W/2*v+.08] for v in (0,.3,.6,1)],.05,up=[0,.6,.8],col=mul(ROPE,.7)); p.ribbon([[x,H*(1-v)+.09,-W/2*v-.08] for v in (0,.3,.6,1)],.05,up=[0,.6,-.8],col=mul(ROPE,.7))
    p.save(ao=1.0,grad=.14)
    p=Piece('gamasot',792)       # 한데 부뚜막과 가마솥
    with p.at(-.02,0,0): p.box(1.75,.55,.95,bev=.10,col='#a48770',lay='mud',uv=.6)
    for x in (-.42,.44):
        with p.at(x,.50,0): p.lathe([[.26,0,IR],[.36,.12,IR2],[.37,.17,IR],[.30,.20,'#5a5560'],[.10,.31,'#6d6874'],[.04,.38,IR2],[.0,.40,IR]],11,cap=(False,False),lay='metal')
        with p.at(x,0,.482): p.pane(.34,.30,0,.02,'plain','#ff7a26',glow=.75)
    for k in range(5): p.rod((-.2+.16*k,.05+.05*(k%2),.62),(-.30+.18*k,.07,1.12),.035,n=5,col=W2,lay='bark')
    with p.at(1.15,0,.3): onggi(p,.28,.55)
    p.save(ao=.6)
    p=Piece('plot0',793)       # 빈 터: 말뚝과 새끼줄, 목재와 돌
    for x in (-1.9,1.9):
        for z in (-1.4,1.4): p.rod((x,-.2,z),(x+p.R.normal(0,.03),.72,z),.055,n=5,col=W1,lay='wood')
    q=[(-1.9,-1.4),(1.9,-1.4),(1.9,1.4),(-1.9,1.4),(-1.9,-1.4)]
    for a,b in zip(q[:-1],q[1:]): p.tube([(a[0]+(b[0]-a[0])*t,.62-.20*math.sin(t*math.pi),a[1]+(b[1]-a[1])*t) for t in (0,.25,.5,.75,1)],.022,n=3,col=ROPE,lay='plain')
    for k in range(5): p.rod((-1.1,.14+.24*(k//3),-.55+.28*(k%3)+.14*(k//3)),(1.0,.14+.24*(k//3),-.58+.28*(k%3)+.14*(k//3)),.13,n=7,col=j(p.R,'#a87d55',.12),lay='bark')
    for x,z,r in ((-1.1,.85,.26),(-.6,.95,.22),(-.85,.62,.2),(-.2,.9,.18)):
        with p.at(x,0,z,r*9): p.hull([[math.cos(a)*r*q,y*r*.9,math.sin(a)*r*q*.85] for a in np.linspace(0,5.4,6) for y,q in ((-.2,1),(.6,.9),(1.1,.4))],bev=.02,col='#a59aa4',lay='rockh')
    p.plank((1.35,-.1,1.0),(1.35,1.15,1.0),.08,.07,up=(0,0,1),col=W2,bev=0); 
    with p.at(1.35,1.02,1.04): p.box(.72,.40,.05,col='#d8bd8a',lay='wood',uv=1.2)
    p.save(ao=.6)
    p=Piece('lampost',794)       # 길가 등롱
    p.rod((0,-.2,0),(0,2.25,0),.07,.055,n=6,col=TM,lay='wood'); p.plank((-.05,2.15,0),(.55,2.22,0),.07,.07,col=TM,bev=0); p.rod((.46,2.18,0),(.46,2.0,0),.012,n=3,col=INK)
    with p.at(.46,1.60,0): lampbox(p)
    p.save(ao=.4,ground=False)
    p=Piece('toolshed',795)
    for x in (-1.2,1.2): post(p,x,.7,1.75,.06,c=W1,n=5); post(p,x,-.7,2.1,.06,c=W1,n=5)
    with p.at(0,0,-.72): p.box(2.5,1.9,.08,col='#9a7450',lay='wood',uv=.6)
    p.grid(4,3,lambda u,v:[(2*u-1)*1.65,2.25-.42*v+.03*math.sin(u*13),-1.05+2.2*v],thick=.14,uvk=(1.2,.8),lay='thatch',cf=lambda u,v:mix(TH2,TH,.3+.4*v),ang=55)
    for k in range(4): x=-.8+k*.35; p.rod((x,.02,-.45),(x+.04,1.5,-.62),.022,n=4,col=W3); p.plank((x-.05,1.46,-.60),(x+.18,1.40,-.55),.12,.03,up=(0,0,1),col=IR2,lay='metal',grain=None,bev=0)
    with p.at(.85,0,.05): basket(p,.34,.36,fill='#e8b85a')
    with p.at(.35,0,.35): basket(p,.28,.28,fill=LEAF)
    p.save(ao=.9,grad=.12)
    p=Piece('footlog',796)       # 징검다리 옆 통나무 다리: 길이 4.4 (Z)
    for x in (-.42,0,.42): p.rod((x,.02,-2.2),(x,.02,2.2),.19,n=7,col=j(p.R,'#8a6848',.12),lay='bark')
    for z in (-1.8,0,1.8): p.plank((-.72,.22,z),(.72,.22,z),.14,.06,col=W1,bev=0)
    p.save(ao=.5,ground=False)
def build(): mill(); smith(); market(); dojo(); clinic(); school(); station(); tower(); stones(); camp()
