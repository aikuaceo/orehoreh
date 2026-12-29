// 사람 흉내. 균형 시험에만 쓰고 게임에는 들어가지 않는다.
//   new Hand(world)                 꼼꼼한 손: 보고 → 한 번에 한 가지만 → 손이 가는 데 걸리는 시간만큼 쉰다(소대 고르고 찍기 1.0초, 자세 .55초, 기술 .6~1.2초)
//   new Hand(world, {novice: true}) 서툰 손: 셋을 늘 함께 움직이고, 늦게 보고, 기술은 돌아오는 대로 가까운 적에게 쓴다
//   new Hand(world, {stay: true})   소대를 옮기지 않고 자세와 기술만 쓰는 손(옮기는 판단이 얼마나 값진지 재려고)
//   매 틱 hand.tick() 을 부른 뒤 world.step()
import {pathToFileURL} from 'url'; import path from 'path';
const R = pathToFileURL(path.resolve(process.env.G1 || '.')) + '/'; const {goal} = await import(R + 'g1/js/sim/bot.js'), {cluster, autoPos} = await import(R + 'g1/js/sim/skills.js'), GR = await import(R + 'g1/js/sim/group.js'), keeps = GR.keeps || (() => false), apart = GR.apart || (() => false);
const hyp = Math.hypot, clamp = (v, a, b) => v < a ? a : v > b ? b : v, WOUND = 6;
const nearBy = (w, g, r = 125) => { let n = 0, rush = 0, sp = 0; const L = w.live[1]; for (let i = 0; i < w.liveN[1]; i++) { const u = L[i]; if (u.civ || u.veh || u.st === WOUND || hyp(u.x - g.cx, u.y - g.cy) > r + 40) continue; n++; if (u.rushT > 1) rush++; sp += 1 - u.breath; } return {n, rush: n ? rush / n : 0, spent: n ? sp / n : 0}; };
const mass = (w, side, x, y, r) => { let n = 0; const L = w.live[side]; for (let i = 0; i < w.liveN[side]; i++) { const u = L[i]; if (u.civ || u.st === WOUND) continue; const dx = u.x - x, dy = u.y - y; if (dx * dx + dy * dy < r * r) n += u.veh ? 5 : .4 + .6 * u.hp / u.maxHp; } return n; };

export class Hand {
  constructor(w, o = {}) { this.w = w; this.nov = !!o.novice; this.stay = !!o.stay; this.next = this.nov ? 4 : 1.5; this.acts = 0; this.q = null; this.phase = 'go'; this.phT = 0; this.key = ''; this.ready = {}; }
  squads() { this.q ||= new Map(); const L = []; for (const g of this.w.groups) { if (g.side || g.ally || g.kind === 'convoy' || !g.n) continue; let q = this.q.get(g.id); if (!q) this.q.set(g.id, q = {g, st: 'post', t0: 0, hx: g.ax, hy: g.ay, press: 0}); L.push(q); } return L; }
  tick() {
    const w = this.w; if (w.over || w.phase !== 'fight' || w.tick % 6) return; const L = this.squads(); if (!L.length) return;
    for (const q of L) { const g = q.g; q.f = mass(w, 1, g.cx, g.cy, 210); q.o = mass(w, 0, g.cx, g.cy, 190); q.r = q.f ? q.o / q.f : 9; let c = 0; for (const u of g.units) if (u.live && u.melT > 0) c++; q.press = c >= Math.min(5, g.n * .3) ? q.press + .2 : Math.max(0, q.press - .1); q.hp = g.hp / g.maxHp; }
    if (w.t < this.next) return; const W = this.nov ? this.novice(L) : this.careful(L); if (!W) { this.next = w.t + (this.nov ? 1 : .2); return; } W[1](); this.acts++; this.next = w.t + W[0] * (this.nov ? 1.8 : 1);
  }
  mode(q, m, why) { return [.55, () => { this.w.setMode(q.map(x => x.g), m); for (const x of q) { x.st = why; x.t0 = this.w.t; } }]; }
  move(q, x, y, why, m) { if (this.stay) { const p = q.filter(p => p.g.mode !== (m || 'defend')); if (p.length) return this.mode(p, m || 'defend', why); for (const p of q) if (why !== 'flank') { p.st = why; } return null; } return [1.0, () => { const w = this.w; if (m) w.setMode(q.map(p => p.g), m); w.moveTo(clamp(x, 24, w.M.w - 24), clamp(y, 24, w.M.h - 24), q.map(p => p.g)); for (const p of q) { p.st = why; p.t0 = w.t; } }]; }

