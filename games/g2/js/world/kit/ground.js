// 땅 재질: 네 겹을 높이로 섞고(진흙이 돌 틈부터 차오르게), 큰 얼룩으로 반복을 지우고, 젖은 곳과 웅덩이는 하늘을 비춘다.
import { loadArray, loadJSON, dataTex } from './tex.js';

const PARS = `
precision highp sampler2DArray;
uniform sampler2DArray tAlb, tNrm; uniform sampler2D cNrm, cWgt, cAux; uniform vec4 uAx, uAz, uTile, uRgh, uNk; uniform vec3 uAvg[4], uLt[4]; uniform float uN, uRain, uPud, uRut, uTime; uniform vec3 uMudC;
varying vec3 vWp;
vec3 gN; float gR, gAO, gPud;
vec2 cuv(vec2 p){ return (vec2((asinh((p.x-uAx.x)/uAx.y)-uAx.z)*uAx.w,(asinh((p.y-uAz.x)/uAz.y)-uAz.z)*uAz.w)*(uN-1.)+.5)/uN; }
`;
const MAIN = `
{ vec3 wx=dFdx(vWp), wy=dFdy(vWp); vec2 p=vWp.xz, cu=cuv(p); vec2 px=wx.xz, py=wy.xz; vec4 W=texture(cWgt,cu), N0=texture(cNrm,cu), X0=texture(cAux,cu);
  // 비탈(언덕, 참호 벽, 강둑, 벼랑)은 위에서 내려다본 결이 길게 늘어진다. 땅에 가장 가까운 기운 판(여덟 방향 × 45도·76도)을 골라 거기 대고 결을 입힌다. 판의 경계는 잔 얼룩으로 흩는다
  vec2 sn=N0.xy*2.-1.; float sl=length(sn), jt=fract(sin(dot(floor(p*17.),vec2(12.9898,78.233)))*43758.5453)-.5; vec3 eu=vec3(1.,0.,0.), ev=vec3(0.,0.,1.);
  if(sl>.47+jt*.08){ float az=floor(atan(sn.y,sn.x)*1.2732395+.5+jt*.3)*.7853982; vec2 a=vec2(cos(az),sin(az)), k=sl>.866+jt*.06?vec2(.242,.970):vec2(.7071); eu=vec3(a.y,0.,-a.x); ev=vec3(k.x*a.x,-k.y,k.x*a.y); }
  vec2 f=vec2(dot(vWp,eu),dot(vWp,ev)), fx=vec2(dot(wx,eu),dot(wx,ev)), fy=vec2(dot(wy,eu),dot(wy,ev));
  mat2 R=mat2(.788,-.616,.616,.788); vec2 q=R*p, qx=R*px, qy=R*py; vec3 A[4]; vec3 T[4]; float S[4]; float mx=0., MB=mix(.72,1.1,smoothstep(.012,.06,min(length(px),length(py))));   // 가까운 땅은 또렷하게, 먼 땅(한 점이 1cm 를 넘는 곳)은 자글거리지 않게
  for(int i=0;i<4;i++){ S[i]=0.; A[i]=vec3(0.); T[i]=vec3(.5,.5,0.); if(W[i]>.02){ float s=uTile[i], s2=s*.173; vec3 u=vec3(f*s,float(i)); T[i]=textureGrad(tNrm,u,fx*s*MB,fy*s*MB).xyz;
      vec3 a=textureGrad(tAlb,u,fx*s*MB,fy*s*MB).rgb, b=textureGrad(tAlb,vec3(q*s2+.31,float(i)),qx*s2,qy*s2).rgb; A[i]=a*uLt[i]*mix(vec3(1.),clamp(b/uAvg[i],.35,1.9),.62); S[i]=W[i]*(.30+T[i].z); mx=max(mx,S[i]); } }
  float ws=0., h=0., rg=0.; vec3 c=vec3(0.); vec2 nn=vec2(0.); for(int i=0;i<4;i++){ float w=max(S[i]-mx+.14,0.)*step(.0001,S[i]); ws+=w; c+=A[i]*w; nn+=(T[i].xy*2.-1.)*uNk[i]*w; h+=T[i].z*w; rg+=uRgh[i]*w; } c/=ws; nn/=ws; h/=ws; rg/=ws;
  vec3 N=vec3(N0.x*2.-1.,0.,N0.y*2.-1.); N.y=sqrt(max(.02,1.-dot(N.xz,N.xz))); float fp=max(length(px),length(py));
  float u=(X0.r-.5)*8., rm=X0.g*uRut, wet=N0.a, rut=0.; if(rm>.02){ float wob=.10*sin(p.x*.31+p.y*.23)+.06*sin(p.y*.9-p.x*.7); float a1=abs(abs(u+wob)-.80), a2=abs(abs(u-1.5+wob*2.)-.78); rut=max(exp(-a1*a1/.022),.6*exp(-a2*a2/.02))*rm*(.55+.6*h); wet=max(wet,rut*.9*step(.05,wet)); c*=1.-.30*rut; }
  float tn=(X0.b-.5)*2.; c*=1.+tn*.55; float bn=X0.a; c=mix(c,c*vec3(.30,.28,.27)+vec3(.006),bn*.85);
  float flatK=smoothstep(.965,.995,N.y); wet=clamp(wet+uRain*(.35+.4*(1.-h)),0.,1.); float fill=(wet*1.35-.42+uPud)*flatK; float pud=smoothstep(.0,.10,fill-h*.62-.05)*smoothstep(.30,.55,wet); 
  c*=mix(1.,.50,wet*(1.-pud*.2)); c=mix(c,uMudC,pud*.80); rg=mix(rg,rg*.42,wet); rg=mix(rg,.045,pud); 
  float nk=(1.-pud)*mix(1.,.8,wet); N=normalize(N+(eu*nn.x-ev*nn.y)*nk);
  if(rm>.02&&fp<.25){ vec3 dpx=dFdx(vWp),dpy=dFdy(vWp); float b=-rut*.10; float bx=dFdx(b),by=dFdy(b); vec3 r1=cross(dpy,N),r2=cross(N,dpx); float det=dot(dpx,r1); vec3 g=sign(det)*(bx*r1+by*r2); N=normalize(abs(det)*N-g); }
  gN=N; gR=clamp(rg,.04,1.); gAO=N0.b*mix(.72+.28*h,1.,pud); gPud=pud; diffuseColor.rgb*=c*mix(1.,N0.b,.35); }
`;
export async function groundMaterial(THREE, field, layers, { size = 1024, nsize = 512, aniso = 6, rain = 0, puddle = 0, ruts = 1, mudColor = [.030, .027, .022], tints = [] } = {}) {
  const idx = await loadJSON('ground/index.json'), L = layers.map(k => idx[k] || idx.mud);
  while (layers.length < 4) { layers = [...layers, layers[0]]; L.push(L[0]) }
  const [alb, nrm] = await Promise.all([loadArray(THREE, layers.map(k => `ground/${k}_a.webp`), size, { srgb: true, aniso }), loadArray(THREE, layers.map(k => `ground/${k}_n.jpg`), nsize, { aniso, fill: [128, 128, 128] })]);
  const C = field.control(), n = field.n, t = (d, f = THREE.RGBAFormat) => dataTex(THREE, d, n, n, { format: f }); const tw = t(C.weights), tn = t(C.normal), ta = t(C.aux), td = C.depth ? t(C.depth, THREE.RedFormat) : null; tn.anisotropy = 4;
  const v4 = f => new THREE.Vector4(f(L[0]), f(L[1]), f(L[2]), f(L[3])), U = {
    tAlb: { value: alb }, tNrm: { value: nrm }, cNrm: { value: tn }, cWgt: { value: tw }, cAux: { value: ta }, uAx: { value: new THREE.Vector4(...field.ax.uniform()) }, uAz: { value: new THREE.Vector4(...field.az.uniform()) },
    uTile: { value: v4(l => 1 / l.size) }, uRgh: { value: v4(l => l.rough) }, uNk: { value: v4(l => l.nk) }, uAvg: { value: L.map(l => new THREE.Vector3(...l.avg)) }, uLt: { value: [0, 1, 2, 3].map(i => new THREE.Vector3(...(tints[i] || [1, 1, 1]))) }, uN: { value: n }, uRain: { value: rain }, uPud: { value: puddle }, uRut: { value: ruts }, uTime: { value: 0 }, uMudC: { value: new THREE.Vector3(...mudColor) } };
  const m = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 }); m.name = 'ground';
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + PARS).replace('#include <map_fragment>', MAIN).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gR;').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize((viewMatrix*vec4(gN,0.)).xyz); vec3 nonPerturbedNormal=normal;').replace('#include <normal_fragment_maps>', '')
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=gAO; reflectedLight.indirectSpecular*=mix(gAO,1.,gPud); reflectedLight.directDiffuse*=mix(.6+.4*gAO,1.,.3); { vec3 ds=reflectedLight.directSpecular; float sm=max(ds.r,max(ds.g,ds.b)); if(sm>.25) reflectedLight.directSpecular*=(.25+(sm-.25)/(1.+(sm-.25)*2.5))/sm; }') };
  m.customProgramCacheKey = () => 'g2ground6'; m.userData = { U, depth: td, dispose() { for (const x of [alb, nrm, tw, tn, ta, td]) x?.dispose() } }; return m;
}
export function groundMesh(THREE, field, mat, tol) {
  const g = field.mesh(tol), geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(g.position, 3)); geo.setIndex(new THREE.BufferAttribute(g.index, 1));
  const N = new Int8Array(g.position.length); for (let i = 0; i < N.length; i += 3) { const n = field.normalAt(g.position[i], g.position[i + 2], .6); N[i] = n[0] * 127; N[i + 1] = n[1] * 127; N[i + 2] = n[2] * 127 } geo.setAttribute('normal', new THREE.BufferAttribute(N, 3, true)); // 그림자 치우침 계산용
  field.E = g.err; geo.computeBoundingSphere(); const m = new THREE.Mesh(geo, mat); m.name = 'ground'; m.receiveShadow = true; m.castShadow = true; m.matrixAutoUpdate = false; m.frustumCulled = false; return m;
}
