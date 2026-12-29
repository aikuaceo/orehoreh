"""이야기 장면의 상반신(128x128). 인물마다 얼굴 빚기 → 모자 → 옷 → 덧그림 → 표정."""
import geo; geo.FINE=3
from bust import *
import bface, hats, kit, cloth, guns
INKS=dict(k={},kt={'k':(128,66,44),'l':(146,80,54),'s':(180,112,72),'S':(138,76,48),'M':(100,42,34),'p':(212,128,92),'h':(246,206,160)},
          l={'k':(168,96,80),'l':(196,120,100),'s':(222,154,130),'S':(182,108,88),'M':(150,72,62),'p':(244,160,140),'h':(255,244,232)},
          t={'k':(110,60,36),'l':(124,70,42),'s':(162,102,62),'S':(120,68,40),'M':(88,38,28),'p':(196,112,76),'h':(236,196,148)},
          d={'k':(58,32,22),'l':(66,36,24),'s':(90,54,36),'S':(62,34,24),'M':(48,18,18),'p':(150,82,60),'h':(178,128,92),'R':(140,74,66)},
          kf={'p':(246,164,136),'s':(222,154,122)})
def ink(tone='k',**k): return dict(INK,**{**INKS[tone],**k})
IRIS=dict(brown={},blue={'I':(58,104,164),'L':(110,164,214)},green={'I':(72,110,76),'L':(128,164,110)},grey={'I':(92,108,122),'L':(150,166,178)},hazel={'I':(120,82,40),'L':(182,136,70)})
# ---------- 모자 ----------
def m1(m,col='C_helm',rim='C_rim',y=9.3,tilt=0,k=1.):
    pr=[(0,8.15),(2.6,7.95),(4.9,7.2),(6.8,5.7),(8.0,3.9),(8.5,2.3),(8.65,.9)]
    def shape(V):
        z=V[:,2]; f=np.clip(z/9,0,1)**2; low=np.clip(1-V[:,1]/4,0,1); V[:,2]+=f*low*1.0; V[:,1]-=f*low*.2; b=np.clip(-z/9,0,1)**2; V[:,1]-=b*low*1.2; return V
    q=lambda g: g.bend(shape).scale(k).rx(tilt).move(0,y,0)
    m.add('head',q(lathe(pr,sz=1.05)),col,'helmet'); m.add('head',q(lathe([(8.6,.95),(8.95,.55),(9.3,.05),(9.35,-.35),(9.1,-.6),(8.7,-.5)],sz=1.05)),rim,'helmet',w=1.05); m.add('head',q(disc(8.8,-.3,1,1.05,-1)),'dark','helmet')
# ---------- 머리칼(덧그림) ----------
def sideburn(B,h='H_k',l=58,top=39):
    B.poly([(30,top),(42,top),(41,46),(39,l-4),(36.5,l),(35,l-5),(34,47),(31,45)],h,3,'hair',clip=['S_'],shade=[([(37,top),(38,48),(37,l-3)],4,1.3)])
def nape(B,h='H_k'):
    """귀 뒤로 조금 보이는 뒷머리"""
    B.poly([(28.5,60),(32,63),(35.5,66),(37.8,70),(38,77),(38,77),(36,74),(32.5,69.5),(29,65)],h,3,'nape',shade=[([(36,67),(38,71),(38,77)],2,1.6)])
def fringe(B,h='H_k',side=1):
    """챙 밑으로 조금 나온 앞머리"""
    B.poly([(62,39),(72,39),(70,43),(66,46),(66,46),(66,42)],h,3,'fr1',clip=['S_']); B.poly([(71,39),(80,39),(77,43),(74,45),(74,45),(74,42)],h,2,'fr2',clip=['S_'])
def bob(B,h='H_k'):
    """귀를 덮는 단발"""
    B.poly([(80,40),(84,44),(87,52),(87,61),(84,69),(79,74),(79,74),(81,66),(83,58),(82,50)],h,2,'bobR',z=-99,shade=[([(85,50),(85,62)],3,1.6)])
    B.poly([(25,37),(45,37),(43.5,44),(40,51),(38.5,59),(39,67),(41.5,74),(45,79),(45,79),(38,81),(31,78),(26,71),(23,61),(22.5,49)],h,3,'bobL',shade=[([(36,40),(33,54),(33,66),(37,79)],2,1.5),([(29,42),(26.5,56),(28,68),(33,77)],2,1.3),([(41,41),(37.5,52),(36.5,64),(40,76)],2,1.3),([(25,52),(29,54),(33,54),(37,51)],5,2.2),([(26,55),(30,57),(35,56)],4,1.4)])
    B.poly([(40,37),(58,37),(54,42),(49,46),(44,48),(40,52),(40,52),(40,45)],h,3,'bobF',shade=[([(44,39),(43,46)],2,1.2),([(52,39),(47,45)],4,1.2)])
    B.poly([(58,37),(80,37),(80,42),(76,45),(76,45),(73,41),(66,40)],h,2,'bobG',clip=['S_'])
# ---------- 옷(덧그림) ----------
WIN=None      # 겨울 옷을 입힐 때만 dict(c=외투 천, f=털). 아래 옷 함수들이 이 값을 보고 여름 깃 대신 방한 외투를 그린다
def winter(make,c='J_parka',f='F_cream'):
    def g(mood):
        global WIN; WIN=dict(c=c,f=f)
        try: B=make(mood)
        finally: WIN=None
        B.over.sort(key=lambda o:bool(o.get('top'))); return B       # 털깃과 단추는 끈과 목도리 위에 놓인다
    return g
FOLDW=[([(-3,113),(4,117),(9,124)],2.2,-1),([(9,122),(15,125),(18,130)],1.8,-1),([(107,110),(103,116),(101,124)],2.0,-1),([(27,113),(33,117),(42,119)],1.6,-1),([(89,113),(83,117),(76,119)],1.6,-1)]
def along(P,t):
    """꺾은선을 길이 비율 t 로 짚은 점"""
    P=np.array(P,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s/=s[-1]; return np.array([np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])]).T
def muffler(B,c,t=4,end=True,up=0):
    """목을 두 번 감은 털실 목도리와 앞으로 늘어진 끝. up 만큼 턱 쪽으로 올린다"""
    n0=len(B.over)
    if end:
        B.poly([(37,99),(37,99),(50,103),(50,103),(49,115),(47,127),(47,127),(35,125),(35,125),(35,112)],c,t,'mfe',shade=[([(50,104),(49.4,115),(47.4,127)],t-1,3.6),([(38,102),(37,113),(36.4,124)],t+1,1.4),([(35,118.6),(48,121)],t-1,1.3),([(35.4,111.6),(49,114)],t-1,1.3)])
        for x in (36,39.4,42.8,46): B.line([(x,125.4),(x-.4,130)],2.0,c,t if x<43 else t-1,'mff%d'%x)
    B.poly([(29,85),(33,81.5),(41,84),(52,88),(62,87),(70,82),(76,83),(79,89),(74,98),(64,104),(53,105.4),(41,102),(31,95)],c,t,'mf1',shade=[([(79,86),(74,97),(64,103),(56,104),(62,96),(71,90)],t-1),([(30,87),(40,91.6),(53,96),(66,94),(77,86.6)],t-2,1.3),([(33,83.6),(42,86.8),(52,90)],t+1,1.6),([(33,93),(43,98.6),(53,101)],t+1,1.5)])
    for q in ([(38,85),(35,89.6)],[(45,88),(43,93)],[(53,90),(52.4,95)],[(61,89),(62,94)],[(39,94),(37.6,98)],[(47,97.6),(46,102)],[(56,98.6),(56.4,104)],[(65,96),(67,101)]): B.line(q,1.1,None,(-1,),clip=[c])
    lift=lambda q:[(x,y-up) for x,y in q]
    for o in B.over[n0:]:
        o['top']=True
        if not str(o['grp']).startswith('mff') : o['pts']=lift(o['pts']) if str(o['grp'])!='mfe' else [(x,y-(up if y<110 else 0)) for x,y in o['pts']]; o['shade']=[(lift(a[0]),)+tuple(a[1:]) for a in o['shade']] if str(o['grp'])!='mfe' else o['shade']
def jerkin(B):
    """영국군 가죽 조끼: 소매 없는 갈색 가죽, 큰 단추, 양털 안감이 비치는 진동"""
    c=WIN['f']; B.poly([(20,97),(30,90),(36,94),(46,103),(58,110),(66,106),(75,93),(84,92.6),(94,98.4),(97.6,112),(97,130),(97,130),(13,130),(13,130),(14.4,112)],c,4,'jrk',shade=[([(68,104),(76,94),(84,93),(94,99),(98,112),(97,130),(66,130),(64,112)],3),([(88,95),(96,108),(97,130),(90,130),(91,112)],2),([(20,99),(30,92),(42,102),(34,110),(18,116)],5),([(24,111),(30,120),(31,130)],3,2.0)])
    B.line([(20,97),(16,106),(14,118),(13.4,130)],2.4,'W_wool',4,'jpL'); B.line([(94,98.4),(97.4,109),(98,120),(97.6,130)],2.2,'W_wool',3,'jpR')
    B.line([(61,108),(62.4,119),(62.4,130)],1.4,None,(-2,),clip=[c])
    for y in (117,127): B.poly([(65,y-2),(68,y-2),(69,y),(68,y+2),(65,y+2),(64,y)],'G_wd',3,'jb%d'%y,curved=False,shade=[([(65,y-1),(67,y-1)],5,1.2)])
def pile(B,inner,outer,c,t,grp,n=9,seed=1,hi=True):
    """털깃 한쪽. 목 쪽 가장자리(inner)에서 바깥(outer)으로 털 뭉치가 줄지어 눕는다"""
    r=np.random.default_rng(seed); k=np.linspace(0,1,60); I,O=along(inner,k),along(outer,k); at=lambda u,d:(along(I,u)*(1-d)+along(O,u)*d)
    def teeth(d,amp,n,ph=0.):
        L=[]
        for i in range(n+1):
            u=(i+ph)/n; L.append(tuple(at(min(max(u,0),1),d+r.uniform(-.03,.03)))); u2=(i+ph+.62+r.uniform(-.1,.1))/n; L.append(tuple(at(min(u2,1),d+amp*r.uniform(.75,1.25))))
        return L
    edge=teeth(.97,.13,n+3); B.poly([tuple(p) for p in I[::6]]+[tuple(I[-1])]+edge[::-1],c,t,grp,curved=False)
    far=[tuple(p) for p in along([tuple(at(u,1.4)) for u in np.linspace(0,1,12)],k)[::-1]]
    B.poly(teeth(.56,.20,n,.2)+far,None,(-1,),grp+'s1',curved=False,clip=[c+'@'+grp]); B.poly(teeth(.84,.12,n+2,.5)+far,None,(-1,),grp+'s2',curved=False,clip=[c+'@'+grp])
    if hi: B.poly([tuple(p) for p in along([tuple(at(u,-.3)) for u in np.linspace(0,1,12)],k)]+teeth(.17,.17,n-1,.1)[::-1],None,(1,),grp+'h',curved=False,clip=[c+'@'+grp])
def parka(B):
    """방한 외투: 뒤로 젖힌 모자, 털깃, 나무 단추"""
    if WIN['c']=='J_uk': return jerkin(B)
    c,f=WIN['c'],WIN['f']
    B.poly([(13,104),(11,93),(17,84),(27,79.5),(40,80),(70,80),(83,82),(93,88),(97,97),(95,105)],c,3,'hood',z=-55,shade=[([(17,86),(28,81),(40,82)],5,2.2),([(84,84),(94,92),(95,103)],2,3.4)])
    B.line([(15,98.5),(20,105),(23,114),(23,130)],1.3,None,(-2,),clip=['J_']); B.line([(98,97),(96,105),(95.5,115),(97,130)],1.3,None,(-1,),clip=['J_'])
    B.line([(62,112),(63.4,121),(63.4,130)],1.4,None,(-2,),clip=['J_']); B.line([(53,116),(54,123),(54,130)],1.0,None,(-1,),clip=['J_']); B.line([(71,115),(72,123),(72,130)],1.0,None,(-1,),clip=['J_'])
    n0=len(B.over); y=122.6
    B.line([(52,y+.6),(58,y),(68,y-1),(74,y-1.6)],1.5,'W_web',3,'cordp'); B.line([(57.4,y-1.2),(60.6,y+.6),(64.4,y+.6),(68,y-1.6)],3.0,'G_wd',4,'togp',shade=[([(58,y+1.2),(63,y+2),(68,y-.2)],2,1.1)])
    pile(B,[(70.6,85),(70.8,94),(67,101.6),(62.8,108),(62.4,113)],[(76,82.5),(84,85.5),(90.4,92),(90,100.6),(83.4,107.4),(75,113),(66.5,118.2)],f,3,'furR',8,5,False)
    pile(B,[(34,84),(38,91),(45,97.5),(53,103),(60,108),(62.8,113)],[(29,81.6),(22,85.6),(18.8,94),(22.4,102.4),(30,108.6),(40,113.8),(50,117.8),(59.5,119)],f,4,'furL',9,2)
    for o in B.over[n0:]: o['top']=True