  // 막 모여서 숨을 고르는 무리(눈에 보이는 덩어리). 달려들기 전에 포탄을 떨어뜨린다
  gathered(u) { const w = this.w; let b = null, bn = 11; for (const g of w.groups) if (g.side === 1 && g.ph === 1 && g.n > bn && g.phT > .5 && g.phT < 3.4 && hyp(g.cx - u.x, g.cy - u.y) < 640 && !(w.dark > 0 && g.thd > 260)) { bn = g.n; b = g; } return b ? {x: b.cx, y: b.cy, n: bn} : null; }
  // ── 기술 ── 알맞은 때와 자리를 본다
  skills(L, go) {
    const w = this.w, t = w.t; for (let i = 0; i < w.leaders.length; i++) {
      const l = w.leaders[i]; if (!l.skill || l.skill.cd > 0 || !l.u.live) { this.ready[i] = 0; continue; } this.ready[i] ||= t; const wait = t - this.ready[i], id = l.skill.id, g = l.u.g, cast = (p, c = 1.2) => [c, () => w.castSkill(i, p)];
      switch (id) {
        case 'charge': { const near = L.filter(q => hyp(q.g.cx - l.u.x, q.g.cy - l.u.y) < 300), hot = near.filter(q => q.f > 5 && (q.press > .8 || q.g.thd < 80) && q.hp > .25); if (hot.length && mass(w, 1, l.u.x, l.u.y, 290) > 9) return [.9, () => { w.setMode(hot.map(q => q.g), 'attack'); w.castSkill(i); for (const q of hot) { q.st = 'strike'; q.t0 = w.t; q.long = 8.5; } }]; break; }
        case 'rally': { let s = 0; for (let k = 0; k < w.liveN[0]; k++) { const u = w.live[0][k]; if (!u.veh && !u.civ && hyp(u.x - l.u.x, u.y - l.u.y) < 420) s += 1 - u.hp / u.maxHp; } if (s > 9 && !L.some(q => q.st === 'strike' && t - q.t0 < 4)) return [.6, () => { w.castSkill(i); for (const q of L) if (q.st === 'strike') { q.st = 'post'; q.t0 = t; } }]; break; }
        case 'barrage': case 'mortarfire': case 'naval': case 'volley': { const m = id === 'volley' ? null : this.gathered(l.u), c = m || cluster(w, 1, 82, wait > 14 ? 8 : wait > 7 ? 14 : 20, l.u, id === 'volley' ? 300 : 620); if (c) return cast(c); break; }
        case 'airstrike': { const v = autoPos(w, id, l.u), c = this.gathered(l.u) || cluster(w, 1, 92, wait > 14 ? 9 : wait > 7 ? 14 : 20, l.u, 640); if (v && !c && w.vehs.some((u, k) => k < w.vehN && u.side === 1 && u.live && hyp(u.x - v.x, u.y - v.y) < 60)) return cast(v); if (c) return cast(c); break; }
        case 'atvolley': { const p = autoPos(w, id, l.u); if (p && L.some(q => hyp(q.g.cx - p.x, q.g.cy - p.y) < 300)) return cast(p); break; }
        case 'aid': { const p = autoPos(w, id, l.u); let s = w.woundN * 1.6; for (let k = 0; k < w.liveN[0]; k++) if (w.live[0][k].hp < w.live[0][k].maxHp * .5) s++; if (p && s > 9) return cast(p); break; }
        case 'flare': if (w.dark > 0 && !w.flares.length && g.thd < 480 && w.liveN[1] > 3) return cast(autoPos(w, id, l.u)); break;
        case 'fortify': case 'mines': { const p = autoPos(w, id, l.u); if (p && g.thn > 8 && go.k === 'hold') return cast(p); break; }
        case 'smoke': { if (go.k !== 'hold' && g.thd < 300 && g.thd > 120 && g.thn > 6) return cast(autoPos(w, id, l.u)); break; }
        case 'resupply': if (mass(w, 1, l.u.x, l.u.y, 300) > 8) return cast(null, .6); break; case 'tank': if (w.liveN[1] > 18) return cast(null, .6); break; case 'snipe': if (g.thd < 380) return cast(null, .6); break; default: { const p = autoPos(w, id, l.u); if (p) return cast(p); }
      }
    } return null;
  }

