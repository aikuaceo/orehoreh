// 주작(朱雀): 고구려 무덤 벽화의 붉은 새. 볏 셋, 긴 목, 깃 하나하나가 따로 노는 두 날개, 눈무늬 꽁지깃 다섯, 불타는 깃 끝.
//  깃은 뼈에 붙인 그물이 아니라 한 장씩 셈으로 놓는다: 날개뼈(위팔·아래팔·손)의 자리에서 깃마다 뿌리·방향·면을 구하고, 끝의 빠르기로 휨을 준다(공기를 받아 늦게 따라온다).
//  꽁지깃은 실제 자리에서 끈처럼 흔들린다. 깃 모양·깃가지·먹선·불길은 셰이더가 그리므로 그림 파일이 필요 없다(몸통만 bird.webp).
//  낱말: 앞 = +Z, 위 = +Y, 왼쪽 = +X (rotation.y = dir 이면 앞 = (sin dir, 0, cos dir)). 단위 m. 날개 편 너비 8 m.
import { unz } from '../../../shared/bin.js';
import * as THREE from 'three';
import { G, GLSL, light } from '../../core/toon.js';

const { PI, sin, cos, abs, min, max, sqrt, exp, hypot, floor } = Math, D = PI / 180, TAU = PI * 2;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, mix = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const h1 = (n) => { const s = sin(n * 127.1 + 3.7) * 43758.5453; return s - floor(s); };
const lin = (h) => { const c = new THREE.Color(h); return new THREE.Vector3(c.r, c.g, c.b); };

// ───────────────────────── 1. 깃 자리표 (왼쪽 날개 한 짝. 오른쪽은 거울)
// s: 날개를 따라 0 어깨 · 1 팔꿈치 · 2 손목 · 3 손끝.  ae/af: 폈을 때·접었을 때 뼈에서 뒤쪽으로 꺾인 각(도).  up: 뼈 위로 띄운 높이, fw: 앞으로 옮긴 거리
// ty: 0 첫째날개깃 1 둘째날개깃 2 덮깃 3 몸 비늘깃 4 볏 5 꽁지깃 6 곁깃(실깃)
function wingTable() {
  const T = [], add = (o) => T.push(o);
  for (let i = 0; i < 10; i++) { const k = i / 9; add({ g: 'P', i, ty: 0, s: 2.04 + .94 * k, ae: mix(64, 7, k ** .92), af: mix(8, 1, k), L: 1.62 + .86 * sin(PI * min(1, .20 + k * .62)) - .22 * k ** 4, W: mix(.215, .175, k), up: -.012 * i, fw: 0, bend: .10 + .16 * k, curl: .34 + .3 * k, sw: mix(-.20, -.06, k), tone: 0, heat: .75 + .25 * k, flex: 1.15, big: 1 }); }
  for (let i = 0; i < 12; i++) { const k = i / 11; add({ g: 'S', i, ty: 1, s: 1.95 - .93 * k, ae: mix(86, 101, k), af: mix(150, 158, k), L: mix(1.58, 1.16, k), W: mix(.20, .19, k), up: .006 * i, fw: 0, bend: .12, curl: .16, sw: -.12, tone: .02, heat: .55, flex: .8, big: 1 }); }
  for (let i = 0; i < 4; i++) { const k = i / 3; add({ g: 'T', i, ty: 1, s: .94 - .62 * k, ae: mix(78, 74, k), af: mix(22, 16, k), L: mix(1.12, .80, k), W: .19, up: .07 + .012 * i, fw: 0, bend: .1, curl: .12, sw: -.1, tone: -.04, heat: .35, flex: .6, big: 1 }); }
  for (let i = 0; i < 9; i++) { const k = i / 8; add({ g: 'GP', i, ty: 2, s: 2.05 + .84 * k, ae: mix(63, 9, k), af: mix(9, 2, k), L: mix(.80, .72, k), W: mix(.150, .115, k), up: .050 - .004 * i, fw: .01, bend: .05, curl: .10, sw: -.10, tone: -.10, heat: .18, flex: .35 }); }
  for (let i = 0; i < 13; i++) { const k = i / 12; add({ g: 'GS', i, ty: 2, s: 1.98 - 1.36 * k, ae: k < .72 ? mix(86, 100, k / .72) : 84, af: k < .72 ? mix(150, 157, k / .72) : 22, L: mix(.74, .60, k), W: .150, up: .070 + .003 * i, fw: .01, bend: .04, curl: .08, sw: -.06, tone: -.12, heat: .14, flex: .3 }); }
  const row = (n, s0, s1, L0, L1, W, up, fw, tone, g, lead) => { for (let i = 0; i < n; i++) { const k = i / (n - 1), s = mix(s0, s1, k); add({ g, i, ty: 2, s, ae: s > 2 ? mix(66, 16, s - 2) : s > 1 ? mix(98, 84, s - 1) : 82, af: s > 2 ? mix(10, 4, s - 2) : s > 1 ? mix(156, 150, s - 1) : 20, L: mix(L0, L1, k), W, up, fw, bend: .02, curl: .06, sw: -.04, tone, heat: .05, flex: .12, lead }); } };
  row(17, 2.80, .26, .40, .50, .125, .100, .03, -.02, 'M', .35);
  row(18, 2.86, .20, .30, .40, .110, .118, .06, .10, 'L1', .7);
  row(17, 2.70, .16, .24, .32, .096, .118, .09, -.10, 'L2', 1);
  for (let i = 0; i < 3; i++) add({ g: 'A', i, ty: 0, s: 2.06 + .05 * i, ae: 26 - 7 * i, af: 8, L: .62 - .1 * i, W: .078, up: .10 + .02 * i, fw: .07, bend: .06, curl: .16, sw: -.10, tone: .06, heat: .2, flex: .3, al: 1 });
  row(13, 2.72, .30, .46, .56, .150, -.055, .02, -.16, 'U', .3);
  return T;
}
export const WING = wingTable();
const LH = .66, LF = .94, LM = .66, SHO = [.27, .20, .30];                                       // 위팔·아래팔·손의 길이, 어깨 자리(가슴 기준)

// ───────────────────────── 2. 자세: 숫자 묶음 하나가 새의 한 순간이다
// 각은 도. phi 날개 들기 psi 뒤로 젖히기 tau 앞전 숙이기 fe/fw 팔꿈치·손목 접기 pe/pw 팔꿈치·손목 위로 꺾기 tw 손 비틀기 sp 깃 펼치기 al 작은날개깃
// pit 몸 앞들기 rol 기울기 yaw 돌기 y,z 몸 옮김 · nb nc nt 목 밑/가운데/위 굽힘(+ 위로) ny 목 옆돌기 hp hy 머리 · jaw 부리 · tf 꽁지 펼침 tp 꽁지 들기 · lg 다리 뻗기(0 접음) lk 다리 앞으로 tc 발가락 오므리기 · fl 불길
const REST = { phi: 8, psi: 0, tau: 0, fe: 0, fw: 0, pe: 0, pw: 0, tw: 0, sp: 1, al: 0, dL: 0, pit: 0, rol: 0, yaw: 0, y: 0, z: 0, nb: 12, nc: 0, nt: -10, ny: 0, hp: -14, hy: 0, ht: 0, jaw: 0, tf: .5, tp: 4, ts: 1, lg: 0, lk: 0, tc: .6, fl: 1 };
const KEYS = Object.keys(REST), NK = KEYS.length;
const P = (o) => ({ ...REST, ...o });
// 열쇠 자세를 시각에 따라 잇는다(부드러운 셋째 차수. 같은 값이 이어지면 정말로 멈춘다)
function track(list) {
  const t = list.map((q) => q[0]), a = []; let prev = REST; for (const q of list) { prev = { ...prev, ...q[1] }; a.push(prev); }
  const M = a.map((p, i) => KEYS.map((k) => { if (i === 0 || i === a.length - 1) return 0; const d0 = (a[i][k] - a[i - 1][k]) / (t[i] - t[i - 1]), d1 = (a[i + 1][k] - a[i][k]) / (t[i + 1] - t[i]); return d0 * d1 <= 0 ? 0 : 2 * d0 * d1 / (d0 + d1); }));
  return (time, out) => { let i = 0; while (i < t.length - 2 && time > t[i + 1]) i++; const h = t[i + 1] - t[i], x = clamp((time - t[i]) / h), x2 = x * x, x3 = x2 * x, A = a[i], B = a[i + 1]; for (let j = 0; j < NK; j++) { const k = KEYS[j]; out[k] = (2 * x3 - 3 * x2 + 1) * A[k] + (x3 - 2 * x2 + x) * h * M[i][j] + (3 * x2 - 2 * x3) * B[k] + (x3 - x2) * h * M[i + 1][j]; } return out; };
}
// 날갯짓 한 번: 내려치기 .54, 올리기 .46. 어깨 → 팔꿈치 → 손목으로 물결이 지나간다
function flap(ph, o, amp = 1, mean = 10) {
  ph -= floor(ph); const th = ph < .54 ? PI * ph / .54 : PI + PI * (ph - .54) / .46, c = cos(th), up = max(0, -sin(th)), dn = max(0, sin(th));
  o.phi = mean + 40 * amp * c; o.pe = amp * (13 * sin(th - .35)); o.pw = amp * (20 * sin(th - .75) + 4); o.psi = amp * (7 * c * -1 + 9 * up); o.tau = amp * (13 * dn - 13 * up); o.tw = amp * (15 * sin(th - .5));
  o.fe = .06 + .42 * amp * up ** 1.2; o.fw = .05 + .50 * amp * max(0, -sin(th - .28)) ** 1.2; o.sp = 1.02 - .26 * amp * up; o.y = -.15 * amp * cos(th - .42); o.pit = 3.5 * amp * sin(th + .5); o.nb = 23 + 6 * amp * cos(th - .42); o.nc = 9 + 3 * amp * sin(th); o.nt = -27; o.hp = -20 - 4 * amp * cos(th - .3); o.tp = 5 + 5 * amp * cos(th - 1.4); o.fl = 1 + .25 * dn; return o;
}
const spreadKeys = track([
  [0, { phi: -6, psi: 8, fe: .30, fw: .34, sp: .7, pit: 34, y: -.25, nb: -6, nc: -22, nt: -18, hp: -30, tf: .25, tp: -20, lg: .3, lk: .2, tc: .8, fl: .7 }],
  [.26, { phi: -38, psi: -34, tau: 22, fe: .42, fw: .50, pe: -14, pw: -20, sp: .55, pit: 40, y: -.42, nb: -14, nc: -34, nt: -24, hp: -36, tf: .12, tp: -28, lg: .35, tc: 1, fl: .8 }],
  [.56, { phi: 34, psi: -10, tau: -16, fe: 0, fw: -.06, pe: 9, pw: 20, tw: -10, sp: 1.30, al: 1, pit: 58, y: .16, nb: 18, nc: 30, nt: -14, hp: -44, ht: 30, jaw: 1, tf: 1.5, tp: 26, lg: .85, lk: .35, tc: .1, fl: 1.8 }],
  [.72, { phi: 28, psi: -8, pe: 7, pw: 13, sp: 1.25, pit: 55, y: .10, nb: 14, nc: 18, nt: -32, hp: -60, ht: 46, jaw: .85, tf: 1.6, tp: 24, lg: .8, fl: 1.5 }],
  [1.55, { phi: 30, psi: -8, pe: 8, pw: 15, sp: 1.26, pit: 56, y: .12, nb: 15, nc: 19, nt: -33, hp: -62, ht: 52, jaw: .7, tf: 1.65, tp: 26, lg: .8, fl: 1.35 }],
  [2.0, { phi: 34, psi: 0, tau: 2, pe: 6, pw: 10, tw: 0, sp: 1.0, al: .4, pit: 40, y: 0, nb: 12, nc: 8, nt: -8, hp: -28, ht: 8, jaw: .1, tf: .7, tp: 8, lg: .5, tc: .4, fl: 1.1 }],
  [2.4, { ht: 0, phi: 40, pe: 4, pw: 6, pit: 26, y: -.05, tf: .55, tp: 4, lg: .3, al: 0, fl: 1 }]]);
