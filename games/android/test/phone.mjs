// 진짜 안드로이드에서 앱을 켜 본다: GitHub 의 컴퓨터에 띄운 시험기(에뮬레이터, 접는 전화기 모양)에 앱을 깔고, 사람이 하듯 누르고 접고 펴고 화면을 끄면서 속에서 무슨 일이 있는지 읽는다.
//   node android/test/phone.mjs <앱.apk> --game g1|g2|g3 --look walk|check|long --out <그림을 둘 폴더>
//     walk    켜기(인터넷을 끊은 채), 접고 펴기, 싸우는 중의 뒤로 가기, 홈으로 나갔다 오기, 화면 끄고 켜기, 뜨거울 때, 진동(무명), 그리는 과정이 죽었을 때
//     check   제목 화면의 '발열 점검'을 손으로 누르듯 눌러 30분 점검을 끝까지 하고, 결과 보내기와 닫기까지. 화면이 1분 만에 꺼지게 해 두고도 끝까지 켜져 있는지 본다
//     probe   메모리가 어디서 얼마나 느는지 1초마다 나누어 읽는다(까닭을 찾을 때만 쓴다. 늘 도는 갈래가 아니다)
//     long    서로 다른 전투 넷을 세 바퀴(열두 판) 쉬지 않고 이어 하며 메모리가 쌓이는지(아이폰 시험의 long 과 같은 글 ios/ci/again.js 를 쓴다)
// 앱은 고치지 않는다. 속을 들여다보는 창구는 시험기의 안드로이드가 '개발용 판'이라 저절로 열려 있는 것이고, 파는 전화기에서는 닫혀 있다.
// 여기에는 그래픽 칩이 없어 셈틀이 대신 그린다. 그래서 1초에 그린 장수와 온도는 아무것도 말해 주지 않는다. 발열은 실제 전화기에서만 잴 수 있다.
import fs from 'node:fs'; import path from 'node:path'; import {spawn, spawnSync} from 'node:child_process'; import {fileURLToPath} from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), av = process.argv.slice(2), apk = path.resolve(av[0] || ''), o = {game: '', look: 'walk', out: 'phone-out'}; for (let i = 1; i < av.length; i += 2) o[av[i].slice(2)] = av[i + 1];
const g = o.game, [KIND, GO] = {g1: ['battle', '이어서 싸우기'], g2: ['mission', '이어서 하기'], g3: ['field', '이어서 싸우기']}[g] || [], ID = `com.orehoreh.keepers.${g}.test`, ACT = `${ID}/com.orehoreh.keepers.MainActivity`, OUT = path.resolve(o.out), PORT = 9333;
if (!KIND || !fs.existsSync(apk)) { console.log('쓰는 법: node android/test/phone.mjs <앱.apk> --game g1|g2|g3 --look walk|check|long --out <폴더>'); process.exit(2) } fs.mkdirSync(OUT, {recursive: true});

// ── 적기
const t0 = Date.now(), notes = [], sleep = ms => new Promise(r => setTimeout(r, ms)), log = (...x) => console.log(String(Math.round((Date.now() - t0) / 1000)).padStart(5) + '초', ...x);
const must = (ok, what, why) => { notes.push([!!ok, what + (ok || !why ? '' : ` (${why})`)]); log(ok ? '좋음 ' : '!! 안 됨 ', notes.at(-1)[1]); return !!ok };
const part = async (name, f) => { log(`── ${name}`); try { await f() } catch (e) { must(false, `${name}: 시험이 멈춤`, String(e?.message || e).slice(0, 300)); shot('x_' + name.replace(/\s+/g, '_')) } };
const till = async (f, sec, gap = 800) => { const end = Date.now() + sec * 1000; for (;;) { try { if (await f()) return true } catch {} if (Date.now() > end) return false; await sleep(gap) } };

