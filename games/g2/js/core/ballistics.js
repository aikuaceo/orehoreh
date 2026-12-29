// 탄도 계산. three.js 없이 돌아가는 순수 계산이라 Node 시험(art/g2engine/test_ballistics.mjs)에서도 그대로 쓴다.
// 단위는 m, s, kg. 바람·속도는 [x,y,z] 배열. 총알은 매 1/240초마다 중점법으로 적분한다.
export const G=9.80665, STEP=1/240;
// G1 표준탄 항력 계수(마하, Cd)
const G1=[0,.2629,.05,.2558,.1,.2487,.15,.2413,.2,.2344,.25,.2278,.3,.2214,.35,.2155,.4,.2104,.45,.2061,.5,.2032,.55,.2020,.6,.2034,.7,.2165,.725,.2230,.75,.2313,.775,.2417,.8,.2546,.825,.2706,.85,.2901,.875,.3136,.9,.3415,.925,.3734,.95,.4084,.975,.4448,1,.4805,1.025,.5136,1.05,.5427,1.075,.5677,1.1,.5883,1.125,.6053,1.15,.6191,1.2,.6393,1.25,.6518,1.3,.6589,1.35,.6621,1.4,.6625,1.45,.6607,1.5,.6573,1.55,.6528,1.6,.6474,1.65,.6413,1.7,.6347,1.75,.6280,1.8,.6210,1.85,.6141,1.9,.6072,1.95,.6003,2,.5934,2.05,.5867,2.1,.5804,2.15,.5743,2.2,.5685,2.25,.5630,2.3,.5577,2.35,.5527,2.4,.5481,2.45,.5438,2.5,.5397,2.6,.5325,2.7,.5264,2.8,.5211,2.9,.5168,3,.5133,3.1,.5105,3.2,.5084,3.3,.5067,3.4,.5054,3.5,.5040,3.6,.5030,3.7,.5022,3.8,.5016,3.9,.5010,4,.5006,5,.4988];
// 자주 부르므로 마하 0.01 간격의 표로 펴 둔다
const N=500, TAB=new Float32Array(N+2); for(let i=0,j=0;i<=N+1;i++){ const m=i*.01; while(j+2<G1.length-2&&G1[j+2]<m) j+=2; const a=G1[j],b=G1[j+2]; TAB[i]=G1[j+1]+(G1[j+3]-G1[j+1])*Math.min(1,Math.max(0,(m-a)/(b-a))) }
export function cdG1(mach){ const x=Math.min(N,mach*100), i=x|0; return TAB[i]+(TAB[i+1]-TAB[i])*(x-i) }
// 기온(섭씨), 고도(m) 에서 공기 밀도와 음속. 장진호의 영하 30도에서는 공기가 짙어 탄이 더 떨어진다.
export function atmosphere({temp=15,alt=0}={}){ const T=temp+273.15, p=101325*Math.pow(1-2.25577e-5*alt,5.25588); return {rho:p/(287.05*T), c:20.0468*Math.sqrt(T), temp, alt} }
// 감속 계수: a = k(v) * v^2,  k = (pi/8) * rho * Cd / (BC*703.07)
export const dragK=(bc,atm)=>Math.PI/8*atm.rho/(bc*703.0696);
export class Round{
  constructor(spec,pos,vel,atm){ this.spec=spec; this.p=[...pos]; this.v=[...vel]; this.t=0; this.dist=0; this.atm=atm; this.kd=dragK(spec.bc,atm); this.a=[0,0,0]; this.q=[0,0,0] }
  get speed(){ return Math.hypot(this.v[0],this.v[1],this.v[2]) } get energy(){ const s=this.speed; return .5*this.spec.mass*s*s }
  _acc(vx,vy,vz,w,o){ const x=vx-w[0],y=vy-w[1],z=vz-w[2], s=Math.sqrt(x*x+y*y+z*z), k=-this.kd*cdG1(s/this.atm.c)*s; o[0]=k*x; o[1]=k*y-G+(this.spec.lift||0); o[2]=k*z; return o }
  // 한 걸음 나아간다. prev(지난 위치)를 돌려주면 그 사이 선분으로 충돌을 본다.
  step(h,wind){ const {p,v,a}=this; const px=p[0],py=p[1],pz=p[2]; this._acc(v[0],v[1],v[2],wind,a); const mx=v[0]+a[0]*h/2,my=v[1]+a[1]*h/2,mz=v[2]+a[2]*h/2; this._acc(mx,my,mz,wind,a);
    p[0]+=mx*h; p[1]+=my*h; p[2]+=mz*h; v[0]+=a[0]*h; v[1]+=a[1]*h; v[2]+=a[2]*h; this.t+=h; this.dist+=Math.hypot(p[0]-px,p[1]-py,p[2]-pz); return this }
  // 로켓 추진(3.5인치 로켓은 포구에서 이미 다 탄다. 남겨 둔 자리)
}
// 평지 탄도표: 총구 높이에서 elev(rad) 로 쏜 탄의 {x, 높이 y, 시간 t, 속도 v}
export function trajectory(spec,elev,ranges,{atm=atmosphere(),wind=[0,0,0],h=STEP}={}){ const r=new Round(spec,[0,0,0],[0,Math.sin(elev)*spec.v0,-Math.cos(elev)*spec.v0],atm), out=[]; let i=0; const prev=[0,0,0]; let pt=0,pv=spec.v0;
  while(i<ranges.length&&r.t<12){ prev[0]=r.p[0]; prev[1]=r.p[1]; prev[2]=r.p[2]; pt=r.t; pv=r.speed; r.step(h,wind); while(i<ranges.length&&-r.p[2]>=ranges[i]){ const k=(ranges[i]+prev[2])/(prev[2]-r.p[2]); out.push({x:ranges[i],y:prev[1]+(r.p[1]-prev[1])*k,side:prev[0]+(r.p[0]-prev[0])*k,t:pt+(r.t-pt)*k,v:pv+(r.speed-pv)*k}); i++ } } return out }
