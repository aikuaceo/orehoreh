// 내 장소를 여러 시점·날씨로 찍는다. VIEWS 의 항목에 go:{id,variant} 를 주면 그 자리에서 장소를 바꿔 짓는다.
const V = JSON.parse(process.env.VIEWS || '[{"n":"hip","home":1}]');
export default async ({ shot, ev, log }) => {
  for (const v of V) { if (v.go) { await ev(`window.__game.goto(${JSON.stringify(v.go[0])},${JSON.stringify(v.go[1] || {})})`); log('지음', v.go[0], JSON.stringify(v.go[1] || {}), JSON.stringify(await ev('window.__game.stats()'))) }
    if (v.js) await ev(`(()=>{const e=window.__env,g=window.__game.gfx,T=window.__game.THREE,gr=(o)=>{const c=JSON.parse(JSON.stringify(g.grade));for(const k in o)if(k==='fog')Object.assign(c.fog,o.fog);else c[k]=o[k];g.setGrade(c)};${v.js}})()`);
    await ev(`window.__game.cam(${JSON.stringify({ home: !!v.home, pos: v.pos, yaw: v.yaw, pitch: v.pitch, fov: v.fov, look: v.look, debug: v.debug })})`); if (v.step) await ev(`window.__game.step(${v.step})`); await ev(`window.__game.cam({})`); await shot(v.n) }
  log(JSON.stringify(await ev('window.__game.stats()')));
};
