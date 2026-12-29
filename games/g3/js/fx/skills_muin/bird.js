// 주작(남·火): 불날개 · 불깃 고리 · 주작 강림
export const deulbul = {
  meta: { dur: 1.7, wind: .28, range: 8, r: 9, kind: 'arc' },
  run(M, c, o) {
    const { D, F, X, SL, screen, Rb, rr, CELL } = M, own = c.uid, gy = M.gy(c.x, c.z); M.hits(c, 'deulbul');
    c.at(.0, () => { const g = o?.follow?.actor?.group, ff = Math.cos(M.turn(c)) < 0 ? -.30 : .30, p = M.spirit('bird', { x: c.px(ff), z: c.pz(ff), y: gy + 1.25, dir: c.dir, scale: .98, clip: 'wings', fadeIn: .10, glow: 1.0, flame: .75, ...(g ? { follow: g, off: [ff, 1.25, 0] } : {}) }); M.play(p, ['wings', 'spread', 'flap']); M.sfx('cry_bird', { vol: .7 }); c.at(.92, () => p.set?.({ glow: .62, flame: .30, aura: .25 })); c.at(1.0, () => p.end(.30)); });
    screen.addTint('#ff7a30', .18, 1.1, { up: .12, owner: own });
    for (let i = 0; i < 4; i++) { const r = 3.4 + 1.9 * i; c.at(.28 + i * .13, () => { SL.slash({ x: c.x, y: gy + .9, z: c.z, dir: c.dir, arc: (i % 2 ? -1 : 1) * 1.9, radius: r, tilt: (i % 2 ? -1 : 1) * .10, width: .34, life: .46, sweep: .10, ramp: 'fire', style: 'fire', ink: .6, grow: 1.12, owner: own }); const n = 5 + i; for (let j = 0; j < n; j++) { const a = c.dir + ((j + .5) / n - .5) * 1.7, x = c.x + Math.sin(a) * (r - .7), z = c.z + Math.cos(a) * (r - .7); F.card?.({ x, y: M.gy(x, z), z, w: 1.5, h: rr(1.6, 2.5), life: .85, ramp: 'fire', delay: rr(0, .06), owner: own }); } M.light(c, { x: c.px(r * .8), z: c.pz(r * .8), r: 8, a: 1, life: .4, color: M.COL.bird }); }); }
    c.at(.3, () => M.puff(c, c.px(1), gy + 1, c.pz(1), { n: 26, v0: 4, v1: 12, up: 5, ramp: 'ember', cell: CELL.ember, size: .1, life: .9, grav: 3, dir: c.dir, spread: .9 }));
  },
};
export const bulti = {
  meta: { dur: 4.4, wind: .3, range: 7, r: 3.7, kind: 'around' },
  run(M, c, o) {
    const { D, X, Rb, screen, rr, CELL } = M, own = c.uid, n = 8, W = 6.2, FLY = 3.36; c.follows = true; M.hits(c, 'bulti', { fixed: false });
    M.sfx('cry_bird', { vol: .6 }); screen.addTint('#ff7a30', .10, 3.6, { up: .3, owner: own }); let where = null; c.at(.06, () => { where = M.props.feathers.ring(c, { n, r: 2.5, h: 1.05, len: 1.9, life: FLY - .06, w: W }); });
    // 깃 끝에서 흘러내리는 불과 불티
    c.every(.10, .3, FLY, (i) => { if (!where) return; const t = c.t - .06; for (let q = 0; q < 2; q++) { const j = (i * 3 + q * 4) % n, p = where(j, t), a = Math.atan2(p.x - c.x, p.z - c.z); X.add('fire', { x: p.x, y: p.y + rr(-.1, .3), z: p.z, vx: -Math.cos(a) * 1.5, vz: Math.sin(a) * 1.5, vy: .9, size: .16, size1: .42, life: .30, owner: own }); M.puff(c, p.x, p.y, p.z, { n: 2, v0: .4, v1: 1.6, up: 2, ramp: 'ember', cell: CELL.ember, size: .07, life: .7, grav: 1 }); } });
    c.every(.36, .35, 3.3, () => { D.shock({ x: c.x, z: c.z, r: 3.6, ramp: 'fire', life: .4, w: .16, a: .65, owner: own }); });
    // 마지막에 저마다 적을 찾아 꽂힌다
    for (let j = 0; j < n; j++) c.at(FLY + j * .02, () => { const p = where ? where(j, FLY - .06) : { x: c.x, y: 1, z: c.z }, a = Math.atan2(p.x - c.x, p.z - c.z), g = M.tgt(c, o, j, 6), G = { x: g.x, y: M.gy(g.x, g.z) + .5, z: g.z }, P0 = { x: c.x + Math.sin(a) * 2.5, y: p.y, z: c.z + Math.cos(a) * 2.5 }; M.props.feathers.dart(c, P0, G, { dur: .33, life: .52, len: 1.7 }); Rb.path([P0.x, P0.y, P0.z], [G.x, G.y, G.z], [(P0.x + G.x) / 2, P0.y + 2.2, (P0.z + G.z) / 2], { w: .6, id: 1, ramp: 'fire', life: .5, run: .5, hot: 1, owner: own }); });
    c.at(3.74, () => { for (let j = 0; j < n; j++) { const g = M.tgt(c, o, j, 6), y = M.gy(g.x, g.z); M.k.C.explosion({ x: g.x, y, z: g.z, size: .5, owner: own }); D.shock({ x: g.x, z: g.z, r: 2.4, ramp: 'fire', life: .38, w: .3, a: .9, delay: j * .012, owner: own }); M.puff(c, g.x, y + .5, g.z, { n: 6, v0: 3, v1: 9, up: 7, ramp: 'ember', size: .1 }); } M.light(c, { x: c.px(3), z: c.pz(3), r: 12, a: 1.2, life: .45, color: M.COL.bird }); });
  },
};
export const bonghwa = {
  meta: { dur: 3.2, wind: .62, range: 9, r: 6.2, kind: 'circle' },
  run(M, c, o) {
    const { D, X, F, I, screen, Rb, rr, CELL } = M, own = c.uid, C0 = M.aim(c, o, 5), gy = M.gy(C0.x, C0.z), IMP = .62; M.hits(c, 'bonghwa', { at: C0, cz: 5 });
    // 전장 저편 하늘에서 무인을 마주 보고 날아와 날개를 접고 내리꽂힌다 → 터진 불 속에서 날개를 활짝 편다 → 솟아 사라진다
    const { k: bk, v: vd } = M.stage(c, C0, 1.2), sz = 1 - .32 * Math.min(1, bk / 6), cs = Math.cos(vd), sn = Math.sin(vd), at = (f, q, h) => ({ x: C0.x + sn * f + cs * q, z: C0.z + cs * f - sn * q, y: gy + h }), down = (u) => { const e = u * u * (1.6 - .6 * u); return { ...at(12.5 * (1 - e), 5.0 * (1 - e) * Math.cos(u * 1.4), 1.3 + 2.1 * (1 - e) + .8 * Math.sin(Math.PI * u)), dir: vd + Math.PI + .28 * (1 - u), pitch: -.52 * (1 - u) * (1 - u) + .85 * u * u * u, roll: .40 * (1 - u), scale: 1.40 * sz + (.55 + 1.40 * (1 - sz)) * (1 - u) }; };
    c.at(.02, () => { const p = M.spirit('bird', { ...down(0), clip: 'glide', fadeIn: .05, glow: 1.25, flame: .7 }); p.path(down, { dur: IMP - .02 }); c.at(.40, () => M.play(p, ['dive', 'glide'], { fade: .12, speed: 1.4 })); M.sfx('cry_bird', { vol: .9 });
      c.at(IMP + .02, () => { M.play(p, ['spread', 'rise', 'flap'], { fade: .08, at: .42, speed: 1.0 }); p.path((u) => ({ ...at(.6 - .5 * u + bk * u * (2 - u), 0, 0.7 + 1.25 * (1 - (1 - u) ** 3)), dir: vd + Math.PI - .30, pitch: .30 * (1 - u) * (1 - u) - .10, roll: 0, scale: 1.40 * (sz + (1 - sz) * u) }), { dur: .42 }); }); c.at(IMP + 1.02, () => { M.play(p, ['fly', 'flap'], { fade: .14 }); p.path((u) => ({ ...at(.1 + bk - 3 * u * u, 3.4 * u * u, 1.95 + 9.5 * u * u), dir: vd + Math.PI - .30 - .5 * u, pitch: -.10 - .40 * u, roll: -.35 * u, scale: 1.40 }), { dur: .75 }); }); c.at(IMP + 1.40, () => p.end(.38)); });
    screen.addTint('#c83a10', .26, 1.7, { up: .3, owner: own }); D.shade({ x: C0.x, z: C0.z, r: 7, a: .4, rise: .4, life: .8, out: .3, owner: own });
    c.at(IMP, () => { M.k.C.explosion({ x: C0.x, y: gy, z: C0.z, size: .95, owner: own }); D.shock({ x: C0.x, z: C0.z, r: 7.5, ramp: 'fire', life: .55, w: .4, a: 1, owner: own }); for (let r = 0; r < 2; r++) { const n = r ? 12 : 7; for (let i = 0; i < n; i++) { const a = i / n * M.TAU + r * .3, q = r ? 4.6 : 2.4; F.card?.({ x: C0.x + Math.sin(a) * q, y: gy, z: C0.z + Math.cos(a) * q, w: r ? 1.6 : 1.9, h: r ? rr(1.7, 2.6) : rr(2.8, 3.9), life: r ? .95 : 1.05, ramp: 'fire', delay: r * .05 + rr(0, .05), owner: own }); } } for (let i = 0; i < 3; i++) Rb.helix({ x: C0.x, z: C0.z, y: gy + .1, r0: 1.4, r1: 3.6, h: 6.0, turn: 2.0, spin: 7, from: i * 2.094, w: .42, id: [1, 9, 5][i], ramp: 'fire', life: .7, draw: .14, out: .45, hot: .9, delay: i * .02, owner: own }); M.puff(c, C0.x, gy + 1, C0.z, { n: 34, v0: 3, v1: 12, up: 11, ramp: 'ember', cell: CELL.ember, size: .14, life: 1.3, grav: 5 }); M.light(c, { x: C0.x, z: C0.z, y: 3, r: 16, a: 1.6, life: .7, color: M.COL.bird }); M.sfx('explosion_big', { vol: .6 }); });
    c.every(.35, 1, 2.4, () => { for (let j = 0; j < 7; j++) { const a = rr(0, 6.28), q = rr(.6, 5), x = C0.x + Math.sin(a) * q, z = C0.z + Math.cos(a) * q; F.card?.({ x, y: M.gy(x, z), z, w: 1.2, h: rr(1.1, 1.9), life: .7, ramp: 'fire', delay: rr(0, .2), owner: own }); } });
  },
};
export const BIRD_SKILLS = { deulbul, bulti, bonghwa };
