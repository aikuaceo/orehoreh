// 효과 보기 화면(개발용). fx.html?cast=bonghwa&t=0.8&crowd=60&q=low&env=dry_valley&time=day&form=front|ring&weather=rain&ui=0
// 땅·인물·재질은 게임의 진짜 것을 쓴다(env.js, chars.js 없으면 stand_chars.js, toon.js). 여기 있는 싸움 규칙은 보기용 대역이다.
import * as THREE from 'three';
import * as toon from '../core/toon.js';
import { createFX, SKILL_FX } from './index.js';
import { createFxPost } from './post.js';
import { createPost } from '../core/post.js';
import { buildEnv } from '../world/env.js';
const Q = new URLSearchParams(location.search), q = (k, d) => Q.get(k) ?? d, num = (k, d) => Q.has(k) ? +Q.get(k) : d;
let seed = num('seed', 7); const rnd = () => { seed = (seed * 16807 + 11) % 2147483647; return seed / 2147483647; }; Math.random = rnd;
const cv = document.getElementById('c'), quality = q('q', 'high'), renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = q('shadow', '1') !== '0'; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.info.autoReset = false;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(num('fov', 42), 2, .3, 420), errs = []; addEventListener('error', (e) => errs.push(String(e.message)));

// ── 무대·빛·인물 ──
const env = await buildEnv({ THREE, id: q('env', 'dry_valley'), variant: { time: q('time', 'day') }, quality, toon, renderer }); scene.add(env.group); scene.fog = new THREE.Fog(env.fog.color, env.fog.near, env.fog.far);
const night = q('night', '0') === '1'; toon.setLight(night ? { dir: [-.4, .7, .5], color: '#9fb0ff', intensity: .62, shadowTint: '#2a2c66', amb: .8, rim: '#b8c8ff' } : env.light); if (night) scene.fog.color.set('#2b2c66');
const sun = new THREE.DirectionalLight('#fff', 1); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); Object.assign(sun.shadow.camera, { left: -22, right: 22, top: 22, bottom: -22, near: 1, far: 120 }); sun.shadow.bias = -.0008; scene.add(sun, sun.target);
let chars = null; try { chars = await (await import('../chars.js')).loadChars({ quality }); } catch { chars = null; } if (!chars) chars = await (await import('../core/stand_chars.js')).loadChars({ quality });
const TYPES = q('types', 'nk_rifle,nk_smg,pva_rifle').split(','), MAXC = 60, crowds = TYPES.map((t) => { const c = chars.crowd(t, { max: MAXC }); scene.add(...c.meshes); return c; });
for (const c of crowds) for (const m of c.meshes) { const mt = m.material; if (!mt) continue; if (mt.isToonOutline) { if (!mt.fragmentShader.includes('a=.75')) { mt.fragmentShader = mt.fragmentShader.replace('#include <fog_fragment>', '#include <fog_fragment>\n gl_FragColor.a=.75;'); mt.needsUpdate = true; } } else if (mt.isToon && !mt.userData.tag) { mt.userData.tag = 1; const f0 = mt.onBeforeCompile, k0 = mt.customProgramCacheKey; mt.onBeforeCompile = (sh, r) => { f0.call(mt, sh, r); if (!sh.fragmentShader.includes('a=.75')) sh.fragmentShader = sh.fragmentShader.replace('#include <dithering_fragment>', '#include <dithering_fragment>\n gl_FragColor.a=.75;'); }; mt.customProgramCacheKey = () => k0.call(mt) + '|tag'; mt.needsUpdate = true; } }
const HX = num('hx', 0), HZ = num('hz', 14), actor = chars.actor(q('hero', 'mumyeong')); scene.add(actor.group); const hero = { position: actor.group.position, dir: Math.PI, actor }; actor.play('ready');

let W = 844, H = 390; const fx = await createFX({ THREE, scene, camera, renderer, quality, heightAt: env.heightAt, bounds: env.bounds, base: './assets/fx/', hero: actor });
let post; if (q('post', 'engine') === 'engine') { const p = createPost({ renderer, screenUniforms: fx.screen.uniforms, quality }); fx.screen.external = true; if (Q.has('bloom')) p.bloom = num('bloom'); post = { setSize: p.setSize, render: (t) => p.render(scene, camera, t), raw: p }; } else post = createFxPost({ THREE, renderer, scene, camera, fx, quality, samples: num('aa', quality === 'low' ? 0 : 4), bloom: num('bloom', undefined) }); if (q('flash') === '0') fx.screen.allowFlash = false;
function resize(w = innerWidth, h = innerHeight, dpr = Math.min(2, devicePixelRatio)) { W = w; H = h; renderer.setPixelRatio(1); renderer.setSize(Math.round(w * dpr), Math.round(h * dpr), false); camera.aspect = w / h; camera.updateProjectionMatrix(); post.setSize(w, h, dpr); toon.G.uRes.value.set(w * dpr, h * dpr); toon.G.uLineK.value = dpr; } resize(); addEventListener('resize', () => resize());

