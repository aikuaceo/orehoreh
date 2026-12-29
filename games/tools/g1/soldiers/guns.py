"""무기와 등짐. 총은 +z 가 총구, 원점은 오른손 자리. 놓고 쏘는 무기(기관총·박격포)는 뼈 'dep' (원점 = 땅)."""
from geo import *
from style import mat
from kit import GUN, bayonet
import numpy as np
W=dict(w=1.25,cov=.42,bias=.12,**GUN); ST=dict(w=1.3,cov=.38,bias=.1,**GUN); TH=dict(w=1.5,cov=.30,bias=.15,**GUN)
def carbine(m,bone='wpn',mag=False):
    m.add(bone,extr([(-6.4,-2.6),(-6.2,.4),(-2.2,.8),(-.4,.4),(6.4,.5),(6.7,-.3),(6.2,-.9),(1.6,-1.0),(-.2,-.7),(-1.6,-1.4),(-4.0,-2.0)],1.6),'wood','gun',**W)
    m.add(bone,box(1.4,1.2,4.2,0,.85,1.6),'steel','gun',**ST); m.add(bone,rod((0,.3,6.4),(0,.3,12.8),.58,8),'steel','gun',**TH); m.add(bone,box(.8,1.4,.9,0,.9,12.2),'steel','gun',flat=1,**{**TH,'bias':0})
    if mag: m.add(bone,extr([(1.6,-.8),(3.2,-.8),(4.0,-4.0),(2.4,-4.4)],1.2),'steel','gun',**ST)
    else: m.add(bone,box(1.2,1.7,1.5,0,-1.5,2.4),'steel','gun',**ST)
def scoped(m,bone='wpn'):
    m.add(bone,extr([(-7.8,-2.9),(-7.6,.4),(-2.6,.9),(-.6,.35),(8.6,.5),(8.9,-.3),(8.4,-1.0),(1.8,-1.1),(-.2,-.7),(-1.6,-1.6),(-4.5,-2.2)],1.7),'wood','gun',**W)
    m.add(bone,box(1.4,1.1,4.6,0,.85,1.4),'steel','gun',**ST); m.add(bone,rod((0,.3,8.4),(0,.3,18.2),.6,8),'steel','gun',**TH)
    m.add(bone,rod((0,2.7,-2.2),(0,2.7,5.2),1.0,8),'steel','scope',**{**ST,'bias':.3}); m.add(bone,ell(1.35,1.35,.9).move(0,2.7,5.4),'steel','scope',**ST); m.add(bone,ell(1.25,1.25,.8).move(0,2.7,-2.4),'steel','scope',**ST)
def bar(m,bone='wpn'):
    m.add(bone,extr([(-8.6,-3.2),(-8.4,.3),(-3.4,.9),(-1.4,.6),(-1.2,-1.0),(-2.8,-1.9),(-5.0,-2.4)],1.9),'wood','gun',**W)
    m.add(bone,box(1.9,2.4,6.2,0,.2,1.6),'steel','gun',**ST); m.add(bone,extr([(4.6,1.1),(9.8,1.1),(10,-1.3),(4.8,-1.6)],2.0),'wood','gun',**W)
    m.add(bone,rod((0,.3,9.6),(0,.3,18.2),.72,8),'steel','gun',**TH); m.add(bone,box(1.2,1.4,1.4,0,.3,18.4),'steel','gun',**TH)
    m.add(bone,extr([(1.4,-1.0),(4.2,-1.0),(4.5,-5.4),(1.8,-5.4)],1.5),'steel','mag',**{**ST,'bias':-.1})
    for s in (-1,1): m.add(bone,rod((s*.6,-.3,16.4),(s*1.3,-1.5,9.8),.5,6),'steel','pod',**TH)
def thompson(m,bone='wpn'):
    m.add(bone,extr([(-7.0,-3.2),(-6.8,-.6),(-2.4,.7),(-1.4,-.8),(-4.4,-2.6)],1.7),'wood','gun',**W); m.add(bone,box(1.7,2.2,7.4,0,.4,1.8),'steel','gun',**ST)
    m.add(bone,rod((0,.6,5.4),(0,.6,11.4),.65,8),'steel','gun',**TH); m.add(bone,box(1.4,1.6,3.2,0,-.8,6.6),'wood','gun',**W); m.add(bone,box(1.3,4.6,1.8,0,-3.0,2.8),'steel','mag',**ST)
