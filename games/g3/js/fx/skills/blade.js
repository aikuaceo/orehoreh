// 검(劍)과 몸: 초승 베기 · 땅울림 · 분신 · 본국검 연격 · 권법 밀쳐내기
const TAU = Math.PI * 2, rootOf = (o) => { const f = o.follow; return f?.actor?.group || f?.group || (f?.isObject3D ? f : null); };
export const choseung = {
  meta: { name: '초승 베기', element: 'ink', clip: 'combo5', dur: 1.7, wind: .2, range: 9, r: 13, kind: 'wave', w: 8 },
  run(k, c) {
    const { P, D, S, X, I, screen, core, CELL } = k, Rb = k.R, own = c.uid, R = core.rnd, s = c.scale, rr = (a, b) => a + (b - a) * R(), T0 = .19, V = 15, gy = core.heightAt(c.x, c.z);
    // 밤이 내려앉고 하늘에 초승달이 뜬다. 먹구름 두 줄기가 달을 스친다
    screen.addTint('#2a2f9c', .60, 1.4, { up: .12, owner: own }); I.add('moon', { x: c.px(15, -4.6), y: gy + 5.75, z: c.pz(15, -4.6), size: 2.5 * s, rot: -.35, life: 1.45, ramp: 'moon', grow: 1.05, fwd: 0, delay: .02, owner: own }); D.shade({ x: c.px(5), z: c.pz(5), r: 9 * s, a: .4, rise: .15, life: 1.4, owner: own });
    for (let i = 0; i < 4; i++) X.add(i % 2 ? 'inkB' : 'inkA', { x: c.px(15.4, -7.2 + i * 1.9), y: gy + 5.2 + (i % 2) * 1.1, z: c.pz(15.4, -7.2 + i * 1.9), vx: -c.fz * -.8, vz: c.fx * -.8, vy: .05, drag: .3, rot: 1.2 + i, size: 2.2, size1: 4.6, life: 1.5, delay: .02 + i * .05, owner: own });
    // 초승달 둘이 비스듬히 엇갈려 베고, 셋째가 크게 누워 앞으로 달려 나간다
    const moon = (d, r, arc, tilt, pitch, w, life, sp, grow, y = 1.0, f = -.4) => S.slash({ x: c.px(f), y: gy + y, z: c.pz(f), dir: c.dir, arc, radius: r * s, width: w, tilt, pitch, life, sweep: .075, speed: sp, grow, ramp: 'lilac', style: 'moon', ink: .9, flare: .45, delay: T0 + d, owner: own });
    moon(-.02, 4.3, 2.7, .80, -.42, .46, .62, 5, 1.22, .9); moon(.10, 4.5, -2.7, -.80, -.42, .46, .62, 6, 1.22, .9); moon(.24, 4.8, 3.0, .06, -.62, .52, .86, V, 1.45, .1, -.6);
    // 땅에도 가로로 벤 먹 자국 셋과 흰 틈이 남는다
    [[3.6, .22, 7.5], [6.4, -.18, 9.5], [9.8, .05, 12]].forEach(([f, t, l], i) => { const d = [.02, .12, .30][i]; D.streak({ x: c.px(f), z: c.pz(f), mid: true, rot: c.dir + Math.PI / 2 + t, len: l * s, w: .62 * s, id: [9, 10, 9][i], ramp: 'ink', draw: .10, life: 1.0, out: .8, a: .8, delay: T0 + d, owner: own }); D.streak({ x: c.px(f + .1), z: c.pz(f + .1), mid: true, rot: c.dir + Math.PI / 2 + t, len: l * .92 * s, w: .20 * s, id: 7, ramp: 'lilac', draw: .10, life: .6, out: .5, delay: T0 + d + .01, owner: own }); });
    D.shock({ x: c.x, z: c.z, r: 4.2 * s, ramp: 'lilac', life: .36, w: .22, delay: T0, owner: own });
    c.every(.04, T0 + .03, T0 + .86, (i, u) => { const f = V * (i * .04 + .03) + .8, w = 3.3 + u * 1.2; for (const j of [-1, 1]) { const x = c.px(f, j * w), z = c.pz(f, j * w); if (i % 2 === 0) X.add('dust', { x, y: gy + .3, z, vx: c.fz * j * 2 + c.fx * 3, vy: 1.2, vz: -c.fx * j * 2 + c.fz * 3, size: .7, size1: rr(1.6, 2.3), life: rr(.5, .8), owner: own }); P.emit({ x, y: gy + .2, z, vx: c.fz * j * rr(1, 4) + c.fx * 5, vy: rr(3, 7), vz: -c.fx * j * rr(1, 4) + c.fz * 5, grav: 13, life: rr(.4, .8), size: rr(.08, .2), size1: .05, cell: CELL.drop, stretch: .05, ramp: 'ink', solid: 1, er1: .8, owner: own }); }
      for (let q = 0; q < 2; q++) P.emit({ x: c.px(f - 1, rr(-3, 3)), y: gy + rr(.6, 3.4), z: c.pz(f - 1, rr(-3, 3)), vx: c.fx * rr(1, 5), vy: rr(-.5, 1.5), vz: c.fz * rr(1, 5), drag: 1.6, life: rr(.5, 1.1), size: rr(.05, .12), size1: .02, cell: CELL.ember, ramp: q ? 'moon' : 'lilac', bright: 1.1, solid: .6, er1: .8, turb: .3, owner: own }); });
    screen.addLight({ x: c.px(3), z: c.pz(3), y: 2, r: 9, color: '#c9bcff', a: 1.0, life: .7, delay: T0, owner: own }); screen.addLines(.35, .22, { r: .42, delay: T0, owner: own });
    for (let i = 0; i < 5; i++) c.hit({ t: T0 + .03 + i * .11, shape: 'line', x: c.px(-.6 + i * 1.75), z: c.pz(-.6 + i * 1.75), len: 3.6 * s, w: 8 * s, power: .22, launch: 5.5 + i * .5, push: 8, element: 'ink', stop: i ? 16 : 85, shake: i ? .15 : .6 });
  },
};
export const ttangullim = {
  meta: { name: '땅울림', element: 'earth', clip: 'slam', dur: 2.2, wind: .36, range: 4.5, r: 7.5, kind: 'around' },
  run(k, c) {
    const { P, D, X, I, S, solids, screen, core, CELL } = k, own = c.uid, R = core.rnd, s = c.scale, rr = (a, b) => a + (b - a) * R(), x = c.px(.8), z = c.pz(.8), gy = core.heightAt(x, z), T0 = .36, END = 1.5, cp = k.camera?.position, ca = cp ? Math.atan2(cp.x - x, cp.z - z) : c.dir + Math.PI;   // ca = 카메라 쪽
    screen.addTint('#c2691c', .44, 1.8, { up: .25, owner: own }); D.shade({ x, z, r: 9 * s, a: .45, rise: .25, life: 1.9, owner: own });
    c.at(T0, () => {
      screen.addFlash('#ffeccc', .36, .09, { owner: own }); screen.addLines(.45, .2, { r: .34, owner: own }); screen.addLight({ x, z, y: 1.4, r: 9, color: '#ffb060', a: 1, life: .6, owner: own });
      D.crack({ x, z, r: 7.4 * s, rot: R() * TAU, life: 1.75, grow: .26, out: .3, ramp: 'earth', owner: own }); I.add('cross', { x, y: gy + .9, z, size: 2.0 * s, life: .34, ramp: 'earth', ramp2: 'dust', ink: 1, owner: own });
      // 돌기둥이 물결처럼 세 번 솟는다. 바깥으로 갈수록 크다
      for (let i = 0; i < 3; i++) { const r = (1.9 + i * 2.15) * s, n = 9 + i * 5, d = i * .12; D.shock({ x, z, r: (3.4 + i * 2.5) * s, ramp: 'dust', life: .5, w: .34, delay: d, owner: own });
        for (let j = 0; j < n; j++) { const a = (j + rr(-.18, .18)) / n * TAU + i * .3, q = r * rr(.94, 1.06), fr = Math.max(0, Math.cos(a - ca)), g = (j % 3 === 0 ? 1.25 : j % 3 === 1 ? .8 : .95) * (1 - .62 * fr); solids.ice({ x: x + Math.sin(a) * q, z: z + Math.cos(a) * q, dir: a, lean: rr(.30, .50), h: (1.25 + i * .50) * g * s, w: (.40 + i * .08) * g * s, rise: .09, life: END - T0 - d + rr(0, .15), delay: d + rr(0, .03), ramp: 'stone', owner: own });
          if (j % 2 === 0) X.add('dust', { x: x + Math.sin(a) * q, y: gy + .5, z: z + Math.cos(a) * q, vx: Math.sin(a) * 4, vy: rr(1.4, 2.6), vz: Math.cos(a) * 4, size: 1.1, size1: rr(2.4, 3.2), life: rr(.7, 1.0), delay: d + .02, owner: own }); if (j % 2) solids.rock({ x: x + Math.sin(a) * q, y: gy + .2, z: z + Math.cos(a) * q, vx: Math.sin(a) * rr(1, 4), vy: rr(5, 9), vz: Math.cos(a) * rr(1, 4), size: rr(.16, .42) * s, life: rr(.9, 1.3), heat: .5, delay: d, owner: own }); } }
    });
    c.at(END, () => { for (let i = 0; i < 10; i++) { const a = i / 10 * TAU, q = (2 + (i % 3) * 2) * s; X.add('dust', { x: x + Math.sin(a) * q, y: gy + .5, z: z + Math.cos(a) * q, vy: .8, size: 1.1, size1: 2.6, life: .8, owner: own }); solids.rock({ x: x + Math.sin(a) * q, y: gy + .8, z: z + Math.cos(a) * q, vx: rr(-2, 2), vy: rr(1, 3), vz: rr(-2, 2), size: rr(.2, .4), life: .8, owner: own }); } });
    for (let i = 0; i < 3; i++) c.hit({ t: T0 + i * .12, shape: i ? 'ring' : 'circle', x, z, r0: i * 2.1 * s, r: (3.0 + i * 2.3) * s, power: [.5, .3, .2][i], launch: 9 - i * 1.2, push: 4 + i, element: 'earth', stop: i ? 0 : 100, shake: i ? .3 : 1 });
  },
};
export const bunsin = {
  meta: { name: '분신', element: 'ink', clip: 'ready', dur: 2.3, wind: .3, range: 7, r: 6, kind: 'area' },
  run(k, c, o) {
    const { P, D, S, X, I, screen, core, CELL, clones } = k, own = c.uid, R = core.rnd, s = c.scale, rr = (a, b) => a + (b - a) * R(), x = c.px(3.5), z = c.pz(3.5), gy = core.heightAt(x, z), root = rootOf(o), F = o.follow, FIN = 1.84, sm = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };
    screen.addTint('#4a1030', .48, 2.0, { up: .22, owner: own }); D.shade({ x, z, r: 8.5 * s, a: .55, rise: .25, life: 2.1, owner: own }); D.ring({ x, z, r: 5.6 * s, ramp: 'ink', w: .07, r0: .6, draw: .4, life: 1.9, out: .3, delay: .08, owner: own }); D.ring({ x, z, r: 6.0 * s, ramp: 'red', w: .03, r0: .7, draw: .45, life: 1.8, out: .3, delay: .12, owner: own });
    // 세 분신의 자리: 둘레를 돌다가 벨 때마다 안으로 파고든다
    const seq = Array.from({ length: 9 }, (_, i) => ({ t: .42 + i * .155, i, w: i % 3 })), place = (i, t) => { const a = i * 2.094 + .5 + c.dir + Math.max(0, t - .3) * 1.7; let q = 3.7; for (const e of seq) if (e.w === i) q -= 2.0 * Math.max(0, 1 - Math.abs(t - e.t) / .13); q *= 1 - sm(FIN - .16, FIN, t) * .85; return [x + Math.sin(a) * q * s, z + Math.cos(a) * q * s, a + Math.PI]; };
    for (let i = 0; i < 3; i++) { const t = .10 + i * .07, [X0, Z0] = place(i, t); X.add('inkA', { x: X0, y: gy + 1, z: Z0, vy: .4, size: 1.2, size1: 2.8, life: .75, delay: t, owner: own }); X.add('inkB', { x: X0, y: gy + .8, z: Z0, vy: 1, size: 1, size1: 2.4, life: .7, delay: t + .03, owner: own }); D.splat({ x: X0, z: Z0, r: 1.5, life: 1.6, a: .8, delay: t, owner: own }); }
    const pos = F?.position || F, hdir = () => F?.dir ?? F?.yaw ?? c.dir; c.during(.12, FIN + .10, (u, dt, t0) => { const t = t0 + .12, l = []; for (let i = 0; i < 3; i++) { const [X1, Z1, a] = place(i, t); l.push({ x: X1, z: Z1, turn: a - hdir(), show: sm(.12 + i * .07, .32 + i * .07, t) * (1 - sm(FIN, FIN + .10, t)), seed: i * .31, ramp: 'red' }); } if (root && pos) clones.show(root, pos, l); }, () => clones.hide(root));
    for (const e of seq) c.at(e.t, () => { const [X1, Z1, a] = place(e.w, e.t), v = e.i % 2 ? -1 : 1; S.slash({ x: X1, y: gy + 1.0, z: Z1, dir: a, arc: v * 3.3, radius: (2.9 + (e.i > 5 ? .6 : 0)) * s, tilt: [.35, -.5, .9, -.2, 1.2, -.9][e.i % 6], width: .5, life: .42, sweep: .08, ramp: 'red', style: 'ink', ink: .8, owner: own }); S.slash({ x: X1, y: gy + 1.2, z: Z1, dir: a + .2, arc: -v * 2.6, radius: 3.6 * s, tilt: -[.35, -.5, .9, -.2, 1.2, -.9][e.i % 6] * .8, width: .28, life: .34, sweep: .06, ramp: 'red', style: 'ink', ink: .4, delay: .05, owner: own }); k.C.dust({ x: X1, z: Z1, n: 1, size: .9, owner: own }); for (let j = 0; j < 6; j++) { const b = a + rr(-.9, .9), q = rr(4, 9); P.emit({ x: X1, y: gy + rr(.6, 1.5), z: Z1, vx: Math.sin(b) * q, vy: rr(0, 3), vz: Math.cos(b) * q, drag: 2, grav: 9, life: rr(.35, .6), size: rr(.08, .2), size1: .04, stretch: .05, cell: CELL.drop, ramp: 'ink', solid: 1, er1: .8, owner: own }); } if (e.i === 5) { screen.addLines(.3, .16, { r: .4, owner: own }); } });
    for (const e of seq) { const a = e.w * 2.094 + .5; c.hit({ t: e.t + .03, shape: 'circle', x: x + Math.sin(a + c.dir) * 1.6, z: z + Math.cos(a + c.dir) * 1.6, r: 3.6 * s, power: .075, launch: e.i > 5 ? 5 : 3.2, push: 2, element: 'ink', stop: e.i > 5 ? 26 : 12, shake: .18 }); }
    c.at(FIN, () => { screen.addFlash('#ffd8c8', .34, .08, { owner: own }); screen.addLines(.45, .2, { r: .34, owner: own }); I.add('cross', { x, y: gy + 1.2, z, size: 3.0 * s, life: .42, ramp: 'red', ramp2: 'red', ink: 1, owner: own }); D.shock({ x, z, r: 7.4 * s, ramp: 'red', life: .45, w: .20, owner: own }); D.splat({ x, z, r: 3.6 * s, life: 1.8, a: .8, owner: own }); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU, q = rr(3, 6); X.add(i % 2 ? 'inkA' : 'inkB', { x: x + Math.sin(a), y: gy + rr(.8, 1.8), z: z + Math.cos(a), vx: Math.sin(a) * q, vy: rr(.6, 2), vz: Math.cos(a) * q, size: 1.3, size1: rr(2.6, 3.8), life: rr(.7, 1.0), owner: own }); } screen.addLight({ x, z, y: 1.6, r: 9, color: '#ff5a3a', a: 1.2, life: .4, owner: own }); });
    c.hit({ t: FIN + .02, shape: 'circle', x, z, r: 6 * s, power: .32, launch: 8.5, push: 5, element: 'ink', stop: 80, shake: .7 });
  },
};
export const bonguk = {
  meta: { name: '본국검 연격', element: 'ink', clip: 'combo4', dur: 1.35, wind: .12, range: 4, r: 4.2, kind: 'cone', arc: 3, move: { t: .1, dur: .6, dist: 3.5 } },
  run(k, c) {
    const { S, D, P, X, I, screen, core, CELL } = k, own = c.uid, s = c.scale, R = core.rnd, rr = (a, b) => a + (b - a) * R(), gy = () => core.heightAt(c.x, c.z); c.follows = true; screen.addTint('#6a3a14', .30, 1.2, { up: .1, owner: own });
    // 본국검의 큰 돌려베기: 비스듬히 엇갈려 다섯, 마지막은 온몸으로 도는 한 획
    const seq = [[.12, 3.2, .45, 2.9], [.23, -3.2, -.55, 2.9], [.34, 3.4, .95, 3.0], [.45, -3.4, -1.05, 3.0], [.56, 3.6, .15, 3.2], [.70, 5.7, .10, 4.1]];
    seq.forEach(([t, arc, tilt, r], i) => { const last = i === 5; c.at(t, () => { c.tie(() => S.slash({ x: c.x, y: gy() + 1.1, z: c.z, dir: c.dir, arc, tilt, radius: r * s, width: last ? .56 : .46, life: last ? .52 : .36, sweep: last ? .15 : .07, ramp: 'moon', ink: .9, owner: own })); for (let j = 0; j < (last ? 12 : 4); j++) { const a = c.dir + rr(-1.2, 1.2) * (last ? 2.4 : 1), q = rr(4, 10); P.emit({ x: c.x + Math.sin(a) * 1.6, y: gy() + rr(.6, 1.7), z: c.z + Math.cos(a) * 1.6, vx: Math.sin(a) * q, vy: rr(0, 3), vz: Math.cos(a) * q, drag: 2.2, grav: 8, life: rr(.3, .55), size: rr(.07, .17), size1: .03, stretch: .05, cell: CELL.drop, ramp: 'ink', solid: 1, er1: .8, owner: own }); }
        if (last) { D.shock({ x: c.x, z: c.z, r: 5.6 * s, ramp: 'moon', life: .42, w: .24, owner: own }); D.ring({ x: c.x, z: c.z, r: 4.3 * s, ramp: 'ink', w: .14, r0: .8, draw: .14, life: .9, out: .7, owner: own }); k.C.dust({ x: c.x, z: c.z, n: 6, size: 1.2, spread: 3, owner: own }); screen.addLines(.35, .18, { r: .4, owner: own }); } });
      c.hit({ t: t + .03, shape: last ? 'circle' : 'arc', x: c.x, z: c.z, r: (last ? 4.6 : 4.1) * s, arc: 2.6, power: last ? .35 : .13, launch: last ? 8.2 : 2.6, push: last ? 8 : 1.2, element: 'ink', stop: last ? 80 : 16, shake: last ? .6 : .12 }); });
  },
};
export const gwonbeop = {
  meta: { name: '권법 밀쳐내기', element: 'earth', clip: 'upper', dur: 1.1, wind: .14, range: 3.4, r: 3.8, kind: 'cone', arc: 2.8 },
  run(k, c) {
    const { P, D, X, I, S, screen, core, CELL } = k, Rb = k.R, own = c.uid, R = core.rnd, s = c.scale, rr = (a, b) => a + (b - a) * R(), T0 = .14, gy = core.heightAt(c.x, c.z); screen.addTint('#b8761e', .30, .8, { up: .08, owner: own });
    c.at(T0, () => {
      // 먹으로 찍은 손바닥이 밀려 나간다(장풍)
      for (let i = 0; i < 3; i++) I.add('palm', { x: c.px(1.3 + i * 1.5), y: gy + 1.25 + i * .12, z: c.pz(1.3 + i * 1.5), size: (.95 + i * .42) * s, rot: rr(-.12, .12), life: .34 + i * .10, ramp: 'earth', delay: i * .055, grow: 1.18, fwd: .2, seed: .9, owner: own });
      I.add('ring', { x: c.px(1.6), y: gy + 1.2, z: c.pz(1.6), size: 2.0 * s, life: .30, ramp: 'earth', owner: own }); D.shock({ x: c.px(.6), z: c.pz(.6), r: 5.2 * s, ramp: 'dust', life: .45, w: .3, owner: own }); screen.addLines(.45, .2, { r: .36, owner: own }); screen.addLight({ x: c.px(1.5), z: c.pz(1.5), y: 1.3, r: 6, color: '#ffc070', a: .9, life: .3, owner: own });
      for (let i = 0; i < 9; i++) { const a = c.dir + (i - 4) * .30, q = rr(5, 7.5); Rb.path([c.x + Math.sin(a) * .8, gy + rr(.6, 1.6), c.z + Math.cos(a) * .8], [c.x + Math.sin(a) * q, gy + rr(.4, 2.4), c.z + Math.cos(a) * q], null, { w: rr(.28, .6) * s, id: [10, 5, 9][i % 3], ramp: i % 3 ? 'ink' : 'earth', life: .36, run: .8, hot: .6, owner: own }); }
      for (let i = 0; i < 7; i++) { const a = c.dir + (i - 3) * .42; X.add('dust', { x: c.x + Math.sin(a) * 1.4, y: gy + .5, z: c.z + Math.cos(a) * 1.4, vx: Math.sin(a) * 9, vy: 1, vz: Math.cos(a) * 9, drag: 2.4, size: .9, size1: rr(1.9, 2.7), life: rr(.55, .8), owner: own }); }
    });
    c.hit({ t: T0 + .01, shape: 'arc', x: c.px(-.2), z: c.pz(-.2), r: 4.0 * s, arc: 2.8, power: 1, launch: 7, push: 14, element: 'earth', stop: 80, shake: .6 });
  },
};
