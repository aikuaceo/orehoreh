// 싸움: 사격, 날아가는 탄·포탄·수류탄·로켓, 폭발, 근접, 피해. 탄은 실제로 날아가 지나는 길에 있는 것을 맞힌다.
import {S} from './unit.js';
import {DT, GRAV, push, query} from './physics.js';
import {NS, propDist} from './map.js';
import {sees} from './nav.js';
import {clamp, angDiff, segDist2, TAU} from './geo.js';
import {counter, STANCE, SPENT, RUSHED, SALVO} from '../data/units.js';
import {keeps} from './group.js';

const NEAR = new Array(200), AROUND = new Array(200);

export class Shot {
  constructor() { this.live = false; this.k = ''; this.x = 0; this.y = 0; this.z = 0; this.px = 0; this.py = 0; this.pz = 0; this.vx = 0; this.vy = 0; this.vz = 0; this.side = 0; this.by = null; this.w = null; this.dmg = 0; this.left = 0; this.t = 0; this.T = 0; this.sx = 0; this.sy = 0; this.tx = 0; this.ty = 0; this.cov = -1; this.tgt = null; this.hot = 0; this.b = 0; this.r = 0; this.rot = 0; this.ap = 0; this.far = false; this.mul = 1; this.sz = 0; }
}
function take(w) { const P = w.shots; for (let q = 0; q < P.length; q++) { const s = P[w.shotI = (w.shotI + 1) % P.length]; if (!s.live) { s.live = true; s.t = 0; s.hot = 0; s.cov = -1; s.tgt = null; s.b = 0; s.rot = 0; s.ap = 0; s.mul = 1; s.sz = 0; w.shotN++; return s; } } return null; }

// 밤·안개·연막에서 보이는가. 너무 가까우면 언제나 보인다
export function canSee(w, u, t, d2) {
  if (d2 < 3600) return true;
  if (w.dark > 0 && t.lit < .3 && t.seenT <= 0) { const R = w.nightR * u.sightMul; if (d2 > R * R) return false; }
  if (w.fogR && d2 > w.fogR * w.fogR) return false;
  for (let i = 0; i < w.smokes.length; i++) { const s = w.smokes[i]; if (s.d < .35) continue; const r = s.r * .82; if (segDist2(s.x, s.y, u.x, u.y, t.x, t.y) < r * r) return false; }
  return true;
}

// 표적 고르기: 가까움, 상성, 집중 지시, 이미 여러 명이 노리는지를 함께 셈한다
export function pickTarget(w, u, range) {
  const L = w.live[1 - u.side], n = w.liveN[1 - u.side], g = u.g, foc = g && g.focus && g.focus.live ? g.focus : null, veh = u.veh, at = u.role === 'hunt' || (u.w1 && u.w1.kind === 'rocket'); let b1 = null, s1 = 1e9, b2 = null, s2 = 1e9;
  for (let k = 0; k < n; k++) {
    const t = L[k]; if (t.civ || t.st === S.SWIM && w.tick % 3) continue; const dx = t.x - u.x, dy = t.y - u.y, d2 = dx * dx + dy * dy; if (d2 > range * range) continue; const d = Math.sqrt(d2);
    let s = d / Math.pow(counter(u.cls, t.cls), 1.3);
    if (t.veh) { if (at) s -= 190; else if (veh) s -= 60; else if (u.role === 'work') s -= 20; else s += t.cls === 'emp' ? 60 : 340; } else if (at && u.w === u.w1) s += 60;
    if (t === u.tgt) s -= 26; if (t === foc) s -= 420; if (d < 30) s -= 110; if (u.role === 'mark' && t.cls === 'cmd') s -= 160; if (t.st === S.DOWN || t.st === S.AIR) s += 40;
    s += t.aimed * 5; if (u.focusT > 0) { const fx = t.x - u.focusX, fy = t.y - u.focusY; if (fx * fx + fy * fy < 11000) s -= 300; }
    if (s < s1) { if (!canSee(w, u, t, d2)) continue; b2 = b1; s2 = s1; b1 = t; s1 = s; } else if (s < s2) { if (!canSee(w, u, t, d2)) continue; b2 = t; s2 = s; }
  }
  if (b1 && b2 && Math.hypot(b1.x - u.x, b1.y - u.y) > 50 && !sees(w.M, u.x, u.y, 22, b1.x, b1.y, 20) && sees(w.M, u.x, u.y, 22, b2.x, b2.y, 20)) return b2;
  return b1;
}

