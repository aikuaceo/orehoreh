// 방어선 — 전투 시뮬레이션의 중심. 화면 없이도 돈다(Node 에서 균형 시험).
//   const w = new World({stage, army, seed, difficulty}); w.start(); w.step() 을 1/30초마다 부른다.
//   같은 씨앗, 같은 명령이면 결과가 같다. 그림 쪽은 w.ev(사건 고리)와 몸들의 위치를 읽기만 한다.
import {Unit, S, initUnit} from './unit.js';
import {DT, Hash, moveBodies, collide, solids, push, query} from './physics.js';
import {buildMap, addProp, rebuildNav, rebuildCovers, walkable, T, NS, TI} from './map.js';
import {Field, flood, cellOf, nearFree} from './nav.js';
import {Shot, stepShots, explode, hitProp} from './combat.js';
import {act, assignCovers, setAn, startAct} from './ai.js';
import {Group, addTo, layout, march, updateGroup, orderMarch, seat, faceAt, slotXY, volleys, FORMS} from './group.js';
import {stepVehicle, wreck} from './vehicles.js';
import {castLeader, castSoldier, stepCasts, wantCast, nudge} from './skills.js';
import {initScript, stepScript, finish, spawnWave} from './script.js';
import {initEvents, stepEvents} from './events.js';
import {initMovers, stepMovers} from './movers.js';
import {Rng} from './rng.js';
import {clamp, TAU} from './geo.js';
import {HULL} from './propdefs.js';
import {TYPES, defaultArmy, PACE, STANCE, STAND, TIMED, AUTO} from '../data/units.js';
import {SKILLS, skillCd} from '../data/skills.js';
import {botStep} from './bot.js';
// 한 걸음 안의 어느 하나가 틀려도 나머지는 이어 간다(pace.js 의 slip). 화면 없이 돌리는 시험에서는 그대로 던져 드러나게 한다
const slip = (where, e) => { const P = globalThis.__pace; if (P?.slip) return P.slip(where, e); throw e; };

export {DT, S};
const MAXU = 340, MAXS = 420, EV = 4096;
export const DIFF = {easy: {ehp: .84, edmg: .8, n: .9}, normal: {ehp: 1, edmg: 1, n: 1}, hard: {ehp: 1.16, edmg: 1.18, n: 1.12}};

export class World {
  constructor({stage, army, seed = 1, difficulty = 'normal', story = false, autoMove = false, autoSkill = true} = {}) {
    this.stage = stage; this.seed = seed; this.rng = new Rng(seed * 104729 + 7); this.M = buildMap(stage.map); const D = DIFF[difficulty] || DIFF.normal, pw = stage.power || 1, no = stage.order || +String(stage.id || '').replace(/\D+/g, '').slice(-2) || 1, eq = Math.floor(no / 6); this.tireK = no < 4 && !stage.endless ? .4 : 1; this.lvFoe = stage.level || Math.max(1, Math.round(1 + (no - 1) * .72)); /* 그 무렵 우리 장비만큼 적도 세진다 */ this.diff = {ehp: D.ehp * pw * (1 + .04 * eq), edmg: D.edmg * (1 + (pw - 1) * .7) * (1 + .035 * eq) * (1 + .03 * eq), n: D.n * (stage.crowd || 1)}; this.difficulty = difficulty; this.useStory = story; this.autoMove = autoMove; this.autoSkill = autoSkill;
    this.t = 0; this.tick = 0; this.phase = 'deploy'; this.over = false; this.win = false; this.stars = 0; this.endT = 0; this.escaped = 0; this.uidN = 0;
    this.units = Array.from({length: MAXU}, (_, i) => new Unit(i)); this.blank = new Unit(-1); this.freeU = Array.from({length: MAXU}, (_, i) => MAXU - 1 - i); this.act = new Array(MAXU); this.actN = 0; this.live = [new Array(MAXU), new Array(MAXU)]; this.liveN = [0, 0]; this.wounded = new Array(MAXU); this.woundN = 0; this.vehs = new Array(60); this.vehN = 0;
    this.shots = Array.from({length: MAXS}, () => new Shot()); this.shotI = 0; this.shotN = 0; this.hash = new Hash(this.M.w, this.M.h, MAXU); this.groups = []; this.gidN = 0; this.squads = []; this.leaders = [];
    this.ev = Array.from({length: EV}, () => ({k: '', x: 0, y: 0, z: 0, a: 0, b: 0, c: 0, u: null, s: null})); this.evN = 0; this.outq = [];
    this.casts = []; this.smokes = []; this.smokeId = 1; this.flares = []; this.fires = []; this.mines = []; this.planes = []; this.chutes = []; this.timers = []; this.repair = []; this.lights = Array.from({length: 24}, () => ({x: 0, y: 0, r: 0, t: 0, T: 1})); this.lightI = 0; this.salvo = {live: false, on: false, t: 0, round: 0}; this.falls = []; this.grit = 1; this.stood = false; this.care = 0; this.cmd0 = 0; this.room = 1;
    const n = this.M.nw * this.M.nh; this.fields = []; this.fcost = new Uint8Array(n); this.crowd = new Uint8Array(n); this.sideField = [new Field(n), new Field(n)]; this.fbudget = 0; this.srcBuf = new Int32Array(MAXU);
    const L = stage.light || 'day', wx = stage.weather; this.dark = L === 'night' ? 1 : L === 'dusk' || L === 'dawn' ? 0 : 0; this.nightR = stage.nightVision || 150; this.fogR = wx === 'fog' ? 235 : wx === 'blizzard' ? 215 : 0; this.wxAcc = wx === 'rain' ? .94 : wx === 'snow' ? .95 : wx === 'blizzard' || wx === 'fog' || wx === 'dust' ? .9 : 1; this.wind = {x: stage.wind ? stage.wind[0] : this.rng.range(-14, 14), y: stage.wind ? stage.wind[1] : this.rng.range(-5, 5)};
    this.stat = {kills: 0, lost: 0, casts: 0, routs: 0, dealt: 0, revived: 0, timed: 0}; this.maxFoe = stage.maxFoe || 125; this.cam = {x: this.M.w / 2, y: this.M.h / 2}; this.shakeV = 0; this.sel = new Set(); this.sayGap = 0; this.form = 'line'; this.startN = 0; this.flareOn = false; this.cmdN = 0;
    this.army = army || defaultArmy({}); this.perk = {cd: 1, heal: 1, cover: 1, reload: 1, ford: 1, ...this.army.perk};   /* 부관이 주는 덤(ui/profile.js 가 넘긴다). 우군과 적에게는 먹히지 않는다 */ initScript(this); initEvents(this); initMovers(this); this.deploy(); for (const q of this.waveList) if (q.hold && q.at === undefined && !q.when) q.at = 0; this.pre();
  }
  // ── 사건 ── 그림·소리 쪽이 읽는 고리. 값만 넣고 새로 만들지 않는다.
  emit(k, x, y, z = 0, a = 0, b = 0, c = 0, u = null, s = null) { const e = this.ev[this.evN++ & (EV - 1)]; e.k = k; e.x = x; e.y = y; e.z = z; e.a = a; e.b = b; e.c = c; e.u = u; e.s = s; }
  out(k, d) { this.outq.push([k, d]); }
  shake(v, x, y) { this.emit('shake', x, y, 0, v); }
  addLight(x, y, r, T) { const l = this.lights[this.lightI++ % this.lights.length]; l.x = x; l.y = y; l.r = r; l.t = T; l.T = T; }
  later(t, fn) { this.timers.push({t, fn}); }
  say(u, kind, p = 1, text) { if (!u || u.civ || this.sayGap > 0 || u.sayT > 0 || (p < 1 && this.rng.next() > p)) return; u.sayT = 9; this.sayGap = .9; this.out('say', {uid: u.uid, kind, text}); }

