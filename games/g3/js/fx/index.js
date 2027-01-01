// 무예·전투 효과의 입구. createFX() 하나로 모두 쓴다. 약속은 spec/status/g3fx.md
import { createCore, TAU } from './core.js';
import { createParticles, CELL } from './particles.js';
import { createFlames } from './flames.js';
import { createBursts } from './bursts.js';
import { createImpacts } from './impacts.js';
import { createSlashes } from './slash.js';
import { createDecals } from './decals.js';
import { createBolts } from './bolts.js';
import { createSolids } from './solids.js';
import { createSwords } from './swords.js';
import { createTornado } from './tornado.js';
import { createRibbons } from './ribbons.js';
import { createClones } from './clones.js';
import { createScreen } from './screen.js';
import { createWeather } from './weather.js';
import { createCombat } from './combat.js';
import { SKILLS } from './skills/index.js';
import { warmMask } from './skills/ultimate.js';
import * as toon from '../core/toon.js';
import { KIT } from '../data/kit.js'; import './skills_muin/ramps.js'; /* kit */
export { SCREEN_GLSL } from './screen.js';

// 자동 전투·화면이 읽는 기술 정보(이름·속성·동작·사거리·맞기까지 시간)
export const SKILL_FX = Object.fromEntries(Object.entries(SKILLS).map(([id, s]) => [id, s.meta]));

// 밖에서 기술을 더 넣거나 같은 id 를 갈아 끼운다(새 주인공). map = { id: { meta, run(k, cast, opts) } }
// meta 는 적은 것만 바뀌고 나머지는 옛 기술 그대로. run 이 cast.hit() 을 한 번도 부르지 않으면 엔진이 skills.js 의 hits 를 쓴다.
// 돌려주는 함수를 부르면 원래 기술로 되돌아간다.
export function registerSkills(map) {
  const old = {};
  for (const [id, s] of Object.entries(map || {})) {
    if (typeof s?.run !== 'function') { console.warn('registerSkills: run 이 없습니다', id); continue; }
    old[id] = SKILLS[id] || null; SKILLS[id] = { ...s, meta: { name: id, dur: 1, wind: .3, range: 4, r: 4, kind: 'around', ...old[id]?.meta, ...s.meta } }; SKILL_FX[id] = SKILLS[id].meta;
  }
  return () => { for (const [id, s] of Object.entries(old)) if (s) { SKILLS[id] = s; SKILL_FX[id] = s.meta; } else { delete SKILLS[id]; delete SKILL_FX[id]; } };
}

