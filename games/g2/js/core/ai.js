// 사람(적·아군·민간인)의 몸과 판단. 판단은 초당 6번쯤, 움직임은 매 프레임.
//  평소  : 경계, 순찰, 이야기, 짐 나르기, 행군, 강 건너기
//  놀라면: 둘러보기 -> 외치기 -> 엄폐물로 뛰기 -> 고개 내밀고 사격 -> 자리 옮기기(우회), 약진, 수류탄, 기관총 이어받기, 저격수의 반짝임
//  끝나면: 투항(두 손 들기), 총을 버리고 물러나기 -> 그때부터는 쏠 수 없다
import * as THREE from 'three';
import {clamp, damp, dampAngle, wrapAngle} from './util.js';
import {shadowPerson} from './shadowlod.js';

const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0);

// 적 무기. burst 한 번에 나가는 발수, rest 다음 사격까지 쉬는 초, rpm 연발 빠르기, acc 100m 에서 한 발이 맞을 확률, dmg 피해, range 유효 거리, tr 예광탄이 보일 확률
export const GUN = {
  rifle: {burst: [1, 1], rest: [1.7, 3.1], rpm: 60, acc: .17, dmg: 13, range: 420, sfx: 'rifle_enemy', tr: .55},
  smg: {burst: [5, 9], rest: [1.2, 2.6], rpm: 850, acc: .035, dmg: 6, range: 160, sfx: 'smg', tr: .4},
  mg: {burst: [9, 18], rest: [.8, 1.9], rpm: 560, acc: .055, dmg: 7, range: 600, sfx: 'mg', tr: .6},
  sniper: {burst: [1, 1], rest: [4.6, 6.8], rpm: 60, acc: .72, dmg: 36, range: 900, sfx: 'rifle_enemy', tr: .2},
  pistol: {burst: [1, 3], rest: [1.4, 3], rpm: 180, acc: .02, dmg: 6, range: 80, sfx: 'pistol', tr: .3},
  none: null,
};
const gunOf = (type, w) => w && w in GUN ? w : /smg/.test(type) ? 'smg' : /mg/.test(type) ? 'mg' : /officer/.test(type) ? 'pistol' : /sniper/.test(type) ? 'sniper' : /civ|porter|nurse|medic|bugler/.test(type) ? 'none' : 'rifle';
// 걷기 동작이 미끄러지지 않도록 하는 기준 빠르기(m/s)
const PACE = {walk_patrol: 1.35, walk_carry: 1.15, run_crouch: 2.9, run: 4.2, flee: 4.4};
const MOVERS = {withdraw: 2.9, advance: 2.9, march: 1.35, carry: 1.35, stretcher: 1.35};      // 길을 따라가는 아군의 기본 빠르기

// ---------------------------------------------------------------- 길: 점은 [x,z] 또는 [x,z,y](다리 위처럼 땅보다 높은 곳)
export class PathLine {
  constructor(pts) {
    this.p = pts.map(p => [p[0], p[1], p.length > 2 ? p[2] : null]); this.L = [0];
    for (let i = 1; i < this.p.length; i++) this.L.push(this.L[i - 1] + Math.hypot(this.p[i][0] - this.p[i - 1][0], this.p[i][1] - this.p[i - 1][1]));
    this.len = this.L[this.L.length - 1] || 1;
  }
  // 처음부터 s(m) 되는 자리, off = 길 옆으로 벗어난 거리. 돌려주는 값 [x, z, 방향x, 방향z, 높이 또는 null]
  at(s, off = 0) {
    s = clamp(s, 0, this.len);
    let i = 1;
    while (i < this.L.length - 1 && this.L[i] < s) i++;
    const a = this.p[i - 1], b = this.p[i] || a, k = (s - this.L[i - 1]) / Math.max(.001, this.L[i] - this.L[i - 1]);
    let dx = b[0] - a[0], dz = b[1] - a[1];
    const n = Math.hypot(dx, dz) || 1; dx /= n; dz /= n;
    const y = a[2] != null && b[2] != null ? a[2] + (b[2] - a[2]) * k : a[2] != null && k < .5 ? a[2] : b[2] != null && k >= .5 ? b[2] : null;
    return [a[0] + (b[0] - a[0]) * k - dz * off, a[1] + (b[1] - a[1]) * k + dx * off, dx, dz, y];
  }
  near(x, z) {
    let best = 1e9, s = 0;
    for (let i = 1; i < this.p.length; i++) {
      const a = this.p[i - 1], b = this.p[i], dx = b[0] - a[0], dz = b[1] - a[1], k = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1)), d = Math.hypot(a[0] + dx * k - x, a[1] + dz * k - z);
      if (d < best) { best = d; s = this.L[i - 1] + (this.L[i] - this.L[i - 1]) * k }
    }
    return s;
  }
}

