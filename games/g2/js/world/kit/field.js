// 전장의 땅. 눈앞은 촘촘하고 멀수록 성긴(쌍곡사인으로 늘린) 격자 하나에 높이·재질·젖음·그늘을 칠한 뒤,
// 보이는 오차에 맞춰 삼각형 수를 줄인 그물(RTIN)로 만든다. 만드는 차례: base → 강·길·참호·구덩이 → paint → 소품 놓기(contact) → finish.
import { clamp, lerp, smooth } from './noise.js';

const asinh = Math.asinh, sinh = Math.sinh;
class Axis {
  constructor(min, max, f, cell, n) {
    let lo = 1, hi = 1e6; for (let k = 0; k < 80; k++) { const A = Math.sqrt(lo * hi), d = A * (asinh((max - f) / A) - asinh((min - f) / A)) / (n - 1); if (d < cell) lo = A; else hi = A }
    const A = this.A = Math.sqrt(lo * hi); this.f = f; this.n = n; this.v0 = asinh((min - f) / A); this.v1 = asinh((max - f) / A); this.min = min; this.max = max;
    this.P = new Float32Array(n); for (let i = 0; i < n; i++) this.P[i] = this.at(i); this.P[0] = min; this.P[n - 1] = max;
  }
  at(i) { return this.f + this.A * sinh(this.v0 + (this.v1 - this.v0) * i / (this.n - 1)) }
  idx(x) { return (asinh((x - this.f) / this.A) - this.v0) / (this.v1 - this.v0) * (this.n - 1) }
  uniform() { return [this.f, this.A, this.v0, 1 / (this.v1 - this.v0)] }
}

