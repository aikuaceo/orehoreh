// 보이지 않는데 눌리는 단추가 있는가: 세 게임의 화면을 차례로 지나며, 투명한데(보이는 정도 5% 밑) 그 자리를 누르면 받는 단추를 모두 적는다. 나타나는 중이라 잠깐 투명한 것은 넘긴다(0.7초)
//   node test/pub.mjs <묶은 폴더> --size 844x390 --dpr 1 --touch --query "q=low&seed=1&notut=1&mute=1" --time 170 --do test/unseen.mjs      (1분쯤)
// 가림을 opacity 와 pointer-events:none 으로 하면, 그 안의 단추에 따로 pointer-events:auto 가 걸려 있을 때 보이지 않는 채로 눌린다.
// 무명의 처음 이긴 장에서 아직 뜨지 않은 '이날의 기록'이 눌려, 싸우던 손이 그날의 결과를 읽기도 전에 넘겨 버렸다(2027년 1월).
export default async ({page, sleep, log}) => {
  const ev = f => page.evaluate(f).catch(() => null), until = async (f, n = 300) => { for (let i = 0; i < n; i++) { if (await ev(f)) return true; await sleep(120) } log('!! 그 화면에 가지 못함', f.slice(0, 90)); lost++; return false }; let lost = 0;
  const g = await ev(() => location.pathname.includes('/g1') || window.__game?.app?.art ? 'g1' : window.__game?.ctx ? 'g2' : 'g3');
  await page.evaluate(() => {
    for (const k of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) { const o = WebGL2RenderingContext.prototype[k]; WebGL2RenderingContext.prototype[k] = function (...a) { if (!window.__nodraw) return o.apply(this, a) } } window.__nodraw = true;
    const U = window.__unseen = {at: '', all: {}}, name = e => { const P = []; for (let p = e; p && P.length < 4 && p !== document.body; p = p.parentElement) P.push((p.id ? '#' + p.id : '') + [...p.classList].slice(0, 4).map(c => '.' + c).join('') || p.tagName.toLowerCase()); return P.join(' < ') + ' "' + (e.getAttribute('aria-label') || e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 24) + '"' };
    const shown = e => { let o = 1; for (let p = e; p && p !== document.documentElement; p = p.parentElement) { const s = getComputedStyle(p); o *= +s.opacity; if (s.visibility === 'hidden') return 0 } return o };
    let last = 0; const on = new Map(); const look = t => { requestAnimationFrame(look); if (t - last < 70) return; last = t; const now = new Set();
      for (const e of document.querySelectorAll('button,.hit,[role=button],.btn,a[href]')) { const r = e.getBoundingClientRect(); if (r.width < 6 || r.height < 6) continue; const x = r.x + r.width / 2, y = r.y + r.height / 2; if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) continue; if (getComputedStyle(e).pointerEvents === 'none') continue; const h = document.elementFromPoint(x, y); if (!h || !(h === e || e.contains(h))) continue; if (shown(e) < .05 && !e.matches('.hud-pause') /* 저격수: 탄을 따라가는 장면에서는 글씨를 모두 걷지만, '멈춤'은 늘 같은 자리에서 듣게 일부러 남겨 두었다 */) now.add(e) }
      for (const e of now) { const q = on.get(e) || {t, at: U.at}; on.set(e, q); const ms = Math.round(t - q.t), k = q.at + ' | ' + name(e); U.all[k] = Math.max(U.all[k] || 0, ms) } for (const e of [...on.keys()]) if (!now.has(e)) on.delete(e) }; requestAnimationFrame(look); return 1 });
  const at = s => page.evaluate(s => { window.__unseen.at = s; return 1 }, s), go = async (s, ms = 1500) => { await at(s); await ev(`__game.goto('${s}'),1`); await sleep(ms) };
  if (g === 'g1') {
    for (const s of ['title', 'map', 'codex', 'archive', 'barracks:men', 'settings', 'brief:chuncheon', 'deploy:chuncheon', 'endless']) await go(s);
    await at('이야기'); await ev(() => { __game.app.go('battle', {id: 'chuncheon', skipGuide: true}, {wipe: false}); return 1 }); await sleep(5000); await at('전투'); await ev(() => { __game.app.go('battle', {id: 'daejeon', skipStory: true, skipGuide: true}, {wipe: false}); return 1 }); await until(`(__game.app.cur?.battle?.state?.t||0)>2`); await sleep(1500);
    await at('멈춤 창'); await ev('__game.app.cur.hide(),1'); await sleep(1200); await at('이긴 뒤'); await ev(() => { [...document.querySelectorAll('button')].find(b => /이어서 싸우기/.test(b.textContent))?.click(); return 1 }); await sleep(600); await ev('__game.win(),1'); await sleep(9000); await go('result:chuncheon', 6000); await go('ending', 4000);
  } else if (g === 'g2') {
    for (const s of ['title', 'map', 'brief:chuncheon', 'town', 'armory', 'archive', 'settings']) await go(s, 1300);
    await at('임무 여는 장면'); await ev(`__game.goto('mission:chuncheon'),1`); const M = '__game.ctx.screen.m()'; await until(`__game.state.screen==='mission'&&!!${M}`); await sleep(2500); await ev(`${M}.skipIntro?.(),1`); await at('싸움'); await until(`${M}.fightT>1.5`); await sleep(800);
    await at('조준경'); await ev(`${M}.tapAim(innerWidth/2,innerHeight*.4),1`); await until(`document.querySelector('.hud')?.dataset.mode==='scope'`, 60); await sleep(2500); await at('스스로 싸움'); await ev(`${M}.autoplay?.(true),1`); await sleep(9000); await at('진 뒤'); await ev('__game.lose(),1'); await sleep(3000); await go('result:chuncheon', 6000);
  } else {
    for (const s of ['title', 'scroll', 'party', 'growth', 'arts', 'gear', 'village', 'archive', 'nations', 'story:pre:chuncheon']) { if (s !== 'title') await ev('__game.rich(.5),1'); await go(s, 1400) } await ev('window.__fast=false,1'); await go('title', 4500);
    const field = `!!__game.app.field&&__game.state.screen==='field'&&!__game.state.busy`;
    await at('싸움'); await ev(() => { delete __game.P.prog.cleared.chuncheon; __game.goto('field:chuncheon'); return 1 }); await until(field); await sleep(2500); await at('필살기'); await ev(() => { const f = __game.app.field; f.addGauge?.(100); f.ult?.(); return 1 }); await sleep(3500);
    await at('처음 이긴 뒤'); await ev('(window.__fast=false,__game.win()),1'); await until(`!!document.querySelector('#scene .rs')`, 120); await sleep(7000); await ev(`__result?.rec?.(),1`); await sleep(3000); await at('쓰러진 뒤'); await go('revive:chuncheon', 2500); await go('reward:chuncheon', 3000);
  }
  const all = Object.entries(await ev('__unseen.all') || {}).sort((a, b) => b[1] - a[1]), long = all.filter(x => x[1] >= 700); for (const [k, ms] of all) log(ms >= 700 ? '!!' : '  ', ms + 'ms', k);
  log(long.length || lost ? `안 된 것 ${long.length + lost}` : '모두 됨', g, `(0.7초 넘게 보이지 않는 채로 눌리는 단추 ${long.length}개)`); if (long.length || lost) throw Error('안 된 것이 있음');
};
