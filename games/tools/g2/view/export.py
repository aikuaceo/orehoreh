# 게임용 가벼운 모양 파일: JSON {meta, b64}. 위치 int16, 법선 int8, UV uint16, 뼈 번호·가중치 uint8, 번호 uint16.
import numpy as np, json, base64
C3=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)   # Blender(+Y 앞,+Z 위) → three(-Z 앞,+Y 위)
def pack(path,groups,meta):
    """groups: [{name, p,n,uv,idx,(si,sw)}] 모두 three 좌표"""
    buf=b''; gs=[]
    def add(a):
        nonlocal buf
        while len(buf)%4: buf+=b'\0'
        o=len(buf); buf+=a.tobytes(); return [o,len(a.ravel())]
    for g in groups:
        p=g['p']; mn=p.min(0); mx=p.max(0); ex=np.maximum(mx-mn,1e-6); q=np.round((p-mn)/ex*65535).astype(np.uint16); q=np.concatenate([q,np.zeros((len(q),1),np.uint16)],1)
        n=np.round(np.clip(g['n'],-1,1)*127).astype(np.int8); n=np.concatenate([n,np.zeros((len(n),1),np.int8)],1); uv=np.round(np.clip(g['uv'],0,1)*65535).astype(np.uint16)
        d=dict(name=g['name'],min=[float(x) for x in mn],ext=[float(x) for x in ex],nv=len(p),pos=add(q),nor=add(n),uv=add(uv),idx=add(g['idx'].astype(np.uint16 if len(p)<65536 else np.uint32)))
        if 'si' in g: d['si']=add(g['si'].astype(np.uint8)); d['sw']=add(g['sw'].astype(np.uint8))
        gs.append(d)
    json.dump(dict(meta=dict(meta,groups=gs),b64=base64.b64encode(buf).decode()),open(path,'w'),separators=(',',':'),ensure_ascii=False); return len(buf)
def weld(p,n,uv,extra=None):
    """삼각형 모서리들을 합쳐 꼭짓점 목록과 번호로"""
    k=np.concatenate([np.round(p*2e5),np.round(n*60),np.round(uv*16384)],1).astype(np.int64)
    if extra is not None: k=np.concatenate([k,extra[:,None] if extra.ndim==1 else extra],1)
    _,first,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
    order=np.argsort(first); rank=np.empty_like(order); rank[order]=np.arange(len(order)); return first[order],rank[inv]
def arm(path,ob,V,W,J,TIP,L):
    import bake as B
    a=B.arrays(ob); p=a['p'].reshape(-1,3)@C3.T; n=a['n'].reshape(-1,3)@C3.T; uv=a['uv'].reshape(-1,2).copy(); uv[:,1]=1-uv[:,1]; vid=a['vid'].reshape(-1); f,idx=weld(p,n,uv); w=W[vid[f]]; o=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,o,1); ww/=ww.sum(1,keepdims=True); q=np.round(ww*255).astype(int); q[:,0]+=255-q.sum(1)
    pack(path,[dict(name='arm',p=p[f],n=n[f],uv=uv[f],idx=idx,si=o,sw=q)],dict(joints=(J@C3.T).round(5).tolist(),tips=(TIP@C3.T).round(5).tolist(),foreLen=L))
def weapon(path,npz,pivots,meta,lens='lens',extra_nodes=()):
    """부품(node)마다 뼈 하나. 유리는 따로."""
    z=np.load(npz,allow_pickle=True); info=json.loads(str(z['info'])); node=np.array([i['node'] for i in info])[z['part']]; names=['body']+sorted({i['node'] for i in info if i['node'] not in('body',lens)})+list(extra_nodes); G=[]
    def grp(sel,name,skin=True):
        p=z['p'][sel].reshape(-1,3).copy(); nd=np.repeat(node[sel],3); 
        for k,v in pivots.items(): p[nd==k]-=np.array(v)
        p=p@C3.T; n=z['n'][sel].reshape(-1,3)@C3.T; uv=z['uv'][sel].reshape(-1,2).copy(); uv[:,1]=1-uv[:,1]; si=np.array([names.index(x) if x in names else 0 for x in nd]); f,idx=weld(p,n,uv,si); d=dict(name=name,p=p[f],n=n[f],uv=uv[f],idx=idx)
        if skin: s4=np.zeros((len(f),4),int); s4[:,0]=si[f]; w4=np.zeros((len(f),4),int); w4[:,0]=255; d.update(si=s4,sw=w4)
        G.append(d)
    grp(node!=lens,'body'); 
    if (node==lens).any(): grp(node==lens,'lens',False)
    meta=dict(meta,nodes=names,pivots={k:(C3@np.array(v)).round(5).tolist() for k,v in pivots.items()}); return pack(path,G,meta)
