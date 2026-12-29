// 자동 지휘. 플레이어가 켜는 '자동 이동'과 균형 시험용 자동 플레이어가 함께 쓴다. 0.4초마다 소대마다 한 번 판단한다.
//   지키는 전투: 자기 자리를 지키다가 적이 닿으면 되받아치고 제자리로 돌아와 줄을 다시 세운다. 옆 소대가 몰리면 달려가 돕고, 거점이 밀리면 모인다.
//   나아가는 전투: 목표로 나란히 밀고 가다가 적이 많으면 멈춰 지키고, 기술과 사격으로 줄인 뒤 다시 민다.
import {S} from './unit.js';
import {clamp} from './geo.js';
import {whenOk} from './script.js';
import {AUTO} from '../data/units.js';

const count = (w, side, x, y, r) => { let n = 0; const L = w.live[side], m = w.liveN[side]; for (let i = 0; i < m; i++) { const u = L[i]; if (u.civ || u.st === S.WOUND) continue; const dx = u.x - x, dy = u.y - y; if (dx * dx + dy * dy < r * r) n += u.veh ? 5 : .4 + .6 * u.hp / u.maxHp; } return n; };

// 지금 무엇을 할 때인가: hold 지키기, go 가서 빼앗기, escort 함께 가기, hunt 찾아가 싸우기. Z 가 있으면 그 구역이 기준이다.
export function goal(w) {
  let last = null, wait = null; for (const o of w.obj) if (o.done && o.zone && o.type === 'capture') last = w.zones[o.zone]; const H = last || w.home, stay = Z => ({k: 'hold', x: Z.x, y: Z.y, r: Z.r || 240, Z: Z.r ? Z : null});
  for (const o of w.obj) {
    if (o.done || o.fail || o.optional) continue; const Z = o.zone ? w.zones[o.zone] : null, later = o.after && !o.on && !whenOk(w, o.after); if (later && Z) { wait ||= Z; if (o.type !== 'reach') continue; continue; }
    switch (o.type) { case 'hold': return stay(Z); case 'own': return Z.owner === 1 ? {k: 'go', x: Z.x, y: Z.y, r: Z.r, Z} : stay(Z); case 'capture': case 'reach': return {k: 'go', t: o.type, x: Z.x, y: Z.y, r: Z.r, Z}; case 'escort': { const C = w.convoy; if (!C) break; let f = null; for (const u of C.units) if (u.live && !u.done && (!f || u.pathI > f.pathI)) f = f && f.veh && !u.veh ? f : u; if (f) return {k: 'escort', x: f.x, y: f.y, r: 160, u: f}; break; } case 'destroy': case 'clear': return {k: 'hunt', x: H.x, y: H.y, r: 200}; case 'survive': case 'protect': return stay(H); }
  }
  return stay(last || wait || w.home);
}

// 할 일이 바뀌면 소대의 집을 새 구역 둘레로 옮긴다(빼앗은 고지를 지킬 때, 주인이 바뀐 고지를 되찾은 뒤). 적이 올 쪽으로 부채꼴로 선다.
function rehome(w, go, own) {
  const key = go.k + (go.Z ? go.Z.name || 'z' : ''); if (w.botKey === key) return; const first = w.botKey === undefined; w.botKey = key; if (first || go.k !== 'hold' || !own.length) return;
  let ex = 0, ey = 0, n = 0; for (let i = 0; i < w.liveN[1]; i++) { const u = w.live[1][i]; if (u.exiting && !u.veh) continue; ex += u.x; ey += u.y; n++; } for (const q of w.waveList) if (!q.done && q.from) { ex += q.from[0] * 32 * 6; ey += q.from[1] * 32 * 6; n += 6; } const a = n ? Math.atan2(ey / n - go.y, ex / n - go.x) : -Math.PI / 2, R = clamp((go.Z ? go.Z.r : 150) * .72, 50, 130), L = own.slice().sort((p, q) => Math.sin(Math.atan2(p.cy - go.y, p.cx - go.x) - a) - Math.sin(Math.atan2(q.cy - go.y, q.cx - go.x) - a));
  L.forEach((g, i) => { const c = a + (i - (L.length - 1) / 2) * .95; g.bot.hx = clamp(go.x + Math.cos(c) * R, 30, w.M.w - 30); g.bot.hy = clamp(go.y + Math.sin(c) * R * .85, 30, w.M.h - 30); g.bot.fix = true; g.bot.help = null; g.bot.st = 'back'; g.bot.t = 0; if (g.thd > 150) { w.setMode([g], 'defend', true); w.moveTo(g.bot.hx, g.bot.hy, [g]); } });
}

