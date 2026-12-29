# gl_dump.mjs 가 적은 화면을 게임의 진짜 셰이더로 그린다(Mesa llvmpipe, 창·브라우저 없음).
# LIBGL_ALWAYS_SOFTWARE=1 nice /opt/art/bin/python -I gl_draw.py <폴더> [이름…]   → <폴더>/<이름>.png   (SS=2 면 두 배로 그려 줄임)
import ctypes as C, glob, json, os, sys, time, numpy as np
from PIL import Image
D=sys.argv[1]; NM=sys.argv[2:]; SS=int(os.environ.get('SS','2')); TEX=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../art/g3env_c/tex')
E=C.CDLL('libEGL.so.1'); E.eglGetProcAddress.restype=C.c_void_p; E.eglGetProcAddress.argtypes=[C.c_char_p]; E.eglGetPlatformDisplay.restype=C.c_void_p; E.eglGetPlatformDisplay.argtypes=[C.c_uint,C.c_void_p,C.c_void_p]; dpy=E.eglGetPlatformDisplay(0x31DD,None,None); E.eglInitialize.argtypes=[C.c_void_p]*3; E.eglInitialize(dpy,None,None); E.eglBindAPI(0x30A0); cfg=C.c_void_p(); n=C.c_int(); E.eglChooseConfig.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]; E.eglChooseConfig(dpy,(C.c_int*5)(0x3040,0x40,0x3033,0,0x3038),C.byref(cfg),1,C.byref(n)); E.eglCreateContext.restype=C.c_void_p; E.eglCreateContext.argtypes=[C.c_void_p]*4; ctx=E.eglCreateContext(dpy,cfg if n.value else None,None,(C.c_int*5)(0x3098,3,0x30FB,0,0x3038)); E.eglMakeCurrent.argtypes=[C.c_void_p]*4; assert E.eglMakeCurrent(dpy,None,None,ctx)
U,I,P,F,Z=C.c_uint,C.c_int,C.c_void_p,C.c_float,C.c_ssize_t
class GL:
    def __getattr__(s,k):
        r,a=SIG[k]; f=C.CFUNCTYPE(r,*a)(E.eglGetProcAddress(('gl'+k).encode())); setattr(s,k,f); return f