  // ── 몸 만들기 ──
  spawn(type, side, x, y, o = {}) { if (!this.freeU.length) return null; const u = this.units[this.freeU.pop()]; initUnit(this, u, type, {...o, side, x, y}); return u; }
  civArt(a) { return (this.stage.uniform ? this.stage.uniform === 'winter' : this.M.season === 'winter') ? a.replace(/^civ_(man|woman|elder|child|granny)$/, 'civw_$1').replace(/^porter$/, 'porterw') : a; }      // 겨울 판이면 겨울 옷
  spawnCiv(art, x, y) { art = this.civArt(art); const u = this.spawn('porter', 0, x, y, {art, name: '피란민'}); if (!u) return null; u.civ = true; u.role = 'civ'; u.run = false; u.r = /_child$/.test(art) ? 5.5 : 7; u.sel = false; return u; }
  addGroup(side, name, kind) { const g = new Group(++this.gidN, side, name, kind); this.groups.push(g); return g; }
  join(g, u) { addTo(g, u); }
  relayout(g) { g.dirty = true; layout(g); }
  // 부대를 (x,y) 둘레에 대형으로 세운다. outside 면 지도 밖에서 걸어 들어온다.
  arrange(g, x, y, dir, outside) {
    g.dir = dir; g.cx = x; g.cy = y; layout(g); const M = this.M, c = Math.cos(dir), s = Math.sin(dir), edge = x < 90 || y < 90 || x > M.w - 90 || y > M.h - 90; let vi = 0;
    for (const u of g.units) { const v = u.veh; let f = v ? -(vi / 2 | 0) * 110 : u.ox - 20, q = v ? (vi++ % 2 ? 1 : -1) * (g.units.length > 1 ? 62 : 0) : u.oy; let ux = x + c * f - s * q, uy = y + s * f + c * q; if (outside && edge) { u.exiting = true; if (!v) { const lim = 190; if (Math.abs(q) > lim) { const over = Math.abs(q) - lim; ux = x + c * (f - over) - s * Math.sign(q) * (lim - over % 60); uy = y + s * (f - over) + c * Math.sign(q) * (lim - over % 60); } } } else if (!v) { const o = nearFree(M, ux, uy); if (!walkable(M, ux, uy)) { ux = (o % M.nw + .5) * NS; uy = ((o / M.nw | 0) + .5) * NS; } } u.x = u.px = ux; u.y = u.py = uy; u.gx = ux; u.gy = uy; u.ang = dir; if (v) { v.ang = v.pang = v.tur = v.ptur = dir; u.homeX = ux; u.homeY = uy; } }
    g.ax = x; g.ay = y; g.lastN = g.units.length;
  }
  // ── 우리 군 배치 ── zone [x,y,w,h](타일), face 'N'|'S'|'E'|'W'. 0행이 적 쪽 앞줄
  deploy() {
    const d = this.stage.deploy || {zone: [this.M.tw / 2 - 10, this.M.th - 12, 20, 9], face: 'N'}, [zx, zy, zw, zh] = d.zone.map(v => v * T), ang = {N: -Math.PI / 2, S: Math.PI / 2, E: 0, W: Math.PI}[d.face || 'N'], c = Math.cos(ang), s = Math.sin(ang), cx = zx + zw / 2, cy = zy + zh / 2, vert = Math.abs(s) > .5, W = vert ? zw : zh, H = vert ? zh : zw, [gc, gr] = this.army.grid || [20, 9];
    this.face = ang; this.home = {x: cx, y: cy}; const grid = (col, row) => [((col + .5) / gc - .5) * W, (.5 - (row + .5) / gr) * H];
    // 소대마다 자리와 바라보는 쪽을 따로 줄 수 있다: deploy.squads [[x,y,'N'],[x,y,'E'],[x,y,'S']] (둥근 진지)
    const SP = (d.squads || []).map((p, k) => { const a = {N: -Math.PI / 2, S: Math.PI / 2, E: 0, W: Math.PI}[p[2] || 'N'] ?? p[2] * Math.PI / 180, L = this.army.squads[k]?.soldiers.filter(m => m.pos) || []; let qc = 0, fc = 0; for (const m of L) { const [q, f] = grid(m.pos[0], m.pos[1]); qc += q / L.length; fc += f / L.length; } return {x: p[0] * T, y: p[1] * T, a, qc, fc}; });
    const place = (u, col, row, sp) => { const [q, f] = grid(col, row); let x = cx + c * f - s * q, y = cy + s * f + c * q; if (sp) { const cc = Math.cos(sp.a), ss = Math.sin(sp.a); x = sp.x + cc * (f - sp.fc) - ss * (q - sp.qc); y = sp.y + ss * (f - sp.fc) + cc * (q - sp.qc); } const o = nearFree(this.M, x, y); if (!walkable(this.M, x, y)) { x = (o % this.M.nw + .5) * NS; y = ((o / this.M.nw | 0) + .5) * NS; } u.x = u.px = u.gx = x; u.y = u.py = u.gy = y; u.ang = sp ? sp.a : ang; };
    const A = this.army, ns = A.squads.length; let any = false;
    A.squads.forEach((q, k) => { const g = this.addGroup(0, q.name || `${k + 1}소대`, 'squad'); const sp = SP[k]; g.dir = sp ? sp.a : ang; g.mode = 'defend'; g.morale = 85; this.squads.push({id: k, name: g.name, g, max: 0}); for (const m of q.soldiers) { const t = TYPES[m.type] ? m.type : 'rifle', u = this.spawn(t, 0, cx, cy, {uid: m.uid, name: m.name, level: m.level, art: m.art, portrait: m.portrait, mods: m.mods, ang, skill: m.skill === undefined ? TYPES[t].skill : m.skill && (m.skill.id || m.skill), veh: m.veh}); if (!u) continue; u.sq = k; u.skCd = u.skMax = 6 + this.rng.next() * 6; this.join(g, u); this.squads[k].max++; if (m.pos) { any = true; place(u, m.pos[0], m.pos[1], sp); u.posd = true; } }
      const qx = (k - (ns - 1) / 2) * Math.min(W / ns, 330), fw = H * .24; g.ax = g.cx = cx - s * qx + c * fw; g.ay = g.cy = cy + c * qx + s * fw; if (sp) { g.ax = g.cx = sp.x; g.ay = g.cy = sp.y; } if (!q.soldiers.some(m => m.pos)) { layout(g); for (const u of g.units) { slotXY(this, g, u, this.v2 ||= [0, 0]); u.x = u.px = u.gx = this.v2[0]; u.y = u.py = u.gy = this.v2[1]; } } });
    (A.leaders || []).forEach((m, i) => { const g = this.squads[i === 0 ? Math.min(1, ns - 1) : (i - 1) % ns]?.g || this.addGroup(0, '지휘부', 'squad'), u = this.spawn('officer', 0, g.ax, g.ay, {uid: m.uid, name: m.name, level: m.level, art: m.art, portrait: m.portrait, mods: m.mods, ang, leader: i}); if (!u) return; u.sq = g === this.squads[0]?.g ? 0 : this.squads.findIndex(q => q.g === g); this.join(g, u); const sk = m.skill && (typeof m.skill === 'string' ? {id: m.skill, level: 1} : m.skill), K = sk && SKILLS[sk.id]; const lp = SP[this.squads.findIndex(q => q.g === g)], lc = lp ? Math.cos(lp.a) : c, ls = lp ? Math.sin(lp.a) : s; if (lp) u.ang = lp.a; if (m.pos && !lp) place(u, m.pos[0], m.pos[1]); else { const bk = lp ? 74 : 96; u.x = u.px = g.ax - lc * bk + (i % 2 ? 20 : -20) * -ls; u.y = u.py = g.ay - ls * bk + (i % 2 ? 20 : -20) * lc; if (!walkable(this.M, u.x, u.y)) { const o = nearFree(this.M, u.x, u.y); u.x = u.px = (o % this.M.nw + .5) * NS; u.y = u.py = ((o / this.M.nw | 0) + .5) * NS; } } this.leaders.push({u, uid: u.uid, name: u.name, portrait: u.portrait, skill: K ? {id: sk.id, level: sk.level || 1, cd: K.first ?? K.cd * .3, cdMax: skillCd(sk.id, sk.level) * this.perk.cd, pw: sk.pw || 1, auto: true} : null}); });
    for (const q of this.squads) { const g = q.g; if (any) this.customForm(g); else layout(g); g.lastN = g.units.length; for (const u of g.units) { u.maxN = 1; } } this.startN = this.squads.reduce((a, q) => a + q.g.units.filter(u => !u.veh || true).length, 0);
  }
  // 지금 선 자리를 그대로 대형으로 삼는다
  customForm(g) { let x = 0, y = 0, n = 0; for (const u of g.units) { x += u.x; y += u.y; n++; } if (!n) return; g.ax = g.cx = x / n; g.ay = g.cy = y / n; const c = Math.cos(g.dir), s = Math.sin(g.dir); for (const u of g.units) { const dx = u.x - g.ax, dy = u.y - g.ay; u.ox = dx * c + dy * s; u.oy = -dx * s + dy * c; } g.form = 'custom'; g.formN = n; g.dirty = false; }
  // 전투 시작 전에 지키는 적과 목록을 준비한다
  pre() { this.lists(); this.hash.build(this.act, this.actN); for (const q of this.waveList) if ((q.hold && q.at === 0 && !q.when) || q.pre) { q.done = true; spawnWave(this, q); } this.lists(); this.hash.build(this.act, this.actN); for (const g of this.groups) if (g.side === 0 || g.order === 'hold') { g.covT = 0; updateGroup(this, g); assignCovers(this, g); for (const u of g.units) if (u.cov && !u.veh) { u.x = u.px = u.cov.x; u.y = u.py = u.cov.y; } } this.lists(); this.camAim(); }
  start() { if (this.phase === 'deploy') { this.phase = 'fight'; for (const g of this.groups) if (g.side === 0) { g.sx = g.ax; g.sy = g.ay; g.hold1 ||= {x: g.ax, y: g.ay}; } this.camAim(); } }

