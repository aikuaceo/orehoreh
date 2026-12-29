// 덩어리: 바위·흙덩이, 얼음 기둥, 작은 불검, 하늘에서 떨어지는 봉화검
import { Pool, ROW } from './core.js';
const LIT = /* glsl */`
uniform vec3 uLight; float toon(vec3 n){ float d=dot(n,uLight); return smoothstep(-.12,-.02,d)*.5+smoothstep(.36,.44,d)*.5; }
`;
// 바위: 곡선 물리(처음 속도 + 중력, 한 번 튀고 작아짐). a0 위치,시각 a1 속도,수명 a2 크기 xyz, 씨앗 a3 색띠,밝기,튀김,달궈짐
const RVS = /* glsl */`
attribute vec4 a0,a1,a2,a3; varying vec3 vN,vW; varying vec4 vP;
void main(){
  float age=uTime-a0.w,u=age/a1.w; if(u<0.||u>=1.){ HIDE; } float seed=a2.w,g=20.; vec3 p=a0.xyz; float gy=groundY(p.xz),y0=p.y,vy=a1.y;
  float land=(vy+sqrt(max(vy*vy+2.*g*max(y0-gy,0.),0.)))/g,t=min(age,land); p+=a1.xyz*t; p.y=y0+vy*t-.5*g*t*t; float roll=t; if(age>land){ float b=age-land,vb=vy*.32,lb=2.*vb/g,tb=min(b,lb); p.xz+=a1.xz*.3*(1.-exp(-2.6*b))/2.6; p.y=gy+max(0.,vb*tb-.5*g*tb*tb); roll+=.4*(1.-exp(-3.*b)); }
  vec3 ax=normalize(h13(seed)-.5); float an=seed*6.+roll*(6.+8.*h11(seed+.3)),c=cos(an),s=sin(an); vec3 q=position*a2.xyz*(.8+.4*h11(seed+dot(position,vec3(3.,7.,11.))))*(1.-smoothstep(.72,1.,u)); q=q*c+cross(ax,q)*s+ax*dot(ax,q)*(1.-c);
  q*=smoothstep(2.,6.5,-(viewMatrix*vec4(p,1.)).z);   // 카메라 코앞으로 튄 돌은 작아져 화면을 가리지 않는다
  p+=q; vW=p; vP=vec4(u,a3.x,a3.y,a3.w); vN=normal; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
const RFS = /* glsl */`
varying vec3 vN,vW; varying vec4 vP;
void main(){ vec3 n=normalize(cross(dFdx(vW),dFdy(vW))); float t=toon(n); vec3 c=mix(ramp(1.,vP.y)*vec3(.55,.5,.75),ramp(.1,vP.y)*1.15,t)*vP.z*uStage; c+=ramp(.45,${ROW.lava}.)*vP.w*(1.-t)*(1.-vP.x)*1.4; gl_FragColor=vec4(c*uBright,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
// 얼음 기둥: a0 밑자리,시각 a1 방위,기울기,높이,굵기 a2 솟는시간,수명,씨앗,떨어짐(1=고드름처럼 위에서) a3 색띠,밝기
const IVS = /* glsl */`
attribute vec4 a0,a1,a2,a3; varying vec3 vW; flat varying vec4 vP; varying vec3 vL; varying vec2 vC;
void main(){
  vC=position.xz; float age=uTime-a0.w,u=age/a2.y; if(u<0.||u>=1.){ HIDE; } float seed=a2.z; vec3 q=position; float side=floor(atan(q.z,q.x)/1.0472+.5); q.xz*=a1.w*(.72+.56*h11(seed+side*1.7)); float tip=step(.98,q.y); q.x+=tip*(h11(seed+9.)-.5)*a1.w*.9; float h=a1.z; if(a2.w>.5) q.xz*=mix(.08,1.,step(.1,position.y));   // 떨어지는 고드름은 위도 뾰족하다
  float e=clamp(age/a2.x,0.,1.),k=1.-pow(1.-e,3.); k+=.10*sin(e*3.14159)*(1.-e); float melt=smoothstep(.72,1.,u);
  q.y*=h; if(a2.w<.5){ q.y=q.y-h*(1.-k)-h*melt*1.05; } else { q.y=h-q.y; }
  q.yz=rot2(a1.y)*q.yz; float c=cos(a1.x),s=sin(a1.x); q=vec3(q.x*c+q.z*s,q.y,-q.x*s+q.z*c); vec3 p=a0.xyz+q; p.y+=groundY(a0.xz); if(a2.w>.5) p.y+=max(0.,a2.w*(1.-e*e))*1.-h*.32; vW=p; vL=vec3(position.y,side,u); vP=vec4(u,a3.x,a3.y,seed); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
const IFS = /* glsl */`
varying vec3 vW; flat varying vec4 vP; varying vec3 vL; varying vec2 vC;
void main(){ vec3 n=normalize(cross(dFdx(vW),dFdy(vW))),V=normalize(cameraPosition-vW); float t=toon(n),row=vP.y,fr=pow(1.-abs(dot(n,V)),2.); float sid=floor(atan(n.z,n.x)*1.9+.5),facet=h11(sid*1.7+floor(vP.w*50.)+step(.74,vL.x)*3.1); vec3 c;
  if(row>${ROW.stone}.-.5&&row<${ROW.stone}.+.5) { float cr=st(abs(nz(vec2(vC.x+vC.y,vL.x*1.4)*.9+vP.w).g-.05),.012)*.5,kk=t*.62+facet*.26; c=mix(ramp(.99,row),ramp(.82,row),st(.16,kk)); c=mix(c,ramp(.58,row),st(.50,kk)); c=mix(c,ramp(.30,row),st(.80,kk)); c=mix(c,ramp(1.,row),cr); c*=uStage*mix(.55,1.05,smoothstep(0.,.60,vL.x)); }
  else {                                          // 얼음: 깎인 면마다 네 단의 푸른빛, 모서리와 이마에만 흰 빛
    float k=t*.46+facet*.34+vL.x*.26; c=ramp(.92,row)*.95; c=mix(c,ramp(.74,row),st(.30,k)); c=mix(c,ramp(.56,row)*.92,st(.56,k)); c=mix(c,ramp(.33,row)*.80,st(.88,k)); c*=mix(.70,1.06,smoothstep(0.,.75,vL.x));
    float e=abs(fract(atan(vC.y,vC.x)/1.0472)-.5)*2.,w=.055+.05*h11(vL.y+vP.w); float ln=st(1.-w,e)*smoothstep(.02,.20,vL.x),bv=st(abs(vL.x-.735),.010); float cr=st(abs(nz(vW.xy*.30+vW.zy*.22).g-.05),.012); c=mix(c,ramp(.40,row)*.95,cr*.55); c=mix(c,ramp(.10,row)*.92,max(ln,bv)*(.35+.65*t)); c+=ramp(.48,row)*fr*.32; c=mix(c,ramp(.02,row)*.85,st(.965,vL.x)); }
  gl_FragColor=vec4(c*vP.z*uBright,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
export function createSolids(core) {
  const T = core.THREE; core.U.uLight = { value: new T.Vector3(.45, .78, .42).normalize() }; const R = core.rnd;
  const rock = new T.IcosahedronGeometry(.5, 0), rocks = new Pool(core, { geo: rock, mat: core.mat(RVS, LIT + RFS, { opaque: true, side: T.FrontSide }), max: core.low ? 70 : 150, vecs: 4, order: 0, name: 'rock' });
  const cy = new T.CylinderGeometry(.0, 1, 1, 6, 3, false); { const p = cy.attributes.position; for (let i = 0; i < p.count; i++) { let y = p.getY(i) + .5, r = y > .98 ? 0 : 1 - y * .42, a = Math.atan2(p.getZ(i), p.getX(i)); if (y > .5 && y < .98) y = .74; p.setXYZ(i, Math.cos(a) * r, y, Math.sin(a) * r); } }
  const ices = new Pool(core, { geo: cy, mat: core.mat(IVS, LIT + IFS, { opaque: true, side: T.DoubleSide }), max: 130, vecs: 4, order: 0, name: 'ice' });
  return {
    rocks, ices,
    rock(o) { const life = o.life ?? 1.6, t0 = core.time + (o.delay || 0), i = rocks.alloc(t0 + life, o.owner || 0), A = rocks.arr, s = o.size ?? .3; A[i] = o.x; A[i + 1] = o.y ?? .1; A[i + 2] = o.z; A[i + 3] = t0; A[i + 4] = o.vx || 0; A[i + 5] = o.vy ?? 6; A[i + 6] = o.vz || 0; A[i + 7] = life; A[i + 8] = s * (o.sx ?? 1); A[i + 9] = s * (o.sy ?? .8); A[i + 10] = s * (o.sz ?? 1); A[i + 11] = R() * 50; A[i + 12] = ROW[o.ramp || 'debris']; A[i + 13] = o.bright ?? 1; A[i + 14] = 0; A[i + 15] = o.heat || 0; },
    ice(o) { const life = o.life ?? 2, t0 = core.time + (o.delay || 0), i = ices.alloc(t0 + life, o.owner || 0), A = ices.arr; A[i] = o.x; A[i + 1] = o.y || 0; A[i + 2] = o.z; A[i + 3] = t0; A[i + 4] = o.dir || 0; A[i + 5] = o.lean || 0; A[i + 6] = o.h ?? 2; A[i + 7] = o.w ?? .35; A[i + 8] = o.rise ?? .14; A[i + 9] = life; A[i + 10] = R() * 50; A[i + 11] = o.fall || 0; A[i + 12] = ROW[o.ramp || 'ice']; A[i + 13] = o.bright ?? 1; A[i + 14] = 0; A[i + 15] = 0; },
  };
}
