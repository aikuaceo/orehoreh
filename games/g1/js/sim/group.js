// 부대: 대형의 자리, 행군(좁은 길에서 폭이 줄어듦), 명령, 사기. 우리 소대와 적 물결이 같은 틀을 쓴다.
import {S} from './unit.js';
import {DT} from './physics.js';
import {NS, walkable, TERR} from './map.js';
import {flowDir, nearFree} from './nav.js';
import {clamp, angDiff, turnTo} from './geo.js';

import {RHYTHM, SALVO} from '../data/units.js';

export const FORMS = ['line', 'wedge', 'column', 'loose', 'circle'];
export class Group {
  constructor(id, side, name, kind) {
    this.id = id; this.side = side; this.name = name; this.kind = kind; this.cueId = ''; this.cueAt = -99; this.good = 0; this.goodT = -99; this.units = []; this.mode = 'defend'; this.form = 'line'; this.ax = 0; this.ay = 0; this.dir = 0; this.tx = 0; this.ty = 0; this.moving = false; this.arrive = 0; this.explicit = false;
    this.order = 'hold'; this.aggr = 0; this.phT = 0; this.age = 0; this.morale = 80; this.broken = 0; this.focus = null; this.hx = 0; this.hy = 0; this.cx = 0; this.cy = 0; this.n = 0; this.max = 0; this.hp = 0; this.maxHp = 1; this.thd = 1e9; this.thx = 0; this.thy = 0; this.thn = 0; this.thu = null; this.zone = null;
    this.wl = 200; this.wr = 200; this.spd = 60; this.lag = 0; this.dirty = true; this.ally = false; this.nation = ''; this.escort = null; this.via = null; this.bugle = 0; this.retreatT = 0; this.lost = 0; this.leash = 60; this.holdPos = false; this.patience = 7; this.lastN = 0; this.huntT = 0; this.gone = false; this.runM = false; this.vfield = false; this.fx = 0; this.fy = 0; this.saidT = 0; this.wave = -1; this.fanatic = false; this.rideT = 0; this.tk = false; this.squeeze = false; this.lockDir = false; this.counter = 0; this.then = ''; this.stand = 0; this.wait = 0; this.armor = 0; this.faceTo = null; this.covT = 0; this.hold1 = null; this.bot = null; this.breath = 1; this.fresh = false; this.sleep = 0; this.bl = false; this.blT = 0; this.trip = 0; this.len = 1; this.end = 0; this.ec = 1; this.es = 0; this.hc = 1; this.hs = 0; this.runV = 70; this.mkT = 0; this.formN = 0; this.turnT = 0; this.ph = 0; this.nadeT = 0; this.keep = null; this.calm = 0; this.spent = 0; this.round = 0; this.cut = false;
  }
}
export function addTo(g, u) { if (u.g) { const i = u.g.units.indexOf(u); if (i >= 0) u.g.units.splice(i, 1); u.g.dirty = true; } u.g = g; g.units.push(u); g.max = Math.max(g.max, g.units.length); g.dirty = true; }

