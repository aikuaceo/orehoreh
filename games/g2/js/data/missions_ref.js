// 본보기 임무 일곱 (g2engine). 다른 묶음(missions_a~d)과 같은 모양이며, 임무를 처음 쓰는 사람은 이 파일부터 읽는다.
//   strait 함포, chuncheon 정밀 저격, nakdong 강을 건너는 적 막기, seoul 시가 엄호, jangjin 눈보라 속의 방어, jipyeongri 거치 화기와 밤, armistice 쏘지 않는 임무
// 칸의 뜻은 spec/g2_mission_guide.md, 길과 자리 이름은 spec/g2_places.md, 사실은 spec/battles.md 와 shared/campaign.js, 바람과 빛은 story.js 의 쪽지와 맞춘다.
// 여기서 at 은 '싸움이 시작된 뒤 몇 초' 이거나 조건(when) 한 덩어리다.

const when = at => typeof at === 'number' ? {t: at} : at;
const say = (at, text, mark = [], o = {}) => ({when: when(at), do: 'radio', text, mark, ...o});                    // 노을 하사 (참매에게는 반말)
const dodam = (at, text, mark, o) => say(at, text, mark, {who: '도담 중위', ...o});
const saebyeok = (at, text, mark, o) => say(at, text, mark, {who: '새벽 상병', ...o});
const act = (at, what, o = {}) => ({when: when(at), do: what, ...o});                                               // 그 밖의 할 일 한 줄

// 함께 싸운 나라의 목소리. 말은 shared/nations.js 의 STORIES 를 따르고, portrait 의 두 글자는 나라 부호
const US = who => ({who: '미군 ' + who, portrait: 'us'}), GB = who => ({who: '영국군 ' + who, portrait: 'gb'}), GR = {who: '그리스 조종사 디미트리스', portrait: 'gr'};
// 제자리를 지키는 이웃 부대: 이미 닿은 사람으로 쳐서 '지켜 낸 사람' 수와 보상이 달라지지 않게 한다
const atPost = gid => ({when: {t: 0}, do: 'call', fn: M => { for (const a of M.actors) if (a.gid === gid) a.arrived = true }});

const NK = ['nk_rifle', 'nk_smg', 'nk_rifle'], PVW = ['pva_rifle', 'pva_smg', 'pva_rifle'], ROK = ['rok_rifle', 'rok_rifle', 'rok_radio', 'rok_rifle'];

