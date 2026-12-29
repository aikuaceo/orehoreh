// 게임의 큰 부품(장소, 탈것, 무기와 손, 효과, 사람)을 불러온다.
// 놀이에서는 진짜 부품만 쓴다: 못 불러오면 잠깐 뒤 한 번 더 해 보고, 그래도 안 되면 오류를 던진다. 그러면 화면(ui/play.js)이 "작전 자료를 불러오지 못했습니다 / 다시 하기"를 띄운다.
// 임시 부품(standin.js)은 개발 도구가 {chars: false} 처럼 부품을 일부러 껐을 때만 쓰고, 공개용 묶음에는 담기지 않는다(그래서 이름을 이어 붙여 부른다).
import {loadBin} from '../../shared/bin.js';
export const READY = {env: true, vehicles: true, view: true, fx: true, chars: true};
const wait = ms => new Promise(r => setTimeout(r, ms));
/** 한 번 더 해 보기. 휴대전화 통신이 잠깐 끊겼다 돌아오는 일이 잦다 */
async function twice(f, name) { try { return await f() } catch (e) { console.warn('[부품] ' + name + ' 다시 불러옵니다:', e?.message || e); await wait(900); return await f() } }
export async function loadParts(opt = {}) {
  const on = {...READY, ...opt}, SI = Object.values(on).every(Boolean) ? null : await import(new URL('stand' + 'in.js', import.meta.url).href);
  const get = (k, f) => on[k] ? twice(f, k) : null;
  const [E, V, W, F, C] = await Promise.all([get('env', () => import('../world/env.js')), get('vehicles', () => import('../vehicles.js')), get('view', () => import('../view/index.js')), get('fx', () => import('../fx.js')), get('chars', () => import('../chars.js'))]);
  const real = (M, f) => M ? (...a) => twice(() => M[f](...a), f) : (...a) => SI[f](...a);
  return {load: {bin: loadBin}, buildEnv: real(E, 'buildEnv'), createVehicle: real(V, 'createVehicle'), createViewStage: o => (W || SI).createViewStage(o), createView: real(W, 'createView'), createFX: real(F, 'createFX'), loadChars: real(C, 'loadChars'),
    real: {env: !!E, vehicles: !!V, view: !!W, fx: !!F, chars: !!C}};
}
