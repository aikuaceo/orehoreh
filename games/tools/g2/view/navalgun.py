# 3인치 50구경 함포(단장, 열린 포가)를 조준수 자리에서 본 모습. 원점 = 조준수의 눈. 단위 미터(+Y 앞, +X 오른쪽, +Z 위)
from kit import *
CX,CZ=.250,-.330        # 포신 축
WY,WZ=.640,-.262        # 손바퀴 축
WR=.118                 # 손잡이가 도는 반지름
GRIP=(.046,.648,-.305)  # 방아쇠 손잡이(M1919 좌표의 원점이 놓이는 곳)
def bolts(name,n,r,at,ax,s=.010,h=.008,mat='grey',dens=.5,node='body',a0=0.,seg=6):
    u,v,a=basis(ax); 
    for i in range(n): t=a0+2*math.pi*i/n; p=np.array(at)+(u*math.cos(t)+v*math.sin(t))*r; lathe('%s%d'%(name,i),[(0,s),(h*.75,s),(h,s*.75)],seg,tuple(p),ax,mat=mat,dens=dens,node=node,cap0=False)
def build(variant='-'):
    reset(); Lb=lambda n,p,seg=40,mat='grey',d=.5,node='tube',at=(CX,0,CZ),ax=(0,1,0),**k: lathe(n,p,seg,at,ax,mat=mat,dens=d,node=node,**{**dict(cap0=False,cap1=False,smooth=35),**k})
    # ---- 뒤로 밀리는 덩어리(node tube): 포신, 폐쇄기, 밀대 ----
    Lb('barrel',[(1.86,.098),(2.10,.096),(2.45,.086),(2.47,.080),(3.40,.066),(4.30,.058),(4.42,.057),(4.45,.062),(4.60,.066),(4.625,.064),(4.632,.058)],36,'grey',.42); Lb('muzzle',[(4.632,.058),(4.636,.052),(4.634,.040),(4.60,.0385),(4.30,.038)],28,'bright',.5)
    S=[superell(w,CZ+h,CZ-h2,32,4.5,4.5,cx=CX,y=y) for y,w,h,h2 in [(.560,.118,.120,.135),(.572,.134,.137,.152),(.60,.139,.142,.158),(.955,.139,.142,.158),(.985,.132,.135,.150),(1.00,.112,.115,.120)]]; loft('housing',S,'grey',.95,38,node='tube')
    # 뒤쪽 여닫이(위에서 아래로 내려가는 쐐기)와 약실 테
    Lb('breechring',[(.545,.050),(.549,.074),(.556,.080),(.566,.080)],28,'bright',.9); Lb('bore',[(.5592,.0),(.5592,.0505)],28,'black',.7,cap0=False,smooth=20); Lb('block',[(.5562,.0),(.5562,.0062),(.5548,.0070),(.5548,.0140),(.5560,.0150),(.5560,.0488),(.5572,.0498)],32,'bright',.9,node='block',cap0=False,cap1=False); box('blockbar',(.072,.004,.014),(CX,.5555,CZ-.030),.0015,1,mat='bright',dens=1.0,node='block')
    box('blockslotL',(.012,.10,.31),(CX-.140,.615,CZ-.01),.003,1,mat='grey',dens=.9,node='tube'); 
    lathe('opshaft',[(-.03,.016),(-.026,.020),(.030,.020),(.034,.014)],16,(CX-.150,.690,CZ+.075),(-1,0,0),mat='bright',dens=1.1,node='tube',cap0=False); tube('oplever',[(CX-.176,.690,CZ+.075),(CX-.180,.66,CZ+.045),(CX-.184,.60,CZ-.02),(CX-.186,.565,CZ-.065)],[.013,.011,.0105,.012],10,'bright',1.1,'tube'); lathe('opknob',[(-.022,.010),(-.018,.017),(.018,.017),(.022,.010)],14,(CX-.188,.556,CZ-.080),(-1,0,0),mat='wood2',dens=1.2,node='tube')
    for y in(.63,.92): 
        for z in(-.125,.108): lathe('hb%d%d'%(y*100,z*1000),[(0,.0125),(.008,.0125),(.011,.009)],6,(CX-.1385,y,CZ+z),(-1,0,0),mat='grey',dens=1.0,node='tube',cap0=False)
    lathe('rod',[(.985,.021),(1.24,.021)],16,(CX,0,CZ+.205),mat='steelw',dens=.8,node='tube',cap0=False,cap1=False); S=[superell(w,CZ+zt,CZ+zb,20,3,3,cx=CX,y=y) for y,w,zt,zb in [(.76,.034,.215,.12),(.775,.045,.238,.12),(.95,.045,.238,.12),(.985,.036,.226,.13)]]; loft('rodlug',S,'grey',.8,38,node='tube'); Lb('rodnut',[(.985,.020),(.986,.034),(1.012,.034),(1.016,.022)],6,'bright',.9,at=(CX,0,CZ+.205),smooth=20)
    # ---- 미끄럼틀(움직이지 않음) ----
    F=lambda *a,**k: Lb(*a,**{**dict(node='body'),**k})
    F('slide',[(1.055,.108),(1.060,.150),(1.066,.156),(1.128,.156),(1.136,.150),(1.140,.139),(1.50,.139),(1.505,.146),(1.545,.146),(1.550,.139),(1.80,.137),(1.806,.150),(1.812,.153),(1.862,.153),(1.868,.147),(1.870,.104)],44,'grey',.80); bolts('sb',12,.134,(CX,1.060,CZ),(0,-1,0),.0085,.008,'grey',.9)
    F('recoil',[(1.075,.030),(1.077,.060),(1.082,.064),(1.135,.064),(1.140,.056),(1.72,.056),(1.725,.066),(1.78,.066),(1.785,.050),(1.84,.046),(1.845,.02)],28,'grey',.85,at=(CX,0,CZ+.205)); bolts('rb',6,.048,(CX,1.078,CZ+.205),(0,-1,0),.0065,.006,'bright',1.0)
    for y in(1.17,1.62): box('saddle%d'%(y*100),(.105,.070,.10),(CX,y,CZ+.155),.008,2,mat='grey',dens=.8)
    for y in(1.30,1.70): lathe('grease%d'%(y*100),[(0,.007),(.006,.007),(.008,.0045),(.016,.0045),(.018,.006),(.023,.006),(.026,.003)],8,(CX-.098,y,CZ+.098),(-.7,0,.7),mat='brass',dens=1.3)
    # 포이(왼쪽)와 포가 옆판
    lathe('trunnion',[(-.02,.090),(.0,.094),(.030,.094),(.036,.088),(.038,.060),(.030,.056),(.030,.0)],32,(CX-.176,1.33,CZ),(-1,0,0),mat='grey',dens=.95,cap0=False,cap1=False); bolts('tb',8,.074,(CX-.212,1.33,CZ),(-1,0,0),.0075,.007,'bright',1.0)
    pl=[(y,z) for y,z in [(1.215,CZ+.02),(1.225,CZ+.075),(1.27,CZ+.115),(1.33,CZ+.128),(1.39,CZ+.115),(1.435,CZ+.075),(1.445,CZ+.02),(1.60,-.86),(1.62,-1.12),(.98,-1.12),(1.02,-.86)]]; extrude('cheek',pl[::-1],.050,'yz',CX-.178,.006,2,mat='grey',dens=.62)
    cap=[(y,z) for y,z in [(1.205,CZ-.005),(1.212,CZ+.082),(1.262,CZ+.128),(1.33,CZ+.142),(1.398,CZ+.128),(1.448,CZ+.082),(1.455,CZ-.005),(1.425,CZ-.005),(1.42,CZ+.06),(1.38,CZ+.10),(1.33,CZ+.11),(1.28,CZ+.10),(1.24,CZ+.06),(1.235,CZ-.005)]]; extrude('trcap',cap[::-1],.068,'yz',CX-.180,.005,2,mat='grey',dens=.8)
    for y in(1.205,1.455): lathe('capbolt%d'%(y*1000),[(-.03,.012),(.0,.012),(.002,.018),(.020,.018),(.024,.013)],6,(CX-.180,y,CZ+.002),(0,0,1),mat='bright',dens=.9,cap0=False,smooth=20)
    # 올림 부채꼴 톱니
    R0,R1=.40,.445; P=[]; n=38; A0,A1=math.radians(-128),math.radians(-38)
    for i in range(n): t=A0+(A1-A0)*i/n; d=(A1-A0)/n; P+=[(1.33+math.cos(t)*R1,CZ+math.sin(t)*R1),(1.33+math.cos(t+d*.42)*R1,CZ+math.sin(t+d*.42)*R1),(1.33+math.cos(t+d*.55)*(R1-.014),CZ+math.sin(t+d*.55)*(R1-.014)),(1.33+math.cos(t+d*.88)*(R1-.014),CZ+math.sin(t+d*.88)*(R1-.014))]
    P+=[(1.33+math.cos(t)*R0,CZ+math.sin(t)*R0) for t in np.linspace(A1,A0,14)]; extrude('arc',P,.034,'yz',CX-.105,0,1,mat='bright',dens=.8)
    for t in(-118,-83,-48): a=math.radians(t); tube('arcarm%d'%-t,[(CX-.105,1.33+math.cos(a)*.13,CZ+math.sin(a)*.13),(CX-.105,1.33+math.cos(a)*.41,CZ+math.sin(a)*.41)],[.026,.018],8,'grey',.5)
    # ---- 올림 손바퀴 상자와 두 손잡이(node wheel: X 축으로 돈다) ----
    S=[superell(w,WZ+zt,WZ-zb,24,3.6,3.6,cx=0,y=y) for y,w,zt,zb in [(WY-.058,.040,.040,.050),(WY-.050,.050,.052,.062),(WY+.055,.054,.056,.070),(WY+.120,.050,.050,.090),(WY+.130,.040,.040,.080)]]; loft('gearbox',S,'grey',1.5,38)
    ex=[(WY-.030,WZ-.055),(WY+.120,WZ-.050),(WY+.44,-.46),(1.10,-.60),(1.10,-.70),(WY+.30,-.56),(WY+.02,WZ-.20)]; extrude('bracket',ex,.040,'yz',.004,.006,2,mat='grey',dens=.7); tube('gshaft',[(.0,WY+.125,WZ-.02),(.012,.90,WZ-.10),(CX-.13,1.05,-.44)],.0125,10,'steelw',.8)
    for sx in(-1,1): lathe('gcap%d'%sx,[(0,.036),(.010,.036),(.013,.031),(.030,.027),(.032,.018)],24,(sx*.049,WY,WZ),(sx,0,0),mat='grey',dens=1.5,cap0=False)
    bolts('gb',4,.052,(0,WY-.0585,WZ-.005),(0,-1,0),.0045,.004,'bright',1.6,a0=math.pi/4)
    lathe('dial',[(0,.0245),(.004,.0255),(.006,.0245),(.0065,.0215),(.0045,.0205),(.0045,.0)],30,(0,WY-.0565,WZ+.004),(0,-1,0),mat='brass',dens=2.0,cap0=False,cap1=False); box('needle',(.0016,.0012,.018),(.003,WY-.0625,WZ+.010),0,0,mat='black',dens=2.0,rot=(0,20,0))
    cr=lambda sx,ph: (np.array([sx*.088,WY,WZ]),np.array([0,math.cos(ph),math.sin(ph)]))
    for sx,ph in((-1,math.radians(118)),(1,math.radians(118-180))):
        c,d=cr(sx,ph); e=c+d*WR; q=lambda t,w: [tuple(c+d*t+np.array([0,-d[2],d[1]])*w*s_+np.array([sx*x,0,0])) for s_,x in((-1,-.007),(1,-.007),(1,.007),(-1,.007))]
        loft('crank%d'%sx,[np.array(q(t,w)) for t,w in((-.030,.010),(-.026,.018),(.0,.024),(.030,.016),(WR-.03,.013),(WR,.017),(WR+.014,.012),(WR+.018,.006))],'bright',1.5,45,node='wheel'); lathe('hub%d'%sx,[(-.018,.020),(.010,.020),(.013,.016),(.020,.012),(.022,.0)],18,tuple(c),(sx,0,0),mat='bright',dens=1.5,node='wheel',cap0=False,cap1=False)
        if sx>0: lathe('cweight',[(-.010,.026),(-.006,.030),(.012,.030),(.016,.026)],20,tuple(e),(1,0,0),mat='grey',dens=1.3,node='wheel',cap0=True,cap1=True); continue
        lathe('hpin%d'%sx,[(.0,.012),(.010,.012),(.012,.0095),(.150,.0095),(.154,.014),(.160,.014),(.163,.009)],14,tuple(e+np.array([sx*.004,0,0])),(sx,0,0),mat='bright',dens=1.2,node='wheel',cap0=False); lathe('handle%d'%sx,[(.013,.0135),(.016,.0165),(.040,.0178),(.080,.0192),(.120,.0178),(.146,.0160),(.150,.0125)],20,tuple(e+np.array([sx*.004,0,0])),(sx,0,0),mat='wood2',dens=1.5,node='wheel',cap0=False,cap1=False)
    # ---- 방아쇠 손잡이(M1919 의 손잡이와 같은 모양이라 손 자세를 그대로 옮겨 쓴다) ----
    ox,oy,oz=GRIP; U=.0254; S=[]
    for t in np.linspace(0,1,10):
        c=np.array([0,-1.12-1.12*t,-1.55-3.15*t])*U; w=(.50+.05*math.sin(t*3))*U; d=(.66+.09*math.sin(t*2.8))*U; q=superell(w,d,-d,22,2.5,2.5); cs,sn=math.cos(.36),math.sin(.36); S.append(np.array([(ox+p[0],oy+c[1]+p[2]*cs,oz+c[2]-p[2]*sn) for p in q]))
    loft('pgrip',S,'wood2',1.9,55); box('pgcap',(.029,.040,.005),(ox,oy-2.30*U,oz-4.80*U),.0016,2,mat='grey',dens=1.5,rot=(-20,0,0)); box('pgneck',(.034,.062,.046),(ox,oy-.62*U,oz-1.00*U),.004,2,mat='grey',dens=1.6); box('pgarm',(.030,.050,.050),(ox*.55,oy-.35*U+.010,oz+.020),.004,2,mat='grey',dens=1.3)
    lathe('pgscr0',[(0,.0040),(.0014,.0040),(.0020,.003)],12,(ox+.0128,oy-1.62*U,oz-3.0*U),(1,0,0),mat='bright',dens=2,cap0=False,cap1=True); tube('pgguard',[(ox,oy+.10*U,oz-1.55*U),(ox,oy+.62*U,oz-1.95*U),(ox,oy+.70*U,oz-2.6*U),(ox,oy+.25*U,oz-3.05*U),(ox,oy-.95*U,oz-3.02*U)],.0034,8,'bright',1.5,flat=1.7)
    loft('trigger',[np.array([(ox-w*U,oy+(y-.05)*U,oz+z*U),(ox+w*U,oy+(y-.05)*U,oz+z*U),(ox+w*U,oy+(y+.07)*U,oz+z*U),(ox-w*U,oy+(y+.07)*U,oz+z*U)]) for y,z,w in [(-.45,-1.50,.14),(-.60,-1.90,.17),(-.62,-2.25,.18),(-.50,-2.60,.16)]],'bright',1.8,50,node='trigger')
    # ---- 조준 장치: 망원 조준기, 둥근 고리 가늠쇠 ----
    TX,TZ=-.118,-.128; T=lambda n,p,seg=26,mat='grey',d=1.4,**k: lathe(n,p,seg,(TX,0,TZ),(0,1,0),mat=mat,dens=d,**{**dict(cap0=False,cap1=False),**k})
    P=[(.470,.026),(.445,.030),(.436,.036),(.433,.041),(.436,.044),(.444,.0435),(.450,.040)]
    for i in range(4): y=.454+i*.011; P+=[(y,.0395),(y+.002,.0425),(y+.006,.0425),(y+.008,.0395)]
    P+=[(.500,.037),(.505,.033)]; T('eyecup',P,28,'rubber',1.8); T('eyepiece',[(.500,.029),(.502,.0335),(.545,.0335),(.547,.031),(.552,.031),(.554,.0355),(.574,.0355),(.577,.031)],28,'black',1.5); T('teltube',[(.575,.030),(.70,.030),(.705,.034),(.735,.034),(.740,.030),(1.00,.030),(1.005,.036),(1.08,.036),(1.085,.032),(1.080,.029),(1.04,.028)],28,'grey',1.0)
    S=[superell(w,TZ+zt,TZ-zb,22,4,4,cx=TX,y=y) for y,w,zt,zb in [(.782,.032,.032,.032),(.788,.040,.042,.040),(.868,.040,.042,.040),(.874,.032,.032,.032)]]; loft('telbox',S,'grey',1.2,38)
    for ax,at in(((0,0,1),(TX,.828,TZ+.040)),((-1,0,0),(TX-.038,.828,TZ))): lathe('telknob%d'%ax[2],[(0,.012),(.006,.012),(.007,.019),(.010,.021),(.020,.021),(.023,.018),(.0235,.0)],20,at,ax,mat='brass',dens=1.4,cap0=False,cap1=False)
    box('sightbar',(.030,.52,.026),(TX+.016,.86,TZ-.056),.004,2,mat='grey',dens=1.0); 
    for y in(.655,1.03): box('telclamp%d'%(y*100),(.052,.026,.052),(TX+.002,y,TZ-.022),.005,2,mat='grey',dens=1.1)
    tube('sightarm',[(TX+.018,1.02,TZ-.062),(-.05,1.10,-.235),(.03,1.20,-.285),(CX-.20,1.29,CZ+.03)],[.018,.020,.022,.026],10,'grey',.7)
    # 고리 가늠쇠: 눈높이, 앞 0.98m
    RY,RZ=.985,.0; ring=lambda n,r,w: tube(n,[(math.cos(t)*r,RY,RZ+math.sin(t)*r) for t in np.linspace(0,2*math.pi,41)[:-1]],w,5,'black',.8,closed=True)
    ring('ring0',.082,.0019); ring('ring1',.047,.0013); ring('ring2',.0135,.0011)
    for a in range(0,360,90): t=math.radians(a); tube('spoke%d'%a,[(math.cos(t)*r,RY,RZ+math.sin(t)*r) for r in(.0135,.081)],.0011,4,'black',.6)
    tube('ringpost',[(0,RY,-.081),(0,RY,-.150),(-.020,RY+.004,-.178),(TX+.016,RY,TZ-.052)],[.0042,.0050,.0062,.0068],8,'grey',1.0); box('ringfoot',(.044,.034,.022),(TX+.016,RY,TZ-.044),.003,1,mat='grey',dens=1.0)
    # ---- 포탄(한 발 통째로): 놋쇠 약협 + 회색 탄두 ----
    ox=1.2; lathe('shcase',[(0,.0),(.0,.049),(.005,.052),(.011,.052),(.013,.0475),(.030,.0478),(.44,.0445),(.53,.0400),(.585,.0388)],22,(ox,0,0),mat='brass',dens=.45,node='shell',cap0=False,cap1=False); lathe('shproj',[(.580,.0378),(.70,.0378),(.76,.034),(.82,.024),(.848,.014)],20,(ox,0,0),mat='olive',dens=.45,node='shell',cap0=False,cap1=False); lathe('shfuze',[(.846,.0145),(.862,.0135),(.885,.007),(.890,.0)],16,(ox,0,0),mat='brass',dens=.6,node='shell',cap0=False,cap1=False)
    lathe('shband',[(.592,.0378),(.594,.0392),(.606,.0392),(.608,.0378)],20,(ox,0,0),mat='brass',dens=.5,node='shell',cap0=False,cap1=False)
    lens('lensR',(TX,0,TZ),.492,.027,-1,.006); lens('lensF',(TX,0,TZ),1.045,.027,1,.004); return PARTS
