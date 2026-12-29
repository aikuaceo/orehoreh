// 성장 규칙표: 단련, 깨달음(별자리), 무예 수련, 장비, 부관, 마을, 업적, 할 일. 화면과 무관한 숫자와 글만 둔다.
// 뽑기는 없다. 장비는 정해진 장을 지나면 손에 들어오거나 대장간에서 벼리고, 무예는 이야기와 수련으로 익힌다.
export const LV_MAX=80;
/** 다음 레벨까지 필요한 경험 */
export const needExp=l=>Math.round(70*Math.pow(l,1.62)+50);
/** n번째 장(1~45)에서 적 하나가 주는 경험과 먹 */
export const killExp=n=>Math.round(3+n*1.35+n*n*.045), killInk=n=>Math.round(2+n*.8+n*n*.02);

// ── 단련: 먹을 써서 몸을 다진다
export const TRAIN=[
  {id:'atk',name:'공격',ic:'sword',per:3,unit:'',max:300,base:20,grow:1.052,note:'한 번 벨 때의 힘'},
  {id:'hp',name:'체력',ic:'hp',per:42,unit:'',max:300,base:18,grow:1.05,note:'쓰러지지 않는 힘'},
  {id:'def',name:'방어',ic:'def',per:1.6,unit:'',max:300,base:16,grow:1.049,note:'맞을 때 덜 다친다'},
  {id:'crit',name:'급소',ic:'crit',per:.002,unit:'%',max:100,base:60,grow:1.072,note:'두 배 가까이 세게 들어갈 확률'},
  {id:'haste',name:'호흡',ic:'swift',per:.0015,unit:'%',max:100,base:70,grow:1.075,note:'무예를 다시 쓰기까지의 시간을 줄인다'},
];
export const trainCost=(t,lv,n=1)=>{ let s=0; for(let i=0;i<n;i++) s+=t.base*Math.pow(t.grow,lv+i)*(1+(lv+i)*.06); return Math.round(s) };

// ── 깨달음: 옛 별 그림(천상열차분야지도)의 우리 별자리. x,y 는 별 그림 위 자리(원 안 -1..1), to 는 이어진 별
export const STARS=[
  {id:'bd',name:'북두칠성',note:'길 잃은 이가 올려다보는 별. 무예의 위력을 키운다.',stars:[
    {id:'bd1',x:-.10,y:-.60,cost:1,eff:{atkP:.03}},{id:'bd2',x:-.18,y:-.46,cost:1,eff:{hpP:.03},to:'bd1'},{id:'bd3',x:-.05,y:-.38,cost:1,eff:{atkP:.03},to:'bd2'},{id:'bd4',x:.05,y:-.50,cost:2,eff:{crit:.02},to:'bd3'},
    {id:'bd5',x:.20,y:-.44,cost:2,eff:{skillP:.05},to:'bd4'},{id:'bd6',x:.33,y:-.37,cost:2,eff:{atkP:.04},to:'bd5'},{id:'bd7',x:.44,y:-.22,cost:3,eff:{skillP:.08},to:'bd6',key:'일곱째 별: 무예 피해가 크게 오른다'}]},
  {id:'nd',name:'남두육성',note:'목숨을 맡는다고 믿었던 별. 몸을 단단하게 한다.',stars:[
    {id:'nd1',x:-.38,y:.36,cost:1,eff:{hpP:.04}},{id:'nd2',x:-.27,y:.45,cost:1,eff:{defP:.04},to:'nd1'},{id:'nd3',x:-.31,y:.60,cost:1,eff:{hpP:.04},to:'nd2'},{id:'nd4',x:-.15,y:.66,cost:2,eff:{regen:.004},to:'nd3'},{id:'nd5',x:-.06,y:.52,cost:2,eff:{defP:.05},to:'nd4'},{id:'nd6',x:.08,y:.60,cost:3,eff:{hpP:.08},to:'nd5',key:'여섯째 별: 체력이 크게 오른다'}]},
  {id:'st',name:'삼태성',note:'나란한 여섯 별. 호흡을 고르게 한다.',stars:[
    {id:'st1',x:-.52,y:-.30,cost:1,eff:{haste:.01}},{id:'st2',x:-.60,y:-.20,cost:1,eff:{haste:.01},to:'st1'},{id:'st3',x:-.44,y:-.10,cost:2,eff:{haste:.015},to:'st2'},{id:'st4',x:-.54,y:.01,cost:2,eff:{ultP:.10},to:'st3',key:'궁극기가 빨리 찬다'}]},
  {id:'hw',name:'심수',note:'붉은 별이 가운데 있다. 불의 무예.',stars:[
    {id:'hw1',x:.58,y:.10,cost:1,eff:{fire:.05}},{id:'hw2',x:.67,y:.20,cost:2,eff:{fire:.06},to:'hw1'},{id:'hw3',x:.62,y:.34,cost:3,eff:{fire:.10},to:'hw2',key:'화(火)의 피해가 크게 오른다'}]},
  {id:'ns',name:'견우와 직녀',note:'한 해에 한 번 만나는 두 별. 함께 싸우는 이가 강해진다.',stars:[
    {id:'ns1',x:.20,y:.12,cost:1,eff:{partyP:.06}},{id:'ns2',x:.36,y:.24,cost:2,eff:{partyP:.08},to:'ns1'},{id:'ns3',x:.30,y:.42,cost:3,eff:{partyP:.14},to:'ns2',key:'부관의 피해와 치유가 크게 오른다'}]},
  {id:'mw',name:'좀생이별',note:'한데 모인 작은 별들. 얼음의 무예.',stars:[
    {id:'mw1',x:-.72,y:.16,cost:1,eff:{ice:.05}},{id:'mw2',x:-.64,y:.26,cost:2,eff:{ice:.06},to:'mw1'},{id:'mw3',x:-.76,y:.33,cost:3,eff:{ice:.10},to:'mw2',key:'빙(氷)의 피해가 크게 오른다'}]},
  {id:'br',name:'벽력',note:'비구름 곁의 다섯 별. 벼락의 무예.',stars:[
    {id:'br1',x:.52,y:-.58,cost:1,eff:{thunder:.05}},{id:'br2',x:.62,y:-.46,cost:2,eff:{thunder:.06},to:'br1'},{id:'br3',x:.74,y:-.38,cost:3,eff:{thunder:.10},to:'br2',key:'뢰(雷)의 피해가 크게 오른다'}]},
  {id:'gs',name:'기수',note:'바람을 맡은 키 모양의 별. 바람의 무예.',stars:[
    {id:'gs1',x:.34,y:.70,cost:1,eff:{wind:.05}},{id:'gs2',x:.46,y:.62,cost:2,eff:{wind:.06},to:'gs1'},{id:'gs3',x:.50,y:.76,cost:3,eff:{wind:.10},to:'gs2',key:'풍(風)의 피해가 크게 오른다'}]},
  {id:'no',name:'노인성',note:'남쪽 하늘 끝에 잠깐 뜨는 별. 보면 오래 산다고 했다.',stars:[{id:'no1',x:.06,y:.84,cost:4,eff:{expP:.10,inkP:.10},key:'경험과 먹을 더 많이 얻는다'}]},
];
export const STAR=Object.fromEntries(STARS.flatMap(g=>g.stars.map(s=>[s.id,{...s,g:g.id}])));
export const EFF={atkP:['공격',1],hpP:['체력',1],defP:['방어',1],crit:['급소',1],critD:['급소 피해',1],haste:['재사용 단축',1],skillP:['무예 피해',1],regen:['초마다 체력 회복',1],ultP:['궁극기 차는 빠르기',1],fire:['화 피해',1],ice:['빙 피해',1],thunder:['뢰 피해',1],wind:['풍 피해',1],partyP:['부관의 힘',1],expP:['경험',1],inkP:['먹',1],move:['걸음',1]};
export const effText=e=>Object.entries(e).map(([k,v])=>`${EFF[k]?.[0]||k} +${(v*100).toFixed(v<.01?1:Number.isInteger(Math.round(v*1000)/10)?0:1)}%`).join(', ');