const diveKeys = track([
  [0, { phi: 38, psi: 0, tau: 0, fe: .1, fw: .1, sp: .9, pit: 0, nb: 8, nc: 0, nt: -8, hp: -10, tf: .3, tp: 0, lg: .1, fl: 1 }],
  [.16, { phi: 30, psi: 16, tau: 8, fe: .55, fw: .62, pe: 2, pw: -8, sp: .45, pit: -6, nb: -2, nc: -4, nt: 0, hp: 2, tf: .1, tp: -2, lg: 0, tc: .9, fl: 1.3 }],
  [.34, { phi: 24, psi: 12, tau: 8, fe: .46, fw: .84, pe: 0, pw: -8, sp: .34, pit: -8, nb: -8, nc: -3, nt: 3, hp: 5, jaw: .35, tf: .02, tp: -3, fl: 1.7 }],
  [.9, { phi: 21, psi: 13, fe: .50, fw: .88, pw: -9, sp: .30, fl: 1.8 }]]);
const riseKeys = track([
  [0, { phi: 62, psi: 26, tau: 0, fe: .62, fw: .70, pe: 6, pw: 6, sp: .4, pit: 66, y: -.3, nb: 4, nc: -16, nt: -12, hp: -22, tf: .05, tp: -34, lg: .1, tc: 1, fl: 1.7 }],
  [.20, { phi: 70, psi: 6, fe: .20, fw: .30, pe: 6, pw: 8, tw: -10, sp: .9, pit: 70, y: -.1, nb: 10, nc: -8, nt: -6, hp: -24, tf: .1, jaw: .2 }],
  [.50, { phi: -34, psi: -12, tau: 18, fe: .03, fw: .02, pe: 12, pw: 20, tw: 14, sp: 1.12, pit: 62, y: .45, nb: 14, nc: 6, nt: -2, hp: -26, ht: 26, jaw: .9, tf: .2, tp: -20, fl: 1.5 }],
  [.78, { phi: 48, psi: 8, tau: -10, fe: .34, fw: .42, pe: -6, pw: -14, tw: -12, sp: .8, pit: 56, y: .25, nb: 12, nc: 4, hp: -24, ht: 34, jaw: .4, tf: .35, fl: 1.25 }],
  [1.10, { phi: -28, psi: -8, tau: 14, fe: .04, fw: .03, pe: 10, pw: 16, tw: 10, sp: 1.08, pit: 48, y: .45, jaw: .2, tf: .6, tp: -8, fl: 1.1 }],
  [1.5, { phi: 34, psi: 0, tau: 0, fe: .08, fw: .06, pe: 6, pw: 12, tw: 0, sp: 1.04, pit: 32, y: .1, nb: 14, nc: 6, nt: -8, hp: -20, ht: 0, jaw: 0, tf: .8, tp: 6, fl: 1.0 }]]);
// 날개만(불날개): 등에서 접힌 채 돋아 → 뒤로 활짝 → 앞으로 크게 쓸어 낸다 → 불티로 풀린다. 때리는 때 .28~.67초에 날개 끝이 앞을 지난다
const wingsKeys = track([
  [0, { phi: 58, psi: 0, tau: 0, fe: .80, fw: .74, pe: 6, pw: 4, sp: .35, pit: 50, hy: -50, ts: .8, fl: 1.6 }],
  [.16, { phi: 40, psi: -10, tau: -10, fe: .02, fw: 0, pe: 10, pw: 18, tw: -10, sp: 1.32, al: 1, pit: 66, hy: -24, ts: 1.10, fl: 1.7 }],
  [.27, { phi: 36, psi: -6, tau: 0, fe: 0, fw: 0, pe: 8, pw: 12, tw: -4, sp: 1.32, pit: 62, hy: -14, ts: 1.24, fl: 1.8 }],
  [.46, { phi: 24, psi: 0, tau: 12, fe: 0, fw: 0, pe: 2, pw: 0, tw: 14, sp: 1.24, pit: 48, hy: 34, ts: 1.42, fl: 1.9 }],
  [.68, { phi: 12, psi: 0, tau: 12, fe: .05, fw: .05, pe: -4, pw: -6, tw: 12, sp: 1.1, pit: 40, hy: 70, ts: 1.5, fl: 1.9 }],
  [.92, { phi: 14, fe: .16, fw: .16, pe: -4, pw: -6, sp: 1.0, al: 0, hy: 84, ts: 1.45, fl: 1.7 }],
  [1.3, { phi: 24, fe: .30, fw: .26, pe: 0, pw: 0, sp: .9, hy: 80, ts: 1.3, fl: 1.4 }]]);
export const CLIPS = {
  flap: { dur: 1.04, loop: true, fn: (t, o) => flap(t / 1.04, Object.assign(o, REST, { tf: .72, lg: 0 })) },
  fly: { dur: .78, loop: true, fn: (t, o) => { flap(t / .78, Object.assign(o, REST, { tf: .55, lg: 0 }), 1.05, 8); o.nb -= 4; return o; } },
  hover: { dur: .92, loop: true, fn: (t, o) => { flap(t / .92, Object.assign(o, REST), .92, 14); o.pit += 44; o.psi -= 14; o.nb += 2; o.nc += 8; o.nt -= 12; o.hp -= 22; o.tf = .8; o.tp = -14; o.lg = .6; o.lk = .3; o.tc = .3; return o; } },
  glide: { dur: 4, loop: true, fn: (t, o) => { const a = t / 4 * TAU; Object.assign(o, REST); o.phi = 11 + 2.2 * sin(a); o.pe = 3 + 1.5 * sin(a - .6); o.pw = 9 + 2.5 * sin(a - 1.1); o.psi = 2; o.tau = 1.5 * sin(a * 2); o.sp = 1.06; o.fe = .03; o.fw = .03; o.y = .05 * sin(a + .4); o.rol = 2.5 * sin(a); o.tf = .95; o.tp = 4 + 2 * sin(a - .8); o.nb = 22; o.nc = 10; o.nt = -27; o.hp = -19; o.hy = 7 * sin(a * 1 + 1); o.fl = .9; return o; } },
  spread: { dur: 2.4, loop: false, air: 3.5, fn: spreadKeys }, dive: { dur: .9, loop: false, fn: diveKeys }, rise: { dur: 1.5, loop: false, fn: riseKeys }, wings: { dur: 1.3, loop: false, fn: wingsKeys, only: 'wings' },
};

