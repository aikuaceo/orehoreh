"""병사 법선 뽑기.  python normals.py [-j 3] id …   (없으면 자주 나오는 순서로 모두)
색 그림(build.py)과 똑같은 모형·자세·카메라로 한 번 더 그려, 도트마다 평균 법선·재료·깊이를 art/g1_depth/n/raw/<id>.z(pickle+zlib) 로 남긴다.
색 원판(art/g1soldiers/sheets/<id>.png)의 윤곽과 도트 하나까지 맞는지 칸마다 견준다. 게임 파일은 tools/g1/normals_pack.py 가 만든다.
담는 값: n (칸,64,64,3 int8, 카메라 기준 x 오른쪽·y 위·z 보는 쪽, ±127) · m 재료(0 천, 1 살, 2 가죽·칠, 3 쇠) · g 묶음 번호 · z 깊이(×4 int8) · on 색 그림의 불투명"""
import sys, os, json, time, zlib, pickle
import numpy as np
from PIL import Image
from units import *; import style, pack
from core import *
from make import tilt_frames
HERE=os.path.dirname(os.path.abspath(__file__)); RAW=os.path.abspath(HERE+'/../../../art/g1_depth/n/raw'); COLS=16; PAD=16
METAL=set('helm steel blade gunm brass nkhelm nkgun ushelm ukhelm rim nkrim usrim ukrim navyh navyr silver tube canteen shell'.split()); SHINY=set('web boot wood leather black nkwood ukweb gren pod radio crate snowh snowr gat tankcap'.split())
def mclass(name): return 1 if name.startswith('skin') else 3 if name in METAL else 2 if name in SHINY else 0      # 1 살, 2 가죽·칠한 나무, 3 쇠, 0 천
def shoot_n(m,p,i):
    """core.shoot 와 같은 셈을 병사가 차지하는 네모 안에서만 한다(그늘 셈은 뺀다). 결과는 96x96 칸(둘레 16칸 여유)"""
    fr=tilt_frames(p.frames()); Rv=view(YAW[i]); HV=view(YAW[i],HEAD_ELEV); sn=snaps(fr,Rv); VV=[];NN=[];FF=[];SS=[];k=0
    for b,(V,N,F,sid) in m.baked().items():
        f=fr.get(b)
        if f is None: continue
        Q=HV if b in TILT else Rv; R=Q@f[0]; o=sn.get(b,sn['*']); VV.append(V@R.T+Rv@f[1]+np.array([o[0],o[1],0])); NN.append(N@R.T); FF.append(F+k); SS.append(sid); k+=len(V)
    V=np.concatenate(VV); N=np.concatenate(NN); F=np.ascontiguousarray(np.concatenate(FF),np.int32); sid=np.ascontiguousarray(np.concatenate(SS),np.uint16); C=CELL+2*PAD
    X=AX+PAD+V[:,0]; Y=AY+PAD-V[:,1]; x0=max(0,int(np.floor(X.min()))-1); y0=max(0,int(np.floor(Y.min()))-1); w=min(C,int(np.ceil(X.max()))+1)-x0; h=min(C,int(np.ceil(Y.max()))+1)-y0
    scr=np.ascontiguousarray(np.stack([(X-x0)*S,(Y-y0)*S,V[:,2]],1),np.float32); A=np.ascontiguousarray(np.concatenate([N,np.zeros_like(N)],1),np.float32); q=w*S*h*S; Z=np.full(q,-1e9,np.float32); AB=np.zeros(q*6,np.float32); I=np.zeros(q,np.uint16)
    L.raster(w*S,h*S,scr,A.ctypes.data,len(F),F,sid,Z,AB.ctypes.data,I); ns=len(m.surfs); wgt=np.array([1]+[s.w for s in m.surfs[1:]],np.float32); cov=np.array([9]+[s.cov for s in m.surfs[1:]],np.float32); n=w*h
    oi=np.zeros(n,np.uint16);on=np.zeros(n*3,np.float32);oz=np.full(n,-1e9,np.float32);osh=np.zeros(n,np.float32);oc=np.zeros(n,np.float32); RED(S,w,h,I,Z,AB,None,8,8,1.3,wgt,cov,ns,oi,on,oz,osh,oc)
    b=dict(id=np.zeros((C,C),np.uint16),n=np.zeros((C,C,3),np.float32),z=np.full((C,C),-1e9,np.float32),sh=np.zeros((C,C),np.float32)); r=np.s_[y0:y0+h,x0:x0+w]; b['id'][r]=oi.reshape(h,w); b['n'][r]=on.reshape(h,w,3); b['z'][r]=oz.reshape(h,w); return style.tidy(b,m)
RED=C.CFUNCTYPE(None,C.c_int,C.c_int,C.c_int,up,fp,fp,C.c_void_p,C.c_int,C.c_int,C.c_float,fp,fp,C.c_int,up,fp,fp,fp,fp)(('reduce',L))
def fit(on,m=1):
    ys=np.nonzero(on.any(1))[0]; xs=np.nonzero(on.any(0))[0]; f=lambda a,b:(PAD+m-a) if a<PAD+m else (PAD+CELL-1-m-b) if b>PAD+CELL-1-m else 0
    return f(xs[0],xs[-1]),f(ys[0],ys[-1])
def grow(on):
    o=on.copy(); o[1:]|=on[:-1]; o[:-1]|=on[1:]; o[:,1:]|=on[:,:-1]; o[:,:-1]|=on[:,1:]; return o
