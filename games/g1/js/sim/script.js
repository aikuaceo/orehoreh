// 스테이지 진행: 물결, 보스, 우군, 호송, 목표, 승패, 별. 자료 모양은 spec/g1_stage_guide.md 에 적혀 있다.
import {S} from './unit.js';
import {DT} from './physics.js';
import {T, walkable} from './map.js';
import {cellOf} from './nav.js';
import {TYPES, nationArt, NATION_NAME} from '../data/units.js';
import {moveOrder} from './group.js';
import {clamp} from './geo.js';
import {sail} from './movers.js';

const count = o => Object.values(o || {}).reduce((a, b) => a + b, 0), MOST = 120;   // 한꺼번에 살아 있는 적의 한도: 넘칠 것 같으면 앞의 적이 줄 때까지 다음 물결이 15초까지(132명을 넘길 때는 45초, 150명을 넘길 때는 90명 아래로 줄 때까지) 기다린다
export function initScript(w) {
  const st = w.stage; w.zones = {}; for (const [k, v] of Object.entries(st.zones || {})) w.zones[k] = {name: k, x: v[0] * T, y: v[1] * T, r: (v[2] || 3) * T, ours: 0, foes: 0, near: 0, lost: 0, held: 0, own: 0};
  w.waveList = (st.waves || []).map((q, i) => ({...q, i, done: false, n: count(q.units)})); w.waveNo = 0; w.boss = null; w.bossDone = false; w.allyList = (st.allies || []).map(a => ({...a, done: false})); w.convoy = null; w.saved = {n: 0, of: 0, label: ''};
  w.total = w.waveList.reduce((a, b) => a + b.n, 0) + (st.boss ? st.boss.n + count(st.boss.escort) : 0); w.killsBy = {}; w.radioList = (st.radio || []).map(r => ({...r, done: false})); w.midList = w.useStory ? (st.story?.mid || []).map(r => ({...r, done: false})) : [];
  w.obj = (st.objectives && st.objectives.length ? st.objectives : [{id: 'main', type: 'survive', time: st.time, text: '끝까지 버팁니다'}]).map(o => ({...o, id: o.id || o.type, done: false, fail: false, prog: 0, progress: null, t: 0, danger: 0}));
  w.convoyList = [].concat(st.convoy || []).map(c => ({...c, done: false})); const drops = (st.movers || []).reduce((a, m) => a + count(m.drop) * (m.trips || 1), 0); w.passed = 0; w.bossGone = false; w.extra = false;
  if (w.convoyList.length || drops) { const L = w.convoyList, of = L.reduce((a, c) => a + c.units.reduce((s, u) => s + (u.n || 1), 0), 0) + drops, need = L.reduce((a, c) => c.need !== undefined ? (a || 0) + c.need : a, undefined); w.saved = {n: 0, of: need !== undefined || drops ? of : 0, label: (L.find(c => c.label) || {}).label || '호송'}; w.convoyNeed = need; w.convoyPend = of; }
}
const zoneOf = (w, z) => typeof z === 'string' ? w.zones[z] : Array.isArray(z) ? {x: z[0] * T, y: z[1] * T, r: (z[2] || 4) * T} : null;
const liveWave = (w, i) => { let n = 0; for (const g of w.groups) if (g.wave === i) n += g.n + (g.due || 0); return n; }, aboard = w => { let n = 0; for (const g of w.groups) if (g.side === 1) n += g.due || 0; return n; };

// 언제: {t} {wave:n(그 물결이 나온 뒤)} {clear:n(남은 적이 n 이하)} {down:i(물결 i 가 무너지면)} {zone:이름(우리가 들어가면)} {obj:id(이루면)} {boss:'in'|'down'}
export function whenOk(w, c) {
  if (!c) return true; if (c.t !== undefined && w.t < c.t) return false; if (c.wave !== undefined && w.waveNo < c.wave) return false; if (c.clear !== undefined && w.liveN[1] + aboard(w) > c.clear) return false; if (c.down !== undefined && !(w.waveList[c.down]?.done && liveWave(w, c.down) <= (c.left ?? w.waveList[c.down].n * .25))) return false;
  if (c.zone !== undefined && !(w.zones[c.zone]?.ours >= (c.n || 3))) return false; if (c.obj !== undefined && !w.obj.find(o => o.id === c.obj)?.done) return false; if (c.boss === 'in' && !w.boss) return false; if (c.boss === 'down' && !w.bossDone) return false; if (c.saved !== undefined && w.saved.n < c.saved) return false; return true;
}

