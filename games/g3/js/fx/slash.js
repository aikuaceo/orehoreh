// 검기: 초승달 모양 그물(면)에 날카로운 앞날, 흐르는 붓결, 흩어지는 꼬리. 그리고 칼끝을 따라가는 자취(trail).
import { Pool, ROW, gridGeo } from './core.js';
// 결(style): 0 먹붓, 1 불, 2 얼음, 3 번개, 4 바람, 5 달(초승 베기)
export const STYLE = { ink: 0, fire: 1, ice: 2, thunder: 3, wind: 4, moon: 5 };
const VS = /* glsl */`
attribute vec4 a0,a1,a2,a3,a4; varying vec2 vUv; flat varying vec4 vP,vQ; varying vec3 vR; varying float vN;
void main(){
  float age=uTime-a0.w,life=a2.z,s=age/life; if(s<0.||s>=1.){ HIDE; }
  float u=position.x,v=position.y,arc=a1.w,R=a2.x*mix(1.,a4.y,1.-pow(1.-s,2.)),ang=(u-.5)*arc; float prof=pow(max(sin(3.14159*pow(u,1.12)),0.),.62);
  float r=mix(R*(1.-a2.y*prof),R,v); vec3 p=vec3(sin(ang)*r,0.,cos(ang)*r); float wd=R*a2.y*prof; p.y+=(v-.4)*a4.w*wd;                       // 바깥 날을 들어 올려(원뿔 모양) 뒤에서 내려다보는 카메라에도 넓게 보인다
 
  p.xy=rot2(a1.y)*p.xy; p.yz=rot2(a1.z)*p.yz; float c=cos(a1.x),q=sin(a1.x); p=vec3(p.x*c+p.z*q,p.y,-p.x*q+p.z*c);
  p+=a0.xyz+vec3(q,0.,c)*a4.x*age; vUv=vec2(u,v); vP=vec4(age,life,a2.w,a3.w); vQ=vec4(a3.x,a3.y,a3.z,abs(arc)*R); vR=vec3(a4.z,a2.y*R,prof); vN=smoothstep(3.6,7.2,length(p-cameraPosition));   // 카메라 바로 앞을 지나는 날은 옅어진다(화면을 덮지 않게)
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
const FS = /* glsl */`
varying vec2 vUv; flat varying vec4 vP,vQ; varying vec3 vR; varying float vN;
void main(){
  float u=vUv.x,v=vUv.y,age=vP.x,life=vP.y,sweep=vP.z,seed=vP.w,row=vQ.x,br=vQ.y,ink=vQ.z,len=vQ.w,style=vR.x,wid=max(vR.y,.05); float la=age-sweep*(u+(1.-v)*(.42-.22*u)); if(la<0.) discard; float lt=clamp(la/(life-sweep*u),0.,1.);
  // 모양: 바깥은 칼날처럼 선 몸통, 안쪽은 드문드문 끌리는 붓결. 몸통 폭은 양 끝으로 뾰족해지고 시간이 가면 날만 남는다
  float y=1.-v,tp=pow(max(sin(3.14159*pow(u,1.25)),0.),1.15),keep=1.-smoothstep(.12,.95,lt); float bw=(.46*keep+.04)*tp+.012; vec3 c=vec3(0.); float a=0.,sol=1.;
  float s=stroke(9.,vec2(u*.55+fract(seed*.37)*.45,v)),s2=stroke(10.,vec2(clamp(u*.84+.08,0.,1.),clamp(y*1.05,0.,1.))),s3=stroke(5.,vec2(clamp(u*.8+.12,0.,1.),v)); float tail=smoothstep(.0,.35,u);
  float white=st(y,bw*mix(.10,.34,lt)+.005),body=st(y,bw*(.86+.50*(s-.4)));
  // 안쪽으로 끌리는 결
  float lth=mix(.44,1.02,smoothstep(.0,.72,lt))+.34*y+(1.-tp)*.25; float ln=st(lth,max(s2,s3*.92))*step(bw*.8,y);
  if(style<.5||style>4.5){                       // 먹붓·달
    // 칼날 쪽은 빛나는 띠, 그 안쪽은 먹 묻은 마른 붓: 안으로 갈수록 갈라져 뒤가 비친다
    vec3 inkc=vec3(.020,.016,.028); float ik=smoothstep(.15,.45,ink),e0=bw*mix(.56,.34,ink),dark=st(e0+(s-.5)*bw*.30,y)*ik,dep=clamp((y-e0)/max(bw-e0,.01),0.,1.); vec3 gold=mix(ramp(.38,row),ramp(.58,row),st(bw*.30,y)); c=mix(gold,inkc,dark); a=body*mix(1.,st(.24+.60*lt+dep*.42,max(s,s3*.9)),dark); c=mix(c,ramp(.10,row),white);
    float lk=step(.22,fract(s3*3.+seed))*ik; vec3 lc=mix(ramp(.46,row),inkc,lk); float l2=st(lth-.16*ink,max(s2,s))*step(bw*.8,y)*step(y,.94); a=max(a,max(ln,l2*ik)*.94*tail); c=mix(lc,c,max(body,white)); }
  else if(style<1.5){                            // 불: 날에서 뒤로 쏠리는 불길
    float x=u*len/(wid*2.7)+y*.55+seed*3.,yy=clamp(y*(.86+.5*nz(vec2(u*1.3+seed,seed)).r)-.01,0.,1.); float h=flip(uFlame,vec2(x,yy),age*40.+seed*32.,1.,1.).g; h=max(h*1.06,(1.-smoothstep(0.,bw*.9+.04,y))*1.02); h=h*(.55+.45*tp+.1)-smoothstep(.25,1.,lt)*(.50+.55*nz(vec2(u*2.+seed,v*.5)).r)*(.5+y)-(1.-tp)*.35; c=fireTone(h,row); a=st(.11,h); float dk=ln*(1.-a)*tail; c=mix(vec3(.026,.010,.012),c,a); a=max(a,dk*.9*ink); }
  else if(style<2.5){                            // 얼음: 금 간 판의 조각마다 밝기가 다르고, 안쪽은 조각 모양대로 깨져 있다
    float pl=texture2D(uCrack,fract(vec2(u*len,y*wid)*.15+seed*.37)).b,ed=smoothstep(.03,.14,fwidth(pl)); float jag=bw*(.50+1.35*pl)*mix(1.,.5,lt)+.015,t=1.-y/max(jag,.02)+(pl-.5)*.5; a=st(y,jag); c=mix(ramp(.90,row),ramp(.68,row),st(.20,t)); c=mix(c,ramp(.50,row)*.95,st(.50,t)); c=mix(c,ramp(.28,row)*.85,st(.86,t)); c=mix(c,ramp(.12,row)*.9,ed*.65*st(y,jag*.9)); float far2=st(.66,pl)*st(y,bw*2.6*(1.-lt*.6))*(1.-a)*tail; c=mix(c,ramp(.55,row),far2); a=max(a,far2*.85); a=max(a,ln*.75*tail); c=mix(ramp(.46,row),c,max(st(y,jag),far2)); a*=1.-smoothstep(.72,1.,lt); }
  else if(style<3.5){                            // 번개: 보랏빛 몸통 안에서 튀는 가지
    float k=floor(age*9.); float body2=st(y,bw*(1.25+.55*(nz(vec2(u*len*.22+k*.37,seed)).r-.5)*2.)); c=mix(ramp(.86,row),ramp(.70,row),st(y,bw*.75)); a=body2*.92; for(int i=0;i<3;i++){ float fi=float(i); float path=bw*(.35+.62*fi)+(nz(vec2(u*len*.30+k*.23+fi*.37,seed+fi*.21)).r-.5)*.42*(.5+fi*.5)*tp+(nz(vec2(u*len*1.1+k*.51,seed+fi*.4)).r-.5)*.12; float w=.030*(1.-lt)*(1.2-fi*.25)*tp; float l=st(abs(y-path),w),o=st(abs(y-path),w*2.4+.008); c=mix(c,ramp(.40,row),o); c=mix(c,ramp(.05,row),l); a=max(a,o); } a*=1.-smoothstep(.55,1.,lt); }
  else {                                         // 바람: 가늘고 긴 흰 결 여러 가닥
    float fl=st(lth*.86,s)*step(y,.62),b=max(ln,fl); float t=st(.5,s*.6+v*.45); c=mix(ramp(.74,row),ramp(.18,row),t*(.45+.55*ln)); a=max(ln*.88,fl*(.20+.34*st(.60,s2)));   /* 바람의 몸통은 비친다: 크게 퍼진 바람이 땅을 흰 판으로 덮지 않게 */ float lk=st(.80,s3)*ink; c=mix(c,vec3(.03,.05,.055),lk*st(.38,y)); }
  // 날: 가늘고 새하얀 선. 마지막까지 남아 끊어진다
  float brk=smoothstep(.42,1.,lt),ew=(.048*(1.-lt)+.010)*tp+.004,edge=st(y,ew)*st(brk*1.05-.05,nz(vec2(u*1.7+seed,.31+seed)).r*.75+s*.30); c=mix(c,ramp(style<1.5&&style>.5?.06:.02,row),edge*step(.02,tp)); a=max(a,edge*step(.02,tp)); if(style>4.5||style<.5) a=max(a,white*step(.02,tp)*st(brk*1.05-.05,nz(vec2(u*1.7+seed,.31+seed)).r*.75+s*.30));
  put(c*br*uBright,a*vN,sol);
}`;
// ── 칼 자취: 뿌리·끝 두 점을 촘촘히 이어 붙인 띠. 모든 자취가 한 도형을 나눠 쓴다 ──
const TV = /* glsl */`
attribute vec4 b0; attribute vec2 b1; varying vec2 vUv; varying vec3 vP; uniform vec4 uRows;
void main(){ float age=uTime-b0.w; vUv=vec2(b1.x,age); vP=vec3(b1.y,0.,0.); gl_Position=projectionMatrix*viewMatrix*vec4(b0.xyz,1.); }`;
const TF = /* glsl */`
varying vec2 vUv; varying vec3 vP;
void main(){ float code=vP.x; if(code<0.) discard; float row=floor(code/8.),ink=fract(code/8.)*8./7.,v=vUv.x,k=clamp(vUv.y/.24,0.,1.);
  float s=stroke(9.,vec2(clamp(.12+k*.8,0.,1.),v)),s2=stroke(5.,vec2(clamp(.1+k*.8,0.,1.),v)); float ik=smoothstep(.15,.45,ink),y=1.-v,bw=mix(.62,.10,smoothstep(.1,1.,k)); float gold=st(y,bw*.52+(s-.5)*.10),white=st(y,(.085*(1.-k)+.012)); float dry=st(mix(.10,1.0,k)+y*.30,max(s,s2*.9)); vec3 c=mix(vec3(.020,.016,.028),mix(ramp(.56,row),ramp(.34,row),st(y,bw*.30)),max(gold,1.-ik)); float a=max(gold*st(k*.9,s+.35),dry*st(y,.96)); c=mix(c,ramp(.06,row),white); a=max(a,white*(1.-smoothstep(.7,1.,k))); put(c*uBright,a,1.); }`;

const STY = { fire: 'fire', ember: 'fire', lava: 'fire', inkfire: 'fire', ice: 'ice', frost: 'ice', thunder: 'thunder', violet: 'thunder', jade: 'wind', wind: 'wind', moon: 'moon' };
export function createSlashes(core) {
  const T = core.THREE, P = new Pool(core, { geo: gridGeo(T, 56, 5), mat: core.mat(VS, FS), max: 48, vecs: 5, order: 30, name: 'slash' });
  // arc 의 부호가 휘두르는 방향, tilt=앞뒤 축으로 기울임(라디안), pitch=위아래 기울임, ink=먹 몸통 비율
  function slash(o) {
    const t0 = core.time + (o.delay || 0), life = o.life ?? .42, i = P.alloc(t0 + life, o.owner || 0), A = P.arr;
    A[i] = o.x; A[i + 1] = o.y ?? 1.1; A[i + 2] = o.z; A[i + 3] = t0; A[i + 4] = o.dir || 0; A[i + 5] = o.tilt || 0; A[i + 6] = o.pitch || 0; A[i + 7] = o.arc ?? 2.6; A[i + 8] = o.radius ?? 2.4; A[i + 9] = Math.min(.8, (o.width ?? .42) * 1.12); A[i + 10] = life; A[i + 11] = o.sweep ?? .09;
    A[i + 12] = ROW[o.ramp || 'fire']; A[i + 13] = o.bright ?? 1; A[i + 14] = o.ink ?? .8; A[i + 15] = o.seed ?? core.rnd() * 9; A[i + 16] = o.speed || 0; A[i + 17] = o.grow ?? 1.12; A[i + 18] = STYLE[o.style || STY[o.ramp] || 'ink']; A[i + 19] = o.flare ?? .95; return i;
  }
  // 자취
  const N = 512, g = new T.BufferGeometry(), b0 = new T.BufferAttribute(new Float32Array(N * 2 * 4), 4), b1 = new T.BufferAttribute(new Float32Array(N * 2 * 2), 2); b0.setUsage(T.DynamicDrawUsage); b1.setUsage(T.DynamicDrawUsage);
  g.setAttribute('b0', b0); g.setAttribute('b1', b1); g.setAttribute('position', new T.BufferAttribute(new Float32Array(N * 2 * 3), 3)); const ix = new Uint16Array((N - 1) * 6); for (let i = 0; i < N - 1; i++) ix.set([i * 2, i * 2 + 1, i * 2 + 3, i * 2, i * 2 + 3, i * 2 + 2], i * 6); g.setIndex(new T.BufferAttribute(ix, 1)); g.setDrawRange(0, 0);
  const tm = core.addMesh(g, core.mat(TV, TF, { uniforms: { uRows: { value: new T.Vector4() } } }), 31); tm.name = 'fx:trail'; const trails = new Set(), LIFE = .26;
  const cr = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
  // object3d 의 로컬 두 점(base, tip)을 따라 띠를 남긴다. on(false) 로 끊는다
  function trail(obj, { base = [0, 0, 0], tip = [0, 1.2, 0], ramp = 'steel', ink = .8, bright = 1 } = {}) {
    const t = { obj, base: new T.Vector3(...base), tip: new T.Vector3(...tip), ramp, ink, bright, pts: [], active: true, on(v) { t.active = v; if (v) t.pts.push(null); }, set(o) { Object.assign(t, o); }, dispose() { trails.delete(t); } }; trails.add(t); return t;
  }
  const va = new T.Vector3(), vb = new T.Vector3();
  function update() {
    let n = 0; const A = b0.array, B = b1.array, now = core.time;
    const push = (x, y, z, x2, y2, z2, t, code) => { if (n >= N) return; let o = n * 8; A[o] = x; A[o + 1] = y; A[o + 2] = z; A[o + 3] = t; A[o + 4] = x2; A[o + 5] = y2; A[o + 6] = z2; A[o + 7] = t; o = n * 4; B[o] = 0; B[o + 1] = code; B[o + 2] = 1; B[o + 3] = code; n++; };
    for (const t of trails) {
      if (t.active) { t.obj.updateWorldMatrix(true, false); va.copy(t.base).applyMatrix4(t.obj.matrixWorld); vb.copy(t.tip).applyMatrix4(t.obj.matrixWorld); const l = t.pts[t.pts.length - 1]; if (!l || Math.hypot(l[3] - vb.x, l[4] - vb.y, l[5] - vb.z) > .02) t.pts.push([va.x, va.y, va.z, vb.x, vb.y, vb.z, now]); }
      while (t.pts.length && (!t.pts[0] || now - t.pts[0][6] > LIFE)) t.pts.shift();
      const p = t.pts, code = ROW[t.ramp] * 8 + Math.round(t.ink * 7); if (p.length < 2) continue; let first = true;
      for (let i = 0; i < p.length - 1; i++) {
        if (!p[i] || !p[i + 1]) { first = true; continue; } const a = p[i - 1] || p[i], b = p[i], c = p[i + 1], d = p[i + 2] || c, seg = Math.min(8, 1 + Math.ceil(Math.hypot(c[3] - b[3], c[4] - b[4], c[5] - b[5]) / .16));
        if (first) { push(b[0], b[1], b[2], b[3], b[4], b[5], b[6], -1); first = false; }
        for (let k = 0; k <= seg; k++) { const f = k / seg, m = (j) => cr(a[j], b[j], c[j], d[j], f); push(m(0), m(1), m(2), m(3), m(4), m(5), b[6] + (c[6] - b[6]) * f, code); }
      }
      const e = p[p.length - 1]; if (e) push(e[0], e[1], e[2], e[3], e[4], e[5], e[6], -1);
    }
    g.setDrawRange(0, Math.max(0, (n - 1) * 6)); tm.visible = n > 1; if (n) { b0.clearUpdateRanges(); b0.addUpdateRange(0, n * 8); b0.needsUpdate = true; b1.clearUpdateRanges(); b1.addUpdateRange(0, n * 4); b1.needsUpdate = true; }
  }
  return { slash, trail, update, pool: P };
}
