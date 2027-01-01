// 2번 게임 「저격수」의 모든 시각 효과. 쓰는 법은 spec/status/g2fx.md 참고.
// 크기의 뜻: size 1 = 실제 기준(82mm 박격포탄 흙기둥 약 7m, 연료차 불덩이 약 20m, 수류탄 3m, 76mm 포탄 물기둥 12m).
import { FxAtlas } from './fx/atlas.js';
import { SHEETS, PACKS } from './fx/sheets.js';
import { Particles, BILL, STAND, STREAK, FLAT } from './fx/particles.js';
import { Debris } from './fx/debris.js';
import { Beams } from './fx/beams.js';
import { Decals } from './fx/decals.js';
import { Weather } from './fx/weather.js';
import { Lights } from './fx/lights.js';
import { ScreenFx, Shake } from './fx/screen.js';

const PI = Math.PI, TAU = PI * 2, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
// 땅 종류별 흙빛(선형 알베도): dirt = 젖은 흙덩이, dust = 떠다니는 먼지
export const GROUND = {
  dirt: { dirt: [.082, .057, .036], dust: [.27, .215, .155] }, mud: { dirt: [.045, .034, .024], dust: [.16, .13, .10] }, sand: { dirt: [.24, .185, .12], dust: [.42, .35, .25] },
  snow: { dirt: [.10, .082, .066], dust: [.78, .81, .86] }, ice: { dirt: [.55, .60, .66], dust: [.78, .82, .88] }, stone: { dirt: [.12, .115, .108], dust: [.27, .26, .243] }, burnt: { dirt: [.040, .034, .029], dust: [.155, .14, .125] },
  brick: { dirt: [.22, .075, .045], dust: [.36, .21, .155] }, wood: { dirt: [.26, .17, .09], dust: [.36, .29, .20] }, water: { dirt: [.6, .66, .68], dust: [.72, .77, .80] },
};
export const TRACER = { us: [4.8, 1.15, .28], su: [.55, 3.5, .70], white: [3.6, 3.2, 2.6] };
const PUFFS = ['puffA', 'puffB', 'puffC', 'puffD'];

