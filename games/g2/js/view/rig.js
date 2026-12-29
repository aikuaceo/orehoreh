// 무기 하나 + 두 팔의 움직임. 겹겹이: 자리(허리↔조준) → 숨·흔들림 → 시선 지연 → 반동 용수철 → 동작(노리쇠·장전)
import { Spring3, clamp, lerp, smooth, damp, wob } from './util.js';
import { Clip } from './clip.js';
import { Brass, Flash } from './brass.js';
import { scopeData } from './scopetex.js';
const D = Math.PI / 180, I = .0254;
export class Rig {
  constructor({ THREE, def, shape, mat, lensMat, arms, armMat, onEvent }) {
    const T = this.T = THREE; Object.assign(this, { def, shape, arms, mat, armMat, onEvent, kind: def.kind || def.file, aim: 0, aimTo: 0, t: Math.random() * 20, busy: false, clip: null, trig: 0, trigTo: 0, squeeze: 0, fired: false, shots: def.mag || 0, act: null, crank: 0, belt: { a: 0, to: 0 }, ping: null });
    this.group = new T.Group(); this.gun = new T.Group(); this.group.add(this.gun); if (arms) this.group.add(arms.group); this.nodes = {}; this.off = { p: [0, 0, 0], r: [0, 0, 0] };
    const bones = shape.meta.nodes.map(n => { const b = new T.Bone(), p = shape.meta.pivots[n] || [0, 0, 0]; b.name = n; b.position.set(...p); b.userData.p0 = b.position.clone(); this.gun.add(b); this.nodes[n] = b; return b; });
    this.mesh = new T.SkinnedMesh(shape.geos.body, mat); this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = true; this.gun.add(this.mesh); this.gun.updateMatrixWorld(true); this.mesh.bind(new T.Skeleton(bones, bones.map(() => new T.Matrix4())), new T.Matrix4());
    if (shape.geos.lens) { this.lens = new T.Mesh(shape.geos.lens, lensMat); this.gun.add(this.lens); }
    this.hide = {}; for (const n of ['round', ...(def.hidden || [])]) if (this.nodes[n]) this.show(n, 0); if (this.lens && def.noLens) this.lens.visible = false; this.snow = false; this._trim();
    this.muzzle = new T.Object3D(); this.muzzle.position.set(...def.muzzle); this.eject = new T.Object3D(); this.eject.position.set(...def.eject); this.gun.add(this.muzzle, this.eject);
    this.poses = {}; for (const [k, p] of Object.entries(shape.meta.poses || {})) this.poses[k] = { name: k, p: new T.Vector3(...p.p), q: new T.Quaternion(...p.q), b: p.b.map(q => new T.Quaternion(...q)), nd: p.nd || null, g: p.g ? new T.Vector3(...p.g) : null, gp: p.gp ? new T.Vector3(...p.gp) : null };
    this.sLook = new Spring3(2.6, .62); this.sPos = new Spring3(...(def.spring?.pos || [5.6, .50])); this.sRot = new Spring3(...(def.spring?.rot || [3.6, .52])); this.sMove = new Spring3(1.8, .7); this.sShake = new Spring3(16, .22);
    this.recoil = { pitch: 0, yaw: 0, back: 0 }; this._v = new T.Vector3(); this._w = new T.Vector3(); this._q = new T.Quaternion(); this._q2 = new T.Quaternion(); this._e = new T.Euler(0, 0, 0, 'YXZ'); this._e2 = new T.Euler(0, 0, 0, 'YXZ');
    const mk = () => ({ p: new T.Vector3(), q: new T.Quaternion(), q0: new T.Quaternion(), f: Array.from({ length: 15 }, () => new T.Quaternion()), g: new T.Vector3() }); this._A = mk(); this._B = mk(); this._M = mk(); this._h = {};
    if (def.brass !== null) { this.brass = new Brass(T, def.brass || {}); this.group.add(this.brass.mesh); } if (def.flash !== null) { this.flash = new Flash(T, def.flash || {}); this.muzzle.add(this.flash.group); }
    if (arms) { for (const s of ['L', 'R']) if (def.elbow?.[s]) arms.elbow[s].set(...def.elbow[s]); }
    this.scope = scopeData(T, def.scope); this.parts = def.parts || {}; def.setup?.(this); this.idle(0, {}); if (arms) { this._rest(); }
  }
  /** 팔꿈치가 따라갈 기준: 허리 자세에서의 손 위치 */
  _rest() { for (const s of ['L', 'R']) { const h = this._h[s]; if (h) this.arms.rest[s] = h.clone(); } }
  show(n, on) { const b = this.nodes[n]; if (b) { this.hide[n] = !on; b.scale.setScalar(on ? 1 : 1e-5); } }
  showHands(on) { if (this.arms) this.arms.group.visible = on; }
  get rifle() { return this.gun; }
  setAim(k) { this.aimTo = clamp(k); }
  /** 지금 보일 일이 없는 부품(겨울이 아닐 때의 흰 천, 떼어 둔 조준경)은 삼각형 목록에서 뺀다 */
  _trim() {
    const g = this.mesh.geometry, all = this._all || (this._all = g.index), H = this.def.hidden || [], drop = this.shape.meta.nodes.map(n => (n === 'wrap' && !this.snow) || (n === 'sniper' && H.includes(n)));
    if (!drop.some(Boolean)) { if (g.index !== all) g.setIndex(all); return; }
    const si = g.attributes.skinIndex, a = all.array, o = new a.constructor(a.length); let k = 0;
    for (let i = 0; i < a.length; i += 3) if (!drop[si.getX(a[i])]) { o[k++] = a[i]; o[k++] = a[i + 1]; o[k++] = a[i + 2]; }
    g.setIndex(new this.T.BufferAttribute(o.slice(0, k), 1));
  }
  /** 번쩍임의 끝을 어디서 누를까: 밤에는 달빛에 총이 하얗게 타지 않게 낮춘다 */
  glint(night) { for (const m of [this.mat, this.armMat]) if (m?.userData.u?.uCap) m.userData.u.uCap.value = night ? .20 : 1.6; }
  winter(on) { const v = on ? 1 : 0; if (this.snow !== !!on) { this.snow = !!on; this._trim(); } this.mat.userData.u.uFrost.value = v * (this.def.frost ?? .62); if (this.armMat) this.armMat.userData.u.uFrost.value = v * .42; }
  _ev(n, d) { this.def.on?.(this, n, d); if (n === 'eject') this._eject(); this.onEvent?.(n, d); }
  _eject() {
    if (!this.brass) return; const v = this._v, q = this._q; this.gun.updateMatrix(); v.copy(this.eject.position).applyMatrix4(this.gun.matrix); const e = this.def.ejectVel || [1.5, 1.35, .35], r = () => (Math.random() - .5); const vel = this._w.set(e[0] + r() * .5, e[1] + r() * .4, e[2] + r() * .5).applyQuaternion(this.gun.quaternion); q.copy(this.gun.quaternion);
    this.brass.throw(v, q, vel.clone(), new this.T.Vector3(r() * 8, 14 + r() * 10, 16 + r() * 14));
  }
  play(def, time) { this.clip = new Clip(def, time ? def.len / time : 1); this.busy = true; return time || def.len; }
  /** 쏜다. s: 세기(정비에 따라 줄일 수 있다) */
  fire(s = 1) {
    // 볼트를 거의 다 닫은 뒤라면 남은 손동작은 건너뛰고 바로 쏠 수 있다
    if (this.clip && !this.def.auto) { if (this.clip.t < this.clip.len * .62) return false; this._end(); }
    const r = this.def.recoil, a = Math.random() * 2 - 1, k = s * lerp(1, r.aim ?? .75, this.aim);
    this.sPos.punch(a * (r.x ?? .003) * k, (r.y ?? .006) * k, r.back * k); this.sRot.punch(r.up * k * (.9 + Math.random() * .2), ((r.yaw || 0) + a * r.side) * k, (r.rollBias || 0) * k - a * r.roll * k); this.sShake.punch(a * k, (Math.random() - .5) * 2 * k, k);
    this.shots = Math.max(0, this.shots - 1); const A = this.def.action; if (A) { this.act = { t: 0, ej: false, lock: !!A.lock && this.shots <= 0 }; if (this.act.lock && this.nodes.clipe) this.ping = { t: 0, s: Math.random() }; } this.belt.to++;
    this.squeeze = 1; this.fired = true; if (this.flash) this.flash.fire(this.def.flash?.power || 1); this.stage?.flash(this.def.light ?? 1); this._ev('shot'); this.def.onFire?.(this); return true;
  }
  /** 노리쇠 한 번. time 을 안 주면 무기마다 정해 둔 빠르기 */
  cycle(time = this.def.cycleTime) { return this.def.cycle ? this.play(this.def.cycle(this), time) : 0; }
  /** n 발 장전. time 을 안 주면 엔진의 장전 시간 셈법과 같게 맞춘다 */
  reload(n = this.def.mag || 1, time) { const d = this.def, m = d.mag || 1; if (!time && d.reloadTime) time = d.reloadTime * (d.type === 'bolt' ? .5 + .5 * Math.min(1, n / m) : 1); if (!d.reload) return 0; const c = d.reload(this, n); this.act = null; this.shots = d.type === 'bolt' ? Math.min(m, this.shots + n) : m; return this.play(c, time); }
  _end() { const c = this.clip; if (!c) return; c.t = c.len; c.step(0, (n, x) => this._ev(n, x)); this.clip = null; this.busy = false; this.fired = false; }
  /** 자세 이름 → 무기 공간의 손 위치·회전·손가락. 노리쇠에 붙은 자세는 노리쇠를 따라간다. */
  _pose(name, o) {
    let P = this.poses[name];
    if (name === 'grip' || !P) { const a = this.poses[this.def.hands.Ro] || this.poses[this.def.hands.R], b = this.poses[this.def.hands.R]; o.p.copy(b.p); o.q.copy(b.q); for (let i = 0; i < 15; i++) this._mix(o.f[i], a.b[i], b.b[i], i > 2 && i < 6 ? this.trig + this.squeeze * .30 : 1); return this._follow(b, o); }
    o.p.copy(P.p); o.q.copy(P.q); for (let i = 0; i < 15; i++) o.f[i].copy(P.b[i]); return this._follow(P, o);
  }
  _follow(P, o) { o.n = P; o.nd = !P.nd || P.nd === 'round' || P.nd === 'clip' ? null : P.nd; if (o.nd) { o.g.copy(P.g); this._point(P, this._v); o.p.copy(this._v).sub(this._w.copy(P.g).applyQuaternion(P.q)); } return o; }
  /** a→b 사이. k>1 이면 같은 방향으로 더 굽힌다 */
  _mix(o, a, b, k) { o.copy(a); if (k <= 1) return o.slerp(b, Math.max(0, k)); const q = this._q2.copy(a).invert().multiply(b); this._q3 ||= new this.T.Quaternion(); return o.copy(b).multiply(this._q3.identity().slerp(q, Math.min(1, k - 1))); }
  /** 움직이는 부품 위의 점(무기 공간) */
  _point(P, v) { const b = this.nodes[P.nd]; return v.copy(P.gp).sub(b.userData.p0).applyQuaternion(b.quaternion).add(b.position); }
  _key(k, o, side) { this._pose(side === 'L' && k.pose === 'grip' ? this.def.hands.L : k.pose, o); o.q0.copy(o.q); if (k.rot) { const g = o.n?.g, set = () => g ? this._w.copy(g) : this._w.set(0, .01, -.09); this._q2.setFromEuler(this._e2.set(k.rot[0] * D, k.rot[1] * D, k.rot[2] * D)); o.p.add(set().applyQuaternion(o.q)); o.q.premultiply(this._q2); o.p.sub(set().applyQuaternion(o.q)); } o.p.x += k.off[0]; o.p.y += k.off[1]; o.p.z += k.off[2]; return o; }
  _hand(s) {
    const c = this.clip, tr = c && c[s], M = this._M; M.el = null; if (!tr) { this._pose(s === 'R' ? 'grip' : (this.def.hands.L), M); return M; }
    const h = tr.at(c.t, this._h2 || (this._h2 = {})), A = this._key(h.a, this._A, s), B = this._key(h.b, this._B, s), u = h.u; M.el = this._el || (this._el = [0, 0, 0]); for (let i = 0; i < 3; i++) M.el[i] = lerp(h.a.el[i], h.b.el[i], u); M.q.copy(A.q).slerp(B.q, u); M.q0.copy(A.q0).slerp(B.q0, u); for (let i = 0; i < 15; i++) M.f[i].copy(A.f[i]).slerp(B.f[i], u);
    if (A.nd && A.nd === B.nd && !h.a.off.some(Boolean) && !h.b.off.some(Boolean)) { M.g.copy(A.g).lerp(B.g, u); this._point(A.n, this._v); M.p.copy(this._v).sub(M.g.applyQuaternion(M.q)); } else M.p.copy(A.p).lerp(B.p, u);
    if (h.b.arc) { const k = Math.sin(Math.PI * h.u0); M.p.x += h.b.arc[0] * k; M.p.y += h.b.arc[1] * k; M.p.z += h.b.arc[2] * k; } return M;
  }
  _nodes(dt) {
    const c = this.clip, t = c ? c.t : 0, A = this.def.action; if (this.act) { const a = this.act; a.t += dt; if (!a.ej && A.eject !== undefined && a.t >= A.eject) { a.ej = true; this._eject(); } if (!a.lock && a.t > A.back + A.fwd) this.act = null; } if (this.ping && (this.ping.t += dt) > .75) this.ping = null;
    for (const n in this.nodes) {
      const b = this.nodes[n], k = c && c.nodes[n], d = c && c.def.nodes?.[n]; if (n === 'body') continue; if (n === 'wrap') { this.show(n, this.snow); continue; }
      b.position.copy(b.userData.p0); b.quaternion.identity(); if (n === 'cock' && this.fired && !k && this.def.cockFwd) b.position.z -= this.def.cockFwd;
      if (k) { if (k.p) { const p = k.p.at(t); b.position.x += p[0]; b.position.y += p[1]; b.position.z += p[2]; } if (k.r) { const r = k.r.at(t); b.quaternion.setFromEuler(this._e2.set(r[0] * D, r[1] * D, r[2] * D)); } if (k.show) this.show(n, k.show.at(t)[0] > .5); }
      if (k?.a) { const a = k.a.at(t); b.position.set(a[0], a[1], a[2]); }
      if (!k && (this.def.hidden?.includes(n) || n === 'round')) this.show(n, 0);
      if (A && !k && this.act && A.nodes.includes(n)) b.position.z += A.travel * this._stroke(A);
      if (n === 'wheel') b.rotation.x = this.crank;
      if (n === 'clipe' && !k && this.ping) { const g = this.ping, q = g.t; this.show(n, q < .7); b.position.set(.006 + .55 * q * (.6 + g.s), .030 + 2.3 * q - 4.9 * q * q, -.088 + (.5 + g.s * .4) * q); b.rotation.set(9 * q, 4 * q, -11 * q); }
      if (n === 'trigger') b.rotation.x = -(this.trig * .02 + this.squeeze * .16) * (this.def.trigSign ?? 1);
    }
  }
  /** 자동·반자동 노리쇠와 포신의 밀림: 0..1 */
  _stroke(A) { const a = this.act, t = a.t; if (t < A.back) { const u = t / A.back; return 1 - (1 - u) * (1 - u); } if (a.lock) return 1; const u = Math.min(1, (t - A.back) / A.fwd); return A.soft ? 1 - u * u * (3 - 2 * u) : 1 - u * u; }
  /** 탄띠: 한 발 쏠 때마다 한 칸씩 총 안으로 */
  _beltStep(dt) {
    const B = this.def.belt; if (!B) return; const S = this.belt; if (!this._bp) { const P = B.path.map(p => new this.T.Vector3(p[0] * I, p[1] * I, B.y * -I)); this._bp = new this.T.CatmullRomCurve3(P); this._bl = this._bp.getLength(); this._b0 = new this.T.Vector3(); this._b1 = new this.T.Vector3(); }
    S.a = Math.min(S.to, S.a + dt * (B.rate || 22)); if (S.to - S.a > 3) S.a = S.to - 1; const f = S.a - Math.floor(S.a), c = this.clip, out = c && c.flex ? c.flex.at(c.t)[0] : 0;
    for (let i = 0; i < B.n; i++) { const b = this.nodes['b' + i]; if (!b) continue; const u = ((i + 1 - f) * B.pitch * I + out * this._bl) / this._bl; if (u > 1 || u < 0) { this.show('b' + i, 0); continue; } this.show('b' + i, 1); this._bp.getPointAt(Math.min(1, u), this._b0); this._bp.getPointAt(Math.max(0, u - .02), this._b1); b.position.copy(this._b0); const j = Math.sin(i * 1.7 + this.t * 31) * .0011 * Math.min(1, S.to - S.a + (this.act ? 1 : 0)); b.position.y += j; b.quaternion.setFromEuler(this._e2.set(0, 0, Math.atan2(this._b1.y - this._b0.y, this._b1.x - this._b0.x))); }
  }
  idle(dt, { look = [0, 0], move = [0, 0], breath = 1, sway = 1, duck = 0 } = {}) {
    this.t += dt; const t = this.t, d = this.def; this.aim = damp(this.aim, this.aimTo, 11, dt); const k = smooth(0, 1, this.aim), ik = 1 - k; this.squeeze = Math.max(0, this.squeeze - dt * 7); this.trigTo = this.aim > .3 || this.squeeze > 0 ? 1 : 0; this.trig = damp(this.trig, this.trigTo, 9, dt);
    if (this.clip) { const c = this.clip; c.step(dt, (n, x) => this._ev(n, x)); if (c.done && this.clip === c) { this.clip = null; this.busy = false; this.fired = false; } }
    this.sLook.to(look[0], look[1], 0); this.sLook.step(dt); this.sPos.step(dt); this.sRot.step(dt); this.sShake.step(dt); this.sMove.to(move[0], move[1], 0); this.sMove.step(dt); if (d.crank) this.crank += (look[1] * d.crank[1] + look[0] * d.crank[0]) * dt; d.tick?.(this, dt, look);
    const h = d.hip, a = d.aim, du = this.duck || 0, amp = lerp(1, .22, k) * sway * (d.still ?? 1), br = Math.sin(t * 1.55) * breath, c = this.clip, cp = c && c.gunP ? c.gunP.at(c.t) : null, cr = c && c.gunR ? c.gunR.at(c.t) : null, ck = lerp(1, d.aimClip ?? .75, k);
    const p = this.gun.position, e = this._e, lx = clamp(this.sLook.x, -3, 3), ly = clamp(this.sLook.y, -3, 3), lag = lerp(1, .25, k) * (d.lag ?? 1), sh = d.shake ?? 1;
    p.set(lerp(h.p[0], a.p[0], k), lerp(h.p[1], a.p[1], k) + Math.sin(k * Math.PI) * -.012, lerp(h.p[2], a.p[2], k)); if (cp) { p.x += cp[0] * ck; p.y += cp[1] * ck; p.z += cp[2] * ck; }
    const dk = this.duck = damp(this.duck || 0, duck, 9, dt); p.y -= dk * .060 * ik; p.z += dk * .012; p.x += (wob(t * .7, 1) * .0022) * amp - lx * .010 * lag; p.y += (br * .0026 + wob(t * .9, 2) * .0012) * amp + ly * .008 * lag; p.z += wob(t * .5, 3) * .0012 * amp;
    p.x += this.sPos.x + this.sShake.x * .0011 * sh; p.y += this.sPos.y + this.sShake.y * .0011 * sh; p.z += this.sPos.z;
    e.set((lerp(h.r[0], a.r[0], k) - du * 7 * ik + (cr ? cr[0] * ck : 0) + br * .35 * amp + wob(t * .8, 4) * .3 * amp + ly * 2.2 * lag) * D + (this.sRot.x + this.sShake.z * .35 * sh) * D, (lerp(h.r[1], a.r[1], k) + (cr ? cr[1] * ck : 0) + wob(t * .6, 5) * .45 * amp + lx * 2.6 * lag) * D + (this.sRot.y + this.sShake.x * .25 * sh) * D, (lerp(h.r[2], a.r[2], k) + du * 6 * ik + (cr ? cr[2] * ck : 0) + wob(t * .55, 6) * .5 * amp - lx * 1.8 * ik * (d.lag ?? 1)) * D + (this.sRot.z + this.sShake.y * .5 * sh) * D);
    this.gun.quaternion.setFromEuler(e); this.recoil.pitch = this.sRot.x * D * .30; this.recoil.yaw = this.sRot.y * D * .30; this.recoil.back = this.sPos.z;
    this._nodes(dt); this._beltStep(dt); if (this.arms) this._hands(); this.brass?.step(dt); this.flash?.step(dt); this.stage?.tick(dt);
  }
  _hands() {
    this.gun.updateMatrix(); for (const s of ['L', 'R']) {
      const M = this._hand(s), H = this.clip?.def.held; if (H && H.hand === s && this.clip.t < (H.until ?? 1e9)) for (const n of H.nodes) { const held = this.nodes[n], P = this.poses[H.pose]; if (!held || !P || this.hide[n]) continue; held.position.copy(this._v.copy(P.g).applyQuaternion(M.q).add(M.p)); this._q.copy(P.q).invert().premultiply(M.q0); held.quaternion.copy(this._q); held.position.add(this._w.set(P.gp.x, P.gp.y, P.gp.z).multiplyScalar(-1).applyQuaternion(this._q)); }
      const v = this._v.copy(M.p).applyMatrix4(this.gun.matrix), q = this._q.copy(M.q).premultiply(this.gun.quaternion); (this._h[s] ||= v.clone()).copy(v); this.arms.set(s, v, q, M.f, M.el);
    }
  }
  dispose() { this.group.traverse(o => { o.geometry?.dispose?.(); }); }
}
