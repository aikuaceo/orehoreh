"""뼈대와 자세. KayKit 동작(CC0)을 도트 단위로 줄여 읽고, 팔은 무기 손잡이에 맞춰 다시 푼다."""
import os, numpy as np
from math import *
from glb import GLB, Clip
from geo import nrm, rx, ry, rz
D=os.environ.get('KAYKIT') or os.path.abspath(os.path.join(os.path.dirname(__file__),'../../../../pk/_nice2dev_assets-3d-games/package/files/kaykit-animations'))+'/'
K=17.5      # KayKit 1 단위 = 17.5 도트

def qm(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])

class Rig:
    def __init__(s):
        s.g=GLB(D+'mannequin-medium.glb'); s.clips={}
        for n in ('combat-melee','combat-ranged','general','movement-advanced','movement-basic','simulation','special','tools'):
            h=GLB(D+f'rig-medium-{n}.glb')
            for k,a in h.anims().items(): s.clips[k]=(h,a)
        s.cache={}; s.rest=s.fk(None,0)
    def clip(s,n):
        if n not in s.cache: h,a=s.clips[n]; s.cache[n]=Clip(h,a)
        return s.cache[n]
    def fk(s,clip,t):
        g=s.g; G={}
        def rec(i,PR,PT):
            n=g.nodes[i]; nm=g.names[i]; T=np.array(n.get('translation',[0,0,0]),float); Q=np.array(n.get('rotation',[0,0,0,1]),float)
            if clip: T=clip.get(nm,'translation',t,T); Q=clip.get(nm,'rotation',t,Q)
            R=PR@qm(Q); P=PT+PR@T; G[nm]=(R,P)
            for c in n.get('children',[]): rec(c,R,P)
        rec(g.names.index('root'),np.eye(3),np.zeros(3)); return G
    def pose(s,name,u=0.,t=None):
        """동작 name 의 u(0..1) 지점 자세. 관절마다 (쉬는 자세 대비 회전, 위치)."""
        if name is None: G=s.rest
        else:
            c=s.clip(name); G=s.fk(c,(u*c.dur) if t is None else t)
        P={}
        for k,(R,p) in G.items(): P[k]=(R@s.rest[k][0].T,p*K)
        return P

def frame(d,up=(0,1,0)):
    """z 축이 d 를 향하고 y 축이 up 쪽인 회전."""
    z=nrm(np.array(d,float)); x=np.cross(np.array(up,float),z); 
    if np.linalg.norm(x)<1e-6: x=np.cross(np.array([0,0,1.]),z)
    x=nrm(x); return np.stack([x,np.cross(z,x),z],1)

def limb(a,b,front):
    """a→b 로 뻗은 팔다리의 틀: -y 가 뻗은 쪽, z 가 앞쪽."""
    y=nrm(np.array(a)-np.array(b)); x=np.cross(y,np.array(front,float))
    if np.linalg.norm(x)<1e-6: x=np.cross(y,np.array([1.,0,0]))
    x=nrm(x); return np.stack([x,y,np.cross(x,y)],1)

def ik(a,t,l1,l2,pole):
    """두 마디 관절 풀기. 돌려주는 값: 가운데 관절, 끝(닿는 곳까지)."""
    a=np.array(a,float); t=np.array(t,float); d=t-a; L=np.linalg.norm(d); m=(l1+l2)*.999
    if L>m: t=a+d/L*m; d=t-a; L=m
    if L<abs(l1-l2)+.2: L=abs(l1-l2)+.2; t=a+nrm(d)*L
    u=nrm(d); p=np.array(pole,float); p=p-u*np.dot(p,u); p=nrm(p) if np.linalg.norm(p)>1e-6 else nrm(np.cross(u,[0,0,1.]))
    c=(l1*l1+L*L-l2*l2)/(2*l1*L); c=max(-1,min(1,c)); return a+u*l1*c+p*l1*sqrt(1-c*c), t
