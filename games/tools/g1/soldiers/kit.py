"""병사 조립 부품: 머리, 철모, 군복, 장구류, 무기. 좌표는 쉬는 자세 기준(위 +y, 앞 +z, 병사의 왼쪽 +x)."""
from geo import *
from style import mat
# ---------- 색표 ----------
mat('skin','#6e3a26','#c07a50','#eaae7c','#f9d0a2','#ffe6c4',th=(.02,.62,1.2))
mat('hair','#120d0c','#1d1513','#33251f','#4d3a2e','#6a5342',th=(.2,.75,1.2))
mat('olive','#25280f','#586630','#8a9643','#b2bd60','#dbe293',th=(.05,.56,.9))
mat('olive2','#29230f','#575330','#7b7340','#9d9456','#bcb278',th=(.0,.58,1.2))
mat('blanket','#2a2115','#4e402a','#73603f','#98835a','#b9a57a',th=(.05,.6,1.2))
mat('canteen','#23240f','#454a24','#6a7036','#8d9450','#b0b670',th=(.05,.6,1.2))
mat('helm','#1b2413','#35492a','#4e6934','#6f8a43','#8ea557','#dfe9b0',th=(.10,.54,.86,.962))
mat('rim','#141a0d','#22301a','#5d7a3c','#8aa353','#a9bd6a',th=(.0,.45,1.2))
mat('web','#4b3a20','#8d7844','#bda868','#dccb93','#efe3b8',th=(.0,.6,1.2))
mat('canvas','#5a5140','#a89c80','#d6cbaf','#f2ead4','#fffdf2',th=(.0,.6,1.2))
mat('legg','#443d24','#756b3e','#9c9058','#bdb27a','#d6cd9c',th=(.05,.6,1.2))
mat('boot','#1c110c','#38231a','#5a3a28','#825a3e','#b08a66',th=(.1,.62,.96))
mat('wood','#2d160c','#5f321a','#8d5228','#b87b40','#dcab6a',th=(-.1,.45,.93))
mat('steel','#15171d','#2c313c','#4f5866','#8b97a6','#d5dee6',th=(.0,.5,.9))
mat('gren','#1b1f12','#3a4326','#5d6b38','#8c9b58','#c0cc88',th=(.0,.5,.9))
mat('blade','#23262e','#5d6875','#97a5b2','#d5dfe6','#f6fafc',th=(.0,.4,.9))
mat('dark','#120d0c','#1a1311','#241a17','#33261f','#33261f')
mat('white','#6c7484','#a9b2bd','#d9dfe2','#f7f8f2','#ffffff',th=(.0,.5,1.2))
mat('blue','#16305a','#24549a','#3f86cf','#7ab9ee','#b8e0ff',th=(.0,.6,1.2))
mat('red','#4c1212','#8f1f1c','#c9382b','#ea6a48','#ffa27c',th=(.0,.6,1.2))

UA,FA=5.2,5.0     # 위팔·아래팔 길이
SHX=6.8           # 어깨 너비(가운데에서)

def head(m,skin='skin',hair='hair'):
    m.add('head',ell(7.0,6.6,6.6,.85,.9).move(0,6.4,0.3),skin,'head',sh=0,bias=.18)
    if hair:
        m.add('head',ell(7.4,6.0,7.0,.9,.9,u0=84,u1=276,v0=-12).move(0,7.6,0),hair,'head',bias=-.1)
        m.add('head',ell(7.1,6.4,6.9,.9,.9,u0=112,u1=248,v0=-46).move(0,7.0,0),hair,'head',bias=-.1)
    for s in (-1,1):
        m.add('head',ell(1.0,1.7,1.25).move(s*7.1,5.3,.2),skin,'head',flat=2,sh=0)
        m.add('head',ell(.5,1.0,.7).move(s*7.9,5.2,.1),skin,'head',flat=1,sh=0,w=1.3)