let uid = 0;
// 되돌림 자리에 남기는 값(참조가 아닌 것만)
const KEEP = ['id', 'yaw', 'wantYaw', 'speed', 'hp', 'state', 't', 'alert', 'wname', 'ai', 'ps', 'po', 'pv', 'dir', 'wait', 'goal', 'safe', 'burst', 'volley', 'nextShot', 'sub', 'ht', 'pt', 'shots', 'lean', 'leanTo', 'prone', 'low', 'arrived', 'counted', 'wounded', 'special', 'count', 'leg', 'carry', 'panic', 'halt', 'pinned', 'reactT', 'from', 'delayAct', 'y0', 'bt', 'run', 'scared', 'lostC', 'nades', 'skill', 'face', 'shotT', 'age'];

export class Actor {
  static create(M, def, spawn) {
    if (M.cast && !M.cast.has(def.type)) { M.cast.add(def.type); console.error('[사람] 미리 받지 않은 종류 ' + def.type + ' (' + M.def.battle + '): 임무 자료의 cast 에 적어 주세요. 옷과 장비가 맞지 않게 보입니다') }
    const c = M.pool.spawn(def.type, spawn);
    shadowPerson(c.body); shadowPerson(c.gear);
    M.scene.add(c.group); M.gfx.keyMaterials?.(c.group);
    const a = new Actor(M, def, c);
    a.spawn = spawn;
    return a;
  }
  constructor(M, def, char) {
    Object.assign(this, {M, def, c: char, id: def.id || 'a' + ++uid, n: ++uid, side: def.side || 'enemy', type: def.type, gid: def.group, ai: def.ai || 'guard', special: !!def.special, count: def.count !== false, skill: def.skill ?? 1});
    this.R = M.R.fork(this.n);
    // 자리와 움직임
    this.pos = new THREE.Vector3(...def.pos); this.home = this.pos.clone(); this.yaw = this.wantYaw = def.yaw || 0; this.speed = 0; this.y0 = def.fixedY; this.face = def.face ?? null; this.radius = 1.25;
    this.path = def.path || null; this.ps = def.ps || 0; this.po = def.po || 0; this.pv = def.pv || 1.35;
    // 마음: calm 평소, react 놀라는 중, alarm 싸움, safe 더는 쏘면 안 됨
    this.state = 'calm'; this.t = 0; this.think = M.R() * .2; this.hp = def.hp || 1; this.delayAct = 0; this.safe = false; this.pinned = 0;
    this.wname = gunOf(def.type, def.gun); this.gun = GUN[this.wname]; this.burst = 0; this.volley = 0; this.nextShot = 0; this.nades = /grenadier/.test(def.type) ? 3 : 1;
    this.cover = null; this.sub = null; this.goal = null; this.target = null; this.seat = null; this.clip = ''; this.down = false; this.gone = false;
    // dy = 몸을 올리거나 내리는 높이. 진짜 사람(chars.js)은 쪼그린 자세가 낮아(머리 0.8m) 모래주머니나 창턱 위로 총이 나오게 맞춘다.
    this.real = !!M.pool.S; this.nest = this.real && !!def.spot; this.dy = this.wantDy = 0;
    char.group.position.copy(this.pos); char.group.rotation.y = this.yaw; char.group.userData.actor = this;
  }
  get alive() { return !this.down && !this.gone }
  get armed() { return !!this.gun && !this.safe }

  // ---------- 되돌림 ----------
  save() {
    const o = {def: this.def, spawn: this.spawn, pos: this.pos.toArray(), home: this.home.toArray(), path: this.path, cover: this.cover?.id, seat: this.seat ? {v: this.seat.v.id, pos: this.seat.pos, face: this.seat.face, clip: this.seat.clip} : null, armed: !!this.c.weapon};
    o.v = JSON.parse(JSON.stringify(Object.fromEntries(KEEP.map(k => [k, this[k]]))));
    return o;
  }
  static load(M, o) {
    const a = Actor.create(M, {...o.def, pos: o.pos}, o.spawn);
    Object.assign(a, o.v); a.home.fromArray(o.home); a.path = o.path; a.gun = GUN[a.wname]; a.clip = '';
    if (o.cover != null) { const c = M.covers.find(c => c.id === o.cover); if (c && !c.used) { a.cover = c; c.used = a } }
    if (o.seat) { const v = M.vehicles.list.find(v => v.id === o.seat.v && !v.dead); if (v) { a.seat = {...o.seat, v}; v.crew.push(a) } }
    if (!o.armed && a.c.weapon) { a.c.weapon.visible = false; a.c.weapon = null }
    return a;
  }

