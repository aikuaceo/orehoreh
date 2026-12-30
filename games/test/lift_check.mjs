// 무대 올리기(shared/orient.js)를 흉내 낸 화면 다섯 가지로 확인한다: node test/lift_check.mjs shared/orient.js
import fs from 'node:fs'; import {createRequire} from 'node:module'; let pw; for (const b of ['/usr/local/lib/node_modules/', '/usr/lib/node_modules/', '/opt/']) { try { pw = createRequire(b)('playwright'); break } catch {} } const {chromium} = pw;
const src = fs.readFileSync(process.argv[2], 'utf8').replace('export function createStage', 'window.createStage = function createStage');
const CASES = [
  ['펼친 접는 전화기, 다른 앱의 창 안(아래 끝까지)', {sw: 837, sh: 697, iw: 802, ih: 689, top: 8, want: 44}],
  ['세운 전화기, 다른 앱의 창 안(아래 끝까지)', {sw: 384, sh: 832, iw: 384, ih: 707, top: 125, want: 44}],
  ['눕힌 전화기, 일반 브라우저(단추 줄은 옆)', {sw: 780, sh: 360, iw: 732, ih: 280, top: 80, want: 0}],
  ['세운 전화기, 일반 브라우저(단추 줄 위에서 끝남)', {sw: 360, sh: 780, iw: 360, ih: 652, top: 80, want: 0}],
  ['눕힌 태블릿, 다른 앱의 창 안(아래 끝까지)', {sw: 1280, sh: 800, iw: 1280, ih: 720, top: 80, want: 44}],
];
const b = await chromium.launch(); let bad = 0;
for (const [name, c] of CASES) {
  const ctx = await b.newContext({viewport: {width: c.iw, height: c.ih}, hasTouch: true, userAgent: 'Mozilla/5.0 (Linux; Android 15; SM-F966N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36'});
  const page = await ctx.newPage(); await page.setContent('<!doctype html><body style="margin:0"><div id="stage"></div>');
  await page.evaluate(([sw, sh]) => { Object.defineProperty(screen, 'width', {get: () => sw}); Object.defineProperty(screen, 'height', {get: () => sh}) }, [c.sw, c.sh]);
  await page.addScriptTag({content: src}); await page.evaluate(() => { window.S = window.createStage(document.getElementById('stage'), {mode: 'landscape', fill: 600}) });
  const touch = () => page.evaluate(top => { dispatchEvent(new PointerEvent('pointerup', {pointerType: 'touch', clientX: 100, clientY: 200, screenX: 100, screenY: 200 + top, bubbles: true})) }, c.top);
  await touch(); await page.waitForTimeout(150); const r = await page.evaluate(() => ({pad: window.S.pad, w: Math.round(window.S.w), h: Math.round(window.S.h)}));
  await page.evaluate(() => dispatchEvent(new Event('orientationchange'))); await page.waitForTimeout(200); const r2 = await page.evaluate(() => window.S.pad); await touch(); await page.waitForTimeout(150); const r3 = await page.evaluate(() => window.S.pad);
  const ok = r.pad === c.want && r2 === 0 && r3 === c.want; if (!ok) bad++; console.log((ok ? '[됨] ' : '[안 됨] ') + name + ` → 올림 ${r.pad}(바라는 값 ${c.want}), 무대 ${r.w}×${r.h} · 돌린 직후 ${r2} · 다시 닿은 뒤 ${r3}`); await ctx.close();
}
await b.close(); console.log(bad ? '안 된 것 ' + bad : '모두 됨'); process.exit(bad ? 1 : 0);
