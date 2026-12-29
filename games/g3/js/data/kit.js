// 주인공 고르기. 이 파일 하나가 정한다. import 가 없는 순수한 파일이라 노드에서도 열린다.
//   고르는 순서: 주소의 ?hero=muin|mumyeong → localStorage['oreh.g3.hero'] → 기본 muin
//   다른 파일은 KIT 만 읽는다. 옛 검객(mumyeong)으로 열면 /* kit */ 줄은 모두 아무 일도 하지 않는다.
export const HEROES={
  muin:{id:'muin',name:'무인',actor:'muin',clips:'muin',fx:'muin',weapon:false,gat:false,face:'muin',title:'광복군 택견 고수',
    stand:'mumyeong',                                   // 몸(chars/actors_muin.js)이 아직 없으면 이 배우가 대신 선다(칼은 감춘다)
    // 새 동작이 아직 없는 몸에서 대신 쓰는 동작
    alias:{flurry:'combo4',leap:'combo5',stomp:'slam',roar:'cast_push',wings:'cast_push',coil:'cast_ring',glide:'dash',four:'ready',salute:'bow'},
    foot:{r:.075,front:.17},                            // 발 궤적: 굵기(m), 발목에서 발끝까지(m)
    ghost:'#8fd2ff'},                                   // 잔상 빛깔
  mumyeong:{id:'mumyeong',name:'무명',actor:'mumyeong',clips:'hero',fx:'base',weapon:true,gat:true,face:'mumyeong',title:'의병',stand:'mumyeong',alias:{}},
};
export const HERO_KEY='oreh.g3.hero', HERO_DEFAULT='muin';
const pick=()=>{ let q=null, s=null; try{ q=new URLSearchParams(globalThis.location?.search||'').get('hero') }catch{} if(HEROES[q]) return q; try{ s=globalThis.localStorage?.getItem(HERO_KEY) }catch{} if(HEROES[s]) return s; const g=globalThis.__hero; return HEROES[g]?g:HERO_DEFAULT };
/** 지금 주인공. 페이지가 열려 있는 동안 바뀌지 않는다 */
export const KIT=HEROES[pick()];
export const isMuin=KIT.id==='muin';
/** 주인공을 바꾸고 다시 연다. 저장 자료의 모양은 두 사람이 같으므로 그대로 이어진다 */
export function setHero(id,{reload=true}={}){ if(!HEROES[id]) return false; try{ globalThis.localStorage?.setItem(HERO_KEY,id) }catch{} if(!reload||!globalThis.location) return true;
  try{ const u=new URL(location.href); if(u.searchParams.has('hero')){ u.searchParams.set('hero',id); location.replace(u.href) } else location.reload() }catch{ location.reload?.() } return true }
