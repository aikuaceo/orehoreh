"""같은 병과의 다른 사람들. 모자·장구·얼굴·살빛·옷 바랜 정도만 바꾼 한두 벌씩이라 동작과 칸 수는 본디와 똑같다.
이름은 <본디>_b _c _d, 눈밭에서만 입는 것은 _w. g1/js/atlas.js 의 lookOf 가 사람마다 하나를 골라 입힌다(같은 사람은 어느 전투에서나 같은 모습).
굽기: python build.py rok_rifle_b …   units.py 맨 끝에서 불러오므로 따로 할 일은 없다."""
from units import *
from style import mat, MATS
import colorsys
def tone(new,old,v=1.,s=1.,h=0.):
    """있는 천에서 바랜 천·짙은 천을 만든다. v 밝기, s 채도, h 색상(도)"""
    c=[]
    for r,g,b in MATS[old]['c']: H,S_,V_=colorsys.rgb_to_hsv(r/255,g/255,b/255); c.append('#%02x%02x%02x'%tuple(int(round(x*255)) for x in colorsys.hsv_to_rgb((H+h/360)%1,min(1,S_*s),min(1,V_*v))))
    mat(new,*c,th=MATS[old]['th'])
tone('oliveB','olive',.86,.92,10); tone('oliveC','olive',1.05,.72,-6); tone('oliveD','olive',.94,1.02,16); tone('olive2B','olive2',.86,.9,4)
tone('nkB','nk',.84,.96,4); tone('nkC','nk',1.06,.72,4); tone('nk2B','nk2',.82,.9,4)
tone('pvaB','pva',.80,.86,-3); tone('pvaC','pva',1.02,.68,2); tone('pvasB','pvas',.84,.9,0); tone('parkaB','parka',.84,1.1,4); tone('parkaC','parka',.9,1.3,12); tone('usB','us',.88,.9,8)
tone('padsnow','snow',.97,1.1,0); tone('helmN','helm',.84,.9,10); tone('leafD','leaf',.82,.9,8)
def rolled(m,cloth_,skin):
    """걷어 올린 소매"""
    for s in (1,-1):
        k='l' if s>0 else 'r'; m.add('ua'+k,cap((0,0,0),(0,-kit.UA,0),3.1,2.8),cloth_,'arm'+k); m.add('fa'+k,lathe([(2.6,1.6),(3.05,.6),(3.0,-.9),(2.3,-1.3)]),cloth_,'arm'+k,bias=-.1)
        m.add('fa'+k,cap((0,-.8,0),(0,-kit.FA+.6,0),2.25,1.95),skin,'arm'+k,bias=.08); m.add('ha'+k,ell(2.15,2.15,2.15).move(0,-.7,0),skin,'hand'+k,bias=.15)
def legs(m,pants,legg,boot,tex=None,fat=1.):
    for s in (1,-1): kit.leg(m,s,pants,legg,boot,tex=tex,fat=fat)
def net(m,c='helmN'):
    """철모에 씌운 그물: 테 위로 한 줄 더 두껍게"""
    m.add('head',lathe([(8.9,3.0),(9.15,2.2),(9.1,1.2),(8.8,.8)],sz=1.05).move(0,9.3,0),c,'helmet',flat=1,w=1.1)
WB=['WWWW','BBBB']; ET_=dict(ET,m=(46,30,24)); EY_=dict(EYE,m=(50,32,26))      # 콧수염 빛깔
# ================= 국군 =================
@unit
def rok_rifle_b():
    """고참: 볕에 탄 얼굴, 콧수염, 풀잎을 꽂은 철모, 탄띠"""
    m=Model(); kit.head(m,'skinT','hair'); kit.body(m,'oliveB','olive2B','web',braces=False); limbs(m,'oliveB','olive2B','legg','boot','skinT'); guns.bandolier(m,'web'); kit.m1(m,'helmN'); hats.leaves(m,'leaf',9,5); kit.garand(m); kit.grenade(m); return Unit('rok_rifle_b',m,faces=FT,eye=ET_,shine=None)
