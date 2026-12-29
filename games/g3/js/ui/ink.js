// 먹이 스며드는 연출. 그림마다 '언제 먹이 닿았는지'(R 채널=시간, 알파=짙기)를 함께 담아 두고, 시간에 따라 드러낸다.
const cache=new Map();
export function loadImg(url){ if(!cache.has(url)) cache.set(url,new Promise(ok=>{ const im=new Image(); im.onload=()=>ok(im); im.onerror=()=>ok(null); im.src=url })); return cache.get(url) }
export async function loadInk(url){ const key='ink:'+url; if(cache.has(key)) return cache.get(key); const p=(async()=>{ const im=await loadImg(url); if(!im) return null; const w=im.naturalWidth,h=im.naturalHeight, c=document.createElement('canvas'); c.width=w; c.height=h; const x=c.getContext('2d',{willReadFrequently:true}); x.drawImage(im,0,0); let d; try{ d=x.getImageData(0,0,w,h).data }catch{ return null }
  const n=w*h, T=new Uint8Array(n), A=new Uint8Array(n), cnt=new Uint32Array(257); for(let i=0;i<n;i++){ T[i]=d[i*4]; A[i]=d[i*4+3]; if(A[i]>3) cnt[T[i]+1]++ } for(let i=0;i<256;i++) cnt[i+1]+=cnt[i]; const ord=new Uint32Array(cnt[256]), pos=cnt.slice(); for(let i=0;i<n;i++) if(A[i]>3) ord[pos[T[i]]++]=i; return {w,h,T,A,ord,cnt} })(); cache.set(key,p); return p }
/** 캔버스에 붓질이 차례로 나타난다. k 는 0..1 */
export class Reveal{
  constructor(canvas,ink,{color=[23,19,15]}={}){ this.c=canvas; this.i=ink; canvas.width=ink.w; canvas.height=ink.h; this.x=canvas.getContext('2d'); this.d=this.x.createImageData(ink.w,ink.h); const p=this.d.data; for(let i=0;i<p.length;i+=4){ p[i]=color[0]; p[i+1]=color[1]; p[i+2]=color[2] } this.at=0; this.wet=10 }
  clear(){ const p=this.d.data; for(let i=3;i<p.length;i+=4) p[i]=0; this.at=0; this.x.putImageData(this.d,0,0) }
  draw(k){ const {ord,cnt,T,A}=this.i, p=this.d.data, t=k*(255+this.wet), a=Math.max(0,Math.floor(this.at-this.wet-1)), b=Math.min(256,Math.ceil(t)); if(b<=a) return; for(let q=cnt[a];q<cnt[b];q++){ const i=ord[q], m=(t-T[i])/this.wet; p[i*4+3]=m>=1?A[i]:m<=0?0:A[i]*m } this.at=t; this.x.putImageData(this.d,0,0) }
  /** ms 동안 써 내려간다 */
  play(ms=1200,{ease=t=>t,from=0,to=1}={}){ if(from===0) this.clear(); const t0=performance.now(); return new Promise(ok=>{ const go=()=>{ const k=Math.min(1,(performance.now()-t0)/ms); this.draw(from+(to-from)*ease(k)); if(k<1&&this.c.isConnected!==false) requestAnimationFrame(go); else ok() }; go() }) }
}
// ── 장면 넘기기: 큰 붓이 화면을 덮고, 덮인 사이에 장면을 바꾼 뒤, 다시 걷힌다
let W=null,wc=null,busy=null; export async function setupWipe(canvas){ wc=canvas; const ink=await loadInk('./assets/ui/wipe.webp'); if(!ink){ return } wc.width=ink.w; wc.height=ink.h; W={ink,x:wc.getContext('2d'),d:null}; W.d=W.x.createImageData(ink.w,ink.h); const p=W.d.data; for(let i=0;i<p.length;i+=4){ p[i]=20; p[i+1]=16; p[i+2]=13 } wc.style.display='none' }
function paint(k,out){ const {T}=W.ink, p=W.d.data, t=k*290, n=T.length; for(let i=0;i<n;i++){ let m=(t-T[i])/22; m=m<0?0:m>1?1:m; p[i*4+3]=out?255-m*255:m*255 } W.x.putImageData(W.d,0,0) }
const run=(ms,out)=>new Promise(ok=>{ const t0=performance.now(); const go=()=>{ const k=Math.min(1,(performance.now()-t0)/ms); paint(k,out); k<1?requestAnimationFrame(go):ok() }; go() });
export async function wipe(mid,{inMs=380,outMs=460,quick=false}={}){ if(!W||quick||window.__fast){ await mid?.(); return } while(busy) await busy; let done; busy=new Promise(r=>done=r); try{ wc.style.display='block'; wc.classList.add('on'); await run(inMs,false); await mid?.(); await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))); wc.classList.remove('on'); await run(outMs,true) } finally { wc.style.display='none'; wc.classList.remove('on'); busy=null; done() } }
