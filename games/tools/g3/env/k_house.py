# 마을 집: 초가집, 기와집, 돌담, 장독대, 우물, 볏가리, 정자, 빨랫줄 … 앞은 +Z
from mk import *
from k_camp import j, W1, W2, W3, DK, ROPE, IR, IR2
TH,TH2,TH3='#c9a262','#a87c48','#e0be84'; MUD,MUD2='#c3a07a','#a98463'; PL='#e6dcc8'; ST,ST2='#9a8f99','#7e7480'; TM='#6d4a37'; GI,GI2='#5b6071','#7b8193'; PAPER='#f1e7cc'
sg=lambda a,p: math.copysign(abs(a)**p,a)
# 이엉 지붕: 둥글게 부푼 우진각. W,D = 처마까지 크기, y0 = 처마 높이, H = 용마루까지
def thatch(p,W,D,y0,H,a=None,n=26,nr=4,th=.26,wall=None,rope=True,sag=.0,c=TH,c2=TH2,skip=None,pw=1.75):
    a=max(.05,W/2-D*.42) if a is None else a; ph=p.R.random()*6; th0=np.arange(n)/n*2*np.pi+math.pi/n
    def P(r,t):
        ox=W/2*sg(math.cos(t),.52); oz=D/2*sg(math.sin(t),.52); rx=a*sg(math.cos(t),.8); w=1+.018*math.sin(t*7+ph)*r; y=y0+H*(1-r**pw)-sag*math.exp(-(ox*r/W*3)**2)*(1-r)+.05*math.sin(t*5+ph)*r*(1-r)*2; return np.array([rx+(ox-rx)*r*w,y,oz*r*w])
    rs=[0]+[((k+1)/nr)**.86 for k in range(nr)]; V=[];F=[];U=[];C=[]
    for r in rs: V+= [P(r,t) for t in th0]
    ol=[P(1,t) for t in th0]; V+=[[q[0]*.985,q[1]-th,q[2]*.98] for q in ol]; k_=.80; V+=[[q[0]*k_,q[1]-th*.45,q[2]*k_] for q in ol]
    per=np.cumsum([0]+[np.linalg.norm(ol[(i+1)%n]-ol[i]) for i in range(n)]); sl=math.hypot(D/2,H); T=[]
    for i in range(len(rs)+1):
        for q in range(n):
            if skip and skip(i,q): continue
            A=i*n+q; B=i*n+(q+1)%n; f=[A,A+n,B+n,B]
            if i==0 and abs(V[A][0]-V[B][0])+abs(V[A][2]-V[B][2])<1e-4: f=[A,A+n,B+n]
            v0,v1=(rs[i]*sl*.42,rs[i+1]*sl*.42) if i<len(rs)-1 else (0,.10); u0,u1=per[q]*.30,per[q+1]*.30; uv={A:(u0,v0),A+n:(u0,v1),B+n:(u1,v1),B:(u1,v0)}
            m=.5+.5*math.sin(q*2.7+i*1.3+ph); c_=mix(c,c2,.10+.30*m+.22*(i==len(rs)-2)) if i<len(rs)-1 else (mix(TH3,c,.25+.3*m) if i==len(rs)-1 else mul(c2,.55)); F.append(f); U.append(np.array([uv[z] for z in f])); C.append(c_); 
    p.add(V,F,uvs=U,cols=C,lay='thatch',ang=62,closed=False,vary=0,uv=1)
    with p.at(0,y0+H-.05,0): p.blob(a+.35,.15,.26,10,3,pw=.8,noise=.06,col=mix(c,c2,.55),lay='thatch',uv=.8)     # 용마름
    if rope:
        for t in ([.25,.5,.75] if W<5 else [.17,.34,.5,.66,.83]):
            q=math.pi*t; L=[P(r,q)+[0,.02,0] for r in (1,.8,.55,.3,.08)]+[P(r,-q)+[0,.02,0] for r in (.08,.3,.55,.8,1)]; p.ribbon(L,.05,up=[[0,1,.5]]*5+[[0,1,-.5]]*5,col=mul(ROPE,.72))
        for r in (.42,.78): L=[P(r,t)+[0,.022,0] for t in th0]; L.append(L[0]); p.ribbon(L,.045,up=[0,1,0],col=mul(ROPE,.72))
    return P