// 조건이 맞은 뒤 delay 초를 더 기다린다. early 만큼은 당겨질 수 있다(싸움터가 비었을 때)
const waited = (w, q, early = 0) => { if (!q.delay) return true; q.dl ??= w.t + q.delay; return w.t >= q.dl - early; };
// 말이나 띠가 딸린 물결은 싸움의 고비다: 자리가 없어 8초를 미뤄졌으면 들어올 수 있는 만큼(열여섯 이상)으로 줄여서라도 온다
function squeeze(w, q, live) {
  const wait = w.t - (q.ws ??= w.t); if (!(q.banner || q.say) || q.pre || wait < 8) return false; const all = q.n * w.diff.n, room = Math.max(MOST - live, wait > 12 ? Math.min(20, MOST + 32 - live) : 0) /* 그래도 자리가 나지 않으면 스무 명까지만 더 부른다 */; if (room < 16) return false; if (room >= all) return true;
  const f = room / all, units = {}; for (const [k, v] of Object.entries(q.units)) units[k] = TYPES[k]?.veh ? v : Math.max(1, Math.round(v * f)); const n = count(units); w.total -= q.n - n; q.units = units; q.n = n; return true;
}
export function stepScript(w) {
  const st = w.stage;
  // 물결
  // 물결 당기기: 싸움터가 비어 가면 다음 물결이 조금 일찍 온다(stage.pull:false 나 물결의 pull:false 로 끈다). 앞 물결이 다 쓰러지고 우리만 남는 때를 없앤다.
  if (w.tick % 10 === 0) { let a = 0, b = 0, c = 0; for (const g of w.groups) if (g.side === 1 && g.n && !g.sleep && g.order !== 'hold') { const left = g.thd > 700 && g.age > 14; if (left) c += g.n; a += left ? g.n * .1 : g.n; b += g.n * (g.thd < 430 || g.age < 9 ? 1 : .2); } w.load = a; w.busy = b; w.leftN = c; } let busy = w.busy || 0;   /* busy: 싸움터 가까이 있거나 막 나온 적. load: 살아서 오고 있는 적 모두 */ const pull = st.pull === false ? 0 : (st.pullMax ?? 12), few = st.pullN ?? 18, full = (st.busyMax ?? 64) * (w.room ?? 1);   /* few 아래로 줄면 다음 물결이 일찍 오고, full 을 넘으면 앞 물결이 줄 때까지 기다린다 */
  let add = 0; for (const q of w.waveList) { const live = w.liveN[1] + add - (w.liveN[1] + add + q.n < 160 ? (w.leftN || 0) * .75 : 0);   /* 뒤처진 무리는 거의 세지 않는다 */ if (q.done || (q.at !== undefined && w.t < q.at && !(pull && busy < few && q.pull !== false && !q.hold && !q.pre && w.t > 10 && w.t > q.at - pull && w.t > (w.waveT || 0) + 7)) || !whenOk(w, q.when) || !waited(w, q, pull && busy < few && q.pull !== false && !q.hold && w.t > (w.waveT || 0) + 7 ? pull : 0)) continue; if (!q.hold && (live > w.maxFoe || (!q.pre && !q.boat && live > 45 && live + q.n * w.diff.n > MOST && w.t - (q.wq ??= w.t) < (live + q.n * w.diff.n > MOST + 30 ? (live > 90 ? 1e9 : 45) : live + q.n * w.diff.n > MOST + 12 ? 45 : 15)) || ((w.load || 0) > full && !q.pre && (!q.when || (w.room < .95 && w.t - (q.wt ??= w.t) < 11)))) && !squeeze(w, q, live)) continue; q.done = true; if (!q.hold) add += q.n * w.diff.n; spawnWave(w, q); if (!q.hold) { busy += q.n; w.busy = busy; w.load = (w.load || 0) + q.n; } }
  // 끝없는 방어: 어디에 걸려 오지 못하는 적 때문에 물결이 멎지 않게 한다. 16초 동안 싸움이 없으면 멀리 있는 적은 물러나고 다음 물결이 온다
  let dull = false; if (st.endless) { if (w.stat.kills !== w.eK) { w.eK = w.stat.kills; w.eT = w.t; } dull = w.t - (w.eT || 0) > 16 && w.t > (w.waveT || 0) + 18; if (dull) { w.eT = w.t; const G = w.groups.filter(g => g.side === 0 && g.n); for (const u of w.live[1].slice(0, w.liveN[1])) if (!G.some(g => Math.hypot(u.x - g.cx, u.y - g.cy) < 430)) w.remove(u); } }
  if (st.endless && st.nextWave && (w.liveN[1] < 7 + w.waveNo || dull) && w.t > (w.nextT || 0)) { w.nextT = w.t + 4; let k = 0; for (const q of [st.nextWave(w.waveNo + 1)].flat()) if (q) for (const m of [q, ...(q.more || [])]) { const i = w.waveList.length, n = count(m.units); w.waveList.push({...m, i, done: true, n, fill: k++ > 0}); w.total += n; spawnWave(w, w.waveList[i]); } }   // 한 물결이 두 무리로 와도 물결 수는 하나만 센다
  if (w.phase === 'fight') { refill(w, st, busy); if (w.tick % 15 === 0) roam(w, st); }
  if (st.boss && !w.boss && (st.boss.at === undefined || w.t >= st.boss.at) && whenOk(w, st.boss.when) && waited(w, w.bossQ ||= {delay: st.boss.delay})) spawnBoss(w, st.boss); if (w.passers && w.tick % 5 === 0) for (let i = w.passers.length - 1; i >= 0; i--) { const u = w.passers[i]; if (!u.live) w.passers.splice(i, 1); else if (u.atGoal || (u.pathI >= u.path.length - 1 && (u.x < -30 || u.y < -30 || u.x > w.M.w + 30 || u.y > w.M.h + 30))) { w.passers.splice(i, 1); w.passed++; w.bossGone ||= !!(w.boss && w.boss.units.includes(u)); w.remove(u); } }
  for (const a of w.allyList) if (!a.done && (a.at === undefined || w.t >= a.at) && whenOk(w, a.when) && waited(w, a)) { a.done = true; spawnAlly(w, a); }
  for (const c of w.convoyList) if (!c.done && (c.at === undefined || w.t >= c.at) && whenOk(w, c.when) && waited(w, c)) { c.done = true; startConvoy(w, c); }
  for (const r of w.radioList) if (!r.done && (r.at === undefined || w.t >= r.at) && whenOk(w, r.when) && waited(w, r)) { r.done = true; if (r.banner) w.out('banner', {title: r.banner, sub: r.text || '', kind: r.kind || 'info'}); else w.out('radio', {who: r.who || '중대 본부', text: r.text}); }
  for (const r of w.midList) if (!r.done && whenOk(w, r.when)) { r.done = true; w.out('dialog', {where: 'mid', lines: r.lines}); }
  if (w.convoy) stepConvoy(w); if (w.boss && !w.bossDone && w.boss.units.every(u => !u.live)) { w.bossDone = true; const k = w.boss.units.filter(u => u.hp <= 0).length; w.out('banner', w.bossGone ? {title: w.boss.name + ' 지나감', sub: k ? `${k}대를 멈춰 세웠습니다` : '남은 적을 막으세요', kind: 'info'} : {title: w.boss.name + ' 격파', sub: '', kind: 'good'}); }
  // 구역 세기
  if (w.tick % 6 === 0) for (const k in w.zones) { const z = w.zones[k], r2 = z.r * z.r, rn = r2 * 2; z.ours = z.foes = z.near = z.own = 0; for (let s = 0; s < 2; s++) for (let i = 0; i < w.liveN[s]; i++) { const u = w.live[s][i]; if (u.civ || u.st === S.WOUND) continue; const dx = u.x - z.x, dy = u.y - z.y, d2 = dx * dx + dy * dy; if (!s && d2 < rn) z.near += u.veh ? 4 : 1; if (d2 < r2) { if (s) z.foes += u.veh ? 4 : 1; else { z.ours += u.veh ? 4 : 1; if (!u.ally && !u.convoy) z.own += u.veh ? 3 : 1; } } } }
  objectives(w);
}

