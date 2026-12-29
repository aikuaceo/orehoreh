// 방어선 — 전장 만들기. 스테이지의 지형 목록(features)을 읽어 지형 격자, 언덕 단, 소품, 다리, 길찾기 격자를 만든다.
// DOM 을 쓰지 않으므로 Node 에서도 똑같이 돈다. 땅 그림(assets/ground/paint.js)도 이 결과를 받아 그리면 물리와 정확히 맞는다.
//   const M = buildMap(stage.map);
//   M.w,M.h(px) M.cs(8) M.gw,M.gh M.type(Uint8Array: TYPES 번호) M.level(0~3) M.typeAt(x,y) M.levelAt(x,y)
//   M.sd(name,x,y)  그 지형 가장자리까지의 거리(안쪽이 음수). name: river sea road rail trench hill1 hill2 hill3 paddy forest cliff crater
//   M.lines / M.polys / M.bridges / M.props
import {TAU, clamp, segDist2, lineDist, inPoly, bbox, smoothLine, segments, polyArea} from './geo.js';
import {Rng, fbm, vnoise} from './rng.js';
import {propDef, HULL} from './propdefs.js';

export const T = 32, CS = 8, NS = 16;                       // 타일, 지형 격자, 길찾기 격자 한 칸(px)
export const TYPES = ['grass', 'dirt', 'sand', 'mud', 'snow', 'ice', 'rock', 'city', 'paddy', 'shallow', 'deep', 'trench', 'bridge', 'road', 'rail', 'beach', 'cliff'];
export const TI = Object.fromEntries(TYPES.map((t, i) => [t, i]));
// 지형마다 마찰(mu: 가속·멈춤 능력), 속도 배수, 길찾기 비용(10 = 보통), 먼지 색 이름
export const TERRAIN = {
  grass:{mu:1, spd:1, cost:10, dust:'dirt'}, dirt:{mu:1, spd:1.02, cost:10, dust:'dirt'}, sand:{mu:.8, spd:.84, cost:12, dust:'sand'}, mud:{mu:.55, spd:.66, cost:16, dust:'mud'},
  snow:{mu:.7, spd:.82, cost:12, dust:'snow'}, ice:{mu:.25, spd:.95, cost:12, dust:'snow'}, rock:{mu:1, spd:.9, cost:12, dust:'stone'}, city:{mu:1.05, spd:1.04, cost:9, dust:'stone'},
  paddy:{mu:.55, spd:.62, cost:17, dust:'mud'}, shallow:{mu:.5, spd:.5, cost:24, dust:'water'}, deep:{mu:.3, spd:.3, cost:0, dust:'water'}, trench:{mu:.95, spd:.86, cost:12, dust:'dirt'},
  bridge:{mu:1, spd:1, cost:10, dust:'wood'}, road:{mu:1.05, spd:1.08, cost:8, dust:'dirt'}, rail:{mu:.95, spd:.94, cost:11, dust:'stone'}, beach:{mu:.8, spd:.82, cost:12, dust:'sand'}, cliff:{mu:1, spd:.3, cost:0, dust:'stone'},
};
export const TERR = TYPES.map(t => TERRAIN[t]);

const HOUSES = {choga: ['choga_a', 'choga_b', 'choga_c'], giwa: ['giwa_a', 'giwa_b'], shop: ['shop_a', 'shop_b'], office: ['office_a'], ruin: ['choga_ruin', 'giwa_ruin'], mixed: ['choga_a', 'choga_b', 'giwa_a', 'choga_c']};

