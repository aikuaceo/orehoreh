// 「방어선」 끝없는 방어를 처음부터 끝까지 한 번(브라우저 없이, 30초 안쪽): 고르기 → 시작 → 물결 → 무너짐 → 기록과 보상 → 지도
//   node test/g1_endless.mjs [전투 bulmo]
import {boot, errors} from '../art/g1ui/tools/dom.mjs'; import {G1} from '../art/g1lead/hook.mjs';
const id = process.argv[2] || 'chuncheon', t0 = Date.now(), {app, G, wait, $, $$, press, btnBy, text} = await boot({query: 'nofx&seed=1&q=low'}), bad = [];
const say = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(1) + '초', ...a); say('켜짐');
const until = async (f, ms = 20000) => { const a = Date.now(); while (Date.now() - a < ms) { let v; try { v = f(); } catch {} if (v) return v; await wait(10); } return null; };
{ // 마흔다섯 싸움터 모두: 스물네 물결의 병종과 들어오는 자리가 있는지
  const {endlessStage} = await import(new URL('ui/endless.js', G1)), {TYPES} = await import(new URL('data/units.js', G1)); let n = 0; for (const b of app.camp.battles) { const st = endlessStage(app, b); for (let k = 1; k < 25; k++) for (const q of [st.nextWave(k)].flat()) { n++; for (const u in q.units) if (!TYPES[u]) bad.push(`${b.id} 물결 ${k}: 모르는 병종 ${u}`); if (!(q.from?.length === 2 && q.from.every(Number.isFinite))) bad.push(`${b.id} 물결 ${k}: 들어오는 자리 없음 ${q.from}`); } } say('싸움터 45곳 × 물결 24, 무리', n); }
G.unlock(app.camp.byId(id).order + 4); for (const u in app.save.d.sol) app.save.d.sol[u].lv = 1; app.save.d.eq = app.save.d.eq.map(q => q.map(() => 1)); const tr0 = app.save.d.res.train;
await G.goto('endless'); await until(() => app.cur?.name === 'endless' && !app.busy); const c = $$('.eblist button').find(b => b.textContent.includes(app.camp.byId(id).short)); if (!c) bad.push('싸움터 단추 없음'); else press(c); press(btnBy('시작')); say('시작을 누름', app.cur?.name);
if (!await until(() => app.cur?.name === 'battle' && !app.busy, 60000)) bad.push('전투가 안 열림'); else {
  if (!await until(() => app.cur.battle.state?.phase === 'fight', 8000)) { for (let i = 0; i < 40 && app.cur.battle.state?.phase !== 'fight'; i++) { app.cur.step(.2, false); await wait(2); } } const S = () => app.cur?.battle?.state; if (S()?.phase !== 'fight') bad.push('싸움이 시작되지 않음 ' + S()?.phase);
  say('싸움', S()?.phase); app.cur.autoplay?.(true); let top = 0, t = 0, peak = 0; const w = app.cur.battle.world;
  while (app.cur?.name === 'battle' && S()?.phase === 'fight' && Date.now() - t0 < 420000) { for (let i = 0; i < 30 && S()?.phase === 'fight'; i++) app.cur.step(1 / 30, false); t = S()?.t || t; top = Math.max(top, w.waveNo || 0); peak = Math.max(peak, w.liveN[1]); await wait(0); }
  console.log(`${id}: ${Math.round(t)}초, ${top}번째 물결까지, 한꺼번에 적 ${peak}명, 끝 ${S()?.phase}`); if (S()?.phase === 'fight') { console.log('시간이 다 되어 스스로 무너뜨림'); G.lose(); }
  if (!await until(() => { if (app.cur?.name === 'battle') app.cur.step?.(.1, false); return app.cur?.name === 'endless' && !app.busy; }, 20000)) bad.push('끝난 뒤 고르는 화면으로 돌아오지 않음 ' + app.cur?.name); else { await wait(700); const s = $('.einfo')?.textContent || ''; console.log(s.slice(0, 160)); if (!/번째 물결까지 막았습니다/.test(s)) bad.push('마친 물결 글이 없음'); if (app.save.d.res.train <= tr0) bad.push('훈련 점수가 늘지 않음'); if (Object.keys(app.save.d.prog).some(k => k.startsWith('endless'))) bad.push('줄거리 진행에 섞임'); }
}
for (const e of errors) if (!/WebGL|AudioContext|그림을 못|배치 땅/.test(e)) bad.push(e.slice(0, 300)); for (const x of bad) console.log('문제', x); console.log(`문제 ${bad.length}개, ${((Date.now() - t0) / 1000).toFixed(0)}초`); process.exit(bad.length ? 1 : 0);
