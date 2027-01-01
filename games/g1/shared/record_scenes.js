// 기록 화면의 그림: 지킨 사람 수만큼의 표시. 캔버스에 직접 그린다. (기록 담당)
import {clamp} from './record_ui.js';

export function fit(cv, most) {
  const d = Math.min(most, devicePixelRatio || 1), W = cv.clientWidth, H = cv.clientHeight;
  if (!W || !H) return null;
  if (cv.width !== Math.round(W * d) || cv.height !== Math.round(H * d)) { cv.width = Math.round(W * d); cv.height = Math.round(H * d); }
  const c = cv.getContext('2d'); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
  return {c, W, H};
}
const dice = seed => () => (seed = seed * 16807 % 2147483647) / 2147483647;      // 늘 같은 자리에 찍히도록

// ───────────── 한 사람에 표시 하나. 수첩: 바를 정(正) 자, 등불: 불빛, 두루마리: 먹점
export function tallyHeight(box, n, W) {
  if (box.skin === 'field') { const perRow = Math.max(1, Math.floor((W / box.u + 9) / 30)); return clamp(Math.ceil(Math.ceil(n / 5) / perRow) * 30, 30, box.land ? 92 : 210); }
  return clamp(box.land ? n * .62 + 14 : n * 1.1 + 30, 40, box.land ? 92 : 210);
}
export function tally(box, cv, n, k) {
  const f = fit(cv, 2); if (!f) return;
  const {c, W, H} = f, u = box.u, r = dice(7), shown = n * k;
  if (box.skin === 'field') return strokes(c, W, H, u, n, shown, r);
  let z = 30 * u;
  while (z > 5 * u && Math.ceil(n / Math.floor((W - 12 * u) / z)) * z > H - 10 * u) z *= .96;
  const col = Math.max(1, Math.floor((W - 12 * u) / z)), rows = Math.ceil(n / col), top = Math.max(0, (H - rows * z) / 2);
  for (let i = 0; i < n; i++) {
    const ro = Math.floor(i / col), inRow = Math.min(col, n - ro * col), v = [r(), r(), r()], a = clamp(shown - i, 0, 1);
    const x = (W - inRow * z) / 2 + (i % col + .5) * z + (v[0] - .5) * z * .62, y = top + (ro + .5) * z + (v[1] - .5) * z * .5;
    if (a > 0) (box.skin === 'dark' ? light : ink)(c, x, y, u, v[2], a, z);
  }
}
function light(c, x, y, u, v, a) {
  const R = (3.5 + v * 4.5) * u, g = c.createRadialGradient(x, y, 0, x, y, R);
  g.addColorStop(0, `rgba(255,238,206,${.95 * a})`); g.addColorStop(.16, `rgba(255,226,180,${.75 * a})`); g.addColorStop(.4, `rgba(255,214,160,${.18 * a})`); g.addColorStop(1, 'rgba(255,214,160,0)');
  c.fillStyle = g; c.fillRect(x - R, y - R, R * 2, R * 2);
}
function ink(c, x, y, u, v, a, z) {                                                     // 붓끝을 찍은 점: 가장자리는 또렷하고 옆으로 옅게 번진다
  const R = (3.0 + v * 2.0) * u * Math.min(1, z / (13 * u)), w = R * (.84 + v * .2);
  c.save(); c.translate(x, y); c.rotate(-.5 + v * 1.1);
  const g = c.createRadialGradient(0, 0, w * .5, 0, 0, R * 2.1); g.addColorStop(0, `rgba(42,33,28,${.26 * a})`); g.addColorStop(1, 'rgba(42,33,28,0)'); c.fillStyle = g; c.fillRect(-R * 2.2, -R * 2.2, R * 4.4, R * 4.4);
  c.globalAlpha = (.62 + v * .34) * a; c.fillStyle = '#1f1917';
  c.beginPath(); c.moveTo(-R * 1.12, -w * .12); c.bezierCurveTo(-R * .95, -w * 1.1, R * .7, -w * 1.22, R * 1.02, -w * .08); c.bezierCurveTo(R * 1.04, w * .98, -R * .6, w * 1.2, -R * 1.12, -w * .12); c.fill(); c.restore();
}
const JEONG = [[.08, .06, .94, .03], [.52, .05, .5, .97], [.52, .46, .88, .44], [.2, .4, .21, .96], [0, .97, 1, .95]];     // 正 의 다섯 획
function strokes(c, W, H, u, n, shown, r) {
  const g = Math.ceil(n / 5); let z = 21 * u, gap = 9 * u, col = Math.max(1, Math.floor((W + gap) / (z + gap)));
  while (Math.ceil(g / col) * (z + gap) > H && z > 6) { z *= .93; gap *= .93; col = Math.floor((W + gap) / (z + gap)); }
  c.lineCap = 'round'; c.strokeStyle = '#3d3831';
  for (let i = 0; i < n; i++) {
    const at = Math.floor(i / 5), ro = Math.floor(at / col), inRow = Math.min(col, g - ro * col), a = clamp(shown - i, 0, 1);
    const x = (W - (inRow * (z + gap) - gap)) / 2 + (at % col) * (z + gap), y = ro * (z + gap) + 3 * u, wob = () => (r() - .5) * z * .09, s = JEONG[i % 5];
    const x0 = x + s[0] * z + wob(), y0 = y + s[1] * z + wob(), x1 = x + s[2] * z + wob(), y1 = y + s[3] * z + wob(), mx = wob() * .4, my = wob() * .4, p = .62 + r() * .35, w = (1.25 + r() * .7) * u;
    if (a <= 0) continue;
    c.globalAlpha = p; c.lineWidth = w * (z / (21 * u) * .5 + .5);
    c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo((x0 + x1) / 2 + mx, (y0 + y1) / 2 + my, x0 + (x1 - x0) * a, y0 + (y1 - y0) * a); c.stroke();
  }
  c.globalAlpha = 1;
}
