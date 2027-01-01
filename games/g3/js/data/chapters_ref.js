// 본보기 장 여덟. 새 장을 쓸 때 이 파일을 옆에 두고 보면 된다. 쓰는 법은 spec/g3_chapter_guide.md
// 날짜·곳·결과는 shared/campaign.js 를 따른다. 진 싸움을 이긴 것으로 바꾸지 않는다: 'leave' = 버티고 물러난다.
// 말투: 무명은 하오체. 달구는 능청스러운 존댓말, 서윤·하늘은 ~요, 무선·바우는 ~습니다, 마르셀은 짧은 반말.
import {W} from './chapter_kit.js';
/* 1장의 앞바다: 어둠 속에서 백두산함이 쏘고, 붉게 타는 큰 배 둘레에 물기둥이 선다. last 면 끝내 맞아 크게 터진다 */
const seaShot=(F,hit)=>{ const A=F.world.env.anchors?.burning_ship||{x:-20,z:-84}, R=F.rng, x=30+R()*8, z=-112; F.toon.flashLight({x,y:7,z,r:70,color:'#ffe2b4',power:hit?1.1:.7,life:.26,attack:.02}); F.fx.muzzle?.({x,y:3.4,z,dir:Math.atan2(A.x-x,A.z-z),big:true}); F.sfxAt('howitzer',F.hero.x+9,F.hero.z-16,{vol:hit?.5:.3,rate:.8,dist:.4}); F.later(hit?.4:.75,()=>{ const X=A.x+(hit?3:(R()-.5)*26),Z=A.z+(hit?3:5+R()*8); F.fx.explosion?.({x:X,y:hit?1.5:-.8,z:Z,size:hit?3.4:1.7,ground:false}); F.toon.flashLight({x:X,y:9,z:Z+4,r:hit?90:46,color:'#ff9a4c',power:hit?1.4:.55,life:hit?.9:.4,attack:.03}); F.sfxAt(hit?'explosion_big':'explosion_far',F.hero.x-6,F.hero.z-18,{vol:hit?.8:.3,dist:.5}); if(!hit) F.fx.dust?.({x:X,z:Z,y:-.6,n:7,size:3.2,spread:2}) }) };
const seaFight=F=>{ let t=2.4; const q={cheer:0,quiet:true,standUp(){},dispose(){},update(dt){ if(F.stage.over||F.stage.w>2||(t-=dt)>0) return; t=5+F.rng()*3.4; seaShot(F) }}; F.stage.squads.push(q) };
const seaEnd=F=>{ F.later(.45,()=>seaShot(F,true)); F.later(1.35,()=>{ const A=F.world.env.anchors?.burning_ship||{x:-20,z:-84}; F.fx.explosion?.({x:A.x-7,y:1,z:A.z+3,size:2.8,ground:false}); F.fx.explosion?.({x:A.x+9,y:.6,z:A.z+3,size:2.2,ground:false,delay:.22}); F.sfxAt('explosion_fuel',F.hero.x-6,F.hero.z-18,{vol:.6,dist:.5}); F.rig.kick(.35,0,1) }) };
/* 때를 천천히 바꾼다: 밤새 버틴 사람들 위로 날이 밝고, 며칠을 이은 싸움에는 해가 기운다 */
const turn=(F,time,sec,sky)=>F.world.env.turn?.(time,sec,sky);
export const REF=[
  // ── 1막 1장. 1950년 6월 25일 밤, 동해 바닷가 마을. 눈을 뜬 첫날
  {id:'g3-01',act:1,no:1,battle:'strait',name:'대한해협 해전',env:{id:'harbor',variant:{time:'night',season:'summer'}},length:'normal',level:1,hpK:.78,dmgK:.55,tokens:5,flares:{every:11},
    greet:[W('무명','녹이 슬었어도 칼은 칼이오.',{delay:.8})],
    waves:[
      {name:'모래밭의 그림자',groups:[{type:'nk_rifle',n:26,form:'line',from:'n'},{type:'nk_rifle',n:14,form:'wedge',from:'nw',delay:3}]},
      {name:'남은 집들',on:seaFight,civ:{n:20,label:'빠져나온 사람',path:[[-10,-18],[-8,-5],[-7,8],[-9,22],[-10,37]],speed:2.1,fear:4.6},groups:[{type:'nk_rifle',n:16,form:'column',from:'w',delay:.6},{type:'nk_rifle',n:16,form:'column',from:'e',delay:2.6},{type:'nk_smg',n:4,form:'line',from:'n',delay:5}],
        squads:[{type:'rok_rifle',n:5,follow:true,at:[-4.5,1.2],dmg:.22}],
        say:[W('마을 어른','뒤쪽 집들에 아직 사람이 남았소!'),W('초소 병사','해안 초소에서 뛰어왔습니다. 곁에서 쏘겠습니다!',{delay:2.2}),W('무명','내 등 뒤로 지나가시오. 뛰지 않아도 되오.',{delay:5})]},
      {name:'언덕길 어귀',groups:[{type:'nk_rifle',n:22,form:'wedge',from:'n'},{type:'nk_rifle',n:14,form:'swarm',from:'ne',delay:2.4},{type:'nk_line',n:5,form:'line',from:'nw',delay:4.5,ai:'line'}],
        say:[W('초소 병사','앞바다의 포성은 백두산함입니다. 큰 배를 쫓고 있습니다!',{delay:1}),W('무명','붉은 줄이 땅에 비치면 그 자리를 비켜야 하는구려.',{delay:5.4})]},
      {name:'앞장선 군관',look:{at:[-19,-82],h:5,dur:2.5,from:[-3,5.5,-47],fov:44,on:seaEnd},groups:[{type:'nk_rifle',n:26,form:'line',from:'n',mix:[['nk_officer',.04],['nk_smg',.14],['nk_rifle',.82]]},{type:'nk_rifle',n:16,form:'wedge',from:'nw',delay:2},{type:'nk_rifle',n:16,form:'wedge',from:'ne',delay:3.6}],
        say:[W('초소 병사','맞았습니다! 바다의 큰 배가 가라앉습니다!',{delay:1.7}),W('무명','저 앞에 선 자가 서면, 나머지도 서오.',{delay:5})],after:[W('무명','…바다의 불도 잦아들었구려.')]},
    ]},
  // ── 1막 2장. 6월 25일~30일, 소양강 다리와 말고개. 사흘을 번 싸움
  {id:'g3-02',act:1,no:2,battle:'chuncheon',name:'춘천·홍천 전투',env:{id:'river_town',variant:{time:'dawn',season:'summer',weather:'cloud'}},length:'boss',level:3,hpK:.86,dmgK:.65,tokens:6,
    squads:[{type:'rok_rifle',n:7,at:[-10,9],dir:Math.PI-.3}],
    waves:[
      {name:'강 건너 논밭',groups:[{type:'nk_rifle',n:28,form:'line',from:'n'},{type:'nk_rifle',n:18,form:'line',from:'nw',delay:2.4},{type:'nk_rifle',n:14,form:'wedge',from:'ne',delay:6}],say:[W('병사','저희가 쏘겠습니다. 앞을 부탁드립니다!')]},
      {name:'포탄을 메고',civ:{n:22,label:'포탄을 나른 사람',path:[[11,37],[9,20],[8,7],[11,-6],[15,-17]],speed:2.2,gap:1.6,fear:4.6},groups:[{type:'nk_rifle',n:16,form:'column',from:'w',delay:1},{type:'nk_rifle',n:18,form:'column',from:'e',delay:2},{type:'nk_line',n:7,form:'line',from:'n',delay:3.4,ai:'line'}],
        say:[W('학생','저희가 포탄을 나를게요. 길을 열어 주세요!'),W('무명','글공부하던 손으로 쇳덩이를 메었구려.',{delay:3.6})]},
      {name:'소양강 둑',on:F=>turn(F,'day',12),shell:{from:'ally',every:2.7,n:2,r:3.3,dmg:2.6,delay:3.2},groups:[{type:'nk_rifle',n:26,form:'line',from:'w'},{type:'nk_rifle',n:20,form:'wedge',from:'n',delay:2.6,mix:[['nk_smg',.3],['nk_rifle',.7]]},{type:'nk_line',n:7,form:'line',from:'ne',delay:4,ai:'line'},{type:'nk_officer',n:1,from:'n',delay:5}],say:[W('포병','방금 날라 주신 포탄입니다. 우리 포가 쏩니다!',{delay:.6}),W('병사','둑을 넘어옵니다. 저 군관이 신호를 보냅니다!',{delay:4}),W('무명','그럼 저 사람의 호각부터 멈춥시다.',{delay:7})]},
      {name:'다리 앞',groups:[{type:'nk_rifle',n:30,form:'column',from:'n',mix:[['nk_smg',.25],['nk_rifle',.75]]},{type:'nk_grenadier',n:5,form:'line',from:'nw',delay:3},{type:'nk_mg',n:2,form:'line',from:'ne',delay:4.5,ai:'line'}],say:[W('무명','다리는 하나요. 하나만 막으면 되오.')]},
      {name:'홍천 말고개',on:F=>turn(F,'dusk',12),groups:[{type:'nk_rifle',n:18,form:'wedge',from:'nw',delay:7,loop:17},{type:'nk_rifle',n:14,form:'wedge',from:'ne',delay:12,loop:19}],boss:{id:'su76',title:'다리 건너편에서 자주포가 포신을 돌립니다.',troops:['nk_rifle','nk_grenadier']},say:[W('병사','고개 아래로 자주포가 올라옵니다!',{delay:2.8})]},
    ],
    leave:{say:[W('병사','옆 전선이 뚫렸답니다. 대열을 지켜 물러나라는 명령입니다.'),W('무명','먼저들 가시오. 뒤는 내가 보리다.',{delay:3})]}},
  // ── 1막 4장. 7월 5일, 비 내리는 고개. 먼 나라에서 온 사람들
  {id:'g3-04',act:1,no:4,battle:'jukmiryeong',name:'오산 죽미령 전투',env:{id:'rain_pass',variant:{time:'day',season:'summer',weather:'rain'}},length:'boss',level:6,hpK:.92,dmgK:.75,tokens:7,weather:{kind:'rain',k:.85},
    squads:[{type:'us_rifle',n:7,at:[-10,10],dir:Math.PI-.3},{type:'us_rifle',n:7,at:[10,9],dir:Math.PI+.3}],
    waves:[
      {name:'고갯길',groups:[{type:'nk_rifle',n:24,form:'column',from:'n'},{type:'nk_rifle',n:16,form:'line',from:'nw',delay:2.6}],say:[W('달구','나리, 신발에 물 들어오는 건 저만 그런 거 아니지요?')]},
      {name:'첫 전차',groups:[{type:'nk_rifle',n:14,form:'wedge',from:'ne',delay:9,loop:16}],boss:{id:'t34',name:'앞선 전차',title:'빗속을 뚫고 전차가 들어옵니다.',hp:.42},say:[W('달구','옵니다. 그 걸어 다니는 쇠집이요!',{delay:2.8}),W('무명','쇠로 지었어도 발은 있구려. 바퀴 띠부터 끊읍시다.',{delay:6.2})]},
      {name:'끝없는 트럭 행렬',groups:[{type:'nk_rifle',n:24,form:'line',from:'n',mix:[['nk_smg',.2],['nk_rifle',.8]]},{type:'nk_rifle',n:18,form:'wedge',from:'nw',delay:2},{type:'nk_rifle',n:18,form:'wedge',from:'ne',delay:3.4},{type:'nk_line',n:8,form:'line',from:'n',delay:5,ai:'line'}],drop:[],say:[W('통신병','전차 뒤로 트럭이 이어집니다. 끝이 안 보입니다.')]},
      {name:'에워싸이다',groups:[{type:'nk_rifle',n:20,form:'swarm',from:'w'},{type:'nk_rifle',n:20,form:'swarm',from:'e',delay:1.2},{type:'nk_mg',n:3,form:'line',from:'n',delay:3,ai:'line'},{type:'nk_officer',n:1,from:'n',delay:4,hp:1.3}],say:[W('무명','옆으로 돌아 나오는구려. 등을 맞대시오.')]},
      {name:'고개를 넘는 쇠집',groups:[{type:'nk_rifle',n:18,form:'column',from:'nw',delay:8,loop:18},{type:'nk_smg',n:10,form:'wedge',from:'ne',delay:14,loop:20}],boss:{id:'t34',troops:['nk_rifle','nk_smg']},say:[W('달구','저건 아까 것보다 더 화가 났습니다!',{delay:2.8})]},
    ],
    leave:{say:[W('달구','탄약이 떨어졌답니다. 빠져나갈 길을 아는 장교가 있대요.'),W('무명','사람이 먼저요. 저 언덕 뒤로 다 지나갈 때까지 섭시다.',{delay:3.4})]}},
  // ── 1막 7장. 8월, 유학산 골짜기의 밤. 지게를 진 사람들과 봉화
  {id:'g3-07',act:1,no:7,battle:'dabudong',name:'다부동 전투',env:{id:'dry_valley',variant:{time:'night',season:'summer'}},length:'boss',level:11,dmgK:.88,flares:{every:8},
    squads:[{type:'rok_rifle',n:8,at:[10,10],dir:Math.PI+.3}],
    waves:[
      {name:'골짜기 어귀',groups:[{type:'nk_rifle',n:26,form:'line',from:'n'},{type:'nk_rifle',n:16,form:'wedge',from:'nw',delay:2.4}],say:[W('무명','대구로 가는 길은 이 골짜기 하나라 했소.')]},
      {name:'지게를 진 사람들',civ:{n:24,type:'porter',label:'산을 오른 지게꾼',path:[[-10,37],[-8,20],[-7,6],[-10,-7],[-15,-19]],speed:2,gap:1.7,fear:4.6},groups:[{type:'nk_rifle',n:18,form:'column',from:'w',delay:1.2,mix:[['nk_smg',.25],['nk_rifle',.75]]},{type:'nk_rifle',n:18,form:'column',from:'e',delay:2.2},{type:'nk_line',n:8,form:'line',from:'n',delay:4,ai:'line'}],
        say:[W('달구','지금 올라갑니다! 주먹밥 식기 전에 닿아야 해요.'),W('무명','식으면 내가 데워 드리리다. 봉화를 피울 참이니.',{delay:3.8})]},
      {name:'주인이 바뀌는 고지',groups:[{type:'nk_rifle',n:26,form:'line',from:'n',mix:[['nk_officer',.04],['nk_smg',.16],['nk_rifle',.8]]},{type:'nk_rifle',n:18,form:'swarm',from:'nw',delay:2},{type:'nk_rifle',n:18,form:'swarm',from:'ne',delay:3},{type:'nk_grenadier',n:6,form:'line',from:'n',delay:5}],squads:[{type:'us_rifle',n:5,at:[-12.5,4],dir:Math.PI-.25,quiet:true,pose:'crouch'}],
        say:[W('레이','저녁입니다. 골짜기 길은 저희가 맡죠.',{nation:'미국',orig:'Evening, fellas.',side:'r',delay:4.4})]},   // 미 제27연대: 골짜기 길을 맡는다
      {name:'골짜기의 전차 소리',groups:[{type:'nk_rifle',n:20,form:'wedge',from:'n',delay:7,loop:17}],boss:{id:'t34',hp:.6,troops:['nk_smg','nk_rifle']},say:[W('병사','길을 따라 전차 한 대가 내려옵니다. 불을 껐습니다.',{delay:2.8})]},
      {name:'한꺼번에',groups:[{type:'nk_rifle',n:30,form:'line',from:'n'},{type:'nk_rifle',n:22,form:'column',from:'nw',delay:1.6},{type:'nk_rifle',n:22,form:'column',from:'ne',delay:2.6},{type:'nk_mg',n:3,form:'line',from:'n',delay:5,ai:'line'},{type:'nk_officer',n:2,form:'line',from:'n',delay:4}],say:[W('서윤','사방에서 와요. 다친 사람은 제 뒤로 보내 주세요!'),W('레이','여러분은 산을, 저희는 길을.',{nation:'미국',side:'r',delay:4.6})]},
      {name:'언덕 뒤의 포대',on:F=>turn(F,'dawn',18),groups:[],boss:{id:'battery',hp:.72,troops:['nk_rifle','nk_grenadier']},say:[W('통신병','포탄이 날아오던 곳을 찾았습니다. 저 언덕 뒤입니다.',{delay:2.8})],after:[W('달구','…조용합니다. 나리, 골짜기가 조용해졌습니다.')]},
    ]},
  // ── 3막. 1950년 11월 27일 밤부터, 얼어붙은 호수. 사방에서 나팔 소리
  {id:'g3-18',act:3,no:2,battle:'jangjin',name:'장진호 전투',env:{id:'frozen_lake',variant:{time:'night',season:'winter',weather:'blizzard'}},length:'normal',level:28,tokens:9,weather:{kind:'blizzard',k:.8},flares:{every:9},
    squads:[{type:'us_rifle',n:7,at:[-10,10],dir:Math.PI-.3},{type:'us_rifle',n:7,at:[11,11],dir:Math.PI+.3}],allies:[{actor:'thomas',nation:'영국',greet:'영국 해병 토머스다. 길이 하나뿐이라더군. 같이 뚫지.'}],
    waves:[
      {name:'눈밭이 움직인다',groups:[{type:'pva_rifle',n:30,form:'line',from:'n'},{type:'pva_rifle',n:20,form:'line',from:'nw',delay:2}],say:[W('무선','어느 쪽을 봐도 앞입니다.')]},
      {name:'나팔 소리',groups:[{type:'pva_rifle',n:24,form:'column',from:'w',delay:.6},{type:'pva_rifle',n:24,form:'column',from:'e',delay:1.4},{type:'pva_bugler',n:1,from:'n',delay:2.5},{type:'pva_grenadier',n:7,form:'line',from:'n',delay:3.4}],say:[W('바우','나팔입니다! 순덕아, 제발 얼지 마라.')]},
      {name:'하늘에서 온 짐',drop:[{at:[4,8],delay:3,label:'하늘에서 온 탄약'},{at:[-6,3],delay:7,label:'하늘에서 온 탄약'}],groups:[{type:'pva_rifle',n:26,form:'wedge',from:'n',mix:[['pva_smg',.3],['pva_rifle',.7]]},{type:'pva_rifle',n:20,form:'swarm',from:'nw',delay:2.4},{type:'pva_line',n:8,form:'line',from:'ne',delay:4,ai:'line'}],say:[W('무선','수송기입니다. 짐이 떨어집니다. 줍는 대로 기운이 납니다.')]},
      {name:'인해 돌격',time:34,timeLabel:'날이 밝을 때까지',groups:[{type:'pva_rifle',n:26,form:'line',from:'n',loop:9},{type:'pva_rifle',n:18,form:'line',from:'nw',delay:3,loop:10},{type:'pva_rifle',n:18,form:'line',from:'ne',delay:5,loop:10},{type:'pva_bugler',n:1,from:'n',delay:6},{type:'pva_smg',n:8,form:'line',from:'n',delay:8,loop:13}],say:[W('서윤','해가 뜰 때까지만요. 해가 뜨면 비행기가 와요!')]},
      {name:'남쪽 고갯길을 연다',on:F=>{ turn(F,'dawn',10,'snow'); F.fx.weather?.('snow',.4) },air:{kind:'strafe',every:9,first:6},groups:[{type:'pva_rifle',n:30,form:'column',from:'n',mix:[['pva_officer',.035],['pva_smg',.2],['pva_rifle',.765]]},{type:'pva_rifle',n:20,form:'wedge',from:'nw',delay:1.6},{type:'pva_rifle',n:20,form:'wedge',from:'ne',delay:2.6},{type:'pva_grenadier',n:8,form:'line',from:'n',delay:4},{type:'pva_rifle',n:12,form:'swarm',from:'w',delay:15}],civ:{n:22,label:'함께 걸은 사람',path:[[11,-20],[8,-7],[7,7],[9,21],[10,37]],speed:1.8,fear:4.6},say:[W('무명','길이 열리면 다친 이부터 보내시오. 내가 맨 뒤요.'),W('서윤','해가 떴어요. 비행기예요, 우리 비행기!',{delay:4.6}),W('디미트리스','칼리메라. 수송기입니다. 몇 분이나 타시죠?',{nation:'그리스',orig:'Καλημέρα.',side:'r',delay:10}),W('디미트리스','자리가 없으면 짐을 내리겠습니다.',{nation:'그리스',side:'r',delay:15})]},
    ],
    leave:{type:'pva_rifle',say:[W('바우','길이 열렸습니다. 부상병 트럭부터 내려보냅니다!'),W('무명','앞사람 등만 보고 걸으시오. 뒤는 돌아보지 말고.',{delay:3})]}},
  // ── 3막. 1951년 2월 13일~15일, 둥글게 등을 맞댄 마을
  {id:'g3-23',act:3,no:7,battle:'jipyeongri',name:'지평리 전투',env:{id:'snow_village',variant:{time:'night',season:'winter',weather:'snow'}},length:'boss',level:36,tokens:9,hold:true,weather:{kind:'snow',k:.45},flares:{every:8},
    squads:[{type:'us_rifle',n:7,at:[-11,13],dir:Math.PI-.7},{type:'us_rifle',n:7,at:[11,13],dir:Math.PI+.7}],allies:[{actor:'marcel',nation:'프랑스',greet:'사이렌은 내가 맡지. 저쪽 나팔보다 크게 돌리겠다.'}],
    waves:[
      {name:'밤 열 시',groups:[{type:'pva_rifle',n:26,form:'line',from:'n'},{type:'pva_rifle',n:18,form:'column',from:'e',delay:2},{type:'pva_rifle',n:18,form:'column',from:'w',delay:3}],say:[W('무선','나팔과 호각입니다. 사방에서 옵니다.')]},
      {name:'철길 쪽',groups:[{type:'pva_rifle',n:26,form:'wedge',from:'nw',mix:[['pva_smg',.25],['pva_rifle',.75]]},{type:'pva_rifle',n:20,form:'swarm',from:'sw',delay:2},{type:'pva_grenadier',n:8,form:'line',from:'n',delay:3.5},{type:'pva_bugler',n:1,from:'n',delay:4}],say:[W('마르셀','시끄러운 쪽이 이긴다. 돌격!')]},
      {name:'눈밭에 내린 낙하산',drop:[{at:[0,12],delay:2.4,label:'탄약 상자'},{at:[-7,6],delay:5.5,label:'탄약 상자'},{at:[7,5],delay:8,label:'탄약 상자'}],groups:[{type:'pva_rifle',n:24,form:'line',from:'ne'},{type:'pva_rifle',n:24,form:'line',from:'nw',delay:2},{type:'pva_line',n:9,form:'line',from:'n',delay:4,ai:'line'}],say:[W('달구','하늘에서 밥이 내려오네요. 아, 탄약입니까?')]},
      {name:'가장 어두운 때',time:38,timeLabel:'날이 밝을 때까지',groups:[{type:'pva_rifle',n:26,form:'line',from:'n',loop:9},{type:'pva_rifle',n:18,form:'swarm',from:'e',delay:2,loop:10},{type:'pva_rifle',n:18,form:'swarm',from:'w',delay:4,loop:10},{type:'pva_officer',n:1,from:'n',delay:7,loop:16},{type:'pva_smg',n:8,form:'line',from:'nw',delay:9,loop:14}],say:[W('무명','달이 졌구려. 등을 떼지 마시오. 둥글게, 둥글게.')]},
      {name:'앞줄에서 걸어 나온 사람',on:F=>turn(F,'dawn',16,'snow'),groups:[{type:'pva_rifle',n:16,form:'line',from:'nw',delay:16,loop:22},{type:'pva_rifle',n:16,form:'line',from:'ne',delay:18,loop:22}],boss:{id:'captain',troops:['pva_rifle','pva_smg']},say:[W('돌격대장','물러설 길은 나도 없다. 칼을 든 자끼리 끝내자.',{side:'r',delay:2.6}),W('무명','좋소. 다른 이들은 건드리지 맙시다.',{delay:5.4})],after:[W('마르셀','남쪽 길에 불빛이다. 우리 전차야!')]},
    ]},
  // ── 4막. 1952년 10월, 395고지. 열흘 동안 열두 번
  {id:'g3-36',act:4,no:3,battle:'baekma',name:'백마고지 전투',env:{id:'burnt_ridge',variant:{time:'night',season:'autumn'}},length:'normal',level:57,tokens:10,weather:{kind:'ember',k:.4},flares:{every:7},
    squads:[{type:'rok_rifle',n:8,at:[-10,10],dir:Math.PI-.3},{type:'rok_rifle',n:8,at:[10,10],dir:Math.PI+.3}],
    waves:[
      {name:'첫날 밤',groups:[{type:'pvas_rifle',n:28,form:'line',from:'n'},{type:'pvas_rifle',n:20,form:'line',from:'nw',delay:1.6},{type:'pvas_line',n:8,form:'line',from:'ne',delay:3,ai:'line'}],say:[W('달구','산이 통째로 울립니다. 제 배 속은 아니고요.')]},
      {name:'낮아진 봉우리',shell:{from:'enemy',every:2.6,n:3,r:2.9},groups:[{type:'pvas_rifle',n:26,form:'wedge',from:'nw'},{type:'pvas_rifle',n:24,form:'wedge',from:'ne',delay:2},{type:'pvas_grenadier',n:8,form:'line',from:'n',delay:4}],say:[W('무선','포격입니다. 붉은 원을 피하십시오!')]},
      {name:'빼앗긴 꼭대기',groups:[{type:'pvas_rifle',n:18,form:'column',from:'nw',delay:8,loop:16},{type:'pvas_rifle',n:18,form:'column',from:'ne',delay:13,loop:18}],boss:{id:'bunker',hp:.8,troops:['pvas_rifle','pvas_grenadier']},say:[W('무선','꼭대기 토치카가 넘어갔습니다. 다시 올라가야 합니다.',{delay:2.8})]},
      {name:'우리 포가 답한다',shell:{from:'ally',every:2.2,n:2,r:3.3,dmg:3},groups:[{type:'pvas_rifle',n:30,form:'line',from:'n',mix:[['pva_smg',.0],['pvas_rifle',1]]},{type:'pvas_rifle',n:22,form:'swarm',from:'w',delay:1.6},{type:'pvas_rifle',n:22,form:'swarm',from:'e',delay:2.6}],say:[W('무선','좌표 보냈습니다. 이제 저희 차례입니다.'),W('브루스','포는 준비됐습니다. 불러만 주세요.',{nation:'미국',orig:'Guns are ready.',side:'r',delay:4.4})]},
      {name:'밀물',time:40,timeLabel:'능선을 지킨다',shell:{from:'enemy',every:3.4,n:2,r:2.8},groups:[{type:'pvas_rifle',n:28,form:'line',from:'n',loop:8.5},{type:'pvas_rifle',n:20,form:'line',from:'nw',delay:2.4,loop:9.5},{type:'pvas_rifle',n:20,form:'line',from:'ne',delay:4.6,loop:9.5},{type:'pvas_grenadier',n:6,form:'line',from:'n',delay:8,loop:14}],say:[W('무명','물길을 내겠소. 양옆을 맡아 주시오.'),W('앙드레','봉수아르. 화살머리는 저희가 지키겠습니다.',{nation:'프랑스',orig:'Bonsoir.',side:'r',delay:9}),W('앙드레','쿠라주. 힘내요. 우리도 버팁니다.',{nation:'프랑스',orig:'Courage.',side:'r',delay:16})]},
      {name:'일곱 번째 주인',on:F=>turn(F,'dawn',16),groups:[{type:'pvas_rifle',n:34,form:'line',from:'n',mix:[['pva_officer',.0],['pvas_rifle',1]]},{type:'pvas_rifle',n:26,form:'column',from:'nw',delay:1.4},{type:'pvas_rifle',n:26,form:'column',from:'ne',delay:2.4},{type:'pvas_line',n:10,form:'line',from:'n',delay:5,ai:'line'}],say:[W('하늘','이번이 마지막이래요. 정말로요!')],after:[W('무선','능선에 우리 깃발이 섰습니다.')]},
    ]},
  // ── 4막 끝. 1953년 7월 27일 저녁부터 밤 열 시. 적은 없다. 조용한 전선을 걷는다
  {id:'g3-45',act:4,no:12,battle:'armistice',name:'정전',env:{id:'quiet_dawn',variant:{time:'dusk',season:'summer'}},length:'event',level:72,quiet:true,waves:[],
    squads:[{type:'rok_rifle',n:6,at:[-7.5,11],dir:Math.PI-.25,quiet:true,pose:'crouch'},{type:'us_rifle',n:5,at:[8.5,3],dir:Math.PI+.3,quiet:true,pose:'crouch'},{type:'rok_rifle',n:6,at:[-7,-8],dir:Math.PI-.3,quiet:true,pose:'crouch'},{type:'rok_rifle',n:6,at:[7,-14],dir:Math.PI+.2,quiet:true,pose:'crouch'}],
    walk:[
      {at:[-3,14],say:[W('무선','밤 열 시까지 두 시간 남았습니다.')],wait:3.4},
      {at:[-5,10],say:[W('병사','시계가 고장 난 것 같습니다. 아까부터 안 갑니다.'),W('무명','가고 있소. 다들 보고 있어서 그렇소.',{delay:3})],wait:6.4},
      {at:[6,3],say:[W('서윤','오늘은 붕대를 한 번도 안 풀었어요. 이런 날도 있네요.')],wait:4},
      {at:[-4,-6],say:[W('달구','나리, 이 산에 지게 지고 몇 번 올랐는지 세다가 말았습니다.'),W('무명','내려갈 때는 빈 지게로 갑시다.',{delay:3.4})],wait:7},
      {at:[0,-11],cue:['silence'],say:[W('무선','열 시입니다.')],wait:4.5},
      {at:[0,-12],cue:['standup','music:armistice'],say:[W('','아무도 총을 쏘지 않습니다. 참호에서 한 사람씩 일어섭니다.',{delay:.8,dur:5})],wait:9},
    ]},
];
