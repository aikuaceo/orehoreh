// 전투 그림을 여러 장 빨리 찍는다(--do 순서). LOOK="daejeon:60,incheon:60" 는 전투:초, HUD=0 이면 장치를 숨긴다. BOT=attack|defend|auto
//   LOOK=haman:60 HEAVY_WAIT=2400 test/first node test/shot.mjs g1 --size 844x390 --dpr 1 --touch --query "q=high&nofx&seed=1" --time 240 --do test/g1_look.mjs --out art/g1lead/look/a.png
export default async ({page, shot, ev, sleep, log}) => {
  const until = async (f, ms = 40000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await ev(f).catch(() => 0)) return true; await sleep(100); } return false; };
  for (const q of (process.env.LOOK || 'chuncheon:45').split(',')) { const [id, ...ts] = q.split(':'); let first = true;
    for (const t of ts) { try {
      if (first) { await ev(() => window.__hold?.(0)); const n = await ev(id => { const G = window.__game, b = G.app.camp.byId(id); G.unlock(b.order); return b.order; }, id); await ev(id => window.__game.goto('battle:' + id), id); if (!await until(() => window.__game.app.cur?.battle?.state?.phase === 'fight')) { log('!! 안 열림 ' + id); break; } first = false; void n; }
      const r = await ev(async ([t, hud]) => { window.__hold?.(1); const G = window.__game, c = G.app.cur, S = c.battle.state; G.autoplay(true); while (S.t < t - .9 && S.phase === 'fight') { for (let i = 0; i < 15; i++) c.step(1 / 30, false); await new Promise(r => setTimeout(r, 0)); } if (hud === '0') c.hud.el.style.visibility = 'hidden'; for (let i = 0; i < 26; i++) { c.step(1 / 30, true); if (i % 4 === 0) await new Promise(r => setTimeout(r, 0)); } return [S.t.toFixed(1), S.phase]; }, [+t, process.env.HUD || '1']);
      log(id, r.join(' ')); await shot(id + '_' + t); } catch (e) { log('!! ' + id + ' ' + String(e.message || e).slice(0, 200)); } } }
};
