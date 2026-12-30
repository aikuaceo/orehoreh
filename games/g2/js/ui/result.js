// 결과: 지켜 낸 사람이 먼저. 그다음 별, 명중, 가장 먼 명중, 시간. 이어서 기록 → (이겼을 때만, 두 번까지) 함께하기 → 지도(보급품은 여기서 받는다: 추모와 보상을 섞지 않는다)
// 기록은 전투마다 처음 한 번만 저절로 뜬다. 다시 치른 전투에서는 '기록관' 작은 문만 둔다.
import {h, button, countUp, sleep, mmss, comma, markText} from './dom.js';
import {icon} from './icons.js';
import {AFTER, pick} from '../data/story.js';
import {profile, session, save, nextMission} from '../data/profile.js';
import {photoEl} from './photo.js';
export default async function result(ctx,{id,r,gain,demo}){
  const {war,audio}=ctx, m=war.mission(id)||war.missions[0], b=war.byId(m.battle); if(!r){ r={win:true,stars:3,saved:37,shots:9,hits:8,longest:412,time:74}; gain={first:true,supplies:250,acc:8/9} }
  const again=!demo&&!!profile.seen?.['rec_'+b.id], last=b.id==='armistice', line=r.win?pick(AFTER.win[b.id]||AFTER.win._,m.id.charCodeAt(m.id.length-1)):pick(AFTER.lose,profile.plays);
  // 큰 줄: 엔진이 준 말(savedLabel · savedText)을 그대로 쓴다. '58명' 이면 세어 올리고, '부산' '1분 50초' 같은 말은 그대로 보여 준다. 0명은 쓰지 않는다.
  const T0=r.savedText!=null?String(r.savedText):(r.saved>0?r.saved+'명':''), cnt=/^([\d,]+)\s*명$/.exec(T0), nPeople=cnt?+cnt[1].replace(/,/g,''):0, bigLabel=r.savedLabel||(r.win?'지켜 낸 사람':'무사히 물러난 사람');
  const people=h('div.rp',Array.from({length:Math.min(28,Math.max(nPeople,r.win?9:0))},(_,i)=>h('i',{style:{'--i':i,'--s':(.82+((i*37)%23)/60).toFixed(2)},html:PERSON[(i*5+(i>>2))%PERSON.length]}))), nSaved=h('b.num','0');
  const star=h('div.rstars',[1,2,3].map(i=>h('span',{html:icon('star')}))), rows=m.noFire?[['쏜 탄','0','발',r.win?'약속을 지킴':''],['지켜본 시간',mmss(r.time||0),'','']]:[['명중',r.shots?`${r.hits}<em>/</em>${r.shots}`:'0','발',r.shots?Math.round(r.hits/r.shots*100)+'%':''],['가장 먼 명중',Math.round(r.longest||0),'m',gain?.newLong?'새 기록':''],['걸린 시간',mmss(r.time||0),'','']];
  const el=h('div.screen.result'+(r.win?'.win':'.lose'),photoEl('div.rbg',m,b,{asp:390/844,km:60}),h('div.rbody.scroll',h('div.rtop',h('span.label',b.date.label),h('h1',last?'총성이 멈췄습니다':r.win?'지켜 냈습니다':'물러났습니다'),h('p',m.name||b.short), r.ending&&h('p.rend',r.ending)), h('i.sp'),
    last?h('div.rsaved',people,h('p','쏘지 않고 지킨 밤')):nPeople?h('div.rsaved',people,h('p',bigLabel,h('span',nSaved,'명'))):T0?h('div.rsaved',people,h('p',bigLabel,h('span.tx',T0))):h('div.rsaved.none',h('p.q',line)),
    h('i.sp'), r.win?star:null, h('div.rtable',rows.map(([k,v,u2,x])=>h('div',h('span',k),h('b.num',{html:v}),h('i',u2),x&&h('em',x)))),
    r.bonus?.length?h('div.rbon',r.bonus.slice(0,3).map(o=>h('span'+(o.done?'.on':''),h('i',{html:icon(o.done?'check':'dot')||''}),String(o.text||'').replace(/\s*\{n\}\s*(\/\s*\{of\})?\s*(명|대|척|번|초)?/g,'').trim()))):null,
    again?h('div.rsup',h('i',{html:icon('supply')}),h('span','보급품'),h('b.num','+0')):null,
    h('i.sp'), h('div.rfact',h('small','기록에는'),h('p',b.resultText)), r.win?h('p.rline',h('b','노을 하사'),line):null, h('i.sp.b')),
    h('div.rgo',!r.win&&button('.btn.wide',{},()=>ctx.go('mission',{id:m.id}),{},'다시 하기'),button('.btn.pri.big.wide',{},()=>next(),{sfx:'ui_confirm'},again?'작전 지도로':'이 전투의 사람들'),again&&button('.btn.ghost.wide',{},()=>next(true),{},'기록관에서 다시 보기')));
  // 별과 표가 다 나온 뒤에는 단추가 아니라 화면 아무 곳이나 눌러도 이어진다(이겼을 때만. 졌을 때는 갈 곳이 둘이라 단추로 고른다)
  let told=false; el.addEventListener('click',e=>{ if(told&&r.win&&!e.target.closest('button')) next() });
  let done=false; async function next(door){ if(done) return; done=true; el.classList.add('lift');
    if(!again||door===true) try{ const R=await import('../../shared/record.js'), o={battleId:b.id,theme:'dark',stage:ctx.stage,root:ctx.over,game:'g2'}, rec=(profile.seen={...profile.seen,['rec_'+b.id]:1},save(),await R.showRecord({...o,won:!!r.win,savedCount:r.win&&!last?nPeople:0,savedLabel:whoSaved(m)}));
      // 함께하기는 이겼을 때만, 한 번 켠 동안 두 번까지. 기록 화면이 이미 보여 주었거나 '다음으로'를 고른 뒤면 다시 묻지 않는다(record.js 가 센다).
      let gave=rec?.giving; if(r.win&&!gave&&session.giving<2&&!demo&&R.openGiving) gave=await R.openGiving({...o,from:'win'}); if(gave&&gave.shown!==false){ session.giving++; profile.givingShown=(profile.givingShown||0)+1; save() } }catch(e){ console.warn('기록 화면',e) }
    ctx.go('map',{gain:again?0:gain?.supplies||0,after:r.win?m.id:null,focus:r.win?(nextMission()?.battle||b.id):b.id}) }
  return { el, async enter(){ audio.music(last?'armistice':r.win?'victory':'story_sad',{fade:.6}); audio.sfx(r.win?'sting_win':'sting_lose'); await sleep(380); people.classList.add('go'); if(nPeople&&!last) countUp(nSaved,nPeople,{ms:r.win?1100:700}); await sleep(r.win?900:150);
      if(r.win) for(let i=0;i<3;i++){ if(!el.isConnected) return; if(i<r.stars){ star.children[i].classList.add('on'); audio.sfx('stamp',{vol:.8,rate:1+i*.06}) } await sleep(210) } el.querySelector('.rtable').classList.add('in'); told=true; audio.sfx('typewriter',{vol:.4}); const sb=el.querySelector('.rsup b'); if(sb){ await sleep(260); audio.sfx('ui_gain'); countUp(sb,gain?.supplies||0,{ms:600,fmt:v=>'+'+comma(v)}); el.querySelector('.rsup').classList.add('in') } },
    next, state:()=>({mission:m.id,battle:b.id,win:r.win}), back(){ next(); return true } };
}
// 기록 화면의 첫 줄에 넣을 말: 이 임무에서 데려온 사람들('강을 건넌 사람' 따위). 임무의 목표 글에서 가져온다.
const whoSaved=m=>{ const o=(m.objectives||[]).find(x=>x.type==='reach'&&!x.side)||(m.objectives||[]).find(x=>x.type==='reach'); return o?String(o.text||'').replace(/\s*\{n\}\s*(\/\s*\{of\})?\s*(명|대|척)?/g,'').trim():'' };
// 걸어가는 사람들의 옆모습(짐을 인 어머니, 지게 진 이, 손잡은 아이와 어른)
const PERSON=[
 '<svg viewBox="0 0 22 40"><path d="M11 5.2a3 3 0 1 1 0 6 3 3 0 0 1 0-6zM5.5 1.2c2.7-1.3 8.3-1.3 11 0v3.7c-3-1-8-1-11 0zM7.3 12.2h7.2l2.7 15.3H4.8zM7.5 28.5h2.7L9 38.5H6.7zM12 28.5h2.7l1.8 10h-2.5z"/></svg>',
 '<svg viewBox="0 0 26 40"><path d="M16 5a3 3 0 1 1 0 6 3 3 0 0 1 0-6zM2.5 6.5h8.7v11.2H2.5zM11.5 11.8h6.7l1.4 9.8-1.2 5.7h-7zM11.6 28l3 .3-3.6 10.3-2.5-.5zM15.2 28h2.9l2.8 10-2.5.6zM10.7 4.5l1.2.3-3.9 24-1.4-.3z"/></svg>',
 '<svg viewBox="0 0 28 40"><path d="M10 4a3 3 0 1 1 0 6 3 3 0 0 1 0-6zM6.5 11h7l1.8 8.8 4.7 4.7-1.3 1.3-6-4.3-.7 6.5H6.2zM6.7 29h2.6l-.6 9.6H6.3zM10.6 29h2.5l1.6 9.6h-2.5zM21.5 18.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM19 24.5h5l1.3 8H17.9zM19.2 33h1.9l-.4 5.6h-1.9zM22.3 33h1.9l.7 5.6H23z"/></svg>',
 '<svg viewBox="0 0 22 40"><path d="M11.5 5.5a3 3 0 1 1 0 6 3 3 0 0 1 0-6zM6.8 6.8C7.5 2.8 15 2.5 16 6.5l3 .8-.2 1.1H4l-.1-1.1zM8 12.5h6.7l2 13.5-1 2H7.5zM8 29h2.7l-1.5 9.7H6.8zM12.3 29H15l1.5 9.7h-2.4zM18 17l1.2.2-.7 21.5h-1.2z"/></svg>',
 '<svg viewBox="0 0 22 40"><path d="M10.8 4.5a3 3 0 1 1 0 6 3 3 0 0 1 0-6zM13.7 7.5c2.8.4 3.7 3 3 5.7l-2.2-1.5zM7.5 11.5h6.5l1.3 8.5 1.7 9H5zM6.7 30h2.7l-1 8.7H6zM11.5 30h2.7l1.3 8.7h-2.4z"/></svg>'];
