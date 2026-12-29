// 입자 묶음: 자리(slot)를 미리 만들어 두고 돌려쓴다. 매 프레임 움직임을 계산하고 멀리 있는 것부터 줄 세워 한 번에 그린다.
import { PARTICLE_VS, PARTICLE_FS } from './shaders.js';
import { lensData } from '../core/gfx.js';
export const BILL = 0, STAND = 1, STREAK = 2, FLAT = 3;       // 판의 종류: 카메라 보기, 땅에 섬, 진행 방향으로 늘임, 바닥에 누움
const NF = 32; const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const DEF = { sheet: null, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, drag: 0, grav: 0, windK: 0, delay: 0, life: 1, age: 0, s0: 1, s1: 1, sp: .5, asp: 1, rot: 0, rotV: 0, r: 1, g: 1, b: 1, a: 1, fi: .05, fo: .4, er0: 0, er1: 0, ep: 1, em: 0, emTau: 0, type: 0, bias: 0, soft: 0, gy: 0, mode: 0, fps: 12, rate: 1, f0: 0, mir: 1, seed: 0, ax: 0, ay: 1, az: 0, kind: -1, bend: 0, stretch: 0, floor: 0, own: null, on: false, size: 1, px: 0, glow: 1, tr: null, ord: 0, key: 0, fr: 0, ns: 1.35, lean: 0, len: 0, ox: 0, oz: 0, u: .5, w: .5, sz: .5 }; // 모든 자리의 모양(속성 차례)을 같게 두어야 빠르다

