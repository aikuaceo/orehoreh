"""자세 만들기. KayKit 동작에서 몸통·다리를 가져오고, 무기는 '몸 기준 자리'로 놓은 뒤 팔을 푼다."""
import numpy as np
from math import *
from geo import rx, ry, rz, nrm
from rig import Rig, frame, limb, ik, K
RIG=Rig(); V=lambda *a: np.array(a,float)
UA,FA=5.2,5.0; SHX,SHY=6.8,2.6
TH,SN=4.35,3.05      # 허벅지·정강이 길이
HIP=7.75             # 선 자세의 엉덩이 높이
YAWS=(0,45,90,135,180)

def lerp(a,b,u): return a+(b-a)*u
def rblend(A,B,u):
    """회전 두 개를 섞는다(작은 각도용)."""
    M=A*(1-u)+B*u; x=nrm(M[:,0]); z=nrm(np.cross(x,M[:,1])); return np.stack([x,np.cross(z,x),z],1)

def side(i): a=radians(YAWS[i]); return V(cos(a),0,sin(a))      # 화면 오른쪽
def toward(i): a=radians(YAWS[i]); return V(-sin(a),0,cos(a))   # 보는 사람 쪽

class Pose:
    """hips, chest, head: (R,P) · 발목 ank{l,r}: (R,P) · 무릎 방향 kn{l,r} · wpn: (R,P) 또는 None · 손 목표 ha{l,r}"""
    def __init__(s,clip=None,u=0.,t=None):
        p=RIG.pose(clip,u,t); s.hR,s.hP=p['hips']; s.cR,s.cP=p['chest']; s.nR,s.nP=p['head']; s.hP=s.hP.copy();s.cP=s.cP.copy();s.nP=s.nP.copy()
        s.ft={};s.kn={};s.hand={};s.elb={};s.handR={}
        for k in 'lr':
            s.ft[k]=[p['foot.'+k][0],p['foot.'+k][1].copy()]; hj=p['upperleg.'+k][1]; kn=p['lowerleg.'+k][1]; an=p['foot.'+k][1]
            m=(hj+an)/2; d=kn-m; s.kn[k]=d if np.linalg.norm(d)>.25 else V(0,0,1)
            sg=1 if k=='l' else -1; sh=p['upperarm.'+k][1]; wr=p['wrist.'+k][1]; el=p['lowerarm.'+k][1]
            mine=s.cP+s.cR@V(sg*SHX,SHY,0); q=(UA+FA)/(.502*K); s.hand[k]=mine+(wr-sh)*q; s.elb[k]=(el-(sh+wr)/2)+V(0,-.01,0)
        s.stretch=1.; s.packlag=V(0,0,0); s.bayonet=False; s.wpn=None; s.grip=dict(r=V(0,-.8,-.4),l=V(0,-.6,8.0)); s.use='lr'; s.yaw=0.; s.off=V(0,0,0); s.extra={}; s.face='norm'
    # --- 몸 고치기 ---
    def up(s,dx=0,dy=0,dz=0,head=True):
        d=V(dx,dy,dz); s.hP+=d; s.cP+=d; s.nP+=d; 
        for k in 'lr': s.hand[k]=s.hand[k]+d
        return s
    def breathe(s,dy,hy=None): s.cP=s.cP+V(0,dy,0); s.nP=s.nP+V(0,dy if hy is None else hy,0); return s
    def lean(s,ax=0,ay=0,az=0,at=None):
        """윗몸을 허리에서 기울인다(ax 앞으로 숙임, ay 돌림, az 옆으로)."""
        Q=ry(ay)@rx(ax)@rz(az); o=s.hP+V(0,2,0) if at is None else at
        s.cR=Q@s.cR; s.cP=o+Q@(s.cP-o); s.nR=Q@s.nR; s.nP=o+Q@(s.nP-o)
        for k in 'lr': s.hand[k]=o+Q@(s.hand[k]-o)
        return s
    def twist(s,ay): return s.lean(0,ay,0)
    def head(s,ax=0,ay=0,az=0,abs_=False): s.nR=(ry(ay)@rx(ax)@rz(az))@(np.eye(3) if abs_ else s.nR); return s
    def headflat(s,k=1.): s.nR=rblend(s.nR,np.eye(3),k); return s
    def foot(s,k,x,y,z,pitch=0,yaw=0): s.ft[k]=[ry(yaw)@rx(pitch),V(x,y+2.45,z)]; return s
    def knee(s,k,*d): s.kn[k]=V(*d); return s
    # --- 무기 ---
    def gun(s,pos,d,up=(0,1,0),chest=True,roll=0):
        """pos: 가슴 기준 오른손 자리, d: 총구 방향"""
        F=frame(d,up)@rz(roll)
        s.wpn=(s.cR@F,s.cP+s.cR@V(*pos)) if chest else (F,V(*pos)); return s
    def shiftgun(s,dx=0,dy=0,dz=0): s.wpn=(s.wpn[0],s.wpn[1]+s.wpn[0]@V(dx,dy,dz)); return s
    def frames(s,scaleY=1.):
        f={}; f['hips']=(s.hR,s.hP); f['chest']=(s.cR,s.cP); f['head']=(s.nR,s.nP)
        for k,sg in (('l',1),('r',-1)):
            hj=s.hP+s.hR@V(sg*3.3,1.9,0); FR,an=s.ft[k]; a=an+0.
            kn,a2=ik(hj,a,TH,SN,s.kn[k]); fwd=s.kn[k] if np.linalg.norm(s.kn[k])>1e-3 else FR@V(0,0,1)
            f['th'+k]=(limb(hj,kn,fwd),hj); f['sh'+k]=(limb(kn,a2,fwd),kn); f['ft'+k]=(FR,a2)
            sh=s.cP+s.cR@V(sg*SHX,SHY,0)
            if s.wpn is not None and k in s.use: tgt=s.wpn[1]+s.wpn[0]@s.grip[k]; pole=s.elb.get('P'+k); pole=s.cR@V(sg*.9,-1.,-.35) if pole is None else pole
            else: tgt=s.hand[k]; pole=s.elb[k]
            e,h=ik(sh,tgt,UA*s.stretch,FA*s.stretch,pole); fr=s.cR@V(0,0,1)
            f['ua'+k]=(limb(sh,e,fr),sh); f['fa'+k]=(limb(e,h,fr),e); f['ha'+k]=(limb(e,h,fr),h)
        if s.wpn is not None:
            f['wpn']=s.wpn
            if s.bayonet: f['bay']=s.wpn
        f['pack']=(s.cR,s.cP+s.packlag)
        if 'shv' not in s.extra: f['bshv']=f['pack']      # 등에 꽂은 삽은 손에 들면 사라진다
        f.update(s.extra)
        if s.yaw or s.off.any():
            Q=ry(s.yaw); f={k:(Q@R,Q@P+s.off) for k,(R,P) in f.items()}
        return f
