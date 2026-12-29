// 주인공 바꾸기: 두 사람의 그림이 나란히 있고 누르면 바뀐다. 설정과 제목 화면에서 연다(nav.open('hero')).
import {h,tap,icon,btn} from './dom.js'; import {app,nav,ask,sfx} from './app.js'; import {popBox} from './pops.js'; import {KIT,HEROES,setHero} from '../data/kit.js'; import {P,save,onProfile,learnArt} from '../data/profile.js'; import {ARTS} from '../data/growth.js';
const url=p=>new URL(p,document.baseURI).href;
const T={muin:{n:'무\u200b인',s:'광복군 노병, 택견',t:'맨손과 발로 싸웁니다. 백호, 청룡, 주작, 현무가 곁에 섭니다.',c:'#9fd8ff'},mumyeong:{n:'무\u200b명',s:'1907년의 의병, 검',t:'녹슨 환도로 싸웁니다. 불과 얼음, 벼락과 바람을 붓으로 그립니다.',c:'#d8452f'}};
const old=()=>fetch(url('./assets/ui/bust.json')).then(r=>r.json()).then(o=>o.mumyeong?'data:image/webp;base64,'+o.mumyeong:null).catch(()=>null);
export const heroPop={mount(el){ const card=id=>{ const t=T[id], me=KIT.id===id, im=h('div.im'); if(id==='muin') im.style.backgroundImage=`url(${url('./assets/ui/muin/calm.webp')})`; else old().then(s=>s&&(im.style.backgroundImage=`url(${s})`));
      return tap(h('button.hpc.'+id+(me?'.on':''),{style:{'--c':t.c}},h('div.pb0',im),h('div.tx',h('b',t.n),h('small',t.s),h('p',t.t)),me?h('span.now','지금'):h('span.go','이 사람으로')),async()=>{ if(me) return nav.back(); if(!await ask({title:`${t.n.replace('\u200b','')}으로 바꿀까요?`,text:'지나온 장과 레벨, 장비는 그대로 이어집니다. 화면을 다시 엽니다.',yes:'바꾸기',no:'그만두기'})) return; sfx('ui_confirm'); save(); setHero(id) }) };
    popBox(el,'hp','주인공 바꾸기',h('div.hpr',card('muin'),card('mumyeong')),h('p.hpn','이야기와 무예의 이름, 그림이 함께 바뀝니다. 언제든 되돌릴 수 있습니다.')); return {} }};
/** 설정 창에 넣는 줄 */
export const heroRow=()=>tap(h('button.srow.hrow',icon('party',17),h('span.sn','주인공'),h('b',KIT.id==='muin'?'무\u200b인':'무\u200b명'),h('span.ch','바꾸기')),()=>nav.open('hero'));
app.screens.hero=heroPop;
/** 두 주인공은 무예를 배우는 차례가 다르다. 저장을 불러오거나 주인공을 바꿨을 때, 이미 지난 장에서 배웠을 무예를 채워 준다 */
export function syncArts(){ const c=P.prog?.cleared||{}; let n=0; for(const [id,a] of Object.entries(ARTS)) if((!a.at||c[a.at])&&learnArt(id)) n++; return n }
onProfile(w=>{ if(w==='load'||w==='reset') syncArts() }); syncArts();