// ── 보기용 싸움 규칙: 맞으면 뜨고, 체력이 다하면 먹으로 터진다 ──
const men = []; let shake = 0, stopT = 0, kills = 0, frozen = false, time = 0, blasts = [];
function reset(n = num('crowd', 60), form = q('form', 'front')) {
  fx.clear(); toon.clearLights(); men.length = 0; seed = num('seed', 7); kills = 0; stopT = 0; shake = 0; hero.position.set(HX, env.heightAt(HX, HZ), HZ); hero.dir = Math.PI; actor.play('ready');
  for (let i = 0; i < n; i++) { let x, z; if (form === 'ring') { const a = i * 2.399, r = 2.6 + Math.sqrt(i / n) * 7; x = Math.sin(a) * r; z = Math.cos(a) * r; } else { const g = i % 3, k = Math.floor(i / 3); x = (g - 1) * 5.6 + (k % 5 - 2) * 1.05 + (rnd() - .5) * .6; z = -3.0 - Math.floor(k / 5) * 1.6 - rnd() * .9 - (g === 1 ? 0 : 1.1); }
    men.push({ x: x + HX, y: 0, z: z + HZ, vx: 0, vy: 0, vz: 0, yaw: Math.atan2(-x, -z), rx: 0, rz: 0, wx: 0, wz: 0, air: false, lie: 0, hp: 1, ph: rnd() * 6, freeze: 0, flash: 0, s: .96 + rnd() * .1, type: i % crowds.length }); }
}
function onHit(h) {
  if (h.stop) stopT = Math.max(stopT, h.stop / 1000); shake = Math.max(shake, h.shake || 0); if (h.element !== 'ink' && h.power > .15) blasts.push({ x: h.x, z: h.z, r: Math.min(7, h.r || 3) });
  let fk = 1; for (const m of men) { const dx = m.x - h.x, dz = m.z - h.z, d = Math.hypot(dx, dz), fx_ = Math.sin(h.dir), fz_ = Math.cos(h.dir), f = dx * fx_ + dz * fz_, s = dx * fz_ - dz * fx_; let ok = false;
    if (h.shape === 'circle' || h.shape === 'point') ok = d < h.r; else if (h.shape === 'ring') ok = d < h.r && d >= h.r0; else if (h.shape === 'arc') ok = d < h.r && d >= (h.r0 || 0) && Math.abs(Math.atan2(s, f)) < h.arc / 2; else if (h.shape === 'line') ok = f > 0 && f < h.len && Math.abs(s) < h.w / 2; if (!ok || m.y > 5) continue;
    let ux = d > .1 ? dx / d : fx_, uz = d > .1 ? dz / d : fz_; if (h.shape === 'arc' || h.shape === 'line') { ux = ux * .35 + fx_ * .65; uz = uz * .35 + fz_ * .65; }
    if (h.pull) { m.vx -= dx / (d || 1) * h.pull * .5; m.vz -= dz / (d || 1) * h.pull * .5; } m.vx += ux * h.push * (.7 + rnd() * .5); m.vz += uz * h.push * (.7 + rnd() * .5); if (h.launch > .5) { m.vy = Math.max(m.vy, h.launch * (.75 + rnd() * .4)); m.air = true; m.lie = 0; m.wx += (rnd() - .5) * 13; m.wz += (rnd() - .5) * 13; } m.hp -= h.power * 1.4; m.flash = .8 * fk; fk = Math.max(.5, fk - .03); if (h.freeze) m.freeze = h.freeze; if (h.power > .1 && !h.burn) fx.hit({ x: m.x, y: groundOf(m) + m.y + 1.1, z: m.z, element: h.element, big: h.power > .45 && rnd() < .3 }); }
}
const groundOf = (m) => env.heightAt(m.x, m.z);
function sim(dt) {
  for (let i = men.length - 1; i >= 0; i--) { const m = men[i]; m.flash = Math.max(0, m.flash - dt * 13); if (m.freeze > 0) { m.freeze -= dt; if (!m.air) continue; }
    if (m.air) { m.vy -= 23 * dt; m.x += m.vx * dt; m.y += m.vy * dt; m.z += m.vz * dt; m.vx *= 1 - dt * .6; m.vz *= 1 - dt * .6; m.rx += m.wx * dt; m.rz += m.wz * dt; if (m.y < 0) { m.y = 0; if (m.hp <= 0) { fx.ink({ x: m.x, y: groundOf(m) + .6, z: m.z, vx: m.vx, vz: m.vz, size: 1 }); men.splice(i, 1); kills++; continue; } if (m.vy < -5) { m.vy *= -.28; } else { m.air = false; m.lie = .5; m.rx = m.rz = 0; m.vx = m.vz = m.wx = m.wz = 0; } } }
    else { if (m.lie > 0) { m.lie -= dt; continue; } const dx = hero.position.x - m.x, dz = hero.position.z - m.z, d = Math.hypot(dx, dz); m.yaw = Math.atan2(dx, dz); m.vx *= 1 - dt * 5; m.vz *= 1 - dt * 5; m.x += m.vx * dt; m.z += m.vz * dt; m.ph += dt; if (d > 2.4 && !frozen) { m.x += dx / d * 2.2 * dt; m.z += dz / d * 2.2 * dt; m.run = true; } else m.run = false; if (m.hp <= 0) { fx.ink({ x: m.x, y: groundOf(m) + .8, z: m.z }); men.splice(i, 1); kills++; } } }
}
function pose(dt) {
  const n = crowds.map(() => 0); for (const m of men) { const c = crowds[m.type], i = n[m.type]++; if (i >= MAXC) continue; c.set(i, { x: m.x, y: groundOf(m) + m.y, z: m.z, yaw: m.yaw, pitch: m.rx, roll: m.rz, scale: m.s, clip: m.air ? 'air' : m.lie > 0 ? 'lie' : m.run ? 'run' : 'idle', t: m.lie > 0 ? 1 : m.ph, flash: m.flash, tint: m.freeze > 0 ? [.55, 1.15, 1.9] : [1, 1, 1] }); }
  crowds.forEach((c, i) => { c.count(n[i]); c.commit(camera, dt); }); actor.group.rotation.y = hero.dir; hero.position.y = env.heightAt(hero.position.x, hero.position.z) + (hero.lift || 0); sun.target.position.set(hero.position.x, 0, hero.position.z - 5); sun.position.copy(sun.target.position).addScaledVector(toon.light.dir, 60);
}
const cam0 = { back: num('back', 10.6), up: num('up', 5.25), look: num('look', 3.9), ly: num('ly', 1.35), sx: num('cx', 0) }; let camT = 0;
function cam(dt) { camT += dt; shake *= Math.exp(-dt * 7); const s = shake * .14, p = hero.position, y = env.heightAt(p.x, p.z) * .6; camera.position.set(p.x + cam0.sx + Math.sin(camT * 71) * s, y + cam0.up + Math.sin(camT * 83) * s, p.z + cam0.back + Math.sin(camT * 67) * s * .5); camera.lookAt(p.x, y + cam0.ly, p.z - cam0.look); camera.updateMatrixWorld(); }

