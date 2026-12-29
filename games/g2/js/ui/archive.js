// 기록관: 함께 쓰는 기록 모듈(shared/record.js)을 연다. 아직 이기지 않은 전투도 읽을 수 있다.
import {h, button} from './dom.js';
import {head} from './head.js';
export default async function archive(ctx,{id}={}){
  const el=h('div.screen.canvasbg.archive',head(ctx,'기록관',{purse:false}),h('div.awrap')); let closed=false;
  return { el, async enter(){ try{ const R=await import('../../shared/record.js'); Promise.resolve(R.openArchive({theme:'dark',stage:ctx.stage,root:ctx.over,game:'g2',battle:id,door:true})).then(()=>{ if(!closed) ctx.back() }) }catch(e){ console.warn('기록관',e); el.querySelector('.awrap').append(h('p.amiss','기록을 불러오지 못했습니다. 잠시 뒤 다시 열어 주세요.'),button('.btn',{},()=>ctx.back(),{sfx:null},'돌아가기')) } }, leave(){ closed=true } };
}