def garand2(m): pass
def m1919(m,bone='wpn',dep='dep',h=9.6):
    """공랭식 기관총: 메고 다닐 때(wpn)와 삼각대에 올렸을 때(dep)"""
    def gun(b,M):
        for g,mt,gr,k in ((box(2.6,3.0,9.0,0,.2,0),'gunm','gun',ST),(rod((0,.4,4.4),(0,.4,15.4),1.35,10),'gunm','barrel',{**TH,'bias':.2}),(rod((0,.4,15.4),(0,.4,17.6),.7,8),'gunm','barrel',TH),(box(1.4,2.6,1.6,0,-1.6,-5.0),'wood','gun',W),*[(box(3.0,1.1,1.1,0,.4,z),'dark','barrel',dict(flat=0,w=1.7,cov=.36,**GUN)) for z in (6.2,8.9,11.6)],(rbox(1.2,4.6,3.4,.5).move(2.0,-1.8,1.6),'brass','belt',dict(w=1.4,cov=.36,**GUN))):
            if b!=bone and gr=='belt': continue
            m.add(b,M(g),mt,gr,**k)
    gun(bone,lambda g:g)
    if dep:
        gun(dep+'g',lambda g:g.move(0,h,2.0))
        for a,l in ((0,9.0),(142,9.5),(-142,9.5)): c,s=cos(radians(a)),sin(radians(a)); m.add(dep,rod((0,h-1.4,2.4),(s*l*.92,.4,2.4+c*l),.95,8),'pod','tri%d'%a,cov=.34,w=1.45,**GUN)
        m.add(dep+'g',box(2.6,4.4,5.0,-3.6,h-1.8,2.0),'crate','abox',w=1.15,bias=.1); m.add(dep+'g',box(1.6,1.4,3.4,-2.4,h+1.0,2.2),'brass','belt',flat=3,w=1.6,cov=.3,**GUN)
def maxim(m,dep='dep',h=7.0,cart=True):
    """바퀴 달린 받침의 수랭식 기관총. 끌고 다닌다(언제나 dep)."""
    g=dep+'g'; m.add(g,rod((0,h,2.6),(0,h,14.4),1.75,12),'nkgun','barrel',**{**ST,'cov':.45}); m.add(g,box(2.6,3.4,6.6,0,h,-.6),'nkgun','gun',**ST); m.add(g,rod((0,h,14.4),(0,h,16.4),.75,8),'steel','barrel',**TH)
    for s in (-1,1):
        m.add('whl',lathe([(0,.7),(3.0,.7),(4.1,.75),(4.4,.4),(4.4,-.4),(4.1,-.75),(0,-.7)],24).rz(90).move(s*4.0,0,0),'nkgun','wheel%d'%s,bias=-.05); m.add('whl',lathe([(0,.9),(1.2,.9),(1.3,0)],14).rz(-90*s).move(s*4.5,0,0),'steel','hub%d'%s,w=1.3,flat=3)
        for a in range(0,360,90): m.add('whl',box(.3,2.1,1.0,0,2.2,0).rot(rx(a)).move(s*4.85,0,0),'dark','wheel%d'%s,flat=0,w=1.1,cov=.4)
    m.add(dep,rod((0,3.6,3.6),(0,1.2,-8.0),.8,8),'nkgun','trail',**TH)
    m.add(dep,rbox(10.0,8.0,.9,.25).rx(-8).move(0,h+1.4,7.0),'nkgun','shield',bias=.1); m.add(dep,box(1.6,1.4,.8,0,h+.6,7.6),'dark','shield',flat=0)
