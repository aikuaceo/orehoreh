# 브라우저·Cycles 없이 모양을 빨리 보는 작은 그리기(numpy): z버퍼 + 그림자 + 화면 공간 그늘. 좌표는 무기 좌표(+Y 앞, +X 오른쪽, +Z 위)
import numpy as np, math
COL=dict(walnut=(.16,.07,.03),park=(.07,.072,.07),blue=(.025,.028,.035),bright=(.30,.30,.31),brass=(.55,.38,.15),leather=(.18,.08,.035),canvas=(.12,.115,.06),rubber=(.02,.02,.02),iron=(.10,.10,.10),paint=(.10,.12,.06),lens=(.02,.03,.10),cloth=(.6,.6,.58),black=(.01,.01,.01),olive=(.10,.11,.05),wood2=(.3,.2,.1),felt=(.2,.2,.12),lace=(.3,.2,.1),glove=(.14,.15,.075),sleeve=(.10,.11,.065),skin=(.42,.24,.16),grey=(.14,.16,.17),deck=(.12,.13,.13),steelw=(.35,.36,.36),red=(.35,.03,.02),white=(.7,.7,.66),paper=(.55,.50,.38))
MET=('park','blue','bright','brass','iron','steelw'); RO=dict(walnut=.42,park=.5,blue=.3,bright=.28,brass=.3,rubber=.7,lens=.05,paint=.55,olive=.6,grey=.5)
import os as _o,sys as _s; _s.path.insert(0,_o.path.dirname(_o.path.abspath(__file__))); import fast as F_
def raster(P,N,C,W,H,extra=None): return F_.zraster(P,W,H)
def render(p,n,mat,cam,W=900,H=600,sun=(-.45,-.25,.85),bg=(.36,.38,.40),back=None,ss=2):
    """p,n: (m,3,3). mat: 삼각형마다 재질 이름 배열. cam: dict(az,el,scale,at) 직교 또는 dict(pos,R,fov) 원근(R 행 = 오른쪽,위,뒤)"""
    W*=ss; H*=ss; p=np.asarray(p,np.float64); n=np.asarray(n,np.float64)
    if 'fov' in cam:
        R=np.array(cam['R'],float); q=(p-np.array(cam['pos']))@R.T; f=H/2/math.tan(math.radians(cam['fov'])/2); d=np.maximum(-q[...,2],1e-4); keep=(-q[...,2]>.02).all(1); p,n,q,d=p[keep],n[keep],q[keep],d[keep]; mat=np.asarray(mat)[keep]; S=np.stack([W/2+q[...,0]/d*f,H/2-q[...,1]/d*f,d],-1); vd=None; eye=np.array(cam['pos'],float)
    else:
        A,E=math.radians(cam['az']),math.radians(cam['el']); b=np.array([math.cos(E)*math.sin(A),-math.cos(E)*math.cos(A),math.sin(E)]); r=np.cross([0,0,1],b); r/=np.linalg.norm(r); u=np.cross(b,r); R=np.stack([r,u,b]); q=(p-np.array(cam['at']))@R.T; f=W/cam['scale']; S=np.stack([W/2+q[...,0]*f,H/2-q[...,1]*f,5-q[...,2]],-1); vd=b; eye=None; mat=np.asarray(mat)
    zb,ti,bc=raster(S,None,None,W,H); hit=ti>=0; t=ti[hit]; u,v=bc[hit][:,0],bc[hit][:,1]; w0=1-u-v
    if eye is not None: iz=1/S[...,2]; a0,a1,a2=w0*iz[t,0],u*iz[t,1],v*iz[t,2]; s_=a0+a1+a2; w0,u,v=a0/s_,a1/s_,a2/s_
    X=p[t,0]*w0[:,None]+p[t,1]*u[:,None]+p[t,2]*v[:,None]; N=n[t,0]*w0[:,None]+n[t,1]*u[:,None]+n[t,2]*v[:,None]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); V=np.tile(vd,(len(X),1)) if eye is None else eye-X; V/=np.linalg.norm(V,axis=1,keepdims=True); N=np.where(((N*V).sum(1)<0)[:,None],-N,N)
    L=np.array(sun,float); L/=np.linalg.norm(L); lr=np.cross([0,1,0],L); lr/=np.linalg.norm(lr); lu=np.cross(L,lr); LR=np.stack([lr,lu,L]); lp=p@LR.T; lo=lp.min((0,1)); hi=lp.max((0,1)); SR=1600; k=SR/max(hi[0]-lo[0],hi[1]-lo[1]); SP=np.stack([(lp[...,0]-lo[0])*k,(lp[...,1]-lo[1])*k,hi[2]-lp[...,2]],-1); sz,_,_=raster(SP,None,None,SR+1,SR+1); x=(X+N*.0012)@LR.T; sh=np.zeros(len(X))
    for ox in(-.7,.7):
        for oy in(-.7,.7): a=np.clip(((x[:,0]-lo[0])*k+ox).astype(int),0,SR); b_=np.clip(((x[:,1]-lo[1])*k+oy).astype(int),0,SR); sh+=((hi[2]-x[:,2])<sz[b_,a]+.0010)*.25
    base=np.array([COL.get(m,(.3,.3,.3)) for m in mat])[t]; ro=np.array([RO.get(m,.75) for m in mat])[t]; me=np.array([1. if m in MET else 0. for m in mat])[t]
    # 화면 공간 그늘
    ao=np.zeros((H,W)); Z=np.where(hit,zb,1e6); px=(f/np.where(hit,zb,1) if eye is not None else np.full((H,W),f)); rs=np.random.RandomState(1); ns=20
    yy,xx=np.nonzero(hit); zz=Z[hit]; acc=np.zeros(len(yy))
    for j in range(ns): a=j*2.39996; r=.018*math.sqrt((j+.5)/ns); dx=(math.cos(a)*r*px[hit]).astype(int); dy=(math.sin(a)*r*px[hit]).astype(int); z2=Z[np.clip(yy+dy,0,H-1),np.clip(xx+dx,0,W-1)]; dd=zz-z2; acc+=np.clip((dd-.0012)/.006,0,1)*(dd<.06)
    acc=1-acc/ns*1.15; nl=np.clip(N@L,0,1)*sh; sky=.5+.5*N[:,2]; amb=(np.array([.42,.45,.50])*sky[:,None]+np.array([.16,.14,.11])*(1-sky)[:,None]); Hf=L+V; Hf/=np.linalg.norm(Hf,axis=1,keepdims=True); a2=np.maximum(ro,.08)**4; nh=np.clip((N*Hf).sum(1),0,1); D=a2/(math.pi*((nh*nh)*(a2-1)+1)**2); F0=.04*(1-me)[:,None]+base*me[:,None]; Rf=2*(N*V).sum(1)[:,None]*N-V; e=np.clip(.5+.5*Rf[:,2]/np.maximum(ro,.15),0,1); env=np.array([.20,.18,.15])*(1-e)[:,None]+np.array([.75,.80,.88])*e[:,None]; nv=np.clip((N*V).sum(1),.02,1); fr=F0+(1-F0)*(((1-nv)**5)*(1-ro))[:,None]
    c=base*(1-me)[:,None]*(amb*1.1*acc[:,None]+np.array([1.,.95,.85])*(nl*2.0)[:,None])+fr*(env*(.35+.65*acc)[:,None]+np.array([1.,.95,.85])*np.clip(nl*D*.5,0,6)[:,None]); im=np.tile(np.array(bg,float)**2.2,(H,W,1)) if back is None else back; im[hit]=c; im=im/(im+.55)*1.35; im=np.clip(im,0,1)**(1/2.2); im=im.reshape(H//ss,ss,W//ss,ss,3).mean((1,3)); return (im*255).astype(np.uint8)
def parts_arrays(PARTS,skip=()):
    """Blender 부품들 → 삼각형 배열"""
    P=[];N=[];M=[];K=[]
    for o in PARTS:
        if o['node'] in skip: continue
        me=o.data; me.calc_loop_triangles(); m=len(me.loop_triangles); li=np.empty(m*3,np.int32); me.loop_triangles.foreach_get('loops',li); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); nr=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',nr); P.append(co.reshape(-1,3)[vi[li]].reshape(-1,3,3)); N.append(nr.reshape(-1,3)[li].reshape(-1,3,3)); M+= [o['mat']]*m; K+=[o['node']]*m
    return np.concatenate(P),np.concatenate(N),np.array(M),np.array(K)
