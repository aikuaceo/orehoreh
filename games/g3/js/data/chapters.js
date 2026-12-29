// 장(章) 표를 모으는 곳. 전쟁의 시간 순서 그대로 45개(shared/campaign.js). 쓰는 법은 spec/g3_chapter_guide.md.
// 묶음은 뒤의 것이 이긴다(같은 battle 이 있으면 뒤 파일의 장을 쓴다). id·act·no·level 은 battle 에서 저절로 채워진다.
import * as REF from './chapters_ref.js'; import * as A from './chapters_a.js'; import * as B from './chapters_b.js'; import * as C from './chapters_c.js'; import * as D from './chapters_d.js';
/** 전투 차례 1~45. 막은 1~11 / 12~16 / 17~28 / 29~45 */
export const ORDER=['strait','chuncheon','hangang','jukmiryeong','daejeon','haman','dabudong','pohang','angang','nakdong','jangsa','incheon','hyeongsan','seoul','northward','chosan','kunuri','jangjin','hungnam','retreat14','gimnyangjang','hoengseong','jipyeongri','munsan','seolmari','gapyeong','yongmunsan','dosolsan','bongdang','bloodyridge','punchbowl','heartbreak','christmas','bulmo','sudo','baekma','jeogyeok','porkchop','yoke','nevada','harry','hill351','geumseong','betty','armistice'];
const ACTS=[11,16,28,45]; export const orderOf=b=>ORDER.indexOf(b)+1;
/** 권하는 레벨(g3ui 의 recLv 와 같은 셈) */
export const levelOf=n=>Math.max(1,Math.round(1+(n-1)*1.6));
const all=new Map(), packs=[REF,A,B,C,D].map(m=>Object.values(m).filter(Array.isArray).flat().filter(c=>c&&c.battle));
/** 첫 막은 손이 서툰 사람도 갈 수 있게 조금 덜 아프다(장마다 곱하는 몫) */
const SOFT=[.9,.8,.84,.75,.84,.84,.73,.88,.9,.93,.96];
for(const pack of packs) for(const c of pack){ const n=orderOf(c.battle)||99, act=1+ACTS.findIndex(k=>n<=k)||4, no=n-(act>1?ACTS[act-2]:0); all.set(c.battle,{length:'normal',waves:[],hpK:n<6?.76+n*.04:1,dmgK:n<8?.5+n*.07:1,tokens:Math.min(10,5+Math.floor(n/5)),level:levelOf(n),...c,id:'g3-'+String(n).padStart(2,'0'),order:n,act,no}); if(SOFT[n-1]) all.get(c.battle).dmgK*=SOFT[n-1] }
export const CHAPTERS=[...all.values()].sort((a,b)=>a.order-b.order);
/** 전투 id, 장 id('g3-07'), 차례 숫자(1~45) 가운데 아무것으로나 찾는다. 없으면 undefined */
export const chapterOf=k=>CHAPTERS.find(c=>c.battle===k||c.id===k||String(c.order)===String(k));
export default CHAPTERS;
