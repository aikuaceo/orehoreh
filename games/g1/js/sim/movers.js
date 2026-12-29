// 길을 따라 움직이는 배경 탈것(나룻배, 기차, 수송선: stage.movers)과, 병사를 태우고 오는 배(물결·우군의 boat).
//   movers: [{id:'ferry', art:'ferry', at:8, path:[[30,2],[31,16]], speed:42, trips:4, every:38, stop:7, back:true, drop:{civ_woman:3}, cars:[{art:'rail_tender', gap:112}], solid:true}]
import {S} from './unit.js';
import {DT} from './physics.js';
import {T, TI, walkable} from './map.js';
import {HULL} from './propdefs.js';
import {shove} from './vehicles.js';
import {whenOk, spawnWave, spawnAlly, addCiv} from './script.js';
import {angDiff, turnTo, clamp} from './geo.js';

const px = p => [p[0] * T, p[1] * T];
export function initMovers(w) {
  w.movers = []; for (const m of w.stage.movers || []) {
    const P = (m.path || [m.pos || m.at2 || [0, 0]]).map(px), L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
    const H = HULL[m.art] || {len: 90, wid: 36, h: 30}, list = [{art: m.art, gap: 0}, ...(m.cars || [])].map(c => { const h = HULL[c.art] || H; return {art: c.art, gap: c.gap || 0, x: 0, y: 0, px: 0, py: 0, ang: 0, len: h.len, wid: h.wid, h: h.h, body: {side: -1, x: 0, y: 0, veh: {ang: 0, hl: h.len / 2 * .94, hw: h.wid / 2 * .9, spd: 0, def: {h: h.h, crush: 0}}}}; });
    const o = {m, id: m.id || m.art, P, L, len: L[L.length - 1], s: 0, v: 0, dir: 1, st: 'wait', t: 0, trip: 0, start: 0, parts: list, show: m.show ?? (m.at === undefined && !m.when), ang0: m.ang === undefined ? null : m.ang * Math.PI / 180, water: !!H.boat, train: !!H.train, solid: m.solid ?? true, wait: m.at ?? 0};
    w.movers.push(o); locate(o, true); o.next = o.wait;
  }
}
// 길을 따라 s 만큼 간 자리(앞뒤로 넘치면 곧게 잇는다)
function at(o, s, out) {
  const P = o.P, L = o.L; if (P.length < 2) { out[0] = P[0][0]; out[1] = P[0][1]; out[2] = o.ang0 || 0; return; } let i = 0; while (i < P.length - 2 && s > L[i + 1]) i++; const d = L[i + 1] - L[i] || 1, k = (s - L[i]) / d, a = P[i], b = P[i + 1]; out[0] = a[0] + (b[0] - a[0]) * k; out[1] = a[1] + (b[1] - a[1]) * k; out[2] = Math.atan2(b[1] - a[1], b[0] - a[0]);
}
const A = [0, 0, 0];
function locate(o, now) {
  for (const c of o.parts) { const w0 = o.train ? c.len * .32 : 0; at(o, o.s - c.gap, A); let x = A[0], y = A[1], a = A[2]; if (w0) { at(o, o.s - c.gap - w0, A); const bx = A[0], by = A[1]; at(o, o.s - c.gap + w0, A); a = Math.atan2(A[1] - by, A[0] - bx); x = (A[0] + bx) / 2; y = (A[1] + by) / 2; } else if (o.ang0 !== null && (o.P.length < 2 || !o.m.speed)) a = o.ang0; else if (o.dir < 0 && !o.m.rev) a += Math.PI;
    c.px = c.x; c.py = c.y; c.x = x; c.y = y; if (now) { c.px = x; c.py = y; c.ang = a; } else c.ang = o.train ? a : turnTo(c.ang, a, (o.m.turn || .8) * DT); const b = c.body; b.x = x; b.y = y; b.veh.ang = c.ang; b.veh.spd = o.v * (o.dir < 0 && o.train ? -1 : 1); }
}
export function stepMovers(w) {
  for (const o of w.movers) {
    const m = o.m, spd = m.speed || 0; o.t += DT;
    if (o.st === 'wait') { if (w.t >= o.next && whenOk(w, o.trip ? null : m.when)) { o.st = spd && o.P.length > 1 ? 'go' : 'stay'; o.show = true; o.start = w.t; o.t = 0; if (m.say && !o.said) { o.said = true; w.out('radio', {who: m.who || '안내병', text: m.say}); } if (m.banner && !o.trip) w.out('banner', {title: m.banner, sub: m.sub || '', kind: m.kind || 'info'}); w.emit(o.train ? 'toot' : 'horn', o.parts[0].x, o.parts[0].y, 0, 0, 0, 0, null); } }
    else if (o.st === 'go') {
      const left = o.dir > 0 ? o.len - o.s : o.s, acc = m.acc || Math.max(10, spd * .5), want = Math.min(spd, Math.sqrt(2 * acc * Math.max(0, left)) + 5); o.v += clamp(want - o.v, -acc * 1.6 * DT, acc * DT); o.s += o.v * o.dir * DT;
      if (o.t > .12 && (w.tick & 3) === 0 && o.v > 6) { const h = o.parts[0]; if (o.train) w.emit('steam', h.x + Math.cos(h.ang) * h.len * .34, h.y + Math.sin(h.ang) * h.len * .34, 50, o.v, 0, 0, null); else if (o.water) w.emit('wake', h.x - Math.cos(h.ang) * h.len * .42, h.y - Math.sin(h.ang) * h.len * .42, 0, h.ang, h.wid, o.v, null); }
      if (left <= 1.2 || (o.dir > 0 ? o.s >= o.len : o.s <= 0)) { o.s = o.dir > 0 ? o.len : 0; o.v = 0; o.t = 0; if (o.dir > 0) { o.st = 'stop'; arrive(w, o); } else { o.trip++; o.st = 'wait'; o.dir = 1; o.next = Math.max(w.t + (m.stop ?? 5) * .6, o.start + (m.every || 0)); if (o.trip >= (m.trips || 1)) { o.st = 'end'; if (m.gone) w.later(out(w, o) ? 0 : 14, () => { o.show = false; }); } } }
    } else if (o.st === 'stop') { if (o.t > (m.stop ?? 6)) { if (m.back) { o.dir = -1; o.st = 'go'; o.t = 0; } else if (out(w, o)) { o.show = false; o.trip++; if (o.trip < (m.trips || 1)) { o.s = 0; o.st = 'wait'; o.next = Math.max(w.t, o.start + (m.every || 0)); locate(o, true); } else o.st = 'end'; } else o.st = 'end'; } }
    if (!o.show) continue; if (o.st === 'go' || o.v) locate(o); else for (const c of o.parts) { c.px = c.x; c.py = c.y; }
    if (o.solid) for (const c of o.parts) { if (c.x < -200 || c.y < -200 || c.x > w.M.w + 200 || c.y > w.M.h + 200) continue; shove(w, c.body); }
  }
}
const out = (w, o) => { const c = o.parts[o.parts.length - 1]; return c.x < -20 || c.y < -20 || c.x > w.M.w + 20 || c.y > w.M.h + 20; };
function arrive(w, o) {
  const m = o.m, h = o.parts[0], a = h.ang, bx = h.x + Math.cos(a) * (h.len / 2 + 16), by = h.y + Math.sin(a) * (h.len / 2 + 16); if (m.arrive) w.out('radio', {who: m.who || '안내병', text: m.arrive});
  const land = (x, y) => { if (walkable(w.M, x, y)) return [x, y]; for (let r = 12; r < 90; r += 12) for (let k = 0; k < 8; k++) { const q = a + (k - 3.5) * .4, X = h.x + Math.cos(q) * (h.len / 2 + r), Y = h.y + Math.sin(q) * (h.len / 2 + r); if (walkable(w.M, X, Y)) return [X, Y]; } return [x, y]; };
  if (m.drop) { let k = 0; for (const [art, n] of Object.entries(m.drop)) for (let i = 0; i < n; i++, k++) { const j = k; w.later(.35 + j * .32, () => { const p = land(bx - Math.sin(a) * ((j % 3) - 1) * 15, by + Math.cos(a) * ((j % 3) - 1) * 15); addCiv(w, art, p[0], p[1], m.to, m.run); }); } }
  if (m.wave) { const p = land(bx, by); w.later(.4, () => { const q = {...m.wave, i: w.waveList.length, done: true, from: [p[0] / T, p[1] / T], n: Object.values(m.wave.units).reduce((s, v) => s + v, 0)}; w.waveList.push(q); spawnWave(w, q); }); }
  if (m.ally) { const p = land(bx, by); w.later(.4, () => spawnAlly(w, {...m.ally, from: [p[0] / T, p[1] / T]})); }
}

