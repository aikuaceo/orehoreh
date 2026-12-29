// 차량과 포: 방향이 있는 상자 몸, 가속·회전, 포탑, 깔아뭉갬, 보병을 옆으로 밀어냄, 부서지면 잔해가 엄폐물이 된다.
import {S} from './unit.js';
import {DT, push, query} from './physics.js';
import {TERR, TI, NS, propDist, addProp} from './map.js';
import {flowDir, lineFree, sees} from './nav.js';
import {clamp, angDiff, turnTo} from './geo.js';
import {pickTarget, fire, nearProps, hitProp, explode} from './combat.js';
import {unload, sink} from './movers.js';
import {shut} from './script.js';

const Q = new Array(120), dv = [0, 0];
export function stepVehicle(w, u) {
  const V = u.veh, D = V.def, g = u.g; u.px = u.x; u.py = u.y; V.pang = V.ang; V.ptur = V.tur; u.sT += DT; u.solidB = false; if (u.cd > 0) u.cd -= DT; if (u.seenT > 0) u.seenT -= DT; if (V.mgCd > 0) V.mgCd -= DT; if (V.gunKick > 0) V.gunKick = Math.max(0, V.gunKick - DT * 3.4); u.setT += DT; if (u.fireT > 0) u.fireT -= DT;
  V.rockV += (-V.rock * 90 - V.rockV * 7) * DT; V.rock += V.rockV * DT;
  if (V.fuse > 0) { V.fuse -= DT; if (V.fuse <= 0) { w.hurt(u, 330 * D.arm[2] * .7, u.lastBy, 'satchel', 0, 0, true); if (!u.live) return; } }
  const hurtK = u.hp / u.maxHp; if (hurtK < .45 && (w.tick & 3) === 0) w.emit('vsmoke', u.x - Math.cos(V.ang) * V.hl * .5, u.y - Math.sin(V.ang) * V.hl * .5, D.h, hurtK, 0, 0, u);
  u.thinkT -= DT; if (u.thinkT <= 0) { u.thinkT = .5; const T = D.w || D.mg ? pickTarget(w, u, 390) : null; if (T !== u.tgt) { if (u.tgt) u.tgt.aimed = Math.max(0, u.tgt.aimed - 1); u.tgt = T; if (T) T.aimed++; } if (!u.tgt2 || !u.tgt2.live || w.rng.next() < .4) u.tgt2 = near(w, u, 220); }
  let T = u.tgt; if (T && (!T.live || T.st === S.WOUND)) T = u.tgt = null; const d = T ? Math.hypot(T.x - u.x, T.y - u.y) : 1e9, los = T && sees(w.M, u.x, u.y, D.h, T.x, T.y, 18);
  // 움직임
  let go = 0; if (!D.still && !(u.hold && !u.path)) go = plan(w, u, T, d, los); V.spd += clamp(go - V.spd, -(D.acc * 1.9) * DT, D.acc * DT); if (Math.abs(V.spd) < .4 && !go) V.spd = 0;
  if (V.spd) { const nx = u.x + Math.cos(V.ang) * V.spd * DT, ny = u.y + Math.sin(V.ang) * V.spd * DT; if (roll(w, u, nx, ny)) { u.x = nx; u.y = ny; } V.trackT += Math.abs(V.spd) * DT; if (V.trackT > 9) { V.trackT = 0; w.emit('track', u.x - Math.cos(V.ang) * V.hl * .3, u.y - Math.sin(V.ang) * V.hl * .3, 0, V.ang, D.wid, V.spd, u); } }
  u.vx = Math.cos(V.ang) * V.spd; u.vy = Math.sin(V.ang) * V.spd; u.ang = V.ang; u.level = w.M.levelAt(u.x, u.y); shove(w, u);
  // 포탑·포
  if (D.w) {
    let want = V.ang; if (T && los) want = Math.atan2(T.y - u.y, T.x - u.x); if (D.tur) V.tur = turnTo(V.tur, want, D.tur * DT); else { const off = clamp(angDiff(want, V.ang), -(D.arc || .4), D.arc || .4); V.tur = turnTo(V.tur, V.ang + off, .6 * DT); if (T && los && Math.abs(angDiff(want, V.ang)) > (D.arc || .4) * .9 && !go) V.ang = turnTo(V.ang, want, D.turn * .7 * DT); }
    if (T && los && u.cd <= 0 && d < u.w1.range && Math.abs(angDiff(want, V.tur)) < .07) { const big = T.veh || T.g && T.g.n > 0 && (query(w, T.x, T.y, 46, T.side, Q) >= 2 || T.inCov || w.rng.next() < .5); if (big || D.w === 'quad50') { const x = u.x, y = u.y, L = D.len * .56; u.x += Math.cos(V.tur) * L * .7; u.y += Math.sin(V.tur) * L * .7; u.w = u.w1; if (fire(w, u, T, d)) { if (u.w1.kind === 'cannon') { V.gunKick = 1; V.rockV -= 2.6; V.spd *= .8; } } u.x = x; u.y = y; } }
  }
  if (D.mg && u.tgt2 && u.tgt2.live && !u.tgt2.veh) mg(w, u, V, u.tgt2);
  if (g && g.side === 0 && u.hp < u.maxHp * .5 && g.mode === 'defend') u.hp += DT;
}
function near(w, u, r) { const n = query(w, u.x, u.y, r, 1 - u.side, Q); let b = null, bd = 1e9; for (let i = 0; i < n; i++) { const t = Q[i]; if (!t.live || t.civ || t.veh || t.st === S.WOUND) continue; const d = Math.hypot(t.x - u.x, t.y - u.y); if (d < bd) { bd = d; b = t; } } return b; }
function mg(w, u, V, T) {
  const W = u.w2, d = Math.hypot(T.x - u.x, T.y - u.y); if (V.mgCd > 0 || d > W.range || !sees(w.M, u.x, u.y, 28, T.x, T.y, 18)) return; const a = Math.atan2(T.y - u.y, T.x - u.x); if (V.mgBurst <= 0) V.mgBurst = W.burst; V.mgBurst--; V.mgCd = V.mgBurst > 0 ? W.gap : W.pause * w.rng.range(.8, 1.3);
  const keep = [u.w, u.cd, u.mag, u.burst, u.relT, u.x, u.y, u.setT]; u.w = W; u.cd = 0; u.relT = 0; u.mag = 99; u.burst = 2; u.x += Math.cos(a) * V.hl * .75; u.y += Math.sin(a) * V.hw * .9; fire(w, u, T, d); [u.w, u.cd, u.mag, u.burst, u.relT, u.x, u.y, u.setT] = keep;
}
// 어디로 얼마나 빨리 갈지
function plan(w, u, T, d, los) {
  const V = u.veh, D = V.def, g = u.g, M = w.M; if (D.boat) return row(w, u); if (V.revT > 0) { V.revT -= DT; V.ang = turnTo(V.ang, V.ang + u.side2, D.turn * .5 * DT); return -D.spd * .5; }
  let gx, gy, stop = 24, k = 1; const giving = u.yieldT > 0;
  if (giving) { u.yieldT -= DT; gx = u.yx; gy = u.yy; stop = 14; }   // 길을 비키는 중
  else if (u.path) { const p = u.path[u.pathI]; if (!p) { u.atGoal = true; return 0; } if (u.gates && shut(u)) return 0; gx = p[0]; gy = p[1]; if (Math.hypot(gx - u.x, gy - u.y) < 46) { u.pathI++; return V.spd; } if (u.cargo && !u.pass) { const f = foeNear(w, u); if (f < 120) { u.pinT = Math.min(14, u.pinT + DT); k = u.pinT > 10 ? .45 : 0; } else { u.pinT = Math.max(0, u.pinT - DT * .5); if (f < 190) k = .55; } } /* 적이 붙으면 멈추지만 10초 묶이면 느리게라도 나아간다 */ stop = 10; }
  else if (g && g.side === 1) { const Z = g.zone; if (g.order === 'hold') { if (T && los && d < u.w1.range * .95) return 0; gx = u.homeX ?? u.x; gy = u.homeY ?? u.y; stop = 30; } else if (Z && Math.hypot(Z.x - u.x, Z.y - u.y) > Z.r * .55) { gx = Z.x; gy = Z.y; if (T && los && d < 230 && !u.tank0) { k = g.order === 'charge' ? .9 : u.cd < 1.3 && u.w1.kind === 'cannon' ? 0 : .55; } } else if (T) { gx = T.x; gy = T.y; stop = g.order === 'charge' ? 30 : 135; if (los && d < 150 && g.order !== 'charge') return 0; } else return 0; }
  else if (g) { if (g.aggr > 0 && T) { gx = T.x; gy = T.y; stop = 175; if (los && d < 200) return 0; } else { gx = g.ax + Math.cos(g.dir) * (30 + (u.i % 2) * 20) - Math.sin(g.dir) * (u.i % 2 ? 60 : -60); gy = g.ay + Math.sin(g.dir) * 30 + Math.cos(g.dir) * (u.i % 2 ? 60 : -60); stop = 34; } }
  else return 0;
  const dx = gx - u.x, dy = gy - u.y, r = Math.hypot(dx, dy); if (r < stop) return 0; let a = Math.atan2(dy, dx);
  if ((w.tick + u.i) % 6 === 0 || u.dirT <= 0) { u.dirT = 1; u.clear = lineFree(M, M.vcost, u.x, u.y, gx, gy); if (!u.clear || r > 200) { const F = w.fieldTo(gx, gy, true); if (F && flowDir(M, M.vcost, F, u.x, u.y, dv) >= 0 && (dv[0] || dv[1])) { u.pdx = dv[0]; u.pdy = dv[1]; u.clear = false; } else u.clear = true; } } if (!u.clear) a = Math.atan2(u.pdy, u.pdx);
  // 앞차가 막으면 기다린다
  if (u.ghostT > 0) u.ghostT -= DT; if (u.heldT > 0) u.heldT -= DT; const k0 = k; if (!giving) for (let i = 0; i < w.vehN; i++) { const o = w.vehs[i]; if (o === u || !o.live || o.veh.def.still && o.side !== u.side || (u.ghostT > 0 && o.side === u.side)) continue; const ox = o.x - u.x, oy = o.y - u.y, l = Math.hypot(ox, oy); if (l < V.hl + o.veh.hl + 26 && (ox * Math.cos(V.ang) + oy * Math.sin(V.ang)) / l > .72) { const col = o.side === u.side && o.path && u.path && Math.cos(angDiff(o.veh.ang, V.ang)) > .5; if (!col && o.i > u.i && Math.abs(o.veh.spd) >= 3) continue; const held = col && (shut(o) || o.heldT > 0 || o.pinT > 0 || Math.abs(o.veh.spd) >= 3); if (held) u.heldT = .3; if (o.side === u.side && k > 0 && !held) { u.wtT += DT; if (u.path && !o.path && u.wtT > .7 && o.yieldT <= 0) giveWay(w, u, o); if (u.wtT > 9) { u.wtT = 0; u.ghostT = 5; } } k = held && o.veh.spd >= 3 && l > V.hl + o.veh.hl + 8 ? Math.min(k, o.veh.spd / D.spd) : 0; if (Math.abs(o.veh.spd) < 3 && l < V.hl + o.veh.hl + 8) { u.waitT = (u.waitT || 0) + DT; if (u.waitT > 3) { u.waitT = 0; V.revT = 1.1; } } break; } }
  if (k === k0 && u.wtT > 0) u.wtT = Math.max(0, u.wtT - DT * .5);
  const e = angDiff(a, V.ang), tr = D.turn * (Math.abs(V.spd) < 6 ? 1.15 : 1); V.ang = turnTo(V.ang, a, tr * DT); const t = TERR[M.type[M.at(u.x, u.y)]], v = D.spd * k * (.35 + .65 * t.spd) * Math.max(0, Math.cos(e)) * (Math.abs(e) > .9 ? .15 : 1) * clamp(r / 60, .35, 1);
  if (v > 8 && Math.abs(V.spd) < 2.5) { V.stuckT += DT; if (V.stuckT > 2.6) { V.stuckT = 0; V.revT = 1.3; u.side2 = -u.side2; } } else V.stuckT = Math.max(0, V.stuckT - DT * 2); return v;
}
// 길 비켜 주기: 호송 차가 오는 길에 선 우군 차가 길 옆(갈 수 있는 쪽)으로 물러선다
function giveWay(w, u, o) {
  if (o.veh.def.still || o.veh.def.boat) return; const M = w.M, a = Math.atan2(o.y - u.y, o.x - u.x), h = u.veh.ang, R = o.veh.hw + u.veh.hw + 46, s0 = Math.sin(angDiff(a, h)) >= 0 ? 1 : -1;
  for (const s of [s0, -s0]) for (const q of [R, R * .7]) { const x = o.x - Math.sin(h) * s * q, y = o.y + Math.cos(h) * s * q; if (x < 30 || y < 30 || x > M.w - 30 || y > M.h - 30 || !lineFree(M, M.vcost, o.x, o.y, x, y)) continue; o.yx = x; o.yy = y; o.yieldT = 7; return; }
  o.yieldT = 2;
  o.yx = o.x; o.yy = o.y;
}
// 배: 물 위의 길만 따라간다. 닿으면 병사를 내린다.
function row(w, u) {
  const V = u.veh, D = V.def, p = u.path && u.path[u.pathI]; if (!p) { if (!u.atGoal) { u.atGoal = true; unload(w, u); } return 0; } const dx = p[0] - u.x, dy = p[1] - u.y, r = Math.hypot(dx, dy), last = u.pathI === u.path.length - 1; if (r < (last ? 9 : 34)) { u.pathI++; if (last) V.spd = 0; return last ? 0 : V.spd; }
  const a = Math.atan2(dy, dx), e = angDiff(a, V.ang); V.ang = turnTo(V.ang, a, D.turn * DT); if ((w.tick + u.i) % 5 === 0 && V.spd > 8) w.emit('wake', u.x - Math.cos(V.ang) * V.hl * .8, u.y - Math.sin(V.ang) * V.hl * .8, 0, V.ang, D.wid, V.spd, null); return D.spd * Math.max(.2, Math.cos(e)) * (last ? clamp(r / 50, .22, 1) : 1);
}
function foeNear(w, u) { const L = w.live[1 - u.side], n = w.liveN[1 - u.side]; let b = 1e18; for (let k = 0; k < n; k++) { const dx = L[k].x - u.x, dy = L[k].y - u.y, q = dx * dx + dy * dy; if (q < b) b = q; } return Math.sqrt(b); }

