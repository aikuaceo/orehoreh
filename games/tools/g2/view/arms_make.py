# 팔 만들기: python -I arms_make.py <wool|mitten|bare> <이름> [res] [--fast] [--paint]
#  sleeve=field|hbt|winter 로 소매를 바꿀 수 있다(겨울: wool + sleeve=winter)
#  손: MakeHuman(CC0) 손을 장갑으로 부풀림. 소매: 천 시뮬레이션(sleeve_sim.py) 결과를 촘촘한 격자로 늘려 법선·눌림을 성긴 격자에 굽는다.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from arms import *; import bake as B, time, base64, pickle
from paint import *
t0=time.time(); log=lambda *a: print('[%.1fs]'%(time.time()-t0),*a,flush=True)
kind,name=sys.argv[1:3]; res=int(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3].isdigit() else 2048; fast='--fast' in sys.argv; onlyp='--paint' in sys.argv
OUT=G+'/g2/assets/view/'; SLV=next((a[7:] for a in sys.argv if a.startswith('sleeve=')),dict(wool='field',mitten='winter',bare='hbt')[kind]); CACHE=ART+'armbake_'+name+'.pkl'
# ---------------- 소매 격자 ----------------
def cubic(P,n,axis,wrap):
    """Catmull-Rom 으로 축 방향 n 개로 다시 뽑기"""
    P=np.moveaxis(P,axis,0); m=len(P); t=np.arange(n)/n*m if wrap else np.linspace(0,m-1,n); i=np.floor(t).astype(int); f=(t-i).reshape(-1,*[1]*(P.ndim-1)); g=(lambda k:P[(i+k)%m]) if wrap else (lambda k:P[np.clip(i+k,0,m-1)]); a,b,c,d=g(-1),g(0),g(1),g(2)
    return np.moveaxis(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3),0,axis)
def sleeve_grids(nlu=38,nlv=56,up=4):
    z=np.load(ART+'sleeve_'+SLV+'.npz'); P=z['P'].astype(float); d=z['d']; nv,nu,_=P.shape; from scipy.ndimage import gaussian_filter1d as gf
    H=cubic(cubic(P,nv*up,0,False),nu*up,1,True); dh=np.interp(np.linspace(0,nv-1,nv*up),np.arange(nv),d); hv,hu,_=H.shape
    # 원단 길이 좌표
    seg=np.linalg.norm(np.diff(H,axis=0),axis=2).mean(1); lv=np.concatenate([[0],np.cumsum(seg)]); WU=.335; lu=np.arange(hu)/hu*WU
    # 단추를 채운 소매 끝: 손목 쪽으로 갈수록 좁게
    kc=dict(field=.78,hbt=.80,winter=.80)[SLV]; k=1-(1-kc)*(1-sst(.035,.150,dh)); c=H.mean(1,keepdims=True); H=np.stack([c[...,0]+(H[...,0]-c[...,0])*k[:,None],H[...,1],c[...,2]+(H[...,2]-c[...,2])*k[:,None]],2)
    # 접선으로 법선 구하기
    def nrm(H): du=np.roll(H,-1,1)-np.roll(H,1,1); dv=np.gradient(H,axis=0); n=np.cross(du,dv); n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-12); c=H.mean(1,keepdims=True); return n*np.sign(((H-c)*n).sum(2).mean())
    n=nrm(H); q=np.stack([np.broadcast_to(lu,(hv,hu)),np.broadcast_to(lv[:,None],(hv,hu)),np.zeros((hv,hu))],2)
    qq=np.stack([np.cos(lu/WU*2*np.pi)[None,:].repeat(hv,0)*WU/6.283,lv[:,None].repeat(hu,1),np.sin(lu/WU*2*np.pi)[None,:].repeat(hv,0)*WU/6.283],2).reshape(-1,3).astype(np.float32)
    # 잔주름, 소매 끝단(두꺼운 띠)과 단추 탭
    body=sst(.050,.062,dh)[:,None]; w1=fbm(qq*np.array([1,1.4,1],np.float32),62,3,3).reshape(hv,hu); w2=1-np.abs(noise(qq,95,5)).reshape(hv,hu); h=body*(w1*.00042+np.clip(w2,-1,1)*.00030)*(1.5 if SLV!='winter' else .9)
    cuff=(1-sst(.0475,.0500,dh))*(1 if SLV!='winter' else 1.5); h=h+cuff[:,None]*.0011+(1-body)*w1*.00025
    th=lu/WU*360; 
    if SLV!='winter':
        tab=sst(118,121,th)*(1-sst(196,199,th)); tv=sst(.0085,.0105,dh)*(1-sst(.0385,.0405,dh)); h=h+tab[None,:]*tv[:,None]*.0012
        bx=(th-184)/360*WU; bz=dh-.0245; r=np.hypot(bx[None,:],bz[:,None]); h=h+(1-sst(.0072,.0080,r))*.0019-(1-sst(.0050,.0056,r))*.0006   # 단추
    H=H+n*h[...,None]; H[0]-=n[0]*.0004; n=nrm(H)
    # 성긴 격자: 세로는 접힌 곳이 고르게
    iv=np.unique(np.round(np.interp(np.linspace(0,1,nlv),[0,.10,1],[0,.125,1])*(hv-1)).astype(int)); iu=np.round(np.arange(nlu)/nlu*hu).astype(int); Hs=H.copy()
    for c in range(3): Hs[...,c]=gf(gf(H[...,c],up*.55,axis=0,mode='nearest'),up*.55,axis=1,mode='wrap')
    Hs[:up]=H[:up]; return H,n,q,Hs[iv][:,iu],iv,iu,WU,lv,dh
