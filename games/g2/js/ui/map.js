// 작전 지도: 위에는 그날의 전선이 움직이는 입체 지도, 아래에는 전쟁 3년을 따라 내려가는 전보 줄.
// 줄을 넘기면 가운데에 온 전투로 지도가 날아가고 날짜와 전선이 함께 바뀐다.
import {h, button, press, dragScroll, sleep, clamp, countUp} from './dom.js';
import {icon, KINDS} from './icons.js';
import {createWarMap} from './warmap.js';
import {thumbStyle, preloadPhoto} from './photo.js';
import {profile, isOpen, nextMission, winCount, blockOpen, blockLevel, skill, onProfile} from '../data/profile.js';
import {BLOCKS, SKILLS} from '../data/growth.js';
import {comma} from './dom.js';
const day=s=>Date.parse(s+'T00:00:00Z')/864e5, short=l=>l.replace(/(\d{4})년 (\d+)월 (\d+)일/,'$1. $2. $3.').replace(/(\d+)월 (\d+)일/g,'$1. $2.').replace(/(\d+)일/g,'$1.').replace(/\s*~\s*/g,' ~ ');
export const shortDate=short;
const holes=n=>{ const P=[[31,27],[24.5,33],[34.5,36.5]]; return P.slice(0,n).map(([x,y],i)=>`<g transform="translate(${x} ${y}) rotate(${i*50})"><path d="M-3.4-1.2l1.8-.6.4-1.9 1.5 1.2 1.9-.8-.1 2 1.7 1.1-1.9.7-.3 2-1.5-1.3-1.9.6.3-1.9z" fill="#f4eedb"/><circle r="1.75" fill="#15181a"/></g>`).join('') };
const targetSVG=n=>`<svg viewBox="0 0 60 60" aria-hidden="true"><g fill="none" stroke="#6b6146" stroke-width=".9"><circle cx="30" cy="31" r="26"/><circle cx="30" cy="31" r="20.500"/><circle cx="30" cy="31" r="15"/></g><circle cx="30" cy="31" r="10" fill="#33352f"/><circle cx="30" cy="31" r="5" fill="none" stroke="#cfc6aa" stroke-width=".8"/><circle cx="30" cy="31" r="1.200" fill="#cfc6aa"/>${holes(n)}</svg>`.replace(/(\.\d*?[1-9])0+(?=\D)/g,'$1');