  // ── 상태 바꾸기 ──
  setSt(u, s, dur = 0) { const was = u.st; u.st = s; u.sT = 0; u.stDur = dur; if (s === S.FREE) { u.act = ''; u.actU = null; u.rot = 0; u.setT = 0; } if (s === S.AIR) { u.wx = u.wy = 0; if (u.reviver) u.reviver = null; } if (was === S.WOUND) u.reviver = null; }
  impact(a, b, nx, ny, v) {    // 달려와 부딪힌 충격: 무겁고 빠를수록 상대가 밀리거나 넘어진다
    const ca = a.assault || a.chargeT > 0 || a.bugleT > 0 || a.rushT > 0, cb = b.assault || b.chargeT > 0 || b.bugleT > 0 || b.rushT > 0; const one = (u, t, dx, dy) => { const sp = u.vx * dx + u.vy * dy; if (sp < 45 && v < 90) return; const p = u.mass * v * (u.chargeT > 0 ? 1.75 : u.bugleT > 0 ? 1.25 : u.rushT > 0 ? 1.12 : 1); if (t.bumpT > this.t) return; t.bumpT = this.t + .5; const q = p / (t.mass * t.brace); this.hurt(t, v * .085 * (u.chargeT > 0 ? 1.5 : 1), u, 'bump', dx, dy); this.emit('bump', (u.x + t.x) / 2, (u.y + t.y) / 2, 12, Math.atan2(dy, dx), q, 0, t); if (t.side === 0 && t.g && t.g.good === 1 && t.g.goodT > this.t) { u.rushT = 0; u.breath *= .7; push(this, u, -dx * p * .8, -dy * p * .8, .3); push(this, t, dx * p * .3, dy * p * .3, 0); return; }   /* 제때 세운 벽: 달려온 적이 도리어 튕겨 나간다 */ if (q > 118 && t.live) push(this, t, dx * p * 1.15, dy * p * 1.15, q > 175 ? .5 : .32); else if (t.live) push(this, t, dx * p * .75, dy * p * .75, 0); };
    if (ca) one(a, b, nx, ny); if (cb) one(b, a, -nx, -ny);
  }
  rangeMul(u, t) { return (this.wxAcc < 1 ? .5 + this.wxAcc * .5 : 1) * (t && t.level < u.level ? 1.12 : t && t.level > u.level ? .93 : 1) * u.sightMul * (this.stage.reach || 1) * (u.focusM > 1 ? 1.22 : 1); }
  trenchAt(x, y) { return this.M.type[this.M.at(x, y)] === TI.trench; }
  near(u, r, side) { return query(this, u.x, u.y, r, side, this.nq ||= new Array(150)); }
  vehAt(x, y, r) { let b = null, bd = r; for (let i = 0; i < this.vehN; i++) { const v = this.vehs[i]; if (v.side !== 1 || !v.live) continue; const d = Math.hypot(v.x - x, v.y - y); if (d < bd) { bd = d; b = v; } } return b; }

