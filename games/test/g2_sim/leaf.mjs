// 표시가 뜬 적이 나뭇잎에 가려 안 보이는 때가 얼마나 되나(브라우저 없음). 장소의 풀나무 그림판(kit.grow)을 모두 모아 두고,
// 임무를 손 놓은 채로(또는 --hand good) 돌리면서 0.5초마다 '보이는' 적의 머리와 가슴으로 가는 눈길을 그림판이 덮는지 센다.
//   node --max-old-space-size=600 test/g2_sim/leaf.mjs <전투,…> [--hand idle|good] [--max 60] [--who 1]
//   그림판은 가운데가 찬 타원으로 어림한다(잎 사이로 비치는 것은 세지 않음). 두 곳이 다 덮이면 '가림'.
import {G, makeCanvas} from './boot.mjs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const A = process.argv.slice(2), o = {hand: 'idle', max: '60', q: 'high', fps: '20'}; for (let i = 1; i < A.length; i++) if (A[i].startsWith('--')) { const k = A[i].slice(2); o[k] = A[i + 1] === undefined || A[i + 1].startsWith('--') ? '1' : A[++i] }
const imp = p => import(pathToFileURL(path.join(G, p)).href), say = console.log, errs = []; console.info = () => {}; for (const k of ['warn', 'error']) console[k] = (...a) => errs.push(a.map(String).join(' ').slice(0, 200));
const {Kit} = await imp('g2/js/world/kit/kit.js'), {createMission} = await imp('g2/js/mission.js'), {MISSIONS} = await imp('g2/js/data/missions.js');
let cards = []; const grow0 = Kit.prototype.grow; Kit.prototype.grow = function (F, opt) { const r = grow0.call(this, F, opt); for (const L of F.L) if (L[5] > .55) cards.push(L); return r };   // 눈길을 비운 뒤(clearView)에 남은 것만 센다
for (const id of A[0].split(',')) {
  const def = MISSIONS.find(m => m.id === id || m.battle === id); if (!def) { say('임무 없음', id); continue } cards = [];
  const D = {...def, env: {...def.env, variant: {seed: def.seed || 7, ...def.env.variant}}, supports: []}, m = await createMission({canvas: makeCanvas(), mission: D, viewport: {w: 195, h: 422, dpr: 1}, input: false, parts: {env: true, vehicles: true, fx: false, view: false, chars: false}, loadout: {rifle: 'm1903a4', parts: {}, support: []}, settings: {quality: o.q, seed: 1, renderScale: 1, bulletcam: 'off'}});
  const e = [m.player.pos.x, m.player.pos.y, m.player.pos.z], N = 720, B = Array.from({length: N}, () => []);
  for (const L of cards) { const dx = L[0] - e[0], dz = L[2] - e[2], d = Math.hypot(dx, dz); if (d < 2) continue; const a = Math.atan2(dx, -dz), h = Math.atan2(L[4] * .5, d), i0 = Math.floor((a - h + Math.PI) / (2 * Math.PI) * N), i1 = Math.floor((a + h + Math.PI) / (2 * Math.PI) * N); for (let i = i0; i <= i1; i++) B[(i + N) % N].push([L, d]) }
  // 잎이 점 p 로 가는 눈길을 덮나: 그림판의 거리를 돌려준다(없으면 0)
  const veil = p => { const dx = p[0] - e[0], dz = p[2] - e[2], L = Math.hypot(dx, dz) || 1, ux = dx / L, uz = dz / L, s = (p[1] - e[1]) / L; let best = 0; for (const [c, d] of B[Math.floor((Math.atan2(dx, -dz) + Math.PI) / (2 * Math.PI) * N) % N]) { if (d > L - .35 || d < 3) continue; const u = ((c[0] - e[0]) * uz - (c[2] - e[2]) * ux) / (c[4] * .5), v = (e[1] + s * d - c[1]) / c[5]; if (v < 0 || v > 1) continue; const big = c[5] > 2.4, cy = big ? .62 : .42, hy = big ? .36 : .46; if ((u / .78) ** 2 + ((v - cy) / hy) ** 2 < 1 && d > best) best = d } return best };
  m.manual = true; m.autoplay(true, o.hand); m.start(); const FPS = +o.fps, W = new Map(); let k = 0, all = 0, hid = 0;
  while (m.phase !== 'end' && m.fightT < +o.max && m.rt < +o.max + 30) {
    m.advance(1 / FPS); if (++k % (FPS / 2) || m.phase === 'intro') continue;
    for (const a of m.actors) { if (a.side !== 'enemy' || !a.alive || a.safe || a.gone || a.seat || a.def.marked === false) continue; a.real = true; if (!m.seen(a, e)) continue; const H = a.flat ? [.34, .2] : a.low ? [.85, .5] : [1.55, 1.05], y = a.pos.y + (a.dy || 0), q = H.map(h => veil([a.pos.x, y + h, a.pos.z])), c = q[0] && q[1]; all++; if (c) hid++; let w = W.get(a.id); if (!w) W.set(a.id, w = {id: a.id, sp: a.special, n: 0, c: 0, at: null, d: 0}); w.n++; if (c) { w.c++; if (!w.at) { w.at = [a.pos.x, a.pos.z].map(v => v.toFixed(0)).join(); w.d = Math.hypot(a.pos.x - e[0], a.pos.z - e[2]).toFixed(0) + 'm, 잎 ' + q[1].toFixed(0) + 'm' } } }
    if (k % 100 === 0) await 0;
  }
  const L = [...W.values()].filter(w => w.c).sort((a, b) => (b.sp ? 1 : 0) - (a.sp ? 1 : 0) || b.c - a.c);
  say(def.id, def.battle, '그림판 ' + cards.length, '보이는 적 ' + all + '번 가운데 잎에 가림 ' + hid + ' (' + Math.round(hid * 100 / Math.max(1, all)) + '%)'); if (o.who) for (const w of L.slice(0, 9)) say('    ' + (w.sp ? '[특별] ' : '') + w.id + ' ' + Math.round(w.c * 100 / w.n) + '% (' + w.c + '/' + w.n + ')  처음 가린 곳 ' + w.at + ' (' + w.d + ')'); m.destroy?.();
}
if (errs.length) say('콘솔', errs.length, [...new Set(errs)].slice(0, 3).join(' / ')); say('기억 ' + Math.round(process.memoryUsage().rss / 1048576) + 'MB'); process.exit(0);
