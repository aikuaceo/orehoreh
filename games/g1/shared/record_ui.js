// 기록 화면의 바탕 도구: 요소 만들기, 저장, 상자 크기, 키보드, 손짓, 쪽지. (기록 담당)
import {audio} from './audio.js';
import {load, store} from './save.js';

export const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
export const slow = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
export const won = n => Number(n).toLocaleString('ko-KR');
// 정식으로 내는 앱인가: 묶는 도구(android·ios 의 build.mjs)가 --release 일 때만 index.html 에 <meta name="store" content="play" 또는 "apple"> 을 넣는다.
// 그때는 아직 시연뿐인 '함께하기'를 어디에서도 열지 않는다: 이긴 뒤에 권하지 않고, 기록관의 단추도 없고, openGiving 도 바로 '다음으로'를 돌려준다
export const STORE = document.querySelector('meta[name="store"]')?.content || '';

// ───────────── 요소 만들기: h('button',{class:'a',onclick(){}},'글',[자식…])
export function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') e.className = v;
    else if (k === 'html') e.innerHTML = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat(9)) if (k != null && k !== false && k !== '') e.append(k);
  return e;
}
export const svg = (box, body, cls = '') => h('span', {class: 'rec-svg ' + cls, 'aria-hidden': 'true', html: `<svg viewBox="${box}">${body}</svg>`});
const LINE = {prev: 'M14.5 5L8 12l6.5 7', next: 'M9.5 5L16 12l-6.5 7'};
export const icon = name => svg('0 0 24 24', `<path d="${LINE[name]}"/>`, 'rec-ico');

// ───────────── 저장: 기억한 이름과 큰 글씨. 이 기기에만 남는다
export const mind = () => Object.assign({names: {}, big: false}, load('record', {}));
export function remember(id, battleId, on) {
  const m = mind();
  if (on) m.names[id] = battleId; else delete m.names[id];
  store('record', m);
}
export const remembered = () => Object.keys(mind().names);

// ───────────── 모양 파일과 글꼴은 처음 한 번만 부른다. 글꼴이 늦으면 1초까지만 기다리고 먼저 연다
const FACES = ['400 16px "Gowun Batang"', '700 16px "Noto Serif KR"', '900 16px "Noto Serif KR"', '400 16px "Noto Sans KR"'];
let ready = null;
export function css() {
  if (ready) return ready;
  const link = (id, url) => new Promise(done => {
    if (document.getElementById(id) || [...document.querySelectorAll('link[rel=stylesheet]')].some(l => l.href.split('?')[0] === url)) return done();
    document.head.append(h('link', {id, rel: 'stylesheet', href: url, onload: done, onerror: done}));
  });
  const has = [...document.querySelectorAll('link[rel=stylesheet]')].some(l => /fonts\/fonts\.css/.test(l.href));
  return ready = Promise.all([
    link('rec-css', new URL('record.css', import.meta.url).href),
    has ? 0 : link('rec-fonts', new URL('fonts/fonts.css', import.meta.url).href),
  ]).then(() => Promise.race([Promise.all(FACES.map(f => document.fonts.load(f, '이름'))).catch(() => 0), new Promise(done => setTimeout(done, 1000))]));
}
if (typeof document !== 'undefined' && document.head) css();

// ───────────── 바탕 상자
const SKIN = {g1: 'field', g2: 'dark', g3: 'scroll', field: 'field', dark: 'dark', scroll: 'scroll'};
const MOVES = ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', ' ', 'Enter', 'PageUp', 'PageDown', 'Home', 'End'];
const QUIET = ['pointerdown', 'pointerup', 'pointermove', 'click', 'wheel', 'touchstart', 'touchmove', 'touchend', 'mousedown', 'mouseup', 'keyup', 'contextmenu'];

