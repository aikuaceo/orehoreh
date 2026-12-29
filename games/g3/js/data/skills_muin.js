// 무인의 기술표. skills.js 의 표를 제자리에서 덮어쓴다(번호·판정 hits·재사용·피해는 그대로, 이름·글·동작·신·빛깔만 바뀐다).
// 방위와 오행: 동 청룡(雷) · 서 백호(風) · 남 주작(火) · 북 현무(水). "바람은 범을 따르고 구름은 용을 따른다."
//  spirit 부르는 신('tiger'|'dragon'|'bird'|'turtle'|null) — 사방의 기운과 손발에 감기는 빛이 이것을 읽는다
export const SPIRITS={
  dragon:{id:'dragon',name:'청룡',dir:'동',side:'왼쪽',el:'thunder',color:'#3fd6b8',ramp:'dragon',call:'좌청룡'},
  tiger: {id:'tiger', name:'백호',dir:'서',side:'오른쪽',el:'wind',color:'#9fd8ff',ramp:'tiger',call:'우백호'},
  bird:  {id:'bird',  name:'주작',dir:'남',side:'앞',el:'fire',color:'#ff6a2a',ramp:'bird',call:'전주작'},
  turtle:{id:'turtle',name:'현무',dir:'북',side:'뒤',el:'ice',color:'#5c86e8',ramp:'turtle',call:'후현무'},
};
export const SPIRIT_OF_EL={thunder:'dragon',wind:'tiger',fire:'bird',ice:'turtle'};
export const SABANG=['dragon','tiger','bird','turtle'];        // 동 서 남 북
const T={
  choseung:{name:'백호 질주',book:'wind',element:'wind',spirit:'tiger',clip:'leap',lock:.5,move:3,desc:'등 뒤에서 백호가 뛰쳐나와 앞으로 내달립니다. 앞발에 치인 적은 높이 튕겨 오릅니다.'},
  taebaek:{name:'백호 포효',spirit:'tiger',clip:'roar',desc:'백호가 몸을 일으켜 포효합니다. 소리 물결에 앞줄이 통째로 날아갑니다. 벽에 부딪힌 적은 더 크게 다칩니다.'},
  hoeori:{name:'범바람',spirit:'tiger',clip:'combo4',desc:'백호가 둥글게 돌며 회오리를 일으켜 적을 빨아올립니다. 끝에 솟구쳐 한꺼번에 내려찍습니다.'},
  byeorak:{name:'청룡 벼락',spirit:'dragon',clip:'throw',desc:'앞지르는 발끝에서 청룡이 곧게 뻗어 한 줄을 꿰뚫고 지나갑니다. 지나간 자리에 벼락이 떨어집니다. 전차에 강합니다.'},
  cheondung:{name:'용틀임',spirit:'dragon',clip:'coil',desc:'청룡이 몸을 감아 오르며 세 번 벼락 고리를 넓힙니다. 끝에 하늘로 솟습니다.'},
  deulbul:{name:'불날개',spirit:'bird',clip:'wings',desc:'등에서 주작의 두 날개가 펴져 앞을 쓸어 냅니다. 부채꼴로 불길이 번집니다.'},
  bulti:{name:'불깃 고리',spirit:'bird',clip:'cast_ring',desc:'불타는 꽁지깃 여덟 장이 몸을 돌며 적을 쳐 내다가, 마지막에 적을 찾아 날아갑니다.'},
  bonghwa:{name:'주작 강림',spirit:'bird',clip:'cast_sky',desc:'하늘에서 주작이 날개를 접고 내리꽂힙니다. 불기둥이 솟고, 다시 날아오르며 불씨를 남깁니다.'},
  nunbora:{name:'뱀길',spirit:'turtle',clip:'glide',desc:'현무의 뱀이 땅을 스치듯 앞서고, 그 길로 미끄러져 나아갑니다. 지나간 자리의 적이 얼어붙습니다.'},
  sohan:{name:'거북 등',spirit:'turtle',clip:'stomp',desc:'육각 등딱지가 땅에서 줄지어 솟아올라, 꿰뚫지 않고 높이 쳐올립니다. 맞은 적은 잠시 얼어붙습니다.'},
  godeureum:{name:'북두 얼음비',spirit:'turtle',clip:'cast_sky',desc:'하늘에 북두칠성이 켜지고 일곱 별에서 얼음이 내리꽂힙니다. 넓은 자리의 적을 눌러 놓습니다.'},
  bonguk:{name:'여덟 발질',spirit:null,clip:'flurry',desc:'발길 여덟 번을 한 번에 몰아칩니다. 마지막에 크게 차 올립니다.'},
  bunsin:{name:'세 갈래 품밟기',spirit:null,clip:'ready',desc:'품(品)자 세 자리에서 먹 그림자 셋이 함께 차고 흩어집니다.'},
  gwonbeop:{name:'복장지르기',spirit:null,clip:'push',desc:'한 걸음 들어가 가슴을 밀어 찹니다. 포위를 풀 때 씁니다.'},
  ttangullim:{name:'땅울림',spirit:null,clip:'stomp',desc:'발을 크게 굴러 땅을 울립니다. 물결처럼 퍼지는 육각 금이 적을 띄웁니다.'},
  mumyeonggeom:{name:'사신강림',spirit:'all',clip:'four',lock:3.3,desc:'좌청룡 우백호 전주작 후현무. 네 신이 차례로 내려와 한 점으로 모입니다. 그리고 모두 먹으로 흩어집니다.'},
};
const EL={fire:{name:'주작',color:'#ff6a2a'},ice:{name:'현무',color:'#5c86e8'},thunder:{name:'청룡',color:'#3fd6b8'},wind:{name:'백호',color:'#9fd8ff'},ink:{name:'무인',color:'#e8e2d4'},earth:{name:'기본',color:'#e8c48a'}};
const B={
  sword:{name:'발질',skills:['bonguk','bunsin'],note:'품을 밟다가 터져 나오는 발. 택견의 몸이자 첫걸음입니다.'},
  fist:{name:'손질과 딴죽',skills:['gwonbeop','ttangullim'],note:'밀고 걸고 구르는 법. 서로 다치지 않으려고 만든 솜씨입니다.'},
  fire:{name:'주작(남·火)',note:'남쪽 벽의 붉은 새. 불길을 날개로 삼습니다.',skills:['deulbul','bulti','bonghwa']},
  ice:{name:'현무(북·水)',note:'북쪽 벽에서 거북과 뱀이 서로를 마주 봅니다. 언 강을 건너며 익혔습니다.',skills:['sohan','nunbora','godeureum']},
  thunder:{name:'청룡(동·雷)',note:'동쪽 벽의 푸른 용. 구름과 벼락을 몰고 옵니다.',skills:['cheondung','byeorak']},
  wind:{name:'백호(서·風)',note:'서쪽 벽의 흰 범. 바람은 범을 따른다고 했습니다.',skills:['choseung','taebaek','hoeori']},
  ultimate:{name:'사신강림(四神降臨)',note:'좌청룡 우백호 전주작 후현무. 사방이 한꺼번에 열립니다.',skills:['mumyeonggeom']},
};
/** skills.js 끝에서 한 번 부른다. 표들을 제자리에서 고친다 */
export function applyMuinSkills({SKILLS,ELEMENTS,BOOKS,COMBO,MOVES,DEFAULT_SKILLS}){
  for(const [id,o] of Object.entries(T)){ const s=SKILLS[id]; if(!s) continue; const el=o.element&&o.element!==s.element?o.element:null; Object.assign(s,o); if(el) for(const h of s.hits) h.element=el }
  for(const [k,o] of Object.entries(EL)) if(ELEMENTS[k]) Object.assign(ELEMENTS[k],o);
  for(const b of BOOKS) if(B[b.id]) Object.assign(b,B[b.id]);
  DEFAULT_SKILLS.splice(0,DEFAULT_SKILLS.length,'choseung','cheondung','bonghwa','sohan','taebaek');
  // 다섯 발질의 우리말 이름(화면 글씨·기록용). 맞는 때와 넓이는 그대로 둔다
  const N=['곁차기','발따귀','회목치기','날치기','솟구치기']; COMBO.forEach((c,i)=>{ c.name=N[i] }); if(MOVES.upper) MOVES.upper.name='올려차기'; if(MOVES.slam) MOVES.slam.name='내려찍기';
}
export default applyMuinSkills;
