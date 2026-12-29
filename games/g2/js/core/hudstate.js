// 화면(HUD)이 읽는 값 state 를 매 프레임 채운다. 객체는 다시 만들지 않고 같은 것을 고쳐 쓴다(쓰레기 수집으로 끊기지 않게).
import * as THREE from 'three';
import {wrapAngle, DEG, clamp} from './util.js';
import {holdMil} from './ballistics.js';
import {L} from './physics.js';
import {pub} from './objectives.js';

const _v = new THREE.Vector3(), _d = new THREE.Vector3();
const mark = (list, i) => list[i] || (list[i] = {id: 0, screen: {x: 0, y: 0, vis: false}});

// 표시에 붙이는 이름: 병사는 하는 일, 탈것은 종류
const KIND = {mg: '기관총 사수', officer: '지휘관', sniper: '저격수', tank: '전차', ship: '배', vehicle: '차량'};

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
  kindOf(a) { return a.ai === 'gunner' && a.wname === 'mg' ? 'mg' : /officer/.test(a.type) ? 'officer' : a.wname === 'sniper' ? 'sniper' : 'soldier' },

  syncState() {
    const S = this.state, P = this.player, s = this.scope, g = this.gfx, w = this.w, def = this.def;
    g.camera.updateMatrixWorld();
    S.t = this.t; S.phase = this.phase; S.ammo = P.mag; S.mag = w.mag; S.reserve = P.reserve;
    S.health = Math.round(P.health); S.cover = +P.duck.toFixed(2); S.exposure = +this.exposure.toFixed(2);
    S.reloading = P.reload > 0 ? 1 - P.reload / P.reloadMax : 0; S.cycle = P.cycle > 0 ? P.cycle / (P.cycleMax || 1) : 0;
    S.canFire = P.cycle <= 0 && P.reload <= 0 && P.mag > 0;
    S.timeLeft = def.time ? Math.max(0, def.time - this.fightT) : null; S.lens = this.lens; S.alarmed = !!this.alarmed;

    const eye = [P.pos.x, P.pos.y, P.pos.z], ad = this.aimDir(_d), ay = Math.atan2(-ad.x, -ad.z), ap = Math.asin(ad.y);
    const cone = (this.lensFov || 6) * DEG * .18, T = S.targets, Q = S.protected;
    this.rays = (this.rays + 1) % 7; let ri = 0;
    let i = 0, j = 0, near = 9, range = null, onK = 1, on = null;                    // on: 지금 겨눈 적(가운데 점이 몸 위에 있을 때)
    for (const a of this.actors) {
      if (a.down || a.gone) continue;
      const top = a.pos.y + a.crown();
      if (a.side === 'enemy' && !a.safe) {
        // 보이는지는 한 사람을 일곱 장면에 한 번씩, 돌아가며 잰다
        if (ri++ % 7 === this.rays || a.visible == null) a.visible = this.seen(a, eye);
        if (a.visible) a.seenT = this.t;                                   // 마지막으로 보인 때
        const dist = Math.round(a.pos.distanceTo(P.pos)), A = this.angleTo(a.pos.x, a.pos.y + a.mid(), a.pos.z), d = Math.hypot(wrapAngle(A[0] - ay), A[1] - ap) / cone;
        if (d < near && a.visible) { near = d; if (d < .8) range = dist }
        const calm = !!a.def.quiet && a.state === 'calm' && !a.known, off = Math.max(Math.abs(wrapAngle(A[0] - ay)) * dist / .5, Math.abs(A[1] - ap) * dist / (a.low || a.flat ? .62 : 1.05));
        // 우리 줄에 섞인 적: 조준경으로 0.5초 들여다보면 누구인지 안다. 그때부터 붉은 표시와 '적' 이라는 말이 뜬다
        if (calm) { if (s.k > .5 && off < 1 && a.visible) { a.eyeN = (a.eyeN || 0) + clamp(this.t - (a.eyeT ?? this.t), 0, .1); a.eyeT = this.t; if (a.eyeN > .5) a.known = true } else a.eyeT = undefined }
        else if (off < onK && a.visible) { onK = off; on = a }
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
      if (d < .9 && v.vis && (!on || /tube|naval/.test(this.w.kind))) on = v;             // 함포·로켓포는 배와 전차를 먼저 알린다
    }
    T.length = i; Q.length = j; this.near = near;

    S.scope.aim = on && s.k > .5 ? this.aimTag(on, S.scope.aim) : null;
    this.syncScope(S, eye, ad, range);
    const W = this.windAt([0, 0, -100], this.t), sy = Math.sin(P.yaw), cy = Math.cos(P.yaw);
    S.wind.speed = +Math.hypot(W[0], W[2]).toFixed(1); S.wind.dir = Math.atan2(-W[0] * sy - W[2] * cy, W[0] * cy - W[2] * sy); S.scope.wind = S.wind.speed;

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
    t = t || {id: 0, name: '', where: ''}; if (t.id === o.id) return t; t.id = o.id;
    if (o.def && o.size) { const big = /tube|naval/.test(this.w.kind); t.name = o.label || KIND[o.tank ? 'tank' : o.ship ? 'ship' : 'vehicle']; t.where = o.tank ? (big ? '옆·뒤·궤도를 맞히기' : (g => g ? g.name + ' 부르기' : '총탄은 튕깁니다')(this.supports?.find(u => u.left > 0 && /mortar|artillery|air/.test(u.id)))) : o.ship ? (big ? '옆면을 맞히기' : '노 젓는 병사를 맞히기') : big ? '한 발이면 멈춤' : /fuel/.test(o.type) || o.def.cargo === 'fuel' ? '기름통을 맞히기' : /gun|how/.test(o.type) ? (o.def.cargo ? '옆에 쌓은 탄약 맞히기' : '포 옆의 병사 맞히기') : o.def.cargo === 'ammo' ? '짐칸의 탄약 맞히기' : '엔진이나 연료통 맞히기'; t.man = 0 }
    else { t.name = o.def.label || KIND[this.kindOf(o)] || ''; t.where = ''; t.man = /tube|naval/.test(this.w.kind) ? 0 : 1 }
    return t;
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
