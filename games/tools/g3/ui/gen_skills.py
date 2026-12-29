"""무예 그림 16장 → g3/assets/ui/skills.webp (4x4, 한 칸 200px) + skills.json. 어두운 먹 바탕에 돌가루 물감 빛깔의 붓질. 불 주홍, 얼음 쪽빛, 벼락 황토, 바람 옥빛, 검 흰색"""
import sys, json; sys.path.insert(0,__file__.rsplit('/',1)[0])
from ink import *
OUT=os.path.join(ROOT,'g3/assets/ui'); S=400; C=S/2
PAL=dict(fire=((62,16,8),(150,38,18),(232,92,34),(255,196,104)),ice=((14,30,44),(38,84,116),(116,176,206),(232,246,250)),thunder=((40,28,10),(120,84,24),(226,172,62),(255,240,186)),wind=((18,34,26),(52,92,70),(132,178,144),(232,244,226)),none=((30,24,20),(84,72,60),(190,176,154),(255,250,238)),ult=((36,10,8),(120,22,14),(206,44,28),(255,236,214)))
class Pic:
    def __init__(s,el,seed):
        s.el=el; s.p=[np.array(c,np.float32) for c in PAL[el]]; s.seed=seed; s.n=0; h=paper(S,S,seed%5+1); w=norm(fbm(S,S,.006,None,5,.55,seed=seed)); yy,xx=np.mgrid[0:S,0:S].astype(np.float32); r=np.hypot(xx-C,yy-C)/C; base=np.array((24,19,16),np.float32); k=(np.clip(1.15-r*.95,0,1)*(.35+.65*w))[...,None]; s.im=base*(1-k*.75)+s.p[0]*k*.95+(h[...,None]-.5)*9
    def layer(s): s.n+=1; return Ink(S,S,seed=s.seed*10+s.n)
    def put(s,k,col,kk=3.6,glow=0,gcol=None,gr=10,shade=None):
        a=k.alpha(kk); c=np.array(col if not isinstance(col,int) else s.p[col],np.float32)
        if glow: g=blur(a,gr)*glow; gc=s.p[gcol if gcol is not None else 1]; s.im=s.im+gc*g[...,None]*(1-s.im/300)
        if shade is not None: c=np.array(s.p[shade],np.float32)*(1-a[...,None])+c*a[...,None]
        s.im=s.im*(1-a[...,None])+c*a[...,None]
    def grad(s,k,c0,c1,kk=3.6,glow=0,gcol=1,gr=12,axis=1,lo=0,hi=1):
        a=k.alpha(kk); t=np.clip((np.linspace(0,1,S)-lo)/(hi-lo),0,1); t=t[:,None] if axis==0 else t[None,:]; t=np.broadcast_to(t,(S,S))[...,None]; c=np.array(s.p[c0] if isinstance(c0,int) else c0,np.float32)*(1-t)+np.array(s.p[c1] if isinstance(c1,int) else c1,np.float32)*t
        if glow: g=blur(a,gr)*glow; s.im=s.im+s.p[gcol]*g[...,None]*(1-s.im/300)
        s.im=s.im*(1-a[...,None])+c*a[...,None]
    def out(s):
        yy,xx=np.mgrid[0:S,0:S].astype(np.float32); r=np.hypot(xx-C,yy-C)/C; v=1-.42*smooth(.62,1.12,r); return Image.fromarray((s.im*v[...,None]).clip(0,255).astype(np.uint8))
D=dict(ink=1.05,dry=.45,grain=.7,streak=1.1,side=.3)
def P2(cx,cy,r,a): a=math.radians(a); return (cx+math.cos(a)*r,cy+math.sin(a)*r)
def arc(k,cx,cy,r,a0,a1,R,n=14,pr=None,sq=1.0,rot=0,**o):
    q=[]; 
    for i in range(n):
        t=i/(n-1); a=math.radians(a0+(a1-a0)*t); x,y=math.cos(a)*r,math.sin(a)*r*sq; rr=math.radians(rot); q.append((cx+x*math.cos(rr)-y*math.sin(rr),cy+x*math.sin(rr)+y*math.cos(rr),pr(t) if pr else math.sin(math.pi*min(1,t*1.15+.05))))
    k.stroke(q,R=R,**{**D,**o})