export function createFX(o) {
  const { THREE, scene, camera } = o, quality = o.quality || 'high', low = quality === 'low', V3 = THREE.Vector3;
  const base = o.assets || './assets/fx/'; let groundAt = o.heightAt || (() => 0), seed = (o.seed || 20250625) >>> 0, time = 0, alive = true;
  const heightAt = (x, z) => { const y = groundAt(x, z); return Number.isFinite(y) ? y : 0; }, num = v => Number.isFinite(v) ? v : 0; // 땅 밖이거나 값이 비어도 화면이 검게 죽지 않게
  const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const rr = (a, b) => a + (b - a) * rnd(), pick = a => a[(rnd() * a.length) | 0], arr = p => Array.isArray(p) ? [num(p[0]), num(p[1]), num(p[2])] : [num(p.x), num(p.y), num(p.z)];
  const norm = d => { const v = arr(d), l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
  const group = new THREE.Group(); group.name = 'fx'; group.matrixAutoUpdate = false; scene.add(group);

  const atlas = new FxAtlas({ THREE, base, quality, maxH: o.atlasH }); for (const k in PACKS) atlas.definePack(k, PACKS[k]); for (const k in SHEETS) atlas.define(k, SHEETS[k]);
  const U = { uAtlas: { value: atlas.color.texture }, uMV: { value: atlas.motion.texture }, uNoise: { value: atlas.noise.texture }, uTexel: { value: atlas.texel }, uTab: { value: atlas.table }, uSunDir: { value: new V3(.4, .7, .5).normalize() }, uSunCol: { value: new V3(1, .95, .88) }, uSkyCol: { value: new V3(.42, .47, .52) }, uGndCol: { value: new V3(.13, .12, .1) }, uFill: { value: new V3() }, uViewH: { value: 844 }, uRes: { value: new THREE.Vector2(390, 844) }, uDetail: { value: low ? .35 : .55 } };
  const defs = {}; if (!low) defs.FX_MOTION = 1; const fogU = o.fogUniforms;
  const parts = new Particles({ THREE, max: low ? 260 : 620, atlas, uniforms: U, defines: defs, fogUniforms: fogU });
  const debris = new Debris({ THREE, max: low ? 60 : 170, shadow: !low });
  const beams = new Beams({ THREE, max: 72, uniforms: { uRes: U.uRes }, fogUniforms: fogU });
  const decals = new Decals({ THREE, big: low ? 14 : 26, small: low ? 28 : 64, uniforms: { uSunCol: U.uSunCol, uSkyCol: U.uSkyCol, uGndCol: U.uGndCol, uSunDir: U.uSunDir }, fogUniforms: fogU });
  const weather = new Weather({ THREE, quality, uniforms: U, noise: U.uNoise, fogUniforms: fogU });
  const lights = new Lights({ THREE, scene, count: o.lights ?? (low ? 1 : 2) }), shake = new Shake(), screen = new ScreenFx({ THREE, noise: U.uNoise, uniforms: U });
  group.add(decals.mesh, debris.mesh, parts.mesh, beams.mesh, weather.group, screen.mesh); if (o.overlay === false) screen.enabled = false;

  const wind = { x: 0, z: 0 }, cam = { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: -1 }, tmp = new V3(), size2 = new THREE.Vector2(), env = { sun: U.uSunCol.value, sky: U.uSkyCol.value, flash: new V3() };
  let ground = GROUND.dirt, groundName = 'dirt', sunLight = o.sun || null, hemi = o.hemi || null, amb = null, lightsT = 0, timers = [], handles = new Set(), flares = [], sunBase = null, areaK = 1;
  const later = (t, fn) => { timers.push({ t, fn }); };
  // 그릴 때의 카메라·화면 크기를 읽는다(조준경처럼 다른 카메라로 그려도 맞도록)
  const hook = r => { atlas.setRenderer(r); const t = r.getRenderTarget(); if (t) U.uRes.value.set(t.width, t.height); else { r.getDrawingBufferSize(size2); U.uRes.value.copy(size2); } U.uViewH.value = U.uRes.value.y; };
  for (const m of [parts.mesh, beams.mesh, weather.drops, screen.mesh]) m.onBeforeRender = hook; if (o.renderer) atlas.setRenderer(o.renderer);

  // ---------------------------------------------------------------- 빛
  function readLights() {
    if (!sunLight || !hemi) scene.traverse(x => { if (!sunLight && x.isDirectionalLight) sunLight = x; if (!hemi && x.isHemisphereLight) hemi = x; });
    if (sunLight) { tmp.copy(sunLight.position); if (sunLight.target) tmp.sub(sunLight.target.position); if (tmp.lengthSq() > 0) U.uSunDir.value.copy(tmp).normalize(); const k = sunLight.intensity / PI; U.uSunCol.value.set(sunLight.color.r * k, sunLight.color.g * k, sunLight.color.b * k); }
    if (amb) { U.uSkyCol.value.set(...amb); U.uGndCol.value.set(amb[0] * .35, amb[1] * .33, amb[2] * .3); }
    else if (hemi) { const k = hemi.intensity / PI; U.uSkyCol.value.set(hemi.color.r * k, hemi.color.g * k, hemi.color.b * k); U.uGndCol.value.set(hemi.groundColor.r * k, hemi.groundColor.g * k, hemi.groundColor.b * k); }
    // 환경광 텍스처를 쓰는 장면: 안개(지평선) 색에서 하늘빛을 어림한다
    if (!amb && scene.environment && scene.fog) { const c = scene.fog.color, k = (scene.environmentIntensity ?? 1) * 1.45; U.uSkyCol.value.x += c.r * k; U.uSkyCol.value.y += c.g * k; U.uSkyCol.value.z += c.b * k; U.uGndCol.value.x += c.r * k * .30; U.uGndCol.value.y += c.g * k * .27; U.uGndCol.value.z += c.b * k * .24; }
  }
  // 카메라에서 본 햇빛 방향으로 그림을 굽는다(시선이 크게 바뀌거나 해가 바뀔 때만)
  function bakeSun(dir) { const d = (typeof dir === 'function' ? dir() : dir) || [cam.dx, cam.dy, cam.dz], l = Math.hypot(d[0], d[2]) || 1, fx = d[0] / l, fz = d[2] / l, s = U.uSunDir.value; atlas.setSun(new V3(s.x * -fz + s.z * fx, s.y, -(s.x * fx + s.z * fz)).normalize()); }

  // ---------------------------------------------------------------- 작은 부품
  const add = p => parts.add(p), dist = (x, y, z) => Math.hypot(x - cam.x, y - cam.y, z - cam.z);
  const lod = (n, d) => Math.max(1, Math.round(n * (low ? .55 : 1) * clamp(1.25 - d / 260, .35, 1)));
  // 섬광 별. c = 밝기 배수(색은 그림의 온도에서 나온다)
  function flashStar(x, y, z, r, life, c = 1, delay = 0) { add({ sheet: 'flash', x, y, z, s0: r * .85, s1: r * 1.2, r: c, g: c, b: c, em: 1.05, life, fi: 0, fo: .55, delay, bias: r * .5, ord: r, mode: 3, f0: (rnd() * 8) | 0, rot: rnd() * TAU }); }
  // 옆으로 뻗는 불꽃 혀. 시작점 p 에서 n 쪽으로 길이 L
  function flashJet(p, n, L, life, c = 1, w = 1) { const g = L / 4 * 1.12 * w; add({ sheet: 'jet', type: STREAK, x: p[0] + n[0] * L * .445 , y: p[1] + n[1] * L * .445, z: p[2] + n[2] * L * .445, ax: n[0], ay: n[1], az: n[2], asp: 1 / w, s0: g * .92, s1: g * 1.1, r: c, g: c, b: c, em: 1.05, life, fi: 0, fo: .55, mode: 3, f0: (rnd() * 8) | 0, mir: rnd() < .5 ? -1 : 1, bias: .3, ord: .5 }); }
  function halo(x, y, z, r, life, c, delay = 0) { add({ sheet: 'flash', kind: 4, x, y, z, s0: r, s1: r * 1.2, r: c[0], g: c[1], b: c[2], life, fi: 0, fo: .8, delay, bias: r * .4, ord: r, mode: 3 }); }
  function puff(x, y, z, q) { return add(Object.assign({ sheet: pick(PUFFS), x, y, z, rot: rnd() * TAU, mir: rnd() < .5 ? -1 : 1, seed: rnd(), soft: .8, gy: heightAt(x, z), drag: 1.2, windK: 1, fi: .06, fo: .55, er1: .35, mode: 0 }, q)); }
  function sparks(x, y, z, n, v0, v1, c, life, up = .5, w = .022) { for (let i = 0; i < n; i++) { const a = rnd() * TAU, e = Math.asin(clamp(rr(up - .5, 1), -1, 1)), v = rr(v0, v1), ce = Math.cos(e); beams.add({ x, y, z, vx: Math.cos(a) * ce * v, vy: Math.sin(e) * v, vz: Math.sin(a) * ce * v, len: .022, w, px: .7, c, a: rr(.5, 1), life: life * rr(.5, 1.3), drag: 1.6, grav: 9.8 }); } }
  function clods(x, y, z, n, v0, v1, s0, s1, c, o2 = {}) { for (let i = 0; i < n; i++) { const a = rnd() * TAU, e = o2.flat ? rr(.1, .9) : Math.acos(1 - rnd() * .62), v = rr(v0, v1) * (1 - .35 * Math.sin(e)), se = Math.sin(e), s = s0 + (s1 - s0) * rnd() ** 2.6, k = rr(.7, 1.15); debris.add({ rnd, x: x + Math.cos(a) * .3, y: y + .15, z: z + Math.sin(a) * .3, vx: Math.cos(a) * se * v, vy: Math.cos(e) * v, vz: Math.sin(a) * se * v, sx: s * rr(.7, 1.3) * (o2.lx || 1), sy: s * rr(.5, 1) * (o2.ly || 1), sz: s * rr(.7, 1.3), spin: rr(3, 16), c: [c[0] * k, c[1] * k, c[2] * k], life: 6, drag: .22 + .10 / Math.max(s, .03) * .1, trail: o2.trail && i < o2.trail ? o2.trailFn : null, onLand: o2.land && i < o2.land ? landPuff : null }); } }
  const landPuff = d => puff(d.x, d.y + .1, d.z, { s0: .12, s1: .55 + d.sx, r: ground.dust[0], g: ground.dust[1], b: ground.dust[2], a: .42, life: rr(.7, 1.3), vy: .5, soft: 2 });
  function ring(x, y, z, r, c, a, life, n) { for (let i = 0; i < n; i++) { const an = (i + rnd() * .7) / n * TAU, ca = Math.cos(an), sa = Math.sin(an), v = r * rr(3.6, 5.2), s = r * rr(.22, .36); puff(x + ca * r * .18, y + s * .5, z + sa * r * .18, { vx: ca * v, vz: sa * v, vy: rr(.1, .5), drag: 4.6, windK: .5, s0: s * .5, s1: s * 2.1, sp: .5, r: c[0], g: c[1], b: c[2], a: a * rr(.7, 1), life: life * rr(.7, 1.25), fi: .02, fo: .8, er1: .45, soft: 1.4 / Math.max(s, .3), bias: s }); } }
  function linger(x, y, z, r, h, c, a, life, n, delay) { for (let i = 0; i < n; i++) { const an = rnd() * TAU, q = rnd() * r * .5, e = i / n, v = rr(.5, 1.6) * Math.sqrt(r); puff(x + Math.cos(an) * q, y + h * (.10 + .55 * e * rr(.7, 1.2)), z + Math.sin(an) * q, { delay: delay * rr(.6, 1.7), vy: rr(.1, .7), vx: Math.cos(an) * v, vz: Math.sin(an) * v, drag: 1.1, windK: .85, s0: r * rr(.38, .55), s1: r * rr(1.15, 1.9) * (low ? .84 : 1), sp: .55, r: c[0], g: c[1], b: c[2], a: a * rr(.65, 1), life: life * rr(.7, 1.2), fi: .14, fo: .74, er1: .5, rotV: rr(-.10, .10), soft: .7, bias: r * .5 }); } }
  function boom(x, y, z, power) { const d = dist(x, y, z); shake.add(power, d, rnd() * 6); if (d < 26 * Math.sqrt(power)) { const k = clamp(1 - d / (26 * Math.sqrt(power)), 0, 1); later(d / 340 + .12, () => { const a = U.uSkyCol.value, b = U.uSunCol.value, m = i => (ground.dirt[i] * .75 + ground.dust[i] * .22) * (a.getComponent(i) + b.getComponent(i) * .35); screen.addDust(k * .95, [m(0), m(1), m(2)], rnd()); }); } }
  // 땅을 훑으며 퍼지는 먼지 고리(모의실험 그림). R = 그림 반너비(m)
  function skirt(x, y, z, R, c, a, rate = 1, life = 5.6, o2 = {}) { add(Object.assign({ sheet: 'ring', type: STAND, x, y, z, s0: R, s1: R, r: c[0], g: c[1], b: c[2], a, life: life / rate, mode: 1, rate, fi: .01, fo: .72, er1: .55, mir: rnd() < .5 ? -1 : 1, seed: rnd(), bias: R * .45, gy: y, drag: .5, windK: .55, lean: .10, fr: .5, glow: .16, ax: 0, ay: 0, az: 0, ord: -.3 }, o2)); }
  // 번쩍임 세기: 어두운 장면에서는 노출이 올라가 있으므로 줄인다
  const flashK = () => { const c = U.uSkyCol.value, s2 = U.uSunCol.value, l = (c.x + c.y + c.z) / 3 + (s2.x + s2.y + s2.z) / 3 * .5; return clamp(.32 + l * 1.6, .32, 1); };
  const mix3 = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

  // ---------------------------------------------------------------- 폭발
  function explosion(pos, { size = 1, kind = 'he', ground: gn } = {}) {
    let [x, y, z] = arr(pos); const g0 = heightAt(x, z), s = size, q = Math.sqrt(s), G = GROUND[gn] || ground, air = y - g0 > 1.2, d = dist(x, y, z), gy = air ? y : g0; if (kind === 'he' && (gn || groundName) === 'snow') kind = 'snow'; if (kind === 'he' && gn === 'water') kind = 'water';
    if (kind === 'he' || kind === 'snow') {
      const snow = kind === 'snow', dirt = G.dirt, dust = snow ? GROUND.snow.dust : G.dust;
      const fk = flashK(); lights.add({ x, y: gy + 1.9 * s, z, c: [1, .58, .26], i: 480 * s * s * fk, tau: .075 * q, range: 34 * q }); flashStar(x, gy + .8 * s, z, 1.9 * s, .05, .85); halo(x, gy + 1.2 * s, z, 5 * s, .12, [.60 * fk, .27 * fk, .09 * fk]);
      const wd = rr(.90, 1.12); add({ sheet: 'he', type: STAND, x, y: gy, z, s0: 6 * s * wd, s1: 6 * s * wd, asp: rr(.90, 1.16) / wd, r: dirt[0] * 1.25, g: dirt[1] * 1.25, b: dirt[2] * 1.25, life: 4.3 * q, mode: 1, rate: rr(.9, 1.12) / q, fi: 0, fo: .62, er1: .9, ep: 1.7, em: 1.1, emTau: -.30, fr: snow ? 3 : 1.5, mir: rnd() < .5 ? -1 : 1, seed: rnd(), bias: 3 * s, ax: rr(-1.1, 1.1) * s, ay: 0, az: rr(-1.1, 1.1) * s, gy, drag: .35, windK: .4, lean: .16, glow: .4 });
      skirt(x, gy, z, (snow ? 7.4 : 6.2) * s, mix3(dirt, dust, snow ? .9 : .66), snow ? .95 : .85, 1.15 / q); linger(x, gy, z, 3 * s, 5 * s, mix3(dirt, dust, snow ? .42 : .62), snow ? .55 : .82, 10.5 * q, Math.max(low ? 3 : 6, lod(9, d)), .5 * q); // 흙기둥은 4초 안에 흩어지고, 옆으로 퍼진 먼지 구름이 10초 가까이 남아 흘러간다
      sparks(x, gy + .4, z, lod(11, d), 16 * q, 44 * q, [4.8, 1.75, .42], .42, .55); const tf = p => { puff(p.x, p.y, p.z, { s0: .10 * s, s1: .42 * s, r: dirt[0] * 1.6, g: dirt[1] * 1.6, b: dirt[2] * 1.6, a: .5, life: .9, soft: 0, windK: .6 }); return .035; };
      clods(x, gy, z, lod(34, d), 6 * q, 17 * q, .035 * q, .19 * q, snow && rnd() < .5 ? GROUND.snow.dust : dirt, { trail: low ? 0 : 6, trailFn: tf, land: 7 }); if (snow) clods(x, gy, z, lod(16, d), 5 * q, 12 * q, .04, .16, GROUND.snow.dust, { land: 3 });
      if (!air) decals.ground(x, z, 2.9 * s, 0, snow ? mix3(dirt, GROUND.snow.dust, .12) : mix3(dirt, [.02, .018, .016], .25), 1, rnd() * TAU, rnd(), heightAt); boom(x, gy, z, s);
    } else if (kind === 'grenade') {
      lights.add({ x, y: gy + .7, z, c: [1, .64, .32], i: 90 * s * flashK(), tau: .045, range: 16 }); flashStar(x, gy + .5 * s, z, .85 * s, .045, .9); const c = mix3([.09, .088, .085], G.dust, .35);
      add({ sheet: 'he', type: STAND, x, y: gy, z, s0: 2.2 * s, s1: 2.2 * s, asp: rr(.72, 1.0), r: c[0], g: c[1], b: c[2], life: 4, mode: 1, rate: 1.9, fi: 0, fo: .5, er1: .3, em: 1, emTau: .12, drag: .5, windK: .5, lean: .1, fr: .8, mir: rnd() < .5 ? -1 : 1, seed: rnd(), bias: 1.2 * s, gy, ax: 0, ay: 0, az: 0 });
      skirt(x, gy, z, 2.7 * s, mix3(c, G.dust, .5), .7, 1.9, 5); linger(x, gy, z, 1.1 * s, 1.6 * s, mix3(c, G.dust, .4), .46, 4, lod(4, d), .25); sparks(x, gy + .2, z, lod(8, d), 18, 46, [4.8, 2.1, .6], .22, .5, .014); clods(x, gy, z, lod(12, d), 4, 11, .02, .07, G.dirt, {}); if (!air) decals.ground(x, z, 1.15 * s, 0, G.dirt, .9, rnd() * TAU, rnd(), heightAt); boom(x, gy, z, .32 * s);
    } else if (kind === 'fuel') {
      const fk = flashK(); lights.add({ x, y: gy + 5 * s, z, c: [1, .50, .18], i: 1900 * s * s * fk, tau: .75 * q, range: 90 * q, rise: .12 }); flashStar(x, gy + 1.8 * s, z, 3.2 * s, .055, .8); halo(x, gy + 4.5 * s, z, 12 * s, .75, [.26 * fk, .095 * fk, .024 * fk]);
      add({ sheet: 'fuel', type: STAND, x, y: gy, z, s0: 14 * s, s1: 14 * s, r: .042, g: .038, b: .036, life: 6.8 * q, mode: 1, rate: 1 / 1.2 / q, fi: 0, fo: .25, er1: .95, ep: 2.4, em: 1, fr: .4, mir: rnd() < .5 ? -1 : 1, seed: rnd(), bias: 5 * s, gy, ax: 0, ay: 0, az: 0, drag: .3, windK: .3, lean: .45, glow: .3 });
      skirt(x, gy, z, 11.5 * s, G.dust, .8, .9 / q, 5.6, { glow: .06 }); sparks(x, gy + 1.5, z, lod(20, d), 14 * q, 40 * q, [6.5, 2.7, .7], .9, .5, .03);
      for (let i = 0, n = lod(9, d); i < n; i++) { const a = rnd() * TAU, e = rr(.6, 1.3), v = rr(9, 21) * q; burning([x, gy + 1.5, z], [Math.cos(a) * Math.cos(e) * v, Math.sin(e) * v, Math.sin(a) * Math.cos(e) * v], rr(.7, 1.3) * q); }
      for (let i = 0, n = lod(9, d); i < n; i++) { const a = rnd() * TAU, r = rr(1, 7) * s; puff(x + Math.cos(a) * r, gy + rr(8, 18) * s, z + Math.sin(a) * r, { delay: rr(2.5, 4.4) * q, vy: rr(1, 2.6), vx: Math.cos(a) * rr(.2, 1), vz: Math.sin(a) * rr(.2, 1), drag: .35, windK: .9, s0: rr(3.4, 4.8) * s, s1: rr(7, 11) * s, sp: .7, r: .045, g: .042, b: .040, a: rr(.55, .8), life: rr(6, 9.5) * q, fi: .16, fo: .74, er1: .6, rotV: rr(-.1, .1), soft: 0, bias: 4 * s, fr: .4 }); }
      if (!air) decals.ground(x, z, 5.4 * s, 1, [.010, .009, .008], 1, rnd() * TAU, rnd(), heightAt); fire([x, gy, z], { size: 1.9 * s, life: 16 * q, smoke: .9 * s }); boom(x, gy, z, 2.2 * s);
    } else if (kind === 'ammo') {
      // 탄약 유폭: 첫 폭발 뒤 3초 남짓 크고 작은 알들이 제멋대로 터진다. 불덩이는 셋에 하나, 나머지는 섬광·예광 줄기·검은 연기
      const N = low ? 8 : 14, fk = flashK(); explosion([x, y, z], { size: .62 * s, kind: 'he', ground: gn }); fire([x, gy, z], { size: 1.1 * s, life: 14, smoke: .55 * s });
      for (let i = 0; i < N; i++) later(.12 + 3.3 * ((i + rnd()) / N) ** 1.15, () => { const ox = x + rr(-1.3, 1.3) * s, oy = gy + rr(.4, 1.9) * s, oz = z + rr(-1.3, 1.3) * s, k = (.45 + .85 * rnd() ** 2) * s, ball = i % 3 === 0; lights.add({ x: ox, y: oy + 1, z: oz, c: [1, .68, .36], i: 260 * k * k * fk, tau: .06, range: 30 }); flashStar(ox, oy, oz, 1.7 * k, .05, 1.2); halo(ox, oy, oz, 3.4 * k, .09, [.5 * fk, .24 * fk, .08 * fk]);
        if (ball) add({ sheet: 'fuel', type: STAND, x: ox, y: gy + rr(0, .8), z: oz, s0: 5.2 * k, s1: 5.2 * k, r: .046, g: .042, b: .040, life: 2.3, mode: 1, rate: 2.3, fi: 0, fo: .5, er1: .4, em: 1.05, mir: rnd() < .5 ? -1 : 1, seed: rnd(), bias: 2, gy, ax: rr(-1, 1), ay: 0, az: rr(-1, 1), glow: .3 });
        for (let j = 0; j < (ball ? 1 : 3); j++) puff(ox, oy, oz, { delay: .03 + j * .05, vx: rr(-2.4, 2.4), vy: rr(2.4, 6), vz: rr(-2.4, 2.4), drag: 1.5, s0: .45 * k, s1: rr(1.8, 3) * k, r: .055, g: .051, b: .048, a: .78, life: rr(1.8, 3.4), fi: .02, fo: .7, er1: .5, soft: 0, bias: 1.6, glow: .5 });
        for (let j = 0; j < 5; j++) { const a = rnd() * TAU, e = rr(-.02, 1.25), v = rr(26, 90), dir = [Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)]; streak([ox, oy, oz], [dir[0] * v, dir[1] * v, dir[2] * v], j < 2 && !low); } sparks(ox, oy, oz, 9, 12, 38, [7, 4, 1.6], .5, .5); if (rnd() < .3) burning([ox, oy, oz], [rr(-7, 7), rr(9, 16), rr(-7, 7)], .6 * s); boom(ox, oy, oz, .4 * k); });
      later(3.7, () => { explosion([x, y, z], { size: .9 * s, kind: 'he', ground: gn }); for (let j = 0; j < 14; j++) { const a = rnd() * TAU, e = rr(.1, 1.3), v = rr(30, 95); streak([x, gy + 1, z], [Math.cos(a) * Math.cos(e) * v, Math.sin(e) * v, Math.sin(a) * Math.cos(e) * v], j < 5 && !low); } }); if (!air) decals.ground(x, z, 3.6 * s, 1, [.010, .009, .008], 1, rnd() * TAU, rnd(), heightAt);
    } else if (kind === 'water') {
      const w = GROUND.water.dust; lights.add({ x, y: gy + 1.4, z, c: [1, .7, .42], i: 160 * s * s * flashK(), tau: .05, range: 26 }); flashStar(x, gy + .5 * s, z, 1.6 * s, .05, .6);
      add({ sheet: 'water', type: STAND, x, y: gy, z, s0: 3.6 * s, s1: 3.6 * s, r: w[0], g: w[1], b: w[2], life: 3.6 * q, mode: 1, rate: 1 / q, fi: 0, fo: .3, er1: .3, em: 0, mir: rnd() < .5 ? -1 : 1, seed: rnd(), bias: 2 * s, gy, ax: wind.x * .3, ay: 0, az: wind.z * .3 });
      ring(x, gy, z, 3 * s, w, .7, 1.5 * q, lod(12, d)); linger(x, gy, z, 2.4 * s, 9 * s, w, .30, 4 * q, lod(6, d), .8 * q); for (let i = 0; i < 3; i++) add({ sheet: 'flash', kind: 5, type: FLAT, x, y: gy + .06, z, s0: 1 * s, s1: (6 + i * 2.4) * s, sp: .6, r: w[0], g: w[1], b: w[2], a: .5, life: 3.4 * q, delay: i * .34 + .06, fi: .04, fo: .85, ax: 0, ay: 1, az: 0, bias: .4, mode: 3 }); boom(x, gy, z, .8 * s);
      for (let i = 0, n = lod(16, d); i < n; i++) { const a = rnd() * TAU, e = rr(.9, 1.45), v = rr(8, 17) * q; add({ sheet: pick(PUFFS), x, y: gy + .4, z, vx: Math.cos(a) * Math.cos(e) * v, vy: Math.sin(e) * v, vz: Math.sin(a) * Math.cos(e) * v, grav: 9.8, drag: .35, s0: .06 * s, s1: .30 * s, r: w[0], g: w[1], b: w[2], a: .75, life: rr(1, 2), fi: 0, fo: .5, er1: .5, mode: 0, rot: rnd() * TAU, floor: 2 }); }
    }
  }
  // 불붙은 조각: 포물선으로 날며 불꽃과 검은 연기 꼬리를 남긴다
  function burning(p, v, s = 1) { let tt = 0; beams.add({ x: p[0], y: p[1], z: p[2], vx: v[0], vy: v[1], vz: v[2], len: .035, w: .10 * s, px: 1.1, c: [5.4, 1.9, .42], life: rr(1.3, 2.6), drag: .28, onStep: (b, dt) => { tt -= dt; const h = heightAt(b.x, b.z); if (b.y < h + .1) { b.on = false; if (b.fired) return; b.fired = true; add({ sheet: 'flame', type: STAND, x: b.x, y: h, z: b.z, s0: .3 * s, s1: .12 * s, r: 1, g: 1, b: 1, a: 1, em: 1, mode: 2, fps: 22, f0: rnd() * 30, life: rr(1.5, 4), fi: .05, fo: .4, ax: 0, ay: 0, az: 0, gy: h, bias: .3 }); return; } if (tt <= 0) { tt = low ? .09 : .045; puff(b.x, b.y, b.z, { s0: .10 * s, s1: .75 * s, r: .035, g: .033, b: .031, a: .55, life: rr(.9, 1.7), vy: .6, soft: 0, er1: .4 }); add({ sheet: 'flash', kind: 4, x: b.x, y: b.y, z: b.z, s0: .30 * s, s1: .08 * s, r: 2.4, g: .85, b: .18, life: .16, fi: 0, fo: .8, mode: 3 }); } } }); }
  function streak(p, v, smokeTrail) { let tt = 0; const b = beams.add({ x: p[0], y: p[1], z: p[2], vx: v[0], vy: v[1], vz: v[2], len: .03, w: .035, px: .9, c: pick([[7, 4.2, 1.7], [6, 2.4, .7], [6, 5, 3.4]]), life: rr(.35, 1.1), drag: .9 }); if (smokeTrail) b.onStep = (q, dt) => { tt -= dt; if (tt <= 0) { tt = .028; puff(q.x, q.y, q.z, { s0: .06, s1: .38, r: .33, g: .33, b: .33, a: .42, life: rr(.7, 1.4), soft: 0, er1: .5 }); } }; }

  // ---------------------------------------------------------------- 총구 화염
  function muzzle(pos, dir, size = 1, opt = {}) {
    const p = arr(pos), n = norm(dir), s = size, d = dist(p[0], p[1], p[2]), vx = (cam.x - p[0]) / d, vy = (cam.y - p[1]) / d, vz = (cam.z - p[2]) / d, face = Math.abs(n[0] * vx + n[1] * vy + n[2] * vz), side = Math.sqrt(1 - face * face);
    const k = opt.power ?? 1, L = .042 * Math.max(1, s / 1.4) ** .62, px = 2 * d / (camera.projectionMatrix.elements[5] * 844), big = d < 5 ? Math.min(1, .17 * d / camera.projectionMatrix.elements[5] / (.30 * s)) : Math.max(1, 4.4 * px / (.24 * s)) ** .8; // 먼 총구 불빛은 반지름 4px 쯤으로 키우고, 내 총처럼 코앞이면 화면을 덮지 않게 줄인다
    flashStar(p[0] + n[0] * .10 * s, p[1] + n[1] * .10 * s, p[2] + n[2] * .10 * s, .30 * s * (.62 + .5 * face) * big, L, k); if (side > .22) flashJet(p, n, (.42 + .30 * side) * s * rr(.85, 1.2) * big, L, k * Math.min(1, side * 1.4));
    halo(p[0] + n[0] * .15 * s, p[1] + n[1] * .15 * s, p[2] + n[2] * .15 * s, .55 * s * big, .05, [.40 * k, .18 * k, .055 * k]); lights.add({ x: p[0] + n[0] * .5, y: p[1] + n[1] * .5 + .1, z: p[2] + n[2] * .5, c: [1, .66, .34], i: (opt.light ?? 14) * s * flashK(), tau: .67 * L, range: 14 * Math.max(1, s * .45) });
    if (s >= 3 && opt.smoke !== false) { // 전차포·함포: 앞으로 뿜는 불덩이와 누런 화약 연기
      const m = low ? 3 : 5, r = Math.sqrt(s); for (let i = 0; i < m; i++) { const e = (i + .5) / m, v = (3 + 9 * e) * r; puff(p[0] + n[0] * e * s * .5, p[1] + n[1] * e * s * .5, p[2] + n[2] * e * s * .5, { vx: n[0] * v + rr(-1, 1) * r, vy: n[1] * v + rr(-.3, .9) * r, vz: n[2] * v + rr(-1, 1) * r, drag: 3.2, s0: (.16 + .10 * e) * s, s1: rr(.62, .95) * s, sp: .45, r: .46, g: .425, b: .37, a: .62, life: rr(1.6, 2.6) * r * .6, soft: .5, er1: .5, delay: .02 * i }); }
    } else if (opt.smoke !== false && rnd() < (opt.smokeP ?? .8)) puff(p[0] + n[0] * .5 * s, p[1] + n[1] * .5 * s, p[2] + n[2] * .5 * s, { vx: n[0] * 3.2, vy: n[1] * 3.2 + .35, vz: n[2] * 3.2, drag: 3.4, s0: .12 * s, s1: rr(.7, 1.1) * s, r: .42, g: .42, b: .42, a: .24, life: rr(.8, 1.6), soft: 0, er1: .4 });
  }
  // ---------------------------------------------------------------- 탄착
  const IMPACT = { dirt: [1, .55], mud: [.8, .4], sand: [1.1, .6], snow: [1.15, .75], ice: [.8, .55], stone: [.7, .5], brick: [.75, .6], wood: [.5, .35], tin: [.35, .2], metal: [.35, .2], water: [1.2, .7], cloth: [.4, .3], sandbag: [.8, .55] };
  function impact(pos, normal, material = 'dirt', size = 1) {
    const p = arr(pos), n = norm(normal || [0, 1, 0]), k = IMPACT[material] || IMPACT.dirt, s = size, G = GROUND[material] || (material === 'sandbag' ? GROUND.sand : material === 'tin' || material === 'metal' ? GROUND.stone : ground), up = n[1] > .6, gy = heightAt(p[0], p[2]), soft = material === 'dirt' || material === 'mud' || material === 'snow' || material === 'sand' || material === 'water';
    if (material === 'cloth') return cloth(p, n);
    const X = p[0] + n[0] * .06, Y = p[1] + n[1] * .06, Z = p[2] + n[2] * .06, nk = material === 'water' ? 1 - clamp((flashK() - .34) / .3, 0, 1) : 0, C = nk ? [.80 + 2.0 * nk, .88 + 2.2 * nk, .95 + 2.5 * nk] : G.dust, D = G.dirt; // 밤의 물보라는 달빛을 받아 희게 튄다
    if (soft && up) { add({ sheet: material !== 'water' && rnd() < .5 ? 'spurtA' : 'spurtB', type: STAND, x: p[0], y: p[1], z: p[2], s0: .86 * k[0] * s, s1: .98 * k[0] * s, r: C[0] * .95 + D[0] * .25, g: C[1] * .95 + D[1] * .25, b: C[2] * .95 + D[2] * .25, a: 1, fr: .6, life: rr(.6, .85), fi: 0, fo: .5, er1: .4, mode: 0, mir: rnd() < .5 ? -1 : 1, seed: rnd(), bias: .3, ax: n[0] * .3, ay: 0, az: n[2] * .3, gy: p[1] }); puff(p[0], p[1] + .12 * s, p[2], { delay: .05, s0: .14 * s, s1: rr(.6, .85) * k[1] * 1.5 * s, r: C[0], g: C[1], b: C[2], a: .42, life: rr(.9, 1.5), vy: rr(.2, .5), drag: 2, soft: 2.5, er1: .5, bias: .3 }); clods(p[0], p[1], p[2], 5, 2, 5.5, .008 * s, .03 * s, D, {}); }
    else { for (let i = 0; i < 3; i++) { const v = i ? rr(1.2, 3) : rr(4, 6); puff(X, Y, Z, { vx: n[0] * v + rr(-.5, .5), vy: n[1] * v + rr(-.2, .7), vz: n[2] * v + rr(-.5, .5), drag: 5, s0: .07 * s, s1: rr(.42, .7) * k[1] * 1.9 * s, sp: .42, r: C[0], g: C[1], b: C[2], a: i ? .72 : .5, life: rr(.55, 1.05), soft: 0, er1: .5, bias: .25 }); } for (let i = 0; i < 5; i++) debris.add({ rnd, x: X, y: Y, z: Z, vx: n[0] * rr(1.5, 5) + rr(-1.6, 1.6), vy: n[1] * rr(1.5, 5) + rr(-.3, 2.6), vz: n[2] * rr(1.5, 5) + rr(-1.6, 1.6), sx: rr(.006, .022) * s * (material === 'wood' ? 3.2 : 1), sy: rr(.006, .016) * s * (material === 'wood' ? .5 : 1), sz: rr(.006, .02) * s, spin: rr(8, 26), c: D, life: 1.6, keep: .3 }); }
    if (material === 'metal' || material === 'tin' || (material === 'stone' && rnd() < .35)) { flashStar(X, Y, Z, .16 * s, .045, .9); for (let i = 0; i < 7; i++) { const v = rr(5, 17); beams.add({ x: X, y: Y, z: Z, vx: (n[0] + rr(-.8, .8)) * v, vy: (n[1] + rr(-.5, .9)) * v, vz: (n[2] + rr(-.8, .8)) * v, len: .02, w: .006, px: .6, c: [7, 4.2, 1.7], life: rr(.12, .34), drag: 2 }); } }
    if (material === 'water') { add({ sheet: 'flash', kind: 5, type: FLAT, x: p[0], y: p[1] + .03, z: p[2], s0: .15, s1: 1.25 * s, r: C[0], g: C[1], b: C[2], a: .55, life: 1.1, fi: 0, fo: .9, ax: 0, ay: 1, az: 0, mode: 3 }); return; }
    if (up && soft) decals.ground(p[0], p[2], .16 * s, material === 'snow' ? 3 : 1, mix3(D, [.03, .026, .022], .4), .8, rnd() * TAU, rnd(), heightAt); else decals.mark([p[0], p[1], p[2]], n, (material === 'metal' || material === 'tin' ? .05 : .11) * s, material === 'metal' || material === 'tin' ? [.35, .35, .36] : mix3(D, C, .5), .95, rnd());
  }
  // 옷에 맞은 먼지와 실오라기. 피는 그리지 않는다.
  function cloth(pos, dir) { const p = arr(pos), n = norm(dir || [0, 0, 1]); for (let i = 0; i < 3; i++) puff(p[0], p[1], p[2], { vx: n[0] * rr(.4, 1.6) + rr(-.5, .5), vy: rr(0, .9), vz: n[2] * rr(.4, 1.6) + rr(-.5, .5), drag: 3.6, s0: .08, s1: rr(.42, .72), r: .34, g: .305, b: .25, a: .72, life: rr(.55, 1.05), soft: 0, er1: .45, bias: .35 }); for (let i = 0; i < 7; i++) debris.add({ rnd, x: p[0], y: p[1], z: p[2], vx: n[0] * rr(.5, 2.5) + rr(-1, 1), vy: rr(.2, 2), vz: n[2] * rr(.5, 2.5) + rr(-1, 1), sx: rr(.008, .02), sy: .002, sz: rr(.004, .009), spin: rr(4, 14), c: [.25, .23, .18], life: 1.3, drag: 3.2, bounce: 0, keep: .2 }); }

  // ---------------------------------------------------------------- 예광탄
  function tracer(from, dir, { speed = 820, color = 'us', life = 1.1, len = .024, w = .06, a = 1 } = {}) { const p = arr(from), n = norm(dir), c = Array.isArray(color) ? color : TRACER[color] || TRACER.us; return beams.add({ x: p[0], y: p[1], z: p[2], vx: n[0] * speed, vy: n[1] * speed, vz: n[2] * speed, len, w, px: 2.5, c, a, life, grav: 9.8, drag: .35 }); }

  // ---------------------------------------------------------------- 오래 남는 것: 손잡이(handle)
  function handle(h) { h.on = true; h.t = 0; h.k = 1; h.stop = (fade = 1.2) => { h.end = h.t + fade; h.fade = fade; h.stopping = true; }; h.move = p => { [h.x, h.y, h.z] = arr(p); }; handles.add(h); return h; }
  // dark: 0 흰 연막 … .3 회색 … 1 기름 타는 검은 연기. life 가 짧으면(12초 이하) 기둥 대신 뭉치 몇 개가 피어나 흘러간다.
  const smokeCol = k => { const a = Math.min(.30, .70 * Math.exp(-3.55 * clamp(k, 0, 1))); // 흰 연막도 흐린 하늘보다 밝게 타지 않게
    return [a, a * .99, a * (1.01 - .06 * k)]; }, NOH = { on: false, stop() { }, move() { } };
  function smokeBurst(x, y, z, s, c, life) { const n = s < .5 ? 1 : low ? 1 : 2, big = s > .5; for (let i = 0; i < n; i++) puff(x + rr(-.7, .7) * s * i, y + rr(.2, .6) * s, z + rr(-.7, .7) * s * i, { vx: rr(-.3, .3) * Math.sqrt(s), vy: rr(.25, .6) * Math.sqrt(s) + (big ? .1 : .25), vz: rr(-.3, .3) * Math.sqrt(s), drag: .8, windK: .85, s0: s * (big ? 1.0 : .7), s1: s * rr(2.3, 3.1), sp: .55, r: c[0], g: c[1], b: c[2], a: big ? .86 : .34, life: life * rr(.85, 1.2), fi: .10, fo: .62, er1: .5, rotV: rr(-.12, .12), soft: big ? .5 : 0, bias: s * .6, gy: heightAt(x, z) - .1 }); return NOH; }
  function smoke(pos, { size = 1, dark = 1, life = 1e9 } = {}) {
    const [x, y, z] = arr(pos), c = smokeCol(dark), s = size; if (life <= 12) return smokeBurst(x, y, z, s, c, life); const h = handle({ x, y, z, life, kind: 'smoke', tt: 0 });
    const mk = (k, f, m) => add({ sheet: 'column', type: STAND, x, y: y - .2 * s, z, s0: 4.2 * s * k, s1: 4.2 * s * k, r: c[0], g: c[1], b: c[2], a: 0, em: 0, mode: 2, fps: 7.5 / Math.sqrt(s), f0: f, life: 1e9, fi: 0, fo: 0, mir: m, seed: rnd(), bias: 1.5 * s, own: h, gy: y }); h.q = [mk(1, rnd() * 32, 1)];
    h.step = dt => { h.size = s; for (const p of h.q) if (p && p.own === h) { p.x = h.x; p.y = h.y - .2 * s; p.z = h.z; p.a = .98 * h.k * Math.min(1, h.t / 2.5); const H = 16 * s, w = 5.5 / Math.sqrt(s); p.ax = wind.x * H / w * .55; p.az = wind.z * H / w * .55; p.ay = 0; } h.tt -= dt; if (h.tt <= 0 && h.t > 1.6 && h.k > .5 && !h.stopping) { // 꼭대기가 흩어지는 자리에서 큰 뭉치가 이어 피어나 바람을 타고 흐른다
        h.tt = (low ? 1.3 : .8) * Math.sqrt(s) * rr(.8, 1.2); const f = rr(.50, .70), H = 16.8 * s * f, w = 5.5 / Math.sqrt(s), kk = Math.pow(f, 1.5), m = rr(1.1, 1.5);
        puff(h.x + wind.x * 16 * s / w * .55 * kk + rr(-1.2, 1.2) * s, h.y + H, h.z + wind.z * 16 * s / w * .55 * kk + rr(-.8, .8) * s, { vy: 3.4 * Math.sqrt(s), drag: .22, windK: .95, vx: wind.x * .8, vz: wind.z * .8, s0: rr(3.2, 4.1) * s, s1: rr(7, 9.2) * s, sp: .8, r: c[0] * m + .008, g: c[1] * m + .008, b: c[2] * m + .009, a: rr(.66, .84), life: rr(6.5, 9), fi: .06, fo: .72, er1: .62, ep: 1.6, rotV: rr(-.12, .12), soft: 0, bias: 2, fr: .4 }); } };
    h.done = () => { for (const p of h.q) if (p && p.own === h) parts.kill(p); }; return h;
  }
  function fire(pos, { size = 1, life = 1e9, smoke: sm, light = true } = {}) {
    if (sm === undefined && size >= 1.2 && life > 20) sm = .5 * size; // 크게 오래 타는 불(부서진 차량·건물)은 검은 연기 기둥을 함께 세운다
    const [x, y, z] = arr(pos), s = size, h = handle({ x, y, z, life, kind: 'fire', tt: 0 }), N = low ? 2 : 3; h.q = [];
    for (let i = 0; i < N; i++) { const p = add({ sheet: 'flame', type: STAND, x, y, z, s0: s * rr(.8, 1.05) * (i ? .72 : 1), s1: s * (i ? .72 : 1), r: .2, g: .19, b: .18, a: 0, er0: .12, er1: .12, em: 1, mode: 2, fps: rr(20, 25) / Math.sqrt(Math.max(s, .5)), f0: rnd() * 32, life: 1e9, fi: 0, fo: 0, mir: i % 2 ? -1 : 1, seed: rnd(), bias: .5 + 1.2 * s, own: h, gy: y, glow: 0 }); if (p) { p.ox = i ? rr(-.7, .7) * s : 0; p.oz = i ? rr(-.5, .5) * s : 0; } h.q.push(p); }
    h.l = light ? lights.add({ x, y: y + 1.1 * s, z, c: [1, .50, .18], i: 0, tau: 0, life: 1e9, range: 26 * Math.sqrt(s), flick: .55 }) : null; if (sm) h.smoke = smoke([x, y + .5 * s, z], { size: sm === true ? s * .6 : sm, dark: 1 }); 
    h.step = dt => { const k = h.k * Math.min(1, h.t / .6), fk = flashK(); for (const p of h.q) if (p && p.own === h) { p.x = h.x + p.ox; p.y = h.y - .1 * s; p.z = h.z + p.oz; p.a = k * (p.ox ? .62 : .92); p.em = (.62 + .36 * fk) * (.6 + .4 * k); p.ax = wind.x * .22 * s; p.az = wind.z * .22 * s; p.ay = 0; } if (h.l) { h.l.x = h.x; h.l.y = h.y + 1.7 * s; h.l.z = h.z; h.l.i = 120 * s * s * k * (.45 + .55 * fk); } if (h.smoke) h.smoke.move([h.x, h.y + .5 * s, h.z]); if (sm === undefined && k > .25 && (h.ts = (h.ts || 0) - dt) <= 0) { h.ts = (low ? .34 : .2) * Math.sqrt(s); puff(h.x + rr(-.3, .3) * s, h.y + 1.5 * s, h.z, { vy: rr(1.5, 2.3) * Math.sqrt(s), drag: .55, windK: .9, s0: .28 * s, s1: rr(1.0, 1.5) * s, r: .034, g: .032, b: .031, a: .55 * k, life: rr(1.6, 2.6), fi: .12, fo: .65, er1: .5, soft: 0, bias: .8 * s, glow: .25 }); } h.tt -= dt; if (h.tt <= 0 && k > .3) { h.tt = rr(.12, .4) / s; add({ sheet: 'flash', kind: 4, x: h.x + rr(-.6, .6) * s, y: h.y + rr(.4, 1.4) * s, z: h.z + rr(-.4, .4) * s, vx: rr(-.5, .5), vy: rr(1.6, 3.6), vz: rr(-.5, .5), windK: .8, drag: .5, s0: .035, s1: .012, r: 7, g: 2.5, b: .6, life: rr(1, 2.4), fi: .02, fo: .4, mode: 3 }); } };
    h.done = () => { for (const p of h.q) if (p && p.own === h) parts.kill(p); if (h.l) h.l.on = false; if (h.smoke) h.smoke.stop(4); }; return h;
  }
  // 움직이는 것의 꼬리: h.move(pos) 를 매 프레임 부른다. kind 'rocket'|'shell'|'burning'|'tracks'
  function trail(kind = 'rocket', { size = 1, ground: gn } = {}) {
    const h = handle({ x: 0, y: 0, z: 0, life: 1e9, kind: 'trail', first: true, px: 0, py: 0, pz: 0, acc: 0 }), s = size; if (kind === 'rocket') h.l = lights.add({ x: 0, y: 0, z: 0, c: [1, .7, .4], i: 0, tau: 0, life: 1e9, range: 22, flick: .3 });
    h.move = p => { const a = arr(p); if (h.first) { h.px = a[0]; h.py = a[1]; h.pz = a[2]; h.first = false; } [h.x, h.y, h.z] = a; };
    h.step = dt => { if (h.first) return; const dx = h.x - h.px, dy = h.y - h.py, dz = h.z - h.pz, L = Math.hypot(dx, dy, dz); if (h.l) { h.l.x = h.x; h.l.y = h.y; h.l.z = h.z; h.l.i = h.stopping ? 0 : 160 * s; } if (h.stopping || L < 1e-4) return; const G = GROUND[gn] || ground, gap = kind === 'tracks' ? .9 * s : kind === 'burning' ? .5 : low ? 3.2 : 2.2; h.acc += L; let n = 0; while (h.acc > gap && n++ < 24) { h.acc -= gap; const k = h.acc / L, x = h.x - dx * k, y = h.y - dy * k, z = h.z - dz * k; if (kind === 'tracks') puff(x + rr(-.8, .8) * s, y + .25, z + rr(-.4, .4), { s0: .3 * s, s1: rr(1.2, 2) * s, r: G.dust[0], g: G.dust[1], b: G.dust[2], a: .30, life: rr(1.2, 2.6), vy: rr(.3, .9), soft: 1.4, er1: .4, bias: .8 }); else if (kind === 'burning') puff(x, y, z, { s0: .15 * s, s1: .9 * s, r: .04, g: .038, b: .036, a: .5, life: rr(1, 2), vy: .7, soft: 0, er1: .4 }); else { const l = 1 / L; puff(x, y, z, { type: STREAK, ax: dx * l, ay: dy * l, az: dz * l, len: gap * 1.15, s0: .10 * s, s1: rr(.45, .7) * s, sp: .45, r: .50, g: .50, b: .49, a: kind === 'shell' ? .16 : .50, life: rr(1.5, 2.6), soft: 0, er1: .40, fi: .01, fo: .8, vx: rr(-.15, .15), vy: rr(0, .25), vz: rr(-.15, .15), drag: .3, windK: .5 }); } }
      if (kind === 'rocket') { { const l = 1 / L; flashStar(h.x, h.y, h.z, .26 * s, .03, 1); flashJet([h.x, h.y, h.z], [-dx * l, -dy * l, -dz * l], 1.5 * s, .03, 1, .8); } halo(h.x, h.y, h.z, 1.3 * s, .03, [1.1, .55, .2]); } h.px = h.x; h.py = h.y; h.pz = h.z; };
    h.done = () => { if (h.l) h.l.on = false; }; return h;
  }
  // 바주카·무반동총 뒤 화염. dir = 불꽃이 나가는 쪽(뒤쪽)
  function backblast(pos, dir, size = 1) { const p = arr(pos), n = norm(dir), s = size, gy = heightAt(p[0], p[2]); lights.add({ x: p[0] + n[0], y: p[1], z: p[2] + n[2], c: [1, .66, .34], i: 120 * s * flashK(), tau: .06, range: 24 }); flashJet(p, n, 2.9 * s, .07, 1); flashJet(p, n, 1.8 * s, .09, 1, 1.5); flashStar(p[0], p[1], p[2], .5 * s, .06, 1);
    // 뒤로 뿜는 연기: 먼저 길게 뻗는 줄기, 뒤이어 뭉게뭉게
    for (let i = 0, N = low ? 2 : 4; i < N; i++) { const L = (2.2 + i * .9) * s, dx = n[0] + rr(-.10, .10), dy = n[1] + rr(-.05, .10), dz = n[2] + rr(-.10, .10); puff(p[0] + dx * L * .55, p[1] + dy * L * .55, p[2] + dz * L * .55, { type: STREAK, ax: dx, ay: dy, az: dz, vx: dx * 9, vy: dy * 9, vz: dz * 9, drag: 4, len: L * .62, s0: .22 * s, s1: (.8 + i * .2) * s, sp: .4, r: .44, g: .42, b: .39, a: .46, life: rr(1, 1.7), soft: 0, er1: .5, fi: .01, fo: .8, bias: .6 }); }
    for (let i = 0, N = low ? 5 : 10; i < N; i++) { const v = rr(8, 26), sp = .22; puff(p[0] + n[0] * rr(.8, 3) * s, p[1] + n[1] * rr(.8, 3) * s, p[2] + n[2] * rr(.8, 3) * s, { delay: rr(0, .06), vx: (n[0] + rr(-sp, sp)) * v, vy: (n[1] + rr(-sp, sp) * .6) * v, vz: (n[2] + rr(-sp, sp)) * v, drag: 4.4, s0: .4 * s, s1: rr(1.5, 2.7) * s, sp: .45, r: .44, g: .42, b: .39, a: .34, life: rr(1.4, 3), er1: .4, soft: .7, bias: .6 }); } if (p[1] - gy < 2.4) ring(p[0] + n[0] * 1.6 * s, gy, p[2] + n[2] * 1.6 * s, 1.9 * s, ground.dust, .5, 2.2, low ? 6 : 10); sparks(p[0] + n[0] * .5, p[1], p[2] + n[2] * .5, 8, 8, 26, [6, 3, 1], .3, .5, .012); }
  function dust(pos, size = 1, gn) { const [x, y, z] = arr(pos), G = GROUND[gn] || ground, big = size >= 1.8, c = G.dust; if (big) skirt(x, heightAt(x, z), z, 2.5 * size, c, .75, 1.3 / Math.sqrt(size / 2), 5);
    for (let i = 0, n = low ? 3 : big ? 6 : 4; i < n; i++) puff(x + rr(-.4, .4) * size, y + rr(.1, .5) * size, z + rr(-.4, .4) * size, { s0: .3 * size, s1: rr(1, 1.7) * size, r: c[0], g: c[1], b: c[2], a: big ? .6 : .42, life: rr(1.2, 2.6) * (big ? Math.sqrt(size) : 1), vx: rr(-.8, .8) * size, vy: rr(.3, 1.1) * size, vz: rr(-.8, .8) * size, drag: 2.2, soft: 1.2 / size, er1: .45, bias: .5 * size }); }
  function splash(pos, size = 1) { const p = arr(pos); impact([p[0], p[1], p[2]], [0, 1, 0], 'water', size); }

  // ---------------------------------------------------------------- 낙하산 조명탄
  function flare(pos, { life = 42, power = 1, launch = false, color = [1, .93, .78] } = {}) {
    const [x, y, z] = arr(pos), h = handle({ x, y, z, life, kind: 'flare', tt: 0, ph: rnd() * TAU, ph2: rnd() * TAU, light: { pos: new V3(x, y, z), color, intensity: 0 } }); h.y0 = y; h.wait = launch ? 1.1 : 0; if (launch) { const g = heightAt(x, z), t = 1.1; beams.add({ x, y: g + 1, z, vx: 0, vy: (y - g) / t + 4.9 * t, vz: 0, len: .05, w: .05, px: 1.1, c: [5, 3.4, 1.6], life: t, drag: 0 }); }
    h.core = add({ sheet: 'flash', kind: 4, x, y, z, s0: .7, s1: .7, r: 40, g: 36, b: 28, a: 0, life: 1e9, fi: 0, fo: 0, mode: 3, own: h, ord: 2 }); h.hal = add({ sheet: 'flash', kind: 4, er0: 1, er1: 1, x, y, z, s0: 24, s1: 24, r: .85, g: .74, b: .56, a: 0, life: 1e9, fi: 0, fo: 0, mode: 3, own: h, ord: 1 });
    h.step = dt => { const t = h.t - h.wait; if (t < 0) { h.x = x; return; } const fall = 2.6, sw = .10 * Math.sin(t * 1.9 + h.ph) + .035 * Math.sin(t * 3.3 + h.ph2), sw2 = .08 * Math.cos(t * 1.7 + h.ph2); const px = x + wind.x * .55 * t, pz = z + wind.z * .55 * t, py = h.y0 - fall * t; h.x = px + Math.sin(sw) * 9; h.y = py - Math.cos(sw) * 2; h.z = pz + Math.sin(sw2) * 9; const g = heightAt(h.x, h.z); if (h.y < g + 1 && !h.stopping) h.stop(1.5);
      const k = h.k * Math.min(1, t / .5) * (1 + .5 * Math.exp(-t * 5)) * (.93 + .05 * Math.sin(t * 31) + .06 * Math.sin(t * 17.3 + 1)) * clamp((h.life - h.t) / 4, 0, 1); h.light.pos.set(h.x, h.y, h.z); h.light.intensity = k * power; if (h.core && h.core.own === h) { Object.assign(h.core, { x: h.x, y: h.y, z: h.z, a: k }); } if (h.hal && h.hal.own === h) Object.assign(h.hal, { x: h.x, y: h.y, z: h.z, a: k * .55 });
      h.tt -= dt; if (h.tt <= 0 && k > .1) { h.tt = low ? .5 : .24; puff(h.x, h.y + .6, h.z, { vy: .8, vx: wind.x * .6, vz: wind.z * .6, drag: .5, s0: .35, s1: 3.4, r: .62, g: .62, b: .60, a: .34, life: 7, fi: .05, fo: .7, er1: .4, soft: 0, glow: 1 }); if (rnd() < .6) add({ sheet: 'flash', kind: 4, x: h.x, y: h.y - .3, z: h.z, vy: -1, grav: 5, s0: .10, s1: .03, r: 12, g: 9, b: 5, life: rr(.5, 1.3), fi: 0, fo: .5, mode: 3 }); } };
    h.done = () => { h.light.intensity = 0; flares = flares.filter(f => f !== h); if (h.core) parts.kill(h.core); if (h.hal) parts.kill(h.hal); }; flares.push(h); return h;
  }
  // 조명탄이 떠 있으면 그림자를 드리우는 해(달)빛을 조명탄 쪽으로 돌린다: 그림자가 흔들리며 돈다
  const key = { k: 0, dir: new V3(0, 1, 0), color: [1, 1, 1], intensity: 0 };
  function flareKey() {
    let w = 0; tmp.set(0, 0, 0); for (const f of flares) { const i = f.light.intensity; if (i <= 0) continue; w += i; tmp.addScaledVector(f.light.pos, i); } key.k = clamp(w, 0, 1.6); if (w > 0) { tmp.multiplyScalar(1 / w); const fx = cam.x + cam.dx * 55, fz = cam.z + cam.dz * 55; key.dir.set(tmp.x - fx, tmp.y - heightAt(fx, fz), tmp.z - fz); const d2 = key.dir.lengthSq(); key.dir.normalize(); key.color = flares[0].light.color; key.intensity = w * 1.35 * 6400 / (d2 + 1600); } else key.intensity = 0;
    if (o.applySun === false || !sunLight) return; if (key.k > .01) { if (!sunBase) sunBase = { p: sunLight.position.clone().sub(sunLight.target ? sunLight.target.position : new V3()).normalize(), i: sunLight.intensity, c: sunLight.color.clone() }; const m = clamp(key.k * 1.4, 0, 1), L = Math.max(sunLight.position.distanceTo(sunLight.target ? sunLight.target.position : new V3()), 1); tmp.copy(sunBase.p).lerp(key.dir, m).normalize().multiplyScalar(L); sunLight.position.copy(tmp); if (sunLight.target) sunLight.position.add(sunLight.target.position); sunLight.intensity = sunBase.i * (1 - m) + key.intensity * m; sunLight.color.setRGB(sunBase.c.r * (1 - m) + key.color[0] * m, sunBase.c.g * (1 - m) + key.color[1] * m, sunBase.c.b * (1 - m) + key.color[2] * m); }
    else if (sunBase) { sunLight.position.copy(sunBase.p).multiplyScalar(100); if (sunLight.target) sunLight.position.add(sunLight.target.position); sunLight.intensity = sunBase.i; sunLight.color.copy(sunBase.c); sunBase = null; }
  }
  // 낮게 깔린 안개 덩어리. k 0 이면 걷힌다
  let mistH = null; function mist(k = .5, { near = 28, far = 110, y = 1.6, color } = {}) { if (mistH) { mistH.stop(3); mistH = null; } if (!k) return null; const c = color || [.62, .65, .68], h = handle({ x: 0, y: 0, z: 0, life: 1e9, kind: 'mist' }), N = low ? 6 : 12; h.q = []; for (let i = 0; i < N; i++) { const p = puff(0, 0, 0, { s0: 1, s1: 1, r: c[0], g: c[1], b: c[2], a: 0, life: 1e9, fi: 0, fo: 0, mode: 3, f0: 6 + (rnd() * 8 | 0), own: h, drag: 0, windK: 0, soft: .28, asp: .38, rot: 0, er1: 0, glow: .10 }); if (p) { p.u = rnd(); p.w = rr(-1, 1); p.sz = rr(9, 18); h.q.push(p); } }
    h.step = dt => { const zk = camera.projectionMatrix.elements[5] > 4.2 ? .3 : 1; for (const p of h.q) if (p.own === h) { const d = near + (far - near) * p.u; p.w += (wind.x * -cam.dz + wind.z * cam.dx) * dt * .25 / (d * .6); if (p.w > 1.15) p.w = -1.15; if (p.w < -1.15) p.w = 1.15; const w = p.w * d * .55; p.x = cam.x + cam.dx * d - cam.dz * w; p.z = cam.z + cam.dz * d + cam.dx * w; p.gy = heightAt(p.x, p.z) - .5; p.y = p.gy + y + p.sz * .12; p.s0 = p.s1 = p.sz * (.6 + d / 90); p.a = k * h.k * zk * .34 * clamp(1.15 - Math.abs(p.w), 0, .25) * 4; } }; // 조준경 안에서는 표적이 또렷하도록 옅게
     h.done = () => { for (const p of h.q) if (p.own === h) parts.kill(p); }; return mistH = h; }
  // 총알이 스쳐 간 자리(세계 좌표 한 점과 진행 방향)
  const pv = new V3(), pw = new V3(); function nearMiss(point, dir, k = 1) { const p = arr(point), n = norm(dir); pv.set(p[0], p[1], p[2]).project(camera); pw.set(p[0] + n[0], p[1] + n[1], p[2] + n[2]).project(camera); const x = clamp(pv.x * .5 + .5, .1, .9), y = clamp(pv.y * .5 + .5, .1, .9); { const a = U.uSkyCol.value; screen.u.uAir.value.set(a.x * 1.5 + .05, a.y * 1.5 + .05, a.z * 1.5 + .05); } screen.addNear(x, y, Math.atan2((pw.y - pv.y) * U.uRes.value.y / U.uRes.value.x, pw.x - pv.x), k); shake.add(.12 * k, 1, rnd() * 6); }

  // ---------------------------------------------------------------- 매 프레임
  function update(dt) {
    if (!alive) return; dt = clamp(dt, 0, .1); time += dt; atlas.clock = time; camera.updateMatrixWorld(); const e = camera.matrixWorld.elements; cam.x = e[12]; cam.y = e[13]; cam.z = e[14]; cam.dx = -e[8]; cam.dy = -e[9]; cam.dz = -e[10];
    lightsT -= dt; flareKey(); readLights(); if (lightsT <= 0) { lightsT = 1; if (!flares.length) bakeSun(o.viewDir); }
    for (let i = timers.length - 1; i >= 0; i--) { const t = timers[i]; t.t -= dt; if (t.t <= 0) { timers.splice(i, 1); t.fn(); } }
    for (const h of handles) { h.t += dt; if (!h.stopping && h.t >= h.life - 1.5 && h.life < 1e8) h.stop(1.5); if (h.stopping) { h.k = clamp((h.end - h.t) / h.fade, 0, 1); if (h.t >= h.end) { handles.delete(h); h.on = false; if (h.done) h.done(); continue; } } if (h.step) h.step(dt); }
    lights.update(dt, cam); env.flash.copy(lights.flash); parts.update(dt, cam, wind, lights.glow, heightAt); debris.update(dt, heightAt, cam); beams.shutter = fx.shutter; beams.update(dt); weather.update(dt, cam, wind, env, heightAt, rnd); shake.update(dt); screen.update(dt);
  }
  const fx = {
    shutter: 1,                       // 0~1: 느린 화면에서 예광탄 줄기의 길이와 굵기를 줄인다(엔진이 넣는다)
    group, explosion, muzzle, impact, cloth, tracer, smoke, fire, trail, backblast, dust, splash, flare, mist, nearMiss, update, shake, screen, key, GROUND,
    // 바람: dir = 부는 방향(라디안, 0 = +X, π/2 = +Z) 또는 [x,z]·[x,y,z] 벡터
    wind(dir, speed = 3) { if (Array.isArray(dir)) { const vx = dir[0], vz = dir.length > 2 ? dir[2] : dir[1], l = Math.hypot(vx, vz) || 1; wind.x = vx / l * speed; wind.z = vz / l * speed; } else { wind.x = Math.cos(dir) * speed; wind.z = Math.sin(dir) * speed; } },
    weather(type, k = 1) { weather.set(type, k); },
    // 장소가 바뀔 때: {ground:'dirt'|'mud'|'snow'|'sand'|'stone'|'burnt', heightAt, sun, hemi, ambient:[r,g,b], viewDir:[x,y,z]}
    setScene(p = {}) { if (p.ground) { groundName = p.ground; ground = GROUND[p.ground] || GROUND.dirt; } if (p.dirt) ground = { ...ground, dirt: p.dirt }; if (p.dust) ground = { ...ground, dust: p.dust }; if (p.heightAt) groundAt = p.heightAt; if (p.sun) { sunLight = p.sun; sunBase = null; } if (p.hemi) hemi = p.hemi; if (p.ambient !== undefined) amb = p.ambient; if (p.viewDir) o.viewDir = arr(p.viewDir); if (p.wind) fx.wind(p.wind.dir, p.wind.speed); readLights(); bakeSun(o.viewDir); return fx; },
    preload(list) { const L = []; for (const n of list) for (const s of PRELOAD[n] || [n]) { const q = atlas.need(s); if (q) L.push(q.pack.loading); } return Promise.all(L); },
    clear() { parts.clear(); debris.clear(); beams.clear(); lights.clear(); decals.clear(); shake.clear(); timers.length = 0; for (const h of handles) { h.on = false; if (h.done) h.done(); } handles.clear(); flares.length = 0; weather.set(null); weather.k = 0; screen.clear(); },
    stats() { return { particles: parts.drawn, alive: parts.live.length, debris: debris.mesh.count, beams: beams.items.length, area: +parts.area.toFixed(2), draws: [decals.mesh, debris.mesh, parts.mesh, beams.mesh, weather.drops, weather.veil, weather.splash, screen.mesh].filter(m => m.visible).length, handles: handles.size }; },
    again() { atlas.again(); },   // 그림 기억을 돌려받은 뒤
    dispose() { alive = false; fx.clear(); scene.remove(group); for (const m of [parts, debris, beams, decals, weather, lights, screen, atlas]) m.dispose(); },
    _: { atlas, parts, debris, beams, decals, weather, lights, U, cam, wind, rnd, puff, add },
  };
  if (o.wind) fx.wind(o.wind.dir ?? 0, o.wind.speed ?? 3); if (o.ground) fx.setScene({ ground: o.ground }); readLights(); { camera.updateMatrixWorld(); const e = camera.matrixWorld.elements; cam.dx = -e[8]; cam.dy = -e[9]; cam.dz = -e[10]; bakeSun(o.viewDir); }
  fx.ready = fx.preload(o.preload || ['base', 'he', 'fire']); return fx;
}
// 이름 → 필요한 그림들
const PRELOAD = { base: ['flash', 'jet', 'ring', 'puffA', 'puffB', 'puffC', 'puffD', 'spurtA', 'spurtB'], he: ['he'], grenade: ['he'], snow: ['he'], fuel: ['fuel', 'flame', 'column'], ammo: ['he', 'fuel', 'flame', 'column'], fire: ['flame'], smoke: ['column'], water: ['water'] };
