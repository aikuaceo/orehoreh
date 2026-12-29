// 묶을 때 쓰는 자바스크립트 줄이개: 주석과 줄 앞뒤의 빈칸, 빈 줄만 걷어 낸다(이름이나 식은 건드리지 않는다. 글자열·정규식·틀 글자열 안은 그대로).
//   import {slimJS} from './slimjs.mjs';  slimJS(글) → 글      /*! … */ 와 @license 가 든 주석은 남긴다
//   node tools/slimjs.mjs <파일> [<나갈 파일>]  크기를 견주고 뜻이 그대로인지(낱말 줄기) 확인한다
//   import {crush} from './slimjs.mjs';  crush(자리) → 글 또는 null   이름까지 짧게(깔려 있는 bun 의 다듬기. three.js 가 1204KB → 787KB). bun 이 없으면 null. 라이선스 머리글은 남긴다
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import {createHash} from 'node:crypto'; import {spawnSync} from 'node:child_process'; import {pathToFileURL} from 'node:url';
const KEEP = path.join(os.tmpdir(), 'games_crush'); let bun;
export function crush(file) {
  if (bun === undefined) bun = spawnSync('bun', ['--version'], {encoding: 'utf8'}).status === 0; if (!bun) return null; const s = fs.readFileSync(file, 'utf8'), k = path.join(KEEP, createHash('sha1').update(s).digest('hex') + '.js');
  if (fs.existsSync(k)) return fs.readFileSync(k, 'utf8'); fs.mkdirSync(KEEP, {recursive: true}); const o = k + '.' + process.pid, r = spawnSync('bun', ['build', '--no-bundle', '--minify', file, '--outfile', o], {encoding: 'utf8', timeout: 60000}); if (r.status !== 0 || !fs.existsSync(o)) return null;
  let t = fs.readFileSync(o, 'utf8'); const lic = s.slice(0, 4000).match(/\/\*[*!][\s\S]*?\*\//); if (lic && /licen[sc]e|copyright/i.test(lic[0]) && !t.includes(lic[0].slice(0, 60))) t = lic[0] + '\n' + t; fs.writeFileSync(o, t); fs.renameSync(o, k); return t;
}
const ID = /[\w$\u0080-\uffff]/, KEY = new Set('return typeof instanceof in of new delete void throw case do else yield await default extends'.split(' '));
/** 낱말로 나눈다: [종류, 글] — 종류 s 빈칸, n 줄바꿈이 든 빈칸, c 주석, x 그 밖 */
export function* tokens(src) {
  let i = 0, prev = '', prevWord = '', paren = []; const n = src.length, tpl = [];
  const regexOK = () => !prev || (prevWord ? KEY.has(prevWord) : !/[)\]}'"`\w$]/.test(prev) || (prev === ')' && closing) || prev === '}'); let closing = false;
  const str = q => { let j = i + 1; while (j < n && src[j] !== q) j += src[j] === '\\' ? 2 : 1; return j + 1 };
  const template = j => { while (j < n) { const c = src[j]; if (c === '\\') j += 2; else if (c === '`') return [j + 1, false]; else if (c === '$' && src[j + 1] === '{') return [j + 2, true]; else j++ } return [n, false] };
  while (i < n) {
    const c = src[i], d = src[i + 1]; let j = i;
    if (/\s/.test(c)) { while (j < n && /\s/.test(src[j])) j++; const t = src.slice(i, j); yield [/\n/.test(t) ? 'n' : 's', t]; i = j; continue }
    if (c === '/' && d === '/') { j = src.indexOf('\n', i); if (j < 0) j = n; yield ['c', src.slice(i, j)]; i = j; continue }
    if (c === '/' && d === '*') { j = src.indexOf('*/', i + 2) + 2; yield ['c', src.slice(i, j)]; i = j; continue }
    if (c === "'" || c === '"') { j = str(c); yield ['x', src.slice(i, j)]; i = j; prev = c; prevWord = ''; continue }
    if (c === '`') { const [e, open] = template(i + 1); yield ['x', src.slice(i, e)]; if (open) { tpl.push(0); prev = '{' } else prev = '`'; prevWord = ''; i = e; continue }
    if (c === '}' && tpl.length && tpl.at(-1) === 0) { tpl.pop(); const [e, open] = template(i + 1); yield ['x', src.slice(i, e)]; if (open) { tpl.push(0); prev = '{' } else prev = '`'; prevWord = ''; i = e; continue }
    if (c === '/' && regexOK()) { j = i + 1; let cls = false; while (j < n && (cls || src[j] !== '/')) { if (src[j] === '\\') j++; else if (src[j] === '[') cls = true; else if (src[j] === ']') cls = false; else if (src[j] === '\n') throw Error('정규식을 잘못 읽음: ' + src.slice(i, i + 60)); j++ } j++; while (j < n && /[a-z]/.test(src[j])) j++; yield ['x', src.slice(i, j)]; i = j; prev = ')'; prevWord = ''; closing = false; continue }
    if (ID.test(c)) { while (j < n && ID.test(src[j])) j++; const w = src.slice(i, j); yield ['x', w]; prevWord = prev === '.' ? 'x' : w; prev = w.at(-1); i = j; continue }
    if (tpl.length) { if (c === '{') tpl[tpl.length - 1]++; else if (c === '}') tpl[tpl.length - 1]-- }
    if (c === '(') paren.push(/^(if|while|for|with)$/.test(prevWord)); if (c === ')') closing = !!paren.pop();
    yield ['x', c]; prev = c; prevWord = ''; i++;
  }
}
export function slimJS(src) {
  const out = []; let gap = '', last = ''; const T = [...tokens(src)];
  for (const [k, t] of T) {
    if (k === 'c') { if (/^\/\*!|@license|@preserve|SPDX|Copyright/.test(t)) { out.push(gap === 'n' ? '\n' : '', t, '\n'); gap = ''; last = '\n' } else gap = /\n/.test(t) || gap === 'n' ? 'n' : gap || 's'; continue }
    if (k === 'n') { gap = 'n'; continue } if (k === 's') { gap ||= 's'; continue }
    if (gap === 'n') out.push('\n'); else if (gap === 's') out.push(' '); gap = ''; out.push(t); last = t;
  }
  return out.join('').replace(/^\n+/, '') + '\n';
}
export const same = (a, b) => { const f = s => [...tokens(s)].filter(x => x[0] === 'x').map(x => x[1]).join('\u0001'); return f(a) === f(b) };
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) { const a = fs.readFileSync(process.argv[2], 'utf8'), b = slimJS(a); if (process.argv[3]) fs.writeFileSync(process.argv[3], b); console.log(process.argv[2], a.length, '→', b.length, same(a, b) ? '낱말 줄기 같음' : '낱말이 다름!') }
