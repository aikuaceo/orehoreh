// 방어선 — 병종·무기·상성 자료. 시뮬레이션과 화면(UI)이 함께 읽는다. DOM 을 쓰지 않는다.
// 거리는 월드 px(타일 32px), 시간은 초, 속도는 px/s, 각도는 라디안.

// PACE: 보병이 입는 피해 전체에 곱하는 값. 작을수록 싸움이 오래 간다(맞붙음이 길어진다). SHOW: 화면에 보이는 체력·피해 숫자의 배수.
export const PACE = .38, SHOW = 10;
// 적 보병은 오래 버티되 한 대는 덜 아프다. 화면에 늘 스물다섯 안팎이 맞붙어 있게 하려는 값(차량에는 쓰지 않는다).
export const FOE = {hp: 1.9, dmg: .5};
// 자세(우리 군): 막기는 덜 다치지만 덜 아프게 때린다. 치기는 세게 때리지만 그대로 맞는다. 적이 달려들 때 막고, 숨이 찼을 때 치는 것이 가장 좋다.
//   take 받는 피해, melee 찌르는 피해, fire 쏘는 피해. SPENT: 숨이 다 빠진 상대에게 총검 피해가 더 드는 몫
export const STANCE = {defend: {take: .56, melee: .8, fire: .9, guard: .42}, attack: {take: 1, melee: 1.12, fire: 1}}, SPENT = 1, RUSHED = 1.4;   // RUSHED: 달려드는 적을 막지 않고 맞받을 때 더 다치는 몫
// 적 물결의 박자: 모이는 거리(px), 달려드는 힘이 이어지는 시간(초), 물러나 다시 모이는 거리
// 지키는 적(고지·갑판·진지)의 박자: 호각에 맞춰 5초 동안 한꺼번에 쏘고, 8초 동안 장전하느라 뜸하다. cd = 다음 발까지의 시간에 곱하는 값, open = 뜸할 때 공격 모드로 쏘면 더 아픈 정도
export const SALVO = {on: 5, off: 8, cdOn: .52, cdOff: 2.1, open: 1.3, reach: 345, least: 9};
export const AUTO = {order: 2.8, skill: 4};   // 자동은 한 박자 늦다: 소대 명령 사이(초), 다 찬 지휘관 기술을 쓰기까지(초)
export const TIMED = {rush: 2.6, spent: 3.2, last: 5, guard: .6, hit: 1.4, own: 6, all: 2};   // 제때 누르기: 신호 뒤 이 초 안에 누르면 last 초 동안 피해가 guard 배로 줄거나(방어) 때리는 힘이 hit 배가 된다(공격). 기술 기다림도 그 소대 지휘관은 own 초, 다른 지휘관은 all 초 줄어든다
export const STAND = {from: .62, to: .24, most: .34, cry: .5, room: .2};   // 마지막 버티기: 남은 사람이 from 아래로 줄면 받는 피해가 줄기 시작해 to 에서 most 만큼 준다
export const RHYTHM = {steam: .055, gather: 235, wait: 5.4, least: 3.2, rush: 5.6, press: 10.5, ebb: 165};   // least: 다 모여도 이만큼은 숨을 고른다(포탄을 떨어뜨릴 틈)   // press: 이만큼 밀어붙인 뒤에야 물러난다. rush 와 press 사이가 우리가 되받아칠 틈이다

