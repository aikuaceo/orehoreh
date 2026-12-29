// 예광탄·불똥 줄기처럼 "선"으로 보이는 빛. 두 점(머리, 꼬리)을 잇고 멀리서도 최소 굵기를 지킨다. 그리기 한 번.
import { BEAM_VS, BEAM_FS } from './shaders.js';
export class Beams {
  constructor({ THREE, max = 64, uniforms, fogUniforms }) {
    this.max = max; this.items = []; this.shutter = 1; const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, -1, 0, 0, 1, 0, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 2, 1, 3, 2, 3, 4, 4, 3, 5]); g.instanceCount = 0;
    this.buf = new THREE.InstancedInterleavedBuffer(new Float32Array(max * 12), 12, 1); this.buf.setUsage(THREE.DynamicDrawUsage);
    ['aHead', 'aTail', 'aTint'].forEach((n, i) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(this.buf, 4, i * 4)));
    this.geo = g; this.mat = new THREE.ShaderMaterial({ vertexShader: BEAM_VS, fragmentShader: BEAM_FS, uniforms: Object.assign(THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uniforms, fogUniforms || {}), fog: true, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 22; this.mesh.visible = false; this.mesh.name = 'fx_beams';
  }
  // o:{x,y,z,vx,vy,vz,len(초: 노출 시간),w,px,c:[r,g,b],a,life,grav,drag}
  add(o) { if (this.items.length >= this.max) this.items.shift(); const b = Object.assign({ t: 0, grav: 9.8, drag: 0, len: .02, w: .03, px: 1.1, a: 1, life: 1, sx: o.x, sy: o.y, sz: o.z, on: true, hold: false }, o); this.items.push(b); return b; }
  update(dt) {
    const f = this.buf.array; let n = 0;
    for (let i = this.items.length - 1; i >= 0; i--) {
      const b = this.items[i]; b.t += dt; if (b.t > b.life || !b.on) { this.items.splice(i, 1); b.on = false; continue; }
      if (!b.hold) { if (b.drag) { const k = Math.exp(-b.drag * dt); b.vx *= k; b.vy *= k; b.vz *= k; } b.vy -= b.grav * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; }
      if (b.onStep) b.onStep(b, dt);
    }
    const K = this.shutter;   // 느린 화면에서는 노출 시간도 짧다: 예광탄이 긴 빛 막대로 보이지 않게
    for (const b of this.items) { const o = n * 12, L = Math.min(b.len * K, b.t + .004); f[o] = b.x; f[o + 1] = b.y; f[o + 2] = b.z; f[o + 3] = b.w * (.3 + .7 * K); f[o + 4] = b.x - b.vx * L; f[o + 5] = b.y - b.vy * L; f[o + 6] = b.z - b.vz * L; f[o + 7] = b.px; const fade = Math.min(1, (b.life - b.t) / Math.max(b.life * .25, .01)) * b.a; f[o + 8] = b.c[0]; f[o + 9] = b.c[1]; f[o + 10] = b.c[2]; f[o + 11] = fade; n++; }
    this.geo.instanceCount = n; this.mesh.visible = n > 0; if (n) this.buf.needsUpdate = true;
  }
  clear() { this.items.length = 0; }
  dispose() { this.geo.dispose(); this.mat.dispose(); }
}
