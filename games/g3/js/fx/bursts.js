// 피어나는 덩어리: 먹 터짐·흙먼지·불덩이. 유체 모형으로 구운 32장 필름을 사람 쪽으로 세운 판에 돌린다(그리기 한 번).
import { Pool, ROW } from './core.js';
const VS = /* glsl */`
attribute vec4 a0,a1,a2,a3; varying vec2 vUv; varying vec4 vP,vQ; varying float vS;
void main(){
  vS=a2.w; float age=uTime-a0.w,u=age/a1.w; if(u<0.||u>=1.){ HIDE; } float k=a3.w; vec3 p=a0.xyz+a1.xyz*(k>.01?(1.-exp(-k*age))/k:age); float ds=length(p-cameraPosition),nk=smoothstep(1.8,5.6,ds),sz=mix(a2.x,a2.y,1.-pow(1.-u,2.2))*mix(.45,1.,nk),gy=groundY(p.xz); p.y=max(p.y,gy+sz*.18);
  vec4 mv=viewMatrix*vec4(p,1.); vec2 c=position.xy-.5; vUv=vec2(a2.w<0.?1.-position.x:position.x,position.y); mv.xy+=rot2(a2.z)*c*sz; vP=vec4(u,a3.x,a3.y,a3.z); vQ=vec4(nk,ds,c);
  gl_Position=projectionMatrix*mv; vec4 q=projectionMatrix*vec4(mv.xy,mv.z+sz*.42,1.); gl_Position.z=q.z/q.w*gl_Position.w;   // 땅에 잘리지 않게 깊이만 앞으로 당긴다
}`;
const FS = /* glsl */`
varying vec2 vUv; varying vec4 vP,vQ; varying float vS;
void main(){
  float u=vP.x,kind=vP.w,row=vP.y; vec3 c; float a;
  if(kind<1.5){                                  // 0,1 먹 두 가지: 붓을 턴 진한 획이 한순간 튀고, 그 아래 물에 풀린 옅은 먹이 번지다 흩어진다. 먼 것은 더 옅다
    float k=pow(u,.80); vec3 s=flip(uInk,vUv,k*31.,0.,0.); float d=kind<.5?s.r:s.g,far=smoothstep(13.,28.,vQ.y); float wash=st(.17+.14*k,d),dk=st(.52+.08*k+.06*far,d); a=wash*(.30+.42*dk)*(1.-k*k*k)*mix(1.,.78,far);
    c=mix(mix(uSoil*2.6+vec3(.030,.026,.050),vec3(.20,.185,.24),far),mix(uSoil*.9+vec3(.006,.005,.012),vec3(.060,.055,.085),far*.8),dk); if(row<${ROW.ink}.-.5||row>${ROW.ink}.+.5) c=mix(ramp(.85,row),ramp(.25,row),dk); }
  else if(kind<2.5){                             // 2 흙먼지: 물에 푼 흙빛 물감처럼 번지는 뭉치. 가장자리는 풀리고 속은 붓결이 비친다. 해 쪽 면을 밝힌 두 톤, 무대 빛을 받는다
    vec2 q=vUv-.5; float sd=vS*.37,n1=nz(q*.8+vec2(sd,sd*.7-u*.10)).r,n2=nz(q*1.6+vec2(-sd,sd+u*.14)).r,f=pow(u,.8)*27.; vec2 w=(vec2(n1,n2)-.5)*.12; float sg=vS<0.?-1.:1.; float d=flip(uInk,vUv+w,f,0.,0.).b,o=flip(uInk,vUv+w+vec2(.06*sg,.09),f,0.,0.).b;
    float e=d*(1.15-.75*abs(n2-.52)*2.-.35*u*n1); float lit=smoothstep(-.10,.26,d-o+(n1-.5)*.30); a=smoothstep(.0,.72,e)*.58*smoothstep(0.,.06,u)*(1.-smoothstep(.50,1.,u)); c=mix(ramp(1.,row)*.90,ramp(.0,row)*1.04,lit)*uStage; }
  else {                                         // 3 불덩이: 다섯 톤 → 식으면 검은 연기
    vec2 q=vQ.zw; float n1=nz(q*1.3+vec2(abs(vS),-u*.55)).r-.5,n2=nz(q*3.1+vec2(vS*1.7,u*.9)).g-.4; float d=flip(uFlame,vUv+vec2(n1,n2)*.05,u*31.,0.,0.).b; d=clamp(d+(n1*.55+n2*.34)*(1.-smoothstep(.16,.95,d))*smoothstep(.015,.09,d)*(1.-.75*smoothstep(.30,.55,u)),0.,1.); float h=d*(1.18-u*.25); float cool=smoothstep(.30,.58,u); a=mix(st(.085,d),smoothstep(.0,.34,d)*.86,cool); c=fireTone(h,row); vec3 sm=mix(ramp(.95,${ROW.smoke}.),ramp(.25,${ROW.smoke}.),smoothstep(.05,.55,d+(n1*.5)+q.y*.35))*uStage; c=mix(c,sm,smoothstep(.42,.70,u)*(1.-st(.46,h))); a*=1.-smoothstep(.86,1.,u); }
  put(c*vP.z*uBright,a*vQ.x,1.);
}`;
export const BKIND = { inkA: 0, inkB: 1, dust: 2, fire: 3 };
export function createBursts(core) {
  const T = core.THREE, q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3)); q.setIndex([0, 1, 2, 0, 2, 3]);
  const P = new Pool(core, { geo: q, mat: core.mat(VS, FS), max: core.low ? 110 : 220, vecs: 4, order: 22, name: 'burst' }), R = core.rnd;
  // kind: inkA|inkB|dust|fire, size→size1 (m), 필름 한 바퀴 = life
  function add(kind, o) {
    const t0 = core.time + (o.delay || 0), life = o.life ?? .9, i = P.alloc(t0 + life, o.owner || 0), A = P.arr; A[i] = o.x; A[i + 1] = o.y ?? .8; A[i + 2] = o.z; A[i + 3] = t0; A[i + 4] = o.vx || 0; A[i + 5] = o.vy || 0; A[i + 6] = o.vz || 0; A[i + 7] = life; A[i + 8] = o.size ?? 2; A[i + 9] = o.size1 ?? A[i + 8] * 1.3; A[i + 10] = o.rot ?? (R() - .5) * (kind === 'inkB' ? .7 : kind === 'dust' ? .5 : 6.28); A[i + 11] = (R() + .01) * (R() < .5 ? -1 : 1) * 9; A[i + 12] = ROW[o.ramp || (kind === 'dust' ? 'dust' : kind === 'fire' ? 'fire' : 'ink')]; A[i + 13] = o.bright ?? 1; A[i + 14] = BKIND[kind]; A[i + 15] = o.drag ?? 2.5; return i;
  }
  return { add, pool: P };
}
