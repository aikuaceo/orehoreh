// 소총 세 자루, 정비·훈련, 지원반의 수치. 뽑기는 없다. 임무로 받은 보급품으로만 오른다.
// 수치는 엔진의 weapons.js 가 단계(0~5)를 받아 실제 탄도에 쓴다. 여기의 글은 화면 설명이다.

export const RIFLES = [
  { id:'m1903a4', name:'M1903A4', full:'M1903A4 저격소총', scope:'2.5배 조준경', mag:5, action:'노리쇠를 당겨 한 발씩', unlock:null,
    note:'조준경이 약실 위를 가려 탄을 한 발씩 밀어 넣습니다. 느리지만 첫 발이 가장 믿음직합니다.', stat:{정확:4,빠르기:2,거리:3} },
  { id:'m1c', name:'M1C 개런드', full:'M1C 개런드 저격소총', scope:'2.5배 조준경', mag:8, action:'방아쇠만 당겨 여덟 발', unlock:'seoul',
    note:'클립을 위로 넣어야 해서 조준경을 왼쪽으로 비켜 달았습니다. 마지막 탄이 나가면 클립이 맑은 소리를 내며 튀어 오릅니다.', stat:{정확:3,빠르기:5,거리:3} },
  { id:'unertl', name:'M1903A1 유너틀', full:'M1903A1 유너틀 조준경', scope:'8배 조준경', mag:5, action:'노리쇠를 당겨 한 발씩', unlock:'dosolsan',
    note:'해병대가 쓰던 긴 조준경입니다. 총이 반동으로 물러나도 조준경은 제자리에 남았다가 손으로 당겨 되돌립니다.', stat:{정확:5,빠르기:1,거리:5} },
];

const C = [70,120,190,280,390];
export const SKILLS = [
  { id:'zero', group:'정비', name:'영점', icon:'target', cost:C, text:'총열과 조준경의 물림을 바로잡아 탄이 모이게 합니다.', eff:l=>`탄 퍼짐 ${l?'-'+l*10+'%':'그대로'}` },
  { id:'recoil', group:'정비', name:'반동', icon:'rifle', cost:C, text:'개머리판을 어깨에 맞추고 멜빵을 고쳐 매어 쏠 때 총이 덜 튑니다.', eff:l=>`총이 튀는 정도 ${l?'-'+l*7+'%':'그대로'}` },
  { id:'load', group:'정비', name:'장전', icon:'reload', cost:C, text:'노리쇠를 닦고 기름칠해 장전 손놀림이 부드러워집니다.', eff:l=>`장전 시간 ${l?'-'+l*8+'%':'그대로'}` },
  { id:'breath', group:'훈련', name:'호흡', icon:'breath', cost:C, text:'숨을 고르는 훈련입니다. 조준선이 더 오래 가만히 머뭅니다.', eff:l=>`숨 참기 ${(3+l*.5).toFixed(1)}초` },
  { id:'ballistics', group:'훈련', name:'탄도 지식', icon:'range', cost:C, text:'거리와 바람을 보고 탄이 닿을 곳을 짐작합니다.', eff:l=>['거리와 바람만 읽음','올려 쏠 눈금을 읽음','바람에 밀릴 눈금도 읽음','탄이 닿을 곳이 보임','탄이 닿는 시간을 읽음','움직이는 표적의 앞을 짚음'][l] },
];

