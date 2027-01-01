// 방어선 — 그림 창고(아틀라스)
// 병사·탈것·소품·효과 그림을 불러와 빈 테두리를 잘라 내고 2048x2048 쪽(page) 몇 장에 모아 담는다.
// 게임 쪽에서는 이름과 방향, 시간만 말하면 스프라이트를 받는다. 파일이 없으면 임시 그림을 만들어 쓰므로 멈추지 않는다.
//
//   import {loadAtlas, dir8, createGround} from './atlas.js';
//   const A = await loadAtlas({units:['rok_rifle'], vehicles:['t34'], props:'all', fx:'all'});
//   const s = A.unit('rok_rifle','walk',dir8(Math.atan2(vy,vx)),t);
//   스프라이트 = {tex, u0,v0,u1,v1, w,h, ax,ay, flip, done}   ← 미리 만들어 둔 객체를 돌려준다. 값을 고치지 말 것.
//     tex : 쪽 객체 {index, canvas, w, h}. 텍스처 배열을 쓰면 layer = tex.index
//     w,h : 픽셀 크기,  ax,ay : 그림 왼쪽 위에서 기준점(발바닥)까지
//     flip: true 면 좌우를 뒤집는다. 왼쪽 x = X-(w-ax) 이고 u0,u1 을 바꿔 쓴다. false 면 왼쪽 x = X-ax. 위쪽 y 는 언제나 Y-ay
//   WebGL2 : const tex = A.glArray(gl);  → TEXTURE_2D_ARRAY(NEAREST, 색에 알파가 곱해진 상태). 매 프레임 불러도 된다.
//   2D     : A.draw(ctx, s, x, y, scale)
//   화면 UI: Object.assign(el.style, A.iconCSS('shield'));   배경 위치가 % 라서 요소 크기는 마음대로 정해도 된다.

const BASE = new URL('../assets/', import.meta.url);
export const PAGE = 2048;                                   // 쪽 한 변(휴대폰 WebGL2 최소 보장 크기)
const PAD = 1;                                              // 그림 사이 빈칸
const TAU = Math.PI * 2;

export {createGround} from '../assets/ground/paint.js';
import {Normals, toIndex} from './render/normals.js'; /* depth */

// 화면 각도(라디안, 0=동쪽, + 는 시계 방향, y 아래가 +) → 방향 번호 0 S,1 SE,2 E,3 NE,4 N,5 NW,6 W,7 SW
export const dir8 = a => ((2 - Math.round(a / (Math.PI / 4))) % 8 + 8) % 8;
export const DIR = {S: 0, SE: 1, E: 2, NE: 3, N: 4, NW: 5, W: 6, SW: 7};

// 어떤 동작 그림이 없을 때 대신 쓸 동작
const FALLBACK = {run: 'walk', walk: 'idle', aim: 'idle', fire: 'aim', reload: 'aim', crouch: 'aim', crouchfire: 'fire', melee: 'fire',
  throw: 'melee', hit: 'idle', air: 'hit', fall: 'hit', down: 'fall', getup: 'crouch', dig: 'crouch', heal: 'crouch', blow: 'idle', cheer: 'idle', salute: 'idle'};

const canvasOf = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
// 쪽을 이쪽(셈틀) 메모리에 두는 것은 크롬 계열, 곧 안드로이드의 앱 화면과 브라우저에서만 한다. 아이폰은 그림을 맡는 과정이 따로 있어서, 거기 풀어 둔 그림판에서 이쪽에 있는 쪽으로 한 칸을 자를 때마다
// 판을 통째로 읽어 온다. 전투마다 만 칸 안팎을 자르므로 전투를 여는 데 세 배가 걸렸다(모의 기계에서 5~10초이던 것이 14~27초)
export const CPU_PAGES = /Chrome\//.test(globalThis.navigator?.userAgent || '');
const ctxOf = (c, read) => { const x = c.getContext('2d', read ? {willReadFrequently: true} : undefined); x.imageSmoothingEnabled = false; return x; };

const jsonCache = new Map(), blobCache = new Map();
function getJSON(path) {                                    // 목록이 없으면 빈 목록
  if (!jsonCache.has(path)) jsonCache.set(path, fetch(new URL(path, BASE)).then(r => { if (r.ok) return r.json(); if (r.status !== 404) jsonCache.delete(path); return null; }).catch(() => { jsonCache.delete(path); return null; }));   // 없는 파일만 기억하고, 끊겨서 못 받은 것은 다음에 다시 받는다
  return jsonCache.get(path);
}
// 푼 그림은 크다(모음 한 장 20MB 안팎). 압축된 파일만 갖고 있다가 한꺼번에 셋까지만 풀고, 잘라 담으면 바로 놓아 준다(휴대폰 메모리).
const gate = {n: 0, q: []}, enter = () => gate.n < 3 ? void gate.n++ : new Promise(r => gate.q.push(r)), leave = () => { const r = gate.q.shift(); if (r) r(); else gate.n--; };
const free = img => { if (img) { img.close?.(); leave(); } };
function getBlob(path) {                                    // 줄이 잠깐 끊기면 두 번 더 해 본다
  if (!blobCache.has(path)) blobCache.set(path, (async () => {
    for (let i = 0; i < 3; i++) { try { const r = await fetch(new URL(path, BASE)); if (r.ok) return await r.blob(); if (r.status === 404) return null; } catch {} await new Promise(r => setTimeout(r, 300 * (i + 1))); }
    blobCache.delete(path); return null;
  })());
  return blobCache.get(path);
}
// 투명도를 곱한 채로 푼다('none' 으로 하지 말 것). 곱하지 않은 그림에서 조각을 잘라 그리면, 옛 안드로이드의 웹 화면(133판에서 확인)은 조각 하나마다 그림 전체를 새로 바꾸어 그래픽 쪽에 다시 넘긴다:
// 첫 화면을 여는 몇 초 사이에 15MB 짜리가 수백 장 쌓여 메모리 6GB 전화기 모양의 시험기도 바닥났다. 그려진 결과는 점 하나까지 같다
// 아이폰은 그림을 맡는 과정이 새로 켜지는 사이에는 풀지도 읽지도 자르지도 못한다(InvalidStateError): 잠깐 뒤에 다시 한다. 6초가 넘으면 그만둔다
const nap = () => new Promise(r => setTimeout(r, 700));
const again = async fn => { const t0 = performance.now(); for (;;) try { return await fn(); } catch (e) { if (e?.name !== 'InvalidStateError' || performance.now() - t0 > 6000) throw e; await nap(); } };
async function getImage(path, n = 0) {                      // 실패하면 null. 다 쓴 다음에는 꼭 free(img)
  const b = await getBlob(path); if (!b) return null; await enter();
  try { return await createImageBitmap(b, {premultiplyAlpha: 'premultiply', colorSpaceConversion: 'none'}); } catch { try { return await createImageBitmap(b); } catch { leave(); } }
  if (n > 4) return null; await nap(); return getImage(path, n + 1);
}

