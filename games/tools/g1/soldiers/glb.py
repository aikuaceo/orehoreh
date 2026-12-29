"""아주 작은 GLB 읽기 도구(뼈대와 동작만). KayKit 동작(CC0)에서 관절 회전을 꺼내는 데 쓴다."""
import json, struct, numpy as np

CT = {5120:(np.int8,1),5121:(np.uint8,1),5122:(np.int16,2),5123:(np.uint16,2),5125:(np.uint32,4),5126:(np.float32,4)}
NC = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}

class GLB:
    def __init__(s, path):
        b = open(path,'rb').read()
        assert b[:4]==b'glTF'
        o=12; s.js=None; s.bin=b''
        while o<len(b):
            n,t=struct.unpack('<II',b[o:o+8]); d=b[o+8:o+8+n]; o+=8+n
            if t==0x4E4F534A: s.js=json.loads(d)
            elif t==0x004E4942: s.bin=d
        s.nodes=s.js['nodes']; s.names=[n.get('name','') for n in s.nodes]
        s.parent=[-1]*len(s.nodes)
        for i,n in enumerate(s.nodes):
            for c in n.get('children',[]): s.parent[c]=i
    def acc(s,i):
        a=s.js['accessors'][i]; bv=s.js['bufferViews'][a['bufferView']]
        dt,sz=CT[a['componentType']]; nc=NC[a['type']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride',0) or sz*nc
        if st==sz*nc: r=np.frombuffer(s.bin,dt,a['count']*nc,off).reshape(a['count'],nc)
        else: r=np.stack([np.frombuffer(s.bin,dt,nc,off+k*st) for k in range(a['count'])])
        r=r.astype(np.float64) if dt==np.float32 else r
        if a.get('normalized'): r=r/np.iinfo(dt).max
        return r
    def anims(s): return {a.get('name'):a for a in s.js.get('animations',[])}

def slerp(a,b,t):
    d=float(np.dot(a,b))
    if d<0: b=-b; d=-d
    if d>0.9995: q=a+(b-a)*t
    else:
        th=np.arccos(d); q=(np.sin((1-t)*th)*a+np.sin(t*th)*b)/np.sin(th)
    return q/np.linalg.norm(q)

class Clip:
    def __init__(s,g,a):
        s.tr={}; s.dur=0
        for ch in a['channels']:
            sm=a['samplers'][ch['sampler']]; T=g.acc(sm['input'])[:,0]; V=g.acc(sm['output'])
            if sm.get('interpolation')=='CUBICSPLINE': V=V.reshape(len(T),3,-1)[:,1]
            s.tr[(g.names[ch['target']['node']],ch['target']['path'])]=(T,V,sm.get('interpolation','LINEAR')); s.dur=max(s.dur,float(T[-1]))
    def get(s,node,path,t,default=None):
        k=s.tr.get((node,path))
        if k is None: return default
        T,V,m=k
        if t<=T[0]: return V[0]
        if t>=T[-1]: return V[-1]
        i=int(np.searchsorted(T,t,side='right'))-1; u=(t-T[i])/(T[i+1]-T[i])
        if m=='STEP': return V[i]
        if path=='rotation': return slerp(V[i],V[i+1],u)
        return V[i]+(V[i+1]-V[i])*u