  hurt(u, dmg, by, kind, dx = 0, dy = 0, crit = false) {
    if (!u.live || u.civ || u.actor || this.over && u.side === 0 && this.win) return 0; const g = u.g; let m = u.defMul, guard = false; if (!u.veh) { m *= PACE; if (!u.side && !u.ally) m *= this.grit; if (g && g.good === 1 && g.goodT > this.t) m *= TIMED.guard; if (g && g.mode === 'defend') { m *= u.side ? .75 : STANCE.defend.take + (1.1 - STANCE.defend.take) * clamp((.5 - u.breath) / .35, 0, 1); if (!u.side && kind === 'melee' && u.breath > .3) { guard = this.rng.next() < STANCE.defend.guard; m *= guard ? .28 : 1.5; } }   /* 막기: 열에 넷은 총대로 받아 낸다. 평균으로는 같은 피해 */ else if (g && g.tired) m *= 1 + .55 * g.tired; if (u.rallyT > 0) m *= .6; if (u.chargeT > 0) m *= .82; if (u.bugleT > 0) m *= .9; }
    const d = dmg * m * (by && !by.veh && by.g && by.g.tired ? 1 - .35 * by.g.tired : 1) * (by && by.g && by.g.good === 2 && by.g.goodT > this.t ? TIMED.hit : 1); u.hp -= d; u.taken += d; if (by) { by.dealt += d; if (by.side === 0) this.stat.dealt += d; u.lastBy = by; } u.flash = guard ? .4 : 1; u.hitT = guard ? .12 : .3; if (guard) this.emit('guard', u.x, u.y, u.z + 34, d, Math.atan2(dy, dx), 0, u); else if (d >= .8 && kind !== 'wire' && kind !== 'cold') this.emit('num', u.x, u.y, u.z + (u.veh ? u.veh.def.h : 34), d, crit ? 1 : 0, u.side, u, kind);
    if (u.hp <= 0) { this.fell(u, by, kind, dx, dy); return d; } if (!u.veh && kind === 'bullet' && u.st === S.FREE && !u.assault && u.chargeT <= 0 && d > 12 && this.rng.next() < .16) this.setSt(u, S.STUN, .2); if (u.hp < u.maxHp * .3 && u.side === 0 && u.st === S.FREE) this.say(u, 'low', .12); return d;
  }
  heal(u, v, by) { if (!u.live || u.hp >= u.maxHp) return; const h = Math.min(v, u.maxHp - u.hp); u.hp += h; if (by) by.healed += h; u.healAcc = (u.healAcc || 0) + h; if (u.healAcc > 6) { this.emit('heal', u.x, u.y, 34, u.healAcc, 0, 0, u); u.healAcc = 0; } }
  fell(u, by, kind, dx, dy) {
    if (!u.live) return; u.hp = 0; u.live = false; if (by && by !== u) by.kills++; if (u.tgt) { u.tgt.aimed = Math.max(0, u.tgt.aimed - 1); u.tgt = null; } if (u.cov) { u.cov.taken = 0; u.cov = null; }
    if (u.side === 1) { this.stat.kills++; this.killsBy[u.type] = (this.killsBy[u.type] || 0) + 1; if (by && by.side === 0 && by.live) this.say(by, 'kill', .035); } if (u.veh) { if (u.side === 0) this.out('down', {uid: u.uid, name: u.name}); wreck(this, u); return; }
    const over = kind === 'blast' && dx * dx + dy * dy < 160; u.canWound = u.side === 0 && !u.nowound && !over; u.wasLive = true; if (u.side === 0) { u.reT = 0; } this.emit('fell', u.x, u.y, 0, dx, dy, u.side, u, kind); if (u.st !== S.AIR) { this.setSt(u, S.FALL, .5); setAn(u, 'fall', true); } if (u.side === 0 && !u.canWound) this.lostForGood(u); if (u.type === 'pva_bugler' || u.cls === 'cmd') { if (u.g) u.g.morale -= u.side ? 24 : 10; }
  }
  lostForGood(u) { if (u.gone1) return; u.gone1 = true; this.stat.lost++; if (!u.civ) this.out('down', {uid: u.uid, name: u.name, ally: u.ally}); this.emit('evac', u.x, u.y, 0, 0, 0, 0, u); }
  revive(u, by) { if (u.st !== S.WOUND && u.st !== S.FALL) return; u.live = true; u.hp = u.maxHp * .42; u.canWound = false; u.reviver = null; u.nowound = u.rev = (u.rev || 0) + 1 >= 2; this.setSt(u, S.GETUP, .5); setAn(u, 'getup', true); this.stat.revived++; if (by) by.healed += u.hp; this.emit('revive', u.x, u.y, 0, 0, 0, 0, u); this.say(u, 'heal', .6); }
  remove(u) { if (u.st === S.GONE) return; if (u.live && u.cov) { u.cov.taken = 0; u.cov = null; } u.live = false; u.st = S.GONE; if (u.tgt) u.tgt.aimed = Math.max(0, u.tgt.aimed - 1); u.tgt = null; if (u.leader < 0 && u.sq < 0 && !u.convoy && !(this.boss && this.boss.units.includes(u))) this.graves = (this.graves || []).concat(u); }