// ───────────────────────── 쪽 채우기: 높이가 비슷한 그림끼리 한 줄(선반)에 놓는다
// 안드로이드에서는 쪽을 셈틀 메모리에 둔다(CPU_PAGES). 그래픽 쪽에 두면 15~28MB 짜리 그림판을 장마다 통째로 올려야 하고, 싸움 화면에 쓸 때는 쪽을 다시 읽어 내렸다가 또 올린다:
// 안드로이드에서 나르는 그릇만 330MB 가 되고, 전투를 여는 동안 한 번에 100ms 넘게 멎었다. 그래픽을 맡는 과정이 죽어도 여기 담은 그림은 남는다
class Packer {
  constructor(back) { this.pages = []; this.shelves = []; this.back = back; }
  newPage() {
    const canvas = canvasOf(PAGE, PAGE), p = {index: this.pages.length, canvas, ctx: ctxOf(canvas, CPU_PAGES), w: PAGE, h: PAGE, version: 0, top: 0};
    canvas.addEventListener?.('contextrestored', () => this.back?.()); this.pages.push(p); return p;
  }
  place(w, h) {
    w += PAD; h += PAD; let best = null;
    for (const s of this.shelves) if (s.h >= h && s.h <= h * 1.35 + 4 && s.x + w <= PAGE && (!best || s.h < best.h)) best = s;
    if (!best) {
      const sh = Math.min(PAGE, h <= 8 ? h : Math.ceil(h / 4) * 4);
      let p = this.pages.find(q => q.top + sh <= PAGE) || this.newPage();
      if (p.top + sh > PAGE) p = this.newPage();
      best = {p, y: p.top, h: sh, x: 0}; p.top += sh; this.shelves.push(best);
    }
    const r = {page: best.p, x: best.x, y: best.y}; best.x += w; best.p.version++; return r;
  }
}

// 알파가 있는 부분만 남기는 네모
function trimBox(u32, stride, x, y, w, h) {
  let x0 = w, x1 = -1, y0 = -1, y1 = -1;
  for (let j = 0; j < h; j++) {
    const o = (y + j) * stride + x; let hit = false;
    for (let i = 0; i < x0; i++) if (u32[o + i] >>> 24) { x0 = i; hit = true; break; }
    for (let i = w - 1; i > x1; i--) if (u32[o + i] >>> 24) { x1 = i; hit = true; break; }
    if (!hit && x1 >= x0) for (let i = x0; i <= x1; i++) if (u32[o + i] >>> 24) { hit = true; break; }
    if (hit) { if (y0 < 0) y0 = j; y1 = j; }
  }
  return x1 < 0 ? null : [x0, y0, x1 - x0 + 1, y1 - y0 + 1];
}

export class Atlas {
  constructor() {
    this.packer = new Packer(() => this.refill()); this.missing = new Set();
    this._units = new Map(); this._veh = new Map(); this._props = new Map(); this._fx = new Map(); this._variant = ''; this._vmap = new Map();
    this.index = {units: {}, vehicles: {}, props: {}, fx: {}, portraits: {}, icons: {}, map: {}, ground: {}};
    this._gl = null; this._loading = new Map(); this._wait = new Map(); this._own = null;
    this.cuts = new Map(); this._nrm = null; /* depth: 그림 장 → [장 안의 x,y,w,h, 쪽, 쪽 안의 x,y] … (법선 장을 같은 자리에 담으려고) */
  }
  get pages() { return this.packer.pages; }
  // 새 전투를 열기 직전에 부른다: 지난 전투들의 그림이 쌓이지 않게 창고를 비운다(한 쪽이 24MB. 비우지 않으면 전투를 옮길 때마다 늘어난다).
  // 이번 전투에 쓸 것이 이미 다 있으면(다시 싸우기) 그대로 둔다. 다만 도감을 돌아본 뒤처럼 열 쪽이 넘게 쌓였으면 비운다(전투 하나는 많아야 일곱 쪽). 잘라 담은 그림을 들고 있는 화면이 없을 때만 부른다
  renew(want, keep = 3) {
    if (!this.gone(1) && (this.pages.length <= keep || this.pages.length < 10 && want && want.units.every(k => this._units.has(k)) && want.vehicles.every(k => this._veh.has(k)) && want.props.every(k => this._props.has(k)))) return false;
    const G = this._gl; if (G && !G.gl.isContextLost()) G.gl.deleteTexture(G.tex); this._nrm?.drop(); for (const p of this.pages) p.canvas.width = p.canvas.height = 1;
    this.packer = new Packer(() => this.refill()); this._gl = this._nrm = this._empty = this._own = null; for (const m of [this._units, this._veh, this._props, this._fx, this._loading, this._wait, this.cuts, this._psame]) m?.clear(); return true;
  }
  // 엔진이 스스로 그리는 작은 그림들(render/extra.js: 그림자, 고리, 연기, 눈…)은 창고에 한 벌만 담아 두고 전투마다 다시 쓴다.
  // 창고를 비우면 함께 사라지므로 꼭 renew 다음에 부른다. 먼저 불러 두면 비운 뒤에 엉뚱한 자리를 가리킨다(둘째 전투부터 눈이 총알로, 포격 표시가 병사로 보이던 까닭)
  own(make) { this._make = make; return this._own ||= make(this); }
  /** 담아 둔 그림이 사라졌는가(앞의 n쪽만 본다). 그래픽을 맡는 과정이 죽었다 살아나면 캔버스에 그려 둔 것은 모두 빈 그림이 된다(전화기 메모리가 모자랄 때, 다른 앱에 다녀올 때) */
  gone(n = 99) {
    const left = this.pages.map(() => 3);      // 쪽마다 칸 셋까지: 셋 다 비어 있으면 사라진 것
    for (const L of this.cuts.values()) for (let i = 0; i < L.length; i += 7) {
      const q = L[i + 4]; if (q >= n || !left[q]) continue; let hit = false;
      try { const d = this.pages[q].ctx.getImageData(L[i + 5], L[i + 6], L[i + 2], L[i + 3]).data; for (let k = 3; k < d.length && !hit; k += 4) hit = d[k] > 0; } catch { /* 아직 살아나지 않음 */ }
      if (hit) { left[q] = 0; if (!left.slice(0, n).some(v => v)) return false; } else if (!--left[q]) return true;
    }
    return false;
  }
  /** 사라졌으면 같은 자리에 다시 담는다. 자리가 그대로라 이미 나누어 준 스프라이트를 모두 그대로 쓴다. 쪽이 되살아날 때(newPage)와 view.js 가 그래픽을 되찾았을 때 부른다 */
  refill() {
    return this._fill ||= (async () => {
      for (let n = 0; n < 6; n++) {
        await new Promise(r => setTimeout(r, n ? 700 : 120)); if (!this.gone()) return;
        const K = this.packer, X = this._own, put = (p, img, sx, sy, w, h, x, y) => { p.ctx.clearRect(x, y, w, h); p.ctx.drawImage(img, sx, sy, w, h, x, y, w, h); };
        try {
          if (X) { const B = new Atlas(), Y = this._make(B); for (const k in Y) put(X[k].tex, Y[k].tex.canvas, Y[k].x, Y[k].y, Y[k].w, Y[k].h, X[k].x, X[k].y); for (const p of B.pages) p.canvas.width = p.canvas.height = 1; }
          await Promise.all([...this.cuts].map(async ([path, L]) => { const img = await getImage(path); try { if (img && K === this.packer) for (let i = 0; i < L.length; i += 7) put(K.pages[L[i + 4]], img, L[i], L[i + 1], L[i + 2], L[i + 3], L[i + 5], L[i + 6]); } finally { free(img); } }));
        } catch { /* 아직 살아나는 중: 잠깐 뒤에 다시 */ }
        if (K === this.packer) for (const p of K.pages) p.version++;
      }
    })().finally(() => { this._fill = null; });
  }
  /** 그림이 왔는가 */
  ready(id) { return this._units.has(id) || this._veh.has(id); }