def flame(k,x,y,h,w,seed=0,lean=0,**o):
    """불꽃 혀: 아래가 넓고 끝이 휘어 가늘다"""
    r=np.random.default_rng(seed); s=1 if r.random()>.5 else -1; k.stroke([(x,y,.55),(x+w*.16*s,y-h*.22,1),(x-w*.20*s+lean*h*.2,y-h*.52,.78),(x+w*.12*s+lean*h*.5,y-h*.80,.42),(x+w*.30*s+lean*h*.8,y-h,.04)],R=w*.5,**{**D,'dry':.25,**o})
def sword(k,x0,y0,x1,y1,R,**o):
    """검: (x0,y0) 자루 끝 → (x1,y1) 칼끝"""
    dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; f=lambda t,p,off=0:(x0+dx*t-uy*off,y0+dy*t+ux*off,p); k.stroke([f(.24,.9),f(.5,1),f(.8,.86),f(.94,.5),f(1,.05)],R=R,**{**D,'dry':.12,'streak':.8,**o}); return f
def hilt(k,x0,y0,x1,y1,R):
    """환도: 고리 자루, 작은 코등이, 거의 곧은 날"""
    dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; f=lambda t,o=0,p=1:(x0+dx*t-uy*o,y0+dy*t+ux*o,p); q={**D,'dry':.10,'streak':.7}
    k.stroke([f(.27,0,.95),f(.5,0,1),f(.8,0,.92),f(.93,1,.6),f(1,3,.05)],R=R,**q); k.stroke([f(.075,0,.9),f(.16,0,1),f(.235,0,.9)],R=R*.62,**q); k.stroke([f(.245,-R*1.05,.7),f(.25,0,1),f(.245,R*1.05,.7)],R=R*.30,**q); k.stroke([(x0+math.cos(a)*R*.62,y0+math.sin(a)*R*.62,1) for a in np.linspace(0,6.6,22)],R=R*.24,**q)