SIG=dict(CreateShader=(U,[U]),ShaderSource=(None,[U,I,P,P]),CompileShader=(None,[U]),GetShaderiv=(None,[U,U,P]),GetShaderInfoLog=(None,[U,I,P,P]),CreateProgram=(U,[]),AttachShader=(None,[U,U]),LinkProgram=(None,[U]),GetProgramiv=(None,[U,U,P]),GetProgramInfoLog=(None,[U,I,P,P]),UseProgram=(None,[U]),GetActiveUniform=(None,[U,U,I,P,P,P,C.c_char_p]),GetActiveAttrib=(None,[U,U,I,P,P,P,C.c_char_p]),GetUniformLocation=(I,[U,C.c_char_p]),GetAttribLocation=(I,[U,C.c_char_p]),Uniform1i=(None,[I,I]),Uniform1fv=(None,[I,I,P]),Uniform2fv=(None,[I,I,P]),Uniform3fv=(None,[I,I,P]),Uniform4fv=(None,[I,I,P]),UniformMatrix3fv=(None,[I,I,C.c_ubyte,P]),UniformMatrix4fv=(None,[I,I,C.c_ubyte,P]),GenBuffers=(None,[I,P]),BindBuffer=(None,[U,U]),BufferData=(None,[U,Z,P,U]),EnableVertexAttribArray=(None,[U]),DisableVertexAttribArray=(None,[U]),VertexAttribPointer=(None,[U,I,U,C.c_ubyte,I,P]),VertexAttribDivisor=(None,[U,U]),VertexAttrib4f=(None,[U,F,F,F,F]),GenVertexArrays=(None,[I,P]),BindVertexArray=(None,[U]),DrawElements=(None,[U,I,U,P]),DrawArrays=(None,[U,I,I]),DrawElementsInstanced=(None,[U,I,U,P,I]),DrawArraysInstanced=(None,[U,I,I,I]),GenTextures=(None,[I,P]),BindTexture=(None,[U,U]),ActiveTexture=(None,[U]),TexImage2D=(None,[U,I,I,I,I,I,U,U,P]),TexImage3D=(None,[U,I,I,I,I,I,I,U,U,P]),TexParameteri=(None,[U,U,I]),GenerateMipmap=(None,[U]),GenFramebuffers=(None,[I,P]),BindFramebuffer=(None,[U,U]),FramebufferTexture2D=(None,[U,U,U,U,I]),GenRenderbuffers=(None,[I,P]),BindRenderbuffer=(None,[U,U]),RenderbufferStorage=(None,[U,U,I,I]),FramebufferRenderbuffer=(None,[U,U,U,U]),CheckFramebufferStatus=(U,[U]),Viewport=(None,[I,I,I,I]),ClearColor=(None,[F,F,F,F]),Clear=(None,[U]),Enable=(None,[U]),Disable=(None,[U]),DepthMask=(None,[C.c_ubyte]),DepthFunc=(None,[U]),BlendFuncSeparate=(None,[U]*4),CullFace=(None,[U]),FrontFace=(None,[U]),PolygonOffset=(None,[F,F]),ReadPixels=(None,[I,I,I,I,U,U,P]),PixelStorei=(None,[U,I]),GetError=(U,[]),DrawBuffers=(None,[I,P]),ColorMask=(None,[C.c_ubyte]*4),DeleteBuffers=(None,[I,P]))
g=GL()
def one(f): v=U(); f(1,C.byref(v)); return v.value
def comp(vs,fs,cache={}):
    k=hash((vs,fs))
    if k in cache: return cache[k]
    p=g.CreateProgram()
    for kind,src in ((0x8B31,vs),(0x8B30,fs)):
        s=g.CreateShader(kind); q=C.c_char_p(src.encode()); g.ShaderSource(s,1,C.byref(q),None); g.CompileShader(s); r=I(); g.GetShaderiv(s,0x8B81,C.byref(r))
        if not r.value: b=C.create_string_buffer(3000); g.GetShaderInfoLog(s,3000,None,b); print('컴파일 잘못',b.value.decode()[:600])
        g.AttachShader(p,s)
    g.LinkProgram(p); r=I(); g.GetProgramiv(p,0x8B82,C.byref(r))
    if not r.value: b=C.create_string_buffer(3000); g.GetProgramInfoLog(p,3000,None,b); print('연결 잘못',b.value.decode()[:600])
    un=[]; at=[]; g.GetProgramiv(p,0x8B86,C.byref(r))
    for i in range(r.value):
        sz,ty,le=I(),U(),I(); nb=C.create_string_buffer(120); g.GetActiveUniform(p,i,120,C.byref(le),C.byref(sz),C.byref(ty),nb); x=nb.value.decode(); un.append((x.split('[')[0],g.GetUniformLocation(p,x.encode()),ty.value,sz.value))
    g.GetProgramiv(p,0x8B89,C.byref(r))
    for i in range(r.value):
        sz,ty,le=I(),U(),I(); nb=C.create_string_buffer(120); g.GetActiveAttrib(p,i,120,C.byref(le),C.byref(sz),C.byref(ty),nb); x=nb.value.decode()
        if not x.startswith('gl_'): at.append((x,g.GetAttribLocation(p,x.encode())))
    cache[k]=(p,un,at); return cache[k]
SZ=json.load(open(TEX+'/size.json')); TC={}
def tex2(a,w,h,rep,near,mip=True):
    t=one(g.GenTextures); g.BindTexture(0x0DE1,t); ch=a.shape[2]; f={1:0x1903,2:0x8227,3:0x1907,4:0x1908}[ch]; 
    if a.dtype==np.uint8: i,ty={1:0x8229,2:0x822B,3:0x8051,4:0x8058}[ch],0x1401
    else: a=a.astype(np.float16); i,ty={1:0x822D,2:0x822F,3:0x881B,4:0x881A}[ch],0x140B
    a=np.ascontiguousarray(a); g.PixelStorei(0x0CF5,1); g.TexImage2D(0x0DE1,0,i,w,h,0,f,ty,a.ctypes.data)
    if mip: g.GenerateMipmap(0x0DE1)
    for k,v in ((0x2801,0x2600 if near else 0x2703 if mip else 0x2601),(0x2800,0x2600 if near else 0x2601),(0x2802,0x2901 if rep else 0x812F),(0x2803,0x2901 if rep else 0x812F)): g.TexParameteri(0x0DE1,k,v)
    return t
def named(n):
    if n not in TC:
        if n in SZ: w,h=SZ[n]; a=np.fromfile(f'{TEX}/{n}.raw',np.uint8).reshape(h,w,4)[::-1]; TC[n]=tex2(a,w,h,n in('brush','clouds','hills'),False)
        else: print('없는 그림',n); TC[n]=tex2(np.full((1,1,4),128,np.uint8),1,1,True,False)
    return TC[n]