def m1(m,col='helm',rim='rim',y=9.3,band=None,tex=None):
    """M1 철모: 둥근 돔, 살짝 벌어진 테, 앞은 조금 나오고 뒤는 조금 내려온다."""
    pr=[(0,8.05),(2.6,8.0),(4.6,7.45),(6.5,6.1),(7.8,4.3),(8.45,2.6),(8.6,1.6)]
    def shape(V):
        z=V[:,2]; f=np.clip(z/9,0,1)**2; low=np.clip(1-V[:,1]/4,0,1); V[:,2]+=f*low*1.0; V[:,1]-=f*low*.2; b=np.clip(-z/9,0,1)**2; V[:,1]-=b*low*1.2; return V
    m.add('head',lathe(pr,sz=1.05).bend(shape).move(0,y,0),col,'helmet',tex=tex)
    if band: m.add('head',lathe([(8.5,2.7),(8.9,2.6),(9.0,1.65),(8.7,1.5)],sz=1.05).bend(shape).move(0,y,0),band,'helmet',w=1.3)
    m.add('head',lathe([(8.6,1.75),(8.75,1.2),(8.8,.62)],sz=1.05).bend(shape).move(0,y,0),col,'helmet',flat=1,w=1.15)
    m.add('head',lathe([(8.8,.75),(9.5,.35),(9.5,-.45),(8.8,-.75)],sz=1.05).bend(shape).move(0,y,0),rim,'helmet',w=1.1,bias=.1)
    m.add('head',disc(8.6,-.4,1,1.05,-1).bend(shape).move(0,y,0),'dark','helmet')

def hmark(m,cols=('white','blue'),y=9.3,where=(0,90,180,270),w=3.6,h=1.15,at=1.8,r=8.7):
    """누운 장면처럼 머리가 돌아갔을 때만 쓰는 철모 표지(바로 선 머리는 도트를 직접 찍는다)."""
    for a in where:
        for i,c in enumerate(cols):
            k=len(cols)-1-i; m.add('hmark',rbox(w,h,.7,.3).move(0,at+k*h,r-.28*k).rot(ry(a)).move(0,y,0),c,'helmet',flat=3 if c=='white' else 2,cov=.4,w=1.3,sh=0)

def body(m,shirt='olive',pants='olive2',web='web',pouch=True,braces=True):
    m.add('chest',ell(6.2,6.2,4.6,.7,.8).move(0,-1.2,0),shirt,'torso')
    m.add('hips',lathe([(4.6,5.6),(5.5,4.6),(5.7,3.2),(5.6,1.8)],sz=.80),shirt,'torso')
    m.add('hips',lathe([(5.5,2.2),(6.0,.8),(6.1,-.8),(5.6,-2.0),(3,-2.4)],sz=.80),pants,'pelvis')
    m.add('hips',lathe([(5.6,3.6),(6.05,3.4),(6.1,1.9),(5.6,1.7)],sz=.82),web,'torso',w=1.2)
    for s in (-1,1):
        if pouch:
            for a in (20,46): m.add('hips',rbox(2.4,2.7,1.5,.4).move(0,2.6,5.3).rot(ry(s*a)),web,'pouch%d%d'%(s,a),bias=.05)
        if braces:
            m.add('chest',band([(s*2.7,-6.0,-4.3),(s*2.8,-2,-4.6),(s*2.9,2.0,-4.0),(s*3.0,4.4,-2.0),(s*3.0,5.0,.3),(s*3.0,4.0,2.7),(s*3.0,1,4.1),(s*2.9,-3,4.5),(s*2.8,-6.4,4.7)],1.25,.45,[(0,0,-1),(0,0,-1),(0,.4,-1),(0,.7,-.7),(0,1,0),(0,.7,.7),(0,.2,1),(0,0,1),(0,0,1)]),web,'torso',w=1.15)
    for s in (-1,1): m.add('chest',rbox(3.3,2.0,1.2,.4).rz(s*24).move(s*2.0,3.5,4.0),shirt,'torso',flat=3,w=1.1)
    m.add('chest',rbox(1.0,1.4,1.0,.5).move(0,3.0,4.2),shirt,'torso',flat=0,w=1.2)

