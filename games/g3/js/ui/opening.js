// 여는 장면: '시작'을 누른 뒤 첫 싸움까지. 그림 다섯 장이 스스로 넘어가고, 그동안 뒤에서 첫 전장을 차린다(main.js 의 prepare).
// 누르면 다음 장면으로, '건너뛰기'는 곧바로 싸움으로. 글과 머무는 시간은 data/opening.js.
import {h,tap,icon} from './dom.js'; import {app,sfx} from './app.js'; import {putScene,putBust,warmScene,warmBusts,looks} from './art.js'; import {Weather} from './weather.js'; import {storyHold} from './story.js';
import {setSeason} from '../chars/season.js'; import {chapterOf} from '../data/chapters.js'; import {audio} from '../../shared/audio.js'; import {KIT} from '../data/kit.js'; import {P} from '../data/profile.js'; import {OPENING,stayOf} from '../data/opening.js';
const NS='http://www.w3.org/2000/svg', RATIO=1480/700;   // 배경 그림의 가로세로
/** 총을 비껴 든 사람의 먹 그림자 하나(앞모습). 글꼴도 그림 파일도 쓰지 않는다 */
const MAN=['M20 10Q30 -2 40 10L42 13L18 13Z','M23 12H37V17Q36 24 30 24Q24 24 23 17Z','M14 30Q22 24 30 24Q38 24 46 30L44 60H16Z','M14 30L7 48L19 57L23 50L16 46L21 34Z','M46 30L54 45L42 54L38 47L46 43L40 33Z','M4 60L9 65L56 28L53 23Z','M17 58L12 99H23L30 68L36 99H47L43 58Z'];
function shade(x,s,d,flip){ const g=document.createElementNS(NS,'svg'); g.setAttribute('viewBox','0 0 60 100'); g.setAttribute('class','op-m'); for(const q of MAN){ const p=document.createElementNS(NS,'path'); p.setAttribute('d',q); g.append(p) } Object.assign(g.style,{left:x+'%',animationDelay:d+'s'}); g.style.setProperty('--s',s); g.style.setProperty('--f',flip?-1:1); return g }
export function playOpening({root=document.getElementById('scene')}={}){ const L=OPENING[KIT.id]||OPENING.mumyeong, stage=app.stage; storyHold(1); setSeason(chapterOf('strait')?.env?.variant?.season);
  return new Promise(done=>{ let i=-1, timer=0, ended=false, last=performance.now(); const el=h('div.opn'), pics=h('div.op-ps'), cv=h('canvas.swx'), txt=h('div.op-t'), marks=h('div.op-n',L.map(()=>h('i',h('u'))));
    el.classList.toggle('nf',P.set.flash===false); el.append(pics,cv,h('div.op-v'),txt,marks,h('div.stop',h('div.sp'),tap(h('button.stb.sk',h('span','건너뛰기'),icon('skip')),()=>end('skip')))); root.append(el); tap(el,()=>next(),{sound:'none'});
    const wx=new Weather(cv,stage), loop=n=>{ if(ended) return; wx.tick(Math.min(.05,(n-last)/1000)); last=n; requestAnimationFrame(loop) }; requestAnimationFrame(loop);
    [...new Set(L.map(b=>b.bg))].forEach(warmScene); warmBusts([...new Set(L.map(b=>b.who).filter(Boolean))]); audio.music('story_sad',{fade:1.2});
    /** 그림 위의 한 자리(가로 0..1)를 화면의 % 로. 화면이 그림보다 네모지면 양옆이 잘린다 */
    const px=x=>(.5+(x-.5)*Math.max(1,RATIO/(stage.w/stage.h)))*100;
    function picture(b,T){ const same=L[i-1]?.bg===b.bg, p=h('div.op-p'+(same?'.same':''),putScene(h('div.op-b'),b.bg)); const s=p.style; s.setProperty('--ox',b.at[0]+'%'); s.setProperty('--oy',b.at[1]+'%'); s.setProperty('--z0',b.z[0]); s.setProperty('--z1',b.z[1]); s.setProperty('--T',(T+1.2).toFixed(2)+'s');
      if(b.fx==='night') p.firstChild.append(h('i.op-f',{style:{left:px(.41)+'%'}}),h('i.op-f.b',{style:{left:px(.64)+'%'}})); if(b.dim) p.append(h('div.op-d'));
      if(b.fx==='night'){ const m=h('div.op-ms'); [[8,.72,1.9,0],[19,.9,1.6,1],[31,.78,2.1,0],[43,1,1.5,0],[56,.82,1.9,1],[68,.96,1.7,0],[80,.74,2.2,1],[91,.86,2,0]].forEach(q=>m.append(shade(...q))); p.append(m) }
      const old=[...pics.children]; pics.append(p); setTimeout(()=>old.forEach(o=>o.remove()),same?160:520) }
    function words(b){ const k=[], sd=b.who==='mumyeong'?'l':'r'; if(b.cap) k.push(h('div.op-c',h('span',b.cap),h('i')));
      if(b.who){ const im=h('i'); putBust(im,b.who,b.mood); k.push(h('div.op-w.'+sd+((looks(b.who)==='R')!==(sd==='l')?'.flip':'')+(b.mood?'.'+b.mood:''),im)) }
      if(b.big) k.push(h('div.op-big',b.big.map((t,j)=>h('b',{style:{animationDelay:.12+j*.62+'s'}},t)))); else { let j=0; k.push(h('div.op-x'+(b.who?'.vo.'+sd:''),b.name?h('div.nm',h('span',b.name)):null,h('p',b.t.split(' ').flatMap(w=>[h('span',{style:{animationDelay:(.12+.045*j++).toFixed(2)+'s'}},w),' '])))) } txt.replaceChildren(...k) }
    function sound(b){ if(b.amb) audio.ambient(b.amb,{vol:.42,fade:.8}); if(b.fx==='night'){ audio.music('battle_tension',{fade:1.4}); for(const [d,v] of [[.35,.75],[1.15,.55],[2.3,.7]]) sfx('explosion_far',{vol:v,delay:d}); sfx('steps_dirt',{vol:.4,delay:1.9}) } else if(b.fx==='last'){ sfx('drum_hit',{vol:.8}); sfx('wind_burst',{vol:.35,delay:.1}); sfx('drum_hit',{vol:.7,delay:.62}) } else if(i>0&&!b.dim) sfx('drum_hit',{vol:.32}) }
    function next(){ if(ended) return; clearTimeout(timer); i++; const b=L[i]; if(!b) return end('read'); const T=window.__fast?.03:stayOf(b); [...marks.children].forEach((m,j)=>{ m.className=j<i?'d':j===i?'on':''; m.firstChild.style.animationDuration=T+'s' }); wx.set(b.wx||''); picture(b,T); words(b); sound(b); el.classList.toggle('shk',b.fx==='last'); timer=setTimeout(next,T*1000) }
    const key=e=>{ if(ended||!el.isConnected) return; if(e.key==='Enter'||e.key===' '){ e.preventDefault(); next() } else if(e.key==='Escape'){ e.stopImmediatePropagation(); end('skip') } }; addEventListener('keydown',key,true);
    function end(how){ if(ended) return; ended=true; clearTimeout(timer); storyHold(-1); removeEventListener('keydown',key,true); wx.destroy(); audio.ambient(null,{fade:.8}); app.storyEl=el; done(how); setTimeout(()=>el.remove(),30000) }
    window.__story={next,end:()=>end('read'),key:'opening',get i(){ return i },skipTo(n){ while(i<n&&!ended) next() }}; next() }) }
