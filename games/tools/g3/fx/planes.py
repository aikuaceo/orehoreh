# 효과 판(R·G·B 칸마다 다른 그림)을 칸별 흑백으로 옆으로 펼쳐 webp 로 눌러 담는다:  /opt/art/bin/python -I tools/g3/fx/planes.py [이름 …]
#   g3/assets/fx/<이름>.png → <이름>.g.webp (왼쪽부터 R, G, B). 읽는 쪽은 g3/js/fx/index.js 의 planes(). 무손실 판의 4분의 1 크기, 값의 차이는 255 가운데 2 안팎
import sys, os, numpy as np
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../g3/assets/fx'); N=sys.argv[1:] or ['atlas','brush','crack','flame','frost','inkburst','marks','sword']; tot=0
for n in N:
    a=np.array(Image.open(f'{D}/{n}.png').convert('RGB')); row=np.concatenate([a[...,0],a[...,1],a[...,2]],1); out=f'{D}/{n}.g.webp'; tmp=out+'.tmp'
    Image.fromarray(row).convert('RGB').save(tmp,'WEBP',quality=86,method=5); os.replace(tmp,out); d=np.array(Image.open(out).convert('RGB'))[...,1].astype(int); e=np.abs(d-row.astype(int)); s=os.path.getsize(out); tot+=s
    print(n,a.shape[1],'x',a.shape[0],s//1024,'KB 평균 차이',round(float((e**2).mean())**.5,2),'가장 큰 차이',int(e.max()),flush=True)
print('모두',tot//1024,'KB')
