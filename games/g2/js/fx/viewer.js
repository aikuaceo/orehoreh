// 효과만 따로 보는 개발용 화면. 엔진의 그리기(core/gfx.js)와 전장 담당의 하늘·땅 그림을 그대로 써서 게임과 같은 색으로 본다.
// fx.html?fx=explosion&kind=fuel&t=0.6&dist=60&light=day|back|dusk|night|snow|rain&fov=54   (단추를 눌러 직접 터뜨려 볼 수 있다)
// fx.html?env=soyang_river&time=dusk&season=winter  진짜 전장에서 보기
// window.__fx.strip([{fx,kind,size,light,dist,fov,times:[…]},…],{w,h}) = 필름 띠(가로 = 시간, 세로 = 조건)
import * as THREE from 'three';
import { createFX } from '../fx.js';
import { createGfx } from '../core/gfx.js';
import { makeSky, envFromSky } from '../world/kit/sky.js';
import { loadTex } from '../world/kit/tex.js';
const Q = new URLSearchParams(location.search), cv = document.getElementById('c'), quality = Q.get('q') || 'high', STRIP = Q.has('strip');
const gfx = createGfx({ canvas: cv, viewport: { w: innerWidth, h: innerHeight, dpr: Math.min(devicePixelRatio, 2) }, quality, scaleLock: 1 }), { renderer, scene, camera } = gfx;
// 장면 분위기: 전장 담당이 쓰는 값과 같은 식(하늘 그림 + 해 + 안개 + 색 보정)
const LOOK = {
  day:   { sky: 'gray', gain: 1.25, sun: [.62, .50, .42], sc: [1, .92, .80], si: 3.2, env: 1.45, ground: ['soil', 'mud', .55], g: 'dirt', grade: { exposure: 1.08, sat: .88, contrast: 1.14, fog: { color: [.44, .49, .515], sun: [.9, .8, .64], sunK: .5, density: .0015, start: 25, low: .002, lowColor: [.58, .62, .63], lowH: 3 } } },
  back:  { sky: 'mist', gain: 1.2, sun: [.62, .40, -.62], sc: [1, .90, .74], si: 3.4, env: 1.45, ground: ['mud', 'soil', .4], g: 'mud', grade: { exposure: 1.08, sat: .88, contrast: 1.16, fog: { color: [.46, .51, .535], sun: [.95, .82, .62], sunK: .6, density: .0015, start: 25, low: .0045, lowColor: [.60, .64, .65], lowH: 3.5 } } },
  dusk:  { sky: 'dusk', gain: 1.05, sun: [-.75, .22, -.45], sc: [1, .60, .32], si: 3.2, env: 1.2, ground: ['soil', 'gravel', .4], g: 'dirt', grade: { exposure: 1.1, sat: .94, contrast: 1.14, fog: { color: [.30, .27, .28], sun: [1.0, .55, .28], sunK: .8, density: .0018, start: 20, low: .002, lowColor: [.40, .34, .33], lowH: 4 } } },
  night: { sky: 'moon', gain: .10, sun: [.45, .70, -.35], sc: [.55, .70, 1], si: .38, env: .10, ground: ['mud', 'soil', .4], g: 'mud', grade: { exposure: 1.25, sat: .78, contrast: 1.12, fog: { color: [.018, .028, .044], sun: [.05, .07, .10], sunK: .4, density: .0022, start: 15, low: .002, lowColor: [.03, .045, .065], lowH: 3 } } },
  snow:  { sky: 'snow', gain: 1.15, sun: [-.5, .5, .5], sc: [1, .96, .92], si: 2.2, env: 1.3, ground: ['snow', 'snowdirt', .28], g: 'snow', grade: { exposure: .92, sat: .84, contrast: 1.14, fog: { color: [.52, .60, .67], sun: [.8, .8, .78], sunK: .4, density: .0026, start: 15, low: .003, lowColor: [.62, .69, .75], lowH: 4 } } },
  rain:  { sky: 'storm', gain: 1.05, sun: [.35, .75, .4], sc: [.86, .93, 1], si: 1.0, env: 1.3, ground: ['mud', 'gravel', .35], g: 'mud', grade: { exposure: 1.18, sat: .80, contrast: 1.14, fog: { color: [.25, .295, .315], sun: [.4, .43, .45], sunK: .2, density: .0042, start: 8, low: .003, lowColor: [.34, .39, .41], lowH: 5 } } },
};
let H = (x, z) => .35 * Math.sin(x * .09 + 1) * Math.cos(z * .07) + .12 * Math.sin(x * .31 + z * .23) + .05 * Math.sin(x * .9) * Math.sin(z * .8), env = null, fx = null, sun, hemi, look = 'day', tgt = [0, 0, -60], fly = [];
const stage = new THREE.Group(), skies = {}, texs = {}, gu = { tA: { value: null }, tB: { value: null }, nA: { value: null }, nB: { value: null }, mixK: { value: .5 }, wet: { value: 0 } }; scene.add(stage);
// 땅: 두 가지 흙 그림을 큰 얼룩으로 섞는다
const gg = new THREE.PlaneGeometry(620, 620, 310, 310); gg.rotateX(-Math.PI / 2); gg.translate(0, 0, -240); { const p = gg.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, H(p.getX(i), p.getZ(i))); gg.computeVertexNormals(); }
const gm = new THREE.MeshStandardMaterial({ roughness: .95 }); gm.onBeforeCompile = s => { Object.assign(s.uniforms, gu); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vGp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvGp = position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vGp; uniform sampler2D tA,tB,nA,nB; uniform float mixK,wet; float gh(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); } float gn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(gh(i),gh(i+vec2(1,0)),f.x),mix(gh(i+vec2(0,1)),gh(i+vec2(1,1)),f.x),f.y); } float gf(vec2 p){ float s=0.,a=.5; for(int i=0;i<5;i++){ s+=a*gn(p); p=p*2.17+3.1; a*=.55; } return s; }`).replace('#include <color_fragment>', `vec2 gq=vGp.xz; float gv=gf(gq*.16+3.), gw=smoothstep(.62-mixK,.78-mixK,gv+(gn(gq*2.1)-.5)*.16); vec3 ca=texture2D(tA,gq/2.6).rgb, cb=texture2D(tB,gq/3.1+.3).rgb; vec3 fa=texture2D(tA,gq.yx/17.).rgb, fb=texture2D(tB,gq.yx/19.).rgb; ca*=.55+.45*fa/max(dot(fa,vec3(.33)),.02)*dot(ca,vec3(.33))/max(dot(ca,vec3(.33)),.02); diffuseColor.rgb=mix(ca,cb,gw)*(.72+.56*gf(gq*.055)); float pud=wet*smoothstep(.42,.36,gf(gq*.23+9.)); diffuseColor.rgb*=1.-.55*pud;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(roughness, .07, pud);').replace('#include <normal_fragment_maps>', `{ vec3 t=mix(texture2D(nA,gq/2.6).xyz,texture2D(nB,gq/3.1+.3).xyz,gw)*2.-1.; t.xy*=(1.-pud); normal=normalize(normal+(viewMatrix*vec4(t.x,0.,-t.y,0.)).xyz*.9); }`); };
const groundMesh = new THREE.Mesh(gg, gm); groundMesh.receiveShadow = true; stage.add(groundMesh);
// 크기를 가늠할 사람 셋, 트럭, 벽
const men = new THREE.Group(), mm = new THREE.MeshStandardMaterial({ color: 0x3f4030, roughness: .9 }); for (const [x, z] of [[-4.5, 3], [5.5, -2], [-7, -4]]) { const g = new THREE.Group(), b = new THREE.Mesh(new THREE.CapsuleGeometry(.24, .75, 4, 10), mm); b.position.y = 1.02; const h = new THREE.Mesh(new THREE.SphereGeometry(.14, 10, 8), mm); h.position.y = 1.64; const l = new THREE.Mesh(new THREE.CapsuleGeometry(.09, .6, 3, 6), mm); l.position.set(-.12, .4, 0); const l2 = l.clone(); l2.position.x = .12; g.add(b, h, l, l2); g.position.set(x, 0, z); g.traverse(o => o.castShadow = true); men.add(g); } stage.add(men);
const truck = new THREE.Group(), tm = new THREE.MeshStandardMaterial({ color: 0x39402c, roughness: .8 }), bk = new THREE.MeshStandardMaterial({ color: 0x15150f, roughness: 1 }); const box = (w, h, d, x, y, z, m = tm) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; truck.add(b); }; box(2.1, 1.3, 1.5, 0, 1.6, 1.2); box(1.7, .8, 1.3, 0, 1.2, 2.5); box(2.2, .2, 3.6, 0, 1, -1.4); { const t = new THREE.Mesh(new THREE.CylinderGeometry(.85, .85, 3.3, 16), tm); t.rotation.x = Math.PI / 2; t.position.set(0, 1.95, -1.4); t.castShadow = true; truck.add(t); } for (const [x, z] of [[-1, 2.4], [1, 2.4], [-1, -.9], [1, -.9], [-1, -2.2], [1, -2.2]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(.45, .45, .28, 14), bk); w.rotation.z = Math.PI / 2; w.position.set(x, .45, z); w.castShadow = true; truck.add(w); } truck.rotation.y = 1.0; truck.visible = false; stage.add(truck);
const wall = new THREE.Mesh(new THREE.BoxGeometry(9, 2.6, .4), new THREE.MeshStandardMaterial({ color: 0x8a7d6c, roughness: .95 })); wall.castShadow = wall.receiveShadow = true; wall.visible = false; stage.add(wall);

