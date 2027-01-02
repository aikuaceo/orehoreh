// 게임 전체가 함께 쓰는 자리: 무대, 전장, 화면 이동, 알림.
import {h,icon,btn,fmt,tap,resTag,quietTaps} from './dom.js'; import {P,onProfile} from '../data/profile.js'; import {audio} from '../../shared/audio.js';
export const app={stage:null,field:null,chapter:null,screens:{},root:null,params:new URLSearchParams(location.search)};
export const sfx=(n,o)=>audio.sfx(n,o);
/** 떠 있는 알림을 모두 거둔다. 결과와 기록 앞에서는 아무것도 덮지 않는다 */
export const hush=()=>document.getElementById('toast')?.replaceChildren();
export function toast(text,{kind='',ic,ms=1900}={}){ const box=document.getElementById('toast'); if(!box) return; for(const e of box.children) if(e._q===text&&!e.classList.contains('out')) return; while(box.children.length>2) box.firstChild.remove(); const t=h('div.t'+(kind?'.'+kind:''),ic?icon(ic,15):null,ic?' ':null,text); t._q=text; box.append(t); setTimeout(()=>t.classList.add('out'),ms); setTimeout(()=>t.remove(),ms+450) }

// ── 화면(메뉴) 이동. 등록: app.screens.growth={full,dark,title,sub,mount(el,params,api)}
const st=[], UP=new Set(['village','growth','arts','gear','party']); const layer=()=>document.getElementById('menu');
/* 싸움터 위에 무엇이든 떠 있으면 싸움을 세운다(잠시 멈춤·차림표·설정 같은 작은 창도). 온 화면을 덮으면 그리지도 않는다.
   app.held: 이야기와 결과 화면이 덮고 있는 동안(main.js under). 그때 연 화면은 그 위에 뜨고(.peek), 닫아도 뒤의 싸움터를 다시 켜지 않는다 */
let hushed=false;
const cover=()=>{ const f=app.field, full=st.some(s=>s.def.full), any=st.length>0, held=!!app.held, stop=any&&!held&&app.root.classList.contains('field');
  f?.setRender?.(!full&&!held); f?.setStill?.(full||held||stop); f?.setDim?.(any&&!full?.55:1); if(f&&stop&&!full) f.draw?.(); /* 멈춘 채 어두워진 한 장 */
  const quiet=stop&&!full; /* 온 화면을 덮은 화면(장비·마을)은 제 소리를 낸다: 그때는 죽이지 않는다 */ if(quiet!==hushed){ hushed=quiet; audio.pause?.(quiet) }
  app.root.classList.toggle('covered',full); app.root.classList.toggle('menu',any); app.root.classList.toggle('peek',any&&held); app.root.classList.toggle('stopped',stop&&!full);
  if(!any){ const fn=app.navEmpty; app.navEmpty=null; fn?.() } };