// ── 전화기 쪽
const adb = (a, ms = 90000, enc = 'utf8') => { const r = spawnSync('adb', a, {timeout: ms, encoding: enc, maxBuffer: 1 << 28}); if (r.error) log('adb', a.join(' ').slice(0, 90), r.error.code || r.error.message); return r.stdout ?? '' };
const sh = (c, ms) => String(adb(['shell', c], ms)).replace(/\r/g, '').trim(), key = k => sh(`input keyevent ${k}`), front = () => sh(`am start -n ${ACT}`);
function shot(name) { const b = adb(['exec-out', 'screencap', '-p'], 90000, 'buffer'), at = b.length ? b.indexOf('\x89PNG', 0, 'latin1') : -1; if (at < 0) return log('화면을 찍지 못함', name); fs.writeFileSync(path.join(OUT, `${g}_${o.look}_${name}.png`), b.subarray(at)) }
const procs = () => { const L = sh('ps -A -o PID,RSS,NAME').split('\n').map(l => l.trim().split(/\s+/)).filter(f => /^\d+$/.test(f[0])).map(f => ({pid: +f[0], rss: f[1] / 1024, name: f[2] || ''})); return {app: L.find(p => p.name === ID), draw: L.filter(p => p.name.includes('sandboxed_process')).sort((a, b) => b.rss - a.rss)[0]} };      // app 앱, draw 웹 화면을 그리고 셈하는 과정
const pss = p => { if (!p) return 0; const a = sh(`cat /proc/${p.pid}/smaps_rollup`).match(/^Pss:\s+(\d+)/m) || sh(`dumpsys meminfo ${p.pid}`).match(/TOTAL PSS:\s+(\d+)/); return a ? Math.round(a[1] / 1024) : 0 };
const mem = () => { const p = procs(), app = pss(p.app), draw = pss(p.draw), m = sh('cat /proc/meminfo').match(/MemAvailable:\s+(\d+)/); return {app, draw, all: app + draw, free: m ? Math.round(m[1] / 1024) : 0} };
const ticks = p => { if (!p) return 0; const s = sh(`cat /proc/${p.pid}/stat`), f = s.slice(s.lastIndexOf(')') + 2).split(' '); return (+f[11] || 0) + (+f[12] || 0) };
const burn = async sec => { const a = procs(), x = ticks(a.app) + ticks(a.draw), t = Date.now(); await sleep(sec * 1000); return Math.round((ticks(a.app) + ticks(a.draw) - x) / ((Date.now() - t) / 1000)) };      // 셈틀 하나를 100 으로 본 쓰임(1초에 100칸)
const top = () => (sh('dumpsys activity activities').match(/topResumedActivity=.*|mResumedActivity: .*/) || [''])[0], ours = () => top().includes(ID + '/');
const loud = () => { const p = procs(); return sh('dumpsys audio').split('\n').filter(l => /AudioPlaybackConfiguration|piid:/.test(l) && /state:started/.test(l) && [p.app, p.draw].some(q => q && l.includes('/' + q.pid + ' '))).length };
const view = () => { const t = sh(`dumpsys activity ${ACT}`), m = [...t.matchAll(/android\.webkit\.WebView\{[^}]*?\s(-?\d+),(-?\d+)-(-?\d+),(-?\d+)[^}]*\}/g)].pop(); return m ? {l: +m[1], t: +m[2], r: +m[3], b: +m[4]} : null };

