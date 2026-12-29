// 브라우저 없이 artscene.html 의 장면을 그려 PNG 로 저장한다(무거운 작업 자리가 필요 없음).
//   node tools/g1/world/scene_node.mjs 장면,장면 나갈이름앞부분 [배율=1] [너비x높이=1280x720] [x=..&y=..]
import {createRequire} from 'module'; import {readFileSync, writeFileSync, existsSync} from 'fs'; import {fileURLToPath, pathToFileURL} from 'url'; import path from 'path';
const require = createRequire('/opt/node-tools/node_modules/'), C = require('@napi-rs/canvas'), HERE = path.dirname(fileURLToPath(import.meta.url)), G1 = path.resolve(HERE, '../../../g1');
const [list, out, zoom = '1', size = '1280x720', extra = ''] = process.argv.slice(2), [W, H] = size.split('x').map(Number);
globalThis.fetch = async u => { const p = fileURLToPath(new URL(u)); if (!existsSync(p)) return {ok: false, status: 404}; const b = readFileSync(p); return {ok: true, json: async () => JSON.parse(b.toString()), blob: async () => b, arrayBuffer: async () => b, text: async () => b.toString()}; };
globalThis.createImageBitmap = async b => await C.loadImage(b); globalThis.innerWidth = W; globalThis.innerHeight = H; globalThis.window = globalThis;
const html = readFileSync(G1 + '/artscene.html', 'utf8'), code = html.slice(html.indexOf('<script type="module">') + 22, html.lastIndexOf('</script>')).replaceAll("'./js/", `'${pathToFileURL(G1)}/js/`);
// software: Skia 는 2048 시트를 그릴 때마다 통째로 복사해 메모리를 다 쓰므로, 점을 직접 겹쳐 찍는다
const AT = await import(pathToFileURL(G1) + '/js/atlas.js'), PX = new WeakMap(), pend = new WeakMap();
const pagePx = p => { let e = PX.get(p); if (!e || e.v !== p.version) { e = {v: p.version, d: p.ctx.getImageData(0, 0, p.w, p.h).data, w: p.w}; PX.set(p, e); } return e; };
AT.Atlas.prototype.draw = function (ctx, s, x, y, k = 1, alpha = 1) {
  if (!s) return; const p = s.tex, S = pagePx(p), X = Math.round(x - (s.flip ? s.w - s.ax : s.ax) * k), Y = Math.round(y - s.ay * k), w = Math.round(s.w * k), h = Math.round(s.h * k), W0 = ctx.canvas.width, H0 = ctx.canvas.height, x0 = Math.max(0, X), y0 = Math.max(0, Y), x1 = Math.min(W0, X + w), y1 = Math.min(H0, Y + h); if (x1 <= x0 || y1 <= y0) return;
  const D = ctx.getImageData(x0, y0, x1 - x0, y1 - y0), d = D.data, add = ctx.globalCompositeOperation === 'lighter';
  for (let j = y0; j < y1; j++) for (let i = x0; i < x1; i++) { let u = ((i - X) / k) | 0; const v = ((j - Y) / k) | 0; if (s.flip) u = s.w - 1 - u; const o = ((s.y + v) * S.w + s.x + u) * 4, a = S.d[o + 3] / 255 * alpha; if (!a) continue; const q = ((j - y0) * (x1 - x0) + i - x0) * 4; for (let c = 0; c < 3; c++) d[q + c] = add ? Math.min(255, d[q + c] + S.d[o + c] * a) : d[q + c] * (1 - a) + S.d[o + c] * a; d[q + 3] = 255; }
  ctx.putImageData(D, x0, y0);
};
for (const s of list.split(',')) {
  const main = C.createCanvas(8, 8); main.style = {}; globalThis.document = {getElementById: () => main, createElement: () => { const c = C.createCanvas(8, 8); c.style = {}; return c; }}; globalThis.location = {search: `?scene=${s}&zoom=${zoom}&${extra}`}; globalThis.__game = null;
  const url = 'data:text/javascript;base64,' + Buffer.from(code + '\n// ' + s + Math.random()).toString('base64'); const t = Date.now(), cu = process.cpuUsage(); await import(url); const cpu = process.cpuUsage(cu); const st = globalThis.__game?.state; const k = +zoom, o = C.createCanvas(W, H), g = o.getContext('2d'); g.imageSmoothingEnabled = false; g.drawImage(main, 0, 0, main.width * k, main.height * k); writeFileSync(`${out}_${s}.png`, o.toBuffer('image/png')); console.log(s, Date.now() - t + 'ms', 'cpu ' + ((cpu.user + cpu.system) / 1000 | 0) + 'ms', JSON.stringify(st));
}
