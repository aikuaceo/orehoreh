"""마을 사람들(먹 선과 옅은 채색) → g3/assets/ui/villagers.webp. 11x2 칸, 한 칸 84x98, 오른쪽을 보고 걷는 두 걸음.
   0 물동이 인 아낙 1 뛰는 사내아이 2 지게꾼 3 갓 쓴 어른 4 아기 업은 어머니 5 보따리 인 아낙 6 댕기 머리 소녀 7 괭이 멘 농부 8 짐 든 피란민 9 군복 입은 이 10 붕대 상자 든 사람"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
import gen_village as g; from ink import *
g.SC=4; g.W,g.H=480,560; W,H=480,560; g._n.clear()
SK=(228,190,154); HR=(40,33,30); IV=(243,237,222); IND=(74,92,124); BR=(140,104,72); OC=(204,164,92); SG=(132,146,110); RO=(188,110,100); GR=(150,144,130); DK=(62,54,50); OL=(112,112,78)
class M:
    def __init__(s,seed,k=1.0): s.v=g.V(seed); s.k=k
    def t(s,p): return [(60+(q[0]-60)*s.k,132+(q[1]-132)*s.k)+tuple(q[2:]) for q in p]
    def poly(s,p,c,o=True,w=1.15,**kw): p=s.t(p); s.v.poly(p,c,shade=.16,soft=.35,**kw); (o and s.v.l2(p+[p[0]],w,.95,dry=.05,hair=.6))
    def ln(s,p,w=1.15,d=.95): s.v.l2(s.t(p),w,d,dry=.05,hair=.6)
    def limb(s,a,b,w0,w1,c,o=True):
        import math; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1; nx,ny=-dy/L,dx/L; s.poly([(a[0]+nx*w0,a[1]+ny*w0),(b[0]+nx*w1,b[1]+ny*w1),(b[0]-nx*w1,b[1]-ny*w1),(a[0]-nx*w0,a[1]-ny*w0)],c,o)
    def disc(s,x,y,rx,ry,c,o=True,n=18,a0=0,a1=6.2832,**kw):
        import math; s.poly([(x+math.cos(a0+(a1-a0)*i/(n-1))*rx,y+math.sin(a0+(a1-a0)*i/(n-1))*ry) for i in range(n)],c,o,**kw)
def shadow(m): 
    for r,a in ((19,.10),(14,.12),(9,.12)): m.v.poly(m.t([(60+math.cos(t/9*math.pi)*r,132.5+math.sin(t/9*math.pi)*r*.30) for t in range(18)]),(60,46,34),a,shade=0,soft=1.4)
import math
def foot(m,x,y,c=(240,234,222)): m.poly([(x-4,y-4),(x+3,y-4),(x+8,y-1),(x+8,y+1),(x-4,y+1)],c,w=.95)
def legs(m,f,c,shoe=(236,230,216),st=1.0):
    a=(11 if f==0 else -9)*st; b=-a*.9; lift=3
    for (d,yy) in ((b,lift if f==0 else 0),(a,0 if f==0 else lift)):
        kx=60+d*.42+2; m.limb((60,84),(kx,106),6.2,5.2,c); m.limb((kx,106),(60+d,126-yy),5.2,4.0,c); foot(m,60+d,131-yy,shoe)
def skirt(m,f,c,hem=122):
    s=3 if f else -2
    for d,y in ((-7-s,131),(8+s,131 if f else 129)): foot(m,60+d-1,y)
    m.poly([(53,72),(67,72),(72,88),(78+s*.4,108),(80+s,hem),(68,hem+2.4),(54,hem+2.2),(42-s*.5,hem-.5),(46,104),(50,88)],c); [m.ln([(x0,82),(x1+s*.4,118)],.6,.5) for x0,x1 in ((57,52),(62,63),(65,72))]
def top(m,c,y1=80,tie=RO,w=9): m.poly([(60-w,57),(56,53),(65,53),(60+w,57),(60+w+1,70),(60+w-.5,y1),(60-w,y1),(60-w-1.5,70)],c); m.ln([(60,54),(66,62),(61,y1-2)],.9); (tie and m.ln([(64,62),(65,75)],1.5)); 
def head(m,hair='bun',y=42,x=62,skin=SK):
    m.limb((60.5,54),(61,49),3.2,3.2,skin,False); m.disc(x,y,9.2,10.2,skin)
    if hair=='bun': m.poly([(x+4,y-10.2),(x-3,y-11.6),(x-9.4,y-6),(x-10.6,y+3),(x-6,y+4),(x-3,y-3),(x+3,y-6.5)],HR); m.disc(x-11,y+4.5,4.2,3.8,HR)
    elif hair=='short': m.poly([(x+7.5,y-8),(x,y-11.4),(x-8,y-8.4),(x-10.4,y),(x-7.2,y+3.4),(x-4.4,y-3),(x+5,y-5)],HR)
    elif hair=='braid': m.poly([(x+6.5,y-9),(x-2,y-11.6),(x-9.4,y-7),(x-10.4,y+2),(x-6,y+4),(x-3,y-3),(x+4,y-6)],HR); m.limb((x-8.6,y+2),(x-13,y+24),2.6,1.6,HR); m.limb((x-13,y+24),(x-14.5,y+30),2.0,2.6,RO)
    elif hair=='band': m.poly([(x+7.5,y-8),(x,y-11.4),(x-8,y-8.4),(x-10.4,y),(x-7.2,y+3.4),(x-4.4,y-3),(x+5,y-5)],HR); m.poly([(x-10,y-6),(x+8.6,y-7.6),(x+8.8,y-4),(x-10,y-1.8)],IV)
    m.disc(x+5.2,y+1,.9,1.3,(30,24,22),False)
def arm(m,f,c,hand=None,a=None,sh=(58,60)):
    s=a if a is not None else (9 if f else -8); e=(sh[0]+s*.45,sh[1]+13); hnd=hand or (sh[0]+s,sh[1]+24); m.limb(sh,e,4.0,3.8,c); m.limb(e,hnd,3.8,3.2,c); m.disc(hnd[0],hnd[1]+1.5,2.6,2.8,SK,w=.8)
def kid(seed,f,girl):
    m=M(seed,.70); shadow(m)
    if girl: skirt(m,f,RO,118); top(m,(232,206,120),76,IND,8); head(m,'braid'); arm(m,f,(232,206,120))
    else: legs(m,f,GR,st=1.5); top(m,IV,84,None,8.5); head(m,'short'); arm(m,f,IV,a=(15 if f else -13)); 
    return m
def person(i,f):
    if i==1: return kid(610+f,f,False)
    if i==6: return kid(620+f,f,True)
    m=M(600+i*7+f); shadow(m); b=-1.2 if f else 0; 
    if i==0:
        arm(m,f,IV,(50,34+b),sh=(55,60)); skirt(m,f,IND); top(m,IV,78,RO); head(m,'bun'); m.disc(62,30+b,8,2.6,GR,w=.9); m.poly([(56,29+b),(50,20+b),(53,11+b),(57,8+b),(67,8+b),(71,11+b),(74,20+b),(68,29+b)],(128,82,52)); m.disc(62,8+b,5.4,1.8,(70,46,32),w=.9); arm(m,f,IV)
    elif i==2:
        m.poly([(50,40),(40,16),(27,22),(24,50),(36,66),(52,66)],(150,112,66)); [m.ln([(26+k*4,24+k*7),(45+k*2,17+k*9)],1.0) for k in range(5)]; m.limb((49,30),(44,96),1.7,1.7,BR); m.limb((44,70),(34,72),1.5,1.5,BR); legs(m,f,IV,(120,90,60)); top(m,IV,86,None); head(m,'band'); arm(m,f,IV,(72,82)); m.limb((74,70),(78,131),1.4,1.2,BR)
    elif i==3:
        legs(m,f,IV); m.poly([(51,56),(68,56),(73,84),(77+f*2,114),(46-f*2,114),(48,84)],IV); m.ln([(60,55),(66,64),(62,112)],.9); m.ln([(63,66),(64,82)],1.4); head(m,'short'); m.poly([(58,50),(68,50),(65,60),(62,62)],(226,222,212)); m.disc(62,34,17,3.6,(34,29,27)); m.poly([(55,33),(57,20),(67,20),(69,33)],(34,29,27)); arm(m,f,IV,(76,84)); m.limb((77,76),(80,131),1.3,1.1,BR)
    elif i==4:
        m.disc(47,64,10,12,(196,120,104)); m.disc(46,51,6.4,6.6,SK); m.poly([(50,45),(43,44),(39,50),(41,54),(45,49)],HR); skirt(m,f,(120,96,110)); top(m,IV,78,IND); m.poly([(50,64),(70,66),(70,72),(49,72)],(196,120,104)); head(m,'bun'); arm(m,f,IV,(46,78)) 
    elif i==5:
        arm(m,f,(226,216,190),(47,30+b),sh=(54,60)); skirt(m,f,(150,112,84)); top(m,(226,216,190),78,IND); head(m,'bun'); m.disc(62,25+b,17,9,(196,86,70)); m.poly([(58,18+b),(62,10+b),(68,17+b)],(196,86,70)); m.ln([(46,24+b),(60,20+b),(78,27+b)],.9); arm(m,f,(226,216,190))
    elif i==7:
        legs(m,f,(206,196,170),(120,90,60)); top(m,(216,206,180),86,None); head(m,'band'); m.limb((44,74),(84,42),1.5,1.4,BR); m.poly([(82,40),(88,46),(82,58),(79,55),(82,47)],(96,98,104)); arm(m,f,(216,206,180),(62,64))
    elif i==8:
        m.disc(43,66,11,13,OL); m.ln([(36,60),(50,72)],.9); legs(m,f,DK,(70,60,52)); top(m,(122,104,84),88,None); head(m,'short'); m.poly([(53,34),(55,28),(68,28),(73,33),(73,35.5)],(96,84,70)); m.ln([(52,56),(66,76)],1.3); arm(m,f,(122,104,84),(66,88)); m.poly([(58,90),(74,90),(75,104),(57,104)],(150,108,70)); m.ln([(62,90),(63,86),(69,86),(70,90)],1.1)
    elif i==9:
        legs(m,f,OL,(60,50,42)); top(m,OL,88,None); m.poly([(50,82),(70,82),(70,86.5),(50,86.5)],(84,72,50)); head(m,'short'); m.poly([(53,36),(55,28),(70,28),(72,35),(78,37),(72,38.5),(53,38.5)],OL); arm(m,f,OL)
    else:
        legs(m,f,(96,92,84),(60,50,42)); top(m,(236,230,214),92,None); m.poly([(50,64),(57,63),(57.6,69),(50.4,70)],(250,248,240)); head(m,'bun'); arm(m,f,(236,230,214),(70,84)); m.poly([(62,84),(80,84),(80,96),(62,96)],(226,216,192)); m.ln([(66,84),(68,80),(74,80),(76,84)],1.1)
    return m
if __name__=='__main__':
    w,h=84,98; sh=Image.new('RGBA',(11*w,2*h),(0,0,0,0))
    for i in range(11):
        for f in range(2): sh.paste(Image.fromarray(person(i,f).v.out(),'RGBA').resize((w,h),Image.LANCZOS),(i*w,f*h))
    sh.save(ROOT+'/g3/assets/ui/villagers.webp',quality=88,method=6); print(os.path.getsize(ROOT+'/g3/assets/ui/villagers.webp')//1024,'KB'); b=Image.new('RGBA',sh.size,(214,196,158,255)); b.alpha_composite(sh); b.convert('RGB').resize((sh.width*2,sh.height*2),Image.LANCZOS).save(ROOT+'/art/g3ui/out/villagers.png')
