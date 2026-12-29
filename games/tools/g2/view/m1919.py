# M1919A4 30구경 기관총(삼각대 위). 원점 = 총열 축, 뒷판(y=0). 좌표는 인치 I
from mgparts import *
NB=15; SX,SZ=-.62,3.02     # 조준선(가늠자·가늠쇠)의 x,z 인치
def build(variant='-'):
    reset(); B=lambda n,s,a,b=.03,seg=2,m='park',d=1.0,**k: box(n,tuple(q*I for q in s),tuple(q*I for q in a),b*I,seg,mat=m,dens=d,**k); L=lambda n,p,seg=26,m='park',d=1.0,at=(0,0,0),ax=(0,1,0),**k: lathe(n,[(y*I,r*I) for y,r in p],seg,tuple(q*I for q in at),ax,mat=m,dens=d,**{**dict(cap0=False,cap1=False),**k})
    # ---- 몸통 상자 ----
    pl=lambda pts: [(y*I,z*I) for y,z in pts][::-1]
    for sx in(-1,1): extrude('plate%d'%sx,pl([(0,-2.62),(.12,-2.74),(9.9,-2.74),(10.55,-2.2),(10.95,-1.45),(10.95,1.12),(0,1.12)]),.19*I,'yz',sx*1.085*I,.02*I,2,mat='park',dens=1.15)
    B('bottom',(2.0,9.7,.16),(0,4.95,-2.62),.02,1,'park',.7); B('trunnion',(2.36,1.9,2.55),(0,10.35,-.15),.06,2,'park',1.0); B('inner',(1.96,9.6,1.7),(0,4.9,.10),.02,1,'bright',.5)
    for sx in(-1,1): screws('riv%d'%sx,[(sx*1.18*I,y*I,z*I) for y,z in [(.45,-2.35),(1.6,-2.35),(3.2,-2.35),(5.0,-2.35),(6.8,-2.35),(8.6,-2.35),(.45,.75),(9.4,.55),(10.3,.55),(10.3,-.9),(9.4,-1.4)]],(sx,0,0),.105*I,.05*I,'park',1.5)
    # 윗덮개: 뒤는 낮고 앞(급탄부)은 넓고 높다
    S=[superell(w*I,zt*I,.98*I,22,5,8,y=y*I) for y,w,zt in [(-.05,1.02,1.34),(.02,1.10,1.44),(2.2,1.12,1.50),(4.9,1.14,1.56),(5.35,1.20,1.78),(5.6,1.24,1.86),(9.6,1.24,1.86),(9.9,1.20,1.76),(10.4,1.10,1.55),(10.5,1.0,1.42)]]; loft('cover',S,'park',1.35,32); B('coverrib',(.34,4.6,.10),(.30,2.7,1.52),.03,1,'park',1.3); B('coverspring',(.52,3.1,.09),(.25,7.6,1.90),.03,2,'bright',1.4)
    L('hinge',[(-1.16,.20),(-1.10,.24),(1.10,.24),(1.16,.20)],14,'park',1.2,(0,10.55,1.42),(1,0,0),cap0=True,cap1=True); L('latch',[(-.55,.20),(-.50,.26),(.50,.26),(.55,.20)],14,'bright',1.6,(0,.25,1.50),(1,0,0),cap0=True,cap1=True); B('latchtab',(.5,.42,.10),(0,-.10,1.62),.03,2,'bright',1.6,rot=(-20,0,0))
    B('feedlip',(.75,2.9,.12),(-1.50,7.6,.52),.03,1,'park',1.3); B('feedlip2',(.60,2.9,.10),(-1.42,7.6,1.24),.03,1,'park',1.2,rot=(0,14,0)); B('feedslot',(.06,2.7,.56),(-1.185,7.6,.88),0,0,'black',.8); B('ejport',(.06,2.7,.52),(1.185,7.6,.20),0,0,'black',.8)
    # 가늠자(왼쪽 위에 세운 잎사귀)와 가늠쇠
    B('rsbase',(.62,1.9,.34),(SX,1.35,1.68),.04,2,'park',1.6); 
    for sx in(-1,1): B('rsleaf%d'%sx,(.085,.10,1.60),(SX+sx*.27,1.05,2.55),.02,1,'park',1.8)
    B('rstop',(.625,.10,.13),(SX,1.05,3.36),.03,1,'park',1.8); B('rsslide',(.70,.16,.30),(SX,1.03,SZ-.17),.03,1,'bright',1.8); L('rsaper',[(-.09,.05),(-.09,.19),(.02,.19),(.02,.05),(-.09,.05)],18,'bright',2.0,(SX,1.0,SZ)); L('rsknob',[(0,.10),(.05,.26),(.10,.28),(.34,.28),(.38,.24)],18,'bright',1.8,(SX-.31,1.35,1.72),(-1,0,0),cap1=True); L('rsknob2',[(0,.08),(.04,.17),(.22,.17),(.25,.14)],14,'bright',1.8,(SX+.35,1.03,SZ-.17),(1,0,0),cap1=True)
    B('fsbase',(.50,.95,.55),(SX+.05,11.0,1.62),.05,2,'park',1.5); extrude('fsblade',pl([(10.75,1.85),(11.3,1.85),(11.12,SZ),(10.98,SZ)]),.055*I,'yz',SX*I,.006*I,1,mat='park',dens=1.8); tube('fsguard',[((SX+math.cos(t)*.34)*I,11.05*I,(SZ-.45+math.sin(t)*.42)*I) for t in np.linspace(-.7,math.pi+.7,15)],.045*I,6,'park',1.5)
    # ---- 총열 덮개와 총열 ----
    L('collar',[(10.9,1.16),(11.0,1.22),(11.7,1.22),(11.78,1.14),(11.8,.90)],30,'park',1.1); perf_tube('jacket',11.8*I,29.6*I,.915*I,7,9,.335*I,.0024,'park',.95); L('jend',[(29.6,.915),(29.65,.96),(30.6,.96),(30.7,.90),(31.0,.80),(31.05,.60),(31.0,.40),(30.2,.36)],28,'park',1.0); L('barrel',[(11.6,.60),(29.9,.60)],20,'bright',.35)
    # ---- 노리쇠 손잡이(오른쪽, node bolt) ----
    B('bslot',(.05,5.4,.34),(1.185,4.2,-.62),0,0,'black',.6); lathe('bhandle',[(y*I,r*I) for y,r in [(-.10,.17),(.25,.17),(.32,.22),(1.05,.30),(1.55,.32),(1.72,.27),(1.78,.12)]],16,(1.20*I,6.35*I,-.62*I),(1,0,0),mat='bright',dens=1.8,node='bolt',cap0=False,cap1=True)
    # ---- 뒷판, 완충관, 권총 손잡이, 방아쇠 ----
    B('backplate',(2.38,.42,3.95),(0,-.20,-.72),.10,3,'park',1.6); L('buffer',([(-.40,.86),(-.52,.92),(-.70,.92),(-.76,.80),(-2.35,.80),(-2.42,.88),(-2.50,.90)]+[q for i in range(5) for q in((-2.52-.09*i,.90),(-2.565-.09*i,.90),(-2.575-.09*i,.86),(-2.605-.09*i,.86))]+[(-2.98,.88),(-3.06,.78),(-3.08,.30),(-3.04,.28),(-3.04,.0)])[::-1],28,'park',1.7,(0,0,-.30))
    S=[]
    for t in np.linspace(0,1,9):
        y=-1.02-1.05*t-.20*t*t; z=-1.42-3.35*t; w=.56+.05*math.sin(t*3)+(.05 if t>.9 else 0); d=.70+.10*math.sin(t*2.6)+(.06 if t>.9 else 0); q=superell(w*I,d*I,-d*I,20,2.5,2.5); c,s=math.cos(.32+.10*t),math.sin(.32+.10*t); S.append(np.array([(p[0],y*I+p[2]*c,z*I-p[2]*s) for p in q]))
    loft('pgrip',S,'wood2',1.7,55); B('gripcap',(1.22,1.62,.18),(0,-2.30,-4.86),.06,2,'park',1.4,rot=(-22,0,0)); B('gripneck',(1.0,1.45,.80),(0,-.95,-1.25),.12,2,'park',1.5); L('gripscrew',[(0,.16),(.05,.16),(.07,.12)],12,'bright',1.8,(.60,-1.65,-3.2),(1,0,0),cap1=True)
    loft('trigger',[np.array([(-w*I,(y-.05)*I,z*I),(w*I,(y-.05)*I,z*I),(w*I,(y+.07)*I,z*I),(-w*I,(y+.07)*I,z*I)]) for y,z,w in [(-.45,-1.58,.14),(-.60,-1.90,.17),(-.62,-2.25,.18),(-.50,-2.60,.16)]],'bright',1.6,50,node='trigger')
    # ---- 삼각대 M2: 축받이, 다리, 가로대, 높낮이 장치 ----
    B('pintle',(1.55,1.5,1.35),(0,10.3,-3.25),.10,2,'olive',.9); L('pintlepin',[(-1.35,.26),(-1.30,.32),(1.30,.32),(1.35,.26)],14,'bright',1.0,(0,10.3,-2.95),(1,0,0),cap0=True,cap1=True); L('pintlestem',[(0,.62),(1.5,.62),(1.52,1.15),(1.75,1.25),(3.3,1.25),(3.4,1.1)],24,'olive',.7,(0,10.3,-3.7),(0,0,-1),cap1=True)
    J=np.array([0,10.3,-6.3]); 
    for sx in(-1,1): tube('leg%d'%sx,[tuple((J+np.array([sx*.9,-.8,.1]))*I),tuple((J+np.array([sx*10.4,-16.5,-6.4]))*I),tuple((J+np.array([sx*13.4,-21.3,-8.4]))*I)],[.62*I,.55*I,.52*I],12,'olive',.42); L('legcl%d'%sx,[(-.55,.62),(-.5,.78),(.5,.78),(.55,.62)],16,'olive',.6,tuple(J+np.array([sx*8.2,-12.9,-4.95])),(sx*.57,-.90,-.38)); B('legjoint%d'%sx,(1.7,1.7,1.5),tuple(J+np.array([sx*.95,-.9,.1])),.2,2,'olive',.6,rot=(0,0,sx*30))
    tube('legF',[tuple((J+np.array([0,.8,0]))*I),tuple((J+np.array([0,9.5,-6.6]))*I)],[.62*I,.52*I],12,'olive',.4)
    BY,BZ=1.35,-9.35; k=(J[1]-BY-.8)/15.7; bx=.9+9.5*k; B('bar',(2*bx+.6,.50,.62),(0,BY,BZ),.08,2,'olive',.8); 
    for i in range(-14,15): B('tick%d'%i,(.035,.03,.22 if i%5 else .36),(i*bx/15.,BY-.25,BZ+.12),0,0,'bright',1.0)
    B('tslide',(1.7,1.05,1.15),(.10,BY,BZ+.05),.10,2,'olive',1.1); L('tlock',[(0,.16),(.35,.16),(.40,.42),(.75,.42),(.82,.34)],16,'bright',1.3,(.10,BY-.5,BZ+.05),(0,-1,0),cap1=True)
    L('screw1',[(0,.30),(2.0,.30)],16,'bright',1.1,(.10,BY,BZ+.6),(0,0,1)); L('screw2',[(4.2,.24),(6.7,.24)],14,'bright',1.0,(.10,BY,BZ+.3),(0,0,1)); kr=[(0,.50),(.04,.95),(.10,1.06)]; kr+=[(.12,1.10),(.40,1.10)]+[(.44,1.02),(.50,.55),(.90,.46),(1.9,.44),(1.95,.36)]; L('ewheel',kr,30,'olive',1.5,(.10,BY,BZ+2.35),(0,0,1))
    for i in range(18): a=2*math.pi*i/18; B('ek%d'%i,(.10,.16,.26),(.10+math.cos(a)*1.10,BY+math.sin(a)*1.10,BZ+2.61),.02,1,'olive',1.2,rot=(0,0,math.degrees(a)))
    B('eyoke',(1.0,1.1,.75),(.10,BY,-3.0),.08,2,'olive',1.1); L('epin',[(-1.1,.18),(-1.05,.24),(1.05,.24),(1.1,.18)],12,'bright',1.2,(.10,BY,-2.98),(1,0,0),cap0=True,cap1=True)
    # ---- 탄통과 탄띠 ----
    ammo_can((-7.7*I,7.7*I,-6.4*I),(.105,.262,.175)); PIVOTS.update(belt(NB,30)); return PARTS
