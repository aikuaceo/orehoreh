# 쌍안경(6x30 군용). 원점 = 두 경통 사이 가운데, +Y = 대물 쪽. 미터
from kit import *
def build(variant='-'):
    reset()
    for s in(-1,1):
        n='R' if s>0 else 'L'; ex,ox=s*.0325,s*.0555; E=lambda nm,p,seg=26,mat='black',d=1.6,at=(ex,0,0),**k: lathe(nm+n,p,seg,at,(0,1,0),mat=mat,dens=d,**{**dict(cap0=False,cap1=False),**k})
        P=[(-.0605,.0125),(-.0640,.0150),(-.0655,.0180),(-.0640,.0198),(-.0600,.0202),(-.0560,.0198),(-.0520,.0178),(-.0505,.0165)]; E('eyecup',P,28,'rubber',1.9)
        P=[(-.0505,.0162),(-.0500,.0180)]
        for i in range(5): y=-.0495+i*.0024; P+=[(y,.0186),(y+.0012,.0186),(y+.0016,.0178),(y+.0022,.0178)]
        P+=[(-.0370,.0186),(-.0362,.0168),(-.0340,.0160),(-.0230,.0160),(-.0220,.0178),(-.0190,.0182),(-.0180,.0182)]; E('ocular',P,28,'olive',1.8)
        S=[superell(w,h,-h,34,2.7,2.7,cx=s*.0445,y=y) for y,w,h in [(-.0200,.0300,.0205),(-.0188,.0318,.0222),(-.0165,.0325,.0230),(-.0125,.0325,.0230)]]; loft('capB'+n,S,'olive',1.5,40,cap1=False)
        S=[superell(w,h,-h,34,2.7,2.7,cx=s*.0445,y=y) for y,w,h in [(-.0125,.0316,.0221),(-.0120,.0322,.0227),(.0010,.0324,.0229),(.0260,.0322,.0227),(.0265,.0316,.0221)]]; loft('body'+n,S,'leather',1.5,45,cap0=False,cap1=False)
        S=[superell(w,h,-h,34,2.7,2.7,cx=s*(.0445+c),y=y) for y,w,h,c in [(.0265,.0325,.0230,0),(.0300,.0325,.0230,0),(.0325,.0315,.0222,.0003),(.0345,.0290,.0210,.002),(.0375,.0235,.0205,.008),(.0400,.0205,.0200,.011)]]; loft('capF'+n,S,'olive',1.5,45,cap0=False,cap1=False)
        O=lambda nm,p,seg=30,mat='olive',d=1.5: E(nm,p,seg,mat,d,at=(ox,0,0)); O('neck',[(.0385,.0190),(.0420,.0192),(.0440,.0192)]); O('cone',[(.0440,.0188),(.0450,.0194),(.0600,.0206),(.0790,.0222),(.0800,.0216)],30,'leather',1.4)
        P=[(.0800,.0222),(.0810,.0232),(.0850,.0232),(.0856,.0226)]
        for i in range(4): y=.0862+i*.0026; P+=[(y,.0236),(y+.0014,.0236),(y+.0018,.0228),(y+.0025,.0228)]
        P+=[(.0970,.0238),(.0985,.0238),(.0995,.0228),(.0985,.0200),(.0900,.0185)]; O('cell',P,32,'olive',1.6)
        for z in(-1,1):
            for q,x in enumerate((.026,.062)): lathe('sc%s%d%d'%(n,z,q),[(-.001,.0024),(.0008,.0024),(.0014,.0018)],10,(s*x,-.0200,z*.0125),(0,-1,0),mat='brass',dens=2.0,cap0=False)
        lathe('lug'+n,[(-.003,.0035),(.0,.0045),(.004,.0045),(.005,.0035)],12,(s*.0775,-.0150,.004),(s,0,0),mat='brass',dens=1.8,cap1=True,cap0=False); tube('loop'+n,[(s*(.0835+math.cos(t)*.0065),-.0150+math.sin(t)*.0035,.004+math.sin(t)*.0090) for t in np.linspace(0,2*math.pi,15)[:-1]],.0011,6,'brass',1.5,closed=True)
        lens('lensE'+n,(ex,0,0),-.0580,.0118,-1,.0024); lens('lensO'+n,(ox,0,0),.0900,.0186,1,.0040)
    # 가운데 경첩: 축, 앞뒤 다리, 눈금판
    lathe('hinge',[(-.0215,.0060),(-.0205,.0085),(-.0160,.0088),(-.0155,.0078),(.0330,.0078),(.0335,.0088),(.0400,.0088),(.0410,.0060)],20,(0,0,.0090),(0,1,0),mat='olive',dens=1.8,cap0=True,cap1=True); lathe('dial',[(-.0220,.0),(-.0220,.0050),(-.0214,.0052)],18,(0,0,.0090),(0,1,0),mat='brass',dens=2.0,cap0=False,cap1=False)
    for s in(-1,1):
        for q,y in enumerate((-.0085,.0265)): extrude('arm%d%d'%(s,q),[(x*s,z) for x,z in [(0,.0165),(.010,.0165),(.022,.0215),(.030,.0225),(.030,.012),(.018,.006),(.008,.0025),(0,.0015)]][::(1 if s<0 else -1)],.0110,'xz',y+s*.0,.0010,2,mat='olive',dens=1.6)
    # 목끈
    from scipy.interpolate import CubicSpline as CS
    for s in(-1,1):
        K=np.array([(s*.0905,-.0150,-.002),(s*.0960,-.030,-.018),(s*.0980,-.075,-.050),(s*.0880,-.135,-.070),(s*.0700,-.215,-.035),(s*.0560,-.300,.060)]); q=CS(np.linspace(0,1,len(K)),K)(np.linspace(0,1,18)); ribbon('strap%d'%s,[tuple(v) for v in q],.0105,.0022,[(.25*s,.30,.92)]*18,'leather',.9,'body',70); box('buckle%d'%s,(.0050,.0135,.0125),tuple(q[4]),.0012,1,mat='brass',dens=1.2,rot=(30,0,0))
    return PARTS
APART=('x',); PIVOTS={}; META={'*':{}}; BAKE=dict(bevel=.0004,wide=.035,fine=.0035,edge=.0011); MARGIN=.0026
def paint(A,var):
    from paint import painted,steel,rubber,plain,leather,np,scratch_metal,fbm,cmix
    painted(A,A.bymat('olive'),(.060,.062,.034),seed=4,chip=1.15,rust=.05,gloss=.42,brush=.0,bare=(.42,.30,.13),primer=(.045,.040,.030),scale=2.2,streak=.2,dusty=.10); s=A.bymat('brass'); steel(A,s,(.40,.27,.11),.32,worn=(.68,.49,.22),wear=1.0,grain=.6,oil=.4,rust=0,seed=8,scale=1.6)
    s=A.bymat('leather'); leather(A,s,(.0165,.0155,.0145),seed=3,scale=1.25,gloss=.46,wr=.6); st=A.byname('strap*'); leather(A,st,(.115,.050,.021),seed=5,scale=1.0,gloss=.50); rubber(A,A.bymat('rubber'),3); plain(A,A.bymat('black'),(.012,.012,.013),.42); plain(A,A.bymat('lens'),(.01,.01,.02),.1); scratch_metal(A,A.bymat('olive'),70,5,bright=(.40,.30,.14),length=(4,26),amt=.35)
