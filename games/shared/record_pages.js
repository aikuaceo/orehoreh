// 기록 책의 쪽들: 첫 쪽, 한 분 한 분, 함께 모시는 분들, 이름이 남지 않은 분들, 함께 싸운 나라, 부대, 마지막 쪽. (기록 담당)
import {ageLine, lifeLine, honorLine, awardLine, medalLine, personTitle, outsideTitle, whereLine, deedsAt, yearOf, citedAt, searching, TOGETHER, withTitle, nearTitle} from './heroes.js';
import {BATTLES, byId} from './campaign.js';
import {COAST_LOW, svgPath, project, frontAt} from './korea.js';
import {NATIONS, nationOf} from './nations.js';
import {audio} from './audio.js';
import {h, svg, tap, sheet, mind, remember, STORE} from './record_ui.js';

export const when = b => b.date.label.replace(/~/g, '–');
export const full = b => b.id === 'armistice' ? '정전' : b.name;
export const nameOf = id => nationOf(id)?.name || id;

// ───────────── 기억하기: 게임에는 아무것도 주지 않는다. 이 기기에만 남는다
// 이름 곁에 남는 표시. 수첩은 연필 밑줄, 등불은 작은 불빛, 두루마리는 붉은 도장
const MARK = {
  field: '<svg viewBox="0 0 200 14" preserveAspectRatio="none"><path d="M3 8.2C31 5.4 58 7.9 88 6.6s61-2.2 109 .4"/><path d="M9 11.4c44-2 92-1.2 150-2.6"/></svg>',
  dark: '', scroll: '기억',
};
const SOUND = {field: 'pencil', dark: 'ui_open', scroll: 'stamp'};
const mark = box => h('span', {class: 'rec-mark', 'aria-hidden': 'true', html: MARK[box.skin]});
const kept = id => mind().names[id] ? ' on' : '';
const sizeOf = name => name.length > 9 ? 'l' : name.length > 4 ? 'm' : 's';

function nameBox(box, id, name) {
  return h('div', {class: 'rec-namebox' + kept(id), 'data-keep': id}, h('h2', {class: 'rec-name', 'data-len': sizeOf(name)}, name), mark(box));
}
// 다른 나라 분의 이름은 그 나라 글자로도 적는다
const origOf = p => p.nameOrig ? h('p', {class: 'rec-orig native', lang: nationOf(p.nation)?.lang || 'en'}, p.nameOrig) : null;
// ids 가 여럿이면 한꺼번에 기억한다(문산호의 사람들)
function keepButton(box, ids, battleId, name, short) {
  const all = () => ids.every(id => mind().names[id]);
  const text = on => on ? (short ? '기억함' : '기억하고 있습니다') : (short ? '기억하기' : '이름 기억하기');
  const label = h('span', {class: 'tx'});
  const b = h('button', {type: 'button', class: 'rec-btn keep', onclick() {
    const on = !all();
    for (const id of ids) {
      remember(id, battleId, on);
      box.view.querySelectorAll(`[data-keep="${id}"]`).forEach(n => n.classList.toggle('on', on));
    }
    paint(); audio.sfx(on ? SOUND[box.skin] : 'ui_tap', {vol: .7});
    box.say(on ? `${name}, 이름을 기억합니다. 이 기기에만 남습니다.` : `${name}, 기억에서 지웠습니다.`);
  }}, h('span', {class: 'rec-keepdot', 'aria-hidden': 'true'}), label);
  const paint = () => {
    const on = all();
    b.setAttribute('aria-pressed', on); b.setAttribute('aria-label', `${name}, ${text(on)}`);
    b.classList.toggle('on', on); label.textContent = text(on);
  };
  paint();
  return b;
}

