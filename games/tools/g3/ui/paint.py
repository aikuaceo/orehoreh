"""수묵 풍경 도구: 산(바림+준), 안개, 소나무, 풀, 물, 길, 집, 사람 … 모두 ink.py 의 붓으로 그린다."""
from ink import *
def ridge(w,base,amp,fr,seed,oct=6,gain=.52,sharp=1.0,peaks=None):
    """능선 높이(y 배열). peaks: [(x중심,너비,높이)…] 로 봉우리를 더한다"""
    n=fbm(w,1,fr,None,oct,gain,ox=seed*131.7,oy=seed*7.3,seed=seed)[0]; n=(n-n.mean())/(n.std()+1e-6)*.33; n=np.sign(n)*np.abs(n)**sharp; y=base-n*amp; x=np.arange(w)
    for c,wd,h in peaks or []: t=np.abs(x-c)/wd; y-=h*np.clip(1-t,0,1)**1.15*(1+.10*np.sin(x*.05+seed))
    return y.astype(np.float32)
def mount(k,y,dens=.5,fade=200,edge=.6,soft=2.2,mist=.0,seed=0,grain=.4,floor=None):
    """능선 y 아래를 먹으로 바림한다. 위(능선)가 짙고 아래로 갈수록 안개에 묻힌다"""
    h,w=k.h,k.w; yy=np.arange(h,dtype=np.float32)[:,None]; d=yy-y[None]; n=norm(fbm(w,h,.0085,.013,5,.58,seed=seed+17)); f=fade*(.55+.9*n); body=smooth(-1.2*soft,1.2*soft,d)*np.exp(-np.clip(d,0,None)/f); rim=np.exp(-np.clip(d,0,None)/(fade*.09+4))*smooth(-soft,soft,d); g=1+grain*(k.H-.5); v=(body*(.52+.5*n)+rim*edge*(.35+.8*n))*dens*g
    if floor is not None: v*=1-smooth(floor[0],floor[1],yy)
    k.D+=v.astype(np.float32)
def texture(k,y,n=400,ln=(20,90),R=(2,6),dens=(.35,.8),depth=160,slope=1.0,seed=0,x0=0,x1=None,dry=.8,side=.4,density_top=1.6):
    """준: 능선에서 골을 따라 흘러내리는 마른 붓질. 기울기에 맞춰 방향이 바뀐다"""
    r=np.random.default_rng(seed+5); w=k.w; x1=x1 or w; g=np.gradient(blur(y[None],7)[0]) 
    for i in range(n):
        x=x0+(x1-x0)*r.random(); xi=int(np.clip(x,0,w-1)); d=depth*r.random()**density_top; yy=y[xi]+d+r.normal(0,3); s=np.clip(g[xi]*1.1,-1.6,1.6); L=ln[0]+(ln[1]-ln[0])*r.random()**1.5; a=math.atan2(1.0,s*1.0) if abs(s)>.12 else math.pi/2+r.normal(0,.35); a+=r.normal(0,.22)*slope
        q=[]; px,py=x,yy
        for j in range(5): t=j/4; q.append((px,py,[.25,1,.8,.55,.08][j])); a+=r.normal(0,.16); px+=math.cos(a)*L/4; py+=math.sin(a)*L/4
        k.stroke(q,R=R[0]+(R[1]-R[0])*r.random()**1.6,ink=.75+.3*r.random(),dry=dry,grain=1.05,amt=dens[0]+(dens[1]-dens[0])*r.random()**1.4*(1-.5*d/depth),streak=1.0,side=side if s>0 else -side,step=1.4)
