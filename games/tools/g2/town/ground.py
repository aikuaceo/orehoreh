# 샘골 땅 그림: Poly Haven(CC0) 땅 사진을 길·마당·논밭·개울 모양에 맞춰 칠한다. 그늘(AO)은 town.py bake 가 만든 두 장을 쓴다.
# 실행: /opt/art/bin/python -I tools/g2/town/ground.py → g2/assets/ui/town/ground.webp, gmask.webp (R 폐허 그늘, G 복구 그늘, B 풀 정도)
import sys,os,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); G=os.path.abspath(HERE+'/../../..')
from land import *
from PIL import Image
from scipy import ndimage as nd
PX=16; W,Hh=int((X1-X0)*PX),int((Z1-Z0)*PX); PH=G+'/art/g2ui/ph/'; rng=np.random.default_rng(12); print(W,Hh)
zz,xx=np.mgrid[0:Hh,0:W]; x=X0+(xx+.5)/PX; z=Z0+(zz+.5)/PX
def tile(n,m,rot=0):  # n 사진을 m 미터마다 되풀이. 두 크기를 섞어 되풀이가 안 보이게
    im=Image.open(f'{PH}{n}_diff_1k.jpg').convert('RGB'); s=int(m*PX); a=np.asarray(im.resize((s,s),Image.LANCZOS),float)/255; b=np.asarray(im.resize((int(s*1.63),)*2,Image.LANCZOS).rotate(90),float)/255; ra=a[np.arange(Hh)[:,None]%s,np.arange(W)[None]%s]; sb=b.shape[0]; rb=b[np.arange(Hh)[:,None]%sb,np.arange(W)[None]%sb]; k=ss(-.5,.5,ns(9,3,hash(n)%99))[...,None]; return ra*(1-k)+rb*k
def ns(c,o=4,seed=0):  # 노이즈: 한 칸 c 미터
    r=np.random.default_rng(seed); a=np.zeros((Hh,W)); am=1
    for i in range(o):
        q=max(1.0,c*PX); gh,gw=int(Hh/q)+4,int(W/q)+4; g=r.normal(size=(gh,gw)); a+=am*nd.map_coordinates(g,[zz/q+1,xx/q+1],order=1 if q<6 else 3); c/=2; am*=.55
    return (a-a.mean())/a.std()
hx=lambda s:np.array([int(s[i:i+2],16) for i in (1,3,5)],float)/255
def recol(a,cs,lo=2,hi=98,keep=.35): l=a@np.array([.3,.59,.11]); p,q=np.percentile(l,[lo,hi]); t=np.clip((l-p)/(q-p),0,1)*(len(cs)-1); i=np.minimum(t.astype(int),len(cs)-2); f=(t-i)[...,None]; c=np.array([hx(s) for s in cs]); r=c[i]*(1-f)+c[i+1]*f; return r*(1-keep)+a*keep*(r.mean()/a.mean())
mix=lambda a,b,k:a*(1-k[...,None])+b*k[...,None]
n1,n2,n3=ns(7,5,1),ns(2.2,4,2),ns(.6,3,3)
grass=recol(tile('leafy_grass',5.2),['#54602b','#6f7b38','#8d9348','#b0ab62']); grass2=recol(tile('sparse_grass',4.6),['#4c5a2c','#6b7a3a','#93954c','#bfa95e'],keep=.15); g=mix(grass,grass2,ss(-.6,.9,n1)); g=mix(g,g*np.array([1.16,1.02,.72]),ss(.2,1.6,ns(11,3,5)))
dirt=recol(tile('brown_mud_dry',4.4),['#6f5637','#957650','#b39466','#cfb489'],keep=.45); path=recol(tile('dirt_floor',5.0),['#977a54','#b8996e','#ccb084','#dfc79d'],keep=.2); peb=recol(tile('rocky_gravel',3.2),['#58544a','#80796a','#a39b89','#c9c1ad'],keep=.1); soil=recol(tile('farm_soil',4.0),['#4a3620','#63492c','#7c5e3c','#94744c'],keep=.2)
out=g.copy(); gr=np.ones((Hh,W))
def lay(col,k,gk=None):  # k 0~1
    global out,gr; out=mix(out,col,k); gr=gr*(1-k)
# 산자락: 짙은 솔숲 바닥
hh=H(x,z); hill=ss(34.5,40,np.abs(x))*ss(64,46,z)+ss(-67,-75,z); hill=np.clip(hill+np.exp(-(((x+22)/12)**2+((z+63)/12)**2)**2)*.45,0,1); out=mix(out,recol(tile('leafy_grass',5.2),['#3b4526','#515a2e','#6d6a38','#8a7a44']),hill*ss(-1.6,.6,n2+.8))
# 마당: 집터마다 다진 흙(가장자리는 들쭉날쭉)
YARD=dict(well=(5.2,4.6,.9),homes1=(14.2,8.4,.92),market=(11.6,9.2,1),clinic=(8.4,6.2,.85),school=(14.4,9.4,.96),homes2=(11.4,8.6,.95),mill=(6.4,4.6,.85),smith=(7.4,5.8,.92),station=(13,7.2,.9),tree=(7.4,6.4,.72),bell=(3.4,3.4,.8))
for k,(hw,hd,a) in YARD.items(): bx,bz=BL[k][:2]; d=np.hypot(np.maximum(np.abs(x-bx)-hw+2.4,0),np.maximum(np.abs(z-bz)-hd+2.4,0))-2.4; e=ss(.7,-1.0,d+n2*.5+n3*.25); c=mix(dirt,path,np.clip(.55+.4*n1,0,1)); lay(c*(1+.05*n2)[...,None],e*a)
# 길: 다진 바닥 + 바퀴 자국
for w,P in ROADL:
    d=distline(P[::2],x,z); e=ss(.45,-.55,d-w+n2*.28+n3*.18); c=mix(path,dirt,np.clip(.35+.3*n1,0,1)); rut=np.exp(-((d-w*.42)/.17)**2)*(w>1.8); c=c*(1-.20*rut)[...,None]*(1+.05*np.exp(-(d/.35)**2))[...,None]; lay(c,e)