let current = null; const targets = () => men.map((m) => ({ m, d: Math.hypot(m.x - hero.position.x, m.z - hero.position.z) })).sort((a, b) => a.d - b.d).slice(0, 24).filter((_, i) => i % 3 === 0).map((o) => o.m);
function cast(id) { const m = SKILL_FX[id]; actor.play(m?.clip || 'ready', { once: true, restart: true }); current = fx.cast(id, { x: hero.position.x, y: hero.position.y, z: hero.position.z, dir: hero.dir, follow: hero, targets: targets(), onHit }); return current; }
function step(dt) {
  let k = 1; if (stopT > 0) { stopT -= dt; k = .06; } time += dt * k; const mv = current?.move; if (mv && current.t >= mv.t && current.t < mv.t + mv.dur) { const v = mv.dist / mv.dur * dt * k; hero.position.x += Math.sin(hero.dir) * v; hero.position.z += Math.cos(hero.dir) * v; }
  frozen = !!(current && !current.dead && current.freeze && current.t > current.freeze[0] && current.t < current.freeze[1]); toon.tickToon(dt * k); fx.update(dt, k); if (!frozen) { sim(dt * k); actor.update(dt * k); } env.update(dt * k, time, hero.position, blasts); blasts = []; pose(frozen ? 0 : dt * k); cam(dt);
}
const draw = () => { renderer.info.reset(); post.render(null); };
async function adv(ms) { for (let t = 0; t < ms - .5; t += 1000 / 60) step(1 / 60); }
reset(); step(1 / 60); await fx.warmup(renderer); if (q('weather')) fx.weather(q('weather'), num('power', 1));