// 영점 각: 조준선이 총구보다 sight(m) 높을 때, range 에서 조준선과 만나는 발사각
export function zeroAngle(spec,range,{atm=atmosphere(),sight=.045}={}){ let a=.0005; for(let i=0;i<12;i++){ const y=trajectory(spec,a,[range],{atm,h:1/480})[0]?.y??-9; const e=y-sight; if(Math.abs(e)<1e-5) break; a-=e/range } return a }
// 움직이는 표적까지의 발사 방향을 구한다: from 에서 target(+vel*t) 를 맞히는 단위 벡터와 비행 시간. (관측수의 계산, 자동 사수, 쉬움의 예상점에 쓴다)
export function solveAim(spec,from,target,vel=[0,0,0],{atm=atmosphere(),wind=[0,0,0],iter=6}={}){ let ax=0,ay=0,az=0,tof=0, dir=null; const W=typeof wind==='function'?wind:()=>wind;
  for(let k=0;k<iter;k++){ const tx=target[0]+vel[0]*tof, ty=target[1]+vel[1]*tof, tz=target[2]+vel[2]*tof; const dx=tx+ax-from[0], dy=ty+ay-from[1], dz=tz+az-from[2], L=Math.hypot(dx,dy,dz); dir=[dx/L,dy/L,dz/L];
    const D=Math.hypot(tx-from[0],ty-from[1],tz-from[2]), ux=(tx-from[0])/D, uy=(ty-from[1])/D, uz=(tz-from[2])/D; const r=new Round(spec,from,[dir[0]*spec.v0,dir[1]*spec.v0,dir[2]*spec.v0],atm); let pd=0, s=0; const pp=[0,0,0]; let pt=0;
    while(r.t<14){ pp[0]=r.p[0];pp[1]=r.p[1];pp[2]=r.p[2]; pt=r.t; pd=s; r.step(STEP,W(r.p,r.t)); s=(r.p[0]-from[0])*ux+(r.p[1]-from[1])*uy+(r.p[2]-from[2])*uz; if(s>=D) break; if(r.v[1]<0&&r.p[1]<Math.min(from[1],ty)-400) break }
    if(s<D) return {dir,tof:r.t,ok:false}; const q=(D-pd)/(s-pd); const hx=pp[0]+(r.p[0]-pp[0])*q, hy=pp[1]+(r.p[1]-pp[1])*q, hz=pp[2]+(r.p[2]-pp[2])*q; tof=pt+(r.t-pt)*q; const ex=tx-hx,ey=ty-hy,ez=tz-hz; ax+=ex; ay+=ey; az+=ez; if(k>1&&ex*ex+ey*ey+ez*ez<1e-4) break }
  return {dir,tof,ok:true} }