def outline(k,y,R=4,dens=.9,seed=0,gap=.18,x0=0,x1=None,seg=(40,160)):
    """능선 윤곽을 끊어지는 붓선으로"""
    r=np.random.default_rng(seed+6); w=k.w; x=x0; x1=x1 or w
    while x<x1-6:
        L=seg[0]+(seg[1]-seg[0])*r.random(); e=min(x+L,x1-2)
        if r.random()>gap:
            xs=np.linspace(x,e,max(4,int(L/12))); m=len(xs); q=[(float(a),float(y[int(a)]+r.normal(0,.7)),float((.25+.95*math.sin(math.pi*min(1,(j+.6)/(m*.42+.6))*.5 if j<m*.42 else math.pi*(1-(j-m*.42)/(m*.62))*.5))*(.65+.5*r.random()))) for j,a in enumerate(xs)]; k.stroke(q,R=R*(.6+.7*r.random()),ink=.95,dry=.12,grain=.85,amt=dens*(.7+.3*r.random()),streak=.9,side=.4,step=1.1)
        x=e-L*.05*r.random()
def dots(k,y,n=300,depth=60,R=(1.5,4),dens=(.5,.95),seed=0,x0=0,x1=None,flat=.5):
    """미점: 숲을 나타내는 짧은 먹점"""
    r=np.random.default_rng(seed+8); x1=x1 or k.w
    for i in range(n): x=x0+(x1-x0)*r.random(); d=depth*r.random()**1.8; yy=y[int(np.clip(x,0,k.w-1))]+d-2; z=R[0]+(R[1]-R[0])*r.random()**1.5; k.stroke([(x-z*1.5,yy+r.normal(0,1),.6),(x,yy,1),(x+z*1.6,yy+r.normal(0,1),.35)],R=z*(1-flat*.3),ink=1.0,dry=.05,grain=.8,amt=dens[0]+(dens[1]-dens[0])*r.random(),streak=.3)
def mist(k,mask,amt=.9): k.D*=(1-np.clip(mask,0,1)*amt).astype(np.float32)
def band(k,y0,y1,soft=60,seed=0,amt=.9,wob=60):
    """가로로 흐르는 안개 띠"""
    h,w=k.h,k.w; yy=np.arange(h,dtype=np.float32)[:,None]; n=(fbm(w,h,.0028,.009,4,.5,seed=seed+71)-.5)*2*wob; m=smooth(y0-soft,y0+soft*.3,yy+n)*(1-smooth(y1-soft*.3,y1+soft,yy+n)); mist(k,m*(.75+.5*norm(fbm(w,h,.004,.012,4,.5,seed=seed+72))),amt)
def pine(k,x,y,s=1.0,seed=0,lean=.12,dens=1.0,layers=6):
    """소나무: 굽은 줄기와 납작한 솔잎 층"""
    r=np.random.default_rng(seed+31); H=120*s; q=[]; px,py=x,y; a=-math.pi/2+lean*(1 if r.random()>.5 else -1)
    for j in range(7): q.append((px,py,[.9,1,.85,.72,.6,.42,.2][j])); a+=r.normal(0,.20); a=a*.9+(-math.pi/2)*.1; px+=math.cos(a)*H/6; py+=math.sin(a)*H/6
    k.stroke(q,R=5.6*s,ink=1.0,dry=.18,grain=.9,amt=.95*dens,streak=1.0,side=.4)
    for j in range(layers):
        t=.34+.66*j/(layers-1); i=min(6,int(t*6)); f=t*6-i; bx=q[i][0]+(q[min(6,i+1)][0]-q[i][0])*f; by=q[i][1]+(q[min(6,i+1)][1]-q[i][1])*f; d=1 if (j+seed)%2 else -1; W=(44-24*t)*s*(.8+.5*r.random()); ex,ey=bx+d*W*.62,by-4*s+r.normal(0,4)*s; k.stroke([(bx,by,.8),((bx+ex)/2,(by+ey)/2+3*s,.6),(ex,ey,.3)],R=2.5*s,amt=.95*dens,ink=1,dry=.1)
        for e in range(int(20+16*(1-t))):
            u=r.random(); cx=bx+(ex-bx)*(.15+1.05*u)+r.normal(0,5)*s; cy=by+(ey-by)*u-3*s+r.normal(0,2.6)*s; ln=(6+6*r.random())*s; aa=-math.pi/2+r.normal(0,.95); k.stroke([(cx,cy,.8),(cx+math.cos(aa)*ln,cy+math.sin(aa)*ln*.7,.15)],R=1.35*s,ink=1.1,dry=.05,amt=dens*(.6+.4*r.random()),hair=.8,nb=9,streak=.2)
        k.blot((bx+ex)/2,(by+ey)/2-3*s,W*.20,0,1.6,.34*dens,.7)
