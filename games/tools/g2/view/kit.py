# 무기 모델 공통 도구 (Blender 모듈 bpy). 좌표: +Y 총구 쪽, +X 오른쪽, +Z 위. 단위 미터.
# 부품마다 실제 길이 비율의 UV 를 직접 만들고, 마지막에 한 장으로 묶는다(부품별 밀도 dens 로 눈에 가까운 곳을 더 촘촘히).
import bpy, bmesh, math, numpy as np, os, sys, json
from mathutils import Vector, Matrix, Euler
I=0.0254  # 인치 → 미터
PARTS=[]  # (obj)
MATS=['walnut','park','blue','bright','brass','leather','canvas','rubber','iron','paint','lens','cloth','black','olive','wood2','felt']
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); PARTS.clear()
def _col(): return bpy.context.scene.collection
def mesh_obj(name,V,F,uv=None,mat='park',dens=1.0,smooth=30,node='body',register=True):
    """uv: 면 모서리 순서대로의 (n_loop,2) 또는 None(나중에 자동)"""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(int(i) for i in f) for f in F]); me.validate(clean_customdata=False)
    ob=bpy.data.objects.new(name,me); _col().objects.link(ob)
    if uv is not None:
        l=me.uv_layers.new(name='uv'); l.data.foreach_set('uv',np.asarray(uv,dtype=np.float32).ravel())
    ob['mat']=mat; ob['dens']=float(dens); ob['smooth']=float(smooth); ob['node']=node
    if register: PARTS.append(ob)
    return ob
def basis(axis):
    a=Vector(axis).normalized(); t=Vector((0,0,1)) if abs(a.z)<.9 else Vector((1,0,0)); u=t.cross(a).normalized(); v=a.cross(u).normalized(); return np.array(u),np.array(v),np.array(a)
def lathe(name,prof,seg=20,at=(0,0,0),axis=(0,1,0),cap0=True,cap1=True,mat='park',dens=1.0,smooth=35,node='body',arc=None,phase=0.0,register=True,squash=(1,1)):
    """prof: [(길이, 반지름), ...]. axis 방향으로 돌려 깎은 물체. arc=(a0,a1) 이면 일부만."""
    u,v,a=basis(axis); at=np.array(at,float); P=np.array(prof,float); n=len(P); full=arc is None
    a0,a1=(0,2*math.pi) if full else arc; m=seg if full else seg+1
    ang=np.array([a0+(a1-a0)*k/seg+phase for k in range(m)]); V=[];F=[];UV=[]
    for L,r in P:
        for t in ang: V.append(at+a*L+(u*math.cos(t)*squash[0]+v*math.sin(t)*squash[1])*r)
    s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,1])))]); rm=max(1e-5,np.average(P[:,1]))
    for i in range(n-1):
        for k in range(seg):
            k2=(k+1)%m if full else k+1; F.append((i*m+k,i*m+k2,(i+1)*m+k2,(i+1)*m+k))
            U0,U1=k/seg*(a1-a0)*rm,(k+1)/seg*(a1-a0)*rm; UV+= [(U0,s[i]),(U1,s[i]),(U1,s[i+1]),(U0,s[i+1])]
    def cap(i,flip,off):
        r=P[i,1]
        if r<1e-5: return
        idx=[i*m+k for k in range(m)]; c=[(math.cos(t)*r+off[0],math.sin(t)*r+off[1]) for t in ang]
        if flip: idx=idx[::-1]; c=[(-x+2*off[0],y) for x,y in c[::-1]]
        F.append(tuple(idx)); UV.extend(c)
    if full and cap0: cap(0,True,(-3*P[0,1]-.002,P[0,1]))
    if full and cap1: cap(n-1,False,(-3*P[-1,1]-.002,s[-1]))
    return mesh_obj(name,V,F,UV,mat,dens,smooth,node,register)
