// 손에 드는 것 전부: createView(kind,{THREE,...}). 자세한 사용법은 spec/status/g2view.md
import { loadShape } from './load.js';
import { loadArms } from './arms.js';
import { viewMaterial, lensMaterial } from './materials.js';
import { WEAPONS } from './weapons.js';
import { Rig } from './rig.js';
export { createViewStage } from './stage.js';
export { WEAPONS };
export const KINDS = Object.keys(WEAPONS);
const HERE = new URL('../../assets/view/', import.meta.url).href;
// 팔 차림: wool 털장갑+야전상의(봄·가을), bare 맨손+여름 작업복, winter 털장갑+흰 덧옷. 엔진이 쓰는 이름(mitten)도 받는다
const ARMS = { wool: 'wool', bare: 'bare', summer: 'bare', winter: 'winter', mitten: 'winter' }, READY = new Set(['wool', 'bare', 'winter']);
// 겨울 덧옷은 모양·법선·거칠기를 털장갑 팔과 나누어 쓰고 색 그림만 다르다
const LIKE = { winter: 'wool' };
// 파일이 다 들어온 무기(굽기가 끝나면 이름을 더한다)
const HAVE = new Set(['m1903a4', 'm1c', 'unertl', 'navalgun', 'm1919', 'm2hb', 'binocular', 'rr75', 'bazooka']);
// 파일이 아직 없는 소총은 M1903A4 가 대신한다(빈손이나 임시 총보다 낫다)
const INSTEAD = { unertl: 'm1903a4', m1c: 'm1903a4', m1: 'm1903a4' };
export async function createView(kind, { THREE, quality = 'high', gloves = 'wool', winter = false, base = HERE, onEvent = null, any = false } = {}) {
  if (kind === 'none' || !kind) return emptyView(THREE);
  // 아직 없는 무기는 오류로 알린다(엔진이 임시 총으로 바꿔 쓴다)
  const want = WEAPONS[kind], def = want && !any && !HAVE.has(want.file) ? WEAPONS[INSTEAD[kind]] : want; if (!def) throw new Error('아직 없는 무기: ' + kind);
  const half = quality === 'low'; let set = ARMS[gloves] || 'wool'; if (!READY.has(set)) set = 'wool'; const arm = base + 'arm_' + (LIKE[set] || set);
  const [shape, mat, armMat] = await Promise.all([loadShape(THREE, base + def.file + '.json'), viewMaterial(THREE, base + def.file, { half, normal: def.normal ?? 1 }), viewMaterial(THREE, arm, { half, fine: false, fuzz: set === 'bare' ? 0 : .35, color: base + 'arm_' + set })]);
  const arms = await loadArms(THREE, arm + '.json', armMat);
  const rig = new Rig({ THREE, def, shape, mat, lensMat: lensMaterial(THREE), arms, armMat, onEvent }); if (winter) rig.winter(true); return rig;
}
function emptyView(THREE) { const g = new THREE.Group(), o = new THREE.Object3D(); g.add(o); return { kind: 'none', group: g, busy: false, aim: 0, setAim() { }, fire() { return true; }, cycle() { return 0; }, reload() { return 0; }, idle() { }, winter() { }, showHands() { }, muzzle: o, eject: o, scope: null, parts: {}, recoil: { pitch: 0, yaw: 0, back: 0 }, dispose() { } }; }
