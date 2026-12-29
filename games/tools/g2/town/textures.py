# 돌아온 마을 재질 묶음: Poly Haven(CC0) 사진 재질을 색을 맞춰 512 칸으로 모으고, 창호·간판·기와는 직접 그린다.
# 실행: /opt/art/bin/python -I tools/g2/town/textures.py  → g2/assets/ui/town/mat_c.webp, mat_n.webp (4x5 칸)
import os,io,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage as nd
from fontTools.ttLib import TTFont
G=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')); PH=G+'/art/g2ui/ph/'; OUT=G+'/g2/assets/ui/town'; os.makedirs(OUT,exist_ok=True); N=512
rng=np.random.default_rng(1953); hx=lambda s:np.array([int(s[i:i+2],16) for i in (1,3,5)],float)/255
def ph(n,k='diff'): return np.asarray(Image.open(f'{PH}{n}_{k}_1k.jpg').convert('RGB').resize((N,N),Image.LANCZOS),float)/255
lum=lambda a:a@np.array([.3,.59,.11])
def tone(l,cs,lo=2,hi=98): a,b=np.percentile(l,[lo,hi]); t=np.clip((l-a)/(b-a),0,1)*(len(cs)-1); i=np.minimum(t.astype(int),len(cs)-2); f=(t-i)[...,None]; c=np.array([hx(x) for x in cs]); return c[i]*(1-f)+c[i+1]*f
def noise(f,oct=4,seed=0):  # 이어지는(타일) 노이즈
    r=np.random.default_rng(seed); s=np.zeros((N,N)); a=1
    for o in range(oct):
        g=r.normal(size=(f,f)); g=np.tile(g,(3,3)); z=nd.zoom(g,N/f,order=3)[N:2*N,N:2*N]; s+=a*z; a*=.5; f*=2
    return (s-s.mean())/s.std()
