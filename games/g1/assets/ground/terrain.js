// 방어선 — 땅 그림판이 쓰는 작은 계산 도구. (지형 판정과 소품 자리는 엔진의 js/sim/map.js 가 맡는다)
export const rng = seed => { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
export const hash2 = (x, y, s = 0) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(s, 1274126177) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296; };
export function vnoise(x, y, s) {                           // 부드러운 잡음 -1~1
  const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g);
  const a = hash2(i, j, s), b = hash2(i + 1, j, s), c = hash2(i, j + 1, s), d = hash2(i + 1, j + 1, s); return (a + (b - a) * f + (c - a) * g + (a - b - c + d) * f * g) * 2 - 1;
}
// 꺾은선에서 가장 가까운 곳: {d 거리, u 선을 따라간 길이, nx,ny 선에서 점으로 가는 방향, k 구간 번호}
export function nearest(x, y, pts, cum, segs, o) {
  let best = 1e18;
  for (const i of segs) {
    const a = pts[i], b = pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], l = dx * dx + dy * dy || 1, k = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / l)), ex = x - a[0] - dx * k, ey = y - a[1] - dy * k, e = ex * ex + ey * ey;
    if (e < best) { best = e; o.k = i; o.u = cum[i] + k * Math.sqrt(l); o.nx = ex; o.ny = ey; }
  }
  o.d = Math.sqrt(best); const q = o.d || 1; o.nx /= q; o.ny /= q; return o;
}
export function polyline(pts) { const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); return {pts, cum, len: cum[cum.length - 1], all: pts.slice(1).map((_, i) => i)}; }
