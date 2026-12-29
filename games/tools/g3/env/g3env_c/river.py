# 평양 들과 한강: 누정(연광정·을밀대 풍), 끊긴 철교, 아치 인도교, 볏단, 뜬다리, 나루의 짐. 앞은 +Z
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cmk import *
from k_house import giwa
T2=math.tau; RD,RD2='#a5402f','#7c3028'; GN='#4f8a74'; SG,SG2,SG3='#b6aaa8','#93878e','#cdc3bd'; STL,STL2='#6f7486','#565b6d'
def pavilion():
    p=Piece('c_pavilion',951); W,D=9.6,6.4; B=2.2; H=3.1       # 강가 벼랑 위 누정: 높은 돌기단
    p.box(W+2.6,B+1.4,D+2.6,y=-1.4,bev=.08,taper=(.94,.92),col=SG,lay='stone',uv=.36); p.box(W+2.5,.2,D+2.5,y=B-.16,bev=.04,col=SG3,lay='stone',uv=.36)
    n,m=4,3
    for i in range(n+1):
        for k in range(m+1):
            if 0<i<n and 0<k<m: continue
            with p.at(-W/2+i*W/n,B,-D/2+k*D/m): p.lathe([[.32,0,SG3],[.30,.16,SG3],[.20,.17,RD2],[.19,H,RD]],8,lay='wood',cap=(False,False))
    for s,(w,d) in ((0,(W,D)),(1,(D,W)),(2,(W,D)),(3,(D,W))):
        with p.at(0,B,0,s*math.pi/2):
            p.plank((-w/2,H+.1,d/2),(w/2,H+.1,d/2),.26,.36,col='#ffffff',lay='dancheong',grain=None,uv=.55,bev=0); p.plank((-w/2-.1,H+.38,d/2),(w/2+.1,H+.38,d/2),.42,.18,col=GN,bev=0)
            q=max(3,round(w/1.3))
            for k in range(q+1): x=-w/2+k*w/q; p.plank((x,H+.60,d/2-.3),(x,H+.62,d/2+.62),.20,.22,col='#c97a44' if k%2 else GN,bev=0)
            if s!=0: p.plank((-w/2,.78,d/2),(w/2,.78,d/2),.10,.09,col=RD,bev=0); [p.plank((-w/2+(k+.5)*w/(q*2),.10,d/2),(-w/2+(k+.5)*w/(q*2),.78,d/2),.07,.05,up=(0,0,1),col=RD,bev=0) for k in range(q*2)]
    p.box(W,.16,D,y=B+.02,col='#a5713f',lay='wood',uv=.5,bev=0); giwa(p,W+3.8,D+3.8,B+H+.72,2.7,gab=.42,up=.60,nu=14,nv=5,face='gate',ridge=.42)
    with p.at(0,B+H-.62,D/2+.32,0,-.12): p.box(2.5,.86,.10,bev=.02,col='#2f3a4a',lay='wood',uv=.6); letters(p,'연광정',.58,0,.43,.07,col='#f0dca0',font='SongMyung',gap=.16)
    p.save(ao=1.8,rays=44,grad=.07)
