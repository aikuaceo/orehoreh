// 묶을 때(tools/assemble.mjs g3 …) 받을 양을 줄이는 도구. 원본(g3/, shared/)은 건드리지 않고, 나가는 파일만 바꾼다.
//   slim(as, 원본 자리) → 바꿔 넣을 Buffer 또는 null(그대로),  notes() → 알릴 말
//   ① js: 주석과 들여쓰기만 걷어 낸다(tools/slimjs.mjs, 낱말 줄기가 같은지 확인)  ② rapier3d.mjs: 안에 든 wasm 을 gzip 으로 눌러 4.2MB → 1.7MB
//   ④ 무대의 모형 묶음(assets/env/*.json)은 둘로 나눈다: 첫 전투의 무대가 쓰는 조각만 앞 파일에, 나머지는 .more.json 에(kit_use.mjs 가 무대를 지어 보고 고른다. 읽는 쪽은 world/kit.js 의 loadPack)
//   ③ assets 의 큰 json: base64 칸을 gzip 으로. 읽는 쪽 코드가 shared/bin.js 의 unz() 를 쓰는 자료만 줄인다(아래 READ 표). 아직 안 쓰면 그대로 담고 알린다
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {fileURLToPath} from 'node:url';
import crypto from 'node:crypto'; import {spawnSync} from 'node:child_process'; import {slimJS, same, crush} from '../slimjs.mjs';
const G = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), rd = f => fs.readFileSync(path.join(G, f), 'utf8'), say = new Set();
export const notes = () => [...say];
/** 담지 않는 것: 굽는 중에 잠깐 생기는 파일, webp 짝이 있는 효과 그림의 png 원본(그리는 도구들이 원본을 읽는다), 먹선을 입힌 짝이 있는 상반신의 원본(ui/art.js 가 짝을 쓴다) */
export const skip = as => /^assets\/chars\/ally\/art\/\w+\.webp$/.test(as) && fs.existsSync(path.join(G, 'g3/assets/ui/bust', path.basename(as))) || /\.tmp$/.test(as) || /^assets\/fx\/\w+\.png$/.test(as) && fs.existsSync(path.join(G, 'g3', as.replace(/png$/, 'webp'))) || /^assets\/fx\/\w+\.webp$/.test(as) && fs.existsSync(path.join(G, 'g3', as.replace(/webp$/, 'g.webp')));

