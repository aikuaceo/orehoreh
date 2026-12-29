// 군중 물리: 원 모양 몸(질량·속도·마찰), 밀고 밀리는 접촉, 날아가는 몸, 벽·소품·물과의 부딪힘. 고정 간격 1/30초.
import {S} from './unit.js';
import {TERR, TI, wallAt, propDist} from './map.js';
import {clamp} from './geo.js';

export const DT = 1 / 30, GRAV = 640;
const ACC = 540;                                            // 마찰 1 인 땅에서 낼 수 있는 가속(px/s²)
const wv = new Float32Array(3);

// ── 공간 해시(32px 칸) ── 가까운 몸만 견주어 본다
export class Hash {
  constructor(w, h, n) { this.c = 32; this.w = Math.ceil(w / 32) + 1; this.h = Math.ceil(h / 32) + 1; this.head = new Int16Array(this.w * this.h); this.next = new Int16Array(n); }
  build(list, n) { const {head, next, w} = this; head.fill(-1); for (let k = 0; k < n; k++) { const u = list[k], o = clamp(u.y / 32 | 0, 0, this.h - 1) * w + clamp(u.x / 32 | 0, 0, w - 1); next[u.i] = head[o]; head[o] = u.i; } }
}
// (x,y) 둘레 r 안의 몸을 out 에 담고 수를 돌려준다. side: 0/1 그 편만, -1 모두
export function query(w, x, y, r, side, out) {
  const H = w.hash, U = w.units, x0 = clamp((x - r - 10) / 32 | 0, 0, H.w - 1), x1 = clamp((x + r + 10) / 32 | 0, 0, H.w - 1), y0 = clamp((y - r - 10) / 32 | 0, 0, H.h - 1), y1 = clamp((y + r + 10) / 32 | 0, 0, H.h - 1); let n = 0;
  for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) for (let k = H.head[j * H.w + i]; k >= 0; k = H.next[k]) { const u = U[k]; if (side >= 0 && u.side !== side) continue; const dx = u.x - x, dy = u.y - y, q = r + u.r; if (dx * dx + dy * dy <= q * q && n < out.length) out[n++] = u; }
  return n;
}

// ── 1) 한 걸음 옮기기 ── wx,wy = 가고 싶은 속도. 땅의 마찰만큼만 속도를 바꿀 수 있어 얼음에서는 미끄러진다.
export function moveBodies(w) {
  const M = w.M, L = w.act, n = w.actN;
  for (let k = 0; k < n; k++) {
    const u = L[k]; u.px = u.x; u.py = u.y; u.pz = u.z; if (u.veh) continue;
    const o = M.at(u.x, u.y), ty = M.type[o], T = TERR[ty]; u.terr = ty;
    if (u.st === S.AIR) {
      if (u.para > 0) { u.vz = Math.max(-42, u.vz - 60 * DT); u.vx += (w.wind.x * .5 - u.vx) * DT; u.vy *= 1 - DT; u.rot = Math.sin(w.t * 2 + u.i) * .14; u.rv = 0; if (u.z < 3) { u.para = 0; u.rot = 0; w.emit('chutedown', u.x, u.y, 0, 0, 0, 0, u); } } else u.vz -= GRAV * DT; u.x += u.vx * DT; u.y += u.vy * DT; u.z += u.vz * DT; u.rot += u.rv * DT;
      if (u.z <= 0 && u.vz < 0) land(w, u, ty);
    } else {
      let mu = T.mu * u.trac; if (u.st === S.DOWN || u.st === S.FALL || u.st === S.WOUND) mu *= .62; if (u.st === S.FREE || u.st === S.ACT || u.st === S.SWIM) { } else { u.wx = 0; u.wy = 0; }
      const ex = u.wx - u.vx, ey = u.wy - u.vy, e = Math.sqrt(ex * ex + ey * ey), a = ACC * mu * DT; if (e <= a) { u.vx = u.wx; u.vy = u.wy; } else { u.vx += ex / e * a; u.vy += ey / e * a; }
      u.x += u.vx * DT; u.y += u.vy * DT;
    }
    // 언덕 단이 바뀌면 살짝 오르내린다(그림용)
    const lv = M.level[o]; u.slope = M.flags[o] & 1; if (lv !== u.level) { u.lvT = lv > u.level ? 1 : -1; u.level = lv; }
  }
}
function land(w, u, ty) {
  u.z = 0; const hit = -u.vz; w.emit('land', u.x, u.y, 0, hit, ty, 0, u);
  if (ty === TI.deep) { u.vz = 0; u.vx *= .3; u.vy *= .3; u.rot = 0; w.setSt(u, S.SWIM); u.swimT = 0; w.emit('splash', u.x, u.y, 0, 1.3); return; }
  if (hit > 150) { u.vz = hit * .34; u.vx *= .62; u.vy *= .62; u.rv *= .5; if (u.hp > 0) w.hurt(u, (hit - 130) * .045, u.lastBy, 'fall', 0, 0); return; }
  u.vz = 0; u.rot = 0; u.rv = 0; if (u.hp <= 0) w.setSt(u, S.FALL, .5); else w.setSt(u, S.DOWN, .45 + w.rng.next() * .5);
}

