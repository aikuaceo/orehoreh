# 게임 2 전장 만들기 (g2/js/world)

`env.js` 의 `buildEnv({THREE,id,variant,quality,renderer})` 가 `places/<장소>.js` 의 `build(k)` 를 부릅니다. `k` 는 `kit/kit.js` 의 `Kit` 하나이고, 장소 파일은 `k` 로 땅·집·풀·물·하늘을 놓고 마지막에 `k.finish()` 를 돌려줍니다. 새 장소는 파일 하나와 `env.js` 의 한 줄이면 됩니다.

좌표: 미터, +Y 위, 참매는 원점 근처에서 −Z 를 봅니다. 모형의 앞은 +Z(참매 쪽). `yaw` 는 + 가 왼쪽. 세로 화면이라 허리 보기(시야 54도)는 좌우 13도밖에 안 보입니다. **보여 주고 싶은 것은 가운데 ±13도 안에 위로 겹쳐 쌓으세요.**

## 1. 새 장소 차례 (이 차례를 지키세요)
```js
import { clamp, lerp, smooth } from '../kit/kit.js';
import { mood, hooks, flora, put, nestAt, gunNest, mistSet } from '../kit/kit_g2env_e.js';
import { breakables, plume, cullAlong, groundHit } from '../kit/kit_g2env_d.js';
import { settle } from '../kit/kit_g2env_f_spots.js';
export const defaults = { season: 'summer', time: 'day', weather: 'overcast', seed: 7 };
export async function build(k) {
  const { N, R } = k, v = k.v;                                   // N 잡음, R 난수(늘 같은 결과), v 변형{time,weather,season,seed,…}
  // ① 땅: 높이 함수 → 강·길·구덩이·참호 → 바닥 칠하기
  const f = k.land({ x: [-520, 520], z: [-720, 60], focus: [0, -60], cell: .36 });
  f.base((x, z) => 1.2 * N.fbm(x * .03, z * .03, 3) + 20 * smooth(120, 300, -z));
  k.waterY = null;                                               // 물이 있으면 높이(예 0)
  const road = f.road([[-60, -200], [0, -90], [10, -20]], { width: 5, layer: 1 });
  f.trench([[-20, -60], [0, -58], [20, -61]], { width: 1.1, depth: 1.2, layer: 1 }); f.crater(8, -40, 2.4, .8, { layer: 1 });
  f.each((q, x, z) => { f.paint(q, 1, clamp(N.fbm(x * .06, z * .06, 3))); f.tint[q] = N.fbm(x * .02, z * .02, 3); f.wet[q] = .3 });
  // ② 모형 묶음을 읽고 놓기
  await k.packs('mil', 'farm', 'nature', 'nest'); const X = breakables(k);
  k.place('choga_a', 14, -90, .3); put(k, [['bags_a', -4, -70, .1], ['cart_over', 6, -52, 1]]); gunNest(k, 'ridge_mg', 22, -110, { yaw: .1 });
  X.add('fuel', 'drums_a', -9, -64, .2, { kind: 'barrel', explosive: true });
  // ③ 길과 이름표
  k.path('left', [[-60, -160], [-20, -90], [-6, -30]]).path('mid', [[2, -170], [0, -24]]).path('right', [[50, -150], [8, -26]]).anchor('village', 14, undefined, -90); k.stand(-3, -72, Math.PI);
  // ④ 진지(눈앞)
  const ey = nestAt(k, {}); k.place('nest_bags', 0, 0, 0, { y: ey, batch: 'nest', contact: false, cover: false });
  // ⑤ 하늘과 빛 → 땅 → 물 → 풀나무 → 먼 산·연기·안개
  k.wind = { dir: [.9, .2], speed: 2.4 }; const m = await mood(k, { key: 'storm' });
  await k.ground(['meadow', 'soil', 'gravel', 'rock'], { eye: [0, 0], puddle: .05 });
  const P = await flora(k); P.woods([-300, -500, 300, -150], 9, () => .5); P.turf([-40, -120, 40, 6], 1.1, (x, z, y, l) => l === 0 ? .5 : 0); P.grow();
  k.far([{ r: 800, d: 420, h: 190, base: -8, f: .0021, col: [.022, .030, .026], col2: [.040, .046, .036], rows: 8 }], { n: 220, az: [-78, 78] });
  await plume(k, [{ x: -30, y: 4, z: -260, w: 9, W: 40, h: 100, lean: .4, dark: .85 }], { dir: m.sun }); mistSet(k, [[0, 0, -150, 150, 6, .5]], m.mist);
  // ⑥ 다듬고 끝내기
  cullAlong(k, [[0, ey, 0], [-8, ey + 5, 8]], { keep: 32, thin: .0003 });   // 어디서도 안 보이는 면 버리기(삼각형 30~50% 준다)
  await k.flush({ wet: .3 }); X.build(); settle(k); groundHit(k, [[-90, -240, 90, -110, .2]]);
  return k.finish({ player: { pos: [0, ey, 0], yaw: 0, pitch: -.05, yawRange: [-.66, .66], pitchRange: [-.42, .3] }, photo: { pos: [-6, ey + 4, 6], look: [0, 3, -100], fov: 46 }, grade: m.grade, ...hooks(k) });
}
```
그리고 `env.js` 의 목록에 `내장소: () => import('./places/내장소.js'),` 한 줄. 본보기로 좋은 파일: `places/soyang_river.js`(강·다리), `trench_hill.js`(고지 셋을 한 파일에), `seoul_street.js`(시가지), `strait_sea.js`(땅이 없는 곳).

