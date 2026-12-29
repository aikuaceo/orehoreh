"""머리에 쓰는 것. 머리 가운데는 (0,6.4,.3), 이마 끝은 y≈9.5, 정수리는 y≈13."""
from geo import *
from style import mat
import numpy as np
H=dict(sh=.6)
def star_mark(c='R'): # 앞 모자표(붉은 별)
    return {'S':(-1,-10,['.R.','RRR','R.R']),'SE':(3,-10,['.R.','RRR','R.R']),'E':(7,-10,['R','R'])}
def ssh40(m,col='nkhelm',rim='nkrim'):
    """둥근 옆면과 짧은 챙의 철모(적). 정수리가 높고 테가 벌어진다."""
    y=9.2; pr=[(0,8.3),(2.8,8.1),(5.0,7.2),(6.7,5.6),(7.7,3.6),(8.2,1.8),(8.5,.6)]
    def f(V): z=V[:,2]; k=np.clip(1-V[:,1]/5,0,1); V[:,2]+=np.clip(z/9,0,1)**2*k*1.6; V[:,1]-=np.clip(-z/9,0,1)**2*k*1.3; return V
    m.add('head',lathe(pr,sz=1.08).bend(f).move(0,y,0),col,'helmet')
    m.add('head',lathe([(8.4,.9),(9.3,-.2),(9.2,-.9),(8.5,-1.0)],sz=1.08).bend(f).move(0,y,0),rim,'helmet',w=1.15,bias=.1)
    m.add('head',disc(8.4,-.5,1,1.08,-1).bend(f).move(0,y,0),'dark','helmet')
def fieldcap(m,col,bill=None,h=5.6,top=7.6,band=None,crown=1.0,bw=5.6,bl=4.6,puff=0.):
    """챙 짧은 전투모. h: 높이, top: 정수리 반지름, puff: 정수리가 옆으로 부푼 정도"""
    y=8.9; pr=[(0,h+.15),(top*.7,h+.1),(top-.5+puff,h-.5),(top+.1+puff,h-1.6),(7.75,2.2),(7.85,0)]
    def f(V): V[:,1]-=np.clip(-V[:,2]/9,0,1)*.9; V[:,1]+=np.clip(V[:,2]/9,0,1)*crown*np.clip(V[:,1]/h,0,1); return V
    m.add('head',lathe(pr,sz=1.02).bend(f).move(0,y,0),col,'cap')
    m.add('head',lathe([(7.95,2.1),(8.15,1.9),(8.15,.1),(7.8,-.2)],sz=1.02).bend(f).move(0,y,0),band or col,'cap',w=1.15,bias=-.12)
    m.add('head',disc(7.7,.0,1,1.02,-1).bend(f).move(0,y,0),'dark','cap')
    b=bill or col
    if bl: m.add('head',ell(bw,.75,bl,.6,.9,v0=-90,v1=90,u0=-90,u1=90).rx(14).move(0,y+.1,6.4),b,'bill',bias=-.05,w=1.1)
def visor(m,col,band='red',bill='black',h=6.0):
    """장교 정모: 넓은 정수리, 띠, 검은 챙"""
    y=8.9; m.add('head',lathe([(7.8,0),(7.9,2.3)],sz=1.02).move(0,y,0),band,'cap',w=1.15)
    def f(V): V[:,1]+=np.clip(V[:,2]/9,-.4,1)*1.5; return V
    m.add('head',lathe([(0,h),(6.0,h),(9.0,h-.6),(9.7,h-1.7),(8.9,h-2.8),(7.9,2.1)],sz=1.0).bend(f).move(0,y,.2),col,'cap')
    m.add('head',ell(5.8,.8,4.6,.6,.9,u0=-90,u1=90).rx(20).move(0,y+.2,6.4),bill,'bill',w=1.1)
def ushanka(m,col,fur,flaps=True,up=False):
    """귀덮개 방한모: 누빈 정수리 + 이마 털 + 볼까지 내려오는 털 귀덮개"""
    y=9.4; m.add('head',lathe([(0,7.0),(4.4,6.8),(6.8,5.6),(7.7,3.4),(7.8,0)],sz=1.02).move(0,y,0),col,'cap')
    m.add('head',ell(5.6,2.5,1.6,.6,.8).rx(-8).move(0,y+2.2,7.2),fur,'furf',bias=.05)
    m.add('head',lathe([(7.6,3.2),(8.6,2.6),(8.8,1.0),(8.2,-.4),(7.4,-.8)],sz=1.02,u0=50,u1=310).move(0,y,0),fur,'furb'); m.add('head',lathe([(8.0,.4),(8.5,-1.6),(8.2,-4.4),(7.2,-5.4)],sz=1.0,u0=96,u1=264).move(0,y,0),fur,'furb',bias=-.12)
    for s in (-1,1):
        if up: m.add('head',ell(1.5,3.2,4.0,.7,.8).move(s*8.3,y+2.6,-.4),fur,'flap%d'%s)
        elif flaps: m.add('head',ell(1.7,4.6,3.6,.7,.8).rz(s*-8).move(s*7.9,y-3.6,-.2),fur,'flap%d'%s)
