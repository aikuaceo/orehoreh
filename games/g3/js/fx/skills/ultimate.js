// 무명검(無名劍): 세상이 흑백 수묵으로 멈추고 큰 붓질 셋이 화면을 가른다. 0.8초의 고요, 모두 먹으로 흩어지고 붉은 낙관 하나.
// 화면 그림은 screen.js 의 scInkWorld 가 그린다. 여기서는 시각표와 주인공 가림막(제 색으로 남기기), 땅과 하늘의 먹만 맡는다.
const EASE = (u) => 1 - Math.pow(1 - Math.min(1, Math.max(0, u)), 3), S01 = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
// 획: [긋는 때, 가운데에서 비낀 x, y, 각도, 길이, 굵기, 휨, 붓 번호] (길이·굵기는 화면 높이가 1). 가운데 = 앞 6m 의 적 무리
const STROKES = [[.55, .00, .015, .37, 2.9, .170, -.05, 5], [.95, .02, -.010, -.43, 2.8, .165, .05, 2], [1.35, .00, .000, .035, 3.0, .235, -.06, 4]];

// 주인공 가림막: 같은 몸을 한 번 더 그리되 색은 두고 알파만 0 으로 적는다. 마지막 합성이 그 자리를 제 색으로 남긴다
let mats = null, cache = new WeakMap();
function maskMat(T) { return mats || (mats = new T.MeshBasicMaterial({ transparent: true, depthWrite: false, fog: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.ZeroFactor, blendDst: T.OneFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.ZeroFactor, side: T.DoubleSide })); }
export function heroMask(k, root) {
  if (!root?.isObject3D) return null; if (cache.has(root)) return cache.get(root); const T = k.THREE, list = [], src = []; root.traverse((o) => { if (o.isMesh && !o.isInstancedMesh && !o.material?.isToonOutline && !o.material?.transparent && !o.userData.fxMask) src.push(o); });
  for (const o of src) { let m; if (o.isSkinnedMesh) { m = new T.SkinnedMesh(o.geometry, maskMat(T)); m.bind(o.skeleton, o.bindMatrix); m.bindMode = o.bindMode; } else m = new T.Mesh(o.geometry, maskMat(T)); m.userData.fxMask = true; m.frustumCulled = false; m.renderOrder = 1e5; m.visible = false; m.castShadow = m.receiveShadow = false; o.add(m); list.push(m); }
  const r = { show(b) { for (const m of list) m.visible = b; }, get n() { return list.length; } }; cache.set(root, r); return r;
}
// 첫 필살기에서 끊기지 않게 가림막 재질을 미리 굽는다
export function warmMask(core) {
  const T = core.THREE, g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([0, 0, 0, 0, 0, 0, 0, 0, 0], 3)); g.setAttribute('normal', new T.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0], 3)); g.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 0, 0, 0, 0], 2)); const a = core.addMesh(g, maskMat(T), 1e5); a.name = 'fx:mask';
  const gs = g.clone(); gs.setAttribute('skinIndex', new T.Uint16BufferAttribute(new Uint16Array(12), 4)); gs.setAttribute('skinWeight', new T.Float32BufferAttribute([1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], 4)); const b = new T.Bone(), s = new T.SkinnedMesh(gs, maskMat(T)); s.add(b); s.bind(new T.Skeleton([b])); s.frustumCulled = false; s.visible = false; s.name = 'fx:maskSkin'; core.group.add(s); core.meshes.push(s);
}

