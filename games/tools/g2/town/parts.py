# 우리나라 시골 마을의 집과 물건들. 모든 함수는 Geo 에 앞(+z)을 보고 선 모형을 넣는다.
import math,numpy as np
from geo import *
pi=math.pi
WD=(.95,.86,.78); STRAW=(1,1,1); clamp=lambda v,a,b:max(a,min(b,v))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
# ── 이엉지붕 ──
def thatch(g,L,W,H,y0,ov=.65,tint=(1,1,1),p=.7,ropes=True,sag=0):
    a,b=L/2+ov,W/2+ov; nu,nv=34,22; r=g.rng; ph=r.uniform(0,6,4)
    def S(u,v):
        x=a*u*math.sqrt(1-.20*v*v); z=b*v*math.sqrt(1-.20*u*u); d=float(smin(np.float64(1-abs(v)),np.float64((1-abs(u))*(a/b)*1.05),.32)); d=max(0,d); h=H*(1-(1-d)**1.75)
        h+=.045*math.sin(x*2.1+ph[0])*math.sin(z*2.7+ph[1])+.02*math.sin(x*7+ph[2])*math.sin(z*6+ph[3]); h+=.03*(1-abs(((1-d)*4.2)%1-.5)*2)*(d>.04)-sag*math.exp(-(u*2.2)**2-(v*2)**2); return np.array([x,y0+h,z])
    V=[S(-1+2*i/nu,-1+2*j/nv) for j in range(nv+1) for i in range(nu+1)]; V=np.array(V); idx=lambda i,j:j*(nu+1)+i
    F=[(idx(i,j),idx(i,j+1),idx(i+1,j+1),idx(i+1,j)) for j in range(nv) for i in range(nu)]
    nn=np.zeros_like(V)
    for f in F:
        n=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
        for q in f: nn[q]+=n
    nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    end=[]; main=[]
    for f in F:
        c=V[list(f)].mean(0); du=(1-abs(c[0])/a)*(a/b)*1.05; dv=1-abs(c[2])/b; (end if du<dv else main).append(f)
    sl=1.12; U1=np.column_stack([V[:,0]/2.2,np.abs(V[:,2])*sl/2.2]); U2=np.column_stack([V[:,2]/2.2,np.abs(V[:,0])*sl/2.2]); edge=np.clip((y0+.5-V[:,1])/.5,0,1); col=np.ones((len(V),3))*np.array(tint); col*=(1-.16*edge)[:,None]; col*=(1+.07*np.sin(V[:,0]*3.1+ph[0])*np.sin(V[:,2]*2.3))[:,None]
    for (ff,U) in ((main,U1),(end,U2)):
        if ff:
            t0=g.tint; g.tint=np.ones(3); g.add(V,ff,'thatch',col*t0,uv=U,nrm=nn,part=p,jit=0); g.tint=t0
    # 처마 단면과 밑면
    ring=[idx(i,0) for i in range(nu+1)]+[idx(nu,j) for j in range(1,nv+1)]+[idx(i,nv) for i in range(nu-1,-1,-1)]+[idx(0,j) for j in range(nv-1,0,-1)]; m=len(ring); top=V[ring]; low=top*np.array([.955,1,.94])+np.array([0,-.27,0]); inn=top*np.array([.72,1,.66])+np.array([0,-.10,0]); P=np.vstack([top,low,inn]); U=np.array([(k*.17,0) for k in range(m)]+[(k*.17,.14) for k in range(m)]+[(k*.17,.4) for k in range(m)]); F=[]
    for k in range(m): q=(k+1)%m; F+=[(k,q,m+q,m+k),(m+k,m+q,2*m+q,2*m+k)]
    g.add(P,F,'thatch',np.array(tint)*.74,uv=U,smooth=True,part=p,jit=0)
    if ropes:
        rc=(.72,.60,.40)
        for x in np.arange(-.86,.87,.80/a):
            g.tube([S(x,v)+np.array([0,.022,0]) for v in np.linspace(-1,1,17)],.022,'plain',rc,seg=3,part=min(1,p+.12))
        for v in (-.94,-.68,-.40,.40,.68,.94): g.tube([S(u,v)+np.array([0,.03,0]) for u in np.linspace(-1,1,25)],.022,'plain',rc,seg=3,part=min(1,p+.12))
    ux=1-b/a*.72; g.tube([S(u,0)+np.array([0,.05,0]) for u in np.linspace(-ux,ux,13)],[.10]+[.17]*11+[.10],'thatch',np.array(tint)*np.array([1.16,1.12,1.02]),seg=6,part=min(1,p+.14)); return S
