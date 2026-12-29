// 사람 그림 여러 장을 한 번에: JOBS=<json 파일> test/first node test/shot.mjs g2 --size 420x560 --dpr 1.5 --page chars.html --query "ui=0" --out <abs.png> --do tools/g2/chars/people.mjs
//   json = [{type:'nk_rifle',clip:'run',t:.3,dist:3.2,fov:40,...}, ...]  값의 이름은 g2/js/chars/viewer.js 의 DEF 와 같다
import fs from 'fs';
export default async ({page,shot,ev,sleep,log})=>{ const J=JSON.parse(fs.readFileSync(process.env.JOBS,'utf8')); let i=0; for(const j of J){ const t=Date.now(); const s=await ev(`window.__game.set(${JSON.stringify({reset:true,...j})})`); await shot('p'+String(i++).padStart(2,'0')); log(i+' '+s+' '+(Date.now()-t)+'ms') } }