@unit
def rok_rifle_c():
    """신병: 작업모, 흰 목수건, 걷어 올린 소매, 배낭"""
    m=Model(); kit.head(m,'skinL','hair'); kit.body(m,'oliveC','olive2','web'); rolled(m,'oliveC','skinL'); legs(m,'olive2','legg','boot'); kit.pack(m); hats.fieldcap(m,'capk',h=5.2,top=7.4); cloth.scarf(m,'cotton',1.2); kit.garand(m); kit.grenade(m); return Unit('rok_rifle_c',m,mark=flag(WB,y=-11),mk=COL,eye=dict(EYE,b=(246,160,130)),shine=None)
@unit
def rok_rifle_d():
    """담요를 어깨에 둘러멘 병사: 배낭 없이 철모와 둥글게 만 담요"""
    m=Model(); kit.head(m,'skin'); kit.body(m,'oliveD','olive2','web',braces=False); limbs(m,'oliveD','olive2','legg','boot'); guns.roll(m,'blanket',1.75); kit.m1(m); kit.hmark(m); guns.satchel(m,'canteen',-1,strap=False,w=2.2,h=4.6,d=4.6); kit.garand(m); kit.grenade(m); return Unit('rok_rifle_d',m,faces=remap(F0,{'S':{1:'.BBB..BBB.'},'SE':{1:'BBB.BBB.'}}))
@unit
def rokw_rifle_b():
    """겨울 고참: 철모 없이 털모자를 쓰고 목도리를 둘렀다"""
    m=Model(); kit.head(m,'skinT'); cloth.coat(m,'parkaB',1.4,.9,'web',pants='olive2',fat=1.06); limbs(m,'parkaB','olive2','olive2','boot','mitt','pfur',fat=1.1); hats.ushanka(m,'capk','pfur2',flaps=True); cloth.muffler(m,'wool',1.7,0); guns.bandolier(m,'web'); kit.garand(m); kit.grenade(m); return Unit('rokw_rifle_b',m,mark=flag(WB,y=-13),mk=COL,faces=FH,eye=ET,shine=None)
@unit
def rokw_rifle_c():
    """겨울 신병: 두건 없이 철모, 흰 목수건, 어깨에 멘 담요(흰 옷은 눈밭의 적이 입으므로 우리는 입지 않는다)"""
    m=Model(); kit.head(m,'skinL'); cloth.coat(m,'parkaC',1.4,.9,'web',pants='olive2',fat=1.06); limbs(m,'parkaC','olive2','olive2','boot','mitt','pfur',fat=1.1); kit.m1(m,'helmN'); kit.hmark(m); cloth.scarf(m,'cotton',1.35); guns.roll(m,'blanket',1.7); kit.garand(m); kit.grenade(m); return Unit('rokw_rifle_c',m,eye=dict(EYE,b=(246,160,130)))
# ================= 인민군 =================
@unit
def nk_rifle_b():
    """철모에 풀을 꽂은 소총수, 잡낭"""
    m=Model(); kit.head(m,'skinT'); cloth.tunic(m,'nkB','nk2B','leather',True,None); limbs(m,'nkB','nk2B','nk2B','black','skinT'); hats.ssh40(m); hats.leaves(m,'leafD',6,9); guns.satchel(m,'blanket',-1,y=.6,strap=True,w=2.3,h=4.4,d=5.0); guns.mosin(m); guns.stick(m); return Unit('nk_rifle_b',m,mark=STARH,mk=COL,eye=ET,shine=None)
@unit
def nk_rifle_c():
    """콧수염, 바랜 군복, 쌀자루를 두른 고참"""
    m=Model(); kit.head(m,'skin'); cloth.tunic(m,'nkC','nk2','leather',True,None); limbs(m,'nkC','nk2','nk2','black'); guns.roll(m,'cotton2',1.45); hats.fieldcap(m,'nkB',h=5.2,top=7.5); guns.mosin(m); guns.stick(m); return Unit('nk_rifle_c',m,mark=STAR,mk=COL,faces=FT,eye=EY_,shine=None)
