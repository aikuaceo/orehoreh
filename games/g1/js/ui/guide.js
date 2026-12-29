// 첫 전투 안내: 다섯 번 짧게(움직이기, 자세, 숨 고르기, 기술, 자동). 백두산함에서는 갑판장 너울 상사가, 중대에서는 마루 상사가 알려 준다.
// 배에서 이미 들었으면 중대의 첫 전투에서 마루 상사가 두 가지(소대, 엄폐)만 더 알려 준다.
import {h, btn, audio, typer, josa} from './kit.js';
export function createGuide({app, b, hud, ship, more, done}) {
  const S = b.state, el = h('div.guide'), hole = h('i.hole'), box = h('div.box.pn-paper'), pic = h('i.gp.px'), tx = h('div.gt'), nx = h('div.gn.g9'); el.append(hole, box); hud.el.classList.add('guiding'); box.append(pic, h('div.grow', h('div.row', {style: {justifyContent: 'space-between'}}, h('b.h2', ship ? '너울 상사' : '마루 상사'), nx), tx), btn('그만 보기', 'steel sm gq', () => end())); if (!app.art.bust(pic, ship ? 'neoul' : 'maru', 'smile')) app.art.unitStill(pic, ship ? 'rok_sailor' : 'rok_rifle', 'idle', 1);
  const f0 = {m: S.mode, am: S.autoMove}; let i = -1, ty = null, over = false, t = 0; const P = hud.parts; let pos0 = null; const mean = () => { let x = 0, y = 0, n = 0; for (const s of S.soldiers || []) { const q = b.screenOf(s.uid); if (q && s.alive) { const w = b.worldOf ? b.worldOf(q.x, q.y) : q; x += w.x; y += w.y; n++; } } return n ? [x / n, y / n] : [0, 0]; };
  const spot = S.leaders.find(l => l.skill?.target === 'area'), aimer = spot ? `${josa(spot.name, '은', '는')} 떨어질 자리를 골라 주셔야 합니다.` : '';
  const STEP = more ? [
    {t: '왼쪽 이름표를 누르면 그 소대만 움직입니다. 셋을 따로 놓으면 길목도 셋을 막지요.', at: () => [P.sqs], ok: () => S.squads.some(q => !q.selected), max: 11},
    {t: '모래주머니 뒤에 세우면 덜 다칩니다. 몸부터 숨기고 쏘게 하십쇼.', at: null, ok: () => false, max: 7},
  ] : [
    {t: ship ? '갑판을 콕 누르면 승조원들이 그리로 갑니다. 한번 옮겨 보십쇼.' : '밥은 먹고 합시다. 자, 땅을 콕 누르면 중대가 그리로 갑니다. 한번 옮겨 보십쇼.', at: null, ok: () => { const m = mean(); pos0 ||= m; return Math.hypot(m[0] - pos0[0], m[1] - pos0[1]) > 26; }, max: 14},
    {t: '적이 몰려오면 방어 모드로 버티고, 흩어지면 공격 모드로 밀어붙입니다.', at: () => [P.kD, P.kA], ok: () => S.mode !== f0.m, max: 12},
    // 공격 모드를 눌러 봤으면 치고 빠지는 박자까지 배운다. 누르지 않고 지나가면 상사가 대신 줄로 물린다
    {t: '오래 밀면 숨이 찹니다. 한바탕 쳤으면 방어 모드를 눌러 다시 제자리를 지킵시다.', at: () => [P.kD], skip: () => ship || S.mode !== 'attack', ok: () => S.mode === 'defend', then: () => b.fallBack(), max: 8},
    {t: '여긴 지휘 기술입니다. 숫자가 다 돌면 눌러 쓰십쇼. ' + aimer, at: () => [P.ld], ok: () => S.leaders.some(l => l.skill.cd > 0 && l.skill.cd > l.skill.cdMax * .8), max: 13},
    {t: '손이 모자라면 자동 이동과 자동 기술을 켜십쇼. 나머지는 저희가 하겠습니다.', at: () => [P.kAuto || P.kD?.parentNode], ok: () => hud.autoOn() || S.autoMove !== f0.am, max: 9},
  ];
  function rect(list) { let a = 1e9, c = 1e9, d = -1e9, e = -1e9; for (const n of list) { if (!n) continue; const r = n.getBoundingClientRect(), p = app.stage.toLocal(r.left, r.top), q = app.stage.toLocal(r.right, r.bottom); a = Math.min(a, p.x, q.x); d = Math.max(d, p.x, q.x); c = Math.min(c, p.y, q.y); e = Math.max(e, p.y, q.y); } return a < 1e8 ? [a, c, d - a, e - c] : null; }
  function go() { i++; while (STEP[i]?.skip?.()) i++; t = 0; if (i >= STEP.length) return end(); const s = STEP[i]; ty = typer(tx, s.t, {cps: 38}); nx.textContent = `${i + 1 - (ship && i > 1 ? 1 : 0)} / ${STEP.length - (ship ? 1 : 0)}`; const r = s.at ? rect(s.at()) : null; hole.style.display = r ? '' : 'none'; if (r) { const m = 5 * app.stage.u; Object.assign(hole.style, {left: r[0] - m + 'px', top: r[1] - m + 'px', width: r[2] + 2 * m + 'px', height: r[3] + 2 * m + 'px'}); } audio.sfx('radio_on', {vol: .4}); el.classList.toggle('mid', !r); }
  function end() { if (over) return; over = true; hud.el.classList.remove('guiding'); el.classList.add('fin'); setTimeout(() => { el.remove(); done(); }, 260); }
  setTimeout(go, 900);
  return {el, frame(dt) { if (over || i < 0) return; t += dt; ty?.step(dt); if (t > 1.6 && STEP[i].ok() || t > STEP[i].max) { if (t <= STEP[i].max) audio.sfx('ui_confirm', {vol: .6}); STEP[i].then?.(); go(); } }, end};
}
