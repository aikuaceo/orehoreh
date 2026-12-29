// 땅 위에 서 있는 것(풀 포기·마른 줄기·돌·눈 둔덕)과 땅의 완만한 기복(g). 그림을 더 그리지 않는다: 땅 셰이더가 점마다 '이 점을 가리는 포기' 를 찾아 칠하고,
//   병사·소품 셰이더도 같은 자리표를 읽어 발목을 풀 뒤로 숨긴다 → 사람과 물건이 땅 '위에 붙은' 것이 아니라 풀밭 '속에' 선다.
//   자리표 cvm: 칸(14x6px)마다 포기 하나 {칸 안의 자리 x, y, 그림 번호+1, 빛깔*2+뒤집기}. 그림판 cva: 16x16 칸 8개 x 6줄 {법선 x, 법선 위, 밝기, 있음}
//   기복 rel: 8px 칸마다 땅의 기울기(R,G), 참호까지의 거리(B, ±32px), 솟은 면의 겉을 입힐 자리(A). 빛만 바꾸고 자리는 옮기지 않으므로 규칙·누르기와 무관하다.
import {hash2, vnoise, fbm} from '../sim/rng.js';
export const CW = 14, CH = 6, SP = {tall: 0, low: 1, stalk: 2, stone: 3, mound: 4, weed: 5}, RK = 2.4;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, ss = (a, b, v) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };
const AW = 128, AH = 224; let ART = null;   // 아래 두 판(128x64 씩): 솟은 면의 흙, 바위
// ── 그림판 ── 도트로 한 번 만들어 둔다
export function art() {
  if (ART) return ART; const px = new Uint8Array(AW * AH * 4); let s = 77; const R = () => (s = (s * 16807) % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * R();
  const put = (c, r, x, y, nx, ny, t) => { x = Math.round(x); y = Math.round(y); if (x < 1 || x > 14 || y < 0 || y > 15) return; const o = ((r * 16 + y) * AW + c * 16 + x) * 4; px[o] = clamp(nx * .5 + .5, 0, 1) * 255; px[o + 1] = clamp(ny * .5 + .5, 0, 1) * 255; px[o + 2] = clamp(t, 0, 1) * 255; px[o + 3] = 255; };
  const blade = (c, r, x, len, lean, cur, w, t0, t1) => { for (let u = 0; u <= len; u += .5) { const k = u / len, X = x + lean * k + cur * k * k, hw = w * (1 - k * .9); for (let q = -Math.floor(hw); q <= Math.floor(hw); q++) put(c, r, X + q, 15 - u, clamp((lean + cur) * .10 + q * .3, -.8, .8), .30 + .35 * k, lerp(t0, t1, Math.pow(k, .8)) + (q < 0 ? .05 : 0)); } };
  for (let c = 0; c < 8; c++) {
    { const n = 6 + (c & 1), H = 8 + (c % 4); for (let i = 0; i < n; i++) { const e = (i / (n - 1) - .5) * 2, back = i % 2; blade(c, SP.tall, 8 + e * 2.2 + rr(-.4, .4), H * (1 - Math.abs(e) * .34) * rr(.78, 1.06), e * 3.2, e * 1.6 + rr(-.7, .7), 1, back ? .10 : .20, back ? .62 : .92 + rr(-.1, .08)); } }
    { const n = 5 + (c % 3), H = 4 + (c % 3); for (let i = 0; i < n; i++) { const e = (i / (n - 1) - .5) * 2; blade(c, SP.low, 8 + e * 3 + rr(-.5, .5), H * (1 - Math.abs(e) * .3) * rr(.75, 1.1), e * 2.4, rr(-.6, .6), .9, .18, i % 2 ? .66 : .90); } }
    { const n = 3 + (c % 3); for (let i = 0; i < n; i++) { const e = (i / (n - 1) - .5) * 2, H = rr(6, 12), ln = e * 2.6 + rr(-.8, .8), cu = e * 1.4; blade(c, SP.stalk, 8 + e * 1.8, H, ln, cu, .4, .22, .80); if (c & 1) for (const [a, b] of [[0, 0], [0, 1], [1, 1]]) put(c, SP.stalk, 8 + e * 1.8 + ln + cu + a, 15 - H - b + 1, .2, .5, .98); } }
    { const two = c % 3 === 1, st = (X, rx, ry) => { for (let y = -ry; y <= ry; y++) for (let x = -rx; x <= rx; x++) { const q = (x / rx) ** 2 + (y / ry) ** 2, bump = hash2(x + c * 9, y, 5) * .18; if (q + bump > 1.04) continue; const nx = x / rx * .92, ny = -y / ry * .8 + .15; put(c, SP.stone, X + x, 15 - ry + y, nx, ny, .46 + (hash2(x >> 1, y >> 1, c) - .5) * .22 + (y < -ry * .3 ? .10 : 0) - (y > ry * .55 ? .16 : 0)); } }; if (two) st(4.6, 2.4, 1.6); st(two ? 9.6 : 7.8, 2.6 + (c % 4) * .8, 1.8 + (c % 3) * .7); }
    { const rx = 5.4 + (c % 3) * .7, ry = 2.4 + (c % 4) * .5; for (let y = 0; y <= ry * 1.6; y++) for (let x = -6.5; x <= 6.5; x++) { const k = 1 - (x / rx) ** 2, top = ry * 1.5 * Math.max(0, k) + (hash2(x | 0, 3, c) - .5) * .9; if (y > top) continue; if (y < 1 && hash2(x | 0, 8, c) < .4) continue; put(c, SP.mound, 7.5 + x, 15 - y, x / rx * .9, .2 + y / Math.max(1, top) * .55, .60 + y / Math.max(1, top) * .16); } }
    { const n = 5 + (c % 4); for (let i = 0; i < n; i++) { const a = -Math.PI * (.12 + .76 * (i + .5) / n), l = rr(2.6, 5), X = 8 + Math.cos(a) * l * 1.15, Y = 13.4 + Math.sin(a) * l; for (let u = 0; u < l; u += .7) put(c, SP.weed, lerp(8, X, u / l), lerp(15, Y, u / l), Math.cos(a) * .4, .1, .24); for (let y = -1; y <= 1; y++) for (let x = -2; x <= 1; x++) { if (Math.abs(x + .5) + Math.abs(y) > 2.1) continue; put(c, SP.weed, X + x, Y + y, Math.cos(a) * .6 + x * .2, .55 - y * .2, y < 0 ? .98 : y ? .46 : .74); } } }
  }
  return ART = faces(px, 96 * AW * 4);
}
// 솟은 면(언덕 비탈·강둑)의 겉: 이어 붙는 판 둘. 흙 = 끊어진 덩이 + 박힌 돌 + 빗물 골, 바위 = 큰 덩이의 깊은 틈 + 작은 깎인 면. {법선 x, 법선 위, 밝기, 1}
function faces(px, at0) {
  const W = AW, H = 64, wrap = (d, n) => d - Math.round(d / n) * n;
  const vor = (nx, ny, s, jx, jy) => { const cw = W / nx, ch = H / ny, P = []; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const h = n => hash2(i * 7 + n, j * 13 + n * 3, s); P.push({x: (i + .5 + (j & 1) * .5 + (h(1) - .5) * jx) * cw, y: (j + .5 + (h(2) - .5) * jy) * ch, a: h(3), b: h(4), c: h(5), d: h(6)}); }
    return (x, y) => { let a = 9, b = 9, q = P[0], qx = 0, qy = 0; for (const p of P) { const dx = wrap(x - p.x, W) / cw, dy = wrap(y - p.y, H) / ch, d = Math.hypot(dx, dy) - p.d * .16; if (d < a) { b = a; a = d; q = p; qx = dx; qy = dy; } else if (d < b) b = d; } return [b - a, q, qx, qy]; }; };
  const per = (x, y, n, s) => { const N = W / n, M = H / n, i = Math.floor(x / n), j = Math.floor(y / n); let u = x / n - i, v = y / n - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const g = (a, b) => hash2((a % N + N) % N, (b % M + M) % M, s); return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v; };
  for (let kind = 0; kind < 2; kind++) {
    const big = kind ? vor(7, 4, 31, .9, .7) : vor(9, 6, 12, 1, .9), small = kind ? vor(13, 8, 47, .9, .8) : vor(17, 10, 23, 1, .9), A = [], S = [], at = (L, x, y) => L[((y + H) % H) * W + (x + W) % W];
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const wx = x + .5 + (per(x, y, 8, 5) - .5) * (kind ? 5 : 7), wy = y + .5 + (per(x, y, 8, 6) - .5) * (kind ? 4 : 6); A.push(big(wx, wy)); S.push(small(wx, wy)); }
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const o = at0 + ((y + kind * H) * W + x) * 4, [, , dx, dy] = at(A, x, y), [, q, ex, ey] = at(S, x, y); let t, u, v;
      if (kind) { const c0 = (x, y) => at(A, x, y)[0] < .075, crack = c0(x, y), top = !crack && c0(x, y - 1), bot = !crack && c0(x, y + 1), facet = at(S, x, y - 1)[1] !== q && !crack; u = dx * .75 + (q.a - .5) * 1.25; v = -dy * .9 + q.b - .42; t = crack ? .22 : top ? .92 : bot ? .46 : .62 + (q.c - .5) * .22 + (facet ? .12 : 0); }
      else { const st = q.d > .84, c0 = (x, y) => { const z = at(S, x, y); return z[0] < (z[1].d > .84 ? .15 : .05); }, crack = st && c0(x, y), fold = at(A, x, y)[0] < .06 && per(x, y, 16, 9) > .42, run = per(x, y >> 2, 4, 14), top = st && !crack && c0(x, y - 1); if (st) { u = ex * 1.3; v = -ey * 1.3 + .15; t = crack ? .34 : top ? .98 : .80; } else { u = dx * .55 + (q.a - .5) * .5; v = -dy * .7 + (q.b - .4) * .5; t = fold ? .40 : .58 + (q.c - .5) * .12 - (run > .66 ? .09 : 0) + (at(A, x, y - 1)[0] < .06 && !fold ? .10 : 0); } }
      if (hash2(x, y, 21 + kind) > .95) t += .07; else if (hash2(x, y, 25 + kind) > .96) t -= .10;
      px[o] = clamp(u * .5 + .5, 0, 1) * 255; px[o + 1] = clamp(v * .5 + .5, 0, 1) * 255; px[o + 2] = clamp(t, 0, 1) * 255; px[o + 3] = 255;
    }
  }
  return px;
}
// ── GLSL ── cov(g, lo): 땅의 점 g(칸 가운데)를 가리는 포기. lo 보다 앞(남쪽)에 뿌리 둔 것만. 돌려주는 값 = 그림판의 한 점, B 뿌리 자리, I 빛깔, D 뿌리 둘레의 그늘
export const COVER = `uniform highp sampler2D u_cva;uniform highp sampler2D u_cvm;uniform vec4 u_cvk;
float gust(vec2 b,float t){return sin(b.x*.017+b.y*.012-t*1.5)*.6+sin(b.x*.051-b.y*.02-t*2.7)*.4;}
vec4 cov(vec2 g,float lo,vec2 s,out vec2 B,out float I,out float D){vec4 R=vec4(0.);float best=-1.;B=g;I=0.;D=0.;vec2 c0=vec2(floor((g.x-7.)/14.),floor(g.y/6.));
for(int j=0;j<3;j++)for(int i=0;i<2;i++){vec2 c=c0+vec2(i,j);if(c.x<0.||c.y<0.||c.x>=u_cvk.x||c.y>=u_cvk.y)continue;vec4 m=floor(texelFetch(u_cvm,ivec2(c),0)*255.+.5);if(m.z<.5)continue;vec2 b=c*vec2(14.,6.)+m.xy+.5;float up=b.y-g.y,k=m.z-1.,sp=floor(k/8.);
vec2 q=(g-b-s*2.6)/vec2(sp>2.5&&sp<4.5?6.:5.,2.4);D=max(D,step(dot(q,q),1.));if(up<0.||up>15.||b.y<=lo||b.y<best)continue;float fl=mod(m.w,2.)*2.-1.,sw=sp>2.5&&sp<4.5?0.:floor((gust(b,floor(u_cvk.w*8.)/8.)*1.5+.5)*up*up/90.+.5);float X=(g.x-b.x-sw)*fl;if(abs(X)>7.4)continue;vec4 t=texelFetch(u_cva,ivec2(int(mod(k,8.)*16.+8.+X),int(sp*16.+15.-up)),0);if(t.a>.5){best=b.y;R=t;R.r=.5+(R.r-.5)*fl;B=b;I=floor(m.w*.5);}}
return R;}`;
// 빛깔 번호: 0 그 자리의 땅빛, 1 짚빛, 2 돌빛, 3 그을음. rgb 와 섞는 몫
export const TINT = {summer: [.60, .58, .34], spring: [.66, .66, .38], autumn: [.74, .57, .29], winter: [.56, .49, .37]};

