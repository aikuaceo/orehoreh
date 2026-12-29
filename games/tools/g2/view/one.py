# 무기 하나를 한 번에: 모양 → UV → 굽기(C) → 칠 → 게임 파일.  python -I one.py <모듈> <변형|-> <이름> [res=2048] [only=geo,bake,paint,pack] [out=] [k=28]
import sys,os,json,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np, importlib, fast as F
G=os.path.abspath(os.path.join(H,'../../..')); ART=G+'/art/g2view/'; OUT=G+'/g2/assets/view/'
a=[x for x in sys.argv[1:] if '=' not in x]; kw=dict(x.split('=',1) for x in sys.argv[1:] if '=' in x); mod,var,name=a[:3]; res=int(kw.get('res',2048)); only=kw.get('only','geo,bake,paint,pack').split(','); K=int(kw.get('k',12)); OUT=kw.get('out',OUT); t0=time.time(); M=importlib.import_module(mod)
def log(*x): print('[%.1fs]'%(time.time()-t0),*x,flush=True)
if 'geo' in only:
    from kit import *
    M.build(var) if var!='-' else M.build(); g,info,st=F.geo(PARTS,getattr(M,'MARGIN',.0022)); n={}
    for i,x in enumerate(info): n[x['node']]=n.get(x['node'],0)+int((g['part']==i).sum())
    log('tris',n,sum(n.values()),st); json.dump(n,open(ART+name+'_tris.json','w')); np.savez(ART+name+'_geo.npz',info=json.dumps(info),**g)
if 'bake' in only:
    g=dict(np.load(ART+name+'_geo.npz')); info=json.loads(str(g['info'])); mp=F.bake(g,info,res,K=K,optional=getattr(M,'APART',('wrap','round')),**getattr(M,'BAKE',{})); log('baked','cpu %.1f'%time.process_time(),'near %.2f hard %d'%(mp['near'],mp['hard'])); np.savez(ART+name+'.npz',**g,map_n=mp['n'],map_ao=mp['ao'])
if 'paint' in only:
    from paint import *; from PIL import Image
    z=np.load(ART+name+'.npz'); info=json.loads(str(z['info'])); A=Atlas(res,z['uv'].astype(np.float32),z['p'],z['n'],z['part']); log('raster',A.n_,'%.0f%%'%(100*A.n_/res/res))
    def up(m):
        m=m.astype(np.float32)
        if m.shape[0]!=res: m=np.stack([np.asarray(Image.fromarray(m[...,c]).resize((res,res),Image.BICUBIC)) for c in range(3)],2)
        return m
    ao=up(z['map_ao'])[A.idx]; A.ao=np.clip(ao[:,0],0,1); A.cav=np.clip(ao[:,1],0,1); A.edge=np.clip(1-ao[:,2],0,1); nb=up(z['map_n']); A.info=info
    # 부품이 맞물린 틈에서 '모서리'로 잘못 잡힌 곳을 줄인다
    A.edge*=np.clip((A.cav-.35)/.4,0,1); mats=np.array([i['mat'] for i in info]); names=np.array([i['name'] for i in info]); nodes=np.array([i['node'] for i in info])
    A.bymat=lambda m: np.isin(A.pt,np.nonzero(mats==m)[0]); A.byname=lambda *k: np.isin(A.pt,[i for i,x in enumerate(names) if any(x==q or (q.endswith('*') and x.startswith(q[:-1])) for q in k)]); A.bynode=lambda *k: np.isin(A.pt,[i for i,x in enumerate(nodes) if x in k])
    M.paint(A,var); log('painted','cpu %.1f'%time.process_time()); A.out(OUT+name,nb,q=getattr(M,'Q',(84,86,80))); log('saved',[os.path.getsize(OUT+name+s)//1024 for s in('_c.jpg','_n.jpg','_m.jpg')])
if 'pack' in only:
    if 'geo' not in only:   # 탄띠처럼 build() 가 회전축을 더하는 무기가 있다
        from kit import *; M.build(var) if var!='-' else M.build()
    import export as X; p=ART+name+'_pose.json'; ME=getattr(M,'META',{}); meta=dict(poses=json.load(open(p)) if os.path.exists(p) else {},**ME.get(name,ME.get('*',{}))); n=X.weapon(OUT+name+'.json',ART+name+'.npz',getattr(M,'PIVOTS',{}),meta); log(name,n//1024,'KB',os.path.getsize(OUT+name+'.json')//1024,'KB json')