def cell_of(u,p,i,ref):
    """한 장면의 법선 칸. ref = 색 원판의 같은 칸 알파"""
    b=shoot_n(u.m,p,i); on=b['id']>0; dx,dy=fit(grow(on)); best=None
    for ex,ey in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)]:      # 얼굴 도장이 윤곽을 한 도트 넓힌 장면은 옮긴 거리가 다를 수 있다
        y0,x0=PAD-dy-ey,PAD-dx-ex; o=grow(on)[y0:y0+CELL,x0:x0+CELL]; e=int((o!=ref).sum())
        if best is None or e<best[0]: best=(e,y0,x0)
        if e==0: break
    e,y0,x0=best; s=np.s_[y0:y0+CELL,x0:x0+CELL]; return {k:b[k][s] for k in ('id','n','z')},e
def bake_n(id,only=None):
    u=get(id); sh=np.array(Image.open(f'{pack.MAST}/{id}.png').convert('RGBA'))[...,3]>0; S=u.m.surfs
    mc=np.array([0]+[mclass(s.mat) for s in S[1:]],np.uint8); gr=np.array([0]+[s.grp for s in S[1:]],np.uint8); L=[]; bad=[]
    jobs=[(a,i,p) for a,(f,n,fps,loop) in u.A.items() for i in range(5) for p in f(i,u.H)]; J=json.load(open(pack.MAST+'/index.json'))[id]
    if any('mir' in a for a in J['anims'].values()): jobs+=[(a,i,p) for a,(f,n,fps,loop) in u.A.items() for i in (1,2,3) for p in f(i,u.H)]
    order=[]                                                                   # 칸 번호는 index.json 의 start/mir 를 따른다
    for a,(f,n,fps,loop) in u.A.items():
        d=J['anims'][a]; order+=[(d['start']+i*n+j) for i in range(5) for j in range(n)]
    for a,(f,n,fps,loop) in u.A.items():
        d=J['anims'][a]
        if 'mir' in d: order+=[(d['mir']+(i-1)*n+j) for i in (1,2,3) for j in range(n)]
    N=max(order)+1; O=dict(n=np.zeros((N,CELL,CELL,3),np.int8),m=np.zeros((N,CELL,CELL),np.uint8),g=np.zeros((N,CELL,CELL),np.uint8),z=np.zeros((N,CELL,CELL),np.int8),on=np.zeros((N,CELL,CELL),bool)); seen={}
    for k,(a,i,p) in zip(order,jobs):
        if only and a not in only: continue
        y,x=divmod(k,COLS); ref=sh[y*CELL:(y+1)*CELL,x*CELL:(x+1)*CELL]; b,e=cell_of(u,p,i,ref); bad.append(e); on=b['id']>0; v=b['n']/np.maximum(np.linalg.norm(b['n'],axis=-1,keepdims=True),1e-6)
        O['n'][k]=np.round(v*127*on[...,None]).astype(np.int8); O['m'][k]=mc[b['id']]; O['g'][k]=gr[b['id']]; O['z'][k]=np.clip(np.round(np.where(on,b['z'],0)*4),-127,127).astype(np.int8); O['on'][k]=ref
    return O,np.array(bad),sorted({s.mat for s in S[1:]})
# 자주 나오는 순서
FIRST='rok_rifle rok_bar rok_scout nk_rifle nk_smg nk_mg nk_officer pva_rifle pva_smg pva_mg us_rifle us_mg rok_officer rok_mg rok_mortar rok_at rok_engineer rok_medic porter pva_grenadier pva_officer pva_bugler nk_at nk_crew rokw_rifle rokw_bar rokw_scout rokw_officer rokw_mg rokw_mortar pvas_rifle pvas_smg pvas_mg civ_man civ_woman civ_child civ_elder civ_granny us_officer us_medic'.split()
def main(id):
    p=f'{RAW}/{id}.z'
    if os.path.exists(p) and '-f' not in sys.argv: return id,0,0,0
    try: os.close(os.open(p+'.lock',os.O_CREAT|os.O_EXCL))                    # 여러 줄이 같이 돌 때 같은 사람을 두 번 굽지 않는다
    except FileExistsError:
        if time.time()-os.path.getmtime(p+'.lock')<900: return id,0,0,0
    t=time.time(); O,bad,ms=bake_n(id); open(p+'.tmp','wb').write(zlib.compress(pickle.dumps(O,4),1)); os.replace(p+'.tmp',p); os.remove(p+'.lock'); r=(id,len(bad),int((bad>0).sum()),int(bad.max()),'%.1fs'%(time.time()-t)); print(*r,flush=True); return r
if __name__=='__main__':
    a=[q for q in sys.argv[1:] if q!='-f']; j=1
    if '-j' in a: k=a.index('-j'); j=int(a[k+1]); del a[k:k+2]
    if '--mats' in a:
        S={}
        for id in U:
            for s in get(id).m.surfs[1:]: S.setdefault(s.mat,mclass(s.mat))
        print(sorted(S.items(),key=lambda q:q[1])); sys.exit()
    os.makedirs(RAW,exist_ok=True); ids=a or FIRST+[i for i in U if i not in FIRST]
    if '--only' in ids: ids.remove('--only')
    elif os.path.exists(RAW+'/more'): ids+=[i for i in FIRST+[i for i in U if i not in FIRST] if i not in ids]
    if j>1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(j) as ex: list(ex.map(main,ids))
    else:
        for id in ids:
            if '--only' not in sys.argv and os.path.exists(RAW+'/../errands.sh'): os.system(RAW+'/../errands.sh')           # 긴 줄에서 얻은 자리: 병사 사이사이에 짧은 일을 끼워 넣는다
            main(id)