export function mount(o, label) {
  const root = o.root || o.container || document.body, whole = root === document.body;
  const skin = SKIN[o.theme] || SKIN[o.game] || 'dark', back = document.activeElement;
  if (!whole && getComputedStyle(root).position === 'static') root.style.position = 'relative';
  const view = h('div', {class: 'rec-view'}), shade = h('div', {class: 'rec-shade'}), live = h('div', {class: 'rec-hide', 'aria-live': 'polite'});
  const el = h('section', {class: 'rec', 'data-skin': skin, role: 'dialog', 'aria-modal': 'true', 'aria-label': label, tabindex: '-1'},
    h('div', {class: 'rec-bg', 'aria-hidden': 'true'}), view, shade, live);
  if (whole) el.style.position = 'fixed';

  audio.preload(['page']);                                                      // 책장, 연필, 누르는 소리가 한 묶음이다. 처음 누를 때 빠지지 않게 미리 푼다
  const onSize = new Set(), onEnd = [];
  const box = {
    el, root, view, shade, skin, w: 0, h: 0, u: 1, land: true, alive: true,
    sheet: null, onkey: null, onesc: null, ondrag: null, ondrop: null, ontap: null,
    get calm() { return slow(); },
    get rot() { return root.closest?.('[data-rot]')?.dataset.rot === '90'; },     // 무대가 90도 돌아가 있는가
    say(t) { live.textContent = ''; setTimeout(() => { live.textContent = t; }, 60); },
    size(f) { onSize.add(f); return () => onSize.delete(f); },
    atEnd(f) { onEnd.push(f); },
    set(...kids) { view.replaceChildren(...kids); return kids[0]; },
    big(on) { const m = mind(); m.big = on; store('record', m); el.classList.toggle('big', on); for (const f of onSize) f(box); },
    close() {
      if (!box.alive) return;
      box.alive = false; watch.disconnect(); removeEventListener('keydown', key, true);
      for (const f of onEnd) f();
      const gone = () => { el.remove(); back?.focus?.({preventScroll: true}); };
      if (slow() || !el.isConnected) return gone();
      el.classList.add('bye'); setTimeout(gone, 420);
    },
  };

  // 크기: 부모 상자에 맞춘다. 1u = 가로 844x390, 세로 390x844 에서 1px
  function fit() {
    const w = whole ? innerWidth : root.clientWidth, H = whole ? innerHeight : root.clientHeight;
    if (!w || !H) { if (!root.isConnected) box.close(); return; }
    if (w === box.w && H === box.h) return;
    const land = w >= H * 1.02, u = clamp(land ? Math.min(H / 390, w / 664) : Math.min(w / 390, H / 690), .7, 1.62);
    Object.assign(box, {w, h: H, u, land});
    el.style.setProperty('--r', u + 'px'); el.style.setProperty('--h', H + 'px');
    el.dataset.way = land ? 'land' : 'port'; el.classList.toggle('slim', land && w / u < 760);        // 작은 전화기를 눕히면 옆이 좁다
    for (const f of onSize) f(box);
  }
  const watch = new ResizeObserver(fit);

  // 키보드: 화살표로 넘기고 Tab 은 이 화면 안에서만 돈다. 게임으로는 새어 나가지 않는다
  function key(e) {
    if (!el.isConnected) return;
    const stop = () => { e.preventDefault(); e.stopImmediatePropagation(); };
    if (e.key === 'Escape') { stop(); if (box.sheet) box.sheet.shut(); else box.onesc?.(); return; }
    if (e.key === 'Tab') {
      stop(); el.classList.add('keys');
      const list = [...(box.sheet || el).querySelectorAll('button,a[href],[tabindex="0"]')].filter(x => !x.disabled && x.offsetParent !== null);
      if (list.length) list[(list.indexOf(document.activeElement) + (e.shiftKey ? -1 : 1) + list.length) % list.length].focus();
      return;
    }
    const on = document.activeElement, press = e.key === 'Enter' || e.key === ' ';
    if (press && on?.tagName === 'BUTTON' && el.contains(on)) { stop(); on.click(); return; }
    if (box.sheet) {                                                           // 쪽지가 열려 있으면 화살표로 쪽지 안의 글을 굴린다. 주소 위에서 누른 Enter 는 브라우저에 맡긴다(주소가 열린다)
      if (e.key === 'Enter' && on?.tagName === 'A' && box.sheet.contains(on)) { e.stopImmediatePropagation(); return; }
      const roll = box.sheet.querySelector('.rec-roll'), step = {ArrowDown: 44, ArrowUp: -44, PageDown: 180, PageUp: -180}[e.key];
      if (roll && step) roll.scrollTop += step * (box.u || 1);
    }
    if (!box.sheet) box.onkey?.(e);
    if (MOVES.includes(e.key)) e.preventDefault();
    e.stopImmediatePropagation();
  }
  addEventListener('keydown', key, true);
  for (const t of QUIET) el.addEventListener(t, e => e.stopPropagation(), {passive: true});
  el.addEventListener('pointerdown', () => { el.classList.remove('keys'); audio.init(); }, true);

  gestures(box);
  if (mind().big) el.classList.add('big');
  if (box.calm) el.classList.add('calm');
  el.style.visibility = 'hidden'; root.append(el); fit(); watch.observe(whole ? document.documentElement : root);
  const refit = () => { for (const f of onSize) f(box); };
  css().then(() => { el.style.visibility = ''; el.focus({preventScroll: true}); refit(); });
  document.fonts.addEventListener?.('loadingdone', refit); onEnd.push(() => document.fonts.removeEventListener?.('loadingdone', refit));      // 늦게 온 글꼴로 글 너비가 달라지면 다시 맞춘다
  return box;
}

