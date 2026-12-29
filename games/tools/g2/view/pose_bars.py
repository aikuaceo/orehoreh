# 거치 무기의 손 자세: 손잡이를 둥근 막대·상자로 보고 빠르게 푼다 → art/g2view/<무기>_pose.json   python -I pose_bars.py [무기 ...]
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from grip import *
only=set(sys.argv[1:]); t0=time.time(); C3=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); g3=lambda h,p: (C3@h.R.T@(np.array(p)-h.t)).round(5).tolist(); T3=lambda p: (C3@np.array(p,float)).round(5).tolist()
class Prim:
    """둥근 막대(a,b,r)와 상자(크기,가운데,모서리)의 부호 거리"""
    def __init__(s): s.C=[]; s.B=[]
    def cap(s,a,b,r): s.C.append((np.array(a,float),np.array(b,float),r)); return s
    def box(s,size,at,r=.002): s.B.append((np.array(size,float)/2-r,np.array(at,float),r)); return s
    def __call__(s,P):
        d=np.full(len(P),1.)
        for a,b,r in s.C: ab=b-a; t=np.clip((P-a)@ab/max(1e-12,ab@ab),0,1)[:,None]; d=np.minimum(d,np.linalg.norm(P-a-ab*t,axis=1)-r)
        for h,c,r in s.B: q=np.abs(P-c)-h; d=np.minimum(d,np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r)
        return d
S_={'L':Solver('L'),'R':Solver('R')}; OUT_={}
def put(w,n,side,sdf,palm,nn,ff,elbow,gp=None,nd=None,**k):
    s=S_[side]; kw=dict(contact=(1,1,1,1,1),webw=.6,palmw=1.0,it=14,rounds=1,verbose=False,elbow=elbow); kw.update(k); h=s.solve(sdf,palm,nn,ff,**kw); d=h.data()
    if nd: d.update(nd=nd,gp=T3(gp),g=g3(h,gp))
    OUT_.setdefault(w,{})[n]=d; json.dump(OUT_[w],open(ART+w+'_pose.json','w')); print(w,n,'cost %.1f bend %.0f'%(s.cost,getattr(s,'bend',-1)),{a:round(float(np.linalg.norm(s.tips[a]-np.asarray(v[0]))*1000),1) for a,v in (k.get('targets') or {}).items()},'%.1fs'%(time.time()-t0),flush=True); return h
do=lambda w: not only or w in only; BAR={0:(8,0,25,20),1:(38,0,46,28),2:(42,0,48,30),3:(44,0,50,30),4:(46,0,52,32)}
if do('navalgun'):
    for s,x,ph,e in(('L',-1,118,(-.24,.12,-.46)),('R',1,-62,(.26,.18,-.62))):
        a=math.radians(ph); c=np.array([x*(.088+.004+.082),.640+math.cos(a)*.118,-.262+math.sin(a)*.118]); P=Prim().cap(c-[x*.060,0,0],c+[x*.056,0,0],.0182).box((.012,.05,.05),c-[x*.082,0,0]); put('navalgun','crank'+s,s,P,c+np.array([0,-.004,.0182]),(0,.30,-.95),(0,.95,.30),e,gp=c,nd='wheel',fing=BAR)
if do('m2hb'):
    for s,x in(('L',-1),('R',1)):
        c=np.array([x*2.72,-3.55,-.55])*I; P=Prim().cap(c-[0,0,.056],c+[0,0,.056],.0171).box((.078,.016,.136),(0,-.008,-.018)).cap((0,-.014,.009),(0,-.104,.009),.0267).box((.094,.004,.040),(0,-.070,-.012)).box((.10,.035,.009),(x*.050,-.082,.052)).box((.10,.035,.009),(x*.050,-.082,-.080))
        put('m2hb','spade'+s,s,P,c+np.array([x*.0165,-.007,.004]),(-x*.86,.50,0),(x*.50,.86,.04),(x*.25,-.42,-.24),targets={0:((x*.030,-.0755,.004),1.6)},fing={**BAR,0:(-5,10,5,5)},webw=.8)
if do('m1919'):
    a=np.array([0,-1.15,-1.70])*I; b=np.array([0,-2.25,-4.60])*I; P=Prim().cap(a,b,.0158).box((.060,.011,.100),(0,-.005,-.018)).cap((0,-.012,-.0076),(0,-.076,-.0076),.0225).box((.012,.012,.026),(0,-.013,-.053)); m=a*.52+b*.48
    put('m1919','pgrip','R',P,m+np.array([.0145,-.0065,.006]),(-.82,.55,.12),(.52,.80,-.24),(.22,-.36,-.30),targets={1:((.0060,-.0080,-.0560),1.6)},fing={**BAR,1:(22,0,40,20)},webw=1.0)
    w=np.array([.10,1.35,-6.75])*I; P=Prim().cap(w-[0,0,.012],w+[0,0,.030],.0262); put('m1919','wheel','L',P,w+np.array([-.0245,-.009,.006]),(.93,.36,.0),(-.33,.92,.18),(-.22,-.34,-.34),fing=BAR,contact=(.6,1,1,1,.8))
