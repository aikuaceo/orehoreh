"""그림 이어 붙이기: python3 -I sheet.py out.jpg 줄당수 폭 a.png b.png ..."""
import sys
from PIL import Image
o,n,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; I=[i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) for i in I]; H=max(i.height for i in I); R=(len(I)+n-1)//n; S=Image.new('RGB',(n*w,R*H))
for k,i in enumerate(I): S.paste(i,(k%n*w,k//n*H))
S.save(o,quality=90)