// 필름: 한 기술의 여러 순간을 한 장에 모아 돌려준다(시험용)
async function strip(id, times, { w = 422, h = 195, cols = 4, crowd = 60, form = 'front', dpr = 1, pre = 0, crop = null, clean = false } = {}) {
  const big = w < 600 ? 2 : 1; resize(w * big, h * big, dpr); reset(crowd, form); await adv(pre); const rows = Math.ceil(times.length / cols), cs = document.createElement('canvas'); cs.width = w * cols; cs.height = h * rows; const g = cs.getContext('2d'); let t = 0, maxCalls = 0; current = null; if (typeof id === 'function') id(); else if (DEMO[id]) DEMO[id](); else if (id !== 'none') cast(id); const st = [];
  for (let i = 0; i < times.length; i++) { while (t < times[i] - 1e-4) { step(1 / 60); t += 1 / 60; } draw(); maxCalls = Math.max(maxCalls, renderer.info.render.calls); const X = (i % cols) * w, Y = Math.floor(i / cols) * h; g.imageSmoothingQuality = 'high'; if (crop) g.drawImage(cv, crop[0] * cv.width, crop[1] * cv.height, crop[2] * cv.width, crop[3] * cv.height, X, Y, w, h); else g.drawImage(cv, X, Y, w, h); if (!clean) { g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = 3; g.font = '12px sans-serif'; g.strokeText(times[i].toFixed(2), X + 5, Y + 14); g.fillText(times[i].toFixed(2), X + 5, Y + 14); } const s = fx.stats(); st.push({ t: times[i], draws: s.draws, inst: s.instances }); }
  return { url: cs.toDataURL('image/png'), stats: st, kills, calls: maxCalls, errs };
}
// 기술이 아닌 효과들의 보기: strip('demo_hit', …)
const P = (f, s = 0) => ({ x: hero.position.x + s, z: hero.position.z - f }), GY = (p, y = 0) => ({ ...p, y: env.heightAt(p.x, p.z) + y });
const DEMO = {
  demo_hit() { ['fire', 'ice', 'thunder', 'wind', 'ink', 'earth', 'steel'].forEach((e, i) => fx.hit({ ...GY(P(1 + (i % 2) * 1.5, (i - 3) * 1.9), 1.2), element: e, big: i % 2 === 0, dir: Math.PI })); },
  demo_ink() { for (let i = 0; i < 40; i++) fx.ink({ ...GY(P(2 + (i % 5) * 1.7, (Math.floor(i / 5) - 3.5) * 1.8), .7), size: 1, delay: (i * 7 % 13) * .02 }); },
  demo_slash() { ['moon', 'fire', 'ice', 'thunder', 'jade', 'red'].forEach((r, i) => fx.slash({ ...GY(P(i > 2 ? 4 : .5, (i % 3 - 1) * 5), 1.2), dir: Math.PI, arc: (i % 2 ? -1 : 1) * 2.8, tilt: (i - 2.5) * .22, radius: 2.4, ramp: r, delay: i * .03 })); },
  demo_warn() { fx.warn({ shape: 'circle', ...P(3, -4), r: 2.2, t: 1.2 }); fx.warn({ shape: 'line', ...P(9, 2), dir: 0, len: 9, w: .9, t: 1.2 }); fx.warn({ shape: 'arc', ...P(5, 5), dir: 0, r: 3.4, arc: 1.5, t: 1.2 }); fx.warn({ shape: 'shell', ...P(7, -8), r: 3, t: 1.2 }); },
  demo_boom() { fx.explosion({ ...P(4, -3), size: 1 }); fx.explosion({ ...P(6, 5), size: 1.8, delay: .25 }); },
  demo_guns() { fx.muzzle({ ...GY(P(8, -5), 1.2), dir: .3 }); fx.muzzle({ ...GY(P(9, 3), 1.7), dir: -.2, big: 1 }); fx.projectile('rifle', GY(P(8, -5), 1.2), GY(P(-1, -1), 1)); fx.projectile('mg', GY(P(9, -2), 1.2), GY(P(-1, 2), 1)); fx.projectile('shell', GY(P(9, 3), 1.7), GY(P(0, 5), .6)); fx.projectile('grenade', GY(P(9, 7), 1.4), GY(P(0, 3), 0)); fx.projectile('mortar', GY(P(14, 0), 1.4), GY(P(2, -4), 0)); },
  demo_heal() { fx.heal({ ...P(0), r: 5 }); }, demo_level() { fx.levelup({ ...P(0) }); }, demo_part() { fx.partBreak({ ...GY(P(4), 2.4), size: 1.4 }); },
  demo_wave() { fx.wave({ ...P(14), dir: 0, w: 12 }); }, demo_signal() { fx.signal({ ...GY(P(0), 1.6), ramp: 'fire' }); fx.signal({ ...GY(P(7, 5), 1.6), ramp: 'jade', delay: .3 }); },
  demo_trail() { const o = actor.socket?.handR || actor.group, tr = fx.trail(o, { base: [0, 0, .25], tip: [0, 0, 1.25], ramp: q('ramp', 'moon') }); actor.play('combo1', { once: true, restart: true }); let n = 1; const id = setInterval(() => { if (n > 5) { clearInterval(id); tr.dispose(); } }, 500); const seq = ['combo2', 'combo3', 'combo4', 'combo5']; const up = actor.update; let a = 0; actor.update = (dt) => { a += dt; if (a > .3 && seq.length) { a = 0; n++; actor.play(seq.shift(), { once: true, restart: true }); } up.call(actor, dt); }; },
};

