"""병사 목록. 부품(kit·hats·guns·cloth)과 자세(anims·moves)를 골라 조립한다."""
from make import *; import kit, hats, guns, cloth, anims, moves, style
from moves import *
from cloth import quilt
U={}
def unit(f): U[f.__name__]=f; return f
_c={}
def get(id):
    if id not in _c: _c[id]=U[id]()
    return _c[id]
def limbs(m,shirt,pants,legg,boot,skin='skin',cuff=None,tex=None,ltex=None,fat=1.):
    for s in (1,-1): kit.arm(m,s,shirt,skin,cuff,tex=tex,fat=fat); kit.leg(m,s,pants,legg,boot,tex=ltex,fat=fat)
# ---------- 표지 ----------
P=style.MK; COL=dict(P,Y=(244,200,72),K=(30,24,26),N=(34,56,110),r=(150,30,26),O=(238,134,44),G=(58,138,70),L=(150,196,232),C=(244,236,206),D=(28,32,60),g=(196,150,44))
STAR={'S':(-2,-13,['.R.','RRR','R.R']),'SE':(3,-13,['.R.','RRR','R.R']),'E':(7,-13,['R','R'])}
STARH={'S':(-2,-14,['.R.','RRR','R.R']),'SE':(3,-14,['.R.','RRR','R.R']),'E':(6,-13,['.R','RR','.R'])}
BADGE={'S':(-1,-12,['RR','RR']),'SE':(4,-12,['RR','RR']),'E':(8,-12,['R','R'])}
def flag(rows,rows3=None,y=-11):
    """철모 옆·앞의 작은 표지. rows: 4칸 너비 줄, rows3: 비스듬한 쪽 3칸 너비 줄"""
    r3=rows3 or [r[:3] for r in rows]; y=y-len(rows)+2
    return {'S':(-2,y,rows),'SE':(3,y,r3),'E':(-2,y,rows),'NE':(-7,y,r3),'N':(-2,y,rows)}
UI=['.WWWWWWW.','WWWWWWWWW'] 
_U=['.WWWWWWW.','WWNNWWWNW','WNWWNWWNW','WWNNWWWNW','WWWWWWWNW','WNNNNNWNW','.WWWWWWW.']
MED={k:(dx,-16,_U) for k,dx in (('S',-5),('SE',-1),('E',-4),('NE',-8),('N',-5))}      # '의'

# ================= 국군 =================
def rok(shirt='olive',pants='olive2',helmet=True,pack=True,legg='legg',boot='boot',hair='hair',mark=True,**k):
    m=Model(); kit.head(m,'skin',hair); kit.body(m,shirt,pants,'web',**k); limbs(m,shirt,pants,legg,boot)
    if pack: kit.pack(m)
    if helmet: kit.m1(m); 
    if helmet and mark: kit.hmark(m)
    return m
@unit
def rok_rifle(): m=rok(); kit.garand(m); kit.grenade(m); return Unit('rok_rifle',m)
@unit
def rok_officer():
    m=rok(pack=False,pouch=False,braces=False); guns.pistol(m); guns.holster(m); guns.mapcase(m,1); guns.binoculars(m); cloth.scarf(m,'cotton'); kit.grenade(m)
    return Unit('rok_officer',m,Pistol(),PISTOL,mark=flag(['YYYY','WWWW','BBBB']),mk=COL)
@unit
def rok_mg():
    m=rok(pack=False,pouch=False,braces=False); guns.m1919(m); guns.brassbelt(m,1); guns.brassbelt(m,-1); kit.grenade(m); return Unit('rok_mg',m,Heavy(),GUNNER)
@unit
def rok_medic():
    m=Model(); kit.head(m,'skin'); kit.body(m,pouch=False); limbs(m,'olive','olive2','legg','boot'); kit.m1(m); kit.hmark(m,('white',),w=5,h=4.4,at=2.6)
    for s in (1,-1): guns.satchel(m,'canvas',s,strap=s>0,w=2.8,h=5.4,d=6.2)
    for k in 'lr': guns.armband(m,k,'white',mark='blue')
    guns.carbine(m); m.add('item',cap((-1.6,0,0),(1.6,0,0),1.5),'white','item',cov=.4,w=1.4,sh=0); m.add('bagw',rbox(5.6,4.4,4.6,.3).move(0,2.2,0),'canvas','bagw'); m.add('bagw',rbox(5.9,1.6,4.9,.4).move(0,4.0,0),'canvas','bagw',flat=3); kit.grenade(m) if 0 else None
    C=Carbine(); H=Sling(None,False); H.muzzle=C.muzzle; w=lambda f:(lambda i,_:f(i,C))
    A=mk(FREE,aim=(w(anims.aim),1,1,1),fire=(w(anims.fire),3,14,0),reload=(w(anims.reload),5,6,0),crouchfire=(w(anims.crouchfire),3,14,0),heal=(md_heal,4,6,1),throw=None)
    return Unit('rok_medic',m,H,A,mark=MED,mk=COL)
# ================= 인민군 =================
def nk(shirt='nk',pants='nk2',cap='cap',legg='nk2',boot='black',belt='leather',roll=True,collar=True,buttons=None):
    m=Model(); kit.head(m,'skin'); cloth.tunic(m,shirt,pants,belt,collar,buttons); limbs(m,shirt,pants,legg,boot)
    if roll: guns.roll(m)
    if cap=='cap': hats.fieldcap(m,shirt)
    elif cap=='helm': hats.ssh40(m)
    return m
@unit
def nk_rifle(): m=nk(); guns.mosin(m); guns.stick(m); return Unit('nk_rifle',m,mark=STAR,mk=COL,shine=None)
@unit
def nk_smg(): m=nk(cap='helm',roll=False); guns.crossbelt(m,'leather'); guns.ppsh(m); guns.stick(m); return Unit('nk_smg',m,Smg(),SMG,mark=STARH,mk=COL,shine=(230,220,170))
# ================= 중공군 =================
def pva(c='pva',hat='winter',belt='leather',pants=None):
    m=Model(); kit.head(m,'skin'); q=quilt(3.1,3.0,.5); cloth.quilted(m,c,pants,belt); limbs(m,c,pants or c,pants or c,'black',tex=q,ltex=q,fat=1.08)
    if hat=='winter': hats.ushanka(m,c,'fur')
    return m
@unit
def pva_rifle(): m=pva(); guns.bandolier(m,'straw'); guns.mosin(m); guns.stick(m); return Unit('pva_rifle',m,mark=BADGE,mk=COL,shine=None)
@unit
def pva_grenadier():
    m=pva(); 
    m.add('chest',rbox(9.4,4.4,1.8,.3).move(0,-3.0,5.4),'straw','vest')
    for k in range(3): x=-3.0+3.0*k; m.add('chest',cap((x,-1.4,5.9),(x+.1,2.6,6.1),.7),'nkwood','stk%d'%k,w=1.5,cov=.4,flat=3); m.add('chest',box(.6,3.6,.5,x+1.5,-3.0,6.2),'straw','vest',flat=1,w=1.4,cov=.4)
    guns.stick(m); return Unit('pva_grenadier',m,Sling(carry_item,False),GREN,mark=BADGE,mk=COL,shine=None)
