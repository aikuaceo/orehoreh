// 여러 화면이 함께 쓰는 조각: 자원 막대, 레오·레온 얼굴, 별, 병사 칸, 화면 머리
import {h, U, btn, tap, icon, num, setText, add} from './kit.js';
import {TYPES} from '../data/roster.js';
const face = (n, px, k) => h('i.rface.' + n, {style: {width: U(px), height: U(px), backgroundImage: `url(${new URL(`../../shared/img/${n}_${k || 'face'}.jpg`, import.meta.url).href})`}, aria: n === 'leo' ? '레오' : '레온'});
// 소대 색: 파랑, 초록, 옅은 하늘. 붉은색은 적, 노란색은 사람에게 쓰지 않는다(세 게임이 같은 규칙)
export const SQC = ['#4b92dc', '#66b84e', '#c4e6ee'];
export const leoFace = px => face('leo', px), leonFace = px => face('leon', px);
export function resBar(app) {
  const s = h('b'), t = h('b'), el = h('div.resb.pn-dark', h('span', {aria: '보급품'}, icon('supply', 16), s), h('span', {aria: '훈련 점수'}, icon('train', 16), t)); let a = app.save.d.res.supply, b = app.save.d.res.train;
  const put = () => { setText(s, num(a)); setText(t, num(b)); }; put();
  return {el, sync() { a = app.save.d.res.supply; b = app.save.d.res.train; put(); }, bump() { const a0 = a, b0 = b, a1 = app.save.d.res.supply, b1 = app.save.d.res.train, t0 = performance.now(); const f = t => { const k = Math.min(1, (t - t0) / 500); a = a0 + (a1 - a0) * k; b = b0 + (b1 - b0) * k; put(); if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); el.animate?.([{transform: 'scale(1)'}, {transform: 'scale(1.09)'}, {transform: 'scale(1)'}], {duration: 260}); }};
}
export const stars = (n, px = 14) => h('span.stars', [0, 1, 2].map(i => icon(i < n ? 'star' : 'star0', px)));
// 화면 머리: 뒤로, 제목, 오른쪽 것들
export function head(app, title, back, right = [], sub) { return h('div.shead.pn-canvas.dk', btn(null, 'steel sm', back, {icon: 'back', sfx: 'ui_back', aria: '뒤로'}), h('div.h1.sht', h('span', title), sub ? h('span.g9', sub) : null), h('div.grow'), ...right); }
// 병사 작은 칸(편성, 병영)
export function chip(app, uid, {winter, sel} = {}) { const s = app.save.info(uid), T = TYPES[s.type]; const el = h('div.chip' + (sel ? '.sel' : ''), {data: {uid}}, h('i.pic.px'), h('i.br', icon('t_' + (T ? s.type : 'rifle'), 15)), h('span.nm', s.name), h('span.lv.g9', 'Lv.' + s.lv)); app.art.portrait(el.firstChild, s.marine ? 'rok_marine' : winter ? T.art.replace(/^rok_/, 'rokw_') : T.art, uid); return el; }
export const bar = (f, cls = '') => h('div.bar' + (cls ? '.' + cls : ''), h('i', {style: {transform: `scaleX(${Math.max(0, Math.min(1, f))})`}}));
// 세로 갈피
export function tabs(list, cur, fn) { const bs = list.map(([id, t, ic]) => tap(h('button.stab' + (id === cur ? '.on' : ''), {type: 'button', data: {id}}, ic ? icon(ic, 20) : null, h('span', t)), () => { bs.forEach(b => b.classList.toggle('on', b.dataset.id === id)); fn(id); }, {sfx: 'page'})); return bs; }

// 해 질 녘 진지(다섯 겹 그림, g1world). 겹마다 다른 빠르기로 천천히 움직인다
export function dusk(app) { const K = [0, .1, .28, .6, 1], el = h('div.dusk'), L = K.map((_, i) => h('i', {style: {backgroundImage: `url(${new URL(`../../assets/map/title_${i}.png`, import.meta.url).href})`}})); el.append(...L); let T = 0; return {el, frame(dt) { T += dt; const x = Math.sin(T * .07) * 64; L.forEach((e, i) => { e.style.transform = `translate3d(${(x * K[i] * app.stage.u).toFixed(1)}px,0,0)`; }); }}; }
