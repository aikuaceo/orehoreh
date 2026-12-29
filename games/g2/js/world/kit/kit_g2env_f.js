// g2env_f 가 덧붙인 도구: 겨울 나무판, 새 땅·하늘 그림 등록, 달과 별, 따뜻한 불빛과 땅에 번진 빛, 반딧불이, 철길, 논, 조명탄.
// 도구함(kit.js) 은 고치지 않고 바깥에서 쓴다. 다른 장소에서도 그대로 불러 쓸 수 있다.
import { Veg } from './trees.js';
import { loadTex, loadJSON } from './tex.js';
import { Geo } from './geo.js';
import { smoothPath, alongPath, pathLength } from './field.js';
import { clamp, lerp, smooth } from './noise.js';

// ---------- 그림 ----------
// 내 나무판 읽기: const W = await vegF(k, 'g2env_f_trees_w'); W.add('pine_wa', x, y, z, {s}); k.grow(W, {shadow:true})
export async function vegF(k, sheet) { const T = k.THREE; if (!(await loadJSON('veg/g2env_f.json'))[sheet]) { console.warn('[env] 그림판이 아직 없습니다:', sheet); const V = new Veg(T, sheet, null, null, {}, {}); V.add = () => V; V.build = () => null; return V } const [idx, tex, nrm] = await Promise.all([loadJSON('veg/g2env_f.json'), loadTex(T, `veg/${sheet}_a.webp`, { srgb: true, aniso: 4, flipY: false }), loadTex(T, `veg/${sheet}_n.jpg`, { aniso: 2, flipY: false })]); return new Veg(T, sheet, tex, nrm, idx[sheet], { msaa: !k.low }) }
// 새 땅 결을 기억 속 목록에만 등록한다(ground/index.json 파일은 그대로). mat = 총알 자국 재질
export async function addGround(k, name, info, mat = 'dirt') { (await loadJSON('ground/index.json'))[name] = info; if (!k._xm) { k._xm = {}; const old = k.matAt.bind(k); k.matAt = (x, z) => k._xm[k.groundLayers[k.field.layerAt(x, z)]] || old(x, z) } k._xm[name] = mat }
export async function addSky(name, info) { (await loadJSON('sky/index.json'))[name] = info }
export async function addSurf(name, info) { (await loadJSON('surf/index.json'))[name] = info }

