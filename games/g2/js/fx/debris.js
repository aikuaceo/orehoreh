// 눈에 보이기만 하는 작은 파편(흙덩이·돌·나뭇조각·쇳조각·눈덩이). 인스턴스 한 묶음 = 그리기 한 번.
// 큰 파편(드럼통, 문짝, 바퀴)은 물리 쪽이 맡는다.
export class Debris {
  constructor({ THREE, max = 150, shadow = false }) {
    this.THREE = THREE; this.max = max; this.items = []; this.n = 0;
    // 울퉁불퉁한 조각 하나: 정이십면체를 눌러 만든다
    const g = new THREE.IcosahedronGeometry(1, 0), p = g.attributes.position, v = new THREE.Vector3(), seen = new Map();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const k = v.toArray().map(n => n.toFixed(2)).join(); if (!seen.has(k)) seen.set(k, .62 + ((seen.size * 7919) % 97) / 97 * .62); v.multiplyScalar(seen.get(k)); p.setXYZ(i, v.x, v.y, v.z); }
    g.computeVertexNormals();
    this.mat = new THREE.MeshStandardMaterial({ roughness: .95, metalness: 0 }); this.mesh = new THREE.InstancedMesh(g, this.mat, max);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(max * 3), 3); this.mesh.instanceColor.setUsage(THREE.DynamicDrawUsage);
    this.mesh.count = 0; this.mesh.frustumCulled = false; this.mesh.castShadow = shadow; this.mesh.visible = false; this.mesh.name = 'fx_debris';
    this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.dq = new THREE.Quaternion(); this.ax = new THREE.Vector3(); this.pv = new THREE.Vector3(); this.sv = new THREE.Vector3();
    this.free = Array.from({ length: max }, () => ({ q: new THREE.Quaternion() }));
  }
  // o:{x,y,z,vx,vy,vz,sx,sy,sz,spin,c:[r,g,b],life,trail:fn|null,sink}
  add(o) {
    let d = this.free.pop(); if (!d) { let bi = 0, w = -1; for (let i = 0; i < this.items.length; i++) { const v = this.items[i].t / this.items[i].life; if (v > w) { w = v; bi = i; } } d = this.items[bi]; this.items[bi] = this.items[this.items.length - 1]; this.items.pop(); }
    d.x = o.x; d.y = o.y; d.z = o.z; d.vx = o.vx; d.vy = o.vy; d.vz = o.vz; d.sx = o.sx; d.sy = o.sy; d.sz = o.sz; d.spin = o.spin || 8; d.c = o.c; d.life = o.life || 4; d.t = 0; d.rest = false; d.trail = o.trail || null; d.tt = 0; d.drag = o.drag ?? .25; d.delay = o.delay || 0; d.onLand = o.onLand || null; d.keep = o.keep ?? 1; d.bounce = o.bounce ?? .28;
    d.wx = o.rnd() * 2 - 1; d.wy = o.rnd() * 2 - 1; d.wz = o.rnd() * 2 - 1; const l = Math.hypot(d.wx, d.wy, d.wz) || 1; d.wx /= l; d.wy /= l; d.wz /= l; d.q.set(o.rnd() - .5, o.rnd() - .5, o.rnd() - .5, o.rnd() - .5).normalize(); this.items.push(d); return d;
  }
  // eye = 카메라 자리: 눈앞(2.4m 안)으로 날아온 조각은 줄여서 화면을 가리는 검은 덩어리가 되지 않게 한다
  update(dt, heightAt, eye = null) {
    const L = this.items; let n = 0;
    for (let i = L.length - 1; i >= 0; i--) {
      const d = L[i]; if (d.delay > 0) { d.delay -= dt; continue; } d.t += dt; if (d.t > d.life) { L[i] = L[L.length - 1]; L.pop(); d.trail = null; d.onLand = null; this.free.push(d); continue; }
      if (!d.rest) {
        const k = Math.exp(-d.drag * dt); d.vx *= k; d.vz *= k; d.vy = d.vy * k - 9.81 * dt; d.x += d.vx * dt; d.y += d.vy * dt; d.z += d.vz * dt;
        this.ax.set(d.wx, d.wy, d.wz); this.dq.setFromAxisAngle(this.ax, d.spin * dt); d.q.premultiply(this.dq);
        const h = heightAt(d.x, d.z) + Math.min(d.sx, d.sy, d.sz) * .4;
        if (d.y < h && d.vy < 0) { d.y = h; const v = -d.vy; if (d.onLand && v > 3) { d.onLand(d); d.onLand = null; } if (v < 1.6 || !d.bounce) { d.rest = true; d.life = Math.min(d.life, d.t + 3.5 * d.keep); } else { d.vy = v * d.bounce; d.vx *= .5; d.vz *= .5; d.spin *= .55; } d.trail = null; }
        if (d.trail) { d.tt -= dt; if (d.tt <= 0) d.tt = d.trail(d) || .05; }
      }
    }
    for (const d of L) { if (d.delay > 0 || n >= this.max) continue; const left = d.life - d.t, near = eye ? Math.hypot(d.x - eye.x, d.y - eye.y, d.z - eye.z) : 9, s = (left < .7 ? left / .7 : 1) * (near < 2.4 ? Math.max(0, (near - .8) / 1.6) : 1); this.pv.set(d.x, d.y - (1 - s) * d.sy, d.z); this.sv.set(d.sx, d.sy, d.sz).multiplyScalar(Math.max(s, .01)); this.m.compose(this.pv, d.q, this.sv); this.mesh.setMatrixAt(n, this.m); const c = this.mesh.instanceColor.array; c[n * 3] = d.c[0]; c[n * 3 + 1] = d.c[1]; c[n * 3 + 2] = d.c[2]; n++; }
    this.mesh.count = n; this.mesh.visible = n > 0; if (n) { this.mesh.instanceMatrix.needsUpdate = true; this.mesh.instanceColor.needsUpdate = true; }
  }
  clear() { for (const d of this.items) d.life = 0; }
  dispose() { this.mesh.geometry.dispose(); this.mat.dispose(); this.mesh.dispose(); }
}
