# 서울: 전차, 전차 기둥, 돔을 얹은 중앙청, 타다 남은 건물, 우체통, 가마니 진지. 앞은 +Z
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cmk import *
T2=math.tau; GR,GR2,GR3='#b6b0b0','#8f8a90','#cfc8c4'
def tram(p,burn=False):
    L=10.4; G,C=('#3f6b52','#e4d6ae') if not burn else ('#584844','#6f5a50'); R=p.R
    with p.at(0,.42,0): p.box(1.9,.40,5.6,bev=.03,col='#35323c',lay='metal',uv=.5)
    for z in (-1.6,1.6):
        for s in (-1,1):
            with p.at(s*.78,.40,z,0,0,-s*math.pi/2): p.lathe([[.40,0,'#2c2a33'],[.42,.05,'#8d8b97'],[.36,.10,'#3a3843'],[.0,.12,'#5d5b69']],10,cap=(False,False),lay='metal',closed=False)
    n=8; w=(L-1.6)/n
    for s in (-1,1):
        x=s*1.16
        for i in range(n):
            z=-L/2+.8+(i+.5)*w
            with p.at(x,.80,z,s*math.pi/2):
                if not(burn and R.random()<.12): p.box(w,.92,.08,col=j(R,G,.05),lay='rust' if burn else 'metal',uv=.6)
                p.plank((-w/2,.92,0),(-w/2,1.86,0),.13,.08,up=(0,0,1),col=j(R,C,.04),lay='metal',bev=0); p.box(w,.34,.08,y=1.84,col=j(R,C,.04),lay='rust' if burn else 'metal',uv=.6)
                if not burn: p.pane(w-.12,.92,-.02,.92,'window','#a9c4c6')
        p.plank((x*1.03,1.72,-L/2+.7),(x*1.03,1.72,L/2-.7),.05,.10,col=C,lay='metal',bev=0)
    for e in (-1,1):       # 둥근 앞뒤
        with p.at(0,0,e*(L/2-.8),0 if e>0 else math.pi):
            q=[(-1.16,0),(-.98,.52),(-.50,.80),(.50,.80),(.98,.52),(1.16,0)]
            for k in range(5):
                a,b=q[k],q[k+1]; m=((a[0]+b[0])/2,(a[1]+b[1])/2); l=math.hypot(b[0]-a[0],b[1]-a[1]); ry=math.atan2(-(b[1]-a[1]),b[0]-a[0])
                with p.at(m[0],.80,m[1],ry):
                    p.box(l,.92,.08,col=j(R,G,.04),lay='rust' if burn else 'metal',uv=.6); p.box(l,.34,.08,y=1.84,col=j(R,C,.04),lay='rust' if burn else 'metal',uv=.6); [p.plank((s*(l/2-.04),.92,0),(s*(l/2-.04),1.86,0),.09,.08,up=(0,0,1),col=C,lay='metal',bev=0) for s in (-1,1)]
                    if not burn: p.pane(l-.12,.92,-.02,.92,'window','#a9c4c6')
            if not burn:
                with p.at(0,1.38,.86,0,math.pi/2): p.lathe([[.15,0,'#35323c'],[.15,.06,'#fff0c0'],[.0,.08,'#fff4d0']],10,cap=(False,False),glow=.8)
            with p.at(0,2.72,.72): p.box(1.3,.34,.12,bev=.02,col='#2c2a33' if not burn else '#3a3034',lay='metal'); burn or letters(p,'서대문' if e>0 else '동대문',.23,0,.17,.075,col='#f4e6c0',gap=.12)
            with p.at(0,.40,.86): p.box(1.5,.26,.18,col='#2c2a33',lay='metal',bev=.02)
    nu=10; sag=(lambda v:-.35*math.exp(-((v-.36)/.16)**2)) if burn else (lambda v:0.)
    p.grid(8,nu,lambda u,v:[(2*u-1)*-1.26*(1-.22*abs(2*v-1)**6),2.98+.42*(1-(2*u-1)**2)*(1-.3*abs(2*v-1)**6)+sag(v),(2*v-1)*(L/2+.02)],thick=.08,lay='rust' if burn else 'tin',uvk=(1.4,4),cf=lambda u,v:mix('#6d5a56' if burn else '#8c8892','#4c3f42' if burn else '#a5a0a6',.4+.4*math.sin(u*9+v*13)),ang=40)
    with p.at(0,3.36,0): p.box(.9,.16,1.6,col='#5d5b69',lay='metal',bev=.03)
    p.rod((0,3.5,.3),((0,5.6,-4.2) if not burn else (.9,3.55,-4.0)),.035,.022,5,col='#4a4852',lay='metal')
    if burn: 
        for k in range(5): z=-3.4+k*1.7; p.tube([(-1.1,3.0,z),(0,3.35+sag((z/L)+.5),z),(1.1,3.0,z)],[.04]*3,4,col='#3f3436',lay='rust',out=0)
