// 나무·풀: 블렌더에서 구운 그림판(veg/*.webp)을 카메라를 향해 세운다. 카메라가 거의 제자리라 가까이서도 입체로 보인다.
// const F = await k.veg('trees_a'); F.add('pine_a', x, y, z, {s, tint, flip}); … F.build()
import { loadTex, loadJSON } from './tex.js';
const VP = `attribute vec3 iPos; attribute vec4 iUv; attribute vec4 iSz; attribute vec4 iTint; varying vec2 vTu; varying vec4 vTi; varying vec3 vBr, vBf; uniform float uTime; uniform vec3 uWind; uniform vec3 uFace; uniform float uShK;`;
const VBODY = `vec3 toC=cameraPosition-iPos; 
#ifdef SHADOWPASS
 toC=uFace;
#endif
 vec3 F=normalize(vec3(toC.x,0.,toC.z)+vec3(0.,0.,1e-4)); vec3 R=vec3(F.z,0.,-F.x); vec2 q=position.xy; vec3 wp=iPos+R*(q.x*iSz.x*iSz.z)+vec3(0.,q.y*iSz.y,0.);
 float ph=uTime*uWind.z+iPos.x*.35+iPos.z*.27; float sw=(sin(ph)+.45*sin(ph*2.3+1.7))*iSz.w*pow(q.y,1.6); wp.xz+=uWind.xy*sw; vTu=iUv.xy+vec2(q.x+.5,1.-q.y)*iUv.zw; vTi=iTint; vBr=R*sign(iSz.z); vBf=F;`;
