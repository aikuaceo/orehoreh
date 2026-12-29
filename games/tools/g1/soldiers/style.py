"""도트 다듬기: 명암 단계, 안쪽 선, 외곽선, 외톨이 도트 정리, 얼굴 찍기, 색표."""
import numpy as np
from geo import nrm
from core import LIGHT
# 색표: 재료 → [선, 그늘, 바탕, 밝은 곳, 빛점]. 그늘은 차갑게, 밝은 곳은 따뜻하게.
MATS={}
def mat(name,*cols,th=(.12,.70,.95)):
    MATS[name]=dict(c=[tuple(int(c[i:i+2],16) for i in (1,3,5)) for c in cols],th=th)
OUT=(26,18,16)

def shift(a,dy,dx,fill=0):
    r=np.full_like(a,fill); h,w=a.shape[:2]
    r[max(dy,0):h+min(dy,0),max(dx,0):w+min(dx,0)]=a[max(-dy,0):h+min(-dy,0),max(-dx,0):w+min(-dx,0)]; return r
N4=((1,0),(0,1),(-1,0),(0,-1))   # 위 이웃이 앞이면 dy=1 로 옮겨 본다

def tones(b,model,light=LIGHT,ks=.55):
    id=b['id']; on=id>0; S=model.surfs; ns=len(S)
    grp=np.array([0]+[s.grp for s in S[1:]])[id]; bias=np.array([0]+[s.bias for s in S[1:]],float)[id]
    flat=np.array([-1]+[(-1 if s.flat is None else s.flat) for s in S[1:]])[id]
    names=[None]+[s.mat for s in S[1:]]; d=(b['n']@light)+bias
    # 같은 표면 안에서 3x3 으로 고르게(띠가 깨끗해진다)
    acc=d*2; w=np.full(d.shape,2.)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if dy or dx: m=(shift(id,dy,dx)==id)&on; acc+=np.where(m,shift(d,dy,dx),0); w+=m
    d=acc/w
    sh=b['sh']*np.array([0]+[s.sh for s in S[1:]],float)[id]; T=np.zeros(id.shape,np.int8)
    ths=np.array([[9]*5]+[(list(MATS[n]['th'])+[9]*5)[:5] for n in names[1:]],float)[id]
    T=(1+(d[...,None]>ths).sum(-1)).astype(np.int8)
    T=np.where((sh>ks)&(T>1),T-1,T); T=np.where(flat>=0,flat,T); T[~on]=0
    return T,grp,d

def tidy(b,model,n=2):
    """실루엣 정리: 한 칸짜리 돌기를 깎고, 한 칸짜리 홈을 메운다(가는 표면은 그대로)."""
    id=b['id']; thin=np.array([False]+[s.thin for s in model.surfs[1:]])
    for _ in range(n):
        on=id>0; c=sum(shift(on.astype(int),dy,dx) for dy,dx in N4); cut=on&(c<=1)&~thin[id]; id[cut]=0
        on=id>0; c=sum(shift(on.astype(int),dy,dx) for dy,dx in N4); fill=~on&(c>=3)
        for y,x in zip(*np.nonzero(fill)):
            nb=[(y+dy,x+dx) for dy,dx in N4 if 0<=y+dy<id.shape[0] and 0<=x+dx<id.shape[1] and id[y+dy,x+dx]>0 and not thin[id[y+dy,x+dx]]]
            if len(nb)<2: continue
            q=max(nb,key=lambda q:b['z'][q]); 
            for k in ('id','z','sh'): b[k][y,x]=b[k][q]
            b['n'][y,x]=b['n'][q]
        if not cut.any() and not fill.any(): break
    return b

def orphans(T,id,keep,n=3):
    """이웃 넷과 모두 다른 외톨이 단계는 이웃의 다수를 따른다. 하나씩 고쳐 바둑판 무늬가 뒤집히기만 하는 일을 막는다."""
    on=id>0; h,w=id.shape
    for _ in range(n):
        nb=[(np.where((shift(id,dy,dx)==id),shift(T,dy,dx),-1)) for dy,dx in N4]; N=np.stack(nb,-1); same=(N==T[...,None]).sum(-1); valid=(N>=0).sum(-1)
        lone=on&(same==0)&(valid>=2)&~keep
        if not lone.any(): break
        for y,x in zip(*np.nonzero(lone)):
            v=[T[y-dy,x-dx] for dy,dx in N4 if 0<=y-dy<h and 0<=x-dx<w and id[y-dy,x-dx]==id[y,x]]
            if T[y,x] in v: continue
            c=max(set(v),key=lambda k:(v.count(k),-abs(int(k)-int(T[y,x])))); T[y,x]=c
    return T