def mortar(m,bone='wpn',dep='dep',l=16.5,r=1.55,c='tube',tilt=62):
    """박격포: 포신(메기), 판, 두 다리"""
    tb=lathe([(0,0),(r*.9,.1),(r,1),(r,l-1.6),(r*1.25,l-1.4),(r*1.25,l),(r*.8,l)],14)
    m.add(bone,tb.rx(90).move(0,0,-6),c,'gun',**{**ST,'cov':.45,'bias':.2}); m.add(bone,disc(r*.85,0).rx(90).move(0,0,l-6+.05),'dark','gun',flat=0,w=1.4)
    if dep:
        t=lambda g:g.rx(90-tilt).move(0,1.0,2.0)
        m.add(dep+'g',t(tb),c,'gun',**{**ST,'cov':.45,'bias':.2}); m.add(dep+'g',t(disc(r*.85,l+.1)),'dark','gun',flat=0,w=1.5)
        m.add(dep,rbox(7.0,1.4,5.6,.4).move(0,.7,1.6),c,'plate'); mz=2.0+cos(radians(tilt))*l*.66; my=1+sin(radians(tilt))*l*.66
        for s in (-1,1): m.add(dep,rod((s*.6,my,mz),(s*4.6,.4,mz+3.8),.66,8),c,'leg%d'%s,cov=.34,w=1.35,**GUN)
        m.add(dep,box(3.4,1.6,1.6,0,my,mz),c,'gun',**ST)
def shell(m,bone='item',c='shell'): m.add(bone,lathe([(0,3.2),(.9,2.5),(1.65,.8),(1.6,-.8),(.7,-2.2),(.7,-2.8),(1.5,-2.9),(1.5,-4.0),(0,-4.0)],12),c,'item',cov=.33,w=1.6,sh=0); m.add(bone,lathe([(1.7,.5),(1.75,0),(1.7,-.5)],12),'brass','item',w=1.7,cov=.3,sh=0)
def bazooka(m,bone='wpn',l0=-13.5,l1=15.5,r=1.95,c='tube'):
    m.add(bone,rod((0,1.4,l0+.8),(0,1.4,l1-.8),r,14),c,'gun',**{**ST,'cov':.5,'bias':.2}); m.add(bone,lathe([(r,0),(r*1.55,1.4),(r*1.5,1.7),(r,1.6)],16).rx(90).move(0,1.4,l1-1.4),c,'bell',**{**ST,'bias':.25})
    m.add(bone,lathe([(r*1.25,0),(r*1.45,1.2),(r*1.1,2.2)],16).rx(90).move(0,1.4,l0),c,'bell2',**ST); m.add(bone,disc(r*1.15,0).rx(90).move(0,1.4,l1+.4),'dark','bell',flat=0,w=1.4); m.add(bone,disc(r*1.1,0,up=-1).rx(90).move(0,1.4,l0-.02),'dark','bell2',flat=0,w=1.4)
    m.add(bone,box(1.1,2.8,1.4,0,-1.4,-.2),'wood','grip',**W); m.add(bone,box(1.1,2.4,1.3,0,-1.2,5.2),'wood','grip',**W); m.add(bone,box(1.0,2.2,1.4,r+.2,2.0,2.4),'steel','sight',**ST)
def rocket(m,bone='item'): m.add(bone,lathe([(0,3.4),(1.1,1.8),(1.35,.4),(.7,-1.2),(.7,-3.0),(1.4,-3.2),(1.4,-4.6),(0,-4.6)],12).rx(90),'shell','item',cov=.35,w=1.5,sh=0)
def mosin(m,bone='wpn',l=15.2,bay=5.4):
    m.add(bone,extr([(-7.4,-2.7),(-7.2,.3),(-2.6,.8),(-.6,.4),(l-4.6,.55),(l-4.4,-.3),(l-5,-.85),(1.8,-1.0),(-.2,-.7),(-1.6,-1.5),(-4.5,-2.1)],1.6),'nkwood','gun',**W)
    m.add(bone,box(1.3,1.1,4.4,0,.85,1.2),'steel','gun',**ST); m.add(bone,rod((.6,.9,.4),(2.0,.5,.2),.5,6),'steel','gun',**TH); m.add(bone,rod((0,.35,l-5),(0,.35,l),.58,8),'steel','gun',**TH)
    m.add('bay',rod((0,.5,l-.6),(0,.5,l+bay),.42,6),'blade','gun',flat=3,w=1.7,cov=.26,**GUN)