# ── 기와지붕(팔작 / 맞배) ──
def giwa(g,L,W,H,y0,ov=.85,hip=True,p=.7,tint=(1,1,1),ribs=True,gap=.36):
    a,b=L/2+ov,W/2+ov; xg=a-min(1.9,a*.42) if hip else a; prof=lambda t:H*(.70*(1-t)+.30*(1-t)**2.4); lift=lambda x,t:.42*max(0,(abs(x)/a-.5)/.5)**2.2*t*t
    Y=lambda x,t:y0+prof(t)+lift(x,t); xm=lambda t:xg+(a-xg)*clamp((t-.5)/.5,0,1); tk=.13
    for sg in (1,-1):
        fn=lambda u,v,sg=sg:np.array([(2*u-1)*xm(v),Y((2*u-1)*xm(v),v),sg*b*v]); g.grid(fn,20,12,'giwa',tint,flip=sg<0,uvfn=lambda u,v:((2*u-1)*xm(v)/2.4,v*b*1.15/2.4),part=p,jit=0); g.grid(lambda u,v,sg=sg:np.array([(2*u-1)*a,Y((2*u-1)*a,1)-tk*(1-v)-.0,sg*(b-.02-(1-v)*.05)]),20,1,'wood',(.62,.58,.55),flip=sg>0,part=p); g.grid(lambda u,v,sg=sg:np.array([(2*u-1)*a*(1-.10*v),Y((2*u-1)*a,1)-tk-.02+.10*v,sg*(b-.08-v*(ov+.05))]),16,1,'wood',(.55,.48,.42),flip=sg<0,part=p)
        if ribs:
            for x in np.arange(-a+.12,a-.1,gap):
                t0=0 if abs(x)<=xg else .5+.5*(abs(x)-xg)/(a-xg+1e-6)
                if t0>.93: continue
                ts=np.linspace(t0,1.012,7); V=[];F=[];r=.078
                for t in ts:
                    for k in range(4): an=pi*k/3; V.append((x+math.cos(an)*r,Y(x,min(t,1))+math.sin(an)*r*.95-.012,sg*b*t))
                for j in range(6):
                    for k in range(3): q=(j*4+k,j*4+k+1,j*4+k+5,j*4+k+4); F.append(q[::-1] if sg>0 else q)
                g.add(V,F,'giwa',np.array(tint)*1.10,uv=[(k*.06,t*b*1.15/2.4) for t in ts for k in range(4)],smooth=True,part=min(1,p+.10),jit=.10); e=Y(x,1); g.box((x,e+.02,sg*(b+.02)),(.17,.17,.03),'plain',(.60,.62,.62),b=0,part=min(1,p+.10))
    if hip:
        for sg in (1,-1):
            fx=lambda s_:sg*(xg+(a-xg)*s_); g.grid(lambda u,v,sg=sg:np.array([fx(v),Y(fx(v),.5+.5*v),(2*u-1)*b*(.5+.5*v)]),12,7,'giwa',tint,flip=sg>0,uvfn=lambda u,v:((2*u-1)*b/2.4,v*(a-xg)*1.2/2.4),part=p,jit=0); g.grid(lambda u,v,sg=sg:np.array([sg*(a-.02-(1-v)*.05),Y(a,1)-tk*(1-v)+(lift(a,1)*(abs(2*u-1)**2.2-1))*0,(2*u-1)*b]),10,1,'wood',(.62,.58,.55),flip=sg<0,part=p)
            if ribs:
                for z in np.arange(-b+.12,b-.1,gap):
                    s0=max(0,(abs(z)/b-.5)/.5)
                    if s0>.9: continue
                    ts=np.linspace(s0,1.01,5); V=[];F=[];r=.078
                    for t in ts:
                        for k in range(4): an=pi*k/3; V.append((fx(t),Y(fx(min(t,1)),.5+.5*min(t,1))+math.sin(an)*r*.95-.012,z+math.cos(an)*r))
                    for j in range(4):
                        for k in range(3): q=(j*4+k,j*4+k+1,j*4+k+5,j*4+k+4); F.append(q if sg>0 else q[::-1])
                    g.add(V,F,'giwa',np.array(tint)*1.10,uv=[(k*.06,t) for t in ts for k in range(4)],smooth=True,part=min(1,p+.1),jit=.1)
            # 합각 벽과 박공널
            y5=Y(xg,.5); x=sg*(xg-.12); tri=[(x,y5-.05,b*.5),(x,y5-.05,-b*.5),(x,y0+H-.06,0)]; g.add(tri,[(0,1,2) if sg>0 else (0,2,1)],'white',(.80,.74,.66),part=p)
            for s2 in (1,-1): g.beam((sg*(xg-.03),y0+H-.10,0),(sg*(xg-.03),y5-.02,s2*b*.52),.05,.24,'wood',(.72,.58,.46),part=p)
            for s2 in (1,-1): g.tube([(sg*(xg+.02),Y(xg,t)+.10,s2*b*t) for t in np.linspace(0,.5,6)],.115,'giwa',np.array(tint)*.94,seg=6,part=min(1,p+.14)); g.tube([(sg*(xg+(a-xg)*s_),Y(xg+(a-xg)*s_,.5+.5*s_)+.09,s2*b*(.5+.5*s_)) for s_ in np.linspace(0,1,7)],.105,'giwa',np.array(tint)*.94,seg=6,part=min(1,p+.14))
    else:
        for sg in (1,-1):
            tri=[(sg*(L/2-.02),y0+prof(W/2/b*1.0)-.12,W/2),(sg*(L/2-.02),y0+prof(W/2/b)-.12,-W/2),(sg*(L/2-.02),y0+H-.14,0)]; g.add(tri,[(0,1,2) if sg>0 else (0,2,1)],'white',(.86,.80,.70),part=p)
            for s2 in (1,-1): g.beam((sg*(a-.03),y0+H-.10,0),(sg*(a-.03),Y(a,1)-.10,s2*b),.05,.22,'wood',(.72,.58,.46),part=p); g.tube([(sg*(a-.05),Y(a,t)+.08,s2*b*t) for t in np.linspace(0,1,8)],.10,'giwa',np.array(tint)*.94,seg=6,part=min(1,p+.14))
    # 용마루: 가운데가 살짝 처지고 끝이 오른다. 끝은 흰 회로 막음
    xs=np.linspace(-xg-.05,xg+.05,11); ry=lambda x:y0+H+.13+.16*(abs(x)/xg)**2.4
    for i in range(10): g.beam((xs[i],ry(xs[i]),0),(xs[i+1],ry(xs[i+1]),0),.24,.34,'giwa',np.array(tint)*.90,b=.03,part=min(1,p+.16))
    for sg in (1,-1): g.box((sg*(xg+.07),ry(xg)+.06,0),(.10,.44,.30),'plain',(.80,.80,.76),b=.03,part=min(1,p+.18))
    return Y
