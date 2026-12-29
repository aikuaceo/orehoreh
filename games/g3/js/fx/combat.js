// 싸움터 효과: 타격 표시, 먹으로 흩어짐, 먼지, 폭발, 총구 불꽃, 탄환·포탄, 위험 표시, 치유·레벨업
import { CELL } from './particles.js';
import { TAU, clamp } from './core.js';

// 속성마다 타격 색: [불똥 띠, 고리 띠, 도는 바람 띠, 빛 색]
export const EL = {
  steel: ['steel', 'steel', 'lilac', '#ffd9a0'], fire: ['ember', 'fire', 'fire', '#ff8a3a'], ice: ['ice', 'ice', 'ice', '#7ad0ff'], thunder: ['thunder', 'thunder', 'violet', '#b898ff'],
  wind: ['jade', 'jade', 'wind', '#a8f0d8'], ink: ['moon', 'moon', 'lilac', '#ffe8b0'], earth: ['earth', 'earth', 'dust', '#ffc070'], red: ['red', 'red', 'red', '#ff5a3a'],
};
export function createCombat(core, k) {
  const { P, S, D, F, B, X, I, screen } = k, R = core.rnd, rr = (a, b) => a + (b - a) * R(), C = {};
  // 한꺼번에 수십 명이 맞아도 화면이 하얘지지 않게: 짧은 동안의 큰 표시 수를 묶는다
  let hitT = -1, hitN = 0; const budget = (max) => { if (core.time - hitT > .07 || core.time < hitT) { hitT = core.time; hitN = 0; } return ++hitN <= max; };
  const dist = (x, z) => k.camera ? Math.hypot(x - k.camera.position.x, z - k.camera.position.z) : 12;
  const sparks = (x, y, z, n, v0, v1, ramp, s, dir, delay, owner, up = 1.5) => { for (let i = 0; i < n; i++) { const a = dir === null || dir === undefined ? R() * TAU : dir + rr(-.9, .9), v = rr(v0, v1), e = rr(-.1, .95); P.emit({ x, y, z, vx: Math.sin(a) * v * Math.cos(e), vy: v * Math.sin(e) + up, vz: Math.cos(a) * v * Math.cos(e), life: rr(.18, .44), size: rr(.05, .1) * s, size1: .02, stretch: .042, drag: 3.2, grav: 14, cell: CELL.spark, ramp, bright: 1.2, solid: .6, er1: .6, delay, owner }); } };
  C.sparks = sparks;
  // 맞는 순간: 별 섬광 + 붓 고리 + 도는 바람 + 불똥. 많이 겹치면 불똥만
  C.hit = ({ x, y = 1, z, element = 'steel', big = false, dir = null, delay = 0, owner = 0 }) => {
    const [pr, fl, gl, li] = EL[element] || EL.steel, full = budget(big ? 4 : 3), s = big ? 1.5 : 1;
    if (full) I.add(big ? 'cross' : 'hit', { x, y, z, size: (big ? 1.7 : 1.05) * rr(.88, 1.14), life: big ? .34 : .20, ramp: fl, ramp2: gl, ink: hitN > 2 ? 0 : big ? .9 : .7, delay, owner });
    sparks(x, y, z, (full ? big ? 10 : 6 : 2) >> (core.low ? 1 : 0), 4, big ? 14 : 10, pr, s, dir, delay, owner);
    if (big && full) { X.add('dust', { x, y: y - .5, z, size: 1.1, size1: 2.4, life: .6, delay, owner }); screen.addLight({ x, y, z, r: 4.5, color: li, a: .7, life: .16, delay, owner }); }
  };
  // 쓰러진 군인: 검은 먹이 터지고 물속처럼 풀려 사라진다. 먼 곳은 덩어리 하나와 옅은 색으로 줄인다
  let inkT = -1, inkN = 0;
  C.ink = ({ x, y = .9, z, vx = 0, vz = 0, size = 1, delay = 0 }) => {
    if (core.time - inkT > .30 || core.time < inkT) { inkT = core.time; inkN = 0; } inkN++; const d = dist(x, z), far = d > 18, many = inkN > 5; delay += many ? R() * .28 : R() * .05;
    X.add('inkA', { x, y, z, vx: vx * .18, vy: .8, vz: vz * .18, size: .8 * size, size1: rr(1.6, 2.2) * size * (many ? .72 : 1), life: rr(.50, .70), delay });
    if (!far && !many) X.add('inkB', { x, y: y + .2, z, vx: vx * .1, vy: 1.3, vz: vz * .1, size: .7 * size, size1: rr(1.3, 1.8) * size, life: rr(.55, .80), delay: delay + .05 });
    const n = many ? 2 : core.low ? 2 : 5; for (let i = 0; i < n; i++) { const a = R() * TAU, v = rr(1.8, 5.5); P.emit({ x, y, z, vx: Math.sin(a) * v + vx * .4, vy: rr(1.5, 5.5), vz: Math.cos(a) * v + vz * .4, life: rr(.4, .75), size: rr(.07, .17) * size, size1: .04, cell: CELL.drop, stretch: .05, drag: 1.4, grav: 13, ramp: 'dust', solid: 1, er1: .8, delay: delay + R() * .10 }); }
    if (inkN < 7) D.splat({ x: x + vx * .05, z: z + vz * .05, r: rr(.55, .85) * size, rot: R() * TAU, life: rr(.9, 1.3), a: far ? .20 : .30, delay: delay + .12 });
  };
  C.dust = ({ x, y = .15, z, n = 4, size = 1, ramp = 'dust', vx = 0, vz = 0, delay = 0, owner = 0, spread = 1 }) => { for (let i = 0; i < (core.low ? Math.ceil(n / 2) : n); i++) { const a = R() * TAU, v = rr(.5, 2.2) * spread; X.add('dust', { x: x + Math.sin(a) * .25 * spread, y: y + .25 * size, z: z + Math.cos(a) * .25 * spread, vx: Math.sin(a) * v + vx, vy: rr(.3, 1.1), vz: Math.cos(a) * v + vz, drag: 2.6, size: .7 * size, size1: rr(1.4, 2.2) * size, life: rr(.55, .95), ramp, delay, owner }); } };
  C.ring = ({ x, z, r = 3, ramp = 'wind', life = .45, w = .35, a = 1, delay = 0, y = 0, solid = .9, owner = 0, bright = 1 }) => D.shock({ x, y, z, r, ramp, life, w, a, delay, solid, owner, bright });
  const away = (x, z) => { const c = k.camera?.position; if (!c) return [0, -1]; const dx = x - c.x, dz = z - c.z, l = Math.hypot(dx, dz) || 1; return [dx / l, dz / l]; };      // 카메라에서 멀어지는 쪽(연기는 이쪽으로만 흘러 화면을 덮지 않는다)
  // 만화 폭발: 별 섬광 → 다섯 톤 불덩이가 갈라지며 치솟고 → 검은 먹 연기 → 흙덩이와 그을음
  C.explosion = ({ x, y = 0, z, size = 1, delay = 0, owner = 0, ground = true, ramp = 'fire' }) => {
    const s = size, m = core.low ? .5 : 1, [bx, bz] = away(x, z); I.add('star', { x, y: y + 1 * s, z, size: 2.7 * s, life: .13, ramp: 'steel', fwd: 1.4 * s, delay, owner });
    X.add('fire', { x, y: y + 1.35 * s, z, vy: 1.6 * s, size: 2.0 * s, size1: 4.4 * s, life: .70, ramp, delay, owner });
    for (let i = 0; i < 5 * m; i++) { const a = i / 5 * TAU + rr(-.3, .3), v = rr(2.6, 4.6) * s; X.add('fire', { x: x + Math.sin(a) * .5 * s, y: y + rr(.5, 1.1) * s, z: z + Math.cos(a) * .5 * s, vx: Math.sin(a) * v, vy: rr(.8, 3.2) * s, vz: Math.cos(a) * v, size: .9 * s, size1: rr(1.7, 2.5) * s, life: rr(.42, .66), ramp, delay: delay + rr(0, .05), owner }); }
    // 치솟는 불혀: 붓획 몇 줄이 바깥으로 뻗는다
    if (!core.low) for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + rr(-.4, .4), q = rr(1.6, 2.6) * s, h = rr(1.4, 3.6) * s; k.R.path([x, y + .5 * s, z], [x + Math.sin(a) * q, y + h, z + Math.cos(a) * q], [x + Math.sin(a) * q * .7, y + h * .35, z + Math.cos(a) * q * .7], { w: rr(.34, .62) * s, id: [6, 1, 9][i % 3], ramp: i % 3 === 2 ? 'ink' : ramp, life: rr(.34, .5), run: .7, hot: .8, delay: delay + .02, owner }); }
    for (let i = 0; i < 5 * m; i++) { const a = R() * TAU, v = rr(.4, 1.3) * s, q = rr(.3, .9) * s; X.add('dust', { x: x + Math.sin(a) * q + bx * .5 * s, y: y + rr(1.1, 2.2) * s, z: z + Math.cos(a) * q + bz * .5 * s, vx: Math.sin(a) * v + bx * 1.6 * s, vy: rr(1.8, 3.4) * s, vz: Math.cos(a) * v + bz * 1.6 * s, drag: 1.5, size: 1.4 * s, size1: rr(2.8, 4.0) * s, life: rr(1.1, 1.7), ramp: 'smoke', delay: delay + rr(.18, .32), owner }); }
    sparks(x, y + .5 * s, z, 14 * m, 5 * Math.sqrt(s), 15 * Math.sqrt(s), 'ember', 1.3 * s, null, delay, owner, 4);
    if (ground) { for (let i = 0; i < 8 * m; i++) { const a = R() * TAU, v = rr(2, 6); k.solids.rock({ x, y: y + .2, z, vx: Math.sin(a) * v, vy: rr(5, 11) * Math.sqrt(s), vz: Math.cos(a) * v, size: rr(.16, .42) * s, life: rr(.9, 1.5), heat: .6, delay, owner }); } for (let i = 0; i < 4 * m; i++) { const a = i / 4 * TAU + R(); X.add('dust', { x: x + Math.sin(a) * s, y: y + .3, z: z + Math.cos(a) * s, vx: Math.sin(a) * 4.5 * s, vy: .8, vz: Math.cos(a) * 4.5 * s, drag: 3, size: 1.1 * s, size1: rr(2, 2.7) * s, life: rr(.6, .9), delay, owner }); }
      D.shock({ x, z, r: 3.8 * s, ramp: 'dust', life: .42, w: .5, solid: .9, delay, owner }); D.scorch({ x, z, r: 2.3 * s, rot: R() * TAU, life: 3.0, delay: delay + .03, owner }); D.glow({ x, z, r: 4 * s, ramp, a: .45, at: .5, life: .4, delay, owner }); }
    screen.addLight({ x, z, y: 1.5, r: 8 * s, color: '#ff8a3a', a: 1.1, life: .4, delay, owner });
  };
  // 총구 불꽃 (x,y,z 에서 dir 로). big = 전차포
  C.muzzle = ({ x, y, z, dir = 0, big = false, delay = 0 }) => {
    const s = big ? 3 : 1, dx = Math.sin(dir), dz = Math.cos(dir); I.add('star', { x: x + dx * .3 * s, y, z: z + dz * .3 * s, size: .40 * s, life: big ? .13 : .07, ramp: 'steel', fwd: .2, delay });
    P.emit({ x: x + dx * .1, y, z: z + dz * .1, vx: dx * 8 * s, vz: dz * 8 * s, life: big ? .16 : .075, size: .24 * s, size1: .34 * s, stretch: .07, cell: CELL.lick, ramp: 'fire', bright: 1.2, solid: .9, er1: .8, delay });
    if (!big) { if (R() < .4) X.add('dust', { x: x + dx * .5, y: y + .1, z: z + dz * .5, vx: dx * 1.6, vy: .5, vz: dz * 1.6, size: .3, size1: .9, life: .5, delay }); return; }
    // 전차포: 앞으로 내뿜는 불길 하나와 옆으로 갈라지는 불길 둘(제퇴기), 땅을 쓸고 가는 먼지
    X.add('fire', { x: x + dx * 1.0, y, z: z + dz * 1.0, vx: dx * 11, vz: dz * 11, drag: 6, size: .8, size1: 2.3, life: .32, delay });
    for (const [a, l] of [[0, 3.4], [1.15, 1.9], [-1.15, 1.9]]) { const ax = Math.sin(dir + a), az = Math.cos(dir + a); k.R.path([x, y, z], [x + ax * l, y + (a ? .35 : 0), z + az * l], null, { w: a ? .55 : .85, id: a ? 6 : 1, ramp: 'fire', life: .20, run: .85, hot: 1, delay }); }
    k.R.path([x, y, z], [x + dx * 6, y + .5, z + dz * 6], null, { w: .8, id: 9, ramp: 'ink', life: .42, run: .8, delay: delay + .04 });
    C.dust({ x, z, y: .1, n: 5, size: 1.4, spread: 2.6, delay }); for (let i = 0; i < 3; i++) X.add('dust', { x: x + dx * (1 + i * .8), y, z: z + dz * (1 + i * .8), vx: dx * rr(3, 7), vy: rr(.2, 1), vz: dz * rr(3, 7), drag: 3.4, size: .8, size1: 2.2, life: rr(.6, .9), ramp: i ? 'dust' : 'smoke', delay: delay + .05 }); D.shock({ x: x + dx * .5, z: z + dz * .5, r: 3.2, ramp: 'dust', life: .3, w: .4, a: .8, delay }); screen.addLight({ x, z, y, r: 9, color: '#ffc060', a: 1.1, life: .18, delay });
  };
  // 날아가는 것: rifle(총알 줄기) grenade(포물선) shell(전차 포탄) mortar(박격포 낙하) stone(던진 것)
  C.projectile = (kind, a, b, o = {}) => {
    const dx = b.x - a.x, dy = (b.y ?? 1) - (a.y ?? 1.2), dz = b.z - a.z, L = Math.hypot(dx, dy, dz), delay = o.delay || 0;
    if (kind === 'rifle' || kind === 'mg') { const T0 = clamp(L / 70, .05, .22); B.seg(a.x, a.y ?? 1.2, a.z, b.x, b.y ?? 1, b.z, { life: T0, w0: .035, w1: .055, ramp: o.enemy === false ? 'ice' : 'ember', bright: 1.3, solid: .5, run: 2.2, thin: 0, delay }); return { t: T0 + delay }; }
    if (kind === 'shell') { const T0 = clamp(L / 46, .12, .6); B.seg(a.x, a.y, a.z, b.x, b.y ?? .5, b.z, { life: T0, w0: .12, w1: .26, ramp: 'fire', bright: 1.4, solid: .8, run: 1.8, thin: 0, delay }); k.R.path([a.x, a.y, a.z], [b.x, b.y ?? .5, b.z], null, { w: .62, id: 3, ramp: 'smoke', a: .7, draw: T0 / (T0 + .5), out: .7, wave: .3, life: T0 + .5, delay }); return { t: T0 + delay }; }
    const g = 16, mor = kind === 'mortar', T0 = o.time ?? (mor ? .9 : clamp(L / 11, .55, 1.15)), y0 = mor ? 16 : (a.y ?? 1.4), sx = mor ? b.x : a.x, sz = mor ? b.z : a.z, y1 = b.y ?? .1, vx = (b.x - sx) / T0, vz = (b.z - sz) / T0, vy = mor ? (y1 - y0) / T0 : (y1 - y0 + .5 * g * T0 * T0) / T0, grav = mor ? 0 : g;
    P.emit({ x: sx, y: y0, z: sz, vx, vz, vy, grav, life: T0, size: mor ? .36 : .30, cell: CELL.ember, ramp: kind === 'grenade' ? 'ink' : 'smoke', solid: 1, er1: .1, spin: 14, stretch: mor ? .03 : 0, delay });
    // 포물선은 2차 곡선 하나로 꼭 맞는다: 가는 먹선이 따라 그어졌다가 뒤부터 풀린다
    k.R.path([sx, y0, sz], [b.x, y1, b.z], [(sx + b.x) / 2, y0 + vy * T0 / 2, (sz + b.z) / 2], { w: mor ? .34 : .20, id: mor ? 9 : 7, ramp: mor ? 'smoke' : 'ink', a: mor ? .75 : .6, draw: T0 / (T0 + .35), out: .4, life: T0 + .35, delay }); if (!mor) P.emit({ x: sx, y: y0, z: sz, vx, vz, vy, grav, life: T0, size: .12, cell: CELL.ember, ramp: 'ember', bright: 1.3, solid: .6, er1: .2, delay });
    return { t: T0 + delay };
  };
  // 위험 표시: 소총 조준선, 수류탄·포탄 원, 부채꼴
  C.warn = (kind, o) => { if (kind === 'line') return D.warnLine({ life: 1, w: .5, ...o, rot: o.dir }); if (kind === 'arc') return D.warnArc({ life: 1, ...o, rot: o.dir, arc: o.arc ?? 1.4 }); if (kind === 'shell') { D.warnCircle({ life: 1.2, r: 3, ...o }); return B.seg(o.x, 14, o.z, o.x, 0, o.z, { life: o.life ?? 1.2, w0: .5, w1: .02, ramp: 'warn', bright: .8, solid: .4, thin: 0 }); } return D.warnCircle({ life: 1, r: 2, ...o }); };
  // 치유: 땅에 연꽃이 피고 꽃잎과 빛이 오른다
  C.heal = ({ x, z, r = 3, follow = null, owner = 0 }) => { D.mark('lotus', { x, z, r: r * 1.05, ramp: 'heal', solid: .55, life: 1.7, a: .66, draw: .45, spin: .25, out: .4, owner }); D.shock({ x, z, r: r * 1.35, ramp: 'heal', life: .7, w: .22, a: .8, owner }); for (let i = 0; i < 20; i++) { const a = R() * TAU, q = Math.sqrt(R()) * r * .8, pet = R() < .5; P.emit({ x: x + Math.sin(a) * q, y: .15, z: z + Math.cos(a) * q, vy: rr(.9, 2.4), life: rr(.9, 1.6), size: pet ? rr(.16, .28) : rr(.06, .12), size1: pet ? .12 : .03, cell: pet ? CELL.petal : CELL.ember, ramp: pet ? 'petal' : 'heal', bright: 1.1, solid: pet ? 1 : .6, er1: .8, turb: .3, spin: 2, delay: R() * .5, owner }); } screen.addLight({ x, z, y: 1.2, r: r * 1.8, color: '#b8ffb0', a: .5, life: 1.1, up: .2, follow, owner }); };
  // 레벨업: 구름 고리가 땅에 퍼지고 금빛 붓결 셋이 몸을 감아 오른다. 꼭대기에서 별이 터진다
  C.levelup = ({ x, z, y = null, follow = null }) => {
    const gy = y ?? core.heightAt(x, z); D.mark('cloud', { x, z, r: 3.4, ramp: 'gold', life: 1.8, draw: .35, spin: .5 }); D.shock({ x, z, r: 5, ramp: 'gold', life: .55, w: .22 }); screen.addTint('#e0a020', .22, .9, { up: .1 });
    for (let i = 0; i < 3; i++) k.R.helix({ x, z, y: gy + .1, r0: 1.5, r1: .75, h: 3.3, turn: 1.15, spin: 3.2, from: i / 3 * TAU, pow: 1.2, w: .34, id: [1, 9, 5][i], ramp: i === 1 ? 'silk' : 'gold', life: 1.15, draw: .42, out: .45, twist: .35, hot: .7, delay: .05 + i * .05 });
    I.add('star', { x, y: gy + 2.6, z, size: 1.9, life: .24, ramp: 'gold', delay: .5 }); I.add('ring', { x, y: gy + 1.2, z, size: 2.2, life: .4, ramp: 'gold', delay: .06 });
    for (let i = 0; i < 26; i++) P.emit({ x, y: gy + .1, z, vx: 1.35, vy: .9, vz: rr(1.6, 4.4), mode: 1, drag: rr(3, 6), seed: R(), life: rr(.8, 1.4), size: rr(.06, .13), size1: .03, cell: CELL.ember, ramp: 'gold', bright: 1.2, solid: .6, er1: .8, delay: R() * .4 }); screen.addLight({ x, z, r: 6, color: '#ffd76a', a: .8, life: 1, follow });
  };
  // 탈것 부위 파괴: 작은 폭발 + 벌겋게 단 쇳조각 + 뒤로 흐르는 검은 연기
  C.partBreak = ({ x, y = 1.5, z, size = 1 }) => {
    const s = size, [bx, bz] = away(x, z); C.explosion({ x, y: y - .7 * s, z, size: s * .9, ground: false }); I.add('cross', { x, y, z, size: .95 * s, life: .26, ramp: 'steel', ramp2: 'fire', ink: .4, fwd: 1.6 });
    for (let i = 0; i < 14; i++) { const a = R() * TAU, v = rr(3, 8); k.solids.rock({ x, y, z, vx: Math.sin(a) * v, vy: rr(4, 10), vz: Math.cos(a) * v, size: rr(.15, .42) * s, sx: 1.7, sy: .28, ramp: 'smoke', heat: 1, life: 1.7 }); }
    for (let i = 0; i < 2; i++) k.R.path([x, y, z], [x + bx * (4 + i * 2) + rr(-1.5, 1.5), y + 5.5 - i, z + bz * (4 + i * 2)], [x + bx * .5, y + 3.4, z + bz * .5], { w: 1.4 - i * .4, id: i ? 1 : 3, ramp: 'smoke', a: .72, wave: .35, draw: .45, out: .5, life: 1.7, delay: .12 + i * .1 }); screen.addFlash('#ffe6c0', .28, .09);
  };
  // 새 물결: 적이 밀려오는 쪽에 흙먼지 벽이 일고 땅에 굵은 먹 한 획이 그어진다. dir = 적이 바라보는 쪽
  C.wave = ({ x, z, dir = 0, w = 16, delay = 0 }) => {
    const rx = Math.cos(dir), rz = -Math.sin(dir), fx = Math.sin(dir), fz = Math.cos(dir); D.streak({ x: x + fx * 1.5, z: z + fz * 1.5, mid: true, rot: dir + Math.PI / 2, len: w * 1.1, w: 2.4, id: 1, ramp: 'ink', draw: .3, life: 1.8, out: .7, delay });
    for (let i = 0; i < (core.low ? 9 : 16); i++) { const q = (i / 15 - .5) * w + rr(-.5, .5), gy = core.heightAt(x + rx * q, z + rz * q); X.add('dust', { x: x + rx * q, y: gy + .8, z: z + rz * q, vx: fx * rr(1.5, 4), vy: rr(.4, 1.2), vz: fz * rr(1.5, 4), drag: 1.4, size: 1.6, size1: rr(3.2, 4.6), life: rr(1.1, 1.7), delay: delay + Math.abs(q) / w * .3 }); }
    for (let i = 0; i < 4; i++) { const q = (i / 3 - .5) * w * .8, gy = core.heightAt(x + rx * q, z + rz * q); k.R.path([x + rx * q, gy + .6, z + rz * q], [x + rx * q + fx * 7, gy + 1.4, z + rz * q + fz * 7], [x + rx * q + fx * 3, gy + 2.6, z + rz * q + fz * 3], { w: .8, id: [10, 9][i % 2], ramp: 'dust', a: .8, run: .7, life: .8, delay: delay + .1 + i * .05 }); }
  };
  // 지원 신호탄: 붉은 별이 꼬리를 끌며 치솟아 터진다(포격·지원 요청)
  C.signal = ({ x, y = null, z, ramp = 'red', h = 13, delay = 0 }) => {
    const gy = y ?? core.heightAt(x, z) + 1.6, T0 = .55, tx = x + rr(-.8, .8); k.R.path([x, gy, z], [tx, gy + h, z], [x + rr(-.6, .6), gy + h * .5, z], { w: .62, id: 3, ramp: 'smoke', a: .75, wave: .55, draw: T0 / 1.7, out: .6, life: 1.7, delay }); P.emit({ x, y: gy, z, vx: (tx - x) / T0, vy: h / T0, vz: 0, life: T0, size: .26, size1: .2, stretch: .03, cell: CELL.ember, ramp, bright: 1.6, solid: .4, delay });
    I.add('star', { x: tx, y: gy + h, z, size: 1.5, life: .28, ramp, delay: delay + T0 }); sparks(tx, gy + h, z, 14, 2, 6, ramp, 1.4, null, delay + T0, 0, 0); screen.addLight({ x: tx, z, y: gy + h * .5, r: 16, color: '#ff6a4a', a: .5, life: 1.2, up: .1, delay: delay + T0 });
  };
  C.EL = EL; return C;
}
