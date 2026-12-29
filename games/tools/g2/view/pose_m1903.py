# M1903 계열 손 자세 → art/g2view/<이름>_pose.json   python -I pose_m1903.py <이름> [다시 풀 자세 이름들...]
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from grip import *
name=sys.argv[1] if len(sys.argv)>1 else 'm1903a4'; npz=ART+name+'.npz'; only=set(sys.argv[2:]); t0=time.time(); sk=('sling','slingloop'); PF=ART+name+'_pose.json'; CF=ART+name+'_pose_x.json'
out=json.load(open(PF)) if os.path.exists(PF) and only else {}; XS=json.load(open(CF)) if os.path.exists(CF) else {}; do=lambda n: not only or n in only
def put(n,S,h,**k): out[n]=dict(h.data(),**k); XS[n]=dict(x=S.x.tolist(),R=h.R.tolist(),t=h.t.tolist()); json.dump(out,open(PF,'w')); json.dump(XS,open(CF,'w')); print('==',n,'%.1fs'%(time.time()-t0),flush=True)
C3=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); g3=lambda h,p: (C3@h.R.T@(np.array(p)-h.t)).round(5).tolist()     # 무기 좌표의 점 → 손 좌표(three)
R=Solver('R'); eR=(.24,-.32,-.08)
if do('gripR') or do('gripR_out'):
    A=SDF(npz,(-.075,-.19,-.15),(.075,.05,.045),names=sk); print('sdf',A.g.shape,'%.1fs'%(time.time()-t0)); K=dict(targets={1:((.05*I,.02*I,-2.18*I),2.0)},contact=(1,.1,1,1,1),webw=1.0,elbow=eR,fing={0:(5,-10,15,10),1:(28,2,38,20)})
    h,best=multi(R,A,[(.72*I,-3.8*I,-1.8*I)],[(-.05,.90,-.42),(-.02,.75,-.66)],[(-1,.1,.0),(-.85,.1,-.45)],**K); put('gripR',R,h); xg=R.x.copy(); hR,ht=h.R.copy(),h.t.copy()
    # 방아쇠울 밖으로 편 검지
    R.solve(A,(0,0,0),(0,0,1),(0,1,0),x0=xg,it=1,verbose=False) if False else None
    R.R0=None; h2=R.solve(A,best[1],best[2],best[3],**dict(K,targets={1:((.62*I,1.55*I,-1.62*I),2.0)},x0=xg,fix=('hand',0,2,3,4),keep=.0,fing={1:(8,2,12,8)})); put('gripR_out',R,h2)
L=Solver('L'); eL=(-.26,-.02,-.26)
if do('foreL'):
    B=SDF(npz,(-.075,.08,-.12),(.075,.42,.06),names=sk); h=L.solve(B,(-.05*I,9.4*I,-1.75*I),(.30,-.05,.95),(.72,.66,-.10),webw=.5,elbow=eL,fing={0:(0,0,10,10)}); put('foreL',L,h)
# ---- 노리쇠 ----
kn=np.array([1.44,.36,-1.44])*I; turn=lambda a: np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]])
def bolt(n,ang,back,cands,tg,elbow,**k):
    M={'bolt':(turn(r_(ang)),np.array([0,-back,0])),'cock':(np.eye(3),np.array([0,-back,0]))}; c=turn(r_(ang))@kn+[0,-back,0]; S=SDF(npz,c-[.10,.13,.12],c+[.13,.10,.10],names=sk,moved=M,h=.0026); T={f:(c+np.array(v)*I,w) for f,(v,w) in tg.items()}; L=[]
    pl=lambda nn: c-np.array(nn)/np.linalg.norm(nn)*.42*I
    for nn,ff in cands: R.solve(S,pl(nn),nn,ff,targets=T,elbow=elbow,**dict(k,it=9,rounds=1,verbose=False)); L.append((R.cost,nn,ff))
    L.sort(key=lambda a:a[0]); print(n,[(round(a[0]),a[1],a[2]) for a in L]); h=R.solve(S,pl(L[0][1]),L[0][1],L[0][2],targets=T,elbow=elbow,**k); put(n,R,h,g=g3(h,c),nd='bolt',gp=(C3@kn).round(5).tolist())
kw=dict(palmw=.12,webw=0,contact=(.5,.9,.5,.0,.0),point=(.012,.105,-.020),fing={0:(10,0,25,25),1:(42,0,55,30),2:(48,0,60,35),3:(52,0,64,38),4:(55,0,66,40)},free=.35)
if do('boltA'): bolt('boltA',0,0,[((-.45,.15,.88),(-.55,.82,-.05))],{0:((.05,-.44,.18),1.2),1:((-.15,.42,-.12),.5)},(.26,-.24,-.16),**kw)
if do('boltB'): bolt('boltB',90,0,[((-1,.15,.1),(-.2,.75,.62)),((-.85,.3,-.4),(-.2,.6,.75)),((-.9,.2,.45),(-.1,.9,.35)),((-.75,.5,.3),(-.5,.5,.7))],{0:((.12,-.44,.05),1.2),1:((.05,.44,-.02),.6)},(.24,-.26,-.12),**kw)
# ---- 한 발씩 넣기: 총알을 엄지·검지·중지로 쥐고 약실 위로 ----
def load(n,z,**k):
    c=np.array([.02,4.15,z])*I; M={'bolt':(turn(r_(90)),np.array([0,-3.55*I,0])),'cock':(np.eye(3),np.array([0,-3.55*I,0]))}; S=SDF(npz,(-.06,.02,-.06),(.17,.20,.10),names=sk+('elev',),moved=M,h=.0026); S.capsule(c+np.array([0,-1.5*I,0]),c+np.array([0,1.2*I,0]),.225*I)
    h=R.solve(S,c+np.array([.55,-.4,.5])*I,(-.75,.15,-.60),(-.35,.90,-.05),targets={0:(c+np.array([-.02,-1.1,.34])*I,1.6),1:(c+np.array([.05,.95,.30])*I,1.4),2:(c+np.array([.34,.35,-.02])*I,1.0)},elbow=(.26,-.20,-.10),palmw=.0,webw=0,contact=(.5,.4,.4,0,0),point=(.010,.120,-.030),fing={0:(12,0,20,20),1:(30,0,35,18),2:(36,0,42,22),3:(50,0,60,35),4:(55,0,62,36)},free=.2,**k); put(n,R,h,g=g3(h,c),nd='round',gp=[0,0,round(-1.6*I,5)])
if do('load'): load('load',.62)
