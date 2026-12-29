"""법선 그림의 부호: 방향 63 × 재료 4 → 한 도트에 한 바이트(0 = 법선 없음). 표(LUT)는 g1/js/render/normals.js 와 같은 식으로 만든다."""
import numpy as np
RINGS=((1,0.),(7,21.),(13,42.),(18,62.),(24,80.))                 # (개수, 기울기 도) 합 63. 가운데가 보는 쪽
def dirs():
    o=[]
    for n,t in RINGS:
        for k in range(n):
            a=2*np.pi*k/n; o.append((np.sin(np.radians(t))*np.cos(a),np.sin(np.radians(t))*np.sin(a),np.cos(np.radians(t))))
    return np.array(o)
D=dirs(); ND=len(D); assert ND==63
def q_dir(n):
    """n (…,3) 단위 법선 → 방향 번호 0..62"""
    s=n.shape[:-1]; return (n.reshape(-1,3).astype(np.float32)@D.T.astype(np.float32)).argmax(1).reshape(s).astype(np.uint8)
def to_rgb(d,m,on):
    """방향·재료 → RGB(여유를 두어 1~2 만큼 틀려도 같은 번호로 읽힌다). R = 방향*4+2, G = 재료*64+32, 없으면 0"""
    r=np.zeros(d.shape+(3,),np.uint8); r[...,0]=np.where(on,d.astype(int)*4+2,0); r[...,1]=np.where(on,m.astype(int)*64+32,0); return r
def from_rgb(a): on=a[...,1]>15; return (a[...,0]>>2).astype(np.uint8),(a[...,1]>>6).astype(np.uint8),on
def shift(a,dy,dx,fill=0):
    r=np.full_like(a,fill); h,w=a.shape[-2:] if a.ndim==3 else a.shape[1:3]; r[:,max(dy,0):h+min(dy,0),max(dx,0):w+min(dx,0)]=a[:,max(-dy,0):h+min(-dy,0),max(-dx,0):w+min(-dx,0)]; return r