// ── 쏘기 ── T 를 겨눈다. 이번 틱에 쏘았으면 true
export function fire(w, u, T, d) {
  const W = u.w; if (!W || u.relT > 0 || u.cd > 0) return false;
  if (W.setup && u.setT < W.setup) return false; if (d > W.range * w.rangeMul(u, T) || (W.min && d < W.min)) return false;
  if (u.burst <= 0) { u.burst = W.burst || 1; }
  const a = Math.atan2(T.y - u.y, T.x - u.x), low = u.low; u.aang = a; u.fireT = .28; u.seenT = 1.3; u.burst--; u.shots++;
  const ca = Math.cos(a), sa = Math.sin(a), mx = u.x + ca * 15, my = u.y + sa * 11, mz = low ? 13 : 20; let mul = u.dmgMul; if (u.chargeT > 0) mul *= 1.1; if (u.focusT > 0) mul *= u.focusM; if (u.side === 0 && !u.veh && u.g) { const on = u.g.mode === 'attack'; mul *= STANCE[on ? 'attack' : 'defend'].fire; if (on && w.salvo.live && !w.salvo.on && T && T.g && keeps(T.g)) mul *= SALVO.open; }
  if (W.kind === 'gun') {
    let sp = W.spread * (1 + Math.min(1.2, (Math.abs(u.vx) + Math.abs(u.vy)) / 70)) * (1 + u.supp * 1.5) * (low ? .84 : 1) * (u.g && u.g.morale < 25 ? 1.3 : 1); if (u.focusT > 0) sp *= .6; if (w.flareOn && u.side === 0 && T.lit > .3) sp *= .85; if (T.level < u.level) sp *= .85; if (w.dark > 0 && T.lit < .3) sp *= 1.3;
    const lead = d / W.vel * .8, tx = T.x + T.vx * lead, ty = T.y + T.vy * lead, aa = Math.atan2(ty - my, tx - mx) + w.rng.gauss() * sp, s = take(w);
    if (s) { s.k = 'bullet'; s.x = s.px = s.sx = mx; s.y = s.py = s.sy = my; s.z = s.pz = mz; s.vx = Math.cos(aa) * W.vel; s.vy = Math.sin(aa) * W.vel; s.vz = (17 - mz + T.z) / (Math.max(20, d) / W.vel); s.side = u.side; s.by = u; s.w = W; s.dmg = W.dmg * mul; s.left = W.range * 1.22; s.tgt = T; s.ap = W.ap || 0; s.T = W.range; }
    w.emit('shot', mx, my, mz, aa, W.burst > 2 ? 2 : 1, 0, u, W);
  } else if (W.kind === 'mortar') { let ox = 0, oy = 0; if (!openAt(w, u.side, T.x, T.y, 50)) { ox = ca * 52; oy = sa * 52; } shell(w, u, W, T.x + T.vx * .9 + ox, T.y + T.vy * .9 + oy, mul); w.emit('shot', mx, my, 26, -Math.PI / 2, 3, 0, u, W); }
  else if (W.kind === 'rocket' || W.kind === 'cannon') { rocket(w, u, W, T, d, mul, mx, my, 18); w.emit('shot', mx, my, 20, a, 4, 0, u, W); if (!u.veh) { u.vx -= ca * 26; u.vy -= sa * 26; } }
  else if (W.kind === 'nade') { throwNade(w, u, T.x + T.vx * .5, T.y + T.vy * .5, W, mul); }
  u.mag--; if (u.mag <= 0 && W.reload) { u.relT = W.reload * (u.ammoT > 0 ? .4 : 1) / (u.side || u.ally ? 1 : w.perk.reload); u.mag = W.mag; u.burst = 0; if (W.ping) w.emit('ping', u.x, u.y, 20, 0, 0, 0, u); } else if (u.burst > 0) u.cd = W.gap; else u.cd = W.pause * w.rng.range(.85, 1.18) * (u.ammoT > 0 ? .72 : 1) * (u.focusT > 0 ? .55 : 1) * (u.side && !u.veh && w.salvo.live && u.g && keeps(u.g) ? w.salvo.on ? SALVO.cdOn : SALVO.cdOff : 1);
  return true;
}
export function shell(w, u, W, tx, ty, mul = 1, o = {}) {
  const s = take(w); if (!s) return null; const sc = W.scatter ?? 20, a = w.rng.next() * TAU, q = Math.sqrt(w.rng.next()) * sc, T = (W.flight || 1.5) * (o.slow || 1);
  s.k = 'shell'; s.sx = s.x = s.px = o.x ?? u.x; s.sy = s.y = s.py = o.y ?? u.y; s.z = s.pz = 20; s.tx = clamp(tx + Math.cos(a) * q, 12, w.M.w - 12); s.ty = clamp(ty + Math.sin(a) * q, 12, w.M.h - 12); s.T = T; s.side = u ? u.side : 0; s.by = u; s.w = W; s.dmg = W.dmg * mul; s.r = W.r; s.b = o.big || 0; s.far = !!o.far; s.mul = o.H || 230; return s;
}
export function rocket(w, u, W, T, d, mul, mx, my, mz) {
  const s = take(w); if (!s) return null; const lead = d / W.vel * .85, a = Math.atan2(T.y + T.vy * lead - my, T.x + T.vx * lead - mx) + w.rng.gauss() * W.spread * (1 + u.supp);
  s.k = W.kind === 'cannon' ? 'shot' : 'rocket'; s.x = s.px = s.sx = mx; s.y = s.py = s.sy = my; s.z = s.pz = mz; s.vx = Math.cos(a) * W.vel; s.vy = Math.sin(a) * W.vel; s.vz = 0; s.side = u.side; s.by = u; s.w = W; s.dmg = W.dmg * mul; s.r = W.r; s.left = Math.min(W.range * 1.15, d + 46 + w.rng.next() * 40); s.tgt = T; s.rot = a; s.ap = 1; return s;
}
export function throwNade(w, u, tx, ty, W, mul = 1) {
  const s = take(w); if (!s) return null; const sc = W.scatter ?? 12; tx += (w.rng.next() - .5) * sc * 2; ty += (w.rng.next() - .5) * sc * 2; const d = Math.hypot(tx - u.x, ty - u.y), T = .42 + d / 260;
  s.k = 'nade'; s.x = s.px = u.x; s.y = s.py = u.y; s.z = s.pz = 28; s.vx = (tx - u.x) / T; s.vy = (ty - u.y) / T; s.vz = (GRAV * T * T / 2 - 28) / T; s.side = u.side; s.by = u; s.w = W; s.dmg = W.dmg * mul; s.r = W.r; s.T = T + .55; s.b = 0; s.rot = 0; return s;
}
// 우리 편이 몸을 맞댄 자리에는 던지지 않는다: (x,y) 둘레 r 안에 side 편이 없으면 true
const NQ = new Array(40);
export function openAt(w, side, x, y, r = 44) { const n = query(w, x, y, r, side, NQ); for (let i = 0; i < n; i++) if (NQ[i].live && !NQ[i].civ && NQ[i].st !== S.WOUND) return false; return true; }
export const GRENADE = {name: '수류탄', kind: 'nade', dmg: 37, r: 44, imp: 340, boom: 's', scatter: 9, supp: .35};