def arch():      # 한강 인도교: 두 갈비 아치 한 칸(30 m, z 방향, 길바닥 y=0)
    def ribs(p,L,z0=0,z1=1,H=7.0,W=8.2,hang=True):
        f=lambda t:H*(1-(2*t-1)**2)
        for s in (-1,1):
            x=s*W/2; N=12; T=[z0+(z1-z0)*k/N for k in range(N+1)]
            for a,b in zip(T,T[1:]): 
                P=lambda t,dy=0:(x,.2+f(t)+dy,-L/2+t*L); p.plank(P(a),P(b),.46,.42,up=(0,1,0),col=STL,lay='metal',grain=None,bev=0); p.plank(P(a,.95*(1-.5*abs(2*a-1))),P(b,.95*(1-.5*abs(2*b-1))),.40,.30,up=(0,1,0),col=STL,lay='metal',grain=None,bev=0)
                t=(a+b)/2; p.plank(P(a),P(b,.95*(1-.5*abs(2*b-1))),.16,.14,up=(1,0,0),col=STL2,lay='metal',grain=None,bev=0)
            for k in range(1,12):
                t=k/12
                if not(z0<=t<=z1) or not hang: continue
                p.plank((x,-.2,-L/2+t*L),(x,.2+f(t),-L/2+t*L),.18,.16,up=(1,0,0),col=STL2,lay='metal',grain=None,bev=0)
            p.plank((x,.05,-L/2+z0*L),(x,.05,-L/2+z1*L),.30,.55,up=(0,1,0),col=STL,lay='metal',grain=None,bev=0); p.plank((x*.93,.95,-L/2+z0*L),(x*.93,.95,-L/2+z1*L),.10,.10,col=STL2,lay='metal',grain=None,bev=0)
        for t in (.36,.5,.64):
            if z0<=t<=z1: p.plank((-W/2,f(t)+.9,-L/2+t*L),(W/2,f(t)+.9,-L/2+t*L),.30,.30,col=STL,lay='metal',grain=None,bev=0)
        q=(z0+z1)/2; l=(z1-z0)*L
        with p.at(0,0,-L/2+q*L): p.box(W-.3,.45,l,y=-.45,col=CO,lay='concrete',uv=.3,bev=.03)
        for k in range(round(l/3)): z=-L/2+z0*L+(k+.5)*l/round(l/3); p.plank((-W/2,-.7,z),(W/2,-.7,z),.30,.5,col=STL2,lay='metal',grain=None,bev=0)
    p=Piece('c_arch',961); ribs(p,30.); p.save(ao=2.0,ground=False,rays=32,grad=.08)
    p=Piece('c_arch_broken',962)      # 끊겨 한쪽이 강물에 처박힌 칸: 0..14 m 는 남고 나머지는 기울었다
    ribs(p,30.,0,.40)
    with p.at(0,-3.6,3.4,0,.46): ribs(p,30.,.44,.92,hang=True)
    for k in range(10): x=p.R.uniform(-3.4,3.4); p.tube([(x,-.3,-3.1),(x+p.R.normal(0,.2),-.5,-2.2),(x+p.R.normal(0,.3),-1.6-p.R.random(),-1.8)],[.04,.035,.02],4,col='#7a4a3a',lay='rust',out=0)
    for k in range(8):
        with p.at(p.R.uniform(-3.8,3.8),-.55,-2.9+p.R.uniform(-.2,.5),p.R.normal(0,.5),p.R.normal(0,.2)): p.box(p.R.uniform(.7,1.4),.42,p.R.uniform(.5,1.1),bev=.03,jit=.08,col=CO,lay='concrete',uv=.4)
    p.save(ao=2.0,ground=False,rays=32,grad=.08)
    p=Piece('c_bigpier',963)       # 돌 교각: 위 y=-.95, 아래로 12 m
    p.hull(np.array([[x*k,y,z*k] for y,k in ((-12.5,1.12),(-1.7,1.)) for x,z in ((-4.4,-.95),(4.4,-.95),(5.5,0),(4.4,.95),(-4.4,.95),(-5.5,0))]),bev=.08,col='#a0949a',lay='stone',uv=.30); p.box(11.6,.75,2.7,y=-1.72,bev=.07,col='#b8adb0',lay='stone',uv=.34); p.save(ao=1.8,ground=False,grad=.20)
