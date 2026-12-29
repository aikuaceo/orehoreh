// 검: 하늘에서 떨어지는 봉화검(환두대도: 곧은 날, 고리 자루에 봉황, 날에 당초문과 북두칠성)과 불티 고리의 작은 불검
import { ROW, TAU } from './core.js';
const LIT = /* glsl */`uniform vec3 uLight; float dl(vec3 n){ return dot(n,uLight); }`;

// 환두대도 한 자루: 곧은 외날, 작은 코등이, 고리 자루. 날끝이 원점, 자루가 +Y, 전체 길이 1. part: 0 날 가운데 판(무늬 자리) 1 날 비스듬한 면 2 코등이·덧쇠 3 자루 4 고리·금띠 5 고리 속 봉황
export function swordGeo(T, { fat = 1, seg = 1 } = {}) {
  const pos = [], uv = [], part = []; const tri = (a, b, c, k) => { for (const p of [a, b, c]) { pos.push(p[0], p[1], p[2]); uv.push(p[3] ?? 0, p[4] ?? 0); part.push(k); } }, quad = (a, b, c, d, k) => { tri(a, b, c, k); tri(a, c, d, k); };
  // 날: 가운데가 판판한 팔각 단면. st = [높이, 반 폭, 두께 비율, 옆으로 밀림(외날 끝)]
  const G0 = .650, st = [[0, .001, .05, -.046], [.035, .024, .55, -.030], [.085, .052, 1, -.012], [.13, .066, 1, 0], [.30, .0675, 1, 0], [.48, .0695, 1, 0], [G0, .072, 1, 0]].map(([y, w, t, o]) => [y, w * fat, t, o * fat]);
  for (let i = 0; i < st.length - 1; i++) for (const s of [1, -1]) {
    const L = ([y, w, t, o]) => { const z = .0165 * t * s * Math.sqrt(fat), v = 1 - y / G0; return { e0: [o - w, y, 0, -1, v], p0: [o - w * .56, y, z, 0, v], p1: [o + w * .56, y, z, 1, v], e1: [o + w, y, 0, 1, v] }; }, a = L(st[i]), b = L(st[i + 1]), f = (p, q, r, t, k) => s > 0 ? quad(p, q, r, t, k) : quad(p, t, r, q, k);
    f(a.p0, a.p1, b.p1, b.p0, 0); const m = (p, u) => [p[0], p[1], p[2], u, p[4]]; f(m(a.e0, 1), m(a.p0, 0), m(b.p0, 0), m(b.e0, 1), 1); f(m(a.p1, 0), m(a.e1, 1), m(b.e1, 1), m(b.p1, 0), 1);
  }
  const add = (g, k, M) => { const n = g.index ? g.toNonIndexed() : g.clone(); if (M) n.applyMatrix4(M); const p = n.attributes.position; for (let i = 0; i < p.count; i += 3) { const q = (j) => [p.getX(i + j), p.getY(i + j), p.getZ(i + j), p.getX(i + j) * 8, p.getY(i + j)]; tri(q(0), q(1), q(2), k); } };
  // 코등이: 칼날보다 조금만 넓은 꽃잎 모양 판(환두대도는 코등이가 작다). 위아래로 덧쇠 두 단
  const lathe = (pr, n, k, kz = 1, petal = 0) => { for (let j = 0; j < pr.length - 1; j++) for (let i = 0; i < n; i++) { const P = (q, a) => { const A = a / n * TAU, r = q[0] * (1 + petal * Math.cos(A * 4)); return [Math.cos(A) * r, q[1], Math.sin(A) * r * kz, a / n, q[1]]; }; quad(P(pr[j], i), P(pr[j + 1], i), P(pr[j + 1], i + 1), P(pr[j], i + 1), k); } };
  lathe([[.030, .628], [.079, .630], [.083, .637], [.081, .652], [.030, .655]].map(([r, y]) => [r * fat, y]), 12, 2, .42);                                   // 날 밑을 잡는 덧쇠
  lathe([[.020, .655], [.094, .657], [.106, .664], [.106, .672], [.094, .679], [.020, .681]].map(([r, y]) => [r * fat, y]), 24 * seg, 2, .56, .055);       // 꽃잎 코등이
  lathe([[.018, .681], [.036, .683], [.038, .690], [.034, .702], [.020, .704]], 10, 2, .85);
  // 자루: 검은 가죽에 곧은 금띠 셋
  { const pr = [[.0235, .702], [.0265, .745]], band = (y) => [[.024, y - .008], [.0305, y - .005], [.0305, y + .005], [.024, y + .008]]; lathe([[.0235, .700], [.0270, .752]], 10, 3); lathe(band(.758), 10, 4); lathe([[.0270, .764], [.0270, .802]], 10, 3); lathe(band(.808), 10, 4); lathe([[.0270, .814], [.0245, .846]], 10, 3); lathe([[.020, .840], [.034, .846], [.036, .856], [.026, .866], [.010, .868]], 10, 4); }
  // 뚫린 고리와 그 속의 봉황 머리
  add(new T.TorusGeometry(.066, .0125, 6, 26 * seg), 4, new T.Matrix4().makeTranslation(0, .926, 0));
  { const lf = new T.Shape(); lf.moveTo(-.010, -.060); lf.bezierCurveTo(-.020, -.036, -.022, -.018, -.010, -.004); lf.bezierCurveTo(-.020, -.010, -.034, -.008, -.044, -.018); lf.bezierCurveTo(-.044, .000, -.034, .012, -.022, .015); lf.bezierCurveTo(-.016, .028, -.006, .030, .000, .046); lf.bezierCurveTo(.006, .036, .006, .030, .005, .026); lf.bezierCurveTo(.014, .032, .022, .034, .034, .042); lf.bezierCurveTo(.032, .026, .024, .018, .016, .012); lf.bezierCurveTo(.026, .012, .036, .008, .046, .010); lf.bezierCurveTo(.036, -.006, .022, -.010, .014, -.012); lf.bezierCurveTo(.010, -.030, .008, -.044, .014, -.060); lf.closePath();
    add(new T.ExtrudeGeometry(lf, { depth: .010, bevelEnabled: true, bevelThickness: .004, bevelSize: .003, bevelSegments: 1, curveSegments: 4 * seg }), 5, new T.Matrix4().makeTranslation(0, .926, -.005)); }
  const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); geo.setAttribute('part', new T.Float32BufferAttribute(part, 1)); geo.computeVertexNormals();
  smoothN(T, geo, pos); return geo;
}

