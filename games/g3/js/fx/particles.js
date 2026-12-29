// 입자: 그리기 한 번으로 불티·연기·먹·눈·잎을 모두 낸다. 움직임은 셰이더가 시각으로 계산한다.
import { Pool, ROW, TAU } from './core.js';
export const CELL = { glow: 0, spark: 1, ember: 2, star: 3, ring: 4, flake: 5, leaf: 6, petal: 7, puff: 8, dab: 12, lick: 16, shard: 20, drop: 21, dust: 22, flash: 24, wisp: 28, splash: 32 };
const splashCell = (i) => (i % 4) * 2 + (4 + (i >> 2) * 2) * 8;

const VS = /* glsl */`
attribute vec4 a0,a1,a2,a3,a4,a5; varying vec2 vUv,vC; varying vec4 vP; varying vec3 vE; varying float vN;
void main(){
  float age=uTime-a0.w,u=age/a1.w; if(u<0.||u>=1.){ HIDE; }
  float k=a3.x,g=a3.y,mode=a3.w,seed=a5.z; vec3 p=a0.xyz,vel=a1.xyz;
  if(mode<.5){                                   // 0: 날아가는 것(공기 저항 + 중력)
    float e=k>.01?(1.-exp(-k*age))/k:age; p+=a1.xyz*e; p.y-=.5*g*age*age*(k>.01?1./(1.+k*age*.35):1.); vel=a1.xyz*exp(-k*age); vel.y-=g*age;
    if(g>0.){ float f=groundY(p.xz)+.04; if(p.y<f){ p.y=f; vel.y=0.; } }
  } else if(mode<1.5){                           // 1: 축 둘레를 도는 것 (r0,r1,위로) , a3.x=각속도
    float a=seed*6.2832+a3.x*age,r=mix(a1.x,a1.y,u); p+=vec3(cos(a)*r,a1.z*age,sin(a)*r); vel=vec3(-sin(a)*r*a3.x,a1.z,cos(a)*r*a3.x);
  } else {                                       // 2: 가운데로 빨려드는 것
    float q=u*u; p=mix(p,p+a1.xyz,q); vel=a1.xyz;
  }
  if(a5.w>0.) p+=a5.w*vec3(sin(age*2.3+seed*40.),sin(age*1.7+seed*70.)*.6,cos(age*2.9+seed*23.))*min(1.,age*2.);
  float ds=length(p-cameraPosition),nk=smoothstep(1.4,4.6,ds),sz=mix(a2.x,a2.y,mode<.5?1.-(1.-u)*(1.-u):u)*mix(.45,1.,nk); vec2 c=position.xy-.5; vC=position.xy;
  vec4 mv=viewMatrix*vec4(p,1.);
  if(a3.z>0.){ vec2 d=(viewMatrix*vec4(vel,0.)).xy; float L=length(d); d=L>1e-4?d/L:vec2(0.,1.); vec2 n=vec2(d.y,-d.x); mv.xy+=n*c.x*sz+d*c.y*(sz+L*a3.z); }
  else mv.xy+=rot2(a2.z+a2.w*age)*c*sz;
  gl_Position=projectionMatrix*mv; vP=vec4(u,a4.y,a4.z,a4.w); vN=nk; vE=vec3(mix(a5.x,abs(a5.y),u*u),a5.y<0.?-a5.y:0.,seed);
  float code=a4.x,big=floor(code/64.),cl=mod(code,64.); vec2 o=vec2(mod(cl,8.),floor(cl/8.)); float w=big<.5?1.:2.;
  vUv=(o+vec2(position.x,1.-position.y)*w*.984+.008*w)/8.;
}`;
const FS = /* glsl */`
varying vec2 vUv,vC; varying vec4 vP; varying vec3 vE; varying float vN;
void main(){
  vec3 s=texture2D(uAtlas,vUv).rgb; float u=vP.x,a;
  if(vE.y>0.) a=s.r*pow(1.-u,vE.y); else a=smoothstep(vE.x,vE.x+.09,s.r)*smoothstep(1.,.9,u);
  vec3 c; if(vP.w>.75&&vP.z<1.05){ float t=smoothstep(.42,.5,s.g)*.5+smoothstep(.66,.74,s.g)*.5; c=ramp(u,vP.y)*mix(.66,1.12,t); }  // 만화 명암
  else c=ramp(u*.72+(1.-s.b)*.34,vP.y);
  if(vP.y>${ROW.dust}.-.5&&vP.y<${ROW.dust}.+.5||vP.y>${ROW.debris}.-.5&&vP.y<${ROW.debris}.+.5||vP.y>${ROW.smoke}.-.5&&vP.y<${ROW.smoke}.+.5) c*=uStage; put(c*vP.z*uBright,a*vN,vP.w);
}`;

export function createParticles(core) {
  const T = core.THREE, q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3)); q.setIndex([0, 1, 2, 0, 2, 3]);
  const mat = core.mat(VS, FS), mk = (name, max, order) => new Pool(core, { geo: q, mat, max: core.low ? max >> 1 : max, vecs: 6, order, name });
  const back = mk('smoke', 420, 20), front = mk('spark', 900, 34), R = core.rnd;
  // 입자 하나. layer 'back' 은 연기·먼지, 기본은 앞쪽(불티·먹)
  function emit(o) {
    const P = o.back ? back : front, t0 = core.time + (o.delay || 0), life = o.life ?? 1, i = P.alloc(t0 + life, o.owner || 0), A = P.arr;
    A[i] = o.x; A[i + 1] = o.y; A[i + 2] = o.z; A[i + 3] = t0; A[i + 4] = o.vx || 0; A[i + 5] = o.vy || 0; A[i + 6] = o.vz || 0; A[i + 7] = life;
    A[i + 8] = o.size ?? .3; A[i + 9] = o.size1 ?? A[i + 8]; A[i + 10] = o.rot ?? R() * TAU; A[i + 11] = o.spin || 0; A[i + 12] = o.drag || 0; A[i + 13] = o.grav || 0; A[i + 14] = o.stretch || 0; A[i + 15] = o.mode || 0;
    const c = o.splash !== undefined ? splashCell(o.splash & 7) + 64 : (o.cell || 0); A[i + 16] = c; A[i + 17] = ROW[o.ramp || 'fire']; A[i + 18] = o.bright ?? 1; A[i + 19] = o.solid ?? 0;
    A[i + 20] = o.er0 ?? .02; A[i + 21] = o.fade ? -o.fade : (o.er1 ?? .9); A[i + 22] = o.seed ?? R(); A[i + 23] = o.turb || 0; return i;
  }
  return { emit, back, front, splashCell };
}