# ── 나무 뼈대 벽 ──
def timber(g,L,W,h,y0,bays,front,wall='clay',wt=(1,1,1),back=None,side='PP',wood=WD,recess=0,lit=1):
    bw=L/bays; F=W/2-recess; t0=.12
    for i in range(bays+1):
        x=-L/2+i*bw
        for z in ([W/2,F] if recess else [W/2])+[-W/2]: g.box((x,y0+h/2,z),(.17,h,.17),'wood',wood,part=.18)
    for z in {W/2,F,-W/2}: g.box((0,y0+h-.08,z),(L+.3,.20,.17),'wood',wood,part=.30,sub=(4,1,1)); 
    g.box((0,y0+.07,F),(L,.14,.15),'wood',wood,part=.2)
    for sx in (-1,1): g.box((sx*L/2,y0+h-.08,0),(.16,.19,W),'wood',wood,part=.3)
    def panel(cx,cz,w,ry,k):
        with g.push(cx,y0,cz,ry):
            if k=='O': return
            g.box((0,h/2,-.03),(w-.15,h-.24,.10),wall,wt,part=.40,b=.005,sub=(3,4,1)); lo=.42
            if k in 'DW': 
                n,dw,dh,yb=(2,min(.68,(w-.42)/2),1.5,.30) if k=='D' else (1,.62,.58,1.0)
                g.box((0,yb+dh/2,.035),(n*dw+.18,dh+.18,.07),'wood',wood,part=.46,b=.01)
                for q in range(n): x=(q-(n-1)/2)*dw; g.quad((x-dw/2,yb,.075),(x+dw/2,yb,.075),(x+dw/2,yb+dh,.075),(x-dw/2,yb+dh,.075),'door',part=.5,flag=PAPER if lit else 0,jit=.03,uv=((0,0),(1,0),(1,1),(0,1)) if k=='D' else ((.05,.30),(.95,.30),(.95,.72),(.05,.72)))
            elif k=='K':
                g.box((0,1.0,.03),(1.15,1.85,.08),'wood',(.72,.62,.52),part=.48); g.box((0,1.0,.075),(.05,1.8,.03),'wood',(.5,.42,.35),part=.48)
            g.box((0,h*.5+.02,.02),(w-.1,.09,.07),'wood',wood,part=.42) if k=='P' else None
    for i,k in enumerate(front): panel(-L/2+(i+.5)*bw,F,bw,0,k)
    for i,k in enumerate(back or 'P'*bays): panel(L/2-(i+.5)*bw,-W/2,bw,pi,k)
    dz=F+W/2; n=max(1,round(dz/2.3))
    for sx,ry in ((-1,-pi/2),(1,pi/2)):
        for i in range(n): panel(sx*L/2,-W/2+(i+.5)*dz/n,dz/n,ry,side[i%len(side)])