// 작은 불검: 길고 가는 버들잎 날, 작은 코등이, 가는 자루, 고리. 날끝이 원점, 자루가 +Y, 길이 1. part 는 큰 칼과 같다
export function dartGeo(T) {
  const pos = [], uv = [], part = []; const tri = (a, b, c, k) => { for (const p of [a, b, c]) { pos.push(p[0], p[1], p[2]); uv.push(p[3] ?? 0, p[4] ?? 0); part.push(k); } }, quad = (a, b, c, d, k) => { tri(a, b, c, k); tri(a, c, d, k); };
  const G0 = .70, st = [[0, .001, .1], [.07, .022, .7], [.17, .040, 1], [.34, .046, 1], [.55, .041, 1], [G0, .046, 1]];
  for (let i = 0; i < st.length - 1; i++) for (const s of [1, -1]) { const L = ([y, w, t]) => { const z = .020 * t * s, v = 1 - y / G0; return { e0: [-w, y, 0, 1, v], p0: [-w * .42, y, z, 0, v], p1: [w * .42, y, z, 0, v], e1: [w, y, 0, 1, v] }; }, a = L(st[i]), b = L(st[i + 1]), f = (p, q, r, t, k) => s > 0 ? quad(p, q, r, t, k) : quad(p, t, r, q, k); f(a.p0, a.p1, b.p1, b.p0, 0); f(a.e0, a.p0, b.p0, b.e0, 1); f(a.p1, a.e1, b.e1, b.p1, 1); }
  const add = (g, k, M) => { const n = g.index ? g.toNonIndexed() : g.clone(); if (M) n.applyMatrix4(M); const p = n.attributes.position; for (let i = 0; i < p.count; i += 3) { const q = (j) => [p.getX(i + j), p.getY(i + j), p.getZ(i + j), 0, 0]; tri(q(0), q(1), q(2), k); } };
  add(new T.CylinderGeometry(.050, .058, .026, 10, 1), 2, new T.Matrix4().makeScale(1, 1, .5).setPosition(0, G0 + .010, 0));
  add(new T.CylinderGeometry(.018, .021, .17, 6, 1, true), 3, new T.Matrix4().makeTranslation(0, .800, 0)); add(new T.TorusGeometry(.032, .012, 5, 10), 4, new T.Matrix4().makeTranslation(0, .920, 0));
  const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); geo.setAttribute('part', new T.Float32BufferAttribute(part, 1)); geo.computeVertexNormals(); smoothN(T, geo, pos); return geo;
}
// 테두리용 고른 법선(같은 자리 점끼리 평균)
function smoothN(T, geo, pos) { const N = geo.attributes.normal, map = new Map(), key = (i) => `${Math.round(pos[i * 3] * 2e3)},${Math.round(pos[i * 3 + 1] * 2e3)},${Math.round(pos[i * 3 + 2] * 2e3)}`; for (let i = 0; i < N.count; i++) { const k = key(i), e = map.get(k) || [0, 0, 0]; e[0] += N.getX(i); e[1] += N.getY(i); e[2] += N.getZ(i); map.set(k, e); } const sn = new Float32Array(N.count * 3); for (let i = 0; i < N.count; i++) { const e = map.get(key(i)), l = Math.hypot(...e) || 1; sn.set([e[0] / l, e[1] / l, e[2] / l], i * 3); } geo.setAttribute('sn', new T.BufferAttribute(sn, 3)); }

