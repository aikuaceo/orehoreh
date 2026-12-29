// 백호(서·風): 백호 질주 · 백호 포효 · 범바람. 호랑이의 몸과 줄무늬가 먼저 읽히게 불꽃은 옅게(flame .3)
const TG = { flame: .44, glow: .95 };
export const choseung = {
  meta: { dur: 1.9, wind: .2, range: 10, r: 12, kind: 'line', w: 4, move: { t: .06, dur: .30, dist: 3 } },
  run(M, c) {
    const { D, X, screen, Rb } = M, own = c.uid; M.hits(c, 'choseung');
    // 등 뒤 왼쪽에서 뛰어올라 어깨를 넘고, 앞을 비스듬히 휩쓴 뒤 저 끝에서 다시 뛰어올라 바람으로 흩어진다. S 자로 달려 옆구리와 줄무늬가 보인다
    const F0 = -4.4, F1 = 13.6, T1 = .84, sg = Math.sin(M.turn(c)) > .3 ? -1 : 1, pos = (u) => { const f = F0 + (F1 - F0) * (u < .26 ? u * .92 : .239 + (u - .26) * 1.028), s = u < .26 ? 3.1 - 2.6 * u / .26 : .5 - 3.5 * Math.sin((u - .26) / .74 * Math.PI * 1.12), a = u < .26 ? Math.sin(u / .26 * Math.PI) * 1.9 : u > .84 ? Math.sin((u - .84) / .16 * Math.PI * .5) * 1.5 : 0, x = c.px(f, s * sg), z = c.pz(f, s * sg); return { x, z, y: M.gy(x, z) + a, pitch: u < .26 ? -.42 * Math.cos(u / .26 * Math.PI) : u > .84 ? -.16 : 0, roll: u > .26 && u < .84 ? .16 * sg * Math.cos((u - .26) / .74 * Math.PI * 1.12) : 0 }; };
    c.at(.02, () => { const p = M.spirit('tiger', { ...pos(0), dir: c.dir - .5 * sg, scale: 1.95, clip: 'leap', at: .18, fadeIn: .08, speed: 1.7, ...TG }); M.sfx('roar_tiger', { vol: .85 }); p.path(pos, { dur: T1 }); c.at(.13, () => M.field?.slow?.(.35, .19)); c.at(.23, () => M.play(p, 'run', { speed: 1.55, fade: .07 })); c.at(.70, () => M.play(p, 'leap', { speed: 1.3, fade: .07, at: .16 })); c.at(.80, () => p.end(.46)); });
    screen.addTint('#3f8cf0', .42, 1.15, { up: .12, owner: own }); screen.addLines(.35, .3, { owner: own });
    // 뛰어오른 자리와 어깨를 넘는 바람
    c.at(.03, () => { const q = pos(0); M.thud(c, q.x, q.z, { r: 3.2, n: 6, crack: true }); });
    for (let i = 0; i < 4; i++) { const h = .5 + i * .55, s0 = 2.4 - i * .35; Rb.path([c.px(.2, s0 - .8), M.gy(c.x, c.z) + h, c.pz(.2, s0 - .8)], [c.px(8.5, -2.6 + i * .5), M.gy(c.px(8), c.pz(8)) + h * .8, c.pz(8.5, -2.6 + i * .5)], [c.px(3.2, .8 + i * .3), M.gy(c.x, c.z) + h + 1.5, c.pz(3.2, .8 + i * .3)], { w: .32 - i * .04, id: [9, 5, 1, 10][i], ramp: i % 2 ? 'ink' : 'kick', life: .62, run: .45, hot: i % 2 ? 0 : .7, delay: .10 + i * .035, owner: own }); }
    // 발이 닿는 자리마다: 발톱 골, 흙, 바람 물결
    [.27, .37, .47, .57, .67].forEach((t, i) => c.at(t, () => { const q = pos((t - .02) / T1), sd = i % 2 ? 1 : -1; if (i % 2 === 0) M.claws(c, q.x + Math.cos(c.dir) * sd * .5, q.z - Math.sin(c.dir) * sd * .5, c.dir + sd * .62, { len: 3.2, gap: .46, w: .28, life: 1.6 }); M.thud(c, q.x, q.z, { r: 2.4, n: 5, size: 1.1, crack: i === 2, a: .6 }); M.puff(c, q.x, q.y + .4, q.z, { n: 8, v0: 3, v1: 9, up: 6, ramp: 'kick', size: .11, dir: c.dir, spread: 1.2 }); M.light(c, { x: q.x, z: q.z, r: 7, a: .7, life: .28 }); }));
    c.at(.80, () => { const x = c.px(13), z = c.pz(13); M.puff(c, x, M.gy(x, z) + 2.4, z, { n: 22, v0: 2, v1: 8, up: 6, size: .13, life: .8, grav: 5 }); });
  },
};
export const taebaek = {
  meta: { dur: 1.9, wind: .22, range: 8, r: 9, kind: 'arc' },
  run(M, c) {
    const { D, I, X, SL, screen, rr } = M, own = c.uid; M.hits(c, 'taebaek'); const gy = M.gy(c.x, c.z);
    // 오른쪽 앞에서 땅을 박차고 일어서며, 무인의 앞을 가로질러 옆얼굴을 보이고 울부짖는다. 꼬리는 바깥으로 낮게 뻗어 카메라 앞을 지나지 않는다
    const S = 2.0, dv = M.turn(c), sg = Math.sin(dv) < -.2 ? -1 : 1, H = c.dir + sg * (1.86 - .92 * Math.max(0, Math.abs(dv) / 1.571 - 1)), bk = -.9 * Math.max(0, -Math.cos(dv)), q = (e) => ({ x: c.px(.2 + bk + e * (1.3 + bk), sg * (-5.6 + e * 1.35)), z: c.pz(.2 + bk + e * (1.3 + bk), sg * (-5.6 + e * 1.35)) }); let T = null; const mouth = () => { const w = T?.where?.('mouth'); return w && Number.isFinite(w.x) && w.y > gy + .5 ? w : { x: c.px(2.9, -1.3 * sg), y: gy + 2.6, z: c.pz(2.9, -1.3 * sg) }; };
    c.at(0, () => { const p = T = M.spirit('tiger', { ...q(0), y: gy - 1.6, dir: H - .55 * sg, scale: S, clip: 'roar', at: .24, speed: 1.3, fadeIn: .08, ...TG, glow: 1.0 }); p.path((u) => { const e = 1 - (1 - u) ** 3; return { ...q(e), y: gy - 1.6 * (1 - e), dir: H - .55 * sg * (1 - e), pitch: -.16 * Math.sin(Math.PI * Math.min(1, u * 1.1)) }; }, { dur: .26 }); M.thud(c, c.px(1.2, -4.4 * sg), c.pz(1.2, -4.4 * sg), { r: 4.2, n: 7, size: 1.2, delay: .10 }); c.at(1.22, () => p.end(.46)); });
    c.at(.14, () => M.sfx('roar_tiger', { vol: 1 })); screen.addTint('#3a86f0', .46, 1.35, { up: .14, owner: own }); c.at(.24, () => screen.addLines(.45, .5, { owner: own }));
    // 소리 물결: 입 앞에 맺히는 고리 넷이 커지며 날아가고, 땅에는 부채꼴 여섯 겹이 흙을 밀고 나간다
    for (let i = 0; i < 6; i++) c.at(.20 + i * .07, () => { const m = mouth(), d = c.dir + .30 * sg, sn = Math.sin(d), cs = Math.cos(d); SL.slash({ x: m.x - sn * 1.6, y: gy + .45 + (i % 2) * .65, z: m.z - cs * 1.6, dir: d, arc: (i % 2 ? -1 : 1) * 2.25, radius: 2.6 + i * .85, tilt: (i - 2.5) * .04, width: .20, life: .55, sweep: .03, ramp: i % 2 ? 'wind' : 'kick', style: 'wind', ink: .8, speed: 9, grow: 1.6, owner: own }); if (i < 4) I.add('ring', { x: m.x + sn * (.7 + i * 1.1), y: m.y - .1 - i * .42, z: m.z + cs * (.7 + i * 1.1), size: (1.1 + i * .7) * (1 + 1.1 * Math.max(0, -Math.cos(dv))), life: .34, ramp: i % 2 ? 'wind' : 'kick', ink: 1, grow: 1.7, fwd: .2, owner: own }); if (i % 2 === 0) D.shock({ x: c.px(1), z: c.pz(1), r: 6 + i * 1.2, ramp: i % 4 ? 'ink' : 'kick', life: .5, w: .15, a: .7, owner: own }); });
    c.at(.22, () => { M.light(c, { x: c.px(2), z: c.pz(2), r: 12, a: 1.0, life: .5 }); for (let i = 0; i < 12; i++) { const a = c.dir + (i - 5.5) * .205, f = rr(1.6, 4.4); X.add('dust', { x: c.x + Math.sin(a) * f, y: gy + .35, z: c.z + Math.cos(a) * f, vx: Math.sin(a) * 11, vy: 1, vz: Math.cos(a) * 11, drag: 2.0, size: .9, size1: 2.8, life: .85, delay: (i % 3) * .06, owner: own }); } for (const s of [-1, 1]) M.claws(c, c.px(4.9, s * 2.1), c.pz(4.9, s * 2.1), c.dir + s * .55, { n: 3, len: 4.4, gap: .60, w: .34, life: 1.6 }); D.crack({ x: c.px(2.6), z: c.pz(2.6), r: 3.0, rot: rr(0, 6), ramp: 'stone', life: 1.9, owner: own }); M.kick(.6, Math.sin(c.dir), Math.cos(c.dir)); });
  },
};
export const hoeori = {
  meta: { dur: 3.0, wind: .3, range: 7, r: 6.5, kind: 'circle' },
  run(M, c, o) {
    const { D, X, tornado, screen, Rb, rr } = M, own = c.uid, A0 = M.aim(c, o, 3.5), C0 = M.stage(c, A0, 2.3), gy = M.gy(C0.x, C0.z), END = 2.05; M.hits(c, 'hoeori', { at: A0, cz: 3.5 });
    const a0 = Math.atan2(c.x - C0.x, c.z - C0.z), at = (u) => { const t = u * 1.62, a = a0 + t * 5.4, r = 3.2, x = C0.x + Math.sin(a) * r, z = C0.z + Math.cos(a) * r; return { x, z, y: M.gy(x, z), dir: a + Math.PI / 2, roll: -.26, pitch: 0 }; };
    c.at(.02, () => { const p = M.spirit('tiger', { ...at(0), scale: 1.6, clip: 'circle', fadeIn: .12, speed: 1.35, ...TG }); M.play(p, ['circle', 'run'], { speed: 1.35, fade: 0 }); M.sfx('roar_tiger', { vol: .6, rate: 1.1 }); p.path(at, { dur: 1.62 }); c.at(1.62, () => { const q = at(1); M.play(p, 'leap', { speed: 1.5, fade: .07 }); const x0 = q.x, z0 = q.z, d0 = Math.atan2(C0.x - x0, C0.z - z0); p.path((u) => ({ x: x0 + (C0.x - x0) * Math.min(1, u * 1.2), z: z0 + (C0.z - z0) * Math.min(1, u * 1.2), y: gy + 15 * u * (1 - u) * (u < .5 ? 1 : 1), dir: q.dir + (Math.atan2(Math.sin(d0 - q.dir), Math.cos(d0 - q.dir))) * Math.min(1, u * 2), pitch: u < .5 ? -.55 : .7 * (u - .5) * 2, roll: 0 }), { dur: END - 1.62 }); }); c.at(END, () => { M.play(p, ['land', 'stand'], { fade: .04 }); p.path(() => ({ x: C0.x, z: C0.z, y: gy, pitch: 0, roll: 0, dir: p.group?.rotation?.y || 0 }), { dur: .05 }); }); c.at(END + .5, () => p.end(.4)); });
    tornado?.add?.({ x: C0.x, y: gy, z: C0.z, r0: .9, r1: 2.7, h: 6.4, life: 1.95, ramp: 'kick', delay: .2, owner: own });
    for (let i = 0; i < 5; i++) Rb.helix({ x: C0.x, z: C0.z, y: gy + .1, r0: 1.1 + (i % 3) * .35, r1: 2.7 + (i % 2) * .5, h: 5.4 + i * .3, turn: 4.4, spin: 8, from: i * 1.257, w: .34, id: [9, 5, 10][i % 3], ramp: i % 2 ? 'ink' : 'kick', life: 1.7, draw: .4, out: .35, hot: .4, delay: .15 + i * .07, owner: own });
    // 도는 발자국: 원을 그리는 발톱 골
    for (let i = 0; i < 9; i++) { const t = .16 + i * .17; c.at(t, () => { const q = at((t - .02) / 1.62); if (i % 2 === 0) M.claws(c, q.x, q.z, q.dir + .35, { n: 3, len: 2.4, gap: .42, w: .24, life: 1.5 }); X.add('dust', { x: q.x, y: gy + .3, z: q.z, vx: rr(-1, 1), vy: .8, vz: rr(-1, 1), drag: 2, size: .7, size1: 1.8, life: .7, owner: own }); }); }
    screen.addTint('#3f8cf0', .36, 2.3, { up: .3, owner: own }); D.shock({ x: C0.x, z: C0.z, r: 4.6, ramp: 'kick', life: .6, w: .2, a: .8, delay: .1, owner: own });
    c.at(END, () => { M.thud(c, C0.x, C0.z, { r: 7, n: 12, size: 1.5 }); D.shock({ x: C0.x, z: C0.z, r: 8, ramp: 'kick', life: .5, w: .26, a: 1, delay: .04, owner: own }); for (let i = 0; i < 4; i++) { const a = a0 + i * 1.571 + .4; if (i % 2) M.claws(c, C0.x + Math.sin(a) * 3.2, C0.z + Math.cos(a) * 3.2, a, { n: 3, len: 3.8, gap: .52, w: .32, life: 1.7 }); } M.puff(c, C0.x, gy + .6, C0.z, { n: 30, v0: 4, v1: 12, up: 8, size: .14, life: .8 }); M.light(c, { x: C0.x, z: C0.z, r: 12, a: 1.1, life: .45 }); M.sfx('explosion_small', { vol: .6 }); M.kick(.8); });
  },
};
export const TIGER_SKILLS = { choseung, taebaek, hoeori };
