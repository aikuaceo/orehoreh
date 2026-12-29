// 화(火): 봉화검 · 불티 고리 · 들불
const TAU = Math.PI * 2;
export const bonghwa = {
  meta: { name: '봉화검', element: 'fire', clip: 'cast_sky', dur: 3.7, wind: .62, range: 9, r: 6.4, kind: 'area' },
  run(k, c, o) {
    const { P, D, F, X, I, S, B, screen, solids, swords, core, camera, CELL } = k, own = c.uid, R = core.rnd, rr = (a, b) => a + (b - a) * R(), s = c.scale, IMP = .62;
    const x = o.target?.x ?? c.px(4), z = o.target?.z ?? c.pz(4), v = new k.THREE.Vector3(); camera.getWorldDirection(v); const a0 = Math.atan2(v.x, v.z);
    // 예비: 지평선에 봉화 다섯(봉수 5거)이 왼쪽부터 차례로 켜지고, 땅에는 불 고리 두 획이 조여 든다
    for (let i = 0; i < 5; i++) { const a = a0 - (i - 2) * .20, d = 27 + (i % 2) * 2.5, bx = camera.position.x + Math.sin(a) * d, bz = camera.position.z + Math.cos(a) * d, t = i * .075; F.card({ x: bx, z: bz, w: 3.4, h: 6.2, life: 3.2, delay: t, owner: own }); I.add('star', { x: bx, y: core.heightAt(bx, bz) + 2.4, z: bz, size: 2.6, life: .2, ramp: 'steel', delay: t, owner: own }); const by = core.heightAt(bx, bz); for (let j = 0; j < 2; j++) k.R.path([bx, by + 3.0, bz], [bx + 2.2 + j * 1.6, by + 14 - j * 3, bz], [bx - 1.6 + j * .8, by + 8, bz], { w: 2.5 - j * .7, id: j ? 1 : 3, ramp: 'smoke', a: j ? .5 : .62, wave: .8, draw: .55, out: .55, life: 2.9, seed: .1 + i * .19 + j * .4, delay: t + .10 + j * .08, owner: own }); }
    D.shade({ x, z, r: 9.5 * s, a: .62, rise: .5, life: 3.5, out: .35, owner: own }); D.ring({ x, z, r: 5.4 * s, ramp: 'fire', w: .06, r0: .9, draw: .40, life: .85, out: .3, owner: own }); D.ring({ x, z, r: 3.1 * s, ramp: 'fire', w: .05, r0: 1.3, draw: .34, life: .74, out: .3, delay: .10, owner: own }); D.glow({ x, z, r: 4.6 * s, ramp: 'lava', a: .5, at: .8, life: .85, out: .1, owner: own });
    screen.addTint('#ff4a1a', .5, 2.7, { up: .45, owner: own });
    // 떨어지는 칼 — 박힌 뒤 고리부터 불티로 풀린다
    const L = 8.7 * s, sink = 2.05 * s, H = 21; c.during(.32, 3.55, (u, dt, t) => {
      const f = Math.min(1, t / (IMP - .32)), a = t - (IMP - .32), y = f < 1 ? H * (1 - f * f) - sink * f : -sink, fade = Math.max(0, (t + .32 - 2.7) / .8), wob = a > 0 ? Math.exp(-a * 8) * Math.sin(a * 55) * .035 : 0;
      swords.big.set({ x, y: core.heightAt(x, z) + y, z, yaw: a0 + Math.PI + .30 + (1 - f) * .5, tilt: -.02 + wob * .4, roll: .055 + wob, len: L, fat: 1.18, heat: f < 1 ? 1.5 : 1.0 + .9 * Math.exp(-a * 2.2) + .10 * Math.sin(t * 5), hot: f < 1 ? .55 : .75 * Math.exp(-a * 5.5), fade });
      if (fade > 0 && fade < 1) for (let i = 0; i < 4; i++) { const h = Math.max(.3, (1 - fade) * (L - sink)); P.emit({ x: x + rr(-.6, .6), y: core.heightAt(x, z) + h + rr(-.7, .5), z: z + rr(-.4, .4), vx: rr(-1, 1.6), vy: rr(1, 3.6), vz: rr(-1, 1), drag: .8, life: rr(.7, 1.4), size: rr(.08, .2), size1: .03, cell: CELL.ember, ramp: 'ember', bright: 1.2, solid: .7, er1: .8, turb: .5, owner: own }); }
    }, () => swords.big.hide());
    // 칼이 지나온 하늘 길
    for (const q of [-.45, 0, .4]) B.seg(x + q, H, z, x + q * .6, .6, z, { life: .42, w0: q ? .25 : .8, w1: q ? .1 : .35, ramp: 'fire', bright: 1, solid: .5, thin: .9, delay: IMP - .16, owner: own });
    c.at(IMP, () => {
      const gy = core.heightAt(x, z); screen.addFlash('#ffdcae', .5, .09, { owner: own }); screen.addLines(.6, .2, { r: .34, owner: own }); screen.addLight({ x, z, y: 2, r: 13 * s, color: '#ff5a1e', a: 1.35, life: 2.5, flicker: .25, owner: own });
      D.crack({ x, z, r: 8.4 * s, rot: R() * TAU, life: 2.95, grow: .3, out: .25, bright: 1.05, owner: own }); D.glow({ x, z, r: 6.5 * s, ramp: 'lava', a: .35, at: .55, life: 2.4, out: .7, owner: own }); D.shock({ x, z, r: 10.5 * s, ramp: 'fire', life: .5, w: .22, owner: own });
      I.add('star', { x, y: gy + 1.0, z, size: 3 * s, life: .12, ramp: 'fire', fwd: 2.2, owner: own });
      F.ring({ x, z, r0: 1.3, r1: 7.6 * s, h: 2.5 * s, life: .95, out: .35, owner: own }); F.ring({ x, z, r0: .7, r1: 3.4 * s, h: 1.7 * s, life: 1.5, delay: .06, out: .2, owner: own });
      for (let i = 0; i < 5; i++) { const a = i / 5 * TAU + .3; X.add('fire', { x: x + Math.sin(a) * 1.3, y: gy + 1, z: z + Math.cos(a) * 1.3, vx: Math.sin(a) * 5, vy: 3, vz: Math.cos(a) * 5, size: 1.6 * s, size1: 3 * s, life: .6, owner: own }); X.add('dust', { x: x + Math.sin(a + .6) * 2.5, y: gy + .6, z: z + Math.cos(a + .6) * 2.5, vx: Math.sin(a + .6) * 5, vy: 1.8, vz: Math.cos(a + .6) * 5, size: 1.8, size1: 4, life: 1.2, ramp: 'smoke', delay: .08, owner: own }); }
      for (let i = 0; i < 24; i++) { const a = R() * TAU, q = rr(3, 9); solids.rock({ x: x + Math.sin(a) * .8, y: gy + .1, z: z + Math.cos(a) * .8, vx: Math.sin(a) * q, vz: Math.cos(a) * q, vy: rr(6, 14), size: rr(.18, .62) * s, heat: 1, life: rr(1.2, 1.9), owner: own }); }
      for (let i = 0; i < 9; i++) { const a = i / 9 * TAU + R() * .4, q = rr(1.0, 1.7) * s; solids.rock({ x: x + Math.sin(a) * q, z: z + Math.cos(a) * q, y: gy, vx: Math.sin(a) * .2, vz: Math.cos(a) * .2, vy: 1.6, size: rr(.8, 1.3) * s, sy: 1.5, life: 2.7, heat: 1, owner: own }); }
      k.C.sparks(x, gy + .6, z, core.low ? 18 : 40, 5, 16, 'ember', 1.8, null, 0, own, 6);
      // 고리에 맨 붉은 비단 끈 셋이 바람에 날린다
      const q = swords.big.point(.985), rx = Math.cos(a0), rz = -Math.sin(a0); for (let i = 0; i < 3; i++) { const sd = i === 1 ? -1 : 1, l = 3.6 - i * .5; k.R.path(q, [q[0] + rx * sd * l, q[1] - .5 - i * .9, q[2] + rz * sd * l], [q[0] + rx * sd * l * .45, q[1] + .45 - i * .5, q[2] + rz * sd * l * .45], { w: .52 - i * .08, id: 9, ramp: 'silk', wave: .55, draw: .10, out: .80, life: 1.95, twist: .55, seed: .3 * i + .1, owner: own }); }
    });
    // 여운: 땅에서 솟는 불길과 불티
    c.every(.085, IMP + .16, 2.55, (i) => { const a = R() * TAU, q = (.18 + .82 * Math.sqrt(R())) * 6.2 * s; F.card({ x: x + Math.sin(a) * q, z: z + Math.cos(a) * q, w: rr(1, 1.9), h: rr(1.2, 2.7), life: rr(.6, 1.05), owner: own }); for (let j = 0; j < 3; j++) { const b = R() * TAU, g = Math.sqrt(R()) * 7 * s; P.emit({ x: x + Math.sin(b) * g, y: .1, z: z + Math.cos(b) * g, vy: rr(1.5, 4.5), life: rr(.9, 1.9), size: rr(.05, .13), size1: .03, cell: CELL.ember, ramp: 'ember', bright: 1.1, solid: .6, er1: .8, turb: .5, owner: own }); } });
    c.hit({ t: IMP, shape: 'circle', x, z, r: 3.6 * s, power: .4, launch: 10.5, push: 6, element: 'fire', stop: 110, shake: 1 });
    for (let i = 0; i < 2; i++) c.hit({ t: IMP + .10 + i * .11, shape: 'ring', x, z, r0: (3.4 + i * 1.5) * s, r: (4.9 + i * 1.5) * s, power: .3, launch: 7.5, push: 6, element: 'fire', stop: i ? 0 : 30, shake: .3 });
    for (let i = 0; i < 5; i++) c.hit({ t: 1 + i * .35, shape: 'circle', x, z, r: 5.6 * s, power: .06, launch: 2.6, push: 1, element: 'fire', shake: .1, burn: true });
  },
};
const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export const bulti = {
  meta: { name: '불티 고리', element: 'fire', clip: 'cast_ring', dur: 5.2, wind: .45, range: 7, r: 3.7, kind: 'around' },
  run(k, c, o) {
    const { P, D, S, F, X, I, B, screen, solids, swords, core, CELL } = k, own = c.uid, R = core.rnd, rr = (a, b) => a + (b - a) * R(), N = 8, s = c.scale, LEN = 2.05 * s; c.follows = true;
    const SPIN0 = .5, SPIN1 = 2.95, SHOT = 3.36, GAP = .055, FLY = .2, W = 7.4, FIN = SHOT + (N - 1) * GAP + FLY + .20;
    c.tie(() => { D.ring({ x: c.x, z: c.z, r: 3.9 * s, ramp: 'ink', w: .13, r0: .55, draw: .34, life: 3.3, out: .18, a: .85, owner: own }); D.ring({ x: c.x, z: c.z, r: 4.15 * s, ramp: 'fire', w: .035, r0: .6, draw: .40, life: 3.25, out: .18, delay: .04, owner: own }); D.shade({ x: c.x, z: c.z, r: 5.2 * s, a: .5, rise: .3, life: 3.4, out: .3, owner: own }); D.glow({ x: c.x, z: c.z, r: 4.2 * s, ramp: 'fire', a: .30, at: .62, life: 3.4, out: .3, owner: own }); });
    screen.addTint('#ff5a1a', .42, 5.1, { up: .35, owner: own }); screen.addLight({ x: c.x, y: 1.6, z: c.z, r: 8.5 * s, color: '#ff7a2a', a: .9, life: 3.4, up: .3, flicker: .3, follow: o.follow, owner: own });
    const sw = []; for (let i = 0; i < N; i++) sw.push({ i, born: .02 + i * .032, shot: SHOT + i * GAP, tx: 0, tz: 0, seed: R() * 9, go: false, hit: false });
    const pick = (i) => { const L = o.targets; if (L && L.length) { const q = L[i % L.length]; return [q.x, q.z]; } const a = c.dir + (i - 3.5) * .28; return [c.x + Math.sin(a) * 6.5 * s, c.z + Math.cos(a) * 6.5 * s]; };
    for (let i = 0; i < 7; i++) c.hit({ t: SPIN0 + .06 + i * .36, shape: 'ring', x: c.x, z: c.z, r0: 1 * s, r: 3.8 * s, power: .07, launch: 3.2, push: 3.5, element: 'fire', stop: i ? 0 : 30, shake: .1 });
    for (const w of sw) c.hit({ t: w.shot + FLY, shape: 'point', x: c.x, z: c.z, r: 1.9 * s, power: .07, launch: 7, push: 5, element: 'fire', stop: w.i % 3 ? 0 : 28, shake: .22, fixed: true, w });
    // 도는 동안 불꼬리: 여덟 자루가 그리는 호를 반 바퀴씩 잇는다
    c.every(.18, SPIN0, SPIN1 - .1, (i) => { const a = (i % 2) * Math.PI + (c.t - SPIN0) * W + .6; c.tie(() => S.slash({ x: c.x, y: core.heightAt(c.x, c.z) + 1.0 + (i % 3) * .12, z: c.z, dir: a, arc: 2.7, radius: 3.35 * s, width: .30, life: .42, sweep: .16, ramp: 'fire', ink: .8, flare: .55, grow: 1.05, owner: own })); });
    c.every(.05, .2, SPIN1, () => { const a = R() * TAU, q = rr(1.6, 3.4) * s; P.emit({ x: c.x + Math.sin(a) * q, y: core.heightAt(c.x, c.z) + rr(.5, 1.4), z: c.z + Math.cos(a) * q, vx: Math.cos(a) * 3, vy: rr(1, 3), vz: -Math.sin(a) * 3, drag: 1, life: rr(.5, 1.1), size: rr(.05, .12), size1: .02, cell: CELL.ember, ramp: 'ember', bright: 1.1, solid: .7, er1: .8, turb: .4, owner: own }); });
    // 마무리: 꽂힌 여덟 자루가 한꺼번에 터지고 큰 불고리가 번진다
    c.at(FIN, () => { let mx = 0, mz = 0; for (const w of sw) { mx += w.tx / N; mz += w.tz / N; } const gy = core.heightAt(mx, mz), hf = c.hits.find((q) => q.fin); if (hf) { hf.x = mx; hf.z = mz; } screen.addFlash('#ffd9a0', .42, .09, { owner: own }); screen.addLines(.5, .2, { r: .34, owner: own }); screen.addLight({ x: mx, z: mz, y: 2, r: 13 * s, color: '#ff7a2a', a: 1.5, life: .9, owner: own });
      D.crack({ x: mx, z: mz, r: 6.2 * s, rot: R() * TAU, grow: .18, life: 1.1, out: .4, owner: own }); D.shock({ x: mx, z: mz, r: 9.5 * s, ramp: 'fire', life: .5, w: .2, owner: own }); F.ring({ x: mx, z: mz, r0: 1.4 * s, r1: 7.6 * s, h: 3.1 * s, life: .98, out: .35, owner: own }); I.add('star', { x: mx, y: gy + 1.6, z: mz, size: 3.4 * s, life: .15, ramp: 'fire', fwd: 2, owner: own });
      for (const w of sw) { const a = Math.atan2(w.tx - mx, w.tz - mz) + rr(-.2, .2); X.add('fire', { x: w.tx, y: w.ty + 1.2, z: w.tz, vx: Math.sin(a) * 2, vy: 2.4, vz: Math.cos(a) * 2, size: 2 * s, size1: 4.2 * s, life: rr(.55, .75), owner: own }); F.card({ x: w.tx, z: w.tz, w: 3.2 * s, h: rr(4.6, 6) * s, life: rr(.75, .95), owner: own }); for (let j = 0; j < 2; j++) solids.rock({ x: w.tx, y: w.ty, z: w.tz, vx: rr(-5, 5), vy: rr(5, 11), vz: rr(-5, 5), size: rr(.16, .4), heat: 1, life: rr(.8, 1.1), owner: own }); }
      k.C.sparks(mx, gy + 1, mz, core.low ? 18 : 40, 5, 17, 'ember', 1.7, null, 0, own, 5); });
    c.hit({ t: FIN, shape: 'circle', x: c.px(4), z: c.pz(4), r: 7.5 * s, power: .30, launch: 9, push: 7, element: 'fire', stop: 90, shake: .8, fixed: true, fin: true });
    c.during(0, c.dur, (u, dt, t) => {
      swords.small.begin(); const gy = core.heightAt(c.x, c.z), spin = Math.max(0, Math.min(t, SPIN1 + .25) - SPIN0) * W, m = sm(SPIN0 - .12, SPIN0 + .16, t) * (1 - sm(SPIN1, SPIN1 + .28, t)), rx = c.fz, rz = -c.fx;
      for (const w of sw) {
        const show = sm(0, .26, t - w.born); if (show <= 0) continue;
        // 부채꼴(뒤로 펼친 후광) 자세와 도는 자세를 섞는다
        const ph = (-.60 + 1.20 * w.i / (N - 1)) * Math.PI, pull = sm(w.shot - .16, w.shot, t), R0 = (3.25 + .2 * Math.sin(t * 3 + w.i)) * s - pull * .7, hx = Math.sin(ph) * rx, hz = Math.sin(ph) * rz, hy = Math.cos(ph);
        const ax = c.x + hx * R0 - c.fx * .4, ay = gy + 1.25 * s + hy * R0 * .92, az = c.z + hz * R0 - c.fz * .4, al = w.i / N * TAU + spin, bx = Math.sin(al), bz = Math.cos(al), Rb = 3.3 * s, by = gy + 1.05 + .16 * Math.sin(al * 2 + t * 5);
        let x = ax + (c.x + bx * Rb - ax) * m, y = ay + (by - ay) * m, z = az + (c.z + bz * Rb - az) * m, dx = hx + (bx * .93 - bz * .36 - hx) * m, dy = hy + (-.02 - hy) * m, dz = hz + (bz * .93 + bx * .36 - hz) * m;
        if (t < w.shot) { if (t > SPIN1 + .2) { if (!w.go) [w.tx, w.tz] = pick(w.i); const q = sm(SPIN1 + .2, SHOT - .05, t), L = Math.hypot(w.tx - x, w.tz - z, .6 - y) || 1; dx += ((w.tx - x) / L - dx) * q; dy += ((gy + .6 - y) / L - dy) * q; dz += ((w.tz - z) / L - dz) * q; } w.x = x; w.y = y; w.z = z; swords.small.put(x, y, z, dx, dy, dz, m > .5 ? 0 : 1.57 - Math.atan2(rx, rz), LEN, show, w.seed, 'fire', .35 + .5 * Math.max(0, 1 - (t - w.born - .2) * 3) + pull * .5); }
        else if (t < w.shot + FLY) {
          if (!w.go) { w.go = true; [w.tx, w.tz] = pick(w.i); w.ty = core.heightAt(w.tx, w.tz) + .5; const h = c.hits.find((q) => q.w === w); if (h) { h.x = w.tx; h.z = w.tz; } B.seg(w.x, w.y, w.z, w.tx, w.ty, w.tz, { life: FLY * 1.7, w0: .05, w1: .22, ramp: 'fire', bright: 1.1, solid: .9, run: 1.1, thin: .3, owner: own }); }
          const f = (t - w.shot) / FLY, e = f * f * .5 + f * .5; swords.small.put(w.x + (w.tx - w.x) * e, w.y + (w.ty - w.y) * e, w.z + (w.tz - w.z) * e, w.tx - w.x, w.ty - w.y, w.tz - w.z, 0, LEN * 1.15, 1, w.seed, 'fire', .9);
        } else { if (!w.hit) { w.hit = true; I.add('cross', { x: w.tx, y: w.ty + .5, z: w.tz, size: 2 * s, life: .34, ramp: 'fire', ramp2: 'fire', ink: 1, owner: own }); X.add('fire', { x: w.tx, y: w.ty + .7, z: w.tz, vy: 1.2, size: 1.4 * s, size1: 2.9 * s, life: .55, owner: own }); k.C.sparks(w.tx, w.ty, w.tz, core.low ? 4 : 9, 4, 12, 'ember', 1.3, null, 0, own, 3); D.shock({ x: w.tx, z: w.tz, r: 2.6 * s, ramp: 'fire', life: .32, w: .32, owner: own }); D.scorch({ x: w.tx, z: w.tz, r: 1.5, rot: R() * TAU, life: 1.6, owner: own }); F.card({ x: w.tx, z: w.tz, w: 2.4, h: 4.2 * s, life: .62, owner: own }); }
          // 꽂힌 채 잠깐 남았다가 풀린다
          const a = t - w.shot - FLY, left = FIN + .10 - t; if (left > 0) { const L = Math.hypot(w.tx - w.x, w.tz - w.z) || 1; swords.small.put(w.tx, w.ty - .75, w.tz, (w.tx - w.x) / L * .5, -1, (w.tz - w.z) / L * .5, 0, LEN * 1.15, 1, w.seed, 'fire', .35 + .65 * sm(FIN - .22, FIN, t)); } }
      } swords.small.end();
    }, () => { swords.small.begin(); swords.small.end(); });
  },
};
export const deulbul = {
  meta: { name: '들불', element: 'fire', clip: 'cast_push', dur: 2.3, wind: .28, range: 7.5, r: 9.1, kind: 'cone', arc: 1.75 },
  run(k, c) {
    const { P, D, F, X, S, screen, core, CELL } = k, own = c.uid, R = core.rnd, s = c.scale, ARC = 1.75, rr = (a, b) => a + (b - a) * R(), at = (a, q) => [c.x + Math.sin(a) * q, c.z + Math.cos(a) * q]; screen.addTint('#ff6a1a', .42, 1.9, { up: .2, owner: own });
    // 땅이 먼저 어두워지고, 부채꼴로 탄 자국이 불 뒤를 따른다
    D.shade({ x: c.px(5), z: c.pz(5), r: 8.5 * s, a: .55, rise: .25, life: 2.2, out: .4, owner: own });
    S.slash({ x: c.x, y: core.heightAt(c.x, c.z) + .8, z: c.z, dir: c.dir, arc: 2.5, radius: 2.7 * s, width: .6, life: .5, sweep: .09, ramp: 'fire', ink: .9, delay: .15, speed: 8, grow: 1.7, owner: own });
    for (let w = 0; w < 5; w++) { const t = .2 + w * .115, r0 = .9 + w * 1.55; F.ring({ x: c.x, z: c.z, r0: r0 * s, r1: (r0 + 2.0) * s, from: c.dir - ARC / 2, arc: ARC, h: (1.7 + w * .36) * s, life: 1.0 + w * .07, delay: t, out: .30, owner: own }); }
    for (let i = 0; i < 9; i++) { const w = i % 3, a = c.dir + ((i / 3 | 0) - 1) * ARC * .31 + rr(-.08, .08), q = (2.2 + w * 2.6) * s, [x, z] = at(a, q); D.crack({ x, z, r: (1.9 + w * .5) * s, rot: R() * TAU, grow: .22, life: 1.75, out: .35, bright: 1, delay: .24 + w * .13, owner: own }); }
    for (let i = 0; i < 16; i++) { const a = c.dir + rr(-.48, .48) * ARC, q = rr(2, 9) * s, t = .28 + q / 16, [x, z] = at(a, q); F.card({ x, z, w: rr(1, 1.9), h: rr(1.4, 2.8), life: rr(.8, 1.35), vx: Math.sin(a) * 1.2, vz: Math.cos(a) * 1.2, delay: t, owner: own }); if (i % 3 === 0) { const y = core.heightAt(x, z); k.R.path([x, y + 1.6, z], [x + Math.sin(a) * 2.6, y + rr(5.5, 7.5), z + Math.cos(a) * 2.6], null, { w: rr(1.2, 1.8), id: i % 2 ? 3 : 1, ramp: 'smoke', a: .5, wave: .5, draw: .45, out: .5, life: 1.5, delay: t + .22, owner: own }); } }
    for (let i = 0; i < (core.low ? 16 : 34); i++) { const a = c.dir + rr(-.5, .5) * ARC, q = rr(1.5, 9) * s, t = .22 + q / 14, [x, z] = at(a, q); P.emit({ x, y: core.heightAt(x, z) + .3, z, vx: Math.sin(a) * 4, vy: rr(2, 6), vz: Math.cos(a) * 4, drag: 1.4, life: rr(.7, 1.5), size: rr(.06, .14), size1: .03, cell: CELL.ember, ramp: 'ember', bright: 1.1, solid: .7, er1: .8, turb: .4, delay: t, owner: own }); }
    screen.addLight({ x: c.px(4.5), z: c.pz(4.5), r: 11, color: '#ff8a2a', a: 1.1, life: 1.5, flicker: .3, delay: .2, owner: own });
    for (let i = 0; i < 4; i++) c.hit({ t: .28 + i * .13, shape: 'arc', x: c.x, z: c.z, r: (3.4 + i * 1.9) * s, r0: (i ? 1.2 + i * 1.9 : 0) * s, arc: ARC, power: .25, launch: 5.5 + i * .8, push: 8, element: 'fire', stop: i ? 18 : 55, shake: .35 });
    for (let i = 0; i < 2; i++) c.hit({ t: .95 + i * .4, shape: 'arc', x: c.x, z: c.z, r: 9 * s, arc: ARC, power: .06, launch: 1, element: 'fire', burn: true });
  },
};