// ── 무예 수련: 단계마다 피해가 오르고, 3·6·9단계에서 재사용 시간이 준다. 배우는 때는 이야기(장)로 정해진다
export const ARTS={
  bonguk:{at:null,txt:'몸이 먼저 기억하는 칼'},gwonbeop:{at:null,txt:'맨손일 때를 위한 것'},choseung:{at:null,txt:'달이 이지러지는 모양으로'},
  ttangullim:{at:'chuncheon',txt:'소양강 다리에서 땅을 울려 막아 섰다'},deulbul:{at:'hangang',txt:'강둑의 마른 풀에 붙은 불에서 배웠다'},taebaek:{at:'jukmiryeong',txt:'비바람 치는 고개에서'},
  bonghwa:{at:'dabudong',txt:'골짜기 봉수대에 다시 불을 올렸다'},bunsin:{at:'pohang',txt:'혼자서는 모자라던 날'},byeorak:{at:'nakdong',txt:'마른번개가 강을 건너던 밤'},bulti:{at:'incheon',txt:'해벽 위로 흩날리던 불티'},
  hoeori:{at:'seoul',txt:'빈 궁궐 마당의 회오리바람'},nunbora:{at:'jangjin',txt:'얼어붙은 호수를 건너며'},godeureum:{at:'hungnam',txt:'부두 처마 끝의 고드름'},sohan:{at:'retreat14',txt:'언 강이 우는 소리'},
  cheondung:{at:'jipyeongri',txt:'밤새 울리던 북과 나팔 사이에서'},mumyeonggeom:{at:null,txt:'이름 없이 쓰러진 이들의 검'},
};
/** 무예의 갈래: 네 신과 발. 새로 배운 무예는 같은 갈래의 것과 자리를 바꾸어 바로 손에 들어온다(그래야 배운 것을 다음 장에서 바로 써 본다. 네 신이 늘 하나씩 있어 '사방'도 열린다) */
export const KIN={choseung:'tiger',taebaek:'tiger',hoeori:'tiger',cheondung:'dragon',byeorak:'dragon',deulbul:'bird',bonghwa:'bird',bulti:'bird',sohan:'turtle',nunbora:'turtle',godeureum:'turtle',bonguk:'foot',gwonbeop:'foot',ttangullim:'foot',bunsin:'foot'};
/** 묶음 set(다섯 칸)에서 무예 id 가 들어갈 칸: 빈 칸 → 같은 갈래의 칸 → 둘이 겹친 갈래의 뒤엣칸 */
export function seatOf(set,id){ let j=set.indexOf(null); if(j>=0) return j; const k=KIN[id], n={}; set.forEach(x=>{ n[KIN[x]]=(n[KIN[x]]||0)+1 }); for(j=set.length;j--;) if(KIN[set[j]]===k) return j; for(j=set.length;j--;) if(n[KIN[set[j]]]>1) return j; return -1 }
export const ART_MAX=10;
export const artDmg=lv=>1+.14*(lv-1)+(lv>=5?.1:0)+(lv>=10?.2:0), artCd=lv=>1-(lv>=9?.18:lv>=6?.12:lv>=3?.06:0);
export const artCost=(lv,big)=>({meok:Math.round((big?190:120)*Math.pow(1.62,lv-1)),ssal:lv>=5?Math.round(30*Math.pow(1.5,lv-5)):0});