def arm(m,s,cloth='olive',skin='skin',cuff=None,tex=None,fat=1.):
    k='l' if s>0 else 'r'
    m.add('ua'+k,cap((0,0,0),(0,-UA,0),3.1*fat,2.75*fat),cloth,'arm'+k,tex=tex)
    m.add('fa'+k,cap((0,0,0),(0,-FA+1.2,0),2.65*fat,2.45*fat),cloth,'arm'+k,tex=tex)
    m.add('fa'+k,lathe([(2.55*fat,-FA+1.7),(2.75*fat,-FA+1.2),(2.5*fat,-FA+.3)]),cuff or cloth,'arm'+k,bias=-.35)
    m.add('ha'+k,ell(2.15,2.15,2.15).move(0,-.7,0),skin,'hand'+k,bias=.15)

def leg(m,s,cloth='olive2',legg='legg',boot='boot',tex=None,fat=1.):
    k='l' if s>0 else 'r'
    m.add('th'+k,cap((0,.4,0),(0,-4.3,0),3.15*fat,2.85*fat),cloth,'leg'+k,tex=tex)
    m.add('sh'+k,lathe([(0,1.7),(2.6*fat,1.0),(2.8*fat,-.4),(2.65*fat,-2.0),(2.45*fat,-3.0),(0,-3.3)]),legg,'leg'+k)
    m.add('ft'+k,ell(2.6,1.8,2.5,.8,.8).move(0,-.5,-.1),boot,'leg'+k)
    m.add('ft'+k,ell(2.55,1.5,3.6,.7,.8).move(0,-1.2,1.2),boot,'leg'+k)

def pack(m,c='web',roll='blanket'):
    m.add('pack',rbox(8.4,8.0,3.6,.35).move(0,-1.6,-5.6),c,'pack')
    m.add('pack',rbox(8.8,3.2,.9,.4).move(0,1.0,-7.3),c,'pack',bias=.15)
    m.add('pack',cap((-4.4,3.4,-5.8),(4.4,3.4,-5.8),1.9),roll,'roll')

GUN=dict(sh=0,thin=True)
def grenade(m,c='gren'): m.add('item',ell(1.75,2.0,1.75),c,'item',cov=.3,w=1.5,sh=0,bias=.1); m.add('item',box(1.2,1.2,1.2,.3,2.2,0),'steel','item',cov=.3,w=1.6,flat=3)

def garand(m,bone='wpn'):
    st=[(-7.6,-2.9),(-7.4,.5),(-2.6,.9),(-.6,.35),(8.2,.55),(8.6,-.2),(8.2,-1.0),(1.8,-1.15),(-.2,-.75),(-1.6,-1.5),(-4.5,-2.2)]
    m.add(bone,extr(st,1.7),'wood','gun',w=1.25,cov=.42,bias=.12,**GUN)
    m.add(bone,box(1.5,1.3,5.2,0,.95,1.6),'steel','gun',w=1.25,cov=.42,bias=.1,**GUN)
    m.add(bone,rod((0,.35,8),(0,.35,16.2),.62,8),'steel','gun',w=1.5,cov=.30,bias=.15,**GUN)
    m.add(bone,box(.8,1.5,.9,0,1.1,15.4),'steel','gun',w=1.5,cov=.34,flat=1,**GUN)
    m.add(bone,rod((0,.75,8.2),(0,.75,11.6),.95,8),'wood','gun',w=1.25,cov=.36,bias=.2,**GUN)
    bayonet(m,16.0,-.35)

def bayonet(m,z,y=0,l=6.2):
    m.add('bay',extr([(z-1,y+.6),(z+l-1.6,y+.6),(z+l,y),(z+l-1.6,y-.65),(z-1,y-.65)],.9),'blade','gun',w=1.5,cov=.3,flat=3,**GUN)
