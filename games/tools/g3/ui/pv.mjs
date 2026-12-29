// 무예 미리보기 그림 찍기: test/heavy node test/shot.mjs g3 --page fx.html --query 'ui=0&raf=0&q=low&crowd=42' --size 480x510 --dpr 1 --do tools/g3/ui/pv.mjs --out …/pv.png
//   PV=bonghwa,sohan 처럼 고를 수 있다. 결과: art/g3ui/pv/<id>_<n>.png → pv.py 가 g3/assets/ui/pv/<id>.webp 와 index.json 으로 묶는다
import fs from 'node:fs'; const OUT=new URL('../../../art/g3ui/pv/',import.meta.url).pathname, N=+(process.env.PVN||14);
export default async ({page,ev,log})=>{ const all=await ev('Object.entries(V.SKILL_FX).map(([k,s])=>[k,s.dur])'), pick=(process.env.PV||'').split(',').filter(Boolean);
  await ev(`V.auto=false; V.cam0.back=${process.env.PVB||8.4}; V.cam0.up=${process.env.PVU||4.6}; V.cam0.look=3.2; 1`);
  for(const [id,dur] of all){ if(pick.length&&!pick.includes(id)) continue; const T=dur+.28, t0=Date.now(); await ev(`(async()=>{ V.reset(${process.env.PVC||42},'ring'); await V.adv(260); V.cast('${id}'); return 1 })()`);
    for(let i=0;i<N;i++){ const d=await ev(`(async()=>{ await V.adv(${(T*1000/N).toFixed(1)}); V.draw(); return V.renderer.domElement.toDataURL('image/png') })()`); fs.writeFileSync(`${OUT}${id}_${i}.png`,Buffer.from(d.split(',')[1],'base64')) }
    const f=OUT+'meta.json', old=fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{}; old[id]={n:N,fps:+(N/T).toFixed(2)}; fs.writeFileSync(f,JSON.stringify(old)); log(id,dur,((Date.now()-t0)/1000).toFixed(1)+'s') } }