export function buildMap(map, {seed = map.seed || 1, season = map.season || 'summer'} = {}) {
  const w = map.w * T, h = map.h * T, gw = map.w * (T / CS), gh = map.h * (T / CS), N = gw * gh, R = new Rng(seed * 7919 + 13), F = map.features || [];
  const base = map.base in TI ? map.base : 'grass', type = new Uint8Array(N).fill(TI[base]), level = new Uint8Array(N), flags = new Uint8Array(N);
  const M = {w, h, cs: CS, ns: NS, gw, gh, tw: map.w, th: map.h, seed, season, base, type, level, flags, TYPES, lines: [], polys: [], bridges: [], props: [], sds: {}, map};
  const px = p => [p[0] * T, p[1] * T], pxs = a => a.map(px);
  const at = (x, y) => clamp(y / CS | 0, 0, gh - 1) * gw + clamp(x / CS | 0, 0, gw - 1);
  M.at = at; M.typeAt = (x, y) => TYPES[type[at(x, y)]]; M.levelAt = (x, y) => level[at(x, y)];

  // ── 거리장: 이름마다 하나. 칸 가운데에서 잰 값. 여러 개가 겹치면 작은 쪽
  const grid = name => M.sds[name] ||= new Float32Array(N).fill(1e4);
  const wob = (x, y, a, s) => (fbm(x / 46, y / 46, s, 2) - .5) * 2 * a + (vnoise(x / 15, y / 15, s + 5) - .5) * a * .6;   // 가장자리를 자연스럽게 흔든다
  function addLine(name, pts, half, amp, salt, vary = 0) {                      // 굵은 선
    const G = grid(name), pad = 72;
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], hw = half * (1 + vary * (vnoise(i * .13, salt, seed) - .5) * 2), x0 = Math.max(0, Math.floor((Math.min(a[0], b[0]) - hw - pad) / CS)), x1 = Math.min(gw - 1, Math.ceil((Math.max(a[0], b[0]) + hw + pad) / CS)), y0 = Math.max(0, Math.floor((Math.min(a[1], b[1]) - hw - pad) / CS)), y1 = Math.min(gh - 1, Math.ceil((Math.max(a[1], b[1]) + hw + pad) / CS));
      for (let j = y0; j <= y1; j++) for (let k = x0; k <= x1; k++) { const d = Math.sqrt(segDist2((k + .5) * CS, (j + .5) * CS, a[0], a[1], b[0], b[1])) - hw; const o = j * gw + k; if (d < G[o]) G[o] = d; }
    }
    if (amp) M._amp = (M._amp || []).concat([[name, amp, salt]]);
  }
  function addPoly(name, pts, amp, salt) {                                      // 다각형
    const G = grid(name), [bx0, by0, bx1, by1] = bbox(pts), pad = 72, x0 = Math.max(0, Math.floor((bx0 - pad) / CS)), x1 = Math.min(gw - 1, Math.ceil((bx1 + pad) / CS)), y0 = Math.max(0, Math.floor((by0 - pad) / CS)), y1 = Math.min(gh - 1, Math.ceil((by1 + pad) / CS)), n = pts.length;
    for (let j = y0; j <= y1; j++) for (let k = x0; k <= x1; k++) {
      const x = (k + .5) * CS, y = (j + .5) * CS; let d = 1e18; for (let i = 0, q = n - 1; i < n; q = i++) d = Math.min(d, segDist2(x, y, pts[q][0], pts[q][1], pts[i][0], pts[i][1]));
      d = Math.sqrt(d); if (inPoly(x, y, pts)) d = -d; const o = j * gw + k; if (d < G[o]) G[o] = d;
    }
    if (amp) M._amp = (M._amp || []).concat([[name, amp, salt]]);
  }
  const closed = f => smoothLine(pxs(f.poly), 22, f.sharp !== true && f.poly.length > 3), S = i => seed * 31 + i * 101;

  // ── 1) 선과 면을 모은다
  F.forEach((f, i) => {
    const pts = f.pts && pxs(f.pts), W = (f.w || 0) * T;
    switch (f.t) {
      case 'river': case 'stream': { const p = smoothLine(pts, 16), hw = (W || (f.t === 'stream' ? 48 : 160)) / 2, nm = f.ice ? 'ice' : f.shallow || f.t === 'stream' ? 'stream' : 'river'; addLine(nm, p, hw, Math.min(10, hw * .3), S(i), f.t === 'stream' ? .3 : .12); M.lines.push({t: 'river', pts: p, w: hw * 2, shallow: nm === 'stream', ice: !!f.ice, f}); break; }
      case 'sea': case 'lake': { const p = closed(f); addPoly(f.ice ? 'ice' : f.shallow ? 'stream' : f.t === 'lake' ? 'river' : 'sea', p, 9, S(i)); M.polys.push({t: f.t, pts: p, ice: !!f.ice, f}); break; }
      case 'road': case 'path': { const p = smoothLine(pts, 16), hw = (W || (f.t === 'path' ? 40 : 72)) / 2; addLine('road', p, hw, 4.5, S(i), .06); M.lines.push({t: 'road', pts: p, w: hw * 2, kind: f.kind || (base === 'city' ? 'paved' : 'dirt'), f}); break; }
      case 'rail': { const p = smoothLine(pts, 16); addLine('rail', p, 25, 2, S(i)); M.lines.push({t: 'rail', pts: p, w: 50, f}); break; }
      case 'trench': { const hw = (W || 34) / 2; addLine('trench', pts, hw, 1.5, S(i)); M.lines.push({t: 'trench', pts, w: hw * 2, f}); break; }
      case 'cliff': { const p = smoothLine(pts, 16); addLine('cliff', p, W ? W / 2 : 13, 3, S(i)); M.lines.push({t: 'cliff', pts: p, w: W || 26, h: f.h || 40, f}); break; }
      case 'seawall': { addLine('cliff', pts, 9, 0, S(i)); M.lines.push({t: 'seawall', pts, w: 18, h: f.h || 26, f}); break; }
      case 'hill': { const p = closed(f), lv = clamp(f.lv || 1, 1, 3); addPoly('hill' + lv, p, f.sharp ? 0 : 11, S(i)); M.polys.push({t: 'hill', pts: p, lv, steep: !!f.steep, f}); break; }
      case 'paddy': { const p = f.sharp === false ? closed(f) : pxs(f.poly); addPoly('paddy', p, 2, S(i)); M.polys.push({t: 'paddy', pts: p, ang: f.ang || 0, f}); break; }
      case 'forest': { const p = closed(f); addPoly('forest', p, 10, S(i)); M.polys.push({t: 'forest', pts: p, kind: f.kind || 'pine', density: f.density ?? .5, f}); break; }
      case 'area': { const p = closed(f), k = TI[f.kind] !== undefined ? f.kind : 'dirt'; addPoly('area_' + k, p, 8, S(i)); M.polys.push({t: 'area', pts: p, kind: k, f}); break; }
      case 'crater': { const p = f.poly ? closed(f) : null; if (p) { addPoly('crater', p, 14, S(i)); M.polys.push({t: 'crater', pts: p, density: f.density ?? .5, f}); } break; }
      case 'ford': { const a = px(f.a), b = px(f.b); addLine('ford', [a, b], (W || 96) / 2, 6, S(i)); M.lines.push({t: 'ford', pts: [a, b], w: W || 96, f}); break; }
      case 'bridge': { const a = px(f.a), b = px(f.b), hw = (W || 96) / 2; M.bridges.push({ax: a[0], ay: a[1], bx: b[0], by: b[1], w: hw * 2, kind: f.kind || 'wood', ang: Math.atan2(b[1] - a[1], b[0] - a[0]), len: Math.hypot(b[0] - a[0], b[1] - a[1]), id: f.id || 'bridge' + M.bridges.length, broken: !!f.broken, f: {...f}}); break; }      // f 는 사본: 싸우는 중에 끊어도 판 자료는 그대로('다시 하기')
    }
  });
  // 가장자리 흔들기: 거리장마다 한 번씩
  const done = new Set(); for (const [name, amp, salt] of M._amp || []) { if (done.has(name)) continue; done.add(name); const G = M.sds[name]; for (let j = 0, o = 0; j < gh; j++) for (let k = 0; k < gw; k++, o++) if (G[o] < 60) G[o] += wob((k + .5) * CS, (j + .5) * CS, amp, salt); }
  delete M._amp;

  // 거리장 읽기(네 칸 사이를 부드럽게)
  M.sd = (name, x, y) => {
    const G = M.sds[name]; if (!G) return 1e4; const fx = clamp(x / CS - .5, 0, gw - 1.001), fy = clamp(y / CS - .5, 0, gh - 1.001), i = fx | 0, j = fy | 0, u = fx - i, v = fy - j, o = j * gw + i;
    return (G[o] * (1 - u) + G[o + 1] * u) * (1 - v) + (G[o + gw] * (1 - u) + G[o + gw + 1] * u) * v;
  };

  // ── 2) 지형 종류를 아래에서 위로 덮는다
  const cover = (name, fn) => { const G = M.sds[name]; if (G) for (let o = 0; o < N; o++) if (G[o] < 0) fn(o, G[o]); };
  for (const t of TYPES) cover('area_' + t, o => { type[o] = TI[t]; });
  cover('crater', o => { if (type[o] === TI.grass || type[o] === TI.snow) type[o] = TI.dirt; });
  cover('paddy', o => { type[o] = TI.paddy; });
  const water = (o, d) => { type[o] = d > -14 ? TI.shallow : TI.deep; };
  cover('sea', (o, d) => { type[o] = d > -44 ? TI.shallow : TI.deep; }); cover('river', water); cover('stream', o => { type[o] = TI.shallow; }); cover('ice', o => { type[o] = TI.ice; });
  cover('ford', o => { if (type[o] === TI.deep) type[o] = TI.shallow; });
  const wet = t => t === TI.deep || t === TI.shallow || t === TI.ice;
  cover('road', o => { if (!wet(type[o])) type[o] = TI.road; }); cover('rail', o => { if (!wet(type[o])) type[o] = TI.rail; });
  cover('trench', o => { if (!wet(type[o])) type[o] = TI.trench; }); cover('cliff', o => { type[o] = TI.cliff; });
  for (let lv = 1; lv <= 3; lv++) cover('hill' + lv, o => { level[o] = Math.max(level[o], lv); });
  // 낮은 단이 높은 단을 감싸도록: 2단 안에 있으면 1단도 있는 것으로 본다(거리장도 맞춘다)
  for (let lv = 2; lv >= 1; lv--) { const up = M.sds['hill' + (lv + 1)]; if (up) { const lo = grid('hill' + lv); for (let o = 0; o < N; o++) if (up[o] < 1e3) lo[o] = Math.min(lo[o], up[o] + 26); for (let o = 0; o < N; o++) if (lo[o] < 0) level[o] = Math.max(level[o], lv); } }
  // 다리
  M.onBridge = (x, y) => { for (const b of M.bridges) { if (b.broken) continue; const dx = x - b.ax, dy = y - b.ay, c = Math.cos(b.ang), s = Math.sin(b.ang), u = dx * c + dy * s, v = -dx * s + dy * c; if (u > -4 && u < b.len + 4 && Math.abs(v) < b.w / 2) return b; } return null; };
  M.stampBridge = b => { const under = b.under ||= new Map(), was = o => { if (!under.has(o)) under.set(o, type[o]); return under.get(o); }; const p = b.len / 2 + b.w; for (let j = Math.max(0, ((Math.min(b.ay, b.by) - p) / CS) | 0); j < Math.min(gh, (Math.max(b.ay, b.by) + p) / CS); j++) for (let i = Math.max(0, ((Math.min(b.ax, b.bx) - p) / CS) | 0); i < Math.min(gw, (Math.max(b.ax, b.bx) + p) / CS); i++) { const x = (i + .5) * CS, y = (j + .5) * CS, dx = x - b.ax, dy = y - b.ay, c = Math.cos(b.ang), s = Math.sin(b.ang), u = dx * c + dy * s, v = -dx * s + dy * c; if (u > -6 && u < b.len + 6 && Math.abs(v) < b.w / 2 - 1) { const o = j * gw + i, t0 = was(o); type[o] = b.broken ? (wet(t0) ? t0 : TI.dirt) : TI.bridge; } } };
  M.bridges.forEach(M.stampBridge);

  // 언덕 비탈: 단이 바뀌는 곳. flags 1 = 비탈
  for (let j = 1; j < gh - 1; j++) for (let i = 1; i < gw - 1; i++) { const o = j * gw + i, l = level[o]; if (level[o - 1] !== l || level[o + 1] !== l || level[o - gw] !== l || level[o + gw] !== l) flags[o] |= 1; }
  // 가파른 언덕(steep): 길이 지나는 곳 말고는 오르지 못한다
  for (const p of M.polys) if (p.t === 'hill' && p.steep) { const G = M.sds['hill' + p.lv], rd = M.sds.road, B = bbox(p.pts), L = [...p.pts, p.pts[0]], i0 = Math.max(0, (B[0] - 48) / CS | 0), i1 = Math.min(gw - 1, (B[2] + 48) / CS | 0), j0 = Math.max(0, (B[1] - 48) / CS | 0), j1 = Math.min(gh - 1, (B[3] + 48) / CS | 0); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const o = j * gw + i; if (Math.abs(G[o]) < 9 && !(rd && rd[o] < 4) && lineDist((i + .5) * CS, (j + .5) * CS, L) < 46) flags[o] |= 2; } }

  // ── 3) 소품
  const props = M.props, put = (id, x, y, o) => { if (x < 6 || y < 6 || x > w - 6 || y > h - 6) return null; const p = {id, x: Math.round(x), y: Math.round(y), ang: 0, flip: false, ...o}; props.push(p); return p; };
  const free = (x, y, r, pad = 0) => { const t = type[at(x, y)]; if (wet(t) || t === TI.bridge || t === TI.cliff || t === TI.trench) return false; if (M.sd('road', x, y) < r + pad || M.sd('rail', x, y) < r + pad || M.sd('river', x, y) < r + 6 || M.sd('trench', x, y) < r + 4) return false; return true; };
  const clear = (x, y, r) => { for (const p of props) { const d = propDef(p.id), pr = d.r || Math.max(d.hw || 0, d.hh || 0); if (d.soft) continue; if (Math.abs(p.x - x) < pr + r && Math.abs(p.y - y) < pr + r) return false; } return true; };
  const o4 = a => ['h', 'd1', 'v', 'd2'][((Math.round(a / (Math.PI / 4)) % 4) + 4) % 4], winter = season === 'winter';
  const treeId = (kind, R) => { const pine = kind === 'pine' || (kind === 'mixed' && R.next() < .6); if (kind === 'dead' || kind === 'burnt') return 'deadtree_' + 'ab'[R.int(2)]; return pine ? (winter ? 'pine_snow_' : 'pine_') + 'abc'[R.int(3)] : 'broad_' + season + '_' + 'ab'[R.int(2)]; };
  M.treeId = treeId;
  const run = (f, id, len, extra) => { for (const s of segments(pxs(f.pts), len)) put(typeof id === 'function' ? id(s) : id, s.x, s.y, {ang: s.ang, side: f.side, ...extra}); };
  F.forEach((f, i) => {
    const Q = new Rng(S(i) + 977);
    switch (f.t) {
      case 'sandbag': run(f, s => 'sandbag_' + o4(s.ang), 28, {line: i}); break;
      case 'wire': run(f, s => 'wire_' + o4(s.ang), 30, {line: i}); break;
      case 'wall': run(f, s => 'wall_' + (f.kind === 'brick' ? 'brick' : 'stone') + '_' + o4(s.ang), 32, {line: i}); break;
      case 'fence': run(f, s => 'fence_' + o4(s.ang), 32, {line: i}); break;
      case 'barricade': if (f.pts) run(f, s => 'barricade_' + o4(s.ang), 46, {line: i}); else put('barricade_h', f.at[0] * T, f.at[1] * T); break;
      case 'prop': put(f.id, f.at[0] * T, f.at[1] * T, {flip: !!f.flip, ang: f.ang || 0, tag: f.tag, lamp: f.lamp}); break;
      case 'vehicle': { const H = HULL[f.veh] || {len: 80, wid: 36, h: 30}; put('parked', f.at[0] * T, f.at[1] * T, {veh: f.veh, ang: (f.ang || 0) * Math.PI / 180, hw: H.len * .46, hh: H.wid * .45, h: Math.min(60, H.h), tag: f.tag, hp: f.hp || (H.boat && H.len > 120 || H.train ? 1e9 : 900), wet: !!H.boat}); break; }
      case 'explosive': put(f.id || 'drum', f.at[0] * T, f.at[1] * T, {tag: f.tag, explosive: true}); break;
      case 'building': put(f.id, f.at[0] * T, f.at[1] * T, {flip: !!f.flip, tag: f.tag, ...(f.hp ? {hp: f.hp} : {})}); break;
      case 'camp': for (let k = 0; k < (f.n || 3); k++) put(f.med && k === 0 ? 'tent_med' : 'tent', (f.at[0] + (k % 3 - 1) * 2.7) * T + Q.range(-8, 8), (f.at[1] + (k / 3 | 0) * 2) * T, {}); break;
      case 'crater': { const n = f.n || Math.round((f.poly ? polyArea(f.poly) : 20) * (f.density ?? .5) * .16); (M.craters ||= []); for (let k = 0, g = 0; k < n && g < n * 8; g++) { let x, y; if (f.poly) { const [a, b, c, d] = bbox(f.poly); x = Q.range(a, c); y = Q.range(b, d); if (!inPoly(x, y, f.poly)) continue; } else { x = f.at[0] + Q.range(-2, 2); y = f.at[1] + Q.range(-2, 2); } x *= T; y *= T; const t = type[at(x, y)]; if (wet(t) || t === TI.bridge || t === TI.trench) continue; M.craters.push({x, y, r: Q.range(13, 30)}); k++; } break; }
      case 'forest': {
        const poly = f.poly, [x0, y0, x1, y1] = bbox(poly), dens = f.density ?? .5, n = Math.round(polyArea(poly) * dens * .34), pts = []; const gap = 44 - dens * 16;
        for (let k = 0, g = 0; k < n && g < n * 14; g++) { const x = Q.range(x0, x1) * T, y = Q.range(y0, y1) * T; if (M.sd('forest', x, y) > -4 || !free(x, y, 8, 4)) continue; if (pts.some(p => Math.abs(p[0] - x) < gap && Math.abs(p[1] - y) < gap * .8)) continue; pts.push([x, y]); put(treeId(f.kind || 'pine', Q), x, y, {flip: Q.next() < .5}); k++; if (Q.next() < .3) put('bush_' + (winter ? 'snow' : season === 'autumn' ? 'autumn' : 'a'), x + Q.range(-26, 26), y + Q.range(8, 22), {flip: Q.next() < .5}); }
        break;
      }
      case 'trees': { const n = f.n || 5, r = (f.r || 4) * T; for (let k = 0, g = 0; k < n && g < n * 10; g++) { const a = Q.next() * TAU, d = Math.sqrt(Q.next()) * r, x = f.at[0] * T + Math.cos(a) * d, y = f.at[1] * T + Math.sin(a) * d; if (!free(x, y, 8, 4) || !clear(x, y, 14)) continue; put(treeId(f.kind || 'mixed', Q), x, y, {flip: Q.next() < .5}); k++; } break; }
      case 'rocks': { const n = f.n || 5, r = (f.r || 4) * T; for (let k = 0, g = 0; k < n && g < n * 10; g++) { const a = Q.next() * TAU, d = Math.sqrt(Q.next()) * r, x = f.at[0] * T + Math.cos(a) * d, y = f.at[1] * T + Math.sin(a) * d; if (!free(x, y, 12, 2) || !clear(x, y, 12)) continue; put((Q.next() < .35 ? 'rock_big' : 'rock') + (winter ? '_snow' : '_' + 'ab'[Q.int(2)]), x, y, {flip: Q.next() < .5}); k++; } break; }
      case 'village': {
        const n = f.n || 5, set = HOUSES[f.kind || 'choga'] || HOUSES.choga, cx = f.at[0] * T, cy = f.at[1] * T, R0 = 40 + n * 17; let k = 0;
        for (let g = 0; g < n * 40 && k < n; g++) { const a = (k / n) * TAU + Q.range(-.7, .7) + (g % 7) * .4, d = (.35 + Math.sqrt(Q.next()) * .75) * R0 * (1 + g / (n * 40)), x = cx + Math.cos(a) * d * 1.25, y = cy + Math.sin(a) * d; if (x < 70 || y < 70 || x > w - 70 || y > h - 40) continue; if (!free(x, y, 44, 2) || !free(x - 46, y, 10) || !free(x + 46, y, 10) || !clear(x, y, 58)) continue; put(set[Q.int(set.length)], x, y, {flip: Q.next() < .5}); k++;
          if (Q.next() < .55) { const jx = x + (Q.next() < .5 ? -66 : 66), jy = y + 12; if (free(jx, jy, 12) && clear(jx, jy, 14)) put('jars', jx, jy, {}); }
          if (Q.next() < .6) { const fy = y + 46, fx = x - 40; for (let q = 0; q < 3; q++) if (free(fx + q * 32, fy, 10) && clear(fx + q * 32, fy, 10)) put('fence_h', fx + q * 32, fy, {ang: 0}); }
          if (Q.next() < .35) { const sx = x + Q.range(-30, 30), sy = y + 40; if (free(sx, sy, 10) && clear(sx, sy, 12)) put('straw', sx, sy, {}); } }
        if (n >= 5 && free(cx, cy, 14) && clear(cx, cy, 16)) put('well', cx, cy, {}); break;
      }
      case 'poles': for (const s of segments(pxs(f.pts), f.gap || 170)) put('pole', s.x, s.y, {ang: s.ang}); break;
      case 'bunker': put('bunker', f.at[0] * T, f.at[1] * T, {side: f.side, face: f.face, tag: f.tag, gun: f.gun}); break;
    }
  });

  // ── 4) 부딪힘·길찾기 준비
  finishMap(M); return M;
}