export function botStep(w) {
  const go = goal(w), own = []; for (const g of w.groups) { if (g.side !== 0 || g.ally || g.kind === 'convoy' || !g.n) continue; const fresh = !g.bot, b = g.bot ||= {st: 'hold', t: 0, hx: g.ax, hy: g.ay, foes: 0, q: 9, help: null};
    // 싸우다가 자동 이동을 켰는데 지키는 전투라면, 앞으로 나와 있던 소대는 처음 줄로 돌아가 받아친다
    if (fresh && go.k === 'hold' && g.sx !== undefined && Math.hypot(g.sx - go.x, g.sy - go.y) < (go.r || 240) + 260 && Math.hypot(g.ax - g.sx, g.ay - g.sy) > 90) { b.hx = g.sx; b.hy = g.sy; b.st = 'back'; w.setMode([g], 'defend', true); w.moveTo(g.sx, g.sy, [g]); }
     b.t += .4; b.foes = count(w, 1, g.cx, g.cy, 225); b.ours = count(w, 0, g.cx, g.cy, 190); b.q = b.foes ? b.ours / b.foes : 9; b.hp = g.hp / g.maxHp; own.push(g); }
  rehome(w, go, own);
  // 빠져나가는 목표(reach)가 적과 반대쪽이면 물러나기다
  let back = false; if (go.k === 'go' && go.t === 'reach' && own.length) { let ox = 0, oy = 0, ex = 0, ey = 0, n = 0; for (const g of own) { ox += g.cx / own.length; oy += g.cy / own.length; } for (let i = 0; i < w.liveN[1]; i++) { const u = w.live[1][i]; if (u.exiting) continue; ex += u.x; ey += u.y; n++; } back = !n || (go.x - ox) * (ex / n - ox) + (go.y - oy) * (ey / n - oy) < 0; }
  // 나아가는 전투의 큰 판단: 앞에 적이 우리보다 많이 몰려오면 셋이 함께 그 자리에서 받아치고, 줄어들면 함께 다시 나아간다
  const W = w.botA ||= {st: 'go', t: 9, x: 0, y: 0}; W.t += .4; const goals = w.obj.reduce((n, o) => n + (!o.done && !o.optional && (o.type === 'capture' || o.type === 'reach' || o.type === 'destroy') ? 1 : 0), 0), hurry = !!w.stage.time && w.stage.time - w.t < 20 + 30 * Math.min(3, Math.max(1, goals));   /* 시간이 얼마 안 남으면 멈춰 받아치기를 줄이고 서두른다 */ let hold = go.k === 'hold' ? go : null, br = 1, tir = 0; for (const g of own) { br = Math.min(br, g.breath); tir = Math.max(tir, g.tired || 0); }
  if (!hold && !back && own.length) { let x = 0, y = 0, n = 0, O = 0, near = 1e9; for (const g of own) { x += g.cx * g.n; y += g.cy * g.n; n += g.n; O += g.n * (.4 + .6 * g.hp / g.maxHp); near = Math.min(near, g.thd); } x /= n; y /= n; const F = count(w, 1, x, y, 350); if (W.st === 'go' && W.t > 3 && ((near < 230 && F > O * (hurry ? 2 : 1.02)) || ((br < .42 || tir > .3) && F > O * (hurry ? 1.2 : .3)))) { W.st = 'brace'; W.t = 0; W.x = x; W.y = y; for (const g of own) { g.bot.hx = g.cx + (x - g.cx) * .25; g.bot.hy = g.cy + (y - g.cy) * .25; g.bot.st = 'back'; g.bot.t = 0; g.bot.help = null; w.setMode([g], 'defend', true); w.moveTo(g.bot.hx, g.bot.hy, [g]); } } else if (W.st === 'brace' && ((F < O * .58 && W.t > 2 && br > .5 && tir < .1) || (W.t > (hurry ? 3 : 10) && F < O * (hurry ? 2 : 1.2)) || W.t > (hurry ? 7 : 18))) { W.st = 'go'; W.t = 0; } if (W.st === 'brace') hold = {k: 'hold', x: W.x, y: W.y, r: 260, Z: null}; } else W.st = 'go';
  own.forEach((g, i) => {
    const b = g.bot, set = (st, mode, x, y) => { if (b.st === st && b.t < 2) return; if (b.st !== st) { if (w.t < (w.botNext || 0) && st !== 'save') return; w.botNext = w.t + AUTO.order;   /* 자동 지휘는 한 번에 한 소대, 3초쯤에 한 명령. 손으로 하는 사람이 더 빠르고 더 알맞은 때를 고를 수 있다 */ b.st = st; b.t = 0; } if (g.mode !== mode) w.setMode([g], mode, true); if (x !== undefined && (Math.hypot(g.tx - x, g.ty - y) > 50 || (!g.moving && Math.hypot(g.cx - x, g.cy - y) > 60))) w.moveTo(x, y, [g]); };
    if (hold) {
      // 집: 처음 자리. 거점에서 너무 멀면 당겨 온다
      if (hold.Z && !b.fix) { b.fix = true; const dx = b.hx - hold.x, dy = b.hy - hold.y, d = Math.hypot(dx, dy), m = hold.r + 95; if (d > m) { b.hx = hold.x + dx / d * m; b.hy = hold.y + dy / d * m; } }
      const lost = hold.Z ? hold.Z.lost : 0, dz = Math.hypot(g.cx - hold.x, g.cy - hold.y), dh = Math.hypot(g.cx - b.hx, g.cy - b.hy);
      if (lost > .1 && dz < 700 && b.hp > .2) { set('save', 'attack', hold.x + clamp(b.hx - hold.x, -50, 50), hold.y + clamp(b.hy - hold.y, -20, 20)); return; }
      if (b.st === 'help') { const h = b.help; if (!h || !h.n || h.bot.foes < 3 || b.t > 14) set('back', 'defend', b.hx, b.hy); else if (g.thd < 170) { if (g.mode !== 'attack') w.setMode([g], 'attack', true); } else if (h.thu && !g.moving) w.moveTo(h.thu.x, h.thu.y, [g]); return; }
      if (b.st === 'push' || b.st === 'save') { if (g.thd > 215 || dh > 240 || (b.q < .7 && b.t > 4) || ((g.breath < .4 || g.tired > .3) && b.t > 3 && b.q < 1.8) || b.hp < .25) set('back', 'defend', b.hx, b.hy); return; }
      if (b.st === 'back') { if (b.t > 3 && (dh < 60 || !g.moving)) b.st = 'hold'; else if (g.thd < 90 && b.q > .9 && b.t > 2 && g.breath > .6) set('push', 'attack'); return; }
      if (b.st !== 'hold') { b.st = 'hold'; b.t = 0; }
      b.hit = g.thd < 60 ? (b.hit || 0) + .4 : Math.max(0, (b.hit || 0) - .4); if (b.hit > 3 && b.q > .95 && g.breath > .55 && b.hp > .35 && b.foes > .5 && !(g.thu && g.thu.cls === 'veh')) { set('push', 'attack'); return; }
      if (b.foes < 2.5 && b.hp > .4) { let best = null, bn = 5; for (const h of own) { if (h === g || h.bot.q > 1.5 || h.bot.st === 'help') continue; const d = Math.hypot(h.cx - g.cx, h.cy - g.cy); if (d < 720 && h.bot.foes > bn) { bn = h.bot.foes; best = h; } } if (best && own.filter(h => h.bot.st === 'help').length < Math.max(1, own.length - 2)) { b.help = best; b.st = 'help'; b.t = 0; w.setMode([g], 'attack', true); w.moveTo((best.cx + best.thu.x) / 2, (best.cy + best.thu.y) / 2, [g]); return; } }
      if (dh > 70 && g.thd > 120 && !g.moving) w.moveTo(b.hx, b.hy, [g]); if (g.mode !== 'defend') w.setMode([g], 'defend', true);
    } else if (back) {
      // 방어 모드로 뛰어 빠진다. 뒤가 잡힌 소대는 잠깐 되받아치고 다시 뛴다. 맨 뒤 소대가 먼저 막아 준다
      const off = (i - (own.length - 1) / 2) * 60, a = Math.atan2(go.y - g.cy, go.x - g.cx), tx = clamp(go.x - Math.sin(a) * off, 30, w.M.w - 30), ty = clamp(go.y + Math.cos(a) * off, 30, w.M.h - 30), go2 = () => { if (b.st !== 'fall') { b.st = 'fall'; b.t = 0; } if (g.mode !== 'defend') w.setMode([g], 'defend', true); if (!g.moving || Math.hypot(g.tx - tx, g.ty - ty) > 60) w.moveTo(tx, ty, [g], true); };
      if (b.st === 'turn') { if (b.t > 3.2 || g.thd > 150 || b.q < .7) go2(); return; }
      if (b.st === 'fall' && b.t > 5 && g.thd < 74 && b.q > .85 && Math.hypot(g.cx - go.x, g.cy - go.y) > go.r + 60) { b.st = 'turn'; b.t = 0; w.setMode([g], 'attack', true); return; }
      go2(); return;
    } else {
      let tx = go.x, ty = go.y; if (go.k === 'hunt' && g.thu) { tx = g.thu.x; ty = g.thu.y; } const a = Math.atan2(ty - w.home.y, tx - w.home.x), off = (i - (own.length - 1) / 2) * (go.k === 'escort' ? 95 : 88), ca = Math.cos(a), sa = Math.sin(a); tx = clamp(tx - sa * off, 30, w.M.w - 30); ty = clamp(ty + ca * off, 30, w.M.h - 30); if (go.k === 'escort') { tx += Math.cos(go.u.ang) * 60; ty += Math.sin(go.u.ang) * 60; }
      if (b.st === 'brace') { if (b.q > 1.3 || b.foes < .5 || (b.t > 9 && b.hp > .3)) set('go', 'attack', tx, ty); return; }
      if (b.foes > 3 && b.t > 2.5 && b.q < .5 && b.hp < .4) { set('brace', 'defend'); return; }
      if (go.k === 'escort') { if (g.thd < 260 && b.q > .8) set('go', 'attack'); else set('with', 'defend', tx, ty); return; }
      // 옆 소대가 붙어 싸우는 동안에는 혼자 다음 목표로 가지 않는다. 가장 몰린 소대 곁으로 가서 함께 친다
      let p = null, pn = 6; for (const h of own) if (h !== g && h.thd < 120 && h.bot.foes > pn && h.bot.q < 1.35 && h.bot.hp > .15) { pn = h.bot.foes; p = h; } if (p && g.thd > 105) { const d = Math.hypot(p.cx - g.cx, p.cy - g.cy); if (d > 140 && d < 950) { const m = p.thu || p, k = 46 / (Math.hypot(m.x - p.cx, m.y - p.cy) || 1); set('aid', 'attack', clamp(p.thu ? (p.cx + p.thu.x) / 2 - (p.thu.y - p.cy) * k * (i % 2 ? 1 : -1) : p.cx, 30, w.M.w - 30), clamp(p.thu ? (p.cy + p.thu.y) / 2 + (p.thu.x - p.cx) * k * (i % 2 ? 1 : -1) : p.cy, 30, w.M.h - 30)); return; } }
      // 혼자 앞서 나가면 옆 소대를 기다린다
      const fwd = g.cx * ca + g.cy * sa; let lagN = 0; for (const h of own) if (h !== g && fwd - (h.cx * ca + h.cy * sa) > 190 && h.bot.hp > .3) lagN++; if (lagN && g.thd > 190 && Math.hypot(g.cx - tx, g.cy - ty) > 120) { set('wait', 'defend'); if (g.moving) { g.moving = false; g.ax = g.cx; g.ay = g.cy; } return; }
      if (g.thd < 185) { if (g.mode !== 'attack') set('go', 'attack'); } else set('go', 'attack', tx, ty);
    }
  });
}
