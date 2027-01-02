// 임무 화면: 엔진을 불러 HUD 를 붙이고, 멈춤·안내·끝을 맡는다.
import {h, $, press, button, sleep, ask, toast} from './dom.js';
import {icon} from './icons.js';
import {createHUD} from './hud.js';
import {loadout, applyResult, profile, save, fell, countFall} from '../data/profile.js';
import {createTutorial, createHint} from './tutorial.js';
import {RIFLES, supportsFor} from '../data/growth.js';
import {photoEl} from './photo.js';
import {TIPS, END, pick} from '../data/story.js';
import {quality, startScale, startHalf, keepScale} from './quality.js';
import {watchGl} from './gl.js';

let once=0;                                                                /* 조용히 다시 열어 본 횟수 */
export default async function play(ctx, {id}){
  const {stage, canvas, audio, war}=ctx, set=profile.settings, mission=war.mission(id)||war.missions[0], battle=war.byId(mission.battle);
  const el=h('div.screen.play',{style:{background:'transparent'}}); let m=null, hud=null, ended=false, paused=false, tut=null, auto=!!window.__game?._auto, dead=false, endInfo=null;
  hud=createHUD({stage, settings:set, ball:profile.skills?.ballistics|0, onPause:()=>pause()}); el.append(hud.el);
  const cover=h('div.loading',photoEl('div.bg',mission,battle,{asp:390/844,km:60}),h('div.ld',h('span.typed',battle.date.label),h('h2',mission.name||battle.short),h('span.typed',battle.place),h('div.ldtip',h('span.leon',{style:{backgroundImage:'url(./shared/img/leon_face.jpg)'}}),h('span',pick(TIPS,profile.plays+mission.id.charCodeAt(mission.id.length-1)))),h('div.ldbar',h('i')))); el.append(cover);
  const Q=ctx.Q.get('q')||quality(), vp=()=>({w:stage.w,h:stage.h,u:stage.u,dpr:Math.min(devicePixelRatio||1,Q==='low'?1.25:2)});
  // 임무를 켠 화면판(canvas)은 다시 쓰지 않는다: 떠날 때 새것으로 바꾸고 앞의 WebGL 을 놓아준다
  let started=false; const letGo=()=>{ if(!m?.manual&&m?.gfx&&(m.fightT>25||m.gfx.scale<=.55)) keepScale(m.gfx.scale,m.gfx.half); try{ m?.destroy() }catch{} if(!m?.gone) try{ (m?.gfx?.renderer||m?.renderer)?.forceContextLoss?.() }catch{} };
  async function load(){
    started=true; canvas.hidden=false; const mock=ctx.Q.get('mock'); const mod=await (mock?import('./mock.js'):import('../mission.js'));
    const bar=$('.ldbar i',cover), prog=k=>bar.style.transform=`scaleX(${k})`; prog(.15);
    m=await mod.createMission({canvas, left:()=>dead, mission:{...mission,supports:supportsFor(mission.supports||loadout().support,profile.supports),place:battle.place,date:battle.date.label}, loadout:loadout(), settings:{difficulty:set.difficulty,ease:fell(mission.id),quality:Q, startScale:startScale(), startHalf:startHalf(),bulletcam:set.bulletcam||'always',fps:set.fps||60,sens:1,invert:false,leftHand:set.leftHand,seed:+ctx.Q.get('seed')||undefined}, viewport:vp(), toLocal:stage.toLocal, input:false, audio, onProgress:prog});
    if(dead){ letGo(); return } prog(1); hud.bind(m,{kind:mission.kind}); m.on('intro',o=>hud.introCap({place:battle.place,date:battle.date.label,...o})); m.on('introLine',o=>hud.introCap(o)); m.on('end',finish);
    await sleep(120); cover.classList.add('gone'); setTimeout(()=>cover.remove(),500); m.start(); if(!auto&&!ctx.Q.get('notut')){ const rifle=mission.weaponFree||!mission.weapon||RIFLES.some(x=>x.id===mission.weapon), w=mission.noFire?'watch':mission.weapon;
      if(rifle&&!mission.noFire){ if(!profile.tutorial) tut=createTutorial({hud,stage,mission:m,done:()=>{ profile.tutorial=true; save(); tut=null }}) } else if(!profile.seen['h_'+w]) tut=createHint(w,{hud,stage,mission:m,done:()=>{ profile.seen['h_'+w]=1; save(); tut=null }}) } if(auto) m.autoplay?.(true);
  }
  // 물러난 뒤: 조금 앞에서 이어 하기, 처음부터, 여기서 마치기
  let milder=false;                                                        /* 다음 판이 정말 한 걸음 더 너그러워지는가 */
  async function lost(r){ ended=true; endInfo=r; await sleep(700); if(dead) return; const back=h('div.sheet-back'), close=()=>back.remove(), again=async s=>{ close(); m.pause(false); audio.sfx('mag_in',{delay:.15}); hud.reset?.(); const ok=await m.retry(s); m.setEase?.(fell(mission.id)); if(ok===false){ ctx.go('mission',{id:mission.id},{replace:true}); return } ended=false; endInfo=null };
    back.append(h('div.sheet.plate.pausebox.lost',h('h3','물러났습니다'),h('p',lostText(r)),milder&&h('p.ez','다시 할 때마다 적의 발이 조금씩 늦어집니다.'), button('.btn.pri.wide',{},()=>again(20),{sfx:null},icn('play'),'20초 앞에서 다시'), button('.btn.wide',{},()=>again(1e9),{sfx:null},'처음부터 다시'), button('.btn.ghost.wide',{},()=>{ close(); const gain=applyResult(mission,r); ctx.go('result',{id:mission.id,r,gain}) },{},'여기서 마치기'))); ctx.over.append(back); setTimeout(()=>{ if(back.isConnected&&!dead&&m) m.pause(true) },2500) /* 이 창을 띄워 둔 동안에는 뒤의 싸움터를 그리지 않는다(열). 물러나는 소리가 끝난 뒤에 세운다 */ }
  function finish(r){ if(ended) return; const was=fell(mission.id); countFall(mission.id,r.win); const now=fell(mission.id); milder=now>was&&set.difficulty!=='hard'&&!(set.difficulty==='easy'&&now>2); if(!r.win&&r.canRetry&&m?.retry&&!auto){ lost(r); return } ended=true; endInfo=r; const say=r.win?END[battle.id]??'됐다, 참매. 조용해졌다.':'물러나자, 참매. 다시 자리를 잡으면 된다.'; if(say) hud.radio?.({who:'noeul',text:say,hold:2}); setTimeout(()=>{ if(dead) return; const gain=applyResult(mission,r); ctx.go('result',{id:mission.id,r,gain}) }, r.win?1700:1500) }
  function pause(force){ if(!m||ended||paused) return; paused=true; m.pause(true); audio.sfx('ui_open'); const kinds=h('div.sheet.plate.pausebox',h('h3','잠시 멈춤'),h('p',battle.date.label+' · '+(mission.name||battle.short)),
      button('.btn.pri.wide',{},()=>close(),{},icn('play'),'이어서 하기'), button('.btn.wide',{},async()=>{ if(await ask({title:'처음부터 다시 할까요?',ok:'다시 하기',no:'그대로'})) { close(true); ctx.go('mission',{id:mission.id},{replace:true}) } },{},'처음부터 다시'), button('.btn.wide',{},()=>{ import('./settings.js').then(S=>S.openSettings(ctx,{inMission:true,onChange:()=>hud.layout()})) },{},icn('gear'),'설정'), button('.btn.ghost.wide',{},async()=>{ if(await ask({title:'지도로 돌아갈까요?',text:'이번 임무의 진행은 남지 않습니다.',ok:'돌아가기',no:'계속 싸우기'})){ close(true); ctx.go('map',{focus:battle.id}) } },{},'작전 지도로'));
    const back=h('div.sheet-back',kinds); function close(q){ back.remove(); paused=false; if(!q) m?.pause(false) } back._esc=()=>close(); ctx.over.append(back) }
  // 전화기가 그림 기억을 거두어 가면 멈추고 기다린다(돌려받으면 엔진이 다시 굽고, 멈춤 판에서 이어 한다). 3초가 지나도 돌아오지 않으면 새 화면판으로 다시 연다
  let blank=null; const offGl=watchGl(canvas,{ lost:()=>pause(), back:()=>{ if(blank){ blank.remove(); blank=null; pause() } }, async gone(){ if(dead) return; if(m?.result&&!ended){ m.finishNow?.(true); return }
    const p=ask({title:'화면이 돌아오지 않습니다',text:'전화기 메모리가 모자란 듯합니다. 임무를 처음부터 다시 열어 보세요.',ok:'다시 하기',no:'지도로'}); blank=ctx.over.lastElementChild; const yes=await p; if(dead) return; ctx.over.innerHTML=''; if(yes) ctx.go('mission',{id:mission.id},{replace:true}); else ctx.go('map',{focus:battle.id}) } });
  const vis=()=>{ if(document.hidden) pause() }; document.addEventListener('visibilitychange',vis); const offRes=stage.onResize(()=>m?.resize?.(vp()));
  return { el, async enter(){ try{ await load(); once=0 }catch(e){ if(dead) return; console.warn('임무 불러오기 실패',e); if(!once++){ await sleep(900); if(!dead) ctx.go('mission',{id},{replace:true}); return } once=0; if(await ask({title:'작전 자료를 불러오지 못했습니다',text:'잠시 뒤 다시 해 보세요.',ok:'다시 하기',no:'지도로'})) ctx.go('mission',{id},{replace:true}); else ctx.go('map') } },
    update(dt){ if(!paused) hud.update(dt); tut?.update(dt) }, step(ms,hz){ m?.step?.(ms,hz); hud.update(ms/1000); tut?.update(ms/1000) }, autoplay(b){ auto=b; m?.autoplay?.(b) }, win(){ m?.win?m.win():finish({win:true,stars:3,saved:12,shots:9,hits:8,longest:312,time:74}) }, lose(){ m?.lose?m.lose():finish({win:false,stars:0,saved:0,shots:6,hits:2,longest:180,time:60}) },
    state(){ const s=m?.state; return {mission:mission.id, battle:battle.id, paused, ended, end:endInfo, phase:s?.phase, t:s?.t, ammo:s?.ammo, health:s?.health, targets:s?.targets?.length, objectives:s?.objectives?.map(o=>({id:o.id,n:o.n,of:o.of,done:o.done})) } }, stats:()=>m?.stats?.()||{}, back(){ pause(); return true }, leave(){ m?.quiet?.() },
    destroy(){ dead=true; offGl(); document.removeEventListener('visibilitychange',vis); offRes(); tut?.destroy?.(); hud.destroy(); letGo(); if(started){ const fresh=canvas.cloneNode(false); fresh.hidden=true; canvas.replaceWith(fresh); ctx.canvas=fresh } }, m:()=>m, hud };
}
// 끝난 까닭(엔진의 why)을 사람 말로. 적힌 것이 없으면 임무의 맺음말을 쓴다.
const lostText=r=>{ const w=String(r.why||'').trim(); if(!w||w==='시험 종료') return r.ending||'다시 자리를 잡으면 됩니다.'; if(/물러났습니다/.test(w)) return '많이 다쳐 더 버틸 수 없었습니다.'; return /[.?!]$/.test(w)?w:w+'.' };
const icn=n=>h('i',{html:icon(n)});