  // ---------- 몸 ----------
  // 겨눌 자리(가슴·머리)의 세계 좌표
  point(out, part = 'chest') {
    const h = this.c.hit?.find(h => h.part === part) || this.c.hit?.[0];
    if (!h) return out.copy(this.pos).setY(this.pos.y + 1.2);
    h.bone.updateWorldMatrix(true, false);
    return out.fromArray(h.offset || [0, 0, 0]).applyMatrix4(h.bone.matrixWorld);
  }
  muzzle(out) {
    const w = this.c.weapon;
    if (!w) return out.copy(this.pos).setY(this.pos.y + 1.35);
    w.updateWorldMatrix(true, false);
    return (w.userData?.muzzle ? out.fromArray(w.userData.muzzle) : out.set(0, 0, -.72)).applyMatrix4(w.matrixWorld);
  }
  play(n, o) { if (this.clip === n && !o?.force) return; this.clip = n; this.c.play(n, o) }
  // 지금 자세에서 몸 가운데와 머리 끝의 높이(서 있는 자리에서, m): 엎드림 / 무릎 꿇음 / 섬
  get flat() { return !!this.clip?.startsWith('prone') || !!this.real && this.clip === 'mg_fire' }
  mid() { return (this.dy || 0) + (this.flat ? .2 : this.low ? this.real ? .58 : .62 : 1.15) }
  crown() { return (this.dy || 0) + (this.flat ? .55 : this.low ? this.real ? 1.1 : 1.25 : 1.95) }
  // 총알이 지나간 선분과 몸(캡슐들)의 충돌. 돌려주는 값 {k: 선분 위 0~1, part, bone, d}
  hitTest(p0, p1, grow = 0) {
    const cx = this.pos.x, cy = this.pos.y + (this.low ? .5 : .9), cz = this.pos.z, dx = p1[0] - p0[0], dy = p1[1] - p0[1], dz = p1[2] - p0[2], L2 = dx * dx + dy * dy + dz * dz || 1;
    const k0 = clamp(((cx - p0[0]) * dx + (cy - p0[1]) * dy + (cz - p0[2]) * dz) / L2), ex = p0[0] + dx * k0 - cx, ey = p0[1] + dy * k0 - cy, ez = p0[2] + dz * k0 - cz, R = this.radius + grow;
    if (ex * ex + ey * ey + ez * ez > R * R) return null;
    this.c.group.updateWorldMatrix(true, true);
    const L = Math.sqrt(L2);
    let best = null;
    for (const h of this.c.hit) {
      _a.fromArray(h.offset || [0, 0, 0]).applyMatrix4(h.bone.matrixWorld);
      h.bone.getWorldQuaternion(_q); if (h.quat) _q.multiply(_q2.set(...h.quat));
      _b.set(0, Array.isArray(h.half) ? h.half[1] : h.half, 0).applyQuaternion(_q);
      const r = h.radius + grow, q = segseg(p0, dx, dy, dz, L2, _a.x - _b.x, _a.y - _b.y, _a.z - _b.z, _b.x * 2, _b.y * 2, _b.z * 2);
      if (q.d2 >= r * r) continue;
      const k = Math.max(0, q.s - Math.sqrt(r * r - q.d2) / L), prefer = h.part === 'head' ? -.02 : 0;
      if (!best || k + prefer < best.k) best = {k, part: h.part, bone: h.bone.name, d: Math.sqrt(q.d2)};
    }
    return best;
  }