/* 잠시 멈춤 창에서 연 화면은 그 창 위에 얹힌다: 닫으면(뒤로·집) 멈춤 창으로 돌아오고, 싸움은 '이어서 싸우기'를 눌러야 이어진다 */
const keep=()=>st[0]?.name==='pause'?1:0, again=()=>{ try{ st[st.length-1]?.api?.back?.() }catch(e){ console.warn(e) } };
export const nav={
  get top(){ return st[st.length-1]?.name||null }, get open_(){ return st.length>0 },
  open(name,params={}){ const [id,arg]=name.split(':'); const def=app.screens[id]; if(!def) return; if(arg) params={...params,tab:arg}; const cur=st[st.length-1]; if(cur&&cur.name===id&&!def.again){ cur.api?.show?.(params); return } app.guide?.end(); if(def.full) while(st.length>keep()) this._drop(); audio.sfx('ui_open');
    const el=def.full?h('div.full'+(def.dark?'.dk':'')+'.s-'+id):h('div.layer.s-'+id,{style:{pointerEvents:'auto'}}); const s={name:id,def,el,params}; st.push(s); layer().append(el);
    if(def.full&&def.bar!==false) el.append(topbar(def,params)); if(!def.full&&def.veil!==false){ const v=h('div.veil'); v._tap=null; v.addEventListener('pointerup',e=>{ if(e.target===v&&!def.stay) this.back() }); el.append(v) }
    s.api=def.mount(el,params)||{}; cover(); return s.api },
  /** 싸우다 살펴볼 화면(UP)을 바로 열 때: 멈춤 창을 먼저 깔고 그 위에 얹는다. 닫으면 멈춤 창이고, 싸움은 '이어서 싸우기'를 눌러야 이어진다. 이야기와 결과 화면 위에서는 app.pause 가 아무 일도 하지 않는다 */
  look(name,params){ if(UP.has(name.split(':')[0])&&st[0]?.name!=='pause'&&!app.held){ while(st.length) this._drop(); app.pause?.() } return this.open(name,params) },
  _drop(){ const s=st.pop(); if(!s) return; try{ s.api?.unmount?.() }catch(e){ console.warn(e) } s.el.remove() },
  back(){ if(!st.length) return; audio.sfx('ui_back'); this._drop(); again(); cover() }, home(){ if(!st.length) return; audio.sfx('ui_back'); while(st.length>keep()) this._drop(); again(); cover() }, closeAll(){ while(st.length) this._drop(); cover() },
  tick(dt){ for(const s of st) s.api?.tick?.(dt) },
  /** 다른 곳에서 싸움터의 멈춤을 건드린 뒤(다른 앱에 다녀옴): 떠 있는 화면에 맞춰 다시 맞춘다 */ sync(){ hushed=false; cover() },
};
export function topbar(def,params){ const r=h('div.top',tap(h('button.back',icon('back',22)),()=>nav.back(),{sound:'ui_back'}),h('h1',def.title),def.sub?h('div.sub',def.sub):null,h('div.sp'),...(def.res||['meok','ssal']).map(k=>{ const t=resTag(k); t.dataset.res=k; return t }),tap(h('button.homeb',icon('home',20)),()=>nav.home(),{sound:'ui_back'})); fillRes(r); return r }
export function fillRes(root=document){ for(const e of root.querySelectorAll('[data-res]')){ const v=fmt(P.res[e.dataset.res]||0), n=e.querySelector('.num'); if(n.textContent!==v) n.textContent=v } }
onProfile(()=>requestAnimationFrame(()=>fillRes()));
/** 확인 창 */
export function ask({title,text,yes='네',no='아니요',red}){ return new Promise(ok=>{ const el=h('div.layer',{style:{pointerEvents:'auto',zIndex:70}}); el.dataset.ask=1; const end=v=>{ removeEventListener('keydown',esc,true); el.remove(); ok(v) }, esc=e=>{ if(e.key!=='Escape') return; e.preventDefault(); e.stopImmediatePropagation(); end(!no) }; addEventListener('keydown',esc,true); /* Esc 는 '아니요'. 뒤에 깔린 화면이 대신 닫히지 않는다 */ el.append(h('div.veil'),h('div.pop',h('div.sheet',h('div.in',{style:{width:'calc(270*var(--u))',textAlign:'center'}},h('div.song',{style:{fontSize:'calc(18*var(--t))',margin:'calc(4*var(--u)) 0 calc(8*var(--u))'}},title),text?h('div.bat',{style:{fontSize:'calc(13*var(--t))',color:'var(--ink2)',marginBottom:'calc(14*var(--u))'}},text):null,h('div',{style:{display:'flex',gap:'calc(10*var(--u))',justifyContent:'center',paddingBottom:'calc(4*var(--u))'}},no?btn(no,()=>end(false),{cls:'p s'}):null,btn(yes,()=>end(true),{cls:(red?'r ':'')+'s'})))))); app.root.append(el); quietTaps() /* 빨리 두 번 누른 것이 보지도 못한 물음에 답하지 않게 */ }) }
