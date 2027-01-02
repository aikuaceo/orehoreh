// 방어선(1안)이 느린 전화기에서 스스로 가볍게 그리는가, 멈춤 창 뒤에서 헛되이 그리지 않는가(g1/js/battle.js 의 tune 과 rest)
//   node test/pub.mjs <묶은 g1 폴더> --size 844x390 --dpr 1 --touch --query "seed=1&notut=1&mute=1" --time 150 --do test/g1_slow.mjs      (1분쯤)
// ① 멈춤 창이 떠 있는 동안에는 1초에 다섯 장만 그리고(시계가 서 있다), 닫으면 곧바로 제 빠르기로  그동안 전화기를 접거나 펴면 바로 다시 그린다  ② 싸움 앞의 이야기에서도 느리면 낮춘다  ③ 낮춘 것이 여덟 판마다 화면을 새로 연 뒤에도 이어진다  ④ 이야기는 싸움보다 가벼우므로, 이야기가 부드럽다고 낮춰 둔 것을 올리지는 않는다
export default async ({page, sleep, log}) => {
  let bad = 0; const must = (ok, what, more = '') => { if (!ok) bad++; log(ok ? '좋음  ' : '!! 안 됨  ', what, more) }, until = async (f, n = 300) => { for (let i = 0; i < n; i++) { if (await page.evaluate(f).catch(() => 0)) return true; await sleep(150) } return false };
  const B = '__game.app.cur.battle', free = () => page.evaluate(() => Object.defineProperty(Navigator.prototype, 'webdriver', {get: () => false, configurable: true}));      // 시험 중이라고 알면 스스로 낮추지 않는다
  const rate = s => page.evaluate(async s => { const b = __game.app.cur.battle, o = b.view.draw, T = b.state.t; let n = 0; b.view.draw = function (...a) { n++; return o.apply(this, a) }; const t = performance.now(); await new Promise(r => setTimeout(r, s * 1000)); b.view.draw = o; return {장: +(n / (performance.now() - t) * 1000).toFixed(1), 시계: +(b.state.t - T).toFixed(1)} }, s);
  const now = () => page.evaluate(() => { const b = __game.app.cur.battle; return {t: +b.state.t.toFixed(1), rs: +b.view.rs.toFixed(2), 깊이: b.view.depQ, 둔것: __game.app.tuned} });
  const go = (id, story) => page.evaluate(([id, story]) => { __game.app.go('battle', {id, skipStory: !story, skipGuide: true}, {wipe: false}); return 1 }, [id, story]).catch(() => 0);
  const nodraw = () => page.evaluate(() => { for (const n of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) { const o = WebGL2RenderingContext.prototype[n]; WebGL2RenderingContext.prototype[n] = function (...a) { if (!window.__nodraw) return o.apply(this, a) } } window.__nodraw = true }); await nodraw();      // 그래픽 칩이 없는 셈틀에서도 빠르기를 견줄 수 있게 진짜 그리기는 끈다
  // ① 멈춤 창
  await go('chuncheon', false); await until(`(${B}?.state?.t||0)>1`); const p0 = await rate(4); await page.evaluate('__game.app.cur.hide()'); await sleep(700); const p1 = await rate(5);
  await page.evaluate(() => { const v = __game.app.cur.battle.view, r = v.resize, d = v.draw; window.__late = []; let at = 0; v.resize = function (...a) { at = performance.now(); return r.apply(this, a) }; v.draw = function (...a) { if (at) { window.__late.push(Math.round(performance.now() - at)); at = 0 } return d.apply(this, a) }; window.__undo = () => { v.resize = r; v.draw = d } });
  for (const [width, height] of [[752, 788], [844, 390], [752, 788], [844, 390], [700, 700], [844, 390]]) { await page.setViewportSize({width, height}); await sleep(430 + width % 7 * 31) } await sleep(400); const late = await page.evaluate('(__undo(),__late)'); must(late.length >= 5 && Math.max(...late) < 60, '창이 떠 있는 동안 접거나 펴면 바로 다시 그림', `그릴 때까지 ${late.join(', ')}ms`);
  await page.evaluate(() => { const b = [...document.querySelectorAll('button')].find(x => /이어서 싸우기/.test(x.textContent)); b.click(); return 1 }); await sleep(900); const p2 = await rate(4);
  must(p1.시계 === 0 && p1.장 > 1 && p1.장 <= 6 && p0.장 > 12, '멈춤 창 뒤에서는 1초에 여섯 장 안쪽', JSON.stringify([p0, p1, p2])); must(p2.시계 > .5 && p2.장 > p0.장 * .6, '창을 닫으면 제 빠르기로 이어짐');
  // ② 이야기에서부터 느린 전화기(한 장에 0.2초)
  await free(); await go('chuncheon', true); await until(`!!(${B}?.view?.play&&__game.app.cur.player)`); await sleep(1500); const a = await now(); await page.evaluate(() => { const f = () => { const t = performance.now(); while (performance.now() - t < 200); requestAnimationFrame(f) }; requestAnimationFrame(f) }); await sleep(13000); const b = await now();
  must(b.t < 2 && (b.rs < a.rs || b.깊이 !== a.깊이), '싸움 앞의 이야기에서도 낮춤', JSON.stringify([a, b])); must(!!b.둔것, '낮춘 것을 적어 둠');
  // ③ 화면을 새로 연다
  await page.evaluate(() => { window.__old = 1; __pace.renew({screen: 'map', params: {}}); return 1 }).catch(() => 0); await sleep(1500); await until('!!(window.__game&&__game.ready&&!window.__old)'); await sleep(500); await go('daejeon', false); await until(`(${B}?.state?.t||0)>.2`); const c = await now();
  must(JSON.stringify(c.둔것) === JSON.stringify(b.둔것) && c.rs <= b.rs + .01 && c.깊이 === b.깊이, '화면을 새로 연 뒤에도 낮춘 채로 이어짐', JSON.stringify(c)); 
  // ④ 낮춰 둔 채 이야기가 부드럽게 흐른다
  await free(); await nodraw(); await page.evaluate(() => { __game.app.tuned = {q: 'mid', rs: .7225, half: false}; return 1 }); await go('chuncheon', true); await until(`!!(${B}?.view?.play&&__game.app.cur.player)`); const d0 = await now(); await sleep(15000); const d = await now();
  must(d.t < 2 && d0.rs < .75 && d.rs <= d0.rs + .001, '이야기에서는 올리지 않음', JSON.stringify([d0, d])); must(await page.evaluate('Object.keys(__pace.slips).length') === 0, '넘긴 잘못 없음');
  log(bad ? `안 된 것 ${bad}` : '모두 됨'); if (bad) throw Error('안 된 것이 있음');
};