// ---------- 빛 ----------
const NOI = `float hs(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }`;
const GLOWV = `attribute vec3 iPos; attribute vec4 iC; attribute vec4 iS; varying vec2 vU; varying vec4 vC; varying float vK; uniform float uT;
#include <common>
#include <fog_pars_vertex>
void main(){ vec3 F=normalize(cameraPosition-iPos); vec3 R=normalize(vec3(F.z,0.,-F.x)), Up=normalize(cross(F,R)); float fl=1.-iS.y*(.5+.5*sin(uT*(7.+3.*fract(iS.z*7.3))+iS.z*40.))*(.6+.4*sin(uT*17.+iS.z*13.)); vK=fl; vec3 transformed=iPos+F*iS.w+(R*position.x+Up*position.y)*iS.x*(1.+.10*(fl-1.)); vU=position.xy*2.; vC=iC; vec4 mvPosition=viewMatrix*vec4(transformed,1.); gl_Position=projectionMatrix*mvPosition;
#include <fog_vertex>
}`;
const GLOWF = `varying vec2 vU; varying vec4 vC; varying float vK; uniform float uK;
#include <common>
#include <fog_pars_fragment>
void main(){ float r=length(vU); if(r>1.) discard; float e=1.-r; float a=pow(e,2.6)*.55+pow(e,7.)*.9+smoothstep(.10*vC.a,.0,r-.012)*2.2*step(.001,vC.a); gl_FragColor=vec4(vC.rgb*a*vK*uK,1.);
#include <fog_fragment>
}`;
// 등불·창문·모닥불의 빛 번짐(카메라를 보는 둥근 빛). list=[{x,y,z,r:반지름 m,c:[r,g,b],core:0..1 가운데 심지,flick:0..1,push:앞으로 m}]
export function glows(k, list, { name = 'glow', gain = 1 } = {}) { if (k.peek) (k._glows ||= []).push(...list.map(g => ({ ...g, c: g.c.map(v => v * gain) })));
  const T = k.THREE, n = list.length; if (!n) return null; const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n;
  const P = new Float32Array(n * 3), C = new Float32Array(n * 4), S = new Float32Array(n * 4); list.forEach((q, i) => { P.set([q.x, q.y, q.z], i * 3); C.set([...(q.c || [1, .55, .2]), q.core ?? 1], i * 4); S.set([(q.r || 1) * 2, q.flick ?? .15, (i * .618) % 1, q.push ?? .15], i * 4) }); g.setAttribute('iPos', new T.InstancedBufferAttribute(P, 3)); g.setAttribute('iC', new T.InstancedBufferAttribute(C, 4)); g.setAttribute('iS', new T.InstancedBufferAttribute(S, 4)); g.boundingSphere = new T.Sphere(new T.Vector3(), 1e5);
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, fog: true, defines: { FOG_BLACK: 1 }, uniforms: T.UniformsUtils.merge([T.UniformsLib.fog, { uT: { value: 0 }, uK: { value: gain } }]), vertexShader: GLOWV, fragmentShader: GLOWF });
  const me = new T.Mesh(g, m); me.name = name; me.frustumCulled = false; me.renderOrder = 6; me.matrixAutoUpdate = false; me.userData = { U: m.uniforms }; k.group.add(me); k.ups.push(dt => { m.uniforms.uT.value += dt }); return me;
}
// 땅에 번진 빛: list=[{x,z,r,c:[r,g,b],flick}] 땅 높이를 따라가는 둥근 판(더하기 빛). 눈밭·젖은 땅에서 불빛이 살아난다.
export function pools(k, list, { name = 'pool', lift = .05, gain = 1, seg = 22, ring = 7 } = {}) {
  if (!list.length) return null; const T = k.THREE, P = [], U = [], C = [], I = []; for (const [i, q] of list.entries()) { const b = P.length / 3; const y0 = (x, z) => (q.y ?? k.field.meshHeightAt(x, z)) + lift; P.push(q.x, y0(q.x, q.z), q.z); U.push(0, i * .37); C.push(...q.c, q.flick ?? .2); for (let j = 1; j <= ring; j++) for (let s = 0; s < seg; s++) { const a = s / seg * 6.2832, r = q.r * j / ring, x = q.x + Math.cos(a) * r, z = q.z + Math.sin(a) * r; P.push(x, y0(x, z) + r * .004, z); U.push(j / ring, i * .37); C.push(...q.c, q.flick ?? .2) } for (let s = 0; s < seg; s++) { const n = (s + 1) % seg; I.push(b, b + 1 + n, b + 1 + s); for (let j = 1; j < ring; j++) { const a = b + 1 + (j - 1) * seg + s, c = b + 1 + (j - 1) * seg + n, d = a + seg, e = c + seg; I.push(a, c, d, c, e, d) } } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setAttribute('iC', new T.Float32BufferAttribute(C, 4)); g.setIndex(I);
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, fog: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4, defines: { FOG_BLACK: 1 }, uniforms: T.UniformsUtils.merge([T.UniformsLib.fog, { uT: { value: 0 }, uK: { value: gain } }]),
    vertexShader: `attribute vec4 iC; varying vec4 vC; varying vec2 vU; varying vec3 vW;\n#include <common>\n#include <fog_pars_vertex>\nvoid main(){ vC=iC; vU=uv; vec3 transformed=position; vW=position; vec4 mvPosition=viewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mvPosition;\n#include <fog_vertex>\n}`,
    fragmentShader: `varying vec4 vC; varying vec2 vU; varying vec3 vW; uniform float uT,uK;\n#include <common>\n#include <fog_pars_fragment>\n${NOI}\nvoid main(){ float e=1.-clamp(vU.x,0.,1.); float a=e*e*(.35+.65*e)+pow(e,6.)*.8; float s=vU.y*31.; float fl=1.-vC.a*(.5+.5*sin(uT*8.+s))*(.6+.4*sin(uT*15.3+s*1.7)); a*=.86+.14*hs(floor(vW.xz*9.)); gl_FragColor=vec4(vC.rgb*a*fl*uK,1.);\n#include <fog_fragment>\n}` });
  const me = new T.Mesh(g, m); me.name = name; me.renderOrder = 3; me.frustumCulled = false; me.matrixAutoUpdate = false; me.userData = { U: m.uniforms }; k.group.add(me); k.ups.push(dt => { m.uniforms.uT.value += dt }); return me;
}
// 실제로 둘레를 비추는 등불(그림자 없음). 한 장소에 셋까지만.
export function lamp(k, x, y, z, { color = [1, .56, .22], power = 6, dist = 9, decay = 1.8, flick = .12, group = null } = {}) { const T = k.THREE, L = new T.PointLight(new T.Color().setRGB(...color), power, dist, decay); L.position.set(x, y, z); L.castShadow = false; (group || k.group).add(L); let t = x * 7 + z; k.ups.push(dt => { t += dt; L.intensity = power * (1 - flick * (.5 + .5 * Math.sin(t * 9.1)) * (.6 + .4 * Math.sin(t * 17.7))) }); return L }