def beret(m,col,side=-1,badge=None):
    y=9.6; m.add('head',lathe([(7.55,0),(7.75,1.6)],sz=1.02).move(0,y-.4,0),col,'cap',flat=1,w=1.2)
    def f(V): V[:,1]+=-V[:,0]*side*.0+np.clip(-V[:,0]*side/9,-1,1)*1.7; V[:,0]+=side*1.5; return V
    m.add('head',ell(9.0,2.9,8.3,.8,.9).bend(f).move(0,y+3.0,-.6),col,'cap')
def brodie(m,col,rim,net=False):
    """넓은 챙의 얕은 철모"""
    y=10.0; m.add('head',lathe([(0,5.9),(3.0,5.7),(5.6,4.6),(7.2,2.7),(7.8,.8),(8.0,0)],sz=1.04).move(0,y,0),col,'helmet')
    m.add('head',lathe([(7.8,.7),(10.4,-.5),(11.6,-1.2),(11.5,-1.7),(10.2,-1.5),(7.8,-.7)],sz=.98).move(0,y,0),rim,'helmet',w=1.1,bias=.12)
    m.add('head',disc(10.6,-1.4,1,.98,-1).move(0,y,0),'dark','helmet')
def turtle(m,col,rim):
    """앞이 높고 뒤가 낮은 둥근 철모(영연방 후기형)"""
    y=9.3
    def f(V): V[:,1]+=V[:,2]*.10; V[:,1]-=np.clip(-V[:,2]/9,0,1)**2*.6; return V
    m.add('head',lathe([(0,7.4),(3.4,7.1),(6.0,5.9),(7.8,3.9),(8.7,1.8),(9.0,.4)],sz=1.05).bend(f).move(0,y,0),col,'helmet')
    m.add('head',lathe([(8.9,.7),(9.8,-.1),(9.7,-.8),(8.8,-1.0)],sz=1.05).bend(f).move(0,y,0),rim,'helmet',w=1.1,bias=.1)
    m.add('head',disc(8.8,-.5,1,1.05,-1).bend(f).move(0,y,0),'dark','helmet')
def slouch(m,col,band,side=1):
    """한쪽 챙을 올린 넓은 챙모자"""
    y=9.6; m.add('head',lathe([(0,6.6),(3.8,6.8),(5.8,6.2),(6.9,4.6),(7.4,2.2),(7.6,0)],sz=1.05).move(0,y,0),col,'cap')
    m.add('head',lathe([(7.55,2.2),(7.9,2.0),(7.9,.3),(7.6,.1)],sz=1.05).move(0,y,0),band,'band',w=1.25)
    def f(V):
        x=V[:,0]*side; r=np.hypot(V[:,0],V[:,2]); k=np.clip((r-7.4)/5,0,1); up=np.clip(x/9,0,1)**1.5; V[:,1]+=k*up*7.4; V[:,0]-=side*k*up*3.8; V[:,1]-=k*(1-up)*.8; return V
    m.add('head',lathe([(7.4,.35),(10.2,.1),(12.4,-.1),(12.3,-.6),(10.0,-.6),(7.4,-.4)],nu=48,sz=.98).bend(f).move(0,y,0),col,'brim',w=1.05,bias=.05)
def lemon(m,col,band):
    """네 골이 진 뾰족한 챙모자(뉴질랜드)"""
    y=9.6; m.add('head',lathe([(0,8.8),(1.6,8.4),(4.4,6.2),(6.6,3.4),(7.4,1.6),(7.6,0)],sz=1.03).move(0,y,0),col,'cap')
    m.add('head',lathe([(7.45,2.2),(7.85,2.0),(7.9,.3),(7.6,.1)],sz=1.03).move(0,y,0),band,'band',w=1.25)
    m.add('head',lathe([(7.4,.35),(10.4,.05),(11.8,-.1),(11.7,-.6),(10.0,-.6),(7.4,-.4)],sz=.98).move(0,y,0),col,'brim',w=1.05,bias=.05)
