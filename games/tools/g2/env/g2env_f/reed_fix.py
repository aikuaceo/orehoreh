# 갈대(reed_w)와 마른풀(gr_w)의 줄기를 1화소씩 굵게 한다. 멀리서 줄기가 먼저 사라지고 이삭만 떠 보이는 일을 막는다.
#   python3 -I reed_fix.py   (원본은 art/g2env_f/trees_w_before_reed.webp 에 한 번만 남기고, 늘 그 원본에서 다시 만든다)
import json, os, shutil, sys
import numpy as np
from PIL import Image, ImageFilter
G='/work/games/'; F=G+'g2/assets/env/veg/g2env_f_trees_w_a.webp'; B=G+'art/g2env_f/trees_w_before_reed.webp'
if not os.path.exists(B): shutil.copy(F,B)
im=Image.open(B).convert('RGBA'); I=json.load(open(G+'g2/assets/env/veg/g2env_f.json'))['g2env_f_trees_w']
for n,top,k in (('reed_w',.14,.92),('gr_w',.10,.80)):
    u,v,w,h=I[n]['uv']; box=(round(u*im.width),round(v*im.height),round((u+w)*im.width),round((v+h)*im.height)); c=im.crop(box); a=np.asarray(c).astype(np.float32); A=a[...,3]/255
    D=np.asarray(c.getchannel('A').filter(ImageFilter.MaxFilter(3))).astype(np.float32)/255
    pre=[np.asarray(Image.fromarray((a[...,i]*A).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32) for i in range(3)]; wa=np.asarray(Image.fromarray((A*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)/255
    y=np.linspace(0,1,a.shape[0])[:,None]; m=np.clip((y-top)/.12,0,1); N=np.maximum(A,D*k*m); new=N>A+.02; o=a.copy()
    for i in range(3): o[...,i]=np.where(new&(A<.5),np.clip(pre[i]/np.maximum(wa,.02)*.90,0,255),a[...,i])
    o[...,3]=N*255; o[0,:,3]=0; o[:,0,3]=0; o[:,-1,3]=0; im.paste(Image.fromarray(o.astype(np.uint8),'RGBA'),box[:2]); print(n,'덮은 넓이',round(float((A>.34).mean()),3),'→',round(float((N>.34).mean()),3))
q=82; im.save(F,'WEBP',quality=q,alpha_quality=88,method=6,exact=True); print(os.path.getsize(F)//1024,'KB')
