// 자동 사수: 사람이 하듯 둘러보고, 조준경을 올리고, 거리와 바람을 셈해 쏜다. 시험(test/g2_mission.mjs)과 미리 보기에 쓴다.
//  set(true, {err, react, idle, duck, support})
//    err   겨눔의 흐트러짐: 100m 에서 몇 m 벗어나는가(표준 편차). 잘하는 손 .10, 서툰 손 .45
//    react 표적을 찾고 겨누기까지 더 걸리는 시간(초). 잘하는 손 .35, 서툰 손 1.3
//    cue   화면의 안내만 보고 쏜다: 붉은 네모 쪽으로 천천히(slow) 끌어가 '지금 쏘기'가 cue 초 동안 떠 있으면 쏜다. 처음 하는 사람(first)의 손
//    idle  아무것도 하지 않는다(가만히 있으면 지는지 본다)
import * as THREE from 'three';
import {clamp, wrapAngle, damp, rng, fbm1, DEG} from './util.js';
import {solveAim} from './ballistics.js';

const _p = new THREE.Vector3(), PARTS = ['chest', 'head', 'belly', 'leg_l', 'leg_r', 'arm_l', 'arm_r'];
export const HAND = {good: {err: .1, react: .35}, poor: {err: .45, react: 1.3, support: false, boom: false}, first: {err: .4, react: 1.5, support: false, cue: .3, slow: 3}, idle: {idle: true}};

export class AutoPlayer {
  constructor(M) { this.M = M; this.on = false; this.t = 0; this.wait = .4; this.target = null; this.hold = 0; this.off = [0, 0]; this.skip = {}; this.o = {}; this.R = rng(M.seed * 31 + 5) }
  set(b, o) { this.on = !!b; this.o = {err: .06, react: .3, duck: true, support: true, ...(typeof o === 'string' ? HAND[o] : o)} }