  // ---------- 움직이기 ----------
  groundY(x, z) {
    if (this.y0 != null) return this.y0;
    const h = this.M.env.heightAt(x, z), w = this.M.waterAt(x, z);
    return w != null && h < w - .9 ? w - .9 : h;                      // 깊은 물에서는 가슴까지 잠긴다
  }
  inWater() { const w = this.M.waterAt(this.pos.x, this.pos.z); return w != null && this.pos.y < w - .25 }
  // 얕은 물을 디딜 때마다 튀는 물. 밤에는 이 흰 점들이 표적을 알려 준다.
  wade(dt) {
    if ((this.wadeT = (this.wadeT ?? this.R() * .3) - dt * this.speed) > 0) return;
    this.wadeT = .5 + this.R() * .2;
    const M = this.M, w = M.waterAt(this.pos.x, this.pos.z), deep = w == null ? 0 : w - M.env.heightAt(this.pos.x, this.pos.z);
    if (deep > .06 && deep < 1.6 && (this.y0 ?? this.pos.y) < w) M.fx.splash([this.pos.x, w, this.pos.z], Math.min(.75, .32 + deep * .4));
  }
  // (x,z) 로 v m/s. 닿으면 true. 서로 겹치지 않게 조금씩 밀어낸다.
  walkTo(x, z, v, dt, py = null) {
    const dx = x - this.pos.x, dz = z - this.pos.z, d = Math.hypot(dx, dz);
    if (d < Math.max(.12, v * dt * 1.2)) { this.speed = damp(this.speed, 0, 10, dt); return true }
    this.speed = damp(this.speed, v * (this.inWater() ? .62 : 1), 6, dt);
    let ux = dx / d, uz = dz / d;
    for (const o of this.M.actors) {
      if (o === this || o.down || o.gone || o.seat) continue;
      const ex = this.pos.x - o.pos.x, ez = this.pos.z - o.pos.z, e2 = ex * ex + ez * ez;
      if (e2 < .7 && e2 > 1e-4) { const e = Math.sqrt(e2); ux += ex / e * (.84 - e) * 1.1; uz += ez / e * (.84 - e) * 1.1 }
    }
    const step = Math.min(d, this.speed * dt);
    this.wantYaw = Math.atan2(-ux, -uz); this.pos.x += ux * step; this.pos.z += uz * step;
    const gy = py ?? this.groundY(this.pos.x, this.pos.z);
    this.pos.y = damp(this.pos.y, gy, Math.abs(gy - this.pos.y) > 1.2 ? 4 : 16, dt);
    return false;
  }
  follow(dt, v) {
    const p = this.path.at(Math.max(0, this.ps) + 1.5 * (this.dir || 1), this.po);
    this.walkTo(p[0], p[1], v * (1 + Math.sin(this.n * 3.7) * .05), dt, this.path.at(this.ps)[4]);
    this.play(this.moveClip() || 'idle_guard', {fade: .25});
  }
  // 길 위의 자리(ps)를 나아가게 한다. 뒷사람에게 밀리거나 굽은 길에서 몸이 앞 점에 먼저 닿으면 걸음이 멈춰 영영 서 버리므로,
  // 앞 점이 코앞이거나 길 끝 2.4m 안이면 걸음과 관계없이 나아간다.
  along(dt, v) {
    if (this.ps < 0) { this.ps += v * dt; return }          // 긴 줄의 뒷사람은 길 어귀에서 제 차례를 기다린다
    const p = this.path, q = p.at(this.ps + 1.5, this.po), close = Math.hypot(q[0] - this.pos.x, q[1] - this.pos.z) < .8 || p.len - this.ps < 2.4;
    this.ps = Math.min(p.len, this.ps + Math.max(this.speed, close ? v * .6 : 0) * dt);
  }
  // 길 끝까지 간다. 닿으면 한 번 알린다.
  travel(dt, v) {
    if (this.side === 'enemy' && !this.safe) v *= this.M.easing.foot;                 // 다시 하는 임무에서는 적의 발이 조금 늦다
    this.along(dt, v);
    if (this.path.len - this.ps >= .8) { this.follow(dt, v); return false }
    this.speed = damp(this.speed, 0, 6, dt); this.play('idle_guard');
    if (!this.arrived) { this.arrived = true; this.M.onArrive(this) }
    return true;
  }
  faceTo(x, z) { this.wantYaw = Math.atan2(-(x - this.pos.x), -(z - this.pos.z)) }
  moveClip() {
    const v = this.speed;
    if (v < .25) return null;
    return v < 2.1 ? (this.carry ? 'walk_carry' : 'walk_patrol') : this.state === 'alarm' && v < 3.6 ? 'run_crouch' : 'run';
  }

  // ---------- 매 프레임 ----------
  update(dt) {
    if (this.gone) return;
    this.t += dt;
    if (this.down) return;
    if (this.seat) { this.updateSeat(); this.c.update?.(dt); return }
    if (this.M.t < this.delayAct) { this.c.update?.(dt); return }
    if ((this.think -= dt) <= 0) { this.think = .14 + this.R() * .08; this.decide() }
    this.act(dt); if (this.speed > .5) this.wade(dt);
    this.yaw = dampAngle(this.yaw, this.wantYaw, this.speed > 2 ? 9 : 6.5, dt);
    const g = this.c.group, pace = PACE[this.clip];
    g.position.copy(this.pos); g.rotation.set(0, this.yaw, 0);
    g.position.y += this.dy = damp(this.dy, this.wantDy, 7, dt);
    // 참호에서 천천히 일어서 나온다(rise 초)
    if (this.def.rise && (this.age = (this.age || 0) + dt) < this.def.rise) { const k = this.age / this.def.rise; g.position.y -= 1.7 * (1 - k * k * (3 - 2 * k)) }
    if (pace) this.c.rate?.(clamp(this.speed / pace, .5, 1.7));
    this.c.update?.(dt);
  }
  updateSeat() {
    const s = this.seat, G = s.v.group, g = this.c.group;
    G.updateWorldMatrix(true, false);
    this.pos.fromArray(s.pos).applyMatrix4(G.matrixWorld); g.position.copy(this.pos);
    G.getWorldQuaternion(_q); g.quaternion.copy(_q).multiply(_q2.setFromAxisAngle(UP, s.face || 0));
    this.play(s.clip || 'sit_truck');
  }
  leaveSeat() {
    if (!this.seat) return;
    const v = this.seat.v; this.seat = null;
    _a.set((this.R() < .5 ? -1 : 1) * (1.6 + this.R()), 0, this.R() * 3 - 1).applyQuaternion(v.group.quaternion);
    this.pos.x += _a.x; this.pos.z += _a.z; this.pos.y = this.groundY(this.pos.x, this.pos.z);
    this.yaw = this.wantYaw = v.yaw; this.state = 'calm';
  }

