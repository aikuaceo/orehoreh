// 성장과 보급: 레벨, 진급, 장비, 전력, 보상, 보급로
import {TYPES, RANKS, ALL_SOLDIERS, LEADERS, leaderOf, levelHp, levelDmg} from './roster.js';
export const MAX_LV = 50;
export const xpFor = lv => 60 + 22 * (lv - 1) + Math.floor(3.2 * (lv - 1) * (lv - 1));          // 다음 레벨까지 필요한 경험
export const trainCost = lv => 8 + 3 * (lv - 1) + Math.floor((lv - 1) * (lv - 1) * .12);          // 훈련 점수로 한 레벨 올리기
export const leaderCost = lv => 30 + 14 * (lv - 1);
export const EQUIP = [
  {id: 'rifle', name: '소총', icon: 'eq_rifle', stat: 'dmg', label: '공격', per: .04, item: ['지급품 그대로', '총열 손질', '가늠쇠 맞춤', '새 용수철', '탄 클립 추가', '새 총열', '정밀 가늠자', '예비 부품', '병기고 정비', '최고 상태']},
  {id: 'helmet', name: '철모', icon: 'eq_helmet', stat: 'def', label: '방어', per: .03, item: ['지급품 그대로', '턱끈 교체', '내피 맞춤', '위장망', '새 철모', '두꺼운 내피', '눈 덮개', '새 턱끈', '병기고 정비', '최고 상태']},
  {id: 'boots', name: '군화', icon: 'eq_boots', stat: 'speed', label: '이동', per: .02, item: ['헌 군화', '밑창 덧댐', '새 끈', '기름 먹임', '새 군화', '겨울 깔창', '방수 처리', '징 박음', '새 밑창', '최고 상태']},
  {id: 'coat', name: '외투', icon: 'eq_coat', stat: 'hp', label: '체력', per: .035, item: ['여름 군복', '덧옷', '야전 상의', '솜 내피', '야전 외투', '털 안감', '방한 외투', '방수 덧옷', '새 방한복', '최고 상태']},
  {id: 'radio', name: '무전기', icon: 'eq_radio', stat: 'sight', label: '지휘', per: .025, item: ['낡은 무전기', '새 건전지', '긴 안테나', '전선 보수', 'SCR-536', '여분 건전지', 'SCR-300', '교환대 연결', '새 송수화기', '최고 상태']},
];
export const EQ_MAX = 10;
export const equipCost = lv => 40 + 30 * lv + 8 * lv * lv;                                          // lv → lv+1 (소대 단위)
export const rankOf = svc => { let r = RANKS[0], i = 0; RANKS.forEach((x, k) => { if (svc >= x.at) { r = x; i = k; } }); return {...r, i}; };
export const modsOf = (eq, rank = 0) => { const m = {hp: 1, dmg: 1, def: 1, speed: 1, sight: 1}; EQUIP.forEach((e, i) => { m[e.stat] = 1 + e.per * ((eq?.[i] || 1) - 1); }); m.hp *= 1 + .02 * rank; m.dmg *= 1 + .02 * rank; return m; };
// 지휘관·부관의 덤: 병사 값에 곱할 것(체력·공격·방어)과 싸움 엔진이 쓸 것(기술 대기·치료·엄폐·재장전·도하와 물러남)
export const giftMods = (m, type, ids) => { for (const id of ids) { const g = leaderOf(id)?.gift; if (g && g.k in m && (!g.of || g.of === type)) m[g.k] *= g.v; } return m; };
export const perksOf = ids => { const p = {cd: 1, heal: 1, cover: 1, reload: 1, ford: 1}; for (const id of ids) { const g = leaderOf(id)?.gift; if (g && g.k in p) p[g.k] *= g.v; } return p; };
export const statsOf = (type, lv, m = modsOf()) => { const T = TYPES[type] || TYPES.rifle; return {hp: Math.round(T.hp * levelHp(lv) * m.hp), dmg: Math.round(T.dmg * levelDmg(lv) * m.dmg * 10) / 10, def: Math.round((m.def - 1) * 100 + 5 + lv * .4), speed: Math.round(T.speed * m.speed), range: Math.round(T.range * (1 + (m.sight - 1) * .5))}; };
export const powerOf = (type, lv, m = modsOf()) => Math.round(20 * (TYPES[type]?.pw || 1) * (levelHp(lv) * .5 + levelDmg(lv) * .5) * (m.hp * .3 + m.dmg * .35 + m.def * .2 + m.speed * .1 + m.sight * .05));
export const leaderPower = lv => Math.round(90 * (1 + .07 * (lv - 1)));
// n = 1..45 번째 전투의 적 수준과 권장 전력(그때쯤의 표준 중대 전력과 같다)
export const enemyLevel = n => Math.max(1, Math.round(1 + (n - 1) * .72));
export const recommended = n => { const lv = enemyLevel(n), eq = Math.floor(n / 6); return Math.round(1340 * (1 + .039 * (lv - 1)) * (1 + .026 * eq) / 10) * 10; };   // 시험에 쓴 표준 중대 전투력의 97%(art/g1lead/recpw.mjs)
// 한 번씩만 이기며(별 둘) 나아가도 표준 레벨·장비를 따라가는 값: node art/g1lead/econ.mjs 로 다시 잴 수 있다
export function reward(n, {win, stars = 0, first, saved = 0}) {
  const k = win ? (first ? 1 : .45) : .25; return {supply: Math.round((110 + 13 * n + .26 * n * n) * k * (1 + .12 * stars)), train: Math.round((46 + 6 * n) * k * (1 + .12 * stars)), xp: Math.round((58 + 15 * n + n * n * .75) * (win ? 1 : .5) * (1 + .06 * stars))};
}
// 보급로: 시간이 지나면 쌓인다(최대 8시간)
export const IDLE_MAX = 8 * 3600;
export const idleRate = cleared => ({supply: 26 + 5 * cleared, train: 9 + 2 * cleared});               // 한 시간에
export function idleGain(cleared, sec) { const t = Math.min(IDLE_MAX, Math.max(0, sec)) / 3600, r = idleRate(cleared); return {supply: Math.floor(r.supply * t), train: Math.floor(r.train * t), full: sec >= IDLE_MAX, frac: Math.min(1, sec / IDLE_MAX)}; }
export {leaderOf, LEADERS, ALL_SOLDIERS};
