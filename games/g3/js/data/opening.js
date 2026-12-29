// 여는 장면의 글. '시작'을 누른 뒤 첫 싸움까지 스무 초 안에 다섯 장면이 스스로 넘어간다. 긴 머리말(story.js 의 prologue)은 두루마리의 '이야기'에서 읽는다.
//   bg 배경 · at 다가가는 자리(가로, 세로 %) · z [처음 크기, 끝 크기] · cap 때와 곳 · who 말하는 사람(없으면 내레이션) · name 이름표 · t 글 · x 더 머무는 초
//   fx night=먼바다의 포화와 그림자들 · last=마지막 한마디(큰 붓글씨 두 줄)
// 등장인물은 지어낸 사람이다. 날짜와 곳은 shared/campaign.js 의 첫 전투(대한해협)를 따른다.
const SHORE='그날 밤, 먼바다에 포화가 번쩍이고 모래밭으로 낯선 그림자들이 올라왔습니다.';
export const OPENING={
  muin:[
    {bg:'mu_quay',at:[47,72],z:[1.02,1.24],cap:'1946년 봄, 어느 부두',t:'동지들이 태극기에 이름을 적었습니다. 그는 제 칸만 비워 두었습니다.',amb:'sea',x:.5},
    {bg:'village',at:[62,60],z:[1.2,1.08],cap:'네 해 뒤, 1950년 6월 25일',who:'elder',name:'마을 어른',t:'영감! 난리가 났소. 북쪽에서 쳐내려온답니다!',amb:'village',x:.3},
    {bg:'sea_night',at:[50,40],z:[1.04,1.2],t:SHORE,fx:'night',amb:'sea'},
    {bg:'sea_night',at:[34,40],z:[1.34,1.42],who:'mumyeong',name:'무인',t:'싸움은 젊을 때 다 한 줄 알았더니.',dim:1},
    {bg:'sea_night',at:[34,40],z:[1.5,1.58],who:'mumyeong',mood:'shout',name:'무인',big:['먼저들 가시오.','맨 뒤에는 내가 서겠소.'],fx:'last',dim:1,x:.4},
  ],
  mumyeong:[
    {bg:'ford_night',at:[47,76],z:[1.02,1.26],cap:'1907년 가을, 어느 나루',t:'나라의 군대가 흩어진 해, 그는 마지막 배를 내주고 홀로 뒤를 막았습니다.',amb:'river',wx:'embers',x:.4},
    {bg:'road_summer',at:[56,70],z:[1.18,1.06],cap:'마흔세 해 뒤, 1950년 6월 25일',who:'child',name:'아이',t:'여기 사람이 누워 있어요. 갓을 쓰고요!',amb:'wind',x:.2},
    {bg:'road_summer',at:[56,70],z:[1.3,1.24],who:'elder',name:'마을 어른',t:'정신이 드시오? 난리가 났소. 북쪽에서 쳐내려온답니다!'},
    {bg:'sea_night',at:[50,40],z:[1.04,1.2],t:SHORE,fx:'night',amb:'sea'},
    {bg:'sea_night',at:[34,40],z:[1.5,1.58],who:'mumyeong',name:'무명',big:['먼저들 가시오.','뒤에는 내가 서겠소.'],fx:'last',dim:1,x:.4},
  ],
};
/** 한 장면에 머무는 초. 짧은 글도 두 초는 보인다. 다섯 장면 15.5초 + 먹 두 번 .8초 + 전장이 열리고 첫 발까지 2.9초 = 스무 초 안 */
export const stayOf=b=>Math.max(2,.95+.06*(b.t||b.big.join(' ')).length)+(b.x||0)+(b.cap?.length||0)*.02;
