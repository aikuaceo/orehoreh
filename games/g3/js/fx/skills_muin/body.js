// 신을 부르지 않는 넷: 여덟 발질 · 세 갈래 품밟기 · 복장지르기 · 땅울림
export const bonguk = {
  meta: { dur: 1.4, wind: .12, range: 4, r: 4.2, kind: 'arc', move: { t: 0, dur: .6, dist: 3.5 } },
  run(M, c) {
    const { D, X, SL, K, screen, rr } = M, own = c.uid, gy = M.gy(c.x, c.z); c.follows = true; M.hits(c, 'bonguk', { fixed: false }); K.draw(true, { dur: .95, k: 1.25, min: 2.2 });
    // 발이 닿는 때(동작 flurry): 오른발 넷, 왼발 넷. 마지막은 머리 위로 크게
    const T = [.12, .175, .23, .34, .395, .45, .56, .67], Y = [1.45, .85, 1.75, 1.15, 1.6, .7, 1.75, 2.1];
    T.forEach((t, i) => c.at(t, () => { const last = i === 7, s = i > 2 && i < 6 ? 1 : -1, y = gy + Y[i], x = c.px(1.55 + rr(-.1, .25), s * rr(.1, .8)), z = c.pz(1.55 + rr(-.1, .25), s * rr(.1, .8)); M.sfx('kick_whoosh', { vol: last ? .8 : .42, rate: 1 + i * .03 });
      if (i % 2 === 0 || last) SL.slash({ x: c.x, y: y - .15, z: c.z, dir: c.dir + s * .15, arc: s * (last ? 3.5 : 2.3), radius: last ? 3.5 : 2.25 + (i % 3) * .3, tilt: last ? 1.3 : s * (.25 + .3 * (i % 3)), width: last ? .34 : .20, life: last ? .44 : .24, sweep: .06, ramp: 'kick', style: 'ink', ink: .9, owner: own });
      // 뒤에서 보는 카메라에도 발길이 읽히도록, 몸 앞에 세워 그리는 굵은 붓 획(왼쪽 오른쪽 번갈아, 마지막은 땅에서 머리 위로)
      M.rake(c, { x: c.px(last ? .9 : .6), y: gy + (last ? 2.3 : 1.25 + (i % 3) * .28), z: c.pz(last ? .9 : .6), dir: c.dir, side: s, h: last ? 5.0 : 2.0 + (i % 3) * .5, wd: last ? 3.4 : 3.6, n: 1, w: last ? 1.5 : .78, ramp: i % 3 === 1 ? 'ink' : 'kick', life: last ? .46 : .25, fwd: last ? 1.4 : 1.0, down: last || i % 2 ? -1 : 1 });
      K.punch({ x, y, z, big: last, size: last ? 1.7 : .72, owner: own }); if (last) { M.thud(c, c.px(1.6), c.pz(1.6), { r: 3.8, n: 7 }); M.light(c, { x: c.px(1.5), z: c.pz(1.5), r: 8, a: .9, life: .3 }); for (let j = 0; j < 5; j++) X.add(j % 2 ? 'inkA' : 'inkB', { x, y, z, vx: Math.sin(c.dir + (j - 2) * .5) * 7, vy: rr(1, 5), vz: Math.cos(c.dir + (j - 2) * .5) * 7, size: .5, size1: 1.7, life: .5, owner: own }); } }));
  },
};
export const bunsin = {
  meta: { dur: 2.6, wind: .3, range: 7, r: 6, kind: 'circle' },
  run(M, c, o) {
    const { D, SL, I, K, screen, rr } = M, own = c.uid, C0 = M.aim(c, o, 3.5), gy = M.gy(C0.x, C0.z); M.hits(c, 'bunsin', { at: C0, cz: 3.5 }); screen.addTint('#20203a', .20, 1.9, { up: .2, owner: own });
    for (let i = 0; i < 9; i++) { const a = (i % 3) * 2.094 + .5 + c.dir, x = C0.x + Math.sin(a) * 2.6, z = C0.z + Math.cos(a) * 2.6, t = .42 + .17 * i; c.at(t, () => { SL.slash({ x, y: gy + 1.1, z, dir: a + Math.PI, arc: (i % 2 ? -1 : 1) * 3.2, radius: 2.7, tilt: rr(-.4, .6), width: .42, life: .34, sweep: .08, ramp: i > 5 ? 'kick' : 'lilac', style: 'ink', ink: 1, owner: own }); K.punch({ x: C0.x + Math.sin(a) * .8, y: gy + rr(.8, 1.6), z: C0.z + Math.cos(a) * .8, big: i > 5, owner: own }); M.sfx('kick_whoosh', { vol: .5 }); }); }
    c.at(.12, () => M.props?.shadows?.pum(c, C0, o)); D.mark?.('taegeuk', { x: C0.x, z: C0.z, r: 4.2, ramp: 'ink', life: 2.1, draw: .35, spin: .3, owner: own });
  },
};
export const gwonbeop = {
  meta: { dur: 1.1, wind: .14, range: 3.4, r: 3.6, kind: 'arc', move: { t: .02, dur: .14, dist: 1.1 } },
  run(M, c) {
    const { D, X, SL, K, screen, Rb, rr } = M, own = c.uid, gy = M.gy(c.x, c.z); M.hits(c, 'gwonbeop'); K.draw(true, { dur: .4, k: 1.3 }); M.sfx('kick_whoosh', { vol: .8 });
    // 발바닥으로 밀어 차는 순간, 맞는 자리에 백호의 발바닥이 함께 찍혀 밀고 나간다
    c.at(.12, () => M.props.paw.add({ x: c.px(2.6), y: gy + 2.0, z: c.pz(2.6), dir: c.dir, size: 4.2, life: .78, owner: own }));
    c.at(.14, () => { const x = c.px(1.9), z = c.pz(1.9); D.shock({ x, z, r: 4.2, ramp: 'kick', life: .4, w: .26, a: 1, owner: own });
      for (let i = 0; i < 8; i++) { const a = c.dir + (i - 3.5) * .30, l = rr(4.6, 6.4); Rb.path([x + Math.sin(a) * .8, gy + .5 + (i % 3) * .45, z + Math.cos(a) * .8], [x + Math.sin(a) * l, gy + .8 + (i % 3) * .7, z + Math.cos(a) * l], null, { w: i % 2 ? .30 : .44, id: [1, 9, 5, 10][i % 4], ramp: i % 2 ? 'ink' : 'kick', life: .40, run: .5, hot: i % 2 ? 0 : .8, owner: own }); }
      M.thud(c, x, z, { r: 3.6, n: 6 }); M.claws(c, c.px(3.4), c.pz(3.4), c.dir + .12, { len: 3.2, gap: .5, w: .36, life: 2 }); M.light(c, { x, z, r: 8, a: 1, life: .3 }); M.sfx('kick_hit', { vol: .9 }); M.sfx('roar_tiger', { vol: .45, rate: 1.25 }); M.kick(.55, Math.sin(c.dir), Math.cos(c.dir)); });
  },
};
export const ttangullim = {
  meta: { dur: 1.9, wind: .36, range: 4.5, r: 7.5, kind: 'around' },
  run(M, c) {
    const { D, X, solids, screen, rr, CELL } = M, own = c.uid, x = c.px(.8), z = c.pz(.8), gy = M.gy(x, z); M.hits(c, 'ttangullim');
    c.at(.36, () => { M.thud(c, x, z, { r: 5, n: 12, size: 1.4 }); M.sfx('thud_turtle', { vol: 1 }); if (M.ice) M.ice.wave({ x, z, dir: c.dir, r: 7.4, h: .66, speed: 15, start: 1.0, hold: .16 }); else M.props?.hexwave?.add({ x, z, r: 7.6, life: 1.7, ramp: 'ice', owner: own }); M.light(c, { x, z, r: 11, a: 1.1, life: .4, color: '#ffd9a0' }); });
    for (let i = 0; i < 3; i++) c.at(.36 + .12 * i, () => { const r = 2.9 + 2.3 * i, n = 6 + i * 6; D.shock({ x, z, r: r + .5, ramp: i ? 'dust' : 'earth', life: .4, w: .4, a: 1, owner: own }); for (let j = 0; j < n; j++) { const a = j / n * M.TAU + (i % 2) * .26, q = r - 1.0, px = x + Math.sin(a) * q, pz = z + Math.cos(a) * q; if (M.ice) { if (j % 3 === 0) M.puff(c, px, gy + .3, pz, { n: 3, v0: 1, v1: 4, up: 6, ramp: 'ice', cell: CELL.shard, size: .15, life: .6 }); } else if (M.props?.hex) M.props.hex.plate({ x: px, z: pz, r: .55 + .05 * i, h: rr(.35, .8), lean: .22, dir: a, life: .8, stone: 1, owner: own }); else solids.rock({ x: px, y: gy + .1, z: pz, vx: Math.sin(a) * 2, vy: rr(5, 8), vz: Math.cos(a) * 2, size: rr(.25, .5), life: 1, owner: own }); } });
  },
};
export const BODY_SKILLS = { bonguk, bunsin, gwonbeop, ttangullim };
