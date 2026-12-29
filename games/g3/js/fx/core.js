// 효과 공통 뼈대: 공용 유니폼, 색 띠(ramp), 셰이더 조각, 인스턴스 풀.
// 원칙: 모든 효과는 "태어난 시각 + 처음 값"만 적어 두고 셰이더가 시각(uTime)으로 모양을 계산한다.
//       그래서 멈칫(hit stop)·느린 화면은 시계만 늦추면 되고, CPU 는 태어날 때만 일한다.

// ── 색 띠: 이름마다 [위치(0..1), sRGB 색, 밝기 배수] 를 이어 64칸으로 굽는다. 밝기 1 이상은 블룸이 번진다 ──
export const RAMPS = {
  fire:    [[0,'#fff4c8',2.3],[.16,'#ffdc58',1.5],[.36,'#ff9420',1.22],[.6,'#ec3c12',1.05],[.82,'#8c1410',.8],[1,'#2a0a0c',.5]],
  ember:   [[0,'#fff0b0',2.9],[.3,'#ffae2e',2.3],[.65,'#ff4a12',1.6],[1,'#8a1408',.8]],
  lava:    [[0,'#fff2c0',2.3],[.25,'#ffc23a',1.6],[.5,'#ff6a14',1.25],[.75,'#c8210c',1.0],[1,'#3a0a08',.6]],
  smoke:   [[0,'#6b5550',1],[.4,'#4a3f42',1],[1,'#2d2a30',1]],
  dust:    [[0,'#e2c592',1],[.5,'#cda775',1],[1,'#a98256',1]],
  ice:     [[0,'#ffffff',1.9],[.25,'#c8f4ff',1.35],[.55,'#56c0f4',1.12],[.8,'#2a74d8',1],[1,'#14327c',.8]],
  frost:   [[0,'#ffffff',1.15],[.5,'#d2ecf8',1.0],[1,'#86b8e0',1]],
  thunder: [[0,'#ffffff',2.8],[.2,'#fff3a0',2.0],[.45,'#ffd23c',1.5],[.7,'#9a5cf0',1.25],[1,'#2c1a6e',.9]],
  violet:  [[0,'#ffffff',2.5],[.25,'#e2c8ff',1.7],[.6,'#8c54f4',1.3],[1,'#24135e',.9]],
  jade:    [[0,'#ffffff',1.6],[.3,'#c8f8e0',1.2],[.65,'#56c4a4',1.0],[1,'#1c5a58',.8]],
  wind:    [[0,'#ffffff',1.25],[.5,'#d8efe9',1.05],[1,'#8fbdb8',1]],
  ink:     [[0,'#07070b',1],[.5,'#15141c',1],[1,'#3a3844',1]],
  inkfire: [[0,'#ffd27a',2.0],[.12,'#ff6a1c',1.5],[.3,'#7a1410',.9],[.5,'#120a0e',1],[1,'#241f28',1]],
  moon:    [[0,'#fffdf2',1.9],[.22,'#ffeaa0',1.35],[.55,'#f2b83e',1.08],[.8,'#6a78b8',1],[1,'#1c2350',.9]],
  earth:   [[0,'#ffe9b0',1.7],[.3,'#f0a84a',1.25],[.65,'#9a5a2c',1],[1,'#4a2c1c',1]],
  stone:   [[0,'#fff0cc',1.05],[.3,'#d9b98a',1],[.55,'#a07e5c',1],[.8,'#5f4a42',1],[1,'#2e2529',1]],
  gold:    [[0,'#fffbe6',2.3],[.4,'#ffd65a',1.55],[1,'#c8781a',1.0]],
  heal:    [[0,'#ffffff',1.9],[.35,'#d8ffb8',1.35],[1,'#58c070',1]],
  steel:   [[0,'#ffffff',2.6],[.35,'#ffe48c',1.7],[1,'#ff8a2a',1.15]],
  red:     [[0,'#ffe2b8',1.7],[.14,'#ff7a3c',1.3],[.36,'#e8281a',1.08],[1,'#8c1014',.9]],
  warn:    [[0,'#ffe0b0',1.6],[.35,'#ff4a28',1.15],[1,'#a8120e',1]],
  snow:    [[0,'#ffffff',1.1],[1,'#eaf4ff',1.0]],
  rain:    [[0,'#dfeaf2',.9],[1,'#a8bccb',.8]],
  petal:   [[0,'#ffe9ee',1.1],[1,'#ffb9c8',1]],
  leaf:    [[0,'#a8c46a',1],[1,'#5c7a3a',1]],
  leafdry: [[0,'#e0a84a',1],[1,'#a05a24',1]],
  paper:   [[0,'#fbf6e8',1],[1,'#e8dfc6',1]],
  debris:  [[0,'#8a6a4c',1],[1,'#5a4434',1]],
  lilac:   [[0,'#ffffff',1.7],[.22,'#efe6ff',1.22],[.5,'#b7a4f2',1.0],[.78,'#5b4bb4',.9],[1,'#1d1845',.8]],
  silk:    [[0,'#ffd9a0',1.3],[.3,'#ff5a34',1.05],[.6,'#cf1f1c',1],[1,'#6a0d14',1]],
};
export const ROW = {}; Object.keys(RAMPS).forEach((k, i) => ROW[k] = i);
const NROW = 32;