# ================= 얼굴 =================
def remap(base,ch):
    """얼굴 도트에 줄을 덧씌운다. ch: 방향 → {줄 번호: 글자줄}. '.' 은 원래 것을 둔다"""
    r={}
    for st,D in base.items():
        r[st]={}
        for k,(dx,rows) in D.items():
            R=list(rows)
            for n,t in ch.get(k,{}).items():
                while len(R)<=n: R.append('.'*len(rows[0]))
                R[n]=''.join(b if a=='.' else ('.' if a=='_' else a) for a,b in zip(t.ljust(len(R[n]),'.'),R[n]))
            r[st][k]=(dx,R)
    return r
F0=style.FACES; EYE=style.EYE
FW=remap(F0,{'S':{1:'__________'},'SE':{1:'________'},'E':{1:'_______'}})       # 여성: 눈썹 대신 속눈썹 한 줄
for st in ('norm','blow','aim'):
    FW[st]['S']=(-5,['..........','..........','.KK....KK.','.WK....WK.','.KK....KK.','bb......bb','....pp....']); FW[st]['SE']=(-1,['........','........','KK...KK.','WK...WK.','KK...KK.','b......b','...pp...']); FW[st]['E']=(0,['.......','.......','...KK..','...WK..','...KK..','.bb....','....pp.'])
FT=remap(F0,{'S':{5:'...mmmm...'},'SE':{5:'..mmm...'},'E':{5:'....mm.'}})                                  # 콧수염
FO=remap(F0,{'S':{1:'.HH....HH.',5:'..hhhhhh..',6:'..hhOOhh..',7:'...hhhh...',8:'....hh....'},'SE':{1:'HH...HH.',5:'.hhhhh..',6:'.hhOhh..',7:'..hhhh..',8:'...hh...'},'E':{1:'...HHH.',5:'...hhh.',6:'...hhh.',7:'....hh.',8:'....hh.'}})   # 흰 수염
FH={st:{k:(dx,[r.replace('b','.') if k!='S' else r for r in R]) for k,(dx,R) in D.items()} for st,D in F0.items()}      # 모자를 쓴 얼굴: 옆얼굴의 볼 홍조를 뺀다
EW=dict(EYE,l=(38,24,26),w=(250,246,236),p=(206,96,86)); EL=dict(EYE,K=(34,38,58),b=(250,170,142),B=(126,82,46),M=(180,92,72),m=(74,46,30)); ET=dict(EYE,b=(222,132,96),M=(132,66,44),B=(74,40,26)); EB=dict(EYE,b=(204,116,82),M=(116,54,38),B=(48,26,18)); ED=dict(EYE,K=(18,10,12),B=(40,22,16),M=(86,38,28),b=(156,88,60),r=(178,74,64)); EO=dict(EYE,H=(214,210,202),h=(240,237,228))
SKIN=dict(k=('skin','hair',EYE),l=('skinL','hairB',EL),t=('skinT','hair',ET),d=('skinD','hair',ED),m=('skinL','hair',EL),b=('skinB','hair',EB))

# ================= 국군 나머지 =================
@unit
def rok_bar(): m=rok(); guns.bar(m); kit.grenade(m); return Unit('rok_bar',m,Bar(),mk(melee=(butt,6,12,0),fire=(anims.fire,3,18,0),crouchfire=(anims.crouchfire,3,18,0)))
@unit
def rok_mortar():
    m=rok(pack=False); guns.mortar(m,c='gunm',r=1.75,l=17.0); guns.shell(m); plate(m); return Unit('rok_mortar',m,Mort(),mk(MORTAR,throw=None))
def plate(m): m.add('pack',rbox(8.0,8.0,1.8,.35).move(0,-1.4,-5.6),'gunm','pack',bias=.15); m.add('pack',lathe([(0,.5),(2.1,.5),(2.3,0)],16).rx(-90).move(0,-1.4,-6.6),'gunm','pack',flat=1,w=1.25)
@unit
def rok_at(): m=rok(pack=False); guns.bazooka(m); guns.rocket(m); guns.satchel(m,'web',1,mark=None); return Unit('rok_at',m,Tube(),mk(TUBE,throw=None))
@unit
def rok_engineer():
    m=rok(pack=False); guns.tools(m); guns.carbine(m); kit.grenade(m); m.parts=[(('shv' if b=='__' else b),g,i) for b,g,i in m.parts]; guns.shovel(m,'shv'); m.add('clod',ell(2.4,1.9,2.2,1,1,14,9),'soil','clod',w=1.3,sh=0)
    C=Carbine(); w=lambda f:(lambda i,_:f(i,C)); return Unit('rok_engineer',m,C,mk(melee=(shv_with(e_melee),6,12,0),dig=(shv_with(e_dig),4,7,1)))
def shv_with(f):
    S=Sling(None,False)
    return lambda i,_: f(i,S)
@unit
def rok_scout():
    m=Model(); kit.head(m,'skin'); kit.body(m,'olive','olive2','web'); limbs(m,'olive','olive2','legg','boot'); hats.fieldcap(m,'capk',h=5.2,top=7.4); hats.leaves(m,'leaf',6,5,1.6); guns.binoculars(m); guns.carbine(m,mag=True); kit.grenade(m); guns.satchel(m,'canteen',-1,strap=False,w=2.2,h=4.6,d=4.6)
    return Unit('rok_scout',m,Carbine(),SMG,mark=flag(['WWWW','BBBB'],y=-11),mk=COL,shine=None)
@unit
def rok_sniper():
    m=rok(); hats.leaves(m,'leaf',13,3); guns.scoped(m); kit.grenade(m); return Unit('rok_sniper',m,with_(Hold(),muzzle=V(0,.3,18.4),tip=18.6),mk(melee=(butt,6,12,0)),mark=style.MARK)
@unit
def rok_radio(): m=rok(pack=False); guns.radio(m); guns.carbine(m); kit.grenade(m); return Unit('rok_radio',m,Carbine(),mk(melee=(butt,6,12,0)))
@unit
def rok_marine():
    m=Model(); kit.head(m,'skin'); kit.body(m,'marine','marine2','web'); limbs(m,'marine','marine2','legy','boot'); kit.pack(m); ids=[m.swatch('camoB','helmet'),m.swatch('camoC','helmet')]; kit.m1(m,'camoA','rim',tex=cloth.camo(ids,2.5,4,(.40,.66))); kit.hmark(m); kit.garand(m); kit.grenade(m)
    return Unit('rok_marine',m,shine=None)
