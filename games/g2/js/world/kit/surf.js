// 건물·소품 묶음(batch): 움직이지 않는 것은 모두 한 덩어리로 합쳐 한두 번에 그린다. 겉면은 배열 텍스처의 재질 번호로 고른다.
import { loadArray, loadJSON } from './tex.js';
// 전화기에서는 결(법선·거칠기) 배열을 작게: 27MB → 11MB. 색 배열은 그대로
const PHONE = typeof matchMedia === 'function' && !!matchMedia('(pointer:coarse)').matches;

const VPARS = `attribute vec4 aCol; attribute float aLay; varying vec4 vCol; varying vec3 vWp; varying float vLay; varying vec2 vSuv; varying vec3 vWn;`;
const FPARS = `precision highp sampler2DArray; uniform sampler2DArray sAlb, sNrm; uniform vec4 uL[32]; uniform float uWet, uSnow, uGrime; uniform vec3 uSnowC; uniform float uNear; varying vec4 vCol; varying vec3 vWp; varying float vLay; varying vec2 vSuv; varying vec3 vWn; vec3 sN; float sR, sM, sAO;
float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float vn3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }`;
const FMAIN = `{ if(uNear>.002){ float nd=length(vViewPosition); if(nd<4.&&fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))<uNear*(1.-smoothstep(2.6,4.,nd))) discard; } float L=floor(vLay+.5); vec4 I=uL[int(L)]; vec3 u=vec3(vSuv*I.x,L); vec3 a=texture(sAlb,u).rgb, t=texture(sNrm,u).xyz; vec3 N=normalize(vWn)*(gl_FrontFacing?1.:-1.);
  vec3 dp1=dFdx(vWp),dp2=dFdy(vWp); vec2 d1=dFdx(vSuv),d2=dFdy(vSuv); vec3 p2=cross(dp2,N),p1=cross(N,dp1); vec3 Tg=p2*d1.x+p1*d2.x, Bt=p2*d1.y+p1*d2.y; float iv=inversesqrt(max(max(dot(Tg,Tg),dot(Bt,Bt)),1e-20)); vec2 n=(t.xy*2.-1.)*I.z; vec3 M=normalize(N+(Tg*n.x-Bt*n.y)*iv);
  float g=vn3(vWp*.55)*.6+vn3(vWp*2.3)*.4; a*=vCol.rgb*2.*mix(1.,.62+.62*g,uGrime); sR=t.z; sM=I.y; sAO=vCol.a;
  float up=N.y; float wt=uWet*(.35+.65*smoothstep(-.2,.8,up)); a*=1.-.42*wt; sR=mix(sR,sR*.45,wt);
  if(uSnow>.001){ float s=smoothstep(.45,.80,M.y*.5+N.y*.5+(g-.5)*.55+(uSnow-.5)*.7)*smoothstep(.0,.25,sAO); a=mix(a,uSnowC,s); sR=mix(sR,.75,s); sM*=1.-s; M=normalize(mix(M,N,s*.7)); }
  sN=M; diffuseColor.rgb*=a*mix(1.,sAO,.30); }`;

