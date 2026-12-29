// 45개 전투를 진짜 브라우저에서 진짜 화면 순서대로 돌린다: 작전 카드 → 이야기 → 전투(혼자 두기로 끝까지) → 결과 → 기록 → 지도
//   node test/g1_war.mjs [시작=1] [끝=45] [--per 2] [--dir 묶은 폴더] [--shot 60] [--only id,id] [--out 폴더]
//   여러 번의 짧은 브라우저 실행으로 나누고(한 번에 --per 개), 메모리 부족으로 끊긴 묶음은 세 번까지 다시 한다. 결과 표는 <out>/table.txt, 자료는 <out>/results.json
//   게임 폴더를 고치는 동안에도 결과가 섞이지 않도록 먼저 assemble 로 묶은 사본에서 돈다.
// 같은 파일이 test/pub.mjs 의 순서(--do)로도 쓰인다. 묶음은 환경 변수 G1WAR 에 적는다.
import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url'; import {spawn, spawnSync} from 'child_process';
const ME = fileURLToPath(import.meta.url), ROOT = path.resolve(path.dirname(ME), '..');

// ───────────── 브라우저 안에서 도는 부분
export default async ({page, shot, ev, sleep, log}) => {
  const ids = process.env.G1WAR.split(','), shotAt = +process.env.G1WAR_SHOT || 0;
  page.on('console', m => { if (m.type() === 'warning' && !/GL Driver|GPU stall|WebGL/.test(m.text())) log('[warn]', m.text().slice(0, 300)); });
  const init = () => ev(() => {
    const G = window.__game, app = G.app, W = window.__war = {}, wait = ms => new Promise(r => setTimeout(r, ms));
    const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
    const press = e => { if (typeof e === 'string') e = $(e); if (!e) return false; const r = e.getBoundingClientRect(), o = {bubbles: true, cancelable: true, clientX: r.x + r.width / 2, clientY: r.y + r.height / 2, pointerId: 1, isPrimary: true}; e.dispatchEvent(new PointerEvent('pointerdown', o)); e.dispatchEvent(new PointerEvent('pointerup', o)); e.dispatchEvent(new MouseEvent('click', o)); return true; };
    const until = async (f, ms = 20000, step = 25) => { const t0 = performance.now(); while (performance.now() - t0 < ms) { let v; try { v = f(); } catch {} if (v) return v; await wait(step); } return null; };
    const btnBy = t => $$('button').filter(vis).find(b => b.textContent.replace(/\s+/g, ' ').includes(t)), at = (n, ms) => until(() => app.cur?.name === n && !app.busy, ms || 40000), S = () => app.cur?.battle?.state;
    // 이야기는 한 줄씩 눌러 끝까지 본다
    const talk = async first => { if (!await until(() => app.cur?.player || (first > 5000 && S()?.phase === 'fight'), first) || !app.cur?.player) return 0; let n = 0; while (app.cur?.player && n < 260) { const el = app.cur.player.el; press(el.querySelector('.sbx') || el); app.cur.step?.(.4, false); n++; await wait(4); } return n; };
    Object.assign(W, {wait, press, until, btnBy, at, talk, S, $, $$, vis});
    // 카드 → 작전 시작 → 앞 이야기 → 싸움
    W.open = async (id, order) => {
      const o = {id, order, bad: []}, bad = w => o.bad.push(w); W.o = o; const T0 = performance.now(); G.unlock(order); app.auto = true;
      await G.goto('brief:' + id); if (!await at('map')) { bad('지도가 안 열림'); return o; } const go = await until(() => btnBy('작전 시작') || btnBy('다시 싸우기'), 8000); if (!go) { bad('작전 시작 단추 없음'); return o; }
      const T1 = performance.now(); press(go); if (!await until(() => app.cur?.name === 'battle' && !app.busy, 90000)) { bad('전투가 안 열림'); return o; }
      o.load = Math.round(performance.now() - T1); if (!app.cur.battle.world) bad('엔진 대신 간이 전투가 떴음'); window.__hold?.(1); o.pre = await talk(30000);   /* 붐비는 기계에서는 이야기가 6초 뒤에야 뜨기도 한다 */
      if (!await until(() => S()?.phase === 'fight', 8000)) bad('싸움이 시작되지 않음 ' + S()?.phase); o.obj = S().objectives.map(q => q.text).join(' / '); o.max = {draws: 0, sprites: 0, step: 0}; o.mid = 0; o.t0 = T0; return o;
    };
    // 혼자 두고 게임 시간 until 초까지. 실제 시간 budget 초가 지나면 돌아온다
    W.run = async (to, budget = 8) => {
      window.__hold?.(1); const o = W.o, T0 = performance.now(); let k = 0; if (!app.auto || !app.cur.hud?.autoOn?.()) app.cur.autoplay(true);
      while (S()?.phase === 'fight' && S().t < to && performance.now() - T0 < budget * 1000) { const a = performance.now(); for (let i = 0; i < 20 && !app.cur.player && S()?.phase === 'fight'; i++) app.cur.step(1 / 30, false); if (app.cur.player || k % 4 === 0) await wait(0); if (app.cur.player) o.mid += await talk(300); o.peak = Math.max(o.peak || 0, S()?.enemy?.alive || 0); if (++k % 24 === 0) { app.cur.step(1 / 30, true); const q = app.cur.battle.stats(); o.max.draws = Math.max(o.max.draws, q.drawCalls || 0); o.max.sprites = Math.max(o.max.sprites, q.sprites || 0); o.max.step = Math.max(o.max.step, q.simMs || 0); } }
      const s = S(); o.t = Math.round(s?.t || 0); return {t: o.t, phase: s?.phase, ours: s?.squads?.reduce((a, q) => a + q.alive, 0), enemy: s?.enemy?.alive, ms: Math.round(performance.now() - T0)};
    };
    W.look = async n => { window.__hold?.(1); for (let i = 0; i < n; i++) { app.cur.step?.(1 / 30, true); if (i % 4 === 0) await wait(0); } };
    // 끝 → 뒤 이야기 → 결과 → 기록 → 지도
    W.end = async () => {
      const o = W.o, bad = w => o.bad.push(w); let n = 0; while (app.cur?.name === 'battle' && !app.cur.player && n++ < 400) { app.cur.step(1 / 20, false); await wait(5); } window.__hold?.(0); o.post = (o.post || 0) + await talk(1500);
      if (!await at('result', 30000)) { bad('결과가 안 뜸 ' + app.cur?.name); return o; } const r = app.cur.params.r || {}; o.win ??= !!r.win; o.bot ??= r.win ? '이김' : '짐'; o.time ??= Math.round(r.time || o.t || 0); o.stars ??= r.stars; if (!r.win) o.why ??= String(r.why || '') + ' ' + (r.objectives || []).map(q => q.id + (q.done ? '+' : q.fail ? 'x' : '-')).join(' '); o.alive ??= r.kept ? r.kept.home + '/' + r.kept.total : ''; if (r.win) o.kept = ($('.rsheet .rl')?.textContent || '') + ' ' + (r.kept?.place ? r.kept.place[1] : (r.kept?.n > 0 ? r.kept.n + (r.kept.unit || '명') : r.kept?.home + '명'));
      press('.rsheet'); if (!await until(() => $$('.rfoot button').length > 1, 15000)) bad('결과 단추가 안 나옴'); await wait(60); for (let i = 0; i < 4 && $$('.veil button').length; i++) { press($$('.veil button').pop()); await wait(60); }
      const all = $('.scr.rez')?.textContent || ''; if (r.win && /(^|\D)0(명|대|상자|척|짐)/.test($('.rsheet').textContent)) bad('이긴 판에 0명'); if (/null|undefined|NaN|\[object/.test(all)) bad('이상한 글: ' + all.match(/.{12}(null|undefined|NaN|\[object).{12}/)?.[0]); return o;
    };
    W.record = async () => {
      const o = W.o, bad = w => o.bad.push(w), go = await until(() => btnBy('이 전투의 기록'), 6000); if (!go) { bad('기록 단추 없음'); return o; } press(go); o.rec = 0; if (!await until(() => $('.rec'), 15000)) { bad('기록이 안 열림'); return o; }
      const said = {}; for (let k = 0; k < 170 && $('.rec'); k++) { const R = $('.rec'); if (/null|undefined|NaN|\[object/.test(R.textContent) && !said.n) { said.n = 1; bad('기록에 이상한 글'); } const L = $$('.rec button').filter(b => vis(b) && !b.disabled); if (L.some(b => /영상|금액|원/.test(b.textContent)) && /함께|마음/.test(R.textContent)) o.give = 1; const nx = L.find(b => b.getAttribute('aria-label') === '다음 쪽') || L.find(b => /다음으로|마치기|지도로|돌아가기|닫기/.test(b.textContent)) || L.find(b => /다음|넘기|건너뛰기/.test(b.textContent)) || L[L.length - 1]; if (nx) { press(nx); o.rec++; } await wait(140); }
      return o;
    };
    W.home = async () => { const o = W.o; for (let k = 0; k < 60 && app.cur?.name !== 'map'; k++) { if (app.cur?.name === 'ending') { o.ending = 1; for (let i = 0; i < 40; i++) app.cur.frame(.5); } const tx = $('#stage')?.textContent || '', odd = tx.match(/.{0,14}(null|undefined|NaN|\[object).{0,14}/); if (odd && !o.odd) { o.odd = 1; o.bad.push((app.cur?.name || '') + ' 화면에 이상한 글: ' + odd[0]); } const b = $$('.veil button').filter(vis).pop() || btnBy('전황 지도로') || btnBy('전황 지도'); if (b) press(b); await wait(150); } if (!await at('map', 20000)) o.bad.push('지도로 돌아오지 못함: ' + app.cur?.name); await wait(120); o.heap = Math.round((performance.memory?.usedJSHeapSize || 0) / 1048576); o.dom = document.querySelectorAll('*').length; o.ms = Math.round(performance.now() - o.t0); return o; };
  }); await init();
  const list = await ev(() => window.__game.app.camp.battles.map(b => [b.id, b.order]));
  for (const id of ids) {
    const order = list.find(q => q[0] === id)[1]; log('WAR-BEGIN', id); let o = {id, order, bad: []}; try { o = await ev(([a, b]) => __war.open(a, b), [id, order]);
    if (!o.bad.length || o.obj) {
      let s = null, shots = shotAt ? [shotAt] : [], dead = 0, last = -1; for (let k = 0; k < 90; k++) { const to = shots.length ? shots[0] : 999; s = await ev(([t]) => __war.run(t), [to]); if (s.phase !== 'fight') break; if (shots.length && s.t >= shots[0] - 1) { shots.shift(); await ev(() => __war.look(24)); await shot(String(order).padStart(2, '0') + '_' + id); await ev(() => window.__hold?.(1)); } if (s.t === last) dead++; else dead = 0; last = s.t; if (dead > 5) { await ev(() => { __war.o.bad.push('싸움이 멈춤'); __game.win(); }); break; } }
      o = await ev(() => __war.end());
      if (!o.win) { // 졌으면 '다시 싸우기'로 되돌아가 이긴 길도 끝까지 본다
        o = await ev(async () => { const w = __war, b = w.btnBy('다시 싸우기'); if (!b) { w.o.bad.push('다시 싸우기 단추 없음'); return w.o; } w.press(b); await w.wait(100); if (!await w.at('battle', 90000)) { w.o.bad.push('다시 싸우기가 안 열림'); return w.o; } window.__hold?.(1); await w.talk(500); await w.until(() => w.S()?.phase === 'fight', 8000); await w.run(w.S().t + 6, 6); __game.win(); return w.end(); });
      }
      o = await ev(() => __war.record()); o = await ev(() => __war.home());
    }
    } catch (e) { const m = String(e.message || e); if (/crash|closed|Target/i.test(m)) throw e; o = await ev(() => window.__war?.o).catch(() => o) || o; o.bad.push('예외 ' + m.split('\n').slice(0, 4).join(' ').slice(0, 400)); await page.reload(); for (let k = 0; k < 200 && !await ev(() => window.__game?.ready).catch(() => 0); k++) await sleep(200); await init(); }
    delete o.t0; log('WAR ' + JSON.stringify(o));
  }
};

// ───────────── 바깥에서 묶음을 나누어 돌리는 부분
if (process.argv[1] && path.resolve(process.argv[1]) === ME) {
  const a = process.argv.slice(2), o = {per: 2, shot: 60, out: 'art/g1lead/war', time: 420}, pos = []; for (let i = 0; i < a.length; i++) a[i].startsWith('--') ? (o[a[i].slice(2)] = a[++i]) : pos.push(+a[i]);
  const from = pos[0] || 1, to = pos[1] || 45, out = path.resolve(ROOT, o.out); fs.mkdirSync(out, {recursive: true});
  let dir = o.dir && path.resolve(o.dir); if (!dir) { dir = path.resolve(ROOT, '../rev/g1lead'); fs.mkdirSync(dir, {recursive: true}); dir += '/w' + Date.now().toString(36); const r = spawnSync('node', ['tools/assemble.mjs', 'g1', dir], {cwd: ROOT, encoding: 'utf8'}); console.log(r.stdout.split('\n').filter(l => /파일 |주의|실패/.test(l)).join('\n')); if (r.status) { console.log(r.stdout.slice(-1500)); process.exit(1); } }
  const src = fs.readFileSync(ROOT + '/shared/campaign.js', 'utf8'); const {BATTLES} = await import(ROOT + '/shared/campaign.js'); void src;
  let want = BATTLES.map((b, i) => [b.id, b.order || i + 1]).filter(q => q[1] >= from && q[1] <= to).map(q => q[0]); if (o.only) { const at = id => BATTLES.findIndex(b => b.id === id); want = String(o.only).split(',').sort((x, y) => at(x) - at(y)); }   // 늘 전쟁의 차례대로: 뒤의 전투를 먼저 열면 앞의 전투가 이미 이긴 것이 되어 '이 전투의 기록' 단추가 없다
  const F = out + '/results.json', all = fs.existsSync(F) ? JSON.parse(fs.readFileSync(F)) : {}; const save = () => fs.writeFileSync(F, JSON.stringify(all, null, 1));
  const run = ids => new Promise(done => {
    const p = spawn(path.join(ROOT, 'test/first'), ['node', 'test/pub.mjs', dir, '--size', '844x390', '--dpr', '1', '--touch', '--query', 'q=low&nofx&seed=1', '--time', String(o.time), '--do', 'test/g1_war.mjs', '--out', `${out}/s.png`], {cwd: ROOT, env: {...process.env, HEAVY_WAIT: process.env.HEAVY_WAIT || '2400', G1WAR: ids.join(','), G1WAR_SHOT: String(o.shot)}}); let buf = '', cur = null, err = {}, tail = [];
    const line = l => { if (l.startsWith('WAR-BEGIN ')) cur = l.slice(10).trim(); else if (l.startsWith('WAR ')) { const r = JSON.parse(l.slice(4)); r.err = err[r.id] || []; all[r.id] = r; save(); console.log(row(r)); } else { if (/^\[(error|pageerror|warn)\]/.test(l) || /^없는 파일 [1-9]/.test(l)) (err[cur || '시작'] ||= []).push(l.slice(0, 300)); tail.push(l); if (tail.length > 12) tail.shift(); } };
    const eat = d => { buf += d; let i; while ((i = buf.indexOf('\n')) >= 0) { line(buf.slice(0, i)); buf = buf.slice(i + 1); } }; p.stdout.on('data', eat); p.stderr.on('data', eat); p.on('close', c => { const left = ids.filter(i => !all[i] || all[i].dir !== dir && !all[i].fresh); for (const i of ids) if (all[i]) all[i].fresh = 0; done({code: c, left, tail, err}); });
  });
  const row = r => `${String(r.order).padStart(2)} ${r.id.padEnd(13)} ${r.bot || '-'} 별${r.stars ?? '-'} ${String(r.time ?? '-').padStart(3)}초 남음 ${r.alive || '-'}${r.why ? ' (' + r.why + ')' : ''} 적 최대 ${r.peak ?? '-'} | ${r.kept || '-'} | 이야기 ${r.pre}/${r.mid}/${r.post} 기록 ${r.rec ?? '-'}쪽${r.give ? ' 함께하기' : ''} | 열기 ${r.load}ms 그리기 ${r.max?.draws} 조각 ${r.max?.sprites} 계산 ${r.max?.step}ms 힙 ${r.heap}MB | ${(r.bad.length || r.err.length) ? '문제: ' + [...r.bad, ...r.err].join(' ; ') : '오류 없음'}`;
  for (const id of want) if (all[id]) delete all[id]; save(); const T0 = Date.now();
  for (let i = 0; i < want.length; i += +o.per) { let ids = want.slice(i, i + +o.per); for (let k = 0; k < 3 && ids.length; k++) { const r = await run(ids); ids = ids.filter(q => !all[q]); if (ids.length) console.log(`  다시 (${k + 1}) ${ids.join(',')} 끝난 값 ${r.code} | ${r.tail.filter(l => l.trim()).slice(0, 8).join(' | ').slice(0, 900)}`); } }
  const L = want.map(i => all[i]).filter(Boolean), badL = L.filter(r => r.bad.length || r.err.length), txt = [`묶은 폴더 ${dir}`, ...L.map(row), `모두 ${want.length}, 돈 것 ${L.length}, 문제 있는 전투 ${badL.length}, 혼자 두기로 이긴 전투 ${L.filter(r => r.bot === '이김').length}, 걸린 시간 ${Math.round((Date.now() - T0) / 1000)}초`].join('\n');
  fs.writeFileSync(`${out}/table_${from}_${to}.txt`, txt + '\n'); console.log(txt.split('\n').pop()); process.exit(badL.length || L.length < want.length ? 1 : 0);
}
