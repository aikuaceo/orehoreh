// 여러 장소·변형·시점을 진짜 브라우저 한 번에 찍는다(바탕: g2env_c 의 shots.mjs). JOBS_FILE = gl.mjs 와 같은 jobs.json. lens 는 화면 전체 시야각으로 바꿔 찍는다.
import fs from 'node:fs';
export default async ({ page, ev, log }) => {
  const JOBS = JSON.parse(fs.readFileSync(process.env.JOBS_FILE, 'utf8')), OUT = process.env.OUT_DIR, T0 = Date.now(), LIM = +(process.env.LIMIT_S || 150) * 1000, D = Math.PI / 180; let bad = [];
  page.on('console', m => { if (m.type() === 'error' || /Shader|program not valid|WebGL|NaN/.test(m.text())) bad.push(m.text().slice(0, 700)) }); page.on('pageerror', e => bad.push(String(e.stack || e).slice(0, 700)));
  for (const j of JOBS) {
    const tag = j.tag || j.id; if (Date.now() - T0 > LIM) { log(`[${tag}] 시간이 다 되어 건너뜀`); continue }
    try {
      bad = []; const t0 = Date.now(); await ev(`(async()=>{ await __game.goto(${JSON.stringify(j.id)}, ${JSON.stringify(j.v || {})}); return 1 })()`); log(`[${tag}] ${Date.now() - t0}ms ` + await ev('JSON.stringify({s:__env.stat,b:__env.buildMs,c:__env.spots.cover.length,m:__env.spots.mg.map(q=>q.id).join(" ")})'));
      for (const v of j.views) {
        const { n, js, step, lens, home, ...c } = v; const fov = lens ? 2 * Math.atan(Math.tan(lens * D / 2) * 422 / 230.1) / D : c.fov || 45; await ev(`(()=>{const e=__env,g=__game.gfx,gr=(o)=>{const c=JSON.parse(JSON.stringify(g.grade));for(const k in o)if(k==='fog')Object.assign(c.fog,o.fog);else c[k]=o[k];g.setGrade(c)};e.player.nest.visible=${!lens};e.setScope(${lens ? 1 : 0});g.setFogK(${lens ? .32 : 1});${js || ''}})()`);
        await ev(`__game.cam(${JSON.stringify({ debug: false, home: !!home, ...c, fov })})&&0`); await ev(`__game.step(${step ?? 160})&&0`); await ev(`__game.cam({})&&0`); const s = JSON.parse(await ev('JSON.stringify(__game.stats?.()||{})')); await page.evaluate('window.__hold&&window.__hold(1)').catch(() => { });
        try { await page.screenshot({ path: `${OUT}/${tag}_${n}.png`, timeout: 60000 }) } finally { await page.evaluate('window.__hold&&window.__hold(0)').catch(() => { }) } log(`  ${n} 그리기 ${s.drawCalls} 삼각형 ${s.tris} ${s.res || ''}`);
      }
    } catch (e) { log(`[${tag}] 실패: ${e.message || e}`) }
    if (bad.length) log(`  !! [${tag}] 콘솔 ${bad.length}건: ` + [...new Set(bad)].slice(0, 4).join('\n     '));
  }
};
