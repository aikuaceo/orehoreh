# 대전역: 미카 기관차와 탄수차, 객차, 역사, 승강장 지붕, 급수탑, 석탄 더미, 구름다리. 앞은 +Z
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cmk import *
from k_town import tinroof, storey
from k_house import giwa
BK,BK2,BK3='#3a3843','#2b2934','#5d5b69'; BRS='#d8b25c'; RD='#8f3a34'; T2=math.tau
def disc(p,x,y,z,r,s,c=BK,w=.10,rim='#8d8b97',n=12,hub=BK3):      # 옆으로 선 바퀴(바깥 = s)
    with p.at(x,y,z,0,0,-s*math.pi/2): p.lathe([[r*.96,0,mul(c,.7)],[r,w*.3,rim],[r*.86,w,rim],[r*.80,w*.55,c],[r*.34,w*.5,c],[r*.28,w*1.3,hub],[.0,w*1.4,hub]],n,cap=(False,False),lay='metal',closed=False)
def cylz(p,z0,z1,r0,r1,y,x=0,n=14,c=BK,c2=None,cap=(True,True),k=1):       # z 방향 통
    with p.at(x,y,z0,0,math.pi/2): p.lathe([[r0,0,c],[r1,z1-z0,c2 or c]],n,cap=cap,lay='metal')
