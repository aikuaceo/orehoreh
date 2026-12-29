// 무대 부르는 곳. const env = await buildEnv({THREE, id, variant:{time,weather,season,seed}, quality, toon})
// 돌려주는 것은 spec/g3.md 5장의 약속 그대로이고, 더 있는 것은 spec/status/g3env.md 에 적었다.
import { createKit, keyOf } from './kit.js';
import { lineOf } from './script.js';

const STAGES = {
  dry_valley: () => import('./dry_valley.js'),
  refugee_road: () => import('./refugee_road.js'),
  river_town: () => import('./river_town.js'),
  frozen_lake: () => import('./frozen_lake.js'),
  burnt_ridge: () => import('./burnt_ridge.js'),
  snow_village: () => import('./snow_village.js'),
  trench_hill: () => import('./trench_hill.js'),
  quiet_dawn: () => import('./quiet_dawn.js'),
  night_hill: () => import('./night_hill.js'),
  harbor: () => import('./harbor.js'),
  rain_ridge: () => import('./rain_ridge.js'),
  spring_valley: () => import('./spring_valley.js'),
  snow_harbor: () => import('./snow_harbor.js'),
  ice_river: () => import('./ice_river.js'),
  rain_pass: () => import('./rain_pass.js'),
  rail_yard: () => import('./rail_yard.js'),
  han_bank: () => import('./han_bank.js'),
  city_ruin: () => import('./city_ruin.js'),
  palace_square: () => import('./palace_square.js'),
  north_plain: () => import('./north_plain.js'),
};
// 아직 장면 파일이 없는 곳은 분위기가 가장 가까운 무대로 대신한다.
const NEAR = { refugee_road:'dry_valley', river_town:'dry_valley', han_bank:'dry_valley', rain_pass:'dry_valley', rail_yard:'dry_valley', harbor:'dry_valley', city_ruin:'dry_valley', palace_square:'dry_valley', north_plain:'dry_valley', frozen_lake:'dry_valley', snow_harbor:'dry_valley', ice_river:'dry_valley', snow_village:'dry_valley', spring_valley:'dry_valley', burnt_ridge:'dry_valley', trench_hill:'dry_valley', night_hill:'dry_valley', rain_ridge:'dry_valley', quiet_dawn:'dry_valley' };
export const ENV_IDS = [...new Set([...Object.keys(STAGES), ...Object.keys(NEAR)])];

export async function buildEnv({THREE, id='dry_valley', variant={}, quality='high', toon=null, base='./assets/env/', renderer=null}={}){
  let k=id; while(!STAGES[k]) k=NEAR[k]||'dry_valley';
  const mod=await STAGES[k](); const kit=await createKit({THREE,quality,toon,base,key:keyOf(k,variant),line:(t)=>lineOf(k,variant,t),packs:(typeof mod.PACKS==='function'?mod.PACKS(variant):mod.PACKS)||['core','tree']});
  const env=await mod.build(kit,{...variant}); env.requested=id; if(renderer) env.prepare(renderer); return env;
}
export default buildEnv;
