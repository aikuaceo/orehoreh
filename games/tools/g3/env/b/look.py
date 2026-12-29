# look.mjs 가 적은 화면을 게임의 진짜 셰이더로 그리고(Mesa llvmpipe, 브라우저 없음) 게임과 같은 후처리를 입힌다.
# LIBGL_ALWAYS_SOFTWARE=1 nice -n 10 /opt/art/bin/python -I look.py <폴더> [이름…]   → <폴더>/<이름>.png    SS=1|2 (기본 2: 두 배로 그려 줄임), SHEET=그림.jpg COLS=2 W=700 이면 한 장에 모음
import ctypes as C, json, os, sys, time, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
D=sys.argv[1]; NM=sys.argv[2:]; SS=int(os.environ.get('SS','2')); HERE=os.path.dirname(os.path.abspath(__file__)); G=os.path.join(HERE,'../../../..'); ENVD=G+'/g3/assets/env/'
E=C.CDLL('libEGL.so.1'); E.eglGetProcAddress.restype=C.c_void_p; E.eglGetProcAddress.argtypes=[C.c_char_p]; E.eglGetPlatformDisplay.restype=C.c_void_p; E.eglGetPlatformDisplay.argtypes=[C.c_uint,C.c_void_p,C.c_void_p]; dpy=E.eglGetPlatformDisplay(0x31DD,None,None); E.eglInitialize.argtypes=[C.c_void_p]*3; E.eglInitialize(dpy,None,None); E.eglBindAPI(0x30A0); cfg=C.c_void_p(); n=C.c_int(); E.eglChooseConfig.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]; E.eglChooseConfig(dpy,(C.c_int*5)(0x3040,0x40,0x3033,0,0x3038),C.byref(cfg),1,C.byref(n)); E.eglCreateContext.restype=C.c_void_p; E.eglCreateContext.argtypes=[C.c_void_p]*4; ctx=E.eglCreateContext(dpy,cfg if n.value else None,None,(C.c_int*5)(0x3098,3,0x30FB,0,0x3038)); E.eglMakeCurrent.argtypes=[C.c_void_p]*4; assert E.eglMakeCurrent(dpy,None,None,ctx)
U,I,P,F,Z,B1=C.c_uint,C.c_int,C.c_void_p,C.c_float,C.c_ssize_t,C.c_ubyte
SIG=dict(CreateShader=(U,[U]),ShaderSource=(None,[U,I,P,P]),CompileShader=(None,[U]),GetShaderiv=(None,[U,U,P]),GetShaderInfoLog=(None,[U,I,P,P]),CreateProgram=(U,[]),AttachShader=(None,[U,U]),LinkProgram=(None,[U]),GetProgramiv=(None,[U,U,P]),GetProgramInfoLog=(None,[U,I,P,P]),UseProgram=(None,[U]),GetActiveUniform=(None,[U,U,I,P,P,P,C.c_char_p]),GetActiveAttrib=(None,[U,U,I,P,P,P,C.c_char_p]),GetUniformLocation=(I,[U,C.c_char_p]),GetAttribLocation=(I,[U,C.c_char_p]),Uniform1i=(None,[I,I]),Uniform1fv=(None,[I,I,P]),Uniform2fv=(None,[I,I,P]),Uniform3fv=(None,[I,I,P]),Uniform4fv=(None,[I,I,P]),UniformMatrix3fv=(None,[I,I,B1,P]),UniformMatrix4fv=(None,[I,I,B1,P]),GenBuffers=(None,[I,P]),BindBuffer=(None,[U,U]),BufferData=(None,[U,Z,P,U]),EnableVertexAttribArray=(None,[U]),DisableVertexAttribArray=(None,[U]),VertexAttribPointer=(None,[U,I,U,B1,I,P]),VertexAttribDivisor=(None,[U,U]),VertexAttrib4f=(None,[U,F,F,F,F]),GenVertexArrays=(None,[I,P]),BindVertexArray=(None,[U]),DrawElements=(None,[U,I,U,P]),DrawArrays=(None,[U,I,I]),DrawElementsInstanced=(None,[U,I,U,P,I]),DrawArraysInstanced=(None,[U,I,I,I]),GenTextures=(None,[I,P]),DeleteTextures=(None,[I,P]),BindTexture=(None,[U,U]),ActiveTexture=(None,[U]),TexImage2D=(None,[U,I,I,I,I,I,U,U,P]),TexImage3D=(None,[U,I,I,I,I,I,I,U,U,P]),TexParameteri=(None,[U,U,I]),GenerateMipmap=(None,[U]),GenFramebuffers=(None,[I,P]),BindFramebuffer=(None,[U,U]),FramebufferTexture2D=(None,[U,U,U,U,I]),GenRenderbuffers=(None,[I,P]),BindRenderbuffer=(None,[U,U]),RenderbufferStorage=(None,[U,U,I,I]),FramebufferRenderbuffer=(None,[U,U,U,U]),CheckFramebufferStatus=(U,[U]),Viewport=(None,[I,I,I,I]),ClearColor=(None,[F,F,F,F]),Clear=(None,[U]),Enable=(None,[U]),Disable=(None,[U]),DepthMask=(None,[B1]),DepthFunc=(None,[U]),BlendFuncSeparate=(None,[U]*4),CullFace=(None,[U]),PolygonOffset=(None,[F,F]),ReadPixels=(None,[I,I,I,I,U,U,P]),PixelStorei=(None,[U,I]),GetError=(U,[]),DrawBuffers=(None,[I,P]),DeleteBuffers=(None,[I,P]))
class GL:
    def __getattr__(s,k):
        r,a=SIG[k]; f=C.CFUNCTYPE(r,*a)(E.eglGetProcAddress(('gl'+k).encode())); setattr(s,k,f); return f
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
def tex2(a,w,h,rep,near,mip=True):
    t=one(g.GenTextures); g.BindTexture(0x0DE1,t); ch=a.shape[2]; f={1:0x1903,2:0x8227,3:0x1907,4:0x1908}[ch]
    if a.dtype==np.uint8: i,ty={1:0x8229,2:0x822B,3:0x8051,4:0x8058}[ch],0x1401
    else: a=a.astype(np.float16); i,ty={1:0x822D,2:0x822F,3:0x881B,4:0x881A}[ch],0x140B
    a=np.ascontiguousarray(a); g.PixelStorei(0x0CF5,1); g.TexImage2D(0x0DE1,0,i,w,h,0,f,ty,a.ctypes.data)
    if mip: g.GenerateMipmap(0x0DE1)
    for k,v in ((0x2801,0x2600 if near else 0x2703 if mip else 0x2601),(0x2800,0x2600 if near else 0x2601),(0x2802,0x2901 if rep else 0x812F),(0x2803,0x2901 if rep else 0x812F)): g.TexParameteri(0x0DE1,k,v)
    return t
