"""스캔한 CC0 식물(Poly Haven)을 소프트웨어 GL(Mesa)로 눌러 찍어 나무·덤불·풀 그림판을 굽는다(블렌더 없이).
   test/calc /opt/art/bin/python -I tools/g2/env/g2env_c/woods.py bake [이름,이름…]   → art/g2env_c/woods/<이름>.npz
   /opt/art/bin/python -I tools/g2/env/g2env_c/woods.py pack                          → g2/assets/env/veg/g2env_c_woods_{a.webp,n.jpg}, veg/g2env_c_index.json
색 = 스캔 무늬색 × 하늘이 보이는 정도(여러 쪽에서 비춘 그림자 그림으로 셈). 결 = 잎의 결 + 수관이 둥근 결."""
import ctypes as C, json, sys, os, math, time, numpy as np
from PIL import Image
G = '/work/games/'; PH = '/work/ph/'; OUT = G + 'g2/assets/env/veg/'; TMP = G + 'art/g2env_c/woods/'; SS = int(os.environ.get('SS', 3)); NDIR = int(os.environ.get('NDIR', 36))
U, I, P, F, Z, B = C.c_uint, C.c_int, C.c_void_p, C.c_float, C.c_ssize_t, C.c_ubyte
SIG = 'activeTexture:u attachShader:uu bindAttribLocation:uup bindBuffer:uu bindFramebuffer:uu bindRenderbuffer:uu bindTexture:uu bindVertexArray:u bufferData:uzpu clear:u clearColor:ffff compileShader:u depthFunc:u disable:u drawBuffers:ip drawElements:uiup enable:u enableVertexAttribArray:u finish: framebufferRenderbuffer:uuuu framebufferTexture2D:uuuui linkProgram:u pixelStorei:ui readBuffer:u readPixels:iiiiuup renderbufferStorage:uuii texImage2D:uiiiiiuup texParameteri:uui uniform1f:if uniform2f:iff uniform3f:ifff uniform4f:iffff uniform1i:ii uniformMatrix3fv:iibp uniformMatrix4fv:iibp useProgram:u vertexAttribPointer:uiubip viewport:iiii shaderSource:uipp getShaderiv:uup getProgramiv:uup getShaderInfoLog:uipp getProgramInfoLog:uipp genBuffers:ip genTextures:ip genFramebuffers:ip genRenderbuffers:ip genVertexArrays:ip deleteBuffers:ip deleteTextures:ip deleteFramebuffers:ip deleteRenderbuffers:ip deleteVertexArrays:ip'
S = {}
for x in SIG.split(): k, a = (x.split(':') + [''])[:2]; S[k] = (None, [dict(u=U, i=I, p=P, f=F, z=Z, b=B)[c] for c in a])
S['createShader'] = (U, [U]); S['createProgram'] = (U, []); S['getUniformLocation'] = (I, [U, P]); S['checkFramebufferStatus'] = (U, [U]); S['getError'] = (U, [])
fn = {}; E = None
def init():
    global E
    os.environ.update(LIBGL_ALWAYS_SOFTWARE='1', GALLIUM_DRIVER='llvmpipe'); os.environ.setdefault('LP_NUM_THREADS', '1'); E = C.CDLL('libEGL.so.1'); E.eglGetProcAddress.restype = P; E.eglGetProcAddress.argtypes = [C.c_char_p]; E.eglGetPlatformDisplay.restype = P; E.eglGetPlatformDisplay.argtypes = [U, P, P]; d = E.eglGetPlatformDisplay(0x31DD, None, None); E.eglInitialize.argtypes = [P] * 3; E.eglInitialize(d, None, None); E.eglBindAPI(0x30A0); cfg = P(); n = I(); E.eglChooseConfig.argtypes = [P, P, P, I, P]; E.eglChooseConfig(d, (I * 5)(0x3040, 0x40, 0x3033, 0, 0x3038), C.byref(cfg), 1, C.byref(n)); E.eglCreateContext.restype = P; E.eglCreateContext.argtypes = [P] * 4; ctx = E.eglCreateContext(d, cfg if n.value else None, None, (I * 5)(0x3098, 3, 0x30FB, 0, 0x3038)); E.eglMakeCurrent.argtypes = [P] * 4; assert E.eglMakeCurrent(d, None, None, ctx)
def g(k, *a):
    f = fn.get(k)
    if f is None: r, s = S[k]; f = fn[k] = C.CFUNCTYPE(r, *s)(E.eglGetProcAddress(('gl' + k[0].upper() + k[1:]).encode()))
    return f(*a)
def gen(k): v = U(); g('gen' + k, 1, C.byref(v)); return v.value
def dele(k, v): g('delete' + k, 1, C.byref(U(v)))
def prog(vs, fs):
    p = g('createProgram')
    for t, s in ((0x8B31, vs), (0x8B30, fs)):
        h = g('createShader', t); b = C.c_char_p(('#version 300 es\nprecision highp float;\n' + s).encode()); g('shaderSource', h, 1, C.cast(C.byref(b), P), None); g('compileShader', h); v = I(); g('getShaderiv', h, 0x8B81, C.byref(v))
        if not v.value: l = C.create_string_buffer(4000); g('getShaderInfoLog', h, 4000, None, l); raise SystemExit(l.value.decode())
        g('attachShader', p, h)
    for i, n in enumerate(('aP', 'aN', 'aU')): g('bindAttribLocation', p, i, C.cast(C.c_char_p(n.encode()), P))
    g('linkProgram', p); return p
