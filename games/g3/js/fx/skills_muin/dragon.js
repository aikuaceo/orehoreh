// 청룡(동·雷): 청룡 벼락 · 용틀임. 용의 몸(비늘)이 먼저, 빛줄기는 그다음. 번개는 M.bolt(꺾이고 갈라짐)
export const byeorak = {
  meta: { dur: 1.8, wind: .26, range: 13, r: 16, kind: 'line', w: 3 },
  run(M, c) {
    const { D, X, screen, Rb, rr } = M, own = c.uid, L = 16, gy = M.gy(c.x, c.z); M.hits(c, 'byeorak');
    const vd = M.view(c), dv = M.turn(c); // 앞은 치는 쪽으로 꿰뚫고, 되도는 굽이는 보는 쪽 저편에서 돈다
    // 차는 발끝에서 작게 흘러나온 용이 순식간에 자라며 S 자로 열여섯 걸음을 꿰뚫고, 저 끝에서 하늘로 솟아 되돌아보며 흩어진다
    const PT = [[1.0, .3, -2.2], [1.1, .1, .5], [2.6, -1.6, 1.8], [5.0, -3.4, 2.0], [7.6, -1.2, 1.9], [9.8, 2.4, 2.0], [12.2, 3.4, 2.5], [14.8, 1.2, 3.6], [15.6, -2.4, 4.6], [13.8, -5.6, 5.2], [10.8, -6.2, 5.0], [8.6, -3.6, 4.7], [8.6, .8, 5.0], [10.6, 4.6, 5.6], [14, 6.6, 7.4], [18, 5, 12]].map(([f, s2, h], i) => { const a = vd + dv * (1 - Math.min(1, Math.max(0, (i - 2) / 5))), k2 = 1 - .275 * (1 - Math.cos(a - vd)), sn = Math.sin(a), cs = Math.cos(a), sg = dv > .3 ? -1 : 1; return { x: c.x + sn * f * k2 + cs * s2 * sg, y: gy + h, z: c.z + cs * f * k2 - sn * s2 * sg }; });
    c.at(.09, () => { const p = M.spirit('dragon', { ...PT[0], dir: c.dir, scale: 1.40, fadeIn: .02, glow: 1.1, flame: .28, head: 1.25 }), K1 = p.D?.K; if (K1) { p.D.K = K1 * .30; c.during(.09, .30, (u) => { p.D.K = K1 * (.30 + .70 * u * (2 - u)); }); } if (p.fly) p.fly(PT, { dur: 1.30, emerge: true, ease: (x) => x < .27 ? x / .27 * .37 : .37 + .63 * (1 - Math.pow(1 - (x - .27) / .73, 1.5)) }); else { M.play(p, ['flight', 'fly', 'run'], { speed: 1.6 }); p.path((u) => ({ x: c.px(-1.5 + u * 24), z: c.pz(-1.5 + u * 24), y: gy + 1.5 }), { dur: .62 }); } p.lightning?.(1); M.sfx('roar_dragon', { vol: .9 }); c.at(.84, () => p.roar?.()); c.at(1.26, () => p.end(.46)); });
    // 발끝의 터짐
    c.at(.14, () => { M.K.punch({ x: c.px(1.1), y: gy + 1.4, z: c.pz(1.1), big: true, size: 1.7, ramp: 'dragon', owner: own }); D.shock({ x: c.x, z: c.z, r: 2.6, ramp: 'dragon', life: .3, w: .34, a: 1, owner: own }); M.thud(c, c.x, c.z, { r: 2.6, n: 5, crack: false }); });
    screen.addTint('#10b0a0', .44, 1.35, { up: .12, owner: own });
    // 지나간 길: 먹으로 갈라진 골, 벼락 일곱 줄기
    c.at(.20, () => { D.streak({ x: c.px(L / 2 + .5), z: c.pz(L / 2 + .5), rot: c.dir, len: L + 1, w: 2.4, id: 7, ramp: 'ink', draw: .16, life: 2.0, out: .5, owner: own }); D.streak({ x: c.px(L / 2 + .5), z: c.pz(L / 2 + .5), rot: c.dir, len: L, w: .75, id: 4, ramp: 'dragon', draw: .14, life: .9, out: .5, owner: own }); for (let i = 0; i < 2; i++) D.crack({ x: c.px(4.4 + i * 6.2), z: c.pz(4.4 + i * 6.2), r: 2.3, rot: rr(0, 6), ramp: 'dragon', life: 1.2, delay: .05 + i * .07, owner: own }); });
    for (let i = 0; i < 6; i++) { const f = 2.4 + i * 2.55, s = (i % 2 ? 1 : -1) * rr(1.0, 2.0); c.at(.22 + i * .042, () => { const x = c.px(f, s), z = c.pz(f, s), y = M.gy(x, z); M.bolt(c, [x + rr(-1.6, 1.6), y + rr(7.5, 9.5), z + rr(-1.6, 1.6)], [x, y + .05, z], { w: .42, n: 9, jag: 1.25, br: 2, shapes: 3, ramp: i % 3 === 2 ? 'thunder' : 'dragon' }); M.puff(c, x, y + .2, z, { n: 8, v0: 2, v1: 8, up: 7, ramp: 'gold', size: .11 }); if (i % 2) D.shock({ x, z, r: 1.9, ramp: 'dragon', life: .3, w: .3, a: .7, owner: own }); D.glow({ x, z, r: 2.0, a: .55, ramp: 'dragon', life: .32, owner: own }); }); }
    c.at(.26, () => M.light(c, { x: c.px(4), z: c.pz(4), r: 13, a: 1.1, life: .4, color: '#9ffce4' })); c.at(.42, () => M.light(c, { x: c.px(12), z: c.pz(12), r: 13, a: 1.1, life: .4, color: '#9ffce4' }));
    // 땅을 기는 남은 번개
    c.at(.54, () => { for (let i = 0; i < 4; i++) { const f = i * 3.8 + 1.4, x = c.px(f, rr(-.6, .6)), z = c.pz(f, rr(-.6, .6)), x1 = c.px(f + 3.2, rr(-1.8, 1.8)), z1 = c.pz(f + 3.2, rr(-1.8, 1.8)); M.bolt(c, [x, M.gy(x, z) + .25, z], [x1, M.gy(x1, z1) + rr(.2, 1.2), z1], { w: .15, n: 7, jag: .55, br: 1, brLen: 1.2, shapes: 4, step: .07, delay: i * .03 }); } });
  },
};
export const cheondung = {
  meta: { dur: 2.4, wind: .36, range: 7.5, r: 7.6, kind: 'around', move: null },
  run(M, c) {
    const { D, X, screen, Rb, rr } = M, own = c.uid, gy = M.gy(c.x, c.z); M.hits(c, 'cheondung');
    c.at(.02, () => { const vd = M.view(c), p = M.spirit('dragon', { x: c.x - Math.sin(vd) * 2.4, y: gy + .8, z: c.z - Math.cos(vd) * 2.4, dir: vd, scale: 1.18, fadeIn: .16, glow: .75, flame: .16, head: 1.24 }); if (p.coil) p.coil({ x: c.x, y: gy, z: c.z }, { r: 2.45, h: 4.6, turns: .9, dur: 2.0, dir: vd + 2.2 } /* 번쩍임 안전: 밝은 몸이 1.4초에 거의 두 바퀴를 돌아 화면의 열에 넷이 초당 세 번 넘게 밝아졌다 어두워졌다. 느리고 묵직하게 */), M.camera && p.lookAt?.({ x: M.camera.position.x, y: M.camera.position.y - 1.6, z: M.camera.position.z }); else { M.play(p, ['coil', 'flight', 'fly'], { speed: 1.1 }); p.path((u) => { const a = c.dir + 3.1 + u * 16, r = 2.2; return { x: c.x + Math.sin(a) * r, z: c.z + Math.cos(a) * r, y: gy + .7 + u * 4 + Math.max(0, u - .8) * 40 }; }, { dur: 1.55 }); } p.lightning?.(.30); M.sfx('roar_dragon', { vol: .8 }); c.at(1.66, () => p.end(.5)); });
    screen.addTint('#0fa0a8', .46, 1.9, { up: .2, owner: own }); D.shade({ x: c.x, z: c.z, r: 9, a: .38, rise: .3, life: 1.8, out: .4, owner: own });
    for (let i = 0; i < 10; i++) { const a = i / 10 * M.TAU; X.add('dust', { x: c.x + Math.sin(a) * 2.2, y: gy + .3, z: c.z + Math.cos(a) * 2.2, vx: Math.cos(a) * 5, vy: 1.2, vz: -Math.sin(a) * 5, drag: 2, size: .8, size1: 1.9, life: .8, delay: .1 + i * .05, owner: own }); }
    for (let i = 0; i < 3; i++) { const r = 3.4 + 2.1 * i, t = .36 + .3 * i; c.at(t, () => {
      D.shock({ x: c.x, z: c.z, r: r + .6, ramp: 'dragon', life: .5, w: .30, a: 1, owner: own }); D.shock({ x: c.x, z: c.z, r: r + .2, ramp: 'ink', life: .62, w: .20, a: .9, owner: own }); const n = 3 + i * 2, a0 = rr(0, 6);
      for (let j = 0; j < n; j++) { const a = a0 + j / n * M.TAU, q = r * .84, x = c.x + Math.sin(a) * q, z = c.z + Math.cos(a) * q, y = M.gy(x, z); M.bolt(c, [x + Math.sin(a) * 1.4 + rr(-1, 1), y + rr(7, 9), z + Math.cos(a) * 1.4 + rr(-1, 1)], [x, y + .05, z], { w: .32 + .06 * i, n: 9, jag: 1.15, br: 1 + (i > 1), shapes: 1, tail: .20, bright: .8, ramp: j % 3 === 1 ? 'thunder' : 'dragon', delay: j * .012 }); if (j % 3 === 0) D.shock({ x, z, r: 1.7, ramp: 'dragon', life: .28, w: .3, a: .7, delay: j * .012, owner: own }); M.puff(c, x, y + .2, z, { n: 5, v0: 2, v1: 6, up: 6, ramp: 'gold', size: .1 }); if (i === 2) D.scorch?.({ x, z, r: 1.0, life: 1.6, owner: own }); }
      M.light(c, { x: c.x, z: c.z, r: r * 2, a: .66 + .12 * i, life: .52, color: '#a8ffe8' }); M.sfx('thunder_burst', { vol: .35 + i * .12, rate: 1 + i * .06 }); if (i === 2) { M.thud(c, c.x, c.z, { r: 6, n: 10, size: 1.2 }); M.kick(.7); } }); }
  },
};
export const DRAGON_SKILLS = { byeorak, cheondung };