W1=tex2(np.full((1,1,4),255,np.uint8),1,1,True,False); arr=one(g.GenTextures); g.BindTexture(0x8C1A,arr); q=np.full((32,2,2,4),128,np.uint8); g.TexImage3D(0x8C1A,0,0x8058,2,2,32,0,0x1908,0x1401,q.ctypes.data); [g.TexParameteri(0x8C1A,k,0x2601) for k in (0x2801,0x2800)]
vao=one(g.GenVertexArrays); g.BindVertexArray(vao)
SV='#version 300 es\nin vec3 position; uniform mat4 M; void main(){ gl_Position=M*vec4(position,1.); }'; SF='#version 300 es\nprecision highp float; out vec4 o; void main(){ o=vec4(1.); }'
PV='#version 300 es\nin vec3 position; in vec3 color; uniform mat4 M; out vec3 c; void main(){ c=color; gl_Position=M*vec4(position,1.); }'; PF='#version 300 es\nprecision highp float; in vec3 c; out vec4 o; void main(){ o=vec4(c,1.); }'
def box(L,c,s,col,sun):
    x,y,z=c; a,b,d=s
    for nx,sg in ((0,1),(0,-1),(1,1),(2,1),(2,-1)):
        v=[0,0,0]; v[nx]=sg; e=[[-a,-b,-d],[a,b,d]]; u,w=[k for k in range(3) if k!=nx]; q=[]
        for i,j in ((0,0),(1,0),(1,1),(0,0),(1,1),(0,1)): p=[0,0,0]; p[nx]=sg*s[nx]; p[u]=(-1,1)[i]*s[u]; p[w]=(-1,1)[j]*s[w]; q.append((x+p[0],y+p[1],z+p[2]))
        l=.55+.55*max(0,v[0]*sun[0]+v[1]*sun[1]+v[2]*sun[2]); L.extend([(*p,*(k*l for k in col)) for p in q])
