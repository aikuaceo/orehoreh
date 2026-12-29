"""마을 바탕: 산 아래 냇가의 터, 돌담과 길 → g3/assets/ui/village_bg.webp (1800x800)
   건물 자리(그림 좌표)는 js/ui/village.js 의 SPOT 과 같다."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from paint import *
W,H=1800,800; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rg=np.random.default_rng(12); n1=norm(fbm(W,H,.004,None,5,.55,seed=3)); n2=norm(fbm(W,H,.02,None,4,.6,seed=4)); n3=norm(fbm(W,H,.09,None,3,.6,seed=5)); PP=paper(W,H,2,1.2)
im=np.ones((H,W,3),np.float32)*np.array((238,229,208),np.float32); im*=(.95+.06*n1+.04*PP)[...,None]
def comp(m,col,sh=.18): global im; c=np.array(col,np.float32)*(1-sh*.5+sh*(.5*n1+.3*n2+.2*n3))[...,None]; im=im*(1-m[...,None])+c*m[...,None]
def lay(k,kk=1.9,col=(36,30,26),a=1): global im; q=k.alpha(kk)[...,None]*a; im=im*(1-q)+np.array(col,np.float32)*q
def poly(p,soft=2,warp=0,seed=1):
    i=Image.new('L',(W,H),0); ImageDraw.Draw(i).polygon([(float(a),float(b)) for a,b in p],fill=255); m=np.asarray(i,np.float32)/255
    if warp: m=nd.map_coordinates(m,[yy+(n2-.5)*2*warp,xx+(n3-.5)*2*warp],order=1)
    return blur(m,soft)
# 먼 산
for i,(b,a,f,d,fd,pk) in enumerate([(120,70,.004,.30,120,[(420,260,60),(1240,320,74)]),(170,60,.005,.42,110,[(180,240,70),(860,300,56),(1600,260,76)])]): k=Ink(W,H,seed=30+i); y=ridge(W,b,a,f,40+i,peaks=pk); mount(k,y,d,fd,seed=i); i and texture(k,y,240,(18,50),(1.6,3.6),(.25,.6),80,seed=3); outline(k,y,2.4 if i else 1.6,.6 if i else .4,seed=i); lay(k,1.7,(62,66,66) if not i else (46,46,44))
fog=np.exp(-((yy-196)/46)**2)*(.75+.4*n1); comp(np.clip(fog,0,1)*.9,(238,230,210),.05)
# 땅: 바깥은 풀빛, 안은 다져진 흙빛
g=smooth(176,250,yy+26*(n1-.5)); comp(g*.96,(186,184,140),.34); WALL=[(96,470),(196,330),(360,226),(640,178),(960,164),(1290,176),(1530,250),(1690,372),(1716,520)]
inn=poly(WALL+[(1740,820),(60,820)],26,10); comp(inn*.92,(218,201,160),.26); comp(inn*smooth(.52,.72,n2)*.42,(190,184,132),.2)
# 길
def road(p,R): 
    i=Image.new('L',(W,H),0); d=ImageDraw.Draw(i); q=spline([(a,b,1) for a,b in p],3)[:,:2]; [d.ellipse((x-R*1.3,y-R*.62,x+R*1.3,y+R*.62),fill=255) for x,y in q]; m=np.asarray(i,np.float32)/255; return blur(nd.map_coordinates(m,[yy+(n2-.5)*16,xx+(n3-.5)*18],order=1),3)
RD=[([(1740,470),(1580,500),(1340,520),(1100,520),(860,500),(620,540),(420,600),(300,700)],34),([(860,500),(840,400),(900,320),(930,300)],24),([(860,500),(700,420),(640,330)],22),([(1100,520),(1200,420),(1260,320)],20),([(860,510),(800,640),(760,720)],24),([(620,540),(520,470),(420,400),(350,340)],20),([(1100,520),(1180,600),(1220,680)],22),([(420,600),(300,540),(250,500)],20)]
r=np.zeros((H,W),np.float32)
for p,R in RD: r=np.maximum(r,road(p,R))
pl=poly([(700,500),(860,430),(1060,490),(900,575)],8,8); r=np.maximum(r,pl); comp(r*.86,(233,217,178),.2); e=np.clip(r-blur(r,5),0,1); comp(np.clip((blur(r,3)-r),0,1)*.9,(150,128,92),.2)
# 냇물 (왼쪽)
S=[(-30,300),(70,350),(120,440),(110,540),(170,640),(250,730),(290,840)]; q=spline([(a,b,1) for a,b in S],2)[:,:2]; i=Image.new('L',(W,H),0); d=ImageDraw.Draw(i); [d.ellipse((x-46-j*.03,y-24,x+46+j*.03,y+24),fill=255) for j,(x,y) in enumerate(q)]; wm=blur(nd.map_coordinates(np.asarray(i,np.float32)/255,[yy+(n2-.5)*14,xx+(n3-.5)*18],order=1),1.6); comp(blur(wm,6)*.8,(168,150,112)); comp(wm,(150,178,182),.3)
k=Ink(W,H,seed=50)
for j in range(150):
    t=int(rg.random()*len(q)); x,y=q[t]; x+=rg.normal(0,20); y+=rg.normal(0,9); l=8+16*rg.random(); k.stroke([(x-l,y,.2),(x,y-1.6,.9),(x+l,y+1,.2)],R=1.3,ink=1,dry=.4,grain=.7,amt=.6)
lay(k,1.8,(74,108,122)); k=Ink(W,H,seed=51)
for sgn in (-1,1):
    for j in range(0,len(q)-40,34): a=[(q[j+t][0]+sgn*(47+2*math.sin(j+t)),q[j+t][1]+sgn*7,.5+.6*rg.random()) for t in range(0,40,10)]; k.stroke(a,R=2.2,ink=1.05,dry=.4,grain=.8,amt=.9)
    for j in range(16): t=int(rg.random()*len(q)); x,y=q[t][0]+sgn*(52+8*rg.random()),q[t][1]+sgn*8; k.stroke([(x-9,y,.6),(x-4,y-8,1),(x+5,y-8,1),(x+10,y,.6)],R=1.8,ink=1.05,dry=.3,grain=.7,amt=.9)
lay(k)
# 돌담 (뒤에서 앞으로)
wq=spline([(a,b,1) for a,b in WALL],1)[:,:2]; hh=30; up=[(x,y-hh) for x,y in wq]; GATE=(1.0,1.0); m=poly([*map(tuple,wq)]+up[::-1],1); comp(blur(np.roll(m,9,0),5)*.35,(70,56,40)); comp(m,(176,170,154),.4); tp=poly(up+[(x,y-9) for x,y in up][::-1],1); comp(tp,(206,200,184),.3); k=Ink(W,H,seed=52)
for ln,R in ((wq,2.2),(np.array(up),1.8),(np.array([(x,y-9) for x,y in up]),1.6)): [k.stroke([(ln[t][0],ln[t][1],.6+.5*rg.random()) for t in range(j,min(len(ln),j+90),14)],R=R,ink=1.05,dry=.35,grain=.8,amt=.92) for j in range(0,len(ln)-20,80)]
for j in range(0,len(wq)-6,1):
    if rg.random()<.105:
        x,y=wq[j]; z=4+rg.random()*(hh-8); w=5+6*rg.random(); k.stroke([(x-w,y-z,.5),(x-w*.4,y-z-4,1),(x+w*.6,y-z-3,.9),(x+w,y-z+2,.5)],R=1.1,ink=1,dry=.3,grain=.7,amt=.75)
lay(k)
# 문: 돌담 오른쪽 끝, 길이 나가는 곳
def gate(x,y,s=1):
    k=Ink(W,H,seed=53); P=lambda a,b:(x+a*s,y+b*s); comp(poly([P(-10,0),P(8,10),P(8,-78),P(-10,-84)],.8),(122,86,56),.3); comp(poly([P(70,34),P(90,44),P(90,-44),P(70,-52)],.8),(122,86,56),.3); comp(poly([P(-34,-76),P(104,-20),P(88,-58),P(0,-112),P(-26,-100)],.8),(86,96,108),.4)
    for a in ([(-10,0),(-10,-84)],[(8,10),(8,-76)],[(70,34),(70,-50)],[(90,44),(90,-40)],[(-34,-76),(20,-60),(104,-20)],[(-26,-100),(0,-112),(88,-58),(104,-20)],[(-34,-76),(-26,-100)]): k.stroke([(*P(*q),1) for q in a],R=2.4,ink=1.05,dry=.15,grain=.7,amt=.96)
    [k.stroke([(*P(-26+j*12.5,-98+j*5.0+2),.8),(*P(-28+j*13,-76+j*5.3),.8)],R=1.4,ink=1,dry=.3,grain=.7,amt=.7) for j in range(10)]; lay(k)
gate(1652,430,1.05)
# 나무, 풀, 바위
k=Ink(W,H,seed=54); T=[(60,300,1.5),(150,250,1.2),(28,420,1.3),(250,214,1.1),(480,176,1.0),(770,150,1.05),(1120,150,1.0),(1420,190,1.15),(1600,236,1.35),(1760,330,1.6),(1775,640,1.7),(30,640,1.6),(70,760,1.5)]
for x,y,s in T: comp(np.clip(1-np.hypot((xx-x)/(46*s),(yy-y)/(15*s)),0,1)**.7*.3,(60,58,36))
k0=Ink(W,H,seed=56)
for j,(x,y,s) in enumerate(T):
    for a,b,rr in ((-14,-62,30),(18,-86,26),(-4,-104,22),(22,-50,24)): comp(np.clip(1.5-np.hypot((xx-x-a*s)/(rr*s),(yy-y-b*s)/(rr*s*.6))*1.5,0,1)*.62,(110,128,92),.5)
    pine(k,x,y,s,seed=j)
for j in range(230):
    x,y=rg.random()*W,230+rg.random()*(H-230)
    if r[int(y),int(x)]>.2 or wm[int(y),int(x)]>.1: continue
    grass(k,x,y,.42+.2*rg.random(),4,seed=j,dens=.6)
lay(k,1.8,(38,34,28)); e=np.minimum.reduce([xx,W-xx,(H-yy)*1.2]); m=smooth(120,0,e+60*(n1-.5)); im*=(1-.22*m)[...,None]
# 살림: 장독, 울타리, 감나무, 짚가리, 장작, 텃밭, 바위, 나무다리
import gen_village as G
def rock(v,sc=1): 
    v.shadow(-10*sc,-8*sc,12*sc,8*sc,.22); c=v.P(0,0,0); q=[(-30,4),(-26,-12),(-10,-25),(10,-22),(26,-8),(30,6),(8,12),(-14,12)]; q=[(c[0]+a*sc,c[1]+b*sc) for a,b in q]; v.poly(q,(184,178,162),shade=.4); v.poly([q[3],q[4],q[5],q[6],(c[0]+2*sc,c[1]-4*sc)],(146,140,126),shade=.3); v.l2(q+[q[0]],2.0); v.l2([q[3],(c[0]+2*sc,c[1]-4*sc),q[6]],1.2,.8); v.l2([(c[0]-18*sc,c[1]-8*sc),(c[0]-8*sc,c[1]-14*sc)],1.0,.7)
def jars(v):
    v.box(-20,-14,20,14,0,3,G.ST,R=1.2)
    for x,y,r,h in ((-12,-8,4.4,10),(0,-9,5,12),(12,-8,4.2,9),(-13,5,3.6,8),(-2,6,4.2,10),(10,6,3.6,8)): v.jar(x,y-4,r,h)
def fence(v,n=6):
    for j in range(n): x=-30+j*60/(n-1); v.post(x,0,0,13,1.9)
    v.l([(-32,0,9.5),(32,0,9.5)],1.5); v.l([(-32,0,4.5),(32,0,4.5)],1.4)
def persim(v):
    v.shadow(-14,-10,14,10,.2); v.l([(0,0,0),(1,0,14),(-2,0,28)],4.4); [v.l([(0,0,h),(a,-a*.6,h+14),(a*1.7,-a*.9,h+22)],2.2) for h,a in ((14,-10),(17,11),(24,-7),(26,8))]; v.flush(); c=v.P(0,0,48); t=np.linspace(0,6.28,15)[:-1]
    for dx,dy,R in ((-34,16,24),(34,12,25),(0,-14,34),(-6,14,26),(16,-2,26)): v.poly([(c[0]+dx+math.cos(a)*R*(1+.14*math.sin(a*5+dx)),c[1]+dy+math.sin(a)*R*.72*(1+.14*math.cos(a*4+dy))) for a in t],(142,132,72),shade=.5,a=.82)
    for j in range(15): a=v.r.random()*6.28; q=v.r.random()**.5; x,y=c[0]+math.cos(a)*56*q,c[1]+4+math.sin(a)*32*q; v.blot(x,y,4.6,0,0,1,.15); v.n+=1
    v.flush((214,104,42)); [v.l2([(c[0]+a,c[1]+b,.5),(c[0]+a+6,c[1]+b-4,1),(c[0]+a+11,c[1]+b+1,.5)],1.3,.75) for a,b in ((-44,4),(-20,-24),(6,-32),(28,-6),(-8,8),(18,20),(-34,24))]
def hay(v):
    for x,y in ((-10,0),(12,6)): c=v.P(x,y,0); v.shadow(x-6,y-5,x+7,y+6,.2); v.poly([(c[0]-19,c[1]),(c[0]-15,c[1]-32),(c[0],c[1]-50),(c[0]+15,c[1]-32),(c[0]+19,c[1]),(c[0],c[1]+6)],G.TH,shade=.4); v.l2([(c[0]-19,c[1]),(c[0]-15,c[1]-32),(c[0],c[1]-50),(c[0]+15,c[1]-32),(c[0]+19,c[1]),(c[0],c[1]+6),(c[0]-19,c[1])],1.9); v.l2([(c[0]-16,c[1]-20),(c[0],c[1]-16),(c[0]+16,c[1]-20)],1.7); [v.l2([(c[0]+a,c[1]-10,.5),(c[0]+a*.7,c[1]-30,.8)],1,.6) for a in (-10,-3,4,11)]
def logs(v): [v.box(-16,y,16,y+6,z,z+6,(150,108,70),R=1.3) for y,z in ((-9,0),(-2,0),(5,0),(-5,6),(2,6),(-2,12))]
def garden(v):
    v.q([(-34,-20,0),(34,-20,0),(34,20,0),(-34,20,0)],G.SOIL,shade=.4); v.l([(-34,20,0),(34,20,0),(34,-20,0)],1.7,dry=.3)
    for i in range(4):
        for j in range(8): c=v.P(-29+j*8.2,-14+i*10,0); [v.l2([(c[0],c[1],1),(c[0]+a,c[1]-7,.4)],1.7,.95) for a in (-6,0,6)]
    v.flush((96,124,66))
def bridge(v):
    v.q([(-40,-10,5),(40,-10,5),(40,10,5),(-40,10,5)],(168,126,82),shade=.3); v.q([(-40,10,5),(40,10,5),(40,10,0),(-40,10,0)],(110,78,50)); [v.l([(x,-10,5),(x,10,5)],1.2,.8) for x in range(-36,40,8)]; v.l([(-40,10,5),(40,10,5),(40,-10,5),(-40,-10,5),(-40,10,5)],1.9); [v.post(x,y,0,17,1.9) for x in (-38,0,38) for y in (-10,10)]; [v.l([(-40,y,16),(40,y,16)],1.5) for y in (-10,10)]
PROP=[(persim,1040,372,1.0),(persim,560,700,1.05),(jars,560,585,.9),(jars,1060,470,.72),(fence,1370,585,1),(fence,1420,614,1),(fence,1470,643,1),(garden,1450,730,1.05),(garden,960,700,.95),(hay,1590,640,1),(hay,1010,610,.8),(logs,668,520,.9),(logs,300,585,.8),(rock,800,265,.8),(rock,1500,330,.9),(rock,480,250,.7),(rock,330,770,1.1),(rock,1700,740,1.1),(rock,1130,770,.8),(fence,820,690,.9),(persim,1580,330,.9),(bridge,176,628,1.0)]
base=Image.fromarray(im.clip(0,255).astype(np.uint8)).convert('RGBA')
for i,(f,x,y,sc) in enumerate(sorted(PROP,key=lambda t:t[2])):
    v=G.V(700+i); f(v); c=Image.fromarray(v.out(),'RGBA'); w,h=int(240*sc),int(210*sc); base.alpha_composite(c.resize((w,h),Image.LANCZOS),(max(0,int(x-w*.49)),max(0,int(y-h*.786)))) if y-h*.786+h<=H and x+w*.51<=W else base.paste(Image.alpha_composite(base.crop((int(x-w*.49),int(y-h*.786),int(x-w*.49)+w,int(y-h*.786)+h)),c.resize((w,h),Image.LANCZOS)),(int(x-w*.49),int(y-h*.786)))
im=np.asarray(base.convert('RGB'),np.float32)
Image.fromarray(im.clip(0,255).astype(np.uint8)).save(ROOT+'/g3/assets/ui/village_bg.webp',quality=72,method=6); Image.fromarray(im.clip(0,255).astype(np.uint8)).save(ROOT+'/art/g3ui/out/village_bg.png'); print(os.path.getsize(ROOT+'/g3/assets/ui/village_bg.webp')//1024,'KB')
