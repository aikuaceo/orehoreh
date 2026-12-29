// 저격수(게임 2) 임무를 브라우저 없이 끝까지 돌린다. 엔진·물리·장소·탈것은 진짜, 그림·소리·병사 모형·효과는 빈 대역이다.
//   test/calc node --max-old-space-size=900 test/g2_sim/sim.mjs <임무 id 또는 전투 id,…|all> [--hand good,poor,idle] [--seed 1,2] [--fps 30] [--max 200] [--log 1] [--json 파일] [--chars 1]
//   good 잘하는 손(이겨야 한다. 60~125초)  poor 서툰 손  idle 아무것도 하지 않음(져야 한다. 처음 두 임무와 마지막 임무만 빼고)
//   --who 1 누가 어디에 서고 어떻게 되었는지  --log 1 일어난 일  --god 1 참매가 다치지 않음  --chars 1 진짜 병사의 뼈대로(느리다)
// 판정에는 결과뿐 아니라 '지켜 낸 사람 0명'(이긴 판), 숫자가 깨진 자리(NaN), 땅속에 선 사람, 콘솔 오류도 넣는다.
import {G, makeCanvas} from './boot.mjs'; import path from 'node:path'; import fs from 'node:fs'; import {pathToFileURL} from 'node:url';
// 일꾼(art/g2lead/worker.mjs)이 넘긴 '$ 명령' 줄은 그 명령을 그대로 돌린다(셈 줄 한 자리를 차례로 쓰려고)
if (process.argv[2] === '$') { const {spawnSync} = await import('node:child_process'), v = process.argv.slice(3), q = v.indexOf('--quiet'), c = q < 0 ? v : v.slice(0, q); process.exit(spawnSync(c[0], c.slice(1), {cwd: G, stdio: 'inherit'}).status ?? 1) }
const A = process.argv.slice(2), o = {hand: 'good', seed: '1', diff: 'normal', max: '220', q: 'low', fps: '30'};
for (let i = 1; i < A.length; i++) if (A[i].startsWith('--')) { const k = A[i].slice(2); o[k] = A[i + 1] === undefined || A[i + 1].startsWith('--') ? '1' : A[++i] }
const say = console.log, errs = [];
for (const k of ['info', 'warn', 'error']) console[k] = (...a) => { const t = a.map(x => x?.stack ? x.stack.slice(0, 600) : String(x)).join(' '); if (k !== 'info') errs.push(k + ' ' + t); if (o.log === '2') say('  [' + k + ']', t.slice(0, 240)) };
const imp = p => import(pathToFileURL(path.join(G, p)).href);
const {createMission} = await imp('g2/js/mission.js'), {MISSIONS} = await imp('g2/js/data/missions.js'), {supportsFor} = await imp('g2/js/data/growth.js');
const find = id => MISSIONS.find(m => m.id === id || m.battle === id), list = A[0] === 'all' || !A[0] ? MISSIONS.map(m => m.id) : A[0].split(',');
const parts = {env: true, vehicles: true, fx: false, view: false, chars: !!o.chars}, res = [];
const pad = (s, n) => { s = String(s); let w = 0; for (const c of s) w += c > '\u2000' ? 2 : 1; return s + ' '.repeat(Math.max(1, n - w)) }, bad3 = p => !Number.isFinite(p.x + p.y + p.z);
if (!o.quiet) say(pad('임무', 22) + pad('손', 6) + pad('끝', 8) + pad('별', 4) + pad('시간', 7) + pad('명중', 9) + pad('막은', 6) + pad('체력', 6) + pad('지킴', 7) + pad('판정', 12) + '목표');
for (const id of list) for (const seed of o.seed.split(',')) for (const hand of o.hand.split(',')) {
  const def = find(id); if (!def) { say('임무 없음', id); continue }
  const e0 = errs.length, t0 = performance.now();
  const D = {...def, env: {...def.env, variant: {seed: def.seed || 7, ...def.env.variant}}, supports: supportsFor(def.supports || [{id: 'mortar', left: 1}], {})};
  const m = await createMission({canvas: makeCanvas(), mission: D, viewport: {w: 195, h: 422, dpr: 1}, input: false, parts, loadout: {rifle: o.rifle || 'm1903a4', parts: {}, support: []}, settings: {difficulty: o.diff, ease: +o.ease || 0, quality: o.q, seed: +seed, renderScale: 1, bulletcam: 'off'}}), t1 = performance.now();
  if (o.god) m.auto.god = true;
  const log = [], odd = new Set(), who = new Map(); m.on('*', (n, d) => { if (n !== 'tick') log.push([+(m.fightT || 0).toFixed(1), n, d]) });
  m.manual = true; m.autoplay(true, hand); m.start();
  const FPS = +o.fps; let k = 0, foes = 0, sec = 0, seenSec = 0, gap = 0, gapMax = 0, gapAt = 0;
  while (m.phase !== 'end' && m.rt < +o.max) {
    m.advance(1 / FPS); if (++k % FPS === 0 && m.phase !== 'intro') {
      const F = m.actors.filter(a => a.side === 'enemy' && a.alive && !a.safe && !a.gone), V = m.vehicles.list.some(v => v.side === 'enemy' && !v.dead && !v.gone && !v.bailed);
      sec++; foes += F.length; if (F.length || V) { seenSec++; gap = 0 } else if (++gap > gapMax) { gapMax = gap; gapAt = m.fightT }
      for (const a of m.actors) { if (bad3(a.pos)) odd.add('자리 NaN ' + a.id); else if (!a.seat && a.alive && a.y0 == null && !a.path && !a.cover && !a.fixedY) { const y = m.env.heightAt(a.pos.x, a.pos.z); if (a.pos.y < y - 1.6 && m.waterAt(a.pos.x, a.pos.z) == null) odd.add('땅속 ' + a.id + ' ' + (y - a.pos.y).toFixed(1) + 'm') } }
      for (const v of m.vehicles.list) if (bad3(v.pos)) odd.add('탈것 NaN ' + v.id);
      if (bad3(m.player.pos) || !Number.isFinite(m.player.yaw + m.player.pitch)) odd.add('참매 NaN');
    }
    if (o.who && k % 15 === 0) for (const a of m.actors) { if (a.seat) continue; let w = who.get(a.id + a.side); if (!w) who.set(a.id + a.side, w = {id: a.id, side: a.side, t0: m.fightT, p0: a.pos.toArray(), n: 0, vis: 0}); if (a.alive && !a.gone) { w.p1 = a.pos.toArray(); w.t1 = m.fightT; w.n++; if (m.seen(a, m.player.pos.toArray())) w.vis++ } else w.end ??= a.alive ? '떠남' : '쓰러짐' }
    if (k % 30 === 0) await 0;
  }
  const e = m.endInfo || {}, T = m.tally, hits = log.filter(x => x[1] === 'hit'), dist = hits.map(x => x[2]?.dist).filter(Boolean), t = m.fightT, j = [];
  if (e.win == null) j.push('막힘'); else if (hand === 'good') { if (!e.win) j.push('짐'); else if (t < 60) j.push('짧음'); else if (t > 125) j.push('긺') } else if (hand === 'idle' && e.win && !def.noFire && !def.noFail) j.push('이김');
  if (e.win && !(e.saved > 0) && !/[1-9]/.test(e.savedText || '')) j.push('0명'); if (odd.size) j.push('자리'); if (errs.length > e0) j.push('오류'); if (!j.length) j.push('ok');
  const r = {id: def.id, battle: def.battle, hand, seed: +seed, win: e.win, stars: e.stars, why: e.why, t: +t.toFixed(1), hits: e.hits ?? T.hits, shots: T.shots, downs: T.downs, min: Math.round(T.minHealth ?? 100), saved: e.saved, text: [e.savedLabel, e.savedText].join(' ').trim(), j: j.join('+'), foes: +(foes / Math.max(1, sec)).toFixed(1), gapMax, gapAt: Math.round(gapAt), first: hits[0]?.[0], dist: dist.length ? [Math.min(...dist), Math.round(dist.reduce((a, b) => a + b, 0) / dist.length), Math.max(...dist)] : [], obj: m.script.obj.map(x => x.id + ' ' + x.n + '/' + x.of + (x.done ? '*' : '') + (x.fail ? '!' : '') + (x.main ? '' : '덤')).join('  '), env: m.env.id, build: Math.round(t1 - t0), run: Math.round(performance.now() - t1), odd: [...odd], notes: m.notes, errs: errs.slice(e0)}; res.push(r);
  say(pad(r.id + ' ' + r.battle, 22) + pad(hand + seed, 6) + pad(r.win == null ? '-' : r.win ? '완수' : '물러남', 8) + pad(r.stars ?? '-', 4) + pad(r.t.toFixed(0) + '초', 7) + pad(r.hits + '/' + r.shots, 9) + pad(r.downs, 6) + pad(r.min, 6) + pad(r.saved ?? '-', 7) + pad(r.j, 12) + r.obj + (r.why ? '  (' + r.why + ')' : '') + `  | ${r.text} | 첫 명중 ${r.first ?? '-'}초 거리 ${r.dist.join('/')} 적 평균 ${r.foes} 빈 시간 ${gapMax}초(${r.gapAt}) 짓기 ${r.build} 돌리기 ${r.run}ms ${r.env}`);
  for (const l of [...odd].slice(0, 6)) say('    ! ' + l); for (const l of m.notes) say('    · ' + l); for (const l of [...new Set(errs.slice(e0))].slice(0, 5)) say('    [콘솔] ' + l.slice(0, 400));
  if (o.who) for (const w of who.values()) if (o.who === '1' || w.side === o.who || w.id.startsWith(o.who)) say('    ' + pad(w.side, 6) + pad(w.id, 12) + `${w.t0.toFixed(0)}~${(w.t1 ?? w.t0).toFixed(0)}초 [${w.p0.map(v => v.toFixed(0))}] → [${(w.p1 || w.p0).map(v => v.toFixed(0))}] 보임 ${Math.round(100 * w.vis / Math.max(1, w.n))}% ${w.end || ''}`);
  if (o.log) for (const x of log) if (o.log === '3' || !['bark', 'view', 'shot', 'objective', 'supportReady', 'reloaded', 'reload'].includes(x[1])) say('    ' + x[0] + ' ' + x[1] + ' ' + JSON.stringify(x[2] || {}, (k, v) => typeof v === 'number' ? +v.toFixed(2) : v).slice(0, +(o.wide || 190)));
  if (o.json) fs.appendFileSync(o.json, JSON.stringify(r) + '\n');
  try { m.destroy?.() } catch (x) { say('    [치우기] ' + x.message) }
}
if (!o.quiet) say('기대와 다른 판 ' + res.filter(r => r.j !== 'ok').length + ' / ' + res.length + ', 콘솔 ' + errs.length); process.exit(0);