// 점 몇 개로 준 길을 매끈하게 이어 촘촘한 점으로 바꾼다(Catmull-Rom)
export function smoothPath(pts, step = 2) {
  // 높이([x,z,y])가 있는 점과 없는 점이 섞이면, 양 끝에 다 있는 구간만 높이를 잇고 나머지는 [x,z] 로 둔다(NaN 막기)
  if (pts.some(p => p.length !== pts[0].length)) { const out = []; for (let i = 0; i < pts.length - 1; i++) { const up = pts[i].length > 2 && pts[i + 1].length > 2, cut = p => p.slice(0, up ? 3 : 2), near = (j, f) => { const p = pts[j]; return !p ? cut(f) : up && p.length < 3 ? [p[0], p[1], f[2]] : cut(p) }, A = cut(pts[i]), B = cut(pts[i + 1]), s = smoothPath([near(i - 1, A), A, B, near(i + 2, B)], step), L0 = Math.max(1, Math.ceil(Math.hypot(A[0] - near(i - 1, A)[0], A[1] - near(i - 1, A)[1]) / step)), n = Math.max(1, Math.ceil(Math.hypot(B[0] - A[0], B[1] - A[1]) / step)); out.push(...s.slice(L0, L0 + n)) } out.push(pts[pts.length - 1].slice()); return out }
  if (pts.length < 3) { const [a, b] = pts, L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(L / step)); return Array.from({ length: n + 1 }, (_, i) => a.map((v, k) => lerp(v, b[k], i / n))) }
  const out = [], P = i => pts[clamp(i, 0, pts.length - 1)], D = pts[0].length;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2), L = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]), n = Math.max(1, Math.ceil(L / step));
    for (let k = 0; k < n; k++) { const t = k / n, t2 = t * t, t3 = t2 * t, q = []; for (let d = 0; d < D; d++) q.push(.5 * (2 * p1[d] + (p2[d] - p0[d]) * t + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t2 + (3 * p1[d] - p0[d] - 3 * p2[d] + p3[d]) * t3)); out.push(q) }
  }
  out.push(pts[pts.length - 1].slice()); return out;
}
export const pathLength = p => { let L = 0; for (let i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return L };
// 길 위에서 처음부터 s 미터 간 곳의 [x, z, 방향각(three.js yaw: -Z 가 앞)]
export function alongPath(p, s) { for (let i = 1; i < p.length; i++) { const dx = p[i][0] - p[i - 1][0], dz = p[i][1] - p[i - 1][1], L = Math.hypot(dx, dz); if (s <= L || i === p.length - 1) { const t = L ? Math.min(1, s / L) : 0; return [p[i - 1][0] + dx * t, p[i - 1][1] + dz * t, Math.atan2(-dx, -dz)] } s -= L } }

export class Field {
  // x:[왼쪽,오른쪽] z:[먼 쪽(음수),뒤쪽] focus:[x,z] 가장 촘촘한 곳, cell: 그곳의 칸 크기(m)
  constructor({ n = 1025, x = [-520, 520], z = [-700, 60], focus = [0, -55], cell = .36, layers = 4 } = {}) {
    this.n = n; this.ax = new Axis(x[0], x[1], focus[0], cell, n); this.az = new Axis(z[0], z[1], focus[1], cell, n);
    const N = n * n; this.H = new Float32Array(N); this.W = Array.from({ length: layers }, () => new Float32Array(N)); this.W[0].fill(1);
    this.wet = new Float32Array(N); this.ao = new Float32Array(N).fill(1); this.tint = new Float32Array(N); this.burn = new Float32Array(N); this.ru = new Float32Array(N).fill(9); this.rm = new Float32Array(N);
    this._d = new Float32Array(N); this._s = new Float32Array(N); this._u = new Float32Array(N); this._hh = new Float32Array(N); this._tag = new Int32Array(N); this._t = 0; this.waterY = null; this.fine = new Uint8Array(N); // fine: 소품이 닿아 높이가 정확해야 하는 칸
  }
  get X() { return this.ax.P } get Z() { return this.az.P }
  // 높이 채우기: fn(x,z) -> y
  base(fn) { const { n, H, X, Z } = this; for (let j = 0, k = 0; j < n; j++) { const z = Z[j]; for (let i = 0; i < n; i++, k++) H[k] = fn(X[i], z) } return this }
  each(fn) { const { n, X, Z } = this; for (let j = 0, k = 0; j < n; j++) { const z = Z[j]; for (let i = 0; i < n; i++, k++) fn(k, X[i], z) } return this }
  // 직사각형 안의 칸만
  rect(x0, z0, x1, z1, fn) { const { n, X, Z, ax, az } = this, i0 = Math.max(0, Math.floor(ax.idx(Math.max(x0, ax.min)))), i1 = Math.min(n - 1, Math.ceil(ax.idx(Math.min(x1, ax.max)))), j0 = Math.max(0, Math.floor(az.idx(Math.max(z0, az.min)))), j1 = Math.min(n - 1, Math.ceil(az.idx(Math.min(z1, az.max)))); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) fn(j * n + i, X[i], Z[j]) }
  // 길을 따라 반경 R 안의 칸마다 fn(k, 거리, 처음부터의 길이, 오른쪽 부호 붙은 거리, 길 위 높이(점의 셋째 값))
  alongCells(path, R, fn) {
    const { _d: D, _s: S, _u: U, _hh: HH, _tag: G } = this, t = ++this._t, list = []; let acc = 0;
    for (let q = 1; q < path.length; q++) {
      const a = path[q - 1], b = path[q], dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1e-6, ux = dx / L, uz = dz / L, y0 = a[2] || 0, y1 = b[2] || 0;
      this.rect(Math.min(a[0], b[0]) - R, Math.min(a[1], b[1]) - R, Math.max(a[0], b[0]) + R, Math.max(a[1], b[1]) + R, (k, x, z) => {
        const px = x - a[0], pz = z - a[1], s = clamp(px * ux + pz * uz, 0, L), ex = px - ux * s, ez = pz - uz * s, d = Math.hypot(ex, ez); if (d > R) return;
        if (G[k] !== t) { G[k] = t; D[k] = 1e9; list.push(k) }
        if (d < D[k]) { D[k] = d; S[k] = acc + s; U[k] = (ux * pz - uz * px) >= 0 ? d : -d; HH[k] = y0 + (y1 - y0) * s / L }
      }); acc += L;
    }
    for (const k of list) fn(k, D[k], S[k], U[k], HH[k]); return this;
  }
  paint(k, layer, a) { if (a <= 0) return; if (a > 1) a = 1; const W = this.W, b = 1 - a; for (let l = 0; l < W.length; l++) W[l][k] = W[l][k] * b + (l === layer ? a : 0) }
  // 길: 비탈을 깎고 메워 평평하게, 바퀴 자국과 젖은 웅덩이가 생긴다. path 점에 셋째 값(y)을 주면 그 높이로, 없으면 땅을 따라간다.
  road(path, { width = 5, shoulder = 5, layer = 1, wet = .35, ruts = 1, cut = 1, smoothY = 14, crown = .06, paint = 1 } = {}) {
    const p = smoothPath(path, 2); if (p[0].length < 3) { const h = p.map(q => this.heightAt(q[0], q[1])), m = Math.round(smoothY / 2); p.forEach((q, i) => { let s = 0, c = 0; for (let k = -m; k <= m; k++) { const w = m + 1 - Math.abs(k), v = h[clamp(i + k, 0, h.length - 1)]; s += v * w; c += w } q[2] = s / c }) }
    const w = width / 2, H = this.H;
    this.alongCells(p, w + shoulder + 2, (k, d, s, u, y) => {
      const e = 1 - smooth(w, w + shoulder, d); H[k] = lerp(H[k], y + crown * (1 - Math.min(1, d / w)) , e * cut);
      const a = 1 - smooth(w - .5, w + .9, d); this.paint(k, layer, a * paint); this.ru[k] = u; this.rm[k] = Math.max(this.rm[k], a * ruts); this.wet[k] = Math.max(this.wet[k], a * wet);
    }); return p;
  }
  // 물길: 물 높이 y 아래로 바닥을 판다
  river(path, { width = 60, depth = 2.2, y = 0, bank = 12, bed = 2, noise = null, wetBank = 5 } = {}) {
    const p = smoothPath(path, 4), w = width / 2, H = this.H;
    this.alongCells(p, w + bank + wetBank + 4, (k, d, s) => {
      const x = this.X[k % this.n], z = this.Z[(k / this.n) | 0], q = d + (noise ? noise(x, z) : 0), t = smooth(w + bank, w * .55, q), target = y - depth;
      const h = lerp(H[k], Math.min(H[k], target), t); H[k] = h; const nearW = 1 - smooth(.05, 1.4, h - y); this.wet[k] = Math.max(this.wet[k], nearW * .9); this.paint(k, bed, clamp(nearW * 1.2));
    }); return p;
  }
  crater(x, z, r = 2, depth = .8, { rim = .28, wet = .5, layer = null, burn = .55 } = {}) {
    const H = this.H, R = r * 2.1; this.rect(x - R, z - R, x + R, z + R, (k, X, Z) => { const d = Math.hypot(X - x, Z - z) / r; if (d > 2.1) return; const bowl = d < 1 ? -(1 - d * d) * depth : 0, lip = Math.exp(-((d - 1.12) ** 2) / .06) * depth * rim; H[k] += bowl + lip; if (d < 1.9) { const a = 1 - smooth(.9, 1.9, d); if (layer !== null) this.paint(k, layer, a); this.burn[k] = Math.max(this.burn[k], a * burn); if (d < .75) this.wet[k] = Math.max(this.wet[k], wet * (1 - smooth(.35, .75, d)) * 1.3) } }); return this;
  }
  // 참호: 폭 w, 깊이 d, 양쪽 흙둔덕
  trench(path, { width = 1.1, depth = 1.5, berm = .5, bermW = 1.5, layer = 0, wet = .4 } = {}) {
    const p = smoothPath(path, 1), H = this.H, w = width / 2;
    this.alongCells(p, w + bermW * 2 + 1, (k, d) => { const cut = 1 - smooth(w, w + .34, d), b = Math.exp(-(((d - w - bermW * .62) / (bermW * .5)) ** 2)) * berm; H[k] += b * (1 - cut) - depth * cut; this.paint(k, layer, 1 - smooth(w + bermW, w + bermW * 2, d)); this.wet[k] = Math.max(this.wet[k], cut * wet); this.ao[k] *= 1 - .45 * cut }); return p;
  }
  // 집터처럼 평평하게
  flat(x, z, hx, hz, yaw = 0, { soft = 3, y = null, layer = null, k: str = 1 } = {}) {
    const c = Math.cos(yaw), s = Math.sin(yaw), R = Math.hypot(hx, hz) + soft; if (y === null) y = this.heightAt(x, z);
    this.rect(x - R, z - R, x + R, z + R, (k, X, Z) => { const px = X - x, pz = Z - z, a = Math.abs(px * c - pz * s) - hx, b = Math.abs(px * s + pz * c) - hz, d = Math.hypot(Math.max(a, 0), Math.max(b, 0)), t = 1 - smooth(0, soft, d); this.H[k] = lerp(this.H[k], y, t * str); if (layer !== null) this.paint(k, layer, t) }); return y;
  }
  // 소품이 땅에 닿은 자리의 그늘(사각 발자국). 부드러운 그림자 대신 늘 보이는 접지감을 준다.
  contact(x, z, hx, hz, yaw = 0, k0 = .55, soft = .9) {
    const c = Math.cos(yaw), s = Math.sin(yaw), R = Math.hypot(hx, hz) + soft; this.rect(x - R, z - R, x + R, z + R, (k, X, Z) => { const px = X - x, pz = Z - z, a = Math.abs(px * c - pz * s) - hx, b = Math.abs(px * s + pz * c) - hz, d = Math.hypot(Math.max(a, 0), Math.max(b, 0)); if (d < soft) { this.ao[k] *= 1 - k0 * (1 - d / soft) ** 1.5; this.fine[k] = 255 } });
  }
  dot(x, z, r, fn) { this.rect(x - r, z - r, x + r, z + r, (k, X, Z) => { const d = Math.hypot(X - x, Z - z) / r; if (d < 1) fn(k, 1 - d * d * (3 - 2 * d), X, Z) }) }
  heightAt(x, z) {
    const n = this.n, H = this.H; let u = this.ax.idx(clamp(x, this.ax.min, this.ax.max)), v = this.az.idx(clamp(z, this.az.min, this.az.max)); let i = u | 0, j = v | 0; if (i > n - 2) i = n - 2; if (j > n - 2) j = n - 2; if (i < 0) i = 0; if (j < 0) j = 0;
    const X = this.ax.P, Z = this.az.P, fx = (x - X[i]) / (X[i + 1] - X[i]), fz = (z - Z[j]) / (Z[j + 1] - Z[j]), k = j * n + i; return (H[k] + (H[k + 1] - H[k]) * fx) * (1 - fz) + (H[k + n] + (H[k + n + 1] - H[k + n]) * fx) * fz;
  }
  normalAt(x, z, e = .4) { const a = this.heightAt(x - e, z), b = this.heightAt(x + e, z), c = this.heightAt(x, z - e), d = this.heightAt(x, z + e), nx = (a - b) / (2 * e), nz = (c - d) / (2 * e), l = Math.hypot(nx, 1, nz); return [nx / l, 1 / l, nz / l] }
  layerAt(x, z) { const n = this.n, i = clamp(Math.round(this.ax.idx(x)), 0, n - 1), j = clamp(Math.round(this.az.idx(z)), 0, n - 1), k = j * n + i; let b = 0; for (let l = 1; l < this.W.length; l++) if (this.W[l][k] > this.W[b][k]) b = l; return b }
  slope() { // 기울기(0..1)와 오목함을 미리 구한다
    const { n, H, X, Z } = this, N = n * n, sx = this.sx = new Float32Array(N), sz = this.sz = new Float32Array(N);
    for (let j = 0, k = 0; j < n; j++) { const j0 = Math.max(0, j - 1), j1 = Math.min(n - 1, j + 1), dz = 1 / (Z[j1] - Z[j0]); for (let i = 0; i < n; i++, k++) { const i0 = i ? i - 1 : 0, i1 = i < n - 1 ? i + 1 : i; sx[k] = (H[j * n + i1] - H[j * n + i0]) / (X[i1] - X[i0]); sz[k] = (H[j1 * n + i] - H[j0 * n + i]) * dz } } return this;
  }
  cavity(r = 6, k0 = .28) { // 둘레보다 낮은 곳은 어둡게
    const { n, H } = this, N = n * n, A = new Float32Array(N), B = new Float32Array(N), w = 1 / (2 * r + 1);
    for (let j = 0; j < n; j++) { let s = 0; const o = j * n; for (let i = -r; i <= r; i++) s += H[o + clamp(i, 0, n - 1)]; for (let i = 0; i < n; i++) { A[o + i] = s * w; s += H[o + Math.min(n - 1, i + r + 1)] - H[o + Math.max(0, i - r)] } }
    for (let i = 0; i < n; i++) { let s = 0; for (let j = -r; j <= r; j++) s += A[clamp(j, 0, n - 1) * n + i]; for (let j = 0; j < n; j++) { B[j * n + i] = s * w; s += A[Math.min(n - 1, j + r + 1) * n + i] - A[Math.max(0, j - r) * n + i] } }
    for (let k = 0; k < N; k++) { const d = B[k] - H[k]; if (d > 0) this.ao[k] *= 1 / (1 + d * k0 * 6 / r * 2) } return this;
  }
  // 그물 만들기: tol(x,z) = 그 자리에서 참을 수 있는 높이 오차(m)
  mesh(tol) {
    const { n, H, X, Z } = this, T = n - 1, E = new Float32Array(n * n), at = (x, y) => (x < 0 || y < 0 || x > T || y > T) ? 0 : E[y * n + x];
    const fine = this.fine, own = (k, a, b, t, x, y) => Math.abs(H[a] + (H[b] - H[a]) * t - H[k]) / tol(X[x], Z[y], H[k], fine[k] / 255);
    for (let s = 1; s <= T / 2; s *= 2) {
      const h = s >> 1;
      for (let y = 0; y <= T; y += s) { const odd = (y / s) & 1; for (let x = odd ? 0 : s; x <= T; x += 2 * s) { // 축에 나란한 빗변의 가운데
        const k = y * n + x; let e = odd ? own(k, k - s * n, k + s * n, (Z[y] - Z[y - s]) / (Z[y + s] - Z[y - s]), x, y) : own(k, k - s, k + s, (X[x] - X[x - s]) / (X[x + s] - X[x - s]), x, y);
        if (h) e = Math.max(e, at(x - h, y - h), at(x + h, y - h), at(x - h, y + h), at(x + h, y + h)); E[k] = e } }
      for (let y = s; y <= T; y += 2 * s) for (let x = s; x <= T; x += 2 * s) { // 대각 빗변의 가운데
        const px = ((x + s) / (2 * s)) & 1 ? x + s : x - s, py = ((y + s) / (2 * s)) & 1 ? y + s : y - s, qx = 2 * x - px, qy = 2 * y - py, k = y * n + x, t = .5 * ((X[x] - X[px]) / (X[qx] - X[px]) + (Z[y] - Z[py]) / (Z[qy] - Z[py]));
        E[k] = Math.max(own(k, py * n + px, qy * n + qx, t, x, y), at(x - s, y), at(x + s, y), at(x, y - s), at(x, y + s)) }
    }
    const id = new Int32Array(n * n).fill(-1), vx = [], ix = []; const v = (x, y) => { const k = y * n + x; if (id[k] < 0) { id[k] = vx.length / 3; vx.push(X[x], H[k], Z[y]) } return id[k] };
    const go = (ax, ay, bx, by, cx, cy) => { const mx = (ax + bx) >> 1, my = (ay + by) >> 1; if (Math.abs(ax - cx) + Math.abs(ay - cy) > 1 && E[my * n + mx] > 1) { go(cx, cy, ax, ay, mx, my); go(bx, by, cx, cy, mx, my) } else ix.push(v(ax, ay), v(bx, by), v(cx, cy)) };
    go(0, 0, T, T, T, 0); go(T, T, 0, 0, 0, T); return { err: E, position: new Float32Array(vx), index: vx.length / 3 > 65535 ? new Uint32Array(ix) : new Uint16Array(ix) };
  }
  // 화면에 그려진 그물의 높이(발이 뜨거나 묻히지 않게). mesh() 가 돌려준 err 를 this.E 에 넣은 뒤 쓴다
  // 세모를 고르는 일은 격자 번호(칸 사이는 곧은 비율)로 한다: 간격이 고르지 않아 세계 좌표로 가르면 큰 대각선 둘레에서 엉뚱한 세모를 고른다. 맞는지 재기: tools/g2/env/mesh_y.mjs
  meshHeightAt(x, z) {
    const E = this.E; if (!E) return this.heightAt(x, z); const { n, H, X, Z } = this, T = n - 1; x = clamp(x, this.ax.min, this.ax.max); z = clamp(z, this.az.min, this.az.max);
    const at = (P, q, c) => { let i = clamp(q | 0, 0, n - 2); while (i > 0 && c < P[i]) i--; while (i < n - 2 && c > P[i + 1]) i++; return i + (c - P[i]) / (P[i + 1] - P[i]) }, u = at(X, this.ax.idx(x), x), v = at(Z, this.az.idx(z), z);
    let ax = 0, ay = 0, bx = T, by = T, cx = T, cy = 0; if (u < v) { ax = T; ay = T; bx = 0; by = 0; cx = 0; cy = T }
    for (let q = 0; q < 40; q++) { const mx = (ax + bx) >> 1, my = (ay + by) >> 1; if (!(Math.abs(ax - cx) + Math.abs(ay - cy) > 1 && E[my * n + mx] > 1)) break; const px = mx - cx, pz = my - cy, s = px * (v - cy) - pz * (u - cx), sa = px * (ay - cy) - pz * (ax - cx); const ox = cx, oy = cy; cx = mx; cy = my; if (s * sa >= 0) { bx = ax; by = ay; ax = ox; ay = oy } else { ax = bx; ay = by; bx = ox; by = oy } }
    const x1 = X[ax], z1 = Z[ay], x2 = X[bx], z2 = Z[by], x3 = X[cx], z3 = Z[cy], d = (z2 - z3) * (x1 - x3) + (x3 - x2) * (z1 - z3) || 1e-9, l1 = ((z2 - z3) * (x - x3) + (x3 - x2) * (z - z3)) / d, l2 = ((z3 - z1) * (x - x3) + (x1 - x3) * (z - z3)) / d; return l1 * H[ay * n + ax] + l2 * H[by * n + bx] + (1 - l1 - l2) * H[cy * n + cx];
  }
  // 그림판(셰이더가 읽는 조절 그림) 세 장의 바이트
  control() {
    const { n, W, H } = this, N = n * n, a = new Uint8Array(N * 4), b = new Uint8Array(N * 4), c = new Uint8Array(N * 4), L = W.length, wy = this.waterY;
    for (let k = 0, q = 0; k < N; k++, q += 4) {
      let s = 1e-6; for (let l = 0; l < L; l++) s += W[l][k]; for (let l = 0; l < 4; l++) a[q + l] = l < L ? W[l][k] / s * 255 + .5 : 0;
      const x = -this.sx[k], z = -this.sz[k], m = 1 / Math.sqrt(1 + x * x + z * z); b[q] = (x * m * .5 + .5) * 255 + .5; b[q + 1] = (z * m * .5 + .5) * 255 + .5; b[q + 2] = clamp(this.ao[k]) * 255; b[q + 3] = clamp(this.wet[k]) * 255;
      c[q] = clamp(this.ru[k] / 8 + .5) * 255 + .5; c[q + 1] = clamp(this.rm[k]) * 255; c[q + 2] = clamp(this.tint[k] * .5 + .5) * 255; c[q + 3] = clamp(this.burn[k]) * 255;
    }
    let depth = null; if (wy !== null) { depth = new Uint8Array(N); for (let k = 0; k < N; k++) depth[k] = clamp((wy - H[k]) / 4 + .25) * 255 } // 0.25 = 물가, 1 = 3m 깊이
    return { weights: a, normal: b, aux: c, depth };
  }
  free() { this._d = this._s = this._u = this._hh = this._tag = this.sx = this.sz = this.ru = this.rm = this.tint = this.burn = null }
}