def truss():     # 끊긴 철교 한 칸: 앞이 물로 떨어졌다 (길이 20, z 방향)
    p=Piece('c_truss_fallen',971); L=20.; H=5.4; W=5.6; T,T2_='#7a5e5c','#5f4a4c'
    for s in (-1,1):
        x=s*W/2
        for y,c in ((0,T),(H,T)): p.plank((x,y,-L/2+(2.5 if y else 0)),(x,y,L/2-(2.5 if y else 0)),.36,.34,col=c,lay='rust',grain=None,bev=0)
        n=8
        for k in range(n+1):
            z=-L/2+k*L/n
            if 0<k<n: p.plank((x,0,z),(x,H,z),.22,.20,up=(1,0,0),col=T2_,lay='rust',grain=None,bev=0)
            if k<n: a,b=((0,z),(H,z+L/n)) if k<n/2 else ((H,z),(0,z+L/n)); p.plank((x,a[0],a[1]),(x,b[0],b[1]),.24,.18,up=(1,0,0),col=T,lay='rust',grain=None,bev=0)
    for k in range(1,8): z=-L/2+k*L/8; p.plank((-W/2,H,z),(W/2,H,z),.2,.2,col=T2_,lay='rust',grain=None,bev=0); p.plank((-W/2,0,z),(W/2,0,z),.24,.34,col=T2_,lay='rust',grain=None,bev=0)
    for k in range(1,7): z=-L/2+k*L/8; s=1 if k%2 else -1; p.plank((-s*W/2,H,z),(s*W/2,H,z+L/8),.12,.1,col=T2_,lay='rust',grain=None,bev=0)
    for x in (-.75,.75): p.plank((x,.26,-L/2),(x,.26,L/2),.10,.14,col='#8d8b97',lay='metal',grain=None,bev=0)
    for k in range(26): z=-L/2+.4+k*.77; p.R.random()<.86 and p.plank((-1.4,.16,z),(1.4,.16,z),.26,.14,col=j(p.R,W2,.15),bev=0)
    p.save(ao=1.8,ground=False,rays=32,grad=.08)
def farm():
    p=Piece('c_ricestack',981); R=p.R       # 볏가리: 둥글게 쌓고 위에 이엉
    for r in range(4):
        n=13-r; q=1.55-.12*r
        for k in range(n):
            a=k*T2/n+r*.25
            with p.at(math.sin(a)*q*.72,.12+r*.52,math.cos(a)*q*.72,a,1.42): p.lathe([[.20,-.55,'#c79a4c'],[.24,0,'#d9b060'],[.30,.55,'#e6c878']],6,lay='thatch',cap=(True,True),tile=2)
    p.lathe([[1.75,2.0,'#b88a44'],[1.35,2.45,'#d9b060'],[.55,3.3,'#cda252'],[.12,3.85,'#b88a44'],[.0,3.9,'#a87a3a']],14,lay='thatch',cap=(True,False),tile=5,ang=60); p.save(ao=1.0,grad=.14)
    p=Piece('c_sheafrow',982); R=p.R       # 논에 세운 볏단 줄(4 m)
    for k in range(6):
        with p.at(-1.8+k*.72,0,R.normal(0,.05),R.normal(0,.2),R.normal(0,.08),R.normal(0,.10)): p.lathe([[.30,0,'#c79a4c'],[.17,.42,'#d9b060'],[.15,.50,'#a87a3a'],[.19,.58,'#e6c878'],[.34,.98,'#efd58c']],7,lay='thatch',cap=(True,True),tile=2)
    p.save(ao=.6,grad=.18)
    p=Piece('c_pontoon',983)          # 뜬다리 한 칸(4 m, z 방향, 위 y=0)
    for z in (-1.1,1.1): p.grid(8,4,lambda u,v,z=z:[(2*u-1)*2.9,-.12-.75*math.sin(math.pi*v)**.6*(1-.5*abs(2*u-1)**4),z+.62*(1-2*v)],thick=0,col='#5f664a',lay='metal',uvk=(3,1),closed=False)
    for k in range(12): z=-1.85+k*.336; p.plank((-1.9,.0,z),(1.9,.0,z),.30,.09,col=j(p.R,W1,.14),bev=.01)
    for s in (-1,1): p.plank((s*1.85,.13,-2),(s*1.85,.13,2),.20,.18,col=W2,bev=0)
    p.save(ao=.9,ground=False,grad=.12)
ALL=dict(pavilion=pavilion,arch=arch,truss=truss,farm=farm)
if __name__=='__main__': build('river',[ALL[k] for k in (sys.argv[1:] or ALL)])