// 자료 자리 → 그것을 읽는 코드. 코드가 모두 unz 를 불러야 줄여 담는다
const READ = [
  [/^assets\/env\//, ['g3/js/world/kit.js']],
  [/^assets\/models\//, ['g3/js/core/models.js']],
  [/^assets\/chars\/crowd\//, ['g3/js/chars_crowd.js']],
  [/^assets\/chars\//, ['g3/js/chars/actor.js']],
  ...['tiger', 'dragon', 'bird', 'turtle'].map(n => [new RegExp('^assets/fx/spirits/' + n + '\\.json$'), ['g3/js/fx/spirits/core.js', ...(/\bfetch\(/.test(rd('g3/js/fx/spirits/' + n + '.js')) ? ['g3/js/fx/spirits/' + n + '.js'] : [])]]),
  [/^assets\/fx\/spirits\//, ['g3/js/fx/spirits/core.js']],
];
const knows = new Map(), canRead = f => { if (!knows.has(f)) knows.set(f, fs.existsSync(path.join(G, f)) && /\bunz\b[\s\S]*\bunz\(|then\(unz\)/.test(rd(f))); return knows.get(f) };

const B64 = /^[A-Za-z0-9+/]+={0,2}$/, MIN = 6000, GAIN = .9;
/** 안쪽 칸까지 훑어 큰 base64 를 gzip 으로 눌러 "z" 칸에 옮긴다. 자리는 "parts/hull/p" 처럼 적는다 */
export function squeeze(text) {
  let j; try { j = JSON.parse(text) } catch { return null } if (!j || typeof j !== 'object' || Array.isArray(j) || j.z) return null; const z = {};
  (function go(o, at) { for (const [k, v] of Object.entries(o)) { if (v && typeof v === 'object' && !Array.isArray(v) && !k.includes('/')) { go(v, at + k + '/'); continue }
    if (typeof v !== 'string' || k.includes('/') || v.length < MIN || v.length % 4 || !B64.test(v)) continue; const s = zlib.gzipSync(Buffer.from(v, 'base64'), {level: 9}).toString('base64'); if (s.length > v.length * GAIN) continue; z[at + k] = s; delete o[k] } })(j, '');
  if (!Object.keys(z).length) return null; const out = JSON.stringify({...j, z}); return out.length < text.length * GAIN ? out : null;
}

/** 첫 전투의 무대가 쓰는 조각들. 무대 코드와 묶음이 그대로면 적어 둔 것을 다시 쓴다 */
let use; function firstUse() {
  if (use !== undefined) return use; const W = path.join(G, 'g3/js/world'), E = path.join(G, 'g3/assets/env'), h = crypto.createHash('sha1'), keep = path.join(G, 'tools/g3/kit_use.json');
  for (const [d, re] of [[W, /\.js$/], [E, /\.json$/]]) for (const f of fs.readdirSync(d).filter(f => re.test(f) && f !== 'viewer.js').sort()) h.update(f).update(fs.readFileSync(path.join(d, f))); h.update(fs.readFileSync(path.join(G, 'g3/js/data/chapters_ref.js'))); const id = h.digest('hex');
  try { const k = JSON.parse(fs.readFileSync(keep, 'utf8')); if (k.id === id) return use = k } catch { /* 아직 없음 */ }
  const r = spawnSync(process.execPath, ['--max-old-space-size=1200', path.join(G, 'tools/g3/kit_use.mjs'), 'strait'], {encoding: 'utf8', timeout: 240000}); try { use = {id, ...JSON.parse(r.stdout.trim().split('\n').pop())}; if (Object.keys(use.packs).length < 3) throw new Error('조각이 너무 적음'); fs.writeFileSync(keep, JSON.stringify(use)) } catch (e) { use = null; say.add('첫 무대가 쓰는 조각을 알아내지 못해 모형 묶음을 나누지 않음: ' + String(e.message || e).slice(0, 90) + ' ' + String(r.stderr || '').slice(-160)) } return use;
}
const more = []; export const extra = () => more;
/** 모형 묶음 하나를 [앞, 나머지] 로. 조각마다 자료가 이어져 있어 그대로 잘라 옮긴다 */
export function split(text, names, only, nameB) {
  const j = JSON.parse(text), b = Buffer.from(j.bin, 'base64'), al = x => x + (4 - x % 4) % 4, size = m => { let o = al(m.n * 6); o += m.n * 12; o = al(o + m.n * 3); o = al(o + m.n * 3); return al(o + m.i * (m.n < 65536 ? 2 : 4)) };
  const make = keys => { const P = {}, L = []; let o = 0; for (const k of keys) { const m = j.pieces[k], n = size(m), c = Buffer.alloc(n); b.copy(c, 0, m.o, Math.min(b.length, m.o + n)); P[k] = {...m, o}; L.push(c); o += n } return {...j, pieces: P, bin: Buffer.concat(L).toString('base64')} };
  const all = Object.keys(j.pieces), A = all.filter(k => names.includes(k)), B = all.filter(k => !names.includes(k)); if (!B.length) return null; return [JSON.stringify({...make(A), more: nameB, only}), JSON.stringify(make(B))];
}

export function slim(as, file) {
  if (/^assets\/env\/[\w]+\.json$/.test(as) && canRead('g3/js/world/kit.js')) { const t = fs.readFileSync(file, 'utf8'); if (t.slice(0, 4000).includes('"pieces"')) { const u = firstUse(), nb = path.basename(as, '.json') + '.more.json', mine = u?.packs[path.basename(as)], two = mine && t.length > 60000 ? split(t, mine, [u.key], nb) : null; if (two) { more.push({as: 'assets/env/' + nb, data: Buffer.from(squeeze(two[1]) || two[1])}); return Buffer.from(squeeze(two[0]) || two[0]) } } }
  if (/rapier3d\.mjs$/.test(as)) { const s = fs.readFileSync(file, 'utf8'), m = s.match(/oC\.toByteArray\("([A-Za-z0-9+/=]{1000000,})"\)\.buffer/); if (!m) { say.add('rapier3d.mjs 의 꼴이 바뀌어 누르지 못했습니다'); return null } const z = zlib.gzipSync(Buffer.from(m[1], 'base64'), {level: 9}).toString('base64');
    return Buffer.from("import {fromB64 as __b64, gunzip as __gz} from '../bin.js';\n" + s.slice(0, m.index) + `(yield __gz(__b64("${z}"))).buffer` + s.slice(m.index + m[0].length)) }
  if (/^shared\/vendor\/.*\.js$/.test(as)) { const t = crush(file); if (t) return Buffer.from(t) } // three.js 는 이름까지 짧게
  if (/\.m?js$/.test(as)) { const s = fs.readFileSync(file, 'utf8'), t = slimJS(s); if (!same(s, t)) { say.add('줄이면 뜻이 달라져 그대로 둠: ' + as); return null } return t.length < s.length * .97 ? Buffer.from(t) : null }
  if (/^assets\/.*\.json$/.test(as) && fs.statSync(file).size > 20000) { const r = READ.find(([re]) => re.test(as)); if (!r) return null; const no = r[1].filter(f => !canRead(f)); if (no.length) { say.add('아직 누른 자료를 못 읽어 그대로 담음(' + no.join(', ') + '): ' + r[0].source.replace(/\\/g, '')); return null } const t = squeeze(fs.readFileSync(file, 'utf8')); return t && Buffer.from(t) }
  return null;
}