def ppsh(m,bone='wpn',drum=True):
    m.add(bone,extr([(-7.2,-2.8),(-7.0,.2),(-2.6,.8),(4.4,.6),(4.6,-.7),(.8,-1.1),(-1.4,-1.6),(-4.2,-2.2)],1.7),'nkwood','gun',**W); m.add(bone,box(1.6,1.4,4.0,0,.9,1.4),'steel','gun',**ST)
    m.add(bone,rod((0,.4,4.6),(0,.4,11.2),1.05,10),'steel','barrel',**{**TH,'bias':.2})
    for z in (6.2,8.4): m.add(bone,box(2.3,.9,1.0,0,.5,z),'dark','barrel',flat=0,w=1.4,cov=.4,**GUN)
    if drum: m.add(bone,lathe([(0,1.1),(2.6,1.1),(3.0,.7),(3.0,-.7),(2.6,-1.1),(0,-1.1)],18).rx(90).move(0,-3.2,3.2),'nkgun','drum',w=1.15,bias=.2,**GUN)
    else: m.add(bone,extr([(2.4,-.8),(4.2,-.8),(5.6,-5.4),(3.9,-5.8)],1.4),'steel','drum',**ST)
def dp28(m,bone='wpn'):
    m.add(bone,extr([(-8.4,-3.0),(-8.2,.4),(-3.0,.7),(-1.4,-.2),(-3.0,-1.9)],1.9),'nkwood','gun',**W); m.add(bone,box(1.7,2.0,7.6,0,.2,2.0),'steel','gun',**ST); m.add(bone,rod((0,.3,5.6),(0,.3,17.0),.95,8),'steel','gun',**TH); m.add(bone,lathe([(.8,0),(1.3,1.6)],10).rx(90).move(0,.3,16.6),'steel','gun',**TH)
    m.add(bone,lathe([(0,1.0),(3.8,.8),(4.5,.3),(4.5,-.3),(0,-.6)],24).move(0,2.3,2.4),'nkgun','pan',w=1.2,bias=.12,**GUN)
    for s in (-1,1): m.add(bone,rod((s*.5,-.3,14.8),(s*1.6,-1.8,8.4),.5,6),'steel','pod',**TH)
def zb26(m,bone='wpn'):
    m.add(bone,extr([(-8.2,-3.0),(-8.0,.4),(-3.0,.7),(-1.4,-.2),(-3.0,-1.9)],1.9),'nkwood','gun',**W); m.add(bone,box(1.7,2.0,7.6,0,.2,2.0),'steel','gun',**ST); m.add(bone,rod((0,.3,5.6),(0,.3,17.0),.85,8),'steel','gun',**TH); m.add(bone,lathe([(.7,0),(1.3,1.6)],10).rx(90).move(0,.3,16.4),'steel','gun',**TH)
    m.add(bone,extr([(1.6,1.0),(3.6,1.0),(4.4,5.6),(2.4,6.0)],1.4),'steel','mag',w=1.35,cov=.36,bias=.1,**GUN)
    for s in (-1,1): m.add(bone,rod((s*.5,-.3,14.8),(s*1.6,-1.8,8.4),.5,6),'steel','pod',**TH)
def atrifle(m,bone='wpn'):
    m.add(bone,box(2.0,2.2,9.6,0,.4,0),'steel','gun',**ST); m.add(bone,rod((0,.4,4),(0,.4,25.6),.95,8),'steel','barrel',**{**TH,'bias':.2}); m.add(bone,rbox(2.6,2.2,3.2,.4).move(0,.4,26.8),'steel','brake',**{**ST,'bias':.2})
    m.add(bone,rbox(1.9,4.2,2.6,.4).move(0,-.4,-6.4),'nkwood','butt',**W); m.add(bone,box(1.3,2.8,1.4,0,-1.8,-.4),'nkwood','grip',**W); m.add(bone,box(1.6,2.6,3.4,0,-1.4,3.4),'nkgun','mag',**ST)
    for s in (-1,1): m.add(bone,rod((s*.5,-.2,16.6),(s*1.8,-2.2,8.6),.55,6),'steel','pod',**TH)
