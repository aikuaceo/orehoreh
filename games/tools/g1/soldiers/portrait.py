"""32x32 얼굴 그림. 병사 모형을 1.35배로 키워 얼굴 쪽만 그리고, 눈·눈썹·입은 이 크기에 맞춰 디자인한 도트로 찍는다."""
import numpy as np, core, style
from core import *
from units import U, get
from anims import *
from moves import *
PDY=dict(civ_elder=3,civw_elder=3,civ_woman=3,civw_woman=4,civw_child=1,nz_rifle=1)      # 높은 모자는 얼굴을 조금 내린다
CW=32; ZOOM=1.38; YW=26; EL=10; HE=3; HX,HY=15,24     # 머리 관절이 놓일 도트 자리
def base(u):
    p=stand(); p.wpn=None; p.use=''; p.hand['r']=p.cP+V(-8.6,-7,1.5); p.hand['l']=p.cP+V(8.6,-7,1.5); p.elb['r']=V(-1,0,-.4); p.elb['l']=V(1,0,-.4); return p
def slung(u,p):
    """등에 멘 총·통·삽·무전기가 먼 쪽 어깨 뒤로 솟는다. 얼굴은 가리지 않는다."""
    H=u.H; bones={b for b,_,_ in u.m.parts}
    def up(tip,x=12.4,y=13.5,z=-2.4,d=V(.13,1,-.10),face=(1,0,.3)): return frame(d,face),p.nP+V(x,y,z)-nrm(d)*tip
    if u.id.endswith('_engineer'): p.extra['shv']=up(12.4,11.6,13.4,-4.4,V(.12,1,-.08),(.45,0,1)); return p
    if u.id.endswith('_radio'): p.packlag=V(7.4,5.4,2.0); return p
    if u.id=='pva_bugler':
        R=frame((.80,.52,.30),(0,0,1)); p.extra['bug']=(R,p.cP+V(1.4,-.2,8.6)); return p
    if isinstance(H,Tube): p.wpn=up(14.0,11.8,13.6,-4.6,V(.10,1,-.08)); return p
    if isinstance(H,Mort): p.wpn=up(H.tip,11.8,11.6,-4.6,V(.12,1,-.08)); return p
    if 'wpn' in bones and not isinstance(H,Pistol): p.wpn=up(getattr(H,'tip',16),face=(-1,0,.3) if u.id in ('rok_sniper','rokw_sniper','pva_mg','pvas_mg') else (1,0,.3))
    return p
def trim(m):
    """먼 쪽 귀는 뺀다(3/4 얼굴)"""
    q=Model(); q.surfs=m.surfs; q.grps=m.grps; q.parts=[(b,g,i) for b,g,i in m.parts if not (b=='head' and m.surfs[i].mat.startswith('skin') and g.V[:,0].min()>5.5)]; return q
def raw(u,p=None,**k):
    p=p or slung(u,base(u)); m=trim(u.m); HY=globals()['HY']+getattr(u,'pdy',PDY.get(u.id,0)); fr=p.frames(); fr=dict(fr,**(u.pextra(p,fr) if getattr(u,'pextra',None) else {})); z=k.get('zoom',ZOOM); Rv=view(YW,EL); q=Rv@fr['head'][1]*z; ax=HX-q[0]; ay=HY+q[1]
    b=shoot(m,fr,YW,cell=CW,ax=ax,ay=ay,elev=EL,helev=HE,zoom=z,LW=384,lbias=1.0); return b,fr,p,m
def art(u,face='norm',stamps=True):
    b,fr,p,m=raw(u); style.tidy(b,m); T,g,d=style.tones(b,m)
    for j,q in enumerate(m.surfs):
        if q and q.tex:
            yy,xx=np.nonzero(b['id']==j)
            if len(yy): L=b['local'](q.bone,xx,yy,b['z'][yy,xx]); q.tex(b,T,yy,xx,L)
    T=style.orphans(T,b['id'],np.zeros(T.shape,bool)); T=style.lines(b,T,g,m); st=[]
    if stamps: st=face_stamps(u,face)
    return pinholes(style.paint(b,T,m,st),{(q[0],q[1]) for q in st})
def pinholes(a,skip):
    """밝은 면 한가운데 홀로 찍힌 어두운 점을 메운다(얼굴 도트는 건드리지 않는다)"""
    lum=a[...,0]*.3+a[...,1]*.59+a[...,2]*.11; o=a.copy()
    for y in range(1,a.shape[0]-1):
        for x in range(1,a.shape[1]-1):
            if (x,y) in skip or not a[y-1:y+2,x-1:x+2,3].all(): continue
            N=[(y+j,x+i) for j in(-1,0,1) for i in(-1,0,1) if i or j]; k={}
            for q in N: k.setdefault(tuple(a[q]),[]).append(q)
            if tuple(a[y,x]) in k: continue
            c,L=max(k.items(),key=lambda t:len(t[1]))
            if len(L)>=5 and lum[y,x]-np.mean([lum[q] for q in N])<-75: o[y,x]=c
    return o