@unit
def student():
    m=Model(); kit.head(m,'skin'); cloth.tunic(m,'gaku','gaku2','leather',True,'brass',skirt=False,pocket=False); limbs(m,'gaku','gaku2','legg','canvas'); hats.fieldcap(m,'gaku',bill='black',band='white',h=5.4,top=8.0,puff=.6)
    m.add('chest',lathe([(4.7,5.0),(4.75,5.6),(4.3,5.7)],sz=.92),'white','collar',flat=3,w=1.3); guns.bandolier(m,'web'); kit.garand(m); kit.grenade(m)
    pts=[(5.4,3.0,-5.4),(2.6,1.2,-6.8),(-1.4,-1.8,-7.2),(-5.0,-4.8,-5.8)]
    for a,b in zip(pts,pts[1:]): m.add('pack',cap(a,b,2.2,2.2,12,3),'cotton','bundle')
    return Unit('student',m,mark={'S':(-2,-13,['.YY.','.YY.']),'SE':(3,-13,['YY','YY']),'E':(7,-13,['Y','Y'])},mk=COL,shine=None)
@unit
def police():
    m=Model(); kit.head(m,'skin'); cloth.tunic(m,'police','police2','leather',True,'brass',skirt=True,pocket=True); limbs(m,'police','police2','legg','boot'); hats.visor(m,'police','police2','black',h=5.6); guns.crossbelt(m,'leather'); guns.carbine(m); kit.grenade(m); guns.holster(m)
    return Unit('police',m,Carbine(),mk(melee=(butt,6,12,0)),mark={'S':(-2,-13,['.YY.','YWWY']),'SE':(3,-13,['YY.','WWY']),'E':(7,-13,['Y','Y'])},mk=COL,shine=None)
@unit
def porter():
    m=Model(); kit.head(m,'skin',None); hats.crop(m); hats.towel(m); cloth.hanbok(m,'cotton','cotton2','cotton2','cotton','vest'); limbs(m,'cotton','cotton','cotton','straw'); guns.jige(m); m.add('stf',rod((0,0,-11.5),(0,0,8.5),.72,8),'jige','staff',cov=.34,w=1.4,thin=True,sh=0)
    def carry(p): h=p.hand['r']; p.extra['stf']=(frame((.10,.98,.10)),h)
    return Unit('porter',m,Sling(carry,False),mk(CIV_FULL,throw=None),mark=None,shine=None)
CIV_FULL={k:v for k,v in FREE.items() if k not in ('aim','fire','reload','crouchfire','throw')}
@unit
def nurse():
    m=Model(); kit.head(m,'skin',None); hats.bob(m); kit.body(m,'olive','olive2','web',pouch=False,braces=False); limbs(m,'olive','olive2','olive2','boot'); hats.fieldcap(m,'olive',h=4.8,top=7.2,bl=3.6); guns.satchel(m,'canvas',-1,w=3.0,h=6.0,d=7.0)
    for k in 'lr': guns.armband(m,k,'white',mark='blue')
    m.add('item',cap((-1.6,0,0),(1.6,0,0),1.5),'white','item',cov=.4,w=1.4,sh=0); m.add('bagw',rbox(5.6,4.4,4.6,.3).move(0,2.2,0),'canvas','bagw'); m.add('bagw',rbox(5.9,1.6,4.9,.4).move(0,4.0,0),'canvas','bagw',flat=3)
    return Unit('nurse',m,Sling(None,False),mk(CIV_FULL,heal=(md_heal,4,6,1),melee=None),faces=FW,eye=EW,mark={k:(dx,-15,_U) for k,dx in (('S',-5),('SE',-1),('E',-3))},mk=COL,shine=None)
# ================= 국군 겨울 =================
def rokw(helmet=True,web=True):
    m=Model(); kit.head(m,'skin'); cloth.coat(m,'parka',1.4,.9,'web',pants='olive2',fat=1.06); limbs(m,'parka','olive2','olive2','boot','mitt','pfur',fat=1.1); hats.hood(m,'parka','pfur')
    if helmet: kit.m1(m); kit.hmark(m)
    return m
@unit
def rokw_rifle(): m=rokw(); guns.bandolier(m,'web'); kit.garand(m); kit.grenade(m); return Unit('rokw_rifle',m)
@unit
def rokw_mg(): m=rokw(); guns.m1919(m); guns.brassbelt(m,1); guns.brassbelt(m,-1); kit.grenade(m); return Unit('rokw_mg',m,Heavy(),GUNNER)
@unit
def rokw_medic():
    m=rokw(); medic_kit(m); C=Carbine(); H=Sling(None,False); H.muzzle=C.muzzle; return Unit('rokw_medic',m,H,medic_anims(C),mark=MED,mk=COL)
def medic_kit(m,r=3.5,bag='canvas'):
    for s in (1,-1): guns.satchel(m,bag,s,strap=s>0,w=2.8,h=5.4,d=6.2)
    for k in 'lr': guns.armband(m,k,'white',mark='blue',r=r)
    guns.carbine(m); m.add('item',cap((-1.6,0,0),(1.6,0,0),1.5),'white','item',cov=.4,w=1.4,sh=0); m.add('bagw',rbox(5.6,4.4,4.6,.3).move(0,2.2,0),'canvas','bagw'); m.add('bagw',rbox(5.9,1.6,4.9,.4).move(0,4.0,0),'canvas','bagw',flat=3)
def medic_anims(C): w=lambda f:(lambda i,_:f(i,C)); return mk(FREE,aim=(w(anims.aim),1,1,1),fire=(w(anims.fire),3,14,0),reload=(w(anims.reload),5,6,0),crouchfire=(w(anims.crouchfire),3,14,0),heal=(md_heal,4,6,1),throw=None)
@unit
def rokw_officer():
    m=rokw(False); hats.ushanka(m,'capk','pfur2',flaps=False,up=True); guns.pistol(m); guns.holster(m); guns.mapcase(m,1); guns.binoculars(m,y=-2.4,z=5.4); kit.grenade(m); return Unit('rokw_officer',m,Pistol(),PISTOL,mark={'S':(-2,-13,['YYYY','YYYY']),'SE':(3,-13,['YYY','YYY']),'E':(7,-13,['Y','Y'])},mk=COL,shine=None)
def wcoat(m,c,fur,belt='web',pants='olive2',legg='olive2',glove='mitt',up=False):
    cloth.coat(m,c,1.4,.9,belt,pants=pants,fat=1.06); limbs(m,c,pants,legg,'boot',glove,fur,fat=1.1); hats.hood(m,c,fur,up)
@unit
def rokw_bar(): m=rokw(); guns.bar(m); kit.grenade(m); return Unit('rokw_bar',m,Bar(),mk(melee=(butt,6,12,0),fire=(anims.fire,3,18,0),crouchfire=(anims.crouchfire,3,18,0)))
@unit
def rokw_mortar():
    m=rokw(); guns.mortar(m,c='gunm',r=1.75,l=17.0); guns.shell(m); plate(m); return Unit('rokw_mortar',m,Mort(),mk(MORTAR,throw=None))
