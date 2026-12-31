// 기록 책(세 게임 공통, shared/record_ui.js)을 손가락으로 넘길 때:
//   ① 빈 곳을 눌러 쪽을 넘긴 바로 그 손길이, 새로 온 쪽의 같은 자리에 있는 단추(기억하기·출처)까지 누르지 않는가
//   ② 단추를 바로 누르면 여전히 눌리는가
//   B=chuncheon node test/pub.mjs <묶은 폴더> --size 384x707 --dpr 1 --touch --query "q=low&seed=1&notut=1" --time 100 --do test/rec_ghost.mjs --out x.png
// 새 쪽에서 단추가 놓일 자리를 먼저 재고, 앞쪽으로 돌아가 바로 그 자리를 누른다. 기록 책은 제 안의 눌림을 밖으로 내보내지 않으므로 창의 맨 위(capture)에서 본다.
export default async ({page, shot, ev, sleep, log}) => {
  const B = process.env.B || 'chuncheon'; let bad = 0; const no = (w, ...a) => { bad++; log('  [안 됨]', w, ...a) }, ok = (w, ...a) => log('  [됨]', w, ...a);
  const until = async (fn, ms = 20000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { const v = await fn(); if (v) return v; await sleep(200) } return null };
  await sleep(600); await until(() => ev(() => !!window.__game && window.__game.ready !== false), 40000); /* 1안은 지도와 그림을 다 받아야 준비가 끝난다(그 전에 부르면 빈 값에서 넘어진다) */ const g = await ev(() => window.__game.CH ? 'g3' : window.__game.app ? 'g1' : 'g2');
  if (g === 'g3') { await ev(() => { const G = window.__game; G.rich(.14); G.P.prog.loop = false; G.P.set.autoNext = false; G.goto('result:' + G.P.prog.cur) }); const got = await until(() => ev(() => { const G = window.__game; if (G.state.screen === 'story') window.__story?.end?.(true); return !!document.querySelector('#scene .rs:not(.out)') && !!window.__result }), 60000); if (!got) { no('결과 화면이 뜨지 않음'); return } await sleep(1200); await ev(() => { window.__result.rec() }) }
  else { await ev(b => { window.__game.goto('result:' + b) }, B); await sleep(4200); const b = await ev(() => { const e = [...document.querySelectorAll('button')].filter(x => /이 전투의 (사람들|기록)|이날의 기록/.test(x.textContent) && x.offsetParent)[0]; if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] }); if (!b) { no('기록으로 가는 단추가 없음'); return } await page.touchscreen.tap(...b) }
  if (!(await until(() => ev(() => !!document.querySelector('.rec-view'))))) { no('기록 책이 열리지 않음'); return } await sleep(1800);
  await ev(() => { window.__clicks = []; window.addEventListener('click', e => { const b = e.target.closest?.('button,a,label,input'); if (!b) return; const o = {n: (b.textContent || b.getAttribute('aria-label') || b.className || '').toString().trim().slice(0, 24), went: true}; window.__clicks.push(o); setTimeout(() => { o.went = !e.defaultPrevented }, 0) }, true) });
  const sig = () => ev(() => (document.querySelector('.rec-view')?.innerText || '').replace(/\s+/g, ' ').slice(0, 90));
  const btns = () => ev(() => [...document.querySelector('.rec-view').querySelectorAll('button,a,label,input')].map(e => { const r = e.getBoundingClientRect(); return {x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2), w: r.width, h: r.height, name: (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 16)} }).filter(r => r.w > 8 && r.h > 8 && r.x > 0 && r.y > 0 && r.x < innerWidth && r.y < innerHeight));
  const blank = (x, y) => ev(([x, y]) => { const e = document.elementFromPoint(x, y); return !!e && !!e.closest('.rec-view') && !e.closest('button,a,input,label,[role=slider]') }, [x, y]);
  /** 쪽 넘김이 끝나 단추 자리가 가만히 있을 때까지 기다린다 */ const calm = async () => { let was = ''; for (let i = 0; i < 16; i++) { await sleep(220); const now = JSON.stringify([await sig(), (await btns()).map(b => [b.x, b.y])]); if (now === was) return; was = now } };
  for (let i = 0; i < 10 && !(await ev(() => !!document.querySelector('.rec-view .rec-pg'))); i++) { await page.keyboard.press('ArrowRight'); await sleep(700) }      // 세는 쪽·고개 숙이는 쪽을 지나 책의 첫 쪽까지
  if (!(await ev(() => !!document.querySelector('.rec-view .rec-pg')))) { no('책의 쪽이 나오지 않음'); return } await calm();
  let tried = 0, ghost = 0, turned = 0;
  for (let k = 0; k < 20; k++) {
    const s0 = await sig(); await page.keyboard.press('ArrowRight'); await calm(); const s1 = await sig(); if (s1 === s0) break;      // 마지막 쪽
    const L = await btns(); await page.keyboard.press('ArrowLeft'); await calm(); let did = false; if ((await sig()) !== s0) continue;      // 돌아갈 수 없는 쪽(세는 쪽, 고개 숙이는 쪽)은 지나간다
    for (const b of L) { if (!(await blank(b.x, b.y))) continue; await ev(() => { window.__clicks.length = 0 }); await page.touchscreen.tap(b.x, b.y); await sleep(250); const c = (await ev(() => window.__clicks.slice())).filter(q => q.went); await calm(); tried++; const s2 = await sig(); did = s2 !== s0; if (did) turned++;
      // 쪽이 넘어갔는데 단추까지 눌렸으면 그것이 겹친 눌림이다. 쪽이 넘어가지 않았으면 지금 쪽의 것을 누른 것이라 따지지 않는다
      if (did && c.length) { ghost++; no(`쪽을 넘긴 손길이 새 쪽의 단추까지 누름: ${k + 2}째 쪽의 「${b.name}」`, c.map(q => q.n).join(',')); if (ghost === 1) await shot('ghost') } if (await ev(() => !!document.querySelector('.rec-sheet'))) { await page.keyboard.press('Escape'); await sleep(400) } if (did) break }
    if (!did) { await page.keyboard.press('ArrowRight'); await calm() } }
  log(`  ${g}: 새 쪽의 단추 자리를 눌러 넘기기 ${tried}번(넘어간 것 ${turned}번), 그 손길에 새 쪽의 단추가 눌린 것 ${ghost}번`);
  if (turned >= 2 && !ghost) ok('빈 곳을 눌러 쪽을 넘겨도 새 쪽의 단추는 눌리지 않음'); else if (!ghost) no('시험할 자리가 모자람', tried, turned);
  await sleep(600); const L2 = (await btns()).filter(b => !/닫기|다음|이전|앞 쪽|다음 쪽/.test(b.name)); if (L2.length) { await ev(() => { window.__clicks.length = 0 }); await page.touchscreen.tap(L2[0].x, L2[0].y); await sleep(600); const c = (await ev(() => window.__clicks.slice())).filter(q => q.went); if (c.length) ok('단추를 바로 누르면 눌림', c.map(q => q.n).join(',')); else no('단추가 눌리지 않음', JSON.stringify(L2[0])) }
  // ③ 빈 곳을 눌러 쪽을 넘긴 뒤 얼른(0.2초 뒤) 단추를 눌러도 그 단추는 눌린다(겹친 눌림만 삼키고, 새로 누른 것은 받는다)
  if (await ev(() => !!document.querySelector('.rec-sheet'))) { await page.keyboard.press('Escape'); await sleep(400) } if ((await btns()).some(b => /글자 (작게|보통)/.test(b.name))) { const q = (await btns()).find(b => /글자/.test(b.name)); await page.touchscreen.tap(q.x, q.y); await sleep(500) } await page.keyboard.press('Home'); await calm();
  const big = (await btns()).find(b => /글자/.test(b.name)), sz = page.viewportSize(); let spot = null; for (const fy of [.5, .4, .6, .3, .7]) { for (const fx of [.5, .35, .65, .25, .75]) { const x = Math.round(sz.width * fx), y = Math.round(sz.height * fy); if (await blank(x, y)) { spot = [x, y]; break } } if (spot) break }
  if (big && spot) { const s0 = await sig(); await ev(() => { window.__clicks.length = 0 }); await page.touchscreen.tap(...spot); await sleep(200); await page.touchscreen.tap(big.x, big.y); await sleep(500); const c = (await ev(() => window.__clicks.slice())).filter(q => q.went), s1 = await sig(); if (s1 !== s0 && c.some(q => /글자/.test(q.n))) ok('쪽을 넘긴 뒤 0.2초 만에 누른 단추도 눌림', c.map(q => q.n).join(',')); else no('쪽을 넘긴 직후에 누른 단추가 눌리지 않음', JSON.stringify({turned: s1 !== s0, c, spot, big})) } else no('③ 을 시험할 자리가 없음', JSON.stringify({big, spot}));
  await shot('end'); log(bad ? '안 된 것 ' + bad : '모두 됨'); if (bad) process.exitCode = 2;
};