def loc(p, n): return g('getUniformLocation', p, C.cast(C.c_char_p(n.encode()), P))
VS = 'in vec3 aP; in vec3 aN; in vec2 aU; uniform mat4 uM; uniform mat3 uR; uniform vec4 uV; out vec3 vP; out vec3 vN; out vec2 vU; void main(){ vec4 w=uM*vec4(aP,1.); vP=w.xyz; vN=uR*aN; vU=aU; gl_Position=vec4((w.x-uV.x)/uV.z,(w.y-uV.y)/uV.w,-w.z/60.,1.); }'
FS = '''in vec3 vP; in vec3 vN; in vec2 vU; uniform sampler2D uT; uniform vec4 uK; uniform vec3 uE; uniform vec4 uC; uniform vec3 uH; layout(location=0) out vec4 oC; layout(location=1) out vec4 oN; layout(location=2) out vec4 oP;
void main(){ vec3 c0=texture(uT,vU).rgb; if(max(c0.r,max(c0.g,c0.b))<.10) discard; vec3 c=pow(c0,vec3(2.2)); float l=dot(c,vec3(.3,.6,.1)); c=mix(vec3(l),c,uC.w); if(uH.x>0.){ float gr=clamp((c.g-c.r*.92)/(l+.004)*3.,0.,1.); c=mix(c,l*uH*3.1,gr*.9); } c*=uC.rgb;
 vec3 n=normalize(vN); if(n.z<0.) n=-n; vec3 k=(vP-uK.xyz)/uE; k.z=max(k.z,.12); k=normalize(k+vec3(0.,.08,0.)); n=normalize(mix(n,k,uK.w)); oC=vec4(c,1.); oN=vec4(n,1.); oP=vec4(vP,1.); }'''
