// 조준경 화면에 얹는 그림: 경통 안쪽 고리(가운데가 비어 있다)와 렌즈 먼지. 엔진이 쓰지 않으면 만들지 않는다(처음 읽을 때 그린다).
const cache = {};
function canvas(n) { const c = document.createElement('canvas'); c.width = c.height = n; return [c, c.getContext('2d')]; }
/** 정사각 그림: 바깥은 검은 경통, 안쪽 테두리에 옅은 되비침 두 줄, 가운데 원(반지름 .485)은 투명 */
export function ringTexture(THREE, tint = [1, 1, 1], n = 1024) {
  const k = 'r' + tint; if (cache[k]) return cache[k]; const [c, x] = canvas(n), h = n / 2, R = n * .485;
  x.fillStyle = '#020203'; x.fillRect(0, 0, n, n); x.globalCompositeOperation = 'destination-out'; const g = x.createRadialGradient(h, h, R * .955, h, h, R); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(.55, 'rgba(0,0,0,.55)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.beginPath(); x.arc(h, h, R, 0, 7); x.fill();
  x.globalCompositeOperation = 'source-over'; for (const [r, a0, a1, w, al] of [[1.004, 3.6, 5.6, 2.2, .30], [1.012, .5, 1.9, 1.6, .16], [1.022, 3.9, 5.2, 5, .06]]) { x.strokeStyle = `rgba(${200 * tint[0] | 0},${214 * tint[1] | 0},${225 * tint[2] | 0},${al})`; x.lineWidth = w * n / 1024; x.beginPath(); x.arc(h, h, R * r, a0, a1); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return cache[k] = t;
}
/** 렌즈 먼지: 검은 바탕에 옅은 점과 실오라기(더하기로 겹친다) */
export function dustTexture(THREE, n = 512) {
  if (cache.d) return cache.d; const [c, x] = canvas(n); x.fillStyle = '#000'; x.fillRect(0, 0, n, n); let s = 23; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 90; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * n * .47, px = n / 2 + Math.cos(a) * d, py = n / 2 + Math.sin(a) * d, q = 1 + r() * r() * 9, al = .03 + .10 * r() * (d / n + .3), g = x.createRadialGradient(px, py, 0, px, py, q); g.addColorStop(0, `rgba(255,248,235,${al})`); g.addColorStop(.6, `rgba(255,248,235,${al * .6})`); g.addColorStop(1, 'rgba(255,248,235,0)'); x.fillStyle = g; x.fillRect(px - q, py - q, q * 2, q * 2); }
  x.lineWidth = .8; for (let i = 0; i < 6; i++) { const a = r() * 6.28, d = (.25 + r() * .2) * n, px = n / 2 + Math.cos(a) * d, py = n / 2 + Math.sin(a) * d, b = r() * 6.28, L = 10 + r() * 24; x.strokeStyle = 'rgba(255,245,230,.09)'; x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px + Math.cos(b) * L * .5 + r() * 8, py + Math.sin(b) * L * .5, px + Math.cos(b + .5) * L, py + Math.sin(b + .5) * L); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return cache.d = t;
}
/** def.scope 에 ring·dust 를 필요할 때 만들어 주는 얇은 껍질 */
export function scopeData(THREE, S) { if (!S) return null; return { ...S, get ring() { return ringTexture(THREE, S.tint); }, get ringTexture() { return ringTexture(THREE, S.tint); }, get dust() { return dustTexture(THREE); } }; }
