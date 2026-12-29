"""한 병사의 한 장면을 그린다: 자세 → 표면 → 명암 → 선 → 얼굴·표지."""
import numpy as np, core, style
from core import *
from poses import Pose, RIG
import anims
class Unit:
    def __init__(s,id,model,hold=None,anim=None,**k):
        s.id=id; s.m=model; s.H=hold or anims.Hold(); s.A=dict(anim or anims.RIFLE); s.eye=style.EYE; s.mark=style.MARK; s.mk=style.MK; s.faces=style.FACES; s.shine=(223,233,176); s.scale=1.; s.elev=None; s.name=id
        s.mood=None; s.post=None; s.__dict__.update(k)
def tilt_frames(fr):
    return dict(fr,hmark=fr['head']) if style.tilted(fr['head'][0]) else fr
def draw(u,p,i,pad=0):
    m=u.m; fr=p.frames(); fc=getattr(p,'face','norm'); y=YAW[i]; t=style.tilted(fr['head'][0]); fr=tilt_frames(fr)
    if u.mood and fc in u.mood: fc=u.mood[fc]
    b=shoot(m,fr,y,cell=CELL+2*pad,ax=AX+pad,ay=AY+pad); style.tidy(b,m); T,g,d=style.tones(b,m)
    for j,q in enumerate(m.surfs):      # 무늬(누비 줄, 얼룩, 그물 …): 뼈에 붙은 좌표로 단계나 색을 바꾼다
        if q and q.tex:
            yy,xx=np.nonzero(b['id']==j)
            if len(yy): L=b['local'](q.bone,xx,yy,b['z'][yy,xx]); q.tex(b,T,yy,xx,L)
    if u.shine and not t:
        sp=np.array([False]+[len(style.MATS[s.mat]['th'])>3 for s in m.surfs[1:]])[b['id']]; T=np.where(sp&(T>=5),4,T).astype(np.int8)
    T=style.orphans(T,b['id'],np.zeros(T.shape,bool)); T=style.lines(b,T,g,m)
    def pj(P): hx,hy,_=project(P,y); return round(hx)+pad,round(hy)+pad
    st,_=style.decor(b,m,fr,i,pj,fc,u.eye,u.mark,u.mk,u.faces,u.shine)
    if u.post: st=list(st)+list(u.post(u,p,fr,b,i,y) or ())
    return style.paint(b,T,m,st)
def muzzle(u,p,i):
    """총구 위치(칸 안 좌표). 무기가 없으면 None"""
    fr=p.frames(); k='depg' if 'depg' in fr else 'wpn'
    if k not in fr: return None
    R,P=fr[k]; m=getattr(u.H,'dmuzzle',None) if k=='depg' else u.H.muzzle
    if m is None: return None
    x,y,_=project(P+R@m,YAW[i]); return [int(round(x)),int(round(y))]
def draw_fit(u,p,i,pad=16,m=1):
    """칸을 벗어나는 장면은 통째로 조금 옮겨 담는다. 돌려주는 값: 그림, 옮긴 거리(dx,dy)"""
    im=draw(u,p,i,pad); on=im[...,3]>0; ys=np.nonzero(on.any(1))[0]; xs=np.nonzero(on.any(0))[0]; f=lambda a,b: (pad+m-a) if a<pad+m else (pad+CELL-1-m-b) if b>pad+CELL-1-m else 0
    dx,dy=f(xs[0],xs[-1]),f(ys[0],ys[-1]); y0,x0=pad-dy,pad-dx; return im[y0:y0+CELL,x0:x0+CELL],(dx,dy)
