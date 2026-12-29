# M1 개런드 손 자세 → art/g2view/m1c_pose.json   python -I pose_m1.py [자세 이름들...]
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from grip import *
name='m1c'; only=set(sys.argv[1:]); t0=time.time(); z=dict(np.load(ART+name+'_geo.npz')); sk=(); PF=ART+name+'_pose.json'; CF=ART+name+'_pose_x.json'; X0=json.load(open(ART+'m1903a4_pose_x.json'))
out=json.load(open(PF)) if os.path.exists(PF) else {}; XS=json.load(open(CF)) if os.path.exists(CF) else {}; do=lambda n: not only or n in only
def put(n,S,h,**k): out[n]=dict(h.data(),**k); XS[n]=dict(x=S.x.tolist(),R=h.R.tolist(),t=h.t.tolist()); json.dump(out,open(PF,'w')); json.dump(XS,open(CF,'w')); print('==',n,'%.1fs cpu %.1f'%(time.time()-t0,time.process_time()),flush=True)
C3=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); g3=lambda h,p: (C3@h.R.T@(np.array(p)-h.t)).round(5).tolist(); st=lambda n,d: (np.array(X0[n]['R']),np.array(X0[n]['t'])+np.array(d)*I)
OFF=('round','lens','clip','clipe','wrap','sniper'); R=Solver('R'); eR=(.24,-.32,-.08); Z=(0,0,0)
if do('gripR') or do('gripR_out'):
    A=SDF(z,(-.075,-.19,-.165),(.075,.05,.045),skip=OFF); print('sdf',A.g.shape,'%.1fs'%(time.time()-t0)); K=dict(contact=(1,.1,1,1,1),webw=1.0,elbow=eR,fing={0:(5,-10,15,10),1:(28,2,38,20)},it=10,rounds=1); x=np.array(X0['gripR']['x']); x[:6]=0
    h=R.solve(A,Z,(-1,.1,0),(-.05,.9,-.42),x0=x,start=st('gripR',(0,-.12,-.40)),targets={1:((.05*I,-.10*I,-2.58*I),2.0)},**K); put('gripR',R,h); xg=R.x.copy(); s0=(h.R.copy(),h.t.copy()); xg[:6]=0
    h=R.solve(A,Z,(-1,.1,0),(-.05,.9,-.42),x0=xg,start=s0,targets={1:((.66*I,1.45*I,-1.75*I),2.0)},**dict(K,fing={1:(8,2,12,8)}),fix=('hand',0,2,3,4)); put('gripR_out',R,h)
if do('foreL'):
    L=Solver('L'); eL=(-.26,-.02,-.26); B=SDF(z,(-.075,.08,-.12),(.075,.42,.06),skip=OFF); h=L.solve(B,(-.05*I,9.6*I,-1.72*I),(.30,-.05,.95),(.72,.66,-.10),webw=.5,elbow=eL,fing={0:(0,0,10,10)},hold=1.0,it=16,rounds=1); put('foreL',L,h)
BK=np.array([0,-.099,0]); OP={'bolt':(np.eye(3),BK),'oprod':(np.eye(3),BK)}
if do('clipIn'):   # 클립을 쥐고 약실 위로
    c=np.array([0,3.45,1.15])*I; S=SDF(z,(-.07,.0,-.05),(.19,.20,.13),skip=('round','lens','wrap','sniper'),moved=dict(OP,clip=(np.eye(3),c-np.array([1.0,0,0])),clipe=(np.eye(3),c-np.array([1.0,0,0]))),h=.0026)
    h=R.solve(S,c+np.array([1.25,-.9,.9])*I,(-.75,.15,-.60),(-.35,.90,-.05),targets={0:(c+np.array([-.05,-.75,1.12])*I,1.6),1:(c+np.array([.58,1.05,.25])*I,1.4),2:(c+np.array([.58,.55,-.25])*I,1.1)},elbow=(.26,-.20,-.10),palmw=.05,webw=0,contact=(.6,.6,.6,.2,0),point=(.012,.105,-.026),fing={0:(8,0,15,15),1:(28,0,30,18),2:(34,0,40,22),3:(46,0,56,32),4:(52,0,60,36)},free=.2,it=14); put('clipIn',R,h,g=g3(h,c),nd='clip',gp=[0,0,0])
if do('thumbPush'):   # 클립을 엄지로 끝까지 눌러 넣기
    c=np.array([0,3.45,-.72])*I; S=SDF(z,(-.07,.0,-.09),(.19,.22,.10),skip=('round','lens','wrap','sniper'),moved=dict(OP,clip=(np.eye(3),c-np.array([1.0,0,0])),clipe=(np.eye(3),c-np.array([1.0,0,0]))),h=.0026)
    h=R.solve(S,np.array([1.9,2.6,.55])*I,(-.80,.10,-.55),(-.20,.95,-.15),targets={0:(c+np.array([.02,-.35,1.06])*I,1.8)},elbow=(.26,-.20,-.06),palmw=.05,webw=0,contact=(.3,.4,.4,.3,0),point=(.012,.100,-.026),fing={0:(20,0,12,5),1:(24,0,34,18),2:(34,0,44,24),3:(44,0,54,32),4:(50,0,58,36)},free=.2,it=14); put('thumbPush',R,h)
if do('opRod'):   # 작동대 손잡이를 검지·중지로 걸어 뒤로
    k=np.array([1.50,4.62,.36])*I; S=SDF(z,k-[.10,.13,.10],k+[.13,.10,.12],skip=OFF,h=.0026); L_=[]; K=dict(targets={1:(k+np.array([-.10,.36,-.10])*I,1.6),2:(k+np.array([.02,.36,-.62])*I,.7)},elbow=(.26,-.22,-.14),palmw=.1,webw=0,contact=(.1,.9,.6,.2,0),point=(.012,.095,-.022),fing={0:(5,10,15,15),1:(40,0,60,34),2:(46,0,64,36),3:(52,0,66,38),4:(55,0,66,40)},free=.35)
    for nn,ff in [((-.55,.55,-.45),(-.55,.55,.35)),((-.85,.35,-.30),(-.15,.85,.35))]: R.solve(S,k-np.array(nn)/np.linalg.norm(nn)*.55*I,nn,ff,**dict(K,it=7,rounds=1,verbose=False)); L_.append((R.cost,nn,ff))
    L_.sort(key=lambda a:a[0]); nn,ff=L_[0][1:]; h=R.solve(S,k-np.array(nn)/np.linalg.norm(nn)*.55*I,nn,ff,it=12,**K); put('opRod',R,h,g=g3(h,k),nd='oprod',gp=(C3@k).round(5).tolist())
