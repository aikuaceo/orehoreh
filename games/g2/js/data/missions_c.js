// 1951년 4월부터 1953년 봄까지 아홉 임무 (g2d_c). 가평, 용문산, 도솔산, 강뉴부대, 피의 능선, 펀치볼, 단장의 능선, 크리스마스고지, 불모고지.
// 날짜·부대·결과는 shared/campaign.js 와 spec/battles.md, 바람과 빛은 story.js 의 쪽지와 맞춘다. 쓰는 법은 spec/g2_mission_guide.md.

// 무전 한 줄. at = 초 또는 조건
const when = at => typeof at === 'number' ? {t: at} : at;
const say = (at, text, mark = [], o = {}) => ({when: when(at), do: 'radio', text, mark, ...o});
const dodam = (at, text, mark) => say(at, text, mark, {who: '도담 중위'});
const saebyeok = (at, text, mark) => say(at, text, mark, {who: '새벽 상병'});
// 함께 싸운 나라의 목소리: 제 나라 말 한마디와 우리말 뜻. 말은 shared/nations.js 의 STORIES 를 따른다. portrait 의 두 글자는 나라 부호
const AU = {who: '호주 대대', portrait: 'au'}, NZ = {who: '뉴질랜드 포병', portrait: 'nz'}, CA = {who: '캐나다 대대', portrait: 'ca'}, ET = {who: '강뉴부대', portrait: 'et'};
const FR = {who: '프랑스 대대', portrait: 'fr'}, CO = {who: '콜롬비아 대대', portrait: 'co'}, US = who => ({who, portrait: 'us'}), GB = {who: '영국 미들섹스 대대', portrait: 'gb'};
// 제자리를 지키는 이웃 부대: 이미 닿은 사람으로 쳐서 '지켜 낸 사람' 수와 보상이 달라지지 않게 한다
const atPost = gid => ({when: {t: 0}, do: 'call', fn: M => { for (const a of M.actors) if (a.gid === gid) a.arrived = true }});
const PVA = ['pvas_rifle', 'pvas_smg', 'pvas_rifle'], PVW = ['pva_rifle', 'pva_smg', 'pva_rifle'], NK = ['nk_rifle', 'nk_smg', 'nk_rifle'];

// 전차 한 대가 길에 서면 뒤차가 길섶으로 3초에 걸쳐 비켜 나간다(엔진은 같은 줄의 부서진 차 뒤에 뒤차를 세운다). 길이 열리기 전에는 비키지 않는다
const around = (lost, open, rest) => Array.from({length: 10}, (_, i) => ({when: {all: [{after: lost, t: .3 * i}, {after: open, t: 1.2 + .3 * i}]}, do: 'vehicle', id: rest, set: {off: +(.27 * (i + 1)).toFixed(2)}}));

