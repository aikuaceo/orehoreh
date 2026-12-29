// 땅과 벽에 남는 자국: 그을음·포탄 구덩이(땅 모양을 따라 휘는 격자)와 탄흔(작은 판). 묶음 하나 = 그리기 한 번.
const VS = /* glsl */`
#include <common>
#include <fog_pars_vertex>
attribute vec4 aA; // 시트 칸(0..1 x4), 태어난 시각, 진하기
attribute vec3 aC; attribute vec3 aN;
varying vec2 vUv; varying vec4 vA; varying vec3 vC; varying vec3 vN;
void main(){ vUv = uv; vA = aA; vC = aC; vN = aN; vec3 transformed = position; vec4 worldPosition = vec4(position,1.); vec4 mvPosition = viewMatrix*worldPosition; gl_Position = projectionMatrix*mvPosition; gl_Position.z -= .00012*gl_Position.w;
  #include <fog_vertex>
}`;
const FS = /* glsl */`
#include <common>
#include <fog_pars_fragment>
uniform vec3 uSunCol, uSkyCol, uGndCol, uSunDir; varying vec2 vUv; varying vec4 vA; varying vec3 vC; varying vec3 vN;
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ return vn(p)*.5+vn(p*2.1)*.27+vn(p*4.3)*.15+vn(p*8.7)*.08; }
// 구덩이 높이: 가운데가 패이고 둘레가 솟는다. 던져진 흙이 빗살처럼 뻗는다
float ht(vec2 p, float sd){ float r = length(p), an = atan(p.y,p.x); float w = fb(p*3.+sd)*.5; float bowl = -smoothstep(.42,.05,r+w*.12); float rim = exp(-pow((r-.46-w*.12)*9.,2.))*.55; return bowl*.9 + rim + w*.35*smoothstep(1.,.3,r); }
void main(){
  vec2 p = vUv*2.-1.; float r = length(p), sd = vA.x*17.3, kind = vA.y; vec3 col; float a;
  vec3 T = normalize(cross(vN, vec3(0.,0.,1.)+vN.zxy*.01)), B = cross(vN, T); vec3 n = vN;
  if(kind < .5){ // 포탄 구덩이
    float e = .03, h = ht(p,sd); vec2 g = vec2(ht(p+vec2(e,0.),sd)-h, ht(p+vec2(0.,e),sd)-h)/e; n = normalize(vN - (T*g.x + B*g.y)*.75);
    // 가운데는 뒤집힌 흙, 바깥은 멀수록 성겨지는 부스러기와 옅은 빗살
    float an = atan(p.y,p.x), f1 = fb(p*4.+sd), body = smoothstep(.66,.40, r + (f1-.5)*.42); float str = vn(vec2(an*9.,r*1.7+sd))*.6 + vn(vec2(an*21.,r*3.+sd))*.4;
    float crumb = smoothstep(.50,.72, vn(p*19.+sd)*.55 + vn(p*43.+sd)*.30 + str*.42 - max(r-.45,0.)*.62); a = max(body*.84, crumb*smoothstep(1.,.62,r)*.80);
    float soot = smoothstep(.55,.0,r + (f1-.5)*.5); col = vC*(.62+.95*fb(p*12.+sd)); col = mix(col, vec3(.024,.021,.018), soot*.58);
  } else if(kind < 1.5){ // 그을음
    float an = atan(p.y,p.x); float ray = vn(vec2(an*5.+sd,sd)); a = smoothstep(.95, .1, r + fb(p*4.+sd)*.4 + (1.-ray)*.22); a = a*a*.86; col = vC;
  } else if(kind < 2.5){ // 탄흔: 패인 자리와 부서진 둘레
    float w = fb(p*5.+sd)*.35; float hole = smoothstep(.34,.12,r+w*.5), chip = smoothstep(.85,.42,r+w); a = chip*.85; col = mix(vC*1.25, vec3(.014), hole); n = normalize(vN + (T*p.x+B*p.y)*(chip-hole)*1.4);
  } else { // 젖은 자리·눈 파임
    a = smoothstep(.92,.25,r+fb(p*3.+sd)*.35)*.7; col = vC; }
  a *= vA.w; if(a < .01) discard;
  vec3 lit = col*(uSunCol*max(dot(n,uSunDir),0.) + mix(uGndCol,uSkyCol,n.y*.5+.5)); gl_FragColor = vec4(lit, a);
  #include <fog_fragment>
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const N = 7; // 땅 자국 격자 한 변의 점 수
export class Decals {
  constructor({ THREE, big = 26, small = 64, uniforms, fogUniforms }) {
    this.big = big; this.small = small; this.nb = 0; this.ns = 0; const V = big * N * N + small * 4; this.pos = new Float32Array(V * 3); this.uv = new Float32Array(V * 2); this.aA = new Float32Array(V * 4); this.aC = new Float32Array(V * 3); this.aN = new Float32Array(V * 3); const idx = [];
    for (let k = 0; k < big; k++) { const b = k * N * N; for (let j = 0; j < N - 1; j++) for (let i = 0; i < N - 1; i++) { const a = b + j * N + i; idx.push(a, a + N, a + 1, a + 1, a + N, a + N + 1); } }
    this.sb = big * N * N; for (let k = 0; k < small; k++) { const a = this.sb + k * 4; idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); }
    const g = new THREE.BufferGeometry(), at = (n, arr, s) => { const b = new THREE.BufferAttribute(arr, s); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); }; at('position', this.pos, 3); at('uv', this.uv, 2); at('aA', this.aA, 4); at('aC', this.aC, 3); at('aN', this.aN, 3); g.setIndex(idx); this.geo = g;
    this.mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: Object.assign(THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uniforms, fogUniforms || {}), fog: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 2; this.mesh.visible = false; this.mesh.name = 'fx_decals'; this.fades = [];
  }
  touch() { for (const k of ['position', 'uv', 'aA', 'aC', 'aN']) this.geo.attributes[k].needsUpdate = true; this.mesh.visible = true; }
  // 땅 자국. kind 0 구덩이, 1 그을음, 3 젖은 자리
  ground(x, z, r, kind, c, a, rot, seed, heightAt) {
    const k = this.nb++ % this.big, b = k * N * N, cs = Math.cos(rot), sn = Math.sin(rot);
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const u = i / (N - 1), v = j / (N - 1), px = (u * 2 - 1) * r, pz = (v * 2 - 1) * r, X = x + px * cs - pz * sn, Z = z + px * sn + pz * cs, q = b + j * N + i; const h = heightAt(X, Z), e = .35, nx = heightAt(X - e, Z) - heightAt(X + e, Z), nz = heightAt(X, Z - e) - heightAt(X, Z + e), l = Math.hypot(nx, 2 * e, nz); this.pos.set([X, h + .02, Z], q * 3); this.uv.set([u, v], q * 2); this.aA.set([seed, kind, 0, a], q * 4); this.aC.set(c, q * 3); this.aN.set([nx / l, 2 * e / l, nz / l], q * 3); }
    this.touch();
  }
  // 벽·물체 표면의 탄흔
  mark(p, n, r, c, a, seed) {
    const k = this.ns++ % this.small, b = this.sb + k * 4; let tx = n[2], ty = 0, tz = -n[0], l = Math.hypot(tx, tz); if (l < .1) { tx = 1; tz = 0; l = 1; } tx /= l; tz /= l; const bx = n[1] * tz - n[2] * ty, by = n[2] * tx - n[0] * tz, bz = n[0] * ty - n[1] * tx;
    for (let i = 0; i < 4; i++) { const u = i & 1, v = i >> 1, s = (u * 2 - 1) * r, t = (v * 2 - 1) * r; this.pos.set([p[0] + tx * s + bx * t + n[0] * .012, p[1] + ty * s + by * t + n[1] * .012, p[2] + tz * s + bz * t + n[2] * .012], (b + i) * 3); this.uv.set([u, v], (b + i) * 2); this.aA.set([seed, 2, 0, a], (b + i) * 4); this.aC.set(c, (b + i) * 3); this.aN.set(n, (b + i) * 3); }
    this.touch();
  }
  clear() { this.pos.fill(0); this.aA.fill(0); this.touch(); this.mesh.visible = false; }
  dispose() { this.geo.dispose(); this.mat.dispose(); }
}
