// 부대: 대형의 자리, 행군(좁은 길에서 폭이 줄어듦), 명령, 사기. 우리 소대와 적 물결이 같은 틀을 쓴다.
import {S} from './unit.js';
import {DT} from './physics.js';
import {NS, walkable} from './map.js';
import {flowDir, nearFree} from './nav.js';
import {clamp, angDiff, turnTo} from './geo.js';

export const FORMS = ['line', 'wedge', 'column', 'loose', 'circle'];
export class Group {
  constructor(id, side, name, kind) {
    this.id = id; this.side = side; this.name = name; this.kind = kind; this.units = []; this.mode = 'defend'; this.form = 'line'; this.ax = 0; this.ay = 0; this.dir = 0; this.tx = 0; this.ty = 0; this.moving = false; this.arrive = 0; this.explicit = false;
    this.order = 'hold'; this.aggr = 0; this.phT = 0; this.age = 0; this.morale = 80; this.broken = 0; this.focus = null; this.hx = 0; this.hy = 0; this.cx = 0; this.cy = 0; this.n = 0; this.max = 0; this.hp = 0; this.maxHp = 1; this.thd = 1e9; this.thx = 0; this.thy = 0; this.thn = 0; this.thu = null; this.zone = null;
    this.wl = 200; this.wr = 200; this.spd = 60; this.lag = 0; this.dirty = true; this.ally = false; this.nation = ''; this.escort = null; this.via = null; this.bugle = 0; this.retreatT = 0; this.lost = 0; this.leash = 60; this.holdPos = false; this.patience = 7; this.lastN = 0; this.huntT = 0; this.gone = false; this.runM = false; this.vfield = false; this.fx = 0; this.fy = 0; this.saidT = 0; this.wave = -1; this.fanatic = false; this.rideT = 0; this.tk = false; this.squeeze = false; this.lockDir = false; this.counter = 0; this.then = ''; this.stand = 0; this.wait = 0; this.armor = 0; this.faceTo = null; this.covT = 0; this.hold1 = null; this.bot = null; this.breath = 1; this.fresh = false; this.sleep = 0;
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
  } else if (g.form === 'column') { const L = [...front, ...fire, ...back, ...rear]; L.forEach((u, i) => { u.oy = (i % 3 - 1) * 24; u.ox = -(i / 3 | 0) * 25 + 30; });
  } else { const R = Math.max(62, (front.length + fire.length) * 23 / 6.283), ring = [...front]; fire.forEach((u, i) => ring.splice(Math.round((i + .5) * ring.length / Math.max(1, fire.length)), 0, u)); ring.forEach((u, i) => { const a = i / ring.length * 6.283; u.ox = Math.cos(a) * R; u.oy = Math.sin(a) * R; u.oa = a; }); const I = [...back, ...rear]; I.forEach((u, i) => { const a = i / I.length * 6.283, q = R * (.28 + (i & 1) * .24); u.ox = Math.cos(a) * q; u.oy = Math.sin(a) * q; }); }
}
// 자리 → 월드 좌표. 폭이 좁으면 옆으로 접힌다.
export function slotXY(w, g, u, out) {
  let s = u.oy, f = u.ox; if (g.moving || g.squeeze) { const lim = s < 0 ? g.wl : g.wr; if (Math.abs(s) > lim) { f -= (Math.abs(s) - lim) * .9; s = Math.sign(s) * lim * (.55 + .45 * ((u.i * 13) % 7) / 7); } }
  const c = Math.cos(g.dir), n = Math.sin(g.dir); let x = g.ax + c * f - n * s, y = g.ay + n * f + c * s; x = clamp(x, 14, w.M.w - 14); y = clamp(y, 14, w.M.h - 14);
  if (!walkable(w.M, x, y)) { const o = nearFree(w.M, x, y, w.M.cost, 8); x = (o % w.M.nw + .5) * NS; y = ((o / w.M.nw | 0) + .5) * NS; } out[0] = x; out[1] = y;
}
export function moveOrder(w, g, x, y, {run = false, dir = null} = {}) {
  const o = nearFree(w.M, clamp(x, 10, w.M.w - 10), clamp(y, 10, w.M.h - 10)), fx = (o % w.M.nw + .5) * NS, fy = ((o / w.M.nw | 0) + .5) * NS; if (walkable(w.M, x, y)) { g.tx = x; g.ty = y; } else { g.tx = fx; g.ty = fy; }
  const off = Math.hypot(g.cx - g.ax, g.cy - g.ay); if (off > (g.moving ? 150 : 46) || g.form === 'custom') { g.ax = g.cx; g.ay = g.cy; }
  g.moving = true; g.arrive = 0; g.runM = run; g.faceTo = dir; g.focus = null;
}

