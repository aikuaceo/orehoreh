// 만화 불꽃: 흐름 모형으로 구운 불길 필름(flame.png)을 다섯 톤으로 끊어 칠한다. 카드(사람 향함)·둥근 벽·곧은 벽을 한 번에 그린다.
// 가장자리가 딱딱한 그림이라 깊이를 적는 "오려내기"로 그린다: 병사 앞뒤가 맞고, 투명 덧칠이 없다.
import { Pool, ROW, gridGeo } from './core.js';
const VS = /* glsl */`
attribute vec4 a0,a1,a2,a3; varying vec2 vUv; varying vec4 vP,vQ;
void main(){
  float age=uTime-a0.w,life=a2.z,u=age/life; if(u<0.||u>=1.){ HIDE; }
  float kind=a1.x,s=position.x,t=position.y,w=a2.x,h=a2.y,seed=a2.w; vec3 p=a0.xyz; float rep=1.;
  float up=smoothstep(0.,min(.22,.12/life),u); h*=mix(.25,1.,up)*(1.+.12*sin(age*7.+seed*9.))*(1.-smoothstep(.58,1.,u)*(kind<.5?.72:.45)); w*=kind<.5?1.-smoothstep(.62,1.,u)*.45:1.;   // 사그라들 때는 키가 낮아지며 땅으로 꺼진다
  if(kind<.5){                                   // 0 카드: 세로축만 카메라를 향한다. a1.yzw = 이동(x,z), 기울기
    p.xz+=a1.yz*age; vec2 d=normalize(cameraPosition.xz-p.xz); float fl=h11(seed)>.5?1.:-1.; p.xz+=vec2(d.y,-d.x)*(s-.5)*w*fl; p.y+=t*h; p.x+=a1.w*t*h; p.xz-=a1.yz*.05*t*h;
  } else if(kind<1.5){                           // 1 둥근 벽: a1.y=시작각 a1.z=호 a1.w=끝 반지름, w=처음 반지름, a3.w=바깥으로 눕는 정도
    float r=mix(w,a1.w,1.-pow(1.-min(1.,u*1.25),2.4)),a=a1.y+a1.z*s; p.xz+=vec2(sin(a),cos(a))*(r+t*h*a3.w); p.y+=t*h; float wv=a1.z>6.2?6.2832:6.2832; p.y-=t*h*(.30+.17*sin(s*wv*3.+seed*20.)+.13*sin(s*wv*7.+seed*47.-age*2.)); rep=abs(a1.z)*max(.6,mix(w,a1.w,.72))/max(a2.y*.92,.2);
  } else {                                       // 2 곧은 벽: a1.yz=방향, a1.w=앞으로 가는 속도, w=길이
    vec2 d=a1.yz; p.xz+=vec2(d.y,-d.x)*(s-.5)*w+d*a1.w*age; p.y+=t*h; p.xz+=d*t*h*a3.w; rep=w/max(a2.y*.92,.2);
  }
  p.y+=groundY(p.xz)-.05; rep=kind<.5?1.:max(1.,floor(rep+.5)); vUv=vec2(s*rep,t); vP=vec4(u,a3.x,a3.y,kind); vQ=vec4(seed,a3.z,s,age);
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
const FS = /* glsl */`
varying vec2 vUv; varying vec4 vP,vQ;
void main(){
  float u=vP.x,k=vP.w,seed=vQ.x; vec2 q=vUv; float f=vQ.w*vQ.y*24.+seed*32.; float h;
  if(k<.5) h=flip(uFlame,q,f,1.,0.).r; else { q.x+=seed; h=flip(uFlame,q,f,1.,1.).g; float e=smoothstep(0.,.05,vQ.z)*smoothstep(1.,.95,vQ.z); if(k>1.5) h*=e; }
  float n=nz(vec2(q.x*.35+seed,q.y*.3-vQ.w*.3)).r; float die=smoothstep(.50,1.,u); h=h*(1.+.10*n)-die*(.18+.95*q.y)*(.45+.6*n)-smoothstep(.09,0.,u)*.25; // 끝날 때는 구멍이 나며 사그라든다
  float lo=step(vP.z,.6); /* 밝기 .6 아래로 부르면 흰 속불 없이 제 빛깔로만 탄다(큰 기술의 번쩍임 안전) */ cut(mix(fireTone(mix(h,min(h,.57),lo),vP.y),ramp(.72,vP.y),die*.35)*mix(vP.z,vP.z*1.9,lo)*uBright,st(.115,h));
}`;
export function createFlames(core) {
  const T = core.THREE, P = new Pool(core, { geo: gridGeo(T, 32, 2), mat: core.cutout(VS, FS), max: core.low ? 70 : 140, vecs: 4, order: 1, name: 'flame' });
  function put(kind, o, a) {
    const t0 = core.time + (o.delay || 0), life = o.life ?? 1, i = P.alloc(t0 + life, o.owner || 0), A = P.arr;
    A[i] = o.x; A[i + 1] = o.y || 0; A[i + 2] = o.z; A[i + 3] = t0; A[i + 4] = kind; A[i + 5] = a[0]; A[i + 6] = a[1]; A[i + 7] = a[2]; A[i + 8] = o.w; A[i + 9] = o.h; A[i + 10] = life; A[i + 11] = o.seed ?? core.rnd(); A[i + 12] = ROW[o.ramp || 'fire']; A[i + 13] = o.bright ?? 1; A[i + 14] = o.speed2 ?? 1; A[i + 15] = o.out ?? .25; return i;
  }
  return {
    pool: P,
    card: (o) => put(0, o, [o.vx || 0, o.vz || 0, o.lean || 0]),                       // w 폭, h 높이(불꽃 그림은 칸의 가운데 절반을 쓴다 → w 를 h 와 비슷하게)
    ring: (o) => put(1, { ...o, w: o.r0 }, [o.from ?? 0, o.arc ?? Math.PI * 2, o.r1 ?? o.r0]),
    wall: (o) => put(2, o, [Math.sin(o.dir), Math.cos(o.dir), o.speed || 0]),
  };
}
