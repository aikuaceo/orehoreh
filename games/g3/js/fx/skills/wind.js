// 풍(風): 회오리 도포 · 태백 바람
const TAU = Math.PI * 2;
export const hoeori = {
  meta: { name: '회오리 도포', element: 'wind', clip: 'spin', dur: 2.8, wind: .2, range: 6.5, r: 6.5, kind: 'area' },
  run(k, c) {
    const { P, D, S, X, tornado, screen, core, CELL } = k, Rb = k.R, own = c.uid, R = core.rnd, s = c.scale, rr = (a, b) => a + (b - a) * R(), x = c.px(3.5), z = c.pz(3.5), gy = core.heightAt(x, z), END = 2.05;
    screen.addTint('#1f8a78', .42, 2.35, { up: .3, owner: own }); D.shade({ x, z, r: 6.5 * s, a: .45, rise: .3, life: 2.4, out: .3, owner: own });
    S.slash({ x: c.x, y: core.heightAt(c.x, c.z) + 1, z: c.z, dir: c.dir, arc: 5.6, radius: 2.6 * s, width: .42, life: .42, sweep: .14, ramp: 'jade', ink: .7, delay: .05, owner: own });
    // 깔때기 두 겹 위로 붓획이 나선으로 감겨 오른다(옥빛·먹·흰 결)
    tornado.add({ x, z, r0: .75 * s, r1: 2.9 * s, h: 6.0 * s, life: END - .02, layers: 2, delay: .12, owner: own });
    for (let i = 0; i < 13; i++) { const ink = i % 4 === 2, thin = i % 4 === 3, q = rr(.9, 1.2); Rb.helix({ x, z, y: gy + rr(0, .5), r0: rr(.8, 1.3) * s, r1: rr(3.0, 3.9) * q * s, h: rr(4.6, 6.6) * s, turn: rr(4.2, 6.6), spin: rr(4.4, 6.4), from: i * .97, w: (thin ? .26 : ink ? .6 : rr(.6, 1.0)) * s, id: thin ? 7 : [5, 3, 1][i % 3], ramp: ink ? 'ink' : thin ? 'wind' : 'jade', life: END - .1 - i * .02, draw: .42, out: .80, twist: .45, wave: .35, hot: thin ? 1 : .5, delay: .08 + i * .02, owner: own }); }
    for (let i = 0; i < 3; i++) D.ring({ x, z, r: (3.2 + i * 1.6) * s, ramp: i === 1 ? 'ink' : 'jade', w: .10 - i * .012, r0: 1.0, draw: .28, life: 1.0, out: .5, delay: .1 + i * .42, owner: own });
    // 잎과 흙이 빨려 올라간다
    c.every(.035, .1, 1.85, (i) => { const lf = i % 3; P.emit({ x, y: gy + rr(.1, .5), z, vx: rr(3, 5) * s, vy: rr(1.4, 3) * s, vz: rr(2.2, 4.6), mode: 1, drag: rr(4.5, 7), life: rr(.8, 1.25), size: rr(.14, .28), size1: .12, spin: 7, cell: lf ? CELL.leaf : CELL.dab, ramp: lf === 1 ? 'leaf' : lf ? 'leafdry' : 'ink', solid: 1, er1: .7, owner: own }); if (i % 4 === 0) { const a = R() * TAU, q = rr(3, 4.6) * s; X.add('dust', { x: x + Math.sin(a) * q, y: gy + .4, z: z + Math.cos(a) * q, vx: Math.cos(a) * 5 - Math.sin(a) * 3, vz: -Math.sin(a) * 5 - Math.cos(a) * 3, vy: .8, drag: 1.2, size: .9, size1: 2.2, life: .7, owner: own }); } });
    for (let i = 0; i < 6; i++) c.hit({ t: .3 + i * .27, shape: 'circle', x, z, r: 5.6 * s, power: .08, launch: 4.2, pull: 9, element: 'wind', spin: 1, stop: 0, shake: .12 });
    c.at(END, () => { screen.addLines(.4, .22, { r: .36, owner: own }); D.shock({ x, z, r: 8.6 * s, ramp: 'jade', life: .5, w: .26, owner: own }); D.shock({ x, z, r: 6 * s, ramp: 'ink', life: .6, w: .2, a: .8, delay: .05, owner: own });
      for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + .3; S.slash({ x: x + Math.sin(a) * .6, y: gy + 1.1 + (i % 2) * .6, z: z + Math.cos(a) * .6, dir: a, arc: 1.9, radius: 2.4 * s, width: .5, tilt: rr(-.3, .3), life: .5, sweep: .05, speed: 11, grow: 1.5, ramp: 'jade', ink: .7, owner: own }); X.add('dust', { x: x + Math.sin(a) * 2, y: gy + .7, z: z + Math.cos(a) * 2, vx: Math.sin(a) * 8, vz: Math.cos(a) * 8, vy: 1.4, size: 1.4, size1: 3.4, life: .8, owner: own }); }
      for (let i = 0; i < 8; i++) { const a = i / 8 * TAU, y1 = gy + rr(1, 5); Rb.path([x + Math.sin(a), gy + rr(1, 4), z + Math.cos(a)], [x + Math.sin(a + .5) * 8, y1, z + Math.cos(a + .5) * 8], [x + Math.sin(a + .1) * 5, y1 + 1, z + Math.cos(a + .1) * 5], { w: rr(.5, .9), id: [5, 10][i % 2], ramp: i % 3 ? 'jade' : 'ink', life: .5, run: .7, hot: .7, owner: own }); }
      for (let i = 0; i < 26; i++) { const a = R() * TAU, v = rr(5, 13); P.emit({ x: x + Math.sin(a), y: gy + rr(.5, 4), z: z + Math.cos(a), vx: Math.sin(a) * v, vy: rr(1, 5), vz: Math.cos(a) * v, drag: 1.6, grav: 4, life: rr(.8, 1.5), size: rr(.14, .28), size1: .1, spin: 8, cell: CELL.leaf, ramp: i % 2 ? 'leaf' : 'leafdry', solid: 1, er1: .8, turb: .4, owner: own }); } });
    c.hit({ t: END, shape: 'circle', x, z, r: 6.5 * s, power: .52, launch: 11.5, push: 9, element: 'wind', spin: 1, stop: 80, shake: .8 });
  },
};
export const taebaek = {
  meta: { name: '태백 바람', element: 'wind', clip: 'cast_push', dur: 1.9, wind: .22, range: 6, r: 8.8, kind: 'cone', arc: 2.5 },
  run(k, c) {
    const { P, D, S, X, tornado, screen, core, CELL } = k, Rb = k.R, own = c.uid, R = core.rnd, s = c.scale, ARC = 2.5, rr = (a, b) => a + (b - a) * R(), gy = core.heightAt(c.x, c.z), at = (a, q) => [c.x + Math.sin(a) * q, c.z + Math.cos(a) * q], T0 = .2;
    screen.addTint('#2c8f86', .38, 1.55, { up: .15, owner: own }); D.shade({ x: c.px(5), z: c.pz(5), r: 8.5, a: .4, rise: .2, life: 1.6, owner: own });
    // 먹으로 그린 산줄기 세 겹이 앞으로 밀려 나간다: 먼 산은 옅고 높게, 가까운 산은 짙고 낮게
    [[2, 10.4, 6.0, 21], [1, 7.8, 4.3, 16], [0, 5.4, 2.7, 11.5]].forEach(([l, r1, h, w], i) => tornado.ridge({ x: c.x, z: c.z, dir: c.dir, arc: w * s, r0: 1.6 * s, r1: r1 * s, h: h * s, layer: l, seed: [.13, .57, .31][i], ramp: 'jade', life: 1.45 - i * .10, out: .10, delay: T0 + (2 - i) * .06, owner: own }));
    S.slash({ x: c.x, y: gy + .8, z: c.z, dir: c.dir, arc: 3.4, radius: 2.7 * s, width: .55, life: .50, sweep: .08, speed: 9, grow: 1.7, ramp: 'jade', ink: .9, delay: T0 - .04, owner: own });
    // 산바람: 능선을 넘는 붓결
    for (let i = 0; i < 12; i++) { const a = c.dir + ((i + .5) / 12 - .5) * ARC + rr(-.06, .06), [x0, z0] = at(a, 1), [x1, z1] = at(a + rr(-.2, .2), rr(10, 14)), [xm, zm] = at(a, 5.5); Rb.path([x0, gy + rr(.4, 1.4), z0], [x1, gy + rr(.6, 2.6), z1], [xm, gy + rr(1.5, 4.6), zm], { w: rr(.45, 1.0) * s, id: [10, 5, 9, 1][i % 4], ramp: i % 4 === 1 ? 'ink' : 'wind', life: rr(.5, .7), run: rr(.6, .9), hot: .7, twist: .3, delay: T0 + i % 4 * .05, owner: own }); }
    for (let i = 0; i < 5; i++) { const a = c.dir + (i - 2) * .5, [x, z] = at(a, 1.1 * s); D.streak({ x, z, rot: a, len: 8.4 * s, w: (i % 2 ? .5 : 1.2) * s, id: 1, ramp: i % 2 ? 'ink' : 'dust', draw: .22, life: i % 2 ? .55 : .9, out: .8, delay: T0 + .02, owner: own }); }
    for (let i = 0; i < 9; i++) { const a = c.dir + (i / 8 - .5) * ARC, [x, z] = at(a, 1.6); X.add('dust', { x, y: gy + .6, z, vx: Math.sin(a) * rr(10, 15), vz: Math.cos(a) * rr(10, 15), vy: 1.1, drag: 1.7, size: 1.2, size1: rr(2.6, 3.6), life: rr(.8, 1.1), delay: T0 + .03, owner: own }); }
    for (let i = 0; i < (core.low ? 18 : 40); i++) { const a = c.dir + rr(-.5, .5) * ARC, v = rr(8, 19), [x, z] = at(a, 1); P.emit({ x, y: gy + rr(.3, 2.4), z, vx: Math.sin(a) * v, vy: rr(-.2, 3.2), vz: Math.cos(a) * v, drag: 1.5, life: rr(.7, 1.4), size: rr(.14, .28), size1: .1, spin: 9, cell: i % 4 ? CELL.leaf : CELL.dab, ramp: i % 4 === 0 ? 'ink' : i % 2 ? 'leaf' : 'leafdry', solid: 1, er1: .8, turb: .5, delay: T0 + R() * .1, owner: own }); }
    for (let i = 0; i < 3; i++) c.hit({ t: .22 + i * .08, shape: 'arc', x: c.px(-.5), z: c.pz(-.5), r: (4 + i * 2.6) * s, r0: i ? (1.4 + i * 2.4) * s : 0, arc: ARC, power: .9, launch: 5.6, push: 17, element: 'wind', stop: i ? 0 : 60, shake: i ? .2 : .6 });
  },
};
