# 손 모양: wool(모직 장갑), mitten(방아쇠 손가락이 있는 벙어리), bare(맨손)
from arms import *
def glove(kind,sub=2,tgt=None):
    ob,J,TIP,L=glove_base(sub if kind!='bare' else 2,cut=-.075); V,F,W=read(ob); N=vnormals(V,F); AX=axes(J,TIP); fw=W[:,2:].sum(1); tgt=tgt or dict(wool=6200,mitten=5200,bare=7000)[kind]
    if kind=='wool':
        tipw=np.clip(sum(W[:,4+3*k] for k in range(5))*1.2,0,1); V=smooth(V,F,3*(4 if sub==2 else 1),.5,tipw); V=V+vnormals(V,F)*(.0019+.0004*fw)[:,None]; V=smooth(V,F,2,.35)
        # 마디 안쪽에 접힌 살, 손등 쪽 주름
        V=joint_folds(V,F,W,J,AX,.0007)
    if kind=='mitten': ob,V,F,W=mitten(ob,V,F,W,J,TIP,AX)
    me=ob.data; me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update()
    n=sum(len(p.vertices)-2 for p in me.polygons); m=ob.modifiers.new('d','DECIMATE'); m.ratio=min(1,tgt/n); m.use_collapse_triangulate=True; apply(ob); return ob,J,TIP,L,None
def joint_folds(V,F,W,J,AX,h):
    N=vnormals(V,F); o=np.zeros(len(V))
    for k in range(5):
        for i in (1,2):
            b=2+3*k+i; dd=(V-J[b])@AX[b][2]; w=np.clip(W[:,b-1]+W[:,b],0,1); pal=N@AX[b][1]
            o+=w*h*(np.exp(-((dd+.0052)/.0020)**2)+np.exp(-((dd-.0052)/.0020)**2)-1.1*np.exp(-(dd/.0018)**2))*np.clip(.55+.6*pal,0,1.2)
    return V+N*o[:,None]
def mitten(ob,V,F,W,J,TIP,AX):
    """가운데·약지·새끼 손가락을 붙이고 복셀로 다시 떠서 두툼한 벙어리장갑으로. 검지와 엄지는 따로."""
    q=np.stack([np.eye(3)]*17)
    for k,a in ((2,4),(3,-1),(4,-8)): q[2+3*k]=rot(AX[2+3*k][1],math.radians(a))
    q[2+3]=rot(AX[5][1],math.radians(-9)); R,p=fk(J,q); V=skin(V,W,J,R,p); N=vnormals(V,F); th=W[:,2:5].sum(1); ix=W[:,5:8].sum(1); rest=W[:,8:17].sum(1); V=V+N*(.0052+.0010*rest)[:,None]
    me=ob.data; me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update(); W0=W; P0=V.copy()
    m=ob.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.0026; m.use_smooth_shade=True; apply(ob); 
    V,F,_=read(ob); from scipy.spatial import cKDTree; dd,ii=cKDTree(P0).query(V,k=6); wi=1/np.maximum(dd,1e-4)**2; wi/=wi.sum(1,keepdims=True); W=(W0[ii]*wi[...,None]).sum(1)
    for i in range(3): g=W[:,[8+i,11+i,14+i]].sum(1)   # 세 손가락의 무게는 그대로(자세에서 셋을 평균한다)
    V=smooth(V,F,10,.5); ob.vertex_groups.clear()
    for b in range(17):
        g=ob.vertex_groups.new(name=BONES[b])
        for i in np.nonzero(W[:,b]>2e-3)[0]: g.add([int(i)],float(W[i,b]),'REPLACE')
    # 두툼한 솜 주름
    from paint import fbm; n=vnormals(V,F); V=V+n*(fbm(V.astype(np.float32)*np.array([1,.8,1],np.float32),48,3,2)*.0011)[:,None]; return ob,V,F,W
def seam_key(kind,V,F,W,N,pal,AX):
    return np.array([pal[f].mean() for f in F])>0