/* 이름 → 받아 둔 효과 그림(약속). 전장을 그리는 그리개는 하나뿐이라 전투가 바뀌어도 그대로 쓴다 */
const KEPT = new Map();
export async function createFX({ THREE, scene, camera, renderer = null, quality = 'high', heightAt = null, bounds = { x0: -40, x1: 40, z0: -40, z1: 40 }, base = new URL('../../assets/fx/', import.meta.url).href }) {
  const core = createCore(THREE, { quality }), U = core.U; U.uSoil = toon.G.uSoil; U.uSee = toon.SEE; scene.add(core.group); if (heightAt) core.setGround(heightAt, bounds);
  // 그림 불러오기(실패해도 빈 그림으로 계속 간다)
  const tune = (t, o) => { t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.wrapS = t.wrapT = o.tile ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = o.aniso || 1; return t; };
  const load = (name, o = {}) => new Promise((ok) => new THREE.TextureLoader().load(base + name, (t) => ok(tune(t, o)), undefined, () => { console.warn('효과 그림 없음', name); ok(null); }));
  // 판 하나의 세 칸(R·G·B)에는 저마다 다른 그림이 들어 있다. 받는 양을 줄이려고 칸별 흑백을 옆으로 펼친 <이름>.g.webp(tools/g3/fx/planes.py)를 받아 다시 한 장으로 겹친다
  const planes = (name, o = {}) => new Promise((ok) => { const im = new Image(); im.onerror = () => ok(null); im.onload = () => { try {
    const W = im.naturalWidth / 3, H = im.naturalHeight, mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; }, A = mk(), B = mk(), a = A.getContext('2d'), b = B.getContext('2d'); a.fillStyle = '#000'; a.fillRect(0, 0, W, H); a.globalCompositeOperation = 'lighter';
    ['#f00', '#0f0', '#00f'].forEach((c, i) => { b.globalCompositeOperation = 'copy'; b.drawImage(im, -W * i, 0); b.globalCompositeOperation = 'multiply'; b.fillStyle = c; b.fillRect(0, 0, W, H); a.drawImage(B, 0, 0); }); ok(tune(new THREE.CanvasTexture(A), o)); } catch (e) { console.warn('효과 판을 합치지 못함', name, e?.message); ok(null); } }; im.src = base + name + '.g.webp'; });
  const PICS = { uAtlas: ['atlas'], uNoise: ['noise', { tile: true }], uFlame: ['flame'], uInk: ['inkburst'], uBrush: ['brush', { aniso: 4 }], uCrack: ['crack', { aniso: 8 }], uFrost: ['frost', { aniso: 8 }], uMarks: ['marks', { aniso: 8 }], uSword: ['sword', { aniso: 4 }] };
  // 효과 그림 아홉 장은 한 번만 받아 풀어 두고 다음 전투도 같은 것을 쓴다. 전투마다 새로 풀면 그때마다 100 MB 남짓이 브라우저의 그림 창고에 쌓인다
  await Promise.all(Object.entries(PICS).map(async ([u, [name, o]]) => { const key = base + name; let p = KEPT.get(key); if (!p) { p = (async () => (o?.tile ? null : await planes(name, o)) || await load(name + '.webp', o))(); KEPT.set(key, p); } const t = await p; if (t) { t.userData.kept = true; U[u].value = t; } else KEPT.delete(key); }));

  const k = { core, THREE, camera, CELL }; k.P = createParticles(core); k.F = createFlames(core); k.X = createBursts(core); k.I = createImpacts(core); k.S = createSlashes(core); k.D = createDecals(core); k.B = createBolts(core); k.solids = createSolids(core); k.swords = createSwords(core); k.tornado = createTornado(core); k.R = createRibbons(core); k.clones = createClones(core); k.screen = createScreen(core, toon); k.weather = createWeather(core); k.C = createCombat(core, k); warmMask(core);
  // 무대 빛: 낮을 1 로 본 비율. 밤에는 먼지·연기·바위가 남빛으로 어두워진다
  const day = [new THREE.Color('#fff0d2').multiplyScalar(1.12), new THREE.Color('#c9b0c4')], stage = () => { const s = toon.G.uSun.value, m = toon.G.uMid.value, q = (c) => Math.min(1.25, Math.max(.07, (.62 * s[c] + .38 * m[c]) / (.62 * day[0][c] + .38 * day[1][c]))); U.uStage.value.set(q('r'), q('g'), q('b')); };
  const casts = new Set(), systems = []; let nextId = 1;

  // ── 기술 하나의 진행표. at(t,fn)=그 순간 한 번, every(간격,t0,t1,fn)=되풀이, during(t0,t1,fn(u,dt))=매 프레임 ──
  class Cast {
    constructor(id, o) {
      this.id = id; this.uid = nextId++; this.t0 = core.time; this.t = 0; this.o = o; this.scale = o.scale ?? 1; this.dir = o.dir ?? Math.PI; this.fx = Math.sin(this.dir); this.fz = Math.cos(this.dir); this.x = this.x0 = o.x ?? 0; this.z = this.z0 = o.z ?? 0; this.y = o.y ?? 0;
      this.ev = []; this.run = []; this.hits = []; this.dur = 1; this.dead = false; this.onEnd = null;
    }
    at(t, fn) { this.ev.push({ t, fn, done: false }); return this; }
    every(dt, t0, t1, fn) { let n = 0; for (let t = t0; t <= t1 + 1e-6; t += dt) { const i = n++; this.at(t, () => fn(i, (t - t0) / Math.max(1e-6, t1 - t0))); } return this; }
    during(t0, t1, fn, end) { this.run.push({ t0, t1, fn, end, on: false }); return this; }
    hit(h) { this.hits.push({ dir: this.dir, r: 1, r0: 0, power: 1, launch: 0, push: 0, pull: 0, element: 'ink', stop: 0, shake: 0, ...h, fired: false }); return this; }
    // 이 안에서 만든 효과는 시전자를 따라다닌다
    tie(fn) { core.fol = 1; try { fn(); } finally { core.fol = 0; } return this; }
    // 시전자 기준 앞(f)·옆(s) 만큼 떨어진 자리
    px(f, s = 0) { return this.x + this.fx * f + this.fz * s; } pz(f, s = 0) { return this.z + this.fz * f - this.fx * s; }
    cancel() { if (this.dead) return; this.dead = true; for (const p of core.pools) p.kill(this.uid, core.time); k.screen.kill(this.uid); for (const r of this.run) if (r.on) r.end?.(); casts.delete(this); }
    tick(dt) {
      const now = core.time; this.t = now - this.t0; const f = this.o.follow && (this.o.follow.position || this.o.follow);
      if (f && this.follows) { const dx = f.x - this.x, dz = f.z - this.z; if (dx || dz) { this.x = f.x; this.z = f.z; for (const h of this.hits) if (!h.fired && !h.fixed) { h.x += dx; h.z += dz; } for (const p of core.pools) p.move(this.uid, dx, dz); } }
      for (const e of this.ev) if (!e.done && this.t >= e.t) { e.done = true; core.time = this.t0 + e.t; e.fn(); core.time = now; }
      for (const r of this.run) { if (this.t < r.t0) continue; if (this.t >= r.t1) { if (r.on) { r.on = false; r.end?.(); } continue; } r.on = true; r.fn((this.t - r.t0) / (r.t1 - r.t0), dt, this.t - r.t0); }
      for (const h of this.hits) if (!h.fired && this.t >= h.t) { h.fired = true; this.o.onHit?.(h, this); }
      if (this.t >= this.dur) { this.dead = true; for (const r of this.run) if (r.on) r.end?.(); casts.delete(this); this.onEnd?.(); }
    }
  }
  function cast(id, o = {}) { const s = SKILLS[id]; if (!s) { console.warn('모르는 기술', id); return { id, dur: 0, t: 0, hits: [], cancel() {} }; } const c = new Cast(id, o); c.dur = s.meta.dur; c.move = s.meta.move || null; c.freeze = s.meta.freeze || null; s.run(k, c, o); c.hits.sort((a, b) => a.t - b.t); casts.add(c); return c; }

  const fx = {
    k, core, group: core.group, screen: k.screen, screenUniforms: k.screen.uniforms, SKILL_FX, cast,
    get time() { return core.time; }, casts, registerSkills,
    // 다른 묶음(사신 짐승 따위)을 효과의 시계에 붙인다. 기술 안에서는 k[이름] 으로 쓴다. sys = { update(dt, camera), clear(), setQuality(q), warmup(renderer), dispose() } 모두 없어도 됨
    use(name, sys) { if (name in k) { console.warn('fx.use: 이미 있는 이름', name); return k[name]; } k[name] = sys; systems.push(sys); return sys; },
    slash: (o) => k.S.slash({ ...o, ...(o.arc > 5 && (o.ramp === 'gold' || o.ramp === 'ice') ? { width: Math.min(.30, .85 / (o.radius || 3)), bright: .52, ink: .35 } : null) /* 부관의 큰 휘두름은 카메라 바로 앞에서 그어진다: 가늘고 덜 밝게, 무인의 획보다 앞서지 않게 */, ramp: o.ramp || (o.element ? (k.C.EL[o.element] || k.C.EL.steel)[1] : 'moon') }), trail: k.S.trail,
    hit: k.C.hit, ink: k.C.ink, dust: k.C.dust, explosion: k.C.explosion, ring: k.C.ring, muzzle: k.C.muzzle, projectile: k.C.projectile, warn: (o, p) => typeof o === 'string' ? k.C.warn(o, p) : k.C.warn(o.shape || 'circle', { ...o, life: o.life ?? o.t ?? 1 }), tracer: (a, b, o) => k.C.projectile('rifle', a, b, o), debris: k.C.dust, heal: k.C.heal, levelup: k.C.levelup, partBreak: k.C.partBreak, wave: k.C.wave, signal: k.C.signal,
    decal: (kind, o) => k.D[kind] ? k.D[kind](o) : k.D.add(kind, o), weather: (kind, strength) => k.weather.set(kind, strength), setGround: core.setGround,
    setQuality(q) { core.quality = q; core.low = q === 'low'; k.weather.refresh(); for (const s of systems) s.setQuality?.(q); },
    update(dt, timeScale = 1) {
      dt = Math.min(dt, .1); const d = dt * timeScale; core.time += d;
      if (core.time > 3600 && !casts.size) { const s = core.time; core.time = 0; for (const p of core.pools) p.shift(s); }   // 오래 켜 두어도 시각 정밀도를 지킨다
      U.uTime.value = core.time; stage(); toon.seeAt(camera); k.swords.small.reset(); for (const c of [...casts]) c.tick(d); for (const s of systems) s.update?.(d, camera); k.swords.small.flush(); for (const p of core.pools) p.sweep(core.time); k.S.update(); k.screen.update(camera, dt); k.weather.update(d, camera);
    },
    // 셰이더를 미리 굽고 그림을 올려 첫 시전에서 끊기지 않게 한다
    async warmup(r = renderer) {
      if (!r) return; for (const s of systems) await s.warmup?.(r); const keep = core.meshes.map((m) => [m, m.visible]); for (const m of core.meshes) { m.visible = true; if (m.geometry.isInstancedBufferGeometry && !m.geometry.instanceCount) m.geometry.instanceCount = 1; }
      try { if (r.compileAsync) await r.compileAsync(core.group, camera, scene); else r.compile(scene, camera); /* 그림만 미리 올린다. 빈 장면에 한 번 그려 보면 빛과 안개가 달라 쓰지 않을 셰이더를 또 짓는다 */ if (r.initTexture) for (const m of core.meshes) for (const u of Object.values(m.material.uniforms || {})) if (u?.value?.isTexture && !u.value.isRenderTargetTexture) r.initTexture(u.value); } catch (e) { console.warn('fx warmup', e); }
      for (const [m, v] of keep) m.visible = v; for (const p of core.pools) p.sweep(core.time);
    },
    stats() { let n = 0, d = 0; for (const m of core.meshes) if (m.visible) { d++; n += (m.geometry.instanceCount ?? 1); } return { draws: d, instances: n, casts: casts.size }; },
    clear() { for (const c of [...casts]) c.cancel(); for (const p of core.pools) { p.n = 0; p.dirty = true; } k.swords.small.reset(); k.swords.small.flush(); k.swords.big.hide(); k.screen.setInk(0); for (const s of systems) s.clear?.(); },
    dispose() { fx.clear(); for (const s of systems) s.dispose?.(); core.group.removeFromParent(); for (const m of core.meshes) { m.geometry.dispose(); m.material.dispose(); } for (const u of Object.values(U)) if (u?.value?.isTexture && !u.value.userData?.kept) u.value.dispose(); /* 땅 높이 그림과 빈 그림까지. 받아 둔 효과 그림(KEPT)은 다음 전투가 쓴다 */ },
  };
  if (KIT.fx === 'muin') try { await (await import('./skills_muin/index.js')).install(fx, { THREE, toon, scene, camera, renderer, quality }); } catch (e) { console.warn('무인 효과를 붙이지 못했습니다', e); } /* kit */
  return fx;
}