def lines(b,T,grp,model,dz=.35):
    """앞뒤가 바뀌는 곳의 안쪽 선. 앞 물체의 아래·오른쪽(그늘 쪽)은 짙게, 위·왼쪽은 한 단계만 어둡게."""
    id=b['id'];on=id>0;z=b['z']; nol=np.array([False]+[s.noline for s in model.surfs[1:]])[id]
    hard=np.zeros(id.shape,bool); soft=hard.copy()
    for dy,dx in N4:
        g=shift(grp,dy,dx); zz=shift(z,dy,dx,-1e9); m=on&(g>0)&(g!=grp)&(zz>z+dz)&~shift(nol,dy,dx)
        if dy==1 or dx==1: hard|=m
        else: soft|=m
    T=np.where(soft&(T>1),1,T); T=np.where(hard,0,T); return T.astype(np.int8)

def paint(b,T,model,stamps=(),outline=True):
    """단계 → RGBA. stamps: [(x,y,(r,g,b)),…] 는 디자인한 도트."""
    id=b['id'];on=id>0; h,w=id.shape; img=np.zeros((h,w,4),np.uint8)
    ns=len(model.surfs); lut=np.zeros((ns,8,3),np.uint8)
    for i,s in enumerate(model.surfs[1:],1):
        c=MATS[s.mat]['c']; 
        for t in range(8): lut[i,t]=c[min(t,len(c)-1)]
    img[...,:3]=lut[id,np.clip(T,0,7)]; img[...,3]=on*255
    for x,y,c in stamps:
        if 0<=x<w and 0<=y<h: img[y,x,:3]=c; img[y,x,3]=255
    if outline:
        a=img[...,3]>0; o=np.zeros_like(a)
        for dy,dx in N4: o|=shift(a,dy,dx,False)
        o&=~a; img[o]=(*OUT,255)
    return img

# ---------- 얼굴: 방향마다 디자인한 도트 ----------
# 글자: K 눈동자, W 눈의 빛, B 눈썹, M 입, b 볼, s 살 그늘, O 벌린 입, T 이, . 그대로
FACES={
 'norm':{
  'S':(-5,['..........','.BB....BB.','.KW....KW.','.KK....KK.','.KK....KK.','b........b','....MM....']),
  'SE':(-1,['........','BB...BB.','KW...KW.','KK...KK.','KK...KK.','.......b','...MM...']),
  'E':(0,['.......','...BBB.','...KW..','...KK..','...KK..','.b.....','....MM.'])},
 'aim':{   # 겨눌 때: 눈썹을 내리고 눈을 가늘게
  'S':(-5,['..........','.BB....BB.','..KB..BK..','.KK....KK.','.KK....KK.','b........b','....MM....']),
  'SE':(-1,['........','BB....BB','.BK..BK.','KK...KK.','KK...KK.','.......b','...MM...']),
  'E':(0,['.......','..BB...','...BBB.','...KK..','...KK..','.b.....','....MM.'])},
 'shout':{
  'S':(-5,['..........','.BB....BB.','..BK..KB..','.KK....KK.','.KK....KK.','b...OO...b','....rr....']),
  'SE':(-1,['........','BB....BB','.BK..KB.','KK...KK.','KK...KK.','...OO..b','...rr...']),
  'E':(0,['.......','..BB...','...BBK.','...KK..','...KK..','.b..OO.','....rr.'])},
 'hurt':{
  'S':(-5,['..........','..........','.KK....KK.','...KKKK...'.replace('KKKK','K..K'),'.KK....KK.','b........b','....OO....']),
  'SE':(-1,['........','........','KK...KK.','..K.K...','KK...KK.','.......b','...OO...']),
  'E':(0,['.......','.......','..KK...','....K..','..KK...','.b.....','....OO.'])},
 'blow':{    # 나팔·호루라기: 볼을 부풀린다
  'S':(-5,['..........','.BB....BB.','.KW....KW.','.KK....KK.','.KK....KK.','bb......bb','....OO....']),
  'SE':(-1,['........','BB...BB.','KW...KW.','KK...KK.','KK...KK.','.b....bb','...OO...']),
  'E':(0,['.......','...BBB.','...KW..','...KK..','...KK..','.bb....','....OO.'])},
 'happy':{   # 활짝 웃는 눈
  'S':(-5,['..........','..........','.KK....KK.','K..K..K..K','..........','b...OO...b','....rr....']),
  'SE':(-1,['........','........','.KK..KK.','K..K...K','........','...OO..b','...rr...']),
  'E':(0,['.......','.......','...KK..','..K..K.','.......','.b..OO.','....rr.'])},
 'closed':{
  'S':(-5,['..........','..........','..........','..........','.KK....KK.','b........b','..........']),
  'SE':(-1,['........','........','........','........','KK...KK.','.......b','........']),
  'E':(0,['.......','.......','.......','.......','...KK..','.b.....','.......'])},
}
EYE={'K':(30,20,22),'W':(250,246,236),'B':(110,62,40),'M':(150,82,58),'b':(236,150,112),'s':(192,122,80),'O':(74,24,24),'r':(196,84,70),'T':(248,242,230)}
MARK={'S':(-2,-11,['WWWW','BBBB']),'SE':(3,-11,['WWW','BBB']),'E':(-2,-11,['WWWW','BBBB']),'NE':(-7,-11,['WWW','BBB']),'N':(-2,-11,['WWWW','BBBB'])}
SHINE={'S':(-5,-16,['HHH','HH.']),'SE':(-4,-16,['HHH','HH.']),'E':(-4,-16,['HHH','HH.']),'NE':(-4,-16,['HHH','HH.']),'N':(-5,-16,['HHH','HH.'])}
MK={'W':(244,246,240),'B':(58,124,206),'R':(200,52,42),'Y':(240,196,70)}
KIND=('S','SE','E','NE','N')

