"""걸어가는 사람들의 작은 먹 그림 12명 → g3/assets/ui/people.webp (12칸, 한 칸 170x170). 결과 화면과 마을에서 쓴다."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from ink import *; from scene_kit import *
CW,CH=170,170; ks=['woman','child','man','elder','porter','child','woman','man','child','woman','porter','elder']; k=Ink(CW*12,CH,seed=31)
for i,n in enumerate(ks): crowd(k,i*CW+CW/2+(18 if n=='porter' else 0),i*CW+CW/2+(18 if n=='porter' else 0),CH-10,1,3.5 if n!='child' else 3.1,i*7+3,1,1,kinds=[n],row=0)
a=k.alpha(2.6); im=np.zeros((CH,CW*12,4),np.uint8); im[...,3]=(a*255).astype(np.uint8); im[...,:3]=(24,19,15); q=Image.fromarray(im,'RGBA'); q.save(ROOT+'/g3/assets/ui/people.webp',quality=86,method=6); b=Image.new('RGBA',q.size,(236,226,206,255)); b.alpha_composite(q); b.convert('RGB').save(ROOT+'/art/g3ui/out/people.png'); print(os.path.getsize(ROOT+'/g3/assets/ui/people.webp')//1024,'KB')
