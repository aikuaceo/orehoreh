// 탈것: 길을 따라 달리며 앞뒤·좌우 용수철로 출렁이고, 맞은 구역(앞·옆·뒤·궤도·포탑·엔진·연료·짐·승무원)에 따라 다르게 부서진다.
// 열차는 앞차(기관차)를 따라 이어진 칸으로 움직이고, 참매가 그 위에 탈 수도 있다(ride).
import * as THREE from 'three';
import {clamp, damp, dampAngle, wrapAngle, Spring} from './util.js';
import {L} from './physics.js';

// 지붕 없는 배: 뱃전과 바닥만 총알을 막는다. 상자 하나로 두면 안에 탄 사람이 보이지 않는 벽에 가려 하나도 맞지 않는다. [반크기, 가운데] (배 기준 m)
const OPEN = {
  fishing_boat: [[[.1, .35, 3.6], [-1.2, .25, .6]], [[.1, .35, 3.6], [1.2, .25, .6]], [[1, .52, .95], [0, .42, -3.95]], [[1.1, .16, 3.6], [0, .06, .6]]],
  raft: [[[1.6, .4, 2.8], [0, .1, 0]], [[.4, .45, .3], [0, .75, 2.4]]],
  landing_craft: [[[.2, .7, 5.1], [-1.6, .4, .3]], [[.2, .7, 5.1], [1.6, .4, .3]], [[1.1, 1, .3], [0, .9, -5.1]], [[1.3, .76, .8], [0, .3, 4.5]], [[1.4, .12, 4.9], [0, -.05, .3]]],
}, WOOD = /^(fishing_boat|raft)/;
const TANK = /^(t34|su76|m4a3e8|m26|m46|m24)/, SHIP = /steamer|pc701|boat|lst|freighter|landing|^raft/, RAIL = /loco|_car$/, PLANE = /^(f51|f4u|c47|c119|l5|h13)/;
const HP = {tank: 100, ship: 300, soft: 60};
const _v = new THREE.Vector3(), _n = new THREE.Vector3(), _m = new THREE.Matrix4(), _e = new THREE.Euler(), _ray = new THREE.Ray();

export class Vehicles {
  constructor(M, create) { this.M = M; this.create = create; this.list = []; this.ridden = null }
  get(id) { return this.list.find(v => v.id === id) }

  // ---------- 세우기 ----------
  make(type) { return this.create(type, {THREE, quality: this.M.quality, snow: this.M.winter ? .8 : 0}) }
  // 모형을 읽는 사이에 임무를 떠났으면(물리 세계가 이미 닫힘) 세우지 않고 null
  async spawn(def) { const m = await this.make(def.type); if (this.M.dead) { m.dispose?.(); return null } return this.place(m, def) }
  // 싸우는 중에 나올 탈것의 모형을 미리 읽어 둔다(나오는 순간 멈칫하거나 늦지 않게)
  warm(types) { return Promise.all([...new Set(types)].map(t => this.make(t).then(m => m.dispose?.(), () => {}))) }
  place(model, def) {
    const M = this.M, path = def.path ? M.pathOf(def.path) : null, tank = TANK.test(def.type), ship = SHIP.test(def.type), hp = def.hp || (tank ? HP.tank : ship ? HP.ship : HP.soft);
    const v = {
      id: def.id || def.type + this.list.length, def, type: def.type, m: model, group: model.group, label: def.label, side: def.side || 'enemy', count: def.count !== false, special: def.special,
      tank, ship, rail: RAIL.test(def.type), plane: PLANE.test(def.type), size: model.size || [2.4, 2.2, 5.5],
      path, s: def.from != null && path ? def.from * path.len : def.s || 0, off: def.off || 0, speed: 0, want: def.speed ?? 6, mobil: 1, start: def.at || 0, pos: new THREE.Vector3(), yaw: def.yaw || 0,
      hp, hp0: hp, hits: 0, dead: false, gone: false, bailed: false, crew: [], debris: [], fuse: null, smoke: 0, t: 0, gunT: 3 + M.R() * 3, turretYaw: 0, gunPitch: 0,
      pitch: new Spring(38, 7), roll: new Spring(38, 6.5), heave: new Spring(70, 9),
    };
    if (def.pos) { const p = def.pos; v.pos.set(p[0], p.length > 2 ? p[1] : M.env.heightAt(p[0], p[1]), p.length > 2 ? p[2] : p[1]) }
    else if (path) { const p = path.at(v.s, v.off); v.yaw = Math.atan2(-p[2], -p[3]); v.pos.set(p[0], M.env.heightAt(p[0], p[1]), p[1]) }
    if (def.y != null) v.pos.y = def.y;
    M.scene.add(v.group);
    const [w, h, l] = v.size;
    const B = OPEN[def.type] || [[[w * .46, h * .42, l * .48], [0, h * .46, 0]]];
    v.kin = M.phys.addKinematic(...B[0], {vehicle: v, material: WOOD.test(def.type) ? 'wood' : tank || ship ? 'steel' : 'tin'}, B.slice(1));
    this.list.push(v); this.pose(v, 0); v.group.updateMatrixWorld(true);
    return v;
  }
  // 조용히 사라진다(길 끝에 닿은 아군 차)
  vanish(v) { if (v.gone) return; v.gone = true; v.snd?.stop(.5); v.kin?.remove(); v.kin = null; v.group.removeFromParent(); for (const a of v.crew) a.leave() }
  // 되감기: 그때 멀쩡했는데 지금 부서진 차는 새로 만들고, 그때 없던 차는 치운다
  async restore(saved, keys) {
    const M = this.M;
    for (const v of [...this.list]) if (!saved.some(s => s.v === v)) this.remove(v);
    for (const s of saved) {
      let v = s.v;
      if (s.dead) { if (!v.gone) v.burn = M.fx.fire(this.burnAt(v), {size: 1.7, life: 80}); continue }
      if (v.dead || v.gone) {
        const ridden = this.ridden?.v === v;
        this.remove(v); v = await this.spawn(s.def); if (!v) return; s.v = v;
        if (ridden) this.ridden.v = v;
      }
      v.crew = []; Object.assign(v, s.st, {fuse: null, dead: false});
      if (v.path) { const p = v.path.at(v.s, v.off); v.pos.x = p[0]; v.pos.z = p[1] }
      v.sink = v.list = 0; this.pose(v, 0); v.group.updateMatrixWorld(true);
    }
  }
  remove(v) {
    const i = this.list.indexOf(v);
    if (i >= 0) this.list.splice(i, 1);
    v.gone = true; v.snd?.stop(.1); v.kin?.remove(); v.kin = null; v.group.removeFromParent();
    for (const o of v.debris) o.removeFromParent();
    v.m.dispose?.();
  }