def enfield(m,bone='wpn'):
    m.add(bone,extr([(-7.6,-2.9),(-7.4,.4),(-2.6,.8),(-.6,.35),(13.0,.6),(13.4,0),(13.0,-.8),(3.6,-1.0),(-.2,-.7),(-1.6,-1.5),(-4.5,-2.2)],1.7),'wood','gun',**W)
    m.add(bone,box(1.4,1.1,4.6,0,.85,1.2),'steel','gun',**ST); m.add(bone,box(1.4,2.0,2.6,0,-1.8,1.9),'steel','gun',**ST); m.add(bone,rod((0,.3,13.2),(0,.3,15.6),.62,8),'steel','gun',**TH); bayonet(m,15.4,.2,5.4)
def owen(m,bone='wpn'):
    m.add(bone,extr([(-7.2,-2.8),(-7.0,.2),(-2.6,.5),(-2.2,-1.0),(-4.4,-2.2)],1.7),'wood','gun',**W); m.add(bone,rod((0,.4,-2),(0,.4,6.4),1.1,10),'steel','gun',**ST); m.add(bone,rod((0,.4,6.4),(0,.4,11.6),.6,8),'steel','gun',**TH)
    m.add(bone,box(1.2,5.0,1.7,0,3.6,2.8),'steel','mag',**ST); m.add(bone,box(1.2,2.6,1.3,0,-1.6,5.4),'wood','grip',**W)
def pistol(m,bone='wpn',c='steel'):
    m.add(bone,box(1.5,1.6,5.4,0,1.1,2.2),c,'gun',**{**ST,'bias':.25}); m.add(bone,box(1.4,2.6,1.7,0,-.4,-.1),'wood','gun',**W)
def bugle(m,bone='bug'):
    m.add(bone,rod((0,0,0),(0,0,7.0),.6,8),'brass','bugle',cov=.32,w=1.5,sh=0,thin=True); m.add(bone,lathe([(.6,0),(.8,2.0),(1.5,3.8),(3.0,5.2),(2.9,5.5),(1.2,4.4)],18).rx(90).move(0,0,6.2),'brass','bugle',cov=.4,w=1.35,sh=0)
    m.add(bone,rod((0,-2.0,1.8),(0,-2.0,6.4),.65,8),'brass','loop',cov=.32,w=1.4,sh=0,thin=True); m.add(bone,rod((0,0,1.4),(0,-2.0,1.8),.6,8),'brass','loop',cov=.32,w=1.4,sh=0,thin=True); m.add(bone,rod((0,-2.0,6.4),(0,0,7.0),.6,8),'brass','loop',cov=.32,w=1.4,sh=0,thin=True)
    m.add(bone,lathe([(.4,0),(1.5,-1.2),(1.3,-4.6),(0,-4.8)],10).move(0,-2.4,4.2),'red','tassel',cov=.35,w=1.4,sh=0)
def stick(m,bone='item'): m.add(bone,cap((0,-3.6,0),(0,1.2,0),.62),'nkwood','item',cov=.3,w=1.5,sh=0,thin=True); m.add(bone,lathe([(0,3.6),(1.5,3.4),(1.55,.9),(0,.7)],12),'gren','item',cov=.36,w=1.5,sh=0,bias=.1)
def shovel(m,bone='wpn'):
    m.add(bone,rod((0,0,-9.0),(0,0,7.2),.72,8),'wood','gun',**TH); m.add(bone,rod((-1.9,0,-9.4),(1.9,0,-9.4),.7,8),'wood','gun',**TH)
    m.add(bone,ell(3.0,.8,3.9,.8,.75).move(0,0,10.4),'steel','blade',w=1.25,cov=.42,bias=.2,**GUN)
def binoculars(m,bone='chest',y=-1.8,z=4.9):
    for s in (-1,1): m.add(bone,lathe([(0,1.7),(1.05,1.6),(1.35,-1.5),(0,-1.6)],12).move(s*1.45,y,z),'dark2','bino',w=1.35,cov=.4)
