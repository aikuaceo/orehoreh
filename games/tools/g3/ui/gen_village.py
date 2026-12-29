"""마을 건물 그림(먹 선과 옅은 채색, 비스듬히 내려다본 모양) → g3/assets/ui/village.webp
   6x7 칸, 한 칸 320x314. 순서: 건물 12채 x 세 모양(1·3·5단계), 마지막 줄 첫 칸은 빈 터. 바닥 가운데는 칸의 (.49,.701)."""
import sys, json; sys.path.insert(0,__file__.rsplit('/',1)[0])
from ink import *
SC=4/3; W,H=int(480*SC),int(471*SC); K=2.72; CX,CY=236,330     # 좌표는 480x420 눈금으로 쓰고, 그릴 때 SC 배로 키운다
TH=(204,168,104); TL=(84,94,106); WL=(224,206,172); WD=(142,104,68); CV=(168,164,128); ST=(168,164,152); DK=(58,46,38); WH=(240,234,218); RD=(176,42,28); SOIL=(150,122,88)
_n={}
def noise(s):
    if s not in _n: _n[s]=(norm(fbm(W,H,.014,None,4,.6,seed=s)),norm(fbm(W,H,.07,None,3,.6,seed=s+9)))
    return _n[s]
class V:
    def __init__(s,seed): s.k=Ink(W,H,seed=seed); s.c=np.zeros((H,W,3),np.float32); s.a=np.zeros((H,W),np.float32); s.seed=seed; s.r=np.random.default_rng(seed); s.n=0
    def P(s,x,y,z=0): return (CX+(x-y)*K*.86,CY+(x+y)*K*.43-z*K)
    def poly(s,q,col,a=1,shade=.22,soft=.6):
        i=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(i).polygon([(float(p[0])*2*SC,float(p[1])*2*SC) for p in q],fill=255); m=blur(np.asarray(i.resize((W,H),Image.LANCZOS),np.float32)/255,soft*SC)*a; n1,n2=noise(s.seed%3+2); c=np.array(col,np.float32)*(1-shade*.5+shade*(.6*n1+.4*n2))[...,None]
        s.flush(); s.c=s.c*(1-m[...,None])+c*m[...,None]; s.a=s.a*(1-m)+m; return m
    def q(s,pts,col,**o): return s.poly([s.P(*p) for p in pts],col,**o)
    def flush(s,col=(26,21,17)):
        if not s.n: return
        a=s.k.alpha(2.4)[...,None]; s.c=s.c*(1-a)+np.array(col,np.float32)*a; s.a=1-(1-s.a)*(1-a[...,0]); s.seed2=getattr(s,'seed2',s.seed)+1; s.k=Ink(W,H,seed=s.seed2); s.n=0
    def l2(s,p,R=1.6,d=.95,**o): z=dict(ink=1.1,dry=.12,grain=.6,streak=.6,amt=d,hair=1.0); z.update(o); m=len(p); s.k.stroke([(a[0]*SC,a[1]*SC,a[2] if len(a)>2 else (.75 if i in (0,m-1) else 1)) for i,a in enumerate(p)],R=R*SC*.94,**z); s.n+=1
    def blot(s,x,y,r,*a): s.k.blot(x*SC,y*SC,r*SC,*a); s.n+=1
    def l(s,p,R=1.6,d=.95,**o): s.l2([s.P(*a) for a in p],R,d,**o)
    def out(s): s.flush(); return np.dstack([s.c,np.clip(s.a,0,1)*255]).clip(0,255).astype(np.uint8)
    # ── 조각
    def shadow(s,x0,y0,x1,y1,a=.26): q=[s.P(x0-3,y1+3),s.P(x1+12,y1+5),s.P(x1+14,y0),s.P(x1,y0-4),s.P(x0,y0)]; i=Image.new('L',(W,H),0); ImageDraw.Draw(i).polygon([(x*SC,y*SC) for x,y in q],fill=255); m=blur(np.asarray(i,np.float32)/255,7*SC)*a; s.c=s.c*(1-m[...,None])+np.array((40,30,20),np.float32)*m[...,None]; s.a=s.a*(1-m)+m
    def box(s,x0,y0,x1,y1,z0,z1,col,top=None,R=1.5,front=1.0,side=.80):
        s.q([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],[c*front for c in col]); s.q([(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],[c*side for c in col])
        if top is not False: s.q([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],top or [min(255,c*1.10) for c in col])
        s.l([(x0,y1,z0),(x0,y1,z1)],R); s.l([(x1,y1,z0),(x1,y1,z1)],R*.8); s.l([(x1,y0,z0),(x1,y0,z1)],R*.9); s.l([(x0,y1,z0),(x1,y1,z0),(x1,y0,z0)],R*1.1)
        if top is not False: s.l([(x0,y1,z1),(x1,y1,z1),(x1,y0,z1)],R*.8); s.l([(x0,y1,z1),(x0,y0,z1),(x1,y0,z1)],R*.8)
    def F(s,y1): return lambda u,z:(u,y1,z)
    def door(s,x0,x1,y,z1,col=DK,lat=False,z0=0):
        s.q([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],col); s.l([(x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0)],1.0)
        if lat: [s.l([(x0+(x1-x0)*t,y,z0),(x0+(x1-x0)*t,y,z1)],.7,.8) for t in (.33,.66)]; [s.l([(x0,y,z0+(z1-z0)*t),(x1,y,z0+(z1-z0)*t)],.7,.8) for t in (.3,.6)]
    def sdoor(s,x,y0,y1,z0,z1,col=WH): s.q([(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)],[c*.86 for c in col]); s.l([(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1),(x,y0,z0)],.9); s.l([(x,(y0+y1)/2,z0),(x,(y0+y1)/2,z1)],.6,.8)
    def roof(s,x0,y0,x1,y1,h,rh,kind='thatch',o=6,hip=.45):
        ym=(y0+y1)/2; e=h-2.5; r0,r1=x0-o+(ym-y0+o)*hip,x1+o-(ym-y0+o)*hip; lift=3.2 if kind=='tile' else -.6; col=TH if kind=='thatch' else TL if kind=='tile' else WD
        fr=[(x0-o,y1+o,e+lift),(x0+(x1-x0)*.25,y1+o,e+.2),(x1-(x1-x0)*.25,y1+o,e+.2),(x1+o,y1+o,e+lift),(r1,ym,h+rh),(r0,ym,h+rh)]; sd=[(x1+o,y1+o,e+lift),(x1+o,ym,e),(x1+o,y0-o,e+lift),(r1,ym,h+rh)]; bk=[(x0-o,y0-o,e+lift),(x1+o,y0-o,e+lift),(r1,ym,h+rh),(r0,ym,h+rh)]
        s.q(bk,[c*.72 for c in col]); s.q(sd,[c*.76 for c in col],shade=.34); s.q(fr,col,shade=.34); n=int((x1-x0)/(3.2 if kind=='thatch' else 4.4))
        for i in range(n+1):
            t=(i+.5)/(n+1); a=(x0-o+(x1-x0+2*o)*t,y1+o,e+.4+lift*max(0,abs(t-.5)*2-.5)); b=(r0+(r1-r0)*t,ym,h+rh); j=s.r.random()
            if kind=='thatch': u0,u1=.04+.3*j,.55+.4*s.r.random(); s.l([tuple(a[c]+(b[c]-a[c])*u for c in range(3)) for u in (u0,(u0+u1)/2,u1)],.8,.42,dry=.7)
            else: s.l([a,b],1.0,.62,dry=.3)
        m=max(3,int((y1-y0)/6))
        for i in range(m): t=(i+.5)/m; a=(x1+o,y0-o+(y1-y0+2*o)*t,e+.4+lift*max(0,abs(t-.5)*2-.5)); b=(r1,ym,h+rh); s.l([tuple(a[c]+(b[c]-a[c])*u for c in range(3)) for u in (.05,.5,.86)],.9 if kind!='thatch' else .75,.5,dry=.5)
        if kind=='thatch':
            for t in (.36,.7): s.l([tuple(fr[0][c]+(fr[5][c]-fr[0][c])*t for c in range(3)),tuple((fr[0][c]+fr[3][c])/2+((fr[5][c]+fr[4][c])/2-(fr[0][c]+fr[3][c])/2)*t for c in range(3)),tuple(fr[3][c]+(fr[4][c]-fr[3][c])*t for c in range(3))],.8,.5)
        R=2.2 if kind=='thatch' else 1.9; s.l(fr[:4],R); s.l([fr[3],sd[1],sd[2]],R*.9); s.l([fr[0],fr[5]],R*.9); s.l([fr[3],fr[4]],R*.8); s.l([sd[2],fr[4]],R*.85); s.l([fr[5],fr[4]],R*(1.7 if kind=='tile' else 1.4))
        if kind=='tile': s.flush(); s.l([fr[5],fr[4]],.9,.9); s.flush((214,208,194)); [s.l([(p[0],p[1],p[2]+.5),(p[0],p[1],p[2]+3.4)],1.8) for p in (fr[5],fr[4])]
    def house(s,x0,y0,x1,y1,h=17,rh=13,kind='thatch',wall=WL,doors=((.36,.58),),lat=True,base=3,win=(.12,.24),o=6):
        s.shadow(x0,y0,x1,y1); base and s.box(x0-3,y0-3,x1+3,y1+3,0,base,ST,R=1.1); s.box(x0,y0,x1,y1,base,h,wall,False)
        w=x1-x0; [s.l([(x0+w*t,y1,base),(x0+w*t,y1,h)],1.2,.9) for t in (.30,.64)]; s.l([(x0,y1,base+(h-base)*.42),(x0+w*.30,y1,base+(h-base)*.42)],.7,.6)
        for a,b in doors: s.door(x0+w*a,x0+w*b,y1,h-3.4,WH if lat else DK,lat,base)
        if win: s.door(x0+w*(win[0]+.62),x0+w*(win[1]+.62),y1,h-4.5,WH,True,base+6)
        s.sdoor(x1,y0+(y1-y0)*.30,y0+(y1-y0)*.70,base+5,h-4); s.roof(x0,y0,x1,y1,h,rh,kind,o)
    def post(s,x,y,z0,z1,R=2.0): s.l([(x,y,z0),(x,y,z1)],R)
    def barrel(s,x,y,r=4,h=8,col=(120,78,50)): s.jar(x,y,r,h,col)
    def jar(s,x,y,r=4,h=8,col=(112,72,48)):
        c=s.P(x,y,0); t=s.P(x,y,h); R=r*K*.95; s.poly([(c[0]-R*.62,c[1]),(c[0]-R,c[1]-h*K*.55),(t[0]-R*.6,t[1]),(t[0]+R*.6,t[1]),(c[0]+R,c[1]-h*K*.55),(c[0]+R*.62,c[1])],col,shade=.4); s.l2([(c[0]-R*.62,c[1]),(c[0]-R*1.02,c[1]-h*K*.55),(t[0]-R*.6,t[1])],1.4); s.l2([(c[0]+R*.62,c[1]),(c[0]+R*1.02,c[1]-h*K*.55),(t[0]+R*.6,t[1])],1.6); s.l2([(t[0]-R*.66,t[1]),(t[0],t[1]-1.4),(t[0]+R*.66,t[1])],2.0); s.l2([(c[0]-R*.6,c[1]+.6),(c[0],c[1]+2.6),(c[0]+R*.6,c[1]+.6)],1.3)
    def tent(s,x0,y0,x1,y1,h,col=CV,open_=True):
        ym=(y0+y1)/2; s.shadow(x0,y0,x1,y1); s.q([(x0,y0,0),(x1,y0,0),(x1,ym,h),(x0,ym,h)],[c*.7 for c in col]); s.q([(x0,y1,0),(x1,y1,0),(x1,ym,h),(x0,ym,h)],col,shade=.3); s.q([(x1,y0,0),(x1,y1,0),(x1,ym,h)],[c*.82 for c in col])
        if open_: s.q([(x1,ym-(y1-y0)*.18,0),(x1,ym+(y1-y0)*.18,0),(x1,ym,h*.78)],DK)
        s.l([(x0,y1,0),(x1,y1,0),(x1,y0,0)],1.6); s.l([(x0,y1,0),(x0,ym,h)],1.6); s.l([(x1,y1,0),(x1,ym,h),(x1,y0,0)],1.7); s.l([(x0,ym,h),(x1,ym,h)],2.0); [s.l([(x0+(x1-x0)*t,y1,0),(x0+(x1-x0)*t,ym,h)],.8,.45,dry=.6) for t in (.25,.5,.75)]; [s.l([(a,ym,h),(a+d,y1+7,0)],.8,.8) for a,d in ((x0,-5),(x1,4))]
    def fire(s,x,y): c=s.P(x,y,0); [s.l2([(c[0]-9,c[1]+2),(c[0]+9,c[1]-4)],2.0),s.l2([(c[0]-8,c[1]-4),(c[0]+9,c[1]+2)],2.0)]; s.flush(); s.poly([(c[0]-6,c[1]-1),(c[0]-7,c[1]-9),(c[0]-2,c[1]-14),(c[0],c[1]-24),(c[0]+4,c[1]-14),(c[0]+7,c[1]-8),(c[0]+5,c[1])],(222,106,40)); s.poly([(c[0]-3,c[1]-1),(c[0]-3,c[1]-8),(c[0]+1,c[1]-14),(c[0]+4,c[1]-6),(c[0]+2,c[1])],(250,206,120),shade=.05)
    def flag(s,x,y,z,h=26,col=WH,ch=None,w=13):
        s.post(x,y,z,z+h,1.5); a,b=s.P(x,y,z+h),s.P(x,y,z+h-13); s.poly([a,(a[0]+w*1.4,a[1]+3),(a[0]+w*2.7,a[1]-1),(b[0]+w*2.7,b[1]-1),(b[0]+w*1.4,b[1]+4),b],col,shade=.12); s.l2([a,(a[0]+w*1.4,a[1]+3),(a[0]+w*2.7,a[1]-1),(b[0]+w*2.7,b[1]-1),(b[0]+w*1.4,b[1]+4),b],1.2)
        cx,cy=(a[0]+b[0])/2+w*1.35,(a[1]+b[1])/2+1.4
        if ch=='태':   # 태극기: 위 붉은빛, 아래 푸른빛, 네 귀에 괘
            t=np.linspace(0,math.pi,12); r=6.4; rot=-.5; C=lambda q,rr=r,ox=0,oy=0:(cx+ox+math.cos(q+rot)*rr,cy+oy+math.sin(q+rot)*rr); ux,uy=math.cos(rot),math.sin(rot); s.flush(); s.poly([C(q) for q in t],(30,70,150),shade=.05); s.poly([C(-q) for q in t],(200,44,52),shade=.05); s.poly([C(q*2,r/2,-ux*r/2,-uy*r/2) for q in t],(200,44,52),shade=0); s.poly([C(q*2,r/2,ux*r/2,uy*r/2) for q in t],(30,70,150),shade=0)
            for dx,dy in ((-1,-1),(1,-1),(-1,1),(1,1)): s.l2([(cx+dx*11-1.6,cy+dy*6.2+dx*dy*1.6),(cx+dx*11+1.6,cy+dy*6.2-dx*dy*1.6)],1.7,.9)
        elif ch: s.char(ch,cx,cy+.2,20)
    def char(s,ch,x,y,size,col=(30,24,20)):
        from PIL import ImageFont; s.flush(); f=ImageFont.truetype(FONT,int(size*2*SC)); i=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(i).text((x*2*SC,y*2*SC),ch,font=f,fill=255,anchor='mm'); m=np.asarray(i.resize((W,H),Image.LANCZOS),np.float32)/255; s.c=s.c*(1-m[...,None])+np.array(col,np.float32)*m[...,None]; s.a=1-(1-s.a)*(1-m)
    def tree(s,x,y,h=34,col=(120,138,92),r=13):
        s.l([(x,y,0),(x+1,y,h*.3),(x-1,y,h*.6)],4.2); [s.l([(x,y,h*.34),(x+a,y-a,h*.62)],2.2) for a in (-5,5)]; c=s.P(x,y,h*.86)
        for dx,dy,q in ((-17,8,.8),(17,7,.85),(0,-9,1.1),(-4,6,1)): t=np.linspace(0,6.28,15)[:-1]; R=r*K*.62*q; s.poly([(c[0]+dx+math.cos(a)*R*(1+.12*math.sin(a*5+dx)),c[1]+dy+math.sin(a)*R*.8*(1+.12*math.cos(a*4+dy))) for a in t],col,shade=.5,a=.95)
        s.l2([(c[0]-36,c[1]+14),(c[0]-30,c[1]-8),(c[0]-14,c[1]-30),(c[0]+10,c[1]-32),(c[0]+30,c[1]-10),(c[0]+38,c[1]+10),(c[0]+22,c[1]+24)],1.6,.85,dry=.4); [s.l2([(c[0]+a,c[1]+b),(c[0]+a+5,c[1]+b-3),(c[0]+a+9,c[1]+b+1)],1.1,.7) for a,b in ((-14,2),(-2,-6),(4,6),(-7,9))]
FONT='/usr/share/fonts/none'
import glob
for p in glob.glob(ROOT+'/shared/fonts/*')+glob.glob(ROOT+'/art/**/*Song*.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/*.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/*.ttc',recursive=True):
    try:
        from PIL import ImageFont; f=ImageFont.truetype(p,20); i=Image.new('L',(40,40)); ImageDraw.Draw(i).text((4,4),'의',font=f,fill=255); j=Image.new('L',(40,40)); ImageDraw.Draw(j).text((4,4),'\\uffff',font=f,fill=255)
        if np.asarray(i).sum()>0 and np.asarray(i).tobytes()!=np.asarray(j).tobytes(): FONT=p; break
    except Exception: pass
def tents(v,n):
    if n>1: v.house(-52,-44,-4,-20,15,12,win=None)
    v.tent(-46,-6,-8,20,20); n>0 and v.tent(6,-34,40,-10,18,(182,170,140)); v.tent(10,8,44,34,19 if n else 17,(150,150,118)); v.fire(-2,2+n*2); n and v.jar(-2,34); n>1 and (v.jar(-10,38),v.flag(52,-6,0,30,(214,190,150)))
def well(v,n):
    if n>1: v.q([(-26,-26,0),(28,-26,0),(28,28,0),(-26,28,0)],(186,180,166)); [v.l([(-26+j*13.5,-26,0),(-26+j*13.5,28,0)],.8,.5) for j in range(5)]; [v.l([(-26,-26+j*13.5,0),(28,-26+j*13.5,0)],.8,.5) for j in range(5)]
    v.shadow(-12,-12,12,12); c=v.P(0,0,0); R=15*K*.86; h=11*K; t=np.linspace(0,math.pi,14); v.poly([(c[0]+math.cos(a)*R,c[1]+math.sin(a)*R*.5) for a in t]+[(c[0]-R,c[1]-h),(c[0]+R,c[1]-h)],ST,shade=.4); v.poly([(c[0]+math.cos(a)*R,c[1]-h+math.sin(a)*R*.5) for a in np.linspace(0,6.28,26)],[200,194,180]); v.poly([(c[0]+math.cos(a)*R*.72,c[1]-h+math.sin(a)*R*.35) for a in np.linspace(0,6.28,26)],(38,52,62))
    v.l2([(c[0]+math.cos(a)*R,c[1]-h+math.sin(a)*R*.5) for a in np.linspace(0,6.4,26)],1.7); v.l2([(c[0]+math.cos(a)*R,c[1]+math.sin(a)*R*.5) for a in t],1.9); v.l2([(c[0]-R,c[1]),(c[0]-R,c[1]-h)],1.7); v.l2([(c[0]+R,c[1]),(c[0]+R,c[1]-h)],1.7); [v.l2([(c[0]+math.cos(a)*R,c[1]+math.sin(a)*R*.5-h*b),(c[0]+math.cos(a+.38)*R,c[1]+math.sin(a+.38)*R*.5-h*b)],1.0,.7) for a,b in ((.3,.5),(1.0,.3),(1.5,.7),(2.1,.45),(2.6,.7),(.8,.75))]
    if n==0: v.jar(26,6,5,9); v.l([(-22,12,0),(-14,-4,24)],2)
    else:
        v.post(-15,0,8,34); v.post(15,0,8,34); v.l([(-17,0,30),(17,0,30)],2.2); v.l([(0,0,30),(0,0,16)],.9); v.jar(0,0,3.2,0) if 0 else None; v.roof(-16,-8,16,8,36,9,'thatch' if n==1 else 'tile',5); v.jar(30,10,5,9)
        if n>1: v.jar(38,2,4.4,8); v.jar(-34,20,5,10); v.jar(-26,28,4,7)
def farm(v,n):
    def plot(x0,y0,x1,y1,crop,rows):
        v.q([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],SOIL,shade=.4); v.l([(x0,y1,0),(x1,y1,0),(x1,y0,0)],2.0,dry=.3); v.l([(x0,y1,0),(x0,y0,0),(x1,y0,0)],1.4,dry=.4)
        for i in range(rows):
            y=y0+(y1-y0)*(i+.5)/rows; v.flush()
            for j in range(int((x1-x0)/5.2)):
                x=x0+3+j*5.2+v.r.normal(0,.5); c=v.P(x,y,0); h=(9+4*v.r.random())*(1.3 if crop!='g' else .8); [v.l2([(c[0],c[1],.9),(c[0]+d*.4,c[1]-h*.6,1),(c[0]+d,c[1]-h,.3)],1.25,.95) for d in (-4,0,4.5)]
            v.flush({'g':(88,116,62),'y':(186,142,56),'d':(66,96,58)}[crop])
    v.shadow(-46,-34,44,34,.10)
    if n==0: plot(-34,-22,30,22,'g',5)
    elif n==1: plot(-48,-34,-2,30,'d',6); plot(6,-34,48,30,'g',6); v.post(2,-4,0,24); v.l([(-10,-4,17),(14,-4,17)],1.8); c=v.P(2,-4,27); v.poly([(c[0]-8,c[1]+3),(c[0],c[1]-10),(c[0]+8,c[1]+3)],TH); v.l2([(c[0]-9,c[1]+3),(c[0],c[1]-10),(c[0]+9,c[1]+3)],1.5)
    else:
        plot(-56,-40,-4,-4,'y',5); plot(4,-40,54,-4,'y',5); plot(-56,4,-4,40,'d',5); plot(4,4,54,40,'y',5)
        for x,y in ((60,20),(62,36)): c=v.P(x,y,0); v.poly([(c[0]-12,c[1]),(c[0]-9,c[1]-24),(c[0],c[1]-36),(c[0]+9,c[1]-24),(c[0]+12,c[1])],TH,shade=.4); v.l2([(c[0]-12,c[1]),(c[0]-9,c[1]-24),(c[0],c[1]-36),(c[0]+9,c[1]-24),(c[0]+12,c[1])],1.8); v.l2([(c[0]-10,c[1]-16),(c[0]+10,c[1]-16)],1.6)
def mill(v,n):
    kd='tile' if n>1 else 'thatch'; v.house(-34,-22,18+n*5,14,17+n*2,13,kd,doors=((.18,.42),)); 
    x=18+n*5; c=v.P(x+10,0,13); R=31+n*3; v.l2([(c[0]-50,c[1]+R*.9),(c[0]+56,c[1]+R*1.25)],1.2,.4)
    v.poly([(c[0]+math.cos(a)*R*.62,c[1]+math.sin(a)*R) for a in np.linspace(0,6.28,40)],WD,a=.5); 
    for rr in (1,.8): v.l2([(c[0]+math.cos(a)*R*.62*rr,c[1]+math.sin(a)*R*rr) for a in np.linspace(0,6.4,34)],2.2 if rr==1 else 1.4)
    for i in range(10): a=i*.628+.2; v.l2([(c[0],c[1]),(c[0]+math.cos(a)*R*.62,c[1]+math.sin(a)*R)],1.5); a2=a; v.l2([(c[0]+math.cos(a2)*R*.62-3,c[1]+math.sin(a2)*R-4),(c[0]+math.cos(a2)*R*.62+5,c[1]+math.sin(a2)*R+5)],2.6)
    v.blot(c[0],c[1],5,0,0,1,.1); v.n+=1; v.flush(); [v.l2([(c[0]-6+i*7,c[1]+R*.72+i*2,.8),(c[0]+2+i*8,c[1]+R*1.02+i*2,.3)],1.4,.9) for i in range(4)]; v.flush((120,160,178)); [v.box(-46+j*10,20,-38+j*10,28,0,8,(196,172,126),R=1.1) for j in range(1+n)]
def smith(v,n):
    kd='tile' if n>1 else 'thatch'; v.shadow(-32,-24,30,20); v.box(-30,-22,28,-18,0,20,WL,False); v.box(-30,-22,-26,16,0,20,WL,False,side=.7); v.q([(-26,-18,0),(28,-18,0),(28,18,0),(-26,18,0)],(132,110,86),shade=.4)
    v.box(-22,-16,-4,-2,0,13,(150,104,82)); v.q([(-19,-2,3),(-8,-2,3),(-8,-2,10),(-19,-2,10)],(40,20,14)); c=v.P(-13,-2,3); v.poly([(c[0]-8,c[1]),(c[0]-5,c[1]-9),(c[0],c[1]-13),(c[0]+6,c[1]-8),(c[0]+9,c[1]+2)],(240,122,44)); v.poly([(c[0]-3,c[1]),(c[0],c[1]-7),(c[0]+5,c[1]+1)],(255,214,128),shade=0); v.box(-18,-14,-9,-7,13,40+n*5,(146,100,80),R=1.3)
    v.box(8,2,18,8,0,6,(96,70,50),R=1.1); v.q([(3,1,6),(22,1,6),(22,9,6),(3,9,6)],(70,72,78)); v.l([(3,9,6),(22,9,6),(22,1,6),(3,1,6),(3,9,6)],1.6); v.box(6,3,19,7,6,10,(84,86,92),R=1.1); [v.post(a,16,0,20,2.2) for a in (-28,0,27)]; v.roof(-30,-22,28,16,20,11+n,kd,5)
    q=v.P(-13,-10,44+n*5); v.flush(); [v.l2([(q[0]+math.sin(i*1.4)*4+i*3,q[1]-4-i*10,.5+.15*i),(q[0]+6+math.sin(i*1.4+1)*6+i*4,q[1]-13-i*10,.8)],4+i*1.6,.42,dry=.7) for i in range(4)]; v.flush((92,86,82)); n and v.jar(36,18,5,9); n>1 and (v.box(34,-6,46,4,0,7,(110,112,118)),v.box(36,-4,44,2,7,12,(126,128,134)))
def dojo(v,n):
    if n==0:
        v.q([(-36,-28,0),(38,-28,0),(38,30,0),(-36,30,0)],(206,186,150),shade=.3); v.l([(-36,30,0),(38,30,0),(38,-28,0),(-36,-28,0),(-36,30,0)],1.2,.7,dry=.6)
    else: v.house(-46,-36,40+n*4,-6,19+n*3,14+n*2,'tile' if n>1 else 'thatch',WL if n<2 else (206,176,136),doors=((.06,.26),(.36,.58),(.7,.92)),win=None,base=5+n)
    for x,y in ((-22,14),(0,22),(20,12))[:2+min(1,n)]: v.shadow(x-4,y-4,x+4,y+4,.2); v.post(x,y,0,8,2.6); v.box(x-4,y-4,x+4,y+4,8,24,TH,R=1.4); [v.l([(x-4,y+4,z),(x+4,y+4,z),(x+4,y-4,z)],1.1,.8) for z in (12,19)]
    v.l([(34,26,0),(34,26,16)],2); v.l([(44,16,0),(44,16,16)],2); v.l([(34,26,13),(44,16,13)],1.6); [v.l([(34+j*3.4,26-j*3.4,2),(32+j*3.4,24-j*3.4,24)],1.3) for j in range(4)]
def clinic(v,n):
    if n==0: v.tent(-30,-20,26,18,24,WH)
    else: v.house(-40,-26,30+n*5,10,19+n*2,14+n,'tile' if n>1 else 'thatch',(236,230,214),doors=((.36,.6),),base=4)
    v.flag(40+n*5,20,0,38,WH,'의',14); 
    if n: [v.post(a,26,0,15,1.4) for a in (-36,2)]; v.l([(-36,26,14),(-16,26,11.5),(2,26,14)],1.0); [v.q([(a,26,13),(a+9,26,12.6),(a+9,26,3),(a,26,3.4)],WH) for a in (-32,-19,-8)]; [v.l([(a,26,13),(a,26,3.4),(a+9,26,3),(a+9,26,12.6)],1.0) for a in (-32,-19,-8)]
    else: v.box(30,-14,40,-6,0,8,(200,176,130),R=1.1)
def school(v,n):
    if n==0: v.tree(-22,-16,44); v.post(6,-18,0,24); v.post(34,-18,0,24); v.box(4,-20,36,-18,9,25,(46,58,52),R=1.2); v.flush(); v.l([(10,-18,20),(17,-18,20)],.9); v.l([(10,-18,16),(24,-18,16)],.9); v.flush((226,224,208)); [v.box(x,y,x+10,y+4,0,4,WD,R=1.0) for x,y in ((-8,6),(10,6),(28,6),(-8,20),(10,20),(28,20))]
    else:
        v.house(-56,-30,44+n*6,-4,18+n*2,12+n*2,'tile' if n>1 else 'thatch',(226,210,178) if n<2 else (212,182,140),doors=((.44,.55),),win=None,base=4); w=100+n*6; [v.door(-56+w*t,-56+w*(t+.09),-4,14+n*2,WH,True,8) for t in (.06,.2,.33,.62,.75,.87)]
        v.post(-34,18,0,26,2.4); v.post(-16,18,0,26,2.4); v.l([(-37,18,26),(-13,18,26)],2.6); c=v.P(-25,18,24); v.poly([(c[0]-8,c[1]+15),(c[0]-5,c[1]+3),(c[0]+5,c[1]+3),(c[0]+8,c[1]+15)],(176,138,72)); v.l2([(c[0]-9,c[1]+15),(c[0]-5,c[1]+3),(c[0]+5,c[1]+3),(c[0]+9,c[1]+15),(c[0]-9,c[1]+15)],1.5); n>1 and v.tree(54,22,40)
def market(v,n):
    def stall(x,y,col,g):
        v.shadow(x-15,y-10,x+15,y+10); [v.post(x+a,y-8,0,24,1.6) for a in (-13,13)]; v.box(x-14,y-7,x+14,y+8,0,9,(176,136,92),R=1.2)
        for j in range(5): c=v.P(x-10+j*5,y+(-3 if j%2 else 3),10); v.poly([(c[0]+math.cos(t)*7,c[1]-3+math.sin(t)*5) for t in np.linspace(0,6.28,12)],g[j%len(g)],shade=.3); v.l2([(c[0]+math.cos(t)*7,c[1]-3+math.sin(t)*5) for t in np.linspace(0,6.4,12)],1.0)
        [v.post(x+a,y+9,0,20,1.6) for a in (-14,14)]; q=[(x-17,y-11,27),(x+17,y-11,27),(x+17,y+13,19),(x-17,y+13,19)]; v.q(q,col); w=34/6; [v.q([(x-17+i*w,y-11,27.1),(x-17+(i+1)*w,y-11,27.1),(x-17+(i+1)*w,y+13,19.1),(x-17+i*w,y+13,19.1)],WH) for i in (1,3,5)]; v.l(q+[q[0]],1.6); [v.l([(x-17+i*w,y+13,19),(x-17+(i+.5)*w,y+13,16.4),(x-17+(i+1)*w,y+13,19)],1.2) for i in range(6)]
    g1=[(196,70,40),(120,140,70),(214,170,80)]; g2=[(150,110,70),(222,210,180),(96,110,120)]
    if n>1: stall(-34,-24,(96,116,128),g2); stall(8,-34,(168,120,66),g1)
    elif n: stall(-24,-24,(96,116,128),g2)
    stall(-30 if n>1 else -4 if not n else 18,16 if n>1 else 2,(178,62,42),g1); n>1 and stall(24,8,(110,124,86),g2); v.jar(44,26,5,10); v.jar(34,32,4,8); n>1 and (v.jar(54,18,5,11),v.jar(-58,20,5,10))
def station(v,n):
    if n: v.house(-46,-34,18+n*8,-6,18+n*2,13+n,'tile' if n>1 else 'thatch',doors=((.3,.62),),lat=False,win=(.12,.26))
    def cart(x,y): v.shadow(x-16,y-8,x+16,y+8); v.box(x-16,y-8,x+16,y+8,9,16,WD,R=1.4); [v.box(x+a,y-6,x+a+9,y+5,16,24,(188,160,112),R=1.1) for a in (-13,-2)]; 
    cart(-10,18); 
    for a in (-10,):
        c=v.P(a+2,28,8); R=17; v.poly([(c[0]+math.cos(t)*R*.86,c[1]+math.sin(t)*R) for t in np.linspace(0,6.28,30)],(110,80,54),a=.35); v.l2([(c[0]+math.cos(t)*R*.86,c[1]+math.sin(t)*R) for t in np.linspace(0,6.4,30)],2.4); [v.l2([(c[0]-math.cos(t)*R*.86,c[1]-math.sin(t)*R),(c[0]+math.cos(t)*R*.86,c[1]+math.sin(t)*R)],1.3) for t in (.2,.98,1.76,2.55)]
    v.l([(6,14,13),(34,14,8)],1.8); v.l([(6,24,13),(34,24,8)],1.8); v.post(46,2,0,34,2.4); a=v.P(46,2,33); v.poly([(a[0]-3,a[1]),(a[0]+30,a[1]+3),(a[0]+38,a[1]+10),(a[0]+30,a[1]+17),(a[0]-3,a[1]+14)],(206,176,126)); v.l2([(a[0]-3,a[1]),(a[0]+30,a[1]+3),(a[0]+38,a[1]+10),(a[0]+30,a[1]+17),(a[0]-3,a[1]+14),(a[0]-3,a[1])],1.5); v.l2([(a[0]+4,a[1]+7),(a[0]+26,a[1]+9)],1.4,.8)
    if n>1: v.box(-58,14,-46,26,0,10,(188,160,112)); v.box(-56,16,-48,24,10,18,(170,140,96)); v.flag(-52,-40,0,46,WH,'태')
def tower(v,n):
    h=34+n*10; v.shadow(-14,-14,14,14); q=[(-14,-14),(14,-14),(14,14),(-14,14)]; t=[(-9,-9),(9,-9),(9,9),(-9,9)]
    for i in (0,1,3,2): v.l([(*q[i],0),(*t[i],h)],2.6)
    for z in (.32,.66): P2=[(q[i][0]+(t[i][0]-q[i][0])*z,q[i][1]+(t[i][1]-q[i][1])*z,h*z) for i in range(4)]; v.l([P2[3],P2[2],P2[1]],1.6)
    v.l([(-14,14,0),(10.6,10.6,h*.66)],1.3); v.l([(14,14,0),(-10.6,10.6,h*.66)],1.3); v.l([(14,14,0),(10.6,-10.6,h*.66)],1.3); v.l([(14,-14,0),(10.6,10.6,h*.66)],1.3)
    v.box(-13,-13,13,13,h,h+3,WD); [v.post(a,b,h+3,h+18,1.6) for a,b in ((-12,-12),(12,-12))]; v.l([(-13,13,h+9),(13,13,h+9),(13,-13,h+9)],1.6); [v.l([(-13+j*6.5,13,h+3),(-13+j*6.5,13,h+9)],1.1) for j in range(5)]; [v.l([(13,-13+j*6.5,h+3),(13,-13+j*6.5,h+9)],1.1) for j in range(5)]; [v.post(a,b,h+3,h+18,1.8) for a,b in ((-12,12),(12,12))]; v.roof(-13,-13,13,13,h+19,9,'tile' if n>1 else 'thatch',4,.62); v.l([(10,16,0),(10,11,h)],1.4); v.l([(16,12,0),(14,10,h)],1.4); [v.l([(10+.0*j,16-j*.7,j*h/7),(15.8-j*.2,12.4-j*.3,j*h/7)],1.2) for j in range(1,7)]
    if n: v.flag(0,0,h+27,22,WH,'태')
def namestone(v,n):
    if n>1:
        v.box(-26,-26,28,28,0,4,ST,R=1.2); v.box(-20,-20,22,22,4,7,(182,178,166),R=1.1)
    b=7 if n>1 else 0; v.box(-13-n,-8-n,13+n,8+n,b,b+5+n,(150,146,136),R=1.5); z=b+5+n; h=30+n*4; x0,x1=-8,8
    v.q([(x1,-3,z),(x1,3,z),(x1,3,z+h-3),(x1,-3,z+h-3)],[c*.7 for c in ST]); f=[(x0,3,z),(x1,3,z),(x1,3,z+h-4),(x1-3,3,z+h),(x0+3,3,z+h),(x0,3,z+h-4)]; v.q(f,(196,192,180),shade=.35); v.l(f+[f[0]],2.0); v.l([(x1,-3,z),(x1,-3,z+h-4),(x1-3,-3,z+h),(x0+3,-3,z+h)],1.4); v.l([(x1,3,z+h-4),(x1,-3,z+h-4)],1.0)
    if n>1: [v.post(a,c,7,58,2.4) for a,c in ((-18,20),(20,20),(20,-18))]; v.roof(-18,-18,20,20,58,13,'tile',6,.6)
    elif n: v.box(18,6,24,12,0,9,ST,R=1.0)
    v.flush()
    for i in range(7+n*3): c=v.P(-24+v.r.random()*50,12+v.r.random()*18 if n<2 else 30+v.r.random()*8,0); v.l2([(c[0],c[1]),(c[0]+v.r.normal(0,2),c[1]-8)],.9,.8); v.flush((90,110,70)); v.blot(c[0],c[1]-10,2.8,0,0,1,.3); v.n+=1; v.flush((236,226,236) if i%3 else (206,150,170))
def plot(v):
    v.q([(-30,-24,0),(30,-24,0),(30,24,0),(-30,24,0)],(196,172,132),a=.8,shade=.3); [v.post(a,b,0,12,2.2) for a,b in ((-30,-24),(30,-24),(-30,24),(30,24))]; v.l([(-30,24,8),(0,24,6),(30,24,8),(30,0,6),(30,-24,8),(0,-24,6),(-30,-24,8),(-30,0,6),(-30,24,8)],1.1); [v.box(-10+j*3,-6,14+j*3,-2,j*3,3+j*3,WD,R=1.0) for j in range(2)]; v.box(-8,6,2,14,0,5,ST,R=1.0)
NM=[tents,well,farm,mill,smith,dojo,clinic,school,market,station,tower,namestone]
if __name__=='__main__':
    w,h=320,314; sh=Image.new('RGBA',(6*w,7*h),(0,0,0,0)); only=sys.argv[1:]
    for i,f in enumerate(NM):
        for n in range(3):
            if only and f.__name__ not in only: continue
            v=V(400+i*5+n); f(v,n); sh.paste(Image.fromarray(v.out(),'RGBA').resize((w,h),Image.LANCZOS),((i*3+n)%6*w,(i*3+n)//6*h))
    v=V(500); plot(v); sh.paste(Image.fromarray(v.out(),'RGBA').resize((w,h),Image.LANCZOS),(0,6*h))
    if not only: sh.save(ROOT+'/g3/assets/ui/village.webp',quality=84,method=6); print(os.path.getsize(ROOT+'/g3/assets/ui/village.webp')//1024,'KB')
    b=Image.new('RGBA',sh.size,(222,208,178,255)); b.alpha_composite(sh); b.convert('RGB').save(ROOT+'/art/g3ui/out/village.png'); print(FONT)