// 남은 시간 채우기: 정해 둔 물결이 다 나왔는데 버틸 시간이 남아 있으면 앞서 나온 돌격 물결을 작게 되풀이한다(stage.refill:false 로 끈다).
function refill(w, st, busy) {
  if (st.refill === false || st.endless || w.t < (w.refT || 20) || busy >= 13 || (st.refill === undefined && !/^(hold|night)$/.test(st.mode))) return; let end = 0; for (const o of w.obj) if (!o.optional && !o.done && (o.type === 'hold' || o.type === 'survive' || o.type === 'own')) end = Math.max(end, o.after ? o.end || 0 : o.time || st.time || 0); if (end - w.t < 13) return;
  let next = 1e9; for (const q of w.waveList) if (!q.done && !q.hold && q.at !== undefined && !q.when) next = Math.min(next, q.at); if (next < w.t + 15) return; const L = w.waveList.filter(q => q.done && !q.hold && !q.boat && !q.fill && (q.order === 'charge' || q.order === 'advance' || q.order === 'flank' || !q.order)); if (!L.length) return;
  const a = L[(w.refN = (w.refN || 0) + 1) % L.length], units = {}; let n = 0; for (const [k, v] of Object.entries(a.units)) if (!TYPES[k]?.veh && !/mortar|officer|bugler/.test(k)) { units[k] = Math.max(1, Math.round(v * (st.refillK ?? .62))); n += units[k]; } if (!n) return; const i = w.waveList.length, q = {...a, i, units, n, done: true, fill: true, pre: false, at: undefined, say: null, banner: null, bugle: false, order: a.order === 'flank' ? 'flank' : 'charge'}; w.waveList.push(q); w.total += n; w.refT = w.t + 9; spawnWave(w, q);
}
// 빈 길 채우기: 나아가는 전투에서 적 없이 걷는 때가 5초쯤 이어지면, 화면 밖 앞길에서 작은 무리가 덤벼든다(stage.roam:false 로 끈다, roamMax 번까지). 걷기만 하는 때를 없앤다.
const ROAM = /^(capture|breakout|cross|street|escort|rescue|boss)$/;
function roam(w, st) {
  if (st.roam === false || st.endless || !ROAM.test(st.mode) || w.t < 22 || (w.roamN || 0) >= (st.roamMax ?? 5) || st.time - w.t < 20) return;
  let x = 0, y = 0, n = 0; for (const q of w.squads) if (q.g.n) { x += q.g.cx * q.g.n; y += q.g.cy * q.g.n; n += q.g.n; } if (n < 14) return; x /= n; y /= n;
  let near = 0; for (let i = 0; i < w.liveN[1]; i++) { const u = w.live[1][i]; if (Math.abs(u.x - x) < 500 && Math.abs(u.y - y) < 320) near += u.veh ? 6 : 1; }
  w.calm = near < 8 && (w.load || 0) < 12 ? (w.calm || 0) + .5 : 0; if (w.calm < 4.5 || w.t < (w.waveT || 0) + 8) return;
  const P = w.waveList.filter(q => q.done && !q.hold && !q.boat && q.n > 9).at(-1) || w.waveList.find(q => !q.hold && !q.boat && q.n > 9); if (!P) return; const units = {}, want = st.roamSize ?? 17; let m = 0; for (const [k, v] of Object.entries(P.units)) if (!TYPES[k]?.veh && !/mortar|officer|bugler|mg/.test(k)) m += v; if (!m) return; for (const [k, v] of Object.entries(P.units)) if (!TYPES[k]?.veh && !/mortar|officer|bugler|mg/.test(k)) units[k] = Math.max(1, Math.round(v / m * want));
  const o = w.obj.find(o => !o.done && !o.fail && !o.optional && o.zone && !(o.after && !o.on && !whenOk(w, o.after))), Z = o && w.zones[o.zone], F = w.sideField[0], far = Z && Math.hypot(Z.x - x, Z.y - y) > 200, q0 = w.waveList[w.rng.int(w.waveList.length)], a0 = far ? Math.atan2(Z.y - y, Z.x - x) : Math.atan2(q0.from[1] * T - y, q0.from[0] * T - x), sg = w.rng.sign();
  for (const d of [.25, -.5, .9, -1.2, 1.7, -2.2, 3]) {
    const a = a0 + d * sg, c = Math.cos(a), s = Math.sin(a), R = Math.min(600 / (Math.abs(c) + .001), 345 / (Math.abs(s) + .001)), px = clamp(x + c * R, 20, w.M.w - 20), py = clamp(y + s * R, 20, w.M.h - 20);
    if (Math.abs(px - x) < 560 && Math.abs(py - y) < 315 || !walkable(w.M, px, py)) continue; const D = F.d[cellOf(w.M, px, py)], L = Math.hypot(px - x, py - y); if (D >= 65000 || D > L / 16 * 26) continue; if (w.groups.some(g => g.side === 0 && g.n && Math.hypot(g.cx - px, g.cy - py) < 330)) continue;
    const i = w.waveList.length, k = count(units), q = {i, units, n: k, done: true, fill: true, from: [px / T, py / T], to: [x / T, y / T, 5], order: 'charge', mods: P.mods, say: w.roamN ? null : '앞길에 숨어 있던 적입니다!'}; w.waveList.push(q); w.total += k; w.roamN = (w.roamN || 0) + 1; w.calm = 0; spawnWave(w, q); return;
  }
}
export function spawnWave(w, q) {
  if (!q.pre) w.waveT = w.t; if (!q.fill) w.waveNo++; const side = 1, fx = q.from[0] * T, fy = q.from[1] * T, Z = zoneOf(w, q.to), g = w.addGroup(side, q.name || '물결 ' + w.waveNo, 'wave'); g.wave = q.i; g.zone = Z; g.order = q.hold ? 'hold' : q.order || 'advance'; g.then = q.then; g.patience = q.patience ?? w.rng.range(5, 8); g.wait = q.wait; g.stand = q.stand; g.fanatic = !!q.fanatic; g.counter = q.counter; g.sleep = q.pre ? q.at || 0 : 0;
  g.form = q.form || (g.order === 'charge' ? 'loose' : g.order === 'flank' ? 'column' : 'line'); const tx = Z ? Z.x : w.M.w / 2, ty = Z ? Z.y : w.M.h / 2; g.dir = q.face !== undefined ? q.face * Math.PI / 180 : Math.atan2(ty - fy, tx - fx); if (q.via) g.via = [q.via[0] * T, q.via[1] * T]; else if (g.order === 'flank') { const dx = tx - fx, dy = ty - fy, l = Math.hypot(dx, dy) || 1, sd = q.sideways === 'left' ? -1 : q.sideways === 'right' ? 1 : w.rng.sign(); g.via = [clamp(fx + dx * .6 - dy / l * 330 * sd, 40, w.M.w - 40), clamp(fy + dy * .6 + dx / l * 330 * sd, 40, w.M.h - 40)]; }
  if (q.boat) { const list = []; for (const [type, n] of Object.entries(q.units)) for (let k = 0; k < Math.round(n * w.diff.n); k++) list.push({type, o: {level: q.level || w.lvFoe, mods: q.mods}}); list.sort((a, b) => (list.indexOf(a) * 7 % 5) - (list.indexOf(b) * 7 % 5)); g.cx = g.ax = fx; g.cy = g.ay = fy; sail(w, g, side, list, {...q.boat, path: q.boat.path || [q.from, q.to]}, undefined); g.lastN = 0; callWave(w, q, g, fx, fy); return; }
  let vehs = []; const walkHold = q.order === 'hold' && !q.hold && Z; for (const [type, n] of Object.entries(q.units)) for (let k = 0; k < Math.round(n * (TYPES[type]?.veh ? 1 : w.diff.n)); k++) { const u = w.spawn(type, side, fx, fy, {level: q.level || w.lvFoe, ang: g.dir, mods: q.mods}); if (!u) continue; w.join(g, u); if (u.veh) vehs.push(u); }
  g.cx = g.ax = g.hx = fx; g.cy = g.ay = g.hy = fy; if (walkHold) { g.hx = Z.x; g.hy = Z.y; } w.arrange(g, fx, fy, g.dir, !q.hold && !q.pre); vehs.forEach((u, i) => { u.homeX = u.x; u.homeY = u.y; });
  g.n = g.units.length; if (vehs.length && g.units.length > vehs.length && !q.hold && q.escort !== false) { const e = w.addGroup(side, g.name + ' 보병', 'wave'); e.wave = q.i; e.sleep = g.sleep; e.order = 'escort'; e.escort = vehs; e.zone = Z; e.form = 'column'; e.dir = g.dir; e.then = 'advance'; e.patience = 5; for (const u of g.units.slice()) if (!u.veh) w.join(e, u); e.cx = e.ax = fx; e.cy = e.ay = fy; e.n = e.units.length; g.n = g.units.length; w.relayout(e); }
  if (q.order === 'pass') { const P = (q.path || w.stage.passPath || [q.from, [q.from[0], w.M.th + 6]]).map(p => [p[0] * T, p[1] * T]); vehs.forEach((u, i) => setPass(w, u, P, i, (q.gap || 3.6) * T, fx, fy, g.dir)); }
  callWave(w, q, g, fx, fy);
}
function callWave(w, q, g, fx, fy) {
  if (q.bugle) { g.bugle = 9; for (const u of g.units) u.bugleT = 7; w.emit('bugle', fx, fy, 0, 0, 0, 0, g.units[0]); }
  const late = q.pre && (q.at || 0) > 4;   // 미리 세워 둔 물결의 말과 띠는 깨어날 무렵에 나온다
  if (q.say) { if (late) w.radioList.push({at: q.at - 2, who: q.who || '관측병', text: q.say}); else w.out('radio', {who: q.who || '관측병', text: q.say}); } if (q.banner) { if (late) w.radioList.push({at: q.at - 2, banner: q.banner, text: q.sub || '', kind: 'danger'}); else w.out('banner', {title: q.banner, sub: q.sub || '', kind: 'danger'}); } if (!q.fill) w.out('wave', {n: w.waveNo, of: w.waveList.reduce((a, b) => a + (b.fill ? 0 : 1), 0)});
}
// 길을 따라 지나가 버리는 차량. 쏘면서 가되 멈추지 않고 길 끝에서 사라진다.
function setPass(w, u, P, k, gap, fx, fy, dir) { const a = Math.atan2(P[Math.min(1, P.length - 1)][1] - P[0][1], P[Math.min(1, P.length - 1)][0] - P[0][0]) || dir; u.x = u.px = P[0][0] - Math.cos(a) * k * gap; u.y = u.py = P[0][1] - Math.sin(a) * k * gap; u.veh.ang = u.veh.pang = u.veh.tur = u.veh.ptur = u.ang = a; u.path = P; u.pathI = Math.min(1, P.length - 1); u.pass = true; u.exiting = true; u.homeX = undefined; (w.passers ||= []).push(u); }
function spawnBoss(w, b) {
  const Z = zoneOf(w, b.to), fx = b.from[0] * T, fy = b.from[1] * T, g = w.addGroup(1, b.name, 'boss'), dir = Z ? Math.atan2(Z.y - fy, Z.x - fx) : Math.PI / 2; g.zone = Z; g.order = b.order || 'advance'; g.fanatic = true; g.dir = dir; const units = [], gap = (b.gap || 3.6) * T;
  for (let k = 0; k < b.n; k++) { const u = w.spawn(b.unit, 1, fx - Math.cos(dir) * k * gap, fy - Math.sin(dir) * k * gap, {level: w.lvFoe, ang: dir, name: k ? undefined : b.lead || undefined, mods: b.mods}); if (!u) continue; u.exiting = true; u.homeX = fx; u.homeY = fy; w.join(g, u); units.push(u); }
  if (g.order === 'pass') { const P = (b.path || [b.from, [b.from[0], w.M.th + 6]]).map(p => [p[0] * T, p[1] * T]); units.forEach((u, k) => setPass(w, u, P, k, gap, fx, fy, dir)); }
  if (b.escort) { const e = w.addGroup(1, b.name + ' 보병', 'wave'); e.order = 'escort'; e.escort = units; e.zone = Z; e.form = 'column'; e.dir = dir; for (const [type, n] of Object.entries(b.escort)) for (let k = 0; k < n; k++) { const u = w.spawn(type, 1, fx, fy, {level: w.lvFoe, ang: dir}); if (u) { w.join(e, u); } } w.arrange(e, fx - Math.cos(dir) * b.n * gap * .5, fy - Math.sin(dir) * b.n * gap * .5, dir, true); }
  w.boss = {name: b.name, units, get hp() { let s = 0; for (const u of units) s += Math.max(0, u.live ? u.hp : 0); return s; }, maxHp: units.reduce((a, u) => a + u.maxHp, 0)}; w.out('bossIn', {name: b.name, n: units.length}); if (b.say) w.out('radio', {who: b.who || '관측병', text: b.say}); w.shake(5, fx, fy);
}
export function spawnAlly(w, a) {
  const Z = zoneOf(w, a.to), fx = a.from[0] * T, fy = a.from[1] * T, g = w.addGroup(0, a.name || NATION_NAME[a.nation] || '우군', 'ally'); g.ally = true; g.nation = a.nation; g.order = a.order || 'guard'; g.zone = Z; g.morale = 95; g.dir = Z ? Math.atan2(Z.y - fy, Z.x - fx) : -Math.PI / 2; const nart = t => a.arts?.[t] || a.art || nationArt(a.nation, t, {season: w.M.season, uniform: a.uniform || w.stage.uniform}), list = a.units || {rifle: a.n || 12};
  if (a.boat) { const L = []; for (const [type, n] of Object.entries(list)) for (let k = 0; k < n; k++) L.push({type, o: {level: a.level || w.lvFoe, art: TYPES[type]?.veh ? undefined : nart(type), nation: a.nation}}); g.ax = g.cx = fx; g.ay = g.cy = fy; sail(w, g, 0, L, {...a.boat, path: a.boat.path || [a.from, a.to]}); if (Z) { g.hx = Z.x; g.hy = Z.y; } hello(w, a, g, fx, fy); return; }
  for (const [type, n] of Object.entries(list)) for (let k = 0; k < n; k++) { const u = w.spawn(type, 0, fx, fy, {level: a.level || w.lvFoe, art: TYPES[type]?.veh ? undefined : nart(type), veh: TYPES[type]?.veh && a.veh, nation: a.nation, ang: g.dir}); if (u) { u.ally = true; w.join(g, u); } }
  if (a.chute) { const X = Z ? Z.x : fx, Y = Z ? Z.y : fy; w.arrange(g, X, Y, g.dir, false); g.units.forEach((u, k) => { if (u.veh) return; u.x += w.rng.range(-34, 34); u.y += w.rng.range(-26, 26); u.px = u.x; u.py = u.y; u.z = u.pz = 210 + (k * 53 % 170); u.vz = -30; u.para = 1; u.rot = 0; w.setSt(u, S.AIR); }); for (let k = 0; k < (a.planes ?? 2); k++) w.planes.push({x: X - 1000 - k * 190, y: Y - 150 + k * 110, vx: 330, vy: 40, a: .12, z: 230, art: 'c47', t: 0, T: 7.5}); w.emit('plane', X, Y, 230, .12, 1, 0, null); }
  else w.arrange(g, fx, fy, g.dir, true);
  if (Z) { if (!a.chute) moveOrder(w, g, Z.x, Z.y, {run: true}); g.hx = Z.x; g.hy = Z.y; } else { g.hx = fx; g.hy = fy; } hello(w, a, g, fx, fy);
}
function hello(w, a, g, fx, fy) {
  w.out('ally', {nation: a.nation, art: g.units.find(u => !u.veh)?.art || a.art || nationArt(a.nation, 'rifle', {season: w.M.season, uniform: a.uniform || w.stage.uniform}), name: g.name, greet: a.greet?.native || '', ko: a.greet?.ko || '', uid: g.units[0]?.uid}); w.emit('allyin', fx, fy, 0, 0, 0, 0, g.units[0]);
}

