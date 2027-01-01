// 날씨: 카메라 둘레 상자 안에서 되풀이되는 입자(CPU 일 없음, 그리기 한 번). rain snow blizzard dust ember ash petal leaf none
// 한 그물 안에 세 가지가 섞인다: 0 낱알·빗줄기, 1 땅에 튀는 물방울 왕관, 2 바람결(마른 붓 획)
import { ROW } from './core.js';
const DEF = {
  rain:     { n: 620, splash: 170, wind: 0, box: [30, 14, 26], v: [3.2, -25, 1.0], size: [.040, 1.75], cell: 1, ramp: 'rain', solid: .55, a: .62, line: 1 },
  snow:     { n: 420, splash: 0, wind: 0, box: [30, 12, 26], v: [1.1, -1.7, .4], size: [.085, .085], cell: 0, ramp: 'snow', solid: .95, a: .95, sway: .6 },
  blizzard: { n: 640, splash: 0, wind: 26, box: [32, 11, 26], v: [13, -3.4, 3], size: [.075, .36], cell: 0, ramp: 'snow', solid: .9, a: .9, sway: .5, line: 1 },
  dust:     { n: 150, splash: 0, wind: 16, box: [30, 7, 24], v: [4.2, .10, .8], size: [.05, .05], cell: 0, ramp: 'dust', solid: .7, a: .7, sway: .8 },
  ember:    { n: 170, splash: 0, wind: 0, box: [28, 11, 24], v: [.9, 1.3, .3], size: [.07, .07], cell: 2, ramp: 'ember', solid: .3, a: 1, sway: .9, bright: 1.6, glow: 1 },
  ash:      { n: 240, splash: 0, wind: 0, box: [30, 12, 26], v: [.8, -.8, .3], size: [.09, .09], cell: 2, ramp: 'smoke', solid: .9, a: .8, sway: .9 },
  fog:      { n: 16, splash: 0, wind: 6, box: [44, 3, 32], v: [.55, 0, .2], size: [12, 2.6], cell: 0, ramp: 'wind', solid: .85, a: .42, sway: 1.2, mist: 1 },
  petal:    { n: 130, splash: 0, wind: 2, box: [30, 10, 26], v: [1.5, -1.0, .5], size: [.17, .17], cell: 7, ramp: 'petal', solid: 1, a: 1, sway: 1.1, spin: 1 },
  leaf:     { n: 90, splash: 0, wind: 5, box: [30, 10, 26], v: [2.2, -1.2, .6], size: [.2, .2], cell: 6, ramp: 'leafdry', solid: 1, a: 1, sway: 1.2, spin: 1 },
};
const VS = /* glsl */`
attribute float seed; uniform vec3 uBox,uVel,uCen; uniform vec4 uSz,uMix; uniform float uCell,uAmt,uT; varying vec2 vUv,vQ; flat varying vec4 vA;
void main(){
  vec3 r=h13(seed),o=uCen-uBox*vec3(.5,0.,.62),p; float idx=fract(seed*.61803); if(idx>uAmt){ HIDE; } vec2 c=position.xy-.5; vec4 mv; vQ=position.xy; vUv=vec2(0.);
  if(seed<uMix.x+.5){                              // 물방울 왕관: 떨어진 자리마다 0.3초. 되풀이할 때마다 자리를 옮긴다
    float T=uT*(2.4+r.x)+r.y*9.,f=fract(T); vec3 q=h13(seed+mod(floor(T),97.)*1.71); p=o+q*uBox; p.y=groundY(p.xz)+.02; mv=viewMatrix*vec4(p,1.); float s=mix(.16,.46,f)*(.7+.6*r.z); mv.xy+=vec2(c.x,c.y+.40)*s*vec2(1.25,.8); vA=vec4(1.-f,1.,f,r.x); }
  else if(seed<uMix.x+uMix.y+.5){                  // 바람결: 화면을 가로질러 흐르는 옅은 붓 획
    vec3 v=normalize(uVel*vec3(1.,.35,1.)); float sp=length(uVel)*(.55+.4*r.y)+3.; p=r*uBox; p+=v*uT*sp; vec3 m=mod(p-o,uBox); p=m+o; p.y=groundY(p.xz)+.3+r.y*r.y*uBox.y*.45; float e=m.x/uBox.x; mv=viewMatrix*vec4(p,1.); vec2 d=normalize((viewMatrix*vec4(v,0.)).xy+vec2(1e-4)); mv.xy+=d*c.x*(5.+5.*r.z)+vec2(-d.y,d.x)*(c.y*(.32+.55*r.x)+sin(position.x*5.+uT*2.+seed)*.12); vA=vec4(smoothstep(0.,.18,e)*smoothstep(1.,.82,e)*smoothstep(3.,8.,-mv.z),2.,r.x,r.z); }
  else if(uMix.z>.5){                              // 물안개: 땅과 물 위에 낮게 깔려 흐르는 흐린 덩이. 상자의 끝과 카메라 앞에서는 옅어진다
    p=r*uBox+uVel*uT*(.75+.5*r.y); p.xz+=vec2(sin(uT*.21+seed*7.),cos(uT*.17+seed*5.))*uSz.z; vec3 m=mod(p-o,uBox); p=m+o; vec2 q=uSz.xy*(.7+.6*r.z); p.y=groundY(p.xz)+q.y*(.34+.5*r.y); mv=viewMatrix*vec4(p,1.); mv.xy+=c*q; vec2 e=min(m.xz,uBox.xz-m.xz); vA=vec4(smoothstep(4.,10.,-mv.z)*smoothstep(0.,4.,min(e.x,e.y)),3.,r.x,r.z); }
  else {
    p=r*uBox+uVel*uT*(.75+.5*r.y); p.xz+=vec2(sin(uT*1.3+seed*7.),cos(uT*1.1+seed*5.))*uSz.z; p=mod(p-o,uBox)+o; mv=viewMatrix*vec4(p,1.); float big=r.y>.94?1.9:1.;
    if(uSz.w>.5&&uSz.w<1.5){ vec2 d=normalize((viewMatrix*vec4(uVel,0.)).xy); mv.xy+=vec2(d.y,-d.x)*c.x*uSz.x*(.7+.8*r.z)*max(1.,-mv.z/8.)+d*c.y*uSz.y*(.6+.9*r.x); }   // 먼 빗줄기도 화면에서 가늘어지지 않게
    else { float a=uSz.w>1.5?uT*(1.+r.z*2.)+seed*9.:0.; vec2 q=c*uSz.xy*(.6+.8*r.z)*big; if(uSz.w>1.5) q.x*=abs(sin(uT*2.1+seed*3.))*.8+.2; mv.xy+=rot2(a)*q; }
    vUv=(vec2(mod(uCell,8.),floor(uCell/8.))+vec2(position.x,1.-position.y))/8.; float gy=groundY(p.xz); vA=vec4(smoothstep(1.2,3.,-mv.z)*smoothstep(0.,.5,p.y-gy)*(uSz.w>.5&&uSz.w<1.5?clamp(13./-mv.z,.35,1.):1.),0.,r.x,r.z); }
  gl_Position=projectionMatrix*mv; }`;