// ── 장비. slot 마다 이야기 순서대로. at = 이 전투를 지나면 얻음, smith = 대장간 단계가 되면 벼릴 수 있음
export const SLOTS=[{id:'sword',name:'검',ic:'sword'},{id:'robe',name:'도포',ic:'robe'},{id:'hat',name:'갓',ic:'hat'},{id:'shoes',name:'신',ic:'shoes'},{id:'sash',name:'띠',ic:'sash'},{id:'amulet',name:'노리개',ic:'amulet'}];
const it=(slot,id,name,tier,st,src,txt)=>({slot,id,name,tier,st,...src,txt});
export const GEAR=[
  it('sword','sw1','녹슨 환도',1,{atk:14},{},'1907년 그날 손에 쥐고 있던 칼. 날보다 이가 더 많다.'),
  it('sword','sw2','갈아 세운 환도',2,{atk:26},{at:'jukmiryeong'},'달구가 숫돌을 빌려 와 밤새 갈았다. 본인은 졸았다고 한다.'),
  it('sword','sw3','철길 쇠 환도',3,{atk:44,crit:.01},{smith:1,cost:{soe:30,meok:600}},'끊어진 철길 토막을 두드려 만들었다. 기차 소리가 난다는 사람도 있다.'),
  it('sword','sw4','낙동강 물 먹인 검',4,{atk:70,crit:.015},{at:'nakdong'},'강물에 담금질했다. 그 강을 지킨 여름을 기억하는 칼.'),
  it('sword','sw5','뱃못 검',5,{atk:104,crit:.02},{smith:2,cost:{soe:90,meok:2400}},'좌초한 배의 못을 모아 벼렸다. 물비린내가 조금 난다.'),
  it('sword','sw6','언 강쇠 검',6,{atk:150,crit:.025},{at:'jangjin'},'영하의 산에서 부러지지 않은 쇠만 골랐다.'),
  it('sword','sw7','가마솥 검',7,{atk:212,crit:.03},{smith:3,cost:{soe:240,meok:9000}},'지평리 부엌에서 깨진 솥. 밥을 짓던 쇠라 그런지 손에 순하다.'),
  it('sword','sw8','능선의 검',8,{atk:296,crit:.035},{at:'baekma'},'흙이 바뀌도록 싸운 산에서 주운 쇳조각들로 만들었다.'),
  it('sword','sw9','이름 없는 검',9,{atk:400,crit:.045},{at:'geumseong'},'새길 이름을 비워 두었다.'),
  it('robe','ro1','해진 도포',1,{hp:120,def:4},{},'마흔세 해를 지난 것치고는 멀쩡하다.'),
  it('robe','ro2','기운 도포',2,{hp:230,def:8},{at:'hangang'},'나루터에서 만난 할머니가 기워 주었다.'),
  it('robe','ro3','광목 도포',3,{hp:400,def:13},{at:'pohang'},'학교 마룻바닥에 있던 광목으로 새로 지었다.'),
  it('robe','ro4','먹물 도포',4,{hp:660,def:21},{smith:2,cost:{soe:40,meok:2000}},'밤에 눈에 띄지 않게 먹물을 들였다. 빨면 큰일 난다.'),
  it('robe','ro5','누비 도포',5,{hp:980,def:31},{at:'chosan'},'솜을 넣고 촘촘히 누볐다. 첫 추위 앞에 서윤이 내밀었다.'),
  it('robe','ro6','눈빛 도포',6,{hp:1420,def:44},{at:'hungnam'},'눈 속에서는 거의 보이지 않는다. 달구는 두 번 부딪혔다.'),
  it('robe','ro7','봄 산 도포',7,{hp:2040,def:62},{at:'yongmunsan'},'진달래 물이 끝자락에 조금 남아 있다.'),
  it('robe','ro8','새벽 도포',8,{hp:2900,def:88},{at:'jeogyeok'},'동트기 전의 빛깔.'),
  it('hat','ha1','찢어진 갓',1,{def:6},{},'챙이 반은 없다. 그래도 벗지 않는다.'),
  it('hat','ha2','패랭이',2,{def:11,hp:60},{at:'daejeon'},'보부상이 쓰던 것. 비를 잘 막는다.'),
  it('hat','ha3','고쳐 맨 갓',3,{def:19,hp:120},{at:'angang'},'말총 대신 전선줄로 테를 맸다. 무선의 솜씨.'),
  it('hat','ha4','남바위',4,{def:30,hp:240},{at:'kunuri'},'귀까지 덮는 털모자. 멋은 두고 왔다.'),
  it('hat','ha5','갓 위의 철모',5,{def:46,hp:380},{smith:3,cost:{soe:120,meok:5200}},'하늘이 억지로 씌웠다. "안 어울려도 살아 계셔야죠."'),
  it('hat','ha6','칠한 갓',6,{def:70,hp:620},{at:'heartbreak'},'옻칠을 다시 했다. 1907년보다 새것 같다.'),
  it('shoes','sh1','짚신',1,{move:.02},{},'이틀이면 닳는다. 달구가 틈틈이 삼는다.'),
  it('shoes','sh2','미투리',2,{move:.03,haste:.005},{at:'haman'},'삼으로 삼아 질기다.'),
  it('shoes','sh3','검정 고무신',3,{move:.04,haste:.01},{at:'incheon'},'"이게 요즘 신입니다." 달구가 으쓱했다.'),
  it('shoes','sh4','군화',4,{move:.05,haste:.015,def:10},{at:'northward'},'발이 부르트는 데 사흘, 길드는 데 이레.'),
  it('shoes','sh5','설피',5,{move:.065,haste:.02,def:18},{smith:2,cost:{soe:30,meok:3000}},'다래 덩굴로 엮은 눈신. 눈 위를 걷는다.'),
  it('shoes','sh6','산길 군화',6,{move:.08,haste:.03,def:30},{at:'punchbowl'},'밑창에 쇠징을 박았다. 바위에서도 미끄러지지 않는다.'),
  it('sash','sa1','붉은 띠',1,{hp:80,crit:.005},{},'누가 매 주었는지는 기억나지 않는다.'),
  it('sash','sa2','고쳐 맨 붉은 띠',2,{hp:180,crit:.01},{at:'strait'},'매듭을 고쳐 맸다. 아직 길을 가야 하니까.'),
  it('sash','sa3','탄띠에 두른 띠',3,{hp:360,crit:.015},{at:'jangsa'},'학도병이 두고 간 탄띠 위에 둘렀다.'),
  it('sash','sa4','낙하산 줄 띠',4,{hp:640,crit:.02},{at:'munsan'},'하늘에서 내려온 줄로 안을 댔다. 끊어지지 않는다.'),
  it('sash','sa5','다섯 겹 붉은 띠',5,{hp:1050,crit:.03},{at:'sudo'},'만난 사람마다 한 땀씩 보탰다.'),
  it('amulet','am1','어머니의 매듭',1,{atk:4,hp:40},{},'도포 안쪽에 달려 있었다.'),
  it('amulet','am2','은행잎 책갈피',2,{atk:14,expP:.03},{at:'pohang'},'하늘의 국어책에 끼워져 있던 것. 빌려준 것이라고 강조했다.'),
  it('amulet','am3','푸른 유리구슬',3,{atk:30,def:12},{at:'gimnyangjang'},'메흐메트가 나쁜 눈길을 막아 준다며 건넸다.'),
  it('amulet','am4','찻숟가락',4,{atk:46,haste:.02},{at:'seolmari'},'토머스의 것. 차는 다음에 끓여 주기로 했다.'),
  it('amulet','am5','커피 열매 한 알',5,{atk:70,hp:300},{at:'bongdang'},'테페라의 주머니에서 나왔다. 심지 말고 볶으라고 했다.'),
  it('amulet','am6','대나무 피리',6,{atk:98,haste:.03},{at:'porkchop'},'솜차이가 직접 깎았다. 한 곡밖에 모른다.'),
];
export const ITEM=Object.fromEntries(GEAR.map(g=>[g.id,g]));
export const gearMul=lv=>1+.1*lv, gearCap=smith=>3+smith*3;            // 대장간 0→3강, 5→18강
export const gearCost=(it,lv)=>({soe:Math.round((3+it.tier*3)*(1+lv*.55)),meok:Math.round((40+it.tier*it.tier*26)*Math.pow(1.24,lv))});
export const STN={atk:['공격',0],hp:['체력',0],def:['방어',0],crit:['급소',1],haste:['재사용 단축',1],move:['걸음',1],expP:['경험',1]};
export const stText=(k,v)=>STN[k][1]?'+'+(v*100).toFixed(1).replace(/\.0$/,'')+'%':'+'+Math.round(v).toLocaleString();

