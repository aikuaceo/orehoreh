// 무인의 발질이 남기는 것: 발끝을 따라가는 굵은 붓 자국, 맞는 자리의 만화 같은 터짐, 손발에 감기는 신의 불꽃, 발먼지.
//   const K=createKicks(k,{scene}); K.attach(actor)                    배우(발·손 자리를 읽는다)
//   K.draw(on,{ramp,ink,k}) 붓을 대고 뗀다   K.punch({x,y,z,dir,big,ramp})  터짐   K.aura(신|null,세기)   매 프레임 K.update(dt,camera)
// 모든 것이 효과 시계(core.time)로 움직이므로 멈칫·느린 화면이 저절로 맞는다.
import { Pool, ROW, gridGeo } from './core.js';
import { spiritFlame, spiritUniforms } from './spirits/core.js';

// ── 붓 자국: 화면을 보고 눕는 띠. 가운데는 흰빛, 둘레는 빛깔, 바깥은 먹. 나이를 먹으면 마른 붓처럼 갈라진다 ──
const SV = /* glsl */`
attribute vec3 aT; attribute vec4 aS; attribute vec4 aW; varying vec4 vS; varying vec4 vW;      // aS: 옆(±1), 따라(0~1), 태어난 시각, 굵기  aW: 색 줄, 먹, 씨앗, 길이(m)
void main(){ vec3 p=position,V=cameraPosition-p; float ds=length(V); vec3 sd=cross(aT,V); float l=length(sd); sd=l>1e-5?sd/l:vec3(0.,1.,0.); sd=normalize(sd+vec3(0.,.35*sign(sd.y+.001),0.)); float age=uTime-aS.z; p+=sd*aS.x*aS.w*.5*(1.+.35*smoothstep(0.,.3,age)); p.y=max(p.y,groundY(p.xz)+.04); vS=vec4(aS.x,aS.y,age,aS.w); vW=aW; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`;
const SF = /* glsl */`
uniform float uLife; varying vec4 vS; varying vec4 vW;
void main(){ float k=clamp(vS.z/uLife,0.,1.),s=vS.y,sg=vW.w<0.?-1.:1.,len=abs(vW.w),y=vS.x*sg,row=floor(vW.x+.5),ink=vW.y,seed=vW.z; if(vS.w<.004) discard;     // y: +1 바깥(몸에서 먼 쪽) … -1 안쪽
  // 붓털 결: 획을 따라 길게, 옆으로는 촘촘하게
  float br=smoothstep(.30,.70,nz(vec2(s*len*.05+seed*3.,y*.62+seed*7.)).r*.62+nz(vec2(s*len*.12+seed,y*1.35+seed*2.)).g*.38),wb=nz(vec2(s*len*.42-uTime*.9+seed,y*.3+seed*2.)).r-.5;
  float inn=smoothstep(.62,-1.,y),dry=inn*.86+k*1.05+smoothstep(.36,0.,s)*.60-.30; if(br<dry) discard;
  float rim=.74+wb*.36,bod=st(y,rim),out_=st(y,rim+.05+.17*ink*(.4+br))*(1.-bod); if(bod+out_<.02) discard;
  vec3 inkc=vec3(.016,.022,.050); float tone=br*.50+(1.-inn)*.50-k*.30;
  vec3 c=mix(ramp(.93,row),ramp(.72,row),st(.30,tone)); c=mix(c,ramp(.55,row),st(.52,tone)); c=mix(c,ramp(.36,row),st(.76,tone)); c=mix(c,inkc,st(br,.10+.34*inn+dry*.35)*ink);
  float cw=mix(.12,.0,smoothstep(.05,.60,k))*smoothstep(.05,.5,s)*(.35+br); c=mix(c,ramp(.07,row),st(abs(y-.44-wb*.22),cw)); c=mix(c,inkc,out_);
  float a=max(bod,out_*ink)*(1.-smoothstep(.80,1.,k)); put(c*uBright,a,1.); }`;

