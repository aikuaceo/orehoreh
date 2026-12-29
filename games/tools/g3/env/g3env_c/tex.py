# 빠른 미리 보기(soft.mjs)가 읽을 그림을 날것으로 푼다: /opt/art/bin/python -I tex.py <게임 폴더>
import sys,json; from PIL import Image
G=sys.argv[1]; o={}
for n,s in (('brush',512),('clouds',1024),('hills',1024),('leaves',512),('decals',1024)):
    im=Image.open(f'{G}/g3/assets/env/{n}.webp').convert('RGBA'); k=min(1,s/max(im.size)); im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS); open(f'{G}/art/g3env_c/tex/{n}.raw','wb').write(im.tobytes()); o[n]=im.size
json.dump(o,open(f'{G}/art/g3env_c/tex/size.json','w')); print(o)