  // ── 소품 ──
  hitProp(p, dmg, by, dx, dy) { hitProp(this, p, dmg, by, dx, dy); }
  breakProp(p, by, dx = 0, dy = 0, blast = false, crushed = false) {
    if (!p.alive) return; p.alive = false; const M = this.M, d = p.def; this.emit(d.fall ? 'treefall' : 'break', p.x, p.y, 0, Math.atan2(dy, dx), crushed ? 1 : 0, p.R, null, p); if (p.id === 'parked' && !(HULL[p.veh]?.boat && HULL[p.veh].len < 100)) { p.gone = true; this.later(.02, () => { addProp(this.M, {id: 'wreck', veh: p.veh, x: p.x, y: p.y, ang: p.ang, hw: p.hw, hh: p.hh, hp: 900}, false); this.fires.push({x: p.x, y: p.y, r: 24, t: 0, T: 16, dmg: 0, veh: true}); }); this.emit('wreck', p.x, p.y, 0, p.ang, p.ang, 0, null, p.veh); explode(this, p.x, p.y, 10, {r: 56, dmg: 30, imp: 380, side: -1, by, size: 'l', flat: true}); } rebuildNav(M, p.x, p.y, p.R + 30); if (p.cover > .3 && p.hw) this.covDirty = true; if (d.vault || d.hurt) { this.repair.push(p); }
    if (d.expl) { const e = d.expl, x = p.x, y = p.y, src = by; this.later(crushed ? .05 : .08 + this.rng.next() * .22, () => { explode(this, x, y, 0, {r: e.r, dmg: e.dmg, imp: e.imp, side: -1, by: src, size: e.r > 90 ? 'l' : 'm', kind: 'fuel'}); this.fires.push({x, y, r: 20, t: 0, T: 7, dmg: 5}); if (e.cook) for (let k = 0; k < 6; k++) this.later(.3 + k * .24 + this.rng.next() * .2, () => explode(this, x + this.rng.range(-26, 26), y + this.rng.range(-20, 20), 10, {r: 30, dmg: 22, imp: 160, side: -1, by: src, size: 's', kind: 'cook'})); }); } else if (d.burn && blast) this.fires.push({x: p.x, y: p.y, r: Math.min(34, p.R * .6), t: 0, T: 16, dmg: 3});
  }
  removeProp(p) { if (!p.alive) return; p.alive = false; p.gone = true; rebuildNav(this.M, p.x, p.y, p.R + 30); if (p.cover > .3) this.covDirty = true; }
  rebuild(p) { if (p.alive) return; p.alive = true; p.hp = p.maxHp * .5; const i = this.repair.indexOf(p); if (i >= 0) this.repair.splice(i, 1); rebuildNav(this.M, p.x, p.y, p.R + 30); this.covDirty = true; this.emit('build', p.x, p.y, 0, 14, 0, 0, null); }
  crater(x, y, r) { const M = this.M; this.emit('crater', x, y, 0, r, M.type[M.at(x, y)]); }

  // ── 길찾기 창고 ── 같은 목적지는 흐름장을 함께 쓴다. 한 틱에 세 번까지만 새로 만든다.
  fieldTo(x, y, veh) {
    const M = this.M, c = cellOf(M, x, y), k = ((c / M.nw | 0) >> 1) * 1000 + ((c % M.nw) >> 1) + (veh ? 1e7 : 0), L = this.fields; let old = null; for (const f of L) if (f.key === k) { f.used = this.tick; if (this.tick - f.at < (f.ver === M.navVersion ? 260 : 70)) return f; old = f; break; }
    if (this.fbudget <= 0) return old && old.ver >= 0 ? old : null; this.fbudget--; let f = old; if (!f) { if (L.length < 20) { f = new Field(M.nw * M.nh); L.push(f); } else { f = L[0]; for (const q of L) if (q.used < f.used) f = q; } } const cost = veh ? M.vcost : M.cost; this.srcBuf[0] = nearFree(M, x, y, cost); flood(M, cost, this.srcBuf, 1, f, veh ? null : this.crowd); f.key = k; f.used = this.tick; f.at = this.tick; return f;
  }
  sideFields() { const M = this.M, s = (this.tick / 18 | 0) & 1; if (this.tick % 18) return; if (s === 0) { this.crowd.fill(0); for (let i = 0; i < this.actN; i++) { const u = this.act[i]; if (!u.solidB) continue; const c = cellOf(M, u.x, u.y); if (this.crowd[c] < 60) this.crowd[c] += 5; } } let n = 0; for (let i = 0; i < this.liveN[s]; i++) { const u = this.live[s][i]; if (u.civ || u.convoy && !u.veh) continue; this.srcBuf[n++] = cellOf(M, u.x, u.y); } if (n) flood(M, M.cost, this.srcBuf, n, this.sideField[s], this.crowd); }

