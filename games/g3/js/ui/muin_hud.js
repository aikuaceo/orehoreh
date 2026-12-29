// 무인의 전장 화면: 궁극기 둘레의 네 방위, 「이크!」 붓글씨, 사신강림의 네 마디, 외치는 얼굴. hud.js 가 만들 때 한 번 부른다.
//   신호: sabang{kind,on,n,open} · sabangStrike · shout{text,big,x,y,z} · sasin{i,word} (fx/skills_muin/play.js). 신호가 없으면 skill 만 보고 스스로 센다.
import {h,u,tap} from './dom.js'; import {KIT} from '../data/kit.js'; import {SKILLS} from '../data/skills.js'; import {SPIRITS,SABANG} from '../data/skills_muin.js'; import {putBust} from './art.js'; import {app,sfx} from './app.js';
export const muin=KIT.id==='muin', shoutMood=muin?'shout':undefined;
if(muin&&typeof document!=='undefined'){ document.documentElement.classList.add('muin'); document.title='무명 — 늙은 광복군이 1950년에 다시 일어섰습니다' }
const COL={dragon:'#3fe0c0',tiger:'#a9dcff',bird:'#ff7434',turtle:'#6f98ff'}, NM={dragon:'청룡',tiger:'백호',bird:'주작',turtle:'현무'};
// 등 뒤에서 본 자리: 좌청룡 우백호 전주작 후현무
const AT={dragon:180,tiger:0,bird:-90,turtle:90}, NS='http://www.w3.org/2000/svg';
/** 붓으로 그은 활 하나(가운데가 두껍고 끝이 가늘다) */
function arc(deg,R=43,w=6.4,span=66){ const a=t=>(deg+t*span/2)*Math.PI/180, P=(r,t)=>`${(Math.cos(a(t))*r).toFixed(2)} ${(Math.sin(a(t))*r).toFixed(2)}`, N=8, o=[], q=[]; for(let i=0;i<=N;i++){ const t=-1+2*i/N, k=Math.sqrt(Math.max(0,1-t*t)), j=((i*37)%5-2)*.22; o.push(P(R+w*.5*k+.6+j,t)); q.push(P(R-w*.5*k+.4-j,t)) } return 'M'+o.join('L')+'L'+q.reverse().join('L')+'Z' }
export function muinHud(root,E,stage){ if(!muin) return null; root.classList.add('mu');
  const svg=document.createElementNS(NS,'svg'); svg.setAttribute('viewBox','-54 -54 108 108'); const seg={}; for(const k of SABANG){ const g=document.createElementNS(NS,'g'), b=document.createElementNS(NS,'path'), p=document.createElementNS(NS,'path'); b.setAttribute('d',arc(AT[k])); b.setAttribute('class','b'); p.setAttribute('d',arc(AT[k])); p.setAttribute('class','p'); g.append(b,p); g.style.color=COL[k]; svg.append(g); seg[k]=g }
  const lab=h('b.sbl'), ring=h('div.sabr',lab); ring.prepend(svg); E.ult.el.append(ring); let on={}, open=false, f=null, off=[], own=false, seen=false, labT=0, ikT=-9, now=0, busy=null, own_={}, ulz=0, hid=false;
  /* 위아래 검은 띠가 내려오는 장면(사신강림, 우두머리 등장)에서는 단추와 알림이 비켜선다 */ const veil=()=>{ const v=ulz>0||(f?.F?.rig?.bars||0)>.03; if(v!==hid){ hid=v; root.classList.toggle('ultz',v) } };
  const paint=()=>{ for(const k of SABANG) seg[k].classList.toggle('on',!!on[k]); ring.classList.toggle('open',open) };
  function light(k,o,n,op){ const fresh=!on[k]; on=Object.fromEntries(SABANG.map(q=>[q,o.includes(q)])); const was=open; open=!!op; paint(); if(k&&NM[k]){ seg[k].classList.remove('hit'); void seg[k].getBBox?.(); seg[k].classList.add('hit'); lab.textContent=NM[k]; lab.style.color=COL[k]; lab.classList.remove('go'); void lab.offsetWidth; lab.classList.add('go') } if(open&&!was) opened() }
  function opened(){ E.sbo?.remove(); const el=h('div.sbo',h('i'),h('b','사방이 열렸다'),h('i')); E.sbo=el; E.over.append(el); /* 소리는 fx/skills_muin/play.js 의 sabang_open */ setTimeout(()=>el.remove(),1500) }
  /** 기합. 한 번에 하나, 두 번 잇따르지 않게 */
  function ike(e){ const t=performance.now()/1000; if(t-ikT<(e.big?.6:1.6)) return; ikT=t; busy?.remove(); const p=f?.project&&e.x!=null?f.project(e.x,(e.y??1.2)+.2,e.z):{x:stage.w/2,y:stage.h*.4,vis:true}; if(p.vis===false) return; const s=stage.u, big=!!e.big, lo=E.cut?.isConnected?(big?216:200):64 /* 기술 이름 띠와 겹치지 않게 그 아래로 */, x=Math.min(stage.w-90*s,Math.max(90*s,p.x+(big?0:46*s))), y=Math.min(stage.h*.62,Math.max(lo*s,p.y-(big?20:6)*s)); const el=h('div.ikeu'+(big?'.big':''),h('b',e.text||'이크!')); el.style.left=x+'px'; el.style.top=y+'px'; el.style.setProperty('--r',(Math.random()*12-9).toFixed(1)+'deg'); busy=el; E.over.append(el); setTimeout(()=>el.remove(),820) }
  /** 사신강림: 네 신이 내려올 때마다 그쪽에 한 마디 */
  const SIDE=['dragon','tiger','bird','turtle'], PL=['l','r','t','b'];
  function sasin(e){ const k=SIDE[e.i]; if(!k) return; const el=h('div.sasn.'+PL[e.i],h('b',[...(e.word||'')].map(c=>h('i',c)))); el.style.setProperty('--k',COL[k]); E.over.append(el); setTimeout(()=>el.remove(),2300-e.i*330) }
  return app.muHud={ light,ike,sasin,opened, sub:s=>{ const p=SPIRITS[s.spirit]; return p&&!s.ult?`${p.dir}쪽을 지키는 ${p.name}`:'' },
    field(F){ for(const o of off) o?.(); off=[]; f=F; on={}; open=false; seen=false; own_={}; ulz=0; veil(); paint(); if(!F) return; const L=(n,fn)=>{ const r=F.on(n,fn); off.push(typeof r==='function'?r:()=>F.off?.(n,fn)) };
      L('sabang',e=>{ seen=true; light(e.kind,e.on||[],e.n,e.open) }); L('sabangStrike',()=>{ on={}; open=false; paint(); ring.classList.remove('burst'); void ring.offsetWidth; ring.classList.add('burst') }); L('shout',ike); L('sasin',sasin);
      L('skill',e=>{ if(seen||e.who&&e.who!=='mumyeong'&&e.who!=='무인') return; const k=SKILLS[e.id]?.spirit; if(k&&NM[k]){ own_[k]=1; const l=SABANG.filter(q=>own_[q]); light(k,l,l.length,l.length===4); if(l.length===4) setTimeout(()=>{ own_={}; on={}; open=false; paint() },5000) } }) },
    /** 피해 숫자가 비켜 앉을 자리(무대 px): 나와 있는 신들의 얼굴과 주인공의 몸. numbers.js 가 쓰라고 둔다 → [{x,y,r}] */
    faces(){ const L=[], I=f?.F; if(!I||!f.project) return L; const put=(x,y,z,R)=>{ const p=f.project(x,y,z); if(p.vis) L.push({x:p.x,y:p.y,r:Math.min(stage.h*.3,Math.abs(f.project(x,y+R,z).y-p.y))}) }; for(const q of I.fx?.muin?.S?.live||[]) if((q.opacity??1)>.3){ const v=q.where('head'); put(v.x,v.y,v.z,.62*(q.group?.scale?.x||1.4)) } const H=I.hero; if(H) put(H.x,H.y+1.1,H.z,.8); return L },
    tick(dt,S){ now+=dt; if(ulz>0) ulz-=dt; veil(); const s=S?.sabang; if(s&&seen){ let ch=false; for(const k of SABANG) if(!!s[k]!==!!on[k]){ on[k]=!!s[k]; ch=true } if(!!s.open!==open){ open=!!s.open; ch=true } if(ch) paint() } },
    /** 궁극기: 외치는 얼굴이 화면 반을 채우고 이름이 붙는다 */
    ultCut(s){ ulz=1; veil(); E.cut?.remove(); const el=h('div.mcut',h('div.mk'),putBust(h('div.mf'),'mumyeong','shout'),h('div.mw',h('b',s.name),h('span','좌청룡 우백호 전주작 후현무'))); E.cut=el; E.over.append(el); setTimeout(()=>el.remove(),900) } } }
