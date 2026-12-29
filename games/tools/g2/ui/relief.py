# 작전 지도 바탕: korea.js 의 산줄기·강·해안선으로 땅 높이를 계산하고 빛을 비춰 입체 지도(모래판 느낌)를 만든다
# 실행: /opt/art/bin/python -I tools/g2/ui/relief.py  → g2/assets/ui/map/relief.webp + 크기 정보는 js/ui/map.js 의 BOX 와 같아야 한다
import json,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
G=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..')); K=json.load(open(G+'/art/g2ui/korea.json')); OUT=G+'/g2/assets/ui/map'; os.makedirs(OUT,exist_ok=True)
BOX=dict(w=123.6,e=132.1,s=32.9,n=43.3); W=1800; R=np.pi/180
merc=lambda la:np.log(np.tan(np.pi/4+np.asarray(la)*R/2))/R
k=W/(BOX['e']-BOX['w']); H=int(round((merc(BOX['n'])-merc(BOX['s']))*k)); print('size',W,H)
S=1; px=lambda lon,lat:((lon-BOX['w'])*k,(merc(BOX['n'])-merc(lat))*k)
rng=np.random.default_rng(625)
def poly(rings,w=W,h=H,ss=2):
    im=Image.new('L',(w*ss,h*ss),0); d=ImageDraw.Draw(im)
    for r in rings: d.polygon([(x*ss*w/W,y*ss*h/H) for x,y in (px(a,b) for a,b in r)],fill=255)
    return np.asarray(im.resize((w,h),Image.LANCZOS),float)/255
def lines(ls,wd=1,w=W,h=H):
    im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im)
    for l in ls: d.line([(x*w/W,y*h/H) for x,y in (px(a,b) for a,b in l)],fill=255,width=wd,joint='curve')
    return np.asarray(im)>0
land=poly([c['ring'] if 'ring' in c else c['line'] for c in K['coast'] if c['kind']!='neighbor']); neigh=poly([c.get('ring') or c['line'] for c in K['coast'] if c['kind']=='neighbor'])
al=np.clip(land+neigh,0,1); m=al>.5
def fbm(o0,oct,pers=.5,ridged=False,seed=0):
    r=np.random.default_rng(seed); a=np.zeros((H,W)); amp=1; tot=0; f=o0
    for i in range(oct):
        gh,gw=int(H/W*f)+3,int(f)+3; g=nd.zoom(r.normal(size=(gh,gw)),(H/(gh-2),W/(gw-2)),order=3)[:H,:W]; g=g/ (g.std()+1e-9)
        a+=amp*((1-np.abs(g)*1.15) if ridged else g); tot+=amp; amp*=pers; f*=2
    return a/tot
# 물결치듯 비튼 좌표(산줄기가 자연스럽게 갈라지도록)
wx=fbm(9,4,.55,seed=1)*11; wy=fbm(9,4,.55,seed=2)*11
# 큰 산줄기: 거리와 높이로 바탕 높이를 만든다. 가까운 능선일수록 강하게
base=np.zeros((H,W)); wsum=np.zeros((H,W))+1e-6
for r in K['ridges']:
    d=nd.distance_transform_edt(~lines([r['line']],1)); h=r['height']; s=26+h*.030; g=np.exp(-(d/s)**1.25); base=np.maximum(base,h*g); wsum+=g
base=nd.gaussian_filter(base,5)
# 개마고원과 북부는 전체가 높다, 서쪽 평야는 낮다
yy,xx=np.mgrid[0:H,0:W]; lon=BOX['w']+xx/k; latm=merc(BOX['n'])-yy/k; lat=(2*np.arctan(np.exp(latm*R))-np.pi/2)/R
kae=np.exp(-(((lon-127.6)/1.35)**2+((lat-41.05)/.75)**2)); base=np.maximum(base,1050*kae**.8); east=np.clip((lon-126.7)/1.6,0,1)*np.clip((39.6-lat)/1.2,0,1)*np.clip((lat-35.1)/.6,0,1); base+=170*east; base+=90
neighborH=420+260*fbm(7,3,seed=9); base=np.where(neigh>land,neighborH,base)
warp=lambda a:nd.map_coordinates(a,[np.clip(yy+wy,0,H-1),np.clip(xx+wx,0,W-1)],order=1)
rid=warp(fbm(34,6,.56,True,seed=4)); rid2=warp(fbm(80,5,.55,True,seed=5)); fine=fbm(120,4,.6,seed=6)
h=base*(.52+.60*np.clip(rid,-.4,1)+.26*np.clip(rid2,-.5,1))+18*fine*np.clip(base/350,.15,1.3)
# 강: 골짜기를 판다
for rk,wv,dep in ((1,20,.93),(2,12,.85),(3,8,.7)):
    d=nd.distance_transform_edt(~lines([r['line'] for r in K['rivers'] if r['rank']==rk],1)); g=np.exp(-(d/wv)**1.6); h=h*(1-dep*g)