def seams(B,c='J_ol',pocket=True,button='W_lea'):
    """어깨 솔기, 앞여밈, 가슴 주머니"""
    B.line([(15,98.5),(20,105),(23,114),(23,130)],1.3,None,(-2,),clip=['J_']); B.line([(98,97),(96,105),(95.5,115),(97,130)],1.3,None,(-1,),clip=['J_'])
    B.line([(62,106),(64,116),(64,130)],1.3,None,(-2,),clip=['J_']); B.line([(56,108),(57.6,117),(57.6,130)],1.0,None,(1,),clip=['J_'])
    if pocket:
        B.poly([(30,116),(38,118),(49,120),(49,120),(49.5,126),(49.5,126),(40,128),(40,128),(30.5,122),(30.5,122)],c,4,'pkL',curved=False,shade=[([(31,121),(40,126.5),(49,125)],3,1.6)]); B.line([(30.5,123),(31,130)],1.1,None,(-2,),clip=['J_']); B.line([(49.5,126),(50,130)],1.1,None,(-2,),clip=['J_'])
        B.poly([(74,120),(82,119),(90,116.5),(90,116.5),(90,122),(90,122),(82,126),(82,126),(74,125.5)],c,3,'pkR',curved=False,shade=[([(75,125),(82,125),(90,121)],2,1.5)]); B.line([(74,126),(74,130)],1.1,None,(-1,),clip=['J_'])
        for x,y,t in ((39.5,124.4,4),(82,123,3)): B.poly([(x-1.2,y-1.2),(x+1.2,y-1.2),(x+1.2,y+1.2),(x-1.2,y+1.2)],button,t,'pb%d'%int(x),curved=False,noline=True)
    if button: B.poly([(59.2,113),(61.8,113),(61.8,115.6),(59.2,115.6)],button,4,'bt1',curved=False,noline=True); B.poly([(59.8,123),(62.4,123),(62.4,125.6),(59.8,125.6)],button,4,'bt2',curved=False,noline=True)
def collar(B,c='J_ol',near=5,far=3,open_=0,pocket=True):
    if WIN: return parka(B)
    seams(B,c,pocket)
    B.poly([(33,88),(33,88),(27,93),(23,99),(23,99),(31,107),(38,115),(38,115),(47,111),(55,106),(55,106),(45,103),(37,97)],c,near,'collarL',shade=[([(25,100),(33,108),(38,114),(46,110),(38,104)],near-1),([(29,95),(34,101),(43,106)],near+0,1)])
    B.poly([(72,87),(72,87),(78,92),(82,98),(82,98),(78,105),(75,113),(75,113),(67,110),(60,106),(60,106),(67,102),(73,95)],c,far,'collarR',shade=[([(80,96),(82,98),(77,107),(75,113),(70,109)],far-1)])
def placket(B,button='W_lea',x=60):
    if WIN: return
    B.line([(x,107),(x+1,115),(x+1,129)],1.2,None,(-2,)); B.line([(x+7,110),(x+8,118),(x+8,129)],1.1,None,(-1,))
    if button: B.poly([(x+3,117),(x+6,117),(x+6,121),(x+3,121)],button,4,'btn',shade=[([(x+5,118),(x+6,121)],2,1.2)])
def epaulet(B,c='J_ol',btn=None):
    if WIN: return
    B.poly([(5,103),(19,97),(26,98),(26,98),(24,103),(12,108),(5,108)],c,5,'epL',curved=False,shade=[([(6,107),(14,106),(24,101)],4,1.6)])
    B.poly([(92,95),(100,98),(108,102),(108,102),(107,106),(98,103),(90,100)],c,3,'epR',curved=False)
    if btn: B.poly([(21,99),(23,99),(23,101),(21,101)],btn,5,'eb',curved=False)
def braces(B,c='W_web'):
    if WIN: return
    B.line([(17,100),(21,112),(22,130)],6.5,c,4,'brL',shade=[([(19,100),(23,112),(24.5,130)],3,1.6)]); B.line([(93,97),(92,112),(89,130)],5.5,c,3,'brR',shade=[([(95,97),(94,112),(91,130)],2,1.6)])
def strap(B,pts,c='W_lea',wd=3.2,tone=4,hi=True): B.line(pts,wd,c,tone,shade=[([(x+wd*.35,y+.6) for x,y in pts],tone-1,1.1)] if hi else ())
def chinstrap(B,c='W_lea',pts=((37,39),(39,52),(44,66),(51,77),(57,84))): B.line(list(pts),2.6,c,4,'chin',shade=[([(x+1,y+.4) for x,y in pts],3,1.1)])
def folds(B,L): 
    if WIN: L=FOLDW
    for pts,wd,t in L: B.line(pts,wd,None,(t,),clip=['J_'])
FOLD=[([(-3,112),(4,117),(8,126)],2.0,-1),([(10,121),(15,125),(17,130)],1.6,-1),([(104,107),(101,114),(103,124)],1.8,-1),([(110,112),(107,120),(109,129)],1.4,-1),([(27,108),(33,112),(41,113)],1.5,-1),([(88,108),(83,112),(77,113)],1.5,-1)]
# ---------- 찍는 도트 ----------
MARKS={'rok':['WWWWWWWWWW','WWWWWWWWWW','WWWWWWWWWW','UUUUUUUUUU','UUUUUUUUUU','uuuuuuuuuu'],
 'rokoff':['YYYYYYYYYY','yyyyyyyyyy','WWWWWWWWWW','WWWWWWWWWW','UUUUUUUUUU','UUUUUUUUUU','uuuuuuuuuu'],
 'ui':['WWWWWWWWWWWWWWWw','WWWUUUUWWWWWUUWw','WWUUWWUUWWWWUUWw','WWUUWWUUWWWWUUWw','WWUUWWUUWWWWUUWw','WWWUUUUWWWWWUUWw','WWWWWWWWWWWWUUWw','WUUUUUUUUUWWUUWw','WUUUUUUUUUWWUUWw','WWWWWWWWWWWWUUWw','WWWWWWWWWWWWUUWw','wwwwwwwwwwwwwwww']}
SWEAT=['..e..','.eE..','.eEe.','eEWEe','eEEEe','.eee.']
MI={'e':(96,150,190),'E':(176,220,240),'W':(246,248,244),'w':(196,204,214),'U':(48,112,196),'u':(34,84,156),'Y':(248,206,84),'y':(222,170,52),'R':(208,54,44),'r':(158,34,32),'G':(52,142,74),'O':(240,140,44),'K':(28,22,26),'N':(38,58,130),'S':(196,204,214)}
def mark(B,b,rows,p=(0,14.0,7.6),d=(0,0)): x,y=B.at(b,p); return stamp(MARKS[rows] if isinstance(rows,str) else rows,x+d[0],y+d[1],MI)
def ear_px(B,b,c): x,y=B.at(b,(-7.9,4.0,-.9)); return stamp(EAR,x+1,y,c)
# ---------- 인물 ----------
CAST={}
def flat(rows): return [r.upper() for r in (MARKS[rows] if isinstance(rows,str) else rows)]
def turned(rows):
    """좌우를 바꾼 표지. 맨 끝 그늘 칸(소문자 줄)은 그대로 둔다"""
    R=MARKS[rows] if isinstance(rows,str) else rows; e=all(r[-1].islower() for r in R); return [(r[:-1][::-1]+r[-1]) if e else r[::-1] for r in R]
class Who:
    """한 인물: make() 로 몸을, mood 별로 얼굴 도트를 고른다."""
    def __init__(s,id,name,make,moods,ink_=None,ear=True,marks=(),post=None,**k): moods=dict(moods) if id.endswith('officer') else dict(moods,**{'sad':moods.get('sad') or dict(eye='down',brow='worry' if moods['normal']['brow'][:4]!='thin' else 'thinworry',mouth='lipstense' if moods['normal']['mouth'][:3]=='lip' else 'sad',head=dict(pitch=5,dy=-.5))}); s.id,s.name,s.make,s.moods,s.ink,s.ear,s.marks,s.post,s.k=id,name,make,moods,ink_ or INK,ear,marks,post,k; CAST[id]=s
    def asym(s): return any(flat(m[0])!=[r[::-1] for r in flat(m[0])] for m in s.marks)
    def art(s,mood='normal',right=False):
        q=dict(s.moods['normal'],**s.moods.get(mood,{})); B=s.make(mood); s.mood=mood; B.head.update(q.get('head') or {'tense':dict(pitch=3,dy=-.5,dz=.5),'smile':dict(pitch=-2,roll=2.5,dy=.1)}.get(mood,{})); fk={k:v for k,v in q.items() if k in ('eye','brow','mouth','nose','ey','ex','by','my','mx','db','dm','dn')}
        def st(b):
            L=(ear_px(B,b,s.ink) if s.ear else [])+face(B,b,ink=s.ink,**fk)
            for mk in s.marks: L+=mark(B,b,turned(mk[0]) if right else mk[0],*mk[1:])
            if s.post: L+=s.post(B,b,mood) or []
            if q.get('sweat',mood=='tense'): x,y=B.at(b,(-5.6,6.6,4.6)); L+=stamp(SWEAT,x+q.get('sx',0),y+q.get('sy',0),MI)
            return L
        a=B.art(st); dy=s.k.get('drop',0)
        if dy: a=np.concatenate([np.zeros((dy,W,4),a.dtype),a[:-dy]],0)
        return a
def body(skin='S_k',head={},torso={},cloth_='J_ol',nk=3.9,**k):
    if WIN: cloth_=WIN['c']; torso=dict(torso,sh=torso.get('sh',1.)*1.03,fat=torso.get('fat',1.)*1.12,puff=.2)
    B=Bust(**k); B.skin=skin; B.nk=nk; B.add('head',head_mesh(**head),skin,'head'); neck(B.m,skin,nk); ear(B.m,skin); B.add('chest',torso_mesh(**torso),cloth_,'torso'); return B
def scarf(B,c='W_scarf',t=4):
    B.poly([(33,86),(39,88),(47,92),(56,94),(64,91),(69,86),(74,90),(75,97),(67,103),(57,107),(46,104),(35,98),(30,92)],c,t,'scarf',shade=[([(62,107),(68,99),(72,89),(79,90),(76,104)],t-1),([(33,95),(46,100),(58,102),(69,97)],t-1,1.5),([(40,90.5),(50,96),(60,97.5)],t-1,1.2),([(33,89),(42,93)],t+1,1.4)])
# 1. 한결 중위
def _hangyeol(mood):
    B=body(); m1(B.m); nape(B); sideburn(B); scarf(B); epaulet(B,'J_ol'); collar(B); strap(B,[(30,108),(38,118),(47,130)]); strap(B,[(80,108),(78,118),(74,130)]); folds(B,FOLD); return B
Who('hangyeol','한결',_hangyeol,dict(normal=dict(eye='sharp',brow='firm',mouth='line'),tense=dict(eye='tense',brow='stern',mouth='firm'),smile=dict(eye='soft',brow='flat',mouth='smile'),sad=dict(eye='down',brow='worry',mouth='sad',head=dict(pitch=5,dy=-.5))),marks=[('rokoff',)])
# 2. 마루 상사
def _maru(mood):
    B=body('S_kt',dict(jaw=1.10,cheek=1.08),dict(sh=1.04,fat=1.05),nk=4.3); m1(B.m,tilt=-7,y=9.9); nape(B); sideburn(B,l=62)
    shirt(B); collar(B); braces(B); B.line([(44,109),(50,118),(56,130)],1.6,'W_scarf',4,'cord'); folds(B,FOLD); return B
def _maru_post(B,b,mood):
    c=INKS['kt']; x,y=B.at(b,(0,1.5,8.0)); L=[]
    # 콧수염과 수염 자국
    m={'normal':['...GGGG.GGGG...','.GGGGGGGGGGGGG.','GGGG.......GGGG','GG...........GG'],'smile':['...GGGG.GGGG...','GGGGGGGGGGGGGGG','GGG.........GGG']}; L+=stamp(m.get(mood,m['normal']),x-1,y+.5,dict(INK,G=(44,30,28)))
    return L