  // ---------- 자세 ---------- 네 바퀴 자리의 땅 높이로 앞뒤·좌우 기울기를 정하고 용수철로 따라간다
  pose(v, dt) {
    const M = this.M, g = v.group;
    if (v.ship) {
      const t = M.t, sea = M.env.seaAt;
      if (sea) {
        // 진짜 물결 위에 얹는다: 뱃머리·배꼬리·양옆의 물 높이로 자세를 정한다. 작은 물결은 배가 길어서 저절로 지워진다
        const l = v.size[2] * .36, w = v.size[0] * .45, c = Math.cos(v.yaw), s = Math.sin(v.yaw), H = (x, z) => sea(v.pos.x + c * x + s * z, v.pos.z - s * x + c * z);
        const f = H(0, -l), b = H(0, l), L = H(-w, 0), R = H(w, 0);
        v.pitch.to = Math.atan2(f - b, 2 * l) * .8; v.roll.to = Math.atan2(R - L, 2 * w) * .4 + (v.list || 0);
        v.pos.y = (v.def.y ?? 0) + (f + b + L + R) / 4 * .8 - (v.sink || 0);
      } else {
        v.pitch.to = Math.sin(t * .7 + v.pos.x) * .02; v.roll.to = Math.sin(t * .53 + 1) * .035 + (v.list || 0);
        v.pos.y = (v.def.y ?? M.waterAt(v.pos.x, v.pos.z) ?? 0) + Math.sin(t * .8) * .25 - (v.sink || 0);
      }
    } else {
      const [w, , l] = v.size, c = Math.cos(v.yaw), s = Math.sin(v.yaw), deck = ds => v.path && v.def.y == null ? v.path.at(v.s + ds)[4] : null;
      // 바퀴마다 제 자리의 높이: 다리 위(길에 높이가 있는 곳)면 다리 바닥, 아니면 땅. 다리에 막 올라설 때 앞바퀴가 골짜기 바닥으로 꺼지지 않는다
      const H = (x, z) => deck(-z) ?? M.env.heightAt(v.pos.x + c * x + s * z, v.pos.z - s * x + c * z), f = H(0, -l * .36), b = H(0, l * .36), L = H(-w * .4, 0), R = H(w * .4, 0), y = v.def.y ?? (f + b + L + R) / 4;
      v.pos.y = dt ? damp(v.pos.y, y, 14, dt) : y; v.pitch.to = Math.atan2(f - b, l * .72); v.roll.to = Math.atan2(R - L, w * .8);
      if (!dt) { v.pitch.set(v.pitch.to); v.roll.set(v.roll.to) }
    }
    v.pitch.update(dt); v.roll.update(dt); v.heave.update(dt);
    g.position.copy(v.pos); g.position.y += v.heave.x; g.quaternion.setFromEuler(_e.set(v.pitch.x, v.yaw, -v.roll.x, 'YXZ'));
    v.kin?.move(g.position, g.quaternion);
  }