// ── 호송 ── 길을 따라 움직인다. 적이 가까우면 멈춰 웅크린다. 피란민은 맞지 않는다. 여러 줄(배열)과 늦게 떠나는 칸(units[i].at)도 된다.
const convoyOf = w => w.convoy ||= {units: [], need: w.convoyNeed, pend: w.convoyPend || 0};
function startConvoy(w, c) {
  const path = c.path.map(p => [p[0] * T, p[1] * T]), dir = Math.atan2(path[1][1] - path[0][1], path[1][0] - path[0][0]); const g = w.addGroup(0, c.label || '호송', 'convoy'); g.ally = true; g.order = 'none'; const C = convoyOf(w); C.need ??= w.saved.of; const gates = c.gate ? [].concat(c.gate).map(q => ({...q, ok: false})) : null; if (gates) (w.gates ||= []).push(...gates);
  const send = list => { let back = 0, m = 0; for (const it of list) for (let k = 0; k < (it.n || 1); k++) { C.pend--; const v = !!it.veh, bx = path[0][0] - Math.cos(dir) * back, by = path[0][1] - Math.sin(dir) * back, off = v ? 0 : (m % 3 - 1) * 20; const u = v ? w.spawn('tank', 0, bx, by, {veh: it.veh, ang: dir, name: it.name, mods: it.hp ? {hp: it.hp} : undefined}) : w.spawnCiv(it.civ || 'civ_man', bx - Math.sin(dir) * off, by + Math.cos(dir) * off); if (!u) continue; walkPath(u, path, off, dir); u.gates = gates; if (v) { u.cargo = true; u.role = 'cargo'; if (it.push) u.pass = true; if (it.veh === 'ox_cart') u.civ = true;   /* 피란민 달구지는 아무도 겨누지 않는다 */ w.join(g, u); } else u.run = !!it.run; C.units.push(u); m++; back += v ? 118 : (m % 3 === 0 ? 26 : 0); } };
  send(c.units.filter(u => !u.at)); for (const u of c.units) if (u.at) w.later(u.at, () => send([u])); w.saved.of = Math.max(w.saved.of, C.units.length); if (c.say) w.out('radio', {who: c.who || '안내병', text: c.say});
}
// 길목(gate): {i:3, when:{obj:'fix'}} 이면 그 조건이 될 때까지 길의 i 번째 점으로 가지 않고 그 앞에서 기다린다
export const shut = u => { if (u.gates) for (const g of u.gates) if (!g.ok && u.pathI === g.i) return true; return false; };
function walkPath(u, path, off, dir, from = 1) { u.path = off ? path.map(p => [p[0] - Math.sin(dir) * off, p[1] + Math.cos(dir) * off]) : path; u.pathI = Math.min(from, path.length - 1); u.convoy = true; u.exiting = true; if (!u.veh) { u.gx = u.path[u.pathI][0]; u.gy = u.path[u.pathI][1]; u.gr = 14; } }
// 배나 기차에서 내린 피란민: 가까운 길목부터 호송 길을 이어 걷는다
export function addCiv(w, art, x, y, to, run) {
  const u = w.spawnCiv(art, x, y); if (!u) return; const C = convoyOf(w), c = w.convoyList[0], P = to ? (typeof to === 'string' ? [[w.zones[to].x, w.zones[to].y]] : to.map(p => [p[0] * T, p[1] * T])) : c ? c.path.map(p => [p[0] * T, p[1] * T]) : [[x, w.M.h + 40]]; C.need ??= w.saved.of; let i0 = 0, bd = 1e9; if (!to) P.forEach((p, i) => { const d = Math.hypot(p[0] - x, p[1] - y); if (d < bd) { bd = d; i0 = i; } }); C.pend = Math.max(0, C.pend - 1); walkPath(u, P, ((C.units.length % 3) - 1) * 14, Math.PI / 2, Math.min(P.length - 1, to ? 0 : i0 + 1)); u.run = !!run; u.exiting = false; C.units.push(u);
}
function stepConvoy(w) {
  if (w.tick % 5) return; if (w.gates) for (const g of w.gates) if (!g.ok && whenOk(w, g.when)) g.ok = true; const C = w.convoy; for (const u of C.units) { if (u.done || !u.live) continue; if (u.exiting && u.x > 20 && u.y > 20 && u.x < w.M.w - 20 && u.y < w.M.h - 20 && u.pathI < u.path.length - 1) u.exiting = false; if (u.pathI >= u.path.length - 1) u.exiting = true; let arrived = false;
    if (u.veh) arrived = u.pathI >= u.path.length; else if (Math.hypot(u.gx - u.x, u.gy - u.y) < 24 && !(u.gates && (u.pathI++, shut(u) ? (u.pathI--, true) : (u.pathI--, false)))) { u.pathI++; if (u.pathI >= u.path.length) arrived = true; else { u.gx = u.path[u.pathI][0]; u.gy = u.path[u.pathI][1]; } }
    if (arrived) { u.done = true; w.saved.n++; w.emit('saved', u.x, u.y, 0, 0, 0, 0, u); w.remove(u); w.out('saved', {n: w.saved.n, of: w.saved.of, label: w.saved.label}); } }
}