# 논밭: 흙 이랑과 논둑
sys.path.insert(0,HERE); F=[(27,27.5,17,6.6,8),(25.5,19.3,12.5,3.2,4),(-37.5,21.5,8,7,9),(33,-2.6,12,3.4,4),(-37,-3,7,10,12),(-37,-16,7,8,10),(33,-29,11,12,14),(-4.5,-32.5,5.5,8,10),(34,-40.5,9,6,7),(-37,53,8,16,18),(-8,28.6,9,3.6,5)]
for (cx,cz,w,d,r) in F: q=np.maximum(np.abs(x-cx)-w/2-.35,np.abs(z-cz)-d/2-.35); e=ss(.25,-.2,q+n3*.07); row=.5+.5*np.cos((z-(cz-d/2))/d*r*2*math.pi); lay(soil*(1-.30*row)[...,None],e*.96); b=np.exp(-((q-.55)/.30)**2); out=mix(out,g*np.array([1.02,1.04,.84]),b*.85); gr=np.maximum(gr,b*.8)
# 개울: 젖은 모래와 자갈
d=np.abs(z-sz(x))/np.sqrt(1.11); hw=2.7+.5*np.sin(x*.23+.4); lay(peb*(1+.10*n2)[...,None],ss(1.7,.6,d-hw+n2*.45+n3*.3)); deep=ss(.6,-1.6,d-hw+n2*.2); out=mix(out,peb*np.array([.50,.56,.52]),deep*.8)
# 철길 자갈
d=raild(x,z); lay(peb*np.array([.86,.82,.80]),ss(.4,-.5,d-1.9+n3*.22)*.96); out=out*(1-.10*ss(1.2,.2,d))[...,None]
# 학교 운동장, 장터 바닥
bx,bz=BL['school'][:2]; q=np.maximum(np.abs(x-bx)-12.6,np.abs(z-(bz+3.9))-4.4); lay(path*np.array([1.05,1.02,.97]),ss(.8,-.8,q+n2*.35)*.75)
# 큰 얼룩, 떨어진 잎, 햇빛 닿는 결
out*=(1+.055*n1+.035*n2)[...,None]; spk=(rng.random((Hh,W))>.9972)&(gr>.4); spk=nd.gaussian_filter(spk.astype(float),.7)*2.2; out=mix(out,np.array(hx('#c98f36'))*np.ones(3),np.clip(spk,0,1)*.8); out=np.clip(out,0,1)
def ao(n):
    f=f'{G}/art/g2ui/town/ao_{n}.png'
    if not os.path.exists(f): return np.ones((Hh//2,W//2))
    a=np.asarray(Image.open(f).convert('F')); a=a/a.max()  # 정사영 그림: 세로 160m = 1600px, 가로 92m=920px
    a=nd.gaussian_filter(a,.8); return nd.zoom(a,(Hh/2/a.shape[0],W/2/a.shape[1]),order=1)[:Hh//2,:W//2]
import json
ru=ao('ruin'); fc=G+'/art/g2ui/town/craters.json'; hx2,hz2=x[::2,::2][:Hh//2,:W//2],z[::2,::2][:Hh//2,:W//2]; nn=n2[::2,::2][:Hh//2,:W//2]
for (cx,cz,r) in (json.load(open(fc)) if os.path.exists(fc) else []): dd=np.hypot(hx2-cx,hz2-cz)/r+nn*.10; ru=ru*(1-.70*np.exp(-(dd/.72)**4))*(1-.26*np.exp(-(dd/1.55)**2))
OUT=G+'/g2/assets/ui/town/'; Image.fromarray((out*255+.5).astype('uint8')).save(OUT+'ground.webp',quality=80,method=6)
sm=lambda a:nd.zoom(a,.5,order=1)[:Hh//2,:W//2]; Image.fromarray((np.clip(np.dstack([ru,ao('built'),sm(gr)]),0,1)*255+.5).astype('uint8')).save(OUT+'gmask.webp',quality=82,method=6)
Image.fromarray((out*255).astype('uint8')).resize((W//2,Hh//2)).save(G+'/art/g2ui/shots/ground.jpg',quality=88); print({f:os.path.getsize(OUT+f)//1024 for f in ('ground.webp','gmask.webp')})
