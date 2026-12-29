# fast.c 를 부르는 얇은 층. 없으면 스스로 컴파일한다
import os,ctypes as C,numpy as np,subprocess
H=os.path.dirname(os.path.abspath(__file__)); SO=os.path.abspath(os.path.join(H,'../../../art/g2view/bin/fast.so'))
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(H+'/fast.c'):
    os.makedirs(os.path.dirname(SO),exist_ok=True); subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fno-finite-math-only','-fopenmp','-shared','-fPIC','-o',SO+'.tmp',H+'/fast.c','-lm']); os.replace(SO+'.tmp',SO)
L=C.CDLL(SO); P=C.c_void_p
def f4(a): return np.ascontiguousarray(a,np.float32)
def i4(a): return np.ascontiguousarray(a,np.int32)
def p_(a): return a.ctypes.data_as(P)
L.pack.restype=C.c_float; L.bake_bevel.restype=C.c_long; L.bvh_new.restype=P
def noise3(v,Q,f,off): Q=f4(Q); o=np.empty(len(Q),np.float32); f=f4(f); off=f4(off); L.noise3(p_(v),v.shape[0],p_(Q),C.c_long(len(Q)),p_(f),p_(off),p_(o)); return o
def worley(q,jit): q=f4(q); a,b,c=[np.empty(len(q),np.float32) for _ in range(3)]; L.worley(p_(q),C.c_long(len(q)),C.c_float(jit),p_(a),p_(b),p_(c)); return a,b,c
def raster(uv,p,n,part,W,HH):
    uv,p,n,part=f4(uv),f4(p),f4(n),i4(part); a=np.full((HH,W),-1,np.int32); tr=np.full((HH,W),-1,np.int32); q=np.zeros((HH,W,3),np.float32); m=np.zeros((HH,W,3),np.float32); t=np.zeros((HH,W),np.float32); L.raster(len(uv),p_(uv),p_(p),p_(n),p_(part),W,HH,p_(a),p_(q),p_(m),p_(t),p_(tr)); return a,q,m,t,tr
class BVH:
    def __init__(s,p,n,part=None,grp=None): s.p,s.n=f4(p),f4(n); s.part=i4(np.zeros(len(p)) if part is None else part); s.grp=i4(np.zeros(int(s.part.max())+1) if grp is None else grp); s.h=P(L.bvh_new(len(s.p),p_(s.p),p_(s.n),p_(s.part),p_(s.grp)))
    def ao(s,Q,N,part,K,wide,fine,edge,seed=1): Q,N,part=f4(Q),f4(N),i4(part); o=np.empty((len(Q),3),np.float32); L.bake_ao(s.h,C.c_long(len(Q)),p_(Q),p_(N),p_(part),K,C.c_float(wide),C.c_float(fine),C.c_float(edge),C.c_uint32(seed),p_(o)); return o
    def bevel(s,Q,N,part,tri,E,Ep,K,R,seed=1): Q,N,part,tri,E,Ep=f4(Q),f4(N),i4(part),i4(tri),f4(E),i4(Ep); o=np.empty((len(Q),3),np.float32); s.near=L.bake_bevel(s.h,C.c_long(len(Q)),p_(Q),p_(N),p_(part),p_(tri),len(E),p_(E),p_(Ep),K,C.c_float(R),C.c_uint32(seed),p_(o)); return o
    def dist(s,Q,maxd): Q=f4(Q); o=np.empty(len(Q),np.float32); L.dist(s.h,C.c_long(len(Q)),p_(Q),C.c_float(maxd),p_(o)); return o
    def __del__(s):
        try: L.bvh_free(s.h)
        except Exception: pass
