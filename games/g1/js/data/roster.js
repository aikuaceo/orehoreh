// 한결 중대 사람들. 이름은 모두 지어낸 것이다(순우리말 낱말). 실제 인물은 여기에 넣지 않는다.
// 병종: 화면 이름, 짧은 이름, 지도 기호, 기본 능력(병영 화면의 막대와 전력 계산용. 전투 수치는 엔진 units.js 가 정한다)
import {TYPES as UNIT, levelHp, levelDmg, WEAPONS} from './units.js';
import {SKILLS as SK, SOLDIER_SKILLS as SSK} from './skills.js';
// 병종: 능력값은 엔진 자료(units.js)에서 그대로 가져오고, 여기서는 화면에 보일 말만 더한다.
const NOTE = {
  rifle:    {short: '소총', gun: 'M1 소총', w: 1, note: '가장 많은 병종입니다. 어디에 두어도 제 몫을 합니다.', fact: 'M1 소총은 여덟 발을 넣고, 다 쏘면 빈 클립이 소리를 내며 튀어나옵니다.'},
  bar:      {short: '자동', gun: 'M1918 자동소총', w: 1.18, note: '분대의 불길입니다. 몰려오는 보병을 붙잡아 둡니다.', fact: '스무 발 탄창을 쓰는 분대 지원 화기로, 무게가 8kg이 넘었습니다.'},
  mg:       {short: '기관총', gun: 'M1919 기관총', w: 1.3, note: '길목에 자리 잡으면 무섭습니다. 옆과 뒤가 약합니다.', fact: '탄띠로 쏘는 기관총입니다. 사수와 부사수가 함께 다뤘습니다.'},
  mortar:   {short: '박격포', gun: '60mm 박격포', w: 1.3, note: '언덕 너머로 포탄을 떨어뜨립니다. 가까이 오면 약합니다.', fact: '60mm 박격포는 몇 부분으로 나누어 지고 다닐 수 있었습니다.'},
  at:       {short: '대전차', gun: '바주카포', w: 1.15, note: '전차를 멈출 수 있습니다. 옆과 뒤를 노려야 합니다.', fact: '1950년 7월, 2.36인치 로켓포가 T-34 전차에 잘 듣지 않자 더 큰 3.5인치 로켓포가 급히 들어왔습니다.'},
  engineer: {short: '공병', gun: '카빈총, 야전삽', w: 1.05, note: '모래주머니를 쌓고 철조망을 끊습니다. 지뢰도 묻습니다.', fact: '공병은 다리를 놓고, 또 다리를 끊었습니다. 후퇴할 때는 맨 나중에 물러났습니다.'},
  medic:    {short: '의무', gun: '구급낭', w: 1.15, note: '다친 전우에게 달려갑니다. 두 명만 있어도 부대가 오래 버팁니다.', fact: '의무병은 흰 완장을 차고 총탄 사이를 뛰어다니며 부상병을 옮겼습니다.'},
  scout:    {short: '수색', gun: 'M3 기관단총', w: 1.08, note: '빠르고 돌격에 강합니다. 적 박격포를 먼저 칩니다.', fact: '수색대는 부대보다 앞서 나가 적이 어디 있는지 알아 왔습니다.'},
  sniper:   {short: '저격', gun: 'M1C 저격소총', w: 1.32, note: '적 지휘관과 기관총 사수를 먼저 노립니다.', fact: '고지전이 길어지면서 양쪽 모두 저격수를 많이 썼습니다.'},
  student:  {short: '학도', gun: 'M1 소총', w: .86, note: '교복을 입고 온 병사들입니다. 소총병보다 체력이 조금 낮습니다.', fact: '전쟁이 나자 학생들이 스스로 군에 들어왔습니다. 이들을 학도의용군이라고 부릅니다.'},
  porter:   {short: '지게', gun: '지게', w: .8, note: '싸우지 않지만 탄약과 밥을 나릅니다. 다친 사람도 업어 옵니다.', fact: '차가 오르지 못하는 고지까지 탄약과 물, 주먹밥을 지게로 날랐습니다. 노무자 부대라고도 불렀습니다.'},
};
export const TYPE_ORDER = ['rifle', 'bar', 'mg', 'mortar', 'at', 'engineer', 'medic', 'scout', 'sniper', 'student', 'porter'];
const CLS = {inf: '보병', scout: '돌격병', mg: '기관총', tank: '전차', at: '대전차총', mortar: '박격포', auto: '기관단총', emp: '포·진지', cmd: '지휘관', sniper: '저격수', snp: '저격수'};
export const TYPES = Object.fromEntries(TYPE_ORDER.map(t => { const u = UNIT[t] || UNIT.rifle, w = WEAPONS[u.w]; return [t, {...NOTE[t], pw: NOTE[t].w, name: u.name, art: u.art, hp: u.hp, range: w?.range || 60, dmg: w ? Math.round((w.dmg * (w.burst || 1)) / ((w.gap || 0) * (w.burst || 1) + w.pause) * 10) / 10 : 0, speed: u.walk, skill: u.skill, good: (u.strong || []).map(c => CLS[c] || c), bad: (u.weak || []).map(c => CLS[c] || c)}]; }));
export {levelHp, levelDmg};