// 재질: res = 1cm 를 지날 때 잃는 에너지(J, .30 구경 기준), crit = 튕기기 시작하는 각도(도, 표면과 이루는 각), keep = 튕긴 뒤 남는 속도 비율
export const MATERIAL={
  dirt:{res:900,crit:7,keep:.35}, mud:{res:900,crit:5,keep:.3}, sand:{res:1100,crit:6,keep:.3}, snow:{res:60,crit:4,keep:.6}, grass:{res:900,crit:7,keep:.35}, ice:{res:420,crit:17,keep:.7}, water:{res:260,crit:6,keep:.6},
  stone:{res:5200,crit:19,keep:.55}, brick:{res:2100,crit:14,keep:.45}, concrete:{res:4600,crit:18,keep:.55}, wood:{res:95,crit:6,keep:.5}, tin:{res:900,crit:10,keep:.7}, metal:{res:9000,crit:22,keep:.62}, steel:{res:14000,crit:24,keep:.65}, cloth:{res:6,crit:0,keep:1}, sandbag:{res:260,crit:5,keep:.3}, body:{res:70,crit:0,keep:1}, glass:{res:140,crit:8,keep:.8}, straw:{res:12,crit:0,keep:1} };
// 맞은 면에서 무슨 일이 일어나는가. thick = 두께(m, 모르면 재질마다 어림값). 돌려주는 값: {kind:'stop'|'pass'|'ricochet', dir, speed}
const THICK={wood:.03,tin:.002,cloth:.004,glass:.004,straw:.15,snow:.4,water:9,brick:.2,stone:.5,concrete:.3,metal:.006,steel:.05,sandbag:.35,body:.22};
export function surfaceHit(round,normal,material,rnd=Math.random,thick){ const m=MATERIAL[material]||MATERIAL.dirt, v=round.v, s=round.speed, d=[v[0]/s,v[1]/s,v[2]/s]; let c=-(d[0]*normal[0]+d[1]*normal[1]+d[2]*normal[2]); if(c<0){ normal=[-normal[0],-normal[1],-normal[2]]; c=-c }
  const graze=Math.asin(Math.min(1,c))*180/Math.PI, cal=(round.spec.cal||7.62)/7.62;
  if(m.crit>0&&graze<m.crit*1.25){ const p=Math.min(1,Math.max(0,(m.crit*1.25-graze)/(m.crit*.55))); if(rnd()<p){ // 튕김: 나가는 각은 들어온 각보다 얕고, 방향이 조금 흩어진다
      const out=.35+.5*rnd(), r=[0,1,2].map(i=>d[i]+normal[i]*c*(1+out)+(rnd()-.5)*.09), L=Math.hypot(...r), keep=m.keep*(.85+.25*rnd()); return {kind:'ricochet',dir:r.map(x=>x/L),speed:s*keep,graze} } }
  const t=(thick??THICK[material]??1)/Math.max(.25,c), loss=m.res*t*100*cal*cal*(round.spec.ap?.35:1), e=round.energy; if(e>loss*1.05&&t<2){ const left=Math.sqrt(2*(e-loss)/round.spec.mass), w=Math.min(.12,.02+.16*loss/e); const r=d.map(x=>x+(rnd()-.5)*w), L=Math.hypot(...r); return {kind:'pass',dir:r.map(x=>x/L),speed:left,loss,graze} }
  return {kind:'stop',graze} }
// 옆바람 성분으로 본 바람 편류(밀)와 낙차(밀): 화면 표시용
// elev = 이미 구해 둔 영점 각(없으면 zero 로 구한다)
export function holdMil(spec,range,{atm=atmosphere(),cross=0,zero=200,sight=.045,elev}={}){ const a=elev??zeroAngle(spec,zero,{atm,sight}); const t=trajectory(spec,a,[range],{atm,wind:[cross,0,0]})[0]; if(!t) return {up:0,side:0,tof:0,drop:0}; return {up:-(t.y-sight)/range*1000,side:-t.side/range*1000,tof:t.t,v:t.v,drop:t.y-sight} }
