// 참매의 손: 둘러보기, 조준경 올리기, 숨 참고 겨누기, 쏘기, 장전, 숙이기, 거치 화기의 연발. Mission.prototype 에 더해진다.
import {mover} from './hudstate.js';
import * as THREE from 'three';
import {clamp, lerp, smooth, wrapAngle, DEG} from './util.js';
import {Round, STEP} from './ballistics.js';
import {AMMO} from './weapons.js';
import {L} from './physics.js';
import {audio} from '../../shared/audio.js';

export const HIP_FOV = 45;                       // 맨눈 세로 시야각(도)
export const PP = .46;                           // 조준점이 놓이는 화면 높이(0 위 ~ 1 아래)
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _u = new THREE.Vector3(), _e = new THREE.Euler(0, 0, 0, 'YXZ');

export const Aiming = {
  // ---------- 둘러보기 ---------- dx, dy 는 화면 너비 390 기준 px
  look(dx, dy) {
    if (!this.canLook()) return;
    this.turn(dx, dy, this.settings.sens * (this.scope.k > .5 ? 1 : 1.05));
  },
  // 손가락과 일대일: 지금 보이는 세로 시야각을 화면 높이로 나눈 값이 1px 의 각도다. 그래서 조준경 속의 그림이 손가락을 그대로 따라온다(화면이 짧거나 길어도 같다)
  turn(dx, dy, s) {
    const P = this.player, g = this.gfx, inv = this.settings.invert ? -1 : 1;
    const k = s * 2 * Math.tan((g._fov || HIP_FOV) * DEG / 2) / ((g.cssH || 844) / (g.u || 1)) * this.stick();
    P.wy = clamp(P.wy - dx * k * Math.cos(P.wp * .5), this.yr[0], this.yr[1]);
    P.wp = clamp(P.wp - dy * k * inv, this.pr[0], this.pr[1]);
    P.moving.x += dx * .05; P.moving.y += dy * .05; P.turnTo = null;
  },
  // 십자선이 표적 가까이에 있으면 손가락 움직임을 조금 무디게 한다(약한 조준 도움)
  stick() {
    if (!this.near || this.scope.k < .8) return 1;
    return 1 - .3 * this.diff.assist * smooth(.9, .1, this.near);
  },
  // 따라가기(쉬움·보통): 조준경 안에서 움직이는 표적 곁에 점이 있으면 그 걸음만큼 총구도 함께 돈다. 손가락은 남은 차이만 고치면 된다. 손가락을 크게 끌면 그대로 벗어난다
  follow(dt) {
    const o = this._aimAt, A = this.state.scope?.aim, P = this.player, g = this.gfx; if (!A?.box || !o || A.of !== o.id || o.thing || this.scope.k < .8 || !this.aimHelp() || this.w.kind === 'glass') return;
    const m = mover(o), s = m.speed || 0; if (Math.abs(s) < .25 || o.dead || o.alive === false || o.gone) return;
    const u = g.u, B = A.box, q = Math.max(Math.abs(B.x - g.cssW / 2) - B.w, Math.abs(B.y - g.cssH * (g._pp ?? .46)) - B.h) / u, k = smooth(70, 16, q) * (.3 + .65 * this.diff.assist) * (o.ship ? .35 : 1); if (k <= 0) return;                                       // 배는 크고 느려서 조금만
    const x = o.pos.x, y = o.pos.y + 1, z = o.pos.z, a = this.angleTo(x, y, z), b = this.angleTo(x - Math.sin(m.yaw) * s * dt, y + (o.vy || 0) * dt, z - Math.cos(m.yaw) * s * dt);
    P.wy = clamp(P.wy + wrapAngle(b[0] - a[0]) * k, this.yr[0], this.yr[1]); P.wp = clamp(P.wp + (b[1] - a[1]) * k, this.pr[0], this.pr[1]);
  },
  canLook() { return this.phase === 'fight' || this.phase === 'scope' },
  angleTo(x, y, z) {
    const p = this.player.pos, dx = x - p.x, dy = y - p.y, dz = z - p.z;
    return [Math.atan2(-dx, -dz), Math.atan2(dy, Math.hypot(dx, dz))];
  },

  // ---------- 조준경 ----------
  aimStart() {
    if (this.bc.on) { this.bc.skip(); return false }
    if (!this.canLook()) return false;
    const P = this.player, busy = P.reload > .2 && this.w.kind !== 'glass';     // 장전하는 동안 누르고 있으면, 장전이 끝나는 대로 일어서며 조준경이 열린다(updatePlayer)
    if (P.wantDuck && !busy) this.duck(false);
    if (this.w.kind === 'auto') { if (!busy) this.mountedFire(true); return !busy }
    this.latched = false; this.wantAim = true; this.queued = false;
    if (!busy && P.cycle <= .35 && P.reload <= 0) this.raiseScope();
    return true;
  },
  raiseScope() {
    if (this.scope.want) return;
    this.scope.raise(); this.aimT = this.t; this.lowerAt = 0;
    audio.sfx('scope_in', {vol: .6});
    if (this.w.kind !== 'glass') audio.sfx('breath_in', {vol: .22, delay: .12});
    // 표적 가까이에서 조준경을 들면 표적이 렌즈 가운데 1/3 안에 들어오도록 끌어 준다
    if (this.w.kind !== 'glass' && !this.auto.on && !this.def.noFire) this.assist(this.diff.assist > .3 ? .075 : .035, this.diff.assist > .3 ? .86 : .5);
  },
  // 가까운 표적(사람이 먼저, 없으면 탈것) 쪽으로 맞춰 준다. reach = 라디안
  assist(reach, k) {
    let best = null, bd = reach;
    for (const o of this.actors) {
      if (o.side !== 'enemy' || !o.alive || o.safe || !o.visible || o.seat || this.unmarked(o)) continue;
      const a = this.angleTo(o.pos.x, o.pos.y + o.mid(), o.pos.z);
      const d = Math.hypot(wrapAngle(a[0] - this.player.wy), a[1] - this.player.wp);
      if (d < bd) { bd = d; best = a }
    }
    if (!best) for (const v of this.vehicles.list) {
      if (v.side !== 'enemy' || v.dead || v.gone || v.hidden) continue;
      const a = this.angleTo(v.pos.x, v.pos.y + v.size[1] * .5, v.pos.z), d = Math.hypot(wrapAngle(a[0] - this.player.wy), a[1] - this.player.wp);
      if (d < bd) { bd = d; best = a }
    }
    if (!best) return false;
    this.player.wy = clamp(lerp(this.player.wy, best[0], k), ...this.yr); this.player.wp = clamp(lerp(this.player.wp, best[1], k), ...this.pr);
    return true;
  },
  // 화면을 톡 누른 곳으로 돌아보며 조준경을 연다. 손을 떼고 있어도 조준경이 열려 있고, 조준판을 눌렀다 떼면 쏜다.
  // hold = 그 자리를 누르고 있다: 조준판을 누른 것과 같아서 그대로 끌어 겨누고 손을 떼면 쏜다(aimRelease)
  tapAim(x, y, hold = false) {
    if (this.bc.on) { this.bc.skip(); return false }
    if (!this.canLook()) return false;
    const c = this.gfx.camera, P = this.player;
    c.updateMatrixWorld();
    const p = _v.set(x / this.gfx.cssW * 2 - 1, 1 - y / this.gfx.cssH * 2, .5).unproject(c).sub(c.position).normalize();
    P.wy = clamp(Math.atan2(-p.x, -p.z), ...this.yr); P.wp = clamp(Math.asin(p.y), ...this.pr);
    if (this.w.kind === 'auto') return true;
    this.assist(.045, .85);
    if (P.wantDuck && P.reload <= .2) this.duck(false);
    this.latched = !hold; this.wantAim = true; this.queued = false;
    if (P.cycle <= .35 && P.reload <= 0) this.raiseScope();
    return true;
  },
  aimMove(dx, dy) {
    if (!this.canLook()) return;
    if (this.w.kind === 'auto') return this.look(dx, dy);
    this.turn(dx, dy, this.settings.sens);
  },
  aimRelease() {
    if (!this.wantAim) return;
    this.wantAim = false; this.latched = false;
    if (this.w.kind === 'auto') return this.mountedFire(false);
    if (this.w.kind === 'glass') { this.lowerScope(); return }
    const P = this.player;
    // 노리쇠가 닫히기 직전에 뗀 손은 버리지 않는다: 닫히는 그 순간에 나간다
    if (this.scope.ready && P.cycle > 0 && P.reload <= 0 && P.mag > 0) { if (P.cycle < .42) this.queued = true; else this.lowerScope() }
    else if (this.scope.ready) this.fire(); else this.lowerScope();
  },
  trigger() { if (this.scope.ready) { this.wantAim = true; this.aimRelease(); return true } return false },
  aimCancel() {
    this.wantAim = false; this.latched = false; this.queued = false;
    if (this.w.kind === 'auto') this.mountedFire(false);
    this.lowerScope();
  },
  lowerScope(t = 0) { this.lowerAt = this.t + t },

  // ---------- 장전, 숙이기 ----------
  reload() {
    const P = this.player, w = this.w;
    if (P.reload > 0 || P.mag >= w.mag || P.reserve <= 0 || w.kind === 'glass') return;
    P.reload = P.reloadMax = w.reload * (w.kind === 'bolt' ? .5 + .5 * (w.mag - P.mag) / w.mag : 1);
    this.lowerScope(); P.firing = false;
    this.view.reload?.(Math.min(w.mag - P.mag, P.reserve), P.reload || undefined);
    if (w.ping && P.mag === 0) audio.sfx('garand_ping', {vol: .8});
    this.emit('reload', {time: P.reload});
  },
  duck(b) {
    const P = this.player;
    if (P.wantDuck === !!b) return;
    P.wantDuck = !!b;
    if (b) { this.wantAim = false; this.latched = false; this.queued = false; this.lowerScope(); P.firing = false; audio.sfx('steps_dirt', {vol: .35}) }
  },
  mountedFire(b) { if (this.w.kind === 'auto') this.player.firing = !!b && this.canLook() },
  support(i) {
    const s = this.supports[i];
    if (!s || s.left <= 0 || s.cd > 0 || !this.canLook()) return false;
    const p = this.aimPoint();
    s.left--; s.cd = s.cdMax; s.used = (s.used || 0) + 1;
    this.callSupport(s, p); this.lull = 0;
    this.emit('support', {id: s.id, pos: p});
    return true;
  },
  mark() { this.lull = 0; return this.canLook() ? this.markTarget() : false },
  // 시험용: 조준경을 들고 있거나 탄환 카메라가 도는 중이어도 그 자리에서 끝낸다
  win() { this.script.end(true); this.finishNow?.(true) },
  lose() { this.script.end(false, '시험 종료'); this.finishNow?.(true) },
  autoplay(b = true, opt) { this.auto.set(b, opt) },

  // ---------- 쏘기 ----------
  aimDir(out = new THREE.Vector3()) {
    const s = this.scope, k = s.k > .3 ? 1 : .4;
    _e.set(this.player.pitch + s.offPitch * k, this.player.yaw + s.offYaw * k, 0);
    return out.set(0, 0, -1).applyEuler(_e);
  },
  fireDir(spread = 1) {
    const d = this.aimDir(_v), m = this.w.moa * .000291 * .5 * spread;
    const a = Math.atan2(-d.x, -d.z) + this.R.norm() * m, b = Math.asin(clamp(d.y, -1, 1)) + this.zeroA + this.R.norm() * m;
    return [-Math.sin(a) * Math.cos(b), Math.sin(b), -Math.cos(a) * Math.cos(b)];
  },
  // 그림으로 선 먼 피란민(env.folk) 가운데 조준선에 걸린 가장 가까운 사람까지의 거리(m). 없으면 Infinity
  folkAhead(d) {
    const F = this.env.folk?.list; let best = Infinity;
    if (!F?.length) return best;
    const p = this.player.pos, l = Math.hypot(d.x, d.z) || 1e-6, hx = d.x / l, hz = d.z / l, up = d.y / l;
    for (const q of F) {
      if (!q.p || q.gone || q.hid) continue;
      const x = q.p[0] - p.x, z = q.p[2] - p.z, s = x * hx + z * hz;
      if (s < 3 || s > best || Math.abs(x * hz - z * hx) > (q.kd === 'ox' ? 1.2 : .34) * (q.sc || 1) + .1) continue;
      const h = p.y + up * s - q.p[1], top = (/child|girl|boy/.test(q.kd) ? 1.3 : q.kd === 'sled' ? .9 : 1.75) * (q.sc || 1);
      if (h > -.15 && h < top + .12) best = s;
    }
    return best / l;
  },
  // 쏠 선 위에 지켜야 할 사람이 있는가 -> null | 'civilian' | 'ally' | 'surrender'
  blockedBy(d = this.aimDir(_v)) {
    const p = this.player.pos, a = [p.x, p.y, p.z], D = 700, b = [p.x + d.x * D, p.y + d.y * D, p.z + d.z * D];
    let best = null, bk = 2, en = 2;
    for (const o of this.actors) {
      if (o.down || o.gone || o.on === 'near') continue;
      const prot = o.side !== 'enemy' || o.safe, h = o.hitTest(a, b, prot ? .22 : 0);
      if (!h) continue;
      if (prot) { if (h.k < bk) { bk = h.k; best = o } } else if (h.k < en) en = h.k;
    }
    const fd = this.folkAhead(d), fk = fd / D;
    if (fk < bk && en >= fk - .004 && !this.phys.ray(a, [d.x, d.y, d.z], fd - 1.2, {mask: L.STATIC})) return 'civilian';
    if (!best || en < bk - .004) return null;
    if (this.phys.ray(a, [d.x, d.y, d.z], best.pos.distanceTo(p) - 1.2, {mask: L.STATIC})) return null;
    return best.side === 'civ' ? 'civilian' : best.side === 'ally' ? 'ally' : 'surrender';
  },
  fire() {
    const P = this.player, w = this.w;
    if (P.cycle > 0 || P.reload > 0) return false;
    if (P.mag <= 0) {
      audio.sfx('bolt_open', {vol: .5}); this.emit('refuse', {reason: 'empty'});
      this.lowerScope(.1); this.reload();
      return false;
    }
    if (this.def.noFire) { this.refused(this.def.noFire); return false }
    const bl = this.blockedBy();
    if (bl) { this.refused(bl); return false }
    const from = [P.pos.x, P.pos.y - .045, P.pos.z], dir = this.shotDir(from);
    P.mag--; this.tally.shots++; this.lull = 0;
    const cue = this.state.scope?.aim, r = this.shots.fire({from, dir, ammo: this.ammo, owner: 'player', data: {cue: cue?.hot && this.aimHelp() ? cue.of : null, ...(this._cue && this._aimAt?.hitTest && !this._aimAt.thing ? {aim: this._aimAt, ...this._cue} : null)}});
    r.main = true; this.lastShot = r;
    this.shotFx(w.kind === 'naval' || w.kind === 'tube' ? 2.6 : 1);
    this.scope.recoil(w.kick, this.R);
    P.cycle = P.cycleMax = w.cycle;
    this.view.fire?.();
    if (w.kind === 'bolt') this.after(.3, () => {
      this.view.cycle?.(Math.max(.55, w.cycle - .3)); audio.sfx('bolt_open', {vol: .55});
      this.after(.42, () => audio.sfx('bolt_close', {vol: .55}));
      this.after(.75, () => audio.sfx('shell_case', {vol: .4}));
    });
    if (w.kind === 'semi') this.after(.35, () => audio.sfx('shell_case', {vol: .35}));
    this.noise(P.pos, 420, 'shot');
    this.exposure = clamp(this.exposure + (w.kind === 'bolt' ? .2 : .13));
    const look = this.predict(from, dir);
    this.emit('shot', {left: P.mag});
    const special = look && this.wantBulletCam(look);
    if (special) this.bc.start(r, look.point, {why: special, look});
    this.lowerScope(w.kind === 'semi' ? .75 : .62);
    if (P.mag === 0 && P.reserve > 0) this.after(w.kind === 'semi' ? .9 : 1.15, () => { if (P.mag === 0) this.reload() });
    return true;
  },
  refused(reason) {
    this.tally.blockedShots++; this.lowerScope();
    this.emit('refuse', {reason}); audio.sfx('ui_deny', {vol: .5});
    if (reason === 'civilian' && this.once('refCiv')) this.radio('노을 하사', '잠깐, 사람들이 선 위에 있다. 지나가면 쏴.', ['사람들']);
  },
  // '지금 쏘기'가 떠 있으면 약속대로 맞아야 한다(쉬움·보통). 총구가 튀는 폭을 빼고, 이대로 닿지 않으면 관측수가 셈해 둔 방향(네모)으로 쏜다
  shotDir(from) {
    const A = this.state.scope?.aim, o = this._aimAt; this._cue = null;
    if (!A?.hot || !o || A.of !== o.id || !this.aimHelp()) return this.fireDir();
    const d = this.fireDir(0), veh = !!(o.def && o.size) || !!o.thing, D = o.pos.distanceTo(this.player.pos);
    let head = false; if (!(veh && Math.abs(o.speed || 0) > 1.5)) { const r = this.predict(from, d, D + 60); if (this.counts(o, r)) { if (veh) return d; head = r.part === 'head' } }
    // 방금 숨었거나 방패에 가렸으면 드러난 다른 곳으로. 어디에도 닿지 않으면 겨눈 그대로 쏜다
    for (const k of veh ? [A.part] : [head ? 'head' : A.part, 'chest', 'head', 'belly']) { this.aimSpot(o, k, _w); this.aimSolve(o, A, _w.toArray(), true); if (A.dir) { this._cue = {part: k, tof: A.tof, lead: A.lead}; return A.dir } }
    return d;
  },
  // 지금 쏘면 무엇을 맞힐지 미리 날려 본다(표적은 지금 속도로 움직인다고 본다). far 를 주면 그 거리(m)를 넘은 자리에서 그만둔다
  predict(from, dir, far = 0) {
    const r = new Round(this.ammo, from, dir.map(x => x * this.ammo.v0), this.atm), a = [0, 0, 0];
    for (let i = 0; i < 700 && r.t < 3; i++) {
      a[0] = r.p[0]; a[1] = r.p[1]; a[2] = r.p[2];
      r.step(STEP, this.windAt(r.p, this.t));
      const D = Math.hypot(r.p[0] - a[0], r.p[1] - a[1], r.p[2] - a[2]);
      let who = null, k = 2;
      for (const o of this.actors) {
        if (o.side !== 'enemy' || !o.alive || o.safe) continue;
        const b = mover(o), vx = -Math.sin(b.yaw) * b.speed * r.t, vz = -Math.cos(b.yaw) * b.speed * r.t, vy = Math.abs(b.speed) > .1 ? (o.vy || 0) * r.t : 0;
        const h = o.hitTest([a[0] - vx, a[1] - vy, a[2] - vz], [r.p[0] - vx, r.p[1] - vy, r.p[2] - vz]);
        if (h && h.k < k) { k = h.k; who = o; who._part = h.part }
      }
      const w = this.phys.ray(a, [(r.p[0] - a[0]) / D, (r.p[1] - a[1]) / D, (r.p[2] - a[2]) / D], D);
      if (w && (!who || w.t / D < k)) return {point: w.point, wall: true, meta: w.meta, t: r.t, dir: [(r.p[0] - a[0]) / D, (r.p[1] - a[1]) / D, (r.p[2] - a[2]) / D]};
      if (far && !who && Math.hypot(r.p[0] - from[0], r.p[2] - from[2]) > far) return null;
      if (who) return {point: [lerp(a[0], r.p[0], k), lerp(a[1], r.p[1], k), lerp(a[2], r.p[2], k)], actor: who, part: who._part, t: r.t};
    }
    return null;
  },
  // 탄환 카메라를 쓸 한 발인가. 설정: 'always'(항상, 세 발에 한 번까지) 'first'(임무마다 처음만) 'off'
  wantBulletCam(l) {
    const s = this.settings.bulletcam ?? 'always', bc = this.bc;
    if (s === false || s === 'off' || this.def.bulletcam === false || this.w.kind === 'naval') return null;
    if (s !== 'first' && l.meta?.destr && this.chance?.d === l.meta.destr) return 'chain';       // 여럿을 막는 한 발은 늘 보여 준다
    if (bc.used && (s === 'first' || this.tally.shots - bc.last < 3)) return null;
    if (l.actor) {
      if (l.actor.special) return 'special';
      const left = this.actors.filter(a => a.side === 'enemy' && a.alive && !a.safe && a.count).length;
      const ob = this.script.obj.find(o => o.type === 'kill' && o.main);
      if ((ob && ob.of - ob.n <= 1 && ob.of > 1) || (left <= 1 && !this.pending.length)) return 'last';
      const d = l.actor.pos.distanceTo(this.player.pos);
      if (d > 220 && this.R() < .6) return 'long';
      if (l.part === 'head' && d > 90 && this.R() < .35) return 'head';
      if (!bc.used && this.tally.shots >= 2 && this.R() < .5) return 'first';
    }
    const m = l.meta;
    if (m?.destr?.explosive || (m?.vehicle && !m.vehicle.dead && /fuel/.test(m.vehicle.type) && (m.vehicle.fuelHits || 0) > 0)) return 'chain';
    return null;
  },
  shotFx(size) {
    const d = this.aimDir(_w).clone(), scoped = this.scope.k > .6 && this.w.kind !== 'auto';
    const m = _u.copy(this.player.pos).addScaledVector(d, scoped ? 3.2 : 1.15);
    m.y -= scoped ? .42 : .12;
    this.fx.muzzle([m.x, m.y, m.z], [d.x, d.y, d.z], size, {light: scoped ? 18 : 40, smoke: !scoped || size > 2});
    this.fxv.flash = Math.max(this.fxv.flash, .045 * Math.min(2, size)); this.fxv.ca = Math.max(this.fxv.ca, .6);
    this.shake = Math.max(this.shake, .25 * size);
    if (scoped) audio.muffle?.(0);                             // 숨을 참는 동안 먹먹하던 귀가 총성에 열린다
    audio.sfx(this.w.sfx, {vol: 1});
    // 조준경으로 볼 때는 가까운 먼지가 맞은 자리를 덮으므로 눈높이보다 한참 낮은 땅에서만 조금 일으킨다
    if (!this.w.mounted) { if (scoped) { const x = m.x + d.x * 5, z = m.z + d.z * 5, y = this.surfaceAt(x, z); if (y < m.y + d.y * 5 - 1.1) this.fx.dust([x, y + .1, z], .35) } else this.fx.dust([m.x + d.x * 1.2, this.player.pos.y - 1, m.z + d.z * 1.2], 1.1) }
    if (this.w.kind === 'tube') this.fx.backblast?.([this.player.pos.x - d.x * 1.4, this.player.pos.y - .1, this.player.pos.z - d.z * 1.4], [-d.x, -d.y, -d.z], 1.4);
    this.lit = .09;
  },
  // 거치 화기: 누르고 있는 동안 나간다. 네 발마다 예광탄, 총열이 달아오르면 잠시 쉰다.
  autoFire(dt) {
    const P = this.player, w = this.w;
    P.nextAuto -= dt;
    if (!P.firing || P.mag <= 0 || P.reload > 0 || P.over) {
      if (P.nextAuto < 0) P.nextAuto = 0;
      if (P.mag <= 0 && P.reserve > 0 && P.reload <= 0) this.reload();
      return;
    }
    const bl = this.def.noFire || this.blockedBy();
    if (bl) {
      if (!this._rf || this.t - this._rf > 1.2) { this._rf = this.t; this.refused(bl) }
      P.firing = false;
      return;
    }
    while (P.nextAuto <= 0) {
      P.nextAuto += 60 / w.rpm; P.mag--; this.tally.shots++; this.lull = 0;
      const n = this._nt = (this._nt || 0) + 1, tr = n % (w.tracerEvery || 4) === 0;
      const dir = this.fireDir(), d = this.aimDir(_w), side = w.id === 'm16quad' ? ((n % 4) - 1.5) * .28 : 0;
      const from = [P.pos.x + Math.cos(P.yaw) * side, P.pos.y - .16, P.pos.z - Math.sin(P.yaw) * side];
      const am = tr ? (this.ammo.id === 'm33' ? AMMO.m17tr : AMMO.m25tr) : this.ammo;
      const r = this.shots.fire({from: [from[0] + d.x * .9, from[1] + d.y * .9, from[2] + d.z * .9], dir, ammo: am});
      r.auto = true;
      if (tr) this.fx.tracer([from[0] + dir[0] * 2, from[1] + dir[1] * 2, from[2] + dir[2] * 2], dir, {speed: am.v0 * .9, color: 'us', life: 1.3});
      P.heat = Math.min(1, P.heat + w.heat);
      this.scope.pitch.kick(.09 * w.kick); this.scope.yaw.kick((this.R() - .5) * .13 * w.kick);
      this.view.fire?.();
      this.shake = Math.max(this.shake, .32 * w.kick);
      if (n % 3 === 0) { const m = _u.copy(P.pos).addScaledVector(d, 1.5); this.fx.muzzle([m.x, m.y - .14, m.z], [d.x, d.y, d.z], .9) }
      if (n % 2 === 0) audio.sfx('shell_case', {vol: .16});
      audio.sfx(w.sfx, {vol: .75});
      this.lit = .05; this.exposure = clamp(this.exposure + .02);
      if (n % 6 === 0) this.noise(P.pos, 420, 'shot');
      if (P.mag <= 0) break;
    }
    if (P.heat >= 1) { P.over = true; this.emit('overheat', {}) }
  },
  // 십자선이 가리키는 땅(또는 탈것)의 자리
  aimPoint(max = 900) {
    const d = this.aimDir(_v), p = this.player.pos;
    const h = this.phys.ray([p.x + d.x * 3, p.y + d.y * 3, p.z + d.z * 3], [d.x, d.y, d.z], max, {mask: L.STATIC | L.VEH | L.SOFT});
    if (h) return h.point;
    const D = 220, x = p.x + d.x * D, z = p.z + d.z * D;
    return [x, this.env.heightAt(x, z), z];
  },
};
