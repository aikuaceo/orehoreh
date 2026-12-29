#!/usr/bin/env node
// 전투를 화면 없이 여러 번 돌려 균형을 재는 도구.
//   node tools/g1/sim_run.mjs chuncheon                    한 전투, 씨앗 6개, 네 가지 지휘 방식
//   node tools/g1/sim_run.mjs all --n 4 --bot bot          모든 전투
//   --set power=.7,crowd=1.3 (판의 숫자 칸을 잠깐 바꿔 재 보기)
//   --v 는 5초마다 상황을 적는다
//   --bot bot,attack,defend,none  bot=자동 지휘 · attack=내내 공격 모드 · defend=내내 방어 모드 · none=기술도 쓰지 않음
//   화면안적 = 자동 카메라(844x390) 안에 보이는 적의 평균. 목표: 평균 25, 가장 많을 때 40, 8명 아래인 때 20% 아래.
//   --army save|fit (진짜 저장에서 나오는 부대: 기본 부관 | 자동 편성)
//   --n 6 (씨앗 수) --seed 1 (첫 씨앗) --diff easy|normal|hard --lv 12 (우리 레벨) --skills charge,barrage,aid,rally --v (10초마다 상황) --json
import {World, S, DT} from '../../g1/js/sim/world.js';
import {STAGES, stageOf} from '../../g1/js/data/stages.js';
import {defaultArmy} from '../../g1/js/data/units.js';
import {Camera} from '../../g1/js/render/camera.js';

const isMain = !!process.argv[1] && import.meta.url.endsWith('/' + process.argv[1].split('/').pop()), A = isMain ? process.argv.slice(2) : [], opt = {n: '6', seed: '1', bot: 'bot,attack,defend', diff: 'normal'}, ids = []; for (let i = 0; i < A.length; i++) if (A[i].startsWith('--')) { const k = A[i].slice(2); opt[k] = A[i + 1] === undefined || A[i + 1].startsWith('--') ? true : A[++i]; } else ids.push(A[i]);
const list = !isMain ? [] : !ids.length || ids.includes('all') ? STAGES : ids.map(id => { const s = stageOf(id); if (!s) { console.error('모르는 전투', id); process.exit(1); } return s; });
if (opt.set) for (let i = 0; i < list.length; i++) { list[i] = {...list[i]}; for (const kv of String(opt.set).split(',')) { const [k, v] = kv.split('='); list[i][k] = v === 'true' ? true : v === 'false' ? false : isNaN(+v) ? v : +v; } }
const DEF = ['charge', 'barrage', 'aid', 'rally'];

export function armyFor(st, lv, skills) { const w0 = {id: st.id, order: st.order}, n = w0.order || +String(st.id).replace(/\D+/g, '').slice(-2) || 1, eq = Math.floor(n / 6), level = lv || st.level || Math.max(1, Math.round(1 + (n - 1) * .72)), mods = {hp: 1 + .035 * eq, dmg: 1 + .04 * eq, def: 1 + .03 * eq, speed: 1 + .01 * eq, sight: 1 + .02 * eq}; const a = defaultArmy({level, leaders: skills && skills.map((id, i) => ({uid: 'L' + i, name: '지휘관 ' + (i + 1), skill: {id, level: Math.min(10, 1 + (n / 6 | 0))}}))}); for (const q of a.squads) for (const s of q.soldiers) s.mods = mods; for (const l of a.leaders) l.mods = mods; return a; }