  // ── 명령 ──
  selGroups() { const all = this.groups.filter(g => g.side === 0 && !g.ally && g.kind !== 'convoy' && g.n > 0); if (!this.sel.size) return all; const s = this.sel, whole = all.filter(g => g.units.some(u => s.has(u.uid))); // 일부만 골랐으면 따로 떼어 새 분대를 만든다
    const out = []; for (const g of whole) { const inn = g.units.filter(u => s.has(u.uid)), rest = g.units.length - inn.length; if (rest === 0) out.push(g); else { let t = out.find(q => q.kind === 'temp' && q.fresh); if (!t) { t = this.addGroup(0, '분견대', 'temp'); t.fresh = true; t.mode = g.mode; t.form = this.form; t.morale = g.morale; t.dir = g.dir; out.push(t); } for (const u of inn) this.join(t, u); t.ax = t.cx = inn[0].x; t.ay = t.cy = inn[0].y; this.recenter(t); } }
    for (const g of out) g.fresh = false; if (out.length > 1 && out.every(g => g.kind === 'temp')) { const t = out[0]; for (const g of out.slice(1)) for (const u of g.units.slice()) this.join(t, u); this.recenter(t); return [t]; } return out; }
  recenter(g) { let x = 0, y = 0, n = 0; for (const u of g.units) if (u.live) { x += u.x; y += u.y; n++; } if (n) { g.cx = x / n; g.cy = y / n; g.n = n; if (!g.moving) { g.ax = g.cx; g.ay = g.cy; } } if (g.form === 'custom') this.customForm(g); else { g.dirty = true; layout(g); } }
  select(ids) { this.sel.clear(); if (ids && ids !== 'all') for (const id of ids) this.sel.add(String(id)); for (const u of this.units) u.sel = u.side === 0 && u.live && this.sel.has(u.uid); }
  // 처음 세운 줄로 물러나 지킨다(첫 전투 안내)
  fallBack() { for (const g of this.groups) if (g.side === 0 && !g.ally && g.kind !== 'convoy' && g.n && g.sx !== undefined) { this.setMode([g], 'defend', true); this.moveTo(g.sx, g.sy, [g]); } }
  // 제때 누르기: 손으로 누른 때만, 신호 하나에 한 번. 화면에는 cue {id:'timed'} 로 알린다
  timely(g, mode) {
    const id = mode === 'defend' ? 'rush' : 'spent'; if (g.cueId !== id || this.t - g.cueAt > TIMED[id] || g.n < 4 || g.ally) return; g.cueId = ''; g.good = mode === 'defend' ? 1 : 2; g.goodT = this.t + TIMED.last; this.stat.timed++; for (const L of this.leaders) if (L.skill && L.skill.cd > 0) L.skill.cd = Math.max(0, L.skill.cd - (L.u.g === g ? TIMED.own : TIMED.all)); const u = g.units.find(u => u.live && u.leader >= 0 && u.st === S.FREE) || g.units.find(u => u.live && !u.veh && u.st === S.FREE);
    if (u) { u.sayT = 0; this.sayGap = 0; this.say(u, mode === 'defend' ? 'defend' : 'charge', 1, mode === 'defend' ? ['제때 섰다! 버텨!', '왔다! 붙어 서!', '좋다, 막아 낸다!'][this.stat.timed % 3] : ['지금이다! 한 걸음에!', '숨 돌릴 틈을 주지 마!', '밀어붙여! 지금!'][this.stat.timed % 3]); } this.emit('ring', g.cx, g.cy, 0, 120, .9, .5, u || g.units[0], mode === 'defend' ? 'rally' : 'charge'); if (mode === 'attack') nudge(this, g); this.out('cue', {id: 'timed', mode, gid: g.id});
  }
  setMode(gs, mode, quiet) {
    this.cmdN++; for (const g of gs || this.selGroups()) { const turn = g.mode !== mode; if (g.mode === mode && !quiet) { if (mode === 'attack') { g.huntT = 0; } } g.mode = mode; g.aggr = mode === 'attack' ? 1 : 0; g.huntT = 0; g.focus = mode === 'attack' ? g.focus : null; for (const u of g.units) { u.assault = false; u.thinkT = Math.min(u.thinkT, this.rng.range(.02, .22)); u.eng = 0; }
      if (mode === 'defend') { // 지키던 곳이 가까우면 거기로, 아니면 위협 반대쪽으로 조금 물러나 다시 선다
        g.explicit = false; const d = g.hold1 ? Math.hypot(g.hold1.x - g.cx, g.hold1.y - g.cy) : 1e9; if (d < 300) { if (d > 24) orderMarch(this, g, g.hold1.x, g.hold1.y); else { g.moving = g.bl = false; g.ax = g.hold1.x; g.ay = g.hold1.y; seat(g, faceAt(this, 0, g.ax, g.ay) ?? g.dir); g.covT = 0; } } else { const k = g.thd < 260 ? 64 : 0; orderMarch(this, g, g.cx - g.thx * k, g.cy - g.thy * k); } } else { g.moving = g.bl = false; g.ax = g.cx; g.ay = g.cy; for (const u of g.units) if (u.cov) { u.cov.taken = 0; u.cov = null; } } if (turn && !quiet) this.timely(g, mode); }
    if (!quiet && mode === 'attack') { const g = (gs || this.selGroups())[0]; if (g && g.n) this.emit('shout', g.cx, g.cy, 0, Math.min(1, g.n / 14), 0, 0, null); }
    if (!quiet) for (const g of (gs || this.groups)) if (g.side === 0 && g.units.length && g.mode === mode) { const u = g.units[this.rng.int(g.units.length)]; if (u && u.live) { this.say(u, mode === 'attack' ? 'charge' : 'defend', .8); break; } }
  }
  setFormation(f, gs) { if (!FORMS.includes(f)) return; this.care++; this.form = f; for (const g of gs || this.selGroups()) { g.form = f; g.dirty = true; layout(g); g.covT = 0; if (!g.moving) { g.ax = g.cx + (g.ax - g.cx) * .5; g.ay = g.cy + (g.ay - g.cy) * .5; } } }
  moveTo(x, y, gs) {     // 여러 부대면 지금 벌려 선 모양을 지키며 함께 옮긴다(너무 벌어졌으면 모으고, 겹치면 떼어 놓는다)
    this.cmdN++; const L = gs || this.selGroups(); if (!L.length) return; let cx = 0, cy = 0; for (const g of L) { cx += g.cx / L.length; cy += g.cy / L.length; } const P = L.map(g => [g.cx - cx, g.cy - cy]), R = Math.max(1, ...P.map(p => Math.hypot(p[0], p[1]))), k = R > 270 ? 270 / R : 1; for (const p of P) { p[0] *= k; p[1] *= k; }
    for (let it = 0; it < 6; it++) for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { let dx = P[j][0] - P[i][0], dy = P[j][1] - P[i][1], d = Math.hypot(dx, dy); const D = 70 + Math.min(12, (L[i].n + L[j].n) / 4) * 7; if (d >= D) continue; if (d < 2) { dx = 1; dy = 0; d = 1; } const q = (D - d) / 2 / d; P[i][0] -= dx * q; P[i][1] -= dy * q; P[j][0] += dx * q; P[j][1] += dy * q; }
    L.forEach((g, i) => { let tx = x, ty = y; if (L.length > 1) for (const q of [1, .6, .3]) { const ax = clamp(x + P[i][0] * q, 20, this.M.w - 20), ay = clamp(y + P[i][1] * q, 20, this.M.h - 20); if (walkable(this.M, ax, ay)) { tx = ax; ty = ay; break; } } g.hold1 = {x: clamp(tx, 20, this.M.w - 20), y: clamp(ty, 20, this.M.h - 20)}; g.explicit = true; orderMarch(this, g, g.hold1.x, g.hold1.y); }); this.emit('order', x, y, 0, L[0].mode === 'attack' ? 1 : 0);
  }
  focus(id, gs) { const t = this.units.find(u => u.id === id && u.live && u.side === 1); if (!t) return false; this.cmdN++; for (const g of gs || this.selGroups()) { g.focus = t; g.explicit = false; g.huntT = 0; for (const u of g.units) u.thinkT = Math.min(u.thinkT, this.rng.next() * .15); } this.emit('focus', t.x, t.y, 0, 0, 0, 0, t); return true; }
  castSkill(i, pos) { this.care++; return castLeader(this, i, pos); }
  castSoldier(uid) { const u = this.units.find(q => q.uid === uid && q.live && q.side === 0); return u ? castSoldier(this, u) : false; }

  // ── 도와주러 오는 것들 ──
  callTank(by, pw) { const id = this.stage.ourTank || 'm4a3e8', g = this.addGroup(0, '전차 지원', 'ally'); g.ally = true; g.order = 'guard'; g.morale = 100; const a = this.face, x = by.x - Math.cos(a) * 620, y = by.y - Math.sin(a) * 620, sx = clamp(x, -60, this.M.w + 60), sy = clamp(y, -60, this.M.h + 60); for (let k = 0; k < 2; k++) { const u = this.spawn('tank', 0, sx - Math.sin(a) * (k ? 74 : -74), sy + Math.cos(a) * (k ? 74 : -74), {veh: id, ang: a}); if (!u) continue; u.ally = true; u.exiting = true; u.lifeT = 36 * pw; this.join(g, u); } g.zone = {x: by.x + Math.cos(a) * 60, y: by.y + Math.sin(a) * 60, r: 100}; g.hx = g.zone.x; g.hy = g.zone.y; this.out('radio', {who: '전차 소대', text: '뒤에서 올라갑니다. 길을 열어 주십시오.'}); }
  porters(u) { const a = this.face, n = 4; for (let k = 0; k < n; k++) { const x = clamp(u.x - Math.cos(a) * 170 + (k - 1.5) * 26 * -Math.sin(a), 20, this.M.w - 20), y = clamp(u.y - Math.sin(a) * 170 + (k - 1.5) * 26 * Math.cos(a), 20, this.M.h - 20); if (!walkable(this.M, x, y)) continue; const p = this.spawnCiv('porter', x, y); if (!p) return; p.name = '지게부대'; p.run = true; p.gx = u.x + (k - 1.5) * 34; p.gy = u.y + 12; p.gr = 12; p.lifeT = 7; } }
  bugleCall(u) { this.emit('bugle', u.x, u.y, 30, 0, 0, 0, u); let n = 0; for (const g of this.groups) if (g.side === 1 && g.order !== 'hold' && g.order !== 'retreat' && Math.hypot(g.cx - u.x, g.cy - u.y) < 440) { g.bugle = 8; g.morale = Math.min(100, g.morale + 35); g.broken = 0; for (const t of g.units) if (t.live && !t.veh) { t.bugleT = 7; t.supp *= .3; n++; } } if (n > 9 && this.t > (this.bugleB || 0)) { this.bugleB = this.t + 22; this.out('banner', {title: '나팔 소리', sub: '한꺼번에 몰려옵니다. 방어 모드로 받으세요.', kind: 'danger'}); } }

