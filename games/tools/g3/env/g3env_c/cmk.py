# g3env_c 의 조각 도구: 무대 담당(g3env)의 mk.py 를 그대로 쓰고, 배 몸통·글자·격자 기둥을 더한다. 결과는 g3/assets/env/g3env_c_<이름>.json
import sys, os; HC=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HC); sys.path.insert(0,os.path.dirname(HC))
import mkl, mk; from mk import *      # mkl = 블렌더 없이 굽기
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
W1,W2,W3,DK='#9c7350','#7a573f','#b98d61','#513a31'; OL,OL2,OL3='#76764e','#5f6042','#8f8f66'; IR,IR2='#5f5d68','#8b8993'; ROPE='#c0a676'; BAG='#bda77a'; CO,CO2,CO3='#a79ea4','#847b87','#beb4b6'; ST,ST2='#9a8f99','#7e7480'; PL='#e6dcc8'; BR,BR2='#a8604a','#7e4438'; GI,GI2='#5b6071','#7b8193'; TM='#6d4a37'
FT=os.path.join(HC,'../../../../shared/fonts/')
def j(R,c,k=.1): return np.clip(hexc(c)*(1+(R.random()*2-1)*k),0,1)
def packc(name):
    mk.pack('_c_'+name); os.replace(mk.OUT+f'kit__c_{name}.json',mk.OUT+f'g3env_c_{name}.json')
def bits(name,L):      # 파편: [(pivot,r,fn,soft)]
    for i,b in enumerate(L):
        p=Piece(f'{name}#{i}',90+i); b[2](p); p.save(ao=.25,rays=24,ground=False,grad=.08,meta=dict(pivot=[float(x) for x in b[0]],r=b[1],soft=1 if len(b)>3 and b[3] else 0))
# ── 글자를 면으로 (그림 없이 또렷한 간판)
_F={}
def glyphs(font,ch,seg=3):
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
    if font not in _F: _F[font]=TTFont(FT+font+'.woff2')
    f=_F[font]; gs=f.getGlyphSet(); g=f.getBestCmap()[ord(ch)]; pen=DecomposingRecordingPen(gs); gs[g].draw(pen); C=[];cur=[]; em=f['head'].unitsPerEm
    for op,a in pen.value:
        if op=='moveTo': cur=[np.array(a[0],float)]
        elif op=='lineTo': cur.append(np.array(a[0],float))
        elif op=='qCurveTo':
            pts=[np.array(q,float) for q in a]; p0=cur[-1]; off=pts[:-1]; end=pts[-1]
            for i,o in enumerate(off):
                e=end if i==len(off)-1 else (o+off[i+1])/2
                for k in range(1,seg+1): t=k/seg; cur.append((1-t)**2*p0+2*t*(1-t)*o+t*t*e)
                p0=e
        elif op=='curveTo':
            p0=cur[-1]; a_,b_,e=[np.array(q,float) for q in a]
            for k in range(1,seg+1): t=k/seg; cur.append((1-t)**3*p0+3*t*(1-t)**2*a_+3*t*t*(1-t)*b_+t**3*e)
        elif op in('closePath','endPath'):
            if len(cur)>2:
                if np.allclose(cur[0],cur[-1]): cur=cur[:-1]
                o=[cur[0]]
                for q in cur[1:]:
                    if np.linalg.norm(q-o[-1])>em*.012: o.append(q)
                if len(o)>2: C.append(np.array(o)/em)
            cur=[]
    return C,gs[g].width/em
def area(c): x,y=c[:,0],c[:,1]; return .5*np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)
def pin(q,c):
    x,y=q; r=False
    for i in range(len(c)):
        a,b=c[i],c[i-1]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: r=not r
    return r
def letters(p,text,h,x=0,y=0,z=0,col='#2c2430',font='BlackHanSans',gap=.06,vert=False,two=False,w=None):     # 가운데 (x,y), 앞은 +Z, h = 글자 높이
    X=0; L=[]
    for ch in text:
        if ch==' ': X+=.35; continue
        C,adv=glyphs(font,ch); al=np.concatenate(C); L.append((C,X-al[:,0].min(),al)); X+=np.ptp(al[:,0])+gap
    X-=gap; ally=np.concatenate([a for _,_,a in L]); y0,y1=ally[:,1].min(),ally[:,1].max(); k=h/(y1-y0); 
    if w and X*k>w and not vert: k=w/X
    for i,(C,ox,al) in enumerate(L):
        outs=[c for c in C if sum(pin(c[0],d) for d in C if d is not c)%2==0]; ins=[c for c in C if not any(c is o for o in outs)]
        for o in outs:
            hs=[c for c in ins if pin(c[0],o)]; loops=[o]+hs; vl=[[Vector((q[0],q[1],0)) for q in c] for c in loops]; tri=tessellate_polygon(vl); P=np.concatenate(loops)
            if vert: cx=(al[:,0].min()+al[:,0].max())/2; q=np.stack([(P[:,0]-cx)*k+x,(P[:,1]-(y0+y1)/2)*k+y-(i-(len(L)-1)/2)*h*1.12,np.full(len(P),z)],1)
            else: q=np.stack([(P[:,0]+ox-X/2)*k+x,(P[:,1]-(y0+y1)/2)*k+y,np.full(len(P),z)],1)
            F=[]
            for t in tri:
                a,b,c=[q[m] for m in t]; n=np.cross(b-a,c-a)[2]
                if abs(n)<1e-9: continue
                F.append(list(t) if n>0 else list(t)[::-1])
            p.add(q,F,col=col,closed=False,out=0,vary=.02)
            if two: r=q.copy(); r[:,2]=-z; r[:,0]=2*x-r[:,0]; p.add(r,[f[::-1] for f in F],col=col,closed=False,out=0,vary=.02)
    return X*k