VD = 'in vec3 aP; in vec2 aU; uniform mat4 uM; uniform mat3 uD; uniform vec4 uS; out float vD; out vec2 vU; void main(){ vU=aU; vec3 w=(uM*vec4(aP,1.)).xyz-uS.xyz; vec3 q=uD*w; vD=q.z; gl_Position=vec4(q.xy/uS.w,q.z/uS.w,1.); }'
FD = 'in float vD; in vec2 vU; uniform sampler2D uT; out vec4 o; void main(){ vec3 c=texture(uT,vU).rgb; if(max(c.r,max(c.g,c.b))<.10) discard; o=vec4(vD,0.,0.,1.); }'
# ---------- 스캔 읽기
CACHE = {}
def scan(name, node):
    """마디 하나 → [{vao, n, tex, aoN}], 낮은 점이 y=0, 줄기가 x=z=0"""
    key = (name, node)
    if key in CACHE: return CACHE[key]
    J = json.load(open(f'{PH}{name}/{name}.gltf')); bin_ = np.memmap(f'{PH}{name}/{name}.bin', np.uint8, 'r'); A = J['accessors']; V = J['bufferViews']; T = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    def acc(i):
        a = A[i]; v = V[a['bufferView']]; t = T[a['componentType']]; c = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0); w = np.dtype(t).itemsize * c
        if st and st != w: return np.lib.stride_tricks.as_strided(bin_[o:].view(np.uint8), (a['count'], w), (st, 1)).copy().view(t).reshape(-1, c)
        return np.frombuffer(bin_, t, a['count'] * c, o).reshape(-1, c)
    nd = next(q for q in J['nodes'] if q['name'].startswith(node)); q = nd.get('rotation') or [0, 0, 0, 1]; x, y, z, w = q; Q = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]], np.float32) * np.array(nd.get('scale') or [1, 1, 1], np.float32)
    ps = []
    for p in J['meshes'][nd['mesh']]['primitives']:
        pos = np.array(acc(p['attributes']['POSITION']), np.float32) @ Q.T; nor = np.array(acc(p['attributes']['NORMAL']), np.float32) @ Q.T; uv = np.array(acc(p['attributes']['TEXCOORD_0']), np.float32); idx = np.array(acc(p['indices'])).astype(np.uint32).ravel(); m = J['materials'][p['material']]; t = J['images'][J['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri']; ps.append([pos, nor, uv, idx, t, m['name']])
    lo = np.min([q[0].min(0) for q in ps], 0); hi = np.max([q[0].max(0) for q in ps], 0); wood = [q for q in ps if not any(s in q[5] for s in ('leaves', 'twig'))] or ps; low = np.concatenate([q[0][q[0][:, 1] < lo[1] + (hi[1] - lo[1]) * .06] for q in wood] or [ps[0][0][:1]]); c = np.array([(low[:, 0].min() + low[:, 0].max()) / 2, lo[1], (low[:, 2].min() + low[:, 2].max()) / 2], np.float32) if len(low) else np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2], np.float32); parts = []
    for pos, nor, uv, idx, t, mn in ps:
        va = gen('VertexArrays'); g('bindVertexArray', va); n = len(pos); data = np.concatenate([(pos - c), nor, uv], 1).astype(np.float32); b = gen('Buffers'); g('bindBuffer', 0x8892, b); g('bufferData', 0x8892, data.nbytes, data.ctypes.data, 0x88E4)
        for i, (k, o) in enumerate(((3, 0), (3, 12), (2, 24))): g('enableVertexAttribArray', i); g('vertexAttribPointer', i, k, 0x1406, 0, 32, o)
        tri = idx.reshape(-1, 3); m = len(tri); s = max(1, m // 260000); r = np.random.default_rng(1).permutation(m)[:m // s] if s > 1 else np.arange(m); ix = np.concatenate([tri[r], np.delete(tri, r, 0)]) if s > 1 else tri; ix = np.ascontiguousarray(ix); e = gen('Buffers'); g('bindBuffer', 0x8893, e); g('bufferData', 0x8893, ix.nbytes, ix.ctypes.data, 0x88E4); g('bindVertexArray', 0); parts.append(dict(vao=va, n=m * 3, aon=len(r) * 3, tex=tex(f'{PH}{name}/{t}'), leaf=any(q in mn for q in ('leaves', 'twigs', '_twig', 'shrub_0', 'grass', 'plant', 'fern', 'celandine', 'dandelion'))))
    del bin_; CACHE[key] = (parts, lo - c, hi - c); return CACHE[key]
TX = {}
def tex(f):
    if f in TX: return TX[f]
    im = np.asarray(Image.open(f).convert('RGBA')).copy(); t = gen('Textures'); g('bindTexture', 0x0DE1, t); g('pixelStorei', 0x0CF5, 1); g('texImage2D', 0x0DE1, 0, 0x8058, im.shape[1], im.shape[0], 0, 0x1908, 0x1401, im.ctypes.data)
    for k, v in ((0x2801, 0x2601), (0x2800, 0x2601), (0x2802, 0x2901), (0x2803, 0x2901)): g('texParameteri', 0x0DE1, k, v)
    TX[f] = t; return t
def fbo(w, h, fm):
    fb = gen('Framebuffers'); g('bindFramebuffer', 0x8D40, fb); ts = []
    for i, (inf, f, t) in enumerate(fm): x = gen('Textures'); g('bindTexture', 0x0DE1, x); g('texImage2D', 0x0DE1, 0, inf, w, h, 0, f, t, None); g('texParameteri', 0x0DE1, 0x2801, 0x2600); g('texParameteri', 0x0DE1, 0x2800, 0x2600); g('framebufferTexture2D', 0x8D40, 0x8CE0 + i, 0x0DE1, x, 0); ts.append(x)
    rb = gen('Renderbuffers'); g('bindRenderbuffer', 0x8D41, rb); g('renderbufferStorage', 0x8D41, 0x81A6, w, h); g('framebufferRenderbuffer', 0x8D40, 0x8D00, 0x8D41, rb); g('drawBuffers', len(fm), (U * len(fm))(*[0x8CE0 + i for i in range(len(fm))])); assert g('checkFramebufferStatus', 0x8D40) == 0x8CD5, 'fbo'; return fb, ts, rb
def free(fb, ts, rb): dele('Framebuffers', fb); [dele('Textures', t) for t in ts]; dele('Renderbuffers', rb)
def read(i, w, h, half=False): a = np.empty((h, w, 4), np.float32); g('readBuffer', 0x8CE0 + i); g('pixelStorei', 0x0D05, 1); g('readPixels', 0, 0, w, h, 0x1908, 0x1406, a.ctypes.data); return a[::-1]
# ---------- 한 장 굽기. L = [(스캔, 마디, x, z, 크기, 도는 각, {tint, sat, hue, lean, y})]
def card(name, L, w, h, half, top, k=.62, sky=(.20, 1.12, 1.25), pitch=0., low=None):
    t0 = time.time(); cp, sp = math.cos(pitch), math.sin(pitch); PT = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]], np.float32); W, H = w * SS, h * SS; mw = half * 2; mh = mw * h / w; y0 = (-mh * .012 if top is None else top - mh) if low is None else low; D = []
    for q in L:
        s, node, x, z, sc, a = q[:6]; o = q[6] if len(q) > 6 else {}; ps, lo, hi = scan(s, node); ca, sa = math.cos(a), math.sin(a); le = o.get('lean', 0.); sy = o.get('sy', 1.); R = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]], np.float32); Ln = np.array([[math.cos(le), -math.sin(le), 0], [math.sin(le), math.cos(le), 0], [0, 0, 1]], np.float32); R = Ln @ R; M = np.eye(4, dtype=np.float32); M[:3, :3] = R @ np.diag([sc, sc * sy, sc]).astype(np.float32); M[:3, 3] = (x, o.get('y', 0.), z); cy = (lo[1] * .4 + hi[1] * .6) * sc * sy; cr = np.array([x + R[0] @ np.array([(lo[0] + hi[0]) / 2, 0, (lo[2] + hi[2]) / 2]) * sc, cy, z], np.float32); el = np.maximum(np.array([hi[0] - lo[0], (hi[1] - lo[1]) * sy, hi[2] - lo[2]]) * sc * .5, .05); M[:3] = PT @ M[:3]; cr = (PT @ cr).astype(np.float32); D.append((ps, M, R, cr, el, o))
    pg = card.pg; fb = fbo(W, H, [(0x881A, 0x1908, 0x140B), (0x881A, 0x1908, 0x140B), (0x8814, 0x1908, 0x1406)]); g('viewport', 0, 0, W, H); g('clearColor', 0, 0, 0, 0); g('clear', 0x4100); g('enable', 0x0B71); g('disable', 0x0B44); g('useProgram', pg); g('uniform4f', loc(pg, 'uV'), 0, y0 + mh / 2, mw / 2, mh / 2); g('uniform1i', loc(pg, 'uT'), 0); g('activeTexture', 0x84C0)
    for ps, M, R, cr, el, o in D:
        m = np.ascontiguousarray(M.T, np.float32); r = np.ascontiguousarray(R.T, np.float32); g('uniformMatrix4fv', loc(pg, 'uM'), 1, 0, m.ctypes.data); g('uniformMatrix3fv', loc(pg, 'uR'), 1, 0, r.ctypes.data); g('uniform3f', loc(pg, 'uE'), *map(float, el))
        for p in ps: t = o.get('tint', (1, 1, 1)) if p['leaf'] else o.get('wood', (1, 1, 1)); hu = o.get('hue') if p['leaf'] else None; g('uniform3f', loc(pg, 'uH'), *(hu or (0, 0, 0))); g('uniform4f', loc(pg, 'uC'), *map(float, t), float(o.get('sat', 1.))); g('uniform4f', loc(pg, 'uK'), *map(float, cr), k if p['leaf'] else .25); g('bindTexture', 0x0DE1, p['tex']); g('bindVertexArray', p['vao']); g('drawElements', 4, p['n'], 0x1405, None)
    col, nor, pos = read(0, W, H), read(1, W, H), read(2, W, H); free(*fb); cov = pos[..., 3] > .5; Q = pos[cov][:, :3]; t1 = time.time()
    lo = Q.min(0); hi = Q.max(0); lo[2] = min(lo[2], min(d[3][2] - d[4][2] for d in D)); hi[2] = max(hi[2], max(d[3][2] + d[4][2] for d in D)); ce = (lo + hi) / 2; rad = float(np.linalg.norm(hi - lo) / 2 * 1.02); N = 1024; px = 2 * rad / N; pd = card.pd; fb = fbo(N, N, [(0x8814, 0x1908, 0x1406)]); g('viewport', 0, 0, N, N); g('useProgram', pd); g('uniform4f', loc(pd, 'uS'), *map(float, ce), rad); acc = np.zeros(len(Q), np.float32); ws = 0.; rg = np.random.default_rng(5)
    for i in range(NDIR):
        y = 1 - (i + .5) / NDIR * 1.12; ph = i * 2.39996 + .4; r = math.sqrt(max(0, 1 - y * y)); d = np.array([math.cos(ph) * r, y, math.sin(ph) * r]); wt = .30 + .70 * max(0, y) + .25 * max(0, d[2]); up = np.array([0, 1, 0]) if abs(y) < .95 else np.array([1, 0, 0]); u = np.cross(up, d); u /= np.linalg.norm(u); v = np.cross(d, u); DM = np.array([u, v, -d], np.float32) @ PT.T.astype(np.float32); g('clearColor', 9, 9, 9, 9); g('clear', 0x4100); mm = np.ascontiguousarray(DM.T, np.float32); g('uniformMatrix3fv', loc(pd, 'uD'), 1, 0, mm.ctypes.data)
        for ps, M, R, cr, el, o in D:
            m = np.ascontiguousarray(M.T, np.float32); g('uniformMatrix4fv', loc(pd, 'uM'), 1, 0, m.ctypes.data)
            for p in ps: g('bindTexture', 0x0DE1, p['tex']); g('bindVertexArray', p['vao']); g('drawElements', 4, p['aon'], 0x1405, None)
        sm = read(0, N, N)[::-1, :, 0]; q = (Q - ce) @ DM.T.astype(np.float32); ix = np.clip(((q[:, 0] / rad * .5 + .5) * N + rg.random(len(q)) - .5).astype(np.int32), 0, N - 1); iy = np.clip(((q[:, 1] / rad * .5 + .5) * N + rg.random(len(q)) - .5).astype(np.int32), 0, N - 1); dd = q[:, 2] - sm[iy, ix] - px * 2.5; acc += wt * (1 - np.clip(dd / (rad * .10), 0, 1) ** .5); ws += wt
    free(*fb); vis = np.zeros((H, W), np.float32); vis[cov] = acc / ws; a0, a1, gm = sky; m = (a0 + a1 * vis ** gm)[..., None]; cw = cov.astype(np.float32); box = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3)); al = box(cw[..., None])[..., 0]; dv = np.maximum(al, 1e-4)[..., None]; c = box(col[..., :3] * m * cw[..., None]) / dv; n = box(nor[..., :3] * cw[..., None]); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-5)
    os.makedirs(TMP, exist_ok=True); np.savez_compressed(TMP + name + '.npz', c=c.astype(np.float16), a=al.astype(np.float16), n=n.astype(np.float16), size=np.array([mw, mh])); mc = (c * al[..., None]).sum((0, 1)) / max(al.sum(), 1e-6); print(f'{name} {w}x{h} {mw:.2f}x{mh:.2f}m 덮음 {al.mean():.2f} 하늘 {vis[cov].mean():.2f} 평균색 {mc.round(3).tolist()} {t1 - t0:.1f}+{time.time() - t1:.1f}s', flush=True)