// ── 2) 몸끼리 부딪힘 ── 겹침을 풀고 운동량을 주고받는다. 세 번 되풀이해 뒤에서 미는 힘이 앞줄까지 전해진다.
export function collide(w) {
  const L = w.act, n = w.actN, U = w.units, H = w.hash; H.build(L, n); const hw = H.w, head = H.head, next = H.next;
  for (let it = 0; it < 3; it++) for (let k = 0; k < n; k++) {
    const a = L[k]; if (!a.solidB) continue; const cx = clamp(a.x / 32 | 0, 0, hw - 1), cy = clamp(a.y / 32 | 0, 0, H.h - 1);
    for (let j = Math.max(0, cy - 1); j <= cy + 1 && j < H.h; j++) for (let i = Math.max(0, cx - 1); i <= cx + 1 && i < hw; i++) for (let q = head[j * hw + i]; q >= 0; q = next[q]) {
      if (q <= a.i) continue; const b = U[q]; if (!b.solidB) continue;
      const dx = b.x - a.x, dy = b.y - a.y, foe = a.side !== b.side, R = (a.r + b.r) * (foe ? 1.06 : a.g === b.g ? .92 : .97), d2 = dx * dx + dy * dy; if (d2 >= R * R) continue;
      const d = Math.sqrt(d2) || .01, nx = d2 > .0001 ? dx / d : (a.i & 1 ? 1 : -1), ny = dy / d, ia = a.im / a.brace, ib = b.im / b.brace, is = ia + ib, pen = R - d, c = pen * (it === 0 ? .34 : .5) / is;
      a.x -= nx * c * ia; a.y -= ny * c * ia; b.x += nx * c * ib; b.y += ny * c * ib;
      const vn = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny;
      if (vn < 0) {
        const J = -(1 + (foe ? .22 : .02)) * vn / is; a.vx -= nx * J * ia; a.vy -= ny * J * ia; b.vx += nx * J * ib; b.vy += ny * J * ib;
        if (foe && it === 0 && vn < -62) w.impact(a, b, nx, ny, -vn);
      }
    }
  }
}

// ── 3) 물·절벽·소품에 막힘 ──
export function solids(w) {
  const M = w.M, L = w.act, n = w.actN, W = M.w - 9, H = M.h - 9;
  for (let k = 0; k < n; k++) {
    const u = L[k]; if (u.veh) continue; if (u.st !== S.EXIT && !u.exiting) { if (u.x < 9) { u.x = 9; if (u.vx < 0) u.vx = 0; } else if (u.x > W) { u.x = W; if (u.vx > 0) u.vx = 0; } if (u.y < 9) { u.y = 9; if (u.vy < 0) u.vy = 0; } else if (u.y > H) { u.y = H; if (u.vy > 0) u.vy = 0; } }
    if (u.z > 16) continue; u.slow = 1;
    if (u.st !== S.SWIM && u.st !== S.AIR) { const f = M.wall[M.at(u.x, u.y)]; if (f < 22) { wallAt(M, u.x, u.y, wv); const p = u.r - 1 - wv[0]; if (p > 0) { u.x += wv[1] * p; u.y += wv[2] * p; const vn = u.vx * wv[1] + u.vy * wv[2]; if (vn < 0) { u.vx -= wv[1] * vn; u.vy -= wv[2] * vn; } } } }
    const Q = M.phash[clamp(u.y / M.pcell | 0, 0, M.pch - 1) * M.pcw + clamp(u.x / M.pcell | 0, 0, M.pcw - 1)];
    for (let q = 0; q < Q.length; q++) {
      const p = Q[q]; if (!p.alive) continue; const dx = u.x - p.x, dy = u.y - p.y, far = p.R + u.r; if (dx * dx + dy * dy > far * far) continue;
      if (!p.solid) { if (p.slow < 1 && propDist(p, u.x, u.y) < 3) { if (p.slow < u.slow) u.slow = p.slow; u.wire = p.def.hurt ? p : u.wire; } continue; }
      if (p.h < u.z) continue; let nx, ny, pen;
      if (p.r) { const d = Math.sqrt(dx * dx + dy * dy) || .01; pen = p.r + u.r * .8 - d; nx = dx / d; ny = dy / d; }
      else { const a = dx * p.c + dy * p.s, b = -dx * p.s + dy * p.c, px = p.hw + u.r * .8 - Math.abs(a), py = p.hh + u.r * .8 - Math.abs(b); if (px <= 0 || py <= 0) continue; if (px < py) { pen = px; const g = a < 0 ? -1 : 1; nx = g * p.c; ny = g * p.s; } else { pen = py; const g = b < 0 ? -1 : 1; nx = -g * p.s; ny = g * p.c; } }
      if (pen <= 0) continue; u.x += nx * pen; u.y += ny * pen; const vn = u.vx * nx + u.vy * ny; if (vn < 0) { if (vn < -170) w.hitProp(p, -vn * .12, u, nx, ny); u.vx -= nx * vn * 1.15; u.vy -= ny * vn * 1.15; }
    }
  }
}

// 바깥에서 준 힘. 세면 몸이 뜬다. up = 위로 뜨는 비율
export function push(w, u, ix, iy, up = 0) {
  if (u.veh || u.st === S.GONE) return; const im = u.im / u.brace, vx = ix * im, vy = iy * im, v = Math.sqrt(vx * vx + vy * vy); u.vx += vx; u.vy += vy; const cap = 620, s = Math.sqrt(u.vx * u.vx + u.vy * u.vy); if (s > cap) { u.vx *= cap / s; u.vy *= cap / s; }
  const vz = up * v; if (vz > 70 && u.st !== S.SWIM) { u.vz = Math.min(430, Math.max(u.vz, 0) + vz); if (u.st !== S.AIR) { u.rv = (w.rng.next() - .5) * 11; u.lean = Math.sign(vx) || 1; if (u.st !== S.FALL) w.setSt(u, S.AIR); } }
}
