// 튀어 나가는 탄피와 총구 불꽃. 카메라 공간에서 계산한다(그리기 한 번씩).
export class Brass {
  constructor(THREE, { len = .063, r = .006, count = 12, color = 0xb8864a, gravity = 9.0 } = {}) {
    this.T = THREE; this.n = count; this.g = gravity; const p = [[0, .001], [0, r * .98], [.02, r], [.028, r * .86], [.045, r * .86], [.055, r * .98], [.80, r * .92], [.86, r * .74], [1, r * .72], [1, r * .64], [.9, r * .62]].map(([a, b]) => new THREE.Vector2(b, a * len));
    const g = new THREE.LatheGeometry(p, 14); g.translate(0, -len / 2, 0); g.rotateX(-Math.PI / 2);
    this.mesh = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ color, metalness: 1, roughness: .28, side: THREE.DoubleSide }), count); this.mesh.frustumCulled = false; this.mesh.castShadow = true; this.mesh.visible = false; this.list = []; this.i = 0; this._m = new THREE.Matrix4(); this._o = new THREE.Vector3(1, 1, 1); this._q = new THREE.Quaternion(); this._z = new THREE.Vector3(1e-6, 1e-6, 1e-6);
    for (let i = 0; i < count; i++) { this.list.push({ on: false, p: new THREE.Vector3(), v: new THREE.Vector3(), q: new THREE.Quaternion(), w: new THREE.Vector3(), t: 0 }); }
  }
  throw(pos, quat, vel, spin) { const c = this.list[this.i++ % this.n]; c.on = true; c.t = 0; c.p.copy(pos); c.q.copy(quat); c.v.copy(vel); c.w.copy(spin); this.mesh.visible = true; }
  step(dt) {
    let any = false; for (let i = 0; i < this.n; i++) {
      const c = this.list[i]; if (c.on) { c.t += dt; c.v.y -= this.g * dt; c.p.addScaledVector(c.v, dt); const a = c.w.length() * dt; if (a > 0) c.q.premultiply(this._q.setFromAxisAngle(c.w.clone().normalize(), a)); if (c.t > 1.1 || c.p.y < -1.2) c.on = false; any = any || c.on; }
      this._m.compose(c.p, c.q, c.on ? this._o : this._z); this.mesh.setMatrixAt(i, this._m);
    } this.mesh.instanceMatrix.needsUpdate = true; this.mesh.visible = any;
  }
}
let flashTex = null;
/** 불꽃 그림 두 장(앞에서 본 것, 옆에서 본 것)을 점마다 계산한다: 밝은 속, 갈라진 혀, 뿌연 가장자리 */
function flashTexture(THREE) {
  if (flashTex) return flashTex; let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, N = 128, tab = Array.from({ length: 1024 }, rnd);
  const vn = (x, y) => { const a = Math.floor(x), b = Math.floor(y), u = x - a, v = y - b, h = (i, j) => tab[((i * 57 + j * 131) % 1024 + 1024) % 1024], s = u * u * (3 - 2 * u), t = v * v * (3 - 2 * v); return (h(a, b) * (1 - s) + h(a + 1, b) * s) * (1 - t) + (h(a, b + 1) * (1 - s) + h(a + 1, b + 1) * s) * t; }, fb = (x, y) => vn(x, y) * .55 + vn(x * 2.1, y * 2.1) * .3 + vn(x * 4.3, y * 4.3) * .15;
  const make = f => { const c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d'), d = x.createImageData(N, N); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = Math.max(0, f((i + .5) / N * 2 - 1, (j + .5) / N * 2 - 1)), o = (j * N + i) * 4; d.data[o] = 255 * Math.min(1, k * 1.30); d.data[o + 1] = 255 * Math.min(1, k * .98); d.data[o + 2] = 255 * Math.min(1, k * k * .25 + k * .55); d.data[o + 3] = 255; } x.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
  const lobes = Array.from({ length: 6 }, (_, i) => [i / 6 * 6.283 + (rnd() - .5) * .7, .30 + rnd() * .34, .16 + rnd() * .16]);
  const edge = r => Math.max(0, 1 - r) ** .8;
  const star = make((x, y) => { const r = Math.hypot(x, y), a = Math.atan2(y, x), n = fb(x * 3.2 + 9, y * 3.2 + 4); let l = 0; for (const [t, L, w] of lobes) { let q = a - t; q -= Math.round(q / 6.283) * 6.283; l += Math.exp(-(q * q) / (w * w * (1 + .3 / (r + .1)))) * Math.exp(-r / L) * .85; } return ((Math.exp(-r * r * 26) * 1.15 + Math.exp(-r * 5.2) * .42) + l * (.35 + n * .95)) * edge(r); });
  const jet = make((x, y) => { const u = (1 - y) / 2, w = .05 + .42 * Math.sin(Math.min(1, u * 1.02) * 3.1416) ** .8 * (1 - u * .45), n = fb(x * 3 + 2, y * 4.5 + 7); return Math.exp(-(x * x) / (w * w) * 1.6) * (1.05 - u) * (.35 + n * 1.0) * Math.min(1, (1 - Math.abs(y)) * 9) * 1.25; });
  return flashTex = { star, jet };
}
export class Flash {
  constructor(THREE, { size = .30, long = .42, gain = 5 } = {}) {
    const X = flashTexture(THREE), add = o => new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, side: THREE.DoubleSide, toneMapped: true, ...o });
    this.mat = add({ map: X.star }); this.matJ = add({ map: X.jet }); this.group = new THREE.Group(); const a = new THREE.Mesh(new THREE.PlaneGeometry(size, size), this.mat), b = new THREE.Mesh(new THREE.PlaneGeometry(size * .62, long).rotateX(-Math.PI / 2).translate(0, 0, -long * .44), this.matJ), c = b.clone(); c.rotation.z = Math.PI / 2; this.star = a; this.group.add(a, b, c); this.group.visible = false; this.t = 9; this.gain = gain; this.s = 1;
  }
  fire(s = 1) { this.t = 0; this.s = s * (.85 + Math.random() * .3); this.star.rotation.z = Math.random() * 6.28; this.group.rotation.z = Math.random() * 6.28; this.group.visible = true; }
  step(dt) { if (this.t > .09) { this.group.visible = false; return; } this.t += dt; const u = this.t / .055, k = Math.max(0, 1 - u) ** 1.3; this.mat.color.setScalar(k * this.gain); this.matJ.color.setScalar(k * this.gain * .8); this.group.scale.setScalar(this.s * (.55 + .7 * Math.min(1, u * 1.6))); this.group.visible = k > .004; }
}