  // ---------- 놀람 ---------- why: 'shot' 총소리, 'near' 곁에 떨어진 탄, 'down' 쓰러진 동료, 'blast' 폭발, 'shout' 외침
  startle(why, from, delay = null) {
    if (this.side === 'civ') { this.panic = 1; return }
    if (this.down || this.safe || this.state === 'react') return;
    if (this.state === 'alarm') { if (why === 'near' || why === 'blast') this.pinned = Math.max(this.pinned, 1.2 + this.R()); return }
    this.state = 'react'; this.t = 0; this.speed *= .3; this.from = from;
    this.reactT = delay ?? (why === 'near' ? .18 : why === 'down' ? .35 : .55) + this.R() * .55;
    if (from) this.faceTo(from[0], from[2]);
  }
  goAlarm() {
    const officer = /officer/.test(this.type);
    this.state = 'alarm'; this.t = 0; this.sub = null; this.nextShot = .6 + this.R();
    this.M.onAlarmed(this); this.M.groupOf(this.gid).alarm = true;
    if (this.R() < .3 || officer) { this.play(officer ? 'point' : 'shout', {once: true}); this.M.say(this, 'shout') }
    if (this.seat) this.leaveSeat();
  }

  // ---------- 판단 ----------
  decide() {
    if (this.side === 'civ' || this.safe) return;
    if (this.state === 'react') { if (this.t > this.reactT) this.goAlarm(); return }
    if (this.state !== 'alarm' || this.pinned > 0) return;
    this.maybeGrenade();
    if (this.ai === 'assault' || this.ai === 'cross') return;
    if (!this.cover && this.ai !== 'gunner') { const c = this.findCover(); if (c) this.takeCover(c); else this.prone = true }
    // 한자리에서 여러 번 쏘고 나면 다음 엄폐물로 옮긴다(절반은 앞쪽으로)
    if (this.cover && this.sub === 'hide' && this.shots > 5 && this.R() < .025 && !this.special) {
      const c = this.findCover(this.R() < .5);
      if (c && c !== this.cover) { this.freeCover(); this.takeCover(c); this.shots = 0 }
    }
  }
  findCover(advance = false) {
    const M = this.M, P = this.target?.pos || M.player.pos;
    let best = null, bs = 1e9;
    for (const c of M.covers) {
      if (c.used && c.used !== this) continue;
      const d = Math.hypot(c.pos[0] - this.pos.x, c.pos[2] - this.pos.z), tx = P.x - c.pos[0], tz = P.z - c.pos[2], td = Math.hypot(tx, tz);
      if (d > 55 || td < 22) continue;
      const f = c.face == null ? 1 : (Math.sin(c.face) * -tx - Math.cos(c.face) * tz) / td;      // 그 자리가 위협 쪽을 막아 주는가
      if (f < .35) continue;
      const s = d - f * 6 + (c.kind === 'window' ? 8 : 0) + this.R() * 5 + (advance ? td * .6 : 0);
      if (s < bs) { bs = s; best = c }
    }
    return best;
  }
  takeCover(c) { this.cover = c; c.used = this; this.sub = 'run'; this.prone = false; this.goal = [c.pos[0], c.pos[2]] }
  freeCover() { if (this.cover) { if (this.cover.used === this) this.cover.used = null; this.cover = null } }
  // 수류탄: 가까이 왔고 높이 차이가 크지 않을 때 한 개. 던지는 팔이 보이고, 떨어지기까지 숙일 시간이 있다.
  maybeGrenade() {
    const M = this.M, P = M.player.pos;
    if (this.side !== 'enemy' || !this.nades || M.def.grenades === false || this.ai === 'gunner' || this.inWater()) return;
    const T = this.target?.pos || P, d = Math.hypot(T.x - this.pos.x, T.z - this.pos.z), k = /grenadier/.test(this.type) ? .05 : .012;
    if (d > (/grenadier/.test(this.type) ? 48 : 38) || d < 9 || Math.abs(T.y - this.pos.y) > 11 || this.R() > k || M.t < (M.nadeT || 0)) return;
    M.nadeT = M.t + 5; this.nades--; this.play('throw', {once: true, fade: .1}); this.faceTo(T.x, T.z); this.busy = M.t + 1.1;
    M.after(.55, () => {
      if (!this.alive || this.safe) return;
      const x = T.x + (this.R() - .5) * 5, z = T.z + (this.R() - .5) * 5 - (T === P ? 3 : 0);
      M.throwGrenade(this, [x, M.env.heightAt(x, z), z]);
    });
  }