@unit
def rokw_at(): m=rokw(); guns.bazooka(m); guns.rocket(m); guns.satchel(m,'web',1,mark=None); return Unit('rokw_at',m,Tube(),mk(TUBE,throw=None))
@unit
def rokw_engineer():
    m=rokw(); guns.tools(m); guns.carbine(m); kit.grenade(m); m.parts=[(('shv' if b=='__' else b),g,i) for b,g,i in m.parts]; guns.shovel(m,'shv'); m.add('clod',ell(2.4,1.9,2.2,1,1,14,9),'soil','clod',w=1.3,sh=0)
    C=Carbine(); return Unit('rokw_engineer',m,C,mk(melee=(shv_with(e_melee),6,12,0),dig=(shv_with(e_dig),4,7,1)))
@unit
def rokw_scout():
    """수색병: 털 달린 모자를 쓰고 쌍안경을 멨다"""
    m=Model(); kit.head(m,'skin'); wcoat(m,'parka','pfur',up=True); m.add('head',ell(8.95,8.6,8.65,.85,.9,u0=175,u1=185,v0=-60).move(0,7.4,-.4),'parka','hood',flat=1,cov=.4,w=1.3); m.add('head',lathe([(8.3,1.6),(8.75,1.0),(8.3,.4)],sz=.97,u0=62,u1=298).move(0,1.4,-.4),'parka','hood',flat=1,cov=.4,w=1.25); guns.binoculars(m,y=-2.4,z=5.4); guns.carbine(m,mag=True); kit.grenade(m); guns.satchel(m,'canteen',-1,strap=False,w=2.2,h=4.6,d=4.6)
    return Unit('rokw_scout',m,Carbine(),SMG,mark=flag(['WWWW','BBBB'],y=-13),mk=COL,faces=FH,shine=None)
@unit
def rokw_sniper():
    """저격병: 눈밭 위장복(흰 덧옷과 흰 철모 덮개)"""
    m=Model(); kit.head(m,'skin'); cloth.coat(m,'snow',2.0,1.0,'web',pants='snow',fat=1.06); limbs(m,'snow','snow','snow','boot','mitt','snow',fat=1.1); hats.hood(m,'snow','snow'); kit.m1(m,'snowh','snowr'); kit.hmark(m); guns.scoped(m); kit.grenade(m)
    return Unit('rokw_sniper',m,with_(Hold(),muzzle=V(0,.3,18.4),tip=18.6),mk(melee=(butt,6,12,0)),mark=style.MARK,shine=None)
@unit
def rokw_radio(): m=rokw(); guns.radio(m); guns.carbine(m); kit.grenade(m); return Unit('rokw_radio',m,Carbine(),mk(melee=(butt,6,12,0)))
# ================= 해군 =================
@unit
def rok_sailor():
    """수병: 남색 작업복, 회청색 철모, 누빈 구명조끼"""
    m=Model(); kit.head(m,'skin'); cloth.tunic(m,'navy','navy2','web',True,None,skirt=False,pocket=False); limbs(m,'navy','navy2','navy2','black'); kapok(m); kit.m1(m,'navyh','navyr'); kit.hmark(m); kit.garand(m); kit.grenade(m)
    return Unit('rok_sailor',m,mark=flag(['WWWW','WWWW','NNNN']),mk=dict(COL,N=(28,44,92)),shine=(230,241,250))
def kapok(m,c='kapok'):
    q=cloth.rows(3.0,.35); m.add('chest',ell(6.9,6.0,5.5,.62,.8).move(0,-1.4,0),c,'vest',tex=q); m.add('hips',lathe([(5.6,6.0),(6.6,4.8),(6.8,3.4),(6.3,2.6)],sz=.86),c,'vest')
    m.add('chest',box(.9,8.0,.5,0,-1.4,5.7),c,'vest',flat=0,w=1.3,cov=.42)
    for y in (1.0,-3.4): m.add('chest',box(2.4,.8,.6,0,y,6.0),'white','tie',flat=2,w=1.5,cov=.4)
# ================= 참전국 =================
def ally(shirt='us',pants='us2',who='l',helm=('ushelm','usrim'),web='web',legg='legg',pack=True,**k):
    sk,hr,ey=SKIN[who]; m=Model(); kit.head(m,sk,hr); kit.body(m,shirt,pants,web,**k); limbs(m,shirt,pants,legg,'boot',sk)
    if pack: kit.pack(m,web)
    if helm: kit.m1(m,*helm)
    m.eye=ey; return m
_S=['..W..','WWWWW','.WWW.','W...W']
WS={k:(dx,-14,_S) for k,dx in (('S',-3),('SE',1),('E',-3),('NE',-7),('N',-3))}      # 흰 별
@unit
def us_rifle(): m=ally(); kit.garand(m); kit.grenade(m); return Unit('us_rifle',m,mark=WS,mk=COL,eye=EL)
@unit
def us_mg(): m=ally(pack=False,pouch=False,braces=False); guns.m1919(m); guns.brassbelt(m,1); guns.brassbelt(m,-1); kit.grenade(m); return Unit('us_mg',m,Heavy(),GUNNER,mark=WS,mk=COL,eye=EL)
@unit
def us_officer(): m=ally('usjk',pack=False,pouch=False,braces=False); guns.pistol(m); guns.holster(m); guns.mapcase(m,1); guns.binoculars(m); kit.grenade(m); cloth.lapel(m,'usjk'); return Unit('us_officer',m,Pistol(),PISTOL,mark=flag(['.WW.','.WW.','.WW.'],['.WW','.WW','.WW']),mk=COL,eye=EL)
@unit
def eth_rifle(): m=ally(who='d'); kit.garand(m); kit.grenade(m); return Unit('eth_rifle',m,mark=flag(['GGGG','YYYY','RRRR']),mk=COL,eye=ED)
@unit
def turk_rifle():
    m=Model(); kit.head(m,'skinL','hair'); cloth.coat(m,'tcoat',7.4,1.7,'leather',pants='us2'); limbs(m,'tcoat','us2','legg','boot','skinL'); cloth.lapel(m,'tcoat'); guns.crossbelt(m,'leather'); kit.m1(m,'ushelm','usrim'); kit.garand(m); kit.grenade(m); return Unit('turk_rifle',m,mark=flag(['RRRR','RWWR','RRRR'],['RRR','WWR','RRR']),mk=COL,eye=EL,faces=FT)
def cw(shirt='uk',pants='uk2',hat='brodie',who='l',legg='ukweb'):
    m=ally(shirt,pants,who,None,'ukweb',legg); 
    if hat=='brodie': hats.brodie(m,'ukhelm','ukrim')
    elif hat=='turtle': hats.turtle(m,'ukhelm','ukrim')
    guns.enfield(m); kit.grenade(m); return m
