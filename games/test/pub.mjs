// 묶은 폴더를 게시한 것과 똑같이 열어 본다: node pub.mjs <묶은 폴더> --size 844x390 --dpr 1.5 --touch --do 순서.mjs --out a.png --time 60 [--query q]
// 게임 폴더가 아니라 assemble.mjs 가 만든 폴더만 읽으므로, 빠진 파일이 있으면 여기서 드러난다. 순서.mjs 는 shot.mjs 와 같은 꼴.
import {createRequire} from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import {fileURLToPath, pathToFileURL} from 'url';
const H = path.dirname(fileURLToPath(import.meta.url)); let pw; for (const b of ['/usr/local/lib/node_modules/', '/usr/lib/node_modules/', '/opt/', H + '/']) { try { pw = createRequire(b)('playwright'); break; } catch {} }
const a = process.argv.slice(2), dir = path.resolve(a[0]), o = {size: '844x390', dpr: '1', time: '60', out: '/tmp/pub.png', wait: 'window.__game&&window.__game.ready'};
for (let i = 1; i < a.length; i++) if (a[i].startsWith('--')) { const k = a[i].slice(2); o[k] = a[i + 1] && !a[i + 1].startsWith('--') ? a[++i] : true; }
const src = fs.readFileSync(path.join(H, 'serve.mjs'), 'utf8'), CSP = src.match(/const CSP="([^"]+)"/)[1];
const T = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.css': 'text/css; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.gif': 'image/gif', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.otf': 'font/otf', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.mp4': 'video/mp4', '.webm': 'video/webm', '.wasm': 'application/wasm', '.txt': 'text/plain; charset=utf-8', '.md': 'text/plain; charset=utf-8', '.csv': 'text/csv; charset=utf-8', '.xml': 'application/xml', '.ico': 'image/x-icon'};
let bytes = 0; const miss = new Set(), BASE = '/_f/v1/';
const srv = http.createServer((q, r) => {
  // 게시된 화면은 주소 맨 위가 아니라 /_f/<판>/ 아래에서 열린다. '../' 가 하나 많으면 여기서 드러난다(맨 위에서 열면 브라우저가 남는 '../' 를 눈감아 준다)
  const u = decodeURIComponent(q.url.split('?')[0]); if (!u.startsWith(BASE)) { if (u !== '/favicon.ico') miss.add('폴더 밖을 부름 ' + u); r.writeHead(403); return r.end(); }
  let f = path.join(dir, u.slice(BASE.length)); if (!path.resolve(f).startsWith(dir)) { r.writeHead(403); return r.end(); }
  try { if (fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); const t = T[path.extname(f).toLowerCase()]; if (!t) { r.writeHead(415); return r.end(); } const s = fs.readFileSync(f); bytes += s.length; r.writeHead(200, {'content-type': t, 'content-security-policy': CSP}); r.end(s); }
  catch { miss.add(q.url); r.writeHead(404); r.end('404'); }
}); await new Promise(r => srv.listen(0, '127.0.0.1', r)); const port = srv.address().port;
const killer = setTimeout(() => { console.log('시간 초과 ' + o.time + '초'); process.exit(2); }, +o.time * 1000), [w, h] = o.size.split('x').map(Number);
const b = await pw.chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']});
const ctx = await b.newContext({viewport: {width: w, height: h}, deviceScaleFactor: +o.dpr, hasTouch: !!o.touch, isMobile: !!o.touch});
// 그림을 찍는 동안만 게임의 화면 갱신을 멈춘다(붐비는 기계에서 그리기가 쉬지 않으면 사진이 60초 넘게 밀린다)
await ctx.addInitScript(() => { const raf = window.requestAnimationFrame.bind(window); let hold = false, q = []; window.requestAnimationFrame = cb => hold ? (q.push(cb), 1e9 + q.length) : raf(cb); window.__hold = v => { hold = !!v; if (!v) { const p = q; q = []; p.forEach(cb => raf(cb)); } }; });
const page = await ctx.newPage(); let errs = 0;
page.on('console', m => { const t = m.text(); if (m.type() === 'error' && !/GL Driver Message|GPU stall/.test(t)) { errs++; console.log('[error]', t.slice(0, 400)); } });
page.on('pageerror', e => { errs++; console.log('[pageerror]', String(e.stack || e).slice(0, 700)); });
const sleep = ms => new Promise(r => setTimeout(r, ms)), t0 = Date.now(); await page.goto(`http://127.0.0.1:${port}${BASE}${o.query ? '?' + o.query : ''}`, {waitUntil: 'load'});
let ok = false; while (Date.now() - t0 < (+o.time - 6) * 1000) { try { ok = await page.evaluate(`(async()=>!!(await (${o.wait})))()`); } catch {} if (ok) break; await sleep(120); }
console.log(ok ? `열림 ${((Date.now() - t0) / 1000).toFixed(1)}초, 받은 양 ${(bytes / 1048576).toFixed(1)}MB` : '[기다림 초과] ' + o.wait);
const shot = async n => { const f = n ? o.out.replace(/\.png$/, '_' + n + '.png') : o.out; await page.evaluate(()=>new Promise(r=>{let n=0;const f=()=>{++n>=3?r():requestAnimationFrame(f)};requestAnimationFrame(f);setTimeout(r,12000)})).catch(()=>{}); await page.evaluate('window.__hold&&window.__hold(1)').catch(() => {}); for (let k = 0; k < 3; k++) try { await page.screenshot({path: f, timeout: 60000, animations: 'disabled'}); console.log('saved', f); break; } catch (e) { console.log('[그림 못 찍음]', f, String(e).slice(0, 60)); } await page.evaluate('window.__hold&&window.__hold(0)').catch(() => {}); }, ev = (s, x) => page.evaluate(s, x);
if (o.do) await (await import(pathToFileURL(path.resolve(o.do)))).default({page, shot, ev, sleep, log: console.log}); else await shot();
console.log(`없는 파일 ${miss.size}`, [...miss].slice(0, 12).join(' ')); console.log(`오류 ${errs}, 모두 받은 양 ${(bytes / 1048576).toFixed(1)}MB`); clearTimeout(killer); await b.close(); srv.close(); process.exit(errs ? 1 : 0);
