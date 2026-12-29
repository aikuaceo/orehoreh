// 첫 전투 안내: 다섯 번 짧게(움직이기, 달려들면 방어, 지치면 공격, 기술, 자동). 백두산함에서는 갑판장 너울 상사가 네 가지(움직이기, 일제 사격과 장전, 함포, 자동)를, 중대에서는 마루 상사가 알려 준다.
// 말은 그 일이 정말 벌어지는 순간에 꺼낸다(when). 우리 자리로 포탄이 오면 하던 말을 멈추고 그것부터 알린다(aside).
// more: 'gun' 배에 처음 오른 때(일제 사격, 함포), 'squads' 중대의 둘째 전투(소대, 엄폐), 'all' 배에서 배우고 처음 중대로 온 때(달려들면 방어, 지치면 공격, 소대, 엄폐).
import {h, btn, tap, audio, typer, josa} from './kit.js';
export function createGuide({app, b, hud, ship, more, done}) {
  const S = b.state, el = h('div.guide'), hole = h('i.hole'), ring = h('i.ring'), gx = h('i.gx'), box = h('div.box.pn-paper'), pic = h('i.gp.px'), tx = h('div.gt'), nx = h('div.gn.g9'); el.append(hole, ring, box); hud.el.classList.add('guiding'); box.append(pic, h('div.grow', h('div.row', {style: {justifyContent: 'space-between'}}, h('b.h2', ship ? '너울 상사' : '마루 상사'), nx), tx), btn('그만 보기', 'steel sm gq', () => end(true)), gx); hud.guideBox = box; if (!app.art.bust(pic, ship ? 'neoul' : 'maru', 'smile')) app.art.unitStill(pic, ship ? 'rok_sailor' : 'rok_rifle', 'idle', 1);
  const f0 = {m: S.mode, am: S.autoMove}, got = {rush: 0, spent: 0}, at = {}, off = b.on('cue', e => { got[e.id] = (got[e.id] || 0) + 1; at[e.id] = clock; }), fresh = k => clock - (at[k] ?? -99) < 2.2; let clock = 0; let i = -1, ty = null, over = false, t = 0; const P = hud.parts; let pos0 = null; const mean = () => { let x = 0, y = 0, n = 0; for (const s of S.soldiers || []) { const q = b.screenOf(s.uid); if (q && s.alive) { const w = b.worldOf ? b.worldOf(q.x, q.y) : q; x += w.x; y += w.y; n++; } } return n ? [x / n, y / n] : [0, 0]; };
  const gunner = S.leaders.findIndex(l => l.skill?.target === 'area'), spot = S.leaders[gunner], aimer = spot ? `${josa(spot.name, '은', '는')} 떨어질 자리를 골라 주셔야 합니다.` : '';
  // 싸움의 박자: 적이 달려들면 받아 내고, 적의 숨이 차면 되받아친다(그 순간 단추도 두근거린다)
  const BEAT = [
    {t: '적이 소리 지르며 달려들면 방어 모드로 받으십쇼. 줄이 알아서 섭니다.', at: () => [P.kD], ok: () => S.mode === 'defend' && got.rush > 0 && (got.spent > 0 || t > 6), max: 16},
    // 이 말은 적의 숨이 차는 바로 그 순간에 꺼낸다(붉은 단추가 두근거리는 때. 30초 동안 안 오면 그냥 한다)
    {when: () => fresh('spent'), till: 30, t: '적이 숨을 헐떡이면 그때 공격 모드입니다. 오래 밀면 우리도 숨이 찹니다.', at: () => [P.kA], too: () => [P.rows[0]?.br.parentNode.parentNode], ok: () => S.mode === 'attack', max: 16},
  ];
  const FIRE = {when: () => fresh('rush'), till: 14, t: '적이 한꺼번에 쏘면 방어 모드로 몸을 낮추고, 사격이 뜸해지면 공격 모드로 쏘십쇼.', at: () => [P.kD, P.kA], ok: () => S.mode !== f0.m && got.rush > 0, max: 17};
  const GUN = {when: () => !!S.enemy?.boss, till: 40, t: `${spot?.name}님 함포로 저 뱃머리 포를 잡아 주십쇼. 숫자가 다 돌면 누르고 떨어질 자리를 고르시면 됩니다.`, at: () => [P.ld.children[gunner]], ok: () => { const k = S.leaders[gunner].skill; return k.cd > k.cdMax * .8 || !S.enemy?.boss; }, max: 15};
  const STEP = more === 'gun' ? spot ? [FIRE, GUN] : [FIRE] : more ? [...more === 'all' ? BEAT : [],
    {t: '왼쪽 이름표를 누르면 그 소대만 움직입니다. 셋을 따로 놓으면 길목도 셋을 막지요.', at: () => [P.sqs], ok: () => S.selected === 'some', max: 11},
    {t: '모래주머니 뒤에 세우면 덜 다칩니다. 몸부터 숨기고 쏘게 하십쇼.', at: null, ok: () => false, max: 7},
  ] : [
    {t: `초록 막대가 우리, 붉은 막대가 적입니다. ${ship ? '갑판을 콕 누르면 승조원들이' : '땅을 콕 누르면 중대가'} 그리로 갑니다. 한번 옮겨 보십쇼.`, marks: [['초록 막대', 'mg'], ['붉은 막대', 'mr']], lit: true, at: null, ok: () => { const m = mean(); pos0 ||= m; return Math.hypot(m[0] - pos0[0], m[1] - pos0[1]) > 26; }, max: 14},
    ...ship ? [FIRE] : BEAT,
    ship && spot ? GUN : {t: '여긴 지휘 기술입니다. 숫자가 다 돌면 눌러 쓰십쇼. ' + aimer, at: () => [P.ld], ok: () => S.leaders.some(l => l.skill.cd > 0 && l.skill.cd > l.skill.cdMax * .8), max: 13},
    {t: '손이 모자라면 자동 이동과 자동 기술을 켜십쇼. 나머지는 저희가 하겠습니다.', at: () => [P.kAm, P.kAs], ok: () => hud.autoOn() || S.autoMove !== f0.am, max: 9},
  ];
  function rect(list) { let a = 1e9, c = 1e9, d = -1e9, e = -1e9; for (const n of list) { if (!n) continue; const r = n.getBoundingClientRect(), p = app.stage.toLocal(r.left, r.top), q = app.stage.toLocal(r.right, r.bottom); a = Math.min(a, p.x, q.x); d = Math.max(d, p.x, q.x); c = Math.min(c, p.y, q.y); e = Math.max(e, p.y, q.y); } return a < 1e8 ? [a, c, d - a, e - c] : null; }
  let wait = -1, cur = null, held = null; const hush = v => { wait = v ? 0 : -1; el.classList.toggle('wait', v); hud.el.classList.toggle('guiding', !v); hud.guideBox = v ? null : box; }; hush(true);   // 첫 말이 나올 때까지는 접어 둔다(빈 상자가 첫 장면을 가리지 않게)
  // 첫 말을 하는 동안은 온 중대를 골라 둔다: 다치지 않은 병사는 막대가 없으므로, 고리와 초록 막대가 떠야 누가 우리인지 보인다. 그사이 손수 고르면 그대로 둔다
  let lit = 0; const light = v => { const w = b.world; if (v) { if (w.sel?.size === 0) { w.select(w.groups.filter(g => g.side === 0 && !g.ally && g.kind !== 'convoy').flatMap(g => g.units.map(u => u.uid))); lit = w.sel.size; } } else if (lit) { if (w.sel.size === lit) w.select('all'); lit = 0; } };
  function go() { if (cur?.side) { cur = null; return held === 'wait' ? hush(true) : show(); } i++; t = 0; if (i >= STEP.length) return end(); if (STEP[i].when && !STEP[i].when()) { light(false); return hush(true); } show(); }
  function show(s = STEP[i]) { cur = s; t = 0; box.classList.remove('low'); light(s.lit); ty = typer(tx, s.t, {cps: s.side ? 90 : 38, marks: s.marks}); nx.textContent = s.side ? '' : `${i + 1} / ${STEP.length}`; place(); audio.sfx('radio_on', {vol: .4}); }
  // 포탄이 올 때: 지금 하던 말은 잠시 접고, 비켜선 다음에 다시 꺼낸다
  function aside(e) { if (over || i < 0 || cur?.side) return false; held = wait >= 0 ? 'wait' : 'show'; if (wait >= 0) hush(false); const inside = () => { const w = b.world; let n = 0; for (let k = 0; k < w.liveN[0]; k++) { const u = w.live[0][k]; if (!u.ally && Math.hypot(u.x - e.x, u.y - e.y) < e.r) n++; } return n; }; show({side: true, t: '붉은 동그라미는 포탄이 떨어질 자리입니다. 그 소대를 비켜 세우십쇼.', at: null, ok: () => t > 2.4 && inside() < 3, max: Math.max(5, e.sec + 1)}); return true; }
  function place() { const s = cur; if (over || !s || wait >= 0) return; const r = s.at ? rect(s.at()) : null, r2 = s.too ? rect(s.too()) : null, m = 5 * app.stage.u, put = (n, q) => { n.style.display = q ? '' : 'none'; if (q) Object.assign(n.style, {left: q[0] - m + 'px', top: q[1] - m + 'px', width: q[2] + 2 * m + 'px', height: q[3] + 2 * m + 'px'}); }; put(hole, r); put(ring, r2); el.classList.toggle('mid', !r); }
  function end(stop) { if (over) return; over = true; light(false); off?.(); hud.guideBox = null; hud.el.classList.remove('guiding'); el.classList.add('fin'); setTimeout(() => { el.remove(); done(stop); }, 260); }
  // 말을 누르면 마저 보이고, 한 번 더 누르면 다음으로 넘어간다
  tap(box, () => { if (over || i < 0) return; if (ty && !ty.done) return ty.skip(); audio.sfx('page', {vol: .5}); go(); }, {sfx: null});
  // 작전 이름 띠가 지나간 다음에 말을 꺼낸다
  const begin = () => { if (clock < 1.1 || (hud.bannerOn?.() || b.cam?.intro) && clock < 6.5) return; hush(false); go(); };   // 벽시계가 아니라 싸움의 시계로 잰다(느린 기기, 멈춤)
  return {el, resize: place, aside, hide(v) { el.style.visibility = v ? 'hidden' : ''; }, frame(dt) { if (over) return; clock += dt; if (i < 0) return begin(); if (hud.aiming) return; if (wait >= 0) { wait += dt; if (STEP[i].when() || wait > STEP[i].till) { hush(false); show(); } return; } t += dt; ty?.step(dt); gx.classList.toggle('on', !!ty?.done); box.classList.toggle('low', !!ty?.done && !cur.side && t > Math.max(3, cur.t.length / 16));   /* 다 읽을 만하면 시계 밑의 띠로 접는다 */ const did = cur.ok(); if (did && t > Math.min(3.4, Math.max(1.8, cur.t.length / 16)) || t > cur.max) {   /* 이미 한 일이라도 읽을 틈은 준다 */ if (t <= cur.max) audio.sfx('ui_confirm', {vol: .6}); go(); } }, end};
}
