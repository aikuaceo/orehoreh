// 작전 카드: 누런 서류철에 끼운 종이. 날짜, 곳, 상황, 목표, 적과 상성, 권장 전력, 함께 싸우는 부대, 별
import {h, U, btn, tap, icon, num, audio, scroller, mmss, toast} from './kit.js';
import {modeInfo} from './camp.js';
import {enemyInfo, TYPES} from '../data/roster.js';
import {recommended} from '../data/growth.js';
import {stars} from './parts.js';
export const goalsOf = st => st?.objectives?.map(o => o.text).filter(Boolean) || [];
export function enemiesOf(b, st) { const c = {}; for (const w of st?.waves || []) for (const [k, n] of Object.entries(w.units || {})) c[k] = (c[k] || 0) + n; if (st?.boss) c[st.boss.unit] = (c[st.boss.unit] || 0) + (st.boss.n || 1); let L = Object.entries(c); if (!L.length) { const e = b.uniform?.enemy === 'nk' ? 'nk' : 'pva'; L = [[e + '_rifle', 0], [e + '_smg', 0], [e + '_mg', 0], [e + '_mortar', 0], ...(e === 'pva' ? [['pva_grenadier', 0], ['pva_bugler', 0]] : (b.vehicles?.enemy || []).filter(v => v === 't34' || v === 'su76').map(v => [v, 0]))]; } const seen = new Map(); for (const [k, n] of L) { const i = enemyInfo(k), q = seen.get(i.name); if (q) q.n += n; else seen.set(i.name, {id: k, n, i}); } return [...seen.values()].sort((a, b) => b.n - a.n); }
export function openCard(app, b, {onClose} = {}) {
  const {camp, save} = app, st = camp.stage(b.id), B = camp.battles, open = save.open(B, b.id), ok = save.cleared(b.id), rec = recommended(b.order), mine = save.totalPower, [mi, mt] = modeInfo(st?.mode, b);
  const goals = goalsOf(st), foes = enemiesOf(b, st), al = (b.nations || []).filter(n => n !== 'KR'), N = camp.nations, guest = save.guest(b.id);
  const flag = id => { const u = N.flagURL(id); return u ? h('img.nflag', {src: u, alt: ''}) : icon('flag', 13); };
  const inn = h('div.cbody',
    h('div.cs', h('div.ch', '상황'), h('p', b.summary)),
    h('div.cs', h('div.ch', '목표'), h('div.goal', icon(mi, 44), h('div.grow', h('b.h2', mt), st?.time ? h('span.g9.ctm', icon('clock', 13), mmss(st.time)) : null, (goals.length ? goals : [b.place + '에서 적을 막는다']).map(t => h('div.gl', h('i.bx'), t))))),
    h('div.cs', h('div.ch', '적'), h('div.g9.cfo', (b.enemy || []).slice(0, 3).join(', ')), h('div.foes', foes.slice(0, 7).map(f => tap(h('button.foe', {type: 'button'}, icon(f.i.icon, 22), h('span.fn', f.i.name, f.n > 1 ? h('span.g9', ' ' + f.n) : null), h('span.fc', f.i.counter.slice(0, 2).map(c => icon('t_' + c, 17)))), () => toast(`${f.i.name}: ${f.i.tip}`))))),
    al.length ? h('div.cs', h('div.ch', '함께 싸운 나라'), h('div.nats', al.map(n => h('span.nat', flag(n), N.nameOf(n))))) : null,
    h('div.cs', h('div.ch', '실제 부대'), h('p.sm', (b.ours || []).map(o => typeof o === 'string' ? o : o.name).join(' · '))),
    ok ? h('div.cs', h('div.ch', '기록에 남은 결과'), h('p.sm', b.resultText)) : null);
  const scrollBox = h('div.cscroll', inn); const pw = Math.min(1, mine / rec), cls = mine >= rec ? 'ok' : mine >= rec * .85 ? 'mid' : 'low';
  const el = h('div.ocard', h('div.cfold'), h('div.cpaper.pn-paper', h('i.clip', {style: {right: U(26), top: U(-15)}}),
    h('div.chead', h('div.stamp.cno', '작전 ' + b.order), h('div.grow', h('div.g9.cdt', b.date.label), h('div.h1.cn', b.name), h('div.g9.cp', b.place)), tap(h('button.cx', {type: 'button', aria: '닫기'}, icon('cross', 18)), () => onClose(), {sfx: 'ui_back'})),
    scrollBox, open && !ok && save.helpOf(b.id) ? h('div.chelp.g9', icon('radio', 16), `사단 지원 ${save.helpOf(b.id)}단계: 적의 압박이 줄었습니다.`) : null, guest ? h('div.cguest', icon('squad', 20), h('span', h('b', guest.name), h('span', guest.note)), ok ? h('span.cst', stars(save.stars(b.id), 16)) : null) : h('div.cpow.' + cls, h('span', '권장 전투력 ', h('b.g14', num(rec))), h('div.bar.' + (cls === 'ok' ? 'grn' : cls === 'mid' ? 'yel' : 'red'), h('i', {style: {transform: `scaleX(${pw})`}})), h('span', '우리 중대 ', h('b.g14', num(mine))), ok ? h('span.cst', stars(save.stars(b.id), 16)) : null),
    h('div.cbtn', open ? [guest ? null : btn('부대 편성', 'khaki', () => app.go('deploy', {id: b.id, back: 'map'}), {icon: 'squad'}), btn(ok ? '다시 싸우기' : '작전 시작', 'red', () => app.go('battle', {id: b.id}), {icon: 'flag', sfx: 'ui_confirm'})] : h('div.clock.row', icon('lock', 20), h('span', '앞의 작전을 마치면 열립니다.')))));
  scroller(scrollBox, inn); audio.sfx('page'); el.animate?.([{transform: 'translateX(105%) rotate(2deg)'}, {transform: 'none'}], {duration: 300, easing: 'cubic-bezier(.2,.9,.3,1)'});
  return {el, close() { audio.sfx('ui_back', {vol: .5}); const a = el.animate?.([{transform: 'none'}, {transform: 'translateX(105%)'}], {duration: 180, easing: 'ease-in', fill: 'forwards'}); a ? a.finished.then(() => el.remove(), () => el.remove()) : el.remove(); }};
}