export class Cover {
  constructor(v) { this.v = v; this.on = false; this.key = null; this._gl = null; }
  build() {
    const v = this.v, M = v.w.M; if (this.key === M) return this.on; this.key = M; const T = M.season, nx = this.nx = Math.ceil(M.w / CW), ny = this.ny = Math.ceil(M.h / CH), a = this.a = new Uint8Array(nx * ny * 4), seed = (M.seed | 0) + 5, D = M.sds; let any = 0;
    // 그린 땅의 작은 그림(1/8)에서 그 자리의 빛깔: 흙이 드러난 자리에는 풀이 드물다
    const mc = v.mini, mw = mc.width, mh = mc.height, mp = mc.getContext('2d').getImageData(0, 0, mw, mh).data, block = new Uint8Array(M.gw * M.gh); for (const p of M.props) { if (!p.hw || p.soft) continue; for (let y = p.y - p.hh - 4; y < p.y + p.hh + 2; y += 6) for (let x = p.x - p.hw - 2; x < p.x + p.hw + 2; x += 6) if (x > 0 && y > 0 && x < M.w && y < M.h) block[(y >> 3) * M.gw + (x >> 3)] = 1; }
    for (const b of M.bridges) { const c = Math.cos(b.ang), q = Math.sin(b.ang); for (let u = -6; u < b.len + 6; u += 5) for (let v = -b.w / 2 - 3; v <= b.w / 2 + 3; v += 5) { const x = b.ax + u * c - v * q, y = b.ay + u * q + v * c; if (x > 0 && y > 0 && x < M.w && y < M.h) block[(y >> 3) * M.gw + (x >> 3)] = 2; } }
    const sd = (n, x, y) => D[n] ? M.sd(n, x, y) : 1e4, wet = ['river', 'stream', 'sea', 'ice'].filter(k => D[k]), winter = T === 'winter', snowy = M.base === 'snow';
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const h1 = hash2(i, j, seed), h2 = hash2(i, j, seed + 1), h3 = hash2(i, j, seed + 2), h4 = hash2(i, j, seed + 3), bx = h1 * CW | 0, by = h2 * CH | 0, x = i * CW + bx + .5, y = j * CH + by + .5; if (x < 8 || y < 12 || x > M.w - 8 || y > M.h - 2) continue; const t = M.typeAt(x, y); if (/deep|shallow|bridge|trench|cliff|rail|paddy|ice/.test(t) || block[(y >> 3) * M.gw + (x >> 3)]) continue;
      const o = (Math.min(mh - 1, y >> 3) * mw + Math.min(mw - 1, x >> 3)) * 4, r = mp[o], g = mp[o + 1], b = mp[o + 2], sat = Math.max(r, g, b) - Math.min(r, g, b), lum = (r * 3 + g * 6 + b) / 10, green = T === 'autumn' ? sat > 26 && lum > 60 : g >= r * .985 && sat > 14, white = lum > 150 && sat < 40;
      const rd = Math.min(sd('road', x, y), sd('rail', x, y)), tr = sd('trench', x, y); let wt = 1e4; for (const k of wet) wt = Math.min(wt, sd(k, x, y)); if (rd < 3 || tr < 13 || wt < 3) continue;
      const n1 = fbm(x / 210, y / 150, seed + 7, 3), n2 = vnoise(x / 46, y / 34, seed + 11), field = ss(.44, .66, n1 * .74 + n2 * .26), verge = rd < 18 ? 1 - rd / 18 : 0, bank = wt < 26 ? 1 - wt / 26 : 0, rim = tr < 34 ? 1 - (tr - 13) / 21 : 0, wood = sd('forest', x, y) < -4 ? 1 : 0;
      let sp = -1, tint = 0, d;
      if (white || snowy && t === 'snow') { d = .035 + field * .13 + rim * .10 + verge * .14 + bank * .15; if (h3 < d) { const q = h4; sp = q < .45 ? SP.mound : q < .85 ? SP.stalk : SP.stone; tint = sp === SP.stalk ? 1 : sp === SP.stone ? 2 : 0; } }
      else if (green && t !== 'city' && t !== 'road') { d = .03 + field * .52 + verge * .34 + bank * .42 + rim * .18 + wood * .22; if (h3 < d) { const q = h4, tl = .16 + field * .42 + bank * .3; sp = q < tl ? SP.tall : q < .82 ? SP.low : q < .93 ? SP.weed : q < .97 ? SP.stalk : SP.stone; if (winter) { sp = q < .55 ? SP.stalk : SP.low; tint = 1; } else if (sp === SP.stalk) tint = 1; else if (sp === SP.stone) tint = 2; else if (T === 'autumn') tint = q > .5 ? 1 : 0; } }
      else { d = (/rock|cliff/.test(t) ? .13 : t === 'city' ? .012 : .035) + field * .05 + verge * .05 + rim * .07; if (h3 < d) { const q = h4; sp = q < .52 || /rock|city/.test(t) ? SP.stone : q < .80 ? SP.stalk : SP.low; tint = sp === SP.stone ? 2 : 1; } }
      if (sp < 0) continue; const k = (j * nx + i) * 4; a[k] = bx; a[k + 1] = by; a[k + 2] = sp * 8 + (h1 * 97.3 % 1 * 8 | 0) + 1; a[k + 3] = tint * 2 + (h2 * 53.7 % 1 < .5 ? 0 : 1); any++;
    }
    this.count = any; this.relief(M, seed, sd, wet, block); this.skin(M, sd, mp, mw, mh); this.on = true; this._gl = null; return true;
  }
  // 완만한 기복: 큰 물결 둘 + 길은 조금 파이고 길섶은 솟음 + 물가로 기움 + 숲은 울퉁불퉁. 높이를 만든 뒤 기울기만 남긴다
  // 솟은 면의 빛깔: 칠한 땅에서 언덕 가장자리의 흙빛을 모아 쓴다. 겨울에는 눈이 얹힌다. rock = 바위의 몫(0~1)
  skin(M, sd, mp, mw, mh) {
    const S = {summer: [.46, .35, .23], spring: [.45, .35, .24], autumn: [.47, .35, .22], winter: [.40, .36, .33]}[M.season] || [.46, .35, .23], c = [0, 0, 0]; let n = 0; const L = [1, 2, 3].filter(l => M.sds['hill' + l]);
    if (L.length) for (let j = 1; j < mh - 1; j++) for (let i = 1; i < mw - 1; i++) { const x = i * 8 + 4, y = j * 8 + 4; let d = 99; for (const l of L) { const q = sd('hill' + l, x, y); if (q > -14 && q < -3) d = q; } if (d > 0 || sd('road', x, y) < 14 || sd('trench', x, y) < 24) continue; const o = (j * mw + i) * 4, r = mp[o], g = mp[o + 1], b = mp[o + 2]; if (!mp[o + 3] || g > r * 1.02 || b > r) continue; c[0] += r; c[1] += g; c[2] += b; n++; }
    const k = n > 30 ? .6 : 0; this.face = S.map((v, i) => { const q = k ? v * (1 - k) + c[i] / n / 255 * k : v; return clamp(q * 1.06, .10, .62); }); this.rock = M.season === 'winter' ? .30 : /rock|burnt/.test(M.base) ? .42 : .60; this.snowy = M.base === 'snow' ? 1 : M.season === 'winter' ? .5 : 0;
  }
  relief(M, seed, sd, wet, block) {
    const W = M.gw, H = M.gh, h = new Float32Array(W * H), out = this.rel = new Uint8Array(W * H * 4), city = M.base === 'city';
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const x = (i + .5) * 8, y = (j + .5) * 8; let q = (fbm(x / 230, y / 170, seed + 21, 2) - .5) * (city ? 10 : 34) + (vnoise(x / 74, y / 56, seed + 23) - .5) * (city ? 3 : 10); const rd = sd('road', x, y), fo = sd('forest', x, y), pd = sd('paddy', x, y); if (rd < 40) q += rd < 0 ? -1.5 : 1.3 * Math.exp(-(((rd - 10) / 9) ** 2)) - 1.5 * Math.max(0, 1 - rd / 9); if (sd('rail', x, y) < 14) q += 3 * ss(14, 2, sd('rail', x, y)); if (fo < 0) q += (vnoise(x / 24, y / 20, seed + 29) - .4) * 4 * Math.min(1, -fo / 20); if (pd < 0) q = -2; let wt = 1e4; for (const k of wet) wt = Math.min(wt, sd(k, x, y)); if (wt < 60) { const k = ss(0, 60, wt); q = q * k - 7 * (1 - k); } if (block[j * W + i] === 2) q = 0; h[j * W + i] = q; }
    const at = (i, j) => h[clamp(j, 0, H - 1) * W + clamp(i, 0, W - 1)];
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const o = (j * W + i) * 4, gx = (at(i + 1, j) - at(i - 1, j)) / 16, gy = (at(i, j + 1) - at(i, j - 1)) / 16; out[o] = clamp(gx * RK * .5 + .5, 0, 1) * 255; out[o + 1] = clamp(gy * RK * .5 + .5, 0, 1) * 255; const x = (i + .5) * 8, y = (j + .5) * 8; out[o + 2] = clamp(sd('trench', x, y) / 64 + .5, 0, 1) * 255; let f = 0; for (const l of [1, 2, 3]) { const q = sd('hill' + l, x, y); if (q > -24 && q < 6) f = 255; } for (const k of wet) { const q = sd(k, x, y); if (k !== 'sea' && k !== 'ice' && q > -14 && q < 6) f = 255; } out[o + 3] = f; }
  }
  // 포탄이 떨어지거나 탄 자리: 포기를 지운다
  clear(x, y, r) { if (!this.on) return; const {nx, ny, a} = this, i0 = Math.max(0, (x - r) / CW | 0), i1 = Math.min(nx - 1, (x + r) / CW | 0), j0 = Math.max(0, (y - r) / CH | 0), j1 = Math.min(ny - 1, (y + r) / CH | 0); let hit = false; for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const o = (j * nx + i) * 4; if (a[o + 2] && Math.hypot(i * CW + a[o] - x, (j * CH + a[o + 1] - y) * 1.35) < r) { a[o + 2] = 0; hit = true; } } if (hit) { this.d0 = Math.min(this.d0 ?? 1e9, j0); this.d1 = Math.max(this.d1 ?? -1, j1); } }
  // 그림판 셋을 준비해 묶고 셰이더에 알린다(칸 12·13·14)
  uniforms(gl, P, on) {
    const u = P.u; if (!u.u_cvk) return; const mk = (w, h, d, lin) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, d); const f = lin ? gl.LINEAR : gl.NEAREST; for (const [k, q] of [[gl.TEXTURE_MIN_FILTER, f], [gl.TEXTURE_MAG_FILTER, f], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, q); return t; }, M = this.v.w.M; on = on && this.on;
    if (on && this._gl !== gl) { this._gl = gl; this.tA = mk(AW, AH, art()); this.tM = mk(this.nx, this.ny, this.a); this.tR = mk(M.gw, M.gh, this.rel, true); this.d1 = -1; this.d0 = 1e9; }
    if (on && this.d1 >= 0) { gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D, this.tM); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, this.d0, this.nx, this.d1 - this.d0 + 1, gl.RGBA, gl.UNSIGNED_BYTE, this.a.subarray(this.d0 * this.nx * 4, (this.d1 + 1) * this.nx * 4)); this.d1 = -1; this.d0 = 1e9; }
    const w = this.v.white; for (const [q, t, l] of [[12, this.tA, u.u_cva], [13, this.tM, u.u_cvm], [14, this.tR, u.u_rel]]) if (l) { gl.activeTexture(gl.TEXTURE0 + q); gl.bindTexture(gl.TEXTURE_2D, on ? t : w); gl.uniform1i(l, q); }
    gl.uniform4f(u.u_cvk, this.nx || 0, this.ny || 0, on ? 1 : 0, this.v.t); if (u.u_straw) gl.uniform3f(u.u_straw, ...(TINT[M.season] || TINT.summer)); if (u.u_face) { const f = this.face || [.4, .3, .2]; gl.uniform4f(u.u_face, f[0], f[1], f[2], this.rock ?? .6); gl.uniform1f(u.u_snw, this.snowy || 0); }
  }
  lost() { this._gl = null; }
  dispose(gl) { if (this._gl === gl) for (const t of [this.tA, this.tM, this.tR]) if (t) gl.deleteTexture(t); this._gl = null; }
}
