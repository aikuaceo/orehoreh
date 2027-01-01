// 병사의 판단(think: 0.4초쯤마다)과 몸놀림(act: 매 틱). 병종마다 맡은 일이 다르다.
import {S} from './unit.js';
import {DT, push, query} from './physics.js';
import {TERR, TI, walkable, NS, propDist} from './map.js';
import {flowDir, lineFree, sees} from './nav.js';
import {clamp, angDiff, turnTo} from './geo.js';
import {pickTarget, fire, melee, throwNade, explode, canSee, openAt, GRENADE} from './combat.js';
import {slotXY} from './group.js';
import {WEAPONS, PACE} from '../data/units.js';

export const K = {SLOT: 0, NEAR: 1, HOLD: 2, FLEE: 3, CARE: 4, WORK: 5, POINT: 6};
const Q = new Array(120), dv = [0, 0], sv = [0, 0];

// 자리(대형·엄폐)를 목표로
function toSlot(w, u) {
  const g = u.g; if (u.cov) { u.gx = u.cov.x; u.gy = u.cov.y; u.gr = 3.5; } else { slotXY(w, g, u, sv); u.gx = sv[0]; u.gy = sv[1]; u.gr = 7; }
  u.gk = K.SLOT; const d = Math.hypot(u.gx - u.x, u.gy - u.y); u.run = g.runM || d > 70 || g.broken > 0 || (g.mode === 'defend' && d > 26);
}
function local(w, u, r) { const n = query(w, u.x, u.y, r, -1, Q); let a = 0, b = 0; for (let i = 0; i < n; i++) { const t = Q[i]; if (!t.live || t.civ || t.st === S.WOUND) continue; const q = t.veh ? 5 : 1; if (t.side === u.side) a += q; else b += q; } w._our = a; w._foe = b; }

