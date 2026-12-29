// 제목 화면: 큰 그림 위에 글자와 단추만. 그림은 겹을 나누어 손가락·기울기에 따라 조금씩 움직인다.
import {h, button, press} from './dom.js';
import {icon} from './icons.js';
import {nextMission, winCount, missions} from '../data/profile.js';
import {has} from './photo.js';
export default async function title(ctx){
  const next=nextMission(), wins=winCount(), nb=next&&ctx.war.byId(next.battle);
  const ly=(n,i)=>h('div.ly.l'+i,has('title',n)?{style:{backgroundImage:`url(./assets/ui/title/${n}.webp)`}}:{}), art=h('div.tart',ly('back',0),h('div.tglow'),h('canvas.tfx'),ly('front',2),h('div.shade'));
  const el=h('div.screen.title',art,
    h('div.tname',h('div.tlogo',{role:'img','aria-label':'저격수'}),h('div.tsub','지켜낸 사람들')),
    h('div.tmenu',
      button('.btn.pri.big.wide.tstart',{},()=>{ ctx.audio.sfx('ui_confirm'); ctx.go(wins?'map':'map') },{sfx:null},h('span',wins?'이어서 하기':'시작')),
      nb&&wins?h('p.tnext',h('span.typed','다음 임무'),` ${nb.date.label} · ${nb.short}`):h('p.tnext',h('span.typed','1950년 6월 25일부터 1953년 7월 27일까지')),
      h('div.trow',button('.btn',{},()=>ctx.go('archive'),{},h('i',{html:icon('book')}),'기록관'),button('.btn',{},()=>ctx.go('settings'),{},h('i',{html:icon('gear')}),'설정')),
      h('p.tnote','이 게임의 부대와 등장인물은 지어낸 것입니다. 전투의 날짜와 곳, 결과는 기록을 따랐습니다.')));
  // 겹 움직임 + 떠다니는 연기·불티
  let mx=0,my=0,tx=0,ty=0,t=0; const L=[...art.querySelectorAll('.ly')], cv=art.querySelector('canvas'), c=cv.getContext('2d'); el.addEventListener('pointermove',e=>{ const p=ctx.stage.toLocal(e.clientX,e.clientY); tx=(p.x/ctx.stage.w-.5)*2; ty=(p.y/ctx.stage.h-.5)*2 }); const tilt=e=>{ if(e.gamma!=null){ tx=Math.max(-1,Math.min(1,e.gamma/25)); ty=Math.max(-1,Math.min(1,(e.beta-50)/30)) } }; addEventListener('deviceorientation',tilt);
  const P=Array.from({length:34},(_,i)=>({x:Math.random(),y:Math.random(),s:.4+Math.random()*1.5,v:.012+Math.random()*.03,w:Math.random()*6.3,h:i%5===0}));
  // 건너편에서 이따금 스치는 예광탄과 번쩍임(그림의 지평선 높이)
  const TR=[]; let nextTr=1.2; const horizon=()=>{ const k=ctx.stage.h/ctx.stage.u; return (300-(844-k)*.06)/k };
  const size=()=>{ const d=Math.min(devicePixelRatio||1,2); cv.width=ctx.stage.w*d/1.5; cv.height=ctx.stage.h*d/1.5 }; size(); const off=ctx.stage.onResize(size);
  let rest=0; return { el, update(dt){ if((rest+=dt)<.03) return; dt=Math.min(rest,.1); rest=0; /* 1초에 30번이면 넉넉하다 */ t+=dt; mx+=(tx-mx)*Math.min(1,dt*3); my+=(ty-my)*Math.min(1,dt*3); const u=ctx.stage.u; L.forEach((l,i)=>{ const k=[2.5,9][i]*u; l.style.transform=`translate3d(${(-mx*k+Math.sin(t*.35+i)*u*(i+1)*.5).toFixed(2)}px,${(-my*k*.7+Math.sin(t*.5+i*2)*u*(i+1)*.45).toFixed(2)}px,0) scale(1.05)` });
      const W=cv.width,H=cv.height; c.clearRect(0,0,W,H); for(const p of P){ p.y-=p.v*dt*(p.h?1.6:.7); p.x+=Math.sin(t*.7+p.w)*.0006+(p.h?.0009:.0004); if(p.y<-.02||p.x>1.03){ p.y=.55+Math.random()*.5; p.x=Math.random()*1.05-.05 } const a=(p.h?.75:.28)*Math.min(1,(1-p.y)*2+.2)*(.6+.4*Math.sin(t*3+p.w)); c.fillStyle=p.h?`rgba(255,172,74,${a})`:`rgba(214,226,226,${a})`; const s=p.s*u*(p.h?.8:1); c.beginPath(); c.arc(p.x*W,p.y*H,s,0,7); c.fill() }
      if((nextTr-=dt)<0){ nextTr=.9+Math.random()*2.6; const l=Math.random()<.7, n=1+(Math.random()*3|0), y=horizon()-.01+Math.random()*.045; for(let i=0;i<n;i++) TR.push({x:l?1.04:-.04,y:y+i*.002,vx:(l?-1:1)*(1.5+Math.random()*.4),vy:-.05-Math.random()*.10,a:1,d:i*.11}) }
      c.lineCap='round'; for(let i=TR.length-1;i>=0;i--){ const q=TR[i]; if((q.d-=dt)>0) continue; q.x+=q.vx*dt; q.y+=q.vy*dt; q.vy+=dt*.06; if(q.x<-.1||q.x>1.1){ TR.splice(i,1); continue } const g=c.createLinearGradient(q.x*W,q.y*H,(q.x-q.vx*.05)*W,(q.y-q.vy*.05)*H); g.addColorStop(0,'rgba(255,214,150,.95)'); g.addColorStop(1,'rgba(255,120,40,0)'); c.strokeStyle=g; c.lineWidth=1.5*u*W/ctx.stage.w; c.beginPath(); c.moveTo(q.x*W,q.y*H); c.lineTo((q.x-q.vx*.05)*W,(q.y-q.vy*.05)*H); c.stroke() } },
    destroy(){ removeEventListener('deviceorientation',tilt); off() }, back(){ return true } };
}
