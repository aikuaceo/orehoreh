"""상반신 굽기: python bakebust.py [id …]  (id 없으면 모두. id 를 적으면 그 사람만 다시 그리고 나머지는 갈무리해 둔 그림을 쓴다)
결과: g1/assets/units/bust/a.png b.png … (여러 사람을 한 장에 모은 색 번호 PNG) + index.json
  { id: {png, w, h(그 장의 크기), name, moods:{표정:[x,y,w,h]}, face:[x,y,w,h], right?:{표정:[x,y,w,h]}, winter?:'겨울 옷을 입은 사람의 id'} }
  right: 화면 오른쪽 자리(좌우를 뒤집어 보여 주는 자리)용. 글자와 깃발을 미리 거꾸로 그려 두어 뒤집으면 바로 보인다"""
import os, sys, json, time
from busts import *
from build import save_png
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.normpath(os.path.join(HERE,'../../../g1/assets/units/bust')); KEEP=os.path.normpath(os.path.join(HERE,'../../../art/g1soldiers/bust_cache')); ORDER=('normal','tense','smile','sad'); COLS=8
def moods(w): return [m for m in ORDER if m in w.moods]
def cells(w): return [(m,False) for m in moods(w)]+([(m,True) for m in moods(w)] if w.asym() else [])
def draw(id):
    w=CAST[id]; a=np.stack([w.art(m,r) for m,r in cells(w)]); os.makedirs(KEEP,exist_ok=True); np.savez_compressed(os.path.join(KEEP,id+'.npz'),a=a); return a
def colors(a): p=a[a[...,3]>0][:,:3].astype(np.int32); return set((p[:,0]<<16|p[:,1]<<8|p[:,2]).tolist())
def pack(A):
    """한 장에 색이 255가지를 넘지 않게 나눠 담는다(들어갈 수 있는 첫 장에)"""
    G=[]; K=[]
    for id,a in A.items():
        c=colors(a); g=next((i for i,k in enumerate(K) if len(k|c)<=255 and sum(len(A[q]) for q in G[i])+len(a)<=128),None)
        if g is None: G.append([id]); K.append(c)
        else: G[g].append(id); K[g]=K[g]|c
    J={'_cell':[W,W]}; tot=0
    for g,ids in enumerate(G):
        fn='abcdefgh'[g]+'.png'; pos={}; rows=[]
        for id in ids:      # 한 사람의 칸은 한 줄에 이어서. 남는 자리가 있는 첫 줄에 넣는다
            n=len(A[id]); y=next((i for i,x in enumerate(rows) if x+n<=COLS),None)
            if y is None: rows.append(0); y=len(rows)-1
            for i in range(n): pos[id,i]=(rows[y]+i,y)
            rows[y]+=n
        S=np.zeros((len(rows)*W,COLS*W,4),np.uint8)
        for (id,i),(x,y) in pos.items(): S[y*W:(y+1)*W,x*W:(x+1)*W]=A[id][i]
        nc=save_png(S,os.path.join(OUT,fn)); k=os.path.getsize(os.path.join(OUT,fn)); tot+=k; print(fn,len(ids),'명',S.shape[1],'x',S.shape[0],'색',nc,'%.0f KB'%(k/1024))
        for id in ids:
            w=CAST[id]; C=cells(w); R={r:{m:[pos[id,i][0]*W,pos[id,i][1]*W,W,W] for i,(m,q) in enumerate(C) if q==r} for r in (False,True)}
            J[id]=dict(png='units/bust/'+fn,w=S.shape[1],h=S.shape[0],name=w.name,moods=R[False],face=w.k.get('face',[30,12,73,73]))
            if R[True]: J[id]['right']=R[True]
            if id+'_w' in CAST: J[id]['winter']=id+'_w'
    p=os.path.join(OUT,'index.json'); open(p+'.tmp','w').write(json.dumps({k:J[k] for k in ['_cell']+list(CAST)},ensure_ascii=False,separators=(',',':'))); os.replace(p+'.tmp',p); print('모두 %d명 %d장 %.0f KB'%(len(J)-1,len(G),tot/1024))
if __name__=='__main__':
    want=sys.argv[1:]; A={}
    for id in CAST:
        f=os.path.join(KEEP,id+'.npz'); A[id]=draw(id) if id in want or not want or not os.path.exists(f) else np.load(f)['a']
        assert len(A[id])==len(cells(CAST[id])),id
    pack(A)