export default async function map(ctx,{after,focus,gain=0}={}){
  const {war,audio,stage}=ctx, nxt=nextMission(), rows=[]; const M=m=>{ const w=profile.wins[m.id]; return w?'won':nxt&&m.id===nxt.id?'next':isOpen(m.id)?'open':'lock' };
  const list=h('div.mlist.scroll'), line=h('div.mline'); list.append(line);
  const noted=war.TIMELINE.filter(t=>!t.battle);
  for(const P of war.PHASES){
    line.append(h('div.mchap',{data:{key:P.from}},h('span.n.typed',['첫째','둘째','셋째','넷째'][P.id-1]+' 마당'),h('h3',P.name),h('span.d.typed',`${P.from.slice(0,7).replace('-','. ').replace('. 0','. ')}. ~ ${P.to.slice(0,7).replace('-','. ').replace('. 0','. ')}.`),h('p',P.intro)));
    const ev=[...war.battles.filter(b=>b.phase===P.id).map(b=>({k:b.date.key,o:b.order,b})),...noted.filter(t=>t.phase===P.id).map((t,i)=>({k:t.date,o:-1+i/1000,t}))].sort((a,b)=>day(a.k)-day(b.k)||a.o-b.o);
    for(const e of ev){
      if(e.t){ line.append(h('div.mnote',{data:{key:e.k}},h('i.dot'),h('span.d.typed',short(e.k.replace(/(\d+)-0?(\d+)-0?(\d+)/,'$1. $2. $3.'))),h('b',e.t.label),h('p',e.t.text))); continue }
      const b=e.b, ms=war.ofBattle(b.id);
      if(!ms.length){ const r=h('div.mnews',{data:{key:e.k,id:b.id}},h('i.dot'),h('div.tele',h('div.th',h('span.leo',{style:{backgroundImage:'url(./shared/img/leo_face.jpg)'}}),h('span.typed','전황'),h('span.d.typed',short(b.date.label))),h('b',b.short),h('p',b.summary.split('. ')[0].replace(/\.?$/,'.')+' '+b.resultText))); line.append(r); rows.push({el:r,b}); continue }
      for(const m of ms){ const st=M(m), kind=KINDS[m.kind]||KINDS.sniper, w=profile.wins[m.id];
        const card=press(h('button.tcard.paper.'+st,{type:'button'},h('div.ph',{style:thumbStyle(m,b,{asp:1,km:46})},st==='lock'&&h('i.lk',{html:icon('lock')})),h('div.bd',h('span.d.typed',short(b.date.label)),h('b',m.name||b.short),h('span.k',h('i',{html:icon(kind.icon)}),kind.name,h('em',b.short!==(m.name||b.short)?b.short:''))),h('div.tg',{html:targetSVG(w?w.stars:0)}),st==='won'&&h('span.stamp',b.id==='armistice'?'멈춤':'지켜 냄'),st==='next'&&h('span.nx','다음 임무')),
          ()=>{ if(!isOpen(m.id)){ audio.sfx('ui_deny'); ctx.toast('앞의 임무를 마치면 길이 열립니다'); return } audio.sfx('paper'); ctx.go('brief',{id:m.id}) },{sfx:null});
        const r=h('div.mrow',{data:{key:e.k,id:b.id,m:m.id}},h('i.dot.'+st),card); line.append(r); rows.push({el:r,b,m}) }
    }
  }
  line.append(h('div.mend',h('span.typed','1953. 7. 27. 밤 10시'),h('p','모든 전선에서 총성이 멈추었습니다.')));
  const cv=h('canvas'), dNum=h('span.dn'), dLab=h('span.dl'), mall=button('.mall',{'aria-label':'전국 보기'},()=>{ whole=!whole; sync(true) },{},h('i',{html:icon('map')})), box=h('div.mtop',cv,h('div.mvig'),h('div.mdate',dNum,dLab),mall);
  const can=()=>({ town:BLOCKS.some(b=>blockOpen(b)&&blockLevel(b.id)<2&&profile.supplies>=b.cost[blockLevel(b.id)]), arm:SKILLS.some(s=>skill(s.id)<5&&profile.supplies>=s.cost[skill(s.id)]) }), c0=can();
  const purse=h('b.num',comma(profile.supplies-gain)), nav=h('nav.mnav',navb('rifle','무기고',c0.arm,()=>ctx.go('armory')),navb('town','돌아온 마을',c0.town,()=>ctx.go('town')),navb('book','기록관',false,()=>ctx.go('archive')));
  const el=h('div.screen.map.canvasbg',h('header.top',press(h('button.iconbtn',{type:'button','aria-label':'첫 화면',html:icon('back')}),()=>{ audio.sfx('ui_back'); ctx.go('title') },{sfx:null}),h('h2','작전 지도'),h('span.mcount.num',{html:`<b>${winCount()}</b>/${war.missions.length}`}),h('div.purse',{'aria-label':'보급품',html:icon('supply')},purse),press(h('button.iconbtn',{type:'button','aria-label':'설정',html:icon('gear')}),()=>ctx.go('settings'))),box,h('div.mwrap',list,h('i.fade')),nav);
  const wm=createWarMap({canvas:cv,stage,battles:war.battles}); let whole=false, act=null, curKey='', shown=0, target=0;
  wm.setMarks(war.battles.map(b=>{ const ms=war.ofBattle(b.id), s=ms.length?(ms.some(m=>M(m)==='next')?'next':ms.every(m=>M(m)==='won')?'won':ms.some(m=>M(m)==='open')?'open':'lock'):'news'; return {id:b.id,state:s} }));
  const size=()=>{ const r=box.getBoundingClientRect(); if(r.width) wm.size(r.width,r.height); room() };
  // 큰 날짜와 '전국 보기' 단추가 덮는 자리를 지도에 알린다(도시 이름이 그 밑에 깔리지 않게)
  const room=()=>{ const W=box.clientWidth, H=box.clientHeight, u=stage.u; if(W) wm.avoid([{l:0,r:(16+8)*u+Math.max(dNum.offsetWidth,dLab.offsetWidth),t:H-(10+4)*u-dNum.offsetHeight-dLab.offsetHeight,b:H},{l:W-18*u-mall.offsetWidth,r:W,t:H-18*u-mall.offsetHeight,b:H}]) };
  // 전화기를 돌리거나 창 크기가 바뀌어도 보던 줄이 그 자리에 남는다
  const at=e=>e.offsetTop+(e.classList.contains('mchap')?40*stage.u:e.offsetHeight/2), off=stage.onResize(()=>{ const was=act; requestAnimationFrame(()=>{ size(); if(was) list.scrollTop=at(was)-list.clientHeight*.4; sync(true) }) });
  const keyed=[...line.querySelectorAll('[data-key]')]; let lastTick=0;
  function sync(force){ const y=list.scrollTop+list.clientHeight*.4; let best=null, bd=1e9; for(const e of keyed){ const c=at(e), d=Math.abs(c-y); if(d<bd){ bd=d; best=e } } if(!best||(best===act&&!force)) return; act?.classList.remove('act'); act=best; best.classList.add('act'); const k=best.dataset.key; if(k!==curKey){ curKey=k; target=day(k); wm.setDate(k,force&&!shown?0:850) } const id=best.dataset.id||nearest(k); if(whole) { wm.focus(id); wm.whole() } else wm.focus(id,{km:KM[id]||(best.dataset.id?225:330),snap:force&&!shown}); if(performance.now()-lastTick>90&&shown){ lastTick=performance.now(); audio.sfx('ui_tap',{vol:.16,rate:1.5}) } }
  const nearest=k=>{ const d=day(k); return war.battles.reduce((a,b)=>Math.abs(day(b.date.key)-d)<Math.abs(day(a.date.key)-d)?b:a).id };
  list.addEventListener('scroll',()=>sync(),{passive:true}); dragScroll(list);
  const toRow=(id,smooth)=>{ const r=rows.find(x=>x.m?.id===id)||rows.find(x=>x.b.id===id); if(!r) return; const y=r.el.offsetTop+r.el.offsetHeight/2-list.clientHeight*.4; if(!smooth){ list.scrollTop=y; return } const y0=list.scrollTop, D=clamp(Math.abs(y-y0)/900,.7,2.2)*1000, t0=performance.now(); return new Promise(ok=>(function f(t){ const k=clamp((t-t0)/D,0,1), e=k<.5?4*k*k*k:1-(-2*k+2)**3/2; list.scrollTop=y0+(y-y0)*e; k<1&&el.isConnected?requestAnimationFrame(f):ok() })(t0)) };
  let typed=''; const drawDate=()=>{ const s=wm.date, t=s.replace(/(\d+)-0?(\d+)-0?(\d+)/,'$1. $2. $3.'); if(t!==typed){ typed=t; dNum.textContent=t; const l=wm.label; if(dLab.textContent!==l) dLab.textContent=l; room() } };
  const offP=onProfile(p=>{ purse.textContent=comma(p.supplies) });
  // 싸움에서 받은 보급품은 지도로 돌아온 뒤에 들어온다
  const pay=async()=>{ if(!gain) return; if(ctx.params) ctx.params.gain=0; await sleep(700); if(!el.isConnected) return; audio.sfx('ui_gain'); const base=profile.supplies-gain; countUp(purse,gain,{ms:700,fmt:v=>comma(base+v)}); ctx.toast('보급품 +'+comma(gain)) };
  return { el, async enter(){ size(); await wm.ready; pay(); const wonRow=after&&rows.find(x=>x.m?.id===after), land=()=>toRow(wonRow?after:focus||nxt?.id||rows.at(-1).m?.id||rows.at(-1).b.id); land();
      // 처음 여는 사람은 글꼴이 늦게 와서 줄 높이가 바뀐다: 아직 손대지 않았으면 다음 임무를 다시 가운데로
      { const y0=list.scrollTop; document.fonts?.ready.then(()=>{ if(el.isConnected&&Math.abs(list.scrollTop-y0)<2&&!wonRow){ land(); sync(true) } }) } if(nxt) preloadPhoto(nxt,war.byId(nxt.battle)); sync(true); shown=1; drawDate();
      if(wonRow){ wm.light(wonRow.b.id); const st=wonRow.el.querySelector('.stamp'); st?.classList.add('hit'); setTimeout(()=>{ audio.sfx('stamp') },430); const n=rows.find(x=>x.m&&x.m.id===nxt?.id); if(n){ await sleep(1500); if(ctx.screen?.el!==el&&ctx.screen) return; await toRow(nxt.id,true); n.el.classList.add('pulse'); audio.sfx('radio_on',{vol:.5}) } } },
    update(dt){ wm.update(dt); drawDate() }, state:()=>({date:wm.date,front:wm.label,focus:act?.dataset.id||null,next:nxt?.id||null}), destroy(){ off(); offP() }, back(){ ctx.audio.sfx('ui_back'); ctx.go('title'); return true } };
  function navb(ic,t,dot,fn){ return press(h('button.nb',{type:'button'},h('i',{html:icon(ic)}),h('span',t),dot&&h('u')),fn) }
}
// 지도 크기(세로 km)를 따로 정한 전투
const KM={ strait:640, incheon:220, nakdong:200, dabudong:200, baekma:170, heartbreak:170, armistice:330, chosan:330, northward:300, jangjin:300, hungnam:300 };
