// 화면 도구 모음: 요소 만들기, 단추, 손가락 끌기, 창, 알림, 글자 타자기
import {audio} from '../../shared/audio.js';
export const U = n => `calc(${n}*var(--u))`;
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const lerp = (a, b, t) => a + (b - a) * t;
export const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
export const num = n => Math.round(n).toLocaleString('ko-KR');
export const mmss = s => { s = Math.max(0, Math.ceil(s)); return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0'); };
export const pick = (a, r = Math.random) => a[Math.floor(r() * a.length) % a.length];
export function rng(seed) { let s = seed >>> 0 || 1; return () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
// 조사 붙이기: josa('다리','을','를') → '다리를'
export function josa(w, a, b) { const c = String(w).trim().slice(-1).charCodeAt(0); const has = c >= 0xAC00 && c <= 0xD7A3 ? (c - 0xAC00) % 28 > 0 : /[013678LMNR]$/i.test(w); return w + (has ? a : b); }

// h('div.cls.cls2', {style:{left:U(3)}, onclick}, 자식…)
export function h(sel, props, ...kids) {
  const m = sel.match(/^([a-z0-9]*)(.*)$/i), el = document.createElement(m[1] || 'div');
  for (const p of m[2].match(/[.#][^.#]+/g) || []) p[0] === '.' ? el.classList.add(p.slice(1)) : el.id = p.slice(1);
  if (props && (props.nodeType || typeof props !== 'object' || Array.isArray(props))) { kids.unshift(props); props = null; }
  for (const k in props || {}) {
    const v = props[k]; if (v == null || v === false) continue;
    if (k === 'style') typeof v === 'string' ? el.style.cssText = v : Object.assign(el.style, v);
    else if (k === 'html') el.innerHTML = v; else if (k === 'data') Object.assign(el.dataset, v);
    else if (k === 'aria') el.setAttribute('aria-label', v); else if (k.startsWith('on')) el.addEventListener(k.slice(2), v); else if (k in el) el[k] = v; else el.setAttribute(k, v);
  }
  add(el, kids); return el;
}
export function add(el, kids) { for (const c of [].concat(kids)) { if (c == null || c === false) continue; if (Array.isArray(c)) add(el, c); else el.append(c.nodeType ? c : String(c)); } return el; }
export const clear = el => { while (el.firstChild) el.firstChild.remove(); return el; };
// 바뀐 때만 쓴다(전투 화면처럼 자주 부르는 곳)
export function setText(el, t) { t = String(t); if (el._t !== t) { el._t = t; el.textContent = t; } }
export function setCls(el, c, on) { on = !!on; if (el['_c' + c] !== on) { el['_c' + c] = on; el.classList.toggle(c, on); } }
export function setStyle(el, k, v) { if (el['_s' + k] !== v) { el['_s' + k] = v; el.style.setProperty(k, v); } }
export function setBar(i, f) { f = Math.round(clamp(f, 0, 1) * 200) / 200; if (i._f !== f) { i._f = f; i.style.transform = `scaleX(${f})`; } }

// 누르기: 눌림 모양과 소리, 끌고 난 뒤의 헛누름 막기
let swallow = 0, fresh = 0;
export const swallowTap = () => { swallow = performance.now() + 120; };
// 묻는 창이 막 떴을 때: 그보다 먼저, 또는 뜬 지 0.3초 안에 닿은 손가락은 받지 않는다. 빨리 두 번 누르거나 화면이 잠깐 멎은 사이에 누른 것이, 보지도 못한 물음에 답하지 않게
const freshAsk = () => { fresh = performance.now() + 300; };
export function tap(el, fn, {sfx = 'ui_tap', hold, vol = .7} = {}) {
  let timer = 0, held = false;
  const up = () => { el.classList.remove('down'); clearTimeout(timer); };
  el.addEventListener('pointerdown', e => { if (e.button > 0) return; held = false; el.classList.add('down'); if (hold) timer = setTimeout(() => { held = true; up(); hold(e); }, 420); });
  for (const t of ['pointerup', 'pointerleave', 'pointercancel']) el.addEventListener(t, up);
  el.addEventListener('click', e => { e.stopPropagation(); up(); if (held || performance.now() < swallow || e.timeStamp < fresh && performance.now() < fresh + 3000) return; audio.init(); if (el.classList.contains('off')) { audio.sfx('ui_deny'); if (el._why) toast(el._why); return; } if (sfx) audio.sfx(sfx, {vol}); fn(e); });
  return el;
}
export function btn(label, kind, fn, opt = {}) {           // btn('출격','red big',fn,{icon,sfx,aria})
  const el = h('button.bt', {type: 'button', aria: opt.aria || (typeof label === 'string' ? label : '')}, opt.icon ? icon(opt.icon, opt.isize || 18) : null, label == null ? null : h('span', label)); if (label == null && opt.icon) el.classList.add('ico');
  for (const c of (kind || '').split(' ')) if (c) el.classList.add(c); return tap(el, fn, opt);
}

// 무대 좌표로 끌기(돌아간 화면에서도 맞다). on = {start(p,e), move(p,d,e), end(p,moved,e)}
let stage = null; export const setStage = s => { stage = s; };
export const local = e => stage.toLocal(e.clientX, e.clientY);
export function drag(el, on, {slop = 5} = {}) {
  let id = null, a = null, moved = false, last = null;
  el.addEventListener('pointerdown', e => { if (id !== null || e.button > 0) return; const p = local(e); if (on.can && !on.can(p, e)) return; id = e.pointerId; a = last = p; moved = false; on.start?.(p, e); });
  const mv = e => { if (e.pointerId !== id) return; const p = local(e); if (!moved && Math.hypot(p.x - a.x, p.y - a.y) < slop * stage.u) return; if (!moved) { moved = true; try { el.setPointerCapture(id); } catch {} on.begin?.(a, e); } on.move?.(p, {x: p.x - last.x, y: p.y - last.y, tx: p.x - a.x, ty: p.y - a.y}, e); last = p; };
  const up = e => { if (e.pointerId !== id) return; id = null; if (moved) swallowTap(); on.end?.(local(e), moved, e); };
  el.addEventListener('pointermove', mv); el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); return el;
}
// 끌어서 넘기기(관성). 바깥 상자 > .in
export function scroller(outer, inner, {axis = 'y', bar = true} = {}) {
  const Y = axis === 'y'; outer.classList.add('scrolly'); inner.classList.add('in'); if (!inner.parentNode) outer.append(inner);
  const sb = bar && Y ? h('div.sbar', h('i')) : null; if (sb) outer.append(sb);
  const s = {pos: 0, v: 0, max: 0, raf: 0, to(p, anim) { s.v = 0; s.measure(); p = clamp(p, 0, s.max); if (!anim) { s.pos = p; draw(); return; } const a = s.pos, t0 = performance.now(); cancelAnimationFrame(s.raf); const f = t => { const k = Math.min(1, (t - t0) / 260); s.pos = lerp(a, p, 1 - Math.pow(1 - k, 3)); draw(); if (k < 1) s.raf = requestAnimationFrame(f); }; s.raf = requestAnimationFrame(f); },
    measure() { s.max = Math.max(0, Y ? inner.scrollHeight - outer.clientHeight : inner.scrollWidth - outer.clientWidth); if (s.pos > s.max) { s.pos = s.max; draw(); } else if (sb) draw(); }, show(el, m = 8) { s.measure(); const a = Y ? el.offsetTop : el.offsetLeft, b = a + (Y ? el.offsetHeight : el.offsetWidth), H = Y ? outer.clientHeight : outer.clientWidth; if (a - m < s.pos) s.to(a - m, true); else if (b + m > s.pos + H) s.to(b + m - H, true); }};
  const draw = () => { inner.style.transform = Y ? `translate3d(0,${-s.pos}px,0)` : `translate3d(${-s.pos}px,0,0)`; if (sb) { const H = outer.clientHeight, k = s.max > 1; sb.style.display = k ? '' : 'none'; if (k) { const t = sb.clientHeight, b = Math.max(14, t * H / (H + s.max)); sb.firstChild.style.height = b + 'px'; sb.firstChild.style.transform = `translateY(${(t - b) * s.pos / s.max}px)`; } } if (Y) setCls(outer, 'more', s.max - s.pos > 3); s.onscroll?.(s.pos); };
  const glide = () => { s.v *= .94; if (Math.abs(s.v) < .15) return; s.pos = clamp(s.pos + s.v, 0, s.max); draw(); if (s.pos > 0 && s.pos < s.max) s.raf = requestAnimationFrame(glide); };
  drag(outer, {start() { cancelAnimationFrame(s.raf); s.measure(); s.v = 0; }, can: (p, e) => !e.target.closest?.('[data-nodrag]'), move(p, d) { const k = Y ? d.y : d.x; s.pos = clamp(s.pos - k, 0, s.max); s.v = s.v * .5 - k * .5; draw(); }, end(p, m) { if (m) s.raf = requestAnimationFrame(glide); }});
  outer.addEventListener('wheel', e => { e.preventDefault(); s.measure(); s.pos = clamp(s.pos + (Math.abs(e.deltaY) > Math.abs(e.deltaX) ? e.deltaY : e.deltaX), 0, s.max); draw(); }, {passive: false});
  outer._s = s; setTimeout(() => s.measure(), 30); return s;
}

// 도트 그림 아이콘: 아틀라스에 있으면 그것, 없으면 작은 글리프(glyph.js)
let iconFn = null; export const setIcon = f => { iconFn = f; };
export function icon(id, size = 20) { const el = h('i.ic', {style: {width: U(size), height: U(size)}}); iconFn?.(el, id, size); el.dataset.ic = id; return el; }

// 알림과 창
let layer = null, toasts = null; export function setLayer(el) { layer = el; toasts = h('div.toasts'); el.append(toasts); }
export function toast(text, kind) { if (!toasts) return; while (toasts.children.length > 2) toasts.firstChild.remove(); const t = h('div.toast.pn-dark', {class: ''}, text); const long = String(text).length > 32; t.className = 'toast pn-dark ol ' + (kind || '') + (long ? ' long' : ''); toasts.append(t); setTimeout(() => t.remove(), long ? 3800 : 2400); }
// 열려 있는 창(맨 위가 마지막). Esc 는 맨 위 창에만 듣는다: esc 를 주지 않으면 바깥을 눌러 닫을 수 있는 창만 닫힌다
const stack = []; export const topModal = () => { while (stack.length && !stack[stack.length - 1].v.isConnected) stack.pop(); return stack[stack.length - 1]; };
export function modal(build, {cls = 'pn-canvas', dismiss = true, esc} = {}) {
  const v = h('div.veil'), m = h('div.modal.' + cls.split(' ').join('.')); const close = () => { v.remove(); m._closed?.(); }; add(m, build(close)); v.append(m); layer.append(v); stack.push({v, m, esc: esc || (dismiss ? () => { audio.sfx('ui_back'); close(); } : null)});
  v.addEventListener('pointerdown', e => e.stopPropagation()); v.addEventListener('click', e => { if (e.target === v && dismiss) { audio.sfx('ui_back'); close(); } }); audio.sfx('ui_open', {vol: .6}); return {close, el: m};
}
export const confirmBox = (title, text, yes, no = '아니요') => new Promise(ok => { const M = modal(close => [h('div.h2', {style: {fontSize: U(18), marginBottom: U(6)}}, title), h('div', {style: {maxWidth: U(330), lineHeight: 1.55, textWrap: 'pretty'}}, text), h('div.row', {style: {gap: U(8), justifyContent: 'flex-end', marginTop: U(12)}}, btn(no, 'steel', () => { close(); ok(false); }, {sfx: 'ui_back'}), btn(yes, 'red', () => { close(); ok(true); }, {sfx: 'ui_confirm'}))], {dismiss: false, esc: () => { audio.sfx('ui_back'); M.close(); ok(false); }}); M.el.style.padding = U(8); freshAsk(); });

// 타자기 글: el 에 한 글자씩. skip() 하면 한꺼번에 보인다. marks: [['초록 막대', 'mg'], …] 그 말만 따로 꾸민다(차례대로)
export function typer(el, text, {cps = 34, sound = 'typewriter', done, marks = []} = {}) {
  const chars = [...text], P = []; let i = 0, acc = 0, fin = false, n0 = 0; el.textContent = '';
  const part = (s, cls) => { if (!s) return; const a = document.createTextNode(''), r = h('span', {style: {opacity: 0}}), b = cls ? h('b.' + cls) : el, c = [...s]; b.append(a, r); if (cls) el.append(b); P.push({a, r, c, n0, b: cls && b}); n0 += c.length; };
  let left = text; for (const [w, cls] of marks) { const k = left.indexOf(w); if (k < 0) continue; part(left.slice(0, k)); part(w, cls); left = left.slice(k + w.length); } part(left);
  const put = () => { for (const p of P) { const n = Math.max(0, Math.min(p.c.length, i - p.n0)); p.a.data = p.c.slice(0, n).join(''); p.r.textContent = p.c.slice(n).join(''); p.b && p.b.classList.toggle('on', n > 0); } }; put();
  return {get done() { return fin; }, step(dt) { if (fin) return; acc += dt * cps; let n = 0; while (acc >= 1 && i < chars.length) { acc--; i++; n++; if (/[.?!…,]/.test(chars[i - 1])) acc -= chars[i - 1] === ',' ? 4 : 8; } if (n) { put(); if (sound && i % 2 === 0) audio.sfx(sound, {vol: .12, rate: 1.4}); } if (i >= chars.length) { fin = true; done?.(); } }, skip() { if (!fin) { i = chars.length; put(); fin = true; done?.(); } }};
}
export {audio};