  // ---------- 누구를 쏠까 ----------
  velOf(o) { const b = o.seat?.v || o, s = b.speed || 0; return [-Math.sin(b.yaw) * s, 0, -Math.cos(b.yaw) * s] }
  reachable(a) { const M = this.M; return a[0] > M.yr[0] && a[0] < M.yr[1] && a[1] > M.pr[0] && a[1] < M.pr[1] }
  pick() {
    const M = this.M, P = M.player, w = M.w, tube = w.kind === 'tube' || w.kind === 'naval';
    let best = null, bs = 1e9;
    const offer = (s, t) => { if ((this.skip[t.o.id] || 0) > M.t) s += 300; if (s < bs) { bs = s; best = t } };
    for (const v of M.vehicles.list) {
      if (v.side !== 'enemy' || v.dead || v.gone || (v.bailed && !tube) || (!tube && v.tank && w.ammo !== 'm33') || (!tube && v.ship)) continue;
      const d = v.pos.distanceTo(P.pos), a = M.angleTo(v.pos.x, v.pos.y + 1.2, v.pos.z);
      if (d > 1800 || !this.reachable(a)) continue;
      offer(d * .12 + Math.abs(wrapAngle(a[0] - P.yaw)) * 40 - (tube ? 500 : v.tank ? 0 : 14) + (v.stopped ? 90 : 0) + (v.vis === false ? 250 : 0) + (M.def.auto?.avoid?.includes(v.id) ? 900 : 0), {v, o: v});
    }
    if (!tube || !best) for (const a of M.actors) {
      if (a.side !== 'enemy' || !a.alive || a.safe || a.seat || (a.visible === false && !(a.speed > 2))) continue;
      if (a.def.marked != null && M.unmarked(a) && M.t - (a.shotT ?? -99) > 2.5) continue;       // 표시 없는 적은 총구가 번쩍인 뒤에만 찾아낸다
      const an = M.angleTo(a.pos.x, a.pos.y + a.mid(), a.pos.z);
      if (!this.reachable(an)) continue;
      offer(a.pos.distanceTo(P.pos) * .12 + Math.abs(wrapAngle(an[0] - P.yaw)) * 46 + a.speed * 7 - (a.special ? 60 : 0) - (a.wname === 'mg' ? 40 : 0) - (a.wname === 'sniper' ? 70 : 0) + (a.low ? 9 : 0) + (a === this.last ? 8 : 0), {a, o: a});
    }
    if (best?.a?.special || (best && this.R() < .3)) return best;
    return this.thing() || best;
  }
  // 목표에 적힌 물건(연료통, 탄약 상자, 길을 막은 트럭): 노을 하사가 알려 준 다음(auto.objAt 초), 곁에 우리 편이 없을 때 쏜다
  thing() {
    const M = this.M;
    if (M.w.kind === 'glass' || M.fightT < (M.def.auto?.objAt ?? 6)) return null;
    const C = this.o.boom === false ? null : M.chance; if (C && M.t - C.t > .8 && !C.d.dead && C.d.fuse == null && !((this.skip[C.d.id] || 0) > M.t)) { const o = M.thingOf(C.d); return {a: o, o} }     // 여럿이 모인 기름통이 먼저다
    for (const g of M.script.obj) {
      if (g.type !== 'destroy' || g.done || g.fail) continue;
      const L = g.o.ids ? g.o.ids.map(id => M.destr.find(d => d.id === id)) : M.destr.filter(d => !g.o.kind || d.kind === g.o.kind);
      let soon = 0;                                            // 이미 불이 붙은 것
      for (const d of L) {
        if (!d || d.dead) continue;
        if (d.fuse != null) { soon++; continue }
        if (g.of - g.n <= soon) break;
        const c = d.center, a = M.angleTo(c.x, c.y, c.z);
        if (!this.reachable(a) || (this.skip[d.id] || 0) > M.t || M.friendNear(c.toArray(), 14)) continue;
        const o = M.thingOf(d);
        return {a: o, o};
      }
    }
    return null;
  }
  valid(t) { const o = t.o; return t.v ? !o.dead && !o.gone : o.alive && !o.safe }
  aimPointOf(t) {
    const M = this.M, v = t.v;
    if (!v) return this.open(t.a);
    let want = M.w.kind === 'tube' ? this.weakSide(v) : /fuel/.test(v.type) ? 'fuel' : v.def.cargo ? 'cargo' : 'engine';
    if (M.w.kind !== 'tube' && M.w.kind !== 'naval') want = this.openZone(v, want);
    return this.zonePoint(v, want);
  }
  zonePoint(v, name) {
    const z = v.m.zones?.find(z => z.name === name);
    if (z) z.box.getCenter(_p); else _p.set(0, v.size[1] * (name === 'top' ? .82 : .5), 0);
    v.group.updateWorldMatrix(true, false);                    // 화면을 그리지 않는 시험에서도 차의 지금 자리를 쓴다
    return _p.applyMatrix4(v.group.matrixWorld);
  }
  // 바라던 곳(탄약, 엔진)이 언덕 턱에 가렸으면 드러난 곳을 겨눈다
  openZone(v, want) {
    if (this.zoneOf === v && this.t < this.zoneT) return this.zone;
    const P = this.M.player.pos, eye = [P.x, P.y - .045, P.z];
    this.zoneOf = v; this.zoneT = this.t + .5; this.zone = want;
    for (const k of [want, 'cargo', 'engine', 'body', 'turret', 'crew', 'top']) if ((k === want || k === 'top' || v.m.zones?.some(z => z.name === k)) && !this.M.phys.blocked(eye, this.zonePoint(v, k).toArray(), 1, .9)) { this.zone = k; break }
    return this.zone;
  }
  // 가슴이 난간이나 들보, 흙자루에 가렸으면 드러난 곳을 겨눈다(사람이 그러듯이)
  open(a) {
    const M = this.M, P = M.player.pos;
    if (a.thing) return a.point(_p);
    if (this.partOf !== a || this.t > this.partT) {
      this.partOf = a; this.partT = this.t + .25; this.part = 'chest'; const eye = [P.x, P.y - .045, P.z];
      for (const k of PARTS) if (!M.phys.blocked(eye, a.point(_p, k).toArray(), 1, .3)) { this.part = k; break }
    }
    return a.point(_p, this.part);
  }
  weakSide(v) { const P = this.M.player.pos, a = Math.abs(wrapAngle(Math.atan2(-(P.x - v.pos.x), -(P.z - v.pos.z)) - v.yaw)); return a < .75 ? 'track' : a > 2.3 ? 'rear' : 'side' }