// ── 날아가는 것들 ──
export function stepShots(w) {
  const P = w.shots, M = w.M;
  for (let i = 0; i < P.length; i++) {
    const s = P[i]; if (!s.live) continue; s.px = s.x; s.py = s.y; s.pz = s.z; s.t += DT;
    if (s.k === 'bullet') bullet(w, s, M);
    else if (s.k === 'shell') { const q = s.t / s.T; if (q >= 1) { s.live = false; w.shotN--; explode(w, s.tx, s.ty, 0, {r: s.r, dmg: s.dmg, imp: s.w.imp, side: s.side, by: s.by, size: s.b ? 'l' : s.w.boom || 'm', arc: true, kind: s.w.sfx === 'mortar_launch' ? 'mortar' : undefined}); continue; } s.x = s.sx + (s.tx - s.sx) * q; s.y = s.sy + (s.ty - s.sy) * q; s.z = s.mul * 4 * q * (1 - q) + 8; if (!s.hot && s.T - s.t < .75) { s.hot = 1; w.emit('whistle', s.tx, s.ty, 0, s.T - s.t, s.r, 0, null); } if (s.t >= s.T - .02) s.hot = 0; }
    else if (s.k === 'rocket' || s.k === 'shot') heavy(w, s, M);
    else if (s.k === 'nade') { s.vz -= GRAV * DT; s.x += s.vx * DT; s.y += s.vy * DT; s.z += s.vz * DT; s.rot += .5; const c = cell(M, s.x, s.y); if (M.hi[c] > s.z + 4 && s.z > 0) { s.x = s.px; s.y = s.py; s.vx *= -.35; s.vy *= -.35; } if (s.z <= 0) { s.z = 0; if (s.vz < -60) { s.vz *= -.36; w.emit('bounce', s.x, s.y, 0, 0, 0, 0, null); } else s.vz = 0; s.vx *= .55; s.vy *= .55; } if (s.t >= s.T) { s.live = false; w.shotN--; explode(w, s.x, s.y, s.z, {r: s.r, dmg: s.dmg, imp: s.w.imp, side: s.side, by: s.by, size: s.w.boom || 's'}); } }
    if (s.live && s.k !== 'shell' && (s.x < -40 || s.y < -40 || s.x > M.w + 40 || s.y > M.h + 40)) { s.live = false; w.shotN--; }   /* 포탄은 지도 밖에서 날아온다: 떨어질 때까지 지우지 않는다 */
  }
}
const cell = (M, x, y) => clamp(y / NS | 0, 0, M.nh - 1) * M.nw + clamp(x / NS | 0, 0, M.nw - 1);

