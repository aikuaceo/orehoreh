// 돌아온 마을: 샘골 모형 위에 구역 이름표와 아래 판을 얹는다. 구역을 짚어 보급품으로 다시 세운다.
import {h, press, button, comma, toast, sleep, clamp, markText} from './dom.js';
import {icon} from './icons.js';
import {head} from './head.js';
import {audio} from '../../shared/audio.js';
import {BLOCKS} from '../data/growth.js';
import {profile, save, blockLevel, blockOpen, buildBlock, winCount} from '../data/profile.js';
import {TOWN} from '../data/story.js';
import {isLow} from './quality.js';
import {watchGl} from './gl.js';

const LV=['폐허','복구','온기'], DAYS=[['sun','낮'],['dusk','해 질 녘'],['moon','밤']];
const allness=()=>{ const s=BLOCKS.reduce((n,b)=>n+blockLevel(b.id),0); return clamp(s/24*.85+Math.min(1,winCount()/35)*.15,0,1) };
const state=b=>{ const l=blockLevel(b.id); if(l>=2) return 'done'; if(!blockOpen(b)) return 'lock'; return profile.supplies>=b.cost[l]?'can':'poor' };

export default async (ctx,params={})=>{
  const canvas=h('canvas.tcv'), tags=h('div.ttags'), cnt=h('b.num',comma(profile.saved)), prog=h('b.num',''), cover=h('div.tcover',h('div.tcw',h('b',TOWN.name),h('p',TOWN.intro),h('div.ldbar',h('i')))), sheet=h('div.tsheet.plate.gone'), say=h('div.tsay.gone'), next=h('div.tnextw');
  const days=h('div.tday',DAYS.map(([i,n],k)=>press(h('button',{type:'button','aria-label':n,data:{k},html:icon(i)}),()=>setDay(k),{sfx:'ui_tap'})));
  const el=h('div.screen.townscr',canvas,tags,h('div.tvig'),head(ctx,'돌아온 마을'),h('div.tplate',h('b.tpn',TOWN.name),h('span',{html:icon('people')}),h('span','돌아온 사람 ',cnt,'명'),h('i'),h('span','세운 곳 ',prog)),days,say,next,sheet,cover);
  let T=null, sel=null, busy=false, day=0, dead=false, off=null, offGl=null; const tagEl={};
  function setDay(k){ day=k; T?.setTime(k); [...days.children].forEach((b,i)=>b.classList.toggle('on',i===k)); audio.ambient(k===2?'night':'village') }
  function refresh(){ prog.textContent=BLOCKS.filter(b=>blockLevel(b.id)>0).length+'/12'; cnt.textContent=comma(profile.saved);
    for(const b of BLOCKS){ const s=state(b), l=blockLevel(b.id), t=tagEl[b.id]; t.className='ttag '+s+(sel===b.id?' sel':''); t._w=0; t.innerHTML=s==='lock'?`${icon('lock')}<span>${b.name}</span>`:s==='done'?`<span>${b.name}</span>`:`<span>${b.name}</span><em>${icon(l?'heart':'wrench')}${b.cost[l]}</em>` }
    const n=BLOCKS.find(b=>state(b)==='can')||BLOCKS.find(b=>state(b)==='poor')||BLOCKS.find(b=>state(b)==='lock'); next.innerHTML=''; if(n&&!sel){ const s=state(n), l=blockLevel(n.id); next.append(button('.tnextb.'+s,{},()=>open(n.id),{}, h('span.tk',s==='lock'?'다음에 열릴 곳':'지금 세울 수 있는 곳'),h('b',n.name),h('span.tr',s==='lock'?`임무 ${n.need-winCount()}번 더`:h('span',{html:icon('supply')+n.cost[l]})),h('span',{html:icon('next')}))) } else if(!n&&!sel) next.append(h('div.tnextb.all',h('b','샘골이 모두 돌아왔습니다'))) }
  for(const b of BLOCKS){ const t=tagEl[b.id]=h('button.ttag',{type:'button','aria-label':b.name}); press(t,()=>open(b.id)); tags.append(t) }
  function open(id,{quiet=false}={}){ if(busy) return; sel=id; const b=BLOCKS.find(x=>x.id===id), l=blockLevel(id), s=state(b), i=BLOCKS.indexOf(b); T?.focus(id,{d:DIST[id]||74,dz:2.5}); if(!quiet) audio.sfx('ui_open');
    const lack=l<2?b.cost[l]-profile.supplies:0; sheet.innerHTML=''; sheet.append(h('div.tsh',h('div.tpip',LV.map((n,k)=>h('span'+(k===l?'.on':k<l?'.past':''),n))),press(h('button.iconbtn.tx',{type:'button','aria-label':'닫기',html:icon('close')}),close,{sfx:'ui_back'})), h('h3',b.name),
      h('p.tnow',l===0?b.a:l===1?b.b:b.c), l?h('p.tq.hand','“'+(TOWN.say[id]?.[l-1]||'')+'”'):h('p.taft',h('i','다시 세우면'),b.b),
      l<2?button('.btn.pri.wide.big'+(s==='can'?'':'.off'),{},()=>build(b),{sfx:null},s==='lock'?h('span.sm',`임무에서 ${b.need-winCount()}번 더 이기면 열립니다`):s==='poor'?h('span.sm',`보급품이 ${comma(lack)} 모자랍니다`):[l?'온기 더하기':'다시 세우기',h('span.cost',{html:icon('supply')+b.cost[l]})]):h('div.tdone',{html:icon('check')+'<span>다 돌아왔습니다</span>'}),
      h('div.tnav',press(h('button',{type:'button','aria-label':'앞 구역',html:icon('back')}),()=>open(BLOCKS[(i+11)%12].id)),h('span.num',`${i+1} / 12`),press(h('button',{type:'button','aria-label':'다음 구역',html:icon('next')}),()=>open(BLOCKS[(i+1)%12].id)))); sheet.classList.remove('gone'); el.classList.add('sheeton'); refresh() }
  function close(){ sel=null; sheet.classList.add('gone'); el.classList.remove('sheeton'); T?.dist(96,true); refresh() }
  async function build(b){ if(busy||!buildBlock(b.id)){ audio.sfx('ui_deny'); return } busy=true; const l=blockLevel(b.id); audio.sfx('ui_confirm'); sheet.classList.add('gone'); el.classList.remove('sheeton'); tags.classList.add('hide'); T?.focus(b.id,{d:(DIST[b.id]||74)*.86}); T?.setAll(allness()); await sleep(260);
    const knock=setInterval(()=>dead?clearInterval(knock):audio.sfx('hit_wood',{vol:.35+Math.random()*.25,rate:.8+Math.random()*.5}),l===1?170:320); const p=T?.setLevel(b.id,l,{anim:true}); if(profile.settings.vibrate) navigator.vibrate?.(18); await Promise.race([p||sleep(600),sleep(6000)]); clearInterval(knock); if(dead) return; audio.sfx(b.id==='bell'?'bell':b.id==='station'?'train_whistle':'ui_gain',{vol:.8});
    say.innerHTML=''; say.append(h('b',l===1?`${b.name}, 다시 세움`:`${b.name}, 온기가 돌아옴`),h('p.hand','“'+(TOWN.say[b.id]?.[l-1]||'')+'”')); say.classList.remove('gone'); await sleep(2300); if(dead) return; say.classList.add('gone'); tags.classList.remove('hide'); busy=false; T?.setAll(allness()); refresh(); open(b.id,{quiet:true}) }
  // 손가락: 끌기, 두 손가락 벌리기, 짚기
  const pts=new Map(); let moved=0, pinch=0, vx=0, vy=0, lt=0; canvas.addEventListener('pointerdown',e=>{ canvas.setPointerCapture(e.pointerId); pts.set(e.pointerId,ctx.stage.toLocal(e.clientX,e.clientY)); moved=0; vx=vy=0; lt=e.timeStamp; pinch=0; if(T) T._f=0 });
  canvas.addEventListener('pointermove',e=>{ const a=pts.get(e.pointerId); if(!a||!T||busy) return; const p=ctx.stage.toLocal(e.clientX,e.clientY), dx=p.x-a.x, dy=p.y-a.y; pts.set(e.pointerId,p); moved+=Math.hypot(dx,dy); if(pts.size===2){ const [q,r]=[...pts.values()], d=Math.hypot(q.x-r.x,q.y-r.y); if(pinch) T.zoom(pinch/d); pinch=d; T.pan(dx/2,dy/2) } else if(moved>5){ T.pan(dx,dy); const dt=Math.max(1,e.timeStamp-lt)/1000; vx=vx*.6+dx/dt*.4; vy=vy*.6+dy/dt*.4; lt=e.timeStamp } });
  const up=e=>{ const a=pts.get(e.pointerId); if(!a) return; pts.delete(e.pointerId); pinch=0; if(!T||busy) return; if(moved<8&&e.type==='pointerup'){ const k=T.pick(a.x,a.y); if(k) open(k); else if(sel) close() } else if(!pts.size&&e.timeStamp-lt<60) T.fling(vx,vy) }; canvas.addEventListener('pointerup',up); canvas.addEventListener('pointercancel',up); canvas.addEventListener('wheel',e=>{ e.preventDefault(); T?.zoom(Math.exp(e.deltaY*.0011)) },{passive:false});
  // 이름표는 위쪽 판과 낮밤 단추, 아래쪽 띠 밑으로 들어가면 숨긴다
  let dayL=0, dayB=0;                                                          // 낮밤 단추가 놓인 자리(왼쪽 끝, 아래 끝): 이름표를 그 왼쪽으로 민다
  const place=()=>{ const u=ctx.stage.u, W=ctx.stage.w, H=ctx.stage.h; for(const b of BLOCKS){ const a=T.anchor(b.id), t=tagEl[b.id], under=a.y<128*u||(!sel&&a.y>H-78*u), right=a.y<dayB+44*u?dayL-6*u:W-7*u;
      // 가장자리에서 이름과 값이 잘리지 않게 안으로 민다(꼭지는 제자리를 가리킨다). 건물이 화면 밖으로 거의 나가면 감춘다
      const w=t._w||(t._w=t.offsetWidth||80*u), x=clamp(a.x,w/2+7*u,right-w/2), d=Math.round(a.x-x), far=Math.abs(d)>w/2-7*u; if(d!==t._d){ t._d=d; t.style.setProperty('--ax',d+'px') }
      t.style.visibility=a.on&&!far&&!under&&!(sel&&sel!==b.id&&T.C.d<80*T.near&&state(b)==='done')?'':'hidden'; t.style.transform=`translate(${x.toFixed(1)}px,${a.y.toFixed(1)}px) translate(-50%,-100%)` } };
  return { el, async enter(){ audio.ambient('village'); refresh(); const bar=cover.querySelector('i'); bar.style.transform='scaleX(.06)'; try{ const {createTown}=await import('../town/town.js'); await sleep(30); T=await createTown({canvas,quality:ctx.Q.get('q')||(isLow()?'low':'high'),levels:Object.fromEntries(BLOCKS.map(b=>[b.id,blockLevel(b.id)])),all:allness(),onProgress:k=>bar.style.transform=`scaleX(${k})`}) }catch(e){ console.error(e); cover.querySelector('p').textContent='마을을 불러오지 못했습니다. 잠시 뒤 다시 들러 주세요.'; return } if(dead){ T.destroy(); return }
      // 전화기가 그림 기억을 거두어 갔다가 돌려주면 그림자를 다시 굽고, 돌려주지 않으면 마을 화면을 새로 연다
      offGl=watchGl(canvas,{ back:()=>T?.again(), gone:()=>{ if(!dead) ctx.go('town',ctx.params||{},{replace:true}) } });
      const rs=()=>{ T.resize(ctx.stage.w,ctx.stage.h,devicePixelRatio||1); for(const b of BLOCKS) tagEl[b.id]._w=0; dayL=days.offsetLeft; dayB=days.offsetTop+days.offsetHeight }; off=ctx.stage.onResize(rs); rs(); setDay(ctx.Q.get('day')?+ctx.Q.get('day'):0); if(ctx.Q.get('day')) T.setTime(+ctx.Q.get('day'),true); const n=params.id||params.tab||(BLOCKS.find(b=>state(b)==='can')||BLOCKS.find(b=>blockLevel(b.id)>0)||BLOCKS[0]).id; T.focus(n,{d:150,snap:true}); T.near<1?T.focus(n,{d:104}):T.dist(104); T.update(.016); place(); cover.classList.add('gone'); setTimeout(()=>cover.remove(),500); T.onTrain=s=>audio.sfx('train_whistle',{vol:s==='in'?.35:.5}); if(!profile.seen.town){ profile.seen.town=1; save() } this.ready=true },
    update(dt){ if(!T) return; if(T.update(dt)) place() }, back(){ if(sel&&!busy){ audio.sfx('ui_back'); close(); return true } }, destroy(){ dead=true; off?.(); offGl?.(); el.querySelector('header')?._off?.(); T?.destroy(); T=null }, state:()=>({ready:!!T,sel,levels:{...profile.town},busy}), open, build:id=>build(BLOCKS.find(b=>b.id===id)), town:()=>T, stats:()=>T?.info()||{} };
};
// 화면을 채울 거리(구역 크기에 맞춤)
const DIST={well:58,homes1:92,market:88,clinic:72,school:98,homes2:84,mill:66,bridge:64,smith:66,station:98,tree:70,bell:70};
