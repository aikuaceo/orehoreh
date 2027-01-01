// 설정: 야전 무전기 앞판처럼. 미끄럼대·딸깍이 단추. 임무 도중에는 창으로 뜬다.
import {h, button, press, clamp, ask, toast, dragScroll} from './dom.js';
import {icon} from './icons.js';
import {head} from './head.js';
import {profile, save, resetProfile} from '../data/profile.js';
import {audio} from '../../shared/audio.js';
import {pace} from '../../shared/pace.js';
function slider(ctx,label,get,setv,{min=0,max=1,fmt=v=>Math.round(v*100)+'%',step=.01}={}){
  const val=h('b.num'), kn=h('i'), bar=h('div.sl',{role:'slider',tabindex:0,'aria-label':label},h('u'),kn); const draw=()=>{ const v=get(), k=(v-min)/(max-min); bar.style.setProperty('--k',k); val.textContent=fmt(v); bar.setAttribute('aria-valuenow',v) };
  let on=false, lastTick=0; const at=e=>{ const r=bar.getBoundingClientRect(); const k=clamp((e.clientX-r.left-r.height/2)/(r.width-r.height),0,1); setv(Math.round((min+k*(max-min))/step)*step); draw(); if(performance.now()-lastTick>60){ lastTick=performance.now(); audio.sfx('ui_tap',{vol:.3}) } };
  bar.addEventListener('pointerdown',e=>{ e.stopPropagation(); audio.init(); on=true; bar.setPointerCapture(e.pointerId); at(e) }); bar.addEventListener('pointermove',e=>on&&at(e)); const up=()=>{ if(on){ on=false; save() } }; bar.addEventListener('pointerup',up); bar.addEventListener('pointercancel',up); bar.addEventListener('keydown',e=>{ const d=(e.key==='ArrowRight')-(e.key==='ArrowLeft'); if(d){ setv(clamp(get()+d*(max-min)/20,min,max)); draw(); save() } }); draw(); return h('div.sr',h('div.sn',h('span',label),val),bar);
}
function toggle(label,note,get,setv){ const b=press(h('button.tg',{type:'button',role:'switch'},h('div.sn',h('span',label),note&&h('small',note)),h('div.sw',h('i'))),()=>{ setv(!get()); save(); draw() }); const draw=()=>{ b.classList.toggle('on',!!get()); b.setAttribute('aria-checked',!!get()) }; draw(); return b }
function choice(label,opts,get,setv){ const row=h('div.ch'); const draw=()=>{ row.innerHTML=''; for(const [v,t] of opts) row.append(press(h('button'+(get()===v?'.on':''),{type:'button'},t),()=>{ setv(v); save(); draw() })) }; draw(); return h('div.sr',h('div.sn',h('span',label)),row) }
export function settingsBody(ctx,{inMission=false,onChange=()=>{}}={}){
  const s=profile.settings, v=audio.volume, S=(k,f)=>x=>{ s[k]=x; f?.(x); onChange() }; const vol=k=>x=>{ audio.set({[k]:+x.toFixed(2)}) };
  return h('div.setb',
    h('h3','소리'),slider(ctx,'전체',()=>v.master,vol('master')),slider(ctx,'음악',()=>v.music,vol('music')),slider(ctx,'효과음',()=>v.sfx,vol('sfx')),
    h('h3','조준'),slider(ctx,'둘러보기 빠르기',()=>s.sensHip,S('sensHip'),{min:.4,max:2,step:.05,fmt:x=>x.toFixed(2)+'배'}),slider(ctx,'조준경 안 빠르기',()=>s.sensScope,S('sensScope'),{min:.4,max:2,step:.05,fmt:x=>x.toFixed(2)+'배'}),
    choice('조준 방법',[['hold','누르고 있기'],['toggle','눌러서 켜기']],()=>s.aimMode,S('aimMode')), toggle('전장을 눌러 겨누기','누른 곳에 조준경이 열립니다. 떼거나 다시 누르면 쏩니다',()=>s.tapAim!==false,S('tapAim')), toggle('위아래 반대로',null,()=>s.invert,S('invert')), toggle('왼손 배치','단추 자리를 좌우로 바꿉니다',()=>s.leftHand,S('leftHand')), choice('조준판 높이',[[-1,'낮게'],[0,'보통'],[1,'높게']],()=>s.padY||0,S('padY')),
    h('h3','보기'),!inMission&&choice('그림 품질',[['auto','자동'],['high','높음'],['low','가볍게']],()=>s.quality,S('quality',()=>pace.free(ctx.Q))), !inMission&&choice('탄환을 따라가는 장면',[['always','자주'],['first','처음만'],['off','끄기']],()=>s.bulletcam||'always',S('bulletcam')), !inMission&&choice('화면 부드러움',[[60,'부드럽게'],[30,'배터리 아끼기']],()=>s.fps||60,S('fps')), choice('글자 크기',[[1,'보통'],[1.1,'크게'],[1.2,'더 크게']],()=>s.textSize,S('textSize')), toggle('색을 구별하기 쉽게','적은 밝은 주황, 우리 편은 파란색으로 보여 줍니다',()=>s.colorblind,S('colorblind')), toggle('진동',null,()=>s.vibrate,S('vibrate')),
    !inMission&&[h('h3','전화기'),press(h('button.tg.chk',{type:'button'},h('div.sn',h('span','발열 점검'),h('small','스스로 싸우며 느려지거나 뜨거워지지 않는지 봅니다')),h('i',{html:icon('next')})),()=>import('../../shared/check.js').then(m=>m.open()).catch(e=>{ console.warn('점검',e); toast('점검을 열지 못했습니다') }))],
    !inMission&&[h('h3','임무'),choice('난이도',[['easy','쉬움'],['normal','보통'],['hard','어려움']],()=>s.difficulty,S('difficulty')),toggle('모든 임무 열기','순서와 상관없이 어느 날짜든 골라 볼 수 있습니다',()=>s.openAll,S('openAll')),toggle('첫 임무 안내 다시 보기',null,()=>!profile.tutorial,x=>{ profile.tutorial=!x }),
      h('div.sreset',button('.btn.ghost',{},async()=>{ if(await ask({title:'처음부터 다시 시작할까요?',text:'이 기기에 남은 임무 기록과 마을이 모두 지워집니다.',ok:'지우기',no:'그대로 두기',danger:true})){ resetProfile(); ctx.go('title') } },{},'기록 지우기'),h('p',pace.app?'기록은 이 기기에 저장됩니다. 앱을 지우면 함께 사라질 수 있습니다.':'기록은 이 기기의 이 브라우저에만 남습니다.')),
      press(h('button.tg.chk',{type:'button'},h('div.sn',h('span','쓰인 자료와 이용 조건')),h('i',{html:icon('next')})),()=>import('../../shared/check.js').then(m=>m.credits()).catch(e=>{ console.warn('자료',e); toast('목록을 열지 못했습니다') }))]);
}
export default async function settings(ctx){ const body=settingsBody(ctx); const el=h('div.screen.canvasbg.settings',head(ctx,'설정',{purse:false}),h('div.scroll.setw',body)); dragScroll(el.querySelector('.scroll')); return {el} }
export function openSettings(ctx,opt){ const close=()=>back.remove(); const back=h('div.sheet-back.full',h('div.screen.canvasbg.settings.in',head(ctx,'설정',{purse:false,back:()=>back._esc()}),h('div.scroll.setw',settingsBody(ctx,opt)))); back._esc=()=>{ ctx.audio.sfx('ui_back'); close() }; ctx.over.append(back) }
