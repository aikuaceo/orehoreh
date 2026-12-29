"""법선 그림 묶기.  python normals_pack.py units|vehicles|props [이름 …] [--full]
art/g1_depth/n/raw 의 낱장을 색 그림과 같은 자리로 놓아 g1/assets/<갈래>/<장>_n.webp(무손실, 가로세로 절반)로 쓴다."""
import sys, os, json, io, pickle, zlib; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import numpy as np; from PIL import Image; from normals_enc import *
G=os.path.abspath(HERE+'/../..'); RAW=G+'/art/g1_depth/n/raw'; C=64
def webp(rgb,path=None,me=6 if '--best' in sys.argv else 4):
    b=io.BytesIO(); Image.fromarray(rgb).save(b,'WEBP',lossless=True,quality=100,method=me,exact=True)
    if path: t=path+'.tmp'; open(t,'wb').write(b.getvalue()); os.replace(t,path)
    return len(b.getvalue())
def load(id): return pickle.loads(zlib.decompress(open(f'{RAW}/{id}.z','rb').read()))
SM,SKIN,LAM=5,.3,.03                                     # 병사: 고르게 하는 횟수, 살의 기울기, 면으로 모으는 힘
def unit_cells(id,full=False,sm=None,lam=None):
    o=load(id); n=o['n'].astype(np.float32)/127; g=o['g']; on=o['on']; m=o['m'].copy(); n=calm(n,g,m,SM if sm is None else sm,SKIN); k=g>0                # 바깥 선은 담지 않는다: 셰이더가 윤곽에서 바깥쪽 법선을 스스로 만든다(파일이 5분의 1 준다)
    if not full: n,m,k=half(n,m,k)
    m=even(m,k); return facet(n,m,k,LAM if lam is None else lam,3),m,k