const dv = [0, 0], sv = [0, 0];
// 행군: 기준점이 길을 따라 나아가고 병사는 기준점에 딸린 자리를 좇는다. 뒤처지면 기다린다.
export function march(w, g) {
  if (!g.moving) return; const M = w.M, dx = g.tx - g.ax, dy = g.ty - g.ay, d = Math.hypot(dx, dy); g.age += DT;
  if (d < 14) { g.moving = false; g.ax = g.tx; g.ay = g.ty; g.dirty = true; if (g.faceTo !== null && g.faceTo !== undefined) g.dir = g.faceTo; return; }
  const F = w.fieldTo(g.tx, g.ty, false); let rem = F ? flowDir(M, M.cost, F, g.ax, g.ay, dv) : -1; if (rem < 0) { dv[0] = dx / d; dv[1] = dy / d; }
  const a = Math.atan2(dv[1], dv[0]); g.dir = turnTo(g.dir, a, 3.2 * DT * (Math.abs(angDiff(a, g.dir)) > 2 ? 3 : 1));
  const sp = g.spd * (g.runM ? 1.55 : 1) * (g.lag > 110 ? .12 : g.lag > 62 ? .5 : 1); let nx = g.ax + dv[0] * sp * DT, ny = g.ay + dv[1] * sp * DT; if (Math.hypot(nx - g.tx, ny - g.ty) > d && d < 20) { nx = g.tx; ny = g.ty; } g.ax = nx; g.ay = ny;
  if ((w.tick + g.id) % 5 === 0) { const c = Math.cos(g.dir), s = Math.sin(g.dir); for (let sd = -1; sd <= 1; sd += 2) { let q = 0; for (; q < 190; q += 14) if (!walkable(M, g.ax - s * sd * (q + 14), g.ay + c * sd * (q + 14))) break; if (sd < 0) g.wl += (Math.max(12, q) - g.wl) * .5; else g.wr += (Math.max(12, q) - g.wr) * .5; } }
}