# 벽: 네 벽을 기둥과 칸으로. front=[...] 칸 종류. 앞뒤 칸 수가 같다
def walls(p,W,D,H,y,front,back=None,side=('mud',),fill='mud',col=MUD,post=.15,tc=TM):
    n=len(front); lay={'mud':'mud','plaster':'plaster'}[fill]
    def bay(kind,w,h):
        t=.10
        if kind=='open': return
        if kind=='mud' or kind=='low':
            p.box(w,h if kind=='mud' else h*.45,t,col=col,lay=lay,uv=.45,vary=.08); 
            if kind=='mud' and w>1.2: p.box(w,.08,t+.03,y=h*.5,col=tc,lay='wood',uv=.7)
        elif kind in('door','door2'):
            p.box(w,.16,t,col=col,lay=lay,uv=.45); p.box(w,h*.16,t,y=h*.84,col=col,lay=lay,uv=.45); dw=min(w*.94,1.7); s=(w-dw)/2
            for q in (-1,1):
                if s>.06:
                    with p.at(q*(w/2-s/2),0,0): p.box(s,h,t,col=col,lay=lay,uv=.45)
            p.pane(dw,h*.70,.055,.15,'lattice',PAPER,uv=(2,1) if dw>1.1 else (1,1)); p.pane(dw,h*.70,-.03,.15,'plain','#d8c9a6')
            for q in (-1,0,1): p.plank((q*dw/2,.13,.07),(q*dw/2,h*.86,.07),.07 if q else .045,.05,up=(0,0,1),col=tc,bev=0)
            for yy in (.13,h*.86): p.plank((-dw/2-.04,yy,.07),(dw/2+.04,yy,.07),.07,.06,up=(0,0,1),col=tc,bev=0)
        elif kind=='window':
            p.box(w,h*.42,t,col=col,lay=lay,uv=.45); p.box(w,h*.22,t,y=h*.78,col=col,lay=lay,uv=.45); dw=min(w*.6,.95); s=(w-dw)/2
            for q in (-1,1):
                with p.at(q*(w/2-s/2),h*.42,0): p.box(s,h*.36,t,col=col,lay=lay,uv=.45)
            p.pane(dw,h*.36,.04,h*.42,'lattice',PAPER)
            for yy in (h*.41,h*.79): p.plank((-dw/2-.06,yy,.065),(dw/2+.06,yy,.065),.07,.06,up=(0,0,1),col=tc,bev=0)
            for q in (-1,1): p.plank((q*dw/2,h*.41,.06),(q*dw/2,h*.79,.06),.06,.05,up=(0,0,1),col=tc,bev=0)
        elif kind=='plank':
            m=max(3,round(w/.3)); 
            for q in range(m): x=-w/2+(q+.5)*w/m; p.plank((x,0,0),(x,h,p.R.normal(0,.01)),w/m*.97,.07,up=(0,0,1),col=j(p.R,'#8f6b50',.14),bev=0)
            for yy in (h*.22,h*.75): p.plank((-w/2,yy,.06),(w/2,yy,.06),.10,.05,up=(0,0,1),col=tc,bev=0)
        elif kind=='kitchen':
            m=2; dw=min(1.25,w*.8); s=(w-dw)/2
            for q in (-1,1):
                with p.at(q*(w/2-s/2),0,0): p.box(s,h,t,col=col,lay=lay,uv=.45)
            p.box(w,h*.14,t,y=h*.86,col=col,lay=lay,uv=.45); p.pane(dw,h*.86,-.02,0,'plain','#2c2026')
            with p.at(-dw/2,0,.04,-.9): 
                for q in range(2): p.plank((q*dw*.24+dw*.12,.04,0),(q*dw*.24+dw*.12,h*.84,0),dw*.235,.05,up=(0,0,1),col=j(p.R,'#8a664b',.12),bev=0)
            with p.at(dw/2,0,.04,.35): 
                for q in range(2): p.plank((-q*dw*.24-dw*.12,.04,0),(-q*dw*.24-dw*.12,h*.84,0),dw*.235,.05,up=(0,0,1),col=j(p.R,'#8a664b',.12),bev=0)
    with p.at(0,y,0):
        w=W/n
        for i,k in enumerate(front):
            with p.at(-W/2+(i+.5)*w,0,D/2): bay(k,w-post*.8,H)
        for i,k in enumerate(back or ['mud']*n):
            with p.at(W/2-(i+.5)*w,0,-D/2,math.pi): bay(k,w-post*.8,H)
        m=len(side); d=D/m
        for s in (-1,1):
            for i,k in enumerate(side):
                with p.at(s*W/2,0,s*(D/2-(i+.5)*d),s*math.pi/2): bay(k,d-post*.8,H)
        for i in range(n+1):
            for s in (-1,1): 
                with p.at(-W/2+i*w,-.02,s*D/2): p.box(post,H+.04,post,bev=.018,col=j(p.R,tc,.1),grain=.7)
        for i in range(1,m):
            for s in (-1,1): 
                with p.at(s*W/2,-.02,-D/2+i*d): p.box(post,H+.04,post,bev=.018,col=j(p.R,tc,.1),grain=.7)
        for s in (-1,1): p.plank((-W/2-.18,H+.06,s*D/2),(W/2+.18,H+.06,s*D/2),post,.17,col=tc,bev=.015); p.plank((s*W/2,H+.06,-D/2-.1),(s*W/2,H+.06,D/2+.1),post,.17,col=tc,bev=.015)
def base(p,W,D,h=.34,m=.45,step=None):
    p.box(W+m*2,h+.4,D+m*2,bev=.05,y=-.4,taper=(.985,.985),col=ST,lay='stone',uv=.42,vary=.02)
    if step is not None:
        with p.at(step,0,D/2+m+.22): p.box(1.0,.20,.46,bev=.05,col='#a89ca4',lay='rockh',uv=.5)
def maru(p,x0,x1,z0,z1,y):
    n=max(3,round((z1-z0)/.26)); 
    for k in range(n): z=z0+(k+.5)*(z1-z0)/n; p.plank((x0,y,z),(x1,y+p.R.normal(0,.006),z),(z1-z0)/n*.97,.07,col=j(p.R,'#a87c55',.12),bev=0)
    for x in np.linspace(x0+.08,x1-.08,max(2,round((x1-x0)/1.6))): p.rod((x,y-.45,z1-.1),(x,y-.02,z1-.1),.06,n=5,col=TM)
    p.plank((x0,y-.06,z1-.02),(x1,y-.06,z1-.02),.12,.05,up=(0,0,1),col=TM,bev=0)
def chimney(p,h=1.9,c='#a88a70'):
    p.lathe([[.34,-.2,mul(c,.8)],[.31,.2,c],[.26,h*.75,c],[.29,h*.78,ST],[.27,h*.84,ST]],8,lay='stone',cap=(False,True),tile=2); p.lathe([[.17,h*.82,'#6b4334'],[.20,h*.95,'#7d4f3b'],[.16,h*1.06,'#6b4334'],[.12,h*1.05,'#2c2026']],8)