// 적 병종(작전 카드와 도감)
export const ENEMY = {
  nk_rifle: {name: '소총수', army: '북한군', icon: 'e_rifle', counter: ['bar', 'mg'], tip: '기관총과 자동소총으로 막습니다.'},
  nk_smg: {name: '따발총수', army: '북한군', icon: 'e_smg', counter: ['mg', 'rifle'], tip: '가까이 오기 전에 멀리서 쏩니다.'},
  nk_mg: {name: '기관총', army: '북한군', icon: 'e_mg', counter: ['mortar', 'sniper'], tip: '박격포와 저격으로 멈춥니다.'},
  nk_mortar: {name: '박격포', army: '북한군', icon: 'e_mortar', counter: ['scout'], tip: '수색병이 옆으로 돌아가 칩니다.'},
  nk_at: {name: '대전차총', army: '북한군', icon: 'e_at', counter: ['rifle', 'bar'], tip: '보병에게는 느립니다.'},
  nk_officer: {name: '군관', army: '북한군', icon: 'e_officer', counter: ['sniper'], tip: '쓰러지면 둘레 적이 주춤합니다.'},
  t34: {name: 'T-34/85 전차', army: '북한군', icon: 'e_tank', counter: ['at', 'engineer'], tip: '옆과 뒤가 얇습니다.'},
  su76: {name: 'SU-76 자주포', army: '북한군', icon: 'e_tank', counter: ['at', 'scout'], tip: '위가 뚫려 있어 수류탄에 약합니다.'},
  pva_rifle: {name: '소총수', army: '중공군', icon: 'e_rifle', counter: ['bar', 'mg'], tip: '떼 지어 옵니다. 길목에서 막습니다.'},
  pva_smg: {name: '기관단총수', army: '중공군', icon: 'e_smg', counter: ['mg', 'rifle'], tip: '가까이 오기 전에 멀리서 쏩니다.'},
  pva_grenadier: {name: '수류탄 투척병', short: '투척병', army: '중공군', icon: 'e_grenadier', counter: ['rifle', 'bar'], tip: '뭉쳐 있지 말고 벌립니다.'},
  pva_mg: {name: '기관총', army: '중공군', icon: 'e_mg', counter: ['mortar', 'sniper'], tip: '박격포와 저격으로 멈춥니다.'},
  pva_mortar: {name: '박격포', army: '중공군', icon: 'e_mortar', counter: ['scout'], tip: '수색병이 옆으로 돌아가 칩니다.'},
  pva_bugler: {name: '나팔수', army: '중공군', icon: 'e_bugler', counter: ['sniper', 'scout'], tip: '나팔이 멎으면 돌격이 느려집니다.'},
  pva_officer: {name: '지휘원', army: '중공군', icon: 'e_officer', counter: ['sniper'], tip: '쓰러지면 둘레 적이 주춤합니다.'},
};
export const enemyInfo = id => ENEMY[id] || ENEMY[String(id).replace('pvas_', 'pva_')] || {name: '적 부대', army: '', icon: 'e_rifle', counter: ['rifle'], tip: ''};

// 지휘 기술·병사 기술은 엔진 자료 그대로
export const SKILLS = SK, SOLDIER_SKILLS = SSK;