  // ---------- 매 프레임 ----------
  update(dt) {
    for (const v of this.list) {
      if (v.gone) continue;
      v.t += dt;
      if (v.dead) { this.updateDead(v, dt); continue }
      const lead = v.def.follow && this.get(v.def.follow);
      if (lead && lead.path) this.trail(v, lead, dt); else if (v.path) this.drive(v, dt); else v.speed = 0;
      this.pose(v, dt);
      if (v.tank || v.def.gun) this.gunnery(v, dt);
      if (v.def.mg) this.deckGuns(v, dt);
      if (v.smoke > 0) this.engineSmoke(v, dt);
      if (v.fuse != null && (v.fuse -= dt) <= 0) this.destroy(v, 'fuel');
      // 포를 다루던 무리(crewGroup)가 모두 쓰러지거나 물러나면 포가 조용해진다
      const cg = v.def.crewGroup;
      if (cg && !v.bailed && !v.dead && (v.cgT = (v.cgT || 0) - dt) <= 0) { v.cgT = .4; if (this.M.spawned[cg] && !this.M.actors.some(a => a.gid === cg && a.alive && !a.safe)) this.stop(v) }
      this.sound(v, dt);
    }
  }
  drive(v, dt) {
    const M = this.M, P = v.path;
    let want = M.fightT < v.start ? 0 : v.want * v.mobil * (v.side === 'enemy' ? M.easing.foot : 1);
    if (v.def.stopAt != null) { const d = v.def.stopAt * P.len - v.s; if (d < 14) want = Math.min(want, Math.max(0, d * .45)); if (d < .6) want = 0 }
    // 앞차와 부딪히지 않게(부서진 차가 길을 막으면 적의 뒤차는 선다)
    let wreck = null;
    for (const o of this.list) {
      if (o === v || o.gone || o.path !== P || o.def.follow) continue;
      const d = o.s - v.s, room = v.size[2] * .5 + o.size[2] * .5;
      if (o.dead && v.side === 'ally' && !v.rail && !v.ship) { if (d > -room - 1 && d < room + 15 && (!wreck || d < wreck.d)) wreck = {o, d, room}; continue }
      if (d > 0 && d < room + 5 && Math.abs(o.off - v.off) < 2.4) want = Math.min(want, Math.max(0, o.speed - 1 + (d - room - 2) * .6));
    }
    if (want > .1 || v.speed > .3) this.dodge(v, wreck, dt);   // 서 있으라는 차는 옆으로 미끄러지지 않는다
    if (wreck) want = Math.min(want, Math.abs(wreck.o.off - v.off) > 2.3 ? 4 : Math.max(.6, (wreck.d - wreck.room) * .55));
    const v0 = v.speed, yaw0 = v.yaw, acc = v.tank ? 1.6 : v.rail || v.ship ? .7 : 2.4;
    v.speed += clamp(want - v.speed, -acc * 2.2 * dt, acc * dt); v.s = Math.min(P.len, v.s + v.speed * dt);
    this.onPath(v, v.tank ? 3 : 4.5, dt);
    const a = (v.speed - v0) / Math.max(dt, 1e-4), turn = wrapAngle(v.yaw - yaw0) / Math.max(dt, 1e-4);
    v.pitch.v += a * .035 * dt * 6; v.roll.v += turn * v.speed * .012 * dt * 10;
    if (v.speed > 1 && !v.ship) {
      const rough = v.rail ? .25 : 1;
      v.heave.v += (M.R() - .5) * v.speed * .05 * rough; v.pitch.v += (M.R() - .5) * v.speed * .012 * rough;
      if (!v.rail && (v.dustT = (v.dustT || 0) - dt) <= 0) { v.dustT = .16; _v.set((M.R() - .5) * v.size[0], .1, v.size[2] * .45).applyQuaternion(v.group.quaternion).add(v.pos); M.fx.dust([_v.x, _v.y, _v.z], .7 + v.speed * .05) }
    }
    v.m.drive?.(v.speed, turn * .4, dt);
    if (P.len - v.s < 1 && !v.arrived) { v.arrived = true; M.onArrive(v) }
  }
  // 우리 차는 길을 막은 부서진 차를 비켜 가고, 지나면 제 줄로 돌아온다. 그래서 한 대를 잃어도 나머지는 지나갈 수 있다
  dodge(v, wreck, dt) {
    v.dodged ??= 0;
    const to = wreck ? wreck.o.off + (v.dodgeSide ||= v.off < wreck.o.off || (v.off === wreck.o.off && v.def.pass === 'left') ? -1 : 1) * 2.75 - v.off : -v.dodged;
    if (!wreck && Math.abs(to) < .01) { v.dodgeSide = 0; return }
    const k = clamp(to, -1, 1) * Math.min(1.3, .2 + v.speed * .35) * dt; v.off += k; v.dodged += k;
  }
  onPath(v, rate, dt) {
    const p = v.path.at(v.s, v.off), q = v.path.at(v.s + v.size[2] * .5, v.off);
    v.pos.x = p[0]; v.pos.z = p[1]; v.yaw = dampAngle(v.yaw, Math.atan2(-(q[0] - p[0] || p[2]), -(q[1] - p[1] || p[3])), rate, dt);
  }
  // 이어진 칸: 앞차보다 gap(m) 뒤를 같은 빠르기로 따라간다
  trail(v, lead, dt) {
    v.path = lead.path; v.off = lead.off; v.s = lead.s - (v.def.gap ?? 12); v.speed = lead.dead ? 0 : lead.speed;
    if (v.speed > .5) { v.heave.v += (this.M.R() - .5) * v.speed * .02; v.roll.v += (this.M.R() - .5) * v.speed * .006 }
    this.onPath(v, 8, dt); v.m.drive?.(v.speed, 0, dt);
    if (lead.arrived && !v.arrived) { v.arrived = true; this.M.onArrive(v) }
  }
  engineSmoke(v, dt) {
    if ((v.smT = (v.smT || 0) - dt) > 0) return;
    v.smT = .22;
    const z = v.m.zones.find(z => z.name === 'engine');
    if (z) z.box.getCenter(_v); else _v.set(0, 1.4, -v.size[2] * .35);
    _v.applyMatrix4(v.group.matrixWorld);
    this.M.fx.smoke([_v.x, _v.y + .3, _v.z], {size: .7 * v.smoke, dark: .7, life: 2.6});
  }
  sound(v) {
    const M = this.M;
    if (!v.snd && v.speed > .5 && !v.plane && !WOOD.test(v.type) && (!v.rail || /loco/.test(v.type))) v.snd = M.audio.loop(v.tank ? 'tank_engine' : v.rail ? 'train_run' : 'truck_engine', {vol: 0});   // 노 젓는 배와 뗏목에는 엔진이 없고, 열차는 기관차 하나만 소리를 낸다
    if (!v.snd) return;
    const d = v.pos.distanceTo(M.player.pos);
    v.snd.vol?.(clamp(1 - d / 320) * .55 * clamp(.3 + v.speed / 6)); v.snd.pan?.(M.panOf(v.pos)); v.snd.rate?.(.8 + v.speed * .04);
  }

