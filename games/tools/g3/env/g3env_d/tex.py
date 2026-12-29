# 배경 그림들을 미리보기(pv.mjs)가 읽을 날것으로 푼다: python -I tex.py
import json,os
from PIL import Image
G=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../..')); S=G+'/g3/assets/env/'; O=G+'/art/g3env_d/raw/tex/'; os.makedirs(O,exist_ok=True); M={}
for n,k in dict(brush=512,mats=1280,signs=1024,leaves=1024,decals=1024,hills=2048,clouds=2048,ice=512,g3env_d_bamboo=1024).items():
    im=Image.open(S+n+'.webp').convert('RGBA'); n=n.replace('g3env_d_',''); f=min(1,k/max(im.size)); im=im.resize((round(im.width*f),round(im.height*f)),Image.LANCZOS) if f<1 else im; M[n]=im.size; open(O+n+'.raw','wb').write(im.tobytes())
json.dump(M,open(O+'size.json','w')); print(M)