// ── 무기 ───────────────────────────────────────────────
// kind: gun(탄) · mortar(곡사) · rocket(로켓) · cannon(포) · nade(투척) · none
// burst 발을 gap 간격으로 쏘고 pause 쉰다. mag 발을 쓰면 reload. spread = 흩어짐(라디안, 표준편차), supp = 한 발이 주는 제압
export const WEAPONS = {
  m1:      {name:'M1 소총',        kind:'gun', dmg:8, burst:1, gap:0,    pause:.90, mag:8,  reload:1.8, range:195, spread:.065, vel:980,  supp:.07, sfx:'rifle',       fx:'muzzle_s', ping:true},
  carbine: {name:'M1 카빈',        kind:'gun', dmg:5.5, burst:1, gap:0,    pause:.55, mag:15, reload:1.7, range:165, spread:.081, vel:900,  supp:.05, sfx:'carbine',     fx:'muzzle_s'},
  bar:     {name:'M1918 자동소총', kind:'gun', dmg:5.5, burst:3, gap:.10,  pause:.85, mag:21, reload:2.2, range:210, spread:.075, vel:980,  supp:.10, sfx:'mg',          fx:'muzzle_m'},
  m1919:   {name:'M1919 기관총',   kind:'gun', dmg:5.5, burst:7, gap:.075, pause:.85, mag:84, reload:3.4, range:265, spread:.075, vel:1020, supp:.15, sfx:'mg',          fx:'muzzle_m', setup:.9, still:true},
  m3:      {name:'M3 기관단총',    kind:'gun', dmg:4,  burst:4, gap:.085, pause:.50, mag:28, reload:1.7, range:112, spread:.111, vel:760,  supp:.06, sfx:'smg',         fx:'muzzle_s'},
  m1c:     {name:'M1C 저격소총',   kind:'gun', dmg:46, burst:1, gap:0,    pause:2.6, mag:8,  reload:2.2, range:340, spread:.012, vel:1250, supp:.20, sfx:'rifle_bolt',  fx:'muzzle_s', aim:.7},
  m2mortar:{name:'60mm 박격포',    kind:'mortar', dmg:38, r:48, imp:330, pause:4.4, mag:99, reload:0, range:440, min:115, scatter:22, flight:1.55, supp:.5, sfx:'mortar_launch', fx:'muzzle_l', setup:1.1, still:true, boom:'m'},
  bazooka: {name:'3.5인치 로켓포', kind:'rocket', dmg:250, splash:38, r:34, imp:260, pause:5.2, mag:99, reload:0, range:225, min:26, spread:.028, vel:430, supp:.4, sfx:'rocket', fx:'muzzle_l', setup:.55, boom:'m'},
  bazooka2:{name:'2.36인치 로켓포',kind:'rocket', dmg:150, splash:34, r:32, imp:230, pause:4.8, mag:99, reload:0, range:205, min:26, spread:.032, vel:400, supp:.35, sfx:'rocket', fx:'muzzle_l', setup:.55, boom:'m'},
  rr57:    {name:'57mm 무반동총',  kind:'rocket', dmg:210, splash:36, r:34, imp:250, pause:5.0, mag:99, reload:0, range:260, min:26, spread:.020, vel:560, supp:.4, sfx:'rocket', fx:'muzzle_l', setup:.8, boom:'m'},
  pistol:  {name:'권총',           kind:'gun', dmg:4.5,  burst:1, gap:0,    pause:.55, mag:7,  reload:1.6, range:120, spread:.098, vel:760,  supp:.03, sfx:'pistol',      fx:'muzzle_s'},
  // 북한군
  mosin:   {name:'모신나강 소총',  kind:'gun', dmg:8.5, burst:1, gap:0,    pause:1.30,mag:5,  reload:1.9, range:190, spread:.070, vel:980,  supp:.07, sfx:'rifle_enemy', fx:'muzzle_s'},
  ppsh:    {name:'기관단총(따발총)',kind:'gun', dmg:3.4,  burst:6, gap:.065, pause:.62, mag:48, reload:2.2, range:112, spread:.120, vel:760,  supp:.06, sfx:'smg',         fx:'muzzle_s'},
  dp:      {name:'경기관총',       kind:'gun', dmg:5,  burst:6, gap:.085, pause:1.0, mag:48, reload:3.2, range:255, spread:.081, vel:1000, supp:.14, sfx:'mg',          fx:'muzzle_m', setup:.9, still:true},
  mortar82:{name:'82mm 박격포',    kind:'mortar', dmg:35, r:50, imp:330, pause:5.6, mag:99, reload:0, range:460, min:125, scatter:30, flight:1.7, supp:.5, sfx:'mortar_launch', fx:'muzzle_l', setup:1.2, still:true, boom:'m'},
  ptrd:    {name:'대전차총',       kind:'gun', dmg:30, burst:1, gap:0,    pause:2.6, mag:1,  reload:.9,  range:285, spread:.022, vel:1300, supp:.16, sfx:'rifle_bolt',  fx:'muzzle_m', ap:95, setup:.6, still:true},
  tt:      {name:'권총',           kind:'gun', dmg:4.5,  burst:1, gap:0,    pause:.60, mag:8,  reload:1.6, range:120, spread:.104, vel:760,  supp:.03, sfx:'pistol',      fx:'muzzle_s'},
  // 중공군 (여러 나라 소총을 섞어 씀)
  mixrifle:{name:'소총',           kind:'gun', dmg:7.6, burst:1, gap:0,    pause:1.25,mag:5,  reload:1.9, range:180, spread:.075, vel:960,  supp:.06, sfx:'rifle_enemy', fx:'muzzle_s'},
  mixsmg:  {name:'기관단총',       kind:'gun', dmg:3.4,  burst:5, gap:.075, pause:.62, mag:40, reload:2.1, range:110, spread:.120, vel:760,  supp:.06, sfx:'smg',         fx:'muzzle_s'},
  stick:   {name:'방망이 수류탄',  kind:'nade', dmg:29, r:40, imp:300, pause:4.6, mag:99, reload:0, range:104, min:24, scatter:14, supp:.35, sfx:'grenade_pin', boom:'s'},
  // 포·차재
  gun76:   {name:'76mm 포',        kind:'cannon', dmg:300, splash:46, r:46, imp:380, pause:4.6, range:330, min:30, spread:.018, vel:820, supp:.6, sfx:'tank_gun', fx:'muzzle_l', boom:'m'},
  gun76w:  {name:'76mm 전차포',    kind:'cannon', dmg:360, splash:50, r:48, imp:400, pause:4.8, range:350, min:30, spread:.016, vel:900, supp:.6, sfx:'tank_gun', fx:'muzzle_l', boom:'m'},
  gun90:   {name:'90mm 전차포',    kind:'cannon', dmg:460, splash:56, r:52, imp:440, pause:5.4, range:370, min:30, spread:.015, vel:950, supp:.6, sfx:'tank_gun', fx:'muzzle_l', boom:'l'},
  gun75:   {name:'75mm 전차포',    kind:'cannon', dmg:270, splash:46, r:44, imp:360, pause:4.4, range:330, min:30, spread:.018, vel:820, supp:.55, sfx:'tank_gun', fx:'muzzle_l', boom:'m'},
  gun85:   {name:'85mm 전차포',    kind:'cannon', dmg:300, splash:46, r:46, imp:380, pause:6.2, range:330, min:30, spread:.020, vel:850, supp:.6, sfx:'tank_gun', fx:'muzzle_l', boom:'m'},
  zis76:   {name:'76mm 자주포',    kind:'cannon', dmg:260, splash:44, r:46, imp:360, pause:5.6, range:350, min:30, spread:.020, vel:840, supp:.6, sfx:'tank_gun', fx:'muzzle_l', boom:'m'},
  nav3in:  {name:'3인치 함포탄',   kind:'cannon', dmg:200, splash:40, r:46, imp:380, pause:4.2, range:520, min:30, spread:.026, vel:900, supp:.6, sfx:'tank_gun', fx:'muzzle_l', boom:'m'},
  gun57:   {name:'57mm 대전차포',  kind:'cannon', dmg:240, splash:30, r:30, imp:240, pause:3.6, range:360, min:30, spread:.012, vel:980, supp:.5, sfx:'tank_gun', fx:'muzzle_l', boom:'s'},
  how105:  {name:'105mm 곡사포',   kind:'cannon', dmg:320, splash:68, r:66, imp:460, pause:6.4, range:420, min:60, spread:.020, vel:760, supp:.7, sfx:'tank_gun', fx:'muzzle_l', boom:'l'},
  coax:    {name:'차재 기관총',    kind:'gun', dmg:5.5,  burst:6, gap:.085, pause:1.2, mag:240,reload:4.0, range:215, spread:.091, vel:1000, supp:.13, sfx:'mg',          fx:'muzzle_m'},
  quad50:  {name:'4연장 기관총',   kind:'gun', dmg:10, burst:14,gap:.045, pause:1.0, mag:200,reload:4.0, range:300, spread:.065, vel:1100, supp:.24, sfx:'mg50',        fx:'muzzle_l'},
};

