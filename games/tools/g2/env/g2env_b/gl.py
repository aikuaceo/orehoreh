# 창·브라우저 없이 WebGL2 부름을 받아 Mesa(소프트웨어 GLES3)로 그리는 쪽(바탕: sp_tiger 의 glserve.py). gl.mjs 가 켠다.
import ctypes as C, json, sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
E=C.CDLL('libEGL.so.1'); E.eglGetProcAddress.restype=C.c_void_p; E.eglGetProcAddress.argtypes=[C.c_char_p]; E.eglGetPlatformDisplay.restype=C.c_void_p; E.eglGetPlatformDisplay.argtypes=[C.c_uint,C.c_void_p,C.c_void_p]; dpy=E.eglGetPlatformDisplay(0x31DD,None,None); E.eglInitialize.argtypes=[C.c_void_p]*3; E.eglInitialize(dpy,None,None); E.eglBindAPI(0x30A0); cfg=C.c_void_p(); n=C.c_int(); E.eglChooseConfig.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]; E.eglChooseConfig(dpy,(C.c_int*5)(0x3040,0x40,0x3033,0,0x3038),C.byref(cfg),1,C.byref(n)); E.eglCreateContext.restype=C.c_void_p; E.eglCreateContext.argtypes=[C.c_void_p]*4; ctx=E.eglCreateContext(dpy,cfg if n.value else None,None,(C.c_int*5)(0x3098,3,0x30FB,0,0x3038)); E.eglMakeCurrent.argtypes=[C.c_void_p]*4; assert E.eglMakeCurrent(dpy,None,None,ctx)
U,I,P,F,Z,B=C.c_uint,C.c_int,C.c_void_p,C.c_float,C.c_ssize_t,C.c_ubyte
S={}
def d(r,s):
    for x in s.split(): k,a=(x.split(':')+[''])[:2]; S[k]=(r,[dict(u=U,i=I,p=P,f=F,z=Z,b=B)[c] for c in a])
d(None,'activeTexture:u attachShader:uu bindAttribLocation:uup bindBuffer:uu bindBufferBase:uuu bindFramebuffer:uu bindRenderbuffer:uu bindTexture:uu bindVertexArray:u blendColor:ffff blendEquation:u blendEquationSeparate:uu blendFunc:uu blendFuncSeparate:uuuu blitFramebuffer:iiiiiiiiuu bufferData:uzpu bufferSubData:uzzp clear:u clearBufferiv:uip clearBufferuiv:uip clearBufferfv:uip clearColor:ffff clearDepthf:f clearStencil:i colorMask:bbbb compileShader:u copyTexSubImage2D:uiiiiiii cullFace:u depthFunc:u depthMask:b detachShader:uu disable:u disableVertexAttribArray:u drawArrays:uii drawArraysInstanced:uiii drawBuffers:ip drawElements:uiup drawElementsInstanced:uiupi enable:u enableVertexAttribArray:u finish: flush: framebufferRenderbuffer:uuuu framebufferTexture2D:uuuui framebufferTextureLayer:uuuii frontFace:u generateMipmap:u lineWidth:f linkProgram:u pixelStorei:ui polygonOffset:ff readBuffer:u readPixels:iiiiuup renderbufferStorage:uuii renderbufferStorageMultisample:uiuii scissor:iiii stencilFunc:uiu stencilMask:u stencilOp:uuu texImage2D:uiiiiiuup texImage3D:uiiiiiiuup texParameterf:uuf texParameteri:uui texStorage2D:uiuii texStorage3D:uiuiii texSubImage2D:uiiiiiuup texSubImage3D:uiiiiiiiuup uniform1f:if uniform2f:iff uniform3f:ifff uniform4f:iffff uniform1i:ii uniform2i:iii uniform3i:iiii uniform4i:iiiii uniform1ui:iu uniform1fv:iip uniform2fv:iip uniform3fv:iip uniform4fv:iip uniform1iv:iip uniform2iv:iip uniform3iv:iip uniform4iv:iip uniform1uiv:iip uniformMatrix2fv:iibp uniformMatrix3fv:iibp uniformMatrix4fv:iibp uniformBlockBinding:uuu useProgram:u vertexAttrib1fv:up vertexAttrib2fv:up vertexAttrib3fv:up vertexAttrib4fv:up vertexAttribDivisor:uu vertexAttribIPointer:uiuip vertexAttribPointer:uiubip viewport:iiii shaderSource:uipp getShaderiv:uup getProgramiv:uup getShaderInfoLog:uipp getProgramInfoLog:uipp getActiveUniform:uuipppp getActiveAttrib:uuipppp getIntegerv:up genBuffers:ip genTextures:ip genFramebuffers:ip genRenderbuffers:ip genVertexArrays:ip deleteBuffers:ip deleteTextures:ip deleteFramebuffers:ip deleteRenderbuffers:ip deleteVertexArrays:ip deleteShader:u deleteProgram:u')
d(U,'createShader:u createProgram: getError: checkFramebufferStatus:u getUniformBlockIndex:up'); d(I,'getUniformLocation:up getAttribLocation:up')
fn={}
def g(k):
    f=fn.get(k)
    if f is None: r,a=S[k]; f=fn[k]=C.CFUNCTYPE(r,*a)(E.eglGetProcAddress(('gl'+k[0].upper()+k[1:]).encode()))
    return f