// ── 부관. at = 만나는 전투. 정(情)은 함께 싸우면 쌓인다. 이야기는 정 1·3·5 단계에서 열린다
export const PARTNERS={
  dalgu:{at:'hangang',home:'충청도 어느 나루',ic:'carry',color:'#8a6a45',one:'지게 하나로 산을 옮기는 사람',st:{hpP:.02},tales:['"지게가 비면 허전해서요." 달구는 빈 지게에도 꼭 돌 하나를 얹고 다닌다.','난리가 나기 전에는 장터에서 옹기를 졌다. 마흔 개를 지고 고개를 넘는 동안 한 번도 깨 본 적이 없다고 한다. 두 번이라고 고쳐 말했다.','지게 다리에 칼금이 빼곡하다. 업어 나른 사람의 수다. "다 못 세서 요새는 안 새깁니다."']},
  seoyun:{at:'daejeon',home:'서울',ic:'heal',color:'#7b6f86',one:'붕대를 풀 때 더 조심하는 간호장교',st:{regen:.001},tales:['서윤은 이름을 먼저 묻고 상처를 본다. 순서가 바뀌면 안 된다고 했다.','가방 안쪽 주머니에 바늘과 붉은 실이 있다. 무명의 띠를 세 번 기웠다. 매번 다시는 안 해 준다고 했다.','밤에 수첩을 쓴다. 돌려보낸 사람들의 이름이다. "제가 잊으면 그분은 어디로 가겠어요."']},
  haneul:{at:'pohang',home:'포항',ic:'bomb',color:'#5b7387',one:'교복 단추를 끝까지 채우는 학도병',st:{expP:.02},tales:['하늘은 총보다 국어책이 무겁다고 했다. 둘 다 놓지 않는다.','"형, 1907년에는 학교에서 뭘 배웠어요?" 무명은 한참 생각하다가 답했다. "붓 잡는 법." "지금도 똑같네요."','졸업장을 아직 못 받았다. 받으러 갈 학교가 남아 있는지부터 봐야 한다고 웃었다.']},
  museon:{at:'nakdong',home:'대구',ic:'radio',color:'#6b6f55',one:'말수가 적은데 하루 종일 말하는 통신병',st:{skillP:.02},tales:['무선의 등에는 늘 무전기가 있다. 앉을 때도 벗지 않는다. 벗으면 허리가 놀란단다.','무전으로는 "이상 무" 한마디면 된다. 무선은 그 말을 가장 좋아한다.','새벽에 잡힌 노랫가락을 부대 전체에 흘려 보낸 적이 있다. 누가 그랬는지는 아직도 모르는 것으로 되어 있다.']},
  bau:{at:'incheon',home:'통영',ic:'gun',color:'#4f6a6a',one:'배에서 내리는 데 선수인 해병',st:{defP:.03},tales:['바우는 뱃멀미를 한다. 해병이 된 뒤에 알았다.','기관총 이름이 순덕이다. 누이 이름이라고 했다가, 황소 이름이라고 했다가 한다.','바다가 보이는 고지에 오르면 말이 없어진다. 통영은 더 남쪽이다.']},
  mehmet:{at:'gimnyangjang',nation:'TR',home:'튀르키예',ic:'bayonet',color:'#8c4a3c',one:'먼저 일어나 늦게 앉는 사람',st:{atkP:.02},tales:['메흐메트는 아이들에게 설탕을 나눠 주고 자기 차에는 넣지 않는다.','말은 통하지 않지만 달구와 가장 오래 이야기한다. 둘 다 고개를 끄덕인다.','수원의 어느 마당에서 배운 노래를 흥얼거린다. 가사는 틀렸는데 아무도 고쳐 주지 않는다.']},
  pieter:{at:'hoengseong',nation:'NL',home:'네덜란드',ic:'gun',color:'#7a5b3a',one:'눈보다 비가 익숙한 사람',st:{defP:.02},tales:['피터르는 산을 처음 보았다고 했다. 이제는 평지가 그립단다.','고향에서는 물과 싸운다고 했다. 둑이 무너지지 않게 밤새 모래주머니를 쌓는 일. "여기와 비슷하네요."']},
  marcel:{at:'jipyeongri',nation:'FR',home:'프랑스',ic:'bayonet',color:'#4c5f86',one:'손으로 돌리는 사이렌을 메고 온 사람',st:{crit:.01},tales:['밤 공격이 시작되면 마르셀은 사이렌을 돌린다. 나팔 소리를 이기려고.','빵이 없으면 떡을 굽는다. 탄 쪽을 자기가 먹는다.']},
  thomas:{at:'seolmari',nation:'GB',home:'영국',ic:'gun',color:'#65704c',one:'포탄이 떨어져도 물을 끓이는 사람',st:{haste:.01},tales:['토머스의 반합에는 늘 찻물 자국이 있다.','사흘 밤 강가 언덕에 있었다. 그 이야기를 할 때는 차가 식을 때까지 말이 없다.']},
  jack:{at:'gapyeong',nation:'AU',home:'호주',ic:'gun',color:'#7d6a3f',one:'챙 넓은 모자를 절대 벗지 않는 사람',st:{move:.02},tales:['잭의 고향에는 겨울이 없다. 가평의 봄도 그에게는 겨울이다.','모자에 배꽃이 앉으면 털지 않는다.']},
  ramon:{at:'seolmari',nation:'PH',home:'필리핀',ic:'gun',color:'#5e7a55',one:'추위를 노래로 견디는 사람',st:{hpP:.02},tales:['라몬은 바나나 이야기를 자주 한다. 하늘은 아직 믿지 않는다.','같은 노래를 세 나라 말로 부른다. 끝은 늘 집에 간다는 말이다.']},
  tefera:{at:'bongdang',nation:'ET',home:'에티오피아',ic:'gun',color:'#5a4a38',one:'발소리가 없는 정찰대',st:{crit:.012},tales:['테페라는 높은 산에서 자랐다. 이 산들이 숨차지 않는다고 했다.','함께 온 이들은 누구도 두고 가지 않는다. 그것이 부대의 약속이라고 했다.','떠나는 날 볶은 커피를 나누어 주었다. 잔이 모자라 철모로 마셨다.']},
  carlos:{at:'bulmo',nation:'CO',home:'콜롬비아',ic:'bomb',color:'#7c6a3a',one:'편지를 하루에 두 통씩 쓰는 사람',st:{expP:.02},tales:['카를로스의 편지는 석 달이 걸린다. 그래서 미리 써 둔다고 했다.','나무 한 그루 없는 산에서 고향의 꽃 이름을 순서대로 외운다.']},
  somchai:{at:'porkchop',nation:'TH',home:'태국',ic:'bayonet',color:'#6a5a7a',one:'웃는 얼굴로 가장 앞에 서는 사람',st:{atkP:.02},tales:['솜차이는 눈을 처음 본 날 하루 종일 밖에 있었다. 이튿날 열이 났다.','대나무를 깎아 피리를 만든다. 참호마다 하나씩 두고 간다.']},
  nikos:{at:'harry',nation:'GR',home:'그리스',ic:'bomb',color:'#466a80',one:'산이 많은 나라에서 온 산사람',st:{defP:.02},tales:['니코스는 돌담 쌓는 솜씨가 좋다. 할아버지에게 배웠다고 했다.','밤이 끝나면 살아 있는 사람 수만큼 돌을 하나씩 놓는다.']},
};
/** 이국의 전우는 그 나라 부대가 정말 싸운 전투에서만 함께 싸운다(nations = 그 전투에서 싸운 나라들). 못 가는 사람의 자리는 만난 이웃 가운데 정이 깊은 사람이 대신 선다 */
export const canGo=(id,nations)=>{ const q=PARTNERS[id]?.nation; return !q||!nations||nations.includes(q) };
export function partyFor(P,nations){ const L=P.party.on.filter(Boolean), r=L.filter(id=>canGo(id,nations)); if(r.length===L.length) return L; const B=P.party.bond, more=Object.keys(B).filter(id=>PARTNERS[id]&&!PARTNERS[id].nation&&!L.includes(id)).sort((a,b)=>B[b].lv-B[a].lv||B[b].exp-B[a].exp); while(r.length<L.length&&more.length) r.push(more.shift()); return r }
export const BOND_MAX=5, bondNeed=l=>[0,40,120,300,700][l]??1e9;
export const partyMul=l=>1+.12*(l-1);

