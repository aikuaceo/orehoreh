# 잎 뭉치 그림(네 칸: 넓은잎, 솔잎, 벼·풀 포기, 채소·들꽃 포기). 왼쪽 반=색, 오른쪽 반=모양. → g2/assets/ui/town/leaf.webp
import os,math,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
G=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..'); N=256; S=4; Z=N*S; R=np.random.default_rng(4)
def cell(): return Image.new('L',(Z,Z),0),Image.new('L',(Z,Z),0)
def leaf(dc,dm,x,y,a,L,w,v,rib=True):  # 끝이 뾰족한 잎 하나
    n=14; P=[]; ca,sa=math.cos(a),math.sin(a)
    for s in (1,-1):
        for i in (range(n+1) if s>0 else range(n,-1,-1)): t=i/n; q=s*w*math.sin(math.pi*t**.8)*(1-.25*t); P.append((x+ca*L*t-sa*q,y+sa*L*t+ca*q))
    dm.polygon(P,fill=255); dc.polygon(P,fill=int(255*min(1,v)))
    half=[(x,y)]+P[:n+1]; dc.polygon(half,fill=int(255*min(1,v*.86)))
    if rib: dc.line([(x,y),(x+ca*L*.95,y+sa*L*.95)],fill=int(255*min(1,v*1.16)),width=max(1,int(w*.13)))
def fin(im,m): return [np.asarray(q.resize((N,N),Image.LANCZOS),float)/255 for q in (im,m)]
out=[]
c,m=cell(); dc,dm=ImageDraw.Draw(c),ImageDraw.Draw(m)  # 0 넓은잎
tw=[]
for i in range(30): k=i/30; r=Z*.36*(1-k)**.55*R.uniform(.45,1); a=R.uniform(0,6.283); tw.append((k,Z/2+math.cos(a)*r,Z/2+math.sin(a)*r,a+R.uniform(-.7,.7)))
for k,x,y,a in tw:  # 잔가지마다 작은 잎 열한 장
    L0=Z*R.uniform(.11,.16); n=11
    for j in range(n):
        t=j/(n-1); s=1 if j%2 else -1; bx=x+math.cos(a)*L0*(t-.35); by=y+math.sin(a)*L0*(t-.35); b=a+(s*R.uniform(.55,1.15) if j<n-1 else 0); leaf(dc,dm,bx,by,b,Z*R.uniform(.052,.082)*(1.12-.35*t),Z*R.uniform(.0155,.0225),(.30+.62*k)*R.uniform(.78,1.14),rib=k>.45)
out.append(fin(c,m)); c,m=cell(); dc,dm=ImageDraw.Draw(c),ImageDraw.Draw(m)  # 1 솔잎
for i in range(58):
    k=i/58; a=R.uniform(0,6.283); r=Z*.37*(1-k)**.45*R.uniform(.2,1); x,y=Z/2+math.cos(a)*r,Z/2+math.sin(a)*r*.8
    for j in range(24): b=a+R.uniform(-1.3,1.3); L=Z*R.uniform(.08,.14); v=int(255*(.36+.56*k)*R.uniform(.8,1.12)); p=[(x,y),(x+math.cos(b)*L*.6,y+math.sin(b)*L*.6),(x+math.cos(b)*L,y+math.sin(b)*L+Z*.01)]; dc.line(p,fill=min(255,v),width=S*2); dm.line(p,fill=255,width=S*2)
out.append(fin(c,m)); c,m=cell(); dc,dm=ImageDraw.Draw(c),ImageDraw.Draw(m)  # 2 벼·풀 포기 (아래 가운데에서 솟음)
for i in range(88):
    k=i/88; x0=Z*(.5+R.uniform(-.27,.27)); h=Z*R.uniform(.45,.93)*(1-.35*abs(x0/Z-.5)/.27); b=(x0/Z-.5)*Z*R.uniform(.4,1.1)+R.uniform(-.08,.08)*Z; P=[(x0+b*t*t,Z-h*t*(1-.13*t*t)) for t in np.linspace(0,1,9)]; v=.38+.52*k*R.uniform(.8,1.1)
    for q in range(8): t=q/8; w=max(2,int(S*(3.1-2.4*t))); f=min(255,int(255*v*(.62+.48*t))); dc.line(P[q:q+2],fill=f,width=w); dm.line(P[q:q+2],fill=255,width=w)
    if i%5==0:  # 이삭
        for q in range(9): t=.80+q*.024; x=x0+b*t*t+R.uniform(-3,3)*S; y=Z-h*t*(1-.13*t*t); dc.ellipse([x-5*S*.7,y-4*S*.7,x+5*S*.7,y+4*S*.7],fill=min(255,int(255*v*1.18))); dm.ellipse([x-5*S*.7,y-4*S*.7,x+5*S*.7,y+4*S*.7],fill=255)
out.append(fin(c,m)); c,m=cell(); dc,dm=ImageDraw.Draw(c),ImageDraw.Draw(m)  # 3 채소·들꽃 포기
for i in range(22): k=i/22; a=-math.pi/2+(R.uniform(-1.45,1.45))*(1-.45*k); leaf(dc,dm,Z*(.5+R.uniform(-.05,.05)),Z*.97,a,Z*R.uniform(.55,.86)*(1-.32*k),Z*R.uniform(.075,.115),.40+.50*k*R.uniform(.9,1.1))
out.append(fin(c,m))
C=np.zeros((2*N,2*N)); M=np.zeros((2*N,2*N))
for i,(a,b) in enumerate(out):
    b=np.clip(b,0,1); w=nd.gaussian_filter(b,3)+1e-4; fillc=nd.gaussian_filter(a*b,3)/w; mean=(a*b).sum()/b.sum(); far=(nd.gaussian_filter(a*b,24)+mean*.03)/(nd.gaussian_filter(b,24)+.03); q=np.where(w>.02,fillc,far); a=np.where(b>.5,a/np.maximum(b,.5),q); y,x=(i//2)*N,(i%2)*N; e=np.ones((N,N)); e[:3]=e[:,:3]=e[:,-3:]=0; C[y:y+N,x:x+N]=a; M[y:y+N,x:x+N]=b*(e if i in(2,3) else e*np.r_[np.ones(N-3),np.zeros(3)][:,None])
C=np.clip(C/np.percentile(C[M>.5],92)*.88,0,1); Image.fromarray((np.hstack([C,M])*255+.5).astype('uint8')).convert('RGB').save(G+'/g2/assets/ui/town/leaf.webp',quality=86,method=6); Image.fromarray((np.hstack([C*M+.1*(1-M),M])*255).astype('uint8')).save(G+'/art/g2ui/shots/leaf.png'); print(os.path.getsize(G+'/g2/assets/ui/town/leaf.webp')//1024,'KB',[round(b.mean(),2) for a,b in out])
