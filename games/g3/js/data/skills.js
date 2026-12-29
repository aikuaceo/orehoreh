// 무예 표. 이름은 『무예도보통지』와 불·얼음·번개·바람의 먹 전설에서 왔다. 여기 숫자는 싸움 규칙이고, 그림은 js/fx 가 그린다.
//  cd 재사용(초) · dmg 공격력에 곱하는 전체 피해 배수(hits 의 power 로 나눠 준다) · range 자동 전투가 쓰는 거리(m) · clip 주인공 동작 · lock 몸이 묶이는 시간(초) · wind 첫 타까지(초)
//  move 쓰는 동안 앞으로 나아가는 거리(m) · follow 주인공을 따라다님 · aim 'front' 앞 | 'crowd' 가장 몰린 곳 | 'self' 제자리 · need 자동 전투가 쓰기 전에 바라는 적의 수
//  hits: 효과 쪽이 hits 를 주지 않을 때 쓰는 기본 판정. x,z 는 시전 방향 기준(앞 +z). t(초) shape r r0 arc len w power launch push pull element stop(ms) shake(0~1)
const ring=(n,f)=>Array.from({length:n},(_,i)=>f(i,n));
export const ELEMENTS={fire:{name:'화',color:'#ff7a2a'},ice:{name:'빙',color:'#6fd0ff'},thunder:{name:'뢰',color:'#ffe066'},wind:{name:'풍',color:'#9fe8c8'},ink:{name:'무명',color:'#e4483a'},earth:{name:'기본',color:'#e8c48a'}};
export const SKILLS={
  bonghwa:{id:'bonghwa',name:'봉화검',book:'fire',element:'fire',cd:14,dmg:9.5,range:9,aim:'crowd',need:5,clip:'cast_sky',lock:.75,wind:.62,r:6.2,big:true,
    desc:'하늘에서 거대한 불의 검이 떨어져 땅을 가릅니다. 둘레의 적을 높이 띄우고 불길을 남깁니다.',
    hits:[{t:.62,shape:'circle',x:0,z:5,r:6.2,power:.55,launch:10.5,push:6,element:'fire',stop:110,shake:1},...ring(5,i=>({t:1+i*.35,shape:'circle',x:0,z:5,r:5.4,power:.09,launch:2.6,push:1,element:'fire',stop:0,shake:.12}))]},
  bulti:{id:'bulti',name:'불티 고리',book:'fire',element:'fire',cd:12,dmg:7.2,range:7,aim:'self',need:3,clip:'cast_ring',lock:.42,wind:.3,r:3.6,follow:true,
    desc:'떠도는 불검 여덟 자루가 몸을 돌며 베다가, 마지막에 적을 찾아 날아갑니다.',
    hits:[...ring(9,i=>({t:.35+i*.36,shape:'ring',x:0,z:0,r0:1.2,r:3.7,power:.06,launch:3.2,push:3.5,element:'fire',stop:0,shake:.08})),{t:3.75,shape:'circle',x:0,z:3,r:7.5,power:.46,launch:7.5,push:7,element:'fire',stop:60,shake:.5}]},
  deulbul:{id:'deulbul',name:'들불',book:'fire',element:'fire',cd:9,dmg:6.4,range:7.5,aim:'front',need:3,clip:'cast_push',lock:.55,wind:.28,r:8,
    desc:'부채꼴로 불길을 밀어냅니다. 앞줄이 통째로 밀려납니다.',
    hits:ring(4,i=>({t:.28+i*.13,shape:'arc',x:0,z:0,r:3.4+i*1.9,arc:1.75,power:.25,launch:4.5+i*.8,push:8,element:'fire',stop:i?20:50,shake:.3}))},
  sohan:{id:'sohan',name:'소한',book:'ice',element:'ice',cd:11,dmg:7.4,range:9.5,aim:'front',need:3,clip:'slam',lock:.6,wind:.34,r:11,
    desc:'땅에서 얼음 창이 줄지어 솟아 적을 꿰뚫지 않고 높이 쳐올립니다. 맞은 적은 잠시 얼어붙습니다.',
    hits:ring(6,i=>({t:.34+i*.085,shape:'circle',x:0,z:2+i*1.9,r:1.9,power:.17,launch:9.2,push:1.5,element:'ice',stop:i?14:60,shake:.35,freeze:1.2}))},
  nunbora:{id:'nunbora',name:'눈보라 걸음',book:'ice',element:'ice',cd:8,dmg:5.2,range:10,aim:'crowd',need:2,clip:'dash',lock:.42,wind:.08,move:9,r:2,
    desc:'눈보라가 되어 적 사이를 가로지릅니다. 지나간 자리의 적이 얼어붙습니다.',
    hits:[{t:.2,shape:'line',x:0,z:0,len:9.5,w:3.4,power:.6,launch:3.4,push:3,element:'ice',stop:50,shake:.35,freeze:1.6},{t:.62,shape:'line',x:0,z:0,len:9.5,w:3.8,power:.4,launch:7.4,push:2,element:'ice',stop:40,shake:.4}]},
  godeureum:{id:'godeureum',name:'고드름 비',book:'ice',element:'ice',cd:13,dmg:8,range:9,aim:'crowd',need:5,clip:'cast_sky',lock:.6,wind:.5,r:6.5,
    desc:'하늘에서 고드름이 쏟아집니다. 넓은 자리의 적을 눌러 놓습니다.',
    hits:[...ring(9,i=>{ const a=i*2.4,q=1+i*.52; return {t:.5+i*.12,shape:'circle',x:Math.sin(a)*q,z:5+Math.cos(a)*q,r:2.5,power:.075,launch:4.5,push:2,element:'ice',stop:0,shake:.14,freeze:.8} }),{t:1.75,shape:'circle',x:0,z:5,r:6.6,power:.33,launch:8,push:5,element:'ice',stop:70,shake:.7,freeze:1}]},
  cheondung:{id:'cheondung',name:'천둥 북',book:'thunder',element:'thunder',cd:12,dmg:8.4,range:5.5,aim:'self',need:4,clip:'cast_ring',lock:.8,wind:.36,r:7.5,
    desc:'북소리처럼 세 번, 둘레에 벼락이 내립니다. 울릴 때마다 원이 넓어집니다.',
    hits:ring(3,i=>({t:.36+i*.3,shape:'ring',x:0,z:0,r0:i?1.5+i*1.4:0,r:3.4+i*2.1,power:[.28,.3,.42][i],launch:6+i*1.8,push:5+i*2,element:'thunder',stop:[40,50,90][i],shake:.4+i*.25}))},
  byeorak:{id:'byeorak',name:'벼락 창',book:'thunder',element:'thunder',cd:9,dmg:7,range:13,aim:'front',need:2,clip:'throw',lock:.45,wind:.26,r:15,
    desc:'번개를 창처럼 던져 한 줄을 꿰뚫습니다. 갑주와 전차에 강합니다.',boss:1.6,
    hits:[{t:.26,shape:'line',x:0,z:0,len:16,w:2.2,power:.7,launch:6.4,push:11,element:'thunder',stop:80,shake:.7},{t:.5,shape:'line',x:0,z:0,len:16,w:3.4,power:.3,launch:4,push:3,element:'thunder',stop:20,shake:.25}]},
  hoeori:{id:'hoeori',name:'회오리 도포',book:'wind',element:'wind',cd:12,dmg:7,range:6.5,aim:'crowd',need:4,clip:'spin',lock:.7,wind:.2,r:6.5,fxScale:.8,vortex:{t0:.2,t1:2,r:8,pull:15,up:7.5},
    desc:'도포 자락이 회오리가 되어 적을 빨아올립니다. 끝에 한꺼번에 내동댕이칩니다.',
    hits:[...ring(6,i=>({t:.3+i*.27,shape:'circle',x:0,z:3.5,r:5.5,power:.08,launch:4.2,pull:9,element:'wind',stop:0,shake:.12})),{t:2.05,shape:'circle',x:0,z:3.5,r:6.5,power:.52,launch:11.5,push:9,element:'wind',stop:80,shake:.8}]},
  taebaek:{id:'taebaek',name:'태백 바람',book:'wind',element:'wind',cd:8,dmg:4.6,range:6,aim:'front',need:4,clip:'cast_push',lock:.45,wind:.22,r:8.5,
    desc:'산바람을 일으켜 앞의 적을 크게 밀쳐 냅니다. 벽에 부딪힌 적은 더 크게 다칩니다.',
    hits:[{t:.22,shape:'arc',x:0,z:-.5,r:8.8,arc:2.5,power:1,launch:5.6,push:17,element:'wind',stop:60,shake:.6}]},
  choseung:{id:'choseung',name:'초승 베기',book:'sword',element:'ink',cd:7,dmg:6.2,range:9,aim:'front',need:2,clip:'combo5',lock:.42,wind:.2,r:12,
    desc:'초승달 모양의 거대한 검기가 앞으로 나아가며 벱니다.',
    hits:ring(4,i=>({t:.2+i*.1,shape:'arc',x:0,z:i*2.8,r:4,arc:2.7,r0:0,power:.25,launch:5.4,push:9,element:'ink',stop:i?18:60,shake:.35}))},
  ttangullim:{id:'ttangullim',name:'땅울림',book:'fist',element:'earth',cd:10,dmg:7,range:4.5,aim:'self',need:4,clip:'slam',lock:.6,wind:.36,r:7,
    desc:'높이 뛰어 땅을 내려칩니다. 물결처럼 퍼지는 충격이 적을 띄웁니다.',
    hits:ring(3,i=>({t:.36+i*.12,shape:'ring',x:0,z:.8,r0:i*2.2,r:2.9+i*2.3,power:[.5,.3,.2][i],launch:9-i*1.2,push:4+i,element:'earth',stop:i?0:100,shake:i?.3:1}))},
  bunsin:{id:'bunsin',name:'분신',book:'sword',element:'ink',cd:16,dmg:8.5,range:7,aim:'crowd',need:3,clip:'ready',lock:.35,wind:.3,r:6,
    desc:'먹 그림자 셋이 나타나 함께 베고 흩어집니다.',
    hits:ring(9,i=>{ const a=(i%3)*2.094+.5; return {t:.42+i*.17,shape:'circle',x:Math.sin(a)*3.4,z:3.5+Math.cos(a)*3.4,r:2.9,power:.111,launch:i>5?8:3.4,push:4,element:'ink',stop:i>5?30:0,shake:.2} })},
  bonguk:{id:'bonguk',name:'본국검 연격',book:'sword',element:'ink',cd:6,dmg:5.4,range:4,aim:'front',need:1,clip:'combo4',lock:.75,wind:.12,move:3.5,r:4,
    desc:'본국검 여덟 갈래를 한 번에 몰아칩니다.',
    hits:ring(6,i=>({t:.12+i*.11,shape:'arc',x:0,z:.3,r:4.1,arc:2.6,power:i===5?.35:.13,launch:i===5?8.2:2.6,push:i===5?8:1.2,element:'ink',stop:i===5?80:16,shake:i===5?.6:.12}))},
  gwonbeop:{id:'gwonbeop',name:'권법 밀쳐내기',book:'fist',element:'earth',cd:5,dmg:3.6,range:3.4,aim:'front',need:1,clip:'upper',lock:.4,wind:.14,r:3.4,
    desc:'한 걸음 들어가 어깨로 밀쳐 냅니다. 포위를 풀 때 씁니다.',
    hits:[{t:.14,shape:'arc',x:0,z:-.2,r:3.6,arc:2.8,power:1,launch:7,push:13,element:'earth',stop:80,shake:.6}]},
  mumyeonggeom:{id:'mumyeonggeom',name:'무명검',book:'ultimate',element:'ink',cd:0,cost:100,dmg:42,range:16,aim:'self',need:6,clip:'ready',lock:2.9,wind:.9,r:30,ult:true,big:true,
    desc:'세상이 먹 그림으로 멈춥니다. 붓질 세 번. 그리고 모두 흩어집니다.',
    hits:[{t:.95,shape:'line',x:-14,z:3,dir:Math.PI/2,len:28,w:9,power:.2,launch:0,push:0,element:'ink',stop:0,shake:.5},{t:1.35,shape:'line',x:-14,z:9,dir:Math.PI/2,len:28,w:11,power:.2,launch:0,push:0,element:'ink',stop:0,shake:.6},{t:1.8,shape:'line',x:0,z:-8,dir:0,len:26,w:14,power:.2,launch:0,push:0,element:'ink',stop:0,shake:.8},{t:2.6,shape:'circle',x:0,z:3,r:30,power:.4,launch:9,push:9,element:'ink',stop:120,shake:1}]},
};
export const ULT='mumyeonggeom';
export const SKILL_IDS=Object.keys(SKILLS).filter(k=>k!==ULT);
export const DEFAULT_SKILLS=['choseung','bonghwa','bulti','cheondung','hoeori'];
// 무예서. 기본 둘, 상승 넷, 최상 하나
export const BOOKS=[
  {id:'sword',name:'본국검',tier:'기본',element:'ink',skills:['bonguk','choseung','bunsin'],note:'신라에서 전해 온 우리 검법으로 『무예도보통지』에 실려 있습니다.'},
  {id:'fist',name:'권법',tier:'기본',element:'earth',skills:['gwonbeop','ttangullim'],note:'맨손으로 몸을 지키는 법. 모든 무예의 바탕입니다.'},
  {id:'fire',name:'화(火)',tier:'상승',element:'fire',skills:['deulbul','bulti','bonghwa'],note:'봉수대의 불을 검에 옮긴 무예.'},
  {id:'ice',name:'빙(氷)',tier:'상승',element:'ice',skills:['nunbora','sohan','godeureum'],note:'한겨울 강을 건너며 익힌 무예.'},
  {id:'thunder',name:'뢰(雷)',tier:'상승',element:'thunder',skills:['byeorak','cheondung'],note:'북소리와 벼락을 닮은 무예.'},
  {id:'wind',name:'풍(風)',tier:'상승',element:'wind',skills:['taebaek','hoeori'],note:'산마루에서 도포 자락으로 익힌 무예.'},
  {id:'ultimate',name:'무명검(無名劍)',tier:'최상',element:'ink',skills:['mumyeonggeom'],note:'이름 없이 쓰러진 이들의 검.'},
];
// 기본 공격 5연속. t 는 때리는 시각, end 는 다음 입력을 받는 시각, dur 는 끝(초). lunge 앞으로 나아가는 거리
export const COMBO=[
  {clip:'combo1',dur:.44,t:.105,end:.24,lunge:1.15,r:2.9,arc:2.5,dmg:1,  launch:1.6,push:4.2,stop:42,tilt:.25,side:1},
  {clip:'combo2',dur:.42,t:.10, end:.23,lunge:1.05,r:2.9,arc:2.6,dmg:1.05,launch:1.8,push:4.4,stop:42,tilt:-.3,side:-1},
  {clip:'combo3',dur:.46,t:.12, end:.27,lunge:1.35,r:3.2,arc:3.2,dmg:1.2, launch:2.6,push:5.2,stop:50,tilt:.05,side:1},
  {clip:'combo4',dur:.52,t:.13, end:.31,lunge:.9, r:3.3,arc:6.28,dmg:1.35,launch:3.4,push:6.2,stop:56,tilt:0,side:-1,spin:true},
  {clip:'combo5',dur:.72,t:.20, end:.5, lunge:1.9,r:4.3,arc:2.9,dmg:2.4, launch:7.8,push:9.5,stop:88,tilt:1.15,side:1,finisher:true},
];
export const MOVES={
  dash:{clip:'dash',dur:.34,dist:5.2,iframes:.26,cd:.55,cancel:.2},
  upper:{clip:'upper',dur:.5,t:.12,r:3,arc:2.2,dmg:1.5,launch:9.6,push:1.4,stop:70},            // 앞으로 밀며 공격(또는 길게 누름): 띄우기
  air:{clip:'spin',dur:.36,t:.1,r:3,arc:6.28,dmg:.9,launch:4.6,push:1.2,stop:30,hits:3},          // 띄운 뒤 이어 치기
  slam:{clip:'slam',dur:.62,t:.26,r:4.6,arc:6.28,dmg:2.2,launch:7,push:7,stop:95},
  dashAttack:{clip:'combo3',dur:.42,t:.09,r:3.4,arc:3,dmg:1.4,launch:3.6,push:8,stop:56,lunge:2.6},
  /* 몰아치기: 싸움을 여는 첫 발, 그리고 손으로 제때 피한 바로 다음 발. 둘레의 모두가 솟는다 */
  burst:{clip:'combo4',dur:.64,t:.13,end:.36,lunge:1.2,r:5.8,arc:6.28,dmg:2.8,launch:11,push:7.5,stop:110,side:1,tilt:0,spin:true,finisher:true,burst:true,need:6},
  /* 따라 뛰기: 다섯째 발질로 띄운 적을 다시 눌러 쫓아 오른다(손으로 할 때만) */
  chase:{vy:9.4,need:3},
};
// 부관 기술(짧게): 엔진이 때에 맞춰 저절로 쓰고, 화면에는 이름만 뜬다
export const PARTY={
  dalgu:{name:'달구',job:'지게꾼',role:'melee',clip:'slam',cd:9,dmg:3.2,r:4.2,launch:7.5,push:6,skill:'지게 휘두르기',weapon:'staff'},
  seoyun:{name:'서윤',job:'간호장교',role:'heal',clip:'heal',cd:14,heal:.14,r:6,skill:'응급 처치'},
  haneul:{name:'하늘',job:'학도병',role:'throw',clip:'throw',cd:8,dmg:3.4,r:4.4,launch:8.5,push:6,skill:'수류탄 던지기'},
  museon:{name:'무선',job:'통신병',role:'call',clip:'talk',cd:18,dmg:7.5,r:5,launch:10,push:8,skill:'포격 유도',shells:5},
  bau:{name:'바우',job:'해병',role:'gun',clip:'shoot',cd:10,dmg:3.6,r:14,skill:'기관총 엄호'},
  tefera:{name:'테페라',job:'강뉴부대',nation:'에티오피아',role:'gun',clip:'shoot',cd:9,dmg:3.4,r:13,skill:'정확한 사격'},
  mehmet:{name:'메흐메트',job:'튀르키예 여단',nation:'튀르키예',role:'melee',clip:'combo5',cd:8,dmg:3.8,r:4.4,launch:7,push:9,skill:'총검 돌격'},
  marcel:{name:'마르셀',job:'프랑스 대대',nation:'프랑스',role:'melee',clip:'combo4',cd:8,dmg:3.5,r:4.2,launch:6.5,push:8,skill:'사이렌 돌격'},
  nikos:{name:'니코스',job:'그리스 대대',nation:'그리스',role:'throw',clip:'throw',cd:9,dmg:3.5,r:4.4,launch:8,push:7,skill:'수류탄 던지기'},
  thomas:{name:'토머스',job:'영국군',nation:'영국',role:'gun',clip:'shoot',cd:9,dmg:3.3,r:13,skill:'빠른 소총 사격'},
  somchai:{name:'솜차이',job:'태국 대대',nation:'태국',role:'melee',clip:'combo5',cd:7,dmg:3.5,r:4,launch:7,push:8,skill:'작은 호랑이 돌격'},
  ramon:{name:'라몬',job:'필리핀 대대',nation:'필리핀',role:'gun',clip:'shoot',cd:9,dmg:3.3,r:13,skill:'능선 엄호 사격'},
  carlos:{name:'카를로스',job:'콜롬비아 대대',nation:'콜롬비아',role:'throw',clip:'throw',cd:9,dmg:3.4,r:4.4,launch:8,push:7,skill:'수류탄 던지기'},
  pieter:{name:'피터르',job:'네덜란드 대대',nation:'네덜란드',role:'gun',clip:'shoot',cd:9,dmg:3.3,r:13,skill:'본부 엄호'},
  jack:{name:'잭',job:'호주 대대',nation:'호주',role:'gun',clip:'shoot',cd:9,dmg:3.4,r:13,skill:'계곡 엄호 사격'},
};
import {KIT} from './kit.js'; import {applyMuinSkills} from './skills_muin.js'; if(KIT.id==='muin') applyMuinSkills({SKILLS,ELEMENTS,BOOKS,COMBO,MOVES,DEFAULT_SKILLS}); /* kit */
