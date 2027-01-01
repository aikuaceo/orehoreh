// 지휘 기술과 병사 기술의 실제 동작. 하나하나가 시간에 따라 진행되는 작은 각본(cast)이다.
import {S} from './unit.js';
import {DT, push, query} from './physics.js';
import {addProp, walkable, NS} from './map.js';
import {nearFree} from './nav.js';
import {clamp, TAU, angDiff} from './geo.js';
import {explode, shell, rocket, throwNade, GRENADE, pickTarget, canSee, openAt} from './combat.js';
import {SKILLS, SOLDIER_SKILLS, skillPower, skillCd} from '../data/skills.js';
import {WEAPONS} from '../data/units.js';
import {startAct} from './ai.js';

const Q = new Array(200);
const HE = {name: '포탄', kind: 'mortar', dmg: 92, r: 64, imp: 450, scatter: 14, flight: 1.0, boom: 'm'};
const BIG = {name: '함포탄', kind: 'mortar', dmg: 165, r: 96, imp: 640, scatter: 22, flight: 1.25, boom: 'l'};
const ROCKET = {name: '로켓', kind: 'rocket', dmg: 260, splash: 50, r: 46, imp: 360, spread: .03, vel: 520, range: 400, boom: 'm'};

// 지휘관이 기술을 쓴다. pos 가 없으면 스스로 자리를 고른다.
export function castLeader(w, i, pos) {
  const L = w.leaders[i]; if (!L || !L.skill || L.skill.cd > 0 || w.over || w.phase !== 'fight') return false; const u = L.u; if (!u || !u.live) return false; const K = SKILLS[L.skill.id]; if (!K) return false;
  let p = pos || null; if (K.target === 'area' && !p) { p = autoPos(w, L.skill.id, u); if (!p) return false; } if (!p) p = {x: u.x, y: u.y};
  L.skill.cd = L.skill.cdMax; const pw = skillPower(L.skill.level) * (L.skill.pw || 1); w.casts.push({id: L.skill.id, t: 0, x: clamp(p.x, 20, w.M.w - 20), y: clamp(p.y, 20, w.M.h - 20), by: u, pw, n: 0, k: 0, side: 0, a: 0, d: null}); w.stat.casts++;
  w.emit('cast', u.x, u.y, 0, i, p.x, p.y, u, L.skill.id); w.out('skill', {uid: u.uid, id: L.skill.id, name: K.name, x: p.x, y: p.y}); w.say(u, 'skill', 1); return true;
}
// 몰려 있는 적 한가운데 찾기
export function cluster(w, side, r, min = 3, from = null, far = 1e9) {
  const L = w.live[side], n = w.liveN[side]; let bx = 0, by = 0, bs = min - .01; for (let k = 0; k < n; k += n > 60 ? 2 : 1) { const u = L[k]; if (u.civ || (from && Math.hypot(u.x - from.x, u.y - from.y) > far)) continue; if (w.dark > 0 && side === 1 && !seenByAny(w, u)) continue; const m = query(w, u.x, u.y, r, side, Q); let s = 0; for (let i = 0; i < m; i++) if (Q[i].live && Q[i].st !== S.WOUND) s += Q[i].veh ? 4 : 1; if (s > bs) { bs = s; bx = u.x + u.vx * 1.2; by = u.y + u.vy * 1.2; } }
  return bs >= min ? {x: bx, y: by, n: bs} : null;
}
const seenByAny = (w, t) => t.lit > .3 || t.seenT > 0 || query(w, t.x, t.y, w.nightR, 0, Q) > 0;
export function autoPos(w, id, u) {
  const C = K => cluster(w, 1, K, 4, u, 560);
  switch (id) {
    case 'barrage': case 'mortarfire': return C(80); case 'naval': case 'airstrike': return bossPos(w, u) || cluster(w, 1, 95, 6, u, 620); case 'volley': return cluster(w, 1, 80, 4, u, 260); case 'atvolley': return bossPos(w, u);
    case 'aid': { let bx = 0, by = 0, s = 0; for (let k = 0; k < w.liveN[0]; k++) { const t = w.live[0][k]; if (t.hp < t.maxHp * .6) { bx += t.x; by += t.y; s++; } } for (let k = 0; k < w.woundN; k++) { bx += w.wounded[k].x * 2; by += w.wounded[k].y * 2; s += 2; } if (s < 6) return null; bx /= s; by /= s; let g = null, gd = 1e9; for (const q of w.groups) if (q.side === 0 && q.n && q.thn) { const d = Math.hypot(q.cx - bx, q.cy - by); if (d < gd) { gd = d; g = q; } } const ax = g ? -g.thx : 0, ay = g ? -g.thy : 1; bx += ax * 58; by += ay * 58; for (let k = 0; k < 14 && w.M.onBridge(bx, by); k++) { bx += ax * 26; by += ay * 26; } return {x: clamp(bx, 30, w.M.w - 30), y: clamp(by, 30, w.M.h - 30)}; }
    case 'fortify': case 'mines': { const g = u.g; if (!g || g.thd > 430 || g.thd < 90) return null; const d = id === 'mines' ? 120 : 64; return {x: g.cx + g.thx * d, y: g.cy + g.thy * d}; }
    case 'smoke': { const g = u.g; if (!g || g.thd > 330) return null; return {x: g.cx + g.thx * Math.min(120, g.thd * .55), y: g.cy + g.thy * Math.min(120, g.thd * .55)}; }
    case 'flare': { const g = u.g, t = g && g.thu; return t ? {x: (t.x + g.cx) / 2, y: (t.y + g.cy) / 2} : {x: u.x, y: u.y - 120}; }
    default: return {x: u.x, y: u.y};
  }
}
function bossPos(w, u) { let b = null, bd = 520; for (let i = 0; i < w.vehN; i++) { const v = w.vehs[i]; if (v.side !== 1 || !v.live) continue; const d = Math.hypot(v.x - u.x, v.y - u.y); if (d < bd) { bd = d; b = v; } } return b ? {x: b.x + b.vx * .8, y: b.y + b.vy * .8} : null; }
// 자동 스킬이 지금 쓸 만한지
export function wantCast(w, i) {
  const L = w.leaders[i]; if (!L || !L.skill || L.skill.cd > 0 || !L.u.live) return false; const u = L.u, g = u.g, id = L.skill.id;
  switch (id) {
    case 'charge': return g.aggr > 0 && g.thd < 190 && w.near(u, 300, 1) >= 5; case 'rally': { let s = 0; for (let k = 0; k < w.liveN[0]; k++) { const t = w.live[0][k]; if (Math.hypot(t.x - u.x, t.y - u.y) < 420) s += 1 - t.hp / t.maxHp; } return s > 7 || g.morale < 38; }
    case 'resupply': return w.near(u, 300, 1) >= 6 && g.thd < 260; case 'tank': return w.t > 25 && w.liveN[1] > 14; case 'snipe': return w.live[1].some((t, k) => k < w.liveN[1] && (t.cls === 'cmd' || t.cls === 'mg') && Math.hypot(t.x - u.x, t.y - u.y) < 420); case 'flare': return w.dark > 0 && w.flares.length === 0 && w.liveN[1] > 3 && g.thd < 520;
    default: return !!autoPos(w, id, u);
  }
}

