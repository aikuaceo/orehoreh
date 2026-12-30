// 가만히 둔 화면이 1초에 얼마나 일하는가: 캔버스별 그리기 부름과 그린 장 수, 도는 CSS 움직임, 스크립트가 쓴 시간. 세 게임에 모두 쓴다
//   SCR="title,map,brief:chuncheon,deploy:chuncheon" node test/pub.mjs <묶은 폴더> --size 840x412 --dpr 2 --touch --query "q=high&seed=1&notut=1" --time 100 --do tools/perf/rest.mjs --out x.png
export default async ({page, ev, sleep, log}) => {
  await ev(() => {
    const M = window.__rest = {m: new Map(), raf: 0}, name = c => c.id || [...(c.classList || [])].join('.') || c.parentElement?.className || 'cv', hit = c => { const g = M.m.get(c) || M.m.set(c, {n: 0, fr: 0, last: -1}).get(c); g.n++; if (M.raf !== g.last) { g.last = M.raf; g.fr++ } };
    for (const n of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced']) { const q = WebGL2RenderingContext.prototype[n]; WebGL2RenderingContext.prototype[n] = function (...x) { hit(this.canvas); return q.apply(this, x) } }
    for (const n of ['drawImage', 'fillRect', 'clearRect', 'fill', 'stroke', 'fillText', 'strokeText', 'putImageData']) { const q = CanvasRenderingContext2D.prototype[n]; CanvasRenderingContext2D.prototype[n] = function (...x) { hit(this.canvas); return q.apply(this, x) } }
    const beat = () => { M.raf++; setTimeout(beat, 8) }; beat();
    window.__take = async s => { M.m.clear(); const t0 = performance.now(); await new Promise(r => setTimeout(r, s * 1000)); const t = (performance.now() - t0) / 1000;
      return {그림판: [...M.m].sort((a, b) => b[1].n - a[1].n).slice(0, 5).map(([c, v]) => `${name(c)} ${c.width}x${c.height} ${Math.round(v.n / t)}번/초 ${(v.fr / t).toFixed(0)}장/초`), 움직임: document.getAnimations().filter(a => a.playState === 'running').length} };
  });
  const cdp = await page.context().newCDPSession(page); await cdp.send('Performance.enable'); const met = async () => Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map(m => [m.name, m.value])), S = +(process.env.S || 4);
  const take = async n => { const a = await met(), t = Date.now(), r = await ev(s => window.__take(s), S), b = await met(), d = (Date.now() - t) / 1000; log(n.padEnd(20), `스크립트 ${((b.ScriptDuration - a.ScriptDuration) / d * 100).toFixed(0)}% 배치 ${((b.LayoutCount - a.LayoutCount) / d).toFixed(0)}번/초 글자모양 ${((b.RecalcStyleCount - a.RecalcStyleCount) / d).toFixed(0)}번/초 | 움직임 ${r.움직임} | ${r.그림판.join(' · ') || '그리지 않음'}`) };
  await sleep(1500); for (const s of (process.env.SCR || 'title').split(',')) { await ev(q => window.__game.goto(q), s); await sleep(+(process.env.W || 2.2) * 1000); await take(s) }
};
