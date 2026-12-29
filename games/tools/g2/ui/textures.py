# 화면 재질 만들기(직접 계산): 웨빙 띠, 군용 천, 칠한 철판, 누런 종이, 먼지 테두리, 필름 결
# 실행: /opt/art/bin/python -I tools/g2/ui/textures.py
import numpy as np, os
from PIL import Image, ImageFilter
from scipy import ndimage as nd
OUT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../../g2/assets/ui/tex')); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(1950)
def hexc(s): return np.array([int(s[i:i+2],16) for i in (1,3,5)],float)/255
def tnoise(n,beta=1.8,seed=0,shape=None): # 이어 붙는 잡음(주파수 영역)
    h,w=shape or (n,n); r=np.random.default_rng(seed); f=np.fft.fft2(r.normal(size=(h,w))); fy=np.fft.fftfreq(h)[:,None]; fx=np.fft.fftfreq(w)[None]; k=np.sqrt(fx*fx+fy*fy); k[0,0]=1; g=np.real(np.fft.ifft2(f/k**(beta/2+.0))); g-=g.mean(); return g/g.std()
def save(a,name,q=82,mode='RGB'):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8),mode); p=f'{OUT}/{name}'; im.save(p,quality=q,method=6) if name.endswith('webp') else im.save(p,optimize=True); print(name,im.size,os.path.getsize(p)//1024,'KB')
def shade(h,ax=1.0,ay=1.0): # 왼쪽 위에서 오는 빛
    gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0); return -(gx*ax+gy*ay)

# 1) 웨빙: 가로로 긴 면 띠. 가는 골이 길이 방향으로 나고, 능직 무늬가 아주 옅게 비친다
W,H=360,180; y,x=np.mgrid[0:H,0:W].astype(float)
p=6.0; L=12.0; row=np.floor(y/p); off=(row%3)*L/3; u=((x+off)%L)/L; v=(y%p)/p
bump=(.62+.38*np.sin(np.pi*u)**.8)*np.sin(np.pi*v)**.7; bump=nd.gaussian_filter(bump,.75,mode='wrap'); fib=nd.gaussian_filter(rng.normal(size=(H,W)),(0.7,3.0),mode='wrap'); fib/=fib.std()
lit=shade(bump,.35,.8); lo=tnoise(0,2.0,3,(H,W)); md=tnoise(0,1.0,4,(H,W))
base=hexc('#777050'); dark=hexc('#3a3625'); hi=hexc('#a59c75')
c=dark+(base-dark)*np.clip(.25+bump*.95,0,1)[...,None]; c=c+(hi-base)*np.clip(lit*.9,0,1)[...,None]; c*=(1+.045*lo+.03*fib+.02*md)[...,None]; c-=np.clip(-lit,0,1)[...,None]*.09
save(c,'webbing.webp',78)

# 2) 군용 천(배경): 아주 잔잔한 평직, 짙은 청회색
n=240; y,x=np.mgrid[0:n,0:n].astype(float); p=5.0; a=((np.floor(x/p)+np.floor(y/p))%2); u=(x%p)/p; v=(y%p)/p
b=np.where(a>0,np.sin(np.pi*u)*.8+.2*np.sin(np.pi*v),np.sin(np.pi*v)*.8+.2*np.sin(np.pi*u)); lo=tnoise(n,2.4,5); f=nd.gaussian_filter(rng.normal(size=(n,n)),1.1,mode='wrap'); f/=f.std()
g=.62+.38*b; c=hexc('#1b2629')*(g*(1+.10*lo+.05*f))[...,None]*1.12; save(c,'canvas.webp',72)

# 3) 칠한 철판: 회청색 페인트, 가는 긁힘
n=512; lo=tnoise(n,2.6,7); mid=tnoise(n,1.2,8); fine=nd.gaussian_filter(rng.normal(size=(n,n)),.7,mode='wrap'); fine/=fine.std()
h=np.zeros((n,n)); sc=np.zeros((n,n))
for i in range(90):
    x0,y0=rng.uniform(0,n,2); ang=rng.normal(.35,.28)+(np.pi/2 if rng.random()<.18 else 0); ln=rng.uniform(1,8)**2*1.6+10; s=rng.uniform(.2,1)**1.6; t=np.arange(0,ln,.35); bend=rng.normal(0,.0006); xs=(x0+np.cos(ang+bend*t)*t)%n; ys=(y0+np.sin(ang+bend*t)*t)%n; fade=np.sin(np.pi*t/ln)**.5
    np.maximum.at(sc,(ys.astype(int),xs.astype(int)),s*fade)
