// 대문(세 게임을 고르는 첫 화면)의 기록관: 이름의 벽에서 한 분을 눌러 기록 쪽을 열고,
//  · 쪽에 늘 보이던 「바로잡기·내리기 요청」 글이 없는지
//  · 출처를 누르면 쪽지가 열리고 그 안에 바로잡기·내리기 안내가 다 보이는지(넘치면 흐림 + 끝까지 굴러감)
//   node test/pub.mjs <대문 묶음> --size 844x390 --dpr 1 --touch --time 60 --do test/hub_rec.mjs --out x.png
export default async function ({page, shot, ev, sleep, log}) {
  let bad = 0; const ok = (t, d = '') => log('  [됨] ' + t + (d ? ' ' + d : '')), no = (t, d = '') => { bad++; log('  [안 됨] ' + t + (d ? ' ' + d : '')) };
  await page.waitForSelector('#wall button', {timeout: 20000}); await sleep(600);
  const N = +(process.env.N || 6), total = await ev(() => document.querySelectorAll('#wall button').length); let opened = 0, sheets = 0, over = 0;
  for (let k = 0; k < N; k++) {
    const i = Math.floor(k * (total - 1) / Math.max(1, N - 1)); await ev(i => document.querySelectorAll('#wall button')[i].click(), i);
    try { await page.waitForSelector('#over .rec-pg', {timeout: 8000}) } catch { no('이름 ' + i + ' 을 눌러도 기록이 열리지 않음'); continue }
    await sleep(900); opened++;
    const st = await ev(() => { const vis = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 2 && r.height > 2 && c.visibility !== 'hidden' && c.display !== 'none' && +c.opacity > .05 };
      const txt = [...document.querySelectorAll('#over .rec-pg *')].filter(e => e.children.length === 0 && vis(e)).map(e => e.textContent).join(' | ');
      return {ask: /바로잡기·내리기 요청|내리기 요청/.test(txt), src: !!document.querySelector('#over .rec-src .hit, #over .rec-src button'), name: document.querySelector('#over .rec-pg h2, #over .rec-pg h1')?.textContent?.slice(0, 12)} });
    if (st.ask) no('쪽에 「바로잡기·내리기 요청」 글이 아직 보임', st.name || '');
    if (st.src) {
      const b = await ev(() => { const e = document.querySelector('#over .rec-src .hit, #over .rec-src button'), r = e.getBoundingClientRect(); return {x: r.x + r.width / 2, y: r.y + r.height / 2} });
      await page.touchscreen.tap(b.x, b.y); await sleep(500);
      const sh = await ev(() => { const s = document.querySelector('#over .rec-sheet'); if (!s) return null; const roll = s.querySelector('.rec-roll'), R = roll.getBoundingClientRect(), ps = [...s.querySelectorAll('.rec-srcnote p')], q = ps.find(p => p.textContent.includes('내리기를 바라시면')), last = ps[ps.length - 1];
        const inb = e => { if (!e) return false; const r = e.getBoundingClientRect(); return r.top >= R.top - 1 && r.bottom <= R.bottom + 1 && r.left >= R.left - 1 && r.right <= R.right + 1 };
        return {n: s.querySelectorAll('.rec-links li').length, ask: inb(q), last: inb(last), over: Math.round(roll.scrollHeight - roll.clientHeight), mask: getComputedStyle(roll).maskImage || getComputedStyle(roll).webkitMaskImage} });
      if (!sh) no('출처를 눌러도 쪽지가 열리지 않음', st.name || '');
      else { sheets++; if (sh.over > 2) { over++; if (!sh.mask || sh.mask === 'none') no('쪽지가 넘치는데 아래가 흐려지지 않음', `${sh.n}곳 ${sh.over}px`) } else if (!sh.ask || !sh.last) no('쪽지 안의 바로잡기·내리기 안내가 다 보이지 않음', JSON.stringify(sh));
        if (sheets === 1) await shot('sheet'); if (sh.n >= 3 && !process.env._s3) { process.env._s3 = '1'; await shot('sheet3') }
        await ev(() => document.querySelector('#over .rec-sheet .rec-btn, #over .rec-slip > button')?.click()); await sleep(350);
        if (await ev(() => !!document.querySelector('#over .rec-sheet'))) { await page.keyboard.press('Escape'); await sleep(300) } }
    }
    if (k === 0) await shot('page');
    for (let t = 0; t < 4 && await ev(() => document.getElementById('over').classList.contains('on')); t++) { await page.keyboard.press('Escape'); await sleep(450) }
    if (await ev(() => document.getElementById('over').classList.contains('on'))) { no('기록관이 닫히지 않음'); break }
  }
  if (opened && !bad) ok(`이름 ${opened}개를 열어 봄: 늘 보이던 요청 글 없음, 출처 쪽지 ${sheets}장(넘친 것 ${over})에 안내가 다 있음`);
  log(bad ? `안 된 것 ${bad}` : '모두 됨'); if (bad) throw new Error('hub_rec ' + bad);
}
