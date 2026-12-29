# 기관총들이 함께 쓰는 부품: 구멍 난 총열 덮개, 탄띠, 탄통, 조준 장치
from kit import *
def perf_tube(name,y0,y1,r,na,ny,hr,th=.0022,mat='park',dens=1.0,node='body',phase=0.,at=(0,0,0)):
    V=[];F=[];U=[]; du=2*math.pi/na; dv=(y1-y0)/ny; Q=[(-.5+.25*i,-.5) for i in range(4)]+[(.5,-.5+.25*i) for i in range(4)]+[(.5-.25*i,.5) for i in range(4)]+[(-.5,.5-.25*i) for i in range(4)]
    P=lambda u,v,rr: (at[0]+math.sin(u)*rr,at[1]+v,at[2]+math.cos(u)*rr)
    for j in range(ny):
        for i in range(na):
            uc=(i+(.5 if j%2 else 0))*du+phase; vc=y0+(j+.5)*dv; b=len(V); uv=[]
            for q in Q: V.append(P(uc+q[0]*du,vc+q[1]*dv,r)); uv.append((q[0]*du*r+i*du*r,q[1]*dv+j*dv))
            for q in Q: a=math.atan2(q[1]*dv,q[0]*du*r); V.append(P(uc+math.cos(a)*hr/r,vc+math.sin(a)*hr,r)); uv.append((math.cos(a)*hr+i*du*r,math.sin(a)*hr+j*dv))
            for q in Q: a=math.atan2(q[1]*dv,q[0]*du*r); V.append(P(uc+math.cos(a)*hr/r,vc+math.sin(a)*hr,r-th))
            for k in range(16):
                k2=(k+1)%16; F.append((b+k,b+k2,b+16+k2,b+16+k)); U+=[uv[k],uv[k2],uv[16+k2],uv[16+k]]
                w=2*math.pi*hr/16; F.append((b+16+k,b+16+k2,b+32+k2,b+32+k)); o=(10+i*.3+k*w,j*.05); U+=[o,(o[0]+w,o[1]),(o[0]+w,o[1]+th),(o[0],o[1]+th)]
    ob=mesh_obj(name,V,F,U,mat,dens,34,node); return ob
def rd(name,cal,at,node,dens=.5,seg=9,mat='brass',tip='brass'):
    """실탄 하나(+Y 가 탄두). cal: 30 또는 50. at=가운데"""
    c=[(-1.62,.18),(-1.60,.235),(-1.57,.236),(-1.56,.205),(-1.52,.205),(-1.50,.232),(.28,.218),(.46,.172),(.83,.168)] if cal==30 else [(-2.72,.34),(-2.70,.402),(-2.64,.402),(-2.62,.35),(-2.55,.35),(-2.52,.400),(.55,.375),(.80,.285),(1.18,.280)]
    b=[(.83,.152),(1.23,.128),(1.46,.075),(1.58,.01)] if cal==30 else [(1.18,.255),(1.75,.24),(2.25,.15),(2.60,.075),(2.72,.02)]
    lathe(name,[(y*I,r*I) for y,r in c],seg,at,mat=mat,dens=dens,node=node,cap1=False,smooth=50); lathe(name+'t',[(y*I,r*I) for y,r in b],seg,at,mat=tip,dens=dens,node=node,cap0=False,smooth=50)
def belt(n,cal,far=2.0):
    """탄띠 조각 n 개: node b0.. , 놓인 자리(far+.2i,0,0) 는 굽을 때만 쓰는 먼 곳"""
    PV={}
    for i in range(n):
        c=(far+.2*i,0,0); nd='b%d'%i; PV[nd]=c; rd('rd%d'%i,cal,c,nd,.62 if cal==30 else .5,10,'brass','brass')
        if cal==30:   # 천 띠
            w=.60*I; S=[]
            for y in(-1.15,-1.10,.30,.35): e=.02 if y in(-1.15,.35) else .0; S.append(np.array([(c[0]+a*I,c[1]+y*I,c[2]+b*I) for a,b in [(-.30,-.035+e*.5),(-.20,-.12+e),(-.14,-.235+e),(0,-.268+e),(.14,-.235+e),(.20,-.12+e),(.30,-.035+e*.5),(.30,.035-e*.5),(.20,.12-e),(.14,.235-e),(0,.268-e),(-.14,.235-e),(-.20,.12-e),(-.30,.035-e*.5)]]))
            loft('cl%d'%i,S,'canvas',.75,50,node=nd)
        else:   # 쇠 고리: 두 고리와 다음 탄을 잡는 고리 하나
            for y,o in((-1.55,0),(-.35,0),(-.95,.80)):
                P=[(math.cos(t)*.435+o,math.sin(t)*.435) for t in np.linspace(0,2*math.pi,15)[:-1]]; S=[np.array([(c[0]+x*k*I if o==0 else c[0]+(o+(x-o)*k)*I,c[1]+(y+dy)*I,c[2]+z*k*I) for x,z in P]) for dy,k in((-.27,.97),(-.25,1.),(.25,1.),(.27,.97))]; loft('lk%d%d'%(i,int(y*-100)),S,'park',.6,50,node=nd,cap0=False,cap1=False)
            box('lt%d'%i,(.40*I,1.2*I,.07*I),(c[0]+.40*I,c[1]-.95*I,c[2]-.41*I),.01*I,1,mat='park',dens=.6,node=nd)
    return PV