// ── 맞는 순간: 들쭉날쭉한 별 모양 터짐(먹 테두리 + 흰 속), 끊어진 붓 고리, 바깥으로 튀는 쐐기 줄 ──
const PV = /* glsl */`
attribute vec4 a0,a1,a2; varying vec2 vP; flat varying vec4 vA,vB;
void main(){ float age=uTime-a0.w,u=age/a1.y; if(u<0.||u>=1.){ HIDE; } vec4 mv=viewMatrix*vec4(a0.xyz,1.); vec2 c=position.xy*2.-1.; vP=c; float pop=u<.10?mix(.45,1.12,u/.10):mix(1.12,1.,smoothstep(.10,.28,u)); float nr=mix(.42,1.,smoothstep(3.5,10.,-mv.z)); mv.xy+=rot2(a1.z)*(c*a1.x*nr*pop*.86*vec2(1.,a2.w)); mv.z+=a1.x*.30*nr; vA=vec4(u,age,a2.x,a1.w); vB=vec4(a2.y,a2.z,0.,0.); gl_Position=projectionMatrix*mv; }`;
const PF = /* glsl */`
varying vec2 vP; flat varying vec4 vA,vB;
float spk(float an,float n,float seed,float lo){ float x=an*n+seed*7.,f=fract(x),i=floor(x),h0=h11(i+seed*31.),h1=h11(mod(i+1.,n)+floor(seed*7.)+seed*31.); float L=lo+(1.-lo)*(.12+.88*h0*h0+.10*h1),c=.5+(h1-.5)*.34; float t=f<c?(c-f)/c:(f-c)/(1.-c); return mix(L,lo*.86,pow(t,.46)); }
void main(){ float u=vA.x,row=vA.z,seed=vA.w,big=vB.x,ink=vB.y,d=length(vP),an=atan(vP.y,vP.x)/6.28318+.5; if(d>1.) discard; vec3 c=vec3(0.); float a=0.;
  float n=nz(vP*.6+seed).r,k=smoothstep(.34,1.,u); float ed=smoothstep(.30,.95,u);
  // 바깥 쐐기 줄
  float N=big>.5?16.:11.,x=an*N+seed*5.,i=floor(x),h=h11(i*1.7+seed*17.),f=abs(fract(x)-.5)*2.; float r0=mix(.50,.86,smoothstep(0.,.8,u))+h*.08,r1=mix(.72,1.,smoothstep(0.,.35,u))*(.80+.20*h); float w=.17*(1.-u)*step(.52,h)*smoothstep(r1,r0-.10,d); float ray=st(f,w)*step(r0,d)*step(d,r1); c=mix(c,ramp(.10,row),ray); a=max(a,ray*.95);
  // 붓 고리
  float rr=mix(.30,.92,1.-pow(1.-u,3.)),rw=.11*(1.-u*.75),q=(d-rr)/rw*.5+.5; float rg=q>0.&&q<1.?st(.30+.8*u,stroke(3.,vec2(fract(an+seed),q)))*step(.5,big)*step(.42,nz(vec2(an*2.6+seed*5.,seed)).r):0.; c=mix(c,mix(ramp(.60,row),ramp(.28,row),st(.45,q)),rg); a=max(a,rg*.95);
  // 별 터짐: 먹 → 빛깔 → 흰 속
  float R=spk(an,big>.5?15.:10.,seed,.30)*.86*mix(1.,.62,k); float o=st(d,R*1.06+.014)*step(n*.9,1.-ed*1.1)*ink*.8,m=st(d,R*.98)*step(n*.95,1.-ed*1.15),z=st(d,R*mix(.72,.10,smoothstep(.10,.50,u)));
  c=mix(c,vec3(.016,.016,.030),o); a=max(a,o); c=mix(c,ramp(.42,row),m); a=max(a,m); z*=step(u,.62); c=mix(c,ramp(.06,row),z); a=max(a,z); put(c*uBright,a,1.); }`;