def stamp(spec,hx,hy,cols,dy=0):
    dx,top,rows=spec; return [(hx+dx+i,hy+top+dy+j,cols[c]) for j,r in enumerate(rows) for i,c in enumerate(r) if c!='.']

def tilted(R):
    """머리가 많이 기울었는가(찍어 둔 얼굴을 못 쓰는 경우)"""
    return R[1,1]<.93 or abs(R[1,0])>.28

def decor(b,model,fr,i,project,face='norm',cols=EYE,mark=MARK,mcols=MK,faces=FACES,shine=None):
    """머리 위에 찍을 도트 목록. 바로 선 머리는 방향별 디자인, 기운 머리는 눈 자리를 투영해 찍는다."""
    R,P=fr['head']; st=[]; k=KIND[i]
    if not tilted(R):
        hx,hy=project(P); pitch=np.degrees(np.arctan2(-R[1,2],R[1,1])); dy=1 if pitch>9 else -1 if pitch<-9 else 0
        t=faces.get(face,faces['norm'])
        if k in t: st+=stamp((t[k][0],-7,t[k][1]),hx,hy,cols,dy)
        if shine and k in SHINE: st+=[q for q in stamp(SHINE[k],hx,hy,{'H':shine},dy)]
        if mark and k in mark: st+=stamp(mark[k],hx,hy,mcols,dy)
        return st,False
    skin={j for j,s in enumerate(model.surfs) if s and s.mat.startswith('skin') and s.grp==model.grps['head']}
    ex=b['proj'](R@np.array([1.,0,0]),vec=True); ey=b['proj'](R@np.array([0,-1.,0]),vec=True); L=np.hypot(*ex[:2])
    for sg in (1,-1):
        q=b['proj'](P+R@np.array([sg*2.9,5.4,6.6])); 
        if q[2]<b['proj'](P+R@np.array([0,6.4,0.3]))[2]+.8: continue
        pts=[(q[0]+ex[0]/max(L,.3)*t,q[1]+ex[1]/max(L,.3)*t) for t in (-.55,.55)] if L>.3 else [(q[0]+ey[0]*t,q[1]+ey[1]*t) for t in (-.5,.5)]
        for x,y in pts:
            x,y=int(np.floor(x)),int(np.floor(y))
            if 0<=x<b['id'].shape[1] and 0<=y<b['id'].shape[0] and b['id'][y,x] in skin: st.append((x,y,cols['K']))
    return st,True