EN=lambda: with_(Hold(),grip=dict(r=V(0,-.8,-.4),l=V(0,-.7,7.6)),muzzle=V(0,.3,15.8),tip=21.0)
@unit
def uk_rifle(): m=cw(); return Unit('uk_rifle',m,EN(),mark={'S':(-2,-14,['RWWB','RWWB']),'SE':(2,-14,['RWB','RWB']),'E':(-2,-14,['RWWB','RWWB']),'NE':(-6,-14,['RWB','RWB']),'N':(-2,-14,['RWWB','RWWB'])},mk=COL,eye=EL,shine=(226,232,190))
@unit
def fr_rifle(): m=ally('usjk',helm=None,legg='legy'); hats.beret(m,'bfr',1); kit.garand(m); kit.grenade(m); return Unit('fr_rifle',m,mark={'S':(1,-12,['BWR','BWR']),'SE':(5,-12,['BWR','BWR']),'E':(6,-12,['WR','WR'])},mk=dict(COL,B=(70,120,214)),eye=EL,shine=None)
@unit
def gr_rifle(): m=ally('usjk',who='m'); kit.garand(m); kit.grenade(m); return Unit('gr_rifle',m,mark=flag(['BBBB','WWWW','BBBB']),mk=COL,eye=EL)
@unit
def nl_rifle(): m=ally(); cloth.scarf(m,'orange',1.2); kit.garand(m); kit.grenade(m); return Unit('nl_rifle',m,mark=flag(['OOOO','OOOO','WWWW']),mk=COL,eye=EL)
@unit
def be_rifle(): m=cw('uk','uk2',None); hats.beret(m,'bbe',1); return Unit('be_rifle',m,EN(),mark={'S':(1,-12,['DYR','DYR']),'SE':(5,-12,['DYR','DYR']),'E':(6,-12,['YR','YR'])},mk=COL,eye=EL,shine=None)
@unit
def th_rifle(): m=ally(who='t'); kit.garand(m); kit.grenade(m); return Unit('th_rifle',m,mark=flag(['RRRR','WWWW','BBBB','WWWW']),mk=dict(COL,B=(48,74,158)),eye=ET)
@unit
def ph_rifle(): m=ally('usjk',who='t'); kit.garand(m); kit.grenade(m); return Unit('ph_rifle',m,mark=flag(['YBBB','YRRR'],['YBB','YRR']),mk=COL,eye=ET)
@unit
def co_rifle(): m=ally(who='t'); kit.garand(m); kit.grenade(m); return Unit('co_rifle',m,mark=flag(['YYYY','YYYY','BBBB','RRRR']),mk=COL,eye=ET)
@unit
def au_rifle(): m=cw('jungle','jungle',None); hats.slouch(m,'feltau','band',1); return Unit('au_rifle',m,EN(),mark=None,mk=COL,eye=EL,shine=None)
@unit
def ca_rifle(): m=cw('uk','uk2','turtle'); return Unit('ca_rifle',m,EN(),mark=flag(['RWWR','RWWR'],['RWR','RWR'],y=-12),mk=COL,eye=EL,shine=(226,232,190))
@unit
def nz_rifle(): m=cw('uk','uk2',None); hats.lemon(m,'feltnz','red'); return Unit('nz_rifle',m,EN(),mark=None,mk=COL,eye=EL,shine=None)
# ================= 참전국 겨울 =================
def allyw(who='l',helm=('ushelm','usrim'),up=False,fur='pfur2'):
    sk,hr,ey=SKIN[who]; m=Model(); kit.head(m,sk,hr); wcoat(m,'usp',fur,'web','us2','us2',up=up)
    if helm: kit.m1(m,*helm)
    m.eye=ey; return m
def riflew(id,rows,who='l',r3=None,mkc=COL,**k):
    m=allyw(who,**k); kit.garand(m); kit.grenade(m); return Unit(id,m,mark=flag(rows,r3) if isinstance(rows,list) else rows,mk=mkc,eye=m.eye)
@unit
def usw_rifle(): return riflew('usw_rifle',WS)
@unit
def usw_mg(): m=allyw(); guns.m1919(m); guns.brassbelt(m,1); guns.brassbelt(m,-1); kit.grenade(m); return Unit('usw_mg',m,Heavy(),GUNNER,mark=WS,mk=COL,eye=EL)
@unit
def usw_officer():
    m=allyw(helm=None); hats.ushanka(m,'usp','pfur2',flaps=False,up=True); guns.pistol(m); guns.holster(m); guns.mapcase(m,1); guns.binoculars(m,y=-2.4,z=5.4); kit.grenade(m); return Unit('usw_officer',m,Pistol(),PISTOL,mark={'S':(-1,-13,['WW','WW','WW']),'SE':(4,-13,['WW','WW','WW']),'E':(7,-13,['W','W','W'])},mk=COL,eye=EL,shine=None)
@unit
def ukw_rifle():
    """영국군 겨울: 전투복 위에 가죽 조끼, 털목도리"""
    m=cw(); m.add('chest',ell(6.9,6.1,5.2,.7,.82,u0=20,u1=340).move(0,-1.5,0),'jerkin','vest'); m.add('hips',lathe([(5.4,5.6),(6.4,4.4),(6.8,1.8),(6.5,.6)],sz=.86,u0=14,u1=346),'jerkin','vest'); cloth.scarf(m,'wool',1.35)
    return Unit('ukw_rifle',m,EN(),mark={'S':(-2,-14,['RWWB','RWWB']),'SE':(2,-14,['RWB','RWB']),'E':(-2,-14,['RWWB','RWWB']),'NE':(-6,-14,['RWB','RWB']),'N':(-2,-14,['RWWB','RWWB'])},mk=COL,eye=EL,shine=(226,232,190))
@unit
def frw_rifle(): m=allyw(helm=None); hats.beret(m,'bfr',1); kit.garand(m); kit.grenade(m); return Unit('frw_rifle',m,mark={'S':(1,-12,['BWR','BWR']),'SE':(5,-12,['BWR','BWR']),'E':(6,-12,['WR','WR'])},mk=dict(COL,B=(70,120,214)),eye=EL,shine=None)
@unit
def grw_rifle(): return riflew('grw_rifle',['BBBB','WWWW','BBBB'],'m')
@unit
def nlw_rifle(): m=allyw(); cloth.scarf(m,'orange',1.3); kit.garand(m); kit.grenade(m); return Unit('nlw_rifle',m,mark=flag(['OOOO','OOOO','WWWW']),mk=COL,eye=EL)
@unit
def thw_rifle(): return riflew('thw_rifle',['RRRR','WWWW','BBBB','WWWW'],'t',mkc=dict(COL,B=(48,74,158)))
@unit
def cow_rifle(): return riflew('cow_rifle',['YYYY','YYYY','BBBB','RRRR'],'t')
@unit
def turks_rifle():
    """튀르키예군 여름: 작업복과 철모"""
    m=ally('us','us2'); kit.garand(m); kit.grenade(m); return Unit('turks_rifle',m,mark=flag(['RRRR','RWWR','RRRR'],['RRR','WWR','RRR']),mk=COL,eye=EL,faces=FT)
