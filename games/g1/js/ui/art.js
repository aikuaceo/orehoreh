// 그림 다리: 아틀라스(병사·소품)와 큰 상반신 그림을 화면 요소에 붙여 준다.
import {CPU_PAGES} from '../atlas.js';
import {BSHEET, GLYPH, SHEET, glyph} from './glyph.js';
import {LEADERS} from '../data/roster.js';
import {FACE_COLS, FACE_ROWS} from './faces.js';
const FACES = new URL('../../css/tex/faces.png', import.meta.url).href, SOFT = [0, 2, 4, 5, 6, 7, 9, 11];
// 병사마다 늘 같은 얼굴: 이름표(uid)로 열두 얼굴 가운데 하나를 고른다
const faceOf = (uid, id) => { let n = 7; for (const c of String(uid)) n = (n * 33 + c.charCodeAt(0)) >>> 0; n = (n ^ (n >>> 9)) >>> 0; return /nurse/.test(id) ? SOFT[n % 8] : n % 12; };
const BIG = /^(sk_|m_|eq_|res_|st_|stat_|w_)/;
const SAME = {t_student: 't_other', t_porter: 'supply', diff: 'target', autoSkill: 'autoskill', skipSeen: 'book'};      // 기호 그림이 없는 이름은 뜻이 같은 기호로(없으면 마구잡이 네모 무늬가 나온다)
export class Art {
  constructor(A) { this.A = A; this.still = new Map(); this.held = new Map(); }
  // 병사 초상(32x32)
  portrait(el, id, uid) {
    const r = uid ? FACE_ROWS.indexOf(id) : -1, v = r < 0 ? 0 : faceOf(uid, id);
    if (v) { Object.assign(el.style, {backgroundImage: `url(${FACES})`, backgroundRepeat: 'no-repeat', imageRendering: 'pixelated', backgroundSize: `${FACE_COLS * 100}% ${FACE_ROWS.length * 100}%`, backgroundPosition: `${(v - 1) / (FACE_COLS - 1) * 100}% ${r / (FACE_ROWS.length - 1) * 100}%`}); return el; }
    const c = this.A?.portraitCSS?.(id); if (c) Object.assign(el.style, c); else this.stillCSS(el, id); return el;
  }
  // 전신 한 장면을 배경 그림으로(작은 캔버스에 한 번 그려 둔다)
  stillURL(id, anim = 'idle', d = 1, t = 0, pad = 0) {
    const k = [id, anim, d, t].join(); if (this.still.has(k)) return this.still.get(k); const A = this.A; if (!A) return ''; const ready = A.ready ? A.ready(id) : true;
    const s = A.unit(id, anim, d, t), c = document.createElement('canvas'); c.width = 64; c.height = 64; const g = c.getContext('2d', {willReadFrequently: CPU_PAGES}); g.imageSmoothingEnabled = false; A.draw(g, s, 32, 56, 1); const u = c.toDataURL(); if (ready) this.still.set(k, u); return u;
  }
  unitStill(el, id, anim = 'idle', d = 1) { const set = () => { el.style.backgroundImage = `url(${this.stillURL(id, anim, d)})`; el.style.backgroundSize = '100% 100%'; }; set(); this.A?.add?.({units: [id]}).then(() => { this.still.delete([id, anim, d, 0].join()); set(); }).catch(() => {}); return el; }
  // 탈것 한 장면(도감). 칸에 맞게 줄여 가운데에
  vehStill(el, id, ang = .5) {
    const set = () => { const k = 'v' + id + ang; let u = this.still.get(k); if (!u) { const A = this.A; if (!A) return; const L = ['hull', 'turret'].map(p => A.vehicle(id, p, ang)).filter(Boolean); if (!L.length) return; const s = L[0], S = Math.max(s.w, s.h, 40) + 6, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', {willReadFrequently: CPU_PAGES}); g.imageSmoothingEnabled = false; const ox = Math.round(S / 2 - s.w / 2 + (s.flip ? s.w - s.ax : s.ax)), oy = Math.round(S / 2 - s.h / 2 + s.ay); /* 반 칸에 걸리면 점 한 줄이 밀린다 */ for (const q of L) A.draw(g, q, ox, oy, 1); u = c.toDataURL(); if (!A.ready || A.ready(id)) this.still.set(k, u); } el.style.backgroundImage = `url(${u})`; el.style.backgroundSize = 'contain'; el.style.backgroundPosition = '50% 60%'; el.style.backgroundRepeat = 'no-repeat'; };
    set(); this.A?.add?.({vehicles: [id]}).then(() => { this.still.delete('v' + id + ang); set(); }).catch(() => {}); return el;
  }
  // 얼굴 둘레만 크게(큰 상반신이 없는 사람)
  headStill(el, id, d = 1) { const set = () => { el.style.backgroundImage = `url(${this.stillURL(id, 'idle', d)})`; el.style.backgroundSize = '200% 200%'; el.style.backgroundPosition = '50% 34%'; el.style.backgroundRepeat = 'no-repeat'; }; set(); this.A?.add?.({units: [id]}).then(() => { this.still.delete([id, 'idle', d, 0].join()); set(); }).catch(() => {}); return el; }
  stillCSS(el, id) { return this.unitStill(el, id); }
  // 큰 자리(26u 이상)의 기술·전투 방식·장비·자원은 g1world 의 48x48 그림을, 작은 자리는 24x24 기호를 쓴다
  icon(el, id, size = 20) { id = SAME[id] || id; if (size >= 26 && BIG.test(id) && this.A?.index?.icons?.[id]) { Object.assign(el.style, this.A.iconCSS(id)); el.classList.add('pic48'); return true; } if (glyph(el, id)) return true; const c = this.A?.iconCSS?.(id); if (c) { Object.assign(el.style, c); return true; } return glyph(el, 'unknown'); }
  // 큰 상반신: g1soldiers 가 만든 assets/units/bust/index.json (칸 128x128, 표정 normal tense smile sad)
  async loadBusts() { const base = new URL('../../assets/', import.meta.url).href; try { const r = await fetch(base + 'units/bust/index.json'); this.B = r.ok ? await r.json() : {}; } catch { this.B = {}; } this.bustBase = base; for (const b of Object.values(this.B)) if (b?.png) { const i = this.hold(base + b.png), set = () => { b.w = i.naturalWidth; b.h = i.naturalHeight; b.ok = true; }; if (i.complete && i.naturalWidth) set(); else i.addEventListener('load', set, {once: true}); }
    for (const u of [FACES, SHEET, BSHEET]) this.hold(u); for (const k of ['icons', 'portraits']) for (const d of Object.values(this.A?.index?.[k] || {})) if (d?.png) this.hold(base + d.png); return this.B; }
  // 쓰는 칸이 모두 없어지면 브라우저가 그림을 버렸다가 다음 싸움에서 '새 그림'으로 여겨 다시 풀고, 푼 것이 싸움마다 쌓인다. 한 장씩 쥐고 있으면 푼 것을 그대로 다시 쓴다
  hold(u) { let i = this.held.get(u); if (!i) { i = new Image(); i.src = u; this.held.set(u, i); } return i; }
  hasBust(id) { return !!(id && this.B?.[id]?.png); }
  crop(el, id, mood, [x, y, w, h], side) { const b = this.B?.[id]; if (!b?.png) return false; const M = side === 'R' && b.right || b.moods, m = M?.[mood] || M?.normal || Object.values(M || {})[0] || [0, 0, 128, 128], set = () => { const W = b.w || Math.max(...Object.values(b.moods).map(r => r[0] + r[2])), H = b.h || Math.max(...Object.values(b.moods).map(r => r[1] + r[3])); el.style.backgroundImage = `url(${this.bustBase + b.png})`; el.style.backgroundSize = `${W / w * 100}% ${H / h * 100}%`; el.style.backgroundPosition = `${W > w ? (m[0] + x) / (W - w) * 100 : 0}% ${H > h ? (m[1] + y) / (H - h) * 100 : 0}%`; el.style.backgroundRepeat = 'no-repeat'; }; set(); return true; }
  bust(el, id, mood = 'normal', winter, side) { return this.crop(el, winter && this.B?.[id + '_w'] ? id + '_w' : id, mood, [0, 0, 128, 128], side); }
  // 작은 칸에 얼굴만
  bustSmall(el, L) { let id = L.uid || L.id; if (/^(rokw_|porterw)/.test(L.art || '') && this.B?.[id + '_w']?.png) id += '_w'; const f = this.B?.[id]?.face || [30, 14, 68, 68]; if (this.crop(el, id, 'normal', f)) return el; return this.portrait(el, L.portrait || LEADERS.find(l => l.id === id)?.art || 'rok_officer'); }
}