def nrm(h,k=2.0): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.dstack([-gx,gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return n*.5+.5
C=[];M=[]
def put(name,c,n): C.append((name,np.clip(c,0,1))); M.append(np.clip(n,0,1))
flat=np.dstack([np.full((N,N),.5),np.full((N,N),.5),np.ones((N,N))])
# 0 이엉
t=ph('thatch_roof_angled'); l=lum(t); put('thatch',tone(l,['#4e3a1c','#8d6f38','#c0a05a','#e3cb8a'],1,99)*(1+.07*noise(5,3,1))[...,None],ph('thatch_roof_angled','nor_gl'))
# 1 돌너와·판석 지붕(학교·역)
t=ph('roof_slates_02'); put('slate',tone(lum(t),['#23272b','#3d444a','#565f66','#7a8388'],1,99.5),ph('roof_slates_02','nor_gl'))
# 2 황토벽
b=ph('rough_plaster_broken'); c=ph('clay_plaster'); l=lum(c)*.35+nd.gaussian_filter(lum(b),1.2)*.65; put('clay',tone(l,['#8a6a42','#ad8a5a','#c5a373','#d6b98c'],3,97),.6*ph('rough_plaster_broken','nor_gl')+.4*ph('clay_plaster','nor_gl'))
# 3 회벽
w=lum(ph('white_rough_plaster')); l=nd.gaussian_filter(w,3)*.45+lum(c)*.5+.05*noise(7,4,2); put('white',tone(l,['#b9b09c','#d6cfbd','#e6e1d2','#f2eee2'],1,90),.45*ph('white_rough_plaster','nor_gl')+.55*flat)
# 4 묵은 나무
put('wood',tone(lum(ph('old_planks_02')),['#2a1f16','#4a382a','#6b5440','#8c715a'],1,99),ph('old_planks_02','nor_gl'))
# 5 새 나무
put('newwood',tone(lum(ph('brown_planks_03')),['#5b3f24','#9a7347','#bd9462','#d8b483'],2,99),ph('brown_planks_03','nor_gl'))
# 6 돌담
s=ph('old_stone_wall'); put('stone',np.clip((s-s.mean((0,1)))*1.12+hx('#8f8878'),0,1),ph('old_stone_wall','nor_gl'))
# 7 흙
put('dirt',np.clip(ph('brown_mud_dry')*np.array([1.18,1.16,1.14]),0,1),ph('brown_mud_dry','nor_gl'))
# 8 천
l=lum(ph('rough_linen')); put('cloth',.86+.22*((l-l.mean())/l.std()*.14)[...,None]*np.ones(3)+.02*noise(4,3,3)[...,None],ph('rough_linen','nor_gl'))
# 9 함석
put('tin',np.clip(tone(lum(ph('worn_corrugated_iron')),['#4d4038','#7c7067','#98948c','#b7b8b3'],1,99)+.10*np.clip(noise(4,4,4)-.6,0,2)[...,None]*np.array([.6,-.05,-.4]),0,1),ph('worn_corrugated_iron','nor_gl'))
# 10 창호문(세살문): 한지 + 살. 칸 하나가 문 한 짝
im=Image.new('RGB',(N*2,N*2),(236,224,190)); d=ImageDraw.Draw(im); pa=np.asarray(im.resize((N,N)),float)/255*(1+.035*noise(9,4,5))[...,None]; im=Image.fromarray((np.clip(pa,0,1)*255).astype('uint8')).resize((N*2,N*2)); d=ImageDraw.Draw(im); wd=(92,64,40); wl=(122,88,56); Z=N*2
def bar(x0,y0,x1,y1): d.rectangle([x0,y0,x1,y1],fill=wd); d.line([x0,y0,x1,y0],fill=wl,width=4); d.line([x0,y0,x0,y1],fill=wl,width=4); d.line([x1+4,y0+4,x1+4,y1+4],fill=(176,160,124),width=6)
for i in range(1,9): bar(int(Z*(.09+i*.82/9))-7,60,int(Z*(.09+i*.82/9))+7,Z-60)
for g in ((.16,.20,.24),(.47,.51,.55),(.76,.80,.84)):
    for y in g: bar(60,int(Z*y)-6,Z-60,int(Z*y)+6)
for a in ((0,0,Z*.085,Z),(Z*.915,0,Z,Z),(0,0,Z,Z*.075),(0,Z*.90,Z,Z)): d.rectangle(a,fill=wd)
door=np.asarray(im.resize((N,N),Image.LANCZOS),float)/255; dk=lum(door); put('door',door,nrm(nd.gaussian_filter((dk<.6).astype(float),1.2),2.4))
# 11 탄 나무
l=lum(ph('weathered_planks')); cr=np.abs(noise(24,3,6)); put('char',np.clip(tone(l,['#070707','#15130f','#262019','#3b332a'],1,99)+.16*np.clip(noise(6,4,7)-.9,0,1)[...,None],0,1),nrm(nd.gaussian_filter(l+.25*np.clip(cr,0,.5),1),5))
# 12 잔해
put('rubble',tone(lum(ph('rubble')),['#3a3632','#635c54','#8b8478','#aaa294'],1,99),ph('rubble','nor_gl'))
# 13 잎: 가운데 잎맥과 가장자리 밝기
v,u=np.mgrid[0:N,0:N]/N; lf=.74+.30*v+.06*noise(12,3,8)-.10*np.exp(-((u-.5)/.03)**2); put('leaf',np.clip(lf,0,1)[...,None]*np.ones(3),flat)
# 14 민무늬
put('plain',(.93+.035*noise(6,5,9))[...,None]*np.ones(3),flat*.7+.3*ph('clay_plaster','nor_gl'))
# 15 간판·깃발 (4x4 칸, 칸 128)
def font(f,sz):
    p=f'{G}/art/g2ui/town/{f}.ttf'
    if not os.path.exists(p): t=TTFont(f'{G}/shared/fonts/{f}.woff2'); t.flavor=None; t.save(p)
    return ImageFont.truetype(p,sz)
import glob; fs=[os.path.basename(x)[:-6] for x in glob.glob(G+'/shared/fonts/*.woff2')]; print('fonts',fs)
bh=[f for f in fs if 'black' in f.lower() and 'han' in f.lower()][0]; sg=Image.new('RGB',(2048,2048),(200,190,165)); d=ImageDraw.Draw(sg)
def sign(cx,cy,w,h,txt,bg,fg,sz,vert=False):
    x,y=cx*512,cy*512; d.rectangle([x,y,x+w*512,y+h*512],fill=bg); f=font(bh,sz)
    if vert:
        st=(h*512-30)/len(txt)
        for i,ch in enumerate(txt): d.text((x+w*256,y+15+st*(i+.5)),ch,font=f,fill=fg,anchor='mm')
    else: d.text((x+w*256,y+h*256),txt,font=f,fill=fg,anchor='mm')
sign(0,0,2,1,'진료소',(238,232,214),(40,60,52),250); sign(2,0,2,1,'샘  골',(240,236,222),(30,30,34),270); sign(0,1,2,1,'국밥',(214,196,150),(110,34,22),300); sign(2,1,2,1,'대장간',(74,58,42),(230,214,176),250); sign(0,2,3,1,'샘골국민학교',(92,70,48),(240,232,208),215); sign(3,2,1,1,'쌀',(222,206,164),(60,44,28),330)
# 태극기 (3:2) 칸 (0,3)~(1.5,1)
def flag(W):
    s=4; H=W*2//3; im=Image.new('RGB',(W*s,H*s),(250,250,248)); d=ImageDraw.Draw(im); R=H*s/4; cx,cy=W*s/2,H*s/2; a=math.atan2(2,3); red,blue,bk=(205,46,58),(0,71,160),(22,22,24)
    y,x=np.mgrid[0:H*s,0:W*s]; dx,dy=x-cx,y-cy; u=dx*math.cos(a)+dy*math.sin(a); v=-dx*math.sin(a)+dy*math.cos(a); r=np.hypot(dx,dy)<=R; top=v<0; hl=np.hypot(u+R/2,v)<=R/2; hr=np.hypot(u-R/2,v)<=R/2; isr=(top|hl)&~hr; A=np.asarray(im).copy(); A[r&isr]=red; A[r&~isr]=blue; im=Image.fromarray(A); d=ImageDraw.Draw(im); D=2*R
    def tri(sx,sy,bars):  # 괘: 원에서 D/4 떨어져 대각선 위에
        ang=math.atan2(sy*2,sx*3); ux,uy=math.cos(ang),math.sin(ang); px,py=-uy,ux
        for i,b in enumerate(bars):  # 안쪽부터
            c=R+D/4+D/24+i*(D/12+D/24)
            for (t0,t1) in ([(-.5,.5)] if b else [(-.5,-1/24),(1/24,.5)]):
                w=D/2; q=[]
                for (r_,t) in ((c-D/24,t0),(c+D/24,t0),(c+D/24,t1),(c-D/24,t1)): q.append((cx+ux*r_+px*t*w,cy+uy*r_+py*t*w))
                d.polygon(q,fill=bk)
    tri(-1,-1,[1,1,1]); tri(1,1,[0,0,0]); tri(1,-1,[0,1,0]); tri(-1,1,[1,0,1]); return im.resize((W,H),Image.LANCZOS)
fl=flag(768); fl.save(G+'/art/g2ui/shots/flag.png'); sg.paste(fl,(0,1536)); d=ImageDraw.Draw(sg); d.rectangle([1536,1536,2047,2047],fill=(34,46,40)); d.text((1792,1690),'가나다',font=font(bh,120),fill=(226,232,222),anchor='mm'); d.text((1792,1860),'우리 집',font=font(bh,110),fill=(226,232,222),anchor='mm'); d.rectangle([1536,1024,2047,1535],fill=(222,206,164)); d.text((1792,1280),'쌀',font=font(bh,330),fill=(60,44,28),anchor='mm')
s=np.asarray(sg.resize((N,N),Image.LANCZOS),float)/255; put('sign',s*(1+.03*noise(16,3,10))[...,None],flat)
# 16 기와: 암키와 겹침 줄(가로). 수키와는 모형으로 얹는다
row=(v*8)%1; h=row**.6; l=.52+.34*row+.05*noise(10,5,11)+.05*noise(40,2,12); l[(row<.07)]*=.45; put('giwa',tone(l,['#1b2024','#343c42','#4b555c','#68737a'],1,99),nrm(nd.gaussian_filter(h,1),1.6))
# 17 이끼 낀 돌바닥 / 18 나무껍질 / 19 땅 탄 자리
put('cobble',np.clip(ph('mossy_cobblestone')*1.08,0,1),ph('mossy_cobblestone','nor_gl')); z=ph('japanese_zelkova_bark'); put('bark',tone(lum(z),['#33291f','#5d4e3f','#84705b','#a5917a'],1,99),ph('japanese_zelkova_bark','nor_gl')); put('burnt',np.clip(ph('burned_ground_01')*np.array([.95,.95,.97]),0,1),ph('burned_ground_01','nor_gl'))
A=np.zeros((N*5,N*4,3)); B=np.zeros((N*5,N*4,3))
for i,((nm,c),n) in enumerate(zip(C,M)): y,x=divmod(i,4); A[y*N:y*N+N,x*N:x*N+N]=c; B[y*N:y*N+N,x*N:x*N+N]=n
print([(i,c[0]) for i,c in enumerate(C)])
Image.fromarray((A*255+.5).astype('uint8')).save(OUT+'/mat_c.webp',quality=82,method=6); Image.fromarray((B*255+.5).astype('uint8')).save(OUT+'/mat_n.webp',quality=78,method=6); Image.fromarray((A*255+.5).astype('uint8')).resize((1024,1280)).save(G+'/art/g2ui/shots/town_mat.jpg',quality=90)
print({f:os.path.getsize(OUT+'/'+f)//1024 for f in os.listdir(OUT)})
