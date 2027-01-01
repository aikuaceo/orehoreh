import {pace} from '../shared/pace.js';   // 맨 앞: 모든 그리기 고리에 1초 60장 상한과 열 조절이 걸린다
// 저격수 — 시작점. 화면을 바꾸고, 소리·저장·시험용 고리(window.__game)를 맡는다.
import '../shared/net.js'; import '../shared/back.js'; /* 주소로 연 놀이에서 전화기의 '뒤로'는 한 걸음만 */ import {createStage} from '../shared/orient.js';
import {audio} from '../shared/audio.js';
import {profile, save, onProfile, setMissions, setOrder, session, nextMission} from './data/profile.js';
import {$, h, toast, ask, sleep} from './ui/dom.js';
import {loadWar} from './ui/war.js';
import {loadArt} from './ui/photo.js';
import {ahead, hush} from './ui/ahead.js';

const Q=new URLSearchParams(location.search), stage=createStage($('#stage'),{mode:'portrait',wide:1.4}), ui=$('#ui'), over=$('#over'), canvas=$('#gl'); stage.onResize(s=>{ const H=s.h/s.u; s.el.style.setProperty('--sh',H.toFixed(1)); s.el.classList.toggle('low',H<720); s.el.classList.toggle('flat',H<640); s.el.classList.toggle('wide',s.wide); s.el.style.setProperty('--sw',(s.w/s.u).toFixed(1)) });   // --sh, --sw = 화면 높이와 너비(--u 로 몇 칸). low = 360x640 같은 낮은 화면, flat = 태블릿·가로로 든 전화기(590 안팎), wide = 접는 전화기의 안쪽(너비 650~800, 높이 722)
const SCREENS={ title:()=>import('./ui/title.js'), map:()=>import('./ui/map.js'), brief:()=>import('./ui/brief.js'), mission:()=>import('./ui/play.js'), result:()=>import('./ui/result.js'), armory:()=>import('./ui/armory.js'), town:()=>import('./ui/townscreen.js'), archive:()=>import('./ui/archive.js'), settings:()=>import('./ui/settings.js') };
const MUSIC={ title:'title', map:'map', brief:'briefing', armory:'briefing', town:'village', settings:null, archive:'memorial', result:null, mission:null };
// 첫 임무를 치르기 전에는 첫 화면의 노래를 지도와 브리핑까지 잇는다(처음 받는 양이 노래 두 곡만큼 준다)
const songOf=n=>(n==='map'||n==='brief')&&!Object.keys(profile.wins||{}).length?'title':MUSIC[n];

export const ctx={ Q, stage, ui, over, canvas, audio, profile, save, session, toast, ask, war:null, screen:null, name:'', params:null, go, back };
let busy=0, history=[]; pace.carry('g2',session);      // 함께하기를 몇 번 권했는지는 화면을 새로 열어도 이어서 센다

// 화면 바꾸기: go('map') / go('brief',{id:'g2-02'})
async function go(name, params={}, {replace=false}={}){
  const token=++busy; const mod=await SCREENS[name](); if(token!==busy) return;
  const old=ctx.screen, oldName=ctx.name; if(oldName==='mission'&&old?.m?.()) pace.fought();
  // 여덟 판마다, 임무나 결과 화면을 떠날 때 화면을 새로 연다(pace.js ⑤). 지도로 가든 바로 다시 하든 열리고 나면 거기서 그대로 잇는다. 새로 열리지 않으면 4초 뒤 하던 대로 간다
  if((name==='map'||name==='mission')&&(oldName==='result'||oldName==='mission')&&pace.stale){ const e=stage.el; e.style.transition='opacity .24s'; e.style.opacity=0; await sleep(250); if(pace.renew({name,params})) await sleep(4000); e.style.opacity=''; e.style.transition=''; if(token!==busy) return }
  if(old&&!replace&&oldName!=='mission'&&oldName!=='result') history.push([oldName,ctx.params]); if(name==='map'||name==='title') history.length=0;
  // 임무에서 임무로(다시 하기) 갈 때는 앞의 임무가 쥔 화면과 메모리를 먼저 놓는다
  if(old&&oldName==='mission'&&name==='mission'){ old.leave?.(); old.destroy?.(); old.destroy=old.leave=old.update=old.step=null }
  const s=await mod.default(ctx,params); if(token!==busy){ s.destroy?.(); return }
  if(old){ old.leave?.(); const e=old.el; e.classList.remove('in'); e.classList.add('out'); setTimeout(()=>{ old.destroy?.(); e.remove() },220) }
  ctx.screen=s; ctx.name=name; ctx.params=params; s.el.classList.add('in'); ui.append(s.el); if(songOf(name)) audio.music(songOf(name),{fade:1.6}); if(name!=='mission'&&name!=='title') audio.ambient(null); readAhead(); await s.enter?.(); return s;
}
// 읽고 고르는 동안 다음 임무의 파일을 미리 받는다('시작' 을 누른 뒤부터: 첫 화면만 보고 가는 사람의 데이터를 쓰지 않는다). 화면이 제 것을 받을 틈을 주고 시작하고, 임무를 열면 멈춘다
let aheadT=0; function readAhead(){ clearTimeout(aheadT); if(ctx.name==='mission'){ hush(); return } if(!['map','brief','result','armory','town'].includes(ctx.name)) return; aheadT=setTimeout(()=>{ const m=ctx.name==='brief'?ctx.war.mission(ctx.params?.id):nextMission(); if(m) ahead(m.battle) },1500) }
function back(){ if(ctx.screen?.back?.()) return; const p=history.pop(); audio.sfx('ui_back'); if(p){ const n=history.length; go(p[0],p[1],{replace:true}).then(()=>history.length=Math.min(history.length,n)) } else go(ctx.name==='map'?'title':'map',{},{replace:true}) }