  // ---------- 참매가 타고 있는 차 ---------- ride = {vehicle, eye:[x,y,z] 차 기준, yaw 차 기준 보는 방향}
  board(ride) {
    const v = this.get(ride.vehicle);
    if (!v) return console.warn('[임무] ride.vehicle 을 찾지 못했습니다', ride.vehicle);
    const P = this.M.player, yr = ride.yawRange || [-1.2, 1.2], y = ride.yaw || 0;
    this.ridden = {v, eye: new THREE.Vector3(...(ride.eye || [0, 2.4, 0])), yaw0: v.yaw, sway: ride.sway, dp: 0, roll: 0};
    P.yaw = P.wy = v.yaw + y; this.M.yr = [P.wy + yr[0], P.wy + yr[1]];
    this.carry(P); P.pos.copy(this.M.eye0);
  }
  carry(P) {
    const r = this.ridden, v = r.v, M = this.M, d = wrapAngle(v.yaw - r.yaw0);
    v.group.updateMatrixWorld(true); M.eye0.copy(r.eye).applyMatrix4(v.group.matrixWorld);
    if (d) { r.yaw0 = v.yaw; P.yaw += d; P.wy += d; M.yr[0] += d; M.yr[1] += d }
    if (r.sway) this.swell(r.sway, r);
  }
  // 물결에 얹힌 배: 눈길도 천천히 오르내리고 기운다. w = {pitch, roll, period}, r = 지금까지 얹은 값
  // 장소가 갑판의 흔들림(env.swell)을 주면 그것을 그대로 따른다. w = {hip, aim} 은 맨눈·조준경에서 따르는 정도(갑판도 똑같이 움직인다)
  swell(w, r) {
    const M = this.M, P = M.player, E = M.env, deck = E.swell && w.pitch == null;
    let p, roll;
    if (deck) {
      const s = E.swell(M.t), a = M.scope.k, k = (w.hip ?? .5) * (1 - a) + (w.aim ?? .2) * a, c = Math.cos(P.yaw), n = Math.sin(P.yaw);
      E.setRock?.(k); p = k * (s.pitch * c + s.roll * n); roll = k * (s.pitch * n - s.roll * c); r.lift = k * s.y * .25;
    } else {
      const t = M.t * 6.283 / (w.period || 5);
      p = (w.pitch ?? .012) * (Math.sin(t) + .35 * Math.sin(t * 1.73 + 1)); roll = (w.roll ?? .02) * Math.sin(t * .81 + .6);
    }
    const q = p - r.dp;
    r.dp = p; r.roll = roll; P.pitch += q; P.wp += q; M.pr[0] += q; M.pr[1] += q;
  }