def loco():
    p=Piece('c_loco',701)
    with p.at(0,.92,.6): p.box(1.35,.55,11.6,bev=.03,col=BK2,lay='metal',uv=.5)
    for s in (-1,1):
        for z in (2.7,1.12,-.46,-2.04): disc(p,s*.80,.74,z,.72,s)
        disc(p,s*.80,.44,4.95,.43,s,n=10); disc(p,s*.80,.52,-3.75,.50,s,n=10)
        p.plank((s*1.02,.74,2.85),(s*1.02,.74,-2.2),.10,.13,col='#a9a6b2',lay='metal',bev=0); p.plank((s*1.10,.80,4.2),(s*1.10,.62,1.12),.08,.14,col='#b8b5c0',lay='metal',bev=0)
        cylz(p,3.75,4.85,.40,.40,.98,x=s*1.05,n=10,c=BK3)
        p.plank((s*1.14,1.78,5.3),(s*1.14,1.78,-2.6),.62,.07,col=BK3,lay='metal',bev=0); p.rod((s*1.36,2.42,5.1),(s*1.36,2.42,-2.4),.024,.024,5,col='#a9a6b2',lay='metal')
        for z in (4.6,2.2,-.2): p.rod((s*1.36,1.8,z),(s*1.36,2.42,z),.02,.02,4,col='#a9a6b2',lay='metal')
        with p.at(s*.98,1.82,1.0): p.box(.44,.44,1.5,bev=.06,col=BK,lay='metal')
        with p.at(s*1.16,.40,-2.9): p.box(.36,.10,.5,col=BK3,lay='metal'); p.box(.36,.10,.5,y=.42,col=BK3,lay='metal')
    cylz(p,4.2,5.75,.98,.98,2.62,n=18,c=mul(BK,.92)); cylz(p,-2.2,4.2,.93,.93,2.62,n=18,c=BK,cap=(False,False)); 
    for z in (4.2,2.6,1.0,-.6,-2.1):
        with p.at(0,2.62,z,0,math.pi/2): p.lathe([[.955,-.05,BRS if z in(4.2,) else BK3],[.955,.05,BRS if z in (4.2,) else BK3]],18,cap=(False,False),lay='metal',closed=False,out=0)
    with p.at(0,2.62,5.74,0,math.pi/2): p.lathe([[.98,0,BK3],[.90,.07,BK3],[.84,.09,BK],[.40,.17,BK],[.0,.19,BK]],18,cap=(False,False),lay='metal')
    for a in (0,1.05,2.09,3.14,4.19,5.24): 
        with p.at(.70*math.cos(a),2.62+.70*math.sin(a),5.84): p.box(.09,.09,.06,y=-.045,col='#a9a6b2',lay='metal',bev=0)
    with p.at(0,3.72,5.35): p.box(.44,.12,.36,col=BK2,lay='metal',bev=0); 
    with p.at(0,3.98,5.30,0,math.pi/2): p.lathe([[.17,0,BK2],[.25,.08,BK3],[.25,.30,'#e9dfc4'],[.22,.33,'#fff2c0']],12,lay='metal')
    p.pane(.40,.40,5.645,3.78,'plain','#fff1c0',glow=1.)
    with p.at(0,3.5,4.75): p.lathe([[.34,-.1,BK],[.25,.18,BK],[.25,.74,BK],[.33,.80,BK3],[.33,.90,BK3],[.24,.90,'#17151c']],12,lay='metal')
    with p.at(0,3.45,3.0): p.lathe([[.42,-.1,BK],[.40,.26,BK],[.28,.42,BK],[.0,.46,BK]],12,cap=(False,False),lay='metal')
    with p.at(0,3.45,.9): p.lathe([[.46,-.1,BK],[.44,.30,BK],[.30,.46,BK],[.0,.50,BRS]],12,cap=(False,False),lay='metal')
    with p.at(.0,3.5,1.95): p.lathe([[.05,0,BRS],[.05,.12,BRS],[.17,.13,BRS],[.10,.34,BRS],[.0,.38,BRS]],8,lay='metal')
    # 앞: 완충대와 배장기
    with p.at(0,.80,6.15): p.box(2.5,.44,.22,bev=.02,col=RD,lay='metal'); p.box(.30,.26,.40,y=.02,col=BK3,lay='metal')
    for x in (-.85,.85): cylz(p,6.2,6.62,.10,.10,1.02,x=x,n=8,c=BK3); cylz(p,6.60,6.66,.21,.21,1.02,x=x,n=10,c='#a9a6b2')
    for k in range(9): x=-1.0+.25*k; p.plank((x*.5,.72,6.35),(x,.14,6.95-abs(x)*.35),.07,.05,col=BK3,lay='metal',bev=0)
    p.plank((-1.05,.14,6.6),(1.05,.14,6.6),.10,.08,col=BK3,lay='metal',bev=0)
    # 기관실
    for s in (-1,1):
        with p.at(s*1.32,1.70,-3.3): p.box(.08,1.0,2.3,col=BK,lay='metal',uv=.5); p.box(.08,.30,2.3,y=1.72,col=BK,lay='metal',uv=.5); p.box(.08,.75,.30,y=1.0,col=BK,lay='metal')
        for z in (-2.25,-4.35): 
            with p.at(s*1.32,2.70,z): p.box(.08,.75,.22,col=BK,lay='metal')
        with p.at(s*1.37,2.18,-3.3,s*math.pi/2): p.box(1.5,.50,.02,y=-.25,col=mul(BK,.8),lay='metal',bev=0); letters(p,'미카 129',.30,0,0,.02,col=BRS,gap=.05)
        p.plank((s*1.375,1.76,-2.2),(s*1.375,1.76,-4.4),.03,.05,up=(1,0,0),col=BRS,lay='metal',bev=0)
    with p.at(0,1.7,-2.2): p.box(2.6,2.0,.10,col=BK2,lay='metal',uv=.5)
    p.pane(2.4,1.5,-2.9,2.2,'plain','#2a2430') 
    p.grid(8,2,lambda u,v:[(2*u-1)*1.52*-1,3.70+.34*(1-(2*u-1)**2),-4.75+2.75*v],thick=.09,col=BK3,lay='metal',uvk=(1.5,1.4),ang=40)
    for s in (-1,1): p.rod((s*1.2,1.6,-4.6),(s*1.2,3.2,-4.6),.03,.03,5,col='#a9a6b2',lay='metal')
    p.save(ao=1.0,grad=.14,rays=48)
    p=Piece('c_tender',702)
    with p.at(0,.86,0): p.box(2.3,.36,7.0,bev=.03,col=BK2,lay='metal',uv=.5)
    with p.at(0,1.22,-.2): p.box(2.7,1.75,6.5,bev=.06,col=BK,lay='metal',uv=.5)
    for z in np.linspace(-3.2,2.8,7):
        for s in (-1,1): p.plank((s*1.36,1.3,z),(s*1.36,2.9,z),.05,.03,up=(s,0,0),col=BK3,lay='metal',bev=0)
    for s in (-1,1):
        p.plank((s*1.30,3.05,3.0),(s*1.30,3.05,-1.4),.10,.26,up=(0,1,0),col=BK3,lay='metal',bev=0)
        for z in (-2.7,-1.5,1.5,2.7): disc(p,s*.80,.46,z,.44,s,n=10)
    p.grid(8,8,lambda u,v:[(u-.5)*2.4,2.95+.62*math.sin(3.14*u)**.7*math.sin(3.14*min(1,v*1.02))**.6+.10*math.sin(u*31+v*17)*math.sin(3.14*u),2.8-4.0*v],col='#2c2933',lay='rockh',uvk=(2,3),cf=lambda u,v:mix('#1f1d26','#46424f',.4+.4*math.sin(u*37+v*29)),closed=False,ang=20)
    p.save(ao=.9,grad=.12)
