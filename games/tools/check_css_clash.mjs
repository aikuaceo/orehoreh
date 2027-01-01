// 모양 글(css)의 이름이 겹치는 곳을 찾는다: 함께 쓰는 화면(기록, 함께하기, 기록관, 발열 점검)과 게임은 한 쪽에 모양 글을 함께 올리므로,
// 한쪽이 '.cut{height:90px}'처럼 울타리 없이 적으면 다른 쪽의 같은 이름 칸까지 찌그러진다. 문법도 맞고 오류도 없어 눈으로만 알 수 있던 잘못이다.
//   node tools/check_css_clash.mjs [g1 g2 g3] [--root 폴더] [--all 1]      새로 겹친 곳이 있으면 종료 코드 1
// 살펴보고 괜찮다고 한 것은 아래 FINE 에 까닭과 함께 적는다. 겹침을 고칠 때는 게임 쪽 이름에 울타리(부모 이름)를 두른다.
import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const A = process.argv.slice(2), o = {root: path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')}, games = []; for (let i = 0; i < A.length; i++) A[i].startsWith('--') ? o[A[i].slice(2)] = A[++i] : games.push(A[i]); if (!games.length) games.push('g1', 'g2', 'g3');
const read = f => fs.readFileSync(path.join(o.root, f), 'utf8'), list = (d, re) => fs.readdirSync(path.join(o.root, d), {recursive: true}).map(String).filter(f => re.test(f) && !/vendor|human_data/.test(f)).map(f => d + '/' + f);
// 코드가 만드는 칸의 이름들: {class:'a b'}, h('div.a.b'), class="a", classList.add('a'), className='a', tap('a')
function names(files, made) { const s = new Set(), put = t => { for (const c of String(t).split(/[\s.]+/)) if (/^[A-Za-z_][\w-]*$/.test(c)) s.add(c); };
  for (const f of files) { const js = read(f); for (const re of [/class(?:Name)?['"]?\s*[:=]\s*(['"`])((?:(?!\1).)*)\1/g, /\bclass=(\\?["'])([^"'\\]*)/g]) for (const m of js.matchAll(re)) put(m[2].replace(/\$\{[^}]*\}/g, ' ')); for (const m of js.matchAll(/classList\.(?:add|toggle|remove|contains|replace)\(([^)]*)\)/g)) for (const q of m[1].matchAll(/['"`]([^'"`]+)['"`]/g)) put(q[1]); for (const m of js.matchAll(/\b(?:h|tap|btn|el|E)\(\s*(['"`])((?:(?!\1).)*)\1/g)) { const q = m[2].replace(/[\[#].*$/, ''); if (/^tap/.test(m[0])) put(q); else if (q.includes('.')) put(q.slice(q.indexOf('.'))); } if (!made) for (const m of js.matchAll(/(['"`])\.([a-z][\w-]*(?:\.[a-z][\w-]*)*)\1/g)) put(m[2]); }   // '.이름' 은 찾는 글일 뿐이라, 함께 쓰는 쪽에서는 세지 않는다
  return s; }
// 모양 글에서 {고르는 글, 내용}
function rules(files) { const L = []; for (const f of files) { let css = read(f).replace(/\/\*[\s\S]*?\*\//g, ''); css = css.replace(/@(?:-webkit-)?(?:keyframes|font-face)[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}/g, '').replace(/@(?:media|supports|layer|container)[^{]*\{/g, ''); for (const m of css.matchAll(/([^{}]+)\{([^{}]*)\}/g)) for (const q of cut(m[1])) if (q && q[0] !== '@') L.push({f, sel: q, body: m[2]}); } return L; }
function cut(t) { const L = []; let d = 0, c = ''; for (const ch of t) { if (ch === '(') d++; if (ch === ')') d--; if (ch === ',' && !d) { L.push(c.trim()); c = ''; } else c += ch; } L.push(c.trim()); return L; }
const classes = sel => [...sel.replace(/:not\([^()]*(?:\([^()]*\)[^()]*)*\)/g, '').matchAll(/\.([A-Za-z_][\w-]*)/g)].map(m => m[1]), last = sel => sel.split(/\s*[\s>+~]\s*(?![^(]*\))/).filter(Boolean).pop() || '';
const OUTER = new Set(['narrow', 'slim', 'ios', 'app', 'big', 'nar', 'sqr', 'tall', 'lofty', 'layer', 'scr', 'on', 'hide', 'off', 'out', 'rec']);
const SHARED_JS = list('shared', /^(?:record\w*|check|orient|app|pace|credits)\.js$/).filter(f => !/record_demo/.test(f)), SHARED_CSS = list('shared', /\.css$/);
// 살펴보고 괜찮은 것: 게임 | 고르는 글 → 까닭
const FINE = {
  'g1 | .row': '기록의 줄(.rec-btn.row)이 display 와 align-items 를 스스로 정한다',
  'g1 | .tab:focus-visible': '자판으로 고를 때의 테두리뿐이다',
  'g1 | .chip .nm': '기록관의 고르는 단추에는 이름 칸(.nm)이 없다',
};
let bad = 0; const shared = names(SHARED_JS, true);
for (const g of games) { const own = names(list(g + '/js', /\.js$/)), css = rules(list(g + '/css', /\.css$/));
  const show = (way, r, hit) => { const k = g + ' | ' + r.sel; if (FINE[k] && !o.all) return; bad++; console.log(`${g} ${way} ${r.f}: ${r.sel} {${r.body.trim().slice(0, 150)}}`); };
  // 게임의 모양이 함께 쓰는 화면을 건드림: 마지막 칸이 함께 쓰는 이름이고, 나머지 이름도 모두 그쪽에 있는 것
  for (const r of css) { if (/#(?!stage\b)/.test(r.sel) || /\.rec\b|\.rec-/.test(r.sel)) continue;   /* ':where(:not(.rec *))' 울타리를 두른 것도 여기서 빠진다 */ const c = classes(r.sel), l = classes(last(r.sel)); if (l.some(x => shared.has(x) && !OUTER.has(x)) && c.every(x => shared.has(x) || OUTER.has(x))) show('→ 함께 쓰는 화면', r); }
  // 함께 쓰는 화면의 모양이 게임을 건드림
  for (const r of rules(SHARED_CSS)) { if (/\brec-|\.rec\b|#rec/.test(r.sel)) continue; const c = classes(r.sel); if (c.length && c.every(x => own.has(x) || OUTER.has(x))) show('← 함께 쓰는 모양', r); }
}
console.log(bad ? `겹친 곳 ${bad}` : '겹친 곳 없음'); process.exit(bad ? 1 : 0);