def red_knot(k,x,y): k.stroke([(x,y+8,.8),(x-10,y+26,1),(x-8,y+44,1)],R=5,**D); [k.stroke([(x-9+i*4-6,y+46,1),(x-13+i*7-6,y+84+6*(i%2),.3)],R=5,**D) for i in range(4)]
def make(id):
    if id=='bonghwa':
        p=Pic('fire',1); k=p.layer(); [flame(k,40+i*36+(i%2)*8,372,150+90*math.sin(i*1.9)**2,62,seed=i) for i in range(10)]; p.put(k,1,glow=.9,gr=26); k=p.layer(); [flame(k,60+i*46,380,110+80*math.sin(i*2.3+1)**2,40,seed=20+i) for i in range(7)]; p.put(k,2,glow=.5,gcol=2,gr=16)
        k=p.layer(); hilt(k,262,22,186,336,30); p.grad(k,3,2,glow=.9,gcol=2,gr=22,axis=0,lo=.1,hi=.85); k=p.layer(); red_knot(k,262,24); p.put(k,(214,60,34)); k=p.layer(); k.stroke([(238,122,.5),(214,216,1),(196,296,.3)],R=6,**D); p.put(k,3,glow=.6,gcol=3,gr=6)
        k=p.layer(); [k.stroke([(196+math.cos(a)*18,330+math.sin(a)*10,1),(196+math.cos(a)*90,338+math.sin(a)*34,.8),(196+math.cos(a+.2)*170,346+math.sin(a+.2)*52,.05)],R=6,**D) for a in (0,.5,1.2,2,2.7,3.2)]; p.put(k,3,glow=.7,gcol=2,gr=8)
    elif id=='bulti':
        p=Pic('fire',2); k=p.layer(); arc(k,C,C+6,128,-200,150,17,20,sq=.92,dry=.9); p.put(k,1,glow=.8,gr=20); k=p.layer(); g=p.layer()
        for i in range(8):
            a=math.radians(i*45-90); cx,cy=C+math.cos(a)*118,C+6+math.sin(a)*112; ta=a+1.25; sword(k,cx-math.cos(ta)*44,cy-math.sin(ta)*44,cx+math.cos(ta)*46,cy+math.sin(ta)*46,13); g.stroke([(cx-math.cos(ta)*60,cy-math.sin(ta)*60,.1),(cx-math.cos(ta)*24,cy-math.sin(ta)*24,1),(cx+math.cos(ta)*20,cy+math.sin(ta)*20,.4)],R=20,**{**D,'dry':.6})
        p.put(g,2,glow=.6,gcol=2,gr=12); p.put(k,3,glow=.6,gcol=2,gr=8); k=p.layer(); k.stroke([(C-14,C+48,.6),(C-4,C+10,1),(C+2,C-22,.9),(C+2,C-34,.2)],R=17,**D); k.blot(C+3,C-42,12,0,0,1,.1); p.put(k,(18,13,10))
    elif id=='deulbul':
        p=Pic('fire',3)
        for j,(c,n,R0,sd) in enumerate(((1,9,150,1),(2,8,118,5),(3,6,78,9))):
            k=p.layer()
            for i in range(n):
                a=math.radians(-150+120*i/(n-1)); x,y=C-10+math.cos(a)*R0*.75,366+math.sin(a)*R0*.75; L=(96-j*18)*(.8+.4*math.sin(i*2.1+j)**2); k.stroke([(x-math.cos(a)*40,y-math.sin(a)*40,.6),(x,y,1),(x+math.cos(a+.3)*L*.6,y+math.sin(a+.3)*L*.6,.7),(x+math.cos(a-.15)*L*1.15,y+math.sin(a-.15)*L*1.15,.05)],R=30-j*7,**{**D,'dry':.35})
            p.put(k,c,glow=.6,gcol=min(2,c),gr=18)
        k=p.layer(); [k.stroke([(C-10+math.cos(a)*30,366+math.sin(a)*30,.6),(C-10+math.cos(a)*250,366+math.sin(a)*250,.1)],R=4,**D) for a in (-2.4,-1.9,-1.3,-.8)]; p.put(k,3,glow=.4,gcol=2,gr=6)
    elif id=='sohan':
        p=Pic('ice',4)
        for c,ds in ((1,((70,250,34),(150,200,44),(262,190,46),(344,240,34))),(2,((108,190,32),(206,120,46),(308,180,34)))):
            k=p.layer()
            for x,top,w in ds: b=356; m=(x-C)*.18; k.stroke([(x,b,1),(x+m*.5,(b+top)/2,.82),(x+m,top+20,.34),(x+m*1.1,top-14,.03)],R=w*.62,**{**D,'dry':.3,'asp':.95})
            p.put(k,c,glow=.5,gcol=1,gr=16)
        k=p.layer(); [k.stroke([(x-8,348,.5),(x-6+(x-C)*.09,(348+t)/2,.8),(x+(x-C)*.16,t+20,.05)],R=6,**D) for x,t in ((108,200),(206,126),(308,190),(262,206),(150,216))]; p.put(k,3,glow=.5,gcol=2,gr=6); k=p.layer(); k.stroke([(20,366,.3),(120,354,1),(260,362,1),(385,352,.2)],R=13,**{**D,'dry':.8}); p.put(k,3)
    elif id=='nunbora':
        p=Pic('ice',5); k=p.layer(); [k.stroke([(-20,y+40,.2),(120,y+16,1),(260,y-6,.8),(420,y-26,.05)],R=R,**{**D,'dry':.85}) for y,R in ((90,16),(140,24),(214,30),(276,24),(330,16))]; p.put(k,1,glow=.6,gr=18); k=p.layer(); [k.stroke([(20,y+20,.1),(150,y+4,1),(330,y-20,.05)],R=R,**{**D,'dry':.7}) for y,R in ((120,8),(178,12),(244,14),(302,9))]; p.put(k,2,glow=.4,gr=8,gcol=2)
        k=p.layer(); k.stroke([(176,316,.5),(214,262,.9),(250,204,1),(270,168,.8)],R=25,**D); k.stroke([(214,262,.8),(168,268,.7),(116,300,.2)],R=17,**D); k.stroke([(262,196,.7),(310,206,.6),(348,180,.2)],R=11,**D); k.blot(286,142,20,0,0,1,.1); k.stroke([(252,140,.4),(288,128,1),(322,136,.3)],R=7,**D); p.put(k,(14,16,20)); k=p.layer(); [k.blot(*q,0,0,1,.3) for q in ((70,70,7),(330,90,6),(352,250,8),(60,220,5),(220,60,5),(130,360,6),(300,340,5),(372,170,4))]; p.put(k,3,glow=.7,gcol=2,gr=5)
    elif id=='godeureum':
        p=Pic('ice',6); k=p.layer(); [k.stroke([(x,t-70,.9),(x-4,t-10,1),(x-10,t+l*.6,.6),(x-14,t+l,.03)],R=w,**{**D,'dry':.25}) for x,t,l,w in ((62,50,130,17),(130,20,170,22),(214,40,230,27),(300,10,170,22),(362,60,120,16))]; p.put(k,2,glow=.6,gcol=1,gr=16); k=p.layer(); [k.stroke([(x-5,t-60,.6),(x-8,t,1),(x-13,t+l*.7,.1)],R=w,**D) for x,t,l,w in ((62,50,130,5),(130,20,170,7),(214,40,230,9),(300,10,170,7),(362,60,120,5))]; p.put(k,3,glow=.5,gcol=2,gr=7)
        k=p.layer(); [k.stroke([(200+math.cos(a)*16,346+math.sin(a)*6,1),(200+math.cos(a)*110,346+math.sin(a)*40,.05)],R=9,**D) for a in (0,.7,2.3,3.1,-.5,-2.7,-1.2,-1.9)]; p.put(k,3,glow=.6,gcol=2,gr=10); k=p.layer(); arc(k,200,346,120,-10,200,8,sq=.3,dry=.9); p.put(k,2)
    elif id=='cheondung':
        p=Pic('thunder',7); k=p.layer()
        for a0,sd in ((-150,1),(-100,2),(-60,3),(-20,4),(195,5)):
            r=np.random.default_rng(sd); a=math.radians(a0); x,y=C+math.cos(a)*78,C+20+math.sin(a)*70; q=[(x,y,.7)]
            for j in range(4): a2=a+(.75 if j%2 else -.75); L=36+14*r.random(); x+=math.cos(a2)*L; y+=math.sin(a2)*L; q.append((x,y,.85-.19*j))
            k.stroke(np.array([(q[i][0]+(q[i+1][0]-q[i][0])*t,q[i][1]+(q[i+1][1]-q[i][1])*t,q[i][2]) for i in range(4) for t in np.linspace(0,1,40,endpoint=False)]),R=10,raw=True,**{**D,'dry':.1})
        p.put(k,3,glow=1.0,gcol=2,gr=16); k=p.layer(); arc(k,C,C+24,74,0,360,74,26,pr=lambda t:.9,sq=.95,dry=.2); [k.blot(C,C+24,64,0,0,.9,.1)]; p.put(k,(96,32,20)); k=p.layer(); arc(k,C,C+24,76,-90,275,11,26,pr=lambda t:1,sq=.96); p.put(k,(30,20,14)); k=p.layer(); arc(k,C,C+24,50,-90,270,7,20,pr=lambda t:.9); k.stroke([(C-24,C+4,.6),(C-6,C+22,1),(C-26,C+44,.8)],R=11,**D); k.stroke([(C+24,C+46,.6),(C+8,C+24,1),(C+28,C+4,.8)],R=11,**D); p.put(k,2,glow=.4,gcol=2,gr=8)
    elif id=='byeorak':
        p=Pic('thunder',8); pts=[(372,16),(262,128),(300,150),(168,254),(204,272),(26,388)]
        for c,R,g in ((1,34,.9),(2,20,.8),(3,9,.9)):
            k=p.layer(); q=[(pts[i][0]+(pts[i+1][0]-pts[i][0])*t,pts[i][1]+(pts[i+1][1]-pts[i][1])*t,(.7 if i<1 else 1)*(1 if i<4 else 1-t*.95)) for i in range(5) for t in np.linspace(0,1,90,endpoint=False)]; k.stroke(q,R=R,raw=True,**{**D,'dry':.15}); p.put(k,c,glow=g,gcol=min(2,c),gr=18)
        k=p.layer(); [k.stroke(q,R=5,**{**D,'dry':.1}) for q in ([(270,132,.8),(330,190,.5),(322,214,.6),(376,260,.05)],[(172,250,.8),(110,226,.5),(112,196,.6),(50,170,.05)],[(300,150,.7),(250,196,.5),(262,220,.5),(236,250,.05)])]; p.put(k,3,glow=.8,gcol=2,gr=9)
    elif id=='hoeori':
        p=Pic('wind',9)
        for c,R,dr,sd in ((1,24,.8,0),(2,15,.7,8),(3,7,.6,14)):
            k=p.layer(); [arc(k,C+math.sin(i*1.3)*10,354-i*46+(sd*.5),30+i*22,200-sd*2,-30+sd*3,R*(.6+.09*i),16,sq=.30,rot=-7,dry=dr) for i in range(8)]; p.put(k,c,glow=.35,gcol=1,gr=12)
        k=p.layer(); [k.stroke([(x,y,.9),(x+14*s,y-8,.5),(x+26*s,y+2,.05)],R=5,**D) for x,y,s in ((60,290,1),(330,250,-1),(50,150,1),(350,120,-1),(300,330,-1),(110,60,1))]; p.put(k,3); k=p.layer(); k.stroke([(C-8,360,.7),(C,300,1),(C+6,262,.5)],R=13,**D); p.put(k,(16,14,12))
    elif id=='taebaek':
        p=Pic('wind',10); k=p.layer(); k.stroke([(-10,330,.6),(60,240,.9),(118,150,1),(150,118,.7),(196,190,.9),(236,232,.8),(280,180,.9),(306,156,.6),(352,240,.8),(420,330,.6)],R=20,**{**D,'dry':.6}); p.put(k,1,glow=.3,gr=12); k=p.layer()
        for y,R,b in ((110,20,40),(180,30,60),(262,34,50),(330,22,30)): k.stroke([(-30,y+20,.3),(80,y-b*.4,1),(200,y+b*.2,1),(300,y-b*.3,.8),(372,y-b*.9,.7),(352,y-b*1.5,.5),(318,y-b*1.2,.1)],R=R,**{**D,'dry':.95,'streak':1.5})
        p.put(k,2,glow=.4,gcol=1,gr=14); k=p.layer(); [k.stroke([(10,y,.1),(130,y-14,1),(280,y+4,.05)],R=8,**{**D,'dry':.8}) for y in (140,214,296)]; p.put(k,3,glow=.3,gcol=2,gr=6)
    elif id=='choseung':
        p=Pic('none',11); pr=lambda t:math.sin(math.pi*t)**.8
        for c,R,rr,g in ((1,58,128,.8),(2,40,138,.7),(3,24,150,.8)): k=p.layer(); arc(k,C-34,C+10,rr,-118,96,R,24,pr=pr,dry=.55 if c<3 else .3,rot=-14,streak=1.4,side=-.5); p.put(k,c,glow=g,gcol=min(c,2),gr=18)
        k=p.layer(); [k.stroke([(C-120+i*10,C+(i-2)*52+20,.1),(C-30+i*14,C+(i-2)*46+4,.8),(C+40,C+(i-2)*30,.05)],R=6,**{**D,'dry':.8}) for i in range(5)]; p.put(k,2); k=p.layer(); [k.blot(C+150-i*26,C-128+i*64+6*(i%2),5-i%3,0,0,1,.3) for i in range(5)]; p.put(k,3)
    elif id=='ttangullim':
        p=Pic('none',12); k=p.layer(); [arc(k,C,292,60+i*52,0,360,13+i*3,26,pr=lambda t:.9,sq=.36,dry=.9) for i in range(3)]; p.put(k,1,glow=.4,gr=10); k=p.layer(); r=np.random.default_rng(3)
        for a in (-2.9,-2.3,-1.0,-.35,.4,1.2,1.9,2.6): x,y=C,292; q=[(x,y,1)]; b=a; [q.append((q[-1][0]+math.cos(b+r.normal(0,.5))*44,q[-1][1]+math.sin(b+r.normal(0,.5))*18,.9-.26*j)) for j in range(4)]; k.stroke(q,R=9,**{**D,'dry':.1})
        p.put(k,3,glow=.8,gcol=2,gr=9); k=p.layer(); hilt(k,C+92,18,C-8,310,25); p.grad(k,3,2,glow=.5,gcol=2,gr=12,axis=0); k=p.layer(); red_knot(k,C+92,18); p.put(k,(196,44,28)); k=p.layer(); [k.stroke([(x,y,1),(x+s*8,y-20,.5)],R=9,**D) for x,y,s in ((70,220,-1),(110,180,-1),(330,214,1),(290,176,1),(356,264,1),(44,268,-1))]; p.put(k,2)
    elif id=='bunsin':
        p=Pic('none',13)
        def man(k,x,s,y=360): f=lambda a,b,q:(x+a*s,y+b*s,q); k.stroke([f(-34,0,.5),f(-20,-70,.9),f(0,-130,1),f(8,-170,.8)],R=26*s,**D); k.stroke([f(-8,-60,.8),f(18,-30,.8),f(36,0,.4)],R=17*s,**D); k.stroke([f(4,-160,.8),f(42,-140,.8),f(74,-168,.5)],R=11*s,**D); k.blot(*f(16,-200,0)[:2],17*s,0,0,1,.1); k.stroke([f(-18,-206,.4),f(16,-214,1),f(50,-206,.4)],R=7*s,**D); k.stroke([f(74,-168,.8),f(110,-230,.9),f(132,-276,.05)],R=5*s,**D)
        k=p.layer(); man(k,96,.86); man(k,300,.86); p.put(k,1,kk=1.5,glow=.4,gr=16); k=p.layer(); man(k,140,.96,366); man(k,252,.96,366); p.put(k,2,kk=.9); k=p.layer(); man(k,192,1.18,384); p.put(k,3,glow=.5,gcol=2,gr=10); k=p.layer(); k.stroke([(176,250,.9),(150,262,.8),(96,240,.7),(40,262,.1)],R=10,**D); p.put(k,(196,44,28))
    elif id=='bonguk':
        p=Pic('none',14); k=p.layer(); arc(k,C,C+10,136,150,-40,24,20,sq=.9,dry=.8); p.put(k,1,glow=.5,gr=14); k=p.layer(); hilt(k,66,344,344,48,22); p.grad(k,2,3,glow=.7,gcol=2,gr=12); k=p.layer(); red_knot(k,66,344); p.put(k,(196,44,28)); k=p.layer(); k.stroke([(150,262,.4),(240,164,1),(330,66,.1)],R=4,**D); p.put(k,(255,255,255),glow=.4,gcol=3,gr=5)
    elif id=='gwonbeop':
        p=Pic('none',15); k=p.layer(); [k.stroke([(C+math.cos(a)*96,C+math.sin(a)*92,.9),(C+math.cos(a)*150,C+math.sin(a)*146,.7),(C+math.cos(a)*204,C+math.sin(a)*198,.05)],R=13,**{**D,'dry':.8}) for a in np.linspace(0,6.283,13)[:-1]]; p.put(k,1,glow=.5,gr=14)
        k=p.layer(); [k.stroke([(x,y,1),(x+2,y+44,1),(x-4,y+66,.8)],R=25,**{**D,'dry':.1}) for x,y in ((126,134),(172,122),(220,122),(264,136))]; k.stroke([(110,216,.9),(160,240,1),(230,240,1),(286,214,.8)],R=36,**{**D,'dry':.1}); k.stroke([(150,262,1),(176,320,1),(180,400,1)],R=46,**{**D,'dry':.15}); k.stroke([(214,300,1),(212,400,1)],R=40,**{**D,'dry':.15}); p.put(k,2,glow=.4,gcol=2,gr=10); k=p.layer(); k.stroke([(100,196,.7),(140,222,1),(196,214,.9),(214,196,.5)],R=20,**{**D,'dry':.2}); p.put(k,3); k=p.layer(); [k.stroke([(x,132,.4),(x+3,180,.9),(x-2,204,.2)],R=3.4,**D) for x in (150,197,243)]; k.stroke([(98,214,.3),(150,244,.9),(214,228,.3)],R=4,**D); k.stroke([(140,322,.8),(190,334,1),(246,320,.6)],R=5,**D); p.put(k,(30,22,18))
    elif id=='mumyeonggeom':
        p=Pic('ult',16); yy,xx=np.mgrid[0:S,0:S].astype(np.float32); sun=smooth(104,96,np.hypot(xx-C,yy-C+4)); p.im=p.im*(1-sun[...,None]*.9)+np.array((176,34,22),np.float32)*sun[...,None]*.9*(.8+.3*paper(S,S,3)[...,None])
        k=p.layer(); k.stroke([(18,118,.3),(110,96,1),(250,128,.9),(392,84,.1)],R=36,**{**D,'dry':1.0,'streak':1.6}); k.stroke([(384,196,.3),(280,214,1),(150,196,1),(8,252,.1)],R=40,**{**D,'dry':1.0,'streak':1.6}); p.put(k,(16,11,9),kk=4.4); k=p.layer(); k.stroke([(270,6,.2),(238,120,1),(188,250,1),(120,396,.1)],R=30,**{**D,'dry':.6,'streak':1.4}); p.put(k,3,glow=.8,gcol=2,gr=16,kk=4.4); k=p.layer(); [k.blot(*q,0,0,1,.4) for q in ((330,140,7),(352,160,4),(60,290,6),(92,320,4),(300,60,4),(250,300,5),(220,340,3))]; p.put(k,(16,11,9))
    return p.out()
NAMES='bonghwa bulti deulbul sohan nunbora godeureum cheondung byeorak hoeori taebaek choseung ttangullim bunsin bonguk gwonbeop mumyeonggeom'.split()
if __name__=='__main__':
    Z=200; sh=Image.new('RGB',(Z*4,Z*4))
    for i,n in enumerate(NAMES): im=make(n).resize((Z,Z),Image.LANCZOS); sh.paste(im,(i%4*Z,i//4*Z))
    sh.save(OUT+'/skills.webp',quality=84,method=6); json.dump({'names':NAMES,'cols':4},open(ROOT+'/art/g3ui/src/meta/skills.json','w')); sh.save(ROOT+'/art/g3ui/out/skills.png'); print(os.path.getsize(OUT+'/skills.webp'))