// ── 부대 상태 갱신(4틱마다) ──
export function updateGroup(w, g) {
  let x = 0, y = 0, n = 0, hp = 0, mh = 0, lag = 0, ln = 0, sp = 1e9, armor = 0, br = 0; const U = g.units;
  for (let k = U.length - 1; k >= 0; k--) { const u = U[k]; if (!u.live) { if (u.st === S.GONE) U.splice(k, 1); continue; } if (u.st === S.WOUND) continue; x += u.x; y += u.y; n++; hp += u.hp; mh += u.maxHp; br += u.veh ? 1 : u.breath; const v = u.veh ? u.veh.def.spd : u.def.walk * u.spdMul; if (v < sp && !(u.veh && u.veh.def.still)) sp = v; if (u.veh) armor++; else if (g.moving) { const dx = u.gx - u.x, dy = u.gy - u.y; lag += Math.sqrt(dx * dx + dy * dy); ln++; } }
  g.lost = Math.max(0, g.lastN - n); g.lastN = n; g.n = n; g.hp = hp; g.maxHp = mh || 1; g.armor = armor; g.lag = ln ? lag / ln : 0; if (!n) { if (!U.length && !(g.due > 0)) g.gone = true; return; } // 지침: 적을 앞에 두고 공격 모드로 20초 넘게 몰아붙이면 소대가 지친다(때리는 힘은 줄고 더 다친다). 방어 모드로 서면 몇 초 만에 풀린다
  if (g.side === 0 && !g.ally && g.kind !== 'convoy') { const q = DT * 4; g.fat = g.mode !== 'attack' ? Math.max(0, (g.fat || 0) - q * 3.5) : g.thd < 240 ? Math.min(50, (g.fat || 0) + q) : Math.max(0, (g.fat || 0) - q * .5); g.tired = clamp((g.fat - 20) / 25, 0, 1) * w.tireK; }
  g.breath = br / n * (1 - .62 * (g.tired || 0)); if (g.side === 0 && !g.ally && g.breath < .42 && g.mode === 'attack' && w.t > (g.pantT || 0)) { g.pantT = w.t + 24; const u = U.find(u => u.live && !u.veh && u.st === S.FREE); w.say(u, 'defend', 1, '숨 좀 고릅시다!'); w.out('tired', {squad: g.name, breath: g.breath}); } g.cx = x / n; g.cy = y / n; g.spd = sp < 1e8 ? sp * 1.12 : 50;
  // 가장 가까운 상대와 위협 방향
  const L = w.live[1 - g.side], m = w.liveN[1 - g.side]; let bd = 1e18, bu = null, tx = 0, ty = 0, tn = 0; for (let k = 0; k < m; k++) { const t = L[k]; if (t.civ) continue; const dx = t.x - g.cx, dy = t.y - g.cy, d2 = dx * dx + dy * dy; if (d2 < bd) { bd = d2; bu = t; } if (d2 < 230400) { const q = 1 / (40 + Math.sqrt(d2)); tx += dx * q; ty += dy * q; tn++; } }
  g.thd = Math.sqrt(bd); g.thu = bu; g.thn = tn; if (tn) { const l = Math.hypot(tx, ty) || 1; g.thx = tx / l; g.thy = ty / l; }
  // 사기: 잃으면 떨어지고, 지휘관·나팔·시간이 올린다
  if (g.lost) g.morale -= g.lost * (g.side ? 26 : 15) / Math.sqrt(Math.max(4, g.max)); g.morale = clamp(g.morale + (g.mode === 'defend' ? .26 : .1) + (g.bugle > 0 ? .8 : 0), 0, 100); if (g.bugle > 0) g.bugle -= DT * 4;
  if (g.broken > 0) { g.broken -= DT * 4; if (g.broken <= 0) { g.morale = Math.max(g.morale, 46); g.moving = false; } } else if (g.side === 1 && !g.fanatic && !armor && g.morale < 13 && g.n >= 2 && g.n < g.max * .62 && !w.stage.noRout) rout(w, g);
  if (g.dirty) layout(g); if (g.side === 1 || g.ally) foeOrder(w, g); else ownOrder(w, g);
  // 앞쪽: 위협이 있으면 그쪽을 천천히 바라본다
  if (!g.moving && tn && g.form !== 'circle' && !g.lockDir) { const a = Math.atan2(g.thy, g.thx), d = angDiff(a, g.dir); if (Math.abs(d) > .55) { g.dir = turnTo(g.dir, a, .22); } }
}
function rout(w, g) { g.broken = 5.5; g.aggr = 0; g.phT = 0; const dx = g.cx - (g.thu ? g.thu.x : g.hx), dy = g.cy - (g.thu ? g.thu.y : g.hy), l = Math.hypot(dx, dy) || 1; moveOrder(w, g, g.cx + dx / l * 210, g.cy + dy / l * 210, {run: true}); for (const u of g.units) { u.assault = false; u.tgt = null; } w.emit('rout', g.cx, g.cy, 0, g.n, 0, 0, g.units[0]); w.stat.routs++; }

// ── 우리 부대 ── 공격 모드: 둘레의 적을 찾아 나선다. 방어 모드: 자리를 지킨다.
function ownOrder(w, g) {
  g.aggr = g.mode === 'attack' ? 1 : 0; if (g.mode !== 'attack') return;
  g.huntT -= DT * 4; if (g.moving && g.explicit) { if (g.thd < 170 && g.arrive === 0) { g.arrive = 1; } else if (Math.hypot(g.tx - g.cx, g.ty - g.cy) < 60) g.explicit = false; if (g.arrive === 1 && g.thd < 150) { g.moving = false; g.explicit = true; g.huntT = 1; } return; }
  if (g.huntT > 0) return; g.huntT = .8;
  if (g.explicit && g.thd > 300) { g.moving = true; return; }                                         // 적을 물리쳤으면 가던 길을 간다
  const R = 430; if (g.focus && g.focus.live) { if (Math.hypot(g.focus.x - g.cx, g.focus.y - g.cy) > 120) moveOrder2(w, g, g.focus.x, g.focus.y); } else if (g.thu && g.thd < R) { if (g.thd > 130) moveOrder2(w, g, g.thu.x, g.thu.y); else { g.ax = g.cx; g.ay = g.cy; g.moving = false; } } else if (!g.explicit) { g.moving = false; }
}
function moveOrder2(w, g, x, y) { const f = g.focus, e = g.explicit; moveOrder(w, g, x, y, {run: true}); g.focus = f; g.explicit = e; }