export function stepCasts(w) { const C = w.casts; for (let i = C.length - 1; i >= 0; i--) { const c = C[i]; c.t += DT; if (RUN[c.id]?.(w, c) === false || c.t > 60) C.splice(i, 1); } }
const each = (w, side, x, y, r, fn) => { const n = query(w, x, y, r, side, Q); const L = Q.slice(0, n); for (const u of L) if (u.live) fn(u); };

// 돌격 구령의 첫 충격: 우리와 맞붙은 적 앞줄이 한꺼번에 튕겨 나가고, 달려들던 기세가 꺾인다
function shock(w, u, pw) {
  const g = u.g, hx = g && g.thn ? g.thx : 0, hy = g && g.thn ? g.thy : 0, N = shock.q ||= new Array(24); let k = 0; each(w, 1, u.x, u.y, 330, t => { if (t.civ) return; const n = query(w, t.x, t.y, 40, 0, N); let bx = 0, by = 0, bd = 1e9; for (let i = 0; i < n; i++) { const o = N[i]; if (!o.live || o.civ || o.st === S.WOUND) continue; const d = Math.hypot(t.x - o.x, t.y - o.y); if (d < bd) { bd = d; bx = (t.x - o.x) / (d || 1); by = (t.y - o.y) / (d || 1); } } t.rushT = 0; t.breath *= .6; if (bd > 90) return; if (t.veh) { t.veh.rockV += 3; return; }
    const x = bx * .55 + hx * .75, y = by * .55 + hy * .75, l = Math.hypot(x, y) || 1, F = (250 - bd * 1.6) * (.85 + .3 * w.rng.next()) * Math.min(1.35, pw) * t.mass * t.brace; w.hurt(t, 9 * pw, u, 'bump', x / l, y / l); if (t.live) push(w, t, x / l * F, y / l * F, w.rng.next() < .55 ? .42 : .15); w.emit('bump', t.x, t.y, 12, Math.atan2(y, x), 150, 0, t); k++; });
  w.shake(3 + Math.min(7, k * .4), u.x, u.y);
}
// 제때 치기: 신호를 보고 곧바로 민 소대의 앞줄이 맞붙은 적을 한 걸음에 밀어낸다(돌격 구령의 절반쯤 되는 충격)
export function nudge(w, g) {
  const hit = new Set(), hx = g.thn ? g.thx : 0, hy = g.thn ? g.thy : 0; for (const u of g.units) { if (!u.live || u.veh || u.st !== S.FREE) continue; u.breath = Math.min(1, u.breath + .15); each(w, 1, u.x, u.y, 40, t => { if (t.civ || t.veh || hit.has(t)) return; hit.add(t); const dx = t.x - u.x, dy = t.y - u.y, d = Math.hypot(dx, dy) || 1, x = dx / d * .6 + hx * .7, y = dy / d * .6 + hy * .7, l = Math.hypot(x, y) || 1, F = (120 + 40 * w.rng.next()) * t.mass * t.brace; t.rushT = 0; t.breath *= .85; w.hurt(t, 5, u, 'bump', x / l, y / l); if (t.live) push(w, t, x / l * F, y / l * F, w.rng.next() < .25 ? .4 : .1); w.emit('bump', t.x, t.y, 12, Math.atan2(y, x), 130, 0, t); }); }
  if (hit.size > 3) w.shake(2 + Math.min(4, hit.size * .3), g.cx, g.cy); return hit.size;
}
const RUN = {
  charge(w, c) { const u = c.by; if (c.n === 0) { c.n = 1; w.emit('whistle2', u.x, u.y, 30, 0, 0, 0, u); w.emit('ring', u.x, u.y, 0, 300, 1, .6, u, 'charge'); if (u.live && u.st === S.FREE) startAct(w, u, 'blow', .6, u.x, u.y - 1, null); return; } if (c.n === 1 && c.t > .3) { c.n = 2; each(w, 0, u.x, u.y, 300, t => { if (t.veh || t.civ || t.role === 'care') return; t.chargeT = 8 * c.pw; t.supp = 0; t.breath = 1; w.emit('buff', t.x, t.y, 0, 1, 0, 0, t); if (w.rng.next() < .16) w.say(t, 'charge', 1); }); shock(w, u, c.pw); } return c.n < 2; },
  rally(w, c) { const u = c.by; if (c.n === 0) { c.n = 1; w.emit('whistle2', u.x, u.y, 30, 1, 0, 0, u); w.emit('ring', u.x, u.y, 0, 420, 1, .8, u, 'rally'); each(w, 0, u.x, u.y, 420, t => { if (t.civ) return; t.rallyT = 7 * c.pw; t.supp = 0; t.breath = Math.max(t.breath, .85); w.heal(t, t.maxHp * .2 * c.pw, u); w.emit('buff', t.x, t.y, 0, 2, 0, 0, t); t.assault = false; t.thinkT = 0; }); for (const g of w.groups) if (g.side === 0 && !g.ally && Math.hypot(g.cx - u.x, g.cy - u.y) < 460) { g.morale = Math.max(g.morale, 88); w.setMode([g], 'defend', true); } } return false; },
  // 포병: 호각 소리 → 붉은 연막 표시 → 포탄이 바깥으로 걸어간다
  barrage(w, c) { if (c.n === 0) { c.n = 1; const u = c.by; c.a = Math.atan2(c.y - u.y, c.x - u.x); if (Math.hypot(c.x - u.x, c.y - u.y) < 30) c.a = -Math.PI / 2; w.emit('mark', c.x, c.y, 0, 110, 1.5, c.a, u, 'barrage'); w.out('radio', {who: '포병', text: '쐈습니다. 떨어질 때까지 엎드리십시오.'}); }
    const N = 12, t0 = 1.0, gap = .27; while (c.k < N && c.t > t0 + c.k * gap) { const row = c.k / 3 | 0, col = c.k % 3 - 1, f = -34 + row * 40, s = col * 46 + (row & 1 ? 15 : -8), x = c.x + Math.cos(c.a) * f - Math.sin(c.a) * s, y = c.y + Math.sin(c.a) * f + Math.cos(c.a) * s; shell(w, c.by, HE, x, y, c.pw, {x: x - 160, y: y - 620, H: 210, far: true, big: c.k % 5 === 4}); c.k++; } return c.k < N; },
  mortarfire(w, c) { if (c.n === 0) { c.n = 1; w.emit('mark', c.x, c.y, 0, 95, 1.2, 0, c.by, 'mortarfire'); } while (c.k < 10 && c.t > .6 + c.k * .26) { const a = c.k * 2.4, q = Math.sqrt((c.k + .5) / 10) * 82; shell(w, c.by, {...HE, dmg: 84, r: 52, scatter: 8, flight: 1.1}, c.x + Math.cos(a) * q, c.y + Math.sin(a) * q, c.pw, {x: c.by.x, y: c.by.y, H: 260}); c.k++; } return c.k < 10; },
  naval(w, c) { if (c.n === 0) { c.n = 1; w.emit('mark', c.x, c.y, 0, 140, 2.4, 0, c.by, 'naval'); w.out('radio', {who: '함정', text: '함포 다섯 발, 보냅니다.'}); } while (c.k < 5 && c.t > 1.5 + c.k * .75) { const a = c.k * 2.4 + 1, q = c.k ? 78 : 0; shell(w, c.by, BIG, c.x + Math.cos(a) * q, c.y + Math.sin(a) * q, c.pw, {x: c.x + 300, y: c.y + 700, H: 200, far: true, big: 1}); c.k++; } return c.k < 5; },
  // 항공: 그림자가 먼저 지나가고 기총이 긋고 로켓 네 발
  airstrike(w, c) {
    if (c.n === 0) { c.n = 1; const u = c.by; let a = Math.atan2(c.y - u.y, c.x - u.x); a = Math.abs(Math.cos(a)) < .5 ? (w.rng.next() < .5 ? .35 : Math.PI - .35) : (Math.cos(a) > 0 ? .3 : Math.PI + .3); if (w.rng.next() < .5) a = -a; c.a = a; c.d = []; for (let k = 0; k < 2; k++) { const off = (k ? 1 : -1) * 34, D = 900; c.d.push({x: c.x - Math.cos(a) * D - Math.sin(a) * off, y: c.y - Math.sin(a) * D + Math.cos(a) * off, t: -k * .55, k: 0, r: 0}); } w.emit('mark', c.x, c.y, 0, 130, 1.8, a, u, 'airstrike'); w.out('radio', {who: '편대', text: '표적 확인. 내려갑니다.'}); }
    const V = 640, ca = Math.cos(c.a), sa = Math.sin(c.a); let on = false;
    for (const p of c.d) { p.t += DT; if (p.t < .9) { on = true; continue; } if (!p.o) { p.o = {x: p.x, y: p.y, vx: ca * V, vy: sa * V, a: c.a, z: 150, art: w.stage.plane || 'f51', t: 0, T: 3.1}; w.planes.push(p.o); w.emit('plane', p.x, p.y, 150, c.a, 0, 0, null); } const q = (p.o.x - c.x) * ca + (p.o.y - c.y) * sa; if (q < 260) on = true;
      if (q > -330 && q < 40 && (p.k++ & 1) === 0) { const lead = 190, x = p.o.x + ca * lead + w.rng.range(-9, 9), y = p.o.y + sa * lead + w.rng.range(-9, 9); w.emit('strafe', x, y, 0, c.a, 0, 0, null); const n = query(w, x, y, 15, 1, Q); for (let i = 0; i < n; i++) if (Q[i].live) { w.hurt(Q[i], (Q[i].veh ? 9 : 36) * c.pw, c.by, 'bullet', ca, sa); if (!Q[i].veh) push(w, Q[i], ca * 60, sa * 60, 0); } for (let i = 0; i < n; i++) Q[i].supp = 1; }
      if (q > -300 && p.r < 2) { p.r++; const tx = c.x + (p.r - 1.5) * 60 * ca + w.rng.range(-26, 26), ty = c.y + (p.r - 1.5) * 60 * sa + w.rng.range(-26, 26); c.rk = (c.rk || []).concat([{x: tx, y: ty, t: .42 + p.r * .12, sx: p.o.x, sy: p.o.y}]); w.emit('rocketfall', p.o.x, p.o.y, 130, tx, ty, .42 + p.r * .12, null); } }
    if (c.rk) for (const r of c.rk) if (r.t > 0) { r.t -= DT; on = true; if (r.t <= 0) { const v = w.vehAt(r.x, r.y, 40); explode(w, r.x, r.y, 0, {r: 70, dmg: 135 * c.pw, imp: 500, side: 0, by: c.by, size: 'l'}); if (v && v.side === 1) w.hurt(v, 330 * c.pw * v.veh.def.arm[3] * .6, c.by, 'at', 0, 0, true); } }
    return on || c.t < 2;
  },
  aid(w, c) { if (c.n === 0) { const o = nearFree(w.M, c.x, c.y), x = (o % w.M.nw + .5) * NS, y = ((o / w.M.nw | 0) + .5) * NS; c.x = x; c.y = y; c.p = addProp(w.M, {id: 'tent_med', x, y, temp: true}, false); c.n = 1; w.emit('build', x, y, 0, 30, 0, 0, null); w.emit('ring', x, y, 0, 115, 14, .3, null, 'heal'); } if (((c.t * 30) | 0) % 6 === 0) { each(w, 0, c.x, c.y, 115, t => { if (!t.civ && t.hp < t.maxHp) w.heal(t, 2.3 * c.pw * (t.veh ? .4 : 1), c.by); }); for (let k = w.woundN - 1; k >= 0; k--) { const t = w.wounded[k]; if (t.side === 0 && Math.hypot(t.x - c.x, t.y - c.y) < 122) { t.reT = (t.reT || 0) + .2; t.woundT = Math.max(t.woundT, 2); if (t.reT > 1.6) { t.reT = 0; w.revive(t, c.by); } } } } if (c.t > 14) { if (c.p.alive) w.removeProp(c.p); c.p.gone = true; w.emit('dust', c.x, c.y, 0, 24, 0, 0, null); return false; } },
  fortify(w, c) { if (c.n === 0) { c.n = 1; const u = c.by, g = u.g, a = Math.atan2(c.y - (g ? g.cy : u.y), c.x - (g ? g.cx : u.x)); c.a = g && g.thn ? Math.atan2(g.thy, g.thx) : a; } while (c.k < 9 && c.t > .15 + c.k * .13) { const k = c.k++; if (k < 6) { const q = k - 2.5, b = c.a + q * .26, x = c.x + Math.cos(b) * 74 - Math.cos(c.a) * 74, y = c.y + Math.sin(b) * 74 - Math.sin(c.a) * 74, an = b + Math.PI / 2; place(w, 'sandbag', x, y, an, c); } else { const q = k - 7, x = c.x + Math.cos(c.a) * 44 - Math.sin(c.a) * q * 36, y = c.y + Math.sin(c.a) * 44 + Math.cos(c.a) * q * 36; place(w, 'wire', x, y, c.a + Math.PI / 2, c); } } if (c.k >= 9) { for (const g of w.groups) if (g.side === 0) g.covT = 0; return false; } },
  smoke(w, c) { if (c.n === 0) { c.n = 1; const u = c.by; c.a = Math.atan2(c.y - u.y, c.x - u.x) + Math.PI / 2; } while (c.k < 5 && c.t > .25 + c.k * .16) { const q = (c.k++ - 2) * 48, x = c.x + Math.cos(c.a) * q, y = c.y + Math.sin(c.a) * q; w.smokes.push({x, y, r: 12, R: 52, d: 0, t: -.35, T: 15 * c.pw, vx: w.wind.x * .5, vy: w.wind.y * .5, id: w.smokeId++}); w.emit('smokeshell', x, y, 0, .35, 0, 0, null); } return c.k < 5; },
  flare(w, c) { if (c.n === 0) { c.n = 1; w.emit('flareup', c.by.x, c.by.y, 20, c.x, c.y, 1.1, c.by); } if (c.t > 1.1) { w.flares.push({x: c.x, y: c.y, z: 250, t: 0, T: 18 * c.pw, r: 330, id: ++w.smokeId, vx: w.wind.x * .35, vy: w.wind.y * .35}); w.emit('flareon', c.x, c.y, 250, 0, 0, 0, null); return false; } },
  resupply(w, c) { const u = c.by; if (c.n === 0) { c.n = 1; w.emit('ring', u.x, u.y, 0, 260, 1.2, .5, u, 'ammo'); w.porters(u); } if (c.t > .5 && c.n === 1) { c.n = 2; each(w, 0, u.x, u.y, 260, t => { if (t.civ) return; t.ammoT = 12 * c.pw; t.relT = 0; t.cd = Math.min(t.cd, .2); if (t.w) t.mag = t.w.mag; if (t.def.nades) t.nade = 1; t.nadeCd = Math.min(t.nadeCd, 2); w.heal(t, t.maxHp * .06, u); w.emit('buff', t.x, t.y, 0, 3, 0, 0, t); }); } return c.n < 2; },
  volley(w, c) { if (c.n === 0) { c.n = 1; w.emit('mark', c.x, c.y, 0, 95, 6, 0, c.by, 'volley'); w.emit('whistle2', c.by.x, c.by.y, 30, 2, 0, 0, c.by); for (let k = 0; k < w.liveN[0]; k++) { const t = w.live[0][k]; if (t.civ || t.role === 'care' || Math.hypot(t.x - c.x, t.y - c.y) > 430) continue; t.focusT = 6; t.focusM = 1.75 * c.pw; t.focusX = c.x; t.focusY = c.y; t.thinkT = 0; if (t.w && !t.w.setup) t.cd = Math.max(t.cd, .7); w.emit('buff', t.x, t.y, 0, 4, 0, 0, t); (c.d ||= []).push(t); } }
    // 겨눠 총 — 쏴! 세 번을 한 사람처럼 쏜다. 그사이에는 장전하며 숨을 고른다
    while (c.k < 3 && c.t >= .7 + c.k * 1.7) { c.k++; for (const t of c.d || []) if (t.live && t.w && t.focusT > 0) { t.relT = 0; t.mag = Math.max(t.mag, t.w.mag || 1); t.burst = 0; t.cd = w.rng.next() * .16; } w.emit('volley', c.x, c.y, 0, 95, c.k, 0, c.by);  each(w, 1, c.x, c.y, 100, t => { t.supp = Math.min(1, t.supp + .4); }); } c.m = (c.m || 0); if (c.k && c.t > .7 + (c.k - 1) * 1.7 + .5 && c.m < c.k && c.k < 3) { c.m = c.k; for (const t of c.d || []) if (t.live && t.focusT > 0) t.cd = Math.max(t.cd, 1.15); }
    return c.t < 6; },
  atvolley(w, c) { if (c.n === 0) { c.n = 1; w.emit('mark', c.x, c.y, 0, 80, 1.6, 0, c.by, 'atvolley'); c.d = []; const L = w.live[0]; for (let k = 0; k < w.liveN[0]; k++) if (!L[k].veh && !L[k].civ && Math.hypot(L[k].x - c.x, L[k].y - c.y) < 360) c.d.push(L[k]); c.d.sort((a, b) => (b.role === 'hunt') - (a.role === 'hunt') || Math.hypot(a.x - c.x, a.y - c.y) - Math.hypot(b.x - c.x, b.y - c.y)); if (!c.d.length) c.d.push(c.by); } while (c.k < 6 && c.t > .35 + c.k * .22) { const u = c.d[c.k++ % Math.min(6, c.d.length)], v = w.vehAt(c.x, c.y, 90), T = v || {x: c.x + w.rng.range(-30, 30), y: c.y + w.rng.range(-30, 30), vx: 0, vy: 0, level: 0}; if (u && u.live) { const d = Math.hypot(T.x - u.x, T.y - u.y), a = Math.atan2(T.y - u.y, T.x - u.x), s = rocket(w, u, {...ROCKET, dmg: 215 * c.pw}, T, d, 1, u.x + Math.cos(a) * 15, u.y + Math.sin(a) * 11, 20); w.emit('shot', u.x, u.y, 20, a, 4, 0, u, WEAPONS.bazooka); if (s && v) s.tgt = v; } } return c.k < 6; },
  mines(w, c) { if (c.n === 0) { c.n = 1; const g = c.by.g; c.a = g && g.thn ? Math.atan2(g.thy, g.thx) + Math.PI / 2 : 0; } while (c.k < 6 && c.t > .1 + c.k * .18) { const q = (c.k++ - 2.5) * 34, x = c.x + Math.cos(c.a) * q, y = c.y + Math.sin(c.a) * q + (c.k & 1 ? 10 : -10); if (walkable(w.M, x, y)) { w.mines.push({x, y, t: 0, side: 0, by: c.by}); w.emit('mineset', x, y, 0, 0, 0, 0, null); } } return c.k < 6; },
  tank(w, c) { w.callTank(c.by, c.pw); return false; },
  snipe(w, c) { if (c.k < 4 && c.t > .4 + c.k * .8) { c.k++; const u = c.by, L = w.live[1]; let b = null, bs = 1e9; for (let k = 0; k < w.liveN[1]; k++) { const t = L[k], d = Math.hypot(t.x - u.x, t.y - u.y); if (t.veh || d > 440) continue; const s = d - (t.cls === 'cmd' ? 400 : t.cls === 'mg' ? 260 : t.cls === 'mortar' ? 220 : 0) + t.hp; if (s < bs) { bs = s; b = t; } } if (b) { const x = u.x, y = u.y - 10; w.emit('snipe', x, y, 24, b.x, b.y, 0, b); w.hurt(b, 330 * c.pw, u, 'bullet', (b.x - x) / 100, (b.y - y) / 100, true); push(w, b, (b.x - x) * .5, (b.y - y) * .5, 0); } } return c.k < 4 && c.t < 5; },
  paradrop(w, c) { if (c.n === 0) { c.n = 1; const a = w.rng.next() < .5 ? .12 : Math.PI - .12; w.planes.push({x: c.x - Math.cos(a) * 900, y: c.y - Math.sin(a) * 900 - 30, vx: Math.cos(a) * 420, vy: Math.sin(a) * 420, a, z: 230, art: 'c47', t: 0, T: 4.6}); w.emit('plane', c.x, c.y, 230, a, 1, 0, null); c.d = [0, 1, 2].map(k => ({x: c.x + (k - 1) * 62, y: c.y + (k & 1 ? -26 : 16), z: 230, t: -2 - k * .16})); w.chutes.push(...c.d); } let on = false; for (const p of c.d) { p.t += DT; if (p.t > 0 && !p.down) { p.z = Math.max(0, 230 - p.t * 88); on = true; if (p.z <= 0) { p.down = 1; p.p = addProp(w.M, {id: 'crate', x: p.x, y: p.y, temp: true}, false); w.emit('land', p.x, p.y, 0, 90, 0, 0, null); } } else if (p.t <= 0) on = true; } if (((c.t * 30) | 0) % 15 === 0) for (const p of c.d) if (p.down && p.p.alive) each(w, 0, p.x, p.y, 78, t => { if (t.civ) return; t.ammoT = Math.max(t.ammoT, 1.2); w.heal(t, 4 * c.pw, c.by); }); if (c.t > 18) { for (const p of c.d) { p.gone = 1; if (p.p && p.p.alive) w.removeProp(p.p); } w.chutes = w.chutes.filter(p => !p.gone); return false; } },
};
function place(w, kind, x, y, an, c) { const o = ['h', 'd1', 'v', 'd2'][((Math.round(an / (Math.PI / 4)) % 4) + 4) % 4]; if (!walkable(w.M, x, y)) return; if (kind === 'wire' && query(w, x, y, 14, 0, Q)) return; addProp(w.M, {id: kind + '_' + o, x: Math.round(x), y: Math.round(y), ang: an, temp: false}, false); w.emit('build', x, y, 0, 14, 0, 0, null); }

