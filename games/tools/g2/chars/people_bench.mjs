// people.mjs 와 같고, 끝에 __game.bench 로 24명의 자세 셈 시간을 잰다
import fs from 'fs';
export default async ({page,shot,ev,sleep,log})=>{ const J=JSON.parse(fs.readFileSync(process.env.JOBS,'utf8')); let i=0; for(const j of J){ const t=Date.now(); const s=await ev(`window.__game.set(${JSON.stringify({reset:true,...j})})`); await shot('p'+String(i++).padStart(2,'0')); log(i+' '+s+' '+(Date.now()-t)+'ms') } for(let k=0;k<3;k++) log('bench '+JSON.stringify(await ev(`window.__game.bench({n:24})`))) }
