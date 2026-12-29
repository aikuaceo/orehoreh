// 짧게 쓴 CSS(12u)를 게임이 쓰는 보통 CSS(calc(12*var(--u)))로 바꾼다:  node css.mjs   (tools/g3/ui/css/*.css → g3/css/ui.css 하나)
// 12t 는 글자 크기용: calc(12*var(--t)). --t 는 글자 크기 설정(보통/크게)이 곱해진 단위.
import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const H=path.dirname(fileURLToPath(import.meta.url)), src=path.join(H,'css'), out=path.join(H,'../../../g3/css');
let all='/* tools/g3/ui/css/*.css 에서 만든 파일입니다. 고칠 때는 그쪽을 고치고 node tools/g3/ui/css.mjs */\n';
for(const f of ['base','hud','title','screens','war','pops','story'].map(n=>n+'.css')){ let s=fs.readFileSync(path.join(src,f),'utf8'); s=s.replace(/(^|[\s(,:+*\/-])(-?(?:\d+\.?\d*|\.\d+))([ut])(?=[\s;,)!}\/]|$)/gm,(m,a,n,k)=>`${a}calc(${n}*var(--${k}))`); all+=`\n/* ═══ ${f} ═══ */\n`+s }
fs.writeFileSync(path.join(out,'ui.css'),all);
console.log('css ok');