  // ── 불러오기 ── want = {units:[…], vehicles:[…], props:'all'|[…], fx:'all'|[…]}
  async add(want = {}) {
    const I = this.index;
    await Promise.all(Object.keys(I).map(async k => { const j = await getJSON(k + '/index.json'); if (j) Object.assign(I[k], j); }));
    const list = (v, idx) => v === 'all' ? Object.keys(idx).filter(k => k[0] !== '_') : (v || []);
    const jobs = [];
    for (const id of list(want.units, I.units)) { this._retry('unit:' + id, 'u:' + id); jobs.push(this._once('u:' + id, () => this._loadUnit(id))); }
    for (const id of list(want.vehicles, I.vehicles)) { this._retry('vehicle:' + id, 'v:' + id); jobs.push(this._once('v:' + id, () => this._loadVehicle(id))); }
    jobs.push(this._loadProps(list(want.props, I.props)));
    jobs.push(this._loadFx(list(want.fx, I.fx)));
    await Promise.all(jobs); return this;
  }
  _once(key, fn) { if (!this._loading.has(key)) { const L = this._loading, p = again(fn); L.set(key, p); p.catch(() => { if (L.get(key) !== p) return; L.delete(key); setTimeout(() => { if (!L.has(key)) this._wait.delete(key.slice(2)); }, 2000); }); } return this._loading.get(key); }      // 받다가 어긋난 것은 잊어, 다음에 다시 받는다(빈 칸도 잊어야 그릴 때 다시 부른다)
  _retry(name, key) { if (this.missing.delete(name)) this._loading.delete(key); }      // 지난번에 받지 못해 임시 그림이 선 것은 다시 받아 본다

  // 그림 한 칸을 잘라 쪽에 담고 스프라이트로 만든다. src = {img, u32, w}
  _cut(src, x, y, w, h, ax, ay) {
    const b = src.u32 ? trimBox(src.u32, src.w, x, y, w, h) : [0, 0, w, h];
    if (!b) return this._none();
    const p = this.packer.place(b[2], b[3]);
    if (src.path) { let L = this.cuts.get(src.path); if (!L) { this.cuts.set(src.path, L = []); L.done = 0; } L.push(x + b[0], y + b[1], b[2], b[3], p.page.index, p.x, p.y); } /* depth */
    p.page.ctx.drawImage(src.img, x + b[0], y + b[1], b[2], b[3], p.x, p.y, b[2], b[3]);
    return this._mk(p, b[2], b[3], ax - b[0], ay - b[1]);
  }
  _none() { if (!this._empty) { this._empty = this._mk(this.packer.place(1, 1), 1, 1, 0, 0); this._empty.none = true; } return this._empty; }      // 아무것도 없는 칸
  _mk(p, w, h, ax, ay) {
    return {tex: p.page, u0: p.x / PAGE, v0: p.y / PAGE, u1: (p.x + w) / PAGE, v1: (p.y + h) / PAGE, w, h, ax, ay, flip: false, done: false, x: p.x, y: p.y};
  }
  _source(path) {                                           // 여럿이 함께 쓰는 그림은 한 번만 풀고, 기다리던 쪽이 모두 잘라 담은 바로 다음 차례에 놓아 준다
    const m = this._shared ||= new Map(); let p = m.get(path);
    if (!p) { m.set(path, p = this._read(path)); p.then(s => setTimeout(() => { m.delete(path); free(s?.img); })); } return p;
  }
  async _read(path, n = 0) {                                // 그림과 픽셀 읽기
    const img = await getImage(path); if (!img) return null;
    try {
      const w = img.width, h = img.height, c = canvasOf(w, h), g = ctxOf(c, true); g.drawImage(img, 0, 0);
      const u32 = new Uint32Array(g.getImageData(0, 0, w, h).data.buffer); c.width = c.height = 1; return {img, w, h, u32, path /* depth */};
    } catch (e) { free(img); if (e?.name !== 'InvalidStateError' || n > 4) return null; await nap(); return this._read(path, n + 1); }      // 아이폰은 그림을 맡는 과정이 새로 켜지는 사이에는 읽지 못한다: 잠깐 뒤에 다시 읽는다
  }

