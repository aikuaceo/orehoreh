// 3안: 잠시 멈춤 · 다음 장 화면의 살펴보기 단추 · 자동 전투의 무예 쓰기를 진짜 손가락 누르기로 확인한다.
//   PART=auto|hole|pause|next|rep [PIC=그림 앞이름] node test/pub.mjs <묶은 폴더> --size 844x390 --dpr 1 --touch --query "q=low&nofx=1&seed=1&hero=mumyeong" --time 100 --do test/g3_pause.mjs --out x.png
//   auto : 사용자와 같은 무예 묶음으로 자동 전투를 돌려 칸마다 몇 번 썼는지, 다섯째 단추가 식는 모습이 보이는지
//   hole : 묶음 가운데 칸을 비웠을 때 단추와 실제 무예가 어긋나지 않는지
//   pause: 멈춤 단추 → 싸움이 서는지 → 성장을 열었다 닫으면 이어지는지 → 차림표·설정도 세우는지
//   next : 처음 지난 장의 '다음 장' 화면에서 살펴보기 단추로 성장·마을을 열었다 닫고 다음 장으로
//   rep  : 이미 지난 장의 결과 화면에서 같은 일
export default async ({page, shot, ev, sleep, log}) => {
  const PART = process.env.PART || 'pause', size = page.viewportSize(); let bad = 0; const no = (w, ...a) => { bad++; log('  [안 됨]', w, ...a) }, ok = (w, ...a) => log('  [됨]', w, ...a);
  const rect = sel => ev(s => { const e = typeof s === 'string' ? document.querySelector(s) : null; if (!e) return null; const r = e.getBoundingClientRect(), cx = r.x + r.width / 2, cy = r.y + r.height / 2, top = document.elementFromPoint(cx, cy); return {x: Math.round(cx), y: Math.round(cy), w: Math.round(r.width), h: Math.round(r.height), hit: !!top && (e === top || e.contains(top)), in: r.x >= -1 && r.y >= -1 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1, top: top ? (top.className || top.tagName).toString().slice(0, 30) : ''} }, sel);
  const touch = async (sel, name) => { const r = await rect(sel); if (!r) { no(name + ': 단추가 없음', sel); return null } if (!r.hit || !r.in) no(name + ': 가려졌거나 화면 밖', JSON.stringify(r)); await page.touchscreen.tap(r.x, r.y); await sleep(450); return r };
  const st = () => ev(() => { const g = window.__game, f = g.app.field; return {screen: g.state.screen, busy: g.state.busy, still: !!f?.still, paused: !!f?.paused, t: +(f?.state?.t || 0).toFixed(2), phase: f?.state?.phase, held: !!g.app.held, cls: g.app.root.className} });
  const until = async (fn, ms = 20000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { const v = await fn(); if (v) return v; await sleep(150) } return null };
  const save = k => ev(k => { const g = window.__game; g.rich(k); const P = g.P; P.set.auto = true; P.prog.loop = false; P.set.autoNext = false }, k);
  const pic = async n => { if (process.env.PIC) { await sleep(350); await shot(n); await ev(() => window.__hold && window.__hold(0)) } };
  await sleep(500); if (process.env.BIG) await ev(() => { window.__game.P.set.big = true; document.getElementById('stage').classList.add('big') });
  if (PART === 'auto' || PART === 'hole') {
    const set = PART === 'auto' ? ['gwonbeop', 'choseung', 'deulbul', 'ttangullim', 'taebaek'] : ['gwonbeop', null, 'deulbul', null, 'taebaek'];
    await save(.14); await ev(set => { const P = window.__game.P; P.arts.cur = 3; P.arts.sets[3] = set; for (const k of set) if (k) P.arts.lv[k] = Math.max(2, P.arts.lv[k] || 0) }, set);
    await ev(() => window.__game.goto('field:haman')); await sleep(300);
    if (PART === 'hole') { // 손으로: 싸움 첫머리에 다섯째 단추를 누르면 그 칸의 무예(태백 바람)가 나가는가
      await ev(() => { const g = window.__game; g.app.setAuto(false); g.step(5500, false); g.app.field.F.hero.skills.forEach(s => { s.cd = 0 }); window.__used = []; g.app.field.on('skill', e => window.__used.push(e.id)); g.step(200, true); g.play() }); await sleep(1600);   // 손으로 싸울 때는 무예 단추가 위로 옮겨 앉는다(아래에 베기·피하기가 생긴다): 자리를 잡은 뒤에 잰다
      const b = await ev(() => { const e = document.querySelectorAll('#hud .hx:not(.ult)')[4], r = e.getBoundingClientRect(), top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return {x: r.x + r.width / 2, y: r.y + r.height / 2, hit: e === top || e.contains(top), off: e.classList.contains('off'), ph: window.__game.app.field.state.phase} }); if (!b.hit) no('다섯째 단추가 다른 것에 가려짐', JSON.stringify(b)); await page.touchscreen.tap(b.x, b.y); await sleep(900);
      const used = await ev(() => window.__used); if (used.includes('taebaek')) ok('다섯째 단추를 누르니 그 칸의 무예가 나감', used.join(',')); else no('다섯째 단추를 눌렀는데 그 무예가 나가지 않음', used.join(','), JSON.stringify(b));
      await ev(() => { window.__game.app.setAuto(true) }) }
    const r = await ev(async () => { const g = window.__game, f = g.app.field, n = {}, hx = () => [...document.querySelectorAll('#hud .hx:not(.ult)')]; f.on('skill', e => { n[e.id] = (n[e.id] || 0) + 1 }); const off = [0, 0, 0, 0, 0]; let ticks = 0, wrong = 0;
      for (let i = 0; i < 1150 && !/clear|outro|dead/.test(f.state.phase); i++) { g.step(100, false); ticks++; const E = hx(), cur = g.P.arts.sets[g.P.arts.cur]; E.forEach((e, j) => { const on = e.classList.contains('off'); if (on) off[j]++; const s = f.state.skills.find(q => q.id === cur[j]); if (cur[j] && s && on !== (s.cd > 0)) wrong++; if (!cur[j] && on) wrong++ }); if (i % 12 === 11) await new Promise(r => setTimeout(r, 0)) }
      return {n, t: +f.state.t.toFixed(0), phase: f.state.phase, off, ticks, wrong, field: f.state.skills.map(s => s.id), set: g.P.arts.sets[g.P.arts.cur]} });
    log('  자동 ' + r.t + '초(' + r.phase + ') 무예 쓴 횟수 ' + JSON.stringify(r.n)); log('  단추가 식는 모습이 보인 시간(칸마다, 0.1초 단위) ' + r.off.join(' · ') + ' / ' + r.ticks + ', 단추와 실제가 어긋난 횟수 ' + r.wrong);
    for (const [j, id] of r.set.entries()) if (id) { if (!(r.n[id] >= 3)) no(`${j + 1}째 칸 ${id} 을 거의 쓰지 않음`, r.n[id] || 0); else ok(`${j + 1}째 칸 ${id} ${r.n[id]}번`); if (!r.off[j]) no(`${j + 1}째 단추가 한 번도 식지 않음`) } else if (r.off[j]) no(`빈 ${j + 1}째 칸이 식는 것으로 보임`);
    if (r.wrong > 6) no('단추의 준비 표시가 실제 무예와 다름', r.wrong);
    await ev(() => window.__game.play()); await sleep(400); await pic('auto');
  }
  if (PART === 'pause') {
    await save(.3); await ev(() => window.__game.goto('field:haman')); await ev(() => window.__game.play()); await sleep(2600);
    const a = await st(); if (a.still || a.screen !== 'field') no('싸움이 시작되지 않음', JSON.stringify(a)); await pic('fight');
    const hp = await touch('#hud .tr .hp', '멈춤 단추'); const b = await st(); await sleep(1500); const c = await st();
    if (b.screen === 'pause' && b.still && c.t === b.t) ok(`멈춤 단추(${hp?.w}×${hp?.h}) → 싸움이 섬: ${b.t}초에서 1.5초 뒤에도 ${c.t}초`); else no('멈춤이 안 됨', JSON.stringify([a, b, c])); await pic('pause');
    const row = await ev(() => [...document.querySelectorAll('.pz .ckb')].map(e => e.title)); log('  멈춤 창의 단추: ' + row.join(' '));
    await touch('.pz .ckb[title="성장"]', '성장'); const d = await st(); if (d.screen === 'growth' && d.still) ok('멈춘 채 성장 화면이 열림'); else no('성장 화면', JSON.stringify(d)); await pic('growth');
    await touch('#menu .top .back', '뒤로'); await sleep(1300); const e = await st(); if (e.screen === 'field' && !e.still && e.t > c.t) ok(`닫으니 이어짐: ${c.t} → ${e.t}초`); else no('닫아도 이어지지 않음', JSON.stringify(e));
    // 멈춤 → 설정(겹쳐 열림) → 닫으면 멈춤 창으로 → 이어서 싸우기
    await touch('#hud .tr .hp', '멈춤 단추'); await touch('.pz .pz-b .b0', '설정'); const f1 = await st(); await pic('settings'); if (f1.screen === 'settings' && f1.still) ok('멈춤 창에서 설정이 겹쳐 열림'); else no('설정', JSON.stringify(f1));
    await page.keyboard.press('Escape'); await sleep(400); const f2 = await st(); if (f2.screen === 'pause' && f2.still) ok('설정을 닫으면 멈춤 창으로 돌아옴'); else no('설정을 닫은 뒤', JSON.stringify(f2));
    await touch('.pz .pz-b .b1', '이어서 싸우기'); await sleep(1200); const f3 = await st(); if (f3.screen === 'field' && !f3.still && f3.t > f2.t) ok(`이어서 싸우기 → ${f2.t} → ${f3.t}초`); else no('이어서 싸우기', JSON.stringify(f3));
    // 차림표도 싸움을 세운다
    await touch('#hud .tr .hm', '차림표'); const m1 = await st(); await sleep(1200); const m2 = await st(); if (m1.screen === 'menu' && m1.still && m2.t === m1.t) ok('차림표를 열어도 싸움이 섬'); else no('차림표', JSON.stringify([m1, m2])); await pic('menu');
    await page.keyboard.press('Escape'); await sleep(1000); const m3 = await st(); if (!m3.still && m3.t > m2.t) ok('차림표를 닫으니 이어짐'); else no('차림표를 닫은 뒤', JSON.stringify(m3));
    // 왼쪽 아래의 '무예' 단추로 바로 열어도 선다
    const sc = await rect('#hud .bl .sc[data-go="arts"]'); if (sc) { await page.touchscreen.tap(sc.x, sc.y); await sleep(700); const g1 = await st(); await sleep(1000); const g2 = await st(); if (g1.screen === 'arts' && g1.still && g2.t === g1.t) ok('무예 화면을 여는 동안 싸움이 섬'); else no('무예 화면', JSON.stringify([g1, g2])); await ev(() => window.__game.app.root.querySelector('#menu .top .back') && 0); await page.keyboard.press('Escape'); await sleep(900); const g3 = await st(); if (!g3.still && g3.t > g2.t) ok('무예 화면을 닫으니 이어짐'); else no('무예 화면을 닫은 뒤', JSON.stringify(g3)) }
    // 키보드 P
    await page.keyboard.press('p'); await sleep(400); const k1 = await st(); await page.keyboard.press('p'); await sleep(600); const k2 = await st(); if (k1.screen === 'pause' && k2.screen === 'field') ok('P 글쇠로 멈추고 풂'); else no('P 글쇠', JSON.stringify([k1, k2]));
  }
  if (PART === 'next' || PART === 'rep') {
    await save(.14); const id = await ev(rep => { const g = window.__game; return rep ? 'haman' : g.P.prog.cur }, PART === 'rep'); log('  장: ' + id);
    await ev(id => { window.__game.goto('result:' + id) }, id);
    const got = await until(async () => { const s = await ev(() => { const g = window.__game; if (g.state.screen === 'story') window.__story?.end?.(true); return {screen: g.state.screen, rs: !!document.querySelector('#scene .rs:not(.out)'), res: !!window.__result} }); return s.rs && s.res }, 60000);
    if (!got) { no('결과 화면이 뜨지 않음'); return } await sleep(1500);
    if (PART === 'next') { await ev(() => window.__result.fin()); await sleep(1300) }
    await pic('page'); const a = await st(); if (!a.held || !a.still) no('결과 화면 뒤의 싸움터가 켜져 있음', JSON.stringify(a)); else ok('결과 화면 뒤의 싸움터는 꺼져 있음');
    const root = PART === 'next' ? '.rs.fin .nx-k' : '.rs .rs-k', names = await ev(s => [...document.querySelectorAll(s + ' .ckb')].map(e => e.title), root); log('  살펴보기 단추: ' + names.join(' '));
    if (names.length < 3) no('살펴보기 단추가 모자람', names.join(','));
    for (const n of names) { const r = await rect(`${root} .ckb[title="${n}"]`); if (!r || !r.hit || !r.in) no(n + ' 단추가 가려졌거나 화면 밖', JSON.stringify(r)); else if (r.w < 40 || r.h < 40) no(n + ' 단추가 작음', r.w + '×' + r.h) }
    const main = await rect(PART === 'next' ? '.rs.fin .nx-b .b1.big' : '.rs .rs-f .b1.r'); if (!main || !main.hit || !main.in) no("'다음 장으로' 단추가 가려졌거나 화면 밖", JSON.stringify(main)); else ok(`'다음 장으로' ${main.w}×${main.h} 화면 안`);
    for (const n of names.slice(0, PART === 'next' ? 5 : 3)) {
      await touch(`${root} .ckb[title="${n}"]`, n); await sleep(500); const b = await st(), topIn = await ev(() => { const e = document.elementFromPoint(innerWidth / 2, innerHeight / 2); return !!e?.closest('#menu') });
      if (b.screen && b.screen !== 'result' && topIn && b.still && b.held) ok(`${n} 화면이 결과 화면 위에 열림(${b.screen})`); else no(n + ' 화면', JSON.stringify(b), topIn); if (n === names[0] || n === '마을') await pic('open_' + b.screen);
      const bk = await rect('#menu .top .back'); if (bk) await page.touchscreen.tap(bk.x, bk.y); else await page.keyboard.press('Escape'); await sleep(700);
      const c = await st(), back = await ev(() => !!document.querySelector('#scene .rs:not(.out)') && !document.querySelector('#menu').children.length); if (back && c.still && c.held && !/peek/.test(c.cls)) ok(n + ' 을 닫으니 이 화면으로 돌아옴'); else no(n + ' 을 닫은 뒤', JSON.stringify(c), back) }
    await pic('back');
    await touch(PART === 'next' ? '.rs.fin .nx-b .b1.big' : '.rs .rs-f .b1.r', '다음 장으로');
    const nx = await until(async () => { const s = await ev(() => { const g = window.__game; if (g.state.screen === 'story') window.__story?.end?.(true); return {screen: g.state.screen, busy: g.state.busy, ch: g.state.chapter, still: !!g.app.field?.still, held: !!g.app.held} }); return s.screen === 'field' && !s.busy ? s : null }, 70000);
    if (!nx) { no('다음 장이 열리지 않음', JSON.stringify(await st())); return } await sleep(1500); const d1 = await st(); await sleep(1500); const d2 = await st();
    if (nx.ch !== id && !d2.still && !d2.held && d2.t > d1.t) ok(`다음 장(${nx.ch})이 열려 싸움이 흐름: ${d1.t} → ${d2.t}초`); else no('다음 장', JSON.stringify([nx, d1, d2])); await pic('nextfield');
  }
  if (PART === 'vil') { // 가벼운 화질의 먹 그림 마을이 화면 아래까지 차는가
    await save(.3); await ev(() => window.__game.goto('village')); await sleep(1200); await pic('village');
    const r = await ev(() => { const e = document.querySelector('.vi-in'), q = e.getBoundingClientRect(), s = document.getElementById('stage').getBoundingClientRect(); return {mapBottom: Math.round(q.bottom), stageBottom: Math.round(s.bottom), w: Math.round(q.width)} });
    if (r.mapBottom >= r.stageBottom - 2) ok('마을 그림이 화면 아래까지 참', JSON.stringify(r)); else no('마을 그림 아래가 빔', JSON.stringify(r));
    const t = await rect('.vb.v-clinic'); if (t) { await page.touchscreen.tap(t.x, t.y); await sleep(700); await pic('village_sel'); const d = await ev(() => document.querySelector('.vi-d')?.classList.contains('on')); if (d) ok('건물을 누르면 설명이 열림'); else no('건물을 눌러도 설명이 안 열림', JSON.stringify(t)) } else no('진료소 단추가 없음') }
  if (PART === 'pfold') { // 멈춘 채로 전화기를 펴고 접어도 그림이 화면에 맞게 다시 그려지고, 싸움은 서 있는가
    await save(.3); await ev(() => window.__game.goto('field:haman')); await ev(() => window.__game.play()); await sleep(2500);
    await touch('#hud .tr .hp', '멈춤 단추'); const a = await st(); await pic('p1');
    const cv = () => ev(() => { const c = [...document.querySelectorAll('canvas')].map(c => { const q = c.getBoundingClientRect(); return {w: c.width, h: c.height, r: Math.round(q.right), b: Math.round(q.bottom), a: q.width * q.height} }).sort((x, y) => y.a - x.a)[0]; return {...c, iw: innerWidth, ih: innerHeight} });
    for (const [w, h] of [[835, 752], [752, 835], [840, 360]]) { await page.setViewportSize({width: w, height: h}); await sleep(1800); const c = await cv(), b = await st(), r = await rect('.pz .pz-b .b1');
      if (c.r >= c.iw - 1 && c.b >= c.ih - 1 && Math.abs(c.w / c.h - c.iw / c.ih) < .06) ok(`${w}x${h}: 멈춘 그림이 화면을 채움(그림 ${c.w}x${c.h})`); else no(`${w}x${h}: 멈춘 그림이 화면과 어긋남`, JSON.stringify(c));
      if (b.screen === 'pause' && b.still && b.t === a.t && r && r.hit && r.in) ok(`${w}x${h}: 멈춤 창이 그대로, 싸움은 서 있음`); else no(`${w}x${h}: 멈춤 창`, JSON.stringify([b, r])); await pic('p' + w) }
    await touch('.pz .pz-b .b1', '이어서 싸우기'); await sleep(1500); const e = await st(); if (e.screen === 'field' && !e.still && e.t > a.t) ok(`이어서 싸우기 → ${a.t} → ${e.t}초`); else no('이어서 싸우기', JSON.stringify(e));
    // 다른 앱에 다녀오는 것: 멈춤 창이 열린 채 화면이 숨었다 돌아와도 서 있고, 닫으면 이어진다
    await touch('#hud .tr .hp', '멈춤 단추'); const v0 = await st();
    await ev(() => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => true}); Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'hidden'}); document.dispatchEvent(new Event('visibilitychange')) }); await sleep(800);
    await ev(() => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => false}); Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'visible'}); document.dispatchEvent(new Event('visibilitychange')) }); await sleep(1500);
    const v1 = await st(); if (v1.screen === 'pause' && v1.still && v1.t === v0.t) ok('다른 앱에 다녀와도 멈춤 창이 그대로, 싸움은 서 있음'); else no('다른 앱에 다녀온 뒤', JSON.stringify([v0, v1]));
    await touch('.pz .pz-b .b1', '이어서 싸우기'); await sleep(1500); const v2 = await st(); if (!v2.still && v2.t > v1.t) ok(`다녀온 뒤에도 이어짐 ${v1.t} → ${v2.t}초`); else no('다녀온 뒤 이어서 싸우기', JSON.stringify(v2)) }
  log(bad ? `안 된 것 ${bad}` : '모두 됨');
};
