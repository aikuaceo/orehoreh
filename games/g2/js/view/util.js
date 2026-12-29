// 작은 도구: 파일 불러오기(한 번만), 부드러운 곡선, 용수철
import { unz, grab } from '../../shared/bin.js';
const jc = new Map(), tc = new Map();
export function loadJSON(url) { if (!jc.has(url)) { const p = grab(url).then(r => r.json()).then(unz); jc.set(url, p); p.catch(() => jc.delete(url)); } return jc.get(url); }
export function forget(url) { jc.delete(url); }
// 손가락으로 쓰는 기기(전화기). 그림 기억을 아껴야 한다
export const PHONE = typeof matchMedia === 'function' && !!matchMedia('(pointer:coarse)').matches;
// 텍스처. 못 읽으면 단색으로 대신한다. half=true 면 절반 크기로(수이면 그 배율로) 줄여 메모리를 아낀다. rg=true 면 두 칸짜리(법선 그림용, 메모리 절반).
export function loadTex(THREE, url, { srgb = false, half = false, aniso = 4, rg = false, fallback = '#777' } = {}) {
  const q = half === true ? .5 : +half || 1, key = url + (q < 1 ? '#' + q : ''); if (tc.has(key)) { const h = tc.get(key); tc.delete(key); tc.set(key, h); return h; }
  const p = new Promise(ok => {
    const im = new Image(); im.decoding = 'async';
    const done = src => { const t = new THREE.Texture(src); if (rg) t.format = THREE.RGFormat; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.flipY = false; t.anisotropy = aniso; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true; ok(t); };
    im.onload = () => { if (q >= 1) return done(im); const c = document.createElement('canvas'); c.width = Math.round(im.width * q); c.height = Math.round(im.height * q); const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, c.width, c.height); done(c); };
    let again = 2; im.onerror = () => { if (again-- > 0) { setTimeout(() => { im.src = url; }, 600); return; } const c = document.createElement('canvas'); c.width = c.height = 4; const x = c.getContext('2d'); x.fillStyle = fallback; x.fillRect(0, 0, 4, 4); done(c); };
    im.src = url;
  }); tc.set(key, p); if (tc.size > 18) { const [k0, old] = tc.entries().next().value; tc.delete(k0); old.then(t => t.dispose()); } return p; // 상한: 가장 오래 안 쓴 것부터 놓는다
}
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
// 2차 용수철(감쇠 z, 진동수 f Hz). 위치 x 가 목표 y 를 따라간다.
export class Spring { constructor(f = 3, z = .5, x = 0) { this.f = f; this.z = z; this.x = x; this.v = 0; this.y = x; }
  step(dt) { const w = 6.28318 * this.f, n = Math.max(1, Math.ceil(dt / .008)), h = dt / n; for (let i = 0; i < n; i++) { this.v += (w * w * (this.y - this.x) - 2 * this.z * w * this.v) * h; this.x += this.v * h; } return this.x; }
  kick(v) { this.v += v; }
  /** 한 번 때려 꼭대기가 x 가 되도록 */
  punch(x) { const z = Math.min(.98, this.z), q = Math.sqrt(1 - z * z); this.v += x * 6.28318 * this.f * Math.exp(z / q * Math.acos(z)); } }
export class Spring3 { constructor(f, z) { this.s = [new Spring(f, z), new Spring(f, z), new Spring(f, z)]; } to(x, y, z) { this.s[0].y = x; this.s[1].y = y; this.s[2].y = z; } punch(x, y, z) { this.s[0].punch(x); this.s[1].punch(y); this.s[2].punch(z); } kick(x, y, z) { this.s[0].v += x; this.s[1].v += y; this.s[2].v += z; } step(dt) { for (const s of this.s) s.step(dt); } get x() { return this.s[0].x; } get y() { return this.s[1].x; } get z() { return this.s[2].x; } }
// 흔들림용 매끄러운 잡음
export function wob(t, seed = 0) { return (Math.sin(t * 1.0 + seed * 7.1) + Math.sin(t * 1.93 + seed * 3.7) * .6 + Math.sin(t * 3.17 + seed * 1.3) * .32) / 1.92; }
