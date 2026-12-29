// 참전국 인사말에 쓰는 글자만 추린 글꼴을 만든다. 인사말을 고치면 한 번 돌리면 된다.
//   node tools/record_fonts.mjs [@fontsource 묶음을 푼 폴더]
// 원본: npm 의 @fontsource/noto-serif, noto-serif-ethiopic, noto-serif-thai, noto-serif-devanagari (모두 SIL OFL 1.1)
//   mkdir 폴더; cd 폴더; npm pack @fontsource/noto-serif …; 풀기
// 만드는 것: shared/fonts/record-*.woff2, shared/fonts/fonts.css 의 <record> 표시 사이
import fs from 'node:fs'; import path from 'node:path'; import {execFileSync} from 'node:child_process'; import {fileURLToPath,pathToFileURL} from 'node:url';
const G=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'), SRC=process.argv[2]||path.resolve(G,'../dev/record_fonts'), OUT=G+'/shared/fonts', CUT='/opt/art/bin/pyftsubset';
// 1) 쓰는 글자 모으기: 인사말이 있는 자료 파일을 모두 읽어 한글이 아닌 글자를 추린다
const chars=new Set(); const eat=v=>{ if(typeof v==='string') for(const c of v) chars.add(c); else if(v&&typeof v==='object') for(const x of Object.values(v)) eat(x) };
const N=await import(pathToFileURL(G+'/shared/nations.js')), H=await import(pathToFileURL(G+'/shared/heroes.js')); eat([N.KR,N.NATIONS,N.STORIES,H.HEROES.map(p=>p.nameOrig||'')]);
for(let i=32;i<127;i++) chars.add(String.fromCharCode(i)); for(const c of '’‘“”–—·¡¿') chars.add(c);
// 2) 글자 종류별 원본
const find=name=>{ const go=d=>{ for(const e of fs.readdirSync(d,{withFileTypes:true})){ const p=path.join(d,e.name); if(e.isDirectory()){ const r=go(p); if(r) return r } else if(e.name===name) return p } }; return go(SRC) };
const SETS=[
 ['latin','noto-serif-latin-400-normal.woff2',c=>c<0x100||(c>=0x2010&&c<=0x203a)||c===0x131],
 ['latin-ext','noto-serif-latin-ext-400-normal.woff2',c=>(c>=0x100&&c<0x250&&c!==0x131)||(c>=0x1e00&&c<0x1f00)],
 ['greek','noto-serif-greek-400-normal.woff2',c=>c>=0x370&&c<0x400],
 ['ethiopic','noto-serif-ethiopic-ethiopic-400-normal.woff2',c=>(c>=0x1200&&c<0x13a0)],
 ['thai','noto-serif-thai-thai-400-normal.woff2',c=>c>=0xe00&&c<0xe80],
 ['devanagari','noto-serif-devanagari-devanagari-400-normal.woff2',c=>(c>=0x900&&c<0x980)||c===0x200c||c===0x200d],
];
const hex=c=>'U+'+c.toString(16).toUpperCase(), css=[];
for(const [id,file,ok] of SETS){ const L=[...chars].map(c=>c.codePointAt(0)).filter(ok).sort((a,b)=>a-b); if(!L.length) continue; const src=find(file); if(!src){ console.log('원본 없음',file); process.exitCode=1; continue }
  const out=`${OUT}/record-${id}.woff2`; execFileSync(CUT,[src,'--unicodes='+L.map(hex).join(','),'--layout-features=*','--flavor=woff2','--output-file='+out]);
  css.push(`@font-face{font-family:'RecordNative';font-weight:400;font-display:swap;src:url(./record-${id}.woff2) format('woff2');unicode-range:${L.map(hex).join(',')}}`); console.log(id,L.length+'자',(fs.statSync(out).size/1024).toFixed(1)+'KB') }
// 3) 글꼴 목록의 우리 자리만 다시 쓴다
const A='/* <record> 참전국 인사말 글꼴: Noto Serif 계열, SIL OFL 1.1. tools/record_fonts.mjs 가 만든다 */', Z='/* </record> */', F=OUT+'/fonts.css'; let s=fs.readFileSync(F,'utf8').replace(/\s+$/,'\n'); const i=s.indexOf('/* <record>'), j=s.indexOf(Z), block=A+'\n'+css.join('\n')+'\n'+Z+'\n';
s=i>=0&&j>i?s.slice(0,i)+block+s.slice(j+Z.length).replace(/^\s+/,''):s+block; fs.writeFileSync(F,s); console.log('fonts.css 고침');
const used=[...chars].filter(c=>c.codePointAt(0)>127&&!/[가-힣ㄱ-ㅎㅏ-ㅣ]/.test(c)&&!SETS.some(([,,ok])=>ok(c.codePointAt(0)))); if(used.length) console.log('다른 글꼴로 나오는 글자:',used.join(' '));