def winding(T,Q): T,Q=f4(T),f4(Q); o=np.empty(len(Q),np.float32); L.winding(len(T),p_(T),C.c_long(len(Q)),p_(Q),p_(o)); return o
def zraster(S,W,HH): S=f4(S); z=np.full((HH,W),1e9,np.float32); t=np.full((HH,W),-1,np.int32); b=np.zeros((HH,W,2),np.float32); L.zraster(len(S),p_(S),W,HH,p_(z),p_(t),p_(b)); return z,t,b
def hard_edges(z,deg=2.5):
    """이웃한 두 면의 법선이 끊긴 모서리 (m,6), 부품 번호"""
    v=z['vid'].astype(np.int64); p,n=z['p'],z['n']; I=[(0,1),(1,2),(2,0)]; a=np.concatenate([v[:,i] for i,j in I]); b=np.concatenate([v[:,j] for i,j in I]); pa=np.concatenate([p[:,i] for i,j in I]); pb=np.concatenate([p[:,j] for i,j in I]); na=np.concatenate([n[:,i] for i,j in I]); nb=np.concatenate([n[:,j] for i,j in I]); part=np.tile(z['part'],3); sw=a>b; a2=np.where(sw,b,a); b2=np.where(sw,a,b); n1=np.where(sw[:,None],nb,na); n2=np.where(sw[:,None],na,nb); k=a2*(int(v.max())+1)+b2; o=np.argsort(k,kind='stable'); k=k[o]; same=k[1:]==k[:-1]; i,j=o[:-1][same],o[1:][same]; c=math_cos(deg); h=((n1[i]*n1[j]).sum(1)<c)|((n2[i]*n2[j]).sum(1)<c); i=i[h]; return np.concatenate([pa[i],pb[i]],1),part[i]