// ── 대형 ── 앞(f)·오른쪽(s) 좌표. 앞줄에는 소총·돌격, 양끝에 기관총, 뒤에 의무·박격포·지휘관
const TIER = {line: 0, dash: 1, fire: 2, hunt: 3, work: 4, horn: 6, lead: 5, care: 6, mark: 7, rear: 8, gun: 3, armor: 9, cargo: 9};
export function layout(g) {
  g.dirty = false; if (g.form === 'custom') return; const U = g.units.filter(u => u.live && u.st !== S.WOUND && !u.veh), n = U.length; if (!n) return;
  const front = [], fire = [], back = [], rear = []; for (const u of U) { const t = TIER[u.role] ?? 0; (t <= 1 ? front : t === 2 ? fire : t <= 7 ? back : rear).push(u); }
  const c = Math.cos(g.dir), s = Math.sin(g.dir), lat = u => -(u.x - g.cx) * s + (u.y - g.cy) * c, byLat = (a, b) => lat(a) - lat(b) || a.id - b.id;
  if (g.form === 'line' || g.form === 'loose') {
    const gap = g.form === 'loose' ? 43 : 27, all = front.length, rows = all > 26 ? 3 : all > 9 ? 2 : 1, per = Math.ceil(all / rows); front.sort((a, b) => (a.role === 'dash') - (b.role === 'dash') || a.id - b.id);
    for (let r = 0, k = 0; r < rows; r++) { const row = front.slice(k, k + per).sort(byLat); k += per; row.forEach((u, i) => { u.oy = (i - (row.length - 1) / 2) * gap + (r & 1 ? gap / 2 : 0); u.ox = -r * gap * .95 + (g.form === 'loose' ? ((i * 7 + r * 3) % 5 - 2) * 6 : 0); }); }
    const W = per * gap / 2 + 14, bx = -rows * gap - 6; fire.sort(byLat).forEach((u, i) => { const sd = i % 2 ? 1 : -1; u.oy = sd * (W + (i >> 1) * 30); u.ox = -4 - (i >> 1) * 6; });
    back.sort(byLat).forEach((u, i) => { u.oy = (i - (back.length - 1) / 2) * Math.max(30, W * 1.7 / Math.max(1, back.length)); u.ox = bx - (i & 1) * 16; }); rear.sort(byLat).forEach((u, i) => { u.oy = (i - (rear.length - 1) / 2) * 42; u.ox = bx - 58; });
  } else if (g.form === 'wedge') {
    front.sort((a, b) => (b.role === 'dash') - (a.role === 'dash') || a.id - b.id); front.forEach((u, i) => { const k = (i + 1) >> 1, layer = k > 8 ? 1 : 0, q = layer ? k - 8 : k; u.oy = (i & 1 ? 1 : -1) * q * 23; u.ox = -q * 18 - layer * 40 + 40; });
    fire.sort(byLat).forEach((u, i) => { u.oy = (i & 1 ? 1 : -1) * (130 + (i >> 1) * 28); u.ox = -92; }); back.sort(byLat).forEach((u, i) => { u.oy = (i - (back.length - 1) / 2) * 30; u.ox = -96 - (i & 1) * 16; }); rear.sort(byLat).forEach((u, i) => { u.oy = (i - (rear.length - 1) / 2) * 40; u.ox = -150; });
  } else if (g.form === 'mass') {      // 덩어리: 어깨를 맞대고 모인다
    const L = [...front, ...fire], W = clamp(Math.ceil(Math.sqrt(L.length * 2.1)), 4, 11); L.sort((a, b) => (TIER[a.role] ?? 0) - (TIER[b.role] ?? 0) || a.id - b.id); for (let r = 0; r * W < L.length; r++) { const row = L.slice(r * W, r * W + W).sort(byLat); row.forEach((u, i) => { u.oy = (i - (row.length - 1) / 2) * 20 + (r & 1 ? 9 : 0); u.ox = -r * 19; }); } const bx = -Math.ceil(L.length / W) * 19 - 14; [...back, ...rear].sort(byLat).forEach((u, i, A) => { u.oy = (i - (A.length - 1) / 2) * 30; u.ox = bx - (TIER[u.role] > 7 ? 30 : 0); });
  } else if (g.form === 'wall') {      // 벽: 앞줄이 어깨를 맞대고 두 겹으로 선다. 기관총·박격포·의무병은 제자리(kx,ky)
    const L = front.concat(back.filter(u => u.role === 'work' || u.role === 'lead')), per = Math.max(4, Math.ceil(L.length / 2)); L.sort((a, b) => (a.role === 'lead') - (b.role === 'lead') || a.id - b.id); for (let r = 0; r * per < L.length; r++) { const row = L.slice(r * per, r * per + per).sort(byLat); row.forEach((u, i) => { u.oy = (i - (row.length - 1) / 2) * 21 + (r & 1 ? 10 : 0); u.ox = (g.wf || 0) - r * 19; }); } for (const u of [...fire, ...back, ...rear]) if (!L.includes(u)) { u.ox = u.kx; u.oy = u.ky; }
  } else if (g.form === 'column') { const L = [...front, ...fire, ...back, ...rear]; L.forEach((u, i) => { u.oy = (i % 3 - 1) * 24; u.ox = -(i / 3 | 0) * 25 + 30; });
  } else { const R = Math.max(62, (front.length + fire.length) * 23 / 6.283), ring = [...front]; fire.forEach((u, i) => ring.splice(Math.round((i + .5) * ring.length / Math.max(1, fire.length)), 0, u)); ring.forEach((u, i) => { const a = i / ring.length * 6.283; u.ox = Math.cos(a) * R; u.oy = Math.sin(a) * R; u.oa = a; }); const I = [...back, ...rear]; I.forEach((u, i) => { const a = i / I.length * 6.283, q = R * (.28 + (i & 1) * .24); u.ox = Math.cos(a) * q; u.oy = Math.sin(a) * q; }); }
}
// 자리 → 월드 좌표. 폭이 좁으면 옆으로 접힌다.
export function slotXY(w, g, u, out) {
  if (g.bl && g.moving) return tripXY(w, g, u, out); let s = u.oy, f = u.ox; if (g.moving || g.squeeze) { const lim = s < 0 ? g.wl : g.wr; if (Math.abs(s) > lim) { f -= (Math.abs(s) - lim) * .9; s = Math.sign(s) * lim * (.55 + .45 * ((u.i * 13) % 7) / 7); } }
  const c = Math.cos(g.dir), n = Math.sin(g.dir); let x = g.ax + c * f - n * s, y = g.ay + n * f + c * s; x = clamp(x, 14, w.M.w - 14); y = clamp(y, 14, w.M.h - 14);
  if (!walkable(w.M, x, y)) { const o = nearFree(w.M, x, y, w.M.cost, 8); x = (o % w.M.nw + .5) * NS; y = ((o / w.M.nw | 0) + .5) * NS; } out[0] = x; out[1] = y;
}
function tripXY(w, g, u, out) {
  const t = g.blT, ex = g.ec * u.ox - g.es * u.oy, ey = g.es * u.ox + g.ec * u.oy, qx = u.bx + (ex - u.bx) * t, qy = u.by + (ey - u.by) * t; let f = qx * g.hc + qy * g.hs, s = -qx * g.hs + qy * g.hc; const lim = s < 0 ? g.wl : g.wr; if (Math.abs(s) > lim) { f -= (Math.abs(s) - lim) * .9; s = Math.sign(s) * lim * (.55 + .45 * ((u.i * 13) % 7) / 7); }
  let x = clamp(g.ax + g.hc * f - g.hs * s, 14, w.M.w - 14), y = clamp(g.ay + g.hs * f + g.hc * s, 14, w.M.h - 14); if (!walkable(w.M, x, y)) { const o = nearFree(w.M, x, y, w.M.cost, 8); x = (o % w.M.nw + .5) * NS; y = ((o / w.M.nw | 0) + .5) * NS; } out[0] = x; out[1] = y;
}
// 자리 나눠 갖기: 구실이 같은 사람끼리(앞줄·기관총·뒤·맨 뒤) 지금 선 곳에서 가까운 자리를 갖는다. 그래서 돌아서거나 물러날 때 서로 엇갈리지 않는다
export function seat(g, dir) {
  const U = g.units.filter(u => u.live && u.st !== S.WOUND && !u.veh), n = U.length; if (!n) return; if (g.form === 'custom' && n < g.formN - 4) g.form = 'line'; g.dir = dir; if (g.form !== 'custom') layout(g); else { let a = 0, b = 0; for (const u of U) { a += u.ox / n; b += u.oy / n; } for (const u of U) { u.ox -= a; u.oy -= b; } } g.dirty = false; if (g.form === 'circle') return; const only = g.form === 'wall' ? 0 : -1;
  let mx = 0, my = 0; for (const u of U) { mx += u.x / n; my += u.y / n; } const c = Math.cos(dir), s = Math.sin(dir), cost = (u, q) => { const a = c * q[0] - s * q[1] - u.x + mx, b = s * q[0] + c * q[1] - u.y + my; return a * a + b * b; };
  for (let k = 0; k < 4; k++) { if (only >= 0 && k !== only) continue; const L = U.filter(u => { const t = TIER[u.role] ?? 0; return (t <= 1 ? 0 : t === 2 ? 1 : t <= 7 ? 2 : 3) === k; }), m = L.length; if (m < 2) continue; const Q = L.map(u => [u.ox, u.oy]); for (let it = 0, on = true; on && it < 6; it++) { on = false; for (let i = 0; i < m; i++) for (let j = i + 1; j < m; j++) if (cost(L[i], Q[j]) + cost(L[j], Q[i]) < cost(L[i], Q[i]) + cost(L[j], Q[j]) - 4) { const q = Q[i]; Q[i] = Q[j]; Q[j] = q; on = true; } } L.forEach((u, i) => { u.ox = Q[i][0]; u.oy = Q[i][1]; }); }
}
// 그 자리에 서면 어느 쪽을 볼 것인가: 둘레 600px 안의 적이 많은 쪽
export function faceAt(w, side, x, y, r = 600) { const L = w.live[1 - side], m = w.liveN[1 - side]; let a = 0, b = 0, k = 0; for (let i = 0; i < m; i++) { const t = L[i]; if (t.civ) continue; const dx = t.x - x, dy = t.y - y, d2 = dx * dx + dy * dy; if (d2 > r * r) continue; const q = 1 / (60 + d2 / 60); a += dx * q; b += dy * q; k++; } return k ? Math.atan2(b, a) : null; }
// ── 우리 소대가 명령을 받고 옮겨 갈 때 ── 그 순간 선 자리에서 모두 곧바로 달리기 시작하고, 가는 동안 다음에 설 자리로 모인다
export function orderMarch(w, g, x, y, {face = null} = {}) {
  unwall(g); moveOrder(w, g, x, y, {run: true}); let n = 0, mx = 0, my = 0, v = 0; for (const u of g.units) if (u.live && u.st !== S.WOUND) { mx += u.x; my += u.y; n++; v += (u.veh ? u.veh.def.spd * 1.3 : u.def.run * u.spdMul); if (u.cov) { u.cov.taken = 0; u.cov = null; } } if (!n) return;
  g.ax = mx / n; g.ay = my / n; g.runV = v / n * .92; const dx = g.tx - g.ax, dy = g.ty - g.ay, d = Math.hypot(dx, dy), h = d > 8 ? Math.atan2(dy, dx) : g.dir; g.end = face ?? faceAt(w, g.side, g.tx, g.ty) ?? (d > 130 ? h : g.dir); seat(g, g.end);
  g.ec = Math.cos(g.end); g.es = Math.sin(g.end); g.dir = h; g.hc = Math.cos(h); g.hs = Math.sin(h); g.bl = true; g.blT = 0; g.trip = 0; g.len = clamp(d * .55, 40, 200); g.mkT = 0; g.wl = g.wr = 200; g.ax += g.hc * Math.min(10, d); g.ay += g.hs * Math.min(10, d);
  for (const u of g.units) { if (!u.live) continue; u.bx = u.x - mx / n; u.by = u.y - my / n; if (u.st === S.FREE && !u.veh && u.role !== 'care') { u.assault = false; u.gk = 0; u.gr = 7; u.run = true; u.eng = 0; u.thinkT = Math.max(u.thinkT, .05); } }
}
export function moveOrder(w, g, x, y, {run = false, dir = null} = {}) {
  const o = nearFree(w.M, clamp(x, 10, w.M.w - 10), clamp(y, 10, w.M.h - 10)), fx = (o % w.M.nw + .5) * NS, fy = ((o / w.M.nw | 0) + .5) * NS; if (walkable(w.M, x, y)) { g.tx = x; g.ty = y; } else { g.tx = fx; g.ty = fy; }
  const off = Math.hypot(g.cx - g.ax, g.cy - g.ay); if (off > (g.moving ? 150 : 46) || g.form === 'custom') { g.ax = g.cx; g.ay = g.cy; }
  g.moving = true; g.arrive = 0; g.runM = run; g.faceTo = dir; g.focus = null; g.bl = false;
}