const FS = /* glsl */`
varying vec2 vUv,vQ; flat varying vec4 vA; uniform float uRowW,uSolidW,uAW,uBrW,uGlowW;
void main(){
  vec3 lit=mix(uStage,vec3(1.),uGlowW); lit=mix(vec3(dot(lit,vec3(.333))),lit,.6)*.75+.25*lit; float a; vec3 c;
  if(vA.y<.5){ vec3 s=texture2D(uAtlas,vUv).rgb; a=smoothstep(.08,.4,s.r)*uAW*vA.x; c=ramp(.12+.3*(1.-s.g)+.10*vA.z,uRowW)*uBrW; }
  else if(vA.y<1.5){ vec2 p=vQ*2.-1.; float f=vA.z; float ring=abs(length(vec2(p.x,(p.y+.62)*3.0))-(.35+.60*f)); a=st(ring,.10*(1.-f)+.02)*.8; for(int i=0;i<4;i++){ float q=(float(i)-1.5)*.42+(vA.w-.5)*.2; vec2 dp=vec2(q*(.6+.9*f),-.55+(1.35-abs(q)*.8)*f*(2.-1.7*f)*1.3); a=max(a,st(length((p-dp)*vec2(1.,.7)),.13*(1.-f*.5))); } a*=vA.x*.85; c=ramp(.08,uRowW)*1.05; }
  else if(vA.y>2.5){ vec2 p=vQ*2.-1.; float d=max(0.,1.-dot(p,p)),n=nz(vec2(vQ.x*.30+vA.z*7.1+uTime*.010,vQ.y*.10+vA.w*3.7)).r; a=d*d*smoothstep(.12,.80,n*.8+d*.30)*uAW*vA.x; c=ramp(.14+.10*vA.w,uRowW); }
  else { float e=min(vQ.x,1.-vQ.x),tp=.06+.94*smoothstep(0.,1.,min(1.,e*2.6)),y=(vQ.y-.5)/tp; float s=abs(y)<.5?stroke(vA.z>.5?10.:4.,vec2(vQ.x,y+.5)):0.; a=smoothstep(.40,.95,s-.30*(1.-min(1.,e*3.)))*vA.x*.30; c=ramp(.12+.25*vA.w,uRowW); }
  put(c*lit*uBright,a,vA.y<.5?uSolidW:.85); }`;