export function think(w, u) {
  const g = u.g; if (!g) return; u.thinkT = w.rng.range(.34, .56); if (u.w === u.w2 && u.w1 && u.w2) { u.w = u.w1; u.mag = u.w.mag; }
  switch (u.role) { case 'care': return medic(w, u); case 'horn': if (bugler(w, u)) return; break; case 'work': if (engineer(w, u)) return; }
  const aggr = g.aggr, W = u.w1, sight = (aggr > 0 ? 390 : 300) * u.sightMul, T = pickTarget(w, u, Math.max(sight, W ? W.range * 1.08 : 0));
  if (u.tgt !== T) { if (u.tgt) u.tgt.aimed = Math.max(0, u.tgt.aimed - 1); u.tgt = T; if (T) T.aimed++; u.eng = 0; } if (!T) { u.assault = false; toSlot(w, u); return; }
  const dx = T.x - u.x, dy = T.y - u.y, d = Math.hypot(dx, dy) || 1; u.eng += .45; if (u.w2 && !u.veh && ((W.min && d < W.min) || (W.kind === 'rocket' && !T.veh && T.cls !== 'emp' && (u.shots & 3) !== 3))) { u.w = u.w2; if (u.mag > u.w.mag) u.mag = u.w.mag; }
  const R = (u.w ? u.w.range : 40) * w.rangeMul(u, T);
  if (g.bl && g.moving) { u.assault = false; toSlot(w, u); return; }                                  // 명령을 받고 가는 길: 함께 달리며 쏜다
  // 수류탄: 몰려 있거나 엄폐한 적에게
  if (u.nade > 0 && u.nadeCd <= 0 && u.rushT <= 0 && g.nadeT < w.t && d > 46 && d < 122 && !T.veh && w.rng.next() < .5 && openAt(w, u.side, T.x, T.y, 48)) { const n = query(w, T.x, T.y, 34, T.side, Q); if (n >= 3 || T.inCov || w.trenchAt(T.x, T.y)) { startAct(w, u, 'throw', .62, T.x, T.y, T); u.nadeCd = w.rng.range(13, 22); g.nadeT = w.t + (u.side ? 2.4 : 1.5); return; } }
  if (u.role === 'work' && T.veh && T.cls === 'veh' && d < 46 && u.nadeCd <= 0) { startAct(w, u, 'throw', .7, T.x, T.y, T); u.nadeCd = 12; return; }

  if (aggr <= 0) {                                                        // 방어: 자리에서 쏘고, 바짝 붙은 적만 상대한다
    u.assault = false; if (u.cov) { sv[0] = u.cov.x; sv[1] = u.cov.y; } else slotXY(w, g, u, sv); const near = d < 44 && Math.hypot(T.x - sv[0], T.y - sv[1]) < (g.form === 'wall' ? 46 : g.leash + 20); if (near && !T.veh && u.mel && u.role !== 'rear') { chase(u, T, 0, true); return; } toSlot(w, u); return;
  }
  switch (u.role) {
    case 'fire': if (d < R * .92 && sees(w.M, u.x, u.y, 22, T.x, T.y, 20)) { hold(u); return; } chase(u, T, R * .8, d > R * 1.3); return;
    case 'gun': hold(u); return;
    case 'rear': if (d < 118 && !(g.side === 1 && g.aggr === 2)) { flee(w, u, T, 150); return; } if (d < u.w1.range * .9) { hold(u); return; } chase(u, T, u.w1.range * .7, false); return;
    case 'mark': if (d < 90) { flee(w, u, T, 130); return; } if (d < R * .95) { hold(u); return; } chase(u, T, R * .85, false); return;
    case 'lead': case 'horn': if (d < 52) { chase(u, T, 0, true); return; } toSlot(w, u); u.gk = K.SLOT; return;
    case 'hunt': if (T.veh) { const a = T.veh.ang + Math.PI / 2 * u.side2, tx = T.x + Math.cos(a) * 130, ty = T.y + Math.sin(a) * 130; if (d < R * .88 && (d < 150 || Math.abs(Math.sin(angDiff(Math.atan2(-dy, -dx), T.veh.ang))) > .6 || u.eng > 4)) { hold(u); return; } u.gk = K.POINT; u.gx = tx; u.gy = ty; u.gr = 14; u.run = true; return; } break;
  }
  // 전열·돌격: 거리를 좁히다가 기회가 오면 총검으로 달려든다
  if (T.veh && T.cls === 'veh' && u.role !== 'hunt') { chase(u, T, 130, false); return; }
  local(w, u, 115); const ours = w._our, foes = w._foe, fierce = aggr >= 2 || u.chargeT > 0 || u.bugleT > 0 || u.rushT > 0;
  if (u.role === 'dash') { if (u.type === 'pva_grenadier') { if (d > 96) chase(u, T, 84, true); else if (u.cd > 1.2 && fierce) chase(u, T, 0, true); else hold(u); return; } u.assault = d < 200 && (fierce || ours >= foes * .7); chase(u, T, u.assault ? 0 : 118, d > 130 || u.assault); return; }
  if (fierce || (u.eng > 2.6 && d < 150 && ours >= foes * .85 && u.supp < .6)) u.assault = true; else if (ours < foes * .55) u.assault = false;
  if (u.assault) { chase(u, T, 0, d < 175 || fierce); return; }
  const want = clamp(R * .72 - u.eng * 12, 62, R * .8); if (d > want) chase(u, T, want, d > R * 1.05); else hold(u);
}
const hold = u => { u.gk = K.HOLD; u.gx = u.x; u.gy = u.y; u.run = false; };
const chase = (u, T, want, run) => { u.gk = K.NEAR; u.want = want; u.run = run; u.gx = T.x; u.gy = T.y; u.gr = 4; };
function flee(w, u, T, r) { const dx = u.x - T.x, dy = u.y - T.y, l = Math.hypot(dx, dy) || 1; for (let k = 0; k < 5; k++) { const a = Math.atan2(dy, dx) + (k & 1 ? 1 : -1) * ((k + 1) >> 1) * .6, x = u.x + Math.cos(a) * r, y = u.y + Math.sin(a) * r; if (walkable(w.M, x, y)) { u.gk = K.FLEE; u.gx = x; u.gy = y; u.gr = 10; u.run = true; return; } } hold(u); }