def hang(p,x0,x1,y,z,kind):       # 처마 밑에 말리는 것: 고추, 옥수수, 시래기
    n=max(3,round((x1-x0)/.26))
    for k in range(n):
        x=x0+(k+.5)*(x1-x0)/n; 
        if kind=='corn': 
            for s in (-1,1): p.rod((x+s*.05,y,z),(x+s*.09,y-.27,z+.03),.045,.02,n=5,col=j(p.R,'#e6b53e',.1))
        elif kind=='pepper': 
            for q in range(4): p.rod((x+p.R.normal(0,.03),y-.07*q,z+.02),(x+p.R.normal(0,.06),y-.07*q-.13,z+.05),.028,.006,n=4,col=j(p.R,'#c0342a',.15))
        else: p.rod((x,y,z),(x+p.R.normal(0,.03),y-.42,z+.02),.03,.09,n=5,col=j(p.R,'#7f8a48',.2))
    p.plank((x0-.05,y+.02,z),(x1+.05,y+.02,z),.03,.03,col=ROPE,bev=0)
def choga():
    p=Piece('choga0',201); base(p,6.6,3.4,.36,.5,-.2); walls(p,6.6,3.4,2.0,.36,['kitchen','door','door'],side=('mud','mud')); maru(p,-1.05,3.3,1.72,2.35,.78); thatch(p,8.6,5.7,2.42,1.75); hang(p,1.2,2.9,2.30,1.86,'pepper'); 
    with p.at(-3.9,.0,-.9): chimney(p,2.1)
    for k in range(9): p.rod((-3.75+p.R.normal(0,.02),.42+.15*(k//3),.2+.17*(k%3)),(-3.35,.44+.15*(k//3),.2+.17*(k%3)),.075,n=5,col=j(p.R,W1,.2),lay='bark')
    p.save(ao=2.2,grad=.12)
    p=Piece('choga1',202); base(p,4.6,3.0,.30,.45,.9); walls(p,4.6,3.0,1.95,.30,['kitchen','door']); maru(p,.0,2.3,1.52,2.05,.68); thatch(p,6.5,5.1,2.30,1.65,n=22); hang(p,.4,1.9,2.18,1.64,'corn')
    with p.at(2.85,0,-.8): chimney(p,1.9)
    p.save(ao=2.2,grad=.12)
    # ㄱ자 집
    p=Piece('choga2',203); base(p,7.4,3.3,.36,.45,.2); walls(p,7.4,3.3,2.05,.36,['window','door','door','mud'],side=('mud','mud')); thatch(p,9.2,5.4,2.46,1.75); 
    with p.at(-2.6,0,3.3,math.pi/2): base(p,3.6,2.9,.36,.40); walls(p,3.6,2.9,1.9,.36,['door','plank'],side=('mud','mud')); thatch(p,5.4,4.7,2.26,1.45,n=20)
    maru(p,-.9,1.85,1.67,2.3,.78); hang(p,-.6,1.6,2.34,1.82,'greens'); p.save(ao=2.4,grad=.12)
    # 헛간: 앞이 트인 외양간
    p=Piece('barn',204); base(p,4.2,2.6,.12,.25); walls(p,4.2,2.6,1.9,.12,['open','open'],['mud','plank'],side=('mud',)); thatch(p,5.6,4.2,2.10,1.25,n=20); 
    with p.at(-1.0,.12,-.5): p.blob(.85,.55,.6,8,4,noise=.2,y=.35,col=TH3,lay='thatch',uv=.7)
    with p.at(1.1,.12,-.8): p.box(1.3,.5,.5,bev=.03,col=W1,lay='wood',uv=1.2)
    p.rod((.2,.7,1.25),(2.0,.72,1.25),.05,n=5,col=W2); p.save(ao=2,grad=.14)
    # 불탄 집: 벽 일부, 그을린 기둥과 서까래, 주저앉은 지붕
    p=Piece('choga_burnt',205); base(p,6.2,3.4,.32,.45); B='#3a2b2c'; 
    for x,z,h,w in ((-2.1,-1.7,1.9,2.0),(-.2,-1.7,1.2,1.8),(1.9,-1.7,.7,2.2),(-3.1,-.6,1.6,0),(3.1,-.8,.9,0),(2.2,1.7,.8,1.6)):
        with p.at(x,.32,z,0 if w else math.pi/2): p.box(w or 1.9,h,.14,taper=(.72,1),jit=.05,bev=.02,col=mix(MUD2,B,.45),lay='mud',uv=.45)
    for x,z,h in ((-3.1,-1.7,2.3),(-1.0,-1.7,2.1),(1.0,-1.7,1.6),(3.1,-1.7,1.3),(-3.1,1.7,1.9),(-1.0,1.7,1.2),(3.1,1.7,1.5)): p.rod((x,.2,z),(x+p.R.normal(0,.08),.32+h,z+p.R.normal(0,.08)),.10,.05,n=6,col=j(p.R,B,.2),lay='bark')
    for a,b in (((-3.3,2.5,-1.7),(-.6,2.3,-1.6)),((-3.0,2.2,-1.8),(-1.0,.5,1.4)),((-1.5,2.3,-1.7),(.6,.45,1.2)),((.4,1.9,-1.7),(2.0,.4,.9)),((-3.4,2.0,1.6),(-2.2,2.5,-1.7)),((1.2,.45,1.3),(3.6,.5,-.2))): p.rod(a,b,.085,.06,n=6,col=j(p.R,B,.25),lay='bark')
    with p.at(.9,.25,-.1,.3,.05,.12): p.blob(2.1,.42,1.25,12,4,noise=.32,y=.2,col='#4c3a35',lay='thatch',uv=.6)
    with p.at(-2.2,.25,.3,.9): p.blob(1.0,.30,.8,9,4,noise=.35,y=.1,col='#5a4438',lay='thatch',uv=.6)
    p.save(ao=1.6,grad=.05,tint=lambda q,n,c:c*(1-.28*smooth(.2,2.2,q[1])))
# 기와지붕(팔작): 앞뒤 물매는 오목하게, 추녀 끝은 들린다
def giwa(p,W,D,y0,H,gab=.50,up=.34,nu=12,nv=5,col=GI,ends=True,ridge=.30,hip=True,face='plaster'):
    L1=W/2-D*.24 if hip else W/2; q=lambda v: L1+(W/2-L1)*max(0,(v-gab)/(1-gab)); Y=lambda v: y0+H*(1-v)**1.32
    def lift(u,v): return up*abs(2*u-1)**3*v*v
    sl=math.hypot(D/2,H)
    for s in (1,-1):
        def fn(u,v,s=s): x=(2*u-1)*q(v)*s; return [x,Y(v)+lift(u,v),s*(D/2*v+ .16*abs(2*u-1)**3*v*v)]
        p.grid(nu,nv,fn,thick=.15,uvk=(W*.80,sl*.62),lay='giwa',cf=lambda u,v:mix(col,GI2,.25+.35*v),ang=50)
    if hip:
        for s in (1,-1):
            def fs(u,v,s=s): V=gab+(1-gab)*v; return [s*(q(V)+.16*abs(2*u-1)**3*v*v),Y(V)+lift(u,V),-(2*u-1)*D/2*V*s]
            p.grid(6,3,fs,thick=.15,uvk=(D*.80,sl*.31),lay='giwa',cf=lambda u,v:mix(col,GI2,.25+.35*v),ang=50)
    for s in (1,-1):     # 합각
        x=s*(L1-.28); g=gab if hip else .93; z=D/2*g; m=5; pts=[[x,Y(g)-.05,z],[x,Y(g)-.05,-z]]+[[x,Y(k/m*g)-.10,-D/2*k/m*g] for k in range(m-1,-1,-1)]+[[x,Y(k/m*g)-.10,D/2*k/m*g] for k in range(1,m)]; p.add(pts,[list(range(len(pts)))[::(-1 if s>0 else 1)]],col=PL if face=='plaster' else '#8f6b50',lay=face,uv=.5,closed=False,out=0)
    def rib(P0,w,h,c=mul(GI,.86)):      # 마루: 기와를 쌓은 두툼한 띠
        P0=np.array(P0,float); m=len(P0); T=np.gradient(P0,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; X=np.cross(T,[0,1.,0]); X/=np.linalg.norm(X,axis=1)[:,None]+1e-9; V=[];F=[];C=[]
        for i in range(m): V+=[P0[i]-X[i]*w/2,P0[i]+X[i]*w/2,P0[i]+X[i]*w*.5+[0,h*.62,0],P0[i]+X[i]*w*.30+[0,h,0],P0[i]-X[i]*w*.30+[0,h,0],P0[i]-X[i]*w*.5+[0,h*.62,0]]
        for i in range(m-1):
            for k in range(6): a,b=i*6+k,i*6+(k+1)%6; F.append([a,b,b+6,a+6]); C.append(c if k in(2,3,4) else mix(c,PL,.55) if k in (1,5) else mul(c,.6))
        F+= [[0,5,4,3,2,1],[(m-1)*6+k for k in range(6)]]; C+=[GI2,GI2]; p.add(V,F,cols=C,lay='plain',ang=40)
    n=9; e=L1+.10; rib([[(2*k/(n-1)-1)*e,Y(0)-.05+.24*abs(2*k/(n-1)-1)**3,0] for k in range(n)],.30,ridge)
    for sx in (1,-1):
        for sz in (1,-1):
            rib([[sx*(L1-.05),Y(v*gab)+.02,sz*D/2*v*gab] for v in np.linspace(.0,1,5)] if hip else [[sx*(L1-.12),Y(v)+lift(1,v)+.02,sz*D/2*v] for v in np.linspace(0,.97,6)],.20,.17)
            if hip: rib([[sx*(q(v)+.16*(((v-gab)/(1-gab))**2)),Y(v)+lift(1,v)+.02,sz*(D/2*v+.16*v*v)] for v in np.linspace(gab,.985,5)],.20,.17)
    # 서까래 끝
    for s in (1,-1):
        m=max(5,round(W/.62))
        for k in range(m): x=-W/2+.45+k*(W-.9)/(m-1); p.rod((x,y0-.02+up*abs(x/W*2)**3*.7,s*(D/2-.12)),(x,y0+.30,s*(D/2-1.0)),.055,n=5,col='#8a5a42')
def giwas():
    p=Piece('giwa0',211); base(p,7.6,3.8,.45,.5,.0); walls(p,7.6,3.8,2.2,.45,['window','door','door','window'],side=('mud','mud'),fill='plaster',col=PL,tc='#6a4334'); maru(p,-1.9,1.9,1.92,2.55,.92); giwa(p,9.9,6.0,2.75,1.75); p.save(ao=2.4,grad=.10)
    p=Piece('giwa1',212); base(p,5.4,3.4,.40,.42,-1.2); walls(p,5.4,3.4,2.1,.40,['door','door','window'],fill='plaster',col=PL,tc='#6a4334'); giwa(p,7.4,5.4,2.6,1.55,nu=10); p.save(ao=2.2,grad=.10)
    # 솟을대문
    p=Piece('gatehouse',213); base(p,3.6,1.9,.22,.2)
    for x in (-1.25,1.25): 
        for z in (-.6,.6): p.rod((x,.2,z),(x,3.0,z),.12,n=7,col='#6a4334',lay='wood')
    for s in (-1,1):
        with p.at(s*1.6,.22,0): p.box(.6,2.4,.16,col=PL,lay='plaster',uv=.5)
        with p.at(s*1.12,.22,.1,-s*1.05): 
            with p.at(-s*.52,0,0): p.box(1.02,2.25,.07,bev=.01,col='#8f5f42',lay='gate',uv=.44)
    p.plank((-1.7,2.75,.0),(1.7,2.75,0),.26,.24,col='#6a4334'); giwa(p,4.9,3.2,3.05,1.05,hip=False,nu=8,nv=4,up=.22); p.save(ao=1.6,grad=.10)
def fences():
    def cap(p,L,y,w=.62):      # 담장 위 기와
        for s in (1,-1): p.grid(4,1,lambda u,v,s=s:[(2*u-1)*L/2*s,y+.20*(1-v),s*w/2*v],thick=.07,uvk=(L*.8,.32),lay='giwa',cf=lambda u,v:mix(GI,GI2,.3),ang=50)
        p.rod((-L/2,y+.20,0),(L/2,y+.20,0),.075,n=6,col=mul(GI,.8))
    def stones(p,L,h,w,top=None,uv=.52):
        n=8; V=[]; 
        for i in range(n+1):
            x=-L/2+L*i/n; H=(top(i/n) if top else h)*(1+p.R.normal(0,.03)); a=w/2*(1+p.R.normal(0,.05)); V+=[[x,-.3,a*1.12],[x,H*.55,a*1.02],[x,H,a*.78],[x,H,-a*.78],[x,H*.55,-a*1.02],[x,-.3,-a*1.12]]
        F=[];U=[]
        for i in range(n):
            for k in range(5): A=i*6+k; F.append([A,A+6,A+7,A+1]); q=[0,.7,1.2,1.5,2.0,2.7][k:k+2]; u0,u1=L*i/n*uv,L*(i+1)/n*uv; U.append(np.array([[u0,q[0]*uv],[u1,q[0]*uv],[u1,q[1]*uv],[u0,q[1]*uv]]))
        F+=[[5,4,3,2,1,0],[n*6+k for k in range(6)]]; U+=[None,None]; p.add(V,F,uvs=U,lay='stone',col='#a59aa0',ang=40,uv=uv)
    for i in range(2):
        p=Piece('doldam'+str(i),221+i); stones(p,3.2,1.15,.52); 
        for k in range(7): 
            with p.at(-1.4+k*.46+p.R.normal(0,.05),1.10,p.R.normal(0,.04),p.R.random()*3): p.blob(.26,.13,.22,6,3,noise=.2,y=.08,col=j(p.R,'#aaa0a6',.13),lay='rockh')
        p.save(ao=.8)
    p=Piece('doldam_broken',223); stones(p,3.2,1.1,.52,top=lambda u:1.1 if u<.35 else (.32 if u>.62 else 1.1-.78*(u-.35)/.27)); 
    for k in range(9): 
        with p.at(p.R.uniform(-.1,1.6),.02,p.R.uniform(-.75,.75),p.R.random()*3): p.blob(.22*p.R.uniform(.6,1.2),.13,.18,6,3,noise=.2,y=.06,col=j(p.R,'#aaa0a6',.13),lay='rockh')
    p.save(ao=.8)
    p=Piece('mudwall',224); p.box(3.2,.45,.50,y=-.2,bev=.03,col=ST,lay='stone',uv=.5); p.box(3.2,1.25,.40,y=.25,bev=.02,taper=(1,.86),col=MUD,lay='mud',uv=.5)
    for s in (1,-1): p.grid(6,2,lambda u,v,s=s:[(2*u-1)*1.62*s,1.78-.30*v**1.3+.02*math.sin(u*19+s),s*.46*v],thick=.10,uvk=(1.3,.5),lay='thatch',cf=lambda u,v:mix(TH,TH2,.2+.4*v),ang=60)
    p.save(ao=.9)
    p=Piece('tilewall',225); p.box(3.2,.6,.52,y=-.2,bev=.03,col=ST,lay='stone',uv=.5); p.box(3.2,1.35,.38,y=.40,bev=.02,col=PL,lay='plaster',uv=.5); cap(p,3.3,1.76); p.save(ao=.9)
    # 싸리 울타리와 사립문
    def twigs(p,L,h=1.35,n=34):
        for k in range(n): x=-L/2+(k+.5)*L/n; p.rod((x,-.1,p.R.normal(0,.02)),(x+p.R.normal(0,.05),h*p.R.uniform(.86,1.1),p.R.normal(0,.04)),.034,.014,n=3,col=j(p.R,'#8d6a4c',.22),out=0)
        for y in (.35,1.0): p.plank((-L/2,y,.05),(L/2,y+.02,.05),.06,.045,up=(0,0,1),col=W2,bev=0); p.plank((-L/2,y,-.05),(L/2,y+.02,-.05),.06,.045,up=(0,0,1),col=W2,bev=0)
        for x in (-L/2,0,L/2): p.rod((x,-.2,0),(x,h*1.08,0),.055,n=6,col=W2,lay='bark')
    p=Piece('twigfence',226); twigs(p,3.0); p.save(ao=.5)
    p=Piece('twiggate',227); 
    for s in (-1,1): p.rod((s*1.15,-.2,0),(s*1.15,2.15,0),.08,n=6,col=W2,lay='bark')
    p.rod((-1.35,2.05,0),(1.35,2.08,0),.06,n=6,col=W2,lay='bark')
    with p.at(-1.1,0,0,-.7): 
        with p.at(.52,0,0): twigs(p,1.0,1.4,11)
    with p.at(1.1,0,0,.5): 
        with p.at(-.52,0,0): twigs(p,1.0,1.4,11)
    p.save(ao=.5)
def yard():
    def pot(p,k,c='#7d4f3b'): p.lathe([[.17*k,0,mul(c,.6)],[.31*k,.18*k,mul(c,.86)],[.375*k,.40*k,c],[.35*k,.58*k,mul(c,.95)],[.27*k,.70*k,mul(c,.75)],[.30*k,.74*k,mul(c,1.15)],[.31*k,.78*k,mul(c,1.2)],[.07*k,.86*k,mul(c,1.1)],[.05*k,.91*k,mul(c,1.3)],[0,.92*k,mul(c,1.3)]],10,cap=(False,False),ang=60)
    p=Piece('jangdok',231); p.box(2.9,.55,1.9,bev=.05,y=-.25,col=ST,lay='stone',uv=.5)
    for x,z,k,c in ((-.95,-.45,1.25,'#6b4234'),(-.1,-.5,1.35,'#7d4f3b'),(.85,-.45,1.2,'#5f3c32'),(-1.0,.35,.85,'#8a5a42'),(-.35,.32,.9,'#6b4234'),(.3,.38,.7,'#7d4f3b'),(.95,.32,.8,'#8a5a42')):
        with p.at(x,.30,z): pot(p,k,c)
    p.save(ao=.7,grad=.05)
    p=Piece('haystack',232); p.lathe([[1.15,-.1,TH2],[1.35,.35,TH],[1.42,.95,TH],[1.15,1.7,TH3],[.55,2.45,TH],[.10,2.9,TH2]],12,lay='thatch',tile=4,ang=60,cap=(False,True)); p.rod((0,2.6,0),(.05,3.4,.02),.05,.03,n=5,col=W2)
    for r,y in ((1.44,1.0),(1.05,1.86)): p.ribbon([[math.cos(a)*r*1.01,y,math.sin(a)*r*1.01] for a in np.linspace(0,2*np.pi,17)],.07,up=[[math.cos(a),0,math.sin(a)] for a in np.linspace(0,2*np.pi,17)],col=mul(ROPE,.65))
    p.save(ao=1.2)
    p=Piece('strawpile',233)
    for x,z,y,r in ((-.5,0,0,0),(.45,.1,0,.4),(-.05,-.05,.48,-.3),(.0,.55,0,1.4)):
        with p.at(x,y+.26,z,r): p.tube([(-.55,0,0),(-.2,.02,0),(.2,.02,0),(.55,0,0)],[.30,.24,.24,.32],8,col=j(p.R,TH3,.12),lay='thatch',ulen=.6); p.lathe([[.25,-.02,mul(ROPE,.6)],[.25,.02,mul(ROPE,.6)]],8) if 0 else None
    p.save(ao=.7)
    def ring(p,r=.78,h=.78): 
        p.lathe([[r*1.12,-.2,ST2],[r*1.10,.1,ST],[r*1.05,h*.9,ST],[r*1.0,h,'#b3a8ae'],[r*.76,h,'#a89ca4'],[r*.72,h*.9,ST2],[r*.70,.0,'#3f3848']],14,lay='stone',tile=5,cap=(False,False),ang=45); p.lathe([[r*.72,.22,'#3d5f78'],[.0,.22,'#5b86a0']],12,cap=(False,False),closed=False,out=0)
    p=Piece('well',234); ring(p); p.save(ao=1.)
    p=Piece('well_roof',235); ring(p)
    for x in (-1.0,1.0): p.rod((x,-.2,0),(x,2.35,0),.08,n=6,col=TM,lay='bark')
    p.rod((-1.05,1.75,0),(1.05,1.75,0),.07,n=7,col=W1); p.rod((0,1.72,0),(.02,1.05,.02),.018,n=4,col=ROPE); 
    with p.at(.02,.75,.02): p.lathe([[.14,0,W2],[.18,.28,W1],[.16,.28,DK],[.13,.04,DK]],9,lay='wood'); p.rod((-.17,.28,0),(.17,.28,0),.015,n=4,col=IR)
    thatch(p,2.9,2.1,2.25,.75,n=16,nr=3,th=.16,rope=False)
    with p.at(1.35,0,.9): p.lathe([[.16,0,W2],[.21,.30,W1],[.185,.30,DK],[.15,.05,DK]],9,lay='wood')
    p.save(ao=1.2)
    p=Piece('woodpile',236)
    for y in range(5):
        for k in range(7-(y%2)): x=-.98+k*.32+(y%2)*.16; p.tube([(x,.16+y*.27,-.42+p.R.normal(0,.03)),(x,.16+y*.27,.42+p.R.normal(0,.03))],.155*p.R.uniform(.85,1.05),6,col=j(p.R,W2,.2),lay='bark')
    for s in (-1,1): p.rod((s*1.22,-.1,.2),(s*1.22,1.5,.2),.05,n=5,col=W2); p.rod((s*1.22,-.1,-.2),(s*1.22,1.5,-.2),.05,n=5,col=W2)
    p.save(ao=.6)
    jige()
    p=Piece('millstone',238); p.lathe([[.55,-.1,ST2],[.55,.25,ST],[.42,.30,ST]],12,lay='rockh'); p.lathe([[.36,.30,'#aea2aa'],[.36,.50,'#b8adb2'],[.0,.52,'#b8adb2']],12,lay='rockh',cap=(False,False)); p.rod((.30,.5,0),(.30,.78,0),.03,n=5,col=W1); p.save(ao=.5)
    p=Piece('mortar_stone',239); p.lathe([[.34,-.05,ST2],[.40,.25,ST],[.46,.58,'#aea2aa'],[.34,.60,'#b8adb2'],[.12,.30,ST2]],11,lay='rockh',cap=(False,True)); p.rod((.1,.35,0),(.75,1.45,.1),.05,.07,n=6,col=W1); p.save(ao=.5)
    p=Piece('scarecrow',240); p.rod((0,-.2,0),(0,1.9,0),.045,n=6,col=W2); p.rod((-.85,1.35,0),(.85,1.40,0),.04,n=6,col=W2); p.lathe([[.50,.62,'#cfc4ae'],[.36,1.0,'#e2d9c6'],[.26,1.45,'#e8dfcc'],[.08,1.5,'#d8cdb8']],9,lay='canvas',cap=(False,True)); 
    for s in (-1,1): p.rod((s*.16,1.36,0),(s*.82,1.34,0),.11,.15,n=7,col='#ded4c0',lay='canvas')
    p.lathe([[.05,1.52,'#dcbf8c'],[.16,1.60,'#dcbf8c'],[.17,1.78,'#dcbf8c'],[.06,1.90,'#dcbf8c']],9); p.lathe([[.46,1.80,TH2],[.20,1.92,TH],[.0,2.08,TH3]],10,lay='thatch',cap=(True,False)); p.save(ao=.6)
    p=Piece('laundry',241)
    for x in (-1.9,1.9): p.rod((x,-.2,0),(x,2.0,0),.045,n=5,col=W2,lay='bark')
    p.tube([(-1.9,1.92,0),(-.9,1.80,0),(0,1.76,0),(.9,1.80,0),(1.9,1.92,0)],.012,3,col=ROPE,out=0)
    for x,w,h,c in ((-1.35,.62,.95,'#f3ecdc'),(-.55,.75,.70,'#e9dfc9'),(.25,.55,1.0,'#f3ecdc'),(1.0,.8,.62,'#b9c4d4')): p.grid(3,3,lambda u,v,x=x,w=w,h=h:[x+(u-.5)*w,1.80-h*v,.05*math.sin(u*7+v*3+x)*(v+.2)],thick=.02,col=c,lay='canvas',uvk=(.6,.6))
    p.save(ao=.4,grad=.05)
def spots():
    p=Piece('jangseung',251)     # 장승 한 쌍
    for s,c in ((-1,'#8f5f44'),(1,'#7a5a4a')):
        with p.at(s*.62,0,0,p.R.normal(0,.15)):
            p.lathe([[.17,-.2,c],[.185,.9,c],[.17,1.55,mul(c,1.05)],[.23,1.62,c],[.24,2.1,c],[.20,2.36,c]],8,lay='wood'); 
            if s<0: p.lathe([[.27,2.32,DK],[.20,2.44,DK],[.18,2.72,DK],[.0,2.76,DK]],8)
            else: p.lathe([[.25,2.30,DK],[.12,2.56,DK],[.0,2.60,DK]],8)
            for q in (-1,1): 
                with p.at(q*.09,2.02,.20): p.blob(.055,.05,.05,6,4,col='#f3ead4'); 
                with p.at(q*.09,2.02,.245): p.blob(.022,.022,.02,5,3,col='#2a1f22')
            with p.at(0,1.88,.24): p.blob(.05,.10,.07,6,4,col=mul(c,1.15)); 
            with p.at(0,1.70,.21): p.box(.22,.06,.05,col='#f3ead4')
            p.pane(.20,.9,.19,.62,'plain','#d9c39a')
    p.save(ao=.5)
    p=Piece('sotdae',252)
    for x,h in ((-.5,3.6),(.3,4.3)): p.rod((x,-.2,0),(x+.05,h,0),.05,.03,n=5,col=W2); p.blob(.05,.05,.05,5,3) if 0 else None; q=p.at(x+.05,h+.05,0,.5); q.__enter__(); p.blob(.24,.08,.09,7,4,col=W3); p.rod((.2,.03,0),(.36,.16,0),.035,.02,n=5,col=W3); q.__exit__()
    p.save(ao=.4)
    p=Piece('stonetower',253)
    for k in range(6):
        r=.85-.13*k; 
        for q in range(max(1,int(7-k*1.1))): a=q/max(1,int(7-k*1.1))*6.28+k; d=r*.62 if k<5 else 0; 
        with p.at(0,.05+k*.30,0,k*.7): p.blob(r,.19,r*.95,8,3,noise=.22,y=.1,col=j(p.R,'#a097a2',.12),lay='stone',uv=.9)
    p.save(ao=.7)
    p=Piece('pavilion',254); base(p,3.6,3.6,.45,.25)
    for a in range(4):
        with p.at(0,.45,0,a*math.pi/2+math.pi/4): p.rod((0,0,2.35),(0,2.5,2.35),.13,n=8,col='#9a4a38',lay='wood')
        with p.at(0,.45,0,a*math.pi/2): 
            p.plank((-1.75,2.42,1.66),(1.75,2.42,1.66),.14,.26,col='#4f7a68',lay='dancheong',grain=None,uv=.9,bev=0)
            if a!=0: p.plank((-1.6,.55,1.62),(1.6,.55,1.62),.08,.10,col='#9a4a38',bev=0); [p.plank((x,.1,1.62),(x,.55,1.62),.07,.05,up=(0,0,1),col='#9a4a38',bev=0) for x in np.linspace(-1.4,1.4,6)]
    maru(p,-1.75,1.75,-1.75,1.75,.62); giwa(p,5.6,5.6,3.05,1.9,gab=.12,nu=10); p.save(ao=2,grad=.10)
    p=Piece('stele',255); p.box(1.1,.5,.7,y=-.2,bev=.05,col=ST,lay='rockh'); p.box(.72,1.55,.24,y=.30,bev=.05,taper=(.96,.96),col='#a9a0aa',lay='concrete',uv=.6); p.save(ao=.6)
    for i,(t1,t2) in enumerate((('춘천','홍천'),('다부동','왜관'),('장진','하갈우리'),('철원','서울'),('지평리','원주'),('대구','낙동강'),('흥남','함흥'),('평양','압록강'),('의정부','서울'))):      # 이정표
        p=Piece('signpost'+str(i),260+i); p.rod((0,-.3,0),(.03,2.55,0),.075,.06,n=7,col=W2,lay='bark')
        with p.at(.10,2.12,.09,.10,0,-.03): p.sign(t1,1.45,.36,col='#e6cf9c')
        with p.at(-.12,1.66,.09,-.14,0,.04): p.sign(t2,1.30,.33,col='#dcc48f')
        p.save(ao=.4)
    for i,t in enumerate(('지뢰 위험','정지','보급소','급수장')):
        p=Piece('board'+str(i),270+i); [p.rod((s*.55,-.3,0),(s*.55,1.15,0),.045,n=5,col=W2,lay='bark') for s in (-1,1)]
        with p.at(0,1.05,.05,0,0,p.R.normal(0,.03)): p.sign(t,1.5,.42,col=['#d9705a','#e6cf9c','#e6cf9c','#e6cf9c'][i])
        p.save(ao=.4)
    p=Piece('lantern',281); p.rod((0,-.2,0),(0,2.3,0),.05,.04,n=6,col=W2,lay='bark'); p.rod((0,2.2,0),(.42,2.3,0),.03,n=5,col=W2); p.rod((.38,2.28,0),(.38,2.1,0),.012,n=3,col=IR)
    with p.at(.38,1.62,0): p.lathe([[.08,0,DK],[.15,.05,'#ffd58a'],[.17,.22,'#ffe2a4'],[.15,.40,'#ffd58a'],[.08,.45,DK]],8,glow=.85); 
    p.save(ao=.3)
def smallbridge():
    p=Piece('bridge_stone',407)      # 마을 돌다리: 낮은 무지개
    f=lambda t: .55*math.sin(math.pi*t); n=10; 
    for s in (-1,1): p.grid(n,3,lambda u,v,s=s:[s*1.25,(f(u)*(1-v))+(-1.1 if abs(u-.5)>.36 else -.95+.72*math.sin(math.pi*(u-.14)/.72)**.7)*v if v>0 else f(u),(u-.5)*5*(-s)],col=ST,lay='stone',uvk=(2.2,.7),closed=False,out=1)
    p.grid(3,n,lambda u,v:[(u-.5)*2.5,f(v)+.01,(v-.5)*5.],col='#b3a8ae',lay='stone',uvk=(1.1,2.2),closed=False,out=1)
    for s in (-1,1):
        for k in range(6): t=(k+.5)/6; 
        for k in range(5):
            t=.1+k*.2
            with p.at(s*1.2,f(t)-.05,(t-.5)*5): p.box(.24,.62,.24,bev=.04,col=ST,lay='rockh')
        for k in range(4): a,b=.1+k*.2,.3+k*.2; p.plank((s*1.2,f(a)+.42,(a-.5)*5),(s*1.2,f(b)+.42,(b-.5)*5),.16,.14,col='#b3a8ae',lay='rockh',grain=None,bev=.02)
    p.save(ao=.9,ground=False)
    p=Piece('stepstones',409)
    for k in range(6): 
        with p.at(p.R.normal(0,.08),0,-2.5+k*1.0,p.R.random()*3): p.blob(.40,.22,.34,8,4,pw=.75,noise=.14,col=j(p.R,'#a79ea4',.1),lay='rockh')
    p.save(ao=.4)
def jige():
    p=Piece('jige',237)     # 지게와 작대기
    with p.at(0,0,0,0,-.32):
        for s in (-1,1): p.rod((s*.30,0,0),(s*.13,1.55,0),.04,.03,n=6,col=W1,lay='bark'); p.rod((s*.24,.52,0),(s*.26,.60,.62),.03,.02,n=5,col=W1)
        for y,w in ((.35,.27),(.75,.22),(1.2,.17)): p.rod((-w,y,0),(w,y,0),.028,n=5,col=W1)
        for k in range(5): p.rod((-.34+p.R.normal(0,.04),.66+.13*k,.24),(.34,.68+.13*k,.24),.06,n=5,col=j(p.R,W2,.2),lay='bark')
    p.rod((.05,-.05,.80),(0,1.1,.05),.025,n=5,col=W3); p.save(ao=.5)
def crops():
    p=Piece('cabbage',291)       # 배추 다섯 포기 한 줄: 단단한 속과 벌어진 겉잎
    for k in range(5):
        with p.at(-1.3+k*.65+p.R.normal(0,.03),0,p.R.normal(0,.05),p.R.random()*6,0,0,p.R.uniform(.9,1.12)):
            p.lathe([[.10,-.02,'#5e8a3e'],[.19,.10,'#8fb858'],[.17,.24,'#c4d98a'],[.07,.33,'#dfe9ae'],[.0,.34,'#dfe9ae']],7,lay='leaf',tile=1,cap=(False,False))
            for q in range(7):
                a=q*.8976; w=.17; c,n=math.cos(a),math.sin(a); f=lambda r,y,s,c=c,n=n:[c*r-n*s,y,n*r+c*s]
                p.add([f(.10,.02,-w*.5),f(.10,.02,w*.5),f(.27,.12,w),f(.36,.27,w*.55),f(.36,.27,-w*.55),f(.27,.12,-w)],[[0,1,2,5],[5,2,3,4]],col=mix('#4f8a38','#8dbb55',(q%3)/2),lay='leaf',closed=False,out=.4)
    p.save(ao=.3)
    p=Piece('sheaf',292)       # 볏단 세운 것 셋
    for x,z,a in ((-.5,0,.1),(.1,.1,-.1),(.6,-.05,.05)):
        with p.at(x,0,z,p.R.random()*3,a): p.lathe([[.26,0,TH],[.15,.42,TH2],[.27,.85,TH3],[.34,1.05,'#e8c670'],[.05,1.0,TH2]],8,lay='thatch',tile=2,cap=(False,False)); p.lathe([[.165,.39,mul(ROPE,.6)],[.165,.45,mul(ROPE,.6)]],8,cap=(False,False),out=0)
    p.save(ao=.6)
    p=Piece('furrow',293); p.grid(10,4,lambda u,v:[(u-.5)*4.4,.26*math.sin(math.pi*v)**1.2*(1-.12*math.sin(u*17))-.03,(v-.5)*.95],col='#7a5a45',lay='soil',uvk=(3,.7),ang=70,closed=False); p.save(ao=.3,ground=False)
    p=Piece('gourd',294); 
    for x,z,k in ((0,0,1),(.55,.2,.7),(-.4,.35,.6)): 
        with p.at(x,.18*k,z): p.blob(.26*k,.20*k,.26*k,9,5,pw=.9,col='#d9d59a'); p.rod((0,.18*k,0),(.04,.28*k,0),.02,n=4,col='#5e7a3a')
    p.save(ao=.3)
def build(): choga(); giwas(); fences(); yard(); spots(); smallbridge(); crops()