  // ---------- 매 프레임 ----------
  update(dt) {
    const M = this.M, P = M.player, w = M.w, o = this.o;
    this.t += dt;
    if (M.phase === 'intro') { if (M.introT > 1.2) M.skipIntro(); return }
    if (o.idle || !M.canLook()) return;
    if (M.def.noFire) return this.watch(dt);
    if (this.wait > 0) { this.wait -= dt; if (!M.wantAim) M.mountedFire(false); return }
    if (o.duck && P.health < 38 && !P.wantDuck) { M.duck(true); this.wait = 2.2; return }
    if (P.wantDuck) { if (P.health > 70 || (M.fightT > (M.timeCap || 999) - 25 && P.health > 45)) M.duck(false); else { this.wait = .4; return } }
    if (o.support) for (const [i, s] of M.supports.entries()) if (s.left > 0 && s.cd <= 0 && this.t > (this.nextSup || 9) && this.trySupport(i, s)) return;
    if (w.kind === 'glass') return this.spot(dt);
    if (this.t > (this.repick || 0) || !this.target || !this.valid(this.target)) this.newTarget();
    const T = this.target;
    if (!T) { if (w.kind === 'auto') M.mountedFire(false); else if (M.wantAim) M.aimCancel(); return this.sweep(dt) }
    this.shoot(T, dt);
  }
  newTarget() {
    const old = this.target?.o, e = this.o.err / 100;
    this.target = this.pick(); this.repick = this.t + 2.4; this.hold = 0;
    if (this.target && this.target.o !== old) { this.wait = this.o.react * (.6 + .8 * this.R()); this.off = [this.R.norm() * e, this.R.norm() * e] }
  }
  shoot(T, dt) {
    const M = this.M, P = M.player, w = M.w, s = M.scope, p = this.aimPointOf(T), dist = p.distanceTo(P.pos), auto = w.kind === 'auto', e = this.o.err / 100;
    const S = solveAim(M.ammo, [P.pos.x, P.pos.y - .045, P.pos.z], p.toArray(), this.velOf(T.o), {atm: M.atm, wind: (q, t) => M.windAt(q, M.t), iter: 7});
    if (!S?.ok) { this.target = null; this.skip[T.o.id] = M.t + 3; return }
    const cue = this.o.cue && !auto && M.aimHelp() && s.k > .8 && M.state.scope.aim?.help, d = S.dir, k = 1 - Math.exp(-dt * (this.o.slow || (s.k > .6 ? 9 : 6))), ox = s.k > .4 ? s.offYaw : 0, oy = s.k > .4 ? s.offPitch : 0;
    const wob = auto ? [fbm1(this.t * .9, 3) * e * 2.4, fbm1(this.t * .8, 8) * e * 2.4] : this.off;
    const yaw = Math.atan2(-d[0], -d[2]) + wob[0], pitch = Math.asin(clamp(d[1], -1, 1)) - (auto ? 0 : M.zeroA) + wob[1];
    P.wy = clamp(P.wy + wrapAngle(yaw - ox - P.wy) * k, M.yr[0], M.yr[1]); P.wp = clamp(P.wp + (pitch - oy - P.wp) * k, M.pr[0], M.pr[1]);
    const miss = Math.hypot(wrapAngle(yaw - ox - P.yaw), pitch - oy - P.pitch);
    if (auto) return M.mountedFire(miss < Math.max(.02, 2.6 / dist) && P.heat < .92);
    if (miss < .09 && !M.wantAim && P.cycle <= 0 && P.reload <= 0 && P.mag > 0) M.aimStart();
    const id = T.o.id, giveUp = t => { this.skip[id] = M.t + t; this.target = null; M.aimCancel() };
    const A = cue && M.state.scope.aim; if (A?.box) {                                                       // 화면의 네모를 보고 그리로 끈다
      const g = M.gfx, q = 2 * Math.tan(g._fov * DEG / 2) / g.cssH; P.wy = clamp(P.yaw - ((A.box.x - g.cssW / 2) * q + wob[0]) * k * 4, M.yr[0], M.yr[1]); P.wp = clamp(P.pitch - ((A.box.y - g.cssH * (g._pp ?? .46)) * q - wob[1]) * k * 4, M.pr[0], M.pr[1]);
    }
    if (cue) {                                                                                            // 네모를 보며 조금씩 고쳐 맞춘다
      const c = Math.exp(-dt * 1.3); this.off[0] *= c; this.off[1] *= c; this.repick = Math.max(this.repick, this.t + .5);
      this.hold = M.state.scope.aim?.hot ? this.hold + dt : 0; this.look = (this.look || 0) + dt;
      if (this.hold < this.o.cue) { if (this.look > 7) { this.look = 0; giveUp(4) } return } this.look = 0;
    } else {
      if (!s.ready || !M.wantAim || miss > (T.v ? 1 : .16) / Math.max(20, dist)) { this.hold = 0; return }
      if ((this.hold += dt) < .1) return;
    }
    this.hold = 0;
    if (!T.v && T.a.visible === false) return giveUp(3);
    if (M.blockedBy()) { this.wait = .8; return giveUp(2.5) }
    M.aimRelease(); this.last = T.o; this.wait = .35 + this.o.react * .5; this.target = null; this.off = [this.R.norm() * e, this.R.norm() * e];
    if (this.lastId === id) this.same = (this.same || 0) + 1; else { this.same = 0; this.hits0 = M.tally.hits } this.lastId = id;
    if (this.same > 6 || (this.same > 2 && M.tally.hits === this.hits0)) { this.same = 0; this.hits0 = M.tally.hits; this.skip[id] = M.t + 6 }   // 거듭 빗나가면 다른 표적부터
  }
  sweep(dt) {
    const M = this.M, P = M.player, a = M.actors.find(a => a.side === 'enemy' && a.alive && !a.safe && !a.seat);
    if (a) { const n = M.angleTo(a.pos.x, a.pos.y + 1, a.pos.z); P.wy = clamp(damp(P.wy, n[0], 1.2, dt), ...M.yr); P.wp = clamp(damp(P.wp, n[1], 1.2, dt), ...M.pr) }
    else P.wy = clamp(Math.sin(this.t * .35) * (M.yr[1] - M.yr[0]) * .3 + (M.yr[0] + M.yr[1]) / 2, ...M.yr);
  }
  // 쏘지 않는 임무: 한 사람씩 조준경으로 지켜본다
  watch(dt) {
    const M = this.M, P = M.player, on = M.actors.filter(a => a.alive), fresh = on.filter(a => a.def.look && !M.tally.looks?.[a.gid]), L = fresh.length ? fresh : on;
    if (!L.length) return this.sweep(dt);
    const a = L[Math.floor(this.t / 6) % L.length], n = M.angleTo(a.pos.x, a.pos.y + 1.1, a.pos.z), q = this.t % 6;
    P.wy = clamp(damp(P.wy, n[0], 2.4, dt), ...M.yr); P.wp = clamp(damp(P.wp, n[1], 2.4, dt), ...M.pr);
    if (q > 1.3 && q < 5 && !M.wantAim) M.aimStart(); else if (q > 5 && M.wantAim) M.aimCancel();
  }
  // 적이 가장 많이 모인 곳(우리 편이 가까우면 뺀다)
  clump() {
    const M = this.M, foes = M.actors.filter(a => a.side === 'enemy' && a.alive && !a.safe);
    let best = null, bn = 0;
    for (const a of foes) {
      if (M.friendNear(a.pos.toArray(), 20) || !this.reachable(M.angleTo(a.pos.x, a.pos.y, a.pos.z))) continue;
      const n = foes.filter(b => a.pos.distanceTo(b.pos) < 13).length;
      if (n > bn) { bn = n; best = a }
    }
    return best && {a: best, n: bn};
  }
  trySupport(i, s) {
    const M = this.M, P = M.player, c = this.clump();
    if ((s.id === 'smoke' && (P.health > 55 || M.exposure < .6)) || !c || (s.id !== 'flare' && c.n < 3)) { this.nextSup = this.t + 3; return false }
    const n = M.angleTo(c.a.pos.x, c.a.pos.y, c.a.pos.z);
    P.wy = clamp(n[0], ...M.yr); P.wp = clamp(n[1], ...M.pr);
    if (Math.hypot(wrapAngle(P.yaw - n[0]), P.pitch - n[1]) < .02) { M.support(i); this.nextSup = this.t + 12; this.wait = .5 } else this.wait = .05;
    return true;
  }
  // 포병 관측: 탈것이나 모인 곳을 쌍안경 가운데에 두고 찍는다. 움직이면 앞쪽을 찍는다.
  spot(dt) {
    const M = this.M, P = M.player, v = M.vehicles.list.find(v => v.side === 'enemy' && !v.dead && !v.gone), t = v || this.clump()?.a;
    if (!t) return this.sweep(dt);
    const u = this.velOf(t), T = M.def.obs?.flight || 5.5, n = M.angleTo(t.pos.x + u[0] * T, t.pos.y, t.pos.z + u[2] * T), k = Math.min(1, dt * 5);
    P.wy = clamp(P.wy + wrapAngle(n[0] + this.off[0] - P.wy) * k, ...M.yr); P.wp = clamp(P.wp + (n[1] + this.off[1] * .3 - P.wp) * k, ...M.pr);
    if (!M.wantAim) M.aimStart();
    if (M.scope.ready && Math.hypot(wrapAngle(P.yaw - n[0] - this.off[0]), P.pitch - n[1] - this.off[1] * .3) < .006 && (!M.obs || M.obs.phase === 'mark') && M.mark()) this.wait = this.o.react;
  }
}
