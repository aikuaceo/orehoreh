// 방어선 — 전투 자료 1부: 1950년 여름, 첫날 밤부터 낙동강 방어선까지 (전투 설계 g1d_a)
// 칸 설명은 spec/g1_stage_guide.md. 좌표는 타일(32px), y 는 아래로 갈수록 커지고 위쪽이 북쪽이다.
import {TYPES, VEHICLES} from './units.js';

// 엔진이 이미 모든 적 보병을 '오래 버티되 한 대는 덜 아프게' 만든다(units.js 의 FOE). 여기서는 흐름을 준다: 체력은 화면에 남는 사람의 수를, 공격은 우리가 잃는 사람의 수를 정한다.
// 우리 중대가 쌩쌩한 앞부분의 적은 더 버티고(EARLY), 지친 뒤쪽은 빨리 무너지며(LATE), 자리를 지키는 적은 단단하고 매섭다(POST). 판 전체의 세기는 power 로 맞춘다.
const EARLY = {hp: 1, dmg: .35}, MASS = {hp: .78, dmg: .4}, LATE = {hp: .58, dmg: .43}, POST = {hp: .95, dmg: .85};
const DECK = {hp: .8, dmg: 1.3};   // 갑판에서 갑판으로: 멀고 어두워 잘 맞지 않으니 한 발은 아프게
const BOWGUN = TYPES.gun3in ? 'gun3in' : 'gun76_nk'; // 도는 함포가 엔진에 들어오면 그것을 쓴다
const POPLAR = ['poplar_a', 'poplar_b']; // 국도 옆 미루나무
const NK = (rifle, smg, o = {}) => ({nk_rifle: rifle, nk_smg: smg, nk_officer: 1, ...(o.mg ? {nk_mg: o.mg} : {}), ...(o.mortar ? {nk_mortar: o.mortar} : {}), ...(o.at ? {nk_at: o.at} : {})});