// ── 근접 ── dmg 한 번, cd 간격, push 밀어내기(운동량)
export const MELEE = {
  bayonet:{dmg:17, cd:.95, reach:12, push:95},
  butt:   {dmg:10.5, cd:1.0, reach:9,  push:80},
  shovel: {dmg:13, cd:1.0, reach:9,  push:85},
  smgbutt:{dmg:11.5, cd:.85, reach:9,  push:85},
  fists:  {dmg:6,  cd:1.1, reach:8,  push:70},
};

// ── 병종 ── r 몸 반지름, mass 질량(밀림에 버티는 힘), walk/run 속도, cls 상성 분류
// role: line(전열) · fire(기관총처럼 자리 잡고 쏨) · rear(뒤) · hunt(전차 사냥) · care(의무) · work(공병) · dash(돌격) · mark(저격) · lead(지휘)
export const TYPES = {
  // 우리 병종 (UI 순서대로)
  rifle:   {name:'소총병',     side:0, cls:'inf',    role:'line', art:'rok_rifle',    hp:100, r:8,   mass:1.0, walk:46, run:80, w:'m1',      melee:'bayonet', nades:1, skill:'grenade',  desc:'부대의 뼈대. 고르게 싸우고 수류탄을 던진다.', strong:['at','scout'], weak:['mg','tank']},
  bar:     {name:'자동소총병', side:0, cls:'auto',   role:'line', art:'rok_bar',      hp:105, r:8,   mass:1.1, walk:44, run:74, w:'bar',     melee:'butt',    skill:'focus',    desc:'짧게 끊어 쏘는 연속 사격. 몰려드는 적을 늦춘다.', strong:['scout','inf'], weak:['mortar']},
  mg:      {name:'기관총병',   side:0, cls:'mg',     role:'fire', art:'rok_mg',       hp:100, r:8.5, mass:1.5, walk:34, run:56, w:'m1919',   melee:'butt',    skill:'suppress', desc:'자리를 잡으면 밀집한 적을 쓸어 낸다. 움직이면 쏘지 못한다.', strong:['inf','scout'], weak:['mortar','sniper','tank']},
  mortar:  {name:'박격포병',   side:0, cls:'mortar', role:'rear', art:'rok_mortar',   hp:85,  r:8.5, mass:1.4, walk:34, run:58, w:'m2mortar',w2:'pistol', melee:'fists', skill:'salvo', desc:'언덕 너머로 포탄을 떨어뜨린다. 가까운 적에게는 약하다.', strong:['mg','emp','mortar'], weak:['scout']},
  at:      {name:'대전차병',   side:0, cls:'at',     role:'hunt', art:'rok_at',       hp:100, r:8,   mass:1.2, walk:42, run:70, w:'bazooka', w2:'carbine', melee:'butt', skill:'rocket', desc:'로켓포로 전차를 노린다. 옆과 뒤를 맞히면 크게 상한다.', strong:['tank','emp'], weak:['inf','scout']},
  engineer:{name:'공병',       side:0, cls:'eng',    role:'work', art:'rok_engineer', hp:110, r:8,   mass:1.1, walk:44, run:74, w:'carbine', melee:'shovel',  skill:'mine',     desc:'모래주머니와 철조망을 고치고 지뢰를 묻는다.', strong:['tank','emp'], weak:['mg']},
  medic:   {name:'의무병',     side:0, cls:'med',    role:'care', art:'rok_medic',    hp:95,  r:7.5, mass:.95, walk:50, run:86, w:null,      melee:'fists',   skill:'stim',     desc:'다친 전우에게 달려가 치료하고, 쓰러진 사람을 끌어낸다. 총을 쏘지 않는다.', strong:[], weak:['mg','sniper']},
  scout:   {name:'수색병',     side:0, cls:'scout',  role:'dash', art:'rok_scout',    hp:112, r:8,   mass:1.05,walk:52, run:94, w:'m3',      melee:'bayonet', meleeMul:1.35, skill:'rush', desc:'빠르게 파고들어 총검으로 무너뜨린다. 박격포와 기관총의 옆을 노린다.', strong:['mortar','mg','at'], weak:['auto','mg']},
  sniper:  {name:'저격병',     side:0, cls:'snp',    role:'mark', art:'rok_sniper',   hp:80,  r:7.5, mass:.95, walk:42, run:70, w:'m1c',     w2:'pistol', melee:'fists', skill:'aimed', desc:'먼 거리에서 군관, 나팔수, 기관총 사수를 노린다.', strong:['cmd','mg','mortar'], weak:['scout']},
  tank:    {name:'전차',       side:0, cls:'veh',    role:'armor',art:'m4a3e8',       veh:'m4a3e8', desc:'포와 기관총, 무게로 밀고 나간다. 옆과 뒤가 약하다.', strong:['mg','inf','emp'], weak:['at']},
  officer: {name:'지휘관',     side:0, cls:'cmd',    role:'lead', art:'rok_officer',  hp:230, r:8.5, mass:1.35,walk:48, run:84, w:'carbine', melee:'bayonet', desc:'부대를 이끈다. 곁에 있는 병사의 사기가 오른다.', strong:[], weak:['sniper']},
  porter:  {name:'지게부대',   side:0, cls:'med',    role:'care', art:'porter',       hp:90,  r:8,   mass:1.2, walk:42, run:64, w:null,      melee:'fists',   desc:'탄약과 주먹밥을 지고 산을 오른다.', strong:[], weak:[]},
  student: {name:'학도병',     side:0, cls:'inf',    role:'line', art:'student',      hp:88,  r:8,   mass:.95, walk:46, run:80, w:'m1',      melee:'bayonet', nades:1, skill:'grenade', desc:'교복 차림으로 총을 든 학생들.', strong:['at'], weak:['mg','tank']},
  police:  {name:'경찰',       side:0, cls:'inf',    role:'line', art:'police',       hp:92,  r:8,   mass:1.0, walk:46, run:80, w:'carbine', melee:'butt',    desc:'함께 싸운 경찰.', strong:[], weak:['mg','tank']},

  // 북한군
  nk_rifle: {name:'소총수',     side:1, cls:'inf',    role:'line', art:'nk_rifle',  hp:88,  r:8,   mass:1.0, walk:46, run:80, w:'mosin',   melee:'bayonet', nades:.5},
  nk_smg:   {name:'기관단총수', side:1, cls:'scout',  role:'dash', art:'nk_smg',    hp:96,  r:8,   mass:1.0, walk:52, run:92, w:'ppsh',    melee:'smgbutt', nades:.6},
  nk_mg:    {name:'기관총수',   side:1, cls:'mg',     role:'fire', art:'nk_mg',     hp:98,  r:8.5, mass:1.5, walk:34, run:54, w:'dp',      melee:'butt'},
  nk_mortar:{name:'박격포수',   side:1, cls:'mortar', role:'rear', art:'nk_mortar', hp:84,  r:8.5, mass:1.4, walk:34, run:56, w:'mortar82',w2:'tt', melee:'fists'},
  nk_at:    {name:'대전차총수', side:1, cls:'at',     role:'hunt', art:'nk_at',     hp:92,  r:8,   mass:1.2, walk:40, run:66, w:'ptrd',    melee:'butt'},
  nk_officer:{name:'군관',      side:1, cls:'cmd',    role:'lead', art:'nk_officer',hp:170, r:8.5, mass:1.3, walk:46, run:82, w:'tt',      melee:'butt', aura:'nk'},
  nk_crew:  {name:'포병',       side:1, cls:'eng',    role:'line', art:'nk_crew',   hp:80,  r:8,   mass:1.0, walk:44, run:74, w:'tt',      melee:'fists'},
  // 중공군
  pva_rifle:{name:'소총수',     side:1, cls:'inf',    role:'line', art:'pva_rifle', hp:82,  r:8,   mass:1.0, walk:48, run:86, w:'mixrifle',melee:'bayonet', nades:.4},
  pva_smg:  {name:'기관단총수', side:1, cls:'scout',  role:'dash', art:'pva_smg',   hp:90,  r:8,   mass:1.0, walk:52, run:94, w:'mixsmg',  melee:'smgbutt', nades:.6},
  pva_grenadier:{name:'수류탄수',side:1,cls:'inf',    role:'dash', art:'pva_grenadier',hp:86,r:8,  mass:1.0, walk:50, run:90, w:'stick',   melee:'butt'},
  pva_mg:   {name:'기관총수',   side:1, cls:'mg',     role:'fire', art:'pva_mg',    hp:94,  r:8.5, mass:1.5, walk:34, run:56, w:'dp',      melee:'butt'},
  pva_mortar:{name:'박격포수',  side:1, cls:'mortar', role:'rear', art:'pva_mortar',hp:80,  r:8.5, mass:1.4, walk:34, run:56, w:'mortar82',w2:'tt', melee:'fists'},
  pva_bugler:{name:'나팔수',    side:1, cls:'cmd',    role:'horn', art:'pva_bugler',hp:100, r:8,   mass:1.0, walk:48, run:84, w:null,      melee:'fists', aura:'bugle'},
  pva_officer:{name:'지휘원',   side:1, cls:'cmd',    role:'lead', art:'pva_officer',hp:160,r:8.5, mass:1.3, walk:48, run:84, w:'tt',      melee:'butt', aura:'pva'},
  boat:     {name:'배',         side:1, cls:'emp',    role:'cargo',art:'ferry',     veh:'ferry'},
  // 적 차량·포
  t34:      {name:'T-34 전차',  side:1, cls:'veh',    role:'armor',art:'t34',       veh:'t34'},
  su76:     {name:'SU-76 자주포',side:1,cls:'veh',    role:'armor',art:'su76',      veh:'su76'},
  nk_truck: {name:'보급 트럭',  side:1, cls:'veh',    role:'cargo',art:'nk_truck',  veh:'nk_truck'},
  gun76_nk: {name:'76mm 야포',  side:1, cls:'emp',    role:'gun',  art:'gun76_nk',  veh:'gun76_nk'},
  gun3in:   {name:'함포',       side:1, cls:'emp',    role:'gun',  art:'gun3in',    veh:'gun3in'},
};