Who('maru','마루',_maru,dict(normal=dict(eye='sharp',brow='thick',mouth='half',nose='big',my=-.35),tense=dict(eye='tense',brow='thickstern',mouth='grit',my=-.45),smile=dict(eye='happy',brow='thick',mouth='laugh',my=-.9),sad=dict(eye='down',brow='worry',mouth='sad',head=dict(pitch=5,dy=-.5))),ink('kt'),marks=[('rok',(0,15.0,7.0))],post=_maru_post)
def _nuri(mood):
    B=body('S_kf',dict(jaw=.94,cheek=.96)); hats.fieldcap(B.m,'J_ol',h=6.9,top=7.7); nape(B); sideburn(B,l=55); shirt(B); collar(B); epaulet(B); strap(B,[(84,97),(64,113),(40,130)],'W_lea',4.2); folds(B,FOLD); return B
Who('nuri','누리',_nuri,dict(normal=dict(eye='calm',brow='flat',mouth='line'),tense=dict(eye='tense',brow='stern',mouth='firm'),smile=dict(eye='soft',brow='arch',mouth='smile')),ink('kf'),marks=[('rokoff',(0,12.4,7.6))],post=lambda B,b,m: glasses(B,b))
def _yeoul(mood):
    B=body('S_kf',dict(jaw=.86,cheek=1.0,nose=.8,chin=-.2),dict(sh=.88),nk=3.4); hats.fieldcap(B.m,'J_ol',h=6.9,top=7.8); bob(B); collar(B); placket(B); folds(B,FOLD); strap(B,[(84,97),(64,113),(40,130)],'W_scarf',4.2); return B
Who('yeoul','여울',_yeoul,dict(normal=dict(eye='fem',brow='thin',mouth='lips',nose='small',by=7.2),tense=dict(eye='femtense',brow='thinstern',mouth='lipstense'),smile=dict(eye='happy',brow='thin',mouth='lipsmile'),sad=dict(eye='down',brow='thinworry',mouth='lipstense',head=dict(pitch=5,dy=-.5))),ink('kf',R=(214,104,96),M=(150,58,58)),marks=[('ui',(0,12.6,7.6))],ear=False)

def shirt(B,c='J_ol2',t=4):
    if WIN: c,t='W_wool',4
    B.poly([(33,85),(39,88.5),(47,93),(56,95),(64,92),(70,86.5),(72,92),(66,104),(60,113),(52,106),(42,100),(34,93)],c,t,'shirt',shade=[([(56,97),(66,92),(66,104),(60,112)],t-1)])
def stand_collar(B,c,near=4,far=3,h=0,badge=None):
    """세운 깃"""
    B.poly([(33,84-h),(33,84-h),(40,88-h),(50,92-h),(58,93-h),(62,92-h),(62,92-h),(62,104),(62,104),(52,104),(41,100),(31,94),(31,94)],c,near,'colL',shade=[([(33,92),(43,98),(54,102),(62,102)],near-1,2.2),([(34,86-h),(44,91-h),(58,94.5-h)],near+1,1.3)])
    B.poly([(62,92-h),(62,92-h),(67,89-h),(71,85-h),(71,85-h),(74,91),(72,97),(66,102),(62,104),(62,104)],c,far,'colR',shade=[([(73,88),(71,96),(64,102)],far-1,2.2)])
    if badge: B.poly([(50,96),(53,97),(53,100),(50,99)],badge,5,'cb',curved=False)
# 5. 바우 하사(공병)
def _bau(mood):
    B=body('S_kt',dict(jaw=1.2,cheek=1.05,nose=1.15,chin=.1),dict(sh=1.07,fat=1.12),nk=4.9); m1(B.m,tilt=-3); nape(B); sideburn(B,l=60)
    B.poly([(100.6,66),(104.6,66),(102,108),(98,108)],'G_wd',4,'haft',curved=False,z=-60,shade=[([(104,66),(101,108)],2,1.6)])
    B.poly([(92,64),(91,47),(94,38),(101,30),(103,29.4),(105,30),(112,38),(115,47),(114,64)],'G_st',4,'blade',curved=False,z=-61,shade=[([(104,30),(112,39),(114.5,48),(113.5,63),(106,63),(107,46)],3),([(96,42),(95,52),(96,60)],6,1.8),([(103,34),(103,48),(103,63)],2,1.4)]); B.poly([(91,62),(115,62),(115,65.4),(91,65.4)],'G_st',5,'step',curved=False,z=-60,shade=[([(104,63.6),(115,63.6)],3,3)]); B.poly([(99.4,65),(106,65),(105,75),(100,75)],'G_st',3,'sock',curved=False,z=-59,shade=[([(104.6,66),(104,74)],2,1.6)])
    shirt(B); collar(B); braces(B); folds(B,FOLD); chinstrap(B,'W_web',((37,39),(37,52),(39,66),(43,77),(46,86))); return B
def _bau_post(B,b,mood):
    x,y=B.at(b,(-3.6,1.7,6.6)); L=stamp(['..PPPPPPPP','.PPPPPPPPq','PPPqqPPPq.','PPPPPPPq..','.qqqqqq...'],x,y,{'P':(244,226,196),'q':(204,172,136)})
    x,y=B.at(b,(0,-1.4,6.5)); L+=stamp(['g...g...g...g','..g...g...g..','g...g...g...g','..g...g...g..'],x-2,y,ink('kt')); return L
Who('bau','바우',_bau,dict(normal=dict(eye='sharp',brow='thick',mouth='firm',nose='big'),tense=dict(eye='tense',brow='thickstern',mouth='grit'),smile=dict(eye='happy',brow='thick',mouth='grin',my=-.5)),ink('kt'),marks=[('rok',)],post=_bau_post)
# 6. 가람 하사(통신)
def tousle(B,h='H_k'):
    """헝클어진 짧은 머리"""
    B.m.add('head',ell(7.7,7.3,8.0,.95,.95,v0=-6).move(0,8.6,-.6),h,'hair0')
    B.poly([(23,46),(22,36),(25,25),(32,15),(43,8),(56,6),(68,9),(78,16),(85,27),(87,39),(86,47),(86,47),(83,40),(83,40),(82,46),(77,51),(77,51),(77,43),(72,38),(72,38),(71,44),(64,49),(64,49),(65,42),(61,37),(61,37),(58,43),(50,48),(50,48),(52,41),(49,37),(49,37),(45,44),(39,50),(39,50),(38,57),(35,61),(35,61),(34,52),(31,46),(31,46),(28,48),(25,54),(25,54)],h,3,'hair',shade=[([(60,8),(77,17),(85,30),(86,46),(80,44),(76,30),(68,18)],2),([(30,24),(38,17),(48,14),(58,14)],5,3.0),([(33,29),(42,22),(54,19),(64,20)],4,2.2),([(48,37),(52,28),(60,22)],2,1.3),([(61,37),(64,28),(70,23)],2,1.3),([(38,48),(38,36),(43,28)],2,1.3),([(28,46),(27,36),(31,28)],2,1.3)])
def headset(B,c='J_blk',pad='J_blk'):
    B.line([(57,3.6),(70,6),(80,13.5),(87,25),(89.5,36),(89,45)],3.0,c,3,'bandR',z=-50); B.poly([(86,45),(91,46),(92,52),(91,59),(87,61),(85,54)],c,2,'cupR',z=-49)
    B.line([(26,44),(24,30),(31,14),(46,4.6),(60,3.6),(68,5.4)],[3.6,3.6,3.6,3.4,2.6,1.2],c,4,'band',shade=[([(27,40),(26,30),(33,16),(47,7.5),(60,7.5)],2,1.2),([(24,36),(26,25),(35,11),(47,4.4)],6,1.0)])
    B.poly([(22,46),(27,42),(33,44),(36,51),(36,59),(32,66),(26,66),(21,60),(20,52)],c,4,'cup',shade=[([(30,43),(36,51),(36,60),(31,66),(28,60),(31,52)],3),([(23,49),(26,46)],6,1.8)]); B.poly([(25,50),(30,49),(32,54),(31,60),(26,61),(24,56)],c,2,'cup2',shade=[([(26,52),(29,51)],4,1.2)])
def _garam(mood):
    B=body('S_k',dict(jaw=.96,cheek=.95,chin=.1),nk=3.7); nape(B); tousle(B); headset(B); shirt(B,'J_ol2'); collar(B); folds(B,FOLD)
    B.line([(97,100),(103,60),(107,6)],1.6,'G_st',3,'ant',z=-70); strap(B,[(22,98),(28,112),(31,130)],'W_web',6); strap(B,[(94,98),(94,112),(92,130)],'W_web',5,3); B.line([(28,66),(27,78),(30,90),(27,104),(31,118),(26,130)],2.2,'J_blk',4,'cord'); return B
Who('garam','가람',_garam,dict(normal=dict(eye='sly',brow='flat',mouth='half'),tense=dict(eye='tense',brow='stern',mouth='firm',sx=3,sy=2),smile=dict(eye='happy',brow='arch',mouth='grin',my=-.3)),ear=False)
# 7. 솔 일병(학도병 출신)
def _sol(mood):
    B=body('S_kf',dict(jaw=.88,cheek=1.02,nose=.85,chin=-.35),dict(sh=.86),nk=3.3); m1(B.m,k=1.07,y=8.9,tilt=3); nape(B); sideburn(B,l=57,top=41); fringe(B)
    if WIN: shirt(B); parka(B); chinstrap(B,'W_web',((39,41),(41,53),(45,66),(51,76),(57,81))); folds(B,FOLD); return B
    B.poly([(33,90),(33,90),(28,95),(25,101),(25,101),(33,108),(42,117),(42,117),(52,112),(58,107),(58,107),(48,104),(38,99)],'J_ol',5,'cL',shade=[([(27,102),(35,109),(42,116),(50,111)],4)]); B.poly([(72,89),(72,89),(78,94),(81,100),(81,100),(77,107),(74,115),(74,115),(67,112),(62,107),(62,107),(68,102)],'J_ol',3,'cR',shade=[([(79,98),(77,107),(74,115),(70,111)],2)])
    stand_collar(B,'J_blk',4,3,badge='G_br'); B.poly([(59,106),(62,106),(62,109),(59,109)],'G_br',5,'b1'); chinstrap(B,'W_web',((39,41),(41,53),(45,66),(51,76),(57,81))); folds(B,FOLD); return B
Who('sol','솔',_sol,dict(normal=dict(eye='big',brow='flat',mouth='line',nose='small',by=6.9,ey=4.2),tense=dict(eye='big',brow='worry',mouth='firm'),smile=dict(eye='happy',brow='arch',mouth='grin',my=-.2),sad=dict(eye='down',brow='worry',mouth='sad',head=dict(pitch=5,dy=-.5))),ink('kf'),marks=[('rok',(0,14.6,7.9))])
# 8. 보람 아저씨(지게부대)
def _boram(mood):
    B=body('S_kt',dict(jaw=1.02,cheek=1.04,nose=1.05,long=.2),dict(sh=1.0,drop=.6),'J_wht',nk=3.9); h='H_g'
    WIN or B.m.add('head',ell(7.5,7.0,7.8,.95,.95,v0=-4).move(0,8.4,-.6),h,'hair'); nape(B,h); sideburn(B,h,l=60)
    if WIN:      # 누빈 방한모: 털 단과 끈 달린 귀덮개
        B.win=True; B.m.add('head',lathe([(0,8.8),(3.6,8.4),(6.2,7.0),(7.9,4.8),(8.4,2.6),(8.3,2.0)],sz=1.04).move(0,8.8,-.3),'J_navy','cap'); B.m.add('head',lathe([(8.1,3.0),(9.0,2.4),(9.1,.0),(8.3,-.7)],sz=1.03).move(0,8.9,-.2),'F_pile','cuff',bias=.06)
        for q,t in (([(43,27),(47,17),(55,10)],2),([(56,27),(59,17),(62,9.5)],2),([(70,27),(70,17),(67,10)],2),([(82,26),(79,18),(73,11)],1)): B.line(q,1.2,None,t,clip=['J_navy'])
        for x in range(33,96,7): B.line([(x,30.5+abs(x-62)*-.03),(x+1.6,36.5+abs(x-62)*-.03)],1.2,None,(-1,),clip=['F_pile'])
        B.poly([(25.4,37),(46.6,41),(48,52),(47,63),(44,72.5),(39.4,77.4),(33,74),(28,64),(25.2,50)],'J_navy',4,'flapL',shade=[([(45,42),(46,56),(43,71)],3,3.0),([(29.4,42),(29.4,54),(33,66)],5,2.6)]); B.line([(46.8,42),(48,52),(47,63),(43.6,73),(40,77.4)],3.0,'F_pile',5,'flapF',shade=[([(48.6,50),(47.4,64),(43,75)],3,1.6)])
        B.line([(37,51),(38.4,65)],1.1,None,(-1,),clip=['J_navy']); B.poly([(82,36),(89,37),(90.6,48),(89,60),(85.6,67),(82,66),(80,50)],'F_pile',3,'flapR',z=-99,shade=[([(88,40),(89,50),(86,65)],2,2.0)])
    else:
        B.m.add('head',lathe([(7.8,-1.5),(8.15,-1.1),(8.3,0),(8.15,1.1),(7.7,1.5)],sz=1.04).rx(-4).move(0,9.7,-.3),'W_scarf','towel')
        for q,t in (([(34,24),(39,14),(48,8)],2),([(42,24),(47,13),(56,7)],2),([(52,24),(56,13),(62,8)],2),([(63,24),(66,15),(70,11)],2),([(38,24),(43,14),(52,8)],5),([(47,24),(51,14),(58,8)],5)): B.line(q,1.3,None,t,clip=['H_g'])
        B.poly([(22,29),(17,27),(12,30),(13,36),(18,38),(24,36)],'W_scarf',4,'kn1',shade=[([(13,35),(19,37),(24,35)],3,1.8)]); B.poly([(20,34),(14,40),(12,48),(12,48),(19,45),(25,38)],'W_scarf',3,'kn2',shade=[([(18,38),(14,46)],2,1.3)])
    for x0,x1,z in ((7,14,-80),(101,95,-80)): B.poly([(x0-2.6,58),(x0+2.6,57),(x1+3,130),(x1-3,130)],'G_wd',4 if x0<50 else 3,'jg%d'%x0,curved=False,z=z,shade=[([(x0+1.8,58),(x1+2,130)],2,1.6)])
    # 저고리와 조끼
    vneck(B,'S_kt','J_wht')
    B.poly([(33,87),(33,87),(29,93),(33,99),(44,108),(57,121),(64,130),(64,130),(73,130),(73,130),(62,116),(50,104),(39,95)],'J_wht',5,'gitL',shade=[([(31,95),(44,106),(58,120),(68,130)],4,1.6)]); B.poly([(70,88),(70,88),(74,92),(72,100),(66,110),(60,117),(60,117),(56,112),(56,112),(62,104),(67,97)],'J_wht',4,'gitR',shade=[([(73,93),(70,103),(61,116)],3,1.6)])
    B.poly([(20,97),(29,94),(33,99),(44,109),(55,121),(60,130),(12,130),(12,130),(14,112)],'J_brn',4,'vestL',shade=[([(28,97),(40,108),(53,121),(57,130)],5,1.4),([(24,110),(27,130)],3,1.6)]); B.poly([(74,93),(84,95),(93,99),(97,112),(96,130),(74,130),(74,130),(66,118),(66,118),(71,106)],'J_brn',3,'vestR',shade=[([(86,98),(92,112),(90,130)],2,2.2)])
    strap(B,[(18,97),(23,112),(24,130)],'G_wd',5); strap(B,[(91,97),(91,112),(88,130)],'G_wd',4.4,3); WIN and muffler(B,WIN['f'],4,True,3); return B
