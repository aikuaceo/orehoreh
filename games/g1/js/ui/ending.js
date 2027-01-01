// 마지막 화면: 정전의 밤이 지난 뒤. 강 건너에 불빛이 하나씩 켜지는 동안 지나온 마흔다섯 곳과 중대원의 이름이 조용히 올라간다.
import {h, U, btn, audio, clamp, drag} from './kit.js';
import {hill} from './hill.js';
import {dotDate} from './camp.js';
import {bed} from './air.js';
import {ALL_SOLDIERS, leaderOf} from '../data/roster.js';
export async function open(app) {
  const {save, camp, stage} = app, el = h('div.scr.end'), cv = h('canvas.field'), S = await hill(app, cv, {night: true}), roll = h('div.ein'), box = h('div.eroll', roll);
  const names = [...new Set(['hangyeol', ...save.d.aides, ...Object.keys(save.d.lead)])].map(id => leaderOf(id)).filter(Boolean).map(l => `${l.name} ${l.rank}`), men = save.owned.map(u => ALL_SOLDIERS[u]?.name).filter(Boolean), rows = camp.battles.map(b => h('div.eb', h('span.g9', dotDate(b.date.key || b.date.from)), h('b', b.short || b.name)));
  // 함께한 나라: 싸우러 온 열여섯 나라는 정전 전투의 기록(campaign.js)에서, 다친 이를 돌보러 온 나라는 그 기록의 medical 과 정전 뒤에 온 독일
  const last = camp.byId('armistice') || {}, N = camp.nations, flags = ids => h('div.enf', ids.map(k => h('span', N.flagURL(k) ? h('img.nflag', {src: N.flagURL(k), alt: ''}) : null, N.nameOf(k))));
  const fought = (last.nations || []).filter(k => k !== 'KR'), healed = last.medical?.length ? [...last.medical, 'DE'] : [];
  const nations = fought.length ? [h('div.et', '함께 싸운 ' + (fought.length === 16 ? '열여섯 ' : '') + '나라'), flags(fought), healed.length ? h('div.et', '다친 이들을 돌본 ' + (healed.length === 6 ? '여섯 ' : '') + '나라') : null, healed.length ? flags(healed) : null, healed.length ? h('p', '독일은 정전 뒤인 1954년에 왔습니다.') : null].filter(Boolean) : [];
  roll.append(h('div.et', '1953년 7월 27일 밤 열 시'), h('p', '총성이 멎었습니다.'), h('p', '세 해하고 한 달 동안, 중대가 지나온 곳입니다.'), h('div.ebs', rows), ...nations, h('div.et', '한결 중대'), h('div.enm.l', names.map(n => h('span', n))), h('div.enm', men.map(n => h('span', n))), h('p', '이 중대와 이름들은 지어낸 것입니다.'), h('p', '전투의 날짜와 곳, 결과는 기록을 따랐습니다. 그 자리에 실제로 계셨던 분들의 이름은 기록관에 있습니다.'), h('div.et.last', '기억하겠습니다'));
  el.append(cv, box, h('div.emenu', btn('기록관', 'khaki', () => app.go('archive', {back: 'ending'}), {icon: 'record'}), btn('전황 지도', 'steel', () => app.go('map'), {icon: 'map'})));
  let y = 0, max = 1, hold = false, y0 = 0; const measure = () => { max = Math.max(1, roll.scrollHeight - box.clientHeight * .52); }, put = () => { roll.style.transform = `translateY(${-y}px)`; S.lamps = lit(); };
  // 지나간 줄 수만큼 불빛이 켜진다
  const lit = () => { const top = box.clientHeight * .78 + y; let n = 0; for (const r of rows) if (r.offsetTop < top) n++; return n; };
  drag(box, {start() { hold = true; y0 = y; }, move(p, d) { y = clamp(y0 - d.ty, 0, max); put(); }, end() { hold = false; }}, {slop: 4});
  return {el, frame(dt) { S.frame(dt); if (!hold && y < max) { y = Math.min(max, y + dt * 21 * stage.u); put(); } }, resize() { S.resize(); measure(); }, shown() { audio.music('armistice'); bed('night', .3); measure(); setTimeout(measure, 600); put(); S.draw(); }, key(e) { if (e.key === 'Escape') app.go('map'); }};
}