def tri_grid(nv,nu):
    a=np.arange(nv-1)[:,None]*nu+np.arange(nu)[None,:]; b=np.arange(nv-1)[:,None]*nu+(np.arange(nu)[None,:]+1)%nu; return np.stack([a,b,b+nu,a+nu],2).reshape(-1,4)
# ---------------- 장갑 ----------------
def palmar(V,W,N):
    """+1 손바닥 쪽, -1 손등 쪽"""
    d=(W[:,0:1]+W[:,1:2])*np.array([0,0,-1.])
    for b in range(2,17): d=d+W[:,b:b+1]*AX[b][1]
    d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); return (N*d).sum(1)
def unwrap(ob,facekey,method='MINIMUM_STRETCH'):
    me=ob.data; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for e in bm.edges: e.seam=bool(len(e.link_faces)!=2 or facekey[e.link_faces[0].index]!=facekey[e.link_faces[1].index])
    for f in bm.faces: f.select=True; f.smooth=True
    bm.to_mesh(me); bm.free()
    if not me.uv_layers: me.uv_layers.new(name='uv')
    for o in bpy.context.scene.objects: o.select_set(o is ob)
    bpy.context.view_layer.objects.active=ob; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    try: bpy.ops.uv.unwrap(method=method,margin=0.0,iterations=40)
    except TypeError: bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=0.0)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
def uv_metric(ob):
    me=ob.data; u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,2); a3=0;a2=0; co=np.array([v.co[:] for v in me.vertices])
    for p in me.polygons:
        l=list(p.loop_indices); v=list(p.vertices)
        for k in range(1,len(l)-1): a3+=np.linalg.norm(np.cross(co[v[k]]-co[v[0]],co[v[k+1]]-co[v[0]])); a=u[l[k]]-u[l[0]]; b=u[l[k+1]]-u[l[0]]; a2+=abs(a[0]*b[1]-a[1]*b[0])
    s=math.sqrt(a3/max(a2,1e-12)); me.uv_layers[0].data.foreach_set('uv',(u*s).ravel()); return s