def _boram_post(B,b,mood):
    c=ink('kt',B=(120,116,114),G=(206,202,194),g=(158,152,146)); x,y=B.at(b,(0,.9,7.4)); L=[]
    L+=stamp({'smile':['...GGG...GGG...','..GGGGGGGGGGG..','.GGG.......GGG.']}.get(mood,['...GGG...GGG...','..GGGGGGGGGGGG.','.GGg.......gGG.','.Gg.........gG.']),x-1,y+.5,c)
    x,y=B.at(b,(0,-1.9,6.6)); L+=stamp(['..GGGGGGG..','.gGGGGGGGg.','.gGGGGGGGg.','..gGGGGGg..','..ggGGGg...','...gGGg....','....gg.....'],x-1,y+1,c)
    x,y=B.at(b,(-4.9,2.6,5.4)); L+=stamp(['k.....','.k....','..k...','...k..'],x+3,y+3,c); x,y=B.at(b,(0,8.6,6.9)); L+=[] if getattr(B,'win',0) else stamp(['.kkkkkkkkkk..','..............'],x-2,y,c); return L
Who('boram','보람',_boram,dict(normal=dict(eye='old',brow='thick',mouth='line',nose='big'),tense=dict(eye='tense',brow='thickstern',mouth='firm'),smile=dict(eye='happy',brow='worry',mouth='smile')),ink('kt',B=(112,108,108)),post=_boram_post)
# 9. 나루 중사(박격포)
def _naru(mood):
    B=body('S_t',dict(jaw=1.04,cheek=1.0),dict(sh=1.04),nk=4.1); nape(B); sideburn(B,l=60)
    B.m.add('head',lathe([(0,8.6),(3.6,8.2),(6.2,6.8),(7.8,4.6),(8.2,2.6),(8.1,2.2)],sz=1.04).move(0,8.6,-.3),'J_ol2','knit',tex=knit); B.m.add('head',lathe([(8.0,3.0),(8.6,2.6),(8.7,.6),(8.2,.0)],sz=1.04).move(0,8.6,-.3),'J_ol2','cuff',tex=knit,bias=.05); B.m.add('head',ell(5.8,.8,4.4,.6,.9,u0=-90,u1=90).rx(8).move(0,9.4,6.6),'J_ol2','bill',w=1.1)
    B.poly([(88,104),(98,30),(106,31),(98,106)],'G_st',4,'tube',curved=False,z=-60,shade=[([(105,32),(97,105)],2,3),([(99,34),(91,100)],6,1.4)]); B.poly([(96,24),(108,25),(107,33),(95,32)],'G_st',3,'muz',curved=False,z=-59,shade=[([(98,26),(98,31)],5,1.4)])
    collar(B); scarf(B,'W_blue',4); folds(B,FOLD); braces(B); return B
def knit(b,T,yy,xx,L):
    a=np.arctan2(L[:,0],L[:,2]+.3)*8/1.25; k=(a-np.floor(a))<.34; T[yy[k],xx[k]]=np.maximum(T[yy[k],xx[k]]-1,1)
def _naru_post(B,b,mood):
    x,y=B.at(b,(0,-.9,6.5)); return stamp(['g...g...g...g','..g...g...g..','g...g...g...g'],x-2,y+1,ink('t'))
Who('naru','나루',_naru,dict(normal=dict(eye='sly',brow='firm',mouth='line',nose='big'),tense=dict(eye='tense',brow='thickstern',mouth='firm'),smile=dict(eye='happy',brow='firm',mouth='grin',my=-.4)),ink('t'),post=_naru_post)
# ================= 덧붙인 부품 =================
def glasses(B,b,c=(52,40,40),hi=(236,246,250),r=((8.2,7.4),(6.6,7.4)),ey=4.5):
    """둥근 안경. 테 한 겹과 유리에 비친 빛 두 줄"""
    L=[]; q=[]
    for (rx,ry),s in zip(r,(-1,1)):
        x,y=B.at(b,(s*3.05,ey,6.9)); q.append((x,y,rx)); P=set()
        for t in np.linspace(0,2*np.pi,240): P.add((int(round(x+rx*np.cos(t))),int(round(y+ry*np.sin(t)))))
        L+=[(i,j,c) for i,j in P]
        for d in (0,2): L+=[(int(round(x-rx*.45+d+k)),int(round(y+ry*.45-k-d*.4)),hi) for k in range(2 if d else 3)]
    (x0,y0,r0),(x1,y1,r1)=q
    for i in range(int(round(x0+r0)),int(round(x1-r1))+1): L.append((i,int(round(y0-1.5)),c)); 
    for k in range(1,14): L.append((int(round(x0-r0-k)),int(round(y0-1.5-k*.10)),c))
    return L
def hair_face(B,b,kind,c,mood='normal',table='TASH',p=(0,1.5,8.0),d=(-1,.5)):
    T=getattr(bface,table); k=kind+('_s' if mood=='smile' and kind+'_s' in T else ''); x,y=B.at(b,p); return stamp(T[k],x+d[0],y+d[1],c)
def shadow_beard(B): 
    """면도 자국: 턱과 뺨 아래를 한 단계 어둡게"""
    B.poly([(39,63),(41,72),(48,80),(56,85),(64,86),(71,83),(76,76),(77,69),(73,72),(72,76),(62,76),(60,70),(54,71),(47,69)],None,(-1,),'sb',clip=['S_'])
def tee(B,c='W_scarf',t=4):
    if WIN: return shirt(B)
    B.poly([(38,91),(47,95),(56,96.5),(64,93),(69,90),(67,97),(60,102),(52,102),(43,98)],c,t,'tee',shade=[([(58,97),(68,92),(66,100),(59,103)],t-1)])
def lapel(B,c,near=5,far=3,shirt_=('J_ol2',4)):
    """넓은 외투 깃과 젖힌 섶"""
    B.poly([(35,89),(46,95),(56,97),(65,93),(70,89),(68,104),(62,122),(57,122),(47,108)],shirt_[0],shirt_[1],'shirt',shade=[([(57,97),(67,92),(67,106),(61,121),(58,120)],shirt_[1]-1)])
    B.poly([(33,88),(33,88),(26,94),(20,102),(20,102),(32,107),(32,107),(28,113),(28,113),(44,121),(56,130),(56,130),(62,130),(62,130),(54,116),(44,102),(37,96)],c,near,'lapL',shade=[([(22,102),(33,106),(41,103)],near-1,1.8),([(29,113),(45,120),(58,130),(62,128),(52,117)],near-1,2.4),([(32,107),(41,102)],near-3,1.1)])
    B.poly([(72,87),(72,87),(79,92),(85,100),(85,100),(77,105),(77,105),(81,112),(81,112),(72,121),(65,130),(65,130),(61,130),(61,130),(63,117),(67,103),(72,95)],c,far,'lapR',shade=[([(84,100),(77,105),(81,112),(73,120)],far-1,2.4)])
def straphelm(B,c='W_lea'): chinstrap(B,c,((38,39),(38.5,50),(42,64),(48,76),(55,83)))
def fur(B,pts,c='F_fur',t=4,grp='fur',z=None,n=22,l=2.6,seed=1,rows=()):
    """털 조각: 바깥 털끝 + 안쪽의 짧은 결"""
    B.poly(pts,c,t,grp,z=z); tuft(B,pts,c,n,l,seed,t,grp,z); P=mask(curve(pts))>=.5; r=np.random.default_rng(seed+9); yy,xx=np.nonzero(P); x0,x1,y0,y1=xx.min(),xx.max(),yy.min(),yy.max(); k=0
    for y in np.arange(y0+4,y1-3,5.6):
        for x in np.arange(x0+4+(k%2)*4.6,x1-3,9.2):
            xi,yi=int(x+r.uniform(-1,1)),int(y+r.uniform(-1,1)); w=(xi-x0)/(x1-x0+1); h=(yi-y0)/(y1-y0+1)
            if 0<=xi<W-1 and 0<=yi<W-3 and P[yi,xi] and P[min(yi+3,W-1),xi]:
                d=2.2*(w-.5); up=w+h*.7<.72; B.line([(xi-2,yi),(xi-.4+d*.4,yi+2.6),(xi+1.6+d,yi+.4)] if k%2 else [(xi-1.4,yi-.4),(xi+d*.5,yi+2.8)],1.2,None,t+1 if up else t-1,clip=[c],z=z); 
        k+=1
def ushanka(B,c='J_pva',f='F_fur'):
    """귀덮개를 올려 묶은 방한모"""
    B.m.add('head',ell(7.9,7.6,8.0,.95,.95,v0=-4).move(0,8.6,-.5),c,'cap0'); B.m.add('head',lathe([(0,8.2),(4.2,7.9),(6.9,6.6),(8.0,4.2),(8.1,0)],sz=1.02).move(0,9.0,-.3),c,'cap0')
    for q in ([(46,24),(48,12),(55,5)],[(64,24),(66,12),(61,5)],[(80,24),(78,14),(68,6)]): B.line(q,1.3,None,(-1,),clip=[c])
    fur(B,[(83,11),(90,9),(96,14),(98,25),(95,36),(88,40),(83,36)],f,3,'flR',seed=4,n=16)
    fur(B,[(33,18),(46,13.5),(60,12.5),(74,14.5),(85,19),(89,28),(87,37),(76,41),(60,42),(44,41),(33,39),(29,30)],f,4,'front',seed=2,n=26)
    fur(B,[(12,17),(17,9),(25,7),(32,12),(36,23),(37,35),(33,44),(24,46),(16,41),(11,30)],f,4,'flL',seed=3,n=22); B.line([(30,8),(33,5),(38,5.5)],1.4,'W_lea',4,'tie')
