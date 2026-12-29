// 코드로 만드는 모양(판자, 통나무, 상자, 관, 띠…)을 한 덩어리로 모으는 도구.
// 꼭짓점마다 위치·법선·UV(미터)·색(rgb 물들임, a 그늘)·재질 번호를 갖는다. 재질 이름은 kit/surf.js 의 표를 쓴다.
export class Geo {
  constructor() { this.p = []; this.n = []; this.t = []; this.c = []; this.l = []; this.i = []; this.m = null; this.layer = 'wood'; this.col = [1, 1, 1]; this.aoV = 1 }
  get count() { return this.p.length / 3 }
  set(layer, col = null, ao = null) { this.layer = layer; if (col) this.col = col; if (ao !== null) this.aoV = ao; return this }
  // 뒤따르는 점에 적용할 자리(이동·회전 yaw·기울기)
  at(x = 0, y = 0, z = 0, yaw = 0, pitch = 0, roll = 0, s = 1) { const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(roll), sr = Math.sin(roll); // Y * X * Z
    this.m = [(cy * cr + sy * sp * sr) * s, (cp * sr) * s, (-sy * cr + cy * sp * sr) * s, (-cy * sr + sy * sp * cr) * s, (cp * cr) * s, (sy * sr + cy * sp * cr) * s, (sy * cp) * s, (-sp) * s, (cy * cp) * s, x, y, z]; return this }
  id() { this.m = null; return this }
  v(x, y, z, nx, ny, nz, u, w, ao = 1) { const m = this.m; if (m) { const X = m[0] * x + m[3] * y + m[6] * z + m[9], Y = m[1] * x + m[4] * y + m[7] * z + m[10], Z = m[2] * x + m[5] * y + m[8] * z + m[11]; const a = m[0] * nx + m[3] * ny + m[6] * nz, b = m[1] * nx + m[4] * ny + m[7] * nz, c = m[2] * nx + m[5] * ny + m[8] * nz, l = Math.hypot(a, b, c) || 1; x = X; y = Y; z = Z; nx = a / l; ny = b / l; nz = c / l } this.p.push(x, y, z); this.n.push(nx, ny, nz); this.t.push(u, w); this.c.push(this.col[0], this.col[1], this.col[2], ao * this.aoV); this.l.push(this.layer); return this.p.length / 3 - 1 }
  tri(a, b, c) { this.i.push(a, b, c) }
  // 네 점(반시계) 판. uv 는 실제 길이(m). ao 는 점마다 줄 수 있다.
  quad(a, b, c, d, { ao = [1, 1, 1, 1], uo = 0, vo = 0, flip = false } = {}) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; const L = Math.hypot(ux, uy, uz), H = Math.hypot(vx, vy, vz);
    const T = flip ? [[0, 0], [0, L], [H, L], [H, 0]] : [[0, 0], [L, 0], [L, H], [0, H]], i = [a, b, c, d].map((q, k) => this.v(q[0], q[1], q[2], nx, ny, nz, T[k][0] + uo, T[k][1] + vo, ao[k])); this.i.push(i[0], i[1], i[2], i[0], i[2], i[3]); return this }
  // 상자: 가운데 x,z 바닥 y. 길이 방향으로 나뭇결이 가도록 long 축을 고른다.
  box(x, y, z, w, h, d, { long = null, uo = 0, ao0 = 1, faces = 'tbnsew', bev = 0 } = {}) {
    const X = w / 2, Z = d / 2, L = long || (w >= d && w >= h ? 'x' : d >= h ? 'z' : 'y'); const P = (a, b, c) => [x + a * X, y + (b + 1) / 2 * h, z + c * Z]; const o = { uo }, lo = [ao0, ao0, 1, 1];
    if (faces.includes('s')) this.quad(P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1), { ...o, ao: lo, flip: L === 'y' });
    if (faces.includes('n')) this.quad(P(1, -1, -1), P(-1, -1, -1), P(-1, 1, -1), P(1, 1, -1), { ...o, ao: lo, flip: L === 'y', vo: .37 });
    if (faces.includes('e')) this.quad(P(1, -1, 1), P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), { ...o, ao: lo, flip: L === 'y', vo: .71 });
    if (faces.includes('w')) this.quad(P(-1, -1, -1), P(-1, -1, 1), P(-1, 1, 1), P(-1, 1, -1), { ...o, ao: lo, flip: L === 'y', vo: .13 });
    if (faces.includes('t')) this.quad(P(-1, 1, 1), P(1, 1, 1), P(1, 1, -1), P(-1, 1, -1), { ...o, flip: L === 'z', vo: .53 });
    if (faces.includes('b')) this.quad(P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1), { ...o, ao: [ao0, ao0, ao0, ao0], flip: L === 'z' }); return this }
  // 두 점을 잇는 각재
  beam(a, b, w, h = w, { roll = 0, ao0 = 1, uo = 0 } = {}) { const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz) || 1e-6, f = [dx / L, dy / L, dz / L]; if (L < 1e-4) return this; let r = Math.abs(f[1]) > .98 ? [1, 0, 0] : [f[2], 0, -f[0]]; const rl = Math.hypot(...r); r = r.map(v => v / rl); let u = [f[1] * r[2] - f[2] * r[1], f[2] * r[0] - f[0] * r[2], f[0] * r[1] - f[1] * r[0]]; if (u[1] < 0 || (Math.abs(u[1]) < .02 && u[0] < 0)) u = u.map(v => -v); if (roll) { const c = Math.cos(roll), s = Math.sin(roll), r2 = r.map((v, i) => v * c + u[i] * s); u = u.map((v, i) => v * c - r[i] * s); r = r2 }
    const q = (e, i, j) => [0, 1, 2].map(k => (e ? b[k] : a[k]) + r[k] * i * w / 2 + u[k] * j * h / 2); const F = (p0, p1, p2, p3, vo) => { const n = this.count; const nrm = (() => { const A = p1.map((v, k) => v - p0[k]), B = p3.map((v, k) => v - p0[k]); let N = [A[1] * B[2] - A[2] * B[1], A[2] * B[0] - A[0] * B[2], A[0] * B[1] - A[1] * B[0]]; const mid = p0.map((v, k) => (v + p2[k]) / 2 - (a[k] + b[k]) / 2); if (N[0] * mid[0] + N[1] * mid[1] + N[2] * mid[2] < 0) return true; return false })(); nrm ? this.quad(p0, p3, p2, p1, { flip: true, uo, vo }) : this.quad(p0, p1, p2, p3, { uo, vo }) };
    F(q(0, -1, 1), q(1, -1, 1), q(1, 1, 1), q(0, 1, 1), 0); F(q(0, 1, -1), q(1, 1, -1), q(1, -1, -1), q(0, -1, -1), .3); F(q(0, 1, 1), q(1, 1, 1), q(1, 1, -1), q(0, 1, -1), .6); F(q(0, -1, -1), q(1, -1, -1), q(1, -1, 1), q(0, -1, 1), .9); F(q(0, -1, -1), q(0, -1, 1), q(0, 1, 1), q(0, 1, -1), .2); F(q(1, -1, -1), q(1, 1, -1), q(1, 1, 1), q(1, -1, 1), .4); return this }
  // 점들을 잇는 관(통나무·전선·가지). r 은 수 또는 t->반지름
  tube(pts, r, { seg = 6, cap = true, us = 1, ao = () => 1, twist = 0 } = {}) {
    const n = pts.length, R = typeof r === 'function' ? r : () => r, base = this.count; let L = 0, pr = null; for (let k = 0; k < n; k++) { const a = pts[Math.max(0, k - 1)], b = pts[Math.min(n - 1, k + 1)], f = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], fl = Math.hypot(...f) || 1; for (let q = 0; q < 3; q++) f[q] /= fl; if (k) L += Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1], pts[k][2] - pts[k - 1][2]);
      let u = pr || (Math.abs(f[1]) > .9 ? [1, 0, 0] : [0, 1, 0]); const d = u[0] * f[0] + u[1] * f[1] + u[2] * f[2]; u = u.map((v, q) => v - f[q] * d); const ul = Math.hypot(...u) || 1; u = u.map(v => v / ul); pr = u; const w = [f[1] * u[2] - f[2] * u[1], f[2] * u[0] - f[0] * u[2], f[0] * u[1] - f[1] * u[0]], rad = R(k / (n - 1)), A = ao(k / (n - 1));
      for (let s = 0; s <= seg; s++) { const t = s / seg * 6.2831853 + twist * k, c = Math.cos(t), q = Math.sin(t), nx = u[0] * c + w[0] * q, ny = u[1] * c + w[1] * q, nz = u[2] * c + w[2] * q; this.v(pts[k][0] + nx * rad, pts[k][1] + ny * rad, pts[k][2] + nz * rad, nx, ny, nz, s / seg * Math.max(.1, 6.283 * R(0)) * us, L * us, A) } }
    for (let k = 0; k < n - 1; k++) for (let s = 0; s < seg; s++) { const a = base + k * (seg + 1) + s, b = a + 1, c = a + seg + 1, d = c + 1; this.i.push(a, b, c, b, d, c) }
    if (cap) for (const e of [0, n - 1]) { const P = pts[e], Q = pts[e ? n - 2 : 1], f = [P[0] - Q[0], P[1] - Q[1], P[2] - Q[2]], fl = Math.hypot(...f) || 1, c0 = this.v(P[0], P[1], P[2], f[0] / fl, f[1] / fl, f[2] / fl, .5 * R(e ? 1 : 0), .5 * R(e ? 1 : 0), 1), ring = []; for (let s = 0; s <= seg; s++) { const k = (base + e * (seg + 1) + s) * 3; const t = s / seg * 6.283, rr = R(e ? 1 : 0); const sm = this.m; this.m = null; ring.push(this.v(this.p[k], this.p[k + 1], this.p[k + 2], this.n[c0 * 3], this.n[c0 * 3 + 1], this.n[c0 * 3 + 2], .5 * rr + Math.cos(t) * rr, .5 * rr + Math.sin(t) * rr, 1)); this.m = sm } for (let s = 0; s < seg; s++) e ? this.i.push(c0, ring[s], ring[s + 1]) : this.i.push(c0, ring[s + 1], ring[s]) } return this }
  // 세로 원통·원뿔
  cyl(x, y, z, r0, r1, h, seg = 10, opt = {}) { return this.tube([[x, y, z], [x, y + h, z]], t => r0 + (r1 - r0) * t, { seg, ...opt }) }
  done() { const n = this.count; return { position: new Float32Array(this.p), normal: new Float32Array(this.n), uv: new Float32Array(this.t), color: new Float32Array(this.c), layer: this.l, index: n > 65535 ? new Uint32Array(this.i) : new Uint16Array(this.i), count: n } }
}