// ---------- 밤하늘 ----------
// 별: 지평선 가까이는 옅어지고 반짝인다. band = 은하수 [방위도, 기울기도, 세기]
export function stars(k, { n = 1500, gain = 1, size = 1, band = null, seed = 4, minEl = 2 } = {}) {
  const T = k.THREE, R = k.R.fork(seed * 77 + 5), P = [], C = [], S = []; const D = Math.PI / 180; const bn = band ? (() => { const a = band[0] * D, t = band[1] * D; return [Math.sin(a) * Math.sin(t), Math.cos(t), -Math.cos(a) * Math.sin(t)] })() : null; let tries = 0;
  while (P.length < n * 3 && tries++ < n * 30) { const u = R() * 6.2832, v = Math.asin(R()), y = Math.sin(v), c = Math.cos(v), x = Math.sin(u) * c, z = -Math.cos(u) * c; if (y < Math.sin(minEl * D)) continue; let keep = .42; if (bn) { const q = Math.abs(x * bn[0] + y * bn[1] + z * bn[2]); keep = .28 + band[2] * Math.exp(-q * q / .022) } if (R() > keep) continue; const m = Math.pow(R(), 5.5); P.push(x * 860, y * 860, z * 860); const w = R(); C.push(...(w < .2 ? [1, .82, .66] : w < .5 ? [1, .96, .90] : [.80, .90, 1]).map(q => q * (.16 + 1.5 * m))); S.push(.75 + 1.9 * m, R() * 6.28) }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('aC', new T.Float32BufferAttribute(C, 3)); g.setAttribute('aS', new T.Float32BufferAttribute(S, 2)); const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, fog: false, uniforms: { uT: { value: 0 }, uK: { value: gain }, uSz: { value: size }, uPx: { value: 1 } },
    vertexShader: `attribute vec3 aC; attribute vec2 aS; varying vec3 vC; uniform float uT,uSz,uPx; void main(){ vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; float el=normalize(position).y; float tw=.78+.22*sin(uT*(1.2+aS.y*.6)+aS.y*9.); vC=aC*tw*smoothstep(.02,.30,el); gl_PointSize=max(1.,aS.x*uSz*uPx); }`, fragmentShader: `varying vec3 vC; uniform float uK; void main(){ float r=length(gl_PointCoord-.5)*2.; float a=smoothstep(1.,.1,r); gl_FragColor=vec4(vC*a*uK,1.); }` });
  const me = new T.Points(g, m); me.name = 'stars'; me.frustumCulled = false; me.renderOrder = -9; me.matrixAutoUpdate = false; me.userData = { U: m.uniforms }; me.onBeforeRender = r => { const v = r.getRenderTarget(); m.uniforms.uPx.value = Math.max(1, (v ? v.height : 844) / 844) }; k.group.add(me); k.ups.push(dt => { m.uniforms.uT.value += dt }); return me;
}
// 달: az(도, 오른쪽 +), el(도), size(도, 실제는 0.5지만 조금 크게), phase 0..1(1 = 보름)
export function moon(k, { az = 10, el = 20, size = 1.5, phase = 1, color = [1, .97, .88], power = 3, halo = .5, haloSize = 11, tilt = .4 } = {}) { if (k.peek) k._moon = { az, el, size, color, power, halo, haloSize };
  const T = k.THREE, D = Math.PI / 180, d = [Math.sin(az * D) * Math.cos(el * D), Math.sin(el * D), -Math.cos(az * D) * Math.cos(el * D)], h = 860 * Math.tan(haloSize * D); const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, fog: false, uniforms: { uC: { value: new T.Vector3(...color).multiplyScalar(power) }, uR: { value: Math.tan(size * D / 2) / Math.tan(haloSize * D) }, uH: { value: halo }, uP: { value: phase }, uTi: { value: tilt } },
    vertexShader: `varying vec2 vU; void main(){ vU=position.xy; vec3 d=vec3(${d.map(v => v.toFixed(5)).join(',')}); vec3 R=normalize(cross(vec3(0.,1.,0.),-d)), U=cross(-d,R); vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(d*860.+(R*position.x+U*position.y)*${h.toFixed(2)},1.); gl_Position=p.xyww; }`,
    fragmentShader: `varying vec2 vU; uniform vec3 uC; uniform float uR,uH,uP,uTi; float hs(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); } float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y); }
    void main(){ float r=length(vU); vec2 q=vU/uR; float c=cos(uTi),s=sin(uTi); q=mat2(c,s,-s,c)*q; float R=length(q); float aa=fwidth(R); float disc=smoothstep(1.+aa,1.-aa,R); float z=sqrt(max(0.,1.-min(1.,R*R))); vec2 sp=q/(.35+.65*z+.001);
      float mar=smoothstep(.42,.68,vn(q*1.7+vec2(3.1,1.7))*.62+vn(q*4.3+7.)*.28+vn(q*9.)*.10); float cr=vn(q*13.+2.)*.10; vec3 mc=uC*(1.-.42*mar-cr)*(.80+.20*z); float th=sqrt(max(0.,1.-q.y*q.y)); float lit=smoothstep(-.06,.10,q.x-th*(1.-2.*uP)); mc*=mix(.015,1.,lit);
      float hl=uH*(pow(max(0.,1.-r),3.2)*.10+pow(max(0.,1.-r*1.9),3.)*.16+exp(-max(0.,R-1.)*1.6)*.30); gl_FragColor=vec4(mix(uC*hl,mc,disc),disc); }` });
  const g = new T.PlaneGeometry(2, 2); const me = new T.Mesh(g, m); me.name = 'moon'; me.frustumCulled = false; me.renderOrder = -8; me.matrixAutoUpdate = false; me.userData = { U: m.uniforms, dir: d }; k.group.add(me); return me;
}
// 반딧불이: 상자 안을 떠돌며 천천히 깜빡인다. boxes=[[x0,z0,x1,z1,높이]]
export function fireflies(k, boxes, { n = 46, color = [.62, 1, .22], size = .10, gain = 2.2, h0 = .25 } = {}) {
  const T = k.THREE, R = k.R.fork(91), P = [], S = []; for (let i = 0; i < n; i++) { const b = boxes[i % boxes.length], x = lerp(b[0], b[2], R()), z = lerp(b[1], b[3], R()); P.push(x, k.y(x, z) + h0 + R() * (b[4] || 1.6), z); S.push(R() * 6.28, .5 + R() * .8, .6 + R() * .8, R()) }
  const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n; g.setAttribute('iPos', new T.InstancedBufferAttribute(new Float32Array(P), 3)); g.setAttribute('iS', new T.InstancedBufferAttribute(new Float32Array(S), 4)); g.boundingSphere = new T.Sphere(new T.Vector3(), 1e5);
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, fog: true, defines: { FOG_BLACK: 1 }, uniforms: T.UniformsUtils.merge([T.UniformsLib.fog, { uT: { value: 0 }, uC: { value: new T.Vector3(...color) }, uSz: { value: size }, uK: { value: gain } }]),
    vertexShader: `attribute vec3 iPos; attribute vec4 iS; varying vec2 vU; varying float vK; uniform float uT,uSz;\n#include <common>\n#include <fog_pars_vertex>\nvoid main(){ float t=uT*iS.y*.45; vec3 c=iPos+vec3(sin(t+iS.x)*1.5+.5*sin(t*2.3+iS.x*3.),.45*sin(t*1.3+iS.x*2.),cos(t*.8+iS.x*1.7)*1.2); float b=sin(uT*iS.z*1.15+iS.x*5.); vK=smoothstep(.05,.85,b); vec3 F=cameraPosition-c; float d=length(F); F/=d; vec3 R=normalize(vec3(F.z,0.,-F.x)),U=cross(F,R); float s=max(uSz*(1.+.5*iS.w),d*.0034); vec3 transformed=c+(R*position.x+U*position.y)*s; vU=position.xy; vec4 mvPosition=viewMatrix*vec4(transformed,1.); gl_Position=projectionMatrix*mvPosition;\n#include <fog_vertex>\n}`,
    fragmentShader: `varying vec2 vU; varying float vK; uniform vec3 uC; uniform float uK;\n#include <common>\n#include <fog_pars_fragment>\nvoid main(){ float r=length(vU); if(r>1.||vK<.01) discard; float a=pow(1.-r,2.2)*.5+smoothstep(.30,.0,r); gl_FragColor=vec4(mix(uC,vec3(1.),smoothstep(.25,0.,r)*.5)*a*vK*uK,1.);\n#include <fog_fragment>\n}` });
  const me = new T.Mesh(g, m); me.name = 'fireflies'; me.frustumCulled = false; me.renderOrder = 7; me.matrixAutoUpdate = false; me.userData = { U: m.uniforms }; k.group.add(me); k.ups.push(dt => { m.uniforms.uT.value += dt }); return me;
}
// 조명탄이 뜨면 하늘과 안개가 함께 밝아진다(그림자 드리우는 빛은 기관이 돌린다). env.finish({flare: flareSky(k)}) 로 넘긴다.
// 조명탄은 하늘보다 땅을 밝힌다: 하늘은 조금, 땅은 따뜻한 빛으로 넉넉히.
export function flareSky(k, { sky = 1.40, hemi = 5.2, tint = [1, .93, .78] } = {}) { const U = k.skyM.userData.U, g0 = U.uSkyGain.value, h0 = k.light.hemi.intensity, c0 = k.light.hemi.color?.clone?.(), hz = U.uHazeC.value.clone(); return q => { const i = q ? q.intensity || 0 : 0, y = q?.pos ? (q.pos.y ?? q.pos[1] ?? 80) : 80, a = clamp(i > 3 ? i / 60 : i, 0, 1.2) * lerp(.35, 1, clamp((y - 8) / 50)); U.uSkyGain.value = g0 * (1 + (sky - 1) * a); U.uHazeC.value.copy(hz).multiplyScalar(1 + (sky - 1) * a); k.light.hemi.intensity = h0 * (1 + (hemi - 1) * a); if (c0) { const m = .6 * Math.min(1, a); k.light.hemi.color.setRGB(lerp(c0.r, tint[0], m), lerp(c0.g, tint[1], m), lerp(c0.b, tint[2], m)) } } }