function bullet(w, s, M) {
  const sp = s.w.vel * DT, dx = s.vx * DT, dy = s.vy * DT, x0 = s.x, y0 = s.y, U = w.units, H = w.hash; s.x += dx; s.y += dy; s.z += s.vz * DT; s.left -= sp;
  // 막는 것: 집·담(높이), 모래주머니(확률). 13px 마다 본다
  const n = Math.max(1, Math.ceil(sp / 13)); let stop = 1.01;
  for (let k = 1; k <= n; k++) {
    const t = k / n, x = x0 + dx * t, y = y0 + dy * t, c = cell(M, x, y), hi = M.hi[c]; if (!hi && M.covAt[c] < 0) continue; const from = Math.hypot(x - s.sx, y - s.sy), q = M.covAt[c];
    if (q >= 0 && q !== s.cov) { const p = M.props[q]; if (p.alive && propDist(p, x, y) < 7) { s.cov = q; const T = s.tgt, near = T ? Math.hypot(T.x - x, T.y - y) : 99; if (from > 30 || p.h > 30) { const pr = p.h > 30 && p.def.house ? 1 : near < 34 ? p.cover * (T && T.low ? 1.12 : .8) * (T && !T.side && !T.ally ? w.perk.cover : 1) : p.cover * (p.h > 21 ? .85 : .3); if (w.rng.next() < pr) { hitProp(w, p, s.dmg * (s.ap ? 2 : .5), s.by, dx / sp, dy / sp); w.emit('block', x, y, Math.min(p.h, s.z), Math.atan2(-dy, -dx), 0, 0, near < 34 ? T : null, p.def.mat); stop = t; break; } } } }
    else if (q < 0 && hi > s.z && from > 14) { w.emit('block', x, y, s.z, Math.atan2(-dy, -dx), 0, 0, null, 'stone'); stop = t; break; }
  }
  // 몸: 지나온 선분에 가장 먼저 닿은 상대편
  const ex = x0 + dx * Math.min(1, stop), ey = y0 + dy * Math.min(1, stop), cx0 = clamp((Math.min(x0, ex) - 26) / 32 | 0, 0, H.w - 1), cx1 = clamp((Math.max(x0, ex) + 26) / 32 | 0, 0, H.w - 1), cy0 = clamp((Math.min(y0, ey) - 26) / 32 | 0, 0, H.h - 1), cy1 = clamp((Math.max(y0, ey) + 26) / 32 | 0, 0, H.h - 1); let best = null, bt = 2; const ux = dx / sp, uy = dy / sp;
  for (let j = cy0; j <= cy1; j++) for (let i = cx0; i <= cx1; i++) for (let k = H.head[j * H.w + i]; k >= 0; k = H.next[k]) {
    const u = U[k]; if (u.side === s.side || u.civ || !u.live || u.st === S.WOUND || u.st === S.FALL) continue; const qx = u.x - x0, qy = u.y - y0, a = qx * ux + qy * uy; if (a < -4 || a > sp * Math.min(1, stop) + 4) continue; let R = u.veh ? u.r + 4 : (u.low ? u.r * .84 : u.r) + 1.6; if (u.st === S.DOWN) R *= .55; const off = Math.abs(-qx * uy + qy * ux);
    if (off < R) { if (a / sp < bt) { bt = a / sp; best = u; } } else if (off < 24 && !u.veh && u.supp < 1) { u.supp = Math.min(1, u.supp + s.w.supp * (u.g && u.g.mode === 'defend' ? .55 : .8) * (u.chargeT > 0 || u.bugleT > 0 ? .3 : 1)); }
  }
  if (best) {
    const u = best, T = w.trenchAt(u.x, u.y); s.live = false; w.shotN--; s.x = x0 + dx * bt; s.y = y0 + dy * bt; const d = Math.hypot(u.x - s.sx, u.y - s.sy);
    if (T && d > 44 && !w.trenchAt(s.sx, s.sy) && w.rng.next() < .62 * (u.side || u.ally ? 1 : w.perk.cover)) { w.emit('block', u.x - ux * 8, u.y - uy * 8, 8, Math.atan2(-dy, -dx), 0, 0, u, 'dirt'); return; }
    if (u.level > w.M.levelAt(s.sx, s.sy) && d > 60 && w.rng.next() < .24) { w.emit('block', u.x - ux * 8, u.y - uy * 8, 6, Math.atan2(-dy, -dx), 0, 0, u, 'dirt'); return; }
    if (u.veh) { hitVehicle(w, u, s.dmg, s.ap, Math.atan2(dy, dx), s.by, s.x, s.y, s.w); return; }
    let m = counter(s.by ? s.by.cls : 'inf', u.cls) * w.rng.range(.86, 1.14); if (d > s.T * .7) m *= Math.max(.62, 1 - (d - s.T * .7) / s.T); const cr = w.rng.next() < (u.st === S.DOWN ? .02 : .075) || (s.by && s.by.role === 'mark'); if (cr) m *= 1.6;
    w.hurt(u, s.dmg * m, s.by, 'bullet', ux, uy, cr); w.emit('hit', s.x, s.y, 16, Math.atan2(dy, dx), cr ? 1 : 0, 0, u); push(w, u, ux * s.dmg * 1.5, uy * s.dmg * 1.5); return;
  }
  if (stop <= 1) { s.live = false; w.shotN--; s.x = ex; s.y = ey; return; }
  if (s.left <= 0) { s.live = false; w.shotN--; w.emit('dirt', s.x, s.y, 0, Math.atan2(dy, dx), w.M.type[w.M.at(s.x, s.y)], 0, null); }
}

