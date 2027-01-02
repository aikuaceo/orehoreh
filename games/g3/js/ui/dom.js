// 화면 조각을 만드는 작은 도구. h('div.card.big',{onclick},[…]) 꼴로 쓴다.
import {audio} from '../../shared/audio.js';
import {TX} from './words_muin.js'; import {glyph} from './art_muin.js'; /* kit */
export const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
export function h(sel,props,...kids){
  const m=sel.split(/(?=[.#])/), el=document.createElement(/^[.#]/.test(m[0])?'div':m.shift());
  for(const p of m) p[0]==='#'?el.id=p.slice(1):el.classList.add(p.slice(1));
  if(props&&(typeof props!=='object'||props.nodeType||Array.isArray(props))){ kids.unshift(props); props=null }
  for(const k in props||{}){ const v=props[k]; if(v==null||v===false) continue;
    if(k==='style'&&typeof v==='object'){ for(const s in v) s.startsWith('--')?el.style.setProperty(s,v[s]):el.style[s]=v[s] }
    else if(k==='html') el.innerHTML=v; else if(k==='tap') tap(el,v); else if(k.startsWith('on')) el.addEventListener(k.slice(2),v);
    else if(k==='data') Object.assign(el.dataset,v); else if(k in el&&k!=='list') el[k]=v; else el.setAttribute(k,v===true?'':v) }
  add(el,kids); return el }
export function add(el,kids){ for(const c of [kids].flat(9)) if(c!=null&&c!==false) el.append(c.nodeType?c:document.createTextNode(TX(c))/* kit */); return el }
export const clear=el=>{ el.replaceChildren(); return el };
/** u 단위를 CSS 값으로 */
export const u=n=>`calc(${n}*var(--u))`;
/** 도화지의 배율. 편 폴드처럼 큰 화면에서도 화소가 상한을 넘지 않게 shared/pace.js 가 정한다. max 는 이 도화지만의 상한 */
export const dprOf=(w,h,cap=2,max)=>globalThis.__pace?globalThis.__pace.dpr(w,h,cap,max):Math.min(cap,globalThis.devicePixelRatio||1);

// 누르면 곧바로 반응하고(소리·눌림), 손을 뗄 때 일이 일어난다. 목록을 끌면 눌림이 취소된다.
let quiet=0; /** 덮고 있던 화면(이야기)이 막 걷힌 직후에는 잠깐 누름을 받지 않는다: '건너뛰기'를 잇달아 누르던 손이 그 밑에서 드러난 단추까지 누르지 않게 */ export const quietTaps=(ms=300)=>{ quiet=performance.now()+ms };
let pressed=null; export const cancelPress=()=>{ if(pressed){ pressed.el.classList.remove('press'); pressed.dead=true; pressed=null } };
export function tap(el,fn,{sound='ui_tap'}={}){ el.classList.add('hit'); el._tap=fn; el._snd=el._snd||sound; if(!el.hasAttribute('role')&&el.tagName!=='BUTTON') el.setAttribute('role','button'); return el }
/** 화면 전체를 누르는 곳으로 쓴다(이야기, 여는 장면): 어디를 누르든 떼는 때에 한 번. 손가락이 미끄러지거나, 다른 손가락이 이미 닿아 있거나, 누르는 사이에 글이 바뀌어도 놓치지 않는다. 제 단추(.hit)와 겹쳐 뜬 창(skip)은 뺀다 */
export function tapAll(el,fn,skip='.slog'){ const on=new Set(); let at=-1e9; const off=e=>{ const was=on.delete(e.pointerId); if(!on.size) el.classList.remove('tch'); return was };
  el.addEventListener('pointerdown',e=>{ if(e.button>0||e.target.closest?.('.hit,'+skip)) return; on.add(e.pointerId); el.classList.add('tch') }); el.addEventListener('pointercancel',off);
  el.addEventListener('pointerup',e=>{ if(!off(e)||e.timeStamp-at<90) return; at=e.timeStamp; fn(e) }); return el }
addEventListener('pointerdown',e=>{ audio.init(); const el=e.target.closest?.('.hit'); if(!el||el.disabled||!el._tap||e.timeStamp<quiet&&performance.now()<quiet+3000 /* 손가락이 닿은 때로 본다: 화면이 멎은 사이에 누른 것도 걸러진다 */) return; pressed={el,id:e.pointerId}; el.classList.add('press'); audio.sfx(el.dataset.snd||el._snd) },{capture:true});
addEventListener('pointerup',e=>{ const p=pressed; pressed=null; if(!p) return; p.el.classList.remove('press'); if(p.dead||p.id!==e.pointerId) return; const t=document.elementFromPoint(e.clientX,e.clientY); if(t&&(t===p.el||p.el.contains(t)||t.contains(p.el))) p.el._tap(e,p.el) },{capture:true});
addEventListener('pointercancel',cancelPress,{capture:true});
addEventListener('contextmenu',e=>e.preventDefault()); addEventListener('dragstart',e=>e.preventDefault());

// ── 아이콘 (assets/ui/icons.webp 한 장)
/** 그림판마다 어느 칸에 무엇이 있는지 적은 표(assets/ui/ui.json): icons digits faces skills scenes pv */
let UI=null; export const uiMeta=k=>(UI||=fetch('./assets/ui/ui.json').then(r=>r.json()).catch(()=>({}))).then(o=>o[k]||null);
let IC={cols:10,rows:8,names:[]}; export async function loadIcons(){ IC=await uiMeta('icons')||IC; const s=document.documentElement.style; s.setProperty('--ics','url('+new URL('./assets/ui/icons.webp',document.baseURI).href+')'); s.setProperty('--icw',IC.cols*100+'%'); s.setProperty('--ich',IC.rows*100+'%') }
export function icon(name,size,color){ const i=Math.max(0,IC.names.indexOf(name)); const el=h('i.ic',{style:{'--x':(i%IC.cols)/(IC.cols-1)*100+'%','--y':Math.floor(i/IC.cols)/(IC.rows-1)*100+'%'}}); if(size) el.style.fontSize=u(size); if(color) el.style.color=color; el.dataset.ic=name; glyph(el,name); /* kit */ return el }
export function setIcon(el,name){ const i=Math.max(0,IC.names.indexOf(name)); el.style.setProperty('--x',(i%IC.cols)/(IC.cols-1)*100+'%'); el.style.setProperty('--y',Math.floor(i/IC.cols)/(IC.rows-1)*100+'%') }
/** 먹 단추 */
export const btn=(label,fn,{cls='',ic,sound,...p}={})=>{ const b=h('button.b1'+(cls?'.'+cls.split(' ').join('.'):''),{...p},ic?icon(ic,16):null,h('span',label)); return tap(b,fn,{sound:sound||'ui_confirm'}) };
export const resTag=(kind,ic)=>h('span.res.'+kind,icon(ic||kind),h('span.num','0'));

/** 숫자를 우리 식으로: 12345678 → 1234만5678 */
export function fmt(n){ n=Math.floor(n); if(n<10000) return n.toLocaleString('ko-KR'); const e=Math.floor(n/1e8), m=Math.floor(n%1e8/1e4), r=n%1e4; if(e) return e+'억'+(m?m+'만':''); return m+'만'+(m<1000&&r?r:'') }
export const pct=(v,d=0)=>(v*100).toFixed(d)+'%';
export const clamp=(v,a,b)=>v<a?a:v>b?b:v, lerp=(a,b,t)=>a+(b-a)*t;
/** 받침에 따라 조사를 고른다: josa('무명','은','는') */
export function josa(w,a,b){ const c=w.charCodeAt(w.length-1)-0xac00; const f=c>=0&&c<11172?c%28:0; if(a==='으로') return w+(f&&f!==8?'으로':'로'); return w+(f?a:b) }
export const timeText=s=>{ s=Math.max(0,Math.floor(s)); const p=n=>String(n).padStart(2,'0'); return p(Math.floor(s/3600))+':'+p(Math.floor(s/60)%60)+':'+p(s%60) };

// ── 끌어서 넘기기: 돌려 세운 화면에서도 방향이 맞도록 stage.toLocal 로 직접 움직인다
export function scroller(el,stage,{axis='y',onMove}={}){
  let p=null,v=0,raf=0; const get=()=>axis==='y'?el.scrollTop:el.scrollLeft, set=n=>{ axis==='y'?el.scrollTop=n:el.scrollLeft=n; onMove?.(get()) };
  el.classList.add('scr'); if(axis==='x') el.classList.add('x');
  const stop=()=>{ cancelAnimationFrame(raf); raf=0 };
  // 창에 다는 듣는이는 누르고 있는 동안만 단다. 달아 둔 채로 두면 화면을 닫은 뒤에도 그 화면이 통째로 메모리에 남는다(두루마리 한 번에 요소 850개)
  const off=()=>{ removeEventListener('pointermove',mv,true); removeEventListener('pointerup',end,true); removeEventListener('pointercancel',end,true) };
  el.addEventListener('pointerdown',e=>{ stop(); off(); const q=stage.toLocal(e.clientX,e.clientY); p={id:e.pointerId,q0:axis==='y'?q.y:q.x,q:axis==='y'?q.y:q.x,s:get(),t:performance.now(),on:false}; v=0; addEventListener('pointermove',mv,true); addEventListener('pointerup',end,true); addEventListener('pointercancel',end,true) });
  const mv=e=>{ if(!p||p.id!==e.pointerId) return; if(!el.isConnected){ p=null; off(); return } const a=stage.toLocal(e.clientX,e.clientY), q=axis==='y'?a.y:a.x; if(!p.on){ if(Math.abs(q-p.q0)<6*stage.u) return; p.on=true; cancelPress() } const n=performance.now(), d=q-p.q; v=v*.6+.4*(d/Math.max(1,n-p.t)); p.q=q; p.t=n; set(get()-d) };
  const end=e=>{ if(!p||p.id!==e.pointerId) return; off(); const on=p.on; p=null; if(!on) return; let l=performance.now(); const go=()=>{ const n=performance.now(), dt=Math.min(40,n-l); l=n; set(get()-v*dt); v*=Math.pow(.995,dt); if(Math.abs(v)>.02&&el.isConnected) raf=requestAnimationFrame(go); else raf=0 }; raf=requestAnimationFrame(go) };
  el.addEventListener('wheel',e=>{ stop(); if(axis==='x'){ set(get()+(e.deltaY||e.deltaX)); e.preventDefault() } else requestAnimationFrame(()=>onMove?.(get())) },{passive:false});
  return {to:(n,smooth)=>{ stop(); if(!smooth) return set(n); const a=get(), t0=performance.now(), D=520; const go=()=>{ const t=clamp((performance.now()-t0)/D,0,1), e=1-Math.pow(1-t,3); set(a+(n-a)*e); if(t<1&&el.isConnected) raf=requestAnimationFrame(go) }; raf=requestAnimationFrame(go) },get,stop} }
/** 누르고 있으면 되풀이 */
export function hold(el,fn,{first=380,every=70,sound='ui_tap'}={}){ let t=0,n=0; const stop=()=>{ clearTimeout(t); t=0 }; tap(el,()=>{ if(!n) fn(1); n=0 },{sound}); el.addEventListener('pointerdown',()=>{ n=0; stop(); const go=()=>{ if(!el.isConnected||!el.classList.contains('press')) return; n++; fn(n); t=setTimeout(go,Math.max(28,every-n)) }; t=setTimeout(go,first) }); for(const k of ['pointerup','pointercancel','pointerleave']) el.addEventListener(k,stop); return el }
