# 간판 글자와 창·양철·대문·단청 결 (signs.webp 1024x1024, 4x4 칸). 0.5 회색 = 색을 그대로 둠
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from brush import *; from PIL import Image, ImageDraw, ImageFont; from scipy.ndimage import gaussian_filter as gf
from signs import *
OUT=os.path.join(H,'../../../g3/assets/env/'); ART=os.path.join(H,'../../../art/g3env/'); FT=os.path.join(H,'../../../shared/fonts/'); S=256; K=2; W=S*K; R=np.random.default_rng(77)
def base(v=.5,n=120):
    c=Canvas(W,W,np.full(3,v,np.float32),wrap=3)
    for i in range(n): q=v*R.uniform(.88,1.12); c.stroke(curve(R.random()*W,R.random()*W,R.normal(0,.05),R.uniform(120,420),0),[q]*3,width=R.uniform(6,26),opacity=.5,dry=.8,streak=.8)
    return c.rgb()[...,0].copy()
cells=[]
for f,neg,rows in SIGN_ROWS:
    a=base(.13 if neg else .5); im=Image.new('L',(W,W),0); d=ImageDraw.Draw(im); h=W//4
    for k,t in enumerate(rows):
        sz=int(h*.92); ft=ImageFont.truetype(FT+f+'.woff2',sz); 
        while ft.getlength(t)>W*.90 or ft.getbbox(t)[3]-ft.getbbox(t)[1]>h*.76: sz-=2; ft=ImageFont.truetype(FT+f+'.woff2',sz)
        x0,y0,x1,y1=ft.getbbox(t); n=len(t.replace(' ','')); gap=(W*.80-(x1-x0))/max(1,n-1) if n<4 and ' ' not in t else 0; gap=min(gap,h*.55)
        if gap>4:
            tw=sum(ft.getlength(ch) for ch in t)+gap*(n-1); x=(W-tw)/2
            for ch in t: d.text((x,h*k+(h-(y1-y0))/2-y0),ch,font=ft,fill=255); x+=ft.getlength(ch)+gap
        else: d.text(((W-(x1-x0))/2-x0,h*k+(h-(y1-y0))/2-y0),t,font=ft,fill=255)
    m=np.asarray(im).astype(np.float32)/255; dry=fbm(W,W,24,4,seed=5+len(cells)); m=np.clip(m*(1.25-smooth(.52,.72,dry)*.75),0,1)   # 물감이 조금 바랜 글자
    a=a*(1-m)+(.56 if neg else .07)*m; cells.append(a)
# 유리창: 나무 창틀 두 짝, 바랜 유리
c=Canvas(W,W,np.full(3,.30,np.float32))
for i in range(60): v=R.uniform(.22,.46); c.stroke(curve(R.random()*W,R.random()*W,-.9,R.uniform(80,300),0),[v]*3,width=R.uniform(10,40),opacity=.6,dry=.6,streak=.7)
for i in range(5): x=R.random()*W; c.stroke([[x,W],[x+170,0]],[.62]*3,width=R.uniform(8,30),opacity=.45,dry=.5,streak=.5)
def bar(x0,y0,x1,y1,w,v): c.stroke([[x0,y0],[x1,y1]],[v]*3,width=w,opacity=1,taper0=.0,taper1=.0,streak=.3,dry=0,press=0)
for x in (.02,.5,.98): bar(W*x+4,0,W*x+4,W,34,.14); bar(W*x,0,W*x,W,26,.66)
for y in (.02,.36,.68,.98): bar(0,W*y+4,W,W*y+4,20 if 0<y<.9 else 34,.14); bar(0,W*y,W,W*y,14 if .1<y<.9 else 26,.66)
for x in (.26,.74): bar(W*x+3,0,W*x+3,W,16,.16); bar(W*x,0,W*x,W,11,.62)
cells.append(c.rgb()[...,0].copy())
# 양철 지붕: 세로 골
yy,xx=np.mgrid[0:W,0:W]; g=.5+.16*np.sin(xx/W*2*np.pi*8); c=Canvas(W,W,np.stack([g]*3,-1).astype(np.float32).copy(),wrap=3)
for i in range(150): x=R.random()*W; v=np.clip(.5+.2*np.sin(x/W*2*np.pi*8)+R.normal(0,.08),.1,.9); c.stroke(curve(x,R.random()*W,1.57,R.uniform(60,360),0),[v]*3,width=R.uniform(3,12),opacity=.55,dry=.8,streak=.8)
for i in range(16): v=R.uniform(.16,.34); c.stroke(curve(R.random()*W,R.random()*W,1.5,R.uniform(40,140),0),[v]*3,width=R.uniform(8,26),opacity=.5,dry=1,streak=.9)
for y in (0,W/2): c.stroke([[0,y+3],[W,y+3]],[.16]*3,width=7,opacity=.9,taper0=0,taper1=0); c.stroke([[0,y-3],[W,y-3]],[.74]*3,width=5,opacity=.6,taper0=0,taper1=0,dry=.6)
cells.append(c.rgb()[...,0].copy())
# 대문: 세로 널 두 짝, 쇠못, 둥근 고리
c=Canvas(W,W,np.full(3,.46,np.float32))
for k in range(8):
    x=(k+.5)*W/8; v=R.uniform(.40,.58); c.stroke([[x,0],[x,W]],[v]*3,width=W/8,opacity=1,taper0=0,taper1=0,streak=.2)
    for i in range(14): q=v*R.uniform(.75,1.25); c.stroke(curve(x+R.normal(0,W/36),R.random()*W,1.57,R.uniform(80,300),R.normal(0,.05)),[q]*3,width=R.uniform(3,9),opacity=.6,dry=.8,streak=.8)
