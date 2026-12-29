"""무예 서고 배경(library.webp)과 책 일곱 권(books.webp)."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from ink import *
OUT=ROOT+'/g3/assets/ui/'; what=sys.argv[1:] or ['lib','books']
if 'lib' in what:
    W,H=1480,700; r=np.random.default_rng(5); f,c,cx,cy=560,.55,740,372
    def P3(th,y): z=math.cos(th)+c; return (cx+f*math.sin(th)/z,cy-f*y/z)
    im=Image.new('RGB',(W*2,H*2),(40,31,24)); d=ImageDraw.Draw(im); Q=lambda pts,col:d.polygon([(a*2,b*2) for a,b in pts],fill=tuple(int(v) for v in col)); rad=math.radians; TH=[rad(-90+15*i) for i in range(13)]; LV=[-.40,-.13,.14,.41,.68,.95]
    cols=[(66,78,98),(120,96,62),(104,58,44),(76,96,88),(116,106,86),(58,52,60),(136,120,84),(82,66,70)]; k=Ink(W,H,seed=61); O=dict(ink=1.05,dry=.4,grain=.8,streak=1.1)
    LN=lambda p,R,a=.9:k.stroke([(x,y,q) for x,y,q in p],R=R,amt=a,**O)
    for i in range(12):
        for j in range(5):
            a,b=TH[i]+.018,TH[i+1]-.018; y0,y1=LV[j]+.012,LV[j+1]-.012; m=(a+b)/2; near=1.55/(math.cos(m)+c); Q([P3(a,y0),P3(b,y0),P3(b,y1),P3(a,y1)],(30,23,18)); u=lambda s,t:P3(a+(b-a)*s,y0+(y1-y0)*t)
            t=r.random()
            if t<.62:                               # 눕혀 쌓은 책
                x=.05
                while x<.8:
                    w=.36+.2*r.random(); n=int(3+5*r.random()); h=.095; o=r.random()*.02
                    if x+w>.97: w=.97-x
                    if w<.2: break
                    base=cols[int(r.random()*8)]
                    for q in range(n):
                        dx=r.normal(0,.012); cl=[v*(.82+.36*r.random()) for v in (base if r.random()<.75 else cols[int(r.random()*8)])]; Q([u(x+dx,o+q*h),u(x+w+dx,o+q*h),u(x+w+dx,o+(q+1)*h-.012),u(x+dx,o+(q+1)*h-.012)],cl); Q([u(x+w*.80+dx,o+q*h+.012),u(x+w+dx,o+q*h+.012),u(x+w+dx,o+(q+1)*h-.028),u(x+w*.80+dx,o+(q+1)*h-.028)],(196,182,150)); A,B=u(x+dx,o+q*h),u(x+w+dx,o+q*h); LN([(*A,.6),(*B,.7)],1.5*near,.8)
                    x+=w+.05
            elif t<.84:                             # 두루마리
                for q in range(int(4+5*r.random())): x=.12+.11*q; rr=.05; z=[u(x+rr*math.cos(a_),.12+(q%2)*.17+1.15*rr*2*math.sin(a_)) for a_ in np.linspace(0,6.28,14)]; Q(z,(188,170,132)); LN([(*p,.7) for p in z],1.3*near,.9); C_=u(x,.12+(q%2)*.17); k.blot(*C_,2*near,0,0,.9,.2)
            else:                                   # 항아리와 붓
                z=[u(.5+dx,y) for dx,y in ((-.12,.02),(-.2,.3),(-.1,.5),(.1,.5),(.2,.3),(.12,.02))]; Q(z,(168,164,150)); LN([(*p,.8) for p in z+[z[0]]],1.8*near); [LN([(*u(.44+.04*q,.5),.7),(*u(.38+.08*q,.86),.6)],1.5*near) for q in range(4)]
    base=np.asarray(im.resize((W,H),Image.LANCZOS),np.float32)
    for i,t in enumerate(TH[1:-1]): z=1.55/(math.cos(t)+c); LN([(*P3(t,-.42),1),(*P3(t,.3),1),(*P3(t,1.0),1)],7.5*z)
    for y in LV: LN([(*P3(t,y),1) for t in np.linspace(rad(-88),rad(88),30)],6.2)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); fl=np.array([cy+f*.42/(math.cos(math.asin(max(-1,min(1,0))))+c)])  # 바닥
    fy=np.array([P3(t,-.42) for t in np.linspace(rad(-89),rad(89),200)]); fl=np.interp(np.arange(W),fy[:,0],fy[:,1]); m=smooth(-1,2,yy-fl[None])[...,None]; n1=norm(fbm(W,H,.02,.005,5,.6,seed=4)); floor=np.array((86,64,46),np.float32)*(.72+.5*n1)[...,None]; base=base*(1-m)+floor*m
    for t in np.linspace(-1.35,1.35,17): x0=cx+t*230; LN([(cx+t*360,cy+212-26*math.cos(t),.5),(cx+t*1150,H+20,1)],3.2,.75)
    for j in range(4): LN([(-10,560+j*48,.6),(cx,540+j*52,.8),(W+10,560+j*48,.6)],1.8,.35)
    P_=paper(W,H,3); a=np.clip(k.alpha(1.9),0,1)[...,None]; im=base*(.86+.24*P_)[...,None]; im=im*(1-a)+np.array((17,13,10),np.float32)*a
    # 등잔 빛
    L_=np.clip(1-np.hypot((xx-cx)/640,(yy-330)/400),0,1); lt=(.34+1.62*L_**1.05)[...,None]; im=im*lt*np.array((1.08,.96,.80),np.float32)+np.array((255,196,120),np.float32)*(L_[...,None]**2.6)*.20
    for x,y,s in ((250,250,1.),(1230,250,1.),(470,206,.7),(1010,206,.7)): g=np.clip(1-np.hypot(xx-x,yy-y)/(170*s),0,1)[...,None]; im=im+(np.array((255,190,110),np.float32)-im)*g**2*.55; q=np.clip(1-np.hypot((xx-x)/(20*s),(yy-y)/(28*s)),0,1)[...,None]; im=im*(1-smooth(0,.3,q))+np.array((255,226,170),np.float32)*smooth(0,.3,q)
    k2=Ink(W,H,seed=9)
    for x,y,s in ((250,250,1.),(1230,250,1.),(470,206,.7),(1010,206,.7)): k2.stroke([(x-16*s,y-30*s,.8),(x+16*s,y-30*s,.8)],R=3.4*s,**O); k2.stroke([(x-16*s,y+30*s,.8),(x+16*s,y+30*s,.8)],R=3.4*s,**O); [k2.stroke([(x+o*s,y-28*s,.7),(x+o*1.35*s,y,.7),(x+o*s,y+28*s,.7)],R=1.7*s,**O) for o in (-15,0,15)]; k2.stroke([(x,y-32*s,.7),(x+1,-10,.6)],R=1.7*s,**O)
    a=np.clip(k2.alpha(2.2),0,1)[...,None]; im=im*(1-a)+np.array((20,15,11),np.float32)*a; im=Image.fromarray(im.clip(0,255).astype(np.uint8)); im.save(OUT+'library.webp',quality=70,method=6); im.save(ROOT+'/art/g3ui/out/library.png'); print('lib',os.path.getsize(OUT+'library.webp')//1024)
if 'books' in what:
    CW,CH=230,300; sh=Image.new('RGBA',(CW*7,CH),(0,0,0,0)); C=[(54,66,88),(146,112,66),(150,58,40),(84,120,142),(158,126,52),(84,116,92),(28,23,21)]
    for i,col in enumerate(C):
        r=np.random.default_rng(i); k=Ink(CW,CH,seed=80+i); im=Image.new('RGB',(CW,CH),(0,0,0)); al=Image.new('L',(CW,CH),0); d=ImageDraw.Draw(im); da=ImageDraw.Draw(al); x0,y0,x1,y1=22,16,196,272
        pg=[(x0-7,y0+12),(x0,y0),(x1,y0),(x1,y1),(x1-7,y1+12),(x0-7,y1+12)]; da.polygon(pg,fill=255); d.polygon(pg,fill=(206,194,164)); d.rectangle((x0,y0,x1,y1),fill=col); b=np.asarray(im,np.float32); a=np.asarray(al,np.float32)/255; yy,xx=np.mgrid[0:CH,0:CW].astype(np.float32); n1=norm(fbm(CW,CH,.018,None,5,.6,seed=i+3)); P_=paper(CW,CH,2); cov=((xx>x0)&(xx<x1)&(yy>y0)&(yy<y1)).astype(np.float32)
        lat=np.maximum(np.abs(np.sin((xx+yy)*.095)),np.abs(np.sin((xx-yy)*.095))); fl=np.abs(np.sin((xx+yy)*.095)*np.sin((xx-yy)*.095)); pat=(smooth(.965,1,lat)*.16-smooth(.72,.95,fl)*.12)*cov; b=b*(.80+.30*n1+.12*P_+pat)[...,None]; edge=np.clip(np.minimum.reduce([xx-x0,x1-xx,yy-y0,y1-yy])/22,0,1); b=b*(1-cov*(1-edge)*.34)[...,None]
        S=lambda p,R,am=1,kk=k,**o:kk.stroke([(q[0],q[1],q[2] if len(q)>2 else .8) for q in p],R=R,amt=am,**{**dict(ink=1.1,dry=.3,grain=.6,streak=.8),**o})
        S([(x0,y0),(x1,y0)],3); S([(x1,y0),(x1,y1)],3.4); S([(x0,y0),(x0,y1)],3); S([(x0,y1),(x1,y1)],3.4); S([(x0-7,y0+12),(x0-7,y1+12)],2); S([(x0-7,y1+12),(x1-7,y1+12)],2); [S([(x0-5,y1+3+j*3),(x1-3,y1+3+j*3)],.8,.6) for j in range(3)]; S([(x1,y1),(x1-7,y1+12)],2); S([(x0,y0),(x0-7,y0+12)],2); S([(x0,y1),(x0-7,y1+12)],2)
        an=k.alpha(2.2)[...,None]; b=b*(1-an)+np.array((18,14,11),np.float32)*an; a=np.maximum(a,an[...,0]); t=Ink(CW,CH,seed=90+i); sx=x1-26; TC=(178,44,30) if i==6 else (232,224,204); S([(sx,y0+2),(sx,y1-2)],1.7,1,t); [S([(sx,y),(x1+1,y)],1.9,1,t) for y in np.linspace(y0+20,y1-20,5)]; at=t.alpha(2.6)[...,None]; b=b*(1-at)+np.array(TC,np.float32)*at
        q=Image.new('L',(CW,CH),0); ImageDraw.Draw(q).rectangle((x0+16,y0+16,x0+72,y0+166),fill=255); m=blur(np.asarray(q,np.float32)/255,.8)[...,None]; b=b*(1-m)+np.array((236,226,202),np.float32)*(.9+.12*P_)[...,None]*m; t=Ink(CW,CH,seed=95+i); [S(p,1.5,1,t) for p in ([(x0+20,y0+20),(x0+68,y0+20)],[(x0+68,y0+20),(x0+68,y0+162)],[(x0+68,y0+162),(x0+20,y0+162)],[(x0+20,y0+162),(x0+20,y0+20)])]; at=t.alpha(2.2)[...,None]; tc=(150,34,24) if i==6 else (30,24,20); b=b*(1-at)+np.array(tc,np.float32)*at
        sh.paste(Image.fromarray(np.dstack([b,a*255]).clip(0,255).astype(np.uint8),'RGBA'),(i*CW,0))
    sh.save(OUT+'books.webp',quality=84,method=6); g=Image.new('RGBA',sh.size,(60,48,38,255)); g.alpha_composite(sh); g.convert('RGB').save(ROOT+'/art/g3ui/out/books.png'); print('books',os.path.getsize(OUT+'books.webp')//1024)