// ── 차량 ── len/wid/h px, arm 장갑 피해 배수(앞·옆·뒤·위), turn 회전 rad/s, tur 포탑 rad/s(0 이면 고정 포), crush 깔아뭉갬
export const VEHICLES = {
  t34:     {name:'T-34',       hp:1250, len:92, wid:46, h:34, mass:42, spd:36, acc:26, turn:.62, tur:.55, w:'gun85', mg:'coax', arm:[.36,.95,1.55,1.1], crush:1, crew:2, boss:true},
  su76:    {name:'SU-76',      hp:720,  len:78, wid:42, h:30, mass:26, spd:36, acc:28, turn:.70, tur:0,   w:'zis76', arm:[.62,1.15,1.7,1.4], crush:1, arc:.35},
  m24:     {name:'M24 채피',   hp:860,  len:80, wid:44, h:34, mass:26, spd:46, acc:34, turn:.85, tur:.80, w:'gun75', mg:'coax', arm:[.58,1.1,1.7,1.2], crush:1},
  m4a3e8:  {name:'M4A3E8',     hp:1300, len:92, wid:48, h:42, mass:40, spd:38, acc:28, turn:.66, tur:.70, w:'gun76w',mg:'coax', arm:[.40,.95,1.5,1.1], crush:1},
  m46:     {name:'M46 패튼',   hp:1650, len:100,wid:54, h:42, mass:52, spd:42, acc:30, turn:.70, tur:.70, w:'gun90', mg:'coax', arm:[.32,.85,1.4,1.0], crush:1},
  m26:     {name:'M26 퍼싱',   hp:1550, len:100,wid:54, h:42, mass:48, spd:36, acc:26, turn:.62, tur:.62, w:'gun90', mg:'coax', arm:[.34,.88,1.45,1.0], crush:1, art:'m46'},
  m16:     {name:'M16 대공포차',hp:620, len:84, wid:40, h:36, mass:16, spd:52, acc:40, turn:.80, tur:1.2, w:'quad50',arm:[.8,1.1,1.4,1.4], crush:.5},
  jeep:    {name:'지프',       hp:260,  len:52, wid:28, h:26, mass:6,  spd:84, acc:70, turn:1.8, tur:0,   w:null, arm:[1.2,1.3,1.3,1.3], crush:0},
  us_truck:{name:'트럭',       hp:420,  len:92, wid:38, h:40, mass:12, spd:54, acc:40, turn:.9,  tur:0,   w:null, arm:[1.1,1.2,1.2,1.2], crush:0, cargo:true},
  nk_truck:{name:'보급 트럭',  hp:380,  len:88, wid:38, h:40, mass:12, spd:52, acc:40, turn:.9,  tur:0,   w:null, arm:[1.1,1.2,1.2,1.2], crush:0, cargo:true},
  ox_cart: {name:'달구지',     hp:300,  len:74, wid:32, h:30, mass:6,  spd:30, acc:24, turn:.9,  tur:0,   w:null, arm:[1,1,1,1], crush:0, cargo:true},
  landing_craft:{name:'상륙정', hp:620, len:76, wid:28, h:22, mass:16, spd:66, acc:44, turn:.9, tur:0, w:null, arm:[.8,1,1,1], crush:0, boat:true, cap:12},
  rubber_boat:{name:'고무보트', hp:240, len:52, wid:23, h:10, mass:3,  spd:46, acc:40, turn:1.4,tur:0, w:null, arm:[1.2,1.2,1.2,1.2], crush:0, boat:true, cap:6},
  ferry:   {name:'나룻배',     hp:260,  len:74, wid:27, h:14, mass:6,  spd:36, acc:26, turn:1.0,tur:0, w:null, arm:[1.1,1.1,1.1,1.1], crush:0, boat:true, cap:8},
  gun57:   {name:'57mm 대전차포',hp:260,len:58, wid:36, h:22, mass:9,  spd:0,  acc:0,  turn:.7,  tur:0,   w:'gun57', arm:[.8,1.2,1.4,1.4], crush:0, still:true, arc:.6},
  gun105:  {name:'105mm 곡사포',hp:300, len:78, wid:44, h:28, mass:14, spd:0,  acc:0,  turn:.45, tur:0,   w:'how105',arm:[.8,1.2,1.4,1.4], crush:0, still:true, arc:.5},
  gun76_nk:{name:'76mm 야포',  hp:280,  len:70, wid:40, h:24, mass:12, spd:0,  acc:0,  turn:.5,  tur:0,   w:'zis76', arm:[.8,1.2,1.4,1.4], crush:0, still:true, arc:.5},
  gun3in:  {name:'3인치 함포',  hp:900,  len:50, wid:50, h:34, mass:60, spd:0,  acc:0,  turn:0,   tur:1.2, w:'nav3in', arm:[.9,1,1.1,1.2], crush:0, still:true},
};

