// 길찾기: 목적지에서 물이 번지듯 거리를 채운 흐름장(flow field). 부대마다 하나를 함께 쓴다.
import {NS} from './map.js';
import {clamp} from './geo.js';

const B = 512, head = new Int32Array(B).fill(-1);
let P = 0, nxt = null, cel = null;
export class Field {
  constructor(n) { this.d = new Uint16Array(n); this.ver = -1; this.key = -1; this.t = -99; this.x = 0; this.y = 0; }
}
const FAR = 65535;
// 칸마다 갈 수 있는 여덟 이웃을 비트로 적어 둔다(왼 1, 오른 2, 위 4, 아래 8, 모서리 16~128). 지도가 바뀔 때만 다시 센다
const OFF = new Int32Array(8); let NONE = new Uint8Array(0);
function around(M, cost) {
  const key = cost === M.vcost ? 'nearV' : 'nearC', {nw, nh} = M; let q = M[key]; if (q && q.ver === M.navVersion) return q.m; if (!q) q = M[key] = {ver: 0, m: new Uint8Array(nw * nh)}; q.ver = M.navVersion; const m = q.m;
  for (let y = 0, c = 0; y < nh; y++) for (let x = 0; x < nw; x++, c++) {
    const l = x > 0 && cost[c - 1] !== 255, r = x < nw - 1 && cost[c + 1] !== 255, u = y > 0 && cost[c - nw] !== 255, w = y < nh - 1 && cost[c + nw] !== 255;
    m[c] = (l ? 1 : 0) | (r ? 2 : 0) | (u ? 4 : 0) | (w ? 8 : 0) | (l && u && cost[c - nw - 1] !== 255 ? 16 : 0) | (r && u && cost[c - nw + 1] !== 255 ? 32 : 0) | (l && w && cost[c + nw - 1] !== 255 ? 64 : 0) | (r && w && cost[c + nw + 1] !== 255 ? 128 : 0);
  }
  return m;
}
// 출발 칸들(목적지)에서 거리를 채운다. cost: 칸 비용(255 막힘), extra: 붐비는 정도(없으면 null)
export function flood(M, cost, src, ns, F, extra) {
  const {nw, nh} = M, n = nw * nh, d = F.d, near = around(M, cost); if (NONE.length < n) NONE = new Uint8Array(n); const ex = extra || NONE; OFF[0] = -1; OFF[1] = 1; OFF[2] = -nw; OFF[3] = nw; OFF[4] = -nw - 1; OFF[5] = -nw + 1; OFF[6] = nw - 1; OFF[7] = nw + 1; if (P < n * 8) { P = n * 8; nxt = new Int32Array(P); cel = new Int32Array(P); }
  d.fill(FAR); let pn = 0, left = 0, cur = 0;
  for (let i = 0; i < ns; i++) { const c = src[i]; if (c < 0 || c >= n || d[c] === 0) continue; d[c] = 0; cel[pn] = c; nxt[pn] = head[0]; head[0] = pn++; left++; }
  while (left > 0) {
    const b = cur & (B - 1); let i = head[b];
    while (i >= 0) {
      head[b] = nxt[i]; left--; const c = cel[i];
      if (d[c] === cur) {
        for (let k = 0, m = near[c]; m; k++, m >>= 1) {
          if (!(m & 1)) continue; const o = c + OFF[k]; let v = cost[o] + ex[o]; if (k > 3) v = (v * 14 / 10) | 0; if (v > 500) v = 500; v += cur;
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