// 로켓·포탄(직사): 차량, 사람, 소품, 벽에 닿으면 터진다
function heavy(w, s, M) {
  const sp = s.w.vel * DT, n = Math.ceil(sp / 9), dx = s.vx * DT / n, dy = s.vy * DT / n; s.left -= sp;
  for (let k = 0; k < n; k++) {
    s.x += dx; s.y += dy; const from = Math.hypot(s.x - s.sx, s.y - s.sy);
    const m = query(w, s.x, s.y, 14, 1 - s.side, NEAR); let hit = null, bd = 1e9; for (let i = 0; i < m; i++) { const u = NEAR[i]; if (!u.live || u.civ || u.st === S.WOUND) continue; if (u.veh) { if (!inVeh(u, s.x, s.y, 5)) continue; } else if (u !== s.tgt && w.rng.next() < .72) continue; else if (Math.hypot(u.x - s.x, u.y - s.y) > u.r + 4) continue; const d = Math.hypot(u.x - s.x, u.y - s.y); if (d < bd) { bd = d; hit = u; } }
    if (hit) { boomShot(w, s, hit); return; }
    const c = cell(M, s.x, s.y), q = M.covAt[c]; if (q >= 0 && from > 34) { const p = M.props[q]; if (p.alive && propDist(p, s.x, s.y) < 4 && (p.h > 24 || (s.tgt && Math.hypot(s.tgt.x - s.x, s.tgt.y - s.y) < 30))) { hitProp(w, p, s.dmg * 1.4, s.by, s.vx / s.w.vel, s.vy / s.w.vel); boomShot(w, s, null); return; } } else if (M.hi[c] > 26 && from > 20) { boomShot(w, s, null); return; }
  }
  if (s.k === 'rocket' && w.tick % 1 === 0) w.emit('trail', s.x, s.y, s.z, s.rot, 0, 0, null);
  if (s.left <= 0) boomShot(w, s, null);
}
function boomShot(w, s, u) {
  s.live = false; w.shotN--; const W = s.w; if (u && u.veh) hitVehicle(w, u, s.dmg, 1, Math.atan2(s.vy, s.vx), s.by, s.x, s.y, W);
  explode(w, s.x, s.y, u && u.veh ? 14 : 0, {r: W.r, dmg: W.splash * (s.dmg / W.dmg), imp: W.imp, side: s.side, by: s.by, size: W.boom || 'm', skip: u && u.veh ? u : null, flat: !!(u && u.veh)});
}
export function inVeh(v, x, y, pad = 0) { const V = v.veh, c = Math.cos(V.ang), s = Math.sin(V.ang), dx = x - v.x, dy = y - v.y; return Math.abs(dx * c + dy * s) < V.hl + pad && Math.abs(-dx * s + dy * c) < V.hw + pad; }