def trams():
    p=Piece('c_tram',801); tram(p); p.save(ao=1.0,grad=.12)
    p=Piece('c_tram_burnt',802); tram(p,True); p.save(ao=1.0,grad=.16,tint=lambda q,n,c:c*(1-.40*smooth(1.4,2.6,q[1])*(.6+.4*math.sin(q[2]*2.3))))
    p=Piece('c_trampole',803); IRN='#5a6a68'
    with p.at(0,0,0): p.lathe([[.24,0,IRN],[.24,.25,IRN],[.15,.5,IRN],[.12,2.2,IRN],[.10,6.9,IRN],[.13,6.95,IRN],[.0,7.2,IRN]],8,lay='metal')
    p.tube([(0,5.7,0),(1.2,6.25,0),(3.4,6.35,0)],[.05,.045,.035],5,col=IRN,lay='metal'); p.rod((0,6.8,0),(2.6,6.36,0),.018,.018,4,col=IRN,lay='metal'); p.rod((3.1,6.35,0),(3.1,6.0,0),.03,.03,5,col='#d8c8b0',lay='metal')
    p.meta=dict(wire=[[3.1,6.0,0]]); p.save(ao=.6,grad=.14)
    p=Piece('c_postbox',804); RD='#c23a30'
    p.lathe([[.27,0,'#4a4048'],[.27,.14,'#4a4048'],[.235,.16,RD],[.235,1.18,RD],[.30,1.20,RD],[.30,1.27,RD],[.22,1.36,RD],[.0,1.43,RD]],14,lay='metal',cap=(True,False))
    p.plank((-.13,1.02,.245),(.13,1.02,.245),.05,.05,up=(0,0,1),col='#2c2028',bev=0); 
    with p.at(0,.70,.236): p.box(.26,.24,.02,col='#f1e7d2',lay='plain',bev=0); letters(p,'우편',.13,0,.12,.014,col=RD,gap=.10)
    p.save(ao=.5,grad=.12)
