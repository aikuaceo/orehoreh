// 먼 집의 속(마루·칸막이·부스러기)을 버린다. k.flush 와 cullAlong 앞에 한 번: hollow(k, { from: 80, inset: 1.4 }). 겉벽·지붕·뒷벽 안쪽은 남아 창으로 하늘이 비치지 않는다.
export function hollow(k, { from = 80, inset = 1.4, minH = 5, skip = [] } = {}) {
  const [ex, ey, ez] = k.eye || [0, 1.6, 0], ids = new Map(Object.entries(k.models || {}).map(([n, m]) => [m, n])); let n0 = 0, n1 = 0;
  for (const [name, b] of Object.entries(k.batches)) { if (name.startsWith('nest')) continue; for (const part of b.parts) {
    const { g, m } = part, id = ids.get(g); if (!id || !g.hi || g.hi[1] - g.lo[1] < minH || g.hi[0] - g.lo[0] < 6 || skip.includes(id)) continue; const e = m?.elements; if (!e || Math.hypot(e[12] - ex, e[13] - ey, e[14] - ez) < from) continue;
    const p = g.position, I = g.index, out = [], ps = g.posScale; if (ps) continue; const x0 = g.lo[0] + inset, x1 = g.hi[0] - inset, z0 = g.lo[2] + inset, z1 = g.hi[2] - inset, y1 = g.hi[1] - 1.9; n0 += I.length / 3;
    for (let t = 0; t < I.length; t += 3) { const a = I[t] * 3, q = I[t + 1] * 3, c = I[t + 2] * 3, X = (p[a] + p[q] + p[c]) / 3, Y = (p[a + 1] + p[q + 1] + p[c + 1]) / 3, Z = (p[a + 2] + p[q + 2] + p[c + 2]) / 3;
      if (X > x0 && X < x1 && Z > z0 && Z < z1 && Y < y1 && Y > .5) { const ux = p[q] - p[a], uy = p[q + 1] - p[a + 1], uz = p[q + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, s = ny / (Math.hypot(nx, ny, nz) || 1); if (!(s > .25 && s < .96)) continue } out.push(I[t], I[t + 1], I[t + 2]) }
    n1 += out.length / 3; if (out.length === I.length) continue; const map = new Int32Array(g.count).fill(-1); let w = 0; for (const i of out) if (map[i] < 0) map[i] = w++; const C = a => { const s = a.length / g.count, r = new a.constructor(w * s); for (let i = 0; i < g.count; i++) if (map[i] >= 0) for (let j = 0; j < s; j++) r[map[i] * s + j] = a[i * s + j]; return r };
    b.nv += w - g.count; b.ni += out.length - I.length; part.g = { ...g, count: w, position: C(g.position), normal: C(g.normal), uv: C(g.uv), color: C(g.color), layer: C(g.layer), index: out.map(i => map[i]), used: g.used } } }
  k.stat.hollow = [n0, n1]; console.info(`[env] 먼 집 속 버림 ${Math.round(n0 / 1000)}k → ${Math.round(n1 / 1000)}k`); return k;
}
// 어떤 모형이 무거운지 보기(개발용): weigh(k) → 콘솔에 많은 차례로
export function weigh(k, n = 16) { const c = {}; for (const [name, b] of Object.entries(k.batches)) for (const p of b.parts) { const e = p.m?.elements, d = e ? Math.round(Math.hypot(e[12], e[14])) : 0, i = (p.g.id || '직접 그린 것') + (e && p.g.id ? '@' + d : ''); c[i] = (c[i] || 0) + p.g.index.length / 3 } console.info('[env] 무거운 것: ' + Object.entries(c).sort((a, b) => b[1] - a[1]).slice(0, n).map(([a, b]) => `${a} ${(b / 1000).toFixed(1)}k`).join(', ')); return c }