// 배경판 뽑기(시험용): 효과를 뺀 장면(색·표시 알파·깊이)과 카메라·주인공 자리·밖에서 부른 효과를 순간마다 적는다.
// tools/g3/fx/soft 가 이 위에 효과만 다시 그려 브라우저 없이 필름을 만든다
let plateRT = null; const HF = (h) => { const s = h & 0x8000 ? -1 : 1, e = h >> 10 & 31, f = h & 1023; return e === 0 ? s * f * 5.9604644775390625e-8 : e === 31 ? 65504 : s * (1 + f / 1024) * 2 ** (e - 15); };
async function plateBegin(id, { w = 562, h = 260, crowd = 60, form = 'front', pre = 0 } = {}) {
  resize(w, h, 1); reset(crowd, form); await adv(pre); current = null; const log = []; plateRT = { id, w, h, t: 0, steps: [], log, off: [] };
  for (const k of ['hit', 'ink', 'dust']) { const f = fx[k]; fx[k] = (o, ...r) => { log.push([k, +plateRT.t.toFixed(4), JSON.parse(JSON.stringify(o))]); return f(o, ...r); }; plateRT.off.push(() => { fx[k] = f; }); }
  plateRT.tg = targets(); plateRT.tg0 = plateRT.tg.map((m) => [m.x, groundOf(m), m.z]); if (DEMO[id]) DEMO[id](); else if (id !== 'none') cast(id); if (!plateRT.col) { const T = THREE; plateRT.col = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, samples: 4 }); plateRT.dep = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, depthTexture: new T.DepthTexture(w, h, T.FloatType) }); plateRT.out = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType }); const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: { d: { value: plateRT.dep.depthTexture }, nf: { value: new T.Vector2(camera.near, camera.far) } }, vertexShader: 'varying vec2 u; void main(){ u=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: 'varying vec2 u; uniform sampler2D d; uniform vec2 nf; void main(){ float z=texture2D(d,u).r*2.-1.; float e=2.*nf.x*nf.y/(nf.y+nf.x-z*(nf.y-nf.x)); float v=clamp(log(e/nf.x)/log(nf.y/nf.x),0.,1.)*255.; gl_FragColor=vec4(floor(v)/255.,fract(v),0.,1.); }', depthTest: false, depthWrite: false })); m.frustumCulled = false; plateRT.sc = new T.Scene(); plateRT.sc.add(m); plateRT.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); }
}
async function plateAt(time) {
  const p = plateRT, { w, h } = p; while (p.t < time - 1e-4) { const t0 = fx.core.time; step(1 / 60); p.t += 1 / 60; p.steps.push([+((fx.core.time - t0) * 60).toFixed(3), +hero.position.x.toFixed(3), +hero.position.y.toFixed(3), +hero.position.z.toFixed(3), +hero.dir.toFixed(3), ...p.tg.flatMap((m) => [+m.x.toFixed(2), +m.z.toFixed(2)])]); }
  const vis = fx.group.visible; fx.group.visible = false; const old = renderer.getRenderTarget(); renderer.setRenderTarget(p.col); renderer.clear(); renderer.render(scene, camera); renderer.setRenderTarget(p.dep); renderer.clear(); renderer.render(scene, camera); renderer.setRenderTarget(p.out); renderer.render(p.sc, p.cam); fx.group.visible = vis;
  const a = new Uint16Array(w * h * 4), b = new Uint16Array(w * h * 4); renderer.readRenderTargetPixels(p.col, 0, 0, w, h, a); renderer.readRenderTargetPixels(p.out, 0, 0, w, h, b); renderer.setRenderTarget(old);
  const o = new Uint8Array(w * h * 6); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = ((h - 1 - y) * w + x) * 4, j = (y * w + x) * 6; for (let c = 0; c < 3; c++) o[j + c] = Math.min(255, Math.sqrt(Math.max(0, HF(a[i + c])) / 4) * 255 + .5); o[j + 3] = Math.min(255, HF(a[i + 3]) * 255 + .5); o[j + 4] = Math.round(HF(b[i]) * 255); o[j + 5] = Math.min(255, HF(b[i + 1]) * 256); }
  let s = ''; for (let i = 0; i < o.length; i += 32768) s += String.fromCharCode.apply(null, o.subarray(i, i + 32768)); return { b64: btoa(s), view: [...camera.matrixWorldInverse.elements], proj: [...camera.projectionMatrix.elements], pos: camera.position.toArray(), near: camera.near, far: camera.far };
}
function plateEnd() { const p = plateRT; p.off.forEach((f) => f()); p.col.dispose(); p.dep.dispose(); p.out.dispose(); plateRT = null; return { id: p.id, w: p.w, h: p.h, steps: p.steps, log: p.log, ground: { box: fx.core.U.uGroundBox.value.toArray(), h: Array.from(fx.core.U.uGroundTex.value.image.data) }, stage: fx.core.U.uStage.value.toArray(), tg0: p.tg0 }; }