export const STAGES_A = [
// ───────────────────────── 01 대한해협 ─────────────────────────
// 한 문장: 이름도 깃발도 없는 배에 탐조등을 비추니 갑판 가득 군인이 서 있고, 두 배가 나란히 달리며 갑판에서 갑판으로 쏘는 밤, 포장 밑에 숨긴 포를 멎게 해 부산을 지킨다.
{ id: 'g1-01', battle: 'strait', name: '밤바다의 두 갑판', mode: 'boss', time: 215, par: {alive: .6, best: .8}, light: 'night', grade: {amb: [1.58, 1.52, 1.26]}, weather: null, wind: [0, 0], nightVision: 230, power: 1, reach: 1.25, swimHome: [18, 8.4], pull: false, noRout: true, plane: 'f51_rok',
  map: {w: 50, h: 28, seed: 11, base: 'beach', season: 'summer', features: [
    {t: 'sea', poly: [[-4, -4], [54, -4], [54, 32], [-4, 32]]},
    // 뱃머리는 둘 다 부산이 있는 왼쪽(남서)을 본다
    {t: 'bridge', id: 'nk', kind: 'deck', style: 'cargo', bow: 'a', a: [7, 8.4], b: [41, 8.4], w: 5.8}, {t: 'bridge', id: 'rok', kind: 'deck', style: 'navy', bow: 'a', no: '701', a: [10, 18], b: [40, 18], w: 6},
    ...[['ship_house_b', 32.6, 7.6], ['ship_funnel_b', 28.6, 7.2], ['hatch', 23.4, 8.2], ['ship_mast_b', 19.4, 7.6], ['hatch', 15, 8.2], ['lifeboat', 37.6, 6.4], ['lifeboat', 26, 6.2], ['vent_b', 30, 9.8], ['cargo', 26, 9.6], ['crate', 20.6, 9.8], ['crate', 21.4, 10.2], ['rope_coil', 9.4, 9.6],
      ['ship_house', 26.4, 18.6], ['ship_funnel', 30.4, 18.2], ['ship_mast', 22.4, 18], ['ship_mg', 19, 15.9], ['ship_mg', 33.6, 15.9], ['searchlight_n', 24.4, 16.2], ['lifeboat', 34.4, 20.2], ['lifeboat', 19.4, 20.3], ['vent', 28.4, 20.2], ['depth_rack', 38.4, 19.8], ['capstan', 11, 18.6], ['rope_coil', 12.2, 19.8], ['crate', 15.6, 19.4], ['crate', 16.4, 19.6]].map(([id, x, y]) => ({t: 'prop', id, at: [x, y]})),
    {t: 'explosive', id: 'drum', at: [12.6, 7]}, {t: 'explosive', id: 'drum', at: [13.4, 6.6]}, {t: 'explosive', id: 'fuel', at: [36.2, 9.8]}, {t: 'explosive', id: 'ammo', at: [17.4, 9.8]}]},
  deploy: {zone: [14.4, 15.5, 19.6, 5], face: 'N'}, zones: {deck: [24, 8.4, 9], bow: [10.6, 8.4, 3.6], stern: [36, 8.4, 4], ours: [24, 18, 9]},
  // 우리 배의 하나뿐인 큰 포: 앞갑판 3인치 포
  allies: [{at: 0, pre: true, nation: 'KR', name: '앞갑판 3인치 포', art: 'rok_sailor', units: {tank: 1}, veh: 'gun3in', level: 12, from: [13.4, 18], to: [13.4, 18, 1], order: 'hold'}],
  waves: [
    {hold: true, from: [22, 6.4], to: [22, 6.4, 4], units: {nk_rifle: 32, nk_smg: 6, nk_officer: 1}, mods: DECK, counter: 1, face: 90, name: '갑판의 군인들'},
    {order: 'hold', at: 13, from: [36.4, 8.6], to: [35.4, 10.5, 3], units: {nk_mg: 2, nk_rifle: 8}, mods: DECK, counter: 1, face: 90, name: '뒤갑판 기관총', banner: '뒤갑판에 중기관총', sub: '오른쪽 소대로 눌러 주세요', who: '미리내', say: '뒤갑판에서 기관총을 올립니다. 두 정입니다!'},
    {order: 'hold', at: 24, from: [15, 8.8], to: [14, 10.7, 4], units: {nk_rifle: 16, nk_smg: 6}, mods: DECK, counter: 1, face: 90},
    {order: 'hold', at: 52, from: [25.4, 8.8], to: [29, 10.7, 4], units: {nk_rifle: 20, nk_smg: 8, nk_officer: 1}, mods: DECK, counter: 1, face: 90, who: '미리내', say: '화물칸에서 더 올라옵니다. 끝이 없습니다!'},
    {order: 'hold', at: 72, from: [36, 8.6], to: [36.4, 10.6, 3], units: {nk_rifle: 16, nk_smg: 4}, mods: DECK, counter: 1, face: 90},
    {order: 'hold', at: 88, from: [16, 8.8], to: [17.4, 10.6, 4], units: {nk_rifle: 20, nk_smg: 8}, mods: DECK, counter: 1, face: 90},
    {order: 'hold', at: 110, from: [25, 8.8], to: [25.6, 10.6, 4], units: {nk_rifle: 24, nk_smg: 8}, mods: DECK, counter: 1, face: 90}],
  boss: {unit: BOWGUN, n: 1, at: 36, from: [10.4, 8.2], to: 'bow', name: '무장 수송선', order: 'hold', mods: {hp: 2.2, dmg: .5}, escort: null, who: '미리내', say: '앞갑판 포장을 걷습니다. 포입니다! 포가 있습니다!'},
  radio: [{at: 9, who: '파랑', text: '저 불빛 안에서만 쏜다. 한 발씩, 보고.'}, {at: 30, who: '너울', text: '장병과 가족들이 성금을 모아 들여온 첫 전투함이다. 물러서지 마라!'}, {at: 66, who: '너울', text: '포탄은 손에서 손으로! 갑판 가운데 길을 비워 둬!'}, {at: 136, who: '미리내', text: '속력이 떨어집니다. 저 배, 기울고 있습니다!'}],
  events: [{at: 7.5, do: 'order', wave: 0, order: 'hold', to: [21.4, 10.7, 5]}, {at: 1, do: 'flare', to: [33, 8, 4], time: 6, r: 250, who: '파랑', say: '탐조등 켜! 뒤에서 앞으로, 천천히.'}, {at: 2.6, do: 'flare', to: [25, 8, 4], time: 200, r: 250}, {at: 4.2, do: 'flare', to: [15, 8, 4], time: 200, r: 250}, {at: 9, do: 'flare', to: [35.6, 8, 4], time: 200, r: 240},
    {at: 5, do: 'shell', to: [5.4, 12.4, 1], n: 1, side: 'ours', big: true, dmg: 20, who: '파랑', say: '뱃머리 앞으로 한 발. 멈추라는 뜻이다.'},
    {at: 45, every: 13, times: 9, do: 'shell', to: [10.4, 8.2, .9], n: 1, side: 'ours', big: true, dmg: 125, warn: .9, until: {boss: 'down'}}, {at: 39.5, who: '너울', say: '저 포가 우리 갑판을 겨눕니다. 파랑 소위님, 함포로 저것부터 잡아 주십쇼!'},
    // 뱃머리 포가 살아 있는 동안 우리가 몰려 선 자리로 포탄이 온다(붉은 동그라미가 먼저 뜬다). 비켜서거나, 포를 먼저 부순다
    {at: 44, every: 14, times: 7, do: 'shell', to: 'ours', r: 2.3, n: 4, gap: .5, warn: 2.6, dmg: 44, until: {boss: 'down'}},
    {at: 80, every: 11, times: 6, do: 'shell', to: [35.6, 10.4, 3], n: 2, gap: .6, side: 'ours', dmg: 60}, {at: 80, who: '고성정', say: '고성정입니다. 적선 뒤쪽을 맡겠습니다!', banner: '고성정 합류', sub: '뒤갑판을 함께 쏩니다', kind: 'good'},
    {at: 134, do: 'boom', to: [28, 10.2, 3], n: 3, gap: .5, side: 'ours', dmg: 60}, {at: 141, do: 'boom', to: [18, 10.2, 3], n: 3, gap: .5, side: 'ours', dmg: 60}],
  objectives: [{id: 'gun', type: 'destroy', unit: BOWGUN, count: 1, text: '수송선을 멈춰 세우기'}, {id: 'hold', type: 'survive', time: 150, count: 20, text: '나란히 달리며 버티기'}, {id: 'mg', type: 'destroy', unit: 'nk_mg', count: 2, optional: true, text: '뒤갑판 기관총 두 정'}] },
// ───────────────────────── 03 한강 ─────────────────────────
// 한 문장: 안개 낀 한강을 나룻배 떼가 건너오는 새벽, 끊어진 다리 옆 둑에서 우리 사공의 마지막 배가 부상병을 싣고 닿을 때까지, 그리고 철교에 첫 전차가 나타날 때까지 버틴다.
{ id: 'g1-03', battle: 'hangang', name: '한강, 마지막 나룻배', mode: 'hold', time: 200, par: {alive: .55, best: .75}, light: 'dawn', weather: 'fog', power: 1.05, earlyAT: true, botSkills: ['volley', 'barrage', 'aid', 'rally'],
  map: {w: 80, h: 50, seed: 31, base: 'grass', season: 'summer', features: [
    // 모래밭, 여의도, 두 갈래로 갈라졌다가 만나는 강
    {t: 'area', kind: 'sand', poly: [[-3, 6.4], [14, 6], [30, 7.4], [48, 6.8], [66, 7.6], [83, 7], [83, 13], [-3, 12]]}, {t: 'area', kind: 'sand', poly: [[-3, 13.6], [16, 13.4], [27, 14.4], [31.4, 17.6], [27, 20.8], [16, 21.8], [-3, 21.6]]}, {t: 'area', kind: 'sand', poly: [[-3, 23], [20, 23], [40, 21], [64, 21], [83, 20.6], [83, 26.6], [62, 27], [40, 26.8], [20, 28.2], [-3, 28.6]]},
    {t: 'hill', poly: [[-3, 28.8], [10, 28.6], [21, 28.2], [32, 27], [44, 26.8], [56, 27], [68, 26.6], [83, 27], [83, 53], [-3, 53]], lv: 1}, {t: 'hill', poly: [[62, 33], [71, 30.4], [83, 30.6], [83, 53], [66, 53], [62.6, 43]], lv: 2, steep: true}, {t: 'hill', poly: [[-3, 36], [9, 35], [18, 38.4], [19.4, 46], [16, 53], [-3, 53]], lv: 2, steep: true}, {t: 'hill', poly: [[62, -3], [83, -3], [83, 4.4], [72, 5], [64, 2.6]], lv: 1},
    {t: 'river', pts: [[84, 17.2], [64, 17.7], [48, 17.3], [36, 17.7], [30.6, 17.6]], w: 11.2}, {t: 'river', pts: [[37, 14.8], [27, 12.6], [14, 12.2], [-4, 12.6]], w: 4.8}, {t: 'river', pts: [[37, 20.6], [27, 22.8], [14, 23.4], [-4, 23]], w: 4.8},
    {t: 'ford', a: [13, 8.8], b: [13, 15.4], w: 5.4}, {t: 'ford', a: [14.4, 20], b: [15, 26.8], w: 5.4},
    // 끊어진 인도교, 끊기지 않은 철교, 길과 철길
    {t: 'bridge', id: 'ingyo', a: [44.6, 11.2], b: [44.6, 25.2], w: 3.4, kind: 'stone', broken: true, gap: [.3, .7]}, {t: 'bridge', id: 'rail', a: [32.6, 10.8], b: [32.6, 25.6], w: 3.8, kind: 'rail'},
    {t: 'road', pts: [[44.8, -3], [44.4, 5], [44.6, 11]], w: 2.6}, {t: 'road', pts: [[44.6, 25.2], [44.8, 31], [43, 38], [44.6, 46], [44, 53]], w: 2.6}, {t: 'rail', kind: 'train', pts: [[31.6, -3], [32.6, 4], [32.6, 11]]}, {t: 'rail', kind: 'train', pts: [[32.6, 25.4], [32.6, 33], [30, 42], [29.6, 53]]}, {t: 'path', pts: [[50.4, 24.6], [50.2, 28.6], [48.6, 33.6], [44.6, 38.6]], w: 1.6}, {t: 'path', pts: [[-3, 32], [10, 31.4], [22, 31.8], [32, 32], [43.6, 32.6], [56, 31.6], [63, 28.8], [83, 28.4]], w: 1.6},
    // 둑 위의 참호와 가마니
    {t: 'trench', pts: [[24.6, 29.6], [27.4, 29], [30, 28.8]], w: 1.05}, {t: 'trench', pts: [[35, 28.4], [38.4, 28.2], [41.6, 28.4]], w: 1.05}, {t: 'trench', pts: [[52.4, 28.2], [55.6, 28.5], [58.6, 28.3]], w: 1.05}, {t: 'sandbag', pts: [[26, 27], [29.8, 26.4]]}, {t: 'sandbag', pts: [[35.8, 25.8], [41, 25.5]]}, {t: 'sandbag', pts: [[46.8, 26], [48.6, 26.1]]}, {t: 'sandbag', pts: [[52.4, 25.8], [57.4, 25.6]]}, {t: 'wire', pts: [[36.4, 24.3], [41.6, 24.1]]}, {t: 'wire', pts: [[53.4, 24.3], [58, 24.2]]},
    {t: 'explosive', id: 'drum', at: [30.25, 25.9]}, {t: 'explosive', id: 'fuel', at: [35.6, 9]}, {t: 'explosive', id: 'ammo', at: [54.6, 9.4]}, {t: 'prop', id: 'campfire', at: [47.8, 27.2]}, {t: 'prop', id: 'campfire', at: [52, 27]}, {t: 'prop', id: 'boat', at: [61, 24.2]}, {t: 'prop', id: 'boat', at: [47.4, 23.8], flip: true}, {t: 'prop', id: 'crate', at: [48, 30]}, {t: 'prop', id: 'ammo', at: [39.8, 30.6]}, 
    // 노량진과 흑석동, 강 건너 용산과 마포
    {t: 'building', id: 'office_a', at: [27, 34.6]}, {t: 'building', id: 'shop_a', at: [37, 35.4]}, {t: 'building', id: 'giwa_a', at: [50, 38.4]}, {t: 'building', id: 'giwa_b', at: [56.4, 35], flip: true}, {t: 'village', at: [55, 44], n: 5, kind: 'mixed'}, {t: 'village', at: [36.6, 44.6], n: 4, kind: 'choga'}, {t: 'village', at: [23, 42], n: 3, kind: 'mixed'}, {t: 'village', at: [53, 2.6], n: 4, kind: 'ruin'}, {t: 'village', at: [38, 2.6], n: 3, kind: 'ruin'}, {t: 'village', at: [22, 2], n: 4, kind: 'mixed'},
    {t: 'camp', at: [48.6, 35], n: 2, med: 1}, {t: 'vehicle', veh: 'gun105', at: [40, 34], ang: 270}, {t: 'prop', id: 'crate', at: [41.6, 34.6]}, {t: 'poles', pts: [[41.3, 35.8], [41, 37], [42.4, 47]], gap: 165}, {t: 'poles', pts: [[47, -1], [46.8, 9]], gap: 160}, {t: 'crater', at: [40, 30.4], n: 3}, {t: 'crater', at: [55, 30], n: 3}, {t: 'crater', at: [45, 8], n: 4},
    {t: 'trees', at: [70, 36], n: 9, r: 5}, {t: 'trees', at: [8, 42], n: 9, r: 5}, {t: 'trees', at: [61, 30.6], n: 4, r: 2.4}, {t: 'trees', at: [20, 32.6], n: 4, r: 2.4}, {t: 'trees', at: [73, 1.4], n: 6, r: 4}, {t: 'trees', at: [6, 2.6], n: 6, r: 4}, {t: 'rocks', at: [22, 17.6], n: 4, r: 3}]},
  deploy: {zone: [29.6, 27.4, 27, 7], face: 'N'}, zones: {naru: [44, 28, 5.4], west: [18, 28.4, 4], rail: [32.6, 27, 4]},
  allies: [{at: 0, nation: 'KR', name: '비상학도대', art: 'student', units: {rifle: 14}, from: [48, 31.6], to: [48, 31.6, 3], order: 'hold'}],
  movers: [{id: 'naru', art: 'ferry', at: 1, path: [[50.6, 13.4], [50.4, 23]], speed: 40, trips: 2, every: 28, stop: 6, back: true, drop: {civ_woman: 3, civ_man: 2, civ_granny: 1}, to: [[50.2, 28.6], [48.6, 33.6], [44.4, 39], [44.6, 46], [44, 53]], who: '사공', arrive: '다 내렸으면 또 건너가리다. 저쪽에 아직 사람이 있소.'},
    {id: 'last', art: 'ferry', at: 66, path: [[50.6, 13.4], [50.4, 23]], speed: 21, stop: 60, drop: {nurse: 1, rok_rifle: 4, civ_woman: 1, civ_elder: 1}, to: [[50.2, 28.6], [48.6, 33.6], [44.4, 39], [44.6, 46], [44, 53]], who: '사공', say: '마지막 배요! 다친 사람들이 탔소!', arrive: '닿았소. 천천히들 내리시오.'}],
  waves: [
    {at: 5, from: [58, 12.4], to: 'naru', units: NK(22, 5), boat: {art: 'ferry', n: 4, path: [[58, 12.6], [57, 22.9]], gap: 2.9, speed: 44}, order: 'charge', mods: EARLY, say: '안개 속에서 노 젓는 소리가 납니다. 한 척이 아닙니다!'},
    {pre: true, at: 9, from: [32.8, 5], to: 'naru', units: NK(30, 10), order: 'charge', mods: EARLY, say: '철교로 뛰어옵니다! 저 다리는 끊기지 않았습니다!'},
    {at: 27, from: [13, 3], to: 'naru', units: NK(26, 12), order: 'charge', mods: MASS, banner: '여의도 모래밭에 적', sub: '왼쪽 둑을 살피세요', say: '서쪽 모래밭으로 걸어서 건넙니다. 물이 허리밖에 안 찹니다!'},
    {at: 44, from: [38.6, 12.4], to: 'naru', units: NK(22, 5), boat: {art: 'ferry', n: 4, path: [[38.6, 12.6], [38.8, 22.9]], gap: 2.7, speed: 44}, order: 'charge', mods: MASS},
    {at: 56, from: [32.6, 1], to: 'naru', units: NK(32, 12), order: 'charge', mods: MASS},
    {at: 71, from: [57.4, 12.4], to: 'naru', units: NK(24, 10), boat: {art: 'ferry', n: 5, path: [[59, 12.6], [58.4, 22.9]], gap: 2.8, speed: 42}, order: 'charge', mods: MASS, say: '우리 배 옆으로 적의 배가 붙습니다! 강 가운데를 쏘십시오!'},
    {at: 86, from: [13, 3], to: 'naru', units: NK(26, 14), order: 'charge', mods: MASS},
    {at: 104, from: [32.6, 1], to: 'naru', units: NK(32, 12), order: 'charge', mods: MASS},
    {at: 120, from: [55, 12.4], to: 'naru', units: NK(26, 8), boat: {art: 'ferry', n: 5, path: [[56, 12.6], [55.6, 22.9]], gap: 2.8, speed: 44}, order: 'charge', mods: MASS},
    {at: 150, from: [32.6, 1], to: 'naru', units: NK(30, 14), order: 'charge', mods: LATE},
    {at: 158, from: [13, 3], to: 'naru', units: NK(20, 10), order: 'charge', mods: LATE},
    {at: 168, from: [57, 12.4], to: 'naru', units: NK(20, 8), boat: {art: 'ferry', n: 4, path: [[57, 12.6], [56, 22.9]], gap: 2.8, speed: 46}, order: 'charge', mods: LATE}],
  boss: {unit: 't34', n: 2, at: 134, from: [32.6, 0], to: 'rail', name: '철교 위의 전차', escort: {nk_rifle: 16}, order: 'advance', say: '철교 위에… 전차입니다. 전차가 강을 건넙니다!'},
  radio: [{at: 92, who: '여울', text: '다친 분들부터 내리세요. 저는 맨 나중에요.'}, {at: 186, who: '가람', text: '남쪽 길이 열려 있답니다. 조금만 더 버티면 됩니다.'}],
  events: [{at: 1.6, do: 'look', to: [44, 16.4, 4], time: 3.2}],
  turns: [{at: 126, light: 'day', weather: 'rain', sec: 12}],
  objectives: [{id: 'hold', type: 'hold', zone: 'naru', time: 200, text: '나루터 둑을 지키세요'}, {id: 'boat', type: 'escort', count: 19, optional: true, text: '나룻배로 건너온 사람들'}, {id: 't34', type: 'destroy', unit: 't34', count: 1, optional: true, text: '철교의 전차 세우기'}] },
// ───────────────────────── 05 대전 ─────────────────────────
// 한 문장: 불타는 대전역 앞 골목 세 갈래를 막아, 총알 속을 뚫고 다시 들어온 기관차가 사람들을 싣고 떠나게 한 다음, 길이 막힌 굴 대신 산길로 빠져나간다.
{ id: 'g1-05', battle: 'daejeon', name: '대전역, 다시 들어온 기관차', mode: 'breakout', time: 240, par: {alive: .45, obj: 'board'}, light: 'dusk', weather: 'dust', power: 1.55, refill: false, botSkills: ['volley', 'barrage', 'aid', 'rally'],
  map: {w: 86, h: 48, seed: 51, base: 'grass', season: 'summer', features: [
    // 시내는 서쪽, 역은 가운데, 동쪽은 옥천으로 넘어가는 산
    {t: 'area', kind: 'city', poly: [[-3, 10.4], [30, 10], [62, 10.4], [64, 20], [61, 31.6], [46, 36], [20, 36.6], [-3, 36]]}, {t: 'hill', poly: [[67, -3], [89, -3], [89, 9.8], [79, 10.2], [71, 8], [67.4, 3]], lv: 1}, {t: 'hill', poly: [[73, -3], [89, -3], [89, 5.4], [80, 6], [74.4, 3]], lv: 2, steep: true},
    {t: 'hill', poly: [[73, 20.4], [81, 18.6], [89, 18.4], [89, 51], [63, 51], [62.4, 43], [65.6, 35], [69.6, 26.6]], lv: 1}, {t: 'hill', poly: [[78, 25], [89, 22.6], [89, 51], [71, 51], [72, 42], [75, 33]], lv: 2, steep: true}, {t: 'hill', poly: [[83.4, 28], [89, 27], [89, 40], [82.4, 39], [81.6, 33]], lv: 3, steep: true},
    // 역의 두 줄기 철길과 승강장
    {t: 'rail', kind: 'train', pts: [[-3, 12.2], [40, 12.2], [66, 12.4], [78, 13], [89, 13]]}, {t: 'rail', kind: 'train', pts: [[-3, 14.4], [40, 14.4], [66, 14.4], [78, 14.8], [89, 14.8]]}, {t: 'area', kind: 'rock', poly: [[44, 15.6], [67.6, 15.6], [67.6, 17], [44, 17]]},
    // 큰길과 앞뒤 골목, 옥천 가는 길, 산길
    {t: 'road', pts: [[-3, 25], [20, 25], [40, 25], [54, 25.2], [62, 23.4], [70, 18.4], [78, 17], [89, 16.8]], w: 3}, {t: 'road', pts: [[-3, 18.4], [22, 18.4], [42, 18.6]], w: 2.2}, {t: 'road', pts: [[-3, 33.4], [22, 33.4], [44, 33], [56, 30.4], [60, 25]], w: 2.2}, {t: 'road', pts: [[12.4, 18], [12.4, 34], [12, 51]], w: 2}, {t: 'road', pts: [[28, 18], [28, 34], [28.6, 51]], w: 2}, {t: 'path', pts: [[56, 27], [62, 31], [68, 32.6], [73, 31], [78, 33], [83, 35], [89, 35.4]], w: 1.7},
    // 큰길 양쪽 집들
    ...[[4.4, 22.2, 'shop_a'], [8.8, 22.2, 'shop_b'], [16.4, 22.2, 'shop_a_ruin'], [20.4, 22.2, 'shop_b'], [24.2, 22.2, 'shop_a'], [31.8, 22.2, 'shop_b_ruin'], [35.8, 22.2, 'shop_a'], [4.8, 30.6, 'shop_b'], [9, 30.6, 'giwa_a'], [16.4, 30.6, 'office_a'], [21, 30.6, 'shop_a'], [24.8, 30.6, 'shop_b_ruin'], [31.6, 30.6, 'shop_a'], [35.8, 30.6, 'giwa_ruin']].map(([x, y, id]) => ({t: 'building', id, at: [x, y]})),
    {t: 'building', id: 'cityhall', at: [51.6, 20.8]}, {t: 'building', id: 'giwa_a', at: [6, 38.4]}, {t: 'building', id: 'choga_a', at: [18, 38.6]}, {t: 'building', id: 'giwa_b', at: [23.6, 38.4]}, {t: 'building', id: 'choga_b', at: [34, 37.6]}, {t: 'building', id: 'shop_b', at: [40, 37]}, {t: 'building', id: 'giwa_a', at: [47, 37.4], flip: true}, {t: 'building', id: 'choga_c', at: [53, 36.4]}, {t: 'building', id: 'choga_a', at: [40, 43.4]}, {t: 'building', id: 'choga_ruin', at: [22, 44.6]}, {t: 'building', id: 'choga_c', at: [8, 6.6]}, {t: 'building', id: 'shop_a_ruin', at: [20, 7.6]}, {t: 'building', id: 'giwa_ruin', at: [33, 7]}, {t: 'building', id: 'choga_b', at: [44, 6.4]}, {t: 'building', id: 'shop_b', at: [55, 7.4]},
    {t: 'vehicle', veh: 'rail_box', at: [28, 12.2], ang: 0}, {t: 'vehicle', veh: 'rail_flat', at: [37, 12.2], ang: 0}, {t: 'vehicle', veh: 'us_truck', at: [55.4, 28.6], ang: 200}, {t: 'vehicle', veh: 'us_truck', at: [75, 18.8], ang: 155}, {t: 'prop', id: 'wreck_a', at: [22, 25.8]}, {t: 'prop', id: 'wreck_c', at: [72.6, 19]}, {t: 'prop', id: 'wreck_e', at: [70, 16.8]},
    // 역 앞 진지(서쪽 골목을 본다)
    {t: 'barricade', pts: [[39.6, 17], [39.8, 20.4]]}, {t: 'sandbag', pts: [[39.4, 22.8], [39.8, 24]]}, {t: 'sandbag', pts: [[39.8, 26.6], [39.4, 28.4]]}, {t: 'barricade', pts: [[39.8, 31], [40.4, 34.6]]}, {t: 'sandbag', pts: [[44.4, 21], [44.6, 23]]}, {t: 'sandbag', pts: [[44.6, 27], [44.4, 29.4]]}, {t: 'sandbag', pts: [[72, 14], [71.4, 16.4]]}, {t: 'sandbag', pts: [[71.2, 18.6], [71.8, 20.4]]},
    {t: 'explosive', id: 'fuel', at: [33.4, 23.8]}, {t: 'explosive', id: 'drum', at: [30, 19.6]}, {t: 'explosive', id: 'drum', at: [33.6, 32]}, {t: 'explosive', id: 'ammo', at: [19, 24]}, {t: 'prop', id: 'ox_cart', at: [36.6, 26.8]}, {t: 'prop', id: 'crate', at: [50.4, 16.4]}, {t: 'prop', id: 'crate_b', at: [51.4, 16.2]}, {t: 'prop', id: 'crate', at: [64.6, 16.4]}, {t: 'prop', id: 'dump', at: [47, 16.6]}, {t: 'prop', id: 'jars', at: [44, 35]}, {t: 'prop', id: 'well', at: [50, 34.4]}, {t: 'prop', id: 'zelkova', at: [51.4, 28.8]},
    {t: 'camp', at: [60, 28.6], n: 2, med: 1}, {t: 'crater', at: [36, 25], n: 3}, {t: 'crater', at: [26, 19], n: 3}, {t: 'crater', at: [28, 27], n: 3}, {t: 'crater', at: [46, 25.6], n: 3}, {t: 'crater', at: [68, 21], n: 3}, {t: 'poles', pts: [[2, 23.8], [38, 23.8]], gap: 190}, {t: 'poles', pts: [[2, 10.4], [66, 10.6]], gap: 230},
    {t: 'forest', poly: [[74, 36], [81, 42], [84, 50], [72, 50]], kind: 'pine', density: .5}, {t: 'forest', poly: [[79, -2], [88, -2], [88, 5], [80, 5]], kind: 'pine', density: .5}, {t: 'trees', at: [67, 40], n: 6, r: 3}, {t: 'trees', at: [84.6, 25], n: 5, r: 2.6}, {t: 'trees', at: [69, 5.4], n: 4, r: 2.4}, {t: 'rocks', at: [72.6, 28.6], n: 5, r: 2}, {t: 'rocks', at: [79.6, 30.6], n: 4, r: 1.8}, {t: 'trees', at: [57.6, 41], n: 6, r: 3.4}]},
  deploy: {zone: [40.8, 18.6, 9.6, 13], face: 'W'}, zones: {square: [43.6, 25, 5.4], ridge: [75, 31.8, 4.6], rail: [54, 16.2, 4]},
  allies: [{at: 54, nation: 'US', name: '미 제24사단', units: {rifle: 13, at: 3, mg: 1}, from: [73, 18.2], to: 'square', greet: {native: 'Hey there.', ko: '안녕하세요. 아직 기차가 다니네요.'}}],
  movers: [{id: 'mika', art: 'mika_loco', at: 24, path: [[104, 14.8], [78, 14.8], [66, 14.4], [50.6, 14.4]], speed: 74, stop: 74, back: true, rev: true, cars: [{art: 'rail_tender', gap: 112}, {art: 'rail_box', gap: 220}, {art: 'rail_box', gap: 348}], who: '기관사', say: '기적 소리 들리오? 지금 역으로 들어갑니다!', banner: '미카 129', sub: '불타는 역으로 다시 들어옵니다', arrive: '김은 안 뺍니다. 태울 사람부터 태우시오!'}],
  convoy: [{at: 44, units: [{civ: 'civ_woman', n: 3}, {civ: 'civ_man', n: 3}, {civ: 'civ_elder', n: 2}], path: [[47.6, 47], [49, 40], [48.6, 34], [52.6, 27.6], [57, 23], [56.8, 18], [55, 16.2]], label: '열차에 탈 사람들', who: '기관사', say: '화물칸 문 열려 있소. 빨리들 오시오!'},
    {at: 62, units: [{civ: 'nurse', n: 1}, {civ: 'rok_rifle', n: 5}, {civ: 'civ_granny', n: 2}], path: [[60, 28], [58.4, 23.4], [57.6, 18], [56, 16.2]]}],
  waves: [
    {at: 7, from: [19, 25], to: 'square', units: NK(30, 10), order: 'charge', mods: EARLY, say: '큰길로 옵니다. 불길 사이로 그림자가 가득합니다!'},
    {hold: true, from: [11, 25.6], to: 'square', units: {nk_mg: 3, nk_rifle: 16, nk_officer: 1}, mods: POST, counter: 60, name: '네거리 기관총'},
    {at: 15, from: [13, 18.4], to: 'square', units: NK(26, 8, {mg: 1, mortar: 1}), order: 'siege', stand: 150, wait: 14, mods: EARLY},
    {at: 32, from: [12.4, 34], to: 'square', units: NK(24, 14), order: 'charge', mods: EARLY, banner: '남쪽 골목에 적', sub: '왼쪽 골목을 막으세요', say: '집들 뒤로 돌았습니다! 남쪽 골목입니다!'},
    {at: 47, from: [12, 25], to: 'square', units: NK(32, 12), order: 'charge', mods: MASS},
    {at: 76, from: [12, 18.4], to: 'square', units: NK(30, 12), order: 'charge', mods: MASS, say: '철길 쪽 골목으로 뛰어듭니다. 기관차를 노립니다!'},
    {at: 90, from: [27.6, 46], to: 'square', units: NK(26, 12), order: 'charge', mods: MASS},
    {at: 105, from: [12, 25], to: 'square', units: NK(30, 12), order: 'charge', mods: LATE},
    {at: 119, from: [12, 33], to: 'square', units: NK(26, 12), order: 'charge', mods: LATE, say: '남쪽 골목에 또 있습니다. 기관차가 떠날 때까지만요!'},
    {hold: true, at: 96, from: [73.6, 16.6], to: [73, 17, 3], units: {nk_mg: 3, nk_rifle: 16, nk_officer: 1}, mods: POST, counter: 170, face: 180, name: '굴 앞을 막은 적'},
    {when: {obj: 'hold'}, delay: 3, from: [20, 25], to: 'ridge', units: NK(26, 10), order: 'charge', mods: LATE},
    {when: {obj: 'hold'}, delay: 4, from: [61, 44], to: [66, 31.6, 4], units: NK(28, 12), order: 'charge', mods: LATE, banner: '굴이 막혔습니다', sub: '동쪽 산길로 빠져나가세요', say: '남쪽으로 돌아온 적입니다! 산길 어귀를 막으려 합니다!'},
    {when: {obj: 'hold'}, delay: 9, from: [46, 7], to: [60, 25, 5], units: NK(20, 8), order: 'charge', mods: LATE}],
  boss: {unit: 't34', n: 3, at: 60, from: [4, 25], to: 'square', name: 'T-34 전차', escort: {nk_rifle: 14}, order: 'advance', who: '스탠', say: '옵니다. 가까이 올 때까지 기다려요.'},
  radio: [{at: 65, who: '스탠', text: '새 로켓포가 왔습니다. 이번엔 뚫립니다.'}, {at: 84, who: '스탠', text: '골목마다 하나씩 맡읍시다.'}, {when: {obj: 'hold'}, who: '기관사', text: '다 탔소! 미카 129, 나갑니다!'}],
  events: [{at: 0, do: 'fire', to: [18, 38, 1.4], n: 3, time: 260}, {at: 0, do: 'fire', to: [16.8, 21.2, 1.2], n: 2, time: 260}, {at: 0, do: 'fire', to: [31.8, 21.4, 1.4], n: 3, time: 260}, {at: 0, do: 'fire', to: [33.4, 6.4, 1.6], n: 3, time: 260}, {at: 0, do: 'fire', to: [20.4, 7, 1], n: 2, time: 260, size: 22}, {at: 40.6, do: 'look', to: [55, 17, 3], time: 3.4}, {at: 34, do: 'boom', to: [34, 37.4, 1], n: 2, dmg: 900}, {at: 35, do: 'fire', to: [34, 37, 1.4], n: 3, time: 220}, {at: 70, do: 'fire', to: [40.2, 36.6, 1], n: 2, time: 180}, {at: 58, do: 'shell', to: [47, 13.4, 5], n: 6, gap: .7, dmg: 30}, {when: {obj: 'hold'}, delay: 11, who: '테리', say: '남쪽 길이 막혔습니다. 산으로 가세요.'}, {when: {obj: 'hold'}, delay: 20, who: '테리', say: '저는 다친 친구와 천천히 가겠습니다.'}, {when: {obj: 'hold'}, delay: 9, do: 'light', set: 'night', time: 40}],
  objectives: [{id: 'hold', type: 'hold', zone: 'square', time: 136, text: '기관차가 떠날 때까지 지키기'}, {id: 'out', type: 'reach', zone: 'ridge', count: 24, exit: [87, 35.4], after: {obj: 'hold'}, text: '산길로 빠져나가세요'}, {id: 'board', type: 'escort', count: 16, optional: true, text: '사람들을 기차에 태우기'}, {id: 't34', type: 'destroy', unit: 't34', count: 2, optional: true, text: '골목에서 전차 두 대 막기'}] },
// ───────────────────────── 07 다부동 ─────────────────────────
// 한 문장: 전조등을 켠 전차가 골짜기 국도로 내려오는 밤, 양쪽 산비탈 사이의 길목을 막고 지게부대가 산으로 오를 때까지 버틴다.
{ id: 'g1-07', battle: 'dabudong', name: '다부동 골짜기의 밤', mode: 'hold', time: 210, par: {alive: .5, best: .7}, light: 'night', weather: null, nightVision: 190, power: 1.28, crowd: 1.1, botSkills: ['volley', 'barrage', 'aid', 'fortify'],
  map: {w: 64, h: 48, seed: 71, base: 'grass', season: 'summer', features: [
    // 왼쪽 유학산, 오른쪽 가산
    {t: 'hill', poly: [[-3, -3], [20, -3], [18.5, 7], [15.5, 15], [16.5, 25], [13.5, 34], [15, 51], [-3, 51]], lv: 1}, {t: 'hill', poly: [[-3, -3], [14, -3], [12.5, 8], [9.5, 17], [10.5, 26], [7, 36], [8, 51], [-3, 51]], lv: 2, steep: true}, {t: 'hill', poly: [[-3, -3], [7, -3], [6, 9], [3.6, 17], [4, 23], [-3, 24]], lv: 3, steep: true},
    {t: 'hill', poly: [[46, -3], [67, -3], [67, 51], [50, 51], [51.5, 39], [48.5, 30], [50.5, 18], [47, 8]], lv: 1}, {t: 'hill', poly: [[52, -3], [67, -3], [67, 51], [57, 51], [58, 40], [55, 30], [57, 19], [53, 9]], lv: 2, steep: true}, {t: 'hill', poly: [[59, -3], [67, -3], [67, 44], [63, 40], [61, 28], [62, 16]], lv: 3, steep: true},
    // 대구로 가는 국도, 바로 서쪽에 나란한 개울, 양쪽 산길. 길가에는 나무가 줄지어 있다
    {t: 'road', pts: [[35.4, -3], [34.6, 6], [33, 14], [33.8, 22], [34, 30], [32.8, 39], [34.2, 51]], w: 2.8}, {t: 'stream', pts: [[29.8, -3], [29.2, 6], [27.6, 14], [28.4, 22], [28.5, 30], [27.4, 39], [28.8, 51]], w: 1.2},
    {t: 'path', pts: [[-3, 9], [4, 11], [9.6, 14.6], [14, 18.4], [18.6, 23.4], [23.4, 26.4]], w: 1.5}, {t: 'path', pts: [[67, 12], [60, 14.6], [54, 18.6], [49, 22.4], [44.6, 26.4]], w: 1.5}, {t: 'path', pts: [[33, 38.6], [27, 37.6], [18, 34.8], [11, 31], [5, 29.6], [-3, 29]], w: 1.5}, {t: 'bridge', id: 'log', a: [25.6, 37.2], b: [29.4, 38], w: 1.8, kind: 'wood'},
    {t: 'paddy', poly: [[18.6, 9.6], [26, 9], [25.6, 18], [19.2, 18.8]], ang: .08}, {t: 'paddy', poly: [[36.8, 9], [44.6, 8.6], [45, 18], [37.2, 18.6]], ang: -.05}, {t: 'paddy', poly: [[17.6, 39.4], [25.2, 40.4], [25.4, 46], [17, 46]], ang: .06}, {t: 'paddy', poly: [[38, 43], [47, 42.6], [47.6, 49], [38.4, 49.6]], ang: -.04},
    ...[[37.1, 1.4], [36.7, 4.8], [36, 8.6], [35.2, 12.6], [35.8, 16.6], [36.2, 20.4], [36, 33.6], [35.2, 37.2], [35, 41.4], [35.8, 45.6]].map(([x, y], k) => ({t: 'prop', id: POPLAR[k % 2], at: [x, y]})),
    // 길목 진지
    {t: 'sandbag', pts: [[19.6, 27.4], [23.8, 26.6]]}, {t: 'sandbag', pts: [[29.6, 26], [31.6, 25.8]]}, {t: 'sandbag', pts: [[36.2, 25.8], [40.2, 26.2]]}, {t: 'sandbag', pts: [[42.4, 27], [46.2, 27.8]]}, {t: 'sandbag', pts: [[14.6, 25.6], [17.2, 27.4]]},
    {t: 'wire', pts: [[18.6, 23.4], [26.6, 22.6]]}, {t: 'wire', pts: [[36.4, 22.6], [42.6, 23]]}, {t: 'prop', id: 'wreck_a', at: [37.4, 13.4], ang: 0}, {t: 'prop', id: 'wreck_c', at: [30.8, 19.8]}, {t: 'explosive', id: 'fuel', at: [31, 21.6]}, {t: 'explosive', id: 'drum', at: [38.4, 20.4]}, {t: 'explosive', id: 'ammo', at: [31.4, 8.4]}, {t: 'prop', id: 'minesign', at: [36.4, 24.2]},
    {t: 'building', id: 'choga_a', at: [22.6, 33.4]}, {t: 'building', id: 'choga_ruin', at: [40, 34.4]}, {t: 'building', id: 'giwa_a', at: [46, 37], flip: true}, {t: 'building', id: 'choga_b', at: [38.8, 40.2]}, {t: 'building', id: 'choga_ruin', at: [23, 6]}, {t: 'building', id: 'choga_c', at: [40.6, 4.8]}, {t: 'prop', id: 'jars', at: [25, 34]}, {t: 'prop', id: 'well', at: [37, 36.6]}, {t: 'prop', id: 'zelkova', at: [42.8, 31.6]},
    {t: 'camp', at: [43, 40.6], n: 2, med: 1}, {t: 'crater', at: [35, 24], n: 3}, {t: 'crater', at: [31.6, 16.6], n: 4}, {t: 'crater', at: [39.4, 29.6], n: 2}, {t: 'poles', pts: [[31.8, 1], [30.8, 9], [30.6, 17]], gap: 170}, {t: 'poles', pts: [[31.4, 31], [30.6, 45]], gap: 170},
    {t: 'forest', poly: [[-2, -2], [12, -2], [11, 7], [2, 8.4], [-2, 7]], kind: 'pine', density: .6}, {t: 'forest', poly: [[-2, 13], [7, 16], [8, 25], [-2, 27]], kind: 'pine', density: .5}, {t: 'forest', poly: [[-2, 33], [6, 33], [12, 40], [11, 50], [-2, 50]], kind: 'mixed', density: .5}, {t: 'forest', poly: [[56, -2], [66, -2], [66, 11], [57, 12]], kind: 'pine', density: .55}, {t: 'forest', poly: [[58, 18], [66, 17], [66, 50], [60, 50], [58, 34]], kind: 'pine', density: .5}, {t: 'trees', at: [15, 4], n: 6, r: 3.6}, {t: 'trees', at: [53, 36], n: 6, r: 4}, {t: 'rocks', at: [12.4, 22], n: 4, r: 2.6}, {t: 'rocks', at: [52, 26], n: 5, r: 3}]},
  deploy: {zone: [19.4, 27.4, 27, 8], face: 'N'}, zones: {pass: [33.9, 27, 5], left: [21.6, 27, 4], right: [45, 27.6, 4], bend: [33, 12.6, 4]},
  waves: [
    {pre: true, at: 3, from: [33.8, 6], to: 'pass', units: NK(30, 10), order: 'charge', mods: EARLY, say: '골짜기 위쪽에서 발소리가 납니다. 적은 수가 아닙니다.'},
    {hold: true, from: [33, 11.6], to: 'pass', units: {nk_mg: 4, nk_rifle: 14, nk_officer: 1}, mods: POST, counter: 60, name: '굽잇길 기관총'},
    {at: 12, from: [35, 0], to: 'pass', units: NK(26, 6, {mg: 2, mortar: 1}), order: 'siege', stand: 160, wait: 22, mods: EARLY},
    {at: 33, from: [0, 9.6], to: 'pass', units: NK(24, 14), order: 'charge', mods: EARLY, banner: '유학산 비탈에 적', sub: '왼쪽 산길을 막으세요', say: '유학산 쪽 산길로 내려옵니다! 왼쪽입니다!'},
    {at: 62, from: [33.4, 5], to: 'pass', units: NK(32, 12), order: 'charge', mods: MASS},
    {at: 88, from: [64, 12.6], to: 'pass', units: NK(26, 14), order: 'charge', mods: MASS, banner: '가산 비탈에 적', sub: '오른쪽 산길을 막으세요', say: '이번에는 가산 쪽입니다. 오른쪽 비탈!'},
    {at: 103, from: [34, 4], to: 'pass', units: NK(28, 8, {mg: 2, mortar: 1}), order: 'siege', stand: 165, wait: 20, mods: MASS},
    {at: 124, from: [2, 10], to: 'pass', units: NK(22, 12), order: 'charge', mods: LATE, say: '왼쪽 비탈에 또 붙었습니다!'},
    {at: 148, from: [32.6, 5], to: 'pass', units: NK(26, 10), order: 'charge', mods: LATE, say: '동이 트기 전에 한 번 더 옵니다. 여기서 막으면 됩니다!'},
    {at: 163, from: [36, 4], to: 'pass', units: NK(24, 10), order: 'charge', mods: LATE}],
  boss: {unit: 't34', n: 3, at: 54, from: [35.2, 0], to: 'pass', name: 'T-34 전차 종대', escort: {nk_rifle: 18}, order: 'advance', say: '불빛입니다! 국도에 전차 불빛이 셋!'},
  allies: [{at: 44, nation: 'US', name: '미 제27연대', units: {rifle: 14, mg: 2, tank: 2}, veh: 'm26', from: [34, 47], to: [34, 30, 4], greet: {native: 'Evening, fellas.', ko: '저녁입니다. 골짜기 길은 저희가 맡죠.'}}],
  convoy: {at: 58, units: [{civ: 'porter', n: 12}], path: [[33.8, 48], [32.8, 39.4], [30, 38.2], [25, 37], [18, 34.8], [11, 31.2], [5, 29.8], [-2, 29]], need: 12, label: '지게부대', who: '보람', say: '길 좀 비켜 주소. 탄약하고 주먹밥이오!'},
  radio: [{at: 76, who: '레이', text: '소리가 꼭 볼링장 같군요.'}, {at: 128, who: '레이', text: '번쩍이는 곳을 보세요. 저기입니다.'}],
  events: [{at: 154, do: 'flare', to: [33.4, 17, 5], time: 26, r: 400, say: '조명탄 올립니다. 골짜기가 다 보일 겁니다!', who: '미 제27연대'}, {at: 166, do: 'flare', to: [33.6, 21, 5], time: 26, r: 400}, {at: 160, do: 'order', wave: 1, order: 'charge', to: 'pass'}],
  turns: [{at: 188, light: 'dawn', sec: 16}],
  objectives: [{id: 'hold', type: 'hold', zone: 'pass', time: 210, grace: 22, text: '다부동 골짜기 길목을 지키세요'}, {id: 'porter', type: 'escort', count: 12, optional: true, text: '지게부대를 산으로 올리기'}, {id: 't34', type: 'destroy', unit: 't34', count: 3, optional: true, text: '전차 세 대 멈춰 세우기'}] },
// ───────────────────────── 08 포항 ─────────────────────────
// 한 문장: 군번 없는 학생들이 캄캄한 새벽 학교 담장 안에서, 시내 사람들이 형산강을 다 건널 때까지 교문과 무너진 담을 번갈아 막는다.
{ id: 'g1-08', battle: 'pohang', name: '학교 담장 안에서', mode: 'hold', time: 205, par: {alive: .5, obj: 'people'}, light: 'night', weather: null, nightVision: 200, grade: {amb: [1.3, 1.3, 1.2]}, power: 1.22, crowd: 1.28, botSkills: ['rally', 'charge', 'fortify', 'aid'],
  map: {w: 62, h: 50, seed: 81, base: 'grass', season: 'summer', features: [
    // 소티재와 학교 뒷산
    {t: 'hill', poly: [[-3, -3], [22, -3], [20, 3], [13, 8.4], [5, 11.4], [-3, 12]], lv: 1}, {t: 'hill', poly: [[-3, -3], [9, -3], [8, 2.4], [3, 6], [-3, 7]], lv: 2, steep: true}, {t: 'hill', poly: [[-3, 24], [5, 23], [11.4, 27], [11, 34], [4, 37], [-3, 37]], lv: 1},
    // 길: 고개에서 교문으로, 담을 돌아 강으로
    {t: 'road', pts: [[14, -3], [15.4, 4], [21, 9.4], [28.4, 12.4], [31.2, 15], [31.2, 18.6]], w: 2.4}, {t: 'road', pts: [[29, 12.6], [40, 12.6], [48.4, 15], [50, 23], [49.4, 32], [42, 37.4], [33.4, 38.6], [32.6, 41]], w: 2.1}, {t: 'road', pts: [[-3, 38.6], [10, 39.2], [22, 38.4], [33, 39]], w: 1.9}, {t: 'road', pts: [[32.6, 46.6], [32.4, 53]], w: 2.1}, {t: 'path', pts: [[31.4, 33], [31.8, 38.6]], w: 1.4},
    {t: 'river', pts: [[-3, 44.4], [11, 43.8], [24, 44.4], [40, 43.8], [52, 44.6], [65, 44]], w: 4}, {t: 'bridge', id: 'hyeongsan', a: [32.6, 41], b: [32.6, 47], w: 3, kind: 'wood'},
    {t: 'paddy', poly: [[17, 11.4], [26.6, 14.6], [26, 16.4], [17, 16.2]], ang: .1}, {t: 'paddy', poly: [[23, -1], [36, -1], [36, 9.4], [25, 8]], ang: .04}, {t: 'paddy', poly: [[38, 1], [50, 0], [51, 10.4], [38.4, 10.4]], ang: -.05},
    // 학교: 운동장, 벽돌담, 교문, 동쪽의 무너진 담
    {t: 'area', kind: 'dirt', poly: [[19, 19], [43.6, 19], [43.6, 28.6], [40, 32], [22, 32], [19, 29]]},
    {t: 'wall', kind: 'brick', pts: [[18, 18], [28.8, 18]]}, {t: 'wall', kind: 'brick', pts: [[33.6, 18], [44, 18]]}, {t: 'wall', kind: 'brick', pts: [[44, 18.6], [44, 23]]}, {t: 'wall', kind: 'brick', pts: [[44, 28], [44, 33.4]]}, {t: 'wall', kind: 'brick', pts: [[43.4, 33.6], [33.4, 33.6]]}, {t: 'wall', kind: 'brick', pts: [[29.4, 33.6], [18, 33.6]]}, {t: 'wall', kind: 'brick', pts: [[18, 33], [18, 18.6]]},
    {t: 'building', id: 'school', at: [31.4, 30]}, {t: 'building', id: 'choga_b', at: [21.6, 30.6]}, {t: 'prop', id: 'zelkova', at: [40.6, 30]}, {t: 'prop', id: 'well', at: [25.4, 31]}, {t: 'prop', id: 'crate', at: [36, 28]}, {t: 'prop', id: 'crate', at: [36.8, 28.4]}, {t: 'prop', id: 'campfire', at: [26.4, 27.6]},
    {t: 'sandbag', pts: [[25.6, 21], [29, 21.8]]}, {t: 'sandbag', pts: [[33.4, 21.8], [36.8, 21]]}, {t: 'sandbag', pts: [[40.4, 22.4], [40, 25]]}, {t: 'sandbag', pts: [[40, 26.4], [40.4, 29]]}, {t: 'rocks', at: [44.4, 25.6], n: 3, r: 1.6}, {t: 'barricade', at: [30, 17.4]},
    // 시내
    {t: 'building', id: 'choga_a', at: [23, 12.4]}, {t: 'building', id: 'giwa_a', at: [38.4, 14.8], flip: true}, {t: 'building', id: 'choga_c', at: [54, 12]}, {t: 'building', id: 'giwa_b', at: [55, 19.6]}, {t: 'building', id: 'choga_a', at: [55, 27], flip: true}, {t: 'building', id: 'choga_b', at: [11.6, 17]}, {t: 'building', id: 'choga_ruin', at: [12.4, 22.6]}, {t: 'village', at: [20, 41.6], n: 3, kind: 'mixed'}, {t: 'building', id: 'shop_a', at: [25.6, 36.2]}, {t: 'building', id: 'shop_b', at: [38, 41.2]}, {t: 'building', id: 'giwa_a', at: [46, 40.4]}, {t: 'building', id: 'choga_c', at: [6, 41.4]}, {t: 'prop', id: 'jars', at: [40.4, 15.4]}, {t: 'prop', id: 'jars', at: [25, 13.2]},
    {t: 'explosive', id: 'drum', at: [15.8, 20.8]}, {t: 'explosive', id: 'fuel', at: [35.4, 15.6]}, {t: 'explosive', id: 'drum', at: [47, 21.4]}, {t: 'explosive', id: 'ammo', at: [26.4, 9]},
    {t: 'poles', pts: [[18, 5], [27, 10.6], [44, 11.2]], gap: 160}, {t: 'poles', pts: [[51.6, 20], [51, 31]], gap: 160}, {t: 'crater', at: [31, 14], n: 3}, {t: 'crater', at: [46, 25], n: 2}, {t: 'crater', at: [34, 24], n: 2},
    {t: 'forest', poly: [[-2, -2], [11, -2], [12, 5], [4, 9.6], [-2, 10]], kind: 'pine', density: .6}, {t: 'forest', poly: [[-2, 25], [5, 25], [9, 29], [8, 34], [-2, 35]], kind: 'pine', density: .55}, {t: 'trees', at: [57, 5], n: 6, r: 4}, {t: 'trees', at: [57, 34], n: 6, r: 4}, {t: 'trees', at: [14, 30], n: 4, r: 2.4}, {t: 'trees', at: [6, 16], n: 5, r: 3}]},
  deploy: {zone: [20.4, 20, 21, 8.4], face: 'N'}, zones: {yard: [31.4, 23.4, 5.4], gate: [31.2, 19, 4], east: [43.4, 25.4, 4], west: [19, 26, 4], south: [32.6, 39.4, 4]},
  waves: [
    {pre: true, at: 4, from: [19.4, 7.6], to: 'gate', units: NK(30, 10), order: 'charge', mods: EARLY, say: '교문 쪽 발소리가 빨라졌어. 뛰어온다!', who: '한들'},
    {at: 16, from: [36, 0], to: 'gate', units: NK(26, 6, {mg: 3}), order: 'siege', stand: 165, wait: 26, mods: EARLY},
    {hold: true, from: [33.4, 5], to: 'gate', units: {nk_mg: 4, nk_rifle: 16, nk_officer: 1}, mods: POST, counter: 60, name: '논둑 기관총'},
    {at: 40, from: [61, 27.4], to: 'yard', units: NK(24, 14), order: 'charge', mods: EARLY, banner: '무너진 담에 적', sub: '오른쪽 담 틈을 막으세요', say: '동쪽 담 무너진 데! 그리로 들어온다!', who: '솔'},
    {at: 64, from: [16, 0], to: 'gate', units: NK(30, 12), order: 'charge', mods: MASS},
    {at: 104, pull: false, from: [0, 22], to: 'yard', units: NK(26, 14), order: 'charge', mods: MASS},
    {at: 116, from: [30, 0], to: 'gate', units: NK(28, 8, {mg: 2, mortar: 1}), order: 'siege', stand: 165, wait: 16, mods: MASS},
    {at: 134, from: [61, 33.6], to: 'south', via: [52, 35.4], units: NK(16, 12), order: 'flank', mods: LATE, banner: '강 쪽 길에 적', sub: '피란길에 한 소대를 보내세요', say: '강 쪽으로 돌아가는 적이 있어! 사람들한테 간다!', who: '한들'},
    {at: 152, from: [15, 0], to: 'gate', units: NK(26, 10), order: 'charge', mods: LATE},
    {at: 160, from: [61, 26], to: 'yard', units: NK(20, 8), order: 'charge', mods: LATE, say: '이번엔 양쪽이야! 모두 일어나!', who: '솔'}],
  convoy: [{at: 84, units: [{civ: 'civ_granny', n: 1}, {civ: 'civ_woman', n: 4}, {civ: 'civ_man', n: 3}, {civ: 'civ_child', n: 2}, {civ: 'civ_elder', n: 2}], path: [[-1, 38.8], [10, 39.2], [22, 38.6], [31, 39], [32.6, 41.4], [32.6, 47], [32.4, 51.4]], need: 12, label: '강 건넌 사람'}, {at: 112, units: [{civ: 'rok_radio', n: 2}, {civ: 'civ_man', n: 3}, {civ: 'civ_woman', n: 4}, {civ: 'civ_child', n: 1}, {civ: 'police', n: 2}], path: [[-1, 38.8], [10, 39.2], [22, 38.6], [31, 39], [32.6, 41.4], [32.6, 47], [32.4, 51.4]], need: 8}],
  radio: [{at: 2, who: '솔', text: '아직 쏘지 마. 담에 붙어. 옆 사람 옷자락 잡고.'}, {at: 86, who: '한들', text: '솔아. 편지 다음 줄, 생각났냐.'}, {at: 90, who: '솔', text: '…오늘은 해가 떴다고 쓸 거야.'}, {at: 97, who: '한들', text: '서쪽 담에 뭘 쌓고 있어. 담에서 떨어져!'}],
  events: [{at: 102, do: 'boom', to: [17.4, 25.4, 1.6], n: 3, gap: .25, dmg: 190, big: false, banner: '서쪽 담이 무너졌습니다', sub: '왼쪽 틈을 막으세요', kind: 'danger'}, {at: 158, do: 'order', wave: 7, order: 'charge', to: 'yard'}, {at: 168, do: 'order', wave: 2, order: 'charge', to: 'yard'}],
  turns: [{at: 78, light: 'dawn', sec: 14}, {at: 150, light: 'day', sec: 16}],
  objectives: [{id: 'hold', type: 'hold', zone: 'yard', time: 205, grace: 22, text: '학교 운동장을 지키세요'}, {id: 'people', type: 'escort', count: 20, optional: true, text: '스무 사람을 강 건너로'}] },
// ───────────────────────── 06 함안 ─────────────────────────
// 한 문장: 달 밝은 밤 고갯마루를 해병과 나란히 붙든 중대가, 해 질 무렵 전차와 함께 불탄 함안으로 내려가 되찾고, 이튿날 짙은 안개 속에서 그 읍내를 지킨다.
{ id: 'g1-06', battle: 'haman', name: '고개의 밤, 안개의 아침', mode: 'night', time: 300, par: {alive: .5, best: .7}, light: 'night', weather: null, nightVision: 210, grade: {amb: [1.45, 1.4, 1.28]}, power: 1.4, refill: false, botSkills: ['volley', 'barrage', 'aid', 'rally'],
  map: {w: 80, h: 48, seed: 61, base: 'grass', season: 'summer', features: [
    // 남북으로 선 산줄기 가운데가 잘록한 고갯마루. 북쪽이 서북산, 남쪽이 필봉 쪽
    {t: 'hill', poly: [[16, -3], [44, -3], [45, 6], [42.6, 12.4], [37, 16.8], [30, 18.2], [23, 16.8], [18.4, 11], [16.4, 4]], lv: 1}, {t: 'hill', poly: [[22, -3], [40, -3], [40.4, 5], [36.6, 10.6], [30, 12.8], [25, 10.6], [21.8, 5]], lv: 2, steep: true}, {t: 'hill', poly: [[26, -3], [37, -3], [36, 3], [31, 6], [27, 3.4]], lv: 3, steep: true},
    {t: 'hill', poly: [[18, 51], [17, 43], [19.4, 35.6], [24, 30.2], [31, 28.4], [38, 30], [43, 35.4], [44.6, 43], [43.6, 51]], lv: 1}, {t: 'hill', poly: [[23.4, 51], [22.8, 43.6], [26, 37.6], [31, 34.8], [36.2, 36.6], [39.4, 43.4], [38.6, 51]], lv: 2, steep: true},
    // 진주 쪽에서 고개를 넘어 함안을 지나 마산으로 가는 길
    {t: 'road', pts: [[-3, 24.8], [8, 24.2], [18, 23.4], [30, 23], [42, 23.6], [49, 23], [58, 22.4], [68, 23], [83, 22.2]], w: 2.5}, {t: 'road', pts: [[62.4, -3], [61.2, 8], [60.6, 16], [60.4, 23], [61.6, 32], [60, 42], [61.6, 51]], w: 1.9},
    {t: 'path', pts: [[30, -3], [29.6, 4], [31.4, 10], [30.4, 16], [30, 21]], w: 1.5}, {t: 'path', pts: [[-3, 39.6], [8, 40.6], [18, 41.6], [26, 41.2], [34, 42.2], [42, 40.6], [50, 36.6], [57, 30]], w: 1.5}, {t: 'path', pts: [[18.6, 41], [22, 35], [25.6, 30], [28, 25]], w: 1.3},
    {t: 'stream', pts: [[47.4, -3], [48.8, 8], [47.6, 18], [48.6, 27], [47, 36], [48.6, 51]], w: 1.9}, {t: 'bridge', id: 'haman', a: [45.8, 23.4], b: [51, 22.9], w: 2.8, kind: 'stone'},
    {t: 'paddy', poly: [[50.6, 1], [58.6, .6], [58.8, 8.6], [51, 9.6]], ang: -.05}, {t: 'paddy', poly: [[50.4, 38.6], [58, 39], [57.6, 46], [50.4, 46.6]], ang: .06}, {t: 'paddy', poly: [[1, 12.4], [12, 11.6], [13, 19.8], [2, 20.8]], ang: .07}, {t: 'paddy', poly: [[2, 28.4], [13.6, 27.8], [14.6, 36], [3, 37]], ang: -.05}, {t: 'paddy', poly: [[70, 26.4], [79, 26], [79, 34], [70.6, 34.4]], ang: .03},
    // 고개 진지(서쪽을 본다)
    {t: 'trench', pts: [[25.8, 18], [25, 19.6], [25.2, 21.4]], w: 1.05}, {t: 'trench', pts: [[25.2, 25], [24.8, 26.8], [25.6, 28.8]], w: 1.05}, {t: 'sandbag', pts: [[23, 18.8], [22.6, 21.2]]}, {t: 'sandbag', pts: [[22.6, 25.2], [23, 27.8]]}, {t: 'wire', pts: [[19.4, 16.2], [18.8, 21]]}, {t: 'wire', pts: [[18.8, 25.8], [19.4, 30]]},
    {t: 'explosive', id: 'fuel', at: [17.2, 21.8]}, {t: 'explosive', id: 'ammo', at: [13, 22.6]}, {t: 'explosive', id: 'drum', at: [17.8, 25.8]}, {t: 'prop', id: 'wreck_d', at: [13.4, 26.4]}, {t: 'prop', id: 'wreck_c', at: [44, 21.2]}, {t: 'prop', id: 'mortar_pit', at: [36.4, 20.6]}, {t: 'prop', id: 'mortar_pit', at: [36.8, 26]}, {t: 'prop', id: 'ammo', at: [38, 20.2]},
    {t: 'camp', at: [39.6, 27.4], n: 2, med: 1}, {t: 'vehicle', veh: 'gun105', at: [41, 20], ang: 180}, {t: 'prop', id: 'crate', at: [42.4, 19]}, {t: 'poles', pts: [[1, 22.8], [12, 22.2]], gap: 180}, {t: 'poles', pts: [[33, 21.2], [44, 21.8]], gap: 180}, {t: 'poles', pts: [[66, 21], [79, 20.4]], gap: 180},
    // 산 동쪽 기슭의 함안 읍내
    {t: 'area', kind: 'dirt', poly: [[53.6, 17.6], [67.6, 17.6], [68.4, 27.8], [53, 28]]}, {t: 'building', id: 'giwa_a', at: [55.4, 16.8]}, {t: 'building', id: 'giwa_b', at: [66, 17], flip: true}, {t: 'building', id: 'shop_a', at: [55.6, 28.4]}, {t: 'building', id: 'shop_b', at: [66, 28.6]}, {t: 'building', id: 'choga_a', at: [54.2, 11.8], tag: 'town'}, {t: 'building', id: 'choga_b', at: [67.6, 11.4], tag: 'town'}, {t: 'building', id: 'choga_c', at: [54, 34], tag: 'town'}, {t: 'building', id: 'choga_a', at: [68.4, 34.8], flip: true, tag: 'town'}, {t: 'building', id: 'choga_ruin', at: [73.4, 15.8]}, {t: 'building', id: 'choga_ruin', at: [65, 38.4]}, {t: 'building', id: 'choga_b', at: [74.4, 9.6]},
    {t: 'wall', kind: 'stone', pts: [[52.4, 18.8], [52.2, 20.8]]}, {t: 'wall', kind: 'stone', pts: [[52.2, 25], [52.6, 27]]}, {t: 'prop', id: 'well', at: [64, 20.4]}, {t: 'prop', id: 'zelkova', at: [57.6, 20]}, {t: 'prop', id: 'jars', at: [64.4, 26.6]}, {t: 'prop', id: 'ox_cart', at: [57.6, 26]}, {t: 'sandbag', pts: [[54.4, 25], [56.4, 25.2]]}, {t: 'sandbag', pts: [[63, 17.8], [65, 18.4]]}, {t: 'explosive', id: 'drum', at: [62.8, 25.2]},
    {t: 'forest', poly: [[17, -2], [25, -2], [23, 7], [18, 8]], kind: 'pine', density: .45}, {t: 'forest', poly: [[34, 7], [43, 0], [43.6, 8], [37, 14]], kind: 'pine', density: .5}, {t: 'forest', poly: [[23, 44], [38, 44.6], [38, 50], [23, 50]], kind: 'pine', density: .5}, {t: 'forest', poly: [[35, 31.6], [41.6, 36], [42.4, 39], [36.4, 35.6]], kind: 'mixed', density: .5}, {t: 'trees', at: [8, 6], n: 7, r: 4.4}, {t: 'trees', at: [76, 42], n: 6, r: 4}, {t: 'trees', at: [6, 45.6], n: 5, r: 3}, {t: 'rocks', at: [22.6, 14.6], n: 5, r: 2.4}, {t: 'rocks', at: [22.6, 32], n: 5, r: 2.4}, {t: 'rocks', at: [15.6, 29.4], n: 3, r: 1.6}, {t: 'crater', at: [18, 23.6], n: 4}, {t: 'crater', at: [22, 24], n: 3}, {t: 'crater', at: [58.6, 23.6], n: 3}]},
  deploy: {zone: [25.6, 17.6, 9, 10.8], face: 'W'}, zones: {pass: [27.6, 23, 5], bridge: [47.6, 23.2, 4], town: [60, 22.6, 5.4]},
  allies: [{at: 0, nation: 'KR', name: '해병 중대', art: 'rok_marine', n: 14, from: [27, 31.4], to: [27, 31.4, 3], order: 'hold'},
    {at: 63, nation: 'US', name: '미 제25사단', units: {rifle: 14, mg: 2}, from: [79, 22.6], to: 'pass', greet: {native: 'Water?', ko: '물 좀 드릴까요?'}},
    {when: {obj: 'hold'}, nation: 'US', name: '미 제25사단 전차', units: {rifle: 10, tank: 2}, veh: 'm4a3e8', from: [79, 22.4], to: 'town', order: 'charge'}],
  waves: [
    {pre: true, at: 5.6, from: [9.4, 23.8], to: 'pass', units: NK(30, 10), order: 'charge', mods: EARLY, say: '고개 아래 그림자가 한꺼번에 일어섭니다. 옵니다!'},
    {hold: true, from: [11.6, 22.2], to: 'pass', units: {nk_mg: 4, nk_rifle: 16, nk_officer: 1}, mods: POST, counter: 60, name: '논둑 기관총'},
    {at: 12, from: [-1, 24], to: 'pass', units: NK(26, 6, {mg: 2, mortar: 1}), order: 'siege', stand: 160, wait: 20, mods: EARLY},
    {at: 31, from: [30, -1], to: 'pass', units: NK(22, 14), order: 'charge', mods: EARLY, banner: '서북산 능선에 적', sub: '오른쪽 산길을 막으세요', say: '능선 위로 그림자가 넘어옵니다! 오른쪽 위입니다!'},
    {at: 40, from: [0, 39.8], to: 'town', via: [40, 41.2], units: NK(18, 8), order: 'flank', mods: MASS, pull: false, say: '남쪽 산등성이로 긴 줄이 소리 없이 지나갑니다. 읍내 쪽입니다!'},
    {at: 56, from: [-1, 24], to: 'pass', units: NK(30, 12), order: 'charge', mods: MASS},
    {at: 76, from: [1, 39.8], to: 'pass', units: NK(18, 14), order: 'charge', mods: MASS, who: '해병', say: '왼쪽 비탈에도 붙었습니다! 해병이 맞고 있습니다!'},
    {at: 82, from: [-1, 23.6], to: 'pass', units: NK(26, 8), order: 'charge', mods: LATE},
    {hold: true, at: 88, from: [46, 23], to: 'bridge', mods: MASS, units: {nk_mg: 2, nk_rifle: 15, nk_smg: 6, nk_officer: 1}, counter: 250, name: '돌다리'},
    {hold: true, at: 88, from: [60, 21.6], to: 'town', units: {nk_mg: 3, nk_rifle: 13, nk_smg: 6}, mods: POST, counter: 170, name: '읍내'},
    {when: {obj: 'hold', down: 8, left: 14}, from: [61.6, 0], to: 'town', units: NK(20, 10), order: 'charge', mods: LATE, say: '읍내 북쪽 길에서 더 나옵니다!'},
    // 안개 속의 세 무리
    {when: {obj: 'town'}, delay: 1, from: [50.6, 3], to: 'town', units: NK(26, 10), order: 'charge', mods: MASS, say: '안개 속에서 발소리가 납니다. 북서쪽입니다!'},
    {when: {obj: 'town'}, delay: 14, from: [47.4, 45], to: 'town', units: NK(24, 10), order: 'charge', mods: LATE, say: '이번엔 남쪽 논입니다! 바로 앞까지 와야 보입니다!'},
    {when: {obj: 'town'}, delay: 28, from: [52, 3], to: 'town', units: NK(22, 10), order: 'charge', mods: LATE}],
  radio: [{at: 90, who: '하비', text: '조금 아껴 둡시다. 밤은 깁니다.'}, {when: {obj: 'town'}, who: '하비', text: '해가 지면 또 올라올 겁니다.'}],
  events: [{at: .8, do: 'flare', to: [17, 23.6, 5], time: 22, r: 380, who: '관측병', say: '조명탄 올라갑니다. 켜지면 엎드리고, 꺼지면 움직이십시오.'}, {at: 30, do: 'flare', to: [29, 14, 5], time: 20, r: 340}, {at: 55, do: 'flare', to: [18, 24, 5], time: 22, r: 380}, {at: 80, do: 'flare', to: [21, 27, 5], time: 22, r: 380},
    {at: 57, do: 'boom', to: [54.2, 11.8, 1], n: 2, dmg: 900}, {at: 58, do: 'boom', to: [67.6, 11.4, 1], n: 2, dmg: 900},
    {when: {obj: 'hold'}, do: 'order', wave: [0, 1, 2, 3, 5, 6, 7], order: 'retreat', to: [-3, 24], leave: true}, {when: {obj: 'hold'}, do: 'light', set: 'dusk', time: 9, banner: '이튿날, 해 질 무렵', sub: '전차와 함께 함안으로 내려가세요', who: '하비', say: '산길은 저희가 맡겠습니다.'}, {when: {obj: 'hold'}, delay: 6, do: 'boom', to: [54, 34, 1], n: 2, dmg: 900, who: '가람', say: '미군 전차가 동쪽 길로 들어갑니다. 양쪽에서 조인답니다!'}, {when: {obj: 'hold'}, delay: 13, do: 'boom', to: [68.4, 34.8, 1], n: 2, dmg: 900},
    {when: {obj: 'town'}, do: 'light', set: 'dawn', time: 8, banner: '다음 날 아침, 안개', sub: '되찾은 읍내를 지키세요'}, {when: {obj: 'town'}, do: 'weather', set: 'fog', time: 7}, {when: {obj: 'town'}, delay: 34, do: 'light', set: 'day', time: 10}, {when: {obj: 'town'}, delay: 34, do: 'weather', set: null, time: 10, who: '노먼', say: '수통은 두고 갈게요. 반쯤 남았어요.'}],
  objectives: [{id: 'hold', type: 'hold', zone: 'pass', time: 96, text: '아침까지 고개를 지키세요'}, {id: 'town', type: 'capture', zone: 'town', time: 6, after: {obj: 'hold'}, text: '함안 읍내를 되찾으세요'}, {id: 'keep', type: 'hold', zone: 'town', time: 42, after: {obj: 'town'}, text: '안개 속에서 읍내 지키기'}] },
// ───────────────────────── 09 안강 ─────────────────────────
// 한 문장: 한 소대가 바위 뒤 기관총 앞에 엎드려 눈길을 붙드는 사이 나머지가 왼쪽 골로 기어올라 비학산 능선을 빼앗고, 쏟아지는 큰비 속에서 되받아치는 무리를 막는다.
{ id: 'g1-09', battle: 'angang', name: '비학산을 기어올라', mode: 'capture', time: 260, par: {alive: .5, best: .7}, light: 'day', weather: null, power: 1.44, botSkills: ['charge', 'barrage', 'aid', 'fortify'],
  map: {w: 58, h: 62, seed: 91, base: 'grass', season: 'summer', features: [
    // 비탈 세 단: 아래 자락, 바위 언덕, 능선
    {t: 'hill', poly: [[-3, 45], [8, 43], [20, 45.4], [31, 43.6], [44, 45.6], [61, 43], [61, -3], [-3, -3]], lv: 1}, {t: 'hill', poly: [[-3, 24], [5, 25], [13.4, 28.6], [19, 34.6], [29, 32.4], [40, 34.4], [48, 31], [61, 30], [61, -3], [-3, -3]], lv: 2, steep: true}, {t: 'hill', poly: [[7, 5], [18, 3], [32, 4.4], [46, 2.6], [53, 7], [51, 15.6], [42, 19.6], [31, 18.6], [21, 20.4], [12, 17.4]], lv: 3, steep: true},
    // 길: 정면 길, 왼쪽 골, 오른쪽 등성이
    {t: 'path', pts: [[29, 47], [30.4, 41], [28.4, 36], [29.6, 30], [28, 24], [29.4, 19], [29, 13]], w: 2.6}, {t: 'path', pts: [[18, 49], [11, 44], [7.4, 37], [8, 30], [11.6, 24.6], [14.6, 20], [18.6, 15.6], [23, 12.6]], w: 2.4}, {t: 'path', pts: [[43, 47], [46.6, 40], [45, 33], [47, 26], [43.6, 19.6], [39, 13.6]], w: 2}, {t: 'path', pts: [[29, 12], [28.4, 5], [30, -3]], w: 2.2}, {t: 'path', pts: [[23, 9.6], [12, 7], [4, 2], [2, -3]], w: 1.8}, {t: 'path', pts: [[37, 9.6], [48, 6], [55, 1], [56, -3]], w: 1.8},
    {t: 'road', pts: [[-3, 57.6], [12, 56.4], [28, 57.8], [44, 56.4], [61, 57.4]], w: 2.2}, {t: 'stream', pts: [[-3, 53], [10, 54], [22, 52.6], [34, 53.8], [46, 52.4], [61, 53.6]], w: 1.5}, {t: 'path', pts: [[28, 57.4], [28.6, 52], [29, 47]], w: 1.6},
    {t: 'paddy', poly: [[30, 59.4], [48, 58.4], [48, 63], [30, 63]], ang: .02},
    // 북한군 진지: 바위 뒤 기관총, 오른쪽 등성이, 능선 참호
    {t: 'trench', pts: [[23, 31], [26.4, 29.4], [30, 30], [34, 29.2]], w: 1}, {t: 'sandbag', pts: [[24.4, 32], [27, 31.4]]}, {t: 'sandbag', pts: [[31.4, 31.4], [34, 31.8]]}, {t: 'prop', id: 'rock_big_a', at: [28.6, 32.8]}, {t: 'prop', id: 'rock_big_b', at: [22.4, 33]}, {t: 'prop', id: 'rock_big_a', at: [35.6, 33.4]}, {t: 'sandbag', pts: [[45, 27.6], [48, 27.2]]}, {t: 'prop', id: 'rock_big_b', at: [49.6, 28.4]},
    {t: 'trench', pts: [[18.6, 14.6], [23, 15.8], [28, 15], [33, 16], [38, 14.8], [42, 15.6]], w: 1.1}, {t: 'sandbag', pts: [[25, 17], [27.4, 16.8]]}, {t: 'sandbag', pts: [[31, 16.8], [33.6, 17.4]]}, {t: 'explosive', id: 'ammo', at: [33.4, 27.6]}, {t: 'explosive', id: 'ammo', at: [36, 12.4]}, {t: 'explosive', id: 'drum', at: [24.4, 27.4]},
    // 자락: 우리가 몸을 숨길 바위와 구덩이
    {t: 'rocks', at: [24, 40], n: 5, r: 2.6}, {t: 'rocks', at: [34.6, 40.4], n: 5, r: 2.6}, {t: 'rocks', at: [15, 39], n: 4, r: 2.4}, {t: 'rocks', at: [40, 38], n: 4, r: 2.2}, {t: 'rocks', at: [12.6, 31], n: 4, r: 1.8}, {t: 'rocks', at: [40, 25], n: 5, r: 3}, {t: 'rocks', at: [20, 24], n: 5, r: 2.6}, {t: 'crater', at: [29, 38], n: 4}, {t: 'crater', at: [26, 44], n: 3}, {t: 'crater', at: [36, 44], n: 3}, {t: 'crater', at: [30, 21], n: 3},
    {t: 'village', at: [8, 59], n: 4, kind: 'choga'}, {t: 'building', id: 'giwa_a', at: [52, 59.4]}, {t: 'prop', id: 'zelkova', at: [21, 55]}, {t: 'camp', at: [36, 57], n: 2, med: 1}, {t: 'vehicle', veh: 'gun105', at: [19, 59.6], ang: -90}, {t: 'vehicle', veh: 'gun105', at: [24, 60], ang: -90},
    {t: 'forest', poly: [[-2, 27], [4.6, 29], [4, 42], [-2, 42]], kind: 'pine', density: .55}, {t: 'forest', poly: [[51, 32], [60, 31], [60, 43], [51, 41]], kind: 'pine', density: .55}, {t: 'forest', poly: [[-2, 5], [5, 8], [9, 19], [-2, 20]], kind: 'pine', density: .5}, {t: 'forest', poly: [[53, 12], [60, 10], [60, 27], [52, 24]], kind: 'pine', density: .5}, {t: 'trees', at: [17, 28], n: 4, r: 2}, {t: 'trees', at: [40, 29], n: 4, r: 2.4}, {t: 'trees', at: [22, 42], n: 4, r: 2.4}, {t: 'trees', at: [50, 46], n: 5, r: 3}]},
  deploy: {zone: [18, 45.4, 22, 8], face: 'N'}, zones: {ridge: [29, 12.6, 5.2], nest: [28.6, 30, 4], gully: [9.6, 27, 4]},
  waves: [
    {hold: true, from: [28.6, 29.4], to: 'nest', units: {nk_mg: 4, nk_rifle: 22, nk_officer: 1}, mods: POST, counter: 110, name: '바위 뒤 기관총'},
    {hold: true, from: [46.6, 26], to: 'nest', units: {nk_mg: 2, nk_rifle: 12}, mods: POST, counter: 70, name: '등성이 기관총'},
    {hold: true, from: [29.4, 13.6], to: 'ridge', units: {nk_mg: 3, nk_rifle: 24, nk_smg: 6, nk_officer: 1}, mods: MASS, counter: 120, name: '능선 참호'},
    {at: 6, from: [29.6, 26], to: [29, 47, 4], units: NK(30, 12), order: 'charge', mods: EARLY, say: '비탈에서 내려옵니다! 우리가 붙기 전에 먼저 치려는 겁니다!'},
    {at: 30, from: [44, 22], to: [32, 44, 4], units: NK(24, 10), order: 'charge', mods: MASS},
    {at: 58, from: [28.6, 21], to: 'nest', units: NK(26, 10), order: 'charge', mods: MASS},
    {at: 84, from: [5, 3], to: 'gully', units: NK(22, 12), order: 'charge', mods: MASS, banner: '왼쪽 골에 적', sub: '기어오르는 길을 막으러 내려옵니다', say: '왼쪽 골로 내려옵니다! 우리 길을 알아챘습니다!'},
    {hold: true, when: {obj: 'cap'}, delay: 1, from: [30, 1.6], to: [30, 2.4, 3], units: {nk_mg: 5, nk_rifle: 10}, mods: POST, counter: 1, face: 90, name: '북쪽 비탈 기관총'},
    {when: {obj: 'cap'}, delay: 6, from: [27, 1], to: 'ridge', units: NK(28, 12), order: 'charge', mods: LATE, say: '북쪽 비탈입니다! 능선을 도로 빼앗으러 올라옵니다!', banner: '되받아치는 적', sub: '쫓아 내려가지 말고 버티세요'},
    {when: {obj: 'cap'}, delay: 18, from: [8, 3], to: 'ridge', units: NK(22, 10), order: 'charge', mods: LATE, say: '왼쪽 등성이로도 올라옵니다! 비 때문에 코앞에서야 보입니다!'},
    {when: {obj: 'cap'}, delay: 32, from: [50, 3], to: 'ridge', units: NK(28, 12), order: 'charge', mods: LATE, say: '이번엔 오른쪽입니다! 탄창 아끼지 마십시오!'}],
  allies: [{when: {obj: 'cap'}, delay: 12, nation: 'US', name: '미 제21연대', units: {rifle: 16, mg: 2}, from: [28.6, 33], to: [29, 18, 4], greet: {native: 'Is this seat taken?', ko: '옆자리 비었습니까? 저희가 왔습니다.'}}],
  radio: [{when: {obj: 'cap'}, delay: 26, who: '칼', text: '비가 그치면 비행기가 뜹니다.'}, {when: {obj: 'cap'}, who: '누리', text: '능선입니다! 저 아래가 안강 들판, 그 뒤가 경주입니다.'}],
  events: [{at: 1.4, do: 'look', to: [29, 15, 4], time: 3}, {when: {obj: 'cap'}, delay: 40, do: 'air', kind: 'strike', to: [29, 5, 4], who: '칼', say: '구름이 열렸습니다. 고개 숙이세요, 비행기입니다!'}],
  turns: [{when: {obj: 'cap'}, weather: 'rain', light: 'dusk', sec: 10}],
  objectives: [{id: 'cap', type: 'capture', zone: 'ridge', time: 7, text: '비학산 능선을 빼앗으세요'}, {id: 'keep', type: 'hold', zone: 'ridge', time: 74, after: {obj: 'cap'}, text: '능선을 지켜 내세요'}, {id: 'mg', type: 'destroy', unit: 'nk_mg', count: 8, optional: true, text: '기관총 여덟 자리 잠재우기'}] },
// ───────────────────────── 11 장사 ─────────────────────────
// 한 문장: 태풍 파도 속 모래톱에 얹힌 배에서 소나무에 맨 밧줄을 잡고 뭍에 오른 학생들이 200고지를 빼앗고 해안 국도를 끊고, 되돌아온 적을 막아 내다 밧줄을 던지는 배로 돌아간다.
{ id: 'g1-11', battle: 'jangsa', name: '모래톱의 밧줄', mode: 'capture', time: 262, par: {alive: .5, obj: 'cut'}, light: 'night', weather: 'rain', wind: [-24, 6], nightVision: 215, power: 1.08, crowd: 1.1, refill: false, plane: 'f51',
  map: {w: 74, h: 54, seed: 113, base: 'grass', season: 'autumn', features: [
    // 동쪽이 바다. 모래톱에 얹힌 배에서 뭍까지 얕은 파도 구간이 하나 있다
    {t: 'area', kind: 'beach', poly: [[41.6, -3], [41, 10], [40.2, 20], [40, 30], [40.6, 40], [41.6, 57], [55, 57], [53, 40], [52.4, 30], [53, 20], [55, -3]]}, {t: 'sea', poly: [[52.8, -3], [51.8, 10], [50.8, 20], [50.2, 30], [50.8, 40], [52.4, 57], [78, 57], [78, -3]]}, {t: 'ford', a: [48.8, 29], b: [60.4, 29], w: 7.4},
    {t: 'bridge', id: 'munsan', kind: 'deck', style: 'navy', bow: 'a', a: [57.6, 31], b: [68.6, 31], w: 4.6}, {t: 'prop', id: 'ship_house_b', at: [65, 30.4]}, {t: 'prop', id: 'ship_mast', at: [61.8, 30.2]}, {t: 'prop', id: 'ship_mg', at: [58.8, 29.8]}, {t: 'prop', id: 'lifeboat', at: [63, 32.8]}, {t: 'prop', id: 'rope_coil', at: [58.6, 32.4]}, {t: 'prop', id: 'crate', at: [61, 32.6]},
    // 바닷가 바로 뒤가 200고지
    {t: 'hill', poly: [[27, 13], [31.4, 18], [32.4, 26], [31.8, 34], [28, 39.4], [17, 40.6], [6, 40], [-3, 41], [-3, 9], [8, 8], [19, 9]], lv: 1}, {t: 'hill', poly: [[23.6, 17], [27.8, 21.6], [28.6, 27.4], [27, 33.6], [20, 36.2], [9, 35.6], [5, 27.6], [8, 17.6], [16, 14.4]], lv: 2}, {t: 'hill', poly: [[19.6, 21.4], [24.6, 23.4], [25.4, 28.4], [22, 32], [15, 31.4], [12.6, 26.6], [14.6, 22.4]], lv: 3},
    // 남북으로 뻗은 해안 국도(위쪽이 영덕, 아래쪽이 포항). 개울 위 다리가 끊을 자리다
    {t: 'river', pts: [[-3, 46.4], [10, 46], [22, 44.8], [35.4, 44.6], [44, 44.2], [51.6, 44]], w: 2.2}, {t: 'ford', a: [46.7, 41.8], b: [46.7, 46.6], w: 2.6}, {t: 'ford', a: [24.8, 42.4], b: [24.8, 47.4], w: 2.6}, {t: 'prop', id: 'rock_a', at: [45.9, 44.2]}, {t: 'prop', id: 'rock_b', at: [47.5, 44.2]}, {t: 'prop', id: 'rock_a', at: [24, 44.8]}, {t: 'prop', id: 'rock_b', at: [25.6, 44.8]},
    {t: 'road', pts: [[37, -3], [36.4, 10], [35.4, 20], [35.6, 30], [36.4, 39], [36, 47], [36.6, 57]], w: 2.6}, {t: 'bridge', id: 'coast', a: [36.3, 42.4], b: [36.1, 47], w: 3.8, kind: 'stone'},
    {t: 'path', pts: [[35.6, 28.4], [31.6, 29], [28.4, 26.6], [25, 27.4], [21.6, 27]], w: 1.6}, {t: 'path', pts: [[36, 35], [30, 33.6], [26.4, 32], [23, 30.4]], w: 1.3}, {t: 'path', pts: [[36, 13], [29, 15.6], [25, 19.4], [22, 23]], w: 1.3}, {t: 'path', pts: [[-3, 24], [6, 25], [13, 26]], w: 1.4}, {t: 'path', pts: [[36.4, 29], [42, 29.4], [48.8, 29]], w: 1.6},
    // 해변의 적 진지와 언덕 위 참호
    {t: 'trench', pts: [[26.6, 21.8], [27.2, 25.4]], w: 1.05}, {t: 'trench', pts: [[27, 28.6], [26.2, 32]], w: 1.05}, {t: 'sandbag', pts: [[38.6, 23.4], [38.8, 26]]}, {t: 'sandbag', pts: [[38.8, 31], [38.6, 33.6]]}, {t: 'sandbag', pts: [[32.6, 25.6], [32.8, 27.4]]}, {t: 'wire', pts: [[42.8, 18.6], [42.4, 26.4]]}, {t: 'wire', pts: [[42.4, 32], [43, 39.4]]},
    {t: 'prop', id: 'pine_a', at: [46.8, 27.2]}, {t: 'rope', a: [58.4, 29.6], b: [46.8, 27.6]}, {t: 'prop', id: 'pine_stump', at: [45.6, 33.4]}, {t: 'prop', id: 'boat', at: [47.4, 17.4]}, {t: 'prop', id: 'boat_b', at: [48.6, 20.6]}, {t: 'prop', id: 'boat_broken', at: [47.6, 38.8]}, {t: 'prop', id: 'driftwood', at: [48.4, 24.2]}, {t: 'prop', id: 'driftwood', at: [47.8, 35]}, {t: 'prop', id: 'crate', at: [47.2, 31.8]}, {t: 'prop', id: 'crate_b', at: [48, 32.4]},
    {t: 'explosive', id: 'ammo', at: [34, 24.4]}, {t: 'explosive', id: 'fuel', at: [37.8, 36.6]}, {t: 'explosive', id: 'drum', at: [34.2, 39.4]}, {t: 'crater', at: [44.6, 28], n: 4}, {t: 'crater', at: [37.6, 31], n: 2}, {t: 'crater', at: [24, 25.4], n: 4},
    {t: 'building', id: 'choga_a', at: [40.8, 12.4]}, {t: 'building', id: 'choga_c', at: [44, 9.4]}, {t: 'building', id: 'choga_b', at: [40.6, 6]}, {t: 'building', id: 'choga_ruin', at: [31, 41.6], flip: true}, {t: 'building', id: 'choga_a', at: [41, 49.4]}, {t: 'building', id: 'choga_c', at: [31, 50.6]}, {t: 'building', id: 'giwa_a', at: [31.4, 5.6]}, {t: 'prop', id: 'jars', at: [43, 13]}, {t: 'prop', id: 'straw', at: [33.4, 49]}, {t: 'paddy', poly: [[18, 48.4], [28.4, 48], [28.6, 55], [18, 55]], ang: .05}, {t: 'paddy', poly: [[20, 1], [28, .6], [28.4, 6], [20, 6.6]], ang: -.05},
    {t: 'poles', pts: [[33.8, 1], [33.4, 12], [33.2, 21]], gap: 190}, {t: 'poles', pts: [[33.8, 32], [34.2, 41]], gap: 180}, {t: 'forest', poly: [[38.6, 14.6], [41.2, 15], [40.6, 21.6], [38.6, 21.6]], kind: 'pine', density: .6}, {t: 'forest', poly: [[38.8, 36.4], [41, 36], [41.4, 42], [39, 42]], kind: 'pine', density: .6}, {t: 'forest', poly: [[-2, 9], [8, 9], [8, 20], [-2, 22]], kind: 'pine', density: .55}, {t: 'forest', poly: [[-2, 29], [6, 30], [10, 38], [-2, 40]], kind: 'pine', density: .55}, {t: 'trees', at: [17, 17.6], n: 6, r: 2.8}, {t: 'trees', at: [23, 38], n: 5, r: 2.4}, {t: 'rocks', at: [29.6, 31.4], n: 4, r: 1.8}, {t: 'rocks', at: [30, 21.6], n: 4, r: 1.8}, {t: 'rocks', at: [49.4, 41], n: 4, r: 2}]},
  deploy: {zone: [44, 21.6, 6.4, 15], face: 'W'}, zones: {hill: [21.4, 27, 4.8], road: [36.2, 30.4, 5.6], bridge: [36.6, 40.4, 2.8], rope: [48.4, 29, 3.4], beach: [45.6, 29, 5]},
  allies: [{at: 0, pre: true, nation: 'KR', name: '문산호', art: 'rok_sailor', units: {rifle: 5, mg: 1}, from: [59.6, 31], to: [59.6, 31, 2.4], order: 'hold'}],
  waves: [
    {hold: true, from: [37.4, 28.4], to: 'beach', units: {nk_mg: 3, nk_rifle: 16, nk_officer: 1}, mods: POST, counter: 110, face: 0, name: '해변 기관총'},
    {hold: true, from: [22.6, 27], to: 'hill', units: {nk_mg: 2, nk_rifle: 22, nk_smg: 8, nk_officer: 1}, mods: POST, counter: 150, face: 0, name: '200고지'},
    {at: 7, from: [30.6, 24], to: 'beach', units: NK(26, 10), order: 'charge', mods: EARLY, say: '언덕에서 뛰어 내려옵니다! 물에서 나오는 대로 줄을 세워!'},
    {at: 27, from: [38.4, 9], to: 'beach', units: NK(24, 12), order: 'charge', mods: EARLY, banner: '해변 북쪽에 적', sub: '밧줄 자리를 내주지 마세요', say: '북쪽 해변입니다! 소나무 쪽으로 옵니다!'},
    {at: 50, from: [36.4, 56], to: [36.4, 46.6, 3], units: {nk_truck: 3}, order: 'advance', escort: false},
    {at: 56, from: [36.2, 50], to: 'road', units: NK(28, 9, {mg: 1}), order: 'charge', mods: MASS, say: '트럭에서 뛰어내립니다. 국도로 올라옵니다!'},
    {when: {obj: 'hill'}, delay: 1, from: [6, 25], to: 'hill', units: NK(20, 9), order: 'charge', mods: LATE, say: '언덕 뒤쪽 숲에서 올라옵니다! 뒤를 보세요!'},
    {when: {obj: 'hill'}, delay: 9, from: [36.4, 50], to: 'road', units: NK(32, 12), order: 'charge', mods: LATE, banner: '전선에서 되돌아온 적', sub: '남쪽 국도를 막으세요', say: '남쪽 전선에 있던 부대가 이리로 돌아옵니다!'},
    {when: {obj: 'hill'}, delay: 27, from: [37, 10], to: 'road', units: NK(26, 10), order: 'charge', mods: LATE, banner: '영덕 쪽에서도 적', sub: '국도 북쪽을 막으세요', say: '이번엔 북쪽, 영덕 길입니다!'},
    {when: {obj: 'hill'}, delay: 47, from: [36.4, 50], to: 'road', units: NK(26, 10), order: 'charge', mods: LATE},
    {when: {obj: 'hold'}, from: [36.6, 50], to: 'rope', units: NK(30, 14), order: 'charge', mods: LATE},
    {when: {obj: 'hold'}, delay: 18, from: [41, 14], to: 'rope', units: NK(28, 12), order: 'charge', mods: LATE, say: '해변 양쪽 끝에서 옵니다. 밧줄 자리를 끊으려 합니다!'}],
  boss: {unit: 't34', n: 2, when: {obj: 'hill'}, delay: 18, from: [36.4, 56], to: 'road', name: 'T-34 전차', escort: {nk_rifle: 12}, order: 'advance', who: '돌마루', say: '전차까지 옵니다! 다리를 건너게 두면 안 됩니다!'},
  movers: [{id: 'jochiwon', art: 'lst', when: {obj: 'hold'}, path: [[84, 20], [70, 22.4], [61.6, 24.6]], speed: 70, stop: 200, who: '선원', say: '조치원호다! 밧줄 던진다! 줄부터 잡아!'}],
  convoy: [{when: {obj: 'hold'}, delay: 1, units: [{civ: 'student', n: 6}, {civ: 'nurse', n: 1}], path: [[44.6, 27.8], [48, 28], [54, 27.6], [57.4, 26.6]], need: 6, label: '배에 오른 학생들', who: '달빛', say: '다친 친구들부터 줄을 잡게 해 주세요!'}],
  radio: [{at: 20, who: '달빛', text: '밧줄 놓치지 마! 파도 올 때는 멈추고, 빠질 때 뛰어!'}, {when: {obj: 'hill', t: 1}, banner: '200고지', text: '해안 국도가 한눈에 보입니다', kind: 'good'}, {at: 128, who: '달빛', text: '남은 건빵은 한 사람에 세 알씩입니다. 아껴 드세요.'}],
  events: [{at: 1, do: 'look', to: [59, 29.4, 3], time: 2.6}, {at: 3, do: 'shell', to: [46, 25, 4], n: 4, gap: .8, dmg: 24}, {at: 16, do: 'flare', to: [38, 28, 3], time: 24, r: 330}, {at: 34, do: 'shell', to: [45, 33, 4], n: 5, gap: .7, dmg: 26},
    {when: {zone: 'bridge', n: 5, t: 20}, do: 'break', id: 'coast', who: '돌마루', say: '폭약 다 달았어요. 엎드려요! …끊었습니다!'}, {when: {obj: 'hill'}, delay: 16, do: 'shell', to: [36.4, 46, 4], n: 7, gap: .7, side: 'ours', big: true, dmg: 90, who: '바다 위 군함', say: '남쪽 국도에 포를 쏘겠습니다. 다리에서 떨어지십시오!'},
    {when: {obj: 'hill'}, delay: 48, do: 'shell', to: [36.4, 48, 5], n: 6, gap: .8, side: 'ours', big: true, dmg: 90}, {when: {obj: 'hold'}, delay: 5, do: 'smoke', to: [40, 30, 6], n: 7, time: 34, who: '나빌레', say: '연막 깔았습니다. 밧줄까지 곧장 뛰세요!'}],
  turns: [{at: 58, light: 'dawn', sec: 18}, {when: {obj: 'hill'}, light: 'day', sec: 16}, {when: {obj: 'hold'}, light: 'dusk', sec: 14, banner: '조치원호', sub: '밧줄을 잡고 배로 돌아가세요'}],
  objectives: [{id: 'hill', type: 'capture', zone: 'hill', time: 6, text: '200고지를 빼앗으세요'}, {id: 'hold', type: 'hold', zone: 'road', time: 70, after: {obj: 'hill'}, text: '해안 국도를 막아 버티세요'}, {id: 'ship', type: 'reach', zone: 'rope', count: 26, exit: [57, 27], after: {obj: 'hold'}, text: '밧줄을 잡고 배로 가세요'}, {id: 'cut', type: 'reach', zone: 'bridge', count: 5, optional: true, text: '남쪽 다리에 폭약 달기'}, {id: 'friends', type: 'escort', count: 6, optional: true, after: {obj: 'hold'}, text: '다친 친구들 먼저 배로'}] },
];
// 판마다 적의 매서움(공격에만 곱한다. 체력은 그대로라 화면에 보이는 사람 수가 변하지 않는다). art/g1d_a/balance.md 의 표로 맞춘 값이다.
const SHARP = {strait: 3, hangang: 1.35, daejeon: 1.34, haman: 1.35, dabudong: .72, pohang: 1.3, angang: .77, jangsa: .95};
for (const s of STAGES_A) for (const q of s.waves) { const m = q.mods || {}; q.mods = {...m, dmg: +((m.dmg ?? 1) * (SHARP[s.battle] ?? 1)).toFixed(3)}; }
