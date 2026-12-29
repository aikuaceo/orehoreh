"""병사 그림판 내보내기.  build.py 는 한 사람 한 장(원판)을 art/g1soldiers/sheets/ 에 굽고, 여기서 g1/assets/units/ 로 내보낸다.
  python pack.py              지금 방식 그대로 다시 내보내기
  python pack.py --merged     네댓 명씩 한 장으로 모으기(88장 → 35장, sheet_*.png)
  python pack.py --single     한 사람 한 장
  python pack.py --clean      index.json 이 가리키지 않는 내 옛 그림을 지운다(바꾼 뒤 몇 분 지나서)
  python pack.py --merged --to 폴더   시험용으로 다른 폴더에 내보내기
한 장에 모아도 약속(g1.md 5장)은 같다: 칸 번호 = anim.start + 방향*n + 장면, 가로 칸 수 = cols. start 만 뒤로 밀린다."""
import sys, os, json, fcntl, colorsys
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
 lk_rok='rok_rifle_b rok_rifle_c rok_rifle_d', lk_rokw='rokw_rifle_b rokw_rifle_c', lk_nk='nk_rifle_b nk_rifle_c nk_smg_b', lk_pva='pva_rifle_b pva_rifle_c pva_smg_b', lk_pvaw='pva_rifle_w pva_smg_w',      # 같은 병과의 다른 얼굴(looks.py). 한 판에 늘 함께 부른다
 civ='civ_man civ_woman civ_child civ_elder civ_granny', civ_b='civ_seaman civ_trainman', civw='civw_man civw_woman civw_child civw_elder civw_granny')
GROUPS={'sheet_'+k:v.split() for k,v in GROUPS.items()}
# 내보낼 때만 고르는 빛깔(원판은 그대로): 국군 옷의 노르스름한 연둣빛은 풀빛 쪽으로 돌리고 낮춘다(햇빛을 받으면 노랗게 떴다), 중국군 누비옷의 노랑은 흙빛으로(노랑은 사람에게 쓰지 않는다),
# 먹선은 적은 검붉게, 우리와 함께 싸운 사람은 검푸르게. 눈에 띄지 않을 만큼만 갈라 두 무리가 섞여도 편이 읽힌다
SKIN={(0xea,0xae,0x7c),(0xc0,0x7a,0x50),(0xf9,0xd0,0xa2),(0xb6,0x68,0x3b),(0x89,0x44,0x25),(0x6e,0x3a,0x26),(0x85,0x4a,0x28)}; FOE=('nk_','pva_','pvas_'); INK={(26,18,16):(1,(50,13,9),(9,25,27)),(29,21,19):(1,(50,14,10),(11,27,29)),(18,13,12):(1,(36,9,7),(6,18,20))}
def tone(id,a):
    foe=id.startswith(FOE); rok=id.startswith(('rok','police')); civ=id.startswith(('civ','porter','rok_nurse','rokw_nurse')); on=a[...,3]>0; q=a[on][:,:3]; u,inv=np.unique(q,axis=0,return_inverse=True); v=u.copy()
    for i,c in enumerate(u.tolist()):
        k=INK.get(tuple(c)); h,s,b=colorsys.rgb_to_hsv(*[x/255 for x in c]); h*=360
        if k and not civ: v[i]=k[1] if foe else k[2]; continue
        if rok and 56<h<128 and s>.24: h+=22*min(1,max(0,(92-h)/25)); s*=.86; b*=1-.2*min(1,max(0,(b-.42)/.3))
        elif not foe and not civ and not rok and 46<h<84 and s>.28: h+=14*min(1,max(0,(84-h)/22)); s*=.93; b*=1-.12*min(1,max(0,(b-.42)/.3))      # 함께 싸운 나라의 국방색도 노랑에서 풀빛 쪽으로 조금
        elif id.startswith('pva_') and 30<h<54 and s>.46: s*=.80 if s>.6 else .88; h-=5; b*=.95
        elif id.startswith('nk_') and 26<=h<50 and s>.36 and b>.24 and tuple(c) not in SKIN: h-=5; b*=.9 if b>.5 else .95                                   # 북한군 황토색 옷은 조금 어둡고 붉게: 흙길과 모래 위에서 묻히지 않는다
        elif id.startswith('pvas_') and 40<h<52 and s>.26 and b>.24: h-=8; b*=.89; s=min(1,s*1.04)
        else: continue
        v[i]=[round(x*255) for x in colorsys.hsv_to_rgb(h/360,s,b)]
    a=a.copy(); w=a[on]; w[:,:3]=v[inv.reshape(-1)]; a[on]=w; return a
def sheet(id): return tone(id,np.array(Image.open(f'{MAST}/{id}.png').convert('RGBA')))
def indexed(a,path):
    h,w=a.shape[:2]; on=a[...,3]>0; key=(a[...,0].astype(np.int32)<<16)|(a[...,1].astype(np.int32)<<8)|a[...,2]; key[~on]=-1
    u,inv=np.unique(key,return_inverse=True); inv=inv.reshape(h,w); assert len(u)<=256,(path,len(u)); 
    if u[0]!=-1: u=np.concatenate([[-1],u]); inv=inv+1
    im=Image.fromarray(inv.astype(np.uint8),'P'); im.putpalette([v for k in u for v in ([0,0,0] if k<0 else [k>>16&255,k>>8&255,k&255])]); t=path+'.tmp'; im.save(t,'PNG',optimize=True,transparency=0); os.replace(t,path); return len(u)
def size(d): return max(max(a['start']+5*a['n'],a['mir']+3*a['n'] if 'mir' in a else 0) for a in d['anims'].values())
def cells(id,d):
    im=sheet(id); n=size(d); q=d['cols']; return [im[i//q*C:i//q*C+C,i%q*C:i%q*C+C] for i in range(n)]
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
                if ids is None or i in ids or miss(i): indexed(sheet(i),f'{out}/{i}.png')
        else:
            for name,g in GROUPS.items():
                g=[i for i in g if i in J]
                if g: I.update(group(name,g,J,out,ids is None or any(i in ids for i in g) or miss(name)))
            for i in set(J)-set(I):
                I[i]=J[i]
                if ids is None or i in ids or miss(i): indexed(sheet(i),f'{out}/{i}.png')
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
