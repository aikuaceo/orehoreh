// 브라우저 없이 저격 엔진을 돌리기 위한 준비(처음 판은 g2d_c 가 만듦): three 와 shared 의 자리 찾기, 그림·소리·캔버스의 빈 대역, 파일 읽기 fetch.
import {registerHooks} from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath, pathToFileURL} from 'node:url'; import {Blob} from 'node:buffer'; import os from 'node:os'; try { if (os.getPriority() < 10) os.setPriority(10) } catch {} // 늘 남에게 양보하며 돈다(nice -n 10)
const H = path.dirname(fileURLToPath(import.meta.url)); export const G = path.resolve(H, '../..'); const u = p => pathToFileURL(p).href;
const V = path.join(G, 'shared/vendor');
registerHooks({resolve(s, c, next) {
  if (s === 'three') return {url: u(path.join(V, 'three.module.js')), shortCircuit: true, format: 'module'};
  if (s.startsWith('three/addons/')) return {url: u(path.join(V, 'addons', s.slice(13))), shortCircuit: true, format: 'module'};
  if (s.startsWith('.') && c.parentURL?.startsWith('file:')) {
    let p = path.resolve(path.dirname(fileURLToPath(c.parentURL)), s.split('?')[0]); const sh = path.join(G, 'g2/shared') + '/'; if (p.startsWith(sh)) p = path.join(G, 'shared', p.slice(sh.length));
    if (p === path.join(G, 'g2/js/core/gfx.js')) p = path.join(H, 'gfx_stub.mjs'); if (p === path.join(G, 'shared/audio.js')) p = path.join(H, 'audio_stub.mjs');
    return {url: u(p), shortCircuit: true, format: p.endsWith('.json') ? 'json' : 'module'};
  }
  return next(s, c);
}, load(url, c, next) {
  // 아직 env.js 목록에 오르지 않은 장소 파일도 불러 본다(만드는 중인 곳을 미리 시험)
  if (url === u(path.join(G, 'g2/js/world/env.js'))) { let t = fs.readFileSync(fileURLToPath(url), 'utf8'); const add = fs.readdirSync(path.join(G, 'g2/js/world/places')).filter(f => f.endsWith('.js')).map(f => f.slice(0, -3)).filter(n => !new RegExp('^\\s*' + n + ': \\(\\) =>', 'm').test(t)); if (add.length) t = t.replace('const PLACES = {', 'const PLACES = {\n' + add.map(n => `  ${n}: () => import('./places/${n}.js'),`).join('\n')); return {format: 'module', source: t, shortCircuit: true} }
  return next(url, c);
}});
const g = globalThis; g.self = g; g.window = g;
const local = x => { x = String(x?.url || x); if (x.startsWith('file:')) return fileURLToPath(x); if (x.startsWith('blob:') || x.startsWith('data:') || /^https?:/.test(x)) return null; x = x.split('?')[0].replace(/^\.\//, ''); return x.startsWith('shared/') ? path.join(G, x) : path.join(G, 'g2', x) };
const fix = p => { const sh = path.join(G, 'g2/shared') + '/'; return p.startsWith(sh) ? path.join(G, 'shared', p.slice(sh.length)) : p };
g.fetch = async x => { const p0 = local(x); if (!p0) { if (/^https?:/.test(String(x?.url || x))) throw new Error('밖으로 나가지 않음 ' + x); return {ok: true, status: 200, headers: new Map(), blob: async () => new Blob([]), arrayBuffer: async () => new ArrayBuffer(0)} }
  const p = fix(p0); if (!fs.existsSync(p) && /assets\/env\/.*index\.json$/.test(p)) { const it = new Proxy({}, {get: (t, k) => typeof k === 'string' ? {uv: [0, 0, 1, 1], w: 3, h: 5} : undefined}); return {ok: true, status: 200, json: async () => new Proxy({}, {get: (t, k) => typeof k === 'string' && k !== 'then' ? it : undefined})} } // 아직 그리지 않은 그림 목록은 빈 대역
  if (!fs.existsSync(p)) return {ok: false, status: 404, statusText: '없음 ' + p, headers: new Map()};
  const img = /\.(webp|jpg|jpeg|png)$/.test(p); return {ok: true, status: 200, headers: new Map(), url: u(p), body: null, json: async () => JSON.parse(fs.readFileSync(p, 'utf8')), text: async () => fs.readFileSync(p, 'utf8'), blob: async () => new Blob([img ? '' : fs.readFileSync(p)]), arrayBuffer: async () => { const b = fs.readFileSync(p); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) }} };
g.createImageBitmap = async () => ({width: 4, height: 4, close() {}});
const grad = {addColorStop() {}}; const ctx = c => new Proxy({canvas: c, getImageData: (x, y, w, h) => ({data: new Uint8ClampedArray(w * h * 4).fill(128), width: w, height: h}), createImageData: (w, h) => ({data: new Uint8ClampedArray(w * h * 4), width: w, height: h}), createLinearGradient: () => grad, createRadialGradient: () => grad, createPattern: () => null, measureText: () => ({width: 10})}, {get: (t, k) => k in t ? t[k] : () => {}, set: (t, k, v) => (t[k] = v, true)});
class Canvas { constructor(w = 1, h = 1) { this.width = w; this.height = h; this.style = {} } getContext(k) { return k === '2d' ? this._c ||= ctx(this) : null } addEventListener() {} removeEventListener() {} getBoundingClientRect() { return {left: 0, top: 0, width: 390, height: 844} } transferToImageBitmap() { return {width: this.width, height: this.height, close() {}} } }
g.OffscreenCanvas = Canvas; g.HTMLCanvasElement = Canvas; g.ImageData ||= class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h } };
g.document = {hidden: false, createElement: t => t === 'canvas' ? new Canvas() : {style: {}, setAttribute() {}, appendChild() {}, addEventListener() {}}, createElementNS: () => ({style: {}, addEventListener(n, f) { if (n === 'load') setTimeout(() => f.call(this, {}), 0) }, removeEventListener() {}, set src(v) {}}), addEventListener() {}, body: {appendChild() {}}};
g.requestAnimationFrame ||= () => 0; g.cancelAnimationFrame ||= () => {}; g.addEventListener ||= () => {}; g.removeEventListener ||= () => {}; g.devicePixelRatio = 1; g.location ||= {search: '', href: u(path.join(G, 'g2/')) };
export const makeCanvas = () => new Canvas(390, 844);