def plinth(g,L,W,h,mat='stone',tint=(1,1,1),rocks=True):
    g.box((0,h/2-.15,0),(L,h+.3,W),mat,tint,b=.05,part=.05,sub=(6,1,4))
    g.box((0,h+.01,0),(L-.12,.05,W-.12),'dirt',(1.02,.98,.92),b=.02,part=.08,sub=(6,1,4))
    if rocks:
        for z in (W/2,):
            for x in np.arange(-L/2+.2,L/2,.42): g.rock((x+g.rng.uniform(-.05,.05),h*.55,z),.25,tint=(1,.98,.94),sq=(1,.62*h/.4,.55),part=.06)
def chimney(g,x,z,h=1.7,mat='clay',y=0): g.cyl((x,y,z),(x,y+h,z),.30,.21,mat,seg=8,rows=3,part=.6,bump=.03); g.cyl((x,y+h,z),(x,y+h+.16,z),.25,.25,'stone',seg=8,part=.62)
def jar(g,x,y,z,r,tint=(.36,.21,.14),lid=True,**k):
    h=r*2.5; g.lathe([(r*.55,0),(r*.80,h*.18),(r*1.0,h*.48),(r*.96,h*.72),(r*.70,h*.92),(r*.76,h*.97),(r*.70,h)],'plain',tint,seg=10,c=(x,y,z),**k)
    if lid: g.lathe([(r*.82,h*.97),(r*.60,h*1.06),(r*.16,h*1.12),(r*.12,h*1.20),(.001,h*1.21)],'plain',np.array(tint)*1.2,seg=10,c=(x,y,z),**k)
def wallrun(g,pts,h=1.15,cap='thatch',th=.42,mat='stone',part=.35,brk=None,tint=(1,1,1)):  # 돌담. brk: 무너진 정도 0~1
    pts=[np.array(p,float) for p in pts]; r=g.rng
    for a,b in zip(pts[:-1],pts[1:]):
        L=np.linalg.norm(b-a); n=max(2,int(L/.6)); d=(b-a)/L; nx=np.array([-d[1],d[0]]); hs=[h*(1+r.uniform(-.06,.06))*((1-brk*r.random()**.6) if brk else 1) for _ in range(n+1)]; V=[];U=[]
        ofs=[r.uniform(-.05,.05,(2,3)) for _ in range(n+1)]; gy=[g.hfn(*(a+d*L*i/n)) if g.hfn else 0 for i in range(n+1)]
        for i in range(n+1):
            p=a+d*L*i/n
            for q,(sd,yy) in enumerate(((1,-.3),(1,.5),(1,1),(-1,1),(-1,.5),(-1,-.3))): w=th/2*(1.12 if yy<.3 else 1.0 if yy<.8 else .86); o=ofs[i][0 if sd>0 else 1][q%3]; P=p+nx*sd*(w+o); V.append((P[0],gy[i]+hs[i]*yy,P[1])); U.append((L*i/n/2.2,(hs[i]*yy+(sd<0)*1.3)/2.2))
        F=[(i*6+k,i*6+k+1,(i+1)*6+k+1,(i+1)*6+k) for i in range(n) for k in range(5)]; g.add(V,F,mat,tint,uv=U,smooth=False,part=part)
        for e,o in ((0,1),(n,-1)): q=[e*6+k for k in range(6)]; W=[V[k] for k in q]; g.add(W,[(0,1,4,5),(1,2,3,4)] if o<0 else [(5,4,1,0),(4,3,2,1)],mat,tint,part=part)
        for i in range(int(L/.8)): t=r.random(); p=a+d*L*t; k=r.choice([-1,1]); g.rock((p[0]+nx[0]*k*th*.52,(g.hfn(*p) if g.hfn else 0)+r.uniform(.1,.8)*h*(1-(brk or 0)*.6),p[1]+nx[1]*k*th*.52),r.uniform(.12,.2),tint=tint,sq=(1,.7,.8),part=part)
        if cap and not brk:
            m=n; prof=((.40,-.06),(.30,.14),(0,.30),(-.30,.14),(-.40,-.06)); V=[];U=[]
            for i in range(m+1):
                p=a+d*(L*i/m); w=1+r.uniform(-.06,.06)
                for (o,y) in prof: P=p+nx*o*w; V.append((P[0],gy[i]+hs[i]+y*(1 if cap=='thatch' else .8),P[1])); U.append((L*i/m/2.2,abs(o)*1.3/2.2) if cap=='thatch' else (L*i/m/2.4,abs(o)/2.4))
            F=[(i*5+k,i*5+k+1,(i+1)*5+k+1,(i+1)*5+k) for i in range(m) for k in range(4)]; g.add(V,F,cap,(.95,.92,.86) if cap=='thatch' else (.95,.97,1),uv=U,smooth=cap=='thatch',part=part+.12)
            if cap=='giwa':
                for s_ in np.arange(.1,L,.34):
                    p=a+d*s_; y=gy[min(n,int(s_/L*n))]+h
                    for k in (1,-1): e=p+nx*k*.42; g.beam((p[0],y+.27,p[1]),(e[0],y-.03,e[1]),.11,.07,'giwa',(1.1,1.12,1.15),b=0,part=part+.14)
                g.beam((a[0],gy[0]+h+.30,a[1]),(b[0],gy[-1]+h+.30,b[1]),.16,.14,'giwa',(.9,.92,.95),part=part+.15)