  // ── 목록 ──
  lists() { let a = 0, l0 = 0, l1 = 0, wn = 0, vn = 0; for (let i = 0; i < MAXU; i++) { const u = this.units[i]; if (u.st === S.GONE) continue; this.act[a++] = u; if (u.live && !u.actor) { if (u.side) this.live[1][l1++] = u; else this.live[0][l0++] = u; if (u.veh) this.vehs[vn++] = u; } else if (u.st === S.WOUND) this.wounded[wn++] = u; } this.actN = a; this.liveN[0] = l0; this.liveN[1] = l1; this.woundN = wn; this.vehN = vn; }
  aliveOurs() { let n = 0; for (const q of this.squads) q.n = 0; for (let i = 0; i < this.liveN[0]; i++) { const u = this.live[0][i]; if (u.st === S.EXIT && u.out1) continue; if (u.sq >= 0 || u.leader >= 0) n++; if (u.sq >= 0 && this.squads[u.sq]) this.squads[u.sq].n++; } return n; }
  camAim() { let x = 0, y = 0, n = 0; for (let i = 0; i < this.liveN[0]; i++) { const u = this.live[0][i]; if (u.ally || u.civ || u.convoy) continue; x += u.x; y += u.y; n++; } if (n) { this.cam.x = x / n; this.cam.y = y / n; } }

