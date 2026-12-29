// 전장 불러오기: const env = await buildEnv({THREE, id, variant:{season,time,weather,seed}, quality, renderer})
import { Kit } from './kit/kit.js';
import { opening, sweep } from './kit/tex.js';
// 장소 파일 목록. 파일이 아직 없는 곳은 비슷한 곳으로 대신한다(콘솔에 알림).
const PLACES = {
  _show: () => import('./places/_show.js'), // 도구함 진열장(개발용): env.html?id=_show&pack=mil
  soyang_river: () => import('./places/soyang_river.js'),
  nakdong: () => import('./places/nakdong.js'),
  seoul_street: () => import('./places/seoul_street.js'),
  snow_pass: () => import('./places/snow_pass.js'),
  trench_hill: () => import('./places/trench_hill.js'),
  strait_sea: () => import('./places/strait_sea.js'),
  mountain_ridge: () => import('./places/mountain_ridge.js'),
  road_pass: () => import('./places/road_pass.js'),
  valley_night: () => import('./places/valley_night.js'),
  spring_hills: () => import('./places/spring_hills.js'),
  rain_front: () => import('./places/rain_front.js'),
  han_river: () => import('./places/han_river.js'),
  incheon_wall: () => import('./places/incheon_wall.js'),
  jangsa_beach: () => import('./places/jangsa_beach.js'),
  school_yard: () => import('./places/school_yard.js'),
  daejeon_rail: () => import('./places/daejeon_rail.js'),
  taedong_river: () => import('./places/taedong_river.js'),
  snow_village: () => import('./places/snow_village.js'),
  quiet_front: () => import('./places/quiet_front.js'),
  hungnam_port: () => import('./places/hungnam_port.js'),
  frozen_han: () => import('./places/frozen_han.js'),
};
export const ENV_IDS = 'strait_sea soyang_river han_river road_pass daejeon_rail nakdong valley_night school_yard incheon_wall seoul_street taedong_river snow_pass hungnam_port frozen_han snow_village spring_hills mountain_ridge trench_hill rain_front quiet_front'.split(' ');
const STAND_IN = { default: 'soyang_river' };
export const READY = () => Object.keys(PLACES).filter(k => k[0] !== '_');
export async function buildEnv({ THREE, id = 'soyang_river', variant = {}, quality = 'high', renderer = null, see = null } = {}) {
  let real = id; if (!PLACES[real]) { real = STAND_IN[id] || STAND_IN.default; console.info(`[env] ${id} 는 아직 준비 중이라 ${real} 로 대신합니다.`) }
  const mod = await PLACES[real](), make = () => Object.assign(new Kit({ THREE, id: real, variant: { ...(mod.defaults || {}), ...variant }, quality, renderer }), { see }), t0 = performance.now(), pics = opening();
  let env; try { env = await mod.build(make()) } catch (e) { if (!e?.model) throw e; console.warn('[env] ' + real + ': ' + e.message + '. 묶음을 모두 받아 다시 짓습니다(tools/g2/env/kit_usage.mjs 로 다시 재 주세요)'); const k = make(); k.all = true; env = await mod.build(k) }
  sweep(); { const d = env.dispose; env.dispose = function () { d.call(env); env.light?.sun?.shadow?.map?.dispose(); for (const im of pics) im.close?.(); pics.length = 0 } } // 풀어 둔 그림은 쓰레기 모으기를 기다리지 않고 바로 놓는다
  env.requested = id; env.buildMs = Math.round(performance.now() - t0); return env;
}