# ================= 인민군 나머지 =================
@unit
def nk_mg(): m=nk(cap='helm',roll=False); guns.maxim(m); return Unit('nk_mg',m,with_(Hold(),dmuzzle=V(0,7.0,16.8)),mk(CART,throw=None),mark=STARH,mk=COL,shine=(239,224,176))
@unit
def nk_mortar(): m=nk(roll=False); guns.crossbelt(m); guns.mortar(m,l=17.5,r=1.75,c='nkgun'); guns.shell(m); return Unit('nk_mortar',m,with_(Mort(),muzzle=V(0,0,11.6),dmuzzle=V(0,17,10.4)),mk(MORTAR,throw=None),mark=STAR,mk=COL,shine=None)
class Long(Tube):
    grip=dict(r=V(0,-1.8,-.2),l=V(0,-1.3,8.0)); muzzle=V(0,.4,28.6); tip=28.6; recoil=2.4; kick=5
    def idle(s,i): return [((-7.6,6.0,1.4),(.06,.10,1)),((-7.6,6.0,1.4),(.04,.12,1)),((-7.6,5.8,.4),(.0,.16,1)),((-7.6,6.0,.4),(.0,.22,1)),((-7.8,6.0,.4),(-.10,.34,1))][i]
    def aim(s,i): return [((-2.4,-.6,4.8),(.20,-.10,1)),((-2.4,-.8,4.8),(.06,-.05,1)),((-2.6,-.8,4.6),(0,-.05,1)),((-3.0,-.4,4.6),(-.10,-.02,1)),((-8.0,-.2,3.4),(-.22,.24,.95))][i]
def lg(f):
    def g(i,H):
        F=f(i,H)
        for p in F: p.off=V(0,0,-7.5)
        return F
    return g
ATR=mk(aim=(lg(anims.crouch),1,1,1),fire=(lg(anims.crouchfire),3,12,0),crouch=(lg(anims.crouch),1,1,1),crouchfire=(lg(anims.crouchfire),3,12,0),reload=(anims.reload,5,6,0),melee=(butt,6,12,0))
@unit
def nk_at(): m=nk(cap='helm',roll=True); guns.atrifle(m); guns.stick(m); return Unit('nk_at',m,Long(),ATR,mark=STARH,mk=COL,shine=(239,224,176))
@unit
def nk_officer():
    m=Model(); kit.head(m,'skin'); cloth.tunic(m,'nkoff','nk2','leather',True,'brass'); limbs(m,'nkoff','nk2','black','black'); hats.visor(m,'nkoff','red','black'); guns.crossbelt(m); guns.pistol(m); guns.holster(m); guns.mapcase(m,1); guns.binoculars(m); guns.stick(m)
    for s in (-1,1): m.add('chest',rbox(4.2,.9,2.6,.4).move(s*5.6,5.0,0),'brass','ep%d'%s,flat=2,w=1.3)
    return Unit('nk_officer',m,Pistol(),PISTOL,mark={'S':(-2,-14,['.R.','RRR','R.R']),'SE':(3,-14,['.R.','RRR','R.R']),'E':(8,-14,['R','R','R'])},mk=dict(COL,R=(214,44,36)),shine=None)
@unit
def nk_crew():
    m=Model(); kit.head(m,'skin'); cloth.tunic(m,'tank','tank','leather',True,skirt=False,pocket=True); limbs(m,'tank','tank','tank','black'); hats.tanker(m); guns.holster(m); guns.ppsh(m); guns.stick(m); return Unit('nk_crew',m,Smg(),SMG,mark=None,mk=COL,shine=None)
# ================= 중공군 나머지 =================
@unit
def pva_smg(): m=pva(); guns.crossbelt(m,'straw'); guns.ppsh(m,drum=False); guns.stick(m); return Unit('pva_smg',m,Smg(),SMG,mark=BADGE,mk=COL,shine=None)
@unit
def pva_mg(): m=pva(); guns.zb26(m); guns.bandolier(m,'straw',-1); guns.stick(m); return Unit('pva_mg',m,Bar(),mk(melee=(butt,6,12,0),fire=(anims.fire,3,18,0),crouchfire=(anims.crouchfire,3,18,0)),mark=BADGE,mk=COL,shine=None)
@unit
def pva_mortar(): m=pva(); guns.mortar(m,c='nkgun'); guns.shell(m); return Unit('pva_mortar',m,Mort(),mk(MORTAR,throw=None),mark=BADGE,mk=COL,shine=None)
@unit
def pva_bugler():
    m=pva(); guns.bugle(m); guns.mosin(m); guns.stick(m); H=Sling(bug_low,True); G=Hold(); w=lambda f:(lambda i,_:f(i,G)); return Unit('pva_bugler',m,H,mk(FREE,aim=(w(anims.aim),1,1,1),fire=(w(anims.fire),3,14,0),reload=(w(anims.reload),5,6,0),crouchfire=(w(anims.crouchfire),3,14,0),melee=(w(anims.melee),6,12,0),blow=(b_blow,4,6,1)),mark=BADGE,mk=COL,shine=None)
@unit
def pva_officer():
    m=Model(); kit.head(m,'skin'); q=quilt(3.1,3.0,.5); cloth.coat(m,'pva',7.6,1.7,'leather',tex=quilt(3.1),pants='pva',fat=1.08); limbs(m,'pva','pva','pva','black',tex=q,fat=1.08); m.add('chest',lathe([(4.6,3.6),(5.4,4.8),(5.2,6.0),(4.4,6.2)],sz=.96),'fur','collar',w=1.1); hats.ushanka(m,'pva','fur',flaps=False,up=True); guns.crossbelt(m); guns.pistol(m); guns.holster(m,-1,'wood'); guns.mapcase(m,1); guns.binoculars(m,y=-2.6,z=5.6); guns.stick(m); return Unit('pva_officer',m,Pistol(),PISTOL,mark=BADGE,mk=COL,shine=None)
def pvas():
    m=Model(); kit.head(m,'skin'); cloth.tunic(m,'pvas','pvas2','leather',True); limbs(m,'pvas','pvas2','pvas2','black'); hats.fieldcap(m,'pvas',h=5.4,top=7.9,puff=.5,bl=4.2); return m
@unit
def pvas_rifle(): m=pvas(); guns.bandolier(m,'straw'); guns.mosin(m); guns.stick(m); return Unit('pvas_rifle',m,mark=BADGE,mk=COL,shine=None)
@unit
def pvas_smg(): m=pvas(); guns.roll(m,'straw',1.4); guns.ppsh(m); guns.stick(m); return Unit('pvas_smg',m,Smg(),SMG,mark=BADGE,mk=COL,shine=None)
@unit
def pvas_mg(): m=pvas(); guns.dp28(m); guns.bandolier(m,'straw',-1); guns.stick(m); return Unit('pvas_mg',m,Bar(),mk(melee=(butt,6,12,0),fire=(anims.fire,3,18,0),crouchfire=(anims.crouchfire,3,18,0)),mark=BADGE,mk=COL,shine=None)
# ================= 민간인 =================
@unit
def civ_man():
    m=Model(); kit.head(m,'skin',None); hats.crop(m); hats.towel(m); cloth.hanbok(m,'cotton','cotton2','cotton2','cotton','vest'); limbs(m,'cotton','cotton','cotton','black'); m.add('pack',ell(5.2,4.8,3.8,.9,.9).move(0,-1.0,-7.2),'indigo','bundle'); m.add('pack',ell(1.6,1.6,1.4).move(0,4.0,-7.6),'indigo','knot'); guns.crossbelt(m,'indigo')
    return Unit('civ_man',m,Sling(None,False),CIV,mark=None,shine=None)