// 지휘관과 부관. join: 이 전투를 마치면 함께한다(null 이면 처음부터). aura 는 화면에 적는 덤, gift 는 그 덤의 숫자다(둘은 늘 짝). stat: 지휘 = 지휘 기술의 세기, 버팀 = 제 체력, 기동 = 제 걸음
export const LEADERS = [
  {id: 'hangyeol', name: '한결', rank: '중위', role: '중대장', art: 'rok_officer', winter: 'rokw_officer', skills: ['charge', 'volley'], cmd: true, join: null, line: '물러나더라도, 한 사람도 두고 가지 않는다.', bio: '서른 살. 말이 적다. 작은 수첩에 부대원 이름을 모두 적어 가지고 다닌다.', stat: {power: 72, guard: 80, move: 64}, aura: '중대 방어 +5%', gift: {k: 'def', v: 1.05}},
  {id: 'maru', name: '마루', rank: '상사', role: '선임하사', art: 'rok_rifle', winter: 'rokw_rifle', skills: ['rally', 'atvolley'], join: null, line: '밥은 먹고 합시다. 밥심이 총심이여.', bio: '마흔 살. 입담이 좋고 겁먹은 병사를 잘 다독인다. 막내딸에게 주려고 산 댕기를 품에 넣고 다닌다.', stat: {power: 60, guard: 88, move: 52}, aura: '소총병 체력 +8%', gift: {k: 'hp', v: 1.08, of: 'rifle'}},
  {id: 'nuri', name: '누리', rank: '소위', role: '포병 관측장교', art: 'rok_officer', winter: 'rokw_officer', skills: ['barrage', 'naval'], join: null, line: '좌표 불러 주시면 3분, 아니 2분이면 됩니다.', bio: '스물넷. 산에서 별을 보고 자리를 셈하던 사람. 쌍안경 끈을 늘 두 번 감는다.', stat: {power: 86, guard: 48, move: 56}, aura: '박격포 공격 +10%', gift: {k: 'dmg', v: 1.1, of: 'mortar'}},
  {id: 'garam', name: '가람', rank: '하사', role: '통신', art: 'rok_radio', winter: 'rokw_radio', skills: ['airstrike', 'tank'], join: null, line: '감도 양호. 하늘에서 듣고 있습니다.', bio: '스물둘. 무전기를 등에 업고 산을 오른다. 잡음 속에서도 목소리를 가려듣는다.', stat: {power: 78, guard: 50, move: 66}, aura: '기술 대기 시간 -5%', gift: {k: 'cd', v: .95}},
  {id: 'yeoul', name: '여울', rank: '소위', role: '간호장교', art: 'nurse', winter: 'rokw_nurse', skills: ['aid', 'paradrop'], join: 'hangang', line: '이 사람은 삽니다. 다음 분 들여보내세요.', bio: '스물다섯. 한강을 마지막에 건넌 간호장교. 부상병의 이름을 먼저 묻는다.', stat: {power: 30, guard: 74, move: 60}, aura: '의무병 치료 +15%', gift: {k: 'heal', v: 1.15}},
  {id: 'bau', name: '바우', rank: '하사', role: '공병', art: 'rok_engineer', winter: 'rokw_engineer', skills: ['fortify', 'mines'], join: 'daejeon', line: '흙은 거짓말 안 합니다. 판 만큼 지켜 줘요.', bio: '스물여덟. 고향에서 둑을 쌓던 사람. 손이 솥뚜껑만 하다.', stat: {power: 56, guard: 92, move: 44}, aura: '엄폐 효과 +10%', gift: {k: 'cover', v: 1.1}},
  {id: 'boram', name: '보람', rank: '아저씨', role: '지게부대', art: 'porter', winter: 'porterw', skills: ['resupply', 'rally'], join: 'dabudong', line: '올라간다, 길 좀 비켜 주소.', bio: '쉰셋. 총 대신 지게를 졌다. 아들이 어느 부대에 있는지 아직 모른다.', stat: {power: 20, guard: 78, move: 58}, aura: '재장전 +8%', gift: {k: 'reload', v: 1.08}},
  {id: 'sol', name: '솔', rank: '일병', role: '학도병 출신', art: 'student', winter: 'rokw_rifle', skills: ['flare', 'snipe'], join: 'pohang', line: '무섭지 않습니다. 아니, 조금 무섭습니다.', bio: '열여덟. 교복 위에 탄띠를 두르고 왔다. 어머니께 쓴 편지를 아직 부치지 못했다.', stat: {power: 58, guard: 54, move: 80}, aura: '학도병 공격 +12%', gift: {k: 'dmg', v: 1.12, of: 'student'}},
  {id: 'naru', name: '나루', rank: '중사', role: '박격포반장', art: 'rok_mortar', winter: 'rokw_mortar', skills: ['smoke', 'mortarfire'], join: 'seoul', line: '연기 걷히기 전에 건너요. 어서!', bio: '서른하나. 한강 나루터에서 자랐다. 바람을 읽고 연기를 눕힌다.', stat: {power: 74, guard: 60, move: 54}, aura: '도하·후퇴 속도 +8%', gift: {k: 'ford', v: 1.08}},
];
export const leaderOf = id => LEADERS.find(l => l.id === id);
export const SPEAKERS = {한결: 'hangyeol', 마루: 'maru', 누리: 'nuri', 가람: 'garam', 여울: 'yeoul', 바우: 'bau', 보람: 'boram', 솔: 'sol', 나루: 'naru'};