def satchel(m,c='web',s=1,y=-1.6,mark=None,w=2.6,h=6.0,d=7.2,strap=True,sc=None):
    """옆구리 가방. s=1 왼쪽 엉덩이"""
    m.add('hips',rbox(w,h,d,.3).move(s*7.0,y,-.2),c,'bag%d'%s,w=1.08); m.add('hips',rbox(w+.4,h*.46,d+.3,.35).move(s*7.05,y+h*.28,-.2),c,'bag%d'%s,bias=.25,w=1.1)
    if strap: m.add('chest',band([(-s*3.0,4.6,1.4),(-s*2.0,3.6,3.4),(s*1.6,-1.0,4.9),(s*4.6,-5.0,4.5),(s*6.3,-7.4,2.6)],1.35,.5,[(0,1,.2),(0,.5,1),(0,0,1),(s*.3,0,1),(s,0,.6)]),sc or c,'strap',w=1.2)
def radio(m,c='radio'):
    m.add('pack',rbox(9.4,11.4,5.0,.22).move(0,-.8,-6.6),c,'pack'); m.add('pack',rbox(9.8,1.6,5.4,.3).move(0,2.6,-6.6),c,'pack',flat=1,w=1.1)
    m.add('pack',lathe([(0,.8),(1.5,.7),(1.5,-.2)],12).rx(-90).move(-2.2,-1.6,-9.2),'dark2','pack',flat=0,w=1.3); m.add('pack',box(4.0,2.0,.8,1.6,-1.2,-9.2),'web','pack',flat=2,w=1.3)
    m.add('pack',lathe([(1.0,0),(.95,1.6),(.6,2.0)],10).move(3.2,4.9,-6.6),'dark2','ant',w=1.3,thin=True,cov=.35); m.add('pack',cap((3.2,6.4,-6.6),(5.4,27.0,-9.0),.62,.42,8,3),'steel','ant',cov=.22,w=2.,thin=True,flat=1,sh=0)
def jige(m,load='ammo'):
    """지게와 짐"""
    for s in (-1,1): m.add('pack',cap((s*2.6,9.0,-5.4),(s*4.8,-13.6,-6.6),.95),'jige','jige',w=1.3,cov=.38,thin=True)
    for y,wd in ((5.6,3.0),(-1.0,3.6),(-7.4,4.3)): m.add('pack',rod((-wd,y,-5.8),(wd,y,-5.8),.8,8),'jige','jige',w=1.25,cov=.38,thin=True)
    for s in (-1,1): m.add('pack',cap((s*4.1,-6.4,-6.4),(s*4.4,-4.6,-13.4),.85),'jige','fork',w=1.3,cov=.38,thin=True)
    if load=='ammo':
        m.add('pack',rbox(11.4,5.6,6.2,.18).move(0,-2.8,-10.0),'crate','box1'); m.add('pack',rbox(10.2,5.2,5.6,.18).move(.4,2.8,-9.6),'crate','box2',bias=.06); m.add('pack',rbox(8.4,3.6,5.0,.6).move(-.4,7.2,-9.2),'straw','sack')
        m.add('pack',box(11.6,.9,6.4,0,-2.8,-10.0),'straw','box1',flat=1,w=1.15); m.add('pack',box(10.4,.9,5.8,.4,2.8,-9.6),'straw','box2',flat=1,w=1.15)
def tools(m):
    """공병 등짐: 삽자루가 어깨 위로 솟고 말아 둔 철선이 걸린다"""
    m.add('pack',rbox(8.6,8.4,4.0,.35).move(0,-1.8,-5.8),'web','pack'); m.add('bshv',rod((-2.6,-9.0,-8.8),(3.4,8.4,-8.0),.75,8),'wood','tool',w=1.4,cov=.34,thin=True,sh=0); m.add('bshv',ell(2.6,3.4,.8,.8,.8).rz(-19).move(-4.0,-11.0,-9.0),'steel','tool2',w=1.3,cov=.4,sh=0,bias=.2)
    m.add('bshv',rod((2.2,8.9,-8.0),(4.8,8.0,-8.0),.75,8),'wood','tool',w=1.4,cov=.34,thin=True,sh=0)
    t=[ell(1.0,1.0,1.4).move(0,3.3*cos(radians(a)),3.3*sin(radians(a))).ry(90).move(1.6,-1.6,-8.4) for a in range(0,360,30)]; m.add('pack',join(t),'straw','wire',w=1.2,bias=-.05)
