// 장소의 자리 이름표를 뽑는다(브라우저 없이): node ids.mjs <장소> ['<변형 JSON>'] [mg,roof,stand,cover,window,anchor,path,obj]  → 임무가 부르는 이름이 고친 뒤에도 그대로인지 견줄 때
import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url'; import fs from 'node:fs';
const G = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../..'), U = p => pathToFileURL(G + '/' + p).href, [, , ID, VJ = '{}', W = 'mg,roof,stand,anchor'] = process.argv;
const { Kit } = await import(U('g2/js/world/kit/kit.js')); const fin = Kit.prototype.finish; let K = null;
Kit.prototype.finish = function (o) { K = this; return fin.call(this, o) };
process.argv = [process.argv[0], 'peek', ID, VJ, '[]', '/tmp/x']; await import(U('tools/g2/env/g2env_e/peek.mjs'));
const f1 = v => (+v).toFixed(1), p = a => a.map(f1).join(','); for (const w of W.split(',')) { if (w === 'anchor') { console.log('anchor', Object.entries(K.anchors).map(([n, a]) => `${n}(${p(a.pos || a)})`).join(' ')); continue } if (w === 'path') { console.log('path', Object.entries(K.paths).map(([n, a]) => { let L = 0; for (let i = 1; i < a.length; i++) L += Math.hypot(a[i][0] - a[i - 1][0], a[i][1] - a[i - 1][1]); return `${n}[${a.length} ${L.toFixed(1)}m ${p(a[0])}→${p(a[a.length - 1])}]` }).join(' ')); continue } console.log(w, (K.spots[w] || []).map(s => `${s.id}(${p(s.pos)})`).join(' ')) }
