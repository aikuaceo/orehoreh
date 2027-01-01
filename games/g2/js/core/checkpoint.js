// 되돌림 자리: 싸우는 동안 4초마다 상태를 남겨 두었다가, 실패하면 약 20초 앞에서 다시 시작한다(m.retry()).
// 사람은 새로 세우고, 살아 있던 탈것과 부서지기 전의 물건을 되살리고, 날던 탄·파편·연기·예약된 일은 비운다.
import {Actor} from './ai.js';

const EVERY = 4, KEEP = 14, BACK = 20;                 // 남기는 간격(초), 간직하는 개수, 되감는 시간(초)
const VKEYS = ['s', 'off', 'speed', 'want', 'hp', 'mobil', 'yaw', 'turretYaw', 'gunPitch', 'gunT', 'smoke', 'fuelHits', 'cargoHits', 'bailed', 'scored', 'arrived', 't', 'hits', 'hidden', 'stopped', 'dodged', 'dodgeSide', 'seenT', 'def', 'side'];       // def, side: 대본이 도중에 바꾼 것(멈출 자리, 편)도 그때로
const copy = x => JSON.parse(JSON.stringify(x));
const CALLS = ['_cn', 'hints'];      // 몇 번 말했는지를 세는 셈: 시계와 함께 되돌린다

