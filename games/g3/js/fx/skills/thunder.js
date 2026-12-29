// 뢰(雷): 천둥 북 · 벼락 창
const TAU = Math.PI * 2;
// 벼락 한 줄기: 하늘에서 땅까지, 떨어진 자리의 불꽃·그을음까지 한 번에
function strike(k, own, x, z, { w = .2, h = 11, delay = 0, r = 1.6, br = 3, big = false } = {}) {
  const { B, D, I, X, core } = k, R = core.rnd, rr = (a, b) => a + (b - a) * R(), gy = core.heightAt(x, z); const sx = x + rr(-2, 2), sz = z + rr(-2, 2), near = Math.min(1, Math.max(.35, Math.hypot(k.camera.position.x - x, k.camera.position.z - z) / 9));
  B.bolt([sx, gy + h, sz], [x, gy + .05, z], { life: .34, w, br, n: 17, jag: .70, delay, owner: own }); B.bolt([sx, gy + h, sz], [x, gy + .05, z], { life: .24, w: w * .42, br: 1, n: 14, jag: .95, delay: delay + .06, owner: own });
  D.scorch({ x, z, r: r * .95, rot: R() * TAU, ramp: 'thunder', a: 1.1, life: 1.5, delay, owner: own }); D.shock({ x, z, r: r * 1.5, ramp: 'thunder', life: .28, w: .34, delay, owner: own }); I.add('star', { x, y: gy + .55, z, size: r * .85 * near, life: .17, ramp: 'thunder', delay, owner: own });
  k.C.sparks(x, gy + .3, z, core.low ? 3 : 6, 3, 9, 'thunder', 1.2, null, delay, own, 5); if (big) X.add('dust', { x, y: gy + .6, z, vy: 1.6, size: 1.2, size1: 2.8, life: .7, delay: delay + .03, owner: own });
}
export const cheondung = {
  meta: { name: '천둥 북', element: 'thunder', clip: 'cast_ring', dur: 2.2, wind: .36, range: 6, r: 7.6, kind: 'around' },
  run(k, c) {
    const { P, D, B, I, X, S, solids, screen, core, CELL } = k, own = c.uid, R = core.rnd, s = c.scale, rr = (a, b) => a + (b - a) * R(), x = c.x, z = c.z, gy = core.heightAt(x, z);
    // 먹구름 낀 밤으로 가라앉고, 발밑에 큰북이 그려진다
    screen.addTint('#3b1fae', .62, 1.95, { up: .28, owner: own }); D.shade({ x, z, r: 10 * s, a: .6, rise: .3, life: 2.0, out: .3, owner: own }); D.drum({ x, z, r: 3.5 * s, life: 1.95, draw: .30, out: .22, spin: .9, owner: own });
    for (let i = 0; i < 6; i++) k.R.helix({ x, z, y: gy + .15, r0: 3.4 * s, r1: .7 * s, h: 2.6, turn: 2.6, spin: 5, from: i * 1.05, w: .22 * s, id: 9, ramp: 'thunder', life: .40, run: .6, hot: 1, owner: own });
    [.36, .66, .96].forEach((t, b) => { const r = (3.4 + 2.1 * b) * s, n = 5 + b * 2, last = b === 2;
      c.at(t, () => {
        screen.addFlash('#e9dcff', .26 + b * .07, .08, { owner: own }); screen.addLight({ x, z, y: 2.4, r: 10 + b * 2.5, color: '#b08cff', a: 1.25 + b * .2, life: .32, owner: own }); if (last) screen.addLines(.45, .2, { r: .36, owner: own });
        D.shock({ x, z, r: r * 1.22, ramp: 'thunder', life: .40, w: .20, owner: own }); D.ring({ x, z, r: r * 1.02, ramp: 'thunder', w: .055, r0: .5, draw: .10, life: .55, out: .7, owner: own }); D.glow({ x, z, r: 3.4 * s, ramp: 'thunder', a: .34, at: .55, life: .24, owner: own });
        for (let i = 0; i < n; i++) { const a = i / n * TAU + b * .5 + rr(-.12, .12), q = r * rr(.74, .92); strike(k, own, x + Math.sin(a) * q, z + Math.cos(a) * q, { w: .17 + b * .035, delay: i % 3 * .022, r: 1.35 + b * .2, br: last ? 3 : 2, big: i % 2 === 0 }); }
        // 북가죽이 튀듯 자갈이 뜬다
        for (let i = 0; i < 6 + b * 3; i++) { const a = R() * TAU, q = rr(1, r * .9); solids.rock({ x: x + Math.sin(a) * q, y: gy + .05, z: z + Math.cos(a) * q, vx: Math.sin(a) * 1.2, vz: Math.cos(a) * 1.2, vy: rr(3, 6 + b), size: rr(.10, .26), life: rr(.6, .9), owner: own }); }
      });
      c.hit({ t: t + .01, shape: b ? 'ring' : 'circle', x, z, r0: b ? (1.5 + b * 1.4) * s : 0, r, power: [.28, .3, .42][b], launch: 6 + b * 1.8, push: 5 + b * 2, element: 'thunder', stun: .6, stop: [40, 50, 90][b], shake: .4 + b * .25 }); });
    // 남은 전기가 땅을 기어 다닌다
    c.every(.07, 1.08, 1.8, () => { const a = R() * TAU, q = rr(1.5, 6.5) * s, a2 = a + rr(-.5, .5), q2 = q + rr(-1.4, 1.4), px = x + Math.sin(a) * q, pz = z + Math.cos(a) * q, X2 = x + Math.sin(a2) * q2, Z2 = z + Math.cos(a2) * q2; B.bolt([px, core.heightAt(px, pz) + .12, pz], [X2, core.heightAt(X2, Z2) + .12, Z2], { n: 6, jag: .22, w: .055, br: 0, life: .16, owner: own }); });
  },
};
export const byeorak = {
  meta: { name: '벼락 창', element: 'thunder', clip: 'throw', dur: 1.8, wind: .26, range: 14, r: 16, kind: 'line', w: 2.2 },
  run(k, c) {
    const { P, D, B, S, I, X, swords, screen, core, CELL } = k, own = c.uid, R = core.rnd, s = c.scale, L = 16, T0 = .26, FLY = .16, rr = (a, b) => a + (b - a) * R(), gy = core.heightAt(c.x, c.z), y = gy + 1.35;
    screen.addTint('#3a24b4', .55, 1.35, { up: .12, owner: own }); D.shade({ x: c.px(7), z: c.pz(7), r: 10, a: .4, rise: .15, life: 1.4, owner: own });
    for (let i = 0; i < 6; i++) { const j = (i - 2.5) * .8; B.bolt([c.px(-.3, j), y + 1.3 + rr(-.2, .2), c.pz(-.3, j)], [c.px(-.3, j + rr(.6, 1.1)), y + 1.3 + rr(-.6, .6), c.pz(-.3, j + rr(.6, 1.1))], { n: 6, jag: .28, w: .06, br: 0, life: .16, delay: .03 + i * .03, owner: own }); }
    // 번개로 벼린 창: 머리 위에 가로로 떠올랐다가 앞으로 돌아 날아간다
    const sm = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); }; c.during(.02, T0 + FLY, (u, dt, t0) => { const t = t0 + .02, f = Math.max(0, (t - T0) / FLY), e = sm(.13, T0, t), dx = c.fx * e + c.fz * (1 - e), dz = c.fz * e - c.fx * (1 - e), d = f <= 0 ? -1.3 * sm(.12, .23, t) : -1.3 + f * (L + .4), g = sm(0, .13, t), y1 = y + 1.35 * (1 - f * .9) + .25 * (1 - e), hx = c.px(d) + dx * 2.6 * s * g, hz = c.pz(d) + dz * 2.6 * s * g, bx = c.px(d) - dx * 2.4 * s * g, bz = c.pz(d) - dz * 2.4 * s * g; swords.small.put(hx, y1, hz, dx, -.04 * f, dz, 1.57 * (1 - e) + f * 14, 1.7 * s, g, .3, 'thunder', .7);
      for (let j = 0; j < 2; j++) B.bolt([bx, y1, bz], [hx - dx * 1.0, y1, hz - dz * 1.0], { n: 7, jag: j ? .16 : .05, w: j ? .05 : .13, br: 0, life: .045, owner: own }); });
    c.at(T0, () => {
      screen.addFlash('#ece2ff', .34, .08, { owner: own }); screen.addLines(.5, .22, { r: .32, owner: own }); screen.addLight({ x: c.px(5), z: c.pz(5), y: 1.6, r: 12, color: '#b69aff', a: 1.4, life: .4, owner: own }); [[3.2, 1.25], [6.0, 1.5], [9.5, 1.75]].forEach(([f, r], i) => I.add('ring', { x: c.px(f), y: y + .2, z: c.pz(f), size: r * s, life: .26 + i * .03, ramp: 'thunder', delay: i * .03, owner: own }));
      const A = [c.px(.6), y, c.pz(.6)], Z = [c.px(L), y - .3, c.pz(L)]; B.seg(...A, ...Z, { life: .30, w0: .22 * s, w1: .34 * s, ramp: 'thunder', solid: .9, run: .9, thin: .4, owner: own });
      // 양옆으로 부풀었다 끝에서 만나는 번개 줄기와 붓결: 뒤에서 보면 렌즈처럼 벌어진다
      for (let i = 0; i < 6; i++) { const j = (i % 2 ? 1 : -1) * (.9 + (i >> 1) * .75), M = [c.px(5.5, j * 1.5), gy + .5 + (i >> 1) * .55, c.pz(5.5, j * 1.5)]; B.bolt(A, M, { n: 8, jag: .30, w: .10, br: 1, brLen: .2, life: .34, delay: .02 + i * .02, owner: own }); B.bolt(M, Z, { n: 10, jag: .32, w: .11, br: 1, brLen: .15, life: .34, delay: .05 + i * .02, owner: own }); if (i < 4) k.R.path(A, Z, [c.px(6.5, j * 3.0), gy + 1.2 + (i >> 1) * 1.6, c.pz(6.5, j * 3.0)], { w: .55 * s, id: i % 4 === 2 ? 9 : 5, ramp: i > 1 ? 'ink' : 'violet', life: .5, run: .85, hot: 1, delay: .02 + i * .02, owner: own }); }
      // 창이 지나간 땅은 번개 모양으로 갈라진다
      for (let i = 0; i < 4; i++) D.crack({ x: c.px(2.6 + i * 3.3, (i % 2 ? .4 : -.4)), z: c.pz(2.6 + i * 3.3, (i % 2 ? .4 : -.4)), r: (1.7 + i * .15) * s, rot: R() * TAU, ramp: 'thunder', grow: .08, life: 1.05 - i * .05, out: .5, bright: .9, delay: .02 + i * .03, owner: own }); D.streak({ x: c.px(1.6), z: c.pz(1.6), rot: c.dir, len: L - 1, w: .42 * s, id: 7, ramp: 'thunder', draw: .14, life: .42, out: .7, owner: own });
      for (let i = 0; i < 6; i++) { const f = 1.5 + i * 2.4; for (const j of [-1, 1]) X.add('dust', { x: c.px(f, j * 1.2), y: gy + .4, z: c.pz(f, j * 1.2), vx: c.fz * j * 4 + c.fx * 3, vz: -c.fx * j * 4 + c.fz * 3, vy: .9, size: .9, size1: 2.3, life: .6, delay: f / L * FLY, owner: own }); k.C.sparks(c.px(f), y - .3, c.pz(f), core.low ? 2 : 5, 3, 9, 'thunder', 1, null, f / L * FLY, own, 3); }
    });
    // 창이 지나간 줄 양옆으로 벼락이 번갈아 뒤쫓아 꽂히고, 끝에서 가장 큰 벼락이 떨어진다
    for (let i = 0; i < 6; i++) c.at(.46 + i * .034, () => { const f = 2.0 + i * 2.5, j = (i % 2 ? 1 : -1) * (1.5 + i * .12); strike(k, own, c.px(f, j), c.pz(f, j), { w: .17 + i * .012, r: 1.7, br: 3, big: i % 2 === 0 }); });
    c.at(.70, () => { const x = c.px(13), z = c.pz(13); screen.addFlash('#ece2ff', .30, .07, { owner: own }); strike(k, own, x, z, { w: .34, r: 3.0, br: 4, h: 13, big: true }); D.crack({ x, z, r: 3.6 * s, ramp: 'thunder', grow: .1, life: .9, out: .5, owner: own }); screen.addLight({ x, z, y: 2, r: 11, color: '#c8b0ff', a: 1.4, life: .35, owner: own }); });
    c.hit({ t: T0 + .01, shape: 'line', x: c.x, z: c.z, len: L * s, w: 2.4 * s, power: .7, launch: 6.4, push: 11, element: 'thunder', stun: .7, stop: 80, shake: .7 }); c.hit({ t: .54, shape: 'line', x: c.x, z: c.z, len: L * s, w: 5.0 * s, power: .3, launch: 6.5, push: 3, element: 'thunder', stop: 25, shake: .4 });
  },
};