if __name__=='__main__':   # python -I quick.py <모듈> <변형> <출력.png> [skip=node,node] az el scale x y z ...
    import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; import importlib; from PIL import Image
    a=sys.argv[1:]; t0=time.time(); sk=[x[5:].split(',') for x in a if x.startswith('skip=')]; sk=sk[0] if sk else ['wrap']; a=[x for x in a if not x.startswith('skip=')]; m=importlib.import_module(a[0]); m.build(a[1]) if a[1]!='-' else m.build()
    for o in PARTS: finish_part(o)
    n={}
    for o in PARTS: n[o['node']]=n.get(o['node'],0)+tris(o)
    print(n,sum(n.values()),'%.1fs'%(time.time()-t0),flush=True); big=sorted(((tris(o),o.name) for o in PARTS),reverse=True)[:14]; print(big); p,nn,mt,k=parts_arrays(PARTS,sk); np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../art/g2view/q_%s_%s.npz'%(a[0],a[1])),p=p,n=nn,m=mt,k=k); v=[float(x) for x in a[3:]]; im=[]; W=int(os.environ.get('W','1000')); H=int(W*float(os.environ.get('ASP','.55')))
    while len(v)>=6: im.append(render(p,nn,mt,dict(az=v[0],el=v[1],scale=v[2],at=v[3:6]),W,H)); v=v[6:]
    c=int(os.environ.get('COLS','1')); 
    while len(im)%c: im.append(np.zeros_like(im[0]))
    Image.fromarray(np.concatenate([np.concatenate(im[i:i+c],1) for i in range(0,len(im),c)],0)).save(a[2]); print('%.1fs'%(time.time()-t0))