const cr = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);

export const AURA = { none: ['#e4f4ff', '#74bffc', '#2b7fee'], tiger: ['#e4f4ff', '#74bffc', '#2b7fee'], dragon: ['#fffbe0', '#5ff0cf', '#0f8f86'], bird: ['#fff4c0', '#ff9a34', '#e8321a'], turtle: ['#ffffff', '#8fb8ff', '#2f55c8'] };
export const STROKE = { none: 'kick', tiger: 'kick', dragon: 'dragon', bird: 'bird', turtle: 'turtle' };

export function createKicks(k, { scene = null } = {}) {
  const core = k.core, T = core.THREE, R = core.rnd, LIFE = .34, row = (r) => ROW[r] ?? ROW.ice;
  // ── 띠 그물 하나를 모든 붓 자국이 나눠 쓴다
  const N = 720, geo = new T.BufferGeometry(), mk = (n) => { const a = new T.BufferAttribute(new Float32Array(N * 2 * n), n); a.setUsage(T.DynamicDrawUsage); return a; }, aP = mk(3), aT = mk(3), aS = mk(4), aW = mk(4);
  geo.setAttribute('position', aP); geo.setAttribute('aT', aT); geo.setAttribute('aS', aS); geo.setAttribute('aW', aW); const ix = new Uint16Array((N - 1) * 6); for (let i = 0; i < N - 1; i++) ix.set([i * 2, i * 2 + 1, i * 2 + 3, i * 2, i * 2 + 3, i * 2 + 2], i * 6); geo.setIndex(new T.BufferAttribute(ix, 1)); geo.setDrawRange(0, 0);
  const mesh = core.addMesh(geo, core.mat(SV, SF, { gap: .55, uniforms: { uLife: { value: LIFE } } }), 32); mesh.name = 'fx:kick';
  const punchP = new Pool(core, { geo: gridGeo(T, 1, 1), mat: core.mat(PV, PF), max: 40, vecs: 3, order: 36, name: 'punch' });

  // ── 발과 손의 자리 ──
  const m4 = new T.Matrix4(), v = new T.Vector3(), q4 = new T.Quaternion(); let actor = null;
  const J = { footR: ['foot_r', 'ball_r'], footL: ['foot_l', 'ball_l'], handR: ['hand_r', 'middle_01_r'], handL: ['hand_l', 'middle_01_l'] };
  /** 마디 끝의 세계 자리. 소켓이 있으면 소켓, 없으면 뼈에서 */
  function at(name, out) {
    const a = actor; if (!a) return null; const g = a.group; g.updateWorldMatrix(true, false); const X = a.pose, I = a.rig?.idx;
    if (X && I && I[J[name][0]] !== undefined) { const i = I[J[name][0]], j = I[J[name][1]] ?? i, P = X.P, f = name[0] === 'f' ? 1.55 : 1.1; out.set(P[i * 3] + (P[j * 3] - P[i * 3]) * f, P[i * 3 + 1] + (P[j * 3 + 1] - P[i * 3 + 1]) * f, P[i * 3 + 2] + (P[j * 3 + 2] - P[i * 3 + 2]) * f).applyMatrix4(g.matrixWorld); return out; }
    const s = a.socket?.[name]; if (!s) return null; s.updateWorldMatrix(true, false); return out.setFromMatrixPosition(s.matrixWorld);
  }
  const bones = new Map();
  function boneM(A) { const X = actor?.pose, I = actor?.rig?.idx; let M = bones.get(A.bone); if (!M) bones.set(A.bone, M = new T.Matrix4()); if (!X || !I || I[A.bone] === undefined) return M; const i = I[A.bone]; q4.set(X.Q[i * 4], X.Q[i * 4 + 1], X.Q[i * 4 + 2], X.Q[i * 4 + 3]); v.set(X.P[i * 3], X.P[i * 3 + 1], X.P[i * 3 + 2]); m4.makeRotationFromQuaternion(q4).setPosition(v); return M.multiplyMatrices(actor.group.matrixWorld, m4); }

  // ── 붓 자국 ──
  const cam = k.camera || null, side = new T.Vector3(), tv = new T.Vector3(), vv = new T.Vector3();
  /** 획의 어느 옆이 바깥(몸에서 먼 쪽)인가 */
  const outer = (p, bx, by, bz) => { const m = p.length >> 1, a = p[Math.max(0, m - 1)], b = p[m], c = p[Math.min(p.length - 1, m + 1)]; tv.set(c[0] - a[0], c[1] - a[1], c[2] - a[2]); if (cam) vv.set(cam.position.x - b[0], cam.position.y - b[1], cam.position.z - b[2]); else vv.set(0, 1, 0); side.crossVectors(tv, vv); return side.x * (b[0] - bx) + side.y * (b[1] - by - .9) + side.z * (b[2] - bz) < 0 ? -1 : 1; };
  const limbs = ['footR', 'footL'].map((n, i) => ({ n, i, pts: [], last: new T.Vector3(), has: false, sp: 0, seed: R(), run: 0 })); const pen = { on: false, ramp: 'kick', ink: 1, k: 1, until: 0, min: 3.2 };
  const frozen = [];                                                                                         // 다 그은 자국(붓을 뗀 것)
  function sample(dt) {
    if (!actor || dt <= 0) return; const now = core.time, on = pen.on || now < pen.until, base = actor.group.matrixWorld.elements, bx = base[12], by = base[13], bz = base[14];
    let top = 0; for (const L of limbs) top = Math.max(top, L.sp);
    for (const L of limbs) {
      if (!at(L.n, v)) continue; const rx = v.x - bx, ry = v.y - by, rz = v.z - bz; if (!L.has) { L.last.set(rx, ry, rz); L.has = true; continue; }
      const jump = Math.hypot(rx - L.last.x, ry - L.last.y, rz - L.last.z), sp = jump / Math.max(dt, 1e-3); L.last.set(rx, ry, rz); if (jump > .45 + 40 * dt) { L.pts = []; L.run = 0; L.sp = 0; continue; } L.sp += (sp - L.sp) * .6; const high = ry > .16 || L.sp > 7;
      if (on && L.sp > pen.min && high && L.sp > top * .55) { if (!L.run) { if (L.pts.length > 2) frozen.push({ pts: L.pts, ramp: L.ramp, ink: L.ink, seed: L.seed, sg: L.sg || 1 }); L.pts = []; L.seed = R(); L.ramp = pen.ramp; L.ink = pen.ink; } L.run = .07; L.pts.push([v.x, v.y, v.z, now, Math.min(1, (L.sp - pen.min) / 7) * pen.k]); }
      else if (L.run > 0) { L.run -= dt; if (L.run > 0 && on) L.pts.push([v.x, v.y, v.z, now, .15 * pen.k]); else L.run = 0; }
      if (L.pts.length > 60) L.pts.shift();
    }
  }
  function build() {
    let n = 0; const base0 = actor ? actor.group.matrixWorld.elements : [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1], A = aP.array, B = aT.array, C = aS.array, D = aW.array, now = core.time; for (let i = frozen.length; i--;) { const p = frozen[i].pts; if (now - p[p.length - 1][3] > LIFE) frozen.splice(i, 1); }
    const put = (x, y, z, tx, ty, tz, s, t, w, rw, ink, seed, len) => { if (n >= N) return; for (const e of [0, 1]) { const o = n * 2 + e; A[o * 3] = x; A[o * 3 + 1] = y; A[o * 3 + 2] = z; B[o * 3] = tx; B[o * 3 + 1] = ty; B[o * 3 + 2] = tz; C[o * 4] = e ? 1 : -1; C[o * 4 + 1] = s; C[o * 4 + 2] = t; C[o * 4 + 3] = w; D[o * 4] = rw; D[o * 4 + 1] = ink; D[o * 4 + 2] = seed; D[o * 4 + 3] = len; } n++; };
    for (const L of [...frozen, ...limbs]) {
      const p = L.pts; while (p.length && now - p[0][3] > LIFE) p.shift(); if (p.length < 3) continue; let len = 0; const S = [0]; for (let i = 1; i < p.length; i++) { len += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1], p[i][2] - p[i - 1][2]); S.push(len); } if (len < .25) continue; if (L.n) L.sg = outer(p, base0[12], base0[13], base0[14]); len *= 1; const sgl = (L.sg || 1) * len; const rw = row(L.ramp || pen.ramp), W = Math.min(1, .35 + len * .22);
      let first = true; for (let i = 0; i < p.length - 1; i++) {
        const a = p[i - 1] || p[i], b = p[i], c = p[i + 1], d = p[i + 2] || c, seg = Math.min(9, 1 + Math.ceil((S[i + 1] - S[i]) / .12));
        for (let j = i ? 1 : 0; j <= seg; j++) { const f = j / seg, x = cr(a[0], b[0], c[0], d[0], f), y = cr(a[1], b[1], c[1], d[1], f), z = cr(a[2], b[2], c[2], d[2], f), g = Math.min(1, f + .05), e = Math.max(0, f - .05), tx = cr(a[0], b[0], c[0], d[0], g) - cr(a[0], b[0], c[0], d[0], e), ty = cr(a[1], b[1], c[1], d[1], g) - cr(a[1], b[1], c[1], d[1], e), tz = cr(a[2], b[2], c[2], d[2], g) - cr(a[2], b[2], c[2], d[2], e);
          const s = (S[i] + (S[i + 1] - S[i]) * f) / len, pr = Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(s, .82))), .55), w = (b[4] + (c[4] - b[4]) * f) * (.12 + .88 * pr) * .66 * W; if (first) { put(x, y, z, tx, ty, tz, s, b[3], 0, rw, L.ink ?? 1, L.seed, sgl); first = false; } put(x, y, z, tx, ty, tz, s, b[3] + (c[3] - b[3]) * f, w, rw, L.ink ?? 1, L.seed, sgl); if (i === p.length - 2 && j === seg) put(x, y, z, tx, ty, tz, s, c[3], 0, rw, L.ink ?? 1, L.seed, sgl); }
      }
    }
    geo.setDrawRange(0, Math.max(0, (n - 1) * 6)); mesh.visible = n > 1; if (n) for (const [a, s] of [[aP, 3], [aT, 3], [aS, 4], [aW, 4]]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 2 * s); a.needsUpdate = true; }
  }

  // ── 손발에 감기는 불꽃 ──
  const anchors = []; for (const s of ['r', 'l']) { const e = s === 'r' ? -1 : 1; for (const [p, n, w, l] of [[[0, .02, .02], [e * .5, .8, -.2], .21, .40], [[0, .06, .05], [e * -.6, .7, .2], .18, .33], [[0, -.03, .02], [e * .9, .2, .1], .17, .34]]) anchors.push({ bone: 'hand_' + s, p, n, s: w, l }); for (const [p, n, w, l] of [[[0, .02, .10], [e * .5, .8, -.1], .22, .34], [[0, .07, -.02], [e * .9, .5, -.3], .20, .32], [[0, .02, .02], [e * -.8, .6, -.4], .18, .30]]) anchors.push({ bone: 'foot_' + s, p, n, s: w, l }); }
  const own = spiritUniforms({}); let fire = null; const au = { kind: null, want: 0, k: 0, t: 0, base: 0 };
  try { fire = spiritFlame({ anchors, own, rows: 9, rise: 1.3, push: 1.0, turb: .5, order: 33, core: AURA.none[0], mid: AURA.none[1], edge: AURA.none[2] }); fire.mesh.visible = false; core.group.add(fire.mesh); } catch (e) { console.warn('손발 불꽃을 만들지 못했습니다', e?.message); }
  function paint(kind) { if (!fire) return; const c = AURA[kind] || AURA.none, u = fire.mat.uniforms; const hot = kind === 'dragon' || kind === 'bird'; u.uCore.value.set(c[0]).multiplyScalar(hot ? 1.35 : 1.08); u.uMidC.value.set(c[1]).multiplyScalar(hot ? 1.15 : 1.02); /* 푸른 불꽃은 그림처럼 파랗게 남는다(하얗게 타지 않는다) */ u.uEdgeC.value.set(c[2]); }

  const K = {
    get actor() { return actor; }, pen, limbs, at,
    attach(a) { if (a === actor) return; actor = a; for (const L of limbs) { L.has = false; L.pts = []; } fire?.reset();
      // 빛 속에서도 몸이 읽히도록 주인공의 먹 테두리만 1.3 배로
      a?.group?.traverse?.((o) => { for (const m of [].concat(o.material || [])) if (m.name === 'toonOutline' && m.uniforms?.uW && !m.userData.heroLine) { m.userData.heroLine = m.uniforms.uW.value; m.uniforms.uW.value *= 1.3; } }); },
    /** 붓을 댄다/뗀다. dur 을 주면 그만큼만. ramp 을 안 주면 지금 감긴 신의 빛깔 */
    draw(on = true, { ramp = null, ink = 1, k: kk = 1, dur = 0, min = 3.2 } = {}) { pen.on = !!on && !dur; pen.until = on && dur ? core.time + dur : on ? pen.until : 0; pen.ramp = ramp || STROKE[au.kind || 'none'] || 'kick'; pen.ink = ink; pen.k = kk; pen.min = min; },
    /** 만화 같은 터짐 */
    punch({ x, y = 1.1, z, big = false, ramp = null, size = null, life = null, rot = null, ink = 1, sq = 1, delay = 0, owner = 0 }) { const t0 = core.time + delay, L = life ?? (big ? .34 : .22), i = punchP.alloc(t0 + L, owner), A = punchP.arr; A.set([x, y, z, t0, size ?? (big ? 1.30 : .80), L, rot ?? R() * 6.28, R(), row(ramp || STROKE[au.kind || 'none'] || 'kick'), big ? 1 : 0, ink, sq], i); return i; },
    /** 손발의 불꽃. kind 신 이름 또는 null, dur 초 */
    aura(kind, dur = 6, base = null) { if (kind && kind !== au.kind) { paint(kind); } au.kind = kind || null; au.t = kind ? dur : 0; if (base !== null) au.base = base; if (!kind) paint('none'); },
    get kind() { return au.kind; }, set base(v2) { au.base = v2; },
    update(dt) { if (actor) { sample(dt); } build(); if (au.t > 0 && (au.t -= dt) <= 0) { au.kind = null; paint('none'); } au.want = au.kind ? Math.min(1, .55 + au.t * .25) : au.base; au.k += (au.want - au.k) * (1 - Math.exp(-dt * 7)); if (fire) { fire.amount = au.k; if (actor?.pose && au.k > .03) { actor.group.updateWorldMatrix(true, false); fire.count = core.low ? 8 : fire.n; fire.update(dt, boneM, 1); fire.mesh.visible = actor.group.visible !== false; } else fire.mesh.visible = false; } },
    clear() { for (const L of limbs) { L.pts = []; L.has = false; } frozen.length = 0; geo.setDrawRange(0, 0); mesh.visible = false; pen.on = false; pen.until = 0; au.kind = null; au.t = 0; au.k = 0; if (fire) fire.mesh.visible = false; },
    dispose() { geo.dispose(); mesh.material.dispose(); if (fire) { fire.mesh.removeFromParent(); fire.dispose(); } actor = null; },
  };
  return K;
}