  // ---------- 전차포와 차에 단 기관총 ---------- 가까운 아군이나 아군 차, 때때로 참매 쪽을 노린다
  gunnery(v, dt) {
    const M = this.M, foe = v.side === 'enemy';
    if (M.phase === 'intro' || v.bailed && !v.tank || v.def.gun === false) return;
    let t = null, bd = 1e9;
    const near = (o, k = 1) => { const d = o.pos.distanceTo(v.pos) * k; if (d < bd) { bd = d; t = o.pos } };
    if (foe) {
      if (M.exposure < .3 && !v.def.hot && !M.allyTargets.length) return;
      for (const a of M.allyTargets) if (a.alive) near(a);
      for (const o of this.list) if (o.side === 'ally' && !o.dead && !o.gone && !o.hidden) near(o, .85);
      if (!t || (M.exposure > .6 && M.R() < .004)) t = M.player.pos;
    } else {
      // 우리 전차는 참매가 맡은 표적(특별한 적과 포)을 쏘지 않는다: 먼지로 가리지도, 대신 풀지도 않게
      for (const o of this.list) if (o.side === 'enemy' && !o.dead && !o.gone && !o.special) near(o, .6);
      for (const a of M.enemyTargets) if (!M.mineOnly(a)) near(a);
      if (!t) return;
    }
    const yaw = wrapAngle(Math.atan2(-(t.x - v.pos.x), -(t.z - v.pos.z)) - v.yaw), d = Math.hypot(t.x - v.pos.x, t.z - v.pos.z);
    v.turretYaw += clamp(wrapAngle(yaw - v.turretYaw), -.42 * dt, .42 * dt);
    v.gunPitch = damp(v.gunPitch, clamp(Math.atan2(t.y - v.pos.y - 1.9, d) + d * .00003, -.08, .3), 2, dt);
    if (v.turretOut) return;
    v.m.aim?.(v.turretYaw, v.gunPitch);
    if (Math.abs(wrapAngle(yaw - v.turretYaw)) < .03 && (v.gunT -= dt) <= 0) { v.gunT = (v.def.reload || 7) + M.R() * 3; this.fireGun(v, t) }
  }
  fireGun(v, t) {
    const M = this.M, R = M.R, mz = v.m.muzzle || v.group;
    mz.updateWorldMatrix(true, false); _v.setFromMatrixPosition(mz.matrixWorld);
    const f = _v.toArray(), dx = t.x - f[0], dy = t.y - f[1], dz = t.z - f[2], D = Math.hypot(dx, dy, dz) || 1, err = 2.2 + D * .012, me = t === M.player.pos;
    M.fx.muzzle(f, [dx / D, dy / D, dz / D], 4.5); M.fx.dust([f[0], v.pos.y, f[2]], 3); v.pitch.kick(.55); v.m.fire?.();
    M.audio.sfx('tank_gun', {vol: .9, dist: clamp(D / 600), delay: Math.min(.8, v.pos.distanceTo(M.player.pos) / 343 * .7), pan: M.panOf(v.pos)});
    M.fx.tracer(f, [dx / D, dy / D, dz / D], {speed: 600, color: v.side === 'enemy' ? 'su' : 'us', life: D / 600});
    const hit = [t.x + (R() - .5) * err * 2, 0, t.z + (R() - .5) * err * 2 + (me ? -6 - R() * 7 : 0)];
    hit[1] = M.surfaceAt(hit[0], hit[2]);
    M.after(D / 640, () => M.explode(hit, {size: 1.1, kind: M.wetAt(hit) ? 'water' : 'he', by: v.side === 'enemy' ? 'enemy' : 'ally'}));
  }
  // 배나 차에 단 중기관총(mg: 몇 정): 몇 초마다 예광탄 한 줄기를 참매나 우리 배 쪽으로 보낸다. 대개 스쳐 지나간다.
  deckGuns(v, dt) {
    const M = this.M, R = M.R, foe = v.side === 'enemy', P = M.player;
    if (M.phase === 'intro' || M.phase === 'end' || v.bailed || (foe && !v.def.hot && M.exposure < .3) || (v.mgT = (v.mgT ?? 1.5 + R() * 2) - dt) > 0) return;
    if (!v.mgN) {
      const t = this.list.find(o => o.side !== v.side && !o.dead && !o.gone && !o.hidden);
      v.mgN = 6 + R.int(0, 7); v.mgZ = (R() < .6 ? .3 : -.28) * v.size[2]; v.mgAim = foe && (!t || R() < .6) ? null : t; if (!foe && !t) { v.mgN = 0; v.mgT = 2; return }
    }
    v.mgN--; v.mgT = v.mgN ? .115 : (1.5 + R() * 2.4) / v.def.mg;
    const f = v.group.localToWorld(_v.set((R() - .5) * v.size[0] * .3, v.size[1] * .6, v.mgZ)).toArray(), o = v.mgAim, to = o ? [o.pos.x, o.pos.y + o.size[1] * .5, o.pos.z] : [P.pos.x, P.pos.y, P.pos.z];
    const D = Math.hypot(to[0] - f[0], to[1] - f[1], to[2] - f[2]), e = 1.2 + D * .008, m = [(R() - .5) * e * 2, (R() - .3) * e, (R() - .5) * e], n = _n.set(to[0] + m[0] - f[0], to[1] + m[1] - f[1], to[2] + m[2] - f[2]).normalize().toArray();
    if (v.mgN % 2 === 0) M.fx.tracer(f, n, {speed: 480, color: foe ? 'su' : 'us', life: Math.min(2, (D + 30) / 480)});
    M.fx.muzzle(f, n, 1.3, {light: 0, smoke: false});
    M.audio.sfx('mg50', {vol: .5, dist: clamp(D / 900), pan: M.panOf(v.pos), delay: Math.min(1, D / 343)});
    if (o || !foe) return;
    M.after(D / 480, () => {
      if (M.phase === 'end') return;
      const near = Math.hypot(m[0], m[1]);
      if (R() < .05 * M.diff.acc * (M.def.enemyAcc ?? 1) && P.duck < .55) return M.hurt(5 * M.diff.dmg, [f[0], f[2]]);
      if (near < 3) M.audio.sfx('bullet_flyby', {vol: clamp(1 - near * .25, .2, 1), pan: clamp(m[0], -1, 1)});
      if (near < 1.4) { M.scope.flinch = Math.max(M.scope.flinch, .4); M.fx.nearMiss?.([P.pos.x + m[0], P.pos.y + m[1], P.pos.z], n, clamp(1.4 - near)) }
    });
  }

