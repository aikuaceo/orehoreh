// 공기(a): 낮게 깔리는 안개와 먼지(불빛을 받으면 물든다), 먼 곳의 옅음, 아침저녁 빛줄기, 구름 그림자, 세 깊이로 떠다니는 꽃가루·재·눈, 화면 맨 앞을 스치는 흐린 풀과 가지. (g1air)
//   안개·빛줄기는 마무리 단계(post.js) 안에서 함께 칠한다. 구름 그림자는 빛 지도에 곱하므로 병사도 그늘에 들어가면 함께 어두워진다.
import {rgba, alpha, LAY} from './batch.js';
import {SCR_V, texture} from './gl.js';
import {hash2} from '../sim/rng.js';
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, mixv = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));

// 판마다의 공기. mist 안개 색과 세기, thr 안개가 뭉치는 문턱, far 먼 곳의 색과 세기, sun 빛줄기(화면에서 빛이 나아가는 방향 x,y · 굵기 · 세기)와 색, cloud 구름 그늘의 색과 세기
const AIR = {
  day:   {mist: [.80, .86, .88, .20], thr: [.50, .86], far: [.74, .84, .92, .20], sun: [-.52, .85, 1, .05], sc: [1, .95, .80], cloud: [.60, .66, .80, .86]},
  dawn:  {mist: [.96, .84, .82, .42], thr: [.36, .80], far: [1.0, .82, .76, .26], sun: [-.74, .67, 1, .21], sc: [1, .80, .56], cloud: [.74, .74, .86, .55]},
  dusk:  {mist: [.92, .74, .62, .34], thr: [.40, .84], far: [1.0, .72, .54, .30], sun: [.76, .65, 1, .22], sc: [1, .70, .40], cloud: [.72, .68, .80, .55]},
  night: {mist: [1.06, 1.06, .92, .36], thr: [.36, .82], far: [.92, .92, .86, .24], sun: [.40, .92, 1.3, .07], sc: [.62, .76, 1], cloud: [.60, .65, .78, .88]},
};
export function airOf(stage, light, wx) {
  const A = structuredClone(AIR[light] || AIR.day), snow = stage.map?.base === 'snow', city = stage.map?.base === 'city';
  if (snow) { A.mist = [.90, .94, 1.0, A.mist[3] * .8]; A.far = [...mixv(A.far.slice(0, 3), [.88, .93, 1], .55), A.far[3]]; A.cloud = [.78, .83, .92, .6]; A.sun[3] *= .7; }
  if (wx === 'fog') { A.mist[3] = 0; A.far[3] += .08; A.sun[3] *= 1.1; A.cloud[3] = 0; } if (wx === 'rain') { A.far = [.62, .70, .80, .30]; A.sun[3] = 0; A.cloud[3] = 0; } if (wx === 'dust') { A.mist[3] *= .6; A.far[3] += .04; A.cloud[3] *= .5; if (light === 'dusk') { A.mist = [.88, .78, .70, A.mist[3]]; A.far = [.92, .76, .64, A.far[3]]; } } if (wx === 'blizzard') { A.sun[3] = 0; A.cloud[3] = 0; A.mist[3] *= .5; } if (wx === 'snow') { A.cloud[3] *= .4; A.sun[3] *= .5; } A.thr[2] = wx === 'fog' ? 1 : 0; void city; return A;
}