def hood(m,col,fur,up=False):
    """방한 외투의 모자. up=False 면 목 뒤에 내려져 있다(털 테가 목을 두른다)."""
    if up:
        m.add('head',ell(8.7,8.4,8.4,.85,.9,u0=40,u1=320).move(0,7.4,-.4),col,'hood'); 
        for a in range(-150,151,25): m.add('head',ell(1.7,1.7,1.5).move(8.0*sin(radians(a)),7.2+8.0*cos(radians(a)),4.6),fur,'fur',bias=.05)
    else:
        m.add('chest',ell(6.6,2.6,4.6,.8,.9).rx(-24).move(0,4.4,-3.2),col,'hood')
        for a in range(-140,141,20): m.add('chest',ell(1.7,1.6,1.7).move(6.2*sin(radians(a+180)),4.4+(.9 if abs(a)<60 else .2),4.4*cos(radians(a+180))-.4),fur,'fur',bias=.05)
def tanker(m,col='tankcap',ear='tankear'):
    """전차병 누비 모자: 앞뒤로 난 세 줄 두둑과 귀 덮개"""
    y=6.9; m.add('head',ell(7.8,7.4,7.7,.9,.9,v0=4,u0=0,u1=360).move(0,y,-.1),col,'cap')
    m.add('head',ell(7.7,6.8,7.6,.9,.9,u0=62,u1=298,v0=-70).move(0,y,-.1),col,'cap')
    for x in (-4.2,0,4.2): m.add('head',band([(x,y+3.4,7.2-abs(x)*.25),(x,y+6.0,5.0),(x,y+7.7-abs(x)*.3,0),(x,y+6.0,-5.0),(x,y+2.6,-7.4)],1.9,.9,[(0,.2,1),(0,.8,.6),(0,1,0),(0,.8,-.6),(0,.2,-1)]),col,'ridge%d'%x,w=1.2,bias=.12)
    for s in (-1,1): m.add('head',ell(1.4,2.6,2.6).move(s*7.7,y-1.4,.2),ear,'ear%d'%s)
def gat(m):
    """갓"""
    y=11.0; m.add('head',lathe([(0,7.2),(3.9,7.2),(4.3,6.8),(4.7,0)],sz=1.).move(0,y,0),'gat','cap'); m.add('head',lathe([(4.6,.5),(12.6,-.1),(12.6,-.6),(4.6,-.4)],nu=40).move(0,y,0),'gat','brim',bias=.15,w=1.1)
def bun(m,hair='hair'):
    m.add('head',ell(7.5,7.0,7.2,.9,.9,v0=18).move(0,6.4,-.1),hair,'head'); m.add('head',ell(7.4,6.6,7.1,.9,.9,u0=70,u1=290,v0=-40).move(0,6.8,-.2),hair,'head'); m.add('head',ell(2.7,2.4,2.4).move(0,3.8,-7.4),hair,'bun')
def bob(m,hair='hair'):
    """단발머리"""
    m.add('head',ell(7.6,7.0,7.4,.85,.9,v0=16).move(0,6.6,-.1),hair,'head'); m.add('head',ell(7.8,7.2,7.5,.8,.85,u0=58,u1=302,v0=-62).move(0,6.6,-.2),hair,'head')
def crop(m,hair='hair'):
    """짧은 머리(모자 없음)"""
    m.add('head',ell(7.4,6.8,7.2,.9,.9,v0=24).move(0,6.6,-.1),hair,'head'); m.add('head',ell(7.4,6.6,7.1,.9,.9,u0=86,u1=274,v0=-22).move(0,6.8,-.1),hair,'head')
def towel(m,c='cotton'):
    """머리띠(수건)"""
    m.add('head',lathe([(7.4,1.4),(7.9,1.1),(7.9,-1.0),(7.4,-1.3)],sz=1.02).move(0,10.0,0),c,'towel',w=1.2); m.add('head',ell(1.6,1.2,1.0).move(3.4,10.0,7.0),c,'towel')
def leaves(m,c='leaf',n=11,seed=2,y0=3.2):
    """철모에 꽂은 풀잎"""
    r=np.random.default_rng(seed)
    for k in range(n):
        a=k*360/n+r.uniform(-9,9); h=r.uniform(y0,6.4); rr=8.7*np.sqrt(max(0,1-(h/9.6)**2)); l=r.uniform(2.4,3.8); m.add('head',ell(1.25,l*.5,.6,1,1,12,7).rz(r.uniform(-38,38)).rx(-24).move(0,h+l*.32,rr).rot(ry(a)).move(0,9.3,0),c,'leaf%d'%(k%4),cov=.42,w=1.2,bias=r.uniform(-.1,.25))
def part(m,hair='hair'):
    """가르마 탄 앞머리만(뒤는 숄이 덮는다)"""
    m.add('head',ell(7.5,7.0,7.2,.9,.9,v0=18).move(0,6.4,-.1),hair,'head')
