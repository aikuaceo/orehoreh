// 공기(a): 낮게 깔리는 안개와 먼지(불빛을 받으면 물든다), 먼 곳의 옅음, 아침저녁 빛줄기, 구름 그림자, 세 깊이로 떠다니는 꽃가루·재·눈, 화면 맨 앞을 스치는 흐린 풀과 가지. (g1air)
//   안개·빛줄기는 마무리 단계(post.js) 안에서 함께 칠한다. 구름 그림자는 빛 지도에 곱하므로 병사도 그늘에 들어가면 함께 어두워진다.
import {rgba, alpha, LAY} from './batch.js';
import {SCR_V, texture} from './gl.js';
import {hash2} from '../sim/rng.js';
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, mixv = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));

// 판마다의 공기. mist 안개 색과 세기, thr 안개가 뭉치는 문턱, far 먼 곳의 색과 세기, sun 빛줄기(화면에서 빛이 나아가는 방향 x,y · 굵기 · 세기)와 색, cloud 구름 그늘의 색과 세기
const AIR = {
  day:   {mist: [.80, .86, .88, .20], thr: [.50, .86], far: [.74, .84, .92, .20], sun: [-.52, .85, 1, .05], sc: [1, .95, .80], cloud: [.66, .71, .81, .84]},
  dawn:  {mist: [.96, .84, .82, .42], thr: [.36, .80], far: [1.0, .82, .76, .26], sun: [-.74, .67, 1, .21], sc: [1, .80, .56], cloud: [.74, .74, .86, .55]},
  dusk:  {mist: [.92, .74, .62, .34], thr: [.40, .84], far: [1.0, .72, .54, .30], sun: [.76, .65, 1, .22], sc: [1, .70, .40], cloud: [.72, .68, .80, .55]},
  night: {mist: [1.06, 1.06, .92, .36], thr: [.36, .82], far: [.92, .92, .86, .24], sun: [.40, .92, 1.3, .07], sc: [.62, .76, 1], cloud: [.80, .84, .92, .6]},
};
export function airOf(stage, light, wx) {
  const A = structuredClone(AIR[light] || AIR.day), snow = stage.map?.base === 'snow', city = stage.map?.base === 'city';
  if (snow) { A.mist = [.90, .94, 1.0, A.mist[3] * .8]; A.far = [...mixv(A.far.slice(0, 3), [.88, .93, 1], .55), A.far[3]]; A.cloud = [.78, .83, .92, .6]; A.sun[3] *= .7; }
  if (wx === 'fog') { A.mist[3] = 0; A.far[3] += .08; A.sun[3] *= 1.1; A.cloud[3] = 0; } if (wx === 'rain') { A.far = [.62, .70, .80, .30]; A.sun[3] = 0; A.cloud[3] = 0; } if (wx === 'dust') { A.mist[3] *= .6; A.far[3] += .06; A.cloud[3] *= .5; } if (wx === 'blizzard') { A.sun[3] = 0; A.cloud[3] = 0; A.mist[3] *= .5; } if (wx === 'snow') { A.cloud[3] *= .4; A.sun[3] *= .5; } void city; return A;
}