def gen(k): v=U(); g(k)(1,C.byref(v)); return v.value
rd=open(sys.argv[1],'rb',1<<20); wr=open(sys.argv[2],'wb',0); obj={}; scr=None; W=H=0; page=None
def screen(w,h):
    global scr,W,H; W,H=w,h; fb=gen('genFramebuffers'); g('bindFramebuffer')(0x8D40,fb); rb=(U*2)(); g('genRenderbuffers')(2,rb)
    for k,(f,a) in enumerate(((0x8058,0x8CE0),(0x88F0,0x821A))): g('bindRenderbuffer')(0x8D41,rb[k]); g('renderbufferStorage')(0x8D41,f,w,h); g('framebufferRenderbuffer')(0x8D40,a,0x8D41,rb[k])
    scr=fb
def pix():
    a=np.zeros((H,W,4),np.uint8); g('bindFramebuffer')(0x8CA8,scr); g('pixelStorei')(0x0D05,1); g('readPixels')(0,0,W,H,0x1908,0x1401,a.ctypes.data); return Image.fromarray(a[::-1,:,:3].copy())
def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',): return ImageFont.truetype(p,sz)
def rep(x): wr.write((json.dumps(x)+'\n').encode())
def iv(k,o,e): v=I(); g(k)(o,e,C.byref(v)); return v.value
gens=dict(Buffer='genBuffers',Texture='genTextures',Framebuffer='genFramebuffers',Renderbuffer='genRenderbuffers',VertexArray='genVertexArrays')
while True:
    ln=rd.readline()
    if not ln: break
    a=json.loads(ln); k=a[0]; a=a[1:]
    for i,x in enumerate(a):
        if type(x) is dict:
            if '$' in x: t,n=x['$']; a[i]=np.frombuffer(rd.read(n),t)
            elif '@' in x: a[i]=obj.get(x['@'],0)
    if k.startswith('uniform') and k!='uniformBlockBinding':
        if a[0] is None or a[0]<0: continue
        if k.startswith('uniformMatrix'): m=int(k[13]); v=np.ascontiguousarray(a[2],np.float32); g(k)(a[0],v.size//(m*m),1 if a[1] else 0,v.ctypes.data)
        elif k.endswith('v'): m=int(k[7]); v=np.ascontiguousarray(a[1],np.float32 if k.endswith('fv') else np.uint32 if 'ui' in k else np.int32); g(k)(a[0],v.size//m,v.ctypes.data)
        else: g(k)(*a)
    elif k=='create': kind,i,*r=a; obj[i]=g('createShader')(r[0]) if kind=='Shader' else g('createProgram')() if kind=='Program' else gen(gens[kind])
    elif k=='delete':
        kind,i=a; v=obj.pop(i,0)
        if v: (g('delete'+kind)(v) if kind in('Shader','Program') else g('delete'+kind+'s')(1,C.byref(U(v))))
    elif k=='bindFramebuffer': g(k)(a[0],a[1] or scr)
    elif k=='shaderSource': q=C.c_char_p(a[1].encode()); g(k)(a[0],1,C.cast(C.byref(q),P),None)
    elif k=='bindAttribLocation': g(k)(a[0],a[1],C.cast(C.c_char_p(a[2].encode()),P))
    elif k=='?shader': rep(iv('getShaderiv',a[0],a[1]))
    elif k=='?program': rep(iv('getProgramiv',a[0],a[1]))
    elif k=='?log': b=C.create_string_buffer(6000); g('get'+a[0]+'InfoLog')(a[1],6000,None,b); rep(b.value.decode(errors='replace'))
    elif k=='?active':
        sz,ty,le=I(),U(),I(); b=C.create_string_buffer(200); g('getActive'+a[0])(a[1],a[2],200,C.byref(le),C.byref(sz),C.byref(ty),b); rep([b.value.decode(),ty.value,sz.value])
    elif k=='?uloc': rep(g('getUniformLocation')(a[0],C.cast(C.c_char_p(a[1].encode()),P)))
    elif k=='?aloc': rep(g('getAttribLocation')(a[0],C.cast(C.c_char_p(a[1].encode()),P)))
    elif k=='?block': rep(g('getUniformBlockIndex')(a[0],C.cast(C.c_char_p(a[1].encode()),P)))
    elif k=='?int': v=(I*8)(); g('getIntegerv')(a[0],v); rep(list(v))
    elif k=='?fbs': rep(g('checkFramebufferStatus')(a[0]))
    elif k=='?err': rep(g('getError')())
    elif k=='?read': x,y,w,h,f,t,n=a; b=np.zeros(n,np.uint8); g('readPixels')(x,y,w,h,f,t,b.ctypes.data); wr.write(b.tobytes())
    elif k=='bufferData': t,v,u=a; (g(k)(t,v,None,u) if isinstance(v,(int,float)) else g(k)(t,v.nbytes,v.ctypes.data if v.nbytes else None,u))
    elif k=='bufferSubData': t,o,v=a; g(k)(t,o,v.nbytes,v.ctypes.data)
    elif k in('texImage2D','texImage3D','texSubImage2D','texSubImage3D'): v=a[-1]; g(k)(*a[:-1],None if v is None else v.ctypes.data)
    elif k=='drawBuffers': g(k)(len(a[0]),(U*8)(*[0x8CE0 if x==0x0405 else x for x in a[0]]))
    elif k=='readBuffer': g(k)(0x8CE0 if a[0]==0x0405 else a[0])
    elif k.startswith('clearBuffer') or k.startswith('vertexAttrib') and k.endswith('fv'): v=np.array(a[-1]); g(k)(*a[:-1],v.ctypes.data)
    elif k=='clearDepth': g('clearDepthf')(a[0])
    elif k=='__screen': screen(*a)
    elif k=='__page': page=Image.new('RGB',tuple(a),(0,0,0))
    elif k=='__blit': page.paste(pix(),(int(a[0]),int(a[1])))
    elif k=='__text': ImageDraw.Draw(page).text((a[1],a[2]-a[3]),a[0],(255,255,255),font(int(a[3])),stroke_width=2,stroke_fill=(0,0,0))
    elif k=='__quit': break
    elif k=='__save':
        im=page if page is not None else pix(); s=a[1] if len(a)>1 else 1
        if s!=1: im=im.resize((int(im.width/s),int(im.height/s)),Image.LANCZOS)
        im.save(a[0],quality=92); rep('ok')
    else: g(k)(*[1 if x is True else 0 if x is False else (None if (x is None and S[k][1][i] is P) else 0 if x is None else int(x) if (type(x) is float and S[k][1][i] in (U,I,Z,B)) else x) for i,x in enumerate(a)])