RN = np.random.default_rng(11); u = lambda a, b: float(RN.uniform(a, b)); ang = lambda: u(0, 6.283)
PINE = dict(tint=(1.05, 1.12, .92), sat=.82, wood=(1.15, 1., .9)); FIR = dict(tint=(1.0, 1.08, .92), sat=.8)
OAK = dict(tint=(.62, .74, .50), sat=.72); OAK2 = dict(tint=(.52, .66, .46), sat=.70); SH = dict(tint=(.72, .80, .60), sat=.66); SHR = dict(tint=(.80, .80, .60), sat=.62)
GR = dict(tint=(.92, .92, .72), sat=.74)
pn = ['pine_sapling_medium_a', 'pine_sapling_medium_b', 'pine_sapling_medium_c']; se = 'searsia_lucida_'; s2 = 'shrub_02_'
def und(x0, x1, z0, z1, n, s=(.5, 1.0)): # 숲 바닥의 떨기
    return [('searsia_lucida', se + str(RN.choice(list('cdefg'))), u(x0, x1), u(z0, z1), u(*s), ang(), SHR) if u(0, 1) < .6 else ('shrub_02', s2 + str(RN.choice(list('abcd'))), u(x0, x1), u(z0, z1), u(*s) * .8, ang(), SH) for _ in range(n)]