// ---------- 논 ----------
// 논배미: paddyField(k, {x,z,w,d,yaw,nx,nz,y, dyke, onFloor(q,X,Z), onDyke(q,X,Z)}) → {pd(x,z) → [둑까지 거리, 가장자리까지 거리(밖이면 음수), 칸]}
export function paddyField(k, { x, z, w, d, yaw = 0, nx = 4, nz = 4, y = 0, step = .10, dyke = .36, dykeW = [.28, .80], floor = null, ridge = null, soft = 3 }) {
  const f = k.field, c = Math.cos(yaw), s = Math.sin(yaw), r = Math.hypot(w, d) / 2 + 2; const pd = (X, Z) => { const px = X - x, pz = Z - z, a = (px * c - pz * s) / w + .5, b = (px * s + pz * c) / d + .5, ed = Math.min(a * w, (1 - a) * w, b * d, (1 - b) * d); if (ed < 0) return [0, -1, 0, 0]; const u = a * nx + .12 * Math.sin(b * 8 + x), v = b * nz + .14 * Math.sin(a * 6.5 + z), fu = u - Math.floor(u), fv = v - Math.floor(v); return [Math.min(Math.min(fu, 1 - fu) * w / nx, Math.min(fv, 1 - fv) * d / nz), ed, Math.floor(u), Math.floor(v)] };
  f.rect(x - r, z - r, x + r, z + r, (q, X, Z) => { const [e, ed, i, j] = pd(X, Z); if (ed < 0 || f.rm[q] > .1) return; const dk = 1 - smooth(dykeW[0], dykeW[1], e), bl = smooth(0, soft, ed); f.H[q] = lerp(f.H[q], y - step * j - step * .5 * i + dk * dyke, bl); if (dk < .5) floor?.(q, X, Z, bl * (1 - dk), i, j); else ridge?.(q, X, Z, bl * dk) }); return { pd, x, z, w, d, yaw, c, s, r };
}
// ---------- 철길 ----------
// 둑 위 철길: path=[[x,z,y]…]. 둑 흙은 k.field.road 로 먼저 만들어 둔다. near = 침목까지 만드는 거리
export function railway(k, path, { gauge = 1.435, batch = 'world', tie = .62, near = 150, y = .02, layer = 'rust', tieLayer = 'plankdk', tieCol = [.70, .66, .62], col = [.62, .58, .56] } = {}) {
  const p = smoothPath(path, 3), L = pathLength(p), e = k.eye || [0, 0, 0], h = gauge / 2; const at = s => { const [X, Z, a] = alongPath(p, s); return [X, k.y(X, Z) + y, Z, a] };
  let g = new Geo(); g.set(layer, col); for (const sd of [-1, 1]) { let last = null; for (let s = 0; s <= L; s += Math.min(6, Math.max(2, L / 40))) { const [X, Y, Z, a] = at(s), rx = Math.cos(a), rz = -Math.sin(a), q = [X + rx * h * sd, Y + .20, Z + rz * h * sd, rx, rz]; if (last) for (const [w, t, dy] of [[.068, .05, 0], [.130, .02, -.11]]) { const A = last, B = q; const U = (P, i, j) => [P[0] + P[3] * i * w / 2, P[1] + dy + j * t, P[2] + P[4] * i * w / 2]; g.quad(U(A, 1, 1), U(B, 1, 1), U(B, -1, 1), U(A, -1, 1)); if (dy === 0) { g.quad(U(A, 1, -2.4), U(B, 1, -2.4), U(B, 1, 1), U(A, 1, 1)); g.quad(U(B, -1, -2.4), U(A, -1, -2.4), U(A, -1, 1), U(B, -1, 1)) } } last = q } } k.add(g, { batch });
  g = new Geo(); for (let s = .3; s < L; s += tie) { const [X, Y, Z, a] = at(s), d = Math.hypot(X - e[0], Z - e[2]); if (d > near) continue; const v = .8 + .4 * k.R(); g.set(tieLayer, tieCol.map(c => c * v)); g.at(X + (k.R() - .5) * .05, Y - .10, Z, a + Math.PI / 2 + (k.R() - .5) * .05); g.box(0, 0, 0, .20, .17, 2.35, { long: 'z', faces: d < 70 ? 'tewns' : 'tns' }) } g.id(); k.add(g, { batch }); return p;
}
// 전봇대 줄: 길을 따라 세우고 줄을 잇는다. miss = 부러진 번호 목록
export function poleLine(k, path, { side = 5, from = 6, to = 1e9, step = 32, miss = [], wires = ['w0', 'w1', 'w2', 'w3'], sag = .6, r = .011, snow = false } = {}) { const p = path[0].length ? smoothPath(path.map(q => [q[0], q[1]]), 3) : path, L = Math.min(to, pathLength(p)); let last = null, i = 0; for (let s = from; s < L; s += step, i++) { const [x, z, a] = alongPath(p, s), px = x + Math.cos(a) * side, pz = z - Math.sin(a) * side; if (miss.includes(i)) { k.place('pole_broken', px, pz, a); last = null; continue } const q = k.place('pole', px, pz, a, { roll: (k.R() - .5) * .06, pitch: (k.R() - .5) * .05 }); if (last) for (const w of wires) k.wire(last.pt(w), q.pt(w), sag + k.R() * .25, { r }); last = q } }
// 집터를 다지고 집을 놓는다. list=[[id,x,z,yaw,{y,…}]]
export function houses(k, list, { y = 0, soft = 4, layer = 1, pad = .4, kk = .8 } = {}) { const f = k.field, out = []; for (const [id, x, z, yaw, o = {}] of list) { const m = k.models[id]; if (!m) { console.warn('[env] 모형이 없습니다:', id); continue } const hx = (m.hi[0] - m.lo[0]) / 2 + pad, hz = (m.hi[2] - m.lo[2]) / 2 + pad, cx = (m.lo[0] + m.hi[0]) / 2, cz = (m.lo[2] + m.hi[2]) / 2, c = Math.cos(yaw), s = Math.sin(yaw), Y = o.y ?? (typeof y === 'function' ? y(x, z) : y); f.flat(x + cx * c + cz * s, z - cx * s + cz * c, hx, hz, yaw, { soft, y: Y, layer, k: kk }); out.push(k.place(id, x, z, yaw, { ...o, y: Y })) } return out }
// 가까운 점에서 길까지 거리
export const pathDist = (p, x, z) => { let d = 1e9; for (let i = 1; i < p.length; i++) { const a = p[i - 1], b = p[i], ux = b[0] - a[0], uz = b[1] - a[1], l = ux * ux + uz * uz || 1e-6, t = clamp(((x - a[0]) * ux + (z - a[1]) * uz) / l), dx = a[0] + ux * t - x, dz = a[1] + uz * t - z; d = Math.min(d, dx * dx + dz * dz) } return Math.sqrt(d) };