  // ── 꼼꼼한 손 ──
  careful(L) {
    const w = this.w, t = w.t, go = goal(w), key = go.k + (go.Z ? go.Z.name : ''); if (key !== this.key) { this.key = key; this.phase = 'go'; this.phT = t; if (go.k === 'hold' && t > 2 && go.Z) this.newHomes(L, go); }
    const s = this.skills(L, go); if (s) return s;
    // 붉은 동그라미가 뜨면 그 안에 든 소대를 비켜 세운다
    for (const f of w.falls || []) { if (f.T - t < .7 || t - f.t < .45) continue; for (const q of L) { const g = q.g; if (g.moving && g.bl || g.thd < 70 || hyp(g.cx - f.x, g.cy - f.y) > f.r + 16) continue; let b = null, bs = 1e9; for (let k = 0; k < 8; k++) { const a = k * .785, x = f.x + Math.cos(a) * (f.r + 74), y = f.y + Math.sin(a) * (f.r + 74), c = w.M.cost[(clamp(y / 16 | 0, 0, w.M.nh - 1)) * w.M.nw + clamp(x / 16 | 0, 0, w.M.nw - 1)]; if (c === 255 || x < 40 || y < 40 || x > w.M.w - 40 || y > w.M.h - 40) continue; const v = hyp(x - g.cx, y - g.cy) - (g.thu ? .25 * hyp(x - g.thu.x, y - g.thu.y) : 0) + (go.k === 'hold' ? .3 * hyp(x - go.x, y - go.y) : 0); if (v < bs) { bs = v; b = [x, y]; } } if (b) { this.dodged = (this.dodged || 0) + 1; return this.move([q], b[0], b[1], 'away', 'defend'); } } }
    // 지키는 적의 박자: 한꺼번에 쏠 때는 몸을 낮추고, 장전할 때 공격 모드로(사람이 알아채는 데 .35초)
    const V = w.salvo; if (V && V.live && V.t > .35) { const F = L.filter(q => q.g.thu && q.g.thu.g && keeps(q.g.thu.g) && q.g.thd > 95 && q.g.thd < 345); if (V.on) { const D = F.filter(q => q.g.mode === 'attack'); if (D.length && V.t < 3.4) return this.duck(D, go); } else if (V.t < 5.5) { const A = F.filter(q => q.g.mode === 'defend' && (go.k !== 'hold' || apart(w, q.g, q.g.thu.x, q.g.thu.y))); if (A.length && Math.min(...A.map(q => q.g.breath)) > .4) return this.rise(A, go); } }
    if (go.k === 'hold') return this.hold(L, go); const ox = L.reduce((a, q) => a + q.g.cx, 0) / L.length, oy = L.reduce((a, q) => a + q.g.cy, 0) / L.length; if (go.k === 'go' && go.t === 'reach') { let ex = 0, ey = 0, n = 0; for (let i = 0; i < w.liveN[1]; i++) { const u = w.live[1][i]; if (u.exiting) continue; ex += u.x; ey += u.y; n++; } if (!n || (go.x - ox) * (ex / n - ox) + (go.y - oy) * (ey / n - oy) < 0) return this.leave(L, go); }
    return this.push(L, go, ox, oy);
  }
  duck(q, go) { return [.55, () => { this.w.setMode(q.map(x => x.g), 'defend'); this.phase = 'stand'; this.phT = this.w.t; this.low = true; for (const x of q) { x.st = 'post'; x.t0 = this.w.t; } }]; }
  rise(q, go) { const w = this.w, far = w.stage.battle === 'strait' ? [] : q.filter(x => !apart(w, x.g, x.g.thu.x, x.g.thu.y)); return [far.length ? 1 : .55, () => { w.setMode(q.map(x => x.g), 'attack'); if (far.length && go.k !== 'hold' && go.x !== undefined) w.moveTo(clamp(go.x, 24, w.M.w - 24), clamp(go.y, 24, w.M.h - 24), far.map(x => x.g)); this.phase = 'go'; this.phT = w.t; this.gx = go.x; this.gy = go.y; this.low = false; for (const x of q) { x.st = 'strike'; x.t0 = w.t; x.long = 8; } }]; }
  newHomes(L, go) { const w = this.w; let ex = 0, ey = 0, n = 0; for (let i = 0; i < w.liveN[1]; i++) { ex += w.live[1][i].x; ey += w.live[1][i].y; n++; } for (const q of w.waveList) if (!q.done && q.from) { ex += q.from[0] * 32 * 6; ey += q.from[1] * 32 * 6; n += 6; } const a = n ? Math.atan2(ey / n - go.y, ex / n - go.x) : -Math.PI / 2, r = clamp(go.r * .72, 50, 130), S = L.slice().sort((p, q) => Math.sin(Math.atan2(p.g.cy - go.y, p.g.cx - go.x) - a) - Math.sin(Math.atan2(q.g.cy - go.y, q.g.cx - go.x) - a)); S.forEach((q, i) => { const c = a + (i - (S.length - 1) / 2) * .95; q.hx = go.x + Math.cos(c) * r; q.hy = go.y + Math.sin(c) * r * .85; q.st = 'away'; }); }
  hold(L, go) {
    const w = this.w, t = w.t, Z = go.Z, W = [];
    for (const q of L) {
      const g = q.g, dh = hyp(g.cx - q.hx, g.cy - q.hy), age = t - q.t0;
      if (Z && Z.lost > .12 && hyp(g.cx - go.x, g.cy - go.y) < 700 && q.st !== 'save') { W.push([9 + (g.thd < 200), this.move([q], go.x + clamp(q.hx - go.x, -50, 50), go.y + clamp(q.hy - go.y, -24, 24), 'save', 'attack')]); continue; }
      const N = nearBy(w, g), newR = w.surge && w.t - w.surge.t < 1.6 && N.rush > .45 && g.thd > 40;
      if (q.st === 'strike' || q.st === 'save' || q.st === 'flank') { const over = age > (q.long || 7.5) || (newR && age > 1.2) || g.breath < .4 || g.tired > .05 && q.st !== 'save' || (q.r < .62 && age > 2.5) || g.thd > 190 && age > 2; if (over && !(q.st === 'save' && Z && Z.lost > .08)) { q.long = 0; W.push([8, dh < 280 ? this.mode([q], 'defend', 'post') : this.move([q], q.hx, q.hy, 'post', 'defend')]); } continue; }
      if (q.st === 'away' || (dh > 90 && g.thd > 150 && !g.moving)) { W.push([4, this.move([q], q.hx, q.hy, 'post', 'defend')]); continue; }
      if (g.mode !== 'defend') { W.push([7, this.mode([q], 'defend', 'post')]); continue; }
      // 되받아치기: 두어 초 받아 낸 뒤, 밀 만하면 짧게 친다
      if (q.press > .9 && q.r > .5 && g.breath > .5 && q.hp > .25 && age > 1.5 && ((N.spent > .36 && N.rush < .5) || N.rush < .2 || q.r > 1.5)) W.push([6 + q.r, this.mode([q], 'attack', 'strike')]);
      // 빈 소대는 몰리는 소대의 옆구리로
      if (q.f < 3 && q.hp > .4 && age > 2.5) { let b = null, bs = 7; for (const h of L) if (h !== q && h.f - h.o * .55 > bs && hyp(h.g.cx - g.cx, h.g.cy - g.cy) < 640) { bs = h.f - h.o * .55; b = h; } if (b && L.filter(h => h.st === 'flank').length < L.length - 2 + (L.length < 3)) { const h = b.g, sx = -h.thy, sy = h.thx, k = (g.cx - h.cx) * sx + (g.cy - h.cy) * sy > 0 ? 1 : -1; W.push([5, this.move([q], h.cx + h.thx * 70 + sx * k * 130, h.cy + h.thy * 70 + sy * k * 130, 'flank', 'attack')]); q.long = 10; } }
    }
    W.sort((a, b) => b[0] - a[0]); return W[0]?.[1] || null;
  }
  // 나아가기: 적 앞 190px 에서 멈춰 쏘고 기술로 줄인 뒤 함께 친다. 숨이 차거나 몰리면 서서 받는다
  push(L, go, ox, oy) {
    const w = this.w, t = w.t, F = mass(w, 1, ox, oy, 330), O = L.reduce((a, q) => a + q.g.n * (.4 + .6 * q.hp), 0), near = Math.min(...L.map(q => q.g.thd)), br = Math.min(...L.map(q => q.g.breath)), tir = Math.max(...L.map(q => q.g.tired || 0)), age = t - this.phT; let tx = go.x, ty = go.y; if (go.k === 'hunt' && L[0].g.thu) { tx = L[0].g.thu.x; ty = L[0].g.thu.y; } if (go.k === 'escort') { tx += Math.cos(go.u.ang) * 80; ty += Math.sin(go.u.ang) * 80; }
    if (w.stage.battle === 'strait' || L[0].g.thu && L.every(q => q.g.thu && q.g.thd < 420 && apart(w, q.g, q.g.thu.x, q.g.thu.y))) return null;   // 건너갈 수 없는 적: 자리를 지킨 채 자세와 기술만
    // 맞붙은 소대는 저마다: 달려들면 막고, 숨이 차면 친다. 셋이 다 떨어지면 다시 함께 나아간다
    { const W = []; let busy = 0; for (const q of L) { const g = q.g, N = nearBy(w, g), a = t - q.t0; if (g.thd < 170 && N.n > 4) busy++; if (N.n > 5 && N.rush > .4 && g.thd < 160 && g.mode === 'attack' && !(q.st === 'strike' && a < 1.2)) W.push([9, this.mode([q], 'defend', 'post')]); else if (g.mode === 'defend' && !g.moving && q.press > .9 && q.r > .45 && g.breath > .45 && q.hp > .2 && a > 1.5 && ((N.spent > .36 && N.rush < .5) || N.rush < .2 || q.r > 1.6)) W.push([7 + q.r, this.mode([q], 'attack', 'strike')]); else if (g.mode === 'attack' && N.n > 4 && (g.breath < .4 || (g.tired || 0) > .05)) W.push([6, this.mode([q], 'defend', 'post')]); } if (W.length) { W.sort((a, b) => b[0] - a[0]); return W[0][1]; } if (busy) { const H = L.filter(h => h.g.thd < 190 && h.f > 4).sort((a, b) => b.f - b.o * .55 - (a.f - a.o * .55))[0];   // 하나가 붙들리면 혼자 두지 않는다: 빈 소대는 그 옆구리로 가고, 다 떨어진 다음에 함께 나아간다
      if (H) for (const q of L) { if (q === H || q.f > 3.5 || q.hp < .35 || t - q.t0 < 2.5 || (q.st === 'flank' && t - q.t0 < 9)) continue; const h = H.g, d = hyp(h.cx - q.g.cx, h.cy - q.g.cy); if (d < 130 || d > 900) continue; const sx = -h.thy, sy = h.thx, k = (q.g.cx - h.cx) * sx + (q.g.cy - h.cy) * sy > 0 ? 1 : -1; q.long = 10; return this.move([q], h.cx + h.thx * 60 + sx * k * 125, h.cy + h.thy * 60 + sy * k * 125, 'flank', 'attack'); }
      if (age < (busy >= Math.min(2, L.length) ? 16 : 11)) return null; } }
    // 호송: 적에게 붙들려 멈춘 차가 있으면 가까운 소대 하나를 돌려보낸다
    if (go.k === 'escort' && w.convoy) { const V = w.convoy.units.filter(u => u.live && !u.done && u !== go.u); for (const v of V) { if (mass(w, 1, v.x, v.y, 240) < 3 || L.some(q => hyp(q.g.cx - v.x, q.g.cy - v.y) < 190 || (q.st === 'guard' && t - q.t0 < 12 && hyp(q.gx - v.x, q.gy - v.y) < 200))) continue; const q = L.filter(q => q.g.thd > 120 || q.r > 1.4).sort((a, b) => hyp(a.g.cx - v.x, a.g.cy - v.y) - hyp(b.g.cx - v.x, b.g.cy - v.y))[0]; if (q) { q.gx = v.x; q.gy = v.y; return this.move([q], v.x, v.y, 'guard', 'attack'); } } }
    const all = (x, y, m, ph) => { const M = L.filter(q => !(q.st === 'guard' && t - q.t0 < 14)), r = this.move(M.length ? M : L, x, y, ph, m); return [r[0], () => { r[1](); this.phase = ph; this.phT = w.t; this.gx = x; this.gy = y; }]; }, stand = () => { const r = this.mode(L, 'defend', 'stand'); return [r[0], () => { r[1](); this.phase = 'stand'; this.phT = w.t; }]; };
    if (this.phase === 'stand') { if (this.low && w.salvo?.on) return null; if ((F < O * .72 && age > 2.5 && br > .55 && tir < .1) || (age > 9 && F < O * 1.15) || age > 15 || (near > 300 && age > 1.5)) { const m = near < 130; return m ? [.55, () => { w.setMode(L.map(q => q.g), 'attack'); this.phase = 'go'; this.phT = w.t; }] : all(tx, ty, 'attack', 'go'); } return null; }
    if ((near < 215 && F > O * .8 && age > 1.5) || ((br < .45 || tir > .1) && F > O * .25)) return stand();
    const mv = L.some(q => q.g.moving), d = hyp(ox - tx, oy - ty); if (age > 2.5 && (!mv && near > 170 && d > 60 || hyp((this.gx ?? 1e9) - tx, (this.gy ?? 1e9) - ty) > 130 || L.some(q => q.g.mode !== 'attack'))) return all(tx, ty, 'attack', 'go'); if (this.gx === undefined) return all(tx, ty, 'attack', 'go'); return null;
  }
  leave(L, go) { const w = this.w, t = w.t; for (const q of L) if (q.st === 'turn' && (t - q.t0 > 3.2 || q.g.thd > 150)) return this.move([q], go.x, go.y, 'leave', 'defend'); const no = L.filter(q => q.st !== 'leave' && q.st !== 'turn' || q.st === 'leave' && !q.g.moving && hyp(q.g.cx - go.x, q.g.cy - go.y) > go.r); if (no.length) return this.move(no, go.x, go.y, 'leave', 'defend'); for (const q of L) if (q.st === 'leave' && t - q.t0 > 5 && q.g.thd < 74 && q.r > .85 && hyp(q.g.cx - go.x, q.g.cy - go.y) > go.r + 60) return this.mode([q], 'attack', 'turn'); return null; }