def fence(g,pts,h=1.0,part=.4,tint=(.74,.62,.46)):  # 싸리 울타리
    r=g.rng
    for a,b in zip(pts[:-1],pts[1:]):
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); n=int(L/.13)
        for i in range(n): p=a+(b-a)*i/n; y=g.hfn(*p) if g.hfn else 0; q=p+r.uniform(-.05,.05,2); hh=h*r.uniform(.8,1.15); g.add([(p[0]-.03,y-.1,p[1]),(p[0]+.03,y-.1,p[1]+.02),(q[0],y+hh,q[1])],[(0,1,2),(1,0,2)],'plain',np.array(tint)*r.uniform(.7,1.15),part=part)
        for y in (.35,.75): ya=(g.hfn(*a) if g.hfn else 0); yb=(g.hfn(*b) if g.hfn else 0); g.beam((a[0],ya+h*y,a[1]),(b[0],yb+h*y,b[1]),.05,.05,'wood',(.8,.7,.55),part=part)
# ── 나무 ──
QD=dict(leaf=(0,.5),pine=(.5,.5),rice=(0,0),veg=(.5,0))  # 잎 그림 네 칸
def foliage(g,c,rad,n,cols,size=.42,part=.7,flag=LEAF,shell=.55,flat=.35,kind='leaf'):
    r=g.rng; c=np.array(c,float); rad=np.array(rad,float) if hasattr(rad,'__len__') else np.array([rad]*3,float); d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); k=shell+(1-shell)*r.random(n)**.6; P=c+d*rad*k[:,None]; cols=np.array(cols); V=[];N=[];C=[];U=[];F=[]; u0,v0=QD[kind]; size*=1.5
    for i in range(n):
        nn=d[i]*np.array([1,1,1])+r.normal(size=3)*flat+np.array([0,.12,.22]); nn/=np.linalg.norm(nn); t=np.cross(nn,r.normal(size=3)); t/=np.linalg.norm(t); b=np.cross(nn,t); s=size*r.uniform(.75,1.25); q=P[i]; o=len(V); V+=[q-t*s*.5-b*s*.5,q+t*s*.5-b*s*.5,q+t*s*.5+b*s*.5,q-t*s*.5+b*s*.5]; sm=d[i]*.75+np.array([0,.45,0]); sm/=np.linalg.norm(sm); N+=[sm]*4; cl=cols[r.integers(len(cols))]*(.62+.42*k[i])*(.72+.30*(d[i][1]*.5+.5))*r.uniform(.86,1.16); C+=[cl]*4; U+=[(u0,v0),(u0+.5,v0),(u0+.5,v0+.5),(u0,v0+.5)]; F+=[(o,o+1,o+2,o+3)]
    t0=g.tint; g.tint=np.ones(3); g.add(np.array(V),F,'leaf',np.array(C)*t0,uv=U,nrm=N,smooth='keep',flag=flag,part=part,jit=0); g.tint=t0
def tufts(g,P,kind='rice',part=0.,flag=LEAF):  # P: [(x,y,z,너비,높이,색)] 땅에서 솟은 포기. 카메라(+z) 쪽을 보며 조금 눕는다
    if not P: return
    r=g.rng; V=[];N=[];C=[];U=[];F=[]; u0,v0=QD[kind]
    for (x,y,z,w,h,c) in P:
        a=r.uniform(-.75,.75); tx,tz=math.cos(a)*w/2,math.sin(a)*w/2; lean=h*r.uniform(-.42,-.12); o=len(V); fl=r.random()<.5; V+=[(x-tx,y,z-tz),(x+tx,y,z+tz),(x+tx,y+h,z+tz+lean),(x-tx,y+h,z-tz+lean)]; N+=[(0,.86,.50)]*4; c=np.array(c)*r.uniform(.84,1.18); C+=[c*.60,c*.60,c*1.12,c*1.12]; e=[(u0,v0),(u0+.5,v0),(u0+.5,v0+.5),(u0,v0+.5)]; U+=[e[1],e[0],e[3],e[2]] if fl else e; F.append((o,o+1,o+2,o+3))
    g.add(np.array(V),F,'leaf',np.array(C),uv=U,nrm=N,smooth='keep',flag=flag,part=part,jit=0)