@unit
def nk_smg_b():
    """전투모에 담요를 두른 기관단총수"""
    m=Model(); kit.head(m,'skinT'); cloth.tunic(m,'nkB','nk2','leather',True,None); limbs(m,'nkB','nk2','nk2','black','skinT'); guns.roll(m,'blanket'); hats.fieldcap(m,'nk'); guns.ppsh(m); guns.stick(m); return Unit('nk_smg_b',m,Smg(),SMG,mark=STAR,mk=COL,eye=ET,shine=None)
# ================= 중공군 =================
def pv(c,flap=False,skin='skin',hat=None,fur='fur'):
    m=Model(); kit.head(m,skin); q=quilt(3.1,3.0,.5); cloth.quilted(m,c,None,'leather'); limbs(m,c,c,c,'black',skin,tex=q,ltex=q,fat=1.08); hats.ushanka(m,hat or c,fur,flaps=flap,up=not flap); return m
@unit
def pva_rifle_b():
    """귀덮개를 묶어 올리고 식량 자루를 두른 고참"""
    m=pv('pvaB',skin='skinT'); guns.roll(m,'cotton2',1.55); guns.mosin(m); guns.stick(m); return Unit('pva_rifle_b',m,mark=BADGE,mk=COL,faces=FT,eye=ET_,shine=None)
@unit
def pva_rifle_c():
    """빛바랜 솜옷에 목도리"""
    m=pv('pvaC',True,hat='pvaB'); cloth.muffler(m,'wool',1.7,0); guns.crossbelt(m,'straw'); guns.mosin(m); guns.stick(m); return Unit('pva_rifle_c',m,mark=BADGE,mk=COL,faces=FH,shine=None)
@unit
def pva_rifle_w():
    """뒤집어 입은 흰 솜옷(눈밭)"""
    m=pv('padsnow',True,hat='pva'); guns.bandolier(m,'straw'); guns.mosin(m); guns.stick(m); return Unit('pva_rifle_w',m,mark=BADGE,mk=COL,shine=None)
@unit
def pva_smg_b(): m=pv('pvaB',skin='skinT'); guns.roll(m,'cotton2',1.5); guns.ppsh(m,drum=False); guns.stick(m); return Unit('pva_smg_b',m,Smg(),SMG,mark=BADGE,mk=COL,eye=ET,shine=None)
@unit
def pva_smg_w(): m=pv('padsnow',True,hat='pvaC'); guns.crossbelt(m,'straw'); guns.ppsh(m,drum=False); guns.stick(m); return Unit('pva_smg_w',m,Smg(),SMG,mark=BADGE,mk=COL,shine=None)
@unit
def pvas_rifle_b():
    """여름: 풀을 꽂은 모자, 식량 자루, 탄 얼굴"""
    m=Model(); kit.head(m,'skinT'); cloth.tunic(m,'pvasB','pvas2','leather',True); limbs(m,'pvasB','pvas2','pvas2','black','skinT'); hats.fieldcap(m,'pvasB',h=5.4,top=7.9,puff=.5,bl=4.2); hats.leaves(m,'leafD',7,8,1.4); guns.roll(m,'cotton2',1.45); guns.mosin(m); guns.stick(m); return Unit('pvas_rifle_b',m,mark=BADGE,mk=COL,faces=FT,eye=ET_,shine=None)
# ================= 미군 =================
@unit
def us_rifle_b():
    """그물 씌운 철모, 걷어 올린 소매"""
    m=Model(); kit.head(m,'skinD','hair'); kit.body(m,'usB','us2','web'); rolled(m,'usB','skinD'); legs(m,'us2','legg','boot'); kit.m1(m,'ushelm','usrim'); net(m,'us2'); guns.bandolier(m,'web'); kit.garand(m); kit.grenade(m); return Unit('us_rifle_b',m,mark=WS,mk=COL,eye=ED,shine=None)
@unit
def usw_rifle_b():
    m=allyw('d'); cloth.muffler(m,'wool',1.6,0); kit.garand(m); kit.grenade(m); return Unit('usw_rifle_b',m,mark=WS,mk=COL,eye=ED)
