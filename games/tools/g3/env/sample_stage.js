// 새 무대의 본보기(가을 산골 길목). 이 파일을 g3/js/world/<새이름>.js 로 복사하고, 아래 두 import 의 '../../../g3/js/world/' 를 './' 로 바꾼 뒤 env.js 의 STAGES 에 한 줄을 더한다.
//   바로 보기: node tools/g3/env/dry.mjs --file tools/g3/env/sample_stage.js '{"time":"day"}'
import { palette, timeOf } from '../../../g3/js/world/looks.js';
import * as D from '../../../g3/js/world/kit_g3env_d.js';
export const PACKS = ['core', 'tree', 'house'];                 // 쓰는 부품 꾸러미만. 때나 곳마다 다르면 (variant)=>[...] 로
export async function build(kit, v) {
  const season = v.season || 'autumn', time = timeOf(v.time), weather = v.weather || (season === 'winter' ? 'snow' : 'clear');
  // 1. 색: 땅·풀·먼 산의 바탕색만 정하면 때와 날씨에 맞는 하늘·빛·안개·그늘은 palette 가 만든다(밤은 푸른 보랏빛)
  const palOf = palette({ season, ground: { rock0: '#5b4f68', rock1: '#94859a' }, hills: { peak: [9, 6, 3.6], rot: .3 } }), pal = palOf(time, weather);
  const s = kit.stage({ id: 'sample', bounds: { x0: -24, x1: 24, z0: -30, z1: 32 }, area: [-76, -96, 76, 64], seed: v.seed || 5, pal });
  const { N, R } = s, sm = D.sm;
  // 2. 높이: 싸움터 안은 0.6 m 안, 바깥은 벽처럼 올린다. outDist = 싸움터 밖으로 나간 거리
  s.height((x, z) => { const o = s.outDist(x, z); return (N.fbm(x * .05, z * .05, 3) - .5) * .7 + Math.pow(Math.max(0, o - 5) / 16, 1.3) * 8 * (.5 + N.fbm(x * .04 + 5, z * .04, 3)) * (1 - .8 * sm(16, 5, Math.abs(x - 2)) * sm(-20, -34, z)) });
  // 3. 물감: grass light dark ao snow wet burn road. path = 길, dab = 붓 한 번, scatter = 여러 번
  const road = [[2, -80], [1, -40], [0, -20], [2, 2], [0, 22], [1, 60]];
  s.scatter('grass', 40, { r: [3, 8], k: [.4, .9], soft: .8 }); s.path('grass', road, 7, { sub: true, k: 1, soft: .7, rough: .6 }); s.dab('grass', 0, 2, 14, 18, { sub: true, k: .8, soft: .8, rough: .6 });
  s.path('light', road, 3.4, { k: .5, soft: .8 }); s.scatter('dark', 10, { r: [2, 5], k: [.2, .5], soft: .9 }); s.track('wheels', road, 2.4, { a: .7 });
  if (season === 'winter') s.dab('snow', 0, 0, 160, 160, { k: 1, soft: .05, rough: .3 });
  // 4. 물건: 화면에 크게 보이는 자리는 앞쪽(z −30…−14)과 양옆(|x| 15…30). block 은 막힘 반지름, line:false 는 테두리 없음
  for (const [n, x, z, yaw, k] of [['cliff_a', -33, -30, .5, .9], ['cliff_c', 34, -32, -.5, .85], ['cliff_b', -40, -6, 1.3, .7], ['cliff_low', 37, -4, -1.2, 1]]) s.place(n, x, z, { yaw, s: k, sink: 1, line: 'far' });
  s.place('choga0', -23, -21, { yaw: .7, block: 4 }); s.place('zelkova', 20, -18, { yaw: 1, block: .9, leaf: pal.leaf }); s.place('truck_open', 18, 4, { yaw: -2.4, block: 2.2 });
  D.many(s, 'sandbags_arc', [[-15.6, -4, .5, 1, 1.3], [16, -9, -.4, 1, 1.3]]); s.poles([[-30, 30], [-28, 8], [-26, -14], [-22, -44]]); s.woods(40, { kind: ['pine', 'round'], where: (x, z) => s.outDist(x, z) > 14 });
  // 5. 부서지는 것, 불, 연기, 깃발
  for (const [k, x, z] of [['crate', 15, 12], ['barrel', -15, 8], ['jar', -17, -12], ['tent', 16, -20], ['cart', -16, 18], ['fence', 21, 10]]) s.breakable(k, x, z, { yaw: x });
  s.fire(-18.5, -17, { w: .8, h: 1.2, glow: 5 }); s.smoke(26, -50, { w: 6, h: 30, n: 12 }); s.flag(-20, -25, { h: 5.4, col: '#e9e2d2', l: 2.3, w: 1.4 });
  // 6. 문 일곱과 시작 자리(이름과 좌표는 모든 무대가 같다. 3 m 까지만 옮긴다). |x| ≤ 13, −19 ≤ z ≤ 27 에는 막힘을 두지 않는다
  s.gate('n', 1.5, -28, 0, 6).gate('nw', -19, -26, .4, 5).gate('ne', 19, -26, -.4, 5).gate('w', -22.5, -4, 1.57, 5).gate('e', 22.5, -6, -1.57, 5).gate('sw', -21, 27, 2.4, 5).gate('se', 21, 27, -2.4, 5);
  s.spawn = { x: 0, z: 18 }; s.grass(360, { h: [.55, .95] });
  // 7. 굽기, 약속(길·자리·가리킬 곳·장면 단추), 때 바꾸기(env.turn)
  const env = s.finish();
  D.contract(s, env, { site: 'sample', spots: { house: [-19, -18] }, paths: { road }, anchors: { tree: [20, 6, -18] }, acts: {} }); D.turns2(s, env, palOf, time, weather); return env;
}