def math_cos(d): return float(np.cos(np.radians(d)))
def islands(uv,part):
    """삼각형 (T,3,2) → 섬 번호 (T). 같은 부품에서 UV 꼭짓점을 함께 쓰는 것끼리"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    k=np.concatenate([np.repeat(part,3)[:,None].astype(np.int64),np.round(uv.reshape(-1,2)*2e5).astype(np.int64)],1); _,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel().reshape(-1,3); n=inv.max()+1; a=np.concatenate([inv[:,0],inv[:,1]]); b=np.concatenate([inv[:,1],inv[:,2]]); _,lab=cc(coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n)),directed=False); l=lab[inv[:,0]]; return np.unique(l,return_inverse=True)[1].ravel()
def pack_uv(uv,part,margin=.0022):
    """섬을 네모로 보고 채운다(90도 돌리기 허용). 돌려주는 값: 새 UV, 배율"""
    l=islands(uv,part); n=l.max()+1; mn=np.full((n,2),1e9); mx=np.full((n,2),-1e9); r=np.repeat(l,3); q=uv.reshape(-1,2).astype(np.float64); np.minimum.at(mn,r,q); np.maximum.at(mx,r,q); w=np.maximum(mx-mn,1e-6); wd,hh=f4(w[:,0]),f4(w[:,1]); od=i4(np.lexsort((-np.minimum(w[:,0],w[:,1]),-np.maximum(w[:,0],w[:,1])))); X=np.empty(n,np.float32); Y=np.empty(n,np.float32); R=np.empty(n,np.int32); s=L.pack(int(n),p_(wd),p_(hh),p_(od),C.c_float(margin),p_(X),p_(Y),p_(R))
    q=(q-mn[r])*s; rot=R[r]==1; o=q.copy(); o[rot,0]=(w[r][rot,1]*s-q[rot,1]); o[rot,1]=q[rot,0]; o+=np.stack([X,Y],1)[r]+margin/2; return o.reshape(uv.shape).astype(np.float32),s,n
def bake(z,info,res,bevel=.00055,wide=.10,fine=.006,edge=.0016,K=12,Kb=16,optional=('wrap','round')):
    """z: dict(uv,p,n,part). 넓은 그늘·잔 그늘·모서리·둥근 법선. optional 인 node 는 서로·몸통에 그늘을 남기지 않는다"""
    nd=[i['node'] for i in info]; opt=[]; g=[]
    for i in info:
        if i['node'] in optional or i.get('apart'):
            k=i['node'] if i['node']!='wrap' else i['name']
            if k not in opt: opt.append(k)
            g.append(opt.index(k)+1)
        else: g.append(0)
    lens=np.array([x=='lens' for x in nd])[z['part']]; kp=~lens; B=BVH(z['p'][kp],z['n'][kp],z['part'][kp],g); out={}
    h=res//2; a,p,n,t,tr=raster(z['uv'],z['p'],z['n'],z['part'],h,h); m=a>=0; N=n[m]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); o=B.ao(p[m],N,a[m],K,wide,fine,edge); im=np.ones((h,h,3),np.float32); im[m]=o
    from scipy import ndimage as ni
    w=ni.gaussian_filter(m.astype(np.float32),1.15); f=lambda c,s: ni.gaussian_filter(np.where(m,im[...,c],0),s)
    im[...,0]=np.where(m,f(0,1.15)/np.maximum(w,1e-3),1); w5=ni.gaussian_filter(m.astype(np.float32),.7); im[...,1]=np.where(m,f(1,.7)/np.maximum(w5,1e-3),1); im[...,2]=np.where(m,1-f(2,.7)/np.maximum(w5,1e-3),1); ix=ni.distance_transform_edt(~m,return_distances=False,return_indices=True); out['ao']=im[ix[0],ix[1]].astype(np.float16)
    a,p,n,t,tr=raster(z['uv'],z['p'],z['n'],z['part'],res,res); m=(a>=0)&~np.array([x=='lens' for x in nd])[np.maximum(a,0)]; N=n[m]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); T=tr[m]; ix2=np.cumsum(kp)-1; E,Ep=hard_edges({k:z[k][kp] for k in('vid','p','n','part')}); b=B.bevel(p[m],N,a[m],ix2[T],E,Ep,Kb,bevel); out['near']=B.near/len(T); out['hard']=len(E)
    # 삼각형마다 U·V 방향(three.js 가 화면에서 구하는 것과 같다)
    P=z['p'].astype(np.float64); U=z['uv'].astype(np.float64); e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0]; d1,d2=U[:,1]-U[:,0],U[:,2]-U[:,0]; den=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; den=np.where(np.abs(den)<1e-14,1e-14,den); tu=(e1*d2[:,1:2]-e2*d1[:,1:2])/den[:,None]; tv=(e2*d1[:,0:1]-e1*d2[:,0:1])/den[:,None]; tu,tv=tu[T],tv[T]; tu-=N*(tu*N).sum(1,keepdims=True); tv-=N*(tv*N).sum(1,keepdims=True); tu/=np.maximum(np.linalg.norm(tu,axis=1,keepdims=True),1e-12); tv/=np.maximum(np.linalg.norm(tv,axis=1,keepdims=True),1e-12)
    im=np.zeros((res,res,3),np.float32); im[...,2]=1; im[m]=np.stack([(b*tu).sum(1),(b*tv).sum(1),(b*N).sum(1)],1); out['n']=im.astype(np.float16); return out
def geo(PARTS,margin=.0022):
    """Blender 부품들 → (dict(uv,p,n,part,vid), info). 합치기·UV 묶기까지"""
    from kit import finish_part
    U=[];Q=[];N=[];K=[];I=[];off=0;V=[]
    for i,o in enumerate(PARTS):
        finish_part(o); me=o.data; me.calc_loop_triangles(); m=len(me.loop_triangles); li=np.empty(m*3,np.int32); me.loop_triangles.foreach_get('loops',li); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); nr=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',nr); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv)
        Q.append(co.reshape(-1,3)[vi[li]].reshape(-1,3,3)); N.append(nr.reshape(-1,3)[li].reshape(-1,3,3)); U.append(uv.reshape(-1,2)[li].reshape(-1,3,2)); K.append(np.full(m,i,np.int32)); V.append(vi[li].reshape(-1,3)+off); off+=len(me.vertices); I.append(dict(name=o.name,mat=o['mat'],node=o['node'],face=o.get('face',0),apart=o.get('apart',0)))
    uv,s,n=pack_uv(np.concatenate(U),np.concatenate(K),margin); return dict(uv=uv,p=np.concatenate(Q),n=np.concatenate(N),part=np.concatenate(K),vid=np.concatenate(V)),I,dict(scale=s,islands=n)