def bank(L, n, x, z, kinds, s, o=None, edge=1.4): # 풀둑: 가운데가 높고 양끝이 낮다
    for _ in range(n):
        X = u(-x, x); e = 1 - abs(X / x) ** 2.2; k = kinds[int(u(0, len(kinds)) * .9999)]; q = dict(GR if o is None else o); v = u(.75, 1.25); q['tint'] = tuple(t * v for t in q['tint']); q['lean'] = u(-.22, .22); q['sy'] = u(.85, 1.25); L.append((k[0], k[1], X, u(-z, z), k[2] * u(*s) * (.42 + .58 * e), ang(), q))
    return L
def patch(L, n, rx, rz, kinds, s, o=None, back=None): # 풀밭 한 자리: 가장자리가 들쭉날쭉한 둥근 무더기. 비스듬히 내려다본 모습으로 굽는다
    p1, p2, p3 = ang(), ang(), ang()
    for _ in range(n):
        a = ang(); r = math.sqrt(u(0, 1)) * (.80 + .16 * math.sin(a * 2 + p1) + .13 * math.sin(a * 3 + p2) + .10 * math.sin(a * 7 + p3)); X, Z = math.cos(a) * r * rx, math.sin(a) * r * rz; e = max(0., 1 - r ** 2.4); kk = kinds[int(u(0, len(kinds)) * .9999)]; q = dict(GR if o is None else o); v = u(.72, 1.28); q['tint'] = tuple(t * v for t in q['tint']); q['lean'] = u(-.25, .25); q['sy'] = u(.8, 1.3); L.append((kk[0], kk[1], X, Z, kk[2] * u(*s) * (.40 + .60 * e), ang(), q))
    return L
