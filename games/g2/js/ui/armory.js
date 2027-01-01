// 무기고: 작업대 위의 소총(3D), 정비·훈련 다섯 가지, 지원반 셋. 뽑기도 돈 가게도 없다. 임무로 받은 보급품만 쓴다.
import {h, press, button, comma, toast, sleep} from './dom.js';
import {icon} from './icons.js';
import {head} from './head.js';
import {audio} from '../../shared/audio.js';
import {RIFLES, SKILLS, SUPPORTS} from '../data/growth.js';
import {profile, save, skill, rifleOpen, supportOpen, upgradeSkill, upgradeSupport} from '../data/profile.js';
import {TIPS} from '../data/story.js';
import {isLow} from './quality.js';
import {watchGl} from './gl.js';
import {rifleImg} from './photo.js';
const SND={bolt_open:'bolt_open',bolt_close:'bolt_close',eject:'shell_case'};
export default async (ctx,params={})=>{
  let tab=params.tab==='support'?'support':'skill', ri=Math.max(0,RIFLES.findIndex(r=>r.id===(params.tab&&RIFLES.some(x=>x.id===params.tab)?params.tab:profile.rifle))), B=null, dead=false, off=null, offGl=null, sel=null;
  const canvas=h('canvas.abcv'), still=h('div.abstill'), name=h('div.abname'), stamp=h('div.stampr'), list=h('div.alist.scroll'), pick=h('div.apick'), line=h('div.abpt',h('i'),h('span'));
  const arrow=(d,l,ic)=>press(h('button.abar.'+(d<0?'l':'r'),{type:'button','aria-label':l,html:icon(ic)}),()=>turn(d),{sfx:null});
  const tabs=h('div.atabs',[['skill','정비와 훈련','wrench'],['support','지원반','mortar']].map(([k,n,i])=>press(h('button',{type:'button',data:{k},html:icon(i)+`<span>${n}</span>`}),()=>{ if(tab!==k){ tab=k; sel=null; B?.focus(null); line.hidden=true; draw() } },{sfx:'page'})));
  const el=h('div.screen.canvasbg.armory',head(ctx,'무기고'),h('div.abench',canvas,still,h('div.abvig'),name,line,arrow(-1,'앞 총','back'),arrow(1,'다음 총','next'),pick),tabs,list); line.hidden=true;
  const rifle=()=>RIFLES[ri], unlockText=r=>{ const b=ctx.war.byId(r.unlock); return `${b?.short||b?.name||''} 임무를 이기면 부대에 들어옵니다` };
  function drawRifle(){ const r=rifle(), open=rifleOpen(r.id), cur=profile.rifle===r.id; name.innerHTML=''; name.append(h('b',r.name),h('span.typed',`${r.scope} · ${r.mag}발`)); el.classList.toggle('locked',!open); pick.innerHTML='';
    pick.append(h('div.stat',Object.entries(r.stat).map(([k,v])=>h('div',h('span',k),h('i',[1,2,3,4,5].map(n=>h('u'+(n<=v?'.on':''))))))), !open?h('div.lockt',{html:icon('lock')+`<span>${unlockText(r)}</span>`}):cur?h('div.curt',{html:icon('check')+'<span>지금 드는 총</span>'}):button('.btn.pri.take',{},()=>{ profile.rifle=r.id; save(); audio.sfx('mag_in'); drawRifle(); toast(r.full+'을 듭니다'.replace('을',jong(r.full))) },{sfx:'ui_confirm'},'이 총 들기')); still.style.backgroundImage=rifleImg(r.id) }
  async function turn(d){ ri=(ri+d+RIFLES.length)%RIFLES.length; sel=null; line.hidden=true; audio.sfx('ui_tap'); drawRifle(); draw(); if(B){ const ok=await B.show(rifle().id); still.classList.toggle('show',!ok); canvas.classList.toggle('hide',!ok) } }
  const pips=(n,m)=>h('i.pips',Array.from({length:m},(_,i)=>h('u'+(i<n?'.on':''))));
  function row({key,ic,title,lv,max,now,next,text,cost,lock,up}){ const can=!lock&&lv<max&&profile.supplies>=cost, r=h('div.arow'+(lock?'.lock':'')+(sel===key?'.sel':''),press(h('button.am',{type:'button'},h('span.aic',{html:icon(lock?'lock':ic)}),h('span.atx',h('span.at1',h('b',title),pips(lv,max)),lock?h('span.at2',lock):h('span.at2',h('span',now),next&&h('em',{html:icon('next')+`<span>${next}</span>`})))),()=>{ sel=sel===key?null:key; focus(); draw() },{sfx:'ui_tap'}),
      lock?null:lv>=max?h('span.amax','다 익힘'):press(h('button.acost'+(can?'':'.off'),{type:'button','aria-label':title+' 올리기'},h('span',{html:icon('supply')}),h('b.num',comma(cost))),()=>up(r),{sfx:null}), sel===key&&h('p.adesc',text)); return r }
  function focus(){ if(!B) return; const id=tab==='skill'?sel:null; B.focus(id); line.hidden=!id; if(id) line.lastChild.textContent={zero:'조준경과 총열',recoil:'개머리판',load:'노리쇠',breath:'방아쇠와 손잡이',ballistics:'총구'}[id]||'' }
  function draw(){ [...tabs.children].forEach(b=>b.classList.toggle('on',b.dataset.k===tab)); const top=list.scrollTop; list.innerHTML='';
    if(tab==='skill') for(const s of SKILLS){ const l=skill(s.id); list.append(row({key:s.id,ic:s.icon,title:s.name,lv:l,max:5,now:s.eff(l),next:l<5&&s.eff(l+1),text:s.text,cost:s.cost[l],up:async()=>{ if(!upgradeSkill(s.id)) return audio.sfx('ui_deny'); sel=s.id; focus(); draw(); audio.sfx({load:'bolt_close',zero:'scope_in',recoil:'hit_wood',breath:'breath_in',ballistics:'pencil'}[s.id]||'ui_gain'); if(profile.settings.vibrate) navigator.vibrate?.(14); await sleep(140); B?.pulse(); flash(s.id); setTimeout(()=>audio.sfx('ui_gain',{vol:.7}),180) }})) }
    else { list.append(h('p.anote','임무마다 부를 수 있는 지원이 다릅니다. 단련한 만큼 어느 임무에서나 더해집니다.')); for(const s of SUPPORTS){ const l=profile.supports[s.id]||0, op=supportOpen(s.id), b=ctx.war.byId(s.unlock); list.append(row({key:s.id,ic:s.icon,title:s.full,lv:l,max:s.cost.length,now:s.eff(l),next:l<s.cost.length&&s.eff(l+1),text:s.text,cost:s.cost[l],lock:op?null:`${b?.short||b?.name||''} 임무를 이기면 함께합니다`,up:()=>{ if(!upgradeSupport(s.id)) return audio.sfx('ui_deny'); audio.sfx({mortar:'mortar_launch',flare:'fire_whoosh',smoke:'grenade_pin'}[s.id],{vol:.6}); draw(); flash(s.id) }})) } }
    const tip=TIPS[(profile.plays+(tab==='skill'?0:5))%TIPS.length]; list.append(h('div.atip',h('span.leon',{style:{backgroundImage:'url(./shared/img/leon_2d.jpg)'}}),h('span',h('b','레온'),tip))); list.scrollTop=top; for(const c of list.children) c.dataset&&(c._k=0) }
  function flash(id){ const i=(tab==='skill'?SKILLS:SUPPORTS).findIndex(s=>s.id===id), r=list.querySelectorAll('.arow')[i]; r?.classList.add('up') }
  const jong=w=>{ const c=w.charCodeAt(w.length-1)-0xac00; return c>=0&&c%28?'을':'를' };
  // 끌어서 돌려 보기
  let lx=0,ly=0,on=false; canvas.addEventListener('pointerdown',e=>{ on=true; canvas.setPointerCapture(e.pointerId); lx=e.clientX; ly=e.clientY; if(sel){ sel=null; focus(); draw() } audio.sfx('melee_swing',{vol:.12}) }); canvas.addEventListener('pointermove',e=>{ if(!on||!B) return; const u=ctx.stage.u; B.drag((e.clientX-lx)/u,(e.clientY-ly)/u); lx=e.clientX; ly=e.clientY }); for(const n of ['pointerup','pointercancel']) canvas.addEventListener(n,()=>{ on=false; B?.release() });
  drawRifle(); draw();
  return { el, async enter(){ try{ const {createBench}=await import('./bench.js'); B=await createBench({canvas,quality:ctx.Q.get('q')||(isLow()?'low':'high'),onEvent:n=>{ if(n==='in') audio.sfx('melee_hit',{vol:.25}); else if(SND[n]) audio.sfx(SND[n],{vol:.6}) }}) }catch(e){ console.warn('작업대',e); still.classList.add('show'); return } if(dead){ B.destroy(); return }
      // 전화기가 그림 기억을 거두어 갔다가 돌려주면 다시 굽고, 돌려주지 않으면 총 사진으로 대신한다
      offGl=watchGl(canvas,{ back:()=>B?.again(), gone:()=>{ still.classList.add('show'); canvas.classList.add('hide'); line.hidden=true; off?.(); off=null; B?.destroy(); B=null } });
      const rs=()=>{ const r=canvas.parentElement; B.resize(r.clientWidth,r.clientHeight,devicePixelRatio||1) }; off=ctx.stage.onResize(rs); rs(); const ok=await B.show(rifle().id); still.classList.toggle('show',!ok); canvas.classList.toggle('hide',!ok); this.ready=true },
    update(dt){ if(!B||dead) return; B.update(dt); if(sel&&tab==='skill'){ const a=B.anchor(sel); line.style.transform=`translate(${a.x.toFixed(1)}px,${a.y.toFixed(1)}px)` } }, back(){ if(sel){ sel=null; focus(); draw(); audio.sfx('ui_back'); return true } }, destroy(){ dead=true; off?.(); offGl?.(); el.querySelector('header')?._off?.(); B?.destroy(); B=null }, state:()=>({ready:!!this?.ready||!!B,rifle:rifle().id,tab,sel}), bench:()=>B, select(id){ sel=id; focus(); draw() }, turn };
};