// 지형으로 막힌 곳까지의 거리장(양수 = 밖). 두 번 훑는 근사 거리변환.
function edt(M) {
  const {gw, gh, type, flags} = M, N = gw * gh, D = M.wall ||= new Float32Array(N), INF = 1e4, a = CS, b = CS * 1.4142;
  const blocked = o => { const t = type[o]; return t === TI.deep || t === TI.cliff || (flags[o] & 2); };
  const sweep = (inv) => {
    const E = inv ? M._wi ||= new Float32Array(N) : D; for (let o = 0; o < N; o++) E[o] = (blocked(o) ? !inv : inv) ? 0 : INF;
    for (let j = 0, o = 0; j < gh; j++) for (let i = 0; i < gw; i++, o++) { let d = E[o]; if (!d) continue; if (i) d = Math.min(d, E[o - 1] + a); if (j) { d = Math.min(d, E[o - gw] + a); if (i) d = Math.min(d, E[o - gw - 1] + b); if (i < gw - 1) d = Math.min(d, E[o - gw + 1] + b); } E[o] = d; }
    for (let j = gh - 1, o = N - 1; j >= 0; j--) for (let i = gw - 1; i >= 0; i--, o--) { let d = E[o]; if (!d) continue; if (i < gw - 1) d = Math.min(d, E[o + 1] + a); if (j < gh - 1) { d = Math.min(d, E[o + gw] + a); if (i) d = Math.min(d, E[o + gw - 1] + b); if (i < gw - 1) d = Math.min(d, E[o + gw + 1] + b); } E[o] = d; }
    return E;
  };
  sweep(false); const I = sweep(true); for (let o = 0; o < N; o++) D[o] = D[o] > 0 ? D[o] - CS / 2 : -(I[o] - CS / 2);
}