for fn in sorted(glob.glob(D+'/*.json')):
    nm=os.path.basename(fn)[:-5]
    if nm in('size','views') or (NM and nm not in NM): continue
    t0=time.time(); J=json.load(open(fn))
    if 'list' not in J: continue
    raw=np.fromfile(fn[:-5]+'.raw',np.uint8); W,H=J['W']*SS,J['H']*SS; B={}
    def buf(o,n,kind):
        if o not in B: b=one(g.GenBuffers); g.BindBuffer(kind,b); g.BufferData(kind,n,raw[o:o+n].ctypes.data,0x88E4); B[o]=b
        g.BindBuffer(kind,B[o])
    ends=sorted({a['o'] for it in J['list'] for a in it['at'].values()}|{it['ix'][0] for it in J['list'] if 'ix' in it}|{it['im']['o'] for it in J['list'] if 'im' in it}|{u['o'] for it in J['list'] for u in it['un'].values() if isinstance(u,dict) and 'o' in u}|{len(raw)}); nxt=dict(zip(ends,ends[1:]+[len(raw)]))
    # 그림자 지도
    S=2048; sh=one(g.GenTextures); g.BindTexture(0x0DE1,sh); g.TexImage2D(0x0DE1,0,0x81A6,S,S,0,0x1902,0x1405,None); [g.TexParameteri(0x0DE1,k,v) for k,v in ((0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812F),(0x2803,0x812F),(0x884C,0x884E),(0x884D,0x0203))]; fb=one(g.GenFramebuffers); g.BindFramebuffer(0x8D40,fb); g.FramebufferTexture2D(0x8D40,0x8D00,0x0DE1,sh,0); g.DrawBuffers(1,(U*1)(0)); g.Viewport(0,0,S,S); g.DepthMask(1); g.Enable(0x0B71); g.DepthFunc(0x0203); g.Disable(0x0BE2); g.Disable(0x0B44); g.Clear(0x100); p,un,at=comp(SV,SF); g.UseProgram(p); m=np.array(J['svp'],np.float32); g.UniformMatrix4fv(un[0][1],1,0,m.ctypes.data)
    for it in J['list']:
        if not it.get('cast') or 'ix' not in it: continue
        a=it['at']['position']; buf(a['o'],nxt[a['o']]-a['o'],0x8892); g.EnableVertexAttribArray(at[0][1]); g.VertexAttribPointer(at[0][1],3,a['t'],a['norm'],a['st'],a['bo']); g.VertexAttribDivisor(at[0][1],0); buf(it['ix'][0],nxt[it['ix'][0]]-it['ix'][0],0x8893); g.DrawElements(4,it['cnt'],it['ix'][1],it['st']*it['ix'][2])
    fb=one(g.GenFramebuffers); g.BindFramebuffer(0x8D40,fb); ct=one(g.GenTextures); g.BindTexture(0x0DE1,ct); g.TexImage2D(0x0DE1,0,0x8058,W,H,0,0x1908,0x1401,None); g.TexParameteri(0x0DE1,0x2801,0x2601); g.FramebufferTexture2D(0x8D40,0x8CE0,0x0DE1,ct,0); rb=one(g.GenRenderbuffers); g.BindRenderbuffer(0x8D41,rb); g.RenderbufferStorage(0x8D41,0x88F0,W,H); g.FramebufferRenderbuffer(0x8D40,0x8D00,0x8D41,rb); g.DrawBuffers(1,(U*1)(0x8CE0)); assert g.CheckFramebufferStatus(0x8D40)==0x8CD5
    g.Viewport(0,0,W,H); g.ClearColor(0,0,0,1); g.Clear(0x4100); pr,vw=np.array(J['proj'],np.float32),np.array(J['view'],np.float32); VW=vw.reshape(4,4).T; PR=pr.reshape(4,4).T; DT={}
    def crowd():
        L=[]
        for x,y,z,h in J['crowd']:
            c1,c2,c3=((.80,.74,.56),(.62,.56,.42),(.36,.30,.24)) if h else ((.40,.37,.26),(.31,.28,.20),(.20,.18,.15))
            for e in (-1,1): box(L,(x+e*.13,y+.42,z),(.10,.42,.11),c2,J['sun']); box(L,(x+e*.33,y+1.12,z),(.08,.30,.09),c1,J['sun'])
            box(L,(x,y+1.14,z),(.24,.32,.15),c1,J['sun']); box(L,(x,y+1.62,z),(.15,.16,.16),c3,J['sun'])
        a=np.array(L,np.float32); b=one(g.GenBuffers); g.BindBuffer(0x8892,b); g.BufferData(0x8892,a.nbytes,a.ctypes.data,0x88E4); p,un,at=comp(PV,PF); g.UseProgram(p); m=(PR@VW).T.astype(np.float32).copy(); g.UniformMatrix4fv(un[0][1],1,0,m.ctypes.data); d=dict(at)
        for k,o in (('position',0),('color',12)): g.EnableVertexAttribArray(d[k]); g.VertexAttribPointer(d[k],3,0x1406,0,24,o); g.VertexAttribDivisor(d[k],0)
        g.Disable(0x0BE2); g.Enable(0x0B71); g.DepthMask(1); g.Disable(0x0B44); g.Disable(0x8037); g.DrawArrays(4,0,len(a)); [g.DisableVertexAttribArray(v) for v in d.values()]
    order=sorted(J['list'],key=lambda i:(i['tr'],i['ord'],i['id'])); drawn=False
    for it in order+[None]:
        if not drawn and (it is None or it['tr']): crowd(); drawn=True
        if it is None: break
        p,un,at=comp(it['vs'],it['fs']); g.UseProgram(p); mm=np.array(it['m'],np.float32); M4=mm.reshape(4,4).T; mv=(VW@M4).T.astype(np.float32).copy(); nmx=np.linalg.inv((VW@M4)[:3,:3]).astype(np.float32).copy(); unit=0
        BU={'modelMatrix':mm,'modelViewMatrix':mv,'projectionMatrix':pr,'viewMatrix':vw,'normalMatrix':nmx,'cameraPosition':np.array(J['eye'],np.float32),'isOrthographic':np.zeros(1,np.float32),'uShMat':np.array(J['smat'],np.float32),'uShP':np.array(J['shp'],np.float32)}
        for name,loc,ty,sz in un:
            if ty in(0x8B5E,0x8B62,0x8DC1,0x8B60,0x8B5F,0x8DCA,0x8DCF):
                g.ActiveTexture(0x84C0+unit); v=it['un'].get(name)
                if ty==0x8B62: g.BindTexture(0x0DE1,sh)
                elif ty==0x8DC1: g.BindTexture(0x8C1A,arr)
                elif ty==0x8B5E:
                    if isinstance(v,dict) and 'o' in v:
                        if v['tex'] not in DT:
                            ft={'Uint8Array':np.uint8,'Uint8ClampedArray':np.uint8,'Float32Array':np.float32,'Uint16Array':np.uint16}.get(v['ft'],np.uint8); a=np.frombuffer(raw[v['o']:v['o']+v['w']*v['h']*v['ch']*np.dtype(ft).itemsize].tobytes(),ft).reshape(v['h'],v['w'],v['ch']); DT[v['tex']]=tex2(a.view(np.float16) if ft is np.uint16 else a,v['w'],v['h'],v['rep'],v['near'],False)
                        g.BindTexture(0x0DE1,DT[v['tex']])
                    elif isinstance(v,dict): t=named(v['tex']); g.BindTexture(0x0DE1,t)
                    else: g.BindTexture(0x0DE1,W1)
                g.Uniform1i(loc,unit); unit+=1; continue
            v=BU.get(name)
            if v is None: v=it['un'].get(name); v=np.zeros(16*sz,np.float32) if v is None or isinstance(v,dict) else np.array(v,np.float32)
            if name=='uMatsOn': v=np.zeros(1,np.float32)
            if ty==0x1406: g.Uniform1fv(loc,min(sz,len(v)),v.ctypes.data)
            elif ty==0x8B50: g.Uniform2fv(loc,min(sz,len(v)//2),v.ctypes.data)
            elif ty==0x8B51: g.Uniform3fv(loc,min(sz,len(v)//3),v.ctypes.data)
            elif ty==0x8B52: g.Uniform4fv(loc,min(sz,len(v)//4),v.ctypes.data)
            elif ty==0x8B5B: g.UniformMatrix3fv(loc,1,0,v.ctypes.data)
            elif ty==0x8B5C: g.UniformMatrix4fv(loc,1,0,v.ctypes.data)
            else: g.Uniform1i(loc,int(v[0]))
        used=[]
        for name,loc in at:
            a=it['at'].get(name)
            if name=='instanceMatrix':
                a=it['im']; buf(a['o'],nxt[a['o']]-a['o'],0x8892)
                for k in range(4): g.EnableVertexAttribArray(loc+k); g.VertexAttribPointer(loc+k,4,0x1406,0,64,k*16); g.VertexAttribDivisor(loc+k,1); used.append(loc+k)
                continue
            if a is None: g.VertexAttrib4f(loc,0,0,0,1); continue
            buf(a['o'],nxt[a['o']]-a['o'],0x8892); g.EnableVertexAttribArray(loc); g.VertexAttribPointer(loc,a['n'],a['t'],a['norm'],a['st'],a['bo']); g.VertexAttribDivisor(loc,a['div']); used.append(loc)
        (g.Enable if it['dt'] else g.Disable)(0x0B71); g.DepthMask(it['dw']); g.DepthFunc(0x0203)
        if it['side']==2: g.Disable(0x0B44)
        else: g.Enable(0x0B44); g.CullFace(0x0404 if it['side']==1 else 0x0405)
        if it['tr'] and it['bl']!=0:
            g.Enable(0x0BE2); b=it['bl']
            if b==2: g.BlendFuncSeparate(*((1,1,1,1) if it['pm'] else (0x302,1,1,1)))
            elif b==5: g.BlendFuncSeparate(it['bs'],it['bd'],it['bs'],it['bd'])
            elif b==4: g.BlendFuncSeparate(0,0x300,0,0x302)
            else: g.BlendFuncSeparate(*((1,0x303,1,0x303) if it['pm'] else (0x302,0x303,1,0x303)))
        else: g.Disable(0x0BE2)
        if it['po']: g.Enable(0x8037); g.PolygonOffset(*it['po'])
        else: g.Disable(0x8037)
        if 'ix' in it:
            buf(it['ix'][0],nxt[it['ix'][0]]-it['ix'][0],0x8893); o=it['st']*it['ix'][2]
            g.DrawElements(4,it['cnt'],it['ix'][1],o) if it['inst'] is None else g.DrawElementsInstanced(4,it['cnt'],it['ix'][1],o,it['inst'])
        else: g.DrawArrays(4,it['st'],it['cnt']) if it['inst'] is None else g.DrawArraysInstanced(4,it['st'],it['cnt'],it['inst'])
        for l in used: g.VertexAttribDivisor(l,0); g.DisableVertexAttribArray(l)
        e=g.GetError()
        if e: print(nm,it['n'],'GL 잘못',hex(e))
    out=np.zeros((H,W,4),np.uint8); g.PixelStorei(0x0D05,1); g.ReadPixels(0,0,W,H,0x1908,0x1401,out.ctypes.data); a=out[::-1,:,:3].astype(np.float32); y,x=np.mgrid[0:H,0:W]; d=np.hypot((x/W-.5)*1.15,(y/H-.5)*1.05); t=np.clip((d-.42)/.43,0,1); a*=(1-.55*t*t*(3-2*t))[...,None]; Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((J['W'],J['H']),Image.LANCZOS).save(f'{D}/{nm}.png'); v=list(B.values()); g.DeleteBuffers(len(v),(U*len(v))(*v)); print(nm,round(time.time()-t0,1),'초')
