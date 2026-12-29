"""병사 그림판 내보내기.  build.py 는 한 사람 한 장(원판)을 art/g1soldiers/sheets/ 에 굽고, 여기서 g1/assets/units/ 로 내보낸다.
  python pack.py              지금 방식 그대로 다시 내보내기
  python pack.py --merged     네댓 명씩 한 장으로 모으기(88장 → 35장, sheet_*.png)
  python pack.py --single     한 사람 한 장
  python pack.py --clean      index.json 이 가리키지 않는 내 옛 그림을 지운다(바꾼 뒤 몇 분 지나서)
  python pack.py --merged --to 폴더   시험용으로 다른 폴더에 내보내기
한 장에 모아도 약속(g1.md 5장)은 같다: 칸 번호 = anim.start + 방향*n + 장면, 가로 칸 수 = cols. start 만 뒤로 밀린다."""
import sys, os, json, fcntl
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../..'); MAST=ROOT+'/art/g1soldiers/sheets'; OUT=ROOT+'/g1/assets/units'; C=64; W=32
# 마흔다섯 전투에서 늘 함께 불리는 사람끼리만 묶는다(art/g1soldiers/mem.mjs 로 쟀다: 한 판에 푸는 양이 한 장씩일 때보다 5% 안쪽으로만 늘어난다).
# 여기에 없는 사람은 한 사람 한 장으로 나간다. 이름이 sheet_ 로 시작해야 atlas.js 가 한 번만 풀어 나눠 쓴다.
GROUPS=dict(
 aid='rok_medic porter', rok_a='rok_rifle rok_bar rok_scout', rok_b='rok_officer rok_mg rok_mortar rok_at rok_engineer', rok_c='police rok_sailor',
 rokw_a='rokw_rifle rokw_bar rokw_scout', rokw_b='rokw_officer rokw_mg rokw_mortar', rokw_c='rokw_medic rokw_engineer rokw_at porterw',
 nk_a='nk_rifle nk_smg nk_mg nk_officer', nk_b='nk_at nk_crew', pva_a='pva_rifle pva_smg pva_mg', pva_b='pva_grenadier pva_officer pva_bugler', pvas='pvas_rifle pvas_smg pvas_mg',
 us_a='us_rifle us_mg', us_b='us_officer us_medic', usw_b='usw_mg usw_officer usw_medic', un_a='au_rifle ca_rifle nz_rifle eth_rifle', un_b='uk_rifle be_rifle ph_rifle', un_c='fr_rifle frw_rifle nl_rifle nlw_rifle',
 un_d='gr_rifle grw_rifle th_rifle thw_rifle', un_e='co_rifle cow_rifle in_medic', un_f='turk_rifle turks_rifle ukw_rifle',
 civ='civ_man civ_woman civ_child civ_elder civ_granny', civ_b='civ_seaman civ_trainman', civw='civw_man civw_woman civw_child civw_elder civw_granny')
GROUPS={'sheet_'+k:v.split() for k,v in GROUPS.items()}
def indexed(a,path):
    h,w=a.shape[:2]; on=a[...,3]>0; key=(a[...,0].astype(np.int32)<<16)|(a[...,1].astype(np.int32)<<8)|a[...,2]; key[~on]=-1
    u,inv=np.unique(key,return_inverse=True); inv=inv.reshape(h,w); assert len(u)<=256,(path,len(u)); 
    if u[0]!=-1: u=np.concatenate([[-1],u]); inv=inv+1
    im=Image.fromarray(inv.astype(np.uint8),'P'); im.putpalette([v for k in u for v in ([0,0,0] if k<0 else [k>>16&255,k>>8&255,k&255])]); t=path+'.tmp'; im.save(t,'PNG',optimize=True,transparency=0); os.replace(t,path); return len(u)