def limb(g,p,d,L,r0,depth,out,mat='bark',tint=(1,1,1),part=.3,spread=.62,up=.25,kids=3,char=False):
    R=g.rng; pts=[np.array(p,float)]; d=np.array(d,float); n=4
    for i in range(n): d=d+R.normal(size=3)*.16+np.array([0,up*.25,0]); d/=np.linalg.norm(d); pts.append(pts[-1]+d*L/n)
    g.tube(pts,[r0*(1-.42*i/n) for i in range(n+1)],mat,tint,seg=6 if depth>1 else 4,part=part)
    if depth<=0: out.append(pts[-1]); return
    for k in range(kids):
        t=pts[-1] if k<2 else pts[-2]; e=d+R.normal(size=3)*spread; e[1]=abs(e[1])*.7+up*.6; e/=np.linalg.norm(e); limb(g,t,e,L*R.uniform(.58,.8),r0*.56,depth-1,out,mat,tint,part,spread,up,kids)
    if depth==1: out.append(pts[-1])
def tree(g,x,z,h=6,kind='green',part=.6,y=None):
    R=g.rng; y=(g.hfn(x,z) if g.hfn else 0) if y is None else y; out=[]; pal=dict(green=['#6f8a3c','#88a04a','#5b7633','#9cae57'],gold=['#d9a534','#e6bb4c','#c98a2a','#b9a045'],red=['#c8562a','#d9783a','#b24424','#e09a45'],pine=['#3f5f3a','#4d6f42','#35522f'],persim=['#8f9a45','#b39a3f','#c98a35'])[kind]; cols=[hx(c) for c in pal]
    if kind=='pine':
        pts=[(x,y-.2,z)]; dx=R.uniform(-.12,.12)
        for i in range(5): pts.append((x+dx*(i+1)**1.4+R.uniform(-.1,.1),y+h*(i+1)/5.4,z+R.uniform(-.15,.15)))
        g.tube(pts,[.20,.17,.14,.11,.08,.05],'bark',(1.35,.95,.72),seg=6,part=part)
        for i,(k,rr) in enumerate(((.52,.26),(.66,.30),(.80,.27),(.93,.21),(1.02,.13))): p=pts[min(5,int(k*5))]; a=R.uniform(0,6.28); o=h*.10*(1-k)*2.2; foliage(g,(p[0]+math.cos(a)*o,y+h*k,p[2]+math.sin(a)*o),(h*rr,h*.085,h*rr),50,cols,size=.60,part=min(1,part+.1),shell=.3,flat=.45,kind='pine')
        return
    limb(g,(x,y-.2,z),(R.uniform(-.1,.1),1,R.uniform(-.1,.1)),h*.42,h*.035,2,out,part=part,kids=3)
    for p in out[::2]: foliage(g,p,(h*.17,h*.13,h*.17),40,cols,size=.46,part=min(1,part+.15))
    foliage(g,(x,y+h*.74,z),(h*.33,h*.25,h*.33),130,cols,size=.5,part=min(1,part+.15))
    if kind=='persim':
        for i in range(16): a,b=R.uniform(0,6.28),R.uniform(-.3,1); g.ball((x+math.cos(a)*h*.34*math.sqrt(1-b*b*.6),y+h*.72+b*h*.22,z+math.sin(a)*h*.34*math.sqrt(1-b*b*.6)),.12,'plain',(.95,.42,.10),lv=0,part=1,flag=LEAF)
def stump(g,x,z,h=2.2,part=0):
    y=g.hfn(x,z) if g.hfn else 0; R=g.rng; d=R.uniform(-.35,.35,2); g.tube([(x,y-.2,z),(x+d[0]*.4,y+h*.5,z+d[1]*.4),(x+d[0],y+h,z+d[1])],[.22,.16,.05],'char',(1.3,1.25,1.2),seg=6,part=part)
    for i in range(3): t=R.uniform(.45,.85); a=R.uniform(0,6.28); p=np.array([x+d[0]*t,y+h*t,z+d[1]*t]); g.tube([p,p+np.array([math.cos(a)*.5,.35,math.sin(a)*.5])*R.uniform(.6,1.3)],[.07,.02],'char',(1.3,1.25,1.2),seg=4,part=part)
def crops(g,cx,cz,w,d,rows,col,h=.55,part=.6,gap=None,flag=LEAF,wide=.34,step=.42,kind=None):  # 이랑마다 포기를 심는다
    R=g.rng; col=np.array(col,float); P=[]; kind=kind or ('rice' if col[0]>col[1]*1.08 else 'veg')
    if flag==0:  # 거두지 못한 밭: 낮은 흙이랑과 마른 포기
        for j in range(rows):
            z=cz-d/2+(j+.5)*d/rows
            for i in range(int(w/1.1)): x=cx-w/2+(i+R.uniform(.2,.8))*1.1; R.random()<.55 and P.append((x,(g.hfn(x,z) if g.hfn else 0)-.03,z+R.uniform(-.3,.3),R.uniform(.4,.8),R.uniform(.25,.5),(.42,.37,.28)))
        return tufts(g,P,'rice',part)
    st=.46 if kind=='rice' else .52
    for j in range(rows):
        z=cz-d/2+(j+.5)*d/rows
        for i in range(max(2,int(w/st))): x=cx-w/2+(i+.5)*w/max(2,int(w/st))+R.uniform(-.07,.07); s=R.uniform(.85,1.18); zz=z+R.uniform(-.08,.08); P.append((x,(g.hfn(x,zz) if g.hfn else 0)-.04,zz,s*(.86 if kind=='rice' else .74),h*s*(1.55 if kind=='rice' else 1.15),col))
    tufts(g,P,kind,part)
