# 작은 '서브스턴스 페인터': UV 위에 3차원 위치·법선·부품 번호를 깔고, 그 위에 재질을 숫자로 칠한다 (numpy)
import numpy as np, math
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fast as F_
_VOL=None
def _vol(n=128):
    global _VOL
    if _VOL is None:
        rs=np.random.RandomState(7); v=rs.randn(4,n,n,n).astype(np.float32); v=np.stack([nd.gaussian_filter(x,1.0,mode='wrap') for x in v]); v/=v.std(axis=(1,2,3),keepdims=True); _VOL=v.astype(np.float32)
    return _VOL
def noise(P,f,seed=0):
    """P (N,3) 미터, f 초당 주기(1/미터; 스칼라 또는 3개). 평균 0, 표준편차 약 1"""
    v=_vol(); f=np.broadcast_to(np.asarray(f,np.float32)*2.2,(3,)); return F_.noise3(v[seed%4],P,f,np.array([13.7,41.3,87.1],np.float32)*(seed*1.37+1))
def fbm(P,f,oct=4,seed=0,gain=.5,lac=2.03):
    s=0;a=1;t=0; f=np.asarray(f,np.float32)
    for i in range(oct): s=s+a*noise(P,f,seed+i); t+=a*a; a*=gain; f=f*lac
    return s/math.sqrt(t)
def worley(P,f,seed=0,jit=.9,ch=200000):
    """세포 무늬: 가장 가까운 점까지 거리 F1, 둘째 F2 (칸 크기 1 기준)와 세포 번호(0..1)"""
    return F_.worley(P*np.asarray(f,np.float32)+np.float32(seed*17.31),jit)
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): t=np.asarray(t)[...,None] if np.ndim(a)==1 and np.ndim(t)==1 else t; return a*(1-t)+b*t
def cmix(A,c,t): return A*(1-t[:,None])+np.asarray(c,np.float32)*t[:,None]
class Atlas:
    """me: numpy 로 뽑은 삼각형들. tri_uv (T,3,2), tri_p (T,3,3), tri_n (T,3,3), part(T)"""
    def __init__(s,res,tri_uv,tri_p,tri_n,part,h=None):
        s.w=res; s.h=h or res; W,H=s.w,s.h; s.part=np.full((H,W),-1,np.int32); s.P=np.zeros((H,W,3),np.float32); s.N=np.zeros((H,W,3),np.float32); s.UVs=None
        s.part,s.P,s.N,s.dPdu,s.tri=F_.raster(tri_uv,tri_p,tri_n,part,W,H)
        s.mask=s.part>=0; n=np.linalg.norm(s.N,axis=2,keepdims=True); s.N/=np.maximum(n,1e-9); s.idx=np.nonzero(s.mask); s.p=s.P[s.idx]; s.n=s.N[s.idx]; s.pt=s.part[s.idx]; s.tex=s.dPdu[s.idx]
        s.n_=len(s.p); s.col=np.zeros((s.n_,3),np.float32); s.rough=np.full(s.n_,.6,np.float32); s.metal=np.zeros(s.n_,np.float32); s.hgt=np.zeros(s.n_,np.float32); s.ao=np.ones(s.n_,np.float32); s.cav=np.ones(s.n_,np.float32); s.edge=np.zeros(s.n_,np.float32); s.nbase=None
    def grab(s,img): return img[s.idx]
    def full(s,v,fill=0): o=np.full((s.h,s.w)+v.shape[1:],fill,np.float32); o[s.idx]=v; return o
    def dilate(s,img):
        if not hasattr(s,'_nn'): s._nn=nd.distance_transform_edt(~s.mask,return_distances=False,return_indices=True)
        return img[s._nn[0],s._nn[1]]
    def scratches(s,sel,n,length=(6,40),width=(1,2),seed=1,vert=None,curved=.15):
        """sel(텍셀 불리언)이 있는 곳에 긁힌 줄. 0..1"""
        rs=np.random.RandomState(seed); im=Image.new('L',(s.w*2,s.h*2),0); d=ImageDraw.Draw(im); ids=np.nonzero(sel)[0]
        if len(ids)==0: return np.zeros(s.n_,np.float32)
        for i in rs.choice(ids,n):
            y,x=s.idx[0][i]*2,s.idx[1][i]*2; a=rs.uniform(0,math.pi) if vert is None else rs.normal(vert,.35); L=rs.uniform(*length)*2; k=rs.normal(0,curved); q=[(x+math.cos(a+k*t)*L*t,y+math.sin(a+k*t)*L*t) for t in np.linspace(-.5,.5,6)]
            d.line(q,fill=int(rs.uniform(70,255)),width=int(rs.randint(width[0],width[1]+1)))
        im=im.resize((s.w,s.h),Image.BOX); v=np.asarray(im,np.float32)[s.idx]/255; return v*sel
    def detail_normal(s,strength=1.0):
        """높이(미터) → 접선 공간 법선 xy (U 오른쪽, V 위쪽)"""
        H=s.dilate(s.full(s.hgt)); T=np.maximum(1e-7,s.dilate(s.full(s.tex))); gx=(np.roll(H,-1,1)-np.roll(H,1,1))/(2*T); gy=(np.roll(H,-1,0)-np.roll(H,1,0))/(2*T); return np.stack([-gx*strength,gy*strength],2)
    def out(s,base,nbase=None,nstr=1.0,q=(84,86,82),tint=None,small=None):
        def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,12.92*x,1.055*np.power(np.maximum(x,1e-9),1/2.4)-.055)
        c=s.dilate(s.full(srgb(s.col))); Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(base+'_c.jpg',quality=q[0],subsampling=0 if q[0]>88 else 2,optimize=True,progressive=True)
        o=np.stack([s.ao,np.clip(s.rough,.04,1),np.clip(s.metal,0,1)],1); o=s.dilate(s.full(o,1)); Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(base+'_m.jpg',quality=q[2],subsampling=0,optimize=True,progressive=True)
        d=s.detail_normal(nstr)
        if nbase is not None:
            nb=s.dilate(np.where(s.mask[...,None],nbase,0)); z=np.maximum(.05,nb[...,2]); bx,by=nb[...,0]/z,nb[...,1]/z
        else: bx=by=0
        nx,ny=bx+d[...,0],by+d[...,1]; l=np.sqrt(nx*nx+ny*ny+1); n=np.stack([nx/l,ny/l,1/l],2); Image.fromarray(((n*.5+.5)*255+.5).clip(0,255).astype(np.uint8)).save(base+'_n.jpg',quality=q[1],subsampling=0,optimize=True,progressive=True)
