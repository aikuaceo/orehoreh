// 이야기 그림(상반신)의 얼굴을 살린다: 가끔 눈을 깜박이고, 말하는 동안 입이 움직이고, 말을 시작할 때 고개를 조금 끄덕인다.
//   import {liveBust,bustTalk} from '../chars/actors_bust.js';
//   liveBust(el, a, src)    putBust 로 그림을 넣은 바로 그 요소 el(배경 그림은 아래 가운데, contain). a = index.json 의 그 사람 줄, src(주소) → 그림 주소. 살아 있는 조각이 없는 사람이면 걷어 낸다
//   bustTalk(el, ms)        ms = 글자가 찍히는 시간. 입은 그보다 조금 길게, 사람이 소리 내어 읽는 만큼 움직인다. 0 이면 입을 다문다
// 조각 그림은 한 장(ally/art/live.webp)에 모여 있다: 사람마다 감은 눈, 입 둘(만드는 법: tools/g3/chars_more/lips.py). a.live = {img, w, h, W, H, eye:[x,y,w,h,sx,sy], a:[…], b:[…]}, 자리는 원래 그림(W×H)의 점 단위
const LIFE=new Map(); let timer=0;
// 새 주인공 「무인」의 그림(ui/muin/calm.webp)은 index.json 밖에 있어 여기에 적는다. 만드는 법: tools/g3/chars_more/muin_lips.py
const OWN={"../../ui/muin/calm.webp":{"img":"../ally/art/live.webp","w":720,"h":1082,"W":862,"H":1075,"eye":[282,396,274,50,0,0],"a":[326,580,200,162,276,0],"b":[326,580,200,162,478,0]}};
const bit=(L,[x,y,w,h,sx,sy=0],src)=>{ const e=document.createElement('b'), s=e.style; s.cssText=`position:absolute;display:block;visibility:hidden;pointer-events:none;left:${x/L.W*100}%;top:${y/L.H*100}%;width:${w/L.W*100}%;height:${h/L.H*100}%;background:url("${src}") ${L.w>w?sx/(L.w-w)*100:0}% ${L.h>h?sy/(L.h-h)*100:0}%/${L.w/w*100}% ${L.h/h*100}% no-repeat`; return e };
const show=(e,on)=>{ const v=on?'visible':'hidden'; if(e.style.visibility!==v) e.style.visibility=v };
function tick(){ const t=performance.now(); for(const [el,o] of LIFE){ if(!el.isConnected){ if(t-o.born>4000) LIFE.delete(el); continue }
    if(t>o.blink){ show(o.eye,true); if(t>o.blink+130){ show(o.eye,false); o.blink=t+(Math.random()<.18?170:1700+Math.random()*3300) } }
    if(t<o.until){ if(t>o.lip){ const m=o.mouth?0:Math.random()<.66?1:2; o.mouth=m; show(o.a,m===1); show(o.b,m===2); o.lip=t+(m?80+Math.random()*80:Math.random()<.20?190+Math.random()*170:55+Math.random()*70) } } else if(o.mouth){ o.mouth=0; show(o.a,false); show(o.b,false) } }
  timer=LIFE.size?setTimeout(tick,34):0 }
/** 그림 위에 살아 있는 얼굴 조각을 얹는다. 같은 그림이면 그대로 두고, 다른 사람이면 갈아 끼운다 */
export function liveBust(el,a,src=u=>u){ const L=a?.live||OWN[a?.bust], old=LIFE.get(el); if(old&&old.L===L) return; el.querySelector(':scope>span.lvface')?.remove(); LIFE.delete(el); if(!L?.eye) return; const u=src(L.img), w=document.createElement('span'); w.className='lvface'; w.style.cssText=`position:absolute;bottom:0;left:50%;height:100%;aspect-ratio:${L.W}/${L.H};transform:translateX(-50%);pointer-events:none`;
  const o={L,eye:bit(L,L.eye,u),a:bit(L,L.a,u),b:bit(L,L.b,u),blink:performance.now()+900+Math.random()*2400,until:0,lip:0,mouth:0,born:performance.now()}; w.append(o.eye,o.a,o.b); el.append(w); LIFE.set(el,o); if(!timer) timer=setTimeout(tick,34) }
/** 말한다(입과 고개). 살아 있는 조각이 없는 그림도 고개는 끄덕인다. 0 이면 입을 다문다 */
const NOD=new WeakMap(), CALM=globalThis.matchMedia?.('(prefers-reduced-motion: reduce)');
export function bustTalk(el,ms=1600){ if(!el) return; const t=performance.now(), o=LIFE.get(el); if(o){ o.until=ms>0?t+ms*2.3:0; if(ms>0) o.lip=Math.min(o.lip,t) } if(ms>500&&!CALM?.matches&&!(t<NOD.get(el))){ NOD.set(el,t+900); try{ el.animate({translate:['0 0','0 1.3%','0 0']},{duration:430,easing:'cubic-bezier(.35,0,.3,1)'}) }catch{} } }