def ammo_can(at,size,mat='olive',node='body',dens=.55,open_=True,rounds=30):
    """탄통: 몸통, 접힌 테, 걸쇠, 열린 뚜껑"""
    x,y,z=at; w,l,h=size; t=.0016
    for nm,s,p in(('L',(t,l,h),(x-w/2,y,z)),('R',(t,l,h),(x+w/2,y,z)),('F',(w,t,h),(x,y+l/2,z)),('B',(w,t,h),(x,y-l/2,z)),('D',(w,l,t),(x,y,z-h/2))): box('can'+nm,s,p,.0006,1,mat=mat,dens=dens,node=node)
    for nm,a,b in(('l',(x-w/2,y-l/2,z+h/2),(x-w/2,y+l/2,z+h/2)),('r',(x+w/2,y-l/2,z+h/2),(x+w/2,y+l/2,z+h/2)),('f',(x-w/2,y+l/2,z+h/2),(x+w/2,y+l/2,z+h/2)),('b',(x-w/2,y-l/2,z+h/2),(x+w/2,y-l/2,z+h/2))): tube('canrim'+nm,[a,b],.0022,6,mat,dens,node)
    for dz in(-.25,.20): box('canrib%d'%(dz*100),(w+.004,l+.004,.006),(x,y,z+h*dz),.002,1,mat=mat,dens=dens,node=node)
    box('canlid',(w+.006,l+.006,.004),(x-w/2-.002-math.sin(.30)*w/2,y,z+h/2-math.cos(.30)*w/2*.98),.0014,1,mat=mat,dens=dens,node=node,rot=(0,math.degrees(math.pi/2-.30),0)); box('canlatch',(.004,.030,.050),(x+w/2+.003,y,z+h*.30),.001,1,mat='bright',dens=dens*1.4,node=node)
def screws(name,pts,ax,r=.0045,h=.0022,mat='bright',dens=1.4,node='body'):
    for i,p in enumerate(pts): lathe('%s%d'%(name,i),[(-.001,r),(h*.6,r),(h,r*.78)],10,p,ax,mat=mat,dens=dens,node=node,cap0=False)

def pistol(GRIP,mat='wood2',node='body',cap='park',steel_='bright'):
    """M1919 의 방아쇠 손잡이와 같은 모양. GRIP = M1919 좌표의 원점이 놓일 곳(손 자세 pgrip 을 그대로 옮겨 쓴다). 방아쇠의 회전축을 돌려준다"""
    ox,oy,oz=GRIP; U=.0254; S=[]
    for t in np.linspace(0,1,10):
        c=np.array([0,-1.12-1.12*t,-1.55-3.15*t])*U; w=(.50+.05*math.sin(t*3))*U; d=(.66+.09*math.sin(t*2.8))*U; q=superell(w,d,-d,22,2.5,2.5); cs,sn=math.cos(.36),math.sin(.36); S.append(np.array([(ox+p[0],oy+c[1]+p[2]*cs,oz+c[2]-p[2]*sn) for p in q]))
    loft('pgrip',S,mat,1.9,55,node=node); box('pgcap',(.029,.040,.005),(ox,oy-2.30*U,oz-4.80*U),.0016,2,mat=cap,dens=1.5,rot=(-20,0,0),node=node); box('pgneck',(.034,.062,.046),(ox,oy-.62*U,oz-1.00*U),.004,2,mat=cap,dens=1.6,node=node)
    lathe('pgscr0',[(0,.0040),(.0014,.0040),(.0020,.003)],12,(ox+.0128,oy-1.62*U,oz-3.0*U),(1,0,0),mat='bright',dens=2,cap0=False,cap1=True,node=node); tube('pgguard',[(ox,oy+.10*U,oz-1.55*U),(ox,oy+.62*U,oz-1.95*U),(ox,oy+.70*U,oz-2.6*U),(ox,oy+.25*U,oz-3.05*U),(ox,oy-.95*U,oz-3.02*U)],.0034,8,steel_,1.5,flat=1.7,node=node)
    loft('trigger',[np.array([(ox-w*U,oy+(y-.05)*U,oz+z*U),(ox+w*U,oy+(y-.05)*U,oz+z*U),(ox+w*U,oy+(y+.07)*U,oz+z*U),(ox-w*U,oy+(y+.07)*U,oz+z*U)]) for y,z,w in [(-.45,-1.50,.14),(-.60,-1.90,.17),(-.62,-2.25,.18),(-.50,-2.60,.16)]],'bright',1.8,50,node='trigger')
    return (ox,oy-.45*U,oz-1.50*U)