## 2. 무엇이 들어 있나
- **땅** `field.js` `ground.js`: `f.base each rect road river crater trench flat contact paint`. 층 이름 네 개를 `k.ground([…])` 에 줍니다: `mud soil grass meadow forest gravel sand pebble rock burnt snow snowdirt asphalt cobble rubble ice`. 자갈·흙 경계는 높이로 섞이고, `f.wet` 이 젖음, `f.tint` 가 넓은 얼룩, `f.burn` 이 그을음입니다. 가파른 곳은 `kit_g2env_e.js` 의 `steepGround(k)` 를 `k.ground` 뒤에.
- **모형 묶음** `k.packs(…)`: `mil`(모래주머니·상자·드럼·철조망·벙커·막사) `farm`(초가·기와집·담·달구지) `bridge`(나무다리·철교·끊어진 경간·철길) `nature`(바위·통나무·그루터기) `nest`(눈앞 진지) `city`(가게·벽돌집·콘크리트 집·전차·잔해) `capitol`(돔 건물). 이름은 `env.html?id=_show&pack=mil` 로 봅니다. `k.place(이름, x, z, yaw, {y,s,tint,sink,tilt,cover,solid,batch})` 가 모형에 적힌 엄폐 자리·기관총 자리·충돌까지 함께 놓습니다.
- **직접 그리기** `const g = k.G(); g.set('steel',[r,g,b]); g.box/beam/tube/quad/cyl; k.add(g)`. 겉면: `wood plank plankdk bark thatch tile clay plaster render brick brickold concrete peel stone granite fieldstone burlap canvas rust steel tin straw rock soil cobble paper sign glass brick2 whitew asphalt`.
- **하늘** `mood(k,{key})`: `day storm rain mist dawn dusk night nightrain snow cold nightsnow`. 돌려주는 `m.grade`(노출·대비·안개)를 `finish` 에 넘깁니다. 별과 달은 `kit_g2env_f.js` 의 `stars` `moon`.
- **물** `k.water({flow,amp,tile,deep,shallow,clarity})` 강과 잔잔한 바다. **너울 치는 바다** `sea.js`: `const S = await sea(k,{waves:[[길이,높이,방향]],hull})`, `S.at(x,z,t)` 물 높이.
- **풀나무** `flora(k)` → `P.put woods bushes turf nearBy grow`. 겨울 나무는 `vegF(k,'g2env_f_trees_w')`.
- **싸움터 흔적** `war.js`: `shellField`(포탄 자국 밭) `wireBelt`(철조망 띠와 뚫린 곳) `duckboards`(참호 바닥 널) `trenchMouth`(동굴 어귀) `logBunker`(내려앉는 통나무 덮개, 부서지는 물건) `litter`(부스러기) `bunkerNest`(벙커 총안 진지).
- **시간이 흐르는 밤→새벽** `timeline.js`: `k.finish({ setTime: dawnTime(k,{grade:m.grade,moon,stars,dir}) })`. 임무가 `env.setTime(0..1)` 을 부르면 하늘·빛·안개가 바뀝니다. 빛 세기는 엔진이 `env.onLight = o => …` 를 걸어 주면 함께 밝아집니다.
- **무게 줄이기** `lod.js`: `hollow(k,{from:80})` 먼 집 속 버리기, `weigh(k)` 무거운 모형 차례로 보기. `cullAlong` 은 `kit_g2env_d.js`(`thin` 을 .0005 보다 크게 하면 가는 띠가 빠져 먼 건물에 하얀 틈이 생긴다. 그때는 안쪽에 막는 벽 상자를 넣는다: `seoul_street.js` 의 돔 건물).