for k in range(9): x=k*W/8; c.stroke([[x,0],[x,W]],[.10]*3,width=7 if k!=4 else 12,opacity=.95,taper0=0,taper1=0)
for y in (.14,.5,.86):
    c.stroke([[0,W*y+6],[W,W*y+6]],[.12]*3,width=34,opacity=.8,taper0=0,taper1=0); c.stroke([[0,W*y],[W,W*y]],[.60]*3,width=30,opacity=1,taper0=0,taper1=0,streak=.4)
    for k in range(8): x=(k+.5)*W/8; c.stroke([[x-2,W*y],[x+2,W*y]],[.10]*3,width=15,opacity=1,taper0=.4,taper1=.4); c.stroke([[x-3,W*y-3],[x,W*y-3]],[.85]*3,width=6,opacity=1,taper0=.4,taper1=.4)
cells.append(c.rgb()[...,0].copy())
# 단청: 처마 밑 되풀이 무늬(회색 단계)
c=Canvas(W,W,np.full(3,.42,np.float32),wrap=3); n=8
for k in range(n):
    x=(k+.5)*W/n
    c.stroke([[x,W*.44],[x,W*.62]],[.78]*3,width=22,opacity=1,taper0=.4,taper1=.1,streak=.1); c.stroke([[x,W*.46],[x,W*.60]],[.2]*3,width=9,opacity=1,taper0=.4,taper1=.2)
for y,v,w in ((.03,.16,22),(.09,.80,8),(.40,.80,7),(.68,.80,8),(.74,.16,22),(.86,.56,56),(.97,.80,8)): c.stroke([[0,W*y],[W,W*y]],[v]*3,width=w,opacity=1,taper0=0,taper1=0,streak=.1,dry=0)
dq=c.rgb()[...,0].copy()
for k in range(n):
    q=np.hypot(xx-(k+.5)*W/n,yy-W*.25)
    for r,v in ((29,.12),(24,.74),(16,.30),(8,.86)): m=smooth(r+1.2,r-1.2,q+(fbm(W,W,32,2,seed=k)-.5)*4); dq=dq*(1-m)+v*m
cells.append(dq)
o=np.full((4*S,4*S),.5,np.float32)
for i,a in enumerate(cells): y,x=divmod(i,4); o[y*S:(y+1)*S,x*S:(x+1)*S]=a.reshape(S,K,S,K).mean((1,3))
im=Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).convert('RGB'); im.save(OUT+'signs.webp',quality=80,method=6); im.save(ART+'signs_view.png'); print('signs',len(cells),os.path.getsize(OUT+'signs.webp'))