def slouch(B,c='J_felt',b='J_band'):
    """먼 쪽 챙을 올려 붙인 넓은 챙모자"""
    y=9.4; B.poly([(73,12),(77,4),(85,1.5),(94,3.5),(99,10),(99.5,20),(96,31),(90,39),(82,41),(80,30)],c,3,'upR',z=-60,shade=[([(90,3),(98,10),(98,22),(92,36),(86,40),(90,24)],2),([(78,5),(86,3),(93,5)],5,1.6)])
    B.m.add('head',ell(7.5,7.0,7.7,.95,.95,v0=-2).move(0,8.6,-.4),c,'cap0'); B.m.add('head',lathe([(0,6.4),(3.0,6.9),(5.6,6.6),(7.0,4.8),(7.7,2.2),(7.9,0)],sz=1.05).move(0,y,-.2),c,'cap'); B.m.add('head',lathe([(7.85,2.5),(8.15,2.3),(8.2,.3),(7.9,.1)],sz=1.05).move(0,y,-.2),b,'band',w=1.2)
    def f(V):
        r=np.hypot(V[:,0],V[:,2]); k=np.clip((r-7.6)/5,0,1); x=np.clip(V[:,0]/9,0,1)**2; V[:,1]-=k*(1-x)*.9; V[:,0]-=k*x*4.6; V[:,1]+=k*x*2.2; return V
    B.m.add('head',lathe([(7.6,.35),(10.4,.1),(13.0,-.2),(12.9,-.7),(10.2,-.6),(7.6,-.4)],nu=60,sz=.98).bend(f).move(0,y,-.2),c,'brim',w=1.05,bias=.05)
    for q in ([(52,18),(56,10),(63,6)],): B.line(q,1.5,None,(-1,),clip=[c])
def coat_collar_fur(B,c='F_fur'):
    pts=[(24,96),(26,88),(33,84),(41,88),(50,93),(58,95),(66,92),(72,86),(79,86),(85,91),(87,97),(81,102),(76,106),(69,111),(62,113),(55,113),(46,110),(37,106),(30,102)]
    B.poly(pts,c,4,'furc',shade=[([(26,97),(38,103),(52,109),(64,110),(80,101)],3,3.0),([(34,87),(44,93),(56,98),(68,94)],5,1.6)])
    B.line([(58,95),(60,104),(62,113)],1.4,None,2); tuft(B,pts,c)
    for x,y,u in ((32,91,1),(40,96,1),(49,100,1),(34,99,0),(44,104,0),(54,108,0),(68,99,0),(76,94,0),(66,106,0),(80,97,0)): B.line([(x-2,y),(x-.2,y+2.4),(x+1.8,y+.4)],1.2,None,5 if u else 3,clip=[c])
def tuft(B,pts,c,n=30,l=3.0,seed=3,t=4,grp='furc',z=None):
    """털끝: 둘레를 따라 작은 이빨"""
    P=curve(pts,True,10); r=np.random.default_rng(seed); cx,cy=P.mean(0)
    for k in np.linspace(0,len(P)-1,n).astype(int): p=P[k]; d=p-[cx,cy]; d=d/np.linalg.norm(d); T=np.array([-d[1],d[0]]); q=p+d*r.uniform(.7,1)*l+T*r.uniform(-1.4,1.4); B.poly([tuple(p-T*1.9-d),tuple(p+T*1.9-d),tuple(q)],c,t if d[0]<.2 else t-1,grp,curved=False,z=z)
AL=dict(normal=dict(eye='calm',brow='flat',mouth='line'),tense=dict(eye='tense',brow='stern',mouth='firm'),smile=dict(eye='soft',brow='flat',mouth='smile'))
def mo(n={},t={},s={}): return dict(normal=dict(AL['normal'],**n),tense=dict(AL['tense'],**dict({k:v for k,v in n.items() if k in('nose','my','by','ey')},**t)),smile=dict(AL['smile'],**dict({k:v for k,v in n.items() if k in('nose','my','by','ey')},**s)))
BADGE_S=['..YYYYY..','.YWWWWWY.','YWWWRWWWY','YWRRRRRWY','YWWRRRWWY','YWWRWRWWY','.YWWWWWY.','..yyyyy..']
def _ally(skin,head,torso,cl,hair,nk=4.1,side=60):
    B=body(skin,head,torso,cl,nk=nk); nape(B,hair); sideburn(B,hair,l=side); return B
HB=dict(b={'B':(96,58,32),'G':(118,72,40)},y={'B':(168,120,52),'G':(196,148,72)},r={'B':(140,70,34),'G':(168,88,44)},k={},d={'B':(20,14,14),'G':(26,18,18)})
def beret(B,c,rim='G_bill'):
    """베레모: 이마 가죽 테 + 오른쪽 귀로 흘러내린 몸통"""
    B.m.add('head',ell(7.6,7.0,7.7,.95,.95,v0=-2).move(0,8.7,-.5),c,'cap0')
    B.poly([(87,36),(89,29),(87,20),(79,12.5),(66,8),(50,7),(35,10),(22,17),(13,26),(8.5,36),(10,43),(16,46.5),(23,45),(29,40),(40,37),(56,37.6),(72,37.6)],c,4,'beret',shade=[
        ([(88,34),(89,27),(85,18),(76,11),(70,16),(74,26),(76,37)],2),([(76,37),(66,29),(56,37),(66,38)],2),([(66,8),(79,13),(74,22),(74,34),(64,30),(62,18)],3),
        ([(78,33),(62,30.5),(44,33),(29,40),(20,46)],3,5.0),([(74,36),(58,35.5),(42,36),(30,41),(20,46)],2,2.2),([(28,18),(42,12.5),(56,12)],6,3.0),([(20,27),(34,18),(50,15.5)],5,4.6),([(74,30),(56,26),(36,28),(17,38)],3,1.5),([(76,24),(60,20),(42,20)],3,1.2)])
    B.line([(25,38.6),(40,40.4),(56,41.2),(72,40.4),(85.6,37.4)],3.8,rim,3,'rim',shade=[([(25,37.6),(40,39.2),(54,40)],5,1.2),([(66,41),(85,38)],2,3.4)])
# 미국: 스튜어트 중위
def _us(mood): B=_ally('S_l',dict(jaw=1.14,nose=1.15,chin=.15),dict(sh=1.05),'J_usjk','H_b',4.3); m1(B.m,'C_ushelm','C_usrim'); tee(B); collar(B,'J_usjk'); braces(B); straphelm(B); folds(B,FOLD); return B
Who('ally_us','스튜어트',_us,mo(dict(eye='calm',brow='firm',mouth='half',nose='big'),s=dict(eye='soft',mouth='grin',my=-.4)),ink('l',**IRIS['blue'],**HB['b']),marks=[(['.WWWW.','.WWWW.','.WWWw.','.WWWw.','.WWWw.','.WWWw.','.wwww.'],)])
# 영국: 에멧 중위
def _uk(mood): B=_ally('S_l',dict(jaw=1.0,nose=1.25,long=.35),dict(sh=.98),'J_uk','H_r',3.9); hats.brodie(B.m,'C_ukhelm','C_ukrim'); shirt(B,'J_uk',3); collar(B,'J_uk'); epaulet(B,'J_uk'); straphelm(B); muffler(B,'W_wool',4,False,1) if WIN else B.line([(83,99),(79,112),(71,121),(60,124)],2.0,'W_web',5,'lany'); folds(B,FOLD); return B
Who('ally_uk','에멧',_uk,mo(dict(eye='calm',brow='arch',mouth='line',nose='big',my=-.6),s=dict(eye='soft',mouth='smile')),ink('l',**IRIS['green'],**HB['r']),marks=[(['RRWWUU','RRWWUU','RRWWUU','rrwwuu'],(0,12.6,8.2))],post=lambda B,b,m: hair_face(B,b,'wing',ink('l',**HB['r']),m))
# 튀르키예: 오르한 중위
def _tr(mood): B=_ally('S_k',dict(jaw=1.12,nose=1.3,cheek=1.02),dict(sh=1.1,fat=1.1),'J_tcoat','H_k',4.5); m1(B.m,'C_ushelm','C_usrim'); shadow_beard(B); lapel(B,'J_tcoat',5,3,('J_usjk',4)); strap(B,[(96,97),(74,112),(48,130)],'W_lea',5); folds(B,FOLD); return B
Who('ally_tr','오르한',_tr,mo(dict(eye='sharp',brow='thick',mouth='line',nose='big',my=-.8),dict(brow='thickstern'),dict(eye='happy',brow='thick',mouth='smile')),ink('k'),marks=[(['RRRRRR','RRWWRR','RRWWRR','rrrrrr'],)],post=lambda B,b,m: hair_face(B,b,'bushy',ink('k'),m))
# 프랑스: 루이 대위
def _fr(mood): B=_ally('S_l',dict(jaw=.96,nose=1.2,long=.25,cheek=.94),dict(sh=1.0),'J_usjk','H_b',3.9); beret(B,'J_bfr'); shirt(B,'J_usjk',3); scarf(B,'W_blue',4); collar(B,'J_usjk'); epaulet(B,'J_usjk'); strap(B,[(24,102),(34,116),(42,130)],'W_lea',4); folds(B,FOLD); return B
Who('ally_fr','루이',_fr,mo(dict(eye='sly',brow='arch',mouth='half',nose='big',my=-.3),s=dict(eye='happy',brow='arch',mouth='grin')),ink('l',**IRIS['hazel'],**HB['b']),marks=[(['yYYYYYYy','YUUWWRRY','YUUWWRRY','YUUWWRRY','YUUWWRRY','.YUWWRY.','..yYYy..'],(2.9,11.3,7.4))],post=lambda B,b,m: hair_face(B,b,'thin',ink('l',**HB['b']),m))
# 그리스: 니코스 중위
def _gr(mood): B=_ally('S_k',dict(jaw=1.06,nose=1.35,brow=1.15),dict(sh=1.04),'J_usjk','H_k',4.3); m1(B.m,'C_ushelm','C_usrim'); shadow_beard(B); tee(B,'J_usjk',3); collar(B,'J_usjk'); braces(B); folds(B,FOLD); return B
Who('ally_gr','니코스',_gr,mo(dict(eye='sharp',brow='thick',mouth='line',nose='big'),dict(brow='thickstern',mouth='grit'),dict(eye='happy',brow='thick',mouth='laugh',my=-.6)),ink('k',**IRIS['hazel']),marks=[(['UUUUUUUU','UUUUUUUU','WWWWWWWW','WWWWWWWW','UUUUUUUU','uuuuuuuu'],)])
# 네덜란드: 얀 중위
def _nl(mood): B=_ally('S_l',dict(jaw=1.02,nose=1.1,long=.3),dict(sh=1.02),'J_us','H_y',4.1); m1(B.m,'C_ushelm','C_usrim'); scarf(B,'W_org',4); collar(B,'J_us'); braces(B); folds(B,FOLD); return B
Who('ally_nl','얀',_nl,mo(dict(eye='calm',brow='flat',mouth='line'),s=dict(eye='soft',mouth='grin',my=-.4)),ink('l',**IRIS['blue'],**HB['y']),marks=[(['OOOOOOOO','OOOOOOOO','WWWWWWWW','WWWWWWWW','OOOOOOOO','OOOOOOOO'],)])
# 벨기에: 뤼크 중위
def _be(mood): B=_ally('S_l',dict(jaw=.98,nose=1.05,cheek=1.08),dict(sh=1.0),'J_uk','H_b',4.0); beret(B,'J_bbe','W_lea'); shirt(B,'J_uk',3); collar(B,'J_uk'); epaulet(B,'J_uk'); braces(B); folds(B,FOLD); return B
Who('ally_be','뤼크',_be,mo(dict(eye='calm',brow='flat',mouth='line'),s=dict(eye='happy',mouth='smile')),ink('l',**IRIS['grey'],**HB['b']),marks=[(['yYYYYYYy','YKKYYRRY','YKKYYRRY','YKKYYRRY','YKKYYRRY','.YKYYRY.','..yYYy..'],(2.9,11.3,7.4))],post=lambda B,b,m: glasses(B,b,(74,56,44)))
# 태국: 솜차이 소위
def _th(mood): B=_ally('S_t',dict(jaw=.98,cheek=1.06,nose=.95),dict(sh=.95),'J_us','H_k',3.8); m1(B.m,'C_ushelm','C_usrim'); shirt(B,'J_ol2',4); collar(B,'J_us'); epaulet(B,'J_us'); straphelm(B,'W_web'); folds(B,FOLD); return B
Who('ally_th','솜차이',_th,mo(dict(eye='calm',brow='flat',mouth='line'),s=dict(eye='happy',brow='arch',mouth='grin',my=-.3)),ink('t'),marks=[(['RRRRRRRR','WWWWWWWW','NNNNNNNN','NNNNNNNN','WWWWWWWW','RRRRRRRR'],)])
# 필리핀: 라몬 중위
def _ph(mood): B=_ally('S_t',dict(jaw=1.03,cheek=1.02,nose=1.0),dict(sh=.99),'J_usjk','H_k',4.0); hats.fieldcap(B.m,'J_us',h=6.6,top=7.8,bl=5.2); scarf(B,'W_red',4); collar(B,'J_usjk'); strap(B,[(88,97),(66,113),(44,130)],'W_lea',4.4); folds(B,FOLD); return B
Who('ally_ph','라몬',_ph,mo(dict(eye='sharp',brow='firm',mouth='half',my=-.3),s=dict(eye='happy',brow='firm',mouth='grin',my=-.5)),ink('t'),marks=[(['YYUUUU','YYUUUU','YYRRRR','yyrrrr'],(0,12.2,7.8))],post=lambda B,b,m: hair_face(B,b,'thin',ink('t'),m))
# 콜롬비아: 디에고 중위
def _co(mood): B=_ally('S_kt',dict(jaw=1.02,nose=1.2,cheek=.98),dict(sh=1.02),'J_us','H_k',4.1); m1(B.m,'C_ushelm','C_usrim',tilt=-5,y=9.7); shadow_beard(B); shirt(B,'J_ol2',4); collar(B,'J_us'); braces(B); folds(B,FOLD); return B
Who('ally_co','디에고',_co,mo(dict(eye='sly',brow='thick',mouth='half',nose='big',my=-.4),dict(brow='thickstern'),dict(eye='happy',brow='thick',mouth='laugh',my=-.8)),ink('kt'),marks=[(['YYYYYYYY','YYYYYYYY','UUUUUUUU','RRRRRRRR'],(0,14.6,7.2))],post=lambda B,b,m: hair_face(B,b,'thick',ink('kt'),m))
# 에티오피아: 테스파예 중위
def _et(mood): B=_ally('S_d',dict(jaw=.98,nose=1.1,long=.3,cheek=.98),dict(sh=1.02),'J_us','H_k',4.0); m1(B.m,'C_ushelm','C_usrim'); shirt(B,'J_usjk',4); collar(B,'J_us'); epaulet(B,'J_us'); braces(B); straphelm(B,'W_web'); folds(B,FOLD); return B
Who('ally_et','테스파예',_et,mo(dict(eye='sharp',brow='firm',mouth='line',nose='big'),dict(mouth='firm'),dict(eye='soft',brow='flat',mouth='grin',my=-.4)),ink('d',**HB['d']),marks=[(['GGGGGGGG','GGGGGGGG','YYYYYYYY','YYYYYYYY','RRRRRRRR','RRRRRRRR'],)],post=lambda B,b,m: hair_face(B,b,'short',ink('d',G=(36,20,16),g=(66,36,26)),m,'CHIN',(0,-1.9,6.6),(-1,1)))
# 호주: 잭 중위
def _au(mood): B=_ally('S_l',dict(jaw=1.08,nose=1.15,chin=.1),dict(sh=1.06),'J_jung','H_y',4.4); slouch(B); shirt(B,'J_ol2',4); collar(B,'J_jung'); braces(B); folds(B,FOLD); return B
Who('ally_au','잭',_au,mo(dict(eye='sly',brow='flat',mouth='half',nose='big'),s=dict(eye='happy',brow='arch',mouth='laugh',my=-.5)),ink('l',**IRIS['blue'],**HB['y']))
# 캐나다: 톰 중위
def _ca(mood): B=_ally('S_l',dict(jaw=1.06,cheek=1.08,nose=1.0),dict(sh=1.03),'J_uk','H_r',4.2); hats.turtle(B.m,'C_ukhelm','C_ukrim'); shirt(B,'J_uk',3); collar(B,'J_uk'); epaulet(B,'J_uk'); braces(B); straphelm(B,'W_web'); folds(B,FOLD); return B
Who('ally_ca','톰',_ca,mo(dict(eye='big',brow='flat',mouth='line',ey=4.3),s=dict(eye='happy',mouth='grin',my=-.2)),ink('l',**IRIS['green'],**HB['r']),marks=[(['RRWWWWRR','RRWWWWRR','RRWWWWRR','rrwwwwrr'],(0,12.8,8.2))],post=lambda B,b,m: stamp(bface.FRECK,*(lambda q:(q[0],q[1]))(B.at(b,(-3.6,2.2,6.8))),ink('l')))
# 뉴질랜드: 위레무 포대장
def _nz(mood): B=_ally('S_t',dict(jaw=1.16,cheek=1.1,nose=1.15,wide=1.02),dict(sh=1.12,fat=1.1),'J_uk','H_k',4.9); hats.lemon(B.m,'J_feltnz','W_red'); [B.line(q,1.5,None,(-1,),clip=['J_feltnz']) for q in ([(43,25),(48,15),(55,5)],[(72,25),(68,14),(60,5)],[(57,25),(58,14),(58,6)])]; shirt(B,'J_uk',3); collar(B,'J_uk'); epaulet(B,'J_uk'); strap(B,[(28,104),(36,117),(44,130)],'W_lea',4); strap(B,[(84,104),(80,117),(74,130)],'W_lea',4); folds(B,FOLD); return B
Who('ally_nz','위레무',_nz,mo(dict(eye='calm',brow='thick',mouth='line',nose='big'),dict(brow='thickstern'),dict(eye='happy',brow='thick',mouth='laugh',my=-.5)),ink('t'))
# 인민군 군관
def _nko(mood):
    B=_ally('S_k',dict(jaw=1.0,cheek=.96),dict(sh=1.0),'J_nkoff','H_k',3.9,side=57); B.m.add('head',ell(7.7,7.0,7.8,.95,.95,v0=-2).move(0,9.4,-.4),'J_nkoff','cap0'); hats.visor(B.m,'J_nkoff','W_red','G_bill',h=6.8); stand_collar(B,'J_nkoff',4,3)
    B.poly([(42,92),(52,97),(52,103),(41,98)],'W_red',4,'tabL',curved=False,shade=[([(42,97),(52,102)],3,1.6)]); B.poly([(66,96),(71,92),(71,97),(66,101)],'W_red',3,'tabR',curved=False); placket(B,'G_br',57)
    for q,t in (([(4,103),(19,97),(27,98),(27,98),(25,104),(11,109),(4,109)],4),([(92,95),(101,98),(110,103),(110,103),(108,107),(98,104),(90,101)],3)): B.poly(q,'G_br',t,'sb%d'%t,curved=False); 
    B.line([(6,106),(24,100.5)],1.4,'W_red',4,'sr',curved='line'); strap(B,[(28,100),(50,116),(72,130)],'W_lea',5); folds(B,FOLD); return B