export class Particles {
  constructor({ THREE, max, atlas, uniforms, defines, fogUniforms }) {
    this.THREE = THREE; this.max = max; this.atlas = atlas; this.pool = Array.from({ length: max }, () => Object.assign({}, DEF)); this.live = []; this.drawn = 0; this.wind = [0, 0]; this.area = 0;
    const g = new THREE.InstancedBufferGeometry(), seg = 6, pos = [], idx = [];
    for (let i = 0; i <= seg; i++) { const y = i / seg * 2 - 1; pos.push(-1, y, 0, 1, y, 0); if (i < seg) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 2, k + 1, k + 3); } }
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.instanceCount = 0;
    this.buf = new THREE.InstancedInterleavedBuffer(new Float32Array(max * NF), NF, 1); this.buf.setUsage(THREE.DynamicDrawUsage);
    ['aPos', 'aShape', 'aColor', 'aUV', 'aFrame', 'aLook', 'aGlow', 'aAxis'].forEach((n, i) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(this.buf, 4, i * 4)));
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6); this.geo = g;
    this.mat = new THREE.ShaderMaterial({ vertexShader: PARTICLE_VS, fragmentShader: PARTICLE_FS, uniforms: Object.assign(THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uniforms, fogUniforms || {}, { uAim: { value: lensData } }), defines, fog: true, side: THREE.DoubleSide, forceSinglePass: true, transparent: true, depthWrite: false, depthTest: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 20; this.mesh.name = 'fx_particles';
  }
  // 새 입자. o 의 값만 바꾸고 나머지는 기본값. 자리가 없으면 가장 덜 중요한(가장 오래 산) 입자를 바꾼다.
  add(o) {
    let p; if (this.live.length < this.max) { p = this.pool.pop(); } else { let w = -1, bi = 0; for (let i = 0; i < this.live.length; i++) { const q = this.live[i], v = q.age / q.life - (q.own ? 2 : 0) - q.ord; if (v > w) { w = v; bi = i; } } p = this.live[bi]; this.live[bi] = this.live[this.live.length - 1]; this.live.pop(); }
    if (!p) return null; Object.assign(p, DEF, o); if (typeof p.sheet === 'string') p.sheet = this.atlas.need(p.sheet); if (!p.sheet || p.sheet.pack.y < 0) { this.pool.push(p); p.on = false; return null; }
    p.on = true; this.live.push(p); return p;
  }
  kill(p) { p.life = 0; p.delay = 0; }
  update(dt, cam, wind, glow, heightAt) {
    const L = this.live, A = this.atlas; let n = 0; const wx = wind.x, wz = wind.z;
    for (let i = L.length - 1; i >= 0; i--) {
      const p = L[i]; if (p.delay > 0) { p.delay -= dt; if (p.delay > 0) { p.key = -1; continue; } p.age = -p.delay - dt; if (p.age < 0) p.age = 0; }
      p.age += dt; if (p.age >= p.life) { L[i] = L[L.length - 1]; L.pop(); p.on = false; p.own = null; p.tr = null; this.pool.push(p); continue; }
      if (p.sheet.pack.y < 0) { p.life = 0; p.key = -1; continue; }
      if (p.drag) { const k = Math.exp(-p.drag * dt); p.vx = wx * p.windK + (p.vx - wx * p.windK) * k; p.vz = wz * p.windK + (p.vz - wz * p.windK) * k; p.vy *= k; }
      else if (p.windK) { p.vx += (wx - p.vx) * p.windK * dt; p.vz += (wz - p.vz) * p.windK * dt; }
      if (p.grav) p.vy -= p.grav * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.rot += p.rotV * dt;
      if (p.floor) { const h = heightAt(p.x, p.z) + p.size * .3; if (p.y < h) { if (p.floor === 2) { p.life = Math.min(p.life, p.age); } else { p.y = h; p.vy *= -.28; p.vx *= .55; p.vz *= .55; } } }
      p.sheet.pack.used = A.clock; const dx = p.x - cam.x, dy = p.y - cam.y, dz = p.z - cam.z; p.key = dx * cam.dx + dy * cam.dy + dz * cam.dz - p.ord; if (p.key + 40 < 0) p.key = -1;
    }
    for (const p of L) if (p.delay <= 0 && p.key > -1) this.order[n++] = p; this.order.length = n; this.order.sort((a, b) => b.key - a.key);
    const f = this.buf.array; let area = 0;
    for (let i = 0; i < n; i++) {
      const p = this.order[i], s = p.sheet, o = i * NF, t = p.age / p.life; const g = p.s0 + (p.s1 - p.s0) * (p.sp === 1 ? t : Math.pow(t, p.sp)); p.size = g;
      let a = p.a * (p.fi > 0 ? clamp(t / p.fi, 0, 1) : 1) * (p.fo > 0 ? clamp((1 - t) / p.fo, 0, 1) : 1); let asp = p.asp * s.aspect;
      let fr; if (p.mode === 0) fr = t * (s.n - 1); else if (p.mode === 1) fr = A.frameAt(s, p.age * p.rate + p.f0); else if (p.mode === 2) { fr = (p.f0 + p.age * p.fps) % s.n; } else fr = p.f0;
      let i0 = Math.floor(fr), b = fr - i0, i1 = p.mode === 2 ? (i0 + 1) % s.n : Math.min(i0 + 1, s.n - 1); if (p.mode === 3) { i1 = i0; b = 0; }
      let x = p.x, y = p.y, z = p.z, ax = p.ax, ay = p.ay, az = p.az; if (p.lean) { const q = p.lean * p.age * (1 - Math.exp(-p.age * .7)); ax += wx * q; az += wz * q; }
      if (p.type === STAND) y += g * asp - 2 * g * asp * s.base;                                            // 그림 속 땅 선을 실제 땅에 맞춘다
      else if (p.type === STREAK && p.len) asp = Math.max(1, p.len / g);
      else if (p.type === STREAK && p.stretch) { const v = Math.hypot(p.vx, p.vy, p.vz); ax = p.vx; ay = p.vy; az = p.vz; asp = Math.max(1, v * p.stretch / g); }
      f[o] = x; f[o + 1] = y; f[o + 2] = z; f[o + 3] = g; f[o + 4] = asp; f[o + 5] = p.rot; f[o + 6] = p.type; f[o + 7] = p.bias * (p.type === STAND || p.type === BILL ? g / Math.max(p.s1, .01) : 1);
      f[o + 8] = p.r; f[o + 9] = p.g; f[o + 10] = p.b; f[o + 11] = a; const kd = p.kind >= 0 ? p.kind : s.kind; if (kd > 3.5) f[o + 12] = f[o + 13] = 0; else { f[o + 12] = s.i0 + i0; f[o + 13] = s.i0 + i1; } f[o + 14] = b; f[o + 15] = s.proc || p.mode === 3 ? 0 : s.mv;
      f[o + 16] = p.fr; f[o + 17] = p.ns; f[o + 18] = 0; f[o + 19] = 0; f[o + 20] = p.em * (p.emTau ? Math.min(3, Math.exp(-p.age / p.emTau)) : 1); f[o + 21] = p.er0 + (p.er1 - p.er0) * (p.ep === 1 ? t : Math.pow(t, p.ep)); f[o + 22] = kd; f[o + 23] = (1 + p.seed) * p.mir;
      f[o + 24] = f[o + 25] = f[o + 26] = 0; if (p.glow && s.kind < 2) glow(x, y, z, f, o + 24, p.glow); f[o + 27] = p.soft; f[o + 28] = ax; f[o + 29] = ay; f[o + 30] = az; f[o + 31] = p.gy;
      const d = Math.max(p.key + p.ord, 1); let bx = 1; if (kd < 3.5) { const T = A.tab, q = (s.i0 + i0) * 8, r = (s.i0 + i1) * 8; bx = (Math.max(T[q + 2], T[r + 2]) - Math.min(T[q], T[r])) * (Math.max(T[q + 3], T[r + 3]) - Math.min(T[q + 1], T[r + 1])); } area += 4 * g * g * asp * bx / (d * d);
    }
    this.area = area; this.geo.instanceCount = n; this.mesh.visible = n > 0; this.drawn = n; if (n) { this.buf.clearUpdateRanges(); this.buf.addUpdateRange(0, n * NF); this.buf.needsUpdate = true; }
  }
  order = [];
  clear() { for (const p of this.live) { p.on = false; p.own = null; p.tr = null; this.pool.push(p); } this.live.length = 0; this.drawn = 0; this.area = 0; this.geo.instanceCount = 0; this.mesh.visible = false; }
  dispose() { this.geo.dispose(); this.mat.dispose(); }
}