// 매 프레임
let last=performance.now(), manual=false; function frame(t){ requestAnimationFrame(frame); const dt=Math.min(.1,(t-last)/1000); last=t; if(!manual&&!document.hidden) ctx.screen?.update?.(dt) } requestAnimationFrame(frame);
const sheets=()=>[...over.children].filter(e=>e.classList.contains('sheet-back'));      // 떠 있는 창들. 짧은 알림(toast)도 같은 자리에 늘 맨 뒤로 붙으므로 맨 끝 하나만 보면 창을 놓친다
addEventListener('keydown',e=>{ if(e.key==='Escape'&&ctx.name!=='mission'){ if(sheets().length) return; back() } });
addEventListener('pointerdown',()=>audio.init(),{capture:true}); for(const n of ['gesturestart','dblclick']) addEventListener(n,e=>e.preventDefault(),{passive:false}); document.addEventListener('contextmenu',e=>e.preventDefault());
const applySettings=()=>{ $('#stage').style.setProperty('--ts',profile.settings.textSize||1); pace.saver((profile.settings.fps||60)<=30) }; onProfile(applySettings); applySettings();

// 시험용 고리
const g=window.__game={ ready:false, get state(){ const s=ctx.screen; return {screen:ctx.name, params:ctx.params, profile:JSON.parse(JSON.stringify(profile)), session:{...session}, ...(s?.state?.()||{})} },
  /** 안드로이드 앱의 뒤로 가기. 떠 있는 창을 닫거나(멈춤 창이면 이어서 하기) 한 걸음 물러났으면 'shut', 제목이고 열린 것이 없으면 'title'(앱을 뒤로 보낸다), 물러날 곳이 없으면 'ask'(전화기의 '잠시 멈췄습니다' 창) */
  back(){ const top=()=>sheets().filter(e=>!e.classList.contains('out')).pop(), t=top(); if(t){ if(!t._esc) return 'ask'; t._esc(); return 'shut' } if(sheets().length) return 'shut'; if(ctx.name==='title') return 'title'; if(ctx.name==='mission'){ const s=ctx.screen; if(!s?.m?.()||s.state().ended) return 'ask'; s.back(); return top()?'shut':'ask' }
    if(!ctx.name) return ''; (document.activeElement||document.body).dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true,cancelable:true})); return 'shut' },
  async goto(id){ const [n,a]=String(id).split(':'); const w=ctx.war; let p={}; if(n==='brief'||n==='mission'||n==='result'){ const m=w.mission(a)||w.missions.find(x=>x.battle===a)||w.missions[0]; p={id:m.id, demo:n==='result'} } else if(n==='map'&&a) p={focus:a}; else if(a) p={tab:a,id:a}; $('#over').innerHTML=''; await go(n,p); await sleep(60); return true },
  step(ms,hz){ manual=true; if(ctx.screen?.step) ctx.screen.step(ms,hz); else for(let i=0;i<ms;i+=33) ctx.screen?.update?.(Math.min(33,ms-i)/1000); clearTimeout(g._m); g._m=setTimeout(()=>{ manual=false; last=performance.now() },400) }, autoplay(b){ g._auto=b; ctx.screen?.autoplay?.(b) }, win(){ return ctx.screen?.win?.() }, lose(){ return ctx.screen?.lose?.() }, stats(){ return ctx.screen?.stats?.()||{} }, ctx };

async function boot(){
  const artP=loadArt(); ctx.war=await loadWar(); await artP; setMissions(ctx.war.missions); setOrder(id=>ctx.war.byId(id)?.order||0);
  await Promise.race([document.fonts?.ready||0, sleep(2500)]); const first=Q.get('go'), again=pace.again(); if(again&&SCREENS[again.name]){ audio.init(); await go(again.name,again.params||{}) } else if(first){ await g.goto(first) } else await go('title'); g.ready=true;
}
boot().catch(e=>{ console.error(e); $('#ui').append(h('div.screen.canvasbg',{style:{alignItems:'center',justifyContent:'center'}},h('p','게임을 불러오지 못했습니다. 새로 고쳐 주세요.'))) });
