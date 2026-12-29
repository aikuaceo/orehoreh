# MakeHuman(CC0) 기본 몸에서 팔뚝+손만 꺼내 npz 로 저장한다.  python -I arm_extract.py out.npz
import json,gzip,sys,numpy as np
D='/work/anny/anny/data/mpfb2/'
V=[];F=[];VT=[];FT=[];grp=None;body=[]
for l in open(D+'3dobjs/base.obj'):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('vt '): VT.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('g '): grp=l.split()[1]
    elif l.startswith('f ') :
        t=[p.split('/') for p in l.split()[1:]]
        if grp=='body': F.append([int(a[0])-1 for a in t]); FT.append([int(a[1])-1 for a in t])
V=np.array(V); VT=np.array(VT)
def target(p,w):
    global V
    for l in gzip.open(D+'targets/'+p+'.target.gz','rt'):
        if l.startswith('#') or not l.strip(): continue
        a=l.split(); V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
target('macrodetails/asian-male-young',1.0)
target('macrodetails/universal-male-young-averagemuscle-averageweight',.7)
target('macrodetails/universal-male-young-maxmuscle-averageweight',.3)
rig=json.load(open(D+'rigs/standard/rig.game_engine.json')); W=json.load(open(D+'rigs/standard/weights.game_engine.json'))['weights']
G=json.load(open(D+'mesh_metadata/basemesh_vertex_groups.json'))
def cube(n):
    idx=[i for a,b in G[n] for i in range(a,b+1)]; return V[idx].mean(0)
bones=['lowerarm_l','hand_l']+[f'{f}_0{i}_l' for f in ['thumb','index','middle','ring','pinky'] for i in (1,2,3)]
H={};T={}
for b in bones: H[b]=cube(rig[b]['head']['cube_name']); T[b]=cube(rig[b]['tail']['cube_name'])
sc=0.1  # 데시미터 → 미터
elbow=H['lowerarm_l'];
wmat=np.zeros((len(V),len(bones)))
for j,b in enumerate(bones):
    for i,w in W[b]: wmat[i,j]=w
keep=wmat.sum(1)>0.02
sel=[k for k,f in enumerate(F) if all(keep[i] for i in f)]
used=sorted({i for k in sel for i in F[k]}); m={a:i for i,a in enumerate(used)}
Fo=[[m[i] for i in F[k]] for k in sel]; uv=[[VT[i].tolist() for i in FT[k]] for k in sel]
Vo=V[used]*sc; We=wmat[used]; print('verts',len(Vo),'faces',len(Fo),'quads',sum(len(f)==4 for f in Fo))
np.savez(sys.argv[1],V=Vo,F=np.array(Fo),W=We,bones=np.array(bones),heads=np.array([H[b] for b in bones])*sc,tails=np.array([T[b] for b in bones])*sc,UV=np.array(uv))
print('forearm len',np.linalg.norm(H['hand_l']-H['lowerarm_l'])*sc,'hand to mid tip',np.linalg.norm(T['middle_03_l']-H['hand_l'])*sc)
for b in bones: print(b,(H[b]*sc).round(4),(T[b]*sc).round(4))