# ---------------- 재질 ----------------
def walnut(A,s,grease=None,dark=1.0,axis=1,seed=0,wear=1.0):
    """기름 먹인 군용 호두나무. s: 텍셀 선택(불리언). axis 방향으로 나뭇결"""
    p=A.p[s].astype(np.float32); ao,cav,edge=A.ao[s],A.cav[s],A.edge[s]; k=[0,1,2]; k.remove(axis); a,b=k; L=p[:,axis]; Sx=lambda f,sl: noise(np.stack([p[:,a],L*sl,p[:,b]],1),f,seed+int(f)%7)
    # 나이테: 멀리 있는 심(心)을 가운데로 하는 동심원 + 길이 방향으로 느린 휘어짐
    warp=.010*np.interp(L,[-.33,-.1,.1,.75],[.6,.2,-.1,.3])+.0055*fbm(np.stack([p[:,a]*.6,L*.16,p[:,b]*.6],1),14,2,seed+1)+.0011*Sx(60,.10); r=np.sqrt((p[:,a]-.055-.01*seed)**2+((p[:,b]+.115)*1.15)**2)+warp
    pit=.0058*(1+.25*np.sin(r*260+seed)); ph=r/pit; f=ph-np.floor(ph); lateA=sst(.30,.92,f)*(1-sst(.95,1.0,f)); per=noise(np.stack([np.floor(ph)*.37+seed,L*0,L*0],1),1.7,seed+2)   # 해마다 다른 짙기
    st=noise(np.stack([p[:,a],L*.012,p[:,b]],1),420,seed+1); st2=noise(np.stack([p[:,a],L*.020,p[:,b]],1),1250,seed+2); st3=noise(np.stack([p[:,a],L*.05,p[:,b]],1),2600,seed+3)   # 굵은 결, 가는 결, 섬유
    por=sst(1.15,1.9,noise(np.stack([p[:,a],L*.045,p[:,b]],1),1700,seed)+.55*(lateA-.5)); mn=noise(np.stack([p[:,a],L*.05,p[:,b]],1),30,seed+3); fig=noise(np.stack([p[:,a]*.4,L,p[:,b]*.4],1),52,seed+1)*np.clip(noise(p,11,seed+2)-.2,0,2)
    c_d=np.array([.032,.0150,.0078]); c_m=np.array([.084,.0405,.0185]); c_l=np.array([.150,.080,.0390])
    t=.46+.30*(lateA-.45)*(1+.5*per)+.085*st+.055*st2+.13*mn; t=np.clip(t-.05*fig,0,1); lo=np.clip(1-t*2,0,1)[:,None]; hi=np.clip(t*2-1,0,1)[:,None]; md=1-lo-hi; col=c_l*lo+c_m*md+c_d*hi; col*=np.clip(1+.07*st3+.05*st2,.6,1.4)[:,None]; col*=(1-.42*por)[:,None]
    big=fbm(p,9,3,seed+2); col*=np.clip(1+.10*big,.75,1.3)[:,None]; rough=.41+.035*big+.030*st2+.17*por+.035*(lateA-.5); h=-por*.00005+st3*.000004-lateA*.000008
    if grease is not None: g=np.clip(grease[s]*(1+.30*fbm(p,60,3,seed+1)),0,1); col=col*(1-.40*g[:,None]); rough=rough*(1-g)+(.30+.04*big)*g
    dirt=np.clip((1-cav)*1.5+(1-ao)*.30+.10*np.clip(fbm(p,45,3,seed+3),0,2),0,1); col=col*(1-.70*dirt[:,None])+np.array([.014,.010,.007])*(.55*dirt[:,None]); rough=rough+(.70-rough)*dirt*.65
    e=np.clip(edge*1.5*(1+.8*fbm(p,130,3,seed+2)),0,1)*wear; col=cmix(col,(.215,.118,.060),e*.50); rough+=.04*e
    A.col[s]=col*dark; A.rough[s]=rough; A.metal[s]=0; A.hgt[s]+=h; return dirt