def roll(m,c='blanket',r=1.6):
    """왼쪽 어깨에서 오른쪽 허리로 두른 담요 말이"""
    pts=[(4.4,5.4,-.4),(4.3,4.9,2.4),(2.4,2.2,4.9),(-.6,-1.6,5.9),(-3.8,-5.2,5.3),(-6.4,-7.6,2.4),(-6.6,-8.0,-1.4),(-4.0,-5.6,-5.0),(-.4,-1.6,-6.0),(2.6,2.4,-5.0),(4.2,4.8,-3.0)]
    for a,b in zip(pts,pts[1:]+pts[:1]): m.add('chest',cap(a,b,r,r,10,3),c,'roll',w=1.05)
    for k in (2,4,8): p=np.array(pts[k]); q=np.array(pts[(k+1)%len(pts)]); d=nrm(q-p); m.add('chest',cap(p-d*.35,p+d*.35,r+.25,r+.25,10,3),c,'roll',flat=0,w=1.15)
def bandolier(m,c='web',s=1,n=5):
    """가슴을 가로지르는 탄띠 주머니"""
    m.add('chest',band([(s*4.2,4.6,1.2),(s*2.8,2.8,3.8),(0,-1.0,4.9),(-s*3.4,-5.0,4.8),(-s*5.8,-7.4,2.4)],2.1,.55,[(0,1,.3),(0,.4,1),(0,0,1),(-s*.2,0,1),(-s,0,.6)]),c,'bando',w=1.15)
    for k in range(n): u=k/(n-1); x=s*(3.0-6.8*u); y=3.0-8.6*u; m.add('chest',box(.55,2.3,.5,0,0,0).rz(s*40).move(x,y,5.4-.5*abs(u-.5)),c,'bando',flat=1,w=1.35,cov=.35)
def brassbelt(m,s=1):
    m.add('chest',band([(s*4.2,4.8,-.6),(s*3.6,3.6,3.2),(0,-1.0,5.0),(-s*3.6,-5.2,4.9),(-s*6.0,-7.6,2.0)],2.3,.6,[(0,1,0),(0,.6,1),(0,0,1),(-s*.2,0,1),(-s,0,.6)]),'brass','bbelt',w=1.2)
    for k in range(7): u=k/6; x=s*(3.6-8.0*u); y=3.6-9.4*u; m.add('chest',box(.5,2.5,.5,0,0,0).rz(s*40).move(x,y,5.7-.8*abs(u-.5)),'dark2','bbelt',flat=1,w=1.35,cov=.32)
def crossbelt(m,c='leather',s=1): m.add('chest',band([(-s*3.0,4.8,1.0),(-s*2.0,3.4,3.7),(s*1.4,-1.2,4.9),(s*4.4,-5.2,4.6),(s*6.0,-7.4,2.6)],1.3,.5,[(0,1,.2),(0,.5,1),(0,0,1),(s*.3,0,1),(s,0,.6)]),c,'strap',w=1.25)
def holster(m,s=-1,c='leather'): m.add('hips',rbox(2.0,4.4,2.8,.4).move(s*6.4,.2,.4),c,'holster',w=1.15)
def mapcase(m,s=1,c='leather'): m.add('hips',rbox(1.8,5.0,5.2,.3).move(s*6.9,-1.6,-.4),c,'mapcase',w=1.1); crossbelt(m,c,s)
def armband(m,k='l',c='white',y=-2.6,h=2.6,r=3.25,mark=None):
    m.add('ua'+k,lathe([(r,y+h/2),(r+.12,y),(r-.05,y-h/2)]),c,'arm'+k,w=1.35,flat=3,sh=0)
    if mark: 
        for a in (0,90,180,270): m.add('ua'+k,box(1.3,1.3,.6,0,y,r+.1).rot(ry(a)),mark,'arm'+k,w=1.7,cov=.4,flat=2,sh=0)