// ── 목표와 승패 ──
function objectives(w) {
  const st = w.stage, rest = w.obj.filter(o => !o.done && !o.optional), last = rest.length === 1 && rest[0].type !== 'protect' && !st.endless && w.aliveOurs() >= (w.startN || 60) * .4, left = st.time ? st.time + (rest.some(o => o.type === 'own') ? 15 : last ? 30 : 0) - w.t : 1e9, z = rest[0], due = !!z && (z.type === 'own' || (z.type === 'survive' && (z.time || st.time) <= w.t) || (z.type === 'hold' && (z.after ? z.on && z.end <= w.t : (z.time || st.time) <= w.t))); w.timeLeft = st.time ? Math.max(0, w.t > st.time ? left : st.time - w.t) : 0; if (st.time && w.t > st.time && last && !due && !w.extra) { w.extra = true; w.out('banner', {title: '조금만 더!', sub: '마지막 목표가 눈앞입니다. 30초 안에 끝내세요', kind: 'danger'}); }   // 마지막 목표 하나만 남았으면 30초를 더 준다
  let all = true, any = false;
  for (const o of w.obj) {
    if (o.done || o.fail) { if (o.fail && !o.optional) return finish(w, false, o); continue; } const Z = o.zone ? w.zones[o.zone] : null;
    switch (o.type) {
      case 'hold': { if (o.after && !o.on) { if (!whenOk(w, o.after)) { o.progress = null; break; } o.on = true; o.end = w.t + (o.time || 30); } const T1 = o.after ? o.end : o.time || st.time; const over = Z.foes > Math.max(Z.ours, Z.near * .7) * 1.8 + 2;   /* 줄이 버티는 동안은 앞에 몰린 적이 두 배여도 거점은 우리 것이다 */ o.t = over ? o.t + DT : Math.max(0, o.t - DT * .7); o.danger = clamp(o.t / (o.grace || (o.after ? 24 : 15)), 0, 1); Z.lost = o.danger; if (o.danger > .35 && !o.warned) { o.warned = true; w.out('banner', {title: '거점이 위험합니다', sub: o.text, kind: 'danger'}); } else if (o.danger < .05) o.warned = false; o.progress = o.after ? [Math.max(0, Math.min(o.time || 30, (o.time || 30) - (T1 - w.t))) | 0, o.time || 30] : [Math.min(w.t | 0, T1), T1]; if (o.danger >= 1) o.fail = true; else if (w.t >= T1) o.done = true; break; }
      // 고지 주인: 시간이 끝날 때 우리가 쥐고 있어야 한다. 주인이 바뀔 때마다 알린다.
      case 'own': { const need = o.flip || 7, a = Z.ours, b = Z.foes, lead = a >= 4 && a > b * 1.5 + 1 ? 0 : b >= 4 && b > a * 1.5 + 1 ? 1 : -1, T1 = o.time || st.time; if (o.owner === undefined) { o.owner = o.first === 'foe' ? 1 : 0; o.flips = 0; } if (lead >= 0 && lead !== o.owner) o.t += DT * clamp(Math.abs(a - b) / 9, .7, 1.6); else o.t = Math.max(0, o.t - DT * (lead === o.owner ? 1.5 : .4)); const k = clamp(o.t / need, 0, 1); o.danger = o.owner === 0 ? k : 1 - k; Z.owner = o.owner; Z.held = o.owner === 1 ? k : 0; Z.lost = o.owner === 0 ? k : 0; o.progress = [Math.min(w.t | 0, T1), T1];
        if (k >= 1) { o.owner = 1 - o.owner; o.t = 0; o.flips++; w.emit('captured', Z.x, Z.y, 0, o.owner, 0, 0, null); w.out('banner', o.owner ? {title: o.lostText || '고지를 빼앗겼습니다', sub: o.lostSub || '다시 모아서 되찾으세요', kind: 'danger'} : {title: o.wonText || '고지를 되찾았습니다', sub: o.wonSub || '곧 되받아칩니다. 참호에 붙으세요', kind: 'good'}); w.out('flip', {id: o.id, owner: o.owner ? 'foe' : 'ours', n: o.flips}); }
        if (w.t >= T1) { if (o.owner === 0) o.done = true; else if (lead !== 0 || w.t > T1 + 14) o.fail = true; } break; }
      case 'survive': { const n = w.aliveOurs(); if (st.endless) { o.progress = null; break; } o.progress = [Math.min(w.t | 0, o.time || st.time), o.time || st.time]; if (n < (o.count || 1)) o.fail = true; else if (w.t >= (o.time || st.time)) o.done = true; break; }
      case 'capture': { const need = o.time || 8, ok = Z.ours >= 4 && Z.own >= 3 && Z.foes <= Math.max(1, Z.ours * .22) && (!o.after || whenOk(w, o.after)); o.t = ok ? o.t + DT : Math.max(0, o.t - DT * .5); Z.held = clamp(o.t / need, 0, 1); o.progress = [Math.min(need, o.t | 0), need]; if (o.t >= need) { o.done = true; w.emit('captured', Z.x, Z.y, 0, 0, 0, 0, null); } break; }
      case 'destroy': { let n = 0; if (o.tag) { for (const p of w.M.props) if (p.tag === o.tag && !p.alive) n++; } else for (const k of [].concat(o.unit || 'all')) n += k === 'all' ? w.stat.kills : w.killsBy[k] || 0; o.progress = [Math.min(n, o.count), o.count]; if (n >= o.count) o.done = true; break; }
      case 'escort': { const C = w.convoy, need = o.count || C?.need || w.convoyNeed || 1; o.progress = [w.saved.n, need]; if (w.saved.n >= need) o.done = true; else if (C) { let alive = C.pend; for (const u of C.units) if (u.live && !u.done) alive++; if (alive + w.saved.n < need) o.fail = true; } break; }
      case 'reach': { for (let i = 0; i < w.liveN[0]; i++) { const u = w.live[0][i]; if (u.civ || u.convoy || u.ally || u.st !== S.FREE) continue; if (Math.hypot(u.x - Z.x, u.y - Z.y) < Z.r && (!o.after || whenOk(w, o.after))) { if (o.exit) { if (!u.out1) { u.out1 = true; o.prog++; u.exitX = o.exit[0] * T; u.exitY = o.exit[1] * T; u.exiting = true; w.setSt(u, S.EXIT); w.escaped++; } } } } if (!o.exit) o.prog = !o.after || whenOk(w, o.after) ? (Z.own >= 3 ? Z.ours : Z.own) : 0; o.progress = [Math.min(o.prog, o.count), o.count]; if (o.prog >= o.count) o.done = true; break; }
      case 'clear': { const n = w.liveN[1] + aboard(w); o.progress = [Math.max(0, w.total - n - w.waveList.reduce((a, q) => a + (q.done ? 0 : q.n), 0)), w.total]; if (w.waveList.every(q => q.done) && (!st.boss || w.boss) && n <= (o.left || 0)) o.done = true; break; }
      case 'protect': { let n = 0; for (const p of w.M.props) if (p.tag === o.tag && p.alive) n++; o.progress = [n, o.count]; if (n < o.count) o.fail = true; else if (left <= 0) o.done = true; break; }
    }
    if (o.done) { w.out('objective', {id: o.id, text: o.text, done: true, optional: !!o.optional}); if (!o.optional && w.obj.some(q => !q.done && !q.optional)) w.out('banner', {title: '목표를 이루었습니다', sub: o.text, kind: 'good'}); }
  }
  for (const o of w.obj) if (!o.optional) { any = true; if (!o.done) all = false; }
  if (any && all) return finish(w, true); if (w.aliveOurs() < (st.minAlive || 4) && !w.escaped) return finish(w, false); if (w.escaped && w.aliveOurs() < 1) { const gone = w.obj.some(o => o.exit && o.done); return finish(w, w.obj.every(o => o.optional || o.done || (gone && o.type === 'capture'))); } if (left <= 0) return finish(w, false, null, true);
}
// 이긴 판: 아직 오는 중이거나 나올 차례였던 사람도 지켜 낸 사람이다(쓰러진 사람만 뺀다)
function bringHome(w) {
  const C = w.convoy; let k = C ? Math.max(0, C.pend) : w.convoyPend || 0; if (C) for (const u of C.units) if (u.live && !u.done) k++; if (!k) return;
  w.saved.of = Math.max(w.saved.of, w.saved.n + k); w.saved.n += k; for (const o of w.obj) if (o.type === 'escort' && !o.done && !o.fail) { const need = o.count || C?.need || w.convoyNeed || 1; o.progress = [Math.min(w.saved.n, need), need]; if (w.saved.n >= need) o.done = true; }
}
export function finish(w, win, why, timeout) {
  if (w.over) return; w.over = true; w.win = win; w.endT = 0; if (win) bringHome(w); const st = w.stage, start = w.startN, alive = Math.min(start || 1e9, w.aliveOurs() + w.escaped + w.wounded.slice(0, w.woundN).filter(u => u.side === 0 && !u.ally && !u.civ && !u.out1).length), ratio = start ? alive / start : 0, par = st.par || {}; let stars = win ? 1 : 0; w.ratio = ratio;
  if (win) { for (const o of w.obj) if (o.type === 'protect' && !o.fail) o.done = true; if (ratio >= (par.alive ?? .6)) stars++; const bonus = par.obj ? w.obj.find(o => o.id === par.obj)?.done : par.time ? w.t <= par.time : ratio >= (par.best ?? .8); if (bonus) stars++; }
  w.stars = stars; w.why = why ? why.id : timeout ? 'time' : win ? 'win' : 'wiped'; for (const g of w.groups) if (g.side === (win ? 1 : 0) && win) { g.order = 'retreat'; g.broken = 0; g.aggr = 0; moveOrder(w, g, clamp(g.cx + (g.cx - w.cam.x), 20, w.M.w - 20), g.hy, {run: true}); }
  if (win) for (let i = 0; i < w.liveN[0]; i++) { const u = w.live[0][i]; if (u.st === S.FREE && !u.veh) u.cheer = w.rng.range(.4, 2.2); }
  w.emit('end', w.cam.x, w.cam.y, 0, win ? 1 : 0, stars, 0, null);
}
