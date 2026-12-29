// 높이: 언덕·비탈·참호가 정말로 솟고 꺼진다. 판의 거리장(sim/map.js, 읽기만)에서 땅의 높이 h(px)를 4px 칸으로 만들어 두고,
//   셰이더는 화면 한 줄마다 남쪽에서부터 훑어 '맨 앞에 보이는 땅' 을 찾는다(y - h = 화면 줄). 그림은 lift() 만큼 들어 올린다. 규칙(sim)은 그대로다.
//   PIT 는 포탄 구덩이 {가로 반지름, 세로 반지름, 깊이, 둘레 둔덕}: 처음부터 있던 것도 싸우다 생긴 것도 진짜로 파인다.
import {texture} from './gl.js';
export const CELL = 4, LEVEL = 24, DEEP = 20, BERM = 4, PIT = {s: [13, 10, 4.5, 1.2], m: [21, 16, 7.5, 1.8], l: [31, 24, 11, 2.6]}, BANK = {river: 9, stream: 5};   // 칸, 언덕 한 단, 참호 깊이, 둔덕, 강물이 땅보다 낮은 만큼(바다와 얼음은 0)
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, sm = q => q * q * (3 - 2 * q);
// 다리 상판 위인가. 끊긴 다리도 남은 양쪽은 상판이다(끊긴 자리는 그림을 그리는 쪽 assets/ground/paint.js 와 같은 비율)
const deck = (M, x, y) => { for (const b of M.bridges) { const dx = x - b.ax, dy = y - b.ay, c = Math.cos(b.ang), s = Math.sin(b.ang), u = dx * c + dy * s, v = -dx * s + dy * c; if (u < -4 || u > b.len + 4 || Math.abs(v) > b.w / 2 + 1) continue; const g = b.broken ? b.f?.gap || [.38, .64] : null; if (!g || u < g[0] * b.len || u > g[1] * b.len) return true; } return false; };
export class Height {
  constructor() { this.on = false; this.top = 0; this.low = 0; this.a = null; this.gw = this.gh = 1; this.key = null; }
  // 판이 바뀔 때 한 번. 높이가 하나도 없으면 on = false
  build(M) {
    if (this.key === M) return this.on; this.key = M; const W = this.gw = Math.ceil(M.w / CELL), H = this.gh = Math.ceil(M.h / CELL), a = this.a = new Float32Array(W * H), D = M.sds, hills = [1, 2, 3].filter(l => D['hill' + l]), tr = D.trench, wet = Object.keys(BANK).filter(k => D[k]), gw = M.gw, gh = M.gh; let top = 0, low = 0;
    // 판의 한 점의 높이(구덩이 빼고)
    const cell = this.cell = (x, y) => { const tw = tr ? clamp((44 - M.sd('trench', x, y)) / 30, 0, 1) : 0 /* 참호 곁에서는 언덕 턱을 완만하게: 참호 앞턱이 들쭉날쭉 끊기지 않는다 */; let h = 0; for (const l of hills) { const d = -M.sd('hill' + l, x, y); if (d <= 0) continue; const rd = D.road ? clamp((10 - M.sd('road', x, y)) / 18, 0, 1) : 0, w = 15 + 55 * rd + 75 * tw * (1 - rd), k = clamp(d / w, 0, 1); h += LEVEL * (k * .45 + sm(k) * .55); }
        for (const k of wet) { const d = -M.sd(k, x, y); if (d <= 0 || deck(M, x, y)) continue; const f = D.ford ? clamp((12 - M.sd('ford', x, y)) / 20, 0, 1) : 0; h -= BANK[k] * (1 - f * .45) * sm(clamp(d / (10 + 34 * f), 0, 1)); }
        if (tr) { const d = M.sd('trench', x, y); if (d < 24) { const c = clamp((-d + 1) / 7, 0, 1); h -= DEEP * sm(c); if (d > -1) h += BERM * clamp((d + 1) / 5, 0, 1) * clamp((17 - d) / 9, 0, 1); } } return h; }; this.bk = M.bridges.map(b => !!b.broken);
    if (hills.length || tr || wet.length) for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) {
      const o = j * gw + i; let near = tr && tr[o] < 26; for (const l of hills) if (D['hill' + l][o] < 12) near = true; for (const k of wet) if (D[k][o] < 6) near = true; if (!near) continue;
      for (let q = 0; q < 4; q++) { const gx = i * 2 + (q & 1), gy = j * 2 + (q >> 1); if (gx >= W || gy >= H) continue; const h = cell((gx + .5) * CELL, (gy + .5) * CELL); a[gy * W + gx] = h; if (h > top) top = h; if (h < low) low = h; }
    }
    this.pits = null; this.dirty = null;
    // 파이지 않는 자리: 집·엄폐호 밑, 가파른 비탈, 참호. 구덩이는 이런 자리에 걸친 만큼 얕아진다
    const hold = this.hold = new Uint8Array(W * H); for (let j = 1; j < H - 1; j++) for (let i = 1; i < W - 1; i++) { const o = j * W + i; if (Math.abs(a[o + 1] - a[o - 1]) + Math.abs(a[o + W] - a[o - W]) > 2.6) hold[o] = 1; } for (const p of M.props) if (p.hw >= 18 && (p.h || 0) >= 22) for (let y = p.y - p.hh - 6; y < p.y + p.hh + 8; y += CELL) for (let x = p.x - p.hw - 4; x < p.x + p.hw + 4; x += CELL) { const i = x / CELL | 0, j = y / CELL | 0; if (i > 0 && j > 0 && i < W && j < H) hold[j * W + i] = 3; }
    for (const c of M.craters || []) this.hit(c.x, c.y, c.r < 17 ? 's' : c.r < 28 ? 'm' : 'l'); this.dirty = null; this.top = Math.max(top, PIT.l[3]); this.low = Math.min(low, 0) - PIT.l[2]; this.on = true; return true;
  }
  // 구덩이 하나. 겹치면 더 깊은 쪽을 따른다. 물·다리·참호 자리는 부르는 쪽이 거른다
  hit(x, y, z) {
    const [rx, ry, dp0, rim0] = PIT[z] || PIT.m, W = this.gw, H = this.gh; let n = 0; for (let q = 0; q < 13; q++) { const e = q * .4833 * 1.0, k = q ? .92 : 0, i = (x + Math.cos(e) * rx * k) / CELL | 0, j = (y + Math.sin(e) * ry * k) / CELL | 0; if (i >= 0 && j >= 0 && i < W && j < H) n += this.hold[j * W + i]; } const keep = clamp(1 - n / 4, 0, 1); if (keep <= 0) return; const dp = dp0 * keep, rim = rim0 * keep, a = this.a, P = this.pits ||= new Float32Array(W * H), i0 = Math.max(0, (x - rx * 1.6) / CELL | 0), i1 = Math.min(W - 1, (x + rx * 1.6) / CELL | 0), j0 = Math.max(0, (y - ry * 1.6) / CELL | 0), j1 = Math.min(H - 1, (y + ry * 1.6) / CELL | 0);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const q = Math.hypot(((i + .5) * CELL - x) / rx, ((j + .5) * CELL - y) / ry); if (q > 1.6) continue; const h = q < 1 ? -dp * (1 - sm(clamp((q - .25) / .75, 0, 1))) + rim * sm(q) : rim * (1 - sm(clamp((q - 1.05) / .5, 0, 1))), o = j * W + i, was = P[o], now = was < 0 || h < 0 ? Math.min(was, h) : Math.max(was, h); P[o] = now; a[o] += now - was; }
    const D = this.dirty; this.dirty = D ? [Math.min(D[0], i0), Math.max(D[1], i1), Math.min(D[2], j0), Math.max(D[3], j1)] : [i0, i1, j0, j1];
  }
  // 싸우다 다리가 끊기거나 이어지면 그 자리의 높이만 다시
  bridges() {
    const B = this.key?.bridges; if (!B || !this.on) return; for (let n = 0; n < B.length; n++) { const b = B[n]; if (!!b.broken === this.bk[n]) continue; this.bk[n] = !!b.broken; const W = this.gw, H = this.gh, a = this.a, P = this.pits, p = b.w / 2 + 12, i0 = clamp((Math.min(b.ax, b.bx) - p) / CELL | 0, 0, W - 1), i1 = clamp((Math.max(b.ax, b.bx) + p) / CELL | 0, 0, W - 1), j0 = clamp((Math.min(b.ay, b.by) - p) / CELL | 0, 0, H - 1), j1 = clamp((Math.max(b.ay, b.by) + p) / CELL | 0, 0, H - 1); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const o = j * W + i; a[o] = this.cell((i + .5) * CELL, (j + .5) * CELL) + (P ? P[o] : 0); } const D = this.dirty; this.dirty = D ? [Math.min(D[0], i0), Math.max(D[1], i1), Math.min(D[2], j0), Math.max(D[3], j1)] : [i0, i1, j0, j1]; }
  }
  at(x, y) { if (!this.on) return 0; const W = this.gw, H = this.gh, a = this.a, fx = clamp(x / CELL - .5, 0, W - 1.001), fy = clamp(y / CELL - .5, 0, H - 1.001), i = fx | 0, j = fy | 0, u = fx - i, v = fy - j, o = j * W + i; return (a[o] * (1 - u) + a[o + 1] * u) * (1 - v) + (a[o + W] * (1 - u) + a[o + W + 1] * u) * v; }
  // 화면의 세계 자리 → 그 자리에 보이는 땅의 y (누른 곳 찾기)
  ground(x, y) { if (!this.on) return y; let py = y + this.top + 1, pd = py - this.at(x, py) - y; for (let k = this.top + 1; k >= this.low - 4; k -= 3) { const Y = y + k, d = Y - this.at(x, Y) - y; if (d <= 0) return pd > 0 ? Y + (py - Y) * (-d / (pd - d)) : Y; py = Y; pd = d; } return y; }
  // 싸우다 파인 자리만 다시 셈해 올린다
  patch(gl) {
    const [i0, i1, a0, a1] = this.dirty, W = this.gw, H = this.gh, a = this.a, up = Math.ceil((this.top + 4) / CELL) + 1, dn = Math.ceil(-this.low / CELL) + 2, j0 = Math.max(0, a0 - up), j1 = Math.min(H - 1, a1 + dn), w = i1 - i0 + 1, h = j1 - j0 + 1, out = new Float32Array(w * h * 4), bw = Math.ceil(W / 5); this.dirty = null;
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { let M = a[j * W + i], m = M; for (let k = Math.max(0, j - dn), e = Math.min(H - 1, j + up); k <= e; k++) { const q = a[k * W + i]; if (q > M) M = q; if (q < m) m = q; } const o = ((j - j0) * w + i - i0) * 4; out[o] = a[j * W + i]; out[o + 1] = M; out[o + 2] = m; out[o + 3] = Math.max(M, this.c1[(j / 5 | 0) * bw + (i / 5 | 0)]); }
    gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, this._t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, i0, j0, w, h, gl.RGBA, gl.FLOAT, out);
  }
  // 텍스처: R 높이, G 남쪽 창에서 가장 높은 곳, B 가장 낮은 곳, A 둘레(약 80px)에서 가장 높은 곳
  tex(gl) {
    this.bridges(); if (this._gl === gl && this._k === this.key && this._t) { if (this.dirty) this.patch(gl); return this._t; } this.dirty = null; if (this._t && this._gl === gl) gl.deleteTexture(this._t); this._gl = gl; this._k = this.key; const W = this.gw, H = this.gh, a = this.a, out = new Float32Array(W * H * 4), up = Math.ceil((this.top + 4) / CELL) + 1, dn = Math.ceil(-this.low / CELL) + 2, B = 5, bw = Math.ceil(W / B), bh = Math.ceil(H / B), c0 = new Float32Array(bw * bh).fill(-99);
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const o = (j / B | 0) * bw + (i / B | 0), h = a[j * W + i]; if (h > c0[o]) c0[o] = h; }
    const c1 = this.c1 = new Float32Array(bw * bh); for (let j = 0; j < bh; j++) for (let i = 0; i < bw; i++) { let m = -99; for (let q = Math.max(0, j - 4); q <= Math.min(bh - 1, j + 4); q++) for (let p = Math.max(0, i - 4); p <= Math.min(bw - 1, i + 4); p++) { const h = c0[q * bw + p]; if (h > m) m = h; } c1[j * bw + i] = m; }
    for (let i = 0; i < W; i++) { let any = false; for (let j = 0; j < H && !any; j++) any = a[j * W + i] !== 0; for (let j = 0; j < H; j++) { const o = j * W + i, q = o * 4; let M = a[o], m = M; if (any) for (let k = Math.max(0, j - dn); k <= Math.min(H - 1, j + up); k++) { const h = a[k * W + i]; if (h > M) M = h; if (h < m) m = h; } out[q] = a[o]; out[q + 1] = M; out[q + 2] = m; out[q + 3] = c1[(j / B | 0) * bw + (i / B | 0)]; } }
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, W, H, 0, gl.RGBA, gl.FLOAT, out); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return this._t = t;
  }
}
void texture;
// ── GLSL ── u_hm = (1/판 너비, 1/판 높이, 켬, 0)
//   seen(w)      화면의 세계 자리 w 에 보이는 땅의 높이 h (땅의 자리는 w + vec2(0,h))
//   hid(p,gy)    땅 gy 에 발을 딛고 선 그림의 점 p 가 앞쪽 땅에 가려지는가
//   tsh(g,h,s)   땅 g(높이 h)에 언덕이 드리우는 그늘 0~1
export const HGT = `uniform highp sampler2D u_hgt;uniform vec4 u_hm;
vec4 H4(vec2 p){return textureLod(u_hgt,p*u_hm.xy,0.);}float Hz(vec2 p){return textureLod(u_hgt,p*u_hm.xy,0.).r;}
float seen(vec2 w){vec4 q=H4(w);if(q.g-q.b<.6)return q.g;float a=q.g+1.,b=q.b-1.,st=max(3.,(a-b)/15.),pk=a,pd=1.;for(int i=0;i<17;i++){float k=a-st*float(i),d=k-Hz(w+vec2(0.,k));if(d<=0.){if(i==0)return k;float m=mix(k,pk,clamp(-d/(pd-d),0.,1.)),e=m-Hz(w+vec2(0.,m));return e>0.?mix(m,k,clamp(e/(e-d),0.,1.)):mix(m,pk,clamp(-e/(pd-e),0.,1.));}pk=k;pd=d;}return b;}
bool hid(vec2 p,float gy){float m=H4(vec2(p.x,min(p.y,gy))).g,y=gy+5.,e=p.y+m+1.;for(int i=0;i<16;i++){if(y>e)return false;if(y-Hz(vec2(p.x,y))<=p.y)return true;y+=5.;}return false;}
float tsh(vec2 g,float h,vec2 s){if(H4(g).a-h<3.)return 0.;float r=0.;for(int i=1;i<=6;i++){float k=float(i)*float(i+3)*1.25;if(Hz(g-s*k)-h>k)r=max(r,1.-.04*float(i));}return r;}`;