// ───────────── 손짓: 가로로 밀면 쪽을 넘기고, 세로로 밀면 긴 글을 움직인다
// 게임 무대가 touch-action:none 이라 브라우저 스크롤을 쓰지 않고 직접 움직인다. 무대가 돌아가 있으면 축도 돌린다.
function gestures(box) {
  const {el} = box;
  let p = null, raf = 0, moved = false, turned = -1e9, gliding = false;      // turned: 빈 곳을 눌러 쪽을 넘긴 때 · gliding: 긴 글이 미끄러지는 중
  const near = (from, sel, room) => { for (let n = from; n && n !== el; n = n.parentElement) if (n.matches?.(sel) && room(n)) return n; return null; };
  el.addEventListener('pointerdown', e => {
    if (e.button > 0 || p?.axis) return;                                       // 쉬고 있는 다른 손가락이 있어도 새로 누른 손가락을 받는다
    const stop = gliding; cancelAnimationFrame(raf); gliding = false; moved = false; turned = -1e9;      // 미끄러지던 글을 손가락으로 세운 것은 '누른 것'으로 치지 않는다(쪽을 넘기지 않는다)
    const y = near(e.target, '.rec-roll', n => n.scrollHeight > n.clientHeight + 1), x = near(e.target, '.rec-side', n => n.scrollWidth > n.clientWidth + 1);
    p = {id: e.pointerId, x: e.clientX, y: e.clientY, axis: '', rollY: y, rollX: x, top: y?.scrollTop, left: x?.scrollLeft, d: 0, v: 0, t: e.timeStamp, stop};
  });
  el.addEventListener('pointermove', e => {
    if (!p || e.pointerId !== p.id) return;
    const X = e.clientX - p.x, Y = e.clientY - p.y, dx = box.rot ? Y : X, dy = box.rot ? -X : Y;
    if (!p.axis) {
      if (Math.hypot(dx, dy) < 8) return;
      p.axis = Math.abs(dx) > Math.abs(dy) ? 'x' : 'y'; moved = true;
      try { el.setPointerCapture(e.pointerId); } catch {}
    }
    const d = p.axis === 'x' ? dx : dy, dt = Math.max(1, e.timeStamp - p.t);
    p.v = p.v * .6 + (d - p.d) / dt * .4; p.d = d; p.t = e.timeStamp;
    if (p.axis === 'y') { if (p.rollY) p.rollY.scrollTop = p.top - dy; }
    else if (p.rollX) p.rollX.scrollLeft = p.left - dx;
    else if (!box.sheet) box.ondrag?.(dx);                                    // 쪽지가 열려 있으면 그 밑의 쪽은 따라 움직이지 않는다
  });
  const up = e => {
    if (!p || e.pointerId !== p.id) return;
    const q = p; p = null;
    if (!q.axis) { if (e.type === 'pointerup' && !q.stop && !box.sheet && !e.target.closest?.('button,a,input,label,[role=slider]')) { turned = performance.now(); box.ontap?.(); } return; }      // 빈 곳을 누르면 다음 쪽
    const roll = q.axis === 'y' ? q.rollY : q.rollX, side = q.axis === 'y' ? 'scrollTop' : 'scrollLeft';
    if (!roll) { if (q.axis === 'x' && !box.sheet) box.ondrop?.(q.d, q.v); return; }
    let v = e.timeStamp - q.t > 90 ? 0 : q.v * 16;
    const glide = () => { v *= .94; if (Math.abs(v) < .3 || !roll.isConnected) { gliding = false; return; } gliding = true; roll[side] -= v; raf = requestAnimationFrame(glide); };
    if (!box.calm) glide();
  };
  el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  // 밀다가 놓은 것은 누른 것으로 치지 않는다. 빈 곳을 눌러 쪽을 넘긴 바로 그 손길이, 새로 온 쪽의 같은 자리에 있는 단추(기억하기·출처)까지 누르는 일도 막는다(손가락으로 누르면 '눌림'이 쪽이 바뀐 뒤에 온다)
  el.addEventListener('click', e => { if (moved || performance.now() - turned < 700) { e.stopPropagation(); e.preventDefault(); moved = false; turned = -1e9; } }, true);      // 한 번만 삼킨다. 새로 누르면(pointerdown) 곧바로 풀리므로 쪽을 넘긴 뒤 얼른 단추를 눌러도 눌린다
}