def cars():
    for nm,c,c2,burn in (('c_coach','#4f6351','#d6c79a',0),('c_coach_burnt','#5a4a48','#4a3c3e',1)):
        p=Piece(nm,711+burn); L=11.6
        with p.at(0,.78,0): p.box(2.2,.26,L,col=BK2,lay='metal',uv=.5)
        for s in (-1,1):
            for z in (-4.4,-3.2,3.2,4.4): disc(p,s*.78,.46,z,.44,s,n=9)
            n=9; w=L/n
            for i in range(n):
                z=-L/2+(i+.5)*w; x=s*1.30
                if burn and p.R.random()<.18: continue
                with p.at(x,1.04,z,s*math.pi/2):
                    p.box(w,1.02,.07,col=j(p.R,c,.05),lay='wood',uv=.7); p.box(w,.46,.07,y=1.80,col=j(p.R,c2,.05),lay='wood',uv=.7)
                    for q in (-1,1): p.plank((q*(w/2-.10),1.02,0),(q*(w/2-.10),1.80,0),.20,.07,up=(0,0,1),col=c2,bev=0)
                    if not burn: p.pane(w-.4,.78,-.02,1.02,'window','#a9c0c4')
        for z in (-L/2,L/2):
            with p.at(0,1.04,z): p.box(2.6,2.26,.08,col=j(p.R,c,.05),lay='wood',uv=.7)
        if not burn: 
            p.grid(8,2,lambda u,v:[(2*u-1)*-1.48,3.26+.55*(1-(2*u-1)**2),(2*v-1)*(L/2+.25)],thick=.08,lay='tin',uvk=(1.4,5),cf=lambda u,v:mix('#6d6874','#8a8590',.4+.3*math.sin(u*9)),ang=40)
        else:
            for z in np.linspace(-L/2+.3,L/2-.3,8): p.tube([(-1.35,3.2,z),(-.8,3.62,z),(0,3.78,z),(.8,3.62,z),(1.35,3.2,z)],[.05]*5,4,col='#4a3a3a',lay='wood')
            p.grid(6,2,lambda u,v:[(2*u-1)*-1.48,3.26+.55*(1-(2*u-1)**2)-.25*math.sin(u*9)*v,-L/2+3.2*v],thick=.06,lay='rust',uvk=(1.4,2),col='#6d5450',ang=40)
        p.save(ao=1.1,grad=.12,tint=(lambda q,n,c:c*(1-.35*smooth(1.8,3.4,q[1]))) if burn else None)