  // ---------- 맞음 ---------- 소총·기관총탄. 돌려주는 값 {zone, stop: 탄이 멈추는가, material}
  bulletHit(v, r, at, d) {
    const M = this.M, big = r.ammo.cal > 12, zone = this.zoneAt(v, at, d)?.name || 'body', mine = r.owner === 'player';
    v.hits++; v.heave.kick(.05);
    if (v.tank) { M.onArmor(v, at, zone, false); if (big && /track|rear|engine/.test(zone)) this.damage(v, 3.5, zone, null, null, r.owner); return {zone, stop: true, material: 'steel'} }
    if (v.ship) { this.damage(v, big ? 1.2 : .2, zone, null, null, r.owner); return {zone, stop: true, material: WOOD.test(v.type) ? 'wood' : 'steel'} }
    if (v.side !== 'enemy' && mine) return {zone, stop: true, material: 'tin'};
    const load = v.def.cargo || '';
    if (zone === 'fuel' || (zone === 'cargo' && /ammo|fuel/.test(load))) {
      // 연료·탄약: 첫 발에 불이 붙고, 둘째 발이나 예광탄·큰 탄이면 바로 터진다
      v.fuelHits = (v.fuelHits || 0) + 1;
      if (v.fuelHits >= 2 || big || r.ammo.tracer) v.fuse = Math.min(v.fuse ?? 9, .12); else { v.fuse ??= 2.6 + M.R(); M.lightFire(v, at) }
      M.emit('fuel', {id: v.id});
    } else if (zone === 'engine') { v.smoke = Math.min(1, v.smoke + .5); v.mobil = Math.max(0, v.mobil - .5); if (v.mobil <= 0) this.stop(v) }
    else if (zone === 'track' || zone === 'wheel') v.mobil *= .6;
    this.damage(v, r.round.energy / 900 * (big ? 2.4 : 1), zone, null, null, r.owner);
    return {zone, stop: false};
  }
  zoneAt(v, at, d) {
    v.group.updateWorldMatrix(true, false); _m.copy(v.group.matrixWorld).invert();
    _ray.origin.set(at[0] - d[0] * .8, at[1] - d[1] * .8, at[2] - d[2] * .8).applyMatrix4(_m); _ray.direction.set(...d).transformDirection(_m);
    let best = null, bd = 1e9;
    for (const z of v.m.zones) {
      const p = _ray.intersectBox(z.box, _v);
      if (!p) continue;
      const D = p.distanceTo(_ray.origin) - (z.name === 'turret' || z.name === 'fuel' ? .05 : 0);
      if (D < bd) { bd = D; best = z; best._n = boxNormal(z.box, p) }
    }
    return best;
  }
  // 이 방향으로 날아온 대전차탄이 값을 하는가: 궤도면 끊기고, 다른 곳은 넉넉히 뚫려야 한다(가장 약하게 터져도)
  pierces(v, at, d) {
    const z = this.zoneAt(v, at, d); if (!z) return false; if (z.name === 'track') return true;
    let cos = 1; if (z._n) { _n.copy(z._n).transformDirection(v.group.matrixWorld); cos = Math.max(.05, Math.abs(_n.x * d[0] + _n.y * d[1] + _n.z * d[2])) }
    return (this.M.ammo?.heat || 60) * .86 > (z.armor ?? 40) / cos * (z.name === 'front' ? 1.9 : 1);
  }
  // 대전차탄으로 노릴 자리: 눈에서 보아 뚫리는 곳 가운데 가장 넓게 보이는 것(구역의 번호). 없으면 -1. 고른 곳은 막히기 전까지 바꾸지 않는다
  weakSpot(v, eye, keep = -1) {
    v.group.updateWorldMatrix(true, false); let best = -1, B = 0; const Z = v.m.zones;
    for (let i = 0; i < Z.length; i++) {
      const z = Z[i]; if (!/side|engine|rear|track/.test(z.name)) continue;
      z.box.getCenter(_v).applyMatrix4(v.group.matrixWorld); const c = [_v.x, _v.y, _v.z], D = Math.hypot(c[0] - eye[0], c[1] - eye[1], c[2] - eye[2]), d = [(c[0] - eye[0]) / D, (c[1] - eye[1]) / D, (c[2] - eye[2]) / D];
      const at = [c[0] - d[0] * 6, c[1] - d[1] * 6, c[2] - d[2] * 6]; if (!this.pierces(v, at, d) || this.M.phys.blocked(eye, c, L.STATIC, 1.6)) continue;
      const s = Math.sin(v.yaw), k = Math.cos(v.yaw), f = Math.abs(d[0] * s + d[2] * k), g = Math.abs(d[0] * k - d[2] * s), w = (z.box.max.x - z.box.min.x) * f + (z.box.max.z - z.box.min.z) * g, a = w * (z.box.max.y - z.box.min.y) * (i === keep ? 2.2 : 1);
      if (a > B) { B = a; best = i }
    }
    return best;
  }
  // 대전차탄: 관통력(mm)과 장갑 두께, 맞은 각도로 정한다. 정면에 얕게 맞은 로켓은 튕긴다.
  heatHit(v, r, at, d) {
    const M = this.M, z = this.zoneAt(v, at, d), zone = z?.name || 'side';
    let cos = 1;
    if (z?._n) { _n.copy(z._n).transformDirection(v.group.matrixWorld); cos = Math.max(.05, Math.abs(_n.x * d[0] + _n.y * d[1] + _n.z * d[2])) }
    const thick = (z?.armor ?? 40) / cos * (zone === 'front' ? 1.9 : 1), pen = (r.ammo.heat || 60) * (.85 + .3 * M.R());
    if (!v.tank) { this.destroy(v, 'hit'); return {zone, pen: true} }
    if (zone === 'track') { v.mobil = 0; if (!v.stopped) { v.stopped = true; M.onVehicle(v, 'track') } this.damage(v, 35, zone, at, d); M.onArmor(v, at, zone, true); M.emit('hit', {part: 'track', dist: Math.round(v.pos.distanceTo(M.player.pos)), time: +r.round.t.toFixed(1), chain: 1, special: false, kind: 'stopped', text: '궤도가 끊어졌습니다', id: v.id}); return {zone, pen: true} }
    if (pen > thick) { this.damage(v, /rear|engine|side/.test(zone) ? 120 : zone === 'turret' ? 85 : 70, zone, at, d); if (!v.dead) M.emit('hit', {part: zone, dist: Math.round(v.pos.distanceTo(M.player.pos)), time: +r.round.t.toFixed(1), chain: 1, special: false, kind: 'armor', text: '장갑을 뚫었습니다', id: v.id}); return {zone, pen: true} }
    M.onArmor(v, at, zone, false);
    return {zone, pen: false, bounce: zone === 'front' || cos < .4};
  }
  // by = 누가 맞혔나('player' 'ally' 'enemy' 'none'). 마지막에 맞힌 쪽의 몫이 된다(onVehicle, explode)
  damage(v, n, zone, at, d, by = 'player') {
    if (v.dead || v.def.untouchable) return;
    if (n > 0) v.by = by;
    v.hp -= n;
    if (v.tank && v.hp < 55) v.smoke = Math.max(v.smoke, .6);
    if (v.hp <= 0) this.destroy(v, zone, at, d);
  }
  // 멈춰 선 차에서 병사들이 뛰어내린다
  stop(v) {
    v.want = 0; v.mobil = 0;
    if (v.bailed || v.def.wreck) return;                       // wreck: 멈추는 것으로는 모자라고 터져야 하는 차
    v.bailed = true;
    for (const a of v.crew) if (a.alive && a.seat) this.M.after(.4 + this.M.R() * 1.4, () => { if (a.alive && a.seat) { a.leaveSeat(); a.startle('near', null, .1) } });
    this.M.onVehicle(v, 'stop');
  }