// ───────────────────────── 3. 셰이더
const COL = { uDeep: { value: lin('#4a0716') }, uCrim: { value: lin('#981522') }, uVerm: { value: lin('#ff4a1c') }, uAmb: { value: lin('#ff8f2a') }, uGold: { value: lin('#ffc850') }, uPale: { value: lin('#fff0b0') }, uInk: { value: lin('#2a0510') }, uJade: { value: lin('#22b59a') } };
const PARS = /* glsl */`
uniform vec3 uDeep,uCrim,uVerm,uAmb,uGold,uPale,uInk,uJade,uSunW; uniform vec4 uK;   // uK: 빛남, 불길, 비침, 흩어짐
float h11(float n){ return fract(sin(n*127.1+3.7)*43758.5453); }
float h21(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
vec3 pal(float t){ t=clamp(t,0.,1.)*5.; return t<1.?mix(uDeep,uCrim,t):t<2.?mix(uCrim,uVerm,t-1.):t<3.?mix(uVerm,uAmb,t-2.):t<4.?mix(uAmb,uGold,t-3.):mix(uGold,uPale,t-4.); }
`;
// 깃 한 장의 휨과 자리
const BLADE_V = /* glsl */`
void bend(float B,float v,out float cy,out float sz){ float b2=B*B,v3=v*v*v; cy=v-b2*v3*v*v*.1+b2*b2*v3*v3*v3*.00463; sz=B*v3*.3333-b2*B*v3*v3*v*.0238; }
void blade(float u,float v,vec3 O,vec3 Y,vec3 Z,float L,float W,vec4 c,out vec3 p,out vec3 n){   // c: 위로 휨, 앞뒤 휨, 골, 비틀림
  vec3 X=cross(Y,Z)*sign(W); W=abs(W); float cy,sz; bend(c.x,v,cy,sz); float th=c.x*v*v,ct=cos(th),st=sin(th); vec3 T=Y*ct+Z*st,N=Z*ct-Y*st; p=O+L*(Y*cy+Z*sz)+X*(L*c.y*v*v*.5);
  vec3 S=normalize(X-T*(c.y*v)); T=normalize(T+X*(c.y*v)); float tw=c.w*v,cw=cos(tw),sw=sin(tw); vec3 S2=S*cw+N*sw; N=N*cw-S*sw; p+=S2*(u*W)-N*(c.z*u*u*W); n=normalize(N+S2*(2.*c.z*u)); }
`;
const VS = /* glsl */`
#ifdef STRIP
attribute vec4 aA; attribute vec4 aM;
#else
attribute vec4 a0,a1,a2,a3,a4;
#endif
varying vec3 vN,vP,vW; varying vec2 vUv; flat varying vec4 vA; flat varying vec4 vM; invariant gl_Position;
uniform vec2 uGrow;
${BLADE_V}
void main(){
  vec3 p,n;
  #ifdef STRIP
    p=position; n=normal; vUv=uv; vA=aA; vM=aM;
  #else
    if(a4.y<=.002){ gl_Position=vec4(0.,0.,2.,1.); return; }
    float u=position.x*uGrow.x,v=position.y*uGrow.y; blade(u,v,a0.xyz,a1.xyz,a2.xyz,a1.w*a4.y,a2.w*a4.y,vec4(a3.x,a3.y,a4.z,a4.w),p,n); vUv=vec2(u,v); vA=vec4(a0.w,a3.z,a3.w,a4.x); vM=vec4(a1.w*a4.y,abs(a2.w)*a4.y,a4.z>.5?1.:0.,0.);
  #endif
  vec4 w=modelMatrix*vec4(p,1.); vW=w.xyz; vec4 mv=viewMatrix*w; vP=mv.xyz; vN=normalize((viewMatrix*vec4(mat3(modelMatrix)*n,0.)).xyz); gl_Position=projectionMatrix*mv;
}`;
const SHAPE = /* glsl */`
// 반폭(넓은 쪽 1). ty 종류, v 뿌리 0 → 끝 1
float prof(float v,float ty){ float w;
  if(ty<.5){ w=mix(.15,1.,smoothstep(0.,.24,v))*(1.-.36*smoothstep(.48,.76,v)); return w*pow(max(0.,1.-pow(max(v,0.),5.)),.66); }          // 첫째날개깃: 끝이 좁아져 손가락처럼 갈라진다
  if(ty<1.5){ w=mix(.22,1.,smoothstep(0.,.30,v)); float e=clamp((v-.66)/.34,0.,1.); return w*pow(max(0.,1.-pow(e,2.4)),.60); }
  if(ty<2.5){ w=mix(.34,1.,smoothstep(0.,.40,v)); float e=clamp((v-.50)/.50,0.,1.); return w*pow(max(0.,1.-e*e),.58); }
  if(ty<3.5){ w=mix(.5,1.,smoothstep(0.,.45,v)); float e=clamp((v-.45)/.55,0.,1.); return w*pow(max(0.,1.-e*e),.62); }
  if(ty<4.5){ w=mix(.34,1.,smoothstep(0.,.52,v)); float e=clamp((v-.50)/.50,0.,1.); return w*pow(max(0.,1.-pow(e,1.25)),.95); }                          // 볏: 불꽃처럼 넓었다가 뾰족하게 끝난다
  if(ty<5.2){ float f=mix(.10,.52,smoothstep(0.,.22,v))*(1.-.42*smoothstep(.55,.735,v)); float e=clamp((v-.888)/.100,-1.,1.); float d=.86*(e>0.?pow(max(0.,1.-pow(e,1.35)),.90):sqrt(max(0.,1.-e*e))); return max(f*step(v,.82),d*step(.76,v)); }  // 꽁지깃: 실깃 대 + 끝의 눈
  if(ty<5.5){ float f=mix(.10,.44,smoothstep(0.,.22,v))*(1.-.30*smoothstep(.42,.64,v))+.36*smoothstep(.60,.82,v); float e=clamp((v-.76)/.24,0.,1.); return f*pow(max(0.,1.-pow(e,1.35)),.95); }                                                     // 눈 없는 꽁지깃: 끝이 창처럼 퍼졌다 모인다
  w=sin(3.1416*pow(clamp(v,0.,1.),.62)); return w; }                                                                                         // 곁깃: 휘어진 불꽃 모양
`;
// 불길 한 점의 색(미리 곱한 값)
const BURN = /* glsl */`
uniform vec2 uGrow;
vec4 burn(){
  float ty=vA.x,seed=vA.y,heat=vA.z,u=vUv.x,v=vUv.y,L=vM.x,W=vM.y; if(heat*uK.y<.02) return vec4(0.); float side=u>0.?1.:0.,asy=ty<.5?mix(1.,.52,side):ty<1.5?mix(1.,.78,side):1.;
  float x=abs(u)*W,y=v*L,w=prof(min(v,.985),ty)*asy*W; float ox=max(x-w,0.),oy=max(y-L*.985,0.),o=length(vec2(ox,oy)); float inn=min(w-x,L-y);
  float along=mix(smoothstep(.72,1.,v),smoothstep(.25,.95,v),vM.z),reach=(.03+.40*along*heat)*uK.y*min(1.,L*.6); if(o>reach*1.53) return vec4(0.);
  vec2 f=vec2(x*sign(u)*2.35+seed*5.,y*.90-uTime*2.05); float n=texture2D(uBrushT,f*.42).a*.62+texture2D(uBrushT,f*vec2(1.25,.95)+vec2(seed,uTime*.6)).a*.38; n=smoothstep(.22,.80,n);
  float k=1.-o/max(reach*(.18+1.35*n),.001); k*=smoothstep(.0,.12,along); if(o<=0.) k=.62*smoothstep(.05*uK.y,0.,inn)*along*(.3+.7*n); else k=min(k,(min((uGrow.x-abs(u))*W,(uGrow.y-v)*L)-.13*(1.-n))/.13); if(k<=.02) return vec4(0.);
  float c0=smoothstep(.02,.10,k),c1=smoothstep(.24,.34,k),c2=smoothstep(.52,.62,k),c3=smoothstep(.80,.92,k); vec3 c=mix(mix(uCrim,uVerm,.55)*1.12,uVerm*1.05,c1); c=mix(c,uAmb*1.15,c2); c=mix(c,uGold*1.22,c3);
  float a=mix(.58,1.,c1)*c0*(o>0.?1.:.50); if(uK.w>0.) a*=1.-smoothstep(.5,1.,uK.w); return vec4(c*a*uK.x,a*mix(.92,.70,c3)); }
`;
const FS = /* glsl */`
uniform sampler2D uBrushT; uniform float uTime; ${GLSL.pars.replace(/uniform sampler2D uBrushT;/, '').replace('uniform float uTime,uSat;', 'uniform float uSat;')}
varying vec3 vN,vP,vW; varying vec2 vUv; flat varying vec4 vA; flat varying vec4 vM;
${PARS}${SHAPE}
#ifdef STRIP
${BURN}
#endif
void main(){
  float ty=vA.x,seed=vA.y,heat=vA.z,tone=vA.w,u=vUv.x,v=vUv.y,au=abs(u),L=vM.x,W=vM.y; float side=u>0.?1.:0.;
  float asy=ty<.5?mix(1.,.52,side):ty<1.5?mix(1.,.78,side):1.; float w=prof(v,ty)*asy; float x=au*W;
  float ks=ty<.5?.95:ty<4.5?.80:1.7, s=v-ks*x/L;                                              // 깃가지는 대에서 비스듬히 끝 쪽으로 나간다: s = 뿌리 자리
  float d=(w-au)*W;
  // 갈라진 틈: 깃마다 자리가 다르다
  if(ty<1.5&&W/max(length(vec2(dFdx(d),dFdy(d))),1e-6)>9.){ float n=ty<.5?3.:1.; for(float i=0.;i<n;i++){ float sn=.34+.52*h11(seed*7.+i*3.1),sd=step(.5,h11(seed*13.+i*5.7)); if(abs(sd-side)<.5){ float g=(au/max(w,.01)-.42-.3*h11(seed+i*9.))*(.040+.05*h11(seed*3.+i))*L*.22; d=min(d,abs(s-sn)*L*.72-g); } } }
  float cell=0.,px0=0.;
  if(ty>4.5&&ty<5.5){ float N=52.,q=s*N+seed*7.,f=abs(fract(q)-.5),k=au/max(w,.01),fw=fwidth(q); float eye=ty<5.2?smoothstep(.765,.79,v):0.; float open=(.5-.40*smoothstep(.30,1.05,k)*(1.-eye)); cell=(open-f)*L/N*.62; float len=.72+.28*h11(floor(q)+side*31.); d=mix(min((w*len-au)*W,mix(cell,1.,smoothstep(.55,1.1,fw))),d,eye); }
  float px=max(length(vec2(dFdx(d),dFdy(d))),1e-6),a=clamp(d/px+.5,0.,1.);
  float n0=texture2D(uBrushT,vec2(s*L*.5+seed,x*1.3+seed*.7)).a;
  float cut=uK.w>0.?smoothstep(uK.w*1.3-.24,uK.w*1.3-.14,n0*.75+.25*v):1.; a*=cut;
  #ifdef ZPASS
    if(a<.5) discard; gl_FragColor=vec4(0.); return;
  #elif defined(STRIP)
    vec4 B=burn(); if(max(a,B.a)<.02) discard;
  #elif defined(SOLID)
    if(a<.5) discard;
  #else
    if(a<.02) discard;
  #endif
  // ── 색: 뿌리 짙은 진홍 → 주홍 → 금빛 끝. 깃가지마다 경계가 들쭉날쭉하다
  float bk=floor(s*(ty<4.5?34.:52.)+seed*11.),jag=(h11(bk+side*17.)-.5); float t0,t1; float pw=1.7; if(ty<.5){ t0=.13; t1=.80; pw=2.3; } else if(ty<1.5){ t0=.15; t1=.72; pw=2.1; } else if(ty<2.5){ t0=.15; t1=.52; pw=1.6; } else if(ty<3.5){ t0=.11; t1=.42; } else if(ty<4.5){ t0=.20; t1=.74; pw=1.5; } else { t0=.14; t1=.56; }
  float q=s+jag*.085,g=mix(t0,t1,pow(clamp(q,0.,1.),pw))+tone; g=mix(g,floor(g*9.+.5)/9.,.55); vec3 c=pal(g);
  float e=d/(W*asy); float rim=smoothstep(.26,.08,e+jag*.10)*smoothstep(.34,.70,v); c=mix(c,pal(max(g+.22,.58)),rim*(ty<1.5?.70:ty<3.5?.80:.45));                                       // 밝은 끝동
  float und=smoothstep(.0,.5,(1.-v)); c*=mix(1.,.72,und*und*.8);                                                                               // 뿌리 그늘(윗깃이 덮는 곳)
  float px2=fwidth(s)*34.; float hat=smoothstep(.36,.5,abs(fract(s*(ty<1.5?26.:14.)+seed)-.5)); c*=1.-.20*hat*(1.-smoothstep(.25,.9,px2))*(ty<4.5?1.:.4);                      // 깃가지 붓결
  if(ty>4.5&&ty<5.2){ vec2 E=vec2(u*1.16,(v-.888)/.100); E.x*=1.+.55*max(E.y,0.); float r=length(E),fr=fwidth(r)*.8,an=atan(E.x,-E.y); vec3 k=mix(pal(.52),pal(.80),smoothstep(-.9,1.,E.y)); k=mix(k,uDeep*1.1,smoothstep(.84+fr,.84-fr,r+.05*sin(an*9.))); vec2 E1=E+vec2(0.,.06); float r1=length(E1); k=mix(k,mix(uVerm*1.1,uGold*1.25,smoothstep(.62,.30,r1)),smoothstep(.64+fr,.64-fr,r1)); vec2 E2=E+vec2(0.,.14); float r2=length(E2); k=mix(k,uDeep*.7,smoothstep(.36+fr,.36-fr,r2)); k=mix(k,mix(uJade*.55,uJade*1.5+.1,smoothstep(.25,-.2,E2.y)),smoothstep(.28+fr,.28-fr,r2)); k=mix(k,uPale*2.2,smoothstep(.09+fr,.09-fr,length(E2+vec2(.06,.09)))); c=mix(c,k,step(.765,v)); }   // 불꽃 속의 구슬
  // 깃대
  float sh=(.016+.010*(1.-v))*(ty<3.5?1.:1.4)*(ty>4.5&&ty<5.5?.8:1.)*(W/.2)*.5+.25*px; float shaft=smoothstep(sh+px*.7,sh-px*.7,x)*step(v,ty>4.5&&ty<5.2?.79:.93); float hs=smoothstep(3.,14.,W/px); c=mix(c,pal(.90),shaft*(ty<1.5||ty>3.5?.9:.55)*mix(.45,1.,hs)); float sl=smoothstep(sh+px*1.9,sh+px*.8,x)*(1.-shaft); c*=1.-.45*sl*step(v,.9)*hs;
  // ── 빛: 툰 세 단. 스스로도 타오른다
  vec3 N=normalize(vN); vec3 V=normalize(-vP); if(dot(N,V)<0.) N=-N; float br=(texture2D(uBrushT,vW.xz*.6+vW.y*.3).g-.5)*.10; vec3 S=normalize((viewMatrix*vec4(uSunW,0.)).xyz);
  float h=dot(N,S)*.5+.5+br+(side*.10-.05); float m=smoothstep(.36,.43,h),hi=smoothstep(.62,.68,h); vec3 tn=mix(mix(vec3(.66,.46,.56),vec3(1.,.94,.92),m),vec3(1.28,1.24,1.10),hi); vec3 amb=mix(uShade,uSun,.62); c*=tn*mix(vec3(1.),amb,.42);
  float fres=pow(1.-clamp(dot(N,V),0.,1.),2.5); c+=pal(.62)*fres*.35;
  float tip=smoothstep(.70,1.05,q)*heat; float em=.10+.42*tip+.35*rim*heat; c+=c*em*uK.x;
  // ── 먹선: 화면에서 늘 같은 굵기
  float hw=W*asy/px,big=smoothstep(3.,16.,hw); float lw=min(clamp(15./max(-vP.z,.1),.5,1.5),hw*.13+.25)*(ty<1.5?1.1:.95); float ln=1.-smoothstep(lw-.5,lw+.6,d/px); c=mix(c,mix(uCrim*.42,uInk,big),ln*mix(.55,.92,big)*(1.-tip*.75)*(ty>4.5&&ty<5.5?.75:1.));
  if(uK.w>0.){ float b=smoothstep(uK.w*1.3+.02,uK.w*1.3-.14,n0*.75+.25*v); c=mix(c,uPale*2.6,b); }
  #ifndef SOLID
    if(ty<1.5) a*=1.-.22*smoothstep(.55,1.,v)*(1.-shaft)*(1.-ln);                       // 깃 끝은 속이 비친다(먹선과 깃대는 또렷이 남는다)
  #endif
  a*=uK.z; gl_FragColor=vec4(c*a,a);
  #ifdef STRIP
    gl_FragColor=vec4(B.rgb*uK.z+gl_FragColor.rgb*(1.-B.a),B.a*uK.z+gl_FragColor.a*(1.-B.a));
  #endif
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
// 불길: 같은 깃을 조금 크게 그려, 윤곽 바깥에서 혀처럼 타오르게 한다
const FL = /* glsl */`
uniform sampler2D uBrushT; uniform float uTime; varying vec3 vN,vP,vW; varying vec2 vUv; flat varying vec4 vA; flat varying vec4 vM;
${PARS}${SHAPE}${BURN}
void main(){ vec4 B=burn(); if(B.a<=.004) discard; gl_FragColor=B;
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

// ───────────────────────── 4. 셈 도구 (버리는 물건을 만들지 않게 배열에 바로 쓴다)
// 틀(frame) 12칸: X축 3, Y축 3, Z축 3, 자리 3
const F12 = () => { const f = new Float64Array(12); f[0] = f[4] = f[8] = 1; return f; };
function euler(o, pit, yaw, rol) { // 앞들기(+ 위), 돌기(+ 왼쪽), 기울기(+ 왼쪽 날개 위)
  const cp = cos(pit * D), sp = sin(pit * D), cy = cos(yaw * D), sy = sin(yaw * D), cr = cos(rol * D), sr = sin(rol * D);
  const Yx = sy * -sp, Yy = cp, Yz = cy * -sp, Zx = sy * cp, Zy = sp, Zz = cy * cp, Xx = cy, Xy = 0, Xz = -sy;
  o[0] = Xx * cr + Yx * sr; o[1] = Xy * cr + Yy * sr; o[2] = Xz * cr + Yz * sr; o[3] = Yx * cr - Xx * sr; o[4] = Yy * cr - Xy * sr; o[5] = Yz * cr - Xz * sr; o[6] = Zx; o[7] = Zy; o[8] = Zz; return o;
}
function mul(o, A, L, x, y, z) { // o = A * (L 회전, 자리 x,y,z)
  for (let c = 0; c < 9; c += 3) { const a = L[c], b = L[c + 1], d = L[c + 2]; o[c] = A[0] * a + A[3] * b + A[6] * d; o[c + 1] = A[1] * a + A[4] * b + A[7] * d; o[c + 2] = A[2] * a + A[5] * b + A[8] * d; }
  o[9] = A[9] + A[0] * x + A[3] * y + A[6] * z; o[10] = A[10] + A[1] * x + A[4] * y + A[7] * z; o[11] = A[11] + A[2] * x + A[5] * y + A[8] * z; return o;
}
const rotA = (v, i, w, j, a) => { const c = cos(a), s = sin(a); for (let k = 0; k < 3; k++) { const p = v[i + k], q = w[j + k]; v[i + k] = p * c + q * s; w[j + k] = q * c - p * s; } }; // v 를 w 쪽으로 a 만큼

// 몸 뼈대(쉬는 자리). 앞 +Z
export const BONES = [['root', -1, [0, 0, -.35]], ['chest', 0, [0, .05, .25]], ['n1', 1, [0, .22, .72]], ['n2', 2, [0, .421, .943]], ['n3', 3, [0, .622, 1.166]], ['n4', 4, [0, .822, 1.389]], ['n5', 5, [0, 1.023, 1.612]], ['head', 6, [0, 1.224, 1.835]], ['jaw', 7, [0, 1.1776, 1.9672]], ['tail', 0, [0, .10, -.85]], ['thL', 0, [.20, -.20, .02]], ['taL', 10, [.23, -.70, -.24]], ['ftL', 11, [.24, -1.18, -.06]], ['thR', 0, [-.20, -.20, .02]], ['taR', 13, [-.23, -.70, -.24]], ['ftR', 14, [-.24, -1.18, -.06]]];
const BI = Object.fromEntries(BONES.map((b, i) => [b[0], i]));

// ───────────────────────── 5. 깃 묶음(인스턴스)
const ST = 20;
function bladeGeo(nu, nv) { const p = [], ix = [], g = new THREE.InstancedBufferGeometry(); for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) p.push(i / nu * 2 - 1, j / nv, 0); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, c = a + nu + 1; ix.push(a, a + 1, c + 1, a, c + 1, c); } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); return g; }
class Blades {
  constructor(max, nu, nv) { this.max = max; this.arr = new Float32Array(max * ST); this.geo = bladeGeo(nu, nv); this.buf = new THREE.InstancedInterleavedBuffer(this.arr, ST, 1); this.buf.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < 5; i++) this.geo.setAttribute('a' + i, new THREE.InterleavedBufferAttribute(this.buf, 4, i * 4)); this.n = 0; this.geo.instanceCount = 0; }
  flush() { this.geo.instanceCount = this.n; this.buf.clearUpdateRanges(); if (this.n) { this.buf.addUpdateRange(0, this.n * ST); this.buf.needsUpdate = true; } }
}
const U0 = () => ({ ...COL, uTime: G.uTime, uBrushT: G.uBrushT, uSun: G.uSun, uShade: G.uShade, uMid: G.uMid, uRimC: G.uRimC, uSunV: G.uSunV, uFlashC: G.uFlashC, uInkC: G.uInkC, uFoeRim: G.uFoeRim, uHeroRim: G.uHeroRim, uFxV: G.uFxV, uFxC: G.uFxC, uSat: G.uSat, uSunW: { value: light.dir } });