def station():
    p=Piece('c_station',721); WL='#d9c7a6'; TR='#a5604c'; SL='#6d6a7a'
    def wall(x,z,W,H,ry,n,arch=True,y=0,c=WL,door=None,t=.3,vis=True):      # 창 난 벽
        with p.at(x,y,z,ry):
            w=W/n
            for i in range(n):
                cx=-W/2+(i+.5)*w; d=door is not None and i in door; b=0 if d else H*.26; hh=H*(.74 if d else .46); q=w*.52
                with p.at(cx,0,0):
                    if b: p.box(w,b,t,col=mul(c,.96),lay='plaster',uv=.42)
                    for s in (-1,1): p.plank((s*(q/2+(w-q)/4),b,0),(s*(q/2+(w-q)/4),b+hh,0),(w-q)/2,t,up=(0,0,1),col=c,lay='plaster',grain=None,bev=0)
                    p.box(w,H-b-hh,t,y=b+hh,col=c,lay='plaster',uv=.42); p.pane(q,hh,-.06,b,'gate' if d else 'window','#7a5444' if d else '#9fb4bc')
                    p.box(q+.34,.16,t+.12,y=b+hh,col=TR,lay='brick',uv=.6,bev=0)
                    if b: p.box(q+.26,.12,t+.14,y=b-.08,col='#c9bfb4',lay='concrete',bev=0)
            for y1,h1,cc in ((0,.7,'#a99a94'),(H-.42,.42,TR)): p.box(W+.1,h1,t+.10,y=y1,col=cc,lay='stone' if y1==0 else 'brick',uv=.5,bev=0)
            for i in range(n+1): 
                with p.at(-W/2+i*w,0,0): p.box(.26,H,t+.08,col=TR,lay='brick',uv=.6,bev=0)
    def hip(x,z,W,D,y,H,c=SL,ridge=None):
        r=W/2-D/2 if ridge is None else ridge
        with p.at(x,y,z):
            for s in (1,-1):
                p.grid(6,2,lambda u,v,s=s:[(2*u-1)*s*(r+(W/2-r)*v),H*(1-v),s*D/2*v],thick=.12,uvk=(W*.4,1.2),lay='giwa',cf=lambda u,v:mix(c,'#8a8796',.25+.3*math.sin(u*9)),ang=40)
                p.grid(4,2,lambda u,v,s=s:[s*(r+(W/2-r)*v),H*(1-v),-(2*u-1)*s*D/2*v],thick=.12,uvk=(D*.4,1.2),lay='giwa',cf=lambda u,v:mix(c,'#8a8796',.25+.3*math.sin(u*9)),ang=40)
    for sx in (-1,1):
        wall(sx*8.2,3.6,7.6,4.4,0,3); wall(sx*12.0,0,7.2,4.4,sx*math.pi/2,2); hip(sx*8.0,0,8.9,8.4,4.35,2.3)
        with p.at(sx*8.2,0,-3.6): p.box(7.6,4.4,.2,col=WL,lay='plaster',uv=.42)
    wall(0,4.7,8.8,5.0,0,3,door=(0,1,2)); wall(0,4.7,8.8,3.4,0,3,y=5.0)
    for s in (-1,1): wall(s*4.4,1.0,7.4,8.4,s*math.pi/2,2)
    # 가운데 박공과 시계
    for s in (1,-1): p.grid(5,2,lambda u,v,s=s:[s*5.0*v,8.35+3.3*(1-v),(2*u-1)*-s*5.4+.6],thick=.14,uvk=(5,2.6),lay='giwa',cf=lambda u,v:mix(SL,'#8a8796',.25+.3*math.sin(u*9)),ang=40)
    p.add([[-4.4,8.4,4.72],[4.4,8.4,4.72],[0,11.3,4.72]],[[0,1,2]],col=WL,lay='plaster',uv=.42,closed=False,out=0)
    for s in (-1,1): p.plank((s*4.75,8.35,5.0),(0,11.62,5.0),.30,.26,up=(0,0,1),col=TR,lay='brick',bev=0)
    with p.at(0,9.5,4.80,0,math.pi/2): p.lathe([[.98,0,TR],[.98,.12,TR],[.82,.14,'#f4ecd8'],[.0,.15,'#f4ecd8']],16,cap=(False,False),lay='plaster')
    for a,l,w in ((.5,.62,.07),(2.3,.44,.10)): p.plank((0,9.5,4.97),(l*math.sin(a),9.5+l*math.cos(a),4.97),w,.03,up=(0,0,1),col='#2c2430',lay='metal',bev=0)
    # 현관 지붕과 간판
    with p.at(0,3.62,6.0): p.box(9.4,.26,2.8,col='#b8aca4',lay='concrete',uv=.4,bev=.03)
    for x in (-4.3,-1.5,1.5,4.3): 
        with p.at(x,0,7.1): p.lathe([[.26,0,'#a99a94'],[.20,.3,WL],[.18,3.4,WL],[.27,3.62,'#c9bfb4']],10,lay='plaster')
    with p.at(0,4.02,7.32): p.box(5.6,1.15,.16,bev=.02,col='#f1e7d2',lay='plaster',uv=.4); letters(p,'대전역',.86,0,.56,.10,col='#31283a',gap=.16)
    p.save(ao=2.2,rays=40,grad=.08)
