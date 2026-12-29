// 공개용 폴더의 작은 자료 파일을 짝끼리 한 파일로 묶어 파일 수를 줄인다(한 판에 512개까지만 올릴 수 있다).
// 쓰는 법: node tools/bundle.mjs <assemble.mjs 가 만든 폴더> <새 폴더> [--max 440] [--few: 모자란 만큼만, 작은 짝부터]
//  · 늘 함께 쓰는 것끼리만 묶는다: 이름.json + 이름_a.webp + 이름_n.jpg … 그래서 쓸데없이 더 받는 것이 없다
//  · 게임 코드는 고치지 않는다. index.html 맨 앞에 작은 packs.js 를 넣어 fetch 와 그림 불러오기가 묶음에서 꺼내 가게 한다
//  · CSS 와 글(HTML) 안에서 쓰는 그림(assets/ui, shared/img, shared/record_img, 글꼴)은 묶지 않는다
//  · 그래도 많으면 효과음(shared/sfx 의 p_*), 같은 사람의 여름 몸과 겨울 몸, 이야기 배경, 드문 나라의 옷 그림을 차례로 더 묶는다
import fs from 'fs'; import path from 'path';
const [srcA,outA,...rest]=process.argv.slice(2); if(!srcA||!outA){ console.log('쓰는 법: node tools/bundle.mjs <모은 폴더> <새 폴더> [--max 440]'); process.exit(1) }
const max=+(rest[rest.indexOf('--max')+1]||440)||440, src=path.resolve(srcA), out=path.resolve(outA); if(fs.existsSync(out)){ console.log('이미 있는 폴더입니다: '+out); process.exit(1) }
const list=[]; (function go(d){ for(const e of fs.readdirSync(d,{withFileTypes:true})){ const f=path.join(d,e.name); e.isDirectory()?go(f):list.push(path.relative(src,f).split(path.sep).join('/')) } })(src); list.sort();
const size=f=>fs.statSync(path.join(src,f)).size, IMG=/\.(webp|jpg|png)$/, DATA=/\.(webp|jpg|png|json|mp3)$/;
// 글자로 적힌 자리(CSS, style, <img src=…>)에서 이름이 그대로 나오는 파일은 건드리지 않는다
const css=list.filter(f=>/\.css$/.test(f)).map(f=>[f,fs.readFileSync(path.join(src,f),'utf8')]), keep=new Set();
for(const [f,t] of css) for(const m of t.matchAll(/url\(\s*['"]?([^)'"]+)/g)) if(!/^(data:|#)/.test(m[1])) keep.add(path.posix.normalize(path.posix.join(path.posix.dirname(f),m[1].split(/[?#]/)[0])));
const js=list.filter(f=>/\.m?js$/.test(f)&&!f.includes('/vendor/')).map(f=>[f,fs.readFileSync(path.join(src,f),'utf8')]);
// assets/chars/…/art 의 상반신은 style 의 background-image 로 쓰므로 묶으면 안 보인다. assets/ui 에서는 fetch 로 부르는 bg 와 bust 만 묶을 수 있다
const can=f=>DATA.test(f)&&!keep.has(f)&&(/^assets\/ui\/(bg|bust)\//.test(f)||!/^assets\/ui\/|^assets\/chars\/(\w+\/)?art\/|^shared\/(img|record_img|fonts|vendor)\//.test(f));
for(const [f,t] of js) if(/new (Shared)?Worker\(|importScripts\(/.test(t)) console.log('살펴볼 것: 일꾼(Worker)이 있습니다. 그 안의 fetch 는 묶음을 모릅니다 → '+f);
// 1) 짝 찾기
const has=new Set(list), stem=f=>{ const b=f.replace(/\.[a-z0-9]+$/,''); return IMG.test(f)&&!has.has(b+'.json')?b.replace(/_[a-z]\d?$/,''):b }, G=new Map();
for(const f of list) if(can(f)&&!/\.mp3$/.test(f)&&!/^assets\/ui\//.test(f)){ const k=stem(f); (G.get(k)||G.set(k,[]).get(k)).push(f) }
let packs=[...G].filter(([,v])=>v.length>1).map(([k,v])=>({k,v})), count=()=>list.length+1-packs.reduce((a,p)=>a+p.v.length-1,0);
// 1-2) --few: 모자란 만큼만 묶는다. 작은 짝부터 묶어 큰 그림(묶으면 글자로 바뀌어 셋에 하나꼴로 커짐)은 낱개로 남긴다 → 받는 양이 준다
if(rest.includes('--few')){ const L=packs.map(p=>({p,w:p.v.reduce((a,f)=>a+(IMG.test(f)?size(f):0),0)/(p.v.length-1)})).sort((a,b)=>a.w-b.w); packs=[]; for(const {p} of L){ if(count()<=max) break; packs.push(p) } }
// 2) 모자라면 효과음을 둘, 셋, 넷씩
const sfx=list.filter(f=>/^shared\/sfx\/p_.*\.mp3$/.test(f)); for(let n=2;count()>max&&n<=6;n++){ packs=packs.filter(p=>!p.s); for(let i=0;i<sfx.length;i+=n) if(sfx.slice(i,i+n).length>1) packs.push({s:1,k:'shared/sfx/'+path.basename(sfx[i],'.mp3'),v:sfx.slice(i,i+n)}) }
// 2-2) 그래도 모자라면 차례로. merge: 이미 있는 묶음과 낱개를 이름으로 모아 하나로
const merge=(re,name)=>{ const M=new Map(); for(const f of list) if(can(f)&&re.test(f)){ const k=name(f); if(k) (M.get(k)||M.set(k,[]).get(k)).push(f) } for(const [k,v] of M) if(v.length>1){ const set=new Set(v); packs=packs.filter(p=>{ if(!p.v.some(f=>set.has(f))) return true; for(const f of p.v) if(!set.has(f)){ set.add(f); v.push(f) } return false }); packs.push({k,v:v.sort()}) } };
const every=n=>{ const L=list.filter(f=>/^assets\/ui\/bg\//.test(f)); return f=>'assets/ui/bg/'+path.basename(L[Math.floor(L.indexOf(f)/n)*n],'.webp') };
const more=[
  ['쓰지 않는 옛 상반신',()=>{ const ix=has.has('assets/chars/art/index.json')?JSON.parse(fs.readFileSync(path.join(src,'assets/chars/art/index.json'),'utf8')):{}; merge(/^assets\/ui\/bust\//,f=>ix[path.basename(f,'.webp')]?.bust?'assets/ui/bust_old':null) }],
  ['참전국 사람의 여름·겨울 몸',()=>merge(/^assets\/chars\/(allies|ally)\/[a-z]+(_w)?\.(json|webp)$/,f=>{ const n=path.basename(f).replace(/(_w)?\.\w+$/,''); return has.has('assets/chars/allies/'+n+'.json')?'assets/chars/allies/'+n:null })],
  ['이야기 배경 둘씩',()=>merge(/^assets\/ui\/bg\//,every(2))],
  ['드문 나라의 옷 그림',()=>merge(/^assets\/chars\/crowd\/a_(co|et|gr|nl|ph|th|tr|ind)\.webp$/,f=>'assets/chars/crowd/a_'+(/a_(co|et|gr|nl)/.test(f)?'west':'asia'))],
  ['우리 부관의 여름·겨울 몸',()=>merge(/^assets\/chars\/ally\/[a-z]+(_w)?\.(json|webp)$/,f=>{ const n=path.basename(f).replace(/(_w)?\.\w+$/,''); return has.has('assets/chars/ally/'+n+'.json')?'assets/chars/ally/'+n:null })],
  ['이야기 배경 넷씩',()=>merge(/^assets\/ui\/bg\//,every(4))]], did=[]; for(const [n,f] of more) if(count()>max){ f(); did.push(n+' → '+count()) } if(did.length) console.log('더 묶음: '+did.join(' · '));
// 3) 쓰기
const inPack=new Set(packs.flatMap(p=>p.v)), T={}; fs.mkdirSync(out,{recursive:true}); const put=(as,b)=>{ const f=path.join(out,as); fs.mkdirSync(path.dirname(f),{recursive:true}); fs.writeFileSync(f,b) };
for(const p of packs){ const as='packs/'+p.k.replace(/^assets\//,'').replace(/^shared\//,'s_').replace(/[^\w가-힣]+/g,'_')+'.json'; if(T[as]) throw new Error('같은 묶음 이름: '+as); T[as]=p.v; const o={};
  for(const f of p.v){ const b=fs.readFileSync(path.join(src,f)); o[f]=/\.json$/.test(f)?'='+b.toString('utf8'):b.toString('base64') } put(as,JSON.stringify(o)) }
for(const f of list) if(!inPack.has(f)&&f!=='index.html') put(f,fs.readFileSync(path.join(src,f)));
put('packs.js',`// 작은 자료 파일을 짝끼리 묶은 것을 꺼내 주는 작은 도구(tools/bundle.mjs 가 만든다). 게임 코드는 원래 이름으로 부르면 된다.
(()=>{ const T=${JSON.stringify(T)};
const where={}, MIME={webp:'image/webp',jpg:'image/jpeg',png:'image/png',json:'application/json',mp3:'audio/mpeg'}; for(const p in T) for(const f of T[p]) where[f]=p;
const base=new URL('./',document.currentScript.src).href, get0=window.fetch.bind(window), open=new Map(), urls=new Map();
const key=u=>{ try{ const h=new URL(u,document.baseURI).href.split(/[?#]/)[0]; if(!h.startsWith(base)) return null; const k=decodeURIComponent(h.slice(base.length)); return where[k]?k:null }catch{ return null } };
const bytes=s=>{ if(Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const b=atob(s), n=b.length, a=new Uint8Array(n); for(let i=0;i<n;i++) a[i]=b.charCodeAt(i); return a };
// 묶음은 풀어서 잠깐만 들고 있는다(마지막으로 꺼낸 뒤 20초). 다시 찾으면 브라우저가 가진 것에서 다시 연다
const box=p=>{ let e=open.get(p); if(!e){ e={p:get0(base+p).then(r=>{ if(!r.ok) throw new Error('묶음을 불러오지 못했습니다 '+p+' '+r.status); return r.json() })}; e.p.catch(()=>open.delete(p)); open.set(p,e) } clearTimeout(e.t); e.t=setTimeout(()=>open.delete(p),2e4); return e.p };
const blob=k=>box(where[k]).then(o=>{ const s=o[k], type=MIME[k.split('.').pop()]; return new Blob([s[0]==='='?s.slice(1):bytes(s)],{type}) });
window.fetch=(q,o)=>{ const m=(o&&o.method)||(q&&q.method)||'GET', k=m==='GET'&&key(typeof q==='string'?q:q instanceof URL?q.href:q&&q.url); if(!k) return get0(q,o);
  return blob(k).then(b=>new Response(b,{status:200,headers:{'content-type':b.type,'content-length':String(b.size)}})) };
const D=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src'), want=new WeakMap();
const set=(im,v)=>{ const k=key(v); if(!k){ want.delete(im); D.set.call(im,v); return } want.set(im,k); if(urls.has(k)){ D.set.call(im,urls.get(k)); return }
  blob(k).then(b=>{ if(!urls.has(k)) urls.set(k,URL.createObjectURL(b)); if(want.get(im)===k) D.set.call(im,urls.get(k)) }).catch(()=>im.dispatchEvent(new Event('error'))) };
Object.defineProperty(HTMLImageElement.prototype,'src',{configurable:true,enumerable:true,get(){ return D.get.call(this) },set(v){ set(this,String(v)) }});
const A=Element.prototype.setAttribute; HTMLImageElement.prototype.setAttribute=function(n,v){ String(n).toLowerCase()==='src'?set(this,String(v)):A.call(this,n,v) };
window.__packs={where,open} })();
`);
const html=fs.readFileSync(path.join(src,'index.html'),'utf8'); if(!/<title>/.test(html)) throw new Error('index.html 에 제목이 없습니다'); put('index.html',html.replace(/(<\/title>)/,'$1\n<script src="./packs.js"></script>'));
// 4) 목록과 알림
const all=[]; (function go(d){ for(const e of fs.readdirSync(d,{withFileTypes:true})){ const f=path.join(d,e.name); e.isDirectory()?go(f):all.push({as:path.relative(out,f).split(path.sep).join('/'),path:f}) } })(out); fs.writeFileSync(out+'.files.json',JSON.stringify(all));
const mb=a=>(a.reduce((x,f)=>x+fs.statSync(f).size,0)/1048576).toFixed(1); console.log(`파일 ${list.length}개 → ${all.length}개, ${mb(list.map(f=>path.join(src,f)))}MB → ${mb(all.map(x=>x.path))}MB, 묶음 ${packs.length}개(효과음 묶음 ${packs.filter(p=>p.s).length}개)`);
const big=all.filter(x=>fs.statSync(x.path).size>30*1048576); if(big.length) console.log('너무 큰 파일: '+big.map(x=>x.as).join(', ')); if(all.length>500) console.log(`실패: 아직 ${all.length}개입니다. 한 판에 512개까지만 올릴 수 있습니다`); process.exit(big.length||all.length>500?1:0);