// 소품을 물리 몸체로 만들고, 칸마다 걸친 소품 목록·높이·엄폐를 기록한다.
export function finishMap(M) {
  const nw = M.nw = Math.ceil(M.w / NS), nh = M.nh = Math.ceil(M.h / NS), NN = nw * nh;
  edt(M);
  M.hi = new Uint8Array(NN);                // 시야·탄을 막는 높이(px)
  M.covAt = new Int16Array(NN).fill(-1);    // 엄폐가 되는 소품 번호
  M.pcost = new Uint8Array(NN);             // 소품 때문에 더 드는 비용(255 = 막힘)
  M.vblock = new Uint8Array(NN);            // 차량이 못 지나가는 칸
  M.cost = new Uint8Array(NN); M.vcost = new Uint8Array(NN);
  M.pcell = 64; M.pcw = Math.ceil(M.w / 64); M.pch = Math.ceil(M.h / 64); M.phash = Array.from({length: M.pcw * M.pch}, () => []);
  const src = M.props; M.props = []; for (const p of src) addProp(M, p, true);
  rebuildNav(M); M.covers = []; rebuildCovers(M); M.version = 1;
}

// 소품 하나를 더한다(전투 중에도 쓴다: 긴급 공사, 부서진 전차). quiet 면 길찾기 갱신을 미룬다.
export function addProp(M, p, quiet) {
  const d = p.def || propDef(p.id); if (d.soft) { M.props.push(Object.assign(p, {i: M.props.length, def: d, alive: true, soft: true})); return p; }
  const flat = d.hw !== undefined; if (flat && !p.ang && /_v$/.test(p.id)) p.ang = Math.PI / 2;
  Object.assign(p, {i: M.props.length, def: d, alive: true, hp: p.hp ?? d.hp, maxHp: p.hp ?? d.hp, r: d.r || 0, hw: p.hw || d.hw || 0, hh: p.hh || d.hh || 0, h: p.h || d.h, c: Math.cos(p.ang || 0), s: Math.sin(p.ang || 0), solid: !!d.solid, cover: d.cover || 0, slow: d.slow || 1, shake: 0});
  p.R = p.r || Math.hypot(p.hw, p.hh); M.props.push(p);
  const c = M.pcell, x0 = clamp((p.x - p.R - 12) / c | 0, 0, M.pcw - 1), x1 = clamp((p.x + p.R + 12) / c | 0, 0, M.pcw - 1), y0 = clamp((p.y - p.R - 12) / c | 0, 0, M.pch - 1), y1 = clamp((p.y + p.R + 12) / c | 0, 0, M.pch - 1);
  for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) M.phash[j * M.pcw + i].push(p);
  if (!quiet) { stampProp(M, p); rebuildNav(M, p.x, p.y, p.R + 60); rebuildCovers(M); }
  return p;
}
// 점에서 소품 겉면까지 거리(안쪽이 음수)
export function propDist(p, x, y) {
  const dx = x - p.x, dy = y - p.y; if (p.r) return Math.sqrt(dx * dx + dy * dy) - p.r;
  const u = Math.abs(dx * p.c + dy * p.s) - p.hw, v = Math.abs(-dx * p.s + dy * p.c) - p.hh; if (u < 0 && v < 0) return Math.max(u, v); const a = Math.max(u, 0), b = Math.max(v, 0); return Math.sqrt(a * a + b * b);
}
function stampProp(M, p) {
  const {nw, nh} = M, x0 = clamp((p.x - p.R - 14) / NS | 0, 0, nw - 1), x1 = clamp((p.x + p.R + 14) / NS | 0, 0, nw - 1), y0 = clamp((p.y - p.R - 14) / NS | 0, 0, nh - 1), y1 = clamp((p.y + p.R + 14) / NS | 0, 0, nh - 1);
  for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) {
    const o = j * nw + i, d = propDist(p, (i + .5) * NS, (j + .5) * NS);
    if (d < 5) { if (p.solid && p.h > M.hi[o] && p.def.cover > .55) M.hi[o] = Math.min(255, p.h); if (p.cover > .1) { const q = M.covAt[o]; if (q < 0 || !M.props[q].alive || M.props[q].cover < p.cover) M.covAt[o] = p.i; } }
    if (p.solid && d < 6.5) M.pcost[o] = 255; else if (!p.solid && p.slow < 1 && d < 5) M.pcost[o] = Math.max(M.pcost[o], Math.min(120, Math.round(16 / p.slow)));
  }
}
// 길찾기 비용 격자. 부분 갱신(x,y,r)도 된다.
export function rebuildNav(M, x, y, r) {
  const {nw, nh, type, level, flags, gw} = M, all = x === undefined, x0 = all ? 0 : clamp((x - r) / NS | 0, 0, nw - 1), x1 = all ? nw - 1 : clamp((x + r) / NS | 0, 0, nw - 1), y0 = all ? 0 : clamp((y - r) / NS | 0, 0, nh - 1), y1 = all ? nh - 1 : clamp((y + r) / NS | 0, 0, nh - 1);
  for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) { const o = j * nw + i; M.hi[o] = 0; M.covAt[o] = -1; M.pcost[o] = 0; }
  const seen = new Set(), c = M.pcell; for (let j = Math.max(0, (y0 * NS / c | 0) - 1); j <= Math.min(M.pch - 1, (y1 * NS / c | 0) + 1); j++) for (let i = Math.max(0, (x0 * NS / c | 0) - 1); i <= Math.min(M.pcw - 1, (x1 * NS / c | 0) + 1); i++) for (const p of M.phash[j * M.pcw + i]) if (p.alive && !seen.has(p)) { seen.add(p); stampProp(M, p); }
  const k = NS / CS;
  for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) {
    const o = j * nw + i; let cost = 0, bad = 0, slope = 0, lo = 9, hi = 0;
    for (let b = 0; b < k; b++) for (let a = 0; a < k; a++) { const f = (j * k + b) * gw + i * k + a, t = TERR[type[f]]; if (!t.cost || (flags[f] & 2)) bad++; else cost += t.cost; if (flags[f] & 1) slope = 1; const l = level[f]; if (l < lo) lo = l; if (l > hi) hi = l; }
    if (type[(j * k) * gw + i * k] === TI.cliff) M.hi[o] = Math.max(M.hi[o], 40);
    cost = bad >= 2 ? 0 : cost / (4 - bad) + (slope ? 11 : 0) + bad * 8;
    if (cost && M.pcost[o]) cost = M.pcost[o] === 255 ? 0 : cost + M.pcost[o];
    M.cost[o] = cost ? Math.min(200, Math.round(cost)) : 255;                   // 255 = 막힘
  }
  // 차량: 반지름 26px 안에 깔아뭉갤 수 없는 것이 있으면 막힘
  const vx0 = Math.max(0, x0 - 2), vx1 = Math.min(nw - 1, x1 + 2), vy0 = Math.max(0, y0 - 2), vy1 = Math.min(nh - 1, y1 + 2);
  for (let j = vy0; j <= vy1; j++) for (let i = vx0; i <= vx1; i++) {
    const X = (i + .5) * NS, Y = (j + .5) * NS, f = (j * k + 1) * gw + i * k + 1, t = type[f]; let v = 10; if (t === TI.deep || t === TI.cliff) v = 255; else if (t === TI.shallow) v = 40; else if (t === TI.trench) v = 34; else v = TERR[t].cost;
    if (v < 255 && t !== TI.bridge && M.wall[f] < 22) v = Math.max(v, 90); if (M.wall[f] < 12 && t !== TI.bridge) v = 255; if (flags[f] & 1) v = Math.min(200, v + 8);
    if (v < 255) for (const p of M.phash[clamp(Y / c | 0, 0, M.pch - 1) * M.pcw + clamp(X / c | 0, 0, M.pcw - 1)]) if (p.alive && p.solid) { const d = propDist(p, X, Y); if (d < 26) { if (!p.def.crush) { v = 255; break; } v = Math.min(200, v + 14 + p.def.crush * 70); } }
    M.vcost[j * nw + i] = v;
  }
  M.navVersion = (M.navVersion || 0) + 1;
}
// 엄폐 자리: 모래주머니·담·바리케이드 양쪽과 참호 안. {x,y,nx,ny(막아 주는 쪽),p(소품|null),taken}
export function rebuildCovers(M) {
  const out = []; for (const p of M.props) { if (!p.alive || p.soft || p.cover < .4 || !p.hw || p.def.house || p.hh > 14 && !p.veh) continue; const n = Math.max(1, Math.round(p.hw * 2 / 24)); for (let k = 0; k < n; k++) for (const sg of [-1, 1]) { const u = ((k + .5) / n - .5) * p.hw * 2, v = sg * (p.hh + (p.veh ? 13 : 10)), x = p.x + u * p.c - v * p.s, y = p.y + u * p.s + v * p.c; if (!walkable(M, x, y)) continue; out.push({x, y, nx: sg * p.s, ny: -sg * p.c, p, taken: 0, q: p.cover}); } }
  for (const l of M.lines) if (l.t === 'trench') for (const s of segments(l.pts, 23)) if (walkable(M, s.x, s.y)) out.push({x: s.x, y: s.y, nx: 0, ny: 0, p: null, taken: 0, q: .68});
  M.covers = out;
}
export function walkable(M, x, y) { if (x < 8 || y < 8 || x > M.w - 8 || y > M.h - 8) return false; return M.cost[(y / NS | 0) * M.nw + (x / NS | 0)] !== 255; }

// 물·절벽까지 거리와 밀어낼 방향. out[0]=거리, out[1..2]=바깥 방향
export function wallAt(M, x, y, out) {
  const {gw, gh, wall: G} = M, fx = clamp(x / CS - .5, 0, gw - 1.001), fy = clamp(y / CS - .5, 0, gh - 1.001), i = fx | 0, j = fy | 0, u = fx - i, v = fy - j, o = j * gw + i, a = G[o], b = G[o + 1], c = G[o + gw], d = G[o + gw + 1];
  out[0] = (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v; out[1] = (b - a) * (1 - v) + (d - c) * v; out[2] = (c - a) * (1 - u) + (d - b) * u;
  const l = Math.hypot(out[1], out[2]) || 1; out[1] /= l; out[2] /= l; return out;
}
export function refreshWalls(M) { edt(M); }