def canopy():
    p=Piece('c_canopy',731); L=8.
    for z in (-2.6,2.6):
        with p.at(0,0,z): p.box(.30,.5,.30,col=CO3,lay='concrete',bev=.03)
        p.rod((0,.4,z),(0,3.5,z),.10,.085,8,col='#5d6a66',lay='metal')
        for s in (-1,1): p.plank((0,2.6,z),(s*1.6,3.62,z),.09,.10,col='#5d6a66',lay='metal',bev=0); p.plank((0,3.42,z),(s*2.35,3.86,z),.10,.12,col=W2,bev=0)
    for s in (-1,1): p.grid(3,6,lambda u,v,s=s:[s*2.55*(u if s>0 else 1-u),3.50+.46*(u if s>0 else 1-u),(2*v-1)*-L/2],thick=.07,uvk=(1.8,4),lay='tin',cf=lambda u,v:mix('#85666a','#6d5a66',.3+.4*math.sin(v*23)),ang=30)
    p.plank((0,3.44,-L/2),(0,3.44,L/2),.16,.16,col=W2,bev=0)
    p.save(ao=1.4,grad=.10)
    p=Piece('c_canopy_sign',732)      # 매단 역 이름판
    for x in (-.8,.8): p.rod((x,2.62,0),(x,3.45,0),.018,.018,4,col=IR,lay='metal')
    with p.at(0,2.05,0): p.box(2.2,.62,.07,bev=.015,col='#f1e7d2',lay='wood',uv=.6); letters(p,'대전',.40,0,.31,.045,col='#31283a',gap=.25,two=True)
    p.save(ao=.4,ground=False)
def tower():
    p=Piece('c_watertower',741); n=12
    p.lathe([[2.5,0,'#8e8088'],[2.45,.9,'#9a8c92'],[2.18,1.0,'#b06550'],[1.95,6.2,'#a8604a'],[2.1,6.5,'#c0b4ae'],[2.5,6.9,'#c0b4ae'],[2.5,7.1,'#c0b4ae']],n,lay='brick',tile=8)
    p.lathe([[2.55,7.1,IR],[2.62,7.2,IR],[2.60,9.6,'#6d6a78'],[2.72,9.7,IR]],16,lay='rust',tile=8); 
    for y in (7.9,8.8): p.lathe([[2.66,y-.05,IR2],[2.66,y+.05,IR2]],16,cap=(False,False),lay='metal',closed=False,out=0)
    p.lathe([[2.9,9.65,'#6f6a78'],[.25,11.2,'#85808e'],[.2,11.6,'#85808e'],[.0,11.7,'#85808e']],16,cap=(True,False),lay='tin',tile=8)
    for a,y in ((.2,2.),(.2,4.6),(1.7,3.2),(-1.2,3.4)):
        with p.at(0,y,0,a): p.pane(.55,.95,2.17-.05*y,0,'plain','#39323c'); p.plank((-.42,-.05,2.2-.05*y),(.42,-.05,2.2-.05*y),.16,.10,col='#c0b4ae',lay='concrete',bev=0)
    with p.at(0,0,0,.2): p.tube([(0,7.0,2.3),(0,6.6,3.3),(0,6.2,3.6),(0,5.1,3.62)],[.13,.13,.13,.17],8,col=IR,lay='metal'); p.pane(.9,1.9,2.52,0,'gate','#6d4c3c')
    for k in range(14): p.rod((-.22,.6+k*.5,-2.42+.02*k),(.22,.6+k*.5,-2.42+.02*k),.02,.02,4,col=IR,lay='metal') 
    p.save(ao=1.8,rays=40,grad=.10)