const GLSL = `uniform sampler2D u_low;uniform vec2 u_map;uniform vec4 u_mc;uniform vec4 u_mt;uniform vec4 u_far;uniform vec4 u_sun;uniform vec4 u_sc;
vec4 air(vec2 s,vec2 w,vec3 L){vec2 q=floor(w*.5)*2.;vec3 G=u_amb.rgb+max(L-u_amb.rgb,0.)*1.8;float lo=texture(u_low,q/u_map).r;vec2 d=vec2(11.,4.)*u_t;
float a=texture(u_noi,(q*vec2(1.,1.9)-d)*.00036).r*.62+texture(u_noi,(q*vec2(1.,2.4)-d*1.9)*.00105+.37).g*.38;a=smoothstep(u_mt.x,u_mt.y,a)*u_mc.a*mix(.18,1.,lo)*mix(.7,1.15,s.y);vec3 c=u_mc.rgb*a;
if(u_fog.a>0.){vec2 e=u_par.xy*u_t;float b=texture(u_noi,(q*vec2(1.,1.7)-e)*.00040).r*.62+texture(u_noi,(q*vec2(1.,1.9)-e*1.7)*.00110+.3).g*.38;b=smoothstep(u_par.z,u_par.w,b)*u_fog.a*mix(.42,1.1,lo)*mix(.62,1.12,s.y);b=min(b,.9);c=c*(1.-b)+u_fog.rgb*b;a=a*(1.-b)+b;}
float f=smoothstep(.40,1.06,s.y);f=f*f*u_far.a;c=c*(1.-f)+u_far.rgb*f;a=a*(1.-f)+f;c*=G;
if(u_sun.w>0.){float p=dot(q,vec2(-u_sun.y,u_sun.x))/u_sun.z,k=texture(u_noi,vec2(p*.00135+u_t*.0011,.13)).r*.6+texture(u_noi,vec2(p*.0047-u_t*.0017,.61)).g*.4;k=smoothstep(.54,.80,k);k*=smoothstep(.02,.90,s.y)*(.55+.9*texture(u_noi,(q-d*2.)*.0012).g);c+=u_sc.rgb*k*u_sun.w*mix(u_amb.rgb,vec3(1.),.4);}
return vec4(c,a);}`;
const CLD_F = `in vec2 v_s;uniform sampler2D u_noi;uniform vec4 u_cam;uniform vec2 u_res;uniform float u_t;uniform vec4 u_c;out vec4 o;void main(){vec2 w=u_cam.xy+(vec2(v_s.x,1.-v_s.y)-.5)*u_res/u_cam.z,d=vec2(17.,6.)*u_t;float n=texture(u_noi,(w-d)*.00040).r*.74+texture(u_noi,(w-d*1.25)*.0015+.21).g*.26;o=vec4(mix(vec3(1.),u_c.rgb,smoothstep(.525,.605,n)*u_c.a),1.);}`;

