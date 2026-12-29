import sys,numpy as np; from PIL import Image
T='/work/games/art/g2env_c/woods/'; ims=[]
f=lambda c:(np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-6,9)**(1/2.4)-.055).clip(0,1)*255).astype(np.uint8)
for n in sys.argv[2:]:
    d=np.load(T+n+'.npz'); a=d['a'].astype(np.float32)[...,None]; c=d['c'].astype(np.float32)*2.2; nn=d['n'].astype(np.float32); L=np.clip((nn@np.array([-.55,.6,.58],np.float32)),0,1)[...,None]
    ims+= [f(np.array([.16,.19,.21])*(1-a)+c*a), f(np.array([.16,.19,.21])*(1-a)+c*(.35+1.1*L)*a)]
W=max(i.shape[1] for i in ims)*2+6; rows=[]
for i in range(0,len(ims),2): h=ims[i].shape[0]; r=np.zeros((h+6,W,3),np.uint8); r[:h,:ims[i].shape[1]]=ims[i]; r[:h,W//2:W//2+ims[i].shape[1]]=ims[i+1][:,:W-W//2]; rows.append(r)
Image.fromarray(np.concatenate(rows)).save(sys.argv[1],quality=92)
