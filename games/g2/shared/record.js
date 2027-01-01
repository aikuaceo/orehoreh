import {HEROES, recordsFor, alliesOf, outside, heroById, groupById, josa, TOGETHER} from './heroes.js';
import {PHASES, BATTLES, byId} from './campaign.js';
import {NATIONS, nationOf, storiesOf} from './nations.js';
import {audio} from './audio.js';
import {h, clamp, won, icon, mind, remembered, mount, tap, head, sheet, STORE} from './record_ui.js';
import {pagesOf, battleMap, flagBox, nameOf, when, full} from './record_pages.js';
import {tally, tallyHeight, film} from './record_scenes.js';
export {remembered};
const session = {shown: 0, quiet: false, last: null};
globalThis.__pace?.carry?.('record', session); session.last = null;
function book(box, rec, {last = '다음으로', skip = '건너뛰기', start = null} = {}) {
const b = rec.battle;
if (!b) return Promise.resolve('end');
return new Promise(done => {
let i = -1, cur = null, turning = null, open = false;
const finish = r => { off(); box.onkey = box.onesc = box.ondrag = box.ondrop = box.ontap = null; done(r); };
const stage = h('div', {class: 'rec-pages'});
const {pages, at} = pagesOf(box, rec, {last, go: n => turn(n), end: () => finish('end')});
const order = () => pages.map((p, k) => k).filter(k => open || !pages[k].fold), step = d => { const q = order(), k = q[q.indexOf(i) + d]; return k === undefined ? -1 : k; };
const prev = tap('arrow prev', '', () => turn(step(-1)), {'aria-label': '앞 쪽', kids: icon('prev')}, null);
const next = tap('arrow next', '', () => { if (step(1) >= 0) return turn(step(1)); audio.sfx('ui_confirm', {vol: .6}); finish('end'); }, {'aria-label': '다음 쪽', kids: [h('span', {}, '다음'), icon('next')]}, null);
const dots = h('div', {role: 'slider', tabindex: '0', 'aria-label': '쪽', 'aria-valuemin': 1, onclick(e) {
let best = 0, far = 1e9;
[...dots.children].forEach((d, k) => { const r = d.getBoundingClientRect(), q = Math.hypot(e.clientX - r.x - r.width / 2, e.clientY - r.y - r.height / 2); if (q < far) { far = q; best = k; } });
turn(order()[best]);
}});
const lay = () => { const n = order().length; dots.className = 'rec-dots' + (n > 18 ? ' line' : ''); dots.setAttribute('aria-valuemax', n); dots.replaceChildren(...order().map(() => h('i'))); };
const top = head(box, null, tap('quiet', skip, () => finish('close'))), crumb = top.querySelector('.rec-crumb');
box.set(h('div', {class: 'rec-book'}, top, stage, h('nav', {class: 'rec-nav', 'aria-label': '쪽 넘기기'}, prev, dots, next)));
function fitPage(pg) {
const inner = pg.firstChild, pad = getComputedStyle(pg); let f = 1;
const over = () => inner.scrollHeight > pg.clientHeight - parseFloat(pad.paddingTop) - parseFloat(pad.paddingBottom) - (box.land ? 4 : 14) * box.u;
const hide = (q, on) => pg.querySelectorAll(q).forEach(e => { e.hidden = on; });
const names = () => pg.querySelectorAll('.rec-name').forEach(n => {
n.style.fontSize = ''; let s = parseFloat(getComputedStyle(n).fontSize);
const room = n.closest('.p-who,.n-who')?.clientWidth || 1e9;
for (let k = 0; k < 14 && n.scrollWidth > room + 2; k++) { s *= .94; n.style.fontSize = s + 'px'; }
});
const step = c => { pg.classList.add(c); names(); };
pg.style.setProperty('--f', 1); pg.classList.remove('long', 'tight', 'snug', 'mini'); hide('.spare,.rec-also', false); names();
if (over()) step('tight');
if (over()) hide('.spare', true);
if (over()) step('snug');
if (over()) hide('.rec-also', true);
if (over()) step('mini');
while (over() && f > .92) { f -= .02; pg.style.setProperty('--f', f.toFixed(2)); names(); }
if (over()) { pg.style.setProperty('--f', 1); pg.classList.remove('mini', 'snug'); pg.classList.add('long'); names(); }
}
function turn(n, first) {
if (!pages[n] || n === i) return;
if (pages[n].fold && !open) { open = true; lay(); }
turning?.(); turning = null;
const dir = n > i ? 1 : -1, old = cur, pg = pages[n].make();
i = n; cur = pg; stage.append(pg); fitPage(pg); pg.scrollTop = 0;
box.el.dataset.page = i;
const q = order(), no = q.indexOf(i) + 1;
const end = no === q.length;
prev.disabled = no === 1; next.firstChild.textContent = end ? last : '다음'; next.setAttribute('aria-label', end ? last : '다음 쪽'); next.classList.toggle('end', end);
[...dots.children].forEach((d, k) => d.classList.toggle('on', k === no - 1));
dots.dataset.at = `${no} / ${q.length}`; dots.setAttribute('aria-valuenow', no); dots.setAttribute('aria-valuetext', `${q.length}쪽 가운데 ${no}쪽, ${pages[i].name}`);
crumb.replaceChildren(...(pages[i].crumb ? [h('b', {}, pages[i].crumb)] : [h('b', {}, full(b)), h('span', {}, when(b))]));
crumb.classList.toggle('away', i === 0);
if (first) { if (!box.calm) pg.animate([{opacity: 0}, {opacity: 1}], {duration: 900, easing: 'ease-out'}); return; }
audio.sfx('page', {vol: .7, rate: .95 + Math.random() * .1}); box.say(`${no}쪽. ${pages[i].name}`);
turning = box.calm ? (old.remove(), null) : MOVE[box.skin === 'field' && box.land ? 'leaf' : box.skin](box, stage, old, pg, dir);
}
const off = box.size(() => { if (cur) fitPage(cur); });
box.onkey = e => {
const k = e.key;
if (k === 'ArrowRight' || k === 'PageDown') turn(step(1));
else if (k === 'ArrowLeft' || k === 'PageUp') turn(step(-1));
else if (k === 'Home') turn(0);
else if (k === 'End') turn(pages.length - 1);
else if (k === 'ArrowDown') cur.scrollTop += 40 * box.u;
else if (k === 'ArrowUp') cur.scrollTop -= 40 * box.u;
};
box.onesc = () => finish('close');
let tapped = -1e9;
box.ontap = () => { const n = step(1), t = performance.now(); if (n < 0 || t - tapped < 240) return; tapped = t; turn(n); };
box.ondrag = dx => { if (!box.calm) cur.style.transform = `translateX(${clamp(dx * .3, -50, 50)}px)`; };
box.ondrop = (dx, v) => {
const from = cur.style.transform; cur.style.transform = '';
if ((dx < -44 * box.u || v < -.5) && step(1) >= 0) turn(step(1));
else if ((dx > 44 * box.u || v > .5) && step(-1) >= 0) turn(step(-1));
else if (from && !box.calm) cur.animate([{transform: from}, {transform: 'none'}], {duration: 260, easing: 'ease-out'});
};
box.atEnd(() => done('close'));
lay(); turn(start && at[start] || 0, true);
});
}
const slide = (far, out, back) => (box, stage, old, pg, dir) => {
const u = box.u, a = old.animate([{opacity: 1, transform: 'none'}, {opacity: 0, transform: `translateX(${-dir * far * u}px)`}], {duration: out, easing: 'ease-in', fill: 'forwards'});
const end = () => { a.cancel(); old.remove(); z.cancel(); };
const z = pg.animate([{opacity: 0, transform: `translateX(${dir * far * 1.3 * u}px)`}, {opacity: 0, transform: `translateX(${dir * far * 1.3 * u}px)`, offset: .24}, {opacity: 1, transform: 'none'}], {duration: back, easing: 'cubic-bezier(.2,.65,.2,1)'});
a.onfinish = () => old.remove();
return end;
};
const MOVE = {
field: slide(24, 240, 700), scroll: slide(54, 300, 860), dark: slide(9, 300, 900),
leaf(box, stage, old, pg, dir) {
const face = (from, half, side) => {
const c = from.cloneNode(true); c.classList.add('still');
return h('div', {class: `rec-face ${side}`}, h('div', {class: `paper ${half}`}), h('div', {class: `cut ${half}`}, c));
};
const f = dir > 0 ? ['right', 'left'] : ['left', 'right'];
const leaf = h('div', {class: `rec-leaf ${f[0]}`, 'aria-hidden': 'true'}, face(old, f[0], 'front'), face(pg, f[1], 'back'));
old.classList.add('half', f[1]); pg.classList.add('half', f[0], 'still'); stage.append(leaf);
const spin = leaf.animate([{transform: 'rotateY(0deg)'}, {transform: `rotateY(${-dir * 180}deg)`}], {duration: 780, easing: 'cubic-bezier(.45,.05,.25,1)', fill: 'forwards'});
for (const s of leaf.children) s.animate([{'--dim': 0}, {'--dim': 1, offset: .5}, {'--dim': 0}], {duration: 780, easing: 'ease-in-out'});
const end = () => { spin.onfinish = null; spin.cancel(); leaf.remove(); old.remove(); pg.classList.remove('half', 'left', 'right'); };
spin.onfinish = end;
return end;
},
};
function countScreen(box, n, label) {
return new Promise(done => {
let end = false;
const go = () => { if (end) return; end = true; off(); box.onkey = box.onesc = null; done(); };
const each = Math.max(1, Math.ceil(n / 260)), marks = Math.ceil(n / each), what = {field: '획', dark: '불빛', scroll: '점'}[box.skin];
const num = h('b', {class: 'rec-num'}, '0'), cv = h('canvas', {'aria-hidden': 'true'});
box.set(h('button', {type: 'button', class: 'rec-count', 'aria-label': `당신이 지킨 사람 ${won(n)}명. ${label || ''} 누르면 넘어갑니다`, onclick: go},
h('span', {class: 't'}, '당신이 지킨 사람'), h('span', {class: 'n'}, num, h('i', {}, '명')), label ? h('span', {class: 'l'}, label) : null, cv,
h('span', {class: 'per'}, `${what} 하나가 ${each > 1 ? won(each) + '명' : '한 사람'}입니다`)));
const t0 = performance.now(), T = box.calm ? 1 : 2100, part = () => Math.min(1, (performance.now() - t0) / T);
const lay = () => { cv.style.height = tallyHeight(box, marks, cv.clientWidth) * box.u + 'px'; }, draw = () => tally(box, cv, marks, part());
const off = box.size(() => { lay(); draw(); }); lay();
(function loop() {
if (end || !box.alive) return;
const k = part(); num.textContent = won(Math.round(n * (1 - Math.pow(1 - k, 3)))); draw();
if (k < 1) requestAnimationFrame(loop);
})();
if (box.skin === 'field') audio.sfx('pencil', {vol: .7});
box.say(`당신이 지킨 사람 ${won(n)}명`);
box.onkey = e => { if (['Enter', ' ', 'ArrowRight'].includes(e.key)) go(); };
box.onesc = go; box.atEnd(go); setTimeout(go, 4400);
});
}
const HUSH = {
strait: '어두운 바다 위로 파도 소리만 돌아온다.', chuncheon: '강둑에 책가방 하나가 놓여 있다.', hangang: '끊어진 다리 아래로 강물이 흐른다.',
pohang: '빈 교실 칠판에 분필 글씨가 남아 있다.', jangsa: '파도가 모래 위의 발자국을 하나씩 지운다.', christmas: '눈 덮인 봉우리에 첫 햇빛이 든다.',
sudo: '무너진 참호 위로 풀벌레 소리가 돌아온다.', betty: '비가 그치고 강물 소리가 들린다.',
};
const sceneOf = id => HUSH[id] || storiesOf(id).find(s => s.silence)?.silence || '';
function silence(box, b) {
return new Promise(done => {
let end = false;
const go = () => { if (end) return; end = true; box.shade.classList.remove('on'); box.onkey = box.onesc = null; done(); };
box.shade.replaceChildren(h('button', {type: 'button', class: 'rec-silence', 'aria-label': `잠시 고개를 숙입니다. ${sceneOf(b.id)} 누르면 넘어갑니다`, onclick: go}, h('span', {class: 's'}, sceneOf(b.id)), h('i'), h('span', {class: 'p'}, `${when(b)}, ${b.place}`)));
box.shade.classList.add('on'); audio.preload(['bell']).then(() => { if (!end) audio.sfx('bell', {vol: .8}); }); box.say('잠시 고개를 숙입니다. ' + sceneOf(b.id));
box.onkey = e => { if (['Enter', ' ', 'ArrowRight'].includes(e.key)) go(); };
box.onesc = go; box.atEnd(go); setTimeout(go, 3900);
});
}
export function showRecord(a, more) {
const o = typeof a === 'string' ? {...more, battleId: a} : {...a};
const b = byId(o.battleId ?? o.battle ?? o.id), win = o.won ?? o.win ?? true;
let box;
const run = async () => {
const res = {remembered: [], giving: null, skipped: false};
if (!b) return res;
box = mount(o, `${b.name}의 기록`);
audio.stopMusic(.9); audio.ambient('wind', {vol: .25, fade: 2});
audio.preload(['bell']);
if (win && o.savedCount > 0) await countScreen(box, Math.round(o.savedCount), o.savedLabel);
if (!box.alive) return res;
await silence(box, b);
if (!box.alive) return res;
audio.music('memorial', {fade: 3, vol: .85});
const invite = win && !STORE && o.giving !== false && session.shown < 2 && !session.quiet;
const r = await book(box, recordsFor(b.id), {last: invite ? '다음으로' : '마치기'});
res.skipped = r === 'close'; res.remembered = remembered();
if (r === 'end' && invite && box.alive) {
session.shown++; res.giving = await give(box);
if (res.giving.choice === 'next') session.quiet = true;
}
session.last = {id: b.id, at: performance.now(), giving: res.giving || {choice: 'next', declined: true, shown: false}};
audio.stopMusic(1.4); audio.ambient(null, {fade: 1.4});
box.close(); o.onDone?.(res);
return res;
};
return Object.assign(run(), {close() { box?.close(); }});
}
const WHO = '살아 계신 참전유공자와 홀로 남은 배우자, 그리고 참전국의 참전용사와 후손에게 전합니다. 방금 본 분 개인에게 가는 돈은 아닙니다.';
const ZERO = '오레의 몫은 0원입니다. 결제 수수료와 전달 비용은 장부에 공개합니다.';
const TEEN = '만 19세 미만은 결제할 수 없습니다. 영상과 이름 기억하기는 할 수 있습니다.';
const MIN = 1000, MAX = 100000, SUMS = [3000, 5000, 10000];
const demo = () => h('span', {class: 'rec-demo'}, '시연');
function ledger(box) {
const rows = [['받은 돈', '0원'], ['결제 수수료', '0원'], ['전달 비용', '0원'], ['전한 돈', '0원'], ['전한 곳', '아직 없음'], ['오레의 몫', '0원']];
sheet(box, '장부', [
h('p', {}, demo(), ' 이 화면은 시연이라 장부가 비어 있습니다.'),
h('table', {class: 'rec-ledger'}, h('tbody', {}, rows.map(([k, v]) => h('tr', {}, h('th', {scope: 'row'}, k), h('td', {}, v))))),
h('p', {class: 'sm'}, '정식 서비스에서는 받은 돈과 전한 돈, 그 사이에 든 비용을 달마다 이 표에 적어 누구나 볼 수 있게 합니다. 돈을 받아 전하는 단체에도 운영비가 듭니다. 그 몫도 여기에 함께 적습니다.')]);
}
function give(box, back = '') {
return new Promise(done => {
const on = back || '다음으로';
const end = r => { box.onesc = box.onkey = null; done(r); };
const lead = (title, ...text) => h('div', {class: 'g-lead'}, h('h2', {class: 'rec-title'}, title), text);
const frame = (kind, ...kids) => {
box.onkey = null;
box.set(h('div', {class: 'rec-give ' + kind}, head(box, [h('b', {}, '함께하기'), demo()], null), h('div', {class: 'rec-give-body rec-roll'}, h('div', {class: 'g-in'}, kids)),
h('div', {class: 'rec-give-foot'}, h('p', {}, h('b', {}, '받는 분 '), WHO), h('p', {}, ZERO, ' ', tap('text inline', '장부 보기', () => ledger(box))), h('p', {}, TEEN))));
box.el.focus({preventScroll: true});
};
box.atEnd(() => end({choice: 'next'}));
choose();
function choose() {
const three = [['후원 영상 보기', '15초 영상을 봅니다. 도중에 나가도 됩니다.', video], ['마음 보태기', '보낼 금액을 직접 고릅니다.', amount], [on, back ? '책꽂이로 돌아갑니다.' : '그대로 계속합니다.', () => end({choice: 'next'})]];
box.onesc = () => end({choice: 'next'});
frame('choose', lead('마음 가는 대로 골라 주세요', h('p', {class: 'rec-note'}, '하지 않아도 괜찮습니다. 무엇을 골라도 게임은 달라지지 않습니다.')),
h('div', {class: 'g-three'}, three.map(([t, s, f]) => tap('choice', '', f, {'aria-label': `${t}. ${s}`, kids: [h('b', {}, t), h('span', {}, s)]}))));
box.say('함께하기. 세 가지 가운데 고를 수 있습니다. 하지 않아도 괜찮습니다.');
}
function video() {
const T = 15000, t0 = performance.now(), cv = h('canvas', {'aria-hidden': 'true'}), sec = h('span', {class: 'sec'}, '15초'), bar = h('i', {class: 'bar'});
let left = false;
const quit = () => { if (!left) { left = true; choose(); } };
box.onesc = quit;
box.set(h('div', {class: 'rec-film', role: 'group', 'aria-label': '후원 영상 자리'}, cv, h('div', {class: 'f-top'}, demo(), sec, tap('quiet', '그만 보기', quit)), h('p', {class: 'f-cap'}, '후원사 영상이 들어갈 자리입니다'), bar));
box.say('시연 영상이 나옵니다. 15초이며 언제든 그만 볼 수 있습니다.');
(function loop() {
if (left || !box.alive) return;
const t = Math.min(1, (performance.now() - t0) / T);
film(box, cv, box.calm ? .8 : t); sec.textContent = Math.ceil((1 - t) * T / 1000) + '초'; bar.style.transform = `scaleX(${t})`;
if (t < 1) return requestAnimationFrame(loop);
left = true; seen();
})();
}
function seen() {
const go = () => end({choice: 'video', watched: true});
box.onesc = go;
frame('done', lead('영상이 끝났습니다',
h('p', {class: 'rec-deed'}, '정식 서비스에서는 영상 한 편을 끝까지 볼 때마다, 후원사가 미리 정한 금액을 등록된 비영리단체에 직접 보냅니다. 그 돈은 오레를 거치지 않습니다.'),
h('p', {class: 'rec-note'}, '지금은 시연이라 실제로 보내지는 돈이 없습니다.')), h('div', {class: 'g-go'}, tap('main', on, go, {}, 'ui_confirm')));
}
function amount() {
let val = null, own = false, typed = '';
const ok = tap('main', '계속', () => paid(val), {disabled: true}, 'ui_confirm'), show = h('output', {class: 'g-show'}), note = h('p', {class: 'g-msg', 'aria-live': 'polite'});
const sums = [...SUMS.map(c => tap('sum', won(c) + '원', () => { own = false; val = c; paint(); })), tap('sum', '직접 입력', () => { own = true; typed = ''; paint(); })];
const put = k => {
if (k === '지움') typed = typed.slice(0, -1);
else if (!(typed === '' && /^0+$/.test(k))) typed = (typed + k).slice(0, 6);
paint();
};
const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '00', '0', '지움'].map(k => tap('key', k, () => put(k), k === '지움' ? {'aria-label': '한 자리 지우기'} : {}));
const pad = h('div', {class: 'g-pad'}, show, h('div', {class: 'g-keys'}, keys));
function paint() {
if (own) { const n = +typed || 0; show.textContent = won(n) + '원'; val = n >= MIN && n <= MAX ? n : null; }
sums[SUMS.length].textContent = own && typed ? won(+typed) + '원' : '직접 입력';
sums.forEach((s, i) => { const on = i < SUMS.length ? !own && val === SUMS[i] : own; s.setAttribute('aria-pressed', on); s.classList.toggle('on', on); });
pad.hidden = !own; ok.disabled = !val;
note.textContent = val ? `${won(val)}원을 골랐습니다.` : own ? `${won(MIN)}원부터 ${won(MAX)}원까지 적을 수 있습니다.` : '금액을 고르면 계속할 수 있습니다.';
}
frame('sums', lead('마음 보태기', h('p', {class: 'rec-note'}, '얼마든 괜찮습니다. 이 화면은 시연이라 결제하지 않습니다.')),
h('div', {class: 'g-pick'}, h('div', {class: 'g-sum', role: 'group', 'aria-label': '보낼 금액'}, sums), pad), h('div', {class: 'g-go'}, note, h('div', {class: 'g-two'}, tap('line', '뒤로', choose), ok)));
box.onesc = choose;
box.onkey = e => { if (!own) return; if (/^\d$/.test(e.key)) put(e.key); else if (e.key === 'Backspace') put('지움'); };
paint();
}
function paid(val) {
const go = () => end({choice: 'amount', amount: val});
frame('done', lead('시연이라 결제하지 않습니다', h('p', {class: 'rec-deed'}, `고른 금액은 ${won(val)}원입니다. 정식 서비스에서는 이 자리에서 어른인지 확인하고 결제합니다. 받은 돈과 전한 돈은 모두 장부에 적습니다.`)),
h('div', {class: 'g-go'}, h('div', {class: 'g-two'}, tap('line', '장부 보기', () => ledger(box)), tap('main', on, go, {}, 'ui_confirm'))));
box.onesc = go;
}
});
}
export function openGiving(o = {}) {
const id = o.battleId ?? o.battle, asked = o.from === 'win' || o.auto, last = session.last;
const now = r => { o.onClose?.(r); return Object.assign(Promise.resolve(r), {close() {}}); };
if (STORE) return now({choice: 'next', declined: true, shown: false});
if (last && last.id === id && performance.now() - last.at < 5000) { session.last = null; return now(last.giving); }
if (asked && (session.quiet || session.shown >= 2)) return now({choice: 'next', declined: true, shown: false});
let box;
const run = async () => {
box = mount(o, '함께하기');
if (asked) session.shown++;
const r = await give(box);
if (r.choice === 'next') { r.declined = true; if (asked) session.quiet = true; }
box.close(); o.onClose?.(r);
return r;
};
return Object.assign(run(), {close() { box?.close(); }});
}
const SHORT = ['남침과 방어', '반격과 북진', '겨울과 봄', '고지전과 휴전'], OUT_NAME = '마흔다섯 전투 밖에서';
const month = d => d.slice(0, 7).replace(/-0?/, '. ');
const COUNT = ['', '하나', '둘', '셋', '넷', '다섯', '여섯', '일곱', '여덟', '아홉', '열'];
function outsideRecord() {
const people = outside(), label = '1950년 6월–1953년 7월';
return {title: '이 게임에 담지 못한 싸움터에도 사람이 있었습니다', mode: 'people', note: '', people, sure: [], along: people, near: [], groups: [], units: [], nations: [], roll: [],
battle: {id: 'outside', name: OUT_NAME, date: {label, from: '1950-06-25', key: '1950-06-25'}, place: '하늘과 바다, 이름 모를 고지'}};
}
export function openArchive(o = {}) {
let box, tab = 'time', part = 0, nation = null, top = 0;
const back = o.person ? '닫기' : '기록관으로', read = (id, start) => book(box, id === 'outside' ? outsideRecord() : recordsFor(id, {all: true}), {last: back, skip: back, start});
const run = async () => {
box = mount(o, '기록관');
const who = String(o.person || ''), p = who.startsWith('g:') ? groupById(who.slice(2)) : heroById(who), first = o.battleId ?? o.battle;
if (p) { await read(p.battles.includes(first) ? first : p.battles.find(byId) || 'outside', p.together || who); box.close(); o.onClose?.(); return; }
if (first && byId(first)) await read(first);
if (NATIONS.some(n => n.id === o.nation)) { tab = 'nation'; nation = o.nation; }
while (box.alive) { const pick = await shelf(); if (!pick || !box.alive) break; if (pick[0] === 'give') await give(box, '기록관으로'); else await read(...pick); }
box.close(); o.onClose?.();
};
function shelf() {
return new Promise(done => {
const list = h('div', {class: 'rec-list rec-roll'}), chips = h('div', {class: 'rec-chips rec-side'}), map = h('div', {class: 'a-map'});
const edge = () => { chips.classList.toggle('l', chips.scrollLeft > 2); chips.classList.toggle('r', chips.scrollLeft < chips.scrollWidth - chips.clientWidth - 2); };
const off = box.size(edge); chips.addEventListener('scroll', edge, {passive: true});
const pick = (id, start) => { off(); top = list.scrollTop; box.onesc = null; done(id ? [id, start] : null); };
const tabs = [['time', '전투'], ['nation', '나라'], ['mind', '기억한 이름']].map(([k, t]) => tap('tab', t, () => { tab = k; top = 0; draw(); }, {role: 'tab', 'data-k': k}));
box.onesc = () => pick(null); box.atEnd(() => done(null));
box.set(h('div', {class: 'rec-arch'}, head(box, [h('b', {}, '기록관')], [o.door && !STORE ? tap('quiet', '함께하기', () => pick('give')) : null, tap('quiet', '닫기', () => pick(null))]),
h('div', {class: 'a-side'}, h('div', {class: 'a-lead'}, h('h2', {class: 'rec-title'}, '이름이 있는 곳'), h('p', {class: 'rec-note'}, '1950년 6월 25일부터 1953년 7월 27일까지, 마흔다섯 전투의 기록입니다.')), map),
h('div', {class: 'a-main'}, h('div', {class: 'rec-tabs', role: 'tablist', 'aria-label': '고르는 방법'}, tabs), chips, list)));
const show = b => {
map.replaceChildren(battleMap(b, true));
map.querySelectorAll('.d').forEach(d => { const q = byId(d.dataset.id); d.classList.toggle('dim', tab === 'time' ? !!part && q.phase !== part : tab === 'nation' && !!nation && !q.nations.includes(nation)); });
};
const title = (left, right, native) => h('div', {class: 'rec-phase'}, h('b', native ? {class: 'native', lang: native} : {}, left), h('span', {}, right));
const row = ({id, start, date, name, sub, text, b, cls = ''}) => {
const e = tap('row ' + cls, '', () => pick(id, start), {'aria-label': [name, date, text].filter(Boolean).join(', '), kids: [date ? h('span', {class: 'dt'}, date) : null, h('span', {class: 'nm'}, h('b', {}, name), sub ? h('i', {}, sub) : null), h('span', {class: 'pp'}, text)]});
for (const t of ['pointerenter', 'focus']) e.addEventListener(t, () => show(b));
return e;
};
const battleRow = (b, text) => row({id: b.id, date: month(b.date.key), name: full(b), sub: b.place, text, b});
const outRow = p => row({id: 'outside', start: p.deeds === undefined ? 'g:' + p.id : p.id, date: p.key && p.key < '1954' ? month(p.key) : '', name: p.where || p.unit, sub: p.when, text: p.name + (p.nation && p.nation !== 'KR' ? `, ${nameOf(p.nation)}` : ''), cls: 'out'});
const chip = (on, label, fn, more) => tap('chip' + (on ? ' on' : ''), label, () => { fn(); top = 0; draw(); }, {'aria-pressed': String(on), ...more});
const DRAW = {
time() {
const out = outside(), names = ['모두', ...SHORT, ...(out.length ? [OUT_NAME] : [])];
chips.append(...names.map((t, i) => chip(part === i, t, () => { part = i; })));
const p = part ? null : ofTheDay(), b = p && byId(p.battles[0]);
if (p) list.append(title('이맘때의 이름', '하루에 한 분씩'), row({id: b ? b.id : 'outside', start: p.id, date: month(b ? b.date.key : p.key), name: p.name, sub: [p.rank, p.unit].filter(Boolean).join(' · '), text: b ? full(b) : p.where, b, cls: 'today'}));
for (const P of PHASES) if (!part || part === P.id) list.append(title(P.name, `${month(P.from)} – ${month(P.to)}`), ...BATTLES.filter(b => b.phase === P.id).map(b => battleRow(b, namesIn(b))));
if (out.length && (!part || part === 5)) list.append(title(OUT_NAME, '그 밖의 싸움터에서'), ...out.map(outRow));
},
nation() {
chips.append(...NATIONS.map(({id: k}) => chip(nation === k, '', () => { nation = nation === k ? null : k; }, {class: 'rec-btn chip fl' + (nation === k ? ' on' : ''), 'aria-label': nameOf(k), kids: [flagBox(k), h('span', {}, nameOf(k))]})));
if (!nation) {
list.append(title('다른 나라 부대가 함께한 전투', '나라를 고르면 그 나라의 전투만 봅니다'), ...BATTLES.filter(b => b.nations.length > 1).map(b => battleRow(b, b.nations.filter(n => n !== 'KR').slice(0, 8).map(nameOf).join(', ') + (b.nations.length > 9 ? ' 외' : ''))));
return;
}
const N = nationOf(nation), care = N.kind === 'medical', last = byId('armistice');
const rowOf = b => { const n = alliesOf(b.id).find(x => x.nation === nation); return row({id: b.id, start: n ? 'n:' + nation : '', date: month(b.date.key), name: full(b), sub: b.place, text: n ? `${n.unit}. ${n.did}` : '함께 싸운 열여섯 나라', b}); };
list.append(title(N.thanks.native, `${N.name}, ${N.thanks.ko}`, N.lang), h('p', {class: 'rec-note'}, N.service), ...BATTLES.filter(b => b.nations.includes(nation) && !(care && b === last)).map(rowOf),
...outside().filter(p => p.nation === nation).map(outRow), ...(care ? [row({id: 'armistice', start: 'care', date: month(last.date.key), name: '다친 이들을 돌본 나라들', sub: N.unit, text: '의료진을 보낸 여섯 나라', b: last})] : []));
},
mind() {
const names = mind().names, found = Object.keys(names).map(id => [id, id.startsWith('g:') ? groupById(id.slice(2)) : heroById(id)]).filter(x => x[1]);
if (!found.length) return list.append(h('p', {class: 'rec-empty'}, '아직 기억해 둔 이름이 없습니다. 이름 곁의 ‘이름 기억하기’를 누르면 이곳에서 다시 만날 수 있습니다.'));
chips.append(h('p', {class: 'rec-note'}, `이름 ${josa(COUNT[found.length] || found.length + '개', '을/를')} 기억하고 있습니다. 이 기기에만 남습니다.`));
list.append(...found.map(([id, p]) => {
const b = byId(names[id]) || byId(p.battles[0]);
return row({id: b ? b.id : 'outside', start: p.together || id, name: p.name, sub: p.unit ? [p.rank, p.unit].filter(Boolean).join(' · ') : p.sub, text: b ? full(b) : OUT_NAME, b, cls: 'name'});
}));
},
};
function draw() {
for (const t of tabs) { const on = t.dataset.k === tab; t.classList.toggle('on', on); t.setAttribute('aria-selected', on); }
chips.replaceChildren(); list.replaceChildren();
DRAW[tab]();
const on = chips.querySelector('.on'); chips.scrollLeft = on ? on.offsetLeft - (chips.clientWidth - on.offsetWidth) / 2 : 0;
list.scrollTop = top; show(null); edge();
}
draw();
});
}
return Object.assign(run(), {close() { box?.close(); }});
}
function ofTheDay(now = new Date()) {
const monthOf = p => { const b = byId(p.battles[0]), key = b ? b.date.key : p.key || ''; return /^195[0-3]/.test(key) ? +key.slice(5, 7) : 0; };
const within = n => HEROES.filter(p => { const m = monthOf(p), far = Math.abs(m - now.getMonth() - 1); return !p.together && m && Math.min(far, 12 - far) <= n; });
const found = within(0).length > 9 ? within(0) : within(1);
return found[(now.getDate() + now.getFullYear()) % found.length];
}
function namesIn(b) {
const r = recordsFor(b.id), crews = [...new Set(r.people.map(p => p.together).filter(Boolean))].map(c => TOGETHER[c].title);
const all = [...r.people.filter(p => !p.together).map(p => p.name), ...crews, ...r.groups.map(g => g.name), ...(b.id === 'armistice' ? ['열여섯 나라'] : r.nations.map(n => nameOf(n.nation)).filter(t => !r.groups.some(g => g.name.includes(t))))];
return all.length > 7 ? all.slice(0, 7).join(', ') + ' 외' : all.join(', ') || r.units.join(', ');
}