  // ---------- 행동 ----------
  act(dt) {
    this.pinned = Math.max(0, this.pinned - dt);
    if (this.side === 'civ') return this.actCiv(dt);
    if (this.safe) return this.actSafe(dt);
    if (this.script?.(this, dt)) return;
    if (this.busy > this.M.t) { this.speed = damp(this.speed, 0, 9, dt); return }
    if (this.state === 'react') { this.speed = 0; this.play(this.t < .25 ? 'idle_guard' : 'look_around'); return }
    if (this.state === 'alarm') return this.actAlarm(dt);
    return this.side === 'ally' ? this.actAlly(dt) : this.actCalm(dt);
  }
  actCalm(dt) {
    const M = this.M;
    switch (this.ai) {
      case 'patrol': {
        if (!this.path) return this.wander(dt);
        if (this.wait > 0) { this.wait -= dt; this.speed = damp(this.speed, 0, 9, dt); this.play('look_around'); return }
        this.dir ||= 1; this.ps += this.dir * this.speed * dt;
        const [a, b] = this.def.seg || [0, this.path.len];
        if (this.ps >= b || this.ps <= a) { this.dir *= -1; this.ps = clamp(this.ps, a, b); this.wait = 1.2 + this.R() * 2.6 } else if (this.R() < dt * .05) this.wait = .8 + this.R() * 1.6;
        return this.follow(dt, this.pv);
      }
      case 'column': case 'cross': case 'assault':
        if (this.path) return void this.travel(dt, this.ai === 'column' ? this.pv : this.def.v || 3.4);
        return this.play('idle_guard');
      case 'work': {
        const to = this.def.workTo || [7, 2];
        if (this.wait > 0) { this.wait -= dt; this.speed = 0; this.play('crouch_idle'); return }
        this.leg ||= 0; this.carry = this.leg === 1;
        if (this.walkTo(this.home.x + (this.leg ? to[0] : 0), this.home.z + (this.leg ? to[1] : 0), 1.15, dt)) { this.leg ^= 1; this.wait = 1 + this.R() * 1.6 }
        return this.play(this.moveClip() || 'idle_guard');
      }
      case 'talk':
        this.speed = 0; if (this.def.lookAt) this.faceTo(this.def.lookAt[0], this.def.lookAt[1]);
        return this.play(this.n % 3 === 0 ? 'idle_smoke' : 'idle_talk');
      case 'gunner': this.speed = 0; this.low = true; this.faceTo(M.player.pos.x, M.player.pos.z); this.wantDy = this.nest ? .32 : 0; return this.play(this.nest ? 'crouch_aim' : 'mg_fire');
      default:
        this.speed = 0; if (this.face != null) this.wantYaw = this.face + Math.sin(M.t * .22 + this.n) * .35;
        this.play(this.def.clip || ((this.n + Math.floor(M.t / 9)) % 4 === 0 ? 'look_around' : 'idle_guard'));
    }
  }
  wander(dt) {
    if (this.wait > 0) { this.wait -= dt; this.speed = 0; this.play('look_around'); return }
    if (!this.goal) { const a = this.R() * 6.28, r = 3 + this.R() * 7; this.goal = [this.home.x + Math.cos(a) * r, this.home.z + Math.sin(a) * r] }
    if (this.walkTo(this.goal[0], this.goal[1], 1.25, dt)) { this.goal = null; this.wait = 1.5 + this.R() * 3 }
    this.play(this.moveClip() || 'idle_guard');
  }