// ── 앱 속 화면 쪽
let tab = null;
class Tab {
  constructor(ws) { this.ws = ws; this.n = 0; this.ask = new Map(); this.said = []; this.gone = false; ws.onclose = ws.onerror = () => { this.gone = true; for (const q of this.ask.values()) q.no(Error('화면과 끊김')); this.ask.clear() };
    ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { const q = this.ask.get(m.id); this.ask.delete(m.id); if (q) m.error ? q.no(Error(m.error.message)) : q.ok(m.result); return } if (/crashed|detached/i.test(m.method)) this.gone = true;
      if (m.method === 'Runtime.consoleAPICalled' && m.params.args?.[0]?.type === 'string') { this.said.push(m.params.args.map(a => a.value ?? a.description ?? '').join(' ')); if (this.said.length > 4000) this.said.splice(0, 1000) } if (m.method === 'Runtime.exceptionThrown') log('[화면 오류]', String(m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text).slice(0, 400)) } }
  call(method, params = {}, ms = 90000) { return new Promise((ok, no) => { if (this.gone) return no(Error('화면과 끊김')); const id = ++this.n, t = setTimeout(() => { this.ask.delete(id); no(Error(`${method} 대답이 없음(${ms / 1000}초)`)) }, ms); this.ask.set(id, {ok: v => { clearTimeout(t); ok(v) }, no: e => { clearTimeout(t); no(e) }}); this.ws.send(JSON.stringify({id, method, params})) }) }
  async ev(js, ms) { const r = await this.call('Runtime.evaluate', {expression: js, awaitPromise: true, returnByValue: true, userGesture: true}, ms); if (r.exceptionDetails) throw Error(String(r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 300)); return r.result.value }
}
async function attach(sec = 150) {
  const end = Date.now() + sec * 1000; let why = ''; try { tab?.ws.close() } catch {} tab = null;
  while (Date.now() < end) { try {
    const {app} = procs(); if (!app) throw Error('앱이 돌고 있지 않음'); const name = `webview_devtools_remote_${app.pid}`; if (!sh('cat /proc/net/unix').includes(name)) throw Error('웹 화면의 창구가 아직 없음'); adb(['forward', `tcp:${PORT}`, `localabstract:${name}`]);
    const L = await (await fetch(`http://127.0.0.1:${PORT}/json/list`, {signal: AbortSignal.timeout(20000)})).json(), p = L.find(x => x.type === 'page' && x.url.includes(`/${g}/`)); if (!p) throw Error('열린 쪽이 없음 ' + L.map(x => x.url).join(' ').slice(0, 200));
    const ws = new WebSocket(`ws://127.0.0.1:${PORT}/devtools/page/${p.id}`); await new Promise((ok, no) => { const t = setTimeout(() => no(Error('붙는 데 너무 오래 걸림')), 20000); ws.onopen = () => { clearTimeout(t); ok() }; ws.onerror = () => { clearTimeout(t); no(Error('붙지 못함')) } });
    const T = new Tab(ws); await T.call('Runtime.enable', {}, 60000); return tab = T } catch (e) { why = e.message; await sleep(1200) } }
  throw Error('앱 속 화면에 붙지 못함: ' + why);
}
const ev = async (js, ms) => { if (!tab || tab.gone) await attach(); return tab.ev(js, ms) };
const where = () => ev(`(window.__game&&__game.state&&__game.state.screen)||''`), clock = () => ev(`(function(){var s=(window.__game&&__game.state)||{},b=s.battle&&typeof s.battle==='object'?s.battle:s.field&&typeof s.field==='object'?s.field:s;return typeof b.t==='number'?b.t:0})()`);
const size = () => ev(`innerWidth+'x'+innerHeight`), facts = async () => JSON.parse(await ev('OrehPhone.status()')), BTN = t => `[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===${JSON.stringify(t)}&&b.getClientRects().length>0)`, sees = t => ev(`!!${BTN(t)}`), same = () => ev('window.__same===1');
/** 화면 속 단추의 자리를 찾아 손가락으로 누르듯 누른다 */
async function tap(t) { const q = await ev(`(function(){var b=${BTN(t)};if(!b)return null;var r=b.getBoundingClientRect();return {x:(r.left+r.right)/2/innerWidth,y:(r.top+r.bottom)/2/innerHeight}})()`), v = view(); if (!q || !v) throw Error(`누를 것이 없음: ${t}`); sh(`input tap ${Math.round(v.l + q.x * (v.r - v.l))} ${Math.round(v.t + q.y * (v.b - v.t))}`); log(`누름: ${t}`) }
async function title(sec = 300) { return till(async () => await where() === 'title', sec) }
async function fight(id) {
  await ev(`(function(){var G=__game;G.autoplay(true);window.__same=1;window.__go=0;Promise.resolve(G.goto('${KIND}:${id}')).then(function(){window.__go=1},function(e){window.__go=String(e)});return 1})()`);
  if (!await till(() => ev(g === 'g2' ? `!!(window.__go&&__game.ctx.screen&&__game.ctx.screen.m&&__game.ctx.screen.m()&&__game.ctx.screen.m().phase)` : `window.__go===1`), 240)) throw Error(`전투가 열리지 않음 ${id} ${await ev('String(window.__go)')}`);
  await ev((g === 'g2' ? '__game.ctx.screen.m().skipIntro&&__game.ctx.screen.m().skipIntro();' : '') + '__game.autoplay(true);1'); if (!await till(async () => await clock() > 2, 240)) throw Error(`싸움이 흐르지 않음 ${id} 시계 ${await clock()}`);
}
/** 싸움이 이어지는가. 멈춤 창에서 기다리고 있으면 '이어서'를 누르고 본다 */
async function goes(what) { let held = false; if (await sees(GO)) { held = true; await tap(GO); await sleep(1500) } const a = await clock(), ok = await till(async () => await clock() > a + 1, 90); return must(ok && await same(), `${what} 싸움이 이어짐${held ? ' (멈춤 창에서 기다리고 있었고, 이어서를 눌렀음)' : ''}`, `시계 ${a.toFixed(1)} → ${(await clock()).toFixed(1)}, 같은 쪽 ${await same()}, 화면 ${await where()}`) }
/** 접거나 편다. 시험기가 접히지 않으면 화면의 크기를 바꿔 앱에 같은 일이 일어나게 한다 */
let how = ''; async function fold(shut) {
  const a = await size(); if (how !== 'wm') { adb(['emu', shut ? 'fold' : 'unfold']); if (await till(async () => await size() !== a, 12)) { how = 'emu'; await sleep(2500); return } if (how === 'emu') return; how = 'wm'; log('시험기의 접기가 듣지 않아 화면의 크기를 바꾸는 것으로 대신함 |', sh('cmd device_state state').slice(0, 120)) }
  sh(shut ? 'wm size 360x836' : 'wm size reset'); await till(async () => await size() !== a, 15); await sleep(2500) }
