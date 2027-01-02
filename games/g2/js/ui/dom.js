// 화면을 만드는 작은 도구들. 모든 화면 파일이 같이 쓴다.
import {audio} from '../../shared/audio.js';

export const $ = (s, r=document) => r.querySelector(s);
export const $$ = (s, r=document) => [...r.querySelectorAll(s)];
export const clamp = (v, a, b) => v<a ? a : v>b ? b : v;
export const lerp = (a, b, k) => a+(b-a)*k;
export const pad2 = n => String(n).padStart(2,'0');
export const mmss = s => { s=Math.max(0,Math.ceil(s)); return Math.floor(s/60)+':'+pad2(s%60) };
export const comma = n => Math.round(n).toLocaleString('ko-KR');
export const sleep = ms => new Promise(r=>setTimeout(r,ms));

// h('button.btn.big#go', {onclick, style, 'aria-label'}, ...아이들)  아이는 문자열·요소·배열. {html:'…'} 로 안쪽 HTML.
export function h(spec, attrs, ...kids){
  const m = spec.match(/^([a-z0-9]*)(.*)$/i), el = document.createElement(m[1]||'div');
  for(const t of m[2].match(/[.#][^.#]+/g)||[]) t[0]==='.' ? el.classList.add(t.slice(1)) : (el.id=t.slice(1));
  if(attrs && (typeof attrs!=='object' || attrs instanceof Node || Array.isArray(attrs))){ kids.unshift(attrs); attrs=null }
  for(const k in attrs||{}){ const v=attrs[k]; if(v==null||v===false) continue;
    if(k==='html') el.innerHTML=v; else if(k==='style'&&typeof v==='object'){ for(const p in v) p.startsWith('--')?el.style.setProperty(p,v[p]):(el.style[p]=v[p]) }
    else if(k==='data') Object.assign(el.dataset,v); else if(k.startsWith('on')) el.addEventListener(k.slice(2),v); else el.setAttribute(k,v===true?'':v) }
  const add=k=>{ if(k==null||k===false) return; if(Array.isArray(k)) k.forEach(add); else el.append(k instanceof Node?k:document.createTextNode(k)) }; add(kids); return el;
}

// 단추: 닿는 즉시 눌린 모양과 소리, 뗄 때 실행. 목록을 끌어 넘기는 중이면 실행하지 않는다.
let fresh=0; /* 묻는 창이 막 떴을 때: 그보다 먼저, 또는 뜬 지 0.3초 안에 닿은 손가락은 받지 않는다. 빨리 두 번 누르거나 화면이 잠깐 멎은 사이에 누른 것이, 보지도 못한 물음에 답하지 않게 */
export function press(el, fn, {sfx='ui_tap', hold=false}={}){
  el.addEventListener('pointerdown', e=>{ if(e.button) return; audio.init(); if(el.classList.contains('off')){ audio.sfx('ui_deny'); return } el.classList.add('down'); if(sfx&&!hold) audio.sfx(sfx); });
  const up=()=>el.classList.remove('down');
  for(const n of ['pointerup','pointercancel','pointerleave']) el.addEventListener(n,up);
  el.addEventListener('click', e=>{ if(el.classList.contains('off')&&!el.dataset.offClick||e.timeStamp<fresh&&performance.now()<fresh+3000) return; fn(e) });
  return el;
}
export const button = (spec, attrs, fn, opt, ...kids) => press(h('button'+spec, {type:'button',...attrs}, ...kids), fn, opt);

// 굵게 띄울 낱말: mark('저 기관총부터', ['기관총']) → '저 <b>기관총</b>부터'
const esc = s => String(s).replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
// 우리 편과 지킬 분을 가리키는 낱말은 파랑으로(적 = 빨강, 우리 편 = 파랑 규칙). 한강의 '노 젓는 병사' 는 건너오는 적이므로 넣지 않는다. 모두 보기: node art/g2lead/marks.mjs keep|rest
const KEEP = /우리 편|우리 연대|학생들|사람들$|프랑스 병사들|^분대$|우리 짐꾼|우리 비행기|지게|피란민|시민|할머니|가족|들것|부상병|다친 사람|의무대|태극기 분대|마지막 분대(?! 뒤)|해병 넷|공병들|강뉴부대|호주 대대|튀르키예|나룻배|마지막 배|첫 트럭|셋째 트럭|마지막 한 사람|우리가 나갑니다|사람이 삽니다|총이 없습니다|쏘지 마|쏘지 않는다/;
export function markText(text, words=[]){ let out=esc(text); for(const w of [...new Set(words)].filter(Boolean).sort((a,b)=>b.length-a.length)) out=out.split(esc(w)).join((KEEP.test(w)?'<b class="k">':'<b>')+esc(w)+'</b>'); return out.replace(/\n/g,'<br>') }

// 숫자가 올라가는 연출. 화면이 사라지면 저절로 멈춘다.
export function countUp(el, to, {from=0, ms=900, fmt=comma, tick}={}){
  const t0=performance.now(); let last=-1; return new Promise(ok=>{ (function f(t){ const k=clamp((t-t0)/ms,0,1), v=from+(to-from)*(1-(1-k)**3), s=fmt(k<1?v:to); if(s!==last){ el.textContent=s; last=s; tick?.(k) } if(k<1&&el.isConnected) requestAnimationFrame(f); else { el.textContent=fmt(to); ok() } })(t0) });
}
// 글자를 한 자씩 치는 연출. 손을 대면 바로 끝까지 보인다.
export function typeOut(el, htmlText, {cps=34, sound=null}={}){
  el.innerHTML=htmlText; const walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT), nodes=[]; while(walker.nextNode()) nodes.push([walker.currentNode,walker.currentNode.data]); let n=0; const total=nodes.reduce((a,[,s])=>a+s.length,0);
  const show=k=>{ for(const [t,s] of nodes){ const c=Math.max(0,Math.min(s.length,k)); t.data=s.slice(0,c)+(c<s.length?'\u200b':''); k-=s.length } }; el.style.minHeight=el.offsetHeight+'px'; show(0);
  let done=false, t0=performance.now(), res; const p=new Promise(r=>res=r); const fin=()=>{ if(done) return; done=true; show(1e9); el.style.minHeight=''; res() };
  (function f(t){ if(done) return; if(!el.isConnected){ fin(); return } const k=Math.floor((t-t0)/1000*cps); if(k>n){ n=k; show(n); if(sound&&n%2===0) audio.sfx(sound,{vol:.35}) } if(n>=total) fin(); else requestAnimationFrame(f) })(t0);
  return {done:p, finish:fin, get over(){ return done }};
}
// 데스크톱에서도 손가락처럼 끌어 넘기게 한다.
export function dragScroll(el){
  // 창(window)에 다는 듣는이는 누르는 동안만 단다. 늘 달아 두면 떠난 화면이 통째로 메모리에 남는다
  let on=false, y0=0, s0=0, moved=0, v=0, ly=0, lt=0; const W=['pointermove','pointerup','pointercancel'];
  const mv=e=>{ if(e.type!=='pointermove'){ up(); return } const d=e.clientY-y0; moved=Math.max(moved,Math.abs(d)); if(moved>5){ el.scrollTop=s0-d; el.classList.add('dragging'); const dt=e.timeStamp-lt; if(dt>0){ v=(e.clientY-ly)/dt; ly=e.clientY; lt=e.timeStamp } } };
  const up=()=>{ for(const n of W) removeEventListener(n,mv); on=false; if(moved>5){ const eat=e=>{ e.stopPropagation(); e.preventDefault() }; addEventListener('click',eat,{capture:true,once:true}); setTimeout(()=>{ el.classList.remove('dragging'); removeEventListener('click',eat,{capture:true}) },0); (function f(){ if(on||Math.abs(v)<.02||!el.isConnected) return; el.scrollTop-=v*16; v*=.94; requestAnimationFrame(f) })() } };
  el.addEventListener('pointerdown',e=>{ if(e.pointerType!=='mouse'||e.button) return; on=true; y0=ly=e.clientY; s0=el.scrollTop; moved=0; v=0; lt=e.timeStamp; for(const n of W) addEventListener(n,mv) });
}
// 화면 안 알림 한 줄
let toastEl; export function toast(text, {ms=1900, kind=''}={}){ const root=$('#over'); toastEl?.remove(); toastEl=h('div.toast'+(kind?'.'+kind:''),h('span',text)); root.append(toastEl); const el=toastEl; setTimeout(()=>{ el.classList.add('out'); setTimeout(()=>el.remove(),260) },ms) }
// 물어보기 창(브라우저의 confirm 은 게시 환경에서 막힌다). ask({title,text,ok,no}) → true|false
export function ask({title, text, ok='확인', no='취소', danger=false, body}){
  return new Promise(res=>{ const close=v=>{ audio.sfx(v?'ui_confirm':'ui_back'); back.classList.add('out'); setTimeout(()=>back.remove(),180); res(v) };
    const back=h('div.sheet-back',h('div.sheet.plate',h('h3',title),text&&h('p',{html:markText(text)}),body,h('div.row',no&&button('.btn.ghost',{},()=>close(false),{sfx:null},no),button('.btn'+(danger?'.danger':''),{},()=>close(true),{sfx:null},ok)))); back._esc=()=>close(!no); $('#over').append(back); fresh=performance.now()+300; audio.sfx('ui_open') });
}