N8=[(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx]; N4=((1,0),(0,1),(-1,0),(0,-1))
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
def smooth(n,g,k=2.,it=1):
    """같은 묶음(옷, 철모 …) 안에서만 고르게: 작은 주머니와 끈이 만드는 잔 얼룩을 없앤다"""
    on=g>0
    for _ in range(it):
        a=n*k
        for dy,dx in N8: m=(shift(g,dy,dx)==g)&on; a=a+np.where(m[...,None],shift(n,dy,dx),0)
        n=np.where(on[...,None],nrm(a),0)
    return n
def rim(n,g,on,z=.30):
    """테두리(색 그림의 바깥 선)는 바깥을 본다. 도장으로 찍힌 도트(눈썹 같은 것)도 이웃을 따른다"""
    body=g>0; out=on&~body; a=np.zeros(n.shape,np.float32); f=body.astype(np.float32)
    for dy in (-2,-1,0,1,2):
        for dx in (-2,-1,0,1,2):
            if dy or dx: w=1./(dy*dy+dx*dx); s=shift(f,dy,dx); a[...,0]+=s*dx*w; a[...,1]-=s*dy*w          # dx: 몸이 왼쪽에 있으면 +x 가 바깥
    a[...,2]=0; a=nrm(a)*np.sqrt(1-z*z); a[...,2]=z; return np.where(out[...,None],nrm(a),n)
def orphans(d,m,on,it=2):
    """둘레 넷과 모두 다른 외톨이 방향은 이웃 가운데 가장 가까운 것으로(점점이 튀는 얼룩을 없애고 파일도 줄인다)"""
    for _ in range(it):
        nb=[np.where(shift(on,dy,dx,False)&(shift(m,dy,dx)==m),shift(d,dy,dx),255) for dy,dx in N4]; B=np.stack(nb,-1); same=(B==d[...,None]).any(-1); v=(B<255).sum(-1); lone=on&~same&(v>=2); C=D@D.T; C=np.vstack([np.hstack([C,np.full((63,193),-9.)]),np.full((193,256),-9.)]); s=C[d[...,None].astype(int),B.astype(int)]; b=np.take_along_axis(B,s.argmax(-1)[...,None],-1)[...,0]; d=np.where(lone&(s.max(-1)>.2),b,d)
    return d
def half(n,m,on):
    """2x2 → 1. 색 그림이 있는 도트만 평균"""
    c,h,w=on.shape; f=lambda a:a.reshape(c,h//2,2,w//2,2,*a.shape[3:]); o=f(on); s=(f(n)*o[...,None]).sum((2,4)); k=o.sum((2,4))>0; M=f(m); best=np.zeros(k.shape,np.uint8); bw=np.zeros(k.shape,int)
    for q in range(4): cc=((M==q)&o).sum((2,4)); u=cc>bw; best[u]=q; bw=np.maximum(bw,cc)
    return nrm(s),best,k
def facet(n,m,on,lam=.04,it=5):
    """조각칼로 깎은 듯한 면으로: 이웃과 같은 방향이면 상을 주어(λ) 작은 얼룩을 큰 면으로 모은다. 경계는 실제 모양이 크게 꺾이는 곳에만 남고, 파일도 작아진다"""
    n=n.astype(np.float32); d=q_dir(n); d[~on]=255; DD=np.vstack([D,np.full((193,3),-9.)]).astype(np.float32); c,h,w=on.shape; own=d.copy(); par=(np.add.outer(np.arange(h),np.arange(w))&1).astype(bool)
    for t in range(it*2):
        nb=[np.where(shift(m,dy,dx,9)==m,shift(d,dy,dx,255),255) for dy,dx in N8]; P=np.stack(nb,-1); W=np.array([1. if dy==0 or dx==0 else .5 for dy,dx in N8],np.float32)
        cand=np.stack([own,d]+[nb[i] for i,(dy,dx) in enumerate(N8) if dy==0 or dx==0],-1); E=[]
        for k in range(cand.shape[-1]): l=cand[...,k]; E.append(1-(n*DD[l]).sum(-1)-lam*((P==l[...,None])*W).sum(-1))
        b=np.take_along_axis(cand,np.stack(E,-1).argmin(-1)[...,None],-1)[...,0]; u=on&(par==bool(t&1))&(b<255); d=np.where(u,b,d)
    return np.where(on,d,0).astype(np.uint8)
def even(m,on,it=2):
    """재료도 외톨이 점은 둘레의 다수를 따른다"""
    for _ in range(it):
        c=np.stack([sum((shift(m,dy,dx,9)==q)&shift(on,dy,dx,False) for dy,dx in N4) for q in range(4)],-1); s=np.take_along_axis(c,m[...,None].astype(int),-1)[...,0]; m=np.where(on&(s<=1)&(c.max(-1)>=3),c.argmax(-1),m).astype(np.uint8)
    return m
def fill(a,on,mode='v'):
    """그림 밖은 어차피 안 보인다: 이웃 값으로 채워 파일을 줄인다. v: 위(없으면 아래)의 값을 잇는다, h: 옆의 값을 잇는다"""
    a=a.copy(); k=on.copy(); ax=1 if mode=='v' else 2; n=a.shape[ax]; ix=lambda i:(slice(None),i) if ax==1 else (slice(None),slice(None),i)
    for r in (range(1,n),range(n-2,-1,-1)):
        for i in r: p=ix(i-1 if r.step==1 else i+1); q=ix(i); u=~k[q]&k[p]; a[q]=np.where(u,a[p],a[q]); k[q]|=u
    if mode=='v': return fill(a,k,'h')
    return a
def calm(n,g,m,sm=3,skin=.5,skin_mat=1):
    """빛은 큰 덩어리만 말한다: 잔주름은 이미 색으로 칠해져 있으니 법선에서는 지운다. 살(얼굴·손)은 보는 쪽으로 눕혀 얼굴이 반으로 갈라지지 않게 한다"""
    n=smooth(n,g,1.,sm) if sm else n
    if skin<1:
        k=(m==skin_mat)&(g>0); f=(shift(g,0,0)>0); a=n.copy(); w=np.ones(g.shape,np.float32)
        for _ in range(3):                                          # 얼굴은 한 덩어리로 더 고르게
            b=a.copy()
            for dy,dx in N8: b=b+np.where((shift(k,dy,dx,False)&k)[...,None],shift(a,dy,dx),0)
            a=np.where(k[...,None],nrm(b),a)
        a=a*np.array([skin,skin,1.],np.float32); n=np.where(k[...,None],nrm(a),n)
    return n
# ── 빠른 셈(C). 위의 smooth·rim·facet 과 같은 일을 한다 ──
import ctypes as _c, os as _o, subprocess as _s
_H=_o.path.dirname(_o.path.abspath(__file__)); _L=_H+'/libnrm.so'
if not _o.path.exists(_L) or _o.path.getmtime(_L)<_o.path.getmtime(_H+'/normals_c.c'): _s.run(['gcc','-O3','-march=x86-64-v3','-shared','-fPIC','-o',_L,_H+'/normals_c.c','-lm'],check=True)
_L=_c.CDLL(_L); _p=lambda a:a.ctypes.data_as(_c.c_void_p); _f=lambda n:np.ascontiguousarray(n,np.float32); _u=lambda a:np.ascontiguousarray(a,np.uint8); _D=_f(D)
def smooth(n,g,k=2.,it=1): n=_f(n).copy(); g=_u(g); _L.smooth(_p(n),_p(g),*g.shape,_c.c_float(k),it); return n
def rim(n,g,on,z=.30): n=_f(n).copy(); g=_u(g); on=_u(on); _L.rim(_p(n),_p(g),_p(on),*g.shape,_c.c_float(z)); return n
def facet(n,m,on,lam=.04,it=4): n=_f(n); m=_u(m); on=_u(on); d=np.zeros(on.shape,np.uint8); _L.facet(_p(n),_p(m),_p(on),_p(d),*on.shape,_p(_D),63,_c.c_float(lam),it); return d
def calm(n,g,m,sm=3,skin=.5,skin_mat=1):
    """빛은 큰 덩어리만 말한다: 잔주름은 이미 색으로 칠해져 있으니 법선에서는 지운다. 살(얼굴·손)은 더 고르게 하고 보는 쪽으로 눕혀 얼굴이 반으로 갈라지지 않게 한다"""
    n=smooth(n,g,1.,sm) if sm else _f(n).copy()
    if skin<1: k=((m==skin_mat)&(g>0)); a=smooth(np.where(k[...,None],n,0),k.astype(np.uint8),1.,4); a=nrm(a*np.array([skin,skin,1.],np.float32)); n=np.where(k[...,None],a,n)
    return n