def size(d): return max(max(a['start']+5*a['n'],a['mir']+3*a['n'] if 'mir' in a else 0) for a in d['anims'].values())
def cells(id,d):
    im=np.array(Image.open(f'{MAST}/{id}.png').convert('RGBA')); n=size(d); q=d['cols']; return [im[i//q*C:i//q*C+C,i%q*C:i%q*C+C] for i in range(n)]
def group(name,ids,J,out,write=True):
    """여러 사람의 칸을 한 줄로 이어 붙인다. write=False 면 목록 값만 셈한다"""
    L=[]; R={}; off=0
    for id in ids:
        d=json.loads(json.dumps(J[id])); n=size(d)
        if write: L+=cells(id,d)
        d.update(png=f'units/{name}.png',cols=W)
        for a in d['anims'].values():
            a['start']+=off
            if 'mir' in a: a['mir']+=off
        R[id]=d; off+=n
    if write:
        S=np.zeros(((len(L)+W-1)//W*C,W*C,4),np.uint8)
        for k,c in enumerate(L): y,x=divmod(k,W); S[y*C:y*C+C,x*C:x*C+C]=c
        n=indexed(S,f'{out}/{name}.png'); print(f'{name:12s} {len(ids)}명 {len(L)}칸 {S.shape[1]}x{S.shape[0]} {n}색 {os.path.getsize(f"{out}/{name}.png")//1024} KB')
    return R
def publish(ids=None,mode=None,out=OUT):
    """원판에서 고른 사람(없으면 모두)을 내보낸다. mode 를 안 적으면 지난번 방식"""
    os.makedirs(out,exist_ok=True); mf=MAST+'/mode.txt'; old=open(mf).read().strip() if os.path.exists(mf) else 'single'; mode=mode or old
    with open(MAST+'/publish.lock','w') as l:
        fcntl.flock(l,fcntl.LOCK_EX); J=json.load(open(MAST+'/index.json')); I={}; fresh=out!=OUT or mode!=old; miss=lambda f:fresh or not os.path.exists(f'{out}/{f}.png')
        if mode=='single':
            for i in J:
                I[i]=J[i]
                if ids is None or i in ids or miss(i): b=open(f'{MAST}/{i}.png','rb').read(); t=f'{out}/{i}.png.tmp'; open(t,'wb').write(b); os.replace(t,f'{out}/{i}.png')
        else:
            for name,g in GROUPS.items(): I.update(group(name,g,J,out,ids is None or any(i in ids for i in g) or miss(name)))
            for i in set(J)-set(I):
                I[i]=J[i]
                if ids is None or i in ids or miss(i): b=open(f'{MAST}/{i}.png','rb').read(); t=f'{out}/{i}.png.tmp'; open(t,'wb').write(b); os.replace(t,f'{out}/{i}.png')
        I={k:I[k] for k in sorted(I) if k in J}; t=out+'/index.json.tmp'; open(t,'w').write(json.dumps(I,ensure_ascii=False,separators=(',',':'))); os.replace(t,out+'/index.json')
        if out==OUT: open(mf,'w').write(mode)
    return I
def clean():
    I=json.load(open(OUT+'/index.json')); use={d['png'].split('/')[-1] for d in I.values()}; mine={f'{i}.png' for i in json.load(open(MAST+'/index.json'))}|{f'{g}.png' for g in GROUPS}
    gone=[f for f in sorted(mine) if f not in use and os.path.exists(f'{OUT}/{f}')]
    for f in gone: os.remove(f'{OUT}/{f}')
    print('지운 옛 그림',len(gone))
if __name__=='__main__':
    a=sys.argv[1:]
    if '--clean' in a: clean()
    else: out=a[a.index('--to')+1] if '--to' in a else OUT; I=publish(mode='merged' if '--merged' in a else 'single' if '--single' in a else None,out=os.path.abspath(out)); print(len(I),'명',len({d['png'] for d in I.values()}),'장',sum(os.path.getsize(f'{out}/'+p.split('/')[-1]) for p in {d['png'] for d in I.values()})//1024,'KB')