// ── 배를 타고 오는 부대 ── q.boat = {art, n, path:[[x,y]…], gap, speed}. 병사는 닿을 때까지 배 안에 있고, 배가 가라앉으면 물에 빠져 헤엄친다.
export function sail(w, g, side, list, b, dir0) {
  const P = b.path.map(px), n = b.n || Math.max(1, Math.ceil(list.length / (b.cap || 7))), a = Math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]), gap = (b.gap || 2.4) * T, boats = [], c = w.addGroup(side, g.name + ' 배', 'boat'); c.order = 'none'; c.ally = side === 0; g.boats = boats; g.sea = true; g.hx = P[P.length - 1][0]; g.hy = P[P.length - 1][1];
  for (let k = 0; k < n; k++) { const off = (k - (n - 1) / 2) * gap, back = (k * 37 % 5) * 14, sx = -Math.sin(a) * off, sy = Math.cos(a) * off, u = w.spawn('boat', side, P[0][0] + sx - Math.cos(a) * back, P[0][1] + sy - Math.sin(a) * back, {veh: b.art || 'landing_craft', ang: a, nation: g.nation}); if (!u) continue; u.path = P.map(p => [p[0] + sx, p[1] + sy]); u.pathI = 1; u.exiting = true; u.ally = side === 0; if (b.speed) u.veh.def = {...u.veh.def, spd: b.speed}; u.load = []; u.wg = g; w.join(c, u); boats.push(u); }
  list.forEach((q, i) => { const u = boats[i % Math.max(1, boats.length)]; if (u) { u.load.push(q); g.due = (g.due || 0) + 1; } }); g.dir = dir0 ?? a; return boats;      // due: 아직 배 안에 있는 사람 수
}
export function unload(w, u) {
  const L = u.load || [], g = u.wg, V = u.veh, a = V.ang; u.load = null; if (!g) return; w.emit('horn', u.x, u.y, 0, 1, 0, 0, u);
  L.forEach((q, k) => w.later(.15 + (k >> 1) * .24, () => { const s = (k & 1 ? 1 : -1) * 8, f = V.hl + 10 + (k % 3) * 6; let x = u.x + Math.cos(a) * f - Math.sin(a) * s, y = u.y + Math.sin(a) * f + Math.cos(a) * s; for (let r = 0; r < 8 && !walkable(w.M, x, y); r++) { x += Math.cos(a) * 9; y += Math.sin(a) * 9; } board(w, g, q, x, y, a); }));
  w.later(.15 + (L.length >> 1) * .24 + 1.4, () => { if (u.live) beach(w, u); });
}
// 다 내리고 나면 배는 온 길로 되돌아간다(빈 배는 적으로 세지 않는다)
function beach(w, u) {
  const V = u.veh, P = u.path, art = u.art; w.remove(u);
  const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const len = L[L.length - 1], h = HULL[art] || {len: 76, wid: 28, h: 22}, c = {art, gap: 0, x: u.x, y: u.y, px: u.x, py: u.y, ang: V.ang, len: h.len, wid: h.wid, h: h.h, body: {side: -1, x: u.x, y: u.y, veh: {ang: V.ang, hl: h.len / 2 * .94, hw: h.wid / 2 * .9, spd: 0, def: {h: h.h, crush: 0}}}};
  w.movers.push({m: {art, speed: 46, rev: true, trips: 1, gone: true}, id: 'boat', P, L, len, s: len, v: 0, dir: -1, st: 'go', t: 0, trip: 0, start: 0, parts: [c], show: true, ang0: null, water: true, train: false, solid: false, next: 0});
}
function board(w, g, q, x, y, a) { g.due = Math.max(0, (g.due || 0) - 1); g.gone = false; if (!w.groups.includes(g)) w.groups.push(g); const t = w.spawn(q.type, g.side, x, y, {...q.o, ang: a}); if (!t) return null; if (g.ally) t.ally = true; t.vx = Math.cos(a) * 70; t.vy = Math.sin(a) * 70; w.join(g, t); if (g.sea) { g.sea = false; g.ax = g.cx = x; g.ay = g.cy = y; } g.lastN = g.units.length; return t; }
// 배가 부서지면 탄 사람은 물에 뛰어든다
export function sink(w, u) {
  const L = u.load || [], g = u.wg; w.emit('sunk', u.x, u.y, 0, u.veh.ang, u.veh.hl, 0, u, u.art); u.load = null; if (g) L.forEach((q, k) => { const t = board(w, g, q, u.x + Math.cos(k * 2.4) * 18, u.y + Math.sin(k * 2.4) * 14, k * 2.4); if (!t) return; if (w.M.type[w.M.at(t.x, t.y)] === TI.deep) { w.setSt(t, S.SWIM); t.swimT = 0; } t.hp *= .55; });
}
void angDiff;