def shawl(m,c,edge=None):
    """머리부터 어깨까지 덮은 숄(여자 피란민). 얼굴만 내놓는다"""
    e=edge or c; m.add('head',ell(8.5,8.2,8.2,.85,.9,u0=72,u1=288).move(0,7.0,-.5),c,'shawl')
    A=[radians(a) for a in range(-130,131,20)]; m.add('head',band([(7.5*sin(a),6.7+7.7*cos(a),1.6+1.1*cos(a)) for a in A],2.6,1.5,[(sin(a),cos(a),.55) for a in A]),e,'shawle',w=1.15,bias=.1)
    m.add('chest',lathe([(4.6,5.4),(6.4,3.8),(7.3,1.2),(7.2,.2),(6.4,.0)],sz=.88),c,'shawlb'); m.add('chest',cap((2.2,2.8,5.0),(-1.0,-1.4,5.8),1.35),e,'shawle',w=1.1)
def nambawi(m,c='gat',fur='pfur2'):
    """남바위: 이마와 귀, 목덜미를 덮는 털 두른 방한모(갓 아래 쓴다)"""
    m.add('head',ell(7.9,7.4,7.7,.9,.9,v0=10).move(0,6.8,-.2),c,'namb'); m.add('head',ell(8.0,7.6,7.7,.85,.9,u0=68,u1=292,v0=-58).move(0,6.8,-.3),c,'namb')
    for a in (-112,-90,-68,68,90,112): m.add('head',ell(1.3,1.7,1.3).move(8.0*sin(radians(a)),1.9,7.6*cos(radians(a))-.2),fur,'nfur',bias=.05)
    for a in range(-60,61,20): m.add('head',ell(1.5,1.1,1.1).move(7.4*sin(radians(a)),9.4,7.0*cos(radians(a))),fur,'nfur',bias=.05)
def earcap(m,c,fur=None):
    """민간 방한모: 둥근 천 모자에 귀덮개를 내려 묶었다"""
    m.add('head',ell(8.0,7.4,7.8,.9,.9,v0=12).move(0,7.0,-.2),c,'cap'); m.add('head',ell(8.05,7.5,7.8,.85,.9,u0=66,u1=294,v0=-46).move(0,7.0,-.3),c,'cap')
    m.add('head',lathe([(7.9,1.2),(8.5,.9),(8.5,-.9),(7.9,-1.1)],sz=1.0).move(0,9.8,-.1),fur or c,'cuff',w=1.1,bias=.06)
    for s in (-1,1): m.add('head',ell(1.3,2.8,2.5).move(s*7.6,3.2,.4),fur or c,'flap%d'%s,w=1.1)
def watch(m,col):
    """털실 모자(뱃사람): 둥근 모자와 접어 올린 단"""
    m.add('head',ell(7.8,7.6,7.6,.9,.9,v0=14).move(0,7.4,-.2),col,'cap'); m.add('head',lathe([(7.7,1.7),(8.4,1.3),(8.4,-1.0),(7.8,-1.3)],sz=1.0).move(0,9.4,-.1),col,'cuff',w=1.15,bias=.1)
def goggles(m):
    """모자 위에 올려 쓴 놋쇠 물안경(기관사)"""
    m.add('head',lathe([(8.2,.6),(8.45,.5),(8.45,-.5),(8.2,-.6)],sz=1.02).move(0,11.2,0),'leather','gog',cov=.4,w=1.2)
    for s in (-1,1): m.add('head',ell(1.9,1.8,1.0).move(s*2.5,11.6,8.0),'brass','gg%d'%s); m.add('head',ell(1.0,1.0,.8).move(s*2.5,11.6,8.8),'silver','gl%d'%s,flat=4)
def parted(m,hair):
    """가운데 가르마로 빗어 넘겨 쪽진 머리(할머니). 이마 가운데로 살빛 가르마가 보인다"""
    for u0,u1 in ((9,182),(178,351)): m.add('head',ell(7.7,7.2,7.4,.88,.9,u0=u0,u1=u1,v0=20).move(0,6.4,-.1),hair,'head')
    for s in (-1,1): m.add('head',band([(s*1.0,12.9,4.6),(s*4.3,10.9,5.9),(s*6.9,7.6,3.9),(s*7.6,4.6,.6),(s*6.6,3.2,-3.0)],3.0,1.0,[(0,.7,.7),(s*.4,.4,.8),(s*.8,.1,.5),(s,0,.1),(s*.8,-.1,-.5)]),hair,'side%d'%s,w=1.1)
    m.add('head',ell(7.5,6.8,7.2,.9,.9,u0=68,u1=292,v0=-44).move(0,6.8,-.2),hair,'head'); m.add('head',ell(3.0,2.6,2.6).move(0,4.0,-7.8),hair,'bun')