TC={}
def named(n):
    if n not in TC:
        f=ENVD+n
        if os.path.exists(f): im=Image.open(f).convert('RGBA'); a=np.asarray(im)[::-1]; TC[n]=tex2(a,im.width,im.height,not n.startswith(('leaves','decals','g3env')),False)
        else: print('없는 그림',n); TC[n]=tex2(np.full((1,1,4),128,np.uint8),1,1,True,False)
    return TC[n]
W1=tex2(np.full((1,1,4),255,np.uint8),1,1,True,False)
def matarr():
    q=np.full((36,256,256,4),128,np.uint8); A,B=(np.asarray(Image.open(ENVD+n).convert('RGBA')) for n in ('mats.webp','signs.webp'))
    for k in range(20): x,y=k%5*256,k//5*256; q[k]=A[y:y+256,x:x+256]
    for k in range(16): x,y=k%4*256,k//4*256; q[20+k]=B[y:y+256,x:x+256]
    t=one(g.GenTextures); g.BindTexture(0x8C1A,t); q=np.ascontiguousarray(q); g.PixelStorei(0x0CF5,1); g.TexImage3D(0x8C1A,0,0x8058,256,256,36,0,0x1908,0x1401,q.ctypes.data); g.GenerateMipmap(0x8C1A); [g.TexParameteri(0x8C1A,k,v) for k,v in ((0x2801,0x2703),(0x2800,0x2601),(0x2802,0x2901),(0x2803,0x2901))]; return t