def dents(A,s,n=60,seed=5,depth=.00016,light=.35):
    rs=np.random.RandomState(seed); im=np.zeros((A.h,A.w),np.float32); ids=np.nonzero(s)[0]
    for i in rs.choice(ids,n):
        y,x=A.idx[0][i],A.idx[1][i]; r=rs.uniform(1.2,4.2)*A.w/2048; an=rs.uniform(.25,1); th=rs.uniform(0,3.14); R=int(r*3); Y,X=np.mgrid[max(0,y-R):min(A.h,y+R),max(0,x-R):min(A.w,x+R)]; u=(X-x)*math.cos(th)+(Y-y)*math.sin(th); v=(-(X-x)*math.sin(th)+(Y-y)*math.cos(th))/an; im[max(0,y-R):min(A.h,y+R),max(0,x-R):min(A.w,x+R)]+=np.exp(-(u*u+v*v)/(r*r))*rs.uniform(.4,1)
    d=np.clip(im[A.idx],0,1.2)*s; A.hgt-=d*depth; A.col*=(1-light*np.clip(d,0,1))[:,None]; return d
def steel(A,s,base=(.052,.054,.049),rough=.50,worn=(.36,.355,.34),wear=1.0,grain=1.0,oil=.5,rust=.12,seed=0,edge_w=1.0,turn=0.0,axis=None,scale=1.0,rubs=1.0):
    p=A.p[s]*scale; ao,cav,edge=A.ao[s],A.cav[s],A.edge[s]; blot=fbm(p,38,4,seed); fine=noise(p,2600,seed+1); mid=fbm(p,260,3,seed+2); col=np.tile(np.array(base,np.float32),(len(p),1))*np.clip(1+.14*blot+.10*fine*grain+.08*mid,.5,1.7)[:,None]; r=rough+.05*blot+.045*mid+.03*fine*grain
    o=sst(.1,1.3,fbm(p,22,4,seed+3))*oil; r=r*(1-.34*o); col*=(1-.12*o)[:,None]
    h=fine*.0000045*grain
    if turn>0:   # 선반 자국(축을 따라 가는 줄)
        ax=1 if axis is None else axis; q=np.zeros_like(p); q[:,0]=p[:,ax]; tt=noise(q,1700,seed)*.6+noise(q,4200,seed+1)*.4; h+=tt*.0000035*turn; r+=.05*tt*turn; col*=np.clip(1+.10*tt*turn,.7,1.4)[:,None]
    e=np.clip(edge*edge_w*(1.0+.9*fbm(p,170,3,seed+1))-.10,0,1)*wear; e=sst(.10,.75,e); col=cmix(col,worn,e*.85); r=r*(1-e)+.30*e
    # 넓은 쓸린 자국
    rub=sst(.9,2.0,fbm(p,85,4,seed+2)+edge*1.1)*wear*.45*rubs; col=cmix(col,np.array(worn)*.55,rub); r=r*(1-rub)+.36*rub
    ru=sst(.55,1.6,fbm(p,120,4,seed+4)+(1-cav)*1.6-.5)*rust; col=cmix(col,(.085,.038,.016),ru); r=r+(.82-r)*ru; m=np.clip(1-.85*ru,0,1)
    dirt=np.clip((1-cav)*1.2+(1-ao)*.22,0,1); col=cmix(col,(.020,.018,.014),dirt*.62); r=r+(.74-r)*dirt*.6; m=m*(1-.55*dirt)
    A.col[s]=col; A.rough[s]=r; A.metal[s]=m; A.hgt[s]+=h