// 진짜 저장에서 나오는 부대: --army save(손대지 않은 기본 부관) · --army fit(자동 편성을 누른 부대). 레벨과 장비는 그 전투쯤의 표준
export async function saveArmy(st, how) {
  // 원본 폴더에는 g1/shared 가 없다(묶을 때 생긴다) → 그 자리를 games/shared 로 돌려 준다
  const {registerHooks} = await import('node:module'), {existsSync} = await import('node:fs'); if (!existsSync(new URL('../../g1/shared/save.js', import.meta.url))) registerHooks?.({resolve: (q, c, next) => next(/\.\.\/\.\.\/shared\//.test(q) ? new URL('../../shared/' + q.split('/shared/')[1], import.meta.url).href : q, c)});
  globalThis.localStorage ||= {m: {}, getItem(k) { return this.m[k] ?? null; }, setItem(k, v) { this.m[k] = String(v); }, removeItem(k) { delete this.m[k]; }}; const {Profile} = await import('../../g1/js/ui/profile.js'), n = +String(st.id).slice(-2), p = new Profile(); p.reset(); p.fastForward(STAGES.map(s => ({id: s.battle, order: +String(s.id).slice(-2)})), n); if (how === 'fit') { p.fitLead(st.botSkills); p.setPreset(p.fitPreset(st)); } return p.army({winter: st.map?.season === 'winter', battle: {id: st.battle, order: n}, has: () => true});
}
export function run(st, seed, bot, o = {}) {
  const w = new World({stage: st, army: o.army ? structuredClone(o.army) : armyFor(st, o.lv, o.skills), seed, difficulty: o.diff || 'normal', autoMove: bot === 'bot', autoSkill: bot !== 'none'}); w.start(); if (bot === 'attack') w.setMode(null, 'attack', true); if (bot === 'defend' || bot === 'none') w.setMode(null, 'defend', true);
  const v = {cam: {x: w.cam.x, y: w.cam.y, zoom: 1}, W: 844, H: 390, q1: 1, S: 1, dpr: 1, rs: 1, w}, cam = new Camera(v, w); cam.aim(); cam.c.x = cam.fx; cam.c.y = cam.fy; cam.bound(); let seen = 0, see = 0, seeN = 0, seeMax = 0, few = 0, met = false;
  let tir = 0, tirN = 0, ev = w.evN, melee = 0, boom = 0, air = 0, contact = 0, foe = 0, cn = 0, worst = 0, ms = 0, peak = 0, quiet = 0, qrun = 0, qmax = 0, act = 0; const max = 30 * ((st.time || 240) + 30), t00 = performance.now();
  for (let i = 0; i < max && !(w.over && w.endT > .5); i++) {
    const a = performance.now(); w.step(); const d = performance.now() - a; ms += d; if (i > 60) worst = Math.max(worst, d); if (bot === 'attack' && i % 30 === 0) for (const g of w.groups) if (g.side === 0 && !g.ally && g.mode !== 'attack' && g.kind !== 'convoy') w.setMode([g], 'attack', true); if (i % 30 === 0) for (const g of w.groups) if (g.side === 0 && !g.ally && g.n && g.kind !== 'convoy') { tirN++; tir += g.tired || 0; } while (ev < w.evN) { const e = w.ev[ev++ & (w.ev.length - 1)]; if (e.k === 'melee') { melee++; act++; } else if (e.k === 'boom') { boom++; act++; } else if (e.k === 'land') air++; else if (e.k === 'hit') act++; } w.outq.length = 0; cam.update(DT);
    if (i % 15 === 0) { let c = 0; for (let k = 0; k < w.liveN[1]; k++) { const u = w.live[1][k]; for (let j = 0; j < w.liveN[0]; j++) { const v = w.live[0][j], dx = u.x - v.x, dy = u.y - v.y; if (dx * dx + dy * dy < 6400) { c++; break; } } } { let q = 0; const z = cam.c.zoom, hw = 422 / z, hh = 195 / z; for (let k = 0; k < w.liveN[1]; k++) { const u = w.live[1][k]; if (Math.abs(u.x - cam.c.x) < hw && Math.abs(u.y - 14 - cam.c.y) < hh) q++; } seen = q; if (q >= 8) met = true; if (met && !w.over) { see += q; seeN++; if (q < 8) few++; } seeMax = Math.max(seeMax, q); } contact += c; foe += w.liveN[1]; peak = Math.max(peak, w.liveN[1]); cn++; if (act < 2) { quiet++; qrun++; qmax = Math.max(qmax, qrun); } else qrun = 0; act = 0; }
    if (o.v && i % 150 === 0) console.log(`  ${w.t.toFixed(0).padStart(4)}s 화면안적 ${seen} 우리 ${w.aliveOurs()} 부상 ${w.woundN} 적 ${w.liveN[1]} 쓰러뜨림 ${w.stat.kills} | ` + w.groups.filter(g => g.side === 0 && g.n).map(g => `${g.name}:${g.mode[0]}${g.moving ? 'm' : ''}${g.n}${g.bot ? '(' + g.bot.st + ')' : ''}@${g.cx / 32 | 0},${g.cy / 32 | 0}`).join(' ') + ' | ' + w.groups.filter(g => g.side === 1 && g.n).map(g => `${g.order}${g.aggr}${g.moving ? 'm' : ''}${g.n}@${g.cx / 32 | 0},${g.cy / 32 | 0}`).join(' ') + ' | ' + w.obj.map(q => `${q.id}:${q.progress ? q.progress.join('/') : ''}${q.danger ? ' 위험' + q.danger.toFixed(1) : ''}${q.done ? ' 됨' : ''}`).join(' '));
  }
  const m = w.t / 60; return {win: w.win, stars: w.stars, t: w.t, ratio: w.ratio ?? 0, lost: w.stat.lost, kills: w.stat.kills, total: w.total, why: w.why, melee: melee / m, boom: boom / m, air: air / m, contact: contact / cn, foe: foe / cn, peak, quiet: quiet / cn, qmax: qmax / 2, ms: ms / w.tick, worst, casts: w.stat.casts, saved: w.saved, see: see / (seeN || 1), seeMax, few: few / (seeN || 1), obj: w.obj.map(q => q.id + (q.done ? '+' : q.fail ? 'x' : '-')).join(' ') + ' 지침' + (tir / (tirN || 1)).toFixed(2)};
}

if (isMain) {
  const avg = (R, k) => R.reduce((a, r) => a + r[k], 0) / R.length, f = (v, d = 0, w = 5) => v.toFixed(d).padStart(w); const out = []; console.log('전투          지휘     이김  별(평균)  시간  생존  잃음  쓰러뜨림/전체  맞붙음 최대적  화면안적(최대,빈때%)  총검/분 폭발/분 날림/분  조용%(최장)  ms/걸음(최악)  끝난 까닭');
  for (const st of list) for (const bot of String(opt.bot).split(',')) { const R = [], army = opt.army ? await saveArmy(st, opt.army) : null; for (let i = 0; i < +opt.n; i++) { if (opt.v) console.log(`== ${st.battle} ${bot} 씨앗 ${+opt.seed + i}`); R.push(run(st, +opt.seed + i, bot, {diff: opt.diff, lv: +opt.lv || 0, v: opt.v, army, skills: opt.skills ? String(opt.skills).split(',') : st.botSkills || DEF})); }
    const why = {}; for (const r of R) why[r.why] = (why[r.why] || 0) + 1; console.log(`${st.battle.padEnd(13)} ${bot.padEnd(7)} ${f(avg(R, 'win') * 100, 0, 4)}% ${f(avg(R, 'stars'), 1, 5)} [${R.map(r => r.stars).join('')}] ${f(avg(R, 't'), 0, 4)}s ${f(avg(R, 'ratio') * 100, 0, 4)}% ${f(avg(R, 'lost'), 0, 4)} ${f(avg(R, 'kills'), 0, 6)}/${f(avg(R, 'total'), 0, 0)}   ${f(avg(R, 'contact'), 1)} ${f(avg(R, 'peak'), 0)}  ${f(avg(R, 'see'), 0, 4)}(${avg(R, 'seeMax').toFixed(0)},${(avg(R, 'few') * 100).toFixed(0)}%)  ${f(avg(R, 'melee'), 0, 6)} ${f(avg(R, 'boom'), 0, 6)} ${f(avg(R, 'air'), 0, 6)}   ${f(avg(R, 'quiet') * 100, 0, 4)}(${avg(R, 'qmax').toFixed(0)}s)  ${f(avg(R, 'ms'), 2)}(${Math.max(...R.map(r => r.worst)).toFixed(0)})  ${Object.entries(why).map(q => q.join(':')).join(' ')}  ${R[0].obj}${R[0].saved.of ? ' 구함 ' + avg(R.map(r => ({n: r.saved.n})), 'n').toFixed(1) + '/' + R[0].saved.of : ''}`); if (opt.json) out.push({battle: st.battle, bot, runs: R}); }
  if (opt.json) console.log(JSON.stringify(out));
}
