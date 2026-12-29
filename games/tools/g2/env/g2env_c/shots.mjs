// 여러 장소·변형·시점을 브라우저 한 번에 찍는다(g2env_c). JOBS_FILE = [{id, v:{변형}, tag, views:[{n,home,pos,yaw,pitch,fov,look,debug,js,step}]}]
// 셰이더 오류와 그리기 횟수를 장소마다 따로 적는다. 사진은 jpg. 한 일감은 60초 안팎이어야 하므로 LIMIT_S(기본 42초)가 지나면 다음 장면을 시작하지 않는다.
import fs from 'node:fs';
import { walkIn, seeIn, BATTLE } from './walk_in.mjs';
export default async ({ page, ev, log: say }) => {
  const LOG = process.env.OUT_DIR + '.log', log = t => { fs.appendFileSync(LOG, t + '\n'); say(t) }; // 도중에 멈춰도 기록이 남게 바로 적는다
  const JOBS = JSON.parse(fs.readFileSync(process.env.JOBS_FILE, 'utf8')), OUT = process.env.OUT_DIR, T0 = Date.now(), LIM = +(process.env.LIMIT_S || 42) * 1000;
  let bad = []; page.on('console', m => { if (m.type() === 'error' || /Shader|program not valid|WebGL/.test(m.text())) bad.push(m.text().slice(0, 700)) }); page.on('pageerror', e => bad.push(String(e.stack || e).slice(0, 700)));
  // 초안: DRAFT 폴더(기본 art/g2env_c/draft) 안에 g2/js/… 와 같은 자리로 둔 파일이 있으면 그것을 대신 읽는다. 남들이 쓰는 파일을 건드리지 않고 시험하려고
  const DR = process.env.DRAFT, used = new Set(), LIVE = new URL('../../../../g2', import.meta.url).pathname; await page.route(/\/js\/.*\.js/, r => { const u = new URL(r.request().url()).pathname, d = DR && fs.existsSync(DR + '/g2' + u) ? DR + '/g2' + u : null; if (d) used.add(u);
    if (/\/js\/world\/places\//.test(u)) return r.fulfill({ body: fs.readFileSync(d || LIVE + u, 'utf8').replace('export async function build(k) {', 'export async function build(k) { if (!k.see) k.see = globalThis.__see || null;'), contentType: 'text/javascript' }); // 진짜 임무처럼 적이 다닐 길을 장소에 넘긴다
    return d ? r.fulfill({ path: d, contentType: 'text/javascript' }) : r.continue() });
  for (const j of JOBS) {
    if (Date.now() - T0 > LIM) { log(`[${j.tag}] 시간이 다 되어 건너뜀`); continue }
    try {
      if (BATTLE[j.tag]) await ev(`(${seeIn.toString()})(${JSON.stringify(BATTLE[j.tag])}).then(s=>{ window.__see = s; return 0 })`); else await ev('(window.__see = null, 0)'); // 진짜 임무처럼 적이 다닐 길을 넘긴다: 그 눈길을 덮는 나무가 빠진다
      bad = []; const t0 = Date.now(); await ev(`(async()=>{ await __game.goto(${JSON.stringify(j.id)}, ${JSON.stringify(j.v || {})}); return 1 })()`);
      log(`[${j.tag}] ${Date.now() - t0}ms ` + await ev('JSON.stringify({s:__env.stat,b:__env.buildMs,c:__env.spots.cover.length,m:__env.spots.mg.map(q=>q.id).join(" ")})'));
      if (j.setup) await ev(`(()=>{const e=__env;${j.setup}})()`);
      for (const v of j.views) {
        if (Date.now() - T0 > LIM + 12000) { log(`[${j.tag}] ${v.n} 시간이 다 되어 건너뜀`); continue }
        const { n, js, step, ...c } = v; await ev(`__game.cam(${JSON.stringify({ debug: false, ...c })})&&0`);
        if (js) await ev(`(()=>{const e=__env,g=__game.gfx,gr=(o)=>{const c=JSON.parse(JSON.stringify(g.grade));for(const k in o)if(k==='fog')Object.assign(c.fog,o.fog);else c[k]=o[k];g.setGrade(c)};${js}})()`);
        await ev(`__game.step(${step ?? 160})&&0`); await ev(`__game.cam(${JSON.stringify({ debug: false, ...c })})&&0`);
        const s = JSON.parse(await ev('JSON.stringify(__game.stats?.()||{})')); await page.evaluate('window.__hold&&window.__hold(1)').catch(() => {});
        try { await page.screenshot({ path: `${OUT}/${j.tag}_${n}.jpg`, type: 'jpeg', quality: 93, timeout: 60000 }) } finally { await page.evaluate('window.__hold&&window.__hold(0)').catch(() => {}) }
        let sh = ''; if (v === j.views[0]) { let c = 0, t = 0; for (let q = 0; q < 3; q++) { await ev('__game.step(16)&&0'); const z = JSON.parse(await ev('JSON.stringify(__game.stats?.()||{})')); if (z.tris > t) { t = z.tris; c = z.drawCalls } } sh = ` (그림자를 새로 그리는 장면 ${c} / ${t})` } // 그림자 지도를 새로 그리는 장면의 무게도 잰다
        log(`  ${n} 그리기 ${s.drawCalls} 삼각형 ${s.tris} ${s.res || ''}${sh}`);
        if (v === j.views[0] && BATTLE[j.tag] && !process.env.NOWALK) log('  ' + await ev(`(${walkIn.toString()})(${JSON.stringify(BATTLE[j.tag])}).catch(e=>'셈 실패 '+e.message)`)); // 걸어오는 적이 나무에 가리는가
      }
    } catch (e) { log(`[${j.tag}] 실패: ${e.message || e}`) }
    if (bad.length) log(`  !! [${j.tag}] 콘솔 ${bad.length}건: ` + [...new Set(bad)].slice(0, 4).join('\n     '));
  }
  log('초안 ' + [...used].join(' '));
};