export function createWeather(core) {
  const T = core.THREE, U = { uBox: { value: new T.Vector3(30, 14, 26) }, uVel: { value: new T.Vector3() }, uCen: { value: new T.Vector3() }, uSz: { value: new T.Vector4() }, uMix: { value: new T.Vector4() }, uCell: { value: 0 }, uRowW: { value: 0 }, uAmt: { value: 1 }, uT: { value: 0 }, uSolidW: { value: 1 }, uAW: { value: 1 }, uBrW: { value: 1 }, uGlowW: { value: 0 } }, MAX = 660;
  const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const s = new Float32Array(MAX); for (let i = 0; i < MAX; i++) s[i] = i + 1; g.setAttribute('seed', new T.InstancedBufferAttribute(s, 1));
  const m = core.addMesh(g, core.mat(VS, FS, { uniforms: U }), 36); m.name = 'fx:weather'; let kind = 'none', amount = 0, want = 0, next = null, f = new T.Vector3();
  function apply(k) { kind = k; const d = DEF[k]; if (!d) return; const lo = core.low ? .5 : 1; U.uBox.value.set(...d.box); U.uVel.value.set(...d.v); U.uSz.value.set(d.size[0], d.size[1], d.sway || 0, d.line ? 1 : d.spin ? 2 : 0); U.uMix.value.set(Math.round(d.splash * lo), Math.round(d.wind * lo), d.mist || 0, 0); U.uCell.value = d.cell; U.uRowW.value = ROW[d.ramp]; U.uSolidW.value = d.solid; U.uAW.value = d.a; U.uBrW.value = d.bright || 1; U.uGlowW.value = d.glow || 0; g.instanceCount = Math.round(d.n * lo); }
  return { set(k, strength = 1) { if (!DEF[k]) { next = 'none'; want = 0; return; } if (k === kind) { want = strength; next = null; } else { next = k; want = strength; } }, get kind() { return kind; }, refresh() { if (DEF[kind]) apply(kind); },
    // 시간은 6분마다 되감아 셰이더 정밀도를 지킨다
    update(dt, cam) { U.uT.value = (U.uT.value + dt) % 360; if (next && (amount <= .01 || kind === 'none')) { apply(next); next = null; } const goal = next ? 0 : (kind === 'none' ? 0 : want); amount += Math.sign(goal - amount) * Math.min(Math.abs(goal - amount), dt * .8); U.uAmt.value = amount; m.visible = amount > .01 && kind !== 'none'; if (m.visible) { cam.getWorldDirection(f); f.y = 0; f.normalize(); U.uCen.value.copy(cam.position).addScaledVector(f, 13); U.uCen.value.y = core.heightAt(U.uCen.value.x, U.uCen.value.z); } } };
}