// ── 의무병 ── 쓰러진 사람 → 많이 다친 사람 순으로 달려간다. 적이 가까우면 끌고 물러난다.
function medic(w, u) {
  const L = w.live[u.side], n = w.liveN[u.side], far = u.g.bl && u.g.moving; let best = null, bs = 1e9;
  for (let k = 0; k < w.woundN; k++) { const t = w.wounded[k]; if (t.side !== u.side || (t.reviver && t.reviver !== u && t.reviver.live)) continue; const d = Math.hypot(t.x - u.x, t.y - u.y); if (far && Math.hypot(t.x - u.g.ax, t.y - u.g.ay) > 150) continue; if (d < 330 && d - 160 < bs) { bs = d - 160; best = t; } }
  for (let k = 0; k < n; k++) { const t = L[k]; if (t === u || t.veh || t.hp > t.maxHp * .72 || t.st === S.AIR) continue; const d = Math.hypot(t.x - u.x, t.y - u.y); if (d > (far ? 60 : 240)) continue; const s = d + t.hp / t.maxHp * 190; if (s < bs) { bs = s; best = t; } }
  if (!best) { u.tgt = null; toSlot(w, u); return; } u.actU = best; if (best.st === S.WOUND) best.reviver = u; const d = Math.hypot(best.x - u.x, best.y - u.y); if (d < 19) { startAct(w, u, 'heal', best.st === S.WOUND ? 3 : 1.4, best.x, best.y, best); w.say(u, 'heal', .25); } else { u.gk = K.CARE; u.gx = best.x; u.gy = best.y; u.gr = 13; u.run = true; }
}
// ── 공병 ── 조용할 때 부서진 모래주머니·철조망을 고친다
function engineer(w, u) {
  const g = u.g; if (g.aggr > 0 || g.thd < 95 || u.supp > .5) return false; let best = null, bd = 190; for (const p of w.repair) { if (p.taken && p.taken !== u && p.taken.live && p.taken.actU === p) continue; const d = Math.hypot(p.x - u.x, p.y - u.y) - (p.alive ? 0 : 40); if (d < bd) { bd = d; best = p; } }
  if (!best) return false; best.taken = u; if (Math.hypot(best.x - u.x, best.y - u.y) < 24) startAct(w, u, 'dig', 1.2, best.x, best.y, best); else { u.gk = K.WORK; u.gx = best.x; u.gy = best.y + (g.side ? -14 : 14) * 1; u.gr = 16; u.run = true; } return true;
}
// ── 나팔수 ── 가까운 물결을 한꺼번에 돌격시킨다
function bugler(w, u) { if (u.auraT > 0 || u.g.broken > 0) return false; const T = pickTarget(w, u, 420); if (!T) return false; u.auraT = w.rng.range(13, 18); startAct(w, u, 'blow', 1.7, T.x, T.y, null); w.bugleCall(u); return true; }

export function startAct(w, u, a, dur, x, y, t) { w.setSt(u, S.ACT, dur); u.act = a; u.actX = x; u.actY = y; u.actU = t; u.actDone = false; u.wx = u.wy = 0; if (x !== u.x || y !== u.y) u.ang = Math.atan2(y - u.y, x - u.x); setAn(u, a === 'blow' ? 'blow' : a, true); }
export function setAn(u, name, restart) { if (u.an !== name || restart) { u.an = name; u.at = 0; } }

// ── 길 따라 걷기 ──
function steer(w, u, tx, ty, spd) {
  const M = w.M, dx = tx - u.x, dy = ty - u.y, d = Math.sqrt(dx * dx + dy * dy); if (d < u.gr) { u.wx = u.wy = 0; return d; } let nx = dx / d, ny = dy / d;
  if ((w.tick + u.i) % 5 === 0) {
    u.clear = d < 20 || lineFree(M, M.cost, u.x, u.y, tx, ty);
    if (!u.clear) { const g = u.g, F = u.gk === K.NEAR ? w.sideField[1 - u.side] : u.gk === K.SLOT && g ? (g.moving ? w.fieldTo(g.tx, g.ty, false) : w.fieldTo(g.ax, g.ay, false)) : w.fieldTo(tx, ty, false); if (F && flowDir(M, M.cost, F, u.x, u.y, dv) >= 0 && (dv[0] || dv[1])) { u.pdx = dv[0]; u.pdy = dv[1]; } else { u.pdx = nx; u.pdy = ny; } }
  }
  if (!u.clear) { nx = u.pdx; ny = u.pdy; }
  // 앞사람이 막으면 옆으로 비켜 간다
  if ((w.tick + u.i) % 3 === 0) { const ax = u.x + nx * 20, ay = u.y + ny * 20, n = query(w, ax, ay, 9, u.side, Q); let b = 0; for (let i = 0; i < n; i++) { const t = Q[i]; if (t === u || !t.solidB) continue; const rel = (u.vx - t.vx) * nx + (u.vy - t.vy) * ny; if (rel < 8) continue; b += (t.x - u.x) * -ny + (t.y - u.y) * nx > 0 ? -1 : 1; } u.dodge = u.dodge * .5 + clamp(b, -1, 1) * .5; }
  if (u.dodge) { const k = u.dodge * .75, a = nx, b = ny; nx = a - b * k; ny = b + a * k; const l = Math.hypot(nx, ny); nx /= l; ny /= l; }
  const v = Math.min(spd, d * 5 + 12); u.wx = nx * v; u.wy = ny * v; return d;
}

