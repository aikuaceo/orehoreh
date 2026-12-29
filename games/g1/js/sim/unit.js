// 전장에 서는 모든 몸(병사·차량·민간인) 하나. 처음에 정해진 수만큼 만들어 두고 다시 쓴다(전투 중 새로 만들지 않음).
import {TYPES, WEAPONS, MELEE, VEHICLES, FOE, artOf, levelHp, levelDmg} from '../data/units.js';

// 상태: FREE 스스로 움직임 · STUN 맞고 움찔 · AIR 날아감 · DOWN 넘어짐 · GETUP 일어남 · FALL 쓰러지는 중 · WOUND 부상(의무병을 기다림)
// GONE 사라짐 · SWIM 물에 빠짐 · ACT 동작 중(던지기, 치료, 삽질, 나팔) · EXIT 전장을 벗어남
export const S = {FREE: 0, STUN: 1, AIR: 2, DOWN: 3, GETUP: 4, FALL: 5, WOUND: 6, GONE: 7, SWIM: 8, ACT: 9, EXIT: 10};

export class Unit {
  constructor(i) {
    this.i = i; this.id = 0; this.uid = ''; this.side = 0; this.type = ''; this.def = null; this.cls = 'inf'; this.role = 'line'; this.art = ''; this.name = ''; this.lv = 1; this.nation = ''; this.portrait = '';
    // 몸
    this.x = 0; this.y = 0; this.z = 0; this.vx = 0; this.vy = 0; this.vz = 0; this.px = 0; this.py = 0; this.pz = 0; this.r = 8; this.mass = 1; this.im = 1; this.ang = 0; this.aang = 0; this.rot = 0; this.rv = 0;
    this.wx = 0; this.wy = 0; this.trac = 1; this.terr = 0; this.level = 0; this.slow = 1; this.slope = 0; this.lvT = 0;
    // 힘
    this.hp = 0; this.maxHp = 0; this.dmgMul = 1; this.defMul = 1; this.spdMul = 1; this.sightMul = 1;
    // 상태
    this.st = S.GONE; this.sT = 0; this.stDur = 0; this.act = ''; this.actDur = 0; this.actX = 0; this.actY = 0; this.actU = null; this.actDone = false; this.live = false;
    this.an = 'idle'; this.at = 0;
    // 판단
    this.tgt = null; this.tgtN = 0; this.thinkT = 0; this.gx = 0; this.gy = 0; this.gr = 6; this.gk = 0; this.run = false; this.clear = false; this.clearT = 0; this.want = 0; this.eng = 0; this.assault = false; this.holdT = 0; this.side2 = 1; this.sideT = 0; this.stuck = 0; this.seenT = 0; this.vis = true; this.lit = 0; this.dirT = 0; this.pdx = 0; this.pdy = 0;
    // 무기
    this.w = null; this.w1 = null; this.w2 = null; this.cd = 0; this.burst = 0; this.burstT = 0; this.mag = 0; this.relT = 0; this.setT = 0; this.fireT = 0; this.mel = null; this.melCd = 0; this.melT = 0; this.nade = 0; this.nadeCd = 0; this.shots = 0; this.hitT = 0;
    this.supp = 0; this.fear = 0;
    // 소속
    this.g = null; this.sq = -1; this.ox = 0; this.oy = 0; this.cov = null; this.inCov = false; this.leader = -1; this.skill = null; this.skCd = 0; this.skMax = 1; this.sel = false;
    // 효과 남은 시간(초)
    this.chargeT = 0; this.rallyT = 0; this.ammoT = 0; this.focusT = 0; this.focusX = 0; this.focusY = 0; this.focusM = 1; this.shieldT = 0; this.bugleT = 0; this.rushT = 0; this.healT = 0; this.flash = 0; this.flashC = 0;
    // 기록
    this.dealt = 0; this.taken = 0; this.healed = 0; this.kills = 0; this.lastBy = null; this.woundT = 0; this.reviver = null; this.sayT = 0;
    // 종류별
    this.veh = null; this.civ = false; this.actor = false; this.ally = false; this.hold = false; this.exitX = 0; this.exitY = 0; this.fxT = 0; this.stepT = 0; this.swimT = 0; this.auraT = 0; this.workT = 0;
    this.brace = 1; this.solidB = true; this.wire = null; this.exiting = false; this.lean = 1; this.low = false; this.aimed = 0; this.oa = undefined; this.dodge = 0; this.bumpT = 0; this.crushT = 0; this.lifeT = 0; this.cheer = 0; this.gone1 = false; this.canWound = false; this.nowound = false; this.rev = 0; this.waitT = 0; this.blindT = 0; this.reT = 0; this.healAcc = 0;
    this.path = null; this.pathI = 0; this.convoy = false; this.breath = 1; this.gates = null; this.done = false; this.cargo = false; this.out1 = false; this.scare = false; this.wait = false; this.yieldT = 0; this.yx = 0; this.yy = 0; this.wtT = 0; this.ghostT = 0; this.heldT = 0; this.pinT = 0; this.atGoal = false; this.anLock = false; this.homeX = undefined; this.homeY = undefined; this.tgt2 = null; this.posd = false; this.wasLive = false; this.maxN = 1; this.bx = 0; this.by = 0; this.kx = 0; this.ky = 0; this.kx0 = undefined; this.ky0 = undefined; this.tank0 = false; this.seed = 0; this.vis2 = 1; this.lx = 0; this.ly = 0; this.load = null; this.wg = null; this.para = 0; this.pass = false;
  }
}

