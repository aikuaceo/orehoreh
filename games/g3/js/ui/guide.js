// 처음 한 번만 나오는 네 걸음 길잡이. 첫 싸움에서 세 걸음, 둘째 장에서 성장 단추가 열릴 때 마지막 한 걸음. 전장은 뒤에서 아주 천천히 움직이고, 장이 끝나거나 다른 화면이 열리면 스스로 물러난다.
import {h,tap} from './dom.js'; import {app,sfx} from './app.js'; import {P,touch,save} from '../data/profile.js';
const STEP=[
  {at:'.auto',t:'무명은 스스로 싸웁니다',p:'지켜보기만 해도 길이 열립니다. 직접 움직이고 싶을 때 여기를 눌러 자동을 끄세요.'},
  {at:'.hx',all:'.hx',t:'육각형은 무예입니다',p:'먹이 다시 차오르면 눌러서 쓸 수 있습니다. 가장 큰 칸은 무명검입니다.'},
  {at:'.save,.waves',t:'물리치는 것보다 먼저',p:'푸른 선과 방패는 우리 편, 붉은 선은 적입니다. 사람들이 무사히 지나가야 그 장이 끝납니다. 숫자는 지킨 사람의 수입니다.'},
  {at:'.sc[data-go=growth]',t:'먹이 모이면 몸을 다지세요',p:'성장에서 단련하면 힘이 오릅니다. 새 단추는 장을 지날 때마다 하나씩 열리고, 붉은 점은 지금 할 일이 있다는 뜻입니다.'},
];
export function guide(){ if(app.guide) return app.guide; const two=P.guide>=1, S=two?STEP.slice(3):STEP.slice(0,3); let i=0; const ring=h('div.g-ring'), box=h('div.g-box'), el=h('div.guide',ring,box);
  const end=()=>{ if(!app.guide) return; app.guide=null; off?.(); app.field?.setSpeed?.(P.set.speed||1); el.classList.add('out'); setTimeout(()=>el.remove(),260); P.guide=two?2:1; touch('guide'); save() };
  const next=()=>{ if(!app.guide) return; if(++i>=S.length) end(); else draw() }; tap(el,e=>{ if(!box.contains(e.target)) next() });
  function draw(){ const s=S[i], last=i===S.length-1, hud=document.getElementById('hud'), R=app.stage, U=R.u; let a=null; for(const q of s.at.split(',')){ for(const t of hud.querySelectorAll(s.all||q)){ const b=box4(t); if(!b||t.hidden) continue; a=a?{x0:Math.min(a.x0,b.x0),y0:Math.min(a.y0,b.y0),x1:Math.max(a.x1,b.x1),y1:Math.max(a.y1,b.y1)}:b; if(!s.all) break } if(a) break }
    a=a||{x0:R.w/2-30*U,y0:R.h/2-30*U,x1:R.w/2+30*U,y1:R.h/2+30*U}; const p=6*U, m=5*U, x0=Math.max(m,a.x0-p), y0=Math.max(m,a.y0-p), x1=Math.min(R.w-m,a.x1+p), y1=Math.min(R.h-m,a.y1+p); Object.assign(ring.style,{left:x0+'px',top:y0+'px',width:x1-x0+'px',height:y1-y0+'px'});
    box.replaceChildren(h('small',two?'한 가지 더':`${i+1} / ${S.length}`),h('b',s.t),h('p',s.p),h('div.g-b',last?h('i'):tap(h('button.g-skip','그만 보기'),end,{sound:'ui_back'}),tap(h('button.b1.r.s',h('span',last?(two?'알겠습니다':'시작하기'):'다음')),next,{sound:'ui_confirm'}))); const bw=256*U, cx=(x0+x1)/2, up=(y0+y1)/2>R.h/2; box.style.left=Math.max(14*U,Math.min(R.w-bw-14*U,cx-bw/2))+'px'; box.style.top=box.style.bottom=''; if(up) box.style.bottom=R.h-y0+15*U+'px'; else box.style.top=y1+15*U+'px'; box.style.animation='none'; void box.offsetWidth; box.style.animation='' }
  /** 화면을 돌려 세웠을 때도 맞는 무대 좌표의 네모 */
  function box4(t){ const r=t.getBoundingClientRect(); if(!r.width) return null; const a=app.stage.toLocal(r.left,r.top), b=app.stage.toLocal(r.right,r.bottom); return {x0:Math.min(a.x,b.x),y0:Math.min(a.y,b.y),x1:Math.max(a.x,b.x),y1:Math.max(a.y,b.y)} }
  document.getElementById('scene').append(el); app.guide={next,end}; app.field?.setSpeed?.(.18); draw(); sfx('page'); const off=app.stage.onResize(()=>el.isConnected&&app.guide&&draw()); return app.guide }