@unit
def civ_woman():
    m=Model(); kit.head(m,'skin',None); hats.bun(m); cloth.hanbok(m,'cotton','rose','ribbon','indigo'); limbs(m,'cotton','indigo','cotton','cotton'); cloth.chima(m,'indigo'); m.add('head',ell(6.4,4.0,5.8,.85,.9).move(0,16.2,-.4),'bundle','load'); m.add('head',ell(1.7,1.6,1.7).move(0,20.2,-.2),'bundle','knot')
    return Unit('civ_woman',m,Sling(None,False),CIV,mark=None,shine=None,faces=FW,eye=EW)
@unit
def civ_elder():
    m=Model(); kit.head(m,'skin','hairG'); hats.gat(m); cloth.coat(m,'cotton',10.6,2.2,None,pants='cotton'); m.add('chest',band([(3.4,4.8,1.0),(2.6,3.6,3.9),(.4,.6,5.2),(-1.4,-1.8,5.2)],1.5,.5,[(0,1,.4),(0,.6,1),(0,0,1),(0,0,1)]),'cotton2','git',w=1.3); m.add('chest',box(1.4,7.6,.6,-1.6,-5.4,5.6),'cotton2','tie',w=1.35); limbs(m,'cotton','cotton','cotton','black')
    m.add('stf',rod((0,0,-12.0),(0,0,4.6),.7,8),'jige','staff',cov=.34,w=1.4,thin=True,sh=0)
    def carry(p): h=p.hand['r']; p.extra['stf']=(frame((.04,1.,.06)),h)
    return Unit('civ_elder',m,Sling(carry,False),CIV,mark=None,shine=None,faces=FO,eye=EO)
@unit
def civ_child():
    """아이는 늘 어른과 함께: 아이를 업은 어머니"""
    m=Model(); kit.head(m,'skin',None); hats.bun(m); m.add('head',lathe([(0,7.6),(5.6,7.0),(7.4,5.0),(8.0,2.4),(8.0,1.4)],sz=1.02).move(0,8.4,-.2),'cotton','towel'); m.add('head',ell(2.6,1.5,1.6).rz(-20).move(2.4,9.6,-8.0),'cotton','towel2')
    cloth.hanbok(m,'rose','cotton','ribbon','jade'); limbs(m,'rose','jade','cotton','cotton'); cloth.chima(m,'jade')
    m.add('pack',ell(5.4,5.6,4.0,.85,.9).move(0,-1.6,-6.6),'bundle','podaegi'); m.add('chest',lathe([(6.5,-1.2),(6.9,-2.0),(6.9,-4.4),(6.5,-5.2)],sz=.86),'bundle','podaegi',w=1.15)
    m.add('pack',ell(4.8,4.7,4.5,.9,.9).move(5.4,5.2,-7.4),'skin','kid',sh=0,bias=.15); m.add('pack',ell(5.2,4.6,5.0,.9,.9,v0=4).move(5.4,5.6,-7.5),'kidhat','kid'); m.add('pack',ell(5.2,4.8,5.0,.9,.9,u0=96,u1=264,v0=-50).move(5.4,5.6,-7.5),'kidhat','kid'); m.add('pack',ell(1.7,1.6,1.7).move(5.4,10.4,-7.5),'cotton','pom')
    return Unit('civ_child',m,Sling(None,False),CIV,mark=None,shine=None,faces=FW,eye=EW)
# ================= 겨울 피란길, 겨울 지게꾼과 간호장교 =================
@unit
def civw_man():
    m=Model(); kit.head(m,'skin',None); hats.crop(m); hats.earcap(m,'vest'); cloth.hanbok(m,'padw','cotton2','cotton2','padg','jerkin'); limbs(m,'padw','padg','cotton','black',tex=quilt(3.0),fat=1.08); cloth.pad(m,'padw'); cloth.pad(m,'padg')
    m.add('pack',ell(5.8,5.6,4.2,.9,.9).move(0,-.4,-7.4),'padr','bundle'); m.add('pack',ell(1.7,1.7,1.5).move(0,5.4,-7.6),'padr','knot'); guns.crossbelt(m,'padr'); cloth.muffler(m,'mufb')
    return Unit('civw_man',m,Sling(None,False),CIV,mark=None,shine=None,faces=FH)
@unit
def civw_woman():
    m=Model(); kit.head(m,'skin',None); hats.part(m); hats.shawl(m,'shawl'); cloth.hanbok(m,'padr','cotton','ribbon','indigo'); limbs(m,'padr','indigo','cotton','cotton',tex=quilt(3.0),fat=1.06); cloth.pad(m,'padr'); cloth.chima(m,'indigo')
    m.add('head',ell(6.6,4.2,6.0,.85,.9).move(0,17.4,-.4),'jade','load'); m.add('head',ell(1.8,1.7,1.8).move(0,21.6,-.2),'jade','knot')
    return Unit('civw_woman',m,Sling(None,False),CIV,mark=None,shine=None,faces=FW,eye=EW)
@unit
def civw_elder():
    m=Model(); kit.head(m,'skin','hairG'); hats.nambawi(m,'jerkin'); hats.gat(m); cloth.coat(m,'cotton',10.6,2.2,None,pants='cotton'); m.add('chest',ell(6.9,6.0,5.3,.7,.82,u0=20,u1=340).move(0,-1.6,0),'jerkin','vest'); m.add('hips',lathe([(5.3,5.4),(6.3,4.2),(6.7,2.0),(6.3,1.2)],sz=.85,u0=16,u1=344),'jerkin','vest')
    m.add('hips',lathe([(6.4,2.0),(7.0,1.4),(6.6,.8)],sz=.86),'pfur2','vfur'); cloth.muffler(m,'padg',1.8,0); limbs(m,'cotton','cotton','cotton','black',fat=1.04)
    m.add('stf',rod((0,0,-12.0),(0,0,4.6),.7,8),'jige','staff',cov=.34,w=1.4,thin=True,sh=0)
    def carry(p): h=p.hand['r']; p.extra['stf']=(frame((.04,1.,.06)),h)
    return Unit('civw_elder',m,Sling(carry,False),CIV,mark=None,shine=None,faces=FO,eye=EO)
