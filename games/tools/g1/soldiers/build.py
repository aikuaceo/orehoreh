"""병사 그림판 굽기.  python build.py [id …]   (없으면 모두)
원판: art/g1soldiers/sheets/<id>.png (색 번호 PNG, 64x64 칸, 가로 16칸) 와 index.json → pack.py 가 g1/assets/units/ 로 내보낸다"""
import sys, os, json, time, fcntl
from units import *; from PIL import Image
import pack
OUTD=pack.MAST; COLS=16
from core import CELL,AX,AY
def save_png(a,path):
    """RGBA → 색 번호 PNG(반투명 없음, 0번 = 투명)"""
    h,w=a.shape[:2]; on=a[...,3]>0; key=(a[...,0].astype(np.int32)<<16)|(a[...,1].astype(np.int32)<<8)|a[...,2]; key[~on]=-1
    u,inv=np.unique(key,return_inverse=True); inv=inv.reshape(h,w); assert len(u)<=256,(path,len(u))
    if u[0]!=-1: u=np.concatenate([[-1],u]); inv=inv+1
    im=Image.fromarray(inv.astype(np.uint8),'P'); pal=[]
    for k in u: pal+=[0,0,0] if k<0 else [k>>16&255,k>>8&255,k&255]
    im.putpalette(pal); im.save(path,optimize=True,transparency=0); return len(u)
# 병종마다 걷는·뛰는 빠르기(px/초, g1/js/data/units.js 와 같은 값). 발이 미끄러지지 않게 재생 빠르기를 여기에 맞춘다.
PACE=dict(rifle=(46,80),bar=(44,74),mg=(34,56),mortar=(34,58),at=(42,68),engineer=(44,74),medic=(50,86),scout=(52,94),sniper=(42,70),officer=(48,84),porter=(42,64),porterw=(42,64),nurse=(48,84),smg=(52,92),crew=(44,74),grenadier=(50,90),bugler=(48,84),man=(34,64),seaman=(34,64),trainman=(34,64),granny=(26,46),woman=(34,60),elder=(26,46),child=(32,58))
STEP=(3.88,5.9)      # 디딘 발이 한 장면에 뒤로 가는 거리(px): 걷기, 달리기
def pace(id,J):
    v=PACE.get([k for k in id.split('_') if k not in ('b','c','d','w')][-1],(46,80))
    for a,q,d in (('walk',v[0],STEP[0]),('run',v[1],STEP[1])):
        if a in J['anims']: J['anims'][a]['fps']=round(q/d)
    return J
MIR=('rok_medic','rokw_medic','nurse','rokw_nurse','us_medic','usw_medic')      # 철모에 글자가 있는 병사: 뒤집어 쓰는 세 방향(SE E NE)을 글자를 거꾸로 찍어 한 벌 더 굽는다 → anims.<동작>.mir
def bake(id):
    u=get(id); start=0; cells=[]; J=dict(png=f'units/{id}.png',cell=[CELL,CELL],cols=COLS,anchor=[AX,AY],anims={}); mz={}; clip=0; moved=0; rel=None
    for a,(f,n,fps,loop) in u.A.items():
        J['anims'][a]=dict(start=start,n=n,fps=fps,loop=bool(loop)); m=[]
        for i in range(5):
            P=f(i,u.H); assert len(P)==n,(id,a,len(P),n)
            for j,p in enumerate(P):
                im,(dx,dy)=draw_fit(u,p,i); cells.append(im); moved=max(moved,abs(dx),abs(dy)); clip+=int((im[0,:,3]>0).any()|(im[-1,:,3]>0).any()|(im[:,0,3]>0).any()|(im[:,-1,3]>0).any())
                if a in ('aim','fire','crouch','crouchfire'): q=muzzle(u,p,i); m.append(q and [q[0]+dx,q[1]+dy])
                if a=='throw' and j==3: q=project(p.hand['r']+(0,2.4,0),YAW[i]); rel=(rel or [])+[[int(round(q[0]))+dx,int(round(q[1]))+dy]]
        if m and m[0]: mz[a]=m
        start+=5*n
    if id in MIR:
        u.mark={k:(x,y,[r[::-1] for r in rows]) for k,(x,y,rows) in u.mark.items()}
        for a,(f,n,fps,loop) in u.A.items():
            J['anims'][a]['mir']=start; start+=3*n
            for i in (1,2,3): cells+=[draw_fit(u,p,i)[0] for p in f(i,u.H)]
    pace(id,J)
    if mz: J['muzzle']=mz
    if rel: J['release']=dict(throw=dict(frame=4,pos=rel))
    rows=(len(cells)+COLS-1)//COLS; S_=np.zeros((rows*CELL,COLS*CELL,4),np.uint8)
    for k,c in enumerate(cells): y,x=divmod(k,COLS); S_[y*CELL:(y+1)*CELL,x*CELL:(x+1)*CELL]=c
    os.makedirs(OUTD,exist_ok=True); nc=save_png(S_,f'{OUTD}/{id}.png'); return J,len(cells),nc,(clip,moved)
def merge(new):
    """여러 작업이 같이 돌아도 index.json 이 깨지지 않게 잠그고 합친다"""
    p=f'{OUTD}/index.json'
    with open(os.path.join(os.path.dirname(SO_),'index.lock'),'w') as l:
        fcntl.flock(l,fcntl.LOCK_EX); d={}
        try: d=json.load(open(p))
        except Exception: pass
        d.update(new); d={k:d[k] for k in sorted(d)}; t=p+'.tmp'; open(t,'w').write(json.dumps(d,ensure_ascii=False,separators=(',',':'))); os.replace(t,p)
from core import SO as SO_
if __name__=='__main__':
    if sys.argv[1:]==['--pace']: merge({k:pace(k,v) for k,v in json.load(open(f'{OUTD}/index.json')).items()}); pack.publish([]); print('걸음 빠르기만 고침'); sys.exit()
    ids=sys.argv[1:] or list(U)
    for id in ids:
        t=time.time(); J,n,nc,clip=bake(id); merge({id:J}); pack.publish([id]); print(id,n,'장면',nc,'색',os.path.getsize(f'{OUTD}/{id}.png')//1024,'KB','%.1fs'%(time.time()-t),('칸 가장자리에 닿음 %d'%clip[0]) if clip[0] else '',('가장 많이 옮긴 거리 %d'%clip[1]) if clip[1] else '')
