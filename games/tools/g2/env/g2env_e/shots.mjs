// 여러 장소·변형·시점을 브라우저 한 번에 찍는다. 환경변수 JOBS = [{id, v:{변형}, tag, views:[{n,home,pos,yaw,pitch,fov,look,debug,js}]}]
import fs from 'node:fs';
export default async ({ page, shot, ev, sleep, log }) => {
  const JOBS = JSON.parse(process.env.JOBS_FILE ? fs.readFileSync(process.env.JOBS_FILE, 'utf8') : process.env.JOBS || '[]');
  for (const j of JOBS) {
    try {
      const t0 = Date.now(); await ev(`(async()=>{ await __game.goto(${JSON.stringify(j.id)}, ${JSON.stringify(j.v || {})}); return 1 })()`); const st = await ev('JSON.stringify({s:__env.stat,b:__env.buildMs,c:__env.spots.cover.length,m:__env.spots.mg.map(q=>q.id).join(" "),p:Object.keys(__env.paths).join(" ")})'); log(`[${j.tag}] ${Date.now() - t0}ms ${st}`);
      if (j.setup) await ev(`(()=>{const e=__env;${j.setup}})()`);
      for (const v of j.views) { const { n, js, step, ...c } = v; await ev(`__game.cam(${JSON.stringify({ debug: false, ...c })})&&0`); if (js) await ev(`(()=>{const e=__env,g=window.__game.gfx,gr=(o)=>{const c=JSON.parse(JSON.stringify(g.grade));for(const k in o)if(k==='fog')Object.assign(c.fog,o.fog);else c[k]=o[k];g.setGrade(c)};${js}})()`); await ev(`__game.step(${step ?? 200})&&0`); await ev(`__game.cam(${JSON.stringify({ debug: false, ...c })})&&0`); const s = await ev('JSON.stringify(__game.stats?.()||{})'); await shot(`${j.tag}_${n}`); log(`  ${n} ${s}`) }
    } catch (e) { log(`[${j.tag}] 실패: ${e.message || e}`) }
  }
};
