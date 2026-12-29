// 씨앗이 같으면 언제나 같은 난수를 주는 발생기. 시뮬레이션은 Math.random 을 쓰지 않는다.
export class Rng {
  constructor(seed = 1) { this.s = (seed >>> 0) || 1; }
  next() { let t = this.s = (this.s + 0x6D2B79F5) | 0; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  range(a, b) { return a + (b - a) * this.next(); }
  int(n) { return (this.next() * n) | 0; }
  pick(a) { return a[(this.next() * a.length) | 0]; }
  sign() { return this.next() < .5 ? -1 : 1; }
  // 표준정규분포에 가까운 값(균일 난수 3개의 합). 빠르고 꼬리가 짧아 탄이 터무니없이 빗나가지 않는다.
  gauss() { return (this.next() + this.next() + this.next() - 1.5) * 2; }
}
// 자리(x,y)마다 정해진 0~1 값
export function hash2(x, y, s = 0) { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(s | 0, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); h ^= h >>> 16; return (h >>> 0) / 4294967296; }
// 부드러운 값 잡음 0~1
export function vnoise(x, y, s = 0) {
  const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = hash2(xi, yi, s), b = hash2(xi + 1, yi, s), c = hash2(xi, yi + 1, s), d = hash2(xi + 1, yi + 1, s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
export function fbm(x, y, s = 0, oct = 3) { let a = .5, f = 1, v = 0, n = 0; for (let i = 0; i < oct; i++) { v += a * vnoise(x * f, y * f, s + i * 17); n += a; a *= .5; f *= 2.03; } return v / n; }