G1 = 'grass_medium_01_'; G2 = 'grass_medium_02_'; lawn = [('grass_medium_01', G1 + q, 2.3) for q in ('tall_a', 'tall_b', 'tall_c', 'mid_a', 'mid_b', 'large_b')] + [('grass_medium_02', G2 + q, 1.9) for q in 'bcde']; tallg = [('grass_medium_02', G2 + q, 3.1) for q in 'cde'] + [('grass_medium_01', G1 + q, 4.4) for q in ('tall_a', 'tall_b', 'tall_c')]
weeds = [('shrub_03', 'shrub_03_' + q, 1.5) for q in 'abcd'] + [('fern_02', 'fern_02_' + q, .85) for q in 'abcd'] + [('nettle_plant', 'nettle_plant_tall_' + q, 2.6) for q in 'ab'] + [('periwinkle_plant', 'periwinkle_plant_0' + q, 1.5) for q in '123'] + lawn[:4]; WD = dict(tint=(.75, .82, .62), sat=.66)
CARDS = { # 이름: (만드는 법, 너비px, 높이px, 반너비 m)
  'pn_a': (lambda: [('pine_sapling_medium', pn[0], 0, 0, .56, .3, PINE)], 224, 480, 1.52), 'pn_b': (lambda: [('pine_sapling_medium', pn[1], 0, 0, .56, 1.2, PINE)], 240, 416, 1.52), 'pn_c': (lambda: [('pine_sapling_medium', pn[2], 0, 0, .56, 2.2, PINE)], 208, 352, 1.20),
  'pn_g': (lambda: [('pine_sapling_medium', pn[i], x, z, s, a, PINE) for i, x, z, s, a in ((2, -4.7, .8, .44, .2), (1, -3.1, -.9, .50, 1.4), (0, -1.0, -.2, .50, 2.6), (2, .7, 1.2, .50, 4.0), (1, 2.3, -.6, .56, 5.1), (2, 4.0, .4, .52, .9), (2, 5.1, 1.0, .33, 3.0), (2, -5.6, 1.2, .28, 2.0))] + und(-5.6, 5.6, .6, 2.0, 13, (.45, .85)), 736, 384, 6.4),
  'fr_a': (lambda: [('fir_sapling_medium', 'fir_sapling_medium_a', 0, 0, .74, .5, FIR)], 224, 400, 1.95), 'fr_b': (lambda: [('fir_sapling_medium', 'fir_sapling_medium_b', 0, 0, .74, 2.1, FIR)], 192, 352, 1.60),
  'ok_a': (lambda: [('tree_small_02', 'tree_small_02', -.72, 0, 1.55, .6, OAK)], 352, 512, 2.62), 'ok_b': (lambda: [('island_tree_01', 'island_tree_01', 0, 0, 1.45, 1.1, OAK2)], 480, 512, 3.72), 'ok_c': (lambda: [('island_tree_02', 'island_tree_02', -1.05, 0, 1.45, 2.3, OAK2)], 416, 352, 3.30),
  'ok_g': (lambda: [('island_tree_01', 'island_tree_01', -4.4, -.6, 1.30, .4, OAK2), ('tree_small_02', 'tree_small_02', -1.4, .5, 1.45, 2.0, OAK), ('island_tree_02', 'island_tree_02', 1.5, 1.2, 1.25, 3.6, OAK2), ('island_tree_01', 'island_tree_01', 4.4, -.4, 1.42, 4.4, OAK2), ('island_tree_02', 'island_tree_02', -6.6, 1.0, .95, 1.0, OAK2), ('tree_small_02', 'tree_small_02', 7.2, .6, 1.05, .9, OAK)] + und(-7.6, 7.6, .8, 2.4, 14, (.6, 1.1)), 800, 384, 8.9),
  'po_a': (lambda: [('tree_small_02', 'tree_small_02', -.30, 0, .95, .6, {**OAK, 'sy': 2.35}), ('tree_small_02', 'tree_small_02', -.05, -.1, .72, 2.6, {**OAK, 'sy': 2.0, 'y': .5})], 176, 576, 1.75), 'po_b': (lambda: [('tree_small_02', 'tree_small_02', 0, 0, .84, 3.4, {**OAK, 'sy': 2.7}), ('island_tree_01', 'island_tree_01', 0, .1, .42, 1.2, {**OAK2, 'sy': 2.6, 'y': 1.6})], 176, 576, 1.75),
  'sh_a': (lambda: [('searsia_lucida', se + 'a', -.35, 0, .95, .3, SHR), ('searsia_lucida', se + 'c', .62, .25, .85, 2.0, SHR), ('searsia_lucida', se + 'e', -.95, .4, .8, 1.0, SHR)], 256, 224, 1.52), 'sh_b': (lambda: [('searsia_lucida', se + 'c', -.42, 0, .80, .3, SHR), ('searsia_lucida', se + 'd', .55, .1, .85, 1.7, SHR), ('searsia_lucida', se + 'f', 1.05, .3, .95, .7, SHR), ('searsia_lucida', se + 'g', -1.05, .3, .9, 2.0, SHR)] + bank([], 26, 1.15, .4, weeds, (.8, 1.3), WD), 272, 176, 1.40),
  'th_a': (lambda: [(('searsia_lucida', se + 'abcdefg'[i % 7], -3.1 + i * .31, u(-.4, .5), u(.52, .74) * (1.45 if i % 7 in (4, 5, 6) else 1) * (1 - .35 * abs(i - 10) / 10), ang(), SHR) if i % 3 else ('shrub_02', s2 + 'abcd'[i % 4], -3.1 + i * .31, u(-.3, .6), u(.6, .85), ang(), SH)) for i in range(21)] + bank([], 95, 3.4, .5, weeds, (.8, 1.4), WD), 704, 160, 3.75),
  'th_b': (lambda: [(('searsia_lucida', se + 'cdefg'[i % 5], -2.1 + i * .28, u(-.3, .4), u(.62, .95) * (1 - .4 * abs(i - 7.5) / 7.5), ang(), SHR) if i % 4 else ('shrub_02', s2 + 'bd'[i % 2], -2.1 + i * .28, u(-.2, .5), u(.5, .7), ang(), SH)) for i in range(16)] + bank([], 70, 2.35, .4, weeds, (.8, 1.3), WD), 512, 128, 2.65),
  'sw_a': (lambda: bank([], 210, 1.95, .30, lawn, (.62, 1.05)), 640, 112, 2.05), 'sw_b': (lambda: bank([], 170, 1.55, .26, lawn, (.42, .78)), 512, 80, 1.65), 'sw_t': (lambda: bank([], 130, 1.1, .28, tallg, (.6, 1.05)), 384, 224, 1.26), 'sw_w': (lambda: bank([], 90, 1.45, .28, weeds, (.7, 1.15), WD), 448, 112, 1.56),
  'pa_a': (lambda: patch([], 330, 1.75, 1.30, lawn, (.55, 1.0)), 640, 176, 1.90, dict(pitch=.27, low=-.355)), 'pa_b': (lambda: patch([], 190, 1.28, .88, lawn + tallg[:3], (.5, .95)), 512, 144, 1.40, dict(pitch=.27, low=-.245)), 'pa_w': (lambda: patch(patch([], 70, 1.22, .82, weeds, (.65, 1.1), WD), 90, 1.22, .82, lawn, (.5, .9)), 480, 160, 1.35, dict(pitch=.27, low=-.235)),
  'tf_a': (lambda: bank([], 46, .40, .16, lawn + tallg[:3], (.6, 1.0)), 176, 128, .56), 'tf_b': (lambda: bank([], 30, .36, .15, tallg, (.55, .95)), 160, 176, .52), 'tf_w': (lambda: bank([], 22, .36, .15, weeds, (.7, 1.1), WD), 160, 112, .50)}
