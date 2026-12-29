// 모든 모듈을 한 프로그램 안에서 읽어 문법 오류를 찾는다(몇 초). 실행하지는 않는다.
//   node --experimental-vm-modules --no-warnings tools/check_syntax.mjs [g1 g2 g3 shared]
// 덧붙여, 상대 경로 import 가 가리키는 파일이 있는지도 본다.
import vm from 'node:vm'; import fs from 'node:fs'; import path from 'node:path';
// 주석을 지운다. 왼쪽에서 오른쪽으로 한 번에 읽어, 줄 주석 속의 "폴더/*.js" 를 긴 주석의 시작으로 잘못 보지 않는다(그러면 아래 import 줄까지 지워져 파일이 빠진다)
const strip=s=>s.replace(/("[^"\\\n]*(?:\\.[^"\\\n]*)*"|'[^'\\\n]*(?:\\.[^'\\\n]*)*'|`[^`\\]*(?:\\[\s\S][^`\\]*)*`)|\/\*[\s\S]*?\*\/|(?<![:\\])\/\/[^\n]*/g,(m,str)=>str||'');
const root = path.resolve(import.meta.dirname, '..'), dirs = process.argv.slice(2).length ? process.argv.slice(2) : ['g1', 'g2', 'g3', 'shared'];
let n = 0, bad = 0; const skip = /(^|\/)(vendor|lib|node_modules)(\/|$)/;
const walk = d => fs.readdirSync(d, {withFileTypes: true}).flatMap(e => { const p = path.join(d, e.name); return e.isDirectory() ? (skip.test(path.relative(root, p)) ? [] : walk(p)) : /\.m?js$/.test(e.name) ? [p] : []; });
for (const d of dirs) for (const f of fs.existsSync(path.join(root, d)) ? walk(path.join(root, d)) : []) {
  const name = path.relative(root, f), src = fs.readFileSync(f, 'utf8'); n++;
  try { new vm.SourceTextModule(src, {identifier: name}); } catch (e) { bad++; console.log(`문법 ${name}: ${e.message}  ${String(e.stack).split('\n').slice(0, 3).join(' | ').slice(0, 220)}`); continue; }
  for (const m of strip(src).matchAll(/(?:from\s*|import\s*\(\s*|import\s+)(['"])(\.{1,2}\/[^'"`$]+)\1/g)) {
    let t = path.resolve(path.dirname(f), m[2].split('?')[0]);
    if (!fs.existsSync(t)) { const s = path.relative(root, t).replace(/^g[123]\/shared\//, 'shared/'); t = path.join(root, s); }   // gN/shared 는 배포할 때 채워지는 사본
    if (!fs.existsSync(t)) { bad++; console.log(`없음 ${name} → ${m[2]}`); }
  }
}
console.log(`모듈 ${n}개를 읽었습니다. ${bad ? '고칠 곳 ' + bad : '문법 오류 없음'}`); process.exit(bad ? 1 : 0);