def grass(k,x,y,s=1.0,n=9,seed=0,lean=.25,dens=1.0,h=26):
    r=np.random.default_rng(seed+41)
    for i in range(n): a=-math.pi/2+lean+r.normal(0,.42); L=h*s*(.5+.8*r.random()); bx=x+r.normal(0,5)*s; b=r.normal(.25,.3); k.stroke([(bx,y,.6),(bx+math.cos(a)*L*.5,y+math.sin(a)*L*.55,.9),(bx+math.cos(a+b)*L,y+math.sin(a+b)*L,.05)],R=1.5*s,ink=1.0,dry=.1,amt=dens*(.55+.45*r.random()),hair=.8,nb=10,streak=.4)
def reeds(k,x0,x1,y,n=60,s=1,seed=0,dens=.9):
    r=np.random.default_rng(seed+43)
    for i in range(n): grass(k,x0+(x1-x0)*r.random(),y+r.normal(0,6)*s,s*(.6+.9*r.random()),n=3,seed=seed*97+i,lean=.3,dens=dens*(.4+.6*r.random()),h=44)
def water(k,y0,y1,x0=0,x1=None,n=90,seed=0,dens=.35,R=(1.2,3),persp=1.6):
    """물결: 가까울수록 굵고 성긴 가로 붓질"""
    r=np.random.default_rng(seed+47); x1=x1 or k.w
    for i in range(n): t=r.random()**.8; y=y0+(y1-y0)*t**persp; L=(26+190*t)*(.5+r.random()); x=x0+(x1-x0)*r.random(); k.stroke([(x-L/2,y,.1),(x-L*.2,y-1-1.5*t,.9),(x+L*.2,y+1+1.5*t,.8),(x+L/2,y,.05)],R=R[0]+(R[1]-R[0])*t,ink=.8,dry=.3,grain=1.0,amt=dens*(.5+.6*r.random()),streak=1.1)
def choga(k,x,y,s=1.0,dens=1.0,seed=0,snow=False):
    """초가집: 둥근 지붕, 벽, 문"""
    f=lambda a,b,p=1:(x+a*s,y+b*s,p); O=dict(ink=1.05,dry=.12,grain=.8,streak=.8,amt=dens)
    k.stroke([f(-46,-26,.4),f(-34,-44,.9),f(0,-54,1),f(34,-44,.9),f(48,-24,.4)],R=8*s,**{**O,'amt':dens*(.35 if snow else .85)}); 
    if not snow: k.stroke([f(-44,-28,.7),f(0,-40,1),f(44,-27,.6)],R=9*s,**{**O,'amt':dens*.7,'dry':.4})
    k.stroke([f(-52,-22,.5),f(0,-26,.8),f(53,-21,.3)],R=2.6*s,**O)
    for a in (-34,-12,12,34): k.stroke([f(a,-23,.7),f(a+.6,0,.8)],R=1.7*s,**O)
    k.stroke([f(-40,1,.4),f(0,2,.8),f(42,1,.3)],R=2.0*s,**O); k.stroke([f(-10,-18,.7),f(-10,0,.7)],R=5*s,**{**O,'amt':dens*.55}); k.stroke([f(16,-13,.8),f(30,-13,.8)],R=4*s,**{**O,'amt':dens*.35})