// ── 적 물결·우군 부대 ── 명령: charge 돌격 · advance 전진 · flank 돌아서 · siege 멀리서 · hold 지킴 · escort 전차 따라 · retreat 물러남
function foeOrder(w, g) {
  const dt = DT * 4; if (g.sleep > 0) { if (w.t < g.sleep && g.thd > 210 && !g.lost) { g.aggr = 0; g.mode = 'defend'; return; } g.sleep = 0; } g.phT += dt; if (g.broken > 0) { g.aggr = 0; return; } const near = g.thd, Z = g.zone; g.mode = 'attack';
  if (g.bugle > 0 && g.order !== 'hold' && g.order !== 'retreat') { g.aggr = 2; if (g.thu) goNear(w, g, g.thu.x, g.thu.y, true, 20); return; }
  switch (g.order) {
    case 'hold': { g.aggr = near < (g.counter || 90) && g.thn > 0 ? 1 : 0; g.mode = 'defend'; if (g.aggr && Math.hypot(g.cx - g.hx, g.cy - g.hy) > 150) g.aggr = 0; if (!g.moving && Math.hypot(g.ax - g.hx, g.ay - g.hy) > 30) moveOrder(w, g, g.hx, g.hy); break; }
    case 'retreat': { g.aggr = 0; if (!g.moving) moveOrder(w, g, g.hx, g.hy, {run: true}); break; }
    case 'escort': { const v = g.escort && g.escort.find(u => u.live && u.hp > 0); if (!v) { g.order = 'advance'; break; } g.aggr = near < 105 ? 1 : .4; const a = v.veh.ang; g.ax = v.x - Math.cos(a) * 62; g.ay = v.y - Math.sin(a) * 62; g.dir = a; g.moving = false; g.squeeze = true; g.wl = g.wr = 34; g.lockDir = true; if (near < 105) g.phT > 6 && (g.order = 'advance'); break; }
    case 'flank': { if (g.via) { if (Math.hypot(g.ax - g.via[0], g.ay - g.via[1]) < 48 || Math.hypot(g.cx - g.via[0], g.cy - g.via[1]) < 110 || near < 150) { g.via = null; g.moving = false; g.phT = 0; } else if (!g.moving) moveOrder(w, g, g.via[0], g.via[1], {run: true}); g.aggr = near < 120 ? 1 : 0; break; } g.order = g.then || 'charge'; break; }
    case 'siege': { g.aggr = near < 82 ? 1 : .4; const R = g.stand || 215; if (near > R + 40) { if (Z && near > 420) goNear(w, g, Z.x, Z.y, false, 60); else if (g.thu) goNear(w, g, g.thu.x, g.thu.y, false, R); } else if (g.moving && near < R) g.moving = false; if (g.phT > (g.wait || 55)) { g.order = 'advance'; g.phT = 0; } break; }
    case 'charge': { g.aggr = 2; g.tk = near < (g.tk ? 400 : 300) && !!g.thu; if (g.tk) goNear(w, g, g.thu.x, g.thu.y, true, 20); else if (Z && Math.hypot(Z.x - g.cx, Z.y - g.cy) > Z.r * .6) goNear(w, g, Z.x, Z.y, near < 520, 20); else if (g.thu) goNear(w, g, g.thu.x, g.thu.y, true, 20); break; }
    default: {   // advance: 걸어서 다가가 멈춰 쏘고, 참다가 달려든다
      if (near < 172) { if (g.aggr < 1) { g.phT = 0; g.aggr = 1; } g.moving = false; if (g.phT > g.patience && g.morale > 40) g.aggr = 2; if (g.aggr === 2 && g.thu) goNear(w, g, g.thu.x, g.thu.y, true, 20); }
      else { g.aggr = near < 320 ? 1 : 0; if (Z && near > 300 && Math.hypot(Z.x - g.cx, Z.y - g.cy) > Z.r * .7) goNear(w, g, Z.x, Z.y, false, 30); else if (g.thu) goNear(w, g, g.thu.x, g.thu.y, false, 120); }
    }
  }
}
function goNear(w, g, x, y, run, stop) { if (Math.hypot(x - g.cx, y - g.cy) < stop) { g.moving = false; return; } if (g.moving && Math.hypot(g.tx - x, g.ty - y) < 46 && g.runM === run) return; moveOrder(w, g, x, y, {run}); }
export {sv};
