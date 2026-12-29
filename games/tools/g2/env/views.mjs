// 전장을 여러 시점으로 찍는다. VIEWS='[{"n":"hip","home":1},{"n":"z22","home":1,"fov":22,"look":[0,4,-90]},{"n":"fly","pos":[0,40,20],"look":[0,0,-90],"fov":60,"debug":true}]'
// 쓰기: VIEWS='…' test/heavy node test/shot.mjs g2 --page env.html --query 'id=soyang_river&still=1&ui=0' --size 390x844 --out /…/a.png --time 100 --do tools/g2/env/views.mjs
const V = JSON.parse(process.env.VIEWS || '[{"n":"hip","home":1}]');
export default async ({ shot, ev, log }) => {
  for (const v of V) { if (v.js) await ev(`(()=>{const e=window.__env,g=window.__game.gfx,gr=(o)=>{const c=JSON.parse(JSON.stringify(g.grade));for(const k in o)if(k==='fog')Object.assign(c.fog,o.fog);else c[k]=o[k];g.setGrade(c)};${v.js}})()`); await ev(`window.__game.cam(${JSON.stringify({ home: !!v.home, pos: v.pos, yaw: v.yaw, pitch: v.pitch, fov: v.fov, look: v.look, debug: v.debug })})`); if (v.step) await ev(`window.__game.step(${v.step})`); await ev(`window.__game.cam({})`); await shot(v.n) }
  log(JSON.stringify(await ev('window.__game.stats()')));
};