arr=matarr(); vao=one(g.GenVertexArrays); g.BindVertexArray(vao)
SV='#version 300 es\nin vec3 position; uniform mat4 M; void main(){ gl_Position=M*vec4(position,1.); }'; SF='#version 300 es\nprecision highp float; out vec4 o; void main(){ o=vec4(1.); }'
BR=np.asarray(Image.open(ENVD+'brush.webp').convert('RGB')).astype(np.float32)/255
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lin(h): v=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return np.array([x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in v],np.float32)
SHT,VC=lin('#5a4b86')*1.9,lin('#140d1e')
def post(c):   # core/post.js 의 합성 그대로(품질 높음, 화면 효과 없음)
    H,W=c.shape[:2]; m=c.max(2,keepdims=True); s=np.clip(m-.8,0,.4); s=s*s/(.8+1e-4); br=np.minimum(c,14)*np.maximum(m-1,s)/np.maximum(m,1e-4); q=br[:H//2*2,:W//2*2].reshape(H//2,2,W//2,2,3).mean((1,3)); bl=sum(gaussian_filter(q,(r,r,0))*k for r,k in ((1.2,1),(2.8,.92),(6,.85),(13,.78),(26,.72))); bl=np.asarray(np.stack([np.asarray(Image.fromarray(bl[...,i]).resize((W,H),Image.BILINEAR)) for i in range(3)],2)); c=c+bl*.8
    x=np.maximum(c-.78,0); c=np.minimum(c,.78)+.24*(x/(x+.5)); w=np.array([.3,.59,.11],np.float32); l=(c@w)[...,None]; c=l+(c-l)*1.06; c=c*SHT+(c-c*SHT)*smooth(-.02,.17,l); c=np.maximum(0,.18+(c-.18)*1.05)
    y,x=np.mgrid[0:H,0:W]; u,v=(x+.5)/W,1-(y+.5)/H; asp=W/H; bs=lambda a,b,ch:BR[(-(b*512)).astype(int)%512,(a*512).astype(int)%512,ch]; n=bs(u*asp*.55,v*.55,0); s2=bs(u*asp*.9+.31,v*1.6+.31,1); d=np.hypot((u-.5)*1.08,(v-.52)*1.12)*1.28+(n-.5)*.16+(s2-.5)*.07; k=(smooth(.34,.94,d)*.62)[...,None]; c=c+(VC*.25+c*VC*1.2-c)*k; c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*np.power(c,1/2.4)-.055)
names=[]; 
for a in NM or ['*']:
    names+= [n for n in (os.path.basename(f)[:-5] for f in sorted(glob.glob(D+'/'+a+'.json'))) if n not in names]
