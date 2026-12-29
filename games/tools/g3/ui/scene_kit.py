"""이야기 배경을 그리는 도구: 종이 위에 먹을 여러 겹 얹고, 돌가루 물감 같은 옅은 빛깔과 밤·불빛·눈을 더한다."""
from paint import *
from gen_base import paper_rgb
class Scene:
    """겹겹이 쌓는 그림 한 장. put() 은 먹(곱하기), tint() 는 옅은 물감, white() 는 흰 물감(눈·꽃·물보라), glow() 는 빛"""
    def __init__(s,w=1480,h=700,seed=1,base=(238,229,210)):
        s.w,s.h,s.seed,s.n=w,h,seed,0; n=640; p=paper_rgb(n,seed%4+1,base); s.im=np.tile(p,(h//n+1,w//n+1,1))[:h,:w].astype(np.float32); s.H=paper(w,h,seed%5+1)
        s.yy,s.xx=np.mgrid[0:h,0:w].astype(np.float32)
    def ink(s): s.n+=1; return Ink(s.w,s.h,seed=s.seed*20+s.n)
    def put(s,k,kk=1.9,lo=(58,60,66),hi=(20,17,14),amt=1.0):
        a=k.alpha(kk)[...,None]*amt; c=np.array(lo,np.float32)+(np.array(hi,np.float32)-np.array(lo,np.float32))*np.clip(a,0,1); s.im=s.im*(1-a)+np.minimum(c*(.35+.65*s.im/235),s.im)*a; return s
    def white(s,k,kk=2.4,col=(250,246,236),amt=1.0): a=k.alpha(kk)[...,None]*amt; s.im=s.im*(1-a)+np.array(col,np.float32)*a; return s
    def tint(s,mask,col,amt=1.0,warp=0,soft=0,gran=.25,seed=0):
        m=mask.astype(np.float32)
        if warp: nx=(fbm(s.w,s.h,.010,None,4,.55,seed=seed+s.seed+91)-.5)*2*warp; ny=(fbm(s.w,s.h,.010,None,4,.55,seed=seed+s.seed+92)-.5)*2*warp; m=nd.map_coordinates(m,[s.yy+ny,s.xx+nx],order=1,mode='nearest')
        if soft: m=blur(m,soft)
        c=norm(fbm(s.w,s.h,.006,None,5,.55,seed=seed+s.seed+93)); m=np.clip(m*amt*(1+gran*(s.H-.5)+.5*(c-.5)),0,1)[...,None]; s.im=s.im*(1-m)+s.im*(np.array(col,np.float32)/255)*m; return s
    def grad(s,stops,amt=1.0):
        """세로 바림: [(y비율,(r,g,b)),…] 를 곱한다"""
        ys=[a*s.h for a,_ in stops]; c=np.stack([np.interp(s.yy[:,0],ys,[q[i] for _,q in stops]) for i in range(3)],-1)[:,None,:]/255; s.im=s.im*(1-amt)+s.im*c*amt; return s
    def glow(s,x,y,r,col=(255,190,110),amt=.8,ey=1.0,p=1.6): d=np.sqrt((s.xx-x)**2+((s.yy-y)/ey)**2)/r; m=np.clip(1-d,0,1)**p*amt; s.im=s.im+(np.array(col,np.float32)-s.im)*(m[...,None])*np.clip(np.array(col,np.float32)/255,0,1); return s
    def moon(s,x,y,r,col=(246,238,214),halo=6): 
        d=np.hypot(s.xx-x,s.yy-y); s.glow(x,y,r*halo,(200,205,205),.42,1,2.2); m=smooth(r+1.4,r-1.4,d)[...,None]; n=norm(fbm(s.w,s.h,.03,None,4,.55,seed=s.seed+5))[...,None]; s.im=s.im*(1-m)+np.array(col,np.float32)*(1-.10*n)*m; return s
    def stars(s,n=140,y1=.5,seed=3):
        r=np.random.default_rng(seed); k=s.ink(); [k.blot(r.random()*s.w,(r.random()**1.3)*y1*s.h,.7+1.3*r.random()**3,0,0,.5+.5*r.random(),.2) for _ in range(n)]; return s.white(k,2.2,(244,238,220),.85)
    def snow(s,n=500,size=(.8,3.2),seed=5):
        r=np.random.default_rng(seed); k=s.ink(); [k.blot(r.random()*s.w,r.random()*s.h,size[0]+(size[1]-size[0])*r.random()**3,1.2,.5*r.random(),.5+.5*r.random(),.3) for _ in range(n)]; return s.white(k,2.0,(252,250,246),.9)
    def rain(s,n=260,seed=5,a=1.36,col=(240,240,238),amt=.35,ln=(40,130)):
        r=np.random.default_rng(seed); k=s.ink()
        for _ in range(n): x,y=r.random()*s.w,r.random()*s.h; l=ln[0]+(ln[1]-ln[0])*r.random(); k.stroke([(x,y,.2),(x-math.cos(a)*l*.5,y+math.sin(a)*l*.5,.8),(x-math.cos(a)*l,y+math.sin(a)*l,.1)],R=1.1,nb=6,ink=.9,dry=.1,hair=.8,amt=.4+.5*r.random(),streak=.2)
        return s.white(k,1.4,col,amt)
    def embers(s,x,y,n=60,spread=200,h=260,seed=5):
        r=np.random.default_rng(seed); k=s.ink(); [k.blot(x+r.normal(0,spread*.4),y-h*r.random()**1.3,.8+2*r.random()**3,1,.6*r.random(),.7+.3*r.random(),.3) for _ in range(n)]; return s.white(k,2.6,(255,176,92),.95)
    def smoke(s,x,y,h=300,w=60,lean=.5,amt=.7,seed=1,col=((66,64,68),(30,26,26)),grow=2.6):
        """피어오르는 연기 기둥"""
        k=s.ink(); r=np.random.default_rng(seed+61); n=26
        for i in range(n): t=i/(n-1); cx=x+lean*h*t**1.4+r.normal(0,w*.25*(.4+t)); cy=y-h*t; k.blot(cx,cy,w*(.34+t*grow*.34)*(.7+.6*r.random()),r.random()*3,.35*r.random(),(.40*(1-t)**.7+.05)*amt,.95)
        k.D=blur(k.D,3+w*.05); k.D*=(.5+.9*norm(fbm(s.w,s.h,.02,None,5,.6,seed=seed+7))); return s.put(k,1.6,*col)
    def fog(s,y0,y1,amt=.8,seed=1,soft=60,col=None,wob=50):
        n=(fbm(s.w,s.h,.0028,.009,4,.5,seed=seed+71)-.5)*2*wob; m=smooth(y0-soft,y0+soft*.4,s.yy+n)*(1-smooth(y1-soft*.4,y1+soft,s.yy+n))*(.6+.6*norm(fbm(s.w,s.h,.004,.012,4,.5,seed=seed+72))); m=np.clip(m*amt,0,1)[...,None]; c=np.array(col if col is not None else np.percentile(s.im.reshape(-1,3),84,axis=0),np.float32); s.im=s.im*(1-m)+c*m; return s
    def night(s,top=(38,44,62),bot=(86,88,96),amt=.92): return s.grad([(0,top),(.55,[(a+b)/2 for a,b in zip(top,bot)]),(1,bot)],amt)
    def vign(s,a=.32): d=np.hypot((s.xx-s.w/2)/(s.w*.62),(s.yy-s.h/2)/(s.h*.72)); s.im*=(1-a*smooth(.55,1.25,d))[...,None]; return s
    def save(s,name,q=74):
        im=Image.fromarray(s.im.clip(0,255).astype(np.uint8)); d=os.path.join(ROOT,'art/g3ui/src/bg'); os.makedirs(d,exist_ok=True); im.save(f'{d}/{name}.webp',quality=q,method=6); return im
# ── 먹으로 그리는 물건들 (k=Ink, x,y=밑변 가운데, s=크기)
O=dict(ink=1.05,dry=.10,grain=.75,streak=.7)
def L(k,pts,R,amt=.95,**o): k.stroke(pts if len(pts[0])>2 else [(a,b,1) for a,b in pts],R=R,amt=amt,**{**O,**o})
def poly(k,pts,dens=.8,soft=1.1,gr=.3,warp=1.2,seed=0): 
    m=Image.new('L',(k.w,k.h),0); ImageDraw.Draw(m).polygon([(float(a),float(b)) for a,b in pts],fill=255); a=np.asarray(m,np.float32)/255; k.wash(a,dens,soft,gr,.18,warp,seed)
def boat(k,x,y,s=1,people=3,dens=1,pole=True):
    L(k,[(x-46*s,y-7*s,.3),(x-30*s,y+3*s,1),(x+26*s,y+3*s,1),(x+48*s,y-9*s,.3)],5*s,dens); L(k,[(x-46*s,y-8*s,.4),(x,y-3*s,.7),(x+48*s,y-10*s,.4)],1.4*s,dens)
    for i in range(people): walker(k,x-24*s+i*48*s/max(1,people-1 or 1),y-1*s,.72*s,['woman','man','child','elder','porter'][i%5],1 if i%2 else -1,seed=i,dens=dens)
    if pole: L(k,[(x+34*s,y-46*s,.6),(x+44*s,y+14*s,.8)],1*s,dens); walker(k,x+34*s,y-4*s,.86*s,'elder',-1,seed=9,dens=dens)
def warship(k,x,y,s=1,dens=1,dir=1,gun=True):
    f=lambda a,b,p=1:(x+a*s*dir,y+b*s,p); poly(k,[f(-120,-16)[:2],f(-104,0)[:2],f(98,0)[:2],f(132,-24)[:2],f(60,-18)[:2]],.95*dens); poly(k,[f(-40,-18)[:2],f(-34,-34)[:2],f(-2,-34)[:2],f(4,-50)[:2],f(28,-50)[:2],f(34,-18)[:2]],.85*dens); L(k,[f(2,-50),f(12,-88,.5)],1.3*s,dens); L(k,[f(22,-50),f(13,-88,.5)],1.3*s,dens); L(k,[f(5,-66,.5),f(20,-67,.5)],1*s,dens); L(k,[f(12,-88,.7),f(13,-100,.3)],1*s,dens); L(k,[f(8,-90,.8),f(17,-91,.8)],2*s,dens); L(k,[f(13,-92,.3),f(110,-28,.3)],.5*s,.5*dens); L(k,[f(12,-92,.3),f(-96,-20,.3)],.5*s,.5*dens); L(k,[f(-16,-34),f(-15,-52,.8)],5*s,dens)
    if gun: L(k,[f(64,-26),f(92,-32,.5)],1.8*s,dens); L(k,[f(56,-22),f(68,-24)],4*s,dens)
def cargo(k,x,y,s=1,dens=1,dir=1):
    """큰 화물선"""
    f=lambda a,b:(x+a*s*dir,y+b*s); poly(k,[f(-250,-64),f(-236,0),f(214,0),f(262,-84),f(196,-66)],.92*dens,1.4,.4,2); poly(k,[f(-60,-66),f(-58,-122),f(-10,-122),f(-4,-146),f(34,-146),f(40,-66)],.55*dens); [L(k,[(f(-52+i*15,-104)[0],f(0,-104)[1]),(f(-46+i*15,-104)[0],f(0,-104)[1])],1.8*s,.7*dens) for i in range(6)]; poly(k,[f(2,-146),f(5,-182),f(26,-182),f(30,-146)],.9*dens)
    for a in (-168,-112,104,158): L(k,[(*f(a,-66),1),(*f(a,-190),.5)],2.4*s,dens); L(k,[(*f(a,-96),.8),(*f(a+(-44 if a<0 else 44),-168),.4)],1.4*s,dens); L(k,[(*f(a,-186),.3),(*f(a+(-44 if a<0 else 44),-168),.3)],.7*s,.7*dens)
def truss(k,x0,x1,y,h=46,n=5,dens=.9,piers=True,broken=None,arch=True,depth=70,s=1):
    """철교: 위로 둥근 트러스 여러 칸. broken=(칸 번호들)"""
    W=(x1-x0)/n; broken=broken or ()
    for i in range(n):
        a,b=x0+i*W,x0+(i+1)*W; sag=0
        if i in broken:
            L(k,[(a,y,1),(a+W*.32,y+depth*.55,.8),(a+W*.42,y+depth*.95,.4)],3.2*s,dens); L(k,[(a+4,y-h*.5,.7),(a+W*.26,y+depth*.2,.8),(a+W*.36,y+depth*.7,.4)],1.8*s,dens*.8)
        else:
            L(k,[(a,y,1),(b,y,1)],3.0*s,dens); L(k,[(a,y,.8),(a+W*.18,y-h*.72,1),(a+W*.5,y-h,1),(a+W*.82,y-h*.72,1),(b,y,.8)] if arch else [(a,y-h,1),(b,y-h,1)],2.2*s,dens)
            for j in range(1,6): u=j/6; hh=h*(1-(2*u-1)**2*.75) if arch else h; L(k,[(a+W*u,y,1),(a+W*u,y-hh,.8)],1.1*s,dens*.8); L(k,[(a+W*(u-1/6),y,.8),(a+W*u,y-hh,.6)],.8*s,dens*.6)
        if piers: L(k,[(a,y+2,1),(a+1,y+depth,1.1)],7*s,dens*.75,dry=.3)
    if piers: L(k,[(x1,y+2,1),(x1+1,y+depth,1.1)],7*s,dens*.75,dry=.3)
def loco(k,x,y,s=1,dens=1,cars=3):
    """증기 기관차와 화차"""
    f=lambda a,b:(x+a*s,y+b*s); poly(k,[f(-6,-12),f(-6,-46),f(20,-46),f(20,-37),f(86,-37),f(94,-30),f(94,-16),f(86,-12)],1.0*dens); poly(k,[f(-10,-50),f(-10,-46),f(26,-46),f(26,-50)],1.0*dens); L(k,[(*f(80,-37),1),(*f(80,-54),1.1)],4.2*s,dens); L(k,[(*f(60,-37),1),(*f(60,-45),.9)],4*s,dens); L(k,[(*f(42,-37),1),(*f(42,-43),.8)],3.4*s,dens); L(k,[(*f(92,-8),.8),(*f(104,0),.8)],2.4*s,dens)
    for a,r in ((8,8),(28,8),(48,8),(72,5.4),(86,5.4)): k.blot(*f(a,-r),r*s,0,0,dens,.08)
    L(k,[(*f(6,-8),1),(*f(50,-8),1)],1.4*s,dens)
    for i in range(cars): a=-20-i*66; poly(k,[f(a,-12),f(a,-38+(i%2)*10),f(a-56,-38+(i%2)*10),f(a-56,-12)],.85*dens); [k.blot(*f(a-b,-6),6*s,0,0,dens,.08) for b in (10,46)]; L(k,[(*f(a+2,-12),1),(*f(a+14,-12),1)],1.6*s,dens)
def tank(k,x,y,s=1,dens=1,dir=1):
    f=lambda a,b:(x+a*s*dir,y+b*s); poly(k,[f(-34,-4),f(-38,-10),f(-30,-17),f(28,-17),f(38,-10),f(32,-2),f(24,0),f(-26,0)],1.0*dens); poly(k,[f(-26,-17),f(-22,-24),f(22,-24),f(30,-17)],.95*dens); poly(k,[f(-14,-24),f(-10,-34),f(10,-35),f(16,-24)],1.0*dens); L(k,[(*f(12,-29),1),(*f(56,-32),.8)],1.8*s,dens)
def truck(k,x,y,s=1,dens=1,dir=1,snow=False):
    f=lambda a,b:(x+a*s*dir,y+b*s); poly(k,[f(-30,-8),f(-30,-30),f(-26,-34),f(6,-34),f(8,-8)],.8*dens); poly(k,[f(10,-8),f(10,-27),f(20,-27),f(23,-18),f(34,-17),f(35,-8)],.95*dens); [k.blot(*f(a,-5),5.6*s,0,0,dens,.08) for a in (-22,-10,26)]
def pole_e(k,x,y,s=1,dens=.9,lean=0): L(k,[(x,y,1),(x+lean*s,y-96*s,.7)],1.9*s,dens); L(k,[(x-13*s+lean*s,y-84*s,.8),(x+13*s+lean*s,y-86*s,.8)],1.4*s,dens)
def flagpole(k,x,y,s=1,dens=.9): L(k,[(x,y,1),(x+1,y-150*s,.6)],1.7*s,dens)
def hanok(k,x,y,s=1,dens=1,w=1.0,two=False):
    """기와집·전각: 휘어 오른 지붕"""
    f=lambda a,b:(x+a*s*w,y+b*s); W=70
    def roof(yb,wd,h): 
        poly(k,[f(-wd-14,yb-5),f(-wd*.62,yb-h),f(wd*.62,yb-h),f(wd+14,yb-5),f(wd*.8,yb+1),f(0,yb+4),f(-wd*.8,yb+1)],.92*dens,1.2,.4,2.2); L(k,[(*f(-wd-18,yb-9),.4),(*f(-wd*.7,yb+1),1),(*f(0,yb+4),1),(*f(wd*.7,yb+1),1),(*f(wd+18,yb-9),.4)],2.6*s,dens); L(k,[(*f(-wd*.66,yb-h-1),.7),(*f(0,yb-h+1),1),(*f(wd*.66,yb-h-1),.7)],3.2*s,dens)
        for i in range(9): a=-wd*.72+i*wd*.18; L(k,[(*f(a*.82,yb-h+2),.6),(*f(a*1.1,yb),.5)],.8*s,.5*dens)
    roof(-34,W,24); 
    if two: [L(k,[(*f(a,-58),1),(*f(a,-72),1)],2.4*s,dens) for a in (-40,-14,14,40)]; roof(-72,W*.80,26)
    for a in (-58,-34,-11,11,34,58): L(k,[(*f(a,-32),1),(*f(a,0),1)],2.2*s,dens)
    L(k,[(*f(-66,1),1),(*f(66,1),1)],2.6*s,dens*.8); poly(k,[f(-56,-30),f(56,-30),f(56,-2),f(-56,-2)],.22*dens)
def ruin(k,x,y,w=90,h=120,seed=0,dens=.9,rows=3):
    """무너진 건물: 이 빠진 벽과 빈 창"""
    r=np.random.default_rng(seed+5); n=7; top=[(x-w/2+w*i/n,y-h*(.55+.45*r.random())*(1-.25*abs(i/n-.4))) for i in range(n+1)]; pts=[(x-w/2,y)]
    for i,(a,b) in enumerate(top): pts+=[(a,b),(a+w/n*.55,b+r.normal(0,5))]
    pts=[p for p in pts if p[0]<=x+w/2+3]+[(x+w/2,y)]; m=Image.new('L',(k.w,k.h),0); d=ImageDraw.Draw(m); d.polygon([(float(a),float(b)) for a,b in pts],fill=255); cw=w/5
    for i in range(4):
        for j in range(rows): cx=x-w/2+cw*(i+.75); cy=y-h*.16-j*h*.27; d.rectangle([cx-cw*.24,cy-h*.08,cx+cw*.24,cy+h*.07],fill=40 if r.random()>.25 else 200)
    k.wash(np.asarray(m,np.float32)/255,.75*dens,1.1,.5,.3,1.4,seed); [k.blot(x+r.normal(0,w*.45),y-3*r.random(),2+7*r.random()**2,0,.3,.8*dens,.5) for _ in range(16)]
def sandbags(k,x0,x1,y,rows=3,s=1,dens=.9,seed=0,snow=False):
    r=np.random.default_rng(seed+15)
    for j in range(rows):
        x=x0+(j%2)*9*s
        while x<x1: w=(17+5*r.random())*s; yy=y-j*9*s+r.normal(0,1); L(k,[(x,yy,.7),(x+w*.5,yy-1,1),(x+w,yy,.7)],5.4*s,dens*(.62+.3*r.random()),dry=.25,streak=1.0); L(k,[(x+1,yy+4.6*s,.5),(x+w-1,yy+4.6*s,.5)],.9*s,dens); x+=w+2*s
def stump(k,x,y,s=1,seed=0,dens=.95):
    r=np.random.default_rng(seed+25); h=(26+60*r.random())*s; a=r.normal(0,.16); q=[(x,y,1.2),(x+a*h*.5,y-h*.5,.9),(x+a*h,y-h,.7)]; L(k,q,4*s*(.7+.6*r.random()),dens,dry=.4,streak=1.1)
    for i in range(int(1+3*r.random())): t=.45+.5*r.random(); d=1 if r.random()>.5 else -1; L(k,[(x+a*h*t,y-h*t,.8),(x+a*h*t+d*(8+16*r.random())*s,y-h*t-(4+16*r.random())*s,.1)],1.5*s,dens)
def wire(k,x0,x1,y,s=1,dens=.8,seed=0,ys=None):
    """철조망과 말뚝"""
    r=np.random.default_rng(seed+35); xs=np.arange(x0,x1,46*s); Y=lambda x: y if ys is None else ys[int(np.clip(x,0,k.w-1))]
    P=[(x+r.normal(0,4),Y(x),-(24+6*r.random())*s) for x in xs]; [L(k,[(a,b+3,1),(a+r.normal(0,4),b+c,.8)],1.5*s,dens) for a,b,c in P]
    for (a,b,c),(d,e,f) in zip(P,P[1:]):
        for t in (.35,.92): L(k,[(a,b+c*t,.7),((a+d)/2,(b+c*t+e+f*t)/2+4*s,.6),(d,e+f*t,.7)],.7*s,dens*.8)
def bamboo(k,x,y,h=300,s=1,seed=0,dens=.9,leaves=16):
    r=np.random.default_rng(seed+45); n=8; px,py=x,y; a=r.normal(0,.03)
    for i in range(n): l=h/n; qx,qy=px+a*l,py-l+3; L(k,[(px,py,1),(qx,qy,1)],3.0*s*(1-.05*i),dens*(.75+.25*r.random()),dry=.35,streak=1.1); L(k,[(px-3.6*s,py,.8),(px+3.6*s,py,.8)],.9*s,dens); px,py=qx,qy-3; a+=r.normal(0,.018)
    for i in range(leaves): t=.35+.65*r.random(); bx,by=x+(px-x)*t,y-h*t; d=1 if r.random()>.5 else -1; q=(20+26*r.random())*s; ax=d*(.6+.5*r.random()); [L(k,[(bx+d*12*s,by-6*s,.2),(bx+d*12*s+ax*q*.5,by+q*.18+j*7*s,1),(bx+d*12*s+ax*q,by+q*.6+j*11*s,.02)],2.7*s,dens*(.5+.5*r.random()),dry=.1) for j in range(2)]
def tree(k,x,y,s=1,seed=0,dens=.95,bare=False):
    """잎나무(먹). 가지를 돌려주어 꽃·잎을 얹을 수 있다"""
    r=np.random.default_rng(seed+55); tips=[]
    def br(x,y,a,l,w,d):
        q=[(x,y,1)]; 
        for i in range(3): a+=r.normal(0,.16); x+=math.cos(a)*l/3; y+=math.sin(a)*l/3; q.append((x,y,1-.17*(i+1)))
        L(k,q,w,dens,dry=.2,streak=1.0); tips.append((x,y))
        if d<3:
            for j in range(2 if d<2 else 2): br(x,y,a+(-1)**j*(.34+.42*r.random()),l*(.62+.18*r.random()),w*.6,d+1)
    br(x,y,-math.pi/2+r.normal(0,.1),62*s,5.2*s,0); return tips
def poplar(k,x,y,s=1,seed=0,dens=.8):
    r=np.random.default_rng(seed+65); L(k,[(x,y,1),(x+r.normal(0,3),y-120*s,.3)],2.4*s,dens)
    for i in range(46): t=.18+.8*r.random(); w=(17*(1-abs(t-.42)*1.4))*s; cx=x+r.normal(0,w*.45); cy=y-118*s*t; L(k,[(cx-2*s,cy+4*s,.6),(cx+r.normal(0,2),cy-7*s,.3)],2.8*s,dens*(.25+.45*r.random()),dry=.2)
def chute(k,x,y,s=1,seed=0,dens=.9,man=True):
    a=[(x-22*s,y),(x-20*s,y-12*s),(x-11*s,y-20*s),(x,y-22.5*s),(x+11*s,y-20*s),(x+20*s,y-12*s),(x+22*s,y)]; poly(k,a+[(x+13*s,y-3*s),(x+4*s,y+1*s),(x-6*s,y-3*s),(x-14*s,y+1*s)],.55*dens,.9,.4,.8,seed); L(k,[(p[0],p[1],.6) for p in a],1.0*s,dens)
    if man: 
        for d in (-20,-9,2,13,21): L(k,[(x+d*s,y,.4),(x,y+27*s,.5)],.5*s,.7*dens)
        L(k,[(x,y+27*s,1),(x+1*s,y+36*s,.8)],2.4*s,dens); k.blot(x,y+24.5*s,1.8*s,0,0,dens,.1)
def tent(k,x,y,s=1,dens=.8,big=True):
    f=lambda a,b:(x+a*s,y+b*s); poly(k,[f(-52,0),f(-44,-20),f(-16,-46),f(22,-46),f(46,-20),f(54,0)],.42*dens,1.4,.4,2); L(k,[(*f(-52,0),.6),(*f(-44,-20),.8),(*f(-15,-47),1)],1.5*s,dens); L(k,[(*f(-16,-47),1),(*f(23,-47),1)],1.8*s,dens); L(k,[(*f(23,-47),1),(*f(46,-20),.8),(*f(55,0),.6)],1.5*s,dens); L(k,[(*f(-16,-46),.8),(*f(-22,-22),.7),(*f(-24,0),.8)],1.2*s,dens); L(k,[(*f(-16,-46),.8),(*f(-8,-20),.7),(*f(-6,0),.8)],1.2*s,dens); poly(k,[f(-16,-44),f(-23,0),f(-7,0)],.75*dens)
def crowd(k,x0,x1,y,n,s=1,seed=0,dens=1,dir=1,kinds=None,ys=None,row=14):
    """사람들. 뒤에서 앞으로"""
    r=np.random.default_rng(seed+75); kinds=kinds or ['woman','porter','man','elder','child','man','woman','woman']; P=sorted([(r.random(),x0+(x1-x0)*(i+.5*r.random())/n,kinds[int(r.random()*len(kinds))]) for i in range(n)])
    for q,(d,x,c) in enumerate(P): walker(k,x,(y if ys is None else ys[int(np.clip(x,0,k.w-1))])+d*row*s,s*(.86+.2*d),c,dir if r.random()>.1 else -dir,seed=seed*31+q,dens=dens*(.75+.25*d))
def figure_back(k,x,y,s=1,dens=1,red=None,wind=1):
    """뒤에서 본 무명: 갓, 도포 자락, 칼. red 에 다른 Ink 를 주면 붉은 띠를 그린다"""
    f=lambda a,b,p=1:(x+a*s,y+b*s,p)
    poly(k,[f(-15,-92)[:2],f(-26,-58)[:2],f(-34,-14)[:2],f(-44*wind,-2)[:2],f(-12,-4)[:2],f(0,-8)[:2],f(16,-3)[:2],f(27,-10)[:2],f(22,-56)[:2],f(15,-92)[:2],f(6,-99)[:2],f(-6,-99)[:2]],.9*dens,1.2*s**.5,.5,1.5)
    for a,b,c in ((-8,-88,-16),(4,-86,2),(12,-80,16),(-14,-70,-28)): L(k,[f(a,b,.7),f((a+c)/2,(b-8)/2,.9),f(c,-7,.2)],1.8*s,dens*.8,dry=.4)
    L(k,[f(-14,-90,.8),f(-22,-70,1),f(-20,-50,.6)],5.2*s,dens); L(k,[f(14,-90,.8),f(25,-72,1),f(28,-54,.7)],5*s,dens); L(k,[f(-8,-5,.8),f(-9,2,1)],3*s,dens); L(k,[f(8,-5,.8),f(9,2,1)],3*s,dens)
    L(k,[f(27,-56,.9),f(44,-20,.9),f(52,-2,.3)],1.7*s,dens); L(k,[f(23,-60,1),f(31,-50,1)],2.2*s,dens)     # 칼
    k.blot(*f(0,-104)[:2],6.2*s,0,0,dens,.15); L(k,[f(-26,-108,.4),f(-10,-110,1),f(10,-110,1),f(27,-107,.4)],2.6*s,dens); poly(k,[f(-9,-110)[:2],f(-7.5,-125)[:2],f(7.5,-125)[:2],f(9,-110)[:2]],1.0*dens,.8)
    if red is not None: L(red,[f(-21,-64,.8),f(0,-61,1),f(20,-63,.8)],3.4*s,1.0); L(red,[f(-18,-62,1),f(-44*wind,-66,.9),f(-70*wind,-54,.7),f(-104*wind,-64,.15)],3.4*s,1.0,dry=.3); L(red,[f(-18,-60,.9),f(-40*wind,-50,.8),f(-62*wind,-40,.5),f(-80*wind,-42,.1)],2.6*s,1.0,dry=.3)
def under(y,h): yy=np.arange(h,dtype=np.float32)[:,None]; return smooth(-2,2,yy-y[None])
