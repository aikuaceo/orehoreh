// 기록 화면을 혼자 열어 보는 자리. 주소에 적으면 바로 연다:
//   ?theme=field|dark|scroll  battle=baekma  do=record(이긴 뒤)|lost(진 뒤)|archive|giving  n=지킨 사람 수  label=지킨 사람이 누구인지  at=기록실이 처음 펼칠 전투  who=그분의 쪽부터  nation=그 나라를 고른 채로  stage=landscape|portrait
import {showRecord,openArchive,openGiving} from './record.js';
import {BATTLES} from './campaign.js';
import {createStage} from './orient.js';
const q=new URLSearchParams(location.search), stage=document.getElementById('stage'), menu=document.getElementById('menu');
if(q.get('stage')) createStage(stage,{mode:q.get('stage')});
let theme=q.get('theme')||'field', battle=q.get('battle')||'baekma', now=null;
const run={
 record:()=>showRecord({battleId:battle,root:stage,theme,won:true,savedCount:+(q.get('n')||128),savedLabel:q.get('label')||'고지에서 함께 내려온 전우',onDone:r=>{ state.last=r }}),
 lost:()=>showRecord({battleId:battle,root:stage,theme,won:false}),
 archive:()=>openArchive({root:stage,theme,battleId:q.get('at')||undefined,person:q.get('who')||undefined,nation:q.get('nation')||undefined}),
 giving:()=>openGiving({root:stage,theme,battleId:battle}),
};
const state={theme,battle,last:null};
const go=k=>{ now=run[k](); now.then(()=>{ now=null }); return now };
const b=(t,f,on)=>{ const e=document.createElement('button'); e.textContent=t; if(on) e.className='on'; e.onclick=f; return e };
function draw(){ const set=(name,...k)=>{ const f=document.createElement('fieldset'),l=document.createElement('legend'); l.textContent=name; f.append(l,...k); return f }, h1=document.createElement('h1'), p=document.createElement('p'), s=document.createElement('select');
 h1.textContent='기록 화면 살펴보기'; p.textContent='전투를 고르고 겉모습을 바꿔 보세요. 게임에서는 전투가 끝난 뒤에 열립니다.';
 for(const x of BATTLES){ const o=document.createElement('option'); o.value=x.id; o.textContent=`${x.date.key.slice(0,7)} ${x.name}`; o.selected=x.id===battle; s.append(o) } s.setAttribute('aria-label','전투'); s.onchange=()=>{ battle=s.value };
 menu.replaceChildren(h1,p,set('겉모습',...[['field','야전 수첩'],['dark','등불 켜진 기록실'],['scroll','한지 두루마리']].map(([k,t])=>b(t,()=>{ theme=k; draw() },theme===k))),set('전투',s),set('열기',b('이긴 뒤',()=>go('record')),b('진 뒤',()=>go('lost')),b('기록실',()=>go('archive')),b('함께하기',()=>go('giving')))) }
draw();
window.__game={ready:true,state,goto:go,close:()=>now?.close(),stats:()=>({nodes:document.querySelectorAll('.rec *').length})};
if(q.get('do')) go(q.get('do'));
