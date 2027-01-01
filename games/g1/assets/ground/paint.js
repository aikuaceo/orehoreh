// 방어선 — 땅 그림판. 엔진의 지형 자료(js/sim/map.js 의 buildMap 결과 M)에 든 거리장을 읽어 픽셀마다 도트 땅을 그린다.
//   const M = buildMap(stage.map), GR = await createGround(stage.map, {assets:A, M});
//   GR.w, GR.h (픽셀)   GR.paint(ctx,x,y,w,h,{mask:ctx2})  → ctx 의 (0,0)부터 w x h 를 1:1 픽셀로 채운다. mask 를 주면 같은 크기로
//                       R = 물 깊이(0 땅, 60 얕음 ~ 255 깊음), G = 자국이 남는 정도(눈 255, 진흙 180, 흙 90 …), B = 0 도 함께 채운다
//   GR.paintMask(ctx,x,y,w,h) 마스크만       GR.decalPal(type) 흙 자국을 덧그릴 때 어울리는 색 {dark,mid,light}
import {buildMap, TYPES} from '../../js/sim/map.js';
import {rng, hash2, vnoise, nearest, polyline} from './terrain.js';
export {TYPES};
const URL0 = new URL('./', import.meta.url), N = 128, NM = N - 1, C8 = 8;

// ── 색 계산(ABGR 32비트) ──
const pack = (r, g, b) => (255 << 24 | b << 16 | g << 8 | r) >>> 0, hx = s => pack(parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16));
const cl = v => v > 255 ? 255 : v < 0 ? 0 : v;
const mul = (c, k) => (255 << 24 | cl((c >> 16 & 255) * k) << 16 | cl((c >> 8 & 255) * k) << 8 | cl((c & 255) * k)) >>> 0;
const mix = (a, b, t) => (255 << 24 | ((a >> 16 & 255) * (1 - t) + (b >> 16 & 255) * t) << 16 | ((a >> 8 & 255) * (1 - t) + (b >> 8 & 255) * t) << 8 | (a & 255) * (1 - t) + (b & 255) * t) >>> 0;
// 문턱 언저리가 완만한 값 밭을 '가장자리까지의 거리'로 바꾼다(칸 8px). 완만한 곳에서 풀 끝 무늬가 길게 번지는 것을 막는다. 한두 칸짜리 조각은 지운다
function redist(f, nx, ny) {
  const D = new Float32Array(nx * ny).fill(1e6), N = nx * ny;
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i, v = f[k]; for (const n of [i + 1 < nx ? k + 1 : -1, j + 1 < ny ? k + nx : -1]) if (n >= 0 && (f[n] > 0) !== (v > 0)) { const t = v / (v - f[n]) * 8; if (t < D[k]) D[k] = t; if (8 - t < D[n]) D[n] = 8 - t; } }
  const lo = (k, n, c) => { const v = D[n] + c; if (v < D[k]) D[k] = v; };
  for (let k = 0; k < N; k++) { const i = k % nx; if (i) lo(k, k - 1, 8); if (k >= nx) { lo(k, k - nx, 8); if (i) lo(k, k - nx - 1, 11.3); if (i < nx - 1) lo(k, k - nx + 1, 11.3); } }
  for (let k = N - 1; k >= 0; k--) { const i = k % nx; if (i < nx - 1) lo(k, k + 1, 8); if (k < N - nx) { lo(k, k + nx, 8); if (i) lo(k, k + nx - 1, 11.3); if (i < nx - 1) lo(k, k + nx + 1, 11.3); } }
  const seen = new Uint8Array(N); for (let k = 0; k < N; k++) if (f[k] > 0 && !seen[k]) { const q = [k]; seen[k] = 1; for (let h = 0; h < q.length; h++) { const c = q[h], i = c % nx; for (const n of [i ? c - 1 : -1, i < nx - 1 ? c + 1 : -1, c - nx, c + nx]) if (n >= 0 && n < N && f[n] > 0 && !seen[n]) { seen[n] = 1; q.push(n); } } if (q.length < 14) for (const c of q) D[c] = -6; }      // 너무 작은 조각은 풀로 덮는다
  for (let k = 0; k < N; k++) f[k] = f[k] > 0 ? D[k] : -D[k];
  for (let k = 0; k < N; k++) if (D[k] === -6) f[k] = -6;
}
const blend = (a, b, t) => ({px: a.px.map((c, i) => mix(c, b.px[i], t)), pal: a.pal.map((c, i) => mix(c, b.pal[i], t))});
const tone3 = (t, r, g, b) => { const f = c => pack(Math.min(255, (c & 255) * r), Math.min(255, (c >> 8 & 255) * g), Math.min(255, (c >> 16 & 255) * b)); return {px: t.px.map(f), pal: t.pal.map(f)}; };      // 결은 두고 빛깔만 옮긴다
const NIGHTISH = pack(38, 36, 62), shade = (c, k) => k < 1 ? mix(mul(c, k), NIGHTISH, (1 - k) * .28) : mul(c, k);      // 어두워질 때 살짝 푸른 보랏빛

let TEX = null;
const FLAT = {grass_summer: '#4c6954', grass_spring: '#658159', grass_autumn: '#776e4b', grass_winter: '#7a7762', dirt: '#776550', sand: '#928262', mud: '#594a3b', snow: '#cbd5df', ice: '#9dbccb', rock: '#74706a', city: '#827c72', cobble: '#7b756a', beach: '#bfab82', trench: '#574534', gravel: '#6b655b', ash: '#4a4440', soil: '#65523e', paddy_wet: '#587873', paddy_dry: '#88764a', paddy_ice: '#b0c5ce', water0: '#3c6f86'};
async function loadTex() {                                   // 땅 무늬 한 장 → 이름별 픽셀 배열(못 읽으면 단색)
  if (TEX) return TEX; const out = {}; let ok = false;
  for (let n = 0; n < 7 && !ok; n++) try {
    const idx = await (await fetch(new URL('index.json', URL0))).json(), im = await createImageBitmap(await (await fetch(new URL('tex.png', URL0))).blob(), {colorSpaceConversion: 'none'});
    const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d', {willReadFrequently: true}); g.drawImage(im, 0, 0); im.close?.();
    for (const [k, d] of Object.entries(idx)) if (d.rect) out[k] = {px: new Uint32Array(g.getImageData(...d.rect).data.buffer.slice(0)), pal: d.pal.map(hx)}; ok = true;
  } catch (e) { if (e?.name !== 'InvalidStateError' || n > 5) break; await new Promise(r => setTimeout(r, 700)); }      // 아이폰에서 그림을 맡는 과정이 새로 켜지는 사이면 잠깐 뒤에 다시. 그래도 안 되면 아래 기본값(단색)
  for (const [k, v] of Object.entries(FLAT)) out[k] ||= {px: new Uint32Array(N * N).fill(hx(v)), pal: [mul(hx(v), .88), hx(v), mul(hx(v), 1.08), mul(hx(v), 1.18), mul(hx(v), .95)]};
  if (ok) TEX = out; return out;      // 못 읽은 단색은 붙잡아 두지 않는다: 다음 전투에서 다시 읽는다
}
// 가장자리를 손으로 그린 듯 흔드는 64x64 표: 풀(위아래로 뾰족)과 흙(부드러움)
const J = 64, JG = new Float32Array(J * J), JS = new Float32Array(J * J);
{ const R = rng(77), a = [...Array(J)].map(() => [...Array(J)].map(() => R())), s = (u, v) => a[(v + J) % J][(u + J) % J]; for (let y = 0; y < J; y++) for (let x = 0; x < J; x++) { JS[y * J + x] = (s(x >> 1, y >> 1) + s((x >> 2) + 9, (y >> 2) + 4) + s((x >> 3) + 3, (y >> 3) + 20)) / 1.5 - 1; JG[y * J + x] = ((s(x >> 1, 5) * .7 + s(x, 9) * .3) * .55 + s(x >> 1, (y >> 3) + 11) * .45) * 2 - 1; } }
const jg = (x, y) => JG[(y & 63) << 6 | x & 63], js = (x, y) => JS[(y & 63) << 6 | x & 63], tx = (t, x, y) => t.px[(y & NM) << 7 | x & NM];

// 벼 포기·그루터기 무늬(8x7): 0 비침, 1 어두움, 2 가운데, 3 밝음
const pat = P => P.map(r => [...r].map(c => c === '.' ? 0 : +c));
const RP = pat(['...2....', '.3.2.3..', '.232.32.', '..22322.', '...121..', '...11...', '........']), SPR = pat(['........', '..3.....', '.23.2...', '..222...', '..12....', '...1....', '........']), SP = pat(['........', '........', '..2.2...', '..121...', '...1....', '........', '........']);
const CROP = {summer: ['#4a6b43', '#62884c', '#7c9f57'].map(hx), spring: ['#486247', '#6c9155', '#94b56b'].map(hx), autumn: ['#7a5a26', '#b08a3a', '#d8b659'].map(hx), stub: ['#5d4c30', '#9b814d', '#b59b62'].map(hx), winter: ['#6e675a', '#8f8672', '#aaa28c'].map(hx)};
const WP = ['#5a4028', '#7b5a39', '#8d6a45', '#a5815a', '#3b2a1d'].map(hx), RT = hx('#5b3f2b'), RTL = hx('#7a583c'), RS = hx('#aeb4b4'), RD = hx('#3b332d');
const SOFT = {snow: 255, mud: 180, paddy: 170, beach: 160, sand: 150, trench: 120, dirt: 95, road: 85, grass: 40, ridge: 60, rock: 20, city: 0, ice: 60};      // 발자국·바퀴 자국이 남는 정도