export async function surfMaterial(THREE, layers, { size = 512, aniso = 4, wet = 0, snow = 0, snowColor = [.58, .63, .70], grime = .8, side, near = { value: 0 } } = {}) {
  const idx = await loadJSON('surf/index.json'), [alb, nrm] = await Promise.all([loadArray(THREE, layers.map(k => `surf/${k}_a.webp`), size, { srgb: true, aniso }), loadArray(THREE, layers.map(k => `surf/${k}_n.jpg`), PHONE ? Math.min(size, 320) : size, { aniso: Math.min(aniso, 4), fill: [128, 128, 200] })]);
  const uL = Array.from({ length: 32 }, (_, i) => { const l = idx[layers[i]] || {}; return new THREE.Vector4(1 / (l.size || 1.5), l.metal || 0, l.nk ?? 1, 0) });
  const U = { sAlb: { value: alb }, sNrm: { value: nrm }, uL: { value: uL }, uWet: { value: wet }, uSnow: { value: snow }, uSnowC: { value: new THREE.Vector3(...snowColor) }, uGrime: { value: grime }, uNear: near };
  const m = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, side: side ?? THREE.FrontSide }); m.name = 'surf';
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VPARS).replace('#include <begin_vertex>', `#include <begin_vertex>
 vCol=aCol; vLay=aLay; vSuv=uv; mat4 mM=modelMatrix;
 #ifdef USE_INSTANCING
  mM=modelMatrix*instanceMatrix;
 #endif
 vWp=(mM*vec4(transformed,1.)).xyz; vWn=normalize(mat3(mM)*objectNormal);`);
    // 마지막 괄호: 젖은 바위가 조명탄이나 낮은 해를 받아 하얗게 타지 않게, 반짝임의 센 끝만 눌러 준다(.25 아래는 그대로, 아무리 세도 .65)
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FPARS).replace('#include <map_fragment>', FMAIN).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(sR,.05,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=sM;').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize((viewMatrix*vec4(sN,0.)).xyz); vec3 nonPerturbedNormal=normal;').replace('#include <normal_fragment_maps>', '')
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=sAO; reflectedLight.indirectSpecular*=sAO; reflectedLight.directDiffuse*=.55+.45*sAO; { vec3 ds=reflectedLight.directSpecular; float sm=max(ds.r,max(ds.g,ds.b)); if(sm>.25) reflectedLight.directSpecular*=(.25+(sm-.25)/(1.+(sm-.25)*2.5))/sm; }') };
  m.customProgramCacheKey = () => 'g2surf3'; m.userData = { U, layers, dispose() { alb.dispose(); nrm.dispose() } }; return m;
}
// 조각을 모아 하나의 BufferGeometry 로
export class Batch {
  constructor(layers) { this.parts = []; this.layers = layers || []; this.nv = 0; this.ni = 0 }
  lay(k) { let i = this.layers.indexOf(k); if (i < 0) { i = this.layers.length; this.layers.push(k) } return i }
  // g: Geo.done() 또는 모델 묶음의 조각 {position,normal,uv,color,layer(이름 배열 또는 번호+names),index,count}
  add(g, m = null, { tint = null, remap = null, ao = 1 } = {}) { this.parts.push({ g, m, tint, remap, ao }); this.nv += g.count; this.ni += g.index.length; return this }
  // eye 를 주면 그 자리에서 결코 보이지 않는 뒷벽과, 멀어서 점보다 작은 조각을 버린다(탄환 카메라가 옆에서 봐도 괜찮게 옆면·지붕은 남긴다)
  build(THREE, { eye = null, keep = 28, thin = .00009 } = {}) {
    const P = new Float32Array(this.nv * 3), N = new Int8Array(this.nv * 4), T = new Float32Array(this.nv * 2), C = new Uint8Array(this.nv * 4), L = new Uint8Array(this.nv), I = new Uint32Array(this.ni); let o = 0, q = 0;
    for (const { g, m, tint, remap, ao } of this.parts) { const e = m?.elements || m, n = g.count, p = g.position, r = g.normal, ns = g.normalScale || 1, cs = g.colorScale || 1, as = g.aoScale || 1, nst = g.normal.length / n, cst = g.color.length / n; let flip = false; if (e) { const det = e[0] * (e[5] * e[10] - e[6] * e[9]) - e[4] * (e[1] * e[10] - e[2] * e[9]) + e[8] * (e[1] * e[6] - e[2] * e[5]); flip = det < 0 }
      for (let k = 0; k < n; k++) { const x = p[k * 3], y = p[k * 3 + 1], z = p[k * 3 + 2], a = r[k * nst] * ns, b = r[k * nst + 1] * ns, c = r[k * nst + 2] * ns, w = o + k; let X = x, Y = y, Z = z, A = a, B = b, D = c; if (e) { X = e[0] * x + e[4] * y + e[8] * z + e[12]; Y = e[1] * x + e[5] * y + e[9] * z + e[13]; Z = e[2] * x + e[6] * y + e[10] * z + e[14]; A = e[0] * a + e[4] * b + e[8] * c; B = e[1] * a + e[5] * b + e[9] * c; D = e[2] * a + e[6] * b + e[10] * c }
        const l = Math.hypot(A, B, D) || 1; P[w * 3] = X; P[w * 3 + 1] = Y; P[w * 3 + 2] = Z; N[w * 4] = A / l * 127; N[w * 4 + 1] = B / l * 127; N[w * 4 + 2] = D / l * 127; T[w * 2] = g.uv[k * 2]; T[w * 2 + 1] = g.uv[k * 2 + 1];
        for (let d = 0; d < 3; d++) C[w * 4 + d] = Math.max(0, Math.min(255, g.color[k * cst + d] * cs * (tint ? tint[d] : 1) * 127.5)); C[w * 4 + 3] = Math.max(0, Math.min(255, g.color[k * cst + 3] * as * ao * 255)); let ln = g.names ? g.names[g.layer[k]] : g.layer[k]; if (remap && remap[ln]) ln = remap[ln]; L[w] = this.lay(ln) }
      for (let k = 0; k < g.index.length; k += 3) { I[q++] = g.index[k] + o; I[q++] = g.index[k + (flip ? 2 : 1)] + o; I[q++] = g.index[k + (flip ? 1 : 2)] + o } o += n }
    if (eye) { // 버리기
      let w = 0; const [ex, ey, ez] = eye; for (let k = 0; k < q; k += 3) { const a = I[k] * 3, b = I[k + 1] * 3, c = I[k + 2] * 3, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, A2 = Math.hypot(nx, ny, nz); if (A2 < 1e-9) continue; const dx = P[a] - ex, dy = P[a + 1] - ey, dz = P[a + 2] - ez, d = Math.hypot(dx, dy, dz);
        if (d > keep) { const f = (nx * dx + ny * dy + nz * dz) / (A2 * d); if (f > .74 && ny / A2 < .3) continue; const L = Math.max(Math.hypot(ux, uy, uz), Math.hypot(vx, vy, vz), Math.hypot(ux - vx, uy - vy, uz - vz)); if (A2 / L < d * thin) continue } else if (keep < 0 && (nx * dx + ny * dy + nz * dz) > 0) continue; I[w++] = I[k]; I[w++] = I[k + 1]; I[w++] = I[k + 2] }
      q = w; const map = new Int32Array(o).fill(-1); let m = 0; for (let k = 0; k < q; k++) { const v = I[k]; if (map[v] < 0) map[v] = 1 } for (let v = 0; v < o; v++) if (map[v] > 0) { if (m !== v) { P.copyWithin(m * 3, v * 3, v * 3 + 3); N.copyWithin(m * 4, v * 4, v * 4 + 4); T.copyWithin(m * 2, v * 2, v * 2 + 2); C.copyWithin(m * 4, v * 4, v * 4 + 4); L[m] = L[v] } map[v] = m++ } for (let k = 0; k < q; k++) I[k] = map[I[k]]; o = m }
    const J = o <= 65535 ? new Uint16Array(I.subarray(0, q)) : I.slice(0, q), cut = (a, k) => a.length === o * k ? a : a.slice(0, o * k);
    const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(cut(P, 3), 3)); G.setAttribute('normal', new THREE.BufferAttribute(cut(N, 4), 4, true)); G.setAttribute('uv', new THREE.BufferAttribute(cut(T, 2), 2)); G.setAttribute('aCol', new THREE.BufferAttribute(cut(C, 4), 4, true)); G.setAttribute('aLay', new THREE.BufferAttribute(cut(L, 1), 1)); G.setIndex(new THREE.BufferAttribute(J, 1)); G.computeBoundingSphere(); return G;
  }
}
