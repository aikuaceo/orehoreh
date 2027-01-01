// 임무 화면(HUD). 엔진(mission.js)의 state 를 읽어 그리고, 손가락·마우스·키보드를 엔진 명령으로 바꾼다.
// 렌즈 원과 조준선, 화면 톤은 엔진이 캔버스에 그린다. 여기서는 글자·단추·표시만 맡는다.
import {h, $, clamp, mmss, markText, press} from './dom.js';
import {icon, padSVG, chevronSVG, keepSVG} from './icons.js';
import {audio} from '../../shared/audio.js';
import {faceHTML, has, portrait} from './photo.js';

const SUP = {mortar:'박격포', flare:'조명탄', smoke:'연막', air:'항공 지원', artillery:'포병 지원'};
const PEOPLE = {noeul:'노을 하사', dodam:'도담 중위', saebyeok:'새벽 상병', areum:'아름 중위', radio:'무전'};
const HOLD = {hip:'조준', scope:'놓으면 발사', cancel:'취소'};
const RELOAD_TXT = {m1c:'클립', mounted:'탄띠'};
// 목표 글 안의 {n}/{of} 는 오른쪽 숫자로 따로 보여 준다
const objText = o => String(o.text||'').replace(/\s*\{n\}\s*(\/\s*\{of\})?\s*(명|대|척|번|초)?/g,'').trim();
// 넘으면 안 되는 목표(남은 여유를 칸으로 보여 준다)와 숫자를 숨기는 목표
// 목표가 무엇을 하라는 것인지: hit 쏠 것(빨간 화살표), keep 지킬 것(파란 방패), etc 그 밖
const HIT = {kill:1, special:1, vehicle:1, hits:1, destroy:1, heads:1, chain:1, longest:1, sureShot:1}, KEEP = {reach:1, protect:1, breach:1, calm:1, unhurt:1};
const aimKind = o => HIT[o.type]?'hit':KEEP[o.type]?'keep':'etc', AIMIC = {hit:chevronSVG, keep:keepSVG, etc:''};
// 할 일이 말끝에 없으면 앞에 적어 준다: "지키기 · 강을 건너온 사람"
const VERB = o => { const s=String(o.text||'').replace(/\{[^}]*\}/g,'').replace(/[\s\/\d초]+$/,'').replace(/\s*\([^)]*\)$/,''); return /(기|저지|안으로|않게)$/.test(s)||o.type==='chain'||o.type==='longest'||aimKind(o)==='etc'?'':`<em class="vb ${aimKind(o)}">${aimKind(o)==='hit'?'맞히기':'지키기'}</em>` };
const LEFT = {breach:1, calm:1, sureShot:1, noSupport:1}, PLAIN = {unhurt:1, fast:1, ammoLeft:1, event:1, longest:1}, TIME = {survive:1, watch:1}; // TIME: n·of 가 초라서 남은 시간으로 적는다