// ───────────── 작은 조각
// 한 사람의 시간: 1888년부터 오늘까지의 긴 줄 위에, 살다 간 만큼만 굵게 긋는다
const FROM = 1888, TO = 2027, spot = y => ((y - FROM) / (TO - FROM) * 100).toFixed(2) + '%';
function lifeOf(p, year) {
  const end = p.died || (p.fallen ? year : null);
  if (!p.born && !end) return null;
  const say = (p.born ? `${p.born}년에 태어나 ` : '') + (end ? `${end}년에 세상을 떠났습니다` : '');
  const bar = p.born ? h('i', {class: 'line', style: `left:${spot(p.born)};width:${((Math.max(1, (end || year) - p.born)) / (TO - FROM) * 100).toFixed(2)}%`}) : null;
  return h('div', {class: 'rec-life', role: 'img', 'aria-label': say},
    h('i', {class: 'base'}), bar, end ? h('i', {class: 'end', style: `left:${spot(end)}`}) : null,
    year && year !== end ? [h('i', {class: 'at', style: `left:${spot(year)}`}), h('span', {class: 'yw', style: `left:${spot(year)}`}, year)] : null,
    p.born ? h('span', {class: 'y0', style: `left:${spot(p.born)}`}, p.born) : null,
    end ? h('span', {class: 'y1', style: `left:${spot(Math.min(end, 2017))}`}, end) : null,
    h('span', {class: 'now'}, '오늘'));
}
function facts(rows) {
  const list = rows.filter(r => r && r[1]);
  return h('dl', {class: 'rec-facts' + (list.length ? '' : ' none')}, list.map(([k, v]) => h('div', {}, h('dt', {}, k), h('dd', {}, v))));
}
const orgOf = n => n.replace(/\s*[「(].*$/, '').replace('영어 위키', '영문 위키').replace(/^국가보훈부 .*/, '국가보훈부');
const brief = names => { const s = [...new Set(names.map(orgOf))]; return s.join(', ').length < 16 ? s.join(', ') : `${s[0]} 외 ${s.length - 1}곳`.replace(' 외 0곳', ''); };
const dateWords = d => (d || '2026-12-28').replace(/(\d+)-0?(\d+)-0?(\d+)/, '$1년 $2월 $3일');
function sources(box, from, checked) {
  const list = from.filter((s, i) => from.findIndex(x => x.url === s.url) === i), names = [...new Set(list.map(s => s.name))];
  const open = () => sheet(box, '이 글의 출처', [
    h('ul', {class: 'rec-links'}, list.map(s => h('li', {}, h('b', {}, s.name), s.url ? h('a', {href: s.url, target: '_blank', rel: 'noopener noreferrer'}, s.url) : null))),
    // 고쳐 달라거나 내려 달라는 말을 받는 곳: 쪽마다 늘 보이던 글은 없애고, 출처를 연 이 쪽지 안에만 둔다. 눕힌 화면에서는 출처 옆(오른쪽 단)에 놓인다
    h('div', {class: 'rec-srcnote'},
      h('p', {}, `${dateWords(checked)}에 확인했습니다. 계급과 소속은 기록에 적힌 대로입니다. 옛 기록을 옮긴 것이라 사실과 다를 수 있습니다.`),
      h('p', {}, '기록이 사실과 다르거나 유족께서 이름을 내리기를 바라시면, 확인해서 고친 새 판을 냅니다.'),
      h('p', {class: 'sm'}, '까닭은 적지 않으셔도 됩니다. ' + ({play: '구글 플레이의 이 앱 소개에 적힌 개발자 연락처로 알려 주실 수 있습니다.', apple: '앱스토어의 이 앱 소개에 있는 ‘앱 지원’에서 알려 주실 수 있습니다.'}[STORE] || '시연판이라 알려 주실 곳이 아직 없고, 정식판에서 여기에 적습니다.')))], 'src');
  return h('div', {class: 'rec-src'},
    tap('text', '', open, {'aria-label': '출처와 바로잡기 안내 보기, ' + names.join(', '), kids: [h('span', {class: 'k'}, '출처'), h('span', {class: 'v'}, brief(names)), h('span', {class: 'go', 'aria-hidden': 'true'})]}));
}

// 한국 지도: 이 전투의 자리와 그날의 전선. all 이면 마흔다섯 전투를 모두 찍는다
const LAND = COAST_LOW.filter(c => c.kind !== 'neighbor'), VIEW = {w: 250, h: 330, pad: 8};
export function battleMap(b, all = false) {
  let body = `<path class="land" d="${svgPath(LAND, VIEW)}"/>`;
  if (b?.lonlat) body += `<path class="front" d="${svgPath(frontAt(b.date.key).line, {...VIEW, smooth: true})}"/>`;
  if (all) for (const q of BATTLES) { const [x, y] = project(...q.lonlat, VIEW); body += `<circle class="d" data-id="${q.id}" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="2.6"/>`; }
  if (b?.lonlat) { const [x, y] = project(...b.lonlat, VIEW).map(v => v.toFixed(1)); body += `<circle class="ring" cx="${x}" cy="${y}" r="9"/><circle class="here" cx="${x}" cy="${y}" r="3.6"/>`; }
  return svg('0 0 250 330', body, 'rec-map');
}
export const flagBox = id => h('span', {class: 'rec-flagbox', html: nationOf(id)?.flag || ''});

// ───────────── 쪽 하나하나
const page = (kind, ...kids) => h('article', {class: 'rec-pg rec-roll pg-' + kind}, h('div', {class: 'rec-in'}, kids));

function coverPage(rec, {solo, crews, folded, go}) {
  const b = rec.battle, names = rec.mode === 'names';
  const who = p => tap('who', p.name, () => go(p.deeds === undefined ? 'g:' + p.id : p.id));
  const crew = c => tap('crew', '', () => go(c), {'aria-label': TOGETHER[c].title, kids: [h('b', {}, TOGETHER[c].title), h('span', {}, rec.people.filter(p => p.together === c).map(p => p.name).join(' · '))]});
  const out = b.id === 'outside', shown = solo.filter(p => !folded.includes(p)), sure = shown.filter(p => rec.sure.includes(p)), along = shown.filter(p => rec.along.includes(p));
  const more = folded.length ? tap('who more', moreOf(folded.length), () => go('more')) : null;
  const row = (label, list) => list.length ? [label ? h('p', {class: 'rec-label'}, label) : null, h('div', {class: 'rec-roster'}, list)] : null, first = sure.length || crews.length;
  // 끝줄: 함께 나오는 무리와 나라. 위에 이미 적힌 부대는 되풀이하지 않는다
  const told = new Set(names ? rec.units.slice(0, 5) : []), groups = rec.groups.filter(g => !told.has(g.name)), flagged = new Set(rec.groups.map(g => g.nation));
  const listed = n => told.has(n.unit) || groups.some(g => g.name.includes(nameOf(n.nation))) || [...told].some(u => u.includes(nameOf(n.nation)) || n.nation === 'US' && /^미 /.test(u));
  const also = [...groups.map(g => g.name), ...(b.id === 'armistice' ? ['함께 싸운 열여섯 나라'] : rec.nations.filter(n => !flagged.has(n.nation) && !listed(n)).map(n => nameOf(n.nation)))];
  return page('cover' + (names ? ' names' : '') + (out ? ' outside' : ''),
    h('div', {class: 'c-text'},
      h('p', {class: 'rec-when'}, when(b)), h('h1', {class: 'rec-battle'}, full(b)), h('p', {class: 'rec-place'}, b.place), h('div', {class: 'rec-rule'}),
      h('h2', {class: 'rec-title'}, rec.title), rec.note ? h('p', {class: 'rec-note'}, rec.note) : null,
      out ? null : row('', [...sure.map(who), ...crews.map(crew), ...(first ? [] : along.map(who)), first && along.length ? null : more].filter(Boolean)),
      first && along.length ? row(withTitle(b.id), [...along.map(who), more].filter(Boolean)) : null,
      names ? h('ul', {class: 'rec-units'}, rec.units.slice(0, 5).map(u => h('li', {}, u))) : null,
      rec.near.length ? h('div', {class: names ? '' : 'spare'}, row('같은 무렵, 가까운 곳의 영웅', rec.near.map(n => who(n.person)))) : null,
      also.length ? h('p', {class: 'rec-also'}, also.map((t, i) => [h('span', {}, (!i && (rec.people.length || names) ? '그리고 ' : '') + t), ' '])) : null),
    out ? h('div', {class: 'c-all rec-roll'}, row('', along.map(who))) : h('div', {class: 'c-map'}, battleMap(b)));
}

// where: 'here' 이 전투에 참전한 분, 'near' 가까운 곳에서 싸운 분, 'out' 마흔다섯 전투 밖에서 싸운 분
function personPage(box, p, b, where = 'here') {
  const here = where === 'here', others = here && p.battles.length > 1 ? p.battles.map(byId).filter(Boolean).map(full).join(', ') : '';
  const lead = here ? personTitle(p, b.id) : where === 'near' ? nearTitle(p) : outsideTitle(p);
  const year = here ? yearOf(b.id) : +(p.key || '').slice(0, 4) || null, age = here ? ageLine(p, b.id) : p.born ? `${p.born}년생` : '';
  return page('person ' + where,
    h('div', {class: 'p-who'},
      h('p', {class: 'rec-lead'}, lead), here ? null : h('p', {class: 'rec-where'}, whereLine(p)),
      h('p', {class: 'rec-rank'}, p.nation === 'KR' ? null : flagBox(p.nation), p.rank ? h('b', {}, p.rank + (p.rankNote ? ` (${p.rankNote})` : '')) : null, h('span', {}, p.unit)),
      nameBox(box, p.id, p.name), origOf(p), lifeOf(p, year),
      h('p', {class: 'rec-born'}, h('span', {}, age || '태어난 해를 찾고 있습니다'), h('span', {}, lifeLine(p)), p.hometown ? h('span', {}, `${p.birthLabel} ${p.hometown}`) : null)),
    h('div', {class: 'p-did'},
      h('p', {class: 'rec-deed'}, here ? deedsAt(p, b.id) : p.deeds),
      facts([['훈장', !p.medal ? '' : here ? awardLine(p, b.id) : medalLine(p)], ['전투', others], ['기림', honorLine(p)]]),
      sources(box, p.source, p.checked)),
    h('div', {class: 'p-keep'}, keepButton(box, [p.id], b.id, p.name)));
}

function crewPage(box, id, people, b) {
  const T = TOGETHER[id];
  return page('person crew',
    h('div', {class: 'p-who'}, h('p', {class: 'rec-lead'}, '실제 이 전투에서 훈장이 추서된 영웅들입니다'), h('p', {class: 'rec-rank'}, h('span', {}, T.unit)), h('h2', {class: 'rec-name', 'data-len': 'm'}, T.title),
      h('dl', {class: 'rec-crewnames'}, [...new Set(people.map(p => p.rank))].map(r => [h('dt', {}, r), h('dd', {}, people.filter(p => p.rank === r).map(p => h('span', {class: 'rec-namebox' + kept(p.id), 'data-keep': p.id}, h('b', {}, p.name), mark(box))))]))),
    h('div', {class: 'p-did'}, h('p', {class: 'rec-deed'}, T.deeds), facts([['훈장', T.award], ['기림', honorLine(T)]]), sources(box, people[0].source, people[0].checked)),
    h('div', {class: 'p-keep'}, keepButton(box, people.map(p => p.id), b.id, T.title)));
}

// 이름이 남지 않은 분들, 또는 부대 전체가 함께 기려지는 경우. 한 분의 쪽과 크기가 같다
function groupPage(box, g, b, where = 'here') {
  const foreign = g.nation && g.nation !== 'KR', id = 'g:' + g.id;
  return page('person group',
    h('div', {class: 'p-who'},
      h('p', {class: 'rec-lead'}, g.lead || (g.key ? '부대 모두가 함께 기려지는 이름입니다' : '이름이 남지 않은 분들입니다')),
      where === 'here' ? null : h('p', {class: 'rec-where'}, whereLine(g)),
      foreign ? h('p', {class: 'rec-rank'}, flagBox(g.nation), h('span', {}, nameOf(g.nation))) : null,
      nameBox(box, id, g.name), h('div', {class: 'rec-blank', 'aria-hidden': 'true'}, Array.from({length: 6}, () => h('i'))),
      h('p', {class: 'rec-born'}, h('span', {}, g.sub))),
    h('div', {class: 'p-did'}, h('p', {class: 'rec-deed'}, g.text), facts([['훈장', g.medal]]), sources(box, g.source, g.checked)),
    h('div', {class: 'p-keep'}, keepButton(box, [id], b.id, g.name)));
}

// 그 나라가 이 전쟁에서 걸은 길. 바로 위에서 읽은 글을 되풀이하는 문장은 빼고, 남는 것이 없으면 보낸 부대를 적는다
const stems = t => t.split(/[\s,.·]+/).filter(w => w.length > 1).map(w => w.slice(0, 2));
function journey(N, n, b) {
  if (N.battles.length > 8 && N.battles[0] !== b.id) return null;                       // 서른 번 넘게 나오는 미국은 첫 전투에서만 소개한다
  const said = stems(n.did), rest = (N.service.match(/[^.]+\./g) || []).filter(t => { const w = stems(t); return w.filter(x => said.includes(x)).length < w.length * .36; });
  return rest.length ? ['발자취', rest.map(t => t.trim()).join(' ')] : N.units.length > 1 ? ['부대', N.units.join(', ')] : null;
}
const speak = ({native, say, ko}, lang) => [h('b', {class: 'native', lang}, native), h('span', {}, `${ko} (${say})`)];
function nationPage(box, n, b) {
  const N = nationOf(n.nation);
  return page('nation',
    h('div', {class: 'n-who'}, flagBox(n.nation), h('h2', {class: 'rec-name', 'data-len': 'm'}, N.name), h('p', {class: 'rec-rank'}, h('span', {}, n.unit)), h('p', {class: 'rec-hi'}, speak(N.greeting, N.lang))),
    h('div', {class: 'n-did'}, h('p', {class: 'rec-deed'}, n.did), facts([['표창', n.cited], ['도착', N.arrived], journey(N, n, b)]),
      h('p', {class: 'rec-thx'}, speak(N.thanks, N.lang)), sources(box, [...n.source, ...N.sources])));
}
// 정전: 군대를 보낸 열여섯 나라를 한 쪽에, 다친 이들을 돌본 여섯 나라를 그다음 쪽에
const cell = (id, ...more) => h('li', {}, flagBox(id), h('div', {}, h('i', {}, nameOf(id)), h('b', {class: 'native' + (nationOf(id).thanks.native.length > 14 ? ' w' : ''), lang: nationOf(id).lang}, nationOf(id).thanks.native), more));
function wallPage(rec) {
  return page('wall',
    h('div', {class: 'w-head'}, h('h2', {class: 'rec-title'}, '함께 싸운 나라들'), h('p', {class: 'rec-note'}, '군대를 보낸 열여섯 나라의 말로 고마움을 적습니다.')),
    h('ul', {class: 'rec-wall'}, rec.roll.filter(n => n !== 'KR').map(id => cell(id))));
}
function carePage() {
  return page('wall care',
    h('div', {class: 'w-head'}, h('h2', {class: 'rec-title'}, '다친 이들을 돌본 나라들'), h('p', {class: 'rec-note'}, h('span', {class: 'wide'}, '여섯 나라가 의사와 간호사를 보냈습니다. '), '군인도 시민도 가리지 않고 치료했습니다.')),
    h('ul', {class: 'rec-wall'}, NATIONS.filter(n => n.kind === 'medical').map(n => cell(n.id, h('p', {}, n.service)))));
}
// 접어 둔 분들: 이름을 누르면 그분의 쪽이 펼쳐진다
const COUNT = ['', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉', '열'];
const moreOf = n => `함께한 ${COUNT[n] || n} 분 더 보기`;
function morePage(people, go) {
  return page('more',
    h('div', {class: 'u-head'}, h('h2', {class: 'rec-title'}, '함께한 분들 더 보기'), h('p', {class: 'rec-note'}, '이름을 누르면 그분의 기록이 펼쳐집니다.')),
    h('div', {class: 'rec-morelist'}, people.map(p => tap('row fold' + (p.nation === 'KR' ? ' ours' : ''), '', () => go(p.id), {'aria-label': `${p.name}, ${p.unit}`, kids: [p.nation === 'KR' ? null : flagBox(p.nation), h('span', {class: 'nm'}, h('b', {}, p.name), h('i', {}, [p.rank, p.unit].filter(Boolean).join(' · ')))]}))));
}
function unitsPage(rec) {
  return page('roll',
    h('div', {class: 'u-head'}, h('h2', {class: 'rec-title'}, '이 전투를 치른 부대'), citedAt(rec.battle.id, 'KR') ? h('p', {class: 'rec-note cited'}, citedAt(rec.battle.id, 'KR')[0]) : null, h('p', {class: 'rec-note'}, '이곳에 이름이 없는 분이 훨씬 많습니다. 기록을 찾는 대로 채워 가겠습니다.')),
    h('ul', {class: 'rec-units big' + (rec.units.length > 5 ? ' many' : '')}, rec.units.map(u => h('li', {}, u))));
}
function endPage(box, rec, rows, last, end) {
  const names = rec.mode === 'names', out = rec.battle.id === 'outside';
  return page('end' + (rows.length ? '' : ' bare') + (rows.length > 10 ? ' many' : ''),
    h('div', {class: 'e-text'},
      h('h2', {class: 'rec-title'}, out ? '적지 못한 이름이 훨씬 많습니다' : rows.length ? '기억하고 싶은 이름이 있나요' : searching(rec.battle.id)),
      rows.length ? [h('p', {class: 'rec-note'}, '골라 두면 기록관에서 언제든 다시 만날 수 있습니다.'), h('p', {class: 'rec-note'}, '이 기기에만 남고, 게임에는 아무것도 더하지 않습니다.')] : h('p', {class: 'rec-note'}, '이름을 한 분씩 확인하는 대로 이곳에 더 모시겠습니다.'),
      rows.length && names ? h('p', {class: 'rec-note'}, searching(rec.battle.id)) : null),
    rows.length ? h('div', {class: 'rec-keeps' + (rows.length > 5 ? ' two' : '')}, rows.map(([ids, name]) => h('div', {class: 'rec-keeprow'},
      h('div', {class: 'rec-namebox small' + (ids.length === 1 ? kept(ids[0]) : ''), 'data-keep': ids.length === 1 ? ids[0] : null}, h('b', {}, name), mark(box)),
      keepButton(box, ids, rec.battle.id, name, true)))) : null);
}

// ───────────── 쪽 차례
// 첫 쪽 → 한국 분들(한 분씩, 함께 모시는 분들, 이름이 남지 않은 분들) → 나라마다(부대, 그 나라 사람) → 접어 둔 분들 → 가까운 곳에서 싸운 분 → 부대 → 마지막 쪽
// 우리 분은 열둘까지, 다른 나라 분은 셋까지만 차례로 보이고 나머지는 접어 둔다(자료가 늘어 한 전투에 수십 분이 되어도 한 분씩 읽을 수 있게). 다른 나라 분은 나라가 겹치지 않게 앞에 세운다
const OURS = 12, GUESTS = 3;
function foldOf(people) {
  const guests = people.filter(p => p.nation !== 'KR'), seen = new Set(), first = guests.filter(p => !seen.has(p.nation) && seen.add(p.nation)), show = [...first, ...guests.filter(p => !first.includes(p))].slice(0, GUESTS);
  return [...people.filter(p => p.nation === 'KR').slice(OURS), ...guests.filter(p => !show.includes(p))];
}
export function pagesOf(box, rec, {last, go, end}) {
  const b = rec.battle, pages = [], at = {}, all = rec.people;
  const add = (name, make, id, more) => { if (id) at[id] = pages.length; pages.push({name, make, ...more}); };
  const solo = all.filter(p => !p.together), crews = [...new Set(all.map(p => p.together).filter(Boolean))], folded = foldOf(solo);
  const jump = id => go(at[id]);

  add(full(b), () => coverPage(rec, {solo, crews, folded: b.id === 'outside' ? [] : folded, go: jump}));
  if (b.id === 'outside') {
    for (const p of all) add(p.name, () => p.deeds !== undefined ? personPage(box, p, b, 'out') : groupPage(box, p, b, 'out'), p.deeds !== undefined ? p.id : 'g:' + p.id);
    add('마지막 쪽', () => endPage(box, rec, [], last, end));
    return {pages, at};
  }
  const person = p => add(p.name, () => personPage(box, p, b), p.id);
  const group = g => add(g.name, () => groupPage(box, g, b), 'g:' + g.id);
  solo.filter(p => p.nation === 'KR' && !folded.includes(p)).forEach(person);
  for (const c of crews) add(TOGETHER[c].title, () => crewPage(box, c, all.filter(p => p.together === c), b), c);
  rec.groups.filter(g => !g.nation || g.nation === 'KR').forEach(group);

  const rest = new Set([...solo.filter(p => p.nation !== 'KR' && !folded.includes(p)), ...rec.groups.filter(g => g.nation && g.nation !== 'KR')]);
  const guests = nation => { for (const x of [...rest]) if (!nation || x.nation === nation) { rest.delete(x); if (x.deeds !== undefined) person(x); else group(x); } };
  if (b.id === 'armistice') { add('함께 싸운 나라들', () => wallPage(rec), 'wall'); add('다친 이들을 돌본 나라들', () => carePage(), 'care'); }
  else for (const n of rec.nations) { add(nameOf(n.nation) + ' ' + n.unit, () => nationPage(box, n, b), 'n:' + n.nation); guests(n.nation); }
  guests();
  if (folded.length) {
    add('함께한 분들 더 보기', () => morePage(folded, jump), 'more');
    for (const p of folded) add(p.name, () => personPage(box, p, b), p.id, {fold: true});
  }

  for (const {person: p} of rec.near) add(p.name + ', 가까운 곳에서 싸운 영웅', () => personPage(box, p, b, 'near'), p.id, {crumb: '가까운 곳의 기록'});
  add('이 전투를 치른 부대', () => unitsPage(rec));
  const rows = [...solo.filter(p => folded.length < 9 || !folded.includes(p)).map(p => [[p.id], p.name]), ...crews.map(c => [all.filter(p => p.together === c).map(p => p.id), TOGETHER[c].title]), ...rec.groups.map(g => [['g:' + g.id], g.name])];
  add('마지막 쪽', () => endPage(box, rec, rows, last, end));
  return {pages, at};
}