  // ── 병사 ──
  async _loadUnit(id) {
    for (const k of this.kin(id)) if (k !== id) this._once('u:' + k, () => this._loadUnit(k));      // 같은 병과의 다른 사람들도 함께(그림이 오면 그때부터 섞인다)
    const K = this.packer, d = this.index.units[id], src = d && await this._source(d.png); if (K !== this.packer) return;      // 오는 사이에 창고를 비웠으면 버린다: 새 전투가 따로 부르므로 두 번 담기지 않는다
    if (!src) { this.missing.add('unit:' + id); if (!this._units.has(id)) this._units.set(id, this._unitFrom(...standInUnit(id))); return; }
    this._units.set(id, this._unitFrom(d, src)); this._wait.delete(id);
  }
  _unitFrom(d, src) {
    const [cw, ch] = d.cell, [ax, ay] = d.anchor, U = {anims: {}, def: d};
    for (const [name, a] of Object.entries(d.anims)) {
      const nd = a.dirs || 5, spr = new Array(8 * a.n), end = new Array(8);
      for (let k = 0; k < 5; k++) for (let f = 0; f < a.n; f++) {
        if (k >= nd) { spr[k * a.n + f] = spr[f]; continue; }
        const i = a.start + k * a.n + f; spr[k * a.n + f] = this._cut(src, (i % d.cols) * cw, Math.floor(i / d.cols) * ch, cw, ch, ax, ay);
      }
      for (let k = 5; k < 8; k++) for (let f = 0; f < a.n; f++) {      // 왼쪽 보기는 뒤집어 그린다. 글자·깃발이 있는 사람은 뒤집어도 바로 읽히게 따로 그린 칸(mir)을 쓴다
        const i = a.mir + (7 - k) * a.n + f; spr[k * a.n + f] = {...(a.mir >= 0 ? this._cut(src, (i % d.cols) * cw, Math.floor(i / d.cols) * ch, cw, ch, ax, ay) : spr[(8 - k) * a.n + f]), flip: true};
      }
      for (let k = 0; k < 8; k++) end[k] = {...spr[k * a.n + a.n - 1], done: true};
      U.anims[name] = {n: a.n, fps: a.fps || 8, loop: !!a.loop, spr, end};
    }
    U.first = U.anims.idle || Object.values(U.anims)[0]; return U;
  }
  // 같은 병과라도 얼굴·모자·장구가 다른 사람들: <이름>_b _c _d, 눈밭에서는 흰 옷 _w 도(tools/g1/soldiers/looks.py). 동작과 칸 수는 모두 같다
  kin(id) { const K = this._kin ||= new Map(), key = (this.snow ? '*' : '') + id; let L = K.get(key); if (!L) { L = [id]; if (!/_[bcdw]$/.test(id)) for (const t of this.snow ? 'bcdw' : 'bcd') if (this.index.units[id + '_' + t]) L.push(id + '_' + t); if (this.index.units[id]) K.set(key, L); } return L; }
  winter(on) { this.snow = !!on; if (on) for (const id of [...this._units.keys()]) for (const k of this.kin(id)) if (k !== id) this._once('u:' + k, () => this._loadUnit(k)); }      // 눈밭이면 흰 옷 입은 사람들도 부른다
  // 이 사람의 모습(그림 이름). 사람마다 늘 같다. 배우·지휘관과 아직 그림이 오지 않은 모습은 본디 그림
  lookOf(u) {
    if (u._lu !== u.uid || u._la !== u.art) { u._lu = u.uid; u._la = u.art; u._lk = null; const L = this.kin(u.art); if (L.length > 1 && !(u.leader >= 0) && !u.actor && u.uid !== undefined) { let h = 7; for (const c of String(u.uid)) h = Math.imul(h ^ c.charCodeAt(0), 0x9E3779B1) >>> 0; h ^= h >>> 15; u._lk = L[(h >>> 3) % L.length]; } }
    return u._lk && this._units.has(u._lk) ? u._lk : u.art;
  }
  // 아직 그림이 오지 않은 병사: 뒤에서 불러오고, 그동안은 동작의 길이만 맞는 빈 칸을 준다. 이름이 목록에 없을 때만 임시 그림을 만든다.
  // (임시 그림은 칸이 370개라, 부를 때마다 그리면 아이폰의 그림 메모리가 몇 초 동안 1GB 가까이 뛰고 화면도 멈칫한다)
  _unitOf(id) {
    let U = this._units.get(id) || this._wait.get(id); if (U) return U;
    const d = this.index.units[id]; if (d) this._wait.set(id, U = this._blankUnit(d)); else this._units.set(id, U = this._unitFrom(...standInUnit(id)));
    this.add({units: [id]}).catch(() => {}); return U;
  }
  _blankUnit(d) { const no = this._none(), end = {...no, done: true}, U = {anims: {}, def: d}; for (const [k, a] of Object.entries(d.anims)) U.anims[k] = {n: a.n, fps: a.fps || 8, loop: !!a.loop, spr: new Array(8 * a.n).fill(no), end: new Array(8).fill(end)}; U.first = U.anims.idle || Object.values(U.anims)[0]; return U; }
  _anim(id, name) { const U = this._unitOf(id); let n = name; for (let i = 0; i < 6 && n && !U.anims[n]; i++) n = FALLBACK[n]; return U.anims[n] || U.first; }
  unit(id, anim, d = 0, t = 0) {
    const a = this._anim(id, anim); let f = Math.floor(t * a.fps); d &= 7;
    if (a.loop) f = ((f % a.n) + a.n) % a.n; else if (f >= a.n) return a.end[d]; else if (f < 0) f = 0;
    return a.spr[d * a.n + f];
  }
  unitAnim(id, anim) { const a = this._anim(id, anim); return {n: a.n, fps: a.fps, loop: a.loop, dur: a.n / a.fps}; }

