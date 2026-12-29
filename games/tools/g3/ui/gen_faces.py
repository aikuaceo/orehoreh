"""먹 초상을 게임 파일로: bust_<id>.webp(세로 520) 와 faces.webp(둥근 얼굴 한 장, 6칸 x 4줄, 한 칸 128px) + faces.json"""
import sys, json; sys.path.insert(0,__file__.rsplit('/',1)[0])
from faces import *; from gen_base import paper_rgb
OUT=os.path.join(ROOT,'g3/assets/ui'); names=[n if n!='soldier_' else 'soldier' for n in CAST]; Z=128; C=6; R=(len(names)+C-1)//C
only=sys.argv[1:]; sh=Image.new('RGB',(Z*C,Z*R),(216,202,176)); bg=dict(mumyeong=(214,200,176),seoyun=(222,212,196),haneul=(206,206,200),dalgu=(214,196,164))
for i,n in enumerate(names):
    f=f'{ROOT}/art/g3ui/out/bust_{n}.png'
    if not os.path.exists(f) or not only or n in only: im=draw(n).out(); im.save(f)
    im=Image.open(f); bb=im.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox(); b2=im.crop((0,bb[1],W,H)); h=520; b2.resize((int(b2.width*h/H*(1)),int(b2.height*h/H)),Image.LANCZOS).save(f'{ROOT}/art/g3ui/src/bust/bust_{n}.webp',quality=82,method=6)
    cx,cy=(300 if n=='mumyeong' else 318),(326 if n=='mumyeong' else 322); s=474 if n=='mumyeong' else 430 if n in('jack','elder') else 372; cy-=26 if n!='child' else -36; p=Image.fromarray(np.tile(paper_rgb(640,3,bg.get(n,(214,202,178))),(1,1,1))[:s,:s].astype(np.uint8)).convert('RGBA'); c=im.crop((cx-s//2+10,cy-s//2,cx+s//2+10,cy+s//2)); p.alpha_composite(c); sh.paste(p.convert('RGB').resize((Z,Z),Image.LANCZOS),(i%C*Z,i//C*Z))
sh.save(OUT+'/faces.webp',quality=84,method=6); json.dump({'names':names,'cols':C,'rows':R},open(ROOT+'/art/g3ui/src/meta/faces.json','w')); sh.save(ROOT+'/art/g3ui/out/faces.png'); print(sh.size,os.path.getsize(OUT+'/faces.webp'),sum(os.path.getsize(f'{ROOT}/art/g3ui/src/bust/bust_{n}.webp') for n in names))