const GLSL = `uniform sampler2D u_low;uniform vec2 u_map;uniform vec4 u_mc;uniform vec4 u_mt;uniform vec4 u_far;uniform vec4 u_sun;uniform vec4 u_sc;
vec4 air(vec2 s,vec2 w,vec3 L){vec2 q=floor(w*.5)*2.;vec3 G=u_amb.rgb+max(L-u_amb.rgb,0.)*.55;float lo=texture(u_low,q/u_map).r;vec2 d=vec2(11.,4.)*u_t;
float a=texture(u_noi,(q*vec2(1.,1.9)-d)*.00036).r*.62+texture(u_noi,(q*vec2(1.,2.4)-d*1.9)*.00105+.37).g*.38;a=smoothstep(u_mt.x,u_mt.y,a)*u_mc.a*mix(.18,1.,lo)*mix(.7,1.15,s.y);vec3 c=u_mc.rgb*a;
if(u_fog.a>0.){vec2 e=u_par.xy*u_t;float b=texture(u_noi,(q*vec2(1.,1.7)-e)*.00040).r*.62+texture(u_noi,(q*vec2(1.,1.9)-e*1.7)*.00110+.3).g*.38;b=smoothstep(u_par.z,u_par.w,b)*u_fog.a*mix(.42,1.1,lo)*mix(.62,1.12,s.y);b=min(b,.9);c=c*(1.-b)+u_fog.rgb*b;a=a*(1.-b)+b;}
float f=smoothstep(.40,1.06,s.y);f=f*f*u_far.a;c=c*(1.-f)+u_far.rgb*f;a=a*(1.-f)+f;c*=G;if(u_mt.z>.5&&a>.20){float hk=(.20+(a-.20)*.26)/a;c*=hk;a*=hk;}
if(u_sun.w>0.){float p=dot(q,vec2(-u_sun.y,u_sun.x))/u_sun.z,k=texture(u_noi,vec2(p*.00135+u_t*.0011,.13)).r*.6+texture(u_noi,vec2(p*.0047-u_t*.0017,.61)).g*.4;k=smoothstep(.54,.80,k);k*=smoothstep(.02,.90,s.y)*(.55+.9*texture(u_noi,(q-d*2.)*.0012).g);c+=u_sc.rgb*k*u_sun.w*mix(u_amb.rgb,vec3(1.),.4)*mix(1.,.72,u_mt.z);}
return vec4(c,a);}`;
const CLD_F = `in vec2 v_s;uniform sampler2D u_noi;uniform sampler2D u_mask;uniform vec2 u_map;uniform vec4 u_cam;uniform vec2 u_res;uniform float u_t;uniform vec4 u_c;out vec4 o;void main(){vec2 w=u_cam.xy+(vec2(v_s.x,1.-v_s.y)-.5)*u_res/u_cam.z,d=vec2(17.,6.)*u_t,q=w-d;q+=(texture(u_noi,q.yx*.0008+.5).rg-.5)*110.;q=vec2(q.x*.80+q.y*.60,q.y*.80-q.x*.60);float n=texture(u_noi,q*.0005).r*.58+texture(u_noi,(q-d*.2).yx*.0014+.21).g*.32+texture(u_noi,(q-d*.4)*.0034+vec2(.6,.1)).r*.10,k=smoothstep(.45,.70,n)*u_c.a*mix(1.,.5,smoothstep(.1,.3,texture(u_mask,w/u_map).r));o=vec4(mix(vec3(1.),u_c.rgb,k),1.);}`;