sc=nd.gaussian_filter(sc,.55,mode='wrap')*1.7
orange=nd.gaussian_filter(rng.normal(size=(n,n)),2.2,mode='wrap'); orange/=orange.std(); rel=shade(orange,.5,.8)
c=hexc('#2a383d')*(1+.075*lo+.02*mid+.018*fine+.05*rel)[...,None]; c=c+(hexc('#9fb0b2')-c)*np.clip(sc,0,1)[...,None]*.30; c-=np.roll(sc,(1,1),(0,1))[...,None]*.05
save(c,'steel.webp',80)

# 4) 종이: 누런 갱지, 섬유와 얼룩
n=512; lo=tnoise(n,2.8,11); mid=tnoise(n,1.6,12); fine=nd.gaussian_filter(rng.normal(size=(n,n)),.6,mode='wrap'); fine/=fine.std(); fb=np.zeros((n,n))
for i in range(420):
    x0,y0=rng.uniform(0,n,2); ang=rng.uniform(0,np.pi); ln=rng.uniform(5,26); t=np.arange(0,ln,.4); b=rng.normal(0,.03); xs=(x0+np.cos(ang+b*t)*t)%n; ys=(y0+np.sin(ang+b*t)*t)%n; np.add.at(fb,(ys.astype(int),xs.astype(int)),rng.choice([-1,1])*rng.uniform(.2,.7))
fb=nd.gaussian_filter(fb,.7,mode='wrap')
c=hexc('#d5ccb0')*(1+.022*lo+.014*mid+.016*fine)[...,None]+fb[...,None]*np.array([.05,.045,.03]); st=np.clip(lo-1.3,0,2)[...,None]; c-=st*np.array([.010,.022,.045]); save(c,'paper.webp',82)

# 5) 필름 결(반복)
n=160; g=nd.gaussian_filter(rng.normal(size=(n,n)),.55,mode='wrap'); g/=g.std(); a=np.zeros((n,n,4)); a[...,:3]=(g>0)[...,None]*1.0; a[...,3]=np.clip(np.abs(g)*.045,0,.16)
im=Image.fromarray((a*255).astype(np.uint8),'RGBA'); im.save(f'{OUT}/grain.webp',quality=60,method=6); print('grain',os.path.getsize(f'{OUT}/grain.webp')//1024)

# 6) 다칠 때: 화면 가장자리에 튀는 흙먼지(피는 쓰지 않는다). 알파 그림
W,H=520,1126; y,x=np.mgrid[0:H,0:W].astype(float); nx=(x/W-.5)*2; ny=(y/H-.5)*2; r=np.sqrt((nx*1.02)**2.6*(np.sign(nx)**2) if False else (np.abs(nx)**3.2+np.abs(ny)**4.2))
n1=nd.zoom(rng.normal(size=(28,14)),(H/28,W/14),order=3)[:H,:W]; n2=nd.zoom(rng.normal(size=(110,52)),(H/110,W/52),order=3)[:H,:W]; n3=nd.gaussian_filter(rng.normal(size=(H,W)),1.4); n3/=n3.std()
m=np.clip((r-.62+.16*n1+.07*n2)/.75,0,1)**1.35; sp=np.zeros((H,W))
for i in range(1500):
    a=rng.uniform(0,2*np.pi); k=1-abs(rng.normal(0,.20)); px=W/2+np.cos(a)*W*.56*k**.5*1.02; py=H/2+np.sin(a)*H*.55*k**.5; s=rng.pareto(2.2)*1.1+.6; s=min(s,9)
    x0,x1=int(px-s*2),int(px+s*2)+1; y0,y1=int(py-s*2),int(py+s*2)+1
    if x0<0 or y0<0 or x1>=W or y1>=H: continue
    yy,xx=np.mgrid[y0:y1,x0:x1]; th=rng.uniform(0,3.14); dx=xx-px; dy=yy-py; e=(dx*np.cos(th)+dy*np.sin(th))**2/(s*1.5)**2+(-dx*np.sin(th)+dy*np.cos(th))**2/(s*.8)**2; sp[y0:y1,x0:x1]=np.maximum(sp[y0:y1,x0:x1],np.clip(1.25-e,0,1)*rng.uniform(.4,.95))
al=np.clip(m*(.78+.10*n3)+sp*.85,0,1)*.96; col=np.where(sp[...,None]>.25,hexc('#241d14'),hexc('#4b4131')*(1+.14*n2+.06*n3)[...,None]); im=np.dstack([np.clip(col,0,1),al])
Image.fromarray((im*255).astype(np.uint8),'RGBA').save(f'{OUT}/dirt.webp',quality=62,method=6); print('dirt',os.path.getsize(f'{OUT}/dirt.webp')//1024)
