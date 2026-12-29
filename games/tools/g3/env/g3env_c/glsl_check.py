# glsl_dump.mjs 가 적어 둔 셰이더를 Mesa(소프트웨어)로 컴파일·연결해 본다. 그림은 그리지 않는다.  /opt/art/bin/python -I glsl_check.py
import ctypes as C, glob, os, sys
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../art/g3env_c/glsl'); E=C.CDLL('libEGL.so.1'); E.eglGetProcAddress.restype=C.c_void_p; E.eglGetProcAddress.argtypes=[C.c_char_p]
E.eglGetPlatformDisplay.restype=C.c_void_p; E.eglGetPlatformDisplay.argtypes=[C.c_uint,C.c_void_p,C.c_void_p]; dpy=E.eglGetPlatformDisplay(0x31DD,None,None); a,b=C.c_int(),C.c_int(); E.eglInitialize.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p]; ok=E.eglInitialize(dpy,C.byref(a),C.byref(b)); print('EGL',ok,a.value,b.value)
E.eglBindAPI(0x30A0); at=(C.c_int*5)(0x3040,0x40,0x3033,0,0x3038); cfg=C.c_void_p(); n=C.c_int(); E.eglChooseConfig.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]; E.eglChooseConfig(dpy,at,C.byref(cfg),1,C.byref(n)); E.eglCreateContext.restype=C.c_void_p; E.eglCreateContext.argtypes=[C.c_void_p]*4; ctx=E.eglCreateContext(dpy,cfg if n.value else None,None,(C.c_int*5)(0x3098,3,0x30FB,0,0x3038)); E.eglMakeCurrent.argtypes=[C.c_void_p]*4; print('문맥',bool(ctx),E.eglMakeCurrent(dpy,None,None,ctx))
def fn(name,res,*args): return C.CFUNCTYPE(res,*args)(E.eglGetProcAddress(name.encode()))
U,I,P=C.c_uint,C.c_int,C.c_void_p
gs=fn('glGetString',C.c_char_p,U); print(gs(0x1F02),gs(0x1F01)); cs=fn('glCreateShader',U,U); ss=fn('glShaderSource',None,U,I,P,P); cc=fn('glCompileShader',None,U); gi=fn('glGetShaderiv',None,U,U,P); gl=fn('glGetShaderInfoLog',None,U,I,P,P); cp=fn('glCreateProgram',U); ats=fn('glAttachShader',None,U,U); lk=fn('glLinkProgram',None,U); pi=fn('glGetProgramiv',None,U,U,P); pl=fn('glGetProgramInfoLog',None,U,I,P,P); au=fn('glGetActiveUniform',None,U,U,I,P,P,P,C.c_char_p); aa=fn('glGetActiveAttrib',None,U,U,I,P,P,P,C.c_char_p)
def comp(kind,src):
    s=cs(kind); q=C.c_char_p(src.encode()); ss(s,1,C.byref(q),None); cc(s); r=C.c_int(); gi(s,0x8B81,C.byref(r)); buf=C.create_string_buffer(4000); gl(s,4000,None,buf); return s,r.value,buf.value.decode('utf8','ignore')
bad=0; BI={'modelMatrix','modelViewMatrix','projectionMatrix','viewMatrix','normalMatrix','cameraPosition','isOrthographic','boundTexture','directionalShadowMap','receiveShadow','directionalShadowMatrix'}
for v in sorted(glob.glob(D+'/*.vert')):
    b=v[:-5]; nm=os.path.basename(b); r=[]; ids=[]
    for k,e in ((0x8B31,'.vert'),(0x8B30,'.frag')):
        s,okk,log=comp(k,open(b+e,encoding='utf-8').read()); ids.append(s)
        if not okk: r.append(e+' '+log[:700])
    if not r:
        p=cp(); [ats(p,s) for s in ids]; lk(p); q=C.c_int(); pi(p,0x8B82,C.byref(q))
        if not q.value: buf=C.create_string_buffer(3000); pl(p,3000,None,buf); r.append('연결 '+buf.value.decode('utf8','ignore'))
        else:
            un=set(open(b+'.uni',encoding='utf-8').read().split('\n')); c=C.c_int(); pi(p,0x8B86,C.byref(c)); miss=[]
            for i in range(c.value):
                sz,ty,le=C.c_int(),C.c_uint(),C.c_int(); nb=C.create_string_buffer(120); au(p,i,120,C.byref(le),C.byref(sz),C.byref(ty),nb); x=nb.value.decode().split('[')[0].split('.')[0]
                if x not in un and x not in BI and not x.startswith(('batching','_gl_')): miss.append(x)
            at_=dict(l.split(' ') for l in open(b+'.att',encoding='utf-8').read().split('\n') if ' ' in l); pi(p,0x8B89,C.byref(c)); ma=[]
            for i in range(c.value):
                sz,ty,le=C.c_int(),C.c_uint(),C.c_int(); nb=C.create_string_buffer(120); aa(p,i,120,C.byref(le),C.byref(sz),C.byref(ty),nb); x=nb.value.decode()
                if not x.startswith('gl_') and x not in at_ and x not in('instanceMatrix',): ma.append(x)
            if miss: r.append('넣지 않은 값 '+' '.join(sorted(set(miss))))
            if ma: r.append('없는 점 자료 '+' '.join(sorted(set(ma))))
    bad+=bool(r); print('○' if not r else '✗',nm,' | '.join(r)[:900])
print('나쁜 것',bad)