// ── 마을. fx = 단계마다 오르는 것, 이름비만은 숫자를 주지 않는다
export const BUILD=[
  {id:'tents',name:'천막촌',ic:'tents',note:'길에서 만난 사람들이 처음 몸을 눕힌 자리.',fx:l=>`머물 수 있는 사람 ${8+l*6}명`,cost:l=>({namu:30*l*l+20,ssal:40*l})},
  {id:'well',name:'우물',ic:'well',note:'제일 먼저 판 것. 물맛이 좋다고 소문이 났다.',fx:l=>`모든 일의 생산 +${l*5}%`,cost:l=>({dol:26*l*l+10,ssal:30*l})},
  {id:'farm',name:'밭',ic:'farm',note:'난리 통에도 씨는 뿌려야 한다.',fx:l=>`쌀 생산 +${l*20}%`,cost:l=>({namu:20*l*l+10,dol:10*l*l})},
  {id:'mill',name:'방앗간',ic:'mill',note:'물레방아가 돌면 마을이 산다.',fx:l=>`쌀 생산 +${l*12}%, 곳간 ${l*20}% 넓어짐`,cost:l=>({namu:34*l*l+10,dol:24*l*l})},
  {id:'smith',name:'대장간',ic:'smith',note:'철길 토막도, 깨진 솥도 다시 쓴다.',fx:l=>`장비 강화 +${3+l*3}까지, 쇠 생산 +${l*15}%`,cost:l=>({dol:30*l*l+10,soe:8*l*l})},
  {id:'dojo',name:'수련장',ic:'dojo',note:'무명이 새벽마다 마당을 쓴다. 비질도 수련이라고 한다.',fx:l=>`무예 단계 ${Math.min(10,3+l*2)}까지, 먹 생산 +${l*15}%`,cost:l=>({namu:36*l*l+10,soe:5*l*l})},
  {id:'clinic',name:'진료소',ic:'clinic',note:'서윤의 자리. 흰 천에 의 자를 크게 썼다.',fx:l=>`체력 +${l*3}%, 초마다 체력 회복 ${(l*.1).toFixed(1)}%`,cost:l=>({namu:30*l*l+10,ssal:60*l*l})},
  {id:'school',name:'학교',ic:'school',note:'칠판은 문짝에 먹칠을 해서 만들었다.',fx:l=>`경험 +${l*4}%`,cost:l=>({namu:30*l*l+10,dol:20*l*l})},
  {id:'market',name:'장터',ic:'market',note:'닷새마다 선다. 달구가 제일 바쁜 날.',fx:l=>`바꾸는 값이 ${l*6}% 후해짐`,cost:l=>({ssal:70*l*l,namu:20*l*l})},
  {id:'station',name:'역참',ic:'station',note:'소식과 짐이 모이는 곳.',fx:l=>`자동 전투 보상 ${4+l*2}시간까지, +${l*6}%`,cost:l=>({namu:24*l*l+10,soe:10*l*l})},
  {id:'tower',name:'망루',ic:'tower',note:'먼저 본 사람이 먼저 알린다.',fx:l=>`급소 +${l}%, 공격 +${l*2}%`,cost:l=>({namu:40*l*l+10,dol:26*l*l})},
  {id:'namestone',name:'이름비',ic:'namestone',note:'이름을 모르는 이들을 위해 비워 둔 돌.',fx:l=>'힘은 주지 않습니다. 잊지 않을 뿐입니다.',cost:l=>({dol:60*l*l+20}),
    lines:['무명이 돌 앞에 오래 서 있었다. 아무것도 새기지 않았다.','누가 막걸리 한 잔을 부어 두고 갔다. 달구는 아니라고 했다. 하늘을 보면서.','아이들이 물었다. "왜 글자가 없어요?" "아직 모르니까." "알게 되면요?" "그때 새기지."','서윤이 돌 둘레에 들꽃을 심었다. 이름은 구절초라고 했다.','비 오는 날 돌이 젖으면 글자가 있는 것처럼 보인다. 무명은 그것으로 되었다고 했다.']},
];
export const BLD=Object.fromEntries(BUILD.map(b=>[b.id,b])), BLV_MAX=5;
export const JOBS=[{id:'farm',name:'농사',res:'ssal',ic:'ssal',rate:3},{id:'wood',name:'나무하기',res:'namu',ic:'namu',rate:2},{id:'stone',name:'돌 나르기',res:'dol',ic:'dol',rate:1.6},{id:'iron',name:'대장일',res:'soe',ic:'soe',rate:.6}];
export const RES={meok:'먹',ssal:'쌀',soe:'쇠',namu:'나무',dol:'돌'};
export const resCap=mill=>Math.round(4000*(1+mill*.2)*(1+mill*mill*.4));
/** 장터에서 바꾸기: 주는 것 10, 받는 것 */
export const TRADE=[{give:'ssal',n:100,get:'namu',m:50},{give:'ssal',n:100,get:'dol',m:40},{give:'ssal',n:100,get:'soe',m:12},{give:'namu',n:100,get:'soe',m:20},{give:'dol',n:100,get:'soe',m:24},{give:'soe',n:10,get:'ssal',m:60}];

