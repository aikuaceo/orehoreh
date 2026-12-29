// 방어선 — 지휘 기술과 병사 기술 자료. 실제 동작은 js/sim/skills.js 가 맡는다. DOM 을 쓰지 않는다.
// cd = 다시 쓰기까지(초), target: 'none'(누르면 바로) | 'area'(자리를 찍음), radius = 조준 원(월드 px), first = 전투 시작 때 남은 대기(초)
export const SKILLS = {
  charge:    {name:'총검 돌격 구령', icon:'sk_charge',    cd:38, first:8,  target:'none', radius:300, dur:8,   desc:'주위 병사가 8초 동안 빠르게 내달리고, 총검의 힘과 밀어내는 힘이 크게 오릅니다.', auto:'charge'},
  rally:     {name:'재집결 호루라기', icon:'sk_rally',     cd:42, first:10, target:'none', radius:420, dur:7,   desc:'흩어진 병사를 불러 모읍니다. 사기가 돌아오고 체력을 조금 회복하며 7초 동안 받는 피해가 줄어듭니다.', auto:'rally'},
  barrage:   {name:'포병 지원사격',   icon:'sk_barrage',   cd:52, first:14, target:'area', radius:110, dur:6,   desc:'누른 자리부터 바깥쪽으로 포탄이 걸어가듯 차례로 떨어집니다.', auto:'cluster'},
  airstrike: {name:'항공 지원',       icon:'sk_airstrike', cd:66, first:20, target:'area', radius:130, dur:6,   desc:'전투기 두 대가 지나가며 기총으로 긋고 로켓을 쏩니다. 전차에도 통합니다.', auto:'cluster'},
  aid:       {name:'응급 치료소',     icon:'sk_aid',       cd:46, first:12, target:'area', radius:115, dur:14,  desc:'의무 천막을 세웁니다. 14초 동안 둘레의 병사가 계속 회복하고 쓰러진 사람도 일어납니다.', auto:'wounded'},
  fortify:   {name:'긴급 공사',       icon:'sk_fortify',   cd:44, first:6,  target:'area', radius:90,  dur:1.6, desc:'모래주머니 벽을 반달 모양으로 쌓고 앞에 철조망을 칩니다.', auto:'front'},
  flare:     {name:'조명탄',          icon:'sk_flare',     cd:34, first:5,  target:'area', radius:330, dur:18,  desc:'낙하산 조명탄이 18초 동안 밝힙니다. 밤에 멀리 보이고 우리 사격이 정확해집니다.', auto:'night'},
  resupply:  {name:'지게 보급',       icon:'sk_resupply',  cd:48, first:16, target:'none', radius:260, dur:12,  desc:'지게부대가 탄약과 주먹밥을 지고 달려옵니다. 바로 다시 장전하고 12초 동안 빨리 쏩니다.', auto:'ammo'},
  smoke:     {name:'연막',            icon:'sk_smoke',     cd:36, first:8,  target:'area', radius:130, dur:15,  desc:'연막탄으로 가림막을 칩니다. 연기 너머로는 겨누기 어렵습니다.', auto:'smoke'},
  volley:    {name:'집중 사격',       icon:'sk_focus',     cd:36, first:10, target:'area', radius:95,  dur:6,   desc:'모두가 한곳을 겨누고, 구령에 맞춰 세 번 한꺼번에 쏩니다. 더 멀리, 두 배 가까이 세게 맞아 적이 쓰러지고 엎드립니다.', auto:'cluster'},
  atvolley:  {name:'대전차 일제 사격', icon:'sk_atvolley',  cd:40, first:12, target:'area', radius:80,  dur:2,   desc:'로켓포가 한 표적에 잇달아 날아갑니다. 전차에 큰 피해를 줍니다.', auto:'tank'},
  tank:      {name:'전차 지원',       icon:'sk_tank',      cd:88, first:30, target:'none', radius:0,   dur:36,  desc:'전차 두 대가 뒤에서 올라와 36초 동안 함께 싸웁니다.', auto:'always'},
  mortarfire:{name:'박격포 효력사',   icon:'sk_mortarfire',cd:38, first:10, target:'area', radius:95,  dur:4,   desc:'박격포가 한자리에 열 발을 잇달아 떨어뜨립니다.', auto:'cluster'},
  mines:     {name:'지뢰 매설',       icon:'sk_mine',      cd:44, first:6,  target:'area', radius:100, dur:1.5, desc:'지뢰 여섯 발을 가로로 묻습니다. 전차도 멈춰 세웁니다.', auto:'front'},
  naval:     {name:'함포 지원',       icon:'sk_naval',     cd:70, first:18, target:'area', radius:140, dur:7,   desc:'바다의 함정이 큰 포탄 다섯 발을 보냅니다. 떨어지는 자리가 넓습니다.', auto:'cluster'},
  snipe:     {name:'저격 지시',       icon:'sk_snipe',     cd:34, first:8,  target:'none', radius:420, dur:4,   desc:'군관, 나팔수, 기관총 사수를 차례로 쓰러뜨립니다.', auto:'officer'},
  paradrop:  {name:'공중 보급',       icon:'sk_paradrop',  cd:58, first:18, target:'area', radius:120, dur:16,  desc:'수송기가 낙하산 보급품을 떨어뜨립니다. 상자 둘레에서 장전과 회복이 빨라집니다.', auto:'wounded'},
};
for (const id in SKILLS) SKILLS[id].id = id;

// 병사 기술: 하단 병사 칸을 누르거나 자동 스킬로 쓴다.
export const SOLDIER_SKILLS = {
  grenade: {name:'수류탄',       icon:'sk_grenade',  cd:15, desc:'몰려 있는 적에게 수류탄을 던집니다.'},
  focus:   {name:'연속 사격',    icon:'sk_focus',    cd:17, desc:'탄창을 쏟아붓듯 이어 쏩니다.'},
  suppress:{name:'제압 사격',    icon:'sk_suppress', cd:19, desc:'5초 동안 쉬지 않고 쏘아 앞쪽 적을 엎드리게 합니다.'},
  salvo:   {name:'급속 사격',    icon:'sk_salvo',    cd:22, desc:'박격포탄 세 발을 잇달아 쏩니다.'},
  rocket:  {name:'조준 로켓',    icon:'sk_rocket',   cd:20, desc:'가장 가까운 전차나 진지를 정확히 노립니다.'},
  mine:    {name:'지뢰',         icon:'sk_mine',     cd:24, desc:'발밑 앞쪽에 지뢰를 하나 묻습니다.'},
  stim:    {name:'응급 처치',    icon:'sk_stim',     cd:18, desc:'가장 많이 다친 전우를 바로 회복시킵니다.'},
  rush:    {name:'돌진',         icon:'sk_rush',     cd:16, desc:'앞으로 뛰어들며 부딪친 적을 넘어뜨립니다.'},
  aimed:   {name:'정밀 사격',    icon:'sk_aimed',    cd:20, desc:'중요한 표적 하나를 정확히 맞힙니다.'},
};
for (const id in SOLDIER_SKILLS) SOLDIER_SKILLS[id].id = id;

// 기술 단계(1~10): 대기 시간이 줄고 힘이 세진다.
export const skillPower = lv => 1 + .06 * (Math.max(1, lv || 1) - 1);
export const skillCd = (id, lv) => (SKILLS[id]?.cd || 40) * (1 - .02 * (Math.max(1, lv || 1) - 1));
