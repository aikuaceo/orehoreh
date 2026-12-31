// 게임 하나를 공개용 폴더로 모으고 검사한다.
// 쓰는 법: node tools/assemble.mjs g1 out/g1_01   (두 번째 폴더는 아직 없는 이름이어야 한다. 지우는 일은 하지 않는다)
//  · index.html 에서 시작해 실제로 불러오는 js 만 담는다(개발용 화면과 시험용 파일은 빠진다)
//  · shared/* 에서 쓰는 것만 ./shared/* 로 담는다(글꼴은 쓰는 것만)
//  · 파일 형식·크기·개수, 쓰면 안 되는 말, 막히는 기능, 바깥 주소를 검사한다
//  · <폴더>.files.json 에 공개 도구에 넘길 목록 [{as, path}] 을 적는다
import fs from 'fs'; import path from 'path'; import {fileURLToPath,pathToFileURL} from 'url'; import {spawnSync} from 'child_process';
const G=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'); const [game,outArg]=process.argv.slice(2);
if(!game||!outArg){ console.log('쓰는 법: node tools/assemble.mjs <g1|g2|g3> <새 폴더>'); process.exit(1) }
const out=path.resolve(outArg); if(fs.existsSync(out)){ console.log('이미 있는 폴더입니다: '+out); process.exit(1) }
const OK=new Set('html js mjs css json csv txt md xml svg png jpg webp gif ico mp3 wav ogg mp4 webm wasm woff2 woff ttf otf'.split(' '));
const src=as=>as.startsWith('shared/')?path.join(G,as):path.join(G,game,as);          // 공개 경로 → 실제 파일
const has=as=>{ try{ return fs.statSync(src(as)).isFile() }catch{ return false } };
const walk=d=>{ const r=[]; const go=p=>{ for(const e of fs.readdirSync(p,{withFileTypes:true})){ if(e.name.startsWith('.')) continue; const f=path.join(p,e.name); e.isDirectory()?go(f):r.push(f) } }; if(fs.existsSync(d)) go(d); return r };
const files=new Set(), warn=[], fail=[], dynamicDirs=new Set();
// 게시된 화면은 주소 맨 위가 아니라 /_f/<판>/ 아래에서 열린다. '../' 가 하나 많은 주소는 개발 서버에서는 되고 게시하면 403 이 된다 → 여기서 막는다
const climb=new Set();
const norm=(from,spec)=>{ if(spec==='three') return 'shared/vendor/three.module.js'; if(spec.startsWith('three/addons/')) return 'shared/vendor/addons/'+spec.slice(13);
  if(!/^\.{1,2}\//.test(spec)) return null; const p=path.posix.normalize(path.posix.join(path.posix.dirname(from),spec.split('?')[0])); if(p.startsWith('../')) climb.add(`${from} → ${spec}`); return p.replace(/^(\.\.\/)+/,'') };
// 주석을 지운다. 왼쪽에서 오른쪽으로 한 번에 읽어, 줄 주석 속의 "폴더/*.js" 를 긴 주석의 시작으로 잘못 보지 않는다(그러면 아래 import 줄까지 지워져 파일이 빠진다)
const strip=s=>s.replace(/("[^"\\\n]*(?:\\.[^"\\\n]*)*"|'[^'\\\n]*(?:\\.[^'\\\n]*)*'|`[^`\\]*(?:\\[\s\S][^`\\]*)*`)|\/\*[\s\S]*?\*\/|(?<![:\\])\/\/[^\n]*/g,(m,str)=>str||'');
// 1) js 를 따라가며 모은다
const q=[]; const add=(as,why)=>{ if(!as||files.has(as)) return; if(!has(as)){ warn.push('없는 파일: '+as+' ← '+why); return } files.add(as); if(/\.m?js$/.test(as)) q.push(as) };
if(!has('index.html')){ console.log('index.html 이 없습니다'); process.exit(1) }
files.add('index.html'); const html=fs.readFileSync(src('index.html'),'utf8');
for(const m of html.matchAll(/(?:src|href)=["']([^"'#]+)["']/g)) if(!/^(https?:|data:)/.test(m[1])) add(norm('index.html',m[1].startsWith('.')?m[1]:'./'+m[1]),'index.html');
for(const m of html.matchAll(/<script[^>]*type=["']module["'][^>]*>([\s\S]*?)<\/script>/g)) for(const i of m[1].matchAll(/(?:from|import)\s*\(?\s*["']([^"']+)["']/g)) add(norm('index.html',i[1]),'index.html');
while(q.length){ const f=q.shift(); const t=strip(fs.readFileSync(src(f),'utf8')); if(f.includes('/vendor/')&&t.length>400000&&!/three\.module|three\.core/.test(f)) continue;
  for(const m of t.matchAll(/(?:\bfrom|\bimport)\s*\(?\s*(["'])([^"'\n]+)\1/g)) add(norm(f,m[2]),f);
  for(const m of t.matchAll(/new URL\(\s*(["'`])([^"'`$\n]+)\1\s*,\s*import\.meta\.url/g)){ const p=norm(f,/^\./.test(m[2])?m[2]:'./'+m[2]); if(p&&has(p)) add(p,f) }
  // 이름을 넘겨 부르는 것(예: opt('../../shared/campaign.js'))도 담는다. 실제로 있는 파일만, 없으면 '선택' 이라고 알린다
  if(!f.includes('/vendor/')) for(const m of t.matchAll(/(["'`])(\.{1,2}\/[^"'`\s$?]+\.m?js)\1/g)){ const p=norm(f,m[2]); if(p&&has(p)) add(p,f); else if(p) warn.push('없는 파일(선택으로 부름): '+p+' ← '+f) }
  for(const m of t.matchAll(/import\(\s*`([^`]*)`/g)){ const pre=m[1].split('${')[0]; const p=norm(f,pre+'x'); if(p) dynamicDirs.add(path.posix.dirname(p)+' ← '+f) }
  for(const m of t.matchAll(/import\(\s*new URL\(\s*`([^`]*)`/g)){ const pre=m[1].split('${')[0]; const p=norm(f,pre+'x'); if(p) dynamicDirs.add(path.posix.dirname(p)+' ← '+f) }
  for(const d of [...dynamicDirs]){ const dir=d.split(' ← ')[0]; const base=dir.startsWith('shared')?path.join(G,dir):path.join(G,game,dir); if(fs.existsSync(base)) for(const e of fs.readdirSync(base)) if(/\.m?js$/.test(e)) add(dir+'/'+e,d) } }
// 2) 그림·소리·글꼴
for(const f of walk(path.join(G,game,'assets'))) files.add(path.relative(path.join(G,game),f).split(path.sep).join('/'));
for(const f of walk(path.join(G,game,'css'))) files.add(path.relative(path.join(G,game),f).split(path.sep).join('/'));
const text=()=>[...files].filter(f=>/\.(js|mjs|css|html|json)$/.test(f)&&!f.includes('/vendor/')).map(f=>[f,fs.readFileSync(src(f),'utf8')]);
const all=text().filter(([f])=>!/assets\/.*\.json$/.test(f)||fs.statSync(src(f)).size<200000);
const uses=re=>all.some(([,t])=>re.test(t));
if(uses(/shared\/audio\.js|audio\.json/)||files.has('shared/audio.js')){ for(const d of ['sfx','music']) for(const f of walk(path.join(G,'shared',d))){ const own=/^p_(g\d)/.exec(path.basename(f)); if(own&&own[1]!==game) continue; /* 한 게임만 쓰는 소리 묶음(p_g3….mp3)은 그 게임에만 담는다 */ files.add('shared/'+d+'/'+path.basename(f)) } if(has('shared/audio.json')) files.add('shared/audio.json') }
for(const f of walk(path.join(G,'shared/img'))){ const n=path.relative(path.join(G,'shared'),f).split(path.sep).join('/'); if(uses(new RegExp(path.basename(f).replace(/[.]/g,'\\.')))||uses(/shared\/img\/\$\{|img\/\$\{/)) files.add('shared/'+n) }
for(const f of walk(path.join(G,'shared'))){ const n=path.relative(path.join(G,'shared'),f).split(path.sep).join('/'); if(/^(vendor|sfx|music|fonts|img)\//.test(n)||/\.m?js$/.test(n)||/demo/.test(n)) continue; const b=path.basename(n).replace(/[.]/g,'\\.'); if(uses(new RegExp(b))) files.add('shared/'+n) }
let fontCss=null; if(files.has('shared/fonts/fonts.css')||uses(/shared\/fonts\/fonts\.css/)){ const css=fs.readFileSync(path.join(G,'shared/fonts/fonts.css'),'utf8'); const keep=[]; for(const m of css.matchAll(/@font-face\{[^}]*\}/g)){ const fam=(m[0].match(/font-family:\s*['"]?([^;'"]+)/)||[])[1]; const file=(m[0].match(/url\(\.?\/?([^)'"]+)/)||[])[1]; const used=all.some(([f,t])=>f!=='shared/fonts/fonts.css'&&f!=='shared/credits.js'&&t.includes(fam)); if(used){ keep.push(m[0]); files.add('shared/fonts/'+file) } }
  fontCss='/* SIL Open Font License 1.1 글꼴. 이 게임이 쓰는 것만 담았습니다. */\n'+keep.join('\n')+'\n'; files.add('shared/fonts/fonts.css') }
// 3) 복사. tools/<게임>/slim.mjs 가 있으면 그 게임은 나가는 파일을 줄여 담는다: skip(as), slim(as,원본)->Buffer|null, extra()->[{as,data}], notes()
const slimP=path.join(G,'tools',game,'slim.mjs'), lean=fs.existsSync(slimP)?await import(pathToFileURL(slimP).href):null; if(lean) for(const as of [...files]) if(lean.skip?.(as)) files.delete(as);
fs.mkdirSync(out,{recursive:true}); const list=[]; let total=0; const sizes=[];
// 다른 게임만 쓰는 소리 묶음(p_g3….mp3)은 이 게임에 담지 않으므로, 소리 목록에서도 그 소리를 뺀다(없는 파일을 찾지 않게). 뺄 것이 없으면 원본을 그대로 복사한다
function ownSounds(f){ const d=JSON.parse(fs.readFileSync(f,'utf8')), gone=new Set(); for(const [n,v] of Object.entries(d.sfx||{})){ const own=/^p_(g\d)/.exec(path.basename(v.files?.[0]||'')); if(own&&own[1]!==game){ gone.add(n); delete d.sfx[n] } } if(!gone.size) return null; for(const v of Object.values(d.music||{})) if(v.warm) v.warm=v.warm.filter(n=>!gone.has(n)); return JSON.stringify(d) }
for(const as of [...files].sort()){ const ext=path.extname(as).slice(1).toLowerCase(); if(!OK.has(ext)){ fail.push('못 올리는 형식: '+as); continue } const dst=path.join(out,as); fs.mkdirSync(path.dirname(dst),{recursive:true});
  const thin=lean?.slim?.(as,src(as)), mine=as==='shared/audio.json'?ownSounds(src(as)):null; if(as==='shared/fonts/fonts.css'&&fontCss) fs.writeFileSync(dst,fontCss); else if(thin) fs.writeFileSync(dst,thin); else if(mine) fs.writeFileSync(dst,mine); else fs.copyFileSync(src(as),dst); const s=fs.statSync(dst).size; total+=s; sizes.push([s,as]); if(s>30*1048576) fail.push('파일이 너무 큽니다: '+as); if(s===0) warn.push('빈 파일: '+as); list.push({as,path:dst}) }
if(lean?.extra) for(const {as,data} of lean.extra()){ const dst=path.join(out,as); fs.mkdirSync(path.dirname(dst),{recursive:true}); fs.writeFileSync(dst,data); total+=data.length; sizes.push([data.length,as]); list.push({as,path:dst}) }
if(lean?.notes) warn.push(...lean.notes());
fs.writeFileSync(out+'.files.json',JSON.stringify(list));
// 3-1) 폴더 밖을 부르는 주소: js 의 import(위에서 모음) · css 의 url() · js 글 속의 화면 기준 주소(url(../ 나 src:'../ 는 화면 주소에서 세므로 언제나 밖이다)
for(const [f,t0] of text()){ if(/\.css$/.test(f)) for(const m of t0.replace(/\/\*[\s\S]*?\*\//g,'').matchAll(/url\(\s*['"]?(\.\.?\/[^'")]+)/g)){ const n=norm(f,m[1]); if(n&&!has(n)) fail.push(`css 가 부르는 파일이 없습니다: ${m[1]} ← ${f}`) }
  if(/\.m?js$/.test(f)){ const t=strip(t0); for(const m of t.matchAll(/(?:url\(\s*|(?:src|href|poster)\s*[:=]\s*["'`])(\.\.\/[^"'`)\s]+)/g)) climb.add(`${f} → ${m[1]} (화면 기준 주소는 './' 로)`) } }
for(const c of climb) fail.push('폴더 밖을 부릅니다(게시하면 열리지 않음): '+c);
// 4) 글과 기능 검사
const BAD=[['괴뢰'],['되놈'],['떼놈'],['오랑캐'],['섬멸'],['몰살'],['253전'],['100% 전달'],['전액 전달'],['이 영웅에게 후원'],['직접 돈이 갑니다'],['국가보훈부와 함께'],['유엔 공식'],['유공자회 공식'],['가챠'],['뽑기권'],['랜덤박스'],['확률형'],['흑인 부대'],['영웅 획득'],['영웅 수집'],['희귀 영웅']];
const API=[[/\b(?:window\.)?alert\s*\(/,'alert'],[/(?<![\w.])confirm\s*\(/,'confirm'],[/(?<![\w.])prompt\s*\(/,'prompt'],[/window\.open\s*\(/,'window.open'],[/navigator\.serviceWorker/,'서비스 워커'],[/navigator\.sendBeacon/,'바깥 전송'],[/\bdebugger\b/,'debugger']];
for(const [f,t0] of all){ if(f.includes('vendor')) continue; const t=/\.m?js$/.test(f)?strip(t0):t0; for(const [w] of BAD) if(t.includes(w)) warn.push(`쓰지 않을 말 "${w}": ${f}`); if(/\.(m?js|html)$/.test(f)) for(const [re,n] of API) if(re.test(t)) warn.push(`막히는 기능 ${n}: ${f}`);
  for(const m of t.matchAll(/https?:\/\/[^\s"'`)<>\\]+/g)) if(!/w3\.org|^https?:\/\/(127\.0\.0\.1|localhost)/.test(m[0])&&!/shared\/(heroes|nations|campaign|record)\.js/.test(f)) warn.push(`바깥 주소 ${m[0].slice(0,80)}: ${f}`); if(/\bTODO\b|\bFIXME\b|lorem ipsum/i.test(t)) warn.push('남은 메모(TODO): '+f) }
if(!/<title>[^<]{2,}<\/title>/.test(html)) fail.push('제목이 없습니다'); if(!/name=["']viewport["']/.test(html)) fail.push('viewport 가 없습니다'); if(!/name=["']claude:search["']/.test(html)) warn.push('claude:search 설명이 없습니다'); if(!/<html[^>]+lang=["']ko/.test(html)) warn.push('lang="ko" 가 없습니다');
if(/battle\.html|mission\.html|field\.html/.test([...files].join(' '))) warn.push('개발용 화면이 섞였습니다');
sizes.sort((a,b)=>b[0]-a[0]);
console.log(`파일 ${list.length}개, ${(total/1048576).toFixed(1)}MB → ${out}`); console.log('큰 파일:',sizes.slice(0,8).map(([s,n])=>`${n} ${(s/1024).toFixed(0)}KB`).join(', '));
const kinds={}; for(const [s,n] of sizes){ const k=n.split('/').slice(0,n.startsWith('shared/')?2:2).join('/'); kinds[k]=(kinds[k]||0)+s } console.log('묶음별:',Object.entries(kinds).sort((a,b)=>b[1]-a[1]).slice(0,10).map(([k,s])=>`${k} ${(s/1048576).toFixed(1)}MB`).join(', '));
if(dynamicDirs.size) console.log('이름을 만들어 부르는 폴더(모두 담음):',[...new Set([...dynamicDirs].map(x=>x.split(' ← ')[0]))].join(', '));
// 모든 모듈의 문법(중복 선언 포함)과 import 가 가리키는 파일을 한 번에 본다
{ const r=spawnSync(process.execPath,['--experimental-vm-modules','--no-warnings',path.join(G,'tools/check_syntax.mjs'),game,'shared'],{encoding:'utf8'}); if(r.status) for(const l of (r.stdout+r.stderr).split('\n')) if(/^(문법|없음)/.test(l)) fail.push(l.slice(0,200)) }
const uniq=a=>[...new Set(a)]; console.log('주의 '+uniq(warn).length+'건'+(warn.length?'\n - '+uniq(warn).slice(0,60).join('\n - '):'')); console.log('실패 '+uniq(fail).length+'건'+(fail.length?'\n - '+uniq(fail).join('\n - '):'')); process.exit(fail.length?1:0);