@unit
def civw_child():
    """아이는 늘 어른과 함께: 누비 포대기로 아이를 업고 숄을 둘렀다"""
    m=Model(); kit.head(m,'skin',None); hats.part(m); hats.shawl(m,'cotton','cotton2'); cloth.hanbok(m,'jade','cotton','ribbon','padg'); limbs(m,'jade','padg','cotton','cotton',tex=quilt(3.0),fat=1.06); cloth.pad(m,'jade'); cloth.chima(m,'padr')
    m.add('pack',ell(5.8,6.0,4.4,.85,.9).move(0,-1.6,-6.8),'mufr','podaegi',tex=quilt(3.2)); m.add('chest',lathe([(6.9,-1.2),(7.3,-2.0),(7.3,-4.6),(6.9,-5.4)],sz=.86),'mufr','podaegi',w=1.15)
    m.add('pack',ell(4.8,4.7,4.5,.9,.9).move(5.4,5.2,-7.4),'skin','kid',sh=0,bias=.15); m.add('pack',ell(5.4,4.8,5.2,.9,.9,v0=2).move(5.4,5.6,-7.5),'kidhat','kid'); m.add('pack',ell(5.4,5.2,5.2,.9,.9,u0=80,u1=280,v0=-60).move(5.4,5.6,-7.5),'kidhat','kid'); m.add('pack',ell(1.7,1.6,1.7).move(5.4,10.6,-7.5),'cotton','pom')
    for a in range(0,360,40): m.add('pack',ell(1.5,1.2,1.5).move(5.4+3.6*sin(radians(a)),1.6,-7.4+3.4*cos(radians(a))),'cotton','kidm')
    return Unit('civw_child',m,Sling(None,False),CIV,mark=None,shine=None,faces=FW,eye=EW)
@unit
def porterw():
    """겨울 지게꾼: 누비 솜옷, 귀덮개 모자, 목도리"""
    m=Model(); kit.head(m,'skin',None); hats.crop(m); hats.earcap(m,'navy','cotton2'); cloth.hanbok(m,'padw','cotton2','cotton2','padw','jerkin'); limbs(m,'padw','padw','cotton','straw','mitt',tex=quilt(3.0),fat=1.08); cloth.pad(m,'padw'); guns.jige(m); cloth.muffler(m,'mufr',1.8,0)
    m.add('stf',rod((0,0,-11.5),(0,0,8.5),.72,8),'jige','staff',cov=.34,w=1.4,thin=True,sh=0)
    def carry(p): h=p.hand['r']; p.extra['stf']=(frame((.10,.98,.10)),h)
    return Unit('porterw',m,Sling(carry,False),mk(CIV_FULL,throw=None),mark=None,shine=None,faces=FH)
@unit
def rokw_nurse():
    m=Model(); kit.head(m,'skin',None); hats.bob(m); wcoat(m,'parka','pfur'); hats.fieldcap(m,'olive',h=4.8,top=7.2,bl=3.6); guns.satchel(m,'canvas',-1,w=3.0,h=6.0,d=7.0); cloth.muffler(m,'cotton',1.4,0)
    for k in 'lr': guns.armband(m,k,'white',mark='blue',r=3.5)
    m.add('item',cap((-1.6,0,0),(1.6,0,0),1.5),'white','item',cov=.4,w=1.4,sh=0); m.add('bagw',rbox(5.6,4.4,4.6,.3).move(0,2.2,0),'canvas','bagw'); m.add('bagw',rbox(5.9,1.6,4.9,.4).move(0,4.0,0),'canvas','bagw',flat=3)
    return Unit('rokw_nurse',m,Sling(None,False),mk(CIV_FULL,heal=(md_heal,4,6,1),melee=None),faces=FW,eye=EW,mark={k:(dx,-15,_U) for k,dx in (('S',-5),('SE',-1),('E',-3))},mk=COL,shine=None)
# ================= 이야기의 다른 사람들 =================
def granny(top,chima,muffler=None):
    m=Model(); kit.head(m,'skin',None); hats.parted(m,'hairM'); m.add('head',rod((-4.8,4.8,-8.6),(4.8,3.2,-8.6),.7,8),'silver','pin',cov=.34,w=1.3,thin=True)
    cloth.hanbok(m,top,'cotton2','cotton2',chima); limbs(m,top,chima,'cotton','cotton',tex=quilt(3.0) if muffler else None,fat=1.05 if muffler else 1.); cloth.chima(m,chima)
    if muffler: cloth.pad(m,top); cloth.muffler(m,muffler,1.8,0)
    m.add('stf',rod((0,0,-11.0),(0,0,2.6),.7,8),'jige','staff',cov=.34,w=1.4,thin=True,sh=0); return m
def old(u): u.pface='granny'; return u
def cane(p): h=p.hand['r']; p.extra['stf']=(frame((.04,1.,.06)),h)
@unit
def civ_granny(): return old(Unit('civ_granny',granny('cotton','padg'),Sling(cane,False),CIV,mark=None,shine=None,faces=FW,eye=dict(EW,p=(176,104,84))))
@unit
def civw_granny(): return old(Unit('civw_granny',granny('padw','padg','wool'),Sling(cane,False),CIV,mark=None,shine=None,faces=FW,eye=dict(EW,p=(176,104,84))))
@unit
def civ_seaman():
    """배 사람: 털실 모자와 남색 겉옷"""
    m=Model(); kit.head(m,'skin','hairM'); hats.watch(m,'navy'); cloth.tunic(m,'navy','gaku2',None,True,'brass',skirt=True,pocket=False); limbs(m,'navy','gaku2','gaku2','black'); m.add('chest',lathe([(4.5,3.8),(4.9,4.9),(4.3,5.8)],sz=.92),'padg','collar',w=1.1)
    u=Unit('civ_seaman',m,Sling(None,False),CIV,mark=None,shine=None,faces=FT,eye=dict(EYE,m=(98,92,94))); u.fc=dict(m=(112,106,108),B=(86,80,82)); return u
@unit
def civ_trainman():
    """기관사: 물안경을 올려 쓴 검은 모자, 흰 목수건"""
    m=Model(); kit.head(m,'skin'); hats.fieldcap(m,'gaku',bill='black',h=5.4,top=7.9,puff=.3); hats.goggles(m); cloth.tunic(m,'gaku','gaku2',None,True,'brass',skirt=True,pocket=True); limbs(m,'gaku','gaku2','gaku2','black','skin','leather'); cloth.scarf(m,'cotton',1.3)
    return Unit('civ_trainman',m,Sling(None,False),CIV,mark=None,shine=None)
# ================= 참전국 의무병 =================
def medicu(id,m,**k): C=Carbine(); H=Sling(None,False); H.muzzle=C.muzzle; return Unit(id,m,H,medic_anims(C),mk=COL,eye=m.eye,**k)
@unit
def us_medic(): m=ally(pack=False,pouch=False); kit.hmark(m,('white',),w=5,h=4.4,at=2.6); medic_kit(m,3.25); return medicu('us_medic',m,mark=MED)
@unit
def usw_medic(): m=allyw(); kit.hmark(m,('white',),w=5,h=4.4,at=2.6); medic_kit(m); return medicu('usw_medic',m,mark=MED)
@unit
def in_medic():
    """인도 제60공수야전의무대: 적갈색 베레모, 영국식 전투복, 의무 가방"""
    m=ally('uk','uk2','b',None,'ukweb','ukweb',pack=False,pouch=False); hats.beret(m,'bmar',1); medic_kit(m,3.25,'ukweb'); return medicu('in_medic',m,mark={'S':(2,-12,['WW','WW']),'SE':(6,-12,['WW','WW']),'E':(7,-12,['W','W'])},shine=None)

import looks      # 같은 병과의 다른 사람들(_b _c _d _w)
