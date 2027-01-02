// 묻는 창이 뜨는 자리에 이미 손가락이 가 있을 때: 빨리 두 번 누른 것이 보지도 못한 물음에 답하지 않는가(세 게임), 싸우며 두드리던 손이 막 뜬 결과 창의 '다음 장으로'나 아직 보이지 않는 단추를 누르지 않는가(무명)
//   node test/pub.mjs <묶은 폴더> --size 844x390 --dpr 1 --touch --query "q=low&seed=1&notut=1&mute=1" --time 110 --do test/taps.mjs      (게임마다 30초쯤)
// 진짜 손가락처럼 크로미움에 닿음을 넣는다. 창이 뜨자마자 그 창의 '하겠다'는 단추 자리를 누른다 → 아무 일도 없어야 한다. 0.6초 뒤에 다시 누른다 → 그때는 들어야 한다
export default async ({page, sleep, log, shot}) => {
  let bad = 0; const must = (ok, what, more = '') => { if (!ok) bad++; log(ok ? '좋음  ' : '!! 안 됨  ', what, more) }, ev = f => page.evaluate(f).catch(() => null), until = async (f, n = 240) => { for (let i = 0; i < n; i++) { if (await ev(f)) return true; await sleep(120) } return false };
  const cdp = await page.context().newCDPSession(page), put = (type, p) => cdp.send('Input.dispatchTouchEvent', {type, touchPoints: p ? [p] : []}), press = async p => { await put('touchStart', p); await sleep(50); await put('touchEnd') };
  const G = await ev(() => __game.ctx ? 'g2' : __game.P ? 'g3' : 'g1'), say = {g1: ['처음부터 다시', '다시 하기'], g2: ['처음부터 다시', '다시 하기'], g3: ['시작', '처음부터']}[G];
  const spot = (t, last) => page.evaluate(([t, last]) => { const L = [...document.querySelectorAll('button,[role=button]')].filter(b => b.textContent.trim() === t && b.getClientRects().length), b = last ? L.at(-1) : L[0]; if (!b) return null; const r = b.getBoundingClientRect(); return {x: Math.round(r.left + r.width / 2), y: Math.round(r.top + r.height / 2)} }, [t, last]);
  const clock = {g1: '__game.app.cur?.battle?.state?.t||0', g2: '__game.state?.t||0', g3: '0'}[G];
  const ready = async () => { if (G !== 'g3') {
    // 싸움 → 멈춤 창 → '처음부터 다시' → 묻는 창
    await ev(G === 'g1' ? `__game.app.go('battle',{id:'chuncheon',skipStory:true,skipGuide:true},{wipe:false}),1` : `__game.goto('mission:chuncheon'),1`); await until(G === 'g2' ? `__game.state.screen==='mission'&&!!__game.ctx.screen.m()&&!__game.state.paused&&__game.state.t>.6` : `(${clock})>1.2`);
    await ev(G === 'g1' ? '__game.app.cur.hide(),1' : '__game.back(),1'); await until(`[...document.querySelectorAll('button')].some(b=>b.textContent.trim()==='${say[0]}')`); await sleep(700);
  } else { await ev(() => { __game.rich(.4); __game.goto('title'); return 1 }); await until(`[...document.querySelectorAll('button')].some(b=>b.textContent.trim()==='이어하기'&&b.getClientRects().length)`); await sleep(3600) } };      // 제목 글씨가 다 그려질 때까지
  const ask = `(()=>{ const L=[...document.querySelectorAll('button,[role=button]')].filter(b=>b.textContent.trim()==='${say[1]}'&&b.getClientRects().length); return L.length&&/할까요|시작할까요/.test(document.body.innerText) })()`;
  // 창이 뜨자마자 누른다. 셈틀이 바쁘면 그 '뜨자마자'가 0.3초를 넘기도 한다(그때는 게임이 듣는 것이 맞다). 그래서 창이 뜬 때와 손가락이 닿은 때를 화면 안에서 재어, 늦게 들어간 누름이면 처음부터 다시 한다
  let first, yes, t0, age; for (let k = 0; k < 8; k++) {
    await ready(); first = await spot(say[0]); t0 = await ev(clock);
    await ev(`(()=>{ const A=window.__ages={}; window.__mark=1; const mo=new MutationObserver(()=>{ if(!(${ask})) return; mo.disconnect(); A.born=performance.now(); const b=[...document.querySelectorAll('button,[role=button]')].filter(b=>b.textContent.trim()==='${say[1]}'&&b.getClientRects().length).at(-1), r=b.getBoundingClientRect(); A.yes={x:Math.round(r.left+r.width/2),y:Math.round(r.top+r.height/2)} }); mo.observe(document.body,{childList:true,subtree:true,characterData:true}); if(!window.__agesOn){ window.__agesOn=1; for(const t of ['pointerdown','pointerup']) addEventListener(t,e=>{ const A=window.__ages; if(A?.born&&!A[t]) A[t]=e.timeStamp },true) } return 1 })()`);
    const seen = ev(`new Promise(ok=>{ let n=0; const f=()=>__ages.yes||n++>2500?ok(__ages.yes||null):setTimeout(f,4); f() })`); await press(first); yes = await seen; if (!yes) break; await press(yes); await sleep(350);
    age = await ev(`Math.round((__ages['${G === 'g3' ? 'pointerdown' : 'pointerup'}']||1e9)-__ages.born)`); if (age < 290) break; log(`창이 뜨고 ${age}ms 뒤에야 눌려 다시 해 봄`); if (G === 'g3') { await until(`__game.state.screen!=='title'`, 30); await sleep(1200) }      // 1안·2안은 손가락을 뗀 때로, 3안은 댄 때로 센다
  }
  must(!!yes && age < 290, `${G}: 묻는 창이 뜸`, JSON.stringify([first, yes, age])); must(await ev(ask) && await ev('window.__mark===1'), `${G}: 막 뜬 물음은 그 자리를 누르고 있던 손에 답하지 않음`); await shot?.(`taps_${G}_ask`);
  await sleep(300); await press(yes); must(await until(`!(${ask})`, 25), `${G}: 조금 뒤에 누르면 듣는다`); if (G !== 'g3') { const again = await until(`(${clock})<${Math.max(.5, t0)}&&(${clock})>=0`, 100); must(again, `${G}: 싸움이 처음부터 다시 열림`) }
  if (G === 'g3') {
    // 이미 지난 장을 다시 이겼을 때: 결과 창의 '다음 장으로' 자리를 두드리고 있던 손
    await ev(() => { __game.rich(.5); __game.goto('field:chuncheon'); return 1 }); await until(`!!__game.app.field&&__game.state.screen==='field'&&!__game.state.busy`); await sleep(1200); await ev(() => { __game.app.field.setRender(false); __game.win(); return 1 });
    let p = null; for (let i = 0; i < 400 && !p; i++) { p = await spot('다음 장으로'); if (!p) await sleep(25) } const born = Date.now(); let n = 0; while (Date.now() - born < 650) { await press(p); n++; await sleep(60) } await sleep(600); const held = await ev(`[...document.querySelectorAll('button')].some(b=>b.textContent.trim()==='다음 장으로'&&b.getClientRects().length)&&__game.state.chapter`);
    must(held === 'chuncheon', `g3: 결과 창이 뜨자마자 그 자리를 ${n}번 두드려도 넘어가지 않음`, String(held)); await press(await spot('다음 장으로') || p); must(await until(`__game.state.chapter!=='chuncheon'||!!__game.state.busy||__game.state.screen!=='field'`, 60), 'g3: 조금 뒤에 누르면 다음 장으로 감');
  }
  if (G === 'g3') {
    // 처음 이긴 장: 공격 단추를 두드리던 손이 그 자리에서 아직 보이지 않는 '이날의 기록'을 눌러, 그날의 결과를 읽기도 전에 넘겨 버리지 않는가
    await until(`!__game.state.busy`); await ev(() => { delete __game.P.prog.cleared.hangang; __game.goto('field:hangang'); return 1 }); await until(`!!__game.app.field&&__game.state.screen==='field'&&!__game.state.busy&&__game.state.chapter==='hangang'`); await sleep(1200); await ev(() => { __game.app.field.setRender(false); __game.win(); return 1 });
    let p = null; for (let i = 0; i < 400 && !p; i++) { p = await spot('이날의 기록'); if (!p) await sleep(25) } const born = Date.now(); let n = 0; while (Date.now() - born < 600) { await press(p); n++; await sleep(60) } await sleep(700);
    must(!!(await ev(`!!document.querySelector('#scene .rs.win')&&!document.querySelector('#scene .rec')`)), `g3: 처음 이긴 장에서 단추 자리를 ${n}번 두드려도 그날의 결과가 남아 있음`); await shot?.('taps_g3_first');
    await until(`!!document.querySelector('.rs-go.on')`, 120); await sleep(500); await press(await spot('이날의 기록') || p); must(await until(`!!document.querySelector('#scene .rec')`, 60), "g3: 단추가 나온 뒤에 누르면 '이날의 기록'이 열림");
    // 첫 화면: 글씨가 그려지는 동안 단추 자리를 누르면 그 단추가 아니라 글씨만 건너뛴다
    await ev(() => { __game.goto('title'); return 1 }); await until(`!!document.querySelector('.mtl,.tl')&&!document.querySelector('.mtl.on,.tl.on')`, 60); await sleep(500); const q = await spot('기록관'), early = await ev(`!document.querySelector('.mtl.on,.tl.on')`); await press(q); await sleep(700);
    must(early && await ev(`__game.state.screen==='title'&&!__game.app.nav.top&&!!document.querySelector('.mtl.on,.tl.on')`), 'g3: 첫 화면의 글씨가 그려지는 동안 누르면 단추만 바로 나옴', String(early)); await press(await spot('기록관')); must(await until(`!!__game.app.nav.top`, 60), 'g3: 그다음에 누르면 기록관이 열림');
  }
  must(await ev('Object.keys(__pace.slips).length') === 0, '넘긴 잘못 없음'); log(bad ? `안 된 것 ${bad}` : '모두 됨'); if (bad) throw Error('안 된 것이 있음');
};