const fits = async what => { const [w, h] = (await size()).split('x').map(Number), v = view(); return must(v && Math.abs((v.r - v.l) / (v.b - v.t) - w / h) < .03 && (w > 700 && h > 700 || (g === 'g2' ? h > w : w > h)), `${what} 화면의 크기와 방향이 맞음 ${w}×${h}`, JSON.stringify(v)) };

// ── walk
async function walk() {
  await part('켜기', async () => {
    sh('cmd connectivity airplane-mode enable'); log(sh(`am start -W -n ${ACT}`, 180000).replace(/\n/g, ' · ')); must(await title(), '인터넷을 끊은 채로 켜도 제목 화면이 열림'); await sleep(5000); shot('01_title'); await fits('편 화면:');
    log('그리는 것', await ev(`(function(){var c=document.createElement('canvas').getContext('webgl2'),d=c&&c.getExtension('WEBGL_debug_renderer_info');return c?String(c.getParameter(d?d.UNMASKED_RENDERER_WEBGL:c.RENDERER)):'webgl2 가 없음'})()`), '|', await ev('navigator.userAgent')); const s = await facts(); log(JSON.stringify(s)); must(s.sdk && s.total > 0 && s.temp > 0 && s.level > 0, '전화기의 온도, 배터리, 메모리를 읽음', JSON.stringify(s)) });
  await part('제목에서 접고 펴기', async () => { await ev('window.__same=1'); await fold(true); must(await same(), `접어도 새로 열리지 않음 (${how})`); await fits('접은 화면:'); shot('02_title_folded'); await fold(false); must(await same(), '펴도 새로 열리지 않음'); await fits('다시 편 화면:') });
  await part('싸우다 접고 펴기', async () => { await fight('chuncheon'); await sleep(5000); shot('03_fight'); await fold(true); await goes('접으면'); await fits('접은 화면:'); shot('04_fight_folded'); await fold(false); await goes('펴면'); shot('05_fight_opened') });
  await part('뒤로 가기', async () => { key(4); must(await till(() => sees(GO), 25), '싸우는 중에 뒤로 가기를 누르면 멈춤 창이 열림'); const a = await clock(); await sleep(4000); must(await clock() === a, '멈춘 동안 싸움이 서 있음'); shot('06_pause'); key(4); must(await till(async () => !await sees(GO), 25), '한 번 더 누르면 멈춤 창이 닫힘'); await goes('그리고') });
  await part('홈으로 나갔다 오기', async () => { const busy = await burn(8), on = loud(); key(3); await sleep(5000); must(!ours(), '홈 화면으로 나감', top()); const idle = await burn(15), off = loud(); must(idle < 6, `뒤에 가 있는 동안 셈을 거의 하지 않음: 싸울 때 ${busy}% → ${idle}% (셈틀 하나가 100%)`); must(!off, `뒤에서는 소리도 멎음: 울리던 것 ${on} → ${off}`); front(); await sleep(4000); await goes('돌아오면') });
  await part('화면 끄고 켜기', async () => { key(223); await sleep(5000); const idle = await burn(12); must(idle < 6, `화면이 꺼진 동안 셈을 거의 하지 않음: ${idle}%`); key(224); await sleep(1500); sh('wm dismiss-keyguard'); await sleep(4000); await goes('화면을 다시 켜면') });
  await part('뜨거울 때', async () => { sh('dumpsys battery set temp 430'); must(await till(async () => await ev('__pace.heat') >= 2 && await ev('__pace.target') === 30, 45), '43도가 되면 스스로 1초에 30장만, 덜 곱게 그림', await ev('JSON.stringify(__pace.stats())')); sh('dumpsys battery set temp 300'); must(await till(async () => await ev('__pace.heat') === 0 && await ev('__pace.target') === 60, 260, 3000), '식으면 본디대로 돌아옴', await ev('JSON.stringify(__pace.stats())')); sh('dumpsys battery reset') });
  if (g === 'g3') await part('진동', async () => { const mine = () => sh('dumpsys vibrator_manager').split('\n').filter(l => l.includes(ID)); await fight('haman'); const n = mine().length; await ev(`(function(){var H=__game.app.field.F.hero;H.ult.v=H.ult.max;H.ult.ready=true;H.press('ult');return 1})()`); const ok = await till(() => mine().length > n, 60, 1500), L = mine(); must(ok, `필살기 때 안드로이드가 진동을 받아 적음: ${n} → ${L.length}줄`, sh('dumpsys vibrator_manager').slice(0, 200)); log(L.slice(-3).map(l => l.trim().slice(0, 260)).join('\n        ')); shot('07_ult') });
  await part('화면 속 오류', async () => { const s = await facts(), slips = await ev('JSON.stringify(__pace.slips)'); must(!s.err && slips === '{}', '여기까지 화면 속에서 난 오류와 넘긴 잘못이 없음', `오류 ${s.err} ${JSON.stringify(s.errs || [])} 넘긴 잘못 ${slips}`); must(!s.exit, '지난번에 잘못 닫힌 적 없음', JSON.stringify(s.exit)) });
  await part('그리는 과정이 죽음', async () => { await fight('chuncheon'); const p = procs(); sh(`kill -9 ${p.draw.pid}`); must(await till(async () => { const q = procs(); return q.app?.pid === p.app.pid && q.draw && q.draw.pid !== p.draw.pid && await where() === 'title' }, 300), '앱은 꺼지지 않고 같은 게임의 제목이 다시 열림'); const s = await facts(); must(s.gone === 1 && (await ev('location.search')).includes('q=low'), '그림을 가볍게 해서 열고, 죽은 횟수를 적음', JSON.stringify(s)); shot('08_reopened'); await fight('chuncheon'); must(true, '다시 연 뒤에도 싸움이 열림') });
  await part('잇달아 죽음', async () => { await sleep(3000); for (let n = 1; n <= 3; n++) { await till(() => procs().draw, 60, 500); const p = procs().draw; sh(`kill -9 ${p.pid}`); log(`죽임 ${n}`); await till(() => procs().draw?.pid !== p.pid, 20, 300); await sleep(2500) }
    must(await till(() => !view() && /android\.widget\.TextView\{/.test(sh(`dumpsys activity ${ACT}`)), 30), '1분 안에 세 번 죽으면 저절로 되풀이해 열지 않고 누르기를 기다림'); shot('09_wait'); const w = sh('wm size').match(/(\d+)x(\d+)\s*$/); sh(`input tap ${Math.round(w[1] / 2)} ${Math.round(w[2] / 2)}`); must(await title(), '누르면 게임이 다시 열림') });
  await part('제목에서 뒤로 가기', async () => { await sleep(4000); await ev('window.__same=1'); key(4); must(await till(() => !ours(), 20), '제목에서 뒤로 가기를 누르면 앱이 뒤로 감'); must(procs().app, '앱은 꺼지지 않음'); front(); await sleep(3000); must(await title() && await same(), '다시 부르면 그대로 있음') });
}

// ── check
async function check() {
  sh('cmd connectivity airplane-mode enable'); sh('settings put system screen_off_timeout 60000'); sh('dumpsys battery unplug'); sh('dumpsys battery set level 88'); sh('dumpsys battery set temp 312'); let L = [];
  await part('점검 시작', async () => { sh(`am start -W -n ${ACT}`, 180000); must(await title(), '제목 화면이 열림'); await till(() => sees('발열 점검'), 30); await tap('발열 점검'); must(await till(() => sees('30분 점검 시작'), 30), "'발열 점검'을 누르면 안내가 열림"); await sleep(1000); shot('01_ask'); await tap('30분 점검 시작'); await sleep(3000); must(await till(() => ev(`/점검 \\d+:\\d\\d 남음/.test((document.querySelector('#oc .pill')||{}).innerText||'')`), 300), "'30분 점검 시작'을 누르면 점검이 돌기 시작함") });
  await part('30분', async () => { const end = Date.now() + 75 * 60e3; let n = 0, over = false; while (!over && Date.now() < end) { await sleep(30000); const q = await ev(`({pill:(document.querySelector('#oc .pill span')||{}).textContent||'',at:JSON.stringify(__game.state.params||__game.state.chapter||''),head:(document.querySelector('#oc .sheet h2')||{}).textContent||'',heap:performance.memory?Math.round(performance.memory.usedJSHeapSize/1048576):0})`).catch(e => ({pill: '대답 없음 ' + e.message, head: ''})); over = /점검 결과/.test(q.head);
      const left = +(/(\d+):\d\d 남음/.exec(q.pill) || [])[1], m = mem(); if (!over) L.push({left, ...m}); if (n % 2 === 0) log(`${q.pill} | ${q.at || ''} | 앱 ${m.app} + 그리는 과정 ${m.draw} = ${m.all}MB, 글 힙 ${q.heap}MB, 전화기에 남은 것 ${m.free}MB`); if (++n === 6 || n === 40) shot(`02_run_${n}`); if (!/mWakefulness=Awake/.test(sh('dumpsys power'))) { must(false, '점검하는 동안 화면이 켜져 있음', '화면이 꺼짐'); key(224) } }
    must(over, '30분 점검이 끝나 결과가 나옴'); await sleep(1500); shot('03_result'); const r = await ev(`({say:[...document.querySelectorAll('#oc .v')].map(e=>e.textContent),text:document.querySelector('#oc textarea').value})`); console.log(r.say.map(t => '        ' + t).join('\n')); console.log(r.text.split('\n').map(t => '        ' + t).join('\n')); must(!/꺼짐|화면죽음|도중에나감|그만함/.test(r.text), '한 번도 꺼지지 않음'); must(!/넘긴 잘못|오류 /.test(r.text), '싸우는 동안 잘못된 곳이 없음'); must(!/충전중/.test(r.text), '충전기를 뺀 것으로 알고 있음');
    const mean = (a, b) => { const q = L.filter(r => r.left < a && r.left >= b); return q.length ? Math.round(q.reduce((s, r) => s + r.all, 0) / q.length) : 0 }, A = mean(30, 20), B = mean(20, 10), C = mean(10, 0); must(B && C && C - B <= 50, `이어 할수록 메모리가 쌓이지 않음(앱과 그리는 과정을 더한 평균): 첫 10분 ${A}MB, 다음 10분 ${B}MB, 마지막 10분 ${C}MB`) });
  await part('결과 보내기', async () => { await tap('결과 보내기'); must(await till(() => /chooser|resolver|intentresolver/i.test(top()), 30), '보낼 곳을 고르는 창이 열림', top()); await sleep(1500); shot('04_share'); key(4); must(await till(ours, 30), '뒤로 가면 결과로 돌아옴', top()); must(await till(() => sees('닫기'), 30), '결과가 그대로 있음') });
  await part('닫기', async () => { await tap('닫기'); await sleep(2500); must(await title(), '닫으면 제목 화면으로 돌아옴'); must(await till(() => sees('발열 점검'), 30), "'발열 점검' 단추가 다시 있음"); must((await ev('location.search')) === '', '점검이 저절로 다시 시작되지 않음', await ev('location.search')); await sleep(1500); shot('05_after') });
}

// ── long
async function long() {
  await part('이어 하기', async () => { sh('cmd connectivity airplane-mode enable'); sh(`am start -W -n ${ACT}`, 180000); must(await title(), '제목 화면이 열림'); await sleep(4000); const m0 = mem(); log(`첫 화면: 앱 ${m0.app} + 그리는 과정 ${m0.draw} = ${m0.all}MB, 전화기에 남은 것 ${m0.free}MB`); tab.said.length = 0; await ev('window.__same=1');
    await ev(fs.readFileSync(path.join(HERE, '../../ios/ci/again.js'), 'utf8').trimEnd() + '(12,16,1)'); const R = [], said = re => tab.said.find(t => re.test(t));
    for (let n = 1; n <= 12; n++) { const t = Date.now(); if (!await till(() => { if (tab.gone) throw Error('끊김'); return said(new RegExp(`되풀이 ${n}번째 전투를 마침`)) || said(/되풀이 멈춤/) }, 420, 1000) || said(/되풀이 멈춤/)) { must(false, `${n}번째 전투를 마침`, said(/되풀이 멈춤/) || '7분이 지나도 마치지 못함'); break }
      await sleep(5000); const id = (/(?:battle|mission|field):(\w+)/.exec(said(new RegExp(`되풀이 ${n}번째 전투를 마침`))) || [])[1], raw = mem(); await tab.call('HeapProfiler.collectGarbage', {}, 60000).catch(() => 0); await sleep(1500); const m = mem(); R.push({n, id, raw: raw.all, ...m}); log(`${String(n).padStart(2)}번째 ${id.padEnd(10)} ${Math.round((Date.now() - t) / 1000)}초 걸림 | 마친 뒤 ${raw.all}MB, 버릴 것을 버린 뒤 앱 ${m.app} + 그리는 과정 ${m.draw} = ${m.all}MB, 전화기에 남은 것 ${m.free}MB`); if (n === 6) shot('01_half') }
    shot('02_end'); if (R.length < 12) return; const mean = (k, L) => Math.round(L.reduce((s, r) => s + r[k], 0) / L.length), lap = i => R.slice(i * 4, i * 4 + 4), x = [0, 1, 2].map(i => mean('all', lap(i))); must(x[2] - x[1] <= 50, `서로 다른 전투 넷을 세 바퀴 이어 해도 쌓이지 않음: 바퀴마다 평균 ${x.join(' → ')}MB (버리기 전 ${[0, 1, 2].map(i => mean('raw', lap(i))).join(' → ')}MB)`); must(await same(), '그동안 화면을 한 번도 새로 열지 않음');
    const s = await facts(), slips = await ev('JSON.stringify(__pace.slips)'); must(!s.err && !s.gone && slips === '{}', '화면 속에서 난 오류, 죽은 과정, 넘긴 잘못이 없음', `오류 ${s.err} ${JSON.stringify(s.errs || [])} 죽음 ${s.gone} 넘긴 잘못 ${slips}`) });
}

// ── probe
async function probe() {
  adb(['push', path.join(HERE, 'peek.sh'), '/data/local/tmp/peek.sh']); sh('cmd connectivity airplane-mode enable');
  const host = () => (spawnSync('ps', ['-eo', 'rss,comm'], {encoding: 'utf8'}).stdout || '').split('\n').filter(l => /qemu-system/.test(l)).map(l => Math.round(parseInt(l) / 1024)).join('+');
  const peek = (name, sec, every = 6) => new Promise(done => { console.log(`\n== ${name} (시험기가 빌린 컴퓨터에서 쓰는 것 ${host()}MB)`); const c = spawn('adb', ['shell', `sh /data/local/tmp/peek.sh ${ID} ${Math.round(sec / 1.3)} 1 ${every}`]); c.stdout.on('data', b => process.stdout.write(String(b).replace(/\r/g, ''))); const t = setTimeout(() => c.kill(), sec * 4000); c.on('close', () => { clearTimeout(t); console.log(`   끝날 때 시험기 ${host()}MB`); done() }) });
  const page = () => ev(`JSON.stringify({raf:window.__n,글힙:Math.round(performance.memory.usedJSHeapSize/1048576),도화지:document.querySelectorAll('canvas').length,화면:(window.__game&&__game.state&&__game.state.screen)||'',q:window.__game&&__game.Q?String(__game.Q):location.search,dpr:devicePixelRatio,크기:innerWidth+'x'+innerHeight,소리:window.__game&&__game.audio?'있음':''})`, 60000).catch(e => String(e.message));
  const count = 'window.__n=0;(function f(){window.__n++;requestAnimationFrame(f)})();', WAYS = {'그대로 다시 열기': '', '1초에 서너 번만 그리기': `(function(){var r=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=function(f){return setTimeout(function(){r(f)},280)}})();`, '도화지를 셈틀 쪽에서': `(function(){var G=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,o){return G.call(this,k,k==='2d'?Object.assign({},o,{willReadFrequently:true}):o)}})();`, '도화지에 아무것도 그리지 않기': `CanvasRenderingContext2D.prototype.drawImage=function(){};`};
  sh(`am start -n ${ACT}`); await peek('앱을 처음 켬', 60); console.log(await page()); shot('p1_first'); const url = await ev('location.origin+location.pathname').catch(() => `https://appassets.androidplatform.net/${g}/index.html`); let old = null;
  for (const [name, js] of Object.entries(WAYS)) { if (g !== 'g1' && name !== '그대로 다시 열기') continue; try { await ev('1'); await tab.call('Page.enable'); await tab.call('Page.navigate', {url: 'about:blank'}); await sleep(6000); if (old === null) await peek('빈 쪽', 8, 3); if (old) await tab.call('Page.removeScriptToEvaluateOnNewDocument', {identifier: old}).catch(() => 0); old = (await tab.call('Page.addScriptToEvaluateOnNewDocument', {source: count + js})).identifier; await tab.call('Page.navigate', {url}); } catch (e) { log('바꿔 열지 못함', name, e.message) } await peek(name, 40); console.log(await page()); }
  await part('싸움', async () => { sh(`am force-stop ${ID}`); await sleep(3000); sh(`am start -n ${ACT}`); must(await title(), '제목 화면이 열림'); const go = fight('chuncheon').then(() => '싸움이 흐름', e => e.message); await peek('춘천을 열고 싸움', 120, 8); log(await go, await page()); shot('p2_fight') }); must(true, '잰 것은 위에 적음')
}

// ── 깔고, 돌리고, 안드로이드의 기록에서 앱이 꺼진 적이 있는지 본다
const put = spawnSync('adb', ['install', '-r', apk], {encoding: 'utf8', timeout: 300000}); must(/Success/.test(put.stdout || ''), '앱을 깖', `${put.stdout || ''} ${put.stderr || ''}`.trim().slice(0, 300)); sh('logcat -G 8M'); sh('logcat -c');
try { await ({walk, check, long, probe})[o.look]() } catch (e) { must(false, '시험이 멈춤', String(e?.stack || e).slice(0, 500)) }
const said = String(adb(['logcat', '-d', '-v', 'time'], 120000)).split('\n'), fell = said.filter(l => l.includes(ID) && /Process: |ANR in |has died|Fatal signal|Force finishing/.test(l)); fs.writeFileSync(path.join(OUT, 'logcat.txt'), said.join('\n')); must(!fell.length, '안드로이드의 기록에 앱이 꺼지거나 멎었다는 말이 없음', fell.slice(0, 4).join(' / ').slice(0, 600));
const died = said.filter(l => /sandboxed_process|lowmemorykiller|lmkd|am_kill|Killing \d+:|Fatal signal|tombstone|DEBUG\s*\(|failed to attach|Renderer process|beginning of crash/.test(l)); if (died.some(l => /Renderer process|Fatal signal|Killing \d+:.*sandboxed/.test(l))) console.log('--- 과정이 죽은 것에 얽힌 기록\n' + died.slice(-90).map(l => l.slice(0, 260)).join('\n') + '\n' + sh('dumpsys activity exit-info').split('\n').slice(0, 60).join('\n') + '\n' + sh('for f in $(ls -t /data/tombstones/* 2>/dev/null | grep -v pb | head -2); do head -45 $f; done'));
if (notes.some(n => !n[0])) { const p = procs().app?.pid; console.log('--- 앱이 남긴 기록의 끝'); console.log(said.filter(l => l.includes(ID) || p && l.includes(`(${String(p).padStart(5)})`) || /AndroidRuntime|DEBUG\s*\(/.test(l)).slice(-50).map(l => l.slice(0, 240)).join('\n')) }
const n = notes.filter(x => !x[0]).length; console.log(`\n===== ${g} ${o.look}`); for (const [ok, t] of notes) console.log(ok ? '좋음   ' : '!! 안 됨', t); console.log(n ? `안 된 것 ${n}` : `모두 됨 (${notes.length})`); process.exit(n ? 1 : 0);