def capitol():      # 돔을 얹은 화강암 청사(폭 50 m, 정면 +Z)
    p=Piece('c_capitol',811); W=50.; H=13.
    def bay(x,z,w,ry=0,dark='#3a3440'):
        with p.at(x,0,z,ry):
            p.box(w,2.6,.5,col=GR2,lay='stone',uv=.3); p.box(w,1.1,.5,y=H-1.1,col=GR,lay='stone',uv=.3)
            for s in (-1,1): p.plank((s*w*.36,2.6,0),(s*w*.36,H-1.1,0),w*.28,.5,up=(0,0,1),col=GR,lay='stone',grain=None,bev=0)
            p.pane(w*.46,H-3.7,-.05,2.6,'window',dark,uv=(1,3)); p.box(w*.5,.5,.42,y=6.6,col=GR2,lay='stone',uv=.3,bev=0); p.pane(w*.4,1.5,.27,.6,'window',dark)
    n=7
    for s in (-1,1):
        for i in range(n): bay(s*(8.6+i*2.35),0,2.35)
        with p.at(s*24.2,0,-.2): p.box(3.4,H+1.0,2.4,col=GR3,lay='stone',uv=.3,bev=.05)
    for y,d in ((H,.9),(2.5,.7),(9.0,.62)): p.plank((-W/2,y+.18,0),(W/2,y+.18,0),d,.36,col=GR3,lay='stone',bev=0)
    with p.at(0,H-.3,-5): p.box(W-1.,.4,10.,col='#7b8a88',lay='concrete',uv=.3,bev=0)
    for i in range(24): x=-W/2+1+i*(W-2)/23; p.plank((x,H+.3,.1),(x,H+1.0,.1),.34,.34,up=(0,0,1),col=GR3,lay='stone',grain=None,bev=0)
    p.plank((-W/2,H+1.1,.1),(W/2,H+1.1,.1),.5,.26,col=GR3,lay='stone',bev=0)
    # 가운데: 기둥 현관과 박공
    with p.at(0,0,.3): p.box(15.6,H+1.4,2.2,col=GR,lay='stone',uv=.3,bev=.05)
    for k in range(6): 
        with p.at(-5.5+k*2.2,0,3.4): p.box(1.3,2.8,1.3,col=GR2,lay='stone',uv=.3,bev=.03); p.lathe([[.62,2.8,GR3],[.52,3.3,GR3],[.46,10.6,GR3],[.66,11.0,GR3],[.66,11.3,GR3]],10,lay='stone')
    for k in range(5): q=p.at(-4.4+k*2.2,0,1.44); q.__enter__(); p.pane(1.3,8.4,0,2.3,'window','#39323e',uv=(1,3)); q.__exit__()
    with p.at(0,11.3,2.9): p.box(13.6,1.1,2.6,col=GR3,lay='stone',uv=.3,bev=.04)
    p.add([[-6.9,12.4,4.1],[6.9,12.4,4.1],[0,15.0,4.1],[-6.9,12.4,.2],[6.9,12.4,.2],[0,15.0,.2]],[[0,1,2],[5,4,3],[1,4,5,2],[2,5,3,0]],col=GR3,lay='stone',uv=.3)
    for k in range(5): p.plank((-7.6+k*.3,.16+k*.42,6.6-k*.55),(7.6-k*.3,.16+k*.42,6.6-k*.55),.9,.40,col=GR2,lay='stone',bev=0)
    # 돔
    with p.at(0,0,-5):
        p.box(12.5,3.6,12.5,y=H,col=GR,lay='stone',uv=.3,bev=.08); p.lathe([[5.2,H+3.6,GR3],[5.2,H+4.2,GR3],[4.7,H+4.4,GR],[4.7,H+8.6,GR],[5.2,H+8.8,GR3],[5.2,H+9.4,GR3]],20,lay='stone',tile=8)
        for k in range(12): a=k*T2/12; q=p.at(math.sin(a)*4.72,H+4.9,math.cos(a)*4.72,a); q.__enter__(); p.pane(1.1,3.0,.02,0,'window','#39323e'); q.__exit__()
        CU,CU2='#5f8f86','#7fb0a2'; p.lathe([[4.9,H+9.4,CU],[4.75,H+11.4,CU2],[4.05,H+13.6,CU],[2.8,H+15.3,CU2],[1.3,H+16.2,CU],[1.25,H+16.4,GR3],[1.15,H+18.6,GR3],[1.45,H+18.8,GR3],[1.1,H+19.6,CU],[.2,H+20.5,CU2],[.1,H+22.6,CU2],[.0,H+22.7,CU2]],18,cap=(True,False),lay='tin',tile=8,ang=50)
    for s in (-1,1):
        with p.at(s*24.2,H+1.0,-.2): p.lathe([[1.5,0,GR3],[1.5,.8,GR3],[1.2,1.0,'#5f8f86'],[.7,2.0,'#7fb0a2'],[.0,2.5,'#7fb0a2']],10,cap=(True,False),lay='stone')
        with p.at(s*24.6,0,-10,s*math.pi/2): p.box(20,H,.5,col=GR2,lay='stone',uv=.3)
    p.save(ao=2.6,rays=40,grad=.06,tint=lambda q,n,c:c*(1-.30*max(0,math.sin(q[0]*.5+1.2))*smooth(5,12,q[1])*(1-smooth(14,17,q[1]))))