export const mumyeonggeom = {
  meta: { name: '무명검', element: 'ink', clip: 'ready', dur: 4.3, wind: 2.2, range: 30, r: 40, kind: 'ultimate', freeze: [.1, 2.2] },
  run(k, c, o) {
    const { screen, P, D, X, core, CELL } = k, own = c.uid, R = core.rnd, rr = (a, b) => a + (b - a) * R(), U = screen.uniforms, T1 = 2.2, f = o.follow, root = f?.actor?.group || f?.group || (f?.isObject3D ? f : null), mask = heroMask(k, root), gy = core.heightAt(c.x, c.z);
    STROKES.forEach((q, i) => { U.uScS.value[i].set(.5, .6, q[3], 0); U.uScW.value[i].set(q[4], q[5], q[6], q[7]); });
    // 화면: 스며듦 → 획 셋 → 고요 → 먹이 물에 풀리듯 걷힘
    c.during(0, 3.05, (u, dt, t) => {
      const open = t > T1 ? EASE((t - T1) / .95) : 0, m = screen.project(c.x + c.fx * 6, gy + 1.1, c.z + c.fz * 6) || [.5, .6], mx = Math.min(.66, Math.max(.34, m[0])), my = Math.min(.74, Math.max(.50, m[1])); screen.setInk(Math.max(.002, 1 - open * .9), S01(0, .44, t), open); STROKES.forEach((q, i) => { const v = U.uScS.value[i]; v.x = mx + q[1]; v.y = my + q[2]; v.w = t < q[0] ? 0 : 1.12 * EASE((t - q[0]) / .15); });
      const hold = S01(1.5, T1, t); U.uScRip.value.set(.016 + .006 * hold + .05 * open, t > T1 ? (t - T1) * 1.5 : .02 * hold, 0, mask ? 1 : 0); mask?.show(true);
    }, () => { screen.setInk(0); mask?.show(false); });
    // 획마다 먹방울이 튄다(세상이 멈춰 있어 허공에 남는다)
    STROKES.forEach((q, i) => c.at(q[0] + .04, () => { for (let j = 0; j < 14; j++) { const a = c.dir + rr(-1.2, 1.2), d = rr(2.5, 9), y = gy + rr(.6, 5); P.emit({ x: c.x + Math.sin(a) * d, y, z: c.z + Math.cos(a) * d, vx: rr(-6, 6), vy: rr(-1, 4), vz: rr(-6, 6), drag: 5, life: 1.5, size: rr(.08, .3), size1: .1, cell: CELL.drop, stretch: .05, ramp: 'ink', solid: 1, er1: .9, owner: own }); } }));
    // 고요가 끝나는 순간: 큰 먹이 사방으로 터져 물속처럼 풀리고, 먹재가 천천히 내린다
    c.at(T1, () => {
      screen.addFlash('#fff6e0', .5, .1, { owner: own }); screen.addTint('#20223a', .45, 1.5, { up: .02, owner: own }); D.shock({ x: c.x, z: c.z, r: 16, r0: .22, ramp: 'ink', life: .85, w: .15, a: .85, solid: 1, owner: own }); D.shock({ x: c.x, z: c.z, r: 11, r0: .15, ramp: 'moon', life: .55, w: .07, a: .9, delay: .03, owner: own }); D.splat({ x: c.x, z: c.z, r: 4.4, life: 2.2, a: .7, owner: own });
      const n = core.low ? 8 : 16; for (let i = 0; i < n; i++) { const a = i / n * 6.283 + rr(-.2, .2), q = rr(2.5, 9), v = rr(3, 7); X.add(i % 2 ? 'inkA' : 'inkB', { x: c.x + Math.sin(a) * q, y: gy + rr(.8, 3), z: c.z + Math.cos(a) * q, vx: Math.sin(a) * v, vy: rr(.8, 2.6), vz: Math.cos(a) * v, drag: 2.2, size: 1.6, size1: rr(3.6, 5.6), life: rr(.9, 1.5), delay: q * .02, owner: own }); }
      for (let i = 0; i < (core.low ? 20 : 46); i++) { const a = R() * 6.283, q = rr(1, 11); P.emit({ x: c.x + Math.sin(a) * q, y: gy + rr(1, 6), z: c.z + Math.cos(a) * q, vx: rr(-.6, .6), vy: rr(-.5, .9), vz: rr(-.6, .6), drag: .4, life: rr(1.2, 2), size: rr(.06, .16), size1: .03, spin: 3, cell: CELL.dab, ramp: 'ink', solid: 1, er1: .9, turb: .5, delay: R() * .3, owner: own }); }
    });
    // 낙관: 쿵 찍히고 천천히 옅어진다
    const s0 = 2.62; c.during(s0, 4.3, (u, dt, t0) => { const t = t0, hit = 1 - Math.min(1, t / .09); U.uScSeal.value.set(.790, .605, .235 * (1 + .55 * hit * hit), Math.min(1, .35 + t / .09) * (1 - S01(1.05, 1.62, t))); }, () => U.uScSeal.value.set(0, 0, 0, 0));
    c.hit({ t: T1, shape: 'circle', x: c.x, z: c.z, r: 40, power: 1, launch: 9, push: 6, element: 'ink', stop: 110, shake: 1 });
  },
};