// ── 업적. v(P) 는 지금 값, n 은 단계별 목표
export const FEATS=[
  {id:'save',name:'길을 연 사람',txt:n=>`사람 ${n}명을 지킨다`,v:P=>P.st.saved,n:[20,100,300,800,2000],top:true},
  {id:'chap',name:'두루마리의 길',txt:n=>`${n}개의 장을 지난다`,v:P=>Object.keys(P.prog.cleared).length,n:[1,5,11,16,28,45]},
  {id:'kill',name:'먹으로 흩어지다',txt:n=>`적 ${n.toLocaleString()}명을 물리친다`,v:P=>P.st.kills,n:[100,1000,5000,20000,60000]},
  {id:'combo',name:'끊이지 않는 붓질',txt:n=>`한 번에 ${n}연격을 잇는다`,v:P=>P.st.combo,n:[50,150,300,600,999]},
  {id:'boss',name:'쇠를 가르다',txt:n=>`큰 적을 ${n}번 막아 낸다`,v:P=>P.st.boss,n:[1,5,15,40]},
  {id:'ult',name:'이름 없는 검',txt:n=>`무명검을 ${n}번 쓴다`,v:P=>P.st.ult,n:[1,10,50,200]},
  {id:'lv',name:'다시 걷는 몸',txt:n=>`레벨 ${n}`,v:P=>P.lv,n:[5,15,30,50,80]},
  {id:'arts',name:'책을 닳도록',txt:n=>`무예 단계의 합 ${n}`,v:P=>Object.values(P.arts.lv).reduce((a,b)=>a+b,0),n:[10,25,50,90,150]},
  {id:'gear',name:'벼리는 사람',txt:n=>`장비를 ${n}번 강화한다`,v:P=>P.st.forge,n:[5,20,60,150]},
  {id:'star',name:'별을 읽다',txt:n=>`별 ${n}개를 밝힌다`,v:P=>P.stars.length,n:[3,10,20,33]},
  {id:'mate',name:'같은 밥을 먹은 사이',txt:n=>`전우 ${n}명을 만난다`,v:P=>Object.keys(P.party.bond).length,n:[1,3,5,10,15]},
  {id:'vill',name:'사람이 모이면 마을',txt:n=>`건물 단계의 합 ${n}`,v:P=>Object.values(P.vil.lv).reduce((a,b)=>a+b,0),n:[6,15,30,50,60]},
];
export const featReward=(f,i)=>({meok:120*Math.pow(2.6,i)|0,ssal:60*Math.pow(2,i)|0});

