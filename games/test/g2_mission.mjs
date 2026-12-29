// 저격수(게임 2) 임무 시험: 그림은 거의 그리지 않고 임무를 끝까지 돌려 표로 보여 준다.
//  test/heavy node test/g2_mission.mjs <임무 id 또는 전투 id,쉼표로 여러 개|all> [--hand good,poor,idle] [--seed 7,8,9] [--diff normal] [--max 200] [--log 1] [--time 380] [--shot 폴더]
//  hand  good 잘하는 손(이겨야 한다. 45~120초), poor 서툰 손(간신히 이기거나 늦게 진다), idle 아무것도 하지 않음(져야 한다. 마지막 임무만 빼고)
//  --data missions_a   아직 missions.js 에 합치지 않은 묶음 파일(g2/js/data/missions_a.js)의 임무를 돌린다
//  표의 판정: ok 기대대로, 짧음/긺 good 의 시간이 45~120초 밖, 짐/이김 기대와 다름, 막힘 --max 초가 지나도 끝나지 않음
import {createRequire} from 'module'; import {spawn} from 'child_process'; import path from 'path'; import {fileURLToPath} from 'url'; import net from 'net'; import fs from 'fs';
const H = path.dirname(fileURLToPath(import.meta.url)); let pw;
for (const b of ['/usr/local/lib/node_modules/', '/usr/lib/node_modules/', '/opt/']) { try { pw = createRequire(b)('playwright'); break } catch {} }
if (!pw) pw = await import('playwright');
const A = process.argv.slice(2), o = {hand: 'good,poor,idle', seed: '7', diff: 'normal', max: '200', time: '380', parts: 'env,vehicles'};
for (let i = 1; i < A.length; i++) if (A[i].startsWith('--')) { const k = A[i].slice(2); o[k] = A[i + 1] === undefined || A[i + 1].startsWith('--') ? '1' : A[++i] }
const port = await new Promise(r => { const s = net.createServer().listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)) }) });
const srv = spawn('node', [path.join(H, 'serve.mjs'), 'g2', String(port)]); await new Promise(r => srv.stdout.once('data', r));
const t00 = Date.now(), left = () => +o.time * 1000 - (Date.now() - t00);
const br = await pw.chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']});
let bad = 0; const errs = [];
const open = async (m, hand, seed) => {
  const page = await br.newPage({viewport: {width: 195, height: 422}});
  page.on('pageerror', e => errs.push(m + ' ' + String(e.stack || e).slice(0, 400)));
  page.on('console', c => { const t = c.text(); if (c.type() === 'error' && !/GL Driver|GPU stall/.test(t)) errs.push(m + ' ' + t.slice(0, 300)); else if (o.log === '2' && !/GL Driver|GPU stall/.test(t)) console.log('  [' + c.type() + ']', t.slice(0, 200)) });
  await page.goto(`http://127.0.0.1:${port}/mission.html?${m ? 'm=' + m + '&' : ''}q=low&rs=.25&ui=0&bc=0&seed=${seed}&diff=${o.diff}&hand=${hand}&parts=${o.parts}&start=0${o.data ? '&data=' + o.data : ''}`, {waitUntil: 'load'});
  for (let i = 0; i < 400 && !await page.evaluate('!!(window.__game&&window.__game.ready)'); i++) await new Promise(r => setTimeout(r, 100));
  return page;
};
let list = (A[0] || 'all').split(',');
if (list[0] === 'all') { const p = await open(o.data ? '' : 'chuncheon', 'idle', 7); list = await p.evaluate('window.__game.missions'); await p.close() }
const pad = (s, n) => { s = String(s); let w = 0; for (const c of s) w += c > '\u2000' ? 2 : 1; return s + ' '.repeat(Math.max(1, n - w)) };
console.log(pad('임무', 16) + pad('손', 6) + pad('씨앗', 5) + pad('끝', 8) + pad('별', 4) + pad('시간', 7) + pad('명중', 8) + pad('쓰러짐', 7) + pad('최저체력', 9) + pad('판정', 6) + '목표');
outer: for (const m of list) for (const seed of o.seed.split(',')) for (const hand of o.hand.split(',')) {
  if (left() < 15000) { console.log('시간이 다 되어 여기서 멈춥니다. 남은 임무는 다시 돌려 주세요:', m, hand, seed); break outer }
  const p = await open(m, hand, seed);
  let done = false, t = 0;
  await p.evaluate('window.__game.m.manual=true, window.__game.m.start()');
  while (!done && t < +o.max && left() > 9000) { done = await p.evaluate('window.__game.run(5)'); t += 5 }
  const r = await p.evaluate(`(()=>{const m=window.__game.m,s=m.state,e=m.endInfo||{};return {win:e.win,stars:e.stars,why:e.why,t:m.fightT,shots:m.tally.shots,hits:m.tally.hits,downs:m.tally.downs,min:m.tally.minHealth??100,obj:s.objectives.map(o=>o.id+' '+o.n+'/'+o.of+(o.done?'*':'')+(o.fail?'!':'')).join('  '),noFire:!!m.def.noFire,noFail:!!m.def.noFail,notes:m.notes,log:window.__game.log().filter(x=>!['bark','view','shot','objective'].includes(x[1])).map(x=>x[0]+' '+x[1]+' '+JSON.stringify(x[2]||{}).slice(0,170))}})()`);
  let j = 'ok';
  if (r.win == null) j = '막힘'; else if (hand === 'good') j = !r.win ? '짐' : r.t < 45 ? '짧음' : r.t > 120 ? '긺' : 'ok'; else if (hand === 'idle' && r.win && !r.noFire && !r.noFail) j = '이김';
  if (j !== 'ok') bad++;
  console.log(pad(m, 16) + pad(hand, 6) + pad(seed, 5) + pad(r.win == null ? '-' : r.win ? '완수' : '물러남', 8) + pad(r.stars ?? '-', 4) + pad(r.t.toFixed(0) + '초', 7) + pad(r.hits + '/' + r.shots, 8) + pad(r.downs, 7) + pad(Math.round(r.min), 9) + pad(j, 6) + r.obj + (r.why ? '  (' + r.why + ')' : ''));
  for (const l of r.notes) console.log('    · ' + l);
  if (o.log) for (const l of r.log) console.log('    ' + l);
  if (o.shot) { await p.evaluate('window.__game.step(17)'); fs.mkdirSync(o.shot, {recursive: true}); await p.screenshot({path: path.join(o.shot, m + '_' + hand + '.png')}) }
  await p.close();
}
console.log('기대와 다른 판', bad, ' 오류', errs.length); for (const e of [...new Set(errs)].slice(0, 8)) console.log('  ', e);
await br.close(); srv.kill(); process.exit(errs.length ? 1 : 0);
