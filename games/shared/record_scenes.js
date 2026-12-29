// 기록 화면의 그림 둘: 지킨 사람 수만큼의 표시, 후원 영상 자리에 넣는 15초 새벽. 모두 캔버스에 직접 그린다. (기록 담당)
import {clamp} from './record_ui.js';

function fit(cv, most) {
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

// ───────────── 후원 영상 자리: 산마을에 아침이 온다. t = 0~1
const mix = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k)), rgb = a => `rgb(${a})`;
const PAL = {
  ink: {night: [196, 186, 166], day: [243, 234, 214], low: [214, 200, 176], glow: [232, 196, 160], far: [176, 166, 150], near: [52, 46, 44], far2: [206, 192, 170], near2: [62, 54, 50], sun: '#c9563f', roof: '#3a3330', bird: 'rgba(40,34,32,.7)', mist: .26},
  sky: {night: [17, 24, 34], day: [206, 194, 176], low: [44, 52, 64], glow: [240, 204, 160], far: [58, 70, 84], near: [14, 19, 24], far2: [150, 132, 122], near2: [40, 42, 44], sun: '#fff3da', roof: '#0d1115', bird: 'rgba(20,24,30,.75)', mist: .10},
};
const ridge = (k, x) => Math.sin(x * 1.3 + k * 2.1) * .5 + Math.sin(x * 2.7 + k * 4.4) * .28 + Math.sin(x * 6.1 + k) * .13 + Math.sin(x * 13.7 + k * 3) * .05;

export function film(box, cv, t) {
  const f = fit(cv, 1.5); if (!f) return;
  const {c, W, H} = f, u = box.u, e = t * t * (3 - 2 * t), ink = box.skin === 'scroll', P = PAL[ink ? 'ink' : 'sky'];
  const sky = c.createLinearGradient(0, 0, 0, H * .8);
  sky.addColorStop(0, rgb(mix(P.night, P.day, e * .8))); sky.addColorStop(1, rgb(mix(P.low, P.glow, e)));
  c.fillStyle = sky; c.fillRect(0, 0, W, H);
  if (!ink && t < .7) for (let i = 0; i < 46; i++) {                                    // 별
    c.globalAlpha = (1 - t / .7) * (.25 + .5 * (i * 7 % 5) / 5); c.fillStyle = '#fff';
    c.fillRect(i * .6180339 * W * 1.7 % W, i * i * .137 * H % (H * .46), 1.3 * u, 1.3 * u);
  }
  const sx = W * .62, sy = H * (.66 - .30 * e), glow = c.createRadialGradient(sx, sy, 0, sx, sy, Math.max(W, H) * .55);      // 해
  glow.addColorStop(0, `rgba(255,236,205,${.75 * e})`); glow.addColorStop(.25, `rgba(255,214,168,${.32 * e})`); glow.addColorStop(1, 'rgba(255,214,168,0)');
  c.globalAlpha = 1; c.fillStyle = glow; c.fillRect(0, 0, W, H);
  c.globalAlpha = e; c.fillStyle = P.sun; c.beginPath(); c.arc(sx, sy, Math.min(W, H) * .075, 0, 7); c.fill(); c.globalAlpha = 1;

  const span = Math.max(W, H * 1.35);                                                   // 세로로 긴 화면에서도 산이 뾰족해지지 않게
  for (let k = 0; k < 5; k++) {
    const d = k / 4, base = H * (.56 + d * .34), tall = Math.min(H * .13, W * .2) * (1 - .23 * d), move = t * 18 * (d + .2) * u, line = x => base - ridge(k, (x + move) / span * 6.28) * tall;
    c.fillStyle = rgb(mix(mix(P.far, P.near, d), mix(P.far2, P.near2, d), e * .85));
    c.beginPath(); c.moveTo(0, H); for (let x = 0; x <= W + 4; x += 4) c.lineTo(x, line(x)); c.lineTo(W + 4, H); c.fill();
    const mist = c.createLinearGradient(0, base - tall * .4, 0, base + H * .16);
    mist.addColorStop(0, 'rgba(255,240,220,0)'); mist.addColorStop(1, `rgba(255,240,220,${P.mist + .12 * e * (1 - d)})`);
    c.fillStyle = mist; c.fillRect(0, base - tall * .4, W, H * .2);
    if (k === 3) village(c, W, H, line, P, clamp(1.25 - t * 1.5, 0, 1));
  }
  c.strokeStyle = P.bird; c.lineWidth = 1.3 * u;                                        // 새 여섯 마리
  for (let i = 0; i < 6; i++) {
    const m = clamp((t - .28) * 1.5, 0, 1.1), x = W * (-.08 + m - i * .028), y = H * (.30 - .05 * m) + Math.abs(i - 2) * H * .02 + Math.sin(t * 9 + i) * H * .004, w = Math.min(H, W) * .018, beat = Math.sin(t * 46 + i * 1.7) * .5;
    c.beginPath(); c.moveTo(x - w, y - w * beat); c.quadraticCurveTo(x - w * .4, y - w * .35, x, y); c.quadraticCurveTo(x + w * .4, y - w * .35, x + w, y - w * beat); c.stroke();
  }
}
// 초가집 일곱 채. 날이 밝으면 창의 불이 꺼진다
function village(c, W, H, line, P, lamp) {
  const w = Math.min(H * .021, W * .02);
  for (let i = 0; i < 7; i++) {
    const x = W * .16 + (i * 2.55 + (i % 3) * .7) * w, y = line(x) + H * .035 + (i % 2) * w * .7;
    c.fillStyle = P.roof; c.beginPath(); c.moveTo(x - w * 1.5, y); c.quadraticCurveTo(x, y - w * 1.7, x + w * 1.5, y); c.fill(); c.fillRect(x - w * 1.05, y, w * 2.1, w);
    c.fillStyle = `rgba(255,206,130,${.95 * lamp + .05})`; c.fillRect(x - w * .3, y + w * .18, w * .6, w * .55);
  }
}