def scratch_metal(A,s,n,seed=3,bright=(.40,.395,.38),length=(5,50),width=(1,1),amt=.5):
    k=A.scratches(s,n,length,width,seed); A.col=cmix(A.col,bright,k*amt); A.rough=A.rough*(1-k*.3)+.33*k*.3; A.hgt-=k*.000006; return k
def painted(A,s,col,seed=0,chip=1.0,rust=.5,gloss=.45,brush=.5,primer=(.060,.026,.014),bare=(.26,.255,.24),scale=1.0,streak=1.0,fade=1.0,dust=(.10,.085,.060),dusty=.0):
    """칠한 쇠: 바랜 칠, 모서리의 벗겨짐(칠 → 밑칠 → 맨쇠), 틈에서 흘러내린 녹물, 때와 먼지"""
    p=A.p[s].astype(np.float32); ao,cav,edge=A.ao[s],A.cav[s],A.edge[s]; q=p*scale; b=fbm(q,7,4,seed); m1=fbm(q,34,4,seed+1); m2=fbm(q,170,3,seed+2); f=noise(q,900,seed+3); base=np.array(col,np.float32)
    v=np.stack([q[:,0],q[:,1],q[:,2]*.10],1); st=fbm(v,60,3,seed+4)
    c=np.tile(base,(len(p),1))*np.clip(1+.13*b+.07*m1+.035*m2+.02*f,.5,1.6)[:,None]; up=np.clip(A.n[s][:,2],0,1); g=c.mean(1,keepdims=True); k=np.clip(.22+.25*b+.35*up,0,.7)[:,None]*fade; c=c*(1-k*.55)+(g*1.22)*k*.55
    r=gloss+.05*b+.05*m1+.03*m2+.10*k[:,0]; h=m2*.000010+f*.000003*brush; mt=np.zeros(len(p),np.float32)
    if brush>0: w=noise(np.stack([q[:,0]*3.0,q[:,1]*.35,q[:,2]*3.0],1),260,seed+5); h+=w*.000010*brush; r+=.02*w*brush
    # 때와 빗물 자국
    d=np.clip((1-cav)*1.25+(1-ao)*.30+.12*np.clip(m1,0,2),0,1); c=cmix(c,(.022,.020,.017),d*.60); r=r+(.72-r)*d*.5; w=sst(.35,1.7,st)*(1-up)*streak; c*=(1-.20*w)[:,None]; r+=.05*w
    if dusty>0: t=np.clip(up*.7+.35*b+.25*m1+.5*(1-cav),0,1)*dusty; c=cmix(c,dust,t*.6); r=r+(.85-r)*t*.7
    # 벗겨짐
    e=edge*(1.05+.75*fbm(q,120,3,seed+6))+.16*np.clip(m1-.9,0,2); c1=sst(.36/max(chip,.05),.44/max(chip,.05),e); c2=sst(.50/max(chip,.05),.60/max(chip,.05),e); c=cmix(c,primer,c1*(1-c2)); r=r*(1-c1)+.62*c1; c=cmix(c,bare,c2); r=r*(1-c2)+.40*c2; mt=mt*(1-c2)+c2; h-=c1*.000035+c2*.000025
    # 녹: 틈과 벗겨진 곳 둘레, 아래로 흐른 줄
    ru=np.clip(sst(.45,1.5,fbm(q,95,4,seed+7)+(1-cav)*1.9+.8*c2-.75)*rust,0,1); c=cmix(c,(.105,.042,.015),ru*.85); r=r+(.86-r)*ru; mt*=1-.8*ru; rw=np.clip(sst(.9,2.2,st+.55*(1-ao)+.4*m1)*(1-up)*rust*.55,0,1); c=cmix(c,(.115,.055,.022),rw*.55)
    A.col[s]=c; A.rough[s]=np.clip(r,.12,1); A.metal[s]=mt; A.hgt[s]+=h