# ── 나무배 몸통: 뒤(−Z)에서 앞(+Z)으로. 한선처럼 이물이 넓적하다. y=0 이 바닥
def hull(p,L=8.,W=2.6,H=1.05,bow=.42,stern=.55,shb=.75,shs=.35,rock=.28,rkb=.9,rks=.35,nu=10,nv=4,c='#94694a',c2='#64442f',band=None,rim='#c79d6a',dk='#a97e56',deck=.40,beams=4,trans=True):
    def sec(t):
        s=2*t-1; a=abs(s); k=1-(1-(bow if s>0 else stern))*a**2.6; wt=W/2*k; wb=wt*(.72-.20*a*a); yb=rock*max(0,(a-.25)/.75)**2*(1 if s>0 else .6); yt=H+(shb if s>0 else shs)*a**2.2; return wt,wb,yb,yt,s
    def at(t,v,sg=1,ins=0): wt,wb,yb,yt,s=sec(t); return [sg*(wb+(wt-wb)*v**.7-ins),yb+(yt-yb)*v,s*L/2+(rkb*v if s>0 else -rks*v)*abs(s)**3]
    cf=lambda u,v:mix(c2,c,min(1,.30+.22*int(v*nv)+.12*math.sin(u*17+int(v*nv)*2.1))) if not(band and int(v*nv)==nv-1) else mix(band,c,.18+.1*math.sin(u*13))
    for sg in (-1,1): p.grid(nu,nv,(lambda u,v,sg=sg:at(1-u if sg>0 else u,v,sg)),thick=.10,uvk=(L*.26,nv*.25),lay='wood',cf=cf,ang=50)
    for t,sg in ((1,1),(0,-1)):          # 이물·고물 막이
        p.grid(3,nv,lambda u,v,t=t,sg=sg:[at(t,v,1)[0]*(2*u-1)*sg,at(t,v)[1],at(t,v)[2]+sg*.10*(1-(2*u-1)**2)],thick=.10,uvk=(.8,nv*.25),lay='wood',cf=lambda u,v:mix(c2,c,.45+.16*int(v*nv)),ang=50)
    p.grid(nu,2,lambda u,v:[(1-2*v)*sec(u)[1],sec(u)[2],at(u,0)[2]],col=c2,lay='wood',uvk=(L*.26,.5),closed=False)
    f=lambda u:(deck-sec(u)[2]*.4)/(sec(u)[3]-sec(u)[2]); y=lambda u:deck+sec(u)[2]*.6
    p.grid(nu,4,lambda u,v:[(2*v-1)*(at(.03+.94*u,max(.02,f(.03+.94*u)))[0]-.05),y(.03+.94*u),at(.03+.94*u,.3)[2]],col=dk,lay='wood',uvk=(L*.26,1.),closed=False,cf=lambda u,v:mix(dk,c2,.12+.3*((int(v*4)*7)%3)/3))
    for sg in (-1,1): p.tube([[q[0]+sg*.02,q[1]+.02,q[2]] for q in [at(t,1,sg) for t in np.linspace(0,1,nu+1)]],.075,5,col=rim,lay='wood',cap=True)
    for k in range(beams): t=.16+.68*k/max(1,beams-1); q=at(t,.86); p.plank((-q[0]+.04,q[1],q[2]),(q[0]-.04,q[1],q[2]),.20,.08,col=j(p.R,W3,.08))
    for t,sg in ((1,1),(0,-1)): q=at(t,1); p.plank((-q[0]-.16,q[1]+.03,q[2]),(q[0]+.16,q[1]+.03,q[2]),.18,.12,col=rim)
    return at,sec
def lattice(p,a,b,w,n,c=IR,t=.10,w1=None,dia=True,col2=None):   # 철골 기둥·팔: 네 다리와 엇댄 살
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; up=np.array([0,0,1.]) if abs(d[2])<.9 else np.array([1.,0,0]); x=np.cross(up,d); x/=np.linalg.norm(x); y=np.cross(d,x); w1=w if w1 is None else w1; C=[(1,1),(1,-1),(-1,-1),(-1,1)]
    P=lambda k,i: a+d*L*k/n+(x*C[i%4][0]+y*C[i%4][1])*(w+(w1-w)*k/n)/2
    for i in range(4): p.plank(P(0,i),P(n,i),t,t,up=x+y*.01,col=c,lay='metal',grain=None,bev=0)
    for k in range(n):
        for i in range(4):
            if dia: q,r=(P(k,i),P(k+1,i+1)) if (k+i)%2 else (P(k,i+1),P(k+1,i)); p.plank(q,r,t*.6,t*.5,up=x+y*.3,col=col2 or c,lay='metal',grain=None,bev=0)
        for i in range(4): p.plank(P(k+1,i),P(k+1,i+1),t*.6,t*.6,up=d,col=col2 or c,lay='metal',grain=None,bev=0)
def build(name,fns):
    import time; t=time.time(); Piece.all.clear(); [f() for f in fns]; packc(name); print('  ',round(time.time()-t,1),'초'); return Piece.all