  // ── 탈것 ── 방향 0 = S, 화면에서 시계 방향(S→SW→W…). 포탑 회전축이 기준점과 같아서 차체와 포탑을 같은 자리에 그리면 된다.
  async _loadVehicle(id) {
    const K = this.packer, d = this.index.vehicles[id], src = d && await this._source(d.png); if (K !== this.packer) return;
    if (!src) this.missing.add('vehicle:' + id);
    if (src || !this._veh.has(id)) this._veh.set(id, src ? this._vehFrom(d, src) : this._vehFrom(...standInVehicle(id))); this._wait.delete(id);
  }
  _vehFrom(d, src) {
    const [cw, ch] = d.cell, [ax, ay] = d.anchor, [x0, y0] = d.at || [0, 0], V = {parts: {}, def: d, dirs: d.dirs || 32};
    for (const [name, p] of Object.entries(d.parts)) {
      const n = p.dirs || V.dirs, spr = [];
      for (let k = 0; k < n; k++) {
        const i = p.start + k, s = this._cut(src, x0 + (i % d.cols) * cw, y0 + Math.floor(i / d.cols) * ch, cw, ch, ax, ay), m = d.muzzle?.[Math.round(k * (d.muzzle.length) / n) % (d.muzzle.length || 1)];
        s.mx = m ? m[0] - ax : 0; s.my = m ? m[1] - ay : 0; spr.push(s);
      }
      V.parts[name] = spr;
    }
    return V;
  }
  _vehOf(id) {                                              // 병사와 같다: 오기 전에는 빈 칸
    let V = this._veh.get(id) || this._wait.get(id); if (V) return V;
    const d = this.index.vehicles[id]; if (d) this._wait.set(id, V = this._blankVeh(d)); else this._veh.set(id, V = this._vehFrom(...standInVehicle(id)));
    this.add({vehicles: [id]}).catch(() => {}); return V;
  }
  _blankVeh(d) { const no = {...this._none(), mx: 0, my: 0}, V = {parts: {}, def: d, dirs: d.dirs || 32}; for (const [k, p] of Object.entries(d.parts)) V.parts[k] = new Array(p.dirs || V.dirs).fill(no); return V; }
  vehicle(id, part = 'hull', angle = Math.PI / 2) {
    const V = this._vehOf(id), P = V.parts[part] || (part === 'shadow' || part === 'turret' ? null : V.parts.hull); if (!P) return null;
    const n = P.length, k = Math.round((angle - Math.PI / 2) / (TAU / n)); return P[((k % n) + n) % n];
  }
  vehicleInfo(id) { return this._vehOf(id).def; }                       // {size:{len,wid,h}, dirs, …}

  // ── 소품 ──
  async _loadProps(ids) {
    const I = this.index.props, need = new Set(), seen = new Set();
    const want = id => { if (!id || seen.has(id)) return; seen.add(id); if (!this._props.has(id) || this.missing.has('prop:' + id)) need.add(id); const d = I[id]; if (d?.broken) want(d.broken); if (this._variant && I[id + this._variant]) want(id + this._variant); };
    ids.forEach(want); if (!need.size) return;
    const K = this.packer, by = new Map(); for (const id of need) { const k = I[id]?.png || ''; if (!by.has(k)) by.set(k, []); by.get(k).push(id); }
    await Promise.all([...by].map(([png, L]) => again(async () => {
      const img = png ? await getImage(png) : null;
      try {
        if (K === this.packer) for (const id of L) {
          const d = I[id], no = 'prop:' + id; if (this._props.has(id) && !(img && this.missing.has(no))) continue;
          if (!img) { this.missing.add(no); this._props.set(id, this._propFrom(...standInProp(id))); continue; } this.missing.delete(no);
          const key = d.png + d.rect, same = (this._psame ||= new Map()).get(key), P = same || this._propFrom(d, {img, path: png /* depth */}); if (!same) this._psame.set(key, P); this._props.set(id, P);      // 다른 이름(별명)은 같은 그림을 함께 쓴다
        }
      } finally { free(img); }
    })));
  }
  _propFrom(d, src) {
    const L = Array.isArray(d.frames) ? d.frames : null, n = L ? L.length : d.frames || 1, [x, y, w, h] = d.rect, spr = [];
    const sh = d.shadow ? this._cut(src, ...d.shadow.rect, ...d.shadow.anchor) : null;
    for (let f = 0; f < n; f++) {
      const s = L ? this._cut(src, ...L[f].rect, ...L[f].anchor) : this._cut(src, x + f * w, y, w, h, ...d.anchor);
      Object.assign(s, {foot: d.foot || {r: Math.min(20, w / 3)}, height: d.height || h, hp: d.hp || 0, broken: d.broken || null, shadow: sh, flat: !!d.flat, def: d}); spr.push(s);
    }
    return {spr, n, fps: d.fps || 6};
  }
  // 눈 온 전장: A.variant = '_snow' 로 해 두면 prop('choga_a') 가 'choga_a_snow' 그림이 있을 때 그것을 돌려준다(부서진 그림도 같다)
  get variant() { return this._variant; }
  set variant(v) { this._variant = v || ''; this._vmap.clear(); }
  _vid(id) { let v = this._vmap.get(id); if (v === undefined) { v = !id.startsWith('decal_') && this.index.props[id + this._variant] ? id + this._variant : id; this._vmap.set(id, v); } return v; }
  prop(id, t = 0) {
    if (this._variant) id = this._vid(id);
    let P = this._props.get(id);
    if (!P) { P = this._propFrom(...standInProp(id)); this._props.set(id, P); const keep = P; this._late(id, keep).catch(() => {}); }
    return P.n > 1 ? P.spr[Math.floor(Math.max(0, t) * P.fps) % P.n] : P.spr[0];
  }
  async _late(id, keep) { if (!this.index.props[id]) return; this._props.delete(id); this._props.set(id, keep); const I = this.index.props[id]; await again(async () => { const img = await getImage(I.png); if (img) try { this._props.set(id, this._propFrom(I, {img, path: I.png /* depth */})); } finally { free(img); } }); }
  hasProp(id) { return !!this.index.props[id]; }