export const Checkpoint = {
  keepSnapshot(dt) {
    if (this.phase !== 'fight' && this.phase !== 'scope') return;
    this.snapT = (this.snapT ?? 0) - dt;
    // 지원 포격처럼 꼭 이어져야 할 일이 예약되어 있으면 조금 기다린다
    if (this.snapT > 0 || this.timers.some(x => x.must)) return;
    this.snapT = EVERY;
    (this.snaps ||= []).push(this.snapshot());
    if (this.snaps.length > KEEP) this.snaps.splice(1, 1);  // 맨 처음(시작 자리)은 늘 남긴다
  },

  snapshot() {
    const P = this.player, S = this.script, G = this.gfx.grade;
    return {
      sky: {k: this.skyK || 0, dawn: this._dawn, fogTo: this.fogTo, fog: G.fog.density, exposure: G.exposure, wind: {...this.wind}},
      t: this.t, fightT: this.fightT, seed: this.R.get(), alarmed: !!this.alarmed, exposure: this.exposure, smokes: this.smokes || 0, w: this.w.id,
      wx: this.wx ? [...this.wx] : null,
      tally: copy(this.tally), downIds: [...this.downIds], lost: {...this.lost}, flags: {...this.flags}, spawned: {...this.spawned}, groups: copy(this.groups),
      player: {health: P.health, mag: P.mag, reserve: P.reserve, heat: P.heat, wy: P.wy, wp: P.wp},
      supports: this.supports.map(s => ({left: s.left, cd: s.cd, used: s.used})), pending: [...this.pending], obs: this.obs ? {...copy({...this.obs, last: null}), phase: 'mark', eta: 0} : null,
      reached: {...S.reached}, unfinished: this.unfinished, obj: S.obj.map(o => ({n: o.n, of: o.of, done: o.done, fail: o.fail})), items: S.items.map(i => ({fired: i.fired, last: i.last})),
      blasts: copy(this.blasts || []), calls: CALLS.map(k => this[k]), told: this.destr.map(d => d.told),
      flares: (this.flares || []).map(f => ({p: [...f.p], left: f.t - this.t})),
      actors: this.actors.filter(a => a.alive).map(a => a.save()),
      vehicles: this.vehicles.list.filter(v => !v.gone).map(v => ({v, id: v.id, def: v.def, dead: v.dead, st: Object.fromEntries(VKEYS.map(k => [k, v[k]]))})),
      broken: new Set(this.destr.filter(d => d.dead)), hpD: this.destr.map(d => d.hp),
    };
  },
  canRetry() { return !!this.snaps?.length },

  // back = 몇 초 앞으로. 처음부터 다시 하려면 retry(1e9)
  async retry(back = BACK) {
    if (!this.snaps?.length || this.busyRetry) return false;
    this.busyRetry = true;
    const T = this.fightT - back;
    let i = 0;
    while (i < this.snaps.length - 1 && this.snaps[i + 1].fightT <= T) i++;
    const s = this.snaps[i];
    this.snaps.length = i + 1;
    this.setPhase('load'); this.fxv.dark = 1; this.fadeOut = 1;
    await this.restore(s);
    if (this.dead) return false;
    this.fadeOut = 0; this.busyRetry = false; this.retries = (this.retries || 0) + 1;
    this.setPhase('fight'); this.syncState();
    this.emit('retry', {t: Math.round(s.fightT), n: this.retries});
    for (const o of this.script.obj) this.emit('objective', {id: o.id, text: o.text, n: o.n, of: o.of, done: o.done, fail: o.fail});
    return true;
  },

  async restore(s) {
    const P = this.player, S = this.script;
    // 1) 비우기
    this.bc.reset(); this.timers.length = 0; this.clearSky(); this.shots.live.length = 0; this.fading = []; this.screens = []; this.glints?.clear(); this.fx.clear?.(); this.flares = []; this.stops = [];
    for (const a of this.actors) a.leave();
    this.actors = []; this.phys.clearBodies(); for (const c of this.covers) c.used = null;
    // 2) 숫자
    this.t = s.t; this.fightT = s.fightT; this.R.set(s.seed); this.alarmed = s.alarmed; this.exposure = Math.min(.4, s.exposure); this.smokes = s.smokes;
    this.tally = copy(s.tally); this.downIds = new Set(s.downIds); this.lost = {...s.lost}; this.flags = {...s.flags}; this.spawned = {...s.spawned}; this.groups = copy(s.groups); this.pending = [...s.pending]; this.obs = s.obs ? copy(s.obs) : null;
    this.blasts = copy(s.blasts); CALLS.forEach((k, i) => { this[k] = s.calls[i] }); this.destr.forEach((d, i) => { d.told = s.told[i] });
    S.ended = null; S.reached = {...s.reached}; S.obj.forEach((o, k) => Object.assign(o, s.obj[k])); S.items.forEach((o, k) => Object.assign(o, s.items[k]));
    this.supports.forEach((u, k) => Object.assign(u, s.supports[k]));
    this.result = null; this.endInfo = null; this.endSlow = 0; this.slow = 1; this.slowTill = 0; this.chance = null; this.chainRun = null; this.lostT = -99; this._cs = this._cm = this._gr = this._rf = this.hintT = S.comfortT = undefined; this.nadeT = 0; this.auto.skip = {}; this.unfinished = s.unfinished; this.shake = 0; this.hb = false; Object.assign(this.fxv, {blur: 0, flash: 0, hurt: 0, gray: 0, ca: 0, zoom: 0, dof: 0});
    if (this.w.id !== s.w) await this.setWeapon(s.w);
    Object.assign(P, s.player, {yaw: s.player.wy, pitch: s.player.wp, health: Math.max(70, s.player.health), hurtT: 9, cycle: 0, reload: 0, firing: false, over: false, wantDuck: false, stress: 0});
    if (P.mag < this.w.mag && P.reserve > 0) { const n = Math.min(this.w.mag - P.mag, P.reserve); P.mag += n; P.reserve -= n }
    this.wantAim = false; this.latched = false; this.queued = false; this.lull = 0; this.scope.want = 0; this.scope.k = 0; this.lowerAt = 0;
    // 하늘과 안개와 바람도 그때로(날이 밝은 뒤에 되감으면 밤이 환한 채로 남았다)
    if ((this.skyK || 0) !== s.sky.k) this.env.setTime?.(s.sky.k);
    this._dawn = s.sky.dawn; this.fogTo = s.sky.fogTo; Object.assign(this.wind, s.sky.wind); this.gfx.grade.fog.density = s.sky.fog; this.gfx.grade.exposure = s.sky.exposure; this.gfx.applyGrade();
    // 3) 부서지기 전의 물건
    this.destr.forEach((d, k) => { if (d.dead && !s.broken.has(d)) this.rebuildDestr(d); d.hp = s.hpD[k]; d.fuse = null; d.fire = null; d.shots = 0 });
    // 4) 탈것
    await this.vehicles.restore(s.vehicles, VKEYS);
    if (this.dead) return;                                     // 되감는 사이에 임무를 떠났다
    // 5) 사람
    for (const a of s.actors) this.actors.push(Actor.load(this, a));
    // 길 끝에 닿아 곧 떠나려던 사람과 차는 여기서 보낸다: 떠날 예약이 지워져서, 남은 차가 뒤차의 길을 막았다
    for (const v of this.vehicles.list) if (v.arrived && !v.dead && v.side !== 'enemy' && v.def.leave !== false) this.vehicles.vanish(v);
    for (const a of this.actors) if (a.arrived && !a.seat && a.path && a.path.len - a.ps < .9 && a.def.stay !== true && (a.side !== 'enemy' || this.def.breachLeave !== false && /assault|cross/.test(a.ai))) a.leave();
    for (const f of s.flares) this.flare(f.p, {life: Math.max(3, f.left)});
    const V = this.variant; this.wxIn = false; if (s.wx) this.setWeather(...s.wx); if (/mist|fog/.test(V.weather || '')) this.fx.mist?.(V.intensity ?? .5);
    this.attachAmbience(); this.phys.flush(); this.audio.music?.(this.musicNow());
  },
};