export const SUPPORTS = [
  { id:'smoke', name:'연막', full:'연막탄 투척조', icon:'smoke', unlock:'chuncheon', cost:[90,160,250], text:'지킬 사람들 앞에 연막을 쳐 적의 눈을 가립니다.', up:l=>({more:Math.ceil(l/2),cut:l*.1}), eff:l=>l?`+${Math.ceil(l/2)}번, 대기 -${l*10}%`:'주어진 만큼' },
  { id:'flare', name:'조명탄', full:'조명탄 신호조', icon:'flare', unlock:'haman', cost:[90,160,250], text:'밤하늘에 낙하산 조명탄을 띄워 골짜기를 밝힙니다.', up:l=>({more:l,cut:l*.08}), eff:l=>l?`+${l}발, 대기 -${l*8}%`:'주어진 만큼' },
  { id:'mortar', name:'박격포', full:'60mm 박격포반', icon:'mortar', unlock:'dabudong', cost:[120,210,330], text:'겨눈 곳에 박격포탄을 이어서 떨어뜨립니다.', up:l=>({more:0,cut:l*.08}), eff:l=>l?`${4+l}발씩, 대기 -${l*8}%`:'4발씩' },
];
export const SUPPORT_NAME = { smoke:'연막', flare:'조명탄', mortar:'박격포', artillery:'포병 지원', air:'항공 지원' };
// 임무에 주어진 지원에 우리 지원반의 단련을 더한다: 부르는 횟수와 대기 시간은 여기서, 박격포탄 수는 엔진이 level 로.
export const supportsFor = (list, levels={}) => (list||[]).map(x=>{ const o=typeof x==='string'?{id:x}:x, l=levels[o.id]|0, u=SUPPORTS.find(s=>s.id===o.id)?.up?.(l)||{}; return {...o, level:l, left:(o.left??1)+(u.more||0), cd:Math.round((o.cd??18)*(1-(u.cut||0)))} });
export const rifleById = id => RIFLES.find(r=>r.id===id) || RIFLES[0];
export const skillById = id => SKILLS.find(r=>r.id===id);
export const supportById = id => SUPPORTS.find(r=>r.id===id);

// 보급품: 처음 이기면 온전히, 다시 하면 조금. 별과 지켜 낸 사람에 따라 더 받는다.
export function reward(r, first){ if(!r.win) return 20; const base=90+(r.stars||0)*35+Math.min(80,Math.round((r.saved||0)*1.5)); return Math.round((first?base:base*.35)/5)*5 }

// 돌아온 마을: 열두 구역. need = 이긴 임무 수, cost = [복구, 온기]
export const BLOCKS = [
  { id:'well',    name:'우물',       need:1,  cost:[60,90],   a:'무너진 돌과 재에 덮인 우물', b:'맑은 물이 다시 고임', c:'아침마다 두레박 소리가 남' },
  { id:'homes1',  name:'초가 골목',  need:2,  cost:[90,120],  a:'지붕이 타 버린 집 세 채',    b:'새 이엉을 얹은 초가집', c:'굴뚝마다 저녁밥 짓는 연기' },
  { id:'market',  name:'장터',       need:4,  cost:[120,150], a:'뒤집힌 좌판과 빈 터',         b:'차일을 치고 다시 연 장',  c:'닷새마다 사람들로 붐빔' },
  { id:'clinic',  name:'진료소',     need:6,  cost:[140,160], a:'벽만 남은 약방',              b:'아름 중위가 돕는 진료소', c:'밤에도 불이 켜져 있음' },
  { id:'school',  name:'학교',       need:8,  cost:[170,200], a:'천장이 내려앉은 교실',         b:'칠판과 풍금이 돌아옴',    c:'운동장에 아이들 목소리' },
  { id:'homes2',  name:'기와집 마당', need:10, cost:[170,190], a:'기왓장이 쏟아진 안채',         b:'기와를 다시 이은 집',     c:'장독대에 장이 익어 감' },
  { id:'mill',    name:'방앗간',     need:12, cost:[190,210], a:'멈춘 바퀴와 쓰러진 벽',        b:'물레바퀴가 다시 돎',      c:'햅쌀 찧는 소리' },
  { id:'bridge',  name:'돌다리',     need:14, cost:[200,220], a:'가운데가 끊어진 다리',         b:'다시 이은 돌다리',        c:'다리 밑 빨래터에 웃음소리' },
  { id:'smith',   name:'대장간',     need:17, cost:[210,230], a:'식어 버린 화덕',              b:'망치 소리가 돌아옴',      c:'철모를 두들겨 냄비를 만듦' },
  { id:'station', name:'정거장',     need:20, cost:[240,260], a:'지붕이 날아간 작은 역',        b:'기적이 다시 울림',        c:'돌아온 사람들이 내림' },
  { id:'tree',    name:'느티나무',   need:24, cost:[240,260], a:'불에 그을린 큰 나무',          b:'새잎이 돋음',            c:'평상에 모여 앉은 저녁' },
  { id:'bell',    name:'종탑 언덕',  need:28, cost:[280,300], a:'종이 떨어진 탑',              b:'종을 다시 매닮',          c:'해 질 녘 종소리' },
];