// 차량: 맞은 방향으로 앞·옆·뒤 장갑을 가른다. ap 0 은 소총탄(튕김)
export function hitVehicle(w, u, dmg, ap, a, by, x, y, W) {
  const V = u.veh, D = V.def, rel = Math.abs(angDiff(a + Math.PI, V.ang)), side = rel < .82 ? 0 : rel > 2.32 ? 2 : 1;
  if (!ap) { w.emit('ric', x, y, 16, a + Math.PI, 0, 0, u); if (u.cls === 'emp') w.hurt(u, dmg * .35, by, 'bullet', Math.cos(a), Math.sin(a)); else if (D.arm[1] >= 1) w.hurt(u, dmg * .22, by, 'bullet', 0, 0); else if (w.rng.next() < .1) w.hurt(u, 1, by, 'bullet', 0, 0); return; }
  const base = ap > 1 ? ap * (dmg / 38) : dmg, m = D.arm[side] * w.rng.range(.88, 1.12); w.hurt(u, base * m, by, 'at', Math.cos(a), Math.sin(a), side === 2); V.rockV += (side === 1 ? 1 : .5) * 3.2; w.emit('ap', x, y, 18, a, side, base * m, u); V.spd *= .7;
}

// ── 폭발 ── 거리로 줄어드는 피해와 밀어내는 힘. 벽 뒤는 덜 맞는다.
export function explode(w, x, y, z, o) {
  const {r, dmg, imp = 300, side = -1, by = null, size = 'm'} = o, M = w.M, R = r * 1.7, n = query(w, x, y, R, -1, AROUND), water = M.typeAt(x, y) === 'deep';
  for (let i = 0; i < n; i++) {
    const u = AROUND[i]; if (!u.live || u === o.skip) continue; const dx = u.x - x, dy = u.y - y, d = Math.max(0, Math.hypot(dx, dy) - (u.veh ? u.r * .6 : 3)); if (d > R) continue;
    const f = d < r ? 1 - .72 * (d / r) : .28 * (1 - (d - r) / (R - r)), own = side >= 0 && u.side === side; let occ = d < 12 ? 1 : sees(M, x, y, 16, u.x, u.y, 14) ? 1 : .22; const tr = w.trenchAt(u.x, u.y); if (tr && d > 13) occ *= w.trenchAt(x, y) ? .7 : .42; else if (u.inCov && d > 16) occ *= .72;
    if (u.veh) { if (d < r) w.hurt(u, dmg * f * (u.cls === 'emp' ? 1.1 : .16 + .25 * (u.veh.def.arm[0] > .55 ? 1 : 0)) * (own ? .2 : 1), by, 'blast', 0, 0); u.veh.rockV += f * 2; continue; }
    if (!u.civ) { const c = by ? counter(by.cls, u.cls) : 1; w.hurt(u, dmg * f * occ * c * (own ? .18 : 1) * w.rng.range(.88, 1.12), by, 'blast', dx, dy); u.supp = Math.min(1, u.supp + f * .7 * occ); }
    const l = Math.hypot(dx, dy) || 1, k = imp * f * (.35 + .65 * occ) * (own ? .2 : 1) * (u.civ ? 0 : 1), a = l < 3 ? w.rng.next() * TAU : 0, ux = l < 3 ? Math.cos(a) : dx / l, uy = l < 3 ? Math.sin(a) : dy / l; u.lastBy = by; push(w, u, ux * k, uy * k, f > .42 && !tr && !own ? .95 * f : 0);
  }
  for (const p of nearProps(w, x, y, R)) { const d = Math.max(0, propDist(p, x, y)); if (d < R) hitProp(w, p, dmg * (d < r ? 1.9 - 1.4 * d / r : .35), by, (p.x - x) / (d + 1), (p.y - y) / (d + 1), true); }
  if (!o.flat && !water && size !== 's' && M.typeAt(x, y) !== 'bridge') w.crater(x, y, size === 'l' ? 26 : 17); w.addLight(x, y, size === 'l' ? 300 : size === 'm' ? 210 : 140, .5);
  w.emit('boom', x, y, z, size === 'l' ? 3 : size === 'm' ? 2 : 1, M.type[M.at(x, y)], r, null, o.kind); if (water) w.emit('splash', x, y, 0, size === 'l' ? 4 : 2.4);
}
const PN = [];
export function nearProps(w, x, y, R) { const M = w.M, c = M.pcell; PN.length = 0; for (let j = Math.max(0, (y - R) / c | 0); j <= Math.min(M.pch - 1, (y + R) / c | 0); j++) for (let i = Math.max(0, (x - R) / c | 0); i <= Math.min(M.pcw - 1, (x + R) / c | 0); i++) for (const p of M.phash[j * M.pcw + i]) if (p.alive && !PN.includes(p)) PN.push(p); return PN.slice(); }
export function hitProp(w, p, dmg, by, dx, dy, blast) {
  if (!p.alive || !p.maxHp) return; if (p.def.mat === 'wood' && p.def.fall && !blast) dmg *= .5; p.hp -= dmg; p.shake = Math.min(1, p.shake + dmg / 60); if (p.hp <= 0) w.breakProp(p, by, dx, dy, blast);
}

