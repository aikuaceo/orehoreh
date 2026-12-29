# 겨울 팔 색: 털장갑 팔(arm_wool)의 색 그림에서 소매만 흰 위장복 천으로 바꾼다. 주름·바느질·때는 그대로 물려받는다(몇 초).  python -I arm_winter.py [res]
import os,sys,pickle,time; import numpy as np; from PIL import Image,ImageDraw,ImageFilter
G=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')); OUT=G+'/g2/assets/view/'; res=int(sys.argv[1]) if len(sys.argv)>1 else 1536; t=time.time()
C=pickle.load(open(G+'/art/g2view/armbake_arm_wool.pkl','rb'))['arr']; s=C['part']==1; uv=np.asarray(C['uv'])[s].astype(float); im=Image.open(OUT+'arm_wool_c.jpg').convert('RGB').resize((res,res),Image.LANCZOS)
m=Image.new('L',(res,res),0); d=ImageDraw.Draw(m); flip=True   # 그림의 세로는 UV 와 반대
for q in uv: d.polygon([(float(a)*res,float(1-b if flip else b)*res) for a,b in q],fill=255,outline=255)
m=m.filter(ImageFilter.MaxFilter(5)); M=np.asarray(m).astype(np.float32)/255
c=(np.asarray(im).astype(np.float32)/255); c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); L=c@np.array([.2126,.7152,.0722],np.float32); k=M>.5; ref=np.median(L[k]); r=L/ref
print('소매 %.0f%% 기준 밝기 %.3f'%(100*k.mean(),ref), 'p5 %.2f p95 %.2f'%tuple(np.percentile(r[k],[5,95])))
cloth=np.array([.345,.350,.340],np.float32); dirt=np.array([.150,.125,.088],np.float32); g=np.clip(.10+.90*r,.10,1.30)[...,None]; w=cloth*g; low=np.clip((.86-r)/.55,0,1)[...,None]; w=w*(1-low*.55)+dirt*np.clip(r,.15,1)[...,None]*1.25*low*.55; dk=np.clip((.46-r)/.10,0,1)[...,None]; w=w*(1-dk)+c*dk
o=np.where(k[...,None],w,c); o=np.where(o<=.0031308,o*12.92,1.055*np.clip(o,0,None)**(1/2.4)-.055); Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(OUT+'arm_winter_c.jpg',quality=84); print(os.path.getsize(OUT+'arm_winter_c.jpg')//1024,'KB','%.1fs'%(time.time()-t))