# 얼굴 도트: 머리 관절(HX,HY) 기준. 가까운 눈은 왼쪽(넷 폭), 먼 눈은 오른쪽(셋 폭)
# 글자: K 눈, W 흰자, H 빛점, I 눈동자 색, B 눈썹, M 입, b 볼, s 코 그늘, m 콧수염, h 흰 수염, p 입술
F1={
 'norm':['.BBBB...BBB..',
         '.............',
         '.KKKK...KKK..',
         '.WKHK...KHK..',
         '.WKIK...KIK..',
         '..KK....KK...',
         'bb.....s.....',
         '.b.....ss....',
         '....MMMM.....'],
 'woman':['.............',
         '.............',
         'KKKKK...KKKK.',
         '.WKHK...KHK..',
         '.WKIK...KIK..',
         '..KK....KK...',
         'bbb........b.',
         '.b.....s.....',
         '.....ppp.....'],
 'tash':['BBBBB...BBBB.',
         '.............',
         '.KKKK...KKK..',
         '.WKHK...KHK..',
         '.WKIK...KIK..',
         '..KK....KK...',
         'bb.....s.....',
         '..mmmmmmmm...',
         '..mm.MM.mm...'],
 'granny':['.hhhh...hhh..',
           '.............',
           '.KKKK...KKK..',
           '.WKHK...KHK..',
           '..KK....KK...',
           '.ss......s...',
           'b......s.....',
           '..s....ss.s..',
           '.....MMM.....'],
 'elder':['.hhhh...hhh..',
         '.............',
         '.KKKK...KKK..',
         '..KHK...KHK..',
         '..KKK...KKK..',
         's............',
         '.b.....s.....',
         '..hhhhhhhhh..',
         '..hhhMMhhhh..',
         '...hhhhhhh...',
         '....hhhhh....',
         '.....hh......'],
}
FC={'K':(34,22,24),'W':(250,246,236),'H':(255,255,255),'B':(74,42,30),'M':(150,82,58),'b':(238,152,114),'s':(196,126,84),'O':(74,24,24),'r':(196,84,70),'T':(248,242,230),'I':(104,62,40),'m':(60,36,26),'h':(236,234,226),'p':(206,92,84)}
_STAR=['..R..','RRRRR','.RRR.','.R.R.']; _WSTAR=['...W...','...W...','WWWWWWW','..WWW..','.WWWWW.','.W...W.']
_UI=['WWWWWWWWWWW','WWBBBWWWBWW','WBWWWBWWBWW','WBWWWBWWBWW','WWBBBWWWBWW','WWWWWWWWBWW','WBBBBBBWBWW','WWWWWWWWBWW','WWWWWWWWWWW']
def pmark(u):
    """모자 앞 표지를 이 크기에 맞게 다시 그린다"""
    mk=u.mark
    if getattr(u,'pmark',None): return u.pmark
    if not mk or 'S' not in mk: return None
    dx,top,rows=mk['S']; w=max(map(len,rows))
    if w>=8: R=_UI
    elif w==5: R=_WSTAR
    elif 'R.R' in rows: R=_STAR
    elif rows==['RR','RR']: R=['.R.','RRR','R.R']
    else:
        W=max(3,round(w*1.5)); Hh={1:2,2:4,3:5,4:6}[len(rows)]; R=[''.join(rows[int(j*len(rows)/Hh)][int(i*w/W)] for i in range(W)) for j in range(Hh)]
    y0=round((top+len(rows)/2)*ZOOM-len(R)/2)-(1 if w<8 else 0); cx=HX+(5.3 if w<8 else 4); return round(cx-len(R[0])/2+.01)-HX,y0,R
def kind(u):
    import units as UN
    return getattr(u,'pface',None) or {id(UN.FW):'woman',id(UN.FT):'tash',id(UN.FO):'elder'}.get(id(u.faces),'norm')
def face_stamps(u,face):
    k=kind(u); rows=F1[k]; c=dict(FC); HY=globals()['HY']+PDY.get(u.id,0)
    for a in 'KBbM':
        if a in u.eye and not (k=='elder' and a=='B'): c[a]=u.eye[a]
    if u.eye.get('K',(0,0,0))[2]>50: c['I']=(86,128,182)
    c.update(getattr(u,'fc',{})); st=[(HX-3+i,HY-10+j,c[q]) for j,r in enumerate(rows) for i,q in enumerate(r) if q!='.']
    pm=pmark(u)
    if pm: mc=dict(style.MK,**(u.mk or {})); st+=[(HX+pm[0]+i,HY+pm[1]+j,mc[q]) for j,r in enumerate(pm[2]) for i,q in enumerate(r) if q!='.']
    return st
def build():
    """모든 병사 얼굴을 한 장에 모아 색인 그림으로 쓴다."""
    import json, os
    from PIL import Image
    G=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../g1/assets/portraits')); ids=list(U); C_=16; R=(len(ids)+C_-1)//C_
    a=np.zeros((R*CW,C_*CW,4),np.uint8); J={}
    for k,id in enumerate(ids):
        x,y=(k%C_)*CW,(k//C_)*CW; a[y:y+CW,x:x+CW]=art(get(id)); J[id]=dict(png='portraits/units.png',rect=[x,y,CW,CW])
    on=a[...,3]>0; cols=np.unique(a[on][:,:3],axis=0); n=len(cols)
    if n<256:
        lut={tuple(c):i+1 for i,c in enumerate(cols)}; ix=np.zeros(a.shape[:2],np.uint8); ys,xs=np.nonzero(on); ix[ys,xs]=[lut[tuple(c)] for c in a[ys,xs,:3]]
        im=Image.fromarray(ix,'P'); im.putpalette([0,0,0]+[int(v) for c in cols for v in c]+[0]*(765-3*n)); im.save(G+'/units.png',transparency=0,optimize=True)
    else: Image.fromarray(a).save(G+'/units.png',optimize=True)
    J['_sheets']={'portraits/units.png':[a.shape[1],a.shape[0]]}
    old=json.load(open(G+'/index.json')) if os.path.exists(G+'/index.json') else {}
    keep={k:v for k,v in old.items() if k not in J and not k.startswith('_')}; J['_sheets']={**old.get('_sheets',{}),**J['_sheets']}
    json.dump({**keep,**J},open(G+'/index.json','w'),ensure_ascii=False,separators=(',',':')); print(len(ids),'명',n,'색',a.shape,os.path.getsize(G+'/units.png'),'바이트')
if __name__=='__main__': build()