export function createHUD({stage, settings, onPause, ball=0}){
  const el = h('div.hud#hud'), u = () => stage.u;
  const q = {}; const add = (k, node, parent=el) => { q[k]=node; parent.append(node); return node };
  // ── 표시층 ──
  add('marks', h('div.marks')); add('dirt', h('div.dirt')); add('hurt', h('div.hurt-dir',{html:'<i></i>'}));
  // ── 위: 목표 줄, 시간, 멈춤 ──
  const top = add('top', h('div.hud-top'));
  add('obj', h('div.objs'), top);
  add('clock', h('div.hud-clock',{hidden:true},h('i',{html:icon('clock')}),h('b.num','0:00')), top);
  add('pause', press(h('button.hud-pause',{type:'button','aria-label':'멈춤',html:icon('pause')}),()=>onPause?.()), top);
  add('wind', h('div.hud-wind',{html:'<svg viewBox="0 0 48 48"><circle class="d" cx="24" cy="24" r="21"/><path class="t" d="M24 3v4M24 41v4M3 24h4M41 24h4"/><g class="a"><path d="M24 9.5 32.5 25H27v13h-6V25h-5.5z"/></g></svg><b class="num">0.0</b>'}), top);
  // ── 무전 ──
  add('radio', h('div.radio',{hidden:true})); add('banner', h('div.banner',{hidden:true})); add('call', h('div.calls'));
  add('hitm', h('div.hitm',{html:'<svg viewBox="0 0 60 60"><path d="M8 8l13 13M52 8 39 21M8 52l13-13M52 52 39 39"/></svg>'}));
  // ── 아래: 숙이기·지원, 조준판, 장전 ──
  // 거치한 기관총이 겨누는 자리: 조준경이 없는 총이라 이 고리가 없으면 쏘아 보기 전에는 어디로 나가는지 알 수 없다
  add('mga', h('div.mgaim',{hidden:true,html:'<svg viewBox="0 0 46 46"><path d="M23 2v9M23 35v9M2 23h9M35 23h9"/><circle cx="23" cy="23" r="12"/><circle class="d" cx="23" cy="23" r="1.9"/></svg>'})); let mgd, mgp={};
  const dock = add('dock', h('div.dock'));
  add('sups', h('div.sups'), dock);
  add('duck', h('button.rbtn.duck',{type:'button','aria-label':'숙이기'}), dock);
  q.duck.innerHTML = `<svg class="ring" viewBox="0 0 64 64"><circle class="bg" cx="32" cy="32" r="29.5"/><circle class="fg" cx="32" cy="32" r="29.5" pathLength="100"/></svg><i>${icon('duck')}</i><span>숙이기</span>`;
  add('pad', h('div.pad',{role:'button','aria-label':'조준판',html:padSVG()+`<s class="gz">${icon('binocular')}</s><em>바라보기</em>`}), dock);
  add('rel', h('button.rbtn.rel',{type:'button','aria-label':'장전'}), dock);
  q.rel.innerHTML = `<svg class="ring" viewBox="0 0 64 64"><circle class="bg" cx="32" cy="32" r="29.5"/><circle class="fg" cx="32" cy="32" r="29.5" pathLength="100"/></svg><i>${icon('reload')}</i><span class="num"><b>5</b></span>`;
  add('call2', h('button.rbtn.mark',{type:'button',hidden:true,'aria-label':'포격 요청'},h('i',{html:icon('mortar')}),h('span','포격 요청')), dock);
  // ── 조준경 자료 ──
  const sc = add('sc', h('div.scopeui'));
  add('x', h('button.xbtn',{type:'button','aria-label':'조준 취소',html:icon('close')}), sc);
  add('sfire', h('button.xbtn.sfire',{type:'button',hidden:true,'aria-label':'발사',html:icon('fire')}), sc);
  add('data', h('div.sdata',{html:'<div class="r"><small>거리</small><b class="num">---</b><i>m</i></div><div class="w"><small>바람</small><svg viewBox="0 0 34 12"><path d="M1 6h27M22 1.5 28.5 6 22 10.5"/></svg><b class="num">0.0</b></div><div class="z"><small>배율</small><b class="num">2.5</b><i>배</i></div><div class="t"><small>도달</small><b class="num">0.0</b><i>초</i></div>'}), sc);
  add('hold', h('div.shold',{hidden:true,html:'<div class="u"><svg viewBox="0 0 12 12"><path d="M6 1.5 11 8H1z"/></svg><b class="num">0</b></div><div class="s"><svg viewBox="0 0 12 12"><path d="M10.5 6 4 11V1z"/></svg><b class="num">0</b></div>'}), sc);
  add('br', h('div.breath',{html:'<svg viewBox="0 0 300 300"><path class="bg" pathLength="100"/><path class="fg" pathLength="100"/></svg><span>숨</span>'}), sc);
  add('warn', h('div.swarn',{hidden:true,html:keepSVG+'<span></span>'}), sc); add('lock', h('div.slock',{hidden:true,html:'<i></i><i></i><i></i><i></i>'}), sc); add('who', h('div.swho',{hidden:true}), sc);
  // ── 포병 관측 ──
  add('obs', h('div.obsui',{hidden:true,html:'<div class="o0"><small>거리</small><b class="num">---</b><small>m</small></div><div class="o1"><small>남은 포격</small><b class="num">3</b></div><div class="o2"><small></small><b class="num"></b></div>'}));
  // ── 탄환 카메라, 도입 ──
  add('cam', h('div.camui',{html:'<div class="bar t"></div><div class="bar b"><div class="cd"><small>거리</small><b class="num d">0</b><i>m</i></div><div class="cd"><small>남은 거리</small><b class="num l">0</b><i>m</i></div><div class="cd"><small>탄속</small><b class="num v">0</b><i>m/s</i></div></div>'}));
  add('intro', h('div.introui',{hidden:true,html:'<div class="bar t"></div><div class="cap"><b></b><span></span></div><div class="pic"></div><div class="line"><b></b><p></p></div><div class="bar b"></div>'}));
  add('skip', press(h('button.skip',{type:'button'},'건너뛰기',h('i',{html:icon('skip')})),()=>m?.skipIntro?.()), q.intro);
  add('tut', h('div.tut',{hidden:true}));

  let m=null, st={}, mode='', alive=true, seen={}, off=[], pool=[], kpool=[], radioQ=[], radioCur=null, held=null, toggled=false, ducked=false, t=0, bannerQ=[], bannerCur=0, lastHurt=0, kindOfMission='', camSkip=false, whoT=0, whoL=0, olT=0, topY=0, topL=0, topR=0, talkY=0, talkR=0;
  const set=(node,prop,val)=>{ const k=node.__id||(node.__id=Math.random().toString(36).slice(2)); const c=seen[k]||(seen[k]={}); if(c[prop]===val) return false; c[prop]=val; if(prop==='text') node.textContent=val; else if(prop==='html') node.innerHTML=val; else if(prop==='hidden') node.hidden=val; else if(prop[0]==='.') node.classList.toggle(prop.slice(1),val); else if(prop.startsWith('--')) node.style.setProperty(prop,val); else node.style[prop]=val; return true };

  // ── 무전 카드 ──
  function radio(o){ if(!o?.text) return; if(o.urgent&&radioCur){ radioQ.length=0; closeRadio(0) } radioQ.push(o); if(!radioCur) nextRadio() }
  function nextRadio(){ const o=radioQ.shift(); el.classList.toggle('talk',!!o); if(!o){ radioCur=null; return } const id=o.portrait||o.who||'noeul', name=o.name||PEOPLE[o.who]||o.who||PEOPLE.noeul, r=q.radio;
    r.hidden=false; r.className='radio in'+(o.side==='foe'?' foe':''); r.innerHTML=`${faceHTML(id,o.text)}<div class="bx"><div class="nm"><b>${name}</b><span class="wv">${'<i></i>'.repeat(14)}</span></div><p>${markText(o.text,o.mark)}</p></div>`;
    talkY=r.offsetTop+r.offsetHeight; talkR=r.offsetLeft+r.offsetWidth; audio.sfx('radio_on',{vol:.5}); radioCur={o,until:t+(o.hold??clamp(1.5+o.text.length*.075,2.4,7))} }
  // 앞서 빗나간 발의 '빗나갔다…' 는 이번 발이 맞으면 바로 거둔다(맞은 장면에 겹치면 헷갈린다)
  function missOut(){ const miss=o=>/^빗나갔다/.test(o?.text||''); for(let i=radioQ.length;i--;) if(miss(radioQ[i])) radioQ.splice(i,1); if(radioCur&&miss(radioCur.o)) closeRadio(0) }
  function closeRadio(gap=.25){ if(!radioCur) return; radioCur=null; q.radio.classList.remove('in'); q.radio.classList.add('out'); const el0=q.radio; setTimeout(()=>{ if(!alive) return; if(!radioCur&&!radioQ.length){ el0.hidden=true; el.classList.remove('talk') } else if(!radioCur) nextRadio() },gap*1000) }

  // ── 가운데 띠 알림 ──
  function banner(o){ bannerQ.push(o); if(!bannerCur) nextBanner() }
  function nextBanner(){ const o=bannerQ.shift(); if(!o){ bannerCur=0; q.banner.hidden=true; return } bannerCur=t+(o.hold||2.1); q.banner.hidden=false; q.banner.className='banner '+(o.kind||'info'); q.banner.innerHTML=`<div class="bb"><b>${markText(o.title)}</b>${o.sub?`<span>${markText(o.sub)}</span>`:''}</div>`; void q.banner.offsetWidth; q.banner.classList.add('in') }

  // ── 명중 표시와 짧은 글 ──
  function hitMark(o={}){ const c=q.hitm; c.className='hitm'; void c.offsetWidth; c.classList.add('go'); if(o.special) c.classList.add('sp'); const L=lens(); c.style.left=L.cx+'px'; c.style.top=L.cy+'px' }
  // 같은 이름(key)의 알림은 줄을 늘리지 않고 숫자만 바꾼다. 조준경에서는 두 줄까지만(표적을 덮지 않게)
  function call(text, kind='', key=''){ let e=key&&[...q.call.children].find(x=>x._k===key&&!x.classList.contains('out')); if(e){ e.innerHTML=text; clearTimeout(e._a); clearTimeout(e._b) } else { e=h('div.call'+(kind?'.'+kind:''),{html:text}); e._k=key; q.call.prepend(e) }
    const most=mode==='scope'?2:4; while(q.call.children.length>most) q.call.lastChild.remove(); e._a=setTimeout(()=>e.classList.add('out'),1500); e._b=setTimeout(()=>e.remove(),1900) }
  const lens = () => { const s=st.scope||{}; return {cx:s.cx??stage.w/2, cy:s.cy??stage.h*.42, r:s.r??stage.w*.47} };
  function onHit(o){ hitMark({...o,special:o.special||o.kind==='blast'||o.kind==='vehicle'}); const d=o.dist?`<i class="num">${Math.round(o.dist)}</i>m`:''; let w='명중'; if(o.text){ call(`<b>${markText(o.text).replace(/(\d+(?:\.\d+)?)/g,'<i class="num">$1</i>')}</b>`, o.special||o.chain>1||/blast|vehicle|ship/.test(o.kind||'')?'sig':''); return }
    if(o.chain>1) w=`연쇄 폭발 <i class="num">${o.chain}</i>`; else if(o.part==='head') w='정밀 명중'; else if(o.part==='engine') w='기관부 명중'; else if(o.part==='track'||o.part==='wheel') w='바퀴 명중'; else if(o.part==='fuel'||o.part==='barrel') w='연료통 명중'; else if(o.part==='armor') w='장갑에 튕김'; else if(o.first) w='한 발 명중';
    call(`<b>${w}</b>${d?`<span>${d}</span>`:''}`, o.special||o.chain>1?'sig':''); }

  // ── 붙이기 ──
  function bind(mission, info={}){ unbind(); m=mission; kindOfMission=info.kind||''; const on=(n,f)=>{ const x=m.on?.(n,f); if(typeof x==='function') off.push(x) };
    on('radio',radio); on('say',o=>radio({who:o.who||'radio',portrait:o.portrait||'radio',...o})); on('hit',o=>{ missOut(); onHit(o) }); on('bulletcam',o=>{ if(o?.on) missOut() });
    on('miss',o=>{ missOut(); call(o?.text||(o?.dy>0?'<b>낮음</b>':o?.dy<0?'<b>높음</b>':'<b>빗나감</b>'),'dim') });
    on('refuse',o=>{ const T={civilian:'민간인이 있습니다',surrender:'항복한 병사입니다',ally:'우리 편입니다',empty:'탄이 없습니다. 장전하세요',ceasefire:'오늘은 쏘지 않습니다'}; if(t-(bind._r||-9)<.7) return; bind._r=t; call(`<b>${T[o?.reason]||'쏠 수 없습니다'}</b>`,o?.reason==='empty'?'dim':'keep') });
    on('saved',o=>call(`<b>${o?.label||'무사히 지나감'}</b>${o?.of?`<span><i class="num">${o.n}</i>/${o.of}</span>`:''}`,'keep','s'+(o?.label||'')));
    on('objective',o=>{ if(!o) return; if(o.done) banner({title:'목표 달성',sub:objText(o),kind:'good',hold:1.7}); else if(o.fail) banner({title:'목표 실패',sub:objText(o),kind:'bad'}); else if(o.new) banner({title:'새 목표',sub:objText(o)}) });
    on('alarm',o=>{ const k=o?.kind; if(k==='grenade') call('<b>수류탄! 숙여라</b>','bad'); else if(k==='sniper'){ onWarn(o); call('<b>적 저격수가 겨눈다</b>','bad') } else if(k==='mg') call('<b>기관총에 새 사수가 붙었다</b>','bad'); else if(o?.first&&!st.mounted) banner({title:'적이 알아챘습니다',sub:o?.text||'숙이기로 몸을 가리세요',kind:'bad',hold:1.6}) }); on('hurt',onHurt); on('supportReady',o=>{ audio.sfx('ui_open'); const b=q.sups.querySelector(`[data-id="${o?.id}"]`); b?.classList.add('ping'); setTimeout(()=>b?.classList.remove('ping'),900) });
    on('banner',banner); on('surrender',()=>{ if(t-(bind._s||-9)>2.5) call('<b>항복한 병사, 쏘지 않는다</b>','keep'); bind._s=t }); on('overheat',()=>{ call('<b>총열이 뜨겁다. 잠시 식히자</b>','dim'); audio.sfx('ui_deny',{vol:.5}) });
    on('look',o=>{ if(o?.text) call(`<b>${markText(o.text)}</b>`,'keep') }); on('breach',()=>{ if(!(st.objectives||[]).some(o=>o.type==='breach')) return; /* 막을 선이 없는 임무에서는 뜻 없는 말이다 */ if(t-(bind._b||-9)>2) call('<b>적이 진지를 지나쳤다</b>','bad'); bind._b=t }); on('scared',()=>{ if(t-(bind._c||-9)>4) call('<b>피란민이 놀라 엎드렸다</b>','dim'); bind._c=t });
    on('lost',o=>{ if(o?.group!=='*') call('<b>아군이 다쳐 물러남</b>','dim') }); on('retry',o=>{ reset(); banner({title:'다시 자리에',sub:o?.t>1?'20초 앞에서 이어 갑니다':'처음부터 다시 시작합니다',hold:1.5}) }); on('support',o=>{ const s=(st.supports||[]).find(x=>x.id===o?.id); if(s) call(`<b>${s.name||SUP[s.id]||'지원'} 요청</b>`,'sig') }); }
  // 안내 쪽지가 무전 카드 자리에 놓이는 동안: 무전은 감춰 두고 시간도 세지 않는다
  let quiet=false; function hush(b){ if(quiet===b) return; quiet=b; el.classList.toggle('hush',b) }
  const guide=k=>{ if(k) el.dataset.guide=k; else delete el.dataset.guide };   // 안내 쪽지가 떠 있다: 가운데 띠 알림을 쪽지 위로 올리고, 고리가 두른 단추의 글은 감춘다
  function reset(){ radioQ.length=0; el.classList.remove('talk'); if(radioCur){ radioCur=null; q.radio.hidden=true } bannerQ.length=0; bannerCur=0; q.banner.hidden=true; q.call.innerHTML=''; held=null; toggled=false; ducked=false; q.pad.classList.remove('held') }
  function unbind(){ for(const f of off) f(); off=[]; m=null }
  function onWarn(o={}){ if(o.dir==null) return; q.hurt.style.transform=`rotate(${o.dir}rad)`; q.hurt.classList.remove('go'); void q.hurt.offsetWidth; q.hurt.classList.add('go') }
  function onHurt(o={}){ lastHurt=t; const a=o.dir??0; q.hurt.style.transform=`rotate(${a}rad)`; q.hurt.classList.remove('go'); void q.hurt.offsetWidth; if(o.dir!=null) q.hurt.classList.add('go'); q.dirt.classList.remove('kick'); void q.dirt.offsetWidth; q.dirt.classList.add('kick'); if(settings.vibrate!==false) navigator.vibrate?.(30) }

  // ── 매 프레임 ──
  function update(dt){ t+=dt; if(mode==='cam'||quiet){ if(radioCur) radioCur.until+=dt; if(bannerCur) bannerCur+=dt } if(radioCur&&t>radioCur.until) closeRadio(); if(bannerCur&&t>bannerCur) nextBanner(); if(!m) return; st=m.state||{}; const s=st, ph=s.phase||'fight', lensKind=s.lens||'';
    if(look&&!look.hold&&!look.b&&look.far<7&&mode==='hip'&&settings.tapAim!==false&&performance.now()-look.t>190&&!st.mounted&&lensKind!=='mounted'&&lensKind!=='binocular'&&!st.obs&&m.tapAim?.(look.x0,look.y0,true)){ look.hold=true; if(settings.vibrate!==false) navigator.vibrate?.(8) }
    const md = ph==='bulletcam'?'cam':ph==='intro'?'intro':ph==='end'?'end':ph==='scope'||s.scope?.on?'scope':'hip';
    if(md!==mode){ mode=md; el.dataset.mode=md; q.intro.hidden=md!=='intro'; if(md!=='scope'&&toggled&&!held) toggled=false; if(md!=='scope'){ set(q.warn,'hidden',true); for(const e of lpool) e.hidden=true } }
    set(el,'.mounted',lensKind==='mounted'||!!s.mounted); set(el,'.obs',!!s.obs); set(el,'.night',!!s.night);
    // 목표
    const obj=(s.objectives||[]).filter(o=>!o.hide&&!o.hidden), side=o=>o.side||o.main===false, cur=obj.filter(o=>!o.done&&!o.fail&&!side(o)&&!LEFT[o.type]&&o.type!=='protect'), first=cur[0]||obj.find(o=>!side(o)&&!o.done)||obj.find(o=>!side(o)), list=[first, ...obj.filter(o=>o!==first&&!(o.done&&!o._k)&&!(o.fail&&side(o))).slice(0,2)].filter(Boolean);
    const key=list.map(o=>o.id+':'+(o.done?1:0)+(o.fail?2:0)).join(); if(set(q.obj,'_k',key)){ olT=0; q.obj.innerHTML=list.map((o,i)=>`<div class="obj ${i||side(o)?'sub':'main'} ${side(o)?'xtra':''} ${o.type==='protect'?'keep':''} ${o.done?'done':''} ${o.fail?'fail':''}" data-id="${o.id}"><i class="ic ${aimKind(o)}">${AIMIC[aimKind(o)]}</i><span>${VERB(o)}${markText(objText(o))}</span>${LEFT[o.type]?'<b class="pips"></b>':o.of&&!PLAIN[o.type]&&!(o.of===1&&side(o))?`<b class="num"></b>`:''}</div>`).join('') }
    for(const [i,o] of list.entries()) if(o.of){ const b=q.obj.children[i]?.querySelector('b'); if(!b) continue; if(TIME[o.type]){ const q0=Math.min(10,10*o.n/o.of), v=o.type==='watch'?(o.done||q0>=10?'22:00':'21:5'+Math.floor(q0)):o.done?'':mmss(Math.max(0,o.of-o.n)); if(b.dataset.v!==v){ b.dataset.v=v; b.textContent=v } continue } if(LEFT[o.type]){ const v=o.n+'/'+o.of; if(b.dataset.v!==v){ const f=b.dataset.v!==undefined; b.dataset.v=v; b.innerHTML=o.of>8?`${Math.max(0,o.of-o.n)}`:Array.from({length:o.of+1},(_,k)=>`<u class="${k<o.n?'x':''}"></u>`).join(''); if(f){ b.classList.remove('tick'); void b.offsetWidth; b.classList.add('tick') } } continue } if(b.dataset.v!==o.n+'/'+o.of){ const first=b.dataset.v===undefined; b.dataset.v=o.n+'/'+o.of; b.innerHTML=`${o.n}<em>/</em>${o.of}`; if(!first){ b.classList.remove('tick'); void b.offsetWidth; b.classList.add('tick') } } }
    // 무전 카드는 목표 줄 바로 아래에: 글이 두 줄로 접히면 그만큼 내려간다
    if((olT-=dt)<=0){ olT=1; const hh=q.obj.offsetHeight; if(hh){ set(el,'--ol',Math.max(0,(hh/u()-51)/24).toFixed(2)); set(el,'--om',(q.obj.firstChild.offsetHeight/u()).toFixed(0)); topY=q.obj.offsetTop+hh; topL=q.obj.offsetLeft+q.obj.offsetWidth; topR=(q.clock.hidden?q.pause:q.clock).offsetLeft } }
    // 시간
    const tl=s.timeLeft, ck=tl>0&&tl<9000&&!obj.some(o=>TIME[o.type]); set(q.clock,'hidden',!ck); set(el,'.timed',ck); set(el,'.watch',m.def?.noFire==='ceasefire'); if(tl>0){ set(q.clock.lastChild,'text',mmss(tl)); set(q.clock,'.low',tl<=10) }
    // 바람
    const w=s.wind||{speed:Math.abs(s.scope?.wind||0),dir:(s.scope?.wind||0)<0?Math.PI:0}; set(q.wind.lastChild,'text',(w.speed||0).toFixed(1)); set(q.wind,'--wa',(90-(w.dir||0)*180/Math.PI).toFixed(0)+'deg'); set(q.wind,'.calm',(w.speed||0)<.3); set(q.wind,'.strong',(w.speed||0)>=5);
    // 탄약·장전
    const mag=s.ammo??s.mag??0, size=typeof s.ammo==='number'?s.mag:s.magSize, res=s.reserve; const rb=q.rel.lastChild; if(set(rb,'html',`<b>${mag}</b>${res!=null&&res<900?`<small>/${res}</small>`:''}`)) set(q.rel,'.low',mag<=1&&mag>=0); set(q.rel,'.empty',mag===0); set(q.rel,'.busy',!!s.reloading); q.rel.querySelector('.fg').style.strokeDashoffset=100-100*clamp(s.reloading===true?(s.reloadK??0):(+s.reloading||0),0,1);
    // 몸 상태·숙이기
    let hp=s.health??1; if(hp>1.001) hp/=100; q.duck.querySelector('.fg').style.strokeDashoffset=100-100*clamp(hp,0,1); set(q.duck,'.hurt',hp<.5); set(q.duck,'.bad',hp<.28); const cov=!!(s.cover===true||s.ducked||s.cover>.5||ducked); if(set(q.duck,'.on',cov)){ q.duck.querySelector('i').innerHTML=icon(cov?'rise':'duck'); q.duck.querySelector('span').textContent=cov?'일어서기':'숙이기' }
    set(q.dirt,'--d',(clamp(1.02-hp,0,1)**.8).toFixed(2)); set(el,'.dying',hp<.28&&ph!=='end');
    // 지원
    const sp=s.supports||[]; const sk=sp.map(x=>x.id).join(); if(set(q.sups,'_k',sk)){ q.sups.innerHTML=''; sp.forEach((x,i)=>{ const b=press(h('button.sbtn',{type:'button',data:{id:x.id},'aria-label':x.name},h('i',{html:icon(x.icon||x.id)||icon(x.id)}),h('b.num',''),h('span',x.name),h('u')),()=>{ if((st.supports?.[i]?.cd||0)>0||(st.supports?.[i]?.left??1)<=0){ audio.sfx('ui_deny'); return } audio.sfx('ui_confirm'); m?.support?.(i) }); q.sups.append(b) }) }
    sp.forEach((x,i)=>{ const b=q.sups.children[i]; if(!b) return; const cd=x.cd||0, mx=x.cdMax||x.max||Math.max(cd,b._mx||0,.001); b._mx=mx; if(cd<=0) b._mx=0; set(b,'.off2',(x.left??1)<=0); set(b,'.wait',cd>0); set(b.querySelector('b'),'text',cd>0?String(Math.ceil(cd)):'×'+(x.left??'')); set(b.querySelector('u'),'--k',(cd>0?clamp(cd/mx,0,1):0).toFixed(3)) });
    // 표적 표시
    marks(pool, s.targets||[], 'mk', chevronSVG, md); marks(kpool, s.protected||[], 'kp', keepSVG, md);
    if(md==='scope'){ scopeUI(s) }
    if(md==='cam'){ const b=s.bullet||{}; set($('.d',q.cam),'text',Math.round(b.dist||0)); set($('.l',q.cam),'text',Math.round(b.left||0)); set($('.v',q.cam),'text',Math.round(b.v||0)) }
    // 관측
    set(q.obs,'hidden',!s.obs||md==='intro'||md==='end'); set(q.call2,'hidden',!s.obs); if(s.obs){ const o=s.obs, rg=s.scope?.range; set($('.o0 b',q.obs),'text',rg>0?String(Math.round(rg)):'---'); set(q.obs,'.tip',o.phase==='mark'); const T={mark:'표적을 원 안에 넣고 포격 요청',wait:'탄착까지',splash:'탄착 확인'}; set($('.o1 b',q.obs),'text',o.left??''); set($('.o2 small',q.obs),'text',T[o.phase]||''); set($('.o2 b',q.obs),'text',o.phase==='wait'?Math.ceil(o.eta||0)+'초':''); set(q.call2,'.off',o.phase!=='mark'||(o.left??1)<=0) }
    if(s.mounted){ const g=s.mounted; set(q.pad,'--heat',(g.heat||0).toFixed(2)); set(q.pad,'.hot',(g.heat||0)>.8) }
    const mg=!!s.mounted&&md==='hip'&&!cov; set(q.mga,'hidden',!mg);
    if(mg){ const d=mgd=m.aimDir(mgd), p=m.player.pos; m.project(p.x+d.x*200,p.y+d.y*200,p.z+d.z*200,mgp); q.mga.style.transform=`translate3d(${mgp.x.toFixed(1)}px,${mgp.y.toFixed(1)}px,0)` }
  }
  // 숙이면 표적이 화면 맨 위로 올라온다. 할 일 글, 시계, 무전 카드가 있는 자리에는 이름을 적지 않는다(화살표는 남는다)
  const over=(top,l,r)=>top<topY&&(l<topL||r>topR)||!!radioCur&&top<talkY&&l<talkR;
  const markNode={mk:'mk',kp:'kp'}, rim=[];                                  /* rim: 적이 이미 차지한 화면 가장자리 자리 */
  function marks(P, list, cls, svg, md){ let n=0; const show=md==='hip'||md==='scope', L=md==='scope'?lens():null, W=stage.w, H=stage.h, k=u(), gun=(x,y)=>!L&&!st.obs&&(y>H*.63||!st.mounted&&y>H*.47&&x>W*.4); if(cls==='mk') rim.length=0;
    const near=[], names=[], name=(e,lb,x)=>{ if(lb!==e._l){ e._l=lb; e.dataset.l=lb } if(!lb) return; const hf=(lb.length*5.4+10)*k, lx=Math.round(Math.max(0,hf-x)-Math.max(0,x+hf-W)); if(lx!==e._lx){ e._lx=lx; e.style.setProperty('--lx',lx+'px') } };
    if(show) for(const o of list){ const p=o.screen; if(!p||o.dead||o.hidden) continue; const vis=p.vis!==false&&p.vis!==0; let x=p.x, y=p.y, edge=0; const inX=x>8*k&&x<W-8*k&&y>0&&y<H;
      if(!vis&&inX&&cls==='mk'&&!o.alerted) continue; if(!inX||p.behind){ if(md==='scope'||(cls==='mk'&&!o.alerted&&!o.special)) continue; edge=(p.behind?(x<W/2?1:-1):x-W/2)<0?-1:1; x=edge<0?16*k:W-16*k; y=clamp(y,H*.22,H*.6); if(cls==='kp') for(const r of rim) if(r.e===edge&&Math.abs(r.y-y)<27*k) y=r.y+27*k }
      if(L){ if(cls==='mk'&&o.lost&&!o.special&&!st.obs&&!/tank|ship|vehicle/.test(o.kind)) continue; const dx=x-L.cx, dy=y-L.cy; if(dx*dx+dy*dy>(L.r*.93)**2) continue } // 조준경 안에서는 보이는 적에게만 화살표(중요한 적과 탈것, 포병 관측은 흐리게 남긴다)
      // 가까이 겹친 표시는 하나로 묶고 수를 적는다
      if(!L){ const c=near.find(z=>Math.abs(z.x-x)<(cls==='kp'?20:15)*k&&Math.abs(z.y-y)<(edge?30:17)*k); if(c){ c.n++; c.al=c.al||o.alerted; c.sp=c.sp||o.special; continue } near.push({x,y,n:1,al:o.alerted,sp:o.special,i:n}); if(edge&&cls==='mk') rim.push({e:edge,y}) }
      let e=P[n]; if(!e){ e=h('div.'+markNode[cls],{html:svg}); q.marks.append(e); P.push(e); e._x=-1 } n++; if(e.hidden) e.hidden=false; e.style.transform=`translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0)`;
      const c=cls+(o.alerted?' al':'')+(o.special?' sp':'')+(edge?' eg'+(edge<0?' el':' er'):'')+(vis&&!o.occluded?'':' oc')+(o.dist>260?' fa':'')+(cls==='kp'&&!edge&&gun(x,y)?' gn':''); if(e._c!==c){ e._c=c; e.className=c }
      // 이름은 화면 가장자리에서 잘리지 않게 안으로 밀고, 총과 단추 위에는 적지 않는다
      const hw=(o.label||'').length*5.4*k+10*k, lb=!edge&&(cls==='kp'||o.special)&&!gun(x,y-34*k)&&!over(y-(cls==='kp'?42:50)*k,x-hw,x+hw)?o.label||'':''; if(cls==='kp') names.push({e,x,y,lb}); else name(e,lb,x); if(n>=26) break }
    // 수를 적은 표시의 오른쪽에 다른 표시가 붙으면 수끼리 겹쳐 읽히지 않는다: 왼쪽 것에 더하고 오른쪽 것은 감춘다(이름 붙은 적은 그대로)
    near.sort((a,b)=>a.x-b.x); for(let i=0;i<near.length;i++){ const a=near[i]; if(a.off||a.sp) continue; for(let j=i+1;j<near.length;j++){ const b=near[j]; if(b.x-a.x>31*k) break; if(b.off||b.sp||Math.abs(b.y-a.y)>13*k||(a.n<2&&b.x-a.x>(cls==='kp'?20:15)*k)) continue; a.n+=b.n; a.al=a.al||b.al; b.off=true; P[b.i].hidden=true } }
    for(const c of near){ if(c.off) continue; const e=P[c.i], v=c.n>1?String(c.n):''; if(e._n!==v){ e._n=v; e.dataset.n=v; } if(c.al&&!/ al/.test(e._c)){ e._c+=' al'; e.className=e._c } if(c.sp&&!/ sp/.test(e._c)){ e._c+=' sp'; e.className=e._c } } if(L||!show) for(let i=0;i<n;i++) if(P[i]._n){ P[i]._n=''; P[i].dataset.n='' }
    // 우리 편 이름은 맨 위에 있는 방패 하나에만(아래 방패의 이름은 위 방패에 가린다)
    if(names.length){ let b=null; for(const c of names) if(c.lb&&!c.e.hidden&&(!b||c.y<b.y)) b=c; for(const c of names) name(c.e,c===b?c.lb:'',c.x) }
    for(let i=n;i<P.length;i++) if(!P[i].hidden) P[i].hidden=true }
  // 탄도 지식 5단계: 탄이 닿을 때 움직이는 표적이 있을 자리(엔진의 사람 자리와 탄이 나는 시간으로 잰다)
  const vel=new WeakMap(), lpool=[], lp={};
  function leads(c,L,lv){ let n=0; if(lv>=5&&m?.actors&&m.project&&c.tof>0&&c.range>0) for(const a of m.actors){ if(n>=3) break; if(a.side!=='enemy'||a.down||a.gone||a.safe||!a.pos) continue; let z=vel.get(a); if(!z){ vel.set(a,{x:a.pos.x,z:a.pos.z,t,vx:0,vz:0}); continue } const dt=t-z.t; if(dt>.09){ if(dt<.6){ z.vx+=((a.pos.x-z.x)/dt-z.vx)*.45; z.vz+=((a.pos.z-z.z)/dt-z.vz)*.45 } else z.vx=z.vz=0; z.x=a.pos.x; z.z=a.pos.z; z.t=t }
      if(Math.hypot(z.vx,z.vz)<.55||a.visible===false) continue; const f=c.tof*Math.min(1.6,a.pos.distanceTo(m.player.pos)/c.range); m.project(a.pos.x+z.vx*f,a.pos.y+(a.dy||0)+(a.low?.6:1.2),a.pos.z+z.vz*f,lp); if(!(Math.hypot(lp.x-L.cx,lp.y-L.cy)<L.r*.86)) continue;
      let e=lpool[n]; if(!e){ e=h('div.lead'); q.marks.append(e); lpool.push(e) } n++; e.hidden=false; e.style.transform=`translate3d(${lp.x.toFixed(1)}px,${lp.y.toFixed(1)}px,0)` } for(let i=n;i<lpool.length;i++) lpool[i].hidden=true }
  function scopeUI(s){ const c=s.scope||{}, L=lens(), k=u(); set(q.sc,'--cx',L.cx.toFixed(0)+'px'); set(q.sc,'--cy',L.cy.toFixed(0)+'px'); set(q.sc,'--r',L.r.toFixed(0)+'px');
    const rg=c.range; set($('.r b',q.data),'text',rg>0?String(Math.round(rg)):'---'); const wv=typeof c.wind==='number'?c.wind:(s.wind?.speed||0)*Math.cos(s.wind?.dir||0); set($('.w b',q.data),'text',Math.abs(wv).toFixed(1)); set($('.w svg',q.data),'--f',wv<0?'-1':'1'); set($('.w',q.data),'.calm',Math.abs(wv)<.3); set($('.z',q.data),'hidden',!(parseFloat(c.zoom)>0)); set($('.z b',q.data),'text',String(parseFloat(c.zoom)||2.5)); const hd=c.hold, lv=ball|0; set(q.data,'.tof',lv>=4&&rg>0&&c.tof>0); if(lv>=4&&c.tof>0) set($('.t b',q.data),'text',(+c.tof).toFixed(1)); leads(c,L,lv); set(q.hold,'hidden',!(lv>0&&hd&&rg>0&&(Math.abs(hd.up)>.15||Math.abs(hd.side)>.15))); if(!q.hold.hidden){ set($('.u b',q.hold),'text',Math.abs(hd.up).toFixed(1)); set($('.u',q.hold),'.dn',hd.up<0); set($('.s',q.hold),'hidden',lv<2||Math.abs(hd.side)<.15); set($('.s b',q.hold),'text',Math.abs(hd.side).toFixed(1)); set($('.s',q.hold),'.lf',hd.side<0) }
    const b=clamp(c.breath??1,0,1); const fg=q.br.querySelector('.fg'); fg.style.strokeDashoffset=(100-100*b).toFixed(1); set(q.br,'.low',b<.3);
    const T={civilian:'민간인입니다. 쏘지 않습니다',surrender:'항복한 병사입니다. 쏘지 않습니다',ally:'우리 편입니다. 쏘지 않습니다'}[c.blocked]; set(q.warn,'hidden',!T); if(T) set(q.warn.lastChild,'text',T); const A=T?null:c.aim, hot=!!A?.hot, wh=A&&(hot?'지금 쏘기':A.busy&&!A.fixed?'장전 중':A.fixed||(A.help?(whoT<60||!A.man?'네모 안을 겨누기':''):A.where||(A.man?(A.part==='head'?'머리를 겨누기':'몸통을 겨누기'):''))); if(A?.man){ whoT+=Math.min(.1,Math.max(0,t-whoL)) } whoL=t; set(q.who,'hidden',!A); set(q.who,'.hot',hot); set(q.lock,'hidden',!A&&!T); set(q.lock,'.keep',!!T); set(q.lock,'.hot',hot); { const bx=A?.box, w=bx?bx.w:18*k, hh=bx?bx.h:18*k; set(q.lock,'--lw',(Math.round(w*2)/2)+'px'); set(q.lock,'--lh',(Math.round(hh*2)/2)+'px'); if(A||T) q.lock.style.transform=`translate3d(${(bx?bx.x:L.cx).toFixed(1)}px,${(bx?bx.y:L.cy).toFixed(1)}px,0)`; /* 앞질러 겨누는 네모가 누구 것인지 잇는 줄 */ const ex=bx?bx.lx-bx.x:0, ey=bx?bx.ly-bx.y:0, el=Math.hypot(ex,ey), led=!!bx&&el>Math.min(bx.w,bx.h)+5*k; set(q.lock,'.led',led); if(led){ set(q.lock,'--ll',el.toFixed(0)+'px'); set(q.lock,'--la',(Math.atan2(ey,ex)*57.2958).toFixed(0)+'deg') } } if(A) set(q.who,'html',`<b>${chevronSVG}${A.thing?'목표':'적'}</b>${A.name?`<span>${markText(A.name)}</span>`:''}${wh?`<em>${markText(wh)}</em>`:''}`); const fo=(settings.aimMode==='toggle'||c.latched)&&!held; set(q.sfire,'hidden',!fo); set(el,'.fireon',!!fo); }
  // 숨 눈금: 렌즈 오른쪽 아래의 짧은 호. 렌즈가 낮은 화면(squat)에서는 엄지 밑이 아니라 조준판 위쪽 테두리를 따라 그린다
  function arc(sq){ const R=140, p=a=>[150+Math.cos(Math.PI*a)*R,150+Math.sin(Math.PI*a)*R].map(v=>v.toFixed(1)).join(' '), d=sq?`M${p(-.84)}A${R} ${R} 0 0 1 ${p(-.16)}`:`M${p(.352)}A${R} ${R} 0 0 0 ${p(.2)}`; for(const e of q.br.querySelectorAll('path')) e.setAttribute('d',d) }

  // ── 입력 ──
  const calm=()=>m?.def?.noFire==='ceasefire', fire=()=>(calm()?m?.aimCancel:m?.aimRelease)?.call(m);
  const at=e=>stage.toLocal(e.clientX,e.clientY); let look=null; const X_PAD=14;
  const inX=p=>{ const r=q.x.getBoundingClientRect(); return p.clientX>r.left-X_PAD&&p.clientX<r.right+X_PAD&&p.clientY>r.top-X_PAD&&p.clientY<r.bottom+X_PAD };
  const sens=()=>mode==='scope'?(settings.sensScope??1):(settings.sensHip??1);
  q.pad.addEventListener('pointerdown',e=>{ if(e.button||!m||mode==='intro'||mode==='end') return; e.preventDefault(); e.stopPropagation(); audio.init(); q.pad.setPointerCapture?.(e.pointerId); const p=at(e); held={id:e.pointerId,x:p.x,y:p.y,t:performance.now(),moved:0}; q.pad.classList.add('held'); if(settings.vibrate!==false) navigator.vibrate?.(8);
    if(st.mounted||st.lens==='mounted'){ m.mountedFire?.(true); held.mg=true } else if(settings.aimMode==='toggle'&&mode==='scope'){ held.fire=true } else m.aimStart?.() });
  q.pad.addEventListener('pointermove',e=>{ if(!held||e.pointerId!==held.id) return; const p=at(e), dx=(p.x-held.x)/u(), dy=(p.y-held.y)/u(); held.x=p.x; held.y=p.y; held.moved+=Math.abs(dx)+Math.abs(dy); const s=sens(), iy=settings.invert?-1:1; (held.mg?m?.look:m?.aimMove)?.call(m,dx*s,dy*s*iy); const c=!held.mg&&mode==='scope'&&settings.aimMode!=='toggle'&&inX(e); if(c!==held.cancel){ held.cancel=c; q.x.classList.toggle('hot',c); if(c) audio.sfx('ui_tap',{vol:.5}) } });
  const padUp=e=>{ if(!held||e.pointerId!==held.id) return; const H=held; held=null; q.pad.classList.remove('held'); q.x.classList.remove('hot'); if(!m) return; if(H.mg){ m.mountedFire?.(false); return } if(e.type==='pointercancel'||H.cancel){ m.aimCancel?.(); toggled=false; return }
    if(settings.aimMode==='toggle'){ if(H.fire&&H.moved<10){ if(calm()) toggled=false; fire() } else toggled=true; return } fire() };
  q.pad.addEventListener('pointerup',padUp); q.pad.addEventListener('pointercancel',padUp);
  el.addEventListener('pointerdown',e=>{ if(!m||e.button===1) return; if(mode==='cam'){ m.skipCam?.(); return } if(e.target.closest('button,.pad,.tut')) return; audio.init(); if(e.button===2){ mouseAim=true; m.aimStart?.() } const p=at(e); look={id:e.pointerId,x:p.x,y:p.y,x0:p.x,y0:p.y,t:performance.now(),far:0,b:e.button}; el.setPointerCapture?.(e.pointerId) });
  el.addEventListener('pointermove',e=>{ if(!look||e.pointerId!==look.id||!m) return; const p=at(e), dx=(p.x-look.x)/u(), dy=(p.y-look.y)/u(); look.x=p.x; look.y=p.y; look.far+=Math.abs(dx)+Math.abs(dy); const s=sens(), iy=settings.invert?-1:1; if(mode==='scope'||look.hold) m.aimMove?.(dx*s,dy*s*iy); else m.look?.(dx*s,dy*s*iy); if(look.hold){ const c=mode==='scope'&&settings.aimMode!=='toggle'&&inX(e); if(c!==!!look.cancel){ look.cancel=c; q.x.classList.toggle('hot',c); if(c) audio.sfx('ui_tap',{vol:.5}) } } });
  // 전장을 톡 누르면 그쪽을 겨눠 조준경을 열어 두고, 열린 채 다시 톡 누르면 쏜다
  function tapWorld(L){ if(!m||st.mounted||st.lens==='mounted'||st.lens==='binocular'||st.obs||mode==='intro'||mode==='end') return; if(mode==='scope'){ if(st.scope?.latched||toggled) calm()?(toggled=false,m.aimCancel?.()):(m.trigger||m.aimRelease)?.call(m) } else if(mode==='hip'&&settings.tapAim!==false) m.tapAim?.(L.x0,L.y0) }
  let mouseAim=false; const lookUp=e=>{ if(look&&e.pointerId===look.id){ const L=look; look=null; if(L.hold){ q.x.classList.remove('hot'); if(settings.aimMode==='toggle'&&e.type==='pointerup'){ toggled=true; return } if(e.type==='pointercancel'||L.cancel) m?.aimCancel?.(); else fire(); return } if(!mouseAim&&e.type==='pointerup'&&L.far<7&&performance.now()-L.t<240) tapWorld(L); if(mouseAim){ mouseAim=false; e.type==='pointercancel'?m?.aimCancel?.():fire() } } }; el.addEventListener('pointerup',lookUp); el.addEventListener('pointercancel',lookUp); el.addEventListener('contextmenu',e=>e.preventDefault());
  press(q.x,()=>{ toggled=false; m?.aimCancel?.() },{sfx:'ui_back'}); press(q.sfire,()=>(st.scope?.latched&&m?.trigger?m.trigger():m?.aimRelease?.()),{sfx:null});
  press(q.rel,()=>m?.reload?.()); press(q.duck,()=>{ ducked=!q.duck.classList.contains('on'); m?.duck?.(ducked); ducked=false }); press(q.call2,()=>{ audio.sfx('radio_on'); m?.mark?.() });
  const keys={}; const kd=e=>{ if(!m||e.repeat||e.target.matches?.('input')) return; const k=e.key.toLowerCase(); keys[k]=1; if(k===' '){ e.preventDefault(); if(st.mounted) m.mountedFire?.(true); else mode==='scope'?fire():m.aimStart?.() } else if(k==='r') m.reload?.(); else if(k==='c'||k==='control') q.duck.click(); else if(k==='x') m.aimCancel?.(); else if(k==='f') m.mark?.(); else if(k>='1'&&k<='3') q.sups.children[+k-1]?.click(); else if(k==='escape'||k==='p') onPause?.() };
  const ku=e=>{ const k=e.key.toLowerCase(); keys[k]=0; if(k===' '&&st.mounted) m?.mountedFire?.(false) }; addEventListener('keydown',kd); addEventListener('keyup',ku);
  function keyLook(dt){ if(!m) return; const x=(keys.arrowright||keys.d?1:0)-(keys.arrowleft||keys.a?1:0), y=(keys.arrowdown||keys.s?1:0)-(keys.arrowup||keys.w?1:0); if(!x&&!y) return; const v=(mode==='scope'?90:260)*dt*sens(); (mode==='scope'?m.aimMove:m.look)?.call(m,x*v,y*v) }

  // ── 도입 자막 ──
  function introCap({place='',date='',who='',portrait:face='',text='',mark}={}){ const c=q.intro; if(place||date){ $('.cap b',c).textContent=place; $('.cap span',c).textContent=date; $('.cap',c).classList.remove('in'); void c.offsetWidth; $('.cap',c).classList.add('in') } const l=$('.line',c), pc=$('.pic',c), id=face||who; if(text){ const on=id!=='radio'&&has('portrait',id); if(on&&pc._id!==id){ pc._id=id; pc.style.backgroundImage=portrait(id); pc.classList.remove('in'); void pc.offsetWidth; pc.classList.add('in') } pc.hidden=!on; l.classList.toggle('face',on); $('b',l).textContent=PEOPLE[who]||who; $('p',l).innerHTML=markText(text,mark); l.classList.remove('in'); void l.offsetWidth; l.classList.add('in') } else if(!place&&!date) l.classList.remove('in') }

  function layout(){ el.classList.toggle('lefty',!!settings.leftHand); el.classList.toggle('cb',!!settings.colorblind); el.classList.toggle('tog',settings.aimMode==='toggle'); const hu=stage.h/stage.u; el.classList.toggle('short',hu<690); el.classList.toggle('squat',hu<640); arc(hu<640); el.style.setProperty('--py',(settings.padY||0)*(settings.padY>0?26:12)) }   // --py: 조준판 높이(설정)
  layout(); const offRes=stage.onResize(layout);
  return { el, q, bind, unbind, hush, guide, update:dt=>{ keyLook(dt); update(dt) }, radio, banner, call, introCap, layout, reset, get mode(){ return mode }, get held(){ return !!held },
    destroy(){ alive=false; unbind(); offRes(); removeEventListener('keydown',kd); removeEventListener('keyup',ku); el.remove() } };
}
