// 빙(氷): 소한 · 눈보라 걸음 · 고드름 비
const TAU = Math.PI * 2;
// 얼음이 깨지는 순간: 길쭉한 조각이 흩어지고 찬 김이 한 번 피어오른다
function shatter(k, own, x, z, { h = 1.6, n = 6, size = 1, pw = 1, mist = 1.2, delay = 0 } = {}) {
  const R = k.core.rnd, rr = (a, b) => a + (b - a) * R(), gy = k.core.heightAt(x, z); if (k.core.low) n = Math.ceil(n * .5);
  for (let i = 0; i < n; i++) { const a = R() * TAU, q = rr(1.5, 6) * pw; k.solids.rock({ x: x + Math.sin(a) * .35, y: gy + rr(.2, h), z: z + Math.cos(a) * .35, vx: Math.sin(a) * q, vz: Math.cos(a) * q, vy: rr(2, 7) * pw, size: rr(.16, .42) * size, sx: .55, sy: 1.7, sz: .5, ramp: 'ice', life: rr(.6, 1.1), delay, owner: own }); }
  if (mist) k.X.add('dust', { x, y: gy + .7, z, vy: .9, size: mist * size, size1: mist * 2.4 * size, life: .75, ramp: 'frost', bright: .9, delay, owner: own });
}
export const sohan = {
  meta: { name: '소한', element: 'ice', clip: 'slam', dur: 2.4, wind: .34, range: 10, r: 11, kind: 'line', w: 3.8 },
  run(k, c) {
    const { P, D, X, I, S, solids, screen, core, CELL } = k, own = c.uid, R = core.rnd, s = c.scale, rr = (a, b) => a + (b - a) * R(), N = 6, T0 = .34, GAP = .085, END = 1.62;
    screen.addTint('#1d5cf0', .50, 2.0, { up: .28, owner: own }); D.shade({ x: c.px(6), z: c.pz(6), r: 9 * s, a: .45, rise: .3, life: 2.2, out: .3, owner: own });
    D.frost({ x: c.x, z: c.z, r: 2.4 * s, ramp: 'ice', grow: .3, life: 1.9, delay: .04, owner: own });
    S.slash({ x: c.x, y: core.heightAt(c.x, c.z) + .8, z: c.z, dir: c.dir, arc: 3.4, radius: 2.7 * s, tilt: .12, width: .5, life: .40, sweep: .07, ramp: 'ice', speed: 6, grow: 1.4, delay: T0 - .06, owner: own });
    // 얼음이 앞으로 갈라져 나가고, 양옆으로 창살이 숲길처럼 솟는다. 갈수록 높다
    D.streak({ x: c.px(6.2), z: c.pz(6.2), rot: c.dir, len: 13 * s, w: 1.5 * s, id: 7, ramp: 'ice', draw: .5, life: 1.7, out: .5, delay: T0 - .05, owner: own });
    for (let i = 0; i < N; i++) {
      const f = (2 + 1.9 * i) * s, t = T0 + i * GAP, g = 1 + i * .15, o1 = (1.05 + .30 * i) * s; D.frost({ x: c.px(f), z: c.pz(f), r: (2.5 + .16 * i) * s, rot: R() * TAU, ramp: 'ice', grow: .16, life: END - t + .7, delay: t - .03, out: .3, owner: own });
      for (const j of [-1, 1]) {
        solids.ice({ x: c.px(f, j * o1), z: c.pz(f, j * o1), dir: c.dir + j * 1.25, lean: .36, h: rr(2.1, 2.5) * g * s, w: .36 * g * s, rise: .10, life: END - t + i * .03, delay: t, owner: own });
        solids.ice({ x: c.px(f + .6, j * (o1 + .45 * s)), z: c.pz(f + .6, j * (o1 + .45 * s)), dir: c.dir + j * 1.5, lean: .58, h: rr(1.2, 1.5) * g * s, w: .24 * g * s, rise: .12, life: END - t + i * .03, delay: t + .03, owner: own });
        solids.ice({ x: c.px(f - .55, j * (o1 - .35 * s)), z: c.pz(f - .55, j * (o1 - .35 * s)), dir: c.dir + j * .9, lean: .28, h: rr(1.0, 1.4) * g * s, w: .20 * g * s, rise: .12, life: END - t + i * .03, delay: t + .02, owner: own });
      }
      c.at(t, () => { const x = c.px(f), z = c.pz(f), gy = core.heightAt(x, z); shatter(k, own, x, z, { h: .5, n: 5, pw: 1.25, size: .8, mist: i % 2 ? 0 : 1.1 }); for (let q = 0; q < 6; q++) P.emit({ x: c.px(f, rr(-1.6, 1.6)), y: gy + rr(.2, 1), z: c.pz(f, rr(-1.6, 1.6)), vy: rr(1.5, 4), vx: rr(-1, 1), vz: rr(-1, 1), drag: 1.6, life: rr(.5, 1.1), size: rr(.08, .2), size1: .04, cell: q % 3 ? CELL.flake : CELL.star, ramp: 'ice', bright: 1, solid: .7, er1: .8, spin: 2, owner: own }); });
      c.at(END + i * .03, () => { for (const j of [-1, 1]) shatter(k, own, c.px(f, j * o1), c.pz(f, j * o1), { h: 2 * g, n: 5, size: 1.05, pw: .8, mist: 1.2 }); });
      c.hit({ t, shape: 'circle', x: c.px(f), z: c.pz(f), r: (2 + .14 * i) * s, power: .15, launch: 9.2, push: 1.5, element: 'ice', freeze: 1.2, stop: i ? 12 : 55, shake: .35 });
    }
    // 끝에는 여러 갈래 얼음 꽃이 크게 솟는다
    { const f = 12.2 * s, t = T0 + N * GAP; for (let q = 0; q < 7; q++) { const a = c.dir + (q - 3) * .52, m = Math.abs(q - 3); solids.ice({ x: c.px(f) + Math.sin(a) * .4, z: c.pz(f) + Math.cos(a) * .4, dir: a, lean: .10 + m * .20, h: (5.4 - m * .85) * s, w: (.56 - m * .07) * s, rise: .12, life: END - t + .22, delay: t + m * .02, owner: own }); }
      c.at(t, () => { screen.addFlash('#d8f0ff', .30, .08, { owner: own }); I.add('star', { x: c.px(f), y: core.heightAt(c.px(f), c.pz(f)) + 2, z: c.pz(f), size: 2.6 * s, life: .16, ramp: 'ice', owner: own }); D.shock({ x: c.px(f), z: c.pz(f), r: 5 * s, ramp: 'ice', life: .42, w: .3, owner: own }); }); c.at(END + .2, () => shatter(k, own, c.px(f), c.pz(f), { h: 4, n: 12, size: 1.3, pw: 1.1, mist: 2 })); }
    screen.addLight({ x: c.px(6), z: c.pz(6), y: 1.6, r: 11, color: '#6cc8ff', a: 1.0, life: 1.5, delay: T0, owner: own });
    c.hit({ t: END, shape: 'line', x: c.px(.6), z: c.pz(.6), len: 12.5 * s, w: 4.4 * s, power: .10, launch: 4, element: 'ice', stop: 0, shake: .3 });
  },
};
export const nunbora = {
  meta: { name: '눈보라 걸음', element: 'ice', clip: 'dash', dur: 2.0, wind: .08, range: 9, r: 9, kind: 'dash', w: 3.4, move: { t: .08, dur: .3, dist: 9 } },
  run(k, c) {
    const { P, D, X, I, S, solids, screen, core, CELL } = k, Rb = k.R, own = c.uid, R = core.rnd, s = c.scale, L = 9, rr = (a, b) => a + (b - a) * R(), gy = core.heightAt(c.x, c.z);
    screen.addTint('#4a86ff', .42, 1.5, { up: .1, owner: own }); screen.addLines(.5, .3, { r: .32, delay: .06, owner: own });
    // 눈보라가 붓결로 앞질러 흐른다
    for (let i = 0; i < 12; i++) { const j = (i % 2 ? 1 : -1) * rr(.5, 2.0), y0 = gy + rr(.25, 1.5), y1 = gy + rr(.4, 2.8), e = L + rr(2, 6); Rb.path([c.px(1.2, j * .5), y0, c.pz(1.2, j * .5)], [c.px(e, j * 2.0), y1, c.pz(e, j * 2.0)], [c.px(L * .6, j * 2.2), gy + rr(.8, 2.4), c.pz(L * .6, j * 2.2)], { w: rr(.30, .75) * s, id: [5, 10, 9, 7][i % 4], ramp: i % 4 === 3 ? 'ink' : 'ice', life: rr(.45, .65), run: rr(.6, .85), delay: .07 + i * .014, twist: .5, wave: .25, hot: .7, owner: own }); }
    D.streak({ x: c.px(L / 2), z: c.pz(L / 2), rot: c.dir, len: (L + 3) * s, w: 3.6 * s, id: 1, ramp: 'ice', draw: .3, life: 1.5, out: .6, delay: .08, owner: own });
    for (let i = 0; i < 6; i++) { const f = i / 5 * L; D.frost({ x: c.px(f), z: c.pz(f), r: rr(1.7, 2.2) * s, rot: R() * TAU, ramp: 'ice', life: 1.7, delay: .08 + i * .05, grow: .15, owner: own }); X.add('dust', { x: c.px(f), y: gy + .8, z: c.pz(f), vx: c.fx * 4, vz: c.fz * 4, vy: .6, size: 1.2 * s, size1: 2.8 * s, life: .7, ramp: 'frost', bright: .95, delay: .08 + i * .05, owner: own }); }
    for (let i = 0; i < (core.low ? 24 : 54); i++) { const f = R() * L, t = .08 + f / L * .3; P.emit({ x: c.px(f, rr(-1, 1)), y: gy + rr(.2, 2.2), z: c.pz(f, rr(-1, 1)), vx: c.fx * 7 + rr(-2, 2), vy: rr(-.5, 1.8), vz: c.fz * 7 + rr(-2, 2), drag: 2.4, life: rr(.5, 1.2), size: rr(.08, .24), size1: .05, spin: 3, cell: i % 3 ? CELL.flake : CELL.dab, ramp: 'snow', solid: .9, er1: .8, turb: .3, delay: t, owner: own }); }
    // 지나간 길 양옆으로 얼음이 한 박자 늦게 솟고(가운데 길은 비운다), 멈춘 자리 앞에는 부채꼴로 크게 솟는다
    for (let i = 0; i < 7; i++) { const f = .8 + i * 1.25, t = .46 + i * .022; for (const j of [-1, 1]) { const o1 = rr(1.45, 1.8); solids.ice({ x: c.px(f, j * o1), z: c.pz(f, j * o1), dir: c.dir + j * 1.2, lean: .50, h: rr(1.3, 1.9) * s, w: rr(.22, .30) * s, rise: .09, life: 1.28 - t + i * .03, delay: t, owner: own }); solids.ice({ x: c.px(f + .5, j * (o1 + .5)), z: c.pz(f + .5, j * (o1 + .5)), dir: c.dir + j * 1.5, lean: .75, h: rr(.8, 1.2) * s, w: .17 * s, rise: .1, life: 1.28 - t + i * .03, delay: t + .02, owner: own }); } c.at(1.28 + i * .03, () => { for (const j of [-1, 1]) shatter(k, own, c.px(f, j * 1.6), c.pz(f, j * 1.6), { h: 1.2, n: 3, size: .85, pw: .9, mist: i % 2 ? 0 : 1 }); }); }
    for (let i = 0; i < 9; i++) { const m = Math.abs(i - 4), a = c.dir + (i - 4) * .30, q = 2.3 + (i % 2) * .7; solids.ice({ x: c.px(L) + Math.sin(a) * q, z: c.pz(L) + Math.cos(a) * q, dir: a, lean: .32 + m * .06, h: (3.3 - m * .35) * (i % 2 ? .72 : 1) * s, w: (.42 - m * .035) * s, rise: .09, life: .95, delay: .42 + m * .02, owner: own }); }
    c.at(1.40, () => { for (let i = 0; i < 5; i++) { const a = c.dir + (i - 2) * .55; shatter(k, own, c.px(L) + Math.sin(a) * 2.6, c.pz(L) + Math.cos(a) * 2.6, { h: 2.2, n: 5, size: 1.1, mist: 1.2 }); } });
    S.slash({ x: c.px(L - .4), y: gy + 1.0, z: c.pz(L - .4), dir: c.dir, arc: 3.8, radius: 3.0 * s, tilt: .22, ramp: 'ice', width: .5, life: .42, delay: .36, speed: 4, owner: own });
    c.at(.40, () => { const x = c.px(L), z = c.pz(L); D.shock({ x, z, r: 4.6 * s, ramp: 'ice', life: .42, w: .3, owner: own }); I.add('cross', { x, y: gy + 1.2, z, size: 1.7 * s, life: .34, ramp: 'ice', ramp2: 'ice', ink: .7, owner: own }); screen.addLight({ x, z, r: 9, color: '#7accff', a: 1, life: .5, owner: own }); });
    for (let i = 0; i < 3; i++) c.hit({ t: .14 + i * .08, shape: 'line', x: c.px(i * 3), z: c.pz(i * 3), len: 3.4 * s, w: 3.4 * s, power: .55, launch: 3.4, push: 3, element: 'ice', freeze: 1.6, stop: i ? 0 : 45, shake: .3 });
    c.hit({ t: .52, shape: 'line', x: c.px(-.3), z: c.pz(-.3), len: (L + 1.5) * s, w: 3.8 * s, power: .4, launch: 7.4, push: 2, element: 'ice', stop: 40, shake: .45 });
  },
};
export const godeureum = {
  meta: { name: '고드름 비', element: 'ice', clip: 'cast_sky', dur: 3.0, wind: .5, range: 10, r: 6.5, kind: 'area' },
  run(k, c, o) {
    const { P, D, X, I, solids, B, screen, core, CELL } = k, Rb = k.R, own = c.uid, R = core.rnd, s = c.scale, rr = (a, b) => a + (b - a) * R(), x = o.target?.x ?? c.px(5), z = o.target?.z ?? c.pz(5), RAD = 6.4 * s, gy = core.heightAt(x, z), FIN = 1.75, END = 2.3;
    screen.addTint('#1c4ee0', .52, 2.6, { up: .35, owner: own }); D.shade({ x, z, r: RAD * 1.5, a: .5, rise: .35, life: 2.7, out: .3, owner: own }); D.ring({ x, z, r: RAD * 1.05, ramp: 'ice', w: .10, r0: .82, draw: .4, life: 1.7, out: .3, owner: own });
    // 하늘에 커다란 눈꽃이 피고, 찬 바람이 둘레를 휘감는다
    I.add('snow', { x: c.px(14, 0), y: gy + 6.6, z: c.pz(14, 0), size: 4.3 * s, life: 2.15, rot: .26, ramp: 'ice', grow: 1.05, fwd: 0, seed: .4, delay: .03, owner: own });
    for (let i = 0; i < 5; i++) Rb.helix({ x, z, y: gy + .4 + i * .7, r0: (6.6 - i * .2) * s, r1: (6.0 - i * .4) * s, h: 1.3, turn: 3.0, spin: 2.2 + i * .3, from: i * 1.26, w: (.62 - i * .06) * s, id: [5, 10, 9, 10, 5][i], ramp: i === 2 ? 'ink' : 'ice', life: 1.95, draw: .35, out: .65, hot: .4, a: .9, delay: .1 + i * .05, owner: own });
    const N = 15; for (let i = 0; i < N; i++) {
      const a = i * 2.4, q = Math.min(RAD * .9, (.8 + i * .40) * s), px = x + Math.sin(a) * q, pz = z + Math.cos(a) * q, t = .42 + i * .075, big = i % 2 === 0, h = (big ? rr(3.2, 4.0) : rr(2.1, 2.7)) * s, dr = R() * TAU; solids.ice({ x: px, z: pz, dir: dr, lean: rr(.08, .26), h, w: h * .105, rise: .15, fall: 6.4, life: END - t - .02 + i * .008, delay: t, owner: own });
      B.seg(px - Math.sin(dr) * 1.4, gy + 7, pz - Math.cos(dr) * 1.4, px, gy + .5, pz, { life: .24, w0: .03, w1: .16 * (big ? 1.4 : 1), ramp: 'ice', bright: .9, solid: .7, run: .8, thin: .5, delay: t, owner: own });
      c.at(t + .14, () => { D.frost({ x: px, z: pz, r: (big ? 2.1 : 1.5) * s, rot: R() * TAU, ramp: 'ice', grow: .12, life: END - t + .4, owner: own }); D.shock({ x: px, z: pz, r: (big ? 2.4 : 1.7) * s, ramp: 'ice', life: .3, w: .38, owner: own }); I.add('hit', { x: px, y: gy + .5, z: pz, size: (big ? 1.1 : .8) * s, life: .24, ramp: 'ice', ink: .4, owner: own }); shatter(k, own, px, pz, { h: .4, n: big ? 4 : 2, size: .8, pw: 1.1, mist: big ? 1.1 : 0 }); });
      c.at(END + i * .008, () => shatter(k, own, px, pz, { h: h * .6, n: big ? 5 : 3, size: 1, pw: .9, mist: i % 3 ? 0 : 1.3 }));
      if (big) c.hit({ t: t + .15, shape: 'circle', x: px, z: pz, r: 2.5 * s, power: .085, launch: 4.5, push: 2, element: 'ice', freeze: .8, stop: 0, shake: .14 });
    }
    // 마지막: 눈꽃 한 송이가 피며 둘레로 창살이 솟는다
    c.at(FIN, () => { screen.addFlash('#dcf2ff', .36, .09, { owner: own }); screen.addLight({ x, z, y: 2, r: 12, color: '#7cd0ff', a: 1.3, life: .7, owner: own }); D.frost({ x, z, r: RAD * 1.08, rot: R() * TAU, ramp: 'ice', grow: .20, life: 1.2, owner: own }); D.shock({ x, z, r: RAD * 1.45, ramp: 'ice', life: .5, w: .22, owner: own }); I.add('star', { x, y: gy + 1.4, z, size: 3 * s, life: .15, ramp: 'ice', fwd: 2, owner: own });
      for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, q = RAD * .80, w = i % 2 ? 1 : .72; solids.ice({ x: x + Math.sin(a) * q, z: z + Math.cos(a) * q, dir: a, lean: .5, h: 2.7 * w * s, w: .34 * w * s, rise: .09, life: END - FIN + .1, owner: own }); if (i % 2) X.add('dust', { x: x + Math.sin(a) * q, y: gy + .5, z: z + Math.cos(a) * q, vx: Math.sin(a) * 3, vz: Math.cos(a) * 3, vy: 1, size: 1.2, size1: 2.8, life: .7, ramp: 'frost', owner: own }); } });
    c.at(END + .08, () => { for (let i = 0; i < 12; i += 2) { const a = i / 12 * TAU, q = RAD * .85; shatter(k, own, x + Math.sin(a) * q, z + Math.cos(a) * q, { h: 1.6, n: 4, size: .9, mist: 1.1 }); } });
    for (let i = 0; i < (core.low ? 20 : 44); i++) P.emit({ x: x + rr(-6, 6), y: gy + rr(1, 5.5), z: z + rr(-6, 6), vx: rr(-1, 1), vy: rr(-2.4, -.8), vz: rr(-1, 1), life: rr(1, 1.8), size: rr(.07, .18), size1: .05, spin: 2, cell: CELL.flake, ramp: 'snow', solid: .9, er1: .85, turb: .4, delay: rr(.2, 1.6), owner: own });
    c.hit({ t: FIN, shape: 'circle', x, z, r: 6.6 * s, power: .33, launch: 8, push: 5, element: 'ice', freeze: 1, stop: 70, shake: .7 });
  },
};