const dv = [0, 0], sv = [0, 0];
// 행군: 기준점이 길을 따라 나아가고 병사는 기준점에 딸린 자리를 좇는다. 뒤처지면 기다린다.
export function march(w, g) {
  if (!g.moving) return; const M = w.M, dx = g.tx - g.ax, dy = g.ty - g.ay, d = Math.hypot(dx, dy); g.age += DT;
  if (d < 14) { g.moving = false; g.ax = g.tx; g.ay = g.ty; if (g.bl) { g.bl = false; g.dir = g.end; g.covT = 0; if (g.mode === 'attack') { g.explicit = false; g.huntT = 0; } for (const u of g.units) u.thinkT = Math.min(u.thinkT, .1); return; } g.dirty = true; if (g.faceTo !== null && g.faceTo !== undefined) g.dir = g.faceTo; return; }
  const F = w.fieldTo(g.tx, g.ty, false); let rem = F ? flowDir(M, M.cost, F, g.ax, g.ay, dv) : -1; if (rem < 0) { dv[0] = dx / d; dv[1] = dy / d; }
  const a = Math.atan2(dv[1], dv[0]); g.dir = turnTo(g.dir, a, (g.bl ? 7 : 3.2) * DT * (Math.abs(angDiff(a, g.dir)) > 2 ? 3 : 1));
  const sp = (g.bl ? g.runV * TERR[M.type[M.at(g.ax, g.ay)]].spd : g.spd * (g.runM ? 1.55 : 1)) * (g.lag > 110 ? .12 : g.lag > 62 ? .5 : 1); if (g.bl) { g.hc = Math.cos(g.dir); g.hs = Math.sin(g.dir); g.trip += sp * DT; const q = Math.min(1, g.trip / g.len); g.blT = q * q * (3 - 2 * q); } let nx = g.ax + dv[0] * sp * DT, ny = g.ay + dv[1] * sp * DT; if (Math.hypot(nx - g.tx, ny - g.ty) > d && d < 20) { nx = g.tx; ny = g.ty; } g.ax = nx; g.ay = ny;
  if ((w.tick + g.id) % 5 === 0) { const c = Math.cos(g.dir), s = Math.sin(g.dir); for (let sd = -1; sd <= 1; sd += 2) { let q = 0; for (; q < 190; q += 14) if (!walkable(M, g.ax - s * sd * (q + 14), g.ay + c * sd * (q + 14))) break; if (sd < 0) g.wl += (Math.max(12, q) - g.wl) * .5; else g.wr += (Math.max(12, q) - g.wr) * .5; } }
}