dc=nd.distance_transform_edt(m); h*=np.clip(dc/16,0,1)**.7; h=np.where(m,np.maximum(h,2),0); h=nd.gaussian_filter(h,.8)
# 빛: 왼쪽 위 낮은 해 + 여러 크기의 그늘
def hill(z,az=315,alt=36,zf=1.0):
    gy,gx=np.gradient(z*zf); sl=np.arctan(np.hypot(gx,gy)); asp=np.arctan2(-gx,gy); a=np.radians(az); al_=np.radians(alt); return np.sin(al_)*np.cos(sl)+np.cos(al_)*np.sin(sl)*np.cos(a-asp)
z=h*.021; s1=hill(z,318,34,1.25); s2=hill(nd.gaussian_filter(z,3),318,30,2.3); s3=hill(nd.gaussian_filter(z,9),300,30,3.6); sh=.46*s1+.34*s2+.20*s3; sh=(sh-sh[m].mean())/sh[m].std()
ao=nd.gaussian_filter(h,14)-h; ao=np.clip(ao/320,-.6,1)
hx=lambda s:np.array([int(s[i:i+2],16) for i in (1,3,5)],float)/255
def ramp(t,cs): t=np.clip(t,0,1)*(len(cs)-1); i=np.minimum(t.astype(int),len(cs)-2); f=(t-i)[...,None]; cs=np.array([hx(c) for c in cs]); return cs[i]*(1-f)+cs[i+1]*f
col=ramp((h/1500)**.62,['#5d6858','#6a705b','#7b7a61','#8b866c','#9a9582','#b3b1a3']); col=col*(1+.30*np.tanh(sh*.75))[...,None]; col*=(1-.42*np.clip(ao,0,1))[...,None]; col+=(np.clip(sh-1.1,0,2)[...,None]*np.array([.085,.080,.060]))
grain=nd.gaussian_filter(rng.normal(size=(H,W)),.7); col*=(1+.022*grain/grain.std())[...,None]
# 이웃 나라는 가라앉힌다
nb=np.clip(neigh-land,0,1)[...,None]; g_=col.mean(-1,keepdims=True); col=col*(1-nb)+(g_*.52*np.array([.80,.92,.96])+.02)*nb
# 바다: 해안에서 멀수록 깊다. 얕은 띠 세 줄
ds=nd.distance_transform_edt(~m); depth=1-np.exp(-ds/90); wn=fbm(20,5,.5,seed=12); sea=ramp(depth*.9+.03*wn,['#39525a','#2a4049','#1d3038','#16252c','#121f25']); ring=np.zeros((H,W))
for i,(r0,a) in enumerate(((7,.20),(17,.12),(31,.07))): ring+=a*np.exp(-((ds-r0-wn*1.6)/1.5)**2)
sea+=ring[...,None]*np.array([.75,.95,1.0])*.55; sea*=(1+.03*wn)[...,None]; shd=nd.gaussian_filter(nd.shift(al,(5,5),order=1),4.5); sea*=(1-.38*shd)[...,None]
# 강물
rv=np.zeros((H,W))
for rk,wd,a in ((3,1,.38),(2,2,.55),(1,3,.80)): rv=np.maximum(rv,nd.gaussian_filter(lines([r['line'] for r in K['rivers'] if r['rank']==rk],wd).astype(float),.8)*a)
lk=poly([l.get('ring') or l['line'] for l in K['lakes']]) if K['lakes'] else 0; rv=np.clip(np.maximum(rv,lk*.9),0,1)*(land>.5)
col=col*(1-rv[...,None])+hx('#35525d')*rv[...,None]
edge=np.clip(1-np.abs(nd.distance_transform_edt(m)-1.0)/1.6,0,1)*m; col=col*(1+.34*edge[...,None])
out=sea*(1-al[...,None])+col*al[...,None]; out=np.clip(out,0,1)**.96
ev=np.minimum(np.minimum(xx,W-1-xx)/210,np.minimum(yy,H-1-yy)/150); ev=np.clip(ev+.10*wn*np.clip(1-ev,0,1),0,1); ev=ev*ev*(3-2*ev); out=hx('#14222a')*(1-ev[...,None])+out*ev[...,None]  # 가장자리는 바탕 바다색으로 스며든다
im=Image.fromarray((out*255+.5).astype(np.uint8)); im.save(OUT+'/relief.webp',quality=74,method=6); im.resize((W//2,H//2),Image.LANCZOS).save(G+'/art/g2ui/shots/relief.png'); print(os.path.getsize(OUT+'/relief.webp')//1024,'KB')
im.crop((560,900,1360,1700)).save(G+'/art/g2ui/shots/relief_c.png')
