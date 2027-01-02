// 저격수(2안)가 아주 느린 기계에서 스스로 가볍게 그리는가(g2/js/core/gfx.js 의 autoScale)
//   node test/pub.mjs <묶은 g2 폴더> --size 752x788 --dpr 1 --touch --query "q=low&seed=1&notut=1" --time 150 --do test/g2_slow.mjs
// 앞: 장마다 걸린 시간을 지어 넣어 셈만 본다. 뒤: 그래픽 칩이 없는 이 셈틀에서 그대로 싸우게 두고, 스스로 낮추는지 본다.
export default async ({page, sleep, log}) => {
  let bad = 0; const must = (ok, what, more = '') => { if (!ok) bad++; log(ok ? '좋음  ' : '!! 안 됨  ', what, more) }, M = '__game.ctx.screen.m()';
  const open = async id => { await page.evaluate(id => { __game.autoplay(true); window.__go = 0; Promise.resolve(__game.goto('mission:' + id)).then(() => window.__go = 1) }, id);
    for (let i = 0; i < 300; i++) { if (await page.evaluate(`!!(window.__go&&__game.ctx.screen&&__game.ctx.screen.m&&${M}&&${M}.phase)`)) break; await sleep(200) } await page.evaluate(`${M}.skipIntro&&${M}.skipIntro(),__game.autoplay(true),1`) };
  await open('chuncheon'); await page.evaluate(`${M}.pause(true)`); await sleep(1500);
  const r = await page.evaluate(() => {
    const g = __game.ctx.screen.m().gfx, feed = (ms, n) => { for (let i = 0; i < n; i++) g.autoScale(ms, 16.7); return +g.scale.toFixed(2) }, o = {}; g.scale = 1; g.resize(g.vp); g.half = false; o.w = g.w;
    o.once = feed(700, 1); feed(16.7, 5); o.five = feed(900, 5); feed(16.7, 20); o.again = feed(900, 5); feed(16.7, 20);    // 잠깐 걸린 것: 그대로 두어야 한다. 느린 장 하나는 빠른 장 넷이 지운다
    o.short = feed(300, 8); feed(16.7, 32); feed(200, 4); o.open = feed(16.7, 40 + 45);                                 // 여섯 장이 넘어도 4초가 안 되면 아직 두고 본다. 임무를 연 처음 몇 초에 0.2초짜리 서너 장이 섞이는 것도 그대로 둔다
    o.jam = feed(900, 6); o.w2 = g.w; o.back = feed(16.7, 45); o.w4 = g.w;                                                // 잇달아 여섯 장: 가장 낮게. 그 뒤 45장이 빠르면 곧바로 처음대로
    o.mix = 0; for (let i = 0; i < 8; i++) { feed(900, 1); o.mix = feed(16.7, 1) } feed(16.7, 45);                        // 느린 장 사이에 빠른 장이 섞여도(그림자를 새로 그리지 않는 장) 알아챈다
    o.third = feed(900, 6); o.stay = feed(16.7, 45); o.more = feed(5000, 30);                                             // 세 번째부터는 곧바로 되돌리지 않는다. 그 밑으로는 내리지 않는다
    o.up = feed(16.7, 45 * 60); o.w3 = g.w; o.top = feed(16.7, 45 * 200); g.scale = 1; g.resize(g.vp); o.mid = feed(60, 45);
    g.scale = 1; g.resize(g.vp); g.half = true; o.save = feed(66.7, 45); g.half = false; return o });                    // 절전 상태(30장)에서 1초 15장이면 크게 한 걸음
  must(r.once === 1 && r.five === 1 && r.again === 1 && r.short === 1 && r.open === 1, '잠깐 걸린 것으로는 해상도를 깎지 않음', JSON.stringify(r));
  must(r.jam === .55 && r.w2 < r.w * .6 && r.more === .55, `잇달아 느리면 곧바로 가장 낮은 해상도 (${r.w} → ${r.w2})`); must(r.back === 1 && r.w4 === r.w, `잠깐의 일이었으면 곧바로 되돌아옴 (${r.w2} → ${r.w4})`); must(r.mix === .55, '느린 장 사이에 빠른 장이 섞여도 알아챔'); must(r.third === .55 && r.stay === .55, '한 임무에서 세 번째부터는 곧바로 되돌리지 않음');
  must(r.up > .9 && r.w3 > r.w * .9 && r.top === 1, `계속 빠르면 조금씩 되돌아옴 (.55 → ${r.up} → ${r.top})`); must(r.mid < 1 && r.mid > .55, '조금 느릴 때는 조금씩 낮춤', r.mid); must(r.save > .7 && r.save < .8, '절전 상태에서도 느린 만큼 낮춤', r.save);
  // 그대로 싸우게 둔다
  await open('chuncheon'); const t0 = Date.now(), say = () => page.evaluate(`(function(){var m=${M},s=m.gfx.stats();return [s.scale,s.res,+m.t.toFixed(1)]})()`); let a = await say(), b = a; for (let i = 0; i < 40 && b[0] > .56; i++) { await sleep(1000); b = await say() }
  const ms = await page.evaluate(() => new Promise(r => { const t = []; const f = x => { t.push(x); t.length > 8 ? r(Math.round((t[8] - t[0]) / 8)) : requestAnimationFrame(f) }; requestAnimationFrame(f) }));
  log(`느린 셈틀에서: ${a.join(' ')} → ${b.join(' ')} (${Math.round((Date.now() - t0) / 1000)}초 만에), 지금 한 장에 ${ms}ms`); must(b[0] < 1, '느린 셈틀에서 스스로 해상도를 낮춤'); must(await page.evaluate('Object.keys(__pace.slips).length') === 0, '넘긴 잘못 없음');
  log(bad ? `안 된 것 ${bad}` : '모두 됨'); if (bad) throw Error('안 된 것이 있음');
};