  // ── 효과 ──
  async _loadFx(ids) {
    const I = this.index.fx;
    await Promise.all(ids.map(id => (this._retry('fx:' + id, 'f:' + id), this._once('f:' + id, async () => {
      const K = this.packer, d = I[id], src = d && await this._source(d.png); if (K !== this.packer) return;
      if (!src) this.missing.add('fx:' + id);
      if (src || !this._fx.has(id)) this._fx.set(id, src ? this._fxFrom(d, src) : this._fxFrom(...standInFx(id)));
    }))));
  }
  _fxFrom(d, src) {
    const [cw, ch] = Array.isArray(d.cell) ? d.cell : [d.cell, d.cell], [ax, ay] = d.anchor || [cw / 2, ch / 2], [x0, y0] = d.at || [0, 0], spr = [], s0 = d.start || 0;
    for (let f = 0; f < d.n; f++) { const i = s0 + f, s = this._cut(src, x0 + (i % d.cols) * cw, y0 + Math.floor(i / d.cols) * ch, cw, ch, ax, ay); spr.push({...s, additive: !!d.additive, light: d.light ? (d.light[f] ?? 0) : 0}); }
    return {spr, n: d.n, fps: d.fps || 12, loop: !!d.loop, end: {...spr[d.n - 1], done: true}, def: d};
  }
  _fxOf(id) { let F = this._fx.get(id); if (!F) { F = this._fxFrom(...standInFx(id)); this._fx.set(id, F); this.add({fx: [id]}); } return F; }
  fx(id, t = 0) {
    const F = this._fxOf(id); let f = Math.floor(t * F.fps); if (F.loop) f = ((f % F.n) + F.n) % F.n; else if (f >= F.n) return F.end;
    if (f === 1 && id.startsWith('explo_')) f = 2;            // 둘째 장은 빛깔 없는 흰 별이라 사람을 하얗게 덮는다 → 바로 불덩이로
    return F.spr[f < 0 ? 0 : f];
  }
  fxInfo(id) { const F = this._fxOf(id); return {n: F.n, fps: F.fps, loop: F.loop, dur: F.n / F.fps, additive: !!F.def.additive, glow: F.def.glow || null}; }

  // ── 화면 UI 용 CSS ──
  _css(kind, id, sheet) {
    const d = this.index[kind][id], S = d && (d.sheet || this.index[kind]._sheets?.[d.png]);
    if (!d) return {backgroundImage: `url(${standInIcon(id)})`, backgroundSize: '100% 100%', backgroundPosition: '0 0', backgroundRepeat: 'no-repeat', imageRendering: 'pixelated'};
    const [x, y, w, h] = d.rect, [W, H] = S || sheet || [w, h];
    return {backgroundImage: `url(${new URL(d.png, BASE).href})`, backgroundRepeat: 'no-repeat', imageRendering: 'pixelated',
      backgroundSize: `${W / w * 100}% ${H / h * 100}%`, backgroundPosition: `${W > w ? x / (W - w) * 100 : 0}% ${H > h ? y / (H - h) * 100 : 0}%`};
  }
  portraitCSS(id) { return this._css('portraits', id); }
  iconCSS(id) { return this._css('icons', id); }
  mapCSS(id) { return this._css('map', id); }
  cssText(css) { return Object.entries(css).map(([k, v]) => k.replace(/[A-Z]/g, m => '-' + m.toLowerCase()) + ':' + v).join(';'); }    // 문자열로 붙일 때: style="${A.cssText(A.iconCSS(id))}"

  // ── 2D 캔버스에 그리기 ──
  draw(ctx, s, x, y, k = 1, alpha = 1) {
    if (!s || s.none) return; const a0 = ctx.globalAlpha; if (alpha !== 1) ctx.globalAlpha = a0 * alpha; ctx.imageSmoothingEnabled = false;
    if (s.flip) { ctx.save(); ctx.translate(x, 0); ctx.scale(-1, 1); ctx.drawImage(s.tex.canvas, s.x, s.y, s.w, s.h, -s.ax * k, y - s.ay * k, s.w * k, s.h * k); ctx.restore(); }
    else ctx.drawImage(s.tex.canvas, s.x, s.y, s.w, s.h, x - s.ax * k, y - s.ay * k, s.w * k, s.h * k);
    ctx.globalAlpha = a0;
  }

  // ── WebGL2 텍스처 배열 ── 바뀐 쪽만 다시 올린다
  glArray(gl) {
    let G = this._gl; const n = Math.max(1, this.pages.length);
    if (!G || G.gl !== gl || G.layers < n) {
      if (G && G.gl === gl) gl.deleteTexture(G.tex);
      G = this._gl = {gl, tex: gl.createTexture(), layers: n + (this._gl ? 1 : 0), ver: []};
      gl.bindTexture(gl.TEXTURE_2D_ARRAY, G.tex); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.RGBA8, PAGE, PAGE, G.layers);
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D_ARRAY, k, v);
    }
    for (const p of this.pages) if (G.ver[p.index] !== p.version) {
      gl.bindTexture(gl.TEXTURE_2D_ARRAY, G.tex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
      gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, p.index, PAGE, PAGE, 1, gl.RGBA, gl.UNSIGNED_BYTE, p.canvas);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); G.ver[p.index] = p.version;
    }
    return G.tex;
  }
}

/* depth */ // 법선 아틀라스: 색 그림과 같은 쪽·같은 자리. 장면마다 불러도 된다. 준비된 것이 없으면 null → {tex, lut}
Atlas.prototype.glNormals = function (gl) { this._nrm ||= new Normals(this, getJSON, async p => { const s = await this._read(p); if (!s) return null; free(s.img); return {d: toIndex(new Uint8Array(s.u32.buffer)), w: s.w}; }); return this._nrm.bind(gl); };
export async function loadAtlas(want = {}) { const A = new Atlas(); await A.add(want); return A; }

// ═════════════════════════ 임시 그림 (파일이 아직 없을 때만 쓴다)
const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };
const INK = '#1c1512';
// 불투명한 부분 둘레에 1px 짙은 테두리
function outline(g, x, y, w, h) {
  const im = g.getImageData(x, y, w, h), d = im.data, src = new Uint8Array(w * h);
  for (let i = 0; i < w * h; i++) src[i] = d[i * 4 + 3] > 40 ? 1 : 0;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const k = j * w + i; if (src[k]) continue;
    if ((i && src[k - 1]) || (i < w - 1 && src[k + 1]) || (j && src[k - w]) || (j < h - 1 && src[k + w])) { d[k * 4] = 28; d[k * 4 + 1] = 21; d[k * 4 + 2] = 18; d[k * 4 + 3] = 255; }
  }
  g.putImageData(im, x, y);
}
const finish = (c, g) => ({img: c, w: c.width, h: c.height, u32: new Uint32Array(g.getImageData(0, 0, c.width, c.height).data.buffer)});