const BLEND = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor };
// 깃 재질 한 벌: 깊이만(z) → 작은깃(solid, 깊이까지 한 번에) → 큰깃(blade) → 꽁지깃과 그 불(strip) → 불길(fire). uK = 빛남, 불길, 비침, 흩어짐(짐승마다 하나)
export function birdMats(uK, { low = false } = {}) {
  const u = { ...U0(), uK }, mk = (name, fs, strip, grow, o, def = {}) => new THREE.ShaderMaterial({ name, vertexShader: VS, fragmentShader: fs, defines: strip ? { STRIP: 1, ...def } : def, uniforms: { ...u, uGrow: { value: new THREE.Vector2(...grow) } }, side: THREE.DoubleSide, ...o });
  const Z = { transparent: true, colorWrite: false, depthWrite: true };
  return { z: mk('birdZ', FS, 0, [1.04, 1.01], Z, { ZPASS: 1 }), blade: mk('birdBlade', FS, 0, [1.04, 1.01], BLEND), solid: mk('birdSolid', FS, 0, [1.04, 1.01], { ...BLEND, depthWrite: true }, { SOLID: 1 }), fire: mk('birdFire', FL, 0, low ? [1.7, 1.14] : [2.3, 1.24], BLEND), strip: mk('birdTail', FS, 1, [TK, VK], BLEND) };
}

// ───────────────────────── 6. 새 한 마리의 셈
const NT = 5, NN = 12, SEG = 26, ACR = 4, TL = [3.7, 3.9, 4.5, 3.9, 3.7], TW = .36, TK = 1.75, VK = 1.07;      // 꽁지깃 다섯, 마디, 그릴 토막, 가로 칸, 길이, 반폭
const vAt = (s) => { const q = s / SEG; return q < .6 ? q / .6 * .72 : .72 + (q - .6) / .4 * .28; };
const rArm = (s) => s < 1 ? mix(.150, .105, s) : s < 2 ? mix(.105, .070, s - 1) : mix(.070, .022, s - 2);
const PL = 17, ZERO = [0, 0, 0];
// 머리와 다리에 붙는 깃: [종류, 자리 xyz, 방향 xyz, 면 xyz, 길이, 폭(부호 = 휘는 쪽), 휨, 옆휨, 뼈, 씨앗, 색]
const HEADF = (() => { const o = [], N3 = (a) => { const l = hypot(...a); return a.map((v) => v / l); }, add = (ty, p, d, n, L, W, bz, bx, bone, seed, tone) => { d = N3(d); const k = n[0] * d[0] + n[1] * d[1] + n[2] * d[2]; n = N3(n.map((v, i) => v - d[i] * k)); o.push([ty, ...p, ...d, ...n, L, W, bz, bx, bone, seed, tone]); };
  // 볏 셋: 정수리에서 뒤로 휘어 오른다
  add(4, [0, .205, .205], [0, .96, -.28], [1, 0, .25], .66, .150, 0, 1.25, 7, .1, .02); add(4, [.022, .235, .105], [.24, .84, -.50], [1, -.25, .62], .92, .170, .10, 1.05, 7, .4, -.02); add(4, [-.022, .235, -.010], [-.26, .66, -.72], [1, .32, -.55], .84, .155, -.10, .85, 7, .7, -.05);
  for (const s of [1, -1]) { for (let i = 0; i < 3; i++) add(6, [s * (.165 - .012 * i), .075 - .062 * i, .015 - .03 * i], [s * .34, .30 - .20 * i, -1], [s, .1, .3], .50 - .07 * i, .062 * s, .30, .45 - .35 * i, 7, .2 + i * .3 + (s > 0 ? .5 : 0), .20 - .06 * i);
    for (let i = 0; i < 4; i++) add(3, [s * .06 * (i % 2 ? 1 : .2), .20 - .07 * i, -.10 - .05 * i], [s * .2, .12, -1], [s * .3, 1, .3], .26, .075, .1, 0, 7, i * .21, .05);
    for (let r = 0; r < 2; r++) for (let i = 0; i < 5; i++) { const a = (i + r * .5) / 5 * TAU, c = cos(a), e = sin(a), y = r ? -.40 : -.24, R0 = r ? .125 : .165; add(3, [s * .215 + c * R0, y, (r ? -.09 : -.02) + e * R0], [c * .10, -1, -.30 + e * .1], [c, .1, e], .33, .10, -.10, 0, s > 0 ? 10 : 13, i * .3 + r, .06 + .08 * r); } }
  // 흐르는 불꽃 깃: 뒷머리 하나, 어깨 둘, 허벅지 둘(크고 드문드문)
  add(6, [0, .10, -.10], [0, .30, -1], [1, 0, .12], 1.05, .070, .10, .95, 7, .77, .10);
  for (const s of [1, -1]) { add(6, [s * .25, .30, .30], [s * .62, .62, -1], [s * .15, 1, .55], 1.30, .092 * s, .55, .95, 1, .31 + s * .2, .08); add(6, [s * .21, -.04, -.70], [s * .60, -.12, -1], [s * .3, 1, .1], 1.35, .088 * s, .42, 1.05, 0, .52 + s * .2, .08); }
  return o; })();
const NBIG = WING.filter((w) => w.big || w.al).length, NSM = WING.length - NBIG;
const bones = (v) => { const i = BI[v]; return BONES[i][2]; };