const bar = document.getElementById('bar'), stE = document.getElementById('st'); if (q('ui', '1') === '0') { bar.classList.add('hide'); stE.classList.add('hide'); } else for (const id of [...Object.keys(SKILL_FX), ...Object.keys(DEMO)]) { const b = document.createElement('button'); b.textContent = SKILL_FX[id]?.name || id.slice(5); b.onclick = () => DEMO[id] ? DEMO[id]() : cast(id); bar.append(b); }
let auto = q('loop', '1') === '1', last = performance.now(), fps = 60, acc = 0; if (q('cast')) { if (DEMO[q('cast')]) DEMO[q('cast')](); else cast(q('cast')); if (q('t')) { await adv(+q('t') * 1000); auto = false; } }
function loop(now) { const dt = Math.min(.05, (now - last) / 1000); last = now; fps += (1 / Math.max(dt, .001) - fps) * .05; if (auto) { step(dt); draw(); acc += dt; if (men.length < 20) reset(); if (acc > .5) { acc = 0; const s = fx.stats(); stE.textContent = `${fps.toFixed(0)} fps · 효과 그리기 ${s.draws} · 조각 ${s.instances} · 전체 ${renderer.info.render.calls}`; } } requestAnimationFrame(loop); }
draw(); if (q('raf', '1') === '1') requestAnimationFrame(loop);
window.V = { plateBegin, plateAt, plateEnd, THREE, fx, scene, camera, renderer, post, men, hero, actor, env, toon, cast, step, adv, draw, strip, reset, resize, onHit, cam0, DEMO, errs, set auto(v) { auto = v; }, SKILL_FX };
window.__game = { ready: true, state: { screen: 'fx' }, goto: (id) => { if (SKILL_FX[id]) cast(id); }, step: (ms) => adv(ms).then(draw), autoplay: (b) => { auto = b; }, win() {}, lose() {}, stats: () => ({ fps, drawCalls: renderer.info.render.calls, tris: renderer.info.render.triangles, fx: fx.stats() }) };
