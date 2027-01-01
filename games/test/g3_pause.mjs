// 3안: 잠시 멈춤 · 다음 장 화면의 살펴보기 단추 · 자동 전투의 무예 쓰기를 진짜 손가락 누르기로 확인한다.
//   PART=auto|hole|pause|mid|keys|buzz|snd|next|rep|scroll|scroll2   (기록 책을 손가락으로 넘기는 시험은 test/rec_ghost.mjs) [PIC=그림 앞이름]   (buzz 는 HERO=mumyeong|muin 둘 다) node test/pub.mjs <묶은 폴더> --size 844x390 --dpr 1 --touch --query "q=low&nofx=1&seed=1&hero=mumyeong" --time 100 --do test/g3_pause.mjs --out x.png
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
      await ev(() => { const g = window.__game; g.app.setAuto(false); g.step(5500, false); g.app.field.F.hero.skills.forEach(s => { s.cd = 0 }); window.__used = []; g.app.field.on('skill', e => window.__used.push(e.id)); g.step(200, true); g.play() }); await sleep(900); await until(() => ev(() => { const e = document.querySelectorAll('#hud .hx:not(.ult)')[4], r = e.getBoundingClientRect(), top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return e === top || e.contains(top) }), 9000); await sleep(300);   // 손으로 싸울 때는 무예 단추가 위로 옮겨 앉는다(아래에 베기·피하기가 생긴다): 자리를 잡은 뒤에 잰다
      const b = await ev(() => { const e = document.querySelectorAll('#hud .hx:not(.ult)')[4], r = e.getBoundingClientRect(), top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return {x: r.x + r.width / 2, y: r.y + r.height / 2, hit: e === top || e.contains(top), off: e.classList.contains('off'), ph: window.__game.app.field.state.phase} }); if (!b.hit) { no('다섯째 단추가 다른 것에 가려짐', JSON.stringify(b), await ev(() => { const e = document.querySelectorAll('#hud .hx:not(.ult)')[4], r = e.getBoundingClientRect(), t = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2), g = window.__game; return JSON.stringify({top: (t?.className || t?.tagName || '').toString().slice(0, 40), par: (t?.parentElement?.className || '').toString().slice(0, 40), hud: document.getElementById('hud').className, root: g.app.root.className, still: !!g.app.field.still, nav: g.app.nav.top, auto: g.P.set.auto}) })); await pic('hole_cover') } await page.touchscreen.tap(b.x, b.y); await sleep(900);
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
  if (PART === 'mid') {   // 싸우는 도중 멈추고 무예 묶음을 바꾸거나 단련을 올리면, 그 싸움에 바로 들어가고 단추와 실제 무예가 어긋나지 않는가
    await save(.3); await ev(() => { const P = window.__game.P, a = P.arts.sets[P.arts.cur].filter(Boolean); P.arts.sets[1] = [a[4] || a[0], null, a[2] || a[0], a[1] || null, a[0]].map((x, i, L) => x && L.indexOf(x) === i ? x : null); P.res.meok = Math.max(P.res.meok || 0, 9e6) });
    await ev(() => window.__game.goto('field:haman')); await ev(() => window.__game.play()); await sleep(2600);
    const sk = () => ev(() => { const g = window.__game, f = g.app.field, P = g.P; return {field: f.state.skills.map(s => s.id), set: P.arts.sets[P.arts.cur], cur: P.arts.cur, hud: [...document.querySelectorAll('#hud .hx:not(.ult)')].map(e => e.className.replace(/\s+/g, ' ')), atk: f.F.hero.stats?.atk, hp: f.F.hero.maxHp} });
    const s0 = await sk(); log('  처음: 묶음 ' + s0.cur + ' ' + JSON.stringify(s0.set) + ' / 싸움터 ' + s0.field.join(','));
    // 첫째 묶음에만 있는 무예를 하나 써 둔다(식는 시간이 돌기 시작)
    const lone = await ev(() => { const P = window.__game.P; return P.arts.sets[0].find(id => id && !P.arts.sets[1].includes(id)) || null }); let cd0 = 0;
    for (let k = 0; lone && k < 8 && !(cd0 > 0); k++) { cd0 = await ev(id => { const f = window.__game.app.field, L = f.state.skills, j = L.findIndex(q => q.id === id); if (j < 0) return -1; if (!(L[j].cd > 0)) f.skill(j); return L[j].cd }, lone); if (!(cd0 > 0)) await sleep(350) }
    await touch('#hud .tr .hp', '멈춤 단추'); await touch('.pz .ckb[title="무예"]', '무예'); const a1 = await st(); if (a1.screen !== 'arts' || !a1.still) no('멈춘 채 무예 화면이 안 열림', JSON.stringify(a1));
    if (lone) cd0 = await ev(id => window.__game.app.field.state.skills.find(q => q.id === id)?.cd ?? -1, lone);
    await touch('#menu .ps button:nth-child(2)', '둘째 묶음'); await sleep(400);
    // 묶음을 오가도 식는 시간이 지워지지 않는가: 첫째 묶음에만 있는 무예를 미리 써 두었다(위). 둘째로 갔다가 첫째로 돌아와도 식는 중이어야 한다
    if (lone && cd0 > 0) { await touch('#menu .ps button:nth-child(1)', '첫째 묶음'); await sleep(400); const c1 = await ev(id => { const s = window.__game.app.field.state.skills.find(q => q.id === id); return s ? {cd: s.cd, ready: s.ready} : null }, lone); if (c1 && c1.cd > 0 && !c1.ready) ok(`묶음을 오가도 ${lone} 의 식는 시간이 남아 있음: ${cd0.toFixed(1)} → ${c1.cd.toFixed(1)}초`); else no('묶음을 오가니 식는 시간이 지워짐', JSON.stringify([lone, cd0, c1])); await touch('#menu .ps button:nth-child(2)', '다시 둘째 묶음'); await sleep(400) } else log('  (식는 시간 시험은 건너뜀: 미리 쓴 무예가 없음 ' + JSON.stringify([lone, cd0]) + ')');
    await pic('mid_arts'); await touch('#menu .top .back', '뒤로'); await sleep(500);
    const a2 = await st(); if (a2.screen !== 'pause' || !a2.still) no('무예를 닫은 뒤 멈춤 창으로 돌아오지 않음', JSON.stringify(a2));
    await touch('.pz .ckb[title="성장"]', '성장'); await sleep(500); const tr = await rect('#menu .trr .trb'); if (tr) { await page.touchscreen.tap(tr.x, tr.y); await sleep(400); await page.touchscreen.tap(tr.x, tr.y); await sleep(400) } else log('  (단련 단추를 못 찾음: 성장은 건너뜀)'); await touch('#menu .top .back', '뒤로'); await sleep(400);
    await touch('.pz .pz-b .b1', '이어서 싸우기'); await sleep(1200); const s1 = await sk(), want = s1.set.filter(Boolean);
    log('  바꾼 뒤: 묶음 ' + s1.cur + ' ' + JSON.stringify(s1.set) + ' / 싸움터 ' + s1.field.join(','));
    if (s1.cur === 1 && JSON.stringify(s1.field) === JSON.stringify(want)) ok('바꾼 묶음이 그 싸움에 바로 들어감'); else no('바꾼 묶음이 싸움터에 들어가지 않음', JSON.stringify(s1));
    if (tr) { if (s1.atk !== s0.atk || s1.hp !== s0.hp) ok(`단련이 그 싸움에 바로 들어감: 공격 ${s0.atk} → ${s1.atk}, 체력 ${s0.hp} → ${s1.hp}`); else no('단련을 올렸는데 싸움터의 힘이 그대로', JSON.stringify([s0.atk, s1.atk, s0.hp, s1.hp])) }
    const e1 = await st(); if (e1.screen !== 'field' || e1.still) no('이어서 싸우기 뒤에도 서 있음', JSON.stringify(e1));
    // 자동으로 20초: 새 묶음의 무예만, 칸마다 쓰는가. 단추의 식는 모습이 실제와 맞는가
    const r = await ev(async () => { const g = window.__game, f = g.app.field, n = {}, hx = () => [...document.querySelectorAll('#hud .hx:not(.ult)')]; f.on('skill', e => { n[e.id] = (n[e.id] || 0) + 1 }); let wrong = 0, ticks = 0;
      for (let i = 0; i < 420 && !/clear|outro|dead/.test(f.state.phase); i++) { g.step(100, false); ticks++; const E = hx(), cur = g.P.arts.sets[g.P.arts.cur]; E.forEach((e, j) => { const on = e.classList.contains('off'), s = f.state.skills.find(q => q.id === cur[j]); if (cur[j] && s && on !== (s.cd > 0)) wrong++; if (!cur[j] && on) wrong++ }); if (i % 12 === 11) await new Promise(r => setTimeout(r, 0)) }
      return {n, wrong, ticks, phase: f.state.phase} });
    log('  바꾼 뒤 자동 ' + (r.ticks / 10) + '초(' + r.phase + ') 무예 쓴 횟수 ' + JSON.stringify(r.n) + ', 단추와 실제가 어긋난 횟수 ' + r.wrong);
    const gone = s0.set.filter(id => id && !want.includes(id)), out = Object.keys(r.n).filter(id => gone.includes(id)); /* 부관의 무예(ally_…)와 비기는 다섯 칸 밖의 것이라 세지 않는다 */ if (out.length) no('묶음에서 뺀 무예가 나감', out.join(',')); for (const id of want) if (!(r.n[id] >= 1)) no('새 묶음의 ' + id + ' 을 한 번도 쓰지 않음'); if (!out.length && want.every(id => r.n[id] >= 1)) ok('새 묶음의 무예를 칸마다 씀'); if (r.wrong > 6) no('단추의 준비 표시가 실제 무예와 다름', r.wrong); else ok('단추의 준비 표시가 실제와 맞음');
    await ev(() => window.__game.play()); await sleep(400); await pic('mid_after');
  }
  if (PART === 'keys') {   // 멈춰 선 동안 누른 글쇠(필살기·무예·피하기·자동 바꾸기·보는 법)는 버려지는가 · 통계 창의 '싸운 시간'이 멈춘 동안 서 있는가
    await save(.3); await ev(() => window.__game.goto('field:haman')); await ev(() => window.__game.play()); await sleep(2600); await ev(() => window.__game.app.setAuto(false)); await sleep(300);
    await page.keyboard.press('p'); await sleep(700); const a = await st(); if (a.screen === 'pause' && a.still) ok('P 글쇠로 멈춤'); else no('P 글쇠로 멈추지 않음', JSON.stringify(a));
    const snap = () => ev(() => { const g = window.__game, H = g.app.field.F.hero; return {auto: g.app.field.state.auto, cam: g.P.set.camera, buf: Object.keys(H.buf || {}).filter(k => H.buf[k]).join(','), ult: Math.round(H.ult.v), st: H.st, top: g.app.nav.top} });
    await ev(() => { const H = window.__game.app.field.F.hero; H.ult.v = H.ult.max; H.ult.ready = true; H.skills.forEach(s => { s.cd = 0 }) }); const b = await snap();
    for (const k of ['r', '1', '2', 'j', 'k', 'u', 'o', 'c']) { await page.keyboard.press(k); await sleep(70) } const c = await snap();
    if (c.top !== 'pause') no('글쇠를 누르자 멈춤 창이 닫힘', JSON.stringify(c)); else if (c.buf === b.buf && c.auto === b.auto && c.cam === b.cam) ok('멈춘 동안 누른 글쇠 여덟 개가 아무 일도 하지 않음(쌓인 누름 없음, 자동·보는 법 그대로)'); else no('멈춘 동안 누른 글쇠가 먹음', JSON.stringify([b, c]));
    await page.keyboard.press('p'); await sleep(900); const d = await snap(), e = await st(); if (e.screen === 'field' && !e.still && d.ult === b.ult && d.auto === b.auto) ok(`이어서 싸워도 필살기가 저절로 나가지 않음(기 ${d.ult} 그대로)`); else no('이어서 싸우자 멈춘 동안 누른 것이 나감', JSON.stringify([b, d, e]));
    await ev(() => window.__game.app.nav.open('stats')); await sleep(700); const row = () => ev(() => { const t = [...document.querySelectorAll('.sx *')].filter(x => !x.children.length).map(x => x.textContent.trim()), i = t.findIndex(x => x.includes('싸운 시간')); return {txt: i < 0 ? null : t.slice(i, i + 2).join(' '), time: +window.__game.app.field.state.time.toFixed(2), top: window.__game.app.nav.top} });
    const s1 = await row(); await sleep(2600); const s2 = await row(); if (s1.txt && s1.txt === s2.txt && s1.time === s2.time) ok(`통계 창을 연 동안 '싸운 시간'이 서 있음: ${s1.txt}`); else no('통계 창의 시간이 멈춘 동안에도 감', JSON.stringify([s1, s2])); await pic('stats');
    await page.keyboard.press('Escape'); await sleep(500);
  }
  if (PART === 'snd') {   // 타격 소리: 주인공이 맞힐 때 새 소리(칼 hit_cut · 발차기 hit_kick)를 부르는가, 브라우저가 그 소리를 실제로 트는가. OLD=1 이면 소리 목록이 예전 것일 때 예전 소리로 물러나는지 본다
    const HERO = process.env.HERO || 'mumyeong', OLD = !!process.env.OLD, mine = HERO === 'muin' ? 'hit_kick' : 'hit_cut', other = HERO === 'muin' ? 'hit_cut' : 'hit_kick', len = HERO === 'muin' ? 220 : 160;
    await ev(() => { window.__st = []; const o = AudioBufferSourceNode.prototype.start; AudioBufferSourceNode.prototype.start = function (...a) { try { window.__st.push(Math.round(this.buffer.duration * 1000)) } catch {} return o.apply(this, a) } });
    const reqs = []; page.on('request', q => { if (/p_g3hit\.mp3/.test(q.url())) reqs.push(1) });
    await ev(() => window.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true})));      // 실제 놀이에서는 싸움 전에 이미 화면을 눌렀다(소리 틀이 만들어져 있다)
    await save(.3); await ev(() => window.__game.goto('field:haman'));
    { const pre = await until(() => reqs.length > 0, OLD ? 5000 : 20000), early = await ev(() => window.__st.filter(x => x === 160 || x === 220).length);      // 첫 타격 소리가 늦거나 빠지지 않게: 싸움을 열 때 타격 소리 묶음을 미리 받는가(어느 싸움 곡이든)
      if (!OLD) { if (pre && !early) ok('싸움을 열 때 타격 소리 묶음을 미리 받음(첫 타격 전에)'); else no('타격 소리 묶음을 미리 받지 않음', JSON.stringify({pre: !!pre, early})) } else if (pre) no('예전 목록인데 새 묶음을 찾음'); else ok('예전 목록일 때는 새 묶음을 찾지 않음') }
    await page.touchscreen.tap(Math.round(size.width * .45), Math.round(size.height * .45)); await sleep(300);      // 소리는 화면을 한 번 눌러야 켜진다
    await ev(() => { const g = window.__game, F = g.app.field.F, o = F.sfx; window.__sf = []; F.sfx = (n, q = {}) => { window.__sf.push([n, +(q.vol ?? 1).toFixed(2)]); return o(n, q) }; g.app.setAuto(true) }); for (let i = 0; i < 24; i++) { await ev(() => window.__game.step(500, false)); await sleep(120) }      // 그림 없이 싸움을 12초 앞으로(느린 시험 기계에서도 적과 맞붙게). 사이사이 쉬어 소리가 실제로 나갈 틈을 준다
    await ev(() => window.__game.play()); await sleep(3000);
    const r = await ev(() => { const c = {}, v = {}; for (const [n, q] of window.__sf) { c[n] = (c[n] || 0) + 1; v[n] = Math.max(v[n] || 0, q) } const d = {}; for (const x of window.__st) d[x] = (d[x] || 0) + 1; return {c, v, d, kick: !!window.__game.app.field.F.kick, t: +window.__game.app.field.state.t.toFixed(1)} });
    const hits = Object.fromEntries(Object.entries(r.c).filter(([n]) => /^(hit_|melee_hit|kick_hit)/.test(n))); log(`  ${HERO} 싸움 시계 ${r.t}초 동안 부른 맞는 소리`, JSON.stringify(hits), '· 가장 크게 부른 값', JSON.stringify(Object.fromEntries(Object.keys(hits).map(n => [n, r.v[n]]))));
    log('  브라우저가 튼 소리의 길이(ms: 횟수)', JSON.stringify(r.d));
    if ((r.c[mine] || 0) + (r.c[mine + '_big'] || 0) >= 3) ok(`주인공이 맞힐 때 새 소리를 부름: ${mine} ${r.c[mine] || 0}번, ${mine}_big ${r.c[mine + '_big'] || 0}번`); else no('새 타격 소리를 부르지 않음', JSON.stringify(hits));
    if (r.c[other] || r.c[other + '_big']) no('다른 주인공의 타격 소리를 부름', JSON.stringify(hits)); else ok('다른 주인공의 타격 소리는 부르지 않음');
    if (HERO === 'muin' && r.c.kick_hit > (r.c[mine] || 0)) no('발차기 소리가 예전 것과 겹쳐 남', JSON.stringify(hits));
    if ((r.v[mine] || 0) > .86 || (r.v[mine + '_big'] || 0) > .86) no('부르는 크기가 정한 값(.8/.85)보다 큼', JSON.stringify(r.v));
    if (!OLD) { if (r.d[len] >= 1) ok(`브라우저가 새 소리를 실제로 틂(길이 ${len}ms 짜리 ${r.d[len]}번. 빨리 돌린 시험이라 부른 것 가운데 일부만 나간다)`); else no(`브라우저가 새 소리를 틀지 않음(길이 ${len}ms 짜리가 없음)`, JSON.stringify(r.d)) }
    else { if (!r.d[160] && !r.d[220] && r.d[300] >= 2) ok(`소리 목록이 예전 것이면 예전 소리로 물러남(300ms 짜리 ${r.d[300]}번, 새 소리 0번)`); else no('예전 목록일 때 물러나지 않음', JSON.stringify(r.d)) }
    await pic('snd');
  }
  if (PART === 'buzz') {   // 필살기 진동: 필살기의 큰 순간마다 차례대로 울리는가 · 설정에서 끄면 안 울리는가 · 싸움이 서면 그치는가 · 브라우저 진동으로도 가는가
    await ev(() => { window.__bz = []; window.OrehPhone = {status: () => JSON.stringify({temp: 31, level: 80, thermal: 0, room: .4, avail: 5200, total: 11600, low: false}), awake() {}, checking() {}, share() {}, home() {}, buzz: s => window.__bz.push({via: 'app', p: JSON.parse(s)})} });
    await save(.3); await ev(() => window.__game.goto('field:haman')); await ev(() => window.__game.play()); await sleep(2500);
    const cast = (stopAt = -1) => ev(async stopAt => { const g = window.__game, f = g.app.field, H = f.F.hero; g.app.setAuto(false); g.step(300, false); window.__bz.length = 0; H.ult.v = H.ult.max; H.ult.ready = true; H.press('ult'); const at = []; let n0 = 0;
      for (let i = 0; i < 55; i++) { g.step(100, false); if (i === stopAt) { f.setStill(true); f.setStill(false) } while (window.__bz.length > n0) { const b = window.__bz[n0++]; at.push({t: +((i + 1) * .1).toFixed(1), via: b.via, ms: Array.isArray(b.p) ? b.p.reduce((a, q) => a + (Array.isArray(q) ? q[0] : q), 0) : 0, top: Array.isArray(b.p) && b.p.length && Array.isArray(b.p[0]) ? Math.max(...b.p.map(q => q[1])) : -1, n: Array.isArray(b.p) ? b.p.length : -1, raw: JSON.stringify(b.p)}) } if (i % 10 === 9) await new Promise(r => setTimeout(r, 0)) }
      g.app.setAuto(true); return {at, st: H.st, ult: Math.round(H.ult.v)} }, stopAt);
    const a = await cast(); log('  필살기 진동(앱 다리): ' + a.at.map(q => `${q.t}초 ${q.ms}ms 세기${q.top}`).join(' · '));
    const want = 5; if (a.at.length === want && a.at.every((q, i) => !i || q.t - a.at[i - 1].t > .25)) ok(`필살기 한 번에 ${want}번, 서로 겹치지 않게 차례대로 울림`); else no(`울린 횟수가 ${want}번이 아니거나 서로 겹침`, JSON.stringify(a.at));
    const lastB = a.at[a.at.length - 1]; if (lastB && lastB.top === 255 && lastB.ms >= 500 && a.at.every(q => q.ms <= lastB.ms)) ok('마지막 터지는 순간이 가장 길고 세다'); else no('마지막 진동이 가장 크지 않음', JSON.stringify(lastB));
    if (a.at.every((q, i) => !i || q.t >= a.at[i - 1].t) && a.at[0]?.t <= .3) ok('첫 울림은 필살기를 여는 순간'); else no('차례가 이상함', JSON.stringify(a.at.map(q => q.t)));
    // 싸움이 서면(멈춤) 울리던 것도 그친다
    const b = await cast(1); const stop = b.at.find(q => q.n === 0); if (stop && stop.t <= .3) ok('싸움이 서면 울리던 진동이 그침'); else no('멈춰도 진동을 그치라는 말이 없음', JSON.stringify(b.at.slice(0, 4)));
    // 설정에서 끈다 → 울리지 않는다 → 다시 켜면 한 번 울려 보인다
    await ev(() => window.__game.play()); await sleep(300); await touch('#hud .tr .hp', '멈춤 단추'); await touch('.pz .pz-b .b0', '설정'); await ev(() => { const q = [...document.querySelectorAll('#menu button')].find(e => e.textContent.trim() === '싸움'); if (q) q.dataset.t = 'tabplay' }); await touch('#menu [data-t="tabplay"]', '싸움 갈래'); await sleep(300);
    await ev(() => { const q = [...document.querySelectorAll('#menu .srow.sw')].find(e => e.textContent.includes('필살기 진동')); if (q) q.dataset.t = 'buzzrow' }); await pic('buzz_set'); const row = await touch('#menu [data-t="buzzrow"]', '필살기 진동 줄'); const off = await ev(() => ({set: window.__game.P.set.buzz, n: window.__bz.length})); if (row && off.set === false) ok('설정에서 진동을 끔'); else no('진동 끄기', JSON.stringify(off));
    await page.keyboard.press('Escape'); await sleep(300); await touch('.pz .pz-b .b1', '이어서 싸우기'); await sleep(500); const c = await cast(); if (c.at.filter(q => q.n > 0).length === 0) ok('끄면 필살기에도 울리지 않음'); else no('껐는데도 울림', JSON.stringify(c.at));
    await ev(() => window.__game.play()); await sleep(300); await touch('#hud .tr .hp', '멈춤 단추'); await touch('.pz .pz-b .b0', '설정'); await ev(() => { const q = [...document.querySelectorAll('#menu button')].find(e => e.textContent.trim() === '싸움'); if (q) q.dataset.t = 'tabplay' }); await touch('#menu [data-t="tabplay"]', '싸움 갈래'); await sleep(300); await ev(() => { window.__bz.length = 0; const q = [...document.querySelectorAll('#menu .srow.sw')].find(e => e.textContent.includes('필살기 진동')); if (q) q.dataset.t = 'buzzrow' });
    await touch('#menu [data-t="buzzrow"]', '필살기 진동 줄'); const on = await ev(() => ({set: window.__game.P.set.buzz, n: window.__bz.filter(q => q.p.length).length})); if (on.set === true && on.n === 1) ok('다시 켜면 한 번 울려 보임'); else no('진동 켜기', JSON.stringify(on)); await page.keyboard.press('Escape'); await sleep(300); await touch('.pz .pz-b .b1', '이어서 싸우기'); await sleep(400);
    // 브라우저 진동(앱이 아닐 때): 다리를 떼고 navigator.vibrate 를 적는다
    await ev(() => { delete window.OrehPhone.buzz; window.__bz.length = 0; navigator.vibrate = p => { window.__bz.push({via: 'web', p}); return true } }); const d = await cast(); const web = d.at.filter(q => q.via === 'web' && q.n > 0);
    log('  필살기 진동(브라우저): ' + d.at.map(q => `${q.t}초 ${q.raw}`).join(' · ')); if (web.length === want && web.every(q => /^\[[0-9,]+\]$/.test(q.raw))) ok(`브라우저 진동으로도 ${want}번, 숫자 무늬로 감`); else no('브라우저 진동', JSON.stringify(d.at));
    await ev(() => window.__game.play()); await sleep(300);
  }
  if (PART === 'pause') {
    await save(.3); await ev(() => window.__game.goto('field:haman')); await ev(() => window.__game.play()); await sleep(2600);
    const a = await st(); if (a.still || a.screen !== 'field') no('싸움이 시작되지 않음', JSON.stringify(a)); await pic('fight');
    const hp = await touch('#hud .tr .hp', '멈춤 단추'); const b = await st(); await sleep(1500); const c = await st();
    if (b.screen === 'pause' && b.still && c.t === b.t) ok(`멈춤 단추(${hp?.w}×${hp?.h}) → 싸움이 섬: ${b.t}초에서 1.5초 뒤에도 ${c.t}초`); else no('멈춤이 안 됨', JSON.stringify([a, b, c])); await pic('pause');
    const row = await ev(() => [...document.querySelectorAll('.pz .ckb')].map(e => e.title)); log('  멈춤 창의 단추: ' + row.join(' '));
    await touch('.pz .ckb[title="성장"]', '성장'); const d = await st(); if (d.screen === 'growth' && d.still) ok('멈춘 채 성장 화면이 열림'); else no('성장 화면', JSON.stringify(d)); await pic('growth');
    await touch('#menu .top .back', '뒤로'); await sleep(900); const e0 = await st(); if (e0.screen === 'pause' && e0.still && e0.t === c.t) ok('성장을 닫으니 멈춤 창으로 돌아옴(싸움은 선 채)'); else no('성장을 닫은 뒤 멈춤 창이 아님', JSON.stringify(e0)); await pic('pause_back');
    // 집 단추로 닫아도 멈춤 창으로. 그 사이 싸움은 한 순간도 흐르지 않는다
    await touch('.pz .ckb[title="장비"]', '장비'); await sleep(300); await touch('#menu .top .homeb', '집'); await sleep(700); const e1 = await st(); if (e1.screen === 'pause' && e1.still && e1.t === c.t) ok('집 단추로 닫아도 멈춤 창으로 돌아옴'); else no('집 단추 뒤', JSON.stringify(e1));
    await touch('.pz .pz-b .b1', '이어서 싸우기'); await sleep(1300); const e = await st(); if (e.screen === 'field' && !e.still && e.t > c.t) ok(`이어서 싸우기를 누르니 이어짐: ${c.t} → ${e.t}초`); else no('이어서 싸우기를 눌러도 이어지지 않음', JSON.stringify(e));
    // 멈춤 → 설정(겹쳐 열림) → 닫으면 멈춤 창으로 → 이어서 싸우기
    await touch('#hud .tr .hp', '멈춤 단추'); await touch('.pz .pz-b .b0', '설정'); const f1 = await st(); await pic('settings'); if (f1.screen === 'settings' && f1.still) ok('멈춤 창에서 설정이 겹쳐 열림'); else no('설정', JSON.stringify(f1));
    await page.keyboard.press('Escape'); await sleep(400); const f2 = await st(); if (f2.screen === 'pause' && f2.still) ok('설정을 닫으면 멈춤 창으로 돌아옴'); else no('설정을 닫은 뒤', JSON.stringify(f2));
    await touch('.pz .pz-b .b1', '이어서 싸우기'); await sleep(1200); const f3 = await st(); if (f3.screen === 'field' && !f3.still && f3.t > f2.t) ok(`이어서 싸우기 → ${f2.t} → ${f3.t}초`); else no('이어서 싸우기', JSON.stringify(f3));
    // 차림표도 싸움을 세운다
    await touch('#hud .tr .hm', '차림표'); const m1 = await st(); await sleep(1200); const m2 = await st(); if (m1.screen === 'menu' && m1.still && m2.t === m1.t) ok('차림표를 열어도 싸움이 섬'); else no('차림표', JSON.stringify([m1, m2])); await pic('menu');
    await page.keyboard.press('Escape'); await sleep(1000); const m3 = await st(); if (!m3.still && m3.t > m2.t) ok('차림표를 닫으니 이어짐'); else no('차림표를 닫은 뒤', JSON.stringify(m3));
    // 왼쪽 아래의 '무예' 단추로 바로 열어도 선다
    const sc = await rect('#hud .bl .sc[data-go="arts"]'); if (sc) { await page.touchscreen.tap(sc.x, sc.y); await sleep(700); const g1 = await st(); await sleep(1000); const g2 = await st(); if (g1.screen === 'arts' && g1.still && g2.t === g1.t) ok('무예 화면을 여는 동안 싸움이 섬'); else no('무예 화면', JSON.stringify([g1, g2])); await ev(() => window.__game.app.root.querySelector('#menu .top .back') && 0); await page.keyboard.press('Escape'); await sleep(900); const g3 = await st(); if (g3.screen === 'pause' && g3.still && g3.t === g2.t) ok('싸움 화면에서 바로 연 무예를 닫으니 멈춤 창으로(싸움은 선 채)'); else no('무예 화면을 닫은 뒤', JSON.stringify(g3)); await touch('.pz .pz-b .b1', '이어서 싸우기'); await sleep(900); const g4 = await st(); if (g4.screen === 'field' && !g4.still && g4.t > g3.t) ok('이어서 싸우기를 누르니 이어짐'); else no('무예를 본 뒤 이어서 싸우기', JSON.stringify(g4)) }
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
  if (PART === 'scroll') {   // 다음 장 화면 → 두루마리 → 이야기: 이야기가 맨 위에 보이는가 · 겹쳐 뜨지 않는가 · 끝나면 두루마리로 돌아오는가 · '다시 걷기'로 싸움이 열리는가 (검토에서 나온 것)
    await save(.14); const id = await ev(() => window.__game.P.prog.cur); log('  장: ' + id); await ev(id => { window.__game.goto('result:' + id) }, id);
    const got = await until(async () => { const s = await ev(() => { const g = window.__game; if (g.state.screen === 'story') window.__story?.end?.(true); return {screen: g.state.screen, rs: !!document.querySelector('#scene .rs:not(.out)'), res: !!window.__result} }); return s.rs && s.res }, 60000);
    if (!got) { no('결과 화면이 뜨지 않음'); return } await sleep(1500); await ev(() => window.__result.fin()); await sleep(1300);
    await ev(() => { const q = [...document.querySelectorAll('.rs.fin .nx-b button')].find(e => e.textContent.includes('두루마리')); if (q) q.dataset.t = 'toscroll' }); await touch('[data-t="toscroll"]', '두루마리');
    const sc = await until(async () => { const s = await st(); return s.screen === 'scroll' && !s.busy ? s : null }, 15000); if (!sc) { no('두루마리가 열리지 않음', JSON.stringify(await st())); return } await sleep(1000); log('  두루마리가 열림: ' + JSON.stringify(sc));
    const mark = () => ev(() => { for (const e of document.querySelectorAll('#menu .sc-b button')) { if (e.textContent.includes('이야기')) e.dataset.t = 'story'; if (/다시 걷기|출발/.test(e.textContent)) e.dataset.t = 'go' } });
    await mark(); const sb = await rect('[data-t="story"]'); if (!sb) { no("'이야기' 단추가 없음"); return } await page.touchscreen.tap(sb.x, sb.y); await sleep(1300);
    const see = () => ev(() => { const L = document.querySelectorAll('.sty'), e = L[L.length - 1], top = document.elementFromPoint(innerWidth / 2, innerHeight / 2); return {n: L.length, top: !!e && !!top && e.contains(top), cls: (top?.className || top?.tagName || '').toString().slice(0, 40), root: e?.parentElement?.id || ''} });
    const v = await see(); if (v.n === 1 && v.top) ok('이야기가 두루마리 위에 보임', JSON.stringify(v)); else no('이야기가 보이지 않음(두루마리에 가려짐)', JSON.stringify(v)); await pic('story');
    await page.touchscreen.tap(sb.x, sb.y); await sleep(700); const v2 = await see(); if (v2.n === 1) ok('같은 자리를 또 눌러도 이야기가 겹쳐 뜨지 않음'); else no('이야기가 겹쳐 뜸', JSON.stringify(v2));
    const sk = await rect('.sty .stb.sk'); if (sk?.hit) { await page.touchscreen.tap(sk.x, sk.y); await sleep(400) }   // '건너뛰기' 단추로 한 편을 넘긴다. 나머지는 시험 손잡이로 끝낸다(사라지는 순간에 누르면 밑의 단추를 누르게 되므로 따로 본다)
    await ev(() => { window.__gone = 0; new MutationObserver(() => { if (!document.querySelector('.sty') && !window.__gone) window.__gone = performance.now() }).observe(document.getElementById('menu'), {childList: true}) });
    const done = await until(async () => { await ev(() => window.__story?.end?.(true)); await sleep(60); return (await see()).n === 0 }, 30000);
    if (sk) { await page.touchscreen.tap(sk.x, sk.y); const late = await ev(() => Math.round(performance.now() - window.__gone)); await sleep(500); const s2 = await st(); if (s2.screen === 'scroll') ok(`이야기가 걷힌 직후(${late}ms 뒤) 같은 자리를 눌러도 밑의 단추가 눌리지 않음`); else no('이야기가 걷힌 직후의 손길이 밑의 단추를 누름', late + 'ms', JSON.stringify(s2)) } await sleep(400);
    const back = await ev(() => { const top = document.elementFromPoint(innerWidth / 2, innerHeight / 2); return {inScroll: !!top?.closest('#menu .s-scroll'), screen: window.__game.state.screen} }); if (done && back.inScroll) ok('이야기가 끝나면 두루마리로 돌아옴'); else no('이야기가 끝난 뒤', JSON.stringify(back), done);
    await mark(); await touch('[data-t="go"]', '다시 걷기');
    const nx = await until(async () => { const s = await ev(() => { const g = window.__game; return {screen: g.state.screen, busy: g.state.busy, ch: g.state.chapter, still: !!g.app.field?.still, held: !!g.app.held, sty: document.querySelectorAll('.sty').length} }); if (s.sty) await ev(() => window.__story?.end?.(true)); return s.screen === 'field' && !s.busy && !s.sty ? s : null }, 70000);
    if (!nx) { no('싸움이 열리지 않음', JSON.stringify(await st())); return } await sleep(1500); const d1 = await st(); await sleep(1500); const d2 = await st(), cov = await see();
    if (!d2.still && !d2.held && d2.t > d1.t && cov.n === 0) ok(`'다시 걷기'로 싸움이 열려 흐름(${nx.ch}): ${d1.t} → ${d2.t}초, 이야기가 덮고 있지 않음`); else no('다시 걷기', JSON.stringify([nx, d1, d2, cov])); await pic('field');
  }
  if (PART === 'scroll2') {   // 결과 화면 위에서 부관 → 두루마리 보기로 연 두루마리: '출발/다시 걷기'가 먹는가 · 닫으면 결과 화면의 음악으로 돌아오는가
    await save(.3); await ev(() => window.__game.goto('result:haman'));
    const got = await until(async () => { const s = await ev(() => { const g = window.__game; if (g.state.screen === 'story') window.__story?.end?.(true); return {screen: g.state.screen, rs: !!document.querySelector('#scene .rs:not(.out)'), res: !!window.__result} }); return s.rs && s.res }, 60000);
    if (!got) { no('결과 화면이 뜨지 않음'); return } await sleep(1500); const m0 = await ev(() => window.__audio?.now || window.__game.audio?.now || null);
    const r0 = await rect('.rs .rs-k .ckb[title="부관"]'); if (!r0) { no('부관 단추가 없음', (await ev(() => [...document.querySelectorAll('.rs .rs-k .ckb')].map(e => e.title))).join(',')); return } await page.touchscreen.tap(r0.x, r0.y); await sleep(900);
    const opened = await ev(() => { const g = window.__game; g.app.nav.open('scroll', {battle: 'chuncheon'}); return g.state.screen }); await sleep(1200); log('  결과 화면 위에서 두루마리를 엶: ' + opened + ' ' + JSON.stringify(await st()));
    await ev(() => { for (const e of document.querySelectorAll('#menu .sc-b button')) if (/다시 걷기|출발/.test(e.textContent)) e.dataset.t = 'go' }); const gb = await rect('[data-t="go"]'); if (!gb) { ok("결과 화면 위의 두루마리에는 '출발' 단추를 내놓지 않음") } else {
      await page.touchscreen.tap(gb.x, gb.y);
      const nx = await until(async () => { const s = await ev(() => { const g = window.__game; if (document.querySelector('.sty')) window.__story?.end?.(true); return {screen: g.state.screen, busy: g.state.busy, ch: g.state.chapter, still: !!g.app.field?.still, held: !!g.app.held} }); return s.screen === 'field' && !s.busy ? s : null }, 60000);
      if (nx && nx.ch === 'chuncheon') { await sleep(1200); const d1 = await st(); await sleep(1300); const d2 = await st(); if (!d2.still && !d2.held && d2.t > d1.t) ok(`결과 화면 위의 두루마리에서 '다시 걷기'가 먹음(${nx.ch}): ${d1.t} → ${d2.t}초`); else no('열렸지만 싸움이 흐르지 않음', JSON.stringify([d1, d2])) } else no("'다시 걷기'를 눌러도 아무 일도 없음", JSON.stringify(await st())) }
    await pic('s2');
  }
  if (PART === 'vil') { // 먹 그림 마을(3D 를 쓸 수 없는 기기에서만 나온다. 여기서는 flat=1 로 시킨다)이 화면 아래까지 차는가
    await save(.3); await ev(() => { window.__game.app.params.set('flat', '1'); window.__game.goto('village') }); await sleep(1200); await pic('village');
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