import arms_shape as SH
if not onlyp:
    reset(); ob,J,TIP,L,hi=SH.glove(kind,2 if not fast else 1); AX=axes(J,TIP); V,F,W=read(ob); log('glove tris',len(F))
    N=vnormals(V,F); pal=palmar(V,W,N); key=SH.seam_key(kind,V,F,W,N,pal,AX)
    adj={}
    for i,f in enumerate(F):
        for a in range(3): adj.setdefault(tuple(sorted((f[a],f[(a+1)%3]))),[]).append(i)
    nb=[[] for _ in F]
    for v in adj.values():
        if len(v)==2: nb[v[0]].append(v[1]); nb[v[1]].append(v[0])
    for _ in range(6): key=np.array([ (np.mean([key[j] for j in nb[i]]+[key[i]])>.5) if nb[i] else key[i] for i in range(len(F))])
    unwrap(ob,key.astype(int)); uv_metric(ob); ob['mat']='glove'; ob['dens']=1.0; ob['smooth']=180.; ob['node']='arm'; PARTS.append(ob); ob.data.attributes.new('par','FLOAT_VECTOR','CORNER'); log('unwrap')
    # 소매(성긴 것)
    H,HN,Q,Lo,iv,iu,WU,lv,dh=sleeve_grids(); nv,nu,_=Lo.shape; DS=.52
    rim=[Lo[0]*1.0,Lo[0]*1.0]; c0=Lo[0].mean(0); inner=lambda k,dy: np.stack([c0[0]+(Lo[0][:,0]-c0[0])*k,Lo[0][:,1]+dy,c0[2]+(Lo[0][:,2]-c0[2])*k],1)
    S=np.concatenate([inner(.93,-.020)[None],inner(.955,-.0005)[None],Lo]); nv2=nv+2; Vs=S.reshape(-1,3); Fs=tri_grid(nv2,nu); uu=np.arange(nu+1)/nu*WU; vv=np.concatenate([[-.026,-.003],lv[iv]])+.03
    uvs=[]
    for i in range(nv2-1):
        for k in range(nu): uvs+=[(uu[k],vv[i]),(uu[k+1],vv[i]),(uu[k+1],vv[i+1]),(uu[k],vv[i+1])]
    sl=mesh_obj('sleeve',Vs,Fs,uvs,'sleeve',DS,180,'arm'); me=sl.data; me.update()
    # 바깥을 보게
    if sum(p.area*p.normal.dot(Vector((p.center.x,0,p.center.z))) for p in me.polygons)<0: me.flip_normals()
    at=me.attributes.new('par','FLOAT_VECTOR','CORNER'); u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); u3=np.zeros((len(me.loops),3),np.float32); u3[:,:2]=u.reshape(-1,2); at.data.foreach_set('vector',u3.ravel())
    for b in range(17): sl.vertex_groups.new(name=BONES[b])
    for i,p in enumerate(Vs): w=.55*float(np.clip((p[1]+.075)/.08,0,1)); sl.vertex_groups['hand'].add([i],w,'REPLACE'); sl.vertex_groups['fore'].add([i],1-w,'REPLACE')
    ob,info=B.join_pack(margin=.004); arr=B.arrays(ob); V,F,W=read(ob); log('tris',len(arr['part']),[int((arr['part']==k).sum()) for k in(0,1)],'verts',len(V))
    # 소매 격자 좌표 → 묶인 UV 의 변환
    me=ob.data; par=np.empty(len(me.loops)*3,np.float32); me.attributes['par'].data.foreach_get('vector',par); par=par.reshape(-1,3)[:,:2]; uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); lp=np.concatenate([list(p.loop_indices) for p in me.polygons if me.attributes['part'].data[p.index].value==1]).astype(int); X=np.c_[par[lp],np.ones(len(lp))]; M,rs_,_,_=np.linalg.lstsq(X,uv[lp],rcond=None); log('affine err',np.abs(X@M-uv[lp]).max())
    hv,hu,_=H.shape; Fh=tri_grid(hv,hu); T3=np.concatenate([Fh[:,[0,1,2]],Fh[:,[0,2,3]]]); 
    hq=Q.reshape(-1,3); pu=hq[T3][:,:,0].copy(); pv=hq[T3][:,:,1]+.03; wrap=(pu.max(1)-pu.min(1))>WU*.5; pu[wrap]=np.where(pu[wrap]<WU*.25,pu[wrap]+WU,pu[wrap]); huv=np.stack([pu,pv,np.ones_like(pu)],2)@M; hp=H.reshape(-1,3)[T3]; hn=HN.reshape(-1,3)[T3]; hpar=np.stack([pu,pv-.03,np.zeros_like(pu)],2)
    # 굽기용 물체: 장갑(성긴 것) + 소매(촘촘한 것)
    g=arr['part']==0; bp=np.concatenate([arr['p'][g],hp]); bu=np.concatenate([arr['uv'][g],huv]); bn=np.concatenate([arr['n'][g],hn]); kk=np.round(bp.reshape(-1,3)*1e6).astype(np.int64); _,fi,inv=np.unique(kk,axis=0,return_index=True,return_inverse=True); bv=bp.reshape(-1,3)[fi]; bf=inv.reshape(-1,3); okf=(bf[:,0]!=bf[:,1])&(bf[:,1]!=bf[:,2])&(bf[:,0]!=bf[:,2]); bf=bf[okf]; bu=bu[okf]
    bk=bpy.data.meshes.new('bk'); bk.from_pydata(bv.tolist(),[],bf.tolist()); l=bk.uv_layers.new(name='uv'); l.data.foreach_set('uv',bu.astype(np.float32).ravel()); bk.polygons.foreach_set('use_smooth',np.ones(len(bk.polygons),bool)); bk.update(); bo=bpy.data.objects.new('bk',bk); bpy.context.scene.collection.objects.link(bo); ob.hide_render=True; ob.hide_set(True)
    c=0
    for p in list(bk.polygons)[len(bk.polygons)//2::97]: c+=p.normal.dot(Vector((p.center.x,0,p.center.z)))
    print('outward',c>0)
    mp=B.cycles_maps(bo,1024 if fast else res,512 if fast else 1024,4 if fast else 8,12 if fast else 28,bevel=.0008,wide=.03,fine=.006,edge=.003); log('baked')
    pickle.dump(dict(arr=arr,V=V,W=W,J=J,TIP=TIP,L=L,huv=huv,hp=hp.astype(np.float32),hn=hn.astype(np.float32),hpar=hpar.astype(np.float32),mp={k:v.astype(np.float16) for k,v in mp.items()}),open(CACHE,'wb'))
    import export as X_; X_.arm(OUT+name+'.json',ob,V,W,J,TIP,L); log('json',os.path.getsize(OUT+name+'.json')//1024,'KB')
C=pickle.load(open(CACHE,'rb')); arr,V,W,J,TIP,L,huv,hp,hn,hpar,mp=[C[k] for k in('arr','V','W','J','TIP','L','huv','hp','hn','hpar','mp')]; AX=axes(J,TIP)
A=Atlas(res,arr['uv'].astype(np.float64),arr['p'],arr['n'],arr['part']); HA=Atlas(res,huv.astype(np.float64),hp,hn,np.ones(len(huv),np.int32)); HQ=Atlas(res,huv.astype(np.float64),hpar,hn,np.ones(len(huv),np.int32)); log('raster')
# 소매 텍셀: 촘촘한 모양의 위치·법선으로 바꾸고, 성긴 면의 접선 공간 법선을 만든다
s1=arr['part']==1; dP1=arr['p'][s1][:,1]-arr['p'][s1][:,0]; dP2=arr['p'][s1][:,2]-arr['p'][s1][:,0]; U1=arr['uv'][s1][:,1]-arr['uv'][s1][:,0]; U2=arr['uv'][s1][:,2]-arr['uv'][s1][:,0]; det=(U1[:,0]*U2[:,1]-U1[:,1]*U2[:,0]); det=np.where(np.abs(det)<1e-14,1e-14,det)[:,None]
Tu=(dP1*U2[:,1:2]-dP2*U1[:,1:2])/det; Tv=(dP2*U1[:,0:1]-dP1*U2[:,0:1])/det; rep=lambda a: np.repeat(a[:,None],3,1).astype(np.float32); RT=Atlas(res,arr['uv'][s1].astype(np.float64),rep(Tu),rep(Tv),np.ones(int(s1.sum()),np.int32)); RB=Atlas(res,arr['uv'][s1].astype(np.float64),rep(Tv),rep(Tu),np.ones(int(s1.sum()),np.int32))
up=lambda m: m.astype(np.float32) if m.shape[0]==res else np.stack([np.asarray(Image.fromarray(m[...,c].astype(np.float32)).resize((res,res),Image.BICUBIC)) for c in range(m.shape[2])],2)
nb_=up(mp['n']); S=(A.part==1)&HA.mask&RT.mask; n=A.N[S]; tu,tv=RT.P[S],RB.P[S]; T=np.cross(tv,n); T*=np.sign((T*tu).sum(1,keepdims=True)); Bt=np.cross(n,tu); Bt*=np.sign((Bt*tv).sum(1,keepdims=True)); k=1/np.maximum(np.maximum(np.linalg.norm(T,axis=1),np.linalg.norm(Bt,axis=1)),1e-12)[:,None]; T*=k; Bt*=k
Mx=np.stack([T,Bt,n],2); hN=HA.N[S]; x=np.linalg.solve(Mx+np.eye(3)*1e-9,hN[...,None])[...,0]; x[:,2]=np.maximum(x[:,2],.12); x/=np.linalg.norm(x,axis=1,keepdims=True); nb_[S]=x
SW=S[A.idx]; A.p[SW]=HA.P[A.idx][SW]; A.n[SW]=HA.N[A.idx][SW]; A.par=np.zeros((A.n_,2),np.float32); A.par[SW]=HQ.P[A.idx][SW][:,:2]; A.inner=(A.pt==1)&~SW; log('sleeve normals')
from scipy.spatial import cKDTree
T_=cKDTree(V); dd,ii=T_.query(A.p,k=4); wi=1/np.maximum(dd,1e-5); wi/=wi.sum(1,keepdims=True); TW=(W[ii]*wi[...,None]).sum(1); pal=palmar(A.p,TW,A.n); ao=up(mp['ao'])[A.idx]; A.ao=np.clip(ao[:,0],0,1); A.cav=np.clip(ao[:,1],0,1); A.edge=np.clip(1-ao[:,2],0,1)
# 뜨개 무늬: 손등 쪽 면 위에서 손가락 방향 장을 적분한 두 좌표(길이, 가로)
def phase(V,F,D):
    from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; N=np.cross(b-a,c-a); A2=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-14); N=N/A2; g=[np.cross(N,c-b)/A2,np.cross(N,a-c)/A2,np.cross(N,b-a)/A2]; ar=A2[:,0]*.5; D=D-(D*N).sum(1,keepdims=True)*N; D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-9); O=[]
    for X in (D,np.cross(N,D)):
        I_=[];J_=[];K=[];R=np.zeros(len(V))
        for i in range(3):
            np.add.at(R,F[:,i],ar*(g[i]*X).sum(1))
            for j in range(3): I_.append(F[:,i]);J_.append(F[:,j]);K.append(ar*(g[i]*g[j]).sum(1))
        n=len(V); M=coo_matrix((np.concatenate(K),(np.concatenate(I_),np.concatenate(J_))),shape=(n,n)).tocsr(); from scipy.sparse import identity; O.append(spsolve((M+identity(n)*1e-9).tocsc(),R))
    return np.stack(O,1)