async function setLook(n) {
  look = n; if (env) return; const L = LOOK[n]; if (!sun) { sun = new THREE.DirectionalLight(0xffffff, 3); hemi = new THREE.HemisphereLight(0xffffff, 0x444444, .15); scene.add(sun, sun.target, hemi); }
  for (const k in skies) skies[k].visible = false; const s = skies[n] ||= await makeSky(THREE, L.sky, { gain: L.gain, haze: .14 }); if (!s.parent) scene.add(s); s.visible = true;
  const T = async (k, t) => texs[k + t] ||= await loadTex(THREE, `ground/${k}_${t === 'a' ? 'a.webp' : 'n.jpg'}`, { srgb: t === 'a' }); [gu.tA.value, gu.tB.value, gu.nA.value, gu.nB.value] = await Promise.all([T(L.ground[0], 'a'), T(L.ground[1], 'a'), T(L.ground[0], 'n'), T(L.ground[1], 'n')]); gu.mixK.value = L.ground[2]; gu.wet.value = n === 'rain' ? 1 : n === 'back' || n === 'night' ? .7 : 0;
  gfx.sunDir.set(...L.sun).normalize(); sun.position.copy(gfx.sunDir).multiplyScalar(150); sun.color.setRGB(...L.sc); sun.intensity = L.si; hemi.color.setRGB(.75, .85, 1); hemi.groundColor.setRGB(.3, .27, .22); hemi.intensity = .15 * (n === 'night' ? .1 : 1);
  gfx.setSun(sun); gfx.setGrade(L.grade); gfx.groundY = -4; skies[n].userData.env ||= envFromSky(THREE, s, { gain: L.env }); gfx.makeEnv(skies[n].userData.env); scene.environmentIntensity = .55;
  fx?.setScene({ ground: L.g, viewDir: [0, 0, -1], sun, hemi, heightAt: H });
}
function place(dist = 60, fov = 54, eye = 7, side = 0, pp = .45) {
  if (env) { const e = env.player, y0 = e.yaw || 0; const a = y0 + side / Math.max(dist, 1), x = e.pos[0] - Math.sin(a) * dist, z = e.pos[2] - Math.cos(a) * dist; tgt = [x, H(x, z), z]; camera.position.set(...e.pos); }
  else { tgt = [side, H(side, -dist), -dist]; camera.position.set(0, H(0, 0) + eye, 0); }
  const up = fov > 30 ? Math.min(dist * .10, 9) : Math.tan(fov * Math.PI / 360) * dist * .55; camera.up.set(0, 1, 0); camera.lookAt(tgt[0], dist < 5 ? camera.position.y : tgt[1] + up, tgt[2]); camera.updateMatrixWorld(true); gfx.setView(fov, pp, .12);
  men.position.set(tgt[0], 0, tgt[2]); for (const m of men.children) m.position.y = H(tgt[0] + m.position.x, tgt[2] + m.position.z); truck.position.set(...tgt); wall.position.set(tgt[0], tgt[1] + 1.1, tgt[2] - .25);
}
// 효과 하나 부르기
function trigger(q) {
  const k = q.kind, s = q.size || 1, p = [tgt[0], tgt[1], tgt[2]]; truck.visible = k === 'fuel' || k === 'ammo' || q.fx === 'wreck'; if (truck.visible) truck.rotation.y = q.yaw ?? 1; wall.visible = q.fx === 'impact' && q.wall !== false; fly = [];
  switch (q.fx) {
    case 'explosion': fx.explosion(p, { size: s, kind: k || 'he' }); break;
    case 'muzzle': if (tgt[2] > -5) { fx.muzzle([.10, camera.position.y - .16, -(q.dist || 1.15)], [.03, .02, -1], s, { light: 40 }); break; } fx.muzzle([p[0] - 1.2, p[1] + 1.4, p[2]], q.dir || [.12, .05, 1], s); fx.muzzle([p[0] + .5, p[1] + 1.4, p[2]], [1, 0, .15], s); break;
    case 'impact': { const L = Array.isArray(k) ? k : (k || 'dirt').split(','); L.forEach((m, i) => { const x = p[0] + (i - (L.length - 1) / 2) * 1.1 * s, up = ['dirt', 'mud', 'snow', 'sand', 'water'].includes(m); fx.impact([x, up ? H(x, p[2] + .6) : p[1] + 1.4, up ? p[2] + .6 : p[2] - .05], up ? [0, 1, 0] : [0, .1, 1], m, 1); }); break; }
    case 'tracer': for (let i = 0; i < 5; i++) fly.push([i * .09, () => fx.tracer([p[0] - 14, p[1] + 2 + i * .3, p[2] - 10], [1, .02 + i * .012, .35], { color: 'su' })], [i * .09 + .04, () => fx.tracer([3, 5, -4], [(p[0] - 3) + i * 1.2, p[1] - 4 + i * .4, p[2]], { color: 'us' })]); break;
    case 'smoke': fx.smoke(p, { size: s, dark: q.dark ?? 1 }); break;
    case 'fire': fx.fire(p, { size: s, smoke: q.smoke ?? undefined }); break;
    case 'wreck': fx.fire([p[0], p[1] + 1.1, p[2]], { size: 1.7 * s, life: 80 }); break;
    case 'flare': fx.flare([p[0] + 6, p[1] + 34, p[2]], { life: 30 }); break;
    case 'backblast': fx.backblast([p[0], p[1] + 1.4, p[2]], [1, 0, .2], s); break;
    case 'rocket': { const t = fx.trail('rocket'); let u = 0; fly.push([0, null, dt => { u += dt; t.move([p[0] - 18 + 60 * u, p[1] + 2.2, p[2] + 4 - 9 * u]); }]); break; }
    case 'screen': for (let j = 0; j < 8; j++) fly.push([.01 + j * .35, () => { for (let m = -2; m <= 2; m++) fx.smoke([p[0] + (j - 4) * 5 + m * 3 + Math.sin(j * 9 + m) * 1, p[1] + .6, p[2] + Math.cos(j * 5 + m)], { size: 2.3, dark: .05, life: 6.5 }); }]); break;
    case 'mg': for (let i = 0; i < 40; i++) fly.push([.01 + i * .1, () => fx.muzzle([p[0], p[1] + 1.2, p[2]], q.dir || [.35, .02, 1], s)]); break;
    case 'cloth': fx.cloth([p[0], p[1] + 1.2, p[2]], [0, 0, 1]); break;
    case 'dust': fx.dust(p, s); break;
    case 'splash': for (let i = 0; i < 12; i++) fly.push([.01 + i * .2, () => { for (let m = 0; m < 3; m++) fx.splash([p[0] - 3 + i * .5 + m * 2.4, p[1] + .02, p[2] + m * 1.7 + Math.sin(i * 3)], .5 * s); }]); break;
    case 'near': fx.nearMiss([.4, camera.position.y + .1, -1.5], [-.3, .02, 1]); break;
    case 'lens': fx.explosion([p[0] + 3, p[1], p[2]], { size: s, kind: 'he' }); break;
    case 'mist': fx.mist(.8); break;
    case 'barrage': for (let i = 0; i < (q.n || 5); i++) { const a = i * 2.4, r = 6 + i * 5; fly.push([.01 + i * .33, () => { const x = p[0] + Math.sin(a) * r, z = p[2] + Math.cos(a) * r; fx.explosion([x, H(x, z), z], { size: .8 + (i % 3) * .25, kind: k || 'he' }); }]); } break;
  }
  if (q.weather) fx.weather(q.weather, q.k ?? 1);
}
function advance(t) { let left = t; while (left > 1e-6) { const dt = Math.min(1 / 60, left); left -= dt; for (const f of fly) { if (f[2]) f[2](dt); else if (f[0] >= 0) { f[0] -= dt; if (f[0] <= 0) { f[1](); f[0] = -1; } } } fx.update(dt); env?.update?.(dt, camera); } }
let calls = 0, tris = 0; let base = null; function flareSun() { const k = fx.key; if (k.k > .01 && k.intensity > 0) { if (!base) base = { d: gfx.sunDir.clone(), i: sun.intensity, c: sun.color.clone() }; const m = Math.min(1, k.k * 1.4); gfx.sunDir.copy(base.d).lerp(k.dir, m).normalize(); sun.intensity = base.i * (1 - m) + k.intensity * m; sun.color.setRGB(...[0, 1, 2].map(i => base.c.toArray()[i] * (1 - m) + k.color[i] * m)); } else if (base) { gfx.sunDir.copy(base.d); sun.intensity = base.i; sun.color.copy(base.c); base = null; } }
function draw(o) { flareSun(); gfx.fitShadow(.5, Math.min(260, Math.max(60, -tgt[2] * 1.5)), true); gfx.render({ time: performance.now() / 1000 % 100, ...o }); calls = renderer.info.render.calls; tris = renderer.info.render.triangles; }
const need = q => { const n = ['base']; if (['explosion', 'barrage', 'lens'].includes(q.fx)) n.push(...(q.kind === 'ammo' ? ['he', 'fuel'] : [q.kind || 'he'])); if (['smoke', 'wreck', 'fire'].includes(q.fx)) n.push('smoke', 'fire'); return n; };
async function strip(rows, { w = 180, h = 390, label = true, dpr = 1 } = {}) {
  const cols = Math.max(...rows.map(r => r.times.length)); let out = document.getElementById('st'); if (!out) { out = document.createElement('canvas'); out.id = 'st'; out.style.cssText = 'position:fixed;left:0;top:0;z-index:5'; document.body.append(out); } out.width = cols * w; out.height = rows.length * h; const x2 = out.getContext('2d'), info = []; cv.style.visibility = 'hidden'; gfx.resize({ w, h, dpr });
  for (let r = 0; r < rows.length; r++) { const q = rows[r]; await setLook(q.light || 'day'); await fx.preload(need(q)); fx.weather(null); fx.clear(); fx.update(.016); place(q.dist, q.fov, q.eye, q.side); fx.wind(q.wdir ?? .3, q.wind ?? 1.6); fx.update(.001); trigger(q); men.visible = q.men !== false; let now = 0, mx = 0, mp = 0, ma = 0;
    for (let c = 0; c < q.times.length; c++) { const t = q.times[c]; advance(Math.max(t - now, .0001)); now = t; const S = fx.shake; if (q.shake) { camera.rotation.x += S.x; camera.rotation.y += S.y; camera.updateMatrixWorld(true); } draw(); x2.drawImage(cv, c * w, r * h, w, h); if (q.shake) { camera.rotation.x -= S.x; camera.rotation.y -= S.y; } const s = fx.stats(); mx = Math.max(mx, s.draws); mp = Math.max(mp, s.particles); ma = Math.max(ma, s.area || 0);
      if (label) { x2.font = '11px sans-serif'; x2.fillStyle = 'rgba(0,0,0,.6)'; const tx = (c ? '' : `${q.fx} ${q.kind || ''} ${q.light || 'day'} ${q.dist || 60}m `) + t.toFixed(2); x2.fillText(tx, c * w + 5, r * h + 13); x2.fillStyle = '#fff'; x2.fillText(tx, c * w + 4, r * h + 12); } }
    info.push({ name: `${q.fx} ${q.kind || ''} ${q.light || ''}`, draws: mx, particles: mp, area: +ma.toFixed(2), calls }); }
  return info;
}
(async () => {
  if (Q.get('env')) { const { buildEnv } = await import('../world/env.js'); env = await buildEnv({ THREE, id: Q.get('env'), variant: { time: Q.get('time') || undefined, season: Q.get('season') || undefined, weather: Q.get('weather') || undefined }, quality, renderer }); stage.remove(groundMesh); scene.add(env.group); H = (x, z) => env.heightAt(x, z); sun = env.light.sun; hemi = env.light.hemi; gfx.sunDir.copy(env.light.dir || sun.position).normalize(); if (!sun.parent) scene.add(sun); gfx.setSun(sun); const gr = env.grade || {}; gfx.setGrade(gr); if (env.envMap) gfx.makeEnv(env.envMap); scene.environmentIntensity = env.light.envIntensity ?? .55; }
  else await setLook(Q.get('light') || 'day');
  const yaw = env?.player?.yaw || 0; fx = createFX({ THREE, renderer, scene, camera, quality, applySun: false, heightAt: (x, z) => H(x, z), sun, hemi, wind: { dir: .3, speed: 1.6 }, ground: Q.get('ground') || (env ? (Q.get('season') === 'winter' ? 'snow' : 'mud') : LOOK[look].g), viewDir: [-Math.sin(yaw), 0, -Math.cos(yaw)] });
  place(+(Q.get('dist') || 60), +(Q.get('fov') || 54)); await fx.ready;
  window.__fx = { strip, fx, setLook, place, trigger, advance, draw, camera, renderer, scene, THREE, sun, hemi, gfx, env, get tgt() { return tgt; } };
  const q0 = { fx: Q.get('fx'), kind: Q.get('kind') || undefined, size: +(Q.get('size') || 1) }; if (q0.fx && !STRIP) { await fx.preload(need(q0)); trigger(q0); if (Q.has('t')) { advance(+Q.get('t')); draw(); } }
  if (!STRIP) { let paused = Q.has('t'), last = performance.now(); addEventListener('resize', () => gfx.resize({ w: innerWidth, h: innerHeight, dpr: Math.min(devicePixelRatio, 2) })); const loop = n => { requestAnimationFrame(loop); if (paused) return; const dt = Math.min((n - last) / 1000, .05); last = n; advance(dt); draw(); }; requestAnimationFrame(loop);
    const ui = document.getElementById('ui'); for (const [t, q] of [['포탄', { fx: 'explosion', kind: 'he' }], ['연료차', { fx: 'explosion', kind: 'fuel' }], ['탄약', { fx: 'explosion', kind: 'ammo' }], ['수류탄', { fx: 'explosion', kind: 'grenade' }], ['물기둥', { fx: 'explosion', kind: 'water' }], ['눈', { fx: 'explosion', kind: 'snow' }], ['집중포격', { fx: 'barrage' }], ['총구', { fx: 'muzzle' }], ['탄착', { fx: 'impact', kind: 'dirt,stone,brick,wood,metal,snow' }], ['예광탄', { fx: 'tracer' }], ['연기', { fx: 'smoke' }], ['불', { fx: 'wreck' }], ['조명탄', { fx: 'flare' }], ['후폭풍', { fx: 'backblast' }]]) { const b = document.createElement('button'); b.textContent = t; b.onclick = () => trigger(q); ui.append(b); } if (!env) for (const l of Object.keys(LOOK)) { const b = document.createElement('button'); b.textContent = l; b.onclick = () => setLook(l); ui.append(b); } }
  window.__game = { ready: true, state: {}, stats: () => ({ ...fx.stats(), drawCalls: calls, tris }), step: ms => advance(ms / 1000), goto() { }, autoplay() { }, win() { }, lose() { } };
})();
