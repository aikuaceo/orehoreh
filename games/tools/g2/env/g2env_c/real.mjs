// 진짜 임무 화면 몇 장: shot.mjs 의 --do 로 쓴다. REAL='[{"t":8},{"t":30,"yaw":0,"pitch":-.05}]' = 싸움이 그 초에 이른 때. 자동 사수가 싸운다. {"t":6,"kill":1} = 6초가 지난 뒤 처음으로 적이 맞는 순간(탄환 카메라)
import fs from 'node:fs';
export default async ({ page, ev, log }) => {
  const L = JSON.parse(process.env.REAL || '[{"t":7},{"t":26},{"t":46}]'), OUT = process.env.OUT, T0 = Date.now(), LIM = +(process.env.LIMIT_S || 46) * 1000; let c = 0, t = 0;
  log('  임무가 열리기까지 ' + await ev('(performance.now()/1000).toFixed(1)') + '초');
  await ev('(()=>{const m=window.__game.m;m.autoplay(true);return 1})()');
  for (const s of L) {
    if (Date.now() - T0 > LIM) { log('시간이 다 되어 건너뜀 ' + s.t); continue }
    await ev(`(()=>{const m=window.__game.m;let k=0;while((m.fightT||0)<${s.t}&&k++<40&&!m.ended)m.step(m.fightT?Math.max(200,Math.min(8000,(${s.t}-m.fightT)*1000)):2500,20);return 1})()`); log(`  ${((Date.now() - T0) / 1000).toFixed(1)}초에 ${s.t}초째`);
    if (s.kill) for (let q = 0; q < (s.wall || 5); q++) { // 적이 맞는 순간을 옆에서 보는 장면까지 그리지 않고 나아간다(3초씩 끊어 가며)
      const z = JSON.parse(await ev(`(()=>{const m=window.__game.m;if(!m._wbc){m._wbc=1;m.wantBulletCam=l=>l&&l.actor&&l.actor.side==='enemy'?'special':null}let k=0,w=0;const T=performance.now();while(performance.now()-T<3000&&!m.ended){const a=performance.now();m.advance(m.bc.on?1/30:1/15);k++;w=Math.max(w,performance.now()-a);if(m.bc.on&&m.bc.eyeOn&&m.bc.hit&&m.bc.hold>${s.hold ?? .45})break}return JSON.stringify({k,w:Math.round(w),on:m.bc.on&&!!m.bc.hit,hold:+m.bc.hold?.toFixed?.(2),t:+m.fightT.toFixed(1),near:m.env.stat.near,stones:m.env.stat.nearStones})})()`));
      log(`  ${((Date.now() - T0) / 1000).toFixed(1)}초 탄환 카메라 ` + JSON.stringify(z)); if (z.on) break }
    if (s.yaw != null) await ev(`(()=>{const m=window.__game.m;m.autoplay(false);m.player.yaw=${s.yaw};m.player.pitch=${s.pitch ?? 0};return 1})()`);
    for (let q = 0; q < (+process.env.FR || 1); q++) { await ev("(()=>{window.__game.m.step(34,30);return 1})()"); const z = JSON.parse(await ev('JSON.stringify(window.__game.m.gfx.stats())')); c = Math.max(c, z.drawCalls); t = Math.max(t, z.tris) }
    await page.evaluate('window.__hold&&window.__hold(1)').catch(() => {}); try { await page.screenshot({ path: `${OUT}_${s.t}.jpg`, type: 'jpeg', quality: 92, timeout: 60000 }) } finally { await page.evaluate('window.__hold&&window.__hold(0)').catch(() => {}) }
    log(`t ${s.t} ${((Date.now() - T0) / 1000).toFixed(1)}초  가장 무거운 장면 ${c}번 / ${t}`); if (s.yaw != null) await ev('(()=>{window.__game.m.autoplay(true);return 1})()');
  }
};
