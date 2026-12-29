// 허공의 붓질: 두 점을 휘어 잇거나(길) 축을 감아 도는(소용돌이) 붓 띠. 봉화 연기·바람결·비단 끈·기운에 쓴다. 그리기 한 번.
import { Pool, ROW, gridGeo } from './core.js';
const VS = /* glsl */`
attribute vec4 a0,a1,a2,a3,a4,a5,a6; varying vec2 vUv; flat varying vec4 vP,vQ; varying vec4 vR;
vec3 path(float s,float age){
  vec3 p; float w=a5.x*s; float ph=a5.y*6.2832;
  if(a4.x<.5){ float q=1.-s; p=a0.xyz*q*q+a2.xyz*2.*q*s+a1.xyz*s*s; }                       // 길: a0 처음, a2 휘는 점, a1 끝
  else { float an=a2.x+a2.y*s+a2.z*age,r=mix(a1.x,a1.y,pow(s,a6.w)); p=a0.xyz+vec3(sin(an)*r,a1.z*s,cos(an)*r); }   // 소용돌이: a1=(아래 반지름,위 반지름,높이) a2=(시작각,감는 각,도는 빠르기)
  p+=vec3(sin(s*5.3-age*2.6+ph),sin(s*3.7-age*1.9+ph*1.7)*.35,cos(s*4.6-age*2.2+ph*.6))*w; p.y+=a5.z*age; return p; }
void main(){
  float age=uTime-a0.w,u=age/a1.w; if(u<0.||u>=1.){ HIDE; } float s=position.x,v=position.y; vec3 p=path(s,age),t=path(s+.012,age)-path(max(0.,s-.012),age); if(a4.x>.5) { p.y+=groundY(a0.xz); }
  vec3 V=cameraPosition-p; float ds=length(V); vec3 sd=normalize(cross(t,V)+vec3(1e-5,0.,0.)); float w=a2.w*mix(1.,.30+.70*abs(cos(s*7.+age*2.4+a5.y*9.)),a6.x)*mix(1.,mix(1.,a6.z,s),step(.001,a6.z)); w*=.10+.90*smoothstep(0.,1.,min(1.,min(s,1.-s)*8.)); p+=sd*(v-.5)*w;
  vUv=vec2(s,v); vP=vec4(u,age,a3.x,a3.y); vQ=vec4(a3.z,a3.w,a4.y,a4.z); vR=vec4(a4.w,a5.y,a5.w*smoothstep(1.6,4.6,ds),a6.y); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
const FS = /* glsl */`
varying vec2 vUv; flat varying vec4 vP,vQ; varying vec4 vR;
void main(){
  float u=vP.x,age=vP.y,id=vP.z,row=vP.w,s=vUv.x,v=vUv.y,seed=vR.y,run=vR.w; float k=stroke(id,vec2(s,seed>.5?v:1.-v)); float n=nz(vec2(s*1.3+seed*3.,v*.55+seed)).b,n2=nz(vec2(s*.7+seed,v*.4-age*.12)).r;
  float hd=run>0.?u*(1.+run):age/max(vQ.z,.001); hd+=(n-.5)*.16; if(s>hd) discard; float th=.17+.92*smoothstep(vQ.w,1.,u)*(.55+.75*n2)+(run>0.?smoothstep(0.,run,hd-s)*1.0:0.);
  float a=st(th,k+(n-.5)*.22); bool inkR=row>${ROW.ink}.-.5&&row<${ROW.ink}.+.5; float t=st(.60,k*.7+(v-.35)*.55+(n-.5)*.3); vec3 c=mix(ramp(.82,row),ramp(.42,row),t); if(inkR) c=ramp(.10+.55*(1.-t),row);
  float ed=st(.80,v+(n-.5)*.10)*st(v,.965)*step(.01,vR.x); c=mix(c,ramp(.08,row),ed*vR.x); float lead=smoothstep(.10,.0,hd-s)*vR.x*step(hd,1.02); c=mix(c,ramp(.04,row),lead);
  if(row>${ROW.smoke}.-.5&&row<${ROW.smoke}.+.5||row>${ROW.dust}.-.5&&row<${ROW.dust}.+.5){ c*=uStage; a=smoothstep(th-.10,th+.42,k+(n2-.5)*.55+(n-.5)*.30)*smoothstep(0.,.30,min(v,1.-v)); } put(c*vQ.x*uBright,a*vR.z,vQ.y);
}`;
export function createRibbons(core) {
  const P = new Pool(core, { geo: gridGeo(core.THREE, 30, 1), mat: core.mat(VS, FS), max: core.low ? 60 : 130, vecs: 7, order: 23, name: 'ribbon' }), R = core.rnd;
  function add(mode, a, b, c, o) {
    const t0 = core.time + (o.delay || 0), life = o.life ?? 1, i = P.alloc(t0 + life, o.owner || 0), A = P.arr;
    A[i] = a[0]; A[i + 1] = a[1]; A[i + 2] = a[2]; A[i + 3] = t0; A[i + 4] = b[0]; A[i + 5] = b[1]; A[i + 6] = b[2]; A[i + 7] = life; A[i + 8] = c[0]; A[i + 9] = c[1]; A[i + 10] = c[2]; A[i + 11] = o.w ?? .5;
    A[i + 12] = o.id ?? 5; A[i + 13] = ROW[o.ramp || 'jade']; A[i + 14] = o.bright ?? 1; A[i + 15] = o.solid ?? 1; A[i + 16] = mode; A[i + 17] = o.draw ?? .25; A[i + 18] = o.out ?? .45; A[i + 19] = o.hot ?? 0;
    A[i + 20] = o.wave ?? 0; A[i + 21] = o.seed ?? R(); A[i + 22] = o.rise ?? 0; A[i + 23] = o.a ?? 1; A[i + 24] = o.twist ?? 0; A[i + 25] = o.run ?? 0; A[i + 26] = o.taper ?? 0; A[i + 27] = o.pow ?? 1.3; return i;
  }
  return {
    pool: P,
    // a→b 를 c(휘는 점, 없으면 가운데를 살짝 비낌)로 휘어 긋는다. run>0 이면 그만큼의 토막이 지나간다
    path: (a, b, c, o) => add(0, a, b, c || [(a[0] + b[0]) / 2 + (R() - .5) * 1.5, (a[1] + b[1]) / 2 + .4, (a[2] + b[2]) / 2 + (R() - .5) * 1.5], o),
    // (x,z) 축을 감아 도는 띠
    helix: (o) => add(1, [o.x, o.y || 0, o.z], [o.r0 ?? .8, o.r1 ?? 2.4, o.h ?? 5], [o.from ?? R() * 6.283, o.turn ?? 4, o.spin ?? 6], o),
  };
}
