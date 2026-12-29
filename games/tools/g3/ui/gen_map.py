"""두루마리 화면의 큰 지도: 옛 지도처럼 산줄기를 붓으로 이어 그린 한반도 → g3/assets/ui/map.webp
   좌표: x=(경도-119.6)*S*.788, y=(43.5-위도)*S, S=170px. 화면 쪽 식은 js/ui/scroll.js 에 같은 값으로 있다."""
import sys, json; sys.path.insert(0,__file__.rsplit('/',1)[0])
from ink import *
S=170; C=.788; W,H=2252,1856; J=json.load(open(ROOT+'/art/g3ui/korea.json')); X=lambda p:((p[0]-119.6)*S*C,(43.5-p[1])*S); rg=np.random.default_rng(4)
land=Image.new('L',(W,H),0); d=ImageDraw.Draw(land)
area=[]
for c in J['coast']:
    q=[X(p) for p in c]; 
    if len(q)>2: d.polygon(q,fill=255); area.append((len(q),q))
for c in J['lakes']: d.polygon([X(p) for p in c],fill=0)
L_=np.asarray(land,np.float32)/255; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dist=nd.distance_transform_edt(L_<.5).astype(np.float32); inl=nd.distance_transform_edt(L_>.5).astype(np.float32)
P_=paper(W,H,3,1.2); n1=norm(fbm(W,H,.003,None,5,.55,seed=2)); n2=norm(fbm(W,H,.012,None,4,.55,seed=3))
im=np.ones((H,W,3),np.float32)*np.array((238,229,209),np.float32); im*=(.93+.10*n1+.03*P_)[...,None]
sea=np.array((196,202,196),np.float32)*(.90+.14*n1+.05*P_)[...,None]; m=smooth(.35,.65,blur(1-L_,1.2)); near=np.exp(-dist/46.); sm=(m*(.62+.3*near+.10*(n2-.5)))[...,None]; im=im*(1-sm)+sea*sm
im*=(1-.20*m*np.exp(-dist/9.))[...,None]                                                   # 바닷가 물기
im=im*(1-(.10*(1-m)*np.exp(-inl/26.))[...,None])
O=dict(ink=1.05,dry=.45,grain=.8,streak=1.0,split=.5,nb=None)
def ST(k,p,R,a=.95,**o): k.stroke([(q[0],q[1],q[2] if len(q)>2 else 1) for q in p],R=R,amt=a,**{**O,**o})
def lay(k,kk,col): 
    global im
    a=k.alpha(kk)[...,None]; im=im*(1-a)+np.array(col,np.float32)*a
# 물결
k=Ink(W,H,seed=11,pscale=1.2)
for i in range(2600):
    x,y=rg.random()*W,rg.random()*H; dd=dist[int(min(H-1,y)),int(min(W-1,x))]
    if dd<16 or rg.random()>.30+.7*math.exp(-dd/120): continue
    l=16+34*rg.random(); a=2.4+2*rg.random(); ST(k,[(x-l,y,.1),(x-l*.4,y-a,.8),(x,y+a*.5,.9),(x+l*.45,y-a,.8),(x+l,y,.1)],1.5,.36+.3*math.exp(-dd/120),dry=.6,step=1.6,nb=9)
lay(k,1.4,(92,112,122))
# 강: 굵은 강은 푸른 먹으로
k=Ink(W,H,seed=12,pscale=1.2)
for r in J['rivers']:
    q=[X(p) for p in r['line']]; n=len(q); R={1:4.6,2:3.0,3:2.1}.get(r['rank'],1.6); f=r['line'][0]; up=L_[int(np.clip(q[0][1],0,H-1)),int(np.clip(q[0][0],0,W-1))]>.5 and inl[int(np.clip(q[0][1],0,H-1)),int(np.clip(q[0][0],0,W-1))]>inl[int(np.clip(q[-1][1],0,H-1)),int(np.clip(q[-1][0],0,W-1))]
    ST(k,[(x,y,.35+.75*((i/(n-1)) if up else 1-i/(n-1))) for i,(x,y) in enumerate(q)],R,.95,dry=.12,step=1.4)