// ───────────── 자주 쓰는 조각
export function tap(cls, label, fn, more = {}, sound = 'ui_tap') {
  const {kids, ...attrs} = more;
  return h('button', {type: 'button', class: 'rec-btn ' + cls, ...attrs, onclick(e) { if (sound) audio.sfx(sound, {vol: .6}); fn(e); }}, kids ?? label);
}
export function head(box, left, right) {
  const big = tap('quiet', '글자 크게', () => {
    const on = !box.el.classList.contains('big');
    box.big(on); big.setAttribute('aria-pressed', on);
  }, {'aria-pressed': String(box.el.classList.contains('big'))});
  return h('header', {class: 'rec-head'}, h('div', {class: 'rec-crumb'}, left), h('div', {class: 'rec-tools'}, big, right));
}
// 화면 위에 겹쳐 뜨는 쪽지
export function sheet(box, title, kids, kind = '') {
  const was = document.activeElement;
  const shut = () => { if (box.sheet !== s) return; box.sheet = null; s.remove(); was?.focus?.({preventScroll: true}); };
  const close = tap('line', '닫기', shut);
  const s = h('div', {class: 'rec-sheet', role: 'dialog', 'aria-label': title, onclick(e) { if (e.target === s) shut(); }},
    h('div', {class: 'rec-slip' + (kind ? ' ' + kind : '')}, h('h3', {}, title), h('div', {class: 'rec-roll rec-slipin'}, kids), close));
  s.shut = shut; box.sheet?.shut(); box.sheet = s;
  box.el.append(s); close.focus({preventScroll: true});
  return s;
}