// ── 맨 앞을 스치는 것들 ── 그림 한 장(512x256)을 스스로 그린다: 풀 포기 셋, 솔가지, 잎가지, 마른 가지, 연기 뭉치. 알파 = 모양, 빨강 = 밝기(볕 받은 잎과 그늘진 잎)
const FW = 512, FH = 256; let FRONT = null;
function frontArt() {
  const a = new Float32Array(FW * FH), l = new Float32Array(FW * FH); let s = 91; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
  // 점 하나를 찍는다: 나중에 찍은 것이 위에 온다(q = 덮는 정도, v = 밝기)
  const px = (i, j, q, v, X0, X1) => { if (i < X0 || i >= X1 || j < 0 || j >= FH || q <= 0) return; const o = j * FW + i; q = Math.min(1, q); l[o] = l[o] * (1 - q) + v * q; a[o] = a[o] + (1 - a[o]) * q; };
  const dab = (x, y, r, v, X0, X1) => { for (let j = y - r - 1 | 0; j <= y + r + 1; j++) for (let i = x - r - 1 | 0; i <= x + r + 1; i++) px(i, j, r + .5 - Math.hypot(i + .5 - x, j + .5 - y), v, X0, X1); };
  const line = (x, y, an, len, r0, bend, v, X0, X1, on) => { let q = an; for (let t = 0; t < len; t += 1) { const k = t / len; dab(x, y, Math.max(.35, r0 * (1 - k * .9)), v * (.8 + .4 * k), X0, X1); if (on) on(x, y, q, k); x += Math.cos(q); y += Math.sin(q); q += bend / len; } };
  // 잎 하나: 끝이 뾰족한 갸름한 잎, 가운데 줄은 어둡게
  const leaf = (x, y, an, L, w, v, X0, X1) => { const c = Math.cos(an), e = Math.sin(an); for (let j = -L | 0; j <= L; j++) for (let i = -L | 0; i <= L; i++) { const u = (i * c + j * e) / L, d = Math.abs(-i * e + j * c), h = u < 0 ? 0 : w * Math.sin(Math.PI * Math.pow(u, .75)); px(x + i | 0, y + j | 0, h + .4 - d, v * (d < .7 ? .72 : -i * e + j * c > 0 ? .86 : 1.1), X0, X1); } };
  // 풀 포기 셋(0~128, 128~256, 256~352): 아래에서 위로, 뒤에 선 잎은 어둡게
  for (const [X0, X1, n, L] of [[0, 128, 24, 98], [128, 256, 30, 74], [256, 352, 16, 112]]) for (let i = 0; i < n; i++) { const x = lerp(X0 + 26, X1 - 26, R()), up = -Math.PI / 2 + (x - (X0 + X1) / 2) / (X1 - X0) * 1.1 + (R() - .5) * .3; line(x, 128, up, L * (.5 + R() * .55), 2.1 + R() * 1.1, (R() - .5) * 1.4, .35 + .6 * i / n, X0 + 5, X1 - 5); }
  // 솔가지(0~170, 아래 줄): 가지마다 바늘잎이 촘촘
  { const X0 = 4, X1 = 166, nd = (x, y, q, k) => { if (k < .10) return; for (const sd of [-1, 1]) if (R() < .8) line(x, y, q + sd * (.45 + R() * .55), 13 * (1.15 - k * .5), .55, sd * .15, .45 + R() * .55, X0, X1); }; for (const [x, y, q, len, r, bd] of [[6, 134, .40, 150, 2.4, .25], [50, 153, .95, 70, 1.5, -.25], [80, 164, .10, 78, 1.5, .4], [104, 172, .75, 52, 1.2, -.2]]) line(x, y, q, len, r, bd, .30, X0, X1, nd); }
  // 잎가지(170~340)
  { const X0 = 174, X1 = 336, lf = (x, y, q, k) => { if (R() < .30 && k > .08) { const sd = R() < .5 ? -1 : 1, g = q + sd * (.45 + R() * .7); leaf(x, y, g, 13 + R() * 6, 3.6 + R() * 1.4, .40 + R() * .6, X0, X1); } }; for (const [x, y, q, len, r, bd] of [[176, 134, .46, 150, 2.2, .2], [216, 152, 1.10, 72, 1.4, -.4], [236, 160, .12, 88, 1.4, .5], [262, 172, .85, 56, 1.2, -.3]]) line(x, y, q, len, r, bd, .28, X0, X1, lf); }
  // 마른 가지(340~512)
  { const X0 = 344, X1 = 508, br = (x, y, q, len, r, n) => { line(x, y, q, len, r, (R() - .5) * .7, .5, X0, X1); if (n > 0) for (let i = 0; i < 3; i++) { const t = .3 + i * .22; br(x + Math.cos(q) * len * t, y + Math.sin(q) * len * t, q + (i & 1 ? -1 : 1) * (.5 + R() * .4), len * .5, r * .62, n - 1); } }; br(346, 134, .55, 140, 2.8, 2); }
  // 연기 뭉치(352~512, 위 줄)
  { const N = noise2(R); for (let y = 0; y < 128; y++) for (let x = 0; x < 160; x++) { const q = Math.hypot((x - 80) / 78, (y - 64) / 60); a[y * FW + 352 + x] = Math.max(0, 1 - q * q) * (.35 + .65 * N(x / 34, y / 30)); l[y * FW + 352 + x] = .6; } }
  // 살짝만 흐리게(카메라 바로 앞이라 초점이 조금 나갔다): 칸마다 따로, 네모 흐림 두 번
  const cells = [[0, 0, 128, 128], [128, 0, 128, 128], [256, 0, 96, 128], [0, 128, 170, 128], [170, 128, 170, 128], [340, 128, 172, 128]], tmp = new Float32Array(FW * FH); for (let i = 0; i < l.length; i++) l[i] *= a[i];
  for (const b of [a, l]) for (const [cx, cy, cw, ch] of cells) for (let p = 0; p < 2; p++) { for (let y = cy; y < cy + ch; y++) for (let x = cx; x < cx + cw; x++) { let q = 0; for (let k = -1; k <= 1; k++) q += b[y * FW + clamp(x + k, cx, cx + cw - 1)]; tmp[y * FW + x] = q / 3; } for (let y = cy; y < cy + ch; y++) for (let x = cx; x < cx + cw; x++) { let q = 0; for (let k = -1; k <= 1; k++) q += tmp[clamp(y + k, cy, cy + ch - 1) * FW + x]; b[y * FW + x] = q / 3; } }
  const out = new Uint8Array(FW * FH * 4); for (let i = 0; i < FW * FH; i++) { out[i * 4] = out[i * 4 + 1] = out[i * 4 + 2] = Math.round(clamp(a[i] > .004 ? l[i] / a[i] : 0, 0, 1) * 255); out[i * 4 + 3] = Math.round(clamp(a[i], 0, 1) * 255); } return out;
}
function noise2(R) { const g = Array.from({length: 256}, R), p = (i, j) => g[(j * 37 + i * 101) & 255]; return (x, y) => { const i = Math.floor(x), j = Math.floor(y); let a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); return (p(i, j) * (1 - a) + p(i + 1, j) * a) * (1 - b) + (p(i, j + 1) * (1 - a) + p(i + 1, j + 1) * a) * b; }; }
const CELL = {g0: [0, 0, 128, 128], g1: [128, 0, 128, 128], g2: [256, 0, 96, 128], smoke: [352, 0, 160, 128], pine: [0, 128, 170, 128], leaf: [170, 128, 170, 128], bare: [340, 128, 172, 128]};
const FR_V = `layout(location=0)in vec2 c;layout(location=1)in vec4 a;layout(location=2)in vec4 t;layout(location=3)in vec4 k;uniform vec2 u_res;out vec2 v_t;flat out vec4 v_c;out float v_y;void main(){vec2 p=a.xy+c*a.zw;v_y=p.y/u_res.y;gl_Position=vec4(p.x/u_res.x*2.-1.,1.-v_y*2.,0.,1.);v_t=mix(t.xy,t.zw,c);v_c=k;}`;
const FR_F = `in vec2 v_t;flat in vec4 v_c;in float v_y;uniform sampler2D u_a;uniform vec4 u_e;out vec4 o;void main(){float e=max(smoothstep(u_e.x,u_e.y,v_y),1.-smoothstep(u_e.z,u_e.w,v_y));vec4 q=texture(u_a,v_t);float a=q.a*v_c.a*e;o=vec4(v_c.rgb*(.55+1.25*q.r)*a,a);}`;

