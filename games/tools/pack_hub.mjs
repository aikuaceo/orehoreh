// 세 게임을 고르는 대문(index.html, hub/)을 공개용 폴더로 모은다. 게임은 저마다 다른 주소에 있으므로 그 주소를 적어 넣는다
//   node tools/pack_hub.mjs <새 폴더> <1안 주소> <2안 주소> <3안 주소>
//   기록관이 쓰는 소리는 종소리·추모곡·바람·종이 넘기는 소리뿐이라, 나머지 음악과 효과음은 담지 않는다
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const G = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), [outA, ...links] = process.argv.slice(2);
if (!outA || links.length !== 3) { console.log('쓰는 법: node tools/pack_hub.mjs <새 폴더> <1안 주소> <2안 주소> <3안 주소>'); process.exit(1); }
const out = path.resolve(outA); if (fs.existsSync(out)) { console.log('이미 있는 폴더입니다: ' + out); process.exit(1); }
const take = new Set(['index.html']), warn = [], q = []; const add = (f, why) => { if (take.has(f)) return; if (!fs.existsSync(path.join(G, f))) { warn.push(f + ' ← ' + why); return; } take.add(f); if (/\.(m?js|css)$/.test(f)) q.push(f); };
const strip = s => s.replace(/("[^"\\\n]*(?:\\.[^"\\\n]*)*"|'[^'\\\n]*(?:\\.[^'\\\n]*)*'|`[^`\\]*(?:\\[\s\S][^`\\]*)*`)|\/\*[\s\S]*?\*\/|(?<![:\\])\/\/[^\n]*/g, (m, str) => str || '');
const join = (from, s) => path.posix.normalize(path.posix.join(path.posix.dirname(from), s.split(/[?#]/)[0]));
const html = fs.readFileSync(path.join(G, 'index.html'), 'utf8'); for (const m of html.matchAll(/(?:src|href)="(\.\/[^"#]+)"/g)) add(join('index.html', m[1]), 'index.html');
while (q.length) { const f = q.shift(), t = f.endsWith('.css') ? fs.readFileSync(path.join(G, f), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '') : strip(fs.readFileSync(path.join(G, f), 'utf8'));
  if (f.endsWith('.css')) for (const m of t.matchAll(/url\(\s*['"]?([^'")]+)/g)) { if (!/^(data:|https?:|#)/.test(m[1])) add(join(f, m[1]), f); }
  else { for (const m of t.matchAll(/(?:\bfrom|\bimport)\s*\(?\s*(['"])(\.{1,2}\/[^'"\n]+)\1/g)) add(join(f, m[2]), f); for (const m of t.matchAll(/new URL\(\s*(['"`])([^'"`$\n]+)\1\s*,\s*import\.meta\.url/g)) { const p = join(f, m[2]); if (fs.existsSync(path.join(G, p)) && fs.statSync(path.join(G, p)).isFile()) add(p, f); } } }
for (const f of fs.readdirSync(path.join(G, 'hub'))) if (/\.(mp4|jpg|webp)$/.test(f)) add('hub/' + f, 'hub.js');
for (const f of fs.readdirSync(path.join(G, 'shared/record_img'))) if (/\.(webp|png|svg)$/.test(f)) add('shared/record_img/' + f, 'record');
// 소리: 이름표는 그대로 두고, 기록관이 부르는 소리의 묶음 파일만 담는다
const A = JSON.parse(fs.readFileSync(path.join(G, 'shared/audio.json'), 'utf8')), rec = ['record.js', 'record_pages.js', 'record_ui.js', 'record_scenes.js', 'record_give.js'].map(f => strip(fs.readFileSync(path.join(G, 'shared', f), 'utf8'))).join('\n');
const use = new Set([...rec.matchAll(/audio\.(?:sfx|ambient|music)\(\s*['"](\w+)['"]/g), ...[...rec.matchAll(/audio\.preload\(\[([^\]]*)\]/g)].flatMap(m => [...m[1].matchAll(/['"](\w+)['"]/g)])].map(m => m[1])), left = [];
const files = d => [d?.files, d?.file, d?.src, d?.loop].flat().filter(x => typeof x === 'string'); for (const k of use) { let n = 0; for (const g of Object.keys(A)) if (A[g] && typeof A[g] === 'object' && A[g][k]) for (const f of files(A[g][k])) { add('shared/' + f, 'audio.json ' + k); n++; } if (!n) left.push(k); } add('shared/audio.json', 'audio.js');
let size = 0; for (const f of take) { const to = path.join(out, f); fs.mkdirSync(path.dirname(to), {recursive: true}); if (f === 'index.html') fs.writeFileSync(to, html.replace('<script type="module" src="./hub/hub.js">', `<script>window.GAME_LINKS=${JSON.stringify({g1: links[0], g2: links[1], g3: links[2]})}</script>\n<script type="module" src="./hub/hub.js">`)); else fs.copyFileSync(path.join(G, f), to); size += fs.statSync(to).size; }
console.log(`파일 ${take.size}개 ${(size / 1048576).toFixed(1)}MB · 소리 ${[...use].join(' ')}${left.length ? ' · 이름표에 없는 소리 ' + left.join(' ') : ''}${warn.length ? '\n없는 파일: ' + warn.join(' · ') : ''}`);
