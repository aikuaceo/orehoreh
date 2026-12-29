// 처음 한 번만 나오는 길잡이. 싸움을 멈추지 않는다: 아래쪽 빈 곳에 쪽지 한 장이 나오고, 가리키는 자리에 붓 동그라미가 그려진다.
// 한번 해 보면 다음 쪽지로 넘어가고, 그냥 두어도 몇 초 뒤에 스스로 물러난다. 첫 싸움에 셋, 둘째 장에서 성장 단추가 열릴 때 하나.
import {h,tap} from './dom.js'; import {app,sfx} from './app.js'; import {P,touch,save} from '../data/profile.js'; import {SKILLS} from '../data/skills.js';
const touchy=()=>matchMedia('(pointer:coarse)').matches;
const STEP=[
  {hand:true,t:'지켜보기만 해도 싸웁니다',p:()=>touchy()?'화면 왼쪽을 끌면 직접 움직입니다. 손을 떼면 다시 스스로 싸웁니다.':'방향키를 누르면 직접 움직입니다. 손을 떼면 다시 스스로 싸웁니다.',did:S=>S?.stick?.on&&Math.hypot(S.stick.x,S.stick.y)>.35,s:7},
  {at:'.hx:not(.lk)',all:true,t:'육각형은 무예입니다',p:()=>`빛이 차오르면 눌러 보세요. 가장 큰 칸은 ${SKILLS.mumyeonggeom.name}입니다.`,press:'.hx',s:7},
  {at:'.save,.waves',t:'지키는 것이 먼저입니다',p:()=>'푸른빛은 우리 편, 붉은빛은 적입니다. 사람들이 무사히 지나가야 이깁니다.',s:7},
  {at:'.sc[data-go=growth]',t:'먹이 모이면 몸을 다지세요',p:()=>'성장에서 단련하면 힘이 오릅니다. 붉은 점은 지금 할 일이 있다는 뜻입니다.',s:14},
];
export function guide(){ if(app.guide) return app.guide; const two=P.guide>=1, S=two?STEP.slice(3):STEP.slice(0,3), hud=document.getElementById('hud'), st=app.stage; let i=-1, t=0, last=performance.now(), alive=true, seen=0;
  const ring=h('div.g-ring'), hand=h('div.g-hand',{hidden:true},h('i')), slip=h('button.g-slip'), el=h('div.guide',ring,hand,slip); tap(slip,()=>next(),{sound:'ui_tap'});
  const end=()=>{ if(!app.guide) return; app.guide=null; alive=false; removeEventListener('pointerup',pressed,true); el.classList.add('out'); setTimeout(()=>el.remove(),260); P.guide=two?2:1; touch('guide'); save() };
  const next=()=>{ if(!app.guide) return; if(++i>=S.length) return end(); const s=S[i]; t=0; seen=0; slip.replaceChildren(h('span.g-i',h('b',s.t),h('span.g-p',s.p())),h('span.g-nx',i===S.length-1?'알겠습니다':'다음')); slip.classList.remove('in'); void slip.offsetWidth; slip.classList.add('in'); hand.hidden=!s.hand; ring.hidden=!!s.hand; place(); sfx('page',{vol:.5}) };
  /** 해 보았다: 쪽지가 한 번 밝아지고 다음으로 */
  const did=()=>{ if(seen) return; seen=1; slip.classList.add('ok'); sfx('ui_gain',{vol:.5}); setTimeout(()=>{ slip.classList.remove('ok'); if(app.guide&&seen) next() },700) };
  function pressed(e){ const s=S[i]; if(s?.press&&e.target.closest?.(s.press)) did() } addEventListener('pointerup',pressed,true);
  /** 화면을 돌려 세웠을 때도 맞는 무대 좌표의 네모 */
  function box4(q){ const r=q.getBoundingClientRect(); if(!r.width||q.hidden) return null; const a=st.toLocal(r.left,r.top), b=st.toLocal(r.right,r.bottom); return {x0:Math.min(a.x,b.x),y0:Math.min(a.y,b.y),x1:Math.max(a.x,b.x),y1:Math.max(a.y,b.y)} }
  const around=L=>{ let a=null; for(const q of L){ const b=box4(q); if(b) a=a?{x0:Math.min(a.x0,b.x0),y0:Math.min(a.y0,b.y0),x1:Math.max(a.x1,b.x1),y1:Math.max(a.y1,b.y1)}:b } return a };
  /** 쪽지는 왼쪽 단추 줄과 오른쪽 무예 칸 사이의 빈 곳에 둔다. 그 사이가 좁으면 단추 줄 위로 올린다 */
  function place(){ const s=S[i]; if(!s) return; const U=st.u, L=around(hud.querySelectorAll('.bl .sc')), K=around(hud.querySelectorAll('.sk-c .hx,.sk-c .auto,.sk-c .sq,.pst,.atk,.dsh')); const x0=Math.max(10*U,(L?.x1||0)+8*U), x1=(K?K.x0:st.w)-8*U, room=x1-x0, W=Math.min(room,318*U), low=room>=232*U; const w=low?W:Math.min(300*U,x1-10*U); Object.assign(slip.style,{width:w+'px',left:(low?Math.min(x0+(room-w)/2,st.w/2-w/2>x0&&st.w/2+w/2<x1?st.w/2-w/2:x0+(room-w)/2):10*U)+'px',bottom:(low?8:62)*U+'px'});
    if(s.hand){ hand.style.left=Math.max(92*U,x0*.6)+'px'; hand.style.bottom=(low?92:150)*U+'px'; return } let a=null; for(const q of s.at.split(',')){ a=around(s.all?hud.querySelectorAll(q):[...hud.querySelectorAll(q)].slice(0,1)); if(a) break } ring.hidden=!a; if(!a) return; const p=6*U, m=3*U, q0=Math.max(m,a.x0-p), r0=Math.max(m,a.y0-p); Object.assign(ring.style,{left:q0+'px',top:r0+'px',width:Math.min(st.w-m,a.x1+p)-q0+'px',height:Math.min(st.h-m,a.y1+p)-r0+'px'}) }
  /** 싸움이 멈춘 동안(이야기, 다른 화면)에는 시간이 가지 않는다 */
  let pt=0; const loop=n=>{ if(!alive) return; const dt=Math.min(.1,(n-last)/1000); last=n; const F=app.field, s=S[i]; if(F&&s&&!document.hidden&&!app.frozen){ t+=dt; if((pt+=dt)>.15){ pt=0; place() } if(s.did?.(F.state)) did(); else if(t>s.s&&!seen){ seen=1; next() } } requestAnimationFrame(loop) };
  document.getElementById('scene').append(el); app.guide={next,end,get i(){ return i }}; next(); requestAnimationFrame(loop); return app.guide }
