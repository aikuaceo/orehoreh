// 길찾기: 목적지에서 물이 번지듯 거리를 채운 흐름장(flow field). 부대마다 하나를 함께 쓴다.
import {NS} from './map.js';
import {clamp} from './geo.js';

const B = 512, head = new Int32Array(B).fill(-1);
let P = 0, nxt = null, cel = null;
export class Field {
  constructor(n) { this.d = new Uint16Array(n); this.ver = -1; this.key = -1; this.t = -99; this.x = 0; this.y = 0; }
}
const FAR = 65535;
// 출발 칸들(목적지)에서 거리를 채운다. cost: 칸 비용(255 막힘), extra: 붐비는 정도(없으면 null)
export function flood(M, cost, src, ns, F, extra) {
  const {nw, nh} = M, n = nw * nh, d = F.d; if (P < n * 8) { P = n * 8; nxt = new Int32Array(P); cel = new Int32Array(P); }
  d.fill(FAR); let pn = 0, left = 0, cur = 0;
  for (let i = 0; i < ns; i++) { const c = src[i]; if (c < 0 || c >= n || d[c] === 0) continue; d[c] = 0; cel[pn] = c; nxt[pn] = head[0]; head[0] = pn++; left++; }
  while (left > 0) {
    const b = cur & (B - 1); let i = head[b];
    while (i >= 0) {
      head[b] = nxt[i]; left--; const c = cel[i];
      if (d[c] === cur) {
        const x = c % nw, y = (c / nw) | 0, L = x > 0, Rr = x < nw - 1, U = y > 0, D = y < nh - 1;
        const l = L && cost[c - 1] !== 255, r = Rr && cost[c + 1] !== 255, u = U && cost[c - nw] !== 255, w = D && cost[c + nw] !== 255;
        for (let k = 0; k < 8; k++) {
          let o, m; if (k === 0) { if (!l) continue; o = c - 1; m = 10; } else if (k === 1) { if (!r) continue; o = c + 1; m = 10; } else if (k === 2) { if (!u) continue; o = c - nw; m = 10; } else if (k === 3) { if (!w) continue; o = c + nw; m = 10; }
          else if (k === 4) { if (!l || !u) continue; o = c - nw - 1; m = 14; } else if (k === 5) { if (!r || !u) continue; o = c - nw + 1; m = 14; } else if (k === 6) { if (!l || !w) continue; o = c + nw - 1; m = 14; } else { if (!r || !w) continue; o = c + nw + 1; m = 14; }
          let e = cost[o]; if (e === 255) continue; if (extra) e += extra[o]; let step = (e * m / 10) | 0; if (step > 500) step = 500; const v = cur + step;
          if (v < d[o] && v < FAR && pn < P) { d[o] = v; cel[pn] = o; nxt[pn] = head[v & (B - 1)]; head[v & (B - 1)] = pn++; left++; }
        }
      }
      i = head[b];
    }
    cur++; if (cur > 65400) break;
  }
  head.fill(-1); F.ver = M.navVersion; return F;
}
export const cellOf = (M, x, y) => clamp(y / NS | 0, 0, M.nh - 1) * M.nw + clamp(x / NS | 0, 0, M.nw - 1);
// 막힌 칸이면 가까운 빈 칸으로 옮긴다
export function nearFree(M, x, y, cost = M.cost, max = 14) {
  const cx = clamp(x / NS | 0, 0, M.nw - 1), cy = clamp(y / NS | 0, 0, M.nh - 1); if (cost[cy * M.nw + cx] !== 255) return cy * M.nw + cx;
  let best = -1, bd = 1e9; for (let r = 1; r <= max; r++) { for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { if (Math.max(Math.abs(i), Math.abs(j)) !== r) continue; const a = cx + i, b = cy + j; if (a < 0 || b < 0 || a >= M.nw || b >= M.nh) continue; const o = b * M.nw + a; if (cost[o] === 255) continue; const d = i * i + j * j; if (d < bd) { bd = d; best = o; } } if (best >= 0) return best; }
  return cy * M.nw + cx;
}
// 흐름장을 따라 갈 방향. out[0..1] = 단위 벡터, 반환값 = 남은 거리(대략 px), 길이 없으면 -1
const DX = [-1, 1, 0, 0, -1, 1, -1, 1], DY = [0, 0, -1, 1, -1, -1, 1, 1];
export function flowDir(M, cost, F, x, y, out) {
  const nw = M.nw, nh = M.nh, d = F.d; let cx = clamp(x / NS | 0, 0, nw - 1), cy = clamp(y / NS | 0, 0, nh - 1), c = cy * nw + cx, start = d[c];
  if (start === FAR || cost[c] === 255) { let bd = FAR, bo = -1; for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) { const a = cx + i, b = cy + j; if (a < 0 || b < 0 || a >= nw || b >= nh) continue; const o = b * nw + a; if (cost[o] !== 255 && d[o] < bd) { bd = d[o]; bo = o; } } if (bo < 0 || bd === FAR) { out[0] = out[1] = 0; return -1; } const tx = (bo % nw + .5) * NS - x, ty = ((bo / nw | 0) + .5) * NS - y, l = Math.hypot(tx, ty) || 1; out[0] = tx / l; out[1] = ty / l; return bd * 1.6; }
  let bx = cx, by = cy, lx = cx, ly = cy;
  for (let k = 0; k < 5; k++) {
    const o = by * nw + bx; let best = d[o], bi = -1;
    for (let q = 0; q < 8; q++) { const a = bx + DX[q], b = by + DY[q]; if (a < 0 || b < 0 || a >= nw || b >= nh) continue; const e = b * nw + a; if (cost[e] === 255 || d[e] >= best) continue; if (q > 3 && (cost[by * nw + a] === 255 || cost[b * nw + bx] === 255)) continue; best = d[e]; bi = q; }
    if (bi < 0) break; bx += DX[bi]; by += DY[bi]; if (k < 1 || lineFree(M, cost, x, y, (bx + .5) * NS, (by + .5) * NS)) { lx = bx; ly = by; } else break;
  }
  const tx = (lx + .5) * NS - x, ty = (ly + .5) * NS - y, l = Math.hypot(tx, ty); if (l < .5) { out[0] = out[1] = 0; return start * 1.6; } out[0] = tx / l; out[1] = ty / l; return start * 1.6;
}
// 두 점 사이가 걸어갈 수 있게 트여 있는가(막힌 칸이 없는가)
export function lineFree(M, cost, x0, y0, x1, y1) {
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy), n = Math.ceil(L / 7); if (n < 1) return true; const nw = M.nw;
  for (let i = 1; i <= n; i++) { const t = i / n; if (cost[clamp((y0 + dy * t) / NS | 0, 0, M.nh - 1) * nw + clamp((x0 + dx * t) / NS | 0, 0, nw - 1)] === 255) return false; }
  return true;
}
// 눈높이 z0 에서 z1 까지 보이는가(집·담·절벽이 가리는가)
export function sees(M, x0, y0, z0, x1, y1, z1) {
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy), n = Math.ceil(L / 10), nw = M.nw, hi = M.hi;
  for (let i = 1; i < n; i++) { const t = i / n, h = hi[clamp((y0 + dy * t) / NS | 0, 0, M.nh - 1) * nw + clamp((x0 + dx * t) / NS | 0, 0, nw - 1)]; if (h && h > z0 + (z1 - z0) * t && L * t > 14 && L * (1 - t) > 14) return false; }
  return true;
}