def ruins():        # 불에 탄 3층 상가: 앞 벽은 남고 지붕과 속은 비었다
    SPEC=[('a',9.6,10.2,3,4,'#b39a8a','plaster','포목점'),('b',7.8,12.6,4,3,BR,'brick','삼화양행'),('c',11.4,8.2,2,5,'#a59c96','stone','대한서림')]
    for i,(nm,W,H,fl,n,c,lay,sg) in enumerate(SPEC):
        p=Piece('c_ruin_'+nm,821+i); R=p.R; s0=R.random(4)*6; top=lambda x:H*(.80+.24*math.sin(x*.62+s0[0])+.09*math.sin(x*2.3+s0[1])); fh=H/fl
        def facade(W,n,top,t=.42,D0=0):
            w=W/n
            for f in range(fl):
                for k in range(n):
                    x=-W/2+(k+.5)*w; y=f*fh; h=min(fh,top(x)-y)
                    if h<.3: continue
                    q=w*.54; shop=f==0; b=0 if shop else fh*.24; hh=fh*(.74 if shop else .50)
                    def pl(x0,y0,ww,hg):
                        hg=min(hg,h-y0)
                        if hg>.06: p.plank((x+x0,y+y0,0),(x+x0,y+y0+hg,0),ww,t,up=(0,0,1),col=j(R,c,.06),lay=lay,grain=None,bev=0)
                    if b: pl(0,0,w,b)
                    for s in (-1,1): pl(s*(q/2+(w-q)/4),b,(w-q)/2,hh)
                    pl(0,b+hh,w,fh-b-hh)
                    if h>b+hh: p.plank((x-q/2-.12,y+b+hh+.02,t/2+.04),(x+q/2+.12,y+b+hh+.02,t/2+.04),.14,.16,col='#c9bfb4',lay='concrete',bev=0)
                    if b and R.random()<.7: q0=x+R.uniform(-.2,.2)*q; p.plank((q0,y+b,-.02),(q0+R.normal(0,.2),y+b+min(hh,h-b)*.95,-.02),.07,.07,up=(0,0,1),col='#33292c',bev=0)
                if f<fl-1: p.plank((-W/2,y+fh,t/2+.05),(W/2,y+fh,t/2+.05),.16,.22,col='#c9bfb4',lay='concrete',bev=0) if top(-W/2)>y+fh and top(W/2)>y+fh else None
        D=5.6; q=p.at(0,0,D/2); q.__enter__(); facade(W,n,top); q.__exit__()
        for s in (-1,1):
            with p.at(s*(W/2-.2),0,0,s*math.pi/2): facade(D,2,lambda x,s=s:top(s*W/2)*(.86-.10*x*s))
        with p.at(0,0,-D/2+.4): facade(W,max(2,n-1),lambda x:top(-x)*.72)
        with p.at(0,0,D/2-.6): p.pane(W-.7,min(H*.62,fh*fl*.7),0,.2,'plain','#2d2530')
        for f in range(1,fl): y=f*fh; p.grid(6,3,lambda u,v,y=y:[(2*u-1)*(W/2-.4),y-.25-1.1*max(0,math.sin(u*5+s0[2]+y))*v,D/2-.4-(D-1.4)*v*(.55+.45*math.sin(u*7+s0[3]))],col='#6f5f60',lay='concrete',uvk=(3,2),closed=False)
        with p.at(0,fh*.80,D/2+.26): p.box(W*.62,.86,.10,bev=.02,col='#e8dcc4' if i!=1 else '#3f5a78',lay='wood',uv=.6); letters(p,sg,.56,0,.43,.06,col='#31283a' if i!=1 else '#f1e7d2',gap=.14)
        for k in range(16):
            a=R.uniform(-W/2,W/2); z=D/2+R.uniform(-.4,2.2); s=R.uniform(.22,.62)
            with p.at(a,-.05,z,R.random()*3,R.normal(0,.35),R.normal(0,.35)): p.box(s*1.5,s*.7,s,bev=0,jit=.07,col=j(R,[c,CO,CO3][k%3],.14),lay=lay if k%3==0 else 'concrete',uv=.6)
        for k in range(3): a=R.uniform(-W/3,W/3); p.plank((a,.1,D/2+1.2),(a+R.normal(0,1.4),2.0+R.random()*1.6,D/2-.6),.18,.18,col='#443335',bev=0)
        p.save(ao=2.0,rays=40,grad=.06,tint=lambda q,n,c,H=H:c*(1-.46*smooth(.35,.95,q[1]/H)*(.55+.45*math.sin(q[0]*1.7+q[1]*.6))))
def barr():          # 가마니와 모래주머니로 길을 막은 진지 (폭 5 m)
    from k_camp import bagrow
    p=Piece('c_barricade',841); R=p.R
    for r in range(4):
        for k in range(6-(r%2)): x=-2.35+(k+.5*(r%2))*.94; q=p.at(x+R.normal(0,.04),r*.34,R.normal(0,.05),R.normal(0,.08)); q.__enter__(); p.blob(.52,.21,.36,8,5,noise=.10,col=j(R,'#c6ab74',.10),lay='thatch' if (k+r)%3 else 'burlap'); q.__exit__()
    for k in range(5): x=-2.0+k*1.0; q=p.at(x,.0,.62+R.normal(0,.06),R.normal(0,.1)); q.__enter__(); p.blob(.50,.20,.34,8,5,noise=.10,col=j(R,'#b99c66',.10),lay='burlap'); q.__exit__()
    p.plank((-2.4,1.40,.1),(-.4,1.62,.2),.22,.08,col=W2); p.plank((1.0,.2,.9),(2.3,1.7,-.2),.18,.10,col=W1); p.rod((.6,.3,1.0),(-.5,1.9,.2),.05,.05,6,col=W2,lay='bark')
    p.save(ao=.9,grad=.14)
ALL=dict(trams=trams,capitol=capitol,ruins=ruins,barr=barr)
if __name__=='__main__': build('city',[ALL[k] for k in (sys.argv[1:] or ALL)])