  // 마지막 버티기: 사람이 줄수록 남은 사람이 더 단단히 버틴다(받는 피해가 많게는 3분의 1 준다). 반으로 줄면 한 번, 모두가 숨을 고르고 마음을 다잡는다.
  // 다음 물결도 그만큼 늦게 온다(room: 한꺼번에 싸우는 적의 한도). 둘 다 지휘하는 사람의 몫이다: 요즘 내린 명령(care, 25초에 반쯤 잊힌다)이 없으면 봐주지 않는다
  stand() {
    const q = (this.aliveOurs() + this.escaped) / this.startN, m = clamp((this.care - .8) / 2.4, 0, 1); this.care = this.care * .98 + this.cmdN - this.cmd0; this.cmd0 = this.cmdN; this.grit = 1 - m * STAND.most * clamp((STAND.from - q) / (STAND.from - STAND.to), 0, 1); this.room = 1 - m * (1 - clamp(q + STAND.room, .5, 1)); if (q > STAND.cry || this.stood || this.over || m < .3) return; this.stood = true;
    for (const s of this.squads) { const g = s.g; g.morale = Math.max(g.morale, 75); g.tired = g.fat = 0; for (const u of g.units) if (u.live && !u.veh) { u.breath = Math.min(1, u.breath + .4); u.supp *= .3; this.emit('buff', u.x, u.y, 0, 4, 0, 0, u); } }
    const l = this.leaders.find(l => l.u.live); if (l) { l.u.sayT = 0; this.sayGap = 0; this.say(l.u, 'rally', 1, '아직 우리가 서 있다! 서로 등을 맞대!'); } this.out('cue', {id: 'stand', n: this.aliveOurs()});
  }
  // ── 한 걸음(1/30초) ──
  step() {
    if (this.phase === 'deploy') { this.idle(); return; } this.tick++; this.t += DT; this.fbudget = 3; if (this.sayGap > 0) this.sayGap -= DT; if (this.over) this.endT += DT;
    if (this.graves && this.tick % 40 === 0) { for (const u of this.graves) if (u.st === S.GONE) this.freeU.push(u.i); this.graves = null; }
    this.lists(); for (let i = this.timers.length - 1; i >= 0; i--) { const q = this.timers[i]; q.t -= DT; if (q.t <= 0) { this.timers.splice(i, 1); try { q.fn(); } catch (e) { slip('때맞춘 일', e); } } }
    if (!this.over) { try { stepScript(this); } catch (e) { slip('물결', e); } try { stepEvents(this); } catch (e) { slip('사건', e); } if (this.autoSkill || this.autoMove) try { this.auto(); } catch (e) { slip('자동', e); } } this.lit(); this.sideFields();
    for (let i = this.groups.length - 1; i >= 0; i--) { const g = this.groups[i]; if (g.gone && g.kind !== 'squad') { this.groups.splice(i, 1); continue; } if (g.order === 'none') { if (this.tick % 8 === 0) g.units = g.units.filter(u => u.st !== S.GONE); continue; } march(this, g); if ((this.tick + g.id) % 4 === 0) updateGroup(this, g); if ((this.tick + g.id * 7) % 40 === 0 || g.covT === 0) { g.covT = 1; assignCovers(this, g); } }
    if (this.covDirty) { this.covDirty = false; for (let i = 0; i < this.actN; i++) this.act[i].cov = null; rebuildCovers(this.M); for (const g of this.groups) g.covT = 0; }
    if (this.tick % 4 === 0) volleys(this); if (this.tick % 15 === 0 && this.startN) this.stand(); try { stepCasts(this); } catch (e) { slip('기술', e); } if (this.movers.length) try { stepMovers(this); } catch (e) { slip('나르는 길', e); } const A = this.act, n = this.actN;
    for (let i = 0; i < n; i++) { const u = A[i]; if (u.st === S.GONE) continue; if (u.flash > 0) u.flash = Math.max(0, u.flash - DT * 7); if (u.lit > 0) u.lit = Math.max(0, u.lit - DT * 2); if (u.lifeT > 0) { u.lifeT -= DT; if (u.lifeT <= 0) this.leave(u); } try { if (u.veh) stepVehicle(this, u); else act(this, u); } catch (e) { slip(u.veh ? '탈것' : '병사', e); } if (u.exiting && u.st !== S.EXIT && !u.convoy && u.x > 24 && u.y > 24 && u.x < this.M.w - 24 && u.y < this.M.h - 24) u.exiting = false; if (u.cheer > 0 && u.st === S.FREE) { u.cheer -= DT; if (u.cheer <= 0) { this.setSt(u, S.ACT, 3.2); u.act = 'cheer'; setAn(u, 'cheer', true); } } }
    moveBodies(this); collide(this); this.vehPairs(); solids(this); try { stepShots(this); } catch (e) { slip('탄', e); } this.hazards();
  }
  idle() { this.tick++; for (let i = 0; i < this.actN; i++) { const u = this.act[i]; u.px = u.x; u.py = u.y; u.at += DT; if (u.actor) { act(this, u); } } if (this.actors) { this.lists(); moveBodies(this); } }
  leave(u) { u.lifeT = 0; if (u.veh) { u.path = [[u.x - Math.cos(this.face) * 900, u.y - Math.sin(this.face) * 900]]; u.pathI = 0; u.exiting = true; u.convoy = true; this.later(14, () => this.remove(u)); } else { u.exitX = u.x - Math.cos(this.face) * 320; u.exitY = u.y - Math.sin(this.face) * 320; this.later(3.5, () => this.remove(u)); this.setSt(u, S.EXIT); } }
  vehPairs() { for (let i = 0; i < this.vehN; i++) for (let j = i + 1; j < this.vehN; j++) { const a = this.vehs[i], b = this.vehs[j], dx = b.x - a.x, dy = b.y - a.y, R = (a.veh.hl + b.veh.hl) * .64, d = Math.hypot(dx, dy) || 1; if (d >= R) continue; const p = (R - d) * .4, nx = dx / d, ny = dy / d, s = a.im + b.im, ka = a.veh.def.still ? 0 : a.im / s, kb = b.veh.def.still ? 0 : b.im / s; a.x -= nx * p * ka; a.y -= ny * p * ka; b.x += nx * p * kb; b.y += ny * p * kb; } }
  // 밤: 조명탄·불·폭발이 비추는 몸을 표시한다(멀리서도 보임)
  lit() { this.flareOn = this.flares.length > 0; for (const l of this.lights) if (l.t > 0) l.t -= DT; for (let i = this.flares.length - 1; i >= 0; i--) { const f = this.flares[i]; f.t += DT; f.x += f.vx * DT; f.y += f.vy * DT; f.z = Math.max(40, 250 - f.t * 11); if (f.t > f.T) this.flares.splice(i, 1); } if (!this.dark || this.tick % 3) return; for (let i = 0; i < this.actN; i++) { const u = this.act[i]; let v = 0; for (const f of this.flares) { const d = Math.hypot(u.x - f.x, u.y - f.y); if (d < f.r) v = Math.max(v, 1); } for (const l of this.lights) if (l.t > 0 && Math.hypot(u.x - l.x, u.y - l.y) < l.r * .8) v = Math.max(v, .8); for (const f of this.fires) if (Math.hypot(u.x - f.x, u.y - f.y) < 130) v = Math.max(v, .8); if (v > u.lit) u.lit = v; } }
  hazards() {
    const wd = this.wind; for (let i = this.smokes.length - 1; i >= 0; i--) { const s = this.smokes[i]; s.t += DT; s.x += s.vx * DT; s.y += s.vy * DT; if (s.t > 0) { s.r = Math.min(s.R, s.r + DT * 42); s.d = clamp(s.t / 1.2, 0, 1) * clamp((s.T - s.t) / 3.5, 0, 1); } if (s.t > s.T) this.smokes.splice(i, 1); }
    for (let i = this.fires.length - 1; i >= 0; i--) { const f = this.fires[i]; f.t += DT; if (f.dmg && this.tick % 10 === 0) { const n = query(this, f.x, f.y, f.r * .7, -1, this.nq ||= new Array(150)); for (let k = 0; k < n; k++) { const u = this.nq[k]; if (u.live && !u.veh) this.hurt(u, f.dmg, null, 'fire'); } } if (f.t > f.T) this.fires.splice(i, 1); }
    for (let i = this.mines.length - 1; i >= 0; i--) { const m = this.mines[i]; m.t += DT; if (m.t < 1.2 || (this.tick + i) % 2) continue; const n = query(this, m.x, m.y, 8, 1 - m.side, this.nq ||= new Array(150)); let hit = null; for (let k = 0; k < n; k++) if (this.nq[k].live && !this.nq[k].civ && this.nq[k].z < 8) { hit = this.nq[k]; break; } if (!hit) for (let v = 0; v < this.vehN; v++) { const q = this.vehs[v]; if (q.side !== m.side && Math.hypot(q.x - m.x, q.y - m.y) < q.veh.hl * .8) { hit = q; break; } } if (hit) { this.mines.splice(i, 1); explode(this, m.x, m.y, 0, {r: 46, dmg: 74, imp: 480, side: m.side, by: m.by, size: 'm', kind: 'mine'}); if (hit.veh) { this.hurt(hit, 260, m.by, 'at'); hit.veh.spd = 0; hit.veh.stuckT = 0; } } }
    for (let i = this.planes.length - 1; i >= 0; i--) { const p = this.planes[i]; p.t += DT; p.x += p.vx * DT; p.y += p.vy * DT; if (p.t > p.T) this.planes.splice(i, 1); } if (wd && this.tick % 90 === 0) { wd.x = clamp(wd.x + this.rng.range(-2, 2), -26, 26); wd.y = clamp(wd.y + this.rng.range(-1, 1), -12, 12); }
    if (this.tick % 15 === 0) this.camAim();
  }
  auto() {
    if (this.tick % 15 === 0 && this.autoSkill) { for (let i = 0; i < this.leaders.length; i++) { const K = this.leaders[i].skill; if (!K) continue; K.rdy = K.cd > 0 ? 0 : (K.rdy || 0) + .5; if (K.auto && K.rdy > AUTO.skill && wantCast(this, i)) { castLeader(this, i, null); break; } } for (let k = 0; k < 6; k++) { const u = this.live[0][this.rng.int(Math.max(1, this.liveN[0]))]; if (u && u.skill && u.skCd <= 0 && !u.ally && u.g && u.g.thd < 330 && u.leader < 0 && !(u.skill === 'rush' && u.g.mode === 'defend')) castSoldier(this, u); } }
    for (const L of this.leaders) if (L.skill && L.skill.cd > 0) L.skill.cd = Math.max(0, L.skill.cd - DT * (L.u.ammoT > 0 ? 1.4 : 1)); if (this.autoMove && this.tick % 12 === 0) botStep(this);
  }
  finish(win) { finish(this, win); }
  // ── 배우(이야기 장면) ──
  actor(id, o) { this.actors ||= {}; let u = this.actors[id]; if (!u) { u = this.spawn('rifle', 0, o.x, o.y, {art: o.art, uid: id}); if (!u) return; u.actor = true; u.role = 'actor'; this.actors[id] = u; } if (o.art) u.art = o.art; if (o.x !== undefined) { u.x = u.px = u.gx = o.x; u.y = u.py = u.gy = o.y; } u.gr = 3; if (o.dir !== undefined) u.ang = Math.PI / 2 - o.dir * Math.PI / 4; this.lists(); return u; }
}
export {explode, startAct, wantCast, TAU};