lay(k,1.7,(84,116,132))
# 산: 산줄기마다 봉우리를 잇고, 사이사이 잔산을 흩는다. 북쪽부터 남쪽으로
M=[]
for r in J['ridges']:
    q=np.array([X(p) for p in r['line']]); seg=np.hypot(*np.diff(q,axis=0).T); t=np.concatenate([[0],np.cumsum(seg)]); step=15.0 if r['rank']==1 else 17.0
    for s in np.arange(0,t[-1],step): x=np.interp(s,t,q[:,0])+rg.normal(0,4); y=np.interp(s,t,q[:,1])+rg.normal(0,4); hh=(25+13*rg.random())*(1.08 if r['rank']==1 else .80)*(.75+.5*min(1.6,(r['h'] or 700)/1100)); a,b=int(np.clip(y-hh*.4,0,H-1)),int(np.clip(x,0,W-1)); (inl[a,b]>hh*.62 and L_[int(np.clip(y,0,H-1)),b]>.5) and M.append((y,x,hh,1))
rid=np.zeros((H,W),np.uint8); rd=Image.fromarray(rid); dd_=ImageDraw.Draw(rd); [dd_.line([X(p) for p in r['line']],fill=255,width=3) for r in J['ridges']]; rdist=nd.distance_transform_edt(np.asarray(rd)<1)
riv=Image.fromarray(np.zeros((H,W),np.uint8)); dr=ImageDraw.Draw(riv); [dr.line([X(p) for p in r['line']],fill=255,width=5) for r in J['rivers']]; vdist=nd.distance_transform_edt(np.asarray(riv)<1)
for i in range(9000):
    x,y=rg.random()*W,rg.random()*H; a,b=int(y),int(x)
    if L_[a,b]<.5 or inl[a,b]<15 or vdist[a,b]<13: continue
    lat=43.5-y/S; lon=119.6+x/S/C; east=np.clip((lon-126.3)/1.6,0,1)*.6+np.clip((lat-39.2)/1.2,0,1)*.7; pr=.06+.34*math.exp(-rdist[a,b]/46)+.16*east
    if rg.random()<pr*.62: M.append((y,x,(11+12*rg.random())*(1+.5*math.exp(-rdist[a,b]/40)),0))