if kind=='wool':
    g0=arr['part']==0; Fv=arr['vid'][g0]; cp=arr['p'][g0].mean(1); cw=W[Fv].mean(1); cn=arr['n'][g0].mean(1); pf=palmar(cp,cw,cn); dv=(cw[:,0:1]+cw[:,1:2])*np.array([0,1.,0]); fgw=sst(.30,.80,cw[:,2:].sum(1,keepdims=True)); dv=np.tile(np.array([0,1.,0]),(len(cp),1)); fd=np.zeros((len(cp),3))
    for b in range(2,17): fd+=cw[:,b:b+1]*AX[b][2]
    fd/=np.maximum(np.linalg.norm(fd,axis=1,keepdims=True),1e-9); dv=dv*(1-fgw)+fd*fgw; kf=pf<.32; vm=np.zeros((len(V),2)); used=np.unique(Fv[kf]); ren=np.full(len(V),-1); ren[used]=np.arange(len(used)); vm[used]=phase(V[used],ren[Fv[kf]],dv[kf]); c3=np.zeros((len(Fv),3,3),np.float32); c3[:,:,:2]=vm[Fv]
    KA=Atlas(res,arr['uv'][g0].astype(np.float64),c3,arr['n'][g0],np.ones(int(g0.sum()),np.int32)); A.knit=KA.P[A.idx][:,:2]; log('knit phase')
import arms_paint as AP; AP.paint(A,TW,pal,J,TIP,AX,kind,SLV); A.out(OUT+name,nb_,q=(84,86,80)); log('painted',[os.path.getsize(OUT+name+s)//1024 for s in('_c.jpg','_n.jpg','_m.jpg')])