// ── 병종 상성 ── 공격하는 쪽 분류 → 맞는 쪽 분류 → 피해 배수. 없으면 1.
export const COUNTERS = {
  inf:   {at:1.2, scout:1.12},
  auto:  {scout:1.28, inf:1.08},
  mg:    {inf:1.18, scout:1.15, auto:1.05},
  mortar:{mg:1.5, emp:1.5, mortar:1.25, snp:1.15},
  scout: {mortar:1.6, mg:1.35, at:1.4, snp:1.5, emp:1.3},
  at:    {emp:1.6},
  eng:   {emp:1.3},
  snp:   {cmd:1.8, mg:1.5, mortar:1.35, at:1.2},
  veh:   {mg:1.4, inf:1.1, emp:1.2, mortar:1.2},
};
export const CLASS_NAME = {inf:'소총', auto:'자동소총', mg:'기관총', mortar:'박격포', at:'대전차', eng:'공병', med:'의무', scout:'수색·돌격', snp:'저격', cmd:'지휘', veh:'전차·차량', emp:'포·진지'};
export const counter = (a, d) => (COUNTERS[a] && COUNTERS[a][d]) || 1;

// ── 그림 고르기 ── 계절과 부대에 따라 같은 병종이 다른 그림을 쓴다.
const WINTER = {rifle:'rokw_rifle', bar:'rokw_bar', mg:'rokw_mg', mortar:'rokw_mortar', at:'rokw_at', engineer:'rokw_engineer', medic:'rokw_medic', scout:'rokw_scout', sniper:'rokw_sniper', officer:'rokw_officer', student:'rokw_rifle', police:'rokw_rifle', porter:'porterw'};
// uniform: 'winter'|'summer' 를 적으면 계절보다 먼저 따른다(가을·봄이지만 겨울 옷을 입은 전투)
export function artOf(type, {season = 'summer', force = 'rok', uniform} = {}) {
  const d = TYPES[type], cold = uniform ? uniform === 'winter' : season === 'winter'; if (!d) return type;
  if (d.side === 1) return season === 'summer' && /^pva_(rifle|smg|mg)$/.test(type) ? type.replace('pva_', 'pvas_') : d.art;
  if (force === 'marine' && (type === 'rifle' || type === 'bar' || type === 'scout')) return cold ? WINTER[type] : 'rok_marine';
  if (force === 'navy' && d.side === 0 && !d.veh && type !== 'rifle' && type !== 'officer' && type !== 'medic') return 'rok_sailor';
  if (cold && WINTER[type]) return WINTER[type];
  return d.art;
}
// 참전국 부대: 소총 그림 하나로 여러 병종을 맡긴다.
export const NATION_ART = {US:'us_rifle', ET:'eth_rifle', TR:'turk_rifle', GB:'uk_rifle', FR:'fr_rifle', GR:'gr_rifle', NL:'nl_rifle', BE:'be_rifle', LU:'be_rifle', TH:'th_rifle', PH:'ph_rifle', CO:'co_rifle', AU:'au_rifle', CA:'ca_rifle', NZ:'nz_rifle', IN:'in_medic', KR:'rok_rifle'};
const NATION_WINTER = {US:'usw_rifle', GB:'ukw_rifle', FR:'frw_rifle', GR:'grw_rifle', NL:'nlw_rifle', TH:'thw_rifle', CO:'cow_rifle', TR:'turk_rifle', KR:'rokw_rifle'}, NATION_ROLE = {US:{mg:'us_mg', officer:'us_officer', medic:'us_medic'}, IN:{medic:'in_medic'}, KR:{mg:'rok_mg', bar:'rok_bar', medic:'rok_medic', officer:'rok_officer', mortar:'rok_mortar', at:'rok_at', engineer:'rok_engineer', scout:'rok_scout', sniper:'rok_sniper'}};
// 참전국 병사의 그림. 병종을 주면(미군·국군) 기관총·장교 그림이 따로 있다.
export function nationArt(nation, type = 'rifle', {season = 'summer', uniform} = {}) { const cold = uniform ? uniform === 'winter' : season === 'winter', r = NATION_ROLE[nation]?.[type]; if (r) return cold ? r.replace(/^us_/, 'usw_').replace(/^rok_/, 'rokw_') : r; if (cold && NATION_WINTER[nation]) return NATION_WINTER[nation]; if (nation === 'TR') return 'turks_rifle'; return NATION_ART[nation] || 'us_rifle'; }
export const NATION_NAME = {US:'미군', ET:'에티오피아 강뉴부대', TR:'튀르키예 여단', GB:'영국군', FR:'프랑스 대대', GR:'그리스 대대', NL:'네덜란드 대대', BE:'벨기에·룩셈부르크 대대', LU:'룩셈부르크 소대', TH:'태국 대대', PH:'필리핀 대대', CO:'콜롬비아 대대', AU:'호주군', CA:'캐나다군', NZ:'뉴질랜드 포병', IN:'인도 의무대', KR:'국군'};

