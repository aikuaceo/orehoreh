// 기록 책의 손길(shared/record_ui.js 의 gestures)을 브라우저 없이 여덟 가지로 돌려 본다: node test/rec_gest.mjs shared/record_ui.js
//   바른 값: 1 → ontap 1, 뒤따르는 눌림 0 · 2, 3 → 단추 눌림 1 · 4 → 1 그리고 0 · 5 → ontap 0, 눌림 1 · 6 → ontap 0, 멈춤 true, 다음 누름 1 · 7 → ontap 1, 남은 것 0 · 8 → ontap 0, 눌림 0
//   (진짜 손가락으로는 test/rec_ghost.mjs)
import fs from 'node:fs';
const file = process.argv[2];
const src = fs.readFileSync(file, 'utf8');
const a = src.indexOf('function gestures(box) {'), b = src.indexOf('export function tap(');
let q = new Map(), id = 0;
globalThis.requestAnimationFrame = f => { q.set(++id, f); return id; };
globalThis.cancelAnimationFrame = i => { q.delete(i); };
const frames = n => { for (let k = 0; k < n; k++) { const cur = q; q = new Map(); for (const [i, f] of cur) f(); } };
let NOW = 0; const realNow = performance.now.bind(performance); performance.now = () => NOW;
const gestures = new Function(src.slice(a, b) + '\nreturn gestures;')();
class N { constructor(tag, cls, parent) { this.tag = tag; this.cls = cls.split(' ').filter(Boolean); this.parentElement = parent || null; this.scrollTop = 0; this.scrollLeft = 0; this.scrollHeight = 0; this.clientHeight = 0; this.scrollWidth = 0; this.clientWidth = 0; this.isConnected = true; this.L = []; }
  one(s) { s = s.trim(); if (s.startsWith('.')) return this.cls.includes(s.slice(1)); if (s.startsWith('[')) return false; return this.tag === s; }
  matches(sel) { return sel.split(',').some(s => this.one(s)); } closest(sel) { for (let n = this; n; n = n.parentElement) if (n.matches(sel)) return n; return null; }
  addEventListener(t, f, cap) { this.L.push({t, f, cap: cap === true || !!cap?.capture}); } setPointerCapture() {} }
function world() { q = new Map(); const el = new N('section', 'rec'), page = new N('article', 'rec-pg rec-roll long', el); page.scrollHeight = 3000; page.clientHeight = 600; const text = new N('p', 'rec-deed', page), btn = new N('button', 'rec-btn keep', page), taps = [];
  const box = {el, rot: false, calm: false, sheet: null, ontap: () => taps.push(1), ondrag() {}, ondrop() {}}; gestures(box);
  const fire = (type, target, o = {}) => { NOW = o.timeStamp ?? NOW; const e = {type, target, button: 0, pointerId: 1, clientX: 0, clientY: 0, timeStamp: NOW, stopped: false, stopPropagation() { this.stopped = true; }, preventDefault() {}, ...o}; let hit = 0;
    for (const l of el.L) if (l.t === type && l.cap && !e.stopped) l.f(e); if (!e.stopped) hit = 1; for (const l of el.L) if (l.t === type && !l.cap && !e.stopped) l.f(e); return hit; };
  return {el, page, text, btn, box, taps, fire}; }
const tapOn = (w, target, t, id = 1) => { w.fire('pointerdown', target, {clientX: 100, clientY: 300, timeStamp: t, pointerId: id}); w.fire('pointerup', target, {clientX: 100, clientY: 300, timeStamp: t + 70, pointerId: id}); };
let w;
w = world(); tapOn(w, w.text, 1000); console.log('1 blank tap: ontap', w.taps.length, '| click that follows 6ms later reaches a button of the new page:', w.fire('click', w.btn, {timeStamp: 1076}));
w = world(); tapOn(w, w.text, 1000); w.fire('click', w.text, {timeStamp: 1076}); tapOn(w, w.btn, 1300); console.log('2 blank tap, then a real tap on a button 0.3s later: ontap', w.taps.length, '| button click delivered:', w.fire('click', w.btn, {timeStamp: 1376}));
w = world(); tapOn(w, w.text, 1000); /* no click (second finger while another rests) */ tapOn(w, w.btn, 1200); console.log('3 blank tap without click, then button tap 0.2s later: button click delivered:', w.fire('click', w.btn, {timeStamp: 1276}));
w = world(); tapOn(w, w.text, 1000); console.log('4 blank tap without click, keyboard click 2s later delivered:', w.fire('click', w.btn, {timeStamp: 3000}), '| 0.3s later (swallowed once):', (tapOn(w, w.text, 5000), w.fire('click', w.btn, {timeStamp: 5300})));
w = world(); tapOn(w, w.btn, 1000); console.log('5 button tap: ontap', w.taps.length, '| click delivered:', w.fire('click', w.btn, {timeStamp: 1076}));
w = world(); w.fire('pointerdown', w.text, {clientX: 100, clientY: 400, timeStamp: 1000}); for (let k = 1; k <= 6; k++) w.fire('pointermove', w.text, {clientX: 100, clientY: 400 - k * 20, timeStamp: 1000 + k * 16}); w.fire('pointerup', w.text, {clientX: 100, clientY: 280, timeStamp: 1100}); frames(10);
tapOn(w, w.text, 1300); const s1 = w.page.scrollTop; frames(5); console.log('6 flick, glide 10 frames, touch to stop: ontap', w.taps.length, '| glide stopped:', w.page.scrollTop === s1, '| next tap turns: ', (tapOn(w, w.text, 2500), w.taps.length));
w = world(); w.fire('pointerdown', w.text, {clientX: 100, clientY: 400, timeStamp: 1000}); for (let k = 1; k <= 6; k++) w.fire('pointermove', w.text, {clientX: 100, clientY: 400 - k * 20, timeStamp: 1000 + k * 16}); w.fire('pointerup', w.text, {clientX: 100, clientY: 280, timeStamp: 1100}); frames(200);
tapOn(w, w.text, 6000); console.log('7 flick, glide ran out by itself, then tap: ontap', w.taps.length, '| frames left queued:', q.size);
w = world(); w.fire('pointerdown', w.text, {clientX: 100, clientY: 400, timeStamp: 1000}); for (let k = 1; k <= 6; k++) w.fire('pointermove', w.text, {clientX: 100, clientY: 400 - k * 10, timeStamp: 1000 + k * 16}); w.fire('pointerup', w.text, {clientX: 100, clientY: 340, timeStamp: 1100});
console.log('8 drag then lift: ontap', w.taps.length, '| click delivered:', w.fire('click', w.text, {timeStamp: 1101}));
