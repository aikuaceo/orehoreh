// 씨앗이 같은 난수와 2차원 노이즈. 전장을 늘 같은 모양으로 만든다.
export function rng(seed = 1) {
  let a = (seed >>> 0) || 1;
  const f = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 };
  f.range = (lo, hi) => lo + (hi - lo) * f();
  f.int = (lo, hi) => Math.floor(lo + (hi - lo + 1) * f());
  f.pick = arr => arr[Math.floor(f() * arr.length) % arr.length];
  f.sign = () => (f() < .5 ? -1 : 1);
  f.gauss = () => { let u = 0; while (u < 1e-6) u = f(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.2831853 * f()) };
  f.fork = k => rng((a ^ Math.imul(k + 1, 0x9E3779B1)) >>> 0);
  return f;
}
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t) };
// 값이 매끈하게 큰 쪽/작은 쪽을 고르는 함수(언덕과 골짜기를 이을 때)
export const smin = (a, b, k) => { const h = clamp(.5 + .5 * (b - a) / k); return lerp(b, a, h) - k * h * (1 - h) };
export const smax = (a, b, k) => -smin(-a, -b, k);

export function makeNoise(seed = 7) {
  const r = rng(seed), p = new Uint8Array(512), gx = new Float32Array(512), gy = new Float32Array(512);
  const q = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [q[i], q[j]] = [q[j], q[i]] }
  for (let i = 0; i < 512; i++) { p[i] = q[i & 255]; const t = p[i] / 256 * 6.2831853; gx[i] = Math.cos(t); gy[i] = Math.sin(t) }
  // 기울기 노이즈, 대략 -1..1
  function n2(x, y) {
    const xf = Math.floor(x), yf = Math.floor(y), X = xf & 255, Y = yf & 255; x -= xf; y -= yf;
    const u = x * x * x * (x * (x * 6 - 15) + 10), v = y * y * y * (y * (y * 6 - 15) + 10);
    const a = p[X] + Y, b = p[X + 1] + Y;
    const g00 = p[a], g10 = p[b], g01 = p[a + 1], g11 = p[b + 1];
    const n00 = gx[g00] * x + gy[g00] * y, n10 = gx[g10] * (x - 1) + gy[g10] * y, n01 = gx[g01] * x + gy[g01] * (y - 1), n11 = gx[g11] * (x - 1) + gy[g11] * (y - 1);
    const i = n00 + u * (n10 - n00), j = n01 + u * (n11 - n01);
    return (i + v * (j - i)) * 1.5;
  }
  function fbm(x, y, o = 4, g = .5) { let s = 0, a = 1, t = 0; for (let i = 0; i < o; i++) { s += a * n2(x, y); t += a; a *= g; const nx = x * 1.62 + y * 1.18 + 13.7; y = -x * 1.18 + y * 1.62 - 7.3; x = nx } return s / t }
  // 능선처럼 뾰족한 노이즈, 0..1
  function ridge(x, y, o = 4, g = .5) { let s = 0, a = 1, t = 0, w = 1; for (let i = 0; i < o; i++) { let n = 1 - Math.abs(n2(x, y)); n *= n; s += a * n * w; t += a; w = clamp(n * 1.6); a *= g; const nx = x * 1.62 + y * 1.18 + 5.1; y = -x * 1.18 + y * 1.62 + 9.2; x = nx } return s / t }
  // 세포 노이즈(가장 가까운 점까지 거리)
  function cell(x, y) { const X = Math.floor(x), Y = Math.floor(y); let d = 9; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const h = p[(p[(X + i) & 255] + Y + j) & 255], hx = X + i + h / 256, hy = Y + j + p[h + 1] / 256, e = (hx - x) ** 2 + (hy - y) ** 2; if (e < d) d = e } return Math.sqrt(d) }
  return { n2, fbm, ridge, cell };
}