SKY = {**{q: (.34, .98, 1.1) for q in ('sw_a', 'sw_b', 'sw_t', 'sw_w', 'tf_a', 'tf_b', 'tf_w', 'pa_a', 'pa_b', 'pa_w')}}
CARDS.update({n: (None, w, h, m) for n, w, h, m in (('ba_a', 416, 448, 4.0), ('ba_b', 272, 480, 2.55), ('ba_c', 336, 336, 3.0), ('bs_a', 272, 192, 1.42), ('bs_b', 336, 160, 1.90))}) # bare.py 가 그린 잎 진 나무
def ragged(a, n): # 위가 자로 자른 듯 끊긴 풀밭 카드: 줄기마다 다른 높이에서 풀어 준다
    R = np.random.default_rng(sum(map(ord, n))); h, w = a.shape; x = np.arange(w); k = sum(np.interp(x / s, np.arange(int(w / s) + 3), R.random(int(w / s) + 3)) * q for s, q in ((26, 16), (7, 14), (2, 10))); y = np.arange(h)[:, None]; return a * np.clip((y - k[None]) / 5., 0, 1)
def bake(names):
    global RN
    sk = open(TMP + 'skip.txt').read().split() if os.path.exists(TMP + 'skip.txt') else []; names = [q for q in names if q not in sk]
    if not names: return
    init(); card.pg = prog(VS, FS); card.pd = prog(VD, FD)
    fs = TMP + 'first.txt'; nx = [q for q in open(fs).read().split() if q in CARDS and not os.path.exists(TMP + q + '.npz')][:1] if os.path.exists(fs) else [] # 급한 그림을 한 장 먼저
    for n in nx + [q for q in names if q not in nx]: RN = np.random.default_rng(100 + sum(map(ord, n)) * 7); f, w, h, half = CARDS[n][:4]; ex = CARDS[n][4] if len(CARDS[n]) > 4 else {}; card(n, f(), w, h, half, None, sky=SKY.get(n, (.20, 1.12, 1.25)), k=.45 if n[:2] in ('sw', 'tf', 'pa') else .62, **ex)
def compose(name, w, h, half, items): # 이미 구운 낱장을 겹쳐 숲 한 덩이를 만든다: items = [(그림, x m, 크기, 뒤집기, 밝기)], 뒤의 것부터
    d = w / (2 * half); C = np.zeros((h, w, 3), np.float32); N = np.zeros((h, w, 3), np.float32); A = np.zeros((h, w), np.float32); rs = lambda m, W, H: np.dstack([np.asarray(Image.fromarray(m[..., i]).resize((W, H), Image.BOX if W < m.shape[1] else Image.BICUBIC)) for i in range(m.shape[2])])
    for q, x, sc, fl, br in items:
        z = np.load(TMP + q + '.npz'); a = z['a'].astype(np.float32); c = z['c'].astype(np.float32) * np.array({'ok_a': (1.12, .84, .90)}.get(q, (1, 1, 1)), np.float32); n = z['n'].astype(np.float32); mw, mh = z['size']; W, H = max(4, round(float(mw) * sc * d)), max(4, round(float(mh) * sc * d))
        if fl: a, c, n = a[:, ::-1], c[:, ::-1], n[:, ::-1].copy(); n[..., 0] *= -1
        pm = rs(np.dstack([a, c * a[..., None], n * a[..., None]]).astype(np.float32), W, H); pm[..., 0] = np.clip(pm[..., 0] * 1.12, 0, 1); x0 = round(w / 2 + x * d - W / 2); y0 = h - H; sx, sy = max(0, -x0), max(0, -y0); ex, ey = min(W, w - x0), H
        if ex <= sx: continue
        P = pm[sy:ey, sx:ex]; Y, X = slice(y0 + sy, y0 + ey), slice(x0 + sx, x0 + ex); al = P[..., 0:1]; yy = np.linspace(1, 0, H)[sy:ey][:, None, None]; sh = br * (.72 + .28 * np.clip(yy * 2.2, 0, 1)); C[Y, X] = C[Y, X] * (1 - al) + P[..., 1:4] * sh; N[Y, X] = N[Y, X] * (1 - al) + P[..., 4:7]; A[Y, X] = A[Y, X] * (1 - al[..., 0]) + al[..., 0]
    dv = np.maximum(A, 1e-4)[..., None]; n = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-5); np.savez_compressed(TMP + name + '.npz', c=(C / dv).astype(np.float16), a=A.astype(np.float16), n=n.astype(np.float16), size=np.array([2 * half, 2 * half * h / w])); print(name, w, h, '덮음', round(float(A.mean()), 2), flush=True)