// ── 부대 상태 갱신(4틱마다) ──
export function updateGroup(w, g) {
  let x = 0, y = 0, n = 0, hp = 0, mh = 0, lag = 0, ln = 0, sp = 1e9, armor = 0, br = 0, ld = 0; const U = g.units;
  for (let k = U.length - 1; k >= 0; k--) { const u = U[k]; if (!u.live) { if (u.st === S.GONE) U.splice(k, 1); continue; } if (u.st === S.WOUND) continue; x += u.x; y += u.y; n++; hp += u.hp; mh += u.maxHp; br += u.veh ? 1 : u.breath; if (u.leader >= 0) ld = .1; const v = u.veh ? u.veh.def.spd : u.def.walk * u.spdMul; if (v < sp && !(u.veh && u.veh.def.still)) sp = v; if (u.veh) armor++; else if (g.moving) { const dx = u.gx - u.x, dy = u.gy - u.y; lag += Math.sqrt(dx * dx + dy * dy); ln++; } }
  g.lost = Math.max(0, g.lastN - n); g.lastN = n; g.n = n; g.hp = hp; g.maxHp = mh || 1; g.armor = armor; g.lag = ln ? lag / ln : 0; if (!n) { if (!U.length && !(g.due > 0)) g.gone = true; return; } // 지침: 적을 앞에 두고 공격 모드로 20초 넘게 몰아붙이면 소대가 지친다(때리는 힘은 줄고 더 다친다). 방어 모드로 서면 몇 초 만에 풀린다
  if (g.side === 0 && !g.ally && g.kind !== 'convoy') { const q = DT * 4; g.fat = g.mode !== 'attack' ? Math.max(0, (g.fat || 0) - q * 3.5) : g.thd < 240 ? Math.min(50, (g.fat || 0) + q) : Math.max(0, (g.fat || 0) - q * .5); g.tired = clamp((g.fat - 20) / 25, 0, 1) * w.tireK; }
  g.breath = br / n * (1 - .62 * (g.tired || 0)); if (g.side === 0 && !g.ally && g.breath < .42 && g.mode === 'attack' && w.t > (g.pantT || 0)) { g.pantT = w.t + 24; const u = U.find(u => u.live && !u.veh && u.st === S.FREE); w.say(u, 'defend', 1, '숨 좀 고릅시다!'); w.out('tired', {squad: g.name, breath: g.breath}); } g.cx = x / n; g.cy = y / n; g.spd = sp < 1e8 ? sp * 1.12 : 50;
  // 가장 가까운 상대와 위협 방향
  const L = w.live[1 - g.side], m = w.liveN[1 - g.side]; let bd = 1e18, bv = 1e18, bu = null, tx = 0, ty = 0, tn = 0; const seek = g.side === 1 && g.kind === 'wave' && g.order !== 'hold'; for (let k = 0; k < m; k++) { const t = L[k]; if (t.civ) continue; const dx = t.x - g.cx, dy = t.y - g.cy, d2 = dx * dx + dy * dy; let v = d2; if (seek && d2 > 14400 && t.g && t.g.n > 3 && (t.st === S.WOUND || (t.x - t.g.cx) * (t.x - t.g.cx) + (t.y - t.g.cy) * (t.y - t.g.cy) > 40000)) v = d2 * 4 + 90000;   /* 물결은 길 위의 한 사람보다 무리를 찾아간다 */ if (v < bv) { bv = v; bd = d2; bu = t; } if (d2 < 230400) { const q = 1 / (40 + Math.sqrt(d2)); tx += dx * q; ty += dy * q; tn++; } }
  g.thd = Math.sqrt(bd); g.thu = bu; g.thn = tn; if (tn) { const l = Math.hypot(tx, ty) || 1; g.thx = tx / l; g.thy = ty / l; }
  // 사기: 잃으면 떨어지고, 지휘관·나팔·시간이 올린다
  if (g.lost) g.morale -= g.lost * (g.side ? 26 : 15) / Math.sqrt(Math.max(4, g.max)); g.morale = clamp(g.morale + (g.mode === 'defend' ? .26 : .1) + ld + (g.bugle > 0 ? .8 : 0), 0, 100); if (g.bugle > 0) g.bugle -= DT * 4;
  if (g.broken > 0) { g.broken -= DT * 4; if (g.broken <= 0) { g.morale = Math.max(g.morale, 46); g.moving = false; g.ph = 0; g.phT = 0; } } else if (g.side === 1 && !g.fanatic && !armor && g.morale < 13 && g.n >= 2 && g.n < g.max * .62 && !w.stage.noRout) rout(w, g);
  if (g.dirty) layout(g); if (g.side === 1 || g.ally) foeOrder(w, g); else ownOrder(w, g);
  // 앞쪽: 위협이 있으면 그쪽을 천천히 바라본다
  if (g.turnT > 0) g.turnT -= DT * 4; if (!g.moving && tn && g.form !== 'circle' && !g.lockDir) { const a = Math.atan2(g.thy, g.thx), d = angDiff(a, g.dir); if (g.side === 0 && !g.ally) { if (Math.abs(d) > (g.mode === 'defend' ? 1.25 : .9) && g.turnT <= 0 && g.thd < 420) { g.turnT = 3; if (g.form === 'wall') for (const u of g.units) { const e = angDiff(g.dir, a), c = Math.cos(e), s = Math.sin(e), x = u.kx, y = u.ky; u.kx = c * x - s * y; u.ky = s * x + c * y; } seat(g, a); g.covT = 0; } } else if (Math.abs(d) > .55) { g.dir = turnTo(g.dir, a, .22); } }
}
function rout(w, g) { g.broken = 5.5; g.aggr = 0; g.phT = 0; const dx = g.cx - (g.thu ? g.thu.x : g.hx), dy = g.cy - (g.thu ? g.thu.y : g.hy), l = Math.hypot(dx, dy) || 1; moveOrder(w, g, g.cx + dx / l * 210, g.cy + dy / l * 210, {run: true}); for (const u of g.units) { u.assault = false; u.tgt = null; } w.emit('rout', g.cx, g.cy, 0, g.n, 0, 0, g.units[0]); w.stat.routs++; }

