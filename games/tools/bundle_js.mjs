// 묶은 폴더의 자바스크립트 조각(150개쯤)을 덩이 몇십 개로 합친다: 파일 수가 크게 줄어 그림을 글자로 바꿔 묶지(bundle.mjs) 않아도 512개 안에 들고, 처음 열 때 주고받는 횟수도 준다.
//   node tools/bundle_js.mjs <assemble.mjs 가 만든 폴더> <새 폴더> [--drop js/ui/mock.js] [--join js/ui/] [--late js/ui/bench.js]
//     --late: --join 자리에 있어도 나중에 부르는 채로 두는 파일(무기고의 3D 작업대처럼 큰 라이브러리를 데리고 오는 것)
//     --drop: 개발용이라 빼는 파일(부르면 빈 것이 온다. 놀이가 부르는 파일을 빼면 안 된다: 부르는 곳을 아래에 적어 준다)   --join: 이 자리의 파일은 나중에 부르지 않고 첫 덩이에 함께 넣는다(작은 화면들. 파일 수가 줄고 화면이 바로 바뀐다)
//  · 깔려 있는 bun 의 묶개를 쓴다(--splitting). 나중에 부르는 것(import('…'))은 따로 남아 그때 받는다. 이름은 바꾸지 않고 빈칸만 걷는다
//  · three.module.js 와 *.mjs(rapier)는 그대로 둔다(하나만 있어야 하고 이미 줄여 두었다). index.html 의 첫 스크립트 주소만 바뀐다
//  · 덩이끼리 서로 부르는 표(__chunks)는 bun 이 넣는 것이고, 부른 덩이가 딸린 덩이를 한꺼번에 받게 한다
//  · import.meta.url 은 '덩이에서 본 원래 파일의 자리'로 바꿔 적는다(그림과 소리의 주소가 그대로 맞게. 문서의 주소가 어디든 상관없다)
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import {spawnSync} from 'node:child_process';
const [srcA, outA, ...rest] = process.argv.slice(2), opt = k => { const i = rest.indexOf(k); return i < 0 ? [] : rest[i + 1].split(',').filter(Boolean) }, drop = new Set(opt('--drop')), join = opt('--join'), late = opt('--late'), gone = []; if (!srcA || !outA) { console.log('쓰는 법: node tools/bundle_js.mjs <모은 폴더> <새 폴더>'); process.exit(1) }
const src = path.resolve(srcA), out = path.resolve(outA); if (fs.existsSync(out)) { console.log('이미 있는 폴더입니다: ' + out); process.exit(1) }
if (spawnSync('bun', ['--version']).status !== 0) { console.log('bun 이 없어 묶지 못합니다'); process.exit(3) }
const list = []; (function go(d) { for (const e of fs.readdirSync(d, {withFileTypes: true})) { const f = path.join(d, e.name); e.isDirectory() ? go(f) : list.push(path.relative(src, f).split(path.sep).join('/')) } })(src); list.sort();
const html = fs.readFileSync(path.join(src, 'index.html'), 'utf8'), entry = html.match(/<script type="module" src="\.\/([^"]+)"/)?.[1]; if (!entry) { console.log('index.html 에서 첫 스크립트를 찾지 못했습니다'); process.exit(1) }
const map = JSON.parse(html.match(/<script type="importmap">([\s\S]*?)<\/script>/)?.[1] || '{"imports":{}}').imports, OUT = path.posix.dirname(entry);
// 그대로 두는 것: 이미 줄인 큰 라이브러리. 이름으로 부르는 것(three)은 이름을 남기고, 나머지는 덩이가 놓일 자리에서 본 주소로 적는다
const keep = f => /\.mjs$/.test(f) || /\/three\.(module|core)\.js$/.test(f), bare = Object.fromEntries(Object.entries(map).filter(([k]) => !k.endsWith('/')).map(([k, v]) => [path.posix.normalize(v), k]));
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'g_js_')), js = list.filter(f => /\.js$/.test(f) && !keep(f)), ext = new Set(), bad = [];
const resolve = (from, s) => { if (map[s]) return path.posix.normalize(map[s]); for (const [k, v] of Object.entries(map)) if (k.endsWith('/') && s.startsWith(k)) return path.posix.normalize(v + s.slice(k.length)); return s.startsWith('.') ? path.posix.normalize(path.posix.join(path.posix.dirname(from), s)) : null };
const rel = (from, to) => { const r = path.posix.relative(path.posix.dirname(from), to); return r.startsWith('.') ? r : './' + r };
for (const f of js) {
  if (drop.has(f)) continue; let t = fs.readFileSync(path.join(src, f), 'utf8'), head = '', nj = 0;
  t = t.replace(/\bimport\s*\(\s*(['"])([^'"\n]+)\1\s*\)/g, (m, q, s) => { const r = resolve(f, s); if (drop.has(r)) { gone.push(f + ' → ' + r); return 'Promise.resolve({})' } if (r && list.includes(r) && !late.includes(r) && join.some(p => r.startsWith(p))) { const n = '__j' + nj++; head += `import * as ${n} from ${q}${s}${q};\n`; return `Promise.resolve(${n})` } return m });
  t = head + t;
  t = t.replace(/((?:\bfrom|\bimport)\s*\(?\s*)(['"])([^'"\n]+)\2/g, (m, a, q, s) => { const r = resolve(f, s); if (!r) return m; if (!list.includes(r)) { if (/^\.|^three/.test(s)) bad.push(f + ' → ' + s); return m } if (!keep(r)) return a + q + rel(f, r) + q; const n = bare[r] || 'keep:' + r; ext.add(n); return a + q + n + q });
  t = t.replace(/\bimport\.meta\.url\b/g, () => `new URL(${JSON.stringify(f)},document.baseURI).href`);
  const o = path.join(tmp, f); fs.mkdirSync(path.dirname(o), {recursive: true}); fs.writeFileSync(o, t);
}
// 이름을 이어 붙여 부르는 import 는 묶개가 못 알아보고, 합친 판에서는 주소가 틀어진다(게시된 곳에서 403). 글자 그대로 적게 알려 준다
const loose = js.filter(f => !drop.has(f)).flatMap(f => [...fs.readFileSync(path.join(src, f), 'utf8').matchAll(/\bimport\s*\(\s*(?!['"][^'"\n]+['"]\s*\))([^)\n]{1,70})/g)].map(m => f + ' → import(' + m[1])); if (loose.length) console.log('이름을 이어 붙여 부르는 곳(합친 판에서 안 열릴 수 있음): ' + loose.slice(0, 8).join(' · '));
if (gone.length) console.log('뺀 파일을 부르는 곳(개발용이 맞는지 볼 것): ' + gone.join(' · '));
if (bad.length) console.log('없는 파일을 부르는 곳(그대로 둠): ' + bad.slice(0, 6).join(' · '));
const dist = path.join(tmp, '_dist'), r = spawnSync('bun', ['build', path.join(tmp, entry), '--outdir', dist, '--splitting', '--format', 'esm', '--target', 'browser', '--minify-whitespace', '--entry-naming', 'main.[ext]', '--chunk-naming', 'c_[hash].[ext]', ...[...ext].flatMap(e => ['--external', e])], {encoding: 'utf8', timeout: 100000, cwd: tmp});
if (r.status !== 0) { console.log('실패: 묶개가 멈췄습니다\n' + (r.stderr || r.stdout).slice(0, 2500)); process.exit(1) }
const made = fs.readdirSync(dist).filter(f => f.endsWith('.js')); let bytes = 0, fail = 0, at = 0;
fs.mkdirSync(out, {recursive: true}); const put = (as, b) => { const o = path.join(out, as); fs.mkdirSync(path.dirname(o), {recursive: true}); fs.writeFileSync(o, b) };
// 그대로 두는 라이브러리가 부르는 파일(rapier → shared/bin.js)은 낱개로도 남긴다
const also = new Set(), dig = f => { const t = fs.readFileSync(path.join(src, f), 'utf8'); for (const m of t.matchAll(/(?:\bfrom|\bimport)\s*\(?\s*(['"])(\.{1,2}\/[^'"\n]+)\1/g)) { const r = resolve(f, m[2]); if (js.includes(r) && !also.has(r)) { also.add(r); dig(r) } } }; for (const f of list) if (keep(f)) dig(f);
for (const f of list) if ((!js.includes(f) || also.has(f)) && f !== 'index.html') put(f, fs.readFileSync(path.join(src, f)));
for (const f of made) { const t = fs.readFileSync(path.join(dist, f), 'utf8').replace(/(['"])keep:([^'"\n]+)\1/g, (m, q, p) => q + rel(OUT + '/x.js', p) + q).replace(/new URL\((['"])([^'"\n]+)\1,\s*document\.baseURI\)/g, (m, q, p) => js.includes(p) ? (at++, `new URL(${q}${rel(OUT + '/x.js', p)}${q},import.meta.url)`) : m); bytes += t.length; put(OUT + '/' + f, t);
  if (/\bimport\.meta\b/.test(t.replace(/__chunks\(import\.meta\.url,/, '').replace(/new URL\((['"])[^'"\n]+\1,import\.meta\.url\)/g, ''))) { console.log('실패: import.meta 가 남음 ' + f); fail++ }
  for (const m of t.matchAll(/(?:\bfrom|\bimport)\s*\(?\s*(['"])(\.{1,2}\/[^'"\n]+)\1/g)) { const p = path.posix.normalize(path.posix.join(OUT, m[2])); if (!made.includes(path.posix.basename(p)) && !list.includes(p)) { console.log('실패: 없는 파일을 부름 ' + f + ' → ' + m[2]); fail++ } }
  const c = spawnSync(process.execPath, ['--check', '--input-type=module'], {input: t, encoding: 'utf8'}); if (c.status !== 0) { console.log('실패: 문법 ' + f + ' ' + c.stderr.slice(0, 300)); fail++ } }
const h2 = html.replace(`src="./${entry}"`, `src="./${OUT}/main.js"`); if (h2 === html && entry !== OUT + '/main.js') { console.log('실패: index.html 을 고치지 못함'); fail++ } put('index.html', h2);
fs.rmSync(tmp, {recursive: true, force: true}); let n = 0, all = 0; (function go(d) { for (const e of fs.readdirSync(d, {withFileTypes: true})) { const f = path.join(d, e.name); if (e.isDirectory()) go(f); else { n++; all += fs.statSync(f).size } } })(out);
console.log(`스크립트 ${js.length}개 → ${made.length}개 (${(bytes / 1048576).toFixed(2)}MB${also.size ? ', 낱개로도 남긴 것 ' + [...also].join(' ') : ''})\n파일 ${list.length}개 → ${n}개, 합계 ${(all / 1048576).toFixed(1)}MB, 실패 ${fail}건${n > 511 ? '\n실패: 파일이 아직 512개를 넘습니다. 이 폴더에 tools/bundle.mjs --max 500 --few 를 이어서 쓰세요' : ''}`); process.exit(fail || n > 511 ? 1 : 0);