COMP = { # 이름: (너비px, 높이px, 반너비 m, 낱장들)
  'ok_g': (800, 384, 8.9, [('ok_b', -4.9, .92, 0, .62), ('ok_a', 1.2, .98, 1, .62), ('ok_b', 5.5, .86, 1, .64), ('ok_c', -5.8, .92, 1, .72), ('ok_a', -1.9, .92, 0, .80), ('ok_c', 3.0, 1.12, 0, .82), ('ok_b', 6.0, .72, 0, .84), ('ok_a', -5.4, .66, 1, .92), ('ok_c', -.2, .82, 1, .96), ('sh_a', -7.3, 1.0, 0, .9), ('sh_b', -3.4, 1.1, 1, .95), ('sh_a', 1.6, 1.05, 1, .95), ('sh_b', 5.2, 1.1, 0, .95), ('sh_a', 7.4, .9, 0, .95), ('sh_b', -.9, .85, 0, 1.0), ('sh_a', -5.6, .8, 1, 1.0)])}
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def bleed(rgb, a, n=20):
    w = (a > .03).astype(np.float32)[..., None]; c = rgb * w
    for _ in range(n):
        s = c.copy(); k = w.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): s += np.roll(c, (dy, dx), (0, 1)); k += np.roll(w, (dy, dx), (0, 1))
        f = np.where(k > 0, s / np.maximum(k, 1e-6), 0); m = w > 0; c = np.where(m, c, f); w = np.where(m, w, (k > 0).astype(np.float32))
    avg = (rgb * a[..., None]).sum((0, 1)) / max(a.sum(), 1e-6); return np.where(w > 0, c, avg)
OX = {'ok_a': -.153, 'ok_c': -.20} # 줄기 밑동이 그림 가운데에서 벗어난 만큼(너비에 견준 값)
def pack(W=2048, H=1792, q=74):
    have = [n for n in CARDS if os.path.exists(TMP + n + '.npz')]; L = sorted(have, key=lambda n: (-CARDS[n][2], -CARDS[n][1])); used = []; A8 = np.zeros((H, W, 4), np.float32); N8 = np.full((H, W, 3), .5, np.float32); N8[..., 2] = 1; idx = {}
    for n in L:
        d = np.load(TMP + n + '.npz'); a = d['a'].astype(np.float32); a = ragged(a, n) if n[:3] == 'pa_' else a; h, w = a.shape; c = [(yy, xx) for xx in [0] + [u[0] + u[2] for u in used] for yy in [0] + [u[1] + u[3] for u in used] if xx + w <= W and yy + h <= H and all(xx >= u[0] + u[2] or xx + w <= u[0] or yy >= u[1] + u[3] or yy + h <= u[1] for u in used)]; assert c, ('자리가 없음', n); y, x = min(c); used.append((x, y, w, h)); A8[y:y + h, x:x + w, :3] = bleed(d['c'].astype(np.float32), a); A8[y:y + h, x:x + w, 3] = a; N8[y:y + h, x:x + w] = bleed(d['n'].astype(np.float32), a) * .5 + .5; mw, mh = d['size']; idx[n] = {'uv': [x / W, y / H, w / W, h / H], 'w': round(float(mw), 3), 'h': round(float(mh), 3), 'm': [round(float(v), 4) for v in (d['c'].astype(np.float32) * a[..., None]).sum((0, 1)) / max(a.sum(), 1e-6)], **({'o': OX[n]} if n in OX else {})}
    HH = max(u[1] + u[3] for u in used); print('쓴 높이', HH, '/', H); im = Image.fromarray((np.dstack([srgb(A8[..., :3]), A8[..., 3]]) * 255 + .5).astype(np.uint8), 'RGBA'); im.save(OUT + 'g2env_c_woods_a.tmp', 'WEBP', quality=q, alpha_quality=80, method=int(os.environ.get('WM', 6)), exact=True); Image.fromarray((np.clip(N8, 0, 1) * 255 + .5).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + 'g2env_c_woods_n.tmp', 'JPEG', quality=78); f = OUT + 'g2env_c_index.json'; J = json.load(open(f)) if os.path.exists(f) else {}; J['g2env_c_woods'] = idx; open(f + '.tmp', 'w').write(json.dumps(J, separators=(',', ':'))); [os.replace(OUT + a, OUT + b) for a, b in (('g2env_c_woods_a.tmp', 'g2env_c_woods_a.webp'), ('g2env_c_woods_n.tmp', 'g2env_c_woods_n.jpg'), ('g2env_c_index.json.tmp', 'g2env_c_index.json'))]; print({q: os.path.getsize(OUT + 'g2env_c_woods' + q) // 1024 for q in ('_a.webp', '_n.jpg')}, 'KB')
    b = Image.new('RGBA', (W, H), (112, 122, 130, 255)); b.alpha_composite(im); b.convert('RGB').save(TMP + 'sheet.jpg', quality=88)
if __name__ == '__main__':
    if sys.argv[1] == 'comp': [compose(n, *COMP[n]) for n in sys.argv[2].split(',')]
    elif sys.argv[1] == 'bake': bake(sys.argv[2].split(',') if len(sys.argv) > 2 else list(CARDS))
    else: pack()
