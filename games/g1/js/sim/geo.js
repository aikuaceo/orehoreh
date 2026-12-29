// 평면 기하 도우미. 모두 px 단위의 순수 함수. DOM 을 쓰지 않는다.
export const TAU = Math.PI * 2;
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const lerp = (a, b, t) => a + (b - a) * t;
// 두 각의 차이(-π~π)
export function angDiff(a, b) { let d = (a - b) % TAU; if (d > Math.PI) d -= TAU; else if (d < -Math.PI) d += TAU; return d; }
export function turnTo(a, b, max) { const d = angDiff(b, a); return Math.abs(d) <= max ? b : a + Math.sign(d) * max; }

// 점에서 선분까지 거리의 제곱
export function segDist2(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy; let k = l > 0 ? ((px - ax) * dx + (py - ay) * dy) / l : 0; k = k < 0 ? 0 : k > 1 ? 1 : k;
  const ex = px - ax - dx * k, ey = py - ay - dy * k; return ex * ex + ey * ey;
}
export function lineDist(px, py, pts) { let d = 1e18; for (let i = 1; i < pts.length; i++) d = Math.min(d, segDist2(px, py, pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1])); return Math.sqrt(d); }
export function inPoly(x, y, p) { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; }
export function bbox(pts) { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of pts) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } return [x0, y0, x1, y1]; }
export function polyArea(p) { let a = 0; for (let i = 0, j = p.length - 1; i < p.length; j = i++) a += (p[j][0] + p[i][0]) * (p[j][1] - p[i][1]); return Math.abs(a / 2); }

// 꺾은선을 부드러운 곡선으로 잇고 step px 간격의 점으로 다시 나눈다(캣멀-롬).
export function smoothLine(pts, step = 14, closed = false) {
  const n = pts.length; if (n < 3 && !closed) return resample(pts, step);
  const out = [], P = i => closed ? pts[((i % n) + n) % n] : pts[clamp(i, 0, n - 1)], m = closed ? n : n - 1;
  for (let i = 0; i < m; i++) {
    const a = P(i - 1), b = P(i), c = P(i + 1), d = P(i + 2), L = Math.hypot(c[0] - b[0], c[1] - b[1]), k = Math.max(1, Math.round(L / step));
    for (let j = 0; j < k; j++) {
      const t = j / k, t2 = t * t, t3 = t2 * t, f = q => .5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t3);
      out.push([f(0), f(1)]);
    }
  }
  if (!closed) out.push([...pts[n - 1]]); return out;
}
export function resample(pts, step) {
  const out = []; for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.round(L / step)); for (let j = 0; j < k; j++) out.push([a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k]); }
  out.push([...pts[pts.length - 1]]); return out;
}
// 꺾은선을 길이 len 안팎의 토막으로 나눈다 → [{x,y,ang,len}]
export function segments(pts, len) {
  const out = []; for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L < 4) continue; const n = Math.max(1, Math.round(L / len)), ang = Math.atan2(b[1] - a[1], b[0] - a[0]); for (let j = 0; j < n; j++) { const k = (j + .5) / n; out.push({x: a[0] + (b[0] - a[0]) * k, y: a[1] + (b[1] - a[1]) * k, ang, len: L / n}); } }
  return out;
}