// ── 할 일: 차례로 하나씩. go 는 데려다 줄 화면
export const TODO=[
  {t:'첫 장을 지나기',go:'field',v:P=>P.prog.cleared.strait?1:0,n:1,r:{meok:200,ssal:80}},
  {t:'성장에서 공격을 3번 단련하기',go:'growth',v:P=>P.train.atk,n:3,r:{meok:150}},
  {t:'춘천에서 다리를 지키기',go:'scroll',v:P=>P.prog.cleared.chuncheon?1:0,n:1,r:{meok:200,namu:40}},
  {t:'무예 하나를 2단계로 익히기',go:'arts',v:P=>Math.max(...Object.values(P.arts.lv)),n:2,r:{meok:300}},
  {t:'마을에서 우물 파기',go:'village',v:P=>P.vil.lv.well,n:1,r:{namu:60,dol:60}},
  {t:'성장에서 체력을 5번 단련하기',go:'growth',v:P=>P.train.hp,n:5,r:{meok:200}},
  {t:'한강 나루에서 달구 만나기',go:'scroll',v:P=>P.party.bond.dalgu?1:0,n:1,r:{ssal:150}},
  {t:'검을 2번 강화하기',go:'gear',v:P=>P.st.forge,n:2,r:{soe:20,meok:200}},
  {t:'별 하나 밝히기',go:'growth:stars',v:P=>P.stars.length,n:1,r:{meok:300}},
  {t:'자동 전투 보상 받기',go:'idle',v:P=>P.st.idle,n:1,r:{ssal:120}},
  {t:'비 오는 고개에서 전차를 막기',go:'scroll',v:P=>P.prog.cleared.jukmiryeong?1:0,n:1,r:{meok:600,soe:20}},
  {t:'대장간 짓기',go:'village',v:P=>P.vil.lv.smith,n:1,r:{soe:40}},
  {t:'부관 두 사람과 함께 나서기',go:'party',v:P=>P.party.on.filter(Boolean).length,n:2,r:{meok:500}},
  {t:'무예 묶음 둘째 칸 채우기',go:'arts',v:P=>P.arts.sets[1]?.filter(Boolean).length||0,n:5,r:{meok:500}},
  {t:'다부동을 지키기',go:'scroll',v:P=>P.prog.cleared.dabudong?1:0,n:1,r:{meok:1200,ssal:300}},
  {t:'마을 사람 14명 모으기',go:'village',v:P=>P.vil.people,n:14,r:{ssal:300,namu:200}},
  {t:'기록관에서 이 전쟁의 이름들 보기',go:'archive',v:P=>P.st.archive,n:1,r:null,note:'기록에는 보상이 없습니다. 읽는 것으로 충분합니다.'},
  {t:'인천에 닿기',go:'scroll',v:P=>P.prog.cleared.incheon?1:0,n:1,r:{meok:2000}},
  {t:'수련장을 2단계로',go:'village',v:P=>P.vil.lv.dojo,n:2,r:{meok:1500}},
  {t:'무예 하나를 5단계로 익히기',go:'arts',v:P=>Math.max(...Object.values(P.arts.lv)),n:5,r:{meok:2500}},
  {t:'얼어붙은 호수를 지나기',go:'scroll',v:P=>P.prog.cleared.jangjin?1:0,n:1,r:{meok:4000,ssal:800}},
  {t:'흥남에서 사람들을 배에 태우기',go:'scroll',v:P=>P.prog.cleared.hungnam?1:0,n:1,r:{ssal:2000}},
  {t:'참전국 전우 3명 만나기',go:'party',v:P=>Object.keys(P.party.bond).filter(k=>PARTNERS[k].nation).length,n:3,r:{meok:6000}},
  {t:'백마고지를 지나기',go:'scroll',v:P=>P.prog.cleared.baekma?1:0,n:1,r:{meok:15000}},
  {t:'이름비 세우기',go:'village',v:P=>P.vil.lv.namestone,n:1,r:null,note:'이름비는 힘을 주지 않습니다.'},
  {t:'총성이 멎는 새벽까지',go:'scroll',v:P=>P.prog.cleared.armistice?1:0,n:1,r:{meok:30000}},
];

