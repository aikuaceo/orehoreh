// 게임 전체가 함께 쓰는 자리: 무대, 전장, 화면 이동, 알림.
import {h,icon,btn,fmt,tap,resTag} from './dom.js'; import {P,onProfile} from '../data/profile.js'; import {audio} from '../../shared/audio.js';
export const app={stage:null,field:null,chapter:null,screens:{},root:null,params:new URLSearchParams(location.search)};
export const sfx=(n,o)=>audio.sfx(n,o);
/** 떠 있는 알림을 모두 거둔다. 결과와 기록 앞에서는 아무것도 덮지 않는다 */
export const hush=()=>document.getElementById('toast')?.replaceChildren();
export function toast(text,{kind='',ic,ms=1900}={}){ const box=document.getElementById('toast'); if(!box) return; for(const e of box.children) if(e._q===text&&!e.classList.contains('out')) return; while(box.children.length>2) box.firstChild.remove(); const t=h('div.t'+(kind?'.'+kind:''),ic?icon(ic,15):null,ic?' ':null,text); t._q=text; box.append(t); setTimeout(()=>t.classList.add('out'),ms); setTimeout(()=>t.remove(),ms+450) }

// ── 화면(메뉴) 이동. 등록: app.screens.growth={full,dark,title,sub,mount(el,params,api)}
const st=[]; const layer=()=>document.getElementById('menu');
const cover=()=>{ const f=app.field, full=st.some(s=>s.def.full), any=st.length>0; f?.setRender?.(!full); f?.setStill?.(full); f?.setDim?.(any&&!full?.55:1); app.root.classList.toggle('covered',full); app.root.classList.toggle('menu',any) };
export const nav={
  get top(){ return st[st.length-1]?.name||null }, get open_(){ return st.length>0 },
  open(name,params={}){ const [id,arg]=name.split(':'); const def=app.screens[id]; if(!def) return; if(arg) params={...params,tab:arg}; const cur=st[st.length-1]; if(cur&&cur.name===id&&!def.again){ cur.api?.show?.(params); return } app.guide?.end(); if(def.full) while(st.length) this._drop(); audio.sfx('ui_open');
    const el=def.full?h('div.full'+(def.dark?'.dk':'')+'.s-'+id):h('div.layer.s-'+id,{style:{pointerEvents:'auto'}}); const s={name:id,def,el,params}; st.push(s); layer().append(el);
    if(def.full&&def.bar!==false) el.append(topbar(def,params)); if(!def.full&&def.veil!==false){ const v=h('div.veil'); v._tap=null; v.addEventListener('pointerup',e=>{ if(e.target===v) this.back() }); el.append(v) }
    s.api=def.mount(el,params)||{}; cover(); return s.api },
  _drop(){ const s=st.pop(); if(!s) return; try{ s.api?.unmount?.() }catch(e){ console.warn(e) } s.el.remove() },
  back(){ if(!st.length) return; audio.sfx('ui_back'); this._drop(); cover() }, home(){ if(!st.length) return; audio.sfx('ui_back'); while(st.length) this._drop(); cover() }, closeAll(){ while(st.length) this._drop(); cover() },
  tick(dt){ for(const s of st) s.api?.tick?.(dt) },
};
export function topbar(def,params){ const r=h('div.top',tap(h('button.back',icon('back',22)),()=>nav.back(),{sound:'ui_back'}),h('h1',def.title),def.sub?h('div.sub',def.sub):null,h('div.sp'),...(def.res||['meok','ssal']).map(k=>{ const t=resTag(k); t.dataset.res=k; return t }),tap(h('button.homeb',icon('home',20)),()=>nav.home(),{sound:'ui_back'})); fillRes(r); return r }
export function fillRes(root=document){ for(const e of root.querySelectorAll('[data-res]')){ const v=fmt(P.res[e.dataset.res]||0), n=e.querySelector('.num'); if(n.textContent!==v) n.textContent=v } }
onProfile(()=>requestAnimationFrame(()=>fillRes()));
/** 확인 창 */
export function ask({title,text,yes='네',no='아니요',red}){ return new Promise(ok=>{ const el=h('div.layer',{style:{pointerEvents:'auto',zIndex:70}}); const end=v=>{ el.remove(); ok(v) }; el.append(h('div.veil'),h('div.pop',h('div.sheet',h('div.in',{style:{width:'calc(270*var(--u))',textAlign:'center'}},h('div.song',{style:{fontSize:'calc(18*var(--t))',margin:'calc(4*var(--u)) 0 calc(8*var(--u))'}},title),text?h('div.bat',{style:{fontSize:'calc(13*var(--t))',color:'var(--ink2)',marginBottom:'calc(14*var(--u))'}},text):null,h('div',{style:{display:'flex',gap:'calc(10*var(--u))',justifyContent:'center',paddingBottom:'calc(4*var(--u))'}},no?btn(no,()=>end(false),{cls:'p s'}):null,btn(yes,()=>end(true),{cls:(red?'r ':'')+'s'})))))); app.root.append(el) }) }