  // ---------- 부서짐 ---------- 폭발, 떨어져 나가는 조각(포탑·바퀴·문), 가벼운 차는 떠올라 구른다
  destroy(v, why = 'hit') {
    if (v.dead) return;
    const M = this.M, R = M.R, load = v.def.cargo || '', fuel = /fuel/.test(v.type) || /fuel|ammo/.test(load), size = v.ship ? 2.4 : v.tank ? 1.5 : fuel ? 2.3 : 1.35;
    v.dead = true; v.t = 0; v.snd?.stop(.3); v.kin?.remove(); v.kin = null; let crew = 0;
    for (const a of v.crew) {
      if (!a.alive || !a.seat) continue;
      if (v.side !== 'enemy') { a.leaveSeat(); a.ai = 'hold'; continue }          // 우리 운전병은 뛰어내린다
      crew++; a.seat = null; a.pos.copy(v.pos).add(_v.set((R() - .5) * 3, 1.4, (R() - .5) * 3)); a.c.group.position.copy(a.pos);
      M.kill(a, {part: 'chest', point: a.pos.toArray(), dir: [R() - .5, 1, R() - .5], why: 'blast', force: 90});
    }
    M.onVehicle(v, 'destroy', why);
    M.explode([v.pos.x, v.pos.y + 1, v.pos.z], {size, kind: fuel ? (load === 'ammo' ? 'ammo' : 'fuel') : 'he', by: v.side !== 'enemy' ? 'enemy' : !v.by || v.by === 'player' ? 'player' : v.by === 'ally' ? 'ally' : 'none', src: v, more: crew});
    if (v.ship) { v.sinkT = 0; M.fx.fire([v.pos.x, v.pos.y + v.size[1] * .4, v.pos.z], {size: 4, life: 60}); return }
    const parts = v.m.wreck?.() || [];
    v.group.updateMatrixWorld(true);
    for (const o of parts) this.throwPart(v, o);
    if (!v.tank && !v.rail) {
      const [w, h, l] = v.size, f = v.speed * .5;
      v.body = M.phys.add(v.group, {shape: {box: [w * .45, h * .36, l * .46]}, offset: [0, h * .42, 0], mass: v.m.mass || 3500, vel: [-Math.sin(v.yaw) * f, fuel ? 6.2 : 3.6, -Math.cos(v.yaw) * f], friction: .9, rest: .05, life: 1e9, keep: true, fade: 0, material: 'metal', angDamp: .5, linDamp: .1,
        ang: [(R() - .5) * 1.6, (R() - .5) * 1.4, (R() < .5 ? -1 : 1) * (1.6 + R() * 1.8)]});
      v.body.keepObj = true;
    }
    v.burn = M.fx.fire(this.burnAt(v), {size: v.tank ? 1.9 : 1.7, life: 80});
  }
  throwPart(v, o) {
    const M = this.M, R = M.R;
    o.updateWorldMatrix(true, true);
    const box = new THREE.Box3().setFromObject(o), s = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
    M.scene.attach(o); v.debris.push(o);
    const wheel = Math.abs(s.y - s.z) < .15 * s.y && s.x < s.y * .8, big = o === v.m.parts?.turret, off = o.worldToLocal(c.clone());
    if (big) v.turretOut = true;
    M.phys.add(o, {
      shape: wheel ? {cyl: [s.x / 2, s.y / 2], rot: [0, 0, .7071, .7071]} : {box: [Math.max(.05, s.x / 2), Math.max(.05, s.y / 2), Math.max(.05, s.z / 2)]}, offset: off.toArray(), mass: big ? 900 : wheel ? 55 : 40,
      vel: [(c.x - v.pos.x) * 2.6 + (R() - .5) * 5, big ? 6.5 + R() * 2 : 5 + R() * 7, (c.z - v.pos.z) * 2.6 + (R() - .5) * 5], ang: [(R() - .5) * 7, (R() - .5) * 5, (R() - .5) * 7],
      friction: .8, rest: wheel ? .42 : .15, life: big ? 60 : 14, keep: big, material: 'metal', fade: 1.2, onImpact: k => { if (k > 3) M.audio.sfx('hit_metal', {vol: .5, dist: .3}) },
    });
  }
  burnAt(v) { const p = v.group.position; return [p.x, p.y + v.size[1] * .5, p.z] }
  updateDead(v, dt) {
    const M = this.M, R = M.R;
    if (!v.ship) return void v.burn?.move?.(this.burnAt(v));
    v.sinkT += dt; v.list = Math.min(.42, v.sinkT * .02); v.sink = Math.max(0, (v.sinkT - 6) * .28); this.pose(v, dt);
    if (v.sinkT > 3 && v.sinkT < 14 && R() < dt * .5) M.explode([v.pos.x + (R() - .5) * v.size[0], v.pos.y + v.size[1] * .3, v.pos.z + (R() - .5) * v.size[2] * .7], {size: 1.1, kind: 'ammo', by: 'none'});
  }
  dispose() { for (const v of this.list) { v.snd?.stop(.1); v.m.dispose?.() } this.list.length = 0 }
}

// 상자의 어느 면에 닿았는가
function boxNormal(b, p) {
  const f = [[Math.abs(p.x - b.min.x), -1, 0, 0], [Math.abs(p.x - b.max.x), 1, 0, 0], [Math.abs(p.y - b.min.y), 0, -1, 0], [Math.abs(p.y - b.max.y), 0, 1, 0], [Math.abs(p.z - b.min.z), 0, 0, -1], [Math.abs(p.z - b.max.z), 0, 0, 1]];
  const m = f.reduce((a, c) => c[0] < a[0] ? c : a);
  return new THREE.Vector3(m[1], m[2], m[3]);
}
