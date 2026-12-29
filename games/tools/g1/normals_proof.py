"""법선 시험 그림: 병사 서른, 전차 하나, 나무 셋을 왼쪽 볕 · 오른쪽 볕 · 오른쪽 아래 불로 비춘다(셰이더 g1/js/render/light.js 의 SPR2 와 같은 식, 네 단).
  python normals_proof.py <나갈 png> [--lam .04] [--full] [--flat] [--amt 1.0] [--un 0..1]
  --flat 법선 없이 윤곽만 부풀린 것(지금 쓰는 puff)  --un 그림에 이미 칠해진 볕을 얼마나 덜어 낼지  --amt 해의 몫 곱"""
import sys, os, json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import numpy as np; from PIL import Image; from normals_pack import *
def arg(k,d): return type(d)(sys.argv[sys.argv.index(k)+1]) if k in sys.argv else d
UI=json.load(open(G+'/g1/assets/units/index.json')); PI=json.load(open(G+'/g1/assets/props/index.json')); VI=json.load(open(G+'/g1/assets/vehicles/index.json')); _S={}
def sheet(p):
    if p not in _S: _S[p]=np.asarray(Image.open(f'{G}/g1/assets/{p}').convert('RGBA')).astype(np.float32)/255
    return _S[p]
def up(a): return a.repeat(2,0).repeat(2,1)
def upn(N,m,k,face=1.):
    """절반 크기 법선 → 제 크기. g1/js/render/normals.js 의 load() 와 같은 셈: 같은 재료의 이웃하고만 9:3:3:1 로 잇는다"""
    h,w=k.shape; O=np.zeros((h*2,w*2,3),np.float32); t=np.pad(N,((1,1),(1,1),(0,0))); q=np.pad(np.where(k,m,9),1,constant_values=9); c=q[1:-1,1:-1]
    for y in (0,1):
        for x in (0,1):
            dy,dx=(1 if y else -1),(1 if x else -1); a=N*9.
            for oy,ox,f in ((0,dx,3.),(dy,0,3.),(dy,dx,1.)): s=np.s_[1+oy:1+oy+h,1+ox:1+ox+w]; a=a+t[s]*f*((q[s]==c)&k)[...,None]
            if face<1: a[...,:2]*=np.where(m==1,face,1.)[...,None]
            O[y::2,x::2]=np.where(k[...,None],a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-6),0)
    return O
SM,SK=5,.3
def code(n,g,on,m,lam,full,soldier=False):
    """날것 법선 한 칸 → 게임에서 읽히는 그대로의 법선(양자화, 절반 크기)"""
    n=n[None].astype(np.float32)/127; g=g[None]; on=on[None]; m=m[None].copy(); h,w=on.shape[1:]; py,px=h%2,w%2
    if py or px: n=np.pad(n,((0,0),(0,py),(0,px),(0,0))); g=np.pad(g,((0,0),(0,py),(0,px))); on=np.pad(on,((0,0),(0,py),(0,px))); m=np.pad(m,((0,0),(0,py),(0,px)))
    n=calm(n,g,m,SM,SK) if soldier else smooth(n,g,1.,SM); n=rim(n,g,on); m[on&(g==0)]=0; k=on
    if not full: n,m,k=half(n,m,on)
    d=facet(n,m,k,lam,3) if lam else orphans(q_dir(n),m,k); N=D[d]*k[...,None]; return (N[0][:h,:w],m[0][:h,:w]) if full else (upn(N[0].astype(np.float32),m[0],k[0],.35)[:h,:w],up(m[0])[:h,:w])
class Item: pass
def unit(id,an,dr,fr,x,y,mir=False,lam=0,full=False):
    d=UI[id]; a=d['anims'][an]; base=min(v['start'] for v in d['anims'].values()); i=a['start']+dr*a['n']+fr; q=Item(); W=d['cols']; r,c=divmod(i,W); im=sheet(d['png'])[r*64:r*64+64,c*64:c*64+64]; o=_R.setdefault(id,None) or _R.__setitem__(id,load(id)) or _R[id]; j=i-base
    q.im=im; q.n,q.m=code(o['n'][j],o['g'][j],o['on'][j],o['m'][j],lam,full,True); q.ax,q.ay=d['anchor']; q.x=x; q.y=y; q.lit=False
    q.mir=mir
    if mir: q.im=im[:,::-1]; q.n=q.n[:,::-1]*[-1,1,1]; q.m=q.m[:,::-1]; q.ax=64-q.ax
    return q
_R={}
def prop(id,x,y,lam=0,full=False):
    d=PI[id]; rx,ry,w,h=d['rect']; q=Item(); q.im=sheet(d['png'])[ry:ry+h,rx:rx+w]; NN,MM,GG,on=load('p_'+id)[0]; al=q.im[...,3]>.5
    if on.shape!=al.shape or (on!=al).sum()>40: print('어긋남',id,on.shape,al.shape,(on!=al).sum() if on.shape==al.shape else '')
    q.n,q.m=viaput(NN,MM,GG,rx,ry,PSM,PLAM,is_tree(MM,GG)); q.ax,q.ay=d['anchor']; q.x=x; q.y=y; return q