PIVOTS={'trigger':(0,-.45*I,-1.58*I)}; APART=tuple('b%d'%i for i in range(NB)); META={'*':{}}; BAKE=dict(bevel=.0007,wide=.12,fine=.009,edge=.0020); MARGIN=.0021
def common(A,seed=3,wear=1.0):
    from paint import np,steel,painted,walnut,rubber,plain,weave,leather,scratch_metal,fbm,cmix,sst,noise
    s=A.bymat('park'); steel(A,s,(.046,.048,.046),.47,worn=(.40,.39,.37),wear=1.25*wear,grain=1.1,oil=.7,rust=.16,seed=seed,scale=.7,rubs=.30); s=A.bymat('bright'); steel(A,s,(.16,.158,.15),.36,worn=(.48,.47,.45),wear=1.0,grain=.8,oil=.8,rust=.14,seed=seed+3,turn=.4,scale=.6)
    t=A.byname('can*'); A.edge[t]*=.24   # 얇은 철판은 온통 모서리로 잡히므로 줄인다
    painted(A,A.bymat('olive'),(.072,.074,.038),seed=seed+5,chip=.75,rust=.55,gloss=.56,brush=.5,dusty=.35); s=A.bymat('brass'); steel(A,s,(.42,.275,.105),.32,worn=(.70,.50,.22),wear=.7,grain=.6,oil=.4,rust=0,seed=8,scale=.8)
    s=A.bymat('wood2'); 
    if s.any(): walnut(A,s,np.clip(.55+.35*fbm(A.p,50,3,2),0,1),seed=9); A.col[s]*=.75
    s=A.bymat('canvas')
    if s.any(): weave(A,s,(.205,.190,.120),.00085,3)
    rubber(A,A.bymat('rubber'),3); plain(A,A.bymat('black'),(.010,.010,.011),.55); plain(A,A.bymat('lens'),(.01,.01,.02),.1); scratch_metal(A,A.bymat('park')|A.bymat('bright'),320,5)
def paint(A,var):
    common(A)