export const MISSIONS_C = [

// ------------------------------------------------------------------ 26 가평
// 달빛 비친 여울에서 하얗게 튀는 물보라만이 표적이다. 앞에 튀는 물은 돌아오는 호주 대대, 뒤에 튀는 물이 적이다.
{ id: 'g2-26', battle: 'gapyeong', name: '달빛 여울', kind: 'escort',
  env: {id: 'valley_night', variant: {site: 'gapyeong', season: 'spring', time: 'night', weather: 'clear'}},
  weapon: 'm1c', weaponFree: true, time: 122, autoEnd: false, wind: {speed: 1.8, dir: -1.57, gust: .2}, enemyAcc: .7, foeAcc: .42,
  brief: {place: '경기 가평, 가평천 여울', date: '1951년 4월 24일 밤', goal: '여울을 건너 돌아오는 호주 대대를 지킨다'},
  intro: [
    {t: 0, pos: [-14, 22, 8], look: [4, 0, -112], fov: 50}, {t: 3.2, pos: [-2, 15.4, 4], look: [5, 1, -96], fov: 42},
    {t: .4, who: '노을 하사', text: '달이 밝다. 여울을 건너면 물이 하얗게 튄다.', mark: ['하얗게']},
    {t: 3, who: '노을 하사', text: '앞에 튀는 물은 우리 편, 뒤에 튀는 물이 적이다.', mark: ['앞', '뒤']},
  ],
  paths: {
    back: [[-10, -170], [-4, -136], [1, -112], [4, -100], [5, -92], [10, -78], [15, -64], [26, -36], [36, -16]],
    // 물살을 비스듬히 거슬러 건넌다: 물속에 있는 동안이 길어 물보라가 오래 보인다
    ford_a: [[-22, -186], [-16, -150], [-12, -121], [-16, -102], [-6, -95], [6, -89], [15, -82], [13, -64], [10, -46]],
    ford_b: [[-44, -186], [-42, -150], [-44, -114], [-40, -101], [-22, -95], [-4, -90], [5, -84], [6, -64], [4, -46]],
  },
  allies: [
    {id: 'au1', nation: 'AU', type: 'aus_rifle', n: 4, path: 'back', from: .5, ai: 'withdraw', v: 2.7, gap: 4, label: '호주 대대'},
    {id: 'aid', nation: 'AU', type: 'aus_rifle', n: 2, path: 'back', from: .5, ai: 'stretcher', v: 2, gap: 2.1, delay: 15, label: '들것'},
    {id: 'au2', nation: 'AU', type: 'aus_rifle', n: 4, path: 'back', from: .42, ai: 'withdraw', v: 2.6, gap: 4.5, delay: 45, label: '마지막 분대'},
    {id: 'gb', nation: 'GB', type: 'uk_rifle', n: 2, at: [23, -60], spread: 1.2, face: 0, ai: 'guard', untouchable: true, wound: false, count: false, label: '미들섹스 대대'},
  ],
  vehicles: [{id: 'tank', type: 'm4a3e8', side: 'ally', pos: [28, -60], yaw: .35, reload: 15, untouchable: true, label: '미 72전차대대', marked: false, crew: 0}],
  groups: [
    {id: 'f1', type: PVA, n: 6, path: 'ford_a', from: .45, ai: 'cross', v: 2.9, cols: 2, alarmed: true},
    {id: 'mg1', type: 'pvas_rifle', gun: 'mg', n: 1, spot: 'mg:far_l', ai: 'gunner', delay: 22, alarmed: true, special: true, label: '건너편 기관총'},
    {id: 'r1', type: PVA, n: 5, path: 'right', from: .12, ai: 'assault', cols: 2, delay: 30, alarmed: true},
    {id: 'l1', type: PVA, n: 6, path: 'left', from: .1, ai: 'assault', cols: 2, delay: 45, alarmed: true},
    {id: 'f2', type: PVA, n: 7, path: 'ford_b', from: .3, ai: 'cross', v: 3, cols: 2, delay: 48, alarmed: true},
    {id: 'f3', type: PVA, n: 7, path: 'ford_a', from: .3, ai: 'cross', v: 3, cols: 3, delay: 74, alarmed: true},
  ],
  objectives: [
    {id: 'home', text: '강 건넌 호주군 {n}/{of}', type: 'reach', group: ['au1', 'aid', 'au2'], of: 8, main: true},
    {id: 'keep', text: '건너는 사람 지키기', type: 'protect', group: ['au1', 'aid', 'au2'], total: 10, max: 2, main: true},
    {id: 'bank', text: '우리 쪽 둑 지키기', type: 'breach', group: '*', max: 4, main: true},
    {id: 'mg', text: '건너편 기관총 잠재우기', type: 'special', ids: ['mg1'], of: 1, main: false},
  ],
  supports: [{id: 'smoke', left: 1, cd: 25}, {id: 'artillery', left: 1, cd: 40}],
  script: [
    atPost('gb'),
    say(1.2, '여울에 넷. 물러나는 호주 대대다. 구십 미터.', ['호주 대대']),
    say(5, '그 뒤에 또 튄다. 저건 우리가 아니다.', ['또 튄다']),
    say(9.4, '“G’day, mate.” 또 봤네요, 친구. 뒤에 더 옵니다.', ['뒤에 더'], AU),
    say(17, '들것이 물에 들어선다. 느리다. 뒤를 비워 줘.', ['들것']),
    say(23, '건너편 둑 왼쪽, 기관총. 그것부터.', ['기관총']),
    say(28, '전차 뒤에 붙어서 걸으세요. 다친 분은 태우겠습니다.', ['전차 뒤에'], US('미 72전차대대')),
    say(33, '“Kia ora.” 포는 우리가 맡습니다. 자리만 불러 줘요.', ['자리만'], NZ),
    dodam(42, '마지막 분대가 온다. 돌아서서 쏘며 온다.', ['마지막 분대']),
    // 677고지의 캐나다 대대가 자기 진지 위로 포를 부른다
    {...say(47, '“Heads down!” 엎드려요! 우리 포가 머리 위로 옵니다.', ['머리 위로'], CA), id: 'ask'},
    say({after: 'ask', t: 3}, '왼쪽 산, 677고지다. 제 진지 위로 포를 불렀다.', ['677고지']),
    {when: {after: 'ask', t: 3.6}, do: 'barrage', at: [-104, -280], n: 16, spread: 28, size: 1.7, gap: .3, delay: .4, by: 'ally', safe: false},
    say({after: 'ask', t: 13}, '…조용하다. 대답이 없다.', ['대답이 없다']),
    say({after: 'ask', t: 19}, '“Still here.” 아직 여기 있어요.', ['아직 여기'], CA),
    say(72, '마지막 넷이 둑으로 오른다. 끝까지 봐 줘.', ['마지막 넷']),
    say({t: 77.6, not: {obj: 'home'}}, '“This way, please.” 이쪽입니다. 천천히요.', ['이쪽'], GB),
    {...say({obj: 'home'}, '다 건넜다. 물가에 챙 넓은 모자 하나가 남았다.', ['다 건넜다']), id: 'done'},
    say({after: 'done', t: 4.4}, '“Cheers, mate.” 고마워요, 친구.', ['고마워요'], AU), {when: {after: 'done', t: 7.4}, do: 'win'},
  ],
  ending: {
    win: '호주 대대가 달빛 아래 여울을 건너 돌아왔습니다. 두 고지가 이틀 밤을 버티자 25일 새벽, 골짜기가 조용해졌습니다.',
    lose: '둑 뒤로 물러나 다시 여울을 지킵니다.',
  } },

// ------------------------------------------------------------------ 27 용문산
// 에워싸인 언덕 둘레에 포탄으로 울타리를 친다. 안쪽에 떨어지면 안 된다. 총은 한 발도 쏘지 않는다.
{ id: 'g2-27', battle: 'yongmunsan', name: '포탄으로 두른 울타리', kind: 'spotting',
  env: {id: 'spring_hills', variant: {site: 'yongmun', season: 'spring', time: 'night', weather: 'mist'}},
  weapon: 'binocular', time: 135, autoEnd: false, wind: {speed: 1.2, dir: .6, gust: .2}, enemyFocus: 1, foeAcc: .34, allyAcc: .3, allyKills: 6, smoke: false,
  obs: {shots: 11, flight: 4.2, err0: 24, err1: 5, salvo: 4, spread: 10, size: 1.5, danger: 24},
  brief: {place: '경기 양평, 용문산 앞 외딴 언덕', date: '1951년 5월 19일 밤', goal: '에워싸인 연대 둘레에 포를 부른다'},
  intro: [
    {t: 0, pos: [-30, 40, 4], look: [-6, 22, -165], fov: 50}, {t: 3.2, pos: [-2, 28.8, 4], look: [-6, 24, -165], fov: 38},
    {t: .4, who: '노을 하사', text: '저 앞 외딴 언덕에 우리 연대가 있다. 사방이 적이다.', mark: ['외딴 언덕']},
    {t: 3, who: '미 군단 포병', portrait: 'us', text: '“Hello.” 포가 필요하세요? 자리만 알려 주세요.', mark: ['자리만']},
  ],
  paths: {
    ring_left: [[-118, -196], [-84, -186], [-52, -174], [-28, -168], [-12, -166]],
    ring_front: [[-66, -84], [-50, -108], [-34, -130], [-20, -148], [-10, -158]],
    ring_right: [[104, -200], [70, -188], [38, -176], [16, -169], [0, -166]],
    relief: [[20, -96], [14, -116], [6, -136], [-2, -152]],
    chase: [[-8, -190], [6, -232], [20, -280], [30, -330]],
  },
  allies: [
    {id: 'post', nation: 'KR', type: ['rok_rifle', 'rok_mg', 'rok_rifle'], n: 9, anchor: 'outpost', at: [-6, -165], spread: 7, ai: 'hold', label: '에워싸인 연대'},
    {id: 'main', nation: 'KR', type: ['rok_officer', 'rok_rifle', 'rok_rifle'], n: 8, path: 'relief', from: .12, ai: 'advance', v: 2.7, cols: 2, delay: 76, label: '올라가는 본대'},
  ],
  groups: [
    {id: 'w1', type: PVA, n: 8, path: 'ring_left', from: .2, ai: 'assault', v: 3.1, cols: 3, alarmed: true},
    {id: 'w2', type: PVA, n: 8, path: 'ring_front', from: .1, ai: 'assault', v: 2.9, cols: 3, delay: 20, alarmed: true},
    {id: 'w3', type: PVA, n: 8, path: 'ring_right', from: .16, ai: 'assault', v: 3.2, cols: 3, delay: 40, alarmed: true},
    {id: 'w4', type: PVA, n: 7, path: 'ring_left', from: .2, ai: 'assault', v: 3.1, cols: 3, delay: 54, alarmed: true},
    {id: 'w5', type: PVA, n: 7, path: 'ring_front', from: .08, ai: 'assault', v: 2.9, cols: 3, delay: 57, alarmed: true},
  ],
  objectives: [
    {id: 'ring', text: '에워싼 적 저지 {n}/{of}', type: 'kill', of: 20, main: true},
    {id: 'meet', text: '언덕에서 만난 본대 {n}/{of}', type: 'reach', group: 'main', of: 5, main: true},
    {id: 'post', text: '에워싸인 연대 지키기', type: 'protect', group: 'post', total: 9, max: 4, main: true},
  ],
  supports: [{id: 'flare', left: 2, cd: 14}],
  script: [
    {when: {t: 0}, do: 'flare', at: [-40, -175], h: 85, life: 26},
    say(1.2, '언덕 둘레에 울타리를 치자. 안쪽은 안 된다.', ['울타리', '안쪽은 안 된다']),
    say(5.6, '왼쪽 비탈. 모여서 오른다. 앞서가는 쪽을 찍어.', ['왼쪽', '앞서가는 쪽']),
    say(12, '여기는 언덕 위. 탄은 있다. 가까이 쏴 다오.', ['가까이'], {who: '앞선 연대', portrait: 'radio'}),
    {when: {t: 21}, do: 'flare', at: [-34, -120], h: 80, life: 26},
    say(21.5, '이번엔 우리 쪽 비탈이다. 골짜기에서 기어오른다.', ['우리 쪽 비탈']),
    say(31, '이 사단은 철모에 흰 글씨를 썼다. ‘결사’ 두 글자.', ['결사']),
    {when: {t: 41}, do: 'flare', at: [40, -170], h: 85, life: 24},
    say(41.5, '오른쪽. 조명탄이 꺼지기 전에 찍어.', ['오른쪽']),
    say(55.5, '왼쪽과 앞, 둘이 한꺼번에 온다. 언덕에 가까운 쪽부터.', ['한꺼번에', '가까운 쪽']),
    {when: {t: 56}, do: 'flare', at: [-36, -150], h: 85, life: 26},
    {when: {t: 70}, do: 'time', k: .6}, {when: {t: 70}, do: 'weather', fog: .0012},
    dodam(75, '날이 샌다. 본대가 올라간다. 언덕 앞은 쏘지 마라.', ['본대', '쏘지 마라']),
    {...say({obj: 'meet'}, '만났다. 언덕 위에서 하나둘 일어선다.', ['만났다']), id: 'met'},
    {when: {after: 'met', t: 0}, do: 'order', group: 'post', ai: 'guard'},
    {when: {after: 'met', t: 1}, do: 'retreat', armed: true},
    {when: {after: 'met', t: 1.2}, do: 'plane', type: 'f51', x: 24, y: 64, dir: 1, dur: 6},
    dodam({after: 'met', t: 3.4}, '물러난다. 북쪽 저수지까지 쫓는다.', ['저수지까지']),
    {when: {all: [{after: 'met', t: 6.5}, {obj: 'ring'}]}, do: 'win'},
  ],
  ending: {
    win: '에워싸였던 연대가 새벽에 본대와 만났습니다. 부대는 물러나는 적을 쫓아 북쪽 저수지까지 나아갔습니다.',
    lose: '포격을 멈추고 좌표를 다시 맞춥니다.',
  } },

// ------------------------------------------------------------------ 28 도솔산
// 캄캄한 절벽에서 총구가 번쩍이는 한순간에만 쏠 수 있다. 그 불빛 아래로 해병이 줄을 잡고 오른다.
{ id: 'g2-28', battle: 'dosolsan', name: '바위를 타는 밤', kind: 'sniper',
  env: {id: 'mountain_ridge', variant: {site: 'crest', season: 'summer', time: 'night', weather: 'mist'}},
  weapon: 'm1903a4', weaponFree: true, time: 122, autoEnd: false, wind: {speed: 1, dir: .4, gust: .2}, enemyAcc: .55, enemyFocus: .6, foeAcc: .2, grenades: false,
  brief: {place: '강원 양구, 도솔산 바위 절벽', date: '1951년 6월, 캄캄한 밤', goal: '바위를 오르는 해병을 지킨다'},
  intro: [
    {t: 0, pos: [-30, 27, -4], look: [6, 24, -112], fov: 50}, {t: 3.2, pos: [-2, 21, 4], look: [4, 23, -110], fov: 42},
    {t: .4, who: '노을 하사', text: '해병들이 줄을 잡고 절벽을 탄다. 소리 내지 마.', mark: ['절벽', '소리']},
    {t: 3, who: '노을 하사', text: '총구가 번쩍일 때만 보인다. 그때 쏴.', mark: ['번쩍일 때']},
  ],
  allies: [
    {id: 'rope1', nation: 'KR', type: 'rok_marine', n: 4, path: 'climb', from: .2, ai: 'march', v: 1.2, gap: 3.4, label: '해병'},
    {id: 'rope2', nation: 'KR', type: 'rok_marine', n: 4, path: 'climb', from: .14, ai: 'march', v: 1.25, gap: 3.4, delay: 24, label: '해병'},
  ],
  groups: [
    {id: 'c1', type: 'nk_mg', n: 1, spot: 'mg:cleft_2', ai: 'gunner', delay: 7, alarmed: true, special: true, marked: 'shot', label: '바위 틈 총구'},
    {id: 'c2', type: 'nk_mg', n: 1, spot: 'mg:cleft_1', ai: 'gunner', delay: 23, alarmed: true, special: true, marked: 'shot', label: '바위 틈 총구'},
    {id: 'c3', type: 'nk_mg', n: 1, spot: 'mg:cleft_3', ai: 'gunner', delay: 39, alarmed: true, special: true, marked: 'shot', label: '바위 틈 총구'},
    {id: 'rim', type: NK, n: 5, at: [16, -130], spread: 9, ai: 'guard', delay: 54, alarmed: true},
    {id: 'c4', type: 'nk_mg', n: 1, spot: 'mg:cleft_4', ai: 'gunner', delay: 71, alarmed: true, special: true, marked: 'shot', label: '바위 틈 총구'},
  ],
  objectives: [
    {id: 'guns', text: '바위 틈 총구 잠재우기 {n}/{of}', type: 'special', ids: ['c1', 'c2', 'c3', 'c4'], of: 4, main: true},
    {id: 'top', text: '꼭대기에 오른 해병 {n}/{of}', type: 'reach', group: ['rope1', 'rope2'], of: 6, main: true},
    {id: 'keep', text: '바위 타는 해병 지키기', type: 'protect', group: ['rope1', 'rope2'], total: 8, max: 2, main: true},
    {id: 'sure', text: '빗나간 탄 넷 안으로', type: 'sureShot', max: 4, main: false},
  ],
  supports: [],
  script: [
    say(1.2, '왼쪽 바위 아래, 해병 넷. 숨소리도 없이 오른다.', ['해병 넷']),
    say(8.4, '번쩍였다. 오른쪽 바위 틈. 불빛 바로 위를 겨눠.', ['번쩍였다', '오른쪽']),
    say({dead: 'c1'}, '하나. 어디서 쐈는지도 모를 거다.', ['하나']),
    say(17, '“Your turn, Marines.” 저희가 오르던 산입니다. 조심하세요.', ['조심하세요'], US('미 제1해병사단')),
    say(24.4, '이번엔 왼쪽 틈. 두 번째 줄이 바위에 붙었다.', ['왼쪽 틈']),
    say(40.4, '더 위, 가운데. 불빛이 짧다.', ['더 위', '가운데']),
    // 바뀜: 적이 조명탄을 올린다. 우리 쪽 해병이 바위에 그대로 드러난다
    {when: {t: 53}, do: 'flare', at: [2, -106], h: 62, life: 22}, {when: {t: 53.6}, do: 'order', group: ['rope1', 'rope2'], halt: 5},
    say(54, '저쪽 조명탄이다! 해병이 다 보인다. 꼭대기부터 막아.', ['조명탄', '꼭대기']),
    say(64.6, '포는 저희가 계속 쏘겠습니다. 발밑을 보세요.', ['포는 저희가'], US('미 제1해병사단')),
    say(72.4, '마지막 틈이다. 오른쪽 위, 꼭대기 바로 밑.', ['마지막 틈', '오른쪽 위']),
    {...say({all: [{obj: 'guns'}, {obj: 'top'}]}, '다 올라갔다. 안개 위로 날이 샌다.', ['다 올라갔다']), id: 'done'},
    {when: {after: 'done', t: 0}, do: 'time', k: .7},
    say({after: 'done', t: 3.4}, '저 봉우리가 스물네 번째다.', ['스물네 번째']), {when: {after: 'done', t: 6.4}, do: 'win'},
  ],
  ending: {
    win: '해병들은 소리 없이 바위를 올라 새벽을 맞았습니다. 스물네 개 고지를 하나씩 넘어 도솔산에 닿았습니다.',
    lose: '바위 밑으로 내려와 다음 어둠을 기다립니다.',
  } },

// ------------------------------------------------------------------ 29 봉당덕리, 강뉴부대
// 정찰대보다 먼저 숲을 읽는다. 숲 가장자리에서 움직이는 사람 가운데 하나는 지게를 진 우리 짐꾼이다.
{ id: 'g2-29', battle: 'bongdang', name: '처음 걷는 산', kind: 'escort',
  env: {id: 'spring_hills', variant: {site: 'kagnew', season: 'summer', time: 'day', weather: 'clear'}},
  weapon: 'unertl', weaponFree: true, time: 125, autoEnd: false, wind: {speed: 1.4, dir: .3, gust: .3}, temp: 31, enemyFocus: .7, foeAcc: .4,
  brief: {place: '강원 화천, 봉당덕리 산골', date: '1951년 8월 중순 한낮', goal: '강뉴부대 정찰대를 함께 데려온다'},
  intro: [
    {t: 0, pos: [-24, 24, 4], look: [6, 3, -130], fov: 50}, {t: 3.2, pos: [-2, 18.6, 4], look: [4, 3, -120], fov: 42},
    {t: .4, who: '노을 하사', text: '에티오피아 강뉴부대다. 전선에 나온 지 사흘 됐다.', mark: ['강뉴부대']},
    {t: 3, who: '노을 하사', text: '이 산이 처음이다. 우리가 먼저 숲을 읽어 주자.', mark: ['먼저 숲을']},
  ],
  paths: {
    kag_in: [[-56, -58], [-32, -78], [-8, -100], [16, -124], [44, -150]],
    kag_out: [[22, -120], [4, -106], [-14, -86], [-22, -64], [-19, -44], [-10, -28]],
    porter: [[27, -151], [14, -149], [4, -146], [-14, -136], [-26, -118], [-30, -96], [-34, -70]],
    right: [[98, -156], [74, -128], [50, -106], [28, -100], [10, -96]],
    left: [[-108, -152], [-86, -120], [-66, -92], [-48, -72], [-30, -56]],
  },
  allies: [
    {id: 'kag', nation: 'ET', type: 'eth_rifle', n: 7, path: 'kag_in', from: .34, ai: 'march', v: 1.35, gap: 4, label: '강뉴부대'},
    {id: 'aid', nation: 'ET', type: 'eth_rifle', n: 2, path: 'kag_out', from: .06, ai: 'stretcher', v: 1.75, gap: 2.1, delay: 52, label: '다친 전우'},
    {id: 'us', nation: 'US', type: 'us_rifle', n: 2, at: [-8, -76], spread: 1.5, face: 0, ai: 'guard', untouchable: true, wound: false, count: false, label: '미 제32연대'},
  ],
  civilians: [{id: 'porter', type: 'porter', n: 1, path: 'porter', v: 1.05, marked: false, label: '우리 짐꾼'}],
  groups: [
    {id: 'amb', type: PVA, n: 4, at: [38, -153], spread: 8, ai: 'guard', face: 2.6},
    {id: 'mg', type: 'pvas_rifle', gun: 'mg', n: 1, at: [56, -146], spread: 0, ai: 'gunner', delay: 20, alarmed: true, special: true, label: '숲 가장자리 기관총'},
    {id: 'r1', type: PVA, n: 6, path: 'right', from: .06, ai: 'assault', cols: 2, delay: 30, alarmed: true},
    {id: 'l1', type: PVA, n: 7, path: 'left', from: .06, ai: 'assault', cols: 2, delay: 54, alarmed: true},
    {id: 'last', type: PVA, n: 5, path: 'right', from: .06, ai: 'assault', cols: 2, delay: 74, alarmed: true},
  ],
  objectives: [
    {id: 'home', text: '함께 온 전우 {n}/{of}', type: 'reach', group: ['kag', 'aid'], of: 7, main: true},
    {id: 'keep', text: '강뉴부대 지키기', type: 'protect', group: ['kag', 'aid'], total: 9, max: 2, main: true},
    {id: 'stop', text: '숲에서 나온 적 저지 {n}/{of}', type: 'kill', of: 13, main: true},
    {id: 'calm', text: '짐꾼을 놀라게 하지 않기', type: 'calm', max: 0, main: false},
  ],
  supports: [{id: 'smoke', left: 1, cd: 25}, {id: 'mortar', left: 1, cd: 30}],
  script: [
    atPost('us'),
    say(1.2, '“셀람.” 안녕하세요. 산이 고향 같네요.', ['산이 고향'], ET),
    say(5, '숲 가장자리에 몇이 움직인다. 쏘기 전에 하나씩 봐.', ['하나씩 봐']),
    say(9.5, '지게 진 사람은 우리 짐꾼이다. 뒤의 넷은 아니다.', ['우리 짐꾼']),
    {when: {any: [{t: 19}, {alarm: true}]}, do: 'order', group: 'kag', ai: 'hold'}, {when: {t: 19}, do: 'order', group: 'amb', alarm: true},
    say({any: [{t: 21}, {alarm: true}]}, '시작됐다. 정찰대가 멈췄다. 숲 오른쪽 끝, 기관총이 온다.', ['기관총']),
    say(31, '오른쪽으로 돌아온다. 길을 끊으려는 거다.', ['오른쪽']),
    say(39.6, '저희가 옆 능선을 지키겠습니다. 부르면 갑니다.', ['옆 능선'], US('미 제32연대')),
    dodam(48.5, '정찰대, 내려와라. 다친 사람부터.', ['다친 사람부터']),
    say(52.6, '“으지흐 넨.” 우리 여기 있어요. 업고 갑니다.', ['업고 갑니다'], ET),
    {when: {t: 51}, do: 'order', group: 'kag', ai: 'withdraw', path: 'kag_out', v: 2.1},
    say(57.6, '이번엔 왼쪽이다. 내려오는 길 앞을 비워.', ['왼쪽']),
    say(63.6, '“Easy now.” 천천히요. 들것은 같이 들죠.', ['같이'], US('미 제32연대')),
    say(70, '업고, 붙들고, 아무도 두고 오지 않는다.', ['아무도']),
    {...say({all: [{obj: 'home'}, {obj: 'stop'}]}, '다 같이 내려왔다.', ['다 같이']), id: 'done'},
    say({after: 'done', t: 2.6}, '“으나메세그날렌.” 고맙습니다, 형제여.', ['고맙습니다'], ET), {when: {after: 'done', t: 6}, do: 'win'},
  ],
  ending: {
    win: '먼 나라에서 온 전우들은 네 시간 남짓한 첫 싸움을 치르고 다친 동료와 함께 내려왔습니다.',
    lose: '골짜기 아래로 물러나 다시 길을 찾습니다.',
  } },

// ------------------------------------------------------------------ 30 피의 능선
// 통나무 덮개 틈 다섯에 포탄을 한 발씩 밀어 넣는다. 그런데 마지막 봉우리에서는 아무도 쏘지 않는다.
{ id: 'g2-30', battle: 'bloodyridge', name: '통나무 덮개 다섯', kind: 'mounted',
  env: {id: 'trench_hill', variant: {site: 'slits', season: 'summer', time: 'day', weather: 'overcast'}},
  weapon: 'rr75', time: 125, autoEnd: false, ammo: {mag: 1, reserve: 13}, wind: {speed: 1.6, dir: 3.14, gust: .2}, enemyAcc: .7, enemyFocus: .55, foeAcc: .42,
  brief: {place: '강원 양구, 983고지 능선', date: '1951년 8월 말, 비 그친 낮', goal: '능선을 오르는 부대의 앞을 연다'},
  intro: [
    {t: 0, pos: [-28, 18, -4], look: [4, 16, -150], fov: 50}, {t: 3.2, pos: [-2, 4.6, 4], look: [0, 15, -150], fov: 42},
    {t: .4, who: '노을 하사', text: '나무 한 그루 안 남았다. 검은 틈 다섯이 총구다.', mark: ['검은 틈 다섯']},
    {t: 3, who: '노을 하사', text: '무반동총 열네 발. 틈 하나에 한 발씩 넣자.', mark: ['한 발씩']},
  ],
  allies: [
    {id: 'left', nation: 'KR', type: ['rok_rifle', 'rok_rifle', 'rok_officer'], n: 6, path: 'climb_left', from: .2, ai: 'advance', v: 1.55, gap: 4, label: '국군 36연대'},
    {id: 'right', nation: 'US', type: 'us_rifle', n: 5, path: 'climb_right', from: .17, ai: 'advance', v: 1.7, gap: 4, delay: 30, label: '미 9연대'},
  ],
  groups: [
    {id: 'b1', type: 'nk_mg', n: 1, spot: 'mg:bunker_1', ai: 'gunner', delay: 2, alarmed: true, special: true, label: '통나무 덮개'},
    {id: 'b2', type: 'nk_mg', n: 1, spot: 'mg:bunker_2', ai: 'gunner', delay: 8, alarmed: true, special: true, label: '통나무 덮개'},
    {id: 'tr1', type: NK, n: 4, at: [-22, -132], spread: 8, ai: 'guard', delay: 14, alarmed: true},
    {id: 'b3', type: 'nk_mg', n: 1, spot: 'mg:bunker_3', ai: 'gunner', delay: 24, alarmed: true, special: true, label: '통나무 덮개'},
    {id: 'b4', type: 'nk_mg', n: 1, spot: 'mg:bunker_4', ai: 'gunner', delay: 38, alarmed: true, special: true, label: '통나무 덮개'},
    {id: 'tr2', type: NK, n: 5, at: [24, -130], spread: 8, ai: 'guard', delay: 44, alarmed: true},
    {id: 'b5', type: 'nk_mg', n: 1, spot: 'mg:bunker_5', ai: 'gunner', delay: 56, alarmed: true, special: true, label: '통나무 덮개'},
  ],
  objectives: [
    {id: 'slits', text: '통나무 덮개 잠재우기 {n}/{of}', type: 'special', ids: ['b1', 'b2', 'b3', 'b4', 'b5'], of: 5, main: true},
    {id: 'top', text: '봉우리에 닿은 사람 {n}/{of}', type: 'reach', group: ['left', 'right'], of: 7, main: true},
    {id: 'keep', text: '오르는 부대 지키기', type: 'protect', group: ['left', 'right'], total: 11, max: 4, main: true},
    {id: 'save', text: '포탄 다섯 발 남기기', type: 'ammoLeft', of: 5, main: false},
  ],
  supports: [{id: 'smoke', left: 2, cd: 22}],
  script: [
    say(1.2, '왼쪽 첫 번째 틈. 통나무 밑 어두운 데를 봐.', ['첫 번째 틈']),
    say(9, '두 번째가 깨어났다. 오르는 부대를 겨눈다.', ['두 번째']),
    say({shots: 3}, '뒷불길이 크다. 저쪽도 우리 자리를 봤을 거다.', ['뒷불길']),
    {when: {shots: 11}, do: 'ammo', n: 3}, say({shots: 11}, '탄약수가 세 발 더 지고 올라왔다. 아껴 쓰자.', ['세 발 더']), {when: {shots: 16}, do: 'ammo', n: 3},
    {when: {t: 27}, do: 'barrage', at: [-4, -15], n: 3, spread: 8, size: .75, gap: .8, by: 'enemy', safe: false}, say(26.4, '박격포다. 숙여!', ['숙여']),
    say(31, '“Our turn.” 이제 저희 차례입니다. 오른쪽으로 붙습니다.', ['오른쪽으로'], US('미 9연대')),
    say(39, '능선 가운데, 네 번째 틈.', ['네 번째']),
    {when: {t: 52}, do: 'barrage', at: [5, -15], n: 4, spread: 9, size: .75, gap: .7, by: 'enemy', safe: false}, say(51.4, '또 온다. 숙였다가 쏴.', ['숙였다가']),
    say(57, '봉우리 바로 밑, 다섯 번째다. 저것만 남았다.', ['다섯 번째']),
    // 바뀜: 마지막 봉우리는 비어 있다
    {...say({all: [{obj: 'slits'}, {obj: 'top'}]}, '…총소리가 없다.', ['총소리가 없다']), id: 'quiet'}, {when: {after: 'quiet', t: 0}, do: 'music', name: null},
    dodam({after: 'quiet', t: 2.8}, '봉우리다. 비었다. 아무도 없다.', ['비었다']),
    say({after: 'quiet', t: 6.2}, '저 너머에 능선이 또 하나 있다.', ['또 하나']), {when: {after: 'quiet', t: 9.4}, do: 'win'},
  ],
  ending: {
    win: '올라가 보니 봉우리는 비어 있었습니다. 나무도 풀도 남지 않은 그곳을 사람들은 피의 능선이라고 불렀습니다.',
    lose: '비탈 아래로 내려와 다시 오를 길을 찾습니다.',
  } },

// ------------------------------------------------------------------ 31 펀치볼
// 상자를 나르는 두 사람이 숨은 동굴 입구를 일러 준다. 동굴은 쏠 때만 입을 열고, 안개가 들고 나는 사이 해병이 한 줄로 오른다.
{ id: 'g2-31', battle: 'punchbowl', name: '숨 쉬는 동굴', kind: 'sniper',
  env: {id: 'mountain_ridge', variant: {site: 'crest', season: 'autumn', time: 'day', weather: 'mist'}},
  weapon: 'unertl', weaponFree: true, time: 128, autoEnd: false, wind: {speed: 2.2, dir: .8, gust: .4}, enemyAcc: .7, enemyFocus: .45, foeAcc: .2,
  brief: {place: '강원 양구, 해안분지 북쪽 능선', date: '1951년 9월, 안개 낀 낮', goal: '동굴 진지를 잠재워 해병의 길을 연다'},
  intro: [
    {t: 0, pos: [-24, 30, -2], look: [8, 36, -150], fov: 50}, {t: 3.2, pos: [-2, 21, 4], look: [6, 33, -145], fov: 42},
    {t: .4, who: '노을 하사', text: '바위에 동굴이 셋. 쏠 때만 입을 연다.', mark: ['동굴이 셋']},
    {t: 3, who: '노을 하사', text: '먼저 겨눠 두고 기다려. 서두르면 못 맞힌다.', mark: ['기다려']},
  ],
  paths: {ridge: [[92, -168], [66, -158], [44, -150], [26, -142], [14, -134]]},
  allies: [{id: 'file', nation: 'KR', type: 'rok_marine', n: 8, path: 'trail', from: .4, ai: 'march', v: 1.45, gap: 3.6, label: '해병'}],
  groups: [
    {id: 'box', type: 'nk_rifle', n: 2, at: [4, -112], spread: 2.4, ai: 'work', workTo: [-10, -7.5]},
    {id: 'cave1', type: 'nk_mg', n: 1, spot: 'cover:cave_1', ai: 'guard', delay: 10, alarmed: true, special: true, marked: 'shot', label: '동굴 입구'},
    {id: 'cave2', type: 'nk_mg', n: 1, spot: 'cover:cave_2', ai: 'guard', delay: 25, alarmed: true, special: true, marked: 'shot', label: '동굴 입구'},
    {id: 'sk', type: NK, n: 4, at: [2, -138], spread: 9, ai: 'guard', delay: 36, alarmed: true},
    {id: 'cave3', type: 'nk_mg', n: 1, spot: 'cover:cave_3', ai: 'guard', delay: 52, alarmed: true, special: true, marked: 'shot', label: '동굴 입구'},
    {id: 'cut', type: NK, n: 7, path: 'ridge', from: .1, ai: 'assault', cols: 2, delay: 66, alarmed: true},
  ],
  objectives: [
    {id: 'caves', text: '동굴 입구 잠재우기 {n}/{of}', type: 'special', ids: ['cave1', 'cave2', 'cave3'], of: 3, main: true},
    {id: 'top', text: '능선에 오른 해병 {n}/{of}', type: 'reach', group: 'file', of: 5, main: true},
    {id: 'keep', text: '한 줄로 오르는 해병 지키기', type: 'protect', group: 'file', total: 8, max: 3, main: true},
    {id: 'sure', text: '빗나간 탄 다섯 안으로', type: 'sureShot', max: 5, main: false},
  ],
  supports: [{id: 'air', left: 1, cd: 40}],
  script: [
    say(1.2, '왼쪽 아래 해병 여덟. 앞사람이 지뢰를 걷는다.', ['지뢰']),
    say(4.8, '상자를 나르는 둘. 들어가는 데가 동굴이다.', ['상자를 나르는 둘']),
    say(11, '저기다. 첫 번째 입, 왼쪽 바위. 백이십 미터.', ['첫 번째 입', '왼쪽 바위']),
    {when: {t: 16}, do: 'order', group: 'file', halt: 5}, say(16, '줄이 멈췄다. 지뢰를 찾았다. 그동안 막아 줘.', ['멈췄다']),
    {when: {t: 22}, do: 'weather', fog: .0062}, say(22.6, '안개가 든다. 겨눈 자리를 놓지 마.', ['안개']),
    {when: {t: 33}, do: 'weather', fog: .0022}, say(33.4, '걷힌다. 두 번째 입, 오른쪽 바위.', ['두 번째 입', '오른쪽 바위']),
    {when: {t: 45}, do: 'order', group: 'file', halt: 5}, {when: {t: 46}, do: 'weather', fog: .0062}, say(46, '또 안개다. 숨부터 골라.', ['숨부터']),
    say(52.8, '안개 속에서 번쩍인다. 세 번째다. 더 위, 더 멀리.', ['세 번째', '더 위']),
    // 바뀜: 안개가 한꺼번에 걷히며 분지가 드러난다
    {when: {t: 60}, do: 'weather', fog: .0005}, say(61, '한꺼번에 걷힌다. 능선 오른쪽에 뛰는 적이 보인다!', ['능선 오른쪽']),
    saebyeok(68, '코르세어가 위에 있습니다. 지금 부를 수 있습니다.', ['코르세어']),
    {...say({all: [{obj: 'caves'}, {obj: 'top'}]}, '다 올랐다. 뒤를 봐, 참매.', ['뒤를 봐']), id: 'done'},
    say({after: 'done', t: 3}, '꼭 그릇 같다. 안개가 물처럼 고였다.', ['그릇']), say({after: 'done', t: 6.6}, '“See you at the top.” 꼭대기에서 만납시다.', ['꼭대기'], US('미 해병대')), {when: {after: 'done', t: 9.8}, do: 'win'},
  ],
  ending: {
    win: '해병들은 지뢰를 치우며 한 줄로 능선에 올랐습니다. 발아래로 그릇처럼 둥근 분지가 다 내려다보였습니다.',
    lose: '안개 속으로 물러나 다시 동굴을 살핍니다.',
  } },

// ------------------------------------------------------------------ 32 단장의 능선
// 돌무더기 앞에 선 우리 전차 줄을 지킨다. 공병이 길을 여는 동안 풀더미를 먼저 찾고, 포 옆에 쌓인 탄약을 맞히면 셋이 한꺼번에 조용해진다.
{ id: 'g2-32', battle: 'heartbreak', name: '전차가 달리는 골짜기', kind: 'chain',
  env: {id: 'road_pass', variant: {site: 'mundung', season: 'autumn', time: 'day', weather: 'clear'}},
  weapon: 'm2sniper', time: 118, autoEnd: false, wind: {speed: 1, dir: .2, gust: .3}, temp: 6, enemyFocus: .7, foeAcc: .4,
  brief: {place: '강원 양구, 문등리 골짜기', date: '1951년 10월의 아침', goal: '골짜기를 달리는 우리 전차를 지킨다'},
  intro: [
    {t: 0, pos: [-30, 28, 2], look: [-4, 3, -140], fov: 52}, {t: 3.2, pos: [-2, 22.4, 4], look: [0, 4, -150], fov: 42},
    {t: .4, who: '미 공병', portrait: 'us', text: '“Road crew.” 길 만드는 사람들입니다. 앞장설게요.', mark: ['길 만드는']},
    {t: 3, who: '노을 하사', text: '저 길로 전차가 간다. 풀더미를 의심해.', mark: ['풀더미']},
  ],
  paths: {
    tank_road: [[-41, -9], [-35, -30], [-27, -50], [-18, -71], [-10, -92], [-4, -113], [-2, -134], [-5, -157], [-10, -178], [-14, -200], [-12, -220], [-7, -242], [1, -263], [10, -283], [17, -303], [23, -324], [29, -346]],
    fix: [[-13, -97], [-9, -104], [-6.5, -108]], off: [[-6.5, -108], [-11, -101], [-17, -94]],
    slope_r: [[88, -152], [64, -146], [42, -140], [20, -128], [2, -114]],
    slope_l: [[-84, -176], [-60, -166], [-38, -156], [-20, -152], [-6, -150]],
  },
  vehicles: [
    {id: 't1', type: 'm4a3e8', side: 'ally', path: 'tank_road', from: .162, speed: 3.2, stopAt: .279, people: 5, group: 'tanks', hp: 120, reload: 11, crew: 0, label: '선두 전차'},
    {id: 't2', type: 'm4a3e8', side: 'ally', path: 'tank_road', from: .12, speed: 3.2, stopAt: .251, people: 5, group: 'tanks', hp: 120, reload: 13, crew: 0, label: '우리 전차'},
    {id: 't3', type: 'm4a3e8', side: 'ally', path: 'tank_road', from: .08, speed: 3.2, stopAt: .223, people: 5, group: 'tanks', hp: 120, reload: 15, crew: 0, label: '우리 전차'},
    {id: 'at1', type: 'zis3_gun', pos: [-47, -140], yaw: -2.48, gun: true, reload: 5, cargo: 'ammo', special: true, crew: 0, crewGroup: 'g1', label: '풀더미 밑 대전차포'},
    {id: 'at2', type: 'zis3_gun', pos: [48, -168], yaw: 2.38, gun: true, reload: 5, cargo: 'ammo', special: true, crew: 0, crewGroup: 'g2', label: '풀더미 밑 대전차포'},
    {id: 'at3', type: 'zis3_gun', pos: [-38, -224], yaw: -2.76, gun: true, reload: 5, cargo: 'ammo', special: true, crew: 0, crewGroup: 'g3', label: '풀더미 밑 대전차포'},
  ],
  allies: [{id: 'eng', nation: 'US', type: 'us_rifle', n: 3, at: [-13, -97], spread: 2.4, ai: 'guard', face: -.4, clip: 'mortar_load', stay: true, label: '공병'}],
  groups: [
    {id: 'g1', type: 'nk_crew', n: 3, at: [-41.5, -138.5], spread: 2.4, ai: 'work', workTo: [-4, 0]},
    {id: 's1', type: ['nk_rifle', 'nk_smg'], n: 6, path: 'slope_r', from: .06, ai: 'assault', cols: 2, delay: 18, alarmed: true},
    {id: 'g2', type: 'nk_crew', n: 3, at: [50, -170], spread: 2.6, ai: 'guard', face: 2.4},
    {id: 's2', type: ['nk_rifle', 'nk_smg'], n: 7, path: 'slope_l', from: .09, ai: 'assault', cols: 2, delay: 45, alarmed: true},
    {id: 'g3', type: 'nk_crew', n: 3, at: [-36, -226], spread: 2.6, ai: 'guard', face: -2.8},
  ],
  objectives: [
    {id: 'crew', text: '돌파한 전차병 {n}/{of}', type: 'reach', group: 'tanks', of: 10, main: true},
    {id: 'guns', text: '숨은 대전차포 잠재우기 {n}/{of}', type: 'vehicle', ids: ['at1', 'at2', 'at3'], of: 3, main: true},
    {id: 'keep', text: '우리 전차 지키기', type: 'protect', group: 'tanks', total: 15, max: 5, main: true},
    {id: 'chain', text: '탄약을 맞혀 셋 한꺼번에', type: 'chain', of: 3, main: false},
  ],
  supports: [{id: 'smoke', left: 1, cd: 25}, {id: 'mortar', left: 1, cd: 30}],
  script: [
    {when: {t: 0}, do: 'vehicle', id: 'at1', set: {gunT: 10}}, {when: {t: 0}, do: 'vehicle', id: 'at2', set: {gunT: 38}}, {when: {t: 0}, do: 'vehicle', id: 'at3', set: {gunT: 60}},
    say(1.2, '선두 전차가 길로 들어선다. 왼쪽 비탈을 먼저 봐.', ['왼쪽 비탈']),
    say(6, '풀더미가 흔들린다. 바람도 없는데. 백오십 미터.', ['풀더미']),
    say({dead: 'at1'}, '하나. 풀더미가 조용해졌다.', ['조용해졌다']),
    // 바뀜: 돌무더기가 길을 막아 줄이 선다. 공병이 달려가 치운다
    say(14.6, '선두가 섰다. 돌무더기다. 길을 막아 놨다.', ['돌무더기']),
    {when: {t: 15.4}, do: 'order', group: 'eng', ai: 'advance', path: 'fix', v: 3.2}, {when: {arrive: 'eng', n: 3}, do: 'order', group: 'eng', ai: 'guard'},
    say(18.6, '“Watch that rock.” 그 돌 조심해요. 밑에 수류탄이 있어요.', ['그 돌'], US('미 공병')),
    say(24, '오른쪽 비탈에서 내려온다. 폭약을 멨다. 공병부터 지켜.', ['폭약', '공병부터']),
    {when: {t: 33}, do: 'order', group: 'eng', ai: 'withdraw', path: 'off', v: 3.4}, say(33.4, '공병이 물러선다. 터뜨린다!', ['터뜨린다']),
    {id: 'open', when: {t: 37}, do: 'explode', at: [-5, -110], size: 1.2, kind: 'he', by: 'none'},
    {when: {after: 'open', t: 1}, do: 'vehicle', id: ['t1', 't2', 't3'], speed: 5.8, stopAt: null}, say({after: 'open', t: 1.4}, '길이 열렸다. 전차가 다시 달린다!', ['길이 열렸다']),
    {...say({dead: 't1'}, '선두가 멈췄다. 전차병은 빠져나왔다. 뒤차는 비켜 간다.', ['빠져나왔다']), id: 'lost1'}, ...around('lost1', 'open', ['t2', 't3']),
    {...say({dead: 't2'}, '한 대가 멈췄다. 전차병은 빠져나왔다. 뒤차는 비켜 간다.', ['빠져나왔다']), id: 'lost2'}, ...around('lost2', 'open', ['t3']),
    say(42.6, '오른쪽 비탈에도 하나. 불빛이 났다. 백칠십 미터.', ['오른쪽 비탈']),
    dodam(49, '왼쪽 비탈, 또 내려온다. 전차 옆구리를 비워 둬라.', ['왼쪽 비탈']),
    say(60, '마지막 하나는 멀다. 이백삼십. 왼쪽 골짜기 끝.', ['이백삼십']),
    {...say({all: [{obj: 'crew'}, {obj: 'guns'}]}, '전차가 뒤로 돌아 들어갔다. 이제 저 봉우리도 끝이다.', ['뒤로 돌아']), id: 'done'},
    say({after: 'done', t: 3.6}, '“On y est presque.” 거의 다 왔어요. 저 봉우리가 마지막입니다.', ['마지막'], FR), {when: {after: 'done', t: 7}, do: 'win'},
  ],
  ending: {
    win: '공병이 닦은 길로 전차가 골짜기를 달렸습니다. 새벽에 프랑스 병사들이 마지막 봉우리에 올랐습니다.',
    lose: '골짜기 어귀로 물러나 다시 길을 닦습니다.',
  } },

// ------------------------------------------------------------------ 33 크리스마스고지
// 눈보라가 오른쪽으로 부는 성탄절. 흰 덧옷은 보이지 않고 그림자만 움직인다. 바람만큼 왼쪽을 겨눈다.
{ id: 'g2-33', battle: 'christmas', name: '흰옷과 그림자', kind: 'defense',
  env: {id: 'snow_pass', variant: {site: 'hill', season: 'winter', time: 'dawn', weather: 'snow', intensity: .6}},
  weapon: 'unertl', weaponFree: true, time: 125, autoEnd: false, wind: {speed: 6.5, dir: 0, gust: .45}, temp: -18, alt: 1000, enemyAcc: .8, foeAcc: .42,
  brief: {place: '강원 양구 북쪽, 1090고지', date: '1951년 12월, 성탄절 아침', goal: '눈 덮인 봉우리를 되찾는 전우를 돕는다'},
  intro: [
    {t: 0, pos: [-20, 18, 6], look: [8, 16, -158], fov: 50}, {t: 3.2, pos: [-2, 11, 4], look: [4, 14, -150], fov: 42},
    {t: .4, who: '새벽 상병', text: '성탄절입니다. 편지는 다 쓰셨습니까?', mark: ['성탄절']},
    {t: 3, who: '노을 하사', text: '아직. …쉿. 눈밭에 그림자가 움직인다.', mark: ['그림자']},
  ],
  allies: [
    {id: 'line', nation: 'KR', type: 'rokw_rifle', n: 3, at: [-20, -30], spread: 5, ai: 'hold', face: 0, label: '참호의 전우', wound: false, marked: false},
    {id: 'up', nation: 'KR', type: ['rokw_rifle', 'rok_officer', 'rokw_rifle'], n: 8, path: 'counter', from: .14, ai: 'advance', v: 2.8, cols: 2, delay: 50, label: '되오르는 전우'},
  ],
  groups: [
    {id: 'far', type: PVW, n: 5, path: 'saddle', from: .26, ai: 'column', speed: 1.2, gap: 5},
    {id: 'w1', type: PVW, n: 6, path: 'left', from: .08, ai: 'assault', v: 3.2, cols: 2, delay: 15, alarmed: true},
    {id: 'w2', type: ['pva_rifle', 'pva_smg', 'pva_grenadier'], n: 7, path: 'mid', from: .08, ai: 'assault', v: 3.2, cols: 3, delay: 31, alarmed: true},
    {id: 'peak', type: 'pva_mg', n: 1, at: [24, -160], spread: 0, ai: 'gunner', delay: 50, alarmed: true, special: true, label: '봉우리의 기관총'},
    {id: 'w3', type: PVW, n: 6, path: 'right', from: .08, ai: 'assault', v: 3.2, cols: 2, delay: 57, alarmed: true},
    {id: 'top', type: PVW, n: 4, at: [6, -156], spread: 7, ai: 'guard', delay: 62, alarmed: true},
  ],
  objectives: [
    {id: 'up', text: '다시 오른 전우 {n}/{of}', type: 'reach', group: 'up', of: 5, main: true},
    {id: 'stop', text: '눈비탈의 적 저지 {n}/{of}', type: 'kill', of: 12, main: true},
    {id: 'keep', text: '되오르는 전우 지키기', type: 'protect', group: 'up', total: 8, max: 3, main: true},
    {id: 'line', text: '참호 앞을 지키기', type: 'breach', group: '*', max: 4, main: false},
    {id: 'long', text: '이백오십 미터 너머 명중', type: 'longest', of: 250, main: false},
  ],
  supports: [{id: 'mortar', left: 1, cd: 30}, {id: 'smoke', left: 1, cd: 25}],
  script: [
    say(1.2, '먼 고갯마루, 이백육십. 흰옷 다섯이 줄지어 간다.', ['이백육십', '흰옷']),
    say(5, '바람이 오른쪽으로 세다. 한 뼘 왼쪽을 겨눠.', ['한 뼘 왼쪽']),
    say(16, '깡통 줄이 울렸다. 왼쪽 비탈. 그림자를 봐.', ['깡통 줄', '그림자']),
    say(32, '가운데로 온다. 가까우면 바람은 잊어라.', ['가운데']),
    dodam(42, '봉우리를 빼앗겼다. 되찾으러 올라간다.', ['되찾으러']),
    {when: {t: 47}, do: 'barrage', at: [14, -160], n: 7, spread: 14, size: 1.2, gap: .4, by: 'ally', kind: 'snow'},
    say(52, '우리 쪽이 오른다. 봉우리의 기관총을 막아 줘.', ['기관총']),
    say(66, '참호가 얼어서 미끄럽다. 천천히들 간다.', ['천천히']),
    {...say({all: [{obj: 'up'}, {obj: 'stop'}]}, '올랐다. …눈이 다 덮는다.', ['올랐다']), id: 'done'},
    saebyeok({after: 'done', t: 3.2}, '새해는 저 위에서 맞겠습니다.', ['새해']), {when: {after: 'done', t: 6.4}, do: 'win'},
  ],
  ending: {
    win: '성탄절에 내준 봉우리를 며칠 만에 되찾았습니다. 병사들은 눈 덮인 고지 위에서 새해를 기다렸습니다.',
    lose: '언 참호로 물러나 손을 녹이고 다시 오릅니다.',
  } },

// ------------------------------------------------------------------ 34 불모고지
// 자리를 바꾸던 한 시간에 들이닥친 밤. 교통호 입구 둘을 막는 동안 사람들이 한 무리씩 빠진다. 고지는 내주고 사람은 데려온다.
{ id: 'g2-34', battle: 'bulmo', name: '자리를 바꾸던 밤', kind: 'night',
  env: {id: 'trench_hill', variant: {site: 'mouths', season: 'spring', time: 'night', weather: 'mist'}},
  weapon: 'm1919', time: 122, autoEnd: false, wind: {speed: 1, dir: .3, gust: .2}, temp: 3, enemyAcc: .6, enemyFocus: .5, foeAcc: .2,
  brief: {place: '경기 연천 북쪽, 266고지', date: '1953년 3월 23일 밤', goal: '교통호 입구 둘을 막고 사람들을 빼낸다'},
  intro: [
    {t: 0, pos: [-18, 15, 6], look: [2, 3, -96], fov: 50}, {t: 3.2, pos: [-1, 5, 4], look: [0, 4, -90], fov: 46},
    {t: .4, who: '콜롬비아 대대', portrait: 'co', text: '“Buenas noches.” 안녕하세요. 교대하러 왔습니다.', mark: ['교대하러']},
    {t: 3, who: '노을 하사', text: '하필 지금이다. 안개 속에 발소리가 많다.', mark: ['발소리']},
  ],
  paths: {
    // 능선 바로 뒤에서 나와 교통호 입구로 쏟아진다
    mouth_left: [[-59, -123], [-56, -118], [-47, -101], [-36, -89], [-29, -78], [-20, -58], [-9, -36]],
    mouth_right: [[59, -123], [56, -118], [48, -102], [36, -92], [27, -84], [19, -62], [11, -40]],
  },
  allies: [
    {id: 'r1', nation: 'CO', type: 'col_rifle', n: 4, path: 'out', from: .3, ai: 'withdraw', v: 2.7, gap: 3, delay: 7, label: '콜롬비아 대대'},
    {id: 'r2', nation: 'CO', type: 'col_rifle', n: 4, path: 'out', from: .16, ai: 'withdraw', v: 2.6, gap: 3, delay: 25, label: '콜롬비아 대대'},
    {id: 'dig', nation: 'CO', type: 'col_rifle', n: 3, at: [0, -76], spread: 2.4, ai: 'guard', clip: 'mortar_load', delay: 30, label: '무너진 벙커'},
    {id: 'aid', nation: 'CO', type: 'col_rifle', n: 2, path: 'out', from: .3, ai: 'stretcher', v: 2, gap: 2.1, delay: 52, label: '들것'},
  ],
  groups: [
    {id: 'l1', type: PVW, n: 7, path: 'mouth_left', from: .06, ai: 'assault', v: 3.4, cols: 3, delay: 6, alarmed: true},
    {id: 'r_1', type: PVW, n: 7, path: 'mouth_right', from: .06, ai: 'assault', v: 3.4, cols: 3, delay: 17, alarmed: true},
    {id: 'l2', type: PVW, n: 8, path: 'mouth_left', from: .06, ai: 'assault', v: 3.4, cols: 3, delay: 33, alarmed: true},
    {id: 'r_2', type: ['pva_rifle', 'pva_smg', 'pva_grenadier'], n: 8, path: 'mouth_right', from: .06, ai: 'assault', v: 3.4, cols: 3, delay: 44, alarmed: true},
    {id: 'l3', type: PVW, n: 7, path: 'mouth_left', from: .06, ai: 'assault', v: 3.4, cols: 3, delay: 65, alarmed: true},
    {id: 'r_3', type: PVW, n: 7, path: 'mouth_right', from: .06, ai: 'assault', v: 3.4, cols: 3, delay: 71, alarmed: true},
  ],
  objectives: [
    {id: 'out', text: '빠져나온 사람 {n}/{of}', type: 'reach', group: ['r1', 'r2', 'dig', 'aid'], of: 9, main: true},
    {id: 'keep', text: '물러나는 전우 지키기', type: 'protect', group: ['r1', 'r2', 'dig', 'aid'], total: 13, max: 4, main: true},
    {id: 'gate', text: '교통호 입구 둘 막기', type: 'breach', group: '*', max: 5, main: true},
  ],
  supports: [{id: 'flare', left: 2, cd: 14}, {id: 'artillery', left: 1, cd: 40}],
  script: [
    {when: {t: 3}, do: 'barrage', at: [0, -92], n: 9, spread: 26, size: 1.1, gap: .5, by: 'enemy'},
    say(3.6, '포격이다! 전화가 끊겼다. 사람들이 다 참호 안에 있다.', ['참호 안에']),
    {when: {t: 6.5}, do: 'flare', at: [-14, -96], h: 78, life: 26},
    say(8.4, '왼쪽 입구. 쏟아진다. 짧게 끊어 쏴.', ['왼쪽 입구', '짧게']),
    say(14, '“Hasta mañana.” 먼저 내려갑니다. 내일 봐요.', ['내일 봐요'], CO),
    say(18.6, '이번엔 오른쪽. 총열이 달기 전에 돌려.', ['오른쪽']),
    {when: {t: 28}, do: 'barrage', at: [4, -88], n: 5, spread: 9, size: 1.2, gap: .35, by: 'enemy'}, {when: {t: 29}, do: 'sound', name: 'building_collapse', vol: .9, dist: .2},
    say(31, '벙커가 내려앉았다. 안에 사람이 있다. 셋이 파낸다.', ['사람이 있다']),
    {when: {t: 34}, do: 'flare', at: [6, -100], h: 78, life: 26},
    say(39.4, '모래주머니 하나만 더 쌓읍시다. 저희도 옆에 있습니다.', ['옆에'], US('미 제7사단')),
    say(46, '파낼 때까지만 버티자.', ['버티자']),
    {...say(54, '“¡Aquí estamos!” 우리 여기 있어요! 다 꺼냈어요!', ['다 꺼냈어요'], CO), id: 'dug'}, {when: {after: 'dug', t: .4}, do: 'order', group: 'dig', ai: 'withdraw', path: 'out', v: 2.4},
    {when: {t: 60}, do: 'flare', at: [-4, -92], h: 78, life: 28},
    dodam(63, '고지는 내준다. 사람은 한 명도 두고 오지 마라.', ['사람은']),
    say(71.5, '양쪽에서 온다. 들것이 아직 길 위에 있다.', ['들것']),
    {...say({obj: 'out'}, '모두 내려갔다.', ['모두']), id: 'done'}, {when: {after: 'done', t: .5}, do: 'music', name: null},
    say({after: 'done', t: 2.8}, '내일 보자던 목소리 하나가 안 들린다.', ['내일 보자던']),
    say({after: 'done', t: 6.4}, '우리도 간다, 참매.', ['우리도']), {when: {after: 'done', t: 9}, do: 'win'},
  ],
  ending: {
    win: '버텼지만 고지는 넘어갔습니다. 사람들은 무너진 벙커에서 동료를 끌어내 남동쪽 비탈에서 아침을 맞았습니다.',
    lose: '뒤쪽 교통호로 물러나 남은 사람을 다시 찾습니다.',
  } },
];
