"""단추 뒤에 까는 먹 동그라미(마스크). 큰 붓으로 한 바퀴 돌려 찍은 모양: dot_a, dot_b(180), 살짝 네모난 dot_c"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from ink import *
OUT=os.path.join(ROOT,'g3/assets/ui'); N=200
def disc(seed,sq=0,turn=0.):
    k=Ink(N,N,seed=seed); r=np.random.default_rng(seed); c=N/2; pts=[]
    for i in range(27):
        a=turn+i/20*2*math.pi; q=1+sq*(abs(math.sin(2*a))**1.5)*.16; R=43*q*(1+.03*math.sin(a*3+seed)); pts.append((c+math.cos(a)*R,c+math.sin(a)*R,.96+.06*math.sin(a*2+seed)-(.5 if i in(0,) else 0)))
    k.stroke(pts,R=45,ink=1.25,dry=.30,grain=.55,streak=1.0,side=.3); k.blot(c,c,34,0,0,1.4,.3); k.spatter(c+r.normal(0,30),c+r.normal(0,30),r.random()*6.28,n=5,spread=.6,dist=(84,96),size=(.8,2.4)); return k
for n,s,sq,t in (('dot_a',11,0,-2.2),('dot_b',23,0,.6),('dot_c',37,1,-1.2)):
    k=disc(s,sq,t); a=np.clip(k.alpha(4.2)*1.06,0,1); im=Image.fromarray((a*255).astype(np.uint8)); b=im.point(lambda v:255 if v>40 else 0).getbbox(); im=im.crop((min(b[0],N-b[2]),min(b[1],N-b[3]),N-min(b[0],N-b[2]),N-min(b[1],N-b[3]))).resize((180,180),Image.LANCZOS); o=Image.merge('RGBA',[Image.new('L',im.size,20)]*3+[im]); o.save(f'{OUT}/{n}.webp',quality=80,method=6); print(n,os.path.getsize(f'{OUT}/{n}.webp'))
p=Image.new('RGB',(560,190),(120,110,150))
for i,n in enumerate(('dot_a','dot_b','dot_c')): q=Image.open(f'{OUT}/{n}.webp').convert('RGBA'); p.paste(q,(5+i*185,5),q)
p.save(ROOT+'/art/g3ui/out/dots.png')