// 풀에서 꺼낸 몸을 병종에 맞게 준비한다
export function initUnit(w, u, type, o = {}) {
  const d = TYPES[type]; if (!d) throw new Error('모르는 병종 ' + type);
  const keepI = u.i, fresh = w.blank; for (const k in fresh) if (k !== 'i') u[k] = fresh[k]; u.i = keepI;
  const side = o.side ?? d.side, lv = o.level || 1, m = o.mods || {}, D = w.diff, foe = side === 1;
  u.id = ++w.uidN; u.uid = o.uid || (side ? 'e' : 'a') + u.id; u.side = side; u.type = type; u.def = d; u.cls = d.cls; u.role = d.role; u.name = o.name || d.name; u.lv = lv; u.nation = o.nation || ''; u.portrait = o.portrait || o.art || d.art;
  u.art = o.art || artOf(type, {season: w.M.season, force: w.stage.force, uniform: w.stage.uniform}); u.st = S.FREE; u.live = true; u.leader = o.leader ?? -1;
  if (d.veh) {
    const V = VEHICLES[o.veh || d.veh] || VEHICLES[d.veh]; u.veh = {def: V, id: o.veh || d.veh, ang: o.ang ?? -Math.PI / 2, pang: 0, tur: o.ang ?? -Math.PI / 2, ptur: 0, spd: 0, thr: 0, hl: V.len / 2, hw: V.wid / 2, mgCd: 0, mgBurst: 0, mgT: 0, gunKick: 0, rock: 0, rockV: 0, trackT: 0, stuckT: 0, revT: 0, fuse: 0, smokeT: 0, home: 0, cargo: 0};
    u.art = o.art || V.art || u.veh.id; u.r = Math.min(26, V.wid * .5); u.mass = V.mass; u.maxHp = V.hp * levelHp(lv) * (foe ? D.ehp : 1) * (m.hp || 1); u.w1 = u.w = V.w ? WEAPONS[V.w] : null; u.w2 = V.mg ? WEAPONS[V.mg] : null; u.veh.pang = u.veh.ang; u.veh.ptur = u.veh.tur; u.cls = V.still || V.boat ? 'emp' : 'veh'; u.role = d.role; u.name = o.name || V.name;
  } else {
    u.r = d.r; u.mass = d.mass; u.maxHp = d.hp * levelHp(lv) * (foe ? D.ehp * FOE.hp : 1) * (m.hp || 1);
    u.w1 = u.w = d.w ? WEAPONS[o.w || (d.w === 'bazooka' && w.stage.earlyAT ? 'bazooka2' : d.w)] : null; u.w2 = d.w2 ? WEAPONS[d.w2] : null; u.mel = MELEE[d.melee || 'fists']; u.nade = (d.nades || 0) > 0 && (d.nades >= 1 || w.rng.next() < d.nades) ? 1 : 0;
  }
  u.im = 1 / u.mass; u.hp = u.maxHp = Math.round(u.maxHp); u.dmgMul = levelDmg(lv) * (foe ? D.edmg * (d.veh ? 1 : FOE.dmg) : 1) * (m.dmg || 1); u.defMul = 1 / (m.def || 1); u.spdMul = m.speed || 1; u.sightMul = m.sight || 1;
  u.x = u.px = o.x || 0; u.y = u.py = o.y || 0; u.gx = u.x; u.gy = u.y; u.ang = u.aang = o.ang ?? (side ? Math.PI / 2 : -Math.PI / 2); u.mag = u.w ? u.w.mag : 0; u.cd = w.rng.range(0, .8); u.thinkT = w.rng.range(0, .5); u.nadeCd = w.rng.range(3, 9); u.at = w.rng.range(0, 1); u.sayT = w.rng.range(2, 14);
  u.skill = o.skill !== undefined ? o.skill : side === 0 && u.leader < 0 && !o.nation ? d.skill || null : null; u.side2 = w.rng.sign(); u.seed = w.rng.next(); return u;
}