def coal():
    p=Piece('c_coal',751); p.grid(16,6,lambda u,v:[math.sin(u*T2)*(2.7*v+.02)*(1+.10*math.sin(u*31)),1.55*(1-v**1.25)*(1+.10*math.sin(u*37+v*9))-.05,math.cos(u*T2)*(1.9*v+.02)*(1+.10*math.cos(u*29))],col='#2c2933',lay='rockh',uvk=(5,2),cf=lambda u,v:mix('#1c1a22','#4a4654',.35+.35*math.sin(u*47+v*31)+.15*math.sin(u*13)),closed=False,ang=20)
    for k in range(16): a=p.R.random()*T2; r=.7+.4*p.R.random(); s=.10+.14*p.R.random(); q=(math.sin(a)*2.7*r,.05+.9*max(0,1-r)*1.4,math.cos(a)*1.9*r); p.hull([(q[0]+s*x,q[1]+s*.8*y,q[2]+s*z) for x,y,z in p.R.normal(0,.7,(10,3))],bev=.02,col=mix('#1f1d26','#4d4957',p.R.random()),lay='rockh',out=0)
    p.rod((1.1,.7,.9),(1.75,1.9,1.35),.025,.022,5,col=W3,lay='wood'); 
    with p.at(1.04,.55,.86,.6,.4): p.box(.28,.38,.05,bev=.01,col=IR2,lay='metal')
    p.save(ao=.9,grad=.10)
    p=Piece('c_switch',752); p.box(.5,.14,.9,col=W2,lay='wood',bev=.02); p.rod((0,.1,0),(0,1.25,.0),.035,.03,6,col=IR,lay='metal'); p.rod((0,.35,0),(.55,.95,.2),.026,.03,5,col=IR2,lay='metal')
    with p.at(0,1.25,0,.785): p.box(.34,.34,.03,bev=0,col='#e6dcc8',lay='metal'); p.box(.34,.16,.036,bev=0,col=RD,lay='metal')
    p.save(ao=.4)
def bridge():
    p=Piece('c_footbridge',761); H=5.6; L=13.; C='#6b6f78'
    for z in (-L/2+.6,L/2-.6):
        for x in (-1.1,1.1): p.plank((x,0,z),(x,H,z),.18,.18,up=(1,0,0),col=C,lay='metal',bev=0)
        for k in range(3): y=.5+k*1.7; s=1 if k%2 else -1; p.plank((-s*1.1,y,z),(s*1.1,y+1.6,z),.08,.06,up=(0,0,1),col=C,lay='metal',bev=0)
    with p.at(0,H,0): p.box(2.5,.16,L,bev=0,col=W2,lay='wood',uv=.6)
    for s in (-1,1):
        p.plank((s*1.22,H-.12,-L/2),(s*1.22,H-.12,L/2),.12,.34,col=C,lay='metal',bev=0); p.plank((s*1.22,H+1.15,-L/2),(s*1.22,H+1.15,L/2),.08,.08,col=C,lay='metal',bev=0)
        for k in range(8): z=-L/2+L*k/7; p.plank((s*1.22,H,z),(s*1.22,H+1.15,z),.07,.07,up=(1,0,0),col=C,lay='metal',bev=0)
        for k in range(7): z=-L/2+L*k/7; p.plank((s*1.22,H+.08,z),(s*1.22,H+1.08,z+L/7),.05,.04,up=(1,0,0),col=C,lay='metal',bev=0)
    for e in (-1,1):       # 계단 (양끝에서 +x 로)
        with p.at(1.2,0,e*(L/2-.9)):
            for k in range(13): t=k/13; p.plank((.2+t*5.2,H*(1-t)-.05,-.8),(.2+t*5.2,H*(1-t)-.05,.8),.40,.07,col=W3,bev=0)
            for s in (-1,1): p.plank((0,H-.1,s*.86),(5.6,-.05,s*.86),.10,.30,up=(0,1,0),col=C,lay='metal',bev=0); p.plank((0,H+1.0,s*.86),(5.6,1.0,s*.86),.07,.07,col=C,lay='metal',bev=0); [p.plank((k*1.4,H*(1-k/4),s*.86),(k*1.4,H*(1-k/4)+1.0,s*.86),.06,.06,up=(1,0,0),col=C,lay='metal',bev=0) for k in range(5)]
    p.save(ao=1.6,rays=40,grad=.12)
ALL=dict(loco=loco,cars=cars,station=station,canopy=canopy,tower=tower,coal=coal,bridge=bridge)
if __name__=='__main__': build('rail',[ALL[k] for k in (sys.argv[1:] or ALL)])