APART=('shell',); PIVOTS={'trigger':(GRIP[0],GRIP[1]-.45*.0254,GRIP[2]-1.50*.0254),'shell':(1.2,0,0),'wheel':(0,WY,WZ),'block':(CX,.556,CZ)}; META={'*':{}}; BAKE=dict(bevel=.0014,wide=.22,fine=.016,edge=.0036); MARGIN=.0022
def paint(A,var):
    from paint import painted,steel,scratch_metal,rubber,plain,walnut,sst,cmix,np,fbm,noise
    s=A.bymat('grey'); painted(A,s,(.112,.128,.137),seed=3,chip=.44,rust=.24,gloss=.50,brush=.7,primer=(.046,.038,.030))
    s=A.bymat('bright'); steel(A,s,(.17,.168,.16),.34,worn=(.48,.47,.45),wear=1.0,grain=.8,oil=.9,rust=.18,seed=6,turn=.4,scale=.4); s=A.bymat('steelw'); steel(A,s,(.36,.355,.34),.22,worn=(.55,.54,.52),wear=.5,grain=.5,oil=1.0,rust=.05,seed=7,turn=.7,scale=.4)
    s=A.bymat('brass'); steel(A,s,(.42,.28,.11),.34,worn=(.72,.52,.24),wear=.8,grain=.7,oil=.5,rust=.0,seed=8,turn=.4,scale=.5); painted(A,A.bymat('olive'),(.075,.080,.040),seed=5,chip=.4,rust=.2,gloss=.5)
    s=A.bymat('wood2'); walnut(A,s,np.clip(.6+.3*fbm(A.p,60,3,2),0,1),seed=9); rubber(A,A.bymat('rubber'),3); plain(A,A.bymat('black'),(.012,.013,.014),.48); plain(A,A.bymat('lens'),(.01,.01,.02),.1); scratch_metal(A,A.bymat('grey')|A.bymat('bright'),260,3)
    # 눈금판: 흰 눈금
    s=A.byname('dial'); q=A.p[s]-np.array([0,WY-.0565,WZ+.004]); r=np.hypot(q[:,0],q[:,2]); th=np.arctan2(q[:,0],q[:,2]); f=(th/(2*np.pi)*40)%1; k=np.floor(th/(2*np.pi)*40)%5; face=r<.0205; m=face&(np.abs(f-.5)<.13)&(r>np.where(k==0,.0135,.0165)); c=A.col[s]; c[face]=(.018,.019,.020); c[m]=(.55,.53,.44); A.col[s]=c; R_=A.rough[s]; R_[face]=.42; A.rough[s]=R_; M_=A.metal[s]; M_[face]=0; A.metal[s]=M_
