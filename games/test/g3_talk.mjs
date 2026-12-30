// 3안의 이야기 장면을 진짜 손가락 누르기로 끝까지 넘겨 본다: 어디를 눌러도 넘어가는가, '다음' 표시가 보이는가.
//   KEYS="pre:chuncheon,post:strait" [AT="box|열아홉 자리"] [N=줄 수] [PIC=그림 앞이름] node test/pub.mjs <묶은 폴더> --size 844x390 --dpr 1 --touch --query "q=low&nofx=1" --time 100 --do test/g3_talk.mjs --out x.png
// 줄마다: 글이 다 써질 때까지 기다린 뒤 한 자리를 누르고 다음 줄로 갔는지 본다. 누르는 자리는 화면을 가로 5 × 세로 4 로 나눈 곳을 차례로 돈다(맨 윗줄의 단추 자리는 뺀다)
export default async ({page, ev, sleep, log}) => {
  const keys = (process.env.KEYS || 'pre:chuncheon').split(','), N = +(process.env.N || 40), PIC = process.env.PIC, size = page.viewportSize(); let bad = 0, all = 0; const byKind = {};
  await sleep(600);
  for (const key of keys) {
    await ev(k => { window.__fast = false; window.__game.goto('story:' + k) }, key); await sleep(1300);
    let still = 0, n = 0;
    for (; n < N; n++) {
      // 글이 다 써질 때까지
      const st = await ev(async () => { const S = window.__story, el = document.querySelector('.sty'); if (!el || !S) return null; for (let k = 0; k < 90; k++) { const on = el.querySelector('.sbox.on,.scap.on'); if (el.querySelector('.sbig.on') || (on && on.classList.contains('rdy'))) break; await new Promise(r => setTimeout(r, 60)) } const big = el.querySelector('.sbig.on'), box = el.querySelector('.sbox.on'), cap = el.querySelector('.scap.on'), nx = el.querySelector('.snx') || (box || cap || big)?.querySelector('.nx'), r = nx?.getBoundingClientRect(), o = nx ? +getComputedStyle(nx).opacity : 0; return {i: S.i, kind: big ? (big.classList.contains('act') ? '막' : big.classList.contains('fin') ? '끝' : '큰 글씨') : box ? '대사' : cap ? '설명' : '?', nx: r ? [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height), o] : null, text: (box || cap || big)?.textContent.slice(0, 18)} });
      if (!st) break; if (PIC && n < 6) await page.screenshot({path: `${PIC}_${key.replace(/\W/g, '')}_${n}.png`}).catch(() => 0);
      const up = size.height > size.width * 1.25, gx = (n * 2) % 5, gy = 1 + n % 3, x = up ? size.width * (.06 + .16 * gx) : size.width * (.1 + .2 * gx), y = process.env.AT === 'box' && !up ? size.height * .84 : size.height * (.14 + .24 * gy);
      await page.touchscreen.tap(x, y); await sleep(260); const after = await ev(() => { const el = document.querySelector('.sty'); return el && window.__story ? window.__story.i : -9 }); const on = after !== st.i; all++; (byKind[st.kind] ||= [0, 0])[on ? 0 : 1]++;
      if (!on) { bad++; const what = await ev(([x, y]) => { const e = document.elementFromPoint(x, y); return e ? (e.className?.baseVal ?? e.className) + ' ← ' + (e.closest('.hit')?.className || '누를 곳이 아님') : '' }, [x, y]); log(`${key} ${st.i}번째 줄(${st.kind}) (${Math.round(x)},${Math.round(y)}) 를 눌러도 그대로 | ${what} | ${st.text}`); if (++still > 2) { await ev(() => window.__story.next()); await sleep(200); still = 0 } } else still = 0;
      if (n < 3) log(`${key} ${st.i}번째 줄(${st.kind}) → ${after} | 다음 표시 ${JSON.stringify(st.nx)}`);
    }
    log(`${key}: ${n}번 눌러 끝까지 | 화면 ${await ev(() => window.__game.state.screen)}`); await ev(() => window.__story?.end?.(true)).catch(() => 0); await sleep(900);
  }
  log(`모두 ${all}번 가운데 넘어가지 않은 것 ${bad}번 | 종류마다 [넘어감, 그대로] ${JSON.stringify(byKind)}`);
};
