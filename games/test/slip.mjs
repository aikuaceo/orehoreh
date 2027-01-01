// 셈이 한 곳에서 틀려도 게임이 통째로 멎지 않는가: 싸움터를 열어 놓고 일부러 잘못을 일으킨 뒤, 싸움의 시계와 그림이 이어 가는지 본다.
//   node test/slip.mjs [g1,g2,g3] [--root 게임들이 든 폴더] [--over 먼저 볼 폴더] [--sec 4]
//   2027년 1월 1일, 2안에서 이미 치운 병사의 몸을 건드린 잘못 하나 때문에 그 뒤 그림이 모두 멎었다(해리 전초·금성에서 다음 밤으로 건너뛸 때). 그 잘못은 고쳤고,
//   다른 곳에서 비슷한 일이 생겨도 싸움은 이어지도록 shared/pace.js 의 slip 을 두었다. 잘못은 숨기지 않는다: 같은 것을 한 번씩만 알리고 pace.slips 에 몇 번인지 남긴다.
import {createRequire} from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const a = process.argv.slice(2), word = []; const o = {root: path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), sec: '4', time: '420'};
for (let i = 0; i < a.length; i++) if (a[i].startsWith('--')) o[a[i].slice(2)] = a[++i]; else word.push(a[i]);
const need = n => { for (const b of [process.env.NODE_TOOLS, '/usr/local/lib/node_modules', '/opt/node-tools/node_modules']) if (b) try { return createRequire(path.join(b, 'x.js'))(n) } catch {} console.error(n + ' 이 없습니다'); process.exit(2) }, pw = need('playwright');
const T = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.woff2': 'font/woff2', '.wasm': 'application/wasm', '.glb': 'model/gltf-binary'};
const srv = http.createServer((q, r) => { let u = decodeURIComponent(q.url.split('?')[0]); if (u.endsWith('/')) u += 'index.html'; let f = path.join(o.root, u); try { if (!f.startsWith(o.root)) throw 0; if (o.over && fs.existsSync(path.join(o.over, u))) f = path.join(o.over, u); const b = fs.readFileSync(f); r.writeHead(200, {'content-type': T[path.extname(f).toLowerCase()] || 'application/octet-stream'}); r.end(b) } catch { r.writeHead(404); r.end() } });
await new Promise(r => srv.listen(0, '127.0.0.1', r)); const t0 = Date.now(), log = (...x) => console.log(((Date.now() - t0) / 1000).toFixed(0).padStart(4) + '초', ...x), sleep = ms => new Promise(r => setTimeout(r, ms)), guard = setTimeout(() => { log('시간이 다 됨'); process.exit(2) }, +o.time * 1000);
const br = await pw.chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']});
// 게임마다: 싸움 열기 · 시계와 그린 장수 · 망가뜨리기(하나씩, 되돌리지 않고 쌓는다)
const boom = name => `(()=>{ throw new Error('시험 삼아 ${name}') })`;
const G = {
  g1: {size: [844, 390], open: 'battle:chuncheon', ready: () => !!window.__game.app.cur?.battle, see: () => { const b = window.__game.app.cur.battle; if (!window.__n) { window.__n = {d: 0}; const v = b.view, f = v.draw; v.draw = function (...x) { window.__n.d++; return f.apply(this, x) } } return {t: b.world.t, d: window.__n.d} },
    go: () => { const a = window.__game.app.cur.battle; a.start(); a.autoplay(true) },
    bad: [['때맞춘 일 하나', `b=>b.world.timers.push({t:.1,fn:${boom('때맞춘 일')}})`], ['자동 지휘', `b=>{b.world.auto=${boom('자동')}}`], ['한 걸음의 끝', `b=>{b.world.hazards=${boom('위험')}}`]], on: 'window.__game.app.cur.battle'},
  g2: {size: [390, 844], open: 'mission:chuncheon', ready: () => /intro|fight/.test(window.__game.ctx.screen?.m?.()?.phase || ''), see: () => { const m = window.__game.ctx.screen.m(); return {t: m.t, d: m.gfx.renderer.info.render.frame} },
    go: () => { window.__game.ctx.screen.m().skipIntro() },
    bad: [['병사 한 사람', `m=>{const a=m.actors.find(a=>a.alive);a.update=${boom('병사')}}`], ['화면 느낌', `m=>{m.updateFeel=${boom('느낌')}}`], ['임무의 차례', `m=>{m.script.update=${boom('임무')}}`]], on: 'window.__game.ctx.screen.m()'},
  g3: {size: [844, 390], open: 'field:dabudong', before: () => { window.__game.rich(.5) }, ready: () => !!window.__game.app.field?.F && !window.__game.state.busy, see: () => { const f = window.__game.app.field; return {t: f.state.time, d: f.renderer.info.render.frame} },
    go: () => { window.__game.app.field.setAuto?.(true) },
    bad: [['부관 한 사람', `f=>{f.F.party[0].update=${boom('부관')}}`], ['무예 효과', `f=>{f.F.fx.update=${boom('효과')}}`], ['적 무리', `f=>{f.F.crowd.step=${boom('무리')}}`]], on: 'window.__game.app.field'},
};
let bad = 0; const ok = (v, s) => { log(v ? '  됨' : '  !! 안 됨', s); if (!v) bad++ };
for (const g of (word[0] || 'g1,g2,g3').split(',')) {
  const K = G[g], errs = [], ctx = await br.newContext({viewport: {width: K.size[0], height: K.size[1]}, deviceScaleFactor: 1, hasTouch: true, isMobile: true, serviceWorkers: 'block'}), page = await ctx.newPage(); page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 120)));
  const ev = (f, x) => page.evaluate(f, x), until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (await ev(f).catch(() => 0)) return true; await sleep(150) } return false };
  log('== ' + g); await page.goto(`http://127.0.0.1:${srv.address().port}/${g}/?q=low&seed=1&notut=1&mute=1`, {waitUntil: 'load'}); await until(() => window.__game?.ready, 60000); if (K.before) await ev(K.before); ev(s => { window.__game.goto(s) }, K.open).catch(() => 0);
  if (!await until(K.ready, 120000)) { ok(false, '싸움이 열림'); await ctx.close(); continue } await sleep(1500); await ev(K.go).catch(e => log('시작', String(e).slice(0, 120))); await sleep(2500);
  const run = async () => { const a = await ev(K.see); await sleep(+o.sec * 1000); const b = await ev(K.see); return {t: b.t - a.t, d: b.d - a.d} }, r0 = await run(); ok(r0.t > .05 && r0.d > 3, `망가뜨리기 전: ${o.sec}초 동안 싸움 ${r0.t.toFixed(1)}초, 그림 ${r0.d}장`); const e0 = errs.length;
  for (const [name, f] of K.bad) { const n0 = errs.length; if (await ev(`(${f})(${K.on})`).then(() => 0, e => String(e).slice(0, 160))) { ok(false, `${name}: 망가뜨리지 못함(시험을 고쳐야 함)`); continue } await sleep(600); const r = await run(); ok(r.t > r0.t * .3 && r.d > r0.d * .3, `${name}: 망가뜨린 뒤: 싸움 ${r.t.toFixed(1)}초, 그림 ${r.d}장`); ok(errs.length > n0 && errs.length - n0 < 6, `잘못을 숨기지도 되풀이해 쏟지도 않음: 알린 것 ${errs.length - n0}번 ${errs.slice(n0, n0 + 2).join(' / ')}`) }
  log('센 것', JSON.stringify(await ev(() => window.__pace?.slips || null)).slice(0, 400)); ok(e0 === 0, '그 전에는 오류 없음 ' + errs.slice(0, e0).join(' / ')); await ctx.close();
}
log(bad ? `안 된 것 ${bad}곳` : '모두 됨'); clearTimeout(guard); await br.close(); srv.close(); process.exit(bad ? 1 : 0);