def loft(name,secs,mat='walnut',dens=1.0,smooth=60,node='body',cap0=True,cap1=True,closed=True,seam=0,register=True,flip=False,vscale=1.0):
    """secs: 같은 점 수의 단면(반시계, 앞에서 뒤로 보았을 때) 목록. U=둘레, V=길이."""
    S=[np.asarray(s,float) for s in secs]; m=len(S[0]); V=np.concatenate(S); F=[];UV=[]
    cen=[s.mean(0) for s in S]; vv=np.concatenate([[0],np.cumsum([np.linalg.norm(cen[i+1]-cen[i]) for i in range(len(S)-1)])])*vscale
    per=[]
    for s in S:
        d=np.linalg.norm(np.roll(s,-1,0)-s,axis=1) if closed else np.linalg.norm(np.diff(s,axis=0),axis=1); per.append(np.concatenate([[0],np.cumsum(d)]))
    pm=np.mean([p[-1] for p in per]); M=m if closed else m-1
    for i in range(len(S)-1):
        for k in range(M):
            k2=(k+1)%m; a,b,c,d=i*m+k,i*m+k2,(i+1)*m+k2,(i+1)*m+k
            ua,ub=per[i][k]-per[i][-1]/2,per[i][k+1]-per[i][-1]/2; uc,ud=per[i+1][k+1]-per[i+1][-1]/2,per[i+1][k]-per[i+1][-1]/2
            f=(a,b,c,d); t=[(ua,vv[i]),(ub,vv[i]),(uc,vv[i+1]),(ud,vv[i+1])]
            if flip: f=f[::-1]; t=t[::-1]
            F.append(f); UV+=t
    def cap(i,rev):
        idx=[i*m+k for k in range(m)]; s=S[i]; c=s.mean(0); n=np.cross(s[1]-s[0],s[m//3]-s[0]); u,v,_=basis(n/ (np.linalg.norm(n)+1e-12)); q=[((p-c)@u+ (pm*.5+.03)+ (0 if rev else .1),(p-c)@v+.03) for p in s]
        if rev!=flip: idx=idx[::-1]; q=q[::-1]
        F.append(tuple(idx)); UV.extend(q)
    if closed and cap0: cap(0,True)
    if closed and cap1: cap(len(S)-1,False)
    ob=mesh_obj(name,V,F,UV,mat,dens,smooth,node,register)
    # 바깥을 보도록: 옆면 법선이 단면 중심에서 멀어지는 쪽인지 본다
    t=0.0; me=ob.data; me.update()
    for p in me.polygons:
        if p.index>=(len(S)-1)*M: break
        t+=p.area*p.normal.dot(p.center-Vector(cen[min(p.index//M,len(S)-2)]))
    if t<0: me.flip_normals(); me.update()
    return ob
def boxuv(ob):
    """축 방향 여섯 면 투영 UV (미터). 단순한 상자류에 쓴다. 섬은 연결된 같은 방향 면끼리."""
    me=ob.data; bm=bmesh.new(); bm.from_mesh(me); uvl=bm.loops.layers.uv.verify(); bm.faces.ensure_lookup_table()
    def key(f):
        n=f.normal; a=max(range(3),key=lambda i:abs(n[i])); return (a,1 if n[a]>0 else -1)
    K={f.index:key(f) for f in bm.faces}; seen=set(); isl=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); g=[]
        while st:
            x=st.pop(); g.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen and K[y.index]==K[f.index] and y.normal.dot(x.normal)>.5: seen.add(y.index); st.append(y)
        isl.append(g)
    off=0.0
    for g in isl:
        a,s=K[g[0].index]; pts=[]
        for f in g:
            for l in f.loops:
                c=l.vert.co; q={0:(c.y*s,c.z),1:(-c.x*s,c.z),2:(c.x*s,c.y)}[a]; pts.append((l,q))
        mn=min(q[0] for _,q in pts); mx=max(q[0] for _,q in pts); mv=min(q[1] for _,q in pts)
        for l,q in pts: l[uvl].uv=(q[0]-mn+off,q[1]-mv)
        off+=mx-mn+.004
    bm.to_mesh(me); bm.free(); return ob
def box(name,size,at=(0,0,0),bevel=0.0006,seg=2,mat='park',dens=1.0,rot=(0,0,0),smooth=40,node='body',taper=None,register=True):
    sx,sy,sz=[s/2 for s in size]; V=[(x*sx,y*sy,z*sz) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
    if taper: V=[taper(Vector(v)) for v in V]
    F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    ob=mesh_obj(name,V,F,None,mat,dens,smooth,node,register)
    M=Matrix.Translation(Vector(at))@Euler([math.radians(r) for r in rot]).to_matrix().to_4x4()
    if bevel>0: bevel_all(ob,bevel,seg)
    boxuv(ob); ob.data.transform(M); return ob
def extrude(name,pts,depth,plane='yz',at=0.0,bevel=0.0006,seg=2,mat='park',dens=1.0,smooth=40,node='body',register=True,side=1):
    """2차원 외곽선(반시계)을 plane 에 수직으로 depth 만큼 민다. at=가운데 위치. plane: yz(옆모습, x 두께) xz(앞모습, y 두께) xy(윗모습, z 두께)"""
    n=len(pts); mp={'yz':lambda a,b,d:(d,a,b),'xz':lambda a,b,d:(a,d,b),'xy':lambda a,b,d:(a,b,d)}[plane]
    V=[mp(a,b,at-depth/2) for a,b in pts]+[mp(a,b,at+depth/2) for a,b in pts]; F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    ob=mesh_obj(name,V,F,None,mat,dens,smooth,node,register); fixn(ob)
    if bevel>0: bevel_all(ob,bevel,seg)
    boxuv(ob); return ob
def fixn(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob
def bevel_all(ob,w,seg=2,angle=30,verts=None):
    m=ob.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(angle); m.use_clamp_overlap=True; m.harden_normals=False; m.miter_outer='MITER_ARC' if seg>1 else 'MITER_SHARP'; apply(ob); return ob
def apply(ob):
    dg=bpy.context.evaluated_depsgraph_get(); ev=ob.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg); old=ob.data; ob.modifiers.clear(); ob.data=me; bpy.data.meshes.remove(old); return ob
def boolean(a,b,op='DIFFERENCE',keep=False,solver='EXACT'):
    m=a.modifiers.new('bo','BOOLEAN'); m.object=b; m.operation=op; m.solver=solver; apply(a)
    if not keep: kill(b)
    return a
def kill(o):
    if o in PARTS: PARTS.remove(o)
    me=o.data; bpy.data.objects.remove(o); 
    if me.users==0: bpy.data.meshes.remove(me)
def move(ob,loc=(0,0,0),rot=(0,0,0),pivot=(0,0,0),scale=1.0):
    P=Matrix.Translation(Vector(pivot)); R=Euler([math.radians(r) for r in rot]).to_matrix().to_4x4(); ob.data.transform(Matrix.Translation(Vector(loc))@P@R@Matrix.Scale(scale,4)@P.inverted()); return ob
def dup(ob,name=None,mirror=None):
    o=ob.copy(); o.data=ob.data.copy(); o.name=name or ob.name+'_m'; _col().objects.link(o); PARTS.append(o)
    if mirror is not None:
        S=Matrix.Diagonal((-1 if mirror=='x' else 1,-1 if mirror=='y' else 1,-1 if mirror=='z' else 1,1)); o.data.transform(S); o.data.flip_normals()
    return o
def tube(name,path,r,seg=10,mat='park',dens=1.0,node='body',cap=True,smooth=60,register=True,flat=1.0,closed=False):
    """경로를 따라가는 관. r 은 수 또는 목록."""
    P=[Vector(p) for p in path]; n=len(P); R=[r]*n if not hasattr(r,'__len__') else list(r); S=[]; up=None
    for i,p in enumerate(P):
        d=((P[(i+1)%n]-P[i-1]) if closed else (P[min(i+1,n-1)]-P[max(i-1,0)])).normalized()
        if up is None: up=Vector((0,0,1)) if abs(d.z)<.9 else Vector((1,0,0))
        u=up.cross(d).normalized(); v=d.cross(u).normalized(); up=v
        S.append([np.array(p+(u*math.cos(t)*flat+v*math.sin(t))*R[i]) for t in [2*math.pi*k/seg for k in range(seg)]])
    if closed: S.append(S[0])
    return loft(name,S,mat,dens,smooth,node,cap and not closed,cap and not closed,register=register)
def ribbon(name,path,w,th,wdir=None,mat='canvas',dens=1.0,node='body',smooth=60,register=True):
    """멜빵 같은 띠. path 점, 폭 w, 두께 th. wdir: 점마다의 폭 방향 또는 하나."""
    P=[Vector(p) for p in path]; n=len(P); S=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); wd=Vector(wdir[i] if hasattr(wdir[0],'__len__') else wdir); wd=(wd-d*wd.dot(d)).normalized(); nn=d.cross(wd).normalized(); W=w[i] if hasattr(w,'__len__') else w
        S.append([np.array(p+wd*x*W/2+nn*y*th/2) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    return loft(name,S,mat,dens,smooth,node,register=register)
def superell(w,zt,zb,n=24,et=2.0,eb=2.0,flat=0.0,cx=0.0,y=0.0):
    """단면: 반폭 w, 위 zt, 아래 zb, 위·아래 지수(2=타원, 커질수록 네모). 아래 가운데서 시작해 반시계(앞에서 볼 때 +x 먼저)."""
    zc=(zt+zb)/2; P=[]
    for k in range(n):
        t=-math.pi/2+2*math.pi*k/n; c,s=math.cos(t),math.sin(t); e=et if s>0 else eb; x=math.copysign(abs(c)**(2/e),c)*w; z=math.copysign(abs(s)**(2/e),s)*((zt-zc) if s>0 else (zc-zb)); P.append((cx+x,y,zc+z))
    return np.array(P)
def lens(name,at,y,r,face,bulge,node='body'):
    """볼록 유리 한 장(+Y 축). face=-1 뒤(눈 쪽)를 본다"""
    P=[]; n=7
    for i in range(n): t=i/(n-1); P.append((face*(bulge*(1-t*t)),max(1e-6,t*r)))
    ob=lathe(name,[(y+p[0],p[1]) for p in P],28,at,mat='lens',dens=.2,cap0=False,cap1=False,node='lens'); ob['face']=face; return ob
# ---- 마무리: 합치기, 부드러움, UV 묶기 ----
def finish_part(ob):
    me=ob.data
    if not me.uv_layers: boxuv(ob); me=ob.data
    me.uv_layers[0].name='uv'
    for i in range(len(me.uv_layers)-1,0,-1): me.uv_layers.remove(me.uv_layers[i])
    d=math.sqrt(ob['dens']) if False else ob['dens']; u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); me.uv_layers[0].data.foreach_set('uv',u*d)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); a=math.radians(ob['smooth'])
    for f in bm.faces: f.smooth=True
    for e in bm.edges: e.smooth = len(e.link_faces)==2 and e.calc_face_angle(0)<a
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(me); bm.free(); me.update()
def tris(ob): return sum(len(p.vertices)-2 for p in ob.data.polygons)