// ── 맨 앞을 스치는 것들 ── 알파만 있는 흐린 그림 한 장(512x256)을 스스로 그린다: 풀 포기 셋, 솔가지, 잎가지, 마른 가지, 연기 뭉치
const FW = 512, FH = 256; let FRONT = null;
function frontArt() {
  const a = new Float32Array(FW * FH); let s = 91; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const dab = (x, y, r, v, X0, X1) => { for (let j = Math.max(0, y - r | 0); j <= Math.min(FH - 1, y + r + 1); j++) for (let i = Math.max(X0, x - r | 0); i <= Math.min(X1 - 1, x + r + 1); i++) { const q = 1 - Math.hypot(i + .5 - x, j + .5 - y) / r; if (q > 0) a[j * FW + i] = Math.max(a[j * FW + i], Math.min(1, q * 2.2) * v); } };
  const stroke = (x, y, an, len, r0, bend, v, X0, X1, leaf) => { let q = an; for (let t = 0; t < len; t += 1.4) { const k = t / len; dab(x, y, Math.max(.7, r0 * (1 - k * .85)), v, X0, X1); if (leaf) leaf(x, y, q, k); x += Math.cos(q) * 1.4; y += Math.sin(q) * 1.4; q += bend / len * 1.4; } };
  // 풀 포기 셋(0~128, 128~256, 256~352): 아래에서 위로
  for (const [X0, X1, n, L] of [[0, 128, 26, 96], [128, 256, 34, 74], [256, 352, 18, 112]]) for (let i = 0; i < n; i++) { const x = lerp(X0 + 26, X1 - 26, R()), up = -Math.PI / 2 + (x - (X0 + X1) / 2) / (X1 - X0) * 1.1 + (R() - .5) * .35; stroke(x, 128, up, L * (.55 + R() * .6), 2.6 + R() * 1.4, (R() - .5) * 1.3, .8 + R() * .2, X0 + 5, X1 - 5); if (X0 === 256) dab(x, 128 - L * .8, 0, 0, X0, X1); }
  // 솔가지(0~170, 아래 줄): 바늘잎이 촘촘
  { const X0 = 0, X1 = 170, nd = (x, y, q, k) => { if (k < .12) return; for (const sd of [-1, 1]) stroke(x, y, q + sd * (.55 + R() * .5), 15 * (1.1 - k * .5), .9, 0, .85, X0 + 4, X1 - 4); }; stroke(8, 142, .42, 150, 3.4, .25, 1, X0 + 4, X1 - 4, nd); stroke(56, 166, 1.0, 74, 2, -.3, 1, X0 + 4, X1 - 4, nd); stroke(84, 178, .1, 78, 2, .4, 1, X0 + 4, X1 - 4, nd); }
  // 잎가지(170~340)
  { const X0 = 170, X1 = 340, lf = (x, y, q, k) => { if (R() < .34) { const g = q + (R() < .5 ? -1 : 1) * (.5 + R() * .8), l = 7 + R() * 5; dab(x + Math.cos(g) * l, y + Math.sin(g) * l, 6.5 + R() * 2.5, .95, X0 + 4, X1 - 4); dab(x + Math.cos(g) * l * 1.7, y + Math.sin(g) * l * 1.7, 4, .9, X0 + 4, X1 - 4); } }; stroke(178, 140, .5, 150, 2.8, .2, 1, X0 + 4, X1 - 4, lf); stroke(222, 168, 1.15, 78, 1.8, -.4, 1, X0 + 4, X1 - 4, lf); stroke(240, 176, .15, 84, 1.8, .5, 1, X0 + 4, X1 - 4, lf); }
  // 마른 가지(340~512)
  { const X0 = 340, X1 = 512, br = (x, y, q, len, r, n) => { stroke(x, y, q, len, r, (R() - .5) * .7, 1, X0 + 4, X1 - 4); if (n > 0) for (let i = 0; i < 3; i++) { const t = .3 + i * .22; br(x + Math.cos(q) * len * t, y + Math.sin(q) * len * t, q + (i & 1 ? -1 : 1) * (.5 + R() * .4), len * .5, r * .62, n - 1); } }; br(348, 142, .55, 140, 3.4, 2); }
  // 연기 뭉치(352~512, 위 줄)
  { const N = noise2(R); for (let y = 0; y < 128; y++) for (let x = 0; x < 160; x++) { const q = Math.hypot((x - 80) / 78, (y - 64) / 60); a[y * FW + 352 + x] = Math.max(0, 1 - q * q) * (.35 + .65 * N(x / 34, y / 30)); } }
  // 흐리게: 칸마다 따로(옆 그림이 번져 들어오지 않게) 네모 흐림 세 번
  const cells = [[0, 0, 128, 128], [128, 0, 128, 128], [256, 0, 96, 128], [352, 0, 160, 128], [0, 128, 170, 128], [170, 128, 170, 128], [340, 128, 172, 128]], tmp = new Float32Array(FW * FH);
  for (const [cx, cy, cw, ch] of cells) for (let p = 0; p < 3; p++) { const r = 3; for (let y = cy; y < cy + ch; y++) { let q = 0; for (let k = -r; k <= r; k++) q += a[y * FW + clamp(cx + k, cx, cx + cw - 1)]; for (let x = cx; x < cx + cw; x++) { tmp[y * FW + x] = q / (2 * r + 1); q += a[y * FW + clamp(x + r + 1, cx, cx + cw - 1)] - a[y * FW + clamp(x - r, cx, cx + cw - 1)]; } } for (let x = cx; x < cx + cw; x++) { let q = 0; for (let k = -r; k <= r; k++) q += tmp[clamp(cy + k, cy, cy + ch - 1) * FW + x]; for (let y = cy; y < cy + ch; y++) { a[y * FW + x] = q / (2 * r + 1); q += tmp[clamp(y + r + 1, cy, cy + ch - 1) * FW + x] - tmp[clamp(y - r, cy, cy + ch - 1) * FW + x]; } } }
  const out = new Uint8Array(FW * FH * 4); for (let i = 0; i < FW * FH; i++) { out[i * 4] = out[i * 4 + 1] = out[i * 4 + 2] = 255; out[i * 4 + 3] = Math.round(clamp(a[i], 0, 1) * 255); } return out;
}
function noise2(R) { const g = Array.from({length: 256}, R), p = (i, j) => g[(j * 37 + i * 101) & 255]; return (x, y) => { const i = Math.floor(x), j = Math.floor(y); let a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); return (p(i, j) * (1 - a) + p(i + 1, j) * a) * (1 - b) + (p(i, j + 1) * (1 - a) + p(i + 1, j + 1) * a) * b; }; }
const CELL = {g0: [0, 0, 128, 128], g1: [128, 0, 128, 128], g2: [256, 0, 96, 128], smoke: [352, 0, 160, 128], pine: [0, 128, 170, 128], leaf: [170, 128, 170, 128], bare: [340, 128, 172, 128]};
const FR_V = `layout(location=0)in vec2 c;layout(location=1)in vec4 a;layout(location=2)in vec4 t;layout(location=3)in vec4 k;uniform vec2 u_res;out vec2 v_t;flat out vec4 v_c;out float v_y;void main(){vec2 p=a.xy+c*a.zw;v_y=p.y/u_res.y;gl_Position=vec4(p.x/u_res.x*2.-1.,1.-v_y*2.,0.,1.);v_t=mix(t.xy,t.zw,c);v_c=k;}`;
const FR_F = `in vec2 v_t;flat in vec4 v_c;in float v_y;uniform sampler2D u_a;uniform vec2 u_e;out vec4 o;void main(){float e=max(smoothstep(u_e.x,u_e.y,v_y),smoothstep(1.-u_e.x,1.-u_e.y,v_y)),a=texture(u_a,v_t).a*v_c.a*e;o=vec4(v_c.rgb*a,a);}`;

