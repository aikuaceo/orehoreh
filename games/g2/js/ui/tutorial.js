// 첫 임무 안내: 노을 하사가 네 단계로 짧게 알려 준다. 실제로 해 보면 다음으로 넘어간다.
import {h} from './dom.js';
import {icon, chevronSVG, keepSVG} from './icons.js';
const STEPS=[
  { t:'빨간 화살표만 쏜다', legend:1, p:'화면을 끌어 둘러봐라.', at:'mid', check:(s,h0,c)=>c.look>60&&c.age>2.6||s.phase==='scope' },
  { t:'조준판을 누르고 있기', p:'누르고 있는 동안 조준경을 들여다본다. 그대로 끌어서 겨눈다.', at:'pad', check:s=>s.phase==='scope' },
  { t:'손을 떼면 발사', p:'붉은 네모 안에 가운데 점을 넣는다. ‘지금 쏘기’가 뜨면 손을 뗀다. 쏘지 않으려면 X 위에서 떼면 된다.', at:'top', check:(s,h0,c)=>c.shot },
  { t:'위험하면 숙이기', p:'적이 우리를 보면 숙여라. 숙이고 있는 동안 장전도 할 수 있다.', at:'duck', check:s=>s.cover===true||s.cover>.5||s.ducked },
];
/** 표시 두 가지의 뜻. 안내와 브리핑이 함께 쓴다 */
export const legend=()=>h('div.legend',h('div.lg.hit',h('i',{html:chevronSVG}),h('span','적. 몸통을 겨눈다')),h('div.lg.keep',h('i',{html:keepSVG}),h('span','우리 편과 피란민. 쏘지 않는다')));
export function createTutorial({hud, stage, mission, done}){
  const box=hud.q.tut, c={look:0,shot:false,age:0}; let i=-1, wait=0, alive=true; const off=[]; for(const n of ['hit','miss']){ const f=mission.on(n,()=>c.shot=true); if(typeof f==='function') off.push(f) }
  const lk=mission.look; mission.look=(x,y)=>{ c.look+=Math.abs(x)+Math.abs(y); return lk.call(mission,x,y) };
  function show(){ const s=STEPS[i], u=stage.u, W=stage.w, H=stage.h; box.hidden=false; const rect=el=>{ const r=el.getBoundingClientRect(), a=stage.toLocal(r.left,r.top); return {x:a.x+r.width/2,y:a.y+r.height/2,r:r.width/2+10*u} };
    let hole=null, y; hud.guide(s.at); hud.hush(s.at==='top'); /* 조준경을 들여다보는 걸음의 쪽지는 무전 카드 자리(맨 위)에: 렌즈를 가리지 않는다 */ if(s.at==='top') y=null; else if(s.at==='pad'){ hole=rect(hud.q.pad); y=H-330*u } else if(s.at==='duck'){ hole=rect(hud.q.duck); y=H-330*u } else y=H*.60;
    box.innerHTML=''; if(hole) box.append(h('div.ring',{style:{left:hole.x+'px',top:hole.y+'px',width:hole.r*2+'px',height:hole.r*2+'px'}})); if(s.at==='mid') box.append(h('div.finger.drag',{style:{left:W*.64+'px',top:H*.53+'px'},html:icon('tap')}));
    box.append(h('div.say.paper'+(s.at==='mid'?'.side':s.at==='top'?'.high':''),y==null?{}:{style:{top:y+'px'}},h('small','노을 하사'),h('b',s.t),s.legend?legend():null,h('p',s.p),h('div.dots',STEPS.map((_,k)=>h('i'+(k<=i?'.on':'')))))) }
  function hide(){ hud.hush(false); hud.guide(); box.hidden=true; box.innerHTML='' }
  off.push(stage.onResize(()=>requestAnimationFrame(()=>{ if(alive&&i>=0&&i<STEPS.length&&!box.hidden) show() })));   // 전화기를 돌리면 쪽지와 고리도 다시 놓는다
  function next(){ i++; while(i<2&&mission.state?.phase==='scope'||i===2&&c.shot) i++; /* 이미 해 본 걸음은 건너뛴다 */ if(STEPS[i]?.at==='duck'&&mission.state?.phase==='scope'){ c.hid=true; return } if(i>=STEPS.length){ hide(); alive=false; mission.look=lk; off.forEach(f=>f()); done(); return } show() }
  return { update(dt){ if(!alive) return; const s=mission.state||{}; if(s.phase==='intro') return; if(s.phase==='end'){ hide(); alive=false; done(); return } if(i<0){ wait+=dt; if(wait>.8){ wait=0; next() } return } if(wait>0){ wait-=dt; if(wait<=0) next(); return } c.age+=dt;
    // 숙이기 안내: 조준경을 들여다보는 동안에는 숙이기 단추가 없으니 감추고, 모두 9초가 지나면 스스로 접는다
    if(STEPS[i].at==='duck'){ const inS=s.phase==='scope'||s.phase==='bulletcam'; if(inS!==!!c.hid){ c.hid=inS; if(inS) hide(); else show() } if(inS) return; if((c.dt=(c.dt||0)+dt)>9){ next(); return } }
    if(STEPS[i].check(s,hud,c)){ hide(); wait=.55 } },
    get step(){ return i }, skip(){ i=STEPS.length-1; next() }, destroy(){ alive=false; hud.hush(false); hud.guide(); off.forEach(f=>f()); mission.look=lk } };
}

