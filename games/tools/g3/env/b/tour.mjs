// 묶은 3안(진짜 게임)에서 여러 전투의 무대를 차례로 열어 싸우는 장면을 찍는다. test/pub.mjs 의 --do 로 쓴다.
//   B="전투:초[:yaw],…" O=<앞이름> test/heavy node test/pub.mjs <묶은 폴더> --size 844x390 --dpr 1 --touch --query 'q=high&seed=1' --time 170 --do tools/g3/env/b/tour.mjs --out <아무 그림>
export default async ({page, ev, sleep, log}) => {
  const O = process.env.O;
  for (const s of process.env.B.split(',')) {
    const [id, t] = s.split(':'), T0 = Date.now(); ev(i => { window.__game.goto(i) }, 'field:' + id).catch(e => log('!', id, String(e).slice(0, 200)));
    let ok = 0; for (let i = 0; i < 260; i++) { ok = await ev(b => { const G = window.__game, S = G.app?.field?.state; return G.state.screen === 'field' && !G.state.busy && G.state.chapter === b && S && S.phase !== 'load' ? 1 : 0; }, id).catch(() => 0); if (ok) break; if (i % 20 === 19) log(((Date.now() - T0) / 1000).toFixed(0) + '초', JSON.stringify(await ev(() => ({s: window.__game.state.screen, b: window.__game.state.busy, c: window.__game.state.chapter, p: window.__game.app?.field?.state?.phase})).catch(() => 0))); await sleep(250); }
    if (!ok) { log('안 열림', id, JSON.stringify(await ev(() => ({s: window.__game.state.screen, c: window.__game.state.chapter, p: window.__game.app?.field?.state?.phase})).catch(() => 0))); continue; }
    const L = ((Date.now() - T0) / 1000).toFixed(0);
    await ev(async T => { const G = window.__game; G.autoplay?.(true); for (let k = 0; k < T * 20; k++) { G.step(50, false); if (k % 40 === 0) await new Promise(r => setTimeout(r, 0)); } }, +t).catch(e => log('!', id, String(e).slice(0, 200)));
    await sleep(500); await page.screenshot({path: `${O}_${id}.png`, timeout: 60000}).catch(() => log('그림 안 됨', id));
    log(id, t, '여는 데 ' + L + '초, 모두 ' + ((Date.now() - T0) / 1000).toFixed(0) + '초', JSON.stringify(await ev(() => { const f = window.__game.app.field, s = f.state, q = f.stats?.() || {}; return {t: +s.time.toFixed(1), alive: s.alive, phase: s.phase, draws: q.drawCalls, tris: q.tris, env: f.F.world.env.id}; }).catch(() => 0)));
  }
};