const UNI = [   // 이름 앞부분 → [옷, 옷 그늘, 철모, 철모 밝은 곳, 바지]
  [/^nk_/, ['#b0985a', '#8a7443', '#a08848', '#c8b272', '#8f7a49']], [/^pvas_/, ['#b5a86f', '#8f8454', '#a89c64', '#cabe88', '#9a8f5e']], [/^pva_/, ['#c2ab7c', '#98835a', '#a78f63', '#d8c69c', '#a8946a']],
  [/^civ|^porter/, ['#e4ddcb', '#b9b09a', '#3a2f2a', '#5a4a40', '#cfc6b2']], [/^student/, ['#3c4256', '#2a2e3f', '#2c3042', '#4d5570', '#33384a']], [/^police/, ['#4c5a6e', '#364252', '#3c4858', '#66768c', '#3f4b5c']], [/^nurse/, ['#dfe2dc', '#aeb4ae', '#e8ebe4', '#ffffff', '#c3c8c0']],
  [/^rokw/, ['#8a8a5a', '#686a44', '#5f6a3e', '#8c9860', '#6e6f49']], [/^eth/, ['#7f8a4c', '#5e6838', '#66724a', '#94a070', '#6b7541']], [/^uk/, ['#8a7a4e', '#685b39', '#6d6a44', '#9a966a', '#75683f']], [/^au/, ['#8d8a55', '#69673d', '#a08a55', '#c4ad74', '#77744a']],
  [/./, ['#76834a', '#566234', '#5c6a3a', '#8a9a5c', '#667240']]];
const ANIMS = {idle: [4, 4, 1], walk: [6, 9, 1], run: [8, 13, 1], aim: [1, 1, 1], fire: [3, 14, 0], reload: [5, 6, 0], crouch: [1, 1, 1], crouchfire: [3, 14, 0], melee: [6, 13, 0], throw: [6, 10, 0], hit: [2, 10, 0], air: [2, 8, 1], fall: [5, 10, 0], down: [1, 1, 1], getup: [3, 8, 0], dig: [4, 6, 1], heal: [4, 5, 1], blow: [4, 5, 1], cheer: [4, 7, 1], salute: [2, 4, 0]};
function standInUnit(id) {
  const [b, bs, hm, hl, tr] = UNI.find(u => u[0].test(id))[1], cols = 16, anims = {}; let start = 0;
  for (const [k, [n, fps, loop]] of Object.entries(ANIMS)) { anims[k] = {start, n, fps, loop: !!loop}; start += n * 5; }
  const c = canvasOf(cols * 64, Math.ceil(start / cols) * 64), g = ctxOf(c, true), R = (x, y, w, h, col) => { g.fillStyle = col; g.fillRect(x, y, w, h); };
  for (const [name, a] of Object.entries(anims)) for (let d = 0; d < 5; d++) for (let f = 0; f < a.n; f++) {
    const i = a.start + d * a.n + f, ox = (i % cols) * 64, oy = Math.floor(i / cols) * 64, ph = f / a.n * TAU, mv = name === 'walk' || name === 'run';
    const st = mv ? Math.round(Math.sin(ph) * 3) : 0, bob = mv ? Math.abs(Math.round(Math.cos(ph) * 1.4)) : name === 'idle' ? (f > 1 ? 1 : 0) : 0;
    const low = /crouch|heal|dig/.test(name) ? 5 : 0, lie = name === 'down' ? 1 : name === 'fall' ? f / 4 : name === 'getup' ? 1 - (f + 1) / 3 : 0, kick = /fire/.test(name) && f === 0 ? 1 : 0;
    const side = [0, 3, 5, 3, 0][d], back = d >= 3; g.save(); g.translate(ox + 32, oy + 54); if (lie > 0) { g.rotate(-lie * 1.35); g.translate(lie * 4, 0); }
    g.translate(0, bob + low);
    if (!low) { R(-6, -8 + Math.min(0, st), 5, 8 - Math.min(0, st), tr); R(1, -8 - Math.max(0, st), 5, 8 + Math.max(0, st), tr); }
    R(-6, -2, 5, 2, '#4a3a2a'); R(1, -2, 5, 2, '#4a3a2a');
    R(-8, -20, 16, 13, b); R(3, -20, 5, 13, bs); R(-8, -11, 16, 2, '#5a4630');                                  // 몸, 띠
    if (!back) { R(-6 + side, -30, 12, 10, '#e6b98e'); R(-4 + side, -26, 2, 4, INK); R(2 + side, -26, 2, 4, INK); } else R(-6 + side, -29, 12, 9, '#4a3528');
    R(-9 + (side >> 1), -35, 18, 7, hm); R(-7 + (side >> 1), -38, 14, 4, hm); R(-6 + (side >> 1), -37, 6, 3, hl); R(-10 + (side >> 1), -29, 20, 2, bs);   // 철모
    if (!/^civ|nurse/.test(id)) {
      const ang = [1.25, .7, 0, -.7, -1.2][d], k = name === 'melee' ? Math.sin(ph / 2) * 7 : 0; g.save(); g.translate(2, -14); g.rotate(ang);
      R(-7 - kick * 2 + k, -1, 20, 3, '#6b4526'); R(8 - kick * 2 + k, -1, 11, 2, '#3b3b40'); g.restore(); R(-8, -17, 4, 6, b); R(5, -17, 4, 6, bs);
    }
    g.restore(); outline(g, ox, oy, 64, 64);
  }
  return [{cell: [64, 64], cols, anchor: [32, 54], anims}, finish(c, g)];
}

