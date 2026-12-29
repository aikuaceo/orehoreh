#!/usr/bin/env node
// 모든 전투의 싸움터를 위에서 본 그림으로 뽑는다(땅 + 소품 + 그림자, 병사 없음). 브라우저가 필요 없다.
//   node --max-old-space-size=700 tools/g1/world/allmaps.mjs <나갈 폴더> [처음 끝] [--k .25]     예) allmaps.mjs /tmp/maps 0 9
import {createRequire} from 'module'; import {readFileSync, writeFileSync, existsSync, mkdirSync} from 'fs'; import {fileURLToPath, pathToFileURL} from 'url'; import path from 'path';
const require = createRequire('/opt/node-tools/node_modules/'), C = require('@napi-rs/canvas'), HERE = path.dirname(fileURLToPath(import.meta.url)), G1 = path.resolve(HERE, '../../../g1'), U = pathToFileURL(G1) + '/';
const av = process.argv.slice(2), ki = av.indexOf('--k'), k = ki >= 0 ? +av.splice(ki, 2)[1] : .25, [out, a = 0, b = 99] = av; mkdirSync(out, {recursive: true});
globalThis.fetch = async u => { const p = fileURLToPath(new URL(u)); if (!existsSync(p)) return {ok: false, status: 404}; const d = readFileSync(p); return {ok: true, json: async () => JSON.parse(d.toString()), blob: async () => d, arrayBuffer: async () => d, text: async () => d.toString()}; };
globalThis.createImageBitmap = async d => await C.loadImage(d); globalThis.window = globalThis; globalThis.document = {createElement: () => { const c = C.createCanvas(8, 8); c.style = {}; return c; }}; globalThis.location ||= {search: ''};
const AT = await import(U + 'js/atlas.js'), {loadAtlas, createGround} = AT, {buildMap} = await import(U + 'js/sim/map.js'), {STAGES} = await import(U + 'js/data/stages.js');
// Node 캔버스는 큰 캔버스를 그릴 때마다 통째로 베끼므로(메모리가 넘침) 픽셀로 직접 얹는다
const PX = new WeakMap(), pagePx = p => { let e = PX.get(p); if (!e || e.v !== p.version) { e = {v: p.version, d: p.ctx.getImageData(0, 0, p.w, p.h).data, w: p.w}; PX.set(p, e); } return e; };
AT.Atlas.prototype.draw = function (ctx, s, x, y, k = 1, alpha = 1) {
  if (!s) return; const p = s.tex, S = pagePx(p), X = Math.round(x - (s.flip ? s.w - s.ax : s.ax) * k), Y = Math.round(y - s.ay * k), w = Math.round(s.w * k), h = Math.round(s.h * k), W0 = ctx.canvas.width, H0 = ctx.canvas.height, x0 = Math.max(0, X), y0 = Math.max(0, Y), x1 = Math.min(W0, X + w), y1 = Math.min(H0, Y + h); if (x1 <= x0 || y1 <= y0) return;
  const D = ctx.getImageData(x0, y0, x1 - x0, y1 - y0), d = D.data, add = ctx.globalCompositeOperation === 'lighter';
  for (let j = y0; j < y1; j++) for (let i = x0; i < x1; i++) { let u = ((i - X) / k) | 0; const v = ((j - Y) / k) | 0; if (s.flip) u = s.w - 1 - u; const o = ((s.y + v) * S.w + s.x + u) * 4, a = S.d[o + 3] / 255 * alpha; if (!a) continue; const q = ((j - y0) * (x1 - x0) + i - x0) * 4; for (let c = 0; c < 3; c++) d[q + c] = add ? Math.min(255, d[q + c] + S.d[o + c] * a) : d[q + c] * (1 - a) + S.d[o + c] * a; d[q + 3] = 255; }
  ctx.putImageData(D, x0, y0);
};
for (const s of STAGES.slice(+a, +b)) {
  try {
    const t = Date.now(), A = await loadAtlas({units: [], vehicles: [], props: [], fx: []}), M = buildMap(s.map), GR = await createGround(s.map, {assets: A, M}), veh = [...new Set(M.props.filter(p => p.veh).map(p => p.veh))];
    await A.add({props: [...new Set(M.props.map(p => p.id))].filter(i => A.index.props[i]), vehicles: veh});
    const W = M.w, H = M.h, D = new Uint8ClampedArray(W * H * 3), Q = 512, bc = C.createCanvas(Q, Q), bg = bc.getContext('2d');
    for (let y = 0; y < H; y += Q) for (let x = 0; x < W; x += Q) { GR.paint(bg, x, y, Q, Q); const d = bg.getImageData(0, 0, Q, Q).data, w = Math.min(Q, W - x), h = Math.min(Q, H - y); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const e = (j * Q + i) * 4, o = ((y + j) * W + x + i) * 3; D[o] = d[e]; D[o + 1] = d[e + 1]; D[o + 2] = d[e + 2]; } }
    const page = t => pagePx(t).d;
    const blit = (q, X, Y) => { if (!q || !q.w) return; const d = page(q.tex), x0 = Math.round(X - (q.flip ? q.w - q.ax : q.ax)), y0 = Math.round(Y - q.ay); for (let j = Math.max(0, -y0); j < q.h && y0 + j < H; j++) for (let i = Math.max(0, -x0); i < q.w && x0 + i < W; i++) { const e = ((q.y + j) * q.tex.w + q.x + (q.flip ? q.w - 1 - i : i)) * 4, al = d[e + 3] / 255; if (!al) continue; const o = ((y0 + j) * W + x0 + i) * 3; D[o] = D[o] * (1 - al) + d[e] * al; D[o + 1] = D[o + 1] * (1 - al) + d[e + 1] * al; D[o + 2] = D[o + 2] * (1 - al) + d[e + 2] * al; } };
    const P = M.props.filter(p => A.index.props[p.id] || p.veh).sort((p, q) => p.y - q.y), sp = p => p.veh ? A.vehicle(p.veh, p.id === 'wreck' ? 'wreck' : 'hull', p.ang || 0) : A.prop(p.id, 0);
    for (const p of P) blit(p.veh ? A.vehicle(p.veh, 'shadow', p.ang || 0) : sp(p)?.shadow, p.x, p.y); for (const p of P) blit(sp(p), p.x, p.y);
    const n = Math.max(1, Math.round(1 / k)), w = W / n | 0, h = H / n | 0, c = C.createCanvas(w, h), g = c.getContext('2d'), im = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let r = 0, v = 0, b = 0; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const o = ((y * n + j) * W + x * n + i) * 3; r += D[o]; v += D[o + 1]; b += D[o + 2]; } const e = (y * w + x) * 4, m = n * n; im.data[e] = r / m; im.data[e + 1] = v / m; im.data[e + 2] = b / m; im.data[e + 3] = 255; } g.putImageData(im, 0, 0);
    writeFileSync(path.join(out, String(STAGES.indexOf(s) + 1).padStart(2, '0') + '_' + s.battle + '.png'), c.toBuffer('image/png')); console.log(s.battle, M.w + 'x' + M.h, '소품', P.length, '그림 없음', [...A.missing].join(' ') || '-', Date.now() - t, 'ms');
  } catch (e) { console.log(s.battle, '실패', e.message); }
}
process.exit(0);
