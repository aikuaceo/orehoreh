// 저격수: 임무를 마치거나 떠난 뒤 다음 화면의 음악이 이어지는가. 앞의 임무를 치우는 일이 0.2초 늦게 돌면서 결과 화면이 막 튼 음악까지 끄던 것(처음 판부터 2027년 1월까지)
//   node test/pub.mjs <묶은 폴더> --size 844x390 --dpr 1 --touch --query "q=low&seed=1&notut=1" --time 170 --do test/g2_song.mjs      (40초쯤)
export default async ({page, sleep, log}) => {
  const ev = f => page.evaluate(f).catch(() => null), M = '__game.ctx.screen.m()'; let bad = 0;
  const until = async (f, n = 500) => { for (let i = 0; i < n; i++) { if (await ev(f) === true) return true; await sleep(120) } log('!! 기다리다 그침', f.slice(0, 110)); bad++; return false }, press = t => ev(`(()=>{const b=[...document.querySelectorAll('button')].filter(b=>b.textContent.trim()===${JSON.stringify(t)}&&b.getClientRects().length).at(-1);b?.click();return !!b})()`);
  await ev(() => { for (const k of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) { const o = WebGL2RenderingContext.prototype[k]; WebGL2RenderingContext.prototype[k] = function (...a) { if (!window.__nodraw) return o.apply(this, a) } } window.__nodraw = true; return 1 });
  await page.touchscreen.tap(8, 8); await ev('__game.ctx.audio.init(),1');
  const open = async id => { await ev(`__game.goto('mission:${id}'),1`); await until(`__game.state.screen==='mission'&&!!${M}&&!!${M}.started`); await ev(`${M}.skipIntro?.(),1`); await until(`${M}.fightT>1`) }, hear = async (what, want) => { await sleep(1500); const L = []; for (let i = 0; i < 4; i++) { L.push(await ev('__game.ctx.audio.now')); await sleep(600) } const ok = L.every(n => n === want); if (!ok) bad++; log(ok ? '됨  ' : '안 됨', what.padEnd(28), L.join(' '), ok ? '' : `(바라는 것 ${want})`) };
  await open('chuncheon'); await ev('__game.win(),1'); await until(`__game.ctx.name==='result'`); await hear('이긴 뒤 결과 화면', 'victory');
  await open('seoul'); await ev('__game.lose(),1'); await until(`/물러났/.test(document.querySelector('#over h3')?.textContent||'')`); await sleep(3200); await press('여기서 마치기'); await until(`__game.ctx.name==='result'`); await hear('진 뒤 결과 화면', 'story_sad');
  await open('chuncheon'); await ev('__game.back(),1'); await sleep(600); await press('작전 지도로'); await sleep(900); await press('돌아가기'); await until(`__game.ctx.name==='map'`); await hear('멈춤 창에서 지도로', 'map');
  await open('chuncheon'); await sleep(1500); const b = await ev('__game.ctx.audio.now'); if (!b) bad++; log(b ? '됨  ' : '안 됨', '다시 연 임무의 음악', b);
  const slips = Object.keys(await ev('__pace.slips') || {}); if (slips.length) { bad++; log('넘긴 잘못', slips.join(' ')) } log(bad ? `안 된 것 ${bad}` : '모두 됨', 'g2'); if (bad) throw Error('안 된 것이 있음');
};