RAW=None; raw=None; B={}; DT={}; SH=2048; done=[]; W=H=0
for nm in names:
    t0,c0=time.time(),time.process_time(); J=json.load(open(f'{D}/{nm}.json'))
    if 'list' not in J: continue
    if J['raw']!=RAW:
        if B: v=list(B.values()); g.DeleteBuffers(len(v),(U*len(v))(*v))
        if DT: v=list(DT.values()); g.DeleteTextures(len(v),(U*len(v))(*v))
        RAW=J['raw']; raw=np.fromfile(f'{D}/{RAW}',np.uint8); B={}; DT={}
    def buf(o,n,kind):
        if (o,kind) not in B: b=one(g.GenBuffers); g.BindBuffer(kind,b); g.BufferData(kind,n,raw[o:o+n].ctypes.data,0x88E4); B[o,kind]=b
        g.BindBuffer(kind,B[o,kind])
    if W!=J['W']*SS or H!=J['H']*SS:
        W,H=J['W']*SS,J['H']*SS; shT=one(g.GenTextures); g.BindTexture(0x0DE1,shT); g.TexImage2D(0x0DE1,0,0x81A6,SH,SH,0,0x1902,0x1405,None); [g.TexParameteri(0x0DE1,k,v) for k,v in ((0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812F),(0x2803,0x812F),(0x884C,0x884E),(0x884D,0x0203))]; fbS=one(g.GenFramebuffers); g.BindFramebuffer(0x8D40,fbS); g.FramebufferTexture2D(0x8D40,0x8D00,0x0DE1,shT,0); g.DrawBuffers(1,(U*1)(0))
        fbM=one(g.GenFramebuffers); g.BindFramebuffer(0x8D40,fbM); ct=one(g.GenTextures); g.BindTexture(0x0DE1,ct); g.TexImage2D(0x0DE1,0,0x881A,W,H,0,0x1908,0x140B,None); g.TexParameteri(0x0DE1,0x2801,0x2601); g.FramebufferTexture2D(0x8D40,0x8CE0,0x0DE1,ct,0); rb=one(g.GenRenderbuffers); g.BindRenderbuffer(0x8D41,rb); g.RenderbufferStorage(0x8D41,0x88F0,W,H); g.FramebufferRenderbuffer(0x8D40,0x8D00,0x8D41,rb); g.DrawBuffers(1,(U*1)(0x8CE0)); assert g.CheckFramebufferStatus(0x8D40)==0x8CD5,'그림판'
    g.BindFramebuffer(0x8D40,fbS); g.Viewport(0,0,SH,SH); g.DepthMask(1); g.Enable(0x0B71); g.DepthFunc(0x0203); g.Disable(0x0BE2); g.Disable(0x0B44); g.Disable(0x8037); g.Clear(0x100); p,un,at=comp(SV,SF); g.UseProgram(p); m=np.array(J['svp'],np.float32); g.UniformMatrix4fv(un[0][1],1,0,m.ctypes.data)
    for it in J['list']:
        if not it.get('cast') or 'ix' not in it: continue
        a=it['at']['position']; buf(a['o'],a['z'],0x8892); g.EnableVertexAttribArray(at[0][1]); g.VertexAttribPointer(at[0][1],3,a['t'],a['norm'],a['st'],a['bo']); g.VertexAttribDivisor(at[0][1],0); buf(it['ix'][0],it['ix'][3],0x8893); g.DrawElements(4,it['cnt'],it['ix'][1],it['st']*it['ix'][2])
    g.BindFramebuffer(0x8D40,fbM); g.Viewport(0,0,W,H); g.ClearColor(0,0,0,1); g.Clear(0x4100); pr,vw=np.array(J['proj'],np.float32),np.array(J['view'],np.float32); VW=vw.reshape(4,4).T
    for it in sorted(J['list'],key=lambda i:(i['tr'],i['ord'],i['id'])):
        p,un,at=comp(it['vs'],it['fs']); g.UseProgram(p); mm=np.array(it['m'],np.float32); M4=mm.reshape(4,4).T; mv=(VW@M4).T.astype(np.float32).copy(); nmx=np.linalg.inv((VW@M4)[:3,:3]).astype(np.float32).copy(); unit=0
        BU={'modelMatrix':mm,'modelViewMatrix':mv,'projectionMatrix':pr,'viewMatrix':vw,'normalMatrix':nmx,'cameraPosition':np.array(J['eye'],np.float32),'isOrthographic':np.zeros(1,np.float32),'uShMat':np.array(J['smat'],np.float32),'uShP':np.array(J['shp'],np.float32)}
        for name,loc,ty,sz in un:
            if ty in(0x8B5E,0x8B62,0x8DC1,0x8B60,0x8B5F,0x8DCA,0x8DCF):
                g.ActiveTexture(0x84C0+unit); v=it['un'].get(name)
                if ty==0x8B62: g.BindTexture(0x0DE1,shT)
                elif ty==0x8DC1: g.BindTexture(0x8C1A,arr)
                elif ty==0x8B5E:
                    if isinstance(v,dict) and 'o' in v:
                        if v['tex'] not in DT:
                            ft={'Uint8Array':np.uint8,'Uint8ClampedArray':np.uint8,'Float32Array':np.float32,'Uint16Array':np.uint16}.get(v['ft'],np.uint8); a=np.frombuffer(raw[v['o']:v['o']+int(v['w']*v['h']*v['ch'])*np.dtype(ft).itemsize].tobytes(),ft).reshape(v['h'],v['w'],int(v['ch'])); DT[v['tex']]=tex2(a.view(np.float16) if ft is np.uint16 else a,v['w'],v['h'],v['rep'],v['near'],False)
                        g.BindTexture(0x0DE1,DT[v['tex']])
                    elif isinstance(v,dict): t=named(v['tex']); g.BindTexture(0x0DE1,t)
                    else: g.BindTexture(0x0DE1,W1)
                g.Uniform1i(loc,unit); unit+=1; continue
            v=BU.get(name)
            if v is None: v=it['un'].get(name); v=np.zeros(16*sz,np.float32) if v is None or isinstance(v,dict) else np.array(v,np.float32)
            if name=='uMatsOn': v=np.ones(1,np.float32)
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
                a=it['im']; buf(a['o'],a['z'],0x8892)
                for k in range(4): g.EnableVertexAttribArray(loc+k); g.VertexAttribPointer(loc+k,4,0x1406,0,64,k*16); g.VertexAttribDivisor(loc+k,1); used.append(loc+k)
                continue
            if a is None: g.VertexAttrib4f(loc,0,0,0,1); continue
            buf(a['o'],a['z'],0x8892); g.EnableVertexAttribArray(loc); g.VertexAttribPointer(loc,a['n'],a['t'],a['norm'],a['st'],a['bo']); g.VertexAttribDivisor(loc,a['div']); used.append(loc)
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
            buf(it['ix'][0],it['ix'][3],0x8893); o=it['st']*it['ix'][2]
            g.DrawElements(4,it['cnt'],it['ix'][1],o) if it['inst'] is None else g.DrawElementsInstanced(4,it['cnt'],it['ix'][1],o,it['inst'])
        else: g.DrawArrays(4,it['st'],it['cnt']) if it['inst'] is None else g.DrawArraysInstanced(4,it['st'],it['cnt'],it['inst'])
        for l in used: g.VertexAttribDivisor(l,0); g.DisableVertexAttribArray(l)
        e=g.GetError()
        if e: print(nm,it['n'],'GL 잘못',hex(e))
    out=np.zeros((H,W,4),np.float32); g.PixelStorei(0x0D05,1); g.ReadPixels(0,0,W,H,0x1908,0x1406,out.ctypes.data); a=np.nan_to_num(out[::-1,:,:3],nan=0,posinf=50); a=np.clip(a,0,60)
    if SS>1: a=a.reshape(J['H'],SS,J['W'],SS,3).mean((1,3))
    im=Image.fromarray((post(a.astype(np.float32))*255+.5).astype(np.uint8)); im.save(f'{D}/{nm}.png'); done.append((im,J.get('label',nm))); print(nm,round(time.time()-t0,1),'초, 셈',round(time.process_time()-c0,1),flush=True)
if os.environ.get('SHEET') and done:
    k=int(os.environ.get('COLS','2')); w=int(os.environ.get('W','700')); h=round(w*done[0][0].height/done[0][0].width); r=(len(done)+k-1)//k; S=Image.new('RGB',(k*w+(k+1)*4,r*(h+4)+4),(24,24,26)); d=ImageDraw.Draw(S)
    try: f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',12)
    except Exception: f=ImageFont.load_default(12)
    for i,(im,lb) in enumerate(done): x,y=4+i%k*(w+4),4+i//k*(h+4); S.paste(im.resize((w,h),Image.LANCZOS),(x,y)); q=lb if f.getname()[0].startswith('Noto') else lb.encode('ascii','replace').decode(); b=d.textbbox((x+4,y+2),q,font=f); d.rectangle((b[0]-3,b[1]-2,b[2]+3,b[3]+2),fill=(0,0,0)); d.text((x+4,y+2),q,font=f,fill=(255,235,190))
    S.save(os.environ['SHEET'],quality=88); print(os.environ['SHEET'],S.size)