keep=[]; occ={}
for y,x,h,k0 in sorted(M,key=lambda v:-v[3]):
    c=(int(x//22),int(y//18)); 
    if any(abs(x-u)<h*(.66 if k0 else .6) and abs(y-v)<h*(.44 if k0 else .4) for a in (-1,0,1) for b in (-1,0,1) for u,v in occ.get((c[0]+a,c[1]+b),[])): continue
    occ.setdefault(c,[]).append((x,y)); keep.append((y,x,h,k0))
keep.sort(); print('산',len(keep)); B=0
for part in range(0,len(keep),240):
    k=Ink(W,H,seed=20+part,pscale=1.2); wm=Image.new('L',(W,H),0); wd=ImageDraw.Draw(wm)
    for y,x,h,big in keep[part:part+240]:
        w=h*(.86+.3*rg.random()); px=x+rg.normal(0,h*.08); top=y-h; wd.polygon([(x-w,y+2),(x-w*.5,y-h*.42),(px,top),(x+w*.52,y-h*.4),(x+w,y+2)],fill=255)
    a=blur(np.asarray(wm,np.float32)/255,1.0); base=im*.0+np.array((226,217,196),np.float32)*(.95+.06*n2)[...,None]; im=im*(1-a[...,None]*.93)+base*(a[...,None]*.93)
    for y,x,h,big in keep[part:part+240]:
        w=h*(.86+.3*rg.random()); px=x+rg.normal(0,h*.08); top=y-h; R=1.8 if big else 1.3; dn=(.80 if big else .60)+.16*rg.random()
        ST(k,[(x-w,y+2,.15),(x-w*.52,y-h*.40,.8),(px-h*.10,top+h*.1,1.1),(px,top,1.0),(px+w*.24,y-h*.62,.9),(x+w*.55,y-h*.36,.7),(x+w,y+2,.1)],R,dn,dry=.45,step=1.3,nb=12)
        for j in range(5 if big else 3): t=(j+.6)/(5.6 if big else 3.6); sx=px+w*.86*t; sy=top+h*(.12+.86*t**.9); ST(k,[(sx,sy,.9),(sx-w*.05,sy+h*.22,.8),(sx-w*.14,sy+h*(.40+.12*rg.random()),.1)],2.3 if big else 1.5,dn*.72,dry=1.0,step=1.6,streak=1.4,nb=10)
        if big and rg.random()<.8: ST(k,[(px-w*.10,top+h*.22,.7),(px-w*.22,y-h*.4,.6),(px-w*.30,y-h*.16,.1)],1.5,.6,dry=.9,step=1.6,nb=9)
    lay(k,1.9,(38,33,29))
# 해안선
k=Ink(W,H,seed=13,pscale=1.2)
for n,q in area:
    if n<4: continue
    q=q+[q[0]]; far=not((123.9<119.6+q[0][0]/S/C<131.95) and q[0][1]>0) or n>4000; dd0=0; ch=[]
    for i,(x,y) in enumerate(q):
        ch.append((x,y,.62+.42*abs(math.sin(i*.17+n)))); 
        if i: dd0+=math.hypot(x-q[i-1][0],y-q[i-1][1])
        if (dd0>70 and i<len(q)-3) or i==len(q)-1:
            if len(ch)>1: ST(k,ch,2.2 if n>40 else 1.4,.98,dry=.12,step=1.2)
            ch=[(x,y,.62+.42*abs(math.sin(i*.17+n)))]; dd0=0
lay(k,2.0,(30,26,23))
# 38도선
k=Ink(W,H,seed=14,pscale=1.2); y=X((0,38))[1]; x=X((124.2,38))[0]
while x<X((129.9,38))[0]: ST(k,[(x,y,.8),(x+13,y+rg.normal(0,.8),.8)],1.5,.8,dry=.2); x+=23
lay(k,1.6,(150,60,44))
L_blur=blur(L_,5)*1.3
# 북쪽 바깥과 가장자리는 안개로
edge=[(124.05,40.0),(124.4,40.12),(124.9,40.45),(125.6,40.9),(126.3,41.4),(126.9,41.78),(127.6,41.62),(128.1,41.45),(128.2,42.0),(128.9,42.05),(129.6,42.45),(130.0,42.98),(130.6,42.55),(130.75,42.3)]; ex=np.array([X(p) for p in edge]); f=np.interp(np.arange(W),ex[:,0],ex[:,1]); f[int(ex[-1,0]):]=np.linspace(ex[-1,1],ex[-1,1]+260,W-int(ex[-1,0])); lon=119.6+xx/S/C; lat=43.5-yy/S; f[:int(ex[0,0])]=ex[0,1]+0; m=smooth(26,-70,yy-f[None]); w=smooth(124.25,123.95,lon)*np.clip(L_blur,0,1); jp=np.maximum(smooth(129.05,129.25,lon)*smooth(35.05,34.85,lat),smooth(130.5,130.8,lon)*smooth(36.8,36.5,lat))*np.clip(L_blur,0,1); m=np.maximum(np.maximum(m*np.clip(L_blur*1.0+smooth(41.9,42.6,lat),0,1),w*.86),jp*.86); fog=np.array((232,225,208),np.float32)*(.94+.08*n1)[...,None]; im=im*(1-m[...,None]*.94)+fog*m[...,None]*.94
e=np.minimum.reduce([xx,W-xx,yy,H-yy]); m=smooth(240,10,e+90*(n1-.5))[...,None]; im=im*(1-m)+fog*m
im=Image.fromarray(im.clip(0,255).astype(np.uint8)); im.save(ROOT+'/g3/assets/ui/map.webp',quality=66,method=6); im.save(ROOT+'/art/g3ui/out/map.png'); im.resize((W//2,H//2),Image.LANCZOS).save(ROOT+'/art/g3ui/out/map_s.png'); im.crop((900,640,1700,1200)).save(ROOT+'/art/g3ui/out/map_c.png'); print(os.path.getsize(ROOT+'/g3/assets/ui/map.webp')//1024,'KB')