export class Flock { // 한 마리의 깃 전부(이름만 무리). p 는 core.js 의 Spirit
  constructor(p, low) {
    this.p = p; this.low = low; this.uK = { value: new THREE.Vector4(1, 1, 1, 0) }; this.M = birdMats(this.uK, { low });
    this.big = new Blades(NBIG * 2 + 12, 4, low ? 5 : 7); this.sm = new Blades(NSM * 2 + 420, 2, 3); this.fir = new Blades(NBIG * 2 + 12, 4, low ? 4 : 6);
    this.f = BONES.map(() => F12()); this.B = [new Float64Array(36), new Float64Array(36)]; this.tmp = F12(); this.tm2 = F12(); this.lead = new Float64Array(6);
    this.lagZ = new Float32Array(NBIG * 2 + 12); this.lagX = new Float32Array(NBIG * 2 + 12); this.prev = new Float64Array((NBIG * 2 + 12) * 3); this.fresh = true;
    this.cp = new Float64Array(NT * NN * 3); this.cv = new Float64Array(NT * NN * 3); this.cn = new Float64Array(NT * NN * 3); this.time = 0; this.P = { ...REST }; this.P0 = { ...REST }; this.vel = [0, 0, 0]; this.last = [0, 0, 0];
    this.strips(); this.full = []; this.only = []; this.pl = p.S.assets?.bird?.plume || null;
    const mesh = (g, m, ro, body) => { const q = new THREE.Mesh(g, m); q.frustumCulled = false; q.renderOrder = ro; q.name = m.name; p.group.add(q); (body ? this.full : this.only).push(q); return q; };
    const g = this.big.geo; mesh(g, this.M.z, 8); mesh(this.sm.geo, this.M.solid, 8.21); mesh(g, this.M.blade, 8.22); mesh(this.sg, this.M.strip, 8.23, 1); mesh(this.fir.geo, this.M.fire, 8.5);
  }
  // 꽁지깃 다섯 가닥의 그물(자리는 매 장면 새로 적는다). 폭을 넓혀 깃과 불을 한 번에 그린다
  strips() {
    const k = TK, n = NT * (SEG + 1) * (ACR + 1), g = new THREE.BufferGeometry(), A = (s) => new THREE.BufferAttribute(new Float32Array(n * s), s), pos = A(3).setUsage(THREE.DynamicDrawUsage), nor = A(3).setUsage(THREE.DynamicDrawUsage), uv = A(2), a = A(4), m = A(4), ix = []; let i = 0;
      for (let t = 0; t < NT; t++) for (let s = 0; s <= SEG; s++) for (let c = 0; c <= ACR; c++, i++) { uv.setXY(i, (c / ACR * 2 - 1) * k, vAt(s) * VK); a.setXYZW(i, t % 2 ? 5.4 : 5, t * .37 + .11, .95, 0); m.setXYZW(i, TL[t], TW, 0, 0); if (s < SEG && c < ACR) { const q = i, r = i + ACR + 1; ix.push(q, q + 1, r + 1, q, r + 1, r); } }
      g.setAttribute('position', pos); g.setAttribute('normal', nor); g.setAttribute('uv', uv); g.setAttribute('aA', a); g.setAttribute('aM', m); g.setIndex(ix); this.sg = g;
  }
  // 뼈대: 자세 숫자 → 뼈마다의 틀(짐승 안 좌표)
  skeleton() {
    const P = this.P, f = this.f, L = this.tmp, r = (i) => BONES[i][2], to = (i, par, e) => { const a = r(i), b = r(par); mul(f[i], f[par], e, a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    euler(f[0], P.pit, P.yaw, P.rol); const q = r(0); for (let k = 0; k < 3; k++) f[0][9 + k] = f[0][k] * q[0] + f[0][3 + k] * q[1] + f[0][6 + k] * q[2]; f[0][10] += P.y; f[0][11] += P.z;
    to(1, 0, euler(L, 0, 0, 0)); to(2, 1, euler(L, P.nb * .55, P.ny * .3, 0)); to(3, 2, euler(L, P.nb * .45, P.ny * .25, 0)); to(4, 3, euler(L, P.nc * .5, P.ny * .2, P.ht * .2)); to(5, 4, euler(L, P.nc * .5, P.ny * .15, P.ht * .3)); to(6, 5, euler(L, P.nt, P.ny * .1, P.ht * .5)); to(7, 6, euler(L, P.hp, P.hy, 0)); to(8, 7, euler(L, -P.jaw * 30, 0, 0)); to(9, 0, euler(L, -P.tp, 0, 0));
    const g = P.lg; for (const s of [0, 3]) { to(10 + s, 0, euler(L, mix(-58, 6, g) + P.lk * 34, s ? -4 : 4, 0)); to(11 + s, 10 + s, euler(L, mix(-26, 10, g) - P.lk * 8, 0, 0)); to(12 + s, 11 + s, euler(L, mix(-52, -4, g) + P.lk * 10, 0, 0)); }
  }
  // 날개뼈 한 짝: 위팔·아래팔·손의 자리와 세 축(a 바깥, n 등, f 앞). 왼쪽 기준으로 셈하고 놓을 때 거울로 뒤집는다
  arm(k) {
    const P = this.P, B = this.B[k], q = k ? -1 : 1, fe = P.fe, fw = P.fw; const wo = this.wo; B.set([wo ? .11 : SHO[0], wo ? 0 : SHO[1], wo ? 0 : SHO[2], 1, 0, 0, 0, 1, 0, 0, 0, 1]); const A = 3, N = 6, F = 9;
    rotA(B, A, B, N, (P.phi + P.dL * q) * D); rotA(B, F, B, A, P.psi * D); rotA(B, N, B, F, P.tau * D);
    if (wo) { const cp = cos(P.pit * D), sp = sin(P.pit * D), cy = cos(P.hy * D), sy = sin(P.hy * D); for (const v of [A, N, F]) { const x = B[v], y = B[v + 1] * cp + B[v + 2] * sp, z = B[v + 2] * cp - B[v + 1] * sp; B[v] = x * cy - z * sy; B[v + 1] = y; B[v + 2] = x * sy + z * cy; } }
    const step = (i, el, tw, inp) => { const o = i * 12; if (i) { const b = o - 12, l = i === 1 ? LH : LF; for (let j = 0; j < 3; j++) B[o + j] = B[b + j] + B[b + A + j] * l; for (let j = 3; j < 12; j++) B[o + j] = B[b + j]; rotA(B, o + A, B, o + N, el * D); if (tw) rotA(B, o + N, B, o + F, tw * D); } rotA(B, o + F, B, o + A, inp * D); };
    step(0, 0, 0, mix(20, 80, fe)); step(1, P.pe, 0, mix(-38, -146, fe)); step(2, P.pw, P.tw, mix(30, 156, fw)); const o = 12, w = 24; for (let j = 0; j < 3; j++) { this.lead[j] = B[j]; this.lead[3 + j] = B[w + j]; } return B;
  }
  // 깃 한 장을 묶음에 적는다. 자리·방향·면은 짐승 안 좌표
  put(S, ty, b, d, n, L, W, bz, bx, seed, heat, tone, grow, cam, tw) { if (S.n >= S.max) return; const o = S.n++ * ST, a = S.arr; a[o] = b[0]; a[o + 1] = b[1]; a[o + 2] = b[2]; a[o + 3] = ty; a[o + 4] = d[0]; a[o + 5] = d[1]; a[o + 6] = d[2]; a[o + 7] = L; a[o + 8] = n[0]; a[o + 9] = n[1]; a[o + 10] = n[2]; a[o + 11] = W; a[o + 12] = bz; a[o + 13] = bx; a[o + 14] = seed; a[o + 15] = heat; a[o + 16] = tone; a[o + 17] = grow; a[o + 18] = cam; a[o + 19] = tw; }
  update(dt) {
    const p = this.p, P = this.P, C = this.f[1], g = p.group, M = g.matrixWorld.elements, sc = Math.hypot(M[0], M[1], M[2]) || 1; this.time += dt; const T = this.time; this.big.n = this.sm.n = this.fir.n = 0; const wings = p.clip?.only === 'wings';
    const gx = M[12], gy = M[13], gz = M[14]; if (this.fresh) this.last = [gx, gy, gz]; if (dt > 1e-5) { const k = 1 - exp(-dt * 12); this.vel[0] += ((gx - this.last[0]) / dt - this.vel[0]) * k; this.vel[1] += ((gy - this.last[1]) / dt - this.vel[1]) * k; this.vel[2] += ((gz - this.last[2]) / dt - this.vel[2]) * k; if (this.fresh) this.vel.fill(0); } this.last[0] = gx; this.last[1] = gy; this.last[2] = gz;
    this.wo = wings; if (wings) { C.fill(0); C[0] = C[4] = C[8] = 1; } this.wings(dt, T, C, M, sc, wings); this.tips(wings); if (!wings) { this.tail(dt, T, M, sc); this.plumage(dt, T, M, sc); }
    this.big.flush(); this.sm.flush(); this.fir.flush(); this.uK.value.set(p.glow ?? 1, (p.flameK ?? 1) * P.fl * (1 - (p.dissolve || 0)), p.opacity ?? 1, p.dissolve || 0); for (const m of this.full) m.visible = !wings; this.fresh = false;
  }
  // 날개 끝(손 끝)의 자리: p.socket.wingL / wingR
  tips(only) { const C = this.f[1], ws = only ? this.P.ts : 1; for (let k = 0; k < 2; k++) { const o = this.p.socket[k ? 'wingR' : 'wingL'], B = this.B[k], q = k ? -1 : 1; if (!o) continue; const x = (B[24] + B[27] * 1.5) * q * ws, y = (B[25] + B[28] * 1.5) * ws, z = (B[26] + B[29] * 1.5) * ws; o.position.set(C[0] * x + C[3] * y + C[6] * z + C[9], C[1] * x + C[4] * y + C[7] * z + C[10], C[2] * x + C[5] * y + C[8] * z + C[11]); } }
  // (날개만일 때 몸 뼈는 크기 0)
  wings(dt, T, C, M, sc, only) {
    const P = this.P, b = [0, 0, 0], d = [0, 0, 0], n = [0, 0, 0], ld = [0, 0, 0], b2 = [0, 0, 0], d2 = [0, 0, 0], n2 = [0, 0, 0], fE = sm(0, 1, P.fe), fW = sm(0, 1, P.fw); let bi = 0; const ek = 1 - exp(-dt * 16), ws = only ? P.ts : 1;
    for (let k = 0; k < 2; k++) {
      const B = this.arm(k), q = k ? -1 : 1; let lz = 0, lx = 0;
      for (const w of WING) {
        const i = min(2, w.s | 0), t = w.s - i, o = i * 12, len = i === 0 ? LH : i === 1 ? LF : LM, fold = i === 2 ? fW : fE; let an = mix(w.ae, w.af, fold); if (w.g === 'P') an = 64 * (1 - fold) - (64 * (1 - fold) - an) * P.sp; if (w.al) an = mix(6, 26 - 9 * w.i, P.al); an *= D; const ca = cos(an), sa = sin(an);
        const R = rArm(w.s), fl = w.big; let h = fl ? w.up : w.g === 'U' ? -R * .75 + w.up * .3 : R * .82 + w.up * .45, e = fl ? 0 : w.al ? .06 : (h > 0 ? 1 : -1) * Math.atan2(abs(h) - .015, w.L * .72);
        for (let j = 0; j < 3; j++) { b[j] = B[o + j] + B[o + 3 + j] * t * len; d[j] = B[o + 3 + j] * ca - B[o + 9 + j] * sa; ld[j] = B[o + 9 + j] * ca + B[o + 3 + j] * sa; n[j] = B[o + 6 + j]; }
        if (w.lead) { const u = w.s < 1 ? w.s * LH / (LH + LF) : w.s < 2 ? (LH + (w.s - 1) * LF) / (LH + LF) : 1, z = w.lead * (w.s < 2 ? 1 : max(0, 1 - (w.s - 2) * 3)) * (1 - fE * .8); if (z > 0) for (let j = 0; j < 3; j++) b[j] += (this.lead[j] + (this.lead[3 + j] - this.lead[j]) * u - b[j]) * z * .9; }
        const near = t > .72 && i < 2 ? (t - .72) * 1.7 : t < .28 && i > 0 ? (t - .28) * 1.7 : 0; if (near) { const o2 = near > 0 ? o + 12 : o - 12, m = abs(near); for (let j = 0; j < 3; j++) n[j] += (B[o2 + 6 + j] - n[j]) * m; const z = n[0] * d[0] + n[1] * d[1] + n[2] * d[2]; let l = 0; for (let j = 0; j < 3; j++) { n[j] -= d[j] * z; l += n[j] * n[j]; } l = 1 / sqrt(l); for (let j = 0; j < 3; j++) n[j] *= l; }
        // 이웃과 기와처럼 겹치도록 조금 비스듬히, 덮깃은 아래 깃 위에 눕힌다
        const dl = (fl ? .16 : .10), cd = cos(dl), sd = sin(dl), ce = cos(e), se = sin(e); for (let j = 0; j < 3; j++) { const N = n[j] * cd - ld[j] * sd; b[j] += n[j] * h + B[o + 9 + j] * w.fw; const Y = d[j] * ce - N * se; n[j] = N * ce + d[j] * se; d[j] = Y; }
        const grow = this.grow(w, k);
        // 거울 + 가슴 틀 → 짐승 안 좌표
        const X = b[0] * q * ws, Y = b[1] * ws, Z = b[2] * ws, dx = d[0] * q, nx = n[0] * q, lxw = ld[0] * q; for (let j = 0; j < 3; j++) { b2[j] = C[j] * X + C[3 + j] * Y + C[6 + j] * Z + C[9 + j]; d2[j] = C[j] * dx + C[3 + j] * d[1] + C[6 + j] * d[2]; n2[j] = C[j] * nx + C[3 + j] * n[1] + C[6 + j] * n[2]; ld[j] = C[j] * lxw + C[3 + j] * ld[1] * 1 + C[6 + j] * ld[2]; }
        if (fl || w.al) { this.swing(bi++, b2, d2, n2, ld, w.L * .8 * ws, w.flex / ws, dt, M, sc, ek); lz = this.sz; lx = this.sx; } else lz *= .96;
        const f = fl ? 1 : .30, seed = w.i * .137 + (k ? .5 : 0) + w.s * .31, wob = fl ? .035 * sin(T * 7.3 + w.i * .9 + k) * (.4 + P.fl * .4) : 0, bz = w.bend + w.curl * (.35 + .65 * P.sp) * (1 - fold * .7) * .55 + lz * f + wob, bx = w.sw + lx * f, S = fl || w.al ? this.big : this.sm;
        this.put(S, w.ty, b2, d2, n2, w.L * ws, w.W * q * ws, bz, bx, seed, w.heat, w.tone, grow, fl ? .16 : .22, fl ? -.18 * (1 - fold) - lz * .25 : 0); if (fl && w.g !== 'T' && !(this.low && w.i % 2)) this.put(this.fir, w.ty, b2, d2, n2, w.L * ws, w.W * q * ws, bz, bx, seed, w.heat, w.tone, grow, .16, -.18 * (1 - fold) - lz * .25);
      }
    }
  }
  // 깃 끝의 빠르기 → 휨. 공기를 받아 늦게 따라온다
  swing(i, b, d, n, l, L, flex, dt, M, sc, ek) {
    const tx = b[0] + d[0] * L, ty = b[1] + d[1] * L, tz = b[2] + d[2] * L, wx = M[0] * tx + M[4] * ty + M[8] * tz + M[12], wy = M[1] * tx + M[5] * ty + M[9] * tz + M[13], wz = M[2] * tx + M[6] * ty + M[10] * tz + M[14], z = i * 3, pv = this.prev; let vn = 0, vl = 0;
    if (!this.fresh && dt > 1e-5) { const m = 1 / sc, k = m / dt, vx = (wx - pv[z]) * k, vy = (wy - pv[z + 1]) * k, vz = (wz - pv[z + 2]) * k; if (hypot(vx, vy, vz) < 90) { vn = (vx * (M[0] * n[0] + M[4] * n[1] + M[8] * n[2]) + vy * (M[1] * n[0] + M[5] * n[1] + M[9] * n[2]) + vz * (M[2] * n[0] + M[6] * n[1] + M[10] * n[2])) * m; vl = (vx * (M[0] * l[0] + M[4] * l[1] + M[8] * l[2]) + vy * (M[1] * l[0] + M[5] * l[1] + M[9] * l[2]) + vz * (M[2] * l[0] + M[6] * l[1] + M[10] * l[2])) * m; } }
    pv[z] = wx; pv[z + 1] = wy; pv[z + 2] = wz; const TZ = .80 * Math.tanh(-vn * .052 * flex / .80), TX = clamp(-vl * .012 * flex, -.3, .3); this.lagZ[i] += (TZ - this.lagZ[i]) * ek; this.lagX[i] += (TX - this.lagX[i]) * ek; this.sz = this.lagZ[i]; this.sx = this.lagX[i];
  }
  // 날개만 돋을 때: 어깨에서 손끝으로 차례로 자란다
  grow(w) { if (this.p.clip?.only !== 'wings') return 1; const t = this.p.t; return sm(0, 1, (t - .036 * w.s - (w.big ? .01 : 0)) / .125); }
  // 꽁지깃: 뿌리만 몸에 붙고 나머지는 실제 자리에서 바람을 탄다. 뿌리 쪽은 뻣뻣하고 끝은 비단처럼 부드럽다
  tail(dt, T, M, sc) {
    const P = this.P, F = this.f[9], cp = this.cp, cv = this.cv, cn = this.cn, im = 1 / sc, W = (x, y, z, o) => { o[0] = (M[0] * x + M[4] * y + M[8] * z); o[1] = (M[1] * x + M[5] * y + M[9] * z); o[2] = (M[2] * x + M[6] * y + M[10] * z); return o; }, d0 = [0, 0, 0], u0 = [0, 0, 0], r0 = [0, 0, 0], q = [0, 0, 0], v = this.vel, spd = hypot(v[0], v[1], v[2]), air = max(0, (this.p.clip?.air ?? 5) * sc - spd) * im, fw = W(0, 0, 1, [0, 0, 0]);
    const ns = this.fresh ? 40 : max(1, min(6, Math.ceil(dt * 75))), h = this.fresh ? .016 : dt / ns;
    for (let t = 0; t < NT; t++) {
      const j = t - 2, fan = j * mix(4, 21, P.tf) * D, up = (1 - abs(j) * .28) * mix(2, 13, P.tf) * D, L = TL[t] * sc, sg = L / (NN - 1), o0 = t * NN * 3; const lx = sin(fan) * cos(up), ly = sin(up), lz = -cos(fan) * cos(up);
      const bx = j * .055, by = .05 - abs(j) * .02, bz = -.02 + abs(j) * .03; W(F[0] * bx + F[3] * by + F[6] * bz + F[9], F[1] * bx + F[4] * by + F[7] * bz + F[10], F[2] * bx + F[5] * by + F[8] * bz + F[11], r0); r0[0] += M[12]; r0[1] += M[13]; r0[2] += M[14];
      W(F[0] * lx + F[3] * ly + F[6] * lz, F[1] * lx + F[4] * ly + F[7] * lz, F[2] * lx + F[5] * ly + F[8] * lz, d0); W(F[3] - F[0] * j * .16, F[4] - F[1] * j * .16, F[5] - F[2] * j * .16, u0); for (let a = 0; a < 3; a++) { d0[a] *= im; u0[a] *= im; } const sp = spd * .88 + air, wx = v[0] * .12 + (d0[0] * .9 - fw[0] * im * .1) * sp, wy = v[1] * .12 + (d0[1] * .9 - fw[1] * im * .1) * sp, wz = v[2] * .12 + (d0[2] * .9 - fw[2] * im * .1) * sp, wk = 1 + min(1.6, spd * .07);
      if (this.fresh) for (let i = 0; i < NN; i++) for (let a = 0; a < 3; a++) { cp[o0 + i * 3 + a] = r0[a] + d0[a] * sg * i; cv[o0 + i * 3 + a] = 0; }
      for (let s = 0; s < ns; s++) { const tt = T - dt + h * (s + 1);
        for (let a = 0; a < 3; a++) { cp[o0 + a] = r0[a]; q[a] = d0[a]; }
        for (let i = 1; i < NN; i++) { const o = o0 + i * 3, b = o - 3, k = i / (NN - 1), st = P.ts * (mix(420, 9, Math.pow(k, .5)) + (k > .74 ? 150 : 0)), dr = 2.1 + 2.0 * k, wv = sin(k * 7.2 - tt * 4.6 + t * 1.3), ws = sin(k * 5.1 - tt * 3.1 + t * 2.1), amp = (2 + 9 * k) * sc * wk, ox = cp[o], oy = cp[o + 1], oz = cp[o + 2];
          // 깃의 본디 곡선: 뿌리에서 살짝 들렸다가 끝이 다시 말려 오른다(벽화의 긴 S 자)
          const cu = (.05 + .26 * k * k * (k > .55 ? 1 : 0) - .16 * sin(k * 3.14)) * P.tf * .5; let ex = q[0] + u0[0] * cu, ey = q[1] + u0[1] * cu, ez = q[2] + u0[2] * cu; const el = 1 / hypot(ex, ey, ez); ex *= el; ey *= el; ez *= el;
          const gx = cp[b] + ex * sg - ox, gy = cp[b + 1] + ey * sg - oy, gz = cp[b + 2] + ez * sg - oz, sx = u0[1] * d0[2] - u0[2] * d0[1], sy = u0[2] * d0[0] - u0[0] * d0[2], sz = u0[0] * d0[1] - u0[1] * d0[0];
          let ax = gx * st + (wx - cv[o]) * dr + u0[0] * wv * amp + sx * ws * amp * .55, ay = gy * st + (wy - cv[o + 1]) * dr + u0[1] * wv * amp + sy * ws * amp * .55 - 1.1 * sc, az = gz * st + (wz - cv[o + 2]) * dr + u0[2] * wv * amp + sz * ws * amp * .55; const dm = 1 / (1 + h * h * st + h * 2.2 * sqrt(st) * .5);
          let vx = (cv[o] + ax * h) * dm, vy = (cv[o + 1] + ay * h) * dm, vz = (cv[o + 2] + az * h) * dm, x = ox + vx * h, y = oy + vy * h, z = oz + vz * h, lx2 = x - cp[b], ly2 = y - cp[b + 1], lz2 = z - cp[b + 2], l = sg / (hypot(lx2, ly2, lz2) || 1); x = cp[b] + lx2 * l; y = cp[b + 1] + ly2 * l; z = cp[b + 2] + lz2 * l; cv[o] = clamp((x - ox) / h, -60, 60); cv[o + 1] = clamp((y - oy) / h, -60, 60); cv[o + 2] = clamp((z - oz) / h, -60, 60); cp[o] = x; cp[o + 1] = y; cp[o + 2] = z; const il = 1 / sg; q[0] = (x - cp[b]) * il; q[1] = (y - cp[b + 1]) * il; q[2] = (z - cp[b + 2]) * il; }
      }
      // 면의 방향: 뿌리의 등 쪽에서 시작해 마디를 따라 옮긴다
      let nx = u0[0], ny = u0[1], nz = u0[2]; for (let i = 0; i < NN; i++) { const o = o0 + i * 3, a = min(i, NN - 2), e = o0 + a * 3; let dx = cp[e + 3] - cp[e], dy = cp[e + 4] - cp[e + 1], dz = cp[e + 5] - cp[e + 2]; let l = 1 / (hypot(dx, dy, dz) || 1); dx *= l; dy *= l; dz *= l; let z = nx * dx + ny * dy + nz * dz; nx -= dx * z; ny -= dy * z; nz -= dz * z; l = 1 / (hypot(nx, ny, nz) || 1); nx *= l; ny *= l; nz *= l; nx += (u0[0] - nx) * .22; ny += (u0[1] - ny) * .22; nz += (u0[2] - nz) * .22; z = nx * dx + ny * dy + nz * dz; nx -= dx * z; ny -= dy * z; nz -= dz * z; l = 1 / (hypot(nx, ny, nz) || 1); nx *= l; ny *= l; nz *= l; const tw = .34 * sin(i * .55 - T * 2.6 + t * 1.7) * i / NN, cx = dy * nz - dz * ny, cy = dz * nx - dx * nz, cz = dx * ny - dy * nx, c = cos(tw), s = sin(tw); cn[o] = nx * c + cx * s; cn[o + 1] = ny * c + cy * s; cn[o + 2] = nz * c + cz * s; }
    }
    // 마디 → 매끈한 띠(짐승 안 좌표로 되돌려 적는다)
    const inv = this.inv || (this.inv = new THREE.Matrix4()); inv.copy(this.p.group.matrixWorld).invert(); const I = inv.elements, pa = this.sg.attributes.position.array, na = this.sg.attributes.normal.array; const cr = (A, o, i, k, a) => { const i0 = max(0, i - 1), i2 = min(NN - 1, i + 1), i3 = min(NN - 1, i + 2), p0 = A[o + i0 * 3 + a], p1 = A[o + i * 3 + a], p2 = A[o + i2 * 3 + a], p3 = A[o + i3 * 3 + a]; return p1 + .5 * k * (p2 - p0 + k * (2 * p0 - 5 * p1 + 4 * p2 - p3 + k * (3 * (p1 - p2) + p3 - p0))); };
    for (let t = 0; t < NT; t++) { const o = t * NN * 3; for (let s = 0; s <= SEG; s++) { const v = vAt(s) * VK, x = min(v, 1) * (NN - 1), i = min(NN - 2, x | 0), k = x - i, e = .004, ov = max(0, v - 1) * TL[t] * sc; let px = cr(cp, o, i, k, 0), py = cr(cp, o, i, k, 1), pz = cr(cp, o, i, k, 2), tx = cp[o + i * 3 + 3] - cp[o + i * 3], ty = cp[o + i * 3 + 4] - cp[o + i * 3 + 1], tz = cp[o + i * 3 + 5] - cp[o + i * 3 + 2], nx = cr(cn, o, i, k, 0), ny = cr(cn, o, i, k, 1), nz = cr(cn, o, i, k, 2), l = 1 / hypot(tx, ty, tz); tx *= l; ty *= l; tz *= l; px += tx * ov; py += ty * ov; pz += tz * ov; let sx = ty * nz - tz * ny, sy = tz * nx - tx * nz, sz = tx * ny - ty * nx; l = 1 / hypot(sx, sy, sz); sx *= l; sy *= l; sz *= l;
        const A = pa, N = na; for (let c = 0; c <= ACR; c++) { const u = (c / ACR * 2 - 1) * TK, W = TW * sc * u, dr = -.22 * u * u * TW * sc, X = px + sx * W + nx * dr, Y = py + sy * W + ny * dr, Z = pz + sz * W + nz * dr, z = (t * (SEG + 1) + s) * (ACR + 1) * 3 + c * 3, Nx = nx + sx * .44 * u, Ny = ny + sy * .44 * u, Nz = nz + sz * .44 * u; A[z] = I[0] * X + I[4] * Y + I[8] * Z + I[12]; A[z + 1] = I[1] * X + I[5] * Y + I[9] * Z + I[13]; A[z + 2] = I[2] * X + I[6] * Y + I[10] * Z + I[14]; N[z] = (I[0] * Nx + I[4] * Ny + I[8] * Nz) * sc; N[z + 1] = (I[1] * Nx + I[5] * Ny + I[9] * Nz) * sc; N[z + 2] = (I[2] * Nx + I[6] * Ny + I[10] * Nz) * sc; } } }
    this.sg.attributes.position.needsUpdate = true; this.sg.attributes.normal.needsUpdate = true;
  }
  plumage(dt, T, M, sc) {
    const f = this.f, P = this.P, pl = this.pl, b = [0, 0, 0], d = [0, 0, 0], n = [0, 0, 0], l = [0, 0, 0], ek = 1 - exp(-dt * 11), ruf = .10 + .10 * P.jaw; let bi = NBIG * 2;
    if (pl) for (let i = 0; i < pl.length; i += PL) {
      const A = f[pl[i + 14]], ra = BONES[pl[i + 14]][2], w = pl[i + 16], two = w > .02, B = two ? f[pl[i + 15]] : null, rb = two ? BONES[pl[i + 15]][2] : null; const px = pl[i], py = pl[i + 1], pz = pl[i + 2], dx = pl[i + 3], dy = pl[i + 4], dz = pl[i + 5], nx = pl[i + 6], ny = pl[i + 7], nz = pl[i + 8];
      for (let j = 0; j < 3; j++) { let q = A[j] * (px - ra[0]) + A[3 + j] * (py - ra[1]) + A[6 + j] * (pz - ra[2]) + A[9 + j], e = A[j] * dx + A[3 + j] * dy + A[6 + j] * dz, m = A[j] * nx + A[3 + j] * ny + A[6 + j] * nz; if (two) { q += (B[j] * (px - rb[0]) + B[3 + j] * (py - rb[1]) + B[6 + j] * (pz - rb[2]) + B[9 + j] - q) * w; e += (B[j] * dx + B[3 + j] * dy + B[6 + j] * dz - e) * w; m += (B[j] * nx + B[3 + j] * ny + B[6 + j] * nz - m) * w; } b[j] = q; d[j] = e; n[j] = m; }
      const lf = pl[i + 11] < 2.5 ? .05 : ruf + .05 * sin(T * 5 + i), c = cos(lf), s = sin(lf); let a = 0, g = 0; for (let j = 0; j < 3; j++) { const e = d[j] * c + n[j] * s; n[j] = n[j] * c - d[j] * s; d[j] = e; a += e * e; g += n[j] * n[j]; } a = 1 / sqrt(a); g = 1 / sqrt(g); for (let j = 0; j < 3; j++) { d[j] *= a; n[j] *= g; }
      this.put(this.sm, pl[i + 11], b, d, n, pl[i + 9], pl[i + 10], -.16, .10 * sin(i * 1.7), i * .0137, pl[i + 13], pl[i + 12], 1, .55, 0);
    }
    // 머리에 붙는 것: [종류, 자리, 방향, 면, 길이, 폭, 휨, 옆휨, 낭창거림, 색, 뜨거움]
    for (const h of HEADF) { const A = f[h[14]], r = h[14] === 7 ? ZERO : BONES[h[14]][2]; for (let j = 0; j < 3; j++) { b[j] = A[j] * (h[1] - r[0]) + A[3 + j] * (h[2] - r[1]) + A[6 + j] * (h[3] - r[2]) + A[9 + j]; d[j] = A[j] * h[4] + A[3 + j] * h[5] + A[6 + j] * h[6]; n[j] = A[j] * h[7] + A[3 + j] * h[8] + A[6 + j] * h[9]; }
      l[0] = d[1] * n[2] - d[2] * n[1]; l[1] = d[2] * n[0] - d[0] * n[2]; l[2] = d[0] * n[1] - d[1] * n[0]; const s = h[11] < 0 ? -1 : 1; let bz = h[12], bx = h[13]; const big = h[0] === 4 || h[10] > .8, cr = h[0] === 4; if (big) { this.swing(bi, b, d, n, l, h[10] * .8, 1.5, dt, M, sc, ek); bz += this.sz * .8 + (cr ? .05 : .22) * sin(T * (cr ? 5.1 : 3.4) + bi); bx += this.sx * 5 * s + (cr ? .06 : .20) * sin(T * (cr ? 6.3 : 2.7) + bi * 1.7); bi++; } else bz += .06 * sin(T * 7 + h[2] * 40);
      if (big) { this.put(this.big, h[0], b, d, n, h[10], h[11], bz, bx, h[15], .95, cr ? .02 : h[16], 1, .10, 0); this.put(this.fir, h[0], b, d, n, h[10], h[11], bz, bx, h[15], cr ? .42 : .62, 0, 1, .10, 0); } else this.put(this.sm, h[0], b, d, n, h[10], h[11], bz, bx, h[15], .35, h[16], 1, .4, 0); }
    // 꽁지깃 줄기에서 갈라져 나온 곁깃(실깃)
    const pa = this.sg.attributes.position.array, na = this.sg.attributes.normal.array, R = (ACR + 1) * 3; for (let t = 0; t < NT; t++) for (let q = 0; q < 7; q++) { const s = 3 + q * 2.05 | 0, o = (t * (SEG + 1) + s) * R, m = o + 6; let tx = pa[m + R] - pa[m - R], ty = pa[m + R + 1] - pa[m - R + 1], tz = pa[m + R + 2] - pa[m - R + 2], a = 1 / hypot(tx, ty, tz), sx = pa[o + 12] - pa[o], sy = pa[o + 13] - pa[o + 1], sz = pa[o + 14] - pa[o + 2], g = 1 / hypot(sx, sy, sz); tx *= a; ty *= a; tz *= a; sx *= g; sy *= g; sz *= g; b[0] = pa[m]; b[1] = pa[m + 1]; b[2] = pa[m + 2];
      for (let k = -1; k < 2; k += 2) { const L = .46 - .030 * q + .05 * sin(q * 2.1 + t), c = .86, e = .51 * k; d[0] = tx * c + sx * e; d[1] = ty * c + sy * e; d[2] = tz * c + sz * e; n[0] = na[m]; n[1] = na[m + 1]; n[2] = na[m + 2]; a = n[0] * d[0] + n[1] * d[1] + n[2] * d[2]; for (let j = 0; j < 3; j++) n[j] -= d[j] * a; a = 1 / (hypot(n[0], n[1], n[2]) || 1); for (let j = 0; j < 3; j++) n[j] *= a; this.put(this.sm, 6, b, d, n, L, .062 * k, .12 * sin(T * 4 + q + t), -.75, q * .31 + t * .77 + k, .5, .10, 1, .2, 0); } }
  }
}

// ───────────────────────── 불티: 깃 끝에서 떨어지는 작은 불깃. 태어날 때만 적고 나머지는 셰이더가 시각으로 움직인다(짐승 여럿이 한 묶음을 나눠 쓴다)
export class Embers {
  constructor(parent, max = 72) {
    this.max = max; this.i = 0; this.acc = 0; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.arr = new Float32Array(max * 12); for (let i = 0; i < max; i++) this.arr[i * 12 + 3] = -99; this.buf = new THREE.InstancedInterleavedBuffer(this.arr, 12, 1); this.buf.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < 3; i++) g.setAttribute('e' + i, new THREE.InterleavedBufferAttribute(this.buf, 4, i * 4)); g.instanceCount = max;
    const m = new THREE.ShaderMaterial({ name: 'birdEmber', uniforms: { ...COL, uTime: G.uTime }, side: THREE.DoubleSide, ...BLEND, vertexShader: `attribute vec4 e0,e1,e2; uniform float uTime; varying vec2 vU; varying float vK; varying float vS; void main(){ float t=uTime-e0.w,L=e1.w; if(t<0.||t>L){ gl_Position=vec4(0.,0.,2.,1.); return; } float k=t/L; vK=k; vU=position.xy; vS=e2.x; vec3 p=e0.xyz+e1.xyz*(1.-exp(-2.4*t))/2.4+vec3(sin(e2.x*40.+t*4.1)*.16*t,-.30*t-.38*t*t,cos(e2.x*70.+t*3.3)*.16*t); vec4 v=viewMatrix*vec4(p,1.); float a=e2.x*6.283+t*(e2.x-.5)*9.,c=cos(a),s=sin(a),f=.35+.65*abs(cos(t*5.+e2.x*20.)); vec2 q=vec2(position.x*.42*f,position.y)*e2.y*(1.-.45*k); v.xy+=vec2(q.x*c-q.y*s,q.x*s+q.y*c); gl_Position=projectionMatrix*v; }`,
      fragmentShader: `uniform vec3 uCrim,uVerm,uGold,uPale,uAmb; varying vec2 vU; varying float vK; varying float vS; void main(){ float w=sqrt(max(0.,1.-vU.y*vU.y))*(vU.y>0.?1.:.8),d=w-abs(vU.x); float px=fwidth(vU.x)+1e-4,a=clamp(d/px+.5,0.,1.); if(a<.02) discard; float h=clamp(1.-vK*1.15+.35*d-.2,0.,1.); vec3 c=mix(uCrim,uVerm*1.3,smoothstep(.05,.35,h)); c=mix(c,uAmb*1.7,smoothstep(.40,.60,h)); c=mix(c,uGold*2.2,smoothstep(.70,.85,h)); a*=smoothstep(1.,.86,vK); gl_FragColor=vec4(c*a,a*.8);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 8.6; this.mesh.name = 'birdEmbers'; parent.add(this.mesh);
  }
  add(x, y, z, vx, vy, vz, life, size) { const o = this.i * 12, a = this.arr; a[o] = x; a[o + 1] = y; a[o + 2] = z; a[o + 3] = G.uTime.value; a[o + 4] = vx; a[o + 5] = vy; a[o + 6] = vz; a[o + 7] = life; a[o + 8] = h1(this.i * 3.3 + G.uTime.value); a[o + 9] = size; this.i = (this.i + 1) % this.max; this.buf.needsUpdate = true; }
  // 깃 묶음 하나의 끝에서 떨군다: rate 초마다 개수
  from(S, M, sc, vel, rate, dt) { this.acc += rate * dt; let n = min(6, this.acc | 0); this.acc -= n; while (n-- > 0 && S.n) { const o = (h1(this.i * 7.7 + G.uTime.value * 13) * S.n | 0) * ST, a = S.arr, r = h1(this.i * 1.9 + G.uTime.value * 7), L = a[o + 7] * (.62 + .42 * r), x = a[o] + a[o + 4] * L + a[o + 8] * a[o + 12] * L * .33, y = a[o + 1] + a[o + 5] * L + a[o + 9] * a[o + 12] * L * .33, z = a[o + 2] + a[o + 6] * L + a[o + 10] * a[o + 12] * L * .33; this.add(M[0] * x + M[4] * y + M[8] * z + M[12], M[1] * x + M[5] * y + M[9] * z + M[13], M[2] * x + M[6] * y + M[10] * z + M[14], vel[0] * .35 + (r - .5) * 1.6, vel[1] * .35 + .9 * r, vel[2] * .35 + (h1(this.i * 5.1) - .5) * 1.6, .7 + .9 * r, (.055 + .075 * h1(this.i * 2.3)) * sc); } }
}

// ───────────────────────── 낱깃 묶음: 「불깃 고리」, 깃 표창. 묶음 하나 = 그리기 둘(깃, 불길)
export class Plumes {
  constructor(parent, { max = 12, low = false } = {}) {
    this.uK = { value: new THREE.Vector4(1, 1.25, 1, 0) }; this.B = new Blades(max, 4, low ? 7 : 11); this.M = birdMats(this.uK, { low }); this.group = new THREE.Group(); this.group.name = 'birdPlumes'; this.meshes = [[this.M.solid, 8.6], [this.M.fire, 8.7]].map(([m, o]) => { const q = new THREE.Mesh(this.B.geo, m); q.frustumCulled = false; q.renderOrder = o; this.group.add(q); return q; }); this.max = max; parent.add(this.group); this.clear();
  }
  set glow(v) { this.uK.value.x = v; } set flame(v) { this.uK.value.y = v; } set opacity(v) { this.uK.value.z = v; } set dissolve(v) { this.uK.value.w = v; }
  clear() { this.B.arr.fill(0); this.B.n = 0; this.B.flush(); this.group.visible = false; }
  hide(i) { this.B.arr[i * ST + 17] = 0; this.touch(i); }
  touch(i) { if (i >= this.B.n) this.B.n = i + 1; this.group.visible = true; this.dirty = true; }
  // 깃 하나: 뿌리 자리 p, 뻗는 쪽 d, 넓은 면의 법선 n (모두 {x,y,z}), o {L 길이, W 반폭, grow 0~1, bend 위로 휨, sweep 옆으로 휨, type 0 날개깃 · 2 덮깃 · 4 볏, heat, tone, twist}
  set(i, p, d, n, o = {}) { const a = this.B.arr, k = i * ST, l = 1 / (hypot(d.x, d.y, d.z) || 1), dx = d.x * l, dy = d.y * l, dz = d.z * l, t = n.x * dx + n.y * dy + n.z * dz; let nx = n.x - dx * t, ny = n.y - dy * t, nz = n.z - dz * t; const m = 1 / (hypot(nx, ny, nz) || 1); a[k] = p.x; a[k + 1] = p.y; a[k + 2] = p.z; a[k + 3] = o.type ?? 0; a[k + 4] = dx; a[k + 5] = dy; a[k + 6] = dz; a[k + 7] = o.L ?? 1.2; a[k + 8] = nx * m; a[k + 9] = ny * m; a[k + 10] = nz * m; a[k + 11] = o.W ?? .17; a[k + 12] = o.bend ?? 0; a[k + 13] = o.sweep ?? 0; a[k + 14] = o.seed ?? i * .173; a[k + 15] = o.heat ?? 1; a[k + 16] = o.tone ?? .05; a[k + 17] = o.grow ?? 1; a[k + 18] = o.camber ?? .6; a[k + 19] = o.twist ?? 0; this.touch(i); }
  // 고리 위의 i 번째: 한가운데 c{x,y,z}, 반지름 r, 돌린 각 a0. 깃은 도는 쪽 뒤로 눕고 바깥·위로 벌어진다. out 에 자리와 방향을 돌려준다
  ring(i, n, c, r, a0, o = {}) { const a = a0 + i / n * TAU, s = sin(a), e = cos(a), lean = o.lean ?? .55, up = o.up ?? .5; R1.x = c.x + s * r; R1.z = c.z + e * r; R1.y = c.y + (o.wave ?? .12) * sin(a * 2 + a0 * .7); R2.x = -e * (1 - lean) + s * lean; R2.z = s * (1 - lean) + e * lean; R2.y = up; R3.x = s * .5; R3.y = 1; R3.z = e * .5; this.set(i, R1, R2, R3, { sweep: .45, bend: .25, ...o }); return R1; }
  // 날아가는 깃: from → to 를 k(0~1)만큼 간 자리. lift 만큼 솟았다 꽂힌다. 깃촉이 앞이고 깃 끝의 불이 뒤로 끌린다
  fly(i, from, to, k, o = {}) { const h = (o.lift ?? 1.1) * 4, y = (q) => from.y + (to.y - from.y) * q + h * q * (1 - q) * (1 - q * .4), q = clamp(k), e = .02; R1.x = mix(from.x, to.x, q); R1.y = y(q); R1.z = mix(from.z, to.z, q); R2.x = -(to.x - from.x) * e; R2.z = -(to.z - from.z) * e; R2.y = -(y(q + e) - y(q)); const w = (o.spin ?? 14) * q; R3.x = sin(w) * .6; R3.y = cos(w); R3.z = sin(w) * .4; this.set(i, R1, R2, R3, { L: 1.3, ...o }); return R1; }
  update() { if (this.dirty) { this.B.flush(); this.dirty = false; } }
  dispose() { this.group.removeFromParent(); this.B.geo.dispose(); for (const m of Object.values(this.M)) m.dispose(); }
}
const R1 = { x: 0, y: 0, z: 0 }, R2 = { x: 0, y: 0, z: 0 }, R3 = { x: 0, y: 1, z: 0 };
// 「불깃 고리」 살림: 시전자를 따라 도는 깃 n 장(ring)과 적에게 날아가 꽂히는 깃(dart). fx 시계에 붙인다: fx.use('birdFeathers', F)
export function createFeathers({ parent, now, low = false, max = 28, heightAt = () => 0 }) {
  const P = new Plumes(parent, { max, low }), slot = Array.from({ length: max }, () => null), pick = () => { let b = 0, w = 1e9; for (let i = 0; i < max; i++) { if (!slot[i]) return i; if (slot[i].t0 < w) { w = slot[i].t0; b = i; } } return b; }; P.flame = 1.15;
  const A = { x: 0, y: 0, z: 0 }, H = { x: 0, y: 0, z: 0 }, V = { x: 0, y: 1, z: 0 };
  const F = {
    plumes: P, pools: [],
    // c: {x, z, uid} (늘 읽는다). h 높이, len 깃 길이, w 도는 빠르기(라디안/초). 돌려주는 where(j, t) 는 j 번째 깃의 그때 자리
    ring(c, { n = 8, r = 2.5, h = 1.1, len = 1.6, life = 3.4, w = 6.2, y = null } = {}) { const gy = y ?? heightAt(c.x, c.z), a0 = h1(now() * 3.1) * TAU, t = now(); for (let j = 0; j < n; j++) slot[pick()] = { k: 0, c, j, n, r, h, len, life, w, a0, y: gy, t0: t, own: c.uid }; return (j, q) => { const a = a0 + j / n * TAU + w * q; return { x: c.x + sin(a) * r, z: c.z + cos(a) * r, y: gy + h }; }; },
    dart(c, a, b, { life = .6, dur = .33, len = 1.6, delay = 0, lift = 1.5 } = {}) { slot[pick()] = { k: 1, a: { ...a }, b: { ...b }, life, dur, len, lift, t0: now() + delay, own: c?.uid, sd: h1(now() * 9.7 + a.x) }; },
    orbit() {}, release(own) { for (let i = 0; i < max; i++) if (slot[i] && slot[i].own === own) { slot[i] = null; P.hide(i); } }, clear() { slot.fill(null); P.clear(); },
    update() { const T = now(); let on = 0; for (let i = 0; i < max; i++) { const s = slot[i]; if (!s) continue; const t = T - s.t0; if (t > s.life) { slot[i] = null; P.hide(i); continue; } on++; if (t < 0) { P.hide(i); continue; }
      if (s.k === 0) { const g = sm(0, .22, t - s.j * .03) * (1 - sm(s.life - .10, s.life, t)), a = s.a0 + s.j / s.n * TAU + s.w * t, e = sin(a), f = cos(a), R = s.r * (.35 + .65 * g) + .10 * sin(T * 5 + s.j), up = s.j % 2; A.x = s.c.x + e * R; A.z = s.c.z + f * R; A.y = s.y + s.h + up * .30 + .12 * sin(T * 4.4 + s.j * 1.9); H.x = -f * .86 + e * .40; H.z = e * .86 + f * .40; H.y = .30 + up * .22; V.x = e * .62; V.z = f * .62; V.y = .78; P.set(i, A, H, V, { L: s.len * (1.06 + .14 * up), W: .33, grow: g, sweep: .40, bend: .26 + .13 * sin(T * 9 + s.j * 2.3), twist: .10, heat: .66, tone: .07, camber: .30, seed: s.j * .173, type: 1 }); }
      else { const q = min(1, t / s.dur), k = q * q * (1.6 - .6 * q), out = 1 - sm(s.life - .16, s.life, t); P.fly(i, s.a, s.b, k, { L: s.len * (1 + .35 * sin(PI * q)), W: .27, lift: s.lift, grow: out, heat: .85, tone: .08, camber: .34, bend: .10 * sin(T * 30) * (1 - q), sweep: 0, seed: s.sd, spin: 10 }); } }
      P.group.visible = on > 0; if (!on) P.B.n = 0; P.update(); },
    dispose() { P.dispose(); },
  }; return F;
}

// ───────────────────────── 7. 사신 도구(core.js)에 꽂는 자리
const _m4 = new THREE.Matrix4(), _q4 = new THREE.Quaternion();
const clips = {}; for (const [n, c] of Object.entries(CLIPS)) clips[n] = { name: n, dur: c.dur, loop: c.loop, fps: 30, n: 1, only: c.only, air: c.air ?? (c.loop ? 8 : 0), fn: c.fn };
export const BIRD = {
  id: 'bird', clip: 'flap', look: { body: { rim: '#ffb060', edge: '#ff6a2a', ink: '#3a0614', mid: '#f6d0ba', shade: '#c98a8c', lit: '#fff6e0', opacity: 1, rimK: .40, crisp: 0 }, line: { color: '#2a0510', width: 2 }, aura: false, flame: { core: '#fff6cc', mid: '#ffb040', edge: '#ff4a1a' } },
  async load({ base, readPack }) { let A = null; try { const r = await fetch(new URL('bird.json', base)); if (r.ok) A = readPack(await unz(await r.json())); } catch (e) { console.warn('주작 몸 묶음을 읽지 못했습니다', String(e).slice(0, 90)); } if (!A) A = { geo: standBody(), sockets: { mouth: { bone: 'jaw', p: [0, 1.17, 2.3] }, head: { bone: 'head', p: [0, 1.4, 1.9] }, tail: { bone: 'tail', p: [0, .1, -1.0] } } };
    return { ...A, id: 'bird', meta: { height: 2.6, length: 5.8 }, plume: A.meta?.plume || null, bones: BONES.map((b) => [b[0], -1, ...b[2], 0, 0, 0, 1]), clips, flames: [] }; },
  setup(p, ctx) { const S = p.S; p.bird = new Flock(p, S.low); S._ember ||= new Embers(S.root || p.group.parent || p.group, S.low ? 36 : 80); p.ember = S._ember; for (const [n, k] of [['wingL', 0], ['wingR', 1]]) { const o = new THREE.Object3D(); p.group.add(o); p.socket[n] = o; } },
  start(p, o) { p.bird.fresh = true; if (o?.y === undefined && !o?.follow) p.group.position.y = (p.clip?.only === 'wings' ? 1.2 : 2.6) * p.group.scale.x; },   // 높이를 적지 않으면 땅에 묻히지 않게 띄운다
  update(p, dt) { p.group.updateMatrixWorld(true); p.bird.update(dt); { const b = p.bird, M = p.group.matrixWorld.elements, sc = Math.hypot(M[0], M[1], M[2]); if (p.flameK > .05 && (p.dissolve || 0) < .7) p.ember.from(b.fir, M, sc, b.vel, (p.S.low ? 12 : 26) * p.flameK * b.P.fl, dt); } const w = p.clip?.only === 'wings'; p.zpass.visible = p.line.visible = p.mesh.visible = !w; },
  methods: {
    play(name, o = {}) { const S = Object.getPrototypeOf(this); if (this.bird) Object.assign(this.bird.P0, this.bird.P); return S.play.call(this, name, o); },
    pose() { const c = this.clip, b = this.bird; if (!c || !b) return; let t = this.t; if (this.loop) t = ((t % c.dur) + c.dur) % c.dur; else t = clamp(t, 0, c.dur); c.fn(t, b.P); const k = this.fd > 0 ? sm(0, 1, this.ft / this.fd) : 1; if (k < 1) for (const n of KEYS) b.P[n] = b.P0[n] + (b.P[n] - b.P0[n]) * k; b.skeleton(); this._posed = true;
      for (let i = 0; i < BONES.length; i++) { const f = b.f[i], e = _m4.elements; e[0] = f[0]; e[1] = f[1]; e[2] = f[2]; e[4] = f[3]; e[5] = f[4]; e[6] = f[5]; e[8] = f[6]; e[9] = f[7]; e[10] = f[8]; this.bones[i].quaternion.setFromRotationMatrix(_m4); if (c.only) { this.bones[i].position.set(0, 0, 0); this.bones[i].scale.setScalar(1e-5); } else { this.bones[i].position.set(f[9], f[10], f[11]); this.bones[i].scale.setScalar(1); } } },
  },
};
// 몸 묶음을 읽기 전에 서는 임시 몸
function standBody() { const ring = [], g = new THREE.BufferGeometry(), p = [], n = [], uv = [], si = [], sw = [], ix = [], ex = [], R = 12; const K = [[-1.0, .10, .05, .05, 9], [-.75, .06, .20, .16, 0], [-.35, 0, .32, .32, 0], [.1, 0, .37, .40, 1], [.5, .08, .33, .38, 1], [.8, .26, .24, .27, 2], [1.0, .48, .18, .19, 3], [1.2, .66, .15, .155, 4], [1.4, .84, .13, .135, 5], [1.55, .98, .13, .14, 6], [1.72, 1.10, .16, .17, 7], [1.9, 1.10, .13, .13, 7], [2.02, 1.08, .06, .07, 7], [2.28, 1.0, .005, .01, 7]];
  K.forEach(([z, y, rx, ry, b], i) => { for (let k = 0; k <= R; k++) { const a = k / R * TAU; p.push(cos(a) * rx, y + sin(a) * ry, z); n.push(cos(a), sin(a), 0); uv.push(k / R, i / K.length); si.push(b, 0, 0, 0); sw.push(1, 0, 0, 0); ex.push(90, 0, 0, 0); if (i < K.length - 1 && k < R) { const q = i * (R + 1) + k; ix.push(q, q + 1, q + R + 1, q + 1, q + R + 2, q + R + 1); } } }); const A = (a, s) => new THREE.Float32BufferAttribute(a, s); g.setAttribute('position', A(p, 3)); g.setAttribute('normal', A(n, 3)); g.setAttribute('aOutN', A(n, 3)); g.setAttribute('uv', A(uv, 2)); g.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(si, 4)); g.setAttribute('skinWeight', A(sw, 4)); g.setAttribute('aX', new THREE.BufferAttribute(new Uint8Array(ex), 4, true)); g.setIndex(ix); return g; }