if do('rr75'):
    CX,CZ=.245,-.205; hx,hy,hz=CX-.150,.405,CZ-.095; P=Prim().cap((hx,hy-.001,hz+.034),(hx,hy-.020,hz-.066),.0168).box((.012,.010,.030),(hx,hy+.024,hz+.014)).cap((CX,0,CZ),(CX,.33,CZ),.082).cap((CX,.33,CZ),(CX,1,CZ),.058).box((.050,.040,.040),(hx+.03,.45,hz+.055)); put('rr75','hgrip','R',P,(hx+.0155,hy-.017,hz-.012),(-.84,.53,.05),(.50,.84,-.12),(.30,.06,-.56),targets={1:((hx+.003,hy+.036,hz+.012),1.6)},fing={**BAR,1:(22,0,40,20)},webw=1.0)
    W=np.array([-.062,.470,-.345]); a=math.radians(100); c=np.array([W[0]-.066-.047,W[1]+math.cos(a)*.066,W[2]+math.sin(a)*.066]); P=Prim().cap(c-[.034,0,0],c+[.034,0,0],.0150).box((.016,.150,.150),(W[0]-.066,W[1],W[2])); put('rr75','wheelL','L',P,c+np.array([-.002,-.004,.0150]),(0,.30,-.95),(0,.95,.30),(-.30,.05,-.60),gp=c,nd='wheel',fing=BAR)
if do('binocular'):
    for s,x in(('L',-1),('R',1)):
        P=Prim()
        for y0,y1,xx,r in((-.016,.034,.0345,.0222),(-.016,.034,.0545,.0222),(.040,.096,.0555,.0222),(-.055,-.02,.0325,.0180)): P.cap((x*xx,y0+r*.6,0),(x*xx,y1-r*.6,0),r); 
        P.box((.045,.048,.0440),(x*.0445,.008,0),.004).cap((0,-.012,.009),(0,.034,.009),.0085); put('binocular','bino'+s,s,P,(x*.0770,.034,-.006),(-x*.97,.0,.18),(-x*.05,.62,.78),(x*.21,-.24,-.24),fing={0:(5,0,12,10),1:(40,0,48,24),2:(44,0,50,26),3:(48,0,52,28),4:(50,0,54,30)},contact=(1,1,1,1,1),webw=.3)
if do('m1919') or do('m2hb'):   # 장전 손잡이를 거는 오른손
    for w,c,r in(('m1919',(1.20+.95,6.35,-.62),.0074),('m2hb',(1.80+1.35,9.8,-.72),.0112)):
        if not do(w): continue
        c=np.array(c)*I; put(w,'charge','R',Prim().cap(c-[.022,0,0],c+[.022,0,0],r).box((.024,.24,.10),(c[0]-.040,c[1]-.02,0)),c+np.array([.004,-.004,r]),(0,.45,-.89),(-.10,.88,.45),(.30,-.16,-.20),gp=c,nd='bolt',fing={0:(8,0,25,20),1:(48,0,62,36),2:(52,0,64,38),3:(54,0,66,38),4:(56,0,66,40)},contact=(.3,1,1,.7,.3),palmw=.3,webw=0)
if do('bazooka'):
    P=Prim().cap((0,-.040,-.072),(0,-.064,-.158),.0178).cap((0,-.8,0),(0,.7,0),.047).box((.036,.150,.030),(0,.005,-.057)).box((.010,.008,.030),(0,.007,-.083)); put('bazooka','pgrip','R',P,(.0170,-.058,-.112),(-.84,.53,.08),(.50,.82,-.20),(.24,-.34,-.34),targets={1:((.002,.016,-.086),1.6)},fing={**BAR,1:(22,0,40,20)},webw=1.0)
    P=Prim().cap((0,.0,0),(0,.7,0),.0476); put('bazooka','sup','L',P,(-.010,.300,-.0476),(.22,-.02,.97),(.80,.58,-.18),(-.26,-.02,-.30),fing={0:(0,8,8,8),1:(24,0,32,20),2:(26,0,34,20),3:(28,0,36,22),4:(30,0,38,24)},webw=.4)