// 레벨이 오를 때 몸과 솜씨가 자라는 정도
export const levelHp = lv => 1 + .035 * (Math.max(1, lv) - 1);
export const levelDmg = lv => 1 + .025 * (Math.max(1, lv) - 1);

// ── 시험·자동 시험용 기본 중대 ── 60명 + 지휘관 4명. UI 의 편성이 없을 때 쓴다.
const MIX = [
  ['rifle','rifle','rifle','rifle','rifle','rifle','rifle','rifle','rifle','rifle','bar','bar','mg','mg','scout','scout','at','engineer','medic','mortar'],
  ['rifle','rifle','rifle','rifle','rifle','rifle','rifle','rifle','rifle','rifle','bar','bar','mg','mg','scout','scout','at','engineer','medic','mortar'],
  ['rifle','rifle','rifle','rifle','rifle','rifle','rifle','rifle','bar','bar','mg','scout','scout','scout','at','at','engineer','medic','mortar','mortar'],
];
export function defaultArmy({level = 5, leaders, mix = MIX, grid = [20, 9]} = {}) {
  const L = leaders || [
    {uid:'han', name:'한결 중위', skill:{id:'charge', level:1}}, {uid:'nuri', name:'누리 소위', skill:{id:'barrage', level:1}},
    {uid:'yeoul', name:'여울 소위', skill:{id:'aid', level:1}, art:'nurse'}, {uid:'maru', name:'마루 상사', skill:{id:'rally', level:1}}];
  return {grid, leaders: L.map((l, i) => ({type:'officer', art:l.art || 'rok_officer', portrait:l.art || 'rok_officer', level: level + 2, ...l, i})),
    squads: mix.map((m, k) => ({name: `${k + 1}소대`, soldiers: m.map((type, i) => ({uid:`s${k}_${i}`, name:`${TYPES[type].name} ${k * 20 + i + 1}`, type, level, portrait:TYPES[type].art, pos: null}))}))};
}