// 소총이 아닌 임무에서 처음 한 번만 보여 주는 짧은 귀띔. 한 번 써 보거나 잠시 지나면 사라진다.
const HINTS={
  navalgun:{ t:'함포는 앞질러 쏜다', p:'조준판을 누르고 있으면 포 조준경이 열린다. 포탄이 닿는 동안 배가 움직인다. 배가 가는 앞쪽을 겨누고 손을 떼.', at:'pad' },
  m1919:{ t:'짧게 끊어 쏘기', p:'단추를 누르고 있는 동안 쏜다. 빈 곳을 끌어 겨눠라. 총열이 붉어지면 잠깐 쉬어.', at:'pad' },
  rr75:{ t:'무거운 포탄 한 발', p:'조준판을 누르고 겨눈 뒤 손을 떼면 나간다. 다시 넣는 데 시간이 걸리니 한 발씩 아껴 쏴.', at:'pad' },
  bazooka:{ t:'로켓은 크게 휜다', p:'멀수록 위를 겨눠라. 전차는 앞이 두껍다. 옆이나 뒤, 궤도를 노려.', at:'pad' },
  binocular:{ t:'좌표를 불러 주기', p:'조준판을 누르고 표적을 원 안에 넣은 다음, 포격 요청을 눌러라. 첫 탄은 어긋난다. 고쳐 부르면 가까워진다.', at:'pad' },
  iron:{ t:'망원조준경이 없다', p:'조준판을 누르고 있으면 가늠자를 들여다본다. 가늠쇠 끝에 표적을 얹고 손을 떼. 여덟 발까지 이어서 쏠 수 있다.', at:'pad' },
  m2sniper:{ t:'멀리 가는 한 발', p:'중기관총에 조준경을 얹고 한 발씩 쏜다. 멀어도 닿지만 다시 겨누는 데 시간이 걸린다. 바람을 보고 쏴.', at:'pad' },
  watch:{ t:'오늘 밤은 쏘지 않는다', p:'조준경으로 지켜보기만 한다. 빈 곳을 끌면 고개가 돌아가고, 누르고 있으면 가까이 보인다.', at:'pad' } };
HINTS.m2hb=HINTS.m16quad=HINTS.m1919;
export function createHint(id, {hud, stage, mission, done}){
  const s=HINTS[id], box=hud.q.tut; let t=0, on=false, alive=!!s; const off=[]; if(!s){ done(); return {update(){},destroy(){}} } let used=false; for(const n of ['shot','hit','miss','obs']){ const f=mission.on(n,()=>used=true); if(typeof f==='function') off.push(f) }
  const show=()=>{ on=true; const u=stage.u, r=hud.q.pad.getBoundingClientRect(), a=stage.toLocal(r.left,r.top), R=r.width/2+10*u; hud.guide('pad'); box.hidden=false; box.innerHTML=''; box.append(h('div.ring',{style:{left:a.x+r.width/2+'px',top:a.y+r.height/2+'px',width:R*2+'px',height:R*2+'px'}}), h('div.say.paper',{style:{top:Math.max(stage.h*.30,stage.h-352*u)+'px'}},h('small','노을 하사'),h('b',s.t),h('p',s.p))) };
  off.push(stage.onResize(()=>requestAnimationFrame(()=>{ if(alive&&on) show() })));
  const end=()=>{ if(!alive) return; alive=false; hud.guide(); box.hidden=true; box.innerHTML=''; off.forEach(f=>f()); done() };
  return { update(dt){ if(!alive) return; const st=mission.state||{}; if(st.phase==='intro'||st.phase==='load'||st.phase==='ready') return; if(st.phase==='end') return end(); t+=dt; if(!on){ if(t>.9) show(); return } if((used&&t>2.4)||t>11||(st.phase==='scope'&&t>5)) end() }, get step(){ return on?0:-1 }, destroy(){ alive=false; hud.guide(); off.forEach(f=>f()); box.hidden=true; box.innerHTML='' } };
}