Who('nk_officer','군관',_nko,dict(normal=dict(eye='sharp',brow='firm',mouth='firm'),tense=dict(eye='tense',brow='stern',mouth='firm')),ink('k'),marks=[(BADGE_S,(0,10.6,8.8))])
# 중공군 지휘원
def _pvo(mood):
    B=body('S_kt',dict(jaw=1.04,cheek=1.05),dict(sh=1.08,fat=1.12,puff=.5),'J_pva',nk=4.2); nape(B); sideburn(B,l=60); ushanka(B)
    for x0,y0,x1,y1 in ((12,104,16,130),(27,103,31,130),(44,112,46,130),(75,108,74,130),(90,101,88,130),(102,102,100,130)): B.line([(x0,y0),(x1,y1)],1.3,None,(-1,),clip=['J_'])
    for y in (112,122): B.line([(4,y),(30,y+3),(60,y+5),(84,y+2),(108,y-2)],1.1,None,(-1,),clip=['J_'])
    coat_collar_fur(B); strap(B,[(86,101),(66,116),(46,130)],'W_lea',5); return B
Who('pva_officer','지휘원',_pvo,dict(normal=dict(eye='sharp',brow='thick',mouth='line',nose='big'),tense=dict(eye='tense',brow='thickstern',mouth='firm')),ink('kt'),marks=[(BADGE_S,(0,11.0,8.9))])
# ================= 이야기의 다른 사람들 =================
def vneck(B,skin,c):
    """목 아래로 드러난 살과, 목 뒤로 보이는 깃 안쪽"""
    w=B.nk*3.75; B.poly([(32.6,87),(36,82.5),(44,80),(60,80),(68,82.5),(72,87),(67,98),(40,98)],c,2,'bk',clip=['J_','bg'],noline=True)
    B.poly([(52-w,82),(52-w*.62,88),(50,92),(59,92.6),(52+w*.74,88.6),(52+w*.98,83),(67,100),(58,110),(48,104),(40,96)],skin,3,'neck',shade=[([(55,90),(52+w,82),(68,100),(58,109)],2)])
def jeogori(B,c='J_wht',rib='W_red',skin='S_kf',git=None,trim='W_scarf'):
    """저고리: 깃, 흰 동정, 고름"""
    vneck(B,skin,git or c)
    B.poly([(33,86),(33,86),(28,93),(33,100),(44,109),(54,118),(54,118),(62,113),(62,113),(50,104),(39,95)],git or c,5,'gitL',shade=[([(30,95),(42,107),(54,117)],4,2.0)]); B.poly([(71,87),(71,87),(75,92),(72,101),(64,112),(56,121),(48,130),(48,130),(41,130),(41,130),(52,116),(62,104),(67,96)],git or c,4,'gitR',shade=[([(74,93),(70,104),(60,117),(46,130)],3,2.0)])
    B.line([(35,88),(42,96),(52,104),(61,111)],3.4,trim,5,'djL',shade=[([(36,90),(43,98),(53,106),(61,112.4)],4,1.2)]); B.line([(70,88),(67,97),(61,107),(57,113)],3.0,trim,4,'djR')
    if rib:
        B.line([(57,116),(50,122),(46,131)],5.4,rib,4,'gr1',shade=[([(58.6,118),(52.6,124),(48.6,131)],3,1.8)]); B.line([(59,116),(63,123),(64,131)],5.0,rib,3,'gr2',shade=[([(57.6,118),(61,124),(62,131)],4,1.4)]); B.poly([(54,112),(61,111),(64,116),(60,120),(54,119)],rib,5,'knot',shade=[([(60,112),(63,116),(59,120)],3,1.8)])
    B.line([(15,99),(20,108),(22,118),(21,130)],1.3,None,(-2,),clip=['J_']); B.line([(97,98),(95,108),(95,118),(97,130)],1.3,None,(-1,),clip=['J_'])
def bunhair(B,h='H_k',pin='G_br',ear_=True):
    """가르마를 타서 쪽 찐 머리"""
    B.poly([(27,63),(21,62),(16,66),(15,73),(19,79),(26,80),(32,76),(34,70)],h,3,'bun',z=-20,shade=[([(18,76),(25,79),(32,75)],2,3),([(19,67),(23,65),(28,66)],5,1.6)])
    if pin: B.line([(8,75),(20,71),(30,69)],2.0,pin,5,'pin',z=-10)
    B.poly([(35,60),(33,55.6),(28,54.6),(24.4,57),(23.4,62),(22,56),(21.6,44),(25,30),(32,18),(44,10),(57,7.5),(70,10),(80,18),(85.5,29),(86.5,42),(85,51),(85,51),(83,43),(79,35),(72,29),(66,26.5),(66,26.5),(60,29),(52,34),(45,42),(41,50),(38.6,57),(37,63),(37,63)],h,3,'hair',shade=[([(66,26),(74,15),(84,30),(86,48),(80,36)],2),([(66,26),(62,15),(58,8)],1,1.4),([(29,38),(35,24),(46,15),(56,12)],5,3.0),([(33,44),(40,29),(52,20)],4,1.6),([(36,56),(39,44),(48,32),(60,24)],2,1.3),([(26,53),(28,45),(33,34)],2,1.3)])
    B.poly([(28.5,64),(33,67),(37,70),(38,75),(33,73),(29,69)],h,2,'nape2',z=-5)
def bowl(B,h='H_k'):
    """앞머리를 내린 단발(아이)"""
    B.poly([(82,40),(87,46),(89,56),(88,64),(83,69),(83,69),(83,60),(84,50)],h,2,'bobR',z=-99)
    B.poly([(33,73),(26,71),(21,63),(19,50),(21,34),(28,20),(41,10.5),(56,7),(71,10),(82,19),(88,32),(88.5,44),(88.5,44),(83,43),(83,43),(80,47),(77,42.5),(70,43.6),(66,47),(62,43.6),(54,44.6),(49,48),(46,45),(42.5,47),(40,54),(40,62),(42,71),(42,71),(38,74)],h,3,'hair',shade=[([(70,10),(82,20),(88,34),(88,44),(80,42),(76,26)],2),([(27,34),(36,21),(50,15),(62,15)],5,3.2),([(24,48),(29,46),(36,47)],4,1.6),([(46,44),(48,30),(56,18)],2,1.3),([(62,43),(64,29),(66,17)],2,1.3),([(33,72),(31,58),(34,42)],2,1.3),([(39,66),(37,56),(39,46)],2,1.3)])