// 점 [[x, 값]…](x 는 커지는 차례)을 매끈하게 잇는 한 줄 함수. 강둑·바닷가 선을 그릴 때 쓴다. 되돌아가지 않는 단조 보간.
export function curve1(pts) {
  const n = pts.length, X = pts.map(p => p[0]), Y = pts.map(p => p[1]), d = [], m = []; for (let i = 0; i < n - 1; i++) d.push((Y[i + 1] - Y[i]) / (X[i + 1] - X[i])); m.push(d[0]); for (let i = 1; i < n - 1; i++) m.push(d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])); m.push(d[n - 2]);
  const fn = x => { if (x <= X[0]) return Y[0] + m[0] * (x - X[0]); if (x >= X[n - 1]) return Y[n - 1] + m[n - 1] * (x - X[n - 1]); let a = 0, b = n - 1; while (b - a > 1) { const c = (a + b) >> 1; X[c] <= x ? a = c : b = c } const h = X[b] - X[a], t = (x - X[a]) / h, t2 = t * t, t3 = t2 * t; return Y[a] * (2 * t3 - 3 * t2 + 1) + m[a] * h * (t3 - 2 * t2 + t) + Y[b] * (-2 * t3 + 3 * t2) + m[b] * h * (t3 - t2) };
  fn.slope = x => (fn(x + .5) - fn(x - .5)); return fn;
}
// 개발용: 변형에 tune 을 주면 LOOK 의 값 일부를 바꿔 본다. env.html 에서만 쓴다.
export function tuned(L, t) { if (!t) return L; const o = JSON.parse(JSON.stringify(L)), m = (a, b) => { for (const q in b) b[q] && typeof b[q] === 'object' && !Array.isArray(b[q]) && a[q] ? m(a[q], b[q]) : a[q] = b[q] }; m(o, t); return o }
// 묶음마다 다른 눈 양을 준다. 쇠붙이(탄피·철모)에는 눈이 앉지 않는다. k.flush() 뒤에 부른다.
//  nestSnow(k, .6) 진지에만 · snowOn(k, 'chutes', .1) 그 이름의 묶음에만
function snowMat(k, src, snow, color) { const m = src.clone(); m.name = 'surf_snow'; m.userData = src.userData; m.onBeforeCompile = s => { src.onBeforeCompile(s); s.uniforms.uSnow = { value: snow }; if (color) s.uniforms.uSnowC = { value: new k.THREE.Vector3(...color) }; s.fragmentShader = s.fragmentShader.replace('*smoothstep(.0,.25,sAO); a=mix', '*smoothstep(.0,.25,sAO)*(1.-step(.3,I.y))*(1.-step(vCol.b*3.2,vCol.r)); a=mix').replace('sM=I.y; sAO=vCol.a;', 'sM=I.y; sAO=vCol.a; { float bz=step(vCol.b*3.2,vCol.r); sM=mix(sM,.72,bz); sR=mix(sR,.33,bz); }') }; m.customProgramCacheKey = () => 'g2surf2nest'; return m }
// 코앞 진지에 흩어진 탄피를 밝은 놋쇠빛으로 바꾼다. k.packs() 뒤, 진지를 놓기 전에 부른다. 묶음 원본은 건드리지 않는다.
export function brassUp(k, col = [1.98, 1.30, .50]) { for (const [id, m] of Object.entries(k.models)) { if (!id.startsWith('nest_') || m.brass) continue; const st = m.names.indexOf('steel'), ti = m.names.indexOf('tin'); if (st < 0 && ti < 0) continue; let names = m.names, tn = ti; if (tn < 0) { names = [...names, 'tin']; tn = names.length - 1 } const L = m.layer.slice(), C = m.color.slice(); let n = 0; for (let i = 0; i < L.length; i++) { const a = C[i * 4], b = C[i * 4 + 2]; if ((L[i] === st && a > 235 && b < 115) || (L[i] === ti && a > b * 2.2 && a > 90)) { const v = .84 + .16 * Math.sin(i * .37); L[i] = tn; for (let d = 0; d < 3; d++) C[i * 4 + d] = Math.min(255, col[d] * v * 127.5); n++ } } if (n) k.models[id] = { ...m, names, layer: L, color: C, brass: true } } return k }
// 낮은 해·달을 마주 볼 때 마른 땅이 눈처럼 번쩍이는 것을 줄인다(웅덩이의 반짝임은 그대로). k.ground() 뒤에 부른다.
export function matteGround(k, q = .25) { if (k.peek || !k.groundM?.material?.onBeforeCompile) return k; const m = k.groundM.material, o = m.onBeforeCompile, v = q.toFixed(3); m.onBeforeCompile = s => { o(s); s.fragmentShader = s.fragmentShader.replace('reflectedLight.indirectDiffuse*=gAO;', `reflectedLight.indirectDiffuse*=gAO; reflectedLight.directSpecular*=mix(${v},1.,gPud); reflectedLight.indirectSpecular*=mix(${(.5 + .5 * q).toFixed(3)},1.,gPud);`) }; m.customProgramCacheKey = () => 'g2ground2m' + v; return k }
// 묶음 모형에서 일부 세모만 남긴 새 모형을 만든다: nestPart(k, 'nest_bags', 'nest_qf', (재질 이름, [r,g,b], [x,y,z]) => 남길까)
export function nestPart(k, id, as, keep) { const m = k.models[id], I = m.index, P = m.position, C = m.color, out = []; for (let i = 0; i < I.length; i += 3) { const a = I[i], q = (P[a * 3] + P[I[i + 1] * 3] + P[I[i + 2] * 3]) / 3, y = (P[a * 3 + 1] + P[I[i + 1] * 3 + 1] + P[I[i + 2] * 3 + 1]) / 3, z = (P[a * 3 + 2] + P[I[i + 1] * 3 + 2] + P[I[i + 2] * 3 + 2]) / 3; if (keep(m.names[m.layer[a]], [C[a * 4] / 127.5, C[a * 4 + 1] / 127.5, C[a * 4 + 2] / 127.5], [q, y, z])) out.push(a, I[i + 1], I[i + 2]) } k.models[as] = { ...m, id: as, index: new (I.constructor)(out) }; return as }
export function nestSnow(k, snow = .6, color = null) { if (k.peek) return k.resnow?.('nest', snow, color); const src = k.surfM; if (!src?.clone) return; let m = null; k.nest.traverse(o => { if (o.isMesh && o.material === src) o.material = m ||= snowMat(k, src, snow, color) }); return m }
export function snowOn(k, name, snow = .2, color = null) { if (k.peek) return k.resnow?.(name, snow, color); const src = k.surfM; if (!src?.clone) return; k.group.traverse(o => { if (o.isMesh && o.name === name && o.material === src) o.material = snowMat(k, src, snow, color) }) }