// ── 있는 것과 아직 없는 것(함께 만드는 이들의 파일). 파일이 들어오면 true 로 바꾼다
/** 지킬 사람이 따로 나오지 않는 장에서 숫자 대신 보여 줄 것: [이름, 값]. 0명은 어디에도 쓰지 않는다 */
export const HELD={retreat14:['함께 걸은 길','한강 남쪽까지'],jipyeongri:['지켜 낸 곳','지평리'],kunuri:['열어 둔 길','남쪽으로'],baekma:['지켜 낸 고지','395고지'],armistice:['총소리가 멎은 시각','밤 열 시']};
export const heldOf=(id,t)=>HELD[id]||['버틴 시간',(t>=60?Math.floor(t/60)+'분 ':'')+Math.floor(t%60)+'초'];
export const HAS={art:true,record:true,nations:true,village:true,chars:false};
// ── 무대: 엔진의 장 표에 아직 없는 전투가 쓸 무대
const EN={strait:['harbor','night'],chuncheon:['river_town','dawn'],hangang:['han_bank','dawn'],jukmiryeong:['rain_pass','day'],daejeon:['rail_yard','dusk'],haman:['dry_valley','night'],dabudong:['dry_valley','day'],pohang:['river_town','dawn'],angang:['dry_valley','day'],nakdong:['han_bank','night'],jangsa:['harbor','dawn'],incheon:['harbor','dusk'],hyeongsan:['han_bank','dawn'],seoul:['city_ruin','day'],northward:['north_plain','day'],chosan:['north_plain','night'],kunuri:['north_plain','winter'],jangjin:['frozen_lake','night'],hungnam:['snow_harbor','dusk'],retreat14:['ice_river','day'],gimnyangjang:['snow_village','day'],hoengseong:['snow_village','night'],jipyeongri:['snow_village','night'],munsan:['spring_valley','day'],seolmari:['spring_valley','night'],gapyeong:['spring_valley','night'],yongmunsan:['spring_valley','night'],dosolsan:['rain_ridge','night'],bongdang:['spring_valley','day'],bloodyridge:['burnt_ridge','day'],punchbowl:['rain_ridge','day'],heartbreak:['burnt_ridge','day'],christmas:['trench_hill','winter'],bulmo:['burnt_ridge','night'],sudo:['trench_hill','night'],baekma:['burnt_ridge','night'],jeogyeok:['trench_hill','day'],porkchop:['night_hill','night'],yoke:['night_hill','night'],nevada:['trench_hill','night'],harry:['night_hill','night'],hill351:['rain_ridge','night'],geumseong:['rain_ridge','night'],betty:['night_hill','night'],armistice:['quiet_dawn','dusk']};
export const ENVS=EN, envOf=b=>{ const [id,time]=EN[b.id]||['dry_valley','day']; return {id,variant:{time:time==='winter'?'day':time,season:b.season,weather:/비|장마/.test(b.weather)?'rain':/눈/.test(b.weather)?'snow':'clear'}} };
/** 이 장에 처음 닿을 때 알맞은 공격·체력. 적의 세기를 여기에 맞춘다(tools/g3/ui/balance.mjs 로 셈함) */
export const expect=n=>[Math.round(34+n*24+n*n*.2),Math.round(700+n*575)];
/** 덜 자란 사람에게는 적도 그만큼 약하다(어느 장도 벽이 되지 않게). 알맞게 자란 사람부터는 그대로다. 같은 장에서 쓰러질 때마다 조금 더 쉬워진다. arts = 지금 쓰는 무예의 단계들 */
export function ease(n,d,arts=[],falls=0){ const [ea,eh]=expect(n), sk=1+.7*Math.min(1,(n-1)/26), m=arts.length?arts.reduce((s,l)=>s+artDmg(l||1),0)/arts.length:1, k=x=>Math.max(.12,Math.min(1,x/.9))**.8, f=Math.min(4,falls); return {hp:k(d.atk*(.5+.5*m)/(ea*sk))*(1-.08*f),dmg:k(d.hp/eh)*(1-.14*f)} }
/** 장을 지나면 받는 것 */
/** 비결: 그 장을 처음 지나면 몸에 배는 싸움의 요령. 값도 단계도 없고, 다음 장부터 바로 손발에 나온다. 하는 일은 core/combat.js·party.js·stage.js·field.js 의 F.knack(id) 에 있다.
 *  무예가 다 모인 뒤(20장부터)에도 두 장에 한 번은 새로운 것이 있도록 자리를 골랐다 */
export const KNACK=[
  {id:'trip',at:'hyeongsan',name:'딴죽',txt:'피하며 스친 적이 발에 걸려 넘어집니다.'},
  {id:'quake',at:'chosan',name:'산울림',txt:'다섯째 발질이 앞쪽 땅을 길게 가릅니다.'},
  {id:'high',at:'retreat14',name:'솟구치기',txt:'공중 발질이 한 번 늘고, 내려찍기가 넓어집니다.'},
  {id:'again',at:'munsan',name:'첫발',txt:'새 무리를 만날 때마다 첫 발이 크게 터집니다.'},
  {id:'twin',at:'dosolsan',name:'겹되치기',txt:'제때 피한 뒤의 되치기가 두 번 이어집니다.'},
  {id:'pair',at:'punchbowl',name:'두 동무',txt:'적을 크게 띄우면 부관 둘이 함께 뛰어듭니다.'},
  {id:'breath',at:'christmas',name:'고른 숨',txt:'제때 피하면 체력이 조금 돌아옵니다.'},
  {id:'long',at:'baekma',name:'긴 사방',txt:'네 신의 기운이 더 오래 머뭅니다.'},
  {id:'half',at:'nevada',name:'새벽 기운',txt:'싸움을 기력 절반으로 시작합니다.'},
  {id:'renew',at:'geumseong',name:'다시 처음부터',txt:'필살기가 끝나면 모든 무예가 돌아옵니다.'},
];
/** 지나온 장(P.prog.cleared)에서 얻은 비결의 이름표들. createField({knacks:knacksOf(P.prog.cleared)}) */
export const knacksOf=cleared=>KNACK.filter(k=>cleared?.[k.at]).map(k=>k.id);
export const clearGift=(n,first)=>{ const k=first?1:.3; return {meok:Math.round((150+n*70+n*n*7)*k),ssal:Math.round((40+n*9)*k),soe:Math.round((4+n*.9)*k),namu:Math.round((24+n*3)*k),dol:Math.round((20+n*3)*k)} };
import {KIT} from './kit.js'; import {applyMuinGrowth} from './growth_muin.js'; if(KIT.id==='muin') applyMuinGrowth({TRAIN,STARS,STAR,EFF,ARTS,SLOTS,GEAR,PARTNERS,BUILD,FEATS,TODO}); /* kit */
if(KIT.id!=='muin') Object.assign(KNACK[1],{txt:'다섯째 베기가 앞쪽 땅을 길게 가릅니다.'}), Object.assign(KNACK[2],{txt:'공중 베기가 한 번 늘고, 내려찍기가 넓어집니다.'}), Object.assign(KNACK[4],{txt:'제때 피한 뒤의 받아 베기가 두 번 이어집니다.'}), Object.assign(KNACK[7],{txt:'네 기운이 더 오래 머뭅니다.'}); /* kit */