def walker(k,x,y,s=1.0,kind='man',dir=1,seed=0,dens=1.0):
    """멀리 걷는 사람: man woman(머리 짐) porter(지게) elder(지팡이) child soldier ox"""
    r=np.random.default_rng(seed+53); f=lambda a,b,p=1:(x+a*s*dir,y+b*s,p); O=dict(ink=1.1,dry=.06,grain=.6,streak=.5,amt=dens,hair=.8); j=r.normal(0,.7)
    if kind=='ox':
        k.stroke([f(-15,-17,.6),f(-8,-20,1),f(6,-19,1),f(13,-17,.7)],R=5.6*s,**O); k.stroke([f(13,-18,.8),f(20,-21,1),f(24,-17,.6)],R=3*s,**O); [k.stroke([f(a,-14,.8),f(a+b,0,.6)],R=1.5*s,**O) for a,b in ((-12,-2),(-8,2),(7,-1),(11,3))]; k.stroke([f(19,-24,.6),f(24,-28,.2)],R=1*s,**O); return
    c=.62 if kind=='child' else 1
    g=lambda a,b,p=1:f(a*c,b*c,p)
    k.stroke([g(-1,-24,.7),g(0+j*.3,-17,1),g(-.5,-10,.9),g(0,-7,.6)],R=3.9*s*c,**O)          # 몸
    k.stroke([g(-1,-9,.8),g(-4,-4,.7),g(-5,0,.5)],R=1.8*s*c,**O); k.stroke([g(0,-9,.8),g(3,-4,.7),g(4.5,0,.5)],R=1.8*s*c,**O)
    k.blot(*g(.6,-29.5)[:2],2.7*s*c,0,0,dens,.15); k.stroke([g(1,-22,.8),g(5,-17,.7),g(6,-14,.4)],R=1.3*s*c,**O)
    if kind=='woman': k.blot(*g(.5,-36)[:2],5.2*s,0,.35,dens*.75,.3); k.stroke([g(-2,-13,.8),g(-1,-4,1.2)],R=4*s,**{**O,'amt':dens*.8})
    if kind=='porter': k.stroke([g(-4,-34,.6),g(-6,-12,.8),g(-9,-6,.3)],R=1.2*s,**O); k.stroke([g(-13,-31,.9),g(-7,-35,1),g(-2,-33,.7)],R=5*s,**{**O,'amt':dens*.8}); k.stroke([g(-12,-24,.9),g(-5,-25,.8)],R=4*s,**{**O,'amt':dens*.7}); k.stroke([g(7,-16,.5),g(8,1,.6)],R=.9*s,**O)
    if kind=='elder': k.stroke([g(-4,-33,.6),g(1,-33.5,1),g(6,-32.6,.5)],R=1.2*s,**O); k.stroke([g(0,-37,1),g(1,-33,1)],R=2.2*s,**O); k.stroke([g(6,-15,.5),g(8,1,.6)],R=.9*s,**O)
    if kind=='soldier': k.stroke([g(-3.5,-30.6,.7),g(1,-33,1),g(5,-30.6,.7)],R=2*s,**O); k.stroke([g(-6,-33,.5),g(2,-20,.8),g(7,-13,.5)],R=1*s,**O); k.stroke([g(-4,-21,1),g(-5,-14,.8)],R=3*s,**O)
def bird(k,x,y,s=1): k.stroke([(x-9*s,y-3*s,.1),(x-3*s,y-4*s,.8),(x,y,.7)],R=1.3*s,dry=.05); k.stroke([(x,y,.7),(x+4*s,y-5*s,.8),(x+11*s,y-3*s,.05)],R=1.3*s,dry=.05)
def on_paper(k,seed=3,base=(240,231,212),kk=1.9,red=None):
    """한지 위에 얹어 완성 그림(RGB)으로"""
    from gen_base import paper_rgb
    n=640; p=paper_rgb(n,seed,base); p=np.tile(p,(k.h//n+1,k.w//n+1,1))[:k.h,:k.w].astype(np.float32); a=k.alpha(kk)[...,None]; lo=np.array((58,60,66),np.float32); hi=np.array((20,17,14),np.float32); c=lo+(hi-lo)*np.clip(a,0,1); o=p*(1-a)+np.minimum(c,p)*a
    if red is not None: ra=red.alpha(2.6)[...,None]; o=o*(1-ra)+np.array((172,34,26),np.float32)*ra*(.55+.45*o/255)
    return Image.fromarray(o.clip(0,255).astype(np.uint8))
