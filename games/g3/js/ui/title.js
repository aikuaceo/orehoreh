// 제목: 먼 산을 보고 선 무명, 붓으로 써 내려가는 두 글자. 색은 허리의 붉은 띠 하나뿐이다.
import {h,tap,icon,btn} from './dom.js'; import {ask,nav,sfx} from './app.js'; import {loadInk,Reveal} from './ink.js'; import {heroFigure} from './figure.js'; import {Weather} from './weather.js'; import {P,hasSave,resetProfile} from '../data/profile.js'; import {app} from './app.js';
const wait=ms=>new Promise(r=>setTimeout(r,ms));
export function title(root,{onNew,onContinue}){
  const has=hasSave()&&!!P.prog.seen.prologue, cv=h('canvas.tl-ink'), wc=h('canvas.tl-w'), fig=heroFigure({cls:'tl-fig'}); let alive=true, last=performance.now(), done=false;
  const start=async()=>{ if(has){ if(!await ask({title:'처음부터 다시 시작할까요?',text:'지금까지 지나온 길이 지워집니다.',yes:'처음부터',no:'그만두기',red:true})) return; resetProfile() } onNew() };
  const el=h('div.tl',h('div.tl-bg',h('div.pic'),h('div.fg.f1'),fig.el,h('div.fg.f2')),wc,h('div.tl-r',cv,h('div.tl-sub',...[...'의병인데 1950년에 깨어났습니다'].map((c,i)=>h('i',{style:{animationDelay:i*.045+'s'}},c===' '?'\u00a0':c))),
    h('div.tl-b',has?btn('이어하기',onContinue,{cls:'big'}):null,btn('시작',start,{cls:has?'big p':'big'})),h('div.tl-s',tap(h('button',icon('scroll',17),'기록관'),()=>nav.open('archive')),tap(h('button',icon('settings',17),'설정'),()=>nav.open('settings')),tap(h('button',icon('party',17),'주인공'),()=>nav.open('hero')) /* kit */)),
    h('p.tl-n','이 게임의 부대와 등장인물은 지어낸 것입니다. 전투의 날짜와 곳, 결과는 기록을 따랐습니다.'));
  root.append(el); let W=null; try{ W=new Weather(wc,app.stage); W.set('leaves') }catch(e){ console.warn(e) }
  const show=()=>{ done=true; el.classList.add('on') }; el.addEventListener('pointerdown',()=>{ if(!done) show() });   // 글씨가 다 그려지기를 기다리지 않아도 된다: 화면 아무 데나 누르면 단추가 바로 나온다
  (async()=>{ const ink=await loadInk('./assets/ui/title_ink.webp'); if(!ink||!alive) return show(); const r=new Reveal(cv,ink,{color:[20,16,13]}); r.clear(); if(window.__fast||document.hidden){ r.draw(1); return show() } await wait(450); if(!alive) return; sfx('sword_slash',{vol:.18,rate:.6}); await r.play(2500,{ease:t=>t<.5?t*.96:t*1.04-.04}); if(!alive) return; if(!nav.top) sfx('drum_hit',{vol:.5}); /* 일찍 눌러 단추를 꺼내 설정이나 기록관을 열었으면, 그 위에서 북이 울리지 않게 */ show() })();
  const loop=n=>{ if(!alive) return; const dt=Math.min(.05,(n-last)/1000); last=n; if(!document.hidden){ fig.tick(dt); W?.tick(dt) } requestAnimationFrame(loop) }; requestAnimationFrame(loop);
  return {el,get done(){ return done },remove(){ alive=false; W?.destroy?.(); el.remove() }} }