# ── 폐허 ──
def ruinhouse(g,L,W,h,wall='clay',roof='thatch',seed=0,keep=.55,y0=.3):
    R=g.rng; soot=lambda y:np.array([.52,.50,.49])*(1-.35*y/h)
    g.box((0,y0/2-.15,0),(L+.6,y0+.3,W+.6),'stone',(.62,.62,.64),b=.06,sub=(6,1,4))
    def run(a,b):
        a,b=np.array(a,float),np.array(b,float); D=np.linalg.norm(b-a); n=int(D/.55); t=np.cumsum(R.normal(size=n)*.35); t=(t-t.min())/(np.ptp(t)+1e-6)
        for i in range(n):
            hh=h*clamp(keep*(.25+1.0*t[i])+R.uniform(-.08,.08),.06,.98); p=a+(b-a)*(i+.5)/n; ry=math.atan2(-(b-a)[1],(b-a)[0])
            if R.random()<.10: continue
            g.box((p[0],y0+hh/2,p[1]),(D/n+.04,hh,.16),wall,soot(hh)*np.array([1.05,1,.95] if wall=='clay' else [.95,.95,.97]),rot=ry,b=.02,sub=(1,3,1),top=(R.uniform(.55,1),R.uniform(.6,1)))
    x,z=L/2,W/2; run((-x,-z),(x,-z)); run((-x,z),(-x*.2,z)); run((x*.35,z),(x,z)); run((-x,-z),(-x,z)); run((x,-z),(x,z)); 
    for i in range(7):
        px,pz=R.choice([-1,-.35,.35,1])*x,R.choice([-1,1])*z; lean=R.uniform(-.35,.35,2); hh=h*R.uniform(.5,1.15); g.beam((px,y0,pz),(px+lean[0]*hh*.5,y0+hh,pz+lean[1]*hh*.5),.15,.15,'char')
    for i in range(6): a=R.uniform(-.8,.8,2); b=R.uniform(-.9,.9,2); g.beam((a[0]*x,y0+R.uniform(.05,.5),a[1]*z),(b[0]*x,y0+R.uniform(.3,1.4),b[1]*z),.13,.13,'char')
    # 내려앉은 지붕 더미
    ph=R.uniform(0,6,3); H0=.62; fn=lambda u,v:np.array([(2*u-1)*x*.92,y0+.05+H0*max(0,1-((2*u-1)**2+(2*v-1)**2)*.9)*(1+.5*math.sin(u*9+ph[0])*math.sin(v*7+ph[1]))+.10*math.sin(u*21+ph[2])*math.sin(v*17),-(2*v-1)*z*.92]); g.grid(fn,14,10,'thatch' if roof=='thatch' else 'rubble',(.30,.27,.25) if roof=='thatch' else (.62,.62,.64),uvs=(L/2.2,W/2.2))
    for i in range(46 if roof!='thatch' else 22):
        q=R.uniform(-1.25,1.25,2); yy=y0*(abs(q[0])<1.05 and abs(q[1])<1.08); s=R.uniform(.12,.3)
        if roof!='thatch' and i%2: g.box((q[0]*x,yy+.12+R.uniform(0,.3)*(abs(q[0])<.8),q[1]*z),(.30,.05,.24),'giwa',(.7,.72,.75),rot=rotY(R.uniform(0,6))@rotX(R.uniform(-.6,.6)),b=.01)
        else: g.rock((q[0]*x,yy+s*.3,q[1]*z),s,tint=(.62,.60,.58),sq=(1,.7,1))
def crate(g,c,s=.5,ry=0,tint=(1,1,1),part=.9): 
    with g.push(c[0],c[1],c[2],ry):
        g.box((0,s/2,0),(s,s,s),'newwood',np.array(tint)*.86,b=.01,part=part)
        for x in (-1,1):
            for z in (-1,1): g.box((x*s*.5,s/2,z*s*.5),(.05,s+.03,.05),'newwood',tint,b=.005,part=part)
