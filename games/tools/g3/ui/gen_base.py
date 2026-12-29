"""화면 바탕 그림: 한지, 붓자국 막대, 테두리, 육각, 도장, 먹 방울.  /opt/art/bin/python -I gen_base.py [이름…]"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from ink import *
OUT=os.path.join(ROOT,'g3/assets/ui'); os.makedirs(OUT,exist_ok=True)
def tile_noise(n,fr,oct=4,seed=1,gain=.55):
    """이음매 없는 잡음: 주파수 공간에서 만든다"""
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.normal(size=(n,n))); ky=np.fft.fftfreq(n)[:,None]*n; kx=np.fft.rfftfreq(n)[None]*n; k=np.hypot(kx,ky); amp=np.zeros_like(k)
    for o in range(oct): c=fr*2**o; amp+=gain**o*np.exp(-((k-c)/(c*.45+.6))**2)
    a=np.fft.irfft2(f*amp,s=(n,n)); a=(a-a.mean())/a.std(); return a.astype(np.float32)
def fibres(n,count,seed,lmin=20,lmax=120,wmax=2):
    r=np.random.default_rng(seed); S=2; im=Image.new('L',(n*S,n*S),0); d=ImageDraw.Draw(im)
    for i in range(count):
        x,y=r.random()*n,r.random()*n; a=r.random()*6.283; l=lmin+(lmax-lmin)*r.random()**2.4; b=r.normal(0,.5); q=[]
        for j in range(14): q.append((x,y)); x+=math.cos(a)*l/13; y+=math.sin(a)*l/13; a+=b/8+r.normal(0,.13)
        v=int(40+215*r.random()**2)
        for ox in (-n,0,n):
            for oy in (-n,0,n):
                if any(-9<px+ox<n+9 and -9<py+oy<n+9 for px,py in q): d.line([((px+ox)*S,(py+oy)*S) for px,py in q],fill=v,width=int(1+r.integers(0,wmax+1)))
    return np.asarray(im.resize((n,n),Image.LANCZOS),np.float32)/255
def paper_rgb(n,seed=1,base=(240,231,212),dark=False):
    lo=tile_noise(n,3,4,seed); mid=tile_noise(n,28,3,seed+1); hi=tile_noise(n,150,2,seed+2); f1=fibres(n,int(n*n/520),seed+3); f2=fibres(n,int(n*n/5200),seed+4,40,200,1)
    v=.55*lo+.35*mid+.75*hi; b=np.array(base,np.float32)
    if dark: img=b[None,None]+v[...,None]*np.array([2.2,2.1,2.0])+(f1*9)[...,None]+(f2*13)[...,None]*np.array([1,.95,.86])
    else: img=b[None,None]+v[...,None]*np.array([2.0,2.2,2.9])+(f1*5.5)[...,None]*np.array([1,1,1.05])-(f2*17)[...,None]*np.array([.75,.95,1.25])
    return img.clip(0,255).astype(np.uint8)
def paper_tile():
    Image.fromarray(paper_rgb(640,3)).save(OUT+'/paper.webp',quality=84,method=6); Image.fromarray(paper_rgb(512,8,(27,25,23),True)).save(OUT+'/paper_dk.webp',quality=82,method=6)
def bars():
    # 긴 붓자국들. 글자 뒤에 까는 띠
    k=Ink(1000,150,seed=2); k.stroke([(34,78,.3),(60,66,.95),(140,72,1.0),(500,74,.92),(860,70,.9),(950,74,.62),(975,80,.1)],R=52,ink=1.0,dry=.42,grain=.6,streak=.8,nb=900); k.save(OUT+'/bar_a.webp',k=4,size=(800,120))
    k=Ink(1000,130,seed=5); k.stroke([(30,66,.3),(52,60,.95),(300,62,.86),(700,60,.86),(930,58,.7),(975,60,.1)],R=46,ink=.96,dry=.62,grain=.7,streak=1.3,side=.3,nb=800); k.save(OUT+'/bar_b.webp',k=4,size=(800,104))
    k=Ink(1000,130,seed=7); k.stroke([(970,70,.3),(948,62,.95),(700,62,.86),(300,60,.86),(70,62,.7),(25,60,.1)],R=46,ink=1.0,dry=.6,grain=.7,streak=1.2,side=-.3,nb=800); k.save(OUT+'/bar_r.webp',k=4,size=(800,104))
    # 두툼한 덩어리 (단추 바탕)
    for i,(sd,st) in enumerate(((12,.5),(13,.7),(17,.6))):
        k=Ink(620,200,seed=sd); O=dict(ink=1.15,dry=.28,grain=.55,streak=st,nb=900); k.stroke([(34,66,.4),(62,58,1),(300,60,.98),(560,56,.95),(592,62,.4)],R=48,**O); k.stroke([(590,136,.4),(560,142,1),(320,138,.98),(60,142,.95),(30,136,.4)],R=48,**O); k.stroke([(40,100,.6),(300,100,.95),(584,100,.6)],R=46,**O); k.save(f'{OUT}/btn_{"abc"[i]}.webp',k=4,size=(465,150))
    # 체력 막대 모양
    k=Ink(900,90,seed=21); k.stroke([(20,46,.7),(40,44,1.0),(450,45,.96),(860,44,.98),(884,46,.72)],R=33,ink=1.4,dry=.1,grain=.45,streak=.3,nb=800); k.save(OUT+'/hp.webp',k=5,size=(720,72))
    # 가는 줄
    for i,sd in enumerate((31,33,37)):
        k=Ink(1100,40,seed=sd); y=20; k.stroke([(12,y,.3),(24,y-1,.9),(200,y+1,.55),(600,y-1.5,.5),(980,y+1,.42),(1086,y,.05)],R=6.5,ink=1.0,dry=.13,grain=.6,streak=.8,hair=1.1,nb=70); k.save(f'{OUT}/line_{"abc"[i]}.webp',k=4)
    k=Ink(60,900,seed=41); k.stroke([(30,14,.4),(28,34,1.0),(31,300,.6),(29,640,.5),(30,880,.06)],R=8,ink=1.0,dry=.16,grain=.6,streak=.9,hair=1.1,nb=80); k.save(OUT+'/line_v.webp',k=4)
    # 세로 글씨 뒤에 까는 붓자국
    k=Ink(220,760,seed=44); k.stroke([(104,34,.35),(112,62,1.0),(110,220,.9),(112,480,.88),(106,660,.74),(104,736,.12)],R=74,ink=1.0,dry=.42,grain=.6,streak=1.0,side=.2,nb=900); k.save(OUT+'/bar_v.webp',k=4,size=(165,570))
    # 큰 비백 (장면 넘김, 기술 이름 뒤)
    k=Ink(1700,430,seed=52); k.stroke([(60,250,.3),(120,205,1.0),(260,215,1.06),(760,232,.94),(1250,196,.92),(1560,150,.74),(1668,120,.08)],R=165,ink=.98,dry=.72,grain=.62,streak=1.35,side=.32,nb=1500,hair=2.4); k.spatter(1480,170,-.2,60,.45,(20,230),(1,9)); k.spatter(150,250,2.6,24,.7,(60,150),(1,8)); k.save(OUT+'/sweep.webp',k=4,size=(1360,344))
def hexes():
    S=300; c=150; R=118; P6=[(c+R*math.sin(a),c-R*math.cos(a)) for a in [i*math.pi/3 for i in range(6)]]
    # 채운 육각 (가면으로 쓴다)
    yy,xx=np.mgrid[0:S,0:S].astype(np.float32); d=np.full((S,S),-1e9,np.float32)
    for i in range(6): a=(i+.5)*math.pi/3; d=np.maximum(d,(xx-c)*math.sin(a)-(yy-c)*math.cos(a)-R*math.cos(math.pi/6))
    n=(fbm(S,S,.05,None,3,seed=5)-.5)*5; m=np.clip(.5-(d+n),0,1); a=(m*255).astype(np.uint8); im=np.dstack([np.full((S,S,3),255,np.uint8),a]); Image.fromarray(im,'RGBA').crop((25,20,275,280)).save(OUT+'/hex.webp',quality=85,method=6)
    # 붓으로 두른 육각 테
    for name,sd,Rk,ink,st in (('hexring',61,9.5,1.1,.7),('hexring2',63,14,1.0,1.1)):
        k=Ink(S,S,seed=sd); q=P6+[P6[0]]; r=np.random.default_rng(sd)
        for i in range(6):
            (x0,y0),(x1,y1)=q[i],q[i+1]; dx,dy=(x1-x0)*.05,(y1-y0)*.05; j=lambda:r.normal(0,1.2); k.stroke([(x0-dx+j(),y0-dy+j(),.45),(x0+dx,y0+dy,1.0),((x0+x1)/2+j(),(y0+y1)/2+j(),.72),(x1-dx,y1-dy,.8),(x1+dx+j(),y1+dy+j(),.2)],R=Rk,ink=ink,dry=.18,grain=.55,streak=st)
        k.save(f'{OUT}/{name}.webp',k=4,crop=(5,5,295,295))
    # 큰 원(먹 고리)
    k=Ink(520,520,seed=71); q=[(260+200*math.cos(a),260+200*math.sin(a),p) for a,p in [(-2.0+i*.33,(.3,.95,1.05,.95,.8,.72,.7,.74,.8,.84,.8,.7,.6,.5,.42,.36,.3,.24,.12,.05)[i]) for i in range(20)]]; k.stroke(q,R=34,ink=1.0,dry=.26,grain=.6,streak=1.2,side=.4); k.spatter(q[2][0],q[2][1],2.6,16,.7,(20,70),(1,5)); k.save(OUT+'/ring.webp',k=4)
def seal_and_blots():
    # 도장 바탕(가장자리가 닳은 네모)
    S=260; yy,xx=np.mgrid[0:S,0:S].astype(np.float32); n=(fbm(S,S,.03,None,4,seed=9)-.5)*16+(fbm(S,S,.12,None,3,seed=10)-.5)*8; d=np.maximum(np.abs(xx-130),np.abs(yy-130)); rc=np.hypot(np.maximum(np.abs(xx-130)-92,0),np.maximum(np.abs(yy-130)-92,0))-20; m=np.clip(.5-(rc+n*.45),0,1); H=paper(S,S,2); w=norm(fbm(S,S,.035,None,4,seed=12)); worn=smooth(.0,.30,H*.75+w*.75-.12); a=m*(.35+.65*worn); im=np.dstack([np.full((S,S,3),255,np.uint8),(a*255).astype(np.uint8)]); Image.fromarray(im,'RGBA').save(OUT+'/seal.webp',quality=85,method=6)
    for i in range(6):
        k=Ink(420,420,seed=80+i); r=[52,38,60,30,70,44][i]; k.blot(210,210,r,i,.15*i%.5,1,.75); q=k.r; 
        for j in range(3+i%3): a=q.random()*6.283; k.blot(210+math.cos(a)*r*.8,210+math.sin(a)*r*.8,r*(.35+.4*q.random()),a,.3,1,.7)
        for j in range(5+i): a=q.random()*6.283; l=r*(1.3+1.4*q.random()); k.stroke([(210+math.cos(a)*r*.6,210+math.sin(a)*r*.6,.9),(210+math.cos(a+.05)*l*.8,210+math.sin(a+.05)*l*.8,.4),(210+math.cos(a+.08)*l,210+math.sin(a+.08)*l,.5)],R=r*.13+2,dry=.1,ink=1.2,streak=.2)
        k.spatter(210,210,0,46,3.2,(r*1.0,r*3.0),(1,9)); k.bleed(.5,8); k.save(f'{OUT}/blot_{i}.webp',k=4,size=(280,280))
def frames():
    # 붓으로 두른 네모 테두리(9칸으로 늘려 쓴다)
    for name,sd,R in (('frame',91,5.2),('frame2',95,9)):
        S=480; m=26; k=Ink(S,S,seed=sd); O=dict(ink=1.1,dry=.06,grain=.55,streak=.7,hair=1.2); o=9
        k.stroke([(m-o,m+1,.4),(m+8,m-1,1),(S*.5,m+1.5,.7),(S-m-4,m-1,.8),(S-m+o+4,m+2,.12)],R=R,**O); k.stroke([(S-m+1,m-o,.4),(S-m-1,m+8,1),(S-m+1,S*.5,.7),(S-m-1,S-m-6,.8),(S-m+2,S-m+o+4,.12)],R=R,**O)
        k.stroke([(m,m-o,.4),(m+1,m+8,1),(m-1.5,S*.5,.7),(m+1,S-m-6,.85),(m-1,S-m+o,.2)],R=R,**O); k.stroke([(m-o-2,S-m,.4),(m+8,S-m+1,1),(S*.5,S-m-1.5,.7),(S-m-6,S-m+1,.8),(S-m+o+2,S-m-1,.15)],R=R,**O); k.save(f'{OUT}/{name}.webp',k=4)
    # 한지 한 장: 가장자리가 보풀보풀하다. 그림자를 함께 넣는다 (9칸)
    for name,base,sd in (('sheet',(243,234,215),4),('sheet_dk',(33,30,28),9)):
        S=600; m=40; pr=paper_rgb(640,sd,base,name=='sheet_dk')[:S,:S].astype(np.float32); yy,xx=np.mgrid[0:S,0:S].astype(np.float32); d=np.minimum(np.minimum(xx-m,S-m-xx),np.minimum(yy-m,S-m-yy)); n=(fbm(S,S,.02,None,3,seed=sd)-.5)*7+(fbm(S,S,.16,None,3,seed=sd+1)-.5)*9; f=fibres(640,1500,sd+2,14,46,1)[:S,:S]; a=np.clip(.5+(d+n)*.55,0,1); hair=(f>.35)*np.clip(1+(d+n+5)/5,0,1)*.75; a=np.maximum(a,hair*(d>-9)); rim=np.exp(-np.clip(d+n,0,99)/5.0)
        if name=='sheet': pr=pr*(1-.10*rim[...,None]*np.array([.7,1,1.5]))+ (6*np.exp(-np.abs(d+n-1.5)))[...,None]
        else: pr=pr+(rim*20)[...,None]*np.array([1,.94,.84])
        sh=blur(np.roll(a,(7,0),(0,1)),9)*.42; oa=a+(1-a)*sh; rgb=(pr*a[...,None]+np.array([12,9,6],np.float32)*((1-a)*sh)[...,None])/np.maximum(oa,1e-3)[...,None]; Image.fromarray(np.dstack([rgb,oa*255]).clip(0,255).astype(np.uint8),'RGBA').save(f'{OUT}/{name}.webp',quality=86,method=6)
def panels():
    # 아래쪽 대화 바탕: 넓은 붓으로 여러 번 그은 먹빛. 위쪽 가장자리가 붓자국
    k=Ink(1600,460,seed=101); O=dict(ink=1.05,dry=.16,grain=.6,streak=.9,nb=1300,hair=2.4)
    k.stroke([(-60,150,.8),(40,140,1),(500,148,.96),(1100,132,.98),(1500,146,.9),(1590,140,.3)],R=92,**{**O,'dry':.34,'streak':1.25}); k.stroke([(1680,250,1),(900,246,1),(-80,252,1)],R=110,**O); k.stroke([(-60,350,1),(800,356,1),(1680,350,1)],R=110,**O); k.stroke([(1680,440,1),(800,436,1),(-60,440,1)],R=90,**O); k.D[230:]=np.maximum(k.D[230:],.95*smooth(230,300,np.arange(230,460))[:,None]); k.save(OUT+'/pane_b.webp',k=3.2,size=(1280,368))
    # 옆쪽 판: 세로로 그은 먹빛. 오른쪽 가장자리가 붓자국
    k=Ink(760,900,seed=107); O=dict(ink=1.05,dry=.12,grain=.6,streak=.8,nb=1300,hair=2.4)
    k.stroke([(100,-60,1),(110,450,1),(100,960,1)],R=120,**O); k.stroke([(280,960,1),(290,450,1),(280,-60,1)],R=120,**O); k.stroke([(450,-60,1),(456,450,1),(446,960,1)],R=110,**O); k.stroke([(590,-70,.9),(596,300,1),(584,700,.95),(590,980,.9)],R=100,**{**O,'dry':.16,'streak':1.3}); k.D[:,:420]=np.maximum(k.D[:,:420],.95*smooth(420,330,np.arange(420))[None]); k.save(OUT+'/pane_l.webp',k=3.2,size=(608,720))
    # 부드러운 담묵 얼룩 (전장 위 글자 뒤)
    for i in range(3):
        w,h=[(700,300),(460,460),(900,220)][i]; k=Ink(w,h,seed=111+i); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); m=1-smooth(.42,1.0,np.hypot((xx-w/2)/(w*.5),(yy-h/2)/(h*.5))); k.wash(m,.95,8,.3,.2,46); k.save(f'{OUT}/wash_{i}.webp',k=1.5,size=(w//2,h//2),q=70)
JOBS=dict(paper=paper_tile,bars=bars,hexes=hexes,seal=seal_and_blots,frames=frames,panels=panels)
if __name__=='__main__':
    for n in (sys.argv[1:] or JOBS): JOBS[n](); print(n,'ok')