// ---------- 먼 연기 기둥 ---------- k.smoke 와 같은 목록을 받는다: [{x,y,z,w,h,dark,lean,glow}]. 몽글몽글 흩어지는 연기(가장자리가 매끈한 꽃병 모양이 되지 않는다).
const PLV = `attribute vec3 iPos; attribute vec4 iS; attribute vec3 iK; varying vec2 vU; varying vec4 vI; varying float vA,vNr;
#include <common>
#include <fog_pars_vertex>
void main(){ vec3 F=cameraPosition-iPos; F.y=0.; vNr=smoothstep(.16,.62,length(F)/iS.x); F=normalize(F+vec3(1e-4,0.,0.)); vec3 R=vec3(F.z,0.,-F.x); vec3 transformed=iPos+R*position.x*iS.x+vec3(0.,position.y*iS.y,0.); vU=position.xy; vI=vec4(iS.zw,iK.xy); vA=iS.y/iS.x; vec4 mvPosition=viewMatrix*vec4(transformed,1.); gl_Position=projectionMatrix*mvPosition;
#include <fog_vertex>
}`;
const PLF = `varying vec2 vU; varying vec4 vI; varying float vA,vNr; uniform float uT,uSx,uW; uniform vec3 uL,uS;
#include <common>
#include <fog_pars_fragment>
${NOI}
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hs(i),hs(i+vec2(1.,0.)),f.x),mix(hs(i+vec2(0.,1.)),hs(i+vec2(1.,1.)),f.x),f.y); }
float f3(vec2 p){ float a=.5,s=0.; for(int i=0;i<3;i++){ s+=a*vn(p); p=mat2(1.6,-1.2,1.2,1.6)*p; a*=.5; } return s; }
float f4(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*vn(p); p=mat2(1.6,-1.2,1.2,1.6)*p; a*=.5; } return s; }
float f5(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=mat2(1.6,-1.2,1.2,1.6)*p; a*=.5; } return s; }
void geo(vec2 u,out vec2 p,out float e){ float y=max(u.y,0.),t=uT*uW,sd=vI.z; float c=vI.y*pow(y,1.5)+(vn(vec2(y*2.2-t*.02,sd))-.5)*.22*y+(vn(vec2(y*6.-t*.05,sd+9.))-.5)*.06*sqrt(y); float w=.085+.225*pow(y,.70); vec2 q=vec2(u.x-c,y*vA); e=q.x/w; p=q*(7./(1.+1.1*y))-vec2(0.,t*.10); }
void main(){ if(vNr<.01) discard; vec2 p,p1,p2; float e,e1,e2,sd=vI.z,y=vU.y; geo(vU,p,e); if(abs(e)>2.1) discard; vec2 wr=vec2(f4(p*.8+sd),f4(p*.8+sd+vec2(17.3,5.1)))-.47; vec2 wo=wr*2.4+vec2(sd*2.1,sd); float n=f5(p*1.15+wo), b=1.-abs(2.*f3(p*2.3+wr.yx*2.+vec2(sd,0.))/.875-1.); float hi=smoothstep(.12,.80,y), nk=mix(3.,1.55,hi), bb=(b-.75)*1.1*mix(1.,.35,hi), co=.55*(1.-hi), D=1.02-e*e*.95+co*exp(-e*e*2.2)+(n-.48)*nk+bb;
 float top=1.-smoothstep(.34,.96,y+.20*(f3(vec2(vU.x*5.+sd,y*4.*vA))-.44)); float a=smoothstep(.02,mix(.85,1.30,hi),clamp(D,0.,1.2)*smoothstep(0.,.025,y))*top*(1.-smoothstep(.36,.5,abs(vU.x)))*(1.-.25*y); if(a<.004) discard;
 vec2 ld=vec2(uSx,.62/vA); geo(vU+ld*.020,p1,e1); geo(vU+ld*.060,p2,e2); float s1=1.02-e1*e1*.95+co*exp(-e1*e1*2.2)+(f4(p1*1.15+wo)-.465)*nk+bb, s2=1.02-e2*e2*.95+co*exp(-e2*e2*2.2)+(f4(p2*1.15+wo)-.465)*nk+bb; float li=clamp(.50+.42*(D-s1)+.34*(D-s2),.06,1.4);
 float dk=vI.x*(1.-.66*smoothstep(.08,.90,y)); vec3 c=mix(vec3(.42),vec3(.030,.029,.030),dk); vec3 col=c*(uL*(.40+1.05*li)+uS*pow(max(li-.60,0.),1.5)*1.1); col+=vec3(1.9,.62,.13)*vI.w*exp(-y*26.)*a*(.6+.4*sin(uT*9.+sd)); gl_FragColor=vec4(col,a*.96*vNr);
#include <fog_fragment>
 gl_FragColor.rgb=mix(gl_FragColor.rgb,col,.42*exp(-y*5.));
}`;
export function plumes(k, list, { light = [.55, .56, .57], sun = [1, .9, .75], sunX = .4, wind = null } = {}) {
  if (k.peek) return k.smoke(list, { light, sun, sunX }); const T = k.THREE, n = list.length, g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n; const P = new Float32Array(n * 3), S = new Float32Array(n * 4), K = new Float32Array(n * 3), e = k.eye || [0, 0, 0];
  [...list].sort((a, b) => Math.hypot(b.x - e[0], b.z - e[2]) - Math.hypot(a.x - e[0], a.z - e[2])).forEach((s, i) => { P.set([s.x, s.y, s.z], i * 3); S.set([s.w, s.h, s.dark ?? .8, s.lean ?? .17], i * 4); K.set([s.seed ?? i * 7.13 + 1, s.glow || 0, 0], i * 3) }); g.setAttribute('iPos', new T.InstancedBufferAttribute(P, 3)); g.setAttribute('iS', new T.InstancedBufferAttribute(S, 4)); g.setAttribute('iK', new T.InstancedBufferAttribute(K, 3)); g.boundingSphere = new T.Sphere(new T.Vector3(), 1e5);
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, fog: true, uniforms: T.UniformsUtils.merge([T.UniformsLib.fog, { uT: { value: 0 }, uL: { value: new T.Vector3(...light) }, uS: { value: new T.Vector3(...sun) }, uSx: { value: sunX }, uW: { value: wind ?? .6 + (k.wind?.speed || 2) * .2 } }]), vertexShader: PLV, fragmentShader: PLF });
  const me = new T.Mesh(g, m); me.name = 'smoke'; me.frustumCulled = false; me.renderOrder = 4; me.matrixAutoUpdate = false; me.userData = { update(dt) { m.uniforms.uT.value += dt }, U: m.uniforms }; k.group.add(me); k.ups.push(me.userData.update); return me;
}