def shorn(B,h='H_k'):
    """짧게 깎은 머리(학생)"""
    nape(B,h); B.poly([(38.5,58),(36,52),(34.6,47),(31,43.6),(27,44),(24.4,48),(23.4,40),(27,26),(36,16),(47,10.5),(59,9.5),(71,13),(79,21),(83.5,32),(84,41),(84,41),(80,36),(73,32.6),(62,32),(51,34),(44,38),(42,45),(41,53)],h,3,'hair',shade=[([(70,13),(80,22),(84,34),(76,33),(70,24)],2),([(30,33),(39,21),(51,15),(60,15)],4,3.6),([(35,29),(43,20),(52,17)],5,1.8),([(27,40),(33,38),(40,37)],2,1.6)])
def schoolcap(B,c='J_gaku'):
    """교모: 흰 띠와 모표"""
    B.m.add('head',ell(7.7,7.0,7.8,.95,.95,v0=-2).move(0,9.0,-.4),c,'cap0'); hats.fieldcap(B.m,c,bill='G_bill',band='W_scarf',h=6.6,top=8.4,puff=.9,bl=4.8,bw=5.8)
def gaku(B,button='G_br'):
    """검은 교복: 세운 깃과 금빛 단추"""
    B.line([(15,98.5),(20,105),(23,114),(23,130)],1.3,None,(-2,),clip=['J_']); B.line([(98,97),(96,105),(95.5,115),(97,130)],1.3,None,(-1,),clip=['J_']); B.line([(62,103),(64,116),(64,130)],1.3,None,(-2,),clip=['J_']); stand_collar(B,'J_gaku',4,3,badge='G_br'); B.line([(34,85),(42,89.6),(51,93),(60,94)],1.6,'W_scarf',5,'inL')
    for x,y in ((60,109.5),(61,120.5)): B.poly([(x-2,y-2),(x+2,y-2),(x+2,y+2),(x-2,y+2)],button,5,'gb%d'%int(y),shade=[([(x+1.4,y-1),(x+1.4,y+2)],3,1.4)])
def bando(B,c='W_web',pts=((20,99),(38,113),(58,130)),wd=9,n=4,gap=11):
    """어깨에 멘 천 탄띠"""
    B.line(list(pts),wd,c,4,'bando',shade=[([(x+wd*.16,y+wd*.38) for x,y in pts],3,2.4)]); P=curve(list(pts),False,14); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    for k in range(1,12):
        d=k*gap*.72
        if d>L[-1]-2: break
        i=np.searchsorted(L,d); p=P[i]; t=P[min(i+1,len(P)-1)]-P[i-1]; t/=np.linalg.norm(t); q=np.array([-t[1],t[0]]); B.line([tuple(p-q*wd*.46),tuple(p+q*wd*.46)],1.2,None,2,clip=[c])
def kapok(B,c='J_kap'):
    """부풀린 구명조끼"""
    B.poly([(30,88),(30,88),(22,95),(15,103),(12,116),(12,130),(12,130),(53,130),(53,130),(54,118),(50,108),(42,100),(35,94)],c,4,'kpL',shade=[([(47,104),(53,118),(52,130)],3,4.0),([(13,122),(24,125),(52,124)],2,1.5),([(16,107),(28,109),(48,107)],2,1.5),([(20,100),(17,110),(16,120)],5,2.4)])
    B.poly([(74,87),(74,87),(83,93),(93,100),(98,112),(98,130),(98,130),(66,130),(66,130),(64,118),(66,107),(70,98)],c,3,'kpR',shade=[([(94,102),(97,114),(96,130)],2,3.4),([(65,123),(80,125),(97,121)],1,1.5),([(68,108),(82,109),(95,106)],1,1.5)])
    B.line([(53,112),(59,114),(66,112)],2.2,'W_scarf',4,'tie1'); B.poly([(56,111),(62,111),(63,117),(57,118)],'W_scarf',4,'tk'); B.line([(57,117),(53,124),(54,130)],1.8,'W_scarf',4,'t2'); B.line([(62,117),(65,123),(64,130)],1.8,'W_scarf',3,'t3')
def wrinkle(B,b,c):
    """이마·눈가·볼의 잔주름"""
    L=[]; x,y=B.at(b,(0,8.7,6.9)); L+=stamp(['.kkkkkkkkkkk..'],x-3,y,c); x,y=B.at(b,(-5.0,2.4,5.2)); L+=stamp(['s....','.s...','..s..','..s..'],x+4,y+3,c); x,y=B.at(b,(0,.9,7.2)); L+=stamp(['S..............','.S............S','..............S'],x-1,y-3,c); return L
def ch(id,name,make,n,t={},s={},d={},**k): Who(id,name,make,dict(mo(n,t,s),sad=dict(dict(eye='down',brow='worry',mouth='sad',head=dict(pitch=5,dy=-.5)),**d)),**k)
# --- 해군 백두산함 ---
def navycap(B): B.m.add('head',ell(7.7,7.0,7.8,.95,.95,v0=-2).move(0,9.4,-.4),'W_scarf','cap0'); hats.visor(B.m,'W_scarf','J_navy','G_bill',h=6.6)
def _parang(mood): B=body('S_k',dict(jaw=1.04,cheek=.97),dict(sh=1.02),'J_navy',nk=4.0); navycap(B); nape(B); sideburn(B); shirt(B,'W_scarf',4); B.poly([(54,94),(62,94),(64,100),(62,113),(57,113),(55,101)],'J_blk',4,'necktie',shade=[([(60,95),(62,103),(61,113)],2,2)]); collar(B,'J_navy',pocket=False); B.poly([(5,103),(19,97),(27,98),(27,98),(25,104),(11,109),(4,109)],'J_navy',4,'sbL',curved=False); B.line([(8,106.5),(24,100.5)],1.8,'G_br',5,'sbl'); folds(B,FOLD); strap(B,[(28,104),(36,117),(44,130)],'W_lea',3.6); strap(B,[(84,104),(80,117),(74,130)],'W_lea',3.6); return B
BADGE_N=['...YYY...','..Y...Y..','...YYY...','....Y....','.Y..Y..Y.','.YY.Y.YY.','..YYYYY..','....y....']
ch('parang','파랑',_parang,dict(eye='sharp',brow='firm',mouth='line'),s=dict(eye='soft',mouth='smile'),ink_=ink('k'),marks=[(BADGE_N,(0,13.6,8.8))])
def _neoul(mood): B=body('S_t',dict(jaw=1.12,cheek=1.04,nose=1.1),dict(sh=1.05,fat=1.05),'J_navy',nk=4.6); m1(B.m,'C_navy','C_nrim'); nape(B); sideburn(B,l=61); shadow_beard(B); shirt(B,'J_gry',4); collar(B,'J_navy',pocket=False); kapok(B); B.line([(40,99),(48,112),(50,122)],1.6,'W_scarf',5,'pipe'); straphelm(B); return B
ch('neoul','너울',_neoul,dict(eye='sharp',brow='thick',mouth='firm',nose='big'),dict(brow='thickstern',mouth='grit'),dict(eye='happy',brow='thick',mouth='grin',my=-.4),ink_=ink('t'),marks=[('rok',)],post=lambda B,b,m: hair_face(B,b,'thick',ink('t'),m))
def sailor(B):
    """수병 깃과 흰 두 줄, 검은 매듭"""
    B.poly([(33,86),(39,90),(47,94.5),(56,96),(64,93),(70,87),(66,102),(58,113),(48,106),(38,98)],'W_scarf',5,'ts',shade=[([(58,97),(68,91),(65,102),(58,112)],3)]); B.line([(37,97),(47,102),(58,104),(66,99)],1.5,'W_blue',3,'tsl')
    B.poly([(33,86),(33,86),(24,92),(12,100),(12,100),(17,113),(17,113),(34,112),(50,117),(58,121),(58,121),(60,114),(47,104),(38,96)],'J_navy',4,'scL',shade=[([(34,88),(44,100),(58,114)],2,1.6),([(24,94),(16,101),(19,109)],5,1.6)]); B.line([(16.5,101),(21,110),(35,109),(50,113.6),(57,117)],1.3,'W_scarf',5,'sl1'); B.line([(20,100),(24,107),(37,106),(50,110),(58,114)],1.2,'W_scarf',5,'sl2')
    B.poly([(71,86),(71,86),(80,92),(92,99),(92,99),(89,110),(89,110),(76,112),(64,117),(58,121),(58,121),(59,113),(67,103)],'J_navy',3,'scR',shade=[([(90,100),(88,110),(76,111)],2,2)]); B.line([(88,100),(85.6,107),(74,109),(62,115)],1.2,'W_scarf',4,'sr1')
    B.poly([(53,113),(62,112),(65,118),(61,123),(54,122)],'J_blk',4,'kn'); B.line([(56,121),(51,127),(50,131)],5,'J_blk',4,'k1'); B.line([(61,121),(66,127),(68,131)],5,'J_blk',3,'k2')
def gob(B):
    """흰 수병 모자"""
    B.m.add('head',ell(7.5,7.4,7.8,.95,.95,v0=0).move(0,8.6,-.6),'W_scarf','gobt'); B.m.add('head',lathe([(8.0,-1.0),(9.0,3.4),(8.6,3.9),(7.5,.4)],sz=1.03).rx(-7).move(0,9.6,-.5),'W_scarf','gobb',w=1.1,bias=.1)
    B.line([(25,34),(40,38.4),(58,39.4),(74,37),(88,32)],1.3,None,(-1,),clip=['W_scarf'])
def binoc(B,y=0):
    """목에 건 쌍안경"""
    B.poly([(40,113+y),(52,113+y),(54,131),(38,131)],'G_st',3,'bnL',shade=[([(50,114+y),(52,131)],1,3),([(42,115+y),(41,130)],5,1.8)]); B.poly([(60,113+y),(71,113+y),(74,131),(59,131)],'G_st',3,'bnR',shade=[([(70,114+y),(72,131)],1,3),([(62,115+y),(61.5,130)],5,1.8)]); B.poly([(51,117+y),(61,117+y),(61,123+y),(51,123+y)],'G_st',2,'bnC'); B.line([(38.5,115+y),(46,115.6+y),(53,115+y)],1.6,None,5,clip=['G_st']); B.line([(59.5,115+y),(66,115.6+y),(72,115+y)],1.6,None,5,clip=['G_st'])
def _mirinae(mood): B=body('S_kt',dict(jaw=.9,cheek=1.02,nose=.9,chin=-.3),dict(sh=.9),'J_navy',nk=3.5); gob(B); nape(B); sideburn(B,l=56); sailor(B); strap(B,[(34,96),(40,106),(44,115)],'W_lea',2.4); strap(B,[(72,96),(70,106),(67,115)],'W_lea',2.4,3); binoc(B,4); return B
ch('mirinae','미리내',_mirinae,dict(eye='big',brow='flat',mouth='line',ey=4.2,by=7.0,nose='small'),dict(eye='big',brow='worry',mouth='shout',my=-.4),dict(eye='happy',brow='arch',mouth='grin'),ink_=ink('kt'))
def _haesol(mood): B=body('S_kf',dict(jaw=.96,cheek=1.0),dict(sh=.96),'J_navy',nk=3.7); m1(B.m,'C_navy','C_nrim'); nape(B); sideburn(B); shirt(B,'J_gry',4); collar(B,'J_navy'); folds(B,FOLD); strap(B,[(84,97),(64,113),(40,130)],'W_scarf',4.6); return B
ch('haesol','해솔',_haesol,dict(eye='calm',brow='flat',mouth='line'),s=dict(eye='soft',mouth='smile'),ink_=ink('kf'),marks=[('ui',(0,13.8,7.6))])
# --- 해병 ---
def camo_b(b,T,yy,xx,L):
    pass
def _marine(mood):
    B=body('S_kt',dict(jaw=1.1,cheek=.98,nose=1.05),dict(sh=1.06,fat=1.05),'J_mar',nk=4.6); m1(B.m,'C_camA','C_rim'); nape(B); sideburn(B,l=59)
    for pts,c in (([(24,30),(28,22),(34,24),(39,20),(43,26),(40,31),(33,30),(28,34)],'C_camB'),([(44,8),(52,6),(56,10),(63,8),(66,13),(59,17),(54,15),(47,17)],'C_camC'),([(50,22),(58,19),(63,23),(60,28),(66,31),(61,36),(54,33),(49,35),(46,29)],'C_camB'),([(69,20),(75,17),(80,21),(78,27),(84,31),(80,36),(73,34),(70,28)],'C_camC'),([(36,33),(42,30),(46,34),(43,38),(36,38)],'C_camC'),([(72,8),(78,12),(82,18),(77,17),(72,13)],'C_camB'),([(85,24),(89,30),(89,36),(85,33)],'C_camB')): B.poly(pts,c,None,'helmet',clip=['C_camA'])
    tee(B,'W_web',4); collar(B,'J_mar'); braces(B); straphelm(B); folds(B,FOLD); return B
