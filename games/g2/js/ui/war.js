// 전쟁 자료(shared/campaign.js)와 임무 목록(data/missions.js)을 한데 묶는다. 화면들은 ctx.war 만 본다.
import {setNations} from './photo.js';
export async function loadWar(){
  const C=await import('../../shared/campaign.js'); let N=null, M=null;
  try{ N=await import('../../shared/nations.js') }catch{} try{ M=await import('../data/missions.js') }catch{}
  const battles=C.BATTLES, byId=C.byId||(id=>battles.find(b=>b.id===id)); let list=(M?.MISSIONS||M?.missions||M?.default||null);
  if(!list) list=battles.filter(b=>!SKIP.has(b.id)).map((b,i)=>({id:'g2-'+String(i+1).padStart(2,'0'),battle:b.id,name:b.short,kind:'sniper',standin:true}));
  list=list.slice().sort((a,b)=>(byId(a.battle)?.order||0)-(byId(b.battle)?.order||0));
  setNations(c=>N?.NATIONS?.[c]||N?.byId?.(c)||null); return { PHASES:C.PHASES, TIMELINE:C.TIMELINE||[], VEHICLES:C.VEHICLES||{}, battles, byId, missions:list, mission:id=>list.find(m=>m.id===id), ofBattle:b=>list.filter(m=>m.battle===b), nations:N, nation:c=>N?.NATIONS?.[c]||N?.byCode?.(c)||N?.nationOf?.(c)||null };
}
const SKIP=new Set(['pohang','angang','hyeongsan','northward','munsan','bongdang','punchbowl','bulmo','yoke','geumseong']);
export const dt=b=>b.date?.label||'';
