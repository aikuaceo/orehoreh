// 무인의 색 띠 두 줄(공용 표의 빈 두 칸)과 별명. createCore 가 표를 굽기 전에 불려야 해서 fx/index.js 맨 위에서 부른다. 옛 검객이면 아무것도 하지 않는다.
import { RAMPS, ROW } from '../core.js';
import { KIT } from '../../data/kit.js';
if (KIT.fx === 'muin' && !RAMPS.kick) {
  // 그림의 불꽃: 흰 속 → 얼음 파랑 → 파랑 → 짙은 남
  RAMPS.kick = [[0, '#ffffff', 2.1], [.22, '#e6f6ff', 1.45], [.46, '#96d2ff', 1.12], [.74, '#3f86e2', 1], [1, '#13285a', .9]];
  // 청룡: 흰 속 → 옥빛 → 청록 → 깊은 물빛
  RAMPS.dragon = [[0, '#fffff2', 2.2], [.2, '#d4fff0', 1.5], [.46, '#46e2c2', 1.14], [.74, '#12907f', 1], [1, '#07323a', .9]];
  Object.keys(RAMPS).forEach((k, i) => { ROW[k] = i; }); Object.assign(ROW, { tiger: ROW.kick, bird: ROW.fire, turtle: ROW.ice });
}