export class Air {
  constructor(v, deep) {
    this.v = v; this.d = deep; this.key = 'air1'; this.cur = null; this.k0 = ''; const M = v.w.M, gw = M.gw, gh = M.gh, n = gw * gh, a = new Float32Array(n), t = new Float32Array(n), WET = new Set(M.TYPES.map((x, i) => /deep|shallow|paddy|mud|ice/.test(x) ? i : -1));
    for (let i = 0; i < n; i++) a[i] = clamp(.62 - M.level[i] * .30 + (WET.has(M.type[i]) ? .42 : 0), 0, 1);
    for (let p = 0; p < 3; p++) for (const [st, r] of [[1, 5], [gw, 5]]) { for (let i = 0; i < n; i++) { let q = 0, c = 0; const x = i % gw, y = i / gw | 0; for (let k = -r; k <= r; k++) { const X = st === 1 ? x + k : x, Y = st === 1 ? y : y + k; if (X < 0 || Y < 0 || X >= gw || Y >= gh) continue; q += a[Y * gw + X]; c++; } t[i] = q / c; } a.set(t); }
    this.low = a; this.gw = gw; this.gh = gh; const s = v.w.stage, m = s.map; this.season = M.season || 'summer'; this.snow = m.base === 'snow'; this.sea = m.base === 'sea' || (m.features || []).some(f => /deck|hull|ship/.test((f.t || '') + (f.kind || ''))) || this.water(M) > .3; this.city = m.base === 'city' || (m.features || []).some(f => f.t === 'area' && f.kind === 'city'); this.fn = 0; this.fb = new Float32Array(48 * 12);
  }
  water(M) { let n = 0; const D = M.TYPES.indexOf('deep'); for (let i = 0; i < M.type.length; i += 7) if (M.type[i] === D) n++; return n * 7 / M.type.length; }
  get lowT() { if (!this._low) { const d = new Uint8Array(this.gw * this.gh * 4); for (let i = 0; i < this.low.length; i++) { d[i * 4] = this.low[i] * 255; d[i * 4 + 3] = 255; } this.v.gl.activeTexture(this.v.gl.TEXTURE15); this._low = texture(this.v.gl, this.gw, this.gh, {data: d}); } return this._low; }
  // 지금의 공기 값(빛·날씨가 바뀌면 몇 초에 걸쳐 따라감)
  now(rdt = 0) { const v = this.v, key = v.curL + '/' + v.curW; if (key !== this.k0) { this.k0 = key; this.left = 14; this.to = airOf(v.w.stage, v.curL, v.curW); } if (!this.cur) this.cur = structuredClone(this.to); else if (rdt > 0 && this.left > 0) { this.left -= rdt; const k = Math.min(1, rdt * .5); for (const n in this.to) this.cur[n] = mixv(this.cur[n], this.to[n], k); } return this.cur; }
  glsl() { return GLSL; }
  uniforms(u) { const v = this.v, gl = v.gl, A = this.now(), M = v.w.M; this.d.bind(3, this.lowT, u.u_low); gl.uniform2f(u.u_map, M.w, M.h); gl.uniform4f(u.u_mc, ...A.mist); gl.uniform4f(u.u_mt, A.thr[0], A.thr[1], A.thr[2], 0); gl.uniform4f(u.u_far, ...A.far); const l = Math.hypot(A.sun[0], A.sun[1]) || 1; gl.uniform4f(u.u_sun, A.sun[0] / l, A.sun[1] / l, A.sun[2], A.sun[3]); gl.uniform4f(u.u_sc, ...A.sc, 0); }
  // 구름 그림자: 빛 지도에 곱한다(땅도 병사도 함께 어두워진다)
  clouds(cx, cy, S) { const v = this.v, gl = v.gl, A = this.now(v.rdt || .016), c = A.cloud; if (c[3] < .02) return; const P = this.d.prog('cloud', SCR_V, CLD_F), u = P.u; gl.bindFramebuffer(gl.FRAMEBUFFER, v.lfb); gl.viewport(0, 0, v.lw, v.lh); gl.enable(gl.BLEND); gl.blendFunc(gl.ZERO, gl.SRC_COLOR); gl.useProgram(P.p); this.d.bind(2, this.d.noi, u.u_noi); this.d.bind(3, v.mtex, u.u_mask); gl.uniform2f(u.u_map, v.w.M.w, v.w.M.h); gl.uniform4f(u.u_cam, cx, cy, S, 0); gl.uniform2f(u.u_res, v.W, v.H); gl.uniform1f(u.u_t, v.t); gl.uniform4f(u.u_c, ...c); this.d.quad(); gl.blendFunc(gl.ONE, gl.ONE); }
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
    const v = this.v, gl = v.gl, W = v.CW || v.W, H = v.CH || v.H, q = v.q1; if (v.low || this.d.mid || this.sea) return; const A = v.amb, f = this.fb; let n = 0; const C = v.lit?.c || [.5, .56, .74], day = (A[0] + A[1] + A[2]) / 3, snow = this.snow, col = k => { const b = snow ? [.30, .33, .40] : this.season === 'autumn' ? [.22, .15, .09] : this.season === 'winter' ? [.17, .15, .15] : this.season === 'spring' ? [.13, .18, .09]   : [.10, .19, .08]; const g = b[0] * .3 + b[1] * .59 + b[2] * .11, w = v.curL === 'day' ? .15 : .45; return b.map((x, i) => lerp(x, g, w) * C[i] * 1.75 * (day < .8 ? A[i] * .95 : 1) * (.8 + k * .4)); };
    const put = (c, x, y, w, h, fx, fy, k, al) => { if (n >= 48 || x > W || x + w < 0) return; const o = n++ * 12, [tx, ty, tw, th] = CELL[c], C = col(k); f[o] = x; f[o + 1] = y; f[o + 2] = w; f[o + 3] = h; f[o + 4] = (fx ? tx + tw : tx) / FW; f[o + 5] = (fy ? ty + th : ty) / FH; f[o + 6] = (fx ? tx : tx + tw) / FW; f[o + 7] = (fy ? ty : ty + th) / FH; f[o + 8] = C[0]; f[o + 9] = C[1]; f[o + 10] = C[2]; f[o + 11] = al; };
    const PX = 1.25 * S, sway = i => Math.sin(v.t * .9 + i * 1.7) * 3 * q, row = (step, sd, fn) => { const st = step * q, off = (cx - v.w.M.w / 2) * PX, i0 = Math.floor((off - W / 2) / st) - 1, i1 = Math.ceil((off + W / 2) / st) + 1; for (let i = i0; i <= i1; i++) { const a = hash2(i, sd, 3), b = hash2(i, sd, 9), c = hash2(i, sd, 15); fn(i, i * st + (a - .5) * st * .7 - off + W / 2, a, b, c); } }, ty = clamp((cy - v.w.M.h / 2) * .25 * S, -14 * q, 14 * q);
    if (!this.city) row(150, 71, (i, x, a, b, c) => { if (b < .28) return; const g = ['g0', 'g1', 'g2'][c * 3 | 0], k = (.50 + a * .35) * q, [, , tw, th] = CELL[g]; put(g, x + sway(i) - tw * k / 2, H - th * k * (.50 + .22 * c) - ty * .6, tw * k, th * k, a > .5, false, b, .78); });
    const twig = snow || this.season === 'winter' ? ['bare', 'pine'] : this.season === 'autumn' ? ['bare', 'leaf'] : ['leaf', 'pine']; if (v.play && !v.play.bare && !this.city) row(340, 77, (i, x, a, b, c) => { const g = twig[c * 2 | 0], k = (.95 + a * .35) * q, [, , tw, th] = CELL[g], o = (x + tw * k / 2) / W - .5, al = clamp((Math.abs(o) - .20) / .12, 0, 1); if (al <= 0) return; put(g, x + sway(i + 5) * .6, -th * k * (.16 + .12 * c) - ty * .6, tw * k, th * k, o > 0, false, b, .94 * al); });
    if (!n) return; const P = this.d.prog('front', FR_V, FR_F), u = P.u; if (!this.fv) this.initFront(); gl.useProgram(P.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); this.d.bind(0, this.ft, u.u_a); gl.uniform2f(u.u_res, W, H); gl.uniform4f(u.u_e, .845, .925, .24, .42); gl.bindVertexArray(this.fv); gl.bindBuffer(gl.ARRAY_BUFFER, this.fbuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, f, 0, n * 12); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); gl.bindVertexArray(null); v.stats.draws++;
  }
  initFront() { const gl = this.v.gl; gl.activeTexture(gl.TEXTURE15); this.ft = texture(gl, FW, FH, {data: FRONT ||= frontArt()}); this.fv = gl.createVertexArray(); gl.bindVertexArray(this.fv); this.fq = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.fq); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); this.fbuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.fbuf); gl.bufferData(gl.ARRAY_BUFFER, this.fb.byteLength, gl.DYNAMIC_DRAW); for (let i = 0; i < 3; i++) { gl.enableVertexAttribArray(i + 1); gl.vertexAttribPointer(i + 1, 4, gl.FLOAT, false, 48, i * 16); gl.vertexAttribDivisor(i + 1, 1); } gl.bindVertexArray(null); }
  dispose() { const gl = this.v.gl; for (const t of [this._low, this.ft]) if (t) gl.deleteTexture(t); if (this.fv) { gl.deleteVertexArray(this.fv); gl.deleteBuffer(this.fbuf); gl.deleteBuffer(this.fq); } this._low = this.ft = this.fv = null; }
}
export const hot = (v, m) => { if (!v.deep) return; v.deep.air.dispose(); v.deep.drop(/air|cloud|front/); v.deep.air = new m.Air(v, v.deep); };
void LAY; void alpha;