def rubber(A,s,seed=0):
    p=A.p[s]; b=fbm(p,60,4,seed); f=noise(p,1500,seed+1); col=np.tile(np.array([.017,.017,.018],np.float32),(len(p),1))*np.clip(1+.2*b,.5,2)[:,None]; d=np.clip(.35*(A.n[s][:,2]*.5+.5)+.35*b+.6*(1-A.cav[s]),0,1)*.5; col=cmix(col,(.085,.078,.062),d*.5); A.col[s]=col; A.rough[s]=.60+.10*b+.05*f+.15*d; A.metal[s]=0; A.hgt[s]+=f*.000006
    e=np.clip(A.edge[s]*1.4,0,1); A.col[s]=cmix(A.col[s],(.05,.05,.052),e*.6); A.rough[s]-=.12*e
def weave(A,s,col=(.165,.150,.082),pitch=.0009,seed=0,uvw=None,depth=.00012,stripe=0):
    """두 방향으로 짠 천. uvw: (n,2) 미터 좌표(없으면 UV 대신 위치로)"""
    p=A.p[s]; u,v=uvw if uvw is not None else (p[:,0],p[:,1]); a=u/pitch*math.pi; b=v/(pitch*1.15)*math.pi; ch=np.sign(np.sin(a)*np.sin(b)); w1=np.abs(np.sin(a))**.6; w2=np.abs(np.sin(b))**.6; H=np.where(ch>0,w1*(.55+.45*w2),w2*(.55+.45*w1)); b1=fbm(p,45,4,seed); b2=noise(p,700,seed+1); c=np.tile(np.array(col,np.float32),(len(p),1))*(.62+.46*H)[:,None]*np.clip(1+.15*b1+.10*b2,.5,1.6)[:,None]
    dirt=np.clip((1-A.cav[s])*1.2+(1-A.ao[s])*.45+.20*np.clip(b1,0,2),0,1); c=cmix(c,(.045,.035,.022),dirt*.55); e=np.clip(A.edge[s]*1.3,0,1); c=cmix(c,np.array(col)*1.9,e*.45); A.col[s]=c; A.rough[s]=.86+.06*b1*.5; A.metal[s]=0; A.hgt[s]+=H*depth
def leather(A,s,col=(.120,.050,.021),seed=0,scale=1.0,gloss=.48,stretch=(1,1,1),wr=1.0):
    """무두질한 가죽: 세포 모양 잔결 + 눌려 번들거리는 곳 + 때"""
    p=A.p[s].astype(np.float32); b=fbm(p,30,4,seed); g=noise(p,1400*scale,seed+1); w=p+np.stack([noise(p,300*scale,seed+k) for k in(1,2,3)],1)*.00025/scale; F1,F2,ID=worley(w*np.asarray(stretch,np.float32),850*scale,seed); cell=sst(.02,.20,F2-F1); F1b,F2b,_=worley(w*np.asarray(stretch,np.float32),260*scale,seed+3); big=sst(.01,.10,F2b-F1b)
    soft=np.clip(.55+.5*fbm(p,45,3,seed+5),0,1); c=np.tile(np.array(col,np.float32),(len(p),1))*np.clip(1+.20*b+.08*g+.10*(ID-.5),.4,1.8)[:,None]; c*=(1-.26*(1-cell)*(1-.4*soft)-.13*(1-big)*soft*wr)[:,None]
    e=np.clip(A.edge[s]*1.4*(1+.6*b),0,1); c=cmix(c,np.array(col)*2.1,e*.35); dirt=np.clip((1-A.cav[s])*1.3+(1-A.ao[s])*.4+.22*np.clip(b,0,2),0,1); c=cmix(c,(.020,.014,.010),dirt*.6); A.col[s]=c; A.rough[s]=gloss+.06*b+.04*g+.14*(1-cell)+.13*dirt-.06*soft; A.metal[s]=0; A.hgt[s]+=(cell*.000050+big*soft*.000045*wr+g*.000005)/scale
def plain(A,s,col,rough,metal=0.,seed=0,var=.12):
    p=A.p[s]; b=fbm(p,60,4,seed); A.col[s]=np.tile(np.array(col,np.float32),(len(p),1))*np.clip(1+var*b,.4,1.8)[:,None]; A.rough[s]=rough+.06*b; A.metal[s]=metal; d=np.clip((1-A.cav[s])*1.2+(1-A.ao[s])*.3,0,1); A.col[s]=cmix(A.col[s],(.02,.016,.012),d*.6)
