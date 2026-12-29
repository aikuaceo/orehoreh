// 작은 도구 모음: 씨앗 난수, 보간, 용수철, 부드러운 잡음, 사건 알림.
export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,k)=>a+(b-a)*k;
export const smooth=(a,b,x)=>{ const t=clamp((x-a)/(b-a)); return t*t*(3-2*t) };
export const damp=(x,to,rate,dt)=>to+(x-to)*Math.exp(-rate*dt);              // 프레임 수와 상관없이 같은 속도로 다가간다
export const easeIO=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2, easeOut=t=>1-Math.pow(1-t,3), easeIn=t=>t*t*t;
export const DEG=Math.PI/180;
export const wrapAngle=a=>{ a=(a+Math.PI)%(Math.PI*2); return (a<0?a+Math.PI*2:a)-Math.PI };
export function dampAngle(a,to,rate,dt){ return a+wrapAngle(to-a)*(1-Math.exp(-rate*dt)) }
export function rng(seed=1){ let s=(typeof seed==='string'?[...seed].reduce((h,c)=>Math.imul(h^c.charCodeAt(0),16777619),2166136261):seed)>>>0; if(!s) s=0x9e3779b9;
  const r=()=>{ s=s+0x6D2B79F5|0; let t=Math.imul(s^s>>>15,1|s); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296 };
  r.get=()=>s; r.set=v=>{ s=v }; r.range=(a,b)=>a+(b-a)*r(); r.int=(a,b)=>Math.floor(a+(b-a+1)*r()); r.pick=a=>a[Math.floor(r()*a.length)]; r.chance=p=>r()<p;
  r.norm=()=>{ let u=0,v=0; while(!u) u=r(); while(!v) v=r(); return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v) }; r.fork=k=>rng((s^Math.imul(k+1,2654435761))>>>0); return r }
// 매끄러운 1차원 잡음 (-1..1). 손떨림, 바람, 카메라 흔들림에 쓴다.
const h1=n=>{ let x=Math.imul(n^0x5bd1e995,0x27d4eb2d); x^=x>>>15; x=Math.imul(x,0x85ebca6b); x^=x>>>13; return ((x>>>0)/4294967295)*2-1 };
export function noise1(t,seed=0){ const i=Math.floor(t), f=t-i, u=f*f*f*(f*(f*6-15)+10); return lerp(h1(i+seed*7919),h1(i+1+seed*7919),u) }
export const fbm1=(t,seed=0)=>noise1(t,seed)*.62+noise1(t*2.13,seed+11)*.27+noise1(t*4.7,seed+23)*.11;
// 감쇠 용수철: 반동, 기울기, 차체 흔들림
export class Spring{ constructor(k=120,c=14,x=0){ this.k=k; this.c=c; this.x=x; this.v=0; this.to=x }
  kick(v){ this.v+=v; return this } set(x){ this.x=this.to=x; this.v=0 }
  update(dt){ const n=Math.max(1,Math.ceil(dt/.008)), h=dt/n; for(let i=0;i<n;i++){ this.v+=(-this.k*(this.x-this.to)-this.c*this.v)*h; this.x+=this.v*h } return this.x } }
export function emitter(){ const map=new Map(); return {
  on(n,f){ if(!map.has(n)) map.set(n,new Set()); map.get(n).add(f); return ()=>map.get(n)?.delete(f) }, off(n,f){ map.get(n)?.delete(f) },
  emit(n,d){ const s=map.get(n); if(s) for(const f of [...s]) try{ f(d) }catch(e){ console.warn('[mission event '+n+']',e) } const a=map.get('*'); if(a) for(const f of [...a]) try{ f(n,d) }catch{} }, clear(){ map.clear() } } }
export const fmt=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]??'');
// 한국어 조사: josa('투구','을/를') -> '투구를'
export function josa(w,p){ const [a,b]=p.split('/'), c=w.charCodeAt(w.length-1), fin=c>=0xac00&&c<=0xd7a3?(c-0xac00)%28:0; if(p==='으로/로') return w+(fin&&fin!==8?a:b); return w+(fin?a:b) }
