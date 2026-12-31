// 첫 화면: 해 질 녘 강 언덕을 지키는 한결 중대와, 그 뒤로 지나가는 피란민
import {h, U, btn, icon, audio, modal} from './kit.js';
import {hill} from './hill.js';
import {bed} from './air.js';
export async function open(app) {
  const {save, camp, stage} = app, cur = save.current(camp.battles), going = save.clearedCount > 0, el = h('div.scr.ttl'), cv = h('canvas.field'), S = await hill(app, cv, {left: true});
  const go = b => app.go('battle', {id: b.id}); const af = save.d.after, done = af?.r && camp.byId(af.id), left = !done && save.d.mid && camp.byId(save.d.mid.id), drop = () => { save.d.mid = null; save.save(); };
  // 싸우던 중에 창을 닫았으면 그 전투를 다시 할지 묻는다
  const askLeft = () => modal(close => [h('div.h1', {style: {fontSize: U(20)}}, `${left.order}. ${left.short || left.name}`), h('p', {style: {margin: '.5em 0 1em', lineHeight: 1.6}}, '싸우던 중에 자리를 떠났습니다. 병사들은 처음 자리에서 다시 기다리고 있습니다.'), h('div.row', {style: {justifyContent: 'flex-end', gap: U(8)}}, btn('전황 지도로', 'steel', () => { close(); drop(); app.go('map'); }, {icon: 'map'}), btn('다시 싸우기', 'red', () => { close(); drop(); app.go('battle', {id: left.id, skipPre: !!save.d.seen['s_' + left.id]}); }, {icon: 'flag'}))], {cls: 'pn-paper phint'});
  // 싸움은 끝났는데 결과를 다 보지 못하고 닫았으면 그 결과부터 이어서 본다
  const main = done ? btn(null, 'red big', () => app.go('result', {...af}), {sfx: 'ui_confirm', aria: '이어하기'}) : left ? btn(null, 'red big', askLeft, {sfx: 'ui_confirm', aria: '이어하기'}) : going ? btn(null, 'red big', () => app.go('map'), {sfx: 'ui_confirm', aria: '이어하기'}) : btn(null, 'red big', () => { save.d.seen.map = 0; go(camp.byId('chuncheon')); }, {sfx: 'ui_confirm', aria: '시작'}); main.classList.add('tmain'); main.append(h('span.col', h('span.h1', going || left || done ? '이어하기' : '시작'), h('span.g9', done ? `${done.order}. ${done.short || done.name}: 결과 보기` : left ? `${left.order}. ${left.short || left.name}` : going ? (camp.battles.every(b => save.cleared(b.id)) ? '모든 작전을 마쳤습니다' : `${cur.order}. ${cur.short}`) : '1950년 6월 25일')));
  el.append(cv, h('div.tlogo', h('i.px'), h('div.tsub', h('span', '지켜낸 사람들'))), h('div.tmenu', main, going || done ? null : btn('전황 지도', 'khaki', () => app.go('map'), {icon: 'map'}), h('div.row', {style: {gap: U(6)}}, btn('기록관', 'olive', () => app.go('archive', {back: 'title'}), {icon: 'record'}), btn('설정', 'steel', () => app.over('settings'), {icon: 'gear'}))), h('div.tnote.g9', '이 게임의 부대와 등장인물은 지어낸 것입니다. 전투의 날짜와 곳, 결과는 기록을 따랐습니다.'));
  el.addEventListener('pointermove', e => S.move(stage.toLocal(e.clientX, e.clientY).x));
  return {el, frame: S.frame, resize: S.resize, shown() { audio.music('title'); bed('wind', .3); S.draw(); }, key(e) { if (e.key === 'Enter') main.click(); }};
}