def listing():
    """있는 법선 장의 목록(게임이 없는 파일을 찾지 않게). 색 그림의 이름으로 적는다"""
    L=sorted(f'{d}/{f[:-7]}.png' for d in ('units','vehicles','props') for f in os.listdir(f'{G}/g1/assets/{d}') if f.endswith('_n.webp')); json.dump(L,open(G+'/g1/assets/normals.json','w'),separators=(',',':')); t=sum(os.path.getsize(f'{G}/g1/assets/{x[:-4]}_n.webp') for x in L); print('목록',len(L),'장, 모두',t//1024,'KB'); return L
def sheet_units(png,ids,I,full=False,sm=None,lam=None):
    d0=I[ids[0]]; W=d0['cols']; H=Image.open(f'{G}/g1/assets/{png}').height; q=C if full else C//2; S=np.zeros((H//C*q,W*q,3),np.uint8)
    for id in ids:
        base=min(a['start'] for a in I[id]['anims'].values()); d,m,k=unit_cells(id,full,sm,lam); r=to_rgb(d,m,k)
        for i in range(len(r)): y,x=divmod(base+i,W); S[y*q:y*q+q,x*q:x*q+q]=r[i]
    return S
PSM,PLAM=4,.08                                          # 소품: 이엉 지붕 같은 넓은 면이 조각조각 갈라지지 않게 더 고르게
def crown(n,g,m,w=.45,sm=3):
    """나무: 잎 전체를 한 묶음으로 고르게 하고, 잎이 있는 자리 전체를 감싸는 공의 법선을 섞는다(수관 하나가 덩어리로 보이게)"""
    lf=(m==1)&(g>0); a=smooth(n,np.where(lf,1,np.where(g>0,2,0)).astype(np.uint8),1.,sm); ys,xs=np.nonzero(lf[0])
    if len(ys)<40: return a
    cy,cx=(ys.min()+ys.max())/2,(xs.min()+xs.max())/2; ry,rx=max(4,(ys.max()-ys.min())/2+1),max(4,(xs.max()-xs.min())/2+1); yy,xx=np.mgrid[0:lf.shape[1],0:lf.shape[2]]; bx=(xx-cx)/rx; by=(cy-yy)/ry; r2=np.clip(bx*bx+by*by,0,.96); b=nrm(np.stack([bx,by+.25,np.sqrt(1-r2)],-1).astype(np.float32))
    return np.where(lf[...,None],nrm(a*(1-w)+b[None]*w),a)
def is_tree(MM,GG): return (MM==1).sum()>.45*(GG>0).sum()
def put(S,x0,y0,NN,MM,GG,sm,lam,leaf=False):
    """한 그림을 절반 크기 장에 놓는다. 색 그림의 (x,y) 는 언제나 이 장의 (x>>1,y>>1) 이므로 홀수 자리에서 시작하는 그림은 한 줄 밀어서 줄인다"""
    h,w=GG.shape; py,px=y0&1,x0&1; P=((py,(py+h)&1),(px,(px+w)&1)); n=np.pad(NN,P+((0,0),))[None].astype(np.float32)/127; g=np.pad(GG,P)[None]; m=np.pad(MM,P)[None]; n=crown(n,g,m) if leaf else smooth(n,g,1.,sm) if sm else n
    n,m,k=half(n,m,g>0); m=even(m,k); d=facet(n,m,k,lam,4); r=to_rgb(d,m,k)[0]; y,x=y0>>1,x0>>1; q=S[y:y+r.shape[0],x:x+r.shape[1]]; k=k[0][:q.shape[0],:q.shape[1]]; q[k]=r[:q.shape[0],:q.shape[1]][k]
def pack_vehicles(names):
    I=json.load(open(G+'/g1/assets/vehicles/index.json')); by={}; tot=0
    for i,d in I.items(): by.setdefault(d['png'],[]).append(i)
    for png,ids in by.items():
        name=png.split('/')[-1][:-4]; have=[i for i in ids if os.path.exists(f'{RAW}/v_{i}.z')]
        if names and name not in names or not have: continue
        if len(have)<len(ids): print(name,'아직 없음',[i for i in ids if i not in have])
        im=Image.open(f'{G}/g1/assets/{png}').convert('RGBA'); al=np.asarray(im)[...,3]; S=np.zeros(((al.shape[0]+1)//2,(al.shape[1]+1)//2,3),np.uint8); bad=0; al_n=0
        for i in have:
            d=I[i]; o=load('v_'+i); cw,ch=d['cell']; ax,ay=d.get('at') or (0,0)
            for part,L in o.items():
                if part not in d['parts']: continue
                for k,(NN,MM,GG,on) in enumerate(L): r,c=divmod(d['parts'][part]['start']+k,d['cols']); x0,y0=ax+c*cw,ay+r*ch; bad+=int(((al[y0:y0+ch,x0:x0+cw]>0)!=on).sum()); al_n+=int(on.sum()); put(S,x0,y0,NN,MM,GG,1,.05)
        n=webp(S,f'{G}/g1/assets/vehicles/{name}_n.webp' if '--dry' not in sys.argv else None); tot+=n; print(name,S.shape[1],'x',S.shape[0],n//1024,'KB','윤곽이 다른 도트',bad,'/',al_n,flush=True)
    return tot
def pack_props(names):
    I=json.load(open(G+'/g1/assets/props/index.json')); by={}; tot=0
    for i,d in I.items(): by.setdefault(d['png'],[]).append(i)
    for png,ids in by.items():
        name=png.split('/')[-1][:-4]
        if names and name not in names: continue
        im=Image.open(f'{G}/g1/assets/{png}').convert('RGBA'); al=np.asarray(im)[...,3]; S=np.zeros(((al.shape[0]+1)//2,(al.shape[1]+1)//2,3),np.uint8); bad=[]; ok=0; none=[]
        for i in ids:
            d=I[i]
            if d.get('flat') or not os.path.exists(f'{RAW}/p_{i}.z'): none.append(i); continue
            fr=load('p_'+i); R=[f['rect'] for f in d['frames']] if d.get('frames') else [d['rect']]
            for (NN,MM,GG,on),(x,y,w,h) in zip(fr,R):
                if NN is None: none.append(i); break
                a=al[y:y+h,x:x+w]>0
                if on.shape!=a.shape or (on!=a).mean()>.04: bad.append((i,on.shape,a.shape)); break
                put(S,x,y,NN,MM,GG,PSM,PLAM,is_tree(MM,GG))
            else: ok+=1
        if not ok: continue
        n=webp(S,f'{G}/g1/assets/props/{name}_n.webp' if '--dry' not in sys.argv else None); tot+=n; print(name,S.shape[1],'x',S.shape[0],n//1024,'KB','담음',ok,'없음',len(none),none[:6],'어긋남',len(bad),bad[:8],flush=True)
    return tot
if __name__=='__main__':
    kind=sys.argv[1]; a=[q for q in sys.argv[2:] if q[0]!='-']; full='--full' in sys.argv; tot=0
    if kind=='units':
        I=json.load(open(G+'/g1/assets/units/index.json')); by={}
        for i,d in I.items(): by.setdefault(d['png'],[]).append(i)
        for png,ids in by.items():
            name=png.split('/')[-1][:-4]
            if a and name not in a: continue
            if not all(os.path.exists(f'{RAW}/{i}.z') for i in ids): continue
            S=sheet_units(png,ids,I,full); n=webp(S,f'{G}/g1/assets/units/{name}_n.webp' if '--dry' not in sys.argv else None); tot+=n; print(name,S.shape[1],'x',S.shape[0],n//1024,'KB'); sys.stdout.flush()
    elif kind=='vehicles': tot=pack_vehicles(a)
    elif kind=='props': tot=pack_props(a)
    print('합계',tot//1024,'KB')
    if '--dry' not in sys.argv: listing()
