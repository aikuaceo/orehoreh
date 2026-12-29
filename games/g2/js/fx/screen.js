// 화면 효과: 포탄이 가까이 터질 때 렌즈 가장자리에 튀는 흙 알갱이와 흐린 번짐, 총알이 스칠 때의 바람 줄기.
// 화면 전체를 덮지 않고 작은 조각만 한 번에 그린다(가운데 60%는 늘 비워 둔다). 안 쓸 때는 그리지 않는다.
const VS = /* glsl */`
attribute vec4 aA, aB; // 가운데(-1..1), 반지름(화면 너비의 몇 배), 각도 | 종류, 진하기, 길이 배수, 무늬
uniform vec2 uRes; varying vec2 vQ; varying vec4 vB;
void main(){ vec2 q = position.xy*vec2(aB.z, 1.); float c = cos(aA.w), s = sin(aA.w); q = vec2(q.x*c - q.y*s, q.x*s + q.y*c)*aA.z*2.; vQ = position.xy; vB = aB; gl_Position = vec4(aA.xy + q*vec2(1., uRes.x/uRes.y), 0., 1.); }`;
const FS = /* glsl */`
uniform vec3 uCol, uAir; uniform sampler2D uNoise; varying vec2 vQ; varying vec4 vB;
void main(){
  vec3 col; float a;
  if(vB.x < .5){ // 튄 알갱이: 둥글고 가장자리가 조금 더 짙다
    float w = texture2D(uNoise, vQ*.13 + vB.w).g - .5; float d = length(vQ) + w*.55; a = smoothstep(.98, .40, d)*vB.y; col = uCol*(.85 + .7*w)*a; }
  else if(vB.x < 1.5){ // 흐린 번짐
    float w = texture2D(uNoise, vQ*.16 + vB.w).g; float d = length(vQ); a = exp(-d*d*3.4)*smoothstep(1.,.7,d)*(.35 + .9*w)*vB.y; col = uCol*1.15*a; }
  else { // 스쳐 간 총알이 가른 바람
    float x = vQ.x, y = abs(vQ.y); a = exp(-y*y*9.)*(1.-y)*smoothstep(-1.,.55,x)*smoothstep(1.,.7,x)*vB.y; col = uAir*a; a *= .35; }
  gl_FragColor = vec4(col, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const MAX = 64;
export class ScreenFx {
  constructor({ THREE, noise, uniforms }) {
    const g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 2, 1, 3]);
    this.a = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); this.b = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); this.a.setUsage(THREE.DynamicDrawUsage); this.b.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aA', this.a); g.setAttribute('aB', this.b); g.instanceCount = 0;
    this.u = { uCol: { value: new THREE.Vector3(.1, .08, .06) }, uAir: { value: new THREE.Vector3(.5, .52, .55) }, uRes: uniforms.uRes, uNoise: noise };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: this.u, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 1000; this.mesh.visible = false; this.mesh.name = 'fx_screen'; this.items = [];
  }
  put(o) { if (this.items.length >= MAX) this.items.shift(); this.items.push(Object.assign({ t: 0, delay: 0, vx: 0, vy: 0, str: 1 }, o)); }
  // k 0..1 세기, c = 빛까지 곱한 흙빛, seed 0..1
  addDust(k, c, seed) {
    if (k < .05) return; let s = (seed * 2147483000 | 0) + 77; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; if (c) this.u.uCol.value.set(c[0], c[1], c[2]);
    const edge = m => { let x, y; do { x = r() * 2.1 - 1.05; y = r() * 2.1 - 1.05; } while (Math.abs(x) < m && Math.abs(y) < m); return [x, y]; };
    for (let i = 0, n = Math.round(14 + 28 * k); i < n; i++) { const [x, y] = edge(.60), big = r() ** 6; this.put({ kind: 0, x, y, s: .0052 + .011 * r() * r() + .030 * big, ang: r() * 6.28, str: 1 + r() * .7, a: (big > .3 ? .6 : .8 + .2 * r()) * Math.min(1, .55 + k), seed: r(), life: .75 + .6 * r(), delay: r() * .10 }); }
    for (let i = 0, n = Math.round(2 + 4 * k); i < n; i++) { const [x, y] = edge(.84); this.put({ kind: 1, x: x * 1.02, y: y * 1.02, s: .10 + .13 * r(), ang: Math.atan2(y * 2, x) + (r() - .5), str: 1.2 + r(), a: (.30 + .25 * r()) * k, seed: r(), life: .9 + .4 * r(), delay: r() * .06 }); }
  }
  // x,y 0..1 화면 자리, ang 화면에서의 진행 방향
  addNear(x, y, ang, k) { const c = Math.cos(ang), s = Math.sin(ang); for (let i = 0; i < 4; i++) { const o = (i - 1.5) * .035 + Math.sin(i * 7.7 + x * 40) * .012, sp = 7 + i * 1.3; this.put({ kind: 2, x: x * 2 - 1 - s * o - c * 1.1, y: y * 2 - 1 + c * o - s * 1.1, vx: c * sp, vy: s * sp, s: .0052 + .005 * (i % 3), str: 34 + 16 * (i % 2), ang, a: (i === 1 ? .60 : .28) * k, seed: 0, life: .15 + .03 * i }); } }
  update(dt) {
    const L = this.items, A = this.a.array, B = this.b.array; let n = 0;
    for (let i = L.length - 1; i >= 0; i--) { const e = L[i]; if ((e.delay -= dt) > 0) continue; e.t += dt; if (e.t >= e.life) { L.splice(i, 1); continue; } e.x += e.vx * dt; e.y += e.vy * dt; if (e.kind === 1) e.y -= dt * .02; const q = e.t / e.life, k = e.kind === 2 ? Math.sin(Math.min(q * 1.15, 1) * Math.PI) : Math.min(1, e.t / .03) * (1 - Math.max(0, (q - .25) / .75) ** 1.4), o = n++ * 4; A[o] = e.x; A[o + 1] = e.y; A[o + 2] = e.s; A[o + 3] = e.ang; B[o] = e.kind; B[o + 1] = e.a * k; B[o + 2] = e.str; B[o + 3] = e.seed; }
    this.g.instanceCount = n; this.mesh.visible = this.enabled !== false && n > 0; if (n) this.a.needsUpdate = this.b.needsUpdate = true;
  }
  clear() { this.items.length = 0; this.g.instanceCount = 0; this.mesh.visible = false; }
  dispose() { this.g.dispose(); this.mesh.material.dispose(); }
}
// 카메라 흔들림: 거리만큼 늦게(소리 속도) 도착해서 빠르게 잦아든다
export class Shake {
  constructor() { this.ev = []; this.x = 0; this.y = 0; this.r = 0; this.k = 1; }
  add(power, dist, ph) { const amp = power * .021 / (1 + (dist / 16) ** 1.6); if (amp < .00012) return; this.ev.push({ t: -dist / 340, amp, ph, tau: .16 + .10 * Math.min(power, 3) }); if (this.ev.length > 12) this.ev.shift(); }
  update(dt) { let x = 0, y = 0, r = 0; for (let i = this.ev.length - 1; i >= 0; i--) { const e = this.ev[i]; e.t += dt; if (e.t < 0) continue; const a = e.amp * Math.exp(-e.t / e.tau); if (a < 5e-5) { this.ev.splice(i, 1); continue; } const w = e.t * 6.283; x += a * (Math.sin(w * 13.1 + e.ph) * .7 + Math.sin(w * 23.7 + e.ph * 3) * .5) + a * .9 * Math.exp(-e.t * 22); y += a * (Math.sin(w * 11.3 + e.ph * 2) * .7 + Math.sin(w * 19.9 + e.ph) * .4); r += a * .6 * Math.sin(w * 9.1 + e.ph * 5); } this.x = x * this.k; this.y = y * this.k; this.r = r * this.k; }
  clear() { this.ev.length = 0; }
}
