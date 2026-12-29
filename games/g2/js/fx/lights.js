// 번쩍이는 불빛과 조명탄. 불빛 사건은 여럿이어도 실제 PointLight 는 처음 정한 수만 쓴다(재질을 다시 컴파일하지 않으려고).
export class Lights {
  constructor({ THREE, scene, count = 2 }) {
    this.THREE = THREE; this.ev = []; this.pool = Array.from({ length: count }, () => { const l = new THREE.PointLight(0xffffff, 0, 60, 2); l.castShadow = false; l.name = 'fx_light'; scene.add(l); return l; }); this.scene = scene; this.flash = new THREE.Vector3(); this.top = [];
  }
  // o:{x,y,z,c:[r,g,b],i:칸델라,tau:사그라드는 초,range,life,flick}
  add(o) { const e = Object.assign({ t: 0, tau: .1, life: 9, range: 40, flick: 0, on: true, k: 1, delay: 0, rise: .008, ph: this.ev.length * 1.7 }, o); this.ev.push(e); return e; }
  update(dt, cam) {
    const L = this.ev; let fx = 0, fy = 0, fz = 0;
    for (let i = L.length - 1; i >= 0; i--) { const e = L[i]; if (e.delay > 0) { e.delay -= dt; e.now = 0; continue; } e.t += dt; if (!e.on || e.t > e.life) { L.splice(i, 1); continue; }
      const f = e.flick ? 1 - e.flick * (.5 + .5 * Math.sin(e.t * 11.3 + e.ph) * Math.sin(e.t * 7.1 + e.ph * 2.3) + .35 * Math.sin(e.t * 23.7 + e.ph)) * .6 : 1; e.now = e.i * e.k * f * Math.min(1, e.t / e.rise + .35) * (e.tau > 0 ? Math.exp(-e.t / e.tau) : 1); if (e.tau > 0 && e.now < e.i * .004) { L.splice(i, 1); continue; }
      const d2 = (e.x - cam.x) ** 2 + (e.y - cam.y) ** 2 + (e.z - cam.z) ** 2, w = e.now / (d2 + 30); fx += e.c[0] * w; fy += e.c[1] * w; fz += e.c[2] * w; e.w = e.now / (400 + d2); }
    this.flash.set(fx, fy, fz).multiplyScalar(.12); this.top.length = 0; for (const e of L) if (e.now > 0) this.top.push(e); this.top.sort((a, b) => b.w - a.w);
    this.pool.forEach((l, i) => { const e = this.top[i]; if (e) { l.position.set(e.x, e.y, e.z); l.color.setRGB(e.c[0], e.c[1], e.c[2]); l.intensity = e.now; l.distance = e.range; } else l.intensity = 0; });
  }
  // 입자 한 곳이 받는 둘레 불빛
  glow = (x, y, z, out, o, k) => { let r = 0, g = 0, b = 0; const n = Math.min(this.top.length, 5); for (let i = 0; i < n; i++) { const e = this.top[i], d2 = (e.x - x) ** 2 + (e.y - y) ** 2 + (e.z - z) ** 2; if (d2 > e.range * e.range) continue; const w = e.now * k * .30 / (d2 + 6); r += e.c[0] * w; g += e.c[1] * w; b += e.c[2] * w; } out[o] = Math.min(r, 14); out[o + 1] = Math.min(g, 14); out[o + 2] = Math.min(b, 14); };
  clear() { this.ev.length = 0; }
  dispose() { for (const l of this.pool) { this.scene.remove(l); l.dispose(); } }
}
