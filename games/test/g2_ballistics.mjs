// 저격수(게임 2) 탄도 시험. 브라우저 없이 1초: node test/g2_ballistics.mjs   (하나라도 어긋나면 종료 코드 1)
//  ① 공개된 .30-06 150gr 탄도표와 3% 안에서 맞는가  ② M2 보통탄 100~600m 표  ③ 바람·움직이는 표적 풀이  ④ 재질마다 멈춤·뚫음·튕김
import * as B from '../g2/js/core/ballistics.js'; import {AMMO} from '../g2/js/core/weapons.js';
const YD = .9144, IN = .0254, FPS = .3048, atm = B.atmosphere({temp: 15, alt: 0});
let bad = 0; const check = (name, got, want, tol) => { const e = Math.abs(got - want) / Math.abs(want || 1), ok = e <= tol; if (!ok) bad++; console.log(`${ok ? 'ok ' : 'x  '}${name}: ${got.toFixed(3)} (기준 ${want}, 차이 ${(e * 100).toFixed(1)}%)`) }, truth = (name, ok) => { if (!ok) bad++; console.log((ok ? 'ok ' : 'x  ') + name) };

// ① Federal American Eagle .30-06 150gr FMJ(총구 2,910fps, G1 .409)의 공개 낙차표: 200야드 영점, 조준선 1.5인치, 300·400·500야드 = -7.4 / -21.7 / -43.8 인치
{ const s = {v0: 2910 * FPS, bc: .409, mass: .00972, cal: 7.62}, h = 1.5 * IN, T = B.trajectory(s, B.zeroAngle(s, 200 * YD, {atm, sight: h}), [300, 400, 500].map(r => r * YD), {atm});
  [-7.4, -21.7, -43.8].forEach((w, i) => check(`공개표 ${300 + i * 100}야드 낙차(인치)`, (T[i].y - h) / IN, w, .03)) }

// ② 게임이 쓰는 M2 보통탄(총구 853m/s, G1 .402). 총열선에서 떨어지는 높이와 날아간 시간. 이 값이 바뀌면 조준경 눈금과 사거리 카드도 함께 고쳐야 한다
{ const T = B.trajectory(AMMO.m2ball, 0, [100, 200, 300, 400, 500, 600], {atm}), D = [7.2, 30.7, 74.0, 141.5, 239.2, 374.3], S = [.123, .258, .407, .573, .757, .964];
  T.forEach((t, i) => { check(`M2 ${t.x}m 낙차(cm)`, -t.y * 100, D[i], .03); check(`M2 ${t.x}m 시간(초)`, t.t, S[i], .03) });
  const cold = B.trajectory(AMMO.m2ball, 0, [500], {atm: B.atmosphere({temp: -28, alt: 900})})[0], hot = B.trajectory(AMMO.m2ball, 0, [500], {atm: B.atmosphere({temp: 30, alt: 0})})[0]; truth(`추우면 더 떨어진다 (영하 28도 ${(-cold.y * 100).toFixed(0)}cm, 영상 30도 ${(-hot.y * 100).toFixed(0)}cm)`, cold.y < hot.y) }

// ③ 옆바람 4m/s 는 300m 에서 25~30cm 쯤 민다(흔히 쓰는 어림: 10마일 바람에 300야드 7인치 안팎). 풀이는 움직이는 표적을 1cm 안으로 맞힌다
{ const w = B.trajectory(AMMO.m2ball, 0, [300], {atm, wind: [4, 0, 0]})[0]; truth(`옆바람 4m/s, 300m 편류 ${(w.side * 100).toFixed(1)}cm`, w.side > .14 && w.side < .34);
  const from = [0, 12, 0], p = [40, 1.2, -260], v = [3.4, 0, .6], wind = [3, 0, .5], a = B.solveAim(AMMO.m2ball, from, p, v, {atm, wind}), r = new B.Round(AMMO.m2ball, from, a.dir.map(x => x * AMMO.m2ball.v0), atm); let d = 1e9;
  while (r.t < 2) { r.step(1 / 2400, wind); d = Math.min(d, Math.hypot(r.p[0] - p[0] - v[0] * r.t, r.p[1] - p[1], r.p[2] - p[2] - v[2] * r.t)) } truth(`달리는 표적 풀이: 가장 가까이 ${(d * 100).toFixed(1)}cm`, a.ok && d < .4) }

// ④ 재질: 판자와 함석은 뚫고, 돌과 강철은 막고, 물에 얕게 들어가면 튕긴다
{ const shot = (deg, m, thick) => { let n = {stop: 0, pass: 0, ricochet: 0}, a = deg * Math.PI / 180, k = 0; const rnd = () => (k = (k * 16807 + 11) % 2147483647) / 2147483647; for (let i = 0; i < 400; i++) { k = i * 7919 + 1; const r = new B.Round(AMMO.m2ball, [0, 0, 0], [0, -Math.sin(a) * 780, -Math.cos(a) * 780], atm); n[B.surfaceHit(r, [0, 1, 0], m, rnd, thick).kind]++ } return n };
  truth('판자(3cm)는 뚫는다', shot(80, 'wood').pass > 390); truth('함석은 뚫는다', shot(80, 'tin').pass > 390); truth('강철판은 막는다', shot(80, 'steel').pass === 0); truth('돌담은 막는다', shot(80, 'stone').pass === 0); truth('모래 가마니는 막는다', shot(80, 'sandbag').pass === 0);
  const w = shot(3, 'water').ricochet, w2 = shot(30, 'water').ricochet; truth(`물: 3도로 들어가면 튕기고(${w}/400) 30도면 가라앉는다(${w2}/400)`, w > 200 && w2 === 0) }
console.log(bad ? `어긋난 것 ${bad}` : '모두 맞음'); process.exit(bad ? 1 : 0);
