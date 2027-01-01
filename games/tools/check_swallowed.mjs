// 설명 글이 코드를 삼킨 곳을 찾는다.  node tools/check_swallowed.mjs [폴더 …]     하나라도 있으면 1 로 끝난다
//   코드 뒤에 붙은 줄 설명(//) 안에 또 코드가 들어 있으면 그 코드는 돌지 않는다. 문법으로는 멀쩡해서 아무 오류도 나지 않는다.
//   2026-12-29 에 두 곳이 이렇게 죽었다: 저격수의 효과 그림판 높이(폭발·불·연기가 그려지지 않음), 방어선의 사건 늦추기(몇 초 뒤 일어날 일이 곧바로 일어남).
//   줄 전체가 설명인 쓰는 법 보기(// const A = …;)는 세지 않는다.
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url'; import {createRequire} from 'node:module';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), A = process.argv.slice(2), at = A.indexOf('--root'), root = at >= 0 ? path.resolve(A.splice(at, 2)[1]) : ROOT, dirs = A.length ? A : ['g1', 'g2', 'g3', 'shared', 'hub', 'android', 'ios', 'tools', 'test'];
let acorn; for (const d of ['/opt/node-tools/node_modules/', root + '/node_modules/']) try { acorn = createRequire(d)('acorn'); break } catch {}
if (!acorn) { console.error('acorn 이 없습니다 (npm i acorn)'); process.exit(2) }
const files = []; const walk = d => { for (const e of fs.readdirSync(d, {withFileTypes: true})) { if (/^(node_modules|lib|vendor|out|locks|__pycache__|art|human_data)$/.test(e.name)) continue; const p = path.join(d, e.name); if (e.isDirectory()) walk(p); else if (/\.m?js$/.test(e.name) && !/\.min\.js$/.test(e.name)) files.push(p) } };
for (const d of dirs) if (fs.existsSync(path.join(root, d))) walk(path.join(root, d));
// 문장으로 읽히는가: 글 조각을 떼어 그대로 읽혀 보고, 값을 넣거나 부르거나 갈라지는 문장이 하나라도 있으면 코드다
const word = /(?:^|[\s)}\]])((?:if|for|while|return|const|let|var|this|await|throw|switch|try)\b|[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*|\[[^\]]*\])*\s*(?:\(|[-+*|&?]{0,2}=(?!=|>))|})/g;
const live = b => b.length > 0 && b.every(n => n.type !== 'LabeledStatement') && b.some(n => /^(If|For|While|Return|Throw|Switch|Try|Variable)/.test(n.type) || n.type === 'ExpressionStatement' && /^(Assignment|Call|Update|Await)Expression$/.test(n.expression.type));
function code(t) {
  for (const m of t.matchAll(word)) { const s = t.slice(m.index).trim(); if (!/[;}]/.test(s)) continue;
    // 끝까지 읽히거나, 마지막 ; 나 } 까지 읽히면 문장이다(뒤에 글이 더 있어도)
    for (const x of [s, s.slice(0, Math.max(s.lastIndexOf(';'), s.lastIndexOf('}')) + 1), s.slice(0, s.indexOf(';') + 1)]) { if (!x || !/[;}]$/.test(x)) continue;
      try { const b = acorn.parse('async function* q(){for(;;){' + x + '}}', {ecmaVersion: 'latest', sourceType: 'module'}).body[0].body.body[0].body.body; if (live(b)) return x } catch {} }
    if (/^}/.test(s) && /^}\s*(else|catch|finally|;|$)/.test(s)) return s }
  return '' }
let n = 0, bad = 0;
for (const f of files) { const src = fs.readFileSync(f, 'utf8'); if (src.length > 3e6) continue; let C = []; const o = t => ({ecmaVersion: 'latest', sourceType: t, allowHashBang: true, allowAwaitOutsideFunction: true, allowReturnOutsideFunction: t === 'script', onComment: (b, x, s) => b || C.push([x, s])});
  try { acorn.parse(src, o('module')) } catch { C = []; try { acorn.parse(src, o('script')) } catch (e) { console.log('못 읽음', path.relative(root, f), e.message); bad++; continue } }
  for (const [x, s] of C) { const before = src.slice(src.lastIndexOf('\n', s) + 1, s).trim(); if (!before) continue; n++; const c = code(x.trim()); if (!c) continue; bad++; console.log(`!! ${path.relative(root, f)}:${src.slice(0, s).split('\n').length} 설명에 먹힌 코드: ${c.slice(0, 200)}`) } }
console.log(`파일 ${files.length}, 코드 뒤 설명 ${n}, 먹힌 코드 ${bad}`); process.exit(bad ? 1 : 0);
