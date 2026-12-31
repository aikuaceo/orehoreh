// 기록 책(세 게임 공통, shared/record_pages.js)의 출처 줄:
//   ① 어느 쪽에도 「바로잡기·내리기 요청」 글이 늘 보이지 않는다(사용자 요청으로 없앰)
//   ② 출처를 누르면 쪽지가 열리고, 그 안에 고쳐 달라거나 내려 달라는 말을 받는다는 글이 있다. 그 글이 실제로 보이는지 잰다:
//      넘치지 않으면 글 전체가 굴림 칸 안에 있어야 하고, 넘치면 아래를 흐린 표시가 있고 화살표와 손으로 끝까지 굴릴 수 있어야 한다
//      NEEDFIT=3 이면 출처가 세 곳 이하인 쪽지는 굴리지 않고 다 보여야 한다(가로 전화기 844x390, 보통 글자)
//   ③ 쪽지가 열린 채 옆으로 밀어도 그 밑의 쪽은 넘어가지 않는다
//   BIGTEXT=1 이면 책의 '글자 크게'를 켜고 본다
//   B=chuncheon node test/pub.mjs <묶은 폴더> --size 384x707 --dpr 1 --touch --query "q=low&seed=1&notut=1" --time 100 --do test/rec_src.mjs --out x.png
export default async ({page, shot, ev, sleep, log}) => {
  const B = process.env.B || 'chuncheon'; let bad = 0; const no = (w, ...a) => { bad++; log('  [안 됨]', w, ...a) }, ok = (w, ...a) => log('  [됨]', w, ...a);
  page.on('pageerror', e => log('  [쪽 오류] ' + String(e.stack).slice(0, 700)));
  const until = async (fn, ms = 20000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { const v = await fn(); if (v) return v; await sleep(200) } return null };
  await sleep(600); await until(() => ev(() => !!window.__game && window.__game.ready !== false), 40000); /* 1안은 지도와 그림을 다 받아야 준비가 끝난다(그 전에 부르면 빈 값에서 넘어진다) */ const g = await ev(() => window.__game.CH ? 'g3' : window.__game.app ? 'g1' : 'g2');
  if (g === 'g3') { await ev(() => { const G = window.__game; G.rich(.14); G.P.prog.loop = false; G.P.set.autoNext = false; G.goto('result:' + G.P.prog.cur) }); const got = await until(() => ev(() => { const G = window.__game; if (G.state.screen === 'story') window.__story?.end?.(true); return !!document.querySelector('#scene .rs:not(.out)') && !!window.__result }), 60000); if (!got) { no('결과 화면이 뜨지 않음'); throw new Error('열지 못함') } await sleep(1200); await ev(() => { window.__result.rec() }) }
  else { await ev(b => { window.__game.goto('result:' + b) }, B); await sleep(4200); const b = await ev(() => { const e = [...document.querySelectorAll('button')].filter(x => /이 전투의 (사람들|기록)|이날의 기록/.test(x.textContent) && x.offsetParent)[0]; if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] }); if (!b) { no('기록으로 가는 단추가 없음'); throw new Error('열지 못함') } await page.touchscreen.tap(...b) }
  if (!(await until(() => ev(() => !!document.querySelector('.rec-view'))))) { no('기록 책이 열리지 않음'); throw new Error('열지 못함') } await sleep(1800);
  /* 쪽이 바뀌었는지: 온 글의 길이와 앞뒤 글, 그리고 지금 보이는 쪽의 갈래로 본다(1안은 두 쪽을 펼쳐 보여 앞 글만으로는 모른다) */
  const sig = () => ev(() => { const v = document.querySelector('.rec-view'), t = (v?.innerText || '').replace(/\s+/g, ' '); return t.length + ':' + t.slice(0, 60) + '…' + t.slice(-120) + ':' + [...(v?.querySelectorAll('.rec-pg') || [])].map(e => e.className).join('|') });
  /** 쪽 넘김이 끝나 단추 자리가 가만히 있을 때까지 기다린다(글은 넘기자마자 바뀌지만 쪽은 한동안 미끄러진다) */
  const calm = async () => { let was = ''; for (let i = 0; i < 18; i++) { await sleep(220); const now = (await sig()) + (await ev(() => [...document.querySelectorAll('.rec-view button')].map(e => { const r = e.getBoundingClientRect(); return Math.round(r.x) + ',' + Math.round(r.y) }).join(';'))); if (now === was) return; was = now } };
  for (let i = 0; i < 10 && !(await ev(() => !!document.querySelector('.rec-view .rec-pg'))); i++) { await page.keyboard.press('ArrowRight'); await sleep(700) }
  if (!(await ev(() => !!document.querySelector('.rec-view .rec-pg')))) { no('책의 쪽이 나오지 않음'); throw new Error('열지 못함') } await calm();
  /* BIGTEXT=1: 책의 '글자 크게'를 켠 채로 본다(쪽지가 넘칠 때의 흐림과 굴림을 보려는 것) */
  if (process.env.BIGTEXT) { const on = await ev(() => { const b = [...document.querySelectorAll('.rec button')].find(x => /글자 크게/.test(x.textContent)); if (!b) return null; if (!document.querySelector('.rec').classList.contains('big')) b.click(); return document.querySelector('.rec').classList.contains('big') }); if (on) ok('글자 크게를 켬'); else no('글자 크게 단추를 찾지 못함'); await calm() }
  let pages = 0, withSrc = 0, opened = 0, shown = 0, overs = 0, over1 = 0, swiped = 0; const kinds = new Set(), sheets = [], {innerW, innerH} = await ev(() => ({innerW: innerWidth, innerH: innerHeight}));
  for (let k = 0; k < 24; k++) {
    pages++; const st = await ev(() => { const v = document.querySelector('.rec-view'), vis = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 4 && r.height > 4 && c.visibility !== 'hidden' && c.display !== 'none' && r.right > 0 && r.left < innerWidth && r.bottom > 0 && r.top < innerHeight };
      const ask = [...v.querySelectorAll('button,a,span,p,small,div')].filter(e => e.children.length === 0 && /바로잡기|내리기 요청/.test(e.textContent) && vis(e) && !e.closest('.rec-sheet')).map(e => e.textContent.trim().slice(0, 30));
      const src = [...v.querySelectorAll('.rec-src')].filter(vis).map(s => { const b = s.querySelector('button'), r = (b || s).getBoundingClientRect(), R = s.getBoundingClientRect(); return {x: r.x + r.width / 2, y: r.y + r.height / 2, w: Math.round(r.width), h: Math.round(r.height), kids: s.children.length, text: s.innerText.replace(/\s+/g, ' ').slice(0, 40), right: Math.round(R.right), left: Math.round(R.left)} });
      return {ask, src, kind: [...(v.querySelector('.rec-pg')?.classList || [])].join('.')} });
    kinds.add(st.kind); if (st.ask.length) no(`${pages}째 쪽에 바로잡기 글이 보임`, st.ask.join(' | '));
    if (st.src.length) { withSrc++; const s = st.src[0]; if (s.kids !== 1) no(`${pages}째 쪽의 출처 줄에 다른 것이 있음`, JSON.stringify(s));
      const many = /외 \d+곳|,/.test(s.text);                                 /* 출처가 두 곳 넘는 쪽은 쪽지가 길다: 그런 쪽은 다 열어 본다 */
      if (opened < 3 || (many && opened < 9)) { await page.touchscreen.tap(s.x, s.y); await sleep(700);
        const look = () => ev(() => { const e = document.querySelector('.rec-sheet'); if (!e) return null; const slip = e.querySelector('.rec-slip'), roll = e.querySelector('.rec-roll'), R = slip.getBoundingClientRect(), V = roll.getBoundingClientRect(), t = e.innerText.replace(/\s+/g, ' ');
          const ps = [...e.querySelectorAll('.rec-srcnote p')], req = ps.find(p => /내리기를 바라시면/.test(p.textContent)), last = ps[ps.length - 1], cs = getComputedStyle(roll), fade = parseFloat(cs.paddingBottom) || 0;
          /* 굴림 칸의 '아래' 방향(세워 든 전화기에서는 무대가 90도 돌아가 있다): 같은 틀에 놓은 두 점으로 잰다. 글은 칸 안에 있을 뿐 아니라 아래의 흐린 띠(fade)에도 걸리지 않아야 다 보이는 것이다 */
          const pa = document.createElement('i'), pb = document.createElement('i'); pa.style.cssText = 'position:absolute;left:0;top:0;width:1px;height:1px'; pb.style.cssText = 'position:absolute;left:0;top:100px;width:1px;height:1px'; roll.append(pa, pb); const A = pa.getBoundingClientRect(), Bq = pb.getBoundingClientRect(); pa.remove(); pb.remove();
          const dn = {x: (Bq.x - A.x) / 100, y: (Bq.y - A.y) / 100}, far = r => Math.max(...[[r.left, r.top], [r.right, r.top], [r.left, r.bottom], [r.right, r.bottom]].map(([x, y]) => x * dn.x + y * dn.y));
          const inside = (p, cut) => { if (!p) return false; const r = p.getBoundingClientRect(); return r.top >= V.top - 1 && r.left >= V.left - 1 && r.bottom <= V.bottom + 1 && r.right <= V.right + 1 && far(r) <= far(V) - fade + 1.5 };
          return {note: /사실과 다르거나/.test(t) && !!req, links: e.querySelectorAll('.rec-links li').length, slipIn: R.top >= -1 && R.left >= -1 && R.bottom <= innerHeight + 1 && R.right <= innerWidth + 1, over: Math.round(roll.scrollHeight - roll.clientHeight), top: Math.round(roll.scrollTop), end: roll.scrollTop + roll.clientHeight >= roll.scrollHeight - 1.5,
            reqIn: inside(req), lastIn: inside(last), mask: (cs.webkitMaskImage || cs.maskImage || 'none') !== 'none', fade: Math.round(fade), kind: slip.className, cols: getComputedStyle(roll).display, cx: V.x + V.width / 2, cy: V.y + V.height / 2, vw: Math.round(V.width), vh: Math.round(V.height), text: t.slice(0, 50)} });
        const sh = await look();
        if (!sh) no(`${pages}째 쪽의 출처를 눌러도 쪽지가 열리지 않음`, JSON.stringify(s)); else { opened++; sheets.push(`${sh.links}곳:${sh.over > 2 ? '넘침 ' + sh.over : '다 보임'}`);
          if (!sh.note) no('출처 쪽지에 고쳐 달라는 말을 받는다는 글이 없음', sh.text); if (!sh.slipIn) no('출처 쪽지가 화면 밖으로 나감', JSON.stringify(sh));
          if (sh.over <= 2) { if (!sh.reqIn || !sh.lastIn) no(`${pages}째 쪽의 쪽지: 넘치지 않는데 안내 글이 가려짐`, JSON.stringify(sh)) }
          else { overs++; if (process.env.NEEDFIT && sh.links <= +process.env.NEEDFIT) no(`${pages}째 쪽의 쪽지(출처 ${sh.links}곳)가 넘침: 이 크기에서는 굴리지 않고 다 보여야 함`, JSON.stringify(sh));
            if (!sh.mask || sh.fade < 8) no('넘치는 쪽지에 아래가 더 있다는 표시(흐림)가 없음', JSON.stringify(sh));
            /* 자판으로 굴린다 */ await page.keyboard.press('ArrowDown'); await sleep(200); const k = await look(); if (!(k.top > sh.top)) no('쪽지가 화살표로 굴러가지 않음', sh.top + ' → ' + k.top);
            /* 손으로 끈다: 무대가 돌아가 있으면 축이 바뀌므로 위로도 오른쪽으로도 끌어 본다 */ for (const [dx, dy] of [[0, -1], [1, 0], [0, -1], [1, 0]]) { const c = await look(); if (c.end) break; const L = Math.min(c.vw, c.vh) * .42; await page.mouse.move(c.cx - dx * L / 2, c.cy - dy * L / 2); await page.mouse.down(); for (let i = 1; i <= 6; i++) { await page.mouse.move(c.cx - dx * L / 2 + dx * L * i / 6, c.cy - dy * L / 2 + dy * L * i / 6); await sleep(30) } await page.mouse.up(); await sleep(900) }
            const z = await look(); if (!z) no('쪽지를 끄는 동안 쪽지가 닫힘'); else if (!z.end || !z.lastIn) no(`${pages}째 쪽의 쪽지: 끝까지 굴려도 안내의 마지막 줄이 보이지 않음`, JSON.stringify(z)); else if (!over1) { over1 = 1; await shot('sheet_end') } }
          if (!swiped) { swiped = 1; /* 쪽지가 열린 채 옆으로 밀어도 그 밑의 쪽이 넘어가지 않아야 한다 */ const before = await sig(), c = await look(); for (const [dx, dy] of [[-1, 0], [0, -1]]) { const L = Math.min(innerW, innerH) * .5; await page.mouse.move(c.cx - dx * L / 2, c.cy - dy * L / 2); await page.mouse.down(); for (let i = 1; i <= 5; i++) { await page.mouse.move(c.cx - dx * L / 2 + dx * L * i / 5, c.cy - dy * L / 2 + dy * L * i / 5); await sleep(25) } await page.mouse.up(); await sleep(500) }
            const still = await ev(() => !!document.querySelector('.rec-sheet')); await page.keyboard.press('Escape'); await sleep(450); await calm(); const after = await sig(); if (after !== before) no('쪽지가 열린 채 밀었더니 그 밑의 쪽이 넘어감'); else ok('쪽지가 열린 채 밀어도 밑의 쪽은 그대로', still ? '' : '(쪽지는 닫힘)');
            if (still) { await page.touchscreen.tap(s.x, s.y); await sleep(600) } }
          if (!shown || (sh.links >= 3 && shown < 2)) { shown = sh.links >= 3 ? 2 : 1; await ev(() => { const r = document.querySelector('.rec-sheet .rec-roll'); if (r) r.scrollTop = 0 }); await sleep(120); await shot(sh.links >= 3 ? 'sheet3' : 'sheet') }
          await page.keyboard.press('Escape'); await sleep(450); if (await ev(() => !!document.querySelector('.rec-sheet'))) { await ev(() => document.querySelector('.rec-sheet')?.dispatchEvent(new MouseEvent('click', {bubbles: true}))); await sleep(400) } if (await ev(() => !!document.querySelector('.rec-sheet'))) no('출처 쪽지가 닫히지 않음') } }
      if (withSrc === 1) await shot('page') }
    const s0 = await sig(); await page.keyboard.press('ArrowRight'); await calm(); if ((await sig()) === s0) break }
  log(`  ${g}: ${pages}쪽을 넘겨 봄, 출처 줄이 있는 쪽 ${withSrc}, 쪽지를 열어 본 것 ${opened}(${sheets.join(', ')}), 넘친 쪽지 ${overs}, 쪽의 갈래 ${[...kinds].join(' ')}`);
  if (withSrc >= 1 && opened >= 1) ok('출처 줄은 그대로 있고 누르면 쪽지가 열림'); else no('출처 줄을 시험하지 못함', withSrc, opened);
  if (!bad) ok('어느 쪽에도 바로잡기·내리기 요청 글이 늘 보이지 않음, 그 말은 출처 쪽지 안에 있음');
  if (bad) throw new Error('안 된 것 ' + bad + '개'); log('  모두 됨');
};
