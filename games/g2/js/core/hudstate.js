// 화면(HUD)이 읽는 값 state 를 매 프레임 채운다. 객체는 다시 만들지 않고 같은 것을 고쳐 쓴다(쓰레기 수집으로 끊기지 않게).
import * as THREE from 'three';
import {wrapAngle, DEG, clamp} from './util.js';
import {holdMil, solveAim} from './ballistics.js';
import {L} from './physics.js';
import {pub} from './objectives.js';

const _v = new THREE.Vector3(), _d = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3(), _e = new THREE.Vector3();
// 겨눈 적에게 붙는 네모: 살펴보는 차례와, 부분마다 네모의 반너비·반높이·내림(m)
const SEEN = ['chest', 'head', 'belly'], HALF = {chest: [.27, .33, .08], head: [.17, .19, 0], belly: [.26, .26, 0]};
const solid = r => !!r?.actor && !/arm|leg/.test(r.part);                             // 팔다리 끝은 총이 조금만 튀어도 빗나가니 맞는 것으로 세지 않는다
const mark = (list, i) => list[i] || (list[i] = {id: 0, screen: {x: 0, y: 0, vis: false}});

// 표시에 붙이는 이름: 병사는 하는 일, 탈것은 종류
const KIND = {mg: '기관총 사수', officer: '지휘관', sniper: '저격수', tank: '전차', ship: '배', vehicle: '차량'}, THING = {barrel: '기름통', crate: '탄약 상자', truckload: '길을 막은 트럭', shed: '창고'};
// 이 탄이 바로 그 표적에 닿는가: 물건, 탈것, 사람
// 이 표적을 움직이는 것: 달리는 차에 탄 사람은 그 차(사람의 빠르기는 0 이다)
export const mover = o => o.seat?.v || o;
export const meets = (o, r) => o.thing ? r?.meta?.destr === o.d : o.def && o.size ? r?.meta?.vehicle === o : solid(r);

export const newState = () => ({
  t: 0, phase: 'load', ammo: 0, mag: 0, reserve: 0, health: 100, cover: 0, exposure: 0,
  scope: {on: false, k: 0, latched: false, zoom: '', range: 0, wind: 0, breath: 1, hold: {up: 0, side: 0}, blocked: null, tof: 0, cx: 0, cy: 0, r: 0, aim: null},
  targets: [], protected: [], objectives: [], weapon: {}, supports: [], timeLeft: null, score: 0, lens: 'scope',
  wind: {speed: 0, dir: 0}, mounted: null, obs: null, bullet: null, reloading: 0, cycle: 0, canFire: true, flash: 0, alarmed: false,
});