export const srgb = (h) => { const n = parseInt(h.slice(1), 16), f = (v) => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return [f(n >> 16), f(n >> 8 & 255), f(n & 255)]; };

function bakeRamps(THREE) {
  const W = 64, d = new Uint16Array(W * NROW * 4), H = THREE.DataUtils.toHalfFloat;
  Object.values(RAMPS).forEach((st, r) => {
    const s = st.map(([p, c, b]) => { const q = srgb(c); return [p, q[0] * b, q[1] * b, q[2] * b]; });
    for (let i = 0; i < W; i++) {
      const u = i / (W - 1); let k = 0; while (k < s.length - 2 && u > s[k + 1][0]) k++;
      const a = s[k], b = s[k + 1], t = Math.min(1, Math.max(0, (u - a[0]) / (b[0] - a[0]))), o = (r * W + i) * 4;
      for (let j = 0; j < 3; j++) d[o + j] = H(a[j + 1] + (b[j + 1] - a[j + 1]) * t); d[o + 3] = H(1);
    }
  });
  const t = new THREE.DataTexture(d, W, NROW, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}

// ── 셰이더 조각 ──
export const VERT = /* glsl */`
uniform float uTime; uniform sampler2D uGroundTex; uniform vec4 uGroundBox; uniform float uGroundOn;
float groundY(vec2 p){ return uGroundOn<.5 ? 0. : texture2D(uGroundTex,(p-uGroundBox.xy)*uGroundBox.zw).r; }
float h11(float n){ return fract(sin(n*127.1+3.7)*43758.5453); }
vec3 h13(float n){ return fract(sin(vec3(n*127.1+1.3,n*269.5+7.1,n*419.2+5.9))*43758.5453); }
mat2 rot2(float a){ float c=cos(a),s=sin(a); return mat2(c,s,-s,c); }
#define HIDE gl_Position=vec4(0.,0.,2.,1.); return
`;
export const FRAG = /* glsl */`
uniform float uTime; uniform sampler2D uAtlas,uNoise,uRamp,uBrush,uFlame,uInk,uCrack,uFrost,uMarks; uniform float uBright; uniform vec3 uStage,uSoil; uniform vec4 uSee;   // uStage: 무대 빛(낮=1). 먼지·연기·바위처럼 스스로 빛나지 않는 것에 곱한다
vec3 ramp(float u,float row){ return texture2D(uRamp,vec2(clamp(u,0.,1.)*.984+.008,(row+.5)/${NROW}.)).rgb; }
float h11(float n){ return fract(sin(n*127.1+3.7)*43758.5453); }
float h21(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
mat2 rot2(float a){ float c=cos(a),s=sin(a); return mat2(c,s,-s,c); }
vec4 nz(vec2 p){ return texture2D(uNoise,p); }
// 붓질 그림첩에서 획 하나(id 0~11). uv.x 획을 따라, uv.y 옆. 돌려주는 값 = 먹의 세기
float stroke(float id,vec2 uv){ id=floor(id+.5); float r=floor(id/3.),c=id-r*3.; vec3 s=texture2D(uBrush,vec2(uv.x*.996+.002,(r+clamp(uv.y,.02,.98))*.25)).rgb; return (c<.5?s.r:c<1.5?s.g:s.b)*smoothstep(0.,.05,min(uv.y,1.-uv.y)); }
// 필름(8x4칸)에서 두 장을 섞어 뽑는다. uv.y 는 위가 1. loop=1 이면 되풀이, wrap=1 이면 가로로 이어 붙임
vec3 flip(sampler2D t,vec2 uv,float f,float loop,float wrap){
  vec2 dx=dFdx(uv)*vec2(.125,.25),dy=dFdy(uv)*vec2(.125,.25); float a=floor(f),k=f-a,b=a+1.; if(loop>.5){ a=mod(a,32.); b=mod(b,32.); } else { a=min(a,31.); b=min(b,31.); }
  vec2 q=vec2(wrap>.5?fract(uv.x):uv.x,1.-uv.y); if(q.y<0.||q.y>1.||q.x<0.||q.x>1.) return vec3(0.); q=q*.992+.004;
  vec3 A=textureGrad(t,(vec2(mod(a,8.),floor(a/8.))+q)*vec2(.125,.25),dx,dy).rgb,B=textureGrad(t,(vec2(mod(b,8.),floor(b/8.))+q)*vec2(.125,.25),dx,dy).rgb; return mix(A,B,k); }
float st(float e,float x){ float w=fwidth(x)*.75+1e-4; return smoothstep(e-w,e+w,x); }        // 화면 화소에 맞춘 딱딱한 경계
// 만화 불 색: 뜨거움 h 를 다섯 단으로 끊는다(테두리·붉음·주황·노랑·흰빛)
vec3 fireTone(float h,float row){ vec3 c=ramp(.95,row)*.55; c=mix(c,ramp(.70,row),st(.20,h)); c=mix(c,ramp(.42,row),st(.36,h)); c=mix(c,ramp(.20,row),st(.58,h)); return mix(c,ramp(.04,row),st(.82,h)); }
// 주인공을 덮는 조각은 주인공 둘레(가로 0.75m, 세로 1.1m)에서 옅어진다: 효과가 아무리 커도 주인공은 보인다. 땅 자국은 빼고(NOSEE), 발 획은 덜(GAPMIN)
#ifndef GAPMIN
#define GAPMIN .20
#endif
#ifdef NOSEE
#define heroGap() 1.
#else
float heroGap(){ if(uSee.z<=0.||1./gl_FragCoord.w>uSee.w*1.03) return 1.; vec2 q=(gl_FragCoord.xy-uSee.xy)/(uSee.z*.56); q.y*=.68; return mix(GAPMIN,1.,smoothstep(.62,1.25,length(q))); }
#endif
// 곱해진 알파로 내보낸다. solid=1 이면 덮어 칠하기, 0 이면 더하기
void put(vec3 c,float a,float solid){ a*=heroGap(); if(a<.004) discard; gl_FragColor=vec4(c*a,a*solid);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

export function createCore(THREE, { quality = 'high' } = {}) {
  const U = {
    uTime: { value: 0 }, uGroundTex: { value: null }, uGroundBox: { value: new THREE.Vector4(0, 0, 1, 1) }, uGroundOn: { value: 0 },
    uAtlas: { value: null }, uNoise: { value: null }, uBrush: { value: null }, uFlame: { value: null }, uInk: { value: null }, uCrack: { value: null }, uFrost: { value: null }, uMarks: { value: null }, uSword: { value: null }, uStage: { value: new THREE.Vector3(1, 1, 1) }, uRamp: { value: bakeRamps(THREE) }, uBright: { value: 1 }, uSoil: { value: new THREE.Color('#2a211c') }, uSee: { value: new THREE.Vector4(0, 0, 0, 0) },
  };
  const core = { THREE, U, quality, low: quality === 'low', pools: [], time: 0, meshes: [], group: new THREE.Group(), rnd: Math.random };
  core.group.name = 'fx';
  const blank = new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); blank.needsUpdate = true; for (const n of ['uAtlas', 'uNoise', 'uBrush', 'uFlame', 'uInk', 'uCrack', 'uFrost', 'uMarks', 'uSword']) U[n].value = blank;

  // 재질: 곱해진 알파 한 가지 섞기로 더하기·덮기를 모두 한다(그리기 횟수 절약)
  core.mat = (vert, frag, o = {}) => new THREE.ShaderMaterial({
    uniforms: { ...U, ...(o.uniforms || {}) }, vertexShader: VERT + vert, fragmentShader: FRAG + frag,
    transparent: o.opaque ? false : true, depthWrite: !!o.opaque, depthTest: o.depthTest !== false, side: o.side ?? THREE.DoubleSide,
    ...(o.opaque ? {} : { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }),
    ...(o.see === false ? { defines: { NOSEE: 1 } } : o.gap ? { defines: { GAPMIN: o.gap.toFixed(2) } } : {}), ...(o.extra || {}),
  });

  // 오려낸 재질(불길): 깊이를 적어 병사와 앞뒤가 맞고, 여러 겹이어도 덧칠이 적다. 셰이더에서 cut(색, 알파) 로 끝낸다
  core.cutout = (vert, frag, o = {}) => core.mat(vert, `void cut(vec3 c,float a){ if(a<.5) discard; float g=heroGap(); if(g<.97&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>g) discard; /* 불길도 주인공 앞에서는 점점이 비친다 */ gl_FragColor=vec4(c,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
` + frag, { ...o, opaque: true });

  core.addMesh = (geo, mat, order) => { const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; m.renderOrder = order; m.matrixAutoUpdate = false; m.visible = false; core.group.add(m); core.meshes.push(m); return m; };

  // 땅 높이를 작은 텍스처로 구워 모든 효과가 비탈에도 붙게 한다
  core.setGround = (fn, b) => {
    if (!fn) { U.uGroundOn.value = 0; return; }
    const n = 128, x0 = b.x0 - 8, z0 = b.z0 - 8, w = b.x1 - b.x0 + 16, h = b.z1 - b.z0 + 16, d = new Uint16Array(n * n), H = THREE.DataUtils.toHalfFloat;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) d[j * n + i] = H(fn(x0 + (i + .5) / n * w, z0 + (j + .5) / n * h) || 0);
    const t = new THREE.DataTexture(d, n, n, THREE.RedFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
    U.uGroundTex.value?.dispose?.(); U.uGroundTex.value = t; U.uGroundBox.value.set(x0, z0, 1 / w, 1 / h); U.uGroundOn.value = 1; core.heightAt = fn;
  };
  core.heightAt = () => 0;
  return core;
}

// ── 인스턴스 풀: vec4 n 개를 한 버퍼에 섞어 담는다. 첫 vec4 의 w 는 언제나 태어난 시각 ──
export class Pool {
  constructor(core, { geo, mat, max, vecs, order = 10, name = '' }) {
    const T = core.THREE; this.core = core; this.max = max; this.stride = vecs * 4; this.n = 0; this.name = name;
    this.arr = new Float32Array(max * this.stride); this.t1 = new Float64Array(max); this.own = new Int32Array(max); this.fol = new Uint8Array(max);
    const g = new T.InstancedBufferGeometry(); g.index = geo.index; for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]);
    this.buf = new T.InstancedInterleavedBuffer(this.arr, this.stride, 1); this.buf.setUsage(T.DynamicDrawUsage);
    for (let i = 0; i < vecs; i++) g.setAttribute('a' + i, new T.InterleavedBufferAttribute(this.buf, 4, i * 4));
    g.instanceCount = 0; this.geo = g; this.mesh = core.addMesh(g, mat, order); this.mesh.name = 'fx:' + name; core.pools.push(this); this.dirty = false;
  }
  // 한 자리를 얻어 arr 안의 시작 위치를 준다. 가득 차면 가장 오래된 것을 밀어낸다
  alloc(tEnd, owner = 0) {
    if (this.n >= this.max) { this.arr.copyWithin(0, this.stride); this.t1.copyWithin(0, 1); this.own.copyWithin(0, 1); this.fol.copyWithin(0, 1); this.n--; }
    const i = this.n++; this.t1[i] = tEnd; this.own[i] = owner; this.fol[i] = this.core.fol ? 1 : 0; this.dirty = true; return i * this.stride;
  }
  sweep(t) {
    const { arr, t1, own, fol, stride: s } = this; let w = 0;
    for (let i = 0; i < this.n; i++) if (t1[i] > t) { if (w !== i) { arr.copyWithin(w * s, i * s, i * s + s); t1[w] = t1[i]; own[w] = own[i]; fol[w] = fol[i]; } w++; }
    if (w !== this.n) { this.n = w; this.dirty = true; }
    if (this.dirty) { this.buf.clearUpdateRanges(); if (w) { this.buf.addUpdateRange(0, w * s); this.buf.needsUpdate = true; } this.dirty = false; }
    this.geo.instanceCount = w; this.mesh.visible = w > 0;
  }
  kill(owner, t, all) { for (let i = 0; i < this.n; i++) if (this.own[i] === owner && (all || this.arr[i * this.stride + 3] > t)) this.t1[i] = -1; }   // 아직 시작하지 않은 것만 지운다
  // 시전자를 따라다니기로 한 것(core.fol 을 켜고 만든 것)을 함께 옮긴다
  move(owner, dx, dz) { for (let i = 0; i < this.n; i++) if (this.fol[i] && this.own[i] === owner) { const o = i * this.stride; this.arr[o] += dx; this.arr[o + 2] += dz; this.dirty = true; } }
  shift(dt) { for (let i = 0; i < this.n; i++) { this.arr[i * this.stride + 3] -= dt; this.t1[i] -= dt; } this.dirty = true; }
}
// 공용 도형
export function gridGeo(THREE, nu, nv) {      // u:0..1, v:0..1 판
  const g = new THREE.BufferGeometry(), p = [], ix = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) p.push(i / nu, j / nv, 0);
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; ix.push(a, b, d, a, d, c); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); return g;
}
export const TAU = Math.PI * 2;
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