export function createSwords(core) {
  const T = core.THREE;
  // ── 봉화검 ──
  const big = swordGeo(T, { seg: 2 }), bu = { uM: { value: new T.Matrix4() }, uHeat: { value: 1 }, uHot: { value: 0 }, uFade: { value: 0 }, uRow: { value: ROW.lava }, uSword: core.U.uSword, uTint: { value: new T.Vector3(1, .16, .14) }, uGrow: { value: 1 } };
  const BV = /* glsl */`uniform mat4 uM; attribute float part; varying vec3 vW,vN,vL; varying vec2 vU; varying float vK; void main(){ vec4 w=uM*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(uM)*normal); vU=uv; vK=part; vL=position; gl_Position=projectionMatrix*viewMatrix*w; }`;
  const CUT = /* glsl */`float cutv(vec3 p){ return nz(p.xy*2.3+.2).r*.55+nz(p.xy*6.+.5).r*.20+(1.-p.y)*.55; }`;   // 위(고리)부터 흩어진다
  const BF = LIT + CUT + /* glsl */`
uniform sampler2D uSword; uniform float uHeat,uHot,uFade,uRow,uGrow; uniform vec3 uTint; varying vec3 vW,vN,vL; varying vec2 vU; varying float vK;
void main(){
  float q=cutv(vL),lim=uFade*1.45; if(uFade>0.&&q<lim) discard; if(1.-vL.y+(q-.6)*.25>uGrow*1.3) discard;
  vec3 n=normalize(vN),V=normalize(cameraPosition-vW); if(dot(n,V)<0.) n=-n; float d=dl(n)*.5+.5,t=st(.40,d)*.5+st(.70,d)*.5,fr=pow(1.-max(dot(n,V),0.),2.); vec3 base=uTint; vec3 c=mix(base*.030+vec3(.006,.004,.008),base*.20,t); vec3 em=vec3(0.); float run=.72+.55*smoothstep(.35,.75,nz(vec2(.13,vL.y*.55+uTime*.22)).r);
  if(vK<1.5){ vec3 s=texture2D(uSword,vec2(vK<.5?vU.x:.5,clamp(vU.y*.93+.01,0.,1.))).rgb; c*=.70+.62*s.b; float low=smoothstep(.62,1.,vU.y);
    if(vK<.5){ float o=st(.70,s.r),ha=clamp(s.r/.72,0.,1.); em+=ramp(.70,uRow)*ha*ha*ha*.85*run*(1.-o); c*=1.-o; em+=mix(ramp(.50,uRow),ramp(.27,uRow),st(.86,s.r))*o*run*1.05; }
    else { float e=vU.x; c*=1.+.8*st(.55,e)*t; float gl=smoothstep(.55,1.,e+(nz(vec2(vL.y*1.7,uTime*.08)).r-.5)*.35); em+=ramp(.62,uRow)*gl*.55*run+ramp(.30,uRow)*st(.93,e)*.95; }
    float cr=1.-smoothstep(.02,.10,nz(vL.xy*vec2(4.4,3.)+.31).g); em+=ramp(.36,uRow)*cr*low*.9+ramp(.62,uRow)*low*low*.55; }
  else if(vK<2.5){ float side=1.-abs(n.y); float ln=st(.34,abs(fract(vU.x*24.)-.5))*side*st(.42,side); c=mix(vec3(.10,.030,.012),vec3(.62,.27,.05),.25+.75*t)*(.55+.6*t); c=mix(c,vec3(.03,.010,.010),ln*.75); em+=ramp(.62,uRow)*fr*.7; }
  else if(vK<3.5){ float b=st(.36,abs(fract(vL.y*64.)-.5)); c=mix(vec3(.040,.016,.014),vec3(.010,.006,.009),b)*(.7+1.1*t); }
  else if(vK<4.5){ c=mix(vec3(.20,.065,.018),vec3(.95,.50,.10),t); em+=ramp(.45,uRow)*fr*.9; }
  else { c=vec3(.05,.01,.008); em+=mix(ramp(.52,uRow),ramp(.26,uRow),st(.52,d))*(.8+.35*run); }
  em+=ramp(.66,uRow)*st(.62,fr)*.55; vec3 o=c+em*uHeat; vec3 hotc=mix(ramp(.42,uRow),ramp(.12,uRow),st(.55,d)); o=mix(o,hotc,clamp(uHot,0.,1.)); if(uFade>0.) o=mix(o,ramp(.12,uRow)*1.2,st(lim+.085,q)<.5?1.:0.);
  gl_FragColor=vec4(o*uBright,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
  const OUTV = (attr, mat) => /* glsl */`${attr} attribute vec3 sn; varying vec3 vL; varying vec4 vI; uniform vec2 uPx; void main(){ ${mat} vec4 p=projectionMatrix*viewMatrix*w; vec2 d=(projectionMatrix*viewMatrix*vec4(normalize(mat3(M)*sn),0.)).xy; d/=max(length(d),1e-5); float k=clamp(15./max(p.w,.1),.6,1.7); p.xy+=d*uPx*k*p.w; vL=position; gl_Position=p; }`;
  const px = { value: new T.Vector2(.0052, .0112) }; bu.uPx = px;
  const bm = core.addMesh(big, core.mat(BV, BF, { opaque: true, uniforms: bu }), 0); bm.name = 'fx:sword';
  const om = core.addMesh(big, core.mat(OUTV('uniform mat4 uM;', 'mat4 M=uM; vec4 w=uM*vec4(position,1.); vI=vec4(0.);'), CUT + /* glsl */`uniform float uFade,uHot,uRow,uGrow; varying vec3 vL; void main(){ float q=cutv(vL); if(uFade>0.&&q<uFade*1.45+.02) discard; if(1.-vL.y+(q-.6)*.25>uGrow*1.3) discard; gl_FragColor=vec4(mix(vec3(.012,.004,.006),ramp(.5,uRow),clamp(uHot,0.,1.)*.8),1.);
  #include <colorspace_fragment>
}`, { opaque: true, side: T.BackSide, uniforms: bu }), 0); om.name = 'fx:swordOutline';
  const mats = new T.Matrix4(), qa = new T.Quaternion(), eu = new T.Euler(), sc = new T.Vector3(), po = new T.Vector3();
  const bigSword = { set({ x, y, z, yaw = 0, tilt = 0, roll = 0, len = 9.6, heat = 1, hot = 0, fade = 0, grow = 1, ramp = 'lava', tint = null, fat = 1 }) { eu.set(tilt, yaw, roll, 'YXZ'); qa.setFromEuler(eu); bu.uM.value.compose(po.set(x, y, z), qa, sc.set(len * fat, len, len * 1.3)); bu.uHeat.value = heat; bu.uHot.value = hot; bu.uFade.value = fade; bu.uGrow.value = grow; bu.uRow.value = ROW[ramp]; if (tint) bu.uTint.value.set(...tint); else bu.uTint.value.set(1, .16, .14); bm.visible = true; om.visible = true; }, hide() { bm.visible = om.visible = false; }, point(h) { po.set(0, h, 0).applyMatrix4(bu.uM.value); return [po.x, po.y, po.z]; } };

  // ── 작은 불검(최대 24자루, CPU 가 자리를 준다). 붓으로 칠한 듯 세 톤, 자루 끝에 붉은 수술 두 가닥 ──
  const MAX = 24, sg = dartGeo(T), inst = (g) => { const ig = new T.InstancedBufferGeometry(); ig.index = g.index; for (const k in g.attributes) ig.setAttribute(k, g.attributes[k]); return ig; }, ig = inst(sg);
  const m0 = new Float32Array(MAX * 16), mA = new T.InstancedInterleavedBuffer(m0, 16, 1), inf = new T.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); mA.setUsage(T.DynamicDrawUsage); inf.setUsage(T.DynamicDrawUsage); const bind = (g) => { for (let i = 0; i < 4; i++) g.setAttribute('m' + i, new T.InterleavedBufferAttribute(mA, 4, i * 4)); g.setAttribute('inf', inf); }; bind(ig);
  const ATT = 'attribute vec4 m0,m1,m2,m3,inf;', WR = 'mat4 M=mat4(m0,m1,m2,m3); vec4 w=M*vec4(position,1.); vI=inf;', SHOW = /* glsl */`float dr=nz(vec2(vL.x*3.+vI.y,vL.y*1.1)).r*.22; if((1.-vL.y)+dr>vI.x*1.32) discard;`;
  const SV = /* glsl */`${ATT} attribute float part; varying vec3 vN,vL,vW; varying vec2 vU; varying vec4 vI; varying float vK; void main(){ ${WR} vN=normalize(mat3(M)*normal); vL=position; vW=w.xyz; vK=part; vU=uv; gl_Position=projectionMatrix*viewMatrix*w; }`;
  const SF = LIT + /* glsl */`varying vec3 vN,vL,vW; varying vec2 vU; varying vec4 vI; varying float vK; void main(){ ${SHOW} vec3 n=normalize(vN),V=normalize(cameraPosition-vW); if(dot(n,V)<0.) n=-n; float d=dl(n)*.5+.5,row=vI.z,hot=vI.w; float nn=nz(vec2(vL.x*2.2+vI.y,vL.y*1.0-uTime*.9)).r;
  vec3 c; if(vK<.5){ float b=st(.50,nn+hot*.35+(1.-vL.y)*.10)*.6+st(.64,nn+hot*.45)*.4; c=mix(ramp(.34,row),ramp(.13,row),b); } else if(vK<1.5){ c=mix(ramp(.58,row),ramp(.40,row),st(.5,d+nn*.4-.15+hot*.3)); c=mix(c,ramp(.70,row),st(.80,vU.x)*(1.-hot)); } else if(vK<3.5) c=mix(ramp(.94,row),ramp(.76,row),st(.55,d)); else c=mix(ramp(.80,row),ramp(.52,row),st(.5,d)); gl_FragColor=vec4(c*uBright,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
  const sm = core.addMesh(ig, core.mat(SV, SF, { opaque: true }), 0); sm.name = 'fx:swords';
  const so = core.addMesh(ig, core.mat(OUTV(ATT, WR), /* glsl */`varying vec3 vL; varying vec4 vI; void main(){ ${SHOW} gl_FragColor=vec4(ramp(1.,vI.z)*.35,1.);
  #include <colorspace_fragment>
}`, { opaque: true, side: T.BackSide, uniforms: { uPx: { value: new T.Vector2(.0020, .0043) } } }), 0); so.name = 'fx:swordsOutline';
  // 수술(붉은 실 두 가닥): 자루 끝에서 물결치며 말린다
  const rb = new T.BufferGeometry(); { const p = [], ix = [], n = 18; for (let k = 0; k < 2; k++) for (let i = 0; i <= n; i++) { p.push(i / n, 0, k, i / n, 1, k); if (i < n) { const a = (k * (n + 1) + i) * 2; ix.push(a, a + 1, a + 3, a, a + 3, a + 2); } } rb.setAttribute('position', new T.Float32BufferAttribute(p, 3)); rb.setIndex(ix); } const ir = inst(rb); bind(ir);
  const rm = core.addMesh(ir, core.mat(/* glsl */`${ATT} varying vec2 vR; varying vec4 vI; void main(){ mat4 M=mat4(m0,m1,m2,m3); vI=inf; if(inf.z>${ROW.thunder}.-.5&&inf.z<${ROW.thunder}.+.5){ HIDE; } float s=position.x,k=position.z*2.-1.,len=length(M[1].xyz); vec3 base=(M*vec4(0.,.955,0.,1.)).xyz,up=normalize(M[1].xyz),sd=normalize(M[0].xyz); vec3 fall=normalize(up*.55+vec3(0.,-1.,0.)*.55+sd*.001); float ph=uTime*5.5+vI.y*17.+k*1.7;
  vec3 p=base+fall*s*len*.68+sd*(sin(s*3.6-ph)*.15*s+k*.22*s*s)*len+up*sin(s*4.4-ph*1.1)*.07*s*len; vec3 e=viewMatrix[0].xyz*0.; vec4 mv=viewMatrix*vec4(p,1.); vec4 m2=viewMatrix*vec4(base+fall*(s+.05)*len*.68+sd*(sin((s+.05)*3.6-ph)*.15*(s+.05)+k*.22*(s+.05)*(s+.05))*len+up*sin((s+.05)*4.4-ph*1.1)*.07*(s+.05)*len,1.); vec2 d=normalize(m2.xy-mv.xy+vec2(1e-4,0.)); mv.xy+=vec2(-d.y,d.x)*(position.y-.5)*len*.062*(1.-s*.70); vR=vec2(s,position.y); gl_Position=projectionMatrix*mv; }`, /* glsl */`varying vec2 vR; varying vec4 vI; void main(){ float a=st(.16,stroke(9.,vec2(vR.x,vR.y))-smoothstep(.55,1.,vR.x)*.6)*step(.35,vI.x)*smoothstep(1.,.85,vR.x); put(mix(ramp(.72,vI.z),ramp(.52,vI.z),st(.55,vR.y)),a,1.); }`), 31); rm.name = 'fx:tassel';
  let used = 0; const UP = new T.Vector3(0, 1, 0), qb = new T.Quaternion();
  const swords = {
    begin() {}, end() {}, reset() { used = 0; },      // 자리 비우기와 올리기는 index.js 가 매 프레임 한 번 한다(여러 기술이 함께 써도 된다)
    // dx,dy,dz = 날끝이 향하는 방향, roll 은 날 넓은 면을 돌리는 값, show 0..1 그려지는 정도, hot 0..1 달궈짐
    put(x, y, z, dx, dy, dz, roll, len, show, seed, ramp, hot) {
      if (used >= MAX) return; const L = Math.hypot(dx, dy, dz) || 1; po.set(-dx / L, -dy / L, -dz / L); qa.setFromUnitVectors(UP, po); qb.setFromAxisAngle(UP, roll); qa.multiply(qb); mats.compose(po.set(x, y, z), qa, sc.set(len, len, len)); mats.toArray(m0, used * 16); inf.array.set([show, seed, ROW[ramp], hot], used * 4); used++;
    },
    flush() { ig.instanceCount = ir.instanceCount = used; sm.visible = so.visible = rm.visible = used > 0; if (used) { mA.clearUpdateRanges(); mA.addUpdateRange(0, used * 16); mA.needsUpdate = true; inf.clearUpdateRanges(); inf.addUpdateRange(0, used * 4); inf.needsUpdate = true; } },
  };
  return { big: bigSword, small: swords };
}