export async function createGround(map, {assets = null, M = null, season = M?.season || map.season || 'summer'} = {}) {
  M ||= buildMap(map); const X = await loadTex(), seed = M.seed, W0 = M.w, H0 = M.h, nx = Math.ceil(W0 / C8) + 2, ny = Math.ceil(H0 / C8) + 2;
  const f0 = M.base === 'paddy' ? 'grass' : M.base, snowy = f0 === 'snow', dim = (t, k) => t.dim ||= tone3(t, k, k, k + .02), texOf = k => k === 'grass' ? dim(X['grass_' + season], .915) : k === 'mud' || !X[k] || k === 'dirt' ? dim(X[k] || X.dirt, .94) : X[k];      // 바탕 풀과 흙은 한 단 어둡게: 사람이 땅에서 또렷이 떠오른다(기준 화면의 땅 밝기 0.31, 우리 0.37 → 0.34)
  const base = texOf(f0), grassT = snowy ? X.snow : f0 === 'grass' ? base : texOf('grass'), soil = X.soil, lip = snowy ? X.snow.pal : f0 === 'grass' ? base.pal : f0 === 'beach' ? X.beach.pal : f0 === 'city' ? X.city.pal : grassT.pal;
  const faceP = {rock: X.rock.pal, city: X.city.pal, snow: X.rock.pal}[f0] || soil.pal, s0 = seed * 13, buf = new Uint32Array(64), dep = new Uint8Array(64), G = [0, 0], o = {};
  const DRY = hx({summer: '#8d8657', spring: '#8f9458', autumn: '#94804c', winter: '#8b8468'}[season] || '#8d8657'), water = X.water0, shallowC = hx('#6d9aa0'), foam = hx('#c3dcd8'), rime = hx('#e9f2f5');

  // 칸 가운데 값(안쪽 음수) → 격자점 값(안쪽 양수)
  const F = {}, node = name => { const S = M.sds[name]; if (!S) return null; const {gw, gh} = M, f = new Float32Array(nx * ny); for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = Math.max(0, Math.min(gw - 1, i - 1)), b = Math.min(gw - 1, i), c = Math.max(0, Math.min(gh - 1, j - 1)) * gw, d = Math.min(gh - 1, j) * gw; f[j * nx + i] = -(S[c + a] + S[c + b] + S[d + a] + S[d + b]) / 4; } return f; };
  for (const [k, n] of Object.entries({forest: 'forest', ash: 'crater', paddy: 'paddy', road: 'road', rail: 'rail', river: 'river', sea: 'sea', stream: 'stream', ford: 'ford', ice: 'ice', h1: 'hill1', h2: 'hill2', h3: 'hill3'})) { const f = node(n); if (f) F[k] = f; }
  // 여울의 거리장은 띠 바로 곁까지만 재어 두었으므로(그 밖은 '아주 멀다'), 부드러운 끝을 그리도록 여기서 넉넉히 다시 잰다
  if (F.ford) for (const l of M.lines) if (l.t === 'ford') { const [[ax, ay], [bx, by]] = [l.pts[0], l.pts[l.pts.length - 1]], ux = bx - ax, uy = by - ay, q = ux * ux + uy * uy || 1, R = l.w / 2 + 110; for (let j = Math.max(0, (Math.min(ay, by) - R) / C8 | 0), j1 = Math.min(ny - 1, (Math.max(ay, by) + R) / C8 + 1 | 0); j <= j1; j++) for (let i = Math.max(0, (Math.min(ax, bx) - R) / C8 | 0), i1 = Math.min(nx - 1, (Math.max(ax, bx) + R) / C8 + 1 | 0); i <= i1; i++) { const X = i * C8 - ax, Y = j * C8 - ay, t = Math.max(0, Math.min(1, (X * ux + Y * uy) / q)), d = l.w / 2 - Math.hypot(X - ux * t, Y - uy * t); if (d > F.ford[j * nx + i] && F.ford[j * nx + i] < -8) F.ford[j * nx + i] = d; } }
  if (M.base === 'paddy' && !F.paddy) F.paddy = new Float32Array(nx * ny).fill(400);                    // 바탕이 논이면 전체를 논으로
  const hill0 = F.h1 || F.h2 || F.h3;
  // 얼음: 되풀이되지 않는 큰 얼룩(IT), 바람에 쓸려 쌓인 눈(IS), 이리저리 갈라진 금(IC)
  let IT = null, IS = null, IC = null;
  if (F.ice) {
    IT = new Float32Array(nx * ny); IS = new Float32Array(nx * ny); IC = new Map();
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i; if (F.ice[k] < -24) continue; const x = i * 8, y = j * 8, w = vnoise(x / 90, y / 60, s0 + 41) * 34; IT[k] = vnoise((x + w) / 96, (y + w * .6) / 48, s0 + 42) * .8 + vnoise(x / 34, y / 18, s0 + 43) * .34; IS[k] = (vnoise((x - w) / 150, (y + w * .4) / 54, s0 + 44) * .85 + vnoise(x / 40, y / 17, s0 + 45) * .36 - .4) * 46; }
    const R = rng(seed * 7 + 5), at = (x, y) => F.ice[Math.max(0, Math.min(ny - 1, y / 8 | 0)) * nx + Math.max(0, Math.min(nx - 1, x / 8 | 0))], mark = (x, y, v) => { x |= 0; y |= 0; if (x < 0 || y < 0) return; const k = (y >> 3) * 4096 + (x >> 3), q = (y & 7) << 3 | x & 7; let a = IC.get(k); if (!a) IC.set(k, a = new Uint8Array(64)); if (v === 1 || !a[q]) a[q] = v; };
    const crack = (x, y, a, n, g) => { for (let k = 0; k < n; k++) { if (at(x, y) < 9) return; mark(x, y, 1); mark(x, y + 1, 2); if (g && k < n * .4 && k % 5) mark(x + 1, y, 1); x += Math.cos(a); y += Math.sin(a) * .72; a += (R() - .5) * .34; if (R() < .05) a += (R() < .5 ? -1 : 1) * (.5 + R() * .6); if (g && R() < .035) crack(x, y, a + (R() < .5 ? -1 : 1) * (.6 + R() * .7), 8 + R() * 26 | 0, 0); } };
    for (let k = 0, m = W0 * H0 / 11000; k < m; k++) { const x = R() * W0, y = R() * H0; if (at(x, y) > 16) crack(x, y, R() * 6.28, 16 + R() * R() * 90 | 0, 1); }
  }
  // 언덕 옆면의 들쭉날쭉한 폭 0~1
  const SW = hill0 ? new Float32Array(nx * ny) : null; if (SW) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) SW[j * nx + i] = Math.max(0, Math.min(1, .5 + vnoise(i / 3.4, j / 4.2, s0 + 61) * .9));
  // 눈 덮인 길: 바퀴 사이와 가장자리에 남은 눈
  const RN = f0 === 'snow' && F.road ? new Float32Array(nx * ny) : null; if (RN) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i; if (F.road[k] > -12) RN[k] = vnoise(i / 7, j / 6, s0 + 51) * .8 + vnoise(i / 2.2, j / 2, s0 + 52) * .4; }
  // 닳은 자리: 풀밭의 맨흙, 눈밭에 드러난 땅, 흙밭에 남은 풀, 부서진 포장 + 집 앞마당. 너무 고른 바탕을 깨 준다
  const HOUSE = /^(choga|giwa|shop|office|church|school|hut)/, yards = M.props.filter(p => HOUSE.test(p.id)), wearK = {grass: .5, snow: .64, dirt: .47, city: .54}[f0];
  if (wearK && f0 === M.base) {
    const f = F.wear = new Float32Array(nx * ny).fill(-99); for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i, x = i * 8 + vnoise(i / 7, j / 7, s0 + 23) * 26, y = j * 8 + vnoise(i / 7, j / 7, s0 + 24) * 20, rd = F.road ? Math.max(0, 1 + F.road[k] / 80) : 0, n = vnoise(x / 150, y / 88, s0 + 21) * .8 + vnoise(x / 46, y / 30, s0 + 22) * .26 + rd * .16 * (f0 === 'city' ? 0 : 1); f[k] = (n - wearK) * 76; }
    if (f0 !== 'city') for (const p of yards) { const w = (p.def?.hw || 50) * 1.35 + 10, h = (p.def?.hh || 30) * 1.25 + 22, cy = p.y + 16; for (let j = Math.max(0, (cy - h * 1.6) / 8 | 0); j < Math.min(ny, (cy + h * 1.6) / 8); j++) for (let i = Math.max(0, (p.x - w * 1.6) / 8 | 0); i < Math.min(nx, (p.x + w * 1.6) / 8); i++) { const q = Math.hypot((i * 8 - p.x) / w, (j * 8 - cy) / h) + vnoise(i / 3, j / 3, s0 + 5) * .16, k = j * nx + i; f[k] = Math.max(f[k], (1 - q) * h * .9); } }
    redist(f, nx, ny); const op = f0 === 'grass' ? 9 : 12; for (let k = 0; k < f.length; k++) f[k] -= op; redist(f, nx, ny); for (let k = 0; k < f.length; k++) f[k] += op;      // 가는 꼬리는 지우고 둥근 자리만 남긴다
  }
  const WT = f0 === 'dirt' ? blend(X['grass_' + season], X.dirt, .45) : f0 === 'city' ? blend(X.soil, X.city, .35) : f0 === 'snow' ? blend(X.dirt, X.snow, .42) : blend(X.dirt, base, .56);
  const areas = Object.keys(M.sds).filter(k => k.startsWith('area_') && (F[k] = node(k))), beach = f0 === 'beach' || areas.includes('area_beach'), hill = ['h1', 'h2', 'h3'].filter(k => F[k]);
  // 다른 바탕 위의 도시 구역: 돌판이 빠져 흙이 드러난 자리(눈 온 곳은 쌓인 눈)
  const WTC = snowy ? X.snow : blend(X.soil, X.city, .35);
  if (F.area_city && f0 !== 'city') { const f = F.wearC = new Float32Array(nx * ny).fill(-99), op = 10; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i, a = F.area_city[k]; if (a < -8) continue; const x = i * 8 + vnoise(i / 7, j / 7, s0 + 81) * 26, y = j * 8 + vnoise(i / 7, j / 7, s0 + 82) * 20; f[k] = Math.min(a - 3, (vnoise(x / 150, y / 88, s0 + 83) * .8 + vnoise(x / 46, y / 30, s0 + 84) * .28 - (snowy ? .02 : .36)) * 76); } redist(f, nx, ny); for (let k = 0; k < f.length; k++) f[k] -= op; redist(f, nx, ny); for (let k = 0; k < f.length; k++) f[k] += op; }
  const sample = (f, x, y) => { x /= 8; y /= 8; const i = Math.max(0, Math.min(nx - 2, x | 0)), j = Math.max(0, Math.min(ny - 2, y | 0)), u = x - i, v = y - j, k = j * nx + i; return (f[k] * (1 - u) + f[k + 1] * u) * (1 - v) + (f[k + nx] * (1 - u) + f[k + nx + 1] * u) * v; };
  const line = l => ({...polyline(l.pts), half: l.w / 2, kind: l.kind, l}), LT = M.lines.filter(l => l.t === 'trench').map(line), LR = M.lines.filter(l => l.t === 'rail').map(line), LC = M.lines.filter(l => l.t === 'cliff').map(line), LS = M.lines.filter(l => l.t === 'seawall').map(line);
  // 꺾은선의 어느 쪽에 있는가: 양수 = 가는 방향의 오른쪽(화면은 y 가 아래로 커진다)
  const crossOf = (l, q) => { const a = l.pts[q.k], b = l.pts[q.k + 1]; return (b[0] - a[0]) * q.ny - (b[1] - a[1]) * q.nx; };
  // 안벽이 있으면 물가를 벽에 딱 맞춘다: 바다 쪽은 물, 뭍 쪽은 뭍
  if (F.sea) for (const l of LS) {
    let bal = 0; const q = {}; for (let n = 0; n < l.pts.length - 1; n++) { const a = l.pts[n], b = l.pts[n + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, tx = (b[0] - a[0]) / L, ty = (b[1] - a[1]) / L; for (let k = .1; k < 1; k += .2) { const x = a[0] + (b[0] - a[0]) * k, y = a[1] + (b[1] - a[1]) * k; bal += Math.max(-40, Math.min(40, sample(F.sea, x - ty * 44, y + tx * 44))) - Math.max(-40, Math.min(40, sample(F.sea, x + ty * 44, y - tx * 44))); } }
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of l.pts) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
    for (let j = Math.max(0, (y0 - 96) / 8 | 0); j < Math.min(ny, (y1 + 96) / 8); j++) for (let i = Math.max(0, (x0 - 96) / 8 | 0); i < Math.min(nx, (x1 + 96) / 8); i++) { nearest(i * 8, j * 8, l.pts, l.cum, l.all, q); if (q.d > 92 || q.u < 2 || q.u > l.len - 2) continue; const k = j * nx + i; F.sea[k] = crossOf(l, q) * bal > 0 ? Math.max(F.sea[k], q.d) : Math.min(F.sea[k], -q.d - .01); }
  }
  for (const l of LC) { let rx = 0, ry = 0; for (let n = 0; n < l.pts.length - 1; n++) { rx -= l.pts[n + 1][1] - l.pts[n][1]; ry += l.pts[n + 1][0] - l.pts[n][0]; } l.low = l.l.f?.low === 'left' ? -1 : l.l.f?.low === 'right' ? 1 : Math.abs(ry) > .25 * l.len ? Math.sign(ry) : Math.sign(rx) || 1; }      // 벼랑의 낮은 쪽: 남쪽(거의 세로면 동쪽)
  const paved = M.lines.some(l => l.t === 'road' && /paved|city|cobble/.test(l.kind)), roadT = paved ? X.cobble : snowy ? X.dirt : f0 === 'grass' || f0 === 'beach' ? tone3(X.sand, .87, .94, 1.17) : X.dirt,      // 흙길은 햇빛을 받으면 주황으로 뜨므로 한 단 차분하게(카키 옷이 묻히지 않게)
     roadW = M.lines.find(l => l.t === 'road')?.w || 72;
  const Rw = rng(seed * 5 + 11), LW = []; if (f0 !== 'city' && M.base !== 'paddy') for (let k = 0; k < W0 * H0 / 1.1e6 + 1; k++) { const rp = M.lines.filter(l => l.t === 'road'), r = rp.length ? rp[Rw() * rp.length | 0] : null, a = r ? r.pts[Rw() * r.pts.length | 0] : [Rw() * W0, Rw() * H0]; let x = a[0], y = a[1], h = Rw() * 6.28; const pts = []; for (let i = 0; i < 26; i++) { pts.push([x, y]); h += (Rw() - .5) * .3; x += Math.cos(h) * 20; y += Math.sin(h) * 15; if (M.sd('river', x, y) < 22 || M.sd('hill1', x, y) < 24 && M.sd('hill1', x, y) > -24 || M.sd('paddy', x, y) < 8) break; } if (pts.length > 6) LW.push({...polyline(pts), half: 0}); }
  const BR = M.bridges.map(b => ({ax: b.ax, ay: b.ay, dx: Math.cos(b.ang), dy: Math.sin(b.ang), L: b.len, half: b.w / 2, kind: b.kind, f: b.f, gap: b.broken ? b.f?.gap || [.38, .64] : null}));

  // 들판 한가운데서 끊기는 길: 잘린 듯 둥글게 끝나지 않고 가늘어지며 풀 속으로 사라진다(지도 끝·다른 길·다리·물가로 이어지는 끝은 그대로 둔다)
  if (F.road) {
    const RD = M.lines.filter(l => l.t === 'road'), foot = [0, 0], segD = (x, y, P) => { let m = 1e9; for (let i = 0; i + 1 < P.length; i++) { const [ax, ay] = P[i], bx = P[i + 1][0] - ax, by = P[i + 1][1] - ay, t = Math.max(0, Math.min(1, ((x - ax) * bx + (y - ay) * by) / (bx * bx + by * by || 1))), d = Math.hypot(x - ax - bx * t, y - ay - by * t); if (d < m) { m = d; foot[0] = ax + bx * t; foot[1] = ay + by * t; } } return m; };
    for (const l of RD) for (const P of [l.pts, [...l.pts].reverse()]) {
      const [ax, ay] = P[0], h = l.w / 2; if (ax < 48 || ay < 48 || ax > W0 - 48 || ay > H0 - 48 || RD.some(m => m !== l && segD(ax, ay, m.pts) < m.w / 2 - 6) || M.bridges.some(b => segD(ax, ay, [[b.ax, b.ay], [b.bx, b.by]]) < b.w / 2 + 70) || ['ford', 'river', 'sea', 'stream', 'ice'].some(k => F[k] && sample(F[k], ax, ay) > -64)) continue;
      let to = null, gap = 76; for (const m of RD) if (m !== l) { const d = segD(ax, ay, m.pts) - m.w / 2; if (d < gap) { gap = d; to = [[ax, ay], [foot[0], foot[1]]]; } }
      if (to) { for (let j = Math.max(0, (Math.min(ay, to[1][1]) - 60) / 8 | 0); j < Math.min(ny, (Math.max(ay, to[1][1]) + 60) / 8); j++) for (let i = Math.max(0, (Math.min(ax, to[1][0]) - 60) / 8 | 0); i < Math.min(nx, (Math.max(ax, to[1][0]) + 60) / 8); i++) { const k = j * nx + i; F.road[k] = Math.max(F.road[k], h - segD(i * 8, j * 8, to)); } continue; }      // 큰길 코앞에서 끊긴 오솔길은 큰길까지 잇는다
      const others = (x, y) => { let v = -99; for (const m of RD) if (m !== l) v = Math.max(v, m.w / 2 - segD(x, y, m.pts)); return v; };
      let q = P[1] || P[0]; for (const p of P) if (Math.hypot(p[0] - ax, p[1] - ay) > 60) { q = p; break; } const L = Math.hypot(q[0] - ax, q[1] - ay) || 1, dx = (q[0] - ax) / L, dy = (q[1] - ay) / L, R = 150;
      for (let j = Math.max(0, (ay - R) / 8 | 0); j < Math.min(ny, (ay + R) / 8); j++) for (let i = Math.max(0, (ax - R) / 8 | 0); i < Math.min(nx, (ax + R) / 8); i++) { const k = j * nx + i; if (F.road[k] < -24) continue; const u = (i * 8 - ax) * dx + (j * 8 - ay) * dy, t = Math.max(0, Math.min(1, (u + 6) / 124)); if (t < 1 && Math.hypot(i * 8 - ax, j * 8 - ay) < R) { const o = others(i * 8, j * 8); if (o < F.road[k] - 1) F.road[k] = Math.max(o, F.road[k] - (h + 7) * (1 - t * t * (3 - 2 * t)) - (vnoise(i / 1.9, j / 1.5, s0 + 181) * .5 + .5) * 21 * (1 - t)); } }
    }
  }

  // 기울기(부드럽게 보간) → 바깥으로 향하는 방향
  const grads = {}, gradOf = name => { if (grads[name]) return grads[name]; const f = F[name], g = new Float32Array(f.length * 2); for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const k = j * nx + i; if (f[k] < -90 || f[k] > 90) continue; const x = f[k - 1] - f[k + 1], y = f[k - nx] - f[k + nx], l = Math.hypot(x, y) || 1; g[k * 2] = x / l; g[k * 2 + 1] = y / l; } return grads[name] = g; };
  function eachPx(name, bx, by, lo, fn) {                    // 한 겹의 픽셀마다 fn(i, d, x, y). 조각 전체가 lo 보다 바깥이면 건너뛴다
    const f = F[name], k = by * nx + bx, a = f[k], b = f[k + 1], c = f[k + nx], d = f[k + nx + 1]; if (Math.max(a, b, c, d) < lo) return; const gr = Math.min(a, b, c, d) < 40 ? gradOf(name) : null; G[0] = G[1] = 0;
    for (let y = 0, i = 0; y < 8; y++) { const v = (y + .5) / 8, l = a + (c - a) * v, r = b + (d - b) * v; for (let x = 0; x < 8; x++, i++) { const u = (x + .5) / 8; if (gr) { const q = k * 2, m = q + nx * 2; G[0] = (gr[q] * (1 - u) + gr[q + 2] * u) * (1 - v) + (gr[m] * (1 - u) + gr[m + 2] * u) * v; G[1] = (gr[q + 1] * (1 - u) + gr[q + 3] * u) * (1 - v) + (gr[m + 1] * (1 - u) + gr[m + 3] * u) * v; } fn(i, l + (r - l) * u, bx * 8 + x, by * 8 + y); } }
  }

  // ── 바위 바닥: 물결치는 높낮이를 네 톤으로 끊고, 꺼지는 모서리에 그늘, 솟는 모서리에 빛. 되풀이되지 않는다 ──
  const ROKP = X.rock.pal, ROKT = [ROKP[1], mix(ROKP[1], ROKP[2], .5), ROKP[2], mix(ROKP[2], ROKP[3], .4)], rockL = (x, y) => { const u = x + (vnoise(x / 37, y / 29, s0 + 91) - .5) * 34, v = y + (vnoise(x / 31, y / 33, s0 + 92) - .5) * 24, t = vnoise(u / 64, v / 40, s0 + 93) * .62 + vnoise(u / 22, v / 15, s0 + 94) * .38; return t < .36 ? 0 : t < .52 ? 1 : t < .67 ? 2 : 3; };
  function rocky(x, y) { const a = rockL(x, y), b = rockL(x - 1, y - 2); if (b > a && js(x >> 1, y) > -.35) return b - a > 1 || js(x >> 2, y >> 2) > .05 ? ROKP[0] : ROKP[4]; if (a > b && a > 1 && js(x >> 2, y >> 1) > 0) return ROKP[3]; return hash2(x >> 1, y, 78) > .995 ? ROKP[0] : ROKT[a]; }
  // ── 여울: 곧은 띠가 아니라 들쭉날쭉한 자갈 여울목. fordAt 은 안쪽일수록 큰 값(-99 = 멀다), peb 은 물 밑 자갈 하나하나(0 없음 1 그늘 2 바탕 3 빛) ──
  const GV = X.gravel.pal, SD = X.sand.pal, PB = [mix(GV[1], SD[1], .55), hx('#4d5a58'), mix(GV[2], SD[2], .45), mix(GV[3], SD[3], .6)];
  const fordAt = (x, y) => { const q = sample(F.ford, x + vnoise(y / 41, 3.7, s0 + 178) * 36 + vnoise(y / 15, 9.1, s0 + 179) * 9, y + vnoise(x / 47, 5.3, s0 + 180) * 16); return q < -74 ? -99 : q - 12 + vnoise(x / 66, y / 30, s0 + 171) * 34 + vnoise(x / 19, y / 13, s0 + 172) * 9; };
  const peb = (x, y) => { let r = 0; const i0 = Math.floor(x / 13 - .5), j0 = Math.floor(y / 8 - .5); for (let j = j0; j < j0 + 2; j++) for (let i = i0; i < i0 + 2; i++) { const h = hash2(i, j, 173); if (h > .7) continue; const rx = 1.7 + h * h * 9, u = (x - (i + .3 + hash2(i, j, 174) * .4) * 13) / rx, v = (y - (j + .3 + hash2(i, j, 175) * .4) * 8) / (rx * .6); if (u * u + v * v < 1) r = v < -.28 && u < .45 ? 3 : v > .5 ? 1 : 2; else if (!r && u * u + (v - .55) * (v - .55) < 1) r = 1; } return r; };
  // 여울로 내려가는 물가: 젖은 흙과 모래가 부채꼴로 퍼진다
  function ramp(bx, by) { eachPx('ford', bx, by, -64, (i, d0, x, y) => { let w = -99; for (const k of ['river', 'sea', 'stream']) if (F[k]) w = Math.max(w, sample(F[k], x, y)); if (w < -66 || w > 6) return; const q = Math.min(fordAt(x, y) + 14 - Math.max(0, -w) * 1.05, (w + 56) * .8) + js(x, y) * 4 + jg(x, y) * 2; if (q < -8) return; const n = tx(snowy ? X.dirt : paved ? X.sand : roadT, x, y), c = w > -8 ? mix(X.soil.pal[0], SD[0], .3) : w > -19 + js(x >> 2, y >> 2) * 4 ? mix(n, X.soil.pal[1], .52) : n; buf[i] = q > 3 ? c : mix(buf[i], c, q > -1 ? .76 : q > -4.5 ? .48 : .22); }); }
  // ── 도시 포석: 크기가 조금씩 다른 돌판을 어긋나게 깔았다. 금 간 것, 빠져서 흙이 드러난 것도 있다 ──
  const CP = X.city.pal; function slab(x, y) {
    const r = Math.floor(y / 26), xx = x + hash2(r, 3, s0 + 71) * 60, c2 = Math.floor(xx / 72), fx = xx - c2 * 72, sp = 29 + (hash2(c2, r, s0 + 72) * 15 | 0), q = fx < sp ? 0 : 1, lx = q ? fx - sp : fx, ly = y - r * 26, h = hash2(c2 * 2 + q, r, s0 + 73);
    if (h > .984) return snowy ? (lx < 2 || ly < 2.5 ? CP[0] : tx(X.snow, x, y)) : lx < 2 || ly < 2.5 ? shade(mix(X.soil.pal[0], CP[0], .4), .82) : mix(tx(X.soil, x, y), CP[0], .34);
    if (ly < 1 || lx < 1) return CP[0]; const w = q ? 72 - sp : sp; if (h > .8 && h < .87) { const c = ly - 5 - (h - .8) * 180 - lx * (h > .835 ? .42 : -.2) + js(x, y) * 2.4; if (Math.abs(c) < .75 || (lx > w * .5 && Math.abs(lx - w * .55 - ly * .5 + js(y, x) * 2) < .6 && c > 0)) return shade(CP[0], .9); }
    if (hash2(x >> 1, y >> 1, 77) > .988) return CP[4]; const k = h < .13 ? 4 : h > .9 ? 2 : 1; return ly < 2 || lx < 2 ? (k === 2 ? CP[3] : CP[2]) : h > .55 && h < .66 && js(x >> 1, y >> 1) > .1 ? CP[4] : CP[k];
  }
  // ── 길·흙 자리: 풀이 위에 얹힌 듯 가장자리에 풀 끝과 그늘 ──
  function patch(name, tex, bx, by, opt = {}) {
    const half = opt.half || 0, amp = opt.amp ?? 1.7, own = tex === X.city ? slab : tex === X.rock ? rocky : null, hard = opt.hard || (F.area_city && name !== 'area_city' && sample(F.area_city, bx * 8 + 4, by * 8 + 4) > 0); let clip = opt.clip || 0;
    if (clip) { const q = sample(F.area_city, bx * 8 + 4, by * 8 + 4) * clip; if (q < -11) return; if (q > 11) clip = 0; }      // 한 겹을 도시 안(1) 또는 밖(-1)에만
    eachPx(name, bx, by, opt.soft ? -13 : -6, (i, d0, x, y) => {
      if (clip && (sample(F.area_city, x, y) + js(x, y) * 3) * clip <= 0) return;
      if (opt.soft) {                                         // 스미는 가장자리: 짙은 테 없이 네 걸음으로 옅어진다
        const q = d0 + jg(x, y) * 1.3 + js(x, y) * 3.4; if (q < -10) return; const c = tx(tex, x, y); buf[i] = q > 3 ? c : mix(buf[i], c, q > -1 ? .8 : q > -4.5 ? .54 : q > -7.5 ? .3 : .13); return;
      }
      const d = d0 + jg(x, y) * amp + js(x, y) * (hard ? .3 : 1.2); if (opt.curb && d < 0 && d > -5) { const P = X.city.pal; buf[i] = d > -1 ? shade(P[0], .62) : d < -4.2 ? shade(P[0], .8) : ((x + y * 2) % 22 + 22) % 22 < 2 ? P[0] : d < -3.2 ? P[3] : P[2]; return; } if (d < -2.2) return;
      if (d < 0) { buf[i] = d > -1.1 ? (hard ? shade(buf[i], .78) : shade(lip[0], snowy ? .86 : .82)) : shade(buf[i], G[0] * .7 + G[1] * .6 < -.1 ? 1.06 : .94); return; }
      let c = own ? own(x, y) : tx(tex, x, y); const sh = -(G[0] * .72 + G[1] * .5);
      if (d < 2.6 && sh > .15) c = shade(c, d < 1.3 ? .78 : .88); else if (d < 1.4) c = shade(c, 1.07);
      if (half > 22) { const r = Math.abs(half * .46 - (half - d0)) + js(x, y) * .9; if (r < 2.1) c = shade(c, .9); else if (r < 3.1 && jg(x + 9, y) > .1) c = shade(c, 1.045); }     // 바퀴 자국
      if (opt.snow) {                                         // 다져진 눈: 가운데 줄기와 길섶
        const n = sample(RN, x, y), r = half - d0, e = Math.max(half * .3 * (n + .62) - r, 9 * (n + .5) - d0) + js(x, y) * 1.7; if (e > 0) c = mix(X.snow.pal[e < 1.3 ? 0 : 1], X.dirt.pal[2], e < 1.3 ? .42 : e < 3 ? .3 : .16);
      }
      buf[i] = c;
    });
  }
  // ── 물 ── kind: river(둑) sea(모래톱 또는 돌) stream(얕음) ice(얼음)
  function waterPx(kind, bx, by) {
    const sandy = kind === 'sea' && beach, ice = kind === 'ice', ford = kind === 'stream', W = ice ? X.ice : water, P = faceP, CR = ice && IC ? IC.get(by * 4096 + bx) : null, IP = X.ice.pal, SP1 = X.snow.pal;
    eachPx(kind, bx, by, -20, (i, d0, x, y) => {
      const gx = G[0], gy = G[1], d = d0 + js(x, y) * 1.6, down = Math.max(0, -gy), fq = F.ford && !ice ? fordAt(x, y) + js(x, y) * 4 : -99, face = sandy ? 0 : fq > 0 ? 1.2 : ford ? 1 + 3.5 * down : 1.5 + 6.5 * down;      // down: 북쪽 둑
      if (d < 0) {
        if (sandy) { if (d > -15 + jg(x, y) * 1.5) buf[i] = shade(buf[i], d > -7 ? .84 : .92); return; }
        if (d < -face - 1.6) return; if (d < -face) { buf[i] = shade(lip[0], .74); return; }
        const v = -d / Math.max(face, 1); let c = P[v > .62 ? 1 : 0]; if (hash2(x >> 1, y >> 2, 3) > .8) c = P[2]; buf[i] = shade(c, down > .3 ? .86 : gx > .3 ? .98 : .78); return;
      }
      const sh = ford ? 999 : (kind === 'sea' ? 26 : 13) + js(x >> 1, y >> 1) * 4 + vnoise(x / 60, y / 60, s0) * 6; let c = tx(W, x, y);
      if (ice) {
        const t = sample(IT, x, y) + js(x, y) * .07, w = sample(IS, x, y) + js(x, y) * 2.2, q = CR ? CR[(y & 7) << 3 | x & 7] : 0; c = t > .3 ? IP[2] : t < -.34 ? IP[4] : IP[1];
        if (q === 1) c = IP[3]; else if (q) c = mix(c, IP[0], .75);
        if (w > 0) { c = mix(IP[3], SP1[1], w < 2 ? .35 : .7); if (w < 4) { const g = sample(IS, x + 3, y + 4) - sample(IS, x - 3, y - 4); if (w < 1.7) c = g > 0 ? SP1[3] : mix(IP[0], SP1[0], .45); } } else if (w > -2.4 && !q) c = shade(c, .955);
      }
      if (ice) { if (d < 3 + 7 * down) c = shade(c, .86); if (d < 1.2) c = shade(c, .82); else if (d < 3.4 && js(x, y) > -.5) c = mix(c, rime, .6); buf[i] = c; dep[i] = 0; return; }
      if (d < sh) c = mix(c, shallowC, d < sh - 5 ? .5 : .26); if (ford && hash2(x >> 2, y >> 1, 8) > .93) c = mix(c, X.sand.pal[2], .35);
      if (fq > -31) {                                         // 여울: 바깥은 옅은 물빛, 안쪽은 자갈 바닥이 비치고 잔물결이 인다
        c = mix(c, shallowC, fq > -4 ? .5 : fq > -12 ? .34 : fq > -21 ? .2 : .1); if (fq > 1) { const p = peb(x, y); c = mix(c, PB[p ? (p === 1 ? 1 : p) : 0], fq > 10 ? (p ? .74 : .56) : p ? .46 : .3); }
        if (fq > -9) { const r = Math.sin((y + vnoise(x / 26, y / 16, s0 + 176) * 11) * .56), z = vnoise(x / 15, y / 5, s0 + 177); if (r > .9 && z > .1) c = mix(c, foam, z > .34 ? .7 : .42); else if (r < -.88 && z > .2) c = shade(c, .9); }
      }
      if (d < 3 + 7 * down) c = shade(c, .84); if (d < 1.2) c = shade(c, .8);
      const e = d - 2.4 - 5 * down - js(x >> 1, y) * .8; if (e > 0 && e < 1.15 && js(x >> 2, (y >> 2) + 7) > -.32) c = foam; else if (sandy && d > 9 && d < 10.4 && js(x >> 3, y >> 3) > -.1) c = mix(c, foam, .8); else if (d > 7 && d < 8.1 && js((x >> 2) + 3, y >> 2) > .34) c = mix(c, foam, .55);
      buf[i] = c; dep[i] = ford ? 60 + 22 * Math.min(1, d / 14) : Math.min(255, 62 + Math.max(0, d) * (kind === 'sea' ? 3.4 : 6)); if (fq > -28) dep[i] = Math.min(dep[i], fq > 6 ? 42 : 42 + (6 - fq) * 6);
    });
  }
  // ── 논 ── 여름은 물 댄 논, 가을은 벼, 겨울은 언 논. 봄(3~4월)은 아직 모내기 전이라 그루터기와 갈아엎은 흙, 눈 녹은 물이 고인 배미
  const spring = season === 'spring' && !snowy, pw = season === 'summer', bed = snowy || season === 'winter' ? X.paddy_ice : pw ? X.paddy_wet : X.paddy_dry, crop = CROP[pw ? season : season === 'autumn' ? 'autumn' : spring ? 'stub' : 'winter'], ang = -(M.polys.find(p => p.t === 'paddy')?.ang || 0) * Math.PI / 180, ca = Math.cos(ang), sa = Math.sin(ang), PC = {};
  const PH = 122, RB = new Map(), rowB = q => { let v = RB.get(q); if (v === undefined) RB.set(q, v = q * PH + (hash2(q, 7, seed) - .5) * 46); return v; }, CK = new Map();
  function paddyCell(x, y) {                                  // 논배미: PC.e 두렁까지 거리, PC.c 번호, top/left 윗변·왼변에서 거리
    const X1 = x * ca - y * sa, Y1 = x * sa + y * ca, u = X1 + vnoise(x / 210, y / 160, seed + 3) * 30, v = Y1 + vnoise(x / 190, y / 230, seed + 4) * 24; let r = Math.floor(v / PH); if (v < rowB(r)) r--; else if (v >= rowB(r + 1)) r++;
    const W = 142 + hash2(r, 5, seed) * 128, k = hash2(r, 3, seed) * W, cb = q => q * W - k + (hash2(q, r, seed + 9) - .5) * W * .44; let c = Math.floor((u + k) / W); if (u < cb(c)) c--; else if (u >= cb(c + 1)) c++;
    const a = u - cb(c), b = v - rowB(r) - (hash2(r, 11, seed) > .68 ? 5 : 0); PC.e = Math.min(a - 4, cb(c + 1) - u - 4, b - 4.5, rowB(r + 1) - v - 4.5); PC.c = c * 57 + r * 131; PC.top = b; PC.left = a; return PC;
  }
  function cropOf(c) {                                        // 배미마다 벼의 자란 정도와 빛깔
    let q = CK.get(c); if (q) return q; const h = hash2(c, 1, seed), t = hash2(c, 2, seed), k = .92 + hash2(c, 4, seed) * .17, cut = season === 'autumn' && h < .45, C = (cut ? CROP.stub : crop).map(v => mix(mul(v, k), hx(season === 'autumn' ? '#c8a04c' : '#a9b25e'), t > .6 ? (t - .6) * .55 : 0));
    q = {open: h > (spring ? .76 : pw ? .88 : .86) || (spring && h < .3), water: spring && h > .76, plough: spring && h < .3, thin: pw && h > .66, cut, C, under: pw ? mul(C[0], 1.04) : 0, oy: hash2(c, 6, seed) * 7 | 0}; CK.set(c, q); return q;
  }
  function paddy(bx, by) {
    eachPx('paddy', bx, by, -4, (i, d, x, y) => {
      if (d + jg(x, y) * 1.6 < 0) return; const p = paddyCell(x, y), e = Math.min(p.e, d - 7) + js(x, y) * .9;
      if (e < 0) { const g = mix(tx(grassT, x, y), snowy ? soil.pal[2] : DRY, snowy ? .12 : jg(x + 5, y) > .25 ? .34 : .2); buf[i] = e > -1.2 ? shade(lip[0], .8) : e > -2.8 && (p.top > 50 || p.left > 70) ? shade(g, .88) : shade(g, 1.1); return; }     // 논두렁
      const q = cropOf(p.c), low = (p.top - 4.5 < 6 && p.top - 4.5 > -1) || p.left - 4 < 3; let c = tx(q.water ? X.paddy_wet : q.plough ? soil : bed, x, y);
      if (q.plough) { const f = (((y + q.oy + Math.round(vnoise(x / 60, y / 50, seed + 8) * 4)) % 7) + 7) % 7; if (f === 0) c = shade(c, .74); else if (f === 1 || (f === 6 && jg(x, y) > 0)) c = shade(c, .88); else if (f === 3) c = shade(c, 1.13); }
      if (pw && !q.open && e > 3.2 + jg(x, y) * 1.5) c = mix(c, q.under, q.thin ? .22 : .7);
      if (low) c = shade(c, .8); else if (e < 1.3) c = shade(c, 1.1);
      if (e > 4 && !q.open) { const yy = y + q.oy + Math.round(vnoise(x / 46, y / 60, seed + 8) * 3), P = q.cut || !(pw || season === 'autumn') ? SP : q.thin ? SPR : RP, r = Math.floor(yy / 7), v = P[yy - r * 7][(x + (r & 1) * 4) & 7]; if (v) { c = q.C[v - 1]; if (low) c = shade(c, .88); } }
      buf[i] = c; if ((pw && (q.open || q.thin)) || (q.water && e > 1)) dep[i] = 30;
    });
  }
  // ── 언덕 단: 아래(남)쪽에는 흙벽, 위쪽에는 가는 밝은 줄, 오른쪽 아래로 그늘 ──
  function ledge(name, bx, by, q) {
    const P = faceP;
    eachPx(name, bx, by, -12, (i, d0, x, y) => {
      const gx = G[0], gy = G[1], d = d0 + js(x, y) * 1.3, cut = F.road ? sample(F.road, x, y) : -99, H = cut > 3 ? 0 : cut > -8 ? 15 * (3 - cut) / 11 : 15, down = Math.max(0, gy), side = Math.abs(gx) * (1 - down), sw = side > .1 ? sample(SW, x, y) : 0, th = (1.6 + (H - 1.6) * down + side * (6 + 6.5 * sw)) * (H ? 1 : .35);
      if (d < 0) { const s = Math.max(0, gx * .7 + gy * .75); if (H && d > -8 * s - 1) buf[i] = shade(buf[i], d > -1.2 ? (down > .25 ? .6 : .8) : d > -4.5 * s ? .78 : .88); return; }
      if (!H) { if (d < 1.4) buf[i] = shade(buf[i], .95); else if (d > 3) buf[i] = mul(buf[i], 1.03); return; }      // 길 위에서는 단이 끊긴다(풀빛 띠가 길을 가로지르지 않게)
      if (d > th + 2.4) { buf[i] = mul(buf[i], 1.03); return; }
      if (d > th) { buf[i] = down > .15 || gx < -.2 ? shade(lip[2], snowy ? 1.05 : 1.08) : shade(buf[i], down < .05 && gy < -.3 ? 1.1 : 1.03); return; }
      const v = d / Math.max(th, .1);
      if (down < .05 && side < .55) { buf[i] = shade(lip[0], d < 1 ? .9 : 1.02); return; }                      // 북쪽 능선: 흙벽이 보이지 않는다
      if (d > th - 1.8 - jg(x, 5) * 1.8 * (down > .2 ? 1 : .6) && th > 3) { buf[i] = shade(lip[0], snowy ? 1 : .92); return; }              // 풀이 늘어진 끝
      let k = v > .6 ? 2 : v > .25 ? 1 : 0; const w = side > .6, col = w ? hash2(y / 3 | 0, q, 5) : hash2(x / 3 | 0, q, 5), chip = w ? hash2(x / 3 | 0, y / 5 | 0, 9) : hash2(x / 5 | 0, y / 3 | 0, 9);
      if (w && snowy) {                                                                                     // 눈 비탈: 그늘진(동)·볕 드는(서) 눈 띠 사이로 넓은 곳에만 바위가 드러난다
        if (sw + js(x, y) * .1 > .6 && v < .84) { buf[i] = d < 1 ? shade(P[0], .8) : shade(P[Math.min(3, k + (gx < 0 ? 1 : 0))], gx < 0 ? 1.04 : .84); return; }
        buf[i] = d < 1 ? shade(lip[0], gx < 0 ? .86 : .68) : gx < 0 ? (v > .62 ? lip[3] : v > .26 ? lip[2] : shade(lip[1], .97)) : shade(lip[0], v > .74 ? .97 : v > .34 ? .86 : .77); return;
      }
      if (gx < -.4) k++; if (col < .22) k = Math.max(0, k - 1); else if (chip > .86) k = Math.min(3, k + 1);      // 서쪽 비탈은 볕을 받는다
      buf[i] = d < 1 ? (w ? shade(P[gx < 0 ? 1 : 0], gx < 0 ? .9 : .92) : shade(P[0], .66)) : shade(P[k], gx < -.35 ? 1.06 : gx > .35 ? (w ? .88 : .8) : .94);
    });
  }
  // 선 가까운 조각만 골라 두는 표
  const near = (list, bx, by, m) => { const r = []; for (const l of list) { l.grid ||= gridOf(l, m); const s = l.grid.get(by * 4096 + bx); if (s) r.push([l, s]); } return r; };
  function gridOf(l, m) {
    const g = new Map(); for (const i of l.all) { const a = l.pts[i], b = l.pts[i + 1], x0 = Math.floor((Math.min(a[0], b[0]) - m) / 8), x1 = Math.floor((Math.max(a[0], b[0]) + m) / 8), y0 = Math.floor((Math.min(a[1], b[1]) - m) / 8), y1 = Math.floor((Math.max(a[1], b[1]) + m) / 8), q = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 || 1;
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const px = x * 8 + 4, py = y * 8 + 4, k = Math.max(0, Math.min(1, ((px - a[0]) * (b[0] - a[0]) + (py - a[1]) * (b[1] - a[1])) / q)); if (Math.hypot(px - a[0] - (b[0] - a[0]) * k, py - a[1] - (b[1] - a[1]) * k) > m + 6) continue; const e = y * 4096 + x; (g.get(e) || g.set(e, []).get(e)).push(i); } } return g;
  }
  function cliff(l, seg, ox, oy) {                            // 바위 벼랑: 한쪽이 낮다. 앞을 보는 곳은 높게, 옆으로 선 곳은 좁은 띠로
    const P = X.rock.pal, SN = X.snow.pal, HH = (l.l.h || 40) * .82; for (let i = 0; i < 64; i++) {
      const x = ox + (i & 7), y = oy + (i >> 3); nearest(x, y + 5, l.pts, l.cum, seg, o); const lowy = crossOf(l, o) * l.low > 0, fy = o.ny, H = HH * (fy >= 0 ? .46 + .54 * fy : Math.max(.12, .46 + .5 * fy)) * Math.max(.26, Math.min(1, (Math.min(o.u, l.len - o.u) + 6) / 40)), d = o.d + js(x, y) * 1.4;
      if (!lowy) { if (o.d < 3) buf[i] = o.d < 1.2 ? shade(lip[0], .9) : shade(lip[2], snowy ? 1.06 : 1.12); else if (o.d < 9 && snowy) buf[i] = mul(buf[i], 1.03); continue; }
      const a = o.u + vnoise(o.u / 19, d / 13, 3) * 7, edge = H + vnoise(o.u / 9, 1, 8) * 3 * (fy > .3 ? 1 : .4);
      if (d < edge) {
        const cw = 9, col = Math.floor(a / cw), fa = a - col * cw, hj = hash2(col, 1, 4) * 17, e = d + hj, st = Math.floor(e / 17), fe = e - st * 17, c = hash2(col, st, 6), v = d / H; let k = c < .3 ? 1 : 2; if (v > .72) k = Math.max(0, k - 1);
        if (d < 2.6 + jg(o.u, 3) * 1.6) { buf[i] = shade(lip[0], snowy ? 1.02 : .95); continue; }
        if (fa < 1.2 && hash2(col, st, 2) > .25) k = 0; else if (fa < 3 && c > .3) k = Math.min(3, k + 1); if (fe < 1.5) k = 3; else if (fe > 15.4) k = Math.max(0, k - 1);
        let q = P[k]; if (snowy && fe < 3.4 && hash2(col, st, 9) > (fy > .3 ? .42 : .8) && d > 5) q = SN[fe < 2 ? 3 : 2]; buf[i] = shade(q, (o.nx < -.5 ? 1.06 : o.nx > .5 ? .74 : .94) * (1.02 - v * .14)); if (d > edge - 1.3) buf[i] = shade(P[0], .62);
      } else if (d < edge + 5 && hash2(o.u / 5 | 0, 2, 7) > .55 && d - edge < 2 + 3 * hash2(o.u / 5 | 0, 3, 7)) buf[i] = shade(P[d - edge < 1.6 ? 2 : 1], .9);                  // 떨어져 내린 돌
      else if (d < edge + 13) buf[i] = shade(buf[i], d < edge + 7 ? .74 : .87);
    }
  }
  function seawall(l, seg, ox, oy) {                          // 콘크리트 안벽: 뭍 쪽 윗면 + 바다 쪽 벽면
    const P = X.city.pal; for (let i = 0; i < 64; i++) { const x = ox + (i & 7), y = oy + (i >> 3); nearest(x, y, l.pts, l.cum, seg, o); if (o.d > 26) continue; const wet = (F.sea && sample(F.sea, x + o.nx * 10, y + o.ny * 10) > -4) || (F.river && sample(F.river, x + o.nx * 10, y + o.ny * 10) > -4), H = 5 + 13 * Math.max(0, o.ny);
      if (!wet) { if (o.d < 9) buf[i] = o.d > 8 ? shade(P[0], .8) : (o.u | 0) % 30 < 1 ? P[0] : o.d < 1.4 ? P[3] : P[2]; continue; }
      if (o.d < 1.4) buf[i] = P[3]; else if (o.d < H) { buf[i] = shade((o.u | 0) % 30 < 1 || Math.abs(o.d - 9) < .6 ? P[0] : hash2(x >> 2, y >> 1, 4) > .86 ? P[0] : P[1], o.d > H - 4 ? .66 : .84); dep[i] = 0; } else if (o.d < H + 1.4) buf[i] = js(x >> 2, y >> 2) > -.3 ? foam : shade(P[0], .6); else if (o.d < H + 7) buf[i] = shade(buf[i], .78); }
  }
  function wheels(l, seg, ox, oy) { for (let i = 0; i < 64; i++) { const x = ox + (i & 7), y = oy + (i >> 3); nearest(x + .5, y + .5, l.pts, l.cum, seg, o); const e = o.d - 8.4 + js(x, y) * .5; if (e < 0 || e > 4.6 || o.u < 6 || o.u > l.cum[l.cum.length - 1] - 6 || hash2(o.u / 9 | 0, o.nx * .3 + o.ny > 0 ? 3 : 4, 7) < .16) continue; const w = 2.4 + 1.6 * Math.abs(o.nx); if (e < w) buf[i] = shade(buf[i], ((o.u / 2 | 0) & 1) ? .86 : .91); else if (e < w + 1 && o.ny > 0) buf[i] = shade(buf[i], 1.07); } }
  const onWater = (x, y) => (F.river && sample(F.river, x, y) > 0) || (F.sea && sample(F.sea, x, y) > 0) || (F.stream && sample(F.stream, x, y) > 0);
  const inBridge = (b, x, y) => { const u = (x - b.ax) * b.dx + (y - b.ay) * b.dy, v = -(x - b.ax) * b.dy + (y - b.ay) * b.dx; return u > 0 && u < b.L && Math.abs(v) < b.half; };
  // 전차 길: 길바닥 돌 사이에 묻힌 레일 두 쌍(복선). rail 이 큰길 위를 따라가면 저절로 이것이 된다(kind:'tram' / 'train' 으로 정할 수도 있음)
  const isTram = l => { if (l.kind === 'tram' || l.kind === 'train') return l.kind === 'tram'; if (!F.road) return false; let n = 0, on = 0; for (let k = 1; k < l.pts.length; k++) for (let t = .05; t < 1; t += .1) { const x = l.pts[k - 1][0] + (l.pts[k][0] - l.pts[k - 1][0]) * t, y = l.pts[k - 1][1] + (l.pts[k][1] - l.pts[k - 1][1]) * t; if (x < 0 || y < 0 || x > W0 || y > H0) continue; n++; if (sample(F.road, x, y) > 26) on++; } return n > 0 && on / n > .8; };
  for (const l of LR) l.tram = isTram(l); const LTR = LR.filter(l => l.tram), LRR = LR.filter(l => !l.tram);
  function tram(l, seg, ox, oy) {
    const P = roadT.pal, end = l.cum[l.cum.length - 1]; for (let i = 0; i < 64; i++) { const x = ox + (i & 7), y = oy + (i >> 3); nearest(x + .5, y + .5, l.pts, l.cum, seg, o); if (o.d > 33 || o.u <= .01 || o.u >= end - .01) continue; const a = Math.abs(o.d - 19), sd = o.d * (Math.abs(o.nx) > Math.abs(o.ny) ? Math.sign(o.nx) : Math.sign(o.ny)), r = Math.abs(a - 8);
      if (r < 1) { buf[i] = hash2(o.u / 23 | 0, sd > 0 ? 1 : 0, 5) > .85 ? shade(RS, .84) : RS; continue; } if (a < 8 && r < 2.2) { buf[i] = RD; continue; } if (a > 8 && r < 2) { buf[i] = shade(P[0], .8); continue; } if (a > 13.5) continue;
      const row = Math.floor(o.u / 7), m = o.u - row * 7, c0 = sd + 400 + (row & 1) * 5, col = Math.floor(c0 / 10), n = c0 - col * 10, h = hash2(row, col, 9); buf[i] = m < 1 || n < 1 ? shade(P[0], .93) : m < 2 ? shade(P[h > .7 ? 3 : 2], 1.03) : P[h < .3 ? 1 : h > .88 ? 3 : 2]; }
  }
  function tracks(l, seg, ox, oy) {                           // 침목과 레일
    for (let i = 0; i < 64; i++) { const x = ox + (i & 7), y = oy + (i >> 3); nearest(x + .5, y + .5, l.pts, l.cum, seg, o); if (o.d > 19) continue; if (onWater(x, y) && !BR.some(b => inBridge(b, x, y))) continue;
      const u = ((o.u % 11) + 11) % 11, r = Math.abs(o.d - 10.5), vert = Math.abs(o.ny) > .7;
      if (r < 1.1) buf[i] = RS; else if (o.d > 11 && o.d < 13 && o.ny > -.3) buf[i] = shade(buf[i], .62); else if (r < 2 && !vert) buf[i] = RD; else if (o.d < 17 && u < 5) buf[i] = u < 1 ? RTL : u < 4 ? RT : shade(RT, .66); }
  }
  // ── 참호: 파낸 흙 둔덕, 널빤지로 막은 안벽, 깔판 ──
  function trench(bx, by, ox, oy) {
    const ls = near(LT, bx, by, 36); if (!ls.length) return; const T = X.trench, P = soil.pal;
    for (let i = 0; i < 64; i++) {
      const x = ox + (i & 7), y = oy + (i >> 3); let e = -99, nX = 0, nY = 0, u = 0, s = 0; for (const [l, seg] of ls) { nearest(x + .5, y + .5, l.pts, l.cum, seg, o); const v = l.half - o.d; if (v > e) { e = v; nX = o.nx; nY = o.ny; u = o.u; s = o.d; } }
      const j = js(x, y) * 1.6; if (e < -13 + j * 1.5) continue; dep[i] = 0;
      if (e < 0) {
        const d = e + 13 - j * 1.5, lit = -(nX * .7 + nY * .55); if (d < 1.2) { buf[i] = shade(snowy ? X.snow.pal[0] : lip[0], .78); continue; }
        if (d < 2.4 && lit < -.1) { buf[i] = shade(P[0], .9); continue; } const c = tx(X.soil, x, y); buf[i] = snowy && d < 6 + j * 2 && lit > -.2 ? X.snow.pal[lit > .2 ? 2 : 1] : shade(c, lit > .25 ? (e > -4 ? 1.2 : 1.1) : lit < -.25 ? (e > -4 ? 1.1 : .86) : 1.03); if (e > -1.2) buf[i] = shade(P[0], .7); continue;
      }
      const up = Math.max(0, -nY), wall = 2.4 + 9 * up;
      if (e < wall) {
        const q = Math.abs(nY) > .5 ? x : u; let c = e > wall - 1.2 ? WP[4] : e < 1.3 ? WP[3] : WP[((e | 0) >> 2) % 2 + 1]; const m = ((q % 15) + 15) % 15; if (up > .3) { if (m < 3) c = m < 1 ? WP[3] : WP[2]; else if (m < 4) c = WP[4]; if (e > 4 && e < 5 && m > 3) c = WP[0]; } buf[i] = shade(c, nX > .4 ? .98 : nX < -.4 ? .6 : .84); if (up < .3 && nY > .2) buf[i] = shade(P[0], .62); continue;
      }
      let c = shade(tx(T, x, y), e < wall + 4 && (up > .2 || nX < -.3) ? .66 : .86); if (s < 6.4) { const m = ((u % 7) + 7) % 7; c = m < 1 ? shade(T.pal[0], .72) : shade(WP[hash2(u / 7 | 0, 3, 1) > .5 ? 1 : 2], s > 5.4 ? .72 : m < 2 ? 1 : .86); } buf[i] = c;
    }
  }
  // ── 다리: 널빤지(나무)·포장(돌)·침목(철교)·뜬다리. 옆면, 기둥, 물에 진 그늘까지 ──
  // ── 배 갑판(kind 'deck'): 걷는 네모(엔진이 아는 자리) 앞뒤에 뾰족한 뱃머리와 둥근 배꼬리를 덧붙여 배 한 척으로 그린다. f.bow 'b'|'a', f.style 'navy'|'cargo', f.no 뱃전 번호 ──
  const DK = {navy: {pl: ['#4a555e', '#56626c', '#5f6c76', '#6a7782'], lip: ['#2b343b', '#93a1ab', '#76848e'], side: ['#7d8b95', '#414d57', '#4b5963', '#38434c'], boot: ['#22272c', '#6d332b'], H: 26}, cargo: {pl: ['#5b4c3d', '#6d5b49', '#786653', '#86735e'], lip: ['#1f1d1e', '#8a7a66', '#5d5147'], side: ['#6a655e', '#2b2d31', '#33363a', '#24262a'], boot: ['#1d1a1a', '#6d3328'], H: 30}};
  for (const k in DK) for (const q of ['pl', 'lip', 'side', 'boot']) DK[k][q] = DK[k][q].map(hx);
  const DG = {0: '01110100011001110101110011000101110', 1: '00100011000010000100001000010001110', 2: '01110100010000100010001000100011111', 3: '11111000100010000010000011000101110', 4: '00010001100101010010111110001000010', 5: '11111100001111000001000011000101110', 6: '00110010001000011110100011000101110', 7: '11111000010001000100010000100001000', 8: '01110100011000101110100011000101110', 9: '01110100011000101111000010001001100'}, RSTC = hx('#7a4a36'), RAILC = [hx('#aebac1'), hx('#d9e0e0')], WHT = hx('#e9ede6');
  function deck(b, ox, oy) {
    const D = DK[b.f?.style === 'cargo' ? 'cargo' : 'navy'], cargo = D === DK.cargo, H = D.H, hw = b.half, bl = hw * 2.1, sl = hw * .78, L = b.L, back = b.f?.bow === 'a', cx = ox + 4 - b.ax, cy = oy + 4 - b.ay, uc = cx * b.dx + cy * b.dy, vc = -cx * b.dy + cy * b.dx, q0 = back ? L - uc : uc;
    if (q0 < -sl - 300 || q0 > L + bl + 16 || Math.abs(vc) > hw + 150) return;
    const inn = (u, v) => { const q = back ? L - u : u; let h = hw; if (q > L) { const t = (q - L) / bl; h = t >= 1 ? -9 : hw * (1 - t ** 1.9); } else if (q < 0) { const t = -q / sl; h = t >= 1 ? -9 : hw * Math.sqrt(1 - t ** 2.5); } return h - Math.abs(v); };
    const sg = Math.sign(b.dx) || 1, no = b.f?.no ? String(b.f.no) : '', tip = b.ax + b.dx * (back ? 0 : L), tx0 = back ? tip + 10 : tip - 10 - no.length * 12;
    for (let i = 0; i < 64; i++) {
      const x = ox + (i & 7) + .5, y = oy + (i >> 3) + .5, u = (x - b.ax) * b.dx + (y - b.ay) * b.dy, v = -(x - b.ax) * b.dy + (y - b.ay) * b.dx, e = inn(u, v), q = back ? L - u : u;
      const post = k => ((u + 1300) % 26) < 1.4 && k <= 10, line = k => k === 5 || k === 10;
      if (e > 0) {
        let c; dep[i] = 0;
        if (e < 1.2) c = D.lip[0]; else if (e < 3.4) c = v * b.dx - 0 < 0 || (Math.abs(b.dx) < .4 && v > 0) ? D.lip[1] : D.lip[2]; else if (e < 4.6) c = shade(D.pl[0], .62); else if (e < 9 && v * b.dx < 0) c = D.pl[0];
        else if (cargo) { const r = Math.floor((v + 900) / 7), m = (v + 900) - r * 7, j = hash2(r, 3, 6) * 60, n = Math.floor((u + 900 + j) / 58), w = hash2(n, r, 4); c = D.pl[m < 1 ? 0 : w < .3 ? 1 : w > .74 ? 3 : 2]; if ((u + 900 + j) % 58 < 1) c = shade(D.pl[0], .84); if (m >= 1 && m < 2 && w > .5) c = mul(c, 1.07); }
        else { const r = Math.floor((v + 900) / 26), m = (v + 900) - r * 26, uu = u + 900 + (r & 1) * 27, n = Math.floor(uu / 54), k = uu - n * 54, w = hash2(n, r, 7); c = D.pl[w < .24 ? 1 : w > .8 ? 3 : 2]; if (m < 1 || k < 1) c = D.pl[0]; else if (m < 2 || k < 2) c = mul(c, 1.09); else if ((m > 23 && m < 24.2 && (uu | 0) % 9 === 4) || (k > 51 && k < 52.2 && (v + 900 | 0) % 9 === 4)) c = D.pl[1];
          if (Math.abs(v) < 15 && u > 8 && u < L - 8) { c = shade(c, .86); if (Math.abs(v) > 13.6) c = D.pl[0]; else if (((x | 0) + (y | 0) * 2) % 5 === 0) c = D.pl[1]; }                                                       // 가운데 미끄럼막이 길
          const cu = ((u + 1300) % 156) - 78, cv = Math.abs(v) - hw * .58, cr = Math.hypot(cu, cv * 1.15); if (cr < 9) c = cr > 7.6 ? D.pl[0] : cr > 6.2 ? (cv * Math.sign(v) - cu * .4 < 0 ? shade(D.pl[3], 1.12) : D.pl[1]) : Math.abs(cv) < 1 && Math.abs(cu) < 4 ? D.pl[0] : D.pl[2]; else if (cr < 10.6 && cv * Math.sign(v) > 0) c = shade(c, .82); }
        if (e > 5) { const n = vnoise(x / 60, y / 40, s0 + 61) * .7 + vnoise(x / 17, y / 13, s0 + 62) * .4 + js(x, y) * .07; if (n > .52) c = mix(c, RSTC, n > .66 ? .30 : .17); else if (n < -.5) c = mul(c, n < -.66 ? .88 : .94); }
        let kd = 0; if ((e < 24 || q < 0) && inn(u + 11 * b.dy, v + 11 * b.dx) <= 0) { kd = 11; for (let k = 1; k <= 10; k++) if (inn(u + k * b.dy, v + k * b.dx) <= 0) { kd = k; break; } } const near = kd === 6 || kd === 11; if (kd > 10) kd = 0;      // 앞쪽 난간은 갑판 위로 서 있다
        if (Math.abs(b.dx) > .3) { if (near) c = RAILC[0]; else if (kd && post(kd)) c = RAILC[kd > 8 ? 1 : 0]; }
        buf[i] = c; continue;
      }
      const vs = v * sg; if (Math.abs(b.dx) > .3 && vs > -hw - 12 && vs < hw) { let ku = 0; for (let k = 1; k <= 10; k++) if (inn(u + k * b.dy, v + k * b.dx) > 0) { ku = k; break; } if (ku && (line(ku) || post(ku))) { buf[i] = post(ku) ? RAILC[ku > 8 ? 1 : 0] : RAILC[0]; continue; } }      // 뒤쪽 난간
      let k = 0; const st = q > L + bl - 16 || q < 10 - sl ? 1 : 4; if (vs > -hw && vs < hw + (H + 23) * Math.abs(b.dx) + 1) for (let s = st; s < H + 26; s += st) if (inn(u - s * b.dy, v - s * b.dx) > 0 || (s === 4 && [1, 2, 3].some(j => inn(u - j * b.dy, v - j * b.dx) > 0))) { k = s; for (let j = s - st + 1; j < s; j++) if (inn(u - j * b.dy, v - j * b.dx) > 0) { k = j; break; } if (k > H + 22) k = 0; break; }
      if (k && k <= H) {
        const uu = u - k * b.dy, un = ((uu + 1300) % 46), rs = vnoise(uu / 9, 3, s0 + 63) > .5 && k < 6 + 16 * hash2(uu | 0, 5, 3); dep[i] = 0; let c = k < 2 ? D.lip[0] : k < 4 ? D.side[0] : k > H - 1 ? shade(D.boot[1], .6) : k > H - 5 ? D.boot[1] : k > H - 7 ? D.boot[0] : un < 1 || k === 14 ? D.side[3] : D.side[hash2((uu + 1300) / 46 | 0, k > 14 ? 1 : 0, 8) > .5 ? 2 : 1];
        if (rs && k > 3 && k < H - 6) c = mix(c, RSTC, .55);
        const qq = back ? L - uu : uu; if (qq > L + 6) c = shade(c, 1 - Math.min(.22, (qq - L) / bl * .3));
        if (no && Math.abs(b.dx) > .7) { const gx = x - tx0, gy = k - 5, n = Math.floor(gx / 12), px = Math.floor((gx - n * 12) / 2), py = Math.floor(gy / 2); if (n >= 0 && n < no.length && px < 5 && py >= 0 && py < 7 && DG[no[n]]?.[py * 5 + px] === '1') c = WHT; }
        buf[i] = c; continue;
      }
      if (!onWater(x, y)) continue;
      const fo = vnoise(x / 11, y / 5, s0 + 64) + js(x, y) * .35; if (k && k < H + 7 && fo > -.55 + (k - H) * .16) { buf[i] = k < H + 4 || fo > .3 ? WHT : foam; continue; } if (!k && e > -5 && q < L + bl && fo > -.2 - e * .1) { buf[i] = foam; continue; }
      const t = L + bl - q, w = Math.abs(v - (v > 0 ? H * b.dx : 0)), sp = hw * Math.min(1, t / bl * 1.2) + 5 + t * .15;      // 뱃머리에서 갈라지는 물결과 배꼬리 뒤의 흰 물살
      const bw = 2 + 7 * Math.exp(-t / 150), bd = sp - w; if (t > 0 && t < 560 && bd > -2.5 && bd < bw && fo > -.62 + t / 520 + bd / bw * .35) buf[i] = bd < bw * .45 && t < 330 ? (fo > .1 ? WHT : foam) : foam; else if (t > 0 && t < 640 && bd >= 0 && bd < bw * 3.2 && fo > -.1 + t / 900) buf[i] = mul(buf[i], 1.17); else if (q < -sl * .6 && w < hw * .82 + (-q) * .05 && fo > .02 + (-q) / 420 + w / hw * .28) buf[i] = fo > .5 + (-q) / 700 ? foam : mul(buf[i], 1.2); else if (k) buf[i] = shade(buf[i], k < H + 14 ? .7 : .84);
    }
  }
  const PT = ['#2c302f', '#4d5450', '#5f6761', '#7f8880'].map(hx), PF = ['#23271c', '#3b412c', '#4d553a', '#5f6848', '#7f8862'].map(hx);
  function bridge(b, ox, oy) {
    const cx = ox + 4 - b.ax, cy = oy + 4 - b.ay, uc = cx * b.dx + cy * b.dy, vc = -cx * b.dy + cy * b.dx; if (uc < -12 || uc > b.L + 12 || Math.abs(vc) > b.half + 48) return;
    const hw = b.half, stone = /stone|concrete/.test(b.kind), railb = b.kind === 'rail', pont = b.kind === 'pontoon', H = railb ? 15 : stone ? 13 : pont ? 4 : 10, C = stone ? (X.city.dk ||= tone3(X.city, .80, .86, .95).pal) : X.city.pal, cut = (u, v) => { if (!b.gap) return false; const k = u + js(v * 1.5 | 0, 3) * 9; return k > b.gap[0] * b.L && k < b.gap[1] * b.L; };
    for (let i = 0; i < 64; i++) {
      const x = ox + (i & 7) + .5, y = oy + (i >> 3) + .5, u = (x - b.ax) * b.dx + (y - b.ay) * b.dy, v = -(x - b.ax) * b.dy + (y - b.ay) * b.dx;
      if (u >= 0 && u <= b.L && Math.abs(v) <= hw && !cut(u, v)) {
        const q = hw - Math.abs(v), un = u / 6 | 0; let c; dep[i] = 0;
        if (stone) {                                                                              // 콘크리트 다리: 이음매, 바퀴에 닳은 두 줄, 흙먼지, 실금, 난간 기둥
          const jt = ((u % 52) + 52) % 52, W2 = hw - 8, a = Math.abs(v), nn = vnoise(x / 34, y / 22, s0 + 71) * .7 + vnoise(x / 9, y / 8, s0 + 72) * .45; c = mix(C[2], C[nn > .42 ? 3 : nn < -.38 ? 1 : 2], .42);
          if (jt < 1) c = C[0]; else if (jt < 2) c = shade(C[3], .97); const wh = Math.abs(a - W2 * .42); if (wh < 6.5) c = mix(c, C[1], wh < 4 ? .5 : .28); const ds = Math.max(0, 1 - Math.min(u, b.L - u) / 46) + (a > W2 - 8 ? .32 : 0) + nn * .3; if (ds > .42 + js(x, y) * .16) c = mix(c, roadT.pal[2], Math.min(.62, ds * .6));
          if (Math.abs(vnoise(x / 26, y / 26, s0 + 73)) < .016 && hash2(x >> 5, y >> 5, 8) > .8) c = shade(C[0], .92);
          const sd = (v > 0 ? 1 : -1) * (b.dy * .8 - b.dx * .5) > 0, ue = Math.min(u, b.L - u), end = ue < 17, pw = end ? 15 : 11;      // sd: 햇빛을 등진 난간(다리 위로 그늘이 진다)
          if (q < pw) {                                                                          // 난간: 윗면은 밝고 안쪽 벽은 그늘. 44px 마다 낮은 기둥, 네 귀퉁이에 굵은 기둥
            const ps = ((u % 44) + 44) % 44, pst = end || ps < 9, top = pst ? pw - 3 : 7, cap = mix(C[3], WHT, pst ? .26 : .1); c = q < 1.1 ? shade(C[0], .5) : q < top ? (q < 2.2 || (sd ? q > top - 1.2 : q < 3.2) ? mul(cap, 1.06) : cap) : sd ? shade(C[0], q > pw - 1.2 ? .5 : .7) : shade(C[1], q > pw - 1.2 ? .62 : .88);
            if (end ? ue < 1.2 || (ue > 15.8) : ps < 1 || (ps > 8 && ps < 9)) c = shade(C[0], .62); else if (!pst && q > 1.1 && q < top && ((u | 0) % 11 === 0)) c = shade(cap, .9);
          } else if (sd && q < pw + 9) c = shade(c, q < pw + 6 ? .68 : .84); else if (q < pw + 13 && q > pw + 11.6) c = shade(C[0], .96);
        }
        else if (pont) {
          const m = ((u % 14) + 14) % 14, a = Math.abs(v), tr = a > hw * .30 && a < hw * .80; c = tr ? PT[m < 1.2 ? 0 : m < 2.4 ? 3 : hash2(u / 14 | 0, v > 0 ? 1 : 0, 4) > .6 ? 2 : 1] : WP[(u % 7 + 7) % 7 < 1 ? 4 : hash2(u / 7 | 0, 5, 2) < .3 ? 3 : 2];
          if (Math.abs(a - hw * .30) < .9 || Math.abs(a - hw * .80) < .9) c = PT[0]; if (q < 3) c = q < 1.2 ? PT[0] : v < 0 ? PT[3] : PT[1];
        } else { const h = hash2(un, 5, 2), m = u - un * 6; c = WP[m < 1 ? 4 : h < .22 ? 1 : h > .8 ? 3 : 2]; if (m > 1 && m < 2.1) c = mul(c, 1.1); if (hash2(un, v / 11 | 0, 9) > .93 && (v | 0) % 11 < 1) c = WP[4]; if (Math.abs(q - 9) < .7 && ((u | 0) % 6 === 3)) c = WP[4]; if (q < 5) { c = q < 1 ? WP[4] : q < 2.2 ? WP[3] : q > 4 ? shade(WP[0], .74) : WP[2]; if ((u | 0) % 40 < 1.5) c = WP[4]; } if (railb) c = shade(c, .74); }
        if (b.gap) { const e = Math.min(Math.abs(u - b.gap[0] * b.L), Math.abs(u - b.gap[1] * b.L)); if (e < 22 && hash2(x >> 1, y >> 1, 6) < .5 - e / 44) c = shade(c, .45); }
        if (LR.length && railb) { const r = Math.abs(Math.abs(v) - 10.5), t = ((u % 11) + 11) % 11; if (r < 1.1) c = RS; else if (r < 2.1) c = RD; else if (Math.abs(v) < 17) c = t < 5 ? (t < 1 ? RTL : t < 4 ? RT : shade(RT, .6)) : shade(C[0], .42); }
        buf[i] = c; continue;
      }
      if (pont && onWater(x, y) && u > -6 && u < b.L + 6) {                                   // 뜬 배: 다리 양옆으로 코가 나온다
        const pu = ((u + 1300) % 46) - 23, vv = v - 3 * b.dx, uu = pu + 3 * b.dy, len = hw + 19, t = Math.abs(vv) / len, half = t >= 1 ? -1 : 10.5 * (1 - Math.max(0, (t - .72) / .28) ** 2) , e = half - Math.abs(uu), v2 = vv - 6 * b.dx, u2 = uu + 6 * b.dy, t2 = Math.abs(v2) / len, e2 = (t2 >= 1 ? -1 : 10.5 * (1 - Math.max(0, (t2 - .72) / .28) ** 2)) - Math.abs(u2);
        if (!cut(u, 0)) { if (e > 0) { dep[i] = 0; buf[i] = e < 1.2 ? PF[0] : e < 3.6 ? (uu * b.dx - vv * b.dy < 0 ? PF[4] : PF[1]) : t > .8 && t < .84 ? PF[0] : hash2(x >> 1, y >> 1, 3) > .93 ? PF[1] : e < 6 ? PF[3] : PF[2]; continue; } if (e2 > 0) { dep[i] = 0; buf[i] = PF[0]; continue; } if (e2 > -2.4 && js(x, y) > -.3) { buf[i] = foam; continue; } }
      }
      let k = 0; for (let s = 1; s <= 40; s++) { const uu = u - s * b.dy, vv = v - s * b.dx; if (uu >= 0 && uu <= b.L && Math.abs(vv) <= hw && !cut(uu, vv)) { k = s; break; } }      // 위쪽 픽셀이 다리 안이면 옆면이거나 그늘
      if (!k) continue; const wet = onWater(x, y) || (F.ice && sample(F.ice, x, y) > 0), uu = u - k * b.dy; if (!wet && k > 5) continue; const pier = ((uu + 20) % 68 + 68) % 68;
      if (k <= H) { dep[i] = 0; buf[i] = stone ? (k < 2 ? shade(C[2], .9) : k === H ? shade(C[0], .55) : shade(C[1], .74)) : railb ? (k < 2 ? hx('#8a8f8c') : (uu | 0) % 9 < 1 || k === H ? hx('#2c2f33') : hx('#4a4f53')) : k < 2 ? WP[1] : k === H ? WP[4] : shade(WP[0], (uu | 0) % 24 < 2 ? .7 : .92); }
      else if (wet && !pont && pier < (stone ? 16 : 8) && k < H + (stone ? 24 : 20)) { const P = stone || railb ? C : WP; dep[i] = 0; buf[i] = pier < 1.5 ? shade(P[2], .9) : pier > (stone ? 14 : 6) ? shade(P[0], .6) : shade(P[1], .74); if (k > H + (stone ? 21 : 17)) buf[i] = foam; }
      else if (wet && k < H + 22) buf[i] = shade(buf[i], k < H + 14 ? .68 : .82);
    }
  }

  // ── 밧줄 ── {t:'rope', a, b, sag?}: 물 위로 늘어진 굵은 밧줄 한 가닥. 그림자와 물에 닿아 튀는 자리까지
  const ROPE = new Map();
  for (const f of M.map?.features || []) if (f.t === 'rope') {
    const [ax, ay, ex, ey] = [...f.a, ...f.b].map(v => v * 32), steps = Math.ceil(Math.hypot(ex - ax, ey - ay) * 1.3), sag = f.sag ?? 12, once = new Set(), [C0, C1, C2, C3, C4, CW, CS] = ['#3f2d1a', '#8a6b3f', '#ab8b56', '#cbb07a', '#e4d09f', '#e2f0f1', '#16242e'].map(hx);
    const put = (x, y, c, k = 1) => { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= W0 || y >= H0) return; if (k < 1) { const q = y * W0 + x; if (once.has(q)) return; once.add(q); } const key = (y >> 3) * nx + (x >> 3); let l = ROPE.get(key); if (!l) ROPE.set(key, l = []); l.push([(y & 7) * 8 + (x & 7), c, k]); };
    const on = t => [ax + (ex - ax) * t + Math.sin(t * 11) * 1.6, ay + (ey - ay) * t + sag * 4 * t * (1 - t) + Math.sin(t * 17 + 1) * 1.2];
    for (let i = 0; i <= steps; i++) { const [x, y] = on(i / steps); put(x + 2, y + 7, CS, .34); put(x + 2, y + 8, CS, .34); }
    for (const t of [.24, .46, .69]) { const [x, y] = on(t); for (const [u, v] of [[-13, 7], [-12, 7], [-10, 5], [-9, 5], [-8, 4], [-5, 6], [-4, 7], [-3, 7], [2, 8], [3, 7], [5, 6], [8, 4], [9, 5], [10, 5], [12, 7], [13, 7], [-7, -5], [-6, -6], [6, -6], [7, -5]]) put(x + u, y + v, CW, .85); }
    for (let i = 0; i <= steps; i++) { const [x, y] = on(i / steps); put(x, y - 2, C0); put(x, y + 2, C0); }
    for (let i = 0; i <= steps; i++) { const [x, y] = on(i / steps), w = (i / 1.3 | 0) % 6; put(x, y - 1, w < 2 ? C2 : w === 4 ? C4 : C3); put(x, y, w > 3 ? C3 : w < 1 ? C1 : C2); put(x, y + 1, w > 4 || w < 2 ? C1 : C2); }
  }
  function block(bx, by) {                                   // 8x8 조각 하나: 아래 겹부터 차례로
    const ox = bx * 8, oy = by * 8; let i; dep.fill(0);
    const own = f0 === 'city' ? slab : f0 === 'rock' ? rocky : null; if (own) for (i = 0; i < 64; i++) buf[i] = own(ox + (i & 7), oy + (i >> 3)); else for (i = 0; i < 64; i++) buf[i] = tx(base, ox + (i & 7), oy + (i >> 3));
    const n = vnoise(ox / 170, oy / 130, s0 + 1) * .7 + vnoise(ox / 64, oy / 50, s0 + 2) * .3; if (Math.abs(n) > .2) for (i = 0; i < 64; i++) { const x = ox + (i & 7), y = oy + (i >> 3), m = vnoise(x / 170, y / 130, s0 + 1) * .7 + vnoise(x / 64, y / 50, s0 + 2) * .3 + js(x, y) * .05; if (m > .3) buf[i] = f0 === 'grass' ? mix(mul(buf[i], m > .44 ? 1.075 : 1.045), DRY, m > .44 ? .13 : .07) : mul(buf[i], 1.035); else if (m < -.3) buf[i] = mul(buf[i], m < -.46 ? .915 : .955); }      // 넓고 옅은 얼룩(풀밭은 마른 풀빛)
    if (F.wear) patch('wear', WT, bx, by, f0 === 'city' ? {hard: 1, amp: 1.2} : {amp: 3.2, soft: f0 === 'snow' ? shade(X.snow.pal[1], .97) : mix(WT.pal ? WT.pal[2] : DRY, DRY, .5)});
    if (LW.length) for (const [l, s] of near(LW, bx, by, 16)) wheels(l, s, ox, oy);
    for (const a of areas) { const k = a.slice(5), h = k === 'city'; patch(a, texOf(k), bx, by, {hard: h, amp: h ? .3 : 1.7}); }
    if (F.wearC) patch('wearC', WTC, bx, by, snowy ? {amp: 2.4} : {hard: 1, amp: 1.2});
    if (F.forest) eachPx('forest', bx, by, -4, (i, d, x, y) => { const e = d + js(x, y) * 3 + jg(x, y) * 2; if (e > 0) buf[i] = snowy ? shade(buf[i], e < 9 ? .98 : .96) : shade(buf[i], e < 9 ? .955 : .91); });
    if (F.ash) eachPx('ash', bx, by, -44, (i, d, x, y) => { const e = d + vnoise(x / 84, y / 62, s0 + 191) * 26 + vnoise(x / 27, y / 21, s0 + 192) * 9 + js(x, y) * 5 + js(x >> 2, y >> 2) * 9; if (e > 0) { const c = tx(snowy ? X.dirt : X.soil, x, y); buf[i] = e < 5 ? mix(buf[i], c, .55) : e < 26 + js(x >> 3, y >> 3) * 20 ? c : mix(c, X.ash.pal[1], .45); } });
    if (F.paddy) paddy(bx, by);
    if (F.road) { const town = !paved && F.area_city; patch('road', roadT, bx, by, paved ? {hard: 1, amp: 0, curb: f0 === 'city'} : {half: roadW / 2, snow: RN, clip: town ? -1 : 0}); if (town) patch('road', X.cobble, bx, by, {hard: 1, amp: 0, curb: 1, clip: 1}); }
    if (F.rail && LRR.length) eachPx('rail', bx, by, -3, (i, d0, x, y) => { if (LTR.length && sample(F.road, x, y) > 20) return; const d = d0 + js(x, y) * 2.2; if (d < -1.4) return; buf[i] = d < 0 ? shade(F.area_city && sample(F.area_city, x, y) > 0 ? CP[0] : lip[0], .8) : d < 3 ? shade(tx(X.gravel, x, y), G[1] > .2 ? .82 : 1.05) : tx(X.gravel, x, y); });
    if (F.ford) ramp(bx, by); for (const k of ['stream', 'river', 'sea', 'ice']) if (F[k]) waterPx(k, bx, by);
    hill.forEach((k, q) => ledge(k, bx, by, q));
    if (LC.length) for (const [l, s] of near(LC, bx, by, 48)) cliff(l, s, ox, oy);
    if (LS.length) for (const [l, s] of near(LS, bx, by, 26)) seawall(l, s, ox, oy);
    if (LRR.length) for (const [l, s] of near(LRR, bx, by, 26)) tracks(l, s, ox, oy); if (LTR.length) for (const [l, s] of near(LTR, bx, by, 40)) tram(l, s, ox, oy);
    if (LT.length) trench(bx, by, ox, oy);
    for (const b of BR) (b.kind === 'deck' ? deck : bridge)(b, ox, oy);
    const rp = ROPE.size && ROPE.get(by * nx + bx); if (rp) for (const [i, c, k] of rp) buf[i] = k < 1 ? mix(buf[i], c, k) : c;
  }

  // ── 작은 꾸밈: 풀 포기, 꽃, 자갈 … 움직이지 않으므로 땅에 바로 찍는다 ──
  const stamps = [], Rd = rng(seed * 3 + 1), has = id => !!assets?.index?.props?.[id], add = (id, x, y) => { if (has(id)) stamps.push([id, Math.round(x), Math.round(y)]); };
  const DEC = {grass: {summer: ['tuft_a', 'tuft_b', 'tuft_a', 'tuft_c', 'flower_w', 'flower_y', 'pebble_a', 'clover'], spring: ['tuft_a', 'tuft_c', 'flower_p', 'flower_w', 'flower_y', 'clover'], autumn: ['tuft_au_a', 'tuft_au_b', 'leaf_a', 'leaf_b', 'pebble_a', 'tuft_au_a', 'tuft_au_b', 'leaf_a', 'pebble_b', 'tuft_au_a', 'pampas'], winter: ['tuft_wi_a', 'tuft_wi_b', 'pebble_a']}[season], dirt: ['pebble_a', 'pebble_b', 'crack_a'], road: ['pebble_a', 'pebble_b'], snow: ['tuft_sn_a', 'tuft_sn_b', 'pebble_sn', 'dent_a'], mud: ['puddle_a', 'pebble_b'], rock: ['pebble_b', 'pebble_a', 'crack_a'], beach: ['shell_a', 'pebble_a', 'driftwood'], sand: ['pebble_a'], city: ['litter_a', 'litter_b', 'crack_a'], ice: ['crack_i']};
  const den = map.decor ?? 1; for (let y = 0; y < H0; y += 44) for (let x = 0; x < W0; x += 44) {
    const px = x + Rd() * 40, py = y + Rd() * 40, t = M.typeAt(px, py), list = DEC[t], q = Rd(), clump = vnoise(px / 130, py / 130, seed + 40) * .5 + .5, id = list && list[Rd() * list.length | 0]; if (!list || q > (t === 'grass' || t === 'snow' ? .06 + clump * clump * .42 : .16) * den || (F.paddy && sample(F.paddy, px, py) > -6) || M.sd('trench', px, py) < 16 || M.sd('river', px, py) < 12 || M.sd('road', px, py) < (t === 'road' ? -99 : 8)) continue;
    add(id, px, py); if (Rd() < .22) add(id, px + 9 + Rd() * 10, py + Rd() * 12 - 6);
  }
  const free = (x, y, m = 14) => x > 8 && y > 8 && x < W0 - 8 && y < H0 - 8 && M.sd('river', x, y) > m && M.sd('sea', x, y) > m && M.sd('ice', x, y) > m && M.sd('trench', x, y) > 18 && M.sd('road', x, y) > 5 && M.sd('rail', x, y) > 8 && !(F.paddy && sample(F.paddy, x, y) > -8);
  const CL = {grass: [['flower_w', 6], ['flower_y', 6], ['tuft_a', 5], ['tuft_au_a', 4], ['pebble_a', 4], ['pebble_c', 3], [season === 'autumn' ? 'leaf_a' : 'clover', 5]], dirt: [['tuft_au_a', 4], ['pebble_b', 5], ['pebble_c', 3], ['litter_a', 2]], snow: [['tuft_sn_a', 4], ['pebble_sn', 4], ['pebble_c_snow', 3]], city: [['litter_a', 3], ['pebble_b', 5], ['litter_b', 3]]}[f0];
  if (CL && den) for (let y = 0; y < H0; y += 150) for (let x = 0; x < W0; x += 190) { const cx = x + Rd() * 180, cy = y + Rd() * 140, [id, n] = CL[Rd() * CL.length | 0], m = Rd() < .4 ? 0 : n * .6 + Rd() * 2.4 | 0; for (let k = 0; k < m; k++) { const a = Rd() * 6.28, r = Math.sqrt(Rd()) * (12 + n * 4), qx = cx + Math.cos(a) * r * 1.2, qy = cy + Math.sin(a) * r * .8; if (free(qx, qy) && !(F.area_city && sample(F.area_city, qx, qy) > -8)) add(id, qx, qy); } }
  if (F.wear && f0 !== 'city') for (let k = 0; k < W0 * H0 / 9500; k++) { const x = Rd() * W0, y = Rd() * H0, d = sample(F.wear, x, y); if (d > -5 && d < 4 && free(x, y)) add(Rd() < .55 ? (f0 === 'snow' ? 'tuft_sn_a' : Rd() < .5 ? 'tuft_au_a' : 'tuft_b') : Rd() < .6 ? 'pebble_a' : 'pebble_b', x, y); else if (d > 12 && Rd() < .16 && free(x, y)) add(Rd() < .7 ? 'pebble_b' : 'crack_a', x, y); }      // 닳은 자리 둘레의 마른 풀과 자갈
  for (const c of M.craters || []) add('decal_crater_' + (c.r < 17 ? 's' : c.r < 28 ? 'm' : 'l') + (snowy ? '_snow' : ''), c.x, c.y);
  if ((F.river || F.stream) && !beach) for (let k = 0; k < W0 * H0 / 5200; k++) { const x = Rd() * W0, y = Rd() * H0, d = Math.max(F.river ? sample(F.river, x, y) : -99, F.stream ? sample(F.stream, x, y) : -99); if (d > -7 && d < 3 && !BR.some(b => inBridge(b, x, y) || inBridge(b, x, y - 20))) add((season === 'winter' || season === 'autumn' ? 'reed_au_' : 'reed_') + 'ab'[Rd() * 2 | 0], x, y + (Math.max(F.river ? sample(F.river, x, y - 12) : -99, F.stream ? sample(F.stream, x, y - 12) : -99) > d ? 9 : 0)); }      // 가까운 둑(물이 북쪽): 강이 9px 낮으므로 둑 위로 내려 심는다
  stamps.sort((a, b) => a[2] - b[2]);
  if (assets?.add) await assets.add({props: [...new Set(stamps.map(s => s[0]))]});
  // 눈 덮인 싸움터에서는 소품도 눈 쌓인 그림으로 바꾼다(엔진이 따로 할 일 없음). 다음 전투가 눈 없는 땅이면 되돌린다
  if (assets?.index?.props) { assets.variant = snowy ? '_snow' : ''; if (snowy) await assets.add({props: [...new Set([...M.props.flatMap(p => [p.id, p.def?.broken]), ...(assets._props?.keys() || [])])].filter(id => id && assets.index.props[id])}); }

  const softAt = (x, y) => SOFT[M.typeAt(x, y)] ?? 60;
  const GR = {
    w: W0, h: H0, M, type: M.type, level: M.level, TYPES, props: M.props, stamps, typeAt: M.typeAt, levelAt: M.levelAt,
    decalPal: t => { const p = (t === 'road' ? roadT : texOf(t)).pal; return {dark: p[0], mid: p[1], light: p[2]}; },
    paint(ctx, X0, Y0, W, H, {mask = null} = {}) {
      const im = ctx?.createImageData(W, H), out = im && new Uint32Array(im.data.buffer), mm = mask?.createImageData(W, H), mo = mm && new Uint32Array(mm.data.buffer), bx0 = Math.floor(X0 / 8), by0 = Math.floor(Y0 / 8), bx1 = Math.floor((X0 + W - 1) / 8), by1 = Math.floor((Y0 + H - 1) / 8);
      for (let by = by0; by <= by1; by++) for (let bx = bx0; bx <= bx1; bx++) {
        block(Math.max(0, Math.min(nx - 2, bx)), Math.max(0, Math.min(ny - 2, by))); const s = mo ? softAt(bx * 8 + 4, by * 8 + 4) : 0;
        for (let y = 0, i = 0; y < 8; y++) { const py = by * 8 + y - Y0; if (py < 0 || py >= H) { i += 8; continue; } for (let x = 0; x < 8; x++, i++) { const qx = bx * 8 + x - X0; if (qx < 0 || qx >= W) continue; const k = py * W + qx; if (out) out[k] = buf[i]; if (mo) mo[k] = (255 << 24 | (dep[i] ? 0 : s) << 8 | dep[i]) >>> 0; } }
      }
      if (im) { ctx.putImageData(im, 0, 0); if (assets) for (const [id, x, y] of stamps) if (x > X0 - 64 && x < X0 + W + 64 && y > Y0 - 40 && y < Y0 + H + 64) assets.draw(ctx, assets.prop(id), x - X0, y - Y0); }
      if (mm) mask.putImageData(mm, 0, 0);
    },
    paintMask(ctx, x, y, w, h) { GR.paint(null, x, y, w, h, {mask: ctx}); },
  };
  return GR;
}