def viaput(NN,MM,GG,x,y,sm,lam,leaf=False):
    """게임 파일에 담기는 것과 똑같이 줄였다가 셰이더처럼 되읽는다"""
    h,w=GG.shape; S=np.zeros((h//2+2,w//2+2,3),np.uint8); put(S,x&1,y&1,NN,MM,GG,sm,lam,leaf); d,m,k=from_rgb(S); N=(D[d]*k[...,None]).astype(np.float32); return upn(N,m,k)[y&1:,x&1:][:h,:w],up(m)[y&1:,x&1:][:h,:w]
def tank(id,k,x,y,lam=0,full=False,tk=None):
    d=VI[id]; cw,ch=d['cell']; at=d.get('at') or [0,0]; o=load('v_'+id if os.path.exists(f'{RAW}/v_{id}.z') else f'v_{id}_part'); r=[]
    for part in ('hull','turret'):
        if part not in o: continue
        kk=k if part=='hull' or tk is None else tk; c=d['parts'][part]['start']+kk; yy,xx=divmod(c,d['cols']); q=Item(); q.im=sheet(d['png'])[at[1]+yy*ch:at[1]+yy*ch+ch,at[0]+xx*cw:at[0]+xx*cw+cw]; NN,MM,GG,on=o[part][kk%len(o[part])]; q.n,q.m=viaput(NN,MM,GG,at[0]+xx*cw,at[1]+yy*ch,1,.05); q.ax,q.ay=d['anchor']; q.x=x; q.y=y; q.big=part=='turret'; r.append(q)
    return r
def compose(items,W,H,ground):
    C=ground.copy(); N=np.zeros((H,W,3),np.float32); M=np.full((H,W),-1); UP=np.zeros((H,W),np.float32); A=np.zeros((H,W),np.float32); MI=np.ones((H,W),np.float32); yy,xx=np.mgrid[0:H,0:W]
    for q in sorted(items,key=lambda q:q.y):                                # 바닥 그늘(자리를 땅에 붙이려고)
        w=q.im.shape[1]*.2; C*=(1-.34*(((xx-q.x-4)/w)**2+((yy-q.y-1)/(w*.42))**2<1))[...,None]
    for i,q in enumerate(sorted(items,key=lambda q:q.y)):
        h,w=q.im.shape[:2]; x0,y0=q.x-q.ax,q.y-q.ay; a,b,c,d=max(0,y0),min(H,y0+h),max(0,x0),min(W,x0+w)
        if a>=b or c>=d: continue
        im=q.im[a-y0:b-y0,c-x0:d-x0]; al=im[...,3:4]; s=np.s_[a:b,c:d]; C[s]=C[s]*(1-al)+im[...,:3]*al; o=al[...,0]>.5; N[s]=np.where(o[...,None],q.n[a-y0:b-y0,c-x0:d-x0],N[s]); M[s]=np.where(o,q.m[a-y0:b-y0,c-x0:d-x0],M[s]); UP[s]=np.where(o,np.maximum(0,q.y-yy[s]),UP[s]); A[s]=np.where(o,i+1,A[s]); MI[s]=np.where(o,-1. if getattr(q,'mir',False) else 1.,MI[s])
    return C,N,M,UP,A,MI
def nm(v): v=np.array(v,np.float32); return v/np.linalg.norm(v)
def suncam(s): w=nm([-s[0],s[1],1.]); return np.array([w[0],(w[1]+w[2])*.70711,(w[2]-w[1])*.70711])
def q4(d): return np.floor(np.clip(d,0,1)*3.99)/3
def light(sc,sun,k,sw,shc,amb=(1,1,1),fire=None,un=0.,amt=1.,rim_=.3):
    C,N,M,UP,A,_=sc; H,W=A.shape; on=A>0; Ls=suncam(sun); q=q4(N@Ls*1.10+.16); sw=np.array(sw); amb=np.array(amb,np.float32); k=k*amt
    L=np.ones((H,W,3),np.float32)*amb; B=L*np.where(on[...,None],(np.array([.90,.94,1.06])*(1-q[...,None])+sw*q[...,None])*(1+k*(q[...,None]*1.42-.56))*(.80+.25*np.clip(UP/20,0,1))[...,None],1)
    if un: t=N[...,0]*-.47*sc[5]+N[...,1]*.60+N[...,2]*.64; away=1-np.maximum(0,Ls[0]*-.47*sc[5]+Ls[1]*.60+Ls[2]*.64); g=1+un*away*(.24-.52*np.clip(t,0,1)); C=np.where(on[...,None],np.clip(C*g[...,None],0,1),C)       # 칠해진 볕 덜기
    sh=lambda a,dy,dx: np.roll(np.roll(a,dy,0),dx,1); lx,ly=int(round(Ls[0]*1.35)),int(round(-Ls[1]*1.35)); rs=on&(sh(A,-ly,-lx)!=A); rim=amb*sw*(rs*rim_*.5)[...,None]; OUT=B
    if fire is not None:
        fx,fy,fr,fc,fk=fire; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); by=yy+np.where(on,UP,0); dx,dy=fx-xx,(fy-by)*1.3; r=np.hypot(dx,dy)+1e-3; fall=np.clip(1-r/fr,0,1)**1.6*fk; Dd=np.array(fc)*fall[...,None]; gx,gy=dx/r,-dy/r; Ld=np.stack([gx,(.5-gy)*.70711,(.5+gy)*.70711],-1); Ld/=np.linalg.norm(Ld,axis=-1,keepdims=True)
        ql=q4((N*Ld).sum(-1)*1.12+.10); el=np.clip(Dd@np.array([.5,.5,.5]),0,1); vz=np.clip(fall*6,0,1); o=on[...,None]; Dl=Dd*(1+(.34+1.46*ql-1)*vz)[...,None]; B2=B*(1-(1-np.array([.80,.85,.97]))*(vz*el*(1-np.minimum(1,ql*1.5)))[...,None]); lv=nm; rl=np.zeros((H,W),bool)
        for ox in (-1,0,1):
            for oy in (-1,0,1): s=(np.round(gx*1.35)==ox)&(np.round(-gy*1.35)==oy); rl|=s&(sh(A,-oy,-ox)!=A)
        rim=rim+Dl*(rl&on)[...,None]*.40*vz[...,None]; sp=np.array([0,.35,.55,1.])[np.clip(M,0,3)]*np.maximum(0,ql-.6)*.6; OUT=np.where(o,B2+Dl+Dl*sp[...,None],B+Dd)
    c=C*OUT; c=c+rim*(.35+1.3*c.mean(-1,keepdims=True)); return np.clip(c,0,.92)
def scene(lam=0,full=False,W=420,H=170):
    rng=np.random.default_rng(3); g=np.ones((H,W,3),np.float32)*[.36,.37,.235]; t=rng.random((H//2,W//2)); t=t.repeat(2,0).repeat(2,1); g*=np.where(t<.10,.93,np.where(t>.93,1.06,1))[...,None]; it=[]; ids=['rok_rifle','rok_bar','rok_scout','rok_rifle']; en=['nk_rifle','nk_smg','nk_mg','nk_rifle']
    an=[('run',3),('fire',1),('aim',0),('walk',2),('crouchfire',1),('idle',1),('throw',3),('reload',2),('run',6),('melee',2)]
    for i in range(16): a,f=an[(i*3)%10]; it.append(unit(ids[i%4],a,[2,1,2,3,2,1][i%6],f,26+(i%8)*25+rng.integers(-5,6),84+(i//8)*44+rng.integers(-10,11),False,lam,full))
    for i in range(14): a,f=an[(i*7+1)%10]; it.append(unit(en[i%4],a,[2,1,3,2,1][i%5],f,262+(i%7)*21+rng.integers(-5,6),92+(i//7)*48+rng.integers(-10,11),True,lam,full))
    it+=tank('t34',3 if True else 0,214,78,lam,full); it+=[prop('pine_a',42,64,lam,full),prop('broad_summer_a',378,62,lam,full),prop('pine_a',318,58,lam,full)]; return compose(it,W,H,g)
def flatten(sc):
    """진짜 법선 대신 윤곽을 부풀린 법선(지금 셰이더의 puff)"""
    C,N,M,UP,A,MI=sc; H,W=A.shape; f=lambda dy,dx:(np.roll(np.roll(A,-dy,0),-dx,1)==A).astype(np.float32); a=f(0,-2)+f(0,-5); b=f(0,2)+f(0,5); c=f(-2,0)+f(-5,0); d=f(2,0)+f(5,0); n=np.stack([(a-b)*.62,(d-c)*.5+.22,np.ones((H,W))],-1).astype(np.float32); return C,n/np.linalg.norm(n,axis=-1,keepdims=True),np.where(M>=0,1,M),UP,A,MI
def board(sc,un=0.,amt=1.):
    day=dict(k=.46,sw=(1.05,1.01,.94),shc=(.48,.56,.75)); r=[sc[0].clip(0,1),light(sc,(.58,.31),un=un,amt=amt,**day),light(sc,(-1.24,.44),k=.56,sw=(1.13,1.0,.87),shc=(.58,.54,.79),un=un,amt=amt,rim_=.5),light(sc,(.86,.50),k=.46,sw=(.98,1.02,1.12),shc=(.48,.58,.84),amb=(.42,.50,.72),fire=(300,176,190,(1.5,.86,.36),1.25),un=un,amt=amt,rim_=.9)]
    return np.concatenate(r,0)
if __name__=='__main__':
    sc=scene(arg('--lam',0.0),'--full' in sys.argv); sc=flatten(sc) if '--flat' in sys.argv else sc; b=board(sc,arg('--un',0.0),arg('--amt',1.0)); z=arg('--z',2); Image.fromarray((b*255).round().astype(np.uint8)).resize((b.shape[1]*z,b.shape[0]*z),0).save(sys.argv[1]); print(sys.argv[1])