export class Veg {
  constructor(THREE, sheet, tex, nrm, idx, o) { this.T = THREE; this.sheet = sheet; this.tex = tex; this.nrm = nrm; this.idx = idx; this.o = o; this.L = [] }
  // s=크기 배율, tint=[r,g,b] 색 곱, sway=바람에 흔들리는 폭(m), flip=좌우 뒤집기, w=가로 배율
  add(id, x, y, z, { s = 1, w = 1, tint = null, sway = null, flip = false, ao = 1 } = {}) { const m = this.idx[id]; if (!m) { console.warn('[env] 그림이 없습니다:', id); return this } this.L.push([x, y - m.h * s * .012, z, m.uv, m.w * s * w, m.h * s, flip ? -1 : 1, sway ?? m.h * s * .010, tint || [1, 1, 1], ao]); return this }
  build({ order = true, wind = [1, 0, 1.3], shadow = true, eye = [0, 0, 0], alpha = .42, fade = 0, rough = .85, up = 0, shk = 1.03, receive = true, name = '', near = { value: 0 }, trans = .38 } = {}) {
    const T = this.T, n = this.L.length; if (!n) return null; if (order) { const d = a => (a[0] - eye[0]) ** 2 + (a[2] - eye[2]) ** 2; this.L.sort((a, b) => d(a) - d(b)) } // 가까운 것부터 그려 뒤를 가린다
    const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n;
    const P = new Float32Array(n * 3), U = new Float32Array(n * 4), S = new Float32Array(n * 4), C = new Uint8Array(n * 4); this.L.forEach((a, i) => { P.set([a[0], a[1], a[2]], i * 3); U.set(a[3], i * 4); S.set([a[4], a[5], a[6], a[7]], i * 4); C.set([a[8][0], a[8][1], a[8][2], a[9]].map((v, k) => Math.max(0, Math.min(255, v * (k < 3 ? 127.5 : 255)))), i * 4) });
    g.setAttribute('iPos', new T.InstancedBufferAttribute(P, 3)); g.setAttribute('iUv', new T.InstancedBufferAttribute(U, 4)); g.setAttribute('iSz', new T.InstancedBufferAttribute(S, 4)); g.setAttribute('iTint', new T.InstancedBufferAttribute(C, 4, true)); g.boundingSphere = new T.Sphere(new T.Vector3(), 1e5);
    const W = this.U = { tCol: { value: this.tex }, tNor: { value: this.nrm }, uTime: { value: 0 }, uWind: { value: new T.Vector3(wind[0], wind[1], wind[2]) }, uFace: { value: new T.Vector3(0, 0, 1) }, uFade: { value: fade }, uNear: near, uUp: { value: up }, uTrans: { value: trans }, uShK: { value: shk } };
    const m = new T.MeshStandardMaterial({ roughness: rough, metalness: 0, side: T.DoubleSide, alphaTest: alpha }); m.name = 'veg'; m.alphaToCoverage = !!this.o.msaa;
    const patch = (s, sh) => { Object.assign(s.uniforms, W); s.vertexShader = (sh ? '#define SHADOWPASS\n' : '') + s.vertexShader.replace('#include <common>', '#include <common>\n' + VP).replace('#include <begin_vertex>', VBODY + '\n vec3 transformed=wp;').replace('#include <project_vertex>', 'vec4 mvPosition=viewMatrix*vec4(transformed,1.); gl_Position=projectionMatrix*mvPosition;').replace('#include <worldpos_vertex>', '#if defined(USE_ENVMAP)||defined(DISTANCE)||defined(USE_SHADOWMAP)||defined(USE_TRANSMISSION)||NUM_SPOT_LIGHT_COORDS>0\n vec4 worldPosition=vec4(iPos+vec3(0.,iSz.y*uShK,0.),1.);\n#endif') };
    m.onBeforeCompile = s => { patch(s, false); s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', T.ShaderChunk.lights_physical_pars_fragment.replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );', 'float dNL=dot(geometryNormal,directLight.direction); float dotNL=max(saturate(dNL),uTrans*saturate(.42-dNL*.58));').replace(/reflectedLight\.directSpecular \+= [^;]*;/g, '')).replace('#include <common>', '#include <common>\nuniform sampler2D tCol,tNor; uniform float uFade,uUp,uNear,uTrans; varying vec2 vTu; varying vec4 vTi; varying vec3 vBr,vBf; float vAo;').replace('#include <map_fragment>', `if(uNear>.002){ float nd=length(vViewPosition); if(nd<10.&&fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))<uNear*(1.-smoothstep(7.,10.,nd))) discard; } vec4 tc=texture2D(tCol,vTu); vec2 tdx=dFdx(vTu)*2048., tdy=dFdy(vTu)*2048.; float lod=max(0.,.5*log2(max(dot(tdx,tdx),dot(tdy,tdy)))); diffuseColor.rgb*=tc.rgb*vTi.rgb*2.; diffuseColor.a=tc.a*(1.+lod*.28); vAo=vTi.a;`)
      .replace('#include <alphatest_fragment>', this.o.msaa ? 'diffuseColor.a=clamp((diffuseColor.a-alphaTest)/max(fwidth(diffuseColor.a),.0001)+.5,0.,1.); if(diffuseColor.a<.01) discard;' : 'if(diffuseColor.a<alphaTest) discard;')
      .replace('#include <normal_fragment_begin>', 'vec3 tn=texture2D(tNor,vTu).xyz*2.-1.; vec3 wn=normalize(vBr*tn.x+vec3(0.,1.,0.)*(tn.y+uUp)+vBf*max(tn.z,.05)); vec3 normal=normalize((viewMatrix*vec4(wn,0.)).xyz); vec3 nonPerturbedNormal=normal;').replace('#include <normal_fragment_maps>', '').replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=vAo; reflectedLight.indirectSpecular*=vAo*.35; reflectedLight.directSpecular*=.35;') };
    m.customProgramCacheKey = () => 'g2veg4' + (this.o.msaa ? 'c' : ''); m.userData = { U: W, dispose() { } };
    const me = new T.Mesh(g, m); me.name = 'veg_' + this.sheet + name; me.frustumCulled = false; me.matrixAutoUpdate = false; me.receiveShadow = receive; me.castShadow = shadow;
    if (shadow) { const d = new T.MeshDepthMaterial({ depthPacking: T.BasicDepthPacking, alphaTest: .35, side: T.DoubleSide }); d.onBeforeCompile = s => { patch(s, true); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tCol; varying vec2 vTu;').replace('#include <map_fragment>', 'diffuseColor.a=texture2D(tCol,vTu).a;') }; d.customProgramCacheKey = () => 'g2vegd1'; me.customDepthMaterial = d }
    this.mesh = me; this.count = n; return me;
  }
  update(dt) { if (this.U) this.U.uTime.value += dt }
}
export async function loadVeg(THREE, sheet, o = {}) { const [idx, tex, nrm] = await Promise.all([loadJSON('veg/index.json'), loadTex(THREE, `veg/${sheet}_a.webp`, { srgb: true, aniso: 4, flipY: false }), loadTex(THREE, `veg/${sheet}_n.jpg`, { aniso: 2, flipY: false })]); return new Veg(THREE, sheet, tex, nrm, idx[sheet], o) }
// 이 임무에서 적이 설 자리와 지날 길로 가는 눈길(참매의 눈 → 머리와 가슴)을 덮는 나무와 덤불을 뺀다. 표시는 떴는데 잎에 가려 안 보이는 적이 없게.
//   k.see = [{path:'길 이름', from:0~1, to:0~1, side:옆으로 벌린 폭, back:길의 처음보다 뒤로(m)} | {spot:'mg:0'} | [x, z, 높이?]]   임무가 넘긴다(mission.js sightList)
export function clearView(k, F) {
  const e = k.eye || [0, 0, 0], N = 720, TAU = Math.PI * 2, bin = a => ((Math.floor((a + Math.PI) / TAU * N) % N) + N) % N;
  const key = Object.keys(k.paths || {}).length + Object.keys(k.anchors || {}).length * 100 + Object.values(k.spots || {}).reduce((a, l) => a + l.length, 0) * 1e4;   // 나무를 심는 사이에 길과 자리가 더 생기면 다시 잰다
  if (k._linesKey !== key) {
    k._linesKey = key; const B = k._lines = Array.from({ length: N }, () => []); let n = 0;
    const add = (x, z, y, wide) => { const dx = x - e[0], dz = z - e[2], L = Math.hypot(dx, dz); if (L < 14) return; const i = bin(Math.atan2(dx, -dz)); for (const h of [.95, 1.5]) { const q = [dx / L, dz / L, L, (y + h - e[1]) / L, wide]; for (let j = -3; j <= 3; j++) B[(i + j + N) % N].push(q) } n++ };
    // 혼자 선 적은 가려져 있으면 몇 걸음 옮겨 선다(mission.js opened 와 같은 자리들): 옮겨 설 자리의 눈길도 비운다
    const roam = (x, z, y) => { for (const r of [1.6, 3.2, 4.2, 5.4]) for (let j = 0; j < 12; j++) { const a = j * .5236 + r, X = x + Math.cos(a) * r, Z = z + Math.sin(a) * r, Y = k.y(X, Z); if (Math.abs(Y - y) < 2.4) add(X, Z, Y, .6) } };
    for (const q of k.see) {
      if (Array.isArray(q)) { const y = q[2] ?? k.y(q[0], q[1]); add(q[0], q[1], y, q[3] ?? .5); if (q[4]) roam(q[0], q[1], y); continue }
      if (q.spot) { const [t, id] = String(q.spot).split(':'); for (const c of k.spots[t] || []) if (id === undefined || String(c.id) === id) add(c.pos[0], c.pos[2], c.pos[1], .4); continue }
      if (q.anchor) { const a = k.anchors?.[q.anchor]; if (a) { const y = a[1] ?? k.y(a[0], a[2]); add(a[0], a[2], y, q.side ?? .8); if (q.roam) roam(a[0], a[2], y) } continue }
      // pts = 임무 자료가 스스로 정한 길, 없으면 장소의 길
      const P = q.pts || k.paths?.[q.path]; if (!P || P.length < 2) continue; let len = 0; for (let i = 1; i < P.length; i++) len += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
      const a = (q.from ?? 0) * len, b = (q.to ?? 1) * len; if (q.back && !(a > q.back)) { const A = P[0], C = P[Math.min(P.length - 1, 3)], d = Math.hypot(C[0] - A[0], C[1] - A[1]) || 1; for (let m = 2.5; m <= q.back + 2; m += 2.5) { const x = A[0] - (C[0] - A[0]) / d * m, z = A[1] - (C[1] - A[1]) / d * m; add(x, z, k.y(x, z), q.side ?? 1) } }
      let s = 0, next = a; for (let i = 1; i < P.length; i++) { const A = P[i - 1], C = P[i], d = Math.hypot(C[0] - A[0], C[1] - A[1]) || 1e-6; while (next <= s + d && next <= b) { const t = (next - s) / d, x = A[0] + (C[0] - A[0]) * t, z = A[1] + (C[1] - A[1]) * t; add(x, z, A[2] != null && C[2] != null ? A[2] + (C[2] - A[2]) * t : k.y(x, z), q.side ?? 1); next += 2.5 } s += d }
    }
    if (k.stat.sight !== undefined && n > k.stat.sight) k.stat.sightLate = (k.stat.sightLate || 0) + n - k.stat.sight; k.stat.sight = n;
  }
  const B = k._lines, n0 = F.L.length;
  F.L = F.L.filter(c => {
    const w = c[4], h = c[5]; if (h < .6) return true; const dx = c[0] - e[0], dz = c[2] - e[2], d = Math.hypot(dx, dz); if (d < 5) return true;
    const big = h > 2.4, cy = big ? .62 : .42, hy = big ? .38 : .48, a = Math.atan2(dx, -dz), r = Math.atan2(w * .5, d), i0 = Math.floor((a - r + Math.PI) / TAU * N), i1 = Math.min(i0 + N, Math.floor((a + r + Math.PI) / TAU * N));
    for (let i = i0; i <= i1; i++) for (const [ux, uz, L, m, wide] of B[((i % N) + N) % N]) { if (d > L - .3) continue; const u = Math.max(0, Math.abs(dx * uz - dz * ux) - wide * d / L) / (w * .5), v = (e[1] + m * d - c[1]) / h; if (v > 0 && v < 1 && (u / .82) ** 2 + ((v - cy) / hy) ** 2 < 1) return false }
    return true;
  });
  if (F.L.length < n0) k.stat.cleared = (k.stat.cleared || 0) + n0 - F.L.length; return F;
}