// ── 매 틱의 몸놀림 ──
export function act(w, u) {
  const g = u.g; u.sT += DT; u.at += DT;
  if (u.supp > 0) u.supp = Math.max(0, u.supp - DT * (g && g.mode === 'defend' ? .42 : .26)); if (u.fireT > 0) u.fireT -= DT; if (u.melT > 0) u.melT -= DT; if (u.melCd > 0) u.melCd -= DT; if (u.cd > 0) u.cd -= DT; if (u.relT > 0) u.relT -= DT; if (u.nadeCd > 0) u.nadeCd -= DT; if (u.seenT > 0) u.seenT -= DT; if (u.sayT > 0) u.sayT -= DT; if (u.auraT > 0) u.auraT -= DT;
  if (u.chargeT > 0) u.chargeT -= DT; if (u.rallyT > 0) u.rallyT -= DT; if (u.ammoT > 0) u.ammoT -= DT; if (u.focusT > 0 && (u.focusT -= DT) <= 0) u.focusM = 1; if (u.bugleT > 0) u.bugleT -= DT; if (u.rushT > 0) u.rushT -= DT; if (u.skCd > 0) u.skCd -= DT * (u.ammoT > 0 ? 1.6 : 1); if (u.hitT > 0) u.hitT -= DT;
  u.solidB = u.z < 13 && u.st !== S.FALL && u.st !== S.WOUND && u.st !== S.GONE && u.st !== S.SWIM && !u.actor; u.brace = 1; u.trac = u.chargeT > 0 ? 1.5 : 1;
  if (u.st !== S.FREE) { stateTick(w, u); return; }
  if (u.wire && u.slow < .3 && !u.civ) { w.hurt(u, u.wire.def.hurt * DT, null, 'wire', 0, 0); if (u.side === 1 || u.role === 'work') { u.wire.hp -= DT * (u.role === 'work' ? 40 : 7); if (u.wire.hp <= 0) w.breakProp(u.wire, u, 0, 0); } if (u.st !== S.FREE) return; } u.wire = null;
  if (u.civ || u.actor) { walker(w, u); return; }
  u.thinkT -= DT; if (u.tgt && (!u.tgt.live || u.tgt.st === S.WOUND || u.tgt.st === S.FALL)) { u.tgt = null; u.thinkT = Math.min(u.thinkT, .1); } if (u.thinkT <= 0) { think(w, u); if (u.st !== S.FREE) return; }
  const T = u.tgt, defend = g && g.aggr <= 0; let spd = 0, d = 1e9; u.low = false;
  // 속도: 땅, 비탈, 제압, 물건, 구령
  const base = (u.run ? u.def.run : u.def.walk) * u.spdMul * TERR[u.terr].spd * u.slow * (u.slope ? (u.lvT > 0 ? .62 : .88) : 1) * (1 - .4 * u.supp * (u.chargeT > 0 || u.bugleT > 0 ? .25 : 1)) * (u.chargeT > 0 ? 1.42 : 1) * (u.bugleT > 0 ? 1.16 : u.rushT > 0 ? 1.12 : 1) * (u.rallyT > 4.5 ? 1.3 : 1) * (g && g.side === 0 && g.aggr > 0 ? 1.1 : 1) * (.86 + .14 * u.breath) * (w.perk.ford > 1 && u.side === 0 && !u.ally && (TERR[u.terr] === TERR[TI.shallow] || g && g.moving && g.thn && (u.gx - u.x) * g.thx + (u.gy - u.y) * g.thy < 0) ? w.perk.ford : 1);   /* 마지막은 나루의 덤: 얕은 물을 건널 때와 적을 등지고 물러날 때 */
  if (T) {
    const dx = T.x - u.x, dy = T.y - u.y; d = Math.sqrt(dx * dx + dy * dy) || 1; const reach = u.r + T.r + (u.mel ? u.mel.reach : 0);
    if (u.mel && d < reach && T.z < 14 && (!T.veh || T.cls === 'emp') && !(g.bl && g.moving && dx * g.hc + dy * g.hs < .4 * d)) {                     // 맞붙음: 찌르고, 계속 민다
      melee(w, u, T, d); u.breath = Math.max(0, u.breath - DT * (u.chargeT > 0 || u.bugleT > 0 ? .025 : u.rushT > 0 ? .13 : defend ? .032 + .013 * Math.min(3, u.aimed) : .055)); const p = (u.chargeT > 0 ? 62 : u.rushT > 0 || u.bugleT > 0 ? 54 : defend ? 20 : 40) * (u.melT > .1 ? 1 : .6) * (.5 + .5 * u.breath); u.wx = dx / d * p; u.wy = dy / d * p; u.ang = turnTo(u.ang, Math.atan2(dy, dx), 14 * DT); const firm = defend && u.breath > .3; u.brace = firm ? 2.7 : defend ? 1.25 : 1.15; u.trac = firm ? 2.2 : 1.35; u.setT = 0; setAn(u, u.melT > 0 ? 'melee' : 'aim', u.melT > .43); return;
    }
  }
  if (u.gk === K.HOLD) { u.wx = u.wy = 0; }
  else {
    let gx = u.gx, gy = u.gy; if (u.gk === K.NEAR && T) { gx = u.gx = T.x; gy = u.gy = T.y; } else if (u.gk === K.SLOT && g && (g.moving || g.order === 'escort') && !u.cov) { slotXY(w, g, u, sv); gx = u.gx = sv[0]; gy = u.gy = sv[1]; } else if (u.gk === K.CARE && u.actU) { gx = u.actU.x; gy = u.actU.y; }
    // 쏠 때가 되면 걸음을 멈추고 쏜다(돌격 중이 아니면)
    const W = u.w, can = T && W && d < W.range * w.rangeMul(u, T) && u.relT <= 0; let stop = false;
    if (can && u.gk === K.NEAR && !u.assault && d > 54 && (u.cd < .16 || u.burst > 0) && !W.still) stop = true; if (u.gk === K.NEAR && u.want > 0 && d <= u.want) stop = true; if (u.gk === K.SLOT && g && !g.moving && can && u.supp < .8 && (u.cd < .1 || u.burst > 0) && Math.hypot(gx - u.x, gy - u.y) < 60 && !u.run) stop = true;
    if (stop) { u.wx = u.wy = 0; } else spd = steer(w, u, gx, gy, base);
  }
  const moving = u.wx * u.wx + u.wy * u.wy > 60, v = Math.hypot(u.vx, u.vy);
  // 숨: 맞붙고 달려들면 줄고, 방어 모드로 서서 고르면 빨리 돌아온다. 숨이 차면 찌르는 힘과 걸음이 떨어진다
  if (u.assault && moving) u.breath = Math.max(0, u.breath - DT * .016); else if (u.breath < 1) u.breath = Math.min(1, u.breath + DT * (moving ? .035 : defend ? .13 : .05)); if (u.breath < .34 && (w.tick + u.i * 11) % 44 === 0) w.emit('pant', u.x, u.y, 25, u.ang, 0, 0, u); if (v < 16 && !moving) u.setT += DT; else u.setT = 0; u.low = !moving && (defend || u.supp > .5 || (u.w && u.w.still && u.setT > .3)); u.inCov = !!(u.cov && Math.hypot(u.cov.x - u.x, u.cov.y - u.y) < 13); u.brace = !moving && defend ? (u.breath < .3 ? 1.25 : u.supp < .6 || g.form === 'wall' ? 2.7 : 1.4) : 1; if (u.brace > 2) u.trac = 2.2;
  // 사격
  let shot = false; if (T && u.w && d < u.w.range * 1.3 && !(u.assault && u.w.range > 130 && moving && w.rng.next() < .9)) { if (u.w.kind === 'mortar' || u.w.kind === 'nade' || sees(w.M, u.x, u.y, 22, T.x, T.y, 20)) shot = fire(w, u, T, d); else if (u.gk === K.HOLD || u.gk === K.SLOT) u.blindT = (u.blindT || 0) + DT; }
  // 바라보는 곳
  if (u.fireT > 0 || (T && !moving && d < 260)) u.ang = turnTo(u.ang, T ? Math.atan2(T.y - u.y, T.x - u.x) : u.aang, 13 * DT); else if (moving) u.ang = turnTo(u.ang, Math.atan2(u.wy, u.wx), 11 * DT); else if (g && u.gk === K.SLOT) u.ang = turnTo(u.ang, g.form === 'circle' && u.oa !== undefined ? u.oa + g.dir : g.dir, 5 * DT);
  // 그림 동작
  if (u.fireT > 0) { if (u.w && u.w.kind === 'nade') setAn(u, 'throw', shot); else setAn(u, u.low ? 'crouchfire' : 'fire', shot); } else if (moving || v > 26) setAn(u, v > 58 || u.run ? 'run' : 'walk'); else if (u.relT > 0) setAn(u, 'reload'); else if (u.low) setAn(u, 'crouch'); else if (T && d < 260) setAn(u, 'aim'); else setAn(u, 'idle');
  // 방어 모드의 숨 고르기
  if (defend && g.side === 0 && !moving && u.hp < u.maxHp && u.st === S.FREE) u.hp = Math.min(u.maxHp, u.hp + 1.0 * DT * (u.supp > .4 ? .4 : 1));
}