// 벽 세우기: 막기 자세로 서 있을 때 적이 몰려오면 어깨를 맞대고, 물러가면 흩어져 제자리로 간다. 앞에 모래주머니가 있으면 거기에 붙는다
function wall(w, g) {
  if (g.form === 'wall') { if (g.thd > 330 || g.thn < 3) g.calm += DT * 4; else g.calm = 0; if (g.calm > 4) unwall(g); return; }
  if (g.kind === 'convoy' || g.form === 'circle' || g.n < 6 || g.thd > 235 || g.thn < 7 || g.moving) return; const a = Math.atan2(g.thy, g.thx), c = Math.cos(a), s = Math.sin(a), c0 = Math.cos(g.dir), s0 = Math.sin(g.dir); g.keep = {form: g.form, dir: g.dir}; let nf = 0;
  for (const u of g.units) { u.kx0 = u.ox; u.ky0 = u.oy; const X = c0 * u.ox - s0 * u.oy, Y = s0 * u.ox + c0 * u.oy; u.kx = c * X + s * Y; u.ky = -s * X + c * Y; const t = TIER[u.role] ?? 0; if (u.live && (t <= 1 || t === 4 || t === 5)) nf++; }
  const half = Math.ceil(nf / 2) * 10.5 + 8, C = w.M.covers; let bf = 0, bn = 2; for (let f = -36; f <= 100; f += 8) { let n = 0; for (let k = 0; k < C.length; k++) { const q = C[k], dx = q.x - g.ax, dy = q.y - g.ay; if (Math.abs(-dx * s + dy * c) > half) continue; const e = dx * c + dy * s - f; if (e < -9 || e > 13 || (q.p && (!q.p.alive || q.nx * c + q.ny * s < .3))) continue; n++; } if (n > bn) { bn = n; bf = f; } } g.wf = bf; g.form = 'wall'; g.calm = 0; seat(g, a); g.covT = 0; for (const u of g.units) if (u.live) u.thinkT = Math.min(u.thinkT, .12); const u = g.units.find(u => u.live && u.st === S.FREE && !u.veh); w.say(u, 'defend', .7, '벽을 만들어! 붙어 서!');
}
export function unwall(g) { if (g.form !== 'wall') return; const k = g.keep || {form: 'line', dir: g.dir}; g.form = k.form; g.keep = null; for (const u of g.units) { u.ox = u.kx0 ?? u.ox; u.oy = u.ky0 ?? u.oy; } seat(g, k.dir); g.covT = 0; }
// ── 우리 부대 ── 공격 모드: 둘레의 적을 찾아 나선다. 방어 모드: 자리를 지킨다.
function ownOrder(w, g) {
  g.aggr = g.mode === 'attack' ? 1 : 0; if (g.mode !== 'attack') { wall(w, g); return; }
  g.huntT -= DT * 4; if (g.moving && g.explicit) { g.mkT += DT * 4; const dx = g.tx - g.cx, dy = g.ty - g.cy, d = Math.hypot(dx, dy) || 1, T = g.thu; if (T && g.mkT > .7 && g.thd < 135 && (T.x - g.cx) * dx + (T.y - g.cy) * dy > .35 * d * g.thd) { g.moving = false; g.bl = false; g.ax = g.cx; g.ay = g.cy; g.huntT = 1; } return; }   // 가는 길을 막은 적과는 싸운다. 뒤나 옆의 적은 두고 간다
  if (g.huntT > 0) return; g.huntT = .8;
  if (g.explicit) { const D = g.hold1 ? Math.hypot(g.hold1.x - g.cx, g.hold1.y - g.cy) : 0; if (D < 70) g.explicit = false; else if (g.thd > 210) { orderMarch(w, g, g.hold1.x, g.hold1.y); return; } }                                         // 적을 물리쳤으면 가던 길을 간다
  const R = 430; if (g.focus && g.focus.live) { if (Math.hypot(g.focus.x - g.cx, g.focus.y - g.cy) > 120) moveOrder2(w, g, g.focus.x, g.focus.y); } else if (g.thu && g.thd < R) { if (g.thd > 130) moveOrder2(w, g, g.thu.x, g.thu.y); else { g.ax = g.cx; g.ay = g.cy; g.moving = false; } } else if (!g.explicit) { g.moving = false; }
}
// 물이나 낭떠러지로 갈라져 걸어갈 수 없는 적인가(배와 배, 강 건너). 길을 아직 세지 못했으면 그렇지 않다고 본다
export function apart(w, g, x, y) { const F = w.fieldTo(x, y, false); if (F) g.cut = flowDir(w.M, w.M.cost, F, g.cx, g.cy, dv) < 0; return g.cut; }
function moveOrder2(w, g, x, y) { if (apart(w, g, x, y)) { if (g.moving && !g.bl) g.moving = false; return; } const f = g.focus, e = g.explicit; moveOrder(w, g, x, y, {run: true}); g.focus = f; g.explicit = e; }