function standInVehicle(id) {
  const nk = /34|su76|nk/.test(id), big = /loco|lst|freighter|ship/.test(id), L = big ? 74 : 46, W = big ? 26 : 26, H = big ? 34 : 24, cell = big ? 192 : 144, ax = cell / 2, ay = Math.round(cell * .58);
  const pal = nk ? ['#7d8b52', '#5f6c3c', '#48532c'] : ['#77804e', '#59623a', '#434b2a'], c = canvasOf(cell * 8, cell * 12), g = ctxOf(c, true), muzzle = [], SY = .766, CY = .643;
  const box = (cx, cy, l, w, z0, z1, a, p) => {                       // 기울어진 상자: 윗면 하나와 보이는 옆면
    const pt = (u, v, z) => [cx + u * Math.cos(a) - v * Math.sin(a), cy + (u * Math.sin(a) + v * Math.cos(a)) * SY - z * CY], q = [[l, w], [-l, w], [-l, -w], [l, -w]];
    const poly = (ps, col) => { g.fillStyle = col; g.beginPath(); ps.forEach((s, i) => i ? g.lineTo(...s) : g.moveTo(...s)); g.fill(); };
    q.forEach((s, i) => { const t = q[(i + 1) % 4], m = Math.sin(a) * (s[0] + t[0]) + Math.cos(a) * (s[1] + t[1]); if (m > 0) poly([pt(...s, z0), pt(...t, z0), pt(...t, z1), pt(...s, z1)], Math.cos(a) * (s[0] + t[0]) - Math.sin(a) * (s[1] + t[1]) > 0 ? p[2] : p[1]); });
    poly(q.map(s => pt(...s, z1)), p[0]);
  };
  for (let part = 0; part < 3; part++) for (let k = 0; k < 32; k++) {
    const i = part * 32 + k, ox = (i % 8) * cell, oy = Math.floor(i / 8) * cell, a = Math.PI / 2 + k * TAU / 32, p = part === 2 ? ['#4a4038', '#35302a', '#26221e'] : pal;
    if (part !== 1) { box(ox + ax, oy + ay, L, W, 2, 14, a, ['#4b4a42', '#3a3934', '#2b2a27']); box(ox + ax, oy + ay, L - 5, W - 9, 10, H, a, p); }
    if (part !== 0 && !big) { box(ox + ax, oy + ay, L * .42, W * .62, H, H + 13, a, p); box(ox + ax + Math.cos(a) * L * .85, oy + ay + Math.sin(a) * L * .85 * SY, L * .45, 2.4, H + 4, H + 8, a, p); }
    if (part === 1) muzzle.push([ax + Math.cos(a) * L * 1.3, ay + Math.sin(a) * L * 1.3 * SY - (H + 6) * CY]); outline(g, ox, oy, cell, cell);
  }
  return [{cell: [cell, cell], cols: 8, anchor: [ax, ay], dirs: 32, parts: {hull: {start: 0}, turret: {start: 32}, wreck: {start: 64}}, muzzle, size: {len: L * 2, wid: W * 2, h: H + 13}}, finish(c, g)];
}

function standInProp(id) {
  const big = /house|hanok|shop|school|church|hall|building|choga|giwa/.test(id), tree = /tree|pine|zelkova/.test(id), w = big ? 132 : tree ? 60 : 34, h = big ? 104 : tree ? 78 : 28;
  const pal = tree ? ['#6f8a4a', '#50693a', '#3a4e2e'] : [['#c2a46a', '#9a7c4c', '#6f5836'], ['#a8a493', '#807c6d', '#5c594e'], ['#b98f5c', '#8f6b40', '#664a2c']][hash(id) % 3];
  const c = canvasOf(w + 6, h * 2 + 12), g = ctxOf(c, true), R = (x, y, ww, hh, col) => { g.fillStyle = col; g.fillRect(x, y, ww, hh); };
  if (tree) { R(w / 2 - 3, h - 26, 8, 28, '#6b4c33'); g.fillStyle = pal[1]; g.beginPath(); g.ellipse(w / 2 + 2, h * .38 + 2, w * .46, h * .36, 0, 0, TAU); g.fill(); g.fillStyle = pal[0]; g.beginPath(); g.ellipse(w * .42, h * .3, w * .3, h * .22, 0, 0, TAU); g.fill(); }
  else { const t = Math.round(h * .55); R(3, 3 + t, w, h - t, pal[1]); R(3 + Math.round(w * .62), 3 + t, Math.round(w * .38), h - t, pal[2]); R(3, 3, w, t, pal[0]); R(3, 3 + t - 2, w, 2, pal[2]); }
  outline(g, 0, 0, w + 6, h + 6); g.fillStyle = 'rgba(20,14,10,.34)'; g.beginPath(); g.ellipse(w / 2 + 3, h + 6 + h / 2, w / 2, h * .22, 0, 0, TAU); g.fill();
  return [{rect: [0, 0, w + 6, h + 6], anchor: [w / 2 + 3, h + 1], foot: big ? {w: w * .9, h: h * .5} : {r: tree ? 7 : 14}, height: h, shadow: {rect: [0, h + 6, w + 6, h], anchor: [w / 2 - 2, h / 2 - 2]}}, finish(c, g)];
}

function standInFx(id) {
  const n = 10, s = /_l$|col/.test(id) ? 128 : /_m$|flare|ring|shock/.test(id) ? 80 : 40, smoke = /smoke|dust|snow|dirt|puff/.test(id), ring = /ring|shock/.test(id), c = canvasOf(s * n, s), g = ctxOf(c, true);
  const col = smoke ? ['#8a8070', '#6e6558', '#544c42'] : ['#fff6c8', '#ffc648', '#e8702a'];
  for (let f = 0; f < n; f++) {
    const p = (f + .5) / n, r = s * .46 * (ring ? p : Math.sin(Math.min(1, p * 1.5) * Math.PI / 2)), x = f * s + s / 2; g.globalAlpha = p < .5 ? 1 : 2 - 2 * p;
    if (ring) { g.strokeStyle = /heal/.test(id) ? '#8ef0a0' : /debuff/.test(id) ? '#d07ae0' : '#ffd86a'; g.lineWidth = 3; g.beginPath(); g.ellipse(x, s / 2, r, r * .6, 0, 0, TAU); g.stroke(); }
    else col.slice().reverse().forEach((q, i) => { g.fillStyle = q; g.beginPath(); g.arc(x, s / 2, Math.max(0, r * (1 - i * .3) * (smoke ? .8 + p * .3 : 1 - p * .4)), 0, TAU); g.fill(); });
  }
  return [{cell: [s, s], cols: n, n, fps: 16, additive: !smoke, anchor: [s / 2, s / 2], loop: /loop|flare|col/.test(id)}, finish(c, g)];
}

const iconCache = new Map();
function standInIcon(id) {
  if (iconCache.has(id)) return iconCache.get(id); const c = canvasOf(48, 48), g = ctxOf(c, true), h = hash(id);
  g.fillStyle = '#4b5136'; g.fillRect(3, 3, 42, 42); g.fillStyle = '#646b48'; g.fillRect(3, 3, 42, 3); g.fillStyle = '#d8c48c';
  for (let y = 0; y < 5; y++) for (let x = 0; x < 3; x++) if (h >> (y * 3 + x) & 1) { g.fillRect(12 + x * 5, 12 + y * 5, 5, 5); g.fillRect(32 - x * 5, 12 + y * 5, 5, 5); }
  outline(g, 0, 0, 48, 48); const u = c.toDataURL(); iconCache.set(id, u); return u;
}