// 옮겨 갈 자리에 막는 것이 있는가. 깔아뭉갤 수 있으면 부수며 지나간다.
function roll(w, u, nx, ny) {
  const V = u.veh, M = w.M, c = Math.cos(V.ang), s = Math.sin(V.ang), f = V.spd < 0 ? -1 : 1; if (V.def.boat) return true;
  for (let k = -1; k <= 1; k++) { const x = nx + c * V.hl * .86 * f - s * V.hw * .8 * k, y = ny + s * V.hl * .86 * f + c * V.hw * .8 * k, o = M.at(x, y); if (x < 6 || y < 6 || x > M.w - 6 || y > M.h - 6) { if (u.path || u.exiting || (x < -30 || y < -30 || x > M.w + 30 || y > M.h + 30)) continue; if (Math.hypot(nx - M.w / 2, ny - M.h / 2) > Math.hypot(u.x - M.w / 2, u.y - M.h / 2)) { V.spd = 0; return false; } continue; } if (M.type[o] === TI.deep || M.type[o] === TI.cliff) { V.spd *= -.1; V.stuckT += .3; return false; } }
  const P = nearProps(w, nx + c * V.hl * .5 * f, ny + s * V.hl * .5 * f, V.hl * .7); let ok = true;
  for (const p of P) { let hit = false; for (let k = -1; k <= 1 && !hit; k++) { for (let q = 1; q >= .4 && !hit; q -= .3) if (propDist(p, nx + c * V.hl * q * f - s * V.hw * .84 * k, ny + s * V.hl * q * f + c * V.hw * .84 * k) < 3) hit = true; } if (!hit) continue;
    if (V.def.crush && p.def.crush && p.def.crush <= V.def.crush) { V.spd *= 1 - p.def.crush * .8; V.rockV += 1.6 + p.def.crush * 4; if (p.def.expl) u.lastBy = null; w.breakProp(p, u, c * f, s * f, false, true); } else if (!p.solid) continue; else { if (Math.abs(V.spd) > 12) V.rockV += 2; V.spd = 0; ok = false; V.stuckT += .06; } }
  return ok;
}
// 보병과의 접촉: 옆으로 밀어내고, 빠르게 달릴 때 앞에 있던 적은 넘어뜨린다
function shove(w, u) {
  const V = u.veh, c = Math.cos(V.ang), s = Math.sin(V.ang), n = query(w, u.x, u.y, V.hl + 4, -1, Q);
  for (let i = 0; i < n; i++) { const t = Q[i]; if (t.veh || t === u || t.z > V.def.h || t.st === S.GONE || t.actor) continue; const dx = t.x - u.x, dy = t.y - u.y, a = dx * c + dy * s, b = -dx * s + dy * c, px = V.hl + t.r - Math.abs(a), py = V.hw + t.r - Math.abs(b); if (px <= 0 || py <= 0) continue;
    if (t.st === S.FALL || t.st === S.WOUND) { if (t.st === S.WOUND) { t.y += b > 0 ? 1 : -1; } continue; }
    if (py < px || Math.abs(a) < V.hl * .8) { const g = b < 0 ? -1 : 1; t.x += -s * g * Math.min(py, 3); t.y += c * g * Math.min(py, 3); t.vx += -s * g * 20; t.vy += c * g * 20; } else { const g = a < 0 ? -1 : 1; t.x += c * g * Math.min(px, 3); t.y += s * g * Math.min(px, 3); }
    if (V.spd > 13 && a > V.hl * .3 && t.side !== u.side && t.live && !t.civ) { if ((t.crushT || 0) < w.t) { t.crushT = w.t + 1.1; const g = b < 0 ? -1 : 1; w.hurt(t, (20 + V.spd * .55) * (V.def.crush || .4), u, 'crush', c, s); push(w, t, (c * 90 - s * g * 150) * t.mass, (s * 90 + c * g * 150) * t.mass, .42); } } }
}
// 부서짐: 폭발, 불, 잔해
export function wreck(w, u) {
  const V = u.veh; if (V.def.boat) { sink(w, u); u.live = false; u.st = S.GONE; return; } explode(w, u.x, u.y, 10, {r: 62, dmg: 46, imp: 420, side: -1, by: u.lastBy, size: 'l', flat: true, skip: u, kind: 'veh'}); u.live = false; u.st = S.GONE; w.fires.push({x: u.x, y: u.y, r: 26, t: 0, T: 15, dmg: 0, veh: true});
  const D = V.def; addProp(w.M, {id: 'wreck', veh: u.art, x: u.x, y: u.y, ang: V.ang, hw: D.len * .46, hh: D.wid * .46, hp: 900}, false); w.emit('wreck', u.x, u.y, 0, V.ang, V.tur, 0, u, u.art);
}
export {hitProp, NS, shove};