function stateTick(w, u) {
  switch (u.st) {
    case S.STUN: setAn(u, 'hit'); if (u.sT >= u.stDur) w.setSt(u, S.FREE); break;
    case S.AIR: setAn(u, 'air'); break;
    case S.DOWN: setAn(u, 'down'); if (u.sT >= u.stDur) { w.setSt(u, S.GETUP, .36); setAn(u, 'getup', true); } break;
    case S.GETUP: if (u.sT >= u.stDur) w.setSt(u, S.FREE); break;
    case S.FALL: setAn(u, u.sT < .46 ? 'fall' : 'down'); if (u.sT >= (u.canWound ? .55 : 2.1)) { if (u.canWound) { w.setSt(u, S.WOUND); u.woundT = 9.5; } else w.remove(u); } break;
    case S.WOUND: { setAn(u, 'down'); if (!(u.reviver && u.reviver.live && u.reviver.st === S.ACT && u.reviver.actU === u)) u.woundT -= DT; if (u.woundT <= 0) { u.canWound = false; w.setSt(u, S.FALL); u.sT = 1.1; w.lostForGood(u); } break; }
    case S.SWIM: { setAn(u, 'walk'); u.swimT += DT; const M = w.M, o = M.at(u.x, u.y); if (M.type[o] !== TI.deep) { w.setSt(u, S.DOWN, .5); w.emit('splash', u.x, u.y, 0, .8); break; } if (u.swimT > .5) { if ((w.tick + u.i) % 10 === 0) { let bx = 0, by = 0, bd = 1e9; const H = w.stage.swimHome; for (let k = 0; k < 16; k++) { const a = k / 16 * 6.283, c = Math.cos(a), s = Math.sin(a); for (let r = 16; r < 260; r += 16) if (walkable(M, u.x + c * r, u.y + s * r) && (!H || Math.abs((u.y + s * r) / 32 - H[u.side]) < Math.abs((u.y + s * r) / 32 - H[1 - u.side]))) { if (r < bd) { bd = r; bx = c; by = s; } break; } } u.pdx = bx; u.pdy = by; } u.wx = u.pdx * 30; u.wy = u.pdy * 30; } if (u.swimT > 14) { u.x += 0; w.hurt(u, 6 * DT, null, 'cold', 0, 0); } break; }
    case S.ACT: actTick(w, u); break;
    case S.EXIT: { const d = steer(w, u, u.exitX, u.exitY, u.def.run); if (u.wx || u.wy) u.ang = Math.atan2(u.wy, u.wx); setAn(u, 'run'); if (d < 20 || u.sT > 30) w.remove(u); break; }
  }
}
function actTick(w, u) {
  u.wx = u.wy = 0; u.low = u.act !== 'blow' && u.act !== 'throw';
  if (u.act === 'throw') { setAn(u, 'throw'); if (!u.actDone && u.sT > .3) { u.actDone = true; if (u.type === 'engineer') { throwNade(w, u, u.actX, u.actY, {name: '폭약', kind: 'nade', dmg: 70, r: 50, imp: 420, boom: 'm', scatter: 4}, 1); if (u.actU && u.actU.veh) u.actU.veh.fuse = .9; } else { throwNade(w, u, u.actX, u.actY, GRENADE, u.dmgMul); } w.emit('toss', u.x, u.y, 24, 0, 0, 0, u); } }
  else if (u.act === 'heal') {
    setAn(u, 'heal'); const t = u.actU; if (!t || (t.st !== S.WOUND && !t.live) || Math.hypot(t.x - u.x, t.y - u.y) > 34) { w.setSt(u, S.FREE); u.thinkT = 0; return; }
    const g = u.g; if (g && g.thd < 125 && t.st === S.WOUND) { const c = -(g.thx || 0) * 30, s = -(g.thy || 0) * 30; if (walkable(w.M, u.x + c * .7, u.y + s * .7)) { u.x += c * DT; u.y += s * DT; t.x += c * DT; t.y += s * DT; } }      // 끌어내기
    const h = 17 * PACE * DT * (u.ammoT > 0 ? 1.4 : 1) * (u.side || u.ally ? 1 : w.perk.heal); if (t.st === S.WOUND) { t.woundT = Math.min(9.5, t.woundT + DT * .5); t.reT = (t.reT || 0) + DT; u.healed += h * .5; if (t.reT > 2) { t.reT = 0; w.revive(t, u); } } else w.heal(t, h, u);
  } else if (u.act === 'dig') { setAn(u, 'dig'); const p = u.actU; if (p && p.def) { if (!p.alive) { p.reT = (p.reT || 0) + DT; if (p.reT > 1.6) { p.reT = 0; w.rebuild(p); } } else p.hp = Math.min(p.maxHp, p.hp + 75 * DT); } if ((w.tick & 15) === 0) w.emit('digdust', u.actX, u.actY, 0, 0, 0, 0, u); }
  else if (u.act === 'blow') { setAn(u, 'blow'); }
  if (u.sT >= u.stDur) { w.setSt(u, S.FREE); u.thinkT = Math.min(u.thinkT, .08); }
}
// 민간인·배우: 정해진 곳으로 걷는다. 적이 가까우면 웅크려 멈춘다(맞지 않음).
function walker(w, u) {
  let stop = false; if (u.civ) { if ((w.tick + u.i) % 9 === 0) { const L = w.live[1], n = w.liveN[1]; u.scare = false; for (let k = 0; k < n; k++) { const t = L[k], dx = t.x - u.x, dy = t.y - u.y; if (dx * dx + dy * dy < 18000) { u.scare = true; break; } } } stop = u.scare; }
  const sp = (u.run ? u.def.run : u.def.walk) * TERR[u.terr].spd; let d = 0; if (stop || u.wait) u.wx = u.wy = 0; else d = steer(w, u, u.gx, u.gy, sp); const v = u.wx * u.wx + u.wy * u.wy; if (v > 9) u.ang = turnTo(u.ang, Math.atan2(u.wy, u.wx), 11 * DT); u.solidB = !stop && !u.actor; u.atGoal = d < u.gr + 2;
  if (u.anLock) return; setAn(u, stop ? 'crouch' : v > 9 ? (u.run ? 'run' : 'walk') : 'idle');
}

// 방어하는 부대의 병사를 엄폐 자리에 앉힌다
export function assignCovers(w, g) {
  const M = w.M, C = M.covers; for (const u of g.units) if (u.cov) { u.cov.taken = 0; u.cov = null; } if (g.aggr > 0 || g.moving || g.broken > 0 || !C.length) return; const fx = Math.cos(g.dir), fy = Math.sin(g.dir), R = g.side ? 100 : g.form === 'wall' ? 44 : 74;
  for (const u of g.units) { if (!u.live || u.veh || u.st === S.WOUND || u.role === 'care' || u.role === 'rear' || u.role === 'gun') continue; slotXY(w, g, u, sv); let best = null, bs = R; for (let k = 0; k < C.length; k++) { const c = C[k]; if (c.taken || (c.p && !c.p.alive)) continue; const dx = c.x - sv[0], dy = c.y - sv[1]; if (Math.abs(dx) > R || Math.abs(dy) > R) continue; if (c.p && c.nx * fx + c.ny * fy < .3) continue; const s = Math.hypot(dx, dy) - (c.q - .5) * 30; if (s < bs) { bs = s; best = c; } } if (best) { best.taken = u.id; u.cov = best; } }
}
export {explode};
