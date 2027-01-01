// 전투 중에 일어나는 일들(stage.events). 정해진 때나 조건에 맞춰 한 번(또는 every 초마다) 일어난다. 낱말 설명은 spec/g1_stage_guide.md.
//   {at: 60, do: 'siren', to: [40, 20, 12], say: '돌려! 사이렌!', who: '루이 대위'}
import {S} from './unit.js';
import {propDef} from './propdefs.js';
import {T, refreshWalls, rebuildNav, addProp, walkable, NS} from './map.js';
import {nearFree} from './nav.js';
import {shell, explode} from './combat.js';
import {query} from './physics.js';
import {moveOrder} from './group.js';
import {whenOk} from './script.js';
import {cluster} from './skills.js';

const Q = new Array(200);
export function initEvents(w) {
  const L = []; for (const e of w.stage.events || []) { const q = {...e, done: false, k: 0}; if (q.blow) { q.do = 'break'; q.id = q.blow; } if (Array.isArray(q.boom)) { q.do = 'boom'; q.to = q.boom; } L.push(q); }
  for (const q of w.stage.turns || []) { if (q.light) L.push({at: q.at, when: q.when, do: 'light', set: q.light, time: q.sec || 8, say: q.say, who: q.who, banner: q.banner, sub: q.sub, done: false, k: 0}); if (q.weather !== undefined) L.push({at: q.at, when: q.when, do: 'weather', set: q.weather, time: q.sec || 8, done: false, k: 0}); }
  w.evList = L;
}
export function stepEvents(w) {
  for (const e of w.evList) {
    if (e.done || (e.at !== undefined && w.t < e.at) || !whenOk(w, e.when)) continue; if (e.until && whenOk(w, e.until)) { e.done = true; continue; }   // until: 이 조건이 맞으면 더는 일어나지 않는다
    if (e.delay && !e.dl) { e.dl = w.t + e.delay; e.at = e.dl; continue; }
    if (e.every && ++e.k < (e.times || 99)) e.at = w.t + e.every; else e.done = true; runEvent(w, e);
  }
}
// to: 'ours' = 그 순간 우리가 가장 몰려 있는 곳
const spot = (w, e) => { if (e.to === 'ours') { const c = cluster(w, 0, 84, 3); if (c) return {x: c.x, y: c.y, r: (e.r || 2.8) * T}; } const z = typeof e.to === 'string' ? w.zones[e.to] : null; return z ? {x: z.x, y: z.y, r: z.r} : e.to ? {x: e.to[0] * T, y: e.to[1] * T, r: (e.to[2] || 4) * T} : {x: w.cam.x, y: w.cam.y, r: 160}; };
export function runEvent(w, e) {
  if (e.banner) w.out('banner', {title: e.banner, sub: e.sub || '', kind: e.kind || 'info'}); if (e.say) w.out('radio', {who: e.who || '중대 본부', text: e.say}); if (e.sfx) w.emit(e.sfx, w.cam.x, w.cam.y); const f = DO[e.do]; if (f) f(w, e, spot(w, e)); else if (e.do) console.warn('모르는 사건', e.do);
}
const foeGroups = (w, e) => w.groups.filter(g => g.side === 1 && g.n && (e.wave === undefined || e.wave === 'all' || [].concat(e.wave).includes(g.wave)));
const DO = {
  // 손 사이렌: 둘레의 적이 멈칫하고 사기가 꺾인다
  siren(w, e, p) { w.emit('siren', p.x, p.y, 20, p.r, 0, 0, null); w.emit('ring', p.x, p.y, 0, p.r, 1.6, .7, null, 'rally'); const n = query(w, p.x, p.y, p.r, 1, Q); for (let i = 0; i < n; i++) { const u = Q[i]; if (!u.live || u.veh) continue; u.supp = 1; u.assault = false; u.bugleT = 0; if (u.st === S.FREE) w.setSt(u, S.STUN, w.rng.range(.7, 1.6)); } for (const g of w.groups) if (g.side === 1 && Math.hypot(g.cx - p.x, g.cy - p.y) < p.r) { g.morale -= 26; g.bugle = 0; } },
  // 포격: 그 둘레에 n 발. side:'ours' 면 우리 포격. warn 초 전에 표시가 뜬다
  shell(w, e, p) { const n = e.n || 8, gap = e.gap || .5, warn = e.warn ?? 1.6, side = e.side === 'ours' ? 0 : 1, big = !!e.big; w.emit('mark', p.x, p.y, 0, p.r, warn + n * gap * .7, 0, null, side ? 'barrage' : 'naval'); if (side) { const F = {x: p.x, y: p.y, r: p.r + (big ? 60 : 36), t: w.t, T: w.t + warn * .4 + 1.15 + n * gap}; w.falls = w.falls.filter(q => q.T > w.t); w.falls.push(F); w.out('cue', {id: 'shell', x: p.x, y: p.y, r: F.r, sec: F.T - w.t}); } for (let k = 0; k < n; k++) w.later(warn * .4 + k * gap, () => { const a = w.rng.next() * 6.283, q = Math.sqrt(w.rng.next()) * p.r, u = {x: p.x, y: p.y, side, dmgMul: 1, cls: 'mortar', dealt: 0, kills: 0, live: false, name: '포격'}; shell(w, u, {name: '포탄', kind: 'mortar', dmg: (e.dmg || (big ? 96 : 52)) * (side ? w.diff.edmg : 1), r: big ? 84 : 56, imp: big ? 580 : 400, scatter: 4, flight: 1.15, boom: big ? 'l' : 'm'}, p.x + Math.cos(a) * q, p.y + Math.sin(a) * q, 1, {x: p.x + (side ? -220 : 220), y: p.y + (side ? -640 : 640), H: 200, far: true, big: big ? 1 : 0}); }); },
  // 폭발 하나(다리 폭파, 탄약 더미)
  boom(w, e, p) { const n = e.n || 1; for (let k = 0; k < n; k++) w.later(k * (e.gap || .18), () => explode(w, p.x + (k ? w.rng.range(-1, 1) * p.r * .5 : 0), p.y + (k ? w.rng.range(-1, 1) * p.r * .4 : 0), 0, {r: e.big === false ? 60 : 96, dmg: e.dmg ?? 90, imp: 560, side: e.side === 'foe' ? 1 : e.side === 'ours' ? 0 : -1, by: null, size: e.big === false ? 'm' : 'l'})); w.shake(9, p.x, p.y); },
  // 하늘: kind 'strike' 기총과 로켓 · 'drop' 낙하산 보급 · 'recon' 지나가기만
  air(w, e, p) { const by = w.leaders.find(l => l.u.live)?.u || w.live[0][0]; if (!by) return; if (e.kind === 'drop') w.casts.push({id: 'paradrop', t: 0, x: p.x, y: p.y, by, pw: 1, n: 0, k: 0, side: 0, a: 0, d: null}); else if (e.kind === 'recon') { const a = e.ang === undefined ? .2 : e.ang * Math.PI / 180; w.planes.push({x: p.x - Math.cos(a) * 900, y: p.y - Math.sin(a) * 900, vx: Math.cos(a) * 560, vy: Math.sin(a) * 560, a, z: 150, art: e.plane || w.stage.plane || 'f51', t: 0, T: 3.4}); w.emit('plane', p.x, p.y, 150, a, 0, 0, null); } else w.casts.push({id: 'airstrike', t: 0, x: p.x, y: p.y, by, pw: e.pow || 1, n: 0, k: 0, side: 0, a: 0, d: null, quiet: true}); },
  // 타고 있는 집과 벌판(불빛과 연기만, 아무도 다치지 않는다). n 을 주면 둘레에 여러 군데
  fire(w, e, p) { const n = e.n || 1, r = e.size || 26; for (let k = 0; k < n; k++) { const a = k * 2.4, q = k ? Math.sqrt(k / n) * p.r : 0; w.fires.push({x: p.x + Math.cos(a) * q, y: p.y + Math.sin(a) * q * .8, r: r * (k ? .8 : 1), t: 0, T: e.time || 120, dmg: 0}); } },
  flare(w, e, p) { w.emit('flareup', p.x, p.y + 220, 20, p.x, p.y, 1.1, null); w.later(1.1, () => { w.flares.push({x: p.x, y: p.y, z: 250, t: 0, T: e.time || 20, r: e.r || 340, id: ++w.smokeId, vx: w.wind.x * .35, vy: w.wind.y * .35}); w.emit('flareon', p.x, p.y, 250, 0, 0, 0, null); }); },
  smoke(w, e, p) { const n = e.n || 5; for (let k = 0; k < n; k++) { const a = k * 2.4, q = Math.sqrt(k / n) * p.r, x = p.x + Math.cos(a) * q, y = p.y + Math.sin(a) * q * .8; w.smokes.push({x, y, r: 12, R: 56, d: 0, t: -.3 - k * .1, T: e.time || 16, vx: w.wind.x * .5, vy: w.wind.y * .5, id: w.smokeId++}); w.emit('smokeshell', x, y, 0, .35, 0, 0, null); } },
  // 다리를 잇거나 끊는다. id = 지도에서 붙인 다리 이름
  repair(w, e) { setBridge(w, e.id, false); }, break(w, e) { setBridge(w, e.id, true); },
  // 살아 있는 적 부대의 명령을 바꾼다. wave: 물결 번호(0부터) 또는 'all'
  order(w, e, p) { if (e.side === 'ours') { for (const g of w.groups) if (g.side === 0 && g.ally && g.kind === 'ally' && g.n && (!e.name || g.name === e.name)) { g.order = 'retreat'; g.hx = p.x; g.hy = p.y; g.moving = false; for (const u of g.units) if (u.live && !u.veh && u.st !== S.WOUND) { u.exitX = p.x + w.rng.range(-20, 20); u.exitY = p.y; u.exiting = true; w.setSt(u, S.EXIT); } } return; }
    for (const g of foeGroups(w, e)) { g.order = e.order || 'retreat'; g.via = null; g.bugle = 0; g.sleep = 0; g.moving = false; if (e.to) { g.zone = p; g.hx = p.x; g.hy = p.y; } if (g.order === 'retreat') { g.fanatic = true; moveOrder(w, g, p.x, p.y, {run: true}); if (e.leave) for (const u of g.units) if (u.live && !u.veh) { u.exitX = p.x; u.exitY = p.y; u.exiting = true; w.setSt(u, S.EXIT); } } } },
  // 밝기와 날씨: 몇 초에 걸쳐 바뀐다
  light(w, e) { const L = e.set || 'day'; w.nowLight = L; w.dark = L === 'night' ? 1 : 0; w.emit('light', 0, 0, 0, e.time || 7, 0, 0, null, L); },
  weather(w, e) { const wx = e.set || null; w.nowWx = wx; w.fogR = wx === 'fog' ? 235 : wx === 'blizzard' ? 215 : 0; w.wxAcc = wx === 'rain' ? .94 : wx === 'snow' ? .95 : wx ? .9 : 1; w.emit('weather', 0, 0, 0, e.time || 5, 0, 0, null, wx); },
  // 구역 옮기기, 우리 사기 올리기, 잠깐 그곳 보여 주기
  zone(w, e, p) { const z = w.zones[e.id]; if (z) { z.x = p.x; z.y = p.y; z.r = p.r; z.lost = z.held = 0; } },
  cheer(w) { for (const g of w.groups) if (g.side === 0) { g.morale = 100; } for (let i = 0; i < w.liveN[0]; i++) { const u = w.live[0][i]; u.rallyT = Math.max(u.rallyT, 5); if (u.st === S.FREE && !u.veh && !u.tgt && !u.civ) u.cheer = w.rng.range(.1, 1.2); } },
  lamp(w, e) { for (const p of w.M.props) if (p.tag === e.tag) p.lamp = e.on ? p.lamp0 || true : (p.lamp0 ||= p.lamp, false); },      // 등불 켜고 끄기
  look(w, e, p) { w.out('look', {x: p.x, y: p.y, t: e.time || 2.6}); w.emit('ping2', p.x, p.y, 0, p.r, 0, 0, null); },
  // 떨어뜨린 물건, 쌓인 상자
  prop(w, e, p) { const o = nearFree(w.M, p.x, p.y); let x = p.x, y = p.y; if (!e.fixed && !propDef(e.id || 'crate').soft && !walkable(w.M, x, y)) { x = (o % w.M.nw + .5) * NS; y = ((o / w.M.nw | 0) + .5) * NS; } addProp(w.M, {id: e.id || 'crate', x, y, tag: e.tag}, false); w.emit('build', x, y, 0, 18, 0, 0, null); },
};
export function setBridge(w, id, broken) {
  const M = w.M, b = M.bridges.find(q => q.id === id) || M.bridges[0]; if (!b || b.broken === broken) return; b.broken = broken; b.f.broken = broken; const x = (b.ax + b.bx) / 2, y = (b.ay + b.by) / 2; if (broken) { w.shake(12, x, y); for (let k = 0; k < 3; k++) w.later(k * .16, () => explode(w, x + (k - 1) * 26 * Math.cos(b.ang), y + (k - 1) * 26 * Math.sin(b.ang), 0, {r: 70, dmg: 70, imp: 520, side: -1, by: null, size: 'l', flat: true})); }
  w.later(broken ? .3 : 0, () => { M.stampBridge(b); refreshWalls(M); rebuildNav(M, x, y, b.len / 2 + b.w); w.emit('bridge', x, y, 0, broken ? 1 : 0, b.len, 0, null, b); if (!broken) w.emit('ring', x, y, 0, 120, 1, .6, null, 'rally'); });
}
