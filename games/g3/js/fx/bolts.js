// 선으로 된 것: 번개(가지 치는 띠), 총알 줄기, 빗줄기, 빛기둥. 토막 하나 = 인스턴스 하나
import { Pool, ROW } from './core.js';
const VS = /* glsl */`
attribute vec4 a0,a1,a2,a3; varying vec2 vUv; varying vec4 vP,vQ;
void main(){
  float age=uTime-a0.w,life=a1.w,u=age/life; if(u<0.||u>=1.){ HIDE; }
  vec4 A=viewMatrix*vec4(a0.xyz,1.),B=viewMatrix*vec4(a1.xyz,1.); vec3 d=B.xyz-A.xyz; vec2 dir=normalize(d.xy+vec2(1e-5,0.)); vec2 n=vec2(-dir.y,dir.x);
  float mv=a3.y; if(mv<=0.&&u>.40+.75*h11(dot(a0.xyz,vec3(3.1,7.7,5.3)))){ HIDE; } if(mv>0.){ float h=clamp(u*(1.+mv),0.,1.),t=clamp(u*(1.+mv)-mv,0.,1.); vec4 A2=mix(A,B,t); B=mix(A,B,h); A=A2; }   // 달리는 토막(총알)
  float s=position.x,v=position.y*2.-1.; float w=mix(a2.x,a2.y,s)*(1.-u*a3.w); vec4 p=mix(A,B,s); float near=1.; if(a3.z>=0.){ w=min(w,-p.z*.0145); near=.25+.75*smoothstep(3.,8.,-p.z); }   // 카메라 가까이 떨어진 벼락이 화면을 하얗게 덮지 않게
  p.xy+=n*v*w+dir*(s-.5)*2.*w*.35*step(mv,0.); vUv=vec2(s,v); vP=vec4(u,a2.z,a2.w,a3.x); vQ=vec4(age,a3.z,mv,near);
  gl_Position=projectionMatrix*p;
}`;
const FS = /* glsl */`
varying vec2 vUv; varying vec4 vP,vQ;
void main(){
  float u=vP.x,v=abs(vUv.y); float fl=vQ.y>=0.?.88+.12*step(.22,h11(floor(vQ.x*12.)+vQ.y)):1.; fl=mix(fl,1.,step(u,.08)); /* 번쩍임 안전: 초당 34번 깜박이던 것을 옅은 떨림으로(빛깔과 모양으로 번개를 읽힌다) */
  float k1=1.-u*.75,core=st(v,.24*k1),mid=st(v,.44*k1),halo=pow(1.-v,1.5)*(1.-u); float f=vQ.z>0.?smoothstep(0.,.5,vUv.x):1.;      // 흰 심 · 노란 테 · 짙은 보랏빛 그늘(밝은 땅에서도 읽힌다)
  vec3 c=mix(ramp(.84,vP.y)*.85,ramp(.40+u*.4,vP.y),mid); c=mix(c,ramp(.02+u*.5,vP.y),core); float a=max(mid,halo*.72)*fl*f*(1.-u*u)*vQ.w; put(c*vP.z*uBright,a,vP.w);
}`;
export function createBolts(core) {
  const T = core.THREE, q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3)); q.setIndex([0, 1, 2, 0, 2, 3]);
  const P = new Pool(core, { geo: q, mat: core.mat(VS, FS), max: core.low ? 560 : 1200, vecs: 4, order: 32, name: 'bolt' }), R = core.rnd;
  function seg(ax, ay, az, bx, by, bz, o) {
    const t0 = core.time + (o.delay || 0), life = o.life ?? .2, i = P.alloc(t0 + life, o.owner || 0), A = P.arr;
    A[i] = ax; A[i + 1] = ay; A[i + 2] = az; A[i + 3] = t0; A[i + 4] = bx; A[i + 5] = by; A[i + 6] = bz; A[i + 7] = life; A[i + 8] = o.w0 ?? .08; A[i + 9] = o.w1 ?? A[i + 8]; A[i + 10] = ROW[o.ramp || 'thunder']; A[i + 11] = o.bright ?? 1; A[i + 12] = o.solid ?? .92; A[i + 13] = o.run || 0; A[i + 14] = o.flick ?? -1; A[i + 15] = o.thin ?? .7;
  }
  // 가지 치는 번개: a→b. n 마디, jag 흔들림(m), br 가지 수
  function bolt(a, b, o = {}) {
    const n = o.n ?? 16, jag = o.jag ?? .55, w = o.w ?? .13, fl = R() * 50, pts = [], M = Math.max(2, Math.round(n / 3.2)), co = Array.from({ length: M + 2 }, (_, i) => i === 0 || i >= M ? [0, 0, 0] : [(R() - .5) * 2.2 * jag, (R() - .5) * jag, (R() - .5) * 2.2 * jag]); const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
    for (let i = 0; i <= n; i++) { const t = i / n, q = t * M, m = Math.min(M - 1, Math.floor(q)), f = q - m, e = i === 0 || i === n ? 0 : jag * .62; pts.push([0, 1, 2].map((j) => a[j] + [dx, dy, dz][j] * t + co[m][j] * (1 - f) + co[m + 1][j] * f + (R() - .5) * e)); }
    for (let i = 0; i < n; i++) seg(...pts[i], ...pts[i + 1], { ...o, w0: w * (1.15 - .4 * i / n), w1: w * (1.15 - .4 * (i + 1) / n), flick: fl });
    for (let k = 0; k < (o.br ?? 3); k++) {
      let p = pts[1 + Math.floor(R() * (n - 2))], l = (o.brLen ?? .28) * Math.hypot(dx, dy, dz) * (.5 + R() * .8), d = [dx + (R() - .5) * 2 * Math.abs(dy || 4), dy * .7, dz + (R() - .5) * 2 * Math.abs(dy || 4)], L = Math.hypot(...d), m = 4;
      for (let i = 0; i < m; i++) { const q2 = [p[0] + d[0] / L * l / m + (R() - .5) * jag, p[1] + d[1] / L * l / m + (R() - .5) * jag * .5, p[2] + d[2] / L * l / m + (R() - .5) * jag]; seg(...p, ...q2, { ...o, w0: w * .55 * (1 - i / m), w1: w * .55 * (1 - (i + 1) / m) + .008, flick: fl + 3 }); p = q2; }
    }
  }
  return { seg, bolt, pool: P };
}
