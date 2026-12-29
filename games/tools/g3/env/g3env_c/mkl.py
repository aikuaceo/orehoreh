# 블렌더 없이 조각을 굽는 가벼운 판: mk.py 는 블렌더를 모서리 깎기와 볼록 껍질에만 쓴다. 그 둘과 글자 면 나누기를 numpy/scipy 로 대신한다.
#   import mkl 다음에 import mk 하면 된다. 몇 초면 끝나고 메모리도 적게 쓰므로 test/heavy 줄을 서지 않고 nice -n 10 으로 돌린다.
import sys, os, types, math; import numpy as np
class Vec(tuple):
    def __new__(c,a): return tuple.__new__(c,a)
def _bridge(P,o,h):     # 구멍 h 를 바깥 고리 o 에 다리로 잇는다(번호 목록)
    m=max(h,key=lambda i:P[i][0]); mx,my=P[m][0],P[m][1]; best=None
    def seg(a,b,c,d):
        f=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
        return f(a,b,c)*f(a,b,d)<-1e-15 and f(c,d,a)*f(c,d,b)<-1e-15
    for i in sorted(range(len(o)),key=lambda i:(P[o[i]][0]-mx)**2+(P[o[i]][1]-my)**2):
        a,b=P[m],P[o[i]]
        if any(seg(a,b,P[o[q]],P[o[(q+1)%len(o)]]) for q in range(len(o))) or any(seg(a,b,P[h[q]],P[h[(q+1)%len(h)]]) for q in range(len(h))): continue
        best=i; break
    if best is None: best=0
    k=h.index(m); return o[:best+1]+h[k:]+h[:k]+[m]+o[best:]
def tess(loops):
    P=[(float(p[0]),float(p[1])) for l in loops for p in l]; I=[]; n=0; L=[]
    for l in loops: L.append(list(range(n,n+len(l)))); n+=len(l)
    ar=lambda I:sum(P[I[i]][0]*P[I[(i+1)%len(I)]][1]-P[I[(i+1)%len(I)]][0]*P[I[i]][1] for i in range(len(I))); o=L[0] if ar(L[0])>0 else L[0][::-1]
    for h in sorted(L[1:],key=lambda h:-max(P[i][0] for i in h)): o=_bridge(P,o,h if ar(h)<0 else h[::-1])
    A=lambda a,b,c:(P[b][0]-P[a][0])*(P[c][1]-P[a][1])-(P[b][1]-P[a][1])*(P[c][0]-P[a][0]); T=[]; g=0; I=o
    while len(I)>3 and g<9000:
        ok=False
        for k in range(len(I)):
            g+=1; a,b,c=I[k-1],I[k],I[(k+1)%len(I)]; s=A(a,b,c)
            if s<=1e-14:
                if abs(s)<=1e-14: I=I[:k]+I[k+1:]; ok=True; break
                continue
            if any(A(a,b,q)>1e-14 and A(b,c,q)>1e-14 and A(c,a,q)>1e-14 for q in I if P[q]!=P[a] and P[q]!=P[b] and P[q]!=P[c]): continue
            T.append((a,b,c)); I=I[:k]+I[k+1:]; ok=True; break
        if not ok: break
    if len(I)==3: T.append(tuple(I))
    return T