export class Air {
  constructor(v, deep) {
    this.v = v; this.d = deep; this.key = 'air1'; this.cur = null; this.k0 = ''; const M = v.w.M, gw = M.gw, gh = M.gh, n = gw * gh, a = new Float32Array(n), t = new Float32Array(n), WET = new Set(M.TYPES.map((x, i) => /deep|shallow|paddy|mud|ice/.test(x) ? i : -1));
    for (let i = 0; i < n; i++) a[i] = clamp(.62 - M.level[i] * .30 + (WET.has(M.type[i]) ? .42 : 0), 0, 1);
    for (let p = 0; p < 3; p++) for (const [st, r] of [[1, 5], [gw, 5]]) { for (let i = 0; i < n; i++) { let q = 0, c = 0; const x = i % gw, y = i / gw | 0; for (let k = -r; k <= r; k++) { const X = st === 1 ? x + k : x, Y = st === 1 ? y : y + k; if (X < 0 || Y < 0 || X >= gw || Y >= gh) continue; q += a[Y * gw + X]; c++; } t[i] = q / c; } a.set(t); }
    this.low = a; this.gw = gw; this.gh = gh; const s = v.w.stage, m = s.map; this.season = M.season || 'summer'; this.snow = m.base === 'snow'; this.city = m.base === 'city' || (m.features || []).some(f => f.t === 'area' && f.kind === 'city'); this.fn = 0; this.fb = new Float32Array(48 * 12);
  }
  get lowT() { if (!this._low) { const d = new Uint8Array(this.gw * this.gh * 4); for (let i = 0; i < this.low.length; i++) { d[i * 4] = this.low[i] * 255; d[i * 4 + 3] = 255; } this.v.gl.activeTexture(this.v.gl.TEXTURE15); this._low = texture(this.v.gl, this.gw, this.gh, {data: d}); } return this._low; }
  // 지금의 공기 값(빛·날씨가 바뀌면 몇 초에 걸쳐 따라감)
  now(rdt = 0) { const v = this.v, key = v.curL + '/' + v.curW; if (key !== this.k0) { this.k0 = key; this.left = 14; this.to = airOf(v.w.stage, v.curL, v.curW); } if (!this.cur) this.cur = structuredClone(this.to); else if (rdt > 0 && this.left > 0) { this.left -= rdt; const k = Math.min(1, rdt * .5); for (const n in this.to) this.cur[n] = mixv(this.cur[n], this.to[n], k); } return this.cur; }
  glsl() { return GLSL; }
  uniforms(u) { const v = this.v, gl = v.gl, A = this.now(), M = v.w.M; this.d.bind(3, this.lowT, u.u_low); gl.uniform2f(u.u_map, M.w, M.h); gl.uniform4f(u.u_mc, ...A.mist); gl.uniform4f(u.u_mt, A.thr[0], A.thr[1], 0, 0); gl.uniform4f(u.u_far, ...A.far); const l = Math.hypot(A.sun[0], A.sun[1]) || 1; gl.uniform4f(u.u_sun, A.sun[0] / l, A.sun[1] / l, A.sun[2], A.sun[3]); gl.uniform4f(u.u_sc, ...A.sc, 0); }
  // 구름 그림자: 빛 지도에 곱한다(땅도 병사도 함께 어두워진다)
  clouds(cx, cy, S) { const v = this.v, gl = v.gl, A = this.now(v.rdt || .016), c = A.cloud; if (c[3] < .02) return; const P = this.d.prog('cloud', SCR_V, CLD_F), u = P.u; gl.bindFramebuffer(gl.FRAMEBUFFER, v.lfb); gl.viewport(0, 0, v.lw, v.lh); gl.enable(gl.BLEND); gl.blendFunc(gl.ZERO, gl.SRC_COLOR); gl.useProgram(P.p); this.d.bind(2, this.d.noi, u.u_noi); gl.uniform4f(u.u_cam, cx, cy, S, 0); gl.uniform2f(u.u_res, v.W, v.H); gl.uniform1f(u.u_t, v.t); gl.uniform4f(u.u_c, ...c); this.d.quad(); gl.blendFunc(gl.ONE, gl.ONE); }
  // 떠다니는 것: 먼 것(작고 느리고 옅음) · 가운데 · 가까운 것(크고 흐리고 빠름). 카메라가 움직이면 깊이마다 다르게 미끄러진다
  motes(B, x0, y0, x1, y1, dt) {
    const v = this.v, X = v.X, w = v.w, W = x1 - x0, H = y1 - y0, t = v.t, ar = W * H / 330000 * (v.low ? .4 : this.d.mid ? .6 : 1), wd = w.wind || {x: 6, y: 0}, night = v.night, cx = v.cx, cy = v.cy; void dt;
    const lay = (n, sd, par, vx, vy, sway, fn) => { const SW = W + 120, SH = H + 120; for (let i = 0; i < n; i++) { const a = hash2(i, sd, 5), b = hash2(i, sd + 1, 5), c = hash2(i, sd + 2, 5), px = (((a * 7919 + t * vx * (.7 + c * .6) + Math.sin(t * (.5 + c) + i) * sway - cx * par) % SW) + SW) % SW - 60, py = (((b * 6101 + t * vy * (.7 + a * .6) + Math.cos(t * (.4 + b) + i * 2) * sway * .6 - cy * par) % SH) + SH) % SH - 60; fn(i, x0 + px, y0 + py, a, b, c); } };
    const emb = Math.min(1, (w.fires?.length || 0) / 3), wx = v.wx;
    if (wx === 'snow' || wx === 'blizzard') { const bz = wx === 'blizzard'; lay(Math.round(16 * ar), 60, 1.35, bz ? 640 : 60 + wd.x, bz ? 210 : 92, bz ? 0 : 22, (i, x, y, a, b, c) => B.add(3, 0, X.glowS, x, y, (.55 + c * .7) * (bz ? 2.2 : 1), .55 + c * .7, bz ? .3 : 0, rgba(244, 249, 255, 60 + 70 * b), 120 << 8)); return; }
    if (wx === 'rain') return;
    if (emb > 0 || this.city) { // 재와 불티
      lay(Math.round((26 + 30 * emb) * ar), 40, 1.02, 22 + wd.x, -10, 16, (i, x, y, a, b, c) => { const k = i % 4; B.add(3, 0, k ? X.w2 : X.d3, x, y, 1, 1, 0, k === 1 && emb ? rgba(255, 170 + 60 * c, 90, 230 * (.45 + .55 * Math.sin(t * 5 + i * 1.7))) : rgba(70 + 40 * c, 64 + 36 * c, 62 + 34 * c, 150), k === 1 && emb ? 255 << 8 | 255 : 40 << 8); });
      lay(Math.round(7 * ar), 44, 1.3, 46 + wd.x * 1.4, 14, 26, (i, x, y, a, b, c) => B.add(3, 0, X.glowS, x, y, .5 + c * .5, .5 + c * .5, 0, rgba(60, 54, 54, 120), 40 << 8)); }
    if (night) { if (this.season === 'summer') lay(Math.round(9 * ar), 50, 1, 5, -2, 34, (i, x, y, a, b, c) => { const k = Math.max(0, Math.sin(t * (1.1 + c) + i * 2.3)); if (k > .05) { B.add(3, 0, X.w2, x, y, 1, 1, 0, rgba(214, 255, 130, 235 * k), 255 << 8 | 255); B.add(3, 0, X.glowS, x, y, .55, .55, 0, rgba(150, 230, 80, 90 * k), 255 << 8 | 255); } }); return; }
    if (this.snow) { lay(Math.round(26 * ar), 30, 1.0, 16 + wd.x, 10, 14, (i, x, y, a, b, c) => B.add(3, 0, X.w1, x, y, 1.4, 1.4, 0, rgba(255, 255, 255, 220 * Math.max(0, Math.sin(t * 2.2 + i * 1.9))), 200 << 8)); return; }
    // 꽃가루·풀씨(봄·여름), 가랑잎(가을)
    const warm = v.amb[0] > v.amb[2] * 1.02, col = this.season === 'autumn' ? [236, 190, 120] : warm ? [255, 226, 168] : [255, 250, 222];
    lay(Math.round(22 * ar), 20, .96, 7 + wd.x * .5, 2, 12, (i, x, y, a, b, c) => B.add(3, 0, X.w1, x, y, 1.2, 1.2, 0, rgba(...col, 170 * (.35 + .65 * Math.abs(Math.sin(t * .9 + i)))), 150 << 8)); lay(Math.round(13 * ar), 23, 1.1, 12 + wd.x * .8, 4, 20, (i, x, y, a, b, c) => B.add(3, 0, X.w2, x, y, 1, 1, 0, rgba(...col, 200 * (.4 + .6 * Math.abs(Math.sin(t * .7 + i * 1.3)))), 150 << 8));
    lay(Math.round(6 * ar), 26, 1.32, 24 + wd.x, 7, 34, (i, x, y, a, b, c) => B.add(3, 0, X.glowS, x, y, .45 + c * .55, .45 + c * .55, 0, rgba(...col, 70 + 50 * b), 150 << 8));
    if (this.season === 'autumn') lay(Math.round(9 * ar), 28, 1.08, 26 + wd.x, 20, 30, (i, x, y, a, b, c) => B.add(3, 0, X.leaf, x, y, 1.2, 1.2 * Math.cos(t * 3 + i), t * 2 + i, rgba(226, 150 - 50 * c, 60, 235), 40 << 8));
  }
  // 맨 앞: 화면 맨 위와 맨 아래 가장자리에만 걸리는 흐린 풀과 가지. 카메라보다 1.25배 빠르게 미끄러진다
  front(cx, cy, S) {
    const v = this.v, gl = v.gl, W = v.CW || v.W, H = v.CH || v.H, q = v.q1; if (v.low || this.d.mid) return; const A = v.amb, f = this.fb; let n = 0; const day = (A[0] + A[1] + A[2]) / 3, snow = this.snow, col = k => { const b = snow ? [.30, .33, .40] : this.season === 'autumn' ? [.22, .15, .09] : this.season === 'winter' ? [.17, .15, .15] : this.season === 'spring' ? [.13, .18, .09] : [.07, .13, .07]; return b.map((x, i) => x * (.5 + .5 * A[i]) * (.8 + k * .4)); };
    const put = (c, x, y, w, h, fx, fy, k, al) => { if (n >= 48 || x > W || x + w < 0) return; const o = n++ * 12, [tx, ty, tw, th] = CELL[c], C = col(k); f[o] = x; f[o + 1] = y; f[o + 2] = w; f[o + 3] = h; f[o + 4] = (fx ? tx + tw : tx) / FW; f[o + 5] = (fy ? ty + th : ty) / FH; f[o + 6] = (fx ? tx : tx + tw) / FW; f[o + 7] = (fy ? ty : ty + th) / FH; f[o + 8] = C[0]; f[o + 9] = C[1]; f[o + 10] = C[2]; f[o + 11] = al; };
    const PX = 1.25 * S, sway = i => Math.sin(v.t * .9 + i * 1.7) * 3 * q, row = (step, sd, fn) => { const st = step * q, off = (cx - v.w.M.w / 2) * PX, i0 = Math.floor((off - W / 2) / st) - 1, i1 = Math.ceil((off + W / 2) / st) + 1; for (let i = i0; i <= i1; i++) { const a = hash2(i, sd, 3), b = hash2(i, sd, 9), c = hash2(i, sd, 15); fn(i, i * st + (a - .5) * st * .7 - off + W / 2, a, b, c); } }, ty = clamp((cy - v.w.M.h / 2) * .25 * S, -14 * q, 14 * q);
    if (!this.city) row(150, 71, (i, x, a, b, c) => { if (b < .28) return; const g = ['g0', 'g1', 'g2'][c * 3 | 0], k = (.62 + a * .5) * q, [, , tw, th] = CELL[g]; put(g, x + sway(i) - tw * k / 2, H - th * k * (.50 + .22 * c) - ty * .6, tw * k, th * k, a > .5, false, b, .78); });
    const twig = snow || this.season === 'winter' ? ['bare', 'pine'] : this.season === 'autumn' ? ['bare', 'leaf'] : ['leaf', 'pine']; if (!this.city) row(420, 77, (i, x, a, b, c) => { if (b < .30) return; const g = twig[c * 2 | 0], k = (.8 + a * .4) * q, [, , tw, th] = CELL[g]; put(g, x + sway(i + 5) * .6, -th * k * (.42 + .16 * c) - ty * .6, tw * k, th * k, a > .5, false, b, .8); });
    if (!n) return; const P = this.d.prog('front', FR_V, FR_F), u = P.u; if (!this.fv) this.initFront(); gl.useProgram(P.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); this.d.bind(0, this.ft, u.u_a); gl.uniform2f(u.u_res, W, H); gl.uniform2f(u.u_e, .895, .995); gl.bindVertexArray(this.fv); gl.bindBuffer(gl.ARRAY_BUFFER, this.fbuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, f, 0, n * 12); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); gl.bindVertexArray(null); v.stats.draws++;
  }
  initFront() { const gl = this.v.gl; gl.activeTexture(gl.TEXTURE15); this.ft = texture(gl, FW, FH, {data: FRONT ||= frontArt()}); this.fv = gl.createVertexArray(); gl.bindVertexArray(this.fv); this.fq = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.fq); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); this.fbuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.fbuf); gl.bufferData(gl.ARRAY_BUFFER, this.fb.byteLength, gl.DYNAMIC_DRAW); for (let i = 0; i < 3; i++) { gl.enableVertexAttribArray(i + 1); gl.vertexAttribPointer(i + 1, 4, gl.FLOAT, false, 48, i * 16); gl.vertexAttribDivisor(i + 1, 1); } gl.bindVertexArray(null); }
  dispose() { const gl = this.v.gl; for (const t of [this._low, this.ft]) if (t) gl.deleteTexture(t); if (this.fv) { gl.deleteVertexArray(this.fv); gl.deleteBuffer(this.fbuf); gl.deleteBuffer(this.fq); } this._low = this.ft = this.fv = null; }
}
export const hot = (v, m) => { if (!v.deep) return; v.deep.air.dispose(); v.deep.drop(/air|cloud|front/); v.deep.air = new m.Air(v, v.deep); };
void LAY; void alpha;