  // ---------- 싸움 ----------
  actAlarm(dt) {
    this.pickTarget(); this.low = false;
    if (this.ai === 'assault' || this.ai === 'cross') return this.actAssault(dt);
    if (this.ai === 'gunner') {
      // 진지와 창문에서는 무릎을 꿇고, 맨땅에서는 엎드려 쏜다
      this.speed = 0; this.low = true; this.wantDy = this.nest ? .32 : 0;
      this.play(this.wname !== 'mg' || this.nest ? 'crouch_aim' : this.real || this.burst > 0 ? 'mg_fire' : 'crouch_aim'); this.aimAtTarget();
      if (!(this.pinned > 0)) this.fireLoop(dt);
      return;
    }
    if (this.sub === 'run') {
      const c = this.cover;
      if (!c) { this.sub = null; return }
      if (this.walkTo(c.pos[0], c.pos[2], 4.7, dt)) { this.sub = 'hide'; this.ht = .6 + this.R() * 1.6; this.shots ||= 0; if (c.kind === 'window' && c.pos[1] != null) this.pos.y = c.pos[1] }
      return this.play(this.moveClip() || 'run');
    }
    if (this.cover) return this.fightFromCover(dt);
    this.speed = 0; this.low = true; this.play('prone_aim', {fade: .3}); this.aimAtTarget(); this.fireLoop(dt);
  }
  // 숨었다가 옆이나 위로 몸을 내밀어 몇 번 쏘고 다시 숨는다. 눌리면(pinned) 나오지 못한다.
  fightFromCover(dt) {
    const c = this.cover, tall = c.h > 1.45 || c.kind === 'wall' || c.kind === 'window';
    this.speed = 0; this.wantDy = 0;
    if (this.sub === 'hide') {
      this.low = true; this.play('crouch_idle', {fade: .22}); this.faceTo(this.tx, this.tz); this.lean = damp(this.lean || 0, 0, 8, dt);
      if (!(this.pinned > 0) && (this.ht -= dt) <= 0) {
        this.sub = 'peek'; this.pt = 0; this.burst = 0; this.nextShot = .45 + this.R() * .5; this.volley = 1 + Math.floor(this.R() * (this.wname === 'rifle' ? 2.4 : 2)); this.leanTo = tall ? (this.R() < .5 ? -.62 : .62) : 0;
      }
    } else {
      this.pt += dt; this.lean = damp(this.lean || 0, this.leanTo || 0, 7, dt); this.low = !tall && c.h < (this.real ? .72 : 1.1);
      if (this.real && !this.low && !tall) this.wantDy = clamp(c.h + .32 - 1.38, -.34, 0);   // 낮은 엄폐물 뒤에서는 몸을 구부려 총만 올린다
      this.play(this.low ? 'crouch_aim' : 'stand_aim', {fade: .2}); this.aimAtTarget(); this.fireLoop(dt);
      if (this.volley <= 0 || this.pinned > 0 || this.pt > 7) { this.sub = 'hide'; this.ht = 1.1 + this.R() * 2.4; this.shots = (this.shots || 0) + 1 }
    }
    const l = this.lean || 0;
    this.pos.x = c.pos[0] + Math.cos(this.yaw) * l; this.pos.z = c.pos[2] - Math.sin(this.yaw) * l;
  }
  // 약진: 달리다가 낮춰 쏘고 다시 달린다. 사람마다 때가 달라 줄이 번갈아 움직인다.
  actAssault(dt) {
    if (!this.path) { this.ai = 'guard'; return }
    if (this.bt == null) { this.bt = 1.2 + this.R() * 2.2; this.run = true }
    this.bt -= dt;
    if (this.pinned > .2 && this.run) { this.run = false; this.bt = 1 + this.R() }
    if (this.bt <= 0) { this.run = !this.run; this.bt = this.run ? 2.2 + this.R() * 3.2 : .9 + this.R() * 1.9; this.burst = 0; this.volley = 1 + Math.floor(this.R() * 2); this.nextShot = .3 + this.R() * .4 }
    if (this.run) return void this.travel(dt, this.def.v || 3.9);
    const wet = this.inWater();
    this.speed = 0; this.low = !wet; this.play(wet ? 'stand_aim' : 'crouch_aim'); this.aimAtTarget(); this.fireLoop(dt);
  }
  // 누구를 쏠까: 참매의 자리를 모르면(드러남이 낮으면) 아군을, 알면 때때로 참매를
  pickTarget() {
    const M = this.M, aim = () => { const p = this.target?.pos || M.player.pos; this.tx = p.x; this.tz = p.z };
    if (this.tgtT > M.t && this.target?.alive !== false && !this.target?.dead) return aim();
    this.tgtT = M.t + 2 + this.R() * 3; this.target = null;
    if (this.side === 'ally' || M.exposure <= .42 || this.R() < (M.def.enemyFocus ?? .45)) {
      let bd = 1e9;
      for (const o of this.side === 'enemy' ? M.allyTargets : M.enemyTargets) {
        if (!o.alive) continue;
        const d = o.pos.distanceTo(this.pos) * (.6 + this.R() * .8);
        if (d < bd && d < (this.gun?.range || 200)) { bd = d; this.target = o }
      }
      if (this.side === 'enemy') for (const v of M.vehicles.list) if (v.side === 'ally' && !v.dead && !v.gone && !v.hidden) { const d = v.pos.distanceTo(this.pos) * (.6 + this.R() * .8); if (d < bd && d < (this.gun?.range || 200)) { bd = d; this.target = v } }
    }
    aim();
  }
  aimAtTarget() {
    const M = this.M, T = this.target, ty = T ? T.pos.y + 1 : M.player.pos.y;
    this.faceTo(this.tx, this.tz);
    this.c.setAim(clamp(wrapAngle(this.wantYaw - this.yaw), -.9, .9), clamp(Math.atan2(ty - this.pos.y - 1.2, Math.hypot(this.tx - this.pos.x, this.tz - this.pos.z)), -.6, .6));
  }
  fireLoop(dt) {
    const g = this.gun, M = this.M;
    if (!g) return;
    const lost = this.side === 'enemy' && !this.target && M.exposure < .42;       // 어디서 쏘는지 모른다: 뜸하게 어림으로 쏜다
    this.nextShot -= dt * (lost ? .35 : 1);
    if (lost && this.nextShot > 0) return;
    if (Math.abs(wrapAngle(this.wantYaw - this.yaw)) > .3) return;
    if (this.wname === 'sniper' && !this.target && this.nextShot < 2.1 && !this.glint) { this.glint = true; M.onGlint(this) }
    if (this.nextShot > 0) return;
    if (this.burst <= 0) this.burst = g.burst[0] + Math.floor(this.R() * (g.burst[1] - g.burst[0] + 1));
    this.burst--; this.glint = false; this.shotT = M.t;
    M.enemyShot(this, g);
    if (this.burst <= 0) { this.volley--; this.nextShot = (g.rest[0] + this.R() * (g.rest[1] - g.rest[0])) / (M.diff.rate * this.skill) } else this.nextShot = 60 / g.rpm;
    if (this.real ? this.wname !== 'mg' || this.nest : g.burst[1] === 1 && this.ai !== 'gunner') { const n = this.low ? 'crouch_fire' : 'stand_fire'; this.c.play(n, {fade: .05, once: true}); this.clip = n }
  }