bpy=types.ModuleType('bpy'); bm=types.ModuleType('bmesh'); mu=types.ModuleType('mathutils'); mg=types.ModuleType('mathutils.geometry'); mu.Vector=Vec; mg.tessellate_polygon=tess; mu.geometry=mg; sys.modules.update({'bpy':bpy,'bmesh':bm,'mathutils':mu,'mathutils.geometry':mg})
HC=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(HC)); import mk
def _nrm(P): Q=np.roll(P,-1,0); n=np.array([np.sum((P[:,1]-Q[:,1])*(P[:,2]+Q[:,2])),np.sum((P[:,2]-Q[:,2])*(P[:,0]+Q[:,0])),np.sum((P[:,0]-Q[:,0])*(P[:,1]+Q[:,1]))]); return n/(np.linalg.norm(n)+1e-12)
def bevel(V,F,bev,ang=.35):     # 닫힌 다면체의 모서리를 bev 만큼 깎는다 → 점, 면, 깎인 면 표시
    V=np.asarray(V,float); F=[list(f) for f in F]; he={}
    for q,f in enumerate(F):
        for i in range(len(f)): he[(f[i],f[(i+1)%len(f)])]=q
    N=[_nrm(V[f]) for f in F]; on=lambda a,b:(a,b) in he and (b,a) in he and he[(a,b)]!=he[(b,a)] and math.acos(max(-1,min(1,float(N[he[(a,b)]]@N[he[(b,a)]]))))>ang
    E={}
    for (a,b) in he: E[(a,b)]=on(a,b)
    D={}; bmax=bev
    for q,f in enumerate(F):
        m=len(f)
        for i in range(m):
            a,b,c=f[i-1],f[i],f[(i+1)%m]; d0,d1=float(E[(a,b)]),float(E[(b,c)]); u0=V[a]-V[b]; u1=V[c]-V[b]; l0,l1=np.linalg.norm(u0),np.linalg.norm(u1)
            if l0<1e-9 or l1<1e-9: D[(q,b)]=np.zeros(3); continue
            u0/=l0; u1/=l1; s=float(np.cross(u1,u0)@N[q])
            if abs(s)<.09: D[(q,b)]=np.cross(N[q],u1)*max(d0,d1)
            else: D[(q,b)]=(u1*d0+u0*d1)/s
        for i in range(m):
            a,b=f[i],f[(i+1)%m]; e=V[b]-V[a]; L=np.linalg.norm(e)
            if L<1e-9: continue
            k=-float((D[(q,b)]-D[(q,a)])@(e/L))
            if k>1e-6: bmax=min(bmax,.94*L/k)
    W=[v for v in V]; P={}
    for (q,v),d in D.items():
        if np.linalg.norm(d)<1e-9: P[(q,v)]=v
        else: P[(q,v)]=len(W); W.append(V[v]+d*bmax)
    F2=[[P[(q,v)] for v in f] for q,f in enumerate(F)]; B=[False]*len(F2)
    for (a,b),q in he.items():
        if a<b and E[(a,b)]:
            r=he[(b,a)]; c=[P[(q,b)],P[(q,a)],P[(r,a)],P[(r,b)]]; c=[x for i,x in enumerate(c) if x!=c[i-1]]
            if len(c)>2: F2.append(c); B.append(True)
    at={}
    for q,f in enumerate(F):
        for i,v in enumerate(f): at.setdefault(v,{})[q]=(f[i-1],f[(i+1)%len(f)])
    for v,fs in at.items():
        if len(fs)<3: continue
        st=next(iter(fs)); q=st; back=0
        while back<40:      # 열린 가장자리면 그 끝에서 시작
            r=he.get((v,fs[q][0])); back+=1
            if r is None or r==st: break
            q=r
        ring=[]; s0=q; g=0
        while g<40:
            ring.append(P[(q,v)]); g+=1; r=he.get((fs[q][1],v))
            if r is None or r==s0 or r not in fs: break
            q=r
        ring=ring[::-1]; ring=[x for i,x in enumerate(ring) if x!=ring[i-1]]
        if len(set(ring))>2: F2.append(ring); B.append(True)
    use=sorted({i for f in F2 for i in f}); mp={o:i for i,o in enumerate(use)}; return np.array([W[i] for i in use]),[[mp[i] for i in f] for f in F2],B
def convex(P,lim=.12):         # 볼록 껍질을 넓적한 면으로 모은다
    from scipy.spatial import ConvexHull
    P=np.unique(np.round(np.asarray(P,float),5),axis=0)
    try: H=ConvexHull(P)
    except Exception: H=ConvexHull(P+np.random.default_rng(1).random(P.shape)*1e-4)
    T=[]; 
    for t,e in zip(H.simplices,H.equations): a,b,c=P[t]; T.append(list(t) if np.cross(b-a,c-a)@e[:3]>0 else list(t)[::-1])
    n=np.array([_nrm(P[t]) for t in T]); ar=np.array([np.linalg.norm(np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]])) for t in T]); par=list(range(len(T))); Nn=[n[i]*ar[i] for i in range(len(T))]
    def fd(i):
        while par[i]!=i: i=par[i]
        return i
    he={(t[i],t[(i+1)%3]):q for q,t in enumerate(T) for i in range(3)}; ed=sorted((1-float(n[q]@n[he[(b,a)]]),q,he[(b,a)]) for (a,b),q in he.items() if a<b)
    for d,q,r in ed:
        a,b=fd(q),fd(r)
        if a==b: continue
        if math.acos(max(-1,min(1,1-d)))>lim: break
        u,w=Nn[a]/np.linalg.norm(Nn[a]),Nn[b]/np.linalg.norm(Nn[b])
        if u@w>math.cos(lim*1.4): par[b]=a; Nn[a]=Nn[a]+Nn[b]
    G={}
    for q in range(len(T)): G.setdefault(fd(q),[]).append(q)
    F=[]
    for g in G.values():
        ds={(T[q][i],T[q][(i+1)%3]) for q in g for i in range(3)}; bd={a:b for a,b in ds if (b,a) not in ds}
        if not bd: continue
        s=next(iter(bd)); L=[s]; c=bd[s]; k=0
        while c!=s and k<200 and c in bd: L.append(c); c=bd[c]; k+=1
        if len(L)>2 and c==s and len(L)==len(bd): F.append(L)
        else: F+= [T[q] for q in g]
    use=sorted({i for f in F for i in f}); mp={o:i for i,o in enumerate(use)}; return P[use],[[mp[i] for i in f] for f in F]
def _bev(s,V,F,bev,seg=1,only=None): return bevel(V,F,bev)
def hull(s,pts,bev=.05,seg=1,**k):
    V,F=convex([list(p) for p in pts]); B=[False]*len(F)
    if bev>0: V,F,B=bevel(V,F,bev,.40)
    cf=k.pop('cf',None)
    if cf: k['cols']=[cf(V[f].mean(0),np.cross(V[f[1]]-V[f[0]],V[f[-1]]-V[f[0]])) for f in F]
    return s.add(V,F,bevf=B,**k)
mk.Piece._bev=_bev; mk.Piece.hull=hull