// ── 병사 기술 ──
export function castSoldier(w, u) {
  if (!u || !u.live || !u.skill || u.skCd > 0 || (u.st !== S.FREE && !u.veh)) return false; const T = u.tgt, id = u.skill; let ok = false;
  switch (id) {
    case 'grenade': { const t = T && Math.hypot(T.x - u.x, T.y - u.y) < 135 ? T : null; if (t && !t.veh && u.g.nadeT < w.t && Math.hypot(t.x - u.x, t.y - u.y) > 46 && openAt(w, u.side, t.x, t.y, 48)) { u.g.nadeT = w.t + 1.2; u.nade = Math.max(1, u.nade); startAct(w, u, 'throw', .62, t.x, t.y, t); w.say(u, 'grenade', .5); ok = true; } break; }
    case 'focus': if (T) { u.ammoT = Math.max(u.ammoT, .1); u.focusT = 4; u.focusX = T.x; u.focusY = T.y; u.relT = 0; u.mag = u.w.mag; u.cd = 0; ok = true; } break;
    case 'suppress': if (T) { u.focusT = 5; u.focusX = T.x; u.focusY = T.y; u.relT = 0; u.mag = u.w.mag; const n = query(w, T.x, T.y, 70, 1 - u.side, Q); for (let i = 0; i < n; i++) Q[i].supp = Math.min(1, Q[i].supp + .5); ok = true; } break;
    case 'salvo': if (T && u.w1.kind === 'mortar' && Math.hypot(T.x - u.x, T.y - u.y) > u.w1.min) { const a = Math.atan2(T.y - u.y, T.x - u.x), q = openAt(w, u.side, T.x, T.y, 50) ? 0 : 52, sx = Math.cos(a) * q, sy = Math.sin(a) * q; for (let k = 0; k < 3; k++) w.later(k * .38, () => { if (u.live && T) { shell(w, u, u.w1, T.x + sx, T.y + sy, u.dmgMul); w.emit('shot', u.x, u.y, 26, -Math.PI / 2, 3, 0, u, u.w1); } }); ok = true; } break;
    case 'rocket': { const v = nearVeh(w, u, 280) || T; if (v) { const d = Math.hypot(v.x - u.x, v.y - u.y), a = Math.atan2(v.y - u.y, v.x - u.x); rocket(w, u, {...WEAPONS.bazooka, spread: .006, dmg: WEAPONS.bazooka.dmg * 1.25}, v, d, u.dmgMul, u.x + Math.cos(a) * 15, u.y + Math.sin(a) * 11, 20); w.emit('shot', u.x, u.y, 20, a, 4, 0, u, WEAPONS.bazooka); u.ang = a; u.fireT = .3; ok = true; } break; }
    case 'mine': { const g = u.g, a = g && g.thn ? Math.atan2(g.thy, g.thx) : u.ang, x = u.x + Math.cos(a) * 30, y = u.y + Math.sin(a) * 30; if (walkable(w.M, x, y)) { startAct(w, u, 'dig', .8, x, y, null); w.mines.push({x, y, t: 0, side: u.side, by: u}); w.emit('mineset', x, y, 0, 0, 0, 0, null); ok = true; } break; }
    case 'stim': { let b = null, bs = .82; for (let k = 0; k < w.liveN[u.side]; k++) { const t = w.live[u.side][k]; if (t.veh || Math.hypot(t.x - u.x, t.y - u.y) > 170) continue; const q = t.hp / t.maxHp; if (q < bs) { bs = q; b = t; } } if (b) { w.heal(b, b.maxHp * .45 * (u.side || u.ally ? 1 : w.perk.heal), u); w.emit('buff', b.x, b.y, 0, 5, 0, 0, b); ok = true; } break; }
    case 'rush': if (T && !T.veh) { const d = Math.hypot(T.x - u.x, T.y - u.y); if (d < 190) { u.chargeT = Math.max(u.chargeT, 2.4); u.assault = true; u.vx += (T.x - u.x) / d * 150; u.vy += (T.y - u.y) / d * 150; w.emit('buff', u.x, u.y, 0, 1, 0, 0, u); ok = true; } } break;
    case 'aimed': { const t = T; if (t && !t.veh) { w.emit('snipe', u.x, u.y - 8, 22, t.x, t.y, 0, t); w.hurt(t, 105 * u.dmgMul, u, 'bullet', 0, 0, true); u.fireT = .4; u.cd = 1.5; ok = true; } break; }
  }
  if (ok) { if (id !== 'grenade') w.say(u, id, .4); u.skCd = u.skMax = SOLDIER_SKILLS[id].cd; w.emit('sskill', u.x, u.y, 0, 0, 0, 0, u, id); } return ok;
}
function nearVeh(w, u, r) { let b = null, bd = r; for (let i = 0; i < w.vehN; i++) { const v = w.vehs[i]; if (v.side === u.side || !v.live) continue; const d = Math.hypot(v.x - u.x, v.y - u.y); if (d < bd) { bd = d; b = v; } } return b; }
export {SKILLS, skillCd, pickTarget, canSee, throwNade, angDiff, TAU};