  // ── 서툰 손 ── 셋을 한꺼번에. 적이 가까우면 공격, 숨이 차거나 오래되면 방어. 기술은 돌아오면 쓴다
  novice(L) {
    const w = this.w, t = w.t, go = goal(w), near = Math.min(...L.map(q => q.g.thd)), br = Math.min(...L.map(q => q.g.breath)), at = L.filter(q => q.g.mode === 'attack').length > L.length / 2;
    for (let i = 0; i < w.leaders.length; i++) { const l = w.leaders[i]; if (!l.skill || l.skill.cd > 0 || !l.u.live || near > 260) continue; const K = l.skill.id; if (/barrage|airstrike|naval|mortarfire|volley|atvolley/.test(K)) { const f = l.u.g.thu; if (f) return [1.4, () => w.castSkill(i, {x: f.x, y: f.y})]; } else { const p = autoPos(w, K, l.u); if (p) return [1.2, () => w.castSkill(i, p)]; } }
    if (go.k !== 'hold' && !(go.k === 'go' && go.t === 'reach')) { if (t - (this.mt || -99) > 7 && (near > 200 || !at)) { this.mt = t; return this.move(L, go.x, go.y, 'go', 'attack'); } if (at && br < .3) return this.mode(L, 'defend', 'post'); return null; }
    if (go.k === 'go') { if (t - (this.mt || -99) > 7) { this.mt = t; return this.move(L, go.x, go.y, 'go', at ? 'defend' : null); } return null; }
    // 지킬 자리(화면의 표시와 화살표)에서 멀어졌으면 셋을 한꺼번에 그리로 보낸다. 초록 단추는 그 자리에 서는 것이다(처음 줄로 돌아가는 단추는 화면에 없다)
    { let x = 0, y = 0; for (const q of L) { x += q.g.cx / L.length; y += q.g.cy / L.length; } if (go.Z && near > 90 && hyp(x - go.x, y - go.y) > go.r + 90 && t - (this.mt || -99) > 7) { this.mt = t; return this.move(L, go.x, go.y, 'go', 'defend'); } }
    if (at && (t - this.at0 > 15 || br < .35 || near > 260)) { this.d0 = t; return this.mode(L, 'defend', 'post'); } if (!at && near < 110 && t - (this.d0 || -9) > 9) { this.at0 = t; return this.mode(L, 'attack', 'strike'); } return null;
  }
}