const NAMES = ('가을 갈매 고을 그루 기둥 나래 나무 너울 노루 느티 다람 다온 단비 달래 도래 돌담 돌쇠 두루 두레 들샘 듬직 등불 뚝심 라온 마당 마중 머루 모루 모래 목화 물결 물레 미루 바다 바람 바위 반달 밤톨 버들 벼리 보리 봄비 부엉 불씨 산들 새길 새봄 새참 샘물 서리 소담 솟대 수리 수수 시내 싸리 아람 아침 억새 여름 여물 옹기 우듬 우레 우물 윤슬 으뜸 이랑 이슬 자갈 장독 조약 참새 참솔 청솔 콩새 큰솔 파도 푸름 하루 한들 한별 햇살 호미 호롱 화로 힘찬 너른 늘봄 다솜 도담이 두메 메아리 무지개 미리내 봉우리 솔방울 오솔길 통나무 꽃샘 달무리 새벽별 초롱 까치 두루미 기러기').split(' ');
const PAST = ['대장간에서 풀무질을 했다', '강가 마을에서 배를 저었다', '소를 끌고 장에 다녔다', '서당에서 글을 배우다 왔다', '기와를 굽던 집 막내', '바닷가에서 그물을 기웠다', '방앗간 집 둘째 아들', '산에서 약초를 캤다', '이발소 가위를 잡던 손', '철길 옆에서 자랐다', '과수원 사과를 땄다', '장터에서 국밥을 날랐다', '목수 밑에서 대패질을 배웠다', '북을 잘 친다', '달리기가 마을에서 제일 빨랐다', '갓 장가를 들었다', '동생이 다섯이다', '할머니 손에 컸다', '옹기를 굽던 사람', '우체부로 일했다', '고향이 삼팔선 북쪽이다', '글씨를 잘 써서 전우의 편지를 대신 쓴다', '노래를 부르면 모두 조용해진다', '밤눈이 밝다', '늘 먼저 일어난다', '말수가 적고 손이 빠르다', '고향에 두고 온 개 이야기를 자주 한다', '감자를 잘 굽는다', '시계를 고칠 줄 안다', '별 이름을 많이 안다'];
// 처음 60명: 소대별 병종 구성
const START = [
  ['rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'bar', 'bar', 'mg', 'mg', 'scout', 'scout', 'medic', 'engineer'],
  ['rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'bar', 'bar', 'mg', 'mg', 'mortar', 'at', 'scout', 'scout', 'medic', 'engineer'],
  ['rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'rifle', 'bar', 'bar', 'bar', 'mg', 'mg', 'mortar', 'mortar', 'at', 'at', 'medic', 'engineer', 'scout'],
];
// 전투를 마치면 들어오는 병사들(가챠 없음)
export const REINFORCE = {
  chuncheon: ['at', 'at'], hangang: ['rifle', 'medic'], jukmiryeong: ['at'], daejeon: ['engineer', 'rifle'], haman: ['rifle', 'mg'], dabudong: ['porter', 'porter', 'mortar'], pohang: ['student', 'student', 'student', 'student'],
  angang: ['bar', 'rifle'], nakdong: ['at', 'scout'], jangsa: ['student', 'student'], incheon: ['rifle.m', 'rifle.m', 'bar.m'], hyeongsan: ['engineer', 'scout'], seoul: ['rifle.m', 'mortar'], northward: ['bar', 'scout'], jangjin: ['medic', 'mg'], hungnam: ['rifle', 'rifle'],
  jipyeongri: ['mortar', 'mg'], yongmunsan: ['bar', 'scout'], dosolsan: ['scout.m', 'rifle.m'], punchbowl: ['sniper'], christmas: ['sniper'], sudo: ['bar', 'engineer'], baekma: ['sniper', 'mortar', 'at'], jeogyeok: ['sniper'], geumseong: ['bar', 'mg'],
};
let k = 0; const made = [];
function make(t, origin) { const [type, m] = t.split('.'); const i = k++; const n = NAMES[i % NAMES.length]; const s = {uid: 's' + i, name: n + (i >= NAMES.length ? '이' : ''), type, past: PAST[(i * 7 + 3) % PAST.length], age: 18 + (i * 13) % 19, from: origin, ...(m ? {marine: true} : {})}; made.push(s); return s; }
export const START_ROSTER = START.map((p, a) => p.map(t => ({...make(t, null), squad: a})));
export const JOINERS = Object.fromEntries(Object.entries(REINFORCE).map(([b, a]) => [b, a.map(t => make(t, b))]));
export const ALL_SOLDIERS = Object.fromEntries(made.map(s => [s.uid, s])); for (const p of START_ROSTER) for (const s of p) ALL_SOLDIERS[s.uid] = s;
export const RANKS = [{name: '이병', at: 0}, {name: '일병', at: 3}, {name: '상병', at: 8}, {name: '병장', at: 15}, {name: '하사', at: 24}, {name: '중사', at: 34}, {name: '상사', at: 45}];
export const SQUADS = ['1소대', '2소대', '3소대'];