export const HudState = {
  // 세계 좌표 -> 화면 px
  project(x, y, z, o = {}) {
    _v.set(x, y, z).project(this.gfx.camera);
    o.x = (_v.x * .5 + .5) * this.gfx.cssW; o.y = (.5 - _v.y * .5) * this.gfx.cssH;
    o.vis = _v.z < 1 && _v.x > -1.05 && _v.x < 1.05 && _v.y > -1.05 && _v.y < 1.05;
    return o;
  },
  // 표적 표시를 감출까: 무리의 marked:false 는 늘, 'shot' 은 쏜 뒤 1.6초가 지나면
  unmarked(a, hold = 1.6) { const m = a.def.marked; return m === false || (m === 'shot' && this.t - (a.shotT ?? -99) > hold) },
  // 참매의 눈에 보이는가: 몸의 두 높이(선 사람 1.6·1.0m, 낮춘 사람 1.1·.6m) 가운데 하나라도 트이면 보인다
  seen(a, eye) { const y = a.pos.y + (a.dy || 0), at = h => !this.phys.blocked(eye, [a.pos.x, y + h, a.pos.z], L.STATIC); return a.flat ? at(.34) : a.low ? at(a.real ? .85 : 1.1) || at(.5) : at(1.5) || at(1) },
  // 탈것: 몸통의 가운데, 앞, 뒤, 지붕 가운데 하나라도 트이면 보인다
  seenV(v, eye) { const s = Math.sin(v.yaw) * v.size[2] * .36, c = Math.cos(v.yaw) * v.size[2] * .36, at = (k, h) => !this.phys.blocked(eye, [v.pos.x + s * k, v.pos.y + v.size[1] * h, v.pos.z + c * k], L.STATIC); return at(0, .6) || at(1, .5) || at(-1, .5) || at(0, .95) },
  // 맞힐 물건: 목표에 적힌 것(goal)은 적처럼 붉은 화살표를 붙이고, 적 곁의 터지는 통은 겨누었을 때만 네모를 띄운다. 우리 편이 14m 안에 있으면 비킬 때까지 알리지 않는다
  thingOf(d) { const M = this; return d.aim ||= {id: d.id, thing: true, d, safe: false, pos: d.center, speed: 0, yaw: 0, visible: true, label: d.label || (/truck/.test(d.id) ? THING.truckload : THING[d.kind]) || '', get alive() { return !d.dead && d.fuse == null }, point: v => v.copy(d.center)} },
  things(eye) {
    const out = this._things ||= []; if ((this._thN = (this._thN ?? -1) + 1) % 10) return out;
    out.length = 0; if (!this.ammo || this.fightT < (this.def.auto?.objAt ?? 6)) return out;
    const goal = new Set();
    for (const g of this.script.obj) {
      if (g.type !== 'destroy' || g.done || g.fail) continue;
      const A = this.destr.filter(d => !d.dead && (!g.o.ids || g.o.ids.includes(d.id)) && (!g.o.kind || d.kind === g.o.kind));
      if (A.filter(d => d.fuse != null).length < g.of - g.n) for (const d of A) goal.add(d);             // 이미 불이 붙은 것만으로 모자랄 때
    }
    for (const d of this.destr) {
      if (d.dead || d.fuse != null || !(goal.has(d) || d.explosive)) continue;
      const c = d.center, p = [c.x, c.y, c.z]; if (this.friendNear(p, 14)) continue;
      const ripe = this.chance?.d === d;                                   // 지금 쏘면 셋 넘게 막는다(core/chain.js): 목표처럼 붉은 화살표를 붙인다
      if (!goal.has(d) && !ripe && !this.actors.some(a => a.side === 'enemy' && a.alive && !a.safe && !a.gone && Math.hypot(a.pos.x - c.x, a.pos.z - c.z) < 6)) continue;
      const o = this.thingOf(d), D = Math.hypot(c.x - eye[0], c.y - eye[1], c.z - eye[2]), h = this.phys.ray(eye, [(c.x - eye[0]) / D, (c.y - eye[1]) / D, (c.z - eye[2]) / D], D, {mask: L.STATIC});
      o.goal = goal.has(d) || ripe; o.visible = !h || h.meta?.destr === d || h.t > D - .6; o.dist = Math.round(D); out.push(o);
    }
    return out;
  },
  kindOf(a) { return a.ai === 'gunner' && a.wname === 'mg' ? 'mg' : /officer/.test(a.type) ? 'officer' : a.wname === 'sniper' ? 'sniper' : 'soldier' },

  syncState() {
    const S = this.state, P = this.player, s = this.scope, g = this.gfx, w = this.w, def = this.def;
    g.camera.updateMatrixWorld();
    S.t = this.t; S.phase = this.phase; S.ammo = P.mag; S.mag = w.mag; S.reserve = P.reserve;
    S.health = Math.round(P.health); S.cover = +P.duck.toFixed(2); S.exposure = +this.exposure.toFixed(2);
    S.reloading = P.reload > 0 ? 1 - P.reload / P.reloadMax : 0; S.cycle = P.cycle > 0 ? P.cycle / (P.cycleMax || 1) : 0;
    S.canFire = P.cycle <= 0 && P.reload <= 0 && P.mag > 0;
    S.timeLeft = this.timeCap ? Math.max(0, this.timeCap - this.fightT) : null; S.lens = this.lens; S.alarmed = !!this.alarmed;

    const eye = [P.pos.x, P.pos.y, P.pos.z], ad = this.aimDir(_d), ay = Math.atan2(-ad.x, -ad.z), ap = Math.asin(ad.y);
    const cone = (this.lensFov || 6) * DEG * .18, T = S.targets, Q = S.protected;
    this.rays = (this.rays + 1) % 7; let ri = 0;
    // 쉬움·보통: 점에서 떨어져 있어도 조준경 안에 적이 보이면 가장 가까운 적에게 네모를 띄운다(어디로 끌어야 하는지 바로 알게)
    const big = /tube|naval/.test(this.w.kind), wide = s.k > .8 && this.gfx._fov && this.aimHelp() && !/glass|auto/.test(this.w.kind) ? Math.atan(this.gfx.lensR() / (this.gfx.cssH * .5) * Math.tan(this.gfx._fov * DEG / 2)) * .9 : 0;
    const reach = (o, yaw, pit) => { const q = Math.hypot(wrapAngle(yaw - ay) * Math.cos(ap), pit - ap) / wide * (S.scope.aim?.of === o.id ? .7 : 1); if (q < farK) { farK = q; far = o } };
    const ydt = this.t - (this._yT ?? this.t); this._yT = this.t;
    const tofK = 1 / ((this.ammo?.v0 || 800) * .86);                                 // 1m 를 나는 데 걸리는 시간(어림)
    let i = 0, j = 0, near = 9, range = null, onK = 3, on = null, farK = 1, far = null;                    // on: 지금 겨누는 적(가운데 점에서 가장 가까운 사람. 네모가 이 사람에게 붙어 겨눌 곳을 알려 준다)
    for (const a of this.actors) {
      if (a.down || a.gone) continue;
      const top = a.pos.y + a.crown();
      if (a.side === 'enemy' && !a.safe) {
        if (ydt > 0) { if (a._y != null) a.vy = (a.vy || 0) + (clamp((a.pos.y - a._y) / ydt, -4, 4) - (a.vy || 0)) * .22; a._y = a.pos.y }     // 비탈을 오르내리는 빠르기(m/s): 앞질러 겨눌 때 쓴다
        // 보이는지는 한 사람을 일곱 장면에 한 번씩, 돌아가며 잰다
        if (ri++ % 7 === this.rays || a.visible == null) a.visible = this.seen(a, eye);
        if (a.visible) a.seenT = this.t;                                   // 마지막으로 보인 때
        const dist = Math.round(a.pos.distanceTo(P.pos)), A = this.angleTo(a.pos.x, a.pos.y + a.mid(), a.pos.z), d = Math.hypot(wrapAngle(A[0] - ay), A[1] - ap) / cone;
        if (d < near && a.visible) { near = d; if (d < .8) range = dist }
        const F = a.speed > .3 && this.ammo ? this.angleTo(a.pos.x - Math.sin(a.yaw) * a.speed * dist * tofK, a.pos.y + a.mid(), a.pos.z - Math.cos(a.yaw) * a.speed * dist * tofK) : A;
        const calm = !!a.def.quiet && a.state === 'calm' && !a.known, off = Math.max(Math.abs(wrapAngle(F[0] - ay)) * dist / .5, Math.abs(F[1] - ap) * dist / (a.low || a.flat ? .62 : 1.05));
        // 우리 줄에 섞인 적: 조준경으로 0.5초 들여다보면 누구인지 안다. 그때부터 붉은 표시와 '적' 이라는 말이 뜬다
        if (calm) { if (s.k > .5 && off < 1 && a.visible) { a.eyeN = (a.eyeN || 0) + clamp(this.t - (a.eyeT ?? this.t), 0, .1); a.eyeT = this.t; if (a.eyeN > .5) a.known = true } else a.eyeT = undefined }
        else if (a.visible) { if (off < onK) { onK = off; on = a } if (wide && !this.unmarked(a)) reach(a, F[0], F[1]) }
        if (this.unmarked(a)) continue;
        const o = mark(T, i++);
        o.id = a.id; o.kind = this.kindOf(a); o.alerted = a.state === 'alarm'; o.special = a.special; o.dist = dist; o.occluded = !a.visible; o.lost = this.t - (a.seenT ?? -9) > .45; o.label = a.def.label || KIND[o.kind] || '';
        o.hidden = calm;                                                   // 섞여 있는 적: 놀라거나 들여다보기 전에는 눈으로 가려내야 한다
        this.project(a.pos.x, top, a.pos.z, o.screen);
      } else if (a.side !== 'enemy' && a.def.marked !== false) {
        const o = mark(Q, j++);
        o.id = a.id; o.label = a.def.label || ''; o.side = a.side; o.hp = null;
        this.project(a.pos.x, top, a.pos.z, o.screen);
      }
    }
    for (const v of this.vehicles.list) {
      if (v.gone || v.dead || v.hidden) continue;
      if (v.side !== 'enemy') {
        if (v.def.marked === false) continue;
        const o = mark(Q, j++);
        o.id = v.id; o.label = v.label || ''; o.side = 'vehicle'; o.hp = v.hp / v.hp0;
        this.project(v.pos.x, v.pos.y + v.size[1] + .5, v.pos.z, o.screen);
        continue;
      }
      if ((v.bailed && this.w.kind !== 'tube') || v.def.marked === false) continue;
      const o = mark(T, i++);
      o.id = v.id; o.kind = v.tank ? 'tank' : v.ship ? 'ship' : 'vehicle'; o.alerted = false; o.hidden = false; o.special = !!v.special; if (ri++ % 7 === this.rays || v.vis == null) v.vis = this.seenV(v, eye); if (v.vis) v.seenT = this.t; o.occluded = !v.vis; o.lost = this.t - (v.seenT ?? -9) > .45; o.dist = Math.round(v.pos.distanceTo(P.pos)); o.label = v.label || KIND[o.kind];
      this.project(v.pos.x, v.pos.y + v.size[1] + .5, v.pos.z, o.screen);
      const A = this.angleTo(v.pos.x, v.pos.y + v.size[1] * .45, v.pos.z), d = Math.hypot(wrapAngle(A[0] - ay), A[1] - ap) / (Math.max(v.size[2], 3) * .5 / Math.max(20, o.dist));
      if (d < 1.2 && range == null) { range = o.dist; near = Math.min(near, d) }
      if (d < (S.scope.aim?.of === v.id ? 2.4 : v.ship ? 1.6 : 1.1) && v.vis && (!on || /tube|naval/.test(this.w.kind))) on = v;             // 함포·로켓포는 배와 전차를 먼저 알린다
      else if (wide && v.vis && (big || !v.tank && !v.ship)) reach(v, A[0], A[1]);
    }
    if (!def.noFire && !/glass|auto/.test(w.kind)) for (const t of this.things(eye)) {
      if (!t.alive) continue; const d = t.d, A = this.angleTo(d.center.x, d.center.y, d.center.z), hw = Math.max(d.size.x, d.size.z) * .5, off = Math.max(Math.abs(wrapAngle(A[0] - ay)) * t.dist / hw, Math.abs(A[1] - ap) * t.dist / (d.size.y * .5));
      if (t.goal) { const o = mark(T, i++); o.id = t.id; o.kind = 'thing'; o.alerted = true; o.hidden = false; o.special = true; o.occluded = o.lost = !t.visible; o.dist = t.dist; o.label = t.label; this.project(d.center.x, d.center.y + d.size.y * .5 + .25, d.center.z, o.screen) }
      if (!t.visible) continue; if (off < .9 && range == null) range = t.dist; if (off < onK * (t.goal ? 1 : .45)) { onK = off; on = t } else if (wide && t.goal) reach(t, A[0], A[1]);
    }
    T.length = i; Q.length = j; this.near = near;

    on ||= far;
    S.scope.aim = on && s.k > .8 && !def.noFire ? this.aimBox(on, this.aimTag(on, S.scope.aim), eye, S.canFire) : null;
    this.syncScope(S, eye, ad, range);
    const W = this.windAt([0, 0, -100], this.t), sy = Math.sin(P.yaw), cy = Math.cos(P.yaw);
    S.wind.speed = +Math.hypot(W[0], W[2]).toFixed(1); S.wind.dir = Math.atan2(-W[0] * sy - W[2] * cy, W[0] * cy - W[2] * sy); S.scope.wind = +(W[0] * cy - W[2] * sy).toFixed(1);   // 조준경 안의 바람은 옆바람만: 오른쪽이 +, 왼쪽이 -

    const O = this.script.obj;
    if (S.objectives.length !== O.length) S.objectives = O.map(pub);
    O.forEach((o, k) => { const t = S.objectives[k]; t.n = o.n; t.of = o.of; t.done = o.done; t.fail = o.fail });
    if (S.supports.length !== this.supports.length) S.supports = this.supports.map(u => ({...u}));
    this.supports.forEach((u, k) => { S.supports[k].left = u.left; S.supports[k].cd = +u.cd.toFixed(1) });
    S.mounted = w.kind === 'auto' ? {heat: P.heat, over: P.over, belt: P.mag, max: w.mag} : null;
    const ob = this.obs;
    S.obs = def.obs ? {phase: ob?.phase || 'mark', eta: ob?.eta || 0, left: ob?.left ?? def.obs.shots ?? 4, corr: ob?.corr ? {x: ob.corr[0], y: ob.corr[1]} : null} : null;
    S.bullet = this.bc.on ? this.bulletInfo : null;
    S.score = this.tally.hits * 100 + this.tally.downs * 50;
  },

  // 겨눈 적의 이름과 맞힐 곳. 사람은 몸통, 전차는 옆과 뒤·궤도, 트럭은 엔진과 연료통
  aimTag(o, t) {
    t = t || {id: 0, name: '', where: ''}; if (t.id === o.id) return t; t.id = o.id; t.thing = !!o.thing;
    if (o.thing) { t.name = o.label; t.where = ''; t.man = 0; return t }
    if (o.def && o.size) { const big = /tube|naval/.test(this.w.kind); t.name = o.label || KIND[o.tank ? 'tank' : o.ship ? 'ship' : 'vehicle']; t.where = o.tank ? (big ? '옆·뒤·궤도를 맞히기' : (g => g ? g.name + ' 부르기' : '총탄은 튕깁니다')(this.supports?.find(u => u.left > 0 && /mortar|artillery|air/.test(u.id)))) : o.ship ? (big ? '옆면을 맞히기' : '노 젓는 병사를 맞히기') : big ? '한 발이면 멈춤' : /fuel/.test(o.type) || o.def.cargo === 'fuel' ? '기름통을 맞히기' : /gun|how/.test(o.type) ? (o.def.cargo ? '옆에 쌓은 탄약 맞히기' : '포 옆의 병사 맞히기') : o.def.cargo === 'ammo' ? '짐칸의 탄약 맞히기' : '엔진이나 연료통 맞히기'; t.man = 0 }
    else { t.name = o.def.label || KIND[this.kindOf(o)] || ''; t.where = this.w.kind === 'glass' ? '원 안에 담기' : ''; t.man = /tube|naval|glass/.test(this.w.kind) ? 0 : 1 }
    return t;
  },
  // 네모 = 점을 놓을 자리. 총알이 날아가는 동안의 걸음과 바람, 낙차를 풀어(aimSolve) 그만큼 옮겨 그린다. 그래서 네모 안에 점을 넣고 쏘면 진짜 탄도로 맞는다.
  //   사람은 지금 보이는 부분(가슴, 가렸으면 머리), 차와 배는 맞힐 곳. 어려움에서는 네모가 몸에 그대로 붙고, 앞을 겨누는 셈은 스스로 한다
  // hot = 지금 쏘면 정말 맞는가. 길이 막히지 않았고, 점이 네모 안이거나 이대로 날아가도 닿을 때만 켠다. 우리 편이 걸려 있으면 켜지지 않는다
  aimBox(o, t, eye, can) {
    const g = this.gfx, veh = !!(o.def && o.size) || !!o.thing, kind = this.w.kind, n = this._bn = (this._bn || 0) + 1, fresh = t.of !== o.id, big = /tube|naval/.test(kind);
    if (!g._fov) return t;
    if (fresh) { t.of = o.id; t.hotT = -9; t.clear = false; t.dir = null; t.box ||= {x: 0, y: 0, w: 0, h: 0, lx: 0, ly: 0}; (this._off ||= new THREE.Vector3()).set(0, 0, 0); (this._to ||= new THREE.Vector3()).set(0, 0, 0) }
    this._aimAt = o;
    if (fresh || n % 6 === 0 && n > (t.keep || 0)) {
      if (o.thing) t.part = ''; else if (veh) t.part = this.vehPart(o, eye, fresh ? -1 : t.part);
      else {                                                                                               // 보이던 곳을 되도록 지킨다. 가슴이 네 번 거듭 보이면 가슴으로
        const see = k => !this.phys.blocked(eye, o.point(_b, k).toArray(), L.STATIC | L.VEH, .3);
        if (fresh || !SEEN.includes(t.part) || !see(t.part)) { t.part = SEEN.find(see) || 'chest'; t.up = 0 } else if (t.part !== 'chest') { t.up = see('chest') ? (t.up || 0) + 1 : 0; if (t.up > 3) { t.part = 'chest'; t.up = 0 } }
      }
    }
    const dist = Math.max(8, o.pos.distanceTo(this.player.pos)), ppm = g.cssH * .5 / (dist * Math.tan(g._fov * DEG / 2)), u = g.u; let Z = this.aimSpot(o, t.part, _b);
    const shoots = this.ammo && !/glass|auto/.test(kind) && !(o.tank && !big), help = this.aimHelp();
    if (shoots && (fresh || n % 6 === 3)) {
      this.aimSolve(o, t, _b.toArray(), help);
      // 막혔으면(총 방패, 흙자루) 다른 곳을 하나씩 돌아가며 본다. 닿는 곳을 찾으면 네모를 그리로 옮겨 잠시 둔다
      if (help && !veh && !t.clear) { const k = SEEN[t.alt = ((t.alt | 0) + 1) % 3]; if (k !== t.part) { this.aimSpot(o, k, _e); this.aimSolve(o, t, _e.toArray(), help); if (t.clear) { t.part = k; t.keep = n + 36; Z = this.aimSpot(o, k, _b) } } }
      if (fresh) this._off.copy(this._to);
    }
    const B = t.box; this.project(_b.x, _b.y, _b.z, B); B.lx = B.x; B.ly = B.y;
    if (shoots) { this._off.lerp(this._to, .3); this.project(_b.x + this._off.x, _b.y + this._off.y, _b.z + this._off.z, B) }
    const top = o.ship ? 104 : 74; B.w = clamp(Z[0] * ppm, 12 * u, top * u); B.h = clamp(Z[1] * ppm, 12 * u, top * u);
    const dx = Math.abs(B.x - g.cssW / 2), dy = Math.abs(B.y - g.cssH * (g._pp ?? .46));
    if (shoots) {
      if (help && t.clear && dx < B.w && dy < B.h) t.hotT = this.t;
      // 네모 밖이라도 가까우면 이대로 날아갔을 때 닿는지 본다(머리를 노릴 때). 네 프레임에 한 번, 표적 바로 뒤까지만 날려 본다
      else if (can && n % 4 === 0 && dx < B.w * 3 + 34 * u && dy < B.h * 3 + 34 * u && !(veh && Math.abs(o.speed || 0) > 1.5)) { const r = this.predict([this.player.pos.x, this.player.pos.y - .045, this.player.pos.z], this.fireDir(0), dist + 60); if (this.counts(o, r)) t.hotT = this.t }
    }
    t.help = shoots && help; t.fixed = shoots ? (help && t.part === -1 ? '정면은 튕깁니다' : '') : t.where; t.busy = !can; t.hot = can && this.scope.ready && this.t - t.hotT < (help && t.clear && dx < B.w * 1.6 + 10 * u && dy < B.h * 1.6 + 10 * u ? .32 : .1);
    return t;
  },
  // 네모가 가리키는 곳(월드 자리를 out 에)과 그 반너비·반높이(m)
  aimSpot(o, part, out) {
    if (o.thing) { out.copy(o.pos); return [Math.min(1.5, Math.max(o.d.size.x, o.d.size.z) * .5), Math.min(1.1, o.d.size.y * .5)] }
    if (!(o.def && o.size)) { const q = HALF[part] || HALF.chest; o.point(out, part || 'chest'); if (o.flat) return [.32, .22]; out.y -= q[2]; return q }
    const z = typeof part === 'number' ? o.m?.zones?.[part] : part && o.m?.zones?.find(z => z.name === part); let hw, hh;
    if (z && typeof part === 'number') { const P = this.player.pos, a = Math.atan2(P.x - o.pos.x, P.z - o.pos.z) - o.yaw; z.box.getSize(_c); z.box.getCenter(out); hw = Math.min(1.7, (Math.abs(Math.cos(a)) * _c.x + Math.abs(Math.sin(a)) * _c.z) * .5) * .86; hh = _c.y * .43 }
    else if (z) { z.box.getSize(_c); z.box.getCenter(out); hw = Math.max(_c.x, _c.z) * .5; hh = _c.y * .5 } else if (o.ship) { const P = this.player.pos, a = Math.atan2(P.x - o.pos.x, P.z - o.pos.z) - o.yaw; hw = Math.max(o.size[0] * .5, Math.abs(Math.sin(a)) * o.size[2] * .5) * .56; hh = o.size[1] * .3; out.set(0, o.size[1] * .42, 0) }     // 배는 보이는 옆면의 가운데 절반 남짓
    else { hw = Math.min(o.size[2], 5) * .32; hh = o.size[1] * .34; out.set(0, o.size[1] * .48, 0) }
    out.applyMatrix4(o.group.matrixWorld); return [hw, hh];
  },
  // 조준 도움을 쓰는가(쉬움·보통)
  aimHelp() { return this.settings.aimHelp ?? this.diff.assist > .3 },
  // p(맞힐 곳, 월드)에 닿게 쏘는 방향을 푼다 -> t.dir 총구 방향, t.clear 그 길이 트였는가, this._to 점을 놓을 자리가 p 에서 얼마나 떨어졌나(m)
  aimSolve(o, t, p, help) {
    const P = this.player.pos, from = [P.x, P.y - .045, P.z], b = mover(o), s = Math.abs(b.speed || 0) < .05 ? 0 : b.speed, v = [-Math.sin(b.yaw) * s, s ? o.vy || 0 : 0, -Math.cos(b.yaw) * s];
    const S = solveAim(this.ammo, from, p, v, {atm: this.atm, wind: a => this.windAt(a, this.t), iter: 5});
    t.dir = null; t.clear = false; if (!S?.ok) { this._to.set(0, 0, 0); return }
    const yaw = Math.atan2(-S.dir[0], -S.dir[2]), pit = Math.asin(clamp(S.dir[1], -1, 1)) - this.zeroA, D = Math.hypot(p[0] - P.x, p[1] - P.y, p[2] - P.z), c = Math.cos(pit);
    if (help) this._to.set(P.x - Math.sin(yaw) * c * D - p[0], P.y + Math.sin(pit) * D - p[1], P.z - Math.cos(yaw) * c * D - p[2]); else this._to.set(0, 0, 0);
    if (!help) return;
    const lead = t.lead = [p[0] + v[0] * S.tof, p[1] + v[1] * S.tof, p[2] + v[2] * S.tof]; t.tof = S.tof;
    if (o.thing) t.clear = meets(o, this.predict(from, S.dir, D + 40)); else if (o.tank && this.ammo.heat) t.clear = t.part >= 0 && !this.phys.blocked(from, lead, L.STATIC, 1.6) && this.vehicles.pierces(o, [p[0] - S.dir[0] * 6, p[1] - S.dir[1] * 6, p[2] - S.dir[2] * 6], S.dir);
    else if (o.def && o.size) t.clear = this.w.kind === 'naval' || !this.phys.blocked(from, lead, L.STATIC, 1.2); else t.clear = solid(this.predict(from, S.dir, D + 40));
    if (t.clear) { _c.set(lead[0] - P.x, lead[1] - P.y, lead[2] - P.z).normalize(); if (this.blockedBy(_c)) t.clear = false }
    if (t.clear) t.dir = S.dir;
  },
  // 이 탄이 표적에 닿아 값을 하는가: 대전차탄은 전차를 뚫거나 궤도를 끊어야 한다
  counts(o, r) { return meets(o, r) && (!(o.tank && this.ammo?.heat) || !r.dir || this.vehicles.pierces(o, r.point, r.dir)) },
  // 차에서 맞힐 곳: 기름차는 통, 짐차는 짐, 나머지는 엔진. 가렸으면 드러난 곳. 전차는 뚫리는 곳(구역의 번호, 없으면 -1), 배는 통째로
  vehPart(v, eye, keep) {
    if (v.tank && this.ammo?.heat) return this.vehicles.weakSpot(v, eye, typeof keep === 'number' ? keep : -1);
    if (v.tank || v.ship || /tube|naval/.test(this.w.kind)) return '';
    const Z = v.m?.zones || [], want = /fuel/.test(v.type) ? 'fuel' : v.def.cargo ? 'cargo' : 'engine';
    for (const k of [want, 'cargo', 'engine', 'body']) { const z = Z.find(z => z.name === k); if (z && !this.phys.blocked(eye, z.box.getCenter(_b).applyMatrix4(v.group.matrixWorld).toArray(), L.STATIC, .9)) return k }
    return '';
  },

  // 조준경 안의 숫자: 거리, 올림·옆 조준(밀), 사선이 막혔는지. 여섯 프레임에 한 번 잰다.
  syncScope(S, eye, ad, range) {
    const o = S.scope, s = this.scope, w = this.w, P = this.player;
    o.on = s.k > .5; o.k = s.k; o.latched = !!this.latched; o.zoom = w.mag_label || ''; o.breath = s.breath;
    if (o.on && (this._rg = (this._rg || 0) + 1) % 6 === 0) {
      if (range != null) o.range = range;
      else { const p = this.phys.ray(eye, [ad.x, ad.y, ad.z], 1600, {mask: L.STATIC | L.SOFT | L.VEH}); o.range = p ? Math.round(p.t) : 0 }
      o.blocked = w.kind === 'glass' ? null : this.def.noFire || this.blockedBy(ad.clone());
      if (this.ammo && o.range > 20) {
        const W = this.windAt([0, 0, 0], this.t), cross = W[0] * Math.cos(P.yaw) - W[2] * Math.sin(P.yaw);
        const h = holdMil(this.ammo, Math.min(1500, o.range), {atm: this.atm, cross, elev: this.zeroA});
        o.hold.up = +h.up.toFixed(2); o.hold.side = +h.side.toFixed(2); o.tof = +h.tof.toFixed(2);
      }
    }
    if (!o.on) o.blocked = null;
    const R = this.gfx.lensR(); o.cx = this.gfx.cssW / 2; o.cy = this.gfx.cssH * this.gfx._pp; o.r = R;
  },
};