def basket(g,x,y,z,r,fill=None,part=.9):
    g.lathe([(r*.7,0),(r*.95,r*.55),(r*1.05,r*.72),(r*.9,r*.70),(r*.8,r*.5)],'thatch',(1.0,.86,.66),seg=9,c=(x,y,z),part=part)
    if fill is not None:
        for i in range(9): a=i*2.4; q=r*.62*math.sqrt(i/9); g.ball((x+math.cos(a)*q,y+r*.66+(.10*(1-q/r)),z+math.sin(a)*q),r*.25,'plain',np.array(fill)*g.rng.uniform(.85,1.12),lv=0,part=part)
def sack(g,x,y,z,s=.34,ry=0,tint=(.82,.74,.56),part=.9):
    with g.push(x,y,z,ry): g.ball((0,s*.62,0),s,'cloth',tint,lv=1,sq=(1,.72,.72),part=part)
def awning(g,w,d,h,col,part=.6,stripe=None,sag=.22,posts=True):
    if posts:
        for sx in (-1,1):
            for sz in (-1,1): g.cyl((sx*w/2,0,sz*d/2),(sx*w/2,h+(.35 if sz<0 else 0),sz*d/2),.05,.045,'wood',(1.1,1,.9),seg=6,part=part-.2)
    fn=lambda u,v:np.array([(2*u-1)*(w/2+.18),h+.35*(1-v)-sag*(1-(2*u-1)**2)*(1-(2*v-1)**2)*1.2+.05,(2*v-1)*(d/2+.18)]); n=10; m=8; V=[];U=[];C=[];F=[]
    for j in range(m+1):
        for i in range(n+1): V.append(fn(i/n,j/m)); U.append((i/n*w/1.4,j/m*d/1.4)); s_=stripe is not None and int(i/n*7.99)%2; C.append(np.array(stripe if s_ else col))
    for j in range(m):
        for i in range(n): a=j*(n+1)+i; F.append((a,a+n+1,a+n+2,a+1))
    g.add(V,F,'cloth',np.array(C),uv=U,smooth=True,part=part,flag=SWAY,jit=0); g.add(np.array(V)-np.array([0,.02,0]),[f[::-1] for f in F],'cloth',np.array(C)*.62,uv=U,smooth=True,part=part,flag=SWAY,jit=0)
    g.grid(lambda u,v:np.array([(2*u-1)*(w/2+.18),fn(u,1)[1]-.26*v*(1-.35*abs(math.sin(u*pi*5))),d/2+.18]),20,1,'cloth',np.array(col)*.94,flip=True,part=part,flag=SWAY); g.grid(lambda u,v:np.array([(2*u-1)*(w/2+.18),fn(u,1)[1]-.26*v*(1-.35*abs(math.sin(u*pi*5))),d/2+.175]),20,1,'cloth',np.array(col)*.7,part=part,flag=SWAY)
def lamp(g,x,y,z,s=.16,part=.95,hang=.0,paper=True):
    if hang: g.tube([(x,y+hang,z),(x,y+s,z)],.012,'plain',(.2,.18,.16),seg=3,part=part)
    g.lathe([(s*.55,-s*1.1),(s*1.0,-s*.55),(s*1.05,s*.45),(s*.55,s*1.05)],'plain',(1.0,.80,.50),seg=8,c=(x,y,z),flag=LAMP,part=part); g.cyl((x,y+s*1.0,z),(x,y+s*1.2,z),s*.6,s*.5,'wood',(.4,.3,.25),seg=6,part=part)
def flagpole(g,x,z,h=8,part=.9):
    y=g.hfn(x,z) if g.hfn else 0; g.cyl((x,y,z),(x,y+h,z),.06,.04,'plain',(.86,.84,.78),seg=6,part=part-.1); g.ball((x,y+h+.08,z),.09,'plain',(.9,.72,.3),lv=1,part=part); W,Hh=2.25,1.5
    for sg in (1,-1): g.grid(lambda u,v,sg=sg:np.array([x+.06+u*W,y+h-.15-Hh+v*Hh,z+.004*sg]),12,4,'sign',(1.06,1.06,1.06),flip=sg<0,uvfn=lambda u,v:(.002+u*.371,1-(.7502+.2495*(1-v)*1.0)),flag=SWAY,part=part,jit=0)
def signbox(g,c,w,h,uv,ry=0,part=.92,d=.06,frame=True):  # uv: (u0,v0,u1,v1) 간판 그림 자리(위가 0)
    with g.push(c[0],c[1],c[2],ry):
        if frame: g.box((0,0,-d/2),(w+.10,h+.10,d),'wood',(.8,.7,.6),part=part)
        u0,v0,u1,v1=uv; g.quad((-w/2,-h/2,.006),(w/2,-h/2,.006),(w/2,h/2,.006),(-w/2,h/2,.006),'sign',uv=((u0,1-v1),(u1,1-v1),(u1,1-v0),(u0,1-v0)),part=part,jit=0)
