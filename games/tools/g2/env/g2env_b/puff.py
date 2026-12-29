# 연기 결(뭉게뭉게한 잔결) 256×256 타일: R = 짙기, G = 오른쪽에서 받은 빛, B = 위에서 받은 빛. 이음매 없음
from PIL import Image; import numpy as np, sys
G='/work/games/'; N=256; rng=np.random.default_rng(11)
def worley(n,seed):
    r=np.random.default_rng(seed); P=(np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1)+r.uniform(.08,.92,(n,n,2)))/n; y,x=np.mgrid[0:N,0:N]; u=np.stack([(x+.5)/N,(y+.5)/N],-1); c=(u*n).astype(int); best=np.full((N,N),9.)
    for i in (-1,0,1):
        for j in (-1,0,1):
            a=c+np.array([i,j]); p=P[a[...,1]%n,a[...,0]%n]+np.floor(a/n); d=((u-p)**2).sum(-1); best=np.minimum(best,d)
    return np.sqrt(best)*n
def warp(h,ax,ay,k):
    y,x=np.mgrid[0:N,0:N].astype(float); X=(x+ax*k)%N; Y=(y+ay*k)%N; x0=np.floor(X).astype(int); y0=np.floor(Y).astype(int); fx=X-x0; fy=Y-y0; g=lambda a,b: h[b%N,a%N]; return (g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy
bub=lambda n,s: np.roll(np.sqrt(np.clip(1-(worley(n,s)/.82)**2,0,1)),(s*37%N,s*91%N),(0,1))   # 둥근 방울 봉우리
w1=worley(4,71)-.5; w2=worley(4,72)-.5
h=bub(4,1)*1.0; h=np.maximum(h,bub(5,2)*.92); h=h+.50*np.maximum(bub(9,3),bub(8,4)*.9)+.24*np.maximum(bub(17,5),bub(15,6)*.9)+.11*bub(31,7); h=warp(h,w1,w2,9.)
h=(h-h.min())/(h.max()-h.min())
def blur(a,s):
    f=np.fft.fftfreq(N)[:,None]**2+np.fft.fftfreq(N)[None,:]**2; return np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*np.pi**2*s*s*f)).real
hs=blur(h,.9); gx=(np.roll(hs,-1,1)-np.roll(hs,1,1))*N/2; gy=(np.roll(hs,-1,0)-np.roll(hs,1,0))*N/2; k=.17; n=np.sqrt(1+(k*gx)**2+(k*gy)**2); nx=-k*gx/n; ny=k*gy/n   # 그림 아래쪽이 +y 이므로 위쪽 빛은 +gy
ao=np.clip(.5+(hs-blur(h,9))*2.2,0,1); R=np.clip(.10+.62*hs+.28*ao,0,1); lx=np.clip((.5+.62*nx)*(.55+.45*ao),0,1); ly=np.clip((.5+.62*ny)*(.55+.45*ao),0,1)
im=(np.stack([R,lx,ly],-1)*255).round().astype(np.uint8); out=sys.argv[1] if len(sys.argv)>1 else G+'g2/assets/env/fx/g2env_b_puff.webp'; Image.fromarray(im).save(out,quality=72,method=6); print(out,im.reshape(-1,3).mean(0)/255,im.reshape(-1,3).std(0)/255); im2=np.concatenate([np.tile(im[...,c],(2,2)) for c in range(3)],1); Image.fromarray(im2).save(G+'art/g2env_b/w/puff.png')