// ── 적 물결·우군 부대 ── 명령: charge 돌격 · advance 전진 · flank 돌아서 · siege 멀리서 · hold 지킴 · escort 전차 따라 · retreat 물러남
function foeOrder(w, g) {
  const dt = DT * 4; if (g.sleep > 0) { if (w.t < g.sleep && g.thd > 210 && !g.lost) { g.aggr = 0; g.mode = 'defend'; return; } g.sleep = 0; } g.phT += dt; if (g.broken > 0) { g.aggr = 0; return; } const near = g.thd, Z = g.zone; g.mode = 'attack';
  if (g.bugle > 0 && g.order !== 'hold' && g.order !== 'retreat') { g.aggr = 2; g.ph = 2; g.phT = Math.min(g.phT, 3); g.hotT = 0; if (g.thu) goNear(w, g, g.thu.x, g.thu.y, true, 20); return; }
  switch (g.order) {
    case 'hold': { g.aggr = near < (g.counter || 90) && g.thn > 0 ? 1 : 0; g.mode = 'defend'; if (g.aggr && Math.hypot(g.cx - g.hx, g.cy - g.hy) > 150) g.aggr = 0; if (!g.moving && Math.hypot(g.ax - g.hx, g.ay - g.hy) > 30) moveOrder(w, g, g.hx, g.hy); break; }
    case 'retreat': { g.aggr = 0; if (!g.moving) moveOrder(w, g, g.hx, g.hy, {run: true}); break; }
    case 'escort': { const v = g.escort && g.escort.find(u => u.live && u.hp > 0); if (!v) { g.order = 'advance'; break; } g.aggr = near < 105 ? 1 : .4; const a = v.veh.ang; g.ax = v.x - Math.cos(a) * 62; g.ay = v.y - Math.sin(a) * 62; g.dir = a; g.moving = false; g.squeeze = true; g.wl = g.wr = 34; g.lockDir = true; if (near < 105) g.phT > 6 && (g.order = 'advance'); break; }
    case 'flank': { if (g.via) { if (Math.hypot(g.ax - g.via[0], g.ay - g.via[1]) < 48 || Math.hypot(g.cx - g.via[0], g.cy - g.via[1]) < 110 || near < 150) { g.via = null; g.moving = false; g.phT = 0; } else if (!g.moving) moveOrder(w, g, g.via[0], g.via[1], {run: true}); g.aggr = near < 120 ? 1 : 0; break; } g.order = g.then || 'charge'; break; }
    case 'siege': { g.aggr = near < 82 ? 1 : .4; const R = g.stand || 215; if (near > R + 40) { if (Z && near > 420) goNear(w, g, Z.x, Z.y, false, 60); else if (g.thu) goNear(w, g, g.thu.x, g.thu.y, false, R); } else if (g.moving && near < R) g.moving = false; if (g.phT > (g.wait || 55)) { g.order = 'advance'; g.phT = 0; } break; }
    case 'charge': rhythm(w, g, near, Z, dt); break;
    default: {   // advance: 걸어서 다가가 멈춰 쏘고, 참다가 달려든다
      if (near < 172) { if (g.aggr < 1) { g.phT = 0; g.aggr = 1; } g.moving = false; if (g.phT > g.patience && g.morale > 40) { g.order = 'charge'; rush(w, g); } }
      else { g.aggr = near < 320 ? 1 : 0; if (Z && near > 300 && Math.hypot(Z.x - g.cx, Z.y - g.cy) > Z.r * .7) goNear(w, g, Z.x, Z.y, false, 30); else if (g.thu) goNear(w, g, g.thu.x, g.thu.y, false, 120); }
    }
  }
}
// ── 물결의 박자 ── 다가가기(0) → 모이기(1) → 한꺼번에 달려들기(2) → 숨이 차면 물러나(3) 다시 모이기. 살아남은 사람이 적으면 옆 무리에 붙는다
function rhythm(w, g, near, Z, dt) {
  const T = g.thu, R = RHYTHM; let hot = 0, hb = 0, br = 0, n = 0, far = 0; for (const u of g.units) if (u.live && !u.veh) { n++; br += u.breath; if (u.melT > 0) { hot++; hb += u.breath; } far += Math.hypot(u.x - g.ax, u.y - g.ay) < 95 ? 0 : 1; } g.spent = n ? 1 - br / n : 0; const worn = hot > 5 ? 1 - hb / hot : 0;   // worn: 맞붙어 있는 사람들이 얼마나 지쳤나
  if (g.fanatic && !g.lone && g.ph < 2 && near < 300) rush(w, g);
  switch (g.ph) {
    case 0: g.aggr = near < 115 ? 1 : 0; if (T && near < R.gather + 85) { if (g.n >= 7) gather(w, g, T, R.gather); else rush(w, g); break; } if (Z && !g.went && (!T || near > 420)) { if (Math.hypot(Z.x - g.cx, Z.y - g.cy) > Z.r * .6) goNear(w, g, Z.x, Z.y, near < 620, 20); else if ((g.zT = (g.zT || 0) + dt) > 7) g.went = true; }   /* 거점에 닿았는데 아무도 없으면 잠깐 모였다가 우리를 찾아 나선다(서로 기다리기만 하는 때를 없앤다) */ else if (T) goNear(w, g, T.x, T.y, true, 20); break;
    case 1: g.aggr = near < 105 ? 1 : 0; if (near < 112 || g.phT > R.wait + (g.idle || 0) || (g.phT > R.least && far < n * .22)) rush(w, g); break;
    case 2: g.aggr = 2; if (worn > .48 && T && T.g && T.g.side === 0) tired(w, T.g); if (T) goNear(w, g, T.x, T.y, true, 20); else if (Z) goNear(w, g, Z.x, Z.y, true, 20); if (hot > n * .22) g.hotT = (g.hotT || 0) + dt; if (hot > 4 || g.hotT > .3) for (const u of g.units) if (u.live && !u.veh && u.bugleT <= 0) u.breath = Math.max(.08, u.breath - R.steam * dt); if (near > 420 && g.phT > 4) { g.ph = 0; g.phT = 0; break; } if ((g.hotT || 0) > 2.2 && g.phT > R.press && g.bugle <= 0 && n >= 4 && (g.spent > .5 || g.phT > R.press + 4)) ebb(w, g); break;
    case 3: g.aggr = 0; if (g.phT > 3.4 || !g.moving) { if (g.n < 9) { let b = null, bd = 460; for (const q of w.groups) if (q !== g && q.side === 1 && q.kind === 'wave' && q.order === 'charge' && q.ph < 2 && q.n > 0 && !q.broken) { const d = Math.hypot(q.cx - g.cx, q.cy - g.cy); if (d < bd) { bd = d; b = q; } } if (b) { for (const u of g.units.slice()) if (u.live && u.st !== S.WOUND) { b.units.push(u); u.g = b; g.units.splice(g.units.indexOf(u), 1); } b.max = Math.max(b.max, b.units.length); b.dirty = true; g.n = g.units.filter(u => u.live).length; break; } } if (T) gather(w, g, T, Math.max(R.gather - 60, Math.min(R.gather, near))); else g.ph = 0; } break;
  }
}
function gather(w, g, T, R) { g.ph = 1; g.phT = 0; g.form = 'mass'; const dx = g.cx - T.x, dy = g.cy - T.y, d = Math.hypot(dx, dy) || 1, k = Math.min(d, R) / d; let x = T.x + dx * k, y = T.y + dy * k; if (!walkable(w.M, clamp(x, 10, w.M.w - 10), clamp(y, 10, w.M.h - 10))) { x = g.cx; y = g.cy; } g.moving = false; g.ax = clamp(x, 20, w.M.w - 20); g.ay = clamp(y, 20, w.M.h - 20); seat(g, Math.atan2(-dy, -dx)); for (const u of g.units) if (u.live) { u.assault = false; u.thinkT = Math.min(u.thinkT, w.rng.next() * .25); } }
export function rush(w, g) { g.ph = 2; g.phT = 0; g.hotT = 0; g.round++; g.aggr = 2; g.moving = false; for (const u of g.units) if (u.live && !u.veh) { u.rushT = RHYTHM.rush + w.rng.next(); u.supp *= .4; u.breath = Math.max(u.breath, .85); u.thinkT = Math.min(u.thinkT, w.rng.next() * .22); } if (g.n > 9) { w.emit('shout', g.cx, g.cy, 0, Math.min(1, g.n / 20), 1, 0, null); w.emit('whistle2', g.cx, g.cy, 0, 0, 0, 0, null); w.surge = {t: w.t, n: g.n}; const q = g.thu && g.thu.g; if (q && q.side === 0 && !q.ally) { q.cueId = 'rush'; q.cueAt = w.t; w.out('cue', {id: 'rush', gid: q.id, n: g.n}); } } }
// ── 지키는 적의 박자 ── 모두가 함께 쏘는 때와 장전하느라 뜸한 때가 번갈아 온다. 쏟아질 때는 방어로 몸을 낮추고 뜸할 때 나아간다. 온 전장이 같은 박자를 쓴다
export const keeps = g => g.side === 1 && (g.order === 'hold' || g.order === 'siege') && g.n > 0 && !(g.broken > 0) && !(g.sleep > 0);
export function volleys(w) {
  const V = w.salvo; let n = 0, x = 0, y = 0; if (!w.over) for (const g of w.groups) if (keeps(g) && g.thd < SALVO.reach) { const k = g.n - g.armor; n += k; x += g.cx * k; y += g.cy * k; } if (n < SALVO.least) { V.live = V.on = false; V.t = 0; return; }
  V.t += DT * 4; if (!V.live) { V.live = true; V.on = false; V.t = SALVO.off * .5; } if (V.t < (V.on ? SALVO.on : SALVO.off)) return; V.on = !V.on; V.t = 0; const on = V.on; if (on) { V.round++; w.emit('whistle2', x / n, y / n, 0, 0, 0, 0, null); w.emit('shout', x / n, y / n, 0, .35, 1, 1, null); }
  for (const g of w.groups) if (keeps(g) && g.thd < SALVO.reach) for (const u of g.units) if (u.live && !u.veh) u.cd = on ? Math.min(u.cd, w.rng.next() * .7) : Math.max(u.cd, .8 + w.rng.next() * 1.8);
  for (const q of w.groups) if (q.side === 0 && !q.ally && q.kind !== 'convoy' && q.n && q.thd < SALVO.reach && q.thu && q.thu.g && keeps(q.thu.g)) { q.cueId = on ? 'rush' : 'spent'; q.cueAt = w.t; w.out('cue', {id: on ? 'rush' : 'spent', kind: on ? 'fire' : 'load', gid: q.id, n: Math.round(n)}); if ((q.cueT || -99) > w.t - 11 || q.mode !== (on ? 'attack' : 'defend')) continue; q.cueT = w.t; const u = q.units.find(u => u.live && u.leader >= 0 && u.st === S.FREE) || q.units.find(u => u.live && u.st === S.FREE); if (u) w.say(u, on ? 'defend' : 'charge', 1, on ? ['한꺼번에 쏜다! 몸을 낮춰!', '사격이 쏟아진다! 엎드려!'][V.round & 1] : ['적이 탄창을 간다! 지금이다!', '사격이 뜸하다! 나아가자!'][V.round & 1]); }
}
// 맞붙은 적이 숨이 차면 우리 소대에서 한 사람이 알린다: 지금이 되받아칠 때다
function tired(w, q) { if (q.ally || q.mode !== 'defend' || (q.cueT || -99) > w.t - 11) return; q.cueT = w.t; const u = q.units.find(u => u.live && u.leader >= 0 && u.st === S.FREE) || q.units.find(u => u.live && u.st === S.FREE); if (u) { u.sayT = 0; w.sayGap = 0; w.say(u, 'charge', 1, ['적이 숨이 찼다! 지금 밀자!', '저쪽이 지쳤다, 지금이다!', '숨이 찬 게 보인다! 밀어!'][w.rng.int ? w.rng.int(3) : Math.floor(w.rng.next() * 3)]); } q.cueId = 'spent'; q.cueAt = w.t; w.out('cue', {id: 'spent', gid: q.id}); }
function ebb(w, g) { g.ph = 3; g.phT = 0; const l = Math.hypot(g.thx, g.thy) || 1; for (const u of g.units) { u.assault = false; u.rushT = 0; } g.form = 'mass'; orderMarch(w, g, g.cx - g.thx / l * RHYTHM.ebb, g.cy - g.thy / l * RHYTHM.ebb, {face: Math.atan2(g.thy, g.thx)}); g.aggr = 0; }
function goNear(w, g, x, y, run, stop) { if (Math.hypot(x - g.cx, y - g.cy) < stop) { g.moving = false; return; } if (g.moving && Math.hypot(g.tx - x, g.ty - y) < 60 && g.runM === run) return; moveOrder(w, g, x, y, {run}); }
export {sv};