// ── 근접 ── 닿으면 찌르고 민다. 둘 다 계속 앞으로 힘을 준다.
export function melee(w, u, T, d) {
  const m = u.mel; if (!m || u.melCd > 0) return false; const dx = (T.x - u.x) / (d || 1), dy = (T.y - u.y) / (d || 1); u.melCd = m.cd * w.rng.range(.88, 1.15) * (u.chargeT > 0 ? .72 : 1) * (1.38 - .38 * u.breath); u.melT = .44; u.aang = u.ang = Math.atan2(dy, dx);
  if (T.veh) { hitVehicle(w, T, 4, 0, u.ang, u, T.x - dx * 20, T.y - dy * 20, null); return true; }
  const face = Math.cos(angDiff(T.ang, u.ang)) > .2 ? 1.35 : 1, sp = Math.hypot(u.vx, u.vy); let k = m.dmg * (u.def.meleeMul || 1) * u.dmgMul * counter(u.cls, T.cls) * face * (.64 + .36 * u.breath) * (1 + Math.min(.6, sp / 150)) * w.rng.range(.85, 1.15); if (u.side === 0 && u.g) k *= STANCE[u.g.mode === 'attack' ? 'attack' : 'defend'].melee; if (u.side || (u.g && u.g.mode === 'attack')) k *= 1 + (u.side ? .4 : SPENT) * Math.max(0, .8 - T.breath); if (u.chargeT > 0) k *= 1.7; if (u.bugleT > 0) k *= 1.2; else if (u.rushT > 0 && !(T.g && T.g.mode === 'defend' && T.breath > .3)) k *= RUSHED; if (T.brace > 1.3 && T.supp < .5) k *= .82; const cr = w.rng.next() < .09; if (cr) k *= 1.6;
  if (w.rng.next() < (T.g && T.g.mode === 'defend' && T.st === S.FREE ? .2 : .1)) { w.emit('parry', (u.x + T.x) / 2, (u.y + T.y) / 2, 20, u.ang, 0, 0, T); k *= .25; }
  w.hurt(T, k, u, 'melee', dx, dy, cr); const P = m.push * (u.chargeT > 0 ? 1.9 : u.rushT > 0 ? 1.25 : 1) * (cr ? 1.5 : 1); push(w, T, dx * P, dy * P, cr && u.chargeT > 0 ? .55 : 0); u.vx += dx * 38; u.vy += dy * 38; w.emit('melee', (u.x + T.x) / 2, (u.y + T.y) / 2, 16, u.ang, cr ? 1 : 0, 0, u); return true;
}