  // ---------- 아군, 피란민, 물러나는 병사 ----------
  actAlly(dt) {
    const st = this.ai;
    if (st in MOVERS) {
      if (!this.path) return this.play('idle_guard');
      if (this.halt > 0) { this.halt -= dt; this.speed = damp(this.speed, 0, 9, dt); this.low = true; this.play('crouch_idle'); return }
      this.low = false; this.carry = st === 'carry';
      const v = this.def.v || MOVERS[st];
      if (st !== 'stretcher') return void this.travel(dt, v);
      this.along(dt, v); this.follow(dt, v); this.play(this.n % 2 ? 'stretcher_front' : 'stretcher_back');
      if (this.path.len - this.ps < .8 && !this.arrived) { this.arrived = true; this.M.onArrive(this) }
      return;
    }
    this.speed = 0;
    if (st === 'hold' || st === 'mg') {
      this.low = this.def.low !== false; this.pickTarget();
      if (this.target) { this.aimAtTarget(); this.play(st === 'mg' ? 'mg_fire' : this.low ? 'crouch_aim' : 'stand_aim'); this.fireLoop(dt); return }
      if (this.face != null) this.wantYaw = this.face;
      return this.play(this.def.clip || (this.low ? 'crouch_idle' : 'idle_guard'));
    }
    if (this.face != null) this.wantYaw = this.face;
    this.play(this.def.clip || 'idle_guard');
  }
  // 놀라면 걸음이 빨라지고, 바로 곁에 떨어지면 잠시 웅크린다
  actCiv(dt) {
    this.panic = Math.max(0, (this.panic || 0) - dt * .12);
    if (!this.path) { this.speed = 0; this.low = this.panic > .3; this.play(this.low ? 'cower' : this.def.clip || 'idle_talk'); return }
    if (this.halt > 0) { this.halt -= dt; this.speed = damp(this.speed, 0, 8, dt); this.low = true; this.play('cower'); return }
    this.low = false; this.carry = this.def.carry !== false && this.n % 3 !== 0;
    this.travel(dt, (this.def.v || 1.1) * (1 + this.panic * 1.1));
  }
  actSafe(dt) {
    if (this.safe !== 'flee') { this.speed = 0; this.faceTo(this.M.player.pos.x, this.M.player.pos.z); this.play('hands_up'); return }
    if (!this.goal) this.goal = [this.pos.x + (this.pos.x > 0 ? 1 : -1) * (30 + this.R() * 40), this.pos.z - 90 - this.R() * 60];
    if (this.walkTo(this.goal[0], this.goal[1], 4.4, dt) || this.t > 16) this.leave();
    this.play('flee');
  }
  surrender(how = 'hands') {
    if (this.down || this.safe) return;
    this.safe = how; this.state = 'safe'; this.t = 0; this.goal = null; this.freeCover();
    this.M.dropWeapon(this, [0, 1, 0]); this.M.onSafe(this);
  }
  leave() { if (this.gone) return; this.gone = true; if (this.rag) this.rag.life = 0; this.freeCover(); this.c.free() }   // 쓰러지던 몸(rag)도 그 자리에서 끝낸다: 몸을 물려받을 새 병사의 뼈를 건드리지 않게
}

// 두 선분 사이의 가장 가까운 거리^2 와 첫 선분 위의 자리
const out = {s: 0, d2: 0};
function segseg(p, ux, uy, uz, a, qx, qy, qz, vx, vy, vz) {
  const wx = p[0] - qx, wy = p[1] - qy, wz = p[2] - qz, b = ux * vx + uy * vy + uz * vz, c = vx * vx + vy * vy + vz * vz || 1e-9, d = ux * wx + uy * wy + uz * wz, e = vx * wx + vy * wy + vz * wz, D = a * c - b * b;
  let s = D < 1e-9 ? 0 : clamp((b * e - c * d) / D);
  const t = clamp((b * s + e) / c);
  s = clamp((b * t - d) / a);
  const x = wx + ux * s - vx * t, y = wy + uy * s - vy * t, z = wz + uz * s - vz * t;
  out.s = s; out.d2 = x * x + y * y + z * z;
  return out;
}
