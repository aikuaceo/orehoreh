# 소매 천 시뮬레이션: 팔 위에 넉넉한 통천을 씌우고 길이 방향으로 밀어 접히게 한다 → art/g2view/sleeve_<이름>.npz (격자 위치)
# python -I sleeve_sim.py <이름> [nu nv frames] ; 표준 자세(손목 원점, -Y 가 팔꿈치 쪽)
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
G=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')); ART=G+'/art/g2view/'
import json
P=dict(field=dict(L=.43,over=1.23,twist=24,loose=1.0,bend=45,stiff=70,seed=3,grav=(0,0,-1.2),n=(46,60)), hbt=dict(L=.43,over=1.20,twist=16,loose=.96,bend=16,stiff=40,seed=8,grav=(0,0,-1.0),n=(56,76)), winter=dict(L=.43,over=1.15,twist=12,loose=1.17,bend=170,stiff=90,seed=5,grav=(0,0,-.9),n=(40,50)))
name=sys.argv[1]; c=P[name.split('-')[0]]; c.update(json.loads(os.environ.get('OV','{}'))); nu,nv,fr=(int(x) for x in sys.argv[2:5]) if len(sys.argv)>4 else (*c['n'],60); t0=time.time(); K=4.0   # 확대해서 계산
reset(); L=c['L']; rs=np.random.RandomState(c['seed'])
def arm_r(d): return np.interp(d,[-.03,0,.04,.10,.18,.26,.32,.45],[.030,.0305,.031,.036,.0425,.046,.047,.050]),np.interp(d,[-.03,0,.04,.10,.18,.26,.32,.45],[.022,.023,.0255,.032,.039,.0435,.046,.049])
def slv_r(d): l=c['loose']; return np.interp(d,[0,.055,.075,.14,.25,.36,.45],[.0410,.0415,.0475*l,.0545*l,.0600*l,.0600*l,.0560*l]),np.interp(d,[0,.055,.075,.14,.25,.36,.45],[.0345,.0350,.0420*l,.0500*l,.0570*l,.0575*l,.0535*l])
# 팔(부딪힘용)
secs=[]
for d in np.linspace(-.03,.62,40): rx,rz=arm_r(d); secs.append([(math.cos(t)*rx*K,-d*K,(math.sin(t)*rz-.002)*K) for t in np.linspace(0,2*math.pi,32,endpoint=False)])
arm=loft('arm',secs,'olive',1,180,cap0=True,cap1=True); fixn(arm)
# 통천: 소매 끝 5.5cm 는 빳빳한 단
v=np.linspace(0,1,nv); d0=np.where(v<.12,v/.12*.055,.055+(v-.12)/.88*(L-.055)); d1=np.where(d0<.055,d0,.055+(d0-.055)*c['over']); th=np.linspace(0,2*math.pi,nu,endpoint=False)-math.pi/2; V0=[];V1=[]
for i in range(nv):
    rx,rz=slv_r(d0[i]); rx1,rz1=rx,rz; tw=math.radians(c['twist'])*max(0,(d0[i]-.055)/(L-.055))
    for t in th:
        V0.append((math.cos(t)*rx*K,-d1[i]*K,(math.sin(t)*rz-.002)*K)); V1.append((math.cos(t+tw)*rx*K,-d0[i]*K,(math.sin(t+tw)*rz-.002)*K))
V0=np.array(V0); V1=np.array(V1); jit=rs.randn(*V0.shape)*.0006*K; fr_=np.repeat(d0>.06,nu)&np.repeat(d0<L-.02,nu); V0[fr_]+=jit[fr_]
F=[(i*nu+k,i*nu+(k+1)%nu,(i+1)*nu+(k+1)%nu,(i+1)*nu+k) for i in range(nv-1) for k in range(nu)]
ob=mesh_obj('slv',V0,F,None,'olive',1,180); fixn(ob); ob.shape_key_add(name='Basis'); sk=ob.shape_key_add(name='short'); sk.data.foreach_set('co',V1.astype(np.float32).ravel())
S=bpy.context.scene; S.frame_start=1; S.frame_end=fr; S.gravity=tuple(g*2.2 for g in c['grav'])
sk.value=0; sk.keyframe_insert('value',frame=1); sk.value=1; sk.keyframe_insert('value',frame=int(fr*.72))
g=ob.vertex_groups.new(name='pin')
for i in range(nv):
    w=1.0 if d0[i]<.052 else (.35 if d0[i]<.060 else (1.0 if d0[i]>L-.012 else 0))
    if w>0: g.add([i*nu+k for k in range(nu)],w,'REPLACE')
arm.modifiers.new('c','COLLISION'); arm.collision.thickness_outer=.006*K/4; arm.collision.cloth_friction=14
m=ob.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=6; s.mass=.35; s.air_damping=2.2; s.tension_stiffness=c['stiff']; s.compression_stiffness=c['stiff']; s.shear_stiffness=6; s.bending_model='ANGULAR'; s.bending_stiffness=c['bend']; s.tension_damping=12; s.compression_damping=12; s.shear_damping=8; s.bending_damping=2; s.vertex_group_mass='pin'; s.pin_stiffness=1
cs=m.collision_settings; cs.use_collision=True; cs.collision_quality=3; cs.distance_min=.006*K/4; cs.use_self_collision=True; cs.self_distance_min=.004*K/4; cs.self_friction=8; m.point_cache.frame_start=1; m.point_cache.frame_end=fr
dg=bpy.context.evaluated_depsgraph_get()
for f in range(1,fr+1):
    S.frame_set(f)
    if f%10==0: print('frame',f,'%.1fs'%(time.time()-t0),flush=True)
ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=ev.to_mesh(); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(nv,nu,3)/K
np.savez(ART+'sleeve_'+name+'.npz',P=co,d=d0,L=L); print('ok',co.min((0,1)),co.max((0,1)))