export const REFERENCE = [

// ------------------------------------------------------------------ 01 대한해협
// 물결이 자리를 들어 올리는 순간에 쏘고, 물기둥을 보며 고친다. 뒤쪽 갑판의 탄약이 약점. 처음 임무라 지지 않는다.
{ id: 'g2-01', battle: 'strait', name: '밤바다의 수송선', kind: 'naval', noFail: true,
  env: {id: 'strait_sea', variant: {season: 'summer', time: 'night', weather: 'clear'}},
  weapon: 'navalgun', time: 150, zero: 0, ammo: {mag: 1, reserve: 29}, wind: {speed: 4, dir: 3.4, gust: .3}, ambient: 'sea',
  sway: {hip: .5, aim: .2},                                   // 갑판이 물결을 따르는 정도(맨눈, 조준경)
  result: {label: '지켜 낸 뱃길', value: '부산'},
  brief: {place: '부산 동쪽 바다, 대한해협', date: '1950년 6월 26일 새벽', goal: '부산으로 향하는 무장 수송선을 멈춰 세운다'},
  intro: [
    {t: 0, pos: [-13, 7.6, 4], look: [10, 4.6, -60], fov: 46}, {t: 3.6, pos: [-1.2, 7.1, 1.6], look: [70, 4, -650], fov: 26},
    {t: .4, who: '노을 하사', text: '불을 끄고 남쪽으로 가는 큰 배다. 신호를 보내도 대답이 없어.', mark: ['큰 배', '대답이 없어']},
    {t: 3.8, who: '도담 중위', text: '갑판에 무장한 군인이 가득하다. 포 준비.', mark: ['무장한 군인', '포 준비']},
  ],
  vehicles: [
    {id: 'steamer', type: 'enemy_steamer', crew: 0, path: 'sea_lane', from: .1, speed: 5, y: 0, hp: 440, cargo: 'ammo', gun: true, reload: 9, mg: 2, special: true, label: '무장 수송선'},
  ],
  objectives: [
    {id: 'sink', text: '무장 수송선 맞히기 {n}/{of}', type: 'hits', of: 14, main: true},
    {id: 'stern', text: '뒤쪽 갑판의 탄약', type: 'event', flag: 'stern', main: false},
  ],
  supports: [],
  script: [
    dodam(1, '경고 사격에 저쪽이 쏘며 답했다. 배를 멈춰 세워라.', ['멈춰']),
    say(4.6, '뒤쪽 갑판에 탄약 상자. 물결이 우리를 들어 올릴 때 쏴.', ['뒤쪽 갑판', '들어 올릴 때']),
    say(27, '달빛 물길로 들어온다. 배가 검게 드러날 거야.', ['달빛 물길']),
    say({shots: 1}, '물기둥을 봐. 짧으면 위로, 뒤로 떨어지면 앞쪽으로.', ['물기둥', '위로', '앞쪽']),
    {...say({got: {obj: 'sink', n: 5}}, '맞았다. 속도가 떨어진다.', ['맞았다']), id: 'slow'},
    act({got: {obj: 'sink', n: 5}}, 'vehicle', {id: 'steamer', speed: 3}),
    dodam({after: 'slow', t: 6}, '고성정이 왼쪽에서 왔다. 함께 막는다.', ['고성정']),
    act({after: 'slow', t: 7}, 'barrage', {actor: 'steamer', n: 3, spread: 42, size: .8, gap: 1.3, by: 'ally', repeat: 9, max: 5}),
    say({flag: 'stern'}, '탄약에 불이 붙었다. 갑판이 환하다.', ['불이 붙었다']),
    say({got: {obj: 'sink', n: 10}}, '거의 멈췄어. 저 뒤가 부산이다. 한 발씩 끝까지.', ['부산']),
    act({got: {obj: 'sink', n: 10}}, 'vehicle', {id: 'steamer', speed: 1.4}),
  ],
  ending: {
    win: '새벽 한 시 무렵, 무장 수송선이 멈췄습니다. 해군 장병과 가족들이 모은 성금에 정부 지원금을 보태 사 온 우리 해군의 첫 전투함이 부산으로 가는 뱃길을 지켰습니다.',
    lose: '수송선이 어둠 속으로 사라졌습니다. 다시 뒤쫓습니다.',
  } },

// ------------------------------------------------------------------ 02 춘천
// 다리(왼쪽 가운데)와 여울(오른쪽) 두 곳을 번갈아 본다. 우리 마지막 분대가 여울로 돌아오는 동안 다리목과 둑의 기관총을 막는다.
{ id: 'g2-02', battle: 'chuncheon', name: '소양강 다리', kind: 'sniper', noFail: true,
  env: {id: 'soyang_river', variant: {season: 'summer', time: 'morning', weather: 'mist'}},
  weapon: 'm1903a4', weaponFree: true, time: 118, wind: {speed: 2.6, dir: 3.14, gust: .3}, ambient: 'wind', enemyAcc: .7, foeAcc: .45, enemyFocus: .7,
  brief: {place: '춘천, 소양강 다리 남쪽', date: '1950년 6월 27일', goal: '마지막 분대가 강을 건널 때까지 다리를 막는다'},
  intro: [
    {t: 0, pos: [-26, 21, -30], look: [14, 3, -150], fov: 50}, {t: 3, pos: [-5, 18, 3], look: [10, 4, -140], fov: 44},
    {t: .4, who: '노을 하사', text: '다리만 막으면 시내 사람들이 빠져나갈 시간이 생긴다.', mark: ['다리', '시간']},
    {t: 3.2, who: '노을 하사', text: '강 건너에 우리 분대가 아직 있다. 오른쪽 여울로 올 거야.', mark: ['오른쪽 여울']},
  ],
  paths: {shells: [[-34, -30], [-22, -29], [-10, -33], [6, -37], [22, -41]]},
  allies: [
    {id: 'squad', nation: 'KR', type: ROK, n: 8, path: 'ford_east', from: .1, ai: 'withdraw', v: 2.3, gap: 4.2, cols: 2, delay: 19, label: '우리 마지막 분대'},
  ],
  civilians: [
    {id: 'porters', nation: 'KR', type: ['civ_man', 'student', 'civ_man'], n: 3, path: 'shells', from: .3, gap: 5, v: 1.3, label: '포탄을 나르는 시민', marked: false},
  ],
  groups: [
    // 다리 북쪽 끝에서 이야기하는 둘. 첫 발은 참매가 고른다
    {id: 'talk', type: ['nk_smg', 'nk_rifle'], n: 2, at: [9.6, -138], spread: 1, ai: 'talk'},
    // 강둑길을 오가는 셋
    {id: 'patrol', type: NK, n: 3, path: 'bank_north', from: .44, ai: 'patrol', seg: [48, 96], gap: 5},
    // 큰길로 내려오는 줄
    {id: 'column', type: ['nk_officer', 'nk_rifle', 'nk_smg', 'nk_rifle'], n: 4, path: 'village', from: .45, ai: 'column', cols: 2, gap: 3},
    // 우리 분대가 물에 들어서면 둑 위의 기관총이 여울을 쓴다
    {id: 'mg', type: 'nk_mg', n: 1, spot: 'mg:0', ai: 'gunner', special: true, label: '둑 위의 기관총', delay: 24, alarmed: true},
    {id: 'dash1', type: NK, n: 5, path: 'bridge', from: .1, ai: 'assault', v: 3.4, cols: 2, delay: 34, alarmed: true},
    {id: 'dash2', type: NK, n: 6, path: 'bridge', from: .06, ai: 'assault', v: 3.6, cols: 2, delay: 58, alarmed: true},
  ],
  vehicles: [
    {id: 'truck', type: 'zis_truck', path: 'road_north', from: .52, speed: 7, stopAt: .9, crewType: 'nk_crew', troopType: 'nk_rifle', troops: 3, at: 6},
    {id: 'fuel', type: 'fuel_truck', path: 'road_north', from: .42, speed: 7, stopAt: .86, crewType: 'nk_crew', cargo: 'fuel', at: 8, label: '연료차'},
    {id: 'gun76', type: 'su76', path: 'road_north', from: .5, speed: 5, stopAt: .95, reload: 9, delay: 52, special: true, label: '자주포'},
  ],
  objectives: [
    {id: 'over', text: '여울 건넌 분대 {n}/{of}', type: 'reach', group: 'squad', of: 6, main: true},
    {id: 'stop', text: '다리로 오는 적 저지 {n}/{of}', type: 'kill', of: 13, main: true},
    {id: 'hold', text: '다리를 내주지 않기', type: 'breach', group: '*', max: 3, main: true},
    {id: 'gun', text: '자주포 멈추기', type: 'vehicle', ids: ['gun76'], of: 1, main: false},
  ],
  supports: [{id: 'mortar', left: 2, cd: 22}],
  script: [
    say(1.2, '다리 북쪽 끝에 둘. 서서 이야기한다. 백사십 미터.', ['다리 북쪽 끝', '백사십 미터']),
    say(9.5, '길 뒤쪽에 연료차. 드럼통을 맞히면 길이 막힌다.', ['연료차', '드럼통']),
    saebyeok(14.5, '시민들이 고등학생들과 포탄을 나르고 있습니다.', ['시민들']),
    dodam(19.5, '마지막 분대가 물에 들어선다. 오른쪽 여울을 봐 줘.', ['오른쪽 여울']),
    say(25, '둑 위에 기관총! 여울을 노린다. 그것부터.', ['기관총', '그것부터']),
    say({dead: 'mg'}, '멎었다. 우리 애들이 뛴다.', ['멎었다']),
    say(35, '다리로 뛰어든다. 앞사람부터.', ['다리로', '앞사람']),
    dodam(53, '길 끝에 자주포다. 박격포로 뒤쪽을 때려라.', ['자주포', '박격포']),
    say({obj: 'over'}, '여섯이 건넜다. 이제 다리만 붙들면 돼.', ['여섯']),
  ],
  ending: {
    win: '춘천에서 버틴 사흘이 북한군의 계획을 늦췄습니다. 시민과 학생들이 포탄을 날랐고, 부대는 그 뒤에 차례로 물러났습니다.',
    lose: '다리 앞에서 물러나 다음 자리를 잡습니다.',
  } },

// ------------------------------------------------------------------ 10 낙동강 돌출부
// 안개 낀 새벽. 모래톱에 나가 있던 초소가 돌아오고, 그 뒤로 물 위를 달리듯 트럭이 온다. 물속 다리를 끊으면 셋째 줄이 얇아진다.
{ id: 'g2-10', battle: 'nakdong', name: '물속 다리', kind: 'chain',
  env: {id: 'nakdong', variant: {season: 'summer', time: 'dawn', weather: 'mist'}},
  weapon: 'm1c', weaponFree: true, time: 122, wind: {speed: 2.8, dir: 0, gust: .3}, enemyAcc: .8, foeAcc: .3,
  brief: {place: '창녕, 낙동강 돌출부 강둑', date: '1950년 9월 1일 새벽', goal: '강을 건너는 뗏목과 물속 다리를 막는다'},
  intro: [
    {t: 0, pos: [-24, 19, 10], look: [6, 1, -150], fov: 52}, {t: 3.2, pos: [-3, 14, 4], look: [8, 1, -130], fov: 43},
    {t: .4, who: '노을 하사', text: '밤새 물속에 다리를 놓았다. 물 위로는 안 보여.', mark: ['물속에 다리']},
    {t: 3.2, who: '도담 중위', text: '모래톱에 우리 초소 넷이 남았다. 데려와야 한다.', mark: ['모래톱', '초소 넷']},
  ],
  paths: {
    // 물속 다리: 물 밑 45cm 를 지나 모래톱에 닿는다 [x, z, 높이]
    under: [[72, -250, 3.2], [66, -236, 1.6], [60, -222, .3], [55, -210, -.45], [40, -168, -.45], [28, -132, -.45], [22, -118, .2], [15, -108, 1.3]],
    home: [[-14, -101], [-20, -84], [-26, -62], [-24, -44], [-30, -26], [-44, -8]],
  },
  allies: [
    {id: 'post', nation: 'US', type: 'us_rifle', n: 4, path: 'home', from: .04, ai: 'withdraw', v: 2.2, gap: 3, delay: 2, label: '모래톱 초소'},
    {id: 'line', nation: 'US', type: 'us_rifle', n: 4, path: 'trench', from: .3, gap: 4.6, ai: 'hold', label: '강둑의 미군', wound: false, marked: false},
  ],
  groups: [
    // 물안개 속에서 짐을 나르던 넷. 곁에 기름통이 있다
    {id: 'work', type: NK, n: 4, at: [6, -104], spread: 5, ai: 'work', workTo: [7, 3], delay: 9},
    {id: 'raft1', type: NK, n: 6, path: 'left', from: .52, ai: 'cross', v: 2.1, cols: 3, delay: 8, alarmed: true},
    {id: 'sandmg', type: 'nk_mg', n: 1, at: [28, -98], spread: 0, ai: 'gunner', special: true, label: '모래톱의 기관총', delay: 24, alarmed: true},
    {id: 'raft2', type: NK, n: 6, path: 'right', from: .5, ai: 'cross', v: 2.2, cols: 3, delay: 32, alarmed: true},
    {id: 'raft3', type: ['nk_rifle', 'nk_smg', 'nk_officer', 'nk_rifle'], n: 5, path: 'mid', from: .46, ai: 'cross', v: 2.4, cols: 3, delay: 62, alarmed: true},
    {id: 'raft4', type: NK, n: 5, path: 'under', from: .3, ai: 'cross', v: 2.4, cols: 2, when: {t: 70, not: {flag: 'cut'}}, alarmed: true},
  ],
  vehicles: [
    {id: 'wade1', type: 'zis_truck', path: 'under', from: .02, speed: 5, stopAt: .97, crewType: 'nk_crew', troopType: 'nk_rifle', troops: 4, delay: 40, label: '물 위의 트럭'},
    {id: 'wade2', type: 'zis_truck', path: 'under', from: 0, speed: 5, stopAt: .9, crewType: 'nk_crew', troopType: 'nk_rifle', troops: 3, delay: 47},
  ],
  objectives: [
    {id: 'post', text: '돌아온 초소 {n}/{of}', type: 'reach', group: 'post', of: 3, main: true},
    {id: 'stop', text: '강을 건너는 적 저지 {n}/{of}', type: 'kill', of: 19, main: true},
    {id: 'bank', text: '강둑에 닿게 두지 않기', type: 'breach', group: '*', max: 3, main: true},
    {id: 'cut', text: '물속 다리 끊기', type: 'event', flag: 'cut', main: false},
  ],
  supports: [{id: 'mortar', left: 2, cd: 20}],
  script: [
    say(1.2, '모래톱 왼쪽, 우리 초소가 물을 건넌다. 그 뒤를 봐.', ['모래톱 왼쪽']),
    say(9, '왼쪽 물 위에 여섯. 가슴까지 잠겼다. 백오십 미터.', ['왼쪽', '백오십 미터']),
    say(17, '모래톱에 짐 나르는 자들. 기름통 옆이다.', ['기름통']),
    say(25, '모래톱 오른쪽에서 기관총! 초소를 쏜다.', ['기관총']),
    say(41.5, '봐라, 트럭이 물 위를 달린다. 저기가 물속 다리다.', ['트럭', '물속 다리']),
    say(46, '앞차를 세우면 뒤가 막힌다. 박격포도 좋다.', ['앞차', '박격포']),
    {...act({any: [{dead: 'wade1'}, {blast: {at: [40, -168], r: 16}}, {blast: {at: [28, -132], r: 14}}]}, 'flag', {flag: 'cut'}), id: 'cut'},
    say({after: 'cut', t: 1}, '다리가 막혔다. 뒤차는 못 온다.', ['막혔다']),
    say({obj: 'post'}, '초소가 다 돌아왔다. 이제 강만 보자.', ['다 돌아왔다']),
    say(63, '가운데로 한 줄 더. 지휘관이 팔을 든다.', ['가운데', '지휘관']),
  ],
  ending: {
    win: '강을 건너온 부대는 이어진 반격으로 다시 강 건너로 물러났습니다. 낙동강 방어선은 지켜졌습니다.',
    lose: '둑 뒤로 물러나 다시 막아섭니다.',
  } },

// ------------------------------------------------------------------ 14 서울
// 태극기를 든 분대가 바리케이드 셋을 넘는다. 참매가 창문과 지붕을 잠재운 만큼만 앞으로 간다. 거리에는 시민이 있다.
{ id: 'g2-14', battle: 'seoul', name: '전찻길 바리케이드', kind: 'sniper',
  env: {id: 'seoul_street', variant: {season: 'autumn', time: 'day', weather: 'overcast'}},
  weapon: 'm1903a4', weaponFree: true, time: 122, wind: {speed: 1.6, dir: .4, gust: .4}, ambient: 'city', enemyAcc: .75, foeAcc: .3,
  brief: {place: '서울 시내 전찻길', date: '1950년 9월 27일', goal: '태극기를 든 분대가 지나갈 길을 연다'},
  intro: [
    {t: 0, pos: [-8, 17, 6], look: [0, 4, -130], fov: 54}, {t: 3.2, pos: [-1, 9.4, 2.4], look: [2, 4, -110], fov: 44},
    {t: .4, who: '노을 하사', text: '석 달 만에 돌아온 거리다. 창문마다 살펴.', mark: ['석 달 만에', '창문']},
    {t: 3.2, who: '노을 하사', text: '집 안에 시민이 남아 있다. 총을 든 사람만 겨눠.', mark: ['시민', '총을 든 사람만']},
  ],
  allies: [
    {id: 'flag', nation: 'KR', type: 'rok_marine', n: 5, path: 'advance', from: .06, ai: 'advance', v: 2.6, gap: 3.4, delay: 7, label: '태극기 분대'},
    {id: 'us', nation: 'US', type: 'us_rifle', n: 2, at: [12.6, -42], spread: 1.5, face: 0, ai: 'guard', untouchable: true, wound: false, count: false, label: '미 제1해병사단'},
  ],
  civilians: [
    {id: 'home', nation: 'KR', type: ['civ_elder', 'civ_woman', 'civ_child', 'civ_man'], n: 4, path: 'out', from: .02, gap: 2.2, v: 1.7, delay: 40, label: '집에서 나온 가족'},
  ],
  groups: [
    // 둘째 바리케이드 뒤의 넷, 하나는 기름통 옆
    {id: 'bar2', type: NK, n: 4, at: [-1, -86], spread: 4.5, ai: 'guard', face: 3.14},
    {id: 'mgw', type: 'nk_mg', n: 1, spot: 'mg:0', ai: 'gunner', special: true, label: '창문의 기관총', delay: 10, alarmed: true},
    {id: 'left', type: NK, n: 5, path: 'left', from: .16, ai: 'assault', v: 3.2, cols: 2, delay: 25, alarmed: true},
    {id: 'roof', type: 'nk_rifle', gun: 'sniper', n: 1, spot: 'roof:3', ai: 'gunner', special: true, label: '지붕 위 저격수', delay: 44, alarmed: true},
    {id: 'right', type: NK, n: 5, path: 'right', from: .16, ai: 'assault', v: 3.2, cols: 2, delay: 58, alarmed: true},
    {id: 'mgc', type: 'nk_mg', n: 1, spot: 'mg:3', ai: 'gunner', special: true, label: '네거리의 기관총', delay: 66, alarmed: true},
  ],
  objectives: [
    {id: 'flag', text: '끝까지 간 분대 {n}/{of}', type: 'reach', group: 'flag', of: 4, main: true},
    {id: 'guns', text: '길을 막는 기관총 {n}/{of}', type: 'special', ids: ['mgw', 'mgc'], of: 2, main: true},
    {id: 'keep', text: '분대원 잃지 않기', type: 'protect', group: 'flag', total: 5, max: 1, main: true},
    {id: 'calm', text: '시민이 놀라지 않게', type: 'calm', max: 1, main: false},
  ],
  supports: [{id: 'smoke', left: 2, cd: 22}],
  script: [
    atPost('us'),
    say(1.2, '둘째 바리케이드 뒤에 넷. 한 사람 옆에 기름통이 있다.', ['둘째 바리케이드', '기름통']),
    dodam(7.4, '태극기 분대가 나간다. 길을 열어 줘.', ['태극기 분대']),
    say(10.6, '오른쪽 이층 창문, 기관총! 분대가 엎드렸다.', ['이층 창문', '기관총']),
    // 창문의 기관총이 살아 있는 동안 분대는 첫 바리케이드 뒤에서 못 움직인다
    act({t: 12, not: {dead: 'mgw'}}, 'order', {group: 'flag', halt: 1.4, repeat: 1.2, max: 60}),
    say({dead: 'mgw'}, '창문이 조용해졌다. 분대가 일어선다.', ['조용해졌다']),
    say(26, '왼쪽 골목에서 나온다. 다섯.', ['왼쪽 골목']),
    say(33, '“Check your fire.” 한 번 더 보고 쏩시다. 창문에 빨래가 있어요.', ['한 번 더'], US('루')),
    say(40.5, '쏘지 마. 오른쪽 길로 가족이 나온다.', ['쏘지 마', '가족']),
    say(45, '오른쪽 지붕이 반짝인다. 숙였다가 겨눠.', ['오른쪽 지붕', '숙였다가']),
    say(52, '“Seoul, right?” 서울 맞죠? 집에 모셔다드리죠.', ['집에'], US('루')),
    say(59, '이번엔 오른쪽 골목이다.', ['오른쪽 골목']),
    say(67, '네거리 왼쪽 이층에 하나 더. 마지막 기관총이다.', ['네거리 왼쪽', '마지막 기관총']),
    act({t: 67, not: {dead: 'mgc'}}, 'order', {group: 'flag', halt: 1.4, repeat: 1.2, max: 60}),
    say({dead: 'mgc'}, '길이 열렸다. 저 끝까지 그냥 걸어가면 돼.', ['길이 열렸다']),
  ],
  ending: {
    win: '9월 28일, 서울을 되찾았습니다. 석 달 만에 거리에 태극기가 걸렸고, 사람들이 집 밖으로 나왔습니다.',
    lose: '골목으로 물러나 다시 길을 찾습니다.',
  } },

// ------------------------------------------------------------------ 18 장진호
// 눈보라가 옅어지는 틈에만 보인다. 끊어진 다리에 쇠다리를 잇는 공병을 지키고, 이어지면 부상병 차와 피란민이 건넌다.
{ id: 'g2-18', battle: 'jangjin', name: '눈보라 고갯길', kind: 'defense',
  env: {id: 'snow_pass', variant: {season: 'winter', time: 'day', weather: 'blizzard', intensity: .55}},
  weapon: 'm1c', weaponFree: true, time: 124, temp: -28, wind: {speed: 5, dir: -.2, gust: .5}, ambient: 'snow_wind', enemyAcc: .7, foeAcc: .4, grenades: false,
  brief: {place: '함경남도 황초령, 끊어진 다리', date: '1950년 12월 9일', goal: '다리가 이어져 모두 건널 때까지 고갯길을 지킨다'},
  intro: [
    {t: 0, pos: [-18, 22, 8], look: [6, 6, -120], fov: 52}, {t: 3.2, pos: [-2, 11, 3], look: [3, 6, -105], fov: 43},
    {t: .4, who: '노을 하사', text: '낙하산으로 받은 쇠다리다. 저 아래 공병들이 잇고 있어.', mark: ['쇠다리', '공병들']},
    {t: 3.2, who: '노을 하사', text: '영하 이십팔 도. 눈보라가 옅어지는 틈에 쏴라.', mark: ['옅어지는 틈']},
  ],
  paths: {
    planks: [[-30, -83], [-22, -88.5], [-13, -93.5], [-7, -96.4, 6.8]],
    col: [[45, -134], [41, -124], [32, -115], [23, -108.5], [14, -103], [2, -99.4, 6.9], [-12, -95], [-28, -85], [-39, -66], [-44, -42]],
  },
  allies: [
    {id: 'eng', nation: 'US', type: 'us_rifle', n: 3, at: [-8.2, -95.6], spread: 2, ai: 'guard', clip: 'medic', gun: 'none', label: '다리를 잇는 공병'},
    {id: 'plank', nation: 'US', type: 'us_rifle', n: 2, path: 'planks', from: 0, ai: 'carry', v: 1.2, gap: 3, label: '공병', stay: true, delay: 4},
    {id: 'guard', nation: 'US', type: 'us_rifle', n: 2, at: [11, -88], spread: 2.6, ai: 'hold', label: '다리목의 해병', wound: false},
  ],
  civilians: [
    {id: 'folk', nation: 'KR', type: ['civ_woman', 'civ_child', 'civ_elder', 'civ_man', 'civ_woman'], n: 5, path: 'col', from: .16, gap: 2.4, v: 1.9, when: {after: 'open', t: 9}, label: '피란민'},
  ],
  groups: [
    {id: 'left1', type: PVW, n: 5, path: 'ridge_left', from: .36, ai: 'assault', v: 2.7, cols: 2, delay: 7, alarmed: true},
    {id: 'gun1', type: 'pva_mg', n: 1, spot: 'mg:2', ai: 'gunner', special: true, label: '왼쪽 비탈의 기관총', delay: 22, alarmed: true},
    {id: 'right1', type: PVW, n: 6, path: 'ridge_right', from: .32, ai: 'assault', v: 2.8, cols: 2, delay: 30, alarmed: true},
    {id: 'mid1', type: ['pva_rifle', 'pva_grenadier', 'pva_smg'], n: 5, path: 'mid', from: .42, ai: 'assault', v: 2.8, cols: 2, delay: 52, alarmed: true},
    {id: 'gun2', type: 'pva_mg', n: 1, spot: 'mg:1', ai: 'gunner', special: true, label: '오른쪽 비탈의 기관총', delay: 68, alarmed: true},
    {id: 'left2', type: PVW, n: 5, path: 'ridge_left', from: .4, ai: 'assault', v: 2.9, cols: 2, delay: 76, alarmed: true},
  ],
  objectives: [
    {id: 'over', text: '다리 건넌 사람 {n}/{of}', type: 'reach', group: ['amb1', 'amb2'], of: 24, main: true},
    {id: 'keep', text: '다리를 잇는 공병 지키기', type: 'protect', group: ['eng', 'plank'], total: 5, max: 2, main: true},
    {id: 'near', text: '다리목을 지키기', type: 'breach', group: '*', max: 3, main: true},
    {id: 'guns', text: '비탈의 기관총 {n}/{of}', type: 'special', ids: ['gun1', 'gun2'], of: 2, main: false},
  ],
  supports: [{id: 'air', left: 1, cd: 30}],
  script: [
    act(.2, 'weather', {kind: 'blizzard', k: .5, fog: 1.1}),
    say(1.4, '왼쪽 능선을 봐. 눈 속에서 흰옷이 움직인다.', ['왼쪽 능선', '흰옷']),
    act(13, 'weather', {kind: 'blizzard', k: .95, fog: 2.1}), say(13.5, '눈보라가 짙어진다. 기다려.', ['기다려']),
    act(20, 'weather', {kind: 'blizzard', k: .35, fog: .8}), say(20.6, '틈이다. 지금 쏴.', ['지금']),
    say(23, '왼쪽 비탈에 기관총. 공병들을 쏜다.', ['왼쪽 비탈', '기관총']),
    say(31, '이번엔 오른쪽 능선이다. 여섯.', ['오른쪽 능선']),
    say(38, '“Right behind you.” 바로 뒤에 있습니다. 고토리 쪽입니다.', ['바로 뒤'], GB('콜린')),    // 제41독립코만도
    act(40, 'weather', {kind: 'blizzard', k: .9, fog: 1.9}), act(48, 'weather', {kind: 'blizzard', k: .35, fog: .8}),
    saebyeok(49, '전투기 한 대가 고개 위를 돌고 있습니다. 부를 수 있습니다.', ['전투기']),
    say(53, '길을 따라 곧장 내려온다. 가운데를 막아.', ['가운데']),
    act(58.6, 'plane', {type: 'c47', x: -24, y: 92, dir: 1, dur: 8}), say(60, '“Κουράγιο.” 쿠라요. 힘내요. 부상병을 내려 드리고 금방 옵니다.', ['금방'], GR),    // 제13수송편대
    {...dodam(66, '다리가 이어졌다. 부상병 차가 먼저 건넌다.', ['이어졌다', '부상병 차']), id: 'open'},
    act({after: 'open', t: .5}, 'spawn', {vehicles: [
      {id: 'amb1', type: 'gmc_truck', side: 'ally', nation: 'US', path: 'col', from: .02, speed: 4.4, crewType: 'us_rifle', people: 12, untouchable: true, label: '부상병 차'},
    ]}),
    act({after: 'open', t: 5}, 'spawn', {vehicles: [
      {id: 'amb2', type: 'gmc_truck', side: 'ally', nation: 'US', path: 'col', from: 0, speed: 4.2, crewType: 'us_rifle', people: 12, untouchable: true, label: '부상병 차'},
    ]}),
    say({after: 'open', t: 10.5}, '차 뒤로 피란민이 따라 건넌다. 조금만 더.', ['피란민']),
    act(70, 'weather', {kind: 'blizzard', k: .6, fog: 1.2}),
  ],
  ending: {
    win: '이어진 다리로 부상병과 부대, 피란민이 함께 내려갔습니다. 포위를 뚫은 행렬은 흥남으로 향했습니다.',
    lose: '비탈 아래로 물러나 다시 자리를 잡습니다.',
  } },

// ------------------------------------------------------------------ 23 지평리
// 조명탄이 떠 있는 동안에만 보인다. 나팔이 울리면 프랑스 병사들이 사이렌으로 답한다. 네 줄 총열은 금세 뜨거워진다.
{ id: 'g2-23', battle: 'jipyeongri', name: '조명탄 아래의 둥근 진지', kind: 'mounted',
  env: {id: 'snow_village', variant: {season: 'winter', time: 'night', weather: 'clear'}},
  weapon: 'm16quad', time: 116, wind: {speed: 1.2, dir: .3, gust: .3}, temp: -14, ambient: 'night', enemyAcc: .8, foeAcc: .45, grenades: false,
  brief: {place: '양평 지평리, 둥근 방어 진지', date: '1951년 2월 14일 밤', goal: '둥근 진지를 밤새 지켜 낸다'},
  intro: [
    {t: 0, pos: [-14, 18, 14], look: [0, 2, -110], fov: 54}, {t: 3.2, pos: [-1, 9, 4], look: [0, 3, -120], fov: 47},
    {t: .4, who: '노을 하사', text: '사방이 에워싸였다. 그래도 가운데는 우리 거다.', mark: ['가운데']},
    {t: 3.2, who: '노을 하사', text: '나팔이 울리면 프랑스 병사들이 사이렌으로 답할 거야.', mark: ['나팔', '사이렌']},
  ],
  allies: [
    {id: 'ring', nation: 'FR', type: 'fr_rifle', n: 6, path: 'ring', from: .9, gap: 9, ai: 'hold', label: '프랑스 대대', marked: false},
    {id: 'us', nation: 'US', type: 'us_rifle', n: 2, at: [11.6, -16.9], spread: .9, face: 0, ai: 'guard', clip: 'crouch_aim', untouchable: true, wound: false, count: false, label: '미 제23연대'},
  ],
  groups: [
    {id: 'bugle', type: 'pva_bugler', n: 1, anchor: 'bugler', spread: 0, ai: 'guard', clip: 'bugle', special: true, label: '나팔수', marked: 'shot', alarmed: true},
    {id: 'w1', type: PVW, n: 9, path: 'field_left', from: .36, ai: 'assault', v: 3, cols: 3, delay: 4, alarmed: true},
    {id: 'w2', type: PVW, n: 9, path: 'field_right', from: .36, ai: 'assault', v: 3, cols: 3, delay: 24, alarmed: true},
    {id: 'gun', type: 'pva_mg', n: 1, spot: 'mg:4', ai: 'gunner', special: true, label: '역 앞의 기관총', delay: 34, alarmed: true},
    {id: 'w3', type: ['pva_rifle', 'pva_grenadier', 'pva_smg'], n: 10, path: 'field_mid', from: .36, ai: 'assault', v: 3.2, cols: 4, delay: 46, alarmed: true},
    {id: 'w4', type: PVW, n: 6, path: 'field_left', from: .42, ai: 'assault', v: 3.4, cols: 3, delay: 68, alarmed: true},
    {id: 'w5', type: PVW, n: 6, path: 'field_right', from: .42, ai: 'assault', v: 3.4, cols: 3, delay: 74, alarmed: true},
  ],
  objectives: [
    {id: 'stop', text: '밀려오는 적 저지 {n}/{of}', type: 'kill', of: 32, main: true},
    {id: 'keep', text: '프랑스 병사들 지키기', type: 'protect', group: 'ring', total: 6, max: 2, main: true},
    {id: 'line', text: '진지에 들이지 않기', type: 'breach', group: '*', max: 4, main: true},
  ],
  supports: [{id: 'flare', left: 3, cd: 12}, {id: 'mortar', left: 2, cd: 20}],
  script: [
    atPost('us'),
    act(.3, 'sound', {name: 'bugle', vol: .9, dist: .5, pan: -.4}),
    say(1.2, '왼쪽 언덕에서 나팔이다.', ['나팔']),
    act(2.6, 'flare', {at: [-14, -120], h: 80, life: 24}),
    act(3.4, 'sound', {name: 'bugle', vol: .6, dist: .6, pan: -.4}),
    say(5, '사이렌이다! 프랑스 병사들이 답한다. 왼쪽 들판이다.', ['사이렌', '왼쪽 들판']),
    act(5, 'sound', {name: 'ship_horn', vol: .5, dist: .4, pan: .5}),
    say(14, '짧게 끊어 쏴. 총열이 뜨거워진다.', ['짧게 끊어']),
    say(19.7, '“Dig in.” 깊게 팝시다. 사방이 앞입니다.', ['사방이 앞'], US('글렌')),
    act(25, 'flare', {at: [18, -124], h: 80, life: 24}), say(25.6, '이번엔 오른쪽. 철둑 너머가 가장 가깝다.', ['오른쪽', '철둑']),
    say(35, '역 앞에 기관총. 그 옆이 기름통이다.', ['역 앞', '기름통']),
    say(40.3, '등 뒤는 걱정 마세요. 우리가 있어요.', ['등 뒤는'], US('글렌')),
    act(45, 'plane', {type: 'c47', at: [0, -140], dur: 9, y: 120}), saebyeok(46, '수송기가 조명탄을 떨어뜨립니다.', ['조명탄']),
    act(47.5, 'flare', {at: [-20, -118], h: 95, life: 28}), act(49, 'flare', {at: [22, -136], h: 95, life: 28}),
    say(50.5, '가운데로 온다. 가장 큰 줄이다.', ['가운데']),
    act(72, 'flare', {at: [0, -110], h: 80, life: 30}), say(72.6, '양쪽에서 한꺼번에다. 물러서지 마.', ['양쪽']),
    say({got: {obj: 'stop', n: 26}}, '나팔이 멎었다. 거의 다 왔다.', ['거의 다']),
  ],
  ending: {
    win: '에워싸인 채 사흘을 지켜 냈습니다. 지평리의 둥근 진지는 끝까지 무너지지 않았고, 물러서기만 하던 길이 여기서 멈췄습니다.',
    lose: '안쪽 진지로 물러나 다시 막아섭니다.',
  } },

// ------------------------------------------------------------------ 45 정전
// 방아쇠를 당기지 않는 임무. 건너편의 작은 모습들을 조준경으로 지켜본다. 멀리 포성이 이어지다가 밤 열 시에 멎는다.
{ id: 'g2-45', battle: 'armistice', name: '밤 열 시', kind: 'watch', noFire: 'ceasefire', enemyAcc: 0,
  env: {id: 'quiet_front', variant: {season: 'summer', time: 'night', weather: 'clear'}},
  weapon: 'm1903a4', time: 112, timeWins: true, autoEnd: false, wind: {speed: 0, dir: 0, gust: 0}, ambient: 'night', music: 'armistice', musicFull: 'armistice',
  result: {label: '밤 열 시까지', value: '한 발도 쏘지 않았습니다'},
  brief: {place: '중부 전선의 참호', date: '1953년 7월 27일 밤', goal: '밤 열 시까지 쏘지 않고 자리를 지킨다'},
  intro: [
    {t: 0, pos: [-7, 19, 10], look: [2, 6, -140], fov: 50}, {t: 4, pos: [-1, 15.4, 3], look: [2, 7, -150], fov: 43},
    {t: .5, who: '노을 하사', text: '참매, 오늘은 쏘지 않는다. 밤 열 시면 멈춘다.', mark: ['쏘지 않는다', '밤 열 시']},
    {t: 4, who: '노을 하사', text: '그때까지 지켜보는 게 우리 일이다.', mark: ['지켜보는']},
  ],
  allies: [
    {id: 'aid', nation: 'KR', type: 'rok_medic', n: 2, path: 'stretcher', from: .3, ai: 'stretcher', v: 1.1, delay: 26, look: {text: '의무병 둘이 들것을 들고 온다. 마지막 부상병이면 좋겠다.', mark: ['마지막 부상병']}, label: '의무병', wound: false},
    {id: 'up1', nation: 'KR', type: 'rok_rifle', n: 1, anchor: 'rise_4', spread: 0, ai: 'guard', gun: 'none', rise: 2.6, when: {after: 'ten', t: 9}, wound: false, marked: false},
    {id: 'up2', nation: 'KR', type: 'rok_rifle', n: 1, anchor: 'rise_5', spread: 0, ai: 'guard', gun: 'none', rise: 2.8, when: {after: 'ten', t: 11.5}, wound: false, marked: false},
    {id: 'up3', nation: 'KR', type: 'rok_rifle', n: 1, anchor: 'rise_6', spread: 0, ai: 'guard', gun: 'none', rise: 2.6, when: {after: 'ten', t: 13}, wound: false, marked: false},
    {id: 'up4', nation: 'KR', type: 'rok_rifle', n: 1, anchor: 'rise_7', spread: 0, ai: 'guard', gun: 'none', rise: 3, when: {after: 'ten', t: 15}, wound: false, marked: false},
  ],
  groups: [
    {id: 'talk', type: ['pvas_rifle', 'pvas_smg'], n: 2, anchor: 'trench_far', spread: 1, ai: 'talk', gun: 'none', look: {text: '총을 내려놓고 이야기한다. 저쪽도 같은 시계를 보고 있을 거야.', mark: ['같은 시계']}},
    {id: 'sit', type: 'pvas_rifle', n: 1, spot: 'stand:s11', ai: 'guard', clip: 'sit_ground', gun: 'none', look: {text: '무릎에 종이를 놓고 있다. 편지를 쓰는 모양이다.', mark: ['편지']}},
    {id: 'lamp', type: 'pvas_rifle', n: 1, anchor: 'bunker_far', spread: 1, ai: 'guard', gun: 'none', look: {text: '등불 옆에 한 사람. 아무 데도 겨누지 않는다.', mark: ['등불']}},
    {id: 'pair', type: 'pvas_rifle', n: 2, path: 'trench_far', from: .74, ai: 'patrol', seg: [140, 186], gap: 3, look: {text: '참호를 따라 걷는다. 발소리를 죽이지도 않아.', mark: ['발소리']}},
    {id: 'pack', type: 'pvas_rifle', n: 2, at: [-22, -152], spread: 2.2, ai: 'work', workTo: [5, 1], delay: 30, look: {text: '상자를 옮긴다. 짐을 싸는 거다.', mark: ['짐을 싸는']}},
    {id: 'far1', type: 'pvas_rifle', n: 1, spot: 'stand:s15', ai: 'guard', gun: 'none', rise: 3, when: {after: 'ten', t: 12}},
    {id: 'far2', type: 'pvas_rifle', n: 1, spot: 'stand:s14', ai: 'guard', gun: 'none', rise: 3, when: {after: 'ten', t: 14.5}},
    {id: 'far3', type: 'pvas_rifle', n: 1, spot: 'stand:s16', ai: 'guard', gun: 'none', rise: 3.2, when: {after: 'ten', t: 16}},
  ],
  objectives: [
    {id: 'ten', text: '밤 열 시까지 쏘지 않기', type: 'watch', of: 84, main: true},
    {id: 'look', text: '조준경으로 지켜본 모습 {n}/{of}', type: 'look', of: 4, main: false},
  ],
  supports: [],
  script: [
    // 먼 포성: 처음에는 잦다가 열 시가 가까울수록 드물어진다
    act(1, 'lightning', {k: .5, repeat: 5.5, max: 8}), act(3.4, 'lightning', {k: .3, repeat: 8, max: 6}),
    say(3, '아홉 시 오십 분. 조준경으로 건너편을 천천히 봐.', ['아홉 시 오십 분', '건너편']),
    saebyeok(17, '주먹밥 남은 거 하나 드십시오. 식었지만요.', ['주먹밥']),
    say(27, '무전에 여러 나라 말이 섞인다. 열여섯 나라가 같이 싸웠지. 다들 열 시를 기다려.', ['열여섯 나라', '열 시']),
    say(38, '멀리서는 아직도 쏜다. 마지막 십 분까지.', ['아직도']),
    dodam(52, '전 대원, 방아쇠에서 손가락을 떼라. 다시 말한다. 떼라.', ['방아쇠', '떼라']),
    act(60, 'sound', {name: 'explosion_far', vol: .5, dist: .7}),
    say(66, '일 분 남았다.', ['일 분']),
    act(78, 'lightning', {k: .35}), act(79, 'sound', {name: 'explosion_far', vol: .35, dist: .8}),
    {...say(84, '열 시다.', ['열 시']), id: 'ten'},
    act(84, 'music', {name: 'memorial'}),
    say({after: 'ten', t: 5}, '…들리나. 풀벌레 소리다.', ['풀벌레 소리']),
    saebyeok({after: 'ten', t: 10}, '김 상병님, 거기 계십니까. …예, 여기 있습니다.', ['여기 있습니다']),
    saebyeok({after: 'ten', t: 15}, '저쪽에서도 한 사람씩 일어섭니다.', ['한 사람씩']),
    say({after: 'ten', t: 20}, '서로 이름을 부르고 있다. 나도 불러 볼까. 참매.', ['이름', '참매']),
    act({after: 'ten', t: 25}, 'win'),
  ],
  ending: {
    win: '1953년 7월 27일 밤 열 시, 총성이 멈췄습니다. 병사들은 하나둘 참호 밖으로 일어서서 서로의 이름을 불렀습니다.',
    lose: '',
  } },
];