## 3. 눈앞 진지
`nestAt(k)` 가 땅을 고르고 눈높이 `ey` 를 줍니다. `nest_bags`(왼쪽이 높은 모래주머니) `nest_low`(낮음) `nest_trench`(참호 턱) `nest_rock` `nest_log` `nest_window`(부서진 창). 원점이 눈입니다. 겹겹 주머니는 `bl/simbag.py` 의 `Pile` 이 아래 주머니 윗면을 따라 스스로 내려앉힙니다. 화면 아래 1/4~1/3 만 차지하게 두세요.

## 4. 빨리 보기와 확인 (브라우저 줄을 안 서도 됩니다)
- 구도: `tools/g2/env/pk.sh <장소> '{"time":"dawn"}' '[{"n":"hip"},{"n":"R","yaw":-20},{"n":"z22","fov":22,"look":[0,3,-90]},{"n":"top","pos":[0,150,-20],"look":[0,0,-110],"fov":60,"dbg":1}]' 이름` → `art/g2env/pk/이름.jpg` (셈 1분, 함께 쓰는 줄 `test/calc` 에 저절로 섭니다. 기다림은 `CALC_WAIT` 초, 삼각형·자리·길 수도 나옴). `dbg:1` 이 길(점선)·엄폐(연두)·기관총(분홍)을 그립니다. 물·하늘·가파른 땅은 어림입니다.
- 진짜 그림: `HEAVY_WAIT=1500 tools/g2/env/v.sh 'id=<장소>&time=dawn' art/g2env/이름.jpg '[{"n":"hip","home":1},{"n":"z8","home":1,"fov":8,"look":[0,2,-90],"js":"e.setScope(1)"}]'`. 손으로 볼 때는 `env.html?id=<장소>&debug=1`(끌기 둘러보기, WASD/QE 날기, 휠 시야, B 자리와 충돌, P 진지로).
- 자리 점검: `tools/g2/env/names1.sh <장소>`(기본 변형, 20초·250MB. 30초나 400MB 를 넘으면 스스로 멈춤 → 그때는 `test/calc node tools/g2/env/g2env_f/names.mjs <장소> '<변형>'`)(길이 땅을 따르나, 엄폐가 무엇 뒤인가), `test/heavy node test/g2_places.mjs <장소>`(엔진 이름표와 지도).
- 한도: 그리기 90번, 삼각형 22만, 장소마다 따로 받는 것 6 MB, 모든 장소 합쳐 34 MB.

## 5. 재료 다시 굽기
`ph.py`(Poly Haven 받기) → `pack_ground.py` `pack_surf.py` `pack_sign.py` `sky.py` `water.py`(그림판), `bl/*.py`(모형 묶음, 모두 `test/heavy /opt/art/bin/python -I tools/g2/env/bl/<이름>.py`). 새 모형은 `bl/geo.py` 의 `G` 로 만들고 `save('묶음', [g, …])`. 그늘(AO)은 저장할 때 꼭짓점에 구워집니다. `bag_sim.py` 는 천 계산(오래 걸림)입니다.