ch('haebyeong','해병',_marine,dict(eye='sharp',brow='thick',mouth='firm'),dict(brow='thickstern',mouth='grit'),dict(eye='soft',brow='thick',mouth='smile'),ink_=ink('kt'),marks=[('rok',)])
# --- 학도병 ---
def _handeul(mood): B=body('S_k',dict(jaw=.98,cheek=1.0,chin=-.1),dict(sh=.93),'J_gaku',nk=3.6); schoolcap(B); nape(B); sideburn(B,l=55); gaku(B); bando(B); return B
CAPB=['.YYYYY.','YyYYYyY','YYyyyYY','.YYYYY.','..YYY..']
ch('handeul','한들',_handeul,dict(eye='calm',brow='firm',mouth='half'),s=dict(eye='happy',brow='arch',mouth='grin',my=-.3),marks=[(CAPB,(0,12.6,8.6))],ink_=ink('k'))
def _haksaeng(mood): B=body('S_kf',dict(jaw=.92,cheek=1.04,nose=.9,chin=-.3),dict(sh=.88),'J_gaku',nk=3.3); shorn(B); gaku(B); bando(B,'W_scarf',((86,98),(66,113),(44,131)),7,4,99); return B
ch('haksaeng','학생',_haksaeng,dict(eye='big',brow='firm',mouth='firm',ey=4.2,by=7.0,nose='small'),dict(brow='worry',mouth='shout',eye='big',my=-.4),dict(eye='happy',brow='arch',mouth='grin'),ink_=ink('kf'))
def _dolmaru(mood): B=body('S_kt',dict(jaw=1.18,cheek=1.12,nose=1.05),dict(sh=1.05,fat=1.1),'J_gaku',nk=4.5); schoolcap(B); nape(B); sideburn(B,l=56); gaku(B); bando(B); strap(B,[(94,98),(94,112),(92,130)],'W_web',6,3); return B
ch('dolmaru','돌마루',_dolmaru,dict(eye='sharp',brow='thick',mouth='line',nose='big'),dict(brow='thickstern',mouth='grit'),dict(eye='happy',brow='thick',mouth='laugh',my=-.5),marks=[(CAPB,(0,12.6,8.6))],ink_=ink('kt'))
def _dalbit(mood): B=body('S_kf',dict(jaw=.88,cheek=.98,nose=.85,chin=-.1),dict(sh=.86),'J_gaku',nk=3.2); schoolcap(B); nape(B); sideburn(B,l=57); gaku(B); strap(B,[(84,97),(64,113),(40,130)],'W_scarf',4.6); return B
ch('dalbit','달빛',_dalbit,dict(eye='calm',brow='flat',mouth='line',nose='small'),dict(brow='worry'),dict(eye='soft',mouth='smile'),marks=[(CAPB,(0,12.6,8.6))],ink_=ink('kf'))
def _nabil(mood):
    B=body('S_kt',dict(jaw=1.1,cheek=.96,nose=1.1),dict(sh=1.06),'J_ol',nk=4.5); m1(B.m); nape(B); sideburn(B,l=60); shadow_beard(B); scarf(B,'J_grn',3); collar(B); bando(B); folds(B,FOLD); r=np.random.default_rng(5)
    for k,(x,y,a) in enumerate(((30,21,-48),(40,14,-26),(51,12,-8),(63,12,12),(74,16,32),(84,26,56),(36,29,-60),(58,23,6),(70,26,30),(47,26,-20))):
        d=np.array([sin(radians(a)),-cos(radians(a))]); q=np.array([-d[1],d[0]]); p=np.array([x,y],float); B.poly([tuple(p-d*3),tuple(p+q*2.6+d*2),tuple(p+d*8),tuple(p+d*8),tuple(p-q*2.6+d*2)],'J_grn',(5,4,3)[k%3],'lf%d'%k,shade=[([tuple(p-d*2),tuple(p+d*7)],2,1.1)])
    return B
ch('nabil','나빌레',_nabil,dict(eye='sharp',brow='thick',mouth='firm',nose='big'),dict(brow='thickstern'),dict(eye='soft',brow='thick',mouth='smile'),ink_=ink('kt'))
# --- 신병, 밀러 하사 ---
def _yunseul(mood): B=body('S_kf',dict(jaw=.92,cheek=1.08,nose=.85,chin=-.3),dict(sh=.88),nk=3.3); m1(B.m,k=1.06,y=9.0); nape(B); sideburn(B,l=57,top=41); fringe(B); shirt(B); collar(B); braces(B); folds(B,FOLD); return B
ch('yunseul','윤슬',_yunseul,dict(eye='big',brow='flat',mouth='line',ey=4.2,by=6.9,nose='small'),dict(eye='big',brow='worry',mouth='firm'),dict(eye='big',brow='arch',mouth='grin'),ink_=ink('kf'),marks=[('rok',(0,14.6,7.9))],post=lambda B,b,m: stamp(bface.FRECK,*(lambda q:(q[0],q[1]))(B.at(b,(-3.6,2.2,6.8))),ink('kf')))
def _miller(mood): B=_ally('S_l',dict(jaw=1.2,nose=1.25,cheek=1.0,chin=.2),dict(sh=1.07,fat=1.08),'J_us','H_b',4.8); m1(B.m,'C_ushelm','C_usrim',tilt=-6,y=9.8); shadow_beard(B); tee(B,'J_ol2',4); collar(B,'J_us'); braces(B); B.line([(27,42),(24,52),(25,64),(28,74)],2.4,'W_lea',4,'loose'); folds(B,FOLD); return B
ch('miller','밀러',_miller,dict(eye='sly',brow='thick',mouth='half',nose='big'),dict(brow='thickstern',mouth='grit'),dict(eye='happy',brow='thick',mouth='grin',my=-.4),ink_=ink('l',**IRIS['hazel'],**HB['b']),marks=[(['WWWW....WWWW','.WWWW..WWWW.','..WWWWWWWW..','...WWWWWW...','....WWWW....'],(0,14.8,7.0))])
# --- 배 사람, 기관사 ---
def _seonwon(mood): B=body('S_t',dict(jaw=1.1,cheek=1.06,nose=1.15),dict(sh=1.05,fat=1.05),'J_navy',nk=4.5); B.m.add('head',lathe([(0,8.9),(3.4,8.5),(6.0,7.0),(7.7,4.6),(8.1,2.6),(8.0,2.2)],sz=1.04).move(0,8.6,-.3),'J_navy','knit',tex=knit); B.m.add('head',lathe([(7.9,3.2),(8.6,2.8),(8.7,.4),(8.2,-.2)],sz=1.04).move(0,8.6,-.3),'J_navy','cuff',tex=knit,bias=.1); nape(B,'H_g'); sideburn(B,'H_g',l=63); stand_collar(B,'J_gry',4,3,h=2); collar(B,'J_navy',pocket=False); folds(B,FOLD); return B
def beard(B,b,m,c):
    x,y=B.at(b,(0,-1.2,6.6)); return stamp(['g.................g','GG...............gG','GGG.............gGG','.GGGG.........gGGG.','.GGGGGGGGGGGGGGGGG.','..GGGGGGGGGGGGGGG..','...GgGGGGGGGGGgG...','.....GgGGGGGgG.....'],x-2,y+1,c)+hair_face(B,b,'bushy',c,m)
ch('seonwon','선원',_seonwon,dict(eye='sharp',brow='thick',mouth='line',nose='big',my=-.7),dict(brow='thickstern',mouth='shout'),dict(eye='happy',brow='thick',mouth='smile'),ink_=ink('t',G=(98,92,94),g=(66,60,62),B=(74,68,70)),post=lambda B,b,m: beard(B,b,m,ink('t',G=(98,92,94),g=(66,60,62))))
def _gigwansa(mood): B=body('S_kt',dict(jaw=1.02,cheek=1.02,nose=1.05),dict(sh=1.0),'J_gaku',nk=4.0); B.m.add('head',ell(7.7,7.0,7.8,.95,.95,v0=-2).move(0,9.0,-.4),'J_gaku','cap0'); hats.fieldcap(B.m,'J_gaku',bill='G_bill',h=6.2,top=8.0,bl=5.0,puff=.3); nape(B); sideburn(B,l=60); shirt(B,'J_gry',4); scarf(B,'W_scarf',4); collar(B,'J_gaku'); folds(B,FOLD); B.line([(26,33),(42,36),(56,36.6),(72,35),(86,31)],2.6,'W_lea',4,'gog'); [B.poly([(x-7,y),(x-5,y-5),(x+4,y-5.4),(x+7,y-1),(x+5,y+4.6),(x-4,y+5)],'G_br',3,'gr%d'%x) for x,y in ((50,29),(70,28))]; [B.poly([(x-4.6,y),(x-3,y-3.2),(x+2.6,y-3.4),(x+4.6,y-.6),(x+3,y+2.8),(x-2.8,y+3)],'G_st',3,'gl%d'%x,shade=[([(x-3,y+2),(x+2,y-3)],6,1.6)]) for x,y in ((50,29),(70,28))]; return B
def soot(B,b,m): x,y=B.at(b,(-4.2,2.2,6.3)); return stamp(['..kkkk...','kkkkkkkk.','.kkkkkk..','...kk....'],x+1,y+1,ink('kt'))
ch('gigwansa','기관사',_gigwansa,dict(eye='old',brow='thick',mouth='line',nose='big'),dict(brow='thickstern',mouth='shout',my=-.3),dict(eye='happy',brow='thick',mouth='grin',my=-.3),ink_=ink('kt'),post=soot)
# --- 피란민 ---
def _dallae(mood): B=body('S_kf',dict(jaw=.86,cheek=1.02,nose=.78,chin=-.25),dict(sh=.84,drop=.8),'J_mint',nk=3.2); bunhair(B); jeogori(B,'J_mint','W_red'); WIN and muffler(B,WIN['f'],up=3); return B
ch('dallae','달래',_dallae,dict(eye='fem',brow='thin',mouth='lips',nose='small',by=7.2),dict(eye='femtense',brow='thinworry',mouth='lipstense'),dict(eye='happy',brow='thin',mouth='lipsmile'),dict(brow='thinworry',mouth='lipstense'),ink_=ink('kf',R=(214,104,96),M=(150,58,58)))
def _halmeoni(mood): B=body('S_kt',dict(jaw=.94,cheek=1.06,nose=.95,chin=-.1),dict(sh=.84,drop=1.4),'J_wht',nk=3.4); bunhair(B,'H_g','G_st'); jeogori(B,'J_wht',None,'S_kt'); B.line([(57,116),(50,122),(46,131)],5.0,'J_wht',5,'gr1',shade=[([(58.6,118),(52.6,124),(48.6,131)],4,1.8)]); B.line([(59,116),(63,123),(64,131)],4.6,'J_wht',4,'gr2'); WIN and muffler(B,WIN['f'],4,False,3); return B
ch('halmeoni','할머니',_halmeoni,dict(eye='old',brow='thinworry',mouth='line'),dict(eye='old',brow='thinworry',mouth='firm'),dict(eye='happy',brow='thinworry',mouth='smile'),dict(brow='thinworry'),ink_=ink('kt',B=(138,132,130),M=(130,64,50)),drop=6,face=[30,18,73,73],post=lambda B,b,m: wrinkle(B,b,ink('kt')))
def _suni(mood): B=body('S_kf',dict(jaw=.84,cheek=1.14,nose=.55,chin=-.75,long=-.25),dict(sh=.64,drop=1.6),'J_yel',nk=2.7); bowl(B); jeogori(B,'J_yel','W_red'); WIN and muffler(B,WIN['f'],4,up=6); return B
ch('suni','순이',_suni,dict(eye='big',brow='flat',mouth='line',nose='small',ey=3.7,by=6.4,my=.1),dict(eye='big',brow='worry',mouth='sad'),dict(eye='happy',brow='arch',mouth='grin'),ink_=ink('kf',s=(238,158,134)),ear=False,drop=13,face=[30,25,73,73],post=lambda B,b,m: stamp(['ppp.','pppp'],*(lambda q:(q[0],q[1]+2))(B.at(b,(-4.4,2.4,6.6))),ink('kf')))

# ================= 겨울 옷 =================
def wear(id,c='J_parka',f='F_cream',**k):
    """같은 얼굴에 겨울 옷만 갈아입힌 사람: <id>_w"""
    a=CAST[id]; w=Who(id+'_w',a.name,winter(a.make,c,f),a.moods,a.ink,a.ear,a.marks,a.post,**dict(a.k,**k)); w.moods=a.moods
for _i in ('hangyeol','maru','nuri','yeoul','bau','garam','sol','naru'): wear(_i)
for _i in ('ally_us','ally_fr','ally_gr','ally_nl','ally_th','ally_co','miller'): wear(_i,'J_usp','F_pile')
wear('ally_uk','J_uk','J_ukj')
wear('dallae','J_mint','W_scarf'); wear('suni','J_yel','W_red'); wear('halmeoni','J_wht','W_wool'); wear('boram','J_wht','W_red'); CAST['boram_w'].ear=False
