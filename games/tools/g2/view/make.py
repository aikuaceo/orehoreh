# 무기 만들기: python -I make.py bake|paint|all <모듈> <변형> <이름> [res_h] [--fast]
#  bake: 모양 → UV 한 장 → 굽기 → GLB(JSON 포장), art/g2view/<이름>.npz    paint: npz → 텍스처 3장 (<이름>_c/_n/_m.jpg)
import sys,os,json,base64,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np
G=os.path.abspath(os.path.join(H,'../../..')); ART=G+'/art/g2view/'; OUT=G+'/g2/assets/view/'
step,mod,var,name=sys.argv[1:5]; fast='--fast' in sys.argv; res=int(sys.argv[5]) if len(sys.argv)>5 and sys.argv[5].isdigit() else 2048
import importlib; M=importlib.import_module(mod); t0=time.time()
def log(*a): print('[%.1fs]'%(time.time()-t0),*a,flush=True)
#  geo → n → ao (→ ao 2 …) → join : 굽기를 짧은 일 여러 개로 나눈 것. .blend 와 작은 npz 로 이어 간다
BL=ART+name+'.blend'
if step=='geo':
    import bake as B; from kit import *
    M.build(var) if var!='-' else M.build(); ob,info=B.join_pack(margin=getattr(M,'MARGIN',.0022)); arr=B.arrays(ob); n={}
    for i,x in enumerate(info): n[x['node']]=n.get(x['node'],0)+int((arr['part']==i).sum())
    log('tris',n,sum(n.values())); json.dump(n,open(ART+name+'_tris.json','w')); np.savez(ART+name+'_geo.npz',info=json.dumps(info),**arr); ob.name='J'; import bpy
    # 켜고 끄는 부품(겨울 헝겊 등)은 멀리 떼어 놓고 구워 서로 그늘을 남기지 않게 한다
    AP=list(getattr(M,'APART',('wrap',))); off={i:(k if x['node']=='wrap' else 40+4*AP.index(x['node'])) for k,(i,x) in enumerate([(i,x) for i,x in enumerate(info) if x['node'] in AP])}
    if off:
        me=ob.data; vo=np.zeros(len(me.vertices)); pa=me.attributes['part'].data
        for q in me.polygons:
            k=off.get(pa[q.index].value)
            if k is not None:
                for v in q.vertices: vo[v]=3+k
        for i in np.nonzero(vo)[0]: me.vertices[int(i)].co.x+=vo[i]
    bpy.ops.wm.save_as_mainfile(filepath=BL,compress=False)
    for f in os.listdir(ART):
        if f.startswith(name+'_bk_'): os.remove(ART+f)
if step in('n','ao'):
    import bake as B, bpy; bpy.ops.wm.open_mainfile(filepath=BL); ob=bpy.data.objects['J']; k=next((a[2:] for a in sys.argv if a.startswith('k=')),'1'); bpy.context.scene.cycles.seed=int(k)*17; rs=next((int(a[2:]) for a in sys.argv if a.startswith('s=')),6 if step=='n' else 12)
    mp=B.cycles_maps(ob,res,1024 if res>1024 else 512,rs,rs,which=(step,),**getattr(M,'BAKE',{})); np.save(ART+name+'_bk_%s_%s.npy'%(step,k),mp[step].astype(np.float16)); log('baked',step,k)
if step=='join':
    g=dict(np.load(ART+name+'_geo.npz')); mp={}
    for t in('n','ao'): fs=[ART+f for f in sorted(os.listdir(ART)) if f.startswith(name+'_bk_'+t+'_')]; mp['map_'+t]=np.mean([np.load(f).astype(np.float32) for f in fs],0).astype(np.float16)
    np.savez(ART+name+'.npz',**g,**mp); log('joined',[k for k in mp])
if step in('bake','all'):
    import bake as B; from kit import *
    M.build(var) if var!='-' else M.build(); info0=[dict(o) for o in []]
    n={}
    ob,info=B.join_pack(margin=getattr(M,'MARGIN',.0022)); log('pack',len(info))
    for p in ob.data.polygons: pass
    arr=B.arrays(ob)
    for i,x in enumerate(info): n[x['node']]=n.get(x['node'],0)+int((arr['part']==i).sum())
    log('tris',n,sum(n.values())); json.dump(n,open(ART+name+'_tris.json','w'))
    # 유리(lens)는 굽지 않는다
    mp=B.cycles_maps(ob,1024 if fast else res,512 if fast else 1024,6 if fast else 12,16 if fast else 48,**getattr(M,'BAKE',{})); log('baked')
    np.savez(ART+name+'.npz',info=json.dumps(info),**arr,**{'map_'+k:v.astype(np.float16) for k,v in mp.items()})
    B.export_glb(ob,info,ART+name+'.glb',pivots=getattr(M,'PIVOTS',{})); b=open(ART+name+'.glb','rb').read(); open(OUT+name+'.json','w').write(json.dumps({'b64':base64.b64encode(b).decode()})); log('glb',len(b)//1024,'KB')
if step in('paint','all'):
    from paint import *; from PIL import Image
    z=np.load(ART+name+'.npz'); info=json.loads(str(z['info'])); A=Atlas(res,z['uv'].astype(np.float64),z['p'],z['n'],z['part']); log('raster',A.n_, '%.0f%%'%(100*A.n_/res/res))
    def up(m):
        m=m.astype(np.float32)
        if m.shape[0]!=res: m=np.stack([np.asarray(Image.fromarray(m[...,c]).resize((res,res),Image.BICUBIC)) for c in range(3)],2)
        return m
    ao=up(z['map_ao'])[A.idx]; A.ao=np.clip(ao[:,0],0,1); A.cav=np.clip(ao[:,1],0,1); A.edge=np.clip((1-ao[:,2])*1.0,0,1); nb=up(z['map_n']); A.info=info
    mats=np.array([i['mat'] for i in info]); names=np.array([i['name'] for i in info])
    A.bymat=lambda m: np.isin(A.pt,np.nonzero(mats==m)[0]); A.byname=lambda *k: np.isin(A.pt,[i for i,x in enumerate(names) if any(x==q or (q.endswith('*') and x.startswith(q[:-1])) for q in k)])
    M.paint(A,var); log('painted'); A.out(OUT+name,nb,q=getattr(M,'Q',(84,86,80))); log('saved',[os.path.getsize(OUT+name+s)//1024 for s in('_c.jpg','_n.jpg','_m.jpg')])
