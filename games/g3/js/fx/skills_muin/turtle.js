// 현무(북·水): 뱀길 · 거북 등 · 북두 얼음비. 거북의 y 는 언제나 땅 높이(솟고 가라앉는 것은 동작이 한다)
const TU = { flame: .32, glow: 1 };
export const nunbora = {
  meta: { dur: 1.7, wind: .08, range: 10, r: 2, kind: 'line', w: 3.6, move: { t: .08, dur: .30, dist: 9 } },
  run(M, c) {
    const { D, X, solids, screen, Rb, rr, CELL } = M, own = c.uid; M.hits(c, 'nunbora');
    // 뱀이 앞서 땅을 스치며 S 자로 달린다. 무인은 그 길을 타고 미끄러진다. 지나간 길이 얼어붙는다
    const pos = (u) => { const f = -1.0 + u * 16.5, s = Math.sin(u * 9.2 + .4) * 1.7 * (1 - u * .25), x = c.px(f, s), z = c.pz(f, s); return { x, z, y: M.gy(x, z) }; };
    c.at(0, () => { const p = M.spirit('turtle', { ...pos(0), dir: c.dir, scale: 2.15, clip: 'snake', fadeIn: .03, ...TU }); p.path(pos, { dur: .50 }); c.at(.92, () => p.end(.42)); });
    screen.addTint('#2f5cf0', .38, 1.2, { up: .10, owner: own }); M.sfx('ice_burst', { vol: .5, rate: 1.2 });
    for (let i = 0; i < 12; i++) { const u = (i + .5) / 12, q = pos(u), q2 = pos(Math.min(1, u + .04)), t = .07 + u * .50, a = Math.atan2(q2.x - q.x, q2.z - q.z); c.at(t, () => { D.streak({ x: q.x, z: q.z, rot: a, len: 2.6, w: 1.5, id: 7, ramp: 'ice', draw: .08, life: 1.7, out: .4, owner: own }); D.frost({ x: q.x, z: q.z, r: 1.7, rot: rr(0, 6), ramp: 'ice', grow: .14, life: 1.6, out: .3, owner: own }); if (i % 2) for (const s of [-1, 1]) solids.ice({ x: q.x + Math.cos(a) * s * 1.2, z: q.z - Math.sin(a) * s * 1.2, dir: a + s * 1.3, lean: .62, h: rr(.9, 1.8), w: .26, rise: .09, life: .80, owner: own }); M.puff(c, q.x, q.y + .3, q.z, { n: 5, v0: 1, v1: 4, up: 4, ramp: 'ice', cell: CELL.flake, size: .13, life: .8, grav: 2 }); }); }
    c.at(.62, () => { for (let i = 0; i < 6; i++) { const q = pos((i + .5) / 6); D.shock({ x: q.x, z: q.z, r: 2.1, ramp: 'ice', life: .3, w: .26, a: .8, delay: i * .02, owner: own }); M.puff(c, q.x, q.y + .5, q.z, { n: 9, v0: 2, v1: 6, up: 8, ramp: 'ice', cell: CELL.shard, size: .17, life: .7, delay: i * .02 }); } M.light(c, { x: c.px(6), z: c.pz(6), r: 11, a: .9, life: .35, color: M.COL.turtle }); });
  },
};
export const sohan = {
  meta: { dur: 2.4, wind: .34, range: 10, r: 11, kind: 'line', w: 3.8 },
  run(M, c) {
    const { D, X, screen, rr, CELL } = M, own = c.uid; M.hits(c, 'sohan'); screen.addTint('#2350e8', .44, 2.0, { up: .25, owner: own });
    c.at(.30, () => { M.thud(c, c.px(.8), c.pz(.8), { r: 3, n: 6 }); M.sfx('thud_turtle', { vol: .8 }); });
    // 육각 등껍질이 한 줄로 솟아오르며 달려 나간다
    c.at(.30, () => M.ice?.row({ x: c.x, z: c.z, dir: c.dir, start: 1.5, len: 11.2, w: 1.95, h: .95, dur: .46, hold: .60 }));
    for (let i = 0; i < 5; i++) { const f = 2 + 1.95 * i, t = .34 + i * .085; c.at(t, () => { const x = c.px(f), z = c.pz(f); if (!M.ice) M.props.hex.burst(c, x, z, { r: 2.1 + i * .08, dir: c.dir, h: .60 + i * .10, life: 1.2 - i * .06 }); D.frost({ x, z, r: 2.6, rot: rr(0, 6), ramp: 'ice', grow: .16, life: 1.5, out: .3, owner: own }); D.shock({ x, z, r: 2.6, ramp: 'ice', life: .34, w: .26, a: .9, owner: own }); M.puff(c, x, M.gy(x, z) + .4, z, { n: 9, v0: 1, v1: 5, up: 8, ramp: 'ice', cell: CELL.shard, size: .16, life: .7 }); }); }
    // 끝에서 현무가 땅을 뚫고 솟아 무인 쪽을 보며 운다
    const nr = Math.max(0, -Math.cos(M.turn(c))), E = Math.max(3.2, M.reach(c, 10.6, 3.4) - 1.0 * nr), S1 = 1.54 - .10 * nr, sh = 2.7 * nr, vd = M.view(c), D0 = c.dir + .5, DD = M.wrap(vd + Math.PI - .55 - D0), ex = c.px(E, sh), ez = c.pz(E, sh), gy = M.gy(ex, ez), way = (f, s = 0) => { const x = c.px(f, s), z = c.pz(f, s); return { x, z, y: M.gy(x, z) }; }; let T = null;
    c.at(.03, () => { const p = T = M.spirit('turtle', { ...way(3.0), dir: c.dir + .5, scale: 1.55, clip: 'back', speed: 1.25, fadeIn: .03, ...TU }); p.pulse?.(1); M.thud(c, c.px(3), c.pz(3), { r: 3.8, n: 7 }); M.sfx('thud_turtle', { vol: .7 }); });
    c.at(.29, () => { if (!T) return; M.play(T, 'spin', { fade: .06, speed: 1.15 }); T.path((u) => ({ ...way(3.0 + (E - 3.0) * u * (.55 + .45 * u), sh * u), dir: c.dir + .5, scale: 1.55 + (S1 - 1.55) * u }), { dur: .45 }); });
    c.at(.74, () => { const p = T; if (!p) return; M.play(p, 'rise', { fade: .10, at: .40, speed: 1.05 }); p.path((u) => ({ x: ex, z: ez, y: gy + 1.0 * Math.sin(Math.PI * Math.min(1, u * 1.25)) * (1 - u), dir: D0 + DD * u * (2 - u), scale: S1 + .1 * u }), { dur: .26 }); p.pulse?.(1); M.sfx('thud_turtle', { vol: 1 }); M.thud(c, ex, ez, { r: 5.4, n: 10, size: 1.4 }); M.props.hexwave.add({ x: ex, z: ez, r: 6.2, life: 1.4, ramp: 'ice', cell: .8, owner: own }); M.light(c, { x: ex, z: ez, r: 11, a: 1, life: .5, color: M.COL.turtle }); M.kick(.6); c.at(1.86, () => p.end(.45)); });
  },
};
export const godeureum = {
  meta: { dur: 2.7, wind: .5, range: 9, r: 6.5, kind: 'circle' },
  run(M, c, o) {
    const { D, I, X, solids, screen, B, rr, CELL } = M, own = c.uid, C0 = M.aim(c, o, 5), gy = M.gy(C0.x, C0.z), FIN = 1.75; M.hits(c, 'godeureum', { at: C0, cz: 5 });
    // 북두칠성이 켜지고 일곱 별에서 얼음이 떨어진다. 밑에서는 현무가 솟아, 마지막에 앞발로 내리찍는다
    screen.addTint('#1c36c8', .50, 2.5, { up: .3, owner: own }); D.shade({ x: C0.x, z: C0.z, r: 9, a: .34, rise: .3, life: 2.4, out: .4, owner: own }); const G = M.stage(c, C0, 3.3), vd = G.v, DP = { x: G.x + Math.sin(vd) * 6.5 + Math.cos(vd) * 3.4, y: gy + 5.3, z: G.z + Math.cos(vd) * 6.5 - Math.sin(vd) * 3.4 }, PT = Array.from({ length: 9 }, (_, i) => { const a = i * 2.4, q = 1.6 + i * .50, s = Math.sin(c.dir), k2 = Math.cos(c.dir), dx = Math.sin(a) * q, dz = Math.cos(a) * q; return { x: C0.x + k2 * dx + s * dz, z: C0.z - s * dx + k2 * dz, t: .5 + i * .12 }; });
    c.at(.04, () => { const d = M.ice?.dipper({ ...DP, dir: vd, size: 9.4, draw: .42, life: 2.35 }); if (d) d.rain(PT.map((q, i) => ({ ...q, t: q.t - .21, h: 2.7 + (i % 3) * .35, w: .36, hold: .95 })), { dur: .17 }); else I.add('dipper', { ...DP, size: 3.0, life: 2.3, ramp: 'ice', owner: own }); });
    c.at(.06, () => { const p = M.spirit('turtle', { x: G.x, z: G.z, y: gy - 3, dir: vd + Math.PI - .60, scale: 1.52, clip: 'rise', at: .42, speed: 1.0, fadeIn: .03, ...TU }); p.path?.((u) => ({ x: G.x, z: G.z, y: gy - 3.0 * (1 - u) ** 3 + .35 * Math.sin(Math.PI * u), dir: vd + Math.PI - .60, pitch: -.22 * (1 - u) }), { dur: .30 }); p.pulse?.(1); M.thud(c, G.x, G.z, { r: 4.6, n: 8, size: 1.2 }); c.at(FIN - .50, () => M.play(p, 'stomp', { fade: .10 })); c.at(FIN, () => p.pulse?.(1)); c.at(2.34, () => p.end(.42)); });
    for (let i = 0; i < 9; i++) { const { x, z, t } = PT[i]; c.at(t - .16, () => { if (!M.ice) B.seg(x + .9, gy + 8.5, z, x, gy + .3, z, { life: .2, w0: .42, w1: .14, ramp: 'ice', run: 1.8, bright: 1.1, solid: .7, owner: own }); }); c.at(t, () => { if (!M.ice) for (let j = 0; j < 3; j++) { const b = j * 2.1 + i; solids.ice({ x: x + Math.sin(b) * .45 * (j > 0), z: z + Math.cos(b) * .45 * (j > 0), dir: b, lean: j ? .42 : .08, h: j ? rr(1.0, 1.5) : rr(2.3, 3.1), w: j ? .24 : .40, rise: .05, life: 1.05, owner: own }); } D.frost({ x, z, r: 2.3, rot: rr(0, 6), ramp: 'ice', grow: .12, life: 1.5, out: .3, owner: own }); D.shock({ x, z, r: 2.3, ramp: 'ice', life: .3, w: .26, a: .9, owner: own }); M.puff(c, x, gy + .4, z, { n: 8, v0: 2, v1: 6, up: 6, ramp: 'ice', cell: CELL.shard, size: .16, life: .6 }); }); }
    c.at(FIN, () => { M.thud(c, C0.x, C0.z, { r: 7, n: 10, size: 1.4 }); if (M.ice) M.ice.wave({ x: C0.x, z: C0.z, dir: c.dir, r: 7.4, h: .72, speed: 15, start: 2.6, hold: .16 }); else M.props.hexwave.add({ x: C0.x, z: C0.z, r: 8, life: 1.3, ramp: 'ice', cell: .9, owner: own }); D.shock({ x: C0.x, z: C0.z, r: 7.6, ramp: 'ice', life: .5, w: .3, a: 1, owner: own }); if (!M.ice) for (let i = 0; i < 10; i++) { const a = i / 10 * M.TAU, r = 3.6 + (i % 2) * .7; M.props.hex.plate({ x: C0.x + Math.sin(a) * r, z: C0.z + Math.cos(a) * r, dir: a, lean: .5, h: .5 + (i % 2) * .4, r: .62, life: .9, delay: rr(0, .06), owner: own }); } M.puff(c, C0.x, gy + .6, C0.z, { n: 30, v0: 3, v1: 10, up: 9, ramp: 'ice', cell: CELL.shard, size: .2, life: .9 }); M.light(c, { x: C0.x, z: C0.z, r: 13, a: 1.1, life: .5, color: M.COL.turtle }); M.sfx('thud_turtle', { vol: 1 }); M.kick(.9); });
  },
};
export const TURTLE_SKILLS = { nunbora, sohan, godeureum };
