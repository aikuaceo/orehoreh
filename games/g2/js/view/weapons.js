// 무기마다의 구도(허리·조준), 반동, 동작. 위치는 카메라 공간(미터), 각도는 도(x 위로, y 왼쪽으로, z 시계 반대).
import { boltCycle, boltReload } from './clips.js';
import { garandReload, beltReload, navalReload, rrReload, tubeReload } from './clips2.js';
const I = .0254;
export const SCOPES = {
  m84: { name: 'M84', mag: '2.5배', fov: 5.6, reticle: 'duplex', tint: [.985, 1, .975] },
  unertl: { name: '유너틀 8배', mag: '8배', fov: 2.4, reticle: 'cross', tint: [.98, 1, .985] },
  m84c: { name: 'M84', mag: '2.5배', fov: 5.6, reticle: 'post', tint: [.985, 1, .975] },
  iron: { name: '가늠자', mag: '가늠자', fov: 14, reticle: 'iron', tint: [1, 1, 1] },
  naval: { name: '포 조준경', mag: '포 조준경', fov: 5, reticle: 'naval', tint: [.96, 1, .98] },
  rr: { name: 'M86 조준경', mag: '3배', fov: 7, reticle: 'at', tint: [.98, 1, .975] },
  at: { name: '반사 조준기', mag: '가늠자', fov: 13, reticle: 'at', tint: [.99, 1, .98] },
  bino: { name: 'M13 쌍안경', mag: '6배', fov: 7.2, reticle: 'mil', tint: [.985, 1, .98] },
};
const springfield = {
  type: 'bolt', mag: 5, fov: 57, elbow: { L: [-.30, -.41, -.42], R: [.30, -.40, -.06] }, hands: { R: 'gripR', Ro: 'gripR_out', L: 'foreL' }, muzzle: [0, 0, -30.75 * I], eject: [.5 * I, .4 * I, -2.6 * I], ejectVel: [1.3, 1.25, .25], cockFwd: .30 * I,
  recoil: { back: .046, up: 6.2, side: 1.3, roll: 2.4, y: .010 }, light: 1, flash: { size: .24, long: .34, power: .8 }, cycleTime: .95, reloadTime: 2.5, cycle: () => boltCycle(), reload: (r, n) => boltReload(Math.max(1, Math.min(5, n))),
};
const garand = {
  type: 'semi', mag: 8, fov: 57, hip: { p: [.0500, -.0560, -.405], r: [7.4, 5.9, 3.1] }, elbow: { L: [-.30, -.41, -.42], R: [.30, -.40, -.06] }, hands: { R: 'gripR', Ro: 'gripR_out', L: 'foreL' }, eject: [.45 * I, .55 * I, -3.6 * I], ejectVel: [.95, 1.75, -.55],
  recoil: { back: .036, up: 5.0, side: 1.1, roll: 1.8, y: .008 }, light: 1, flash: { size: .22, long: .30, power: .75 }, reloadTime: 1.9, hidden: ['clip', 'clipe'], action: { nodes: ['bolt', 'oprod'], travel: .099, back: .045, fwd: .060, eject: .034, lock: true }, reload: (r, n) => garandReload(r.shots <= 0 || n >= 8),
};
const mg = { type: 'auto', auto: true, lag: .45, still: .35, light: .8, aimClip: .8 };
export const WEAPONS = {
  m1903a4: { ...springfield, file: 'm1903a4', name: 'M1903A4', hip: { p: [.0515, -.0522, -.387], r: [7.6, 5.84, 3.15] }, aim: { p: [0, -1.5 * I, -.145], r: [0, 0, 0] }, scope: SCOPES.m84 },
  unertl: { ...springfield, file: 'unertl', name: 'M1903A1', hip: { p: [.0515, -.0542, -.392], r: [7.6, 5.84, 3.15] }, aim: { p: [0, -1.52 * I, -.150], r: [0, 0, 0] }, scope: SCOPES.unertl, reloadTime: 2.7 },
  m1c: { ...garand, file: 'm1c', name: 'M1C', aim: { p: [.80 * I, -1.66 * I, -.145], r: [0, 0, 0] }, muzzle: [0, 0, -33.2 * I], scope: SCOPES.m84c },
  m1: { ...garand, file: 'm1c', kind: 'm1', name: 'M1', hidden: ['clip', 'clipe', 'sniper'], noLens: true, aim: { p: [0, -1.13 * I, -.125], r: [0, 0, 0] }, muzzle: [0, 0, -30.5 * I], reloadTime: 1.8, scope: SCOPES.iron },
  m1919: {
    ...mg, file: 'm1919', name: 'M1919A4', mag: 250, fov: 58, fovAim: 40, hip: { p: [.042, -.160, -.465], r: [4.6, 4.8, 0] }, aim: { p: [.62 * I, -3.02 * I, -.170], r: [0, 0, 0] }, elbow: { L: [-.32, -.42, -.18], R: [.30, -.42, .02] }, hands: { R: 'pgrip', L: 'wheel' }, muzzle: [0, 0, -31.2 * I], eject: [1.2 * I, .1 * I, -7.6 * I], ejectVel: [1.5, .35, .15],
    recoil: { back: .0085, up: .55, side: .35, roll: .5, x: .0008, y: .0015, aim: .8 }, spring: { pos: [9, .45], rot: [6.5, .5] }, shake: .85, flash: { size: .20, long: .30, power: .8 }, brass: { count: 18 }, action: { nodes: ['bolt'], travel: 2.2 * I, back: .034, fwd: .050, eject: .02 }, belt: { n: 15, pitch: .60, y: 7.6, path: [[-1.05, .88], [-1.6, .90], [-2.3, .76], [-3.2, .16], [-4.1, -.80], [-5.05, -1.72], [-6.0, -2.10], [-6.9, -2.42], [-7.5, -3.35], [-7.6, -4.9]] }, reloadTime: 4, reload: () => beltReload(),
  },
  m2hb: {
    ...mg, file: 'm2hb', name: 'M2', mag: 105, fov: 60, fovAim: 42, hidden: ['sniper'], noLens: true, hip: { p: [0, -.180, -.375], r: [2.6, 0, 0] }, aim: { p: [0, -4.05 * I, -.260], r: [0, 0, 0] }, elbow: { L: [-.31, -.40, -.02], R: [.31, -.40, -.02] }, hands: { R: 'spadeR', L: 'spadeL' }, muzzle: [0, 0, -61.8 * I], eject: [1.6 * I, -.2 * I, -12 * I], ejectVel: [1.7, .30, .10],
    recoil: { back: .0125, up: .60, side: .30, roll: .45, x: .0008, y: .0022, aim: .85 }, spring: { pos: [8.5, .45], rot: [6, .5] }, shake: 1.15, light: 1.1, flash: { size: .34, long: .5, power: .9 }, brass: { len: .099, r: .0102, count: 18 }, action: { nodes: ['bolt'], travel: 3.4 * I, back: .036, fwd: .055, eject: .02 }, belt: { n: 11, pitch: .88, y: 12, path: [[-1.35, 1.30], [-2.3, 1.30], [-3.4, .92], [-4.6, .50], [-5.8, .95], [-6.8, 1.62], [-7.7, 1.55], [-8.6, .75], [-9.1, -.4], [-9.3, -1.8]] }, reloadTime: 4.5, reload: () => beltReload({ travel: 6 * I, feed: [-.02, .02, -.20] }),
  },
  navalgun: {
    file: 'navalgun', name: '3인치 함포', type: 'naval', mag: 1, fov: 62, still: .25, lag: .3, hip: { p: [.075, -.020, -.260], r: [3.6, 3.6, 0] }, aim: { p: [.118, .128, -.05], r: [0, 0, 0] }, elbow: { L: [-.34, -.46, -.16], R: [.34, -.52, -.20] }, hands: { R: 'pgrip', L: 'crankL' }, muzzle: [.25, -.33, -4.68], eject: [.25, -.33, -.50], ejectVel: [.05, .25, 2.4], crank: [3, 16], hidden: ['shell'],
    recoil: { back: .020, up: 1.5, side: .5, roll: 1.1, y: .008, aim: .8 }, spring: { pos: [4.5, .38], rot: [3.2, .42] }, shake: 2.2, light: 1.6, flash: { size: 1.5, long: 2.6, power: 1 }, brass: { len: .585, r: .05, count: 2 }, action: { nodes: ['tube', 'block'], travel: .27, back: .075, fwd: .60, soft: true }, reloadTime: 2.2, reload: () => navalReload(), scope: SCOPES.naval,
  },
  rr75: {
    file: 'rr75', name: '75mm M20', type: 'tube', mag: 1, fov: 60, still: .25, lag: .3, hip: { p: [.022, -.030, -.215], r: [0, 2.0, 0] }, aim: { p: [.052, .118, -.18], r: [0, 0, 0] }, elbow: { L: [-.34, -.48, -.16], R: [.33, -.48, -.10] }, hands: { R: 'pgrip', L: 'wheelL' }, muzzle: [.245, -.205, -1.74], eject: [.245, -.205, .3], crank: [2, 12], hidden: ['shell'], brass: null,
    recoil: { back: .006, up: 1.0, side: .6, roll: .9, y: .006, aim: .8 }, shake: 2.0, light: 1.5, flash: { size: .62, long: 1.0, power: 1 }, reloadTime: 3.4, reload: () => rrReload(), scope: SCOPES.rr,
  },
  bazooka: {
    file: 'bazooka', name: '3.5인치 M20', type: 'tube', mag: 1, fov: 57, still: .8, hip: { p: [.116, -.108, -.330], r: [4.2, 4.0, -2] }, aim: { p: [.098, -.030, -.165], r: [0, 0, 0] }, elbow: { L: [-.28, -.42, -.36], R: [.32, -.42, -.05] }, hands: { R: 'pgrip', L: 'sup' }, muzzle: [0, 0, -.74], eject: [0, 0, 0], brass: null,
    recoil: { back: .012, up: 1.8, side: .8, roll: 1.4, y: .006, aim: .8 }, shake: 1.6, light: 1.5, flash: { size: .5, long: .9, power: 1 }, reloadTime: 3.1, reload: () => tubeReload(), scope: SCOPES.at,
  },
  binocular: {
    file: 'binocular', name: 'M13 쌍안경', type: 'glass', mag: 0, fov: 50, still: .8, hip: { p: [.004, -.112, -.375], r: [-16, 0, 3] }, aim: { p: [0, 0, -.080], r: [0, 0, 0] }, elbow: { L: [-.24, -.42, -.12], R: [.24, -.42, -.12] }, hands: { R: 'binoR', L: 'binoL' }, muzzle: [0, 0, -.1], eject: [0, 0, 0], brass: null, flash: null, recoil: { back: 0, up: 0, side: 0, roll: 0 }, scope: SCOPES.bino,
  },
};
// 같은 총을 다르게 쓰는 것: 50구경 단발 저격(작은 조준경), 4연장 대공 기관총(가운데 두 손잡이는 같다)
WEAPONS.m2sniper = { ...WEAPONS.m2hb, kind: 'm2sniper', name: 'M2 저격', type: 'semi', auto: false, mag: 10, hidden: [], noLens: false, aim: { p: [1.05 * I, -5.0 * I, -.075], r: [0, 0, 0] }, scope: SCOPES.unertl, reloadTime: 3 };
WEAPONS.m16quad = { ...WEAPONS.m2hb, kind: 'm16quad', name: 'M16 4연장', mag: 400, reloadTime: 5, shake: 1.5 };
