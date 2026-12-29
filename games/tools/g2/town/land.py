# 샘골의 땅: 높이, 개울, 길. town.py 와 ground.py 가 같이 쓴다
import math,numpy as np
X0,X1,Z0,Z1=-46.,46.,-92.,68.
def sz(x): x=np.asarray(x,float); return 19.5-.33*x+2.2*np.sin(x*.085+.6)          # 개울 가운데(z)
def base(z): z=np.asarray(z,float); return .048*np.clip(40-z,-6,200)
def wl(x): return base(sz(x))-.95                                                     # 물 높이
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
BL={ # id:(x,z,회전,반너비,반깊이)
 'well':(15.5,36.5,0,5.2,5.0),'homes1':(-17.5,45.5,0,15,11.5),'market':(4.5,-6.5,0,12,9.5),'clinic':(26,-15.5,-.12,9.5,7),'school':(-20.5,-30.5,0,15,10.5),'homes2':(26,49.5,0,12.5,10),
 'mill':(24.5,5.4,0,7,5.4),'bridge':(2,20.2,0,4,7),'smith':(-25,10,.18,8,6.5),'station':(17,-43.5,0,13,8),'tree':(-15,-6.5,0,9,7.5),'bell':(-22,-62,0,9,9)}
PADS=[('homes1',14,10),('homes2',11.5,9),('market',11,8.5),('clinic',8.5,6),('school',14,9.5),('station',12.5,7.5),('smith',7,5.5),('tree',7,6),('mill',6,3.6),('well',4,4)]
def H0(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float); y=base(z)+.12*np.sin(x*.21+1)*np.sin(z*.17)+.08*np.sin(x*.43+z*.31)
    y=y+7.5*np.exp(-(((x+22)/10.5)**2+((z+63)/10.5)**2)**1.35)                          # 종탑 언덕
    y=y+ss(36,48,np.abs(x))*(2.2+1.4*np.sin(z*.09+x*.05))*ss(66,40,z)+ss(-70,-92,z)*(5.5+3*np.sin(x*.11+2))*(1-.9*np.exp(-((x+3)/7)**2))  # 둘레 산자락, 철길 골
    return y
def padlevel(k): x,z=BL[k][:2]; return float(H0(x,z))
def H(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float); y=H0(x,z)
    for (k,hw,hd) in PADS: bx,bz=BL[k][:2]; d=np.maximum(np.abs(x-bx)-hw,np.abs(z-bz)-hd); w=1-ss(-.5,3.2,d); y=y*(1-w)+padlevel(k)*w
    d=np.abs(z-sz(x))/np.sqrt(1+.11); hw=2.7+.5*np.sin(x*.23+.4); bed=wl(x)-.75; w=1-ss(hw-1.0,hw+1.9,d); y=y*(1-w)+np.minimum(y,bed)*w
    # 철길 둑
    d=raild(x,z); w=1-ss(1.7,3.6,d); y=y*(1-w)+RY*w
    return y
RY=float(base(-52))+.35
RAIL=[(52,-51.5),(30,-51.5),(8,-51.8),(0,-53.6),(-5,-58.5),(-7,-66),(-6.5,-78),(-3,-96)]
def smoothline(P,n=160):
    P=np.array(P,float); 
    for _ in range(3): Q=np.empty((2*len(P)-2+2,2)); Q[0]=P[0]; Q[-1]=P[-1]; Q[1:-1:2]=.75*P[:-1]+.25*P[1:]; Q[2:-1:2]=(.25*P[:-1]+.75*P[1:])[:len(Q[2:-1:2])]; P=Q
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],n); return np.column_stack([np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])])
RAILS=smoothline(RAIL)
def distline(P,x,z):
    x=np.asarray(x,float);z=np.asarray(z,float); D=np.full(np.broadcast(x,z).shape,1e9)
    for a,b in zip(P[:-1],P[1:]): v=b-a; t=np.clip(((x-a[0])*v[0]+(z-a[1])*v[1])/(v@v+1e-9),0,1); D=np.minimum(D,np.hypot(x-a[0]-v[0]*t,z-a[1]-v[1]*t))
    return D
def raild(x,z): return distline(RAILS[::3],x,z)
ROADS=[(2.1,[(12,70),(11,62),(9.5,50),(5.5,38),(2,29.5),(2,20),(2,11),(3,2),(4,-6),(2,-17),(6,-28),(14,-36.5)]),(1.35,[(5.5,38),(-2,39.5),(-10,39),(-18,39.6),(-27,40.5)]),(1.4,[(10,57),(18,59),(28,60),(40,60)]),(1.2,[(9,36),(15.5,38.5)]),(1.5,[(2,-17),(-6,-19.5),(-13,-21)]),(1.3,[(4,-10),(16,-11),(25,-10.5)]),(1.2,[(0,-3),(-9,-2.5),(-15,-1)]),(1.3,[(2,8),(-9,10),(-20,15.5),(-27,16)]),(1.2,[(3,9),(12,9.2),(19,8)]),(1.2,[(6,-28),(-1,-39),(-9,-47),(-15,-53),(-20,-57)])]
ROADL=[(w,smoothline(p,90)) for w,p in ROADS]
